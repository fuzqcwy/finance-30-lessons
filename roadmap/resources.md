# 学习资源清单

> 调研日期：2026-12-18。标 ✅ 的链接已确认存在；其余来自已有知识，使用前请自行核实。
> 原则：**最小通路**。每个主题只保留 1–2 个主参考，主线学习以本仓库讲义与 AI 对练为主。

## 1. 货币管道与利率基础（第 1 周 D01–D03）
| 资源 | 用途 | 链接 |
|---|---|---|
| Perry Mehrling《Economics of Money and Banking》（Columbia / INET，Coursera 免费旁听） | 全程用资产负债表讲货币层级、交易商、央行，是 D01/D03 的理论骨架 | ✅ https://www.coursera.org/learn/money-banking |
| Joseph Wang《Central Banking 101》+ FedGuy.com | 前纽约联储公开市场交易员讲准备金、ON RRP、TGA 与缩表管道（D03） | https://fedguy.com |
| Frank Fabozzi《Bond Markets, Analysis, and Strategies》（前 4 章） | 债券贴现、修正久期与凸性的标准教材参考（D02） | 书 |
| FSB《Global Monitoring Report on NBFI 2026》 | 2025 年末非银资产 298.1 万亿美元，占 52.5%，增速 9.7% vs 银行 4.8%（D03） | ✅ https://www.fsb.org/2026/12/global-monitoring-report-on-nonbank-financial-intermediation-2026/ |

## 2. 汇率、离岸美元与套息平仓（第 1 周 D04–D06）
| 资源 | 要点 | 链接 |
|---|---|---|
| BIS 季报 2022-12《Dollar debt in FX swaps and forwards: huge, missing and growing》 | 表外美元偿付义务超 80 万亿美元，非美非银约 26 万亿美元（D05） | ✅ https://www.bis.org/publ/qtrpdf/r_qt2212h.htm |
| Du, Tepper, Verdelhan《Deviations from Covered Interest Rate Parity》 | 2008 年后 CIP 偏离与交叉货币基差的经典实证论文（D04–D05） | ✅ https://conference.nber.org/confer/2016/SI2016/IFM/Du_Tepper_Verdelhan.pdf |
| Clarus《Mechanics of Cross Currency Swaps》 | CCS 现金流与基差报价惯例（D05 可选进阶） | ✅ https://www.clarusft.com/mechanics-of-cross-currency-swaps/ |
| CEPR VoxEU《Foreign exchange swaps: hidden debt, lurking vulnerability》 | 离岸美元隐性债务精简解读（D05） | ✅ https://cepr.org/voxeu/columns/foreign-exchange-swaps-hidden-debt-lurking-vulnerability |
| Eurodollar University（Jeff Snider 播客） | 离岸美元视角市场解读，作为一家之言批判性收听 | ✅ https://podcasts.apple.com/podcast/eurodollar-university/id1506469669 |

## 3. 三大资产定价与预期差（第 2 周 D08–D14）
| 资产 / 主题 | 资源 | 链接 |
|---|---|---|
| 美股估值（D08–D09） | Aswath Damodaran 估值公开课与年度隐含股权风险溢价（ERP）数据 | https://pages.stern.nyu.edu/~adamodar/ |
| 黄金（D10） | World Gold Council《Gold Return Attribution Model (GRAM)》与短期驱动数据 | ✅ https://www.gold.org/goldhub/tools/gold-return-attribution-model |
| BTC（D11） | 比特币白皮书（9 页原文）+ 现货 ETF 资金流（Farside）/ 资金费率（Coinglass） | https://bitcoin.org/bitcoin.pdf |
| 预期差与拥挤度（D12） | Michael Mauboussin《Expectations Investing》：从当前股价反推市场隐含预期 | 书 |
| 跨资产周期（D13） | Howard Marks《Mastering the Market Cycle》与 Bridgewater 全天候宏观象限框架 | 书 |

## 4. 双层交易系统、仓位风控与回测审计（第 3–4 周 D15–D30）
| 资源 | 用途 | 链接 |
|---|---|---|
| Van Tharp《Trade Your Way to Financial Freedom》 | 1R 定义、仓位管理与期望值（D18/D29） | 书 |
| Robert Carver《Systematic Trading》 | 波动率目标、跨资产相关性折算与双层风控设计（D18/D20） | 书 |
| Ernest Chan《Quantitative Trading》 | 个人交易者的回测陷阱、样本外检验与滑点估算（D16/D19） | 书 |
| Philip Tetlock《Superforecasting》 | 可证伪概率预测与 Brier 分数校准（D07/D14/D29） | 书 |
| Annie Duke《Thinking in Bets》 | 区分决策质量与单次结果运气，避免「结果论」（D23–D30） | 书 |

## 5. 精选频道（固定看 2–3 个即可，不刷信息流）
| 频道 | 定位 |
|---|---|
| Blockworks Forward Guidance | 宏观与流动性深度访谈（Joseph Wang、Michael Howell 等常客） |
| Ben Felix（Common Sense Investing） | 基于实证文献拆解散户认知偏见与因子收益 |
| Patrick Boyle | 前对冲基金经理剖析金融史事件与交易机制 |
| The Plain Bagel / Money & Macro | 新手友好的债券、利率与宏观动画讲解 |

## 6. 核心免费数据源（均已接入或配合 `tools/data.py` 使用）
| 数据 | 来源 | 用法 |
|---|---|---|
| 美债收益率（DGS30/DGS10）、10Y 实际利率（DFII10）、SOFR、ON RRP、TGA、准备金、USDJPY、美元指数 | FRED（免 Key CSV） | `uv run python -m tools.data DGS30` |
| 美联储资产负债表（每周四更新） | 美联储 H.4.1 报告 | https://www.federalreserve.gov/releases/h41/ |
| 美国财政部每日现金余额（TGA） | Fiscal Data Treasury Statement | https://fiscaldata.treasury.gov/ |
| 降息/加息隐含概率 | CME FedWatch | https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html |
| 期货投机持仓拥挤度 | CFTC COT 持仓报告 | https://www.cftc.gov/MarketReports/CommitmentsofTraders/ |
| 美股 / 黄金 / BTC 历史价格 | yfinance（非官方接口，带本地缓存） | `uv run python -m tools.data --yf GC=F` |
