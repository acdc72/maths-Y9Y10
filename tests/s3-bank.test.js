// Stage 3 course bank (Phase 3b-1: units 1-8, hidden until Phase 3b-3) as the app sees it: content/s3.js loaded through
// registerCourseContent (docs/courses-design.md Part 4, docs/s3-questions-review.md). Registry (s3 after s2, ready: false,
// keypad: false, strictUnits: true, strictPercent: true), hidden (not in readyCourses, the picker or the Parent view; a
// saved courseCurrent of s3 opens Year 9; switchCourse('s3') refused; no code names s3), counts, units, strands, parts and
// years (Year 5, Year 6), IDs ("s3-" + hashId("s3|" + q), unique, no Year 9 ID, equal to the review list; every ID of the
// base ref's content/s3.js still here, skipped with a note while it has none), multiple choice (every L3, 5 different
// options, key A-E, keys 5-14 per letter over the 48, never marked from typed text), every answer and alt accepted, the
// student forms of every typed question (4 307, 4,307; −5, -5, –5, negative 5, minus 5, and 5 wrong; .5 and 0.50; 25%,
// 25 percent, 25 per cent, 25, and 0.25 or 0.25% wrong; $5.75 and 5.75; the rounded value only; "<answer>%" wrong), strict
// units (s3 now too), the "%" rule (s3 only: no Year 9, s4 or s2 question is affected), cross-check collisions within each
// unit and level = 0, hints, strategy tags, Summary cards, the practice set (6 L1 + 5 L2 + 4 L3), every figure drawn with
// no error and the answer not in its alt text. Deliberate faults: a duplicate ID, a wrong key, two equal options, a wrong
// level count, a reworded question (against a synthetic main, so it runs before and after the merge), s3 made ready, the
// s3 entry without strictPercent.
// The base ref: S3_BASE_REF if set, else origin/main; when it has no content/s3.js the ID check against it is skipped.
// Every check here must pass with the base ref before and after a merge.
// The sympy side (every answer, alt and option recomputed, the version, the generated files) is tests/sympy_s3_bank.py.
// Usage: [S3_BASE_REF=<ref>] node s3-bank.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const h = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
let pass = 0, fail = 0;
const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${pass}/${pass + fail}`); process.exit(fail ? 1 : 0); };
if (!/\{id:'s3',/.test(code)) { ok(true, "this index.html has no s3 course yet (main before Phase 3b-1): nothing to check"); done(); }
const CONTENT = fs.readFileSync(path.join(ROOT, "content", "s3.js"), "utf8");
const realTimeout = setTimeout;

// A fresh app with a mocked DOM and localStorage. Its setTimeout only records the callback (timers); a script element
// for content/s3.js runs that file and then calls its onload.
function boot(src, store = {}) {
  const raw = {}, timers = []; let A;
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    head: { appendChild(s) { realTimeout(() => { if (/^content\/s3\.js/.test(String(s.src))) new Function("registerCourseContent", CONTENT)(A.registerCourseContent); s.onload && s.onload(); }, 0); } },
    body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
  A = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout", src +
    ";return {COURSES,courseById,readyCourses,coursePickHtml,switchCourse,parentCourses,registerCourseContent,useCourse,pickQuestions,markAnswer,isCorrect,normalise,singleNumber,renderFig,figAlt,hashId,pctClash,unitClash,get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS}};")(
    document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} },
    { hostname: "localhost", search: "" }, (f, ms) => { timers.push(f); return 0; });
  return { A, timers };
}
const { A: app, timers } = boot(code, { courseCurrent: "s3" });
const C = app.courseById("s3");
const wait = ms => new Promise(r => realTimeout(r, ms));

(async () => {
// ---------- registry and hidden (Phase 3b-1: s3 is not ready until Phase 3b-3)
ok(C && C.ready === false && C.title === "Years 5–6 Review" && C.navTitle === "Years 5–6" && C.short === "Years 5–6" && C.file === "content/s3.js" && C.unitWord === "units"
  && C.keypad === false && C.strictUnits === true && C.strictPercent === true && app.COURSES.map(c => c.id).join() === "y9,s4,s2,s3",
  "registry: s3 after s2, \"Years 5–6 Review\" (short \"Years 5–6\"), from content/s3.js, ready: false, keypad: false, strictUnits: true, strictPercent: true");
const hiddenBad = A => {
  const out = [], c = A.courseById("s3");
  if (A.readyCourses().some(x => x.id === "s3")) out.push("in readyCourses");
  if (/data-course="s3"|Years 5–6/.test(A.coursePickHtml())) out.push("in the course picker");
  if (A.parentCourses({ courses: { s3: { progress: { 1: true } } } }).includes(c)) out.push("in the Parent view for a student with s3 data");
  if (A.readyCourses().map(x => x.id).join() !== "y9,s4,s2") out.push("readyCourses is " + A.readyCourses().map(x => x.id).join());
  return out;
};
ok(!hiddenBad(app).length, "hidden: s3 is not in readyCourses, the course picker (Year 9, Years 7–8, Years 3–4 only) or the Parent view, even for a student with s3 data" + (hiddenBad(app).length ? " — " + hiddenBad(app).join("; ") : ""));
ok(timers.length === 0 && app.ACTIVE.id === "y9", "hidden: courseCurrent = s3 in localStorage does not open s3 at start-up (Year 9 stays open, no switch is scheduled)");
const sw = await app.switchCourse("s3");
ok(sw === false && app.ACTIVE.id === "y9", "hidden: switchCourse('s3') is refused (returns false) and Year 9 stays open");
ok(!/courseById\('s3'\)|ACTIVE\.id[!=]==='s3'/.test(code) && /if\(!c\|\|!c\.ready\|\|c===ACTIVE\|\|courseBusy\)return false;/.test(code)
  && /const c=courseById\(localGet\('courseCurrent'\)\);if\(c&&c\.ready/.test(code) && /if\(!c\|\|!c\.ready\)continue;/.test(code),
  "hidden: every route into a course checks ready (switchCourse, start-up, the Parent view's course documents); no code names s3, so saved progress, sync and the daily goal never see it");
// the Year 9, s4 and s2 questions before s3 is loaded (for the "%" rule check below)
const Y9Q = app.CHAPTERS.flatMap(ch => ch.questionPool);
const courseQs = (rel, cid) => { let us = []; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, rel), "utf8"))(x => { us = x.units; });
  return us.flatMap(u => u.questionPool).map(q => Object.assign({}, q, { id: cid + "-" + app.hashId(cid + "|" + (q.idq || q.q)) })); };
const S4Q = courseQs("content/s4.js", "s4"), S2Q = courseQs("content/s2.js", "s2");

// ---------- content
new Function("registerCourseContent", CONTENT)(app.registerCourseContent);
app.useCourse(C);
const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
const STRAT = ["Working backwards", "Bar model", "List systematically", "Spot the structure", "Draw a diagram", "Guess and check", "Convert units first",
  "Count in layers / Visualise", "Count the opposite", "Write an equation", "Use a formula", "Use the complement",
  "Number line", "Think about the remainder", "Scaling", "Work step by step", "Use the same-size whole", "Visualise", "Count systematically",
  "Balance reasoning", "Read the scale", "Find the missing value", "Use the fraction",
  "Lowest common multiple", "Simplify before calculating"];     // Phase 3b-1: the map's unit strategies of units 7 and 8
const TITLES = ["Numbers of any size; rounding", "Integers", "Decimals to 3 places", "Fractions, decimals, percentages; % of a quantity",
  "Adding and subtracting numbers of any size", "Decimals and problem solving", "Factors, multiples, primes; written methods",
  "Larger numbers and decimals (multiplying and dividing)"];
const OUTC = ["MA3-RN-01", "MA3-RN-01", "MA3-RN-02", "MA3-RN-03", "MA3-AR-01", "MA3-AR-01", "MA3-MR-01", "MA3-MR-01"];
const PART = ["A", "B", "A", "B", "A", "B", "A", "B"], YEAR = { A: "Year 5", B: "Year 6", "A/B": "Years 5–6" };
const NU = TITLES.length, NQ = NU * 22;
const countsOk = units => units.length === NU && units.every(u => ["L1", "L2", "L3"].every((l, i) => u.questionPool.filter(q => q.s === l).length === [8, 8, 6][i]));
ok(countsOk(U) && Q.length === NQ, `counts: ${NU} units × (8 L1 + 8 L2 + 6 L3) = ${NQ} questions (${Q.length})`);
ok(U.map(u => u.title).join("|") === TITLES.join("|") && U.map(u => u.part).join() === PART.join() && U.every(u => u.year === YEAR[u.part]) && U.map(u => u.id).join() === "1,2,3,4,5,6,7,8"
  && U.every((u, i) => u.num === "Unit " + (i + 1) && u.outcome === OUTC[i]) && U.every(u => u.strand === "Number and algebra"),
  "units: units 1–8 in order with the content map's titles, outcomes, strand (Number and algebra), part (A, B) and year (Year 5, Year 6)");
ok(C.pick && C.pick.L1 === 6 && C.pick.L2 === 5 && C.pick.L3 === 4 && C.levelNames.L1 === "Level 1 — School level" && C.levelNames.L2 === "Level 2 — Two-step" && C.levelNames.L3 === "Level 3 — OC level",
  "levels: practice set 6 L1 + 5 L2 + 4 L3; level names School level, Two-step, OC level");
// IDs
const ids = Q.map(q => q.id), y9 = new Set(JSON.parse(fs.readFileSync(path.join(__dirname, "ids-y9.json"), "utf8")).ids.map(x => x.id));
const idsOk = qs => { const s = qs.map(q => q.id); return new Set(s).size === s.length && qs.every(q => q.id === "s3-" + app.hashId("s3|" + (q.idq || q.q)) && /^s3-[0-9a-z]{7}$/.test(q.id)); };
ok(idsOk(Q) && !ids.some(i => y9.has(i)), `IDs: ${new Set(ids).size} unique, each "s3-" + hashId("s3|" + text), none is a Year 9 ID`);
const DOCALL = fs.readFileSync(path.join(ROOT, "docs", "s3-questions-review.md"), "utf8");
const DOC = DOCALL.split("<!-- generated by tests/sympy_s3_bank.py --write: everything below this line -->")[1] || "";
const docIds = [...DOC.matchAll(/^#### `(s3-[0-9a-z]{7})`/gm)].map(m => m[1]);
ok(docIds.join() === ids.join(), `IDs: the review list has the same ${docIds.length} IDs in the same order`);
const ref = process.env.S3_BASE_REF || "origin/main";
let base = null; try { base = execSync(`git show ${ref}:content/s3.js`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {}
const unitsOf = text => { let us = []; new Function("registerCourseContent", text)(x => { us = x.units; }); return us; };
const idOf = q => "s3-" + app.hashId("s3|" + (q.idq || q.q));
const stable = (now, baseText) => { const old = unitsOf(baseText).flatMap(u => u.questionPool.map(idOf)), have = new Set(now); return { n: old.length, gone: old.filter(i => !have.has(i)) }; };
if (base === null) { console.log(`NOTE ${ref} has no content/s3.js yet: the ID-stability check against it is skipped`); ok(true, `IDs: ${ref} has no content/s3.js: the ID-stability check is skipped`); }
else { const st = stable(ids, base); ok(!st.gone.length, `IDs: every ID in ${ref}'s content/s3.js (${st.n}) is still here` + (st.gone.length ? " — gone: " + st.gone.slice(0, 3).join(", ") : "")); }
// multiple choice
const MCL = ["A", "B", "C", "D", "E"];
const mcBad = qs => qs.flatMap(q => {
  const out = [];
  if ((q.s === "L3") !== Array.isArray(q.mc)) out.push(`${q.id}: ${q.s} ${q.mc ? "is" : "is not"} multiple choice`);
  if (q.mc && (q.mc.length !== 5 || new Set(q.mc).size !== 5)) out.push(`${q.id}: not 5 different options`);
  if (q.mc && !MCL.includes(q.a)) out.push(`${q.id}: key ${q.a}`);
  if (q.mc && !q.h.includes(`answer is ${q.a}: ${q.mc[MCL.indexOf(q.a)]}`)) out.push(`${q.id}: the hint does not name option ${q.a}`);
  return out; });
