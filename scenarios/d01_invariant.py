"""D01 demo · 复式记账就是一条不变式：每个主体 资产 = 负债 + 权益，记错一条腿引擎就拒绝。

对应讲义：lessons/week1-money-plumbing/day01.md M1
运行：uv run python -m scenarios.d01_invariant
单位：百万美元（示例数字）
"""

from tools.ledger import A, L, Ledger, UnbalancedError


def try_post(lg: Ledger, description: str, legs: list) -> None:
    try:
        lg.post(description, legs)
    except UnbalancedError as e:
        print(f"- 引擎拒绝：{e}")
        print(f"- 已回滚：商业银行资产合计仍为 {lg.entity('商业银行').total('assets'):,.0f}\n")


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    lg.add_entity("商业银行")
    lg.add_entity("企业")

    print("## 错误 1：银行放贷 100，只记了资产「贷款 +100」（单式记账）\n")
    try_post(lg, "放贷（只记一条腿）", [A("商业银行", "贷款（企业）", 100)])

    print("## 错误 2：银行记了「贷款 +100」，企业记了「存款 +100」——两边都是资产，没人记负债\n")
    try_post(lg, "放贷（忘了镜像）", [A("商业银行", "贷款（企业）", 100), A("企业", "银行存款", 100)])

    print("## 改正：每个主体各两条腿，一方的资产 = 另一方的负债\n")
    lg.step("放贷 100：银行 贷款 +100 / 存款 +100；企业 存款 +100 / 贷款 +100", [
        A("商业银行", "贷款（企业）", 100), L("商业银行", "存款（企业）", 100),
        A("企业", "银行存款", 100), L("企业", "银行贷款", 100),
    ])
    print("""## 要点
- 资产 = 负债 + 权益 不是规律，是权益的定义；所以它像代码里的不变式（invariant），任何一笔交易后都必须成立。
- 引擎按「主体」逐个校验：全局加总平衡不够，每个主体自己的表都要平衡（错误 2 就是全局看似有两条腿、每个主体却只有一条）。
- 镜像原则：银行的资产「贷款」= 企业的负债「银行贷款」；企业的资产「银行存款」= 银行的负债「存款」。
""")
    return lg


if __name__ == "__main__":
    main()
