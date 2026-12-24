"""D14 M3–M4：宏观评分表 v1。四个维度各有写明的阈值，由数据打分，再查它在历史上有没有用。

对应讲义：lessons/week2-asset-pricing/day14.md M3、M4；day14-extras/02
运行：uv run python -m scenarios.d14_scorecard            # 用写死的 2026-12-18 快照，离线可复现
      uv run python -m scenarios.d14_scorecard --live     # 从 FRED 拉最新值（每周更新用）
      uv run python -m scenarios.d14_scorecard --history  # 重算 2015 年以来每周的分数（要联网，约 10 秒）
档位换算用 tools.pricing.macro_regime_score，和第 3 周交易计划是同一个接口。
"""

import argparse
from dataclasses import dataclass

from tools.pricing import macro_regime_score


@dataclass(frozen=True)
class Inputs:
    """五个变化量。单位：比例、百分点、十亿美元、百分点、比例。"""

    claims_26w: float  # 首次申请失业金人数的 4 周平均，比 26 周前
    core_cpi_gap: float  # 核心 CPI：近 3 个月年化 − 近 12 个月
    reserves_4w: float  # 银行准备金 4 周变化
    dgs30_4w: float  # 30Y 收益率 4 周变化
    usdjpy_2w: float  # USDJPY 两周变化


SNAPSHOT_DATE = "2026-12-18"
SNAPSHOT = Inputs(claims_26w=-.163, core_cpi_gap=.63, reserves_4w=-82.3, dgs30_4w=.06, usdjpy_2w=.007)

# 2015-01 → 2026-12 共 625 周，按当时已公布的数据打分（CPI 晚 45 天算已知；缺一个月时用前后两月插值）。2026-12-24 计算；FRED 用的是修订后的数据
HISTORY = {100: 224, 70: 322, 40: 77, 20: 2}
SWITCHES = 183
AFTER_4W = {  # 之后 4 周：（下跌比例，中位，最差一成的门槛）
    "SPY": {100: (.33, .014, -.037), 70: (.34, .016, -.045), 40: (.36, .016, -.055)},
    "GLD": {100: (.43, .006, -.038), 70: (.46, .005, -.054), 40: (.49, .001, -.028)},
    "BTC": {100: (.49, .003, -.192), 70: (.41, .040, -.167), 40: (.44, .018, -.147)},
}
SENSITIVITY = {"阈值 × 0.8": .12, "阈值 × 0.9": .045, "阈值 × 1.1": .045, "阈值 × 1.25": .106, "阈值 × 1.5": .197,
               "拿掉增长": .421, "拿掉通胀": .325, "拿掉流动性": .187, "拿掉利率和汇率": .272}  # 档位和原来不同的周占比


def signals(x: Inputs, scale: float = 1.0) -> dict[str, int]:
    """每个维度 +1 / 0 / −1。scale 只用来做敏感度检查。"""
    return {
        "growth": 1 if x.claims_26w <= 0 else -1 if x.claims_26w >= .10 * scale else 0,
        "inflation": 1 if x.core_cpi_gap <= -.3 * scale else -1 if x.core_cpi_gap >= .3 * scale else 0,
        "liquidity": 1 if x.reserves_4w >= 100 * scale else -1 if x.reserves_4w <= -100 * scale else 0,
        "rates": -1 if x.dgs30_4w >= .30 * scale or x.usdjpy_2w <= -.05 * scale else 1 if x.dgs30_4w <= 0 else 0,
    }


def score(x: Inputs, scale: float = 1.0) -> dict[str, object]:
    s = signals(x, scale)
    return macro_regime_score(s["growth"], s["inflation"], s["liquidity"], s["rates"])


def _load():
    """返回一个函数：给定日期，用当时已公布的数据算出五个输入。"""
    import pandas as pd

    from tools.data import fred

    day = pd.Timedelta(days=1)
    get = lambda name, lag: (lambda s: s.set_axis(s.index + lag * day))(fred(name).dropna())  # noqa: E731
    claims = fred("ICSA").dropna().rolling(4).mean().dropna()
    claims.index = claims.index + 5 * day  # 截至周六的数据，下周四公布
    cpi = fred("CPILFESL").asfreq("MS").interpolate()
    gap = (((cpi / cpi.shift(3)) ** 4 - 1) - (cpi / cpi.shift(12) - 1)).dropna() * 100
    gap.index = gap.index + 45 * day
    reserves, dgs30, jpy = get("WRBWFRBL", 1), get("DGS30", 0), get("DEXJPUS", 0)

    def at(when) -> Inputs:
        v = lambda s, back=0: float(s.asof(when - back * day))  # noqa: E731
        return Inputs(v(claims) / v(claims, 182) - 1, v(gap), (v(reserves) - v(reserves, 28)) / 1000,
                      v(dgs30) - v(dgs30, 28), v(jpy) / v(jpy, 14) - 1)

    return at