ok(!mcBad(Q).length, "multiple choice: every L3 question and no other; 5 different options; a key A–E; the hint names the keyed option" + (mcBad(Q).length ? " — " + mcBad(Q).slice(0, 3).join("; ") : ""));
const keys = Object.fromEntries(MCL.map(L => [L, Q.filter(q => q.mc && q.a === L).length])), nmc = Q.filter(q => q.mc).length;
ok(nmc === 48 && Object.values(keys).every(n => n >= 5 && n <= 14), `key spread: each of A–E is the key 5 to 14 times across the ${nmc} L3 questions (` + MCL.map(L => L + " " + keys[L]).join(", ") + ")");
ok(Q.filter(q => q.mc).every(q => [q.a, ...q.mc, "A", "B"].every(t => app.markAnswer(t, q) === "wrong")), "multiple choice: typed text is never marked right (an option, its letter or the key)");
// marking
const typed = Q.filter(q => !q.mc);
const notAcc = typed.flatMap(q => [q.a, ...(q.alts || [])].filter(z => app.markAnswer(z, q) !== "right").map(z => `${q.id} "${z}"`));
ok(!notAcc.length, `marking: every typed answer and alt is right (${typed.length} questions, ${typed.reduce((n, q) => n + 1 + (q.alts || []).length, 0)} forms)` + (notAcc.length ? " — not: " + notAcc.slice(0, 4).join(", ") : ""));
// student forms of every typed question: true = right, false = not right, "unit" = "Check the unit." (strict units)
const OU = { m: "cm", km: "m", cm: "mm", mm: "cm", kg: "g", g: "kg", L: "mL", mL: "L", s: "min" };
const strip = s => s.replace(/\u202f/g, "");
const forms = q => { const a = String(q.a), out = [], v = strip(a);
  let m = a.match(/^(−?[\d\u202f.]+)%$/);
  if (m) { const n = strip(m[1]), d = String(+n / 100); return [[a, true], [n + " %", true], [n + " percent", true], [n + " per cent", true], [n, true], [d, false], [d + "%", false], [(+n + 1) + "%", false]]; }
  m = a.match(/^(−?[\d\u202f.]+) °C$/);
  if (m) { const n = strip(m[1]), p = n.replace("−", ""), neg = n.startsWith("−");
    out.push([a, true], [n + "°C", true], [n, true], [n + " degrees", true]);
    if (neg) out.push(["-" + p, true], ["–" + p, true], ["negative " + p, true], ["minus " + p, true], [p, false], [p + " °C", false]);
    return out; }
  m = a.match(/^([\d\u202f.]+) (m|km|cm|mm|kg|g|L|mL|s)$/);
  if (m) { const n = strip(m[1]), u = m[2]; out.push([a, true], [n + u, true], [n, true], [`${n} ${u}`, true], [`${+n + 1} ${u}`, false], [`${n} ${OU[u]}`, "unit"]);
    if (/^0\./.test(n)) out.push([n.slice(1), true], [n.slice(1) + " " + u, true]); return out; }
  if (/^\$/.test(a)) { const n = strip(a.slice(1)), d = (+n).toFixed(2); return [[a, true], [n, true], ["$" + d, true], [d, true], ["$" + (+n + 1).toFixed(2), false], [n + "%", false]]; }
  if (/^\d+\/\d+$/.test(a)) return [[a, true], [a.replace("/", " / "), true], [a + "%", false]];
  if (/^−\d/.test(v)) { const p = v.slice(1); out.push([v, true], ["-" + p, true], ["–" + p, true], ["negative " + p, true], ["minus " + p, true], [p, false]); }
  if (/^\d{4,}$/.test(v)) out.push([v, true], [v.replace(/\B(?=(\d{3})+$)/g, " "), true], [v.replace(/\B(?=(\d{3})+$)/g, ","), true], [a, true]);
  if (/^0\.\d+$/.test(v)) out.push([v, true], [v.slice(1), true]);
  if (/^\d+\.\d{1,2}$/.test(v) && !/decimal place/.test(q.q)) out.push([v + "0", true]);
  if (/^\d+(\.\d+)?$/.test(v)) out.push([String(+v + 1), false], [v + "%", false]);
  if (/^Round \d/.test(q.q)) { const n = q.q.match(/^Round ([\d\u202f]+) /)[1].replace(/\u202f/g, ""); out.push([n, false], [n.replace(/\B(?=(\d{3})+$)/g, " "), false]); }
  return out; };
