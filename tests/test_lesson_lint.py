"""lesson-upgrade 技能自带的讲义检查脚本：对真实 D01 通过，对故意写坏的讲义报错。"""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".agents/skills/lesson-upgrade/scripts/lesson_lint.py"
spec = importlib.util.spec_from_file_location("lesson_lint", SCRIPT)
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

BAD = """# 第 1 段 · 示例（约 20 分钟）

<a id="m1"></a>
## M1 · 模块（10 分钟）

🤔 先猜 [坏链接](nope.md) [坏锚点](#m9) [坏锚点二](#corridor) `scenarios.d99_missing`

<details><summary>看答案</summary>

```mermaid
flowchart LR
  A["甲"] --> B["乙"]
```

没有要点
"""


def test_current_d01_has_no_errors():
    errors, _ = lint.lint("D01", ROOT)
    assert errors == []


def test_broken_lesson_reports_each_problem(tmp_path):
    week = tmp_path / "lessons" / "week1"
    (week / "day99-extras").mkdir(parents=True)
    (week / "day99.md").write_text(BAD, encoding="utf-8")
    (week / "day99-extras" / "01-long.md").write_text("行\n" * 501, encoding="utf-8")
    errors, _ = lint.lint("D99", tmp_path)
    text = "\n".join(errors)
    for expected in ["合计 10 分钟", "✅ 闭卷检查", "<details>", "读图要点", "nope.md", "#m9", "#corridor", "d99_missing", "501 行"]:
        assert expected in text, expected
    assert lint.main(["D99", "--root", str(tmp_path)]) == 1


def test_module_inside_last_session_is_not_charged_for_next_session():
    text = ("# 第 1 段 · 甲（约 10 分钟）\n## M1 · 甲（10 分钟）\n🤔 ✅ 闭卷检查\n"
            "# 第 2 段 · 乙（约 15 分钟）\n**🔁 开场回忆（5 分钟，闭卷）**\n## M2 · 乙（10 分钟）\n🤔 ✅ 闭卷检查\n")
    errors, _ = lint.check_main(text)
    assert errors == []


def test_week_review_is_linted_like_a_lesson(tmp_path):
    """W1 = week1-review.md 及其 extras；w1_* 场景引用也要存在。"""
    week = tmp_path / "lessons" / "week1-demo"
    (week / "week1-review-extras").mkdir(parents=True)
    (week / "week1-review.md").write_text(BAD.replace("d99_missing", "w1_missing"), encoding="utf-8")
    (week / "week1-review-extras" / "01-long.md").write_text("行\n" * 501, encoding="utf-8")
    text = "\n".join(lint.lint("W1", tmp_path)[0])
    for expected in ["week1-review.md", "合计 10 分钟", "w1_missing", "501 行"]:
        assert expected in text, expected
    assert lint.lint("W2", tmp_path)[0] == ["找不到 week2-review.md"]


def test_session_line_limit_is_500():
    """主文每段上限 500 行：正好 500 行不提醒，501 行提醒。"""
    head = "# 第 1 段 · 甲（约 10 分钟）\n## M0 · 甲（10 分钟）\n"
    assert lint.check_main(head + "行\n" * 498) == ([], [])
    assert lint.check_main(head + "行\n" * 499)[1] == ["第 1 段 501 行，超过 500"]


def test_unsegmented_lesson_is_flagged_by_time_or_length():
    """没分段的主文：时长合计超过 60 分钟就提醒，不必等到行数超限。"""
    timed = "## M0 · 甲（30 分钟）\n## M0 · 乙（{} 分钟）\n"
    assert lint.check_main(timed.format(30) + "行\n" * 400) == ([], [])
    assert "合计 65 分钟" in lint.check_main(timed.format(35))[1][0]
    assert "501 行" in lint.check_main("行\n" * 501)[1][0]


