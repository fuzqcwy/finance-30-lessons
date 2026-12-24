"""第 3 周复习 · 一笔黄金交易从头走到尾，以及诊断题、总自测、练习册里每个数字的出处。

对应讲义：lessons/week3-trading-toolkit/week3-review.md M1、M2；week3-review-extras/01
运行：uv run python -m scenarios.w3_review_trade             # 综合案例
      uv run python -m scenarios.w3_review_trade --answers   # 练习题答案里的数字
全部为示例数字。复用 D15–D21 的引擎。综合案例的价格是**给定的**，不是预测。
"""

import argparse

from scenarios import d15_vehicles as d15
from scenarios import d16_orders as d16
from scenarios import d17_expectancy as d17
from scenarios import d18_sizing as d18
from scenarios.d20_checkup import MAIN
from tools.risk import account_r, check_circuit_breaker, correlation_adjusted_units, position_size, r_multiple

ACCOUNT, BASE, MACRO, SPY_RISK, CORR = 50_000, .01, .7, .007, .5
ENTRY, TWO_ATR, COST = 330.0, 14.0, .0005  # GLD 单边 5bp
NEXT_OPEN = 302.0  # 第六步：跳空后的开盘价


def sizing(macro: float = MACRO, corr: float = CORR, two_atr: float = TWO_ATR) -> dict[str, float]:
    """按计划第 4 节算这笔 GLD，股数向下取整。"""
    s = correlation_adjusted_units(ACCOUNT, BASE, ENTRY, ENTRY - two_atr, [SPY_RISK], [corr], macro_mult=macro)
    shares = int(s["units"] + 1e-9)
    return {"risk_pct": s["final_risk_pct"], "shares": shares, "stop": ENTRY - two_atr, "notional": shares * ENTRY,
            "real_risk_pct": shares * two_atr / ACCOUNT, "cost_r": 2 * COST * ENTRY / two_atr}


def gap_day(spy_r: float = -1.0) -> dict[str, object]:
    """GLD 跳空到 NEXT_OPEN 成交，SPY 同一天按 spy_r 出场。"""
    s = sizing()
    r = r_multiple(ENTRY, s["stop"], NEXT_OPEN)
    acct = account_r([SPY_RISK, s["real_risk_pct"]], [spy_r, r])
    return {"gld_r": r, "gld_usd": s["shares"] * (NEXT_OPEN - ENTRY), "account_r": acct, "halted": check_circuit_breaker(acct, acct)["halted"]}


def same_exposure(weight: float, index: float, drawdown: float, cash: float) -> tuple[float, float]:
    """粗略估计「一直拿同样少的仓位」：年化、最大回撤。"""
    return weight * index + (1 - weight) * cash, weight * drawdown


