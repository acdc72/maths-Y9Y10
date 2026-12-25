// PR 8b "y10-mock": the Year 10 mock test (docs/mock-test-y10.md): three fixed mock tests (A, B, C), 2 papers each, 15 typed questions, 30 minutes.
// Runs the app's script with a mock DOM and a controlled clock. Checks:
//  1. structure: the registry (y10 has mock 'y10', s3 keeps mock true, no other course has a mock test); 6 papers of 15 (3 A, 5 B, 4 C, 3 D in that order); the two unit lists
//     cover the 18 main units once each and never an Extension unit; no multiple choice; the one figure; IDs and version of content/y10-mock.js;
//  2. loading: the bank is not loaded on the home page or the intro; a load error starts nothing and shows the message; leaving the intro while it loads starts nothing;
//  3. the intro: lists exactly the units of the paper that are not marked Done; says so if the paper was done before;
//  4. the flow: type, Back, Next, the grid, flag, change an answer: each is saved on the device; resume after a reload; submit asks first and gives the number of blank
//     questions; discard keeps nothing; no hint, answer or working while the paper is open;
//  5. time: the 5-minute warning; time-out while the page is open; time-out while it is closed (finish time = end time, time used 30:00); time-out while the bank cannot load
//     (nothing is lost, it is submitted later); untimed has no end;
//  6. marking: every answer, alt and "ok" form is right and every "no" form is not right (real markAnswer); a blank is wrong; a paper with every answer right scores 15 / 15;
//  7. the result: by unit and by level add up to 15; a study button only for a unit with a mistake; only wrong and blank questions in the review, in paper order;
//  8. DATA SAFETY: with each course open (y9, s2, s3, s4, y10) cleanMock, mergeMock and mergeData keep Year 10 and OC results unchanged; a signed-in student who syncs with
//     another course open keeps both; an OC result is never shown as a Year 10 result and the other way round; another user does not see the paper in progress;
//  9. cleaning: a bad paper name, 14 or 16 answers, a mark for a blank answer, a score that differs from the marks, a text longer than 80 characters, bad shapes;
// 10. blocked while a paper is in progress: units, Review mistakes, the gallery, the ability test, course switching, the Parent view; open again after submit and discard;
// 11. no question, answer or working of the bank in Practice, Review mistakes, the gallery or the Parent view; nothing reaches Today, mistakes, scores or Mark Done;
// 12. typed HTML is shown as text;
// 13. the OC mock test screens (home card with a paper in progress, a question, the result, the Parent view) are the same as the page of origin/main (S_BASE_REF overrides it);
// 14. deliberate faults: each one must make a check fail.
// A page without YM_BANK (main before this PR) passes with "nothing to check". Usage: node y10-mock.test.js [path/to/index.html].
const fs = require("fs"), path = require("path"), crypto = require("crypto"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const codeOf = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const CODE = codeOf(fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8"));
const clone = x => JSON.parse(JSON.stringify(x));
const tick = () => new Promise(r => setImmediate(r)), settle = async () => { for (let i = 0; i < 6; i++) await tick(); };
if (!/const YM_BANK=/.test(CODE)) { console.log("PASS this index.html has no Year 10 mock test yet (main before PR 8b): nothing to check"); console.log("RESULT 1/1"); process.exit(0); }

let NOW = Date.parse("2026-12-26T09:00:00+11:00");
Date.now = () => NOW;
let IV = 0; globalThis.setInterval = () => ++IV; globalThis.clearInterval = () => {};
const loadJs = f => { let g = null; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, "content", f), "utf8"))(x => { g = x; }); return g; };
const CONTENT = Object.fromEntries(["y10", "s2", "s3", "s4"].map(c => [c, loadJs(c + ".js")]));
const BANK_FILE = fs.readFileSync(path.join(ROOT, "content", "y10-mock.js"), "utf8");
const loadBankObj = () => { let g = null; new Function("registerY10Mock", BANK_FILE)(x => { g = x; }); return clone(g); };
const py = fs.readFileSync(path.join(__dirname, "sympy_y10_mock.py"), "utf8");
const DATA = py.match(/BANK_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l));
process.on("unhandledRejection", () => {});
const PAPERS = ["A1", "A2", "B1", "B2", "C1", "C2"];
const MAIN = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20];

