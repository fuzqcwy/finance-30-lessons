"""第 4 周盲测不剧透：学习者在盲测之前会读到的每个文件，都不能写出四个窗口的日期、名字或走势。"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEEK4 = ROOT / "lessons/week4-live-practice"
DATES = re.compile(r"2020-0[2-4]|2020 年 ?[2-4] 月|2022-(?:0[1-9]|10)|2022 年|2023-1[0-2]|2023 年 ?1[0-2] 月|2024-0[1-378]|2024 年")
NAMES = re.compile(r"流动性危机|美元荒|疫情|加息(?:熊市|股债)|股债双杀|日元套息|套息平仓|黑色星期一|主升浪|顺风趋势期|熊市反弹|闪崩")


def before_the_blind_test() -> list[Path]:
    return [p for p in sorted(WEEK4.rglob("*.md")) if p.name != "01-debrief.md"]


@pytest.mark.parametrize("path", before_the_blind_test(), ids=lambda p: str(p.relative_to(WEEK4)))
def test_week4_lessons_do_not_spoil(path):
    text = path.read_text(encoding="utf-8")
    assert DATES.findall(text) == [] and NAMES.findall(text) == []


def test_course_table_and_readme_do_not_spoil():
    plan = (ROOT / "roadmap/30-day-plan.md").read_text(encoding="utf-8")
    rows = [x for x in plan.splitlines() if re.match(r"\| \[D2[2-9]|\| \[D30|\| \*\*第 4 周", x)]
    assert len(rows) >= 9
    head = [x for f in ("README.md", "AGENTS.md", "glossary.md") for x in (ROOT / f).read_text(encoding="utf-8").splitlines() if "盲测" in x]
    for line in rows + head:
        assert DATES.findall(line) == [] and NAMES.findall(line) == [], line


def test_only_the_second_session_links_to_a_debrief():
    """复盘链接只能出现在各场最后一段，而且链接文字不说内容。"""
    for day in range(23, 27):
        text = (WEEK4 / f"day{day}.md").read_text(encoding="utf-8")
        first = text.index("01-debrief.md")
        assert first > text.index("# 第 2 段") and (WEEK4 / f"day{day}-extras/01-debrief.md").exists()
