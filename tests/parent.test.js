// Parent link (Me panel) and Parent view (read only) against a mocked Firebase.
// Usage: node parent.test.js [path/to/index.html]   (default: ../index.html)
// All names and emails are made up.
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const clone = x => JSON.parse(JSON.stringify(x));

// ---- mock DOM
const els = {};
const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, classList: { toggle() {}, add() {}, remove() {} }, append(...k) { this.kids = k }, set className(v) {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, select() {} });
const el = id => els[id] || (els[id] = mk(id));
els.navParent = Object.assign(mk("navParent"), { hidden: true });
globalThis.window = { scrollTo() {} };
const document = { getElementById: el, querySelector: () => mk("q"), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), execCommand: () => true };
const store = {}; const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v } };

// ---- mock Firebase with Firestore's set semantics (merge: top-level merge; mergeFields: those fields replaced whole)
const cloud = {}, writes = []; let authCb, denyQuery = false, queries = [];
const docRef = id => ({
  get: async () => ({ exists: !!cloud[id], data: () => clone(cloud[id]) }),
  set: async (d, o) => { writes.push({ id, keys: Object.keys(d), o: o || null });
    cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : o && o.merge ? { ...(cloud[id] || {}), ...clone(d) } : clone(d); }
});
const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb }, signOut() {} }), { GoogleAuthProvider: function () {} }),
  firestore: () => ({ collection: c => ({ doc: docRef, where: (f, op, v) => ({ get: async () => { queries.push([c, f, op, v]); if (denyQuery) throw Object.assign(new Error("Missing or insufficient permissions."), { code: "permission-denied" });
    return { docs: Object.entries(cloud).filter(([, d]) => op === "array-contains" && Array.isArray(d[f]) && d[f].includes(v)).map(([id, d]) => ({ id, data: () => clone(d) })) }; } }) }) }) };

firebase.firestore = require(require("path").join(__dirname, "fs-compat.js"))(firebase.firestore);  // course layer: sub-collections and batch()
const app = new Function("document", "localStorage", "firebase", "alert", "navigator", code + `;return{linkParent,unlinkParent,parentStats,renderParent,openParent,pickStudent,refreshStudent,disputesText,
  recordWrong,renderMe,sydneyDate,dayShift,QBYID,CHAPTERS,currentStreak,bestStreak,acceptStudent,declineStudent,hideStudent,showStudentAgain,
  get parentPending(){return parentPending},get parentDeclined(){return parentDeclined},
  get parentEmails(){return parentEmails},get parentStudents(){return parentStudents},get progress(){return progress},get mistakes(){return mistakes}};`)(document, localStorage, firebase, () => {}, {});

let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const tick = () => new Promise(r => setTimeout(r, 15));
const msg = () => el("parentMsg").textContent;

