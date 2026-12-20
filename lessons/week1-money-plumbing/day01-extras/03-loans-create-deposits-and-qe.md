# 03 · 贷款创造存款与 QE · 深挖与题库

> 上一篇：[02 钱的分层](02-money-hierarchy-reserves-vs-deposits.md) · 下一篇：[04 货基与 ON RRP](04-mmf-repo-and-on-rrp.md)
> **核心讲解已并入 day01**：贷款创造存款、还贷消灭存款、放贷的四条约束在 [M3](../day01.md#m3)；QE 的两种卖方、对比图和 `d01_decisions` 分支在 [M4](../day01.md#m4)。
> 本篇保留：QE 期间准备金的真实数据、误区对照表、额外题库与扩展资源。

---

## 1. 真实数据：QE 让准备金翻了近三倍

| 时间 | 银行准备金（WRESBAL） | 背景 |
|---|---:|---|
| 2019-09 | 约 1.39–1.49 万亿美元 | 缩表后的低点附近，当月回购市场利率飙升 |
| 2021-12-08 | **4.28 万亿美元**（峰值） | 2020–2021 年大规模 QE 之后 |
| 2026-12-16 | 3.00 万亿美元 | 缩表（QT）与 ON RRP 变化之后（D03 详解） |

来源：FRED `WRESBAL`（美联储 H.4.1 周度数据，本仓库缓存于 2026-12-17 拉取）。复现：`uv run python -m tools.data WRESBAL --start 2019-01-01 --plot`。

---

## 2. 三个需要纠正的说法

| 常见说法 | 纠正 |
|---|---|
| 「银行把你的存款借给别人」 | 银行放贷时**创造**新存款，不是挪用旧存款 |
| 「QE 就是央行给银行发钱，银行再借给企业」 | QE 是资产互换，银行权益不变；准备金无法借给非银。QE 主要通过利率和资产组合再平衡起作用 |
| 「准备金越多，银行放贷就越多（货币乘数）」 | 美国法定准备金率自 2020-03-26 起为 0%。放贷主要受借款需求、资本和利率约束 |

---

## ✅ 额外题库

1. 一个朋友说：「美联储 QE 之后，银行准备金暴增，所以银行一定会疯狂放贷。」请用 day01 M3 的「四条约束」反驳他。
2. 商业银行从养老金买入 100 国债（`d01_decisions` 分支 C），和美联储从养老金买入 100 国债（`d01_contrasts` ①），对**准备金总量**和**存款总量**的影响有什么异同？
3. 一家银行准备金 100、存款 100。企业从它这里贷款 100 后，把这笔存款全部转给另一家银行的供应商。这家银行的准备金还剩多少？银行体系的准备金总量呢？

<details><summary>看答案</summary>

1. 准备金多了只说明结算能力充足。放贷还要看有没有还得起钱的借款人、资本充足率够不够、利率是否有利可图。例如 2020–2021 年准备金暴增期间，企业贷款并没有同比例增长（⚠️ 可用 FRED `BUSLOANS` 自行验证）。
2. 相同点：存款都 +100，权益都不变。不同点：商业银行买债时准备金总量**不变**（它用记存款的方式付款）；美联储买债时准备金总量 **+100**（美联储资产增加，见 day01 M6 判定树第一问）。
3. 这家银行准备金 100 → 0，供应商的银行 +100；体系准备金总量不变。这就是 day01 M3 说的「流动性约束」：放贷本身不消耗准备金，存款**转走**时准备金才跟着走。
</details>

---

## 📚 扩展资源

图例：✅ 已检索确认（2026-12-18）· 🔎 搜索链接 · ⚠️ 未逐条核实

| 渠道 | 资源 | 怎么用 |
|---|---|---|
| 论文 | ✅ 英格兰银行 McLeay, Radia, Thomas《[Money creation in the modern economy](https://www.bankofengland.co.uk/quarterly-bulletin/2014/q1/money-creation-in-the-modern-economy)》（2014 Q1，14 页） | **本篇最重要的延伸阅读**。重点读开头的「两个常见误解」和 QE 一节，配合翻译工具约 40 分钟 |
| YouTube | ✅ 英格兰银行配套视频 [youtube.com/watch?v=CvRAqR2pAgw](https://www.youtube.com/watch?v=CvRAqR2pAgw)（链接出自上面那篇文章页面） | 先看视频建立画面感，再读论文 |
| YouTube | 🔎 [Joseph Wang QE reserves explained](https://www.youtube.com/results?search_query=Joseph+Wang+QE+reserves+explained) | Blockworks「Forward Guidance」等节目中有他讲 QE 与准备金的访谈 |
| 官方 | ✅ 美联储《[Reserve Requirements](https://www.federalreserve.gov/monetarypolicy/reservereq.htm)》 | 一页确认「法定准备金率 0%」这一事实，以及美联储为什么认为它已不重要 |
| 经典书 | ✅ Joseph Wang《Central Banking 101》 | 前几章讲 QE 与银行资产负债表，比教科书贴近实务。D03 还会继续用 |
| X | ✅ Steven Kelly `@StevenKelly49`（来自其 Substack 页面；该页注明他目前在公共部门任职、写作暂停） | 银行危机与银行监管视角，2023 年 SVB 事件期间的分析很有价值，可翻看历史推文 |
| X | ⚠️ Nick Timiraos `@NickTimiraos` | WSJ 首席经济记者，美联储政策动向的重要信息源 |
| GitHub | ✅ [kennt/monetary-economics](https://github.com/kennt/monetary-economics)：Godley & Lavoie《Monetary Economics》存量流量一致（SFC）模型的 Notebook 实现 | **选读，适合工程师**：用代码模拟「部门之间资产负债必须对得上」的宏观模型。PyPI 上另有 `sfc-models` 包（作者 Brian Romanchuk）。D07 之后再看 |
