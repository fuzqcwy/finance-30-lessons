"""D17：讲义里引用的均线检验与期望值。"""

import pytest

from scenarios import d17_expectancy as e, d17_ma_filter as f


def test_only_spy_volatility_passes_the_rule_written_in_advance():
    """事先写好的标准：每个子时段里，之下的波动都是之上的 1.3 倍以上。"""
    passed = {k: all(vb >= 1.3 * va for _, _, va, vb, _ in rows.values()) for k, rows in f.SUB.items()}
    assert passed == {"SPY": True, "GLD": False, "BTC": False}


def test_return_claim_flips_with_the_period():
    same = {k: all(b < a for a, b, *_ in rows.values()) for k, rows in f.SUB.items()}
    assert same == {"SPY": False, "GLD": False, "BTC": True}
    assert all(lo < 0 < hi for _, _, (lo, hi), _ in f.BOOT.values())  # 收益差都分不清
    assert f.BOOT["SPY"][3][0] > 1.5


def test_filter_beats_same_exposure_drawdown_only_on_spy():
    dd = {k: (flt[1], same[1]) for k, (flt, _, same, _) in f.FILTER.items()}
    assert dd["SPY"][0] > dd["SPY"][1] and dd["GLD"][0] < dd["GLD"][1] and dd["BTC"][0] < dd["BTC"][1]


def test_expectancy_and_streaks():
    assert e.expectancy(.7, .5, 1.5) == pytest.approx(-.10)
    assert e.expectancy(.4, 2.2, 1.0) == pytest.approx(.28)
    assert e.expectancy(.5, 1.2, 1.0) - .12 == pytest.approx(-.02)
    assert e.streak_probability(.57, 4, 20) == pytest.approx(.65, abs=.02)
    for n, w, r, a, b, *_ in e.TRADES.values():
        assert e.expectancy(w, a, -b) == pytest.approx(r, abs=.02)


@pytest.mark.parametrize("mod", [e, f])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
