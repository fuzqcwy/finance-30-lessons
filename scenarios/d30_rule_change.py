"""D30：看着四场盲测去改规则，会改成什么；换一场、换更长的历史，还对不对。

对应讲义：lessons/week4-live-practice/day30.md M2；day30-extras/01。四场的数字含剧透，走完 D26 再看。
运行：uv run python -m scenarios.d30_rule_change           # 离线可复现
      uv run python -m scenarios.d30_rule_change --live    # 从 yfinance 重算 ②
① 来自 scenarios.w4_debrief；② 用 D20 的单标的回测（到 2026-12-18，2026-12-24 计算）。
"""

import sys

from scenarios.w4_debrief import ACCOUNT_R, total

RULES = {1.5: "止损 1.5 倍 ATR", 2.0: "照计划", 3.0: "止损 3 倍 ATR", 4.0: "止损 4 倍 ATR"}
# 标的 → 倍数 → 年化（每笔冒 1%，现金不计息）、每笔平均 R
LONG = {"SPY": {1.5: (.003, .05), 2.0: (.004, .06), 3.0: (.011, .28), 4.0: (.007, .23)},
        "GLD": {1.5: (.016, .26), 2.0: (.018, .39), 3.0: (.016, .49), 4.0: (.013, .47)},
        "BTC": {1.5: (.090, 1.12), 2.0: (.088, 1.52), 3.0: (.063, 1.49), 4.0: (.057, 1.79)}}


def ranking(skip: str | None = None) -> list[float]:
    """按四场合计的账户 R 从好到差排；skip 去掉其中一场。"""
    return sorted(RULES, key=lambda m: -total(RULES[m], skip))


def live() -> dict[str, dict[float, tuple[float, float]]]:
    from scenarios import _w3 as w
    from tools.backtest import run_trend_backtest

    out: dict[str, dict[float, tuple[float, float]]] = {}
    for k in w.TICKERS:
        for m in RULES:
            x = run_trend_backtest(w.bars(k), fee_bps=w.COST_BPS[k], slippage_bps=0, atr_mult=m)
            out.setdefault(k, {})[m] = (round(x["cagr"], 3), round(x["expectancy_r"], 2))
    return out


def main() -> None:
    cases = list(ACCOUNT_R["照计划"])
    print("### ① 只改止损倍数，四场各是多少账户 R\n\n| 倍数 | " + " | ".join(cases) + " | 合计 | 去掉 D26 |\n|---:|" + "---:|" * 6)
    for m, name in RULES.items():
        print(f"| {m:g} | " + " | ".join(f"{ACCOUNT_R[name][c]:+.2f}" for c in cases) + f" | {total(name):+.2f} | {total(name, 'D26'):+.2f} |")
    print(f"\n四场合计最好的是 {ranking()[0]:g} 倍；去掉 D26，它排第 {ranking('D26').index(ranking()[0]) + 1}（共 4）。")
    print("\n### ② 放到全部历史里\n\n| 标的 | " + " | ".join(f"{m:g} 倍" for m in RULES) + " |\n|---|" + "---:|" * 4)
    for k, v in LONG.items():
        print(f"| {k} | " + " | ".join(f"{c:.1%}（{r:+.2f}R）" for c, r in v.values()) + " |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
