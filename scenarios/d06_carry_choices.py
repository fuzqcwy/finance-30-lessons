"""D06 M3、对练决策 1 · 套息基金选 2x、6x 还是 10x 杠杆？平静年份和冲击时各是什么结局。

对应讲义：lessons/week1-money-plumbing/day06.md M3
运行：uv run python -m scenarios.d06_carry_choices
单位：亿美元（示例数字，和 d06_yen_carry_trade 同一只基金）

设定：自有净值 20；借日元（0.5%）按 USDJPY 150 换美元；全部买收益 4.5% 的美国资产。
结论：杠杆同时放大利差和汇率；10x 在「USDJPY 142 + 资产跌 5%」时净值已经是负数。
"""

from tools import fx

EQUITY, S0, R_JPY, R_ASSET = 20.0, 150.0, 0.005, 0.045
LEVERAGES = [2, 6, 10]


def debt_jpy(lev: float) -> float:
    return EQUITY * (lev - 1) * S0


def equity_after(lev: float, spot: float, asset_move: float = 0.0, years: float = 0.0) -> float:
    """years=1：持有一年，含资产收益和日元利息；years=0：一次突然的冲击，利息忽略。"""
    assets = EQUITY * lev * (1 + asset_move + R_ASSET * years)
    return assets - debt_jpy(lev) * (1 + R_JPY * years) / spot


def leverage_after(lev: float, spot: float, asset_move: float = 0.0) -> float:
    eq = equity_after(lev, spot, asset_move)
    return EQUITY * lev * (1 + asset_move) / eq if eq > 0 else float("inf")


def leg_breakeven() -> float:
    """只看借来的那条腿：1 年后 USDJPY 跌到多少，利差归零（等于 1 年期 CIP 远期价）。"""
    return fx.breakeven_spot(S0, R_JPY, R_ASSET, 1.0)


def fund_breakeven(lev: float) -> float:
    """看整只基金（含自有资金赚的 4.5%）：1 年后 USDJPY 跌到多少，净值回到 20。"""
    return debt_jpy(lev) * (1 + R_JPY) / (EQUITY * lev * (1 + R_ASSET) - EQUITY)


def main() -> None:
    print("### ① 三种杠杆的两面（示例）\n")
    print("| 杠杆 | 借日元（亿） | 平静一年（汇率不变） | 整只基金的盈亏平衡 | 冲击：142 且资产 −5% 后净值 | 冲击后杠杆 |")
    print("|---:|---:|---:|---:|---:|---:|")
    for k in LEVERAGES:
        eq, lev = equity_after(k, 142, -0.05), leverage_after(k, 142, -0.05)
        print(f"| {k}x | {debt_jpy(k):,.0f} | {equity_after(k, S0, years=1) / EQUITY - 1:+.1%} | {fund_breakeven(k):.2f} | "
              f"{eq:.2f}（{eq / EQUITY - 1:+.1%}） | {'已资不抵债' if eq <= 0 else f'{lev:.1f}x'} |")
    print(f"\n只看借来的那条腿，盈亏平衡是 {leg_breakeven():.2f}（USDJPY 跌 {1 - leg_breakeven() / S0:.1%}，"
          f"等于日元涨 {S0 / leg_breakeven() - 1:.1%}）。\n")
    print("### ② 6x 基金持有一年，不同期末汇率\n\n| 1 年后 USDJPY | 净值 | 回报 |\n|---:|---:|---:|")
    for s in (160, 155, 150, 144.26, 142, 135):
        eq = equity_after(6, s, years=1)
        print(f"| {s:g} | {eq:.2f} | {eq / EQUITY - 1:+.1%} |")


if __name__ == "__main__":
    main()
