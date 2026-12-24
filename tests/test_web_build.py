"""网站预处理：讲义在 GitHub 上怎么写都行，进网站前统一整理。"""

import json
import re
from pathlib import Path

import pytest

from web import build

ROOT = Path(__file__).resolve().parent.parent


def test_details_become_markdown_blocks_and_lists_get_blank_lines():
    out = build.normalize("看这里：\n- 甲\n  - 乙\n- 丙\n<details><summary>看答案</summary>\n\n**对**\n</details>\n")
    assert "看这里：\n\n- 甲\n    - 乙\n- 丙\n" in out
    assert '<details markdown="1"><summary>看答案</summary>' in out


def test_code_blocks_are_left_alone():
    text = "```text\n说明\n- 不是列表\n<details>\n```\n"
    assert build.normalize(text) == text


def test_quote_lists_get_a_quoted_blank_line():
    assert build.normalize("> 说明：\n> 1. 甲\n") == "> 说明：\n>\n> 1. 甲\n"


def test_links_outside_the_site_point_to_github():
    page = Path("lessons/week1-money-plumbing/day01.md")
    out = build.rewrite_links("[脚本](../../tools/fx.py) [目录](../../scenarios/) [课](day02.md#m1) [外](https://x.org/a)",
                              page, {page, Path("lessons/week1-money-plumbing/day02.md")}, "https://github.com/a/b")
    assert "(https://github.com/a/b/blob/main/tools/fx.py)" in out
    assert "(https://github.com/a/b/tree/main/scenarios)" in out
    assert "(day02.md#m1)" in out and "(https://x.org/a)" in out


@pytest.fixture(scope="module")
def site(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("docs")
    build.build(out)
    return out


def test_only_one_top_heading_per_page_so_the_toc_shows_every_session(site):
    assert build.demote("# 一\n## 甲\n# 二\n```\n# 注释\n```\n### 乙\n") == "# 一\n## 甲\n## 二\n```\n# 注释\n```\n#### 乙\n"
    assert build.demote("# 一\n## 甲\n") == "# 一\n## 甲\n"


def test_quiz_sits_at_the_end_of_its_session(site):
    text = (site / "lessons/week3-trading-toolkit/day18.md").read_text(encoding="utf-8")
    first, second = text.index('data-quiz="D18" data-session="1"'), text.index("\n## 第 2 段")
    assert text.index("第 1 段过关") < first < second
    assert 'data-quiz="D18" data-session="3"' in text


def test_core_path_shows_progress_and_links_to_each_quiz(site):
    text = (site / "lessons/core-path.md").read_text(encoding="utf-8")
    assert len(re.findall(r'data-quiz-status="D\d\d" data-session="\d"', text)) == 11
    assert "<!-- quiz:" not in text


def test_quiz_files_do_not_ship_engine_expressions(site):
    files = sorted((site / "assets/quizzes").glob("*.json"))
    assert len(files) == 30
    assert all("check" not in q for f in files for q in json.loads(f.read_text(encoding="utf-8"))["questions"])


def test_debriefs_are_kept_out_of_search(site):
    debriefs = sorted(site.rglob("01-debrief.md"))
    assert len(debriefs) == 4
    for p in debriefs:
        assert p.read_text(encoding="utf-8").startswith("---\nsearch:\n  exclude: true\n---\n")
    nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8").split("\nnav:")[1]
    assert "debrief" not in nav


def test_nav_covers_every_lesson():
    nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8").split("\nnav:")[1]
    want = {str(p.relative_to(ROOT)) for p in ROOT.glob("lessons/week*/*.md")} | {"lessons/core-path.md"}
    assert sorted(p for p in want if p not in nav) == []


def test_private_and_maintainer_files_are_not_published(site):
    names = {str(p.relative_to(site)) for p in site.rglob("*") if p.is_file()}
    assert not [n for n in names if n.startswith(("private", ".agents", "journal/daily/D", "journal/daily/W", "tools", "scenarios"))]
    assert "AGENTS.md" not in names
