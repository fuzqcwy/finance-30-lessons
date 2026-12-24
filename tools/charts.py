"""把场景脚本里已有的数字画成讲义用的 SVG。不联网，同样的数字永远生成同样的文件。

运行：uv run python -m tools.charts        # 重新生成 assets/charts/*.svg
手写 SVG 而不用 matplotlib：中文交给浏览器的系统字体，文件只有几 KB，换机器生成也一字不差。
颜色来自一套检查过色觉障碍的配色；单一主角用蓝色，陪衬用灰色。
"""

from __future__ import annotations

from collections.abc import Callable
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "charts"
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#b5b5b5"
LIGHT_BLUE = "#84b9f3"
INK, SOFT, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
W = 720


def text_width(s: str, size: float) -> float:
    """粗略估宽：中文按 1 个字宽，其他按 0.6。用来检查文字有没有出界。"""
    return sum(size if ord(c) > 0x2E80 else size * 0.6 for c in s)


def pct(x: float, d: int = 0) -> str:
    return f"{x * 100:.{d}f}%".replace("-", "−")


class Canvas:
    def __init__(self, title: str, source: str, height: int) -> None:
        self.h, self.items = height, []
        self.title = title
        self.text(24, 32, title, size=17, weight=600)
        self.text(24, height - 14, source, size=11, color=SOFT)

    def text(self, x: float, y: float, s: str, anchor: str = "start", size: float = 13, color: str = INK, weight: int = 400) -> None:
        if not s:
            return
        size = size if size == 11 else round(size * 1.2, 1)  # 图常在手机上看，除了来源那一行都放大
        self.items.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(s)}</text>')

    def line(self, x1: float, y1: float, x2: float, y2: float, color: str = GRID, width: float = 1, dash: str = "") -> None:
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"{extra}/>')

    def path(self, points: list[tuple[float, float]], color: str) -> None:
        d = "".join(f"{'L' if i else 'M'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(points))
        self.items.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')

    def dot(self, x: float, y: float, color: str, r: float = 5) -> None:
        self.items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="#ffffff" stroke-width="2"/>')

    def bar(self, x: float, y: float, w: float, h: float, color: str) -> None:
        """横条：起点直角，数据端圆角。w 为负时向左。"""
        r = min(4.0, abs(w))
        s = 1 if w >= 0 else -1
        d = f"M{x:.1f},{y:.1f}h{w - s * r:.1f}q{s * r:.1f},0 {s * r:.1f},{r:.1f}v{h - 2 * r:.1f}q0,{r:.1f} {-s * r:.1f},{r:.1f}h{-(w - s * r):.1f}z"
        self.items.append(f'<path d="{d}" fill="{color}"/>')

    def legend(self, y: float, names: list[tuple[str, str]], x: float = 24) -> None:
        for name, color in names:
            self.items.append(f'<rect x="{x:.1f}" y="{y - 10:.1f}" width="12" height="12" rx="3" fill="{color}"/>')
            self.text(x + 18, y, name, color=SOFT)
            x += 18 + text_width(name, 15.6) + 18

    def svg(self) -> str:
        body = "\n".join(self.items)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" role="img" '
                'font-family="system-ui, -apple-system, \'Segoe UI\', \'PingFang SC\', \'Microsoft YaHei\', sans-serif">\n'
                f"<title>{escape(self.title)}</title>\n"
                f'<rect width="{W}" height="{self.h}" fill="#ffffff"/>\n{body}\n</svg>\n')


