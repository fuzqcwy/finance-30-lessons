"""第 4 周历史盲测引擎：匿名、一站一站往前走、先决定再揭晓。

盲测里看不到日期和真实价格：只有「第几天」和从 100 开始的价格。每到一站，先写决定和概率，引擎才往前走。
持仓规则和 tools.backtest 是同一份代码（hold_day、plan_indicators），即《交易计划》第 3 节；仓位和停手按第 4、5 节。

  uv run python -m tools.replay cases
  uv run python -m tools.replay start D23 --cap 0.03             # cap 抄自计划第 4 节「全部止损直接相加」
  uv run python -m tools.replay show D23
  uv run python -m tools.replay decide D23 --orders SPY=buy --probs SPY=0.6,GLD=0.5,BTC=0.4 --mood 4
  uv run python -m tools.replay finish D23 --recognized no --trades journal/trades.csv   # 走完才能揭晓
  uv run python -m tools.replay whatif D25 --day 18 --orders SPY=buy   # 揭晓之后：那一站照冲动做会怎样
  uv run python -m tools.replay summary                          # D29：四场合计
  uv run python -m tools.replay today                            # D28：同一张表，用今天的真实数据

什么时候停下来：固定间隔的站、计划刚允许买入的那天、碰到停手线的那天。
局限：宏观数据用的是修订后的数值；闲置现金不计息；日线数据看不到盘中先后。
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd

from tools import data as data_tool
from tools import pricing as pricing_tool
from tools import risk as risk_tool
from tools.backtest import hold_day, plan_indicators

ROOT = Path(__file__).resolve().parent.parent
SESSIONS = ROOT / "journal" / "replay"
TICKERS = {"SPY": "SPY", "GLD": "GLD", "BTC": "BTC-USD"}
COST_BPS = {"SPY": 3.0, "GLD": 5.0, "BTC": 15.0}  # 单边，D16
MACRO = {"growth": "增长", "inflation": "通胀", "liquidity": "流动性", "rates": "利率和汇率"}
ACCOUNT, BASE_RISK, ATR_MULT = 100_000.0, .01, 2.0
N_NODES = 6  # 固定的站：等间隔，含第一天和最后一天；不看走势挑日子
TRADE_COLUMNS = ("date,instrument,direction,mode,plan_rule,entry,stop,target,size,risk_amount_1R,event_risk_48h,mood_1to5,"
                 "exit_date,exit,exit_reason,pnl,r_multiple,followed_plan,notes").split(",")

# ⚠️ 学习者：下面两段含真实日期，走完四场盲测之前不要往下看。
_CASES = {"D23": ("2020-02-18", "2020-04-30"), "D24": ("2022-01-03", "2022-10-31"),
          "D25": ("2024-07-01", "2024-08-30"), "D26": ("2023-10-25", "2024-03-28")}


@dataclass(frozen=True)
class Event:
    date: pd.Timestamp
    name: str
    cancelled: pd.Timestamp | None = None  # 当时排在日程上、后来取消的会议


def _events() -> list[Event]:
    """只收事先排好日程的事。来源：美联储 FOMC 日程、日本央行会议日程、ALFRED 的 CPI 与非农发布日，2026-12-24 核对。"""
    dates = {
        "FOMC": "2020-04-29 2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 "
                "2023-11-01 2023-12-13 2024-01-31 2024-03-20 2024-07-31 2024-09-18",
        "CPI": "2020-03-11 2020-04-10 2022-01-12 2022-02-10 2022-03-10 2022-04-12 2022-05-11 2022-06-10 2022-07-13 2022-08-10 "
               "2022-09-13 2022-10-13 2023-11-14 2023-12-12 2024-01-11 2024-02-13 2024-03-12 2024-07-11 2024-08-14",
        "非农": "2020-03-06 2020-04-03 2022-01-07 2022-02-04 2022-03-04 2022-04-01 2022-05-06 2022-06-03 2022-07-08 2022-08-05 "
                "2022-09-02 2022-10-07 2022-11-04 2023-11-03 2023-12-08 2024-01-05 2024-02-02 2024-03-08 2024-04-05 "
                "2024-07-05 2024-08-02 2024-09-06",
        "日本央行": "2020-04-27 2022-01-18 2022-03-18 2022-04-28 2022-06-17 2022-07-21 2022-09-22 2022-10-28 "
                    "2023-10-31 2023-12-19 2024-01-23 2024-03-19 2024-07-31",
    }
    out = [Event(pd.Timestamp(d), k) for k, v in dates.items() for d in v.split()]
    return out + [Event(pd.Timestamp("2020-03-18"), "FOMC", cancelled=pd.Timestamp("2020-03-15"))]


@dataclass
class Market:
    bars: dict[str, pd.DataFrame]
    ind: dict[str, pd.DataFrame]
    macro: pd.DataFrame
    days: pd.DatetimeIndex  # 决策日：美股交易日收盘后
    nodes: frozenset[pd.Timestamp]
    events: list[Event]


def make_market(bars: dict[str, pd.DataFrame], macro: pd.DataFrame, days: pd.DatetimeIndex, events: list[Event]) -> Market:
    spots = np.unique(np.linspace(0, len(days) - 1, N_NODES).round().astype(int))
    return Market(bars, {k: plan_indicators(b) for k, b in bars.items()}, macro, days, frozenset(days[spots]), events)


def _live_macro(days: Iterable[pd.Timestamp]) -> pd.DataFrame:
    from scenarios import d14_scorecard as d14  # 评分表的阈值只有一份，写在 D14

    at = d14._load()
    return pd.DataFrame([d14.signals(at(d)) for d in days], index=list(days))


def load_market(case: str, csv_dir: Path | None = None, events: list[Event] | None = None) -> Market:
    """csv_dir 里放 SPY.csv、GLD.csv、BTC.csv（date 与开高低收）和 macro.csv，离线时用。"""
    start, end = _CASES[case]
    if csv_dir is None:
        bars = {k: data_tool.yf_ohlc(t) for k, t in TICKERS.items()}
    else:
        bars = {k: pd.read_csv(csv_dir / f"{k}.csv", index_col="date", parse_dates=True) for k in TICKERS}
    days = bars["SPY"].loc[start:end].index
    macro = _live_macro(days) if csv_dir is None else pd.read_csv(csv_dir / "macro.csv", index_col="date", parse_dates=True)
    return make_market(bars, macro, days, _events() if events is None else events)


# ---------- 决定与状态 ----------


@dataclass(frozen=True)
class Config:
    cap: float  # 全部止损直接相加的上限（计划第 4 节）
    weekly_limit: float = -5.0  # 单周停手线，账户 R（计划第 5 节）
    daily_limit: float = -2.0
    only: str | None = None  # 只交易一个标的（和回测对账用）


@dataclass(frozen=True)
class Decision:
    """orders：标的 → buy / close；没写的就是不动。force：明知违规仍要做，会记成违规。"""

    orders: dict[str, str] = field(default_factory=dict)
    probs: dict[str, float] = field(default_factory=dict)
    mood: int = 3
    force: bool = False
    note: str = ""


@dataclass
class Position:
    name: str
    entry_date: pd.Timestamp
    entry: float
    first_stop: float
    trail: float
    high_close: float
    units: float
    risk_pct: float
    risk_usd: float
    followed: bool
    mood: int
    event: bool


@dataclass(frozen=True)
class Trade:
    name: str
    entry_date: pd.Timestamp
    entry: float
    stop: float
    units: float
    risk_pct: float
    risk_usd: float
    exit_date: pd.Timestamp
    exit: float
    reason: str
    pnl: float
    r: float
    followed: bool
    mood: int
    event: bool


@dataclass(frozen=True)
class Mark:
    day: int
    names: tuple[str, ...]
    why: str


@dataclass(frozen=True)
class Prediction:
    day: int
    name: str
    prob: float
    outcome: int
    note: str = ""


@dataclass(frozen=True)
class AssetView:
    price: float  # 第一天 = 100
    chg5: float
    chg20: float
    above: bool
    up: bool
    stop_dist: float
    can_buy: bool
    why_not: str
    risk_pct: float  # 现在开仓，按计划该冒的风险


@dataclass
class State:
    market: Market
    cfg: Config
    day: int = 0
    finished: bool = False
    is_node: bool = True
    cash: float = ACCOUNT
    equity: list[float] = field(default_factory=lambda: [ACCOUNT])
    positions: dict[str, Position] = field(default_factory=dict)
    waits: dict[str, float] = field(default_factory=dict)
    trades: list[Trade] = field(default_factory=list)
    violations: list[Mark] = field(default_factory=list)
    missed: list[Mark] = field(default_factory=list)
    predictions: list[Prediction] = field(default_factory=list)
    decisions: list[Decision] = field(default_factory=list)
    assets: dict[str, AssetView] = field(default_factory=dict)
    corrs: dict[tuple[str, str], float] = field(default_factory=dict)
    event_soon: bool = False
    halted: str = ""
    day_r: float = 0.0
    week_r: float = 0.0
    max_all_stopped: float = 0.0
    weights: list[dict[str, float]] = field(default_factory=lambda: [{}])
    stop_reasons: list[str] = field(default_factory=lambda: ["开始"])
    log: list[str] = field(default_factory=list)  # 上一站之后成交了什么

    @property
    def today(self) -> pd.Timestamp:
        return self.market.days[self.day]

    @property
    def signals(self) -> dict[str, int]:
        return {k: int(self.market.macro.loc[:self.today, k].iloc[-1]) for k in MACRO}

    @property
    def tier(self) -> dict[str, object]:
        s = self.signals
        return pricing_tool.macro_regime_score(s["growth"], s["inflation"], s["liquidity"], s["rates"])


class PlanViolation(ValueError):
    """决定和计划冲突。真要做，用 force，会记成违规。"""


Policy = Callable[[State], Decision]


def follow_plan(view: State) -> Decision:
    """照计划机械执行：允许买就买，其余交给止损和离场规则。"""
    return Decision(orders={k: "buy" for k, a in view.assets.items() if a.can_buy}, mood=5)


def _last(series: pd.Series, when: pd.Timestamp) -> float:
    return float(series.loc[:when].iloc[-1])


def _sizing(st: State, name: str) -> float:
    """按计划第 4 节：基准 × 宏观系数 × 相关性折算。"""
    held = [p for k, p in st.positions.items() if k != name]
    corr = [c if (c := st.corrs.get(tuple(sorted((name, p.name))), 0.0)) == c else 0.0 for p in held]
    px = _last(st.market.bars[name]["Close"], st.today)
    dist = ATR_MULT * _last(st.market.ind[name]["atr"], st.today)
    if not dist > 0 or dist >= px:
        return 0.0
    return risk_tool.correlation_adjusted_units(
        ACCOUNT, BASE_RISK, px, px - dist, [p.risk_pct for p in held], corr, macro_mult=st.tier["risk_budget_mult"])["final_risk_pct"]


def _look(st: State) -> None:
    """收盘后刷新：今天能看到什么、计划允许什么。只用到今天为止的数据。"""
    m, now = st.market, st.today
    names = [st.cfg.only] if st.cfg.only else list(TICKERS)
    week = now.to_period("W")
    before = [e for d, e in zip(m.days, st.equity, strict=False) if d.to_period("W") < week]
    base = before[-1] if before else st.equity[0]
    unit = lambda e: e * BASE_RISK  # noqa: E731
    st.day_r = (st.equity[-1] - st.equity[-2]) / unit(st.equity[-2]) if st.day else 0.0
    st.week_r = (st.equity[-1] - base) / unit(base)
    brk = risk_tool.check_circuit_breaker(st.day_r, st.week_r, st.cfg.daily_limit, st.cfg.weekly_limit)
    st.halted = str(brk["reason"]) if brk["halted"] else ""
    order_day = now + pd.offsets.BDay(1)  # 明天下单，48 小时覆盖下单日和次日
    st.event_soon = any(now < e.date <= order_day + pd.Timedelta(days=1) and not (e.cancelled is not None and e.cancelled <= now) for e in m.events)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            rc = pricing_tool.rolling_correlation(m.bars[a]["Close"].loc[:now], m.bars[b]["Close"].loc[:now], window=60).dropna()
            st.corrs[tuple(sorted((a, b)))] = float(rc.iloc[-1]) if len(rc) else float("nan")
    used = sum(p.risk_pct for p in st.positions.values())
    for k in names:
        c, ind = m.bars[k]["Close"].loc[:now], m.ind[k].loc[:now].iloc[-1]
        px, risk = float(c.iloc[-1]), _sizing(st, k)
        why = ("已持有" if k in st.positions else "收盘在 200 日均线之下" if not ind["above"] else "20 日均线低于 60 日" if not ind["up"]
               else "止损后还没创新高" if k in st.waits else "已停手" if st.halted else "48 小时内有大事" if st.event_soon
               else "全部止损相加会超过上限" if used + risk > st.cfg.cap + 1e-12 else "")
        st.assets[k] = AssetView(px / _last(m.bars[k]["Close"], m.days[0]) * 100, px / float(c.iloc[-6]) - 1, px / float(c.iloc[-21]) - 1,
                                 bool(ind["above"]), bool(ind["up"]), ATR_MULT * float(ind["atr"]) / px, not why, why, risk)


def _check(st: State, d: Decision) -> dict[str, str]:
    """每个和计划冲突的动作：标的 → 原因。"""
    bad: dict[str, str] = {}
    used = sum(p.risk_pct for p in st.positions.values())
    for k, action in d.orders.items():
        if k not in st.assets or action not in ("buy", "close"):
            raise ValueError(f"看不懂的动作：{k}={action}（标的 {'、'.join(st.assets)}；动作 buy / close，不动就不写）")
        if (action == "buy") == (k in st.positions):
            raise ValueError(f"{k} {'已经持有' if action == 'buy' else '没有持仓'}")
        if action == "close":
            bad[k] = "计划外提前卖出"
            continue
        a = st.assets[k]
        used += a.risk_pct
        if not a.can_buy:
            bad[k] = a.why_not
        elif d.mood < 3:
            bad[k] = "情绪低于 3 分"
        elif used > st.cfg.cap + 1e-12:
            bad[k] = "和今天的其他单合计，全部止损相加会超过上限"
    return bad


def _exit(st: State, p: Position, when: pd.Timestamp, raw: float, reason: str) -> None:
    px = raw * (1 - COST_BPS[p.name] / 1e4)
    st.cash += p.units * px
    r = risk_tool.r_multiple(p.entry, p.first_stop, px)
    st.trades.append(Trade(p.name, p.entry_date, p.entry, p.first_stop, p.units, p.risk_pct, p.risk_usd, when, px, reason,
                           p.units * (px - p.entry), r, p.followed and reason != "discretionary", p.mood, p.event))
    del st.positions[p.name]
    if reason == "atr_stop":
        st.waits[p.name] = p.high_close
    st.log.append(f"{p.name} {REASONS[reason]}，{r:+.2f}R")


REASONS = {"atr_stop": "碰到止损卖出", "trend_exit": "均线转弱卖出", "discretionary": "你决定卖出", "window_end": "结束时还拿着"}


def _advance(st: State, d: Decision, bad: dict[str, str]) -> None:
    """走到下一个美股交易日收盘。BTC 周末也有行情，逐日处理。"""
    m, now, nxt = st.market, st.today, st.market.days[st.day + 1]
    pending = dict(d.orders)
    risks = {k: st.assets[k].risk_pct for k, a in pending.items() if a == "buy"}
    for k in st.assets:
        bars, ind = m.bars[k], m.ind[k]
        for when in bars.index[(bars.index > now) & (bars.index <= nxt)]:
            i = bars.index.get_loc(when)
            o, low = float(bars["Open"].iloc[i]), float(bars["Low"].iloc[i])
            prev, prev_ind = float(bars["Close"].iloc[i - 1]), ind.iloc[i - 1]
            action = pending.pop(k, None)
            if action == "close" and k in st.positions:
                _exit(st, st.positions[k], when, o, "discretionary")
            elif k in st.positions:
                p = st.positions[k]
                p.trail, p.high_close, px, reason = hold_day(o, low, prev, float(prev_ind["atr"]), bool(prev_ind["up"]), p.trail, p.high_close, ATR_MULT)
                if px is not None:
                    _exit(st, p, when, px, reason)
            elif action == "buy":
                entry = o * (1 + COST_BPS[k] / 1e4)
                stop = max(entry * .5, entry - ATR_MULT * float(prev_ind["atr"]))
                risk_usd = st.equity[-1] * risks[k]
                units = min(risk_usd / (entry - stop), st.cash / entry)  # 不加杠杆
                risk_usd = units * (entry - stop)
                st.cash -= units * entry
                st.waits.pop(k, None)
                p = Position(k, when, entry, stop, stop, o, units, risk_usd / st.equity[-1], risk_usd, k not in bad, d.mood, st.event_soon)
                st.positions[k] = p
                st.log.append(f"{k} 次日开盘买入，风险 {p.risk_pct:.2%}")
                st.max_all_stopped = max(st.max_all_stopped, sum(x.risk_pct for x in st.positions.values()))
                if low <= stop:
                    _exit(st, p, when, min(o, stop), "atr_stop")
            if k in st.waits and (not ind["up"].iloc[i] or bars["Close"].iloc[i] > st.waits[k]):
                del st.waits[k]
    st.day += 1
    value = {k: p.units * _last(m.bars[k]["Close"], nxt) for k, p in st.positions.items()}
    st.equity.append(st.cash + sum(value.values()))
    st.weights.append({k: v / st.equity[-1] for k, v in value.items()})


def play(market: Market, decisions: Iterable[Decision] | Policy, cfg: Config) -> State:
    """从头重放。decisions 用完就停在下一站等决定；传函数则每一站都问它，一直走到最后一天。"""
    st = State(market, cfg)
    policy = decisions if callable(decisions) else None
    queue = [] if policy else list(decisions)
    end = len(market.days) - 1
    _look(st)
    while st.day < end and (policy or queue):
        d = policy(st) if policy else queue.pop(0)
        if st.is_node and policy is not follow_plan:
            if set(d.probs) != set(st.assets) or not all(0 < p < 1 for p in d.probs.values()):
                raise ValueError(f"这一站要给出每个标的的概率（0 到 1 之间）：{'、'.join(st.assets)}")
            nxt = min(x for x in market.nodes if x > st.today)
            st.predictions += [Prediction(st.day, k, p, int(_last(market.bars[k]["Close"], nxt) > _last(market.bars[k]["Close"], st.today)), d.note)
                               for k, p in d.probs.items()]
        bad = _check(st, d)
        if bad and not d.force:
            raise PlanViolation("；".join(f"{k}：{v}" for k, v in bad.items()))
        st.decisions.append(d if st.is_node else replace(d, probs={}))
        if bad:
            st.violations.append(Mark(st.day, tuple(bad), "；".join(f"{k}：{v}" for k, v in bad.items())))
        if d.mood >= 3 and (skipped := tuple(k for k, a in st.assets.items() if a.can_buy and d.orders.get(k) != "buy")):
            st.missed.append(Mark(st.day, skipped, d.note))
        st.log = []
        while True:
            could, was_halted = {k for k, a in st.assets.items() if a.can_buy}, bool(st.halted)
            _advance(st, d, bad)
            d, bad = Decision(), {}
            _look(st)
            st.is_node = st.today in market.nodes
            fresh = [k for k, a in st.assets.items() if a.can_buy and k not in could]
            why = (["固定的站"] if st.is_node else []) + (["停手线"] if st.halted and not was_halted else []) + ([f"计划刚允许买 {'、'.join(fresh)}"] if fresh else [])
            if why or st.day == end:
                st.stop_reasons.append("，".join(why))
                break
    st.finished = st.day == end
    if st.finished:
        for p in list(st.positions.values()):
            _exit(st, p, st.today, _last(market.bars[p.name]["Close"], st.today), "window_end")
        st.equity[-1] = st.cash
    return st


def stop_days(market: Market, decisions: list[Decision], cfg: Config) -> list[int]:
    """走过的每一站是第几天（从 0 数）。"""
    seen: list[int] = []
    queue = iter(decisions)

    def policy(st: State) -> Decision:
        seen.append(st.day)
        return next(queue)

    play(market, policy, cfg)
    return seen


def whatif(market: Market, decisions: list[Decision], cfg: Config, day: int, orders: dict[str, str]) -> tuple[State, State]:
    """第 day 天（从 0 数）之前按记录走；那一站只多做 orders；之后两边都照计划。返回（那一站也照计划, 那一站照冲动做）。"""
    if day not in (stops := stop_days(market, decisions, cfg)):
        raise ValueError(f"第 {day + 1} 天没有停，可选：{'、'.join(str(d + 1) for d in stops)}")

    def run(extra: dict[str, str]) -> State:
        queue = iter(decisions)

        def policy(st: State) -> Decision:
            if st.day < day:
                return next(queue)
            plan = follow_plan(st)
            return replace(plan, orders=plan.orders | (extra if st.day == day else {}), probs=dict.fromkeys(st.assets, .5), force=True, note="假设")

        return play(market, policy, cfg)

    return run({}), run(orders)


# ---------- 显示 ----------


def _yes(x: bool) -> str:
    return "是" if x else "否"


def render(st: State, title: str | None = None) -> str:
    """只显示今天能看到的东西，不出现日期、真实价格和大事的名字。"""
    t, total = st.tier, len(st.market.days)
    out = [f"### {title or f'第 {st.day + 1} 天（共 {total} 个交易日），收盘后'}", ""]
    if st.log:
        out += ["上一站到现在：" + "；".join(st.log) + "。", ""]
    out += [f"为什么停在这里：{st.stop_reasons[-1]}。", "",
            "| 标的 | 价格 | 5 日 | 20 日 | 在 200 日线上 | 20 日线高于 60 日 | 2×ATR | 计划允许买吗 |", "|---|---:|---:|---:|---|---|---:|---|"]
    for k, a in st.assets.items():
        plan = f"允许，风险 {a.risk_pct:.2%}" if a.can_buy else f"不允许：{a.why_not}"
        out.append(f"| {k} | {a.price:.1f} | {a.chg5:+.1%} | {a.chg20:+.1%} | {_yes(a.above)} | {_yes(a.up)} | {a.stop_dist:.1%} | {plan} |")
    out += ["", "评分表：" + "，".join(f"{MACRO[k]} {v:+d}" for k, v in st.signals.items()) + f"；总分 {t['total_score']:+d}，系数 {t['risk_budget_mult']:.0%}。",
            "60 日相关性：" + "，".join(f"{a}–{b} {c:+.2f}" for (a, b), c in st.corrs.items()) + "。"]
    if title is None:
        out += [f"48 小时内有大事：{'有' if st.event_soon else '没有'}。",
                f"账户：净值 {st.equity[-1] / ACCOUNT * 100:.2f}（开始 100），今天 {st.day_r:+.2f}R，本周 {st.week_r:+.2f}R。" + (f"**停手**：{st.halted}。" if st.halted else "")]
        used = sum(p.risk_pct for p in st.positions.values())
        for k, p in st.positions.items():
            px = _last(st.market.bars[k]["Close"], st.today)
            scale = 100 / _last(st.market.bars[k]["Close"], st.market.days[0])
            out.append(f"- 持有 {k}：买入 {p.entry * scale:.1f}，现在 {(px - p.entry) / (p.entry - p.first_stop):+.2f}R，止损 {p.trail * scale:.1f}")
        out.append(f"全部止损直接相加（按买入时的风险）：{used:.2%}，上限 {st.cfg.cap:.2%}。")
        if st.finished:
            out += ["", "**走完了。** 先回答：你认出这是哪一段行情了吗？再运行 finish。"]
    return "\n".join(out)


def benchmark(st: State) -> tuple[float, float]:
    """（一直拿着和 st 一样多的平均仓位, 三样各拿三分之一）的总收益。每天调回固定比例，不计成本和利息。"""
    m = st.market
    px = pd.concat({k: m.bars[k]["Close"].reindex(m.days, method="ffill") for k in st.assets}, axis=1)
    ret = px.pct_change().fillna(0.0)
    avg = pd.DataFrame(st.weights).reindex(columns=list(st.assets)).fillna(0.0).mean()
    return float((1 + ret @ avg).prod() - 1), float((1 + ret.mean(axis=1)).prod() - 1)


def summarize(st: State) -> dict[str, float | int]:
    eq = pd.Series(st.equity)
    rs = [t.r for t in st.trades]
    return {"ret": float(eq.iloc[-1] / ACCOUNT - 1), "mdd": float((eq / eq.cummax() - 1).min()), "trades": len(rs), "sum_r": float(sum(rs)),
            "account_r": float(sum(t.pnl for t in st.trades) / (ACCOUNT * BASE_RISK)), "worst_r": min(rs, default=float("nan")),
            "exposure": float(np.mean([sum(w.values()) for w in st.weights])), "violations": len(st.violations), "missed": len(st.missed),
            "brier": risk_tool.brier_score([p.prob for p in st.predictions], [p.outcome for p in st.predictions]) if st.predictions else float("nan")}


def report(st: State) -> str:
    """走完之后的成绩单，这时才出现真实日期。"""
    plan = play(st.market, follow_plan, st.cfg)
    a, b = summarize(st), summarize(plan)
    same, thirds = benchmark(st)
    out = [f"### 揭晓：{st.market.days[0]:%Y-%m-%d} 到 {st.market.days[-1]:%Y-%m-%d}", "",
           "| | 收益 | 最大回撤 | 笔数 | 账户 R | 平均仓位 |", "|---|---:|---:|---:|---:|---:|"]
    for name, x in (("你", a), ("照计划执行", b)):
        out.append(f"| {name} | {x['ret']:+.2%} | {x['mdd']:.2%} | {x['trades']} | {x['account_r']:+.2f} | {x['exposure']:.0%} |")
    out += [f"| 一直拿着和你同样少的仓位 | {same:+.2%} | | | | {a['exposure']:.0%} |", f"| 三样各拿三分之一 | {thirds:+.2%} | | | | 100% |", "",
            f"违规 {a['violations']} 次，漏做 {a['missed']} 次。布里尔分数 {a['brier']:.3f}（全写 50% 是 0.250，越低越好）。"]
    out += [f"- 违规，第 {v.day + 1} 天：{v.why}" for v in st.violations]
    out += ["", "| 标的 | 买入 | 卖出 | 怎么出的 | R | 照计划 |", "|---|---|---|---|---:|---|"]
    out += [f"| {t.name} | {t.entry_date:%Y-%m-%d} | {t.exit_date:%Y-%m-%d} | {REASONS[t.reason]} | {t.r:+.2f} | {_yes(t.followed)} |" for t in st.trades]
    out += ["", "| 预测写于 | " + " | ".join(st.assets) + " | 备注 |", "|---|" + "---|" * (len(st.assets) + 1)]
    for day in sorted({p.day for p in st.predictions}):
        row = {p.name: p for p in st.predictions if p.day == day}
        out.append(f"| 第 {day + 1} 天 | " + " | ".join(f"{row[k].prob:.0%} → {'涨' if row[k].outcome else '没涨'}" for k in st.assets) + f" | {next(iter(row.values())).note} |")
    return "\n".join(out)


# ---------- 记录 ----------


def save_session(path: Path, case: str, cfg: Config, decisions: list[Decision], recognized: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {"case": case, "config": asdict(cfg), "recognized": recognized, "decisions": [asdict(d) for d in decisions]}
    path.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def load_session(path: Path) -> tuple[Config, list[Decision], str | None]:
    body = json.loads(path.read_text(encoding="utf-8"))
    return Config(**body["config"]), [Decision(**d) for d in body["decisions"]], body["recognized"]


def trade_rows(case: str, st: State) -> pd.DataFrame:
    return pd.DataFrame([{
        "date": f"{t.entry_date:%Y-%m-%d}", "instrument": t.name, "direction": "long", "mode": f"replay_{case.lower()}", "plan_rule": "第 3 节 进场",
        "entry": round(t.entry, 4), "stop": round(t.stop, 4), "target": "", "size": round(t.units, 4), "risk_amount_1R": round(t.risk_usd, 2),
        "event_risk_48h": "yes" if t.event else "no", "mood_1to5": t.mood, "exit_date": f"{t.exit_date:%Y-%m-%d}", "exit": round(t.exit, 4),
        "exit_reason": t.reason, "pnl": round(t.pnl, 2), "r_multiple": round(t.r, 4), "followed_plan": "yes" if t.followed else "no", "notes": "",
    } for t in st.trades], columns=TRADE_COLUMNS)


def _append_trades(path: Path, case: str, st: State) -> None:
    """同一场重复写入时先换掉旧的，不会记两遍。"""
    old = pd.read_csv(path, dtype=str, keep_default_na=False)
    old = old[old["mode"] != f"replay_{case.lower()}"]
    pd.concat([old, trade_rows(case, st).astype(str)]).to_csv(path, index=False)


def _summary(sessions: Path, csv_dir: Path | None) -> str:
    out = ["### 四场合计", "", "| 场次 | 认出来了吗 | 笔数 | 账户 R | 照计划执行的账户 R | 违规 | 漏做 | 布里尔分数 |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    pairs: dict[str, list[tuple[float, int]]] = {}
    for case in _CASES:
        if not (path := sessions / f"{case}.json").exists():
            continue
        cfg, decisions, seen = load_session(path)
        market = load_market(case, csv_dir)
        st = play(market, decisions, cfg)
        if not st.finished or seen is None:
            out.append(f"| {case} | 还没走完 | | | | | | |")
            continue
        x, p = summarize(st), summarize(play(market, follow_plan, cfg))
        out.append(f"| {case} | {'是' if seen == 'yes' else '否'} | {x['trades']} | {x['account_r']:+.2f} | {p['account_r']:+.2f} | {x['violations']} | {x['missed']} | {x['brier']:.3f} |")
        pairs.setdefault(seen, []).extend((q.prob, q.outcome) for q in st.predictions)
    for seen, label in (("no", "没认出来的场次"), ("yes", "认出来的场次")):
        if ps := pairs.get(seen):
            out += ["", f"{label}：{len(ps)} 条预测，布里尔分数 {risk_tool.brier_score([a for a, _ in ps], [b for _, b in ps]):.3f}"]
            out += [f"- {line}" for line in risk_tool.calibration_lines(ps)]
    return "\n".join(out)


def _today(csv_dir: Path | None) -> str:
    bars = {k: data_tool.yf_ohlc(t) for k, t in TICKERS.items()} if csv_dir is None else \
        {k: pd.read_csv(csv_dir / f"{k}.csv", index_col="date", parse_dates=True) for k in TICKERS}
    days = bars["SPY"].index[-1:]
    macro = _live_macro(days) if csv_dir is None else pd.read_csv(csv_dir / "macro.csv", index_col="date", parse_dates=True)
    st = play(make_market(bars, macro, days, []), [], Config(cap=1.0))
    lines = render(st, f"今天的状态：美股到 {days[-1]:%Y-%m-%d}，BTC 到 {bars['BTC'].index[-1]:%Y-%m-%d}").splitlines()
    keep = [x for x in lines if not x.startswith("为什么停在这里")]
    return "\n".join(keep + ["", "| 标的 | 收盘价 | 按 2×ATR 的止损参考 |", "|---|---:|---:|"] + [
        f"| {k} | {_last(bars[k]['Close'], days[-1]):,.2f} | {_last(bars[k]['Close'], days[-1]) * (1 - a.stop_dist):,.2f} |" for k, a in st.assets.items()
    ] + ["", "没有算进来的四件事，要自己查：48 小时内的大事、已有持仓、上一笔是不是被止损、今天和本周的盈亏。"])


def _pairs(text: str, cast: Callable[[str], object]) -> dict:
    return {k.strip().upper(): cast(v.strip()) for k, v in (x.split("=") for x in text.split(",") if x.strip())}


def main(argv: list[str] | None = None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--csv-dir", type=Path, default=None, help="离线数据目录（测试用）")
    common.add_argument("--sessions", type=Path, default=SESSIONS, help="盲测记录目录")
    p = argparse.ArgumentParser(description="第 4 周历史盲测：匿名，先决定再揭晓")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, text in (("cases", "列出四场（不写是哪段行情）"), ("summary", "四场合计（D29）"), ("today", "用今天的真实数据出同一张表（D28）")):
        sub.add_parser(name, help=text, parents=[common])
    one = {n: sub.add_parser(n, help=t, parents=[common]) for n, t in (("start", "开始一场"), ("show", "看当前这一站"), ("decide", "写下决定，走到下一站"), ("finish", "走完之后揭晓"),
                                                                                    ("whatif", "揭晓之后：某一站照冲动做会怎样，不改正式记录"))}
    for q in one.values():
        q.add_argument("case", type=str.upper, choices=list(_CASES))
    one["start"].add_argument("--cap", type=float, required=True, help="计划第 4 节：全部止损直接相加的上限，如 0.03")
    one["start"].add_argument("--weekly-limit", type=float, default=-5.0, help="计划第 5 节：单周停手线，账户 R")
    one["decide"].add_argument("--orders", default="", help="如 SPY=buy,GLD=close；不动就不写")
    one["decide"].add_argument("--probs", default="", help="固定的站必填：到下一个固定的站，收盘比今天高的概率")
    one["decide"].add_argument("--mood", type=int, choices=range(1, 6), required=True)
    one["decide"].add_argument("--force", action="store_true", help="明知违规仍要做，会记成违规")
    one["decide"].add_argument("--note", default="", help="一句话理由")
    one["finish"].add_argument("--recognized", choices=["yes", "no"], required=True, help="揭晓之前先回答：认出这段行情了吗")
    one["finish"].add_argument("--trades", type=Path, default=None, help="把成交写进这份 trades.csv")
    one["whatif"].add_argument("--day", type=int, required=True, help="第几天（屏幕上的数字）")
    one["whatif"].add_argument("--orders", required=True, help="那一站想做的动作，如 SPY=buy")
    a = p.parse_args(argv)

    if a.cmd == "cases":
        print("### 四场盲测\n\n每场三个标的：SPY、GLD、BTC。价格从 100 开始，不写日期。每场约 6 个固定的站，另加计划触发的站。\n")
        print("\n".join(f"- {c}" for c in _CASES))
        return 0
    if a.cmd == "summary":
        print(_summary(a.sessions, a.csv_dir))
        return 0
    if a.cmd == "today":
        print(_today(a.csv_dir))
        return 0

    path = a.sessions / f"{a.case}.json"
    if a.cmd == "start":
        if path.exists():
            print(f"{a.case} 已经开始过，用 show 接着走。要重来，先自己移走 {path}", file=sys.stderr)
            return 1
        save_session(path, a.case, Config(cap=a.cap, weekly_limit=-abs(a.weekly_limit)), [])
    elif not path.exists():
        print(f"{a.case} 还没有开始：先运行 start", file=sys.stderr)
        return 1
    cfg, decisions, seen = load_session(path)
    market = load_market(a.case, a.csv_dir)
    st = play(market, decisions, cfg)
    if a.cmd == "decide":
        if st.finished:
            print("这一场已经走完，用 finish 揭晓", file=sys.stderr)
            return 1
        d = Decision(_pairs(a.orders, str.lower), _pairs(a.probs, float) if st.is_node else {}, a.mood, a.force, a.note)
        try:
            st = play(market, [*decisions, d], cfg)
        except PlanViolation as e:
            print(f"风控官驳回：{e}\n改决定，或者加 --force（会记成违规）。", file=sys.stderr)
            return 2
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        save_session(path, a.case, cfg, [*decisions, d], seen)
    if a.cmd == "whatif":
        if not st.finished or seen is None:
            print("先走完并揭晓这一场", file=sys.stderr)
            return 1
        try:
            pair = whatif(market, decisions, cfg, a.day - 1, _pairs(a.orders, str.lower))
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        print(f"第 {a.day} 天之前按你的记录走，之后都照计划，只差这一站：\n\n| | 账户 R | 最差一笔 | 最大回撤 |\n|---|---:|---:|---:|")
        for name, x in zip(("这一站也照计划", "这一站照冲动做"), map(summarize, pair), strict=True):
            print(f"| {name} | {x['account_r']:+.2f} | {x['worst_r']:+.2f}R | {x['mdd']:.2%} |")
        return 0
    if a.cmd == "finish":
        if not st.finished:
            print("还没走完，不能揭晓", file=sys.stderr)
            return 1
        save_session(path, a.case, cfg, decisions, seen or a.recognized)  # 揭晓之后不能改口
        if a.trades is not None:
            _append_trades(a.trades, a.case, st)
        print(report(st))
        return 0
    print(render(st))
    return 0


if __name__ == "__main__":
    sys.exit(main())
