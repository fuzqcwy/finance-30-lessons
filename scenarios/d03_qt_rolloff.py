"""D03 M3 · QT（缩表）在会计上做了什么：到期不续 → 财政部用 TGA 还钱 → 再发新债补回 TGA。

对应讲义：lessons/week1-money-plumbing/day03.md M3
运行：uv run python -m scenarios.d03_qt_rolloff
单位：十亿美元（示例数字）

美联储持有的 100 国债到期，不再续买（QT 的真实做法：到期不续，而不是在市场上卖）。
两个平行宇宙只在第 ② 笔不同：补回 TGA 的新国库券，是货基用银行存款买，还是货基撤出 ON RRP 买。
"""

from scenarios._tracker import render_totals, replay_totals
from tools.ledger import A, E, L, Ledger

AMT = 100


def run(source: str) -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    for n in ["美联储", "商业银行", "财政部", "货币基金"]:
        lg.add_entity(n)
    lg.post("期初", [
        A("美联储", "持有国债", 1000), L("美联储", "准备金", 800), L("美联储", "财政部 TGA", 100),
        L("美联储", "逆回购 RRP", 100),
        A("商业银行", "美联储准备金", 800), L("商业银行", "货基存款", 300), L("商业银行", "其他存款", 400),
        E("商业银行", "股本", 100),
        A("财政部", "TGA 存款", 100), L("财政部", "已发行国债", 1300), E("财政部", "累计赤字", -1200),
        A("货币基金", "银行存款", 300), A("货币基金", "逆回购（对美联储）", 100), L("货币基金", "基金份额", 400),
    ])
    lg.post("① 美联储持有的国债到期不续：财政部用 TGA 还本", [
        A("美联储", "持有国债", -AMT), L("美联储", "财政部 TGA", -AMT),
        A("财政部", "TGA 存款", -AMT), L("财政部", "已发行国债", -AMT),
    ])
    pay = ([A("货币基金", "银行存款", -AMT), L("商业银行", "货基存款", -AMT),
            A("商业银行", "美联储准备金", -AMT), L("美联储", "准备金", -AMT)]
           if source == "存款" else
           [A("货币基金", "逆回购（对美联储）", -AMT), L("美联储", "逆回购 RRP", -AMT)])
    lg.post(f"② 财政部发新国库券补回 TGA（货基用{source}买）", pay + [
        A("货币基金", "国库券", AMT),
        A("财政部", "TGA 存款", AMT), L("财政部", "已发行国债", AMT), L("美联储", "财政部 TGA", AMT),
    ])
    return lg


def main() -> dict[str, Ledger]:
    out = {"存款": run("存款"), "RRP": run("RRP")}
    for source, lg in out.items():
        print(f"### 宇宙：新债由货基用{source}购买\n")
        print(render_totals(lg, banks=["商业银行"]))
    r_dep = replay_totals(out["存款"], ["商业银行"])
    r_rrp = replay_totals(out["RRP"], ["商业银行"])
    print(f"""## 要点
- 第 ① 笔：美联储资产 −{AMT}，但准备金不动（{r_dep[1]['准备金总量']:,.0f}）——是 TGA 先替准备金挨了这一刀。
- 第 ② 笔补回 TGA 时才分岔：货基用存款买 → 准备金 {r_dep[2]['准备金总量']:,.0f}；用 RRP 买 → 准备金 {r_rrp[2]['准备金总量']:,.0f}、RRP {r_rrp[2]['ON RRP']:,.0f}。
- 所以「QT 抽走准备金」只在 RRP 这块缓冲垫用完之后才成立。2023–24 年 RRP 有 2 万亿美元可抽，准备金几乎没降。
- QT 不是美联储把国债卖给市场，而是到期不续；对准备金的冲击要等财政部再融资时才落地。
""")
    return out


if __name__ == "__main__":
    main()
