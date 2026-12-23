"""D06 套息与去杠杆：每个讲义结论一条断言（不用 Mock）。"""

import pytest

from scenarios import d06_carry_choices as cc
from scenarios import d06_deleveraging as dl
from scenarios import d06_margin_account as ma
from scenarios import d06_real_cases as rc
from scenarios import d06_yen_carry_trade as main_line


def test_choices_match_the_main_ledger():
    """对练选项用的公式和主线账本是同一只基金：冲击后净值 8.37、杠杆 13.6x。"""
    lg = main_line.main()
    assert cc.equity_after(6, 142, -0.05) == pytest.approx(lg.entity("对冲基金").total("equity"))
    assert cc.leverage_after(6, 142, -0.05) == pytest.approx(13.63, abs=0.01)


def test_calm_year_return_includes_own_capital():
    assert cc.equity_after(6, 150, years=1) / 20 - 1 == pytest.approx(0.245)  # 不是只算利差的 20%
    assert [round(cc.equity_after(k, 150, years=1) / 20 - 1, 3) for k in cc.LEVERAGES] == [0.085, 0.245, 0.405]


def test_two_breakevens_are_different():
    assert cc.leg_breakeven() == pytest.approx(144.26, abs=0.01)
    assert cc.fund_breakeven(6) == pytest.approx(143.03, abs=0.01)
    assert cc.equity_after(6, cc.fund_breakeven(6), years=1) == pytest.approx(20)


def test_ten_times_leverage_is_wiped_out():
    assert cc.equity_after(10, 142, -0.05) < 0
    assert cc.leverage_after(10, 142, -0.05) == float("inf")
    assert cc.equity_after(2, 142, -0.05) / 20 - 1 == pytest.approx(-0.156, abs=0.001)


def test_no_choice_wins_in_every_path():
    out = dl.outcomes()
    best = {path: max(out, key=lambda k: out[k][path][0]) for path in ("直接反弹", "继续跌", "先跌后反弹")}
    assert best == {"直接反弹": "B 硬扛", "继续跌": "A 立刻减到 6x", "先跌后反弹": "A 立刻减到 6x"}
    assert out["B 硬扛"]["继续跌"][1] and out["C 卖黄金还债"]["继续跌"][1] and not out["A 立刻减到 6x"]["继续跌"][1]
    # 终点价格相同，被强平的人回不来
    assert out["B 硬扛"]["直接反弹"][0] == pytest.approx(20)
    assert out["B 硬扛"]["先跌后反弹"][0] == pytest.approx(6.75, abs=0.01)
    assert out["A 立刻减到 6x"]["先跌后反弹"][0] == pytest.approx(out["A 立刻减到 6x"]["直接反弹"][0])


def test_forced_cut_really_lands_on_target_leverage():
    f = dl.Fund().move(142, risk=-0.05)
    assert f.cut_to(6, dl.HAIRCUT).leverage == pytest.approx(6)


def test_crowding_amplifies_the_same_shock():
    drops = [-dl.spiral(n)["资产累计"] for n in (1, 25, 50, 75, 100)]
    assert drops == sorted(drops)
    assert drops[0] == pytest.approx(0.010, abs=0.001) and drops[-1] == pytest.approx(0.070, abs=0.001)
    assert dl.gain(50) == pytest.approx(0.6)
    assert drops[2] == pytest.approx(0.01 / (1 - dl.gain(50)), abs=0.004)  # g < 1 时约放大 1/(1−g) 倍


def test_real_cases_2024():
    m = rc.moves_2024()
    assert m["日经 225"]["7/31→8/5"] < m["BTC"]["7/31→8/5"] < m["标普 500"]["7/31→8/5"] < 0 < m["黄金期货"]["7/31→8/5"]
    assert rc.usdjpy_move("2024-07-10", "2024-07-30") == pytest.approx(-0.050, abs=0.001)  # 加息之前已经跌了 5%
    assert sum(rc.MOF_BN_JPY.values()) == pytest.approx(5534.8)


def test_rate_hike_alone_does_not_lift_the_yen():
    same_day = {d: b / a - 1 for d, (_, a, b) in rc.BOJ_HIKES.items()}
    assert same_day["2024-07-31"] < -0.02
    assert all(v >= 0 for d, v in same_day.items() if d.startswith("2026"))
    assert rc.cushion("2024-07")[1] == pytest.approx(0.050, abs=0.001)
    assert rc.cushion("2026-11")[1] == pytest.approx(0.023, abs=0.001)


def test_partial_liquidation_and_funding():
    need = ma.sale_to_restore(13_000, 10_000, 0.25)
    assert need == pytest.approx(1_000)
    assert (13_000 - need - (10_000 - need)) / (13_000 - need) == pytest.approx(0.25)
    assert ma.sale_to_restore(20_000, 10_000, 0.25) == 0
    assert ma.funding_drag(10, 0.0001, 30) == pytest.approx(0.09)


def test_carry_history_and_liquidation_lines():
    assert sum(v > 0 for v in rc.CARRY_YEARS.values()) == 13 and len(rc.CARRY_YEARS) == 24
    assert rc.carry_leveraged(2008, 5) == pytest.approx(-0.975)
    assert ma.trigger_drop(10, 0.005) == pytest.approx(0.0955, abs=1e-4)
    assert ma.trigger_drop(20, 0.005) == pytest.approx(0.0452, abs=1e-4)
    assert rc.HIT_20D[0.0955]["BTC"] > 5 * rc.HIT_20D[0.0955]["SPY"]


def test_extras_self_test_answers():
    from tools import fx
    assert ma.trigger_drop(3, 0.30) == pytest.approx(0.0476, abs=1e-4)
    assert fx.breakeven_spot(150, 0.01, 0.045, 1.0) == pytest.approx(144.98, abs=0.01)
    assert fx.carry_trade_pnl(15000, 0.005, 0.045, 150, 140, 1.0) / 140 == pytest.approx(-3.18, abs=0.01)
    assert 114 - 4 * (114 - 15000 / 142) == pytest.approx(80.5, abs=0.05)
    assert 6 * (120 - 15000 / 155) - 120 == pytest.approx(19.4, abs=0.05)
    assert dl.spiral(60)["资产累计"] == pytest.approx(-0.0276, abs=1e-4)
    assert dl.gain(60) == pytest.approx(0.72)
