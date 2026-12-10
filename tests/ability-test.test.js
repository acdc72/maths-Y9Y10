// feature/ability-test: the ability test and study plan (docs/requirements-assessment.md part A; docs/ability-test.md).
// Runs the app's script with a mock DOM and a controlled clock. Checks:
//  1. parts and adaptive branching: B first for every chapter, then C/D after a right B and A after a wrong B (all 4 paths);
//  2. ratings Strong / Secure / Developing / Weak; Skip and blank answers;
//  3. no hints and no right/wrong feedback during the test; no question or answer on the result screens;
//  4. timer: shown, counts down, at 0 the part ends and unanswered = wrong;
//  5. leaving: asks first, ends the part (not saved), a restart shows different questions; reload = left;
//  6. no effect on Today, Review mistakes, chapter scores or Mark Done;
//  7. study plan: every chapter once; no chapter before a Weak/Developing prerequisite (dependency map); weakest first
//     where the map allows; actions; Year 8 pointer from the wrong A question's skill; plan items open the chapter;
//     Done chapters ticked;
//  8. re-test: history kept, previous test's questions avoided where possible, the plan uses the latest complete test;
//  9. saving and merge (local and cloud, two devices); cleaning of bad data;
// 10. Parent view "Ability tests" section.
// Usage: node ability-test.test.js [path/to/index.html]. All names and emails are made up.
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const clone = x => JSON.parse(JSON.stringify(x));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };

// ---- a fresh app: mock DOM, localStorage, Firebase, clock
let NOW = Date.parse("2026-12-08T09:00:00+11:00");
const realNow = Date.now; Date.now = () => NOW;
globalThis.setInterval = () => 1; globalThis.clearInterval = () => {};
function makeApp(store = {}, cloud = null) {
  const els = {};
  const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, classList: { toggle() {}, add() {}, remove() {}, contains: () => false }, append() {}, set className(v) {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, select() {} });
  const el = id => els[id] || (els[id] = mk(id));
  globalThis.window = { scrollTo() {} };
  const document = { getElementById: el, querySelector: () => mk("q"), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), execCommand: () => true };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v } };
  const writes = []; let authCb;
  const docRef = id => ({ get: async () => ({ exists: !!(cloud && cloud[id]), data: () => clone(cloud[id]) }),
    set: async (d, o) => { writes.push({ id, keys: Object.keys(d), o }); if (cloud) cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : { ...(cloud[id] || {}), ...clone(d) }; } });
  const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: () => ({ doc: docRef, where: () => ({ get: async () => ({ docs: [] }) }) }) }) };
  firebase.firestore = require(require("path").join(__dirname, "fs-compat.js"))(firebase.firestore);  // course layer: sub-collections and batch()
  const app = new Function("document", "localStorage", "firebase", "alert", "navigator", code + `;return{
    get abilityTests(){return abilityTests},set abilityTests(v){abilityTests=v},get abRun(){return abRun},get history(){return history},get mistakes(){return mistakes},
    get progress(){return progress},set progress(v){progress=v},get chapterScores(){return chapterScores},get currentChapter(){return currentChapter},get goalByDay(){return goalByDay},
    abIntro,abStart,abNext,abTick,abClock,abGuard,abStay,abLeaveNow,abOpen,abilityHtml,abParentHtml,studyPlan,abRatings,abRating,abLatest,abCurrent,abComplete,
    cleanAbility,mergeAbility,mergeData,normData,snapshot,saveProgress,readLocal,applyData,cleanStudent,parentStats,goHome,openMe,showView,renderHome,isCorrect,
    ASSESSMENT,ABQ,AB_PARTS,DEPS,YEAR8,CHAPTERS,CHBYID,sydneyDate,dayShift,fmtDay};`)(document, localStorage, firebase, () => {}, {});
  return { app, els, el, store, writes, auth: () => authCb };
}

// helpers to drive a part: answer(q) returns the text to type ('' = Skip)
const RIGHT = q => q.a, WRONG = () => "wrong answer 999";
function runPart(A, part, answer, stopAfter = Infinity) {
  const { app, el } = A; app.abIntro(part); app.abStart(part); const shown = [];
  while (app.abRun && shown.length < stopAfter) {
    const R = app.abRun, it = R.queue[R.i]; shown.push({ ch: it.ch, stage: it.stage, q: it.q, html: el("testView").innerHTML });
    const v = answer(it.q, it, shown.length - 1); el("qi_t").value = v; app.abNext(v === "");
  }
  return shown;
}
const lastTest = app => app.abilityTests[app.abilityTests.length - 1];
const bankText = (app, s) => app.ASSESSMENT.filter(q => s.includes(q.q.replace(/<[^>]+>/g, "").slice(0, 40)));

