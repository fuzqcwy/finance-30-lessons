# D01 进阶深挖讲义 · 导读与学习路径

> 适用对象：**会计零基础**、交易过基金 / 股票 / 黄金 / BTC、生活在美国、目标是「独立做交易决策」的学习者（画像见 [learner-profile.md](../../../roadmap/learner-profile.md)）。
> 定位：主文是 [day01.md](../day01.md)（零基础建立 D01 核心框架）。本目录是**独立可读的进阶讲义**——每篇开头自带 1 分钟前情提要，不翻主文也能通读；主体专攻**机制边界深挖、真实案例与 FRED 数据解剖、3 道递进题（夯实 → 举一反三 → 实战排雷）**，以及**向金融分析与交易决策的迁移**。
> 严谨约定：所有账表数字均由 `tools/ledger.py` 与 `scenarios/d01_*.py` 确定性核算并标注「示例」；真实数据注明 FRED 序列、来源与日期；宏观到资产价格的传导统一标注为「待检验假设（D14 实证）」。

---

## 1. 全套目录与深度产出地图

| # | 文档 | 对应主文 & 子技能 | 深度扩展重点（主文之外的新增内容） | 配套引擎 / 数据 | 预计时长 |
|---|---|---|---|---|---:|
| 01 | [资产负债表与杠杆边界](01-balance-sheet-basics.md) | [M1](../day01.md#m1) · S1 | 权益变动与利润表连接；**资不抵债 vs 流动性枯竭**；**2x Margin 强平的 T 账本质**；银行 vs 科技公司资产负债表快速读法 | `d01_extras`（01 篇） | 20–25 分钟 |
| 02 | [货币分层与兑付链条](02-money-hierarchy-reserves-vs-deposits.md) | [M2](../day01.md#m2)、[M6](../day01.md#m6) · S2 | 跨行日终净额轧差（Netting）与 Fedwire；银行挤兑账本推演；**稳定币资产负债表与 2023-03 USDC 脱锚复盘** | `d01_extras`（02 篇） | 20–25 分钟 |
| 03 | [贷款约束、QE 与财政直达](03-loans-create-deposits-and-qe.md) | [M3](../day01.md#m3)、[M4](../day01.md#m4) · S3–S4 | 放贷外流与净息差/资本约束；**`WRESBAL` vs `BUSLOANS` 反驳货币乘数**；**纯 QE 与财政补贴直达的净资产差异** | `d01_extras`（03 篇）+ FRED | 20–25 分钟 |
| 04 | [货基、私人回购与利率走廊](04-mmf-repo-and-on-rrp.md) | [M5](../day01.md#m5) · S5–S6 | 私人回购与折扣率（Haircut）；**利率走廊（IORB / ON RRP）与 2019-09 SOFR 飙升至 5.25%**；货基四选一路由；D03 谜题脚手架 | `d01_extras`（04 篇）+ FRED `SOFR`/`RRPONTSYD` | 20–25 分钟 |
| 05 | [综合自测与交易连接](05-self-test-and-trading-links.md) | 全部 + [M7](../day01.md#m7) · S1–S7 | 7 笔预测表、8 道误区、**3 条新闻话术真伪拆解**、**个人持仓对手方审计清单（衔接 D15）**、假设-证伪模板、费曼检验 | `d01_contrasts` + `d01_holdings` | 30–35 分钟 |

后台一键核验本目录全部新增账本数字：

```bash
uv run python -m scenarios.d01_extras
```

---

## 2. 两条推荐学习路径（总计约 2 小时，可拆分）

### 路线 A · 周末两段通读（推荐，系统夯实）

- **上半场（约 45–50 分钟）**：读 [01](01-balance-sheet-basics.md) → [02](02-money-hierarchy-reserves-vs-deposits.md)。重点把「杠杆强平 / 资不抵债 / 净额轧差 / 稳定币兑付链」落到 T 账上，每篇 3 道题闭卷做完再展开。
- **下半场（约 45–50 分钟）**：读 [03](03-loans-create-deposits-and-qe.md) → [04](04-mmf-repo-and-on-rrp.md)。跑一遍 `uv run python -m scenarios.d01_extras`，对比货基四选一表与 FRED 真实数据，带着 04 篇谜题进入 D03。
- **隔天验收（约 30–35 分钟）**：完成 `开始 D01 对练` 之后，闭卷做 [05](05-self-test-and-trading-links.md)，把错题和待检验假设记入 [journal/daily/D01.md](../../../journal/daily/D01.md)。

### 路线 B · 按薄弱子技能 S1–S7 跳读（时间紧张时）

先对照 [journal/daily/D01.md](../../../journal/daily/D01.md) 第 5 节的 S1–S7 评分，只挑低于 4 分的模块补强：

- **S1（复式记账与杠杆边界）薄弱** → 只读 [01](01-balance-sheet-basics.md)，优先做第 1–2 题。
- **S2（两层货币与非银风险）薄弱** → 只读 [02](02-money-hierarchy-reserves-vs-deposits.md)，重点看 USDC 脱锚账本。
- **S3 / S4（放贷约束与 QE 本质）薄弱** → 只读 [03](03-loans-create-deposits-and-qe.md)，重点看「纯 QE vs 财政发钱」对照。
- **S5 / S6（货基、回购与准备金变动）薄弱** → 只读 [04](04-mmf-repo-and-on-rrp.md)，重点看货基四选一表与 2019-09 SOFR 案例。
- **S7（交易应用与新闻排雷）薄弱** → 直接做 [05](05-self-test-and-trading-links.md) 第 3–4 节。

> **读法提示**：正文标有 🔍 的段落属于交易/机构进阶选读，时间紧时可先跳过；每篇 3 道题均按「① 账本夯实 → ② 举一反三变式 → ③ 实战排雷」递增，每题独立折叠答案，方便手机端（Google Docs）逐题核对。每篇文末都有 1 句 AI 追问口令，随时可直接发给仓库 AI 做苏格拉底式加练。

---

## 3. 概念地图：D01 核心术语在哪里查

| 术语 | 英文 | day01 主文 | 进阶深挖 |
|---|---|---|---|
| 资产 / 负债 / 权益、复式记账 | Asset / Liability / Equity / Double-Entry | [M1](../day01.md#m1) | [01](01-balance-sheet-basics.md) |
| 资不抵债 / 流动性枯竭 / 融资强平 | Insolvency / Illiquidity / Margin Call | —（本目录新增） | [01](01-balance-sheet-basics.md) |
| 准备金 / 存款 / 货币分层 | Reserves / Deposit / Hierarchy of Money | [M2](../day01.md#m2)、[M6](../day01.md#m6) | [02](02-money-hierarchy-reserves-vs-deposits.md) |
| 日终净额轧差 / 稳定币脱锚 | Netting / Stablecoin Depeg | —（本目录新增） | [02](02-money-hierarchy-reserves-vs-deposits.md) |
| 贷款创造存款 / 资本与流动性约束 | Loans Create Deposits / Capital & Liquidity | [M3](../day01.md#m3) | [03](03-loans-create-deposits-and-qe.md) |
| 量化宽松（QE） / 财政补贴直达 | QE / Fiscal Transfer | [M4](../day01.md#m4)（QE） | [03](03-loans-create-deposits-and-qe.md) |
| 货币基金 / 回购与折扣率 / ON RRP | MMF / Repo & Haircut / ON RRP | [M5](../day01.md#m5) | [04](04-mmf-repo-and-on-rrp.md) |
| 利率走廊（IORB / ON RRP）/ SOFR | Interest Rate Corridor / SOFR | [M3](../day01.md#m3)、[M5](../day01.md#m5) | [04](04-mmf-repo-and-on-rrp.md) |
| 财政部一般账户（预告，D03 主讲） | TGA (Treasury General Account) | [M6](../day01.md#m6) | [04](04-mmf-repo-and-on-rrp.md)、[05](05-self-test-and-trading-links.md) |
| 对手方风险 / 零对手方风险资产 | Counterparty Risk / No Counterparty Risk | [M7](../day01.md#m7) | [05](05-self-test-and-trading-links.md) |

---

## 4. 扩展资源总表（每周只挑 1–2 个）

图例：✅ = 已检索确认链接存在（2026-12-18）；🔎 = YouTube / X 搜索链接；⚠️ = 未逐条核实。

| 优先级 | 类型 | 资源 | 推荐理由 | 配合哪篇 |
|---|---|---|---|---|
| ★★★ | 论文 + 视频 | 英格兰银行（BoE）《Money creation in the modern economy》（2014 Q1）及配套视频 | 央行官方阐明「贷款创造存款、货币乘数是误解」，14 页，英文清晰 | [03](03-loans-create-deposits-and-qe.md) |
| ★★★ | 公开课 | Perry Mehrling《Economics of Money and Banking》（Coursera 免费旁听） | 全程用资产负债表讲货币分层，前 4 讲对应本周骨架 | [02](02-money-hierarchy-reserves-vs-deposits.md)、[03](03-loans-create-deposits-and-qe.md) |
| ★★☆ | 官方博客 | 纽约联储 Liberty Street Economics《How the Fed's Overnight Reverse Repo Facility Works》（2022-01） | 一页讲清 ON RRP 交易方向、参与者与利率地板作用 | [04](04-mmf-repo-and-on-rrp.md) |
| ★★☆ | 经典书 | Joseph Wang《Central Banking 101》 | 前纽约联储交易员写的管道实务入门，D03 也会继续用 | [03](03-loans-create-deposits-and-qe.md)、[04](04-mmf-repo-and-on-rrp.md) |
| ★★☆ | GitHub | `beancount/beancount` | 工程师友好的纯文本复式记账，记一个月自己的账可彻底内化恒等式 | [01](01-balance-sheet-basics.md) |
| ★☆☆ | 经典书 | Lyn Alden《Broken Money》（2023） | 以「货币即分层账本」串联银行货币、黄金与 BTC（批判性阅读） | [02](02-money-hierarchy-reserves-vs-deposits.md)、[05](05-self-test-and-trading-links.md) |
| ★☆☆ | X | Joseph Wang `@FedGuy12`、Nick Timiraos `@NickTimiraos` | 前者看流动性管道，后者跟踪美联储政策事实 | [04](04-mmf-repo-and-on-rrp.md)、[05](05-self-test-and-trading-links.md) |

学完 D01 应达到的 5 项过关标准见 [day01.md 页首](../day01.md)。
