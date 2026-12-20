# D03 补充讲义 · 导读与阅读路径

> 适用对象：读完 [D01 补充讲义](../day01-extras/README.md)（尤其是 [02 钱的分层](../day01-extras/02-money-hierarchy-reserves-vs-deposits.md) 和 [04 货基与 ON RRP](../day01-extras/04-mmf-repo-and-on-rrp.md)）的学习者（画像见 [learner-profile.md](../../../roadmap/learner-profile.md)）。
> 定位：补齐读 [day03.md](../day03.md) 前需要的**最小背景**：财政部怎么用钱、怎么读美联储资产负债表、回购市场和非银为什么脆弱。
> 原则：不加新主题；账表用现有场景跑出，真实数据来自 FRED 缓存并写明日期。

---

## 1. 这套补充讲义解决什么问题

day03 的核心公式「准备金 ≈ 美联储总资产 − TGA − ON RRP」，D01 补充讲义已经预告过。今天新增的难点有三个：

1. **财政部（TGA）是什么角色？** 收税、发债、花钱，各自怎么影响银行准备金。
2. **怎么读美联储资产负债表？** QT（缩表）在会计上到底做了什么？D01 留下的谜题（RRP 减少约 2.2 万亿，准备金却几乎没变）怎么解？
3. **非银和回购市场**：为什么危机时非银最先缺美元？

| # | 文档 | 解决的问题 | 对应 day03 段落 | 精读时长 |
|---|---|---|---|---|
| 01 | [财政部与 TGA](01-treasury-and-tga.md) | 政府收税、发债、花钱，钱从哪里来、到哪里去？ | §1 + §2 第 ①③ 笔 | 25 分钟 |
| 02 | [读懂美联储资产负债表](02-reading-the-fed-balance-sheet.md) | H.4.1 怎么看？QT 怎么运作？D01 谜题的答案 | §1 恒等式 + §2 末段 | 35 分钟 |
| 03 | [非银与回购市场](03-nbfi-and-repo-market.md) | 回购、抵押品、折扣率、SOFR；2019-09 与 2020-03 发生了什么 | §3 + 验收第 3 题 | 30 分钟 |
| 04 | [综合自测、误区清单与交易连接](04-self-test-and-trading-links.md) | 场景预测 + 真实数据对账；怎么核实「流动性」新闻 | §3 验收 + 传导路径 | 35 分钟 |

---

## 2. 推荐阅读路径

### 路线 A · 周末集中版（推荐，约 2 小时 25 分钟）

**第一段（约 75 分钟）：补地基 + 读正文**
1. 读 [01 财政部与 TGA](01-treasury-and-tga.md)。**过关标准**：能说清「四月缴税季」时准备金怎么变，以及为什么。
2. 读 day03 §1–§2。
3. 读 [02 读懂美联储资产负债表](02-reading-the-fed-balance-sheet.md)。**过关标准**：能用真实数据解释 D01 留下的谜题。
4. 读 [03 非银与回购市场](03-nbfi-and-repo-market.md)，再读 day03 §3。【可选进阶】的基差交易可以跳过。

**第二段（约 35–45 分钟）：对练 + 验收**
5. 对仓库 AI 发送 **`开始 D03 对练`**。
6. 做 day03 的 3 道快问快答，再做 [04 综合自测](04-self-test-and-trading-links.md)（场景预测 + 真实数据对账 + 误区清单 + 交易连接），错题记进 `journal/daily/D03.md`。
7. 从扩展资源里**只挑 1 个**看。

### 路线 B · 穿插版（单日 90 分钟）

`01 → day03 §1–§2 → 02 → 03 → day03 §3 → 开始 D03 对练 → 04`

> ⚠️ **引擎文件名提醒**：D03 用的场景是 `scenarios/d02_nonbank_plumbing.py`，**文件名比课号小 1**。对练时 AI 会自动找对文件，自己跑命令时注意别找错。

---

## 3. 概念地图

| day03 术语 | 英文 | 在哪篇讲 |
|---|---|---|
| 美国财政部、财政部一般账户 | US Treasury / TGA | 01 |
| 国债发行、国库券拍卖 | Treasury Issuance / T-bill Auction | 01 |
| 财政支出、缴税季 | Fiscal Spending / Tax Date | 01 |
| 债务上限 | Debt Ceiling | 01 |
| 美联储资产负债表、H.4.1、WALCL | Fed Balance Sheet | 02 |
| 会计恒等式、美元净流动性 | Accounting Identity / Net Liquidity | 02 |
| 缩表 | QT (Quantitative Tightening) | 02 |
| 非银金融中介 | NBFI | 03 |
| 回购、抵押品、折扣率 | Repo / Collateral / Haircut | 03 |
| 担保隔夜融资利率 | SOFR | 03 |
| 最后贷款人 | Lender of Last Resort | 03 |
| 国债期现基差交易（可选进阶） | Treasury Basis Trade | 03（只指路） |

---

## 4. 扩展资源总表（只挑 1–2 个）

图例：✅ = 2026-12-20 检索确认；🔎 = 搜索链接；⚠️ = 未逐条核实。

| 优先级 | 类型 | 资源 | 为什么推荐 | 配合哪篇 |
|---|---|---|---|---|
| ★★★ | 经典书 | ✅ Joseph Wang《Central Banking 101》 | 前纽约联储交易员写的，TGA、RRP、QT 管道最通俗的一本书，今天是它的主场 | 01、02 |
| ★★★ | 官方 | ✅ 美联储 FEDS Note《[What Happened in Money Markets in September 2019?](https://www.federalreserve.gov/econres/notes/feds-notes/what-happened-in-money-markets-in-september-2019-20200227.html)》（2020-02-27） | 一个真实案例同时用到 TGA、准备金、回购三个概念，正好检验今天学的东西 | 01、03 |
| ★★☆ | 官方博客 | ✅ 纽约联储 Liberty Street《[The Global Dash for Cash in March 2020](https://libertystreeteconomics.newyorkfed.org/2022/07/the-global-dash-for-cash-in-march-2020/)》（2022-07） | 「最安全的美债也被抛售」是怎么发生的 | 03 |
| ★★☆ | 数据 | ✅ 美联储 [H.4.1](https://www.federalreserve.gov/releases/h41/)（每周四更新） | 从今天起每周看一次，D07 的宏观状态表会用到 | 02 |

---

## 5. 学完 D03 你应该能做到

- [ ] 说清收税、发债、财政支出三件事各自怎么改变 TGA 和银行准备金。
- [ ] 不看讲义写出「准备金 ≈ 美联储资产 − 现钞等 − TGA − ON RRP」，并说明 day03 为什么可以省略现钞。
- [ ] 用一句话解释 QT 在会计上做了什么。
- [ ] 用真实数据解释 2023–2025 年「RRP 减少约 2.2 万亿，准备金却几乎没变」。
- [ ] 解释为什么非银在危机中比商业银行更容易缺美元。
