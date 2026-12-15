// Course layer migration (docs/courses-design.md 2.2 and 2.9) against the Firebase emulator, with the real rules:
// the app's own sign-in code (from index.html) runs with the emulator's Firestore as fbDb. Then deliberate faults:
// the same checks must fail when the app code is changed (4) to delete a legacy field, (5) to let a mastered mistake
// come back, (6) to drop the local data in the sign-in merge, (9) to write a daily field to a course document; and the
// sign-in must fail when (11) the guard against a cloud write before a successful sync is removed; and the
// rules checks must fail when the rules are changed (7) to let a parent write, (8) to let a parent read users/{uid}/extra.
// Run through ../rules_emulator.py migration.test.js <index.html>. All names and emails here are made up.
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');
const { initializeTestEnvironment } = require('@firebase/rules-unit-testing');
const { doc, getDoc, setDoc } = require('firebase/firestore');

const ROOT = path.join(__dirname, '..', '..');
const HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, 'index.html'), 'utf8');
const CODE = [...HTML.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const RULES_PATH = path.join(ROOT, 'firestore.rules'), RULES = fs.readFileSync(RULES_PATH, 'utf8');
const FIXTURE = fs.readFileSync(path.join(ROOT, 'tests', 'fixtures', 'fx-course.js'), 'utf8');
const [host, port] = (process.env.FIRESTORE_EMULATOR_HOST || '127.0.0.1:8085').split(':');
const PARENT = 'parent.one@example.com';
const COURSE_FIELDS = ['progress', 'scores', 'disputes', 'mistakes', 'mastered', 'disputesRemoved', 'resetAt', 'abilityTests'];
// a course document may also hold mockTests (Phase 4a: the OC mock tests, a course field never in Year 9's legacy copy)
const DOC_FIELDS = [...COURSE_FIELDS, 'mockTests'];
const DAILY_FIELDS = ['history', 'goalByDay', 'dailyGoal', 'goalSetAt', 'goalFrom'];

let P = 0, F = 0;
const ok = (c, m) => { c ? P++ : F++; console.log((c ? 'PASS ' : 'FAIL ') + m); };
if (!/const COURSES=/.test(CODE)) {  // --live tests main, which has no course layer yet
  ok(true, 'this index.html has no course layer yet (main before Phase 0b): nothing to migrate');
  console.log('RESULT 1/1'); process.exit(0);
}
const same = (a, b) => JSON.stringify(sortKeys(a)) === JSON.stringify(sortKeys(b));
function sortKeys(v) { return Array.isArray(v) ? v.map(sortKeys) : v && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map(k => [k, sortKeys(v[k])])) : v; }
const pick = (o, fs) => Object.fromEntries(fs.filter(f => o && o[f] !== undefined).map(f => [f, o[f]]));
const noStamp = d => { const o = { ...(d || {}) }; delete o.updatedAt; return o; };

// a page with no DOM work to do (the same stubs as signin-sync.test.js)
function page() {
  const els = {}; const el = id => els[id] || (els[id] = { id, style: {}, textContent: '', innerHTML: '', classList: { toggle() {}, add() {}, remove() {} }, append(...k) { this.kids = k; }, set className(v) {}, appendChild() {}, querySelectorAll: () => [] });
  return { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [], createElement: t => ({ tag: t, style: {}, append(...k) { this.kids = k; }, classList: { add() {} }, appendChild() {}, set innerHTML(v) {}, set className(v) {} }), head: { appendChild() {} } };
}
globalThis.window = { scrollTo() {} };
const quiet = { log() {}, warn() {}, error() {}, info() {} };