class Axes:
    """一块坐标区。只有一条 y 轴。"""

    def __init__(self, c: Canvas, box: tuple[float, float, float, float], x: tuple[float, float], y: tuple[float, float]) -> None:
        self.c, self.box, self.xr, self.yr = c, box, x, y

    def px(self, v: float) -> float:
        l, _, r, _ = self.box
        return l + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * (r - l)

    def py(self, v: float) -> float:
        _, t, _, b = self.box
        return b - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * (b - t)

    def frame(self, xticks: list[tuple[float, str]], yticks: list[tuple[float, str]], xname: str = "", yname: str = "", base: float | None = None) -> None:
        l, t, r, b = self.box
        base = self.yr[0] if base is None else base
        for v, s in yticks:
            self.c.line(l, self.py(v), r, self.py(v), AXIS if v == base else GRID)
            self.c.text(l - 8, self.py(v) + 4, s, "end", 12, SOFT)
        for v, s in xticks:
            self.c.text(self.px(v), b + 19, s, "middle", 12, SOFT)
        if yname:
            self.c.text(l, t - 12, yname, size=12, color=SOFT)
        if xname:
            self.c.text(r, b + 38, xname, "end", 12, SOFT)

    def curve(self, points: list[tuple[float, float]], color: str) -> None:
        self.c.path([(self.px(x), self.py(y)) for x, y in points], color)

    def dot(self, x: float, y: float, color: str, label: str = "", dx: float = 0, dy: float = -12, anchor: str = "middle") -> None:
        self.c.dot(self.px(x), self.py(y), color)
        if label:
            self.c.text(self.px(x) + dx, self.py(y) + dy, label, anchor)


def bars(c: Canvas, rows: list[tuple[str, float, str, str]], x0: float, x1: float, top: float, vmax: float, step: float = 38, h: float = 20) -> None:
    """横条图：每行（名字, 数值, 数值写法, 颜色）。"""
    for i, (name, v, label, color) in enumerate(rows):
        y = top + i * step
        w = abs(v) / vmax * (x1 - x0)
        c.text(x0 - 10, y + h / 2 + 4.5, name, "end")
        c.bar(x0, y, w, h, color)
        c.text(x0 + w + 8, y + h / 2 + 4.5, label)
    c.line(x0, top - 8, x0, top + len(rows) * step - step + h + 8, AXIS)


# ---------- 12 张图 ----------
def d01() -> str:
    from scenarios.d01_fed_h41 import SNAPSHOTS
    a, b = SNAPSHOTS["2022-12-28"], SNAPSHOTS["2026-12-16"]
    c = Canvas("四年里总资产少了 1.8 万亿，准备金几乎没动", "单位：万亿美元，周三时点值。来源：FRED，美联储 H.4.1，2026-12-23 拉取；scenarios.d01_fed_h41", 400)
    c.legend(62, [("2022-12-28", LIGHT_BLUE), ("2026-12-16", "#1b64be")])
    for i, k in enumerate(("总资产", "准备金", "现钞", "TGA", "ON RRP")):
        y = 86 + i * 56
        c.text(110, y + 24, k, "end")
        for j, (s, color) in enumerate(((a, LIGHT_BLUE), (b, "#1b64be"))):
            v = s[k] / 1000
            c.bar(120, y + j * 20, v / 8.6 * 500, 18, color)
            c.text(128 + v / 8.6 * 500, y + j * 20 + 13.5, f"{v:.2f}")
    c.line(120, 78, 120, 356, AXIS)
    return c.svg()


def d02() -> str:
    from tools.pricing import bond_price
    c = Canvas("同样是票面 4% 的国债，30 年期的价格陡得多", "示例：半年付息，面值 100。计算：tools.pricing.bond_price", 420)
    ax = Axes(c, (70, 84, 600, 340), (.02, .07), (50, 150))
    ax.frame([(x / 100, f"{x}%") for x in range(2, 8)], [(v, str(v)) for v in range(50, 151, 25)], "市场收益率", "价格")
    ys = [.02 + i * .001 for i in range(51)]
    for years, color in ((30, ORANGE), (10, "#00b894"), (2, BLUE)):
        ax.curve([(y, bond_price(100, .04, y, years)) for y in ys], color)
        c.text(608, ax.py(bond_price(100, .04, .07, years)) + 4, f"{years} 年期")
    ax.dot(.04, 100, INK, "收益率 4%：都值 100", 10, -14, "start")
    return c.svg()


