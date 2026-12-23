"""D07 M1–M2 · 宏观状态表 v0：统一单位、和 4 周前比、再用准备金恒等式对一次账。

对应讲义：lessons/week1-money-plumbing/day07.md M1、M2、对练第 1 步；day07-extras/02（残差）
运行：uv run python -m scenarios.d07_dashboard          # 用写死的 2026-12-23 快照，离线可复现
      uv run python -m scenarios.d07_dashboard --live   # 从 FRED 拉最新值（每周更新用）
来源：FRED。准备金、TGA、ON RRP、现钞、总资产都用 H.4.1 周三时点值，可以直接相加对账。
"""

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    date: str
    value: float
    date_4w: str
    value_4w: float
    value_1y: float


# 序列 → （中文名，显示单位，原始值换算成显示单位的除数，管道，日 / 周）
META = {
    "DGS30": ("30Y 美债收益率", "%", 1, "利率锚", "日"), "DGS10": ("10Y 美债收益率", "%", 1, "利率锚", "日"),
    "DFII10": ("10Y 实际利率（TIPS）", "%", 1, "利率锚", "日"),
    "WRBWFRBL": ("银行准备金", "万亿美元", 1e6, "净流动性", "周"), "WDTGAL": ("TGA", "万亿美元", 1e6, "净流动性", "周"),
    "WLRRAOL": ("ON RRP", "万亿美元", 1e6, "净流动性", "周"), "SOFR": ("SOFR", "%", 1, "净流动性", "日"),
    "DEXJPUS": ("USDJPY", "日元", 1, "汇率与套息", "日"), "DTWEXBGS": ("广义美元指数", "指数", 1, "汇率与套息", "日"),
}
EXTRA = ["WALCL", "WCICL", "IORB", "WLRRAFOIAL", "WLDLCL", "WLAD"]  # 只用于对账和比较，不占状态表的 9 行

SNAPSHOT = {  # 2026-12-23 拉取，原始单位
    "DGS30": Reading("2026-12-22", 5.41, "2026-11-24", 5.30, 4.83), "DGS10": Reading("2026-12-21", 5.02, "2026-11-23", 4.92, 4.17),
    "DFII10": Reading("2026-12-22", 2.86, "2026-11-24", 2.79, 1.94),
    "WRBWFRBL": Reading("2026-12-16", 2_919_473, "2026-11-18", 3_001_790, 2_933_652),
    "WDTGAL": Reading("2026-12-16", 924_399, "2026-11-18", 892_310, 861_417),
    "WLRRAOL": Reading("2026-12-16", 9_871, "2026-11-18", 331, 10_361), "SOFR": Reading("2026-12-22", 4.17, "2026-11-24", 3.94, 3.66),
    "DEXJPUS": Reading("2026-12-18", 161.67, "2026-11-20", 158.76, 157.43),
    "DTWEXBGS": Reading("2026-12-18", 125.8799, "2026-11-20", 123.5978, 120.1652),
    "WALCL": Reading("2026-12-16", 6_749_679, "2026-11-18", 6_741_452, 6_556_861),
    "WCICL": Reading("2026-12-16", 2_526_909, "2026-11-18", 2_497_723, 2_428_092),
    "IORB": Reading("2026-12-23", 4.15, "2026-11-25", 3.90, 3.65),
    "WLRRAFOIAL": Reading("2026-12-16", 329_587, "2026-11-18", 316_712, 321_884),  # 外国官方逆回购池
    "WLDLCL": Reading("2026-12-16", 4_108_750, "2026-11-18", 4_153_054, 4_036_223),  # 美联储的存款类负债合计
    "WLAD": Reading("2026-12-16", -221_699, "2026-11-18", -222_604, -235_891),  # 其他负债（含欠缴财政部的递延资产，负数）
}

# 现钞（WCICL）从 11-20 前最近的周三到 12-18 前最近的周三的变化，亿美元。用来检验「年底取现」的解释。FRED，2026-12-23 拉取
CASH_NOV_DEC = {2015: 91, 2016: 76, 2017: 110, 2018: 30, 2019: 101, 2020: 77, 2021: 60, 2022: 13, 2023: 43, 2024: 18, 2025: 69, 2026: 292}
# 准备金（WRBWFRBL）2023-12-20 → 2026-12-16：单周、4 周变化绝对值的中位数（亿美元），以及 4 周下降 823 亿以上的比例
RESERVE_NOISE = {"单周变化中位数": 487, "4 周变化中位数": 795, "4 周降幅 ≥ 823 亿的比例": 0.29}


