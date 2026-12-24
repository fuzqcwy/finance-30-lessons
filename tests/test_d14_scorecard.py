"""D14：预测打分、假设判定、评分表阈值和历史表现。"""

from dataclasses import replace

import pytest

from scenarios import d14_extras as ex, d14_hypothesis_tests as ht, d14_scorecard as sc
from tools.risk import brier_score


def test_example_forecasts_lose_to_base_rate_because_of_one_overconfident_call():
    mine = brier_score([f[1] for f in ht.FORECASTS], [f[3] for f in ht.FORECASTS])
    base = brier_score([f[2] for f in ht.FORECASTS], [f[3] for f in ht.FORECASTS])
    assert mine > base and mine == pytest.approx(.3719, abs=.0005)


def test_verdicts_follow_prewritten_rule():
    got = {(t.code, t.target): ht.verdict(t) for t in ht.TESTS}
    assert got == {("P5", "SPY"): "弱迹象", ("P6", "BTC"): "不支持", ("P7", "GLD"): "支持", ("P8", "BTC"): "弱迹象",
                   ("P8", "SPY"): "支持", ("P9", "SPY"): "支持", ("P9", "BTC"): "样本太少"}
    assert [ht.verdict(t) for t in ht.MORE] == ["弱迹象", "不支持", "弱迹象", "弱迹象", "样本太少", "支持"]


def test_snapshot_scores_neutral():
    assert sc.signals(sc.SNAPSHOT) == {"growth": 1, "inflation": -1, "liquidity": 0, "rates": 0}
    r = sc.score(sc.SNAPSHOT)
    assert r["total_score"] == 0 and r["risk_budget_mult"] == .7


def test_thresholds_at_the_edges():
    x = sc.SNAPSHOT
    assert sc.signals(replace(x, reserves_4w=-100))["liquidity"] == -1
    assert sc.signals(replace(x, dgs30_4w=-.1, usdjpy_2w=-.05))["rates"] == -1  # 日元急升优先
    assert sc.signals(replace(x, dgs30_4w=-.1))["rates"] == 1
    assert sc.signals(replace(x, claims_26w=.05))["growth"] == 0


def test_history_does_not_show_return_prediction():
    assert sum(sc.HISTORY.values()) == 625
    spy = sc.AFTER_4W["SPY"]
    assert abs(spy[40][0] - spy[100][0]) < .05 and spy[40][2] < spy[100][2]
    assert sc.AFTER_4W["BTC"][40][2] > sc.AFTER_4W["BTC"][100][2]


def test_useless_hypotheses_still_pass_sometimes():
    few, many = ex.false_alarms(5), ex.false_alarms(45)
    assert few[0] > .2 > .05 > many[0] and few[2] > .95


@pytest.mark.parametrize("mod", [ht, ex])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out


def test_scorecard_cli(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["d14_scorecard"])
    sc.main()
    assert "总分 +0" in capsys.readouterr().out
