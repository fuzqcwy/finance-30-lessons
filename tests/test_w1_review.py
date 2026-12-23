"""第 1 周复习：综合案例和练习答案里的数字（不用 Mock）。"""

import pytest

from scenarios import w1_review_shock as w


def test_three_shocks_hit_three_balance_sheets():
    assert w.liquidity() == {"A 货基用银行存款买": pytest.approx(700), "B 货基撤出 RRP 买": pytest.approx(800)}
    b = w.bank()
    assert b["账面股本"] == 10 and b["经济股本"] == pytest.approx(7.58, abs=0.01)
    c = w.carry()
    assert c["净值"] == pytest.approx(15.83, abs=0.01) and c["回到 6x 要卖"] == pytest.approx(25.0, abs=0.01)
    assert w.lifer()["不对冲"] == pytest.approx(-0.04)
    assert w.my_account()["债券亏损"] == pytest.approx(-949, abs=1)


def test_one_year_reconciliation_adds_up():
    d = w.dashboard_1y()
    assert d["资产"] - d["现钞"] - d["TGA"] - d["ON RRP"] - d["其他（残差）"] == pytest.approx(d["准备金"])
    assert d["资产"] == pytest.approx(1928, abs=1) and d["准备金"] == pytest.approx(-142, abs=1)


@pytest.mark.parametrize("key,value,tol", [
    ("诊断3 倍数", 8.1, 0.05), ("诊断8 EURUSD 1Y 远期", 1.1214, 1e-4), ("诊断10 对冲后", 0.014, 1e-6), ("诊断11 杠杆", 6.0, 1e-9),
    ("M1 半成品 经济股本", 4.21, 0.01), ("M1 独立 甲 30Y 5x", -0.731, 0.001), ("M1 独立 乙 2Y 10x", -0.189, 0.001),
    ("M3 半成品 对冲后", 0.0, 1e-4), ("M3 独立 4x −5%", -0.158, 0.001),
    ("总测2 30Y", -0.1545, 1e-4), ("总测2 2Y", -0.0188, 1e-4), ("总测3 经济股本", 2.21, 0.01),
    ("总测6 远期", 7.1644, 1e-4), ("总测9 平衡", 144.26, 0.01),
    ("练习 4x 142 −5% 净值", 12.62, 0.01), ("练习 企业 10% D/E", 6.19, 0.01), ("练习 margin 3x 触线", 1 / 9, 1e-9),
    ("练习 USDJPY 远期 1Y", 156.15, 0.01), ("练习 放大倍数 n=40", 1.92, 0.01),
])
def test_answer_numbers(key, value, tol):
    assert w.numbers()[key] == pytest.approx(value, abs=tol)


def test_two_ways_to_print(capsys):
    w.main()
    w.main(answers=True)
    out = capsys.readouterr().out
    assert "15.83" in out and "7.1644" in out


def test_same_multiplication_matches_each_day():
    rows = list(w.same_multiplication().values())
    assert [round(r[2], 3) for r in rows] == [-0.779, -0.2, -0.25, -0.208, -0.36]
    assert rows[3][2] == pytest.approx(w.carry()["变化"])  # 和 D06 的账本口径一致


def test_stablecoin_transfer_question():
    assert w.stablecoin(0.04, 0.25)["剩余自有资金"] > 0 > w.stablecoin(0.045, 30)["剩余自有资金"]
    assert w.stablecoin(0.04, 0.25)["浮亏"] == pytest.approx(0.12, abs=0.005)
    assert w.japanese_usd_borrower() == pytest.approx(0.144)


def test_practice_set_numbers():
    n = w.numbers()
    assert n["练习 远期 160 1.75%/3.5%"] == pytest.approx(157.29, abs=0.01)
    assert n["练习 报错价利润"] == pytest.approx(495.5, abs=0.1)
    assert n["练习 2x 30Y 净值占市值"] == pytest.approx(0.414, abs=0.001)
    assert w.mispriced_forward(quote=w.d06c.leg_breakeven()) == pytest.approx(0, abs=1e-6)  # 公平价没有套利
    a = w.three_accounts()
    assert a["BTC 5 倍强平跌幅"] < 0.20 and a["SPY 净值占市值"] == pytest.approx(0.444, abs=0.001)
    assert a["国债基金剩"] == pytest.approx(19_051, abs=1)
