# 参与和维护

最有用的贡献不是新内容，而是**你学的时候在哪里卡住了**。请用「学习反馈」模板开一个 issue：哪一段、用了多久、卡在哪一句。

## 我们接受什么

| 很欢迎 | 先开 issue 讨论 | 不接受 |
|---|---|---|
| 事实错误，附一手来源 | 新的一课，或移动内容 | 荐股、点位预测、返佣链接 |
| 讲不清楚的句子，附改法 | 新的依赖、框架 | 接入券商或交易所的下单接口 |
| 更好的反例、更贴近生活的例子 | 改《交易计划》的规则 | 整段转载他人文章 |

## 本地环境

需要 [uv](https://docs.astral.sh/uv/) 和 Python 3.12。

```bash
uv sync                                                    # 安装
uv run pytest                                              # 测试，不联网
uv run python .agents/skills/lesson-upgrade/scripts/lesson_lint.py D01   # 查一课，换课号即可
uv run --group web python -m web.build                     # 生成网站源文件
uv run --group web mkdocs serve                            # 本地预览网站
```

## 改讲义

完整标准在 [.agents/skills/lesson-upgrade/SKILL.md](.agents/skills/lesson-upgrade/SKILL.md)。最常用的几条：

- 一段不超过 60 分钟；每个模块只引入一个新概念，都有「🤔 先猜」和「✅ 闭卷检查」。
- **数字从脚本输出里抄，不心算。** 示例数字标「示例」；真实数据写来源和日期；没核实的标「待核实」。
- 「因为 A 所以 B」先找一个反例。找得到，就写成待检验假设。
- 加内容之前先问：学习者真会追问吗？属于这一天吗？主文里还没有吗？有一个「否」就不加。
- 不给个性化投资建议。规则和参数只当例子，不写成推荐。
- 第 4 周是匿名盲测：除了各场的 `01-debrief.md`，任何地方都不能写出盲测窗口的日期、事件名和走势，提交信息和 issue 标题也一样。

## 改题库

`quizzes/dXX.json`，格式和规则见 [quizzes/README.md](quizzes/README.md)。数值题的答案必须能由 `tools/` 或 `scenarios/` 重新算出来，由 `tests/test_quizzes.py` 核对。

## 改工具

- 先写或更新 `tests/` 里的测试，用真实的计算，不用 Mock 替代被测逻辑。
- 新场景写成 `scenarios/dXX_*.py`：一个脚本只证明一个结论，数据写死在文件里并注明来源，保证离线能复现。

## 真实数据怎么更新

讲义里的真实数据**截至 2026-12**。它们是用来讲机制的例子，不追求每天最新。

- 标了 `--live` 的脚本会拉最新值，讲义正文不跟着改。
- 规则或制度变了（例如税法、保证金规则、美联储的工具），要改正文，并写上生效日期。
- 每年集中核对一次制度类内容。发现过期的，欢迎开 issue。

## 许可

提交即表示同意：代码按 MIT，内容按 CC BY-NC-SA 4.0 发布，见 [LICENSE-CONTENT.md](LICENSE-CONTENT.md)。
