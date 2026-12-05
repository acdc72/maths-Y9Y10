// fix/hint-and-nav: an answer after its hint was opened does not count toward Today (proofs excepted); updated note.
// Usage: node hint-nav.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); console.log((c ? "PASS " : "FAIL ") + m); };
let NOW = Date.parse("2026-12-05T01:00:00Z");
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(NOW); } static now() { return NOW; } }
const NOTE = "Only first-try correct answers without a hint count toward the daily goal.";
const HINT_FB = "✅ Correct! (Answers after a hint don't count toward today's goal.)";

function boot(store = {}) {
  const raw = {};
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", disabled: false,
    classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }), body: { appendChild() {} } };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  const api = "{CHAPTERS,isProof,checkAnswer,selfMark,showHint,showAllHints,buildQuestions,openReview,renderToday,renderMe," +
    "set cq(v){currentQuestions=v},get cqs(){return currentQuestions},get scores(){return scores},get today(){return history[sydneyDate()]||0},get s(){return snapshot()}}";
  const app = new Function("document", "localStorage", "firebase", "Date", "window", "navigator", "console", code + ";return " + api + ";")(
    document, localStorage, undefined, FakeDate, { scrollTo() {}, isSecureContext: false }, {}, { log() {}, warn() {}, error() {} });
  return { app, els: new Proxy(raw, { get: (t, k) => el(k) }) };
}
const plain = app => app.CHAPTERS.flatMap(c => c.questionPool).filter(q => !app.isProof(q));
const answer = (app, els, i, v) => { els["qi_" + i].value = v; app.checkAnswer(i); };
const score = app => Object.values(app.scores).filter(Boolean).length;

// ---- Show hint
let { app, els } = boot();
let qs = plain(app).slice(0, 6); app.cq = qs; app.buildQuestions();
answer(app, els, 0, qs[0].a);
ok(app.today === 1 && els.qf_0.innerHTML === "✅ Correct!", "no hint, right first time: Today +1");
app.showHint(1); answer(app, els, 1, qs[1].a);
ok(app.today === 1, "Show hint, then right: Today +0");
ok(app.scores[1] === true && score(app) === 2, "Show hint, then right: still counts in the set score");
ok(els.qf_1.innerHTML === HINT_FB, "Show hint, then right: hint feedback line");
answer(app, els, 2, "999"); app.showHint(2); answer(app, els, 2, qs[2].a);
ok(app.today === 1 && els.qf_2.innerHTML === HINT_FB, "wrong, then hint, then right: Today +0, hint feedback");
answer(app, els, 3, qs[3].a); app.showHint(3);
ok(app.today === 2 && els.qf_3.innerHTML === "✅ Correct!", "hint opened after a correct answer: still counted (+1), feedback unchanged");
app.checkAnswer(1); app.checkAnswer(1);
ok(app.today === 2, "re-checking a hinted correct answer adds nothing");

// ---- All Hints
({ app, els } = boot());
qs = plain(app).slice(10, 15); app.cq = qs; app.buildQuestions();
answer(app, els, 0, qs[0].a);
app.showAllHints();
qs.forEach((q, i) => i && answer(app, els, i, q.a));
ok(app.today === 1, "All Hints: only the answer given before it counts (Today 1)");
ok(score(app) === 5, "All Hints: every correct answer still counts in the set score (5)");
ok([1, 2, 3, 4].every(i => els["qf_" + i].innerHTML === HINT_FB), "All Hints: hint feedback on each later answer");

// ---- a new set starts without hints
app.cq = plain(app).slice(20, 22); app.buildQuestions(); answer(app, els, 0, app.cqs[0].a);
ok(app.today === 2, "a new set starts with no hints opened: right first time counts");

// ---- proofs are not affected
({ app, els } = boot());
const pf = app.CHAPTERS.flatMap(c => c.questionPool).filter(q => app.isProof(q)).slice(0, 2);
app.cq = pf; app.buildQuestions();
app.showHint(0); app.selfMark(0, true);
ok(app.today === 1 && els.qf_0.textContent === "✅ Marked as correct.", "proof: opening the model proof then I got it → +1");
app.showAllHints(); app.selfMark(1, true);
ok(app.today === 2, "proof: All Hints then I got it → +1");

// ---- Review mistakes sets
({ app, els } = boot());
qs = plain(app).slice(30, 32); app.cq = qs; app.buildQuestions();
answer(app, els, 0, "999"); answer(app, els, 1, "999");
app.openReview(null);
const i0 = app.cqs.findIndex(q => q.id === qs[0].id), i1 = app.cqs.findIndex(q => q.id === qs[1].id);
app.showHint(i0); answer(app, els, i0, qs[0].a); answer(app, els, i1, qs[1].a);
ok(app.today === 1 && els["qf_" + i0].innerHTML === HINT_FB, "Review mistakes: hint then right → +0; without hint → +1");
ok(!!app.s.mistakes[qs[0].id], "Review mistakes: a hinted correct answer still updates the book as before");

// ---- notes
({ app, els } = boot()); app.renderToday(); app.renderMe();
ok(els.todayBox.innerHTML.includes(NOTE), "Today bar note: " + NOTE);
ok(els.meView.innerHTML.includes(NOTE), "Me panel note: " + NOTE);
ok(!/count toward the daily goal\.<\/div>/.test(els.todayBox.innerHTML.replace(NOTE, "")), "old note wording gone");

// ---- nav markup (layout is checked in the browser suite)
ok(/class="nav-logo" title="Year 9 Review">📐<span class="nav-logo-text"> Year 9 Review<\/span>/.test(h), "nav logo text in its own span (icon kept)");
ok(/@media\(max-width:389px\)\{\.nav\.nav-sub \.nav-logo-text\{display:none;\}\}/.test(h), "below 390px, screens with the Home button show the logo icon only");

console.log(`hint and nav tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
