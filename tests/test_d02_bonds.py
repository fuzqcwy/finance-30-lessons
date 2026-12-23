"""D02 集成测试：主线银行、期限转换、挤兑三选项、持仓利率风险、真实案例与进阶篇数字。"""

import importlib

import pytest


def test_bond_duration_scenario_rate_shock_hurts_long_duration_more():
    """利率上行 +100bp 时，30Y 长债基金跌幅显著大于 2Y 短债基金；重估只有持有人一方记账。"""
    from scenarios import d02_bond_duration as d2b

    lg, _ = d2b.run()
    shock_tx = next(tx for tx in lg.history if "+100bp" in tx.description)
    shock_pnl = {leg.entity: leg.amount for leg in shock_tx.legs if leg.side == "equity"}
    assert shock_pnl[d2b.F30] < shock_pnl[d2b.F2] < 0
    assert abs(shock_pnl[d2b.F30] / shock_pnl[d2b.F2]) == pytest.approx(8.2, abs=0.05)
    # 重估没有对手方：这笔只动两只基金，银行（HTM）和其他主体都不记账
    assert {leg.entity for leg in shock_tx.legs} == {d2b.F2, d2b.F30}


def test_d02_mainline_tracker_book_vs_economic_equity():
    """主线 ①–④：HTM 账面股本始终是 10；经济股本 10 → 2.21 → 2.21 → 18.58。"""
    from scenarios import d02_bond_duration as d2b

    lg, rows = d2b.run()
    for ent in lg.entities:
        assert lg.is_balanced(ent), ent
    assert [round(r["账面股本"], 2) for r in rows] == [10, 10, 10, 10]
    assert [round(r["经济股本"], 2) for r in rows] == [10, 2.21, 2.21, 18.58]
    assert rows[2]["存款"] == 70 and rows[2]["回购借款"] == 20


def test_d02_price_drop_equals_pv_of_coupon_shortfall():
    """10Y 跌掉的 7.79 = 每年少拿 1 的票息按 5% 贴现的现值（票息差年金）。"""
    from tools.pricing import bond_price

    drop = 100 - bond_price(100, 0.04, 0.05, 10)
    shortfall_annuity = bond_price(100, 0.05, 0.05, 10) - bond_price(100, 0.04, 0.05, 10)
    assert drop == pytest.approx(shortfall_annuity)
    assert drop == pytest.approx(7.79, abs=0.005)


def test_d02_breakeven_longer_maturity_earns_more_but_tolerates_less():
    """决策 1：期限越长净利息越多、能扛的加息越少；杠杆越高越少；直线估算偏悲观（凸性）。"""
    from scenarios import d02_breakeven as db
    from tools.pricing import bond_price

    t = db.table()
    assert round(t[(10.0, 10)]) == 130
    assert round(t[(10.0, 2)]) == 558 and round(t[(10.0, 30)]) == 66
    assert round(t[(20.0, 10)]) == 279 and round(t[(5.0, 10)]) == 63
    assert bond_price(100, 0.04, 0.04 + t[(10.0, 10)] / 10_000, 10) == pytest.approx(90, abs=1e-6)
    ni = [db.net_interest(10.0, y) for y in db.MATURITIES]
    assert ni == pytest.approx([2.6, 3.1, 3.6])
    for eq in db.EQUITY_LEVELS:
        assert t[(eq, 2)] > t[(eq, 10)] > t[(eq, 30)]
    for y in db.MATURITIES:
        assert t[(20.0, y)] > t[(10.0, y)] > t[(5.0, y)]
    assert db.duration_estimate_bps(10.0, 10) < t[(10.0, 10)]


def test_d02_run_decisions_economic_equity_is_the_same_in_every_branch():
    """决策 2：卖债 / 回购 / 不卖，经济股本都是 2.21；之后利率回落 B 好，继续上升 A 好。"""
    from scenarios import d02_run_decisions as dr

    branches = dr.branches()
    assert set(branches) == {"A 卖债", "B 回购借款", "C 不卖也不借"}
    for name, lg in branches.items():
        for ent in lg.entities:
            assert lg.is_balanced(ent), (name, ent)
    m = {name: dr.metrics(lg) for name, lg in branches.items()}
    for name in m:
        assert m[name]["经济股本"] == pytest.approx(2.21, abs=0.005), name
    # 卖出一部分 HTM，整包按规则重分类为 AFS：账面股本直接掉到经济股本，不再「藏着」
    assert m["A 卖债"]["账面股本"] == pytest.approx(2.21, abs=0.005)
    assert m["B 回购借款"]["账面股本"] == 10 and m["B 回购借款"]["短期借款"] == 20
    assert m["C 不卖也不借"]["已兑付取款"] == 0
    a, b = branches["A 卖债"], branches["B 回购借款"]
    assert dr.economic_equity_at(b, 0.03) > dr.economic_equity_at(a, 0.03)
    assert dr.economic_equity_at(a, 0.06) > dr.economic_equity_at(b, 0.06)
    assert dr.economic_equity_at(b, 0.03) == pytest.approx(18.58, abs=0.005)  # 与主线 ④ 一致


