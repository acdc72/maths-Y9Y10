// Stage 2 course bank (Phase 3a-1: units 1-8; Phase 3a-2: units 9-16; Phase 3a-3: units 17-23, the figure swaps of units
// 11 and 14, s2 visible) as the app sees it: content/s2.js loaded through registerCourseContent (docs/courses-design.md
// section 3, docs/s2-questions-review.md). Registry (Phase 3a-3: s2 ready: in readyCourses and the picker first, before
// Years 7–8 and Year 9 (fix/picker-order-year-groups), opened at start-up from a saved courseCurrent, switched to, in the Parent view for a student with s2 data;
// Year 9 and s4 as before), counts, units, strands, parts and years, IDs (unique, "s2-" + hashId("s2|" + q), no Year 9
// ID, equal to the review list; every ID of the base ref's content/s2.js still here but the replacements the review
// list's "3a-3 changes" names old → new, whose old ID is gone and new ID here), units 1-16 exactly as in the base ref but
// those replacements, multiple choice (every L3, 5 different options, key A-E, keys spread 20-36 per letter over the 138,
// never marked from typed text), every answer and alt accepted, the student forms of a sample of questions per unit
// (4307, 4 307, 4,307; $5.75, 5.75; 0.7, .7; words; 3/4; 1 3/4; 35 cm, 35cm, 35; c4; 12 cm2; Phase 3a-3: 250 mL, 250ml,
// 1.5 kg, 1 1/2 kg, 1 kg 500 g, 12 cm3, 45 min, 1 h 40 min, 100 minutes, 3 o'clock, half past 7, 8.35 pm), strict units
// (s2 only: length, area, volume, capacity, mass and time; Year 9 and s4 marked as without the rule), chance words,
// cross-check collisions within each unit and level = 0, hints, strategy tags, Summary cards, the practice set (6 L1 + 5
// L2 + 4 L3), every figure drawn with no error and the answer not in its alt text (a reading of a data or measuring
// figure aside). Deliberate faults: a duplicate ID, a wrong key, two equal options, a wrong level count, a changed ID, an
// unlisted change in units 1-16, s2 made not ready (hidden again), a typed unit the strict rule would miss.
// The base ref: S2_BASE_REF if set, else origin/main; when it has no content/s2.js the ID checks against it are skipped.
// Every check here must pass with the base ref before and after a merge.
// The sympy side (every answer, alt and option recomputed, the version, the generated files) is tests/sympy_s2_bank.py.
// Usage: [S2_BASE_REF=<ref>] node s2-bank.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const h = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
let pass = 0, fail = 0;
const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${pass}/${pass + fail}`); process.exit(fail ? 1 : 0); };
if (!/\{id:'s2',/.test(code)) { ok(true, "this index.html has no s2 course yet (main before Phase 3a-1): nothing to check"); done(); }
const CONTENT = fs.readFileSync(path.join(ROOT, "content", "s2.js"), "utf8");
const realTimeout = setTimeout;

// A fresh app with a mocked DOM and localStorage. Its setTimeout only records the callback (timers); a script element
// for content/s2.js runs that file (so switchCourse can load it) and then calls its onload.
function boot(src, store = {}) {
  const raw = {}, timers = []; let A;
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    head: { appendChild(s) { realTimeout(() => { if (/^content\/s2\.js/.test(String(s.src))) new Function("registerCourseContent", CONTENT)(A.registerCourseContent); s.onload && s.onload(); }, 0); } },
    body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
  A = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout", src +
    ";return {COURSES,courseById,readyCourses,coursePickHtml,switchCourse,parentCourses,registerCourseContent,useCourse,pickQuestions,markAnswer,isCorrect,normalise,singleNumber,renderFig,figAlt,hashId,get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS}};")(
    document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} },
    { hostname: "localhost", search: "" }, (f, ms) => { timers.push(f); return 0; });
  return { A, timers };
}
const { A: app, timers } = boot(code, { courseCurrent: "s2" });
const C = app.courseById("s2");
const wait = ms => new Promise(r => realTimeout(r, ms));

(async () => {
// ---------- registry (Phase 3a-3): s2 is ready, after Year 9 and s4
ok(C && C.ready === true && C.title === "Years 3–4 Review" && C.navTitle === "Years 3–4" && C.short === "Years 3–4" && C.file === "content/s2.js" && C.unitWord === "units"
  && C.keypad === false && C.strictUnits === true && app.COURSES.map(c => c.id).slice(0, 3).join() === "y9,s4,s2" && app.COURSES.slice(3).every(c => c.id === "s3" || c.id === "y10"),
  "registry: s2 after s4 (then only s3: hidden in Phases 3b-1 and 3b-2, ready from 3b-3), \"Years 3–4 Review\" (short \"Years 3–4\"), from content/s2.js, ready: true, keypad: false, strictUnits: true");
const visibleBad = A => {
  const out = [], c = A.courseById("s2");
  const no3 = ids => ids.filter(x => x !== "s3" && x !== "y10");   // s3 follows s2 in the picker (fix/picker-order-year-groups: youngest first; tests/s3-bank.test.js checks it)
  if (no3(A.readyCourses().map(x => x.id)).join() !== "s2,s4,y9") out.push("readyCourses is " + A.readyCourses().map(x => x.id).join());
  const chips = [...A.coursePickHtml().matchAll(/data-course="([a-z0-9]+)"/g)].map(m => m[1]);
  if (no3(chips).join() !== "s2,s4,y9" || !/>Years 3–4</.test(A.coursePickHtml())) out.push("picker chips " + chips.join());
  if (!A.parentCourses({ courses: { s2: { progress: { 1: true } } } }).includes(c)) out.push("not in the Parent view for a student with s2 data");
  if (A.parentCourses({}).map(x => x.id).join() !== "y9") out.push("in the Parent view for a student without s2 data");
  return out;
};
ok(!visibleBad(app).length, "visible: s2 is in readyCourses and in the course picker (Years 3–4 first, then Years 7–8 and Year 9), and in the Parent view only for a student with s2 data" + (visibleBad(app).length ? " — " + visibleBad(app).join("; ") : ""));
ok(timers.length === 1 && app.ACTIVE.id === "y9", "visible: a saved courseCurrent of s2 schedules the switch to s2 at start-up (Year 9 shows until it loads)");
timers[0]();
await wait(40);
ok(app.ACTIVE.id === "s2" && app.CHAPTERS.length === 23, `visible: the start-up switch opens s2 with its 23 units (${app.ACTIVE.id}, ${app.CHAPTERS.length})`);
// Year 9 and s4 as before: no saved course opens Year 9; a saved s4 opens s4; their registry entries have no new field
{ const a = boot(code, {}), b = boot(code, { courseCurrent: "s4" }), y9 = a.A.courseById("y9"), s4 = a.A.courseById("s4");
  ok(a.timers.length === 0 && a.A.ACTIVE.id === "y9" && b.timers.length === 1 && y9.ready && s4.ready && !("keypad" in y9) && !("keypad" in s4) && !("strictUnits" in y9) && !("strictUnits" in s4)
    && s4.file === "content/s4.js" && y9.inline === true, "Year 9 and s4 as before: no saved course opens Year 9 with no switch; a saved s4 schedules the switch to s4; neither has keypad or strictUnits"); }
// the student syncs, saves and counts toward the daily goal in s2 exactly as in s4: no code names a course, every save and
// sync goes through ACTIVE, and every route into a course checks only ready
ok(!/courseById\('s2'\)|ACTIVE\.id[!=]==='s2'/.test(code) && (code.match(/courseById\('s4'\)|ACTIVE\.id[!=]==='s4'/g) || []).length === 1 && /function abS4Html\(p\)\{const c=courseById\('s4'\)/.test(code) && /if\(!c\|\|!c\.ready\|\|c===ACTIVE\|\|courseBusy\)return false;/.test(code)
  && /const c=courseById\(localGet\('courseCurrent'\)\);if\(c&&c\.ready/.test(code) && /if\(!c\|\|!c\.ready\)continue;/.test(code),
  "visible like s4: no code names s2, and s4 only in the ability test's study-plan link, so saving, syncing, the daily goal and the Parent view treat s2 as they treat s4 (every route checks only ready)");
// ---------- content
if (!C.loaded) new Function("registerCourseContent", CONTENT)(app.registerCourseContent);
app.useCourse(C);
const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
const STRAT = ["Working backwards", "Bar model", "List systematically", "Spot the structure", "Draw a diagram", "Guess and check", "Convert units first",
  "Count in layers / Visualise", "Count the opposite", "Write an equation", "Use a formula", "Use the complement",
  "Number line", "Think about the remainder", "Scaling", "Work step by step",
  "Use the same-size whole", "Visualise", "Count systematically",                          // PR #32 review: the map's unit strategies of units 10, 13, 14
  "Balance reasoning", "Read the scale", "Find the missing value", "Use the fraction"];      // Phase 3a-3: units 19, 21, 22, 23
const TITLES = ["Whole numbers to 9 999", "Larger numbers; 10, 100, 1000 times as large", "Decimals to hundredths", "Strategies to 3 digits; equality",
  "Regrouping to 1000+; money", "Patterns; facts of 2, 4, 5, 10", "All facts to 10 × 10; division", "Related multiples; missing values",
  "Unit fractions on a number line", "Equivalent fractions; fractions above 1", "Length", "Position on grid maps", "Angles", "Shapes and their features",
  "Combining, splitting and moving shapes", "Area",
  "Objects, models and nets", "Capacity and volume", "Mass", "Time", "Collecting data and drawing graphs", "Reading tables, dot plots and column graphs", "Chance experiments"];
const PART = ["A", "B", "B", "A", "B", "A", "B", "B", "A", "B", "A/B", "B", "A/B", "A", "A/B", "A/B", "A/B", "A/B", "A/B", "A/B", "A/B", "A/B", "A/B"], YEAR = { A: "Year 3", B: "Year 4", "A/B": "Years 3–4" };
const STRAND = i => i < 10 ? "Number and algebra" : i < 20 ? "Measurement and space" : "Statistics and probability";
const NU = TITLES.length, NQ = NU * 22;
const countsOk = units => units.length === NU && units.every(u => ["L1", "L2", "L3"].every((l, i) => u.questionPool.filter(q => q.s === l).length === [8, 8, 6][i]));
ok(NU === 23 && countsOk(U) && Q.length === NQ, `counts: ${NU} units × (8 L1 + 8 L2 + 6 L3) = ${NQ} questions (${Q.length})`);
ok(U.map(u => u.title).join("|") === TITLES.join("|") && U.map(u => u.part).join() === PART.join() && U.every(u => u.year === YEAR[u.part]) && U.map(u => u.id).join() === TITLES.map((t, i) => i + 1).join()
  && U.every((u, i) => u.num === "Unit " + (i + 1)) && U.every((u, i) => /^MA2-/.test(u.outcome) && u.strand === STRAND(i)),
  `units: units 1–${NU} in order with their titles, outcomes, strand (Number and algebra 1–10, Measurement and space 11–20, Statistics and probability 21–23), part (A, B, A/B) and year`);
ok(C.pick && C.pick.L1 === 6 && C.pick.L2 === 5 && C.pick.L3 === 4 && C.levelNames.L1 === "Level 1 — School level" && C.levelNames.L2 === "Level 2 — Two-step" && C.levelNames.L3 === "Level 3 — OC level",
  "levels: practice set 6 L1 + 5 L2 + 4 L3; level names School level, Two-step, OC level");
// IDs
const ids = Q.map(q => q.id), y9 = new Set(JSON.parse(fs.readFileSync(path.join(__dirname, "ids-y9.json"), "utf8")).ids.map(x => x.id));
const idsOk = qs => { const s = qs.map(q => q.id); return new Set(s).size === s.length && qs.every(q => q.id === "s2-" + app.hashId("s2|" + (q.idq || q.q)) && /^s2-[0-9a-z]{7}$/.test(q.id)); };
ok(idsOk(Q) && !ids.some(i => y9.has(i)), `IDs: ${new Set(ids).size} unique, each "s2-" + hashId("s2|" + text), none is a Year 9 ID`);
const DOCALL = fs.readFileSync(path.join(ROOT, "docs", "s2-questions-review.md"), "utf8");
const DOC = DOCALL.split("<!-- generated by tests/sympy_s2_bank.py --write: everything below this line -->")[1] || "";
const docIds = [...DOC.matchAll(/^#### `(s2-[0-9a-z]{7})`/gm)].map(m => m[1]);
ok(docIds.join() === ids.join(), `IDs: the review list has the same ${docIds.length} IDs in the same order`);
// Phase 3a-3: the replacements, from the review list's "3a-3 changes" table (old → new)
const CH = (DOC.split("## 3a-3 changes")[1] || "").split(/\n## /)[0];
const REPL = new Map([...CH.matchAll(/^\| `(s2-[0-9a-z]{7})` → `(s2-[0-9a-z]{7})` \|/gm)].map(m => [m[1], m[2]]));
const ref = process.env.S2_BASE_REF || "origin/main";
let base = null; try { base = execSync(`git show ${ref}:content/s2.js`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {}
const unitsOf = text => { let us = []; new Function("registerCourseContent", text)(x => { us = x.units; }); return us; };
const idOf = q => "s2-" + app.hashId("s2|" + (q.idq || q.q));
// every base ID is still here, but a listed old ID, which is gone with its new ID here; the base holds the old or the new ID
// of each listed pair (so the test passes before the merge, base = main with the old IDs, and after it, base = the new main)
const stable = (now, baseText, repl = REPL) => { const old = unitsOf(baseText).flatMap(u => u.questionPool.map(idOf)), have = new Set(now), oldSet = new Set(old);
  const bad = [...repl].flatMap(([o, n]) => [...(have.has(o) ? [`${o} still here`] : []), ...(have.has(n) ? [] : [`${n} missing`]), ...(oldSet.has(o) || oldSet.has(n) ? [] : [`${ref} has neither ${o} nor ${n}`])]);
  return { n: old.length, gone: old.filter(i => !have.has(i) && !repl.has(i)), bad }; };
ok(REPL.size === 7, `replacements: the review list's "3a-3 changes" names ${REPL.size} old → new pairs (3 in unit 11, 4 in unit 14)`);
if (base === null) ok(true, `IDs: ${ref} has no content/s2.js: the ID-stability check is skipped`);
else { const st = stable(ids, base); ok(!st.gone.length && !st.bad.length, `IDs: every ID in ${ref}'s content/s2.js (${st.n}) is still here, but the ${REPL.size} listed replacements: each old ID is gone and its new ID is here` + (st.gone.length || st.bad.length ? " — " + [...st.gone.map(g => "gone: " + g), ...st.bad].slice(0, 3).join(", ") : "")); }
const qById = new Map(Q.map(q => [q.id, q]));
const rBad = [...REPL].flatMap(([o, n]) => { const q = qById.get(n); if (!q) return [`${n} missing`];
  const u = U.find(x => x.questionPool.includes(q)).id; return [...(u === 11 || u === 14 ? [] : [`${n} in unit ${u}`]), ...(q.fig ? [] : [`${n} has no figure`]), ...(u === 11 && q.fig && q.fig.t !== "ruler" ? [`${n} not a ruler`] : []), ...(u === 14 && q.fig && !(q.fig.t === "polygon" && q.fig.sym) ? [`${n} no symmetry lines`] : [])]; });