def d06() -> str:
    from scenarios.d06_margin_account import trigger_drop
    c = Canvas("杠杆越高，跌一点点就会被强制卖出", "示例：触线就算出局。计算：scenarios.d06_margin_account.trigger_drop", 420)
    ax = Axes(c, (70, 104, 560, 340), (1, 20), (0, 1))
    ax.frame([(x, f"{x} 倍") for x in (2, 5, 10, 15, 20)], [(v / 100, f"{v}%") for v in (0, 25, 50, 75, 100)], "杠杆", "从买入价跌多少会触线")
    ax.curve([(k / 10, trigger_drop(k / 10, .005)) for k in range(10, 201)], BLUE)
    ax.curve([(k / 10, trigger_drop(k / 10, .25)) for k in range(14, 41) if trigger_drop(k / 10, .25) <= 1], ORANGE)
    c.line(ax.px(2), ax.py(trigger_drop(2, .25)), ax.px(5), ax.py(.5), SOFT)
    c.text(ax.px(5) + 6, ax.py(.5) + 4, f"2 倍融资：跌 {pct(trigger_drop(2, .25), 1)}")
    ax.dot(2, trigger_drop(2, .25), ORANGE)
    ax.dot(10, trigger_drop(10, .005), BLUE, f"10 倍永续：跌 {pct(trigger_drop(10, .005), 2)}", 0, -14, "start")
    ax.dot(20, trigger_drop(20, .005), BLUE, f"20 倍：{pct(trigger_drop(20, .005), 1)}", 12, 4, "start")
    c.legend(62, [("券商融资，维持保证金 25%", ORANGE), ("永续合约，维持保证金 0.5%", BLUE)])
    return c.svg()


def d08() -> str:
    from scenarios.d08_share_value import finite_value, perpetuity_price
    full = perpetuity_price(1.0, .09, .06)
    c = Canvas("只算前 10 年能分到的钱，还不到股价的四分之一", "示例：明年每股分 0.60，增长 6%，贴现率 9%，股价 20。计算：scenarios.d08_share_value", 420)
    ax = Axes(c, (70, 84, 660, 340), (0, 100), (0, 1))
    ax.frame([(x, f"{x} 年") for x in range(0, 101, 20)], [(v / 100, f"{v}%") for v in (0, 25, 50, 75, 100)], "只算前多少年", "占股价的比例")
    share = {n: finite_value(1.0, .09, .06, n) / full for n in range(1, 101)}
    ax.curve([(0, 0), *share.items()], BLUE)
    for n in (10, 20, 50):
        ax.dot(n, share[n], BLUE, f"{n} 年：{pct(share[n])}", 12, 16, "start")
    return c.svg()


def d10() -> str:
    from scenarios.d10_real_cases import ANNUAL
    c = Canvas("方向常常对，幅度完全对不上", "2026 年到 12-18；2021、2023 年实际利率几乎没动，未画。来源：FRED DFII10、yfinance GLD；scenarios.d10_real_cases", 440)
    ax = Axes(c, (70, 96, 660, 356), (-1.5, 3), (-.4, .8))
    ax.frame([(x, f"{x:+d}".replace("-", "−") if x else "0") for x in (-1, 0, 1, 2, 3)], [(v / 100, pct(v / 100)) for v in (-40, -20, 0, 20, 40, 60, 80)],
             "实际利率一年的变化（百分点）", "GLD 全年涨跌", base=0)
    c.line(ax.px(0), 96, ax.px(0), 356, AXIS)
    for year, (rate, gold) in ANNUAL.items():
        if abs(rate) < .2:
            continue
        ax.dot(rate, gold, BLUE if rate * gold < 0 else ORANGE, str(year), 11, 4, "start")
    c.legend(62, [("和道理一致：利率升金价跌，或相反", BLUE), ("不一致", ORANGE)])
    return c.svg()


def d12() -> str:
    from scenarios.d12_real_cases import EARNINGS
    (n1, p1, *_), (n2, p2, *_) = EARNINGS["超预期"], EARNINGS["不及预期"]
    c = Canvas("利润超过预期，第二天仍有将近一半下跌", "八家大公司，2017-07 → 2026-12，共 302 次，其中 22 次持平未画。来源：yfinance；scenarios.d12_real_cases", 230)
    c.text(24, 60, "次日股价下跌的比例", size=12, color=SOFT)
    bars(c, [(f"超预期（{n1} 次）", p1, "", BLUE), (f"不及预期（{n2} 次）", p2, "", BLUE)], 170, 620, 92, 1)
    for i, p in enumerate((p1, p2)):  # 数字写在条里，免得和「一半」那条线重叠
        c.text(170 + 450 * p - 10, 107 + i * 38, pct(p), "end", color="#ffffff", weight=600)
    c.line(395, 78, 395, 166, SOFT, 1.5, "6 4")
    c.text(395, 184, "一半", "middle", 12, SOFT)
    return c.svg()


