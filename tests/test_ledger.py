import pytest

from tools.ledger import A, E, L, OFF, Ledger, UnbalancedError


def make_ledger() -> Ledger:
    lg = Ledger(rates={"USD": 1.0, "JPY": 1 / 150})
    lg.add_entity("银行", base="USD")
    lg.add_entity("日资银行", base="JPY")
    return lg


def test_balanced_posting_updates_both_sides():
    lg = make_ledger()
    lg.post("放贷创造存款", [A("银行", "贷款", 100), L("银行", "存款", 100)])
    bank = lg.entity("银行")
    assert bank.total("assets") == pytest.approx(100)
    assert bank.total("liabilities") == pytest.approx(100)


def test_unbalanced_posting_raises_and_rolls_back():
    lg = make_ledger()
    with pytest.raises(UnbalancedError):
        lg.post("错账", [A("银行", "贷款", 100), L("银行", "存款", 90)])
    assert lg.entity("银行").total("assets") == 0
    assert lg.history == []


def test_multi_currency_posting_balances_in_base_currency():
    lg = make_ledger()
    # 日资银行用 15,000 日元负债融资 100 美元资产：按 150 折算平衡
    lg.post("借日元买美元资产", [A("日资银行", "美债", 100, "USD"), L("日资银行", "日元借款", 15_000, "JPY")])
    assert lg.entity("日资银行").total("assets") == pytest.approx(15_000)


def test_fx_change_books_revaluation_to_equity():
    lg = make_ledger()
    lg.post("借日元买美元资产", [A("日资银行", "美债", 100, "USD"), L("日资银行", "日元借款", 15_000, "JPY")])
    lg.set_rate("JPY", 1 / 140)  # 日元升值
    jb = lg.entity("日资银行")
    assert jb.total("assets") == pytest.approx(14_000)
    assert jb.get("equity", "汇兑损益", "JPY") == pytest.approx(-1_000)
    assert lg.is_balanced("日资银行")


def test_off_balance_items_do_not_affect_balance_check():
    lg = make_ledger()
    lg.post("签远期（表外）", [OFF("银行", "远期：卖出 USD", 100)])
    bank = lg.entity("银行")
    assert bank.total("assets") == 0
    assert bank.get("off", "远期：卖出 USD", "USD") == 100


def test_unknown_entity_raises():
    lg = make_ledger()
    with pytest.raises(KeyError):
        lg.post("x", [A("不存在", "现金", 1), E("不存在", "权益", 1)])


def test_render_markdown_lists_entities_and_items():
    lg = make_ledger()
    lg.post("放贷创造存款", [A("银行", "贷款", 100), L("银行", "存款", 100)])
    md = lg.render_markdown()
    assert "银行" in md and "贷款" in md and "存款" in md


def test_account_total_sums_matching_accounts_across_entities():
    lg = Ledger(rates={"USD": 1.0})
    for name in ["美联储", "银行A", "银行B"]:
        lg.add_entity(name)
    lg.post("期初", [
        A("美联储", "国债", 150), L("美联储", "准备金（银行A）", 100), L("美联储", "准备金（银行B）", 50),
        A("银行A", "美联储准备金", 100), E("银行A", "股本", 100),
        A("银行B", "美联储准备金", 50), E("银行B", "股本", 50),
    ])
    assert lg.account_total("assets", "准备金") == pytest.approx(150)
    assert lg.account_total("assets", "准备金", ["银行A"]) == pytest.approx(100)
    assert lg.account_total("liabilities", "准备金", ["美联储"]) == pytest.approx(150)
    assert lg.account_total("liabilities", "存款") == 0


def test_account_total_converts_to_usd_and_rejects_unknown_side():
    lg = make_ledger()
    lg.post("借日元买美元资产", [A("日资银行", "美债", 100, "USD"), L("日资银行", "日元借款", 15_000, "JPY")])
    assert lg.account_total("liabilities", "借款") == pytest.approx(100)  # 15,000 JPY ≈ 100 USD
    with pytest.raises(ValueError):
        lg.account_total("income", "借款")
