// Picker order and topics by year (fix/picker-order-year-groups), as the app sees it with a mocked page:
//   - the course picker and the Parent view's course chips show the courses youngest first: Years 3–4 (s2), Years 5–6
//     (s3), Years 7–8 (s4), Year 9 (y9); a course not in PICK_ORDER (a test fixture) comes last, in COURSES' order;
//   - nothing else moves: COURSES keeps main's order (Year 9 first, the start-up course); with no saved course the app
//     opens Year 9 and schedules no switch; a saved courseCurrent of s2, s3 or s4 schedules that switch and opens it;
//     switching saves courseCurrent; the Parent view still opens Year 9 for a student without other course data;
//   - the code is main's except the picker order (PICK_ORDER, readyCourses) and the home page's unit list (homeUnits,
//     renderHome): so saving, the start-up course, sync and the daily goal are main's code, byte for byte;
//   - homeUnits: s2 and s3 grouped by part (A, A/B, B) under "<year> topics", unit-number order inside each group, a
//     group with no units left out; Year 9 and s4 exactly CHAPTERS' order with no part headings;
// then deliberate faults must each be caught. Usage: node picker-order.test.js [index.html]
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const script = h => [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(HTML);
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0); };
if (!/const PICK_ORDER=/.test(CODE)) { ok(true, "this page has no picker order yet (main before fix/picker-order-year-groups): nothing to check"); done(); }
const realTimeout = setTimeout, wait = ms => new Promise(r => realTimeout(r, ms));

function boot(src, store = {}) {
  const raw = {}, timers = []; let A;
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    head: { appendChild(s) { realTimeout(() => { const f = String(s.src).split("?")[0]; if (fs.existsSync(path.join(ROOT, f))) new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, f), "utf8"))(A.registerCourseContent); s.onload && s.onload(); }, 0); } },
    body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
  A = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout", src +
    ";return {COURSES,courseById,readyCourses,coursePickHtml,switchCourse,parentCourses,useCourse,registerCourseContent,homeUnits,PICK_ORDER,get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS}};")(
    document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } }, undefined, { scrollTo() {}, addEventListener() {} }, { onLine: true },
    { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, (f, ms) => { timers.push(f); return 0; });
  return { A, timers, store };
}
const ids = l => l.map(c => c.id).join();
const chips = A => [...A.coursePickHtml().matchAll(/data-course="([a-z0-9]+)"[^>]*>([^<]*)</g)].map(m => m[1] + ":" + m[2]);
function units(rel) { let g = null; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, rel), "utf8"))(x => { g = x; }); return g.units; }

