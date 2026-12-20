// Course layer (docs/courses-design.md 2.1-2.8, Phase 0b) with mocked Firebase and DOM:
// content version, registry and picker, switching with the TEST-ONLY fixture course (tests/fixtures/fx-course.js),
// localStorage, the Parent view per course (and HTML in course documents), the Me panel and Parent view equal to main's
// for a Year 9 only account, and deliberate fault (10): a stale content version.
// Usage: node course-layer.test.js [path/to/index.html]   (default: ../index.html). All names and emails are made up.
const fs = require("fs"), path = require("path"), crypto = require("crypto"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const codeOf = h => [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const CODE = codeOf(HTML);
// A course file as the page under test has it: the working tree for ../index.html; origin/main's for another page
// (--live tests the live page, which run-all checks is origin/main's index.html).
const LOCAL = !process.argv[2] || path.resolve(process.argv[2]) === path.join(ROOT, "index.html");
const courseFile = f => LOCAL ? fs.readFileSync(path.join(ROOT, f)) : execSync(`git show origin/main:${f}`, { cwd: ROOT, maxBuffer: 64 << 20 });
const FIXTURE = fs.readFileSync(path.join(__dirname, "fixtures", "fx-course.js"), "utf8");
const FX = { id: "fx", title: "Fixture Course", navTitle: "Fixture", short: "Fixture", ready: true, file: "tests/fixtures/fx-course.js", version: "test", unitWord: "units" };
const clone = x => JSON.parse(JSON.stringify(x));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/const COURSES=/.test(CODE)) { ok(true, "this index.html has no course layer yet (main before Phase 0b): nothing to check"); done(); }
const tick = (ms = 15) => new Promise(r => setTimeout(r, ms));

// ---- a fresh app with mocked DOM, localStorage and Firebase. Script elements: the fixture file runs (after a delay, so
// "Loading…" can be seen); any other file fails to load.
// real: the registry as index.html has it (Year 9 and s4 ready). Otherwise s4 is switched off in this copy only, so the
// Phase 0b checks (one ready course, equal to main's) still test a Year 9 only app.
function boot(code, { store = {}, cloud = {}, fixture = false, delay = 0, real = false } = {}) {
  if (!real) code = code.replace(/(\{id:'s4',[^}]*?)ready:true/, "$1ready:false").replace(/(\{id:'s2',[^}]*?)ready:true/, "$1ready:false").replace(/(\{id:'s3',[^}]*?)ready:true/, "$1ready:false").replace(/(\{id:'y10',[^}]*?)ready:true/, "$1ready:false");   // Phase 3a-3: s2 too; Phase 3b-3: s3; y10-shell: y10
  const els = {};
  const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, classList: { toggle() {}, add() {}, remove() {} }, append(...k) { this.kids = k; }, set className(v) {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, select() {} });
  const el = id => els[id] || (els[id] = mk(id));
  els.navParent = Object.assign(mk("navParent"), { hidden: true });
  const qsel = {};
  let A;
  const head = { appendChild(s) { setTimeout(() => { const src = String(s.src).split("?")[0]; if (src === FX.file || src === "content/s4.js") { new Function("registerCourseContent", src === FX.file ? FIXTURE : courseFile(src).toString("utf8"))(A.registerCourseContent); s.onload && s.onload(); } else s.onerror && s.onerror(); }, delay); } };
  const document = { title: "Year 9 Maths Review", getElementById: el, querySelector: s => qsel[s] || (qsel[s] = mk(s)), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), head, execCommand: () => true };
  const localStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
  const writes = []; let authCb;
  const docRef = id => ({ get: async () => ({ exists: !!cloud[id], data: () => clone(cloud[id]) }),
    set: async (d, o) => { writes.push({ id, keys: Object.keys(d), o: o || null });
      cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : o && o.merge ? { ...(cloud[id] || {}), ...clone(d) } : clone(d); } });
  let firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb; }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: c => ({ doc: docRef, where: (f, op, v) => ({ get: async () => ({ docs: Object.entries(cloud).filter(([id, d]) => !id.includes("/") && op === "array-contains" && Array.isArray(d[f]) && d[f].includes(v)).map(([id, d]) => ({ id, data: () => clone(d) })) }) }) }) }) };
  firebase.firestore = require(path.join(__dirname, "fs-compat.js"))(firebase.firestore);
  A = new Function("document", "localStorage", "firebase", "alert", "navigator", "window", "console", code + `;return{
    get COURSES(){return typeof COURSES!=='undefined'?COURSES:null},get ACTIVE(){return typeof ACTIVE!=='undefined'?ACTIVE:null},get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},
    registerCourseContent:typeof registerCourseContent!=='undefined'?registerCourseContent:null,switchCourse:typeof switchCourse!=='undefined'?switchCourse:null,
    coursePickHtml:typeof coursePickHtml!=='undefined'?coursePickHtml:null,pickQuestions,renderHome,renderMe,renderParent,openParent,pickStudent,refreshStudent,
    pickParentCourse:typeof pickParentCourse!=='undefined'?pickParentCourse:null,markChapterDone,saveProgress,setCh:c=>{currentChapter=c},setScores:s=>{scores=s},
    get progress(){return progress},get history(){return history},get dailyGoal(){return dailyGoal},get parentStudents(){return parentStudents},currentStreak};`)(
    document, localStorage, firebase, () => {}, {}, { scrollTo() {} }, { log() {}, warn() {}, error() {}, info() {} });
  if (fixture) A.COURSES.push({ ...FX });
  return { A, els, store, cloud, writes, document, signIn: u => authCb(u) };
}