def d13() -> str:
    from scenarios.d13_portfolio_risk import combined
    c = Canvas("三笔各冒 1R，合起来是几 R，要看它们像不像", "示例：两两相关性相同。计算：scenarios.d13_portfolio_risk.combined", 420)
    ax = Axes(c, (70, 84, 640, 340), (0, 1), (0, 3.5))
    ax.frame([(x / 10, f"{x / 10:g}") for x in (0, 2, 4, 6, 8, 10)], [(v, f"{v}R") for v in range(4)], "两两相关性", "合起来的风险")
    c.line(70, ax.py(3), 640, ax.py(3), SOFT, 1.5, "6 4")
    c.text(76, ax.py(3) - 8, "直接相加：3R", size=12, color=SOFT)
    ax.curve([(i / 50, combined(i / 50)) for i in range(51)], BLUE)
    for rho, dx, dy, anchor in ((0, 10, 22, "start"), (.5, 0, 26, "middle"), (1, 0, 26, "end")):
        ax.dot(rho, combined(rho), BLUE, f"{combined(rho):.2f}R", dx, dy, anchor)
    return c.svg()


def d15() -> str:
    from scenarios.d15_vehicles import CHOP, TREND, leveraged_etf
    c = Canvas("指数都涨 5%，三倍基金走出两个结果", "示例：20 个交易日，从 100 开始，不计费用。计算：scenarios.d15_vehicles", 400)
    for i, (name, path) in enumerate((("来回震荡", CHOP), ("匀速上涨", TREND))):
        l = 60 + i * 340
        ax = Axes(c, (l, 100, l + 220, 316), (0, len(path)), (95, 120))
        ax.frame([(0, "0"), (10, "10 天"), (20, "20 天")], [(v, str(v)) for v in range(95, 121, 5)])
        c.text(l, 82, name, weight=600)
        for k, color, label in ((3, ORANGE, "三倍"), (1, BLUE, "指数")):
            values = [100 * (1 + leveraged_etf(path[:n], k)) for n in range(len(path) + 1)]
            ax.curve(list(enumerate(values)), color)
            c.text(l + 226, ax.py(values[-1]) + (0 if k == 3 else 10), f"{label} {pct(values[-1] / 100 - 1, 1)}", size=12)
    return c.svg()


def d18() -> str:
    from scenarios.d18_real_cases import NOW
    stop = {k: d / p for k, (p, d) in NOW.items()}
    c = Canvas("买一样多的钱，不等于冒一样多的风险", "2026-12-18 收盘，止损放在 2 倍 ATR。来源：yfinance；scenarios.d18_real_cases", 270)
    c.text(24, 66, "各买 30,000 美元，会亏多少", weight=600)
    bars(c, [(k, 30_000 * s, f"{30_000 * s:,.0f}", ORANGE) for k, s in stop.items()], 70, 270, 92, 3900)
    c.text(384, 66, "都只愿意亏 1,000 美元，能买多少", weight=600)
    bars(c, [(k, 1_000 / s, f"{1_000 / s:,.0f}", BLUE) for k, s in stop.items()], 430, 630, 92, 31_000)
    return c.svg()


