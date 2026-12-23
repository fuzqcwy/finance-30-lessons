"""D04 汇率与远期锁汇：每个讲义结论一条断言（不用 Mock）。"""

import pytest

from tools import fx
from scenarios import d04_exporter_forward as exp
from scenarios import d04_extras as ex
from scenarios import d04_forward_not_forecast as nf
from scenarios import d04_hedge_choices as hc


def test_exporter_locks_10F_in_both_directions():
    f = fx.forward_rate(exp.S0, exp.R_CNY, exp.R_USD, exp.T)
    for s1 in (6.90, 7.50):
        lg = exp.main(s1=s1)
        assert lg.is_balanced("出口商") and lg.is_balanced("中资银行")
        assert lg.entity("出口商").total("equity") == pytest.approx(10 * f, abs=1e-6)
        assert lg.entity("中资银行").total("equity") == pytest.approx(20, abs=1e-6)


def test_forward_table_signs():
    rows = {label[:1]: (f, pts) for label, f, pts in nf.table()}
    assert rows["①"][0] == pytest.approx(7.1644, abs=1e-4) and rows["①"][1] == pytest.approx(-356, abs=1)
    assert rows["②"][1] < rows["①"][1] and rows["③"][1] < rows["②"][1]   # 期限越长贴水越深
    assert rows["④"][1] == pytest.approx(0)
    assert rows["⑤"][1] == pytest.approx(358, abs=1)                       # 利差反转变升水
    assert rows["⑥"][1] == pytest.approx(-130, abs=1)
    assert rows["⑦"][1] > 0                                                # 低息欧元远期升水


def test_arbitrage_zero_only_at_cip():
    fair = fx.forward_rate(nf.S0, nf.R_CNY, nf.R_USD, nf.T)
    assert nf.arbitrage_profit(fair) == pytest.approx(0, abs=1e-9)
    assert nf.arbitrage_profit(7.25) == pytest.approx(0.865, abs=1e-3)
    assert nf.arbitrage_profit(7.10) > 0


def test_forward_as_forecast_fails():
    cases = nf.real_cases()
    assert [c["hit"] for c in cases] == [False, False, True]
    assert cases[0]["fwd"] == pytest.approx(124.35, abs=0.01)
    assert cases[2]["miss"] == pytest.approx(0.068, abs=0.001)


def test_hedge_choices_no_free_lunch():
    pv, fv = hc.premium()
    assert pv == pytest.approx(0.4341, abs=1e-4) and fv > pv
    low, mid, high = (hc.outcomes(s) for s in hc.SPOTS)
    assert max(low, key=low.get) == "3M 远期"
    assert max(high, key=high.get) == "不锁汇"
    assert min(mid, key=mid.get) == "买美元看跌期权"          # 汇率不动时期权费白付
    assert hc.option_beats_forward_above() == pytest.approx(7.2080, abs=1e-4)
    assert hc.premium(vol=0.08)[0] > pv > hc.premium(vol=0.03)[0]


def test_put_call_parity_and_zero_cost_collar():
    k2 = ex.zero_cost_call_strike()
    put = hc.gk_put(hc.S0, hc.STRIKE, hc.R_CNY, hc.R_USD, hc.T, hc.VOL)
    assert hc.gk_call(hc.S0, k2, hc.R_CNY, hc.R_USD, hc.T, hc.VOL) == pytest.approx(put, abs=1e-9)
    assert k2 == pytest.approx(7.2299, abs=1e-4)
    assert ex.collar_outcome(6.90, hc.STRIKE, k2) == pytest.approx(71.0)
    assert ex.collar_outcome(7.50, hc.STRIKE, k2) == pytest.approx(10 * k2)


def test_mtm_zero_at_inception_and_signs():
    assert ex.forward_mtm(hc.S0, hc.T) == pytest.approx(0, abs=1e-9)
    assert ex.forward_mtm(6.90, 0.125) > 0 > ex.forward_mtm(7.50, 0.125)
    assert ex.forward_mtm(7.20, 0.125) == pytest.approx(-0.1769, abs=1e-4)   # 即期不动也有浮亏


def test_extras_misc():
    assert ex.cross_rate(1.10, 150) == pytest.approx(165)
    assert ex.conversion_cost(1000, 0.08) == pytest.approx(40)
    d, simple, dc, pts = ex.term_structure()[-1]
    assert dc < simple                                     # 美元 ACT/360 让贴水更深
    assert ex.ndf_settlement_usd(hc.forward(), 6.90) > 0 > ex.ndf_settlement_usd(hc.forward(), 7.50)
    assert ex.partial_hedge(6.90, 0.5) == pytest.approx((71.6436 + 69.0) / 2, abs=1e-3)


def test_my_fx_exposure_real_snapshots():
    from scenarios import d04_my_fx_exposure as me
    j, g = me.japan(), me.gold_vs_dollar()
    assert j["HEWJ（对冲）"] == pytest.approx(0.707, abs=0.001)
    assert j["EWJ（不对冲）"] == pytest.approx(0.107, abs=0.001)
    assert j["日元兑美元"] == pytest.approx(-0.287, abs=0.001)
    assert g["GLD"] > 0 and g["广义美元指数"] > 0            # 美元强、黄金也强：反例


def test_real_case_2022_midlife_worse_than_final():
    mtm, gap = ex.real_case_2022_mtm()
    assert mtm == pytest.approx(-7.95, abs=0.05)
    assert gap == pytest.approx(4.382, abs=1e-3)
    assert -mtm > gap          # 期中浮亏比最终机会成本更吓人
