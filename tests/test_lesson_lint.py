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
