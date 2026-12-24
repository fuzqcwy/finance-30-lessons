"""仓库里所有公开的 Markdown：站内链接和锚点都存在，加粗在 GitHub 上能生效。"""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

import pytest

from tests.test_lesson_lint import lint

ROOT = Path(__file__).resolve().parent.parent
FILES = [f for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "*.md"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
         if f and not f.startswith("web/")]  # web/ 里的页面由 mkdocs build --strict 检查


@pytest.mark.parametrize("name", FILES)
def test_links_and_bold(name):
    path = ROOT / name
    text = lint.FENCE_RE.sub("", path.read_text(encoding="utf-8"))
    assert lint.broken_bold(text) == []
    for target in lint.LINK_RE.findall(re.sub(r"`[^`\n]*`", "", text)):
        if re.match(r"[a-z]+:", target):
            continue
        rel, _, anchor = unquote(target).partition("#")
        dest = path.parent / rel if rel else path
        assert dest.exists(), target
        if re.fullmatch(r"[a-z][a-z0-9-]*", anchor) and dest.suffix == ".md":
            assert f'id="{anchor}"' in dest.read_text(encoding="utf-8"), target


@pytest.mark.parametrize("text,broken", [
    ("前面**重点（注）**后面", 1), ("他说**「重点」**了", 2), ("前面**重点**（注）后面", 0), ("前面 **「重点」** 后面", 0),
    ("| **−1.88%** | **「好」** |", 0), ("**跨\n行** 也行", 0), ("`**不是加粗` 后面", 0), ("**没有收尾", 1),
])
def test_broken_bold_follows_the_commonmark_rule(text, broken):
    assert bool(lint.broken_bold(text)) == bool(broken)
