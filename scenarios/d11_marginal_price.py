"""D11 主线：总量固定，不等于价格固定。价格由今天愿意卖的人和今天带钱来的人决定。

对应讲义：lessons/week2-asset-pricing/day11.md M1、M2
运行：uv run python -m scenarios.d11_marginal_price
全部是示例数字：一种只有 1,000 枚的币，现价 100，总市值 100,000。卖单从 101 起，每高 1 美元多出几枚。
"""

COINS, PRICE = 1000, 100


def buy(cash: float, per_level: float, start: int = PRICE) -> tuple[float, float]:
    """带 cash 从最便宜的卖单吃起，返回（最后成交价，买到的枚数）。"""
    price, got = start, 0.0
    while cash > 1e-9:
        price += 1
        qty = min(per_level, cash / price)
        got += qty
        cash -= qty * price
    return price, got


def halving_effect(days: int, daily: float = 1.0) -> float:
    """减半后，days 天里少卖出来的枚数。"""
    return daily / 2 * days


def main() -> None:
    print("### ① 同样 2,000 美元买进来（示例）\n\n| 卖单 | 最后价格 | 总市值增加 | 是投入的几倍 |\n|---|---:|---:|---:|")
    for name, k in (("厚：每档 10 枚", 10), ("中：每档 5 枚", 5), ("薄：每档 2 枚", 2)):
        p, _ = buy(2000, k)
        cap = (p - PRICE) * COINS
        print(f"| {name} | {p} | {cap:,.0f} | {cap / 2000:.1f} |")
    print(f"\n### ② 减半（示例）\n\n原来每天新挖 1 枚，减半后 0.5 枚。30 天少出 {halving_effect(30):.0f} 枚，占总量 {halving_effect(30) / COINS:.1%}；若有 5% 的持有者改主意要卖，就是 {COINS * .05:.0f} 枚。")


if __name__ == "__main__":
    main()
