import importlib

import pytest

SCENARIOS = [
    "d01_bank_basics",
    "d02_japanese_bank_fx_swap",
    "d03_exporter_forward",
    "d04_corporate_usd_debt",
    "d05_nonbank_plumbing",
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
    from scenarios import d02_japanese_bank_fx_swap as d2

    jb = d2.main().entity("日资银行")
    net = jb.get("equity", "汇兑损益") + jb.get("equity", "衍生品收益")
    assert jb.get("equity", "汇兑损益") < -900
    assert abs(net) < 20
