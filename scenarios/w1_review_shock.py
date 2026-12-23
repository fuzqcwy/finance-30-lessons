"""第 1 周复习 · 综合案例「三件事同一周发生」，以及复习题、练习册里每个数字的出处。

对应讲义：lessons/week1-money-plumbing/week1-review.md M4；第 2 段和第 4 段的练习；week1-review-extras/01
运行：uv run python -m scenarios.w1_review_shock             # 综合案例
      uv run python -m scenarios.w1_review_shock --answers   # 练习题答案里的数字
单位见各表；全部为示例数字，另有注明的除外。复用 D02（债券定价）、D03（谁买国债）、D05（对冲）、D06（套息）的引擎。

综合案例：同一周内 ① 财政部发债，TGA +100（十亿美元）② 30Y、10Y 收益率 +30bp ③ USDJPY 150 → 144（−4%）。
会计部分由引擎算出；「美股、黄金、BTC 会怎么走」不在这里算，那是待检验假设。
"""

import argparse

from scenarios import d02_run_decisions as d02
from scenarios import d03_who_buys_bills as d03
from scenarios import d05_lifer_choices as d05
from scenarios import d06_carry_choices as d06c
from scenarios import d06_deleveraging as d06d
from scenarios import d06_margin_account as d06m
from scenarios import d07_dashboard as d07
from tools import fx
from tools.pricing import bond_price, modified_duration

DY, SPOT0, SPOT1 = 0.003, 150.0, 144.0


def price_change(coupon: float, dy: float, years: int) -> float:
    """按面值买入（票面利率 = 收益率）后，收益率变动 dy 的价格变化。"""
    return bond_price(100, coupon, coupon + dy, years) / 100 - 1


def liquidity() -> dict[str, float]:
    """TGA +100 之后的准备金（起点 800），只差在买家用什么钱。"""
    out = d03.branches()
    return {k: out[k].account_total("assets", "准备金", ["商业银行"]) for k in ("A 货基用银行存款买", "B 货基撤出 RRP 买")}


def bank(equity: float = 10.0, years: int = 10, coupon: float = 0.04, dy: float = DY) -> dict[str, float]:
    """资产 100 满仓国债的银行（HTM）：账面不动，经济股本按市值算。"""
    loss = -100 * price_change(coupon, dy, years)
    return {"账面股本": equity, "浮亏": loss, "经济股本": equity - loss, "经济股本变化": -loss / equity}


def carry() -> dict[str, float]:
    eq = d06c.equity_after(6, SPOT1)
    assets = d06c.EQUITY * 6
    return {"净值": eq, "变化": eq / d06c.EQUITY - 1, "杠杆": assets / eq, "回到 6x 要卖": assets - 6 * eq}


def lifer() -> dict[str, float]:
    """持有 100 亿美元美债的日本寿险：只算汇率那一层（日元计价），对冲的用远期抵消。"""
    return {"不对冲": SPOT1 / SPOT0 - 1, "对冲后年化收益（不随即期变）": d05.hedged()}


def my_account() -> dict[str, float]:
    """示例账户 100,000：只有债券部分能用久期直接算。"""
    bond_30y = 20_000
    return {"30Y 国债基金持仓": bond_30y, "债券亏损": bond_30y * price_change(0.045, DY, 30)}


def dashboard_1y() -> dict[str, float]:
    """D07 快照的一年变化对账（亿美元，真实数据）。"""
    d = {k: (d07.SNAPSHOT[k].value - d07.SNAPSHOT[k].value_1y) / 100 for k in ("WALCL", "WCICL", "WDTGAL", "WLRRAOL", "WRBWFRBL")}
    return {"资产": d["WALCL"], "现钞": d["WCICL"], "TGA": d["WDTGAL"], "ON RRP": d["WLRRAOL"], "准备金": d["WRBWFRBL"],
            "其他（残差）": d["WALCL"] - d["WCICL"] - d["WDTGAL"] - d["WLRRAOL"] - d["WRBWFRBL"]}


def fx_loss_on_equity(lev: float, spot_move: float) -> float:
    """借日元的 lev 倍杠杆基金，USDJPY 变动 spot_move（负 = 日元升值），只算汇兑，净值变化比例。"""
    return -(lev - 1) * (1 / (1 + spot_move) - 1)