def test_page_head_that_leaks_a_folded_answer_is_flagged():
    """页首（第一段之前）出现的小数又出现在后文折叠答案里：疑似泄题。链接地址和正文未折叠的数字不算。"""
    body = "# 第 1 段 · 甲（约 10 分钟）\n## M0 · 甲（10 分钟）\n正文 3.14\n<details><summary>看答案</summary>\n约 {}\n</details>\n"
    leak = "- [ ] 算出 7.1644 的远期价 [图](a-0.70.md)\n"
    warns = lint.check_main(leak + body.format("7.1644"))[1]
    assert len(warns) == 1 and "疑似泄题" in warns[0] and "7.1644" in warns[0]
    assert lint.check_main(leak + body.format("0.70，或 17.1644"))[1] == []
    assert lint.check_main("π 约 3.14\n" + body.format("8.5"))[1] == []


def test_dense_required_session_is_flagged_but_optional_is_not():
    """必修段超过 10 张表提醒；选修块不限表数和时长，但标注时长仍要等于各模块之和。"""
    table = "| 甲 | 乙 |\n|---|---:|\n| 1 | 2 |\n\n"
    head = "# {}（约 10 分钟）\n## M0 · 甲（10 分钟）\n"
    assert lint.check_main(head.format("第 1 段 · 甲") + table * 10) == ([], [])
    assert lint.check_main(head.format("第 1 段 · 甲") + table * 11)[1] == ["第 1 段 11 张表，超过 10"]
    assert lint.check_main(head.format("选修 · 甲") + table * 11) == ([], [])
    long_optional = "# 选修 · 甲（约 70 分钟）\n## M0 · 甲（{} 分钟）\n"
    assert lint.check_main(long_optional.format(70)) == ([], [])
    assert lint.check_main(long_optional.format(60))[0] == ["「选修 · 甲」标 70 分钟，但各模块合计 60 分钟"]


def test_optional_block_time_is_not_charged_to_the_required_session():
    text = ("# 第 1 段 · 甲（约 10 分钟）\n## M1 · 甲（10 分钟）\n🤔 ✅ 闭卷检查\n"
            "# 选修 · 乙（约 15 分钟）\n## M2 · 乙（15 分钟）\n🤔 ✅ 闭卷检查\n")
    assert lint.check_main(text) == ([], [])


def test_double_dollar_formula_and_blind_window_dates_are_flagged(tmp_path):
    """$$ 公式手机版不渲染。第 2 周只查 D26 的盲测窗口，第 3 周四个窗口都查，第 1 周不管。"""
    text = "$$\nr = R_f\n$$\n到 2024-01-11 跌了，2020 年 3 月也跌了\n"
    for week, day in (("week1-x", 99), ("week2-x", 98), ("week3-x", 97)):
        (tmp_path / "lessons" / week).mkdir(parents=True)
        (tmp_path / "lessons" / week / f"day{day}.md").write_text(text, encoding="utf-8")
    w1, w2, w3 = (lint.lint(d, tmp_path)[1] for d in ("D99", "D98", "D97"))
    assert all(any("LaTeX" in w for w in x) for x in (w1, w2, w3))
    blind = [[w for w in x if "盲测" in w] for x in (w1, w2, w3)]
    assert blind[0] == [] and "2024-01" in blind[1][0] and "2020" not in blind[1][0]
    assert "2024-01" in blind[2][0] and "2020 年 3 月" in blind[2][0]
    (tmp_path / "lessons/week3-x/day97.md").write_text("股价 $500，成本 $480，2026-12-03 跳空，2020–2026 年\n", encoding="utf-8")
    assert lint.lint("D97", tmp_path)[1] == []


def test_week4_may_only_name_window_dates_in_the_debrief(tmp_path):
    week = tmp_path / "lessons/week4-x"
    (week / "day96-extras").mkdir(parents=True)
    (week / "day96.md").write_text("第一天是 2022-01-03\n", encoding="utf-8")
    (week / "day96-extras/01-debrief.md").write_text("2022-01-03 起\n", encoding="utf-8")
    errors = lint.lint("D96", tmp_path)[0]
    assert len(errors) == 1 and errors[0].startswith("day96.md") and "剧透" in errors[0]
