// Year 10 course bank (PR 1 "y10-shell": units 1-4; PR 2 "y10-quadratics": units 5 and 7; PR 3 "y10-measure-trig": units 6, 8, 12 and the first Extension
// unit 108; ICE-EM Year 10 chapters for topics only) as the app sees it: content/y10.js loaded through registerCourseContent. Checks: the registry entry
// (ready, the ability test from PR 8a ("y10-ability"), no mock test, the version = the first 10 hex of the file's sha256), 10 units (ids 1, 2, 3, 4, 5, 6, 7, 8, 12, 108; num "Unit " + id
// except "Unit 8 Ext"; only 108 has ext: true; units 1-4, 8 and 108 have 17 questions A5 B5 C4 D3 and 3 cards, units 5, 6, 7 and 12 have 33 questions
// A10 B10 C7 D6 and 4 cards: 234 questions and 34 cards), the 234 IDs equal the owner-approved list (in unit order, unique, "y10-", none in any other course or
// the ability test), the stored fields (s, q, a, alts, h, then mc, kind and accept, unordered, fig in that key order; no id, tag, ok or no in the file), the answer, every alt
// and every approved "ok" form marked right by the real markAnswer and every "no" form not right; the 17 multiple-choice questions of unit 108 by the real
// choice check (the keyed letter right, the other three wrong; 4 different options; key counts A4 B4 C5 D4); the 2 word questions have kind "word"; the 10
// figures of PR 3 (7 pyramids, the box and the cube with diag, the rectangle) have their kinds; no near-duplicate of a Year 9 Practice, ability-test or s4
// question and none inside y10 (no exception); no card whose worked example is a Practice question of its unit; the practice set (5 A + 5 B + 3 C + 2 D) and the
// "Section A-D" labels. Deliberate faults: a wrong answer, a wrong ID, a copy of a Year 9 question, a card whose example is a question, a "no" form accepted, a tag
// in the file, a wrong level count (units 3, 7 and 6), a missing figure, a word question without kind, a wrong key count in unit 108, a wrong keyed letter, an
// Extension flag on another unit, a unit that is not in this PR.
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
const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, setAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
  createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
  head: { appendChild() {} }, body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", code +
  ";return {COURSES,courseById,registerCourseContent,useCourse,levelLabel,pickQuestions,markAnswer,hashId,Y9_CHAPTERS,ASSESSMENT,get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},checkChoice,mcCard,mcKey,get SC(){return scores},set SC(v){scores=v},set TR(v){tried=v},set HN(v){hinted=v},set CQ(v){currentQuestions=v}};")(
  document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });

// the owner-approved list: id, unit, level, tag, ok and no forms (tests/sympy_y10_bank.py BANK_JSONL)
const py = fs.readFileSync(path.join(__dirname, "sympy_y10_bank.py"), "utf8");
const UNIT_ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 108, 113, 117, 120];   // the order of the units in content/y10.js (BANK_JSONL has the PR 3 units after unit 7)
const byUnit = a => UNIT_ORDER.flatMap(u => a.filter(d => d.unit === u));
const RAWROWS = py.match(/BANK_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l));
const APPROVED = byUnit(RAWROWS), NEW100 = RAWROWS.slice(134, 234), NEW66 = RAWROWS.slice(234, 300), NEW99 = RAWROWS.slice(300, 399), NEW33 = RAWROWS.slice(399, 432), NEW7A = RAWROWS.slice(432, 531), NEW7B = RAWROWS.slice(531);   // NEW100: the 100 questions of PR 3, numbered 1-100 as the owner gave them; NEW66: PR 4; NEW99: the 99 questions of PR 5 (units 11, 15 and 16), numbered 1-99; NEW33: the 33 questions of PR 6; NEW7A: the 99 questions of PR 7a (units 17, 19 and 20), numbered 1-99
const CARDS = byUnit(py.match(/CARDS_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l)));
const SUMMARY = py.match(/SUMMARY_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l));   // the 67 changed cards (y10-summary-cards): one line each, found by unit and title
const isDeep = require("util").isDeepStrictEqual;
// the parts of a card's detail, in the only order they may come: note, [diagrams and caption], worked example, [diagrams and caption (Area and 3D problems only)], [step diagram, caption and step box], tip, [video link]
const FIGS_RE = '(?:<div class="figrow">((?:<!--fig\\d+-->)+)</div>|((?:<!--fig\\d+-->)+))<div class="figcap">([^<]*)</div>';
const STEP_RE = '(?:<!--fig(\\d+)--><div class="figcap">([^<]*)</div>)?<div class="stepbox"><div class="steph">Step by step: ([^<]*)</div><ol class="steps">((?:<li>[^<]*<div class="sm">(?:[^<]|<br>)*</div></li>)+)</ol></div>';
const VID_RE = '<a class="vid" href="https://www\\.youtube\\.com/watch\\?v=([A-Za-z0-9_-]{11})" target="_blank" rel="noopener"><span aria-hidden="true">▶</span><span><b>([^<]*)</b><small>([^<]*?) · (\\d+:\\d\\d) · optional, opens YouTube</small></span></a>';
const DETAIL_RE = new RegExp('^([\\s\\S]+?)(?:' + FIGS_RE + ')?<div class="worked">([\\s\\S]*?)</div>(?:' + STEP_RE + ')?<div class="tip">([\\s\\S]*?)</div>(?:' + VID_RE + ')?$');
const DETAIL_LATE_RE = new RegExp('^([\\s\\S]+?)<div class="worked">([\\s\\S]*?)</div>(?:' + FIGS_RE + ')(?:' + STEP_RE + ')?<div class="tip">([\\s\\S]*?)</div>(?:' + VID_RE + ')?$');   // "Area and 3D problems": the diagram comes after the worked example
const LATE_TITLE = "Area and 3D problems";
const parseDetail = k => { const late = k.title === LATE_TITLE, m = (late ? DETAIL_LATE_RE : DETAIL_RE).exec(k.detail); if (!m) return null; const g = m.slice(1), F = late ? 1 : 0, W = late ? 1 : 4, Fi = late ? 2 : 1;
  return { note: g[0], worked: g[W], row: !!g[Fi], idx: (g[Fi] || g[Fi + 1] || "").match(/\d+/g) || [], cap: g[Fi + 2], si: g[5], scap: g[6], sh: g[7], sl: g[8], tip: g[9], vid: g[10], vt: g[11], vc: g[12], vl: g[13] }; };
const nb = s => s.replace(/</g, "&lt;").replace(/(\S) ([=≥≤]|&lt;) (?=\S)/g, "$1&nbsp;$2&nbsp;").replace(/\((\S+) ([+−]) (\S+)\)/g, "($1&nbsp;$2&nbsp;$3)");   // as nb_ in tests/sympy_y10_bank.py
const SUMKEY = new Map(SUMMARY.map(t => [t.unit + "|" + t.title, t]));
const FILE = fs.readFileSync(path.join(ROOT, "content", "y10.js"), "utf8");
const load = text => { let g = null; new Function("registerCourseContent", text)(x => { g = x; }); return g; };
const list = (a, n = +process.env.LISTN || 4) => a.length ? " — " + a.slice(0, n).join(" | ") + (a.length > n ? ` (+${a.length - n} more)` : "") : "";

