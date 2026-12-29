"""题库守门：格式完整、锚点存在、能算的答案都由引擎重算、不剧透盲测窗口。"""

import importlib
import json
import math
import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FILES = sorted((ROOT / "quizzes").glob("d*.json"))
CORE = {("D01", 1), ("D02", 1), ("D06", 1), ("D08", 1), ("D12", 1), ("D13", 1),
        ("D16", 1), ("D17", 1), ("D18", 1), ("D18", 3), ("D22", 1)}
BLIND = re.compile(r"2020-0[2-4]|2020 年 ?[2-4] 月|2022-(?:0[1-9]|10)|2022 年|2023-1[0-2]|2023 年 ?1[0-2] 月"
                   r"|2024-0[1-378]|2024 年 ?[1-378] 月")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


ALL = [(load(f), q) for f in FILES for q in load(f)["questions"]]
IDS = [q["id"] for _, q in ALL]


def namespace() -> dict:
    ns = {"sqrt": math.sqrt, "abs": abs, "sum": sum, "round": round, "min": min, "max": max, "__builtins__": {}}
    for name in ("fx", "pricing", "risk"):
        ns[name] = importlib.import_module(f"tools.{name}")
    text = " ".join(q.get("check", "") for _, q in ALL)
    for name in set(re.findall(r"\b(d\d\d_\w+)\.", text)):
        ns[name] = importlib.import_module(f"scenarios.{name}")
    return ns


NS = namespace()


def session_of(lesson: str, anchor: str) -> int | None:
    """锚点落在第几段。落在选修等其他块里时返回 None：必修段的练习不能考没学过的内容。"""
    head = lesson.split(f'<a id="{anchor}"></a>')[0]
    block = re.findall(r"^# [^\n]*约 \d+ 分钟[^\n]*", head, re.M)
    number = re.match(r"# 第 (\d+) 段", block[-1]) if block else None
    return int(number[1]) if number else None


def test_every_lesson_has_a_quiz_and_core_sessions_have_six():
    assert [load(f)["day"] for f in FILES] == [f"D{i:02}" for i in range(1, 31)]
    count: dict[tuple[str, int], int] = {}
    for quiz, q in ALL:
        count[quiz["day"], q["session"]] = count.get((quiz["day"], q["session"]), 0) + 1
    assert {k: count.get(k) for k in CORE} == dict.fromkeys(CORE, 6)
    for f in FILES:
        assert len(load(f)["questions"]) >= 4, f.name


def test_every_required_session_in_the_first_three_weeks_has_practice():
    count = Counter((quiz["day"], q["session"]) for quiz, q in ALL)
    thin = {}
    for quiz in map(load, FILES[:21]):
        lesson = (ROOT / quiz["lesson"]).read_text(encoding="utf-8")
        for n in map(int, re.findall(r"^# 第 (\d+) 段", lesson, re.M)):
            if count[quiz["day"], n] < 2:
                thin[quiz["day"], n] = count[quiz["day"], n]
    assert thin == {}


def test_ids_are_unique():
    assert len(set(IDS)) == len(IDS)


@pytest.mark.parametrize(("quiz", "q"), ALL, ids=IDS)
def test_question_is_complete(quiz, q):
    lesson = (ROOT / quiz["lesson"]).read_text(encoding="utf-8")
    assert f'<a id="{q["anchor"]}"></a>' in lesson
    assert session_of(lesson, q["anchor"]) == q["session"]
    assert q["q"].strip() and q["explain"].strip()
    if q["type"] == "choice":
        assert 3 <= len(q["options"]) <= 4
        assert sum(bool(o.get("ok")) for o in q["options"]) == 1
        assert len({o["text"] for o in q["options"]}) == len(q["options"])
        assert all(o["why"].strip() for o in q["options"] if not o.get("ok"))
    else:
        assert q["type"] == "number" and q["unit"] and q["tolerance"] > 0
        assert "check" in q, "数值题必须能由引擎重算"
        assert q["traps"]
        for t in q["traps"]:
            assert t["why"].strip()
            assert abs(t["value"] - q["answer"]) > q["tolerance"], "常见错误值不能落在容差里"


@pytest.mark.parametrize("q", [q for _, q in ALL if "check" in q], ids=[q["id"] for _, q in ALL if "check" in q])
def test_answers_match_the_engine(q):
    got = eval(q["check"], NS)  # noqa: S307  表达式来自仓库内的题库，且没有内建函数
    if q["type"] == "number":
        assert got == pytest.approx(q["answer"], abs=q["tolerance"] / 2)
    else:
        assert bool(got) is True


def test_no_blind_window_dates():
    assert [(q["id"], m) for _, q in ALL for m in BLIND.findall(json.dumps(q, ensure_ascii=False))] == []


def test_the_longest_option_is_not_a_giveaway():
    """正确项不能总是最长的那个，否则不用学也能猜对。"""
    choice = [q["options"] for _, q in ALL if q["type"] == "choice"]
    longest = sum(max(o, key=lambda x: len(x["text"])).get("ok", False) for o in choice)
    assert longest / len(choice) < 0.55