def test_d02_holdings_long_bond_dominates_rate_risk():
    """示例组合：长期国债只占 30% 金额，却贡献约 82% 的 +100bp 亏损；30Y 票息垫子约 27bp。"""
    from scenarios import d02_holdings as dh

    res = dh.analyse()
    loss = sum(r["+100bp 损益"] for r in res.values())
    long_ = res["长期国债（30Y）"]
    assert long_["+100bp 损益"] / loss == pytest.approx(0.82, abs=0.01)
    assert round(long_["票息垫子bp"]) == 27
    for r in res.values():  # 正凸性：降息涨得比加息跌得多
        assert r["−100bp 损益"] > -r["+100bp 损益"] > 0


def test_selling_part_of_htm_reveals_the_loss_in_two_steps():
    """卖债：先确认已实现亏损 1.69（账面 8.31），再因整包重分类确认 6.10。押债回购不触发重分类。"""
    from scenarios import d02_run_decisions as dr

    branches = dr.branches()
    bank = branches["A 卖债"].entity("银行")
    assert bank.get("equity", "已实现亏损") == pytest.approx(-1.69, abs=0.005)
    assert bank.get("equity", "其他综合损益（AFS 浮亏）") == pytest.approx(-6.10, abs=0.005)
    assert bank.get("assets", "10Y 国债（摊余成本）") == pytest.approx(0, abs=1e-9)
    assert branches["B 回购借款"].entity("银行").get("assets", "10Y 国债（摊余成本）") == 100


def test_real_cases_match_public_records():
    from scenarios import d02_real_cases as rc

    # 引擎复现财政部 2020-05-13 拍卖成交价（到小数点后 6 位）
    assert rc.bond_2050()["发行价（引擎）"] == pytest.approx(97.734134, abs=1e-6)
    assert 44 < rc.bond_2050()["2026-12 估算价"] < 47
    # 2022 年 TLT：完整重估 + 一年票息 ≈ 实际总回报；只用久期会高估亏损
    t = rc.tlt_2022()
    assert t["估算总回报"] == pytest.approx(t["实际总回报"], abs=0.01)
    assert t["只用久期"] < t["完整重估"] - 0.08
    # SVB：HTM 浮亏约 152 亿，和股东权益 160 亿几乎一样大
    v = rc.svb()
    assert v["HTM 浮亏"] == pytest.approx(15.158, abs=0.001)
    assert v["浮亏 ÷ 股东权益"] == pytest.approx(0.947, abs=0.001)
    # BTFP 谜题：同一口径（周三时点值），总资产增量大部分是贷款
    f = rc.fed_march_2023()
    assert f["贷款"] / f["总资产"] == pytest.approx(0.866, abs=0.001)
    assert f["准备金"] == pytest.approx(366.3, abs=0.05)
    assert f["BTFP"] / f["贷款"] < 0.2 < f["其他信贷（FDIC 过桥银行）"] / f["贷款"]


def test_extras_horizon_convexity_and_callable():
    from scenarios import d02_extras as x

    # 收益率一次跳升后，持有约等于麦考利久期（8.34 年）时，再投资收益刚好补回跌价
    gap = {h: x.horizon_value(0.05, h) - x.horizon_value(0.04, h) for h in (0, 5, 8, 8.5, 10)}
    assert gap[0] == pytest.approx(-7.79, abs=0.005)
    assert gap[8] < 0 < gap[8.5] < gap[10]
    # 加上凸性项后，30Y +100bp 的误差从约 1.9 个百分点降到 0.2 以内
    r = x.convexity_row(30, 0.01)
    assert abs(r["久期"] - r["精确"]) > 1.9 and abs(r["久期+凸性"] - r["精确"]) < 0.2
    # 可提前还款的房贷：跌得多、涨得少（负凸性）；国债相反
    m = x.mortgage_vs_treasury()
    assert -m["房贷"][0.05] > m["房贷"][0.03] > 0
    assert m["国债"][0.03] > -m["国债"][0.05] > 0


def test_tbill_quote_matches_treasury_auction():
    """26 周国库券 2026-10-13 拍卖：贴现率 4.200%，价格 97.876667，投资收益率 4.351%。"""
    from scenarios import d02_extras as x

    t = x.tbill(0.042, 182)
    assert t["价格"] == pytest.approx(97.876667, abs=1e-6)
    assert t["投资收益率"] == pytest.approx(0.04351, abs=5e-6)
    assert x.bank_rate_needed(0.04, 0.24, 0.0) == pytest.approx(0.04)  # 不收州税的州：没有差别
    assert x.bank_rate_needed(t["投资收益率"], 0.24, 0.09) == pytest.approx(0.0494, abs=5e-5)


def test_one_year_breakeven_accounts_for_the_bond_getting_shorter():
    """单只债券持有一年后剩余期限变短：2Y 能扛约 369bp，不是「收益率 ÷ 久期」的 183bp；30Y 两者接近。"""
    from scenarios import d02_holdings as dh
    from tools.pricing import bond_price

    res = dh.analyse()
    two, thirty, bill = (res[k]["单只持有一年bp"] for k in ["短期国债（2Y）", "长期国债（30Y）", "1 年期国库券（T-bill）"])
    assert round(two) == 369 and round(thirty) == 29
    assert bill is None  # 一年内到期，按面值兑付，没有价格风险
    assert 3.5 + bond_price(100, 0.035, 0.035 + two / 10_000, 1) == pytest.approx(100, abs=1e-6)


@pytest.mark.parametrize("name", [
    "bond_duration", "breakeven", "extras", "holdings", "insolvency", "real_cases", "run_decisions"])
def test_every_d02_script_prints_its_report(name, capsys):
    importlib.import_module(f"scenarios.d02_{name}").main()
    assert capsys.readouterr().out.strip()