const C = app.courseById("y10");
ok(C && C.ready === true && C.title === "Year 10 Maths" && C.navTitle === "Year 10" && C.short === "Year 10" && C.file === "content/y10.js" && C.unitWord === "units"
  && !C.inline && (C.ability === true || C.ability === undefined) && (!C.mock || C.mock === "y10") && !("keypad" in C) && !("strictUnits" in C) && app.COURSES.map(c => c.id).pop() === "y10" && app.COURSES[0].id === "y9",
  "registry: y10 is ready, \"Year 10 Maths\" (short \"Year 10\"), from content/y10.js, units, the ability test (PR 8a; a page before it has none), the mock test (PR 8b: mock y10; a page before it has none), after the other courses");
ok(C.version === crypto.createHash("sha256").update(fs.readFileSync(path.join(ROOT, "content", "y10.js"))).digest("hex").slice(0, 10), `registry: the version ${C.version} is the first 10 hex of the sha256 of content/y10.js`);
const PRISTINE = load(FILE), G = load(FILE);   // PRISTINE: the file as written (registerCourseContent adds ch and id to the one it gets)
app.registerCourseContent(G); app.useCourse(C);
const U = app.CHAPTERS, Q = U.flatMap(u => u.questionPool);
const L = ["A", "B", "C", "D"];
ok(G.id === "y10" && JSON.stringify(G.pick) === JSON.stringify({ A: 5, B: 5, C: 3, D: 2 }) && JSON.stringify(G.levelNames) === JSON.stringify(app.COURSES[0].levelNames), "content: id y10, pick A5 B5 C3 D2, the four level names of Year 9");

// ---- structure, as functions of the units so the deliberate faults can run them on a changed copy
// [id, title, questions per level A B C D, cards]; the unit number is the ICE-EM Year 10 chapter number, except the Extension unit 108 ("Unit 8 Ext", owner decision)
const SPEC = [[1, "Consumer arithmetic", [5, 5, 4, 3], 3], [2, "Review of surds", [5, 5, 4, 3], 3], [3, "Algebra review", [5, 5, 4, 3], 3], [4, "Lines and linear equations", [5, 5, 4, 3], 3],
  [5, "Quadratic equations", [10, 10, 7, 6], 4], [6, "Surface area and volume", [10, 10, 7, 6], 4], [7, "The parabola", [10, 10, 7, 6], 4], [8, "Review of congruence and similarity", [5, 5, 4, 3], 3],
  [9, "Indices, exponentials and logarithms 1", [10, 10, 7, 6], 4], [11, "Circles, hyperbolas and simultaneous equations", [10, 10, 7, 6], 4], [12, "Further trigonometry", [10, 10, 7, 6], 4], [14, "Indices, exponentials and logarithms 2", [10, 10, 7, 6], 4],
  [15, "Probability", [10, 10, 7, 6], 4], [16, "Direct and inverse proportion", [10, 10, 7, 6], 4], [17, "Polynomials", [10, 10, 7, 6], 4], [18, "Statistics", [10, 10, 7, 6], 4], [19, "Trigonometric functions", [10, 10, 7, 6], 4], [20, "Functions", [10, 10, 7, 6], 4], [108, "Extension: Congruence and similarity proofs", [5, 5, 4, 3], 3],
  [113, "Extension: Circle geometry", [5, 5, 4, 3], 3], [117, "Extension: Polynomial division and theorems", [5, 5, 4, 3], 3], [120, "Extension: Inverse and composite functions", [5, 5, 4, 3], 3]];
const EXTNUM = { 108: "Unit 8 Ext", 113: "Unit 13 Ext", 117: "Unit 17 Ext", 120: "Unit 20 Ext" };   // the 4 Extension units (owner decisions: 108 in PR 3, 113, 117 and 120 in PR 7b)
const structureProblems = units => { const pr = [];
  if (units.map(u => u.id).join() !== "1,2,3,4,5,6,7,8,9,11,12,14,15,16,17,18,19,20,108,113,117,120") pr.push("unit ids " + units.map(u => u.id));
  units.forEach((u, i) => { const [id, title, N, nc] = SPEC[i] || [0, "", [], 0]; const tag = "unit " + id;
    if (u.num !== (EXTNUM[id] || "Unit " + id) || u.title !== title) pr.push(`${tag}: ${u.num} ${u.title}`);
    if (Object.keys(u).join() !== (id in EXTNUM ? "id,num,title,ext,concepts,questionPool" : "id,num,title,concepts,questionPool") || (id in EXTNUM ? u.ext !== true : "ext" in u)) pr.push(`${tag}: fields ${Object.keys(u)}`);
    L.forEach((l, k) => { const n = u.questionPool.filter(q => q.s === l).length; if (n !== N[k]) pr.push(`${tag} level ${l}: ${n} questions, not ${N[k]}`); });
    if (u.questionPool.length !== N.reduce((a, b) => a + b, 0)) pr.push(`${tag}: ${u.questionPool.length} questions`);
    if (u.concepts.length !== nc) pr.push(`${tag}: ${u.concepts.length} cards, not ${nc}`);
    u.concepts.forEach(k => { const keys = Object.keys(k).join(); if ((keys !== "icon,title,summary,detail" && keys !== "icon,title,summary,detail,figs") || !["icon", "title", "summary", "detail"].every(f => typeof k[f] === "string" && k[f].trim()) || ("figs" in k && !(Array.isArray(k.figs) && k.figs.length))) pr.push(`${u.num}: card fields ${k.title}`);
      const d = parseDetail(k); if (!d || !/^<p>[\s\S]+<\/p>$/.test(d.note) || !d.worked.trim() || !d.tip.trim()) pr.push(`${k.title}: detail is not a note, a worked example and a tip (with the optional diagrams, step box and video link only in their places)`); });
    u.questionPool.forEach(q => { const first = units.slice(0, i).reduce((n, x) => n + x.questionPool.length, 0), A = APPROVED[first + u.questionPool.indexOf(q)];
      const keys = "s,q,a,alts,h" + (A && A.mc ? ",mc" : "") + (A && A.kind ? ",kind,accept" : "") + (A && A.unordered ? ",unordered" : "") + (A && A.fig ? ",fig" : "");   // key order: s, q, a, alts, h, mc, kind, accept, unordered, fig
      if (Object.keys(q).join() !== keys || !q.h.trim() || !Array.isArray(q.alts) || !!(A && A.mc) !== Array.isArray(q.mc)) pr.push(`${u.num}: question fields ${String(q.q).slice(0, 30)}`); }); });
  return pr; };
