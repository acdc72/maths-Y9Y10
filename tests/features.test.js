// Feature branch suite: question IDs, Sydney dates, disputes, score versions + reset, mistakes book, merge rules, cloud writes.
// Usage: node features.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"); const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = []; const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); };
// controllable clock
let NOW = Date.parse("2026-12-05T01:00:00Z");
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(NOW); } static now() { return NOW; } }
function boot(store, cloud) {
  const raw = {}; const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append(...k) { this.kids = k; }, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [], createElement: t => ({ tag: t, style: {}, append(...k) { this.kids = k; }, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }), body: { appendChild() {} } };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  let authCb; const writes = [];
  const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb; }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: () => ({ doc: id => ({ get: async () => ({ exists: !!cloud[id], data: () => JSON.parse(JSON.stringify(cloud[id])) }), set: async (d, o) => { writes.push({ o: o || null, keys: Object.keys(d) }); (cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: JSON.parse(JSON.stringify(d[f])) }))) : o && o.merge ? { ...(cloud[id] || {}), ...JSON.parse(JSON.stringify(d)) } : JSON.parse(JSON.stringify(d))); } }) }) }) };
  const api = "{CHAPTERS,QBYID,hashId,sydneyDate,mergeData,recordWrong,recordRight,bookEntries,disputeAnswer,disputesText,removeDispute,resetScores,markChapterDone,checkAnswer,selfMark,openReview,buildQuestions,reviewCardHtml," +
    "get s(){return snapshot()},set cq(v){currentQuestions=v},set ch(v){currentChapter=v},set sc(v){scores=v},get la(){return lastAnswers},get review(){return reviewMode},get cqs(){return currentQuestions}}";
  firebase.firestore = require(require("path").join(__dirname, "fs-compat.js"))(firebase.firestore);  // course layer: sub-collections and batch()
  const app = new Function("document", "localStorage", "firebase", "Date", "window", "navigator", code + ";return " + api + ";")(document, localStorage, firebase, FakeDate, { scrollTo() {}, isSecureContext: false }, {});
  const els = new Proxy(raw, { get: (t, k) => el(k) }); app.auth = u => authCb(u);
  return { app, els, writes };
}
(async () => {
  // ---- question IDs
  let { app, els } = boot({}, {});
  const all = app.CHAPTERS.flatMap(c => c.questionPool);
  ok(all.every(q => q.id === q.ch + "-" + app.hashId(q.ch + "|" + (q.idq || q.q))), "IDs = chapter + hash of chapter|question text (the original text, idq, for a reworded question)");
  ok(new Set(all.map(q => q.id)).size === all.length, `all ${all.length} question IDs unique`);
  ok(app.QBYID.size === all.length, "lookup by ID covers every question");
  const before = new Map(all.map(q => [q.q + q.ch, q.id]));
  const pool = app.CHAPTERS[0].questionPool; pool.unshift({ s: "A", q: "A brand new question?", a: "1", h: "" });
  ok(app.hashId(pool[1].ch + "|" + pool[1].q) === before.get(pool[1].q + pool[1].ch).split("-")[1], "adding a question to a pool does not change other IDs");
  // ---- Sydney dates
  ok(app.sydneyDate(new Date("2026-12-05T12:59:00Z")) === "2026-12-05" && app.sydneyDate(new Date("2026-12-05T13:00:00Z")) === "2026-12-06", "Sydney date rolls over at midnight AEDT (13:00 UTC)");
  ok(app.sydneyDate(new Date("2026-06-05T14:00:00Z")) === "2026-06-06" && app.sydneyDate(new Date("2026-06-05T13:59:00Z")) === "2026-06-05", "Sydney date uses AEST (UTC+10) in winter");
  // ---- disputes + mistakes via the real answer flow (signed out)
  const store = {}; ({ app, els } = boot(store, {}));
  const q1 = app.QBYID.get([...app.QBYID.keys()].find(id => !app.QBYID.get(id).proof && app.QBYID.get(id).a === "5")) || app.CHAPTERS[0].questionPool[0];
  const q2 = app.CHAPTERS[3].questionPool[0];
  app.cq = [q1, q2]; app.buildQuestions();
  els.qi_0.value = "999wrong"; app.checkAnswer(0);
  ok(/I think my answer is right/.test(els.qf_0.innerHTML), "wrong answer shows the dispute link");
  ok(app.s.mistakes[q1.id] && app.s.mistakes[q1.id].wrong === 1 && app.s.mistakes[q1.id].lastWrong === "2026-12-05", "wrong answer adds the question to the mistakes book");
  app.disputeAnswer(0);
  ok(els.qd_0.textContent === "Saved — a parent will check it.", "dispute shows the saved message");
  let d = app.s.disputes[0];
  ok(d && d.qid === q1.id && d.ch === q1.ch && d.given === "999wrong" && d.stored === q1.a && d.day === "2026-12-05" && /T/.test(d.at) && d.q.length > 3, "dispute stores ID, chapter, question, answer given, stored answer, date/time");
  app.disputeAnswer(0); ok(app.s.disputes.length === 1 && /Already saved today/.test(els.qd_0.textContent), "max one dispute per question per day");
  ok(JSON.parse(store.y9disputes).length === 1 && JSON.parse(store.y9mistakes)[q1.id], "signed out: disputes and mistakes saved to localStorage");
  const txt = app.disputesText(); ok(/Answer given: 999wrong/.test(txt) && /Stored answer: /.test(txt) && /Question: /.test(txt), "Copy all text lists question, answer given and stored answer");
  ok(!/<[a-z]/i.test(txt), "copied text is plain (no HTML tags)");
  NOW += 86400000; app.cq = [q1]; app.buildQuestions(); els.qi_0.value = "999wrong"; app.checkAnswer(0); app.disputeAnswer(0);
  ok(app.s.disputes.length === 2 && app.s.mistakes[q1.id].wrong === 2, "a new day allows a new dispute; wrong count goes up");
  app.removeDispute(0); ok(app.s.disputes.length === 1 && Object.keys(app.s.disputesRemoved).length === 1, "Remove deletes a dispute (and remembers it for merges)");
  // ---- mastery: 2 correct on 2 different days; a wrong answer resets
  app.cq = [q1]; app.buildQuestions(); els.qi_0.value = q1.a; app.checkAnswer(0);
  ok(app.s.mistakes[q1.id].correctDays.length === 1, "correct once: still in the book");
  app.buildQuestions(); els.qi_0.value = q1.a; app.checkAnswer(0);
  ok(app.s.mistakes[q1.id] && app.s.mistakes[q1.id].correctDays.length === 1, "correct twice on the SAME day: still in the book");
  NOW += 86400000; app.buildQuestions(); els.qi_0.value = "999wrong"; app.checkAnswer(0);
  ok(app.s.mistakes[q1.id].correctDays.length === 0, "a wrong answer resets the correct count");
  app.buildQuestions(); els.qi_0.value = q1.a; app.checkAnswer(0); NOW += 86400000; app.buildQuestions(); els.qi_0.value = q1.a; app.checkAnswer(0);
  ok(!app.s.mistakes[q1.id] && app.s.mastered[q1.id], "correct on 2 different days: mastered and removed from the book");
  // proof "Not yet" adds; toggling to "I got it" counts as correct once
  const proof = app.CHAPTERS.find(c => c.id === 7).questionPool.find(q => q.proof || q.a === "proved");
  app.cq = [proof]; app.buildQuestions(); app.selfMark(0, false);
  ok(app.s.mistakes[proof.id] && app.s.mistakes[proof.id].wrong === 1, "proof 'Not yet' adds to the mistakes book");
  app.selfMark(0, false); ok(app.s.mistakes[proof.id].wrong === 1, "tapping 'Not yet' twice does not double count");
  // ---- review view: oldest first, max 15, chapter filter, missing IDs skipped
  const S2 = {}; ({ app, els } = boot(S2, {}));
  const qs = app.CHAPTERS.flatMap(c => c.questionPool.filter(q => !q.proof && q.a !== "proved")).slice(0, 20);
  qs.forEach((q, i) => { NOW = Date.parse("2026-11-01T00:00:00Z") + (20 - i) * 3600000; app.recordWrong(q); });
  S2.y9mistakes = JSON.stringify({ ...JSON.parse(S2.y9mistakes), "99-gone000": { ch: 99, wrong: 1, added: "2020-01-01T00:00:00Z", at: "2020-01-01T00:00:00Z", lastWrong: "2020-01-01", correctDays: [] } });
  ({ app, els } = boot(S2, {}));
  ok(/Review mistakes \(20\)/.test(app.reviewCardHtml()), "home card shows Review mistakes (N), skipping an unknown ID");
  app.openReview(null);
  ok(app.review && app.cqs.length === 15 && app.cqs[0].id === qs[19].id && app.cqs[1].id === qs[18].id && app.cqs[14].id === qs[5].id, "review: up to 15 questions, oldest first");
  ok(/Review this chapter only/.test(els.tabPractice.innerHTML) && /All chapters · 20/.test(els.tabPractice.innerHTML), "review view shows per-chapter counts");
  const ch1n = qs.filter(q => q.ch === 1).length; app.openReview(1);
  ok(app.cqs.length === Math.min(15, ch1n) && app.cqs.every(q => q.ch === 1), "Review this chapter only filters to that chapter");
  ok(!/regen-btn|mark-done-btn/.test(els.tabPractice.innerHTML) && /sym-btn/.test(els.tabPractice.innerHTML) && /hint-btn/.test(els.tabPractice.innerHTML), "review uses the same card, toolbar and hints (no Mark Done)");
  // ---- score versions + reset
  const S3 = { y9progress: JSON.stringify({ 1: true, 2: true }), y9scores: JSON.stringify({ 1: 14, 2: 9 }) }; ({ app, els } = boot(S3, {}));
  app.ch = app.CHAPTERS[0]; app.cq = new Array(15).fill(app.CHAPTERS[0].questionPool[0]); app.sc = { 0: true, 1: true, 2: true }; app.markChapterDone();
  let sc = JSON.parse(S3.y9scores);
  ok(sc[1].v === 2 && sc[1].best === 3 && sc[1].legacy === 14, "old score 14 does not count as best for a v2 attempt (v2 best 3, legacy kept)");
  ok(sc[2] === 9, "an untouched old score is not deleted");
  app.ch = app.CHAPTERS[0]; app.sc = { 0: true }; app.markChapterDone(); ok(JSON.parse(S3.y9scores)[1].best === 3, "a lower v2 attempt keeps the v2 best");
  ({ app, els } = boot(S3, {})); // reset keeps mistakes + disputes
  app.recordWrong(qs[0]); const keepD = [{ qid: qs[0].id, ch: qs[0].ch, q: "x", given: "1", stored: "2", at: "2026-12-01T00:00:00.000Z", day: "2026-12-01" }];
  S3.y9disputes = JSON.stringify(keepD); ({ app, els } = boot(S3, {}));
  els.resetInput.value = "reset"; app.resetScores(); ok(Object.keys(JSON.parse(S3.y9scores)).length === 2, "reset needs exactly RESET");
  els.resetInput.value = "RESET"; app.resetScores();
  ok(S3.y9scores === "{}" && S3.y9progress === "{}" && JSON.parse(S3.y9disputes).length === 1 && JSON.parse(S3.y9mistakes)[qs[0].id] && S3.y9resetAt, "RESET clears scores + Mark Done only; mistakes and disputes kept");
  // ---- merge rules
  const M = app.mergeData;
  const a = { disputes: [{ qid: "1-a", day: "2026-12-01", at: "2026-12-01T01:00:00Z" }, { qid: "1-b", day: "2026-12-01", at: "2026-12-01T02:00:00Z" }],
    mistakes: { "1-a": { ch: 1, wrong: 3, added: "2026-11-01T00:00:00Z", at: "2026-11-20T00:00:00Z", lastWrong: "2026-11-20", correctDays: ["2026-11-21"] } } };
  const b = { disputes: [{ qid: "1-a", day: "2026-12-01", at: "2026-12-01T05:00:00Z" }, { qid: "1-c", day: "2026-12-02", at: "2026-12-02T01:00:00Z" }],
    mistakes: { "1-a": { ch: 1, wrong: 1, added: "2026-11-05T00:00:00Z", at: "2026-11-25T00:00:00Z", lastWrong: "2026-11-25", correctDays: [] }, "1-d": { ch: 1, wrong: 1, added: "2026-11-02T00:00:00Z", at: "2026-11-02T00:00:00Z", lastWrong: "2026-11-02", correctDays: [] } } };
  let m = M(a, b);
  ok(m.disputes.length === 3 && m.disputes.filter(x => x.qid === "1-a").length === 1, "disputes merge: union, duplicates removed");
  const ma = m.mistakes["1-a"];
  ok(ma.wrong === 3 && ma.lastWrong === "2026-11-25" && ma.at === "2026-11-25T00:00:00Z" && ma.added === "2026-11-01T00:00:00Z" && ma.correctDays.length === 0 && m.mistakes["1-d"], "mistakes merge: union; higher wrong count, later dates, fewer correct days");
  ok(Object.keys(M(b, a).mistakes).length === 2 && JSON.stringify(M(a, b).mistakes["1-a"]) === JSON.stringify(M(b, a).mistakes["1-a"]), "mistakes merge is order-independent");
  m = M({ ...a, mastered: { "1-d": "2026-11-10T00:00:00Z" } }, b); ok(!m.mistakes["1-d"], "a question mastered after its last wrong answer stays out of the book");
  m = M({ ...a, mastered: { "1-a": "2026-11-21T00:00:00Z" } }, b); ok(!!m.mistakes["1-a"], "a wrong answer after mastery puts it back");
  m = M({ ...a, disputesRemoved: { "1-b|2026-12-01": "2026-12-03T00:00:00Z" } }, b); ok(!m.disputes.some(x => x.qid === "1-b"), "a removed dispute does not come back on merge");
  m = M({ scores: { 1: 14, 2: { v: 2, best: 5, of: 15, at: "2026-12-01T00:00:00Z" } }, progress: { 1: true, 2: true } }, { scores: { 1: { v: 2, best: 3, of: 15, at: "2026-12-02T00:00:00Z" }, 2: { v: 2, best: 7, of: 15, at: "2026-11-01T00:00:00Z" } } });
  ok(m.scores[1].best === 3 && m.scores[1].legacy === 14 && m.scores[2].best === 7, "scores merge: v2 beats old, best v2 kept, old kept as legacy");
  m = M({ scores: { 1: 14, 2: { v: 2, best: 9, of: 15, at: "2026-12-05T00:00:00Z" } }, progress: { 1: true, 2: true } }, { scores: {}, progress: {}, resetAt: "2026-12-03T00:00:00Z" });
  ok(!m.scores[1] && m.scores[2].best === 9 && !m.progress[1] && m.progress[2], "a reset on one device is not undone by older data from another");
  // ---- cloud: first sign-in merges local data, writes every progress field whole, later sign-ins do not re-merge unchanged local data
  const S4 = {}, cloud = { u1: { progress: { 3: true }, scores: { 3: 5 }, mistakes: {}, disputes: [] } }; let w; ({ app, els, writes: w } = boot(S4, cloud));
  app.recordWrong(qs[1]); await app.auth({ uid: "u1", displayName: "T" });
  ok(cloud.u1.mistakes[qs[1].id] && cloud.u1.progress[3], "first sign-in merges local mistakes into the cloud doc");
  // progress writes replace each field whole (mergeFields names every field written); merge only for displayName / parentEmails
  ok(w.length && w.every(({ o, keys }) => !o || (o.mergeFields && keys.length === o.mergeFields.length && keys.every(k => o.mergeFields.includes(k))) || (o.merge && keys.every(k => ["displayName", "parentEmails"].includes(k)))), "cloud writes replace whole fields (no deep merge)");
  app.cq = [qs[1]]; app.buildQuestions(); els.qi_0.value = qs[1].a; app.checkAnswer(0); NOW += 86400000; app.buildQuestions(); els.qi_0.value = qs[1].a; app.checkAnswer(0); await new Promise(r => setTimeout(r, 5));
  ok(!cloud.u1.mistakes[qs[1].id] && cloud.u1.mastered[qs[1].id], "signed in: a mastered question is removed from the cloud doc");
  await app.auth(null); await app.auth({ uid: "u1", displayName: "T" }); await new Promise(r => setTimeout(r, 5));
  ok(!cloud.u1.mistakes[qs[1].id], "signing in again does not bring a mastered question back from stale local data");
  ok(!/alert\(|confirm\(/.test(code.replace(/\/\/.*$/gm, "")), "no browser alert()/confirm() in the app");
  // Private names (one per line) live in tests/private-names.txt, which is git-ignored, so they never enter the repo.
  const pn = require("path").join(__dirname, "private-names.txt");
  const names = fs.existsSync(pn) ? fs.readFileSync(pn, "utf8").split(/\r?\n/).map(x => x.trim()).filter(Boolean) : [];
  ok(names.every(n => !h.toLowerCase().includes(n.toLowerCase())), `no private names in index.html (${names.length} checked)`);
  console.log(`feature tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
  console.log(`RESULT ${pass}/${pass + fail}`);
  process.exit(fail ? 1 : 0);
})();
