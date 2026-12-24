"""D08：讲义里引用的 PE、永续公式、贴现率情景和真实案例数字。"""

import pytest

from scenarios import d08_discount_rate as dr, d08_real_cases as rc, d08_share_value as sv
from tools import pricing


def test_eps_price_and_pe_chain():
    assert sv.eps() == pytest.approx(1.0)
    p = sv.perpetuity_price(sv.eps(), .09, .06)
    assert p == pytest.approx(20.0)
    assert sv.implied_growth(p / sv.eps(), .09) == pytest.approx(.06)
    with pytest.raises(ValueError):
        sv.perpetuity_price(1, .05, .06)


def test_perpetuity_equals_long_dcf_from_engine():
    """永续公式和 tools.pricing 的 DCF（含终值）是同一个算法。"""
    cf = [.6 * 1.06**t for t in range(5)]
    assert pricing.dcf_value(cf, .09, .06) == pytest.approx(20.0)
    assert sv.finite_value(1, .09, .06, 5) == pytest.approx(pricing.dcf_value(cf, .09))


def test_most_of_the_price_comes_from_far_future():
    assert sv.finite_value(1, .09, .06, 10) / 20 == pytest.approx(.243, abs=.001)


def test_rate_cut_can_raise_or_crush_the_same_stock():
    base = dr.case_price("起点")[1]
    chg = {k: dr.case_price(k)[1] / base - 1 for k in dr.CASES}
    assert chg["A 通胀回落，美联储从容降息"] == pytest.approx(.5)
    assert chg["B 恐慌中降息：ERP 涨得更多"] == pytest.approx(-.4)
    assert chg["C 恐慌中降息，利润也掉了"] == pytest.approx(-.6)
    assert chg["D 经济过热：利率和利润一起涨"] == pytest.approx(.1)


def test_faster_growth_means_longer_duration():
    assert dr.equity_duration(.06) == pytest.approx(33.3, abs=.1)
    assert dr.rate_shock(.06, .01) == pytest.approx(-.25)
    assert dr.rate_shock(.03, .01) == pytest.approx(-.143, abs=.001)


def test_2008_rate_cut_was_eaten_by_risk_premium():
    d = rc.decompose(2007, 2008)
    assert d["无风险利率"] == pytest.approx(-.0181) and d["ERP"] == pytest.approx(.0206)
    assert d["价格"] == pytest.approx(-.385, abs=.001)
    # 价格 = 盈利 × PE，对每一段都成立
    for a, b in ((2007, 2008), (2021, 2022), (2024, 2025)):
        x = rc.decompose(a, b)
        assert (1 + x["盈利"]) * (1 + x["PE"]) - 1 == pytest.approx(x["价格"])


def test_event_evidence_does_not_support_the_slogan():
    n, ind, share, other = rc.EVENT["2022–2026"]
    assert abs(share - other) < .05 and ind < n


@pytest.mark.parametrize("mod", [sv, dr, rc])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "|" in capsys.readouterr().out


def test_extras_curve_lags_and_valuation_table(capsys):
    from scenarios import d08_extras as ex

    lags = [ex.months_between(a, r) for a, _, r in ex.INVERSIONS if r]
    assert (min(lags), max(lags)) == (11, 19) and ex.INVERSIONS[-1][2] is None
    assert ex.TEN_YEAR["高"][1] < ex.TEN_YEAR["低"][1] and abs(ex.CORR["1 年"][0]) < abs(ex.CORR["10 年"][0])
    ex.main()
    assert "至 2026-11 没有" in capsys.readouterr().out
