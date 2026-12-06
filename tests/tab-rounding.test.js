// fix/tab-switch-and-rounding: switching tabs keeps the practice set; the rounding instruction is followed;
// Ch 19 median tip and the Ch 10 note on the home page.
// Usage: node tab-rounding.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); console.log((c ? "PASS " : "FAIL ") + m); };
let NOW = Date.parse("2026-12-05T01:00:00Z");
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(NOW); } static now() { return NOW; } }

function boot() {
  const raw = {}, store = {};
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", disabled: false, className: "",
    classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const appended = [];
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    body: { appendChild() {} } };
  raw.chapterGrid = Object.assign(el("chapterGrid"), { appendChild: n => appended.push(n) });
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  const api = "{CHAPTERS,isCorrect,maxPlaces:typeof maxPlaces==='function'?maxPlaces:()=>undefined,openChapter,switchTab,regenQuestions,checkAnswer,renderHome,isProof," +
    "get scores(){return scores},get la(){return lastAnswers},get cqs(){return currentQuestions},get today(){return history[sydneyDate()]||0}}";
  const app = new Function("document", "localStorage", "firebase", "Date", "window", "navigator", "console", code + ";return " + api + ";")(
    document, localStorage, undefined, FakeDate, { scrollTo() {}, isSecureContext: false }, {}, { log() {}, warn() {}, error() {} });
  return { app, els: new Proxy(raw, { get: (t, k) => el(k) }), appended };
}

// ---- 1. Tab switch keeps the set
{
  const { app, els } = boot();
  const ch = app.CHAPTERS.find(c => c.id === 5);
  app.openChapter(ch);
  const set = app.cqs.map(q => q.q);
  ok(set.length === 15 && els.tabPractice.innerHTML.includes("qi_0"), "opening a chapter builds the practice set straight away");
  ok(els.tabSummary.innerHTML.includes("Key Concepts"), "opening a chapter builds the Summary");
  const idx = app.cqs.map((q, i) => i).filter(i => !app.isProof(app.cqs[i])).slice(0, 4);
  // 3 right, 1 wrong
  idx.slice(0, 3).forEach(i => { els["qi_" + i].value = app.cqs[i].a; app.checkAnswer(i); });
  els["qi_" + idx[3]].value = "999wrong"; app.checkAnswer(idx[3]);
  const before = { scores: JSON.stringify(app.scores), la: JSON.stringify(app.la), today: app.today };
  ok(before.today === 3 && idx.slice(0, 3).every(i => app.scores[i] === true) && app.scores[idx[3]] === false, "3 right and 1 wrong recorded; Today = 3");
  els.tabPractice.innerHTML += "<!--marker-->"; els.tabSummary.innerHTML += "<!--marker-->";
  app.switchTab("summary"); app.switchTab("practice"); app.switchTab("summary"); app.switchTab("practice");
  ok(JSON.stringify(app.cqs.map(q => q.q)) === JSON.stringify(set), "switching tabs keeps the same 15 questions");
  ok(els.tabPractice.innerHTML.endsWith("<!--marker-->"), "switching tabs does not rebuild the Practice tab (inputs and ticks stay)");
  ok(els.tabSummary.innerHTML.endsWith("<!--marker-->"), "switching tabs does not rebuild the Summary");
  ok(JSON.stringify(app.scores) === before.scores, "switching tabs keeps the set score");
  ok(JSON.stringify(app.la) === before.la, "switching tabs keeps the last wrong answers (for disputes)");
  ok(app.today === 3, "switching tabs does not change Today");
  idx.slice(0, 3).forEach(i => app.checkAnswer(i));
  ok(app.today === 3, "re-checking correct answers after a tab switch does not add to Today");
  els["qi_" + idx[3]].value = app.cqs[idx[3]].a; app.checkAnswer(idx[3]); app.checkAnswer(idx[3]);
  ok(app.today === 3, "fixing the wrong answer adds nothing to Today (not first try)");
  // regen
  app.regenQuestions();
  ok(Object.keys(app.scores).length === 0 && !els.tabPractice.innerHTML.endsWith("<!--marker-->"), "New Questions builds a fresh set and resets the set score");
  ok(app.today === 3, "New Questions does not change Today");
  ok(app.cqs.length === 15, "New Questions gives a full set of 15");
  // re-open the chapter: new set
  app.openChapter(ch);
  ok(Object.keys(app.scores).length === 0 && app.today === 3, "opening the chapter again starts a new set and keeps Today");
}

