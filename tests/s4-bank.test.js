// Stage 4 course bank (Phase 1a: the 10 Year 7 units; Phase 1b: the 8 Year 8 units) as the app sees it: content/s4.js
// loaded through registerCourseContent. Counts, units and years, IDs (unique, "s4-", no Year 9 ID, equal to the review
// list, every ID unchanged from main's content/s4.js but the Phase 2c replacements the review list names old → new; for each
// replacement the old ID gone from the app, the new ID in it, and main's content/s4.js holding the old ID before the merge
// or the new one after it, never neither), every answer and alt accepted, cross-check collisions within
// each unit and level = 0, hints, strategy tags, Summary cards, the practice set (6 L1 + 5 L2 + 4 L3, "Level 1/2/3"),
// every figure as drawn (labels from the question, the answer never shown, alt text, inside the viewBox, to scale), and
// the Year 9 chapter -> s4 unit map (S4_LINK) of the study plan. Deliberate faults: a wrong answer, a missing hint, a
// wrong level count, a map entry pointing at a missing unit, an unlisted ID change, a listed old ID still in the app, a
// listed new ID missing from the app, a listed pair with neither ID in main's content/s4.js.
// main's content/s4.js is read from S4_BASE_REF if set (a commit or branch), else origin/main, else main.
// The sympy side (every answer and alt recomputed, the version, the generated files) is tests/sympy_s4_bank.py.
// Usage: [S4_BASE_REF=<ref>] node s4-bank.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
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
  ";return {COURSES,courseById,registerCourseContent,useCourse,levelLabel,pickQuestions,isCorrect,normalise,singleNumber,renderFig,figAlt,figLayout,rtSolve,solRender,compRender,hashId,S4_LINK,Y9_CHAPTERS,get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},Y9_QBYID};")(
  document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });

const C = app.courseById("s4");
ok(C && C.ready === true && C.title === "Years 7–8 Review" && C.short === "Years 7–8" && C.file === "content/s4.js", "registry: s4 is ready, \"Years 7–8 Review\" (short \"Years 7–8\"), from content/s4.js");
new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, "content", "s4.js"), "utf8"))(app.registerCourseContent);
app.useCourse(C);
const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
const STRAT = ["Working backwards", "Bar model", "List systematically", "Spot the structure", "Draw a diagram", "Guess and check", "Convert units first",
  "Count in layers / Visualise", "Count the opposite", "Write an equation", "Use a formula", "Use the complement", "Number line", "Work step by step", "Use a rate or ratio", "Split into parts"];
const TITLES = ["Integers", "Fractions and decimals", "Percentages", "Algebraic expressions", "Equations", "Primes, roots and indices", "Perimeter", "Area", "Angle relationships", "Data and graphs",
  "Pythagoras' theorem", "Circles", "Volume", "Ratios and rates", "Properties of geometrical figures", "Data analysis", "Linear relationships", "Probability"];
const OUT = ["MA4-INT-C-01", "MA4-FRC-C-01", "MA4-FRC-C-01", "MA4-ALG-C-01", "MA4-EQU-C-01", "MA4-IND-C-01", "MA4-LEN-C-01", "MA4-ARE-C-01", "MA4-ANG-C-01", "MA4-DAT-C-01",
  "MA4-PYT-C-01", "MA4-LEN-C-01, MA4-ARE-C-01", "MA4-VOL-C-01", "MA4-RAT-C-01", "MA4-GEO-C-01", "MA4-DAT-C-02", "MA4-LIN-C-01", "MA4-PRO-C-01"];
const NU = TITLES.length, NQ = NU * 22;

// ---- checks as functions of the bank, so the deliberate faults can run them on a changed copy
const countsOk = units => units.length === NU && units.every(u => ["L1", "L2", "L3"].every((l, i) => u.questionPool.filter(q => q.s === l).length === [8, 8, 6][i])) && units.flatMap(u => u.questionPool).length === NQ;
// the map: every Year 9 chapter but the review chapters (10, 20) maps to one or more s4 units that exist, titled as they are
const mapBad = (L, units) => { const y9 = app.Y9_CHAPTERS.map(c => String(c.id)).sort(), keys = Object.keys(L.map).sort(), have = new Map(units.map(u => [u.id, u.title])), out = [];
  if (keys.join() !== y9.join() || y9.includes("10") || y9.includes("20")) out.push(`chapters ${keys.join(",")} (Year 9 has ${y9.join(",")})`);
  for (const [c, us] of Object.entries(L.map)) { if (!Array.isArray(us) || !us.length) out.push(`Ch ${c}: no units`); for (const u of us || []) if (!have.has(u)) out.push(`Ch ${c} → Unit ${u}: no such unit`); else if (L.titles[u] !== have.get(u)) out.push(`Unit ${u}: title "${L.titles[u]}"`); }
  return out; };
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