// ================= 1-3. adaptive branching, ratings, no feedback
{
  const A = makeApp(), { app, el } = A;
  ok(app.abilityTests.length === 0 && /id="abilityCard"/.test(app.abilityHtml()), "no test yet: the home shows the Ability test card with 4 parts");
  ok(JSON.stringify(app.AB_PARTS) === JSON.stringify({ 1: [1, 2, 3, 4, 5], 2: [6, 7, 8, 9, 11], 3: [12, 13, 14, 15], 4: [16, 17, 18, 19] }), "parts: 1 = Ch 1–5, 2 = Ch 6, 7, 8, 9, 11, 3 = Ch 12–15, 4 = Ch 16–19 (18 chapters)");
  app.abIntro(1);
  ok(/Part 1 of 4/.test(el("testView").innerHTML) && /15 minutes/.test(el("testView").innerHTML) && /id="abStart"/.test(el("testView").innerHTML) && !app.abRun, "intro: part, 15 minutes and rules; the timer starts only with Start");
  // path per chapter: [B, follow-up]
  const plan = { 1: [1, 1], 2: [1, 0], 3: [0, 1], 4: [0, 0], 5: [1, ""] };
  const shown = runPart(A, 1, (q, it) => { const p = plan[it.ch][it.stage === "b" ? 0 : 1]; return p === "" ? "" : p ? RIGHT(q) : WRONG(); });
  ok(shown.length === 10, `part 1 asks 10 questions, 2 per chapter (${shown.length})`);
  ok(shown.slice(0, 5).every((x, i) => x.stage === "b" && x.q.s === "B" && x.ch === app.AB_PARTS[1][i]), "first a B question in every chapter, in chapter order");
  ok(shown.slice(5).every((x, i) => x.ch === app.AB_PARTS[1][i]), "then the second question of every chapter, in chapter order");
  const fol = c => shown.find(x => x.ch === c && x.stage === "n").q.s;
  ok(["C", "D"].includes(fol(1)) && ["C", "D"].includes(fol(2)) && ["C", "D"].includes(fol(5)), "B right → a C or D question (Ch 1, 2, 5)");
  ok(fol(3) === "A" && fol(4) === "A", "B wrong → an A question (Ch 3, 4)");
  ok(shown.every(x => x.q.ch === x.ch), "every question is from its own chapter");
  const t = lastTest(app), R = app.abRatings(t);
  ok(R[1].rating === "Strong" && R[2].rating === "Secure" && R[3].rating === "Developing" && R[4].rating === "Weak", "ratings: B✅ C/D✅ Strong, B✅ C/D❌ Secure, B❌ A✅ Developing, B❌ A❌ Weak");
  ok(R[5].rating === "Secure" && t.parts[1].res[5].nOk === false, "Skip counts as wrong (Ch 5: B✅, skipped C/D → Secure)");
  ok(t.parts[1].un === 0, "all answered: 0 unanswered");
  ok(t.parts[1].res[4].sk === app.ABQ.get(t.parts[1].res[4].n).skill && !t.parts[1].res[3].sk && !t.parts[1].res[1].sk, "the A question's basic skill is saved only for a Weak chapter (Ch 4), not Developing (Ch 3) or after a right B");
  // the four paths each give their rating directly
  ok([[1, 1], [1, 0], [0, 1], [0, 0]].map(([b, n]) => app.abRating({ bOk: !!b, nOk: !!n })).join() === "Strong,Secure,Developing,Weak", "abRating covers all 4 paths");
  ok(app.abRating({ bOk: false, nOk: false }, { b: false, n: false }) === "Not finished" && app.abRating({ bOk: false, nOk: false }, { b: true, n: false }) === "Not finished"
    && app.abRating({ bOk: true, nOk: false }, { b: true, n: false }) === "Secure", "abRating with unanswered questions: B not answered, or B wrong and A not answered → Not finished; B right, C/D not answered → Secure");
  // no feedback, no hints
  const qhtml = shown.map(x => x.html).join("");
  ok(!/✅|❌|Correct|Not quite|q-feedback/.test(qhtml), "no right/wrong feedback on any question screen");
  ok(!/hint/i.test(qhtml) && shown.every(x => !x.html.includes(x.q.h)), "no hint button and no hint text on any question screen");
  ok(shown.every(x => /id="abTimer"[^>]*role="timer"|role="timer"[^>]*id="abTimer"/.test(x.html) || /id="abTimer"/.test(x.html)), "the timer is shown on every question");
  ok(shown.every(x => /Part 1 of 4 · Question \d+ of 10/.test(x.html)), "every question shows 'Part 1 of 4 · Question n of 10'");
  const done = el("testView").innerHTML;
  ok(/Part 1 of 4 done/.test(done) && /Still to do: Part 2, Part 3, Part 4/.test(done), "after the part: 'Part 1 of 4 done' and the parts still to do");
  ok(!/Strong|Secure|Developing|Weak/.test(done), "after 1 of 4 parts no rating is shown yet");
  // blank Next does nothing
  app.abIntro(2); app.abStart(2); const i0 = app.abRun.i; el("qi_t").value = "  "; app.abNext(false);
  ok(app.abRun && app.abRun.i === i0, "Next with a blank answer does nothing (only Skip moves on without an answer)");
  app.abLeaveNow();
}

