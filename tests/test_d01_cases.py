"""D01 重排后新增 / 搬移的场景：两步取现、真实 H.4.1 对账、你的一个月、QE 后重估、资不抵债、Margin。"""

import pytest


def assert_balanced(lg):
    for ent in lg.entities:
        assert lg.is_balanced(ent), ent


def test_cash_withdrawal_moves_reserves_only_when_bank_restocks():
    from scenarios import d01_cash_withdrawal as cw
    from scenarios._tracker import replay_totals

    lg = cw.main()
    assert_balanced(lg)
    rows = replay_totals(lg, banks=["Chase"])
    assert [r["准备金总量"] for r in rows] == [1_000, 1_000, 900]
    assert [r["活期存款总量"] for r in rows] == [1_000, 900, 900]
    # 取现那一刻美联储的负债完全没变：现钞只是从金库走到你口袋
    assert [r["流通中现钞"] for r in rows] == [200, 200, 300]


def test_h41_identity_uses_same_basis_and_reconciles():
    from scenarios import d01_fed_h41 as h

    now = h.SNAPSHOTS["2026-12-16"]
    assert h.other(now) == pytest.approx(369.0, abs=0.1)
    # 差额对账：各项贡献之和必须等于准备金的实际变化
    for start, end in [("2022-12-28", "2025-12-31"), ("2023-05-31", "2023-09-27"), ("2025-12-03", "2026-12-16")]:
        c = h.contributions(start, end)
        assert sum(v for k, v in c.items() if k != "准备金") == pytest.approx(c["准备金"])
    qt = h.contributions("2022-12-28", "2025-12-31")
    assert qt["总资产"] == pytest.approx(-1_910.6, abs=0.1)
    assert qt["ON RRP"] == pytest.approx(2_187.0, abs=0.1)
    assert qt["准备金"] == pytest.approx(-126.3, abs=0.1)
    # 2025-12 之后买短债：资产 +214，准备金只 +41
    rmp = h.contributions("2025-12-03", "2026-12-16")
    assert rmp["总资产"] == pytest.approx(213.9, abs=0.1)
    assert rmp["现钞"] == pytest.approx(-98.3, abs=0.1)
    assert rmp["准备金"] == pytest.approx(41.3, abs=0.1)


def test_your_month_cash_falls_while_net_worth_rises():
    from scenarios import d01_month as m

    lg = m.main()
    assert_balanced(lg)
    you = lg.entity("你")
    assert you.get("assets", "支票存款") == pytest.approx(4_100)
    assert you.total("equity") == pytest.approx(20_470)
    assert [r[0] for r in m.equity_path(lg)][0] == 19_000


def test_qe_trade_keeps_equity_but_later_revaluation_does_not():
    from scenarios import d01_extras as de

    lg = de.qe_then_revaluation()
    assert_balanced(lg)
    assert de.equity_after(lg, "养老金") == [200, 200, 205]


def test_insolvency_vs_illiquidity():
    from scenarios import d02_insolvency as s

    lg = s.main()
    assert_balanced(lg)
    a, b = lg.entity("银行(坏账核销)"), lg.entity("银行(流动性挤兑)")
    assert (a.get("assets", "美联储准备金"), a.total("equity")) == (10, -2)
    assert (b.get("assets", "美联储准备金"), b.total("equity")) == (0, 5)


def test_margin_account_liquidation_locks_in_loss():
    from scenarios import d06_margin_account as s

    lg = s.main()
    assert_balanced(lg)
    assert lg.entity("投资者(无杠杆)").total("equity") == pytest.approx(6_500)
    assert lg.entity("投资者(2x杠杆)").total("equity") == pytest.approx(3_000)
    assert lg.entity("投资者(2x杠杆)").total("liabilities") == pytest.approx(0)
    # 2x 杠杆、25% 维持保证金：触线跌幅 = 1 − 0.5 / 0.75 = 33.3%
    assert s.trigger_drop(leverage=2, maintenance=0.25) == pytest.approx(1 / 3)
