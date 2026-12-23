# 第 1 周 · 货币管道与利率锚

> 本周目标：不死背金融定义，而是通过**复式记账（Double-Entry Bookkeeping）**与**利率贴现直觉**，看懂美元怎么流动、美债长端利率为什么是全球资产定价锚，以及离岸美元与套息杠杆平仓如何把冲击传导到美股、黄金和 BTC。
>
> 本周 AI 角色：**对手方与复式记账会计（Counterparty & Accountant）**。学习者无需手写代码，直接对当前仓库 AI 发送 `开始 D01 对练` 至 `开始 D07 对练` 即可启动后台引擎（`tools/ledger.py`、`tools/fx.py`、`tools/pricing.py`、`scenarios/`）。外部 AI 用户请使用 [便携复制版提示词](roleplay-prompts.md)。

配套入口：[便携复制版提示词](roleplay-prompts.md) · [第 1 周闪卡](flashcards.md) · [记账场景脚本](../../scenarios/) · 零基础补充讲义：[D01](day01-extras/README.md) · [D02](day02-extras/README.md) · [D03](day03-extras/README.md) · [D04](day04-extras/README.md) · [D05](day05-extras/README.md) · [D06](day06-extras/README.md) · [D07](day07-extras/README.md)

---

## 本周 7 天递进路径（每天只加一个核心维度）

| 天数 | 讲义 | 核心维度 | 后台确定性引擎 | 对三大资产的核心传导 |
|---|---|---|---|---|
| **D01** | [钱是谁的负债](day01.md) | 资产负债表、贷款创造存款、准备金边界（**分 4 段学，每段 40–60 分钟**） | `scenarios.d01_bank_basics` | 货币分层与信用扩张如何驱动风险资产流动性 |
| **D02** | [利率与债券价格直觉](day02.md) | 贴现、票息、修正久期、正凸性、杠杆错配（分 4 段，约 3 小时 15 分） | `scenarios.d02_bond_duration`、`d02_breakeven`、`d02_run_decisions`、`d02_holdings` + `tools.pricing bond` | 30Y 美债收益率上行为何同步压制纳指与黄金 |
| **D03** | [美联储流动性管道](day03.md) | 准备金、TGA、谁买国债、QT 对账与回购【🔍 国债期现基差】 | `scenarios.d03_fed_plumbing` + `d03_who_buys_bills` + `d03_qt_rolloff` + `d01_fed_h41` + `d03_extras` | 美元净流动性抽水/放水对 BTC 与美股的顺逆风 |
| **D04** | [汇率与远期锁汇](day04.md) | 读报价、CIP 三步合成、远期不是预测、三种锁汇方案与表外 | `scenarios.d04_exporter_forward` + `d04_forward_not_forecast` + `d04_hedge_choices` + `d04_my_fx_exposure` + `d04_extras` | 美元强弱如何影响黄金计价与跨国美股 EPS |
| **D05** | [离岸美元与货币错配](day05.md) | 离岸美元三层、FX Swap 表外美元债务、对冲成本与基差、货币错配四步链条、美联储互换额度与 FIMA（分 4 段，M0–M6） | `scenarios.d05_offshore_layers`、`d05_japanese_bank_fx_swap`、`d05_lifer_choices`、`d05_corporate_usd_debt`、`d05_swap_line`、`d05_dollar_stress`、`d05_extras` | 对冲成本上升如何削弱海外机构美债买盘 |
| **D06** | [套息交易与去杠杆反身性](day06.md) | 日元套息、日本央行与 2024-08 平仓链条 | `scenarios.d06_yen_carry_trade` + `tools.data` | 杠杆平仓期跨资产被迫同步抛售的机制 |
| **D07** | [第 1 周复盘](day07.md) | 全球美元流动图 + 周度宏观状态表 v0 + 首份概率预测 | `tools.data` + `journal/predictions.md` | 建立每周固定观测与可证伪校准闭环 |

---

## 每周固定观测面板（宏观状态表 v0，D07 起每周更新）

| 指标 | 观测目的 | 获取方式（由 AI 或命令行调用） |
|---|---|---|
| 30Y / 10Y 美债收益率 | 全球久期资产定价锚 | `uv run python -m tools.data DGS30` / `DGS10` |
| 10Y 实际利率（TIPS） | 黄金与长久期资产机会成本 | `uv run python -m tools.data DFII10` |
| SOFR | 美元短端无风险融资利率 | `uv run python -m tools.data SOFR` |
| ON RRP / TGA / 准备金 | 美元净流动性水位 | `RRPONTSYD`、`WTREGEN`、`WRESBAL` |
| USDJPY | 日元套息交易拥挤与平仓温度 | `uv run python -m tools.data DEXJPUS` |
| 广义美元指数 | 全球美元金融条件松紧 | `uv run python -m tools.data DTWEXBGS` |
| 3M 交叉货币基差（选看） | 离岸美元稀缺压力 | 用 `tools.fx.implied_basis` 反推或查阅 BIS / 研报 |

---

## 第 1 周 10 道闭卷总自测（D07 验收，括号为对应天）

1. （D01）商业银行给企业放贷 100 后，整个银行体系的存款总量变了吗？美联储准备金变了吗？
2. （D02）一张票息 4%、面值 100 的债券，当市场收益率从 4% 涨到 5% 时，为什么 30 年期长债跌超过 15%，而 2 年期短债只跌不到 2%？
3. （D02）一家股本 10、活期存款 90、满仓持有 100 面值 10 年期国债的银行，利率上行 100bp 后为何直接面临挤兑危机？
4. （D03）美联储资产规模不变时，财政部 TGA 从 7,000 亿升至 9,000 亿且 ON RRP 不变，银行准备金如何变动？
5. （D04）为什么远期汇率（FX Forward）是套利合成成本，而非银行对未来即期汇率的预测？
6. （D04）美元利率 4%、人民币利率 2%，3 个月期 USDCNY 远期相比即期是升水还是贴水？原因是什么？
7. （D05）为什么 BIS 把外汇掉期（FX Swap）称为超 80 万亿美元的「隐藏美元债务」？
8. （D05）收入全为本币、负债为美元债的公司，在美元大幅升值时，汇率风险如何演变成信用违约风险？
9. （D06）借 0.5% 日元买 4.5% 美元资产，1 年期套息交易中，日元升值大约多少就会吃光全年利差？
10. （D06）为什么套息交易触发追保去杠杆后，日元往往继续急升、美股和 BTC 同步承压？
