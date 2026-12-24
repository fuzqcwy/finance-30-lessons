"""D20：把交易计划原文拿去体检。三把尺子：一直拿着、拿同样少的仓位、换时间段；再检验宏观档位有没有用。

对应讲义：lessons/week3-trading-toolkit/day20.md M1–M4；day20-extras/01、02；D17 M4 的逐笔统计
运行：uv run python -m scenarios.d20_checkup           # 写死的数字，离线可复现
      uv run python -m scenarios.d20_checkup --live    # 从 yfinance、FRED 重算（约 30 秒）
规则（journal/trading-plan.md 第 3 节）：收盘 > 200 日线且 20 日 > 60 日，次日开盘进场；止损 = 最高收盘 − 2×ATR(14)，只上移；
      止损后等收盘创出那笔持仓期间的新高才再进；单笔风险 1%；成本单边 3/5/15bp；现金按 3 个月国库券计息；未计税。
来源：yfinance 复权 OHLC、FRED DTB3，到 2026-12-18，2026-12-24 拉取。
"""

import sys

# （年化, 最大回撤, 超额夏普）：计划、一直拿着、一直拿同样多的仓位；平均仓位；笔数
MAIN = {"SPY": ((.025, -.10, -.01), (.106, -.55, .50), (.041, -.10, .50), .17, 217),
        "GLD": ((.035, -.05, .48), (.100, -.46, .51), (.027, -.05, .51), .09, 103),
        "BTC": ((.111, -.06, 1.43), (.558, -.83, .98), (.049, -.04, .98), .04, 68)}
CASH = {"SPY": .025, "GLD": .018, "BTC": .022}  # 同一时期只拿 3 个月国库券的年化
START = {"SPY": "1993-11", "GLD": "2005-09", "BTC": "2015-04"}
# 子时段：（计划超额夏普, 一直拿着的超额夏普, 笔数）
SUB = {"SPY": {"1993–2002": (.01, .32, 52), "2003–2012": (.12, .35, 54), "2013–2019": (.18, 1.07, 56), "2020–2026": (-.37, .61, 55)},
       "GLD": {"2004–2011": (.53, .90, 42), "2012–2018": (.14, -.17, 18), "2019–2026": (.66, .64, 43)},
       "BTC": {"2014–2017": (2.32, 2.42, 26), "2018–2020": (1.66, .68, 12), "2021–2023": (.64, .48, 14), "2024–2026": (.64, .21, 16)}}
# 单笔亏损：（最差一笔 R, 亏得比 −1.2R 多的比例, 最好 5 笔占全部 R）
LOSS = {"SPY": (-1.44, .009, 1.25), "GLD": (-1.56, .039, .51), "BTC": (-1.07, 0.0, .52)}
# 宏观档位，2015 起：（用真实档位, 固定用平均系数 0.77, 一直 100%）的超额夏普；真实档位在 100 次随机平移里胜过的比例
LAYER1 = {"SPY": (-.03, -.05, -.05, .65), "GLD": (.40, .44, .44, .31), "BTC": (1.40, 1.42, 1.43, .67)}
LAYER1_DD = {"SPY": (-.050, -.067), "GLD": (-.038, -.039), "BTC": (-.045, -.056)}  # 最大回撤：真实档位、一直 100%
# 拆零件、换参数：超额夏普
PARTS = {"计划原文": (-.01, .48, 1.43), "去掉 200 日过滤": (-.01, .54, 1.48), "均线 15/55": (-.03, .58, 1.41), "均线 25/65": (.02, .53, 1.45),
         "止损 1.5 倍 ATR": (-.02, .37, 1.38), "止损 3 倍 ATR": (.34, .51, 1.18), "止损 4 倍 ATR": (.25, .46, 1.05), "成本翻倍": (-.07, .42, 1.38)}
VARIANTS = {"计划原文": {}, "去掉 200 日过滤": {"trend_ma": None}, "均线 15/55": {"fast_ma": 15, "slow_ma": 55}, "均线 25/65": {"fast_ma": 25, "slow_ma": 65},
            "止损 1.5 倍 ATR": {"atr_mult": 1.5}, "止损 3 倍 ATR": {"atr_mult": 3.0}, "止损 4 倍 ATR": {"atr_mult": 4.0}, "成本翻倍": {"double": True}}


def after_tax(cagr: float, years: int, rate: float, every_year: bool) -> float:
    """税后年化。every_year：每年都实现收益、当年交税；否则最后一次卖出时交。"""
    if every_year:
        return cagr * (1 - rate)
    end = (1 + cagr) ** years
    return (end - (end - 1) * rate) ** (1 / years) - 1


def run(name: str, double: bool = False, **kw):
    from scenarios import _w3 as w
    from tools.backtest import run_trend_backtest

    return run_trend_backtest(w.bars(name), fee_bps=w.COST_BPS[name] * (2 if double else 1), slippage_bps=0, cash_yield=w.tbill(), **kw)


