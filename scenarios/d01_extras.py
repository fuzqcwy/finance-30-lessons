"""D01 进阶深挖汇总场景：用复式记账引擎验证 day01-extras/02–04 的案例。

对应讲义：lessons/week1-money-plumbing/day01-extras/02–04
运行：uv run python -m scenarios.d01_extras
说明：所有数字均为「示例数字」，每个子场景结束后均校验 资产 = 负债 + 权益。

包含三个模块（01 篇的数字见 scenarios/d01_month.py）：
  1. 02 篇 · 跨行日终净额轧差（Netting）& 稳定币发行与合作银行受阻场景
  2. 03 篇 · 放贷后存款外流 & 纯 QE vs 财政补贴直达 & QE 之后的资产重估
  3. 04 篇 · 货基 60 存款四选一（CD / 私人回购 / 新发国库券 / ON RRP）平行宇宙对照
"""

from __future__ import annotations

from tools.ledger import A, E, L, Ledger, OFF


def netting_and_stablecoin() -> dict[str, Ledger]:
    """02 篇：跨行日终净额轧差（Netting）+ 稳定币（USDC 类）发行与问题行储备受阻（单位：百万美元）。"""
    lg_net = Ledger(rates={"USD": 1.0})
    for name in ["美联储", "Chase", "BofA"]:
        lg_net.add_entity(name)
    lg_net.post("期初：Chase 与 BofA 各有 100 准备金、100 客户存款", [
        A("美联储", "持有国债", 200), L("美联储", "准备金（Chase）", 100), L("美联储", "准备金（BofA）", 100),
        A("Chase", "美联储准备金", 100), L("Chase", "存款（客户甲）", 100),
        A("BofA", "美联储准备金", 100), L("BofA", "存款（客户乙）", 100),
    ])
    lg_net.post("日终净额轧差：甲→乙转 80、乙→甲转 50，两行间仅划转净额 30 准备金", [
        L("Chase", "存款（客户甲）", -30), A("Chase", "美联储准备金", -30),
        L("BofA", "存款（客户乙）", 30), A("BofA", "美联储准备金", 30),
        L("美联储", "准备金（Chase）", -30), L("美联储", "准备金（BofA）", 30),
    ])

    lg_usdc = Ledger(rates={"USD": 1.0})
    for name in ["美联储", "Chase", "托管大行", "问题小行", "发行方", "投资者"]:
        lg_usdc.add_entity(name)
    lg_usdc.post("期初：投资者在 Chase 存 100；发行方自有股本 8 存在托管大行", [
        A("美联储", "持有国债", 108), L("美联储", "准备金（Chase）", 100), L("美联储", "准备金（托管大行）", 8),
        A("Chase", "美联储准备金", 100), L("Chase", "存款（投资者）", 100),
        A("托管大行", "美联储准备金", 8), L("托管大行", "存款（发行方）", 8),
        A("投资者", "银行存款（Chase）", 100), E("投资者", "净资产", 100),
        A("发行方", "银行存款（托管大行）", 8), E("发行方", "股本", 8),
    ])
    lg_usdc.post("① 发行 100 稳定币：90 存托管大行、10 存问题小行（准备金总量始终 108）", [
        A("投资者", "银行存款（Chase）", -100), A("投资者", "稳定币 USDC", 100),
        A("发行方", "银行存款（托管大行）", 90), A("发行方", "银行存款（问题小行）", 10),
        L("发行方", "流通中稳定币", 100),
        A("Chase", "美联储准备金", -100), L("Chase", "存款（投资者）", -100),
        A("托管大行", "美联储准备金", 90), L("托管大行", "存款（发行方）", 90),
        A("问题小行", "美联储准备金", 10), L("问题小行", "存款（发行方）", 10),
        L("美联储", "准备金（Chase）", -100), L("美联储", "准备金（托管大行）", 90), L("美联储", "准备金（问题小行）", 10),
    ])
    lg_usdc.post("② 问题小行冻结/减值 10（无救助假设）：发行方权益 8 → −2，资产 98 < 流通稳定币 100（脱锚根源）", [
        A("发行方", "银行存款（问题小行）", -10), E("发行方", "存款减值损失", -10),
    ])
    return {"netting": lg_net, "stablecoin": lg_usdc}


