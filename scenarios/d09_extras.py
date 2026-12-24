"""D09 进阶：1 美元流入能推高多少市值；「回购静默期」里股市是不是更晃。

对应讲义：lessons/week2-asset-pricing/day09-extras/01、02
运行：uv run python -m scenarios.d09_extras
静默期没有统一公布的日期，这里用代理：每个日历季度最后 14 天，加下季度前 25 天（很多公司财年和日历不同，所以只是近似）。
SPY 复权日收益，yfinance，1993-02 → 2026-12-18，2026-12-24 拉取。
"""

# （天数，年化波动，下跌天数比例，单日跌超 2% 的比例）
WINDOWS = {"1993–2026": {"代理静默期": (2584, .184, .44, .034), "其他": (3384, .186, .45, .038)},
           "2013–2026": {"代理静默期": (1523, .168, .44, .031), "其他": (1990, .170, .45, .030)}}


def flow_effect(flow: float, market_cap: float, multiplier: float) -> float:
    """流入 flow，占总市值的比例 × 乘数 = 指数变动。"""
    return flow / market_cap * multiplier


def main() -> None:
    print("### ① 流入占总市值 1% 时，指数涨多少（示例）\n\n| 乘数 | 指数变动 |\n|---:|---:|")
    for m in (0.33, 1, 5, 7):
        print(f"| {m} | {flow_effect(1, 100, m):+.1%} |")
    print("\n### ② 代理静默期对其他日子（SPY）\n\n| 时期 | 日子 | 天数 | 年化波动 | 下跌天数 | 单日跌超 2% |\n|---|---|---:|---:|---:|---:|")
    for p, rows in WINDOWS.items():
        for k, (n, v, d, t) in rows.items():
            print(f"| {p} | {k} | {n:,} | {v:.1%} | {d:.0%} | {t:.1%} |")


if __name__ == "__main__":
    main()