def same_multiplication() -> dict[str, tuple[float, float, float]]:
    """M2 的「同一道乘法」：主体 → （敞口 ÷ 净值，这个敞口的变动，净值变化）。"""
    rows = {
        "银行（D02）：满仓 10Y，+100bp": (10.0, price_change(0.04, 0.01, 10)),
        "你的 2 倍融资账户（D06）：SPY −10%": (2.0, -0.10),
        "基差交易基金（D03）：50 倍，现货比期货多跌 0.5%": (50.0, -0.005),
        "日元套息基金（D06）：日元债 = 净值 5 倍，USDJPY −4%": (5.0, -(SPOT0 / SPOT1 - 1)),
        "亚洲企业（D05 甲）：美元债 = 权益 3.6 倍，美元 +10%": (720 / 200, -0.10),
    }
    return {k: (lev, move, lev * move) for k, (lev, move) in rows.items()}


def japanese_usd_borrower() -> float:
    """收入是日元、借了美元债的日本企业（D/E 3.6，同 D05 甲）：USDJPY −4% 时权益变化。"""
    return -(720 / 200) * (SPOT1 / SPOT0 - 1)


def stablecoin(coupon: float, years: float, dy: float = 0.005, equity: float = 0.5) -> dict[str, float]:
    """迁移题：100 的储备全买一种国债，用户可随时按 1 赎回，发行方自有资金 equity。"""
    if years < 1:  # 国库券：单利贴现，不付息
        loss = 100 * (1 - (1 + coupon * years) / (1 + (coupon + dy) * years))
    else:
        loss = -100 * price_change(coupon, dy, int(years))
    return {"浮亏": loss, "剩余自有资金": equity - loss}


def mispriced_forward(quote: float = 149.0, jpy: float = 15_000) -> float:
    """练习 16：1 年远期报错价时的无风险利润（亿日元）。借日元 → 换美元存 4.5% → 按报价锁定换回。"""
    return jpy / SPOT0 * 1.045 * quote - jpy * 1.005


def three_accounts() -> dict[str, float]:
    """练习 18：30Y +30bp、SPY −10%、BTC −20% 同时发生，三个账户各剩多少（美元，示例）。"""
    spy_mv, btc_trigger = 20_000 * 0.9, d06m.trigger_drop(5, 0.005)
    return {"国债基金剩": 20_000 * (1 + price_change(0.045, DY, 30)), "SPY 账户净值": spy_mv - 10_000,
            "SPY 净值占市值": (spy_mv - 10_000) / spy_mv, "BTC 5 倍强平跌幅": btc_trigger}


def numbers() -> dict[str, float]:
    """练习题答案里的数字；讲义从这里抄，测试锁定。"""
    p2, p30 = price_change(0.035, 0.005, 2), price_change(0.045, 0.005, 30)
    b12, s20, s10 = bank(12, 10, 0.04, 0.01), bank(20, 30, 0.045, 0.01), bank(10, 2, 0.035, 0.01)
    snow = d06c.equity_after(4, 142, -0.05)
    return {
        "诊断3 2Y +50bp": p2, "诊断3 30Y +50bp": p30, "诊断3 倍数": p30 / p2,
        "M2 示范 10Y 4% 修正久期": modified_duration(100, 0.04, 0.04, 10),
        "M4 企业 USDJPY −4%": japanese_usd_borrower(),
        "迁移 3 个月国库券 +50bp 浮亏": stablecoin(0.04, 0.25)["浮亏"], "迁移 30Y +50bp 浮亏": stablecoin(0.045, 30)["浮亏"],
        "诊断8 EURUSD 1Y 远期": fx.forward_rate(1.10, 0.05, 0.03, 1.0),
        "诊断10 对冲后": 0.042 - (0.038 - 0.012 + 0.002),
        "诊断11 杠杆": 4 * 0.9 / (4 * 0.9 - 3),
        "M1 半成品 浮亏": b12["浮亏"], "M1 半成品 经济股本": b12["经济股本"], "M1 半成品 变化": b12["经济股本变化"],
        "M1 独立 甲 30Y 5x": s20["经济股本变化"], "M1 独立 乙 2Y 10x": s10["经济股本变化"],
        "M3 半成品 远期": d05.forward(-0.005, 0.045), "M3 半成品 对冲成本": d05.hedge_cost(-0.005, 0.045),
        "M3 半成品 对冲后": d05.hedged(0.045, -0.005, 0.045),
        "M3 独立 4x −5%": fx_loss_on_equity(4, -0.05),
        "总测2 30Y": price_change(0.04, 0.01, 30), "总测2 2Y": price_change(0.04, 0.01, 2),
        "总测3 经济股本": d02.MV_PER_100 - 90, "总测6 远期": fx.forward_rate(7.20, 0.02, 0.04, 0.25),
        "总测9 平衡": d06c.leg_breakeven(),
        "练习 修正久期 30Y 4.5%": modified_duration(100, 0.045, 0.045, 30), "练习 30Y −100bp": price_change(0.045, -0.01, 30),
        "练习 30Y +100bp": price_change(0.045, 0.01, 30),
        "练习 USDJPY 远期 1Y": fx.forward_rate(160, 0.015, 0.04, 1.0),
        "练习 4x 142 −5% 净值": snow, "练习 4x 杠杆": d06c.leverage_after(4, 142, -0.05),
        "练习 远期 160 1.75%/3.5%": fx.forward_rate(160, 0.0175, 0.035, 1.0), "练习 报错价利润": mispriced_forward(),
        "练习 日元旅费 162": 200_000 / 162, "练习 日元旅费 153.9": 200_000 / 153.9,
        "练习 2x 30Y 净值占市值": 1 - 0.5 / (1 + price_change(0.045, 0.01, 30)),
        **{f"练习18 {k}": v for k, v in three_accounts().items()},
        "练习 企业 10% D/E": 720 * 1.1 / (200 - 72), "练习 margin 3x 触线": 1 - (2 / 3) / 0.75,
        "练习 增益 n=40": d06d.gain(40), "练习 放大倍数 n=40": 1 / (1 - d06d.gain(40)),
    }


