"""D01 M4 / M6、D03：用真实 H.4.1 数据检验「准备金 = 总资产 − 现钞 − TGA − ON RRP − 其他」。

运行：uv run python -m scenarios.d01_fed_h41
单位：十亿美元，真实数据。来源：FRED（美联储 H.4.1），2026-12-23 拉取。

口径：全部用「周三时点值」（Wednesday Level）。常见的 WRESBAL / WTREGEN 是一周均值，
和 WALCL（周三时点值）混用时对不平，所以这里用 WRBWFRBL / WDTGAL。
  总资产 WALCL · 准备金 WRBWFRBL · TGA WDTGAL · 现钞 WCICL · ON RRP WLRRAOL
  其中国库券 WSHOBL · 其中 MBS WSHOMCB（只用来看资产端结构）
「其他」是倒推的差额：外国央行逆回购池、其他存款、资本等。
"""

SNAPSHOTS: dict[str, dict[str, float]] = {
    "2022-12-28": {"总资产": 8551.169, "准备金": 2979.738, "TGA": 409.809, "现钞": 2307.921, "ON RRP": 2293.003,
                   "国库券": 291.192, "MBS": 2641.402},
    "2023-05-31": {"总资产": 8385.854, "准备金": 3205.526, "TGA": 48.512, "现钞": 2344.626, "ON RRP": 2254.859,
                   "国库券": 281.041, "MBS": 2558.236},
    "2023-09-27": {"总资产": 8002.064, "准备金": 3168.502, "TGA": 672.142, "现钞": 2323.926, "ON RRP": 1442.805,
                   "国库券": 244.137, "MBS": 2479.726},
    "2025-12-03": {"总资产": 6535.781, "准备金": 2878.164, "TGA": 908.523, "现钞": 2428.573, "ON RRP": 2.514,
                   "国库券": 195.493, "MBS": 2053.665},
    "2025-12-31": {"总资产": 6640.618, "准备金": 2853.441, "TGA": 872.853, "现钞": 2445.544, "ON RRP": 105.993,
                   "国库券": 233.592, "MBS": 2039.024},
    "2026-12-16": {"总资产": 6749.679, "准备金": 2919.473, "TGA": 924.399, "现钞": 2526.909, "ON RRP": 9.871,
                   "国库券": 598.906, "MBS": 1869.402},
}
DRAINS = ["现钞", "TGA", "ON RRP"]


def other(s: dict[str, float]) -> float:
    """倒推的「其他」= 总资产 − 准备金 − 现钞 − TGA − ON RRP。"""
    return s["总资产"] - s["准备金"] - sum(s[k] for k in DRAINS)


def contributions(start: str, end: str) -> dict[str, float]:
    """两个日期之间，每一项对准备金的贡献（正 = 放回准备金，负 = 抽走）；末项是准备金实际变化。"""
    a, b = SNAPSHOTS[start], SNAPSHOTS[end]
    out = {"总资产": b["总资产"] - a["总资产"]}
    out |= {k: a[k] - b[k] for k in DRAINS}
    out["其他（倒推）"] = other(a) - other(b)
    out["准备金"] = b["准备金"] - a["准备金"]
    return out


def main() -> None:
    day = "2026-12-16"
    s = SNAPSHOTS[day]
    print(f"## {day} 美联储资产负债表（十亿美元，周三时点值）\n")
    print("| 科目 | 金额 |\n|---|---:|")
    for k in ["总资产", *DRAINS]:
        print(f"| {k} | {s[k]:,.1f} |")
    print(f"| 其他（倒推） | {other(s):,.1f} |\n| **准备金** | **{s['准备金']:,.1f}** |\n")

    for title, start, end in [
        ("QT 期间：资产大减，准备金为什么没跟着大减？", "2022-12-28", "2025-12-31"),
        ("债务上限解决后重建 TGA", "2023-05-31", "2023-09-27"),
        ("QT 结束后买短债：这是 QE 吗？", "2025-12-03", "2026-12-16"),
    ]:
        print(f"## {title}（{start} → {end}）\n\n| 科目 | 对准备金的贡献 |\n|---|---:|")
        for k, v in contributions(start, end).items():
            print(f"| {'**准备金实际变化**' if k == '准备金' else k} | {v:+,.1f} |")
        a, b = SNAPSHOTS[start], SNAPSHOTS[end]
        print(f"\n资产端：国库券 {b['国库券'] - a['国库券']:+,.1f}，MBS {b['MBS'] - a['MBS']:+,.1f}\n")


if __name__ == "__main__":
    main()
