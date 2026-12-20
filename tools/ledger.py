"""多主体复式记账：每记一笔交易，更新所有相关主体的资产负债表，并自动校验平衡。

核心规则（会计视角看货币银行学）：
  1. 每个主体：资产 = 负债 + 权益（按该主体的记账本位币折算）。
  2. 一笔交易至少影响两个科目；跨主体交易里，一方的资产往往就是另一方的负债。
  3. 表外项目（远期、FX swap 的远端、期货名义本金）单独列示，不参与平衡校验——
     BIS 所说的"隐藏的美元债务"就藏在这里。
  4. 汇率变动时，外币科目按新汇率重估，差额记入权益"汇兑损益"。

用法：
    lg = Ledger(rates={"USD": 1.0, "JPY": 1 / 150})
    lg.add_entity("日资银行", base="JPY")
    lg.step("借日元买美债", [A("日资银行", "美债", 100, "USD"),
                            L("日资银行", "日元借款", 15_000, "JPY")])
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from itertools import zip_longest

SIDES = ("assets", "liabilities", "equity", "off")
SIDE_LABELS = {"assets": "资产", "liabilities": "负债", "equity": "权益", "off": "表外"}
FX_REVAL_ACCOUNT = "汇兑损益"


class UnbalancedError(ValueError):
    """过账后某个主体的 资产 ≠ 负债 + 权益。"""


@dataclass(frozen=True)
class Leg:
    entity: str
    side: str
    account: str
    amount: float  # 正数 = 该科目增加，负数 = 减少
    ccy: str | None = None  # None = 使用主体的记账本位币

    def __post_init__(self) -> None:
        if self.side not in SIDES:
            raise ValueError(f"未知的 side: {self.side}")


def A(entity: str, account: str, amount: float, ccy: str | None = None) -> Leg:
    """资产增加（amount 为负则减少）。"""
    return Leg(entity, "assets", account, amount, ccy)


def L(entity: str, account: str, amount: float, ccy: str | None = None) -> Leg:
    """负债增加（amount 为负则减少）。"""
    return Leg(entity, "liabilities", account, amount, ccy)


def E(entity: str, account: str, amount: float, ccy: str | None = None) -> Leg:
    """权益增加（收入/收益为正，费用/损失为负）。"""
    return Leg(entity, "equity", account, amount, ccy)


def OFF(entity: str, account: str, amount: float, ccy: str | None = None) -> Leg:
    """表外项目（只记名义本金，不参与平衡校验）。"""
    return Leg(entity, "off", account, amount, ccy)


@dataclass
class Entity:
    name: str
    base: str
    rates: dict[str, float] = field(repr=False)
    items: dict[str, dict[tuple[str, str], float]] = field(
        default_factory=lambda: {side: {} for side in SIDES}
    )

    def to_base(self, amount: float, ccy: str) -> float:
        try:
            return amount * self.rates[ccy] / self.rates[self.base]
        except KeyError as e:
            raise KeyError(f"缺少汇率: {e.args[0]}（请在 Ledger(rates=...) 中提供）") from None

    def get(self, side: str, account: str, ccy: str | None = None) -> float:
        return self.items[side].get((account, ccy or self.base), 0.0)

    def total(self, side: str) -> float:
        """某一侧合计，折算为记账本位币。"""
        return sum(self.to_base(amt, ccy) for (_, ccy), amt in self.items[side].items())

    def imbalance(self) -> float:
        return self.total("assets") - self.total("liabilities") - self.total("equity")

    def _apply(self, side: str, account: str, amount: float, ccy: str) -> None:
        key = (account, ccy)
        new = self.items[side].get(key, 0.0) + amount
        if abs(new) < 1e-9:
            self.items[side].pop(key, None)
        else:
            self.items[side][key] = new


@dataclass
class Transaction:
    n: int
    description: str
    legs: list[Leg]


class Ledger:
    def __init__(self, rates: dict[str, float] | None = None, tolerance: float = 1e-6):
        # rates: 1 单位货币值多少美元，例如 {"USD": 1.0, "JPY": 1/150}
        self.rates: dict[str, float] = dict(rates or {"USD": 1.0})
        self.tolerance = tolerance
        self.entities: dict[str, Entity] = {}
        self.history: list[Transaction] = []

    # ---- 主体 ----
    def add_entity(self, name: str, base: str = "USD") -> Entity:
        if name in self.entities:
            raise ValueError(f"主体已存在: {name}")
        if base not in self.rates:
            raise KeyError(f"缺少记账本位币的汇率: {base}")
        ent = Entity(name=name, base=base, rates=self.rates)
        self.entities[name] = ent
        return ent

    def entity(self, name: str) -> Entity:
        try:
            return self.entities[name]
        except KeyError:
            raise KeyError(f"未知主体: {name}") from None

    def account_total(self, side: str, keyword: str, entities: list[str] | None = None) -> float:
        """按科目名关键词汇总某一侧的余额（折算为美元），例如所有银行资产端的「准备金」。

        entities 为 None 时汇总全部主体。用于观察体系总量（准备金总量、存款总量等）。
        """
        if side not in SIDES:
            raise ValueError(f"未知的 side: {side}")
        names = entities if entities is not None else list(self.entities)
        total = 0.0
        for name in names:
            ent = self.entity(name)
            for (account, ccy), amount in ent.items[side].items():
                if keyword in account:
                    total += amount * self.rates[ccy]
        return total

    def is_balanced(self, name: str) -> bool:
        ent = self.entity(name)
        scale = max(1.0, ent.total("assets"))
        return abs(ent.imbalance()) <= self.tolerance * scale

    # ---- 过账 ----
    def post(self, description: str, legs: list[Leg]) -> Transaction:
        touched = {leg.entity for leg in legs}
        for name in touched:
            self.entity(name)  # 未知主体直接 KeyError，不做任何修改
        snapshot = {name: copy.deepcopy(self.entities[name].items) for name in touched}
        for leg in legs:
            ent = self.entities[leg.entity]
            ccy = leg.ccy or ent.base
            ent.to_base(0.0, ccy)  # 校验汇率存在
            ent._apply(leg.side, leg.account, leg.amount, ccy)
        bad = [name for name in sorted(touched) if not self.is_balanced(name)]
        if bad:
            for name, items in snapshot.items():
                self.entities[name].items = items
            # 报告本笔分录在各主体本位币下的净差额（资产变动 − 负债变动 − 权益变动）
            details = ", ".join(
                f"{n} 差额 {self._leg_imbalance(n, legs):,.4f} {self.entities[n].base}" for n in bad
            )
            raise UnbalancedError(f"「{description}」不平衡 → {details}")
        tx = Transaction(len(self.history) + 1, description, list(legs))
        self.history.append(tx)
        return tx

    def _leg_imbalance(self, name: str, legs: list[Leg]) -> float:
        ent = self.entities[name]
        sign = {"assets": 1, "liabilities": -1, "equity": -1, "off": 0}
        return sum(
            sign[leg.side] * ent.to_base(leg.amount, leg.ccy or ent.base)
            for leg in legs
            if leg.entity == name
        )

    def set_rate(self, ccy: str, usd_price: float, description: str | None = None) -> Transaction:
        """改汇率（1 单位 ccy 值多少美元），并把每个主体的重估差额记入权益"汇兑损益"。"""
        self.rates[ccy] = usd_price
        legs = []
        for ent in self.entities.values():
            diff = ent.imbalance()
            if abs(diff) > self.tolerance * max(1.0, ent.total("assets")):
                leg = E(ent.name, FX_REVAL_ACCOUNT, diff, ent.base)
                ent._apply(leg.side, leg.account, leg.amount, ent.base)
                legs.append(leg)
        tx = Transaction(
            len(self.history) + 1,
            description or f"汇率变动：1 {ccy} = {usd_price:.6g} USD，外币科目重估",
            legs,
        )
        self.history.append(tx)
        return tx

    # ---- 展示 ----
    def _fmt(self, ent: Entity, amount: float, ccy: str) -> str:
        s = f"{ccy} {amount:,.2f}"
        if ccy != ent.base:
            s += f"（≈ {ent.base} {ent.to_base(amount, ccy):,.2f}）"
        return s

    def render_entity(self, name: str) -> str:
        ent = self.entity(name)
        left = [(acc, self._fmt(ent, amt, ccy)) for (acc, ccy), amt in ent.items["assets"].items()]
        right = [(acc, self._fmt(ent, amt, ccy)) for (acc, ccy), amt in ent.items["liabilities"].items()]
        right += [(f"[权益] {acc}", self._fmt(ent, amt, ccy)) for (acc, ccy), amt in ent.items["equity"].items()]
        lines = [
            f"**{ent.name}**（记账本位币 {ent.base}）",
            "",
            "| 资产 | 金额 | 负债与权益 | 金额 |",
            "|---|---:|---|---:|",
        ]
        for (la, lv), (ra, rv) in zip_longest(left, right, fillvalue=("", "")):
            lines.append(f"| {la} | {lv} | {ra} | {rv} |")
        lines.append(
            f"| **合计** | **{ent.base} {ent.total('assets'):,.2f}** | **合计** | "
            f"**{ent.base} {ent.total('liabilities') + ent.total('equity'):,.2f}** |"
        )
        if ent.items["off"]:
            lines.append("")
            lines.append("表外（名义本金，不进资产负债表）：")
            for (acc, ccy), amt in ent.items["off"].items():
                lines.append(f"- {acc}：{ccy} {amt:,.2f}")
        return "\n".join(lines)

    def render_markdown(self, names: list[str] | None = None) -> str:
        return "\n\n".join(self.render_entity(n) for n in (names or list(self.entities)))

    def render_transaction(self, tx: Transaction) -> str:
        lines = [f"### 第 {tx.n} 笔：{tx.description}", ""]
        for leg in tx.legs:
            ent = self.entities[leg.entity]
            sign = "+" if leg.amount >= 0 else "−"
            lines.append(
                f"- {leg.entity} · {SIDE_LABELS[leg.side]} · {leg.account} "
                f"{sign}{leg.ccy or ent.base} {abs(leg.amount):,.2f}"
            )
        return "\n".join(lines)

    def step(self, description: str, legs: list[Leg], show: list[str] | None = None) -> Transaction:
        """过账并打印：分录 + 相关主体最新资产负债表。场景脚本用它一步步推进。"""
        tx = self.post(description, legs)
        names = show or sorted({leg.entity for leg in legs}, key=list(self.entities).index)
        print(self.render_transaction(tx) + "\n\n" + self.render_markdown(names) + "\n")
        return tx

    def fx_move(self, ccy: str, usd_price: float, description: str | None = None,
                show: list[str] | None = None) -> Transaction:
        """改汇率并打印重估结果。"""
        tx = self.set_rate(ccy, usd_price, description)
        names = show or [leg.entity for leg in tx.legs] or list(self.entities)
        print(self.render_transaction(tx) + "\n\n" + self.render_markdown(names) + "\n")
        return tx
