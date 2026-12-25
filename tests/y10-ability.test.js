// PR 8a "y10-ability": the Year 10 ability test and study plan (docs/ability-test.md "Year 10"), with the engine of the Year 9 ability test.
// Runs the app's script with a mock DOM and a controlled clock. Checks:
//  1. structure: the 5 parts cover the 18 main units once each and never an Extension unit; the dependency map has only main units and no cycle;
//     every Year 9 chapter of Y10_Y9 exists; every unit of Y10_EXT is an Extension unit; the bank file (162 questions, IDs, version);
//  2. the bank is loaded only when a part starts: not on the home page or the intro; a load error starts nothing and shows the message;
//     leaving the intro while it loads starts nothing;
//  3. the 4 paths (B then C/D or A) and the ratings, as in Year 9; no hints, no feedback, no answers;
//  4. "Not learnt yet": only on a first question and only in Year 10; the total goes 8, 7, 6; no second question; not counted in "un";
//     a part where every unit is "Not learnt yet" ends after 4 (or 3) questions; pressing it after the time ran out is a time-out;
//  5. time-out as in Year 9 ("Not finished");
//  6. the study plan: 200 random sets of the 6 ratings: every unit once, no unit before a held-back unit it depends on, the order of the
//     ratings, the right action; buttons: Year 9 chapters only for Weak and Developing, "Ready for Extension" only for Strong with the switch on;
//  7. DATA SAFETY: with each course open (y9, s2, s3, s4, y10) cleanAbility, mergeAbility and mergeData keep a full Year 10 test and a full
//     Year 9 test unchanged; a signed-in student with both courses keeps both; a Year 9 test in the Year 10 document is never a Year 10 test;
//  8. cleaning: "Not learnt yet" is dropped from a Year 9 test or with a second question; a Year 9 ID in a Year 10 test drops that part;
//  9. no question, answer or hint in Practice, Review mistakes, the results, the plan or the Parent view; nothing reaches Today, mistakes or scores;
// 10. every answer, alt and "ok" form of the bank is marked right and every "no" form wrong by the real markAnswer; no near-duplicates;
// 11. the Year 9 ability test screens are the same as the page of origin/main (S_BASE_REF overrides the ref);
// 12. deliberate faults: each one must make a check fail.
// A page without AB_SET (main before this PR) passes with "nothing to check". Usage: node y10-ability.test.js [path/to/index.html].
const fs = require("fs"), path = require("path"), crypto = require("crypto"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const codeOf = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const CODE = codeOf(fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8"));
const clone = x => JSON.parse(JSON.stringify(x));
const tick = () => new Promise(r => setImmediate(r));
if (!/const AB_SET=/.test(CODE)) { console.log("PASS this index.html has no Year 10 ability test yet (main before PR 8a): nothing to check"); console.log("RESULT 1/1"); process.exit(0); }

let NOW = Date.parse("2026-12-26T09:00:00+11:00");
const realNow = Date.now; Date.now = () => NOW;
globalThis.setInterval = () => 1; globalThis.clearInterval = () => {};
const loadJs = f => { let g = null; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, "content", f), "utf8"))(x => { g = x; }); return g; };
const CONTENT = Object.fromEntries(["y10", "s2", "s3", "s4"].map(c => [c, loadJs(c + ".js")]));
const BANK_FILE = fs.readFileSync(path.join(ROOT, "content", "y10-ability.js"), "utf8");
const loadBankObj = () => { let g = null; new Function("registerAbilityBank", BANK_FILE)(x => { g = x; }); return clone(g); };
const py = fs.readFileSync(path.join(__dirname, "sympy_y10_ability.py"), "utf8");
const DATA = py.match(/BANK_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l));
process.on("unhandledRejection", () => {});
const NL = Symbol("not learnt yet");

