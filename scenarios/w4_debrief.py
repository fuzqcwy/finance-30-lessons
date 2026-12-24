"""D23–D26 复盘用的数字。⚠️ 学习者：走完对应那一场盲测之前，不要运行，也不要往下看。

对应讲义：lessons/week4-live-practice/day23-extras/01-debrief.md（D24、D25、D26 同）；D29、D30 也用四场合计
运行：uv run python -m scenarios.w4_debrief D23           # 离线可复现
      uv run python -m scenarios.w4_debrief D23 --live    # 从 yfinance、FRED 重跑，和写死的数字对账
口径：tools.replay 按《交易计划》执行，全部止损直接相加上限 3%，成本单边 3/5/15bp；yfinance 复权价，2026-12-24 计算。
"""

import argparse
from dataclasses import replace

# 改法 → 四场的账户 R（1R = 净值 1%）
ACCOUNT_R = {
    "照计划": {"D23": -2.73, "D24": .09, "D25": .40, "D26": 4.91},
    "止损 1.5 倍 ATR": {"D23": -2.13, "D24": .39, "D25": .81, "D26": 5.21},
    "止损 3 倍 ATR": {"D23": -2.43, "D24": -.78, "D25": -.12, "D26": 7.00},
    "止损 4 倍 ATR": {"D23": -2.31, "D24": -1.30, "D25": -.34, "D26": 8.67},
    "不管 48 小时大事": {"D23": -3.12, "D24": .09, "D25": -.11, "D26": 5.32},
    "宏观系数固定 100%": {"D23": -3.47, "D24": .77, "D25": .52, "D26": 5.55},
    "违规：20 天跌 5% 就抄底": {"D23": -3.23, "D24": 1.17, "D25": 1.12, "D26": 5.29},
    "违规：赚到 1R 就卖": {"D23": -2.73, "D24": -.62, "D25": .13, "D26": 5.13},
}
# 场次 → 收益：照计划、同样少的仓位、三样各三分之一；照计划的最大回撤、笔数、平均仓位
RESULT = {"D23": (-.0273, .0030, -.0475, -.0285, 6, .12), "D24": (.0009, -.0042, -.2855, -.0159, 5, .04),
          "D25": (.0040, .0083, .0217, -.0129, 4, .15), "D26": (.0491, .1244, .4481, -.0439, 15, .43)}
# 场次 → 标的 → 最低（第一天 = 100）、日期，最高、日期，结束
PATH = {
    "D23": {"SPY": (66.6, "2020-03-23", 100.5, "2020-02-19", 86.8), "GLD": (91.5, "2020-03-19", 108.2, "2020-04-23", 105.2), "BTC": (49.0, "2020-03-12", 100.0, "2020-02-18", 85.4)},
    "D24": {"SPY": (75.5, "2022-10-12", 100.0, "2022-01-03", 81.8), "GLD": (89.8, "2022-09-26", 113.8, "2022-03-08", 90.2), "BTC": (39.9, "2022-09-21", 102.2, "2022-03-29", 44.1)},
    "D25": {"SPY": (94.9, "2024-08-05", 103.6, "2024-07-16", 103.4), "GLD": (100.0, "2024-07-02", 108.3, "2024-08-27", 107.3), "BTC": (85.9, "2024-08-05", 108.6, "2024-07-28", 94.1)},
    "D26": {"SPY": (98.4, "2023-10-27", 126.2, "2024-03-27", 126.2), "GLD": (97.7, "2023-11-10", 112.0, "2024-03-28", 112.0), "BTC": (98.3, "2023-10-27", 211.8, "2024-03-13", 205.0)},
}
TIER_DAYS = {"D23": {100: 11, 70: 33, 40: 8}, "D24": {100: 51, 70: 83, 40: 75}, "D25": {100: 5, 70: 25, 40: 14}, "D26": {100: 86, 70: 21}}  # 每档的交易日数

# D25：USDJPY 两周跌 5% 以上（相隔 30 天内算同一次），1993-02 以来；之后 20 个交易日的 SPY。FRED DEXJPUS、yfinance，到 2026-12-18
YEN = {"次数": 21, "20 天后更低": 6, "期间跌过 5%": 5}
ANY_DAY_DROP = .166  # 随便一天，之后 20 个交易日里收盘跌过 5% 的比例


def total(rule: str, skip: str | None = None) -> float:
    return sum(r for case, r in ACCOUNT_R[rule].items() if case != skip)


