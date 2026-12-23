"""D05 进阶讲义的全部数字：续借风险与季末基差、FIMA 与市场抛售、欧元 vs 日元对冲成本、
部分对冲比例、CCS 追保的现金挤兑、债务条款触发点、自然对冲。

运行：uv run python -m scenarios.d05_extras
对应：day05-extras/02–04。全部是示例数字；单位见各函数。
"""

from tools import fx
from tools.ledger import A, E, L, Ledger
from scenarios import d05_corporate_usd_debt as corp
from scenarios import d05_lifer_choices as lc


# ---------- 01 离岸美元进阶 ----------
def offshore_chain(initial: float = 10.0, lend: float = 0.8, stay: float = 0.5, rounds: int = 60) -> dict[str, float]:
    """离岸美元的派生链（单位亿美元）：每家离岸银行把存款的 lend 比例贷出，
    借款人把钱的 stay 比例付给另一家离岸银行（变成新存款），其余付回美国（离开离岸体系）。"""
    dep, deposits, leaked = initial, 0.0, 0.0
    for _ in range(rounds):
        deposits += dep
        loan = dep * lend
        leaked += loan * (1 - stay)
        dep = loan * stay
    loans = deposits * lend
    balances = initial - leaked
    return {"离岸美元存款": deposits, "离岸美元贷款": loans, "存放美国代理行": balances,
            "倍数": deposits / initial, "期限匹配检查": balances + loans - deposits}


def funding_gap_2008(usd_assets: float = 100.0, mmf: float = 40.0, swap: float = 40.0, bonds: float = 20.0,
                     mmf_run: float = 0.5, swap_roll: float = 0.75, fire_price: float = 0.90) -> dict[str, float]:
    """一家欧洲银行的美元资金缺口（示例，单位亿美元）：美元资产靠货基存单、FX Swap、长期美元债融资。
    货基撤走 mmf_run，FX Swap 只能续借 swap_roll；缺口靠甩卖资产（价格 fire_price）补。"""
    assert abs(usd_assets - mmf - swap - bonds) < 1e-9
    gap = mmf * mmf_run + swap * (1 - swap_roll)
    sold_face = gap / fire_price
    return {"资金缺口": gap, "需卖出面值": sold_face, "甩卖损失": sold_face - gap}


# ---------- 02 FX Swap 与 Swap Lines 进阶 ----------
def roll_cost(bases_bp=(-30, -30, -30, -80), r_usd=lc.R_USD, r_jpy=lc.R_JPY, spot=lc.S0) -> list[float]:
    """每个季度续借一次 3M FX Swap 的年化对冲成本；最后一个季度跨年末，基差跳到 −80bp（示例）。"""
    return [fx.hedge_cost(spot, fx.forward_rate(spot, r_jpy, r_usd, 0.25, basis=b / 1e4), 0.25) for b in bases_bp]


def short_swap_cost(days: int, basis: float, r_usd=lc.R_USD, r_jpy=lc.R_JPY, spot=lc.S0) -> float:
    """期限 days 天的 FX Swap 的年化对冲成本（按 360 天计息）。跨年末的 1 周掉期基差可能很负（示例）。"""
    t = days / 360
    return fx.hedge_cost(spot, fx.forward_rate(spot, r_jpy, r_usd, t, basis=basis), t)


def fima_vs_sell(amt: float = 100.0) -> dict[str, dict[str, float]]:
    """外国央行要 100 美元现金：A 在市场上卖美债给交易商；B 把美债押给美联储 FIMA 回购。单位亿美元。"""
    out = {}
    for label, use_fima in (("A 市场抛售", False), ("B FIMA 回购", True)):
        lg = Ledger()
        for n in ("美联储", "外国央行", "美国交易商"):
            lg.add_entity(n)
        lg.post("期初", [
            A("美联储", "持有国债", 1000), L("美联储", "准备金（交易商开户行）", 1000),
            A("外国央行", "美国国债", amt), E("外国央行", "储备", amt),
            A("美国交易商", "准备金存款", 300), L("美国交易商", "回购融资", 250), E("美国交易商", "股本", 50),
        ])
        if use_fima:
            lg.post("FIMA 回购", [
                A("美联储", "FIMA 回购（美债抵押）", amt), L("美联储", "外国官方存款", amt),
                A("外国央行", "存放美联储（美元）", amt), L("外国央行", "FIMA 回购借款", amt),
            ])
        else:
            lg.post("卖美债给交易商", [
                A("外国央行", "美国国债", -amt), A("外国央行", "存放美联储（美元）", amt),
                A("美国交易商", "美债库存", amt), A("美国交易商", "准备金存款", -amt),
                L("美联储", "准备金（交易商开户行）", -amt), L("美联储", "外国官方存款", amt),
            ])
        out[label] = {
            "美联储资产": lg.entity("美联储").total("assets"),
            "准备金": lg.account_total("liabilities", "准备金", ["美联储"]),
            "交易商美债库存": lg.account_total("assets", "美债库存", ["美国交易商"]),
            "外国央行仍持有美债": lg.account_total("assets", "美国国债", ["外国央行"]),
        }
    return out


