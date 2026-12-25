// fix/wording-and-step0: text-only wording fixes from docs/diagram-audit.md 4.3 (IDs kept with idq), and step 0 of the
// diagram engine: the stem-and-leaf plot and frequency table drawn as real HTML tables through the fig hook.
// Usage: node wording-step0.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); console.log((c ? "PASS " : "FAIL ") + m); };

function boot() {
  const raw = {}, store = {};
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", disabled: false, className: "",
    classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    body: { appendChild() {} } };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  const api = "{CHAPTERS,QBYID,hashId,isCorrect,isProof,buildQuestions,buildSummary,renderFig,checkAnswer,set cq(v){currentQuestions=v}}";
  const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", code + ";return " + api + ";")(
    document, localStorage, undefined, { scrollTo() {}, isSecureContext: false }, {}, { log() {}, warn() {}, error() {} });
  return { app, els: new Proxy(raw, { get: (t, k) => el(k) }) };
}
const { app, els } = boot();
const nums = s => (s.match(/\d+(?:\.\d+)?/g) || []).sort();

// ---- 1. Wording fixes: [id, old text, new text, stored answer, right replies, wrong replies]
const W = [
  ["2-172168c", "Find the missing leg when c = 13 and b = 5.",
   "A right-angled triangle has sides a, b and c, where c is the hypotenuse. If c = 13 and b = 5, find a.", "12", ["12", "a = 12"], ["13", "√194", "8"]],
  ["13-08t90n5", "Two points A and B are 100 m apart on level ground. Angles of elevation of a tower top T are 30° from A and 45° from B. Find the tower height (correct to 1 d.p.).",
   "Points A and B are 100 m apart on level ground, in line with the base of a tower and on the same side of it, with B nearer the tower. The angles of elevation of the top of the tower are 30° from A and 45° from B. Find the height of the tower (correct to 1 d.p.).",
   "136.6", ["136.6", "136.6 m"], ["136.60", "137", "36.6", "86.6"]],
  ["9-179ijhq", "A straight ramp rises 1.5 m over a horizontal distance of 6 m. A vertical support stands 2 m (horizontally) from the bottom of the ramp. How tall is the support?",
   "A straight ramp rises 1.5 m over a horizontal distance of 6 m. A vertical support stands under the ramp, 2 m (horizontally) from the bottom end of the ramp. How tall is the support?",
   "0.5", ["0.5", "1/2", "0.5 m"], ["1", "1.5", "0.25"]],
  ["16-08vbeb3", "Composite shape: rectangle 12×5 cm with a semicircle (diameter 5 cm) on one short end. Total area to 1 d.p.",
   "A shape is made from a 12 cm × 5 cm rectangle with a semicircle on one 5 cm end (the semicircle's diameter is 5 cm). Find the total area of the shape, correct to 1 d.p.",
   "69.8", ["69.8", "69.8 cm²"], ["69.82", "79.6", "60", "70"]],
  ["7-0jq676x", "Prove that the diagonals of a rectangle are equal (outline the proof).",
   "In rectangle ABCD, prove that the diagonals AC and BD are equal (outline the proof).", "proved", [], []],
  ["7-1awk89c", "Prove that the opposite angles of a parallelogram are equal (outline the proof).",
   "ABCD is a parallelogram. Prove that its opposite angles are equal, that is ∠B = ∠D and ∠A = ∠C (outline the proof).", "proved", [], []],
  ["7-1nvn0aq", "Prove that the diagonals of a rhombus are perpendicular (outline the proof).",
   "The diagonals of rhombus ABCD meet at M. Prove that the diagonals are perpendicular (outline the proof).", "proved", [], []],
];
for (const [id, oldQ, newQ, a, right, wrong] of W) {
  const q = app.QBYID.get(id);
  ok(q && q.q === newQ, `${id}: new wording in place`);
  if (!q) continue;
  ok(q.idq === oldQ && q.id === q.ch + "-" + app.hashId(q.ch + "|" + oldQ), `${id}: ID unchanged (hashed from the original text)`);
  ok(![`{s:"${q.s}",q:"${oldQ}"`, `"q":"${oldQ}"`, `,q:"${oldQ}"`].some(t => h.includes(t)), `${id}: old wording no longer used as question text (kept only as idq)`);
  ok(q.a === a, `${id}: stored answer unchanged (${a})`);
  ok(JSON.stringify(nums(newQ)) === JSON.stringify(nums(oldQ)) || id === "16-08vbeb3", `${id}: every number kept`);
  if (app.isProof(q)) {
    const letters = new Set((q.h.match(/[A-D]|(?<=\b)M(?=\b)/g) || []).filter(L => /[ABCDM]/.test(L)));
    ok([...letters].every(L => new RegExp(`\\b[A-Z]*${L}[A-Z]*\\b`).test(q.q)), `${id}: every point the model proof uses (${[...letters].join("")}) is named in the question`);
  } else {
    ok(right.every(x => app.isCorrect(x, q)), `${id}: right replies pass (${right.join(", ")})`);
    ok(wrong.every(x => !app.isCorrect(x, q)), `${id}: wrong replies fail (${wrong.join(", ")})`);
  }
}
// 16-08vbeb3 changed "12×5 … (diameter 5 cm)" to "12 cm × 5 cm … one 5 cm end (diameter is 5 cm)": same numbers, one 5 more
ok(nums(app.QBYID.get("16-08vbeb3").q).filter(n => n !== "5").join() === "1,12" && /12 cm × 5 cm/.test(app.QBYID.get("16-08vbeb3").q), "16-08vbeb3: 12, 5 and 1 d.p. kept");
ok(app.CHAPTERS.flatMap(c => c.questionPool).filter(q => q.idq).length === 17, "17 reworded questions carry idq (7 wording fixes + 2 step-0 questions + 7 step-2 rewordings + 1 step-4 rewording, 2-17akyuh)");

