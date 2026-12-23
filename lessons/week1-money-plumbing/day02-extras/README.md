# D02 进阶讲义 · 按需查阅

> **先说结论：这里不是必读。** 只读主文 [day02.md](../day02.md) 就能通过 D02。学完主文后，从下表挑**你答错的、或最好奇的那一块**读一篇就够。
> 每篇开头有 1 分钟前情提要，可以单独读；01–04 每篇末尾有 3 道递进题。
> 约定：示例数字由 `scenarios/` 与 `tools/pricing.py` 核算并标「示例」；真实数据注明来源和日期；宏观到资产价格的传导一律是「待检验假设」（D14 实证）。

---

## 1. 我该读哪一篇？

| 你卡在哪 / 想知道什么 | 读这篇 | 你会得到什么 | 时长 |
|---|---|---|---:|
| 分不清票面利率和收益率（S1）；想知道国债怎么买、怎么报价 | [01 你真能买到的国债](01-what-is-a-bond.md) | 拍卖怎么定票面利率；国库券两种利率；州税后谁划算 | 20 分钟 |
| 「加息后拿着不卖行不行？」（S2、S3） | [02 持有多久能回本](02-time-value-and-discounting.md) | 久期的第二个含义；单只债券 vs 债券基金；三只 ETF 五年后的真实结果 | 20 分钟 |
| 久期估算总有误差（S4、S5） | [03 凸性：国债送你的，房贷收走的](03-duration-and-convexity.md) | 凸性项；房贷的负凸性；SVB 的久期一年里怎么变 | 25 分钟 |
| 讲不清 SVB 为什么倒（S6） | [04 SVB 逐日拆解](04-mark-to-market-and-leverage.md) | 三种「股本」；为什么有国债也借不到钱；带进 D03 的谜题 | 25 分钟 |
| 分不清「没钱」和「没资本」（S6） | [06 资不抵债 vs 流动性枯竭](06-insolvency-vs-illiquidity.md) | 同一家银行的两种死法 | 15 分钟 |
| 对练做完，想验收（S1–S7） | [05 综合自测与交易连接](05-self-test-and-trading-links.md) | 7 题预测、8 道误区、个人持仓久期表、费曼检验 | 40 分钟 |

**只想读一篇**：有债券基金读 02，对 SVB 好奇读 04。
**全部想读**：分两个周末，第一个读 01、02，第二个读 03、04、06；05 放在对练隔天。

后台核验本目录的数字：

```bash
uv run python -m scenarios.d02_extras
```

```bash
uv run python -m scenarios.d02_real_cases
```

---

## 2. 概念地图：D02 核心术语在哪里查

| 术语 | 英文 | day02 主文 | 进阶深挖 |
|---|---|---|---|
| 面值、票面利率、收益率、基点 | Face Value / Coupon Rate / YTM / bp | [M1](../day02.md#m1) | [01](01-what-is-a-bond.md) |
| 国库券 / 中期 / 长期国债；拍卖、续发 | T-bill / T-note / T-bond；Auction / Reopening | [M1](../day02.md#m1) | [01](01-what-is-a-bond.md) |
| 贴现、现值、贴现因子 | Discounting / Present Value / Discount Factor | [M2](../day02.md#m2) | [02](02-time-value-and-discounting.md) |
| 折价 / 平价 / 溢价；重估 | Discount / Par / Premium；Revaluation | [M3](../day02.md#m3) | [01](01-what-is-a-bond.md) |
| 麦考利久期、修正久期 | Macaulay / Modified Duration | [M4](../day02.md#m4) | [02](02-time-value-and-discounting.md)、[03](03-duration-and-convexity.md) |
| 久期匹配 / 久期错配 | Duration Matching / Mismatch | [M6](../day02.md#m6) | [02](02-time-value-and-discounting.md) |
| 正凸性 / 负凸性；MBS | Positive / Negative Convexity；MBS | [M5](../day02.md#m5) | [03](03-duration-and-convexity.md) |
| 杠杆、期限转换 | Leverage / Maturity Transformation | [M6](../day02.md#m6) | [04](04-mark-to-market-and-leverage.md) |
| 持有到期 / 可供出售；AOCI | HTM / AFS；Accumulated Other Comprehensive Income | [M6](../day02.md#m6) | [04](04-mark-to-market-and-leverage.md) |
| 账面股本 vs 经济股本 | Book vs Economic Equity | [M6](../day02.md#m6) | [04](04-mark-to-market-and-leverage.md) |
| 资不抵债 / 流动性枯竭 | Insolvency / Illiquidity | [M6](../day02.md#m6) | [06](06-insolvency-vs-illiquidity.md) |
| 银行定期融资计划 | BTFP (Bank Term Funding Program) | [M6](../day02.md#m6) | [04](04-mark-to-market-and-leverage.md) |
| 票息垫子、长久期资产 | Carry Cushion / Long-Duration Asset | [M7](../day02.md#m7) | [05](05-self-test-and-trading-links.md) |
