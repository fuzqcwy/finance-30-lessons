"""D18：先定能亏多少，再算买多少；相关性折算和它的盲区。

对应讲义：lessons/week3-trading-toolkit/day18.md M1、M3–M5；day18-extras/01、02
运行：uv run python -m scenarios.d18_sizing
全部是示例数字，算法用 tools/risk.py。
"""

import numpy as np

from tools.risk import correlation_adjusted_units, position_size

ACCOUNT = 100_000


def third_trade(corr: float, macro: float = .7, entry: float = 500, stop: float = 480) -> dict[str, float]:
    """已有两笔各 1% 风险，再开第三笔。"""
    return correlation_adjusted_units(ACCOUNT, .01, entry, stop, [.01, .01], [corr, corr], macro_mult=macro)


def in_order(corr: float, n: int = 3, risk: float = .01) -> list[float]:
    """同样的 n 笔依次开仓，每笔拿到多少风险（占净值）。只缩新仓，不动旧仓。"""
    got: list[float] = []
    for _ in range(n):
        got.append(correlation_adjusted_units(ACCOUNT, risk, 100, 90, got, [corr] * len(got))["final_risk_pct"])
    return got


def bad_day(risks: list[float], times: list[float]) -> float:
    """每笔实际亏了止损距离的几倍，合起来占净值多少。"""
    return -sum(r * t for r, t in zip(risks, times, strict=True))


def kelly(win_rate: float, payoff: float) -> float:
    return win_rate - (1 - win_rate) / payoff


def simulate(fraction: float, win_rate: float, payoff: float, trades: int = 200, paths: int = 10_000, seed: int = 0) -> tuple[float, float]:
    """每笔冒净值 fraction 的风险。返回（结束时净值的中位数, 最大回撤的中位数）。"""
    win = np.random.default_rng(seed).random((paths, trades)) < win_rate
    eq = np.cumprod(np.where(win, 1 + fraction * payoff, 1 - fraction), axis=1)
    eq = np.concatenate([np.ones((paths, 1)), eq], axis=1)
    dd = (eq / np.maximum.accumulate(eq, axis=1) - 1).min(axis=1)
    return float(np.median(eq[:, -1])), float(np.median(dd))


def main() -> None:
    print("### ① 一道除法（账户 100,000，单笔 1%）\n\n| 入场 | 止损 | 档位 | 能亏 | 每份亏 | 买多少 | 名义金额 |\n|---:|---:|---:|---:|---:|---:|---:|")
    for e, s, m in ((250, 240, 1.0), (250, 240, .7), (100, 92, .4)):
        p = position_size(ACCOUNT, .01, e, s, risk_budget_mult=m)
        print(f"| {e} | {s} | {m:.0%} | {p['risk_amount']:,.0f} | {e - s} | {p['units']:.0f} | {p['notional']:,.0f} |")
    print("\n### ② 已有两笔各 1%，再开第三笔（500 买、480 止损，70% 档）\n\n| 和旧仓的平均相关性 | 折算系数 | 新仓风险 | 买多少股 | 组合等效风险 | 全部止损直接相加 |\n|---:|---:|---:|---:|---:|---:|")
    for c in (.1, .5, .85):
        r = third_trade(c)
        print(f"| {c} | {r['corr_scale']:.2f} | {r['final_risk_pct']:.2%} | {r['units']:.1f} | {r['post_effective_risk_pct']:.2%} | {r['all_stopped_pct']:.2%} |")
    print("\n### ③ 同样三笔，先后不同\n\n| 相关性 | 第 1 笔 | 第 2 笔 | 第 3 笔 | 合计 |\n|---:|---:|---:|---:|---:|")
    for c in (.1, .5, .85):
        g = in_order(c)
        print(f"| {c} | " + " | ".join(f"{x:.2%}" for x in g) + f" | {sum(g):.2%} |")
    g = in_order(.5)
    print("\n### ④ 相关性 0.5 时开满三笔，坏一天亏多少\n\n| 情形 | 占净值 |\n|---|---:|")
    for name, t in (("三笔都按止损价成交", [1, 1, 1]), ("第 1 笔跳空 2 倍，其余正常", [2, 1, 1]), ("三笔都跳空 2 倍", [2, 2, 2])):
        print(f"| {name} | {bad_day(g, t):.1%} |")
    print(f"\n### ⑤ 估错胜率时的凯利（赢 1.5R、输 1R，200 笔，模拟）\n\n以为胜率 50% → 凯利 {kelly(.5, 1.5):.1%}；真实 45% → 凯利 {kelly(.45, 1.5):.1%}\n\n| 每笔冒险 | 期末净值中位 | 最大回撤中位 |\n|---:|---:|---:|")
    for f in (.01, .02, kelly(.45, 1.5), kelly(.5, 1.5)):
        end, dd = simulate(f, .45, 1.5)
        print(f"| {f:.1%} | {end:.2f} | {dd:.0%} |")


if __name__ == "__main__":
    main()
