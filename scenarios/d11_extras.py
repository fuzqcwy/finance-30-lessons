"""D11 进阶：现货 ETF 的买入和申购各动了谁的表。

对应讲义：lessons/week2-asset-pricing/day11-extras/02
运行：uv run python -m scenarios.d11_extras
全部是示例数字，单位：百万美元。假设申购用现金完成，忽略手续费和买卖价差。
"""

from tools.ledger import A, E, Ledger


def build() -> Ledger:
    lg = Ledger()
    for n in ("投资者", "做市商", "ETF 信托", "老持币人"):
        lg.add_entity(n)
    lg.post("期初", [A("投资者", "现金", 100), E("投资者", "净资产", 100),
                   A("做市商", "现金", 100), A("做市商", "ETF 份额", 20), E("做市商", "净资产", 120),
                   A("ETF 信托", "BTC", 500), E("ETF 信托", "基金份额", 500),
                   A("老持币人", "BTC", 1000), E("老持币人", "净资产", 1000)])
    return lg


STEPS = [
    ("① 投资者在交易所买 20 的份额，卖方是做市商", [A("投资者", "现金", -20), A("投资者", "ETF 份额", 20),
                                      A("做市商", "现金", 20), A("做市商", "ETF 份额", -20)]),
    ("② 份额不够卖了，做市商用 50 现金申购新份额", [A("做市商", "现金", -50), A("做市商", "ETF 份额", 50),
                                     A("ETF 信托", "现金", 50), E("ETF 信托", "基金份额", 50)]),
    ("③ 信托拿 50 去买 BTC", [A("ETF 信托", "现金", -50), A("ETF 信托", "BTC", 50),
                          A("老持币人", "BTC", -50), A("老持币人", "现金", 50)]),
]


def run() -> tuple[Ledger, list[float]]:
    """返回账本，和每一步之后信托持有的 BTC。"""
    lg, held = build(), []
    for name, legs in STEPS:
        lg.post(name, legs)
        held.append(lg.entity("ETF 信托").get("assets", "BTC"))
    return lg, held


def main() -> None:
    lg = build()
    print("## 期初\n\n" + lg.render_markdown())
    for name, legs in STEPS:
        lg.step(name, legs)


if __name__ == "__main__":
    main()
