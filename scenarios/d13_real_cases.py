"""D13 真实案例：60 日相关性的范围、标普大跌的那些周、同一个宏观标签下的不同结局、股债相关性。

对应讲义：lessons/week2-asset-pricing/day13.md M1、M3、M4；day13-extras/02
运行：uv run python -m scenarios.d13_real_cases
数据写死在本文件，2026-12-24 拉取，到 2026-12-18。来源：yfinance 复权价（SPY、GLD、TLT、BTC-USD），FRED DFII10。
重跑滚动相关：uv run python -m tools.pricing corr --help
"""

# 60 日滚动相关（每日涨跌，2017 年起）：（平均，最低，最高，最新，高于 0.6 的天数占比）
ROLL = {"SPY–GLD": (.08, -.60, .80, .49, .024), "SPY–BTC": (.26, -.44, .67, .54, .047), "GLD–BTC": (.12, None, .65, .28, None)}
ROLL_DATES = {"SPY–GLD": ("2025-07-11", "2026-06-24")}
MAR_2020_END = {"SPY–GLD": .16, "SPY–BTC": .55, "GLD–BTC": .26}
# SPY 一周跌 5% 以上（2017 年起 12 周）：（下跌比例，中位）；其他周同
BAD_WEEKS = {"QQQ": (1.0, -.075, .40, .006), "GLD": (.67, -.014, .44, .003), "BTC": (.67, -.016, .47, .005), "TLT": (.42, .007, .48, .001)}
WEEKS = {"2018-12-21": (-.071, .014, .202), "2025-04-04": (-.091, -.015, -.006), "2026-11-20": (-.086, -.092, -.138)}  # SPY、GLD、BTC
# 实际利率全年上升 50bp 以上的年份：（变动 bp，SPY，GLD，TLT，BTC）
TIGHT_YEARS = {2013: (147, .323, -.283, -.134, None), 2018: (54, -.046, -.019, -.016, -.736), 2022: (262, -.182, -.008, -.312, -.643),
               2024: (52, .249, .267, -.081, 1.211), 2026: (91, .079, -.157, -.034, -.478)}
STOCK_BOND = {2008: -.53, 2012: -.66, 2016: -.35, 2019: -.48, 2021: -.10, 2022: -.01, 2023: .14, 2024: .09, 2025: .06, 2026: .27}  # 60 日相关的年平均
BOND_HEDGE = {"2003–2021": (64, .84, .020), "2022–2026": (18, .44, -.006)}  # SPY 一周 ≤−3% 时：（次数，TLT 上涨比例，中位）


def main() -> None:
    print("### ① 60 日滚动相关（2017 年起）\n\n| | 平均 | 最低 | 最高 | 最新 |\n|---|---:|---:|---:|---:|")
    for k, (m, lo, hi, last, _) in ROLL.items():
        print(f"| {k} | {m:+.2f} | {f'{lo:+.2f}' if lo is not None else '—'} | {hi:+.2f} | {last:+.2f} |")
    print("\n2020 年 3 月底：" + "，".join(f"{k} {v:+.2f}" for k, v in MAR_2020_END.items()))
    print("\n### ② SPY 一周跌 5% 以上的 12 周\n\n| | 同周下跌 | 中位 | 其他周下跌 | 其他中位 |\n|---|---:|---:|---:|---:|")
    for k, (d, m, od, om) in BAD_WEEKS.items():
        print(f"| {k} | {d:.0%} | {m:+.1%} | {od:.0%} | {om:+.1%} |")
    print("\n| 截至周五 | SPY | GLD | BTC |\n|---|---:|---:|---:|")
    for k, v in WEEKS.items():
        print(f"| {k} | " + " | ".join(f"{x:+.1%}" for x in v) + " |")
    print("\n### ③ 都是「实际利率大升」的年份\n\n| 年 | 实际利率 | SPY | GLD | TLT | BTC |\n|---|---:|---:|---:|---:|---:|")
    for y, (r, *v) in TIGHT_YEARS.items():
        print(f"| {y} | +{r}bp | " + " | ".join(f"{x:+.1%}" if x is not None else "—" for x in v) + " |")
    print("\n### ④ 股债相关（SPY–TLT，60 日，全年平均）\n\n| 年 | 相关 |\n|---|---:|")
    for y, c in STOCK_BOND.items():
        print(f"| {y} | {c:+.2f} |")
    print("\n| SPY 一周跌 3% 以上 | 次数 | TLT 上涨 | 中位 |\n|---|---:|---:|---:|")
    for k, (n, u, m) in BOND_HEDGE.items():
        print(f"| {k} | {n} | {u:.0%} | {m:+.1%} |")


if __name__ == "__main__":
    main()
