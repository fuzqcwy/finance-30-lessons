"""D03 进阶深挖汇总场景：用复式记账引擎验证 day03-extras/01–03 新增的全部账本数字。

对应讲义：lessons/week1-money-plumbing/day03-extras/01–03
运行：uv run python -m scenarios.d03_extras
单位：十亿美元（示例数字）。每个子场景的期初美联储状态和主文主线一致：资产 1,000 = 准备金 800 + TGA 100 + ON RRP 100。

  01 篇 · 债务上限两阶段（耗尽 TGA → 重建 TGA），对比「RRP 还有钱」与「RRP 已空」
  01 篇 · 发 100 国库券（货基用 RRP 买）vs 发 100 十年期附息债（养老金用存款买）
  02 篇 · 美联储亏损：付给银行的利息多于收到的国债利息，准备金反而增加
  02 篇 · 常设回购便利（SRF）：银行押国库券换准备金，次日归还
  03 篇 · 折扣率螺旋：价格 −1%、折扣率 2% → 5%，对冲基金被迫卖掉 79；美联储接盘
"""

from __future__ import annotations

from scenarios._tracker import replay_totals
from tools import pricing
from tools.ledger import A, E, L, Ledger

BANKS = ["商业银行"]


def _base(rrp: float = 100, names: tuple[str, ...] = ()) -> Ledger:
    """主线同款期初：美联储资产 1,000；rrp 可设为 0 模拟「缓冲垫已空」（多出来的放进准备金）。"""
    lg = Ledger(rates={"USD": 1.0})
    for n in ("美联储", "商业银行", "财政部", "货币基金", *names):
        lg.add_entity(n)
    res = 900 - rrp
    lg.post("期初", [
        A("美联储", "持有国债", 1000), L("美联储", "准备金", res), L("美联储", "财政部 TGA", 100),
        L("美联储", "逆回购 RRP", rrp),
        A("商业银行", "美联储准备金", res), L("商业银行", "货基存款", 300 + 100 - rrp),
        L("商业银行", "其他存款", 400), E("商业银行", "股本", 100),
        A("财政部", "TGA 存款", 100), L("财政部", "已发行国债", 1300), E("财政部", "累计赤字", -1200),
        A("货币基金", "银行存款", 400 - rrp), A("货币基金", "逆回购（对美联储）", rrp), L("货币基金", "基金份额", 400),
    ])
    return lg


def _bills(lg: Ledger, amt: float, source: str, label: str) -> None:
    """财政部发 amt 国库券给货基；source = 'RRP' 或 '存款'。"""
    pay = ([A("货币基金", "逆回购（对美联储）", -amt), L("美联储", "逆回购 RRP", -amt)] if source == "RRP" else
           [A("货币基金", "银行存款", -amt), L("商业银行", "货基存款", -amt),
            A("商业银行", "美联储准备金", -amt), L("美联储", "准备金", -amt)])
    lg.post(label, pay + [A("货币基金", "国库券", amt), A("财政部", "TGA 存款", amt),
                          L("财政部", "已发行国债", amt), L("美联储", "财政部 TGA", amt)])


def debt_ceiling() -> dict[str, Ledger]:
    """01 篇：碰到上限先花 TGA 90；上限提高后发 100 国库券重建。"""
    out = {}
    for name, rrp, split in [("RRP 还有 100", 100, (70, 30)), ("RRP 已空", 0, (0, 100))]:
        lg = _base(rrp)
        lg.post("① 碰到债务上限：不能净发债，花掉 TGA 90（发给居民）", [
            A("财政部", "TGA 存款", -90), E("财政部", "累计赤字", -90), L("美联储", "财政部 TGA", -90),
            L("美联储", "准备金", 90), A("商业银行", "美联储准备金", 90), L("商业银行", "其他存款", 90)])
        from_rrp, from_dep = split
        if from_rrp:
            _bills(lg, from_rrp, "RRP", f"② 上限提高，重建 TGA：{from_rrp} 由货基撤出 RRP 认购")
        _bills(lg, from_dep, "存款", f"③ 重建 TGA：{from_dep} 由货基用银行存款认购")
        out[name] = lg
    return out


