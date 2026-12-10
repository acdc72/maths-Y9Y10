// No cloud write before a successful sync (docs/courses-design.md 2.12, "Synced state"), with mocked Firebase and DOM.
// The sign-in read fails (offline): the student practises, nothing is written to the cloud, the answers are saved on this
// device and the Me panel says "Not synced yet"; a save less than 30 s after the last try does not retry, one 30 s later
// does; then the read works (the window "online" event, or the page becoming visible): the course document and the
// legacy fields are cloud + local and nothing is lost. switchCourse: a failed sync of the new course keeps the current
// course open with "Could not load". Deliberate faults: (11) the guard removed, (12) switchCourse opens the course
// although its sync failed: each must make a named check fail. main had the bug of (11) (no guard at all).
// Usage: node sync-guard.test.js [path/to/index.html]   (default: ../index.html). All names here are made up.
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..");
const HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const CODE = [...HTML.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const FIXTURE = fs.readFileSync(path.join(__dirname, "fixtures", "fx-course.js"), "utf8");
const FX = { id: "fx", title: "Fixture Course", navTitle: "Fixture", short: "Fixture", ready: true, file: "tests/fixtures/fx-course.js", version: "test", unitWord: "units" };
const clone = x => JSON.parse(JSON.stringify(x));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/const COURSES=/.test(CODE)) { ok(true, "this index.html has no course layer yet (main before Phase 0b): nothing to check"); done(); }
const tick = (ms = 15) => new Promise(r => setTimeout(r, ms));
const COURSE_FIELDS = ["progress", "scores", "disputes", "mistakes", "mastered", "disputesRemoved", "resetAt", "abilityTests"];

// a fresh app: mocked DOM, localStorage, Firebase (net.offline: every get() throws), window/document events and a clock
function boot(code, { store = {}, cloud = {}, fixture = false } = {}) {
  const els = {}, net = { offline: false, reads: 0 }, on = { window: {}, document: {} }, clock = { t: Date.parse("2026-12-10T01:00:00.000Z") };
  const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, classList: { toggle() {}, add() {}, remove() {} }, append(...k) { this.kids = k; }, set className(v) {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, select() {} });
  const el = id => els[id] || (els[id] = mk(id));
  els.navParent = Object.assign(mk("navParent"), { hidden: true });
  const qsel = {}; let A;
  const head = { appendChild(s) { setTimeout(() => { if (String(s.src).split("?")[0] === FX.file) { new Function("registerCourseContent", FIXTURE)(A.registerCourseContent); s.onload && s.onload(); } else s.onerror && s.onerror(); }, 0); } };
  const document = { title: "", visibilityState: "visible", getElementById: el, querySelector: s => qsel[s] || (qsel[s] = mk(s)), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), head, execCommand: () => true,
    addEventListener: (e, f) => { on.document[e] = f; } };
  const window = { scrollTo() {}, addEventListener: (e, f) => { on.window[e] = f; } };
  const localStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
  const writes = []; let authCb;
  const docRef = id => ({ get: async () => { net.reads++; if (net.offline) throw new Error("Failed to get document because the client is offline."); return { exists: !!cloud[id], data: () => clone(cloud[id]) }; },
    set: async (d, o) => { writes.push({ id, keys: Object.keys(d) });
      cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : o && o.merge ? { ...(cloud[id] || {}), ...clone(d) } : clone(d); } });
  let firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb; }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: c => ({ doc: docRef, where: () => ({ get: async () => ({ docs: [] }) }) }) }) };
  firebase.firestore = require(path.join(__dirname, "fs-compat.js"))(firebase.firestore);
  class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(clock.t); } static now() { return clock.t; } }
  A = new Function("document", "localStorage", "firebase", "alert", "navigator", "window", "console", "Date", code + `;return{
    COURSES,registerCourseContent,switchCourse,renderMe,renderHome,markChapterDone,saveProgress,linkParent,setCh:c=>{currentChapter=c},setScores:s=>{scores=s},
    get ACTIVE(){return ACTIVE},get progress(){return progress},get history(){return history},get lastCloudWrite(){return lastCloudWrite}};`)(
    document, localStorage, firebase, () => {}, {}, window, { log() {}, warn() {}, error() {}, info() {} }, FakeDate);
  if (fixture) A.COURSES.push({ ...FX });
  return { A, els, store, cloud, writes, net, on, clock, document, signIn: u => authCb(u) };
}
const U = { uid: "u1", displayName: "Test Student A", email: "student.a@example.com" };
const T = "2026-12-01T01:00:00.000Z";
const LEGACY = { displayName: "Test Student A", parentEmails: ["parent.one@example.com"], progress: { 1: true, 2: true }, scores: { 1: { v: 2, best: 14, of: 15, at: T }, 2: { v: 2, best: 12, of: 15, at: T } },
  mistakes: {}, mastered: {}, disputes: [], disputesRemoved: {}, resetAt: "", abilityTests: [], history: { "2026-12-01": 9 }, goalByDay: { "2026-12-01": 10 }, dailyGoal: 10, goalSetAt: "", goalFrom: "" };