// ================= 4. timer
{
  const A = makeApp(), { app, el } = A; NOW = Date.parse("2026-12-08T10:00:00+11:00");
  app.abIntro(2); app.abStart(2);
  ok(app.abClock() === "15:00", `the timer starts at 15:00 (${app.abClock()})`);
  NOW += 61000; app.abTick(); ok(app.abClock() === "13:59" && el("abTimer").textContent === "13:59", "after 61 s it shows 13:59");
  for (let k = 0; k < 3; k++) { const q = app.abRun.queue[app.abRun.i].q; el("qi_t").value = q.a; app.abNext(false); }
  NOW += 14 * 60000 - 2000; app.abTick();
  ok(app.abRun && el("abNote").textContent === "1 minute left.", "1 minute before the end it says '1 minute left.'");
  NOW += 3000; app.abTick();
  const t = lastTest(app), p = t.parts[2];
  ok(!app.abRun && p, "at 0 the part ends by itself and is saved");
  ok(p.un === 7, `unanswered questions are counted (3 answered of 10 → ${p.un} unanswered)`);
  ok(p.res[6].bOk && p.res[7].bOk && p.res[8].bOk && !p.res[9].bOk && !p.res[11].bOk, "answered B questions keep their result");
  ok(p.res[9].r === "Not finished" && p.res[11].r === "Not finished", "time-out in round 1: a chapter whose B was not answered is Not finished, not Weak");
  ok(p.res[9].n === undefined && p.res[11].n === undefined && !p.res[9].sk && !p.res[11].sk, "round 1 time-out: no second question and no skill is saved for a chapter never reached");
  ok([6, 7, 8].every(c => p.res[c].r === "Secure" && !p.res[c].nOk), "B right and the C/D question not answered stays Secure");
  ok(/The time ran out/.test(el("testView").innerHTML) && /7 questions were not answered/.test(el("testView").innerHTML) && /Not finished/.test(el("testView").innerHTML), "the end screen says the time ran out, how many were not answered, and what Not finished means");
  ok(app.studyPlan({ parts: { 2: p } }).filter(x => x.rating === "Not finished").every(x => x.action === "Check this chapter" && !x.year8), "Not finished → 'Check this chapter', no Year 8 pointer");
  // round 2 time-out: all B answered (Ch 12 and 13 wrong, Ch 14 and 15 right), then the A question of Ch 12 answered wrong,
  // the A question of Ch 13 shown but not answered, then the time runs out
  NOW = Date.parse("2026-12-08T12:00:00+11:00"); app.abIntro(3); app.abStart(3);
  for (const ok_ of [false, false, true, true]) { const q = app.abRun.queue[app.abRun.i].q; el("qi_t").value = ok_ ? q.a : "wrong 999"; app.abNext(false); }
  el("qi_t").value = "wrong 999"; app.abNext(false);
  const shownA13 = app.abRun.queue[app.abRun.i]; NOW += 15 * 60000; app.abTick();
  const p3 = lastTest(app).parts[3];
  ok(shownA13.ch === 13 && shownA13.q.s === "A", "round 2: the A question of Ch 13 is on the screen when the time runs out");
  ok(p3.res[12].r === "Weak" && p3.res[12].sk === app.ABQ.get(p3.res[12].n).skill, "round 2 time-out: B wrong and A answered wrong is still Weak, with its skill");
  ok(p3.res[13].r === "Not finished" && p3.res[13].n === shownA13.q.id && !p3.res[13].sk, "round 2 time-out: B wrong and A not answered is Not finished; no skill is saved from the unanswered A question");
  ok(p3.res[14].r === "Secure" && p3.res[15].r === "Secure" && p3.un === 3, "round 2 time-out: B right and C/D not answered stays Secure (3 unanswered)");
  const pl3 = app.studyPlan({ parts: { 3: p3 } }), y = c => pl3.find(x => x.ch === c).year8;
  ok(y(12).includes("Review Year 8") && y(13) === "", "Year 8 pointer for the Weak chapter only, never from an unseen or unanswered question");
  const saved = clone(app.abilityTests), back = app.cleanAbility(saved);
  ok(JSON.stringify(back) === JSON.stringify(app.cleanAbility(app.abilityTests)) && back[0].parts[2] && back[0].parts[3] && back[0].parts[2].res[6].n === undefined,
    "timed-out parts survive saving and reloading (Secure and Not finished without a second question are kept)");
  ok(!(() => { const g = clone(saved); g[0].parts[2].res[6].r = "Strong"; g[0].parts[2].res[6].nOk = true; return app.cleanAbility(g)[0].parts[2]; })(), "Strong without its second question drops the part");
  // an answer sent after the time is up is not counted
  NOW = Date.parse("2026-12-09T10:00:00+11:00"); app.abIntro(4); app.abStart(4);
  NOW += 15 * 60000 + 1; const q = app.abRun.queue[0].q; el("qi_t").value = q.a; app.abNext(false);
  ok(!app.abRun && lastTest(app).parts[4].res[16].bOk === false && lastTest(app).parts[4].res[16].r === "Not finished" && lastTest(app).parts[4].un === 8, "an answer sent after the time is up ends the part and is not counted");
}

