// Stage 3 course bank (Phase 3b-1: units 1-8, 3b-2: units 9-16, 3b-3: units 17-24 and s3 made visible) as the app sees it:
// content/s3.js loaded through registerCourseContent (docs/courses-design.md Part 4, docs/s3-questions-review.md). Registry
// (s3 after s2, ready: true, keypad: false, strictUnits, strictPercent and strictMeasures: true), visible (in readyCourses,
// the picker after s2 and before s4 and Year 9, and the Parent view for a student with s3 data; a saved courseCurrent of s3 opens it; no code names s3), counts,
// units, strands, parts and years, IDs ("s3-" + hashId("s3|" + q), unique, no Year 9 ID, equal to the review list; every ID
// of the base ref's content/s3.js still here), multiple choice (every L3, 5 different options, key A-E, keys 5-14 per letter
// over the 48 of each phase and 22-36 over all 144, never marked from typed text), every answer and alt accepted, the student
// forms of every typed question (numbers, negatives, decimals, percentages, money, rounding, mixed numbers, angles, points;
// Phase 3b-3: areas, volumes, capacities and masses with their units, durations, 12- and 24-hour times, probabilities, half
// symbols), strict units and the 3b-3 measures (hectares, cubic metres, kilolitres, tonnes; a bare number only in the
// answer's own unit), the "%" rule (a typed "%" must be the answer's; a bare number is not right only through a "%" form),
// the clock rule, Year 9, s4 and s2 marked exactly as by the base ref's page, cross-check collisions within each unit and
// level = 0, hints, strategy tags, Summary cards, the practice set (6 L1 + 5 L2 + 4 L3), every figure drawn with no error
// and the answer not in its alt text (a reading of the figure aside); units 1-16 byte-identical to the base ref; grids and
// angles as in 3b-2. Deliberate faults: a duplicate ID, a wrong key, two equal options, a wrong level count, a reworded
// question (against a synthetic main), s3 made not ready again, the s3 entry without strictPercent or strictMeasures, an
// unknown angle labelled with its size, a grid point labelled with its coordinates, a changed unit 1-16 question.
// The base ref: S3_BASE_REF if set, else origin/main. Every check here must pass with the base ref before and after a merge.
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
// ---------- registry and visible (Phase 3b-3: s3 is offered after s2)
ok(C && C.ready === true && C.title === "Years 5–6 Review" && C.navTitle === "Years 5–6" && C.short === "Years 5–6" && C.file === "content/s3.js" && C.unitWord === "units"
  && C.keypad === false && C.strictUnits === true && C.strictPercent === true && C.strictMeasures === true && app.COURSES.map(c => c.id).filter(x => x !== "y10").join() === "y9,s4,s2,s3",
  "registry: s3 after s2, \"Years 5–6 Review\" (short \"Years 5–6\"), from content/s3.js, ready: true, keypad: false, strictUnits, strictPercent and strictMeasures: true");
const visibleBad = A => {
  const out = [], c = A.courseById("s3");
  if (A.readyCourses().map(x => x.id).filter(x => x !== "y10").join() !== "s2,s3,s4,y9") out.push("readyCourses is " + A.readyCourses().map(x => x.id).join());
  const chips = [...A.coursePickHtml().matchAll(/data-course="([a-z0-9]+)"/g)].map(m => m[1]);
  if (chips.filter(x => x !== "y10").join() !== "s2,s3,s4,y9" || !/>Years 5–6</.test(A.coursePickHtml())) out.push("picker chips " + chips.join());
  if (!A.parentCourses({ courses: { s3: { progress: { 1: true } } } }).includes(c)) out.push("not in the Parent view for a student with s3 data");
  if (A.parentCourses({}).map(x => x.id).join() !== "y9") out.push("in the Parent view for a student without s3 data");
  return out;
};
ok(!visibleBad(app).length, "visible: s3 is in readyCourses and the course picker (Years 3–4, Years 5–6, Years 7–8, Year 9: youngest first), and in the Parent view only for a student with s3 data" + (visibleBad(app).length ? " — " + visibleBad(app).join("; ") : ""));
ok(timers.length === 1 && app.ACTIVE.id === "y9", "visible: a saved courseCurrent of s3 schedules the switch to s3 at start-up (Year 9 shows until it loads)");
timers[0]();
await wait(40);
ok(app.ACTIVE.id === "s3" && app.CHAPTERS.length === 24, `visible: the start-up switch opens s3 with its 24 units (${app.ACTIVE.id}, ${app.CHAPTERS.length})`);
// Year 9, s4 and s2 as before: no saved course opens Year 9; a saved s4 or s2 schedules its switch; none has the new field
{ const a = boot(code, {}), b = boot(code, { courseCurrent: "s4" }), d = boot(code, { courseCurrent: "s2" }), [y9, s4, s2] = ["y9", "s4", "s2"].map(id => a.A.courseById(id));
  ok(a.timers.length === 0 && a.A.ACTIVE.id === "y9" && b.timers.length === 1 && d.timers.length === 1 && y9.ready && s4.ready && s2.ready
    && ![y9, s4, s2].some(c => "strictMeasures" in c || "strictPercent" in c) && !("strictUnits" in y9) && !("strictUnits" in s4) && s2.strictUnits === true,
    "Year 9, s4 and s2 as before: no saved course opens Year 9 with no switch; a saved s4 or s2 schedules its switch; none has strictPercent or strictMeasures"); }
