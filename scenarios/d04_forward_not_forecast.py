"""D04 M2–M3：远期价是「借-换-存」的成本，不是对未来汇率的预测。

运行：uv run python -m scenarios.d04_forward_not_forecast
对应主文：M2（报错价就有人套利）、M3（利率组合 → 远期点；真实反例）。
单位：汇率按报价；套利损益单位百万人民币。利率、期限是示例数字；
真实反例的即期和美元利率来自 FRED（DEXJPUS、DEXCHUS、DGS1），2026-12-23 拉取；
日元、人民币 1 年利率是示例数字（接近当时量级）。
"""

from tools import fx

S0, R_CNY, R_USD, T = 7.20, 0.020, 0.040, 0.25
USD = 10.0  # 百万美元

# (标签, 即期, 报价货币利率, 基础货币利率, 期限(年), pip)
CASES = [
    ("① 主线：USDCNY，美元 4% > 人民币 2%，3 个月", 7.20, 0.020, 0.040, 0.25, 0.0001),
    ("② 期限拉长到 6 个月", 7.20, 0.020, 0.040, 0.50, 0.0001),
    ("③ 期限拉长到 1 年", 7.20, 0.020, 0.040, 1.00, 0.0001),
    ("④ 利率相等：都是 3%", 7.20, 0.030, 0.030, 0.25, 0.0001),
    ("⑤ 利差反转：人民币 4% > 美元 2%", 7.20, 0.040, 0.020, 0.25, 0.0001),
    ("⑥ USDJPY 150：美元 4% > 日元 0.5%", 150.0, 0.005, 0.040, 0.25, 0.01),
    ("⑦ EURUSD 1.10：欧元 2% < 美元 4%", 1.10, 0.040, 0.020, 0.25, 0.0001),
]

# 真实反例：签约日即期、美元 1 年利率（FRED），本币 1 年利率（示例），一年后即期（FRED）
REAL = [
    # 标签, 签约日, 即期, 本币利率(示例), 美元利率(DGS1), 一年后日期, 一年后即期
    ("USDJPY", "2023-01-31", 130.17, 0.000, 0.0468, "2024-01-31", 146.26),
    ("USDCNY", "2023-01-31", 6.754, 0.020, 0.0468, "2024-01-31", 7.1673),
    ("USDCNY", "2022-01-03", 6.355, 0.023, 0.0040, "2023-01-03", 6.9135),
]


def table() -> list[tuple[str, float, float]]:
    """每种利率组合下的远期价与远期点。"""
    rows = []
    for label, s, rq, rb, t, pip in CASES:
        f = fx.forward_rate(s, rq, rb, t)
        rows.append((label, f, fx.forward_points(s, f, pip)))
    return rows


def arbitrage_profit(quote: float, spot: float = S0, r_cny: float = R_CNY,
                     r_usd: float = R_USD, t: float = T, usd: float = USD) -> float:
    """银行把 3M 远期报成 quote 时，套利者「借人民币 → 即期换美元 → 存美元 → 按 quote 卖美元远期」的无风险利润。

    单位：百万人民币（到期时点）。quote 等于 CIP 远期价时利润为 0；
    报得太低时反过来做（借美元 → 换人民币 → 存人民币 → 按 quote 买美元远期），利润同样为正。
    """
    cny_borrowed = usd * spot
    owe_cny = cny_borrowed * (1 + r_cny * t)
    usd_at_end = usd * (1 + r_usd * t)
    return abs(usd_at_end * quote - owe_cny)


def real_cases() -> list[dict]:
    out = []
    for pair, d0, s0, r_home, r_usd, d1, s1 in REAL:
        f = fx.forward_rate(s0, r_home, r_usd, 1.0)
        forecast = "本币升值" if f < s0 else "本币贬值"
        actual = "本币升值" if s1 < s0 else "本币贬值"
        out.append(dict(pair=pair, d0=d0, spot=s0, fwd=f, d1=d1, realized=s1,
                        forecast=forecast, actual=actual, hit=forecast == actual,
                        miss=s1 / f - 1, gap_10m=10 * (s1 - f)))
    return out


def main() -> dict:
    print("## 利率组合 → 远期价（全部由 tools.fx.forward_rate 计算）\n")
    print("| 情形 | 远期价 | 远期点 |\n|---|---:|---:|")
    for label, f, pts in table():
        print(f"| {label} | {f:,.4f} | {pts:+,.0f} |")

    print("\n## 报错价会怎样：3M 远期报价 vs 套利者的无风险利润（百万人民币）\n")
    print("| 银行报价 | 套利利润 |\n|---:|---:|")
    fair = fx.forward_rate(S0, R_CNY, R_USD, T)
    for q in (7.10, fair, 7.20, 7.25):
        print(f"| {q:.4f} | {arbitrage_profit(q):,.3f} |")

    print("\n## 真实反例：如果把 1 年远期当成预测\n")
    print("| 货币对 | 签约日即期 | 1 年远期（CIP） | 「预测」 | 一年后即期 | 实际 | 方向对吗 | 实际比远期偏离 |")
    print("|---|---:|---:|---|---:|---|---|---:|")
    cases = real_cases()
    for c in cases:
        print(f"| {c['pair']} {c['d0']} | {c['spot']:,.4f} | {c['fwd']:,.4f} | {c['forecast']} | "
              f"{c['realized']:,.4f}（{c['d1']}） | {c['actual']} | {'对' if c['hit'] else '错'} | {c['miss']:+.1%} |")

    print(f"""
## 要点
- 高息货币远期贴水、低息货币远期升水；期限越长，贴水越深（① → ② → ③）。利率相等时远期 = 即期（④）。
- 银行报 7.25 而不是 {fair:.4f}，套利者每 1,000 万美元白赚约 {arbitrage_profit(7.25):.3f} 百万人民币，所以报价会被拉回 CIP。
- 把远期当预测：三个真实窗口里方向对了 {sum(c['hit'] for c in cases)} 次、错了 {sum(not c['hit'] for c in cases)} 次。
- 2022-01-03 签 1 年远期锁汇的出口商，每 1,000 万美元比不锁汇少拿 {cases[2]['gap_10m']:.3f} 百万人民币（机会成本，M5）。
  即使方向碰对了（2022），幅度也偏了 {cases[2]['miss']:+.1%}。远期只反映利差，汇率实际怎么走取决于其他因素。
""")
    return {"table": table(), "real": cases}


if __name__ == "__main__":
    main()