def bills_vs_coupons() -> dict[str, Ledger]:
    """01 篇：同样发 100，国库券（货基用 RRP 买）vs 十年期附息债（养老金用银行存款买）。"""
    bills = _base()
    _bills(bills, 100, "RRP", "发 100 国库券：货基撤出 RRP 认购")
    coupons = _base(names=("养老金",))
    coupons.post("养老金在银行有 100 存款（从「其他存款」里单列出来）", [
        L("商业银行", "其他存款", -100), L("商业银行", "养老金存款", 100),
        A("养老金", "银行存款", 100), E("养老金", "净资产", 100)])
    coupons.post("发 100 十年期附息债：养老金用银行存款认购", [
        A("养老金", "银行存款", -100), A("养老金", "十年期国债", 100),
        L("商业银行", "养老金存款", -100), A("商业银行", "美联储准备金", -100), L("美联储", "准备金", -100),
        A("财政部", "TGA 存款", 100), L("财政部", "已发行国债", 100), L("美联储", "财政部 TGA", 100)])
    return {"国库券（货基·RRP）": bills, "十年期附息债（养老金·存款）": coupons}


def dv01(years: float) -> float:
    """面值 100、票息 4%、收益率 4% 的国债，利率每变 1bp 价格变多少（修正久期 × 100 × 0.0001）。"""
    if years < 1:  # 3 个月国库券：贴现工具，修正久期 ≈ 期限
        return 100 * years / (1 + 0.04 * years) * 0.0001
    return 100 * pricing.modified_duration(100, 0.04, 0.04, int(years)) * 0.0001


FED_YIELD, IORB, RRP_RATE = 0.030, 0.044, 0.0425


def fed_loss() -> Ledger:
    """02 篇：美联储持有收益率 3% 的国债，却要付 4.4% 的准备金利息和 4.25% 的 RRP 利息（示例利率，一年）。"""
    lg = _base()
    inc, ior, rrp_int = 1000 * FED_YIELD, 800 * IORB, 100 * RRP_RATE
    lg.post("一年利息结算：财政部付国债利息，美联储付准备金和 RRP 利息，差额记为递延资产（负权益）", [
        A("财政部", "TGA 存款", -inc), E("财政部", "利息支出", -inc), L("美联储", "财政部 TGA", -inc),
        L("美联储", "准备金", ior), A("商业银行", "美联储准备金", ior), E("商业银行", "准备金利息收入", ior),
        L("美联储", "逆回购 RRP", rrp_int), A("货币基金", "逆回购（对美联储）", rrp_int),
        L("货币基金", "基金份额", rrp_int),
        E("美联储", "运营亏损（递延资产）", inc - ior - rrp_int),
    ])
    return lg


def srf() -> Ledger:
    """02 篇：银行把 50 国库券押给美联储常设回购便利（SRF）换准备金，次日归还。"""
    lg = _base()
    lg.post("银行期初另持 50 国库券", [A("商业银行", "国库券", 50), E("商业银行", "股本", 50)])
    def legs(amt: float) -> list:
        return [A("美联储", "回购借出（SRF）", amt), L("美联储", "准备金", amt),
                A("商业银行", "美联储准备金", amt), L("商业银行", "回购借款（美联储 SRF）", amt)]
    lg.post("① 季末回购利率飙升，银行押 50 国库券给 SRF", legs(50))
    lg.post("② 次日归还 SRF", legs(-50))
    return lg


def required_sale(holdings: float, repo: float, haircut: float) -> float:
    """借钱方必须卖掉多少债，才能让剩下的仓位满足折扣率：repo − x ≤ (1 − h)(holdings − x)。"""
    return max(0.0, (repo - (1 - haircut) * holdings) / haircut)


