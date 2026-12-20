# D02 补充讲义 · 导读与阅读路径

> 适用对象：已读完 [D01 补充讲义](../day01-extras/README.md)、能看懂公式、但没系统学过债券的学习者（画像见 [learner-profile.md](../../../roadmap/learner-profile.md)）。
> 定位：补齐读 [day02.md](../day02.md) 前需要的**最小背景**：债券的基本术语、贴现、久期与凸性、按市值计价与杠杆。
> 原则：不加新主题；所有价格、久期数字由 `tools/pricing.py` 算出，标注「示例」。

---

## 1. 这套补充讲义解决什么问题

day02 一上来就用「收益率涨了，老债券价格跌了」「修正久期 17.38」「银行股本蒸发 78%」。如果你只在券商里买过国库券、没算过债券价格，会卡在三个地方：

1. **收益率、票面利率、价格是三个不同的东西**，新闻里却混着说。
2. **为什么长债对利率更敏感**：公式看得懂，直觉没建立。
3. **「持有到期不卖就不亏」**这句话对个人勉强成立，对加了杠杆的银行为什么会致命。

| # | 文档 | 解决的问题 | 对应 day02 段落 | 精读时长 |
|---|---|---|---|---|
| 01 | [债券是什么](01-what-is-a-bond.md) | 面值、票息、收益率、bp、T-bill/Note/Bond 各是什么？ | §1 前半 | 20 分钟 |
| 02 | [时间价值与贴现](02-time-value-and-discounting.md) | 为什么未来的 100 美元不值今天的 100？为什么 r 涨价格必跌？ | §1 公式 | 25 分钟 |
| 03 | [久期与凸性](03-duration-and-convexity.md) | 久期到底是「时间」还是「敏感度」？凸性是什么？ | §2 + 传导路径 | 30 分钟 |
| 04 | [按市值计价与杠杆](04-mark-to-market-and-leverage.md) | 账面浮亏为什么能弄垮银行？SVB 发生了什么？ | §3 + 验收第 1、3 题 | 25 分钟 |
| 05 | [综合自测、误区清单与交易连接](05-self-test-and-trading-links.md) | 我真的懂了吗？这些机制和我的持仓有什么关系？ | §3 验收 + 传导路径 | 30 分钟 |

---

## 2. 推荐阅读路径

### 路线 A · 周末集中版（推荐，约 2 小时 15 分钟）

**第一段（约 70 分钟）：补地基 + 读正文**
1. 读 [01 债券是什么](01-what-is-a-bond.md)。**过关标准**：能说清「票面利率 4%、收益率 5%」时，这张债券的价格比面值高还是低。
2. 读 [02 时间价值与贴现](02-time-value-and-discounting.md)，再读 day02 §1。
3. 读 [03 久期与凸性](03-duration-and-convexity.md)，再读 day02 §2 和「传导路径」。
4. 读 [04 按市值计价与杠杆](04-mark-to-market-and-leverage.md)，再读 day02 §3。

**第二段（约 35–45 分钟）：对练 + 验收**
5. 对仓库 AI 发送 **`开始 D02 对练`**。
6. 做 day02 §3 的 3 道快问快答，再做 [05 综合自测](05-self-test-and-trading-links.md)（预测实验 + 误区清单 + 交易连接 + 费曼检验），错题记进 `journal/daily/D02.md`。
7. 从扩展资源里**只挑 1 个**看。

### 路线 B · 穿插版（单日 90 分钟）

`01 → 02 → day02 §1 → 03 → day02 §2 → 04 → day02 §3 → 开始 D02 对练 → 05`

### 读法提醒

每篇以「🤔 先猜」开头，先写下答案再往下读。需要算数时，请让 AI 跑文中给出的命令，或者自己跑，不要心算。

> ⚠️ **引擎文件名提醒**：D02 用的是 `scenarios/d02_bond_duration.py`，课号和文件名对得上。但从 D03 起，场景文件名**比课号小 1**（例如 D03 用 `d02_nonbank_plumbing`），原因是课程重排时只改了讲义、没改文件名。

---

## 3. 概念地图

| day02 术语 | 英文 | 在哪篇讲 |
|---|---|---|
| 面值、票面利率、票息 | Face Value / Coupon Rate / Coupon | 01 |
| 收益率、到期收益率 | Yield / YTM (Yield to Maturity) | 01、02 |
| 基点 | bp (basis point) | 01 |
| 国库券 / 中期国债 / 长期国债 | T-bill / T-note / T-bond | 01 |
| 贴现、现值、贴现率 | Discounting / Present Value / Discount Rate | 02 |
| 麦考利久期 | Macaulay Duration | 03 |
| 修正久期 | Modified Duration | 03 |
| 正凸性 | Positive Convexity | 03 |
| 长久期资产（成长股、黄金） | Long-Duration Asset | 03 |
| 按市值计价、公允价值 | Mark-to-Market / Fair Value | 04 |
| 持有到期 / 可供出售 | HTM / AFS | 04 |
| 杠杆、股本垫子 | Leverage / Equity Cushion | 04 |
| 久期错配、挤兑 | Duration Mismatch / Bank Run | 04 |

---

## 4. 扩展资源总表（只挑 1–2 个）

图例：✅ = 2026-12-20 检索确认；🔎 = 搜索链接；⚠️ = 未逐条核实。

| 优先级 | 类型 | 资源 | 为什么推荐 | 配合哪篇 |
|---|---|---|---|---|
| ★★★ | 官方报告 | ✅ 美联储《[Review of the Federal Reserve's Supervision and Regulation of Silicon Valley Bank](https://www.federalreserve.gov/publications/review-of-the-federal-reserves-supervision-and-regulation-of-silicon-valley-bank.htm)》（2023-04-28） | 官方复盘 SVB 如何死于利率风险和挤兑，只读摘要和前几页的要点即可 | 04 |
| ★★☆ | YouTube | ✅ Aswath Damodaran 频道（`@AswathDamodaranonValuation`） | NYU 估值课，讲「无风险利率 → 贴现率 → 估值」的那几讲，D08 还会用 | 02、03 |
| ★★☆ | 经典书 | ⚠️ Frank Fabozzi《Bond Markets, Analysis, and Strategies》前 4 章 | 债券定价、久期、凸性的标准教材，当工具书查 | 01–03 |

---

## 5. 学完 D02 你应该能做到

- [ ] 看到「票面利率 4%、市场收益率 5%」，马上判断价格低于面值，并说出原因。
- [ ] 用一句话解释贴现公式里 $(1+r)^t$ 的含义，以及为什么 t 越大，r 的影响越大。
- [ ] 用修正久期估算一张债券在利率 ±100bp 时的价格变化，并说出估算误差来自凸性。
- [ ] 解释为什么 10 倍杠杆、持有 10Y 国债的银行，在利率上行约 130bp 时股本就会归零（引擎算出的示例数字）。
- [ ] 说出成长股、黄金为什么被称为「长久期资产」，以及这个说法在 D14 之前只是待检验的假设。