ok(!/courseById\('s3'\)|ACTIVE\.id[!=]==='s3'/.test(code) && /if\(!c\|\|!c\.ready\|\|c===ACTIVE\|\|courseBusy\)return false;/.test(code)
  && /const c=courseById\(localGet\('courseCurrent'\)\);if\(c&&c\.ready/.test(code) && /if\(!c\|\|!c\.ready\)continue;/.test(code),
  "visible like s2: no code names s3, so saving, syncing, the daily goal and the Parent view treat s3 as they treat s2 (every route checks only ready)");
// the Year 9, s4 and s2 questions (for the "%" rule and side-by-side checks below); Year 9 from a page that opens Year 9
const y9app = boot(code, {}).A, Y9Q = y9app.CHAPTERS.flatMap(ch => ch.questionPool);
const courseQs = (rel, cid) => { let us = []; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, rel), "utf8"))(x => { us = x.units; });
  return us.flatMap(u => u.questionPool).map(q => Object.assign({}, q, { id: cid + "-" + app.hashId(cid + "|" + (q.idq || q.q)) })); };
const S4Q = courseQs("content/s4.js", "s4"), S2Q = courseQs("content/s2.js", "s2");

// ---------- content
if (!C.loaded) new Function("registerCourseContent", CONTENT)(app.registerCourseContent);
app.useCourse(C);
const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
const STRAT = ["Working backwards", "Bar model", "List systematically", "Spot the structure", "Draw a diagram", "Guess and check", "Convert units first",
  "Count in layers / Visualise", "Count the opposite", "Write an equation", "Use a formula", "Use the complement",
  "Number line", "Think about the remainder", "Scaling", "Work step by step", "Use the same-size whole", "Visualise", "Count systematically",
  "Balance reasoning", "Read the scale", "Find the missing value", "Use the fraction",
  "Lowest common multiple", "Simplify before calculating",      // Phase 3b-1: the map's unit strategies of units 7 and 8
  "Benchmark fractions",                                          // Phase 3b-2: the map's unit strategy of unit 10
  "Subtract areas", "Split and rearrange", "Displacement", "Unit rate", "Find the rate", "Expected = probability × trials"];   // Phase 3b-3: units 17-24
const TITLES = ["Numbers of any size; rounding", "Integers", "Decimals to 3 places", "Fractions, decimals, percentages; % of a quantity",
  "Adding and subtracting numbers of any size", "Decimals and problem solving", "Factors, multiples, primes; written methods",
  "Larger numbers and decimals (multiplying and dividing)",
  "Number sentences; order of operations", "Comparing; same-denominator addition", "Related denominators; fraction of a quantity",
  "Coordinates (first quadrant)", "Coordinates (four quadrants)", "Length, perimeter and metric units", "Angles", "Properties and transformations",
  "Area of rectangles", "Area of parallelograms and triangles", "Prisms, pyramids and nets", "Volume and capacity", "Mass",
  "12- and 24-hour time; duration", "Graphs with scales; line graphs and timelines", "Chance experiments; probability from 0 to 1"];
const OUTC = ["MA3-RN-01", "MA3-RN-01", "MA3-RN-02", "MA3-RN-03", "MA3-AR-01", "MA3-AR-01", "MA3-MR-01", "MA3-MR-01",
  "MA3-MR-02", "MA3-RQF-01", "MA3-RQF-01, MA3-RQF-02", "MA3-GM-01", "MA3-GM-01", "MA3-GM-02", "MA3-GM-03", "MA3-2DS-01",
  "MA3-2DS-02", "MA3-2DS-03", "MA3-3DS-01", "MA3-3DS-02", "MA3-NSM-01", "MA3-NSM-02", "MA3-DATA-01, MA3-DATA-02", "MA3-CHAN-01"];
const PART = ["A", "B", "A", "B", "A", "B", "A", "B", "B", "A", "B", "A", "B", "A/B", "A/B", "A/B", "A", "B", "A/B", "A/B", "A/B", "A/B", "A/B", "A/B"], YEAR = { A: "Year 5", B: "Year 6", "A/B": "Years 5–6" };
const STRAND = i => i < 11 ? "Number and algebra" : i < 22 ? "Measurement and space" : "Statistics and probability";
const NU = TITLES.length, NQ = NU * 22;
const countsOk = units => units.length === NU && units.every(u => ["L1", "L2", "L3"].every((l, i) => u.questionPool.filter(q => q.s === l).length === [8, 8, 6][i]));
ok(countsOk(U) && Q.length === NQ, `counts: ${NU} units × (8 L1 + 8 L2 + 6 L3) = ${NQ} questions (${Q.length})`);
ok(U.map(u => u.title).join("|") === TITLES.join("|") && U.map(u => u.part).join() === PART.join() && U.every(u => u.year === YEAR[u.part]) && U.map(u => u.id).join() === TITLES.map((t, i) => i + 1).join()
  && U.every((u, i) => u.num === "Unit " + (i + 1) && u.outcome === OUTC[i] && u.strand === STRAND(i)),
  "units: units 1–24 in order with the content map's titles, outcomes, strands (1–11 Number and algebra, 12–22 Measurement and space, 23–24 Statistics and probability), parts (A, B, A/B) and years (Year 5, Year 6, Years 5–6)");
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
// units 1-16 byte-identical to the base ref (each unit's whole JSON: questions, answers, alts, options, keys, hints,
// figures, cards; Phase 3b-2: units 1-8, 3b-3: 1-16); skipped with a note while the base has no content/s3.js
const EARLIER = Array.from({ length: 16 }, (_, i) => i + 1);
const same18 = (now, baseText) => { const b = unitsOf(baseText);
  const noCards = u => JSON.stringify({ ...u, concepts: 0 });   // s3-summary-cards: the Summary cards are compared in s3-cards.test.js
  return EARLIER.filter(n => noCards(now.find(u => u.id === n)) !== noCards(b.find(u => u.id === n))); };
