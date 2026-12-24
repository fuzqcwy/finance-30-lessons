"""D21：熔断的单位、历史上响过几次、停手的代价与用处。"""

import pytest

from scenarios import d21_stress as s
from tools.risk import account_r, check_circuit_breaker


def test_neutral_tier_only_halts_on_a_gap():
    g = s.three_trades(.7, .5)
    assert g == pytest.approx([.007, .00467, .0035], abs=1e-4)
    halted = [check_circuit_breaker(account_r(g, [-t] * 3), 0)["halted"] for t in (1, 1.5, 2)]
    assert halted == [False, True, True]
    assert account_r([.007, .0038, .0026], [-1.6] * 3) == pytest.approx(-2.144)


def test_weekly_limit_never_hit_when_rules_are_followed():
    h = s.HISTORY
    assert h["单周 ≤ −5R"] == 0 and h["最差一周（R）"] > -5 and 0 < h["单日 ≤ −2R"] < 20


def test_halting_costs_a_calm_trader_and_saves_a_chaser():
    calm, calm_stop = s.chase(paths=1000), s.chase(paths=1000, stop_after=2)
    assert calm_stop[0] < calm[0]
    hurry = {"after_loss": .03, "tilt": .38, "paths": 1000}
    assert s.chase(**hurry)[0] < .1 < s.chase(**hurry, stop_after=2)[0] < 1 < s.chase(**hurry, stop_after=1)[0]


def test_script_runs(capsys):
    s.main()
    assert "（停）" in capsys.readouterr().out
