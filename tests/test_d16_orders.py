"""D16：讲义里引用的订单、成本和跳空数字。"""

import pytest

from scenarios import d16_orders as o, d16_real_cases as rc


def test_walking_the_book():
    assert o.fill(o.ASKS, 1000) == pytest.approx(100.055)
    assert o.fill(o.ASKS, 1000) - o.fill(o.BIDS, 1000) == pytest.approx(.136)
    with pytest.raises(ValueError):
        o.fill(o.ASKS, 5000)


def test_gap_outcomes_depend_on_what_happens_next():
    got = {k: (o.gap_result(k, 96, 99), o.gap_result(k, 96, 90)) for k in ("止损市价", "止损限价", "事前减半")}
    assert got["止损市价"] == pytest.approx((-2, -2))
    assert got["止损限价"] == pytest.approx((-1.1, -5))
    assert got["事前减半"] == pytest.approx((-1, -1))
    assert o.gap_result("止损市价", 99, 95) == pytest.approx(-1)  # 没有跳空，按止损价成交


def test_cost_in_r_and_breakeven():
    assert o.cost_in_r(.003, .005) == pytest.approx(.6)
    assert o.breakeven_win_rate(.6) == pytest.approx(.8)
    assert o.cost_in_r(.003, .128) < .025


def test_real_gaps_went_through_the_stop():
    for _, _, prev, opens, _, times in rc.CASES:
        assert opens < prev and times > 1
    for years, *counts in rc.GAPS.values():
        assert counts == sorted(counts, reverse=True) and counts[2] / years < 2
    for _, every, filled, missed, overall in rc.LIMIT.values():
        assert missed > every > filled and overall < every


@pytest.mark.parametrize("mod", [o, rc])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "###" in capsys.readouterr().out
