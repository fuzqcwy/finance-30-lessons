"""D12 进阶：从联邦基金期货的价格，倒推市场押注的加息、降息概率。

对应讲义：lessons/week2-asset-pricing/day12-extras/02
运行：uv run python -m scenarios.d12_extras
全部是示例数字：当前有效联邦基金利率 4.14%，一个月 30 天，会议在第 15 天结束，一次变动 25bp。
"""

NOW, DAYS, MEETING_DAY, STEP = 4.14, 30, 15, .25


def implied_rate_after(futures_price: float, now: float = NOW, days: int = DAYS, meeting: int = MEETING_DAY) -> float:
    """期货结算价 = 100 − 当月平均利率。会前按现在的利率算，剩下的天数解出会后利率。"""
    avg = 100 - futures_price
    return (avg * days - now * meeting) / (days - meeting)


def cut_probability(futures_price: float, **kw: float) -> float:
    """只在「不变」和「降 25bp」两种结局之间分配。"""
    return (NOW - implied_rate_after(futures_price, **kw)) / STEP


def main() -> None:
    print("### 期货价格 → 降息概率（示例）\n\n| 期货价格 | 当月平均利率 | 会后隐含利率 | 降息 25bp 的概率 |\n|---:|---:|---:|---:|")
    for p in (95.86, 95.91, 95.96, 95.985):
        print(f"| {p:.3f} | {100 - p:.3f}% | {implied_rate_after(p):.3f}% | {abs(cut_probability(p)):.0%} |")


if __name__ == "__main__":
    main()