(async () => {
  // ---------- content version: index.html carries the first 10 hex of each content file's sha256
  const fileCourses = boot(CODE).A.COURSES.filter(c => c.file);
  const verOf = buf => crypto.createHash("sha256").update(buf).digest("hex").slice(0, 10);
  const versionOk = (c, buf) => c.version === verOf(buf);
  ok(fileCourses.length >= 1 && fileCourses.every(c => versionOk(c, courseFile(c.file))),
    "content version: every course file's version in index.html = sha256 of the file (" + fileCourses.map(c => c.id + " " + c.version).join(", ") + ")");
  const s4 = fileCourses.find(c => c.id === "s4");
  ok(s4 && !versionOk(s4, Buffer.concat([courseFile(s4.file), Buffer.from("// changed\n")])),
    "deliberate fault (10) a stale content version: the content-version check fails when content/s4.js changes and index.html does not");
  ok(!/fixtures/.test(HTML), "the test-only fixture course is never referenced by index.html");
  // index exemptions (firestore.indexes.json): the never-queried map/array fields of users and courses; parentEmails indexed
  const IX = JSON.parse(fs.readFileSync(path.join(ROOT, "firestore.indexes.json"), "utf8")), ov = IX.fieldOverrides || [];
  const off = g => ov.filter(o => o.collectionGroup === g && Array.isArray(o.indexes) && !o.indexes.length).map(o => o.fieldPath).sort().join();
  ok(off("users") === "abilityTests,disputes,disputesRemoved,goalByDay,history,mastered,mistakes,progress,scores", "firestore.indexes.json: users: the 9 map/array fields are not indexed");
  ok(off("courses") === "abilityTests,disputes,disputesRemoved,mastered,mistakes,progress,scores", "firestore.indexes.json: courses: the 7 map/array course fields are not indexed");
  ok(!ov.some(o => o.fieldPath === "parentEmails") && Array.isArray(IX.indexes) && !IX.indexes.length && ov.length === 16, "firestore.indexes.json: parentEmails keeps its default index (the parent query); no composite index");

  // ---------- registry: one ready course = no picker, nothing on screen changes
  let b = boot(CODE, { real: true }); b.A.renderHome();
  const reg = b.A.COURSES.find(c => c.id === "s4");
  if (reg && reg.ready) {
    // Phase 3a-3: s2 is ready too (an index.html before it, such as main's with --live before the merge, has y9 and s4 only)
    // Phase 3b-3: s3 is ready too (main's page before the merge, with --live, has y9, s4 and s2)
    const s2r = !!(b.A.COURSES.find(c => c.id === "s2") || {}).ready, s3r = !!(b.A.COURSES.find(c => c.id === "s3") || {}).ready, y10r = !!(b.A.COURSES.find(c => c.id === "y10") || {}).ready, nr = 2 + s2r + s3r + y10r;   // y10-shell: y10 is ready too
    ok(b.A.COURSES.filter(c => c.ready).map(c => c.id).join() === ["y9", "s4", ...(s2r ? ["s2"] : []), ...(s3r ? ["s3"] : []), ...(y10r ? ["y10"] : [])].join() && reg.title === "Years 7–8 Review" && reg.short === "Years 7–8", `registry: y9 (inline), s4 (content/s4.js, "Years 7–8 Review")${s2r ? ", s2 (content/s2.js, \"Years 3–4 Review\")" : ""}${s3r ? " and s3 (content/s3.js, \"Years 5–6 Review\")" : ""}${y10r ? " and y10 (content/y10.js, \"Year 10 Maths\")" : ""} are ready`);
    const pk = b.els.coursePick.innerHTML;
    ok((pk.match(/data-course=/g) || []).length === nr && /aria-pressed="true"[^>]*data-course="y9"/.test(pk) && />Years 7–8</.test(pk) && (!s2r || />Years 3–4</.test(pk)) && (!s3r || />Years 5–6</.test(pk)) && (!y10r || />Year 10</.test(pk)), `picker: Year 9 (pressed), Years 7–8${s2r ? ", Years 3–4" : ""}${s3r ? ", Years 5–6" : ""}${y10r ? ", Year 10" : ""}`);
    b = boot(CODE, { real: true, store: { courseCurrent: "s4" } }); await tick(40);
    // (Phase 1b adds the Year 8 units; with --live before a merge the page and its content file are main's, Year 7 only)
    ok(b.A.ACTIVE.id === "s4" && b.A.CHAPTERS.length >= 10 && b.A.CHAPTERS.slice(0, 10).every(u => u.year === 7) && b.A.CHAPTERS.slice(10).every(u => u.year === 8) && b.A.QBYID.size === 22 * b.A.CHAPTERS.length,
      `start-up: courseCurrent s4 opens the s4 course (${b.A.CHAPTERS.length} units, Year 7 then Year 8, ${b.A.QBYID.size} questions)`);
  } else ok(true, "registry: s4 is not ready in this index.html (main before Phase 1a)");
  b = boot(CODE); b.A.renderHome();
  ok(b.A.COURSES.filter(c => c.ready).map(c => c.id).join() === "y9" && s4, "registry with s4, s2 and s3 switched off (test copy): only y9 ready");
  ok(b.A.coursePickHtml() === "" && b.els.coursePick.innerHTML === "", "one ready course: no picker");
  ok(b.document.title === "Year 9 Maths Review" && /chapters complete$/.test(b.els.progressLabel.textContent), "one ready course: same title and \"chapters complete\" label");
  ok(b.els.abilitySlot.innerHTML !== "", "Year 9: the ability test card is still on the home page");
  const set = b.A.pickQuestions(b.A.CHAPTERS[0].questionPool), lv = s => set.filter(q => q.s === s).length;
  ok(lv("A") === 5 && lv("B") === 5 && lv("C") === 3 && lv("D") === 2 && set.map(q => q.s).join("") === "AAAAABBBBBCCCDD", "Year 9 practice set unchanged: 5 A, 5 B, 3 C, 2 D in that order");

  // ---------- localStorage: an old-app snapshot of every y9 key
  const old = { y9progress: { 1: true, 4: true }, y9scores: { 1: { v: 2, best: 13, of: 15, at: "2026-12-01T01:00:00.000Z" } }, y9disputes: [], y9mistakes: {}, y9mastered: {}, y9disputesRemoved: {},
    y9resetAt: "", y9history: { "2026-12-07": 12, "2026-12-08": 11 }, y9goalByDay: { "2026-12-07": 10, "2026-12-08": 10 }, y9dailyGoal: 15, y9goalSetAt: "2026-12-06T01:00:00.000Z", y9goalFrom: "2026-12-07", y9abilityTests: [] };
  const oldStore = Object.fromEntries(Object.entries(old).map(([k, v]) => [k, JSON.stringify(v)]));
  oldStore.y9localUpdatedAt = "1765000000000"; oldStore.y9showDiagrams = "0";
  const mainHtml = (() => { for (const ref of ["origin/main", "main"]) { try { return execSync(`git show ${ref}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {} } return ""; })();
  const mainCode = mainHtml && codeOf(mainHtml);
  b = boot(CODE, { store: { ...oldStore } }); b.A.renderHome();
  ok(b.A.progress[1] && b.A.progress[4] && b.A.dailyGoal === 15 && b.A.history["2026-12-07"] === 12, "localStorage: an old-app snapshot gives the same Year 9 progress, goal and history");
  if (mainCode) { const m = boot(mainCode, { store: { ...oldStore } }); m.A.renderHome(); m.A.renderMe(); b.A.renderMe();
    ok(m.els.progressLabel.textContent === b.els.progressLabel.textContent && m.els.todayBox.innerHTML === b.els.todayBox.innerHTML && m.A.currentStreak() === b.A.currentStreak(), "localStorage: home progress, Today box and streak equal main's");
    ok(m.els.meView.innerHTML === b.els.meView.innerHTML && m.els.meView.innerHTML.length > 0, "Me panel (signed out) equals main's"); }
  b.A.setCh({ id: 2 }); b.A.setScores({ 0: true, 1: true }); b.A.markChapterDone();
  ok(Object.keys(oldStore).every(k => k in b.store) && JSON.parse(b.store.y9progress)[2] === true, "localStorage: no y9 key renamed or deleted; Year 9 still saves to y9progress");

  // ---------- picker and switching (signed out) with the fixture course
  b = boot(CODE, { store: { ...oldStore }, fixture: true, delay: 30 }); b.A.renderHome();
  const pick = b.els.coursePick.innerHTML;
  ok((pick.match(/data-course=/g) || []).length === 2 && /aria-pressed="true"[^>]*data-course="y9"/.test(pick) && />Fixture</.test(pick), "two ready courses: the picker shows both, Year 9 pressed");
  const sw = b.A.switchCourse("fx"); await tick(5);
  ok(b.els.courseMsg.textContent === "Loading…", "switching: \"Loading…\" while the content file loads");
  ok(await sw === true && b.A.ACTIVE.id === "fx" && b.A.CHAPTERS.length === 2 && b.A.QBYID.size === 6, "switching: the fixture course is open (its units and questions)");
  ok(b.document.title === "Fixture Course" && /units complete$/.test(b.els.progressLabel.textContent) && b.els.abilitySlot.innerHTML === "", "fixture course: its title, \"units complete\", no ability test card");
  ok(b.store.courseCurrent === "fx", "switching: courseCurrent remembers the course on this device");
  const fset = b.A.pickQuestions(b.A.CHAPTERS[0].questionPool);
  ok(fset.map(q => q.s).join("") === "L1L1L2", "fixture course: its practice set (2 L1, 1 L2)");
  ok(!b.A.progress[1] && !b.A.progress[4], "fixture course: Year 9 progress is not shown in it");
  b.A.setCh({ id: 1 }); b.A.setScores({ 0: true, 1: true, 2: true }); b.A.markChapterDone();
  ok(JSON.parse(b.store.fxprogress)[1] === true && !JSON.parse(b.store.y9progress)[1 + 100] && JSON.stringify(JSON.parse(b.store.y9progress)) === JSON.stringify(old.y9progress), "a new course saves to its own keys (fxprogress); Year 9's y9progress unchanged");
  ok("fxlocalUpdatedAt" in b.store && !("fxhistory" in b.store) && "y9history" in b.store, "daily fields stay account-wide (y9history), never fxhistory");
  ok(await b.A.switchCourse("y9") === true && b.A.progress[1] && b.A.progress[4] && !b.A.progress[2] === !old.y9progress[2] && b.document.title === "Year 9 Maths Review", "switching back: Year 9 progress and title as before");
  ok(b.A.dailyGoal === 15, "switching keeps the daily goal");
  // the course from courseCurrent opens at start-up only if it is ready; an unknown file shows an error and keeps the course
  b = boot(CODE, { store: { courseCurrent: "s4" } }); await tick(); ok(b.A.ACTIVE.id === "y9", "start-up: a course that is not ready (s4 switched off) in courseCurrent is ignored");
  b = boot(CODE, { fixture: true }); b.A.COURSES.push({ ...FX, id: "zz", file: "tests/fixtures/missing.js", short: "Missing" }); b.A.renderHome();
  ok(await b.A.switchCourse("zz") === false && /Could not load Missing/.test(b.els.courseMsg.textContent) && b.A.ACTIVE.id === "y9", "a missing course file: an error message, the current course stays open");

  // ---------- Parent view: Year 9 only looks as on main; course documents; per-course chips; HTML in course documents
  const T = "2026-12-08T01:00:00.000Z";
  const legacy = { displayName: "Test Student A", parentEmails: ["parent.one@example.com"], progress: { 1: true, 2: true }, scores: { 1: { v: 2, best: 13, of: 15, at: T } },
    mistakes: {}, mastered: {}, disputes: [], history: { "2026-12-08": 11 }, goalByDay: { "2026-12-08": 10 }, dailyGoal: 10, abilityTests: [] };
  const parentCloud = () => ({ p1: { parentAccepted: ["s1"] }, s1: clone(legacy) });
  const parentHtml = async (code, cloud, extra = {}) => { const x = boot(code, { cloud, ...extra }); await x.signIn({ uid: "p1", displayName: "Test Parent", email: "parent.one@example.com", emailVerified: true }); await tick(30); x.A.openParent(); x.A.renderParent(); return x; };
  let pv = await parentHtml(CODE, parentCloud());
  ok(/Ch 1/.test(pv.els.parentView.innerHTML) && !/phCourses/.test(pv.els.parentView.innerHTML), "Parent view: a student with only legacy data is shown (no course chips)");
  if (mainCode) { const pm = await parentHtml(mainCode, parentCloud());
    ok(pm.els.parentView.innerHTML === pv.els.parentView.innerHTML, "Parent view (Year 9 only, legacy data) equals main's");
    const c2 = parentCloud(); c2["s1/courses/y9"] = { ...clone(legacy), schema: 1 }; for (const k of ["displayName", "parentEmails", "history", "goalByDay", "dailyGoal"]) delete c2["s1/courses/y9"][k];
    const pc = await parentHtml(CODE, c2);
    ok(pc.els.parentView.innerHTML === pm.els.parentView.innerHTML, "Parent view from courses/y9 (same data) equals main's"); }
  // courses/y9 newer than the legacy fields: the course document is shown
  let c3 = parentCloud(); c3["s1/courses/y9"] = { progress: { 1: true, 2: true, 3: true }, scores: {}, schema: 1 };
  pv = await parentHtml(CODE, c3);
  ok(pv.A.parentStudents[0].data.progress[3] === true, "Parent view: reads courses/y9 when it exists");
  c3["s1/courses/y9"].progress[4] = true; await pv.A.refreshStudent(); await tick();
  ok(pv.A.parentStudents[0].data.progress[4] === true, "Parent view: Refresh re-reads the course documents");
  // two courses: chips; the fixture course's own units
  const c4 = parentCloud(); c4.s1.courseIds = ["y9", "fx"]; c4["s1/courses/fx"] = { progress: { 2: true }, scores: { 2: { v: 2, best: 3, of: 3, at: T } }, schema: 1 };
  pv = await parentHtml(CODE, c4, { fixture: true });
  ok(/id="phCourses"/.test(pv.els.parentView.innerHTML) && /data-course="fx"/.test(pv.els.parentView.innerHTML), "Parent view: per-course chips when the student has two courses this app offers");
  pv.A.pickParentCourse("fx");
  ok(/Unit 2/.test(pv.els.parentView.innerHTML) && !/Ch 1 /.test(pv.els.parentView.innerHTML) && !/id="abResults"|Ability test/.test(pv.els.parentView.innerHTML), "Parent view, fixture course: its units, no Year 9 chapters, no ability test");
  pv.A.pickParentCourse("y9"); ok(/Ch 1/.test(pv.els.parentView.innerHTML), "Parent view: back to Year 9");
  // HTML in course documents (both courses): shown as text, never as markup
  const X = '<img src=x onerror="window.__x=1">', c5 = parentCloud(); c5.s1.courseIds = ["y9", "fx", X];
  const hostile = { progress: { [X]: true, 1: X }, scores: { [X]: { v: 2, best: X, of: X, at: X }, 1: { v: 2, best: 3, of: 15, at: X } }, mistakes: { [X]: { ch: X, wrong: X, added: X, at: X, correctDays: [X] }, "1-zzzzzzz": { ch: 1, wrong: 2, added: X, at: X } },
    mastered: { [X]: X }, disputes: [{ qid: X, day: X, at: X, ch: X, answer: X, expected: X }, { qid: "1-zzzzzzz", day: "2026-12-08", at: T, ch: 1, answer: X, expected: X, note: X }], resetAt: X, abilityTests: [{ id: X, parts: X }], schema: X };
  c5["s1/courses/y9"] = clone(hostile); c5["s1/courses/fx"] = clone(hostile);
  pv = await parentHtml(CODE, c5, { fixture: true });
  const clean = h => !/<img|<script|onerror=/i.test(h);
  ok(clean(pv.els.parentView.innerHTML), "Parent view, HTML in courses/y9: no markup gets through");
  pv.A.pickParentCourse("fx"); ok(clean(pv.els.parentView.innerHTML) && /Unit 1/.test(pv.els.parentView.innerHTML), "Parent view, HTML in courses/fx: no markup gets through");
  ok(pv.writes.every(w => w.id === "p1" || w.id.startsWith("p1/")), "Parent view: nothing written to the student's documents");
  done();
})().catch(e => { console.log("FAIL crashed: " + (e.stack || e)); console.log("RESULT " + P + "/" + (P + F + 1)); process.exit(1); });