if (base === null) ok(true, `units 1–16 unchanged: ${ref} has no content/s3.js: skipped`);
else { const ch = same18(unitsOf(CONTENT), base); ok(!ch.length, `units 1–16 unchanged: every question, answer, alt, option, key, hint and figure of units 1–16 is byte-identical to ${ref}'s content/s3.js` + (ch.length ? " — changed: " + ch.join(", ") : "")); }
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
const keyOf = us => Object.fromEntries(MCL.map(L => [L, us.flatMap(u => u.questionPool).filter(q => q.mc && q.a === L).length]));
const PHASES = [[1, 8], [9, 16], [17, 24]], nmc = Q.filter(q => q.mc).length;
const keys = keyOf(U), kph = PHASES.map(([a, b]) => keyOf(U.filter(u => u.id >= a && u.id <= b))), k116 = keyOf(U.filter(u => u.id <= 16));
const sum = k => Object.values(k).reduce((a, b) => a + b, 0), kt = k => MCL.map(L => L + " " + k[L]).join(", ");
const phaseOk = ks => ks.every(k => sum(k) === 48 && Object.values(k).every(n => n >= 5 && n <= 14));
ok(phaseOk(kph), "key spread: each of A–E is the key 5 to 14 times across the 48 L3 questions of each phase (" + PHASES.map(([a, b], i) => `units ${a}–${b}: ${kt(kph[i])}`).join("; ") + ")");
ok(Object.values(k116).every(n => n >= 14 && n <= 24), `key spread: units 1–16 as in Phase 3b-2, each of A–E 14 to 24 times over their 96 (${kt(k116)})`);
ok(nmc === 144 && Object.values(keys).every(n => n >= 22 && n <= 36), `key spread: each of A–E is the key 22 to 36 times across all ${nmc} L3 questions (${kt(keys)})`);
ok(Q.filter(q => q.mc).every(q => [q.a, ...q.mc, "A", "B"].every(t => app.markAnswer(t, q) === "wrong")), "multiple choice: typed text is never marked right (an option, its letter or the key)");
// marking
const typed = Q.filter(q => !q.mc);
const notAcc = typed.flatMap(q => [q.a, ...(q.alts || [])].filter(z => app.markAnswer(z, q) !== "right").map(z => `${q.id} "${z}"`));
ok(!notAcc.length, `marking: every typed answer and alt is right (${typed.length} questions, ${typed.reduce((n, q) => n + 1 + (q.alts || []).length, 0)} forms)` + (notAcc.length ? " — not: " + notAcc.slice(0, 4).join(", ") : ""));
// student forms of every typed question: true = right, false = not right, "unit" = "Check the unit." (strict units)
const OU = { m: "cm", km: "m", cm: "mm", mm: "cm", kg: "g", g: "kg", L: "mL", mL: "L", s: "min" };
const strip = s => s.replace(/\u202f/g, "");
// Phase 3b-3: the measures of units 17-24 (docs/marking-3b3.md). OU3 is a unit of another kind (or another size) that is
// never right for the amount; "Check the unit." or wrong, never right
const OU3 = { "cm²": "cm", "m²": "m", "km²": "km", ha: "m²", "cm³": "cm²", "m³": "m²", kL: "L", t: "kg" };
const ASC = { "cm²": "cm2", "m²": "m2", "km²": "km2", "cm³": "cm3", "m³": "m3" };
const gcd = (a, b) => b ? gcd(b, a % b) : a, dec = (p, d) => { let n = d; for (const f of [2, 5]) while (n % f === 0) n /= f; return n === 1 ? String(+(p / d).toFixed(6)) : null; };
const forms3 = q => { const a = String(q.a), v = strip(a), out = []; let m;
  if (q.kind === "time") { const t = v.match(/^(\d{1,2})[:.](\d{2})(?: (am|pm))?$/), hh = +t[1], mm = t[2];
    if (q.clock === 24) { const ap = hh < 12 ? "am" : "pm", h12 = hh % 12 || 12;
      out.push([a, true], [t[1] + mm, true], [`${t[1]} ${mm}`, true], [`${a} hours`, true], [`${t[1]}${mm} hours`, true], [`${t[1]}.${mm}`, true], [`${h12}:${mm} ${ap}`, false], [`${h12}:${mm}${ap}`, false]);
      if (hh > 12) out.push([`${h12}:${mm}`, false]);
      if (hh === 0) out.push([`24:${mm}`, false]);
      if (+mm < 59) out.push([`${t[1]}:${String(+mm + 1).padStart(2, "0")}`, false]); return out; }
    const ap = t[3], o24 = String(ap === "pm" ? (hh % 12) + 12 : hh % 12).padStart(2, "0");
    return [[a, true], [`${hh}:${mm}${ap}`, true], [`${hh}.${mm} ${ap}`, true], [`${hh}:${mm} ${ap[0]}.m.`, true], [`${hh}:${mm} ${ap.toUpperCase()}`, true],
      [`${o24}:${mm}`, false], [`${o24}${mm}`, false], [`${hh}:${mm}`, false], [`${hh}:${mm} ${ap === "am" ? "pm" : "am"}`, false]]; }
  if ((m = v.match(/^(\d+) h (\d+) min$/))) { const H = +m[1], M = +m[2], hw = H === 1 ? "hour" : "hours";
    return [[a, true], [`${H} ${hw} ${M} minutes`, true], [`${H}h ${M}min`, true], [`${H} hr ${M} min`, true], [`${H * 60 + M} minutes`, true],
      [`${H}.${M} h`, false], [`${H + 1} h ${M} min`, false], [`${M} h ${H} min`, false], [`${H * 60 + M} hours`, false]]; }
  if ((m = v.match(/^(\d+) minutes$/))) return [[a, true], [`${m[1]} min`, true], [`${m[1]} mins`, true], [m[1], true], [`${m[1]} hours`, false], [`${+m[1] + 1} minutes`, false]];
  if ((m = v.match(/^([\d.]+) (cm²|m²|km²|ha|cm³|m³|kL|t)$/))) { const n = m[1], u = m[2];
    out.push([a, true], [n + u, true], [n, true], [`${+n + 1} ${u}`, false], [`${n} ${OU3[u]}`, false]);
    if (ASC[u]) out.push([`${n} ${ASC[u]}`, true]);
    if (u === "ha") out.push([`${n} hectares`, true]);
    if (u === "t") out.push([`${n} tonnes`, true], [`${n} m`, false], [`${n} min`, false]);
    if (+n >= 1000) out.push([n.replace(/\B(?=(\d{3})+$)/g, ","), true], [`${n.replace(/\B(?=(\d{3})+$)/g, " ")} ${u}`, true]);
    return out; }
  if (q.strategy && /^\d+\/\d+$/.test(v) && /probability|chance/i.test(q.q)) { const [p, d] = v.split("/").map(Number), dd = dec(p, d);
    out.push([a, true], [`${p}/${d}`.replace("/", " / "), true], [a + "%", false], [`${p + 1}/${d}`, false], [`${d}/${p}`, p !== d ? false : true]);
    if (q.form !== "fraction") { if (dd) out.push([dd, true]);
      if (dd && Number.isInteger(p * 100 / d * 1000)) { const pc = String(+(p * 100 / d).toFixed(3)); out.push([pc + "%", true], [pc + " per cent", true], [pc, false]); }
      if (p < d) out.push([`${p} in ${d}`, true]); }
    out.push([`${2 * p}/${2 * d}`, q.simplest ? false : true]); return out; }
  return null; };
