// Year 9 question ID snapshot (docs/courses-design.md 2.3). Year 9 IDs must never change: a saved mistake, mastered
// question, dispute or ability test is keyed by them.
//   node ids-snapshot.test.js [index.html]                 check: every Year 9 Practice and assessment ID equals
//                                                           tests/ids-y9.json, in both directions
//   node ids-snapshot.test.js --write <index.html>         write tests/ids-y9.json (only from main, before a change;
//                                                           a deliberate Year 9 addition updates it in the same PR)
// Each entry: {id, ch, s (level), t: sha256 of the hashed text (idq or q), first 16 hex}.
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const SNAP = path.join(__dirname, "ids-y9.json");
const sha = s => crypto.createHash("sha256").update(s).digest("hex").slice(0, 16);
function load(file) {
  const h = fs.readFileSync(file, "utf8"), code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
  const el = () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: el, querySelectorAll: () => [], createElement: el, body: el() };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location",
    code + ";return{CHAPTERS:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT,hashId};")(
    document, { getItem: () => null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "x", search: "" });
}
function list(A) {
  return [...A.CHAPTERS.flatMap(c => c.questionPool.map(q => ({ id: q.id, ch: c.id, s: q.s, t: sha(q.idq || q.q) }))),
    ...A.ASSESSMENT.map(q => ({ id: q.id, ch: q.ch, s: q.s, t: sha(q.idq || q.q) }))];
}
if (process.argv[2] === "--write") {
  const L = list(load(process.argv[3]));
  fs.writeFileSync(SNAP, JSON.stringify({ note: "Year 9 question IDs (Practice, then assessment bank). Never edit by hand: see tests/ids-snapshot.test.js.", n: L.length, ids: L }, null, 0).replace(/\},\{/g, "},\n{") + "\n");
  console.log("wrote " + L.length + " IDs to " + SNAP); process.exit(0);
}
module.exports = { load, list, sha, SNAP };
if (require.main === module) {
  const file = process.argv[2] || path.join(__dirname, "..", "index.html");
  let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
  const snap = JSON.parse(fs.readFileSync(SNAP, "utf8")).ids, now = list(load(file));
  const key = e => [e.id, e.ch, e.s, e.t].join("|"), S = new Set(snap.map(key)), N = new Set(now.map(key));
  const gone = snap.filter(e => !N.has(key(e))), added = now.filter(e => !S.has(key(e)));
  const show = a => a.slice(0, 5).map(e => e.id).join(", ") + (a.length > 5 ? ` (+${a.length - 5} more)` : "");
  ok(snap.length >= 699, `snapshot holds ${snap.length} Year 9 IDs (537 Practice + 162 assessment at the start)`);
  ok(!gone.length, "every snapshot ID is still there, for the same chapter, level and text" + (gone.length ? " — missing or changed: " + show(gone) : ""));
  ok(!added.length, "no Year 9 ID that is not in the snapshot" + (added.length ? " — new: " + show(added) + " (a deliberate addition updates tests/ids-y9.json in the same PR)" : ""));
  ok(new Set(now.map(e => e.id)).size === now.length, "every Year 9 ID is unique");
  console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
}