const rawUnits = PRISTINE.units;
ok(!structureProblems(rawUnits).length, "22 units (ids 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 108, 113, 117, 120; only 108, 113, 117 and 120 are Extension, num \"Unit 8 Ext\", \"Unit 13 Ext\", \"Unit 17 Ext\" and \"Unit 20 Ext\"), units 1-4, 8 and the 4 Extension units with 17 questions (A5 B5 C4 D3) and 3 cards, units 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19 and 20 with 33 questions (A10 B10 C7 D6) and 4 cards, cards with icon, title, summary, note + worked example + tip, question keys s, q, a, alts, h (+ mc, kind, accept, fig where the approved list has them), only units 108, 113, 117 and 120 with ext: true; mc in unit 108, in two questions of unit 14 and in five questions of PR 5 (units 11, 15 and 16) in three questions of PR 6 (unit 18) in four questions of PR 7a (units 17, 19 and 20) and in six questions of PR 7b (units 113, 117 and 120)" + list(structureProblems(rawUnits)));
ok(Q.length === 582 && CARDS.length === 79 && APPROVED.length === 582 && RAWROWS.length === 582 && NEW33.length === 33 && NEW7A.length === 99 && NEW7B.length === 51 && rawUnits.map(u => u.concepts.length).join() === "3,3,3,3,4,4,4,3,4,4,4,4,4,4,4,4,4,4,3,3,3,3", "582 questions and 79 cards in all (cards 3, 3, 3, 3, 4, 4, 4, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3 in unit order)");
// the 12 cards that are not in SUMMARY_JSONL equal CARDS_JSONL exactly; the 67 others keep icon, title, summary and note, and their example, tip, caption, steps, video and figs are the SUMMARY_JSONL line
const cardProblemsApproved = units => { const pr = [], flat = units.flatMap(u => u.concepts), kUnit = k => units.find(u => u.concepts.includes(k)).id; let changed = 0;
  if (flat.length !== CARDS.length) return ["card count " + flat.length];
  flat.forEach((k, i) => { const c = CARDS[i], T = SUMKEY.get(c.unit + "|" + c.title), nm = c.title; if (kUnit(k) !== c.unit) pr.push(nm + ": wrong unit");
    if (!T) { if (!["icon", "title", "summary", "detail"].every(f => k[f] === c[f]) || "figs" in k) pr.push(nm + ": an unchanged card differs from CARDS_JSONL"); return; }
    changed++; if (k.icon !== c.icon || k.title !== c.title || k.summary !== c.summary) pr.push(nm + ": icon, title or summary changed");
    const d = parseDetail(k); if (!d) { pr.push(nm + ": detail form"); return; }
    const cw = /<div class="worked">([\s\S]*?)<\/div>/.exec(c.detail)[1], ct = /<div class="tip">([\s\S]*?)<\/div>$/.exec(c.detail)[1], cnote = c.detail.slice(0, c.detail.indexOf('<div class="worked">'));
    if (d.note !== cnote) pr.push(nm + ": note changed");
    if (d.worked !== (T.worked != null ? T.worked : cw)) pr.push(nm + ": worked example");
    if (d.tip !== (T.tip ? ct.replace(T.tip[0], T.tip[1]) : ct)) pr.push(nm + ": tip");
    const nf = (T.figs || []).length, want = Array.from({ length: nf }, (_, n) => String(n));
    if (!isDeep(d.idx, want)) pr.push(nm + ": figure places"); if (nf && d.cap !== nb(T.cap)) pr.push(nm + ": caption"); if (!nf && d.cap) pr.push(nm + ": caption without a diagram"); if (d.row !== !!T.row) pr.push(nm + ": row");
    if (T.sfig ? (d.si !== String(nf) || d.scap !== nb(T.scap)) : d.si != null) pr.push(nm + ": step diagram or its caption");
    if (T.steps ? (d.sh !== nb(T.steps.t) || !isDeep([...d.sl.matchAll(/<li>([^<]*)<div class="sm">((?:[^<]|<br>)*)<\/div><\/li>/g)].map(m => [m[1], m[2]]), T.steps.l)) : d.sh != null) pr.push(nm + ": steps");
    if (T.video ? (d.vid !== T.video.id || d.vt !== T.video.title.replace(/&/g, "&amp;") || d.vc !== T.video.channel || d.vl !== T.video.len) : d.vid != null) pr.push(nm + ": video");
    const wf = [...(T.figs || []), ...(T.sfig ? [T.sfig] : [])]; if (wf.length ? !isDeep(k.figs, wf) : "figs" in k) pr.push(nm + ": figs"); });
  if (changed !== 67 || SUMMARY.length !== 67) pr.push("the number of changed cards is " + changed);
  return pr; };
ok(!cardProblemsApproved(rawUnits).length, "the 79 cards are the approved ones, in unit order, in their units: the 12 cards that are not in SUMMARY_JSONL equal CARDS_JSONL; the 67 others keep icon, title, summary and note, and their worked example, tip, caption, steps, video and figs equal the SUMMARY_JSONL line" + list(cardProblemsApproved(rawUnits)));

ok(!/"(tag|ok|no)"\s*:/.test(FILE) && rawUnits.every(u => u.questionPool.every(q => !("id" in q) && !("ch" in q))) && !/"(Core|Advanced)"/.test(FILE) && Q.every(q => !/\b(Core|Advanced)\b/.test(q.q)), "content/y10.js has no tag, ok or no field and no question id and no Core or Advanced tag; no question text has a tag");

// ---- IDs
const idProblems = (units, approved) => { const qs = units.flatMap(u => u.questionPool), pr = [];
  qs.forEach((q, i) => { if (q.id !== "y10-" + app.hashId("y10|" + q.q)) pr.push(`${q.id}: not y10-hashId("y10|" + text)`); if (approved[i] && q.id !== approved[i].id) pr.push(`no ${i + 1}: ${q.id}, approved ${approved[i].id}`);
    if (approved[i] && (q.q !== approved[i].q || q.a !== approved[i].a || JSON.stringify(q.alts) !== JSON.stringify(approved[i].alts) || q.h !== approved[i].h || JSON.stringify(q.mc) !== JSON.stringify(approved[i].mc) || q.kind !== approved[i].kind || JSON.stringify(q.accept) !== JSON.stringify(approved[i].accept) || JSON.stringify(q.fig) !== JSON.stringify(approved[i].fig))) pr.push(`${q.id}: q, a, alts, h, mc, kind, accept or fig differ from the approved text`); });
  if (new Set(qs.map(q => q.id)).size !== qs.length) pr.push("an ID is used twice");
  if (qs.length !== approved.length) pr.push(`${qs.length} questions, ${approved.length} approved`);
  return pr; };
ok(!idProblems(U, APPROVED).length, "the 582 IDs are y10-hashId(\"y10|\" + text), unique, equal to the approved list in unit order, and q, a, alts, h, mc, kind, accept and fig are the approved text" + list(idProblems(U, APPROVED)));
// the word questions: the PR 2 question "maximum or minimum" (kind "word", accept) and question 42 of PR 3 (yes or no, accept ["y"]); the PR 2 graph question has the Year 9 grid figure
const WORDQ = Q.filter(q => "kind" in q || "accept" in q), MAXQ = WORDQ.find(q => q.a === "maximum"), YESQ = WORDQ.find(q => q.id === NEW100[41].id);
const INSQ = WORDQ.find(q => q.id === NEW99[7].id), YES5 = WORDQ.find(q => q.id === NEW99[46].id);   // PR 5: question 8 (inside) and question 47 (yes)
ok(WORDQ.length === 7 && MAXQ && MAXQ.kind === "word" && JSON.stringify(MAXQ.accept) === JSON.stringify(["max", "a maximum", "maximum turning point", "a maximum turning point"])
  && YESQ && YESQ.kind === "word" && JSON.stringify(YESQ.accept) === JSON.stringify(["y"]) && YESQ.id === NEW100[41].id && /^In △ABC, P lies on AB and Q lies on AC\. AP = 5, PB = 10/.test(YESQ.q), "the word questions: \"maximum or minimum\" (PR 2) and question 42 of PR 3 (yes or no) have kind \"word\" and their accept lists; no other question has kind or accept (PR 5: two more, PR 6: two more, PR 7a: one more, below)");
