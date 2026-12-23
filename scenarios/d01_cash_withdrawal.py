"""D01 M1 / M6：从 ATM 取现，准备金到底是哪一刻减少的？（两步拆解）

运行：uv run python -m scenarios.d01_cash_withdrawal
单位：美元，全部为示例数字。

结论：
  第 1 步（取现）只动 Chase 金库里的现钞，美联储的账本一行都没变。
  第 2 步（Chase 向美联储补钞）才用准备金换现钞，准备金总量在这一步减少。
"""

from scenarios._tracker import render_totals
from tools.ledger import A, E, L, Ledger


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    for name in ["美联储", "Chase", "你"]:
        lg.add_entity(name)

    lg.post("期初：Chase 有 1,000 准备金和 200 库存现金", [
        A("美联储", "持有国债", 1_200), L("美联储", "准备金（Chase）", 1_000), L("美联储", "流通中现钞", 200),
        A("Chase", "美联储准备金", 1_000), A("Chase", "库存现金", 200),
        L("Chase", "存款（你）", 1_000), E("Chase", "股本", 200),
        A("你", "银行存款", 1_000), E("你", "净资产", 1_000),
    ])
    lg.step("① 你从 ATM 取现 100：Chase 的库存现金和存款同减，准备金没动", [
        A("你", "银行存款", -100), A("你", "现钞", 100),
        L("Chase", "存款（你）", -100), A("Chase", "库存现金", -100),
    ], show=["你", "Chase"])
    lg.step("② Chase 向美联储补 100 现钞：准备金换成库存现金", [
        A("Chase", "美联储准备金", -100), A("Chase", "库存现金", 100),
        L("美联储", "准备金（Chase）", -100), L("美联储", "流通中现钞", 100),
    ], show=["Chase", "美联储"])

    print("""## 要点
- ① 之后存款少了 100，准备金仍是 1,000：现钞只是从 Chase 的金库走到你口袋。
- ② 之后准备金才变成 900：美联储负债端从「准备金」换成「流通中现钞」。
- d01_contrasts 第 ⑦ 笔把这两步合成了一步，长期看结果相同。
""")
    print(render_totals(lg, banks=["Chase"]))
    return lg


if __name__ == "__main__":
    main()
