"""D13：讲义里引用的相关性、组合风险和真实案例数字。"""

import pytest

from scenarios import d13_extras as ex, d13_portfolio_risk as pr, d13_real_cases as rc


def test_hand_correlations():
    got = [pr.corr(pr.DAYS_A, v) for v in pr.PAIRS.values()]
    assert got == pytest.approx([1, -1, 0])


def test_three_one_r_positions():
    assert pr.combined(0) == pytest.approx(1.732, abs=.001)
    assert pr.combined(.85) == pytest.approx(2.846, abs=.001)
    assert pr.combined(.9) == pytest.approx(2.898, abs=.001)  # 旧讲义写成 2.88
    assert pr.combined(1) == pytest.approx(3)
    assert pr.independent_bets(0) == pytest.approx(3) and pr.independent_bets(.9) < 1.1


def test_falling_together_with_low_correlation():
    a, b = pr.crash_window()
    assert len(a) == len(b) == 60
    assert abs(pr.corr(a, b)) < .15 and sum(a[-5:]) == pytest.approx(-8) and sum(b[-5:]) == pytest.approx(-12)


def test_equal_dollars_is_mostly_a_btc_bet():
    s = pr.risk_share({"SPY": 1 / 3, "GLD": 1 / 3, "BTC": 1 / 3})
    assert s["BTC"] > .8 and sum(s.values()) == pytest.approx(1)


def test_real_cases_contradict_the_slogan():
    assert max(rc.MAR_2020_END.values()) < .6
    assert rc.BAD_WEEKS["GLD"][0] > rc.BAD_WEEKS["GLD"][2]
    spy = [v[1] for v in rc.TIGHT_YEARS.values()]
    assert min(spy) < -.15 and max(spy) > .3
    assert rc.BOND_HEDGE["2003–2021"][1] > .8 > .5 > rc.BOND_HEDGE["2022–2026"][1]


def test_estimation_error_shrinks_with_sample():
    w = [hi - lo for lo, hi in (ex.estimate_range(0, n, trials=2000) for n in (12, 60, 250))]
    assert w[0] > w[1] > w[2] and w[1] == pytest.approx(.5, abs=.05)


@pytest.mark.parametrize("mod", [pr, rc, ex])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