ok(countsOk(U), `counts: ${NU} units × (8 L1 + 8 L2 + 6 L3) = ${NQ} questions (${Q.length})`);
ok(U.map(u => u.title).join("|") === TITLES.join("|") && U.map(u => u.outcome).join("|") === OUT.join("|") && U.map(u => u.year).join() === [...Array(10).fill(7), ...Array(8).fill(8)].join() && U.map(u => u.id).join() === TITLES.map((_, i) => i + 1).join(),
  "units: units 1-10 (Year 7) then 11-18 (Year 8) in order, with their titles, outcomes and years");
const ids = Q.map(q => q.id), y9snap = JSON.parse(fs.readFileSync(path.join(__dirname, "ids-y9.json"), "utf8")).ids.map(x => x.id);
ok(new Set(ids).size === NQ && ids.every(i => /^s4-[0-9a-z]{7}$/.test(i)), `IDs: ${NQ} unique, each "s4-" + 7 characters`);
// main's content/s4.js (Phase 1a): its Year 7 IDs must be exactly this bank's units 1-10. The ref it is read from:
// S4_BASE_REF if set (e.g. S4_BASE_REF=d6aeea8, main before PR #28), else origin/main, else main
let BASE = "";
const mainS4 = (() => { for (const ref of process.env.S4_BASE_REF ? [process.env.S4_BASE_REF] : ["origin/main", "main"]) { try { const t = execSync(`git show ${ref}:content/s4.js`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); BASE = ref; return t; } catch (e) {} } return ""; })();
let mainIds = [];
if (mainS4) new Function("registerCourseContent", mainS4)(x => { mainIds = x.units.flatMap(u => u.questionPool.map(q => "s4-" + app.hashId("s4|" + (q.idq || q.q)))); });
// Phase 2c: a question may only change its ID when the review list's "Phase 2c changes" section lists it as replaced (old → new)
const DOC = fs.readFileSync(path.join(ROOT, "docs", "s4-questions-review.md"), "utf8").split("<!-- generated by tests/sympy_s4_bank.py --write: everything below this line -->")[1] || "";
const REPL = new Map([...DOC.matchAll(/^\| `(s4-[0-9a-z]{7})` → `(s4-[0-9a-z]{7})` \|/gm)].map(m => [m[1], m[2]]));
const idMoved = (old, now) => old !== now && REPL.get(old) !== now;
const moved = mainIds.map((o, i) => [o, ids[i]]).filter(([o, n]) => idMoved(o, n));
ok(mainIds.length === NQ && !moved.length, `IDs: every ID equals main's content/s4.js (${mainIds.length} on main), but the ${REPL.size} replaced questions listed old → new in the review list${moved.length ? " — changed: " + moved.slice(0, 3).map(p => p.join(" → ")).join(", ") : ""}`);
// every listed replacement old → new: the old ID is not in the app, the new ID is, and main's content/s4.js holds the old
// ID (before the merge) or the new one (after it), never neither. Returns the problems.
const replBad = (R, appIds, base) => [...R].map(([o, n]) => appIds.includes(o) ? `old ID ${o} still in the app` : !appIds.includes(n) ? `new ID ${n} not in the app`
  : !base.includes(o) && !base.includes(n) ? `neither ${o} nor ${n} in ${BASE || "main"}'s content/s4.js` : null).filter(Boolean);
