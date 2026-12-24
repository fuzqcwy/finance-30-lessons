/* 段末练习：先报信心，再判分。进度只存在这台设备的浏览器里，不上传。
   判分规则和课程一致：答错的题在 +2、+7、+21 天回来；布里尔分数越低越好，一直写 50% 得 0.25。 */
(function (root) {
  "use strict";

  const INTERVALS = [2, 7, 21];
  const CONFIDENCE = [50, 60, 70, 80, 90];
  const KEY = "finance30.v1";

  // ---------- 纯函数（tests/test_web_js.py 会用 node 调用） ----------
  function grade(q, value) {
    if (q.type === "choice") {
      const o = q.options[value];
      return { ok: !!o.ok, why: o.ok ? "" : o.why };
    }
    if (Math.abs(value - q.answer) <= q.tolerance + 1e-9) return { ok: true, why: "" };
    const trap = (q.traps || []).find((t) => Math.abs(t.value - value) <= Math.min(q.tolerance, Math.abs(t.value) * 0.02 + 0.005));
    return { ok: false, why: trap ? trap.why : "" };
  }

  function parseNumber(text) {
    const s = String(text).replace(/[,，\s$%]/g, "").replace(/[−–—－]/g, "-").replace(/。/g, ".");
    return /^-?(\d+\.?\d*|\.\d+)$/.test(s) ? Number(s) : null;
  }

  function addDays(day, n) {
    const [y, m, d] = day.split("-").map(Number);
    return new Date(Date.UTC(y, m - 1, d + n)).toISOString().slice(0, 10);
  }

  /** 答完之后，这道题什么时候回来。prev 为空表示不在复习清单里；返回 null 表示不用再复习。 */
  function schedule(prev, ok, today) {
    if (!ok) return { stage: 0, base: today, date: addDays(today, INTERVALS[0]) };
    if (!prev) return null;
    if (today < prev.date) return prev; // 还没到期，提前做对不算
    const stage = prev.stage + 1;
    if (stage >= INTERVALS.length) return null;
    const planned = addDays(prev.base, INTERVALS[stage]);
    return { stage, base: prev.base, date: planned > today ? planned : addDays(today, 1) };
  }

  function brier(answers) {
    if (!answers.length) return null;
    return answers.reduce((s, a) => s + (a.conf / 100 - (a.ok ? 1 : 0)) ** 2, 0) / answers.length;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { grade, parseNumber, addDays, schedule, brier };
    return;
  }

  // ---------- 存取 ----------
  const base = new URL(".", document.currentScript.src).href;
  const cache = {};
  let memory = { first: {}, last: {}, due: {} };

  function load() {
    try {
      const saved = JSON.parse(localStorage.getItem(KEY));
      if (saved && saved.first && saved.last && saved.due) memory = saved;
    } catch (e) { /* 无痕模式或记录损坏：这次只存在内存里 */ }
    return memory;
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(memory)); } catch (e) { /* 存不了就只在本页有效 */ }
  }
  function today() {
    const d = new Date();
    return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  }
  function quiz(day) {
    const d = day.toLowerCase();
    cache[d] = cache[d] || fetch(`${base}quizzes/${d}.json`).then((r) => {
      if (!r.ok) throw new Error(`题目没有加载出来（${r.status}）`);
      return r.json();
    });
    return cache[d];
  }

  function el(tag, props, ...kids) {
    const n = Object.assign(document.createElement(tag), props || {});
    kids.flat().forEach((k) => n.append(k));
    return n;
  }

  // ---------- 一道题 ----------
  function card(set, q, index, done) {
    const box = el("fieldset", { className: "q" });
    const state = { value: null, conf: null };
    const submit = el("button", { type: "button", className: "md-button md-button--primary", textContent: "交答案", disabled: true });
    const result = el("div", { className: "q-result" });
    result.setAttribute("aria-live", "polite");
    const ready = () => { submit.disabled = state.value === null || state.conf === null; };

    box.append(el("legend", {}, `${index}. ${q.q}`));
    let input;
    if (q.type === "choice") {
      input = el("div", { className: "q-options" }, q.options.map((o, i) => {
        const radio = el("input", { type: "radio", name: `v-${q.id}` });
        radio.addEventListener("change", () => { state.value = i; ready(); });
        return el("label", {}, radio, el("span", { textContent: o.text }));
      }));
    } else {
      const field = el("input", { type: "text", inputMode: "text", autocomplete: "off", placeholder: "填数字" });
      field.setAttribute("aria-label", `答案${q.unit === "（无单位）" ? "" : "，单位 " + q.unit}`);
      field.addEventListener("input", () => { state.value = parseNumber(field.value); ready(); });
      input = el("div", { className: "q-number" }, field, el("span", { textContent: q.unit === "（无单位）" ? "" : q.unit }));
    }
    const conf = el("div", { className: "q-conf", role: "group" }, el("span", { textContent: "你有多大把握？" }), CONFIDENCE.map((c) => {
      const b = el("button", { type: "button", textContent: `${c}%` });
      b.setAttribute("aria-pressed", "false");
      b.addEventListener("click", () => {
        state.conf = c;
        conf.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        ready();
      });
      return b;
    }));

    function show(value, confidence) {
      const r = grade(q, value);
      box.classList.add("q-done", r.ok ? "q-ok" : "q-bad");
      box.querySelectorAll("input, .q-conf button").forEach((x) => { x.disabled = true; });
      submit.remove();
      const right = q.type === "choice" ? q.options.find((o) => o.ok).text : `${q.answer.toLocaleString("en-US", { maximumFractionDigits: 4 })}${q.unit === "（无单位）" ? "" : " " + q.unit}`;
      result.replaceChildren(
        el("p", {}, el("strong", { textContent: r.ok ? "✓ 对了" : "✗ 不对" }), ` · 你报了 ${confidence}% 的把握`),
        ...(r.ok ? [] : [el("p", {}, `正确答案：${right}`)]),
        ...(r.why ? [el("p", {}, r.why)] : []),
        el("p", {}, q.explain),
        el("p", {}, el("a", { href: `${base}../${set.lesson.replace(/\.md$/, "/")}#${q.anchor}`, textContent: `回看 ${set.day} ${q.anchor.toUpperCase()}` })),
      );
      return r;
    }

    submit.addEventListener("click", () => {
      const r = show(state.value, state.conf);
      const m = load();
      const a = { ok: r.ok, conf: state.conf, value: state.value, at: today() };
      if (!m.first[q.id]) m.first[q.id] = a;
      m.last[q.id] = a;
      const next = schedule(m.due[q.id], r.ok, today());
      if (next) m.due[q.id] = next; else delete m.due[q.id];
      save();
      if (done) done(r);
    });
    box.append(input, conf, submit, result);
    box.restore = (a) => {
      if (q.type === "choice") input.querySelectorAll("input")[a.value].checked = true;
      else input.querySelector("input").value = a.value;
      show(a.value, a.conf);
    };
    return box;
  }

  // ---------- 段末的一组题 ----------
  async function renderSession(node) {
    const set = await quiz(node.dataset.quiz);
    const items = set.questions.filter((q) => q.session === Number(node.dataset.session));
    const summary = el("p", { className: "q-summary" });
    const again = el("button", { type: "button", className: "md-button", textContent: "重做这几题" });

    function refresh() {
      const last = items.map((q) => load().last[q.id]).filter(Boolean);
      const wrong = last.filter((a) => !a.ok).length;
      again.hidden = !last.length;
      if (!last.length) summary.textContent = `${items.length} 道题。先选答案，再报把握，最后交。`;
      else if (last.length < items.length) summary.textContent = `做了 ${last.length} / ${items.length}。`;
      else summary.textContent = `对了 ${last.length - wrong} / ${items.length}。${wrong ? `错的 ${wrong} 题两天后会出现在「复习清单」。` : "全对，不用复习。"}`;
    }
    function draw(restore) {
      node.replaceChildren(summary, ...items.map((q, i) => {
        const c = card(set, q, i + 1, refresh);
        const a = restore && load().last[q.id];
        if (a) c.restore(a);
        return c;
      }), again);
      refresh();
    }
    again.addEventListener("click", () => { draw(false); node.scrollIntoView({ behavior: "smooth" }); });
    draw(true);
  }

  function renderStatus(node) {
    const prefix = `${node.dataset.quizStatus.toLowerCase()}-${node.dataset.session}-`;
    const got = Object.entries(load().last).filter(([id]) => id.startsWith(prefix));
    const ok = got.filter(([, a]) => a.ok).length;
    node.textContent = got.length ? got.length < 6 ? `做题：做了 ${got.length} / 6` : `做题：做完了，对 ${ok} / 6` : "做题：还没开始";
  }

  // ---------- 复习清单 ----------
  async function renderReview(node) {
    const m = load();
    const now = today();
    const ids = Object.keys(m.due);
    const due = ids.filter((id) => m.due[id].date <= now).sort((a, b) => (m.last[b] || {}).conf - (m.last[a] || {}).conf);
    const later = ids.filter((id) => m.due[id].date > now).sort((a, b) => (m.due[a].date < m.due[b].date ? -1 : 1));
    const parts = [];
    const first = Object.values(m.first);

    parts.push(el("h2", { textContent: "今天该复习的" }));
    if (!due.length) parts.push(el("p", { textContent: first.length ? "今天没有到期的题。" : "还没有做题记录。先去核心路线做第 1 次。" }));
    for (let i = 0; i < due.length; i += 1) {
      const set = await quiz(due[i].slice(0, 3));
      const q = set.questions.find((x) => x.id === due[i]);
      if (q) parts.push(card(set, q, i + 1));
    }
    if (later.length) {
      parts.push(el("h2", { textContent: "以后要复习的" }), el("ul", {}, later.map((id) =>
        el("li", { textContent: `${m.due[id].date} · ${id.slice(0, 3).toUpperCase()} 第 ${id.split("-")[1]} 段，第 ${id.split("-")[2]} 题` }))));
    }
    if (first.length) {
      const said = first.reduce((s, a) => s + a.conf, 0) / first.length;
      const got = (100 * first.filter((a) => a.ok).length) / first.length;
      const gap = said - got;
      const verdict = first.length < 20 ? "题还太少，先别下结论。"
        : gap > 10 ? "你写得偏满，下次把握往下收一点。" : gap < -10 ? "你比自己以为的懂得多。" : "把握和结果差不多。";
      parts.push(el("h2", { textContent: "你的把握准不准" }), el("table", {},
        el("tbody", {}, [["第一次作答", `${first.length} 题`], ["平均把握", `${said.toFixed(0)}%`], ["实际答对", `${got.toFixed(0)}%`],
          ["布里尔分数", `${brier(first).toFixed(3)}（越低越好，一直写 50% 是 0.250）`]].map(([a, b]) =>
          el("tr", {}, el("td", { textContent: a }), el("td", { textContent: b }))))), el("p", { textContent: verdict }));
      const clear = el("button", { type: "button", className: "md-button", textContent: "清空这台设备上的记录" });
      clear.addEventListener("click", () => {
        if (!window.confirm("清空后不能恢复。确定吗？")) return;
        memory = { first: {}, last: {}, due: {} };
        save();
        renderReview(node);
      });
      parts.push(el("p", {}, clear));
    }
    node.replaceChildren(...parts);
  }

  function start() {
    load();
    const guard = (fn) => (n) => Promise.resolve(fn(n)).catch((e) => { n.textContent = `${e.message}。刷新一下，或到 GitHub 仓库的 quizzes 目录看题。`; });
    document.querySelectorAll(".quiz[data-quiz]").forEach(guard(renderSession));
    document.querySelectorAll("[data-quiz-status]").forEach(guard(renderStatus));
    document.querySelectorAll("[data-review]").forEach(guard(renderReview));
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})(this);
