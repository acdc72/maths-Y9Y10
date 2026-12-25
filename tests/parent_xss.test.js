// Parent view security: a student's document is untrusted. A (made-up) student puts an HTML payload in EVERY field of
// their own document (abilityTests included) and in every field of the OC mock tests (mockTests, s3 course document,
// Phase 4a), and links a parent's email; the parent's views must render 0 injected elements.
// Usage: node parent_xss.test.js [path/to/index.html]   (default: ../index.html)
// All names and emails are made up.
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const clone = x => JSON.parse(JSON.stringify(x));

const els = {};
const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, classList: { toggle() {}, add() {}, remove() {} }, append(...k) { this.kids = k }, set className(v) {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, select() {} });
const el = id => els[id] || (els[id] = mk(id));
els.navParent = Object.assign(mk("navParent"), { hidden: true });
globalThis.window = { scrollTo() {} };
const document = { getElementById: el, querySelector: () => mk("q"), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), execCommand: () => true,
  // a course content file (content/s3.js, for the OC mock tests) is run when the app adds its script
  head: { appendChild(s) { setTimeout(() => { const f = require("path").join(__dirname, "..", String(s.src).split("?")[0]); if (require("fs").existsSync(f)) new Function("registerCourseContent", require("fs").readFileSync(f, "utf8"))(app.registerCourseContent); s.onload && s.onload(); }, 0); } } };
const store = {}; const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v } };

const cloud = {}, writes = []; let authCb;
const docRef = id => ({
  get: async () => ({ exists: !!cloud[id], data: () => clone(cloud[id]) }),
  set: async (d, o) => { writes.push({ id, keys: Object.keys(d), o: o || null });
    cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : o && o.merge ? { ...(cloud[id] || {}), ...clone(d) } : clone(d); }
});
const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb }, signOut() {} }), { GoogleAuthProvider: function () {} }),
  firestore: () => ({ collection: c => ({ doc: docRef, where: (f, op, v) => ({ get: async () =>
    ({ docs: Object.entries(cloud).filter(([, d]) => op === "array-contains" && Array.isArray(d[f]) && d[f].includes(v)).map(([id, d]) => ({ id, data: () => clone(d) })) }) }) }) }) };

firebase.firestore = require(require("path").join(__dirname, "fs-compat.js"))(firebase.firestore);  // course layer: sub-collections and batch()
const app = new Function("document", "localStorage", "firebase", "alert", "navigator", code + `;return{openParent,renderParent,renderMe,refreshStudent,parentStats,sydneyDate,dayShift,QBYID,pickParentCourse,registerCourseContent,courseById,
  hasMock:typeof mkParentHtml==='function',
  acceptStudent:typeof acceptStudent==='function'?acceptStudent:null,get parentStudents(){return parentStudents}};`)(document, localStorage, firebase, () => {}, {});

let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const tick = () => new Promise(r => setTimeout(r, 15));

// The payload: breaks out of attributes and text, and adds elements that would run script.
const X = `X"'></title></text></svg><img src=x onerror=window.__xss=1><x-pwn></x-pwn><script>window.__xss=1</script>`;
// Markers that can only appear in HTML if the payload was inserted unescaped.
const INJECTED = /<img|<x-pwn|<script/i;
const injected = s => (String(s).match(new RegExp(INJECTED.source, "gi")) || []).length;

