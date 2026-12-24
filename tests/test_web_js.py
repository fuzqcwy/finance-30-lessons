"""网页上的公式和 Python 引擎逐点比对；判分、复习日期的规则和课程一致。需要 node。"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from scenarios.d06_margin_account import trigger_drop
from scenarios.d08_share_value import implied_growth
from scenarios.d17_expectancy import expectancy
from scenarios.d29_small_sample import win_rate_range
from tools.risk import brier_score, position_size

ASSETS = Path(__file__).resolve().parent.parent / "web" / "assets"
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="没有安装 node")


def node(module: str, expression: str):
    code = f"const m = require({json.dumps(str(ASSETS / module))}); console.log(JSON.stringify({expression}))"
    return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)


def test_leverage_matches_engine():
    grid = [(k, m) for k in (1.5, 2, 3.5, 5, 10) for m in (0.005, 0.25, 0.4)]
    assert node("labs.js", f"{json.dumps(grid)}.map((x) => m.triggerDrop(...x))") == pytest.approx([trigger_drop(*x) for x in grid])


def test_round_trip_matches_the_lesson_example():
    # D06 M2：2 倍、25%。讲义按跌到 35% 才卖，剩 3,000；实验按触线那一刻（33.3%）卖，剩 3,333
    assert node("labs.js", "[m.afterRoundTrip(2, 0.25, 0.35), m.afterRoundTrip(2, 0.25, 0.30)]") == pytest.approx([1 / 3, 1])


def test_growth_matches_engine():
    grid = [(pe, r, p) for pe in (8, 20, 60) for r in (0.06, 0.09) for p in (0.3, 0.6, 1.0)]
    assert node("labs.js", f"{json.dumps(grid)}.map((x) => m.impliedGrowth(...x))") == pytest.approx([implied_growth(*x) for x in grid])


def test_position_size_matches_engine():
    grid = [(100_000, 0.01, 250, 240), (5_000, 0.0025, 100, 80), (200_000, 0.03, 100, 99)]
    got = node("labs.js", f"{json.dumps(grid)}.map((x) => m.positionSize(...x, 2))")
    for x, g in zip(grid, got):
        e = position_size(*x)
        assert (g["risk"], g["units"], g["notional"], g["gapLoss"]) == pytest.approx((e["risk_amount"], e["units"], e["notional"], 2 * e["risk_amount"]))


def test_luck_matches_engine():
    assert node("labs.js", "[m.expectancy(0.4, 2.2, 1), m.winRateRange(11, 24)]") == [
        pytest.approx(expectancy(0.4, 2.2, 1.0)), pytest.approx(list(win_rate_range(11, 24)))]
    people = node("labs.js", "m.simulate(0.45, 1.5, 400, 500, 7)")
    assert len(people) == 500
    assert sum(people) / 500 == pytest.approx(expectancy(0.45, 1.5, 1), abs=0.01)


def test_every_quiz_answer_is_graded_right_and_every_trap_is_recognised():
    root = ASSETS.parent.parent / "quizzes"
    script = """
      const fs = require('fs'), path = require('path'), dir = process.argv[1];
      const bad = [];
      for (const f of fs.readdirSync(dir).filter((x) => /^d\\d\\d\\.json$/.test(x))) {
        for (const q of JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')).questions) {
          if (q.type === 'choice') q.options.forEach((o, i) => { const r = m.grade(q, i); if (r.ok !== !!o.ok || (!r.ok && !r.why)) bad.push(q.id); });
          else { if (!m.grade(q, q.answer).ok) bad.push(q.id);
            q.traps.forEach((t) => { const r = m.grade(q, t.value); if (r.ok || r.why !== t.why) bad.push(q.id + ' ' + t.value); }); }
        }
      }
      console.log(JSON.stringify(bad));"""
    out = subprocess.run(["node", "-e", f"const m = require({json.dumps(str(ASSETS / 'quiz.js'))});{script}", str(root)], capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == []


def test_number_input_accepts_common_formats():
    assert node("quiz.js", '["1,000", "−2.4", "-2.4%", " .5 ", "5。5", "abc", "", "1.2.3"].map(m.parseNumber)') == [1000, -2.4, -2.4, 0.5, 5.5, None, None, None]


def test_wrong_answers_come_back_after_2_7_21_days():
    first = node("quiz.js", 'm.schedule(null, false, "2026-12-30")')
    assert first == {"stage": 0, "base": "2026-12-30", "date": "2027-01-01"}
    second = node("quiz.js", f'm.schedule({json.dumps(first)}, true, "2027-01-01")')
    assert (second["stage"], second["date"]) == (1, "2027-01-06")
    third = node("quiz.js", f'm.schedule({json.dumps(second)}, true, "2027-01-06")')
    assert (third["stage"], third["date"]) == (2, "2027-01-20")
    assert node("quiz.js", f'm.schedule({json.dumps(third)}, true, "2027-01-20")') is None
    assert node("quiz.js", f'm.schedule({json.dumps(second)}, false, "2027-01-06")')["date"] == "2027-01-08"
    assert node("quiz.js", 'm.schedule(null, true, "2026-12-30")') is None
    assert node("quiz.js", f'm.schedule({json.dumps(first)}, true, "2026-12-30")') == first  # 没到期，提前做对不算


def test_brier_matches_engine():
    assert node("quiz.js", "m.brier([{conf: 90, ok: false}, {conf: 60, ok: true}])") == pytest.approx(brier_score([0.9, 0.6], [0, 1]))
