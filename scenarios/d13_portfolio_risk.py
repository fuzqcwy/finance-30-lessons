"""D13 主线：相关性怎么算；三笔 1R 合起来是几 R；「一起跌」为什么不等于「相关性高」；同样的金额为什么不是同样的风险。

对应讲义：lessons/week2-asset-pricing/day13.md M1–M3、M5
运行：uv run python -m scenarios.d13_portfolio_risk
全部是示例数字。R = 一笔交易最多愿意亏的钱（第 3 周 D15 起用它定仓位）。
"""

import numpy as np

from tools.risk import effective_portfolio_risk

DAYS_A = [1, -1, 2, -2, 0]  # 五天涨跌，%
PAIRS = {"同步": [2, -2, 4, -4, 0], "相反": [-1, 1, -2, 2, 0], "无关": [1, 1, -1, -1, 0]}
VOL = {"SPY": .174, "GLD": .158, "BTC": .685}  # 2017 年以来每周涨跌算出的年化波动
CORR3 = [[1, .22, .20], [.22, 1, .13], [.20, .13, 1]]  # 同期每周涨跌的相关系数


def corr(a: list[float], b: list[float]) -> float:
    """协同变动 ÷ 各自变动幅度。"""
    x, y = np.asarray(a, float) - np.mean(a), np.asarray(b, float) - np.mean(b)
    return float((x * y).sum() / np.sqrt((x**2).sum() * (y**2).sum()))


def combined(rho: float, n: int = 3) -> float:
    m = [[1.0 if i == j else rho for j in range(n)] for i in range(n)]
    return effective_portfolio_risk([1.0] * n, m)


def independent_bets(rho: float, n: int = 3) -> float:
    """等效几笔互不相关的押注：同样的总风险敞口，除以合起来的风险，再平方。"""
    return (n / combined(rho, n)) ** 2


def crash_window() -> tuple[list[float], list[float]]:
    """60 天：55 天里两者互不相关（A 每天 ±1%，B 每天 ±4%），最后 5 天一起跌（A 每天 −1.6%，B 每天 −2.4%）。"""
    a = [1, 1, -1, -1] * 13 + [1, -1, 0] + [-1.6] * 5
    b = [4, -4, 4, -4] * 13 + [0, 0, 0] + [-2.4] * 5
    return a, b


def risk_share(weights: dict[str, float]) -> dict[str, float]:
    """每样东西贡献了组合波动的几成。"""
    k = list(VOL)
    cov = np.outer(list(VOL.values()), list(VOL.values())) * np.asarray(CORR3)
    w = np.array([weights[x] for x in k])
    part = w * (cov @ w)
    return dict(zip(k, (part / part.sum()).tolist(), strict=True))


def main() -> None:
    print("### ① 五天的涨跌（示例，%）\n\n| | 第 1 天 | 2 | 3 | 4 | 5 | 和甲的相关系数 |\n|---|---:|---:|---:|---:|---:|---:|")
    print("| 甲 | " + " | ".join(f"{x:+d}" for x in DAYS_A) + " | |")
    for k, v in PAIRS.items():
        print(f"| {k} | " + " | ".join(f"{x:+d}" for x in v) + f" | {corr(DAYS_A, v):+.2f} |")
    print("\n### ② 三笔各 1R，两两相关性相同（示例）\n\n| 相关性 | 合起来 | 等效几笔独立押注 |\n|---:|---:|---:|")
    for r in (0, .2, .5, .85, .9, 1):
        print(f"| {r} | {combined(r):.2f}R | {independent_bets(r):.1f} |")
    a, b = crash_window()
    prod = lambda s: np.prod([1 + x / 100 for x in s]) - 1  # noqa: E731
    print(f"\n### ③ 一起跌，相关系数却很低（示例）\n\n最后 5 天 A {prod(a[-5:]):+.1%}，B {prod(b[-5:]):+.1%}；60 天相关系数 {corr(a, b):+.2f}。")
    print("\n### ④ 风险来自谁\n\n| 组合（SPY / GLD / BTC） | SPY | GLD | BTC |\n|---|---:|---:|---:|")
    for name, w in (("各三分之一", (1 / 3, 1 / 3, 1 / 3)), ("60 / 30 / 10", (.6, .3, .1)), ("80 / 15 / 5", (.8, .15, .05))):
        s = risk_share(dict(zip(VOL, w, strict=True)))
        print(f"| {name} | " + " | ".join(f"{s[k]:.0%}" for k in VOL) + " |")


if __name__ == "__main__":
    main()