// ---- a fresh app on a page: mock DOM, localStorage, Firebase, a clock, and a mock "script load" for the bank file
function makeApp(code, o = {}) {
  const store = o.store || {}, cloud = o.cloud || null, els = {}, loads = [], held = [], hold = { app: null, mode: "ok" };
  const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, disabled: false, classList: { toggle() {}, add() {}, remove() {}, contains: () => false }, append() {}, set className(v) {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, select() {}, focus() {} });
  const el = id => els[id] || (els[id] = mk(id));
  { const tv = el("testView"); let v = ""; Object.defineProperty(tv, "innerHTML", { get: () => v, set: x => { v = x; for (const k of ["abStart", "qi_t", "abNotLearnt", "abSkip"]) delete els[k]; } }); }
  globalThis.window = { scrollTo() {} };
  const head = { appendChild(s) { loads.push(s.src); const go = () => { if (hold.mode === "fail") { s.onerror && s.onerror(); return; }
    new Function("registerAbilityBank", BANK_FILE)(hold.app.registerAbilityBank); s.onload && s.onload(); }; if (hold.mode === "hold") held.push(go); else go(); } };
  const document = { getElementById: el, querySelector: () => mk("q"), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), head, execCommand: () => true };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v } };
  const writes = []; let authCb;
  const docRef = id => ({ get: async () => ({ exists: !!(cloud && cloud[id]), data: () => clone(cloud[id]) }),
    set: async (d, op) => { writes.push({ id, keys: Object.keys(d), o: op }); if (cloud) cloud[id] = op && op.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...op.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : { ...(cloud[id] || {}), ...clone(d) }; } });
  const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: () => ({ doc: docRef, where: () => ({ get: async () => ({ docs: [] }) }) }) }) };
  firebase.firestore = require(path.join(__dirname, "fs-compat.js"))(firebase.firestore);
  const app = new Function("document", "localStorage", "firebase", "alert", "navigator", code + `;return{
    get abilityTests(){return abilityTests},set abilityTests(v){abilityTests=v},get abRun(){return abRun},get history(){return history},get mistakes(){return mistakes},
    get progress(){return progress},set progress(v){progress=v},get chapterScores(){return chapterScores},get currentChapter(){return currentChapter},get goalByDay(){return goalByDay},
    get extOn(){return extOn},set extOn(v){extOn=v},get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},get CHBYID(){return CHBYID},
    abIntro,abStart,abNext,abTick,abClock,abGuard,abStay,abLeaveNow,abOpen,abilityHtml,abParentHtml,studyPlan,abRatings,abRating,abLatest,abCurrent,abComplete,
    cleanAbility,mergeAbility,mergeData,normData,snapshot,saveProgress,cleanStudent,parentStats,goHome,renderHome,showView,isCorrect,markAnswer,hashId,
    registerCourseContent,useCourse,courseById,switchCourse,
    ...(typeof AB_SET!=='undefined'?{abNotLearnt,registerAbilityBank,abPractiseY9,AB_SET,AB10_PARTS,AB10_LABEL,AB10_DEPS,Y10_Y9,Y10_EXT,AB10_BANK,abKind,abC}:{}),ASSESSMENT,ABQ,AB_PARTS,DEPS,Y9_CHAPTERS,Y9_CHBYID,COURSES,MK_LOAD_MSG,AB_ACTION,AB_RANK,sydneyDate};`)(document, localStorage, firebase, () => {}, {});
  hold.app = app;
  if (o.course !== null) { for (const c of Object.keys(CONTENT)) app.registerCourseContent(structuredClone(CONTENT[c])); }
  if (o.course) app.useCourse(app.courseById(o.course));
  return { app, els, el, store, writes, cloud, loads, held, hold, auth: () => authCb };
}
const lastTest = app => app.abilityTests[app.abilityTests.length - 1];
const bankFor = A => { A.app.registerAbilityBank(loadBankObj()); return A.app.AB10_BANK.questions; };
const RIGHT = q => q.a, WRONG = () => "wrong answer 999";
async function runPart(A, part, answer, stopAfter = Infinity) {
  const { app, el } = A; app.abIntro(part); app.abStart(part); await tick(); const shown = [];
  while (app.abRun && shown.length < stopAfter) {
    const R = app.abRun, it = R.queue[R.i]; shown.push({ ch: it.ch, stage: it.stage, q: it.q, html: el("testView").innerHTML });
    const v = answer(it.q, it, shown.length - 1); if (v === NL) { app.abNotLearnt(); continue; } el("qi_t").value = v; app.abNext(v === "");
  }
  return shown;
}
// a full test of the kinds [b right, second right, rating] with real bank questions (Year 10 or Year 9)
const KINDS = { Strong: [1, 1], Secure: [1, 0], Developing: [0, 1], Weak: [0, 0], "Not finished": [0, 0], "Not learnt yet": [0, 0] };
function mkTest(app, rate, y10 = true, id = "2026-12-01T00:00:00.000Z") {
  const bank = y10 ? app.AB10_BANK.questions : app.ASSESSMENT, PT = y10 ? app.AB10_PARTS : app.AB_PARTS, parts = {};
  for (const [p, chs] of Object.entries(PT)) { parts[p] = { at: "2026-12-0" + p + "T00:00:00.000Z", un: 0, res: {} };
    for (const c of chs) { const r = rate(c), [b, n] = KINDS[r], B0 = bank.find(q => q.ch === c && q.s === "B"), N0 = bank.find(q => q.ch === c && q.s === (b ? "C" : "A"));
      parts[p].res[c] = { b: B0.id, bOk: !!b, nOk: !!n, r }; if (r !== "Not finished" && r !== "Not learnt yet") parts[p].res[c].n = N0.id; } }
  return { id, parts, seen: [] };
}
const RANKS = { Weak: 0, Developing: 1, "Not finished": 1, "Not learnt yet": 1.5, Secure: 2, Strong: 3 }, RATES = Object.keys(KINDS);
const ACTIONS = { Weak: "Study fully", Developing: "Study fully", "Not finished": "Check this unit", "Not learnt yet": "Learn from the start", Secure: "Review", Strong: "Quick check" };
const nearWords = (() => { // the rule of tests/y10-bank.test.js
  const unesc = s => String(s).replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'"), plain = s => unesc(String(s).replace(/<[^>]+>/g, " "));
  const SUPS = "⁰¹²³⁴⁵⁶⁷⁸⁹", words = s => plain(s).toLowerCase().match(/[a-z]{2,}/g) || [], numset = s => plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/g, c => " " + SUPS.indexOf(c) + " ").match(/\d+(?:\.\d+)?/g) || [];
  const maths = s => plain(s).replace(/[−–]/g, "-").replace(/\b[a-z]{2,}\b/gi, " ").replace(/[\s.,?:;'"]/g, ""), letters = s => maths(s).replace(/[a-zθ]/gi, "v");
  const jac = (a, b) => { const A = new Set(a), B = new Set(b); let i = 0; A.forEach(t => B.has(t) && i++); return i / (A.size + B.size - i || 1); };
  return (x, y) => { const wx = words(x.q), wy = words(y.q), jw = jac(wx, wy), nx = numset(x.q), ny = numset(y.q), m1 = letters(x.q);
    return (m1.length >= 5 && m1 === letters(y.q)) || (wx.length >= 12 && wy.length >= 12 && jw >= 0.9) || (nx.length >= 2 && nx.join(",") === ny.join(",") && wx.length >= 6 && wy.length >= 6 && jw >= 0.6) ? jw : null; };
})();
let BASE = null; { const ref = process.env.S_BASE_REF || "origin/main"; try { BASE = codeOf(execSync(`git show ${ref}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] })); } catch (e) {} }

// ======================================================================================= the suite (run on the real page, then on faulty pages)
async function suite(code, full) {
  const R = [], ok = (c, m) => R.push([!!c, m]);
  const sec = async (name, f) => { try { await f(); } catch (e) { ok(false, name + ": crashed: " + (e && e.stack ? e.stack.split("\n").slice(0, 3).join(" | ") : e)); } };
  const mkApp = (course = "y10", o = {}) => makeApp(code, { course, ...o });

  await sec("structure", async () => {
    const A = mkApp(), { app } = A, main = app.CHAPTERS.filter(c => !c.ext).map(c => c.id), ext = app.CHAPTERS.filter(c => c.ext).map(c => c.id), flat = Object.values(app.AB10_PARTS).flat();
    ok(app.courseById("y10").ability === true && app.AB_SET.y10 && app.AB_SET.y9, "registry: the y10 course has ability: true; AB_SET has y9 and y10");
    ok(Object.keys(app.AB10_PARTS).join() === "1,2,3,4,5" && flat.length === 18 && new Set(flat).size === 18 && [...flat].sort((a, b) => a - b).join() === [...main].sort((a, b) => a - b).join() && main.length === 18,
      "the 5 parts cover the 18 main units once each (" + flat.join(",") + ")");
    ok(ext.length === 4 && flat.every(u => !ext.includes(u)), "no Extension unit (108, 113, 117, 120) is in a part");
    ok(JSON.stringify(app.AB10_PARTS) === '{"1":[1,2,3,4],"2":[5,7,11,17],"3":[6,8,12,19],"4":[9,14,20],"5":[15,16,18]}' && Object.keys(app.AB10_LABEL).join() === "1,2,3,4,5", "parts as approved: 1-4, 5 7 11 17, 6 8 12 19, 9 14 20, 15 16 18, with a label each");
    const D = app.AB10_DEPS, indeg = Object.fromEntries(main.map(u => [u, 0])); D.forEach(([p, c]) => indeg[c]++); const q = main.filter(u => !indeg[u]); let seen = 0;
    while (q.length) { const u = q.pop(); seen++; D.filter(([p]) => p === u).forEach(([, c]) => { if (!--indeg[c]) q.push(c); }); }
    ok(D.length === 13 && D.every(([p, c]) => main.includes(p) && main.includes(c) && p !== c), "the dependency map: 13 pairs, only main units, no unit depends on itself");
    ok(seen === 18, "the dependency map has no cycle");
    ok(JSON.stringify(Object.keys(app.Y10_Y9).map(Number).sort((a, b) => a - b)) === JSON.stringify([...main].sort((a, b) => a - b)) && Object.values(app.Y10_Y9).every(a => a.length && a.every(c => app.Y9_CHBYID.has(c))), "Y10_Y9: every main unit has Year 9 chapters, and every one exists in Year 9");
    ok(Object.entries(app.Y10_EXT).every(([u, a]) => main.includes(+u) && a.every(e => ext.includes(e))) && Object.values(app.Y10_EXT).flat().sort().join() === "108,113,117,120", "Y10_EXT: every unit listed is an Extension unit of Year 10 (108, 113, 117, 120 once each)");
    ok(app.AB_SET.y9.parts === app.AB_PARTS && app.AB_SET.y9.deps() === app.DEPS && app.AB_SET.y9.bank() === app.ASSESSMENT && app.AB_SET.y9.nl === false && app.AB_SET.y10.nl === true, "Year 9 keeps its own parts, map and bank, and has no 'Not learnt yet'");
    const b = loadBankObj(); app.registerAbilityBank(b);
    const Q = app.AB10_BANK.questions;
    ok(b.id === "y10" && Q.length === 162 && app.AB10_BANK.loaded, "the bank file has 162 questions");
    ok(Q.every((q, i) => q.id === DATA[i].id && q.id === "y10T" + q.ch + "-" + app.hashId("y10T|" + q.ch + "|" + (q.idq || q.q))), "every question ID is y10T<unit>-hash of its text and equals the approved ID");
    ok(main.every(u => ["A", "A", "A", "B", "B", "B", "C", "C", "D"].every((l, k) => Q.filter(q => q.ch === u && q.s === l).length === [3, 3, 3, 3, 3, 3, 2, 2, 1][k])) && Q.filter(q => q.fig).length === 6, "9 questions per unit (3 A, 3 B, 2 C, 1 D) and 6 figures");
    ok(Q.every(q => !("id" in DATA[0] && ("ok" in q || "no" in q)) && !q.mc && typeof q.concept === "string" && Object.keys(q).filter(k => k !== "id").join().startsWith("ch,s,concept,q,a,alts,h")), "stored fields: ch, s, concept, q, a, alts, h (then fig); no ok, no, mc");
    const ver = crypto.createHash("sha256").update(BANK_FILE).digest("hex").slice(0, 10);
    ok(app.AB10_BANK.version === ver && app.AB10_BANK.file === "content/y10-ability.js", "the version in index.html is the first 10 hex of the file's sha256 (" + ver + ")");
    ok(Q.every(q => !app.QBYID.has(q.id)) && !app.CHAPTERS.some(c => c.questionPool.some(p => Q.some(z => z.q === p.q))), "no bank question is in Practice (Year 10 pools and QBYID)");
  });

  await sec("loading", async () => {
    const A = mkApp(), { app, el } = A;
    app.renderHome(); app.abilityHtml(); app.abIntro(1);
    ok(A.loads.length === 0 && !app.AB10_BANK.loaded, "the bank is not loaded on the home page or on the intro");
    ok(/Part 1 of 5/.test(el("testView").innerHTML) && /id="abStart"/.test(el("testView").innerHTML) && /Not learnt yet/.test(el("testView").innerHTML), "intro: Part 1 of 5, the rules (with 'Not learnt yet') and the Start button");
    app.abStart(1); ok(A.loads.length === 1 && /^content\/y10-ability\.js\?v=[0-9a-f]{10}$/.test(A.loads[0]), "Start loads content/y10-ability.js?v=<version>"); await tick();
    ok(app.abRun && app.AB10_BANK.loaded && app.abRun.queue.length === 4, "after the load the part starts (4 B questions first)");
    app.abLeaveNow();
    // a load error
    const B = mkApp(); B.hold.mode = "fail"; B.app.abIntro(2); B.app.abStart(2); await tick();
    ok(!B.app.abRun && !B.app.AB10_BANK.loaded && B.el("toast").textContent === B.app.MK_LOAD_MSG && B.el("abStart").disabled === false, "a load error: nothing starts, the message shows and Start works again");
    B.hold.mode = "ok"; B.app.abStart(2); await tick(); ok(B.app.abRun && B.loads.length === 2, "after an error Start tries again and the part starts");
    // leaving the intro while it loads
    const C = mkApp(); C.hold.mode = "hold"; C.app.abIntro(2); C.app.abStart(2); C.app.goHome(); C.hold.mode = "ok"; C.held.forEach(f => f()); await tick(); C.el("testView").style.display = "none";
    ok(!C.app.abRun, "leaving the intro while the bank loads: when it arrives, nothing starts");
    const D = mkApp(); D.hold.mode = "hold"; D.app.abIntro(2); D.app.abStart(2); D.app.abIntro(3); D.hold.mode = "ok"; D.held.forEach(f => f()); await tick();
    ok(!D.app.abRun, "opening another intro while it loads: nothing starts");
  });

  await sec("paths", async () => {
    const A = mkApp(), { app, el } = A; bankFor(A);
    const plan = { 1: [1, 1], 2: [1, 0], 3: [0, 1], 4: [0, 0] };
    const shown = await runPart(A, 1, (q, it) => plan[it.ch][it.stage === "b" ? 0 : 1] ? RIGHT(q) : WRONG());
    ok(shown.length === 8 && shown.slice(0, 4).every((x, i) => x.stage === "b" && x.q.s === "B" && x.ch === [1, 2, 3, 4][i]) && shown.slice(4).every((x, i) => x.ch === [1, 2, 3, 4][i]), "part 1 asks 8 questions: the 4 B questions in unit order, then the second questions");
    const fol = c => shown.find(x => x.ch === c && x.stage === "n").q.s;
    ok(["C", "D"].includes(fol(1)) && ["C", "D"].includes(fol(2)) && fol(3) === "A" && fol(4) === "A" && shown.every(x => x.q.ch === x.ch), "B right → C or D; B wrong → A; every question is from its own unit");
    const t = lastTest(app), Rt = app.abRatings(t);
    ok(Rt[1].rating === "Strong" && Rt[2].rating === "Secure" && Rt[3].rating === "Developing" && Rt[4].rating === "Weak" && !t.parts[1].res[4].sk && t.parts[1].un === 0, "ratings Strong, Secure, Developing, Weak (no skill is saved), 0 unanswered");
    ok(shown.every(x => /Part 1 of 5 · Question \d+ of 8/.test(x.html) && !/✅|❌|Correct|Not quite|hint/i.test(x.html) && !x.html.includes(x.q.h) && /id="abTimer"/.test(x.html)), "'Part 1 of 5 · Question n of 8', a timer, no feedback and no hint on any question screen");
    ok(/Part 1 of 5 done/.test(el("testView").innerHTML) && /Still to do: Part 2, Part 3, Part 4, Part 5/.test(el("testView").innerHTML) && !/Strong|Secure|Developing|Weak/.test(el("testView").innerHTML), "after the part: 'Part 1 of 5 done', the parts still to do, no rating yet");
    ok(shown.every(x => (x.stage === "b") === /id="abNotLearnt"/.test(x.html)), "the 'Not learnt yet' button is on every first question and on no second question");
    // all 5 parts, then the results
    const before = JSON.stringify([app.history, app.mistakes, app.chapterScores, app.progress, app.goalByDay]);
    for (const p of [2, 3, 4, 5]) await runPart(A, p, (q, it) => (it.ch % 2 ? RIGHT(q) : WRONG()));
    const done = el("testView").innerHTML;
    ok(/All 5 parts are done/.test(done) && (done.match(/class="ph-ch"/g) || []).length === 18 && !/data-ch="1(08|13|17|20)"/.test(done), "after the 5 parts: a rating for each of the 18 main units, none for an Extension unit");
    ok(JSON.stringify([app.history, app.mistakes, app.chapterScores, app.progress, app.goalByDay]) === before, "a whole test leaves Today, the mistakes book, scores and Mark Done unchanged");
    ok(app.abComplete(lastTest(app)) && !app.abCurrent() && app.abLatest() === lastTest(app), "the test is complete after the 5 parts");
    const ab = code.slice(code.indexOf("// ---- Ability test → study plan"), code.indexOf("function copyParentDisputes(){"));
    ok(ab.length > 1000 && !/\b(recordWrong|recordRight|countCorrect|markChapterDone|disputeAnswer)\(/.test(ab), "the ability test code never calls recordWrong, recordRight, countCorrect, markChapterDone or disputeAnswer");
    // a part done in a test in progress cannot be sat again
    const B = mkApp(); bankFor(B); await runPart(B, 2, RIGHT); B.app.abIntro(2);
    ok(/abDoneAlready/.test(B.el("testView").innerHTML) && !/id="abStart"/.test(B.el("testView").innerHTML), "a part already done in the test in progress cannot be sat again");
  });

  await sec("not learnt yet", async () => {
    const A = mkApp(), { app, el } = A; bankFor(A); NOW = Date.parse("2026-12-26T10:00:00+11:00");
    app.abIntro(2); app.abStart(2); await tick();
    ok(/Question 1 of 8/.test(el("testView").innerHTML) && /id="abNotLearnt"/.test(el("testView").innerHTML) && />Not learnt yet</.test(el("testView").innerHTML), "a first question shows the 'Not learnt yet' button and 'Question 1 of 8'");
    app.abNotLearnt(); ok(app.abRun.i === 1 && /Question 2 of 7/.test(el("testView").innerHTML) && app.abRun.queue.length === 4, "after one: 'Question 2 of 7' and no second question is added");
    app.abNotLearnt(); ok(/Question 3 of 6/.test(el("testView").innerHTML), "after two: 'Question 3 of 6'");
    el("qi_t").value = RIGHT(app.abRun.queue[app.abRun.i].q); app.abNext(false); el("qi_t").value = WRONG(); app.abNext(false);
    ok(app.abRun.queue.length === 6 && app.abRun.queue.slice(4).map(x => x.ch).join() === "11,17" && /Question 5 of 6/.test(el("testView").innerHTML) && !/id="abNotLearnt"/.test(el("testView").innerHTML), "the other 2 units get their second question (no button on it): 6 questions in all");
    const i0 = app.abRun.i; app.abNotLearnt(); ok(app.abRun.i === i0, "pressing it on a second question does nothing");
    el("qi_t").value = WRONG(); app.abNext(false); el("qi_t").value = WRONG(); app.abNext(false);
    const p = lastTest(app).parts[2];
    ok(!app.abRun && p.res[5].r === "Not learnt yet" && p.res[7].r === "Not learnt yet" && p.res[5].n === undefined && p.res[5].bOk === false && p.res[5].nOk === false && !p.res[5].nl, "the part is saved: units 5 and 7 are 'Not learnt yet', without a second question");
    ok(p.res[11].r === "Developing" || p.res[11].r === "Strong" || p.res[11].r === "Secure" || p.res[11].r === "Weak", "the other units are rated as usual (" + p.res[11].r + ", " + p.res[17].r + ")");
    ok(p.un === 0, "'Not learnt yet' is not counted as not answered (un = 0)");
    ok(JSON.stringify(app.cleanAbility(clone(app.abilityTests))) === JSON.stringify(app.abilityTests), "a part with 'Not learnt yet' survives cleaning (saving and reloading)");
    // every unit 'Not learnt yet': the part ends after 4 questions (3 in part 4)
    for (const [part, n] of [[1, 4], [4, 3]]) { const B = mkApp(), s = await runPart(B, part, () => NL); ok(s.length === n && !B.app.abRun && Object.values(lastTest(B.app).parts[part].res).every(r => r.r === "Not learnt yet") && lastTest(B.app).parts[part].un === 0, `every unit 'Not learnt yet' in part ${part}: ${n} questions, ${n} units rated, un = 0`); }
    // after the time ran out
    const C = mkApp(); bankFor(C); NOW = Date.parse("2026-12-26T11:00:00+11:00"); C.app.abIntro(3); C.app.abStart(3); await tick();
    NOW += 15 * 60000 + 1; C.app.abNotLearnt(); const tp = lastTest(C.app).parts[3];
    ok(!C.app.abRun && tp && Object.values(tp.res).every(r => r.r === "Not finished") && tp.un === 8, "pressing it after the time ran out ends the part as a time-out (all 4 units Not finished, 8 not answered)");
    // Year 9: no such button, and the function does nothing
    const Y = mkApp("y9"); NOW = Date.parse("2026-12-26T12:00:00+11:00"); Y.app.abIntro(1); Y.app.abStart(1); await tick();
    ok(Y.app.abRun && !/abNotLearnt|Not learnt yet/.test(Y.el("testView").innerHTML) && !/Not learnt yet/.test(Y.app.abilityHtml()), "Year 9: no 'Not learnt yet' button, rule or rating");
    const yi = Y.app.abRun.i; Y.app.abNotLearnt(); ok(Y.app.abRun.i === yi, "Year 9: abNotLearnt does nothing");
  });

  await sec("time-out", async () => {
    const A = mkApp(), { app, el } = A; bankFor(A); NOW = Date.parse("2026-12-27T10:00:00+11:00");
    app.abIntro(2); app.abStart(2); await tick(); ok(app.abClock() === "15:00", "the timer starts at 15:00");
    for (let k = 0; k < 2; k++) { el("qi_t").value = app.abRun.queue[app.abRun.i].q.a; app.abNext(false); }
    NOW += 15 * 60000; app.abTick(); const p = lastTest(app).parts[2];
    ok(!app.abRun && p.un === 6 && p.res[5].r === "Secure" && p.res[7].r === "Secure" && p.res[11].r === "Not finished" && p.res[17].r === "Not finished", "time-out: answered B right stays Secure, unanswered units are Not finished, 6 not answered");
    ok(/The time ran out/.test(el("testView").innerHTML) && /6 questions were not answered/.test(el("testView").innerHTML) && /A unit that could not be rated/.test(el("testView").innerHTML), "the end screen says the time ran out and uses the word 'unit'");
    ok(app.studyPlan({ parts: { 2: p } }).filter(x => x.rating === "Not finished").every(x => x.action === "Check this unit"), "Not finished → 'Check this unit'");
    ok(JSON.stringify(app.cleanAbility(clone(app.abilityTests))) === JSON.stringify(app.abilityTests), "timed-out parts survive saving and reloading");
  });

  await sec("plan", async () => {
    const A = mkApp(), { app } = A; bankFor(A); const ids = app.CHAPTERS.filter(c => !c.ext).map(c => c.id);
    let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    let bad = 0, badDep = 0, badGreedy = 0, badAct = 0, badKept = 0, N = full ? 200 : 40;
    for (let k = 0; k < N; k++) {
      const r = {}; ids.forEach(c => r[c] = RATES[Math.floor(rnd() * 6)]); const t0 = mkTest(app, c => r[c]), t = app.cleanAbility([t0])[0];
      if (!t || Object.keys(t.parts).length !== 5) { badKept++; continue; }
      const plan = app.studyPlan(t), order = plan.map(p => p.ch);
      if (order.length !== 18 || new Set(order).size !== 18 || order.some(u => !ids.includes(u))) bad++;
      const Rt = app.abRatings(t);
      for (const [p, c] of app.AB10_DEPS) if (RANKS[Rt[p].rating] < 2 && order.indexOf(p) > order.indexOf(c)) badDep++;
      const left = new Set(ids); for (const c of order) { const ready = [...left].filter(x => !app.AB10_DEPS.some(([p, k2]) => k2 === x && left.has(p) && RANKS[Rt[p].rating] < 2));
        const best = Math.min(...ready.map(x => RANKS[Rt[x].rating])); if (!ready.includes(c) || RANKS[Rt[c].rating] !== best) badGreedy++; left.delete(c); }
      if (plan.some(p => p.action !== ACTIONS[r[p.ch]] || p.rating !== r[p.ch])) badAct++;
    }
    ok(!badKept, `${N} random sets of the 6 ratings: every test is kept whole by cleaning`);
    ok(!bad, `${N} random sets: every plan lists the 18 main units once, no Extension unit`);
    ok(!badDep, `${N} random sets: no unit comes before a Weak, Developing, Not finished or Not learnt yet unit it depends on`);
    ok(!badGreedy, `${N} random sets: each place takes the weakest unit the map allows (Weak, then Developing and Not finished, then Not learnt yet, then Secure, then Strong)`);
    ok(!badAct, `${N} random sets: the action is right (Weak and Developing Study fully, Not finished Check this unit, Not learnt yet Learn from the start, Secure Review, Strong Quick check)`);
    const ex = o => app.studyPlan(app.cleanAbility([mkTest(app, c => o[c] || "Strong")])[0]).map(p => p.ch);
    let o = ex({ 2: "Not learnt yet", 5: "Weak" }); ok(o.indexOf(2) < o.indexOf(5), "unit 2 Not learnt yet holds back unit 5 (Weak)");
    o = ex({ 3: "Not learnt yet", 2: "Developing" }); ok(o.indexOf(2) < o.indexOf(3), "Developing comes before Not learnt yet");
    o = ex({ 3: "Not learnt yet", 2: "Secure" }); ok(o.indexOf(3) < o.indexOf(2), "Not learnt yet comes before Secure");
    o = ex({ 3: "Not learnt yet", 2: "Not finished" }); ok(o.indexOf(2) < o.indexOf(3), "Not finished comes before Not learnt yet");
    const t = app.cleanAbility([mkTest(app, c => ({ 1: "Weak", 2: "Developing", 3: "Strong", 4: "Not learnt yet", 5: "Secure", 6: "Weak", 8: "Strong", 17: "Strong", 20: "Strong", 7: "Weak" }[c] || "Strong"))])[0], pl = app.studyPlan(t);
    // buttons: A.app.abilityTests = [t]
    for (const on of [false, true]) { app.abilityTests = [t]; app.extOn = on; const html = app.abilityHtml(), li = u => (html.match(new RegExp('<li><button[^>]*data-ch="' + u + '"[^]*?</li>')) || [""])[0];
      const y9b = u => (li(u).match(/Practise in Year 9: /g) || []).length, eb = u => (li(u).match(/Ready for Extension: /g) || []).length;
      ok(y9b(1) === app.Y10_Y9[1].length && y9b(2) === 1 && y9b(6) === 1 && y9b(7) === 1 && y9b(3) === 0 && y9b(4) === 0 && y9b(5) === 0 && y9b(8) === 0 && y9b(17) === 0, `buttons (switch ${on ? "on" : "off"}): Year 9 chapters for Weak and Developing only, none for Strong, Secure or Not learnt yet`);
      ok([8, 17, 20].every(u => eb(u) === (on ? app.Y10_EXT[u].length : 0)) && [1, 2, 3, 4, 5, 6, 7].every(u => eb(u) === 0), `buttons (switch ${on ? "on" : "off"}): 'Ready for Extension' only for Strong units with an Extension unit, and only with the switch on`);
      ok(/onclick="abPractiseY9\(3\)"/.test(li(1)) && (!on || /onclick="abOpen\(108\)"/.test(li(8))), "the buttons call abPractiseY9(<chapter>) and abOpen(<Extension unit>)"); }
    app.extOn = false;
    ok(/id="studyPlan"/.test(app.abilityHtml()) && /Show the whole plan \(18 units\)/.test(app.abilityHtml()) && /Work down the list; tap a unit to open it\./.test(app.abilityHtml()), "the home plan says 'unit' (Show the whole plan (18 units), tap a unit)");
    ok((app.abilityHtml().match(/class="ab-part"/g) || []).length === 5, "5 part buttons under the plan");
    app.abOpen(7); ok(app.currentChapter && app.currentChapter.id === 7, "tapping a plan item opens that unit");
    ok(pl.find(p => p.ch === 4).rating === "Not learnt yet" && pl.find(p => p.ch === 4).year8 === "", "Not learnt yet has no Year 8 pointer");
    // a tap opens the chapter in Year 9
    const B = mkApp(); bankFor(B); const done = await B.app.abPractiseY9(3);
    ok(done === true && B.app.ACTIVE.id === "y9" && B.app.currentChapter && B.app.currentChapter.id === 3, "abPractiseY9(3) switches to Year 9 and opens Chapter 3");
  });

  await sec("data safety", async () => {
    const T10 = mkApp(); bankFor(T10); const t10 = T10.app.cleanAbility([mkTest(T10.app, c => (c % 3 ? "Strong" : "Not learnt yet"), true, "2026-12-01T00:00:00.000Z")])[0];
    const t9 = T10.app.cleanAbility([mkTest(T10.app, c => ["Strong", "Secure", "Developing", "Weak"][c % 4], false, "2026-12-02T00:00:00.000Z")])[0];
    ok(t10 && Object.keys(t10.parts).length === 5 && t9 && Object.keys(t9.parts).length === 4 && Object.values(t10.parts).some(p => Object.values(p.res).some(r => r.r === "Not learnt yet")), "a full Year 10 test (with Not learnt yet units) and a full Year 9 test are valid");
    for (const course of ["y9", "s2", "s3", "s4", "y10"]) {
      const A = mkApp(course), { app } = A; bankFor(A); const both = [t10, t9], J = x => JSON.stringify(x);
      ok(app.ACTIVE.id === course && J(app.cleanAbility(clone(both))) === J(both), `${course} open: cleanAbility keeps a full Year 10 test and a full Year 9 test unchanged`);
      ok(J(app.mergeAbility(clone([t10]), clone([t9]))) === J(both) && J(app.mergeAbility(clone(both), clone(both))) === J(both) && J(app.mergeAbility(clone([t9]), clone([t10]))) === J(both), `${course} open: mergeAbility keeps both, in either order, and a copy with itself changes nothing`);
      const md = app.mergeData({ abilityTests: clone([t10]), progress: { 1: true } }, { abilityTests: clone([t9]) });
      ok(J(md.abilityTests) === J(both), `${course} open: mergeData keeps both tests`);
      ok(J(app.normData({ abilityTests: clone(both) }).abilityTests) === J(both), `${course} open: normData keeps both tests`);
    }
    // a Year 9 test in the Year 10 document is never shown as a Year 10 test; the other way round too
    const A = mkApp("y10"), { app } = A; bankFor(A); app.abilityTests = clone([t9]);
    ok(app.abLatest() === null || !app.abComplete(app.abilityTests[0]), "Year 10 open: a complete Year 9 test is not complete, not the latest and not current as a Year 10 test");
    ok(app.abCurrent() === null && app.abLatest() === null && /Ability test/.test(app.abilityHtml()) && !/id="studyPlan"/.test(app.abilityHtml()), "Year 10 open with only a Year 9 test: the home shows the Ability test card with part buttons, no study plan");
    app.abilityTests = clone([t9]); await runPart(A, 1, RIGHT); ok(app.abilityTests.length === 2 && app.abilityTests[0].id === t9.id && JSON.stringify(app.abilityTests[0]) === JSON.stringify(t9), "starting a Year 10 part adds a new test and leaves the Year 9 test in the document alone");
    const Y = mkApp("y9"); Y.app.abilityTests = clone([t10]); bankFor(Y);
    ok(Y.app.abLatest() === null && Y.app.abCurrent() === null && !/id="studyPlan"/.test(Y.app.abilityHtml()), "Year 9 open with a Year 10 test in its document: not shown as a Year 9 test");
    ok(Y.app.abKind(t10) === "y10" && Y.app.abKind(t9) === "y9" && Y.app.abKind({ id: "x", parts: {}, seen: [] }) === "", "abKind finds the course from the question IDs (y10, y9, none)");
    // a signed-in student with both courses, syncing with either course open
    for (const open of ["y9", "y10"]) {
      const cloud = { u1: { abilityTests: clone([t9]), progress: { 1: true } }, "u1/courses/y10": { abilityTests: clone([t10]), progress: { 1: true } }, "u1/courses/y9": { abilityTests: clone([t9]), progress: { 1: true } } };
      const S = makeApp(code, { course: open, cloud }); bankFor(S);
      await S.auth()({ uid: "u1", displayName: "Test Student A", email: "student.a@example.com" }); await new Promise(r => setTimeout(r, 40));
      const J = x => JSON.stringify(x);
      ok(J(cloud["u1/courses/y10"].abilityTests) === J([t10]), `signed in with ${open} open: the Year 10 document still has the full Year 10 test`);
      ok(J(cloud.u1.abilityTests) === J([t9]), `signed in with ${open} open: the Year 9 results are unchanged`);
      ok(J(S.app.abilityTests) === J(open === "y10" ? [t10] : [t9]), `signed in with ${open} open: the open course shows its own test`);
    }
  });

  await sec("cleaning", async () => {
    const A = mkApp(), { app } = A; bankFor(A); const good = app.cleanAbility([mkTest(app, c => "Strong")])[0], cl = x => app.cleanAbility(x);
    const nlOf = (t, p, c, f) => { const g = clone(t); f(g.parts[p].res[c]); return cl([g])[0]; };
    const t9 = cl([mkTest(app, c => "Strong", false)])[0];
    ok(!nlOf(t9, 1, 1, r => { r.r = "Not learnt yet"; r.bOk = false; r.nOk = false; delete r.n; }).parts[1], "'Not learnt yet' in a Year 9 test (Year 9 IDs) drops the part");
    ok(nlOf(good, 1, 1, r => { r.r = "Not learnt yet"; r.bOk = false; r.nOk = false; delete r.n; }).parts[1].res[1].r === "Not learnt yet", "'Not learnt yet' in a Year 10 test (no second question) is kept");
    ok(!nlOf(good, 1, 1, r => { r.r = "Not learnt yet"; r.bOk = false; r.nOk = false; }).parts[1], "'Not learnt yet' with a second question drops the part");
    ok(!nlOf(good, 1, 1, r => { r.r = "Not learnt yet"; r.bOk = true; r.nOk = false; delete r.n; }).parts[1], "'Not learnt yet' with a right first answer drops the part");
    ok(!nlOf(good, 2, 5, r => { r.b = "T5-aaaaaaa"; }).parts[2] && !nlOf(good, 2, 5, r => { r.n = "T5-aaaaaaa"; }).parts[2], "a Year 9 ID in a Year 10 test (as its first or its second question) drops that part");
    const g1 = clone(good); g1.parts[1].res[1].b = "T1-aaaaaaa"; g1.parts[1].res[2].b = "T2-aaaaaaa"; g1.seen = ["T1-aaaaaaa"]; const c1 = cl([g1])[0];
    ok(!c1.parts[1], "a test whose first ID is a Year 9 ID is a Year 9 test: its Year 10 parts are dropped");
    const g2 = clone(good); delete g2.parts[1].res[3]; ok(!cl([g2])[0].parts[1], "a part with a unit missing is dropped");
    const g3 = clone(good); g3.parts[1].res[1].b = "<img src=x>"; ok(!cl([g3])[0].parts[1], "a bad question ID drops the part");
    const g4 = clone(good); g4.parts[6] = clone(good.parts[1]); g4.parts[1].res[1].r = "Great"; ok(!cl([g4])[0].parts[6] && !cl([g4])[0].parts[1], "a part 6 and a bad rating are dropped");
    const g5 = clone(good); g5.seen = ["y10T1-aaaaaaa", "T1-aaaaaaa", 5, "<b>", "y10T1-aaaaaaa"]; ok(JSON.stringify(cl([g5])[0].seen) === '["y10T1-aaaaaaa"]', "seen keeps only valid, distinct Year 10 IDs in a Year 10 test");
    const g6 = clone(good); g6.parts[3].res[6] = { b: "y10T6-aaaaaaa", bOk: false, nOk: false, r: "Not learnt yet", n: "y10T6-bbbbbbb" }; ok(!cl([g6])[0].parts[3], "a unit that is not in the part, or a result with too much, cannot hide a bad part");
    ok(cl([{ ...good, id: "x" }]).length === 0 && cl("x").length === 0, "bad ids and shapes give nothing");
  });

  await sec("no answers", async () => {
    const A = mkApp(), { app, el } = A; const Q = bankFor(A);
    const texts = s => Q.filter(q => s.includes(q.q.replace(/<[^>]+>/g, "").slice(0, 40)));
    for (const p of [1, 2, 3, 4, 5]) await runPart(A, p, (q, it) => (it.ch % 3 === 0 ? WRONG() : RIGHT(q)));
    const done = el("testView").innerHTML, home = app.abilityHtml(), t = lastTest(app);
    const st = app.cleanStudent({ displayName: "Test Student A", progress: { 1: true }, abilityTests: clone(app.abilityTests) }), ps = app.parentStats(st);
    const ph = app.abParentHtml(ps.ability, ps.progress);
    ok(!texts(done).length && !texts(home).length && !texts(ph).length && !Q.some(q => (done + home + ph).includes(q.h)), "the results, the plan and the Parent view show no bank question and no hint");
    ok(!/Answer|answer was|correct answer/i.test(done.replace(/not answered/g, "")) && !Q.some(q => q.a.length > 6 && (done + home + ph).includes(">" + q.a + "<")), "…and no answer");
    ok((ph.match(/<tr data-ch=/g) || []).length === 18 && !/data-ch="1(08|13|17|20)"/.test(ph) && /Unit/.test(ph) && /<th scope="col">Unit<\/th>/.test(ph), "Parent view: a table of the 18 main units (column 'Unit'), no Extension unit");
    ok(/id="phPlan"/.test(ph) && (ph.match(/<li data-ch=/g) || []).length === 18 && /marked Done/.test(ph) && /unit marked Done/.test(ph), "Parent view: the plan lists 18 units and says 'unit marked Done'");
    ok(/Ratings per unit \(2 questions each\)/.test(ph) && /all 5 parts are done/.test(app.abParentHtml(app.cleanAbility([{ ...clone(t), parts: { 1: t.parts[1] } }]), {})), "Parent view: 'Ratings per unit', and 'all 5 parts' for a test in progress");
    const nl = clone(t); nl.parts[1].res[2] = { b: nl.parts[1].res[2].b, bOk: false, nOk: false, r: "Not learnt yet" };
    const nh = app.abParentHtml(app.cleanAbility([nl]), {});
    ok(/<tr data-ch="2">[^]*?r-Not-learnt-yet">Not learnt yet<\/span>/.test(nh) && /<li data-ch="2" data-rating="Not learnt yet">[^]*?Learn from the start/.test(nh), "Parent view: 'Not learnt yet' in the ratings and 'Learn from the start' in the plan");
    ok(Q.every(q => !app.QBYID.has(q.id)) && !JSON.stringify(app.mistakes).includes("y10T") && !JSON.stringify(app.history).includes("y10T"), "nothing of the bank reaches Practice, the mistakes book or Today");
  });

  if (full) await sec("marking", async () => {
    const A = mkApp(), { app } = A; const Q = bankFor(A); const mp = [];
    DATA.forEach((d, i) => { const q = Q[i]; for (const f of [q.a, ...q.alts, ...d.ok]) if (app.markAnswer(f, q) !== "right") mp.push(`${d.id}: "${f}" should be right, gets ${app.markAnswer(f, q)}`);
      for (const f of d.no) if (app.markAnswer(f, q) === "right") mp.push(`${d.id}: "${f}" should not be right`);
      for (const f of [q.a, ...q.alts, ...d.ok]) if (!app.isCorrect(f, q)) mp.push(`${d.id}: isCorrect("${f}")`); });
    ok(!mp.length, "marking: every answer, alt and approved ok form is right, every approved no form is not right (" + DATA.reduce((n, d) => n + 1 + d.alts.length + d.ok.length + d.no.length, 0) + " forms)" + (mp.length ? " — " + mp.slice(0, 6).join(" | ") + (mp.length > 6 ? ` (+${mp.length - 6})` : "") : ""));
    const y4 = CONTENT.s4.units.flatMap(u => u.questionPool), y10q = CONTENT.y10.units.flatMap(u => u.questionPool);
    const others = [...app.Y9_CHAPTERS.flatMap(c => c.questionPool), ...app.ASSESSMENT, ...y4, ...y10q];
    const dp = []; Q.forEach(x => others.forEach(o => { if (nearWords(x, o) != null) dp.push(`${x.id} ~ ${o.id || "?"} "${String(o.q).slice(0, 40)}"`); }));
    ok(!dp.length, `no bank question is a near-duplicate of one of the ${others.length} Year 9, Years 7-8, Year 10 Practice and Year 9 ability test questions` + (dp.length ? " — " + dp.slice(0, 6).join(" | ") + (dp.length > 6 ? ` (+${dp.length - 6})` : "") : ""));
    const di = []; Q.forEach((x, i) => Q.forEach((o, j) => { if (j > i && nearWords(x, o) != null) di.push(`${x.id} ~ ${o.id}`); }));
    ok(!di.length, "no two bank questions are near-duplicates" + (di.length ? " — " + di.slice(0, 6).join(" | ") : ""));
  });

  if (full) await sec("year 9 same as main", async () => {
    if (!BASE) { ok(true, "no origin/main page available: the Year 9 screens are not compared"); return; }
    const screens = async src => { let s = 12345; const rmath = Math.random; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; NOW = Date.parse("2026-12-26T09:00:00+11:00");
      try { const A = makeApp(src, { course: null }); A.hold.app = A.app; const { app, el } = A, out = {};
        out.home = app.abilityHtml(); app.abIntro(1); out.intro = el("testView").innerHTML; app.abStart(1); out.q1 = el("testView").innerHTML;
        let n = 0; for (const p of [1, 2, 3, 4]) { if (p > 1) { app.abIntro(p); app.abStart(p); } while (app.abRun) { const Rr = app.abRun, it = Rr.queue[Rr.i]; el("qi_t").value = (n++ % 3 ? "999" : it.q.a); app.abNext(false); if (n === 3 && p === 1) out.q4 = el("testView").innerHTML; } if (p === 1) out.done1 = el("testView").innerHTML; }
        out.results = el("testView").innerHTML; out.plan = app.abilityHtml();
        const stu = app.cleanStudent({ displayName: "Test Student A", progress: { 1: true }, abilityTests: clone(app.abilityTests) }), ps = app.parentStats(stu); out.parent = app.abParentHtml(ps.ability, ps.progress); return out; }
      finally { Math.random = rmath; } };
    const a = await screens(code), b = await screens(BASE);
    for (const k of ["home", "intro", "q1", "q4", "done1", "results", "plan", "parent"]) ok(a[k] === b[k] && typeof a[k] === "string" && a[k].length > 100, `Year 9 screen '${k}' is byte-identical to origin/main's (${(a[k] || "").length} characters)`);
  });
  return R;
}

// ======================================================================================= deliberate faults: each must make a check fail
const FAULTS = [
  ["cleanAbility uses the open course instead of the question IDs", c => c.replace("const S=AB_SET[abKind(t)]||AB_SET.y9,parts={}", "const S=abC(),parts={}")],
  ["the 'Not learnt yet' button is on a second question too", c => c.replace("abC().nl&&it.stage==='b'?'<button", "abC().nl?'<button")],
  ["an Extension unit in a part", c => c.replace("4:[9,14,20],5:", "4:[9,14,20,108],5:")],
  ["Year 10 uses the Year 9 bank", c => c.replace("bank:()=>AB10_BANK.questions", "bank:()=>ASSESSMENT")],
  ["Year 9 has 'Not learnt yet'", c => c.replace("idRe:AB_ID_RE,nl:false", "idRe:AB_ID_RE,nl:true")],
  ["'Not learnt yet' counts as not answered", c => c.replace("if(r.nl){res[c]=", "if(r.nl){un++;res[c]=")],
  ["'Not learnt yet' does not hold back the units that depend on it", c => c.replace("rank(p)<AB_RANK.Secure", "rank(p)<=AB_RANK.Developing")],
  ["Year 9 chapter buttons on a Strong unit", c => c.replace("if(p.rating==='Weak'||p.rating==='Developing')b=(Y10_Y9", "if(p.rating!=='Secure')b=(Y10_Y9")],
  ["the bank is loaded by the intro", c => c.replace("function abIntro(part){const S=abC(),N=abNParts();", "function abIntro(part){const S=abC(),N=abNParts();if(!S.ready())loadAbilityBank();")],
  ["a Year 9 test counts as the Year 10 test", c => c.replace("const abOwn=t=>{const k=abKind(t);return !k||AB_SET[k]===abC();};", "const abOwn=t=>true;")],
  ["'Not learnt yet' ignores the time-out", c => c.replace("function abNotLearnt(){const R=abRun;if(!R)return;if(R.ends-abNow()<=0)return abFinish(true);", "function abNotLearnt(){const R=abRun;if(!R)return;")],
  ["a Year 9 ID is accepted in a Year 10 test", c => c.replace("typeof r.b!=='string'||!S.idRe.test(r.b)", "typeof r.b!=='string'||!/^\\w+-[0-9a-z]{7}$/.test(r.b)")],
  ["the question total ignores 'Not learnt yet'", c => c.replace("*2-Object.values(R.res).filter(r=>r.nl).length", "*2")],
  ["Extension units in the Parent view table", c => c.replace("CHAPTERS.filter(c=>!c.ext).map(c=>'<tr data-ch=", "CHAPTERS.map(c=>'<tr data-ch=")],
];

(async () => {
  const real = await suite(CODE, true); let P = 0, F = 0;
  for (const [c, m] of real) { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); }
  for (const [name, patch] of FAULTS) {
    const bad = patch(CODE); let caught;
    if (bad === CODE) { caught = false; console.log("FAIL fault could not be applied: " + name); F++; continue; }
    const r = await suite(bad, false); caught = r.some(([c]) => !c); caught ? P++ : F++;
    console.log((caught ? "PASS " : "FAIL ") + "deliberate fault found: " + name + (caught ? " (" + r.filter(([c]) => !c).length + " checks fail)" : ""));
  }
  Date.now = realNow; console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0);
})();