const rb = replBad(REPL, ids, mainIds), nOld = [...REPL].filter(([o]) => mainIds.includes(o)).length, nNew = [...REPL].filter(([, n]) => mainIds.includes(n)).length;
ok(REPL.size === 10 && mainIds.length === NQ && !rb.length, `IDs: every listed replacement (${REPL.size}): the old ID gone from the app, the new ID in it, and ${BASE || "main"}'s content/s4.js holds the old ID (${nOld}, before the merge) or the new one (${nNew}, after it)${rb.length ? " — " + rb.slice(0, 3).join("; ") : ""}`);
{ const [o, n] = [...REPL][0] || ["", ""];
  ok(replBad(REPL, ids.map(i => i === n ? o : i), mainIds).some(m => m.startsWith("old ID")), "deliberate fault (a listed old ID still in the app): caught");
  ok(replBad(REPL, ids.filter(i => i !== n), mainIds).some(m => m.startsWith("new ID")), "deliberate fault (a listed new ID missing from the app): caught");
  ok(replBad(REPL, ids, mainIds.filter(i => i !== o && i !== n)).some(m => m.startsWith("neither")), "deliberate fault (a listed pair with neither ID in main's content/s4.js): caught"); }
// the check itself: a changed ID that is not listed is caught
const fakeNow = ids.slice(); fakeNow[0] = "s4-zzzzzzz";
ok(mainIds.map((o, i) => [o, fakeNow[i]]).some(([o, n]) => idMoved(o, n)), "deliberate fault (an unlisted ID change): caught");
ok(!ids.some(i => app.Y9_QBYID.has(i) || y9snap.includes(i)), "IDs: none is a Year 9 ID (the app's Year 9 questions and tests/ids-y9.json)");
const docIds = ((DOC.split("\n## Questions\n")[1] || "").match(/`s4-[0-9a-z]{7}`/g) || []).map(s => s.slice(1, -1));
ok(docIds.length === NQ && docIds.join() === ids.join(), "IDs: the app's IDs equal the review list's (docs/s4-questions-review.md), in order");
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
const KEYS = ["a", "w", "d", "h", "r", "b", "c", "len", "s", "A", "T"];
const labelsOf = f => { const ls = [];
  if (["rtri", "solid", "comp"].includes(f.t)) { KEYS.forEach(k => { if (f[k] && f[k].l) ls.push(String(f[k].l)); }); return ls; }
  if (f.t === "polygon" || f.t === "rectilinear") return [...(f.sides || []), ...(f.angles || []), ...(f.diags || []).map(d => d[2])].filter(l => l != null && l !== "").map(String);
  if (f.t === "parallel") return Object.values(f.angles).map(String);
  if (f.t === "angpoint") return f.labels.filter(l => l != null && l !== "").map(String);
  if (f.t === "circle") return ["radius", "diameter", "chord", "sector", "arc"].flatMap(k => f[k] == null ? [] : [].concat(f[k])).filter(o => o.l).map(o => String(o.l));
  if (f.t === "column" || f.t === "sector") return f.cats.map(String);
  if (f.t === "twoway") return [...f.rows, ...f.cols].filter(r => r !== "Total");
  if (f.t === "venn") return f.sets.slice();
  if (["dotplot", "line", "tree"].includes(f.t)) return [];
  if (f.t === "grid") return (f.pts || []).filter(p => p.l).map(p => String(p.l));
  for (const o of [f.sides, f.angs]) for (const k in o || {}) if (o[k].l) ls.push(String(o[k].l));
  (f.parts || []).forEach(p => ls.push(String(p.l))); if (f.height && f.height.l) ls.push(String(f.height.l)); return ls; };
// Phase 2c: the Phase 2b types (docs/figures-2b.md, docs/figures-2b2.md); their drawing rules are checked in every course
// by tests/figures-2b.test.js and tests/figures-2b2.test.js, so here: R or H, labels copied, answer hidden, alt text, viewBox
const DATA2B = ["dotplot", "column", "picture", "line", "twoway", "venn"], SHAPE2B = ["sector", "tree", "numberline", "clock", "fraction", "circle", "polygon", "parallel", "angpoint", "rectilinear", "cubes", "net"];
const figQs = Q.filter(q => q.fig), svgQs = figQs.filter(q => !["stemleaf", "freqtable", ...DATA2B].includes(q.fig.t)), new2b = figQs.filter(q => DATA2B.includes(q.fig.t) || SHAPE2B.includes(q.fig.t));
const TYPES = ["quad", "tri", "angles", "stemleaf", "freqtable", "rtri", "solid", "comp", "grid", ...DATA2B, ...SHAPE2B];
ok(figQs.length >= 50 && figQs.every(q => TYPES.includes(q.fig.t) && (q.fig.need === "R" || q.fig.need === "H")), `figures: ${figQs.length} questions, only existing types (${TYPES.join(", ")}), each R or H`);
const y8 = figQs.filter(q => U.find(u => u.id === q.ch).year === 8);
ok(["rtri", "solid", "comp", "grid"].every(t => y8.some(q => q.fig.t === t)) && y8.filter(q => q.fig.t === "grid").every(q => q.fig.style === "sketch" || /\b(length|area|perimeter)\b/.test(q.q)),
  `figures: the Year 8 units use right triangles, solids, composite shapes and grids (${y8.length} figures); a numbered grid only for a length, area or perimeter, otherwise a sketch (5.9)`);
