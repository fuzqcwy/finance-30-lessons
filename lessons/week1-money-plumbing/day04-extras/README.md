# D04 补充讲义 · 导读与阅读路径

> 适用对象：读完 D01–D03 补充讲义、能看懂公式、但没接触过外汇衍生品的学习者（画像见 [learner-profile.md](../../../roadmap/learner-profile.md)）。
> 定位：补齐读 [day04.md](../day04.md) 前需要的**最小背景**：汇率报价怎么读、无套利复制、远期与期权的最小概念、表外项目。
> 原则：不加新主题；远期价、远期点由 `tools/fx.py` 算出，账表用现有场景跑出，标注「示例」。

---

## 1. 这套补充讲义解决什么问题

day04 默认你已经会读「USDCNY 7.20」、知道「升水 / 贴水」、见过期权。生活在美国、主要用美元的你，很可能会卡在三个地方：

1. **汇率报价的方向**：USDJPY 从 150 涨到 160，是日元升值还是贬值？
2. **为什么远期汇率不是预测**：公式看得懂，但「银行不用猜」这件事反直觉。
3. **期权和表外**：day04 突然出现「美元看跌期权」「表外名义本金」，需要最小的背景。

| # | 文档 | 解决的问题 | 对应 day04 段落 | 精读时长 |
|---|---|---|---|---|
| 01 | [汇率报价怎么读](01-reading-fx-quotes.md) | 基础货币、报价货币、pips、升值贬值的方向陷阱、美元指数 | §1 开头 + 传导路径 | 20 分钟 |
| 02 | [无套利与复制：远期为什么不是预测](02-no-arbitrage-and-cip.md) | 银行的三步合成、CIP 公式、远期点 | §1 主体 + 验收第 1、2 题 | 30 分钟 |
| 03 | [对冲工具与表外项目](03-hedging-tools-and-off-balance-sheet.md) | 不对冲 / 远期 / 期权各放弃了什么？名义本金为什么在表外？ | §2 + 验收第 3 题 | 30 分钟 |
| 04 | [综合自测、误区清单与交易连接](04-self-test-and-trading-links.md) | 我真的懂了吗？我的持仓里藏着多少汇率风险？ | §3 验收 + 传导路径 | 30 分钟 |

---

## 2. 推荐阅读路径

### 路线 A · 周末集中版（推荐，约 2 小时 10 分钟）

**第一段（约 65 分钟）：补地基 + 读正文**
1. 读 [01 汇率报价怎么读](01-reading-fx-quotes.md)。**过关标准**：看到 USDJPY 和 USDCNY 的变化，能马上说出哪个货币升值了。
2. 读 [02 无套利与复制](02-no-arbitrage-and-cip.md)，再读 day04 §1。
3. 读 [03 对冲工具与表外项目](03-hedging-tools-and-off-balance-sheet.md)，再读 day04 §2 和「传导路径」。

**第二段（约 35–45 分钟）：对练 + 验收**
4. 对仓库 AI 发送 **`开始 D04 对练`**。
5. 做 day04 的 3 道快问快答，再做 [04 综合自测](04-self-test-and-trading-links.md)（预测实验 + 误区清单 + 交易连接 + 费曼检验），错题记进 `journal/daily/D04.md`。
6. 从扩展资源里**只挑 1 个**看。

### 路线 B · 穿插版（单日 90 分钟）

`01 → 02 → day04 §1 → 03 → day04 §2 → 开始 D04 对练 → 04`

> ⚠️ **引擎文件名提醒**：D04 用的场景是 `scenarios/d03_exporter_forward.py`，**文件名比课号小 1**。

---

## 3. 概念地图

| day04 术语 | 英文 | 在哪篇讲 |
|---|---|---|
| 即期汇率 | Spot Rate | 01 |
| 基础货币 / 报价货币 | Base / Quote Currency | 01 |
| 点（pip） | Pip | 01、02 |
| 升值 / 贬值 | Appreciation / Depreciation | 01 |
| 美元指数、广义美元指数 | DXY / DTWEXBGS | 01 |
| 外汇远期、锁汇 | FX Forward / Hedging | 02、03 |
| 无套利、复制 | No-Arbitrage / Replication | 02 |
| 抛补利率平价 | CIP (Covered Interest Parity) | 02 |
| 远期点、升水 / 贴水 | Forward Points / Premium / Discount | 02 |
| 期权、看跌期权、行权价、期权费 | Option / Put / Strike / Premium | 03 |
| 表外项目、名义本金、公允价值 | Off-Balance-Sheet / Notional / Fair Value | 03 |

---

## 4. 扩展资源总表（只挑 1–2 个）

图例：✅ = 2026-12-20 检索确认；🔎 = 搜索链接；⚠️ = 未逐条核实。

| 优先级 | 类型 | 资源 | 为什么推荐 | 配合哪篇 |
|---|---|---|---|---|
| ★★★ | 官方 | ✅ BIS 季报《[Covered interest parity lost: understanding the cross-currency basis](https://www.bis.org/publ/qtrpdf/r_qt1609e.htm)》（2016-09） | 开头几页把 CIP 讲成「接近物理定律」，再解释它为什么在 2008 年后失灵，D05 还会用 | 02 |
| ★★☆ | 论文 | ✅ Du, Tepper, Verdelhan《[Deviations from Covered Interest Rate Parity](https://conference.nber.org/confer/2016/SI2016/IFM/Du_Tepper_Verdelhan.pdf)》 | CIP 偏离的经典实证论文，只读引言 | 02 |
| ★★☆ | 经典书 | ⚠️ John Hull《Options, Futures, and Other Derivatives》讲远期定价和期权基础的章节 | 衍生品标准教材，当工具书查 | 02、03 |

---

## 5. 学完 D04 你应该能做到

- [ ] 看到「USDJPY 150 → 160」，马上说出是日元贬值、美元升值。
- [ ] 不看讲义写出银行复制远期的三步操作，并推出 CIP 公式。
- [ ] 判断「高息货币远期贴水」：给出两国利率，说出远期点的正负。
- [ ] 用一句话解释为什么远期汇率不是对未来汇率的预测，并举出一个真实的反例。
- [ ] 说出不对冲、远期、期权三种方案各自放弃了什么，以及远期合约为什么记在表外。
