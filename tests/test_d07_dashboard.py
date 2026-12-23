"""D07 状态表与预测：单位、对账、基础概率和小样本运气（不用 Mock，不联网）。"""

import pytest

from scenarios import d07_dashboard as db
from scenarios import d07_forecasts as fc


def test_snapshot_table_and_units(capsys):
    db.main()
    out = capsys.readouterr().out
    assert "2.919 万亿" in out and "0.924 万亿" in out and "+11bp" in out and "+1.8%" in out
    assert len(db.META) == 9
    assert db.change_text("WDTGAL", db.SNAPSHOT["WDTGAL"]) == "+321 亿美元"


def test_reserves_reconcile_with_an_explicit_residual():
    r = db.reconcile(db.SNAPSHOT)
    assert r["美联储总资产"] > 0 > r["实际准备金变化"]  # 资产增加，准备金反而减少
    assert r["推算准备金变化"] == pytest.approx(-626, abs=1)
    assert r["其他负债（残差）"] == pytest.approx(197, abs=1)
    assert r["推算准备金变化"] - r["其他负债（残差）"] == pytest.approx(r["实际准备金变化"])


def test_h41_rows_share_the_same_wednesday():
    rows = [db.SNAPSHOT[k] for k in ("WALCL", "WCICL", "WDTGAL", "WLRRAOL", "WRBWFRBL")]
    assert len({(r.date, r.date_4w) for r in rows}) == 1


def test_brier_rewards_honest_probabilities():
    assert fc.brier_score([.95] * 4, [1, 0, 1, 0]) > 0.25 < fc.brier_score([.6] * 4, [1, 0, 1, 0]) < 0.27
    assert fc.expected_brier(.7, .7) == pytest.approx(0.21)
    assert fc.expected_brier(.95, .7) > 0.25  # 有本事但过度自信，仍然输给抛硬币


def test_base_rates_are_close_to_a_coin():
    rates = {k: fc.base_rate(k) for k in fc.BASE}
    assert all(0.48 < v < 0.58 for v in rates.values())
    assert rates["USDJPY"] == pytest.approx(0.577, abs=0.001)


def test_small_samples_are_mostly_luck():
    p = [fc.prob_beats_coin(n, .7) for n in (4, 16, 52, 208)]
    assert p[0] == pytest.approx(5 / 16)
    assert p == sorted(p, reverse=True) and p[-1] < 0.01


def test_residual_is_fully_explained_by_other_liabilities():
    parts = db.residual_parts(db.SNAPSHOT)
    assert parts["外国官方逆回购池"] == pytest.approx(129, abs=1)
    assert parts["其他存款（GSE、外国官方等）"] == pytest.approx(59, abs=1)
    assert abs(parts["仍未解释"]) < 1


def test_december_cash_story_fails_against_history():
    past = [v for y, v in db.CASH_NOV_DEC.items() if y < 2026]
    assert db.CASH_NOV_DEC[2026] == pytest.approx(db.reconcile(db.SNAPSHOT)["现钞"], abs=1)
    assert db.CASH_NOV_DEC[2026] > 2 * max(past)
    assert sum(past) / len(past) == pytest.approx(62.5, abs=0.5)


def test_sofr_rise_is_mostly_the_policy_rate():
    s, i = db.SNAPSHOT["SOFR"], db.SNAPSHOT["IORB"]
    assert (s.value - i.value) < (s.value_4w - i.value_4w)  # 利率涨了 23bp，但相对 IORB 反而变低


def test_transfer_question_overconfident_forecaster():
    assert fc.expected_brier(0.8, 0.45) == pytest.approx(0.37)
    assert fc.expected_brier(0.45, 0.45) == pytest.approx(0.2475)


def test_small_samples_cannot_prove_miscalibration():
    assert fc.prob_hits_at_most(5, 10, 0.7) == pytest.approx(0.150, abs=0.001)
    assert fc.prob_hits_at_most(10, 20, 0.7) == pytest.approx(0.048, abs=0.001)
    assert fc.prob_beats_coin(13, 0.7) == pytest.approx(0.291, abs=0.001)  # 相关的 52 条 ≈ 13 条