def loan_outflow_and_fiscal_vs_qe() -> dict[str, Ledger]:
    """03 篇：放贷后存款外流耗尽本行准备金 + 纯 QE vs 财政发钱的净资产差异（单位：百万美元）。"""
    lg_outflow = Ledger(rates={"USD": 1.0})
    for name in ["美联储", "银行A", "银行B", "企业", "供应商"]:
        lg_outflow.add_entity(name)
    lg_outflow.post("期初：银行A 与 银行B 各持 80 准备金、80 股本", [
        A("美联储", "持有国债", 160), L("美联储", "准备金（银行A）", 80), L("美联储", "准备金（银行B）", 80),
        A("银行A", "美联储准备金", 80), E("银行A", "股本", 80),
        A("银行B", "美联储准备金", 80), E("银行B", "股本", 80),
    ])
    lg_outflow.post("① 银行A 给企业放贷 100：贷款创造存款，银行A 准备金仍是 80", [
        A("银行A", "企业贷款", 100), L("银行A", "存款（企业）", 100),
        A("企业", "银行存款（银行A）", 100), L("企业", "银行贷款", 100),
    ])
    lg_outflow.post("② 企业付 80 货款给银行B 的供应商：银行A 准备金 80 → 0，体系准备金总量仍是 160", [
        A("企业", "银行存款（银行A）", -80), E("企业", "采购成本", -80),
        A("供应商", "银行存款（银行B）", 80), E("供应商", "销售收入", 80),
        L("银行A", "存款（企业）", -80), A("银行A", "美联储准备金", -80),
        L("银行B", "存款（供应商）", 80), A("银行B", "美联储准备金", 80),
        L("美联储", "准备金（银行A）", -80), L("美联储", "准备金（银行B）", 80),
    ])

    def _base_macro() -> Ledger:
        lg = Ledger(rates={"USD": 1.0})
        for name in ["美联储", "财政部", "商业银行", "居民"]:
            lg.add_entity(name)
        lg.post("期初：财政部 TGA 100；居民持有 100 国债、净资产 100", [
            A("美联储", "持有国债", 100), L("美联储", "TGA（财政部）", 100),
            A("财政部", "TGA 账户", 100), E("财政部", "净值", 100),
            A("居民", "国债", 100), E("居民", "净资产", 100),
        ])
        return lg

    lg_qe = _base_macro()
    lg_qe.post("路径 X（纯 QE）：美联储从居民买 100 国债 → 存款 +100，居民净资产仍为 100（不变）", [
        A("美联储", "持有国债", 100), L("美联储", "准备金（商业银行）", 100),
        A("商业银行", "美联储准备金", 100), L("商业银行", "存款（居民）", 100),
        A("居民", "国债", -100), A("居民", "银行存款", 100),
    ])

    lg_fiscal = _base_macro()
    lg_fiscal.post("路径 Y（财政补贴直达）：财政部从 TGA 发 100 支票给居民 → 存款 +100 且居民净资产 100 → 200", [
        A("财政部", "TGA 账户", -100), E("财政部", "财政支出", -100),
        L("美联储", "TGA（财政部）", -100), L("美联储", "准备金（商业银行）", 100),
        A("商业银行", "美联储准备金", 100), L("商业银行", "存款（居民）", 100),
        A("居民", "银行存款", 100), E("居民", "补贴收入", 100),
    ])
    return {"outflow": lg_outflow, "qe_only": lg_qe, "fiscal_direct": lg_fiscal}