(async () => {
  const T = app.sydneyDate(), qid = [...app.QBYID.keys()][0];
  // ability tests (feature/ability-test): bad shapes, and a valid-looking test with the payload in every string field
  const abRes=c=>c===19?{b:'T19-aaaaaaa',bOk:false,nOk:false,r:'Not finished',sk:X,[X]:X}:({b:'T'+c+'-aaaaaaa',bOk:c%2===0,n:'T'+c+'-bbbbbbb',nOk:false,r:c%2===0?'Secure':'Weak',sk:c%4===1?'geometry':X,[X]:X}),abParts={};
    for(const[p,chs]of Object.entries({1:[1,2,3,4,5],2:[6,7,8,9,11],3:[12,13,14,15],4:[16,17,18,19]}))abParts[p]={at:'2026-12-0'+p+'T01:00:00.000Z',un:X,res:Object.fromEntries(chs.map(c=>[c,abRes(c)])),[X]:X};
    const abilityTests=[X,{id:X,parts:X,seen:[X]},{id:'2026-11-01T00:00:00.000Z',parts:{1:{...abParts[1],res:{...abParts[1].res,1:{...abParts[1].res[1],r:X}}},3:{...abParts[3],res:{...abParts[3].res,12:{...abParts[3].res[12],r:'Strong'}}}},seen:[]},{id:'2026-12-01T00:00:00.000Z',parts:{...abParts,[X]:X,5:abParts[1]},seen:[X,'T1-aaaaaaa'],[X]:X},
      {id:'2026-12-05T00:00:00.000Z',parts:{1:{...abParts[1],at:'2026-12-06T00:00:00.000Z'},2:{at:'2026-12-06T00:00:00.000Z',un:3,res:{6:{b:X,n:X,sk:X}}}},seen:[]},{id:X+'2026-12-01T00:00:00.000Z',parts:abParts}];
  cloud.evil = {
    displayName: X,
    parentEmails: ["parent.one@example.com", X],
    progress: { 1: X, [X]: true },
    dailyGoal: X, goalFrom: X, goalSetAt: X, resetAt: X,
    history: { [T]: X, [app.dayShift(T, -1)]: X, [X]: X },
    goalByDay: { [T]: X, [app.dayShift(T, -2)]: X, [X]: X },
    scores: { 1: { v: 2, best: X, of: X, at: X }, 2: X, 3: { v: 2, legacy: X }, [X]: { v: 2, best: X, of: X } },
    mistakes: { [qid]: { ch: X, wrong: X, at: X, added: X, lastWrong: X, correctDays: [X] }, [X]: { wrong: X } },
    mastered: { [qid]: X, [X]: X },
    disputesRemoved: { [X]: X },
    disputes: [{ qid: X, ch: X, q: X, given: X, stored: X, alts: [X], at: X, day: X }, X, { ch: 1, q: X, given: X, stored: X, at: X }],
    abilityTests
  };
  // OC mock tests (Phase 4a): the s3 course document, with the payload in every field; two attempts are valid in shape
  const q35 = v => Array(35).fill(v), mkOk = { id: "mk-abcdef-123456", startedAt: "2026-12-14T00:00:00.000Z", finishedAt: "2026-12-14T00:40:00.000Z", mode: "timed", secondsUsed: 2400,
    autoSubmitted: true, qids: q35("s3-aaaaaaa"), answers: q35("A"), flagsCount: 3, score: 20, relaxed: ["adjacency"] };
  // Year 10 ability tests (PR 8a): the y10 course document, with the payload in every field, "Not learnt yet" included
  const ab10Res = c => ({ b: "y10T" + c + "-aaaaaaa", bOk: c % 2 === 0, n: "y10T" + c + "-bbbbbbb", nOk: false, r: c % 2 === 0 ? "Secure" : "Weak", sk: X, [X]: X }), ab10Parts = {};
  for (const [p, chs] of Object.entries({ 1: [1, 2, 3, 4], 2: [5, 7, 11, 17], 3: [6, 8, 12, 19], 4: [9, 14, 20], 5: [15, 16, 18] })) ab10Parts[p] = { at: "2026-12-0" + p + "T01:00:00.000Z", un: X, res: Object.fromEntries(chs.map(c => [c, ab10Res(c)])), [X]: X };
  ab10Parts[3].res[6] = { b: "y10T6-aaaaaaa", bOk: false, nOk: false, r: "Not learnt yet", [X]: X }; ab10Parts[5].res[15] = { b: X, bOk: X, nOk: X, r: "Not learnt yet", sk: X };
  const ab10Tests = [X, { id: X, parts: X, seen: [X] }, { id: "2026-12-01T00:00:00.000Z", parts: { ...ab10Parts, [X]: X, 6: ab10Parts[1] }, seen: [X, "y10T1-aaaaaaa"], [X]: X },
    { id: "2026-12-09T00:00:00.000Z", parts: { 1: { ...ab10Parts[1], res: { ...ab10Parts[1].res, 1: { ...ab10Parts[1].res[1], r: X } } }, 2: { at: X, un: 3, res: { 5: { b: X, n: X, sk: X } } } }, seen: [] }];
  cloud.evil.courseIds = ["s3", "y10", X];
  // Year 10 mock tests (PR 8b): the y10 course document, with the payload in every field; two results are valid in shape (a payload in the answers, the IDs and the extra fields)
  const q15 = v => Array(15).fill(v), ymOk = { id: "mk-abcdef-abcdef", paper: "A1", startedAt: "2026-12-26T00:00:00.000Z", finishedAt: "2026-12-26T00:30:00.000Z", mode: "timed", secondsUsed: 1800,
    autoSubmitted: true, qids: q15("y10MA1-aaaaaaa"), answers: q15("1"), marks: q15(false), flagsCount: 3, score: 0 };
  const ymTests = [X, { id: X, paper: X, startedAt: X, finishedAt: X, mode: X, secondsUsed: X, autoSubmitted: X, qids: X, answers: X, marks: X, flagsCount: X, score: X, [X]: X },
    { ...ymOk, id: "mk-abcdef-654321", paper: X }, { ...ymOk, id: X }, ymOk,
    { ...ymOk, id: "mk-abcdef-777777", finishedAt: "2026-12-27T00:30:00.000Z", paper: "B2", secondsUsed: X, autoSubmitted: X, qids: q15(X), answers: q15(X), marks: q15(X), flagsCount: X, score: X, [X]: X }];
  cloud["evil/courses/y10"] = { abilityTests: ab10Tests, mockTests: ymTests, extOn: X, progress: { [X]: X } };
  cloud["evil/courses/s3"] = { mockTests: [X, { id: X, startedAt: X, finishedAt: X, mode: X, secondsUsed: X, autoSubmitted: X, qids: X, answers: X, flagsCount: X, score: X, relaxed: X, [X]: X },
    { ...mkOk, id: "mk-abcdef-654321", mode: X }, { ...mkOk, id: X }, mkOk,
    { ...mkOk, id: "mk-abcdef-777777", finishedAt: "2026-12-15T00:30:00.000Z", secondsUsed: X, autoSubmitted: X, qids: q35(X), answers: q35(X), flagsCount: X, score: X, relaxed: [X], [X]: X }],
    progress: { [X]: X }, abilityTests: X };
  await authCb({ uid: "p1", displayName: "Test Parent", email: "parent.one@example.com", emailVerified: true }); await tick();
  // nothing from the student's document may be rendered before the parent accepts, except the escaped name
  const before = [els.parentInvite, els.meView, els.parentView].map(e => e ? e.innerHTML : "").join("");
  ok(injected(before) === 0, `before accepting: 0 injected elements (got ${injected(before)})`);
  if (app.acceptStudent) {
    ok(els.parentInvite && els.parentInvite.innerHTML.includes("A student named <b>" + X.slice(0, 60).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;")),
      "the invite shows the student's name escaped (cut to 60 characters)");
    ok(!/history|goal|Best|mistake|Disputed/i.test(els.parentInvite.innerHTML) && els.navParent.hidden === true, "the invite shows only the name; no Parent view before accepting");
    await app.acceptStudent(0); await tick();
  }
  ok(app.parentStudents.length === 1 && els.navParent.hidden === false, "after accepting, the Parent view is offered");
  await app.openParent(); await tick();
  const html = els.parentView.innerHTML;
  ok(html.length > 1000 && /id="phSummary"/.test(html), "the Parent view rendered");
  ok(injected(html) === 0, `Parent view: 0 injected elements (got ${injected(html)})`);
  for (const id of ["phSummary", "phHistory", "phChapters", "phMistakes", "phDisputes", "phAbility"]) {
    const part = html.split('id="' + id + '"')[1] || "";
    ok(injected(part.split("</section>")[0]) === 0, `section ${id}: 0 injected elements`);
  }
  ok(!/NaN|undefined|\[object Object\]/.test(html), "no NaN, undefined or [object Object] shown");
  if (app.hasMock) {
    await tick(); app.pickParentCourse("s3"); await tick();
    const sh = els.parentView.innerHTML, mk = (sh.split('id="phMock"')[1] || "").split("</section>")[0];
    ok(/id="phMock"/.test(sh) && injected(sh) === 0, `Years 5–6: Parent view with OC mock tests: 0 injected elements (got ${injected(sh)})`);
    ok((mk.match(/<tr data-id=/g) || []).length === 2 && mk.indexOf("mk-abcdef-777777") < mk.indexOf("mk-abcdef-123456") && !mk.includes("X\"") && /20 \/ 35/.test(mk) && /0 \/ 35/.test(mk) && /40:00 \(time ran out\)/.test(mk) && /0:00/.test(mk),
      "OC mock tests: only the 2 valid attempts, newest first; payload values cleaned (score 0, time 0:00, not auto-submitted) and never shown");
    ok(!/NaN|undefined|\[object Object\]/.test(mk), "OC mock tests: no NaN, undefined or [object Object] shown");
    app.pickParentCourse("y9");
  } else ok(true, "this page has no OC mock tests (main before Phase 4a)");
  const ab = (html.split('id="phAbility"')[1] || "").split("</section>")[0];
  ok(/Latest complete test: done 4 Dec 2026/.test(ab) && (ab.match(/<tr data-ch=/g) || []).length === 18 && (ab.match(/<li data-ch=/g) || []).length === 18,
    "Ability tests: the valid test is shown (date, 18 ratings, 18-chapter plan); bad tests and parts are dropped");
  ok(/A test is in progress: Part 1 done 6 Dec 2026\./.test(ab), "Ability tests: the test in progress keeps only its valid part");
  ok((ab.match(/Review Year 8 Ch 5 in the textbook \(geometry\)/g) || []).length > 0 && !/Review Year 8 [^<]*X/.test(ab), "Ability tests: a Year 8 pointer only from a valid skill (payload skills dropped)");
  ok(!ab.includes("Time ran out"), "Ability tests: a payload 'unanswered' count is read as 0");
  ok(/<tr data-ch="19">[^]*?Not finished \(time ran out\)/.test(ab) && /<li data-ch="19" data-rating="Not finished">(?:(?!<\/li>)[^])*Check this chapter(?:(?!<\/li>)[^])*<\/li>/.test(ab) && !/<li data-ch="19"(?:(?!<\/li>)[^])*Year 8/.test(ab),
    "Ability tests: a cleaned Not finished chapter shows 'Not finished (time ran out)' and 'Check this chapter', with no Year 8 pointer (payload skill dropped)");
  const abl = app.parentStats(app.parentStudents[0].data, T).ability;
  const bad = abl.find(t => t.id === "2026-11-01T00:00:00.000Z");
  ok(bad && !Object.keys(bad.parts).length, "Ability tests: a stored rating that is not one of the 5 (payload), or that disagrees with right/wrong, drops its part");
  ok(abl.length === 3 && abl.every(t => /^\d{4}-\d\d-\d\dT/.test(t.id) && t.seen.every(s => /^T\d+-[0-9a-z]{7}$/.test(s)) && Object.values(t.parts).every(p => typeof p.un === "number" && Object.values(p.res).every(r => typeof r.bOk === "boolean" && typeof r.nOk === "boolean" && /^T\d+-[0-9a-z]{7}$/.test(r.b + '') && Object.keys(r).every(k => ['b', 'bOk', 'n', 'nOk', 'r', 'sk'].includes(k)) && ['Strong', 'Secure', 'Developing', 'Weak', 'Not finished'].includes(r.r)))),
    "Ability tests: after cleaning only known fields and the 5 ratings remain (the payload test has no parts left)");
  // sanitised numbers: every count, goal and score is a finite non-negative number
  const st = app.parentStats(app.parentStudents[0].data, T);
  const nums = [st.done, st.today, st.goal, st.cur, st.best, st.book, ...st.days.flatMap(d => [d.n, d.goal]), ...st.top.map(m => m.wrong)];
  ok(nums.every(n => typeof n === "number" && Number.isFinite(n) && n >= 0), "every count, goal and streak is a finite non-negative number");
  const sc = Object.values(st.scores);
  ok(sc.every(s => typeof s === "number" ? Number.isFinite(s) && s >= 0 : ["best", "of", "legacy"].every(k => s[k] === undefined || (typeof s[k] === "number" && Number.isFinite(s[k]) && s[k] >= 0))), "every score is a finite non-negative number");
  ok(st.days.every(d => /^\d{4}-\d\d-\d\d$/.test(d.day)) && (st.last === "" || /^\d{4}-\d\d-\d\d$/.test(st.last)), "dates are YYYY-MM-DD (bad keys and values ignored)");
  ok(st.disputes.every(d => d && typeof d === "object" && typeof d.q === "string" && typeof d.given === "string"), "disputes: only objects with string fields kept");
  // a refresh re-reads the document: still safe
  await app.refreshStudent(); await tick();
  ok(injected(els.parentView.innerHTML) === 0, "after Refresh: 0 injected elements");
  // the parent's own Me panel
  app.renderMe(); ok(injected(els.meView.innerHTML) === 0, `parent's Me panel: 0 injected elements`);
  ok(writes.every(w => w.id === "p1" || w.id.startsWith("p1/")), "no write to the student's document");
  console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
})().catch(e => { console.log("FAIL crashed: " + (e.stack || e)); console.log("RESULT " + P + "/" + (P + F + 1)); process.exit(1); });
