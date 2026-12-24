"""D21：熔断用什么单位、历史上会响几次；急着回本的代价。

对应讲义：lessons/week3-trading-toolkit/day21.md M3、M4；day21-extras/02
运行：uv run python -m scenarios.d21_stress           # 历史部分写死，离线可复现
      uv run python -m scenarios.d21_stress --live    # 从 yfinance 重跑历史部分
①③ 是示例；② 用 D20 的计划回测：三个标的各冒 1% 风险、不做相关性折算、现金不计息，2015-06 → 2026-12-18，每个工作日把三样的盈亏相加。
"""

import sys

import numpy as np

from tools.risk import account_r, check_circuit_breaker, correlation_adjusted_units

HISTORY = {"工作日天数": 3014, "单日 ≤ −1R": 61, "单日 ≤ −2R": 7, "单周 ≤ −2R": 4, "单周 ≤ −5R": 0, "最差一天（R）": -2.50, "最差一周（R）": -2.51}


def three_trades(macro: float, corr: float) -> list[float]:
    """按计划依次开三笔，每笔占净值的风险。"""
    got: list[float] = []
    for _ in range(3):
        got.append(correlation_adjusted_units(100_000, .01, 100, 90, got, [corr] * len(got), macro_mult=macro)["final_risk_pct"])
    return got


def chase(normal: float = .01, after_loss: float = .01, stop_after: int | None = None, days: int = 250, per_day: int = 5,
          win_rate: float = .45, tilt: float = .45, payoff: float = 1.3, paths: int = 4000, seed: int = 0) -> tuple[float, float]:
    """每天最多 per_day 笔；当天一亏就把单笔改成 after_loss、胜率变成 tilt；当天亏满 stop_after 笔就停手。返回（一年后净值中位, 最大回撤中位）。"""
    draw = np.random.default_rng(seed).random((paths, days, per_day))
    eq, peak, dd = np.ones(paths), np.ones(paths), np.zeros(paths)
    for d in range(days):
        lost = np.zeros(paths, int)
        for i in range(per_day):
            live_ = np.ones(paths, bool) if stop_after is None else lost < stop_after
            size = np.where(lost > 0, after_loss, normal) * live_
            win = draw[:, d, i] < np.where(lost > 0, tilt, win_rate)
            eq *= np.where(win, 1 + size * payoff, 1 - size)
            lost += ~win & live_
            peak = np.maximum(peak, eq)
            dd = np.minimum(dd, eq / peak - 1)
    return float(np.median(eq)), float(np.median(dd))


def live() -> dict[str, float]:
    import pandas as pd

    from scenarios import _w3 as w
    from tools.backtest import run_trend_backtest

    # 三份账户相加，所以现金不计息，免得利息算三遍
    eq = pd.concat({k: run_trend_backtest(w.bars(k), fee_bps=w.COST_BPS[k], slippage_bps=0)["equity_curve"] for k in w.TICKERS}, axis=1, sort=True).ffill().loc["2015-06-01":]
    eq = eq[eq.index.day_of_week < 5]
    day = eq.pct_change().dropna().sum(axis=1) / .01
    week = day.resample("W-FRI").sum()
    return dict(zip(HISTORY, (len(day), int((day <= -1).sum()), int((day <= -2).sum()), int((week <= -2).sum()), int((week <= -5).sum()),
                              round(float(day.min()), 2), round(float(week.min()), 2)), strict=True))


def main() -> None:
    print("### ① 三笔全部止损，账户亏几个 R（1R = 净值的 1%，示例）\n\n| 档位 | 相关性 | 三笔风险 | 按笔数数 | 按账户 R：不跳空 | 跳空 1.5 倍 | 跳空 2 倍 |\n|---:|---:|---|---:|---:|---:|---:|")
    for m, c in ((1.0, .1), (.7, .5), (.7, .85), (.4, .5)):
        g = three_trades(m, c)
        rs = [account_r(g, [-t] * 3) for t in (1, 1.5, 2)]
        cells = " | ".join(f"{r:.1f}{'（停）' if check_circuit_breaker(r, 0)['halted'] else ''}" for r in rs)
        print(f"| {m:.0%} | {c} | {' / '.join(f'{x:.2%}' for x in g)} | −3R | {cells} |")
    print("\n### ② 历史上会响几次\n\n| 项目 | 数字 |\n|---|---:|")
    for k, v in HISTORY.items():
        print(f"| {k} | {v:,} |")
    print("\n### ③ 一天最多 5 笔，胜率 45%、赢 1.3R（每笔平均略赚，模拟一年）\n\n| 亏了第一笔之后 | 停手规则 | 年末净值中位 | 最大回撤中位 |\n|---|---|---:|---:|")
    calm, hurry = {}, {"after_loss": .03, "tilt": .38}
    for name, kw in (("照常", calm), ("急着回本：加到 3%，胜率掉到 38%", hurry)):
        for rule, stop in (("没有", None), ("当天亏 2 笔就停", 2), ("当天亏 1 笔就停", 1)):
            a, b = chase(**kw, stop_after=stop)
            print(f"| {name} | {rule} | {a:.2f} | {b:.0%} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
