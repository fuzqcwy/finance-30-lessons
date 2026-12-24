"""tools.replay 集成测试：匿名、不泄漏未来、和回测同一套持仓规则、先决定再揭晓、违规要显式强制。"""

import json
import re
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from tools import replay, risk
from tools.backtest import run_trend_backtest

SEEDS = {"SPY": 1, "GLD": 2, "BTC": 3}


def _bars(seed: int, daily: bool) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2019-01-01", "2020-06-30") if daily else pd.bdate_range("2019-01-01", "2020-06-30")
    close = 100 * np.exp(np.cumsum(.0012 + .012 * rng.standard_normal(len(idx))))
    open_ = np.r_[close[0], close[:-1]] * (1 + .003 * rng.standard_normal(len(idx)))
    span = .006 * rng.random((2, len(idx)))
    return pd.DataFrame({"Open": open_, "High": np.maximum(open_, close) * (1 + span[0]),
                         "Low": np.minimum(open_, close) * (1 - span[1]), "Close": close}, index=idx.rename("date"))


@pytest.fixture
def csv_dir(tmp_path):
    d = tmp_path / "prices"
    d.mkdir()
    for k, seed in SEEDS.items():
        _bars(seed, daily=k == "BTC").to_csv(d / f"{k}.csv")
    days = pd.bdate_range("2019-12-02", "2020-06-30", name="date")
    pd.DataFrame({"growth": 1, "inflation": 0, "liquidity": 0, "rates": 0}, index=days).to_csv(d / "macro.csv")
    return d


@pytest.fixture
def market(csv_dir):
    return replay.load_market("D23", csv_dir)


CFG = replay.Config(cap=.03, weekly_limit=-5.0)
PROBS = {"SPY": .6, "GLD": .5, "BTC": .4}


def _skip_all(view):
    return replay.Decision(probs=PROBS if view.is_node else {}, mood=4)


def test_changing_the_future_changes_nothing_shown_today(csv_dir, market):
    """改掉第一站之后的全部价格，今天看到的东西一个字都不能变。"""
    before = replay.render(replay.play(market, [], CFG))
    cut = market.days[0]
    for k in SEEDS:
        b = pd.read_csv(csv_dir / f"{k}.csv", index_col="date", parse_dates=True)
        b.loc[b.index > cut] *= .5
        b.to_csv(csv_dir / f"{k}.csv")
    assert replay.render(replay.play(replay.load_market("D23", csv_dir), [], CFG)) == before


def test_view_is_anonymous(market):
    """看得到的只有第几天和从 100 开始的价格，没有年份、日期、真实价格。"""
    st = replay.play(market, [], CFG)
    for d in range(3):
        text = replay.render(st)
        assert not re.search(r"(19|20)\d\d|\d+ 月", text)
        st = replay.play(market, [_skip_all(replay.play(market, [], CFG))] * (d + 1), CFG)
    assert "| SPY | 100.0 |" in replay.render(replay.play(market, [], CFG))


def test_mechanical_replay_matches_the_backtest_trade_by_trade():
    """只看一个标的、不打折、没有大事时，照计划执行的每一笔和 run_trend_backtest 完全一样。"""
    bars = {k: _bars(11, daily=False) for k in SEEDS}
    idx = bars["SPY"].index[199:]  # 回测也是从 200 日均线算出来之后才开始
    m = replay.make_market(bars, pd.DataFrame(1, index=idx, columns=list(replay.MACRO)), idx, events=[])
    mine = replay.play(m, replay.follow_plan, replay.Config(cap=1.0, weekly_limit=-99, daily_limit=-99, only="SPY")).trades
    log = run_trend_backtest(bars["SPY"], fee_bps=replay.COST_BPS["SPY"], slippage_bps=0)["trade_log"]
    closed = [t for t in mine if t.reason != "window_end"]
    assert len(log) >= 3
    assert [(f"{t.entry_date:%Y-%m-%d}", f"{t.exit_date:%Y-%m-%d}", t.reason) for t in closed] == list(zip(log["entry_date"], log["exit_date"], log["exit_reason"]))
    assert [t.r for t in closed] == pytest.approx(list(log["r_multiple"]))


def _one_asset(prices: list[tuple[float, float, float, float]], start: int):
    """前 start 天是平稳上涨，之后按给定的开高低收走。只有 SPY 有信号。"""
    idx = pd.bdate_range("2019-01-01", periods=start + len(prices), name="date")
    base = 100 + .1 * np.arange(start)
    up = pd.DataFrame({"Open": base, "High": base + .5, "Low": base - .5, "Close": base}, index=idx[:start])
    tail = pd.DataFrame(prices, columns=list(up), index=idx[start:])
    flat = pd.DataFrame({c: 50.0 for c in up}, index=idx)
    macro = pd.DataFrame(1, index=idx, columns=list(replay.MACRO))
    return replay.make_market({"SPY": pd.concat([up, tail]), "GLD": flat, "BTC": flat}, macro, idx[start - 1:], events=[])


