"""D17：「跌破 200 日均线就危险」逐项检验：收益、波动、换时间段、换资产、只做过滤。

对应讲义：lessons/week3-trading-toolkit/day17.md M2、M3、M5；day17-extras/01、02
运行：uv run python -m scenarios.d17_ma_filter           # 写死的数字，离线可复现
      uv run python -m scenarios.d17_ma_filter --live    # 从 yfinance、FRED 重算（约 20 秒）
来源：yfinance 复权收盘价，FRED DTB3，到 2026-12-18，2026-12-24 拉取。子时段见 scenarios/_w3.py。
"""

import sys

# 之后 20 个交易日：（之上平均, 之下平均, 之上胜率, 之下胜率, 之上年化波动, 之下年化波动, 之下的段数）
ALL = {"SPY": (.0097, .0068, .672, .580, .138, .299, 108), "GLD": (.0103, .0054, .556, .545, .184, .189, 81),
       "BTC": (.0543, .0159, .570, .540, .664, .628, 39)}
# 子时段：（之上平均, 之下平均, 之上波动, 之下波动, 之下的段数）
SUB = {
    "SPY": {"1993–2002": (.0119, -.0003, .162, .246, 30), "2003–2012": (.0084, .0019, .133, .336, 46),
            "2013–2019": (.0098, .0230, .113, .220, 14), "2020–2026": (.0088, .0231, .141, .355, 19)},
    "GLD": {"2004–2011": (.0157, .0366, .205, .354, 13), "2012–2018": (-.0079, .0011, .139, .156, 37), "2019–2026": (.0133, .0051, .180, .180, 32)},
    "BTC": {"2014–2017": (.1098, .0531, .749, .378, 4), "2018–2020": (.0505, .0212, .739, .743, 8),
            "2021–2023": (.0192, .0111, .640, .650, 12), "2024–2026": (.0134, .0027, .463, .485, 15)},
}
# 只做过滤：站上才持有，次日执行，计成本，空仓拿国库券。（年化, 最大回撤, 超额夏普），平均仓位
FILTER = {"SPY": ((.087, -.24, .54), (.106, -.55, .50), (.091, -.45, .50), .77),
          "GLD": ((.081, -.35, .48), (.100, -.46, .51), (.077, -.33, .51), .68),
          "BTC": ((.577, -.70, 1.10), (.558, -.83, .98), (.390, -.63, .98), .61)}
EXTREME = {"SPY": (.85, .90, .23), "GLD": (.30, .60, .32), "BTC": (.30, .40, .39)}  # 最差 20 天、最好 20 天、全部日子，在均线之下的占比
# 换均线长度：（之上平均, 之下平均, 波动比 = 之下 ÷ 之上）
LENGTHS = {"SPY": {50: (.0074, .0126, 2.03), 100: (.0083, .0112, 2.13), 150: (.0091, .0088, 2.16), 200: (.0097, .0068, 2.17), 250: (.0098, .0063, 2.14)},
           "GLD": {50: (.0095, .0079, .98), 100: (.0098, .0072, 1.02), 150: (.0110, .0049, 1.03), 200: (.0103, .0054, 1.03), 250: (.0098, .0057, 1.00)},
           "BTC": {50: (.0584, .0080, 1.10), 100: (.0589, .0095, 1.02), 150: (.0575, .0108, .98), 200: (.0543, .0159, .95), 250: (.0514, .0177, .96)}}
# 之上 − 之下的 20 日平均收益：（差, 当成互不重叠算的 ±, 按半年一块重抽的 95% 区间）；波动比的 95% 区间
BOOT = {"SPY": (.0029, .0031, (-.0105, .0156), (1.75, 2.65)), "GLD": (.0050, .0029, (-.0071, .0133), (.78, 1.24)),
        "BTC": (.0384, .0102, (-.0122, .0880), (.79, 1.18))}


