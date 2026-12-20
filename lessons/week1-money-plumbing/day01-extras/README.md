# D01 深挖讲义 · 导读

> 适用对象：**会计零基础**、做过基金 / 股票 / 黄金 / BTC 交易、生活在美国、目标是「自己做交易决策」的学习者（画像见 [learner-profile.md](../../../roadmap/learner-profile.md)）。
> 定位：**主文是 [day01.md](../day01.md)**，它从零会计基础讲起，已吸收本目录原先的核心讲解（资产负债表、货币分层、贷款创造存款与 QE、货基与 ON RRP）。本目录只放 day01 之外的东西：**额外题库、真实数据、综合自测和扩展资源**。
> 原则：不加新主题；所有账表数字由 `tools/ledger.py` 跑出，标注「示例」。

---

## 1. 和 day01 模块的对应关系

| # | 文档 | 对应 day01 模块 | 这里有什么（day01 没有的） | 什么时候做 |
|---|---|---|---|---|
| 01 | [资产负债表 · 题库](01-balance-sheet-basics.md) | [M1](../day01.md#m1) | 会改变权益的交易（收入、盈亏、坏账核销）；Beancount 等记账资源 | 学完 M1 隔一天 |
| 02 | [钱的分层 · 题库](02-money-hierarchy-reserves-vs-deposits.md) | [M2](../day01.md#m2)、[M6](../day01.md#m6) | 行内转账、日终轧差、买稳定币三道题；货币层级理论资源 | 学完 M2 隔一天 |
| 03 | [贷款创造存款与 QE · 深挖](03-loans-create-deposits-and-qe.md) | [M3](../day01.md#m3)、[M4](../day01.md#m4) | QE 期间准备金真实数据（WRESBAL）；误区对照表；英格兰银行论文 | 周末 |
| 04 | [货基与 ON RRP · 深挖](04-mmf-repo-and-on-rrp.md) | [M5](../day01.md#m5) | ON RRP 与准备金真实数据；**留到 D03 揭晓的谜题** | 周末 |
| 05 | [综合自测与交易连接](05-self-test-and-trading-links.md) | 全部 + [M7](../day01.md#m7) | 7 笔预测表、8 道误区判断、费曼检验、和 D03 / D07 / D14 的连接 | `开始 D01 对练` 之后，最好隔一天 |

## 2. 推荐用法

1. **工作日**：只学 [day01.md](../day01.md)（★ 快速通道 60 分钟，或完整通道分 2–3 次）。
2. **周末**（约 60–80 分钟）：
   - 闭卷做 01–04 的额外题库，每篇 5–10 分钟。做题是提取练习，比重读讲义更能记牢。
   - 读 03、04 的真实数据，带着 04 的谜题进入 D03。
   - 做 05 综合自测，错题记进 [journal/daily/D01.md](../../../journal/daily/D01.md)。
   - 从下面的资源总表**只挑 1 个**看。
3. 也可以对仓库 AI 说「**考我 D01 的准备金和 ON RRP**」，用 socratic-tutor 苏格拉底式追问代替自己做题。

### 概念地图：day01 的每个术语在哪里讲

| 术语 | 英文 | day01 模块 | 深挖 |
|---|---|---|---|
| 资产 / 负债 / 权益、资产 = 负债 + 权益 | Asset / Liability / Equity | M1 | 01 |
| 复式记账、T 型账户 | Double-Entry Bookkeeping / T-account | M1 | 01 |
| 存款 | Deposit | M1（个人视角）、M2（银行视角） | 02 |
| 准备金、准备金账户 | Reserves / Reserve Account | M2、M6 | 02 |
| 中央银行、美联储 | Central Bank / Federal Reserve | M2 | 02 |
| 现钞 | Currency | M2、M6 | 02 |
| 非银金融机构 | NBFI (Non-Bank Financial Intermediation) | M2、M5 | 04 |
| 贷款创造存款、还贷消灭存款 | Loans Create Deposits | M3 | 03 |
| 资本充足率、流动性要求 | Capital Ratio / Liquidity Requirement | M3 | 03 |
| 量化宽松（QE）、资产互换 | Quantitative Easing / Asset Swap | M4 | 03 |
| 准备金利率 | IORB (Interest on Reserve Balances) | M3、M5 | 03、04 |
| 货币市场基金（货基） | Money Market Fund (MMF) | M5 | 04 |
| 回购 / 逆回购、隔夜逆回购便利 | Repo / Reverse Repo / ON RRP | M5 | 04 |
| 存单 | Certificate of Deposit (CD) | M5 | 04 |
| RRP 抽水 / 放水 | RRP Drain / Release | M5、M6 | 04 |
| 财政部一般账户（预告，D03 主讲） | TGA (Treasury General Account) | M6 | 04、05 |
| 零对手方风险资产（黄金、BTC） | No Counterparty Risk | M7 | 05 |

---

## 3. 扩展资源总表（只挑 1–2 个，不要全看）

图例：✅ = 2026-12-18 检索确认链接存在；🔎 = YouTube / X 搜索链接（具体视频或账号请自行甄别）；⚠️ = 来自已有知识、未逐条核实。

| 优先级 | 类型 | 资源 | 为什么推荐给你 | 配合哪篇 |
|---|---|---|---|---|
| ★★★ | 论文 + 视频 | 英格兰银行（BoE）《Money creation in the modern economy》（2014 Q1）及配套视频 | 央行官方承认「贷款创造存款、货币乘数是误解」，14 页，英文清晰 | 03 |
| ★★★ | 公开课 | Perry Mehrling《Economics of Money and Banking》（Coursera 免费旁听） | 全程用资产负债表讲货币分层，是本周课程的理论骨架；前 4 讲即可 | 02、03 |
| ★★☆ | 博客 | 纽约联储 Liberty Street Economics《How the Fed's Overnight Reverse Repo Facility Works》（2022-01） | 官方一页讲清 ON RRP 是谁借给谁、为什么存在 | 04 |
| ★★☆ | 书 | Joseph Wang《Central Banking 101》 | 前纽约联储交易员写的，准备金 / RRP / TGA 管道最通俗的一本书，D03 也会用 | 03、04 |
| ★★☆ | GitHub | `beancount/beancount` | 工程师友好的纯文本复式记账；用它记一个月自己的账，复式记账就彻底通了 | 01 |
| ★☆☆ | 书 | Lyn Alden《Broken Money》（2023） | 「货币即账本、账本有层级」视角，连接银行货币、黄金与 BTC，适合你的交易标的 | 02、05 |
| ★☆☆ | X | Joseph Wang `@FedGuy12`、Nick Timiraos `@NickTimiraos` | 前者讲流动性管道，后者是 WSJ 首席美联储记者，跟踪政策动向 | 04、05 |

各篇文末还有更细的分渠道清单（YouTube / X / GitHub / 经典书）。

---

学完 D01 应该能做到的 5 件事，见 [day01 页首](../day01.md)。
