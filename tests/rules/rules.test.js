// Firestore security rules (../../firestore.rules) against the Firebase emulator, with @firebase/rules-unit-testing.
// Run through ../rules_emulator.py (starts the emulator); it sets FIRESTORE_EMULATOR_HOST.
// All names and emails here are made up.
const fs = require('fs'), path = require('path');
const { initializeTestEnvironment, assertSucceeds, assertFails } = require('@firebase/rules-unit-testing');
const { doc, getDoc, setDoc, updateDoc, deleteDoc, collection, collectionGroup, query, where, getDocs, limit, writeBatch } = require('firebase/firestore');

const RULES = fs.readFileSync(process.env.RULES_FILE || path.join(__dirname, '..', '..', 'firestore.rules'), 'utf8');  // RULES_FILE: try other rules (mutation check)
const [host, port] = (process.env.FIRESTORE_EMULATOR_HOST || '127.0.0.1:8085').split(':');
const PARENT = 'parent.one@example.com', PARENT2 = 'parent.two@example.com', OTHER = 'someone.else@example.com';

let P = 0, F = 0;
const ok = (c, m) => { c ? P++ : F++; console.log((c ? 'PASS ' : 'FAIL ') + m); };
const pass = async (p, m) => { try { await assertSucceeds(p); ok(true, m); } catch (e) { ok(false, m + ' — ' + (e.message || e).split('\n')[0]); } };
const fail = async (p, m) => { try { await assertFails(p); ok(true, m); } catch (e) { ok(false, m + ' — expected PERMISSION_DENIED'); } };

