"""把讲义整理成网站源文件：uv run --group web python -m web.build，输出到 build/docs。

讲义以 GitHub 上的显示为准，这里只做机械整理，不改内容：
折叠块、列表空行、站外链接、段末练习、互动实验，以及把盲测复盘排除出搜索。
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path, PurePosixPath
from posixpath import normpath, relpath

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "docs"
PAGES = ("lessons/**/*.md", "roadmap/*.md", "journal/*.md", "journal/daily/TEMPLATE.md", "glossary.md",
         "CONTRIBUTING.md", "LICENSE-CONTENT.md")
# 互动实验放在哪个模块的末尾
LABS = {("day06", "m2"): "leverage", ("day08", "m6"): "growth", ("day18", "m1"): "size", ("day29", "m1"): "luck"}
LIST_RE = re.compile(r"(\s*)(?:[-*]|\d+\.) ")
LINK_RE = re.compile(r"(\]\()([^)\s]+)(\))")
SESSION_RE = re.compile(r"^# [^\n]+（约 \d+ 分钟[^\n]*$", re.M)


def repo_url() -> str:
    return re.search(r"^repo_url: *(\S+)", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"), re.M).group(1).rstrip("/")


def normalize(text: str) -> str:
    """GitHub 能认、Python-Markdown 不认的几种写法，补成两边都认的。代码块里一个字不动。"""
    out: list[str] = []
    fenced = False
    for line in text.split("\n"):
        prev = out[-1] if out else ""
        if re.match(r"\s*(?:> ?)?```", line):
            fenced = not fenced
        elif not fenced:
            item = LIST_RE.match(line)
            if item and 0 < len(item[1]) < 4:
                line = "    " + line.lstrip()
            elif item and not item[1] and prev.strip() and not LIST_RE.match(prev) and not prev.startswith((" ", ">")):
                out.append("")
            elif re.match(r"> ?(?:[-*]|\d+\.) ", line) and re.match(r"> ?(?!(?:[-*]|\d+\.) )\S", prev):
                out.append(">")
            elif line.startswith("|") and prev.strip() and not prev.startswith("|"):
                out.append("")
            line = line.replace("<details>", '<details markdown="1">')
        out.append(line)
    return "\n".join(out)


def rewrite_links(text: str, page: Path, pages: set[Path], repo: str) -> str:
    """指向脚本、目录等站外文件的相对链接，改成 GitHub 地址。"""
    def fix(m: re.Match[str]) -> str:
        target = m[2]
        if re.match(r"[a-z]+:|#", target):
            return m[0]
        rel, _, anchor = target.partition("#")
        path = PurePosixPath(normpath(f"{page.parent.as_posix()}/{rel}"))
        if Path(path) in pages or path.parts[0] == "assets":
            return m[0]
        kind = "tree" if (ROOT / path).is_dir() else "blob"
        return f"{m[1]}{repo}/{kind}/main/{path}{'#' + anchor if anchor else ''}{m[3]}"
    return LINK_RE.sub(fix, text)


def inject_labs(text: str, stem: str) -> str:
    for (day, anchor), lab in LABS.items():
        if day != stem:
            continue
        head, mark, tail = text.partition(f'<a id="{anchor}"></a>')
        if not mark:
            raise ValueError(f"{stem} 找不到锚点 {anchor}，实验 {lab} 没地方放")
        # 模块到下一个锚点、下一段或「过关」为止
        end = re.search(r'^(?:<a id="|# |\*\*🏁|---\s*$)', tail, re.M)
        cut = end.start() if end else len(tail)
        text = f'{head}{mark}{tail[:cut]}\n<div class="lab" data-lab="{lab}"></div>\n\n{tail[cut:]}'
    return text


def inject_quiz(text: str, day: str, sessions: set[int]) -> str:
    """每一段的练习放在这一段的最后。"""
    heads = list(SESSION_RE.finditer(text))
    for i in range(len(heads) - 1, -1, -1):
        number = re.match(r"# 第 (\d+) 段", heads[i].group())
        if not number or int(number[1]) not in sessions:
            continue
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        body = re.sub(r"\n-{3,}\s*$", "\n", text[heads[i].start():end].rstrip() + "\n")
        box = (f'\n## 做题：第 {number[1]} 段 {{ #quiz-{number[1]} }}\n\n'
               f'<div class="quiz" data-quiz="{day}" data-session="{number[1]}">做题需要打开 JavaScript。</div>\n\n---\n\n')
        text = text[:heads[i].start()] + body + box + text[end:]
    return text


def demote(text: str) -> str:
    """一页有多个一级标题时，第一个之后的标题都降一级，否则网站右侧的目录只显示第一段。"""
    lines, fenced, seen = text.split("\n"), False, 0
    if len(re.findall(r"^# ", re.sub(r"^```.*?^```", "", text, flags=re.M | re.S), re.M)) < 2:
        return text
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and re.match(r"#{1,5} ", line):
            seen += line.startswith("# ")
            if seen > 1:
                lines[i] = "#" + line
    return "\n".join(lines)


def fill_core_path(text: str, lessons: dict[str, str]) -> str:
    def fix(m: re.Match[str]) -> str:
        day, session = m[1], m[2]
        href = f"{relpath(lessons[day], 'lessons')}#quiz-{session}"
        return (f'<p class="quiz-status" data-quiz-status="{day}" data-session="{session}"></p>\n\n'
                f"[读完去做这 6 题 →]({href}){{ .md-button }}")
    return re.sub(r"<!-- quiz:(D\d\d)#(\d) -->", fix, text)


def build(out: Path = OUT) -> int:
    if out.exists():
        shutil.rmtree(out)
    repo = repo_url()
    quizzes = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "quizzes").glob("d*.json"))]
    lessons = {q["day"]: q["lesson"] for q in quizzes}
    sessions = {q["lesson"]: {x["session"] for x in q["questions"]} for q in quizzes}
    days = {v: k for k, v in lessons.items()}
    pages = {p.relative_to(ROOT) for pattern in PAGES for p in ROOT.glob(pattern) if not p.is_symlink()}
    for page in sorted(pages):
        name = page.as_posix()
        text = (ROOT / page).read_text(encoding="utf-8")
        text = normalize(rewrite_links(text, page, pages, repo))
        if name in days:
            text = inject_quiz(inject_labs(text, page.stem), days[name], sessions[name])
        if name == "lessons/core-path.md":
            text = fill_core_path(text, lessons)
        text = demote(text)
        text = re.sub(r"^(!\[[^\]]*\]\(([^)]*charts/[^)]*\.svg)\))$", r"[\1](\2)", text, flags=re.M)  # 手机上点图看大图
        if name.startswith("lessons/"):
            text = f"{text.rstrip()}\n\n[在 GitHub 上看这一页]({repo}/blob/main/{name}) · [这里有错或没看懂]({repo}/issues/new/choose)\n{{ .page-source }}\n"
        if page.name == "01-debrief.md":
            text = "---\nsearch:\n  exclude: true\n---\n" + text
        (out / page).parent.mkdir(parents=True, exist_ok=True)
        (out / page).write_text(text, encoding="utf-8")
    for src in (ROOT / "web").glob("*.md"):
        shutil.copy(src, out / src.name)
    shutil.copytree(ROOT / "web" / "assets", out / "assets", dirs_exist_ok=True)
    if (ROOT / "assets").exists():
        shutil.copytree(ROOT / "assets", out / "assets", dirs_exist_ok=True)
    (out / "assets/quizzes").mkdir(parents=True, exist_ok=True)
    for q in quizzes:
        for x in q["questions"]:
            x.pop("check", None)
        path = out / "assets/quizzes" / f"{q['day'].lower()}.json"
        path.write_text(json.dumps(q, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(pages)


if __name__ == "__main__":
    print(f"已生成 {build()} 页到 {OUT.relative_to(ROOT)}，接着运行 mkdocs build 或 mkdocs serve")
