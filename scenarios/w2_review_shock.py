"""第 2 周复习 · 综合案例「一份偏热的 CPI」，以及诊断题、总自测、练习册里每个数字的出处。

对应讲义：lessons/week2-asset-pricing/week2-review.md M1、M2；week2-review-extras/01
运行：uv run python -m scenarios.w2_review_shock             # 综合案例
      uv run python -m scenarios.w2_review_shock --answers   # 练习题答案里的数字
全部为示例数字，另有注明的除外。复用 D08（永续公式）、D09（拆分）、D10（机会成本）、D11（费率）、D12（概率加权）、D13（组合）、D14（检验和评分表）的引擎。

综合案例：CPI 同比 3.6%，预期 3.3%。之后几天 10Y 实际利率 +25bp，30Y +30bp，美元 +2%，标普 −3%、黄金 −2.5%、BTC −6%。
资产涨跌是**给定的假设**，不是引擎预测出来的；引擎只算「给定之后，账怎么算」。
"""

import argparse
from dataclasses import replace

from scenarios import d08_share_value as d08
from scenarios import d09_real_cases as d09
from scenarios import d10_opportunity_cost as d10
from scenarios import d10_real_cases as d10r
from scenarios import d11_funding as d11
from scenarios import d12_expectations as d12
from scenarios import d13_portfolio_risk as d13
from scenarios import d14_hypothesis_tests as d14
from scenarios import d14_scorecard as sc
from tools.risk import brier_score, effective_portfolio_risk

MOVES = {"SPY": -.03, "GLD": -.025, "BTC": -.06}
WEIGHTS = {"SPY": .6, "GLD": .3, "BTC": .1}
ACCOUNT = 20_000.0
REAL_BEFORE, REAL_AFTER = .0286, .0311


def reprice(g: float, r0: float, r1: float) -> tuple[float, float, float]:
    """贴现率变化前后的价格和涨跌（EPS 1.00，分配 60%）。"""
    a, b = d08.perpetuity_price(1, r0, g), d08.perpetuity_price(1, r1, g)
    return a, b, b / a - 1


def cpi_case(p_hot: float) -> list[tuple[str, float, float]]:
    """公布前两种结局：偏热 → 指数 95，符合预期 → 102。"""
    return [("偏热", p_hot, 95.0), ("符合预期", 1 - p_hot, 102.0)]


def portfolio() -> dict[str, float]:
    return {k: ACCOUNT * WEIGHTS[k] * MOVES[k] for k in MOVES}


def scorecard_after() -> tuple[dict[str, object], dict[str, object]]:
    return sc.score(sc.SNAPSHOT), sc.score(replace(sc.SNAPSHOT, dgs30_4w=.36))


def history() -> list[tuple[str, int, float, float]]:
    """和这次冲击相近的历史：（说法，独立次数，触发时下跌，平时下跌）。阈值比这次冲击略大或相同。"""
    n = d10r.UP_SAME["全部"]
    out = [("实际利率 4 周 ≥ +30bp → GLD", n[1], n[2], n[4])]
    return out + [(f"美元 4 周 ≥ +2% → {t.target}", t.independent, t.down, t.other_down) for t in d14.TESTS if "美元" in t.trigger]


def main() -> None:
    print("### ① 股票：贴现率 9% → 9.25%（示例，盈利不变）\n\n| 公司 | 之前 | 之后 | 变动 |\n|---|---:|---:|---:|")
    for name, g in (("豆子咖啡，增长 6%", .06), ("老街面馆，增长 3%", .03)):
        a, b, c = reprice(g, .09, .0925)
        print(f"| {name} | {a:.2f} | {b:.2f} | {c:+.1%} |")
    print(f"\n标普 −3%，盈利预期没变：全部是估值，PE 22 → {22 * .97:.1f}。")
    print("\n### ② 黄金：十年要实际涨多少才追得上 TIPS\n")
    print(f"实际利率 {REAL_BEFORE:.2%} → {REAL_AFTER:.2%}：{d10.tips_growth(REAL_BEFORE) - 1:+.1%} → {d10.tips_growth(REAL_AFTER) - 1:+.1%}")
    print("\n### ③ 公布前假设了什么（示例指数）\n\n| 公布前「偏热」的概率 | 公布前 | 偏热之后 | 符合预期之后 |\n|---:|---:|---:|---:|")
    for p in (.3, .9):
        c, m = cpi_case(p), d12.moves(cpi_case(p))
        print(f"| {p:.0%} | {d12.price(c):.1f} | {m['偏热']:+.1%} | {m['符合预期']:+.1%} |")
    print("\n### ④ 相近的历史（同一个 4 周）\n\n| 触发 → 看谁 | 独立次数 | 触发时下跌 | 平时下跌 |\n|---|---:|---:|---:|")
    for name, n, d, o in history():
        print(f"| {name} | {n} | {d:.0%} | {o:.0%} |")
    loss, share = portfolio(), d13.risk_share(WEIGHTS)
    print(f"\n### ⑤ 组合 {ACCOUNT:,.0f} 美元，60 / 30 / 10\n\n| | 涨跌 | 亏损 | 占这次亏损 | 平时占波动 |\n|---|---:|---:|---:|---:|")
    for k, v in loss.items():
        print(f"| {k} | {MOVES[k]:+.1%} | {v:,.0f} | {v / sum(loss.values()):.0%} | {share[k]:.0%} |")
    print(f"| **合计** | {sum(loss.values()) / ACCOUNT:+.2%} | {sum(loss.values()):,.0f} | | |")
    a, b = scorecard_after()
    print(f"\n### ⑥ 评分表：30Y 4 周 +36bp\n\n总分 {a['total_score']:+d} → {b['total_score']:+d}；系数 {a['risk_budget_mult']:.0%} → {b['risk_budget_mult']:.0%}")