(async () => {
  const env = await initializeTestEnvironment({ projectId: 'demo-maths-rules', firestore: { rules: RULES, host, port: +port } });
  const admin = f => env.withSecurityRulesDisabled(c => f(c.firestore()));
  const read = async p => { let v = null; await admin(async db => { const s = await getDoc(doc(db, p)); v = s.exists() ? s.data() : null; }); return v; };  // withSecurityRulesDisabled returns nothing
  const seed = (p, d) => admin(db => setDoc(doc(db, p), d));

  // One sign-in of the app (code) for uid on a device whose localStorage is store. failBatch: the batch also carries a
  // write the rules deny, so the whole batch fails (a real failed batch: nothing in it is written).
  async function signIn(code, uid, store, opt = {}) {
    const db = env.authenticatedContext(uid).firestore();
    // opt.net.offline: every read throws (as offline); writes still reach the emulator (as the SDK's queued writes would)
    const net = opt.net || { offline: false }, real = new WeakMap(), bind = (t, k) => { const v = t[k]; return typeof v === 'function' ? v.bind(t) : v; };
    const wrapRef = r => { const p = new Proxy(r, { get(t, k) {
      if (k === 'get') return (...a) => net.offline ? Promise.reject(new Error('Failed to get document because the client is offline.')) : t.get(...a);
      if (k === 'collection') return (...a) => wrapCol(t.collection(...a));
      return bind(t, k); } }); real.set(p, r); return p; };
    const wrapCol = c => new Proxy(c, { get(t, k) { return k === 'doc' ? (...a) => wrapRef(t.doc(...a)) : bind(t, k); } });
    const fsx = new Proxy(db, { get(t, k) {
      if (k === 'collection') return (...a) => wrapCol(t.collection(...a));
      if (k === 'batch') return () => { const b = t.batch(); if (opt.failBatch) b.set(t.collection('other').doc('denied'), { a: 1 });
        return { set(r, d, o) { o ? b.set(real.get(r) || r, d, o) : b.set(real.get(r) || r, d); return this; }, commit: () => b.commit() }; };
      return bind(t, k); } });
    let authCb;
    const firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb; }, signOut() {} }), { GoogleAuthProvider: function () {} }), firestore: () => fsx };
    const ls = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
    const app = new Function('document', 'localStorage', 'firebase', 'alert', 'navigator', 'console', 'setTimeout', code +
      ';return{get lastCloudWrite(){return lastCloudWrite},retrySync:typeof retrySync!==\'undefined\'?retrySync:null,get progress(){return progress},get mistakes(){return mistakes},get history(){return history},COURSES,registerCourseContent,switchCourse,markChapterDone,saveProgress,setCh:c=>{currentChapter=c},setScores:s=>{scores=s}};')(
      page(), ls, firebase, () => {}, {}, quiet, (f, t) => 0);
    if (opt.fixture) { app.COURSES.push({ id: 'fx', title: 'Fixture Course', navTitle: 'Fixture', short: 'Fixture', ready: true, file: 'tests/fixtures/fx-course.js', version: 'test', unitWord: 'units' }); new Function('registerCourseContent', FIXTURE)(app.registerCourseContent); }
    await authCb({ uid, displayName: 'Test Student A' });
    const wrote = await app.lastCloudWrite;
    return { app, wrote };
  }
  const merged = (store, uid) => !!(JSON.parse(store.y9mergedAt || '{}') || {})[uid];

  // ---- the checks (run on the real app code, then on each faulty copy); returns the names of failed checks
  async function scenarios(code, tag) {
    const failed = [];
    const chk = (c, m) => { if (!c) failed.push(m); if (!tag) ok(c, m); };
    await env.clearFirestore();
    const T1 = '2026-11-02T01:00:00.000Z', T2 = '2026-11-05T01:00:00.000Z';
    const legacy = {
      displayName: 'Test Student A', parentEmails: [PARENT], oldAppNote: 'kept',
      progress: { 1: true, 2: true }, scores: { 1: { v: 2, best: 14, of: 15, at: T1 } },
      mistakes: { '1-aaaaaaa': { ch: 1, wrong: 2, added: '2026-11-01', at: T1, lastWrong: '2026-11-02', correctDays: [] } },
      mastered: {}, disputes: [], disputesRemoved: {}, resetAt: '', abilityTests: [],
      history: { '2026-11-01': 5 }, goalByDay: { '2026-11-01': 10 }, dailyGoal: 10, goalSetAt: '', goalFrom: '' };

    // (a) legacy-only account, new device
    await seed('users/m1', legacy);
    const st1 = {}; const r1 = await signIn(code, 'm1', st1);
    let acct = await read('users/m1'), y9 = await read('users/m1/courses/y9');
    chk(r1.wrote && !!y9, 'legacy-only: the sign-in batch wrote users/{uid}/courses/y9');
    chk(y9 && same(pick(y9, COURSE_FIELDS), pick(legacy, COURSE_FIELDS)), 'legacy-only: courses/y9 equals the legacy course fields');
    chk(y9 && Object.keys(y9).every(k => DOC_FIELDS.includes(k) || k === 'schema' || k === 'updatedAt'), 'course document holds only the course fields + schema + updatedAt (no daily field)');
    chk(y9 && y9.schema === 1 && typeof y9.updatedAt === 'string', 'course document has schema 1 and updatedAt');
    chk(acct && Object.keys(legacy).every(k => k in acct), 'legacy-only: no field of the account document deleted');
    chk(acct && same(pick(acct, Object.keys(legacy)), legacy), 'legacy-only: the legacy fields are unchanged');
    chk(acct && same(acct.courseIds, ['y9']) && acct.lastCourse === 'y9', 'account document: courseIds [y9], lastCourse y9');
    chk(merged(st1, 'm1'), 'legacy-only: y9mergedAt set after the batch succeeded');

    // (b) run twice (same device, then another device): nothing changes
    const y9a = await read('users/m1/courses/y9'), acctA = await read('users/m1');
    await signIn(code, 'm1', st1);
    chk(same(noStamp(await read('users/m1/courses/y9')), noStamp(y9a)) && same(await read('users/m1'), acctA), 'second sign-in (same device): no change (idempotent)');
    await signIn(code, 'm1', {});
    chk(same(noStamp(await read('users/m1/courses/y9')), noStamp(y9a)) && same(await read('users/m1'), acctA), 'third sign-in (another device): no change');

    // (c) an old app writes the legacy fields after the migration: picked up at the next sign-in
    await admin(db => setDoc(doc(db, 'users/m1'), { progress: { 1: true, 2: true, 5: true }, scores: { 1: { v: 2, best: 14, of: 15, at: T1 }, 5: { v: 2, best: 12, of: 15, at: T2 } } }, { mergeFields: ['progress', 'scores'] }));
    await signIn(code, 'm1', st1);
    y9 = await read('users/m1/courses/y9');
    chk(y9 && y9.progress[5] === true && y9.scores[5] && y9.scores[5].best === 12, 'old-app write after migration: picked up into courses/y9 at the next sign-in');

    // (d) legacy and courses/y9 differ: the merge, in both places
    await seed('users/m3', { ...legacy, progress: { 1: true }, scores: { 1: { v: 2, best: 9, of: 15, at: T1 } } });
    await seed('users/m3/courses/y9', { progress: { 2: true }, scores: { 1: { v: 2, best: 13, of: 15, at: T2 } }, schema: 1 });
    await signIn(code, 'm3', {});
    y9 = await read('users/m3/courses/y9'); acct = await read('users/m3');
    chk(y9 && y9.progress[1] && y9.progress[2] && y9.scores[1].best === 13, 'legacy + courses/y9 differ: courses/y9 is the merge');
    chk(acct && acct.progress[1] && acct.progress[2] && acct.scores[1].best === 13, 'legacy + courses/y9 differ: the legacy copy is the merge too (dual write)');

    // (e) tombstones: a mastered mistake and a removed dispute are not brought back, also after a second migration
    const X = '1-bbbbbbb';
    await seed('users/m4', { ...legacy, mistakes: { [X]: { ch: 1, wrong: 1, added: '2026-11-01', at: T1, lastWrong: '2026-11-01', correctDays: [] } },
      disputes: [{ qid: X, day: '2026-11-01', at: T1, ch: 1, answer: '3', expected: '4' }] });
    await seed('users/m4/courses/y9', { mastered: { [X]: T2 }, disputesRemoved: { [X + '|2026-11-01']: T2 }, schema: 1 });
    const st4 = {}; await signIn(code, 'm4', st4);
    const gone = async () => { const a = await read('users/m4'), c = await read('users/m4/courses/y9');
      return !!a && !!c && !(X in (a.mistakes || {})) && !(X in (c.mistakes || {})) && !(a.disputes || []).length && !(c.disputes || []).length && c.mastered[X] === T2; };
    chk(await gone(), 'tombstones: the mastered mistake and the removed dispute are not brought back');
    await signIn(code, 'm4', st4); await signIn(code, 'm4', {});
    chk(await gone(), 'tombstones: still gone after a second (and third) migration');

    // (f) signed-out local data + legacy cloud: the union, in the app and in both cloud places
    await seed('users/m6', legacy);
    const st6 = { y9progress: JSON.stringify({ 3: true }), y9history: JSON.stringify({ '2026-11-03': 4 }), y9localUpdatedAt: String(Date.now()) };
    const r6 = await signIn(code, 'm6', st6);
    y9 = await read('users/m6/courses/y9'); acct = await read('users/m6');
    chk(y9 && y9.progress[1] && y9.progress[3], 'local + legacy: courses/y9 has the local and the cloud progress');
    chk(acct && acct.progress[1] && acct.progress[3] && acct.history['2026-11-01'] === 5 && acct.history['2026-11-03'] === 4, 'local + legacy: the account document has both (progress, daily history)');
    chk(r6.app.progress[1] && r6.app.progress[3] && r6.app.history['2026-11-03'] === 4, 'local + legacy: the app shows the union');
    chk(merged(st6, 'm6'), 'local + legacy: y9mergedAt set');

    // (g) failed batch: nothing written, y9mergedAt not set; the next sign-in recovers
    await seed('users/m7', legacy);
    const st7 = { y9progress: JSON.stringify({ 4: true }), y9localUpdatedAt: String(Date.now()) };
    const r7 = await signIn(code, 'm7', st7, { failBatch: true });
    chk(r7.wrote === false, 'failed batch: the app sees the failure');
    chk(same(await read('users/m7'), legacy) && !(await read('users/m7/courses/y9')), 'failed batch: nothing written (account unchanged, no courses/y9)');
    chk(!merged(st7, 'm7'), 'failed batch: y9mergedAt not set');
    await signIn(code, 'm7', st7);
    y9 = await read('users/m7/courses/y9');
    chk(y9 && y9.progress[4] && y9.progress[1] && merged(st7, 'm7'), 'failed batch: the next sign-in merges the local data and sets y9mergedAt');

    // (h) another course (the test-only fixture): its own course document, never the account's legacy fields
    await seed('users/m8', legacy);
    const r8 = await signIn(code, 'm8', {}, { fixture: true });
    const switched = await r8.app.switchCourse('fx');
    r8.app.setCh({ id: 1 }); r8.app.setScores({ 0: true, 1: true, 2: true }); r8.app.markChapterDone(); await r8.app.lastCloudWrite; await new Promise(r => setTimeout(r, 300));
    const fx = await read('users/m8/courses/fx'); acct = await read('users/m8');
    chk(switched && fx && fx.progress[1] === true, 'another course: switching and finishing a unit writes users/{uid}/courses/fx');
    chk(fx && Object.keys(fx).every(k => DOC_FIELDS.includes(k) || k === 'schema' || k === 'updatedAt'), 'another course: its course document holds no daily field');
    chk(acct && same(pick(acct, COURSE_FIELDS), pick(legacy, COURSE_FIELDS)), 'another course: the account\'s Year 9 legacy fields are unchanged');
    chk(acct && same(acct.courseIds, ['y9', 'fx']) && acct.lastCourse === 'fx', 'another course: courseIds [y9, fx], lastCourse fx');
    chk(acct && DAILY_FIELDS.every(f => f in acct), 'another course: the daily fields stay on the account document');

    // (i) the sign-in read fails (offline): the student practises, nothing is written; then the read works (the retry the
    // "online" event runs): courses/y9 and the legacy fields = cloud + local, nothing lost (docs/courses-design.md 2.12)
    const y9legacy = { ...pick(legacy, COURSE_FIELDS), schema: 1 };
    await seed('users/m9', legacy); await seed('users/m9/courses/y9', y9legacy);
    const net = { offline: true }, st9 = {};
    const r9 = await signIn(code, 'm9', st9, { net });
    r9.app.setCh({ id: 3 }); r9.app.setScores({ 0: true, 1: true, 2: true }); r9.app.markChapterDone();
    r9.app.setCh({ id: 4 }); r9.app.setScores({ 0: true, 1: false }); r9.app.markChapterDone();
    await r9.app.lastCloudWrite; await new Promise(r => setTimeout(r, 300));
    chk(same(await read('users/m9'), legacy) && same(await read('users/m9/courses/y9'), y9legacy), 'offline at sign-in: the student practises, nothing is written (account and courses/y9 unchanged)');
    chk(JSON.parse(st9.y9progress || '{}')[3] === true && !!st9.y9localUpdatedAt, 'offline at sign-in: the answers are saved on this device');
    net.offline = false;
    const back = r9.app.retrySync ? await r9.app.retrySync() : false; const w9 = await r9.app.lastCloudWrite;
    y9 = await read('users/m9/courses/y9'); acct = await read('users/m9');
    const union = o => !!o && o.progress[1] && o.progress[2] && o.progress[3] && o.progress[4] && o.scores[1].best === 14 && o.scores[3] && o.scores[3].best === 3;
    chk(back && w9 && union(y9) && union(acct), 'back online: courses/y9 and the legacy fields = cloud + local (nothing lost)');
    chk(acct && same(pick(acct, ['displayName', 'parentEmails', 'oldAppNote', 'history', 'goalByDay', 'dailyGoal']), pick(legacy, ['displayName', 'parentEmails', 'oldAppNote', 'history', 'goalByDay', 'dailyGoal'])), 'back online: every other account field kept');
    chk(merged(st9, 'm9'), 'back online: y9mergedAt set after the batch succeeded');
    return failed;
  }

  const real = await scenarios(CODE, '');

  // ---- deliberate faults in the app code: each must make a named check fail
  const FAULTS = [
    ['(4) the migration deletes a legacy field (account write without mergeFields)', "b.set(userDoc(uid),a,{mergeFields:Object.keys(a)})", 'b.set(userDoc(uid),a)', 'legacy-only: no field of the account document deleted'],
    ['(5) a mastered mistake comes back (merge ignores mastered)', "for(const id of Object.keys(mistakes))if(mastered[id]&&mastered[id]>=(mistakes[id].at||''))delete mistakes[id];", '', 'tombstones: the mastered mistake and the removed dispute are not brought back'],
    ['(6) the local data is dropped in the sign-in merge', 'let m=pickF(f?mergeData(pickF(readLocal(c),COURSE_FIELDS),remote):mergeData(remote,{}),COURSE_FIELDS);', 'let m=pickF(mergeData(remote,{}),COURSE_FIELDS);', 'local + legacy: courses/y9 has the local and the cloud progress'],
    ['(10a) the display name written before the sign-in read (pending write races the read)', 'if(u){if(await loadCloudProgress(u.uid))storeDisplayName(u);}', 'if(u){storeDisplayName(u);await loadCloudProgress(u.uid);}', 'legacy-only: courses/y9 equals the legacy course fields'],
    ['(11) no guard: a save while not synced replaces the cloud copy (main\'s behaviour)', 'if(isSynced()){cloudSave(', 'if(fbUser&&fbDb){cloudSave(', 'back online: courses/y9 and the legacy fields = cloud + local (nothing lost)'],
    ['(9) a daily field written to a course document', 'b.set(courseDoc(uid,c),courseDocData(d));', 'b.set(courseDoc(uid,c),Object.assign(courseDocData(d),daily));', 'course document holds only the course fields + schema + updatedAt (no daily field)'],
  ];
  for (const [name, from, to, expect] of FAULTS) {
    const n = CODE.split(from).length - 1;
    if (n !== 1) { ok(false, `fault ${name}: the code to change was not found (${n})`); continue; }
    const failed = await scenarios(CODE.replace(from, () => to), name);
    ok(failed.includes(expect), `fault ${name}: caught ("${expect}" fails)`);
  }

  await env.cleanup();

  // ---- deliberate faults in the rules: rules.test.js with a changed copy must fail the named check
  const RFAULTS = [
    ['(7) the parent rule allows a write', 'match /users/{userId}/courses/{courseId} {\n      allow get, list:', 'match /users/{userId}/courses/{courseId} {\n      allow read, write:', 'FAIL courses: linked parent cannot write (set)'],
    ['(8) the parent rule allows reading users/{uid}/extra', 'match /users/{userId}/courses/{courseId} {', 'match /users/{userId}/{sub}/{docId} {', 'FAIL linked parent cannot read below the student document'],
  ];
  for (const [name, from, to, expect] of RFAULTS) {
    const src = RULES.replace(/\r\n/g, '\n');
    if (src.split(from).length !== 2) { ok(false, `fault ${name}: the rule to change was not found`); continue; }
    const tmp = path.join(ROOT, 'tests', 'output', 'emulator', 'fault.rules');
    fs.mkdirSync(path.dirname(tmp), { recursive: true }); fs.writeFileSync(tmp, src.replace(from, to));
    const r = spawnSync(process.execPath, [path.join(__dirname, 'rules.test.js')], { env: { ...process.env, RULES_FILE: tmp }, encoding: 'utf8' });
    ok(r.status !== 0 && (r.stdout || '').split(/\r?\n/).some(l => l.startsWith(expect)), `fault ${name}: caught ("${expect.slice(5)}" fails)`);
  }
  console.log('RESULT ' + P + '/' + (P + F));
  process.exit(F ? 1 : 0);
})().catch(e => { console.log('FAIL crashed: ' + (e.stack || e)); console.log('RESULT ' + P + '/' + (P + F + 1)); process.exit(1); });