// ================= 5. leaving and restart
{
  const store = {}, A = makeApp(store), { app, el } = A;
  app.abIntro(3); app.abStart(3); const first = app.abRun.queue.map(x => x.q.id);
  ok(app.abGuard(app.goHome) === true && app.abRun && /id="abLeaveYes"/.test(el("abAsk").innerHTML), "Home during a part asks first ('Leave the test' / 'Keep going')");
  app.abStay(); ok(app.abRun && el("abAsk").innerHTML === "", "Keep going: the part goes on");
  el("qi_t").value = "1"; app.abNext(false); el("qi_t").value = "1"; app.abNext(false);
  const shown1 = lastTest(app).seen.slice();
  app.openMe(); ok(app.abRun && /abLeaveYes/.test(el("abAsk").innerHTML), "the Me button also asks first");
  app.abLeaveNow(); ok(!app.abRun && !lastTest(app).parts[3], "Leave: the part ends and is not saved");
  ok(shown1.length === 3 && shown1.every(id => first.includes(id)), "the questions shown before leaving are remembered (3 shown)");
  app.abIntro(3); app.abStart(3); const second = app.abRun.queue.map(x => x.q.id);
  ok(second.every(id => !shown1.includes(id)), "restart: none of the questions shown before comes back");
  // the safety net: any other screen ends the part
  app.showView("lessonView"); ok(!app.abRun, "opening any other screen during a part ends it");
  // reload: a part in progress is not saved; the seen list is
  app.abIntro(4); app.abStart(4); const s4 = app.abRun.queue[0].q.id;
  const B = makeApp(store).app; B.renderHome();
  const t = B.abilityTests[B.abilityTests.length - 1];
  ok(!t.parts[4] && t.seen.includes(s4), "after a reload the part is not done (restarts) and its shown questions are remembered");
  B.abIntro(4); B.abStart(4); ok(B.abRun.queue[0].q.id !== s4, "after a reload the restarted part starts with a different question");
  // a done part cannot be sat again in the same test
  const C = makeApp(), c = C.app; runPart(C, 1, RIGHT); c.abIntro(1);
  ok(/abDoneAlready/.test(C.el("testView").innerHTML) && !/id="abStart"/.test(C.el("testView").innerHTML), "a part already done in this test cannot be sat again");
}