// ---- 2. Step 0 figures in questions
const median = v => { const s = [...v].sort((x, y) => x - y), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
const slValues = f => f.rows.flatMap(([st, lv]) => lv.split(/\s+/).map(l => Number(st + l)));
const sl = app.QBYID.get("19-0kbir1d"), ft = app.QBYID.get("19-1g6lstg");
ok(sl && sl.q === "Find the median of the 6 values in the stem-and-leaf plot." && sl.fig && sl.fig.t === "stemleaf", "19-0kbir1d: reworded and has a stem-and-leaf fig");
ok(ft && ft.q === "Find the mean of the 10 values in the frequency table." && ft.fig && ft.fig.t === "freqtable", "19-1g6lstg: reworded and has a frequency-table fig");
ok(sl.id === "19-0kbir1d" && ft.id === "19-1g6lstg", "both keep their IDs");
const v = slValues(sl.fig);
ok(v.length === 6 && String(median(v)) === sl.a, `stem-and-leaf data: 6 values, median ${median(v)} = stored answer ${sl.a}`);
const n = ft.fig.rows.reduce((s, r) => s + r[1], 0), mean = ft.fig.rows.reduce((s, r) => s + r[0] * r[1], 0) / n;
ok(n === 10 && String(mean) === ft.a, `frequency table: 10 values, mean ${mean} = stored answer ${ft.a}`);
ok(["17.5"].every(x => app.isCorrect(x, sl)) && ["15", "20", "17", "16"].every(x => !app.isCorrect(x, sl)), "19-0kbir1d: 17.5 right; 15, 20, 17, 16 wrong");
ok(["1.9", "19/10"].every(x => app.isCorrect(x, ft)) && ["2", "6.33", "1.8"].every(x => !app.isCorrect(x, ft)), "19-1g6lstg: 1.9 and 19/10 right; 2, 6.33, 1.8 wrong");
const slHtml = app.renderFig(sl.fig);
ok(/^<figure class="fig"><table class="fig-table fig-stemleaf"><caption>Stem-and-leaf plot<\/caption>/.test(slHtml), "stem-and-leaf renders as a <table> with a caption");
ok(/<th scope="col">Stem<\/th><th scope="col">Leaf<\/th>/.test(slHtml) && /<th scope="row">1<\/th><td>2 3 5<\/td>/.test(slHtml) && /<th scope="row">2<\/th><td>0 4 8<\/td>/.test(slHtml), "stem-and-leaf rows and headers (screen readers read them as a table)");
ok(/<figcaption>Key: 1 \| 2 = 12<\/figcaption>/.test(slHtml), "stem-and-leaf key shown");
const ftHtml = app.renderFig(ft.fig);
ok(/<caption>Frequency table<\/caption>/.test(ftHtml) && /<th scope="col">Value<\/th><th scope="col">Frequency<\/th>/.test(ftHtml) && (ftHtml.match(/<tr>/g) || []).length === 4, "frequency table: caption, 2 headers, 3 rows");
ok(app.renderFig(null) === "" && app.renderFig(undefined) === "" && app.renderFig({ t: "venn" }) === "" && app.renderFig({ t: "solid", kind: "octahedron" }) === "" && app.renderFig({ t: "comp", kind: "star" }) === "", "no fig, a data figure without its data (venn with no sets, Phase 2b-1), or an unknown solid or composite kind, draws nothing");
ok(!/<script|<b>/.test(app.renderFig({ t: "freqtable", head: ["<b>x</b>"], rows: [["<script>", 1]] })), "fig labels are escaped");
const withFig = app.CHAPTERS.flatMap(c => c.questionPool).filter(q => q.fig && /^(stemleaf|freqtable)$/.test(q.fig.t));
// feature/y9-additions: six more table figures, the two tax tables (Ch 3), the puzzle-time table (3 questions) and the back-to-back stem-and-leaf table (Ch 19)
const Y9T = ["3-1rir0i4", "3-1ovizuy", "19-06yvb5g", "19-14adq4h", "19-0f9nzgf", "19-0a3m8yr"];
ok(withFig.length === 8 && withFig.filter(q => !Y9T.includes(q.id)).length === 2 && Y9T.every(id => withFig.some(q => q.id === id)),
  `exactly the 2 step-0 questions and the 6 Year 9 additions have a table fig (${withFig.length}; others: ${withFig.filter(q => !Y9T.includes(q.id)).length})`);

app.cq = [sl, ft, app.QBYID.get("19-05c119p")]; app.buildQuestions();
const ph = els.tabPractice.innerHTML;
ok(ph.includes(`<div class="q-text">${sl.q}</div><figure class="fig"><table class="fig-table fig-stemleaf">`), "Practice: the stem-and-leaf table sits under the question text");
ok(ph.includes(`<div class="q-text">${ft.q}</div><figure class="fig"><table class="fig-table fig-freq">`), "Practice: the frequency table sits under the question text");
ok((ph.match(/<figure/g) || []).length === 2, "Practice: a question without a fig has no figure");
els.qi_0.value = "17.5"; app.checkAnswer(0); els.qi_1.value = "2"; app.checkAnswer(1);
ok(els.qf_0.innerHTML.startsWith("✅") && !els.qf_1.innerHTML.startsWith("✅"), "answering on a card with a figure works (right passes, wrong fails)");
const p7 = app.QBYID.get("7-0jq676x"); app.cq = [p7]; app.buildQuestions();
ok(els.tabPractice.innerHTML.includes(`<div class="q-text">${p7.q}</div><figure class="fig fig-svg"><svg`), "proof card renders the new wording, with its step-2 figure under it");

// ---- 3. Ch 19 C2 Summary card
const c19 = app.CHAPTERS.find(c => c.id === 19), card = c19.concepts[1];
ok(card.title === "Data displays" && card.figs && card.figs[0].t === "stemleaf", "Ch 19 C2 card has a stem-and-leaf fig");
ok(!card.detail.includes("Stem | Leaf"), "the plain-text stem-and-leaf is gone from the card");
app.buildSummary(c19); const sh = els.tabSummary.innerHTML;
ok(/<div class="worked"><figure class="fig"><table class="fig-table fig-stemleaf">/.test(sh) && sh.includes("9 values, so the median is the 5th value.\nMedian = 32"), "Summary: the worked example shows the table, then the median line");
ok(!sh.includes("<!--fig"), "Summary: no fig marker is left in the page");
const cv = slValues(card.figs[0]);
ok(cv.length === 9 && median(cv) === 32, `card data: 9 values, median ${median(cv)} (the text says 9 values and 32)`);
ok(/Key: 2 \| 1 = 21/.test(sh), "card key shown");
app.buildSummary(app.CHAPTERS.find(c => c.id === 6));
ok(!els.tabSummary.innerHTML.includes("<figure"), "a chapter without figs is unchanged (no figure)");

console.log(`wording and step-0 tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
