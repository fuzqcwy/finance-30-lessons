# 金融新手 30 课：先猜，再验证

给没学过会计、想自己做交易决定的人。用美股、黄金、BTC 讲清三件事：**钱怎么流动，价格假设了什么，错了会亏多少。**

不荐股，不教你预测涨跌。每个数字都能用脚本重新算出来，连我们自己的示例规则也拿去回测了：**它在 SPY 上没有跑赢「少买一点」**，这个结论就写在课里。

<p align="center"><img src="assets/charts/d20-three-rulers.svg" width="720" alt="示例交易规则、一直拿着、同样少的仓位，三者的年化收益和最大回撤对比"></p>

## 从哪里开始

| 你想 | 做什么 | 要装什么 |
|---|---|---|
| **先试 3 分钟** | 打开[在线版](https://fuzqcwy.github.io/finance-30-lessons/)，在首页猜一题，再拖动滑块验证 | 不用 |
| **约 8 小时学到能用** | 走[核心路线](lessons/core-path.md)：11 次，学完有一份自己的一页计划 | 不用 |
| **系统学完 30 课** | 看[课表](roadmap/30-day-plan.md)：必修 78 次，约 60 小时（讲义估时） | 第 4 周盲测需要装环境 |
| **让 AI 一对一带你** | 按下面三步装好，对它说「开始 核心 第 1 次」 | git、uv、AI 助手 |

### 让 AI 带你学

适合能读取本地文件夹、会看 `AGENTS.md` 的 AI 编程助手，例如 Claude Code、Codex、Cursor。它会先问再讲，用后台脚本算数，替你记错题和复习日期。

1. 装 [uv](https://docs.astral.sh/uv/getting-started/installation/)，然后下载课程：

   ```bash
   git clone https://github.com/fuzqcwy/finance-30-lessons.git && cd finance-30-lessons && uv sync
   ```

2. 用 AI 助手打开这个文件夹。
3. 发一句话：

   ```text
   开始 核心 第 1 次
   ```

只有网页版聊天机器人也行：复制每周的便携提示词（[第 1 周](lessons/week1-money-plumbing/roleplay-prompts.md)、[2](lessons/week2-asset-pricing/roleplay-prompts.md)、[3](lessons/week3-trading-toolkit/roleplay-prompts.md)、[4](lessons/week4-live-practice/roleplay-prompts.md)）。它不能运行脚本，数字以讲义为准。

## 学什么

| 周 | 主题 | 学完能做到 | 入口 |
|---|---|---|---|
| 1 | 钱的管道与利率 | 给一笔交易画出谁欠谁；算出借钱投资跌多少会被强制卖出 | [大纲](lessons/week1-money-plumbing/00-outline.md) · [闪卡](lessons/week1-money-plumbing/flashcards.md) |
| 2 | 三大资产怎么定价 | 看到一个 PE，反推市场假设了多少增长；用历史数据检验一句「因为 A 所以 B」 | [大纲](lessons/week2-asset-pricing/00-outline.md) · [闪卡](lessons/week2-asset-pricing/flashcards.md) |
| 3 | 把想法写成计划 | 写出陌生人能照做的规则；算出该买多少；识破一份好看的回测 | [大纲](lessons/week3-trading-toolkit/00-outline.md) · [闪卡](lessons/week3-trading-toolkit/flashcards.md) |
| 4 | 拿到没见过的行情里 | 走完 4 场**匿名**历史盲测；分清运气和执行 | [大纲](lessons/week4-live-practice/00-outline.md) · [闪卡](lessons/week4-live-practice/flashcards.md) |

不确定适不适合自己，看[这门课为谁写](roadmap/audience.md)。查词用[术语表](glossary.md)，延伸阅读在[学习资源](roadmap/resources.md)。

## 每一段怎么学

**闭卷回忆 → 先猜并报信心 → 拆解 → 换个场景 → 讲给外行听。** 学完 +2、+7、+21 天回来，只做错题。[为什么这样安排](roadmap/how-to-learn.md)

## 和别的课有什么不同

- **先猜再看。** 每个模块先让你押一个答案，再揭晓。
- **数字可复现。** 账表、定价、仓位、回测都由 `tools/` 和 `scenarios/` 算出，有测试守着。
- **说不成立的话。** 每条「因为 A 所以 B」都找反例，标明是数据支持、弱证据，还是只是纪律。
- **在看不到结局时练习。** 盲测里没有日期，价格从 100 起，先交决定才能往前走。

## 保存自己的学习记录

`journal/` 里都是空模板。想长期记录，点 GitHub 页面上的 **Use this template** 建一个**私有**仓库再学。直接 fork 出来的仓库是公开的，不要把持仓和交易写进去。

<details><summary>直接运行后台脚本（可选）</summary>

需要 Python 3.12 和 uv，在仓库根目录运行。

```bash
uv run pytest                                                          # 全部测试，不联网
uv run python -m scenarios.d02_bond_duration                           # 加息时，加了杠杆的银行会怎样
uv run python -m tools.pricing bond --years 2,10,30 --shock-bps 100    # 利率变 1%，债券变多少
uv run python -m tools.risk size --account 100000 --entry 500 --stop 480   # 该买多少
uv run python -m tools.backtest run --yf SPY --fee-bps 3 --slippage-bps 0 --tbill  # 示例规则的回测
uv run python -m tools.replay cases                                    # 四场盲测的进度
uv run python -m scenarios.d14_scorecard --live                        # 每周宏观评分表
```

`tools.backtest`、`--live` 和盲测开场（`tools.replay start`）会从 FRED 或 Yahoo Finance 拉数据，其余不联网。Yahoo 接口是非官方的，可能限流；拉不到就过一会儿再试。

</details>

<details><summary>仓库目录</summary>

```text
lessons/      核心路线 core-path.md，和四周 30 课讲义
quizzes/      题库，网页和 AI 共用
journal/      空白模板：一页计划、交易计划、预测、日志
roadmap/      课表、读者说明、学习资源
scenarios/    每课的演示脚本，一个脚本证明一个结论
tools/        计算引擎：记账、汇率、定价、风险、回测、盲测、绘图
web/          在线版的生成脚本和互动实验
tests/        测试
```

⚠️ 走完第 4 周盲测之前，不要打开各场的 `01-debrief.md`、`scenarios/w4_debrief.py` 和 `tools/replay.py`，里面有答案。

</details>

## 状态和参与

**v0.9 内测**。讲义和脚本已完成，但时长和难度是推断，还缺真实读者的反馈。学完任何一段，都欢迎用「学习反馈」模板告诉我们用了多久、卡在哪一句。改讲义或题库见 [CONTRIBUTING.md](CONTRIBUTING.md)。

真实数据截至 2026-12，讲义里都注明了来源和日期。

## 免责声明与许可

本仓库是学习材料，**不构成投资建议**。交易可能亏掉全部本金，用杠杆可能亏得更多。是否交易、买什么、买多少，由你自己决定并承担结果。

代码用 [MIT](LICENSE)，讲义和题库用 [CC BY-NC-SA 4.0](LICENSE-CONTENT.md)。