const answer = (b, ch, n) => { b.A.setCh({ id: ch }); b.A.setScores(Object.fromEntries([...Array(n)].map((_, i) => [i, true]))); b.A.markChapterDone(); };

// the main scenario; returns the names of the checks that failed (tag: quiet, for a faulty copy)
async function offlineThenOnline(code, tag) {
  const failed = []; const chk = (c, m) => { if (!c) failed.push(m); if (!tag) ok(c, m); };
  const b = boot(code, { cloud: { u1: clone(LEGACY), "u1/courses/y9": { ...pick(LEGACY, COURSE_FIELDS), schema: 1 } } });
  b.net.offline = true;
  await b.signIn(U); await tick();
  chk(b.net.reads > 0 && b.writes.length === 0, "the sign-in read fails: no cloud write (not even the display name)");
  b.A.renderMe(); chk(/Not synced yet\. Your answers are saved on this device and will be synced when you are back online\./.test(b.els.meView.innerHTML), "not synced: the Me panel shows the status line");
  // the student practises: chapter 3, then chapter 4 ten seconds later
  answer(b, 3, 12); await tick();
  const lsj = k => { try { return JSON.parse(b.store[k]) || {}; } catch (e) { return {}; } }, local = lsj("y9progress");
  chk(b.writes.length === 0, "not synced: a save writes nothing to the cloud");
  chk(local[3] === true && !!b.store.y9localUpdatedAt && !!b.store.y9scores, "not synced: the save goes to localStorage (y9progress, y9localUpdatedAt), as when signed out");
  const r0 = b.net.reads; b.clock.t += 10000; answer(b, 4, 10); await tick();
  chk(b.net.reads === r0 && b.writes.length === 0, "a save 10 s after the last try: no retry, no cloud write");
  b.clock.t += 31000; answer(b, 5, 9); await tick();
  chk(b.net.reads > r0 && b.writes.length === 0, "a save 30 s after the last try: the sync is retried (still offline: no cloud write)");
  chk(lsj("y9progress")[4] && lsj("y9progress")[5], "not synced: every answer is in localStorage");
  chk(b.cloud.u1.progress?.[1] && !b.cloud.u1.progress?.[3] && same(pick(b.cloud.u1, COURSE_FIELDS), pick(LEGACY, COURSE_FIELDS)), "while offline the cloud progress is untouched");
  // back online: the "online" event
  b.net.offline = false; b.clock.t += 5000;
  chk(typeof b.on.window.online === "function", "the app listens for the window \"online\" event");
  if (b.on.window.online) b.on.window.online();
  await tick(); const wrote = await b.A.lastCloudWrite; await tick();
  const y9 = b.cloud["u1/courses/y9"] || {}, acct = b.cloud.u1;
  const all = [1, 2, 3, 4, 5].every(k => y9.progress && y9.progress[k] && acct.progress[k]);
  chk(wrote === true && all, "online: courses/y9 and the legacy progress = cloud (1, 2) + local (3, 4, 5)");
  chk(y9.scores?.[1]?.best === 14 && y9.scores?.[3]?.best === 12 && acct.scores?.[2]?.best === 12 && acct.scores?.[5]?.best === 9, "online: scores from the cloud and from this device all kept");
  chk(acct.history && acct.history["2026-12-01"] === 9 && Object.keys(acct.history).length >= 1 && acct.dailyGoal === 10, "online: the daily fields kept");
  chk(acct.displayName === "Test Student A" && same(acct.parentEmails, LEGACY.parentEmails), "online: the display name and linked parents kept");
  chk(!!JSON.parse(b.store.y9mergedAt || "{}").u1, "online: y9mergedAt set after the batch succeeded");
  chk([1, 2, 3, 4, 5].every(k => b.A.progress[k]), "online: the app shows every chapter");
  b.A.renderMe(); chk(!/Not synced yet/.test(b.els.meView.innerHTML), "synced: no status line in the Me panel");
  const n = b.writes.length; answer(b, 6, 8); await tick(30);
  chk(b.writes.length > n && b.cloud["u1/courses/y9"]?.progress?.[6] && b.cloud["u1/courses/y9"]?.progress?.[1], "synced: the next save goes to the cloud and keeps everything");
  return failed;
}
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
function pick(o, f) { return Object.fromEntries(f.filter(k => o && o[k] !== undefined).map(k => [k, o[k]])); }

