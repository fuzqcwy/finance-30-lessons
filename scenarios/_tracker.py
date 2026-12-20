"""总量追踪表：把一本单币种账逐笔回放，列出每笔之后的「体系总量」，并校验准备金恒等式。

D01 真正要建立的直觉不是某张表的明细，而是：准备金总量、存款总量在哪一笔才会变。
恒等式（美联储也必须资产 = 负债 + 权益）：
    准备金总量 = 美联储资产 − 流通中现钞 − TGA − ON RRP − 美联储权益
（前提：美联储负债只有这几项；D01–D03 的场景都满足。）

用法（在场景脚本末尾）：
    from scenarios._tracker import render_totals
    print(render_totals(lg, banks=["商业银行"]))
"""

from __future__ import annotations

from tools.ledger import Ledger

COLUMNS = ["准备金总量", "活期存款总量", "存单", "ON RRP", "流通中现钞", "TGA", "美联储资产", "美联储权益"]


def _snapshot(lg: Ledger, banks: list[str], fed: str) -> dict[str, float]:
    has_fed = fed in lg.entities
    fed_list = [fed] if has_fed else []
    row = {
        "准备金总量": lg.account_total("assets", "准备金", banks),
        "活期存款总量": lg.account_total("liabilities", "存款", banks),
        "存单": lg.account_total("liabilities", "存单", banks),
        "ON RRP": lg.account_total("liabilities", "RRP", fed_list),
        "流通中现钞": lg.account_total("liabilities", "现钞", fed_list),
        "TGA": lg.account_total("liabilities", "TGA", fed_list),
        "美联储资产": lg.entity(fed).total("assets") if has_fed else 0.0,
        "美联储权益": lg.entity(fed).total("equity") if has_fed else 0.0,
    }
    if has_fed:
        implied = row["美联储资产"] - row["流通中现钞"] - row["TGA"] - row["ON RRP"] - row["美联储权益"]
        if abs(implied - row["准备金总量"]) > 1e-6:
            raise ValueError(f"准备金恒等式不成立：银行端 {row['准备金总量']} ≠ 美联储端推算 {implied}")
    return row


def replay_totals(lg: Ledger, banks: list[str], fed: str = "美联储") -> list[dict]:
    """逐笔回放 lg.history，返回每笔之后的总量。只支持单币种账（D01 场景）。"""
    if set(lg.rates) != {"USD"}:
        raise ValueError("replay_totals 只支持单币种（USD）账本：汇率重估笔无法按原分录回放")
    replay = Ledger(rates=dict(lg.rates))
    for name, ent in lg.entities.items():
        replay.add_entity(name, base=ent.base)
    rows = []
    for tx in lg.history:
        replay.post(tx.description, tx.legs)
        label = tx.description.split("：")[0]
        rows.append({"笔": label, **_snapshot(replay, banks, fed)})
    return rows


def render_totals(lg: Ledger, banks: list[str], fed: str = "美联储") -> str:
    """渲染总量追踪表（markdown）。全为 0 的列省略，保持表格精简。"""
    rows = replay_totals(lg, banks, fed)
    cols = [c for c in COLUMNS if any(abs(r[c]) > 1e-9 for r in rows)]
    lines = [
        "## 总量追踪表（每笔之后；准备金恒等式已逐笔校验 ✓）",
        "",
        "| 笔 | " + " | ".join(cols) + " |",
        "|---|" + "---:|" * len(cols),
    ]
    for r in rows:
        lines.append(f"| {r['笔']} | " + " | ".join(f"{r[c]:,.0f}" for c in cols) + " |")
    return "\n".join(lines) + "\n"