def answers() -> list[tuple[str, str]]:
    def shares(acct: float, risk: float, entry: float, stop: float) -> str:
        p = position_size(acct, risk, entry, stop)
        return f"{p['units']:.1f} 份，名义 {p['units'] * entry:,.0f}"

    def order(corr: float, n: int, risk: float) -> str:
        return " / ".join(f"{x:.2%}" for x in d18.in_order(corr, n, risk))

    def same(*a: float) -> str:
        g, dd = same_exposure(*a)
        return f"{g:.1%} / {dd:.0%}"

    return [
        ("诊断 1：指数 +5% 再 −4.76%，3 倍基金", f"{d15.leveraged_etf([.05, 1 / 1.05 - 1], 3):.1%}"),
        ("诊断 3：往返 0.2%，止损 4% / 0.5%", f"{d16.cost_in_r(.002, .04):.2f}R / {d16.cost_in_r(.002, .005):.2f}R"),
        ("诊断 5：胜率 35%，赢 3R，成本 0.05R", f"{d17.expectancy(.35, 3, 1) - .05:+.2f}R"),
        ("诊断 7：5 万，0.7%，120 → 113", shares(50_000, .007, 120, 113)),
        ("诊断 11：30% 仓位，指数 9% / −50%，现金 3%", same(.3, .09, -.5, .03)),
        ("诊断 12：0.7% / 0.47% / 0.35%，全部 1.5 倍", f"{account_r([.007, .0047, .0035], [-1.5] * 3):.2f}R"),
        ("自测 1：指数 −10% 再 +11.1%，2 倍基金", f"{d15.leveraged_etf([-.1, 1 / .9 - 1], 2):.1%}"),
        ("自测 2：2 张 MES，指数 7,000", f"{2 * 5 * 7000:,}"),
        ("自测 4：胜率 45%，赢 1.5R，成本 0.1R", f"{d17.expectancy(.45, 1.5, 1) - .1:+.3f}R"),
        ("自测 5：8 万，40% 档，1%，50 → 46", shares(80_000, .004, 50, 46)),
        ("自测 6：坏一天上限 4%，两笔，2 倍跳空", f"{.04 / (2 * 2):.1%}"),
        ("自测 9：20% 仓位，指数 10% / −50%，现金 3%", same(.2, .10, -.5, .03)),
        ("练习 1：5 倍永续，跌 20%", f"{5 * -.2:.0%}"),
        ("练习 2：往返 0.3%，止损 6%", f"{d16.cost_in_r(.003, .06):.2f}R"),
        ("练习 3：入场 200，止损 190，成交 184", f"{r_multiple(200, 190, 184):.1f}R"),
        ("练习 4：两笔各 1%，相关 0.6", order(.6, 2, .01)),
        ("练习 6：成本 0.4R，赔率 1:1 的保本胜率", f"{d16.breakeven_win_rate(.4):.0%}"),
        ("练习 7：三笔 0.5%，相关 0.5", order(.5, 3, .005)),
        ("练习 7：全部 2 倍", f"{d18.bad_day(d18.in_order(.5, 3, .005), [2, 2, 2]):.2%}"),
        ("练习 8：50% 仓位，指数 8% / −40%，现金 4%", same(.5, .08, -.4, .04)),
        ("练习 9：胜率 60%，赢 0.8R，成本 0.1R", f"{d17.expectancy(.6, .8, 1) - .1:+.2f}R"),
    ]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--answers", action="store_true", help="打印练习题答案里的数字")
    if p.parse_args().answers:
        print("| 题目 | 引擎 |\n|---|---:|")
        for q, a in answers():
            print(f"| {q} | {a} |")
        return
    s, g = sizing(), gap_day()
    print("### ① 买多少（示例）\n\n| 项目 | 数字 |\n|---|---:|")
    for k, v in (("本笔风险", f"{s['risk_pct']:.2%}（{s['risk_pct'] * ACCOUNT:,.0f} 美元）"), ("止损价", f"{s['stop']:.0f}"), ("股数", f"{s['shares']}"),
                 ("名义金额", f"{s['notional']:,.0f}（账户的 {s['notional'] / ACCOUNT:.0%}）"), ("往返成本", f"{s['cost_r']:.3f}R")):
        print(f"| {k} | {v} |")
    print("\n### ② 改一个条件\n\n| 改什么 | 本笔风险 | 股数 |\n|---|---:|---:|")
    for name, kw in (("原题", {}), ("评分表 40% 档", {"macro": .4}), ("相关性 0.9", {"corr": .9}), ("相关性 0", {"corr": 0.0}), ("2×ATR 变成 28", {"two_atr": 28.0})):
        x = sizing(**kw)
        print(f"| {name} | {x['risk_pct']:.2%} | {x['shares']} |")
    print(f"\n### ③ 跳空那天（示例）\n\nGLD 开在 {NEXT_OPEN:.0f}：{g['gld_r']:.1f}R，{g['gld_usd']:,.0f} 美元（账户的 {g['gld_usd'] / ACCOUNT:.2%}）。SPY 同一天 −1R。账户 {g['account_r']:.2f}R，{'停手' if g['halted'] else '不停手'}。")
    worse = gap_day(-2)
    print(f"SPY 也跳空到 −2R：账户 {worse['account_r']:.2f}R，{'停手' if worse['halted'] else '不停手'}。")
    gld = MAIN["GLD"]
    print(f"\n### ④ 这套规则在 GLD 上（D20）\n\n计划 {gld[0][0]:.1%} / {gld[0][1]:.0%}；同样少的仓位 {gld[2][0]:.1%} / {gld[2][1]:.0%}；超额夏普 {gld[0][2]} 对 {gld[2][2]}。")


if __name__ == "__main__":
    main()
