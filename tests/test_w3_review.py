"""第 3 周复习：综合案例和练习题里引用的数字。"""

import sys

import pytest

from scenarios import w3_review_trade as w3


def test_gold_trade_size():
    s = w3.sizing()
    assert (s["shares"], s["stop"], s["notional"]) == (16, 316, 5280)
    assert s["risk_pct"] == pytest.approx(.00467, abs=1e-5)
    assert s["cost_r"] == pytest.approx(.024, abs=.0005)


def test_changing_one_condition():
    assert [w3.sizing(**kw)["shares"] for kw in ({"two_atr": 28.0}, {"macro": .4}, {"corr": .9}, {"corr": 0.0})] == [8, 9, 13, 25]
    assert w3.sizing(two_atr=28.0)["risk_pct"] == w3.sizing()["risk_pct"]  # ATR 只改股数，不改风险


def test_gap_day_halts_only_when_both_gap():
    g, both = w3.gap_day(), w3.gap_day(-2)
    assert g["gld_r"] == pytest.approx(-2) and g["account_r"] == pytest.approx(-1.596) and not g["halted"]
    assert both["account_r"] == pytest.approx(-2.296) and both["halted"]


def test_answer_key_matches_lesson_text():
    a = dict(w3.answers())
    text = open("lessons/week3-trading-toolkit/week3-review.md", encoding="utf-8").read()
    for q, shown in (("诊断 1：指数 +5% 再 −4.76%，3 倍基金", "−1.4%"), ("诊断 5：胜率 35%，赢 3R，成本 0.05R", "+0.35R"),
                     ("自测 1：指数 −10% 再 +11.1%，2 倍基金", "−2.2%"), ("自测 4：胜率 45%，赢 1.5R，成本 0.1R", "+0.025R")):
        assert a[q].replace("-", "−") == shown and shown in text


@pytest.mark.parametrize("flag", [[], ["--answers"]])
def test_scripts_run(monkeypatch, capsys, flag):
    monkeypatch.setattr(sys, "argv", ["w3_review_trade", *flag])
    w3.main()
    assert "|" in capsys.readouterr().out