// the parts of the code this branch changes, cut out of a page's script so the rest can be compared byte for byte
const strip = c => c
  .replace(/\/\/ Offered courses in the order[^\n]*\n\/\/ COURSES keeps[^\n]*\n/, "").replace(/const PICK_ORDER=[^\n]*\n/, "")
  .replace(/const readyCourses=\(\)=>[^\n]*\n/, "const readyCourses=READY;\n")
  .replace(/\/\/ The home page's unit cards[\s\S]*?\nconst PART_ORDER=[^\n]*\nfunction homeUnits\(\)\{[^\n]*\n[^\n]*\n[^\n]*\n/, "")
  .replace(/function renderHome\(\)\{[^\n]*\n/, "function renderHome(){HOME}\n");

async function run(code, quiet) {
  const R = [], t = (c, m) => R.push([!!c, m]);
  const a = boot(code, {}), A = a.A;
  const Y10 = A.COURSES.some(c => c.id === "y10" && c.ready);   // y10-shell: Year 10 comes after Year 9 (a page before it has no y10)
  t(ids(A.readyCourses()) === "s2,s3,s4,y9" + (Y10 ? ",y10" : "") && chips(A).join() === "s2:Years 3–4,s3:Years 5–6,s4:Years 7–8,y9:Year 9" + (Y10 ? ",y10:Year 10" : ""),
    `picker: Years 3–4, Years 5–6, Years 7–8, Year 9${Y10 ? ", Year 10" : ""} (${chips(A).join(", ")})`);
  t(/aria-pressed="true" data-course="y9"/.test(A.coursePickHtml()) && (A.coursePickHtml().match(/aria-pressed="true"/g) || []).length === 1, "picker: Year 9 (the open course) is the one pressed");
  const all = { courses: { s2: { progress: { 1: true } }, s3: { progress: { 1: true } }, s4: { progress: { 1: true } } } };
  t(ids(A.parentCourses(all)) === "s2,s3,s4,y9" && ids(A.parentCourses({ courses: { s4: { progress: { 1: true } } } })) === "s4,y9" && ids(A.parentCourses({})) === "y9",
    `Parent view: the same order (${ids(A.parentCourses(all))}; a student with s4 data: s4,y9; with none: y9)`);
  t(ids(A.COURSES) === "y9,s4,s2,s3" + (Y10 ? ",y10" : "") && A.COURSES[0].id === "y9", `COURSES keeps its order (${ids(A.COURSES)}): Year 9 first`);
  A.COURSES.push({ id: "fx", title: "Fixture", navTitle: "Fixture", short: "Fixture", ready: true, file: "tests/fixtures/fx-course.js", version: "test", unitWord: "units" },
    { id: "fy", title: "Fixture 2", navTitle: "Fixture 2", short: "Fixture 2", ready: true, file: "tests/fixtures/fx-course.js", version: "test", unitWord: "units" });
  t(ids(A.readyCourses()) === "s2,s3,s4,y9" + (Y10 ? ",y10" : "") + ",fx,fy", `a course not in PICK_ORDER comes last, in COURSES' order (${ids(A.readyCourses())})`);
  A.COURSES.splice(4);
  t(a.timers.length === 0 && A.ACTIVE.id === "y9" && !("courseCurrent" in a.store), "start-up: with no saved course the app opens Year 9 and schedules no switch");
  for (const [cid, n] of [["s2", 23], ["s3", 24], ["s4", 18]]) {
    const b = boot(code, { courseCurrent: cid });
    const sched = b.timers.length === 1 && b.A.ACTIVE.id === "y9"; b.timers.forEach(f => f()); await wait(30);
    t(sched && b.A.ACTIVE.id === cid && b.A.CHAPTERS.length === n && b.store.courseCurrent === cid, `start-up: a saved courseCurrent of ${cid} schedules the switch and opens it (${b.A.ACTIVE.id}, ${b.A.CHAPTERS.length} units)`);
  }
  { const b = boot(code, {}); b.A.switchCourse("s3"); await wait(30);
    t(b.A.ACTIVE.id === "s3" && b.store.courseCurrent === "s3", "switching to s3 opens it and saves it as courseCurrent"); }
  // homeUnits
  const H = boot(code, {}).A, got = {};
  for (const [cid, rel, names] of [["s2", "content/s2.js", ["Year 3 topics", "Years 3–4 topics", "Year 4 topics"]], ["s3", "content/s3.js", ["Year 5 topics", "Years 5–6 topics", "Year 6 topics"]]]) {
    H.switchCourse(cid); await wait(30); const hu = H.homeUnits(), us = units(rel);
    const want = []; ["A", "A/B", "B"].forEach((p, k) => us.filter(u => u.part === p).forEach((u, i) => want.push([i ? null : names[k], u.num])));
    got[cid] = hu.map(([h, u]) => [h, u.num]);
    t(JSON.stringify(got[cid]) === JSON.stringify(want) && hu.length === us.length, `${cid}: units grouped by part under ${names.map(n => `"${n}"`).join(", ")}, unit-number order inside each`);
  }
  for (const cid of ["s4", "y9"]) { H.switchCourse(cid); await wait(30); const hu = H.homeUnits();
    t(hu.every(([h], i) => h === null) && hu.map(([, u]) => u).every((u, i) => u === H.CHAPTERS[i]), `${cid}: CHAPTERS' order, no part headings (renders as before)`); }
  { const only = [{ num: "Unit 1", part: "B", year: "Year 4" }, { num: "Unit 2", part: "B", year: "Year 4" }];
    const Z = boot(code.replace(/function homeUnits\(\)\{/, "function homeUnits(){CHAPTERS=__Z;").replace(/^/, "var __Z=" + JSON.stringify(only) + ";"), {}).A;
    t(JSON.stringify(Z.homeUnits().map(([h, u]) => [h, u.num])) === JSON.stringify([["Year 4 topics", "Unit 1"], [null, "Unit 2"]]), "a group with no units has no heading (only part B: one heading)"); }
  // the rest of the code is main's
  let main = null; for (const ref of ["origin/main", "main"]) { try { main = execSync(`git show ${ref}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); break; } catch (e) {} }
  // Before PR #41 was merged: every other line is main's. Once main has the picker (later branches change other code, such
  // as Phase 4a's saving), the picker's own lines (PICK_ORDER, readyCourses, PART_ORDER, homeUnits) must be main's.
  // y10-shell: exactly two changes are allowed in these lines, undone here before the comparison: "y10" at the end of PICK_ORDER, and
  // homeUnits reading the shown units (shownUnits, the Extension switch) where main reads CHAPTERS.
  const undoY10 = c => c.replace("'y9','y10']", "'y9']").replace("function homeUnits(){const U=shownUnits();if(!U.some(ch=>ch.part))return U.map(ch=>[null,ch]);", "function homeUnits(){if(!CHAPTERS.some(ch=>ch.part))return CHAPTERS.map(ch=>[null,ch]);")
    .replace("const us=U.filter(", "const us=CHAPTERS.filter(").replace("  U.filter(ch=>!PART_ORDER", "  CHAPTERS.filter(ch=>!PART_ORDER");
  const picker = c => [/const PICK_ORDER=[^\n]*\n/, /const readyCourses=\(\)=>[^\n]*\n/, /const PART_ORDER=[^\n]*\n/, /function homeUnits\(\)\{[^\n]*\n[^\n]*\n[^\n]*\n/].map(r => (c.match(r) || [""])[0]).join("");
  if (main && /const PICK_ORDER=/.test(script(main))) t(picker(undoY10(script(main))) === picker(undoY10(code)) && picker(code).length > 200, "the picker order and the home unit list (PICK_ORDER, readyCourses, PART_ORDER, homeUnits) are main's (merged in PR #41)");
  else { const sm = main && strip(script(main)), sb = strip(code);
    t(main && sm === sb, "every line of the script but the picker order (PICK_ORDER, readyCourses) and the home unit list (homeUnits, renderHome) is main's: saving, start-up, sync and the daily goal unchanged"); }
  return R;
}
(async () => {
  const R = await run(CODE);
  R.forEach(([c, m]) => ok(c, m));
  const fault = async (name, from, to, from2, to2) => {   // from2/to2: the text of a page before y10-shell
    if (!CODE.includes(from) && from2 && CODE.includes(from2)) { from = from2; to = to2; }
    if (!CODE.includes(from)) { ok(false, `deliberate fault (${name}): the code to change was not found`); return; }
    let caught; try { caught = (await run(CODE.replace(from, to))).some(([c]) => !c); } catch (e) { caught = true; }
    ok(caught, `deliberate fault (${name}): caught`);
  };
  await fault("Year 9 first in the picker", "const PICK_ORDER=['s2','s3','s4','y9','y10']", "const PICK_ORDER=['y9','s2','s3','s4','y10']", "const PICK_ORDER=['s2','s3','s4','y9']", "const PICK_ORDER=['y9','s2','s3','s4']");
  await fault("COURSES itself reordered (the start-up course moves)", "const readyCourses=()=>COURSES.filter(c=>c.ready).sort((a,b)=>pickRank(a)-pickRank(b));", "COURSES.sort((a,b)=>pickRank(a)-pickRank(b));const readyCourses=()=>COURSES.filter(c=>c.ready);");
  await fault("groups in the order B, A/B, A", "const PART_ORDER=['A','A/B','B'];", "const PART_ORDER=['B','A/B','A'];");
  await fault("s4 given part headings", "if(!U.some(ch=>ch.part))return U.map(ch=>[null,ch]);", "if(!U.some(ch=>ch.part))return U.map((ch,i)=>[i?null:'Topics',ch]);", "if(!CHAPTERS.some(ch=>ch.part))return CHAPTERS.map(ch=>[null,ch]);", "if(!CHAPTERS.some(ch=>ch.part))return CHAPTERS.map((ch,i)=>[i?null:'Topics',ch]);");
  await fault("a change in the start-up code", "if(c&&c.ready&&c!==ACTIVE)setTimeout(()=>switchCourse(c.id),0);", "if(c&&c.ready&&c!==ACTIVE&&c.id!=='s4')setTimeout(()=>switchCourse(c.id),0);");
  done();
})();
