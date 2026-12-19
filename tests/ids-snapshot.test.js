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
function load(file) { return loadHtml(fs.readFileSync(file, "utf8")); }
function loadHtml(h, extra = "") {
  const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1] + extra;
  const el = () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: el, querySelectorAll: () => [], createElement: el, body: el() };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location",
    code + ";return{CHAPTERS:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT,hashId,register:typeof registerCourseContent!=='undefined'?registerCourseContent:null,COURSES:typeof COURSES!=='undefined'?COURSES:null};")(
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
module.exports = { load, loadHtml, list, sha, SNAP };
// The snapshot check: [failed check names] for the IDs in now against snap.
function compare(snap, now) {
  const key = e => [e.id, e.ch, e.s, e.t].join("|"), S = new Set(snap.map(key)), N = new Set(now.map(key));
  const gone = snap.filter(e => !N.has(key(e))), added = now.filter(e => !S.has(key(e)));
  const show = a => a.slice(0, 5).map(e => e.id).join(", ") + (a.length > 5 ? ` (+${a.length - 5} more)` : "");
  return [
    [!gone.length, "every snapshot ID is still there, for the same chapter, level and text" + (gone.length ? " — missing or changed: " + show(gone) : "")],
    [!added.length, "no Year 9 ID that is not in the snapshot" + (added.length ? " — new: " + show(added) + " (a deliberate addition updates tests/ids-y9.json in the same PR)" : "")],
    [new Set(now.map(e => e.id)).size === now.length, "every Year 9 ID is unique"]];
}
if (require.main === module) {
  const file = process.argv[2] || path.join(__dirname, "..", "index.html");
  let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
  const html = fs.readFileSync(file, "utf8"), A = loadHtml(html);
  const snap = JSON.parse(fs.readFileSync(SNAP, "utf8")).ids, now = list(A);
  ok(snap.length >= 699, `snapshot holds ${snap.length} Year 9 IDs (537 Practice + 162 assessment at the start, + 59 Practice in feature/y9-additions)`);
  for (const [c, m] of compare(snap, now)) ok(c, m);
  // the same IDs as main (origin/main, or main if there is no remote copy)
  const { execSync } = require("child_process"); let mainHtml = "";
  for (const ref of ["origin/main", "main"]) { try { mainHtml = execSync(`git show ${ref}:index.html`, { cwd: path.join(__dirname, ".."), encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); break; } catch (e) {} }
  // feature/y9-additions (PR #47) adds exactly these 59 Practice questions; every other ID is main's, unchanged. Once merged, main has them too.
  const Y9A = new Set(["1-1qo80gb", "1-00kpvq4", "1-03jcdsn", "1-18yub62", "1-0o5i240", "1-0isliug", "1-0obtkt1", "3-1me77et", "3-1p7rbcb", "3-0e5xiql", "3-1ac3n7e", "3-1sdf4bi", "3-1ko6dod", "3-1rir0i4", "3-1ovizuy", "3-0ck467i", "3-0m9pzg1", "6-0dxqzrh", "8-1pd1jzb", "8-0mo08yy", "8-10y26qh", "8-0x81c4a", "8-0ngsrll", "8-15og14a", "8-09wf7fl", "8-0nwze9v", "8-0ro9q3p", "8-0jfeg5d", "8-0apr33q", "8-1y7ji97", "8-0diu5pz", "11-1l93b80", "11-0vrlu9p", "12-0kq0fwk", "12-09h4ysa", "12-1xxpfgu", "12-0xgb089", "12-06i5jdy", "12-1ia2dtx", "12-1hnm5ha", "14-0no0chs", "14-0lar56i", "15-1ovrsyv", "15-1np0une", "15-08ehxfk", "15-1a9kff7", "15-0np4h02", "15-0ozqy6z", "16-12thr6a", "16-1jugmbq", "16-1qo10ez", "18-1fvycz1", "18-1ni3v7n", "18-051c66p", "19-06yvb5g", "19-14adq4h", "19-0a3m8yr", "19-0f9nzgf", "19-1ez5a06"]);
  if (mainHtml) { const fromMain = list(loadHtml(mainHtml)), onMain = new Set(fromMain.map(e => e.id)), cmp = compare(fromMain, now), added = now.filter(e => !onMain.has(e.id));
    ok(cmp[0][0] && cmp[2][0] && added.every(e => Y9A.has(e.id)) && (added.length === 0 || added.length === Y9A.size) && [...Y9A].every(id => now.some(e => e.id === id)),
      `every Year 9 ID of main (${fromMain.length}) is still here, unchanged, and the only IDs that are not main's are the ${Y9A.size} of the Year 9 additions (${added.length} not on main)` + (added.length && added.some(e => !Y9A.has(e.id)) ? " — unexpected: " + added.filter(e => !Y9A.has(e.id)).slice(0, 5).map(e => e.id).join(", ") : "")); }
  else ok(false, "main's index.html could not be read with git");
  if (A.register) {
    // a new course's IDs: "<course>-" + 7 characters; never a Year 9 form (a digit or T<digit> first), never a Year 9 ID
    A.COURSES.push({ id: "fx", title: "Fixture Course", navTitle: "Fixture", short: "Fixture", ready: true, file: "tests/fixtures/fx-course.js", version: "test", unitWord: "units" });
    new Function("registerCourseContent", fs.readFileSync(path.join(__dirname, "fixtures", "fx-course.js"), "utf8"))(A.register);
    const fx = A.COURSES.find(c => c.id === "fx").units.flatMap(u => u.questionPool.map(q => q.id)), y9 = new Set(now.map(e => e.id));
    ok(fx.length === 6 && fx.every(id => /^fx-[0-9a-z]{1,7}$/.test(id) && !/^T?\d/.test(id) && !y9.has(id)), `new-course IDs (fixture course, ${fx.length}) start with the course ID and can never look like a Year 9 one`);
    ok(new Set(fx).size === fx.length, "new-course IDs are unique");
    // deliberate faults: each must make the snapshot check fail
    const q0 = A.CHAPTERS.flatMap(c => c.questionPool).find(q => !q.idq && html.split(JSON.stringify(q.q).slice(1, -1)).length === 2);
    const FAULTS = [
      ["(1) a Year 9 question text changed without idq", html.replace(JSON.stringify(q0.q).slice(1, -1), JSON.stringify(q0.q + " Show your working.").slice(1, -1)), ""],
      ["(2) the course ID fed into the Year 9 hash", html.replace("q.id=ch.id+'-'+hashId(ch.id+'|'+(q.idq||q.q));", "q.id=ch.id+'-'+hashId('y9|'+ch.id+'|'+(q.idq||q.q));"), ""],
      ["(3) a Year 9 question removed", html, ";CHAPTERS[3].questionPool.splice(2,1)"]];
    for (const [name, h, extra] of FAULTS) {
      let caught = false;
      try { caught = h !== html || extra ? compare(snap, list(loadHtml(h, extra))).some(([c]) => !c) : false; } catch (e) { caught = false; }
      ok(caught, `deliberate fault ${name}: the snapshot check fails`);
    }
  }
  console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
}