ok(!rBad.length, "replacements: every new question is in unit 11 (with a ruler) or unit 14 (with dashed lines on a polygon)" + (rBad.length ? " — " + rBad.join("; ") : ""));
// units 1-16 unchanged (every field of every question, in order) but the listed replacements, each in its old place at its old level
const sameOld = (nowText, baseText) => { const a = unitsOf(nowText), b = unitsOf(baseText), out = [];
  for (let i = 1; i <= 16; i++) { const x = a.find(u => u.id === i), y = b.find(u => u.id === i);
    if (!x || !y) { out.push(`unit ${i} missing`); continue; }
    const strip = u => JSON.stringify(Object.assign({}, u, { questionPool: null, concepts: null }));   // s2-summary-cards: the Summary cards are compared in s2-cards.test.js
    if (strip(x) !== strip(y) || x.questionPool.length !== y.questionPool.length) { out.push(`unit ${i}`); continue; }
    y.questionPool.forEach((o, k) => { const n = x.questionPool[k]; if (JSON.stringify(o) === JSON.stringify(n)) return;
      const io = idOf(o), inew = idOf(n);
      if (REPL.get(io) !== inew || o.s !== n.s || !!o.mc !== !!n.mc) out.push(`unit ${i} ${io}`); }); }
  return out; };
