// Stage 4 course bank (Phase 1a: the 10 Year 7 units) as the app sees it: content/s4.js loaded through
// registerCourseContent. Counts, IDs (unique, "s4-", no Year 9 ID, equal to the review list), every answer and alt
// accepted, cross-check collisions within each unit and level = 0, hints, strategy tags, Summary cards, the practice set
// (6 L1 + 5 L2 + 4 L3, "Level 1/2/3"), and every figure as drawn: labels from the question, the answer never shown,
// alt text, inside the viewBox, to scale. Deliberate faults: a wrong answer, a missing hint, a wrong level count.
// The sympy side (every answer and alt recomputed, the version, the generated files) is tests/sympy_s4_bank.py.
// Usage: node s4-bank.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..");
const h = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
let pass = 0, fail = 0;
const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${pass}/${pass + fail}`); process.exit(fail ? 1 : 0); };
if (!/\{id:'s4',[^\n]*ready:true/.test(code)) { ok(true, "this index.html does not offer the s4 course yet (main before Phase 1a): nothing to check"); done(); }

const raw = {}, store = {};
const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
  createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
  head: { appendChild() {} }, body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", code +
  ";return {COURSES,courseById,registerCourseContent,useCourse,levelLabel,pickQuestions,isCorrect,normalise,singleNumber,renderFig,figAlt,figLayout,get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},Y9_QBYID};")(
  document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });

const C = app.courseById("s4");
ok(C && C.ready === true && C.title === "Years 7–8 Review" && C.short === "Years 7–8" && C.file === "content/s4.js", "registry: s4 is ready, \"Years 7–8 Review\" (short \"Years 7–8\"), from content/s4.js");
new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, "content", "s4.js"), "utf8"))(app.registerCourseContent);
app.useCourse(C);
const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
const STRAT = ["Working backwards", "Bar model", "List systematically", "Spot the structure", "Draw a diagram", "Guess and check", "Convert units first",
  "Count in layers / Visualise", "Count the opposite", "Write an equation", "Use a formula", "Use the complement", "Number line", "Work step by step", "Use a rate or ratio", "Split into parts"];
const TITLES = ["Integers", "Fractions and decimals", "Percentages", "Algebraic expressions", "Equations", "Primes, roots and indices", "Perimeter", "Area", "Angle relationships", "Data and graphs"];
const OUT = ["MA4-INT-C-01", "MA4-FRC-C-01", "MA4-FRC-C-01", "MA4-ALG-C-01", "MA4-EQU-C-01", "MA4-IND-C-01", "MA4-LEN-C-01", "MA4-ARE-C-01", "MA4-ANG-C-01", "MA4-DAT-C-01"];

// ---- checks as functions of the bank, so the deliberate faults can run them on a changed copy
const countsOk = units => units.length === 10 && units.every(u => ["L1", "L2", "L3"].every((l, i) => u.questionPool.filter(q => q.s === l).length === [8, 8, 6][i])) && units.flatMap(u => u.questionPool).length === 220;
const hintsOk = qs => qs.every(q => typeof q.h === "string" && q.h.trim().length > 0);
const acceptsOwn = q => [q.a, ...(q.alts || [])].every(z => app.isCorrect(z, q));
function collisions(units) {
  const out = [];
  for (const u of units) for (const l of ["L1", "L2", "L3"]) { const g = u.questionPool.filter(q => q.s === l);
    for (const q of g) for (const o of g) { if (q === o || !app.isCorrect(o.a, q)) continue;
      const same = [q.a, ...(q.alts || [])].some(z => app.normalise(z) === app.normalise(o.a) || (app.singleNumber(z) !== null && app.singleNumber(z) === app.singleNumber(o.a)));
      if (!same) out.push(`${u.num} ${l}: ${o.id} "${o.a}" accepted for ${q.id} "${q.a}"`); } }
  return out;
}

ok(countsOk(U), `counts: 10 units × (8 L1 + 8 L2 + 6 L3) = 220 questions (${Q.length})`);
ok(U.map(u => u.title).join() === TITLES.join() && U.map(u => u.outcome).join() === OUT.join() && U.every(u => u.year === 7) && U.map(u => u.id).join() === "1,2,3,4,5,6,7,8,9,10",
  "units: the 10 Year 7 units in order, with their outcomes, every unit year 7");
const ids = Q.map(q => q.id), y9snap = JSON.parse(fs.readFileSync(path.join(__dirname, "ids-y9.json"), "utf8")).ids.map(x => x.id);
ok(new Set(ids).size === 220 && ids.every(i => /^s4-[0-9a-z]{7}$/.test(i)), "IDs: 220 unique, each \"s4-\" + 7 characters");
ok(!ids.some(i => app.Y9_QBYID.has(i) || y9snap.includes(i)), "IDs: none is a Year 9 ID (the app's Year 9 questions and tests/ids-y9.json)");
const docIds = (fs.readFileSync(path.join(ROOT, "docs", "s4-questions-review.md"), "utf8").match(/`s4-[0-9a-z]{7}`/g) || []).map(s => s.slice(1, -1));
ok(docIds.length === 220 && docIds.join() === ids.join(), "IDs: the app's IDs equal the review list's (docs/s4-questions-review.md), in order");
const notAcc = Q.filter(q => !acceptsOwn(q));
ok(!notAcc.length, `marking: every answer and alt is accepted (${notAcc.map(q => q.id).slice(0, 4).join(", ")})`);
const col = collisions(U);
ok(!col.length, `cross-check: collisions within each unit and level = 0${col.length ? " — " + col.slice(0, 3).join("; ") : ""}`);
ok(hintsOk(Q), "every question has a hint");
ok(Q.every(q => q.s === "L1" ? !q.strategy : STRAT.includes(q.strategy)), "strategy tags: every L2 and L3 question has one of the 16; L1 has none");
ok(U.every(u => u.concepts.length >= 3 && u.concepts.length <= 4 && u.concepts.every(c => c.icon && c.title && c.summary && /<p>/.test(c.detail) && /class="worked"/.test(c.detail) && /class="tip">[^<]{10,}/.test(c.detail) && !/Common mistake/.test(c.detail))),
  "Summary cards: 3 or 4 per unit, each with the idea, a worked example and a common mistake (the .tip style adds its label)");
ok(!/NESA|ICE-EM|textbook/i.test(fs.readFileSync(path.join(ROOT, "content", "s4.js"), "utf8")), "content/s4.js names no syllabus document or textbook");

// ---- the practice set
const set = app.pickQuestions(U[0].questionPool);
ok(set.map(q => q.s).join() === "L1,L1,L1,L1,L1,L1,L2,L2,L2,L2,L2,L3,L3,L3,L3" && U.every(u => app.pickQuestions(u.questionPool).length === 15),
  "practice set: 6 L1 + 5 L2 + 4 L3 in that order, in every unit");
ok(app.levelLabel("L1") === "Level 1" && app.levelLabel("L2") === "Level 2" && app.levelLabel("L3") === "Level 3", "level labels: Level 1, Level 2, Level 3");

// ---- figures, as the app draws them
const plain = s => String(s).replace(/<[^>]+>/g, " ").replace(/&[a-z]+;/g, " ");
const squash = s => plain(s).replace(/\s+/g, "");
const unesc = s => s.replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const svgTexts = html => [...html.matchAll(/<text[^>]*>([^<]*)<\/text>/g)].map(m => unesc(m[1]));
const numsIn = s => (String(s).replace(/(\d) (\d{3})/g, "$1$2").match(/\d+(?:\.\d+)?/g) || []).map(Number);
const labelsOf = f => { const ls = []; for (const o of [f.sides, f.angs]) for (const k in o || {}) if (o[k].l) ls.push(String(o[k].l));
  (f.parts || []).forEach(p => ls.push(String(p.l))); if (f.height && f.height.l) ls.push(String(f.height.l)); return ls; };
const figQs = Q.filter(q => q.fig), svgQs = figQs.filter(q => !["stemleaf", "freqtable"].includes(q.fig.t));
const TYPES = ["quad", "tri", "angles", "stemleaf", "freqtable"];
ok(figQs.length >= 20 && figQs.every(q => TYPES.includes(q.fig.t) && (q.fig.need === "R" || q.fig.need === "H")), `figures: ${figQs.length} questions, only existing types (quad, tri, angles, stemleaf, freqtable), each R or H`);
ok(svgQs.every(q => q.fig.need === "H") && figQs.filter(q => q.fig.need === "R").every(q => ["stemleaf", "freqtable"].includes(q.fig.t)), "figures: every drawn shape is HELPFUL (the words give every number); only data tables are REQUIRED");
let lab = 0, hid = 0, alt = 0, inside = 0, scale = 0;
const D = Math.PI / 180, dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const angAt = (P, k) => { const v = P[k[1]], a = P[k[0]], b = P[k[2]], u = { x: a.x - v.x, y: a.y - v.y }, w = { x: b.x - v.x, y: b.y - v.y };
  return Math.acos((u.x * w.x + u.y * w.y) / Math.hypot(u.x, u.y) / Math.hypot(w.x, w.y)) / D; };
for (const q of figQs) {
  const html = app.renderFig(q.fig), labs = labelsOf(q.fig), texts = svgTexts(html).filter(t => t !== "Not to scale");
  const tableText = /<table/.test(html) ? plain(html) : "";
  const missing = labs.filter(l => l !== "?" && !squash(q.q).includes(l.replace(/\s+/g, ""))), stray = texts.filter(t => !labs.includes(t));
  if (!missing.length && !stray.length) lab++; else ok(false, `${q.id}: labels not in the question: ${missing.join(" | ")}; texts that are not labels: ${stray.join(" | ")}`);
  const a = app.figAlt(q.fig) || "", ans = numsIn(q.a).filter(v => !numsIn(q.q).includes(v));
  const shown = texts.concat(a, tableText).flatMap(numsIn);
  if (!ans.some(v => shown.includes(v))) hid++; else ok(false, `${q.id}: the answer ${q.a} shows in the figure, its table or its alt text`);
  if (tableText) { alt++; inside++; scale++; continue; }
  const aria = (html.match(/aria-label="([^"]*)"/) || [])[1], title = (html.match(/<title>([^<]*)<\/title>/) || [])[1];
  if (aria && aria === title && /role="img"/.test(html) && unesc(aria) === a && labs.filter(l => l !== "?").every(l => a.includes(l))) alt++;
  else ok(false, `${q.id}: alt text missing or does not name every label (${aria})`);
  const [x0, y0, w, hh] = (html.match(/viewBox="([^"]+)"/) || [, ""])[1].split(" ").map(Number), outside = [];
  for (const m of html.matchAll(/(x1|x2|y1|y2|points)="([^"]+)"/g)) m[2].split(/[ ,]/).map(Number).forEach((v, i) => {
    const isX = m[1][0] === "x" || (m[1] === "points" && i % 2 === 0); if (isX ? v < x0 - 0.5 || v > x0 + w + 0.5 : v < y0 - 0.5 || v > y0 + hh + 0.5) outside.push(v); });
  if ([x0, y0, w, hh].every(Number.isFinite) && !/NaN|undefined|Infinity/.test(html) && !outside.length) inside++; else ok(false, `${q.id}: outside the viewBox or bad numbers (${outside.slice(0, 3)})`);
  const P = app.figLayout(q.fig).P, note = html.includes(">Not to scale<");
  const ratios = Object.entries(q.fig.sides || {}).filter(([, s]) => s.v != null).map(([k, s]) => dist(P[k[0]], P[k[1]]) / s.v);
  if (q.fig.height && q.fig.height.v) ratios.push(dist(P[q.fig.height.from], P[q.fig.height.foot]) / q.fig.height.v);
  const lensOk = ratios.every(r => Math.abs(r / ratios[0] - 1) < 0.015), angsOk = Object.entries(q.fig.angs || {}).filter(([k, x]) => x.v != null && k.length === 3).every(([k, x]) => Math.abs(angAt(P, k) - x.v) < 1);
  const expr = labs.some(l => /[a-z]/.test(l.replace(/\b(cm|mm|m)\b/g, "")) && l !== "?");
  if (note ? expr : lensOk && angsOk) scale++; else ok(false, `${q.id}: not to scale (lengths ${ratios.map(r => r.toFixed(3))}, angles ${angsOk}, note ${note})`);
}
const n = figQs.length;
ok(lab === n, `figures: every label is copied from its question, and every SVG text is a label (${lab}/${n})`);
ok(hid === n, `figures: the answer never shows in a figure, a table or alt text (${hid}/${n})`);
ok(alt === n, `figures: role="img" and alt text (aria-label = <title>) naming every label (${alt}/${n})`);
ok(inside === n, `figures: everything inside the viewBox, no NaN (${inside}/${n})`);
ok(scale === n, `figures: drawn to scale (lengths within 1.5%, angles within 1°), or "Not to scale" only with algebra labels (${scale}/${n})`);

// ---- deliberate faults: each must make its check fail
const copy = () => JSON.parse(JSON.stringify(U));
let F = copy(); F[0].questionPool[2].a = String(Number(F[0].questionPool[2].a) + 1); F[0].questionPool[2].alts = [];
const wrongCaught = !app.isCorrect(U[0].questionPool[2].a, F[0].questionPool[2]);
ok(wrongCaught, "deliberate fault (a wrong answer): the true answer is marked wrong against the changed answer");
F = copy(); F[3].questionPool[9].h = "";
ok(!hintsOk(F.flatMap(u => u.questionPool)), "deliberate fault (a missing hint): caught");
F = copy(); F[5].questionPool.splice(0, 1);
ok(!countsOk(F), "deliberate fault (a wrong level count): caught");
done();