const want = (r, w) => w === "unit" ? r === "unit" : (r === "right") === w;
const fbad = typed.flatMap(q => forms(q).filter(([f, w]) => !want(app.markAnswer(f, q), w)).map(([f, w]) => `${q.id} "${f}" ${app.markAnswer(f, q)}, wanted ${w}`));
const nForms = typed.reduce((n, q) => n + forms(q).length, 0);
ok(nForms > 600 && !fbad.length, `student forms: ${nForms} forms of all ${typed.length} typed questions marked as expected (4 307, 4,307; −5, -5, –5, negative 5, minus 5, and 5 wrong; .5 and 0.50; 25%, 25 percent, 25 per cent, 25, and 0.25 or 0.25% wrong; $5.75, 5.75; the rounded value only; "<answer>%" wrong; another unit "Check the unit.")` + (fbad.length ? " — " + fbad.slice(0, 4).join("; ") : ""));
// strict units now also for s3 (from its ID prefix); Year 9 and s4 still without
const sq = typed.find(q => / L$/.test(q.a));
ok(sq && app.markAnswer(sq.a.replace(" L", " mL"), sq) === "unit" && app.markAnswer(sq.a.replace(" L", " m"), sq) === "unit" && app.markAnswer(sq.a, sq) === "right",
  `strict units: in s3 a typed unit must be the answer's ("${sq && sq.a.replace(" L", " mL")}" and "${sq && sq.a.replace(" L", " m")}" get "Check the unit.")`);
