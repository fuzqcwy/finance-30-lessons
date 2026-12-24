"""D19：讲义里引用的审计数字。"""

import numpy as np
import pandas as pd
import pytest

from scenarios import d19_audit as a, d19_extras as x, d19_overfit as o


def test_peeking_one_day_makes_a_fake_star():
    """随机价格里没有规律：偷看当天夏普很高，第二天执行就没了。"""
    r = np.random.default_rng(1).normal(0, .01, 5000)
    c = pd.Series(100 * np.exp(np.cumsum(r)), pd.bdate_range("2000-01-03", periods=5000))
    on = c > c.rolling(5).mean()
    peek, honest = (a.ma_rule(c, on, lag, 0)[3] for lag in (0, 1))
    assert peek > 5 and abs(honest) < .6
    for p, q, _, _ in a.PEEK.values():
        assert p[2] > 6 and q[2] < 1.5


def test_more_tries_better_champion_same_nothing_out_of_sample():
    ins, oos = zip(*(o.random_champions(n, paths=400).mean(axis=0) for n in (1, 10, 100)), strict=True)
    assert ins[0] < ins[1] < ins[2] and .4 < ins[2] < .7
    assert all(abs(v) < .15 for v in oos)


def test_real_data_does_not_always_degrade_but_champion_is_a_coin_flip():
    assert o.SPLIT["GLD"][3] > o.SPLIT["GLD"][2]
    assert o.SPLIT["SPY"][3] < o.SPLIT["SPY"][5]
    beats = [v[5] for v in o.ROLL.values()]
    assert min(beats) > .3 and max(beats) < .7


def test_layers_and_survivors():
    gains = [r for _, r, *_ in a.LAYERS]
    assert gains == sorted(gains, reverse=True) and gains[-1] > a.HOLD["2026"]
    n, alive, every = a.survivors()
    assert (n, round(alive, 3), round(every, 3)) == (53, .061, .009)


def test_years_needed():
    assert x.years_needed(.5) == pytest.approx(15.4, abs=.1)
    assert x.luck_share(.5, 3) == pytest.approx(.19, abs=.03)


@pytest.mark.parametrize("mod", [a, o, x])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