async function switchFails(code, tag) {
  const failed = []; const chk = (c, m) => { if (!c) failed.push(m); if (!tag) ok(c, m); };
  const b = boot(code, { cloud: { u1: clone(LEGACY) }, fixture: true, store: { courseCurrent: "y9" } });
  await b.signIn(U); await b.A.lastCloudWrite; await tick();
  b.A.renderHome(); b.net.offline = true;
  const r = await b.A.switchCourse("fx");
  chk(r === false && b.A.ACTIVE.id === "y9", "switchCourse: the new course's sync fails: the current course stays open");
  chk(/Could not load Fixture\. Check the connection and try again\./.test(b.els.courseMsg.textContent), "switchCourse: the \"Could not load\" message");
  chk(b.A.progress[1] && b.A.progress[2] && b.store.courseCurrent === "y9", "switchCourse: Year 9 progress shown as before; courseCurrent unchanged");
  chk(!b.cloud["u1/courses/fx"], "switchCourse: nothing written for the course that did not sync");
  b.net.offline = false; answer(b, 7, 9); await tick(30);
  chk(b.cloud.u1.progress?.[7] && b.cloud.u1.progress?.[1] && b.cloud["u1/courses/y9"]?.progress?.[7], "switchCourse failed: Year 9 (still synced) saves to the cloud as before");
  chk(await b.A.switchCourse("fx") === true && b.A.ACTIVE.id === "fx", "switchCourse: works once the read works");
  return failed;
}

(async () => {
  await offlineThenOnline(CODE, "");
  // the page becoming visible also retries
  let b = boot(CODE, { cloud: { u1: clone(LEGACY) } }); b.net.offline = true; await b.signIn(U); answer(b, 3, 12); await tick();
  b.net.offline = false; b.document.visibilityState = "visible";
  ok(typeof b.on.document.visibilitychange === "function", "the app listens for the page becoming visible");
  if (b.on.document.visibilitychange) b.on.document.visibilitychange();
  await tick(); await b.A.lastCloudWrite; await tick();
  ok(b.cloud["u1/courses/y9"] && b.cloud["u1/courses/y9"].progress[3] && b.cloud.u1.progress[1] && b.cloud.u1.progress[3], "page visible again: synced, cloud + local");
  // a hidden page does not retry
  b = boot(CODE, { cloud: { u1: clone(LEGACY) } }); b.net.offline = true; await b.signIn(U); const r0 = b.net.reads;
  b.document.visibilityState = "hidden"; b.on.document.visibilitychange && b.on.document.visibilitychange(); await tick();
  ok(b.net.reads === r0, "a hidden page does not retry");
  // linking a parent while not synced: refused (the linked parents are not loaded yet), nothing written
  b.els.parentEmailInput = { value: "parent.two@example.com" }; await b.A.linkParent();
  ok(b.writes.length === 0 && /Not synced yet/.test(b.els.parentMsg.textContent) && same(b.cloud.u1.parentEmails, LEGACY.parentEmails), "not synced: linking a parent is refused; the linked parents are kept");
  // signed out: unchanged (no status line, local saves)
  b = boot(CODE); b.A.renderMe(); answer(b, 2, 5);
  ok(!/Not synced yet/.test(b.els.meView.innerHTML) && JSON.parse(b.store.y9progress)[2] && b.writes.length === 0, "signed out: no status line; saves to localStorage as before");
  // a successful sign-in: the Me panel looks as before (no status line)
  b = boot(CODE, { cloud: { u1: clone(LEGACY) } }); await b.signIn(U); await b.A.lastCloudWrite; b.A.renderMe();
  ok(!/Not synced yet/.test(b.els.meView.innerHTML) && b.writes.some(w => w.id === "u1/courses/y9"), "a successful sign-in: synced, no status line, the sign-in batch written");

  await switchFails(CODE, "");

  // deliberate faults: each must make a named check fail
  const FAULTS = [
    ["(11) the guard removed (saveProgress calls cloudSave whenever signed in, as on main)", "if(isSynced()){cloudSave(", "if(fbUser&&fbDb){cloudSave(", offlineThenOnline, "online: courses/y9 and the legacy progress = cloud (1, 2) + local (3, 4, 5)"],
    ["(12) switchCourse opens the course although its sync failed", "if(!await syncCloud(fbUser.uid,daily?[c.id]:[...new Set(['y9',c.id])],!daily)){", "if(!await syncCloud(fbUser.uid,daily?[c.id]:[...new Set(['y9',c.id])],!daily)&&false){", switchFails, "switchCourse: the new course's sync fails: the current course stays open"],
  ];
  for (const [name, from, to, run, expect] of FAULTS) {
    const n = CODE.split(from).length - 1;
    if (n !== 1) { ok(false, `fault ${name}: the code to change was not found (${n})`); continue; }
    const failed = await run(CODE.replace(from, () => to), name);
    ok(failed.includes(expect), `fault ${name}: caught ("${expect}" fails)` + (failed.length ? "; also failing: " + failed.filter(f => f !== expect).length : ""));
    if (name.startsWith("(11)")) ok(failed.includes("while offline the cloud progress is untouched"), "fault (11): the cloud progress is overwritten by the signed-out state (chapters 1 and 2 lost)");
  }
  done();
})().catch(e => { console.log("FAIL crashed: " + (e.stack || e)); console.log("RESULT " + P + "/" + (P + F + 1)); process.exit(1); });
