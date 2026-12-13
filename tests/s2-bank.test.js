// Stage 2 course bank (Phase 3a-1: units 1-8; Phase 3a-2: units 9-16) as the app sees it: content/s2.js loaded through
// registerCourseContent (docs/courses-design.md section 3, docs/s2-questions-review.md). Registry (s2 not ready: never
// offered, opened at start-up, or shown in the Parent view), counts, units, parts and years, IDs (unique, "s2-" +
// hashId("s2|" + q), no Year 9 or s4 ID, equal to the review list, unchanged from the base ref's content/s2.js), units 1-8
// exactly as in the base ref (questions, answers, options, keys, hints, cards), multiple choice (every L3, 5 different
// options, key A-E, keys spread 12-26 per letter over the 96, never marked from typed text), every answer and alt
// accepted, the student forms of a sample of questions per unit (4307, 4 307, 4,307; $5.75, 5.75; 0.7, .7; words with and
// without "and" and hyphens; 3/4, 3 / 4; 1 3/4, 1 and 3/4, and 7/4 not right for a mixed number; 35 cm, 35cm, 35; c4, C 4;
// 12 cm2, 12 squares), cross-check collisions within each unit and level = 0, hints, strategy tags, Summary cards, the
// practice set (6 L1 + 5 L2 + 4 L3), every figure of an existing type drawn with no error and the answer not in its alt
// text. Deliberate faults: a duplicate ID, a wrong key, two equal options, a wrong level count, a changed ID, a changed
// unit 1-8 question, s2 made ready (offered).
// The base ref: S2_BASE_REF if set, else origin/main; when it has no content/s2.js (before the merge) the ID-stability
// check is skipped with a note. The sympy side (every answer, alt and option recomputed, the version, the generated
// files) is tests/sympy_s2_bank.py.
// Usage: [S2_BASE_REF=<ref>] node s2-bank.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const h = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
let pass = 0, fail = 0;
const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${pass}/${pass + fail}`); process.exit(fail ? 1 : 0); };
if (!/\{id:'s2',/.test(code)) { ok(true, "this index.html has no s2 course yet (main before Phase 3a-1): nothing to check"); done(); }

function boot(src, store = {}) {
  const raw = {}, timers = [];
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    head: { appendChild() {} }, body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
  const A = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout", src +
    ";return {COURSES,courseById,readyCourses,coursePickHtml,switchCourse,parentCourses,registerCourseContent,useCourse,pickQuestions,markAnswer,isCorrect,normalise,singleNumber,renderFig,figAlt,hashId,get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS}};")(
    document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} },
    { hostname: "localhost", search: "" }, (f, ms) => { timers.push(f); return 0; });
  return { A, timers };
}
const { A: app, timers } = boot(code, { courseCurrent: "s2" });
const C = app.courseById("s2");
const CONTENT = fs.readFileSync(path.join(ROOT, "content", "s2.js"), "utf8");

// ---------- registry: s2 is in COURSES but not ready, so no student can reach it
ok(C && C.ready === false && C.title === "Years 3–4 Review" && C.navTitle === "Years 3–4" && C.short === "Years 3–4" && C.file === "content/s2.js" && C.unitWord === "units"
  && app.COURSES.map(c => c.id).join() === "y9,s4,s2", "registry: s2 after s4, \"Years 3–4 Review\" (short \"Years 3–4\"), from content/s2.js, ready: false");
const hiddenBad = A => {
  const out = [], c = A.courseById("s2");
  if (A.readyCourses().includes(c)) out.push("in readyCourses");
  if (/data-course="s2"/.test(A.coursePickHtml())) out.push("in the course picker");
  if (A.parentCourses({ courses: { s2: { progress: { 1: true } } } }).includes(c)) out.push("in the Parent view's courses");
  return out;
};
ok(!hiddenBad(app).length, "hidden: s2 is not in readyCourses, not in the course picker and not in the Parent view (even for a student whose courseIds has s2)");
ok(timers.length === 0 && app.ACTIVE.id === "y9", "hidden: courseCurrent = s2 in localStorage does not open s2 at start-up (Year 9 stays open, no switch is scheduled)");
let sw = null;
app.switchCourse("s2").then(r => { sw = r; });
setTimeout(() => {
  ok(sw === false && app.ACTIVE.id === "y9", "hidden: switchCourse('s2') is refused (returns false) and Year 9 stays open");
  // the student never syncs, saves or counts toward the daily goal in s2: every save and sync goes through ACTIVE, which can never be s2
  ok(!/courseById\('s2'\)|ACTIVE\.id==='s2'/.test(code) && /if\(!c\|\|!c\.ready\|\|c===ACTIVE\|\|courseBusy\)return false;/.test(code)
    && /const c=courseById\(localGet\('courseCurrent'\)\);if\(c&&c\.ready/.test(code) && /if\(!c\|\|!c\.ready\)continue;/.test(code),
    "hidden: every route into a course checks ready (switchCourse, start-up, the Parent view's course documents); no code names s2, so saved progress, the daily goal and the dual write never see it");
  // ---------- content
  new Function("registerCourseContent", CONTENT)(app.registerCourseContent);
  app.useCourse(C);
  const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
  const STRAT = ["Working backwards", "Bar model", "List systematically", "Spot the structure", "Draw a diagram", "Guess and check", "Convert units first",
    "Count in layers / Visualise", "Count the opposite", "Write an equation", "Use a formula", "Use the complement",
  "Number line", "Think about the remainder", "Scaling", "Work step by step",
  "Use the same-size whole", "Visualise", "Count systematically"];   // PR #32 review: the map's unit strategies of units 10, 13, 14
  const TITLES = ["Whole numbers to 9 999", "Larger numbers; 10, 100, 1000 times as large", "Decimals to hundredths", "Strategies to 3 digits; equality",
    "Regrouping to 1000+; money", "Patterns; facts of 2, 4, 5, 10", "All facts to 10 × 10; division", "Related multiples; missing values",
    "Unit fractions on a number line", "Equivalent fractions; fractions above 1", "Length", "Position on grid maps", "Angles", "Shapes and their features",
    "Combining, splitting and moving shapes", "Area"];
  const PART = ["A", "B", "B", "A", "B", "A", "B", "B", "A", "B", "A/B", "B", "A/B", "A", "A/B", "A/B"], YEAR = { A: "Year 3", B: "Year 4", "A/B": "Years 3–4" };
  const STRAND = i => i < 10 ? "Number and algebra" : "Measurement and space";
  const NU = TITLES.length, NQ = NU * 22;
  const countsOk = units => units.length === NU && units.every(u => ["L1", "L2", "L3"].every((l, i) => u.questionPool.filter(q => q.s === l).length === [8, 8, 6][i]));
  ok(countsOk(U) && Q.length === NQ, `counts: ${NU} units × (8 L1 + 8 L2 + 6 L3) = ${NQ} questions (${Q.length})`);
  ok(U.map(u => u.title).join("|") === TITLES.join("|") && U.map(u => u.part).join() === PART.join() && U.every(u => u.year === YEAR[u.part]) && U.map(u => u.id).join() === TITLES.map((t, i) => i + 1).join()
    && U.every((u, i) => u.num === "Unit " + (i + 1)) && U.every((u, i) => /^MA2-/.test(u.outcome) && u.strand === STRAND(i)),
    `units: units 1–${NU} in order with their titles, outcomes, strand (Number and algebra 1–10, Measurement and space 11–16), part (A, B, A/B) and year (Year 3, Year 4, Years 3–4)`);
  ok(C.pick && C.pick.L1 === 6 && C.pick.L2 === 5 && C.pick.L3 === 4 && C.levelNames.L1 === "Level 1 — School level" && C.levelNames.L2 === "Level 2 — Two-step" && C.levelNames.L3 === "Level 3 — OC level",
    "levels: practice set 6 L1 + 5 L2 + 4 L3; level names School level, Two-step, OC level");
  // IDs
  const ids = Q.map(q => q.id), y9 = new Set(JSON.parse(fs.readFileSync(path.join(__dirname, "ids-y9.json"), "utf8")).ids.map(x => x.id));
  const idsOk = qs => { const s = qs.map(q => q.id); return new Set(s).size === s.length && qs.every(q => q.id === "s2-" + app.hashId("s2|" + (q.idq || q.q)) && /^s2-[0-9a-z]{7}$/.test(q.id)); };
  ok(idsOk(Q) && !ids.some(i => y9.has(i)), `IDs: ${new Set(ids).size} unique, each "s2-" + hashId("s2|" + text), none is a Year 9 ID`);
  const DOC = fs.readFileSync(path.join(ROOT, "docs", "s2-questions-review.md"), "utf8").split("<!-- generated by tests/sympy_s2_bank.py --write: everything below this line -->")[1] || "";
  const docIds = [...DOC.matchAll(/^#### `(s2-[0-9a-z]{7})`/gm)].map(m => m[1]);
  ok(docIds.join() === ids.join(), `IDs: the review list has the same ${docIds.length} IDs in the same order`);
  const ref = process.env.S2_BASE_REF || "origin/main";
  let base = null; try { base = execSync(`git show ${ref}:content/s2.js`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {}
  const stable = (now, baseText) => { let old = []; new Function("registerCourseContent", baseText)(x => { old = x.units.flatMap(u => u.questionPool.map(q => "s2-" + app.hashId("s2|" + (q.idq || q.q)))); });
    const have = new Set(now); return { n: old.length, gone: old.filter(i => !have.has(i)) }; };
  if (base === null) ok(true, `IDs: ${ref} has no content/s2.js yet (before the merge of Phase 3a-1): the ID-stability check is skipped`);
  else { const st = stable(ids, base); ok(!st.gone.length, `IDs: every ID in ${ref}'s content/s2.js (${st.n}) is still here` + (st.gone.length ? " — gone: " + st.gone.slice(0, 3).join(", ") : "")); }
  // Phase 3a-2: units 1-8 are unchanged (every field of every question and card, in order)
  const unitsOf = text => { let us = []; new Function("registerCourseContent", text)(x => { us = x.units; }); return us; };
  const sameOld = (nowText, baseText) => { const a = unitsOf(nowText), b = unitsOf(baseText); return [1, 2, 3, 4, 5, 6, 7, 8].filter(i => JSON.stringify(a.find(u => u.id === i)) !== JSON.stringify(b.find(u => u.id === i))); };
  if (base === null) ok(true, `units 1–8 unchanged: ${ref} has no content/s2.js: skipped`);
  else { const ch = sameOld(CONTENT, base); ok(!ch.length && unitsOf(base).length >= 8, `units 1–8 unchanged: every question (text, answer, alts, options, key, hint, strategy, figure) and Summary card of units 1–8 is exactly as in ${ref}'s content/s2.js` + (ch.length ? " — changed: units " + ch.join(", ") : "")); }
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
  const keys = Object.fromEntries(MCL.map(L => [L, Q.filter(q => q.mc && q.a === L).length]));
  const nmc = Q.filter(q => q.mc).length;
  ok(nmc === NU * 6 && Object.values(keys).every(n => n >= 12 && n <= 26), `key spread: each of A–E is the key 12 to 26 times across the ${nmc} L3 questions of units 1–${NU} (` + MCL.map(L => L + " " + keys[L]).join(", ") + ")");
  ok(Q.filter(q => q.mc).every(q => [q.a, ...q.mc, "A", "B"].every(t => app.markAnswer(t, q) === "wrong")), "multiple choice: typed text is never marked right (an option, its letter or the key)");
  // marking
  const typed = Q.filter(q => !q.mc);
  const notAcc = typed.flatMap(q => [q.a, ...(q.alts || [])].filter(z => app.markAnswer(z, q) !== "right").map(z => `${q.id} "${z}"`));
  ok(!notAcc.length, `marking: every typed answer and alt is right (${typed.length} questions, ${typed.reduce((n, q) => n + 1 + (q.alts || []).length, 0)} forms)` + (notAcc.length ? " — not: " + notAcc.slice(0, 4).join(", ") : ""));
  const NUMW = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"];
  const DEN = { 2: ["half", "halves"], 3: ["third", "thirds"], 4: ["quarter", "quarters"], 5: ["fifth", "fifths"], 8: ["eighth", "eighths"], 10: ["tenth", "tenths"] };
  const forms = q => { const a = String(q.a), out = [];
    if (q.kind === "word") { for (const w of q.accept) out.push([w, true], [w.toUpperCase(), true], [w.replace(/-/g, " "), true]);
      if (!q.accept.some(w => w.toLowerCase() === (a + "s").toLowerCase())) out.push([a + "s", false]); return out; }   // plural shape names are accepted (Phase 3a-2)
    // Phase 3a-2: a mixed number, a fraction, a length, an area, a grid map cell
    if (q.form === "mixed") { const [w, f] = a.split(" "), [n, d] = f.split("/").map(Number);
      return [[a, true], [`${w} and ${f}`, true], [`${+w * d + n}/${d}`, false], [`${+w + 1} ${f}`, false]]; }
    if (/^\d+\/\d+$/.test(a)) { const [n, d] = a.split("/").map(Number); out.push([a, true], [`${n} / ${d}`, true], [`${n + 1}/${d}`, false]);
      if (q.ch <= 10 && DEN[d]) { const w = DEN[d][n === 1 ? 0 : 1], nw = NUMW[n]; out.push([`${nw} ${w}`, true], [`${nw}-${w}`, true], [`${NUMW[n + 1]} ${DEN[d][1]}`, false]); if (n === 1) out.push([`a ${w}`, true]); }
      return out; }
    let m = a.match(/^([\d.]+) (cm|mm|m)$/);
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
    out.push([String(+v + 1), false]); return out; };
  const sample = U.flatMap(u => { const t = u.questionPool.filter(q => !q.mc); return [...t.filter(q => q.kind === "word" || q.form === "mixed" || /^\$|^0\.|\d\u202f\d|^\d+\/\d+$| (cm|mm|m)²?$|^[A-H]\d$/.test(q.a)), ...t.slice(0, 3)]; });
  const fbad = [...new Set(sample)].flatMap(q => forms(q).filter(([f, w]) => (app.markAnswer(f, q) === "right") !== w).map(([f, w]) => `${q.id} "${f}" ${w ? "not right" : "right"}`));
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
    ["How many paving squares does he need?", ["15 m²", "15 m2", "15 square metres", "15 square meters", "15"], ["15 cm²", "15 m", "16 m²"]]];
  const nounF = NOUN.flatMap(([t, yes, no]) => { const q = typed.find(z => z.q.startsWith(t) || z.q.includes(t)); return q ? [...yes.map(f => [q, f, true]), ...no.map(f => [q, f, false])] : [[null, t, true]]; });
  const nbad = [...comma, ...nounF].filter(([q, f, w]) => !q || (app.markAnswer(f, q) === "right") !== w).map(([q, f, w]) => `${q ? q.id : "missing"} "${f}" ${w ? "not right" : "right"}`);
  ok(comma.length >= 8 && nounF.length >= 20 && !nbad.length, `student forms (PR #31 review): ${comma.length} comma forms ("twenty-three thousand, nine hundred and six") and ${nounF.length} noun forms ("1 marble", "1 marbles", "20 hundreds", "6 rows"; "1 apples" and "2 marbles" wrong)` + (nbad.length ? " — " + nbad.slice(0, 4).join(", ") : ""));
  ok(!fbad.length, `student forms: ${[...new Set(sample)].length} sample questions (every word, money, decimal, 4+ digit, fraction, mixed number, length, area and grid answer, and the first 3 of each unit): 4307, 4 307, 4,307; $5.75, 5.75; 0.7, .7; words in capitals and without hyphens; 3 / 4; 1 and 3/4 (7/4 not right); 35cm, 35; 12 cm2, 12 squares; c4, C 4; one more is wrong` + (fbad.length ? " — " + fbad.slice(0, 4).join(", ") : ""));
  // strictUnits (PR #32 review, docs/marking-3a2.md): in s2 a typed length or area unit must be the answer's; Year 9 and s4 unchanged
  const byQ = t => typed.find(z => z.q === t);
  const { A: loose } = boot(code.replace("strictUnits:true,", ""));   // the marker without the rule: what Year 9 and s4 get
  const STRICT = [["Write 40 mm in centimetres.", ["4 cm", "4cm", "4", "4 centimetres", "4 centimeters"], ["4 mm", "4 cm²", "4 m"]],
    ["Write 3 m in centimetres.", ["300 cm", "300"], ["300 m", "300 mm"]], ["Write 700 cm in metres.", ["7 m", "7 metres", "7"], ["7 cm", "7 m²"]],
    ["Each square is 1 cm². What is the area of the shaded rectangle?", ["10 cm²", "10 cm2", "10", "10 squares", "10 square cm", "10 sq cm"], ["10 cm", "10 m²"]],
    ["Write 245 cm in metres.", ["2.45 m", "2 m 45 cm", "2 metres 45 centimetres", "2.45"], ["2.45 cm", "2.45 mm"]],
    ["A path is 9 m long. Each tile is 50 cm long. How many tiles fit along the path, end to end?", ["18", "18 tiles"], ["18 m", "18 cm"]]];
  const sBad = STRICT.flatMap(([t, yes, no]) => { const q = byQ(t); if (!q) return [`missing: ${t}`];
    return [...yes.filter(f => app.markAnswer(f, q) !== "right").map(f => `${q.id} "${f}" not right`), ...no.filter(f => app.markAnswer(f, q) !== "unit").map(f => `${q.id} "${f}" ${app.markAnswer(f, q)}, not "unit"`)]; });
  const other = STRICT.flatMap(([t, yes, no]) => { const q = byQ(t); return q ? ["s4-0000000", "1-0000000"].flatMap(id => { const c = Object.assign({}, q, { id });
    return [...yes, ...no].filter(f => app.markAnswer(f, c) !== loose.markAnswer(f, q)).map(f => `${id} "${f}"`); }) : []; });
  ok(C.strictUnits === true && !app.courseById("s4").strictUnits && !app.courseById("y9").strictUnits && !sBad.length && !other.length,
    `strict units (s2 only): ${STRICT.reduce((n, x) => n + x[1].length + x[2].length, 0)} forms; "4 mm", "300 m", "7 cm", "10 cm", "10 m²", "4 cm²" are "unit" (wrong, "Check the unit."); "4 cm", "4cm", "4", "4 centimetres", "2 m 45 cm" right; the same questions as s4 or Year 9 are marked exactly as without the rule` +
    (sBad.length || other.length ? " — " + [...sBad, ...other].slice(0, 4).join(", ") : ""));
  const qs4 = byQ("Write 40 mm in centimetres.");
  ok(qs4 && loose.markAnswer("4 mm", qs4) === "right", "deliberate fault: s2 without strictUnits would accept \"4 mm\" for 4 cm (the strict check above catches it)");
  const col = [];
  for (const u of U) for (const l of ["L1", "L2"]) { const g = u.questionPool.filter(q => q.s === l);
    for (const q of g) for (const o of g) { if (q === o || !app.isCorrect(o.a, q)) continue;
      const same = [q.a, ...(q.alts || [])].some(z => app.normalise(z) === app.normalise(o.a) || (app.singleNumber(z) !== null && app.singleNumber(z) === app.singleNumber(o.a)));
      if (!same) col.push(`${u.num} ${l}: ${o.id} accepted for ${q.id}`); } }
  ok(!col.length, `cross-check: within each unit and level no typed question accepts another's answer (${col.length} collisions)`);
  // hints, strategies, cards
  ok(Q.every(q => typeof q.h === "string" && q.h.trim().length > 10), "hints: every question has a worked hint");
  ok(Q.every(q => STRAT.includes(q.strategy)), "strategy tags: every question has one of the 19 tags (the content map's 12, its 6 unit strategies, Work step by step)");
  ok(U.every(u => u.concepts.length >= 3 && u.concepts.length <= 4 && u.concepts.every(c => /class="worked"/.test(c.detail) && /class="tip"/.test(c.detail))), "Summary cards: 3 or 4 per unit, each with a worked example and a common mistake");
  // practice set
  let pickOk = true;
  for (const u of U) for (let k = 0; k < 5; k++) { const s = app.pickQuestions(u.questionPool), n = l => s.filter(q => q.s === l).length;
    if (s.length !== 15 || n("L1") !== 6 || n("L2") !== 5 || n("L3") !== 4 || new Set(s.map(q => q.id)).size !== 15) pickOk = false; }
  ok(pickOk, "practice set: 15 different questions per unit, 6 L1 + 5 L2 + 4 L3 (5 draws per unit)");
  // figures
  const figs = Q.filter(q => q.fig);
  const figBad = figs.flatMap(q => { try { const s = app.renderFig(q.fig), alt = app.figAlt(q.fig) || "", ans = q.mc ? q.mc[MCL.indexOf(q.a)] : q.a;
      const out = []; if (!/<svg/.test(s) || /NaN|undefined/.test(s)) out.push(`${q.id}: not drawn`);
      const named = new RegExp("(^|[^\\w])" + ans.replace(/[.$/]/g, "\\$&") + "(?![\\w])").test(q.q);   // a labelled choice the question names ("a or b?")
      if (q.fig.t !== "clock" && !named && new RegExp("(^|[^\\d.])" + ans.replace(/[.$/]/g, "\\$&") + "(?![\\d])").test(alt)) out.push(`${q.id}: the answer ${ans} is in the alt text`);
      if (!/^(R|H)$/.test(q.fig.need)) out.push(`${q.id}: need ${q.fig.need}`);
      return out; } catch (e) { return [`${q.id}: ${e.message}`]; } });
  const FT = ["numberline", "fraction", "gridmap", "angpoint", "clock", "polygon", "squares", "rectilinear", "circle"];
  const byT = FT.map(t => [t, figs.filter(q => q.fig.t === t).length]).filter(([, n]) => n);
  ok(figs.length >= 30 && figs.every(q => FT.includes(q.fig.t)) && !figBad.length, `figures: ${figs.length} figures of existing types only (${byT.map(([t, n]) => t + " " + n).join(", ")}), each drawn with no error, R or H, the answer not in its alt text (a clock's numbers are its scale; a labelled choice the question names, like "a or b", may be in it)` + (figBad.length ? " — " + figBad.join("; ") : ""));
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
  else ok(stable(ids.slice(1), CONTENT).gone.length === 1, "deliberate fault: a changed ID is caught by the stability check (run against this branch's own content/s2.js)");
  if (base !== null) ok(sameOld(CONTENT.replace('"Whole numbers to 9 999"', '"Whole numbers to 9999"'), base).join() === "1", "deliberate fault: a changed unit 1 is caught by the units 1–8 check");
  else ok(true, "deliberate fault: a changed unit 1 (skipped: no base content/s2.js)");
  const { A: open } = boot(code.replace(/(\{id:'s2',[^}]*?)ready:false/, "$1ready:true"));
  ok(hiddenBad(open).length === 3, "deliberate fault: s2 made ready is caught (it would be in readyCourses, the picker and the Parent view)");
  done();
}, 30);