# ---------- 03 对冲成本进阶 ----------
def eur_vs_jpy(r_usd=0.040, r_eur=0.020, r_jpy=0.005, b_eur=-0.0015, b_jpy=-0.003, ust=0.045) -> dict[str, tuple[float, float]]:
    """欧洲和日本投资者对冲美债的成本与对冲后收益（示例利率与基差）。"""
    out = {}
    for who, r_home, b, spot in (("欧元投资者", r_eur, b_eur, 0.9091), ("日元投资者", r_jpy, b_jpy, 150.0)):
        f = fx.forward_rate(spot, r_home, r_usd, 0.25, basis=b)
        out[who] = (fx.hedge_cost(spot, f, 0.25), fx.hedged_yield(ust, spot, f, 0.25))
    return out


# 真实快照（%）：美债 10Y、美国 3M（FRED DGS10、DTB3），欧元区 3M、德国 10Y（IR3TIB01EZM156N、IRLTLT01DEM156N），
# 日本 3M、10Y（IR3TIB01JPM156N、IRLTLT01JPM156N）；月度/日度混用，不含基差，2026-12-23 拉取。
REAL_EUR = {"2021-12": (1.52, 0.06, -0.582, -0.384), "2023-10": (4.98, 5.33, 3.968, 2.823)}


def real_eur_vs_jpy() -> dict[str, dict[str, float]]:
    out = {}
    for d, (ust, us3m, ez3m, bund) in REAL_EUR.items():
        jp = lc.real_hedged()[d]
        out[d] = {"欧元投资者对冲后美债": ust - (us3m - ez3m), "德国 10Y": bund,
                  "日元投资者对冲后美债": jp["对冲后美债"], "日本 10Y": jp["日债"]}
    return out


def basis_from_quote(forward: float, spot: float = lc.S0, r_usd: float = lc.R_USD, r_jpy: float = lc.R_JPY, t: float = 0.25) -> float:
    """从市场的 3M USDJPY 远期报价反推交叉货币基差。"""
    return fx.implied_basis(spot, forward, r_jpy, r_usd, t)


def hedge_ratio(ratio: float, spot_end: float) -> float:
    """对冲 ratio 比例、其余不对冲的美债，一年后的日元回报。"""
    return ratio * lc.hedged() + (1 - ratio) * lc.unhedged(spot_end)


# ---------- 04 货币错配进阶 ----------
OPERATING_CASH = 30.0   # 丙公司手头现金（百万人民币，示例）


def ccs_margin_call(usd_move: float, cash: float = OPERATING_CASH) -> dict[str, float]:
    """美元变动 usd_move（−10% = 美元贬值 10%）后，丙公司 CCS 的公允价值与追保缺口。"""
    mtm = corp.USD_AMT * corp.S0 * usd_move           # 正 = 资产，负 = 负债
    call = max(0.0, -mtm)
    return {"CCS 公允价值": mtm, "追加保证金": call, "手头现金": cash, "现金缺口": max(0.0, call - cash),
            "美元债折算对权益": -mtm}


def covenant_trigger(limit: float = 5.0, equity0: float = 200.0, debt0: float = corp.USD_AMT * corp.S0) -> float:
    """甲公司 D/E 触及 limit 时的美元涨幅（只算汇兑）：debt0(1+m) / (equity0 − debt0·m) = limit。"""
    return (equity0 * limit - debt0) / (debt0 * (1 + limit))


def natural_hedge(usd_assets: float, usd_move: float = 0.10) -> float:
    """公司持有 usd_assets 百万美元的美元资产（应收、出口收入）时，美元涨 usd_move 对权益的净影响（百万人民币）。"""
    return (usd_assets - corp.USD_AMT) * corp.S0 * usd_move


