// feature/review-chapter-questions: questions in the style of textbook Ch 10 and Ch 20 (Review and problem-solving)
// mixed into the chapters they review, labelled "Ch 10 review" / "Ch 20 review"; home notes after Ch 9 and Ch 19.
// Usage: node review-questions.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); console.log((c ? "PASS " : "FAIL ") + m); };
const NOTE10 = "Ch 10 (Review and problem-solving) has no page of its own. Its questions are mixed into Ch 1–9, marked “Ch 10 review”.";
const NOTE20 = "Ch 20 (Review and problem-solving) has no page of its own. Its questions are mixed into Ch 11–19, marked “Ch 20 review”.";

function boot() {
  const raw = {}, store = {}, appended = [];
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", disabled: false, className: "",
    classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    body: { appendChild() {} } };
  raw.chapterGrid = Object.assign(el("chapterGrid"), { appendChild: n => appended.push(n) });
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  const api = "{CHAPTERS,isCorrect,isProof,pickQuestions,buildQuestions,renderHome,checkAnswer,set cq(v){currentQuestions=v},get today(){return history[sydneyDate()]||0}}";
  const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", code + ";return " + api + ";")(
    document, localStorage, undefined, { scrollTo() {}, isSecureContext: false }, {}, { log() {}, warn() {}, error() {} });
  return { app, els: new Proxy(raw, { get: (t, k) => el(k) }), appended };
}

const { app, els, appended } = boot();
const rv = app.CHAPTERS.flatMap(c => c.questionPool.filter(q => q.rv).map(q => ({ ...q, ch: c.id })));

// ---- 1. Where the questions are
ok(rv.length === 69, `69 review questions in all (${rv.length})`);
ok(rv.every(q => q.rv === 10 || q.rv === 20), "every review question comes from Ch 10 or Ch 20");
ok(rv.every(q => (q.rv === 10) === (q.ch <= 9)), "Ch 10 questions only in Ch 1–9, Ch 20 questions only in Ch 11–19");
for (const c of app.CHAPTERS) {
  const mine = rv.filter(q => q.ch === c.id);
  ok(mine.length >= 3 && mine.some(q => q.s === "C" || q.s === "D"),
    `${c.num}: ${mine.length} review questions, with at least one problem-solving (C or D)`);
}
ok(new Set(rv.map(q => q.ch + "|" + q.q)).size === rv.length, "no review question appears twice");
const ids = app.CHAPTERS.flatMap(c => c.questionPool.map(q => q.id));
ok(new Set(ids).size === ids.length, `all ${ids.length} question IDs are unique`);

// ---- 2. Both directions: right answers pass, wrong answers fail
const plain = rv.filter(q => !app.isProof(q));
const accepted = plain.filter(q => [q.a, ...(q.alts || [])].every(x => app.isCorrect(x, q)));
ok(accepted.length === plain.length, `every review answer and alternative is accepted (${accepted.length}/${plain.length})`);
const rejected = plain.filter(q => !app.isCorrect("999", q) && !app.isCorrect("", q));
ok(rejected.length === plain.length, `"999" and an empty answer are wrong for every review question (${rejected.length}/${plain.length})`);
const W = (start, wrong) => { const q = rv.find(z => z.q.startsWith(start)); ok(q && wrong.every(x => !app.isCorrect(x, q)), `wrong for "${start}…": ${wrong.join(", ")}`); };
const R = (start, right) => { const q = rv.find(z => z.q.startsWith(start)); ok(q && right.every(x => app.isCorrect(x, q)), `right for "${start}…": ${right.join(", ")}`); };
W("Write x² + 8x + 3", ["x^2+8x+3", "(x+4)^2+13", "(x+4)^2-19"]);           R("Write x² + 8x + 3", ["(x+4)^2-13"]);
W("Expand and simplify (x + 6)²", ["(x+6)^2-(x-2)^2", "16x-32", "8x+32"]);    R("Expand and simplify (x + 6)²", ["16x+32", "32+16x"]);
W("Make n the subject", ["n=(l-a)/d", "(l+a)/d+1"]);                          R("Make n the subject", ["n = 1 + (l - a)/d", "(l-a+d)/d"]);
W("A plane flies 300 km", ["229.81", "230", "229.9"]);                        R("A plane flies 300 km", ["229.8", "229.8 km"]);
W("A straight road rises", ["52.3", "53"]);                                   R("A straight road rises", ["52", "52 m"]);
W("Solve 6x² − x − 2", ["2/3", "-2/3 or 1/2"]);                               R("Solve 6x² − x − 2", ["-1/2 or 2/3", "x=-0.5 or x=2/3"]);
W("Solve 1 − 4x", ["x>=-4", "x<=4"]);                                         R("Solve 1 − 4x", ["x<=-4", "-4>=x"]);
W("A worker earns", ["A"]);                                                   R("A worker earns", ["B", "offer B"]);
W("The lines y = 2x − k", ["m=2, k=1"]);                                      R("The lines y = 2x − k", ["k=2, m=1"]);
W("Factorise by grouping: 6ab", ["6ab+9b-4a-6", "(2a-3)(3b+2)"]);              R("Factorise by grouping: 6ab", ["(3b-2)(2a+3)"]);
ok(rv.filter(q => app.isProof(q)).length === 1 && rv.find(q => app.isProof(q)).ch === 7, "one review proof (Ch 7), shown as a proof card");

