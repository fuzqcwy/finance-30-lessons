"""D04 M6：我的持仓里藏着多少汇率？用真实数据看两件事。

1. 同一个日本股票指数（MSCI Japan），对冲汇率版 HEWJ 和不对冲版 EWJ，2022-01 → 2024-07 差了多少。
2. 「美元强 → 黄金弱」在 2024 年成立吗？

运行：uv run python -m scenarios.d04_my_fx_exposure
数据：ETF 为 yfinance 复权收盘价（含分红再投资，非官方接口）；USDJPY 为 FRED DEXJPUS；
广义美元指数为 FRED DTWEXBGS。均于 2026-12-23 拉取，下面是快照，测试不依赖网络。
"""

SNAPSHOTS = {
    # 序列: {日期: 值}
    "HEWJ": {"2022-01-03": 23.44, "2024-07-10": 40.02},
    "EWJ": {"2022-01-03": 60.06, "2024-07-10": 66.48},
    "DEXJPUS": {"2022-01-03": 115.27, "2024-07-10": 161.73},
    "GLD": {"2023-12-29": 191.17, "2024-12-31": 242.13},
    "DTWEXBGS": {"2023-12-29": 118.4208, "2024-12-31": 129.2775},
}


def change(series: str, d0: str, d1: str) -> float:
    s = SNAPSHOTS[series]
    return s[d1] / s[d0] - 1


def japan() -> dict[str, float]:
    d0, d1 = "2022-01-03", "2024-07-10"
    usd_up = change("DEXJPUS", d0, d1)
    return {
        "HEWJ（对冲）": change("HEWJ", d0, d1),
        "EWJ（不对冲）": change("EWJ", d0, d1),
        "美元兑日元": usd_up,
        "日元兑美元": SNAPSHOTS["DEXJPUS"][d0] / SNAPSHOTS["DEXJPUS"][d1] - 1,
    }


def gold_vs_dollar() -> dict[str, float]:
    d0, d1 = "2023-12-29", "2024-12-31"
    return {"GLD": change("GLD", d0, d1), "广义美元指数": change("DTWEXBGS", d0, d1)}


def main() -> dict:
    j = japan()
    g = gold_vs_dollar()
    print("## 同一个日本指数，对冲 vs 不对冲（2022-01-03 → 2024-07-10）\n")
    print("| 序列 | 涨跌 |\n|---|---:|")
    for k, v in j.items():
        print(f"| {k} | {v:+.1%} |")
    print("\n## 2024 年：美元和黄金（2023-12-29 → 2024-12-31）\n")
    print("| 序列 | 涨跌 |\n|---|---:|")
    for k, v in g.items():
        print(f"| {k} | {v:+.1%} |")
    gap = j["HEWJ（对冲）"] - j["EWJ（不对冲）"]
    print(f"""
## 要点
- 同一篮子日本股票，对冲版比不对冲版多涨 {gap * 100:.0f} 个百分点：日元对美元贬值 {abs(j['日元兑美元']):.0%}，
  不对冲的美国投资者把这部分全吃了；对冲版还额外赚到美日利差（美元利率更高，卖日元远期是升水）。
- 2024 年美元指数涨 {g['广义美元指数']:.1%}，黄金却涨 {g['GLD']:.1%}。「美元强 → 黄金弱」不是定律，只能当待检验假设（D14）。
""")
    return {"japan": j, "gold": g}


if __name__ == "__main__":
    main()
