"""D15 真实案例：TQQQ 和 QQQ 的逐年对照、横盘时的损耗；IBIT 和 BTC 差多少。

对应讲义：lessons/week3-trading-toolkit/day15.md M1、M3
运行：uv run python -m scenarios.d15_real_cases           # 写死的数字，离线可复现
      uv run python -m scenarios.d15_real_cases --live    # 从 yfinance 重算
来源：yfinance 复权价，到 2026-12-18，2026-12-24 拉取。
"""

import sys

SINCE = "2010-02-11"  # TQQQ 上市
# 每年（QQQ，TQQQ）。2020、2022、2023、2024 四年和第 4 周盲测窗口重叠，讲义不引用
YEARS = {2011: (.035, -.080), 2012: (.181, .523), 2013: (.366, 1.397), 2014: (.192, .571), 2015: (.094, .172), 2016: (.071, .114),
         2017: (.327, 1.181), 2018: (-.001, -.198), 2019: (.390, 1.338), 2021: (.274, .830), 2025: (.208, .344), 2026: (.107, .028)}
TOTAL = {"QQQ": (17.9, -.351), "TQQQ": (262.6, -.817)}  # （涨到几倍，最大回撤）
FLAT = (145, -.150, -.323)  # QQQ 一年（252 个交易日）涨跌不到 2% 时，TQQQ：（窗口数，平均，最差）；窗口互相重叠
BEAT_3X = .33  # 任意一年里，TQQQ ≥ QQQ × 3 的窗口占比
IBIT = {"BTC": -.344, "IBIT": -.350}  # 2024-04-01 → 2026-12-18
FEES = {"SPY": .000945, "QQQ": .0018, "GLD": .0040, "IAU": .0025, "IBIT": .0025, "TQQQ": .0078}  # 年费；来源见讲义


def live() -> dict[str, object]:
    import pandas as pd

    from scenarios._w3 import CUTOFF
    from tools.data import yf_close

    j = pd.concat([yf_close(t, period="max") for t in ("QQQ", "TQQQ")], axis=1).dropna().loc[:CUTOFF]
    y = j.groupby(j.index.year).last().pct_change().dropna()
    z = j.pct_change(252).dropna()
    flat = z[z["QQQ"].abs() < .02]["TQQQ"]
    b = pd.concat([yf_close(t, period="max") for t in ("BTC-USD", "IBIT")], axis=1).dropna().loc["2024-04-01":CUTOFF]
    return {
        "years": {int(k): (round(float(a), 3), round(float(c), 3)) for k, a, c in y.itertuples()},
        "total": {k: (round(float(j[k].iloc[-1] / j[k].iloc[0]), 1), round(float((j[k] / j[k].cummax() - 1).min()), 3)) for k in j},
        "flat": (len(flat), round(float(flat.mean()), 3), round(float(flat.min()), 3)),
        "beat3x": round(float((z["TQQQ"] >= 3 * z["QQQ"]).mean()), 2),
        "ibit": {k: round(float(b[k].iloc[-1] / b[k].iloc[0] - 1), 3) for k in b},
    }


def main() -> None:
    print("### ① QQQ 和 TQQQ，按年\n\n| 年 | QQQ | TQQQ | QQQ × 3 |\n|---|---:|---:|---:|")
    for y, (q, t) in YEARS.items():
        print(f"| {y} | {q:+.1%} | {t:+.1%} | {3 * q:+.1%} |")
    print(f"\n{SINCE} 以来：" + "；".join(f"{k} 涨到 {a} 倍，最大回撤 {b:.0%}" for k, (a, b) in TOTAL.items()))
    print(f"QQQ 一年里几乎没动（±2%）的 {FLAT[0]} 个窗口：TQQQ 平均 {FLAT[1]:+.0%}，最差 {FLAT[2]:+.0%}")
    print(f"任意一年，TQQQ 达到 QQQ 三倍以上的窗口占 {BEAT_3X:.0%}")
    print("\n### ② 2024-04-01 → 2026-12-18：" + "，".join(f"{k} {v:+.1%}" for k, v in IBIT.items()))
    print("\n### ③ 放 10,000 一年的费用\n\n| 基金 | 年费率 | 一年 |\n|---|---:|---:|")
    for k, f in FEES.items():
        print(f"| {k} | {f:.2%} | {f * 10_000:.0f} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
