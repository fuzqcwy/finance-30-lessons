"""D19：在纯随机的价格里扫 100 组参数；真实数据的样本内外；滚动检验。

对应讲义：lessons/week3-trading-toolkit/day19.md M2、M3；day19-extras/01
运行：uv run python -m scenarios.d19_overfit           # ① 当场模拟（约 5 秒），②③ 写死
      uv run python -m scenarios.d19_overfit --live    # ②③ 从 yfinance 重算（约 20 秒）
来源：②③ yfinance 复权收盘价，到 2026-12-18，2026-12-24 拉取，用 tools.backtest.scan_ma_overfit。
"""

import sys

import numpy as np

FAST = (5, 8, 10, 12, 15, 18, 20, 25, 30, 35)
SLOW = (40, 50, 60, 70, 80, 90, 100, 120, 150, 180)
# 60% 样本内 / 40% 样本外：（冠军参数, 分界日, 样本内冠军, 冠军样本外, 100 组样本外中位, 没调过的 20/60 样本外）
SPLIT = {"SPY": ((20, 180), "2013-05-28", .79, .70, .67, .71), "GLD": ((35, 180), "2018-02-15", .58, .90, .85, .77),
         "BTC": ((12, 40), "2022-01-23", 1.67, .70, .57, .53)}
# 滚动：3 年选冠军，接下来 2 年检验，每年滚动一次。（窗口数, 样本内, 冠军样本外, 20/60 样本外, 变差的比例, 冠军胜过 20/60 的比例）
ROLL = {"SPY": (29, 1.04, .49, .44, .72, .52), "GLD": (18, .76, .35, .32, .72, .61), "BTC": (8, 1.58, .73, .93, .75, .38)}


def random_champions(n_params: int = 100, paths: int = 1000, days: int = 1260, split: float = .6, seed: int = 0) -> np.ndarray:
    """每条随机价格上选样本内夏普最高的一组。返回每条路径的（样本内冠军, 它的样本外）。没有任何规律可学。"""
    rng = np.random.default_rng(seed)
    pairs = [(f, s) for f in FAST for s in SLOW]
    pairs = [pairs[i] for i in rng.permutation(len(pairs))[:n_params]]
    r = rng.normal(0, .01, (paths, days))
    price = np.exp(np.cumsum(r, axis=1))
    total = np.concatenate([np.zeros((paths, 1)), np.cumsum(price, axis=1)], axis=1)
    cut, out = int(days * split), []

    def ma(n: int) -> np.ndarray:
        m = np.full_like(price, np.nan)
        m[:, n - 1:] = (total[:, n:] - total[:, :-n]) / n
        return m

    mas = {n: ma(n) for n in {x for p in pairs for x in p}}
    ret = np.diff(price, axis=1) / price[:, :-1]

    def sharpe(x: np.ndarray) -> np.ndarray:
        sd = x.std(axis=1)
        return np.where(sd > 0, x.mean(axis=1) / np.where(sd > 0, sd, 1) * 252**.5, 0)

    for f, s in pairs:
        pos = (mas[f] > mas[s])[:, :-1].astype(float)  # 前一天收盘的信号
        cost = np.abs(np.diff(pos, axis=1, prepend=0)) * 5e-4
        strat = pos * ret - cost
        out.append((sharpe(strat[:, :cut]), sharpe(strat[:, cut:])))
    ins, oos = np.array([a for a, _ in out]), np.array([b for _, b in out])
    best = ins.argmax(axis=0)
    i = np.arange(paths)
    return np.column_stack([ins[best, i], oos[best, i]])


def live() -> dict[str, object]:
    from scenarios import _w3 as w
    from tools.backtest import periods_per_year, scan_ma_overfit

    out: dict[str, object] = {}
    for k in w.TICKERS:
        c = w.bars(k)["Close"]
        r = scan_ma_overfit(c, .6)
        out[k] = ((r["best_fast"], r["best_slow"]), r["split_date"], *(round(float(r[x]), 2) for x in ("best_in_sample_sharpe", "out_of_sample_sharpe", "median_oos_sharpe", "baseline_oos_sharpe")))
        y = periods_per_year(c.index)
        rows = [scan_ma_overfit(c.iloc[a:a + 5 * y], .6) for a in range(0, len(c) - 5 * y + 1, y)]
        a = np.array([[x["best_in_sample_sharpe"], x["out_of_sample_sharpe"], x["baseline_oos_sharpe"]] for x in rows])
        out[f"roll {k}"] = (len(a), *a.mean(0).round(2).tolist(), round(float((a[:, 1] < a[:, 0]).mean()), 2), round(float((a[:, 1] > a[:, 2]).mean()), 2))
    return out


def main() -> None:
    print("### ① 完全随机的价格（1,000 条，每条 5 年，前 60% 选冠军）\n\n| 试了几组参数 | 样本内冠军夏普，平均 | 冠军 > 1 的比例 | 样本外，平均 | 样本外 ≤ 0 的比例 |\n|---:|---:|---:|---:|---:|")
    for n in (1, 10, 100):
        a = random_champions(n)
        print(f"| {n} | {a[:, 0].mean():.2f} | {(a[:, 0] > 1).mean():.0%} | {a[:, 1].mean():.2f} | {(a[:, 1] <= 0).mean():.0%} |")
    print("\n### ② 真实数据：前 60% 选冠军，后 40% 检验\n\n| 标的 | 冠军参数 | 分界 | 样本内冠军 | 冠军样本外 | 100 组样本外中位 | 没调过的 20/60 样本外 |\n|---|---|---|---:|---:|---:|---:|")
    for k, (p, d, *v) in SPLIT.items():
        print(f"| {k} | {p[0]}/{p[1]} | {d} | " + " | ".join(f"{x:.2f}" for x in v) + " |")
    print("\n### ③ 每年重来一次：3 年选，2 年考\n\n| 标的 | 考了几次 | 样本内冠军 | 冠军样本外 | 20/60 样本外 | 样本外变差 | 冠军胜过 20/60 |\n|---|---:|---:|---:|---:|---:|---:|")
    for k, (n, a, b, c, w, beat) in ROLL.items():
        print(f"| {k} | {n} | {a:.2f} | {b:.2f} | {c:.2f} | {w:.0%} | {beat:.0%} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
