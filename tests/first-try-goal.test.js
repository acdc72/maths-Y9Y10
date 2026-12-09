// fix/streak-rules: only first-try correct answers count toward the daily goal; a goal change starts tomorrow.
// Usage: node first-try-goal.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); console.log((c ? "PASS " : "FAIL ") + m); };
let NOW = 0; const at = iso => { NOW = Date.parse(iso); };
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(NOW); } static now() { return NOW; } }
const NOTE = "Only first-try correct answers without a hint count toward the daily goal.";

function boot(store, cloud = {}) {
  const raw = {};
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", disabled: false,
    classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }), body: { appendChild() {} } };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  let authCb;
  const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb; }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: () => ({ doc: id => ({ get: async () => ({ exists: !!cloud[id], data: () => JSON.parse(JSON.stringify(cloud[id])) }),
      set: async (d, o) => { (cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: JSON.parse(JSON.stringify(d[f])) }))) : o && o.merge ? { ...(cloud[id] || {}), ...JSON.parse(JSON.stringify(d)) } : JSON.parse(JSON.stringify(d))); } }) }) }) };
  const api = "{CHAPTERS,isProof,checkAnswer,selfMark,buildQuestions,switchTab,openReview,openChapter,setDailyGoal,renderToday,renderMe,mergeData,currentStreak,bestStreak,sydneyDate," +
    "get s(){return snapshot()},set cq(v){currentQuestions=v},get cqs(){return currentQuestions},get scores(){return scores},get today(){return history[sydneyDate()]||0}}";
  firebase.firestore = require(require("path").join(__dirname, "fs-compat.js"))(firebase.firestore);  // course layer: sub-collections and batch()
  const app = new Function("document", "localStorage", "firebase", "Date", "window", "navigator", "console", code + ";return " + api + ";")(
    document, localStorage, firebase, FakeDate, { scrollTo() {}, isSecureContext: false }, {}, { log() {}, warn() {}, error() {} });
  app.auth = u => authCb(u);
  return { app, els: new Proxy(raw, { get: (t, k) => el(k) }) };
}
const plain = app => app.CHAPTERS.flatMap(c => c.questionPool).filter(q => !app.isProof(q));
const proofs = app => app.CHAPTERS.flatMap(c => c.questionPool).filter(q => app.isProof(q));
const meText = els => els.meView.innerHTML.replace(/&#39;/g, "'");   // as the browser shows it
const answer = (app, els, i, v) => { els["qi_" + i].value = v; app.checkAnswer(i); };

(async () => {
  // ---- 1. First try only (Practice)
  at("2026-12-05T01:00:00Z");                      // 12:00 Sydney (AEDT)
  let store = {}, { app, els } = boot(store);
  const qs = plain(app).slice(0, 6); app.cq = qs; app.buildQuestions();
  answer(app, els, 0, qs[0].a);
  ok(app.today === 1 && els.qf_0.innerHTML === "✅ Correct!", "right first time: Today +1, plain ✅ Correct!");
  answer(app, els, 1, "999wrong"); answer(app, els, 1, qs[1].a);
  ok(app.today === 1, "wrong then right: Today +0");
  ok(app.scores[1] === true, "wrong then right: still counts in the set score");
  ok(els.qf_1.innerHTML === "✅ Correct! (Only first-try answers count toward today's goal.)", "wrong then right: feedback explains the first-try rule");
  ok(!!app.s.mistakes[qs[1].id], "wrong then right: the question stays in Review mistakes");
  answer(app, els, 2, "999"); answer(app, els, 2, "998"); answer(app, els, 2, qs[2].a);
  ok(app.today === 1 && app.scores[2] === true, "two wrong tries then right: Today +0, set score +1");
  answer(app, els, 3, ""); answer(app, els, 3, "   "); answer(app, els, 3, qs[3].a);
  ok(app.today === 2 && els.qf_3.innerHTML === "✅ Correct!", "empty input is not a try: then right counts +1");
  answer(app, els, 0, qs[0].a); app.checkAnswer(0); app.checkAnswer(1);
  ok(app.today === 2, "re-checking correct answers adds nothing");
  app.switchTab("summary"); app.switchTab("practice"); app.checkAnswer(0); app.checkAnswer(3);
  ok(app.today === 2, "tab switch then re-check adds nothing");
  ({ app, els } = boot(store));
  ok(app.today === 2 && app.s.history["2026-12-05"] === 2, "reload: Today unchanged (2)");

  // ---- 2. Proof cards
  ({ app, els } = boot({}));
  const pf = proofs(app).slice(0, 3); app.cq = pf; app.buildQuestions();
  app.selfMark(0, true);
  ok(app.today === 1 && els.qf_0.textContent === "✅ Marked as correct.", "proof: I got it first → +1");
  app.selfMark(0, false); app.selfMark(0, true); app.selfMark(0, false); app.selfMark(0, true);
  ok(app.today === 1, "proof: toggling many times never adds more");
  app.selfMark(1, false); app.selfMark(1, true);
  ok(app.today === 1, "proof: Not yet then I got it → +0");
  ok(/Only first-try answers count/.test(els.qf_1.textContent), "proof: Not yet then I got it explains the rule");
  for (let k = 0; k < 5; k++) { app.selfMark(1, false); app.selfMark(1, true); }
  ok(app.today === 1 && app.scores[1] === true, "proof: toggling after Not yet never adds; still marked correct in the set");

  // ---- 3. Review mistakes sets
  ({ app, els } = boot({}));
  const rq = plain(app).slice(10, 12); app.cq = rq; app.buildQuestions();
  answer(app, els, 0, "999"); answer(app, els, 1, "999");
  app.openReview(null);
  const iA = app.cqs.findIndex(q => q.id === rq[0].id), iB = app.cqs.findIndex(q => q.id === rq[1].id);
  answer(app, els, iA, rq[0].a);
  ok(app.today === 1, "Review mistakes: right first time in the review set → +1");
  answer(app, els, iB, "998"); answer(app, els, iB, rq[1].a);
  ok(app.today === 1 && app.scores[iB] === true, "Review mistakes: wrong then right → +0, set score still counts");

  // ---- 4. Notes on the page
  ({ app, els } = boot({})); app.renderToday(); app.renderMe();
  ok(els.todayBox.innerHTML.includes(NOTE), "Today bar shows the first-try note");
  ok(els.meView.innerHTML.includes(NOTE), "Me panel shows the first-try note");

  // ---- 5. Goal change starts tomorrow
  store = {};
  at("2026-12-04T05:00:00Z"); ({ app, els } = boot(store));
  app.cq = plain(app).slice(0, 10); app.buildQuestions(); app.cqs.forEach((q, i) => answer(app, els, i, q.a));   // Dec 4: 10 → met
  at("2026-12-05T10:00:00Z");                      // 21:00 Sydney, Dec 5
  ({ app, els } = boot(store));
  app.cq = plain(app).slice(20, 26); app.buildQuestions(); app.cqs.forEach((q, i) => answer(app, els, i, q.a));   // 6 correct
  ok(app.currentStreak() === 1, "before the change: streak 1 (yesterday met, today 6/10 not met yet)");
  app.setDailyGoal(5);
  app.renderToday();
  ok(/Today: <b>6 \/ 10<\/b>/.test(els.todayBox.innerHTML) && !/✅ goal met/.test(els.todayBox.innerHTML), "change to 5 at 21:00: today stays 6 / 10, not met");
  ok(app.currentStreak() === 1, "change to 5 at 21:00: streak not extended");
  ok(app.s.goalByDay["2026-12-05"] === 10 && app.s.dailyGoal === 5 && app.s.goalFrom === "2026-12-06", "saved: today's goal 10, new goal 5 from 2026-12-06");
  ok(meText(els).includes("New goal 5 starts tomorrow (today's goal stays 10)."), "Me panel: New goal 5 starts tomorrow (today's goal stays 10).");
  app.setDailyGoal(15); app.setDailyGoal(5);
  ok(app.s.dailyGoal === 5 && app.s.goalByDay["2026-12-05"] === 10 && app.s.goalFrom === "2026-12-06", "two more changes the same day: latest (5) wins, still from tomorrow; today stays 10");
  app.setDailyGoal(20);
  ok(app.s.dailyGoal === 20 && meText(els).includes("New goal 20 starts tomorrow (today's goal stays 10)."), "changing again the same day: latest choice (20) shown");
  app.setDailyGoal(5);
  at("2026-12-06T01:00:00Z"); ({ app, els } = boot(store)); app.renderToday();
  ok(/Today: <b>0 \/ 5<\/b>/.test(els.todayBox.innerHTML), "next day: goal is 5");
  ok(app.currentStreak() === 0, "next day: Dec 5 was not met, so the streak is 0");
  app.cq = plain(app).slice(30, 35); app.buildQuestions(); app.cqs.forEach((q, i) => answer(app, els, i, q.a));
  ok(app.currentStreak() === 1 && app.s.goalByDay["2026-12-06"] === 5, "next day: 5 correct meets the new goal (streak 1)");
  ok(app.s.goalByDay["2026-12-05"] === 10 && app.s.goalByDay["2026-12-04"] === 10, "streak uses the goal in force on each day (Dec 4 and 5: 10, Dec 6: 5)");
  app.renderMe();
  ok(!/starts tomorrow/.test(els.meView.innerHTML), "once the new goal has started, no pending message");

  // ---- 6. Sydney day boundary for the start date
  const startAt = iso => { at(iso); const b = boot({}); b.app.setDailyGoal(15); return b.app.s; };
  let s = startAt("2026-12-05T12:59:00Z");        // 23:59 AEDT Dec 5
  ok(s.goalFrom === "2026-12-06" && s.goalByDay["2026-12-05"] === 10, "23:59 Sydney (summer): starts 2026-12-06; Dec 5 keeps 10");
  s = startAt("2026-12-05T13:01:00Z");            // 00:01 AEDT Dec 6
  ok(s.goalFrom === "2026-12-07" && s.goalByDay["2026-12-06"] === 10, "00:01 Sydney (summer): starts 2026-12-07; Dec 6 keeps 10");
  s = startAt("2026-06-05T13:59:00Z");            // 23:59 AEST Jun 5
  ok(s.goalFrom === "2026-06-06", "23:59 Sydney (winter): starts 2026-06-06");
  s = startAt("2026-06-05T14:01:00Z");            // 00:01 AEST Jun 6
  ok(s.goalFrom === "2026-06-07", "00:01 Sydney (winter): starts 2026-06-07");
  store = {}; at("2026-12-05T12:59:00Z"); ({ app } = boot(store)); app.setDailyGoal(5);
  at("2026-12-05T13:01:00Z"); ({ app, els } = boot(store)); app.renderToday();
  ok(/Today: <b>0 \/ 5<\/b>/.test(els.todayBox.innerHTML), "changed at 23:59, two minutes later (00:01 next day) the new goal applies");

  // ---- 7. Merge rules
  at("2026-12-05T10:00:00Z");
  ({ app } = boot({}));
  const local = { history: { "2026-12-05": 6 }, goalByDay: { "2026-12-05": 10 }, dailyGoal: 5, goalSetAt: "2026-12-05T10:00:00Z", goalFrom: "2026-12-06" };
  const cloudOld = { history: { "2026-12-05": 4 }, goalByDay: {}, dailyGoal: 15, goalSetAt: "2026-12-01T00:00:00Z", goalFrom: "2026-12-02" };
  let m = app.mergeData(local, cloudOld);
  ok(m.goalByDay["2026-12-05"] === 10 && m.dailyGoal === 5 && m.goalFrom === "2026-12-06" && m.history["2026-12-05"] === 6, "merge: today's goal stays fixed (10); later choice (5, from tomorrow) wins");
  m = app.mergeData(cloudOld, local);
  ok(m.goalByDay["2026-12-05"] === 10 && m.dailyGoal === 5 && m.goalFrom === "2026-12-06", "merge: same result in either order");
  const cloudNewer = { history: {}, goalByDay: { "2026-12-05": 10 }, dailyGoal: 20, goalSetAt: "2026-12-05T10:30:00Z", goalFrom: "2026-12-06" };
  m = app.mergeData(local, cloudNewer);
  ok(m.dailyGoal === 20 && m.goalFrom === "2026-12-06" && m.goalByDay["2026-12-05"] === 10, "merge: the most recently chosen pending goal wins (20 from the cloud)");
  m = app.mergeData({ history: { "2026-12-05": 3 }, goalByDay: { "2026-12-05": 10 }, dailyGoal: 10 }, { history: {}, goalByDay: { "2026-12-05": 10 }, dailyGoal: 15, goalSetAt: "2026-12-05T09:00:00Z", goalFrom: "2026-12-06" });
  ok(m.goalByDay["2026-12-05"] === 10 && m.dailyGoal === 15, "merge: a pending goal from the other device does not change today's goal");
  // with mock Firebase: signed-out change today, then sign in
  store = {}; const cloud = { u1: { history: { "2026-12-04": 10 }, goalByDay: { "2026-12-04": 10 }, dailyGoal: 10, goalSetAt: "2026-11-01T00:00:00Z" } };
  ({ app, els } = boot(store, cloud));
  app.cq = plain(app).slice(0, 6); app.buildQuestions(); app.cqs.forEach((q, i) => answer(app, els, i, q.a));
  app.setDailyGoal(5);
  await app.auth({ uid: "u1", displayName: "Parent" }); await new Promise(r => setTimeout(r, 10));
  const c = cloud.u1;
  ok(c.goalByDay["2026-12-05"] === 10 && c.dailyGoal === 5 && c.goalFrom === "2026-12-06" && c.history["2026-12-05"] === 6 && c.history["2026-12-04"] === 10,
    "sign-in merge (mock Firebase): cloud gets today's goal 10, pending goal 5 from tomorrow, both days' history");
  app.renderToday();
  ok(/Today: <b>6 \/ 10<\/b>/.test(els.todayBox.innerHTML), "after sign-in: today still 6 / 10");

  // ---- 8. Existing history is not changed
  store = { y9history: JSON.stringify({ "2026-12-01": 10, "2026-12-02": 12, "2026-12-03": 4 }), y9goalByDay: JSON.stringify({ "2026-12-01": 10, "2026-12-02": 10, "2026-12-03": 10 }), y9dailyGoal: "10" };
  const before = store.y9history;
  at("2026-12-03T05:00:00Z"); ({ app } = boot(store));
  ok(JSON.stringify(app.s.history) === before && app.currentStreak() === 2 && app.bestStreak() === 2, "data saved before this change loads unchanged (history, streak 2)");

  console.log(`first-try and goal tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
  console.log(`RESULT ${pass}/${pass + fail}`);
  process.exit(fail ? 1 : 0);
})();