ok(svgQs.every(q => q.fig.need === "H") && figQs.filter(q => q.fig.need === "R").every(q => ["stemleaf", "freqtable", ...DATA2B].includes(q.fig.t)) && figQs.filter(q => DATA2B.includes(q.fig.t)).every(q => q.fig.need === "R"),
  "figures: every drawn shape is HELPFUL (the words give every number); data tables and data graphs (dot plots, column and line graphs, two-way tables, Venn diagrams) hold the data and are REQUIRED");
ok(["dotplot", "column", "sector", "line", "tree", "twoway", "venn", "circle", "polygon", "parallel", "angpoint", "rectilinear"].every(t => new2b.some(q => q.fig.t === t)),
  `figures (Phase 2c): ${new2b.length} questions use the Phase 2b types (dot plot, column, sector, line, tree, two-way, Venn, circle, polygon, parallel, angpoint, rectilinear)`);
let lab = 0, hid = 0, alt = 0, inside = 0, scale = 0;
const D = Math.PI / 180, dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const angAt = (P, k) => { const v = P[k[1]], a = P[k[0]], b = P[k[2]], u = { x: a.x - v.x, y: a.y - v.y }, w = { x: b.x - v.x, y: b.y - v.y };
  return Math.acos((u.x * w.x + u.y * w.y) / Math.hypot(u.x, u.y) / Math.hypot(w.x, w.y)) / D; };