// ---- 2. Rounding instruction
{
  const { app } = boot();
  const R = (u, a, q, alts) => ok(app.isCorrect(u, { a, q, alts }), `CORRECT "${u}" for "${a}" (${q})`);
  const W = (u, a, q, alts) => ok(!app.isCorrect(u, { a, q, alts }), `WRONG "${u}" for "${a}" (${q})`);
  W("56.3", "56°", "Find θ to the nearest degree if tan θ = 1.5.", ["56"]);
  W("56.3°", "56°", "Find θ to the nearest degree if tan θ = 1.5.", ["56"]);
  R("56", "56°", "Find θ to the nearest degree if tan θ = 1.5.", ["56"]);
  R("56°", "56°", "Find θ to the nearest degree if tan θ = 1.5.", ["56"]);
  W("43.96", "44.0", "Find the circumference of a circle radius 7 cm. (π≈3.14, 1 d.p.)", ["44", "44.0 cm"]);
  R("44", "44.0", "Find the circumference of a circle radius 7 cm. (π≈3.14, 1 d.p.)", ["44", "44.0 cm"]);
  R("44.0", "44.0", "Find the circumference of a circle radius 7 cm. (π≈3.14, 1 d.p.)", ["44", "44.0 cm"]);
  R("44.0 cm", "44.0", "Find the circumference of a circle radius 7 cm. (π≈3.14, 1 d.p.)", ["44", "44.0 cm"]);
  W("1715.6", "1716", "Horizontal distance (to the nearest metre)?", ["1716 m"]);
  W("1716.0", "1716", "Horizontal distance (to the nearest metre)?", ["1716 m"]);
  R("1716 m", "1716", "Horizontal distance (to the nearest metre)?", ["1716 m"]);
  W("12.345", "12.35", "Give the answer correct to 2 d.p.");
  R("12.35", "12.35", "Give the answer correct to 2 d.p.");
  W("x = 2.236", "x = 2.24", "Solve, correct to 2 d.p.");
  R("x=2.24", "x = 2.24", "Solve, correct to 2 d.p.");
  W("3.14", "$3", "Round to the nearest dollar.");
  W("12.346", "12.35", "Give your answer to the nearest cent.");
  R("12.35", "12.35", "Give your answer to the nearest cent.");
  W("2.25", "2.3", "to the nearest tenth");
  R("6.0", "6", "Find the mean.");                       // no precision asked: same value is fine
  R("0.33", "1/3", "Write 1/3 as a decimal.");            // fraction rule unchanged
  const mp = { "correct to 2 d.p.": 2, "(π≈3.14, 1 d.p.)": 1, "two decimal places": 2, "to the nearest metre": 0, "nearest degree": 0,
    "nearest whole number": 0, "nearest cent": 2, "nearest tenth": 1, "nearest 0.01": 2, "approximately": null, "3 s.f.": null, "Find the mean.": null };
  Object.entries(mp).forEach(([t, v]) => ok(app.maxPlaces(t) === v, `maxPlaces("${t}") = ${v}`));
  // every stored answer and alternative follows its own question's rule
  const all = app.CHAPTERS.flatMap(c => c.questionPool).filter(q => !app.isProof(q));
  const breaks = [];
  all.forEach(q => { const mx = app.maxPlaces(q.q); if (mx == null) return;
    [q.a, ...(q.alts || [])].forEach(a => { if ((String(a).match(/\d*\.\d+/g) || []).some(n => n.split(".")[1].length > mx)) breaks.push(`${q.ch}: ${a}`); }); });
  ok(breaks.length === 0, `no stored answer or alternative has more decimal places than its question asks for (${breaks.join("; ") || "none"})`);
  ok(all.every(q => [q.a, ...(q.alts || [])].every(a => app.isCorrect(a, q))), `every stored answer and alternative is still accepted (${all.length} questions)`);
}

