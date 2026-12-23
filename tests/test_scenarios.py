import importlib

import pytest

SCENARIOS = [
    "d01_bank_basics",
    "d01_contrasts",
    "d01_invariant",
    "d01_holdings",
    "d02_bond_duration",
    "d03_fed_plumbing",
    "d04_exporter_forward",
    "d05_japanese_bank_fx_swap",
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
    from scenarios import d04_exporter_forward as d4f
    from tools import fx

    lg = d4f.main()
    expected = d4f.USD_RECV * fx.forward_rate(d4f.S0, d4f.R_CNY, d4f.R_USD, d4f.T)
    assert lg.entity("出口商").get("assets", "人民币存款") == pytest.approx(expected)
    # 银行用合成远期完全对冲：权益回到期初股本
    assert lg.entity("中资银行").total("equity") == pytest.approx(20, abs=1e-6)


def test_fx_swap_hedge_offsets_revaluation_loss():
    from scenarios import d05_japanese_bank_fx_swap as d5s

    jb = d5s.main().entity("日资银行")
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


def test_d01_contrasts_reserves_only_move_with_fed_liabilities():
    """D01 补充对照实验：准备金总量只在美联储负债结构变化时才变。"""
    from scenarios import d01_contrasts as dc

    lg = dc.main()
    fed = lg.entity("美联储")

    def total_reserves(tx_prefix: str) -> float:
        # 截至某一笔（含）为止，美联储负债端两家银行准备金之和
        legs = [leg for tx in lg.history[: dc.step_index(lg, tx_prefix) + 1] for leg in tx.legs]
        return sum(
            leg.amount for leg in legs
            if leg.entity == "美联储" and leg.account.startswith("准备金")
        )

    # ① 从非银买债：准备金 +100，且非银的银行存款也 +100（与 d01 ① 从银行买债不同）
    assert total_reserves("①") == 150  # 期初银行B 50 + 本笔 100
    assert lg.entity("养老金").get("assets", "银行存款（银行A）") == 70  # ② 转走 30 后
    # ② 跨行转账：准备金在 A、B 之间搬家，总量不变
    assert total_reserves("②") == 150
    # ③④ 放贷创造存款、还贷消灭存款，准备金不变
    assert total_reserves("④") == 150
    assert lg.entity("居民").get("liabilities", "银行贷款") == 30
    # ⑥ 货基买银行存单：存款变存单，准备金不变
    assert total_reserves("⑥") == 150
    assert lg.entity("银行A").get("liabilities", "存单 CD（货基）") == 20
    # ⑦ 居民取现：准备金变成流通中现钞，准备金总量 −10
    assert total_reserves("⑦") == 140
    assert fed.get("liabilities", "流通中现钞") == 10
    assert fed.total("liabilities") == 150  # 美联储资产不变 → 负债总额不变，只是换了结构


def test_d01_invariant_rejects_one_sided_entries(capsys):
    """复式记账是不变式：只记一条腿、或两个主体都只记资产，都会被引擎拒绝并回滚。"""
    from scenarios import d01_invariant as di

    lg = di.main()
    out = capsys.readouterr().out
    assert out.count("引擎拒绝") == 2
    assert len(lg.history) == 1  # 只有改正后的那笔过账成功
    assert lg.entity("商业银行").get("liabilities", "存款（企业）") == 100


def test_d01_decisions_branches_differ_only_in_who_holds_what():
    """决策 1：留准备金 / 放贷 / 从非银买债 / 从银行买债，体系准备金总量都不变，权益都不变。"""
    from scenarios import d01_decisions as dd

    branches = dd.branches()
    assert set(branches) == {"A 留着准备金", "B 放贷给企业", "C 从养老金买国债", "D 从银行B 买国债"}
    for name, lg in branches.items():
        for ent in lg.entities:
            assert lg.is_balanced(ent), (name, ent)
        assert lg.account_total("assets", "准备金") == 200, name  # 本行 100 + 银行B 100
        assert lg.entity("商业银行").get("equity", "股本") == 100, name

    def deposits(name: str) -> float:
        return branches[name].account_total("liabilities", "存款")

    assert deposits("A 留着准备金") == 0
    assert deposits("B 放贷给企业") == 100      # 贷款创造存款
    assert deposits("C 从养老金买国债") == 100  # 从非银买债也创造存款
    assert deposits("D 从银行B 买国债") == 0    # 银行间买卖只搬准备金
    bank_d = branches["D 从银行B 买国债"].entity("商业银行")
    assert bank_d.get("assets", "美联储准备金") == 0
    assert branches["B 放贷给企业"].entity("商业银行").get("assets", "美联储准备金") == 100


def test_d01_holdings_self_custody_btc_is_nobodys_liability():
    from scenarios import d01_holdings as dh

    lg = dh.main()
    you = lg.entity("你")
    assert you.get("assets", "自托管 BTC") == 1000
    assert lg.entity("交易所").get("liabilities", "欠客户 BTC") == 0
    # 入金交易所只是让准备金在两家银行之间搬家
    assert lg.account_total("assets", "准备金") == 1000


@pytest.mark.parametrize("name,banks", [
    ("d01_bank_basics", ["商业银行"]),
    ("d01_contrasts", ["银行A", "银行B"]),
])
def test_totals_tracker_reserve_identity_holds_every_step(name, banks):
    """准备金总量 = 美联储资产 − 现钞 − TGA − ON RRP − 美联储权益，每一步都成立。"""
    from scenarios._tracker import replay_totals

    lg = importlib.import_module(f"scenarios.{name}").main()
    rows = replay_totals(lg, banks)
    assert len(rows) == len(lg.history)
    for row in rows:
        assert row["准备金总量"] == pytest.approx(
            row["美联储资产"] - row["流通中现钞"] - row["TGA"] - row["ON RRP"] - row["美联储权益"]
        ), row["笔"]
    if name == "d01_bank_basics":
        assert [r["准备金总量"] for r in rows] == [0, 100, 100, 100, 100, 40]
        assert [r["活期存款总量"] for r in rows] == [0, 0, 100, 100, 100, 40]
    else:
        assert [r["准备金总量"] for r in rows] == [50, 150, 150, 150, 150, 150, 150, 140]
        assert [r["活期存款总量"] for r in rows] == [0, 100, 100, 150, 130, 130, 110, 100]


def test_d01_extras_all_subscenarios_balance_and_verify_core_claims(capsys):
    """D01 进阶深挖脚本：4 大模块全部平衡，且精确复现讲义引用的关键数字。"""
    from scenarios import d01_extras as de

    ledgers = de.main()
    assert capsys.readouterr().out
    for name, lg in ledgers.items():
        for ent in lg.entities:
            assert lg.is_balanced(ent), (name, ent)

    # 01 篇：2x Margin 强平后权益 3,000 vs 无杠杆 6,500；银行坏账核销 12 → 权益 −2 但仍有 10 准备金
    assert ledgers["margin"].entity("投资者(无杠杆)").total("equity") == pytest.approx(6_500)
    assert ledgers["margin"].entity("投资者(2x杠杆)").total("equity") == pytest.approx(3_000)
    assert ledgers["margin"].entity("投资者(2x杠杆)").total("liabilities") == pytest.approx(0)
    assert ledgers["insolvency"].entity("银行(坏账核销)").total("equity") == pytest.approx(-2)
    assert ledgers["insolvency"].entity("银行(坏账核销)").get("assets", "美联储准备金") == pytest.approx(10)
    assert ledgers["insolvency"].entity("银行(流动性挤兑)").total("equity") == pytest.approx(5)
    assert ledgers["insolvency"].entity("银行(流动性挤兑)").get("assets", "美联储准备金") == pytest.approx(0)

    # 02 篇：日终净额轧差仅划转 30；稳定币问题行减值 10 后发行方权益 −2，体系准备金始终 108
    assert ledgers["netting"].entity("Chase").get("assets", "美联储准备金") == pytest.approx(70)
    assert ledgers["netting"].entity("BofA").get("assets", "美联储准备金") == pytest.approx(130)
    assert ledgers["stablecoin"].entity("发行方").total("equity") == pytest.approx(-2)
    assert ledgers["stablecoin"].account_total("assets", "准备金") == pytest.approx(108)

    # 03 篇：放贷外流耗尽本行准备金但体系总量 160 不变；纯 QE 居民净资产 100 不变，财政直达增至 200
    assert ledgers["outflow"].entity("银行A").get("assets", "美联储准备金") == pytest.approx(0)
    assert ledgers["outflow"].account_total("assets", "准备金") == pytest.approx(160)
    assert ledgers["qe_only"].entity("居民").total("equity") == pytest.approx(100)
    assert ledgers["fiscal_direct"].entity("居民").total("equity") == pytest.approx(200)

    # 04 篇：货基四选一，CD 和私人回购不减准备金（150），新发 T-bill 和 ON RRP 减准备金至 90，且恒等式成立
    expected_res = {
        "A 买银行存单(CD)": (150, 40, 50, 0),
        "B 私人回购借给对冲基金": (150, 100, 50, 0),
        "C 买财政部新发国库券(进 TGA)": (90, 40, 110, 0),
        "D 放进美联储 ON RRP": (90, 40, 50, 60),
    }
    for label, (exp_res, exp_dep, exp_tga, exp_rrp) in expected_res.items():
        lg = ledgers[label]
        fed = lg.entity("美联储")
        res = lg.account_total("assets", "准备金", ["商业银行"])
        dep = lg.account_total("liabilities", "存款", ["商业银行"])
        tga = fed.get("liabilities", "TGA（财政部）")
        rrp = fed.get("liabilities", "ON RRP（货基）")
        assert (res, dep, tga, rrp) == (exp_res, exp_dep, exp_tga, exp_rrp), label
        assert res == pytest.approx(fed.total("assets") - tga - rrp), label

