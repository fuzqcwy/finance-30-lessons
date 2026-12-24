"""D18：讲义里引用的仓位数字，全部由 tools/risk.py 算出。"""

import pytest

from scenarios import d18_real_cases as rc, d18_sizing as s


def test_third_trade_table():
    want = {.1: (.0058, 29.17, .0167, .0258), .5: (.0035, 17.5, .0196, .0235), .85: (.0026, 12.96, .0216, .0226)}
    for corr, (risk, units, eq, total) in want.items():
        r = s.third_trade(corr)
        assert (r["final_risk_pct"], r["post_effective_risk_pct"], r["all_stopped_pct"]) == pytest.approx((risk, eq, total), abs=1e-4)
        assert r["units"] == pytest.approx(units, abs=.01)


def test_first_trade_always_gets_the_most_and_cap_never_binds():
    for corr in (.1, .5, .85, 1.0):
        got = s.in_order(corr)
        assert got[0] == pytest.approx(.01) and got == sorted(got, reverse=True)
        assert sum(got) < .03  # 直接相加都到不了 3%，等效风险更到不了
    assert s.in_order(.85) == pytest.approx([.01, .0054, .0037], abs=1e-4)
    assert s.bad_day(s.in_order(.5), [2, 2, 2]) == pytest.approx(-.0433, abs=1e-4)


def test_exercises():
    from tools.risk import correlation_adjusted_units

    r = correlation_adjusted_units(50_000, .01, 330, 316, [.007], [.2], macro_mult=.7)
    assert r["units"] == pytest.approx(20.83, abs=.01)


def test_equal_dollars_is_mostly_btc_risk():
    risk = {k: 30_000 * d / p for k, (p, d) in rc.NOW.items()}
    assert risk["IBIT"] / sum(risk.values()) == pytest.approx(.63, abs=.01)
    fixed = [a for a, _ in rc.TOUCH.values()]
    atr = [b for _, b in rc.TOUCH.values()]
    assert max(fixed) / min(fixed) > 5 and max(atr) / min(atr) < 1.3


def test_kelly_with_a_wrong_win_rate():
    assert s.kelly(.5, 1.5) == pytest.approx(2 * s.kelly(.45, 1.5))
    right, wrong = s.simulate(s.kelly(.45, 1.5), .45, 1.5), s.simulate(s.kelly(.5, 1.5), .45, 1.5)
    assert wrong[0] < right[0] / 2 and wrong[1] < -.9 and right[1] < -.6


@pytest.mark.parametrize("mod", [s, rc])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