// ================= 6. no effect on Today, Review mistakes, scores, Mark Done; 3. results show no answers
{
  const A = makeApp(), { app, el } = A; NOW = Date.parse("2026-12-10T09:00:00+11:00");
  const before = JSON.stringify([app.history, app.mistakes, app.chapterScores, app.progress, app.goalByDay]);
  let n = 0; for (const p of [1, 2, 3, 4]) runPart(A, p, q => (n++ % 3 ? WRONG() : RIGHT(q)));
  ok(JSON.stringify([app.history, app.mistakes, app.chapterScores, app.progress, app.goalByDay]) === before, "a whole test with right and wrong answers leaves Today, the mistakes book, chapter scores and Mark Done unchanged");
  const ab = code.slice(code.indexOf("// ---- Ability test → study plan"), code.indexOf("function copyParentDisputes(){"));
  ok(ab.length > 1000 && !/\b(recordWrong|recordRight|countCorrect|markChapterDone|disputeAnswer)\(/.test(ab), "the ability test code never calls recordWrong, recordRight, countCorrect, markChapterDone or disputeAnswer");
  const done = el("testView").innerHTML;
  ok(/All 4 parts are done/.test(done) && (done.match(/class="ph-ch"/g) || []).length === 18, "after all 4 parts: the rating of all 18 chapters");
  ok(!bankText(app, done).length && !/Answer|answer was|correct answer/i.test(done.replace(/not answered/g, "")), "the result screen shows no question and no answer");
  const home = app.abilityHtml();
  ok(!bankText(app, home).length, "the study plan shows no question and no answer");
}

// ================= 7. study plan
{
  const A = makeApp(), { app } = A;
  const ids = app.CHAPTERS.map(c => c.id), RANK = { Weak: 0, Developing: 1, "Not finished": 1, Secure: 2, Strong: 3 };
  const kinds = [[1, 1, "Strong"], [1, 0, "Secure"], [0, 1, "Developing"], [0, 0, "Weak"], [0, 0, "Not finished"]];
  const mk = (rate, sk = {}) => { const parts = {}; for (const [p, chs] of Object.entries(app.AB_PARTS)) { parts[p] = { at: "2026-12-0" + p + "T00:00:00.000Z", un: 0, res: {} };
      for (const c of chs) { const [b, n, r] = kinds[rate(c)], A0 = app.ASSESSMENT.find(q => q.ch === c && q.s === (b ? "C" : "A")), B0 = app.ASSESSMENT.find(q => q.ch === c && q.s === "B");
        parts[p].res[c] = { b: B0.id, bOk: !!b, nOk: !!n, r }; if (r !== "Not finished") parts[p].res[c].n = (sk[c] ? app.ASSESSMENT.find(q => q.ch === c && q.skill === sk[c]) || A0 : A0).id;
        if (r === "Weak") parts[p].res[c].sk = app.ABQ.get(parts[p].res[c].n).skill; } }
    return app.cleanAbility([{ id: "2026-12-01T00:00:00.000Z", parts, seen: [] }])[0]; };
  let bad = 0, badGreedy = 0, badAll = 0, seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 400; k++) {
    const r = {}; ids.forEach(c => r[c] = Math.floor(rnd() * 5)); const t = mk(c => r[c]), plan = app.studyPlan(t), order = plan.map(p => p.ch);
    if (order.length !== 18 || new Set(order).size !== 18) badAll++;
    const R = app.abRatings(t);
    for (const [p, c] of app.DEPS) if (RANK[R[p].rating] <= 1 && order.indexOf(p) > order.indexOf(c)) bad++;
    // weakest first where the map allows: each step takes the weakest chapter whose Weak/Developing prerequisites are placed
    const left = new Set(ids); for (const c of order) { const ready = [...left].filter(x => !app.DEPS.some(([p, k2]) => k2 === x && left.has(p) && RANK[R[p].rating] <= 1));
      const best = Math.min(...ready.map(x => RANK[R[x].rating])); if (!ready.includes(c) || RANK[R[c].rating] !== best) badGreedy++; left.delete(c); }
  }
  ok(!badAll, "400 random rating sets: every plan lists all 18 chapters once");
  ok(!bad, "400 random sets of the 5 ratings: no chapter comes before a Weak, Developing or Not finished prerequisite (dependency map)");
  ok(!badGreedy, "400 random rating sets: each place in the plan takes the weakest chapter the map allows");
  // examples
  const ex = (o, sk) => app.studyPlan(mk(c => o[c] ?? 0, sk)).map(p => p.ch);
  const all = v => Object.fromEntries(ids.map(c => [c, v]));
  const [St, Se, De, We] = [0, 1, 2, 3];   // index into kinds: Strong, Secure, Developing, Weak
  let o = ex(all(We)); ok(o.indexOf(1) < o.indexOf(4) && o.indexOf(4) < o.indexOf(15) && o.indexOf(15) < o.indexOf(17), "all Weak: Ch 1 → Ch 4 → Ch 15 → Ch 17 kept in map order");
  ok(o.indexOf(1) < o.indexOf(5) && o.indexOf(5) < o.indexOf(11) && o.indexOf(2) < o.indexOf(11) && o.indexOf(11) < o.indexOf(14) && o.indexOf(7) < o.indexOf(9) && o.indexOf(9) < o.indexOf(13), "all Weak: Ch 1 → Ch 5 → Ch 11 → Ch 14, Ch 2 before Ch 11, Ch 7 → Ch 9 → Ch 13");
  o = ex({ ...all(St), 4: We }); ok(o[0] === 4, "Ch 1 Strong and Ch 4 Weak: Ch 4 comes first (a Strong prerequisite does not hold it back)");
  o = ex({ ...all(St), 1: Se, 4: We }); ok(o[0] === 4, "Ch 1 Secure and Ch 4 Weak: Ch 4 comes first (a Secure prerequisite does not hold it back)");
  o = ex({ ...all(St), 1: We, 4: We }); ok(o.indexOf(1) < o.indexOf(4), "Ch 1 Weak and Ch 4 Weak: Ch 1 first");
  o = ex({ ...all(St), 7: De, 9: We }); ok(o[0] === 7 && o[1] === 9, "Ch 7 Developing holds back Ch 9 (Weak): Ch 7, then Ch 9");
  o = ex(all(0)); ok(JSON.stringify(o) === JSON.stringify(ids), "all Strong: chapter order");
  const NF = 4;
  o = ex({ ...all(St), 1: NF, 4: We }); ok(o[0] === 1 && o[1] === 4, "Ch 1 Not finished holds back Ch 4 (Weak): Ch 1, then Ch 4");
  o = ex({ ...all(St), 3: NF, 2: De }); ok(o[0] === 2 && o[1] === 3, "Not finished is ordered like Developing (same rank, then chapter number)");
  o = ex({ ...all(St), 3: NF, 2: We }); ok(o[0] === 2 && o[1] === 3, "Weak comes before Not finished");
  o = ex({ ...all(St), 3: NF, 2: Se }); ok(o.indexOf(3) < o.indexOf(2), "Not finished comes before Secure");
  const pn = app.studyPlan(mk(c => (c === 5 ? NF : St))).find(x => x.ch === 5);
  ok(pn.rating === "Not finished" && pn.action === "Check this chapter" && pn.year8 === "", "Not finished: action 'Check this chapter', no Year 8 pointer");
  // actions and Year 8 pointer
  const t = mk(c => ({ 1: 3, 2: 2, 3: 1, 4: 0 }[c] ?? 0)), pl = app.studyPlan(t), by = c => pl.find(p => p.ch === c);
  ok(by(1).rating === "Weak" && by(1).action === "Study fully" && by(2).action === "Study fully" && by(3).action === "Review" && by(4).action === "Quick check", "actions: Weak and Developing → Study fully, Secure → Review, Strong → Quick check");
  const sk1 = app.ABQ.get(t.parts[1].res[1].n).skill;
  ok(by(1).year8 === "Review Year 8 " + app.YEAR8[sk1] + " in the textbook (" + sk1 + ")", `Weak: the Year 8 pointer comes from the wrong A question's skill (${by(1).year8})`);
  ok(!by(2).year8 && !by(3).year8 && !by(4).year8, "no Year 8 pointer for Developing, Secure or Strong");
  const skills = [...new Set(app.ASSESSMENT.filter(q => q.s === "A").map(q => q.skill))];
  ok(skills.length === 9 && skills.every(s => app.YEAR8[s]), "every basic skill in the bank has a Year 8 chapter");
  for (const s of skills) { const c = app.ASSESSMENT.find(q => q.s === "A" && q.skill === s).ch, p = app.studyPlan(mk(x => 3, { [c]: s })).find(x => x.ch === c);
    if (!p.year8.includes(app.YEAR8[s])) { ok(false, "Year 8 pointer for " + s); } }
  ok(true, "each of the 9 skills gives its own Year 8 chapter when its A question is the one got wrong");
  // home plan card: opens the chapter, Done ticked
  A.app.abilityTests = [t]; A.app.progress = { 3: true };
  A.store.y9abilityTests = JSON.stringify([t]); A.store.y9progress = JSON.stringify({ 3: true });
  const html = A.app.abilityHtml();
  const items = [...html.matchAll(/<button type="button" class="ab-item( done)?" data-ch="(\d+)" data-rating="(\w+)" onclick="abOpen\((\d+)\)">/g)];
  ok(items.length === 18 && items.every(m => m[2] === m[4]), "the home plan lists all 18 chapters, each opening its own chapter");
  ok(items.map(m => +m[2]).join() === pl.map(p => p.ch).join(), "the home plan is in study-plan order");
  ok(items.filter(m => m[1]).map(m => +m[2]).join() === "3" && /data-ch="3"[^>]*><span class="ab-tick" aria-label="Done">✅/.test(html), "a chapter marked Done shows ticked (✅) in the plan");
  ok(/id="studyPlan"/.test(html) && /Your study plan/.test(html) && /Show the whole plan \(18 chapters\)/.test(html), "the home card is 'Your study plan' (first 5, then the rest under 'Show the whole plan')");
  ok(html.includes(by(1).year8), "the Year 8 pointer shows in the home plan");
  A.app.abOpen(7); ok(A.app.currentChapter && A.app.currentChapter.id === 7, "tapping a plan item opens that chapter");
}

