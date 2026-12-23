"""D02 真实案例 · 引擎复现国债拍卖价、2022 年 TLT、SVB 的浮亏，以及 2023-03 美联储扩表。

对应讲义：lessons/week1-money-plumbing/day02.md M3（1.25% 国债）、M5（TLT）、M6（SVB）；day02-extras/04（BTFP 谜题）
运行：uv run python -m scenarios.d02_real_cases
数据写死在本文件（可离线复现）；来源：
  国债拍卖   财政部 Fiscal Data auctions_query，CUSIP 912810SN9
  收益率     FRED DGS20（固定期限收益率）
  TLT        yfinance 复权收盘价，2021-12-31 → 2022-12-30
  SVB        SEC XBRL（SVB Financial Group 2022 年 10-K）；挤兑数字见美联储 SVB 复盘报告（2023-04-28）
  美联储     FRED WALCL / WRBWFRBL / WLCFLL / WLCFLPCL / H41RESPPALDKNWW / WLCFOCEL / WDTGAL / WLRRAOL（H.4.1 周三时点值，十亿美元）
"""

from tools.pricing import bond_price, modified_duration

TLT_ACTUAL = -0.312
SVB = {"HTM 账面": 91.327, "HTM 市值": 76.169, "股东权益": 16.004}  # 十亿美元，2022-12-31
FED = {"总资产": (8342.283, 8733.787), "准备金": (3003.676, 3369.986), "贷款": (15.209, 354.191),
       "贴现窗口": (4.581, 110.248), "BTFP": (0.0, 53.669), "其他信贷（FDIC 过桥银行）": (0.0, 179.800),
       "TGA": (311.731, 199.856), "ON RRP": (2193.237, 2279.608)}  # 2023-03-08, 03-22


def bond_2050() -> dict[str, float]:
    """票面利率 1.25%、2050-05-15 到期的国债：发行价 vs 2026-12-21 估算价（剩余约 23 年，取 23）。"""
    return {"发行价（引擎）": bond_price(100, 0.0125, 0.01342, 30), "拍卖成交价": 97.734134,
            "2026-12 估算价": bond_price(100, 0.0125, 0.0544, 23)}


def tlt_2022() -> dict[str, float]:
    """用一张 25 年期、票面利率 = 期初收益率的国债代表 TLT；一年后剩 24 年。DGS20：1.94% → 4.14%。"""
    y0, y1 = 0.0194, 0.0414
    price_change = bond_price(100, y0, y1, 24) / 100 - 1
    return {"只用久期": -modified_duration(100, y0, y0, 25) * (y1 - y0), "完整重估": price_change,
            "一年票息": y0, "估算总回报": price_change + y0, "实际总回报": TLT_ACTUAL}


def svb() -> dict[str, float]:
    loss = SVB["HTM 账面"] - SVB["HTM 市值"]
    return {**SVB, "HTM 浮亏": loss, "浮亏 ÷ 股东权益": loss / SVB["股东权益"]}


def fed_march_2023() -> dict[str, float]:
    return {k: b - a for k, (a, b) in FED.items()}


def main() -> None:
    print("### ① 票面利率 1.25%、2050-05-15 到期的美国国债（每 100 面值）\n")
    for k, v in bond_2050().items():
        print(f"- {k}：{v:.6f}" if "发行" in k or "拍卖" in k else f"- {k}（收益率 5.44%，不是成交价）：{v:.2f}")
    print("\n### ② 2022 年的 TLT（20 年以上美国国债 ETF）\n")
    for k, v in tlt_2022().items():
        print(f"- {k}：{v:+.1%}")
    print("\n### ③ SVB，2022-12-31（十亿美元）\n")
    for k, v in svb().items():
        print(f"- {k}：{v:.1%}" if "÷" in k else f"- {k}：{v:.1f}")
    print("\n### ④ 美联储 2023-03-08 → 03-22（十亿美元，周三时点值）\n")
    for k, v in fed_march_2023().items():
        print(f"- {k}：{FED[k][0]:,.1f} → {FED[k][1]:,.1f}（{v:+.1f}）")


if __name__ == "__main__":
    main()
