"""第 3 周各课共用：价格截到同一天、同一套成本、同一组子时段，免得每课口径不一样。

讲义里的统计写死在各课的场景文件里（离线可复现）；加 --live 会用这里的函数从 yfinance、FRED 重算。
"""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from tools import data

CUTOFF = "2026-12-18"
TICKERS = {"SPY": "SPY", "GLD": "GLD", "BTC": "BTC-USD"}
COST_BPS = {"SPY": 3.0, "GLD": 5.0, "BTC": 15.0}  # 单边，D16 的估计
# 子时段在看结果之前按「大约等长」切好，不单独切出第 4 周的盲测窗口
PERIODS = {
    "SPY": [("1993–2002", None, "2002-12-31"), ("2003–2012", "2003-01-01", "2012-12-31"),
            ("2013–2019", "2013-01-01", "2019-12-31"), ("2020–2026", "2020-01-01", None)],
    "GLD": [("2004–2011", None, "2011-12-31"), ("2012–2018", "2012-01-01", "2018-12-31"), ("2019–2026", "2019-01-01", None)],
    "BTC": [("2014–2017", None, "2017-12-31"), ("2018–2020", "2018-01-01", "2020-12-31"),
            ("2021–2023", "2021-01-01", "2023-12-31"), ("2024–2026", "2024-01-01", None)],
}


@lru_cache
def bars(name: str) -> pd.DataFrame:
    return data.yf_ohlc(TICKERS[name]).loc[:CUTOFF]


@lru_cache
def tbill() -> pd.Series:
    return data.fred("DTB3").dropna().loc[:CUTOFF] / 100.0