// Phase 3b-3 strictMeasures: the number of an alt in another unit, typed bare, is not right ("0.65" for 650 mL with the
// alt "0.65 L"; "850" for 0.85 m with the alt "850 mm")
const MU = /^([\d\u202f.]+) ?(km²|cm²|m²|ha|cm³|m³|kL|mL|L|kg|g|t|km|cm|mm|m)$/;
const bareOther = q => { const m = strip(String(q.a)).match(MU); if (!m) return [];
  return [...new Set((q.alts || []).map(z => strip(z).match(MU)).filter(x => x && x[2] !== m[2] && +x[1] !== +m[1]).map(x => x[1]))].map(n => [n, false]); };
const forms = q => [...forms0(q), ...bareOther(q)];
const forms0 = q => { const a = String(q.a), out = [], v = strip(a), f3 = forms3(q); if (f3) return f3;
  if (q.kind === "word") return [[a, true], ...(q.accept || []).map(z => [z, true])];   // a word answer: its own accepted forms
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
  if (/^\d+\.5$/.test(v) && (q.alts || []).some(z => / and a half$/.test(z))) { const w = v.split(".")[0];   // Phase 3b-3: a half symbol
    return [[a, true], [`${w} 1/2`, true], [`${w}½`, true], [`${w} and a half`, true], [w, false], [String(+v + 1), false], [String(+v * 2), false]]; }
  m = a.match(/^(\d+) (\d+)\/(\d+)$/);                       // a mixed number: 1 2/9, "1 and 2/9"; another value wrong
  if (m) return [[a, true], [`${m[1]} and ${m[2]}/${m[3]}`, true], [`${m[1]} ${+m[2] + 1}/${m[3]}`, false], [`${m[2]}/${m[3]}`, false]];
  m = a.match(/^([\d\u202f]+)°$/);                              // an angle: 120, 120°, 120 °, 120 degrees, 120 deg; 121° and 120% wrong
  if (m) { const n = strip(m[1]); return [[a, true], [n, true], [n + " °", true], [n + " degrees", true], [n + " deg", true], [(+n + 1) + "°", false], [n + "%", false], [n + " cm", "unit"]]; }
  m = a.match(/^\((−?\d+), (−?\d+)\)$/);                       // a point: (3, −2), (3,-2), 3, -2, (3 , -2); swapped and (3, 2) wrong
  if (m) { const h = z => z.replace("−", "-"), [x, y] = [m[1], m[2]];
    out.push([a, true], [`(${h(x)},${h(y)})`, true], [`${h(x)}, ${h(y)}`, true], [`(${h(x)} , ${h(y)})`, true], [`${x}, ${y}`, true], [h(x), false]);
    if (x !== y) out.push([`(${y}, ${x})`, false], [`(${h(y)},${h(x)})`, false], [`${h(y)}, ${h(x)}`, false]);
    if (/−/.test(a)) out.push([`(${x.replace("−", "")}, ${y.replace("−", "")})`, false]);
    return out; }
  if (/^−\d/.test(v)) { const p = v.slice(1); out.push([v, true], ["-" + p, true], ["–" + p, true], ["negative " + p, true], ["minus " + p, true], [p, false]); }
  if (/^\d{4,}$/.test(v)) out.push([v, true], [v.replace(/\B(?=(\d{3})+$)/g, " "), true], [v.replace(/\B(?=(\d{3})+$)/g, ","), true], [a, true]);
  if (/^0\.\d+$/.test(v)) out.push([v, true], [v.slice(1), true]);
  if (/^\d+\.\d{1,2}$/.test(v) && !/decimal place/.test(q.q)) out.push([v + "0", true]);
  if (/^\d+(\.\d+)?$/.test(v)) out.push([String(+v + 1), false], [v + "%", false]);
  if (/^Round \d/.test(q.q)) { const n = q.q.match(/^Round ([\d\u202f]+) /)[1].replace(/\u202f/g, ""); out.push([n, false], [n.replace(/\B(?=(\d{3})+$)/g, " "), false]); }
  return out; };