def qe_then_revaluation() -> Ledger:
    """03 篇 / day01 M4：QE 那一笔不改变养老金的权益；之后剩余债券涨价才会（单位：百万美元）。"""
    lg = Ledger(rates={"USD": 1.0})
    for name in ["美联储", "银行", "养老金"]:
        lg.add_entity(name)
    lg.post("期初：养老金持有 200 国债", [A("养老金", "国债", 200), E("养老金", "净资产", 200)])
    lg.post("① 美联储从养老金买 100 国债：国债换存款，权益不变", [
        A("美联储", "持有国债", 100), L("美联储", "准备金（银行）", 100),
        A("银行", "美联储准备金", 100), L("银行", "存款（养老金）", 100),
        A("养老金", "国债", -100), A("养老金", "银行存款", 100),
    ])
    lg.post("② 假设买盘让剩余 100 国债涨价 5%：重估让权益 +5", [
        A("养老金", "国债", 5), E("养老金", "未实现盈亏", 5),
    ])
    return lg


def equity_after(lg: Ledger, entity: str) -> list[float]:
    """逐笔回放，返回某主体每笔之后的权益。"""
    replay, out = Ledger(rates=dict(lg.rates)), []
    for name in lg.entities:
        replay.add_entity(name)
    for tx in lg.history:
        replay.post(tx.description, tx.legs)
        out.append(replay.entity(entity).total("equity"))
    return out


def mmf_four_destinations() -> dict[str, Ledger]:
    """04 篇：货基把 60 银行存款投向 4 个去向的平行宇宙对照（单位：百万美元）。"""

    def _start() -> Ledger:
        lg = Ledger(rates={"USD": 1.0})
        for name in ["美联储", "财政部", "商业银行", "货基", "对冲基金"]:
            lg.add_entity(name)
        lg.post("期初：准备金 150、TGA 50（美联储资产 200）；货基持有 100 银行存款", [
            A("美联储", "持有国债", 200), L("美联储", "准备金（商业银行）", 150), L("美联储", "TGA（财政部）", 50),
            A("财政部", "TGA 账户", 50), E("财政部", "净值", 50),
            A("商业银行", "美联储准备金", 150), A("商业银行", "国债", 50),
            L("商业银行", "存款（货基）", 100), E("商业银行", "股本", 100),
            A("货基", "银行存款", 100), L("货基", "基金份额", 100),
            A("对冲基金", "国债", 100), E("对冲基金", "净值", 100),
        ])
        return lg

    specs = {
        "A 买银行存单(CD)": [
            A("货基", "银行存款", -60), A("货基", "存单 CD", 60),
            L("商业银行", "存款（货基）", -60), L("商业银行", "存单 CD（货基）", 60),
        ],
        "B 私人回购借给对冲基金": [
            A("货基", "银行存款", -60), A("货基", "逆回购债权（对冲基金）", 60),
            OFF("货基", "收到国债抵押品（含 2% Haircut 需 61.2）", 61.2),
            A("对冲基金", "银行存款", 60), L("对冲基金", "回购借款（货基）", 60),
            OFF("对冲基金", "质押出国债抵押品", 61.2),
            L("商业银行", "存款（货基）", -60), L("商业银行", "存款（对冲基金）", 60),
        ],
        "C 买财政部新发国库券(进 TGA)": [
            A("货基", "银行存款", -60), A("货基", "短期国库券 T-bill", 60),
            A("商业银行", "美联储准备金", -60), L("商业银行", "存款（货基）", -60),
            L("美联储", "准备金（商业银行）", -60), L("美联储", "TGA（财政部）", 60),
            A("财政部", "TGA 账户", 60), L("财政部", "应付国库券", 60),
        ],
        "D 放进美联储 ON RRP": [
            A("货基", "银行存款", -60), A("货基", "ON RRP 债权", 60),
            A("商业银行", "美联储准备金", -60), L("商业银行", "存款（货基）", -60),
            L("美联储", "准备金（商业银行）", -60), L("美联储", "ON RRP（货基）", 60),
        ],
    }
    out: dict[str, Ledger] = {}
    for label, legs in specs.items():
        lg = _start()
        lg.post(label, legs)
        out[label] = lg
    return out


