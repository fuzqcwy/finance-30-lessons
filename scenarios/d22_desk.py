"""D22：四份开仓申请过五项检查；止损之后价格常常会回来，这不等于止损做错了。

对应讲义：lessons/week4-live-practice/day22.md M1、M2、M3；day22-extras/01
运行：uv run python -m scenarios.d22_desk           # 离线可复现
      uv run python -m scenarios.d22_desk --live    # 从 yfinance 重算 ②
① 是示例；② 用 D20 的计划回测（SPY 1993-11、GLD 2005-09、BTC 2015-04 起，到 2026-12-18，2026-12-24 计算），看每次碰到止损之后 20 个交易日。
"""

import sys
from dataclasses import dataclass, field

from tools.risk import account_r, check_circuit_breaker, correlation_adjusted_units

ACCOUNT, CAP = 100_000, .025  # 示例账户；「全部止损直接相加」的上限取 2.5%


@dataclass(frozen=True)
class Ticket:
    """一份开仓申请（示例）。held：已有仓位的风险；corrs：和它们的 60 日相关性；lost_today：今天已经止损的（风险, 单笔 R）。"""

    name: str
    entry: float
    stop: float
    macro: float
    rule_ok: bool = True
    held: tuple[float, ...] = ()
    corrs: tuple[float, ...] = ()
    event: str = ""
    mood: int = 4
    lost_today: tuple[tuple[float, float], ...] = field(default=())


TICKETS = {
    "甲": Ticket("QQQ", 600, 582, .7, event="明晚公布 CPI"),
    "乙": Ticket("GLD", 330, 318, 1.0, held=(.01, .0091), corrs=(.1, .2)),
    "丙": Ticket("BTC", 47_000, 42_300, 1.0, lost_today=((.01, -1.05), (.01, -1.05))),
    "丁": Ticket("SPY", 730, 706, .7, held=(.007,), corrs=(.3,)),
}


def review(t: Ticket) -> dict[str, object]:
    """五项检查，按计划第 6 节的顺序；reasons 为空就是通过。"""
    size = correlation_adjusted_units(ACCOUNT, .01, t.entry, t.stop, list(t.held), list(t.corrs), macro_mult=t.macro)
    risk = float(size["final_risk_pct"])
    total = sum(t.held) + risk
    day = account_r([a for a, _ in t.lost_today], [r for _, r in t.lost_today]) if t.lost_today else 0.0
    halted = bool(check_circuit_breaker(day, day)["halted"])
    reasons = [text for bad, text in (
        (not t.rule_ok, "① 不符合进场规则"), (bool(t.event), f"③ 48 小时内有大事：{t.event}"),
        (total > CAP + 1e-12, f"④ 全部止损直接相加 {total:.2%}，超过上限 {CAP:.1%}"),
        (halted, f"④ 今天已经 {day:+.1f}R，停手"), (t.mood < 3, "⑤ 情绪低于 3 分")) if bad]
    return {"risk": risk, "total": total, "day_r": day, "reasons": reasons}


# 标的 → 止损次数，20 个交易日后收盘高于止损成交价的比例，变化中位，最差一成，最差一次
AFTER_STOP = {"SPY": (215, .670, .016, -.035, -.306), "GLD": (103, .544, .004, -.047, -.179), "BTC": (68, .529, .010, -.090, -.191)}
ANY_DAY = {"SPY": .652, "GLD": .551, "BTC": .549}  # 对照：全部历史里随便一天，20 个交易日后收盘更高的比例


def live() -> dict[str, object]:
    import pandas as pd

    from scenarios import _w3 as w
    from tools.backtest import run_trend_backtest

    out: dict[str, object] = {}
    for k in w.TICKERS:
        b = w.bars(k)
        log = run_trend_backtest(b, fee_bps=w.COST_BPS[k], slippage_bps=0)["trade_log"]
        log = log[log["exit_reason"] == "atr_stop"]
        spots = [(b.index.get_loc(pd.Timestamp(d)), px) for d, px in zip(log["exit_date"], log["exit_price"], strict=True)]
        later = pd.Series([b["Close"].iloc[i + 20] / px - 1 for i, px in spots if i + 20 < len(b)])
        out[k] = (len(later), *(round(float(x), 3) for x in ((later > 0).mean(), later.median(), later.quantile(.1), later.min())))
        after = (b["Close"].shift(-20) / b["Close"] - 1).dropna()
        out[f"{k} 随便一天"] = round(float((after > 0).mean()), 3)
    return out


def main() -> None:
    print(f"### ① 四份申请（示例，账户 {ACCOUNT:,}，基准风险 1%，全部止损相加上限 {CAP:.1%}）\n")
    print("| 申请 | 标的 | 系数 | 这笔风险 | 加上已有的 | 今天 | 结论 |\n|---|---|---:|---:|---:|---:|---|")
    for k, t in TICKETS.items():
        r = review(t)
        print(f"| {k} | {t.name} | {t.macro:.0%} | {r['risk']:.2%} | {r['total']:.2%} | {r['day_r']:+.1f}R | {'；'.join(r['reasons']) or '通过'} |")
    print("\n### ② 按计划止损之后 20 个交易日，价格在哪里\n\n| 标的 | 止损次数 | 高于卖出价的比例 | 对照：随便一天 | 变化中位 | 最差一成 | 最差一次 |\n|---|---:|---:|---:|---:|---:|---:|")
    for k, (n, up, med, q, worst) in AFTER_STOP.items():
        print(f"| {k} | {n} | {up:.0%} | {ANY_DAY[k]:.0%} | {med:+.1%} | ≤ {q:.1%} | {worst:.0%} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
