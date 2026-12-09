// Feature 4 suite: daily goal and streak (Sydney days), no double counting, goal setting, merge rules, reset.
// Usage: node streak.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"); const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = []; const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); };
let NOW = 0; const at = iso => { NOW = Date.parse(iso); };
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(NOW); } static now() { return NOW; } }
function boot(store, cloud = {}) {
  const raw = {}; const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append(...k) { this.kids = k; }, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [], createElement: t => ({ tag: t, style: {}, append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }), body: { appendChild() {} } };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  let authCb;
  const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb; }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: () => ({ doc: id => ({ get: async () => ({ exists: !!cloud[id], data: () => JSON.parse(JSON.stringify(cloud[id])) }), set: async (d, o) => { (cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: JSON.parse(JSON.stringify(d[f])) }))) : o && o.merge ? { ...(cloud[id] || {}), ...JSON.parse(JSON.stringify(d)) } : JSON.parse(JSON.stringify(d))); } }) }) }) };
  firebase.firestore = require(require("path").join(__dirname, "fs-compat.js"))(firebase.firestore);  // course layer: sub-collections and batch()
  const app = new Function("document", "localStorage", "firebase", "Date", "window", "navigator", code +
    ";return{CHAPTERS,currentStreak,bestStreak,sydneyDate,mergeData,setDailyGoal,checkAnswer,selfMark,buildQuestions,resetScores,openReview,renderToday,get s(){return snapshot()},set cq(v){currentQuestions=v}};")(document, localStorage, firebase, FakeDate, { scrollTo() {}, isSecureContext: false }, {});
  app.auth = u => authCb(u); const els = new Proxy(raw, { get: (t, k) => el(k) });
  return { app, els };
}
const plainQs = b => b.CHAPTERS.flatMap(c => c.questionPool.filter(q => !q.proof && q.a !== "proved"));
// answer n questions correctly "now" (a fresh set each time, like New Questions)
function correct(app, els, n) { const qs = plainQs(app).slice(0, n); app.cq = qs; app.buildQuestions(); qs.forEach((q, i) => { els["qi_" + i].value = q.a; app.checkAnswer(i); }); }
(async () => {
  // ---- streak: 3 days in a row
  let store = {}, { app, els } = boot(store);
  ok(app.s.dailyGoal === 10, "default daily goal is 10");
  at("2026-12-01T02:00:00Z"); correct(app, els, 10); at("2026-12-02T02:00:00Z"); correct(app, els, 10); at("2026-12-03T02:00:00Z"); correct(app, els, 10);
  ok(app.currentStreak() === 3 && app.bestStreak() === 3, `goal met 3 days in a row: streak 3 (got ${app.currentStreak()})`);
  ok(app.s.history["2026-12-01"] === 10 && app.s.history["2026-12-03"] === 10, "daily history keeps date -> correct count");
  // today (Dec 4) not met yet: still 3
  at("2026-12-04T05:00:00Z"); correct(app, els, 4);
  ok(app.currentStreak() === 3, "today unmet keeps yesterday's streak");
  ok(/Today: <b>4 \/ 10<\/b>/.test(els.todayBox.innerHTML) && /🔥 3 days/.test(els.todayBox.innerHTML) && /Best: 3/.test(els.todayBox.innerHTML), "home shows Today: 4 / 10, 🔥 3 days, Best: 3");
  at("2026-12-04T06:00:00Z"); correct(app, els, 6); ok(app.currentStreak() === 4, "meeting today's goal makes it 4");
  // skip Dec 5 entirely; on Dec 6 the streak is 0, best stays 4
  at("2026-12-06T02:00:00Z"); app.renderToday();
  ok(app.currentStreak() === 0 && app.bestStreak() === 4, "a whole missed day resets the streak to 0 (best kept)");
  correct(app, els, 10); ok(app.currentStreak() === 1, "goal met again: streak 1");
  // ---- Sydney day boundaries (summer AEDT UTC+11, winter AEST UTC+10)
  for (const [label, before, after, d1, d2] of [["summer", "2026-12-10T12:59:00Z", "2026-12-10T13:01:00Z", "2026-12-10", "2026-12-11"], ["winter", "2026-07-10T13:59:00Z", "2026-07-10T14:01:00Z", "2026-07-10", "2026-07-11"]]) {
    const st = {}; ({ app, els } = boot(st)); at(before); correct(app, els, 3); at(after); correct(app, els, 2);
    ok(app.s.history[d1] === 3 && app.s.history[d2] === 2, `${label}: 23:59 counts for ${d1}, 00:01 counts for ${d2}`);
  }
  ({ app, els } = boot({})); at("2026-12-10T12:59:00Z"); correct(app, els, 10); at("2026-12-10T13:01:00Z"); app.renderToday();
  ok(app.currentStreak() === 1, "just after midnight: yesterday's met goal still counts while today is unmet");
  // ---- no double counting
  ({ app, els } = boot({})); at("2026-12-01T02:00:00Z"); const q = plainQs(app)[0]; app.cq = [q]; app.buildQuestions();
  els.qi_0.value = q.a; app.checkAnswer(0); app.checkAnswer(0); app.checkAnswer(0);
  ok(app.s.history["2026-12-01"] === 1, "re-checking an already-correct question counts once");
  els.qi_0.value = "999"; app.checkAnswer(0); ok(app.s.history["2026-12-01"] === 1 && !app.s.mistakes[q.id], "a later wrong entry on a correct question is ignored");
  const pr = app.CHAPTERS.find(c => c.id === 7).questionPool.find(x => x.proof || x.a === "proved"); app.cq = [pr]; app.buildQuestions();
  app.selfMark(0, true); app.selfMark(0, true); app.selfMark(0, false); app.selfMark(0, true);
  ok(app.s.history["2026-12-01"] === 2, "proof 'I got it' counts, once, even if toggled");
  // review counts too
  ({ app, els } = boot({})); at("2026-12-01T02:00:00Z"); const rq = plainQs(app)[3]; app.cq = [rq]; app.buildQuestions(); els.qi_0.value = "999"; app.checkAnswer(0);
  app.openReview(null); els.qi_0.value = rq.a; app.checkAnswer(0); ok(app.s.history["2026-12-01"] === 1, "Review mistakes correct answers count");
  // ---- goal setting
  store = {}; ({ app, els } = boot(store)); at("2026-12-01T02:00:00Z"); app.setDailyGoal(5); app.setDailyGoal(7);
  ok(app.s.dailyGoal === 5 && store.y9dailyGoal === "5", "goal setting saved (5); only 5/10/15/20 accepted");
  ({ app, els } = boot(store)); ok(app.s.dailyGoal === 5, "goal setting survives a reload");
  correct(app, els, 5); ok(app.currentStreak() === 0, "goal changed to 5 today: 5 correct does not meet today's goal (still 10)");
  at("2026-12-02T02:00:00Z"); ({ app, els } = boot(store));
  correct(app, els, 5); ok(app.currentStreak() === 1, "goal 5 applies from the next day: 5 correct meets it");
  app.setDailyGoal(20); app.renderToday();
  ok(app.currentStreak() === 1 && /Today: <b>5 \/ 5<\/b>/.test(els.todayBox.innerHTML), "raising the goal does not change today's goal or break the streak");
  at("2026-12-03T02:00:00Z"); ({ app, els } = boot(store));
  correct(app, els, 10); ok(app.currentStreak() === 1 && /Today: <b>10 \/ 20<\/b>/.test(els.todayBox.innerHTML), "next day: 10 of the new goal of 20 is not met yet");
  // ---- reset keeps streak and history
  ({ app, els } = boot(store)); els.resetInput.value = "RESET"; app.resetScores();
  ok(store.y9history && JSON.parse(store.y9history)["2026-12-01"] === 5 && store.y9dailyGoal === "20" && app.currentStreak() === 1, "Reset all scores keeps the goal, history and streak");
  // ---- merge rules
  const m = app.mergeData({ history: { "2026-12-01": 4, "2026-12-02": 12 }, goalByDay: { "2026-12-01": 10 }, dailyGoal: 15, goalSetAt: "2026-12-01T00:00:00Z" },
    { history: { "2026-12-01": 9, "2026-12-03": 10 }, goalByDay: { "2026-12-01": 5 }, dailyGoal: 10, goalSetAt: "2026-12-02T00:00:00Z" });
  ok(m.history["2026-12-01"] === 9 && m.history["2026-12-02"] === 12 && m.history["2026-12-03"] === 10, "merge: per date the higher count");
  ok(m.goalByDay["2026-12-01"] === 5 && m.dailyGoal === 10, "merge: per-day goal the lower; the most recently chosen goal wins");
  const cloud = { u1: { history: { "2026-12-01": 10, "2026-12-02": 3 }, goalByDay: { "2026-12-01": 10, "2026-12-02": 10 }, dailyGoal: 10, goalSetAt: "" } };
  const st2 = {}; ({ app, els } = boot(st2, cloud)); at("2026-12-02T02:00:00Z"); correct(app, els, 7);
  at("2026-12-03T01:00:00Z"); await app.auth({ uid: "u1" });
  ok(cloud.u1.history["2026-12-02"] === 7 && cloud.u1.history["2026-12-01"] === 10 && app.currentStreak("2026-12-03") === 0 && app.bestStreak() === 1,
    `sign-in merge: history merged (Dec 2: max(3,7) = 7, below goal), streak recomputed = ${app.currentStreak("2026-12-03")}`);
  cloud.u1.history["2026-12-02"] = 10; await app.auth(null); await app.auth({ uid: "u1" });
  ok(app.currentStreak("2026-12-03") === 2, "streak recomputed from merged history (2 days)");
  console.log(`streak tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
  console.log(`RESULT ${pass}/${pass + fail}`);
  process.exit(fail ? 1 : 0);
})();
