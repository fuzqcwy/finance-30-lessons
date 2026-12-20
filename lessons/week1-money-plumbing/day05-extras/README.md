# D05 补充讲义 · 导读与阅读路径

> 适用对象：读完 D01–D04 补充讲义、能看懂公式、但没接触过机构外汇融资的学习者（画像见 [learner-profile.md](../../../roadmap/learner-profile.md)）。
> 定位：补齐读 [day05.md](../day05.md) 前需要的**最小背景**：离岸美元是什么、FX Swap 怎么记账、对冲成本和基差、货币错配怎样变成违约。
> 原则：不加新主题；对冲成本由 `tools/fx.py` 算出，账表用现有场景跑出，标注「示例」。

---

## 1. 这套补充讲义解决什么问题

day05 默认你已经知道「非美银行为什么需要美元」「掉期和远期有什么区别」「负债/权益是什么指标」。你生活在美国、日常只用美元，所以很可能卡在四个地方：

1. **离岸美元**：美国以外的银行没有美联储账户，它们手里的「美元」到底是什么？
2. **FX Swap 的记账**：为什么「互相借钱」只有一半进表，另一半在表外？
3. **对冲成本和基差**：公式 $r_{USD} - r_{JPY} - \text{基差}$ 里，基差是什么？为什么越负越贵？
4. **货币错配**：汇率亏损为什么会变成「违约」？

| # | 文档 | 解决的问题 | 对应 day05 段落 | 精读时长 |
|---|---|---|---|---|
| 01 | [离岸美元：美国以外的美元](01-offshore-dollar.md) | 谁需要美元、为什么；离岸美元存款最终是谁的负债 | §1 开头 | 20 分钟 |
| 02 | [FX Swap 与央行互换额度](02-fx-swap-and-swap-lines.md) | 近端、远端怎么记账；80 万亿表外美元债务；Swap Lines 与 FIMA | §1 + 验收第 1 题 | 30 分钟 |
| 03 | [对冲成本与交叉货币基差](03-hedging-cost-and-basis.md) | 日本寿险买美债的账怎么算；基差越负为什么越贵 | §2 + 验收第 2 题 | 25 分钟 |
| 04 | [货币错配：汇率风险如何变成信用风险](04-currency-mismatch.md) | 负债/权益、债务条款、评级；三家公司的对照 | §3 + 验收第 3 题 | 25 分钟 |
| 05 | [综合自测、误区清单与交易连接](05-self-test-and-trading-links.md) | 我真的懂了吗？离岸美元紧张时我的持仓会怎样？ | §3 验收 + 传导路径 | 30 分钟 |

---

## 2. 推荐阅读路径

### 路线 A · 周末集中版（推荐，约 2 小时 15 分钟）

**第一段（约 80 分钟）：补地基 + 读正文**
1. 读 [01 离岸美元](01-offshore-dollar.md)。**过关标准**：能说出日资银行手里的「美元存款」是哪家银行的负债。
2. 读 [02 FX Swap 与央行互换额度](02-fx-swap-and-swap-lines.md)，再读 day05 §1。
3. 读 [03 对冲成本与交叉货币基差](03-hedging-cost-and-basis.md)，再读 day05 §2。
4. 读 [04 货币错配](04-currency-mismatch.md)，再读 day05 §3 和「传导路径」。【可选进阶】折叠块可以先跳过。

**第二段（约 40–50 分钟）：对练 + 验收**
5. 对仓库 AI 发送 **`开始 D05 对练`**。
6. 做 day05 的 3 道快问快答，再做 [05 综合自测](05-self-test-and-trading-links.md)（预测实验 + 误区清单 + 交易连接 + 费曼检验），错题记进 `journal/daily/D05.md`。
7. 从扩展资源里**只挑 1 个**看。

### 路线 B · 穿插版（单日 90 分钟）

`01 → 02 → day05 §1 → 03 → day05 §2 → 04 → day05 §3 → 开始 D05 对练 → 05`

> ⚠️ **引擎文件名提醒**：D05 用两个场景：`scenarios/d04_japanese_bank_fx_swap.py`（文件名比课号小 1）和 `scenarios/d05_corporate_usd_debt.py`（文件名和课号一致）。

---

## 3. 概念地图

| day05 术语 | 英文 | 在哪篇讲 |
|---|---|---|
| 离岸美元、欧洲美元 | Offshore Dollar / Eurodollar | 01 |
| 代理行、美联储主账户 | Correspondent Bank / Fed Master Account | 01 |
| 外汇掉期、近端、远端 | FX Swap / Near Leg / Far Leg | 02 |
| 表外美元偿付义务 | Off-Balance-Sheet Dollar Debt | 02 |
| 央行流动性互换额度 | Central Bank Liquidity Swap Lines | 02 |
| FIMA 回购便利 | FIMA Repo Facility | 02 |
| 对冲成本、对冲后收益 | Hedging Cost / Hedged Yield | 03 |
| 交叉货币基差 | Cross-Currency Basis | 03 |
| 货币错配 | Currency Mismatch | 04 |
| 负债/权益、债务条款、评级 | Debt-to-Equity / Covenant / Credit Rating | 04 |
| 交叉货币互换 | Cross-Currency Swap (CCS) | 04（只指路） |

---

## 4. 扩展资源总表（只挑 1–2 个）

图例：✅ = 2026-12-20 检索确认；🔎 = 搜索链接；⚠️ = 未逐条核实。

| 优先级 | 类型 | 资源 | 为什么推荐 | 配合哪篇 |
|---|---|---|---|---|
| ★★★ | 官方 | ✅ BIS 季报《[Dollar debt in FX swaps and forwards: huge, missing and growing](https://www.bis.org/publ/qtrpdf/r_qt2212h.htm)》（Borio、McCauley、McGuire，2022-12-05） | day05「80 万亿」的出处，开头两页就讲清楚为什么它「看不见」 | 02 |
| ★★★ | 官方 | ✅ 美联储 [Central Bank Liquidity Swaps](https://www.federalreserve.gov/monetarypolicy/central-bank-liquidity-swaps.htm) 页面 | 一页说明常设互换额度有哪些央行 | 02 |
| ★★☆ | 科普 | ✅ 圣路易斯联储《[What Are the Fed's Dollar Swap Lines and FIMA Repos, and Why Do They Matter?](https://www.stlouisfed.org/on-the-economy/2020/october/fed-dollar-swap-lines-fima-repos)》（2020-10） | 短文，对比 Swap Lines 和 FIMA，适合零基础 | 02 |
| ★★☆ | 官方 | ✅ BIS 季报《[Covered interest parity lost](https://www.bis.org/publ/qtrpdf/r_qt1609e.htm)》（2016-09） | D04 读过的话，这次重点读「基差为什么为负」 | 03 |

---

## 5. 学完 D05 你应该能做到

- [ ] 说出日资银行手里的「美元存款」最终是谁的负债，以及它为什么拿不到美联储准备金。
- [ ] 画出 FX Swap 近端进表、远端在表外的两张资产负债表。
- [ ] 用 `tools/fx.py` 算出给定利差和基差下的对冲成本，并判断对冲后美债还值不值得买。
- [ ] 解释「汇率亏损 → 杠杆率飙升 → 触发条款 / 降评级 → 借新还旧中断」这条链。
- [ ] 说出 Swap Lines 在离岸美元荒里扮演什么角色。
