# 01 · 资产负债表与复式记账：深挖与题库

> 上一篇：[导读](README.md) · 下一篇：[02 钱的分层](02-money-hierarchy-reserves-vs-deposits.md)
> **核心讲解已并入 [day01 M1](../day01.md#m1)**：三个词、四种合法改法、镜像原则、两个问题习惯、渐隐练习和 `d01_invariant` 引擎演示都在那里。
> 本篇保留：额外题库（专练「会改变权益」的交易）与扩展资源。建议在学完 day01 M1、隔一天之后再做，效果最好。

---

## ✅ 额外题库：会改变权益的交易（day01 M1 主要练的是不改变权益的四种改法）

先写答案，再展开。每题都回答：**哪几个主体？每个主体哪两个科目动了？权益变没变？**

1. 你收到 5,000 年终奖，直接打进 Chase 账户。你和 Chase 的表各怎么变？
2. 你用 Chase 存款买了 1,000 的 SPY，三个月后 SPY 涨到 1,200。分两步写出你的表的变化。
3. 银行发现一笔 100 的企业贷款收不回来了，决定核销（Write-off）。银行的表怎么变？这和 day01 M3「坏账直接冲减银行权益」是什么关系？

<details><summary>看答案</summary>

1. 你：资产「存款」+5,000，权益「收入」+5,000（真正变富）。Chase：资产「准备金」+5,000（假设雇主在别的银行，准备金跟着存款转进来），负债「存款（你）」+5,000，Chase 权益不变。
2. 买入：资产「存款」−1,000，资产「SPY」+1,000，① 型，权益不变。上涨：资产「SPY」+200，权益「盈亏」+200。买入不让你变富，**价格变化**才会。
3. 资产「贷款（企业）」−100，权益 −100。资产缩水时负债一分不少，亏损全部由权益承担。这正是资本充足率要求银行保留足够权益的原因，D02 讲银行加杠杆持债时还会再见到它。
</details>

---

## 📚 扩展资源

图例：✅ 已检索确认（2026-12-18）· 🔎 搜索链接 · ⚠️ 未逐条核实

| 渠道 | 资源 | 怎么用 |
|---|---|---|
| 经典书 | ✅ Mike Piper《Accounting Made Simple: Accounting Explained in 100 Pages or Less》（ISBN 9780981454221） | 100 页的会计入门，读前 3 章（会计等式、资产负债表、利润表）即可，一个周末下午能读完 |
| GitHub | ✅ [beancount/beancount](https://github.com/beancount/beancount)：纯文本复式记账，每笔交易必须平衡为 0 | **最推荐给工程师**：用它记一个月自己的账（支票账户、信用卡、券商），你会被迫思考每一笔的两边 |
| GitHub | ✅ [siddhantgoel/awesome-beancount](https://github.com/siddhantgoel/awesome-beancount/)：Beancount 生态清单，含 Web 界面 Fava | 想看图形化报表时再看 |
| GitHub | 本仓库 [`tools/ledger.py`](../../../tools/ledger.py) | 看 `A()` / `L()` / `E()` 三个函数和 `post()` 的平衡校验，约 50 行就是复式记账的全部逻辑；[`scenarios/d01_invariant.py`](../../../scenarios/d01_invariant.py) 演示它如何拒绝错账 |
| 网站 | ⚠️ plaintextaccounting.org | 纯文本记账社区的入门索引 |
| YouTube | 🔎 [accounting equation explained](https://www.youtube.com/results?search_query=accounting+equation+explained+balance+sheet+basics) | 挑一个 10 分钟以内的动画讲解即可，不要看完整的会计课程 |
| X | 本篇不推荐 | 会计基础不适合碎片化学习，先用书和 Beancount 打牢 |
