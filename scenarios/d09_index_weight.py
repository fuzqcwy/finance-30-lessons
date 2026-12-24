"""D09 主线：一个只有 10 家公司的小指数，看市值加权和等权差在哪。

对应讲义：lessons/week2-asset-pricing/day09.md M3
运行：uv run python -m scenarios.d09_index_weight
全部是示例数字：巨头市值 400，其余 9 家各约 66.7，总市值 1,000。
"""

CAPS = [400.0] + [600 / 9] * 9


def weights(caps: list[float]) -> list[float]:
    return [c / sum(caps) for c in caps]


def index_return(moves: list[float], w: list[float]) -> float:
    return sum(a * b for a, b in zip(moves, w, strict=True))


def effective_n(w: list[float]) -> float:
    """等效公司数 = 1 ÷ 权重平方和。10 家等权就是 10；全压一家就是 1。"""
    return 1 / sum((x / sum(w)) ** 2 for x in w)


def buy_pressure(cash: float, w: list[float], caps: list[float] = CAPS) -> list[float]:
    """新资金按权重 w 买入，占每家市值的比例。"""
    return [cash * x / c for x, c in zip(w, caps, strict=True)]


SCENES = {"巨头 +20%，其余 −5%": [.20] + [-.05] * 9, "巨头 −20%，其余 +3%": [-.20] + [.03] * 9, "全部 +5%": [.05] * 10}


def main() -> None:
    cw, ew = weights(CAPS), [.1] * 10
    print("### ① 同样 10 家公司，两种指数（示例）\n\n| 情形 | 市值加权 | 等权 | 上涨家数 |\n|---|---:|---:|---:|")
    for k, m in SCENES.items():
        print(f"| {k} | {index_return(m, cw):+.1%} | {index_return(m, ew):+.1%} | {sum(x > 0 for x in m)}/10 |")
    after = weights([c * (1 + m) for c, m in zip(CAPS, SCENES["巨头 +20%，其余 −5%"], strict=True)])
    print(f"\n第一种情形之后，巨头权重 {cw[0]:.0%} → {after[0]:.1%}，没有任何人下单调整。")
    print(f"\n### ② 等效公司数\n\n市值加权 {effective_n(cw):.1f} 家；等权 {effective_n(ew):.0f} 家。")
    print("\n### ③ 100 的新资金买进来，占每家市值多少\n\n| 买法 | 巨头 | 其余每家 |\n|---|---:|---:|")
    for k, w in (("按市值", cw), ("等权", ew)):
        p = buy_pressure(100, w)
        print(f"| {k} | {p[0]:.1%} | {p[1]:.1%} |")


if __name__ == "__main__":
    main()
