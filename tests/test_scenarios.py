import importlib

import pytest

SCENARIOS = [
    "d01_bank_basics",
    "d02_bond_duration",
    "d02_nonbank_plumbing",
    "d03_exporter_forward",
    "d04_japanese_bank_fx_swap",
    "d05_corporate_usd_debt",
    "d06_yen_carry_trade",
]


@pytest.mark.parametrize("name", SCENARIOS)
def test_scenario_runs_and_every_entity_balances(name, capsys):
    lg = importlib.import_module(f"scenarios.{name}").main()
    assert capsys.readouterr().out
    for ent in lg.entities:
        assert lg.is_balanced(ent), ent


def test_exporter_locks_forward_rate_regardless_of_spot():
    from scenarios import d03_exporter_forward as d3
    from tools import fx

    lg = d3.main()
    expected = d3.USD_RECV * fx.forward_rate(d3.S0, d3.R_CNY, d3.R_USD, d3.T)
    assert lg.entity("出口商").get("assets", "人民币存款") == pytest.approx(expected)
    # 银行用合成远期完全对冲：权益回到期初股本
    assert lg.entity("中资银行").total("equity") == pytest.approx(20, abs=1e-6)


def test_fx_swap_hedge_offsets_revaluation_loss():
    from scenarios import d04_japanese_bank_fx_swap as d4

    jb = d4.main().entity("日资银行")
    net = jb.get("equity", "汇兑损益") + jb.get("equity", "衍生品收益")
    assert jb.get("equity", "汇兑损益") < -900
    assert abs(net) < 20


def test_fed_purchase_is_an_asset_swap_for_the_bank():
    """美联储买国债只是把银行的国债换成准备金，不会凭空增加银行的股本。"""
    from scenarios import d01_bank_basics as d1

    lg = d1.main()
    qe = next(tx for tx in lg.history if tx.description.startswith("①"))
    bank_legs = {(leg.side, leg.account): leg.amount for leg in qe.legs if leg.entity == "商业银行"}
    assert bank_legs == {("assets", "国债"): -100, ("assets", "美联储准备金"): 100}
    bank = lg.entity("商业银行")
    assert bank.get("assets", "美联储准备金") == 40  # ⑤ RRP 抽走 60
    assert bank.get("equity", "股本") == 100


def test_bond_duration_scenario_rate_shock_hurts_long_duration_more():
    """利率上行 +100bp 时，30Y 长债基金跌幅显著大于 2Y 短债基金，杠杆银行权益受重创。"""
    from scenarios import d02_bond_duration as d2b

    lg = d2b.main()
    short_fund = lg.entity("短债基金(2Y)")
    long_fund = lg.entity("长债基金(30Y)")
    bank = lg.entity("商业银行(10Y杠杆)")

    # 第 2 笔为 +100bp 冲击，记录其权益变动
    shock_tx = next(tx for tx in lg.history if "+100bp" in tx.description)
    shock_pnl = {
        leg.entity: leg.amount
        for leg in shock_tx.legs
        if leg.side == "equity"
    }
    assert shock_pnl["长债基金(30Y)"] < shock_pnl["短债基金(2Y)"] < 0
    assert abs(shock_pnl["商业银行(10Y杠杆)"]) > 5.0  # 10 股本里亏掉一半以上
    assert short_fund.total("equity") > 0 and long_fund.total("equity") > 0 and bank.total("equity") > 0