def test_entry_fills_next_open_and_gap_fills_at_open():
    last = 100 + .1 * 249
    m = _one_asset([(last + 1, last + 2, last + .5, last + 1.5), (last - 6, last - 5, last - 7, last - 6)] + [(last, last, last, last)] * 8, 250)
    st = replay.play(m, replay.follow_plan, CFG)
    t = st.trades[0]
    cost = replay.COST_BPS["SPY"] / 1e4
    assert t.entry_date == m.days[1] and t.entry == pytest.approx((last + 1) * (1 + cost))  # 不是决定当天的收盘价
    assert t.exit == pytest.approx((last - 6) * (1 - cost)) and t.reason == "atr_stop"  # 跳空：开盘价，不是止损价
    assert t.r < -2


def test_after_a_stop_the_plan_waits_for_a_new_high():
    last = 100 + .1 * 249
    drop = (last - 3, last - 3, last - 4, last - 3)
    m = _one_asset([(last, last + 2, last, last + 2), drop, (last, last + 1, last, last + 1), (last + 2, last + 3, last + 2, last + 3)] + [(last + 3,) * 4] * 6, 250)
    st = replay.play(m, replay.follow_plan, CFG)
    assert [t.reason for t in st.trades] == ["atr_stop", "window_end"]
    assert st.trades[1].entry_date == m.days[5]  # 第 4 天收盘才超过那笔的最高收盘价，次日进


def test_event_within_48_hours_blocks_the_plan(csv_dir):
    free = replay.load_market("D23", csv_dir, events=[])
    day = free.days[1]
    busy = replay.load_market("D23", csv_dir, events=[replay.Event(day, "FOMC")])
    name = next(k for k, v in replay.play(free, [], CFG).assets.items() if v.can_buy)
    v = replay.play(busy, [], CFG)
    assert v.event_soon and not v.assets[name].can_buy
    assert "48 小时内有大事：有" in replay.render(v) and "FOMC" not in replay.render(v)
    # 临时取消的会议，取消之后就不再拦
    gone = replay.load_market("D23", csv_dir, events=[replay.Event(day, "FOMC", cancelled=free.days[0])])
    assert not replay.play(gone, [], CFG).event_soon


def test_violations_are_rejected_unless_forced_and_then_recorded(market):
    v = replay.play(market, [], CFG)
    bad = next(k for k, a in v.assets.items() if a.can_buy)
    d = replay.Decision(orders={bad: "buy"}, probs=PROBS, mood=2)
    with pytest.raises(replay.PlanViolation, match="情绪"):
        replay.play(market, [d], CFG)
    st = replay.play(market, [replay.Decision(orders={bad: "buy"}, probs=PROBS, mood=2, force=True)], CFG)
    assert [x.names for x in st.violations] == [(bad,)]
    skipped = replay.play(market, [replay.Decision(probs=PROBS, mood=4)], CFG)
    assert bad in skipped.missed[0].names and not skipped.violations


def test_risk_never_exceeds_tier_and_cap(market):
    st = replay.play(market, replay.follow_plan, replay.Config(cap=.008, weekly_limit=-5))
    assert st.trades
    assert max(t.risk_pct for t in st.trades) <= .01 * .7 + 1e-9  # 总分 1 → 70% 档
    assert st.max_all_stopped <= .008 + 1e-9


def test_predictions_are_scored_at_the_next_fixed_node(market):
    st = replay.play(market, _skip_all, CFG)
    assert st.finished and len(st.predictions) == 3 * (replay.N_NODES - 1)
    node = [t for t in range(len(market.days)) if market.days[t] in market.nodes]
    c = market.bars["SPY"]["Close"]
    first = next(p for p in st.predictions if p.name == "SPY")
    assert first.outcome == int(c.asof(market.days[node[1]]) > c.asof(market.days[node[0]]))
    with pytest.raises(ValueError, match="概率"):
        replay.play(market, [replay.Decision(mood=4)], CFG)