def live() -> dict[str, Reading]:
    import pandas as pd

    from tools.data import fred

    out = {}
    for name in [*META, *EXTRA]:
        s = fred(name).dropna()
        last = s.index[-1]
        w4, y1 = s[: last - pd.Timedelta(days=28)], s[: last - pd.Timedelta(days=364)]
        out[name] = Reading(f"{last:%Y-%m-%d}", float(s.iloc[-1]), f"{w4.index[-1]:%Y-%m-%d}", float(w4.iloc[-1]), float(y1.iloc[-1]))
    return out


def change_text(name: str, r: Reading) -> str:
    """收益率用 bp，资金量用亿美元，汇率和指数用百分比。"""
    unit = META[name][1]
    if unit == "%":
        return f"{(r.value - r.value_4w) * 100:+.0f}bp"
    if unit == "万亿美元":
        return f"{(r.value - r.value_4w) / 100:+,.0f} 亿美元"
    return f"{r.value / r.value_4w - 1:+.1%}"


def reconcile(data: dict[str, Reading]) -> dict[str, float]:
    """准备金变化 = 美联储资产 − 现钞 − TGA − ON RRP − 其他。单位：亿美元；「其他」是倒推出来的残差。"""
    d = {k: (data[k].value - data[k].value_4w) / 100 for k in ("WALCL", "WCICL", "WDTGAL", "WLRRAOL", "WRBWFRBL")}
    explained = d["WALCL"] - d["WCICL"] - d["WDTGAL"] - d["WLRRAOL"]
    return {"美联储总资产": d["WALCL"], "现钞": d["WCICL"], "TGA": d["WDTGAL"], "ON RRP": d["WLRRAOL"],
            "推算准备金变化": explained, "实际准备金变化": d["WRBWFRBL"], "其他负债（残差）": explained - d["WRBWFRBL"]}


def residual_parts(data: dict[str, Reading]) -> dict[str, float]:
    """把「其他负债（残差）」拆开。单位：亿美元。"""
    d = {k: (data[k].value - data[k].value_4w) / 100 for k in ("WLRRAFOIAL", "WLDLCL", "WRBWFRBL", "WDTGAL", "WLAD")}
    parts = {"外国官方逆回购池": d["WLRRAFOIAL"], "其他存款（GSE、外国官方等）": d["WLDLCL"] - d["WRBWFRBL"] - d["WDTGAL"], "其他负债": d["WLAD"]}
    return parts | {"仍未解释": reconcile(data)["其他负债（残差）"] - sum(parts.values())}


def main(data: dict[str, Reading] | None = None) -> dict[str, float]:
    data = data or SNAPSHOT
    print("### 宏观状态表 v0\n\n| 管道 | 指标 | 序列 | 最新值 | 数据日期 | 约 4 周前 | 4 周变化 | 约 1 年前 |\n|---|---|---|---:|---|---:|---:|---:|")
    for name, (label, unit, div, pipe, _) in META.items():
        r = data[name]
        f = (lambda v: f"{v / div:.3f} 万亿") if div > 1 else (lambda v: f"{v:.2f}")
        print(f"| {pipe} | {label} | `{name}` | {f(r.value)} | {r.date} | {f(r.value_4w)} | {change_text(name, r)} | {f(r.value_1y)} |")
    rec = reconcile(data)
    print("\n### 准备金对账（4 周变化，亿美元，周三时点值）\n\n| 项目 | 变化 |\n|---|---:|")
    for k, v in rec.items():
        print(f"| {k} | {v:+,.0f} |")
    print("\n残差拆开：" + "；".join(f"{k} {v:+,.0f}" for k, v in residual_parts(data).items()))
    past = [v for y, v in CASH_NOV_DEC.items() if y < 2026]
    print(f"\n现钞同期变化：2015–2025 年平均 {sum(past) / len(past):+.0f}，范围 {min(past):+d} 到 {max(past):+d}；2026 年 {CASH_NOV_DEC[2026]:+d}（亿美元）")
    print("准备金的正常波动（近三年）：" + "；".join(f"{k} {v:g}" for k, v in RESERVE_NOISE.items()))
    print(f"\nSOFR − IORB = {(data['SOFR'].value - data['IORB'].value) * 100:+.0f}bp（IORB {data['IORB'].value:.2f}%）")
    return rec


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="宏观状态表 v0")
    p.add_argument("--live", action="store_true", help="从 FRED 拉最新值")
    main(live() if p.parse_args().live else None)
