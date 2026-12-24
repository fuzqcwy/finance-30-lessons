"""讲义里的图：数字来自场景脚本，提交的 SVG 和脚本重新生成的一致，每张都配了读图要点。"""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from tools import charts

ROOT = Path(__file__).resolve().parent.parent
BLIND = re.compile(r"2020-0[2-4]|2020 年 ?[2-4] 月|2022-(?:0[1-9]|10)|2023-1[0-2]|2024-0[1-378]|2024 年 ?[1-378] 月")


@pytest.mark.parametrize("name", charts.CHARTS)
def test_committed_svg_matches_the_scenario_numbers(name):
    svg = charts.CHARTS[name]()
    assert (charts.OUT / f"{name}.svg").read_text(encoding="utf-8") == svg, "数字变了，请运行 uv run python -m tools.charts"
    root = ET.fromstring(svg)
    assert root.get("role") == "img" and root.find("{http://www.w3.org/2000/svg}title").text
    assert not BLIND.search(svg)


@pytest.mark.parametrize("name", charts.CHARTS)
def test_text_stays_inside_the_canvas(name):
    root = ET.fromstring(charts.CHARTS[name]())
    width, height = (float(x) for x in root.get("viewBox").split()[2:])
    for t in root.iter("{http://www.w3.org/2000/svg}text"):
        size = float(t.get("font-size", 13))
        w = charts.text_width(t.text, size)
        x = float(t.get("x")) - {"middle": w / 2, "end": w}.get(t.get("text-anchor"), 0)
        assert x >= -1 and x + w <= width + 1 and 0 < float(t.get("y")) <= height, t.text


@pytest.mark.parametrize("name", charts.CHARTS)
def test_every_chart_is_used_with_alt_text_and_a_reading_note(name):
    lesson = next((ROOT / "lessons").glob(f"week*/day{name[1:3]}.md")).read_text(encoding="utf-8")
    m = re.search(rf"!\[([^\]]{{8,}})\]\(\.\./\.\./assets/charts/{name}\.svg\)\n\n> \*\*读图要点\*\*：", lesson)
    assert m, f"{name} 要在讲义里出现，并紧跟「读图要点」"
