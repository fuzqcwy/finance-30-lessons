"""D15 进阶：损耗能不能用一条公式估；反向基金和备兑基金拆开看。

对应讲义：lessons/week3-trading-toolkit/day15-extras/01、02
运行：uv run python -m scenarios.d15_extras           # 写死的数字，离线可复现
      uv run python -m scenarios.d15_extras --live    # 从 yfinance 重算
来源：yfinance 复权价（含分红），到 2026-12-18，2026-12-24 拉取。
"""

import math
import sys

# 年：（QQQ 年化波动, QQQ 涨跌, TQQQ 涨跌, 当年已过的年数）
REAL = {2017: (.103, .327, 1.181, 1.0), 2018: (.229, -.001, -.198, 1.0), 2025: (.236, .208, .344, .99), 2026: (.248, .107, .028, .96)}
INVERSE = {2011: (.019, -.078), 2015: (.012, -.042), 2018: (-.046, .049), 2025: (.177, -.114)}  # （SPY，SH）
SH_SINCE_2006 = (.094, 8.45)  # 1 元变成多少：SH，SPY
COVERED = {"QYLD": (2.69, -.248), "QQQ": (8.59, -.351)}  # 2014-01-02 起：（1 元变多少，最大回撤）


def estimate(index_return: float, k: float, vol: float, years: float = 1.0) -> float:
    """每日重置 k 倍的估计：(1+R)^k × e^(−k(k−1)/2 × 波动² × 年数) − 1。不含费用和借钱的利息。"""
    return (1 + index_return) ** k * math.exp(-k * (k - 1) / 2 * vol**2 * years) - 1


def live() -> dict[str, object]:
    import pandas as pd

    from scenarios._w3 import CUTOFF
    from tools.data import yf_close

    def pair(a: str, b: str, start: str | None = None) -> pd.DataFrame:
        return pd.concat([yf_close(t, period="max") for t in (a, b)], axis=1, sort=True).dropna().loc[start:CUTOFF]

    r, real = pair("QQQ", "TQQQ").pct_change().dropna(), {}
    for y in REAL:
        x = r.loc[str(y)]
        tot = (1 + x).prod() - 1
        real[y] = tuple(round(float(v), 3) for v in (x["QQQ"].std() * 252**.5, tot["QQQ"], tot["TQQQ"])) + (round(len(x) / 252, 2),)
    s, c = pair("SPY", "SH"), pair("QYLD", "QQQ", "2014-01-02")
    y = s.groupby(s.index.year).last().pct_change()
    return {"real": real, "inverse": {k: tuple(float(v) for v in y.loc[k].round(3)) for k in INVERSE},
            "sh": tuple(round(float(s[k].iloc[-1] / s[k].iloc[0]), 3) for k in ("SH", "SPY")),
            "covered": {k: (round(float(c[k].iloc[-1] / c[k].iloc[0]), 2), round(float((c[k] / c[k].cummax() - 1).min()), 3)) for k in c}}


def main() -> None:
    print("### ① 指数一年后不涨不跌，基金剩多少（公式估计，不含费用）\n\n| 指数年化波动 | 2 倍 | 3 倍 | 反向 1 倍 |\n|---:|---:|---:|---:|")
    for v in (.10, .15, .25, .60):
        print(f"| {v:.0%} | " + " | ".join(f"{estimate(0, k, v):+.1%}" for k in (2, 3, -1)) + " |")
    print("\n### ② 公式和真实 TQQQ\n\n| 年 | QQQ | 年化波动 | 公式估计 | TQQQ 真实 | 差 |\n|---|---:|---:|---:|---:|---:|")
    for y, (v, q, t, n) in REAL.items():
        e = estimate(q, 3, v, n)
        print(f"| {y} | {q:+.1%} | {v:.1%} | {e:+.1%} | {t:+.1%} | {100 * (t - e):+.0f} 点 |")
    print("\n### ③ 反向基金：SPY 和 SH\n\n| 年 | SPY | SH |\n|---|---:|---:|")
    for y, (a, b) in INVERSE.items():
        print(f"| {y} | {a:+.1%} | {b:+.1%} |")
    print(f"\n2006 年中以来，1 元 SH 剩 {SH_SINCE_2006[0]:.2f}，1 元 SPY 变成 {SH_SINCE_2006[1]:.2f}")
    print("\n### ④ 备兑基金：2014 年初的 1 元（含分红再投入）\n\n| 基金 | 变成 | 最大回撤 |\n|---|---:|---:|")
    for k, (a, b) in COVERED.items():
        print(f"| {k} | {a:.2f} | {b:.0%} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
