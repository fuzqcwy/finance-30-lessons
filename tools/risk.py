"""第 3–4 周仓位计算、相关性折算缩仓、熔断校验、交易绩效与 Brier 校准工具。

用法示例：
  uv run python -m tools.risk size --account 100000 --risk-pct 0.01 --entry 500 --stop 480 --macro-mult 0.7 --existing 0.01,0.01 --corrs 0.85,0.8
  uv run python -m tools.risk breaker --daily-r -2.2 --weekly-r -3.5
  uv run python -m tools.risk stats --trades journal/trades.csv
  uv run python -m tools.risk brier --pairs 0.7:1,0.8:0,0.6:1
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def true_range(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    """真实波幅（True Range）：max(H-L, |H-prevC|, |L-prevC|)。"""
    prev_close = close.shift(1)
    tr = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return tr.rename("TR")


def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """平均真实波幅（Average True Range）。"""
    if period <= 0:
        raise ValueError("period 必须为正整数")
    return true_range(high, low, close).rolling(period).mean().rename(f"ATR_{period}")


def atr_from_close(close: pd.Series, period: int = 14) -> pd.Series:
    """仅有日度收盘价时的波动代理：|C_t - C_{t-1}| 的滚动均值。"""
    if period <= 0:
        raise ValueError("period 必须为正整数")
    return close.diff().abs().rolling(period).mean().rename(f"ATR_proxy_{period}")


def position_size(
    account: float,
    risk_pct: float,
    entry: float,
    stop: float,
    risk_budget_mult: float = 1.0,
) -> dict[str, float]:
    """固定风险百分比 + 宏观预算系数的标准仓位核算。"""
    if account <= 0:
        raise ValueError("account 必须为正数")
    if not (0.0 < risk_pct <= 1.0):
        raise ValueError("risk_pct 必须在 (0, 1] 之间")
    if not (0.0 <= risk_budget_mult <= 1.0):
        raise ValueError("risk_budget_mult 必须在 [0, 1] 之间")
    if entry <= 0 or stop <= 0:
        raise ValueError("entry 和 stop 必须为正数")
    stop_dist = abs(entry - stop)
    if stop_dist < 1e-12:
        raise ValueError("entry 与 stop 不能相同")

    risk_amount = account * risk_pct * risk_budget_mult
    units = risk_amount / stop_dist
    notional = units * entry
    return {
        "risk_amount": float(risk_amount),
        "effective_risk_pct": float(risk_pct * risk_budget_mult),
        "stop_distance": float(stop_dist),
        "stop_pct": float(stop_dist / entry),
        "units": float(units),
        "notional": float(notional),
        "leverage": float(notional / account),
    }


def r_multiple(entry: float, stop: float, exit_price: float, direction: str = "long") -> float:
    """按计划止损风险（1R）折算单笔盈亏倍数。"""
    risk_per_unit = abs(entry - stop)
    if risk_per_unit < 1e-12:
        raise ValueError("entry 与 stop 不能相同")
    if direction == "long":
        pnl = exit_price - entry
    elif direction == "short":
        pnl = entry - exit_price
    else:
        raise ValueError("direction 必须为 'long' 或 'short'")
    return float(pnl / risk_per_unit)


def effective_portfolio_risk(risks: list[float], corr_matrix: list[list[float]] | np.ndarray) -> float:
    """基于相关性矩阵核算组合等效风险：sqrt(r^T Σ r)。"""
    if not risks:
        return 0.0
    r = np.asarray(risks, dtype=float)
    cov = np.asarray(corr_matrix, dtype=float)
    if cov.shape != (len(r), len(r)):
        raise ValueError("相关性矩阵维度与仓位风险列表长度不匹配")
    val = float(r @ cov @ r)
    return math.sqrt(max(0.0, val))


def correlation_adjusted_units(
    account: float,
    risk_pct: float,
    entry: float,
    stop: float,
    existing_risks: list[float],
    corrs_with_existing: list[float],
    max_portfolio_risk_pct: float = 0.03,
    macro_mult: float = 1.0,
) -> dict[str, float]:
    """跨资产高相关性自动缩仓算法。

    1. 先用宏观风险预算系数（macro_mult）调整基准单笔风险；
    2. 按新仓位与已有持仓的正向平均相关性 ρ 计算折算系数 1 / (1 + ρ × 已有同向持仓数)；
    3. 再以组合等效风险上限（max_portfolio_risk_pct）做硬截断。

    边界：只缩新仓，不动旧仓；先开的满额，后开的被缩；相关性由调用者给，算低了就缩得少。
    三个标的、每笔 ≤1% 时等效风险最多 3%（经折算后更低），上限碰不到，所以同时返回 all_stopped_pct（直接相加）。
    """
    if len(existing_risks) != len(corrs_with_existing):
        raise ValueError("existing_risks 与 corrs_with_existing 长度必须一致")

    base = position_size(account, risk_pct, entry, stop, risk_budget_mult=macro_mult)
    pos_corrs = [max(0.0, min(1.0, c)) for c in corrs_with_existing]
    avg_pos_corr = sum(pos_corrs) / len(pos_corrs) if pos_corrs else 0.0
    corr_scale = 1.0 / (1.0 + avg_pos_corr * len(existing_risks))

    candidate_r = base["effective_risk_pct"] * corr_scale

    # 构造现有组合 + 新仓的保守相关性矩阵（已有仓位间按 avg_pos_corr 估计）
    n = len(existing_risks)
    if n > 0:
        mat = np.full((n + 1, n + 1), avg_pos_corr, dtype=float)
        np.fill_diagonal(mat, 1.0)
        for i, c in enumerate(pos_corrs):
            mat[i, n] = c
            mat[n, i] = c
        pre_risk = effective_portfolio_risk(existing_risks, mat[:n, :n])
        # 若已有风险已触顶，则新开仓归零；否则求解使总等效风险 <= max_portfolio_risk_pct 的最大允许 r_new
        if pre_risk >= max_portfolio_risk_pct - 1e-12:
            allowed_r = 0.0
        else:
            # 求解二次不等式 r_new^2 + 2 * B * r_new + (pre_risk^2 - cap^2) <= 0
            b_term = sum(existing_risks[i] * pos_corrs[i] for i in range(n))
            c_term = pre_risk ** 2 - max_portfolio_risk_pct ** 2
            disc = max(0.0, b_term ** 2 - c_term)
            max_new_r = max(0.0, -b_term + math.sqrt(disc))
            allowed_r = min(candidate_r, max_new_r)
        post_risk = effective_portfolio_risk(existing_risks + [allowed_r], mat)
    else:
        pre_risk = 0.0
        allowed_r = min(candidate_r, max_portfolio_risk_pct)
        post_risk = allowed_r

    risk_amount = account * allowed_r
    units = risk_amount / base["stop_distance"]
    notional = units * entry
    return {
        "base_risk_pct": base["effective_risk_pct"],
        "avg_pos_corr": float(avg_pos_corr),
        "corr_scale": float(corr_scale),
        "final_risk_pct": float(allowed_r),
        "risk_amount": float(risk_amount),
        "units": float(units),
        "notional": float(notional),
        "pre_effective_risk_pct": float(pre_risk),
        "post_effective_risk_pct": float(post_risk),
        "all_stopped_pct": float(sum(existing_risks) + allowed_r),
    }


def account_r(risks: list[float], r_multiples: list[float], base_risk: float = 0.01) -> float:
    """把每笔的盈亏倍数换成熔断用的统一单位：1R = 净值 × base_risk（默认 1%）。

    risks 是每笔实际占净值的风险。缩过仓的交易止损一次，亏的不是 1 个账户 R。
    """
    if len(risks) != len(r_multiples):
        raise ValueError("risks 与 r_multiples 长度必须一致")
    return float(sum(k * r for k, r in zip(risks, r_multiples)) / base_risk)


def check_circuit_breaker(
    daily_r: float,
    weekly_r: float,
    daily_limit_r: float = -2.0,
    weekly_limit_r: float = -5.0,
) -> dict[str, object]:
    """检查单日（-2R）与单周（-5R）熔断红线。这里的 R 是净值的 1%，先用 account_r 换算。"""
    reasons = []
    if daily_r <= daily_limit_r:
        reasons.append(f"单日亏损 {daily_r:.2f}R 触及红线 {daily_limit_r:.2f}R")
    if weekly_r <= weekly_limit_r:
        reasons.append(f"单周亏损 {weekly_r:.2f}R 触及红线 {weekly_limit_r:.2f}R")
    return {
        "halted": bool(reasons),
        "daily_r": daily_r,
        "weekly_r": weekly_r,
        "reason": "；".join(reasons) if reasons else "未触发熔断，允许按计划执行",
    }


def trade_stats(trades_df: pd.DataFrame) -> dict[str, float | int]:
    """根据 journal/trades.csv 口径统计绩效与纪律指标。

    盈亏只数有 r_multiple 的行；纪律数全部行，「空仓但违规」这种没有盈亏的行也算。
    followed_plan 没填的单独计数，不当成「照做了」；一行都没填时遵守率是 nan。
    """
    has = lambda col: col in trades_df.columns and not trades_df.empty  # noqa: E731
    r_vals = pd.to_numeric(trades_df["r_multiple"], errors="coerce").dropna() if has("r_multiple") else pd.Series(dtype=float)
    flags = trades_df["followed_plan"].astype(str).str.strip().str.lower() if has("followed_plan") else pd.Series(dtype=str)
    kept, broken = int(flags.isin(["yes", "true", "1", "是", "y"]).sum()), int(flags.isin(["no", "false", "0", "否", "n"]).sum())
    n = int(len(r_vals))
    wins, losses = r_vals[r_vals > 0], r_vals[r_vals <= 0]
    max_streak, cur = 0, 0
    for v in r_vals:
        cur = cur + 1 if v <= 0 else 0
        max_streak = max(max_streak, cur)
    return {
        "count": n,
        "win_rate": float(len(wins) / n) if n else 0.0,
        "avg_win_r": float(wins.mean()) if len(wins) else 0.0,
        "avg_loss_r": float(losses.mean()) if len(losses) else 0.0,
        "expectancy_r": float(r_vals.mean()) if n else 0.0,
        "total_r": float(r_vals.sum()),
        "max_consecutive_losses": max_streak,
        "violation_count": broken,
        "unfilled_count": int(len(trades_df)) - kept - broken,
        "compliance_rate": float(kept / (kept + broken)) if kept + broken else float("nan"),
    }


def brier_score(probs: list[float], outcomes: list[int]) -> float:
    """布里尔分数（Brier Score）：mean((p - o)^2)，越接近 0 校准越好。"""
    if not probs or len(probs) != len(outcomes):
        raise ValueError("probs 与 outcomes 必须非空且长度相等")
    if any(not (0.0 <= p <= 1.0) for p in probs):
        raise ValueError("概率必须在 [0, 1] 之间")
    if any(o not in (0, 1) for o in outcomes):
        raise ValueError("结果必须为 0 或 1")
    return float(sum((p - o) ** 2 for p, o in zip(probs, outcomes)) / len(probs))


def calibration_lines(pairs: list[tuple[float, int]]) -> list[str]:
    """按写下的概率分三档，看实际发生了多少。写的是「会涨」的概率，低于 50% 表示觉得会跌。"""
    out = []
    for name, lo, hi in (("40% 以下", 0.0, .4), ("40%–60%", .4, .6), ("60% 以上", .6, 1.01)):
        got = [(p, o) for p, o in pairs if (lo <= p < hi if name != "40%–60%" else lo <= p <= hi) and not (name == "60% 以上" and p <= .6)]
        if got:
            out.append(f"{name}：{len(got)} 条，平均写 {sum(p for p, _ in got) / len(got):.0%}，实际发生 {sum(o for _, o in got) / len(got):.0%}")
    return out


def _parse_floats(text: str) -> list[float]:
    if not text.strip():
        return []
    return [float(x.strip()) for x in text.split(",") if x.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="仓位核算、相关性缩仓、熔断与绩效统计工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_size = sub.add_parser("size", help="计算相关性折算后的仓位规模")
    p_size.add_argument("--account", type=float, required=True)
    p_size.add_argument("--risk-pct", type=float, default=0.01)
    p_size.add_argument("--entry", type=float, required=True)
    p_size.add_argument("--stop", type=float, required=True)
    p_size.add_argument("--macro-mult", type=float, default=1.0)
    p_size.add_argument("--existing", type=str, default="", help="已有持仓风险占比列表，如 0.01,0.01")
    p_size.add_argument("--corrs", type=str, default="", help="与已有持仓的相关性列表，如 0.85,0.8")
    p_size.add_argument("--max-port-risk", type=float, default=0.03)

    p_brk = sub.add_parser("breaker", help="检查单日/单周熔断状态")
    p_brk.add_argument("--daily-r", type=float, required=True)
    p_brk.add_argument("--weekly-r", type=float, required=True)

    p_stat = sub.add_parser("stats", help="统计 trades.csv 绩效与纪律指标")
    p_stat.add_argument("--trades", type=Path, required=True)

    p_br = sub.add_parser("brier", help="计算概率预测 Brier 分数")
    p_br.add_argument("--pairs", type=str, required=True, help="p:outcome 列表，如 0.7:1,0.3:0")

    args = parser.parse_args(argv)

    if args.cmd == "size":
        existing = _parse_floats(args.existing)
        corrs = _parse_floats(args.corrs)
        res = correlation_adjusted_units(
            account=args.account,
            risk_pct=args.risk_pct,
            entry=args.entry,
            stop=args.stop,
            existing_risks=existing,
            corrs_with_existing=corrs,
            max_portfolio_risk_pct=args.max_port_risk,
            macro_mult=args.macro_mult,
        )
        print("### 相关性折算仓位核算\n")
        print(f"- 宏观档位后基准单笔风险：{res['base_risk_pct']:.2%}")
        print(f"- 已有持仓平均正相关性：{res['avg_pos_corr']:.2f} → 相关性折算系数：{res['corr_scale']:.2f}")
        print(f"- 最终允许单笔风险：{res['final_risk_pct']:.2%}（风险金额 {res['risk_amount']:,.2f}）")
        print(f"- 建议仓位：{res['units']:,.4f} 单位（名义价值 {res['notional']:,.2f}）")
        print(f"- 组合等效总风险：{res['pre_effective_risk_pct']:.2%} → {res['post_effective_risk_pct']:.2%}（上限 {args.max_port_risk:.2%}）")
        print(f"- 坏情形，全部止损且没有跳空：直接相加亏 {res['all_stopped_pct']:.2%}")
        return 0

    if args.cmd == "breaker":
        res = check_circuit_breaker(args.daily_r, args.weekly_r)
        status = "触发熔断（禁止开新仓）" if res["halted"] else "正常（可按计划执行）"
        print(f"### 熔断校验：{status}\n- 明细：{res['reason']}")
        return 0

    if args.cmd == "stats":
        df = pd.read_csv(args.trades)
        print("### 交易绩效与纪律统计")
        groups = {"全部": df} | ({str(m): g for m, g in df.groupby("mode")} if "mode" in df.columns and df["mode"].nunique() > 1 else {})
        for name, g in groups.items():
            st = trade_stats(g)
            rate = "没有填写" if math.isnan(st["compliance_rate"]) else f"{st['compliance_rate']:.1%}"
            print(f"\n**{name}**\n")
            print(f"- 交易笔数：{st['count']} | 胜率：{st['win_rate']:.1%} | 最大连亏：{st['max_consecutive_losses']} 笔")
            print(f"- 平均盈利：{st['avg_win_r']:+.2f}R | 平均亏损：{st['avg_loss_r']:+.2f}R | 期望值：{st['expectancy_r']:+.2f}R")
            print(f"- 累计净盈亏：{st['total_r']:+.2f}R | 计划遵守率：{rate}（违规 {st['violation_count']} 次，没填 {st['unfilled_count']} 行）")
        return 0

    if args.cmd == "brier":
        probs, outcomes = [], []
        for item in args.pairs.split(","):
            p_str, o_str = item.strip().split(":")
            probs.append(float(p_str))
            outcomes.append(int(o_str))
        score = brier_score(probs, outcomes)
        print(f"### 预测校准 Brier 分数\n- 样本数：{len(probs)} | 平均 Brier 分数：{score:.4f}（0.25 为抛硬币基准，越低越好）")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
