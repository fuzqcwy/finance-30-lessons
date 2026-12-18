"""第 4 周历史极端行情盲测引擎（--as-of 硬截断未来数据 + 逐节点交易结算与 Brier 评分）。

用法示例：
  uv run python -m tools.replay --list-scenarios
  uv run python -m tools.replay --as-of 2024-07-31 --assets ^GSPC,GC=F,BTC-USD --macro DGS30,DEXJPUS
  uv run python -m tools.replay --settle --asset ^GSPC --entry 2024-07-31 --exit 2024-08-09 --direction long --stop-pct 0.03
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from tools import data as data_tool
from tools import pricing as pricing_tool
from tools import risk as risk_tool

SCENARIO_WINDOWS: dict[str, dict[str, object]] = {
    "2020-covid": {
        "title": "D23 历史盲测一：2020 美元流动性危机",
        "start": "2020-02-15",
        "end": "2020-04-30",
        "checkpoints": ["2020-02-24", "2020-03-09", "2020-03-16", "2020-03-23", "2020-04-15"],
        "focus": "跨资产相关性趋近 1 时的自动缩仓与熔断纪律",
    },
    "2022-hiking": {
        "title": "D24 历史盲测二：2022 激进加息股债双杀",
        "start": "2022-01-03",
        "end": "2022-10-31",
        "checkpoints": ["2022-01-24", "2022-03-16", "2022-06-15", "2022-09-21", "2022-10-14"],
        "focus": "宏观逆风档位下降仓与过滤逆势抄底",
    },
    "2024-yen-carry": {
        "title": "D25 历史盲测三：2024 日元套息平仓冲击",
        "start": "2024-07-01",
        "end": "2024-08-30",
        "checkpoints": ["2024-07-11", "2024-07-31", "2024-08-02", "2024-08-05", "2024-08-15"],
        "focus": "汇率波动预警、事件日规避与跳空风控",
    },
    "2023-2024-tailwind": {
        "title": "D26 历史盲测四：流动性顺风趋势期",
        "start": "2023-10-25",
        "end": "2024-03-29",
        "checkpoints": ["2023-11-02", "2023-12-14", "2024-01-19", "2024-02-22", "2024-03-28"],
        "focus": "顺风档位持仓耐心与 ATR 跟踪止损执行",
    },
}


def slice_as_of(series: pd.Series, as_of: str | pd.Timestamp) -> pd.Series:
    """严格截断至 as_of（含当天），彻底杜绝未来数据泄漏。"""
    cutoff = pd.Timestamp(as_of)
    s = series.dropna().sort_index()
    return s.loc[s.index <= cutoff]


def build_snapshot(
    series_map: dict[str, pd.Series],
    as_of: str | pd.Timestamp,
    lookback_days: int = 60,
) -> dict[str, object]:
    """生成截至 as_of 的历史盲测切片（最新价、5D/20D 变动、14D 波动代理、60D 跨资产相关性）。"""
    cutoff = pd.Timestamp(as_of)
    sliced: dict[str, pd.Series] = {}
    info_map: dict[str, dict[str, object]] = {}

    for name, raw in series_map.items():
        s = slice_as_of(raw, cutoff)
        if s.empty:
            continue
        sliced[name] = s
        last_val = float(s.iloc[-1])
        chg_5d = float(s.iloc[-1] / s.iloc[-6] - 1.0) if len(s) >= 6 and s.iloc[-6] != 0 else float("nan")
        chg_20d = float(s.iloc[-1] / s.iloc[-21] - 1.0) if len(s) >= 21 and s.iloc[-21] != 0 else float("nan")
        atr_proxy = risk_tool.atr_from_close(s, period=14).dropna()
        atr_pct = float(atr_proxy.iloc[-1] / abs(last_val)) if (not atr_proxy.empty and abs(last_val) > 1e-12) else float("nan")
        info_map[name] = {
            "last_date": s.index[-1].strftime("%Y-%m-%d"),
            "last_value": last_val,
            "chg_5d_pct": chg_5d,
            "chg_20d_pct": chg_20d,
            "atr_14_pct": atr_pct,
        }

    if not sliced:
        raise ValueError(f"在 {cutoff.strftime('%Y-%m-%d')} 及之前未找到任何可用数据")

    corrs: dict[str, dict[str, float]] = {}
    names = list(sliced.keys())
    for i, a in enumerate(names):
        corrs[a] = {}
        for j, b in enumerate(names):
            if i == j:
                corrs[a][b] = 1.0
            else:
                rc = pricing_tool.rolling_correlation(sliced[a], sliced[b], window=lookback_days).dropna()
                corrs[a][b] = float(rc.iloc[-1]) if not rc.empty else float("nan")

    return {
        "as_of": cutoff.strftime("%Y-%m-%d"),
        "series": info_map,
        "correlations": corrs,
    }


def settle_decision(
    series: pd.Series,
    entry_date: str | pd.Timestamp,
    exit_date: str | pd.Timestamp,
    direction: str,
    stop_pct: float,
    risk_pct: float = 0.01,
    account: float = 100_000.0,
    macro_mult: float = 1.0,
    fee_bps: float = 10.0,
) -> dict[str, object]:
    """按历史真实路径结算单笔盲测决策（含盘中/跳空跌穿止损价的实际成交模拟）。"""
    s = series.dropna().sort_index()
    t0 = pd.Timestamp(entry_date)
    t1 = pd.Timestamp(exit_date)
    entry_slice = s.loc[s.index <= t0]
    if entry_slice.empty:
        raise ValueError(f"在入场日 {entry_date} 及之前无价格数据")
    actual_entry_date = entry_slice.index[-1]
    entry_px = float(entry_slice.iloc[-1])

    path = s.loc[(s.index > actual_entry_date) & (s.index <= t1)]
    if path.empty:
        raise ValueError(f"在 ({actual_entry_date.strftime('%Y-%m-%d')}, {exit_date}] 区间内无价格数据")

    if direction == "long":
        stop_px = entry_px * (1.0 - stop_pct)
    elif direction == "short":
        stop_px = entry_px * (1.0 + stop_pct)
    else:
        raise ValueError("direction 必须为 'long' 或 'short'")

    sz = risk_tool.position_size(account, risk_pct, entry_px, stop_px, risk_budget_mult=macro_mult)
    exit_px = float(path.iloc[-1])
    actual_exit_date = path.index[-1].strftime("%Y-%m-%d")
    exit_reason = "checkpoint_exit"

    for dt, px in path.items():
        px_f = float(px)
        if (direction == "long" and px_f <= stop_px) or (direction == "short" and px_f >= stop_px):
            # 若跳空越过止损价，按真实收盘价成交，暴露跳空滑点风险
            exit_px = px_f
            actual_exit_date = dt.strftime("%Y-%m-%d")
            exit_reason = "stop_loss"
            break

    fee_cost = sz["units"] * (entry_px + exit_px) * (fee_bps / 10_000.0)
    gross_pnl = sz["units"] * ((exit_px - entry_px) if direction == "long" else (entry_px - exit_px))
    net_pnl = gross_pnl - fee_cost
    r_val = net_pnl / sz["risk_amount"] if sz["risk_amount"] > 0 else 0.0

    return {
        "entry_date": actual_entry_date.strftime("%Y-%m-%d"),
        "entry_price": entry_px,
        "stop_price": stop_px,
        "exit_date": actual_exit_date,
        "exit_price": exit_px,
        "exit_reason": exit_reason,
        "units": sz["units"],
        "risk_amount": sz["risk_amount"],
        "net_pnl": float(net_pnl),
        "r_multiple": float(r_val),
    }


def score_replay_session(
    trades: list[dict[str, float]],
    predictions: list[tuple[float, int]],
) -> dict[str, float | int]:
    """汇总一场历史盲测的交易总 R、胜率、期望值与概率预测 Brier 分数。"""
    df = pd.DataFrame(trades) if trades else pd.DataFrame(columns=["r_multiple"])
    st = risk_tool.trade_stats(df)
    br = risk_tool.brier_score([p for p, _ in predictions], [o for _, o in predictions]) if predictions else float("nan")
    return {
        "trades": st["count"],
        "win_rate": st["win_rate"],
        "total_r": st["total_r"],
        "expectancy_r": st["expectancy_r"],
        "brier_score": br,
    }


def _load_named_series(name: str, is_yf: bool, csv_dir: Path | None) -> pd.Series:
    safe = name.replace("=", "_").replace("^", "_").replace("/", "_")
    prefix = "yf_" if is_yf else "fred_"
    if csv_dir is not None:
        p = csv_dir / f"{prefix}{safe}.csv"
        if not p.exists():
            raise FileNotFoundError(f"离线盲测目录缺少文件：{p}")
        df = pd.read_csv(p, na_values=["."])
        return pd.Series(
            pd.to_numeric(df.iloc[:, 1], errors="coerce").to_numpy(),
            index=pd.to_datetime(df.iloc[:, 0]),
            name=name,
        ).dropna()
    return data_tool.yf_close(name, period="10y") if is_yf else data_tool.fred(name)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="第 4 周历史极端行情盲测工具（严格截断未来数据）")
    parser.add_argument("--list-scenarios", action="store_true", help="列出内置四大历史盲测剧本")
    parser.add_argument("--as-of", type=str, help="盲测截断日期 YYYY-MM-DD（绝不泄漏该日之后的数据）")
    parser.add_argument("--assets", type=str, default="^GSPC,GC=F,BTC-USD", help="yfinance 标的列表，逗号分隔")
    parser.add_argument("--macro", type=str, default="DGS30,DEXJPUS", help="FRED 宏观序列列表，逗号分隔")
    parser.add_argument("--lookback", type=int, default=60, help="滚动相关性窗口（交易日）")
    parser.add_argument("--csv-dir", type=Path, default=None, help="优先从指定目录读取 CSV（离线/测试用）")

    parser.add_argument("--settle", action="store_true", help="结算一笔盲测决策")
    parser.add_argument("--asset", type=str, help="结算标的（yfinance 代码）")
    parser.add_argument("--entry", type=str, help="入场日期 YYYY-MM-DD")
    parser.add_argument("--exit", type=str, help="检查点出场日期 YYYY-MM-DD")
    parser.add_argument("--direction", choices=["long", "short"], default="long")
    parser.add_argument("--stop-pct", type=float, default=0.03)
    parser.add_argument("--macro-mult", type=float, default=1.0)
    args = parser.parse_args(argv)

    if args.list_scenarios:
        print("### 内置四大历史盲测剧本（D23–D26）\n")
        for key, meta in SCENARIO_WINDOWS.items():
            cps = ", ".join(meta["checkpoints"])
            print(f"- **{key}** | {meta['title']}（{meta['start']} ~ {meta['end']}）")
            print(f"  - 核心考验：{meta['focus']}")
            print(f"  - 推荐节点：{cps}")
        return 0

    if args.settle:
        if not (args.asset and args.entry and args.exit):
            print("结算模式必须提供 --asset, --entry, --exit", file=sys.stderr)
            return 1
        s = _load_named_series(args.asset, is_yf=True, csv_dir=args.csv_dir)
        res = settle_decision(
            s, entry_date=args.entry, exit_date=args.exit,
            direction=args.direction, stop_pct=args.stop_pct, macro_mult=args.macro_mult,
        )
        print(f"### 盲测决策结算：{args.asset}（{args.direction}）\n")
        print(f"- 入场：{res['entry_date']} @ {res['entry_price']:,.2f} | 预设止损：{res['stop_price']:,.2f}")
        print(f"- 出场：{res['exit_date']} @ {res['exit_price']:,.2f}（原因：{res['exit_reason']}）")
        print(f"- 净盈亏：{res['net_pnl']:+,.2f} | R 倍数：{res['r_multiple']:+.2f}R")
        return 0

    if not args.as_of:
        print("请提供 --as-of YYYY-MM-DD，或使用 --list-scenarios / --settle", file=sys.stderr)
        return 1

    series_map: dict[str, pd.Series] = {}
    for a in [x.strip() for x in args.assets.split(",") if x.strip()]:
        series_map[a] = _load_named_series(a, is_yf=True, csv_dir=args.csv_dir)
    for m in [x.strip() for x in args.macro.split(",") if x.strip()]:
        series_map[m] = _load_named_series(m, is_yf=False, csv_dir=args.csv_dir)

    snap = build_snapshot(series_map, as_of=args.as_of, lookback_days=args.lookback)
    print(f"### 历史盲测切片（截至 {snap['as_of']}，未来数据已硬截断）\n")
    print("| 序列 | 最新日期 | 最新值 | 5日变动 | 20日变动 | 14日日均波幅 |")
    print("|---|---|---:|---:|---:|---:|")
    for name, info in snap["series"].items():
        c5 = f"{info['chg_5d_pct']:+.2%}" if pd.notna(info["chg_5d_pct"]) else "N/A"
        c20 = f"{info['chg_20d_pct']:+.2%}" if pd.notna(info["chg_20d_pct"]) else "N/A"
        atr_s = f"{info['atr_14_pct']:.2%}" if pd.notna(info["atr_14_pct"]) else "N/A"
        print(f"| {name} | {info['last_date']} | {info['last_value']:,.2f} | {c5} | {c20} | {atr_s} |")

    print(f"\n#### 截至 {snap['as_of']} 的 {args.lookback} 日滚动相关性\n")
    names = list(snap["correlations"].keys())
    print("| 标的 | " + " | ".join(names) + " |")
    print("|---|" + "|".join(["---:"] * len(names)) + "|")
    for a in names:
        vals = [f"{snap['correlations'][a][b]:+.2f}" if pd.notna(snap["correlations"][a][b]) else "N/A" for b in names]
        print(f"| {a} | " + " | ".join(vals) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
