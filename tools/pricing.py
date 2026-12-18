"""第 2 周资产定价、债券久期、预期差与宏观状态评分工具。

用法示例：
  uv run python -m tools.pricing bond --coupon 0.04 --ytm 0.04 --years 2,10,30 --shock-bps 100
  uv run python -m tools.pricing dcf --base-rate 0.08 --shock-bps 100
  uv run python -m tools.pricing surprise --actual 2.1 --consensus 2.0 --whisper 2.3
  uv run python -m tools.pricing corr --csv-a data/cache/yf__GSPC.csv --csv-b data/cache/yf_GC_F.csv --window 60
  uv run python -m tools.pricing regime --growth 1 --inflation 0 --liquidity 1 --rates -1
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from tools import data as data_tool


def bond_price(face: float, coupon_rate: float, ytm: float, years: int, freq: int = 2) -> float:
    """固定息票债券现值（标准复利贴现）。"""
    if face <= 0 or years <= 0 or freq <= 0:
        raise ValueError("face, years, freq 必须为正数")
    n = years * freq
    r = ytm / freq
    c = face * coupon_rate / freq
    if abs(r) < 1e-12:
        return c * n + face
    pv_coupons = c * (1.0 - (1.0 + r) ** (-n)) / r
    pv_face = face * (1.0 + r) ** (-n)
    return float(pv_coupons + pv_face)


def macaulay_duration(face: float, coupon_rate: float, ytm: float, years: int, freq: int = 2) -> float:
    """麦考利久期（Macaulay Duration，年）：现金流现值加权平均回收年限。"""
    price = bond_price(face, coupon_rate, ytm, years, freq)
    n = years * freq
    r = ytm / freq
    c = face * coupon_rate / freq
    weighted = 0.0
    for k in range(1, n + 1):
        cf = c + (face if k == n else 0.0)
        t = k / freq
        weighted += t * cf / ((1.0 + r) ** k)
    return float(weighted / price)


def modified_duration(face: float, coupon_rate: float, ytm: float, years: int, freq: int = 2) -> float:
    """修正久期（Modified Duration）：收益率每上升 1% 时债券价格的近似下跌百分比。"""
    mac = macaulay_duration(face, coupon_rate, ytm, years, freq)
    return float(mac / (1.0 + ytm / freq))


def bond_shock_table(
    face: float,
    coupon_rate: float,
    ytm: float,
    years_list: list[int],
    shock_bps: float = 100.0,
    freq: int = 2,
) -> pd.DataFrame:
    """对比不同期限债券在收益率上下冲击（±shock_bps）时的价格变动。"""
    dy = shock_bps / 10_000.0
    rows = []
    for y in years_list:
        p0 = bond_price(face, coupon_rate, ytm, y, freq)
        p_up = bond_price(face, coupon_rate, ytm + dy, y, freq)
        p_dn = bond_price(face, coupon_rate, max(0.0, ytm - dy), y, freq)
        mod_d = modified_duration(face, coupon_rate, ytm, y, freq)
        rows.append({
            "years": y,
            "price_base": p0,
            "mod_duration": mod_d,
            "price_up": p_up,
            "pct_change_up": (p_up - p0) / p0,
            "price_down": p_dn,
            "pct_change_down": (p_dn - p0) / p0,
        })
    return pd.DataFrame(rows)


def dcf_value(cash_flows: list[float], discount_rate: float, terminal_growth: float = 0.0) -> float:
    """离散现金流贴现估值（可选永续终值增长率）。"""
    if discount_rate <= terminal_growth and terminal_growth > 0:
        raise ValueError("discount_rate 必须大于 terminal_growth")
    pv = sum(cf / ((1.0 + discount_rate) ** (t + 1)) for t, cf in enumerate(cash_flows))
    if terminal_growth > 0 and cash_flows:
        tv = cash_flows[-1] * (1.0 + terminal_growth) / (discount_rate - terminal_growth)
        pv += tv / ((1.0 + discount_rate) ** len(cash_flows))
    return float(pv)


def dcf_rate_sensitivity(
    cash_flows: list[float],
    base_rate: float,
    shocks_bps: list[float] | None = None,
    terminal_growth: float = 0.0,
) -> pd.DataFrame:
    """计算给定现金流结构在不同贴现率冲击下的估值变动。"""
    shocks = shocks_bps if shocks_bps is not None else [-100.0, -50.0, 0.0, 50.0, 100.0, 200.0]
    base_val = dcf_value(cash_flows, base_rate, terminal_growth)
    rows = []
    for sb in shocks:
        r = base_rate + sb / 10_000.0
        val = dcf_value(cash_flows, r, terminal_growth)
        rows.append({
            "shock_bps": sb,
            "discount_rate": r,
            "value": val,
            "pct_change": (val - base_val) / base_val,
        })
    return pd.DataFrame(rows)


def equity_return_decomposition(
    eps_growth: float,
    pe_start: float,
    pe_end: float,
    dividend_yield: float = 0.0,
) -> dict[str, float]:
    """拆解股票/指数总回报 = EPS 增长 × 估值倍数变化 + 股息率。"""
    if pe_start <= 0 or pe_end <= 0:
        raise ValueError("pe_start 和 pe_end 必须为正数")
    mult_chg = pe_end / pe_start - 1.0
    price_ret = (1.0 + eps_growth) * (1.0 + mult_chg) - 1.0
    total_ret = price_ret + dividend_yield
    return {
        "eps_growth": eps_growth,
        "multiple_change": mult_chg,
        "interaction": eps_growth * mult_chg,
        "price_return": price_ret,
        "dividend_yield": dividend_yield,
        "total_return": total_ret,
    }


def expectation_surprise(
    actual: float,
    consensus: float,
    whisper: float | None = None,
    std: float | None = None,
) -> dict[str, float | str]:
    """衡量市场预期差（Expectations vs. Reality / Priced-in）。"""
    vs_cons = actual - consensus
    vs_whisp = (actual - whisper) if whisper is not None else vs_cons
    z = (vs_cons / std) if (std is not None and std > 0) else float("nan")

    if whisper is not None and vs_cons > 0 and vs_whisp < 0:
        regime = "名义利好但低于抢跑预期（Priced-in 兑现，易出现 Buy the rumor, sell the news）"
    elif whisper is not None and vs_cons < 0 and vs_whisp > 0:
        regime = "名义利空但好于悲观定价（利空出尽，易出现空头回补反弹）"
    elif vs_whisp > 0:
        regime = "全面超预期（上修定价锚）"
    elif vs_whisp < 0:
        regime = "全面不及预期（下修定价锚）"
    else:
        regime = "完全符合预期（波动率回落，关注指引）"

    return {
        "actual": actual,
        "consensus": consensus,
        "whisper": whisper if whisper is not None else consensus,
        "vs_consensus": vs_cons,
        "vs_whisper": vs_whisp,
        "z_score": z,
        "regime": regime,
    }


def _align_series(s1: pd.Series, s2: pd.Series, use_returns: bool = True) -> pd.DataFrame:
    df = pd.concat([s1.rename("a"), s2.rename("b")], axis=1, sort=True).dropna()
    if use_returns:
        df = df.pct_change().dropna()
    return df


def rolling_correlation(
    s1: pd.Series,
    s2: pd.Series,
    window: int = 60,
    use_returns: bool = True,
) -> pd.Series:
    """计算两个时间序列的滚动相关性（默认基于日收益率）。"""
    df = _align_series(s1, s2, use_returns=use_returns)
    return df["a"].rolling(window).corr(df["b"]).rename(f"corr_{window}d")


def regime_correlation_summary(
    s1: pd.Series,
    s2: pd.Series,
    split_date: str,
    use_returns: bool = True,
) -> dict[str, float]:
    """按日期切分两段时期，对比相关性变化（例如检验 2022 年前后黄金与实际利率关系）。"""
    df = _align_series(s1, s2, use_returns=use_returns)
    ts = pd.Timestamp(split_date)
    before = df.loc[df.index < ts]
    after = df.loc[df.index >= ts]
    c_before = float(before["a"].corr(before["b"])) if len(before) >= 5 else float("nan")
    c_after = float(after["a"].corr(after["b"])) if len(after) >= 5 else float("nan")
    return {
        "before_count": int(len(before)),
        "after_count": int(len(after)),
        "before_corr": c_before,
        "after_corr": c_after,
        "shift": c_after - c_before if not (np.isnan(c_before) or np.isnan(c_after)) else float("nan"),
    }


def macro_regime_score(
    growth_signal: int,
    inflation_signal: int,
    liquidity_signal: int,
    rates_signal: int,
) -> dict[str, object]:
    """周度宏观状态评分表 v1（输出总分 -4..+4 与本周总风险预算档位）。

    每个维度取值为 -1（逆风）、0（中性）、+1（顺风）：
      - growth_signal: 增长动能（+1 扩张 / -1 衰退警报）
      - inflation_signal: 通胀压力（+1 温和回落 / -1 粘性再加速）
      - liquidity_signal: 美元净流动性（+1 准备金扩张/RRP释放/TGA下降 / -1 抽水）
      - rates_signal: 利率与汇率锚（+1 30Y美债平稳且套息无压 / -1 长端飙升或日元急升）
    """
    signals = [growth_signal, inflation_signal, liquidity_signal, rates_signal]
    if any(x not in (-1, 0, 1) for x in signals):
        raise ValueError("每个宏观维度信号必须为 -1, 0 或 1")
    total = sum(signals)
    if total >= 2:
        tier, mult = "顺风进攻档（Full Risk Budget）", 1.0
    elif total >= 0:
        tier, mult = "中性标准档（Standard Risk Budget）", 0.7
    elif total >= -2:
        tier, mult = "逆风防守档（Reduced Risk Budget）", 0.4
    else:
        tier, mult = "压力保命档（Crisis Defense）", 0.2
    return {
        "growth": growth_signal,
        "inflation": inflation_signal,
        "liquidity": liquidity_signal,
        "rates": rates_signal,
        "total_score": total,
        "tier": tier,
        "risk_budget_mult": mult,
    }


def _load_csv_series(path: Path) -> pd.Series:
    df = pd.read_csv(path, na_values=["."])
    s = pd.Series(
        pd.to_numeric(df.iloc[:, 1], errors="coerce").to_numpy(),
        index=pd.to_datetime(df.iloc[:, 0]),
        name=path.stem,
    )
    return s.dropna()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="资产定价、久期、预期差与宏观状态评分工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_bond = sub.add_parser("bond", help="债券久期与利率冲击敏感度表")
    p_bond.add_argument("--face", type=float, default=100.0)
    p_bond.add_argument("--coupon", type=float, default=0.04)
    p_bond.add_argument("--ytm", type=float, default=0.04)
    p_bond.add_argument("--years", type=str, default="2,10,30")
    p_bond.add_argument("--shock-bps", type=float, default=100.0)

    p_dcf = sub.add_parser("dcf", help="对比近期现金流（价值股）与远期现金流（成长股）贴现敏感度")
    p_dcf.add_argument("--base-rate", type=float, default=0.08)
    p_dcf.add_argument("--shock-bps", type=float, default=100.0)

    p_surp = sub.add_parser("surprise", help="预期差（Actual vs Consensus vs Whisper）分析")
    p_surp.add_argument("--actual", type=float, required=True)
    p_surp.add_argument("--consensus", type=float, required=True)
    p_surp.add_argument("--whisper", type=float, default=None)
    p_surp.add_argument("--std", type=float, default=None)

    p_corr = sub.add_parser("corr", help="双序列滚动相关性与分期对比")
    p_corr.add_argument("--csv-a", type=Path, help="序列 A 的 CSV 路径")
    p_corr.add_argument("--csv-b", type=Path, help="序列 B 的 CSV 路径")
    p_corr.add_argument("--fred-a", type=str, help="FRED 代码 A")
    p_corr.add_argument("--yf-a", type=str, help="yfinance 代码 A")
    p_corr.add_argument("--fred-b", type=str, help="FRED 代码 B")
    p_corr.add_argument("--yf-b", type=str, help="yfinance 代码 B")
    p_corr.add_argument("--window", type=int, default=60)
    p_corr.add_argument("--split", type=str, default=None, help="分期日期，如 2022-01-01")
    p_corr.add_argument("--levels", action="store_true", help="直接用原值而非收益率算相关")

    p_reg = sub.add_parser("regime", help="周度宏观状态评分表 v1")
    p_reg.add_argument("--growth", type=int, required=True, choices=[-1, 0, 1])
    p_reg.add_argument("--inflation", type=int, required=True, choices=[-1, 0, 1])
    p_reg.add_argument("--liquidity", type=int, required=True, choices=[-1, 0, 1])
    p_reg.add_argument("--rates", type=int, required=True, choices=[-1, 0, 1])

    args = parser.parse_args(argv)

    if args.cmd == "bond":
        years_list = [int(x.strip()) for x in args.years.split(",") if x.strip()]
        df = bond_shock_table(args.face, args.coupon, args.ytm, years_list, args.shock_bps)
        print(f"### 债券利率冲击表（面值 {args.face:.0f}，票息 {args.coupon:.2%}，基准 YTM {args.ytm:.2%}，冲击 ±{args.shock_bps:.0f}bp）\n")
        print("| 期限(年) | 基准价 | 修正久期 | 利率上行价 | 利率上行变动 | 利率下行价 | 利率下行变动 |")
        print("|---:|---:|---:|---:|---:|---:|---:|")
        for _, r in df.iterrows():
            print(
                f"| {int(r['years'])} | {r['price_base']:.2f} | {r['mod_duration']:.2f} | "
                f"{r['price_up']:.2f} | {r['pct_change_up']:+.2%} | "
                f"{r['price_down']:.2f} | {r['pct_change_down']:+.2%} |"
            )
        return 0

    if args.cmd == "dcf":
        near_cf = [35.0, 32.0, 28.0, 22.0, 18.0]
        far_cf = [0.0, 5.0, 15.0, 45.0, 120.0]
        shocks = [-args.shock_bps, 0.0, args.shock_bps]
        t_near = dcf_rate_sensitivity(near_cf, args.base_rate, shocks)
        t_far = dcf_rate_sensitivity(far_cf, args.base_rate, shocks)
        print(f"### 股票现金流久期敏感度对比（基准贴现率 {args.base_rate:.2%}，冲击 ±{args.shock_bps:.0f}bp）\n")
        print("| 贴现率冲击 | 近期价值型现值 | 近期价值型变动 | 远期成长型现值 | 远期成长型变动 |")
        print("|---:|---:|---:|---:|---:|")
        for i in range(len(shocks)):
            rn, rf = t_near.iloc[i], t_far.iloc[i]
            print(
                f"| {rn['shock_bps']:+.0f}bp ({rn['discount_rate']:.2%}) | "
                f"{rn['value']:.2f} | {rn['pct_change']:+.2%} | "
                f"{rf['value']:.2f} | {rf['pct_change']:+.2%} |"
            )
        return 0

    if args.cmd == "surprise":
        res = expectation_surprise(args.actual, args.consensus, args.whisper, args.std)
        print("### 市场预期差核算\n")
        print(f"- 实际值：{res['actual']:.4g} | 一致预期：{res['consensus']:.4g} | 抢跑预期：{res['whisper']:.4g}")
        print(f"- 相对一致预期：{res['vs_consensus']:+.4g} | 相对抢跑预期：{res['vs_whisper']:+.4g}")
        if not np.isnan(float(res["z_score"])):
            print(f"- 标准化冲击（Z-Score）：{res['z_score']:+.2f}")
        print(f"- 判定结论：{res['regime']}")
        return 0

    if args.cmd == "corr":
        s1 = (
            _load_csv_series(args.csv_a) if args.csv_a
            else data_tool.fred(args.fred_a) if args.fred_a
            else data_tool.yf_close(args.yf_a)
        )
        s2 = (
            _load_csv_series(args.csv_b) if args.csv_b
            else data_tool.fred(args.fred_b) if args.fred_b
            else data_tool.yf_close(args.yf_b)
        )
        use_ret = not args.levels
        rc = rolling_correlation(s1, s2, window=args.window, use_returns=use_ret).dropna()
        print(f"### {args.window} 日滚动相关性：{s1.name} vs {s2.name}\n")
        if rc.empty:
            print("重叠样本不足，无法计算滚动相关性。")
            return 1
        print(f"- 最新相关性（{rc.index[-1].strftime('%Y-%m-%d')}）：{rc.iloc[-1]:+.3f}")
        print(f"- 区间均值：{rc.mean():+.3f} | 最低：{rc.min():+.3f} | 最高：{rc.max():+.3f}")
        if args.split:
            sm = regime_correlation_summary(s1, s2, split_date=args.split, use_returns=use_ret)
            print(
                f"- 分期对比（以 {args.split} 为界）：前期 {sm['before_corr']:+.3f}（n={sm['before_count']}）→ "
                f"后期 {sm['after_corr']:+.3f}（n={sm['after_count']}），偏移 {sm['shift']:+.3f}"
            )
        return 0

    if args.cmd == "regime":
        res = macro_regime_score(args.growth, args.inflation, args.liquidity, args.rates)
        print("### 周度宏观状态评分表 v1\n")
        print(f"- 增长：{res['growth']:+d} | 通胀：{res['inflation']:+d} | 流动性：{res['liquidity']:+d} | 利率汇率：{res['rates']:+d}")
        print(f"- 宏观总分：{res['total_score']:+d} / 4")
        print(f"- 风险预算档位：{res['tier']}（单笔基准风险系数 = {res['risk_budget_mult']:.0%}）")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
