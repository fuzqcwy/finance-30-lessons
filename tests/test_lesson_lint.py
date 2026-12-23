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