ok(INSQ && YES5 && INSQ.kind === "word" && JSON.stringify(INSQ.accept) === JSON.stringify(["inside the circle", "in"]) && INSQ.a === "inside" && /^Is the point \(3, −4\) inside, on or outside the circle x² \+ y² = 36\?/.test(INSQ.q)
  && YES5.kind === "word" && JSON.stringify(YES5.accept) === JSON.stringify(["y"]) && YES5.a === "yes" && /^P\(A\) = 0\.4, P\(B\) = 0\.25 and P\(A ∩ B\) = 0\.1\. Are A and B independent/.test(YES5.q),
  "PR 5 word questions: question 8 (inside, accept \"inside the circle\" and \"in\") and question 47 (yes, accept \"y\") have kind \"word\" and their accept lists");
const MATHSQ = WORDQ.find(q => q.id === NEW33[21].id), EXTRAPQ = WORDQ.find(q => q.id === NEW33[24].id);   // PR 6: question 22 (Maths) and question 25 (extrapolation)
ok(MATHSQ && EXTRAPQ && MATHSQ.kind === "word" && JSON.stringify(MATHSQ.accept) === JSON.stringify(["Mathematics", "in Maths", "Math"]) && MATHSQ.a === "Maths" && /^A student scored 71 in Maths and 80 in English/.test(MATHSQ.q)
  && EXTRAPQ.kind === "word" && JSON.stringify(EXTRAPQ.accept) === JSON.stringify(["extrapolating"]) && EXTRAPQ.a === "extrapolation" && /Is this interpolation or extrapolation\?$/.test(EXTRAPQ.q),
  "PR 6 word questions: question 22 (Maths, accept Mathematics, in Maths and Math) and question 25 (extrapolation, accept extrapolating) have kind \"word\" and their accept lists");
const G7 = n => Q.find(q => q.id === NEW7A[n - 1].id), QUADQ = WORDQ.find(q => q.id === NEW7A[33].id);   // PR 7a: question 34 (the quadrant of 250 degrees)
ok(QUADQ && QUADQ.kind === "word" && JSON.stringify(QUADQ.accept) === JSON.stringify(["3", "3rd", "third quadrant", "Q3", "quadrant 3", "III"]) && QUADQ.a === "third" && /^Which quadrant is the angle 250° in/.test(QUADQ.q),
  "PR 7a word question: question 34 (third, accept 3, 3rd, third quadrant, Q3, quadrant 3 and III) has kind \"word\" and its accept list");
const qIn = (...ids) => U.filter(u => ids.includes(u.id)).flatMap(u => u.questionPool);
const GRIDQ = qIn(1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 14, 108).filter(q => q.fig && q.fig.t === "grid");   // the units before PR 5 (units 11, 15 and 16 have 5 grid figures of their own, below)
const PR2G = GRIDQ.filter(q => !q.fig.curves[0].fn), PR4G = GRIDQ.filter(q => q.fig.curves[0].fn);
ok(PR2G.length === 1 && JSON.stringify(PR2G[0].fig) === JSON.stringify({ t: "grid", need: "R", read: true, curves: [{ eq: "y=x^2-2x-3" }], x: [-2, 4], y: [-5, 5] }) && /^Use the graph of y = x² − 2x − 3/.test(PR2G[0].q),
  "the PR 2 graph question has the Year 9 grid figure (read: true, the curve of its own text, x from -2 to 4, y from -5 to 5)");
// PR 4: the 4 graph questions (draft numbers 17, 26, 51 and 59): an exponential or a log curve, unlabelled, read: true, "Use the graph" in the text
const G4 = n => Q.find(q => q.id === NEW66[n - 1].id);
ok(PR4G.length === 4 && GRIDQ.length === 5 && PR4G.every(q => q.fig.t === "grid" && q.fig.read === true && q.fig.need === "R" && q.fig.curves.length === 1 && !("l" in q.fig.curves[0]) && /Use the graph/.test(q.q)) && [17, 26, 51, 59].every(n => G4(n).fig && G4(n).fig.curves[0].fn)
  && JSON.stringify([17, 26, 51, 59].map(n => G4(n).fig.curves[0])) === JSON.stringify([{ fn: "exp", a: 3 }, { fn: "exp", a: 2, k: 3 }, { fn: "log", a: 2, h: 0 }, { fn: "log", a: 2, h: 3 }]),
  "the 4 PR 4 graph questions (17, 26, 51 and 59) have a read grid with one unlabelled exponential or log curve: y = 3ˣ, y = 3 × 2ˣ, y = log₂ x and y = log₂ (x − 3)");
// PR 5: the 5 grid figures (hyperbolas 9 and 32, the circle 12, the shaded regions 20 and 27) and the types of the other 6 figures, exactly as approved
const G5 = n => Q.find(q => q.id === NEW99[n - 1].id), GRID5 = qIn(11, 15, 16).filter(q => q.fig && q.fig.t === "grid");
const FIG5 = { 9: { t: "grid", need: "R", read: true, curves: [{ fn: "hyp", a: 3, h: 0, k: 0 }], x: [-4, 4], y: [-4, 4] },
  12: { t: "grid", need: "R", read: true, pts: [{ n: "P", at: [-2, 2], dot: false }, { n: "Q", at: [4, 2], dot: false }], circle: { diam: ["P", "Q"] }, x: [-3, 5], y: [-2, 6] },
  20: { t: "grid", need: "R", read: true, shade: [{ eq: "y=x+1", side: "below" }], lines: [{ eq: "y=x+1", dash: true }], x: [-4, 4], y: [-4, 4] },
  27: { t: "grid", need: "R", read: true, shade: [{ eq: "y=x", side: "above" }, { eq: "y=-x+4", side: "below" }], lines: [{ eq: "y=x" }, { eq: "y=-x+4" }], x: [-3, 5], y: [-2, 6] },
  32: { t: "grid", need: "R", read: true, curves: [{ fn: "hyp", a: 2, h: 0, k: 1 }], lines: [{ eq: "y=1", dash: true }], x: [-4, 4], y: [-3, 5] } };
ok(GRID5.length === 5 && Object.keys(FIG5).every(n => JSON.stringify(G5(n).fig) === JSON.stringify(FIG5[n])) && GRID5.every(q => Object.keys(FIG5).some(n => G5(n).id === q.id))
  && [[38, "twoway"], [42, "tree"], [50, "tree"], [44, "venn"], [59, "venn"], [80, "line"]].every(([n, t]) => G5(n).fig && G5(n).fig.t === t && G5(n).fig.need === "R") && NEW99.filter(d => d.fig).length === 11
  && [9, 32].every(n => /Use the graph/.test(G5(n).q)) && G5(9).fig.curves.every(c => !("l" in c)) && G5(32).fig.curves.every(c => !("l" in c)),
  "PR 5 figures: the 5 grid figures (questions 9, 12, 20, 27 and 32) are exactly the approved data, the other 6 are a two-way table (38), 2 trees (42, 50), 2 Venn diagrams (44, 59) and a line graph (80); 11 figures in all");