// ================= 8. re-test and history
{
  const A = makeApp(), { app } = A; NOW = Date.parse("2026-12-01T09:00:00+11:00");
  for (const p of [1, 2, 3, 4]) runPart(A, p, WRONG);
  const t1 = lastTest(app); ok(app.abComplete(t1) && !app.abCurrent() && app.abLatest() === t1, "after 4 parts the test is complete and is the latest");
  let html = app.abilityHtml();
  ok(/Suggested from 29 Dec 2026/.test(html), "the plan suggests a re-test 4 weeks later (29 Dec 2026)");
  ok((html.match(/class="ab-part"/g) || []).length === 4, "a re-test can be started any time (4 part buttons under the plan)");
  NOW = Date.parse("2026-12-05T09:00:00+11:00"); runPart(A, 2, RIGHT);
  const t2 = lastTest(app);
  ok(app.abilityTests.length === 2 && t2 !== t1 && app.abCurrent() === t2 && app.abLatest() === t1, "a re-test is a new test; the first one is kept");
  const prev = new Set(t1.seen), used = Object.values(t2.parts[2].res).flatMap(r => [r.b, r.n]);
  ok(used.every(id => !prev.has(id)), "the re-test avoids the questions of the previous test (all new where possible)");
  html = app.abilityHtml(); ok(/A new ability test is in progress: 1 of 4 parts done/.test(html) && html.includes('data-rating="Weak"'), "while the re-test is in progress the plan still uses the latest complete test");
  for (const p of [1, 3, 4]) runPart(A, p, RIGHT);
  ok(app.abLatest() === t2 && !app.abilityHtml().includes('data-rating="Weak"'), "when the re-test is complete the plan uses it");
  ok(app.abilityTests.length === 2 && app.abComplete(t1), "both tests stay in the history");
  // the pool runs out: still a question (where possible = not always)
  for (let k = 0; k < 3; k++) { app.abIntro(1); app.abStart(1); app.abLeaveNow(); }
  app.abIntro(1); app.abStart(1); ok(app.abRun.queue.length === 5 && app.abRun.queue.every(x => x.q), "after many restarts there is still a B question for every chapter"); app.abLeaveNow();
}

