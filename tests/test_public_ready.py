"""公开前的守门检查：只看 git 跟踪的文件，不能有邮箱、本机路径、私有内容、转载文章或已填写的学习记录。"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|org|net|io|cn|edu|gov)\b")
ALLOWED_EMAILS = {"noreply@anthropic.com", "opensource-contacts@janestreet.com"}  # 后一个在第三方技能的许可证里
LOCAL_PATH = re.compile(r"/(?:Users|home)/[a-z][\w.-]+/")
SECRET = re.compile(r"\b(?:sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b")
PRIVATE_PREFIXES = ("private/", "methods/", "journal/replay/", ".idea/", "data/", "build/")
PRIVATE_NAMES = {"learner-profile.md", "gdrive_sync.py", "CLAUDE.local.md", ".gdrive-sync-state.json", ".env"}
MARKDOWN_ROW = re.compile(r"^\|(?!\s*:?-+)(.+)\|\s*$", re.M)


def tracked() -> list[Path]:
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    return [ROOT / x for x in out.split("\0") if x and (ROOT / x).is_file()]


def texts() -> list[tuple[str, str]]:
    found = []
    for p in tracked():
        if p.name == "uv.lock":
            continue
        try:
            found.append((str(p.relative_to(ROOT)), p.read_text(encoding="utf-8")))
        except UnicodeDecodeError:
            continue  # 图片等二进制文件
    return found


def test_no_emails_local_paths_or_secrets():
    bad = []
    for name, text in texts():
        bad += [(name, x) for x in EMAIL.findall(text) if x not in ALLOWED_EMAILS]
        bad += [(name, x) for x in LOCAL_PATH.findall(text) + SECRET.findall(text)]
    assert bad == []


def test_private_files_are_not_tracked():
    names = [str(p.relative_to(ROOT)) for p in tracked()]
    assert [n for n in names if n.startswith(PRIVATE_PREFIXES) or Path(n).name in PRIVATE_NAMES] == []


def test_no_reposted_articles():
    """转载文章的特征：正文里带「原作者」或「阅读原文」并链到社交平台。"""
    mark = re.compile(r"原作者[：:]|阅读 ?X? ?原文")
    assert [n for n, t in texts() if n.endswith(".md") and mark.search(t)] == []


def test_licenses_exist_and_readme_links_them():
    assert "MIT License" in (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "CC BY-NC-SA 4.0" in (ROOT / "LICENSE-CONTENT.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "(LICENSE)" in readme and "(LICENSE-CONTENT.md)" in readme


def test_journal_is_a_blank_template():
    """公开仓库里的日志必须是空模板。自己学习请用私有副本，见 README「保存自己的学习记录」。"""
    for p in (ROOT / "journal/daily").glob("*.md"):
        assert re.findall(r"\b20\d\d-\d\d-\d\d\b", p.read_text(encoding="utf-8")) == [], p.name
    assert len((ROOT / "journal/trades.csv").read_text(encoding="utf-8").strip().splitlines()) == 1
    predictions = (ROOT / "journal/predictions.md").read_text(encoding="utf-8")
    assert re.findall(r"^\| 20\d\d-", predictions, re.M) == []
    answers = [r.split("|")[1].strip() for r in MARKDOWN_ROW.findall((ROOT / "journal/profile.md").read_text(encoding="utf-8"))]
    assert answers == ["我的回答", "", "", ""]