const G6 = n => Q.find(q => q.id === NEW33[n - 1].id);
const FIG6 = { 4: { t: "box", need: "R", from: 0, to: 80, step: 5, every: 2, title: "Age (years)", plots: [{ v: [10, 20, 35, 50, 75] }] },
  5: { t: "box", need: "R", from: 20, to: 100, step: 5, every: 2, title: "Mark", plots: [{ v: [45, 60, 70, 80, 90], out: [25] }] },
  13: { t: "box", need: "R", from: 20, to: 100, step: 5, every: 2, title: "Mark", plots: [{ l: "Class A", v: [40, 50, 60, 70, 85] }, { l: "Class B", v: [30, 45, 65, 80, 95] }] },
  26: { t: "box", need: "R", from: 100, to: 200, step: 10, every: 2, title: "Mass (g)", plots: [{ v: [110, 130, 150, 160, 190] }] },
  9: { t: "scatter", need: "R", x: { from: 10, to: 30, step: 2, title: "Temperature (°C)" }, y: { from: 0, to: 80, step: 10, title: "Hot drinks sold" }, pts: [[10, 70], [12, 70], [14, 60], [16, 60], [18, 50], [20, 40], [22, 40], [24, 30], [26, 20], [28, 20]] },
  23: { t: "scatter", need: "R", x: { from: 0, to: 10, step: 1, title: "Hours of study (x)" }, y: { from: 0, to: 100, step: 10, title: "Test mark (y)" }, pts: [[1, 50], [2, 40], [3, 60], [4, 60], [5, 60], [6, 80], [7, 70], [8, 80], [9, 90]], fit: [[0, 40], [10, 90]] } };
ok(Object.keys(FIG6).every(n => JSON.stringify(G6(n).fig) === JSON.stringify(FIG6[n])) && [[11, "stemleaf"], [12, "freqtable"], [17, "freqtable"], [16, "dotplot"], [21, "line"]].every(([n, t]) => G6(n).fig && G6(n).fig.t === t && G6(n).fig.need === "R")
  && NEW33.filter(d => d.fig).length === 11 && Q.filter(q => q.fig && ["box", "scatter"].includes(q.fig.t)).length === 6,
  "PR 6 figures: the 4 box plots (4, 5, 13, 26) and 2 scatter plots (9, 23) are exactly the approved data; the other 5 are a stem-and-leaf plot (11), 2 frequency tables (12, 17), a dot plot (16) and a line graph (21); 11 figures in all");
// PR 7a: the 7 figures (17, 22 and 33 polynomial curves on the grid, 42 the unit circle with axes, 50 and 57 trigonometric graphs, 86 a parabola), exactly as approved
const FIG7 = { 17: { t: "grid", need: "R", read: true, x: [-3, 3], y: [-4, 4], curves: [{ fn: "poly", a: 1, z: [-2, 0, 2] }] },
  22: { t: "grid", need: "H", style: "sketch", x: [-3, 4], y: [-4, 5], pts: [{ l: "(0, 3)", at: [0, 3] }], curves: [{ fn: "poly", a: 0.5, z: [-2, 1, 3] }] },
  33: { t: "grid", need: "H", style: "sketch", x: [-3, 3], y: [-3, 4], pts: [{ l: "(−1, 0)", at: [-1, 0] }, { l: "(2, 0)", at: [2, 0] }], curves: [{ fn: "poly", a: 0.5, z: [-1, -1, 2] }] },
  42: { t: "circle", need: "H", centre: "O", axes: 1, pts: { P: 120 }, sector: { from: 0, to: 120, l: "120°" } },
  50: { t: "trig", need: "R", y: [-1, 1, 0.5], curves: [{ fn: "cos" }] },
  57: { t: "trig", need: "R", y: [-3, 5, 1], curves: [{ fn: "sin", a: 3, c: 1 }] },
  86: { t: "grid", need: "R", read: true, x: [-3, 4], y: [-4, 5], curves: [{ eq: "y=x^2-2x-2" }] } };
ok(Object.keys(FIG7).every(n => JSON.stringify(G7(n).fig) === JSON.stringify(FIG7[n])) && NEW7A.filter(d => d.fig).length === 7 && Q.filter(q => q.fig && q.fig.t === "trig").length === 2 && Q.filter(q => q.fig && q.fig.axes).length === 1
  && Q.filter(q => q.fig && q.fig.curves && q.fig.curves.some(c => c.fn === "poly")).length === 3 && [17, 22, 33].every(n => G7(n).fig.curves.length === 1 && !("l" in G7(n).fig.curves[0])) && /Use the graph/.test(G7(17).q) && /Use the graph/.test(G7(86).q),
  "PR 7a figures: the 3 polynomial curves (17, 22, 33), the unit circle with axes (42), the 2 trigonometric graphs (50, 57) and the parabola (86) are exactly the approved data; 7 figures in all");
// PR 7b: the 14 circle-geometry figures ("cgeo", unit 113: questions 1-10, 12, 14, 15 and 17), exactly the approved data; no other unit has one
const FIG7B = {
  1: {"t": "cgeo", "need": "H", "on": {"A": 180, "B": 0, "P": 68}, "segs": ["AB", "AP", "PB"], "angs": {"PAB": "34°", "PBA": "θ"}},
  2: {"t": "cgeo", "need": "H", "on": {"A": 208, "B": 332, "P": 100}, "segs": ["AO", "OB", "AP", "PB"], "angs": {"AOB": "124°", "APB": "θ"}},
  3: {"t": "cgeo", "need": "H", "on": {"A": 222, "B": 318, "P": 125, "Q": 60}, "segs": ["AP", "PB", "AQ", "QB"], "angs": {"APB": "48°", "AQB": "θ"}},
  4: {"t": "cgeo", "need": "H", "on": {"A": 200, "B": 285, "C": 15, "D": 71}, "segs": ["AB", "BC", "CD", "DA"], "angs": {"DAB": "73°", "BCD": "θ"}},
  5: {"t": "cgeo", "need": "H", "on": {"T": 90}, "pts": {"P": ["tl", "T", -1.880726465346332]}, "segs": ["OT", "TP", "PO"], "angs": {"TPO": "28°", "TOP": "θ"}},
  6: {"t": "cgeo", "need": "H", "on": {"A": 202.6198649480404, "B": 337.3801350519596}, "pts": {"M": ["on", "A", "B", 0.5]}, "segs": ["AB", "OA", "OM"], "lens": {"OA": "13 cm"}, "right": ["OMB"]},
  7: {"t": "cgeo", "need": "H", "on": {"S": 245, "T": 115}, "pts": {"P": ["tan", "S", "T"]}, "segs": ["PS", "PT", "ST"], "angs": {"SPT": "50°", "PST": "θ"}},
  8: {"t": "cgeo", "need": "H", "on": {"A": 270, "B": 142, "P": 42}, "pts": {"X": ["tl", "A", -1.3], "Y": ["tl", "A", 1.1]}, "hide": ["Y"], "segs": ["XY", "AB", "BP", "PA"], "angs": {"XAB": "64°", "PAB": "50°", "ABP": "θ"}},
  9: {"t": "cgeo", "need": "H", "on": {"A": 183.801, "B": 356.199, "C": 230.1064, "D": 99.8936}, "pts": {"M": ["meet", "A", "B", "C", "D"]}, "segs": ["AB", "CD"], "lens": {"AM": "3 cm", "MB": "8 cm", "CM": "4 cm"}},
  10: {"t": "cgeo", "need": "H", "on": {"T": 123.6901, "A": 205.6589, "B": 283.0233}, "pts": {"X": ["tl", "T", 0.3], "M": ["meet", "T", "X", "A", "B"]}, "hide": ["X"], "segs": ["MT", "MB"], "lens": {"MT": "6 cm", "MA": "4 cm"}},
  12: {"t": "cgeo", "need": "H", "on": {"S": 118, "T": 242}, "pts": {"P": ["tan", "S", "T"]}, "segs": ["OS", "OT", "PS", "PT", "OP"]},
  14: {"t": "cgeo", "need": "H", "on": {"A": 160, "B": 20, "P": 80}, "segs": ["AO", "OB", "AP", "PB"], "angs": {"AOB": "140°", "APB": "θ"}},
  15: {"t": "cgeo", "need": "H", "on": {"A": 156.3684, "B": 105.8354, "P": 195.2489, "Q": 279.496}, "pts": {"M": ["meet", "A", "B", "P", "Q"]}, "segs": ["MB", "MQ"], "lens": {"MA": "5 cm", "AB": "7 cm", "MP": "4 cm"}},
  17: {"t": "cgeo", "need": "H", "on": {"A": 180, "B": 0, "C": 112.61986494804043, "D": 247.38013505195957}, "pts": {"M": ["meet", "A", "B", "C", "D"]}, "segs": ["AB", "CD"], "lens": {"AM": "4 cm", "MB": "9 cm"}, "right": ["CMB"]} };