def test_cli_round_trip(csv_dir, tmp_path, capsys):
    ses, trades = tmp_path / "ses", tmp_path / "trades.csv"
    trades.write_text(",".join(replay.TRADE_COLUMNS) + "\n")
    run = lambda *a: replay.main([*a, "--csv-dir", str(csv_dir), "--sessions", str(ses)])  # noqa: E731
    assert run("start", "D23", "--cap", "0.03") == 0
    assert run("start", "D23", "--cap", "0.03") == 1  # 不覆盖已有记录
    assert run("finish", "D23", "--recognized", "no") == 1  # 没走完不能揭晓
    capsys.readouterr()
    for _ in range(60):
        if run("decide", "D23", "--orders", "", "--probs", "SPY=0.6,GLD=0.5,BTC=0.4", "--mood", "4") != 0:
            break
        if "走完了" in capsys.readouterr().out:
            break
    text = (ses / "D23.json").read_text()
    assert not re.search(r"20\d\d-\d\d", text)  # 记录文件里没有真实日期
    assert run("finish", "D23", "--recognized", "no", "--trades", str(trades)) == 0
    out = capsys.readouterr().out
    assert "照计划执行" in out and "同样少的仓位" in out and "2020" in out
    assert json.loads((ses / "D23.json").read_text())["recognized"] == "no"
    assert run("summary") == 0
    assert "D23" in capsys.readouterr().out


def test_finish_appends_trades_once_in_journal_format(csv_dir, tmp_path):
    ses, trades = tmp_path / "ses", tmp_path / "trades.csv"
    trades.write_text(",".join(replay.TRADE_COLUMNS) + "\n")
    m = replay.load_market("D23", csv_dir)
    st = replay.play(m, lambda v: replace(replay.follow_plan(v), probs=PROBS), CFG)
    replay.save_session(ses / "D23.json", "D23", CFG, st.decisions)
    args = ["finish", "D23", "--recognized", "yes", "--trades", str(trades), "--csv-dir", str(csv_dir), "--sessions", str(ses)]
    assert replay.main(args) == 0 and replay.main(args) == 0
    df = pd.read_csv(trades)
    assert len(df) == len(st.trades) and set(df["mode"]) == {"replay_d23"}
    assert risk.trade_stats(df)["count"] == len(df)


def test_cases_do_not_leak_titles(capsys):
    assert replay.main(["cases"]) == 0
    out = capsys.readouterr().out
    assert "D23" in out and not re.search(r"20[12]\d|危机|加息|日元|套息|顺风|熊市|牛市", out)


def test_journal_header_matches_the_repo_file():
    from pathlib import Path

    head = (Path(__file__).parent.parent / "journal/trades.csv").read_text().splitlines()[0]
    assert head == ",".join(replay.TRADE_COLUMNS)


def test_whatif_changes_only_the_chosen_stop(market):
    """「照冲动做一遍」：那一站之前和原来一样，那一站加上动作，之后两边都照计划。"""
    st = replay.play(market, _skip_all, CFG)
    stops = [d for d in replay.stop_days(market, st.decisions, CFG)]
    assert stops[0] == 0
    base, alt = replay.whatif(market, st.decisions, CFG, stops[1], {"SPY": "buy"})
    assert base.decisions[0] == alt.decisions[0] == st.decisions[0]
    first = market.days[stops[1]]
    assert not [t for t in base.trades + alt.trades if t.entry_date <= first]
    assert any(t.name == "SPY" and t.entry_date > first for t in alt.trades)
    with pytest.raises(ValueError, match="没有停"):
        replay.whatif(market, st.decisions, CFG, stops[1] + 1 if stops[1] + 1 not in stops else stops[1] + 2, {"SPY": "buy"})


def test_whatif_cli_needs_a_finished_case_and_the_report_lists_predictions(csv_dir, tmp_path, capsys):
    ses, m = tmp_path / "ses", replay.load_market("D23", csv_dir)
    base = ["--csv-dir", str(csv_dir), "--sessions", str(ses)]
    replay.save_session(ses / "D23.json", "D23", CFG, [])
    assert replay.main(["whatif", "D23", "--day", "1", "--orders", "SPY=buy", *base]) == 1  # 没走完就不能看后面
    st = replay.play(m, lambda v: replace(_skip_all(v), note="SPY G"), CFG)
    replay.save_session(ses / "D23.json", "D23", CFG, st.decisions, "no")
    before = (ses / "D23.json").read_text()
    assert replay.main(["whatif", "D23", "--day", "1", "--orders", "SPY=buy", *base]) == 0
    assert "照冲动做" in capsys.readouterr().out and (ses / "D23.json").read_text() == before  # 不改正式记录
    assert replay.main(["finish", "D23", "--recognized", "no", *base]) == 0
    out = capsys.readouterr().out
    assert "| 第 1 天 | 60% " in out and "SPY G" in out
