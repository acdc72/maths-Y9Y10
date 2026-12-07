// Parent view security: a student's document is untrusted. A (made-up) student puts an HTML payload in EVERY field of
// their own document and links a parent's email; the parent's views must render 0 injected elements.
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
const document = { getElementById: el, querySelector: () => mk("q"), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), execCommand: () => true };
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

const app = new Function("document", "localStorage", "firebase", "alert", "navigator", code + `;return{openParent,renderParent,renderMe,refreshStudent,parentStats,sydneyDate,dayShift,QBYID,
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
    disputes: [{ qid: X, ch: X, q: X, given: X, stored: X, alts: [X], at: X, day: X }, X, { ch: 1, q: X, given: X, stored: X, at: X }]
  };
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
  for (const id of ["phSummary", "phHistory", "phChapters", "phMistakes", "phDisputes"]) {
    const part = html.split('id="' + id + '"')[1] || "";
    ok(injected(part.split("</section>")[0]) === 0, `section ${id}: 0 injected elements`);
  }
  ok(!/NaN|undefined|\[object Object\]/.test(html), "no NaN, undefined or [object Object] shown");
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
  ok(writes.every(w => w.id === "p1"), "no write to the student's document");
  console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
})().catch(e => { console.log("FAIL crashed: " + (e.stack || e)); console.log("RESULT " + P + "/" + (P + F + 1)); process.exit(1); });