const fig7bProblems = units => { const pr = [], pool = units.find(u => u.id === 113).questionPool;
  Object.keys(FIG7B).forEach(n => { if (!pool[n - 1] || JSON.stringify(pool[n - 1].fig) !== JSON.stringify(FIG7B[n])) pr.push("figure of question " + n); });
  pool.forEach((q, i) => { if (q.fig && !FIG7B[i + 1]) pr.push("an extra figure on question " + (i + 1)); });
  const all = units.flatMap(u => u.questionPool).filter(q => q.fig && q.fig.t === "cgeo");
  if (all.length !== 14 || !all.every(q => q.fig.need === "H" && JSON.stringify(Object.keys(q.fig).filter(k => ["on", "segs"].includes(k))) === '["on","segs"]')) pr.push(all.length + " cgeo figures");
  return pr; };
ok(!fig7bProblems(rawUnits).length && NEW7B.filter(d => d.fig).length === 14 && Q.filter(q => q.fig && q.fig.t === "cgeo").length === 14 && Q.filter(q => q.fig && q.fig.t === "cgeo").every(q => q.fig.need === "H" && /\u03b8|[A-Z]{2}/.test(q.q)),
  "PR 7b figures: the 14 circle-geometry figures (questions 1-10, 12, 14, 15 and 17 of unit 113) are exactly the approved data, all type cgeo with need H; no other question has one" + list(fig7bProblems(rawUnits)));
// the 10 figures of PR 3 (question numbers 1-100 as the owner gave them): 7 pyramids, the box and the cube with diag, the rectangle; the others are the older solids and triangle figures
const byNo = n => Q.find(q => q.id === NEW100[n - 1].id), figKind = n => { const f = byNo(n).fig; return f && (f.t + ":" + (f.kind || "")); };
const PYR = [1, 11, 17, 20, 23, 30, 99];
ok(PYR.every(n => figKind(n) === "solid:pyramid" && byNo(n).fig.need === "H") && figKind(87) === "solid:box" && byNo(87).fig.diag && figKind(97) === "solid:cube" && byNo(97).fig.diag === true && byNo(97).fig.base === true && byNo(97).fig.ang && figKind(43) === "quad:rect"
  && byNo(30).fig.edge && byNo(99).fig.faceang && PYR.every(n => n === 30 || n === 99 || (!byNo(n).fig.edge && !byNo(n).fig.faceang)) && NEW100.filter(d => d.fig).length === 31 && Q.filter(q => q.fig && q.fig.kind === "pyramid").length === 7,
  "the 10 figures of PR 3: pyramids on questions 1, 11, 17, 20, 23, 30 (edge) and 99 (faceang), the box with diag (87), the cube with diag, base and ang (97), the rectangle (43); 31 figures among the 100 new questions");

const others = new Set(); app.Y9_CHAPTERS.forEach(c => c.questionPool.forEach(q => others.add(q.id))); app.ASSESSMENT.forEach(q => others.add(q.id));
for (const f of ["s2", "s3", "s4"]) load(fs.readFileSync(path.join(ROOT, "content", f + ".js"), "utf8")).units.forEach(u => u.questionPool.forEach(q => others.add(f + "-" + app.hashId(f + "|" + (q.idq || q.q)))));
ok(Q.every(q => q.id.startsWith("y10-") && !others.has(q.id)) && others.size > 1000, `no y10 ID is a Year 9, ability test, s2, s3 or s4 ID (${others.size} IDs compared)`);

// ---- marking with the real markAnswer
const markProblems = (units, approved) => { const pr = []; const qs = units.flatMap(u => u.questionPool);
  approved.forEach((d, i) => { const q = qs[i]; if (!q || q.mc) return;
    for (const f of [q.a, ...q.alts, ...d.ok]) if (app.markAnswer(f, q) !== "right") pr.push(`${d.id}: "${f}" should be right, gets ${app.markAnswer(f, q)}`);
    for (const f of d.no) if (app.markAnswer(f, q) === "right") pr.push(`${d.id}: "${f}" should not be right`); });
  return pr; };
const mp = markProblems(U, APPROVED);
// multiple choice (unit 108): the real choice check (checkChoice) on each letter: the keyed letter right, the other three wrong; 4 different options; key counts A4 B4 C5 D4
const chooseOk = (q, Lt) => { app.CQ = [q]; app.SC = {}; app.TR = {}; app.HN = {}; app.checkChoice(0, Lt); return app.SC[0]; };
const mcProblems = units => { const pr = [], qs = units.flatMap(u => u.questionPool).filter(q => q.mc), cnt = {};
  qs.forEach(q => { cnt[q.a] = (cnt[q.a] || 0) + 1;
    if (!Array.isArray(q.mc) || q.mc.length !== 4 || new Set(q.mc).size !== 4) pr.push(`${q.id}: not 4 different options`);
    if (!/^[A-D]$/.test(q.a) || !q.h.endsWith(`So the answer is ${q.a}: ${q.mc["ABCD".indexOf(q.a)]}.`)) pr.push(`${q.id}: key ${q.a} / hint`);
    ["A", "B", "C", "D"].forEach(Lt => { const r = chooseOk(q, Lt); if (r !== (Lt === q.a)) pr.push(`${q.id}: letter ${Lt} marked ${r}`); }); });
  if (qs.length !== 37) pr.push(qs.length + " multiple-choice questions");
  if (JSON.stringify(["A", "B", "C", "D"].map(Lt => cnt[Lt] || 0)) !== "[6,10,11,10]") pr.push("key counts " + JSON.stringify(cnt));   // unit 108: A4 B4 C5 D4, plus keys C and D of unit 14, plus C, A, B (unit 11), D (unit 15) and B (unit 16), plus D, B, C (unit 18), plus C, B (unit 17), D (unit 19) and C (unit 20), plus A, D, B (unit 113), D (unit 117) and C, B (unit 120)
  return pr; };
const mcp = mcProblems(U);
ok(!mcp.length, "multiple choice: the 17 questions of unit 108, the 2 of unit 14, the 5 of PR 5, the 3 of PR 6 and the 4 of PR 7a and the 6 of PR 7b have 4 different options, the hint ends \"So the answer is X: <option>.\", the real choice check marks the keyed letter right and the other three wrong, key counts A4 B4 C5 D4 in unit 108 (and C, D in unit 14; C, A, B in unit 11, D in unit 15, B in unit 16; D, B, C in unit 18; C, B in unit 17, D in unit 19, C in unit 20; A, D, B in unit 113, D in unit 117, C, B in unit 120)" + list(mcp));
ok(!mp.length, `marking (the 545 typed questions): the answer, every alt and every approved "ok" form is right, every approved "no" form is not right (${APPROVED.reduce((n, d) => n + 1 + d.alts.length + d.ok.length + d.no.length, 0)} forms)` + list(mp));