// ================= 9. saving, merge, cleaning
{
  const store = {}, A = makeApp(store), { app } = A; NOW = Date.parse("2026-12-02T09:00:00+11:00");
  runPart(A, 1, RIGHT);
  ok(JSON.parse(store.y9abilityTests).length === 1 && JSON.parse(store.y9abilityTests)[0].parts[1], "signed out: the test is saved on this device (y9abilityTests)");
  ok("abilityTests" in app.snapshot(), "abilityTests is part of the saved data (snapshot)");
  const a = clone(app.abilityTests), b = clone(a);
  b[0].parts[2] = clone(a[0].parts[1]); b[0].parts[2].res = Object.fromEntries([6, 7, 8, 9, 11].map(c => [c, { b: "T" + c + "-aaaaaaa", bOk: true, n: "T" + c + "-bbbbbbb", nOk: false, r: "Secure" }])); b[0].parts[2].at = "2026-12-03T00:00:00.000Z";
  b[0].seen.push("T6-aaaaaaa"); b.push({ id: "2026-11-01T00:00:00.000Z", parts: {}, seen: ["T1-ccccccc"] });
  const m = app.mergeData({ abilityTests: a }, { abilityTests: b }).abilityTests, m2 = app.mergeData({ abilityTests: b }, { abilityTests: a }).abilityTests;
  ok(m.length === 2 && m[1].parts[1] && m[1].parts[2] && m[1].seen.includes("T6-aaaaaaa"), "merge: tests are joined by start time; parts done on either device are kept; seen lists are joined");
  ok(JSON.stringify(m) === JSON.stringify(m2), "merge gives the same result in either order");
  ok(JSON.stringify(app.mergeData({ abilityTests: m }, { abilityTests: m }).abilityTests) === JSON.stringify(m), "merging a copy with itself changes nothing");
  const early = clone(a), late = clone(a); late[0].parts[1].at = "2026-12-09T00:00:00.000Z"; late[0].parts[1].res[1] = { ...late[0].parts[1].res[1], bOk: true, nOk: false, r: "Secure" };
  ok(app.mergeData({ abilityTests: late }, { abilityTests: early }).abilityTests[0].parts[1].at === early[0].parts[1].at, "a part done on two devices keeps the first sitting");
  // cloud: save includes abilityTests; sign-in merges local and cloud
  const cloud = { u1: { abilityTests: b } }, C = makeApp(clone(store), cloud);
  (async () => {
    await C.auth()({ uid: "u1", displayName: "Test Student A", email: "student.a@example.com" }); await new Promise(r => setTimeout(r, 20));
    ok(C.app.abilityTests.length === 2 && C.app.abilityTests[1].parts[1] && C.app.abilityTests[1].parts[2], "sign-in: local and cloud tests are merged");
    const w = C.writes.filter(x => x.id === "u1" && x.keys.includes("abilityTests"));
    ok(w.length && w.every(x => x.o && x.o.mergeFields && x.o.mergeFields.includes("abilityTests")), "the cloud save writes abilityTests with the other progress fields (mergeFields)");
    ok(cloud.u1.abilityTests.length === 2, "users/{uid} holds the merged test history");
    finish();
  })();
  // cleaning
  const good = clone(a[0]); const cl = x => app.cleanAbility(x);
  ok(cl("x").length === 0 && cl([1, null, "a", {}]).length === 0, "cleaning: not a list, or items that are not tests, give nothing");
  const g1 = clone(good); delete g1.parts[1].res[3]; ok(!cl([g1])[0].parts[1], "a part with a chapter missing is dropped");
  const g2 = clone(good); g2.parts[1].res[1].b = "<img src=x>"; ok(!cl([g2])[0].parts[1], "a part with a bad question ID is dropped");
  const g3 = clone(good); g3.parts[1].res[1].bOk = "true"; g3.parts[1].res[2].nOk = 1; ok(!cl([g3])[0].parts[1], "right/wrong must be exactly true (\"true\" or 1 disagrees with the stored rating: the part is dropped)");
  const g4 = clone(good); g4.parts[1].res[4] = { ...g4.parts[1].res[4], bOk: false, nOk: false, r: "Weak", sk: "constructor" }; g4.parts[1].res[3] = { ...g4.parts[1].res[3], bOk: false, nOk: false, r: "Weak", sk: "__proto__" };
  ok(!cl([g4])[0].parts[1].res[4].sk && !cl([g4])[0].parts[1].res[3].sk, "a skill must be one of the 9 (constructor, __proto__ dropped)");
  const g5 = clone(good); g5.parts[7] = clone(good.parts[1]); g5.parts[1].at = "yesterday"; ok(!cl([g5])[0].parts[1] && !cl([g5])[0].parts[7], "a bad finish time, or a part other than 1–4, is dropped");
  const gr = (f) => { const g = clone(good); f(g.parts[1].res); return cl([g])[0].parts[1]; };
  ok(!gr(r => { r[1].r = "<b>Great</b>"; }) && !gr(r => { r[1].r = "constructor"; }) && !gr(r => { delete r[1].r; }), "a stored rating that is not one of the 5 drops the part");
  ok(!gr(r => { r[1] = { ...r[1], bOk: false, nOk: false, r: "Strong" }; }) && !gr(r => { r[1] = { ...r[1], bOk: true, r: "Not finished" }; }), "a rating that does not agree with right/wrong drops the part");
  const nf = gr(r => { r[1] = { b: r[1].b, bOk: false, nOk: false, r: "Not finished", sk: "geometry" }; });
  ok(nf && nf.res[1].r === "Not finished" && nf.res[1].n === undefined && !nf.res[1].sk, "Not finished may have no second question; a skill on it is dropped");
  ok(!gr(r => { r[1] = { b: r[1].b, bOk: false, nOk: false, r: "Weak" }; }), "Weak without its A question drops the part");
  const g6 = clone(good); g6.id = "x"; ok(cl([g6]).length === 0, "a test without a valid start time is dropped");
  const g7 = clone(good); g7.seen = ["T1-aaaaaaa", 5, "<b>", "T1-aaaaaaa"]; ok(JSON.stringify(cl([g7])[0].seen) === '["T1-aaaaaaa"]', "seen keeps only valid, distinct question IDs");
  ok(cl(Array(300).fill(0).map((_, i) => ({ id: new Date(Date.UTC(2026, 0, 1) + i * 864e5).toISOString(), parts: {}, seen: [] }))).length === 100, "at most 100 tests are kept");
}

