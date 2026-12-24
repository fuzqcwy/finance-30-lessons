"""D12 主线：公布之前，价格是各种结局的加权平均；公布之后，只剩一个结局。

对应讲义：lessons/week2-asset-pricing/day12.md M1、M2
运行：uv run python -m scenarios.d12_expectations
全部是示例数字，沿用豆子咖啡（D08：每股盈利 1.00，股价 20）。
"""

from tools.pricing import expectation_surprise

# 局面：[(结局，概率，公布后股价)]
CASES = {
    "半信半疑": [("好", .5, 24.0), ("差", .5, 12.0)],
    "比较乐观": [("好", .7, 24.0), ("差", .3, 12.0)],
    "几乎认定会好": [("好", .9, 24.0), ("差", .1, 12.0)],
}
THREE = [("特别好", .5, 30.0), ("好", .35, 22.0), ("差", .15, 12.0)]
# 名称：（实际，一致预期，抢跑预期，越高越好）
RELEASES = {"每股盈利": (2.10, 2.00, 2.30, True), "CPI 同比 %，对股市": (3.4, 3.3, 3.6, False), "失业率 %，对经济": (4.6, 4.4, None, False)}


def price(case: list[tuple[str, float, float]]) -> float:
    if abs(sum(p for _, p, _ in case) - 1) > 1e-9:
        raise ValueError("概率之和必须为 1")
    return sum(p * v for _, p, v in case)


def moves(case: list[tuple[str, float, float]]) -> dict[str, float]:
    now = price(case)
    return {k: v / now - 1 for k, _, v in case}


def main() -> None:
    print("### ① 越认定，好消息越不值钱（示例）\n\n| 公布前的看法 | 好的概率 | 公布前股价 | 结果是好 | 结果是差 |\n|---|---:|---:|---:|---:|")
    for k, c in CASES.items():
        m = moves(c)
        print(f"| {k} | {c[0][1]:.0%} | {price(c):.1f} | {m['好']:+.1%} | {m['差']:+.1%} |")
    m = moves(THREE)
    print(f"\n### ② 三种结局：公布前股价 {price(THREE):.1f}\n\n| 结局 | 概率 | 公布后 | 涨跌 |\n|---|---:|---:|---:|")
    for k, p, v in THREE:
        print(f"| {k} | {p:.0%} | {v:.0f} | {m[k]:+.1%} |")
    print("\n### ③ 三个数据，先定方向\n\n| 数据 | 实际 | 一致预期 | 抢跑预期 | 判定 |\n|---|---:|---:|---:|---|")
    for k, (a, c, w, up) in RELEASES.items():
        r = expectation_surprise(a, c, w, higher_is_better=up)
        print(f"| {k} | {a} | {c} | {w if w is not None else '—'} | {str(r['regime']).split('（')[0]} |")


if __name__ == "__main__":
    main()