def main(answers: bool = False) -> None:
    if answers:
        print("| 题目 | 数字 |\n|---|---:|")
        for k, v in numbers().items():
            print(f"| {k} | {v:,.4f} |")
        print("\n| 同一道乘法 | 敞口 ÷ 净值 | 变动 | 净值变化 |\n|---|---:|---:|---:|")
        for k, (lev, move, eq) in same_multiplication().items():
            print(f"| {k} | {lev:g} | {move:.1%} | {eq:.1%} |")
        print("\n一年对账（亿美元）：" + "；".join(f"{k} {v:+,.0f}" for k, v in dashboard_1y().items()))
        return
    print("### 综合案例：TGA +100、长端 +30bp、USDJPY 150 → 144（示例）\n")
    print("| 主体 | 起点 | 冲击之后 |\n|---|---|---|")
    for k, v in liquidity().items():
        print(f"| 银行体系准备金（{k}，十亿美元） | 800 | {v:,.0f} |")
    b, c, li, me = bank(), carry(), lifer(), my_account()
    print(f"| 10 倍杠杆银行，满仓 10Y（HTM） | 账面 10、经济 10 | 账面 {b['账面股本']:.0f}、经济 {b['经济股本']:.2f}（{b['经济股本变化']:+.1%}） |")
    print(f"| 6x 日元套息基金（只算汇率，亿美元） | 净值 20、6.0x | 净值 {c['净值']:.2f}（{c['变化']:+.1%}）、{c['杠杆']:.1f}x；回到 6x 要卖 {c['回到 6x 要卖']:.1f} |")
    print(f"| 日本寿险，不对冲美债（日元计价，只算汇率） | — | {li['不对冲']:+.1%} |")
    print(f"| 日本寿险，对冲美债 | 对冲后 {li['对冲后年化收益（不随即期变）']:.2%} | 已锁定的这 3 个月不受即期影响 |")
    print(f"| 你：20,000 的 30Y 国债基金（美元） | 20,000 | {me['债券亏损']:+,.0f}（{me['债券亏损'] / me['30Y 国债基金持仓']:+.1%}） |")
    print("\n### 如果有很多只这样的基金一起减仓（价格冲击系数为假设，起始冲击 −1%）\n\n| 基金数 | 增益 g | 资产最终跌 |\n|---:|---:|---:|")
    for n in (1, 50, 75):
        print(f"| {n} | {d06d.gain(n):.2f} | {d06d.spiral(n)['资产累计']:.1%} |")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="第 1 周复习：综合案例与答案数字")
    p.add_argument("--answers", action="store_true")
    main(p.parse_args().answers)