// ---- practice set
const ps = app.pickQuestions(U[0].questionPool);
ok(U.every(u => { const p = app.pickQuestions(u.questionPool); return p.length === 15 && L.every((l, k) => p.filter(q => q.s === l).length === [5, 5, 3, 2][k]); }) && ps.length === 15 && app.levelLabel("A") === "Section A" && app.levelLabel("D") === "Section D", "practice set of each of the 22 units: 5 A + 5 B + 3 C + 2 D = 15, labelled Section A-D");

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
const S4Q = load(fs.readFileSync(path.join(ROOT, "content", "s4.js"), "utf8")).units.flatMap(u => u.questionPool);   // PR 3 (owner): s4 questions too
const y9q = [...app.Y9_CHAPTERS.flatMap(c => c.questionPool), ...app.ASSESSMENT, ...S4Q];
const dupProblems = qs => { const pr = []; qs.forEach(x => y9q.forEach(o => { if (nearDup(x, o) != null) pr.push(`${x.id} ~ ${o.id || "bank"} "${String(o.q).slice(0, 40)}"`); })); return pr; };
// Owner review (PR #48): the 3 questions that repeated a Year 9 or ability test question were replaced, so there is no exception any more:
// every y10 question must be new.
const newDups = qs => dupProblems(qs);
ok(!newDups(Q).length, `no y10 question is a near-duplicate of one of the ${y9q.length} Year 9 Practice, ability test and s4 questions (no exception)` + list(newDups(Q)));
const dupInside = qs => { const pr = []; qs.forEach((x, i) => qs.forEach((o, j) => { if (j > i && nearDup(x, o) != null) pr.push(`${x.id} ~ ${o.id}`); })); return pr; };
ok(!dupInside(Q).length, "no y10 question is a near-duplicate of another y10 question" + list(dupInside(Q)));

