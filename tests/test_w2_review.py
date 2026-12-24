"""第 2 周复习：综合案例和练习题里引用的数字。"""

import pytest

from scenarios import w2_review_shock as w2


def test_same_rate_move_hits_growth_harder():
    assert w2.reprice(.06, .09, .0925)[2] == pytest.approx(-.0769, abs=.0005)
    assert w2.reprice(.03, .09, .0925)[2] == pytest.approx(-.04, abs=.0005)


def test_same_print_different_prior():
    small, big = (w2.d12.moves(w2.cpi_case(p))["偏热"] for p in (.9, .3))
    assert big < -.04 < small < 0


def test_portfolio_loss_and_scorecard_step():
    assert sum(w2.portfolio().values()) == pytest.approx(-630)
    before, after = w2.scorecard_after()
    assert (before["risk_budget_mult"], after["risk_budget_mult"]) == (.7, .4)


def test_history_rows_all_lean_down():
    rows = w2.history()
    assert len(rows) == 4 and all(d > o for _, _, d, o in rows)


def test_scripts_run(capsys):
    w2.main()
    w2.answers()
    out = capsys.readouterr().out
    assert "⑥" in out and "练习册" in out