for (const q of figQs) {
  const html = app.renderFig(q.fig), labs = labelsOf(q.fig), texts = svgTexts(html).filter(t => t !== "Not to scale"),
    gridOnly = q.fig.t === "grid" ? [...html.matchAll(/<text[^>]*class="([^"]*)"[^>]*>([^<]*)<\/text>/g)].filter(m => /\b(ftk|fth|fvar)\b/.test(m[1])).map(m => unesc(m[2])) : [];
  if (gridOnly.length) for (const g of gridOnly) { const i = texts.indexOf(g); if (i >= 0) texts.splice(i, 1); }  // tick numbers and the axis letters x, y, O
  const tableText = /<table/.test(html) ? plain(html) : "";
  const is2b = new2b.includes(q), lc = s => squash(s).toLowerCase();
  // a Phase 2b figure also prints its own scaffolding (tick numbers, axis titles, outcomes, "Total", point names): only its labels are checked here
  const missing = labs.filter(l => l !== "?" && !(is2b ? lc(q.q).includes(lc(l)) : squash(q.q).includes(l.replace(/\s+/g, "")))), stray = is2b ? [] : texts.filter(t => !labs.includes(t));
  if (!missing.length && !stray.length) lab++; else ok(false, `${q.id}: labels not in the question: ${missing.join(" | ")}; texts that are not labels: ${stray.join(" | ")}`);
  const a = app.figAlt(q.fig) || "", ans = numsIn(q.a).filter(v => !numsIn(q.q).includes(v));
  // tick numbers aside (CLAUDE.md, data figures): a Phase 2b data figure's scale may pass through the answer
  const shown = (is2b ? labs : texts.concat(a, tableText)).flatMap(numsIn);
  if (!ans.some(v => shown.includes(v))) hid++; else ok(false, `${q.id}: the answer ${q.a} shows in the figure, its table or its alt text`);
  if (tableText) { alt++; inside++; scale++; continue; }
  const aria = (html.match(/aria-label="([^"]*)"/) || [])[1], title = (html.match(/<title>([^<]*)<\/title>/) || [])[1];
  if (aria && aria === title && /role="img"/.test(html) && unesc(aria) === a && labs.filter(l => l !== "?").every(l => a.includes(l) || (is2b && a.toLowerCase().includes(l.toLowerCase())))) alt++;
  else ok(false, `${q.id}: alt text missing or does not name every label (${aria})`);
  const [x0, y0, w, hh] = (html.match(/viewBox="([^"]+)"/) || [, ""])[1].split(" ").map(Number), outside = [];
  for (const m of html.matchAll(/(x1|x2|y1|y2|points)="([^"]+)"/g)) m[2].split(/[ ,]/).map(Number).forEach((v, i) => {
    const isX = m[1][0] === "x" || (m[1] === "points" && i % 2 === 0); if (isX ? v < x0 - 0.5 || v > x0 + w + 0.5 : v < y0 - 0.5 || v > y0 + hh + 0.5) outside.push(v); });
  if ([x0, y0, w, hh].every(Number.isFinite) && !/NaN|undefined|Infinity/.test(html) && !outside.length) inside++; else ok(false, `${q.id}: outside the viewBox or bad numbers (${outside.slice(0, 3)})`);
  const note = html.includes(">Not to scale<"), f = q.fig;
  if (is2b) { scale++; continue; }  // to scale: tests/figures-2b.test.js and tests/figures-2b2.test.js (every course)
  if (f.t !== "quad" && f.t !== "tri" && f.t !== "angles") {  // the engines' own scale: one unit on both axes (grid), fit (rtri, solid, comp)
    let fit;
    if (f.t === "grid") fit = /data-grid="[^"]+"/.test(html) && !note;
    else if (f.t === "rtri") { const s = app.rtSolve(f), giv = [["b", s.b], ["h", s.h], ["c", Math.hypot(s.b, s.h)]].filter(([k]) => f[k] && f[k].v != null);
      fit = s.fit && giv.every(([k, v]) => Math.abs(v / f[k].v - 1) < 0.015) && !note; }
    else fit = (f.t === "solid" ? app.solRender(f, 20).fit : app.compRender(f, 20).fit) && !note;
    if (fit) scale++; else ok(false, `${q.id}: not to scale (${f.t})`);
    continue;
  }
  const P = app.figLayout(q.fig).P;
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
ok(scale === n, `figures: drawn to scale (lengths within 1.5%, angles within 1°; grids one unit on both axes; right triangles, solids and composite shapes as the engine fits them), or "Not to scale" only with algebra labels (${scale}/${n})`);

// ---- the Year 9 chapter -> s4 unit map (decision 7)
const mb = mapBad(app.S4_LINK, U);
ok(!mb.length, `map: every Year 9 chapter but 10 and 20 maps to s4 units that exist, with their titles${mb.length ? " — " + mb.slice(0, 3).join("; ") : ""}`);
ok(app.S4_LINK.map["16"].join() === "8,12,13,7" && app.S4_LINK.map["2"].join() === "11,6", "map: as decided (e.g. Ch 16 → Units 8, 12, 13, 7; Ch 2 → Units 11, 6)");

// ---- deliberate faults: each must make its check fail
const copy = () => JSON.parse(JSON.stringify(U));
let F = copy(); F[0].questionPool[2].a = String(Number(F[0].questionPool[2].a) + 1); F[0].questionPool[2].alts = [];
const wrongCaught = !app.isCorrect(U[0].questionPool[2].a, F[0].questionPool[2]);
ok(wrongCaught, "deliberate fault (a wrong answer): the true answer is marked wrong against the changed answer");
F = copy(); F[3].questionPool[9].h = "";
ok(!hintsOk(F.flatMap(u => u.questionPool)), "deliberate fault (a missing hint): caught");
F = copy(); F[5].questionPool.splice(0, 1);
ok(!countsOk(F), "deliberate fault (a wrong level count): caught");
const L2 = JSON.parse(JSON.stringify(app.S4_LINK)); L2.map["9"] = [14, 19];
ok(mapBad(L2, U).some(m => /Unit 19: no such unit/.test(m)), "deliberate fault (a map entry pointing at a missing unit, Ch 9 → Unit 19): caught");
done();
