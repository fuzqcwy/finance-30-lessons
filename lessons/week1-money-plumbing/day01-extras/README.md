# D01 补充讲义 · 导读与阅读路径

> 适用对象：**会计零基础**、做过基金 / 股票 / 黄金 / BTC 交易、生活在美国、目标是「自己做交易决策」的学习者（画像见 [learner-profile.md](../../../roadmap/learner-profile.md)）。
> 定位：补齐读 [day01.md](../day01.md) 前必须有的**最小背景**，专门拆解三个卡点：**准备金 vs 存款**、**贷款创造存款 / QE**、**货基与 ON RRP**。
> 原则：不加新主题，只把 day01 里已经出现的概念讲透；所有账表数字由 `tools/ledger.py` 跑出，标注「示例」。

---

## 1. 这套补充讲义解决什么问题

day01 默认你已经会看资产负债表（Balance Sheet），所以一上来就是「美联储资产 +100、负债 +100」。如果你没学过会计，会出现「每个字都认识，但连起来不懂」。根源只有一个：**还没有建立「每一笔钱都同时是某人的资产和另一个人的负债」这个视角**。

补充讲义按依赖关系排序，每篇只解决一个问题：

| # | 文档 | 解决的问题 | 对应 day01 段落 | 精读时长 |
|---|---|---|---|---|
| 01 | [资产负债表与复式记账](01-balance-sheet-basics.md) | 资产、负债、权益是什么？为什么一笔交易至少动两个科目？ | 全篇的前提 | 25 分钟 |
| 02 | [钱的分层：准备金 vs 存款](02-money-hierarchy-reserves-vs-deposits.md) | 为什么美元有「两种钱」？为什么普通人和基金没有准备金？ | §1「三层货币金字塔」 | 25 分钟 |
| 03 | [贷款创造存款与 QE](03-loans-create-deposits-and-qe.md) | 银行凭什么「凭空」放贷？央行买债到底改变了什么？ | §2 第 ①② 笔 | 30 分钟 |
| 04 | [货币基金、回购与 ON RRP](04-mmf-repo-and-on-rrp.md) | 货基是什么？「逆回购」谁借给谁？为什么叫「抽水」？ | §2 第 ④⑤ 笔 | 30 分钟 |
| 05 | [综合自测、误区清单与交易连接](05-self-test-and-trading-links.md) | 我真的懂了吗？这些机制和我的交易决策有什么关系？ | §3 验收 + 传导路径 | 30 分钟 |

---

## 2. 推荐阅读路径（与 day01 正课交织）

你选择了「工作日读正课、周末集中补充」，因此给出**周末集中版**作为主路线；如果某天时间充裕，也可以用「穿插版」。

### 路线 A · 周末集中版（推荐，约 2.5 小时，分两段）

**周六上午（约 80 分钟）：先补地基，再读正课**

1. 读 [01 资产负债表](01-balance-sheet-basics.md)，做完文末 3 道自测题。**过关标准**：能不看讲义，画出「你从银行取 100 美元现金」时你和银行两张表的变化。
2. 读 [02 钱的分层](02-money-hierarchy-reserves-vs-deposits.md)。**过关标准**：能说清 Zelle 转账时，「你的存款」和「银行的准备金」各自怎么动。
3. 读 [day01.md](../day01.md) §1（三层金字塔），此时应当能顺畅读懂。
4. 读 [03 贷款创造存款与 QE](03-loans-create-deposits-and-qe.md)，然后读 day01 §2 的第 ①②③ 笔。
5. 读 [04 货基与 ON RRP](04-mmf-repo-and-on-rrp.md)，然后读 day01 §2 的第 ④⑤ 笔和「三条反直觉规律」。

**周六下午或周日（约 70 分钟）：对练 + 验收 + 扩展**

6. 对仓库 AI 发送 **`开始 D01 对练`**，完成 25–40 分钟的角色扮演。
7. 让 AI 跑一遍对照实验：`uv run python -m scenarios.d01_contrasts`（或直接说「跑一下 D01 对照实验」），对照 [05](05-self-test-and-trading-links.md) 里的预测题逐笔核对。
8. 做 [05 综合自测](05-self-test-and-trading-links.md)，错题记录到 `journal/daily/D01.md`。
9. 从每篇文末的「扩展资源」里**只挑 1 个**看（推荐顺序见下一节），不要贪多。

### 路线 B · 穿插版（单日 90 分钟）

`01 → day01 §1 → 02 → 03 → day01 §2 ①②③ → 04 → day01 §2 ④⑤ → 开始 D01 对练 → 05`

### 每篇的统一读法（苏格拉底式）

每篇都以 **「🤔 先猜」** 开头。请**先写下你的答案再往下读**，哪怕是瞎猜。答案折叠在 `<details>` 里。研究反复表明：先预测、再对答案，比直接读结论记得牢得多；猜错的那一刻恰恰是学习发生的时候（见仓库 [methods/](../../../methods/) 里的学习方法）。

---

## 3. 概念地图：day01 的每个术语在哪里讲

| day01 术语 | 英文 | 在哪篇讲 |
|---|---|---|
| 资产 / 负债 / 权益、资产 = 负债 + 权益 | Asset / Liability / Equity | 01 |
| 复式记账、T 型账户 | Double-Entry Bookkeeping / T-account | 01 |
| 存款 | Deposit | 01（个人视角）、02（银行视角） |
| 准备金、准备金账户 | Reserves / Reserve Account | 02 |
| 中央银行、美联储 | Central Bank / Federal Reserve | 02 |
| 现钞 | Currency | 02、03 |
| 非银金融机构 | NBFI (Non-Bank Financial Intermediation) | 02、04 |
| 贷款创造存款、还贷消灭存款 | Loans Create Deposits | 03 |
| 资本充足率、流动性要求 | Capital Ratio / Liquidity Requirement | 03 |
| 量化宽松（QE）、资产互换 | Quantitative Easing / Asset Swap | 03 |
| 准备金利率 | IORB (Interest on Reserve Balances) | 03、04 |
| 货币市场基金（货基） | Money Market Fund (MMF) | 04 |
| 回购 / 逆回购、隔夜逆回购便利 | Repo / Reverse Repo / ON RRP | 04 |
| 存单 | Certificate of Deposit (CD) | 04 |
| RRP 抽水 / 放水 | RRP Drain / Release | 04 |
| 财政部一般账户（预告，D03 主讲） | TGA (Treasury General Account) | 04、05 |
| 零对手方风险资产（黄金、BTC） | No Counterparty Risk | 05 |

---

## 4. 扩展资源总表（只挑 1–2 个，不要全看）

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

## 5. 学完 D01 你应该能做到

- [ ] 给任意一笔交易画出所有相关主体的资产负债表变化，并校验「资产 = 负债 + 权益」。
- [ ] 一句话说清：存款是**银行**的负债，准备金是**美联储**的负债，现钞也是**美联储**的负债。
- [ ] 判断一笔交易会不会改变**银行体系的准备金总量**，并说出理由。
- [ ] 解释为什么「RRP 余额下降」和「准备金上升」常被市场解读为流动性放水（D03 会细化）。
- [ ] 对自己持有的每一样资产，说出它是**谁的负债**（或不是任何人的负债）。