def d19() -> str:
    import numpy as np

    from scenarios.d19_overfit import random_champions
    r = random_champions()
    c = Canvas("没有规律的价格里，也能挑出漂亮的冠军", "模拟：1,000 段随机价格，每段试 100 组均线，各留最好的一组。计算：scenarios.d19_overfit", 420)
    edges = np.arange(-2.5, 2.51, .25)
    for i, (name, x, color) in enumerate((("挑选用的前 3 年", r[:, 0], ORANGE), ("没见过的后 2 年", r[:, 1], BLUE))):
        top = 84 + i * 146
        ax = Axes(c, (70, top, 660, top + 100), (-2.5, 2.5), (0, 260))
        counts, _ = np.histogram(np.clip(x, -2.49, 2.49), edges)
        for n, left in zip(counts, edges):
            if n:
                h = 100 * n / 260
                c.items.append(f'<rect x="{ax.px(left) + 1:.1f}" y="{top + 100 - h:.1f}" width="{ax.px(left + .25) - ax.px(left) - 2:.1f}" height="{h:.1f}" rx="2" fill="{color}"/>')
        c.line(70, top + 100, 660, top + 100, AXIS)
        c.text(70, top - 4, name, weight=600)
        m = float(x.mean())
        c.line(ax.px(m), top - 6, ax.px(m), top + 100, SOFT, 1.5, "6 4")
        c.text(ax.px(m) + 8, top + 2, f"平均 {m:.2f}".replace("-", "−"), size=12)
        for v in (-2, -1, 0, 1, 2):
            c.text(ax.px(v), top + 118, str(v).replace("-", "−"), "middle", 12, SOFT)
    c.text(660, 376, "夏普（越大越好，0 是没用）", "end", 12, SOFT)
    return c.svg()


def d20() -> str:
    from scenarios.d20_checkup import MAIN
    plan, hold, same, weight, _ = MAIN["SPY"]
    c = Canvas("回撤小，是因为买得少，不是因为规则好", "SPY，1993-11 → 2026-12-18，未计税。来源：yfinance、FRED DTB3；scenarios.d20_checkup", 270)
    names = (("示例交易规则", plan, BLUE), (f"一直拿 {pct(weight)}", same, GRAY), ("一直满仓", hold, GRAY))
    c.text(130, 66, "年化收益", weight=600)
    bars(c, [(n, v[0], pct(v[0], 1), color) for n, v, color in names], 130, 330, 92, .12)
    c.text(430, 66, "最大回撤", weight=600)
    bars(c, [("", v[1], pct(v[1]), color) for _, v, color in names], 430, 640, 92, .60)
    return c.svg()


def d29() -> str:
    from scenarios.d29_small_sample import DRAWS
    c = Canvas("三十笔之后，有用和没用的规则还分不开", "九成情况落在线段里。用 D20 的 SPY 回测抽样 20,000 次；scenarios.d29_small_sample", 420)
    ax = Axes(c, (110, 84, 660, 344), (-.6, .8), (0, 4))
    for v in (-.6, -.4, -.2, 0, .2, .4, .6, .8):
        c.line(ax.px(v), 78, ax.px(v), 344, AXIS if v == 0 else GRID)
        c.text(ax.px(v), 363, f"{v:+.1f}R".replace("-", "−") if v else "0", "middle", 12, SOFT)
    c.text(660, 384, "算出来的平均每笔", "end", 12, SOFT)
    for i, n in enumerate((12, 30, 100, 400)):
        y = 100 + i * 66
        c.text(98, y + 14, f"{n} 笔", "end")
        for j, (true, color) in enumerate(((0.0, GRAY), (.2, BLUE))):
            a, b, _ = DRAWS[true, n]
            c.line(ax.px(a), y + j * 20, ax.px(b), y + j * 20, color, 6)
            c.dot(ax.px(true), y + j * 20, color, 6)
    c.legend(60, [("没用的规则（真实平均 0）", GRAY), ("有用的规则（真实平均 +0.2R）", BLUE)])
    return c.svg()


CHARTS: dict[str, Callable[[], str]] = {
    "d01-fed-balance-sheet": d01, "d02-price-yield": d02, "d06-leverage-trigger": d06, "d08-value-by-year": d08,
    "d10-gold-real-rate": d10, "d12-earnings-next-day": d12, "d13-combined-risk": d13, "d15-daily-leverage": d15,
    "d18-equal-money": d18, "d19-random-champions": d19, "d20-three-rulers": d20, "d29-small-sample": d29,
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in CHARTS.items():
        (OUT / f"{name}.svg").write_text(draw(), encoding="utf-8")
    print(f"已生成 {len(CHARTS)} 张图到 assets/charts/")


if __name__ == "__main__":
    main()
