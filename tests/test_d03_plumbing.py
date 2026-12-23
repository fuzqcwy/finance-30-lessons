"""D03 美联储流动性管道：主线、平行宇宙与 QT 场景的断言测试。"""

import pytest


def test_d03_who_buys_bills_reserves_depend_on_funding_source():
    """D03 M2：发债的钱都进 TGA；从准备金付款则准备金 −100，从 ON RRP 付款则准备金不变。"""
    from scenarios import d03_who_buys_bills as dw
    from scenarios._tracker import replay_totals

    branches = dw.branches()
    expected = {  # (准备金, 银行存款, TGA, ON RRP, 交易商资产)
        "A 货基用银行存款买": (700, 600, 200, 100, 10),
        "B 货基撤出 RRP 买": (800, 700, 200, 0, 10),
        "C 银行用准备金自己买": (700, 700, 200, 100, 10),
        "D 交易商接盘+回购融资": (800, 700, 200, 0, 110),
    }
    assert set(branches) == set(expected)
    for name, lg in branches.items():
        for ent in lg.entities:
            assert lg.is_balanced(ent), (name, ent)
        row = replay_totals(lg, ["商业银行"])[-1]  # 逐笔校验准备金恒等式
        got = (row["准备金总量"], row["活期存款总量"], row["TGA"], row["ON RRP"],
               lg.entity("一级交易商").total("assets"))
        assert got == expected[name], name
        assert lg.entity("美联储").total("assets") == 1000, name  # 美联储资产始终不变


def test_d03_qt_rolloff_hits_reserves_only_when_rrp_is_not_the_source():
    """D03 M3：QT 到期不续先由 TGA 吸收；再融资由存款买 → 准备金 −100，由 RRP 买 → 准备金不变。"""
    from scenarios import d03_qt_rolloff as dq
    from scenarios._tracker import replay_totals

    for source, reserves, rrp in [("存款", [800, 800, 700], [100, 100, 100]),
                                  ("RRP", [800, 800, 800], [100, 100, 0])]:
        lg = dq.run(source)
        rows = replay_totals(lg, ["商业银行"])
        assert [r["准备金总量"] for r in rows] == reserves, source
        assert [r["ON RRP"] for r in rows] == rrp, source
        assert [r["美联储资产"] for r in rows] == [1000, 900, 900], source
        assert [r["TGA"] for r in rows] == [100, 0, 100], source


def test_d03_fed_plumbing_totals_path():
    """D03 主线：准备金 800 → 700（发债）→ 800（RRP 回流）→ 800（基差交易不动准备金）→ 850（财政支出）。"""
    from scenarios import d03_fed_plumbing as dp
    from scenarios._tracker import replay_totals

    rows = replay_totals(dp.main(), ["商业银行"])
    assert [r["准备金总量"] for r in rows] == [800, 700, 800, 800, 850]
    assert [r["TGA"] for r in rows] == [100, 200, 200, 200, 150]
    assert [r["ON RRP"] for r in rows] == [100, 100, 0, 0, 0]


def test_d03_who_buys_bills_mmf_cost_of_each_choice():
    """对练决策 1：每个选项都有代价——留在 RRP 每年少拿 0.15，放银行存款少拿 0.65（示例利率）。"""
    from scenarios import d03_who_buys_bills as dw

    income = dw.mmf_income()
    assert income["撤出 RRP 买国库券"] - income["留在 ON RRP"] == pytest.approx(0.15)
    assert income["撤出 RRP 买国库券"] - income["放在银行存款"] == pytest.approx(0.65)


def test_d03_extras_all_subscenarios_balance_and_identity_holds(capsys):
    """D03 进阶脚本：每个子场景每个主体都平衡，且每一笔都满足准备金恒等式（_tracker 内置校验）。"""
    from scenarios import d03_extras as de
    from scenarios._tracker import replay_totals

    ledgers = de.main()
    assert capsys.readouterr().out
    for name, lg in ledgers.items():
        for ent in lg.entities:
            assert lg.is_balanced(ent), (name, ent)
        replay_totals(lg, ["商业银行"])  # 恒等式不成立会抛 ValueError


def test_d03_extras_debt_ceiling_rebuild_hurts_more_when_rrp_is_empty():
    """01 篇：花 TGA 90 → 准备金 +90；重建 100 时 RRP 有钱只少 30，RRP 已空少 100。"""
    from scenarios import d03_extras as de
    from scenarios._tracker import replay_totals

    dc = de.debt_ceiling()
    with_rrp = [r["准备金总量"] for r in replay_totals(dc["RRP 还有 100"], ["商业银行"])]
    empty = [r["准备金总量"] for r in replay_totals(dc["RRP 已空"], ["商业银行"])]
    assert with_rrp == [800, 890, 890, 860]
    assert empty == [900, 990, 890]


def test_d03_extras_bills_vs_coupons_and_dv01():
    """01 篇：国库券由 RRP 认购准备金不变，附息债由存款认购准备金 −100；10 年债 DV01 约为国库券的 33 倍。"""
    from scenarios import d03_extras as de

    bc = de.bills_vs_coupons()
    assert bc["国库券（货基·RRP）"].account_total("assets", "准备金", ["商业银行"]) == 800
    assert bc["十年期附息债（养老金·存款）"].account_total("assets", "准备金", ["商业银行"]) == 700
    assert de.dv01(0.25) == pytest.approx(0.0025, abs=1e-4)
    assert de.dv01(10) == pytest.approx(0.0818, abs=1e-3)


def test_d03_extras_fed_loss_adds_reserves_and_negative_equity():
    """02 篇：收 30、付 35.2 + 4.25 → 运营亏损 9.45；准备金 800 → 835.2，TGA 100 → 70。"""
    from scenarios import d03_extras as de

    fed = de.fed_loss().entity("美联储")
    assert fed.total("equity") == pytest.approx(-9.45)
    assert fed.get("liabilities", "准备金") == pytest.approx(835.2)
    assert fed.get("liabilities", "财政部 TGA") == pytest.approx(70)
    assert fed.get("liabilities", "逆回购 RRP") == pytest.approx(104.25)


def test_d03_extras_srf_is_overnight_and_haircut_spiral_forces_sales():
    """02 篇 SRF 当晚准备金 +50、次日复原；03 篇价格 −1% 后不同折扣率下必须卖出的规模。"""
    from scenarios import d03_extras as de
    from scenarios._tracker import replay_totals

    assert [r["准备金总量"] for r in replay_totals(de.srf(), ["商业银行"])] == [800, 800, 850, 800]
    assert [round(de.required_sale(99, 98, h), 2) for h in (0.02, 0.03, 0.05, 0.10)] == [49, 65.67, 79, 89]
    hf = de.haircut_spiral().entity("对冲基金")
    assert (hf.get("assets", "国债"), hf.get("liabilities", "回购借款（货基）"), hf.total("equity")) == \
        (pytest.approx(20), pytest.approx(19), pytest.approx(1))
