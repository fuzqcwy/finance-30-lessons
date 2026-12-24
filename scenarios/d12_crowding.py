"""D12 主线：同样一个小利空，车上人少和人多，结局差多少。

对应讲义：lessons/week2-asset-pricing/day12.md M4
运行：uv run python -m scenarios.d12_crowding
全部是示例数字：止损单分布在 −3%、−4% …… −12% 十个价位，每档同样多。每 1 份止损卖单把价格再压低 0.1%（假设，没有用市场数据校准）。
"""

LEVELS = [i / 100 for i in range(3, 13)]
IMPACT = .001


def cascade(units_per_level: float, shock: float = .03) -> tuple[float, int]:
    """返回（最终跌幅，被触发的档数）。"""
    drop, hit = shock, 0
    while hit < len(LEVELS) and drop >= LEVELS[hit] - 1e-12:
        drop += units_per_level * IMPACT
        hit += 1
    return drop, hit


def main() -> None:
    print("### 起始利空都是 −3%（示例）\n\n| 每档止损单 | 触发几档 | 最终跌幅 |\n|---:|---:|---:|")
    for u in (0, 2, 5, 9, 10, 12):
        d, h = cascade(u)
        print(f"| {u} | {h}/10 | −{d:.1%} |")


if __name__ == "__main__":
    main()