// the "%" rule: s3 only. Every typed Year 9, s4 and s2 question and form (its answers and alts, each also with "%") is
// unaffected, so their marking does not change
const others = [...Y9Q, ...S4Q, ...S2Q].filter(q => !q.mc);
const pctHit = others.flatMap(q => [q.a, ...(q.alts || [])].flatMap(z => [z, z + "%", z + " percent"]).filter(z => app.pctClash(z, q)).map(z => `${q.id} "${z}"`));
ok(others.length > 1000 && !pctHit.length, `"%" rule: s3 only — no form of any of the ${others.length} typed Year 9, s4 and s2 questions is affected (answers and alts, with and without "%")` + (pctHit.length ? " — " + pctHit.slice(0, 3).join(", ") : ""));
const pq = typed.find(q => q.a === "0.4"), pp = typed.find(q => /%$/.test(q.a));
ok(pq && app.markAnswer("0.4%", pq) === "wrong" && app.markAnswer("40%", pq) === "wrong" && app.markAnswer("0.40", pq) === "right" && pp && app.markAnswer(pp.a, pp) === "right" && app.markAnswer(pp.a.replace("%", " per cent"), pp) === "right",
  '"%" rule: in s3 "0.4%" and "40%" are wrong for 0.4 (40% as a decimal), "0.40" is right, and a percentage answer still takes "%" and "per cent"');
