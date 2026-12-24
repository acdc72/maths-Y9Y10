// Marking of compound inequalities (PR #49 "y10-quadratics", docs/marking-ineq.md): when a question's stored answer (or an alt) is a compound
// inequality in one letter ("x≤−4 or x≥5", "−7<x<4"), a reply that is the same set of numbers in the same letter is right too.
// Checked with the real markAnswer:
//  1. every form listed by the owner is right (questions 50, 51, 62, 65, 66) or stays wrong, and the answer and alts of questions 43, 50, 51,
//     61, 62, 65 and 66 are right;
//  2. side by side with the base ref's page (INEQ_BASE_REF, default origin/main): every typed Year 9, ability test, s2, s3, s4 and y10 question,
//     its answer, its alts, and the wrong forms made from them (signs turned over, "or" and "and" swapped, ≤ made <, another letter, a
//     number, nothing) are marked exactly as before, except that a compound-inequality answer may turn a wrong into a right; a right never
//     turns into a wrong (the rule runs last);
//  3. no question outside y10 has a compound-inequality answer (so the rule changes nothing for the other courses);
//  4. deliberate faults: a rule that ignores < against ≤, one that accepts "or" for "and", one that ignores the letter, one that runs first.
// Usage: [INEQ_BASE_REF=<ref>] node marking-ineq.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const html = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
let pass = 0, fail = 0;
const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${pass}/${pass + fail}`); process.exit(fail ? 1 : 0); };
const codeOf = h => [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const boot = code => { const raw = {}, store = {};
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    head: { appendChild() {} }, body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", code + ";return {markAnswer,hashId,Y9_CHAPTERS,ASSESSMENT};")(
    document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }); };
const CODE = codeOf(html);
if (!/function ineqMatch\(/.test(CODE)) { ok(true, "this index.html has no compound-inequality rule yet (main before y10-quadratics): nothing to check"); done(); }
const app = boot(CODE);
const load = text => { let g = null; new Function("registerCourseContent", "registerMockBank", text)(x => { g = x; }, x => { g = x; }); return g; };

// ---- every question of every course (typed ones are marked from text)
const courseQs = {};
courseQs.y9 = [...app.Y9_CHAPTERS.flatMap(c => c.questionPool), ...app.ASSESSMENT];
for (const f of ["s2", "s3", "s4", "y10"]) courseQs[f] = load(fs.readFileSync(path.join(ROOT, "content", f + ".js"), "utf8")).units.flatMap(u => u.questionPool.map(q => Object.assign({}, q, { id: f + "-" + app.hashId(f + "|" + (q.idq || q.q)) })));
courseQs.oc = load(fs.readFileSync(path.join(ROOT, "content", "oc.js"), "utf8")).questions;
const typed = qs => qs.filter(q => !q.mc);
const Y10 = courseQs.y10;
const find = (qs, re) => { const r = qs.filter(q => re.test(q.q)); if (r.length !== 1) throw new Error("expected one question for " + re + ", found " + r.length); return r[0]; };
const Q43 = find(Y10, /^Use the graph of y = x² − 2x − 3 to solve/), Q50 = find(Y10, /^Solve x² − x − 20 ≥ 0\.$/), Q51 = find(Y10, /^Solve x² \+ 3x − 28 < 0\.$/),
  Q61 = find(Y10, /^For what values of c does/), Q62 = find(Y10, /^Solve 2x² ≤ x \+ 6\.$/), Q65 = find(Y10, /^For what values of k is the graph/), Q66 = find(Y10, /^Solve x² − 4x − 1 < 0\. Give/);

// ---- 1. the owner's forms
const RIGHT = [[Q50, ["x≤−4, x≥5", "−4≥x or x≥5", "x ≥ 5 , x ≤ -4"]], [Q51, ["x<4 and x>−7", "x < 4 and x > -7"]], [Q62, ["x≤2 and x≥−3/2", "2>=x>=-1.5"]], [Q65, ["k<4 and k>-4"]], [Q66, ["x>2-√5 and x<2+√5"]]];
const WRONG = [[Q50, ["x<−4 or x>5", "−4≤x≤5", "x≤−4 and x≥5"]], [Q51, ["x>−7 or x<4", "−7≤x≤4", "x<4", "y<4 and y>−7"]], [Q62, ["−3/2<x<2", "x≤2"]], [Q66, ["2−√5≤x≤2+√5", "x<2+√5"]]];
const STORED = [Q43, Q50, Q51, Q61, Q62, Q65, Q66];
const ownerProblems = A => { const pr = [];
  for (const [q, fs_] of RIGHT) for (const f of fs_) if (A.markAnswer(f, q) !== "right") pr.push(`"${f}" should be right for ${q.a}, gets ${A.markAnswer(f, q)}`);
  for (const [q, fs_] of WRONG) for (const f of fs_) if (A.markAnswer(f, q) === "right") pr.push(`"${f}" should be wrong for ${q.a}`);
  for (const q of STORED) for (const f of [q.a, ...q.alts]) if (A.markAnswer(f, q) !== "right") pr.push(`stored "${f}" should be right for ${q.q.slice(0, 30)}`);
  return pr; };
const n1 = RIGHT.reduce((n, [, a]) => n + a.length, 0), n2 = WRONG.reduce((n, [, a]) => n + a.length, 0), n3 = STORED.reduce((n, q) => n + 1 + q.alts.length, 0);
ok(!ownerProblems(app).length, `the owner's forms: ${n1} forms are right, ${n2} stay wrong, and the answer and alts of questions 43, 50, 51, 61, 62, 65 and 66 are right (${n3} forms)` + (ownerProblems(app).length ? " — " + ownerProblems(app).slice(0, 4).join("; ") : ""));
// more forms, written for this test
const EXTRA_RIGHT = [[Q50, ["X≤-4 OR X≥5", "x ≤ −4 , x ≥ 5", "5≤x or x≤−4", "x>=5 or x<=-4", "x≤−4 or x≥5.0"]], [Q51, ["4>x and x>−7", "−7<x and x<4", "x>-7 and x<4.0", "4>x>-7"]], [Q62, ["x≥−1.5 and x≤2", "-1.5≤x≤2.0", "2≥x≥−3/2", "−3/2<=x<=2"]],
  [Q65, ["−4<k and k<4", "4>k and k>−4", "-4 < k < 4"]], [Q66, ["x<2+√5 and x>2−√5", "2−√5<x<2+sqrt(5)", "2+√5>x>2-√5"]]];
