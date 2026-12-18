"""汇率与对冲的最小计算工具（单利、单期，够用来理解账本逻辑）。

报价约定：spot / forward = 1 单位"基础货币"(base) 值多少"报价货币"(quote)。
  USDJPY = 150 → base = USD，quote = JPY
  USDCNY = 7.2 → base = USD，quote = CNY
r_quote / r_base：两种货币在期限 t（年）内的年化利率。
basis：交叉货币基差，按市场惯例加在非美元（quote）一侧；为负 = 用本币换美元更贵。
"""

from __future__ import annotations


def forward_rate(spot: float, r_quote: float, r_base: float, t: float, basis: float = 0.0) -> float:
    """抛补利率平价 (CIP)：F = S × (1 + (r_quote + basis)·t) / (1 + r_base·t)。

    直觉：银行卖给你远期美元，等于今天"借本币 → 即期换美元 → 存美元"，
    远期价格就是这套合成操作的成本，不是对未来汇率的预测。
    """
    return spot * (1 + (r_quote + basis) * t) / (1 + r_base * t)


def forward_points(spot: float, forward: float, pip: float = 1.0) -> float:
    """远期点 = (F − S) / pip。USDJPY 常用 pip=0.01，USDCNY 常用 0.0001。"""
    return (forward - spot) / pip


def hedge_cost(spot: float, forward: float, t: float) -> float:
    """非美投资者持有美元资产、卖出美元远期做对冲的年化成本（正数 = 成本）。

    ≈ r_usd − r_本币 − basis。基差越负，成本越高。
    """
    return (spot - forward) / spot / t


def hedged_yield(base_asset_yield: float, spot: float, forward: float, t: float) -> float:
    """以本币计的对冲后年化收益：今天按 S 换成美元投资，到期按 F 换回。"""
    return ((1 + base_asset_yield * t) * forward / spot - 1) / t


def implied_basis(spot: float, forward: float, r_quote: float, r_base: float, t: float) -> float:
    """由市场远期价反推交叉货币基差（CIP 偏离）。"""
    return ((forward / spot) * (1 + r_base * t) - 1) / t - r_quote


def carry_trade_pnl(funding_notional: float, r_fund: float, r_invest: float,
                    spot_open: float, spot_close: float, t: float) -> float:
    """套息交易损益（以融资货币计）。

    借 funding_notional 的低息货币（如日元）→ 按 spot_open 换成高息货币（如美元）
    → 按 r_invest 投资 t 年 → 按 spot_close 换回 → 归还本息。
    spot 报价为 1 单位投资货币值多少融资货币（USDJPY）。
    """
    invested = funding_notional / spot_open * (1 + r_invest * t)
    proceeds = invested * spot_close
    repay = funding_notional * (1 + r_fund * t)
    return proceeds - repay


def breakeven_spot(spot_open: float, r_fund: float, r_invest: float, t: float) -> float:
    """套息交易盈亏平衡的期末汇率：融资货币升值超过这个点就亏。"""
    return spot_open * (1 + r_fund * t) / (1 + r_invest * t)