def answers() -> None:
    f = lambda c: d12.price(c)  # noqa: E731
    show = lambda k, v: print(f"- {k}：{v}")  # noqa: E731
    print("### 诊断")
    show("2 贴现率 10% → 10.5%，增长 7% / 2%", " / ".join(f"{reprice(g, .10, .105)[2]:+.1%}" for g in (.07, .02)))
    show("1 隐含增长 PE 24，贴现率 10%", f"{d08.implied_growth(24, .10):.1%}")
    show("3 EPS +12%，PE 25 → 20", f"{1.12 * 20 / 25 - 1:+.1%}")
    show("4 股数 −4%，利润不变", f"{1 / .96 - 1:+.1%}")
    show("7 费率 0.03%，4 倍，30 天", f"{d11.cost(.0003, 4, 30)[1]:.1%}")
    c = [("好", .75, 40.0), ("差", .25, 24.0)]
    show("9 概率加权", f"{f(c):.1f}，好 {d12.moves(c)['好']:+.1%}，差 {d12.moves(c)['差']:+.1%}")
    show("11 两笔 1R，相关 0.5", f"{d13.combined(.5, 2):.2f}R，{d13.independent_bets(.5, 2):.2f} 笔")
    print("\n### 总自测")
    show("1 PE 30，贴现率 9%", f"{d08.implied_growth(30, .09):.1%}")
    show("2 盈利 +8%，PE 25 → 22", f"{1.08 * 22 / 25 - 1:+.1%}")
    show("5 费率 0.01%，3 倍，90 天", f"{d11.cost(.0001, 3, 90)[1]:.1%}")
    c = [("很好", .5, 40.0), ("好", .3, 32.0), ("差", .2, 20.0)]
    show("6 三档", f"{f(c):.1f}，好 {d12.moves(c)['好']:+.1%}")
    show("8 三笔 1R，相关 0.2 / 0.8", f"{d13.combined(.2):.2f}R / {d13.combined(.8):.2f}R")
    show("9 布里尔 70✓ 60✗ 80✓ 90✗", f"{brier_score([.7, .6, .8, .9], [1, 0, 1, 0]):.3f}")
    print("\n### 练习册")
    show("2 PE 12，贴现率 10%，分配 50%", f"{d08.implied_growth(12, .10, .5):.1%}")
    show("3 贴现率 8% → 8.5%，增长 5%", f"{reprice(.05, .08, .085)[2]:+.1%}")
    show("4 苹果 2021 → 2024", d09.apple(2021, 2024))
    show("6 费率 −0.02%，2 倍多头，10 天", f"{d11.cost(-.0002, 2, 10)[1]:+.1%}")
    c = [("降", .8, 105.0), ("不降", .2, 95.0)]
    show("7 降息 80%", f"{f(c):.1f}，降 {d12.moves(c)['降']:+.1%}，不降 {d12.moves(c)['不降']:+.1%}")
    m = [[1, .6, .1], [.6, 1, .1], [.1, .1, 1]]
    show("9 1R、1R、0.5R", f"{effective_portfolio_risk([1, 1, .5], m):.2f}R")
    show("10 评分", sc.score(sc.Inputs(-.05, .1, -140, -.12, -.01)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="第 2 周复习")
    p.add_argument("--answers", action="store_true", help="练习题答案里的数字")
    answers() if p.parse_args().answers else main()