const want = (r, w) => w === "unit" ? r === "unit" : (r === "right") === w;
{ const t3 = typed.filter(q => q.unitId > 16 || U.findIndex(u => u.questionPool.includes(q)) >= 16), k3 = t3.filter(q => forms3(q)), n3 = k3.reduce((n, q) => n + forms3(q).length, 0);
  const b3 = k3.flatMap(q => forms3(q).filter(([f, w]) => !want(app.markAnswer(f, q), w)).map(([f, w]) => `${q.id} "${f}" ${app.markAnswer(f, q)}, wanted ${w}`));
  const kinds = { time24: k3.filter(q => q.clock === 24).length, time12: k3.filter(q => q.clock === 12).length, measure: k3.filter(q => /(cm²|m²|ha|cm³|m³|kL| t)$/.test(q.a)).length,
    duration: k3.filter(q => / min(utes)?$/.test(q.a)).length, probability: k3.filter(q => /^\d+\/\d+$/.test(q.a)).length };
  ok(n3 > 150 && !b3.length && Object.values(kinds).every(n => n > 0), `student forms (Phase 3b-3): ${n3} forms of ${k3.length} questions of units 17–24 (` + Object.entries(kinds).map(([k, n]) => `${k} ${n}`).join(", ")
    + `): 17:40, 1740, 17 40, "17:40 hours" right and 5:40 pm wrong for a 24-hour time; 8:25am, 8.25 am, 8:25 a.m. right and 08:25, 8:25 and 8:25 pm wrong for a 12-hour time; "1 hour 45 minutes", "105 minutes" right and 1.45 h wrong; 6 ha, 6 hectares, 6 right and 6 m² wrong; 5 t, 5 tonnes right and 5 kg, 5 m, 5 min wrong; 3/8, 0.375, 37.5%, "3 in 8", 6/16 right and 37.5, 3/8% wrong`
    + (b3.length ? " — " + b3.slice(0, 4).join("; ") : "")); }