// ================= 10. Parent view section
function parentChecks() {
  const A = makeApp(), { app } = A; NOW = Date.parse("2026-12-03T09:00:00+11:00");
  ok(/No ability test done yet/.test(app.abParentHtml([], {})), "Parent view with no test: 'No ability test done yet.'");
  for (const p of [1, 2, 3, 4]) runPart(A, p, (q, it) => (it.ch % 2 ? RIGHT(q) : WRONG()));
  NOW = Date.parse("2026-12-20T09:00:00+11:00"); runPart(A, 3, RIGHT);
  const raw = { displayName: "Test Student A", progress: { 1: true }, abilityTests: clone(app.abilityTests) };
  const S = app.cleanStudent(raw), st = app.parentStats(S), html = app.abParentHtml(st.ability, st.progress);
  ok(/Latest complete test: done 3 Dec 2026/.test(html), "Parent view: the date of the latest complete test");
  ok((html.match(/<tr data-ch=/g) || []).length === 18 && (html.match(/class="ab-rate r-(Strong|Secure|Developing|Weak)"/g) || []).length >= 36, "Parent view: a rating for each of the 18 chapters (and the plan's ratings)");
  ok(/id="phPlan"/.test(html) && (html.match(/<li data-ch=/g) || []).length === 18 && /Review Year 8 Ch/.test(html), "Parent view: the study plan with its Year 8 pointers");
  ok(/<li data-ch="1"[^>]*><span class="ab-tick">✅/.test(html), "Parent view: a chapter marked Done is ticked in the plan");
  ok(/A test is in progress: Part 3 done 20 Dec 2026/.test(html), "Parent view: a test in progress shows which parts are done");
  ok(!bankText(app, html).length, "Parent view: no question or answer");
  ok(st.last === "2026-12-20", "Parent view: 'last active' includes ability test parts");
  const nfT = clone(app.abilityTests[0]); nfT.parts[2].res[6] = { b: nfT.parts[2].res[6].b, bOk: false, nOk: false, r: "Not finished" };
  const nfH = app.abParentHtml(app.cleanAbility([nfT]), {});
  ok(/<tr data-ch="6">[^]*?<span class="ab-rate r-Not-finished">Not finished \(time ran out\)<\/span>/.test(nfH) && /<li data-ch="6" data-rating="Not finished">[^]*?Check this chapter/.test(nfH), "Parent view: 'Not finished (time ran out)' in the ratings and 'Check this chapter' in the plan");
  A.app.abilityTests = app.cleanAbility([nfT]); A.el("testView").innerHTML = ""; 
}
function finish() { parentChecks(); Date.now = realNow; console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0); }
