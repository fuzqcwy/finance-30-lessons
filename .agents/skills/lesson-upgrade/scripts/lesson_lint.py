"""讲义机械检查：时长、篇幅、表格密度、页首泄题、链接、锚点、折叠、图示、场景引用。只查能机械判断的，内容对不对仍要人看。

运行：uv run python .agents/skills/lesson-upgrade/scripts/lesson_lint.py D01 [D02 ... W1] [--root 仓库根]
W1 表示第 1 周的复习章节 week1-review.md 及其 extras。
退出码：有 ❌ 时为 1，只有 ⚠️ 时为 0。
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

MAX_FILE_LINES = 500  # 进阶篇单篇上限
MAX_SESSION_MINUTES = 60  # 主文每段上限，对应工作日一次的学习时间
MAX_SESSION_LINES = 500  # 主文每段上限；时长仍是硬约束
MAX_SESSION_TABLES = 10  # 必修段表格上限；选修块不限
MAX_TERMS = 6  # 每个模块首次出现的「**中文（English）**」术语数
MAX_NODES = 12

# 一级标题带「约 X 分钟」就是一块：「第 N 段」是必修，其余（选修、补漏等）是选修
SESSION_RE = re.compile(r"^# ([^\n]+?)（约 (\d+) 分钟", re.M)
REQUIRED_RE = re.compile(r"第 \d+ 段")
MODULE_RE = re.compile(r"^## (M\d+)[^\n]*", re.M)
TIMED_RE = re.compile(r"^(?:## |\*\*🔁)[^\n]*?(\d+) 分钟", re.M)
TERM_RE = re.compile(r"\*\*[^*|\n]*（[^（）|\n]*[A-Za-z]{3}[^（）|\n]*）[^*|\n]*\*\*")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
TABLE_RE = re.compile(r"^\|(?: *:?-+:? *\|)+ *$", re.M)
DETAILS_RE = re.compile(r"<details>.*?</details>", re.S)
DECIMAL_RE = re.compile(r"(?<![\d.])\d+\.\d+(?![\d.])")
# D26 盲测窗口（2023-11 → 2024-03）：第 2 周讲义不能写出其中的走势
BLIND_RE = re.compile(r"2023-1[12](?!\d)|2024-0[1-3](?!\d)|2023 年 1[12] 月|2024 年 ?(?:[1-3] 月|初|一季度)")
# 第 3 周紧挨着盲测：D23–D26 四个窗口里的月份都要提醒（2020-02~04、2022-01~10、2023-11~2024-03、2024-07~08）
BLIND_W3_RE = re.compile(  # 第 4 周也用它，而且算错误
    BLIND_RE.pattern + r"|2020-0[2-4](?!\d)|2020 年 ?[2-4] 月|2022-(?:0[1-9]|10)(?!\d)|2022 年 ?(?:[1-9]|10) 月"
    r"|2024-0[78](?!\d)|2024 年 ?[78] 月")
DEBRIEF = "01-debrief.md"  # 第 4 周的复盘：盲测走完才打开，只有它可以写日期和走势
FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)


def blocks(text: str, pattern: re.Pattern[str]) -> list[tuple[re.Match[str], str]]:
    hits = list(pattern.finditer(text))
    ends = [m.start() for m in hits[1:]] + [len(text)]
    return [(m, text[m.start():e]) for m, e in zip(hits, ends)]


def skippable_removed(block: str) -> str:
    """去掉标了 🔍 的小节（第一遍可跳过，不计入新概念数）。"""
    return re.sub(r"^### [^\n]*🔍.*?(?=^#{2,3} |\Z)", "", block, flags=re.M | re.S)


def broken_bold(text: str) -> list[str]:
    """GitHub 上不会变粗、而是露出星号的加粗。返回出问题的片段。

    常见原因：「**」里侧是标点、外侧紧贴文字，例如「**先看这里（重点）**然后」。把标点挪到外面，或在外侧加空格。
    """
    def punct(c: str) -> bool:
        return unicodedata.category(c)[0] == "P" or c in "$+<=>^`|~"

    bad = []
    for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*|>#]|\d+\.) ?)", FENCE_RE.sub("", text)):
        s = f" {re.sub(r'`[^`]*`', lambda m: '`' + 'x' * (len(m.group()) - 2) + '`', para)} "
        opened: int | None = None
        for m in re.finditer(r"\*\*+", s):
            before, after = s[m.start() - 1], s[m.end()]
            can_open = not after.isspace() and (not punct(after) or before.isspace() or punct(before))
            can_close = not before.isspace() and (not punct(before) or after.isspace() or punct(after))
            if opened is not None and can_close:
                opened = None
            elif opened is None and can_open:
                opened = m.start()
            else:
                bad.append(s[max(0, m.start() - 12):m.end() + 6].strip())
        if opened is not None:
            bad.append(s[opened:opened + 18].strip())
    return bad


def check_main(text: str) -> tuple[list[str], list[str]]:
    errors, warns = [], []
    sessions = blocks(text, SESSION_RE)
    if not sessions:
        minutes, lines = sum(int(x) for x in TIMED_RE.findall(text)), text.count("\n")
        if minutes > MAX_SESSION_MINUTES or lines > MAX_SESSION_LINES:
            warns.append(f"主文没有「# 第 N 段 …（约 X 分钟）」，但各模块合计 {minutes} 分钟、共 {lines} 行："
                         f"超过 {MAX_SESSION_MINUTES} 分钟或 {MAX_SESSION_LINES} 行应分段")
    else:
        head = LINK_RE.sub("", text[:sessions[0][0].start()])
        answers = set(DECIMAL_RE.findall("\n".join(DETAILS_RE.findall(text))))
        if leaked := sorted(set(DECIMAL_RE.findall(head)) & answers):
            warns.append(f"页首疑似泄题，这些数字又出现在折叠答案里：{'、'.join(leaked)}")
    for m, body in sessions:
        required, claimed = REQUIRED_RE.match(m.group(1)), int(m.group(2))
        name = required.group() if required else f"「{m.group(1)}」"
        actual = sum(int(x) for x in TIMED_RE.findall(body))
        if actual != claimed:
            errors.append(f"{name}标 {claimed} 分钟，但各模块合计 {actual} 分钟")
        if not required:
            continue
        if claimed > MAX_SESSION_MINUTES:
            errors.append(f"{name} {claimed} 分钟，超过 {MAX_SESSION_MINUTES}")
        if (k := body.count("\n")) > MAX_SESSION_LINES:
            warns.append(f"{name} {k} 行，超过 {MAX_SESSION_LINES}")
        if (k := len(TABLE_RE.findall(body))) > MAX_SESSION_TABLES:
            warns.append(f"{name} {k} 张表，超过 {MAX_SESSION_TABLES}")
    for m, body in blocks(text, MODULE_RE):
        name = m.group(1)
        body = re.split(r"^# [^\n]*约 \d+ 分钟", body, maxsplit=1, flags=re.M)[0]
        if name == "M0":
            continue
        for must in ("🤔", "✅ 闭卷检查"):
            if must not in body:
                errors.append(f"{name} 缺「{must}」")
        terms = TERM_RE.findall(skippable_removed(body))
        if len(terms) > MAX_TERMS:
            warns.append(f"{name} 首次引入 {len(terms)} 个术语（上限 {MAX_TERMS}）：{'、'.join(t.strip('*')[:14] for t in terms)}")
    return errors, warns


def check_file(path: Path, root: Path, tracked: set[str] | None) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errors, warns = [], []
    if text.count("<details>") != text.count("</details>"):
        errors.append("<details> 没有成对关闭（手机版会丢答案）")
    for m in re.finditer(r"^```mermaid\n(.*?)^```\n(.{0,40})", text, re.M | re.S):
        if "读图要点" not in m.group(2):
            errors.append(f"有一张图后面没有「读图要点」：{m.group(1).splitlines()[1].strip()[:40]}")
        if (k := len(set(re.findall(r"\b(\w+)[\[{]\"", m.group(1))))) > MAX_NODES:
            warns.append(f"有一张图 {k} 个节点，超过 {MAX_NODES}")
    for target in LINK_RE.findall(FENCE_RE.sub("", text)):
        if re.match(r"[a-z]+:", target):
            continue
        rel, _, anchor = unquote(target).partition("#")
        dest = (path.parent / rel).resolve() if rel else path
        if not dest.exists():
            errors.append(f"链接目标不存在：{target}")
        elif re.fullmatch(r"[a-z][a-z0-9-]*", anchor) and dest.suffix == ".md" and f'id="{anchor}"' not in dest.read_text(encoding="utf-8"):
            errors.append(f"锚点不存在：{target}")
    for name in sorted(set(re.findall(r"scenarios[./]((?:d\d\d|w\d)_\w+)", text))):
        rel = f"scenarios/{name}.py"
        if not (root / rel).exists():
            errors.append(f"引用的脚本不存在：{rel}")
        elif tracked is not None and rel not in tracked:
            warns.append(f"{rel} 还没有被 git 跟踪，提交时别漏掉")
    if re.search(r"\$\\|^\$\$|(?<![\w$])\$[A-Za-z](?:_\w)?\$", text, re.M):
        warns.append("含 LaTeX 公式：Google Docs 手机版不渲染，改用普通文字")
    errors += [f"加粗在 GitHub 上不会生效：{x}" for x in broken_bold(text)]
    week = next((p.name[:5] for p in (path.parent, path.parent.parent) if p.name.startswith("week")), "")
    rule, where = {"week2": (BLIND_RE, "D26 盲测窗口（2023-11 至 2024-03）"),
                   "week3": (BLIND_W3_RE, "第 4 周盲测窗口")}.get(week, (None, ""))
    if rule and (hits := sorted(set(rule.findall(text)))):
        warns.append(f"提到了{where}里的日期，检查是否剧透：{'、'.join(hits)}")
    if week == "week4" and path.name != DEBRIEF:
        if hits := sorted(set(BLIND_W3_RE.findall(text))):
            errors.append(f"剧透：第 4 周除了 {DEBRIEF}，不能写盲测窗口里的日期：{'、'.join(hits)}")
    return errors, warns


def lint(day: str, root: Path) -> tuple[list[str], list[str]]:
    code = day.upper()
    stem = f"week{code[1:]}-review" if code.startswith("W") else f"day{code.lstrip('D').zfill(2)}"
    mains = sorted((root / "lessons").glob(f"week*/{stem}.md"))
    if not mains:
        return [f"找不到 {stem}.md"], []
    git = subprocess.run(["git", "-C", str(root), "ls-files", "scenarios"], capture_output=True, text=True)
    tracked = set(git.stdout.split()) if git.returncode == 0 else None
    main_file = mains[0]
    errors, warns = [], []
    e, w = check_main(main_file.read_text(encoding="utf-8"))
    errors += [f"{main_file.name}: {x}" for x in e]
    warns += [f"{main_file.name}: {x}" for x in w]
    extras = sorted((main_file.parent / f"{stem}-extras").glob("*.md"))
    for f in [main_file, *extras]:
        e, w = check_file(f, root, tracked)
        if f != main_file and (k := f.read_text(encoding="utf-8").count("\n")) > MAX_FILE_LINES:
            e.append(f"{k} 行，超过 {MAX_FILE_LINES}：拆篇")
        errors += [f"{f.name}: {x}" for x in e]
        warns += [f"{f.name}: {x}" for x in w]
    return errors, warns


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="讲义机械检查")
    p.add_argument("days", nargs="+", help="例如 D01；复习章节用 W1")
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4])
    args = p.parse_args(argv)
    failed = False
    for day in args.days:
        errors, warns = lint(day, args.root.resolve())
        failed |= bool(errors)
        print(f"## {day}：{len(errors)} 个 ❌，{len(warns)} 个 ⚠️")
        print("\n".join([f"❌ {x}" for x in errors] + [f"⚠️ {x}" for x in warns]))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