const fbad = typed.flatMap(q => forms(q).filter(([f, w]) => !want(app.markAnswer(f, q), w)).map(([f, w]) => `${q.id} "${f}" ${app.markAnswer(f, q)}, wanted ${w}`));
const nForms = typed.reduce((n, q) => n + forms(q).length, 0);
ok(nForms > 600 && !fbad.length, `student forms: ${nForms} forms of all ${typed.length} typed questions marked as expected (4 307, 4,307; −5, -5, –5, negative 5, minus 5, and 5 wrong; .5 and 0.50; 25%, 25 percent, 25 per cent, 25, and 0.25 or 0.25% wrong; $5.75, 5.75; the rounded value only; "<answer>%" wrong; another unit "Check the unit.")` + (fbad.length ? " — " + fbad.slice(0, 4).join("; ") : ""));
// PR #37 last alts (alts only, no marker change): [question text, right forms, wrong forms]
const LAST = [
  ["In which quadrant is the point (−5, 7)?", ["2", "quadrant 2", "quadrant two", "the 2nd quadrant", "the second quadrant", "2nd quadrant", "second"], ["3", "third", "first"]],
  ["Use the grid. Which point is at (6, 3)?", ["point B", "Point B", "B"], ["point C", "C"]],
  ["Use the grid. Which point is at (3, −2)?", ["point B", "Point B", "B"], ["point C", "F"]],
  ["Use the grid. Which point is 3 units right of point D and 2 units up?", ["point E", "Point E"], ["point C"]],
  ["Use the grid. Which point is in the third quadrant?", ["point C", "Point C"], ["point A"]],
  ["A triangle has exactly two equal sides. What type of triangle is it?", ["isoceles", "isoceles triangle", "an isoceles triangle"], ["scalene"]],
  ["A triangle has angles of 90°, 45° and 45°. What type of triangle is it, by its sides?", ["isoceles", "isoceles triangle", "an isoceles triangle"], ["scalene"]],
  ["A shape slides 3 squares to the right without turning. What is this transformation called?", ["translated"], ["reflected", "rotated"]],
  ["A shape is flipped over a line to make its mirror image. What is this transformation called?", ["reflected"], ["translated", "rotated"]],
  ["A square is cut along one of its diagonals. What two shapes are made?", ["two right angled triangles", "2 right angled triangles", "two right-angled triangles",
    "2 isosceles triangles", "two isosceles triangles", "2 right-angled isosceles triangles"], ["squares", "rectangles"]],
  ["Which is longest: 0.8 m, 85 cm or 790 mm?", ["0.85 m", "0.85m", "850 mm", "850mm"], ["0.8 m", "790 mm"]]];
const lBad = LAST.flatMap(([t, r, w]) => { const q = typed.find(x => x.q === t); if (!q) return [`missing: ${t}`];
  return [...r.map(f => [f, true]), ...w.map(f => [f, false])].filter(([f, want]) => (app.markAnswer(f, q) === "right") !== want).map(([f, want]) => `${t.slice(0, 30)} "${f}" ${app.markAnswer(f, q)}, wanted ${want}`); });
