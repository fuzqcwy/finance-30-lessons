"""D16 真实案例：开盘有多抖、跳空有多常见、限价单买不到的都是哪些天。

对应讲义：lessons/week3-trading-toolkit/day16.md M2、M4；day16-extras/01、02
运行：uv run python -m scenarios.d16_real_cases           # 写死的数字，离线可复现
      uv run python -m scenarios.d16_real_cases --live    # 重算（五分钟线只有最近 60 天，会和写死的不同）
来源：yfinance；日线为复权 OHLC，到 2026-12-18，2026-12-24 拉取。
"""

import sys

# 五分钟 K 线高低差的平均（万分之一），2026-09-30 → 2026-12-18，57 个交易日
INTRADAY = {"SPY": (22.8, 16.8, 10.5, 19.0), "GLD": (22.9, 17.8, 10.0, 11.6), "IBIT": (55.5, 41.5, 24.9, 20.8)}
SPREAD = {"SPY": 0.0, "GLD": .0001, "IBIT": .0004}  # 官网 30 天中位价差，2026-12-23
# 跳空低开，占前一天 2×ATR 的几倍：（年数, ≥0.25, ≥0.5, ≥1, ≥1.5 的次数）
GAPS = {"SPY": (33.8, 693, 136, 15, 4), "GLD": (22.0, 833, 259, 27, 5), "IBIT": (2.9, 110, 25, 5, 1)}
# （标的, 日期, 前收, 开盘, 当日收盘, 跳空 ÷ 前一天 2×ATR）
CASES = [("IBIT", "2026-12-03", 33.72, 29.83, 29.67, 1.13), ("GLD", "2026-01-30", 495.90, 466.25, 444.95, 1.25),
         ("GLD", "2013-04-15", 143.95, 136.00, 131.31, 1.96), ("SPY", "2016-06-24", 178.54, 172.46, 172.13, 1.95)]
OVERNIGHT = {"SPY": .37, "GLD": .67, "IBIT": .61}  # 2024-04-01 起，收盘到开盘的波动占全天多少
# 限价单挂在「前收 − 0.2×ATR」：（成交率, 每天开盘直接买的 5 日平均收益, 其中成交日, 其中没成交日, 限价单整体）；2010 年起
LIMIT = {"SPY": (.627, .0030, .0012, .0060, .0020), "GLD": (.576, .0016, -.0002, .0040, .0008), "BTC": (.660, .0101, -.0028, .0351, .0038)}


def live() -> dict[str, object]:
    import numpy as np
    import yfinance as yf

    from scenarios._w3 import CUTOFF, bars
    from tools import data, risk

    out: dict[str, object] = {}
    for t in GAPS:
        x = data.yf_ohlc(t).loc[:CUTOFF]
        m = ((x["Close"].shift(1) - x["Open"]) / (2 * risk.atr(x["High"], x["Low"], x["Close"]).shift(1))).dropna()
        out[f"gaps {t}"] = (round(len(m) / 252, 1), *(int((m >= q).sum()) for q in (.25, .5, 1, 1.5)))
        s = x.loc["2024-04-01":]
        g, i = s["Open"] / s["Close"].shift(1) - 1, s["Close"] / s["Open"] - 1
        out[f"overnight {t}"] = round(float(g.var() / (g.var() + i.var())), 2)
        k = yf.Ticker(t).history(period="60d", interval="5m", auto_adjust=False)
        rng, h = (k["High"] / k["Low"] - 1) * 1e4, k.index.strftime("%H:%M")
        slots = (h < "09:45", (h >= "10:00") & (h < "11:00"), (h >= "12:00") & (h < "14:00"), h >= "15:50")
        out[f"5m {t}"] = tuple(round(float(rng[s].mean()), 1) for s in slots)
    for t in LIMIT:
        x = bars(t).loc["2010-01-01":]
        lim = x["Close"].shift(1) - .2 * risk.atr(x["High"], x["Low"], x["Close"]).shift(1)
        fwd, got = x["Close"].shift(-5), x["Low"] <= lim
        ok = fwd.notna() & lim.notna()
        mkt, paid = fwd / x["Open"] - 1, np.minimum(lim, x["Open"])
        out[f"limit {t}"] = tuple(round(float(v), 4) for v in (got[ok].mean(), mkt[ok].mean(), mkt[ok & got].mean(), mkt[ok & ~got].mean(),
                                                                (fwd / paid - 1).where(got, 0)[ok].mean()))
    return out


def main() -> None:
    print("### ① 一天里哪一段最抖：五分钟高低差平均（万分之一）\n\n| 标的 | 开盘 15 分钟 | 10–11 点 | 12–14 点 | 最后 10 分钟 | 官网价差中位 |\n|---|---:|---:|---:|---:|---:|")
    for k, v in INTRADAY.items():
        print(f"| {k} | " + " | ".join(f"{a:.0f}" for a in v) + f" | {SPREAD[k]:.2%} |")
    print("\n### ② 真实跳空\n\n| 标的 | 日期 | 前收 | 开盘 | 当日收盘 | 跳空 | 是 2×ATR 的几倍 |\n|---|---|---:|---:|---:|---:|---:|")
    for t, d, pc, o, c, m in CASES:
        print(f"| {t} | {d} | {pc:.2f} | {o:.2f} | {c:.2f} | {o / pc - 1:+.1%} | {m:.2f} |")
    print("\n### ③ 跳空低开有多常见（每年几次）\n\n| 标的 | 年数 | ≥ 四分之一止损距离 | ≥ 一半 | ≥ 整个止损距离 |\n|---|---:|---:|---:|---:|")
    for t, (y, a, b, c, _) in GAPS.items():
        print(f"| {t} | {y} | {a / y:.0f} | {b / y:.1f} | {c / y:.1f}（共 {c} 次） |")
    print("\n2024-04 以来，收盘到开盘占全天波动：" + "，".join(f"{k} {v:.0%}" for k, v in OVERNIGHT.items()))
    print("\n### ④ 限价单挂低一点：之后 5 天的平均收益\n\n| 标的 | 成交率 | 每天开盘直接买 | 成交的那些天 | 没成交的那些天 | 限价单整体（没买到算 0） |\n|---|---:|---:|---:|---:|---:|")
    for t, (f, a, b, c, d) in LIMIT.items():
        print(f"| {t} | {f:.0%} | {a:+.2%} | {b:+.2%} | {c:+.2%} | {d:+.2%} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
