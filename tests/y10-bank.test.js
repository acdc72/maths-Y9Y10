// Year 10 course bank (PR 1 "y10-shell": units 1-4; PR 2 "y10-quadratics": units 5 and 7; ICE-EM Year 10 chapters for topics only) as the
// app sees it: content/y10.js loaded through registerCourseContent. Checks: the registry entry (ready, no ability test, no mock test, the
// version = the first 10 hex of the file's sha256), 6 units (ids 1, 2, 3, 4, 5, 7; units 1-4 have 17 questions A5 B5 C4 D3 and 3 cards,
// units 5 and 7 have 33 questions A10 B10 C7 D6 and 4 cards), the 134 IDs equal the owner-approved list (in order, unique, "y10-", none in
// any other course or the ability test), the stored fields (s, q, a, alts, h in that key order; kind and accept on the one "word" question,
// fig on the one graph question; no id, tag, ok or no in the file), the answer, every alt and every approved "ok" form marked right by the real
// markAnswer and every "no" form not right, no near-duplicate of a Year 9 Practice or ability-test question or of another y10 question (no
// exception), no card whose worked example is a Practice question of its unit, the practice set (5 A + 5 B + 3 C + 2 D) and the
// "Section A-D" labels. Deliberate faults: a wrong answer, a wrong ID, a copy of a Year 9 question, a card whose example is a question, a "no"
// form accepted, a tag in the file, a wrong level count (unit 3 and unit 7), a missing figure, a word question without kind.
// The approved list (id, tag, ok, no) is BANK_JSONL in tests/sympy_y10_bank.py: read from there, one source.
// Usage: node y10-bank.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const ROOT = path.join(__dirname, "..");
const h = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
let pass = 0, fail = 0;
const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${pass}/${pass + fail}`); process.exit(fail ? 1 : 0); };
if (!/\{id:'y10',[^\n]*ready:true/.test(code)) { ok(true, "this index.html does not offer the y10 course yet (main before y10-shell): nothing to check"); done(); }

const raw = {}, store = {};
const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
  createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
  head: { appendChild() {} }, body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", code +
  ";return {COURSES,courseById,registerCourseContent,useCourse,levelLabel,pickQuestions,markAnswer,hashId,Y9_CHAPTERS,ASSESSMENT,get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID}};")(
  document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });

// the owner-approved list: id, unit, level, tag, ok and no forms (tests/sympy_y10_bank.py BANK_JSONL)
const py = fs.readFileSync(path.join(__dirname, "sympy_y10_bank.py"), "utf8");
const APPROVED = py.match(/BANK_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l));
const CARDS = py.match(/CARDS_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l));
const FILE = fs.readFileSync(path.join(ROOT, "content", "y10.js"), "utf8");
const load = text => { let g = null; new Function("registerCourseContent", text)(x => { g = x; }); return g; };
const list = (a, n = +process.env.LISTN || 4) => a.length ? " — " + a.slice(0, n).join(" | ") + (a.length > n ? ` (+${a.length - n} more)` : "") : "";

const C = app.courseById("y10");
ok(C && C.ready === true && C.title === "Year 10 Maths" && C.navTitle === "Year 10" && C.short === "Year 10" && C.file === "content/y10.js" && C.unitWord === "units"
  && !C.inline && !C.ability && !C.mock && !("keypad" in C) && !("strictUnits" in C) && app.COURSES.map(c => c.id).pop() === "y10" && app.COURSES[0].id === "y9",
  "registry: y10 is ready, \"Year 10 Maths\" (short \"Year 10\"), from content/y10.js, units, no ability test, no mock test, after the other courses");
ok(C.version === crypto.createHash("sha256").update(fs.readFileSync(path.join(ROOT, "content", "y10.js"))).digest("hex").slice(0, 10), `registry: the version ${C.version} is the first 10 hex of the sha256 of content/y10.js`);
const PRISTINE = load(FILE), G = load(FILE);   // PRISTINE: the file as written (registerCourseContent adds ch and id to the one it gets)
app.registerCourseContent(G); app.useCourse(C);
const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
const L = ["A", "B", "C", "D"];
ok(G.id === "y10" && JSON.stringify(G.pick) === JSON.stringify({ A: 5, B: 5, C: 3, D: 2 }) && JSON.stringify(G.levelNames) === JSON.stringify(app.COURSES[0].levelNames), "content: id y10, pick A5 B5 C3 D2, the four level names of Year 9");

// ---- structure, as functions of the units so the deliberate faults can run them on a changed copy
// [id, title, questions per level A B C D, cards]; the unit number is the ICE-EM Year 10 chapter number (no Unit 6 until PR 3)
const SPEC = [[1, "Consumer arithmetic", [5, 5, 4, 3], 3], [2, "Review of surds", [5, 5, 4, 3], 3], [3, "Algebra review", [5, 5, 4, 3], 3], [4, "Lines and linear equations", [5, 5, 4, 3], 3],
  [5, "Quadratic equations", [10, 10, 7, 6], 4], [7, "The parabola", [10, 10, 7, 6], 4]];
const structureProblems = units => { const pr = [];
  if (units.map(u => u.id).join() !== "1,2,3,4,5,7") pr.push("unit ids " + units.map(u => u.id));
  units.forEach((u, i) => { const [id, title, N, nc] = SPEC[i] || [0, "", [], 0]; const tag = "unit " + id;
    if (u.num !== "Unit " + id || u.title !== title) pr.push(`${tag}: ${u.num} ${u.title}`);
    if (Object.keys(u).join() !== "id,num,title,concepts,questionPool") pr.push(`${tag}: fields ${Object.keys(u)}`);
    L.forEach((l, k) => { const n = u.questionPool.filter(q => q.s === l).length; if (n !== N[k]) pr.push(`${tag} level ${l}: ${n} questions, not ${N[k]}`); });
    if (u.questionPool.length !== N.reduce((a, b) => a + b, 0)) pr.push(`${tag}: ${u.questionPool.length} questions`);
    if (u.concepts.length !== nc) pr.push(`${tag}: ${u.concepts.length} cards, not ${nc}`);
    u.concepts.forEach(k => { if (Object.keys(k).join() !== "icon,title,summary,detail" || !Object.values(k).every(v => typeof v === "string" && v.trim())) pr.push(`${u.num}: card fields ${k.title}`);
      if (!/^<p>[\s\S]+<\/p><div class="worked">[\s\S]+<\/div><div class="tip">[\s\S]+<\/div>$/.test(k.detail)) pr.push(`${k.title}: detail is not a note, a worked example and a tip`); });
    u.questionPool.forEach(q => { const first = units.slice(0, i).reduce((n, x) => n + x.questionPool.length, 0) - 68, k = first + u.questionPool.indexOf(q);   // k: place among the 66 new questions
      const keys = "s,q,a,alts,h" + (k === 36 ? ",kind,accept" : "") + (k === 42 ? ",fig" : "");   // question 37 is the word question, question 43 has the graph
      if (Object.keys(q).join() !== (k < 0 ? "s,q,a,alts,h" : keys) || !q.h.trim() || !Array.isArray(q.alts)) pr.push(`${u.num}: question fields ${String(q.q).slice(0, 30)}`); }); });
  return pr; };
const rawUnits = PRISTINE.units;
ok(!structureProblems(rawUnits).length, "6 units (Unit 1-5 and 7: Consumer arithmetic, Review of surds, Algebra review, Lines and linear equations, Quadratic equations, The parabola; no Unit 6), units 1-4 with 17 questions (A5 B5 C4 D3) and 3 cards, units 5 and 7 with 33 questions (A10 B10 C7 D6) and 4 cards, cards with icon, title, summary, note + worked example + tip, question keys s, q, a, alts, h (+ kind, accept on question 37, + fig on question 43)" + list(structureProblems(rawUnits)));
ok(Q.length === 134 && CARDS.length === 20 && APPROVED.length === 134 && rawUnits.map(u => u.concepts.length).join() === "3,3,3,3,4,4", "134 questions and 20 cards in all (cards 3, 3, 3, 3, 4, 4)");
const sameCards = rawUnits.flatMap(u => u.concepts).every((k, i) => ["icon", "title", "summary", "detail"].every(f => k[f] === CARDS[i][f])) && rawUnits.every(u => u.concepts.every(k => CARDS[rawUnits.flatMap(x => x.concepts).indexOf(k)].unit === u.id));
ok(sameCards, "the 20 cards are the approved ones, in order, in their units");
ok(!/"(tag|ok|no)"\s*:/.test(FILE) && rawUnits.every(u => u.questionPool.every(q => !("id" in q) && !("ch" in q))) && !/"(Core|Advanced)"/.test(FILE) && Q.every(q => !/\b(Core|Advanced)\b/.test(q.q)), "content/y10.js has no tag, ok or no field and no question id and no Core or Advanced tag; no question text has a tag");

// ---- IDs
const idProblems = (units, approved) => { const qs = units.flatMap(u => u.questionPool), pr = [];
  qs.forEach((q, i) => { if (q.id !== "y10-" + app.hashId("y10|" + q.q)) pr.push(`${q.id}: not y10-hashId("y10|" + text)`); if (approved[i] && q.id !== approved[i].id) pr.push(`no ${i + 1}: ${q.id}, approved ${approved[i].id}`);
    if (approved[i] && (q.q !== approved[i].q || q.a !== approved[i].a || JSON.stringify(q.alts) !== JSON.stringify(approved[i].alts) || q.h !== approved[i].h)) pr.push(`${q.id}: q, a, alts or h differ from the approved text`); });
  if (new Set(qs.map(q => q.id)).size !== qs.length) pr.push("an ID is used twice");
  if (qs.length !== approved.length) pr.push(`${qs.length} questions, ${approved.length} approved`);
  return pr; };
ok(!idProblems(U, APPROVED).length, "the 134 IDs are y10-hashId(\"y10|\" + text), unique, equal to the approved list in order, and q, a, alts and h are the approved text" + list(idProblems(U, APPROVED)));
// the two special questions (numbers are the owner\'s, among the 66 new questions): 37 is a word question (kind "word", accept), 43 shows the Year 9 grid graph
const NEWQ = Q.slice(68);
ok(NEWQ.length === 66 && NEWQ[36].kind === "word" && NEWQ[36].a === "maximum" && JSON.stringify(NEWQ[36].accept) === JSON.stringify(["max", "a maximum", "maximum turning point", "a maximum turning point"])
  && NEWQ.filter(q => "kind" in q || "accept" in q).length === 1, "question 37 (maximum or minimum) has kind \"word\" and its accept list; no other new question has kind or accept");
ok(NEWQ[42].fig && JSON.stringify(NEWQ[42].fig) === JSON.stringify({ t: "grid", need: "R", read: true, curves: [{ eq: "y=x^2-2x-3", l: "y = x² − 2x − 3" }], x: [-3, 5], y: [-5, 5] }) && /^Use the graph of y = x² − 2x − 3/.test(NEWQ[42].q)
  && NEWQ.filter(q => "fig" in q).length === 1, "question 43 has the Year 9 grid figure (read: true, the curve of its own text, x from -3 to 5, y from -5 to 5); no other new question has a figure");
const others = new Set(); app.Y9_CHAPTERS.forEach(c => c.questionPool.forEach(q => others.add(q.id))); app.ASSESSMENT.forEach(q => others.add(q.id));
for (const f of ["s2", "s3", "s4"]) load(fs.readFileSync(path.join(ROOT, "content", f + ".js"), "utf8")).units.forEach(u => u.questionPool.forEach(q => others.add(f + "-" + app.hashId(f + "|" + (q.idq || q.q)))));
ok(Q.every(q => q.id.startsWith("y10-") && !others.has(q.id)) && others.size > 1000, `no y10 ID is a Year 9, ability test, s2, s3 or s4 ID (${others.size} IDs compared)`);

// ---- marking with the real markAnswer
const markProblems = (units, approved) => { const pr = []; const qs = units.flatMap(u => u.questionPool);
  approved.forEach((d, i) => { const q = qs[i]; if (!q) return;
    for (const f of [q.a, ...q.alts, ...d.ok]) if (app.markAnswer(f, q) !== "right") pr.push(`${d.id}: "${f}" should be right, gets ${app.markAnswer(f, q)}`);
    for (const f of d.no) if (app.markAnswer(f, q) === "right") pr.push(`${d.id}: "${f}" should not be right`); });
  return pr; };
const mp = markProblems(U, APPROVED);
ok(!mp.length, `marking: the answer, every alt and every approved "ok" form is right, every approved "no" form is not right (${APPROVED.reduce((n, d) => n + 1 + d.alts.length + d.ok.length + d.no.length, 0)} forms)` + list(mp));

// ---- practice set
const ps = app.pickQuestions(U[0].questionPool);
ok(U.every(u => { const p = app.pickQuestions(u.questionPool); return p.length === 15 && L.every((l, k) => p.filter(q => q.s === l).length === [5, 5, 3, 2][k]); }) && ps.length === 15 && app.levelLabel("A") === "Section A" && app.levelLabel("D") === "Section D", "practice set of each of the 6 units: 5 A + 5 B + 3 C + 2 D = 15, labelled Section A-D");

// ---- no near-duplicate of a Year 9 Practice or ability-test question (the rule of tests/y9-additions.test.js)
const unesc = s => String(s).replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const plain = s => unesc(String(s).replace(/<[^>]+>/g, " "));
const squash = s => plain(s).replace(/\s+/g, "").replace(/[−–]/g, "-");
const SUPS = "⁰¹²³⁴⁵⁶⁷⁸⁹";
const words = s => plain(s).toLowerCase().match(/[a-z]{2,}/g) || [];
const numset = s => plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/g, c => " " + SUPS.indexOf(c) + " ").match(/\d+(?:\.\d+)?/g) || [];
const maths = s => plain(s).replace(/[−–]/g, "-").replace(/\b[a-z]{2,}\b/gi, " ").replace(/[\s.,?:;'"]/g, "");
const jac = (a, b) => { const A = new Set(a), B = new Set(b); let i = 0; A.forEach(t => B.has(t) && i++); return i / (A.size + B.size - i || 1); };
const letters = s => maths(s).replace(/[a-zθ]/gi, "v");
const nearDup = (x, y) => { const wx = words(x.q), wy = words(y.q), jw = jac(wx, wy), nx = numset(x.q), ny = numset(y.q), m1 = letters(x.q);
  return (m1.length >= 5 && m1 === letters(y.q)) || (wx.length >= 12 && wy.length >= 12 && jw >= 0.9)
    || (nx.length >= 2 && nx.join(",") === ny.join(",") && wx.length >= 6 && wy.length >= 6 && jw >= 0.6) ? jw : null; };
const y9q = [...app.Y9_CHAPTERS.flatMap(c => c.questionPool), ...app.ASSESSMENT];
const dupProblems = qs => { const pr = []; qs.forEach(x => y9q.forEach(o => { if (nearDup(x, o) != null) pr.push(`${x.id} ~ ${o.id || "bank"} "${String(o.q).slice(0, 40)}"`); })); return pr; };
// Owner review (PR #48): the 3 questions that repeated a Year 9 or ability test question were replaced, so there is no exception any more:
// every y10 question must be new.
const newDups = qs => dupProblems(qs);
ok(!newDups(Q).length, `no y10 question is a near-duplicate of one of the ${y9q.length} Year 9 Practice and ability test questions (no exception)` + list(newDups(Q)));
const dupInside = qs => { const pr = []; qs.forEach((x, i) => qs.forEach((o, j) => { if (j > i && nearDup(x, o) != null) pr.push(`${x.id} ~ ${o.id}`); })); return pr; };
ok(!dupInside(Q).length, "no y10 question is a near-duplicate of another y10 question" + list(dupInside(Q)));

// ---- no card uses the same example as a Practice question of its unit
const nums = s => (plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").match(/\d+(?:\.\d+)?/g) || []).map(Number);
const cardProblems = units => { const pr = [];
  units.forEach(u => u.concepts.forEach(k => { const w = (k.detail.match(/<div class="worked">([\s\S]*?)<\/div>/) || [, ""])[1];
    w.split("\n").map(l => l.trim()).filter(Boolean).forEach(line => { const prob = line.replace(/:$/, "").split("=")[0], expr = squash(prob);
      if (expr.length >= 5) u.questionPool.forEach(q => { if (squash(q.q).includes(expr)) pr.push(`${k.title}: "${line}" is in a question`); });
      const ln = nums(prob).sort((a, b) => a - b).join(","); if (nums(prob).length >= 4) u.questionPool.forEach(q => { if (nums(q.q).sort((a, b) => a - b).join(",") === ln) pr.push(`${k.title}: the numbers of "${line}" are those of a question`); }); }); }));
  return [...new Set(pr)]; };
ok(!cardProblems(U).length, "no card's worked example is a Practice question of its unit (the expression of a worked line is not in a question, and no question has its numbers)" + list(cardProblems(U)));

// ---- deliberate faults: each must make its check fail
const clone = o => JSON.parse(JSON.stringify(o));
{ const u = clone(U); u[0].questionPool[8].a = "9129.34"; u[0].questionPool[8].alts = ["$9129.34"];
  ok(markProblems(u, APPROVED).length > 0, "deliberate fault: a wrong stored answer is caught (an approved form is no longer right)"); }
{ const u = clone(U); u[1].questionPool[0].q = "Simplify √73."; ok(idProblems(u, APPROVED).length > 0, "deliberate fault: a changed question text (its ID no longer matches) is caught"); }
{ const u = clone(U); u[1].questionPool[1].id = u[1].questionPool[0].id; ok(idProblems(u, APPROVED).length > 0, "deliberate fault: a repeated ID is caught"); }
{ const u = clone(U), y = app.Y9_CHAPTERS[2].questionPool[0]; u[0].questionPool[0].q = y.q; ok(newDups(u.flatMap(x => x.questionPool)).length > 0, "deliberate fault: a copy of another Year 9 Practice question (not a listed pair) is caught"); }
{ const u = clone(U), q = u[0].questionPool[0]; u[0].concepts[0].detail = u[0].concepts[0].detail.replace(/<div class="worked">/, `<div class="worked">${q.q.replace(/[.?]$/, "")}:\n`); ok(cardProblems(u).length > 0, "deliberate fault: a card whose worked example is a Practice question is caught"); }
{ const bad = APPROVED.map(d => ({ ...d })); bad[0].no = ["91"]; ok(markProblems(U, bad).length > 0, "deliberate fault: a \"no\" form that is accepted is caught"); }
{ const u = clone(rawUnits); u[2].questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count is caught"); }
{ const u = clone(rawUnits); u[5].questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 7 (A10 B10 C7 D6) is caught"); }
{ const u = clone(rawUnits); delete u[5].questionPool[9].fig; ok(structureProblems(u).length > 0, "deliberate fault: the graph question without its figure is caught"); }
{ const u = clone(rawUnits); delete u[5].questionPool[3].kind; ok(structureProblems(u).length > 0, "deliberate fault: the word question without kind is caught"); }
{ const u = clone(rawUnits); u.splice(4, 0, { ...clone(u[4]), id: 6, num: "Unit 6", title: "Fixture" }); ok(structureProblems(u).length > 0, "deliberate fault: a Unit 6 (not in this PR) is caught"); }
{ const t = FILE.replace('"s":"A"', '"tag":"Core","s":"A"'); ok(/"(tag|ok|no)"\s*:/.test(t), "deliberate fault: a tag in the content file is caught by the field check"); }
done();
