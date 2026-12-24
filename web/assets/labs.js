/* 四个互动实验。公式和 Python 引擎一致，由 tests/test_web_js.py 逐点比对。 */
(function () {
  "use strict";

  // ---------- 纯函数 ----------
  /** scenarios.d06_margin_account.trigger_drop */
  const triggerDrop = (leverage, maintenance) => 1 - (1 - 1 / leverage) / (1 - maintenance);
  /** scenarios.d08_share_value.implied_growth */
  const impliedGrowth = (pe, r, payout) => r - payout / pe;
  /** tools.risk.position_size，加上跳空后的实际亏损 */
  function positionSize(account, riskPct, entry, stop, gap) {
    const perUnit = Math.abs(entry - stop);
    const units = (account * riskPct) / perUnit;
    return { risk: account * riskPct, units, notional: units * entry, gapLoss: units * perUnit * gap };
  }
  /** scenarios.d17_expectancy.expectancy */
  const expectancy = (win, avgWin, avgLoss) => win * avgWin - (1 - win) * avgLoss;
  /** scenarios.d29_small_sample.win_rate_range */
  function winRateRange(wins, n, z = 1.96) {
    const p = wins / n, d = 1 + (z * z) / n;
    const mid = (p + (z * z) / (2 * n)) / d;
    const half = (z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n))) / d;
    return [mid - half, mid + half];
  }
  /** 先跌 drop 再回到原价，账户剩原来的几成。触线就一次卖光，和讲义的简化一致。 */
  function afterRoundTrip(leverage, maintenance, drop) {
    const t = triggerDrop(leverage, maintenance);
    return drop >= t ? Math.max(0, 1 - leverage * Math.max(t, 0)) : 1;
  }
  /** people 个人用同一套规则各做 n 笔，每个人的平均 R */
  function simulate(win, payoff, n, people, seed) {
    let s = seed >>> 0;
    const rand = () => { // mulberry32
      s = (s + 0x6d2b79f5) >>> 0;
      let t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    return Array.from({ length: people }, () => {
      let sum = 0;
      for (let i = 0; i < n; i += 1) sum += rand() < win ? payoff : -1;
      return sum / n;
    });
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { triggerDrop, impliedGrowth, positionSize, expectancy, winRateRange, afterRoundTrip, simulate };
    return;
  }

  // ---------- 小工具 ----------
  const pct = (x, d = 1) => `${(x * 100).toFixed(d)}%`.replace("-", "−");
  const num = (x, d = 0) => x.toLocaleString("en-US", { maximumFractionDigits: d }).replace("-", "−");
  const signed = (x, d = 2) => `${x < 0 ? "−" : "+"}${Math.abs(x).toFixed(d)}`;
  const NS = "http://www.w3.org/2000/svg";
  function svg(tag, attrs, text) {
    const n = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => n.setAttribute(k, v));
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function html(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  /** 画一个实验：标题、滑块、结论、数字、图 */
  function lab(node, { title, controls, draw }) {
    const values = {};
    const says = html("p", "lab-says");
    const tiles = html("div", "lab-tiles");
    const chart = html("div", "lab-chart");
    const panel = html("div", "lab-controls");
    says.setAttribute("aria-live", "polite");
    const refresh = () => {
      const r = draw(values, Math.max(280, Math.min(600, chart.clientWidth || panel.clientWidth || 560)));
      says.textContent = r.says;
      tiles.replaceChildren(...(r.tiles || []).map(([k, v]) => {
        const t = html("div");
        t.append(html("span", "", k), html("strong", "", v));
        return t;
      }));
      chart.replaceChildren(...(r.chart ? [r.chart] : []));
      chart.hidden = !r.chart;
    };
    let last = 0;
    window.addEventListener("resize", () => { if (Math.abs(node.clientWidth - last) > 20) { last = node.clientWidth; refresh(); } });
    controls.forEach((c) => {
      values[c.key] = c.value;
      if (c.button) {
        const b = html("button", "md-button", c.button);
        b.type = "button";
        b.addEventListener("click", () => { values[c.key] += 1; refresh(); });
        panel.append(b);
        return;
      }
      const label = html("label"), out = html("output", "", c.show(c.value)), input = html("input");
      Object.assign(input, { type: "range", min: c.min, max: c.max, step: c.step, value: c.value });
      input.setAttribute("aria-valuetext", c.show(c.value));
      input.addEventListener("input", () => {
        values[c.key] = Number(input.value);
        out.textContent = c.show(values[c.key]);
        input.setAttribute("aria-valuetext", out.textContent);
        refresh();
      });
      label.append(html("span", "", c.label), out, input);
      panel.append(label);
    });
    node.replaceChildren(html("p", "lab-title", `🧪 ${title}`), panel, says, tiles, chart, html("p", "lab-note", "示例，用来看清关系，不是建议。"));
    refresh();
  }

  /** 折线图：一条 y 轴，名字直接写在线旁边 */
  function lineChart({ x, y, xTicks, yTicks, xLabel, yLabel, fx, fy, lines, dots, label, width }) {
    const W = width, H = 260, L = 46, R = 96, T = 26, B = 40;
    const px = (v) => L + ((v - x[0]) / (x[1] - x[0])) * (W - L - R);
    const py = (v) => H - B - ((v - y[0]) / (y[1] - y[0])) * (H - T - B);
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": label });
    yTicks.forEach((v) => {
      s.append(svg("line", { x1: L, x2: W - R, y1: py(v), y2: py(v), class: v === yTicks[0] ? "axis" : "grid" }),
        svg("text", { x: L - 8, y: py(v) + 4, "text-anchor": "end" }, fy(v)));
    });
    xTicks.forEach((v) => s.append(svg("text", { x: px(v), y: H - B + 18, "text-anchor": "middle" }, fx(v))));
    s.append(svg("text", { x: L, y: 14 }, yLabel), svg("text", { x: W - R, y: H - 4, "text-anchor": "end" }, xLabel));
    const ends = lines.filter((l) => l.name).map((l) => py(l.points[l.points.length - 1][1]));
    const crowded = ends.length === 2 && Math.abs(ends[0] - ends[1]) < 18;
    lines.forEach((l) => {
      s.append(svg("path", { d: l.points.map(([a, b], i) => `${i ? "L" : "M"}${px(a).toFixed(1)},${py(b).toFixed(1)}`).join(""), class: `line ${l.cls}` }));
      if (l.name) {
        const [a, b] = l.points[l.points.length - 1];
        s.append(svg("text", { x: px(a) + 8, y: py(b) + 4 + (crowded ? (py(b) === Math.min(...ends) ? -8 : 10) : 0), class: "name" }, l.name));
      }
    });
    (dots || []).forEach((d) => {
      s.append(svg("circle", { cx: px(d.at[0]), cy: py(d.at[1]), r: 5, class: `dot ${d.cls}` }));
      if (d.text) s.append(svg("text", { x: px(d.at[0]) + (d.dx || 0), y: py(d.at[1]) + (d.dy || -12), "text-anchor": d.anchor || "middle", class: "name" }, d.text));
    });
    return s;
  }

  // ---------- 四个实验 ----------
  const LABS = {
    leverage: (node) => lab(node, {
      title: "跌多少，你会被强制卖出？",
      controls: [
        { key: "k", label: "杠杆", min: 1, max: 10, step: 0.5, value: 2, show: (v) => `${v} 倍` },
        { key: "m", label: "维持保证金（券商要求）", min: 0.05, max: 0.5, step: 0.05, value: 0.25, show: (v) => pct(v, 0) },
        { key: "d", label: "假设价格先跌", min: 0, max: 0.6, step: 0.01, value: 0.35, show: (v) => pct(v, 0) },
      ],
      draw: ({ k, m, d }, width) => {
        const t = triggerDrop(k, m);
        if (k > 1 && t <= 1e-9) {
          return { says: `${k} 倍杠杆，开仓时你自己的钱只占 ${pct(1 / k, 0)}，低于要求的 ${pct(m, 0)}。这笔一开始就不允许。`, tiles: [], chart: null };
        }
        const forced = k > 1 && d >= t - 1e-9;
        const back = k > 1 ? afterRoundTrip(k, m, forced ? Math.max(d, t) : d) : 1;
        const end = 0.6;
        const mine = k === 1 ? [[0, 1], [end, 1 - end]] : [[0, 1], [Math.min(t, end), 1 - k * Math.min(t, end)], ...(t < end ? [[end, 1 - k * t]] : [])];
        const now = k > 1 && forced ? 1 - k * t : 1 - k * d;
        const chart = lineChart({
          width, x: [0, end], y: [0, 1], xTicks: [0, 0.2, 0.4, 0.6], yTicks: [0, 0.25, 0.5, 0.75, 1], fx: (v) => pct(v, 0), fy: (v) => pct(v, 0),
          xLabel: "价格跌了多少", yLabel: "你的钱还剩几成", label: "价格下跌时，自有资金剩余比例",
          lines: k === 1 ? [{ points: mine, cls: "s1", name: "你（不借钱）" }]
            : [{ points: [[0, 1], [end, 1 - end]], cls: "muted", name: "不借钱" }, { points: mine, cls: "s1", name: `你，${k} 倍` }],
          dots: [{ at: [d, Math.max(0, now)], cls: "s1" }],
        });
        return {
          says: k === 1 ? "不借钱，就没有人能强迫你卖。跌多深，都等得到它涨回来（如果它会涨回来）。"
            : forced ? `跌 ${pct(d, 0)}，你在跌 ${pct(t)} 时已经被卖光。就算价格随后全部涨回来，你也只剩 ${pct(back, 0)}。`
              : `跌 ${pct(d, 0)} 还没触线，但再多跌 ${pct(t - d)} 就会被强制卖出。`,
          tiles: [["触线跌幅", k === 1 ? "没有" : pct(t)], ["此刻还剩", pct(Math.max(0, now), 0)], ["价格涨回原点后", pct(back, 0)]],
          chart,
        };
      },
    }),

    growth: (node) => lab(node, {
      title: "这个价格，要你相信多快的增长？",
      controls: [
        { key: "pe", label: "PE", min: 8, max: 60, step: 1, value: 20, show: (v) => `${v} 倍` },
        { key: "r", label: "贴现率（你要求的回报）", min: 0.06, max: 0.12, step: 0.005, value: 0.09, show: (v) => pct(v) },
        { key: "p", label: "利润里能分的比例", min: 0.3, max: 1, step: 0.05, value: 0.6, show: (v) => pct(v, 0) },
      ],
      draw: ({ pe, r, p }, width) => {
        const g = impliedGrowth(pe, r, p);
        const points = Array.from({ length: 53 }, (_, i) => [8 + i, impliedGrowth(8 + i, r, p)]);
        const low = Math.min(0, Math.floor(points[0][1] * 50) / 50), high = 0.12;
        const ticks = [];
        for (let v = low; v <= high + 1e-9; v += 0.04) ticks.push(v);
        const less = impliedGrowth(pe, r, p) - 0.005;
        const newPe = p / (r - less);
        return {
          says: `${pe} 倍的价格，要求利润长期每年增长 ${pct(g)}，永远不停。${g > 0.05 ? "这比整个经济的长期增速还快（量级约 4%–5%），撑不了永远。" : ""}`,
          tiles: [["价格假设的长期增长", pct(g)], ["预期只下调 0.5 个点，PE 变成", `${newPe.toFixed(1)} 倍`], ["股价因此跌", pct(1 - newPe / pe, 0)]],
          chart: lineChart({
            width, x: [8, 60], y: [low, high], xTicks: [10, 20, 30, 40, 50, 60], yTicks: ticks, fx: (v) => `${v}`, fy: (v) => pct(v, 0),
            xLabel: "PE（倍）", yLabel: "要求的长期增长", label: "PE 越高，价格要求的长期增长越高",
            lines: [{ points, cls: "s1" }], dots: [{ at: [pe, g], cls: "s1", text: pct(g) }],
          }),
        };
      },
    }),

    size: (node) => lab(node, {
      title: "这笔该买多少？",
      controls: [
        { key: "a", label: "账户", min: 5000, max: 200000, step: 5000, value: 100000, show: (v) => `$${num(v)}` },
        { key: "r", label: "最多愿意亏", min: 0.0025, max: 0.03, step: 0.0025, value: 0.01, show: (v) => pct(v, 2) },
        { key: "s", label: "止损离买入价（买入价 $100）", min: 0.01, max: 0.2, step: 0.01, value: 0.04, show: (v) => pct(v, 0) },
        { key: "g", label: "跳空：成交在几倍止损距离", min: 1, max: 5, step: 0.5, value: 1, show: (v) => `${v} 倍` },
      ],
      draw: ({ a, r, s, g }) => {
        const z = positionSize(a, r, 100, 100 * (1 - s), g);
        const share = z.notional / a;
        return {
          says: share > 1 ? `止损太近：要买账户 ${pct(share, 0)} 的金额，得借钱。先把止损放远，或者少亏一点。`
            : g > 1 ? `计划亏 $${num(z.risk)}，跳空后亏 $${num(z.gapLoss)}。止损单保证卖出，不保证价格。`
              : `能亏的钱 $${num(z.risk)} ÷ 每股会亏的 $${num(100 * s, 2)} = ${num(z.units, 1)} 股。试试把止损放近，看买入金额怎么变。`,
          tiles: [["买多少股", num(z.units, 1)], ["要花多少钱", `$${num(z.notional)}（${pct(share, 0)}）`], ["实际亏损", `$${num(z.gapLoss)}（${pct(z.gapLoss / a, 2)}）`]],
        };
      },
    }),

    luck: (node) => lab(node, {
      title: "20 个人用同一套规则，结果差多少？（模拟）",
      controls: [
        { key: "w", label: "真实胜率", min: 0.3, max: 0.7, step: 0.01, value: 0.5, show: (v) => pct(v, 0) },
        { key: "b", label: "赢一次赚", min: 0.5, max: 3, step: 0.1, value: 1, show: (v) => `${v.toFixed(1)}R` },
        { key: "n", label: "每人做几笔", min: 10, max: 400, step: 10, value: 30, show: (v) => `${v} 笔` },
        { key: "seed", value: 1, button: "换 20 个人" },
      ],
      draw: ({ w, b, n, seed }, width) => {
        const e = expectancy(w, b, 1);
        const people = simulate(w, b, n, 20, seed).sort((p, q) => p - q);
        const up = people.filter((v) => v > 0).length;
        const [lo, hi] = winRateRange(Math.round(w * n), n);
        const W = width, H = 190, L = 20, R = 20, mid = 160, span = Math.max(1, ...people.map(Math.abs));
        const px = (v) => L + ((v + span) / (2 * span)) * (W - L - R);
        const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "20 个人各自的平均每笔 R，模拟" });
        s.append(svg("line", { x1: L, x2: W - R, y1: mid, y2: mid, class: "axis" }), svg("line", { x1: px(e), x2: px(e), y1: 22, y2: mid + 6, class: "ref" }),
          svg("text", { x: Math.min(W - 90, Math.max(90, px(e))), y: 14, "text-anchor": "middle", class: "name" }, `规则真实的平均 ${signed(e)}R`));
        [-span, 0, span].forEach((v) => s.append(svg("text", { x: px(v), y: H - 6, "text-anchor": v < 0 ? "start" : v > 0 ? "end" : "middle" }, v ? `${signed(v, 1)}R` : "0")));
        // 靠得近的点往上摞，保证 20 个点都看得见
        const placed = [];
        people.forEach((v) => {
          const x = px(v), row = placed.filter((p) => Math.abs(p - x) < 10).length;
          placed.push(x);
          s.append(svg("circle", { cx: x, cy: mid - 8 - row * 10, r: 4.5, class: "dot s1" }));
        });
        return {
          says: `规则真实的平均是每笔 ${signed(e)}R。做 ${n} 笔后，20 个人里有 ${up} 个人是赚的，成绩从 ${signed(people[0])}R 到 ${signed(people[19])}R。规则完全一样。`,
          tiles: [["赚钱的人", `${up} / 20`], [`${n} 笔里赢 ${Math.round(w * n)} 笔，真实胜率可能在`, `${pct(lo, 0)} – ${pct(hi, 0)}`]],
          chart: s,
        };
      },
    }),
  };

  /** 首页：先选一个答案，再打开实验 */
  function guessFirst(node, open) {
    const row = html("div", "lab-guess");
    node.dataset.guess.split("|").forEach((text) => {
      const b = html("button", "md-button", text);
      b.type = "button";
      b.addEventListener("click", () => {
        open();
        node.prepend(html("p", "", `你猜的是「${text}」。${node.dataset.reveal}`));
      });
      row.append(b);
    });
    node.replaceChildren(row);
  }

  function start() {
    document.querySelectorAll("[data-lab]").forEach((n) => {
      const open = () => LABS[n.dataset.lab](n);
      if (n.dataset.guess) guessFirst(n, open); else open();
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