(async () => {
  // ---------- signed out
  await authCb(null); await tick();
  app.renderMe(); ok(/Sign in with Google to link a parent/.test(els.meView.innerHTML) && !/parentEmailInput/.test(els.meView.innerHTML), "signed out: Me panel asks to sign in, no email box");
  el("parentEmailInput").value = "parent.one@example.com"; await app.linkParent();
  ok(/Sign in/.test(msg()) && writes.length === 0, "signed out: linking is refused, nothing written");

  // ---------- student signs in; the cloud doc already lists one parent; local (signed-out) progress exists
  store.y9progress = JSON.stringify({ 2: true }); store.y9localUpdatedAt = String(Date.now());
  cloud.s1 = { progress: { 1: true }, history: {}, parentEmails: ["parent.one@example.com"] };
  await authCb({ uid: "s1", displayName: "Test Student A", email: "Student.A@example.com", emailVerified: true }); await tick();
  ok(cloud.s1.displayName === "Test Student A", "sign-in stores the display name in users/{uid}");
  ok(cloud.s1.progress[1] && cloud.s1.progress[2], "sign-in merge: local and cloud progress merged");
  ok(JSON.stringify(cloud.s1.parentEmails) === '["parent.one@example.com"]' && JSON.stringify(app.parentEmails) === '["parent.one@example.com"]', "sign-in merge keeps parentEmails (cloud and in the app)");
  ok(writes.filter(w => w.id === "s1" && !w.o).length === 0 && writes.some(w => w.id === "s1" && w.o && w.o.mergeFields && !w.o.mergeFields.includes("parentEmails")), "progress saves use mergeFields without parentEmails (they never overwrite the parent list)");
  app.renderMe(); ok(/parent\.one@example\.com/.test(els.meView.innerHTML) && /parentEmailInput/.test(els.meView.innerHTML) && (els.meView.innerHTML.match(/unlinkParent\(/g) || []).length === 1, "Me panel: linked parent listed with Remove, email box shown");

  // ---------- link: checks, lower-case, at most 2
  const w0 = writes.length;
  for (const [v, re, what] of [["not-an-email", /full email/, "an invalid email"], ["student.a@EXAMPLE.com", /own email/, "the student's own email"], [" PARENT.ONE@example.com ", /already linked/, "a linked email in other case"]]) {
    el("parentEmailInput").value = v; await app.linkParent(); ok(re.test(msg()) && writes.length === w0, "link refuses " + what);
  }
  el("parentEmailInput").value = "  Parent.Two@Example.COM "; await app.linkParent();
  ok(JSON.stringify(cloud.s1.parentEmails) === '["parent.one@example.com","parent.two@example.com"]', "link stores the email trimmed and lower-case");
  ok(writes[writes.length - 1].o && writes[writes.length - 1].o.merge && writes[writes.length - 1].keys.join() === "parentEmails", "link writes only parentEmails (merge)");
  ok(!/parentEmailInput/.test(els.meView.innerHTML) && /the most allowed/.test(els.meView.innerHTML) && (els.meView.innerHTML.match(/unlinkParent\(/g) || []).length === 2, "with 2 parents the email box is hidden");
  el("parentEmailInput").value = "parent.three@example.com"; await app.linkParent();
  ok(/up to 2/.test(msg()) && cloud.s1.parentEmails.length === 2, "a third parent is refused");
  // ordinary progress saves keep the list and the name
  app.recordWrong([...app.QBYID.values()][0]); await tick();
  ok(cloud.s1.parentEmails.length === 2 && cloud.s1.displayName === "Test Student A" && Object.keys(cloud.s1.mistakes).length === 1, "a progress save keeps parentEmails and displayName");

  // ---------- unlink
  await app.unlinkParent(0);
  ok(JSON.stringify(cloud.s1.parentEmails) === '["parent.two@example.com"]' && JSON.stringify(app.parentEmails) === '["parent.two@example.com"]', "Remove unlinks that parent (cloud and app)");
  ok(/parentEmailInput/.test(els.meView.innerHTML) && /Removed parent\.one@example\.com/.test(els.meView.innerHTML), "after Remove the email box is back, with a note");
  ok(els.navParent.hidden === true, "a student nobody linked sees no Parent view button");

  // ---------- sign out clears the list
  await authCb(null); await tick(); app.renderMe();
  ok(app.parentEmails.length === 0 && /Sign in with Google to link a parent/.test(els.meView.innerHTML), "sign-out clears the parent list from the app");

  // ---------- sample data for the parent view (made up). Today is fixed for parentStats.
  const T = "2026-12-07", d = n => app.dayShift(T, n), qs = [...app.QBYID.values()];
  const pick = []; for (const ch of app.CHAPTERS) { const q = qs.filter(q => q.ch === ch.id); pick.push(...q.slice(0, ch.id <= 3 ? 4 : 0)); }
  // 12 mistakes in Ch 1-3 (4 each); wrong counts 1..12
  const mist = {}; pick.slice(0, 12).forEach((q, i) => { mist[q.id] = { ch: q.ch, wrong: i + 1, added: "2026-11-01T00:00:00Z", at: d(-i) + "T01:00:00Z", lastWrong: d(-i), correctDays: [] }; });
  mist["no-such-question"] = { ch: 1, wrong: 99, at: "2026-12-07T00:00:00Z", correctDays: [] };
  const sample = {
    displayName: "Test Student B", parentEmails: ["parent.two@example.com"],
    progress: { 1: true, 2: true, 5: true, 99: true }, dailyGoal: 15,
    scores: { 1: { v: 2, best: 13, of: 15, at: d(-2) + "T03:00:00Z" }, 2: 11, 5: { v: 2, best: 9, of: 15, at: d(-40) + "T03:00:00Z", legacy: 7 } },
    // goal 10 on most days (frozen), 15 from today: met d-1..d-3, d-5..d-9 (5 days); d-4 not met; today 6 / 15
    history: { [T]: 6, [d(-1)]: 12, [d(-2)]: 10, [d(-3)]: 11, [d(-4)]: 4, [d(-5)]: 10, [d(-6)]: 10, [d(-7)]: 10, [d(-8)]: 10, [d(-9)]: 10, [d(-35)]: 20 },
    goalByDay: { [T]: 15, [d(-1)]: 10, [d(-2)]: 10, [d(-3)]: 10, [d(-4)]: 10, [d(-5)]: 10, [d(-6)]: 10, [d(-7)]: 10, [d(-8)]: 10, [d(-9)]: 10, [d(-35)]: 10 },
    mistakes: mist, mastered: {},
    disputes: [{ qid: pick[0].id, ch: pick[0].ch, q: "Made-up disputed question one", given: "x = 2", stored: "x = 3", alts: [], at: d(-3) + "T05:00:00Z", day: d(-3) },
               { qid: pick[1].id, ch: pick[1].ch, q: "Made-up disputed question two", given: "7", stored: "8", alts: ["8.0"], at: d(-1) + "T05:00:00Z", day: d(-1) }]
  };
  const st = app.parentStats(sample, T);
  ok(st.done === 3 && st.total === 18, `summary: chapters done 3 / 18 (unknown chapter ignored) — got ${st.done} / ${st.total}`);
  ok(st.today === 6 && st.goal === 15, `summary: today 6 / 15 — got ${st.today} / ${st.goal}`);
  ok(st.cur === 3, `summary: current streak 3 (today not met yet, so it ends yesterday) — got ${st.cur}`);
  ok(st.best === 5, `summary: best streak 5 — got ${st.best}`);
  ok(st.last === T, `summary: last active ${T} — got ${st.last}`);
  ok(st.days.length === 30 && st.days[0].day === d(-29) && st.days[29].day === T, "daily history: 30 days, oldest first, ending today");
  ok(st.days[29].n === 6 && !st.days[29].met && st.days[28].n === 12 && st.days[28].met && st.days[25].n === 4 && !st.days[25].met && st.days[20].goal === 10 && st.days[10].goal === 15 && !st.days.some(x => x.day === d(-35)), "daily history: counts, goals and met days right; older days left out");
  ok(st.book === 12 && st.perCh.map(x => x.ch.id + ":" + x.n).join() === "1:4,2:4,3:4", "mistakes: 12 in the book (unknown ID ignored), 4 per chapter in Ch 1-3");
  ok(st.top.length === 10 && st.top[0].wrong === 12 && st.top[9].wrong === 3 && st.top.every((x, i) => i === 0 || st.top[i - 1].wrong >= x.wrong), "mistakes: 10 most missed, most wrong first");
  ok(st.disputes.length === 2, "disputes: 2");
  ok(app.parentStats({}, T).done === 0 && app.parentStats({}, T).cur === 0 && app.parentStats({}, T).last === "" && app.parentStats({}, T).goal === 10, "an empty document shows zeros and the default goal 10");

  // ---------- parent signs in (verified email, capitals): finds the students who linked that email
  cloud.s2 = sample; cloud.s3 = { displayName: "Test Student C", parentEmails: ["someone.else@example.com"] };
  const before = JSON.stringify({ s1: cloud.s1, s2: cloud.s2, s3: cloud.s3 }); queries = []; const w1 = writes.length;
  await authCb({ uid: "p2", displayName: "Test Parent", email: "Parent.Two@Example.com", emailVerified: true }); await tick();
  ok(queries.length === 1 && queries[0].join() === "users,parentEmails,array-contains,parent.two@example.com", "parent: one query, where(parentEmails array-contains own email, lower-case)");
  // ---------- each new student must be accepted once
  ok(app.parentStudents.length === 0 && els.navParent.hidden === true, "parent: no student shown before the parent accepts, no Parent view button");
  ok(app.parentPending.map(s => s.uid).join() === "s1,s2" && /A student named <b>Test Student A<\/b> linked your account\. Show their progress\?/.test(els.parentInvite.innerHTML) && els.parentInvite.hidden === false,
    "parent: a prompt for the first new student (by name), with Yes / No");
  ok(app.parentPending.every(p => Object.keys(p).join() === "uid,name"), "for a student not accepted only the uid and the cleaned name are kept");
  ok(!/Test Student B|Made-up|history|Best/.test(els.parentInvite.innerHTML), "the prompt shows nothing else from the documents");
  await app.declineStudent(0); await tick();
  ok(JSON.stringify(cloud.p2.parentDeclined) === '["s1"]' && JSON.stringify(cloud.p2.parentAccepted) === "[]", "No: the student's uid is saved as declined in the parent's own document");
  ok(app.parentStudents.length === 0 && app.parentDeclined.map(s => s.uid).join() === "s1" && /Test Student B/.test(els.parentInvite.innerHTML), "after No: that student stays hidden; the next prompt is for the second student");
  await app.acceptStudent(0); await tick();
  ok(JSON.stringify(cloud.p2.parentAccepted) === '["s2"]' && JSON.stringify(cloud.p2.parentDeclined) === '["s1"]', "Yes: the uid is saved as accepted in the parent's own document");
  ok(app.parentStudents.map(s => s.uid).join() === "s2" && els.navParent.hidden === false && els.parentInvite.hidden === true && app.parentPending.length === 0, "after Yes: only the accepted student is in the Parent view, no more prompts");
  // signing in again remembers the choices: no prompt
  await authCb(null); await tick(); ok(els.parentInvite.hidden === true && app.parentStudents.length === 0, "sign-out clears the students and the prompt");
  await authCb({ uid: "p2", displayName: "Test Parent", email: "Parent.Two@Example.com", emailVerified: true }); await tick();
  ok(app.parentStudents.map(s => s.uid).join() === "s2" && app.parentPending.length === 0 && els.parentInvite.hidden === true, "next sign-in: the choices are kept, no prompt");
  // undo in the parent's Me panel
  app.renderMe(); const me = els.meView.innerHTML;
  ok(/id="parentChoiceBox"/.test(me) && /Test Student B <small>shown<\/small>/.test(me) && /Test Student A <small>hidden<\/small>/.test(me) && /showStudentAgain\(0\)/.test(me) && /hideStudent\(0\)/.test(me), "parent's Me panel lists the students shown and hidden, with Hide and Show");
  await app.showStudentAgain(0); await tick();
  ok(app.parentStudents.map(s => s.uid).join() === "s1,s2" && JSON.stringify(cloud.p2.parentDeclined) === "[]" && JSON.stringify(cloud.p2.parentAccepted) === '["s2","s1"]', "undo: Show moves the declined student into the Parent view");
  await app.hideStudent(0); await tick();
  ok(app.parentStudents.map(s => s.uid).join() === "s2" && JSON.stringify(cloud.p2.parentDeclined) === '["s1"]', "Hide moves a shown student back to hidden");
  await app.showStudentAgain(0); await tick();
  ok(app.parentStudents.map(s => s.uid).join() === "s1,s2" && els.navParent.hidden === false, "parent: both linked students shown after Show, Parent view button shown");
  await app.openParent(); await tick();
  const html = els.parentView.innerHTML;
  ok(/Parent view: Test Student B/.test(html) && /pickStudent\(0\)/.test(html) && /pickStudent\(1\)/.test(html), "Parent view keeps the student shown before (B) after another is added, with a student chooser");
  app.pickStudent(1); await tick(); const h2 = els.parentView.innerHTML;
  ok(/Parent view: Test Student B/.test(h2), "choosing the second student shows their data");
  const today = app.sydneyDate(), live = app.parentStats(cloud.s2, today);
  ok(h2.includes('id="phDone">3 / 18<') && h2.includes('id="phToday">' + live.today + ' / ' + live.goal + '<'), "Parent view shows chapters done and today's count vs goal");
  ok((h2.match(/<rect class="ph-bar/g) || []).length === live.days.filter(x => x.n > 0).length && (h2.match(/class="ph-goal"/g) || []).length === 30, "daily history chart: a bar per active day and a goal mark for each of the 30 days");
  ok(/Best 13 \/ 15/.test(h2) && /ph-ch-score old">Old score 11/.test(h2) && /Best 9 \/ 15/.test(h2), "chapters: best v2 scores, old score greyed");
  ok(/Review mistakes \(12\)/.test(h2) && (h2.match(/<li data-q=/g) || []).length === 10, "mistakes: count and 10 most missed");
  ok(/Disputed answers \(2\)/.test(h2) && /Made-up disputed question two/.test(h2) && /copyParentDisputes/.test(h2) && !/removeDispute/.test(h2), "disputes listed with Copy all and no Remove");
  ok(/id="phAbility"/.test(h2) && /id="phExams"/.test(h2), "placeholders: Ability tests and Exams");
  const txt = app.disputesText(sample.disputes); ok(/Made-up disputed question one/.test(txt) && /Answer given: 7/.test(txt) && /also accepted: 8\.0/.test(txt), "Copy all text holds the student's disputes");
  app.refreshStudent(); await tick();
  const wp = writes.slice(w1);
  ok(JSON.stringify({ s1: cloud.s1, s2: cloud.s2, s3: cloud.s3 }) === before, "the parent view never changes a student's document");
  ok(wp.length > 0 && wp.every(w => w.id === "p2" || w.id.startsWith("p2/")), `after the parent signed in, every write went to the parent's own document (${wp.length} writes: ${[...new Set(wp.map(w => w.id))].join()})`);

  // ---------- unverified email, or the query denied (rules not deployed): no Parent view
  await authCb({ uid: "p3", displayName: "Test Parent", email: "parent.two@example.com", emailVerified: false }); await tick();
  ok(app.parentStudents.length === 0 && els.navParent.hidden === true, "unverified email: no query result used, no Parent view");
  denyQuery = true; await authCb({ uid: "p2", displayName: "Test Parent", email: "parent.two@example.com", emailVerified: true }); await tick();
  ok(app.parentStudents.length === 0 && els.navParent.hidden === true, "query denied (rules not deployed yet): no Parent view, no error");
  denyQuery = false; await authCb(null); await tick();
  ok(els.navParent.hidden === true, "sign-out hides the Parent view button");

  console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
})().catch(e => { console.log("FAIL crashed: " + (e.stack || e)); console.log("RESULT " + P + "/" + (P + F + 1)); process.exit(1); });