def live() -> tuple[str, Inputs]:
    import pandas as pd

    today = pd.Timestamp.today().normalize()
    return f"{today:%Y-%m-%d}", _load()(today)


def history(start: str = "2015-01-02", end: str = "2026-12-18") -> dict[str, object]:
    import pandas as pd

    at = _load()
    rows = [at(d) for d in pd.date_range(start, end, freq="W-FRI")]
    tiers = [round(score(x)["risk_budget_mult"] * 100) for x in rows]
    changed = sum(round(score(x, .8)["risk_budget_mult"] * 100) != t for x, t in zip(rows, tiers, strict=True))
    return {"count": {k: tiers.count(k) for k in HISTORY}, "switches": sum(a != b for a, b in zip(tiers, tiers[1:], strict=False)),
            "scale_0.8": changed / len(rows)}


def show(date: str, x: Inputs) -> None:
    s, r = signals(x), score(x)
    print(f"### ① 本周评分（数据截至 {date}）\n\n| 维度 | 看什么 | 读数 | +1 | −1 | 得分 |\n|---|---|---:|---|---|---:|")
    print(f"| 增长 | 首次申请失业金（4 周平均）比 26 周前 | {x.claims_26w:+.1%} | ≤ 0 | ≥ +10% | {s['growth']:+d} |")
    print(f"| 通胀 | 核心 CPI：近 3 个月年化 − 近 12 个月 | {x.core_cpi_gap:+.2f} 点 | ≤ −0.3 | ≥ +0.3 | {s['inflation']:+d} |")
    print(f"| 流动性 | 银行准备金 4 周变化 | {x.reserves_4w * 10:+,.0f} 亿 | ≥ +1,000 亿 | ≤ −1,000 亿 | {s['liquidity']:+d} |")
    print(f"| 利率和汇率 | 30Y 4 周；USDJPY 两周 | {x.dgs30_4w * 100:+.0f}bp；{x.usdjpy_2w:+.1%} | 30Y ≤ 0 且日元没急升 | 30Y ≥ +30bp 或 USDJPY ≤ −5% | {s['rates']:+d} |")
    print(f"\n总分 {r['total_score']:+d} → {r['tier']}，系数 {r['risk_budget_mult']:.0%}")


def main() -> None:
    p = argparse.ArgumentParser(description="宏观评分表 v1")
    p.add_argument("--live", action="store_true", help="从 FRED 拉最新值")
    p.add_argument("--history", action="store_true", help="重算历史分布")
    a = p.parse_args()
    if a.history:
        print(history())
        return
    show(*(live() if a.live else (SNAPSHOT_DATE, SNAPSHOT)))
    n = sum(HISTORY.values())
    print(f"\n### ② 2015 年以来 {n} 周\n\n| 档位 | 周数 | 占比 |\n|---:|---:|---:|")
    for k, v in HISTORY.items():
        print(f"| {k}% | {v} | {v / n:.1%} |")
    print(f"\n换档 {SWITCHES} 次，占 {SWITCHES / (n - 1):.0%} 的周。")
    print("\n### ③ 打完分之后的 4 周（20% 档只有 2 周，不列）\n\n| 标的 | 档位 | 下跌比例 | 中位 | 最差一成 |\n|---|---:|---:|---:|---:|")
    for k, d in AFTER_4W.items():
        for t, (dn, m, q) in d.items():
            print(f"| {k} | {t}% | {dn:.0%} | {m:+.1%} | ≤ {q:.1%} |")
    print("\n### ④ 改一改规则，有多少周会换到别的档\n\n| 改动 | 档位不同的周 |\n|---|---:|")
    for k, v in SENSITIVITY.items():
        print(f"| {k} | {v:.1%} |")


if __name__ == "__main__":
    main()