// ---- a fresh app on a page: mock DOM, localStorage, Firebase, a clock, and a mock "script load" for the bank file
function makeApp(code, o = {}) {
  const store = o.store || {}, cloud = o.cloud || null, els = {}, loads = [], held = [], hold = { app: null, mode: o.hold || "ok" }, toasts = [];
  const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, disabled: false, classList: { toggle() {}, add() {}, remove() {}, contains: () => false }, append() {}, appendChild() {},
    setAttribute() {}, remove() {}, focus() {}, addEventListener() {}, querySelectorAll: () => [] });
  const el = id => els[id] || (els[id] = mk(id));
  { const tv = el("testView"); let v = ""; Object.defineProperty(tv, "innerHTML", { get: () => v, set: x => { v = x; for (const k of ["ymTimed", "ymUntimed", "qi_m", "ymNote", "ymTimer", "ymAsk", "ymCount", "ymGrid", "ymDiscardPanel"]) delete els[k]; } }); }
  globalThis.window = { scrollTo() {}, addEventListener() {} }; globalThis.__toasts = toasts;
  const head = { appendChild(s) { loads.push(String(s.src)); const go = () => { if (hold.mode === "fail") { s.onerror && s.onerror(); return; }
    new Function("registerY10Mock", BANK_FILE)(hold.app.registerY10Mock); s.onload && s.onload(); }; if (hold.mode === "hold") held.push(go); else go(); } };
  const document = { getElementById: el, querySelector: () => mk("q"), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), head, execCommand: () => true, addEventListener() {} };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
  const writes = []; let authCb;
  const docRef = id => ({ get: async () => ({ exists: !!(cloud && cloud[id]), data: () => clone(cloud[id]) }),
    set: async (d, op) => { writes.push({ id, keys: Object.keys(d), o: op }); if (cloud) cloud[id] = op && op.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...op.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : { ...(cloud[id] || {}), ...clone(d) }; } });
  const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: () => ({ doc: docRef, where: () => ({ get: async () => ({ docs: [] }) }) }) }) };
  firebase.firestore = require(path.join(__dirname, "fs-compat.js"))(firebase.firestore);
  const app = new Function("document", "localStorage", "firebase", "alert", "navigator", code + `;const __T=globalThis.__toasts;showToast=t=>__T.push(t);return{
    get mockTests(){return mockTests},set mockTests(v){mockTests=v},get abilityTests(){return abilityTests},set abilityTests(v){abilityTests=v},get history(){return history},get mistakes(){return mistakes},
    get progress(){return progress},set progress(v){progress=v},get chapterScores(){return chapterScores},get goalByDay(){return goalByDay},get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS},
    get QBYID(){return QBYID},get CHBYID(){return CHBYID},get mkRun(){return mkRun},set mkRun(v){mkRun=v},get ymRun(){return typeof ymRun==='undefined'?null:ymRun},set ymRun(v){ymRun=v},
    cleanMock,mergeMock,mergeData,normData,snapshot,saveProgress,cleanStudent,parentStats,goHome,renderHome,showView,isCorrect,markAnswer,hashId,
    registerCourseContent,useCourse,courseById,switchCourse,openChapter,openReview,renderGallery,openParent,abIntro,abilityHtml,mkBlock,mkBusy,mkKey,mkCurrent,mkShow,mkResult,mkHomeHtml,mkParentHtml,
    COURSES,COURSE_FIELDS,MK_LOAD_MSG,sydneyDate,Y9_CHAPTERS,ASSESSMENT,
    ...(typeof YM_BANK!=='undefined'?{YM_BANK,YM_UNITS,YM_PAPERS,YM_N,YM_MIN,registerY10Mock,ymIntro,ymStart,ymGo,ymFlag,ymType,ymSubmitAsk,ymKeepGoing,ymFinish,
      ymDiscardAsk,ymDiscard,ymResume,ymResult,ymHomeHtml,ymParentHtml,ymCleanOne,ymCurrent,ymTick,ymOnReturn,ymUser,ymTests,ocTests,ymLast,loadY10Mock,ymHere}:{})};`)(document, localStorage, firebase, () => {}, {});
  hold.app = app;
  if (o.course !== null) { for (const c of Object.keys(CONTENT)) app.registerCourseContent(structuredClone(CONTENT[c])); }
  if (o.course) app.useCourse(app.courseById(o.course));
  return { app, els, el, store, writes, cloud, loads, held, hold, toasts, auth: () => authCb };
}
const bankFor = A => { A.app.registerY10Mock(loadBankObj()); return A.app.YM_BANK.questions; };
const RIGHT = q => q.a;
// play a paper: open the intro, start, type an answer for every question (ans(q, i)), and submit if fin
async function play(A, paper, mode, ans, fin = true) {
  const { app, el } = A; app.ymIntro(paper); app.ymStart(paper, mode); await settle(); const r = app.ymRun;
  if (!r) return null;
  for (let i = 0; i < 15; i++) { const q = app.YM_BANK.byId.get(r.qids[i]); app.ymGo(i); const v = ans(q, i); if (v) { el("qi_m").value = v; app.ymType(); } }
  if (fin) { app.ymSubmitAsk(); app.ymFinish(false); await settle(); }
  return r;
}
const nearWords = (() => { // the rule of tests/y10-bank.test.js
  const unesc = s => String(s).replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'"), plain = s => unesc(String(s).replace(/<[^>]+>/g, " "));
  const SUPS = "⁰¹²³⁴⁵⁶⁷⁸⁹", words = s => plain(s).toLowerCase().match(/[a-z]{2,}/g) || [], numset = s => plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/g, c => " " + SUPS.indexOf(c) + " ").match(/\d+(?:\.\d+)?/g) || [];
  const maths = s => plain(s).replace(/[−–]/g, "-").replace(/\b[a-z]{2,}\b/gi, " ").replace(/[\s.,?:;'"]/g, ""), letters = s => maths(s).replace(/[a-zθ]/gi, "v");
  const jac = (a, b) => { const A = new Set(a), B = new Set(b); let i = 0; A.forEach(t => B.has(t) && i++); return i / (A.size + B.size - i || 1); };
  return (x, y) => { const wx = words(x.q), wy = words(y.q), jw = jac(wx, wy), nx = numset(x.q), ny = numset(y.q), m1 = letters(x.q);
    return (m1.length >= 5 && m1 === letters(y.q)) || (wx.length >= 12 && wy.length >= 12 && jw >= 0.9) || (nx.length >= 2 && nx.join(",") === ny.join(",") && wx.length >= 6 && wy.length >= 6 && jw >= 0.6) ? jw : null; };
})();
let BASE = null; { const ref = process.env.S_BASE_REF || "origin/main"; try { BASE = codeOf(execSync(`git show ${ref}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] })); } catch (e) {} }
const rowsOf = html => [...html.matchAll(/<div class="ph-ch" data-(?:ch|l)="([^"]+)">[\s\S]*?<span class="ph-ch-score">(\d+) \/ (\d+)<\/span>/g)].map(m => [m[1], +m[2], +m[3]]);
const ocResult = (app, n = 0) => { const qs = [...app.QBYID.values()].filter(q => q.s === "L3").slice(0, 35).map(q => q.id), L = "ABCDE";
  return { id: "mk-abc12" + n + "-abcdef", startedAt: "2026-12-10T00:00:00.000Z", finishedAt: "2026-12-10T00:30:00.000Z" , mode: "timed", secondsUsed: 1800, autoSubmitted: false, qids: qs, answers: qs.map((_, i) => L[i % 5]), flagsCount: 2, score: 14, relaxed: [] }; };

// ======================================================================================= the suite (run on the real page, then on faulty pages)
async function suite(code, full) {
  const R = [], ok = (c, m) => R.push([!!c, m]);
  const sec = async (name, f) => { try { NOW = Date.parse("2026-12-26T09:00:00+11:00"); await f(); } catch (e) { ok(false, name + ": crashed: " + (e && e.stack ? e.stack.split("\n").slice(0, 3).join(" | ") : e)); } };
  const mkApp = (course = "y10", o = {}) => makeApp(code, { course, ...o });
  const KEY = "mockRun:y10:local", J = x => JSON.stringify(x);

  await sec("structure", async () => {
    const A = mkApp(), { app } = A, Q = bankFor(A), main = app.CHAPTERS.filter(c => !c.ext).map(c => c.id), ext = app.CHAPTERS.filter(c => c.ext).map(c => c.id);
    ok(app.courseById("y10").mock === "y10" && app.courseById("s3").mock === true && app.COURSES.filter(c => c.mock).map(c => c.id).join() === "s3,y10" || app.COURSES.filter(c => c.mock).map(c => c.id).sort().join() === "s3,y10",
      "registry: mock 'y10' on y10, mock true on s3, no other course has a mock test");
    ok(app.YM_PAPERS.join() === PAPERS.join() && app.YM_N === 15 && app.YM_MIN === 30, "6 papers (A1 to C2) of 15 questions and 30 minutes");
    const U = [...app.YM_UNITS[1], ...app.YM_UNITS[2]];
    ok(J([...U].sort((a, b) => a - b)) === J(MAIN) && ext.length === 4 && U.every(u => !ext.includes(u)) && main.length === 18, "YM_UNITS: the two lists cover the 18 main units once each, never an Extension unit (108, 113, 117, 120)");
    ok(Q.length === 90 && Q.every((q, i) => q.id === DATA[i].id && q.p === DATA[i].p && q.u === DATA[i].u && q.s === DATA[i].s && q.q === DATA[i].q && q.a === DATA[i].a && J(q.alts) === J(DATA[i].alts) && q.h === DATA[i].h), "the bank: 90 questions with the IDs, texts, answers and workings of the approved data");
    ok(Q.every(q => /^y10M[ABC][12]-[0-9a-z]{7}$/.test(q.id) && q.id === "y10M" + q.p + "-" + app.hashId("y10M|" + q.p + "|" + q.q)), "every ID is y10M<paper>- plus the hash of its paper and text");
    ok(PAPERS.every(p => { const L = Q.filter(q => q.p === p); return L.length === 15 && L.map(q => q.s).join("") === "AAABBBBBCCCCDDD" && new Set(L.map(q => q.u)).size === new Set(app.YM_UNITS[p[1]]).size && L.every(q => app.YM_UNITS[p[1]].includes(q.u)) &&
      Object.values(L.reduce((m, q) => (m[q.u] = (m[q.u] || 0) + 1, m), {})).every(n => n <= 2); }), "each paper: 15 questions, levels 3 A, 5 B, 4 C, 3 D in order, exactly its unit list, each unit once or twice");
    ok(Q.every(q => !q.mc && !q.idq) && Q.filter(q => q.fig).length === 1 && Q.indexOf(Q.find(q => q.fig)) === 19 && Q.find(q => q.fig).fig.t === "nested", "no multiple choice; one figure: question 5 of paper A2, type nested");
    ok(!/"(id|ok|no)":/.test(BANK_FILE) && crypto.createHash("sha256").update(BANK_FILE).digest("hex").slice(0, 10) === (CODE.match(/const YM_BANK=\{id:'y10',file:'content\/y10-mock\.js',version:'([0-9a-f]{10})'/) || [])[1], "the file has no check value (id, ok, no) and its hash is the version in index.html");
    ok(Q.every(q => !app.QBYID.has(q.id)) && !app.CHAPTERS.some(c => c.questionPool && c.questionPool.some(q => Q.some(b => b.q === q.q))), "no bank question is in Practice (QBYID, the units' question pools)");
  });

  await sec("loading", async () => {
    const A = mkApp(), { app, loads, hold, toasts } = A; app.renderHome(); app.ymIntro("A1");
    ok(loads.length === 0 && !app.YM_BANK.loaded, "the bank is not loaded on the home page or the intro");
    hold.mode = "fail"; app.ymStart("A1", "timed");
    await settle(); ok(!app.ymRun && !A.store[KEY] && toasts.includes(app.MK_LOAD_MSG) && !app.YM_BANK.loaded, "a load error starts nothing, saves nothing and shows the message");
    hold.mode = "hold"; app.ymIntro("A1"); app.ymStart("A1", "untimed"); await settle(); ok(!app.ymRun && A.held.length === 1, "while the file loads, nothing starts yet");
    app.goHome(); A.held.forEach(f => f()); await settle(); ok(!app.ymRun && !A.store[KEY], "the student left the intro while it loaded: nothing starts");
    { const N = mkApp(), n = N.app; n.ymIntro("B2"); n.ymStart("B2", "untimed"); await settle(); ok(n.ymRun && n.ymRun.paper === "B2" && n.ymRun.mode === "untimed" && n.YM_BANK.loaded && N.loads.length === 1 && /^content\/y10-mock\.js\?v=[0-9a-f]{10}$/.test(N.loads[0]), "a normal start loads the file once (with ?v=) and starts the paper"); }
  });

  await sec("intro", async () => {
    const A = mkApp(), { app, el } = A; app.progress = { 2: true, 3: true, 5: true };
    app.ymIntro("A1"); let h = el("testView").innerHTML, no = [2, 3, 4, 5, 7, 9, 11, 14, 17, 20].filter(u => ![2, 3, 5].includes(u)).map(u => app.CHBYID.get(u));
    const listed = [...(h.match(/id="ymNotDone"[\s\S]*?<\/ul>/) || [""])[0].matchAll(/<li>([^<]*)<\/li>/g)].map(m => m[1]);
    ok(J(listed) === J(no.map(u => u.num + " · " + u.title)) && /7 units/.test(h) && /id="ymTimed"/.test(h) && /id="ymUntimed"/.test(h) && /calculator is allowed/.test(h) && /There are no hints/.test(h), "the intro lists exactly the units of paper A1 not marked Done (7), the rules, Timed and Untimed");
    app.progress = Object.fromEntries(MAIN.map(u => [u, true])); app.ymIntro("A1"); h = el("testView").innerHTML; ok(!/id="ymNotDone"/.test(h) && !/id="ymAgain"/.test(h), "every unit Done: no list; never done: no 'did this paper' line");
    app.progress = { 1: true }; app.ymIntro("A2"); h = el("testView").innerHTML; ok(/id="ymNotDone"/.test(h) && !/<li>Unit 1 /.test(h) && /7 units/.test(h), "paper A2 (units 1, 6, 8, 12, 15, 16, 18, 19): unit 1 Done, the other 7 listed");
    await play(A, "A1", "untimed", () => ""); app.ymIntro("A1"); h = el("testView").innerHTML; ok(/id="ymAgain"/.test(h) && /0 \/ 15/.test(h) && /same, so a new score tells you less/.test(h), "a paper done before says so (with its score)");
    app.ymIntro("A2"); ok(!/id="ymAgain"/.test(el("testView").innerHTML), "another paper is not marked as done");
  });

  await sec("flow", async () => {
    const A = mkApp(), { app, el, store } = A; bankFor(A); app.ymIntro("A1"); ok(app.ymStart("A1", "timed") === true, "Timed: a paper starts"); await settle();
    const r = app.ymRun, saved = () => JSON.parse(store[KEY] || "null"), Q = i => app.YM_BANK.byId.get(r.qids[i]);
    ok(r.qids.length === 15 && J(r.qids) === J(app.YM_BANK.questions.filter(q => q.p === "A1").map(q => q.id)) && Date.parse(r.endsAt) - NOW === 30 * 60000 && saved() && saved().paper === "A1" && saved().i === 0 && !("key" in saved()), "the paper is the 15 questions of A1 in order, ends in 30 minutes (wall clock) and is saved on the device");
    let h = el("testView").innerHTML;
    ok(/Mock A, Paper 1 · Question 1 of 15/.test(h) && h.includes(Q(0).q) && !h.includes(Q(0).h) && !h.includes(">" + Q(0).a + "<") && !/class="q-hint/.test(h) && (h.match(/class="mk-cell/g) || []).length === 15 && /0 of 15 answered/.test(h), "the first question: its text, no hint or answer, a grid of 15, '0 of 15 answered'");
    el("qi_m").value = "36"; app.ymType(); ok(saved().answers[0] === "36" && app.ymRun.answers[0] === "36", "typing is saved on the device after every key");
    app.ymGo(1); ok(saved().i === 1 && /Question 2 of 15/.test(el("testView").innerHTML), "Next: question 2, saved");
    el("qi_m").value = "x"; app.ymType(); app.ymFlag(); ok(saved().flags[1] === true && /⚑ Flagged/.test(el("testView").innerHTML) && /mk-cell ans flag cur/.test(el("testView").innerHTML), "flag: saved, shown on the question and in the grid");
    app.ymGo(0); ok(saved().i === 0 && new RegExp('value="36"').test(el("testView").innerHTML) && /2 of 15 answered/.test(el("testView").innerHTML), "Back: question 1 with the answer typed before; the count says 2 of 15");
    el("qi_m").value = "37"; app.ymType(); ok(saved().answers[0] === "37", "changing an answer is saved");
    app.ymGo(14); ok(/id="ymNext"[^>]*disabled/.test(el("testView").innerHTML) && !/id="ymBack"[^>]*disabled/.test(el("testView").innerHTML), "question 15: Next is off, Back is on"); app.ymGo(15); app.ymGo(-1); ok(app.ymRun.i === 14, "a question number outside 1-15 does nothing");
    // reload: a new app on the same device storage
    const B = mkApp("y10", { store }); const b = B.app; b.renderHome(); const home = B.el("mockSlot").innerHTML;
    ok(/id="ymResume"/.test(home) && /Mock A, Paper 1 is in progress: 2 of 15 answered/.test(home) && /id="ymDiscard"/.test(home) && !/data-paper=/.test(home), "after a reload the home card says 'in progress' with Resume and Discard (no paper buttons)");
    b.ymResume(); await settle(); ok(b.ymRun && b.ymRun.i === 14 && b.ymRun.answers[0] === "37" && b.ymRun.flags[1] === true && b.ymRun.id === r.id && /Question 15 of 15/.test(B.el("testView").innerHTML), "Resume: the same paper, the same question, answers and flags");
    // submit asks first
    ok(/id="ymSubmit" onclick="ymSubmitAsk\(\)"/.test(B.el("testView").innerHTML), "the 'Submit the test' button only asks (it does not submit)");
    b.ymSubmitAsk(); const ask = B.el("ymAsk").innerHTML; ok(/13 questions are not answered/.test(ask) && b.mockTests.length === 0 && /id="ymKeep"/.test(ask), "Submit asks first and says how many are blank (13); nothing is saved yet");
    b.ymKeepGoing(); ok(B.el("ymAsk").innerHTML === "" && b.mockTests.length === 0, "Keep going closes the question");
    b.ymSubmitAsk(); b.ymFinish(false); await settle(); const t = b.ymTests()[0];
    ok(b.ymTests().length === 1 && t.paper === "A1" && t.answers[0] === "37" && t.answers[1] === "x" && t.marks.every(m => m === false) && t.score === 0 && t.flagsCount === 1 && t.mode === "timed" && !t.autoSubmitted && !B.store[KEY] && b.ymRun === null, "submit: one result with the answers as typed, marks, the flag count; the paper in progress is gone");
    // discard keeps nothing
    const C = mkApp(); bankFor(C); C.app.ymIntro("B1"); C.app.ymStart("B1", "untimed"); await settle(); el; C.el("qi_m").value = "5"; C.app.ymType(); C.app.renderHome();
    C.app.ymDiscardAsk(); ok(/id="ymDiscardYes"/.test(C.el("ymDiscardPanel").innerHTML) && C.store[KEY], "Discard asks first; nothing is removed yet");
    C.app.ymDiscard(); ok(!C.store[KEY] && C.app.ymRun === null && C.app.mockTests.length === 0 && C.app.ymCurrent() === null, "Discard: the paper is gone and no result is added");
  });

  await sec("time", async () => {
    // the 5-minute warning
    let A = mkApp(), { app, el, toasts, store } = A; bankFor(A); app.ymIntro("A2"); app.ymStart("A2", "timed"); await settle();
    NOW += 24 * 60000; app.ymTick(); ok(!toasts.some(t => /5 minutes left/.test(t)) && !/5 minutes left/.test(el("ymNote").textContent), "6 minutes left: no warning");
    NOW += 60000 + 1000; app.ymTick(); ok(toasts.some(t => /5 minutes left/.test(t)) && /5 minutes left\. Check your answers/.test(el("ymNote").textContent) && /4:5\d/.test(el("ymTimer").textContent), "at 5 minutes left: a warning (toast and note) and the clock");
    // time-out while the page is open
    NOW += 5 * 60000; el("qi_m"); app.ymTick(); await settle(); let t = app.ymTests()[0];
    ok(t && t.autoSubmitted === true && t.secondsUsed === 1800 && t.finishedAt === new Date(Date.parse(t.startedAt) + 30 * 60000).toISOString() && !store[KEY] && app.ymRun === null && /The time ran out/.test(el("testView").innerHTML), "time-out while open: submitted, 30:00 used, finished at the end time, the result shows");
    // time-out while the page is closed (typed answers kept)
    NOW = Date.parse("2026-12-26T09:00:00+11:00"); const st = {}; A = mkApp("y10", { store: st }); bankFor(A); A.app.ymIntro("C1"); A.app.ymStart("C1", "timed"); await settle(); A.el("qi_m").value = "abc"; A.app.ymType();
    const startedAt = A.app.ymRun.startedAt; NOW += 3 * 3600 * 1000; const B = mkApp("y10", { store: st }); B.app.renderHome(); await settle(); B.app.ymResume(); await settle(); t = B.app.ymTests()[0];
    ok(t && t.autoSubmitted && t.secondsUsed === 1800 && t.finishedAt === new Date(Date.parse(startedAt) + 30 * 60000).toISOString() && t.answers[0] === "abc" && !st[KEY], "time-out while the page was closed: on return it is submitted at the END time (not the time of return), 30:00 used, answers kept");
    // time-out while the bank cannot load: nothing lost, submitted later
    NOW = Date.parse("2026-12-26T09:00:00+11:00"); const s2 = {}; A = mkApp("y10", { store: s2 }); bankFor(A); A.app.ymIntro("C2"); A.app.ymStart("C2", "timed"); await settle(); A.el("qi_m").value = "7"; A.app.ymType();
    const id0 = A.app.ymRun.id; NOW += 40 * 60000; const C = mkApp("y10", { store: s2, hold: "fail" }); C.app.renderHome(); C.app.ymTick = C.app.ymTick; C.app.ymCurrent(); C.app.ymTick(); await settle();
    ok(C.app.mockTests.length === 0 && s2[KEY] && JSON.parse(s2[KEY]).answers[0] === "7" && C.loads.length === 1, "time-out with the bank unreachable: nothing is lost (answers still saved, no result yet), one try made");
    C.app.ymTick(); await settle(); ok(C.loads.length === 1, "…and it does not try again within 15 seconds");
    NOW += 16000; C.hold.mode = "ok"; C.app.ymTick(); await settle(); ok(C.app.ymTests().length === 1 && C.app.ymTests()[0].id === id0 && C.app.ymTests()[0].autoSubmitted && !s2[KEY], "…after 15 seconds it tries again, and the paper is submitted with the saved answers");
    // untimed has no end
    NOW = Date.parse("2026-12-26T09:00:00+11:00"); A = mkApp(); bankFor(A); A.app.ymIntro("B1"); A.app.ymStart("B1", "untimed"); await settle();
    ok(A.app.ymRun.endsAt === "" && !("endsAt" in JSON.parse(A.store[KEY]) && JSON.parse(A.store[KEY]).endsAt) && /Time used/.test(A.el("testView").innerHTML), "untimed: no end time, the clock shows 'Time used'");
    NOW += 5 * 3600 * 1000; A.app.ymTick(); await settle(); ok(A.app.ymRun && A.app.ymTests().length === 0 && A.app.ymOnReturn() === false, "untimed: hours later it is still open");
    A.app.ymSubmitAsk(); A.app.ymFinish(false); await settle(); ok(A.app.ymTests()[0].mode === "untimed" && A.app.ymTests()[0].autoSubmitted === false && A.app.ymTests()[0].secondsUsed === 5 * 3600, "untimed: submitted by the student, the time used is the real time, not auto-submitted");
  });

  if (full) await sec("marking", async () => {
    const A = mkApp(), { app } = A, Q = bankFor(A), mp = [];
    DATA.forEach((d, i) => { const q = Q[i]; for (const f of [q.a, ...q.alts, ...d.ok]) { if (app.markAnswer(f, q) !== "right") mp.push(`${d.id}: "${f}" should be right, gets ${app.markAnswer(f, q)}`); if (!app.isCorrect(f, q)) mp.push(`${d.id}: isCorrect("${f}")`); }
      for (const f of d.no) if (app.markAnswer(f, q) === "right") mp.push(`${d.id}: "${f}" should not be right`); });
    ok(!mp.length, "marking: every answer, alt and approved ok form is right, every approved no form is not right (" + DATA.reduce((n, d) => n + 1 + d.alts.length + d.ok.length + d.no.length, 0) + " forms)" + (mp.length ? " — " + mp.slice(0, 8).join(" | ") + (mp.length > 8 ? ` (+${mp.length - 8})` : "") : ""));
    // a paper with every answer right: 15 / 15 for every paper; every answer blank: 0
    for (const p of PAPERS) { const B = mkApp(); bankFor(B); await play(B, p, "untimed", q => q.a); const t = B.app.ymTests()[0]; ok(t && t.score === 15 && t.marks.every(Boolean) && /15 \/ 15/.test(B.el("testView").innerHTML) && /Every question right/.test(B.el("testView").innerHTML), `paper ${p} with every answer right: 15 / 15`); }
    { const B = mkApp(); bankFor(B); await play(B, "B2", "untimed", () => ""); ok(B.app.ymTests()[0].score === 0 && B.app.ymTests()[0].marks.every(m => m === false), "every answer blank: 0 / 15 (a blank is wrong)"); }
    { const B = mkApp(); bankFor(B); await play(B, "B2", "untimed", (q, i) => i % 3 === 0 ? q.a : i % 3 === 1 ? "" : "wrong answer 999"); const t = B.app.ymTests()[0]; ok(t.score === 5 && t.marks.filter(Boolean).length === 5, "5 right, 5 blank, 5 wrong: 5 / 15"); }
    const others = [...app.Y9_CHAPTERS.flatMap(c => c.questionPool), ...app.ASSESSMENT, ...CONTENT.s4.units.flatMap(u => u.questionPool), ...CONTENT.y10.units.flatMap(u => u.questionPool)];
    const ab = (() => { let g = null; new Function("registerAbilityBank", fs.readFileSync(path.join(ROOT, "content", "y10-ability.js"), "utf8"))(x => { g = x; }); return g.questions; })();
    const dp = []; Q.forEach(x => [...others, ...ab].forEach(o => { if (nearWords(x, o) != null) dp.push(`${x.id} ~ ${o.id || "?"} "${String(o.q).slice(0, 40)}"`); }));
    ok(!dp.length, `no bank question is a near-duplicate of one of the ${others.length + ab.length} Year 9, Years 7-8, Year 10 Practice, Year 9 ability test and Year 10 ability test questions` + (dp.length ? " — " + dp.slice(0, 8).join(" | ") + (dp.length > 8 ? ` (+${dp.length - 8})` : "") : ""));
    const di = []; Q.forEach((x, i) => Q.forEach((o, j) => { if (j > i && nearWords(x, o) != null) di.push(`${x.id} ~ ${o.id}`); }));
    ok(!di.length, "no two bank questions are near-duplicates" + (di.length ? " — " + di.slice(0, 8).join(" | ") : ""));
  });

  await sec("result", async () => {
    const A = mkApp(), { app, el } = A, Q = bankFor(A);
    // paper A2: right on every second question, blank on every third of the rest
    const mine = i => i % 2 === 0 ? "ok" : i % 3 === 1 ? "blank" : "wrong"; await play(A, "A2", "untimed", (q, i) => ({ ok: q.a, blank: "", wrong: "wrong answer 999" })[mine(i)]);
    const t = app.ymTests()[0], h = el("testView").innerHTML, L = Q.filter(q => q.p === "A2");
    ok(/id="ymScore">8 \/ 15</.test(h) && t.score === 8, "the result: the score out of 15 (8 right: every second question)");
    const units = rowsOf(h.match(/id="ymByUnit"[\s\S]*?<\/section>/)[0]), levels = rowsOf(h.match(/id="ymByLevel"[\s\S]*?<\/section>/)[0]);
    ok(units.length === 8 && units.reduce((s, x) => s + x[2], 0) === 15 && units.reduce((s, x) => s + x[1], 0) === 8 && levels.length === 4 && levels.reduce((s, x) => s + x[2], 0) === 15 && levels.reduce((s, x) => s + x[1], 0) === 8 && J(levels.map(x => x[2])) === J([3, 5, 4, 3]), "by unit (8 units) and by level (A B C D = 3 5 4 3) add up to 15 and to the score");
    const want = {}; L.forEach((q, i) => { want[q.u] = want[q.u] || [0, 0]; want[q.u][1]++; if (mine(i) === "ok") want[q.u][0]++; });
    ok(units.every(([u, a, n]) => J(want[u]) === J([a, n])), "each unit's score is right: " + J(units.map(x => x.join("/"))));
    const withBtn = [...h.matchAll(/data-ch="(\d+)"[^]*?<\/div>/g)].filter(m => /ym-study/.test(m[0])).map(m => +m[1]);
    ok(J(withBtn.sort((a, b) => a - b)) === J(Object.keys(want).filter(u => want[u][0] < want[u][1]).map(Number).sort((a, b) => a - b)) && /Study Unit \d+/.test(h), "a 'Study unit' button only for a unit with a mistake");
    const rev = [...h.matchAll(/class="mk-rev" data-i="(\d+)"/g)].map(m => +m[1]);
    ok(J(rev) === J(L.map((_, i) => i).filter(i => mine(i) !== "ok")) && /Questions to look at again \(7\)/.test(h), "the review lists only the 7 wrong or blank questions, in paper order");
    ok(L.filter((_, i) => mine(i) !== "ok").every(q => h.includes(q.q) && h.includes(q.h) && h.includes("<b>" + q.a.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</b>")) && L.filter((_, i) => mine(i) === "ok").every(q => !h.includes(q.q)) && /Not answered/.test(h) && /wrong answer 999/.test(h), "each listed question shows its text, 'Your answer', the correct answer and the working; a right question is not shown");
    ok(app.ymLast("A2").id === t.id && /data-paper="A2"/.test(app.ymHomeHtml()) && /✅ Mock A, Paper 2/.test(app.ymHomeHtml()) && /8 \/ 15/.test(app.ymHomeHtml()) && /id="ymLastReview"/.test(app.ymHomeHtml()), "the home card: the paper is ticked with its score, and 'See the review' shows");
    app.ymResult(t.id); ok(el("testView").innerHTML === h, "'See the review' shows the same result again");
    const ph = app.ymParentHtml(app.mockTests); ok(/id="phY10MockTable"/.test(ph) && /Mock A, Paper 2/.test(ph) && /8 \/ 15/.test(ph) && /\(untimed\)/.test(ph) && /No mock test done yet/.test(app.ymParentHtml([])), "the Parent view: a table with the paper, the score out of 15 and the time; 'No mock test done yet' when empty");
  });

  await sec("data safety", async () => {
    const Y = mkApp(); bankFor(Y); await play(Y, "B1", "timed", (q, i) => i < 7 ? q.a : "bad"); const y10res = clone(Y.app.ymTests()[0]);
    const oc = ocResult(mkApp("s3").app); ok(y10res.score === 7 && y10res.paper === "B1", "a Year 10 result and an OC result to test with");
    const both = [oc, y10res].sort((a, b) => a.finishedAt < b.finishedAt ? -1 : 1);
    for (const course of ["y9", "s2", "s3", "s4", "y10"]) {
      const A = mkApp(course), { app } = A; bankFor(A);
      const c = app.cleanMock(clone(both)); ok(app.ACTIVE.id === course && J(c.find(t => t.paper)) === J(y10res) && J(c.find(t => !t.paper)) === J(oc) && c.length === 2, `${course} open: cleanMock keeps a Year 10 result and an OC result unchanged`);
      ok(J(app.mergeMock(clone([y10res]), clone([oc]))) === J(app.mergeMock(clone([oc]), clone([y10res]))) && app.mergeMock(clone([y10res]), clone([oc])).length === 2 && J(app.mergeMock(clone(both), clone(both))) === J(c), `${course} open: mergeMock keeps both, in either order, and a copy with itself changes nothing`);
      const md = app.mergeData({ mockTests: clone([y10res]), progress: { 1: true } }, { mockTests: clone([oc]) }); ok(md.mockTests.length === 2 && J(md.mockTests.find(t => t.paper)) === J(y10res) && J(md.mockTests.find(t => !t.paper)) === J(oc), `${course} open: mergeData keeps both`);
      ok(app.normData({ mockTests: clone(both) }).mockTests.length === 2, `${course} open: normData keeps both`);
    }
    // an OC result is never shown as a Year 10 result, and the other way round
    { const A = mkApp("y10"), { app } = A; bankFor(A); app.mockTests = clone([oc]);
      ok(app.ymTests().length === 0 && app.ocTests().length === 1 && !/ymLast/.test(app.ymHomeHtml()) && /No mock test done yet/.test(app.ymParentHtml(app.mockTests)) && !/data-paper="\w\d"[^>]*class="ab-part done/.test(app.ymHomeHtml()) && !/✅/.test(app.ymHomeHtml()), "Year 10 open with only an OC result: nothing is shown as a Year 10 result");
      const S = mkApp("s3"), s = S.app; bankFor(S); s.mockTests = clone([y10res]); const home = s.mkHomeHtml(), pv = s.mkParentHtml(s.mockTests);
      ok(s.ocTests().length === 0 && s.ymTests().length === 1 && !/Last:/.test(home) && !/<tr/.test(pv), "s3 open with only a Year 10 result: nothing is shown as an OC result (home card, Parent view)");
      const S2 = mkApp("s3"), s2 = S2.app; s2.mockTests = clone(both); ok(/Last: /.test(s2.mkHomeHtml()) && (s2.mkParentHtml(s2.mockTests).match(/<tr/g) || []).length === 2, "s3 open with both: the OC card and table show only the OC result (1 row + header)"); }
    // a signed-in student, syncing with another course open
    for (const open of ["y9", "s3", "y10"]) {
      const cloud = { u1: { progress: { 1: true } }, "u1/courses/y10": { mockTests: clone([y10res]), progress: { 1: true } }, "u1/courses/s3": { mockTests: clone([oc]), progress: { 1: true } } };
      const S = makeApp(code, { course: open, cloud }); bankFor(S);
      await S.auth()({ uid: "u1", displayName: "Test Student A", email: "student.a@example.com" }); await new Promise(r => setTimeout(r, 40));
      ok(J(cloud["u1/courses/y10"].mockTests) === J([y10res]) && J(cloud["u1/courses/s3"].mockTests) === J([oc]), `signed in with ${open} open: the Year 10 document keeps its result and the s3 document keeps its OC result`);
      ok(!("mockTests" in cloud.u1), `signed in with ${open} open: no mock test in the Year 9 legacy document users/{uid}`);
      ok(open === "y9" ? S.app.mockTests.length === 0 : J(S.app.mockTests) === J(open === "y10" ? [y10res] : [oc]), `signed in with ${open} open: the open course shows its own results`);
    }
    // a result finished while signed in is written to the Year 10 document only
    { const cloud = { u1: { progress: {} }, "u1/courses/y10": { progress: {} } }, S = makeApp(code, { course: "y10", cloud }); bankFor(S); await S.auth()({ uid: "u1", displayName: "Test Student A", email: "student.a@example.com" }); await new Promise(r => setTimeout(r, 40));
      await play(S, "A1", "untimed", () => "1"); await new Promise(r => setTimeout(r, 40)); ok((cloud["u1/courses/y10"].mockTests || []).length === 1 && cloud["u1/courses/y10"].mockTests[0].paper === "A1" && !("mockTests" in cloud.u1) && S.store["mockRun:y10:u1"] === undefined, "signed in: a finished paper is saved in the Year 10 course document, never in users/{uid}"); }
    // another user on the same device does not see the paper in progress
    { const st = {}, A = mkApp("y10", { store: st }); bankFor(A); A.app.ymIntro("A1"); A.app.ymStart("A1", "untimed"); await settle(); A.el("qi_m").value = "9"; A.app.ymType();
      ok(!!st["mockRun:y10:local"], "a paper in progress is saved under 'local' when signed out");
      const cloud = { u2: { progress: {} } }, B = makeApp(code, { course: "y10", store: st, cloud }); bankFor(B); await B.auth()({ uid: "u2", displayName: "Test Student B", email: "student.b@example.com" }); await new Promise(r => setTimeout(r, 40));
      ok(B.app.ymCurrent() === null && !/ymResume/.test(B.app.ymHomeHtml()) && !!st["mockRun:y10:local"] && !st["mockRun:y10:u2"], "another user who signs in on the same device does not see the paper in progress (it stays saved for the first user)"); }
  });

  await sec("cleaning", async () => {
    const A = mkApp(), { app } = A, Q = bankFor(A); await play(A, "C1", "timed", (q, i) => i < 4 ? q.a : i === 4 ? "" : "bad"); const g = clone(app.ymTests()[0]), cl = x => app.cleanMock(x), one = f => { const t = clone(g); f(t); return cl([t]); };
    ok(J(cl([g])) === J([g]) && g.score === 4, "a good result is kept as it is (4 / 15)");
    ok(one(t => { t.paper = "D1"; }).length === 0 && one(t => { t.paper = "a1"; }).length === 0 && one(t => { t.paper = 1; }).length === 0 && one(t => { t.paper = "A3"; }).length === 0, "a bad paper name (D1, a1, 1, A3) drops the result");
    ok(one(t => { t.answers.pop(); }).length === 0 && one(t => { t.answers.push("x"); }).length === 0 && one(t => { t.qids.pop(); }).length === 0 && one(t => { t.marks.pop(); }).length === 0 && one(t => { t.marks.push(false); }).length === 0, "14 or 16 answers, qids or marks drop the result");
    ok(one(t => { t.id = "x"; }).length === 0 && one(t => { t.mode = "slow"; }).length === 0 && one(t => { t.startedAt = "no"; }).length === 0 && one(t => { t.finishedAt = 5; }).length === 0, "a bad id, mode or date drops the result");
    ok(one(t => { t.answers[9] = ""; t.marks[9] = true; })[0].marks[9] === false, "a mark for a blank answer becomes false");
    ok(one(t => { t.score = 15; })[0].score === 4 && one(t => { t.score = -3; })[0].score === 4 && one(t => { t.marks = t.marks.map(() => true); t.answers = t.answers.map(() => "1"); })[0].score === 15, "the score is always the number of right marks (a different saved score is ignored)");
    ok(one(t => { t.marks[0] = "yes"; t.marks[1] = 1; })[0].marks.slice(0, 2).join() === "false,false" && one(t => { t.marks = t.marks.map(() => 1); }).every(r => r.score === 0), "a mark that is not true is false");
    ok(one(t => { t.answers[0] = "x".repeat(200); })[0].answers[0].length === 80 && one(t => { t.answers[0] = 55; })[0].answers[0] === "" && one(t => { t.answers[0] = { a: 1 }; })[0].answers[0] === "", "an answer longer than 80 characters is cut to 80; an answer that is not text becomes blank");
    ok(one(t => { t.qids[0] = "<img src=x>"; })[0].qids[0] === "" && one(t => { t.qids[0] = "y10MA1-zz"; })[0].qids[0] === "" && one(t => { t.qids[0] = 7; })[0].qids[0] === "" && one(t => { t.qids[0] = "y10MC1-1xagmp6"; })[0].qids[0] === "y10MC1-1xagmp6", "a question ID that is not of the form y10M<paper>-<7 characters> becomes blank");
    ok(one(t => { t.secondsUsed = 99999; })[0].secondsUsed === 1800 && one(t => { t.secondsUsed = "x"; })[0].secondsUsed === 0 && one(t => { t.mode = "untimed"; t.secondsUsed = 99999; })[0].secondsUsed === 99999 && one(t => { t.flagsCount = 99; })[0].flagsCount === 15 && one(t => { t.autoSubmitted = "true"; })[0].autoSubmitted === false, "time used is at most 30:00 when timed; flagsCount at most 15; only true counts as autoSubmitted");
    ok([null, undefined, 5, "x", [], {}, { paper: "A1" }, { paper: "A1", id: "mk-abc123-abcdef" }].every(v => cl([v]).length === 0) && cl("x").length === 0 && cl(null).length === 0 && cl({}).length === 0, "bad shapes (null, a number, a string, empty or half-empty objects, a non-list) give an empty list");
    const many = Array.from({ length: 130 }, (_, i) => { const t = clone(g); t.id = "mk-abc" + String(100 + i) + "-abcdef"; t.finishedAt = new Date(Date.UTC(2026, 11, 1, 0, i)).toISOString(); return t; });
    ok(cl(many).length === 100 && cl(many)[99].id === many[129].id, "the newest 100 results are kept");
  });

  await sec("blocked", async () => {
    const A = mkApp(), { app, toasts, el } = A, Q = bankFor(A); app.ymIntro("A1"); app.ymStart("A1", "untimed"); await settle(); const busy = "Finish or discard the mock test first.";
    ok(app.mkBusy() === true && app.mkBlock() === true && toasts.at(-1) === busy, "a paper in progress makes the app busy (message: Finish or discard the mock test first.)");
    toasts.length = 0; app.openChapter(app.CHBYID.get(2)); ok(toasts.at(-1) === busy && app.ymRun, "a unit does not open"); toasts.length = 0; app.openReview(2); ok(toasts.at(-1) === busy, "Review mistakes does not open"); toasts.length = 0; app.renderGallery(); ok(toasts.at(-1) === busy, "the gallery does not open");
    toasts.length = 0; app.abIntro(1); ok(toasts.at(-1) === busy && !app.abilityTests.length, "the ability test does not start"); toasts.length = 0; const sw = await app.switchCourse("y9"); ok(sw === false && app.ACTIVE.id === "y10" && toasts.at(-1) === busy, "course switching does not work");
    const P = mkApp("y10", { store: A.store }); P.app.ymCurrent(); P.toasts.length = 0; await P.app.openParent(); ok(P.toasts.length === 0 || P.toasts.at(-1) === busy, "the Parent view (when there are students) waits");
    app.ymSubmitAsk(); app.ymFinish(false); await settle(); toasts.length = 0; ok(app.mkBusy() === false && app.mkBlock() === false && toasts.length === 0, "after submit nothing is blocked");
    app.openChapter(app.CHBYID.get(2)); ok(toasts.length === 0, "after submit a unit opens");
    app.ymIntro("A2"); app.ymStart("A2", "untimed"); await settle(); ok(app.mkBusy(), "a second paper starts"); app.ymDiscard(); toasts.length = 0; ok(!app.mkBusy() && !app.mkBlock(), "after discard nothing is blocked");
    app.ymIntro("A1"); app.ymStart("A1", "untimed"); await settle(); const run = app.ymRun; app.ymIntro("B1"); ok(toasts.at(-1) === busy && app.ymRun === run, "a second paper cannot start while one is in progress");
    // the OC mock test in s3 keeps its own message
    const S = mkApp("s3"); const oc = S.app; const L3 = [...oc.QBYID.values()].filter(q => q.s === "L3").slice(0, 35).map(q => q.id);
    S.store["mockRun:s3:local"] = J({ id: "mk-abc123-abcdef", startedAt: new Date(NOW).toISOString(), mode: "untimed", qids: L3, answers: Array(35).fill(""), flags: Array(35).fill(false), i: 0, relaxed: [] });
    S.toasts.length = 0; oc.openChapter(oc.CHBYID.get(oc.CHAPTERS[0].id)); ok(S.toasts.at(-1) === "Finish or discard the OC mock test first.", "s3: the OC mock test keeps its own message (Finish or discard the OC mock test first.)");
  });

  await sec("no leaks", async () => {
    const A = mkApp(), { app, el } = A, Q = bankFor(A); const snap = () => J({ h: app.history, m: app.mistakes, s: app.chapterScores, p: app.progress, g: app.goalByDay, a: app.abilityTests }); const before = snap();
    await play(A, "C2", "untimed", (q, i) => i % 2 ? q.a : "wrong"); await play(A, "A1", "timed", q => q.a);
    ok(snap() === before && A.app.ymTests().length === 2, "two papers done: nothing in Today, the mistakes book, scores, Mark Done, the goal or the ability tests");
    const texts = Q.flatMap(q => [q.q, q.h]).filter(t => t.length > 30), pv = app.ymParentHtml(app.mockTests) + app.mkParentHtml(app.mockTests), home = app.ymHomeHtml();
    ok(texts.every(t => !pv.includes(t) && !home.includes(t)) && Q.every(q => q.a.length < 6 || !(pv + home).includes(">" + q.a + "<")), "no question, working or answer of the bank in the Parent view or on the home card");
    app.renderHome(); const hh = (el("homeView").innerHTML || "") + (el("mockSlot").innerHTML || ""); ok(!/y10M[ABC][12]-/.test(hh + J(app.mistakes) + J(app.history)), "no bank question ID in the home page, the mistakes book or Today");
    ok(app.CHAPTERS.every(c => (c.questionPool || []).every(q => !/^y10M/.test(q.id || ""))), "no bank question in any unit's Practice pool");
    app.openReview(2); ok(!/y10M/.test(el("testView").innerHTML + el("lessonView").innerHTML), "Review mistakes shows no bank question");
  });

  await sec("typed html", async () => {
    const A = mkApp(), { app, el } = A; bankFor(A); const evil = '<img src=x onerror=alert(1)>"\'&';
    app.ymIntro("A1"); app.ymStart("A1", "untimed"); await settle(); el("qi_m").value = evil; app.ymType(); app.ymGo(1); app.ymGo(0); let h = el("testView").innerHTML;
    ok(!/<img src=x/.test(h) && /value="&lt;img src=x onerror=alert\(1\)&gt;&quot;&#39;&amp;"/.test(h), "a typed answer is escaped when the question is shown again");
    app.ymSubmitAsk(); app.ymFinish(false); await settle(); h = el("testView").innerHTML; ok(!/<img src=x/.test(h) && /&lt;img src=x onerror=alert\(1\)&gt;/.test(h), "a typed answer is escaped in the result");
    ok(!/<img/.test(app.ymHomeHtml() + app.ymParentHtml(app.mockTests)), "…and nothing typed is in the home card or the Parent view");
  });

  if (full) await sec("oc same as main", async () => {
    if (!BASE) { ok(true, "no origin/main page available: the OC screens are not compared"); return; }
    const screens = async src => { let s = 4242; const rm = Math.random; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; NOW = Date.parse("2026-12-26T09:00:00+11:00");
      try { const A = makeApp(src, { course: "s3" }), { app, el } = A, out = {}; const res = ocResult(app, 1), L3 = res.qids;
        A.store["mockRun:s3:local"] = J({ id: "mk-abc123-abcdef", startedAt: new Date(NOW - 60000).toISOString(), mode: "untimed", qids: L3, answers: L3.map((_, i) => "ABCDE"[i % 5]), flags: L3.map((_, i) => i % 7 === 0), i: 3, relaxed: [] });
        app.mockTests = app.cleanMock([res]); out.parent = app.mkParentHtml(app.mockTests); out.home = app.mkHomeHtml(); app.mkCurrent(); app.mkShow(); out.question = el("testView").innerHTML;
        delete A.store["mockRun:s3:local"]; app.mkRun = null; out.homeLast = app.mkHomeHtml(); app.mkResult(res.id); out.result = el("testView").innerHTML; return out; } finally { Math.random = rm; } };
    const a = await screens(code), b = await screens(BASE), same = Object.keys(b).filter(k => a[k] === b[k]);
    ok(Object.keys(b).length === 5 && same.length === 5 && b.question.length > 500 && b.result.length > 500, `the OC mock test screens (home card with a paper in progress, a question, the home card with a result, the result, the Parent view) are the same as origin/main (${same.length}/5)`);
  });
  return R;
}

// ======================================================================================= faults: each one must fail at least one check
const FAULTS = [
  ["cleanMockOne uses the open course, not the paper field", c => c.replace("if('paper' in t)return ymCleanOne(t);", "if(ACTIVE&&ACTIVE.id==='y10')return ymCleanOne(t);")],
  ["the marks are not saved", c => c.replace("autoSubmitted:out,qids:[...r.qids],answers:[...r.answers],marks,", "autoSubmitted:out,qids:[...r.qids],answers:[...r.answers],marks:marks.map(()=>false),")],
  ["the time-out uses the time of return", c => c.replace("fin=out?Date.parse(r.endsAt):now", "fin=now")],
  ["an answer is not escaped in the result", c => c.replace("(a?e(a):'Not answered')", "(a?a:'Not answered')")],
  ["the wrong paper is started", c => c.replace("YM_BANK.questions.filter(q=>q.p===p)", "YM_BANK.questions.filter(q=>q.p==='A1')")],
  ["the hint is shown while the paper is open", c => c.replace("'<div class=\"q-text\" id=\"ymText\">'+q.q+'</div>'", "'<div class=\"q-text\" id=\"ymText\">'+q.q+'</div><div class=\"q-hint show\">'+q.h+'</div>'")],
  ["the paper in progress is not removed on submit", c => c.replace("ymDrop();mockTests=cleanMock([...mockTests,t]);", "mockTests=cleanMock([...mockTests,t]);")],
  ["every unit gets a study button", c => c.replace("(x.ok<x.n?'<br><button", "(true?'<br><button")],
  ["an answer is not cut to 80 characters", c => c.replace("return typeof a==='string'?a.slice(0,YM_MAXLEN):'';", "return typeof a==='string'?a:'';")],
  ["a paper in progress does not block the app", c => c.replace("const mkBusy=()=>!!(mkCurrent()||ymCurrent());", "const mkBusy=()=>!!mkCurrent();")],
  ["ocTests returns every result", c => c.replace("const ocTests=()=>mockTests.filter(t=>!t.paper);", "const ocTests=()=>mockTests;")],
  ["a typed key is not saved", c => c.replace("ymRun.answers[ymRun.i]=ymText(inp.value);ymSave();", "ymRun.answers[ymRun.i]=ymText(inp.value);")],
  ["the score is read from the saved field", c => c.replace("flagsCount:cleanNum(t.flagsCount,YM_N),score:marks.filter(Boolean).length};}", "flagsCount:cleanNum(t.flagsCount,YM_N),score:cleanNum(t.score,YM_N)};}")],
  ["a mark for a blank answer is kept", c => c.replace("m===true&&!!answers[i].trim()", "m===true")],
  ["another user sees the paper in progress", c => c.replace("const key=mkKey('mockRun');if(ymRun&&ymRun.key===key)return ymRun;", "const key='mockRun:y10:local';if(ymRun&&ymRun.key===key)return ymRun;")],
  ["the bank loads on the home page", c => c.replace("function ymHomeHtml(){", "function ymHomeHtml(){if(!YM_BANK.loaded)loadY10Mock().catch(()=>{});")],
  ["submit does not ask first", c => c.replace("onclick=\"ymSubmitAsk()\">Submit the test", "onclick=\"ymFinish(false)\">Submit the test")],
  ["a Year 10 result goes into the OC Parent table", c => c.replace("(Array.isArray(list)?list:[]).filter(t=>!t.paper).reverse();", "(Array.isArray(list)?list:[]).reverse();")],
];

(async () => {
  const R = await suite(CODE, true); let P = 0, F = 0;
  for (const [c, m] of R) { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); }
  // the deliberate faults, one page each
  for (const [name, mut] of FAULTS) {
    const bad = mut(CODE); let caught;
    if (bad === CODE) { caught = false; console.log("FAIL fault could not be applied: " + name); F++; continue; }
    try { const r = await suite(bad, false); caught = r.some(([c]) => !c); } catch (e) { caught = true; }
    caught ? P++ : F++; console.log((caught ? "PASS " : "FAIL ") + "deliberate fault is caught: " + name);
  }
  console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0);
})();