ok(!lBad.length, `student forms (PR #37 last alts): ${LAST.reduce((n, x) => n + x[1].length + x[2].length, 0)} forms: "2", "quadrant two", "the 2nd quadrant" right and "3" wrong for the second quadrant; "point B" right and "point C" wrong when B is the answer; "isoceles"; "translated", "reflected"; two right-angled or isosceles triangles; 0.85 m and 850 mm for 85 cm` + (lBad.length ? " — " + lBad.slice(0, 4).join("; ") : ""));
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
// Phase 3b-3: Year 9, s4 and s2 are marked exactly as by the base ref's page. Every typed question's answer and alts, each
// also with "%", " per cent", a unit of every kind (" m", " t", " h", " ha", " m³", " kL", " min") and in 12- and 24-hour forms,
// marked by both pages: no result may differ (skipped with a note if the base ref has no index.html)
{ let bh = null; try { bh = execSync(`git show ${process.env.S3_BASE_REF || "origin/main"}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {}
  if (bh === null) ok(true, "side by side: the base ref has no index.html (skipped)");
  else { const bcode = [...bh.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, ""), B = boot(bcode, {}).A;
    const SUF = ["", "%", " per cent", " m", " t", " h", " ha", " m³", " kL", " min", " hours", " am", " pm"];
    const diff = [], all = [...Y9Q, ...S4Q, ...S2Q].filter(q => !q.mc); let n = 0;
    for (const q of all) for (const z of [q.a, ...(q.alts || [])]) for (const f of [...SUF.map(s => z + s), z.replace(/:/g, ""), z + "0"]) { n++;
      const r1 = app.markAnswer(f, q), r0 = B.markAnswer(f, q); if (r1 !== r0) diff.push(`${q.id} "${f}" ${r0} → ${r1}`); }
    ok(all.length > 1000 && !diff.length, `side by side: ${n} forms of ${all.length} typed Year 9, s4 and s2 questions marked by this page exactly as by ${process.env.S3_BASE_REF || "origin/main"}'s page` + (diff.length ? " — " + diff.slice(0, 4).join("; ") : "")); } }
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
ok(Q.every(q => STRAT.includes(q.strategy)), `strategy tags: every question has one of the ${STRAT.length} tags (the s2 list and the map's unit strategies of 3b-1, 3b-2 and 3b-3)` + (Q.some(q => !STRAT.includes(q.strategy)) ? " — " + [...new Set(Q.filter(q => !STRAT.includes(q.strategy)).map(q => q.strategy))].join(", ") : ""));
ok(U.every(u => u.concepts.length >= 3 && u.concepts.length <= 5 && u.concepts.every(c => /class="worked"/.test(c.detail) && /class="tip"/.test(c.detail))), "Summary cards: 3 to 5 per unit, each with a worked example and a common mistake");
// practice set
let pickOk = true;
for (const u of U) for (let k = 0; k < 5; k++) { const s = app.pickQuestions(u.questionPool), n = l => s.filter(q => q.s === l).length;
  if (s.length !== 15 || n("L1") !== 6 || n("L2") !== 5 || n("L3") !== 4 || new Set(s.map(q => q.id)).size !== 15) pickOk = false; }
ok(pickOk, "practice set: 15 different questions per unit, 6 L1 + 5 L2 + 4 L3 (5 draws per unit)");
// figures
const figs = Q.filter(q => q.fig);
// unit 15: every angle drawn to scale (within 1°), a given angle labelled with its size, the unknown with a letter or "?"
// (never its size), and the answer not a label
const angBad = q => { const f = q.fig, n = f.rays.length, out = [], val = String(q.mc ? q.mc[MCL.indexOf(q.a)] : q.a).replace(/°$/, "");
  (f.labels || []).forEach((l, i) => { if (l == null) return; const size = ((f.rays[(i + 1) % n] - f.rays[i]) % 360 + 360) % 360 || 360, m = /^(\d+)°$/.exec(l);
    if (m && Math.abs(+m[1] - size) > 1) out.push(`${q.id}: angle ${i} labelled ${l} but drawn ${size}°`);
    if (!m && !/^([a-z]|\?)$/.test(l)) out.push(`${q.id}: label ${l}`);
    if (m && m[1] === val) out.push(`${q.id}: the answer ${l} is a label`); });
  if (!(f.labels || []).some(l => l && /^([a-z]|\?)$/.test(l))) out.push(`${q.id}: no unknown angle`);
  return out; };
// what a data or measuring figure shows (Phase 3b-3): values, cells, levels, readings, points, named events, scale numbers
const READ = ["column", "picture", "dotplot", "freqtable", "jug", "dial", "line", "timeline"];
const steps = (lo, hi, st) => Array.from({ length: Math.round((hi - lo) / st) + 1 }, (_, i) => String(+(lo + i * st).toFixed(6)));
const readings = f => { const o = [];
  if (f.vals) o.push(...f.vals.map(String)); if (f.vals2) o.push(...f.vals2.map(String));
  if (f.t === "picture") o.push(...f.vals.map(v => String(v * f.per)));
  if (f.t === "dotplot") o.push(...Object.values(f.counts || {}).map(String));
  if (f.t === "freqtable") o.push(...(f.rows || []).flat().map(z => strip(String(z))));
  if (f.t === "jug" || f.t === "dial") o.push(strip(String(f.value != null ? f.value : f.level)));
  if (f.t === "column" || f.t === "dial" || f.t === "jug") o.push(...steps(0, Math.max(...(f.vals || [f.max || 0])) + (f.step || 1), f.step || 1));
  if (f.t === "line") o.push(...f.series.flatMap(s => s.pts.flat().map(String)), ...steps(f.x.from, f.x.to, f.x.step), ...steps(f.y.from, f.y.to, f.y.step));
  if (f.t === "timeline") o.push(...f.events.filter(e => e.l !== "?").map(e => String(e.at)), ...steps(f.from, f.to, f.step));
  return o; };
const figBad = figs.flatMap(q => { try { const s = app.renderFig(q.fig), alt = (app.figAlt(q.fig) || "").replace(/\u202f/g, ""), raw = q.mc ? q.mc[MCL.indexOf(q.a)] : q.a;
    const ans = strip(String(raw)).replace(/ ?(%|°C|°| (m|km|cm|mm|kg|g|L|mL|s))$/, "");
    const out = []; if (!/<svg|<table/.test(s) || /NaN|undefined/.test(s)) out.push(`${q.id}: not drawn`);
    const altD = alt.replace(/\b(ray|vertex|side) \d+|with \d+ sides/g, "x").replace(/−/g, "-").replace(/^-/, "");   // ray, side and vertex numbers are names, not values
    const named = (q.fig.t === "grid" && (q.fig.pts || []).some(p => p.n === ans)) || (q.fig.t === "net" && (q.fig.cells || []).some(c => c[2] === ans))   // a point's or a face's letter is data
      || q.fig.t === "clock" || READ.includes(q.fig.t) && readings(q.fig).includes(ans);   // Phase 3b-3: a reading of a data or measuring figure is data (as in s2)
    if (!named && new RegExp("(^|[^\\d.\\w])" + ans.replace(/[.$/()]/g, "\\$&") + "(?![\\d\\w]|\\.\\d)").test(altD) && !q.q.includes(ans)) out.push(`${q.id}: the answer ${ans} is in the alt text`);
    if (q.fig.t === "grid" && !(q.fig.read && q.fig.need === "R" && /Use the grid/.test(q.q) && q.fig.pts.every(p => p.l === p.n && /^[A-Z]$/.test(p.n)))) out.push(`${q.id}: a grid that is not a REQUIRED "Use the grid" figure with letter-only point labels`);
    if (q.fig.t === "angpoint") out.push(...angBad(q));
    if (!/^(R|H)$/.test(q.fig.need)) out.push(`${q.id}: need ${q.fig.need}`);
    return out; } catch (e) { return [`${q.id}: ${e.message}`]; } });
const FT = ["numberline", "squares", "fraction", "grid", "angpoint", "rectilinear", "ruler", "polygon", "gridmap",
  "quad", "tri", "rtri", "solid", "net", "jug", "dial", "clock", "freqtable", "column", "picture", "dotplot", "line", "timeline"];   // Phase 3b-3
const byT = FT.map(t => [t, figs.filter(q => q.fig.t === t).length]).filter(([, n]) => n);
ok(figs.length >= 3 && figs.every(q => FT.includes(q.fig.t)) && !figBad.length && U.slice(16).every(u => u.questionPool.some(q => q.fig)), `figures: ${figs.length} figures of existing types only (every unit 17–24 has some) (${byT.map(([t, n]) => t + " " + n).join(", ")}), each drawn with no error, R or H, the answer not in its alt text; every grid a REQUIRED "Use the grid" figure with letter-only labels; every angle to scale, the unknown a letter or "?"` + (figBad.length ? " — " + figBad.join("; ") : ""));
const figCheck = q => { try { const alt = app.figAlt(q.fig) || ""; return q.fig.t === "angpoint" ? angBad(q).length > 0
  : q.fig.t === "grid" ? !q.fig.pts.every(p => p.l === p.n && /^[A-Z]$/.test(p.n)) || /\(\d|\d\)/.test(alt) : false; } catch (e) { return true; } };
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
{ const b = boot(code.replace(/(\{id:'s3',[^}]*?)ready:true/, "$1ready:false"));
  ok(visibleBad(b.A).length === 3, "deliberate fault: s3 made not ready again is caught (it would be missing from readyCourses, the picker and the Parent view)"); }
{ const b = boot(code.replace("strictMeasures:true,", "")); new Function("registerCourseContent", CONTENT)(b.A.registerCourseContent); b.A.useCourse(b.A.courseById("s3"));
  const q = b.A.CHAPTERS.flatMap(u => u.questionPool).find(x => x.a === "650 mL");
  ok(code.includes("strictMeasures:true,") && q && app.markAnswer("0.65", Q.find(x => x.id === q.id)) === "unit" && b.A.markAnswer("0.65", q) === "right",
    "deliberate fault: without strictMeasures \"0.65\" would be right for 650 mL through the alt \"0.65 L\" (the student forms check catches it)"); }
{ const b = boot(code.replace("if(q.clock===24){", "if(false){")); new Function("registerCourseContent", CONTENT)(b.A.registerCourseContent); b.A.useCourse(b.A.courseById("s3"));
  const q = b.A.CHAPTERS.flatMap(u => u.questionPool).find(x => x.clock === 24 && x.a === "17:40");
  ok(code.includes("if(q.clock===24){") && q && b.A.markAnswer("5:40 pm", q) === "right" && app.markAnswer("5:40 pm", Q.find(x => x.id === q.id)) === "wrong",
    "deliberate fault: a marker without the 24-hour rule would take \"5:40 pm\" for \"Write 5:40 pm in 24-hour time.\" (the student forms check catches it)"); }
{ const b = boot(code.replace("strictPercent:true,", "")); new Function("registerCourseContent", CONTENT)(b.A.registerCourseContent); b.A.useCourse(b.A.courseById("s3"));
  const q = b.A.CHAPTERS.flatMap(u => u.questionPool).find(x => x.a === "0.4");
  ok(code.includes("strictPercent:true,") && q && b.A.markAnswer("0.4%", q) === "right", "deliberate fault: without strictPercent \"0.4%\" would be right for 0.4 (the \"%\" rule check above catches it)"); }
// Phase 3b-2 faults: an unknown angle labelled with its size; a grid point labelled with its coordinates; a changed unit 1-8 question
{ const f = clone(), q = f[14].questionPool.find(z => z.fig && z.fig.t === "angpoint" && /°$/.test(z.a) && !z.mc), i = q.fig.labels.findIndex(l => l && /^[a-z]$/.test(l));
  q.fig.labels[i] = q.a; ok(!figCheck(U[14].questionPool.find(z => z.id === q.id)) && figCheck(q), `deliberate fault: a unit 15 figure that labels the unknown angle with its size (${q.a}) is caught`); }
{ const f = clone(), q = f.flatMap(u => u.questionPool).find(z => z.fig && z.fig.t === "grid"), p = q.fig.pts[0];
  p.l = `${p.n}(${p.at[0]}, ${p.at[1]})`; ok(figCheck(q), `deliberate fault: a grid figure that labels a point with its coordinates (${p.l}) is caught`); }
{ const f = unitsOf(CONTENT); f[1].questionPool[0].h += " (changed)";
  ok(!same18(unitsOf(CONTENT), CONTENT).length && same18(f, CONTENT).join() === "2", "deliberate fault: a changed unit 1–8 question is caught by the units 1–16 check (against a synthetic main: this content)"); }
{ const f = unitsOf(CONTENT); f[13].questionPool[0].h += " (changed)";
  ok(same18(f, CONTENT).join() === "14", "deliberate fault: a changed unit 9–16 question is caught by the units 1–16 check (against a synthetic main: this content)"); }
done();
})();
