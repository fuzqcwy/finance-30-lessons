"""D20：讲义里引用的体检数字，以及「尺子」本身对不对。"""

import numpy as np
import pandas as pd
import pytest

from scenarios import d17_expectancy, d20_checkup as c
from tools.backtest import run_trend_backtest


def test_rulers_give_three_different_answers():
    spy, gld, btc = (c.MAIN[k] for k in ("SPY", "GLD", "BTC"))
    assert spy[0][0] < spy[2][0] and spy[0][1] == spy[2][1]  # 年化输给同样少的仓位，回撤一样
    assert abs(gld[0][2] - gld[2][2]) < .05
    assert btc[0][2] > btc[2][2] and btc[4] < 100
    assert spy[0][0] == pytest.approx(c.CASH["SPY"], abs=.002)  # 赚的全是利息


def test_subperiods_and_layer1():
    wins = {k: sum(a > b for a, b, _ in rows.values()) for k, rows in c.SUB.items()}
    assert wins == {"SPY": 0, "GLD": 2, "BTC": 3}
    assert all(p < .95 for *_, p in c.LAYER1.values())
    assert all(abs(real - flat) <= .05 for real, flat, *_ in c.LAYER1.values())


def test_trade_counts_agree_with_d17():
    for k, (*_, n) in c.MAIN.items():
        assert d17_expectancy.TRADES[k][0] == n
        assert c.LOSS[k][2] == pytest.approx(d17_expectancy.TRADES[k][7])


def test_same_exposure_ruler_is_fair():
    """一直拿 w 仓位的夏普应和一直满仓相同，差别只在仓位大小。"""
    rng = np.random.default_rng(3)
    s = pd.Series(100 * np.exp(np.cumsum(rng.normal(.0004, .01, 2500))), pd.bdate_range("2010-01-04", periods=2500))
    r = run_trend_backtest(s, fee_bps=0, slippage_bps=0)
    assert 0 < r["avg_exposure"] < 1
    assert r["same_exposure"]["sharpe"] == pytest.approx(r["hold"]["sharpe"], abs=1e-6)


def test_tax_deferral():
    assert c.after_tax(.106, 20, .15, False) == pytest.approx(.098, abs=.0005)
    assert c.after_tax(.087, 20, .32, True) == pytest.approx(.059, abs=.0005)


def test_script_runs(capsys):
    c.main()
    assert "###" in capsys.readouterr().out
