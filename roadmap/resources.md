# 学习资源清单

> 调研日期：2026-12-18。标 ✅ 的链接本次调研中确认存在；其余来自已有知识，使用前请自己再确认一次。
> 原则：**最小通路**。每个主题只选 1–2 个主资源，其余是需要时查阅的参考。

## 1. 主线：会计视角的货币银行学（第 1 周）
| 资源 | 用途 | 链接 |
|---|---|---|
| Perry Mehrling《Economics of Money and Banking》（Columbia / INET，Coursera 免费旁听） | 全程用资产负债表讲货币层级、交易商、央行。第 1 周的理论骨架 | ✅ https://www.coursera.org/learn/money-banking |
| Joseph Wang《Central Banking 101》+ FedGuy.com | 前纽约联储公开市场交易员讲美联储管道：准备金、RRP、TGA、QT | https://fedguy.com |
| Perry Mehrling《The New Lombard Street》 | 2008 年后美联储如何成为"最后交易商" | 书 |
| Lyn Alden《Broken Money》 | 从货币史到美元体系，适合作通识读物 | 书 |

## 2. 离岸美元、FX swap、交叉货币基差（第 1 周）
| 资源 | 要点 | 链接 |
|---|---|---|
| BIS 季报 2022-12《Dollar debt in FX swaps and forwards: huge, missing and growing》 | 表外美元偿付义务超过 80 万亿；美国以外非银约 26 万亿 | ✅ https://www.bis.org/publ/qtrpdf/r_qt2212h.htm |
| BIS 季报 2017-09《FX swaps and forwards: missing global debt?》 | 同一问题的首次系统论述 | ✅ https://www.bis.org/publ/qtrpdf/r_qt1709e.htm |
| CEPR VoxEU《Foreign exchange swaps: hidden debt, lurking vulnerability》 | 上面论文的短版 | ✅ https://cepr.org/voxeu/columns/foreign-exchange-swaps-hidden-debt-lurking-vulnerability |
| Du, Tepper, Verdelhan《Deviations from Covered Interest Rate Parity》 | 2008 年后 CIP 持续偏离的经典论文 | ✅ https://conference.nber.org/confer/2016/SI2016/IFM/Du_Tepper_Verdelhan.pdf |
| Clarus《Mechanics of Cross Currency Swaps》 | CCS 的现金流与基差报价惯例 | ✅ https://www.clarusft.com/mechanics-of-cross-currency-swaps/ |
| Eurodollar University（Jeff Snider，YouTube / 播客） | 离岸美元视角的市场解读，观点鲜明，**当作一家之言** | ✅ 播客：https://podcasts.apple.com/podcast/eurodollar-university/id1506469669 |
| MacroVoices #548 Jeff Snider：Eurodollar System Overview | 一集讲清他的框架 | ✅ https://macrovoices.com/podcast-transcripts/548-jeff-snider-eurodollar-system-overview |
| Zoltan Pozsar《Global Money Notes》（Credit Suisse 时期） | 货币市场管道的深度研究，进阶读 | 网上可搜到 PDF |

## 3. 非银金融（第 1 周 D5）
| 资源 | 要点 | 链接 |
|---|---|---|
| FSB《Global Monitoring Report on NBFI 2026》 | 2025 年末非银 298.1 万亿美元，占 52.5%，增速 9.7% vs 银行 4.8% | ✅ https://www.fsb.org/2026/12/global-monitoring-report-on-nonbank-financial-intermediation-2026/ |
| FSB 2026 新闻稿 | 同上，摘要版 | ✅ https://fsb.org/2026/12/fsb-reports-rise-in-nonbank-financial-intermediation-to-298-1-trillion-in-2025 |

## 4. 资产定价（第 2 周）
| 资产 | 资源 | 链接 |
|---|---|---|
| 黄金 | World Gold Council 的 Gold Return Attribution Model（GRAM）：经济扩张、风险、机会成本（利率 + 汇率）、动量四类因素，央行购金是模型外主要因素 | ✅ https://www.gold.org/goldhub/tools/gold-return-attribution-model |
| 黄金 | WGC 短期金价驱动因素数据 | ✅ https://www.gold.org/goldhub/data/short-term-gold-price-drivers |
| BTC | 比特币白皮书（9 页，必读原文） | https://bitcoin.org/bitcoin.pdf |
| BTC | 现货 ETF 资金流（如 Farside Investors）、资金费率与未平仓量（如 Coinglass） | 自行搜索确认 |
| 美股 | Aswath Damodaran 估值课与每年 1 月的隐含股权风险溢价数据 | https://pages.stern.nyu.edu/~adamodar/ |

## 5. YouTube / 播客（挑 2–3 个固定看，不要刷）
| 频道 | 适合 | 备注 |
|---|---|---|
| Blockworks Forward Guidance | 宏观与流动性访谈（Joseph Wang、Michael Howell 常客） | ✅ |
| Patrick Boyle | 前对冲基金经理讲市场事件，冷静、带反讽 | |
| Ben Felix（Common Sense Investing） | 基于研究文献的投资常识，适合纠正交易者的偏见 | |
| Money & Macro | 宏观机制动画讲解 | |
| The Plain Bagel | 新手友好的金融概念 | |
| 小Lin说 | 中文财经科普，事件背景讲得清楚 | |

## 6. 交易与量化工具（第 3–4 周）
| 资源 | 用途 | 链接 |
|---|---|---|
| backtesting.py | **本课程使用**：API 最简单，几十行就能回测 | https://github.com/kernc/backtesting.py |
| awesome-quant | 量化库与资源索引（查阅用） | ✅ https://github.com/wilsonfreitas/awesome-quant |
| awesome-systematic-trading | 系统化交易资源索引 | ✅ https://github.com/wangzhe3224/awesome-systematic-trading |
| vectorbt / backtrader / freqtrade | 进阶：向量化参数扫描 / 事件驱动 / 加密机器人。**30 天内不引入** | ✅ 见 awesome-quant |
| Ernest Chan《Quantitative Trading》 | 个人量化交易的入门书 | 书 |
| Van Tharp《Trade Your Way to Financial Freedom》 | 仓位管理与 R 倍数 | 书 |

## 7. 科学方法与决策
| 资源 | 用途 |
|---|---|
| Philip Tetlock《Superforecasting》 | 写可证伪的预测并打分（Brier 分数），对应 `journal/predictions.md` |
| Annie Duke《Thinking in Bets》 | 区分决策质量和结果运气，对应交易复盘 |

## 8. 数据源
| 数据 | 来源 | 用法 |
|---|---|---|
| 美债收益率、实际利率、SOFR、RRP、TGA、准备金、USDJPY、美元指数 | FRED（免 key 的 CSV） | `uv run python -m tools.data DGS30` |
| 美联储资产负债表（每周四） | 美联储 H.4.1 | https://www.federalreserve.gov/releases/h41/ |
| TGA 每日数据 | 美国财政部 Daily Treasury Statement | https://fiscaldata.treasury.gov/ |
| 降息/加息概率 | CME FedWatch | https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html |
| 日元投机仓位 | CFTC 持仓报告（COT） | https://www.cftc.gov/MarketReports/CommitmentsofTraders/ |
| 美股 / 黄金 / BTC 价格 | yfinance（非官方接口，可能失效） | `uv run python -m tools.data --yf GC=F` |