const EXTRA_WRONG = [[Q50, ["x≤−4 or x>5", "x≤−4", "x≥5", "x≤−4 or x≥5 or x=0", "x≤−4 or x≥6", "x≤−5 or x≥5", "x≤−4 or y≥5", "x≤−4 or x≥5 and x≥7", "−4≤x or x≥5", "x ≤ -4 or"]], [Q51, ["x<4 and x>−7 and x>0", "x<4 or x>−7", "−7<x<5", "−7<y<4", "x<4 and y>−7", "−7<x>4"]],
  [Q62, ["x<=2 and x>-1.5", "−3/2≤x<2", "−1.6≤x≤2", "-1.5<=x<=2<=3"]], [Q65, ["−4<k<4 or k=0", "-4<m<4", "k<4"]], [Q66, ["2−√5<x<2+√5 or x=7", "−0.236<x<4.236", "2-√5<x"]]];
const extraProblems = A => { const pr = [];
  for (const [q, fs_] of EXTRA_RIGHT) for (const f of fs_) if (A.markAnswer(f, q) !== "right") pr.push(`"${f}" should be right for ${q.a}`);
  for (const [q, fs_] of EXTRA_WRONG) for (const f of fs_) if (A.markAnswer(f, q) === "right") pr.push(`"${f}" should be wrong for ${q.a}`);
  return pr; };
ok(!extraProblems(app).length, "more forms: letter case, an end point as 2.0, the double inequality either way round, a letter on either side, a part with something else in it falls back to wrong" + (extraProblems(app).length ? " — " + extraProblems(app).slice(0, 4).join("; ") : ""));
// single inequalities are marked as before (their own stored forms, and a compound reply to a single answer)
ok(["c>9", "c > 9", "9<c"].every(f => app.markAnswer(f, Q61) === "right") && ["c<9", "c≥9", "c>36", "c>9 or c<0", "9<c<10"].every(f => app.markAnswer(f, Q61) !== "right"), "a single inequality (question 61, c > 9): its own forms are right, a compound reply and the opposite are not");

