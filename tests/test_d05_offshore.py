"""D05 离岸美元与货币错配：每个讲义结论一条断言（不用 Mock）。"""

import pytest

from scenarios import d05_corporate_usd_debt as corp
from scenarios import d05_dollar_stress as ds
from scenarios import d05_extras as ex
from scenarios import d05_japanese_bank_fx_swap as jb
from scenarios import d05_lifer_choices as lc
from scenarios import d05_offshore_layers as ol
from scenarios import d05_swap_line as sl


def test_offshore_layers_reserves_never_move():
    out = ol.main()
    rows = dict(out["rows"])
    assert {r["准备金"] for r in rows.values()} == {100}
    assert rows["②"]["离岸美元存款"] == pytest.approx(18) and rows["②"]["东京银行存放代理行"] == pytest.approx(10)
    assert out["shortfall"] == pytest.approx(8)
    assert rows["⑤"]["美国银行存款"] == pytest.approx(98)          # 代理行放贷创造了 8 的存款


def test_fx_swap_hedge_nets_in_both_directions():
    for s1, sign in ((140, -1), (160, 1)):
        e = jb.main(s1=s1).entity("日资银行")
        fx_pnl, deriv = e.get("equity", "汇兑损益"), e.get("equity", "衍生品收益")
        assert fx_pnl * sign > 0 and deriv * sign < 0
        assert abs(fx_pnl + deriv) < 1.0


def test_lifer_choices_and_basis():
    assert lc.hedge_cost() == pytest.approx(0.0376, abs=1e-4)
    assert lc.hedged() == pytest.approx(0.0070, abs=1e-4)
    assert lc.hedged(0.035) < 0
    assert lc.hedge_cost(-0.008) - lc.hedge_cost(-0.003) == pytest.approx(0.005, abs=2e-4)
    assert lc.unhedged_breakeven_vs_jgb() == pytest.approx(144.98, abs=0.01)
    best = {s: max(lc.choices(s), key=lc.choices(s).get) for s in lc.END_SPOTS}
    assert best == {135.0: "日债", 150.0: "不对冲美债", 165.0: "不对冲美债"}
    real = lc.real_hedged()
    assert real["2021-12"]["对冲后美债"] > real["2021-12"]["日债"]
    assert real["2023-10"]["对冲后美债"] < 0
    assert real["2026-11/12"]["对冲后美债"] < real["2026-11/12"]["日债"]


def test_corporate_mismatch_and_ccs():
    lg = corp.main()
    assert lg.entity(corp.CORPS[0]).total("equity") == pytest.approx(88.4, abs=0.05)
    eq, de = corp.equity_and_de(0.20)
    assert eq == pytest.approx(56) and de == pytest.approx(15.43, abs=0.01)
    assert corp.equity_and_de(200 / 720)[0] == pytest.approx(0, abs=1e-9)
    down = corp.main(s1=6.48)
    assert down.entity(corp.CORPS[0]).total("equity") > 200        # 美元贬值，甲反而受益
    assert down.is_balanced(corp.CORPS[2])


def test_swap_line_expands_fed_and_reserves():
    rows = dict(sl.main()["rows"])
    assert rows["①"]["美联储资产"] == pytest.approx(1100) and rows["①"]["准备金"] == pytest.approx(1000)
    assert rows["②"]["准备金"] == pytest.approx(1100)
    assert rows["③"]["日资银行持有美债"] == pytest.approx(100) and rows["③"]["日资银行欠交易商美元"] == pytest.approx(0)


def test_dollar_stress_snapshots():
    m = ds.dash_moves()
    assert m["广义美元指数"][0] == pytest.approx(0.076, abs=0.001)
    assert m["GLD"][0] < 0 and m["GLD"][1] > 0                      # 先跌后修复
    assert m["BTC"][0] == pytest.approx(-0.373, abs=0.001)
    assert ds.korea()["1 亿美元债务折成韩元的倍数"] == pytest.approx(2.19, abs=0.01)
    assert ds.SWPT["2008-12-17"] > ds.SWPT["2020-05-27"] > 4000


def test_extras():
    oc = ex.offshore_chain()
    assert oc["离岸美元存款"] == pytest.approx(10 / 0.6, rel=1e-6)
    assert oc["存放美国代理行"] == pytest.approx(10 / 3, rel=1e-6)
    assert oc["期限匹配检查"] == pytest.approx(0, abs=1e-6)        # 资产 = 负债
    assert ex.offshore_chain(stay=0.0)["离岸美元存款"] == pytest.approx(10)
    fg = ex.funding_gap_2008()
    assert fg["资金缺口"] == pytest.approx(30) and fg["甩卖损失"] == pytest.approx(10 / 3)
    rc = ex.roll_cost()
    assert rc[0] == pytest.approx(0.0376, abs=1e-4) and rc[-1] == pytest.approx(0.0426, abs=1e-4)
    assert ex.short_swap_cost(7, -0.03) == pytest.approx(0.0649, abs=1e-4)
    assert ex.short_swap_cost(7, -0.003) < ex.short_swap_cost(7, -0.03)
    fv = ex.fima_vs_sell()
    assert fv["A 市场抛售"]["准备金"] == pytest.approx(900) and fv["B FIMA 回购"]["美联储资产"] == pytest.approx(1100)
    ej = ex.eur_vs_jpy()
    assert ej["欧元投资者"][0] < ej["日元投资者"][0]
    re = ex.real_eur_vs_jpy()
    assert re["2023-10"]["欧元投资者对冲后美债"] > re["2023-10"]["德国 10Y"] > 0 > re["2023-10"]["日元投资者对冲后美债"]
    assert ex.basis_from_quote(lc.forward()) == pytest.approx(lc.BASIS, abs=1e-6)
    assert ex.basis_from_quote(148.40) < lc.BASIS
    assert ex.hedge_ratio(0.5, 135) == pytest.approx((lc.hedged() + lc.unhedged(135)) / 2)
    c = ex.ccs_margin_call(-0.10)
    assert c["追加保证金"] == pytest.approx(72) and c["现金缺口"] == pytest.approx(42)
    assert ex.covenant_trigger() == pytest.approx(0.0648, abs=1e-4)
    assert corp.equity_and_de(ex.covenant_trigger())[1] == pytest.approx(5.0)
    assert ex.natural_hedge(100) == pytest.approx(0)