// ---- no card uses the same example as a Practice question of its unit
const nums = s => (plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").match(/\d+(?:\.\d+)?/g) || []).map(Number);
// the one listed pair (PR 7b): the approved card "Composite functions" writes the general notation f(g(x)) = (x + 5)², and question 42 of unit 120 asks "Find f(g(x))"; the functions and numbers differ (f(x) = x², g(x) = x + 5 against f(x) = x² + 1, g(x) = x − 3), so it is no copy
const CARD_PAIR_OK = [["Composite functions", "f(g(x))"]];
const cardProblems = units => { const pr = [];
  units.forEach(u => u.concepts.forEach(k => { const w = (k.detail.match(/<div class="worked">([\s\S]*?)<\/div>/) || [, ""])[1];
    w.split("\n").map(l => l.trim()).filter(Boolean).forEach(line => { const prob = line.replace(/:$/, "").split("=")[0], expr = squash(prob);
      if (expr.length >= 5) u.questionPool.forEach(q => { if (squash(q.q).includes(expr) && !CARD_PAIR_OK.some(([title, e]) => title === k.title && e === expr)) pr.push(`${k.title}: "${line}" is in a question`); });
      const ln = nums(prob).sort((a, b) => a - b).join(","); if (nums(prob).length >= 4) u.questionPool.forEach(q => { if (nums(q.q).sort((a, b) => a - b).join(",") === ln) pr.push(`${k.title}: the numbers of "${line}" are those of a question`); }); }); }));
  return [...new Set(pr)]; };
ok(!cardProblems(U).length, "no card's worked example is a Practice question of its unit (the expression of a worked line is not in a question, and no question has its numbers)" + list(cardProblems(U)));

// ---- review fixes (PR #50): question 80's angle at B is labelled "?" (not "B"); question 21 (the tank) has no figure
{ const q80 = Q.find(q => q.id === NEW100[79].id), q21 = Q.find(q => q.id === NEW100[20].id);
  ok(q80.fig.angs.ABC.l === "?" && q80.fig.angs.BAC.l === "70°" && /^In △ABC, a = 12 cm, A = 70° and b = 9 cm\. Find B/.test(q80.q), "question 80: the angle at B is labelled \"?\", the angle at A \"70°\"; the question text is unchanged");
  ok(!("fig" in q21) && /diameter 2\.4 m/.test(q21.q) && q21.id === "y10-0l4783g", "question 21 (the water tank): no figure, same text and ID"); }
// ---- review fixes: the multiple-choice tip names the last letter shown; a 5-option card is byte for byte as main draws it; a letter with no option does nothing
{ const q4 = Q.find(q => q.mc), q5 = { ...q4, id: "y10-fx5", mc: [...q4.mc, "none of these"] };
  const c4 = app.mcCard(q4, 0), c5 = app.mcCard(q5, 0);
  ok(/\(or press A–D\)/.test(c4) && !/A–E/.test(c4) && /\(or press A–E\)/.test(c5), "multiple choice tip: a 4-option card says A–D, a 5-option card says A–E");
  let MAIN = null; try { MAIN = require("child_process").execSync("git show main:index.html", { cwd: ROOT, maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString(); } catch (e) { MAIN = null; }
  if (!MAIN) ok(true, "no main branch to compare with here: the 5-option card comparison is skipped");
  else { const mc = [...MAIN.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
    const old = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", mc + ";return {mcCard};")(document, { getItem: k => store[k] ?? null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });
    const five = [...app.QBYID.values()].length ? [{ ...q5 }, { ...q5, q: "Which is true? <b>x</b> &amp; y", s: "C" }] : [];
    ok(five.every((q, i) => app.mcCard(q, i) === old.mcCard(q, i)), "a 5-option multiple-choice card (s2, s3, oc style) is byte for byte as main draws it"); }
  app.CQ = [q4]; app.SC = {}; app.TR = {}; app.HN = {}; app.mcKey({ key: "e", preventDefault() {} }, 0);
  ok(app.SC[0] === undefined, "pressing E on a 4-option card does nothing (no answer is marked)");
  const g = "ABCD"[(["ABCD".indexOf(q4.a)] * 1 + 1) % 4]; app.mcKey({ key: g.toLowerCase(), preventDefault() {} }, 0);
  ok(app.SC[0] === false, "pressing a letter that exists (a wrong one) on a 4-option card still marks it");
  app.CQ = [q5]; app.SC = {}; app.TR = {}; app.HN = {}; app.mcKey({ key: "e", preventDefault() {} }, 0);
  ok(app.SC[0] !== undefined, "pressing E on a 5-option card still answers"); }

// ---- deliberate faults: each must make its check fail
const clone = o => JSON.parse(JSON.stringify(o));
{ const u = clone(U); u[0].questionPool[8].a = "9129.34"; u[0].questionPool[8].alts = ["$9129.34"];
  ok(markProblems(u, APPROVED).length > 0, "deliberate fault: a wrong stored answer is caught (an approved form is no longer right)"); }
{ const u = clone(U); u[1].questionPool[0].q = "Simplify √73."; ok(idProblems(u, APPROVED).length > 0, "deliberate fault: a changed question text (its ID no longer matches) is caught"); }
{ const u = clone(U); u[1].questionPool[1].id = u[1].questionPool[0].id; ok(idProblems(u, APPROVED).length > 0, "deliberate fault: a repeated ID is caught"); }
{ const u = clone(U), y = app.Y9_CHAPTERS[2].questionPool[0]; u[0].questionPool[0].q = y.q; ok(newDups(u.flatMap(x => x.questionPool)).length > 0, "deliberate fault: a copy of another Year 9 Practice question (not a listed pair) is caught"); }
{ const u = clone(U), q = u[0].questionPool[0]; u[0].concepts[0].detail = u[0].concepts[0].detail.replace(/<div class="worked">/, `<div class="worked">${q.q.replace(/[.?]$/, "")}:\n`); ok(cardProblems(u).length > 0, "deliberate fault: a card whose worked example is a Practice question is caught"); }
{ const bad = APPROVED.map(d => ({ ...d })); bad[0].no = ["91"]; ok(markProblems(U, bad).length > 0, "deliberate fault: a \"no\" form that is accepted is caught"); }
{ const u = clone(rawUnits), k = u[0].concepts[1]; k.detail = k.detail.replace("3514.98", "3515.98"); ok(cardProblemsApproved(u).length > 0, "deliberate fault: a changed step line is caught"); }
{ const u = clone(rawUnits), k = u[1].concepts[1]; k.figs[0].cells[1] = "√14"; ok(cardProblemsApproved(u).length > 0, "deliberate fault: a changed figure is caught"); }
{ const u = clone(rawUnits), k = u[0].concepts[0]; k.summary += "!"; ok(cardProblemsApproved(u).length > 0, "deliberate fault: a changed summary of an unchanged card is caught"); }
{ const u = clone(rawUnits), k = u[0].concepts[1]; k.detail = k.detail.replace('<div class="tip">', '<a class="vid" href="https://www.youtube.com/watch?v=FZBxvzAaGy4" target="_blank" rel="noopener"><span aria-hidden="true">▶</span><span><b>x</b><small>y · 1:00 · optional, opens YouTube</small></span></a><div class="tip">'); ok(structureProblems(u).length > 0, "deliberate fault: a video link before the tip is caught"); }
{ const u = clone(rawUnits); u[2].questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count is caught"); }
{ const u = clone(rawUnits); u[6].questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 7 (A10 B10 C7 D6) is caught"); }
{ const u = clone(rawUnits); u[5].questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 6 (A10 B10 C7 D6) is caught"); }
const u108 = u => u.find(x => x.id === 108);   // the first Extension unit; 113, 117 and 120 follow it, the last of the 22 units
{ const u = clone(rawUnits); u108(u).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 108 (A5 B5 C4 D3) is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 11).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 11 (A10 B10 C7 D6) is caught"); }
{ const u = clone(rawUnits); const q = u.find(x => x.id === 11).questionPool.find(q => q.mc); q.a = q.a === "A" ? "B" : "A"; ok(mcProblems(u).length > 0, "deliberate fault: a keyed letter that does not match the hint in unit 11 is caught"); }
{ const u = clone(rawUnits); u108(u).questionPool.find(q => q.a === "C").a = "A"; ok(mcProblems(u).length > 0, "deliberate fault: a wrong key count in unit 108 (A5 B4 C4 D4) is caught"); }
{ const u = clone(rawUnits); const q = u108(u).questionPool[0]; q.a = q.a === "B" ? "C" : "B"; ok(mcProblems(u).length > 0, "deliberate fault: a keyed letter that does not match the hint is caught"); }
{ const u = clone(rawUnits); u108(u).questionPool[1].mc[0] = u108(u).questionPool[1].mc[1]; ok(mcProblems(u).length > 0, "deliberate fault: two equal options are caught"); }
{ const u = clone(rawUnits); u[7].ext = true; ok(structureProblems(u).length > 0, "deliberate fault: the Extension flag on a review unit is caught"); }
{ const u = clone(rawUnits); delete u[6].questionPool[9].fig; ok(structureProblems(u).length > 0, "deliberate fault: the graph question without its figure is caught"); }
{ const u = clone(rawUnits); delete u[6].questionPool[3].kind; ok(structureProblems(u).length > 0, "deliberate fault: the word question without kind is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 18).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 18 (A10 B10 C7 D6) is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 17).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 17 (A10 B10 C7 D6) is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 19).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 19 (A10 B10 C7 D6) is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 20).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 20 (A10 B10 C7 D6) is caught"); }
{ const u = clone(rawUnits); const q = u.find(x => x.id === 17).questionPool.find(q => q.mc); q.a = q.a === "A" ? "B" : "A"; ok(mcProblems(u).length > 0, "deliberate fault: a keyed letter that does not match the hint in unit 17 is caught"); }
{ const u = clone(rawUnits); const q = u.find(x => x.id === 20).questionPool.find(q => q.mc); q.mc[0] = q.mc[1]; ok(mcProblems(u).length > 0, "deliberate fault: two equal options in unit 20 are caught"); }
{ const u = clone(rawUnits); delete u.find(x => x.id === 19).questionPool[0].kind; ok(structureProblems(u).length > 0, "deliberate fault: the word question of unit 19 without kind is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 113).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 113 (A5 B5 C4 D3) is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 117).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 117 (A5 B5 C4 D3) is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 120).questionPool[0].s = "B"; ok(structureProblems(u).length > 0, "deliberate fault: a wrong level count in unit 120 (A5 B5 C4 D3) is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 113).num = "Unit 13"; ok(structureProblems(u).length > 0, "deliberate fault: Unit 13 Ext without Ext is caught"); }
{ const u = clone(rawUnits); delete u.find(x => x.id === 117).ext; ok(structureProblems(u).length > 0, "deliberate fault: an Extension unit without ext: true (unit 117) is caught"); }
{ const u = clone(rawUnits); const q = u.find(x => x.id === 113).questionPool.find(q => q.mc); q.a = q.a === "A" ? "B" : "A"; ok(mcProblems(u).length > 0, "deliberate fault: a keyed letter that does not match the hint in unit 113 is caught"); }
{ const u = clone(rawUnits); const q = u.find(x => x.id === 117).questionPool.find(q => q.mc); q.mc[0] = q.mc[1]; ok(mcProblems(u).length > 0, "deliberate fault: two equal options in unit 117 are caught"); }
{ const u = clone(rawUnits); const q = u.find(x => x.id === 120).questionPool.find(q => q.mc); q.a = q.a === "B" ? "C" : "B"; ok(mcProblems(u).length > 0, "deliberate fault: a keyed letter that does not match the hint in unit 120 is caught"); }
{ const u = clone(rawUnits); u.find(x => x.id === 113).questionPool[0].fig.on.P = 70; ok(fig7bProblems(u).length > 0, "deliberate fault: a circle-geometry point moved off its approved angle (unit 113) is caught"); }
{ const u = clone(rawUnits); delete u.find(x => x.id === 113).questionPool[4].fig; ok(fig7bProblems(u).length > 0, "deliberate fault: a circle-geometry question without its figure is caught"); }
{ const u = clone(rawUnits); u.splice(8, 0, { ...clone(u[4]), id: 13, num: "Unit 13", title: "Fixture" }); ok(structureProblems(u).length > 0, "deliberate fault: a Unit 13 (not in the course) is caught"); }
{ const t = FILE.replace('"s":"A"', '"tag":"Core","s":"A"'); ok(/"(tag|ok|no)"\s*:/.test(t), "deliberate fault: a tag in the content file is caught by the field check"); }
done();