(async () => {
  const env = await initializeTestEnvironment({ projectId: 'demo-maths-rules', firestore: { rules: RULES, host, port: +port } });
  await env.clearFirestore();
  // Sample students (made-up names). s1 linked to PARENT, s2 linked to PARENT and PARENT2, s3 linked to nobody.
  await env.withSecurityRulesDisabled(async c => {
    const db = c.firestore();
    await setDoc(doc(db, 'users/s1'), { displayName: 'Test Student A', parentEmails: [PARENT], history: { '2026-12-01': 5 } });
    await setDoc(doc(db, 'users/s2'), { displayName: 'Test Student B', parentEmails: [PARENT2, PARENT], history: {} });
    await setDoc(doc(db, 'users/s3'), { displayName: 'Test Student C', history: {} });
    await setDoc(doc(db, 'users/s1/extra/x'), { note: 'sub-document' });
    await setDoc(doc(db, 'other/thing'), { a: 1 });
    // Course documents (docs/courses-design.md 2.1): s1 and s2 have Year 9 ones, s1 a Stage 4 one; s3 (no parent) one; s9 has no user document.
    for (const [u, c] of [['s1', 'y9'], ['s1', 's4'], ['s2', 'y9'], ['s3', 'y9'], ['s9', 'y9']]) await setDoc(doc(db, `users/${u}/courses/${c}`), { progress: { 1: true }, schema: 1 });
  });
  const as = (uid, email, verified = true) => env.authenticatedContext(uid, email ? { email, email_verified: verified } : {}).firestore();
  const student = as('s1', 'student.a@example.com'), parent = as('p1', PARENT), parentUpper = as('p1', 'Parent.One@Example.COM');
  const unlinked = as('x1', OTHER), unverified = as('p1u', PARENT, false), noEmail = as('n1', null), anon = env.unauthenticatedContext().firestore();
  const byParent = (db, email) => query(collection(db, 'users'), where('parentEmails', 'array-contains', email));

  // Owner: read and write their own document (and below it), as before
  await pass(getDoc(doc(student, 'users/s1')), 'owner can read own users/{uid}');
  await pass(setDoc(doc(student, 'users/s1'), { displayName: 'Test Student A', parentEmails: [PARENT], history: { '2026-12-02': 3 } }), 'owner can write own users/{uid} (set)');
  await pass(updateDoc(doc(student, 'users/s1'), { parentEmails: [PARENT, PARENT2] }), 'owner can link a parent (update parentEmails)');
  await pass(updateDoc(doc(student, 'users/s1'), { parentEmails: [PARENT] }), 'owner can unlink a parent');
  await pass(getDoc(doc(student, 'users/s1/extra/x')), 'owner can read below own document');
  await pass(setDoc(doc(student, 'users/s1/extra/y'), { a: 1 }), 'owner can write below own document');
  await fail(getDoc(doc(student, 'users/s3')), 'owner cannot read another student');
  await fail(setDoc(doc(student, 'users/s3'), { a: 1 }), 'owner cannot write another student');

  // Linked parent: read only
  await pass(getDoc(doc(parent, 'users/s1')), 'linked parent can read the student document');
  await pass(getDoc(doc(parent, 'users/s2')), 'parent linked as the second email can read');
  {
    let ids = [];
    try { const snap = await assertSucceeds(getDocs(byParent(parent, PARENT))); ids = snap.docs.map(d => d.id).sort(); } catch (e) { }
    ok(ids.join() === 's1,s2', `linked parent query where(parentEmails array-contains own email) works and returns only linked students (${ids.join() || 'denied'})`);
  }
  await pass(getDocs(query(byParent(parent, PARENT), limit(1))), 'linked parent query with a limit works');
  await fail(setDoc(doc(parent, 'users/s1'), { history: {} }), 'linked parent cannot write (set)');
  await fail(setDoc(doc(parent, 'users/s1'), { history: {} }, { merge: true }), 'linked parent cannot write (set merge)');
  await fail(updateDoc(doc(parent, 'users/s1'), { parentEmails: [PARENT, OTHER] }), 'linked parent cannot write (update, e.g. add another parent)');
  await fail(deleteDoc(doc(parent, 'users/s1')), 'linked parent cannot delete');
  await fail(getDoc(doc(parent, 'users/s1/extra/x')), 'linked parent cannot read below the student document');
  await fail(getDoc(doc(parent, 'users/s3')), 'linked parent cannot read a student who did not link them');

  // Nothing wider: no listing of users
  await fail(getDocs(collection(parent, 'users')), 'parent cannot list all users');
  await fail(getDocs(query(collection(parent, 'users'), limit(5))), 'parent cannot list users with a limit');
  await fail(getDocs(byParent(parent, OTHER)), "parent cannot query by someone else's email");
  await fail(getDocs(query(collection(parent, 'users'), where('parentEmails', 'array-contains-any', [PARENT, OTHER]))), 'parent cannot query with array-contains-any (wider than own email)');
  await fail(getDocs(query(collection(parent, 'users'), where('displayName', '==', 'Test Student C'))), 'parent cannot query by other fields');
  await fail(getDocs(collection(student, 'users')), 'student cannot list all users');

  // Unlinked, unverified, no email, signed out
  await fail(getDoc(doc(unlinked, 'users/s1')), 'unlinked user cannot read a student');
  await fail(getDocs(byParent(unlinked, PARENT)), "unlinked user cannot query with a parent's email");
  await fail(getDoc(doc(unverified, 'users/s1')), 'unverified email cannot read, even if listed');
  await fail(getDocs(byParent(unverified, PARENT)), 'unverified email cannot query');
  await fail(getDoc(doc(noEmail, 'users/s1')), 'signed in without an email cannot read');
  await fail(getDoc(doc(anon, 'users/s1')), 'signed out cannot read');
  await fail(setDoc(doc(anon, 'users/s9'), { a: 1 }), 'signed out cannot write');
  await fail(getDocs(collection(anon, 'users')), 'signed out cannot list users');

  // Email case: the sign-in email may have capitals; parentEmails is stored lower-case
  await pass(getDoc(doc(parentUpper, 'users/s1')), 'parent whose sign-in email has capitals can read (rule compares lower-case)');
  await pass(getDocs(byParent(parentUpper, PARENT)), 'parent whose sign-in email has capitals can query with the lower-case email');

  // Other collections
  await fail(getDoc(doc(student, 'other/thing')), 'other collections: read denied');
  await fail(setDoc(doc(student, 'other/new'), { a: 1 }), 'other collections: write denied');

  // Course documents users/{uid}/courses/{courseId} (Phase 0b): the added parent rule. Every check above is unchanged.
  const parent2 = as('p2', PARENT2), student2 = as('s2', 'student.b@example.com');
  await pass(getDoc(doc(student, 'users/s1/courses/y9')), 'courses: owner can read own course document');
  await pass(setDoc(doc(student, 'users/s1/courses/y9'), { progress: { 1: true, 2: true }, schema: 1 }), 'courses: owner can write own course document');
  await pass(writeBatch(student).set(doc(student, 'users/s1/courses/s4'), { progress: {}, schema: 1 }).set(doc(student, 'users/s1'), { courseIds: ['y9', 's4'] }, { merge: true }).commit(), 'courses: owner batch (course + account document) succeeds');
  await fail(getDoc(doc(student2, 'users/s1/courses/y9')), 'courses: another student cannot read');
  await fail(setDoc(doc(student2, 'users/s1/courses/y9'), { a: 1 }), 'courses: another student cannot write');
  await pass(getDoc(doc(parent, 'users/s1/courses/y9')), 'courses: linked parent can read a course document');
  await pass(getDoc(doc(parent, 'users/s1/courses/s4')), 'courses: linked parent can read every course of the student');
  await pass(getDocs(collection(parent, 'users/s1/courses')), 'courses: linked parent can list the student course documents');
  await pass(getDoc(doc(parentUpper, 'users/s1/courses/y9')), 'courses: parent whose sign-in email has capitals can read');
  await pass(getDoc(doc(parent2, 'users/s2/courses/y9')), 'courses: second linked parent can read');
  await fail(getDoc(doc(parent2, 'users/s1/courses/y9')), 'courses: parent of another student cannot read');
  await fail(setDoc(doc(parent, 'users/s1/courses/y9'), { progress: {} }), 'courses: linked parent cannot write (set)');
  await fail(updateDoc(doc(parent, 'users/s1/courses/y9'), { schema: 2 }), 'courses: linked parent cannot write (update)');
  await fail(deleteDoc(doc(parent, 'users/s1/courses/y9')), 'courses: linked parent cannot delete');
  await fail(setDoc(doc(parent, 'users/s1/courses/new'), { a: 1 }), 'courses: linked parent cannot create');
  await fail(getDoc(doc(unlinked, 'users/s1/courses/y9')), 'courses: unlinked user cannot read');
  await fail(getDoc(doc(unverified, 'users/s1/courses/y9')), 'courses: unverified email cannot read');
  await fail(getDoc(doc(noEmail, 'users/s1/courses/y9')), 'courses: no email cannot read');
  await fail(getDoc(doc(anon, 'users/s1/courses/y9')), 'courses: signed out cannot read');
  await fail(getDoc(doc(parent, 'users/s3/courses/y9')), 'courses: student with no parentEmails: parent cannot read');
  await fail(getDoc(doc(parent, 'users/s9/courses/y9')), 'courses: no user document: parent cannot read');
  await fail(getDocs(collectionGroup(parent, 'courses')), 'courses: parent cannot query every course document (collection group)');
  await fail(getDoc(doc(parent, 'users/s1/extra/x')), 'courses: other documents below the student are still not readable by the parent');
  await fail(getDoc(doc(parent, 'users/s1/courses/y9/deeper/z')), 'courses: documents below a course document are not readable by the parent');

  await env.cleanup();
  console.log('RESULT ' + P + '/' + (P + F));
  process.exit(F ? 1 : 0);
})().catch(e => { console.log('FAIL crashed: ' + (e.stack || e)); console.log('RESULT ' + P + '/' + (P + F + 1)); process.exit(1); });
