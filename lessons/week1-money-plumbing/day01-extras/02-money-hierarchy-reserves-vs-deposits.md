# 02 · 钱的分层：准备金 vs 存款 · 深挖与题库

> 上一篇：[01 资产负债表](01-balance-sheet-basics.md) · 下一篇：[03 贷款创造存款与 QE](03-loans-create-deposits-and-qe.md)
> **核心讲解已并入 day01**：两种钱与货币分层表、分层图、Zelle 结算时序图、「为什么非银没有准备金账户」在 [M2](../day01.md#m2)；美联储资产负债表、准备金公式（含取现）和判定树在 [M6](../day01.md#m6)。
> 本篇保留：额外题库与扩展资源。

---

## ✅ 额外题库

1. 你在 Chase 给同在 Chase 开户的配偶转账 500。Chase 的准备金变了吗？和 day01 M2 的 Zelle 跨行转账比，少了哪一步？
2. 一天之内，Chase 的客户共向 BofA 转出 300，BofA 的客户共向 Chase 转出 200。日终两家银行之间实际划转多少准备金？方向如何？
3. 你用 Chase 存款 1,000 买入 USDC，发行方把这 1,000 存在它的合作银行（不是 Chase）。分别说出第二层（存款）和第三层（稳定币）怎么变，以及准备金总量变没变。

<details><summary>看答案</summary>

1. 没变。同一家银行内部只是负债方换户名（欠你 −500，欠配偶 +500），不需要经过美联储账本，也就没有「用准备金结算」这一步。
2. 轧差后 Chase 净付 100 准备金给 BofA。这就是 day01 M2 括号里说的「先轧差、再用准备金净额结算」。
3. 第二层：你在 Chase 的存款 −1,000，发行方在合作银行的存款 +1,000，存款总量不变。第三层：你多了 1,000 USDC，这是发行方的负债。准备金从 Chase 搬到合作银行，总量不变。
</details>

---

## 📚 扩展资源

图例：✅ 已检索确认（2026-12-18）· 🔎 搜索链接 · ⚠️ 未逐条核实

| 渠道 | 资源 | 怎么用 |
|---|---|---|
| 论文 | ✅ 英格兰银行《[Money in the modern economy: an introduction](https://www.bankofengland.co.uk/quarterly-bulletin/2014/q1/money-in-the-modern-economy-an-introduction)》（2014 Q1） | 用 IOU（欠条）视角讲货币分层，正好对应本篇。英文清晰，用翻译工具辅助即可 |
| 公开课 | ✅ Perry Mehrling《[Economics of Money and Banking](https://www.coursera.org/learn/money-banking)》（Coursera，可免费旁听） | 先看 Lecture 1「The Four Prices of Money」，再看讲货币层级的第 2 讲（⚠️ 讲次标题以课程页为准）。2012 年录制，机制不过时 |
| YouTube | 🔎 [Perry Mehrling Money and Banking lecture](https://www.youtube.com/results?search_query=Perry+Mehrling+Economics+of+Money+and+Banking+lecture) | INET 青年学者计划（YSI）曾组织按周跟读这门课，YouTube 上有讲座录像 |
| 经典书 | ✅ Perry Mehrling《The New Lombard Street: How the Fed Became the Dealer of Last Resort》（Princeton, 2010） | 「货币层级」理论的原始出处。第 1 章即可，全书偏学术，D03 之后再读 |
| 经典书 | ✅ Lyn Alden《Broken Money》（2023） | 核心观点是「货币就是账本，问题在于谁控制账本」，并把银行货币、黄金、BTC 放进同一框架。**最贴合你的三大交易标的**，周末可读前几章 |
| 官方 | ✅ 美联储《[The Fed Explained: What the Central Bank Does](https://www.federalreserve.gov/aboutthefed/the-fed-explained.htm)》（第 11 版，原名 Purposes & Functions） | 当工具书查，不必通读。遇到「美联储到底给谁开户」这类问题时翻对应章节 |
| X | ✅ Joseph Wang `@FedGuy12`（账号来自第三方页面，请以 X 上实际账号为准） | 前纽约联储公开市场交易员，经常用资产负债表解读准备金变化 |
| GitHub | 本仓库 [`scenarios/d01_contrasts.py`](../../../scenarios/d01_contrasts.py) | 第 ② 笔（跨行转账）、第 ⑦ 笔（取现），改几个数字自己重跑；末尾的总量追踪表逐笔校验准备金公式 |