def live() -> dict[str, object]:
    import numpy as np

    from scenarios import _w3 as w
    from tools import backtest as b

    out: dict[str, object] = {}

    def stat(r, cash, ppy):
        eq, ex = (1 + r).cumprod(), r - cash
        return (round(float(eq.iloc[-1] ** (ppy / len(r)) - 1), 3), round(float((eq / eq.cummax() - 1).min()), 2), round(float(ex.mean() / ex.std() * ppy**.5), 2))

    for n in w.TICKERS:
        c = w.bars(n)["Close"]
        ppy, ma = b.periods_per_year(c.index), c.rolling(200).mean()
        h = b.test_ma_filter_hypothesis(c)
        out[f"all {n}"] = tuple(round(float(h[k]), 4) for k in ("above_mean_fwd", "below_mean_fwd", "above_win_rate", "below_win_rate", "above_vol_ann", "below_vol_ann", "below_episodes"))
        for lab, s, e in w.PERIODS[n]:
            h = b.test_ma_filter_hypothesis(c, start=s, end=e)
            out[f"sub {n} {lab}"] = tuple(round(float(h[k]), 4) for k in ("above_mean_fwd", "below_mean_fwd", "above_vol_ann", "below_vol_ann", "below_episodes"))
        for k in LENGTHS[n]:
            h = b.test_ma_filter_hypothesis(c, ma_window=k)
            out[f"len {n} {k}"] = (round(h["above_mean_fwd"], 4), round(h["below_mean_fwd"], 4), round(h["below_vol_ann"] / h["above_vol_ann"], 2))
        on = (c > ma).shift(1)[ma.shift(1).notna()].astype(float)
        r = c.pct_change().reindex(on.index)
        cash = w.tbill().reindex(c.index).ffill().reindex(on.index) / ppy
        avg = float(on.mean())
        filt = on * r + (1 - on) * cash - on.diff().abs().fillna(0) * w.COST_BPS[n] / 1e4
        out[f"filter {n}"] = (stat(filt, cash, ppy), stat(r, cash, ppy), stat(avg * r + (1 - avg) * cash, cash, ppy), round(avg, 2))
        out[f"extreme {n}"] = tuple(round(float(1 - on.loc[i].mean()), 2) for i in (r.nsmallest(20).index, r.nlargest(20).index, on.index))
        fwd = c.shift(-20) / c - 1
        ok = ma.notna() & fwd.notna()
        f, a, d = fwd[ok].to_numpy(), (c > ma)[ok].to_numpy(), c.pct_change().shift(-1)[ok].to_numpy()
        rng, size, diffs, ratios = np.random.default_rng(0), ppy // 2, [], []
        for _ in range(2000):  # 整块重抽，保留块内的重叠和聚集
            i = (rng.integers(0, len(f) - size, len(f) // size + 1)[:, None] + np.arange(size)).ravel()[: len(f)]
            if 0 < a[i].sum() < len(i):
                diffs.append(f[i][a[i]].mean() - f[i][~a[i]].mean())
                ratios.append(np.nanstd(d[i][~a[i]]) / np.nanstd(d[i][a[i]]))
        naive = 1.96 * (f[a].var() / a.sum() + f[~a].var() / (~a).sum()) ** .5
        out[f"boot {n}"] = (round(float(f[a].mean() - f[~a].mean()), 4), round(float(naive), 4),
                            tuple(np.percentile(diffs, [2.5, 97.5]).round(4).tolist()), tuple(np.percentile(ratios, [2.5, 97.5]).round(2).tolist()))
    return out


def main() -> None:
    print("### ① 200 日均线之上 / 之下，之后 20 个交易日\n\n| 标的 | 平均收益：上 / 下 | 上涨比例：上 / 下 | 年化波动：上 / 下 | 之下共几段 |\n|---|---:|---:|---:|---:|")
    for k, (a, b, wa, wb, va, vb, n) in ALL.items():
        print(f"| {k} | {a:+.2%} / {b:+.2%} | {wa:.0%} / {wb:.0%} | {va:.0%} / {vb:.0%} | {n} |")
    print("\n### ② 换时间段\n\n| 标的 | 时段 | 平均收益：上 / 下 | 年化波动：上 / 下 | 之下共几段 |\n|---|---|---:|---:|---:|")
    for k, rows in SUB.items():
        for p, (a, b, va, vb, n) in rows.items():
            print(f"| {k} | {p} | {a:+.2%} / {b:+.2%} | {va:.0%} / {vb:.0%} | {n} |")
    print("\n### ③ 只用均线过滤（站上才持有）\n\n| 标的 | 做法 | 年化 | 最大回撤 | 超额夏普 |\n|---|---|---:|---:|---:|")
    for k, (f, h, s, w) in FILTER.items():
        for name, (r, d, sh) in ((f"过滤（平均仓位 {w:.0%}）", f), ("一直拿着", h), (f"一直拿 {w:.0%}", s)):
            print(f"| {k} | {name} | {r:.1%} | {d:.0%} | {sh:.2f} |")
    print("\n### ④ 最极端的 20 天，有多少在均线之下\n\n| 标的 | 最差 20 天 | 最好 20 天 | 平时 |\n|---|---:|---:|---:|")
    for k, (a, b, c) in EXTREME.items():
        print(f"| {k} | {a:.0%} | {b:.0%} | {c:.0%} |")
    print("\n### ⑤ 换均线长度\n\n| 标的 | 长度 | 平均收益：上 / 下 | 波动比（下 ÷ 上） |\n|---|---:|---:|---:|")
    for k, rows in LENGTHS.items():
        for n, (a, b, v) in rows.items():
            print(f"| {k} | {n} | {a:+.2%} / {b:+.2%} | {v:.2f} |")
    print("\n### ⑥ 差别可靠吗\n\n| 标的 | 平均收益差（上 − 下） | 误当成互不重叠 | 按半年一块重抽，95% 区间 | 波动比 95% 区间 |\n|---|---:|---:|---:|---:|")
    for k, (d, nv, ci, vr) in BOOT.items():
        print(f"| {k} | {d:+.2%} | ±{nv:.2%} | {ci[0]:+.2%} 到 {ci[1]:+.2%} | {vr[0]:.2f} 到 {vr[1]:.2f} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