// PR #36 review: "Write 10% as a fraction." takes only the fraction in simplest form; the digits question shows every
// option with 3 decimal places
const fq = typed.find(q => q.q === "Write 10% as a fraction.");
const fr = fq && ["0.1", "10/100", "1/10", "one tenth"].map(f => app.markAnswer(f, fq));
ok(fq && fq.form === "fraction" && fq.simplest === true && fr.join() === "fraction,simplest,right,right",
  `fraction form: for "Write 10% as a fraction." "0.1" gets "Give it as a fraction.", "10/100" "Correct value, but give it in simplest form.", "1/10" and "one tenth" are right (${fr})`);
const dq = Q.find(q => /^Put the digits 3, 0 and 7 after "0\."/.test(q.q));
ok(dq && dq.mc.join() === "0.037,0.307,0.370,0.703,0.730" && dq.mc.every(o => /^0\.\d{3}$/.test(o)) && dq.a === "C" && /0\.037, 0\.073, 0\.307, 0\.370, 0\.703, 0\.730/.test(dq.h),
  `3 decimal places: the options of "Put the digits 3, 0 and 7 after "0." …" each have 3 places (${dq && dq.mc.join(", ")}; key ${dq && dq.a}), and so do the six decimals in its hint`);
// cross-check
const col = [];
for (const u of U) for (const l of ["L1", "L2"]) { const g = u.questionPool.filter(q => q.s === l && !q.mc);
  for (const q of g) for (const o of g) { if (q === o || !app.isCorrect(o.a, q)) continue;
    const same = [q.a, ...(q.alts || [])].some(z => app.normalise(z) === app.normalise(o.a) || (app.singleNumber(z) !== null && app.singleNumber(z) === app.singleNumber(o.a)));
    if (!same) col.push(`${u.num} ${l}: ${o.id} accepted for ${q.id}`); } }