if (base === null) ok(true, `units 1–16 unchanged: ${ref} has no content/s2.js: skipped`);
else { const ch = sameOld(CONTENT, base); ok(!ch.length, `units 1–16 unchanged: every question (text, answer, alts, options, key, hint, strategy, figure) of units 1–16 is exactly as in ${ref}'s content/s2.js, but the listed replacements (each in its old place, at its old level, L3 still multiple choice)` + (ch.length ? " — changed: " + ch.slice(0, 4).join(", ") : "")); }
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
const keysOf = qs => Object.fromEntries(MCL.map(L => [L, qs.filter(q => q.mc && q.a === L).length]));
const keys = keysOf(Q), nmc = Q.filter(q => q.mc).length;
const k17 = keysOf(U.slice(16).flatMap(u => u.questionPool));
ok(nmc === 138 && Object.values(keys).every(n => n >= 20 && n <= 36), `key spread: each of A–E is the key 20 to 36 times across the ${nmc} L3 questions of units 1–${NU} (` + MCL.map(L => L + " " + keys[L]).join(", ") + "; units 17–23: " + MCL.map(L => L + " " + k17[L]).join(", ") + ")");
ok(Q.filter(q => q.mc).every(q => [q.a, ...q.mc, "A", "B"].every(t => app.markAnswer(t, q) === "wrong")), "multiple choice: typed text is never marked right (an option, its letter or the key)");
// marking
const typed = Q.filter(q => !q.mc);
const notAcc = typed.flatMap(q => [q.a, ...(q.alts || [])].filter(z => app.markAnswer(z, q) !== "right").map(z => `${q.id} "${z}"`));
ok(!notAcc.length, `marking: every typed answer and alt is right (${typed.length} questions, ${typed.reduce((n, q) => n + 1 + (q.alts || []).length, 0)} forms)` + (notAcc.length ? " — not: " + notAcc.slice(0, 4).join(", ") : ""));
const NUMW = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"];
const DEN = { 2: ["half", "halves"], 3: ["third", "thirds"], 4: ["quarter", "quarters"], 5: ["fifth", "fifths"], 8: ["eighth", "eighths"], 10: ["tenth", "tenths"] };
const MW = { mL: ["millilitres", "ml", "cm"], L: ["litres", "l", "m"], g: ["grams", "gm", "m"], kg: ["kilograms", "kgs", "km"] }, OU = { mL: "L", L: "mL", g: "kg", kg: "g" };
const DW = { minutes: ["min", "hours"], seconds: ["s", "minutes"], hours: ["h", "minutes"] };
const forms = q => { const a = String(q.a), out = [];
  if (q.kind === "word") { for (const w of q.accept) out.push([w, true], [w.toUpperCase(), true], [w.replace(/-/g, " "), true]);
    if (!q.accept.some(w => w.toLowerCase() === (a + "s").toLowerCase()) && !/^(certain|likely|unlikely|impossible|equally likely|even chance|[A-Z])$/.test(a)) out.push([a + "s", false]);   // plural shape names are accepted (Phase 3a-2)
    return out; }
  // Phase 3a-3: a clock time, a duration, a capacity, a mass, a volume
  if (q.kind === "time") { const [, hh, mm, ap] = a.match(/^(\d+):(\d\d)(?: (am|pm))?$/), h = +hh, nxt = `${h % 12 + 1}:${mm}${ap ? " " + ap : ""}`;
    out.push([a, true], [a.replace(":", "."), true], [a.replace(" ", ""), true], [nxt, false]);
    if (ap) out.push([ap === "pm" ? `${h % 12 + 12}:${mm}` : `${String(h % 12).padStart(2, "0")}:${mm}`, true], [a.replace(ap, ap === "pm" ? "am" : "pm"), false]);
    for (const w of q.alts || []) if (!/\d:\d/.test(w)) out.push([w, true], [w.toUpperCase(), true], [w.replace(/'/g, ""), true]);
    return out; }
  let m = a.match(/^(\d+) (minutes|seconds|hours)$/);
  if (m) { const [v, u] = [m[1], m[2]];
    return [[a, true], [`${v} ${DW[u][0]}`, true], [`${v}${DW[u][0]}`, true], [v, true], [`${v} ${DW[u][1]}`, "unit"], [`${+v + 1} ${u}`, false], ...(u === "minutes" ? [[`${v} mins`, true], [`${v} m`, "unit"]] : [])]; }
  m = a.match(/^(\d+) h (\d+) min$/);
  if (m) { const [h, mi] = [+m[1], +m[2]], tot = h * 60 + mi;
    return [[a, true], [`${h} hour${h > 1 ? "s" : ""} ${mi} minutes`, true], [`${h} hr ${mi} min`, true], [`${tot} minutes`, true], [`${tot} min`, true], [`${tot}`, true], [`${h} h ${mi + 1} min`, false], [`${tot} hours`, "unit"]]; }
  m = a.match(/^([\d\u202f.]+) (mL|L|g|kg)$/);
  if (m) { const v = m[1].replace(/\u202f/g, ""), u = m[2];
    out.push([a, true], [v + " " + u, true], [v + u.toLowerCase(), true], [v, true], [`${v} ${MW[u][0]}`, true], [`${+v + 1} ${u}`, false], [`${v} ${OU[u]}`, "unit"], [`${v} ${MW[u][2]}`, "unit"]);
    return out; }
  m = a.match(/^(\d+) cm³$/);
  if (m) { const v = m[1]; return [[a, true], [`${v} cm3`, true], [`${v}cm3`, true], [v, true], [`${v} cubic centimetres`, true], [`${v} cubes`, true], [`${v} cm²`, "unit"], [`${v} cm`, "unit"], [`${v} mL`, "unit"], [`${+v + 1} cm³`, false]]; }
  // Phase 3a-2: a mixed number, a fraction, a length, an area, a grid map cell
  if (q.form === "mixed") { const [w, f] = a.split(" "), [n, d] = f.split("/").map(Number);
    return [[a, true], [`${w} and ${f}`, true], [`${+w * d + n}/${d}`, false], [`${+w + 1} ${f}`, false]]; }
  if (/^\d+\/\d+$/.test(a)) { const [n, d] = a.split("/").map(Number); out.push([a, true], [`${n} / ${d}`, true], [`${n + 1}/${d}`, false]);
    if (q.ch <= 10 && DEN[d]) { const w = DEN[d][n === 1 ? 0 : 1], nw = NUMW[n]; out.push([`${nw} ${w}`, true], [`${nw}-${w}`, true], [`${NUMW[n + 1]} ${DEN[d][1]}`, false]); if (n === 1) out.push([`a ${w}`, true]); }
    return out; }
  m = a.match(/^([\d.]+) (cm|mm|m)$/);
  if (m) { const v = m[1], u = m[2], o = { cm: "mm", mm: "cm", m: "cm" }[u], us = { cm: "centimeter", mm: "millimeter", m: "meter" }[u] + (+v === 1 ? "" : "s");
    out.push([a, true], [v + u, true], [v, true], [`${v} ${us}`, true], [String(+v + 1) + " " + u, false], [`${v} ${o}`, false], [`${v}${o}`, false], [`${v} ${u}²`, false]);
    if (/^0\./.test(v)) out.push([v.slice(1), true]); return out; }
  m = a.match(/^([\d.]+) (cm|m)²$/);
  if (m) { const v = m[1], u = m[2], o = u === "cm" ? "m" : "cm";
    return [[a, true], [`${v} ${u}2`, true], [v, true], [`${v} squares`, true], [`${v} square units`, true], [`${+v + 1} ${u}²`, false],
      [`${v} ${u} squared`, true], [`${v} square ${u}`, true], [`${v} sq ${u}`, true], [`${v} square ${u === "cm" ? "centimeters" : "meters"}`, true],
      [`${v} ${u}`, false], [`${v} ${o}²`, false], [`${v} ${o}2`, false]]; }
  if (/^[A-H]\d$/.test(a)) return [[a, true], [a.toLowerCase(), true], [a[0] + " " + a[1], true], [a[0] + (+a[1] + 1), false]];
  if (/^\$/.test(a)) { const v = a.slice(1).replace(/\u202f/g, ""); const d = (+v).toFixed(2); return [[a, true], [v, true], ["$" + d, true], [d, true], ["$" + (+v + 1).toFixed(2), false]]; }
  const v = a.replace(/\u202f/g, "");
  if (/^\d{4,}$/.test(v)) out.push([v, true], [v.replace(/\B(?=(\d{3})+$)/g, " "), true], [v.replace(/\B(?=(\d{3})+$)/g, ","), true], [a, true]);
  if (/^0\.\d+$/.test(v)) out.push([v, true], [v.slice(1), true]);
  if (/^\d+(\.\d+)?$/.test(v)) out.push([String(+v + 1), false]); return out; };
// an expected value: true = right, false = not right, "unit" = "Check the unit." (strict units, s2 only)
const got = (f, q) => app.markAnswer(f, q);
const want = (r, w) => w === "unit" ? r === "unit" : (r === "right") === w;
const sample = U.flatMap(u => { const t = u.questionPool.filter(q => !q.mc); return [...t.filter(q => q.kind === "word" || q.kind === "time" || q.form === "mixed" || /^\$|^0\.|\d\u202f\d|^\d+\/\d+$| (cm|mm|m)²?$| (mL|L|g|kg|cm³)$| (minutes|seconds|hours)$| h \d+ min$|^[A-H]\d$/.test(q.a)), ...t.slice(0, 3)]; });
const fbad = [...new Set(sample)].flatMap(q => forms(q).filter(([f, w]) => !want(got(f, q), w)).map(([f, w]) => `${q.id} "${f}" ${got(f, q)}, wanted ${w}`));
const perUnit = U.map(u => [...new Set(sample)].filter(q => u.questionPool.includes(q)).length);
// PR #31 review: a comma after "thousand" (every word answer with more words after it), and "<answer> <noun>" (the
// question's own noun, singular and plural) on a sample of count questions; a wrong number or another noun stays wrong
const comma = typed.filter(q => q.kind === "word" && /thousand /.test(q.a)).flatMap(q => q.accept.filter(w => /thousand /.test(w))
  .flatMap(w => [[q, w.replace("thousand ", "thousand, "), true], [q, w.replace("thousand ", "thousand, ").toUpperCase(), true]]));
const NOUN = [["How many marbles are left over?", ["1 marble", "1 marbles"], ["2 marbles", "1 apples"]],
  ["How many hundreds are in 2", ["20 hundreds", "20 hundred"], ["200 hundreds", "20 tens"]],
  ["How many rows are there?", ["6 rows", "6 row"], ["9 rows", "6 chairs"]],
  ["How many people are on the bus now?", ["60 people", "60 person"], ["61 people"]],
  ["How many points does she have now?", ["3 480 points", "3480 points", "3,480 points"], ["3 450 points"]],
  ["How many 5c coins make $1?", ["20 coins", "20 coin"], ["20 cents"]],
  // PR #32 review: half forms, turn forms, a straight line, the long and US forms of "2 m 45 cm"
  ["What is each piece called?", ["1/2", "one half", "one-half", "a half"], ["1/4", "halves"]],
  ["The minute hand turns from 12 to 6.", ["half turn", "half-turn", "1/2 turn", "a 1/2 turn", "a half"], ["quarter turn", "1/4"]],
  ["Which single turn is that the same as?", ["half-turn", "1/2 turn", "a 1/2 turn"], ["quarter turn", "full turn"]],
  ["At 6 o'clock, what kind of angle", ["straight line", "a straight line"], ["right angle"]],
  ["Write 245 cm in metres.", ["2 metres 45 centimetres", "2 meters 45 centimeters", "2 m 45 cm", "2.45 meters"], ["2 m 45 mm", "2.45 cm"]],
  ["Which angle is acute: a, b or c?", ["c", "angle c"], ["a", "b"]],
  // the owner's last two alts: an area for a count of unit squares
  ["A square has sides 3 cm long. How many 1 cm squares cover it?", ["9 cm²", "9 cm2", "9 square centimetres", "9 square centimeters", "9"], ["9 m²", "9 cm", "10 cm²"]],
  ["How many paving squares does he need?", ["15 m²", "15 m2", "15 square metres", "15 square meters", "15"], ["15 cm²", "15 m", "16 m²"]],
  // Phase 3a-3: nouns of the new units (faces, students, outcomes, times)
  ["How many faces does a rectangular prism have?", ["6 faces", "6 face"], ["6 edges", "7 faces"]],
  ["You roll a normal dice. How many different outcome", ["6 outcomes", "6"], ["6 faces", "7"]],
  ["A coin is tossed 30 times.", ["13 times", "13"], ["17 times", "13 heads"]]];
const nounF = NOUN.flatMap(([t, yes, no]) => { const q = typed.find(z => z.q.startsWith(t) || z.q.includes(t)); return q ? [...yes.map(f => [q, f, true]), ...no.map(f => [q, f, false])] : [[null, t, true]]; });
const nbad = [...comma, ...nounF].filter(([q, f, w]) => !q || (app.markAnswer(f, q) === "right") !== w).map(([q, f, w]) => `${q ? q.id : "missing"} "${f}" ${w ? "not right" : "right"}`);
ok(comma.length >= 8 && nounF.length >= 26 && !nbad.length, `student forms (PR #31 review): ${comma.length} comma forms ("twenty-three thousand, nine hundred and six") and ${nounF.length} noun forms ("1 marble", "1 marbles", "20 hundreds", "6 rows", "6 faces", "13 times"; "1 apples" and "6 edges" wrong)` + (nbad.length ? " — " + nbad.slice(0, 4).join(", ") : ""));
ok(perUnit.every(n => n >= 3) && !fbad.length, `student forms: ${[...new Set(sample)].length} sample questions, at least 3 per unit (every word, money, decimal, 4+ digit, fraction, mixed number, length, area, grid, capacity, mass, volume, duration and clock answer, and the first 3 of each unit): 4307, 4 307, 4,307; $5.75; .7; 3 / 4; 35cm; 12 cm2; c4; 250ml, 250 millilitres (250 L "Check the unit."); 12 cm3, 12 cubes (12 cm² "Check the unit."); 45 min, 45 mins (45 hours "Check the unit."); 1 hour 40 minutes, 100 minutes; 8.35 pm, 20:35; 3 o'clock, three oclock, HALF PAST 7; one more is wrong` + (fbad.length ? " — " + fbad.slice(0, 4).join(", ") : ""));
// strictUnits (PR #32 review, docs/marking-3a2.md; Phase 3a-3, docs/marking-3a3.md): in s2 a typed length, area, volume,
// capacity, mass or time unit must be the answer's or an alt's; Year 9 and s4 unchanged
const byQ = t => typed.find(z => z.q === t) || typed.find(z => z.q.startsWith(t));
const { A: loose } = boot(code.replace("strictUnits:true,", ""));   // the marker without the rule: what Year 9 and s4 get
const STRICT = [["Write 40 mm in centimetres.", ["4 cm", "4cm", "4", "4 centimetres", "4 centimeters"], ["4 mm", "4 cm²", "4 m"]],
  ["Write 3 m in centimetres.", ["300 cm", "300"], ["300 m", "300 mm"]],
  ["Each square is 1 cm². What is the area of the shaded rectangle?", ["10 cm²", "10 cm2", "10", "10 squares", "10 square cm", "10 sq cm"], ["10 cm", "10 m²"]],
  ["Write 245 cm in metres.", ["2.45 m", "2 m 45 cm", "2 metres 45 centimetres", "2.45"], ["2.45 cm", "2.45 mm"]],
  ["A path is 9 m long. Each tile is 50 cm long. How many tiles fit along the path, end to end?", ["18", "18 tiles"], ["18 m", "18 cm"]],
  // Phase 3a-3: capacity, mass, volume, time; a question that names its unit accepts only that unit
  ["Write 4 L in millilitres.", ["4 000 mL", "4000 ml", "4000", "4000 millilitres", "4000 milliliters"], ["4000 L", "4 L", "4000 g", "4000 m"]],
  ["How much water is in this jug?", ["350 mL", "350ml", "0.35 L", "0.35 litres", "350"], ["350 L", "0.35 mL", "350 g", "350 cm"]],
  ["How many grams are in one and a half kilograms?", ["1500 g", "1 500 grams", "1500"], ["1.5 kg", "1500 kg", "1500 mL"]],
  ["How heavy is the pumpkin?", ["3.5 kg", "3 1/2 kg", "3500 g", "3.5 kilograms", "3.5"], ["3.5 g", "3500 kg", "3.5 L", "3.5 km"]],
  ["Each cube is 1 cm³. What is the volume of this sha", ["6 cm³", "6 cm3", "6 cubic cm", "6 cubic centimetres", "6 cubes", "6"], ["6 cm", "6 cm²", "6 mL", "6 m"]],
  ["How many minutes are in 2 hours?", ["120 minutes", "120 min", "120 mins", "120"], ["120 hours", "120 s", "120 m", "120 cm"]],
  ["A movie starts at 2:30 pm and ends at 4:10 pm.", ["1 h 40 min", "1 hour 40 minutes", "100 minutes", "100 min"], ["100 hours", "1 h 40 s", "100 m"]]];
const sBad = STRICT.flatMap(([t, yes, no]) => { const q = byQ(t); if (!q) return [`missing: ${t}`];
  return [...yes.filter(f => app.markAnswer(f, q) !== "right").map(f => `${q.id} "${f}" not right`), ...no.filter(f => app.markAnswer(f, q) === "right").map(f => `${q.id} "${f}" right`)]; });
const nUnit = STRICT.reduce((n, [t, , no]) => { const q = byQ(t); return n + (q ? no.filter(f => app.markAnswer(f, q) === "unit").length : 0); }, 0);
const other = STRICT.flatMap(([t, yes, no]) => { const q = byQ(t); return q ? ["s4-0000000", "1-0000000"].flatMap(id => { const c = Object.assign({}, q, { id });
  return [...yes, ...no].filter(f => app.markAnswer(f, c) !== loose.markAnswer(f, q)).map(f => `${id} "${f}"`); }) : []; });
ok(C.strictUnits === true && !app.courseById("s4").strictUnits && !app.courseById("y9").strictUnits && !sBad.length && !other.length && nUnit >= 25,
  `strict units (s2 only): ${STRICT.reduce((n, x) => n + x[1].length + x[2].length, 0)} forms; "4 mm", "350 L", "3.5 g", "6 cm", "120 hours", "100 m" are wrong (${nUnit} of them "Check the unit."); "4 cm", "0.35 L", "3 1/2 kg", "6 cm3", "1 hour 40 minutes" right; the same questions as s4 or Year 9 are marked exactly as without the rule` +
  (sBad.length || other.length ? " — " + [...sBad, ...other].slice(0, 4).join(", ") : ""));
// time words never count as a length (docs/marking-3a3.md): "45 min" is not metres, "20 hours" not "h" of a length
const tq = byQ("How many minutes are there from 8:40 am to 9:15 am");
ok(tq && ["35 min", "35 minutes", "35 mins"].every(f => app.markAnswer(f, tq) === "right") && app.markAnswer("35 m", tq) === "unit" && app.markAnswer("35 hours", tq) === "unit",
  "strict units: a time unit is never read as a length (35 min, 35 minutes, 35 mins right; 35 m and 35 hours \"Check the unit.\")");
// chance words: certain, likely, unlikely, impossible, equally likely, even chance; with and without "it is"
const CHANCE = [["You roll a normal dice. Is rolling a 7", ["impossible", "Impossible", "it is impossible", "it's impossible"], ["unlikely", "certain"]],
  ["A bag has only red marbles in it.", ["certain", "it is certain", "CERTAIN"], ["likely", "impossible"]],
  ["You toss a coin. Is getting heads", ["equally likely", "even chance", "it is equally likely", "an even chance"], ["likely", "unlikely"]],
  ["This spinner has 5 equal parts", ["unlikely", "it is unlikely", "it's unlikely"], ["likely", "impossible"]]];
const cBad = CHANCE.flatMap(([t, yes, no]) => { const q = typed.find(z => z.q.startsWith(t)); if (!q) return [`missing: ${t}`];
  return [...yes.filter(f => app.markAnswer(f, q) !== "right").map(f => `"${f}" not right`), ...no.filter(f => app.markAnswer(f, q) === "right").map(f => `"${f}" right`)]; });
ok(!cBad.length, `chance words: ${CHANCE.reduce((n, x) => n + x[1].length + x[2].length, 0)} forms (certain, unlikely, impossible, equally likely, even chance, with "it is" and "it's"; another word wrong)` + (cBad.length ? " — " + cBad.join(", ") : ""));
// the owner's last alts (PR #34): the bare hour, short hours-and-minutes forms (with strictUnits), 50/50, "not likely",
// "4 and a half"; and their wrong neighbours
const LAST = [["What time does the clock show?", ["3", "3 oclock", "3 o'clock", "three o'clock"], ["2:00", "2", "4 oclock"]],
  ["A movie starts at 2:30 pm and ends at 4:10 pm.", ["1 hour 40", "1 hr 40", "1 h 40", "1h40m", "1h 40m", "1 h 40 m", "1 hour and 40 min"], ["1 h 40 h", "1 h 41", "1h41m", "2 h 40 m"]],
  ["A train leaves at 10:40 am and arrives at 1:05 pm.", ["2 hours 25", "2 hr 25", "2 h 25", "2h25m", "2h 25m", "2 h 25 m", "2 hours and 25 min"], ["2 h 25 h", "2 h 26"]],
  ["You toss a coin. Is getting heads", ["50/50", "50-50", "50 50", "fifty-fifty", "fifty fifty", "a 50/50 chance"], ["50/60", "likely"]],
  ["A class has 12 students who walk to school and 12", ["50/50", "50-50", "50 50", "fifty-fifty", "fifty fifty", "a 50/50 chance"], ["unlikely"]],
  ["This spinner has 5 equal parts", ["not likely", "it is not likely", "it's not likely"], ["likely", "not unlikely"]],
  ["A spinner has 5 equal parts with the letters A, B,", ["not likely", "it is not likely"], ["likely"]],
  ["Each circle in a picture graph stands for 4 students.", ["4 and a half", "four and a half", "4.5", "4 1/2"], ["5 and a half", "four and a quarter"]]];
const lBad = LAST.flatMap(([t, yes, no]) => { const q = typed.find(z => z.q.startsWith(t)); if (!q) return [`missing: ${t}`];
  return [...yes.filter(f => app.markAnswer(f, q) !== "right").map(f => `${q.id} "${f}" ${app.markAnswer(f, q)}`), ...no.filter(f => app.markAnswer(f, q) === "right").map(f => `${q.id} "${f}" right`)]; });
ok(!lBad.length, `student forms (PR #34 last alts): ${LAST.reduce((n, x) => n + x[1].length + x[2].length, 0)} forms: "3" and "3 oclock" for 3:00 ("2:00" wrong); "1 hour 40", "1h40m", "1 h 40 m", "1 hour and 40 min" for 1 h 40 min under strict units ("1 h 40 h" wrong); 50/50, fifty-fifty for an even chance; "not likely" for unlikely; "four and a half" for 4.5` + (lBad.length ? " — " + lBad.slice(0, 4).join(", ") : ""));
const qs4 = byQ("Write 40 mm in centimetres."), qj = byQ("How much water is in this jug?");
ok(qs4 && loose.markAnswer("4 mm", qs4) === "right" && qj && loose.markAnswer("350 L", qj) === "right", "deliberate fault: s2 without strictUnits would accept \"4 mm\" for 4 cm and \"350 L\" for 350 mL (the strict checks above catch them)");
const col = [];
for (const u of U) for (const l of ["L1", "L2"]) { const g = u.questionPool.filter(q => q.s === l);
  for (const q of g) for (const o of g) { if (q === o || !app.isCorrect(o.a, q)) continue;
    const same = [q.a, ...(q.alts || [])].some(z => app.normalise(z) === app.normalise(o.a) || (app.singleNumber(z) !== null && app.singleNumber(z) === app.singleNumber(o.a)));
    if (!same) col.push(`${u.num} ${l}: ${o.id} accepted for ${q.id}`); } }
ok(!col.length, `cross-check: within each unit and level no typed question accepts another's answer (${col.length} collisions)`);
// hints, strategies, cards
ok(Q.every(q => typeof q.h === "string" && q.h.trim().length > 10), "hints: every question has a worked hint");
ok(Q.every(q => STRAT.includes(q.strategy)), `strategy tags: every question has one of the ${STRAT.length} tags (the content map's 12, its unit strategies, Work step by step)`);
ok(U.every(u => u.concepts.length >= 3 && u.concepts.length <= 5 && u.concepts.every(c => /class="worked"/.test(c.detail) && /class="tip"/.test(c.detail))), "Summary cards: 3 to 5 per unit, each with a worked example and a common mistake");
// practice set
let pickOk = true;
for (const u of U) for (let k = 0; k < 5; k++) { const s = app.pickQuestions(u.questionPool), n = l => s.filter(q => q.s === l).length;
  if (s.length !== 15 || n("L1") !== 6 || n("L2") !== 5 || n("L3") !== 4 || new Set(s.map(q => q.id)).size !== 15) pickOk = false; }
ok(pickOk, "practice set: 15 different questions per unit, 6 L1 + 5 L2 + 4 L3 (5 draws per unit)");
// figures. A reading of a data or measuring figure is data (docs/figures-2b4.md): a bar's value, a dot plot's count, a
// table cell, a jug level, a dial reading, the end of a ruler object from 0 may be the answer and in the alt text.
const num = x => String(+x);
const readings = f => { const t = f.t, out = [];
  if (t === "column" || t === "picture") out.push(...f.vals.map(num), ...f.cats);
  if (t === "dotplot") out.push(...Object.keys(f.counts), ...Object.values(f.counts).map(String));
  if (t === "freqtable") out.push(...f.rows.flat().map(String));
  if (t === "twoway") out.push(...f.cells.flat().map(String), ...f.rows, ...f.cols);
  if (t === "jug") out.push(f.unit === "L" ? num(f.level / 1000) : num(f.level));
  if (t === "dial") out.push(num(f.val));
  if (t === "ruler") out.push(...f.objs.filter(o => +o.from === 0).map(o => num(o.to)));
  return out.map(s => s.toLowerCase()); };
const figs = Q.filter(q => q.fig);
const figBad = figs.flatMap(q => { try { const s = app.renderFig(q.fig), alt = (app.figAlt(q.fig) || "").replace(/\u202f/g, "").replace(/\b(vertex|side) \d+|with \d+ sides/g, ""), raw = q.mc ? q.mc[MCL.indexOf(q.a)] : q.a;
    const ans = String(raw).replace(/\u202f/g, "").replace(/ ?(cm³|cm²|m²|mL|cm|mm|kg|g|L|m)$/, "");
    const out = []; if (!/<svg|<table/.test(s) || /NaN|undefined/.test(s)) out.push(`${q.id}: not drawn`);
    const named = new RegExp("(^|[^\\w])" + ans.replace(/[.$/]/g, "\\$&") + "(?![\\w])").test(q.q);   // a labelled choice the question names ("a or b?")
    const read = readings(q.fig).includes(ans.toLowerCase());
    if (q.fig.t !== "clock" && !named && !read && new RegExp("(^|[^\\d.])" + ans.replace(/[.$/]/g, "\\$&") + "(?![\\d])").test(alt)) out.push(`${q.id}: the answer ${ans} is in the alt text`);
    if (!/^(R|H)$/.test(q.fig.need)) out.push(`${q.id}: need ${q.fig.need}`);
    return out; } catch (e) { return [`${q.id}: ${e.message}`]; } });
const FT = ["numberline", "fraction", "gridmap", "angpoint", "clock", "polygon", "squares", "rectilinear", "circle",
  "ruler", "jug", "dial", "cubes", "net", "column", "picture", "dotplot", "twoway", "freqtable"];
const byT = FT.map(t => [t, figs.filter(q => q.fig.t === t).length]).filter(([, n]) => n);
ok(figs.length >= 100 && figs.every(q => FT.includes(q.fig.t)) && !figBad.length, `figures: ${figs.length} figures of existing types only (${byT.map(([t, n]) => t + " " + n).join(", ")}), each drawn with no error, R or H, the answer not in its alt text (a clock's numbers are its scale; a labelled choice the question names; a reading of a data or measuring figure)` + (figBad.length ? " — " + figBad.join("; ") : ""));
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
if (base !== null) { const st = stable(ids.slice(1).concat(["s2-0000000"]), base); ok(st.gone.length === 1, "deliberate fault: a changed ID is caught by the stability check"); }
else ok(stable(ids.slice(1), CONTENT, new Map()).gone.length === 1, "deliberate fault: a changed ID is caught by the stability check (run against this branch's own content/s2.js)");
// the base for this fault is a synthetic "before" main: a copy of this content with every listed replacement put back to
// its old text (from the "3a-3 changes" table), so it holds the old IDs whether or not the base ref already has the new ones
{ const rows = [...CH.matchAll(/^\| `(s2-[0-9a-z]{7})` → `(s2-[0-9a-z]{7})` \| [^|]* \| [^|]* \| ([^|]*?) \| ([^|]*?) \|/gm)];
  let before = CONTENT;
  rows.forEach(([, , n, oldQ]) => { const q = qById.get(n), from = '"q":' + JSON.stringify(q ? q.q : ""), to = '"q":' + JSON.stringify(oldQ);
    if (q && !q.idq && before.split(from).length === 2) before = before.replace(from, () => to); });
  const bIds = unitsOf(before).flatMap(u => u.questionPool.map(idOf)), bSet = new Set(bIds);
  const synthOk = rows.length === REPL.size && [...REPL].every(([o, n]) => bSet.has(o) && !bSet.has(n)) && stable(ids, before).gone.length === 0;
  const st = stable(ids, before, new Map([...REPL].slice(1)));
  ok(synthOk && st.gone.length === 1 && st.gone[0] === [...REPL][0][0], "deliberate fault: a replacement missing from \"3a-3 changes\" is caught by the stability check (against a synthetic \"before\" main with the old IDs put back)"); }
if (base !== null) ok(sameOld(CONTENT.replace('"Whole numbers to 9 999"', '"Whole numbers to 9999"').replace("How many lines of symmetry", "How many lines of symmetry exactly"), base).length >= 1
  && sameOld(CONTENT.replace('"Whole numbers to 9 999"', '"Whole numbers to 9999"'), base).join() === "unit 1", "deliberate fault: a changed unit 1 is caught by the units 1–16 check");
else ok(true, "deliberate fault: a changed unit 1 (skipped: no base content/s2.js)");
const { A: hidden } = boot(code.replace(/(\{id:'s2',[^}]*?)ready:true/, "$1ready:false"));
ok(visibleBad(hidden).length === 3, "deliberate fault: s2 made not ready again is caught (it would be missing from readyCourses, the picker and the Parent view)");
done();
})().catch(e => { ok(false, "the test threw: " + (e && e.stack || e)); done(); });