// ---- 3. Practice sets include them, with the label
let seen = 0; const chs = new Set();
for (const c of app.CHAPTERS) for (let i = 0; i < 40; i++) { const set = app.pickQuestions(c.questionPool); const n = set.filter(q => q.rv).length; seen += n; if (n) chs.add(c.id); }
ok(chs.size === 18, `review questions turn up in Practice sets of all 18 chapters (${chs.size})`);
const c3 = app.CHAPTERS.find(c => c.id === 3), q3 = c3.questionPool.find(q => q.rv), o3 = c3.questionPool.find(q => !q.rv);
if (!q3) { ok(false, "review questions present (none found: stopping)"); console.log(`RESULT ${pass}/${pass + fail}`); process.exit(1); }
app.cq = [q3, o3]; app.buildQuestions();
const html = els.tabPractice.innerHTML;
ok(/Q1 · Section [A-D] · Ch 10 review</.test(html), "a Ch 10 question card is labelled “Ch 10 review”");
ok(/Q2 · Section [A-D]</.test(html) && (html.match(/review</g) || []).length === 1, "a normal question has no review label");
const c13 = app.CHAPTERS.find(c => c.id === 13), q13 = c13.questionPool.find(q => q.rv);
app.cq = [q13]; app.buildQuestions();
ok(/Q1 · Section [A-D] · Ch 20 review</.test(els.tabPractice.innerHTML), "a Ch 20 question card is labelled “Ch 20 review”");
const p7 = app.CHAPTERS.find(c => c.id === 7).questionPool.find(q => q.rv && app.isProof(q));
app.cq = [p7]; app.buildQuestions();
ok(/· Ch 10 review · Proof</.test(els.tabPractice.innerHTML), "the review proof card is labelled too");
app.cq = [q3]; app.buildQuestions(); els.qi_0.value = q3.a; app.checkAnswer(0);
ok(app.today === 1 && els.qf_0.innerHTML === "✅ Correct!", "a review question counts toward Today like any other");

// ---- 4. Home notes
appended.length = 0; app.renderHome();
const notes = appended.map((n, i) => ({ n, i })).filter(x => x.n.className === "ch-note");
ok(notes.length === 2, `two notes on the home page (${notes.length})`);
const n10 = notes.find(x => x.n.textContent === NOTE10), n20 = notes.find(x => x.n.textContent === NOTE20);
ok(n10 && /Ch 9</.test(appended[n10.i - 1].innerHTML) && /Ch 11</.test(appended[n10.i + 1].innerHTML), "Ch 10 note sits between the Ch 9 and Ch 11 cards");
ok(n20 && /Ch 19</.test(appended[n20.i - 1].innerHTML) && n20.i === appended.length - 1, "Ch 20 note sits after the Ch 19 card, at the end");
ok(!h.includes("is a review chapter in the textbook and is not included"), "old Ch 10 note wording is gone");
ok(app.CHAPTERS.length === 18 && !app.CHAPTERS.some(c => c.id === 10 || c.id === 20), "still 18 chapter pages; no Ch 10 or Ch 20 page");

console.log(`review question tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