def live(case: str) -> dict[str, float]:
    from tools import replay as rp

    m, cfg = rp.load_market(case), rp.Config(cap=.03)
    half = {k: .5 for k in rp.TICKERS}

    def run(policy=rp.follow_plan, market=m, mult: float = 2.0) -> float:
        rp.ATR_MULT = mult
        try:
            return round(float(rp.summarize(rp.play(market, policy, cfg))["account_r"]), 2)
        finally:
            rp.ATR_MULT = 2.0

    def dip(v):
        return rp.Decision({k: "buy" for k, a in v.assets.items() if k not in v.positions and (a.can_buy or a.chg20 < -.05)}, half, 5, True)

    def early(v):
        now = {k: rp._last(m.bars[k]["Close"], v.today) for k in v.positions}
        win = {k: "close" for k, p in v.positions.items() if now[k] - p.entry >= p.entry - p.first_stop}
        return rp.Decision({k: "buy" for k, a in v.assets.items() if a.can_buy} | win, half, 5, True)

    return dict(zip(ACCOUNT_R, (run(), run(mult=1.5), run(mult=3.0), run(mult=4.0), run(market=replace(m, events=[])),
                                run(market=replace(m, macro=m.macro * 0 + 1)), run(dip), run(early)), strict=True))


def live_yen() -> tuple[dict[str, int], float]:
    import pandas as pd

    from scenarios import _w3 as w
    from tools import data

    spy, jpy = w.bars("SPY")["Close"], data.fred("DEXJPUS").dropna()
    hit, starts, last = (jpy / jpy.shift(10) - 1).loc["1993-02-01":w.CUTOFF], [], None
    for d in hit.index[hit <= -.05]:
        if last is None or (d - last).days > 30:
            starts.append(d)
        last = d
    path = pd.concat([spy.shift(-k) / spy - 1 for k in range(21)], axis=1).iloc[:-20]
    got = path.iloc[[i for d in starts if (i := spy.index.searchsorted(d)) < len(path)]]
    return dict(zip(YEN, (len(got), int((got.iloc[:, -1] < 0).sum()), int((got.min(axis=1) <= -.05).sum())), strict=True)), round(float((path.min(axis=1) <= -.05).mean()), 3)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="第 4 周复盘数字（剧透）")
    p.add_argument("case", type=str.upper, choices=list(RESULT))
    p.add_argument("--live", action="store_true")
    a = p.parse_args(argv)
    if a.live:
        got = live(a.case)
        print("| 改法 | 写死的 | 重跑 |\n|---|---:|---:|")
        for k, v in got.items():
            print(f"| {k} | {ACCOUNT_R[k][a.case]:+.2f} | {v:+.2f} |")
        if a.case == "D25":
            print(f"\n日元急升：写死的 {YEN}、{ANY_DAY_DROP}；重跑 {live_yen()}")
        return
    plan, same, thirds, mdd, n, w = RESULT[a.case]
    print(f"### ① {a.case}：照计划执行\n\n{n} 笔，收益 {plan:+.2%}，最大回撤 {mdd:.2%}，平均仓位 {w:.0%}。同样少的仓位一直拿着 {same:+.2%}；三样各三分之一 {thirds:+.2%}。")
    print("\n### ② 走势（第一天 = 100，收盘价）\n\n| 标的 | 最低 | 日期 | 最高 | 日期 | 结束 |\n|---|---:|---|---:|---|---:|")
    for k, (lo, d1, hi, d2, end) in PATH[a.case].items():
        print(f"| {k} | {lo} | {d1} | {hi} | {d2} | {end} |")
    print("\n评分表各档的天数：" + "，".join(f"{k}% 有 {v} 天" for k, v in TIER_DAYS[a.case].items()) + "。")
    print("\n### ③ 只改一条，账户 R 变成多少\n\n| 改法 | 账户 R |\n|---|---:|")
    for k, v in ACCOUNT_R.items():
        print(f"| {k} | {v[a.case]:+.2f} |")
    if a.case == "D25":
        n, down, drop = YEN.values()
        print(f"\n### ④ 1993 年以来，日元两周急升 5% 以上共 {n} 次\n\n之后 20 个交易日 SPY 更低 {down} 次；期间跌过 5% 的 {drop} 次（{drop / n:.0%}），随便一天是 {ANY_DAY_DROP:.0%}。")


if __name__ == "__main__":
    main()
