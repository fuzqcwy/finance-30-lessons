"""拉宏观与价格数据，带本地 CSV 缓存（data/cache/，不进 git）。

  FRED（美联储圣路易斯分行，免 key 的 CSV 接口）：
      uv run python -m tools.data DGS30          # 30 年期美债收益率
      uv run python -m tools.data DEXJPUS        # USDJPY
  yfinance（非官方 Yahoo 接口，可能限流或失效）：
      uv run python -m tools.data --yf GC=F      # 黄金期货
      uv run python -m tools.data --yf BTC-USD

常用 FRED 序列（第 1–2 周会用）：
  DGS30 30Y 美债 | DGS10 10Y | DFII10 10Y 实际利率(TIPS) | SOFR 担保隔夜融资利率
  RRPONTSYD 隔夜逆回购余额 | WTREGEN 财政部 TGA | WRESBAL 银行准备金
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
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
DEFAULT_MAX_AGE_HOURS = 12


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


def yf_close(ticker: str, period: str = "5y", max_age_hours: float = DEFAULT_MAX_AGE_HOURS) -> pd.Series:
    path = _cache_path(f"yf_{ticker}")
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


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="拉 FRED / yfinance 数据并显示最近几行")
    p.add_argument("series", help="FRED 序列名，或配合 --yf 的行情代码")
    p.add_argument("--yf", action="store_true", help="用 yfinance 拉行情")
    p.add_argument("-n", type=int, default=10, help="显示最近 n 行")
    args = p.parse_args(argv)
    s = yf_close(args.series) if args.yf else fred(args.series)
    print(s.dropna().tail(args.n).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