ok(!col.length, `cross-check: within each unit and level no typed question accepts another's answer (${col.length} collisions)`);
// hints, strategies, cards
ok(Q.every(q => typeof q.h === "string" && q.h.trim().length > 10), "hints: every question has a worked hint");
ok(Q.every(q => STRAT.includes(q.strategy)), `strategy tags: every question has one of the ${STRAT.length} tags (the s2 list and the map's "Lowest common multiple" and "Simplify before calculating")`);
ok(U.every(u => u.concepts.length >= 3 && u.concepts.length <= 4 && u.concepts.every(c => /class="worked"/.test(c.detail) && /class="tip"/.test(c.detail))), "Summary cards: 3 or 4 per unit, each with a worked example and a common mistake");
// practice set
let pickOk = true;
for (const u of U) for (let k = 0; k < 5; k++) { const s = app.pickQuestions(u.questionPool), n = l => s.filter(q => q.s === l).length;
  if (s.length !== 15 || n("L1") !== 6 || n("L2") !== 5 || n("L3") !== 4 || new Set(s.map(q => q.id)).size !== 15) pickOk = false; }
ok(pickOk, "practice set: 15 different questions per unit, 6 L1 + 5 L2 + 4 L3 (5 draws per unit)");
// figures
const figs = Q.filter(q => q.fig);
const figBad = figs.flatMap(q => { try { const s = app.renderFig(q.fig), alt = app.figAlt(q.fig) || "", raw = q.mc ? q.mc[MCL.indexOf(q.a)] : q.a;
    const ans = strip(String(raw)).replace(/ ?(%|°C)$/, "");
    const out = []; if (!/<svg|<table/.test(s) || /NaN|undefined/.test(s)) out.push(`${q.id}: not drawn`);
    if (new RegExp("(^|[^\\d.])" + ans.replace(/[.$/]/g, "\\$&") + "(?![\\d])").test(alt.replace(/−/g, "-").replace(/^-/, "")) && !q.q.includes(ans)) out.push(`${q.id}: the answer ${ans} is in the alt text`);
    if (!/^(R|H)$/.test(q.fig.need)) out.push(`${q.id}: need ${q.fig.need}`);
    return out; } catch (e) { return [`${q.id}: ${e.message}`]; } });