def all_ledgers() -> dict[str, Ledger]:
    """汇总所有子场景账本，供主函数打印与测试统一校验平衡。"""
    ledgers: dict[str, Ledger] = {}
    ledgers.update(netting_and_stablecoin())
    ledgers.update(loan_outflow_and_fiscal_vs_qe())
    ledgers["qe_revaluation"] = qe_then_revaluation()
    ledgers.update(mmf_four_destinations())
    return ledgers


def main() -> dict[str, Ledger]:
    n = netting_and_stablecoin()
    f = loan_outflow_and_fiscal_vs_qe()
    r = mmf_four_destinations()

    print("## 02 篇 · 净额轧差与稳定币储备受阻（示例数字，百万美元）")
    chase_r = n["netting"].entity("Chase").get("assets", "美联储准备金")
    bofa_r = n["netting"].entity("BofA").get("assets", "美联储准备金")
    issuer = n["stablecoin"].entity("发行方")
    print(f"- 日终轧差后：Chase 准备金 = {chase_r:,.0f}，BofA 准备金 = {bofa_r:,.0f}，体系总量 = {chase_r + bofa_r:,.0f}")
    print(
        f"- 稳定币问题行减值 10 后：发行方总资产 = {issuer.total('assets'):,.0f}，流通稳定币负债 = "
        f"{issuer.total('liabilities'):,.0f}，权益 = {issuer.total('equity'):,.0f}，体系准备金 = "
        f"{n['stablecoin'].account_total('assets', '准备金'):,.0f}\n"
    )

    print("## 03 篇 · 放贷外流与 QE vs 财政直达（示例数字，百万美元）")
    ba = f["outflow"].entity("银行A").get("assets", "美联储准备金")
    bb = f["outflow"].entity("银行B").get("assets", "美联储准备金")
    qe_eq = f["qe_only"].entity("居民").total("equity")
    fs_eq = f["fiscal_direct"].entity("居民").total("equity")
    print(f"- 放贷 100 且转出 80 后：银行A 准备金 = {ba:,.0f}，银行B 准备金 = {bb:,.0f}，体系准备金 = {ba + bb:,.0f}")
    print(f"- 纯 QE 买债 100：居民存款 = 100，居民净资产 = {qe_eq:,.0f}（不变）")
    print(f"- 财政补贴直达 100：居民存款 = 100，居民净资产 = {fs_eq:,.0f}（+100）")
    path = equity_after(qe_then_revaluation(), "养老金")
    print(f"- QE 之后剩余国债涨价 5%：养老金权益 {path[0]:,.0f} → {path[1]:,.0f}（成交）→ {path[2]:,.0f}（重估）\n")

    print("## 04 篇 · 货基 60 银行存款四选一对照（示例数字，百万美元）")
    print("| 货基去向 | 银行准备金 | 活期存款 | 存单 CD | TGA | ON RRP | 美联储资产 |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for label, lg in r.items():
        fed = lg.entity("美联储")
        res = lg.account_total("assets", "准备金", ["商业银行"])
        dep = lg.account_total("liabilities", "存款", ["商业银行"])
        cd = lg.account_total("liabilities", "存单", ["商业银行"])
        tga = fed.get("liabilities", "TGA（财政部）")
        rrp = fed.get("liabilities", "ON RRP（货基）")
        fa = fed.total("assets")
        print(f"| {label} | {res:,.0f} | {dep:,.0f} | {cd:,.0f} | {tga:,.0f} | {rrp:,.0f} | {fa:,.0f} |")

    return all_ledgers()


if __name__ == "__main__":
    main()
