"""D28：照计划做，多少时候本来就该什么都不买。

对应讲义：lessons/week4-live-practice/day28.md M1、M2；day28-extras/01
运行：uv run python -m scenarios.d28_waiting           # 离线可复现
      uv run python -m scenarios.d28_waiting --live    # 从 yfinance 重算
口径：D20 的三套单独回测（不算宏观系数、大事和上限），2015-06-01 → 2026-12-18 的 2,907 个美股交易日；2026-12-24 计算。
"""

import sys

# 标的 → 持有、均线条件不成立、条件成立但空着（多半在等止损后的新高），各占多少天；信号次数
DAYS = {"SPY": (.399, .297, .304, 88), "GLD": (.213, .514, .273, 55), "BTC": (.227, .518, .255, 68)}
HELD = {0: .384, 1: .413, 2: .184, 3: .019}  # 同时持有几样 → 占多少天
WEEKS, QUIET, LONGEST = 603, .687, 18  # 周数，没有任何新买入信号的周占比，最长连续几周没有


def live() -> dict[str, object]:
    import pandas as pd

    from scenarios import _w3 as w
    from tools.backtest import plan_indicators, run_trend_backtest

    state, signal = {}, {}
    days = w.bars("SPY").loc["2015-06-01":].index
    for k in w.TICKERS:
        b = w.bars(k)
        ind, log = plan_indicators(b), run_trend_backtest(b, fee_bps=w.COST_BPS[k], slippage_bps=0)["trade_log"]
        s = pd.Series("no", index=b.index).mask(ind["up"] & ind["above"], "wait")
        sig = pd.Series(False, index=b.index)
        for a, z in zip(pd.to_datetime(log["entry_date"]), pd.to_datetime(log["exit_date"]), strict=True):
            s.loc[a:z] = "in"
            sig.iloc[b.index.get_loc(a) - 1] = True
        state[k] = s.reindex(days)
        signal[k] = sig.groupby(days.searchsorted(sig.index)).any()  # 周末的 BTC 信号算到下一个美股交易日
    st, sg = pd.DataFrame(state), pd.DataFrame(signal).reindex(range(len(days))).fillna(False).astype(bool).set_axis(days)
    week = sg.any(axis=1).resample("W-FRI").max().astype(bool)
    quiet = (~week).astype(int)
    held = (st == "in").sum(axis=1).value_counts(normalize=True)
    first = {k: 1 if signal[k].get(0, False) else 0 for k in signal}
    return {"days": len(days), "DAYS": {k: tuple(round(float((st[k] == x).mean()), 3) for x in ("in", "no", "wait")) + (int(sg[k].sum()) - first[k],) for k in st},
            "HELD": {int(k): round(float(v), 3) for k, v in held.sort_index().items()}, "WEEKS": len(week), "QUIET": round(float(quiet.mean()), 3),
            "LONGEST": int(quiet.groupby((quiet == 0).cumsum()).sum().max())}


def main() -> None:
    print("### ① 照计划做，每个标的的日子怎么分\n\n| 标的 | 持有 | 均线条件不成立 | 条件成立，但在等新高 | 11 年半的买入信号 |\n|---|---:|---:|---:|---:|")
    for k, (a, b, c, n) in DAYS.items():
        print(f"| {k} | {a:.0%} | {b:.0%} | {c:.0%} | {n} 次 |")
    print("\n### ② 三个标的合起来\n\n| 同时持有 | 占多少天 |\n|---:|---:|")
    for k, v in HELD.items():
        print(f"| {k} 样 | {v:.0%} |")
    print(f"\n{WEEKS} 周里，{QUIET:.0%} 的周没有任何新的买入信号；最长连续 {LONGEST} 周没有。")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