def _live_one(name: str) -> dict[str, object]:
    import numpy as np
    import pandas as pd

    from scenarios import _w3 as w, d14_scorecard as d14

    def trio(x):
        return round(x["cagr"], 3), round(x["max_drawdown"], 3), round(x["sharpe"], 2)

    r = run(name)
    x = r["trade_log"]["r_multiple"]
    a, b = r["period"]
    cash = w.tbill().reindex(w.bars(name).index).ffill().loc[a:b]
    streak = max((x > 0).astype(int).groupby((x > 0).cumsum()).size()) - 1
    out: dict[str, object] = {
        "main": (trio(r), trio(r["hold"]), trio(r["same_exposure"]), round(r["avg_exposure"], 3), r["trades"]), "cash": round(float(cash.mean()), 3),
        "trades": (len(x), round(r["win_rate"], 3), round(r["avg_r"], 2), round(float(x[x > 0].mean()), 2), round(float(x[x <= 0].mean()), 2),
                   round(float((x >= 3).mean()), 3), round(float(x.max()), 1), round(r["top5_r_share"], 2), int(streak)),
        "loss": (round(float(x.min()), 2), round(float((x <= -1.2).mean()), 3))}
    for lab, s, e in w.PERIODS[name]:
        p = run(name, start=s, end=e)
        out[lab] = (round(p["sharpe"], 2), round(p["hold"]["sharpe"], 2), p["trades"])
    out["parts"] = {k: round(run(name, **v)["sharpe"], 2) for k, v in VARIANTS.items()}
    at = d14._load()
    weeks = pd.date_range("2015-01-02", w.CUTOFF, freq="W-FRI")
    tier = pd.Series([d14.score(at(t))["risk_budget_mult"] for t in weeks], weeks)
    real, flat, full = (run(name, macro_budget=m, start="2015-01-02") for m in (tier, float(tier.mean()), 1.0))
    shifts = np.random.default_rng(0).integers(26, len(tier) - 26, 100)
    rnd = [run(name, macro_budget=pd.Series(np.roll(tier.to_numpy(), int(k)), weeks), start="2015-01-02")["sharpe"] for k in shifts]
    out["layer1"] = (*(round(v["sharpe"], 2) for v in (real, flat, full)), round(float(np.mean(np.array(rnd) < real["sharpe"])), 2),
                     round(real["max_drawdown"], 3), round(full["max_drawdown"], 3))
    return out


def live() -> dict[str, object]:
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as ex:
        return dict(zip(MAIN, ex.map(_live_one, MAIN), strict=True))


def main() -> None:
    print("### ① 三把尺子（全部历史，到 2026-12-18，未计税）\n\n| 标的 | 做法 | 年化 | 最大回撤 | 超额夏普 |\n|---|---|---:|---:|---:|")
    for k, (p, h, s, w, n) in MAIN.items():
        for name, (r, d, sh) in ((f"计划（{START[k]} 起，{n} 笔）", p), ("一直满仓拿着", h), (f"一直拿 {w:.0%} 的仓位", s)):
            print(f"| {k} | {name} | {r:.1%} | {d:.0%} | {sh:.2f} |")
    print("\n同期只拿 3 个月国库券：" + "，".join(f"{k} {v:.1%}" for k, v in CASH.items()))
    print("\n### ② 换时间段：超额夏普\n\n| 标的 | 时段 | 计划 | 一直拿着 | 笔数 |\n|---|---|---:|---:|---:|")
    for k, rows in SUB.items():
        for p, (a, b, n) in rows.items():
            print(f"| {k} | {p} | {a:.2f} | {b:.2f} | {n} |")
    print("\n### ③ 单笔亏损管住了吗\n\n| 标的 | 最差一笔 | 亏得比 −1.2R 多的比例 | 最好 5 笔占全部利润 |\n|---|---:|---:|---:|")
    for k, (a, b, c) in LOSS.items():
        print(f"| {k} | {a:.2f}R | {b:.1%} | {c:.0%} |")
    print("\n### ④ 宏观档位（2015 起）\n\n| 标的 | 真实档位 | 固定 0.77 | 一直 100% | 胜过几成随机档位 | 最大回撤：真实档位 / 100% |\n|---|---:|---:|---:|---:|---:|")
    for k, (a, b, c, p) in LAYER1.items():
        print(f"| {k} | {a:.2f} | {b:.2f} | {c:.2f} | {p:.0%} | {LAYER1_DD[k][0]:.1%} / {LAYER1_DD[k][1]:.1%} |")
    print("\n### ⑤ 拆零件、换参数：超额夏普\n\n| 改什么 | SPY | GLD | BTC |\n|---|---:|---:|---:|")
    for k, v in PARTS.items():
        print(f"| {k} | " + " | ".join(f"{x:.2f}" for x in v) + " |")
    print("\n### ⑥ 税（示例：20 年，短期 32%，长期 15%）\n\n| 做法 | 税前年化 | 税后年化 |\n|---|---:|---:|")
    for name, c, rate, yearly in (("一直拿着，最后卖", .106, .15, False), ("200 日过滤，每年都实现收益", .087, .32, True)):
        print(f"| {name} | {c:.1%} | {after_tax(c, 20, rate, yearly):.1%} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
