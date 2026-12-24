"""D09 主线：豆子咖啡的一年回报拆成盈利、估值、股息；再看回购怎样改变每股盈利。

对应讲义：lessons/week2-asset-pricing/day09.md M1、M2
运行：uv run python -m scenarios.d09_return_split
全部是示例数字，单位：百万美元、百万股。起点沿用 D08：净利润 100，1 亿股，股价 20，PE 20。
"""

from tools.pricing import equity_return_decomposition

PROFIT, SHARES, PRICE, CASH_OUT = 100.0, 100.0, 20.0, 60.0
YEARS = {"甲 盈利带动": (.12, 20, 20, .02), "乙 估值带动": (0.0, 20, 24, .02), "丙 盈利涨、估值缩": (.10, 20, 17, .02)}


def buyback(price: float, cash: float = CASH_OUT, new_shares: float = 0.0) -> dict[str, float]:
    """用 cash 按 price 回购并注销；new_shares 是同一年发给员工的新股。公司总价值扣掉花出去的现金。"""
    bought = cash / price
    left = SHARES - bought + new_shares
    eps = PROFIT / left
    value = price * SHARES - cash
    return {"bought": bought, "shares": left, "eps": eps, "eps_change": eps / (PROFIT / SHARES) - 1, "fair_price": value / left}


def main() -> None:
    print("### ① 三种年份（示例）\n\n| 年份 | 盈利变动 | PE | 估值变动 | 股价变动 | 股息 | 总回报 |\n|---|---:|---:|---:|---:|---:|---:|")
    for k, (g, a, b, d) in YEARS.items():
        x = equity_return_decomposition(g, a, b, d)
        print(f"| {k} | {g:+.1%} | {a} → {b} | {x['multiple_change']:+.1%} | {x['price_return']:+.1%} | {d:+.1%} | {x['total_return']:+.1%} |")
    print("\n### ② 之后一年 PE 回到 20，盈利都 +5%\n\n| 起点 | 股价变动 |\n|---|---:|")
    for k, pe in (("甲（PE 20）", 20), ("乙（PE 24）", 24), ("丙（PE 17）", 17)):
        print(f"| {k} | {equity_return_decomposition(.05, pe, 20)['price_return']:+.1%} |")
    print("\n### ③ 同样 60 的现金：分红还是回购\n\n| 做法 | 股数 | EPS | 每股价值 | 你持有 1 股，手里共有 |\n|---|---:|---:|---:|---:|")
    after = (PRICE * SHARES - CASH_OUT) / SHARES
    print(f"| 分红，每股 {CASH_OUT / SHARES:.2f} | {SHARES:.0f} | {PROFIT / SHARES:.2f} | {after:.2f} | {after + CASH_OUT / SHARES:.2f} |")
    b = buyback(PRICE)
    print(f"| 按 20 回购 | {b['shares']:.0f} | {b['eps']:.3f} | {b['fair_price']:.2f} | {b['fair_price']:.2f} |")
    print("\n### ④ 回购对 EPS 的效果取决于买价和增发\n\n| 情形 | 买回 | 剩余股数 | EPS 变动 |\n|---|---:|---:|---:|")
    for k, x in (("股价 20（PE 20）", buyback(20)), ("股价 40（PE 40）", buyback(40)), ("股价 20，同年给员工发 3 百万股", buyback(20, new_shares=3))):
        print(f"| {k} | {x['bought']:.1f} | {x['shares']:.1f} | {x['eps_change']:+.1%} |")


if __name__ == "__main__":
    main()