// ---- 2. side by side with the base ref
const REF = process.env.INEQ_BASE_REF || "origin/main";
let bh = null; try { bh = execSync(`git show ${REF}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {}
const compound = q => [q.a, ...(q.alts || [])].map(z => z.replace(/<\/?sup>/g, "")).some(z => /[<>≤≥]/.test(z) && (/\b(or|and)\b|,/.test(z) || /[<>≤≥][^<>≤≥]*[<>≤≥]/.test(z)));   // PR 7b: only the tags <sup> and </sup> are removed first (the < and > of a power such as y=−2<sup>x</sup>−5 are not inequality signs; a general tag pattern would also remove text such as "<−1 or x>")
const mutants = z => { const out = new Set([z.replace(/[<>≤≥]/g, c => ({ "<": ">", ">": "<", "≤": "≥", "≥": "≤" })[c]), z.replace(/≤/g, "<").replace(/≥/g, ">"), z.replace(/</g, "≤").replace(/>/g, "≥"), z.replace(/ or /g, " and "), z.replace(/ and /g, " or "),
  z.replace(/x/g, "y"), z.replace(/[−-]/g, ""), z + " or x=0", "0", "x", "", z.replace(/ or /g, ", "), z.replace(/ and /g, " , ")]); return [...out]; };
const GENERIC = ["x<0", "x>0 or x<-1", "-1<x<1", "x≤2 and x≥-3", "0<x<1 or x>2", "abc", "x≥5, x≤-4"];
let sideNote = "";
if (bh === null) ok(true, `side by side: the base ref ${REF} has no index.html (skipped)`);
else {
  const B = boot(codeOf(bh)), diff = [], worse = []; let n = 0, qn = 0;
  for (const [cid, qs] of Object.entries(courseQs)) for (const q of typed(qs)) { qn++;
    const forms = [q.a, ...(q.alts || [])]; const all = [...forms, ...forms.flatMap(mutants), ...GENERIC];
    for (const f of new Set(all)) { n++; const r1 = app.markAnswer(f, q), r0 = B.markAnswer(f, q);
      if (r0 === "right" && r1 !== "right") worse.push(`${q.id} "${f}" ${r0} → ${r1}`);
      else if (r1 !== r0 && !(cid === "y10" && compound(q) && r0 === "wrong" && r1 === "right")) diff.push(`${q.id} "${f}" ${r0} → ${r1}`); } }
  ok(!worse.length, `side by side: ${n} forms of ${qn} typed questions of every course: none is right on ${REF} and not right now` + (worse.length ? " — " + worse.slice(0, 4).join("; ") : ""));
  ok(!diff.length && qn > 2000, `side by side: every form is marked as on ${REF}'s page, except that a compound-inequality answer of y10 may turn a wrong into a right` + (diff.length ? " — " + diff.slice(0, 4).join("; ") : ""));
}
// ---- 3. only y10 has a compound-inequality answer
const outside = Object.entries(courseQs).filter(([c]) => c !== "y10").flatMap(([c, qs]) => typed(qs).filter(compound).map(q => c + ": " + q.q.slice(0, 40)));
const inside = Y10.filter(compound).length;
ok(!outside.length && inside === 18, `only y10 has compound-inequality answers: ${inside} y10 questions, ${outside.length} in Year 9, the ability test, s2, s3, s4 and oc` + (outside.length ? " — " + outside.slice(0, 4).join("; ") : ""));

// ---- 4. deliberate faults, each run on a changed copy of the page
const fault = (from, to, what) => { if (CODE.split(from).length !== 2) { ok(false, `deliberate fault setup: ${what} (the text to change is not found once)`); return; }
  const F = boot(CODE.replace(from, () => to)); const pr = [...ownerProblems(F), ...extraProblems(F)];
  ok(pr.length > 0, `deliberate fault: ${what} is caught` + (pr.length ? ` (${pr.length} forms differ, e.g. ${pr[0]})` : "")); };
fault("hiOpen:o==='<'}:{lo:e,loOpen:o==='>',hi:IE_POS", "hiOpen:true}:{lo:e,loOpen:true,hi:IE_POS", "a rule that ignores < against ≤ (strict and non-strict ends alike)");
fault("for(const part of s.split(/\\s+or\\s+|\\s*,\\s*/)){", "for(const part of s.split(/\\s*,\\s*/)){", "a rule that reads \"or\" like \"and\" (a union becomes an overlap)");
fault("f.letter===r.letter&&ivSame", "ivSame", "a rule that ignores the letter");
fault("return ineqMatch(val,q);   // last", "return false;   // last", "a rule that is never used");
{ const from = "const forms=[q.a,...(q.alts||[])].map(ineqParse).filter(p=>p&&p.count>=2);", to = "const forms=[q.a,...(q.alts||[])].map(ineqParse).filter(p=>p);";
  if (CODE.split(from).length !== 2) ok(false, "deliberate fault setup: a rule that also applies to single inequalities");
  else { const F = boot(CODE.replace(from, () => to));
    ok(F.markAnswer("c>9 and c>8", Q61) === "right" && F.markAnswer("c>9", Q61) === "right" && app.markAnswer("c>9 and c>8", Q61) !== "right", "deliberate fault: a rule that also applies to single inequalities is caught (\"c>9 and c>8\" is not right for c > 9)"); } }
done();