const FT = ["numberline", "squares", "fraction"];
const byT = FT.map(t => [t, figs.filter(q => q.fig.t === t).length]).filter(([, n]) => n);
ok(figs.length >= 3 && figs.every(q => FT.includes(q.fig.t)) && !figBad.length, `figures: ${figs.length} figures of existing types only (${byT.map(([t, n]) => t + " " + n).join(", ")}), each drawn with no error, R or H, the answer not in its alt text` + (figBad.length ? " — " + figBad.join("; ") : ""));
// ---------- deliberate faults
const clone = () => JSON.parse(JSON.stringify(U));
const f1 = clone(); f1[0].questionPool[1].q = f1[0].questionPool[0].q; f1[0].questionPool[1].id = f1[0].questionPool[0].id;
ok(!idsOk(f1.flatMap(u => u.questionPool)), "deliberate fault: a duplicate ID is caught");
const f2 = clone(), m2 = f2.flatMap(u => u.questionPool).find(q => q.mc); m2.a = m2.a === "A" ? "B" : "A";
ok(mcBad(f2.flatMap(u => u.questionPool)).length > 0, "deliberate fault: a wrong key (the hint names another option) is caught");
const f3 = clone(), m3 = f3.flatMap(u => u.questionPool).find(q => q.mc); m3.mc[1] = m3.mc[0];
ok(mcBad(f3.flatMap(u => u.questionPool)).length > 0, "deliberate fault: two equal options are caught");
const f4 = clone(); f4[2].questionPool = f4[2].questionPool.filter((q, i) => i !== 0);
ok(!countsOk(f4), "deliberate fault: a wrong level count is caught");
// the base of this fault is a synthetic main (this content), so it runs the same before and after the merge
{ const st0 = stable(ids, CONTENT), reworded = CONTENT.replace('"q":"Write 7 thousandths as a decimal."', '"q":"Write seven thousandths as a decimal."');
  const st1 = stable(unitsOf(reworded).flatMap(u => u.questionPool.map(idOf)), CONTENT);
  ok(reworded !== CONTENT && !st0.gone.length && st1.gone.length === 1, "deliberate fault: a reworded question without idq is caught by the stability check (against a synthetic main: this content)"); }
{ const b = boot(code.replace("{id:'s3',title:'Years 5–6 Review',navTitle:'Years 5–6',short:'Years 5–6',ready:false", "{id:'s3',title:'Years 5–6 Review',navTitle:'Years 5–6',short:'Years 5–6',ready:true"));
  ok(hiddenBad(b.A).length >= 2, "deliberate fault: s3 made ready is caught (it would be in readyCourses, the picker and the Parent view)"); }
{ const b = boot(code.replace("strictPercent:true,", "")); new Function("registerCourseContent", CONTENT)(b.A.registerCourseContent); b.A.useCourse(b.A.courseById("s3"));
  const q = b.A.CHAPTERS.flatMap(u => u.questionPool).find(x => x.a === "0.4");
  ok(code.includes("strictPercent:true,") && q && b.A.markAnswer("0.4%", q) === "right", "deliberate fault: without strictPercent \"0.4%\" would be right for 0.4 (the \"%\" rule check above catches it)"); }
done();
})();
