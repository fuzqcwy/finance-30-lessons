"""拉宏观与价格数据，带本地 CSV 缓存（data/cache/，不进 git）。

  FRED（美联储圣路易斯分行，免 key 的 CSV 接口）：
      uv run python -m tools.data DGS30          # 30 年期美债收益率
      uv run python -m tools.data DEXJPUS        # USDJPY
  yfinance（非官方 Yahoo 接口，可能限流或失效）：
      uv run python -m tools.data --yf GC=F      # 黄金期货
      uv run python -m tools.data --yf BTC-USD
  看一段历史并画图（PNG 默认存到 data/plots/，不进 git）：
      uv run python -m tools.data DEXJPUS --start 2024-06-01 --end 2024-09-30 --plot --mark 2024-07-31,2024-08-05

常用 FRED 序列（第 1–2 周会用）：
  DGS30 30Y 美债 | DGS10 10Y | DFII10 10Y 实际利率(TIPS) | SOFR 担保隔夜融资利率
  RRPONTSYD 隔夜逆回购余额 | WTREGEN 财政部 TGA（周均值）| WRESBAL 银行准备金（周均值）
  对账用周三时点值，和 WALCL 同口径：WRBWFRBL 准备金 | WDTGAL TGA | WCICL 现钞 | WLRRAOL ON RRP
  DEXJPUS USDJPY | DTWEXBGS 广义美元指数 | IRSTCI01JPM156N 日本短期利率
"""

from __future__ import annotations

import argparse
import io
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "cache"
PLOT_DIR = CACHE_DIR.parent / "plots"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
DEFAULT_MAX_AGE_HOURS = 12
DEFAULT_YF_PERIOD = "5y"


def parse_fred_csv(text: str, series: str) -> pd.Series:
    """FRED CSV → Series。兼容新旧表头（observation_date / DATE），'.' 视为缺失。"""
    df = pd.read_csv(io.StringIO(text), na_values=["."])
    date_col = df.columns[0]
    s = pd.Series(
        pd.to_numeric(df[df.columns[1]], errors="coerce").to_numpy(),
        index=pd.to_datetime(df[date_col]),
        name=series,
    )
    s.index.name = "date"
    return s


def _cache_path(name: str) -> Path:
    safe = name.replace("=", "_").replace("^", "_").replace("/", "_")
    return CACHE_DIR / f"{safe}.csv"


def _fresh(path: Path, max_age_hours: float) -> bool:
    return path.exists() and (time.time() - path.stat().st_mtime) < max_age_hours * 3600


def _download_with_retry(url: str, attempts: int = 3, timeout: float = 90) -> str:
    """FRED 的 CSV 接口有时要 15–20 秒才返回，偶尔超时：放宽超时并重试。

    用 urllib 默认 User-Agent：实测自定义 UA 时 FRED 更容易卡住不返回。
    """
    last: Exception | None = None
    for i in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return resp.read().decode("utf-8")
        except (TimeoutError, OSError) as e:
            last = e
            print(f"[data] 第 {i + 1} 次下载失败：{e}", file=sys.stderr)
    raise RuntimeError(f"下载失败（重试 {attempts} 次）：{url}") from last


def fred(series: str, max_age_hours: float = DEFAULT_MAX_AGE_HOURS) -> pd.Series:
    path = _cache_path(f"fred_{series}")
    if not _fresh(path, max_age_hours):
        text = _download_with_retry(FRED_URL.format(series=series))
        if not text.lower().startswith(("observation_date", "date")):
            raise RuntimeError(f"FRED 返回的不是 CSV（序列名是否正确？）：{text[:120]!r}")
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return parse_fred_csv(path.read_text(encoding="utf-8"), series)


