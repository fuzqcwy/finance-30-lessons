"""D14 M1–M2：给一组预测打分并和基础概率比；检验假设总账里的 P5–P9，用事先写好的标准下判定。

对应讲义：lessons/week2-asset-pricing/day14.md M1、M2
运行：uv run python -m scenarios.d14_hypothesis_tests
检验结果写死在本文件：2026-12-24 拉取，触发和结果用同一个窗口，默认用全部可用历史，到 2026-12-18；价格为 yfinance 复权价。
BTC 从 2014-09 起，广义美元指数从 2006-01 起，SPY 从 1993-01 起；准备金为周三时点，这一行从 2003-04 起。
重跑一条（P7）：uv run python -m tools.pricing event --fred-a DTWEXBGS --yf-b GLD --horizon 4 --threshold 0.02 --freq W-FRI --period max
"""

from dataclasses import dataclass

from tools.risk import brier_score

# 示例预测：（内容，写下的概率，基础概率，结果）。基础概率来自 D07 M5 的 156 周
FORECASTS = [("30Y 收益率上升", .55, .487, 1), ("USDJPY 上升", .60, .577, 0), ("GLD 上涨", .85, .571, 0), ("BTC 上涨", .55, .494, 1)]


@dataclass(frozen=True)
class Test:
    code: str
    trigger: str
    target: str
    windows: int
    independent: int
    down: float  # 触发时下跌比例
    median: float
    other_down: float
    other_median: float


TESTS = [  # 全部可用历史：两个序列都有数据的那天起，到 2026-12-18
    Test("P5", "准备金 4 周 ≤ −1,000 亿", "SPY", 146, 67, .39, .008, .32, .014),
    Test("P6", "30Y 4 周 ≥ +30bp", "BTC", 59, 26, .41, .027, .45, .017),
    Test("P7", "广义美元指数 4 周 ≥ +2%", "GLD", 102, 44, .70, -.031, .42, .008),
    Test("P8", "广义美元指数 4 周 ≥ +2%", "BTC", 63, 27, .56, -.027, .44, .022),
    Test("P8", "广义美元指数 4 周 ≥ +2%", "SPY", 102, 44, .66, -.021, .31, .017),
    Test("P9", "USDJPY 两周 ≤ −5%", "SPY", 92, 25, .55, -.007, .38, .007),
    Test("P9", "USDJPY 两周 ≤ −5%", "BTC", 16, 5, .75, -.127, .45, .011),
]
MORE = [
    Test("P6 换成实际利率", "10Y 实际利率 4 周 ≥ +30bp", "BTC", 53, 22, .57, -.028, .44, .024),
    Test("P6 只看 2017 年起", "30Y 4 周 ≥ +30bp", "BTC", 46, 21, .50, 0.0, .46, .016),
    Test("P7 只看 2017 年起", "广义美元指数 4 周 ≥ +2%", "GLD", 41, 17, .80, -.025, .40, .010),
    Test("P9 只看 2003 年起", "USDJPY 两周 ≤ −5%", "SPY", 34, 13, .85, -.038, .36, .008),
    Test("P9 只看 2017 年起", "USDJPY 两周 ≤ −5%", "SPY", 11, 3, .73, -.057, .34, .009),
    Test("P9 放宽到 −3%", "USDJPY 两周 ≤ −3%", "SPY", 532, 126, .54, -.004, .37, .008),
]


def verdict(t: Test) -> str:
    """看结果之前写死的标准：先看独立次数，再看差多少，最后看中位数是不是同一方向。"""
    gap = round(t.down - t.other_down, 3)
    if t.independent < 10:
        return "样本太少"
    if gap < .05 or t.median >= t.other_median:
        return "不支持"
    if gap >= .15 and t.independent >= 20:
        return "支持"
    return "弱迹象"


def table(tests: list[Test]) -> None:
    print("| 编号 | 触发 | 看谁 | 窗口（互不重叠） | 触发时下跌 | 中位 | 其他时期下跌 | 中位 | 判定 |\n|---|---|---|---:|---:|---:|---:|---:|---|")
    for t in tests:
        print(f"| {t.code} | {t.trigger} | {t.target} | {t.windows}（{t.independent}） | {t.down:.0%} | {t.median:+.1%} | {t.other_down:.0%} | {t.other_median:+.1%} | {verdict(t)} |")


def main() -> None:
    probs, base, hit = ([f[i] for f in FORECASTS] for i in (1, 2, 3))
    print("### ① 给一组预测打分（示例）\n\n| 预测 | 我写的 | 结果 | 我的分 | 只写基础概率的分 |\n|---|---:|---:|---:|---:|")
    for name, p, b, o in FORECASTS:
        print(f"| {name} | {p:.0%} | {o} | {brier_score([p], [o]):.3f} | {brier_score([b], [o]):.3f} |")
    print(f"| **平均** | | | **{brier_score(probs, hit):.3f}** | **{brier_score(base, hit):.3f}** |")
    fixed = [min(p, .60) for p in probs]
    print(f"\n如果第三条只写 60%：平均 {brier_score(fixed, hit):.3f}。")
    print("\n### ② 假设总账 P5–P9（同一个窗口，全部历史）\n")
    table(TESTS)
    print("\n### ③ 换个问法\n")
    table(MORE)


if __name__ == "__main__":
    main()