// ---- 2b. Alternatives with FEWER decimal places than asked were removed: each is now wrong, the stored answer is right
{
  const { app } = boot();
  const all = app.CHAPTERS.flatMap(c => c.questionPool).filter(q => !app.isProof(q));
  const find = t => all.find(q => q.ch === 13 && q.q.includes(t));
  [["A ladder makes 65° with the ground", ["5.0", "5"], ["4.97", "4.97 m"]],
   ["Find angle θ when opposite = 9 and hypotenuse = 15", ["36.9°", "37°", "36.9", "37"], ["36.87°", "36.87"]],
   ["Angle of elevation to top of 30 m flagpole", ["36.9°", "36.9"], ["36.87°", "36.87"]],
   ["A ramp is 6 m long and rises 2 m", ["19.5°", "19.5"], ["19.47°", "19.47"]],
   ["Triangle sides 5, 7, 8. Find the largest angle", ["81.8°", "82°", "81.8"], ["81.79°", "81.79"]]].forEach(([t, wrong, right]) => {
    const q = find(t);
    ok(!!q, `found Ch 13 question "${t}"`); if (!q) return;
    wrong.forEach(w => ok(!app.isCorrect(w, q), `WRONG "${w}" for "${t}" (fewer places than asked)`));
    right.forEach(r => ok(app.isCorrect(r, q), `CORRECT "${r}" for "${t}"`));
  });
  // no stored alternative anywhere has fewer places than asked, unless it is the same value ("44" for "44.0", "9.9" for "9.90")
  const places = s => Math.max(0, ...(String(s).match(/\d+(?:\.\d+)?/g) || []).map(n => (n.split(".")[1] || "").length));
  const fewer = [];
  all.forEach(q => { const mx = app.maxPlaces(q.q); if (mx == null) return;
    (q.alts || []).forEach(a => { if (!/\d/.test(a) || /√|π/.test(a)) return;
      if (places(a) < mx && !app.isCorrect(a, { a: q.a })) fewer.push(`${q.ch}: ${a} for ${q.a}`); }); });
  ok(fewer.length === 0, `no alternative has fewer decimal places than asked, unless it equals the answer (${fewer.join("; ") || "none"})`);
  // same-value forms with fewer places are still fine
  const q9 = find("adjacent 7") || all.find(q => q.a === "9.90");
  ok(q9 && app.isCorrect("9.9", q9) && app.isCorrect("9.90", q9), `"9.9" and "9.90" both right for 9.90 (same value)`);
}

// ---- 3. Content
{
  const { app, appended } = boot();
  const c19 = JSON.stringify(app.CHAPTERS.find(c => c.id === 19).concepts);
  ok(c19.includes("The median of an even number of data points is the average of the two middle values"), "Ch 19 tip: median of an even number of data points");
  ok(!/EVEN many/.test(c19), "Ch 19: old wording gone");
  app.renderHome();
  const i = appended.findIndex(n => n.className === "ch-note");
  ok(i >= 0 && appended[i].textContent === "Ch 10 (Review and problem-solving) has no page of its own. Its questions are mixed into Ch 1–9, marked “Ch 10 review”.", "home: note about Ch 10");
  ok(i > 0 && /Ch 9</.test(appended[i - 1].innerHTML) && /Ch 11</.test(appended[i + 1].innerHTML), "home: the note sits between the Ch 9 and Ch 11 cards");
  ok(app.CHAPTERS.map(c => c.num).join(",").includes("Ch 9,Ch 11"), "textbook chapter numbers kept (Ch 9 then Ch 11)");
}

console.log(`tab and rounding tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