def yf_close(ticker: str, period: str = DEFAULT_YF_PERIOD, max_age_hours: float = DEFAULT_MAX_AGE_HOURS) -> pd.Series:
    # 默认跨度沿用旧文件名；其他跨度单独缓存，避免要 10 年却拿到 5 年
    path = _cache_path(f"yf_{ticker}" if period == DEFAULT_YF_PERIOD else f"yf_{ticker}_{period}")
    if not _fresh(path, max_age_hours):
        import yfinance as yf  # 延迟导入：只用 FRED 时不依赖它

        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
        if df is None or df.empty:
            raise RuntimeError(f"yfinance 没有返回 {ticker} 的数据（可能被限流或代码有误）")
        close = df["Close"]
        if isinstance(close, pd.DataFrame):  # 新版 yfinance 返回多级列
            close = close.iloc[:, 0]
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        close.rename(ticker).to_csv(path, index_label="date")
    s = pd.read_csv(path, index_col="date", parse_dates=True).iloc[:, 0]
    return s.rename(ticker)


def yf_ohlc(ticker: str, max_age_hours: float = DEFAULT_MAX_AGE_HOURS) -> pd.DataFrame:
    """全部历史的开高低收，已按分红和拆股复权。算真实 ATR 和跳空要用它。"""
    path = _cache_path(f"yfohlc_{ticker}")
    if not _fresh(path, max_age_hours):
        import yfinance as yf

        df = yf.download(ticker, period="max", auto_adjust=True, progress=False)
        if df is None or df.empty:
            raise RuntimeError(f"yfinance 没有返回 {ticker} 的数据（可能被限流或代码有误）")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        df[["Open", "High", "Low", "Close"]].dropna().to_csv(path, index_label="date")
    return pd.read_csv(path, index_col="date", parse_dates=True)


def window(s: pd.Series, start: pd.Timestamp | None = None, end: pd.Timestamp | None = None) -> pd.Series:
    """截取 [start, end]（含两端）并去掉缺失值；不给边界就是整段。"""
    return s.loc[start:end].dropna()


def plot(s: pd.Series, path: Path, marks: list[pd.Timestamp] | None = None) -> Path:
    """画折线图存成 PNG；marks 里落在数据范围内的日期画红色竖线。"""
    from matplotlib.figure import Figure  # 延迟导入；用 Figure 而不是 pyplot，不需要图形界面

    fig = Figure(figsize=(10, 4))
    ax = fig.subplots()
    ax.plot(s.index, s.to_numpy(), linewidth=1.2)
    for m in marks or []:
        if s.index.min() <= m <= s.index.max():
            ax.axvline(m, color="red", linestyle="--", linewidth=1)
            ax.annotate(m.strftime("%Y-%m-%d"), (m, 1), xycoords=("data", "axes fraction"),
                        rotation=90, va="top", ha="right", fontsize=8, color="red")
    ax.set_title(str(s.name))
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    return path


def _date(text: str) -> pd.Timestamp:
    try:
        return pd.Timestamp(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"不是合法日期：{text!r}（例：2024-08-05）") from None


def _dates(text: str) -> list[pd.Timestamp]:
    return [_date(x.strip()) for x in text.split(",") if x.strip()]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="拉 FRED / yfinance 数据，显示最近几行，可截取时间段并画图")
    p.add_argument("series", help="FRED 序列名，或配合 --yf 的行情代码")
    p.add_argument("--yf", action="store_true", help="用 yfinance 拉行情")
    p.add_argument("-n", type=int, default=10, help="显示（时间段内）最近 n 行")
    p.add_argument("--start", type=_date, help="起始日期（含），如 2024-06-01")
    p.add_argument("--end", type=_date, help="结束日期（含），如 2024-09-30")
    p.add_argument("--plot", nargs="?", const="", metavar="PNG",
                   help="画折线图并保存；不写路径时存到 data/plots/<序列>.png")
    p.add_argument("--mark", type=_dates, default=[], metavar="日期,日期",
                   help="在图上用竖线标出这些日期，逗号分隔")
    args = p.parse_args(argv)
    raw = yf_close(args.series) if args.yf else fred(args.series)
    s = window(raw, args.start, args.end)
    if s.empty:
        print(f"[data] {args.series} 在 {args.start} ~ {args.end} 之间没有数据", file=sys.stderr)
        return 1
    print(s.tail(args.n).to_string())
    if args.plot is not None:
        path = Path(args.plot) if args.plot else PLOT_DIR / f"{_cache_path(args.series).stem}.png"
        print(f"\n图已保存：{plot(s, path, args.mark)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
