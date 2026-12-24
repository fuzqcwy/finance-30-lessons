"""D10：讲义里引用的机会成本、水平与变化、事件检验和买家数字。"""

import pandas as pd
import pytest

from scenarios import d10_extras as ex, d10_opportunity_cost as oc, d10_real_cases as rc
from tools import pricing


def test_breakeven_grows_with_real_yield():
    assert oc.tips_growth(.02) == pytest.approx(1.219, abs=.001)
    assert oc.tips_growth(.03) == pytest.approx(1.344, abs=.001)


def test_level_correlation_can_flip_while_change_relation_is_perfect():
    level, change = oc.toy_correlations()
    assert level > .9 and change == pytest.approx(-1)


def test_event_study_reproduces_toy_relation():
    """同一套引擎用在人造数据上：利率升的月份，金价涨得比其他月份少。"""
    y, g = oc.toy_series(60)
    idx = pd.date_range("2020-01-03", periods=60, freq="W-FRI")
    e = pricing.event_study(pd.Series(y, idx, name="DFII10"), pd.Series(g, idx, name="GLD"), 1, .3)
    assert e["event_median"] < e["other_median"] and e["events"] + e["others"] == 59


def test_change_relation_survived_2022_but_does_not_predict():
    a, b = rc.UP_SAME["2004–2021"], rc.UP_SAME["2022–2026"]
    assert a[2] - a[4] > .2 and b[2] - b[4] > .2
    n = rc.UP_NEXT["全部"]
    assert abs(n[2] - n[4]) < .1
    assert rc.CORR["2004–2021"][0] < 0 < rc.CORR["2022–2026"][0]


def test_buyers_swapped_in_2025():
    assert rc.BUYERS[2025][0] < rc.BUYERS[2024][0] and rc.BUYERS[2025][1] > 0 > rc.BUYERS[2024][1]
    assert sum(rc.Q3_2026.values()) < rc.Q3_2026_TOTAL


def test_carry_costs():
    assert ex.etf_ounces(10) == pytest.approx(.961, abs=.001)
    assert ex.futures_price(6) == pytest.approx(4080)


@pytest.mark.parametrize("mod", [oc, rc, ex])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