def haircut_spiral() -> Ledger:
    """03 篇：2 净值 + 98 回购撑起 100 国债；价格 −1% 且折扣率 2% → 5%，被迫卖 79，美联储接盘。"""
    lg = Ledger(rates={"USD": 1.0})
    for n in ("美联储", "商业银行", "对冲基金", "货币基金"):
        lg.add_entity(n)
    lg.post("期初", [
        A("对冲基金", "国债", 100), L("对冲基金", "回购借款（货基）", 98), E("对冲基金", "净值", 2),
        A("货币基金", "回购借出（对冲基金）", 98), A("货币基金", "银行存款", 52), L("货币基金", "基金份额", 150),
        A("商业银行", "美联储准备金", 52), L("商业银行", "货基存款", 52),
        A("美联储", "持有国债", 52), L("美联储", "准备金", 52),
    ])
    lg.post("① 国债价格 −1%", [A("对冲基金", "国债", -1), E("对冲基金", "公允价值损失", -1)])
    x = required_sale(99, 98, 0.05)
    lg.post(f"② 折扣率 2% → 5%：卖 {x:.0f} 国债（美联储经交易商接盘），所得还回购", [
        A("对冲基金", "国债", -x), L("对冲基金", "回购借款（货基）", -x),
        A("美联储", "持有国债", x), L("美联储", "准备金", x),
        A("商业银行", "美联储准备金", x), L("商业银行", "货基存款", x),
        A("货币基金", "回购借出（对冲基金）", -x), A("货币基金", "银行存款", x),
    ])
    return lg


def all_ledgers() -> dict[str, Ledger]:
    out: dict[str, Ledger] = {}
    out |= {f"债务上限·{k}": v for k, v in debt_ceiling().items()}
    out |= bills_vs_coupons()
    out["美联储亏损"] = fed_loss()
    out["SRF"] = srf()
    out["折扣率螺旋"] = haircut_spiral()
    return out


def _table(lg: Ledger, banks: list[str] = BANKS) -> None:
    print("| 笔 | 准备金 | TGA | ON RRP | 美联储资产 | 美联储权益 |\n|---|---:|---:|---:|---:|---:|")
    for r in replay_totals(lg, banks):
        print(f"| {r['笔']} | {r['准备金总量']:,.2f} | {r['TGA']:,.2f} | {r['ON RRP']:,.2f} | "
              f"{r['美联储资产']:,.2f} | {r['美联储权益']:,.2f} |")
    print()


def main() -> dict[str, Ledger]:
    ledgers = all_ledgers()
    for name in ["债务上限·RRP 还有 100", "债务上限·RRP 已空", "国库券（货基·RRP）", "十年期附息债（养老金·存款）",
                 "美联储亏损", "SRF", "折扣率螺旋"]:
        print(f"### {name}\n")
        _table(ledgers[name])
    print(f"DV01（面值 100，每 1bp）：3 个月国库券 {dv01(0.25):.4f} · 10 年期附息债 {dv01(10):.4f}\n")
    print("| 价格 −1% 后的折扣率 | 必须卖掉的国债（持仓 99、回购 98） |\n|---|---:|")
    for h in (0.02, 0.03, 0.05, 0.10):
        print(f"| {h:.0%} | {required_sale(99, 98, h):,.2f} |")
    hf = ledgers["折扣率螺旋"].entity("对冲基金")
    print(f"""
## 要点
- 债务上限：先花 TGA，准备金上升；重建时 RRP 有钱则准备金只少 30，RRP 已空则少 100。
- 同样发 100：国库券多由货基用 RRP 认购（准备金不动），附息债多由养老金等用存款认购（准备金 −100），
  而且附息债给市场多塞了约 {dv01(10) / dv01(0.25):.0f} 倍的利率风险（DV01）。
- 美联储亏损时，付出去的利息变成银行准备金：准备金反而增加，美联储权益为负（递延资产）。
- SRF 只在需要的那一晚增加准备金，次日归还，资产负债表恢复原状。
- 50 倍杠杆下，价格只跌 1%，折扣率不变也要卖掉一半；折扣率升到 5% 要卖 79。剩余仓位 {hf.get('assets', '国债'):.0f}、
  回购 {hf.get('liabilities', '回购借款（货基）'):.0f}、净值 {hf.total('equity'):.0f}。只有美联储这个买家能接住这种规模的抛售。
""")
    return ledgers


if __name__ == "__main__":
    main()
