"""第 4 周讲义引用的脚本：讲义里的每个结论都能从这些数字读出来。"""

import pytest

from scenarios import d22_desk, d27_weekly, d28_waiting, d29_small_sample, d30_rule_change, w4_debrief
from tools import replay


def test_d22_only_the_last_ticket_passes_and_each_of_the_others_fails_for_one_reason():
    got = {k: d22_desk.review(t)["reasons"] for k, t in d22_desk.TICKETS.items()}
    assert [len(v) for v in got.values()] == [1, 1, 1, 0]
    assert got["甲"][0].startswith("③") and got["乙"][0].startswith("④") and "停手" in got["丙"][0]
    assert d22_desk.review(d22_desk.TICKETS["乙"])["total"] == pytest.approx(.0268, abs=1e-4)
    # 止损后回来的次数过半，但和随便一天差不多
    assert all(up > .5 and abs(up - d22_desk.ANY_DAY[k]) < .03 for k, (_, up, *_) in d22_desk.AFTER_STOP.items())


def test_debrief_tables_agree_with_each_other_and_with_the_engine():
    for case, (ret, *_, n, _w) in w4_debrief.RESULT.items():
        assert w4_debrief.ACCOUNT_R["照计划"][case] == pytest.approx(ret * 100, abs=.011) and n > 0
        for lo, _, hi, _, end in w4_debrief.PATH[case].values():
            assert lo <= min(100, end) and hi >= max(100, end)
    assert set(w4_debrief.RESULT) == set(replay._CASES)
    assert replay.ATR_MULT == 2.0
    # 违规抄底在四场里有三场赢过照计划：结果好不等于决定好
    dip, plan = w4_debrief.ACCOUNT_R["违规：20 天跌 5% 就抄底"], w4_debrief.ACCOUNT_R["照计划"]
    assert sum(dip[c] > plan[c] for c in plan) == 3


def test_d27_overconfident_answers_lose_to_the_base_rate():
    mine = [(p - o) ** 2 for p, o in d27_weekly.SAMPLE.values()]
    base = [(d27_weekly.BASE[k] - o) ** 2 for k, (_, o) in d27_weekly.SAMPLE.items()]
    assert sum(mine) > sum(base) and d27_weekly.STAY == pytest.approx(.707, abs=.001)
    assert .5 < d27_weekly.chance_to_show(.05, 16) < d27_weekly.chance_to_show(.05, 800)


def test_yen_surges_are_not_a_reliable_warning_and_longer_windows_rise_more_often():
    n, down, drop = w4_debrief.YEN.values()
    assert down < n / 2 and drop / n < .3
    assert all(list(v.values())[-1] >= max(list(v.values())[:-1]) for v in d27_weekly.UP.values())


def test_d28_shares_add_up():
    for a, b, c, _ in d28_waiting.DAYS.values():
        assert a + b + c == pytest.approx(1, abs=.002)
    assert sum(d28_waiting.HELD.values()) == pytest.approx(1, abs=.002)


def test_d29_ranges_shrink_with_the_square_root_of_the_count():
    width = lambda n: (lambda r: r[1] - r[0])(d29_small_sample.win_rate_range(n // 2, n))  # noqa: E731
    assert width(100) / width(400) == pytest.approx(2, rel=.05)
    assert d29_small_sample.win_rate_range(6, 12) == pytest.approx((.254, .746), abs=.001)


def test_d30_the_best_rule_on_four_cases_is_the_worst_without_one_of_them():
    best = d30_rule_change.ranking()[0]
    assert best == 4.0 and d30_rule_change.ranking("D26")[-1] == best
    btc = {m: c for m, (c, _) in d30_rule_change.LONG["BTC"].items()}
    assert btc[4.0] < btc[2.0]


@pytest.mark.parametrize("mod", [d22_desk, d27_weekly, d28_waiting, d29_small_sample, d30_rule_change])
def test_scripts_run(mod, capsys):
    mod.main()
    assert "### ①" in capsys.readouterr().out


@pytest.mark.parametrize("case", list(w4_debrief.RESULT))
def test_debrief_script_runs(case, capsys):
    w4_debrief.main([case])
    assert case in capsys.readouterr().out
