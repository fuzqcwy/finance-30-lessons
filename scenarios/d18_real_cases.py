"""D18 真实案例：三个标的的止损距离、固定 5% 止损为什么不行、相关性会不会提前报警。

对应讲义：lessons/week3-trading-toolkit/day18.md M2、M4、M5
运行：uv run python -m scenarios.d18_real_cases           # 写死的数字，离线可复现
      uv run python -m scenarios.d18_real_cases --live    # 从 yfinance 重算
来源：yfinance 复权 OHLC，到 2026-12-18，2026-12-24 拉取。
"""

import sys

# （2026-12-18 收盘, 2×ATR(14)）；近 5 年（IBIT 上市以来）2×ATR ÷ 价格：（最低, 中位, 最高）
NOW = {"SPY": (727.39, 24.18), "GLD": (333.99, 14.29), "IBIT": (25.82, 3.31)}
RANGE = {"SPY": (.011, .024, .092), "GLD": (.012, .024, .096), "IBIT": (.039, .073, .149)}
# 近 5 年随便哪天收盘买，之后 5 天里碰到止损的比例：（固定 5%, 2×ATR）
TOUCH = {"SPY": (.048, .224), "GLD": (.049, .192), "BTC": (.304, .181)}
# 2017 年以来 520 周：SPY 跌 5% 以上的 12 周，前一周五的 60 日相关平均；全部日子的平均
CORR = {"SPY–GLD": (.01, .07), "SPY–BTC": (.35, .25), "GLD–BTC": (.11, .12)}
SCALE = (.74, .75)  # 已有两笔时的折算系数：大跌周之前，平时平均
# 2026-11-20 那一周：（周涨跌, 是前一周五 2×ATR 的几倍）；之前的 60 日相关
WEEK = {"SPY": (-.086, 2.53), "GLD": (-.092, 2.14), "BTC": (-.138, 1.95)}
WEEK_CORR = {"SPY–GLD": .41, "SPY–BTC": .57, "GLD–BTC": .43}
SAME_WEEK = (520, 27, 7)  # 总周数，至少两样跌过整个止损距离，三样都跌过


def live() -> dict[str, object]:
    import pandas as pd

    from scenarios import _w3 as w
    from tools import data, risk

    out: dict[str, object] = {}
    for t in NOW:
        x = data.yf_ohlc(t).loc[:w.CUTOFF]
        d = 2 * risk.atr(x["High"], x["Low"], x["Close"])
        pct = (d / x["Close"]).iloc[-1260:]
        out[t] = (round(float(x["Close"].iloc[-1]), 2), round(float(d.iloc[-1]), 2), *(round(float(v), 3) for v in (pct.min(), pct.median(), pct.max())))
    for t, n in (("SPY", 1260), ("GLD", 1260), ("BTC", 1826)):
        x = w.bars(t)
        low = (x["Low"].rolling(5).min().shift(-5) / x["Close"] - 1).iloc[-n:].dropna()
        d = (2 * risk.atr(x["High"], x["Low"], x["Close"]) / x["Close"]).reindex(low.index)
        out[f"touch {t}"] = (round(float((low <= -.05).mean()), 3), round(float((low <= -d).mean()), 3))
    c = pd.concat({k: w.bars(k)["Close"] for k in w.TICKERS}, axis=1, sort=True).dropna()
    r, wk = c.pct_change(), c.resample("W-FRI").last().pct_change()["2017":]
    cor = pd.DataFrame({f"{a}–{b}": r[a].rolling(60).corr(r[b]) for a, b in (("SPY", "GLD"), ("SPY", "BTC"), ("GLD", "BTC"))})
    prev, bad = cor.resample("W-FRI").last().shift(1).reindex(wk.index), wk.index[wk["SPY"] <= -.05]
    out["corr"] = {k: (round(float(prev.loc[bad, k].mean()), 2), round(float(cor["2017":][k].mean()), 2)) for k in cor}
    scale = 1 / (1 + 2 * prev.clip(lower=0).mean(axis=1))
    out["scale"] = (round(float(scale[bad].mean()), 2), round(float(scale.mean()), 2))
    times = pd.DataFrame({k: -wk[k] / (2 * risk.atr(*(w.bars(k)[f] for f in ("High", "Low", "Close"))) / w.bars(k)["Close"]).reindex(c.index).resample("W-FRI").last().shift(1).reindex(wk.index) for k in c})
    out["week"] = {k: (round(float(wk.loc["2026-11-20", k]), 3), round(float(times.loc["2026-11-20", k]), 2)) for k in c} | prev.loc["2026-11-20"].round(2).to_dict()
    hit = (times >= 1).sum(axis=1)
    out["same"] = (len(wk), int((hit >= 2).sum()), int((hit == 3).sum()))
    return out


def main() -> None:
    print("### ① 各买 30,000，止损放在 2×ATR，会亏多少（2026-12-18）\n\n| 标的 | 收盘 | 2×ATR | 止损距离 | 30,000 的风险 | 想亏 1,000，买多少钱 |\n|---|---:|---:|---:|---:|---:|")
    for k, (p, d) in NOW.items():
        print(f"| {k} | {p:.2f} | {d:.2f} | {d / p:.1%} | {30_000 * d / p:,.0f} | {1_000 * p / d:,.0f} |")
    print("\n### ② 同一个标的，止损距离也在变\n\n| 标的 | 最低 | 中位 | 最高 |\n|---|---:|---:|---:|")
    for k, (a, b, c) in RANGE.items():
        print(f"| {k} | {a:.1%} | {b:.1%} | {c:.1%} |")
    print("\n### ③ 随便哪天买，5 天内碰到止损\n\n| 标的 | 固定 5% | 2×ATR |\n|---|---:|---:|")
    for k, (a, b) in TOUCH.items():
        print(f"| {k} | {a:.0%} | {b:.0%} |")
    print("\n### ④ 大跌周之前，相关性报警了吗\n\n| 配对 | 大跌前一周 | 平时平均 |\n|---|---:|---:|")
    for k, (a, b) in CORR.items():
        print(f"| {k} | {a:.2f} | {b:.2f} |")
    print(f"| 折算系数 | {SCALE[0]:.2f} | {SCALE[1]:.2f} |")
    print("\n### ⑤ 2026-11-20 那一周\n\n| 标的 | 一周涨跌 | 是止损距离的几倍 |\n|---|---:|---:|")
    for k, (a, b) in WEEK.items():
        print(f"| {k} | {a:+.1%} | {b:.2f} |")
    n, two, three = SAME_WEEK
    print(f"\n{n} 周里，至少两样跌过整个止损距离 {two} 周，三样都跌过 {three} 周")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
