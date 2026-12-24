"""D15：讲义里引用的工具对比数字。"""

import numpy as np
import pytest

from scenarios import d15_extras as ex, d15_real_cases as rc, d15_vehicles as v


def test_round_trip_costs_more_with_daily_reset():
    assert v.leveraged_etf(v.TWO_DAY, 1) == pytest.approx(0)
    assert v.leveraged_etf(v.TWO_DAY, 3) == pytest.approx(-.0545, abs=1e-4)


def test_same_five_percent_two_paths():
    assert v.total(v.CHOP) == pytest.approx(.05) == v.total(v.TREND)
    chop, trend = v.leveraged_etf(v.CHOP, 3), v.leveraged_etf(v.TREND, 3)
    assert chop == pytest.approx(.084, abs=.001) and trend == pytest.approx(.157, abs=.001)
    assert trend > .15 > chop  # 损耗看路径，不是「一定亏」


def test_perp_survives_chop_but_not_a_round_trip_dip():
    r, day = v.perp(v.CHOP, 5, .0003)
    assert day is None and r == pytest.approx(.158, abs=.001)
    dip = [-.10, -.1112, .125, 1 / (.9 * .8888 * 1.125) - 1]
    assert v.total(dip) == pytest.approx(0, abs=1e-9)
    assert v.perp(dip, 5, .0001) == (-1.0, 2)


def test_futures_notional_is_far_bigger_than_the_old_lesson_said():
    m, p = v.FUTURES["黄金（GC）"]
    assert m * p > 350_000


def test_leverage_did_not_go_to_zero_but_flat_years_hurt():
    assert rc.TOTAL["TQQQ"][0] > rc.TOTAL["QQQ"][0] > 1 and rc.TOTAL["TQQQ"][1] < -.8
    assert rc.YEARS[2018][0] > -.01 and rc.YEARS[2018][1] < -.15 and rc.FLAT[1] < -.1


@pytest.mark.parametrize("mod", [v, rc, ex])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out


def test_decay_formula_matches_simulation_and_real_years():
    r = np.random.default_rng(0).normal(0, .25 / 252**.5, (4000, 252))
    idx, lev = (1 + r).prod(1) - 1, (1 + 3 * r).prod(1) - 1
    est = np.array([ex.estimate(i, 3, .25) for i in idx])
    assert np.median((1 + lev) / (1 + est)) == pytest.approx(1, abs=.01)
    assert ex.estimate(0, 3, .25) == pytest.approx(-.171, abs=.001)
    assert ex.estimate(0, 2, .25) == pytest.approx(ex.estimate(0, -1, .25))
    for vol, q, t, n in ex.REAL.values():
        assert t < ex.estimate(q, 3, vol, n)  # 真实的总是更低：还有费用和借钱的利息