def main() -> dict:
    oc = offshore_chain()
    print("## 01 · 离岸美元派生链（初始 10，贷出 80%，一半留在离岸体系）\n")
    print(f"离岸美元存款 {oc['离岸美元存款']:.2f}（{oc['倍数']:.2f} 倍），贷款 {oc['离岸美元贷款']:.2f}，"
          f"存放美国代理行的真美元 {oc['存放美国代理行']:.2f}")
    for st in (0.0, 0.5, 0.9):
        print(f"- 留存比例 {st:.0%}：离岸存款 {offshore_chain(stay=st)['离岸美元存款']:.2f}，真美元 {offshore_chain(stay=st)['存放美国代理行']:.2f}")
    fg = funding_gap_2008()
    print(f"\n2008 式美元缺口：货基撤走一半、FX Swap 只续 75% → 缺口 {fg['资金缺口']:.1f}，"
          f"9 折甩卖要卖 {fg['需卖出面值']:.2f}，损失 {fg['甩卖损失']:.2f}\n")

    rc = roll_cost()
    print("## 02 · 续借风险：四个季度的年化对冲成本（最后一季跨年末，基差 −80bp）\n")
    print("| 季度 | 1 | 2 | 3 | 4（跨年） | 全年平均 |\n|---|---:|---:|---:|---:|---:|")
    print("| 年化对冲成本 | " + " | ".join(f"{c:.2%}" for c in rc) + f" | {sum(rc) / 4:.2%} |")

    print(f"\n1 周掉期：平时（基差 −30bp）年化 {short_swap_cost(7, -0.003):.2%}；跨年末（基差 −300bp，示例）年化 {short_swap_cost(7, -0.03):.2%}")
    fv = fima_vs_sell()
    print("\n外国央行要 100 亿美元现金：")
    print("| 做法 | 美联储资产 | 准备金 | 交易商美债库存 | 外国央行仍持有美债 |\n|---|---:|---:|---:|---:|")
    for k, v in fv.items():
        print(f"| {k} | {v['美联储资产']:,.0f} | {v['准备金']:,.0f} | {v['交易商美债库存']:,.0f} | {v['外国央行仍持有美债']:,.0f} |")

    ej = eur_vs_jpy()
    print("\n## 03 · 欧元 vs 日元投资者对冲美债（美债 4.5%）\n")
    print("| 投资者 | 年化对冲成本 | 对冲后收益 |\n|---|---:|---:|")
    for k, (c, y) in ej.items():
        print(f"| {k} | {c:.2%} | {y:.2%} |")
    print("\n真实快照（%，不含基差）：")
    print("| 时点 | 欧元投资者对冲后美债 | 德国 10Y | 日元投资者对冲后美债 | 日本 10Y |\n|---|---:|---:|---:|---:|")
    for d, r in real_eur_vs_jpy().items():
        print(f"| {d} | {r['欧元投资者对冲后美债']:+.2f} | {r['德国 10Y']:+.2f} | {r['日元投资者对冲后美债']:+.2f} | {r['日本 10Y']:.2f} |")
    print(f"\n从报价反推基差：远期 148.589 → {basis_from_quote(148.589) * 1e4:+.0f}bp；148.40 → {basis_from_quote(148.40) * 1e4:+.0f}bp")
    print("\n部分对冲（日元计一年回报）：")
    print("| 对冲比例 | 年末 135 | 年末 150 | 年末 165 |\n|---:|---:|---:|---:|")
    for r in (0.0, 0.5, 1.0):
        print(f"| {r:.0%} | " + " | ".join(f"{hedge_ratio(r, s):+.2%}" for s in (135, 150, 165)) + " |")

    print("\n## 04 · 货币错配进阶（百万人民币）\n")
    for mv in (-0.10, 0.10):
        c = ccs_margin_call(mv)
        print(f"- 美元{'贬值' if mv < 0 else '升值'} {abs(mv):.0%}：CCS 公允价值 {c['CCS 公允价值']:+.1f}，"
              f"美元债折算对权益 {c['美元债折算对权益']:+.1f}，追加保证金 {c['追加保证金']:.1f}，"
              f"手头现金 {c['手头现金']:.1f}，现金缺口 {c['现金缺口']:.1f}")
    ct = covenant_trigger()
    print(f"- 甲公司 D/E 触及 5x 条款的美元涨幅：{ct:.2%}（期初 3.6x）")
    print("- 自然对冲：持有美元资产越多，美元涨 10% 对权益的冲击越小")
    for ua in (0, 50, 100):
        print(f"  - 美元资产 {ua} 百万美元：权益变动 {natural_hedge(ua):+.1f}")

    print(f"""
## 要点
- 离岸美元能派生到初始的 {oc['倍数']:.2f} 倍，但支撑它的真美元只有 {oc['存放美国代理行']:.2f}；越多钱流回美国，派生越少。
- 2008 式缺口不是亏损而是现金：缺 {fg['资金缺口']:.0f} 时，甩卖资产会把流动性问题变成 {fg['甩卖损失']:.2f} 的真实亏损。
- 续借风险：平时对冲成本 {rc[0]:.2%}，跨年那一季跳到 {rc[-1]:.2%}；长期资产配 3 个月融资，每次续借都要接受当时的价格。
- FIMA 让外国央行拿到美元而不用卖美债：交易商不必多吞 100 亿美债库存，市场少了一个抛售者。
- 欧元投资者的短端利差小，对冲美债比日元投资者便宜；部分对冲把汇率风险按比例减少，不会消失。
- 丙公司 CCS 在美元贬值时要交 {ccs_margin_call(-0.10)['追加保证金']:.0f} 保证金：总净值没亏（美元债同时变轻），但现金缺 {ccs_margin_call(-0.10)['现金缺口']:.0f}。
- 甲公司美元只要涨 {ct:.1%} 就触及 5x 条款：违约可能发生在资不抵债之前很远的地方。
""")
    return {"chain": oc, "gap": fg, "roll": rc, "fima": fv, "eur_jpy": ej, "covenant": ct}


if __name__ == "__main__":
    main()
