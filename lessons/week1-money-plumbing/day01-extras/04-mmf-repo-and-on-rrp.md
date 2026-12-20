# 04 · 货币基金、回购与 ON RRP · 深挖与题库

> 上一篇：[03 贷款创造存款与 QE](03-loans-create-deposits-and-qe.md) · 下一篇：[05 综合自测](05-self-test-and-trading-links.md)
> **核心讲解已并入 [day01 M5](../day01.md#m5)**：货基是什么、回购的当铺类比、ON RRP 的命名记法、它为什么存在、主线 ④⑤ 时序图，以及 CD / ON RRP / 国库券三种去向对比表都在那里。
> 本篇保留：ON RRP 与准备金的真实数据、留到 D03 揭晓的谜题、额外题库与扩展资源。

---

## 1. 真实数据：ON RRP 从 0 到 2.55 万亿，再回到接近 0

| 日期 | ON RRP 余额（RRPONTSYD） | 银行准备金（WRESBAL） |
|---|---:|---:|
| 2021-03 初 | 接近 0 | 约 3.37 万亿 |
| 2021-12-31 | 1.90 万亿 | 4.12 万亿 |
| **2022-12-30** | **2.55 万亿（峰值）** | 3.02 万亿 |
| 2023-12-29 | 1.02 万亿 | 3.45 万亿 |
| 2025-12-31 | 0.11 万亿 | 2.96 万亿 |
| 2026-12-17 | 0.02 万亿 | 3.00 万亿（2026-12-16） |

来源：FRED `RRPONTSYD`（日度）与 `WRESBAL`（周度），本仓库缓存于 2026-12-17 拉取。复现：

```bash
uv run python -m tools.data RRPONTSYD --start 2021-01-01 --plot
```

**🤔 留给你的谜题（D03 揭晓）**：2022 年底到 2025 年底，ON RRP 减少了约 2.4 万亿美元。按 day01 M5 的逻辑，准备金应该增加约 2.4 万亿，实际上准备金却基本持平（3.02 → 2.96 万亿）。少掉的那部分去哪了？提示：回到 [day01 M6](../day01.md#m6) 的公式「准备金 ≈ 美联储资产 − 现钞 − TGA − ON RRP」，想想这几年美联储资产在做什么（QE 还是 QT？），TGA 又发生了什么变化。答案见 [D03 补充讲义 02](../day03-extras/02-reading-the-fed-balance-sheet.md)。

---

## ✅ 额外题库

1. 用「看资产负债表」的方法判断：ON RRP 余额是美联储的资产还是负债？是谁借钱给谁？
2. 货基从 ON RRP 撤出 100，转而通过回购借给一家对冲基金（对冲基金把钱存在银行A）。银行准备金怎么变？
3. 一家货基同时做了两件事：从 ON RRP 撤出 50，又用 50 认购财政部新发的国库券（财政部收款进 TGA）。美联储资产不变，银行准备金净变化是多少？

<details><summary>看答案</summary>

1. 负债。记在美联储负债端，说明是**货基等机构借钱给美联储**。
2. 准备金 +100。钱从美联储的 RRP 科目回到对冲基金在银行A 的存款，银行A 的准备金 +100。这就是「RRP 放水」。
3. 净变化为 0。钱只是在美联储负债端从 RRP 搬到了 TGA，没有回到银行体系。这正是上面谜题的线索之一：RRP 下降不一定等于准备金上升，还要看 TGA 和美联储资产。
</details>

---

## 📚 扩展资源

图例：✅ 已检索确认（2026-12-18）· 🔎 搜索链接 · ⚠️ 未逐条核实

| 渠道 | 资源 | 怎么用 |
|---|---|---|
| 官方博客 | ✅ 纽约联储 Liberty Street Economics《[How the Fed's Overnight Reverse Repo Facility Works](https://libertystreeteconomics.newyorkfed.org/2022/01/how-the-feds-overnight-reverse-repo-facility-works/)》（2022-01） | **本篇首选延伸阅读**，官方一页讲清谁能用、为什么是利率地板 |
| 官方 | ✅ 纽约联储《[FAQs: Reverse Repurchase Agreement Operations](https://www.newyorkfed.org/markets/rrp_faq)》 | 查当前利率、交易对手上限、操作时间。数字会变，以页面为准 |
| 文章 | ✅ Brookings《[What is the repo market, and why does it matter?](https://www.brookings.edu/articles/what-is-the-repo-market-and-why-does-it-matter/)》 | 回购市场入门，附带 2019-09 回购利率飙升事件的背景 |
| 数据 | ✅ FRED [RRPONTSYD](https://fred.stlouisfed.org/series/RRPONTSYD) · 美联储 [H.4.1](https://www.federalreserve.gov/releases/h41/) | 看原始数据。H.4.1 每周四更新美联储资产负债表，D03 起每周看 |
| YouTube | 🔎 [Fed reverse repo facility explained](https://www.youtube.com/results?search_query=Fed+overnight+reverse+repo+facility+explained+money+market+funds) | 挑 2022 年以后、15 分钟以内的讲解；遇到把方向讲反的视频，正好拿来练「看资产负债表」 |
| 经典书 | ✅ Joseph Wang《Central Banking 101》 | 讲 ON RRP 与货基行为的章节，D03 正式用 |
| X | ✅ Joseph Wang `@FedGuy12` | ON RRP 与 TGA 余额变动时，他通常会给出管道视角的解读 |
| GitHub | 本仓库 [`tools/data.py`](../../../tools/data.py) | 用 `--plot --mark` 在 RRP 曲线上标注你关心的日期 |
