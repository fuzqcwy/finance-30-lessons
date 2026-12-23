"""D06 M5、对练决策 2 · 杠杆超标时怎么办；以及「大家一起减仓」为什么会变成螺旋。

对应讲义：lessons/week1-money-plumbing/day06.md M5；day06-extras/03（增益 g）
运行：uv run python -m scenarios.d06_deleveraging
单位：亿美元（示例数字）。折价、价格冲击系数都是**假设**，只演示机制，没有用市场数据校准。

第一部分：基金持有 100 美国风险资产 + 20 黄金，欠 15,000 亿日元（净值 20）。
  第一波冲击：USDJPY 150 → 146，风险资产 −3%。三个选项各走三种后续行情，避免事后诸葛亮。
第二部分：n 只同样的 6x 基金，每只都把杠杆压回 6x；卖出会压低资产、推升日元，看冲击被放大多少倍。
"""

from dataclasses import dataclass, replace

FORCED_LEV, TARGET_LEV, HAIRCUT = 12.0, 6.0, 0.02  # 杠杆超过 12x 被券商强平回 6x，市价甩卖折价 2%（假设）


@dataclass(frozen=True)
class Fund:
    risk: float = 100.0
    gold: float = 20.0
    jpy: float = 15_000.0
    spot: float = 150.0

    @property
    def assets(self) -> float:
        return self.risk + self.gold

    @property
    def equity(self) -> float:
        return self.assets - self.jpy / self.spot

    @property
    def leverage(self) -> float:
        return self.assets / self.equity if self.equity > 0 else float("inf")

    def move(self, spot: float, risk: float = 0.0, gold: float = 0.0) -> "Fund":
        return replace(self, spot=spot, risk=self.risk * (1 + risk), gold=self.gold * (1 + gold))

    def sell_risk(self, amount: float, haircut: float = 0.0) -> "Fund":
        """卖掉市值 amount 的风险资产，换日元还债。"""
        return replace(self, risk=self.risk - amount, jpy=self.jpy - amount * (1 - haircut) * self.spot)

    def sell_gold(self) -> "Fund":
        return replace(self, gold=0.0, jpy=self.jpy - self.gold * self.spot)

    def cut_to(self, lev: float, haircut: float = 0.0) -> "Fund":
        """卖到杠杆回到 lev。折价会吃掉净值，所以要多卖一点。"""
        need = (self.assets - lev * self.equity) / (1 - lev * haircut)
        return self.sell_risk(max(0.0, need), haircut)


def after_first_hit() -> Fund:
    return Fund().move(146, risk=-0.03)


def choices() -> dict[str, Fund]:
    f = after_first_hit()
    return {"A 立刻减到 6x": f.cut_to(TARGET_LEV), "B 硬扛": f, "C 卖黄金还债": f.sell_gold()}


def _broker_check(f: Fund) -> tuple[Fund, bool]:
    return (f.cut_to(TARGET_LEV, HAIRCUT), True) if f.leverage > FORCED_LEV else (f, False)


def outcomes() -> dict[str, dict[str, tuple[float, bool]]]:
    """每个选项 → 三种后续行情下的（净值，是否被强平）。"""
    out = {}
    for name, f in choices().items():
        up = f.move(150, risk=1 / 0.97 - 1)                    # 直接回到原价
        down, forced = _broker_check(f.move(142, risk=-0.05, gold=-0.01))
        back = down.move(150, risk=1 / (0.97 * 0.95) - 1, gold=1 / 0.99 - 1)  # 先续跌，再回到原价
        out[name] = {"直接反弹": (up.equity, False), "继续跌": (down.equity, forced), "先跌后反弹": (back.equity, forced)}
    return out


# ---- 第二部分：拥挤交易的螺旋 ----
ASSET_IMPACT = YEN_IMPACT = 1e-5  # 假设：每卖出 1,000 亿美元，资产价格 −1%、USDJPY −1%


def gain(n: int, lev: float = 6.0, assets: float = 120.0) -> float:
    """回路增益 g：1 份冲击引发的卖出，会再制造多少份冲击。g < 1 时每一轮比上一轮小，总冲击约放大 1/(1−g) 倍；
    g ≥ 1 时开头几轮越滚越大，直到仓位卖掉一大半、可卖的变少才停。"""
    debt = assets * (1 - 1 / lev)
    return n * ((lev - 1) * assets * ASSET_IMPACT + lev * debt * YEN_IMPACT)


def spiral(n: int, shock: float = 0.01, rounds: int = 60) -> dict[str, float]:
    """起始冲击：资产 −1% 且 USDJPY −1%。每一轮所有基金压回 6x，卖出再推动价格。"""
    price, spot, qty, jpy = 1 - shock, 150 * (1 - shock), 120.0, 15_000.0
    sold = 0.0
    for i in range(1, rounds + 1):
        equity = qty * price - jpy / spot
        if equity <= 0:
            return {"轮数": i, "资产累计": price - 1, "USDJPY 累计": spot / 150 - 1, "每只卖出": sold, "爆仓": True}
        sale = qty * price - 6 * equity
        if sale < 0.01:
            break
        qty, jpy, sold = qty - sale / price, jpy - sale * spot, sold + sale
        price *= 1 - ASSET_IMPACT * n * sale
        spot *= 1 - YEN_IMPACT * n * sale
    return {"轮数": i, "资产累计": price - 1, "USDJPY 累计": spot / 150 - 1, "每只卖出": sold, "爆仓": False}


def main() -> None:
    f = after_first_hit()
    print(f"第一波冲击后：资产 {f.assets:.1f}，净值 {f.equity:.2f}，杠杆 {f.leverage:.1f}x（示例）\n")
    print("### ① 三个选项，三种后续行情（净值，亿美元）\n")
    print("| 选项 | 选完之后的杠杆 | 直接反弹 | 继续跌 | 先跌后反弹 |\n|---|---:|---:|---:|---:|")
    for (name, res), g in zip(outcomes().items(), choices().values()):
        cells = [f"{v:.2f}{'（被强平）' if forced else ''}" for v, forced in res.values()]
        print(f"| {name} | {g.leverage:.1f}x | " + " | ".join(cells) + " |")
    print(f"\nA 要卖出风险资产 {f.risk - choices()['A 立刻减到 6x'].risk:.1f}。直接反弹和先跌后反弹的终点价格完全相同，差别只在有没有被强平。")
    print("\n### ② 同样 −1% 的冲击，拥挤程度不同（价格冲击系数为假设）\n")
    print("| 同类基金数 | 增益 g | 资产最终跌 | USDJPY 最终跌 | 每只基金卖出 | 停在第几轮 |\n|---:|---:|---:|---:|---:|---:|")
    for n in (1, 25, 50, 75, 100):
        r = spiral(n)
        print(f"| {n} | {gain(n):.2f} | {r['资产累计']:.1%} | {r['USDJPY 累计']:.1%} | {r['每只卖出']:.1f} | "
              f"{r['轮数']}{'（净值归零）' if r['爆仓'] else ''} |")


if __name__ == "__main__":
    main()
