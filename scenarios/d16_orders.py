"""D16：四种订单、成本换成 R、换手。

对应讲义：lessons/week3-trading-toolkit/day16.md M1–M3
运行：uv run python -m scenarios.d16_orders
全部是示例数字。1R = 这笔交易计划中最多亏的钱。
"""

ASKS = [(100.02, 300), (100.05, 500), (100.12, 1000)]  # 卖单：（价格，股数），从便宜到贵
BIDS = [(99.98, 300), (99.93, 500), (99.80, 1200)]  # 买单：从贵到便宜


def fill(book: list[tuple[float, int]], qty: int) -> float:
    """市价单一层一层吃掉对面的挂单，返回平均成交价。"""
    left, cash = qty, 0.0
    for price, size in book:
        take = min(left, size)
        cash, left = cash + take * price, left - take
    if left:
        raise ValueError("挂单不够")
    return cash / qty


def gap_result(kind: str, opens: float, then: float, entry: float = 100, stop: float = 98, limit: float = 97.8) -> float:
    """持有一夜，第二天开在 opens，之后走到 then。返回亏了几 R（每股 1R = entry − stop）。"""
    r = entry - stop
    if kind == "止损市价":
        return (min(stop, opens) - entry) / r  # 开盘就低于止损价，按开盘价成交
    if kind == "止损限价":
        if opens >= limit:
            return (limit - entry) / r
        return ((limit if then >= limit else then) - entry) / r  # 没成交就一直拿着
    if kind == "事前减半":
        return .5 * (min(stop, opens) - entry) / r  # 一半昨天按 entry 卖掉，另一半用止损市价
    raise ValueError(kind)


def cost_in_r(round_trip: float, stop_distance: float) -> float:
    return round_trip / stop_distance


def breakeven_win_rate(cost_r: float, payoff: float = 1.0) -> float:
    """赢一笔赚 payoff R、输一笔亏 1R，每笔再付 cost_r，胜率要多高才不亏。"""
    return (1 + cost_r) / (1 + payoff)


def main() -> None:
    print("### ① 市价买 / 卖 N 股，平均成交在哪（示例盘口，中间价 100.00）\n\n| 股数 | 买入均价 | 卖出均价 | 买完立刻卖，每股亏 |\n|---:|---:|---:|---:|")
    for q in (100, 300, 1000):
        b, s = fill(ASKS, q), fill(BIDS, q)
        print(f"| {q} | {b:.3f} | {s:.3f} | {b - s:.3f} |")
    print("\n### ② 100 买入，止损 98，第二天直接开在 96\n\n| 做法 | 之后反弹到 99 | 之后跌到 90 |\n|---|---:|---:|")
    for k in ("止损市价", "止损限价", "事前减半"):
        print(f"| {k} | {gap_result(k, 96, 99):+.1f}R | {gap_result(k, 96, 90):+.1f}R |")
    print("\n### ③ 往返成本占几 R\n\n| 交易 | 往返成本 | 止损距离 | 成本 | 赚 1R 亏 1R 时，胜率要高于 |\n|---|---:|---:|---:|---:|")
    for n, c, d in (("SPY 日线", .0006, .033), ("BTC 日线", .003, .128), ("BTC 日内", .003, .005)):
        x = cost_in_r(c, d)
        print(f"| {n} | {c:.2%} | {d:.1%} | {x:.2f}R | {breakeven_win_rate(x):.0%} |")
    print("\n### ④ BTC 一年来回 N 次，往返 0.30%，光成本吃掉多少\n\n| 次数 | 每次全仓 | 每次按 1% 风险、止损 12.8% 定仓位 |\n|---:|---:|---:|")
    for n in (15, 200):
        print(f"| {n} | {1 - (1 - .003) ** n:.0%} | {n * .01 * cost_in_r(.003, .128):.1%} |")


if __name__ == "__main__":
    main()
