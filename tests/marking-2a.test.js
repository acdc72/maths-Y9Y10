// Phase 2a marking (docs/marking-2a.md): the shared marking fixes (letter and factor orders, π forms, more units) and the
// new answer types set by a field on the question (mixed, simplest, form, kind 'word', kind 'time', mc), each with right and
// wrong forms, the rules a question's wording sets (Factorise, Expand, rounding, x = vs y =), the multiple-choice flow
// (first tap, goal, mistakes book, keys A–E, no dispute) on a stub page, and deliberate faults that must be caught.
// Usage: node marking-2a.test.js [index.html]
const fs = require("fs"), path = require("path");
const file = process.argv[2] || path.join(__dirname, "..", "index.html");
const CODE = [...fs.readFileSync(file, "utf8").matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
if (!/function markAnswer\(/.test(CODE)) {  // --live tests main before Phase 2a
  console.log("PASS this page has no Phase 2a marking yet (main before Phase 2a): nothing to check"); console.log("RESULT 1/1"); process.exit(0);
}
function load(code) {
  const els = {};
  const mk = id => ({ id, value: "", disabled: false, innerHTML: "", textContent: "", className: "", style: {}, attrs: {},
    classList: { s: new Set(), add(...c) { c.forEach(x => this.s.add(x)); }, remove(...c) { c.forEach(x => this.s.delete(x)); }, toggle(c, on) { (on ?? !this.s.has(c)) ? this.s.add(c) : this.s.delete(c); }, contains(c) { return this.s.has(c); } },
    setAttribute(k, v) { this.attrs[k] = v; }, getAttribute(k) { return this.attrs[k]; }, append() {}, appendChild() {}, focus() {}, querySelectorAll: () => [] });
  const document = { getElementById: id => els[id] || (els[id] = mk(id)), querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  const store = {};
  const A = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + `;return{isCorrect,markAnswer,checkAnswer,checkChoice,mcKey,mcCard,showHint,buildQuestions,sydneyDate,
      start(qs){currentQuestions=qs;scores={};tried={};hinted={};countedNow={};lastAnswers={};mistakes={};history={};goalByDay={};},
      state(){return{scores,tried,hinted,mistakes,history}}};`)(
    document, { getItem: k => store[k] ?? null, setItem(k, v) { store[k] = String(v); }, removeItem(k) { delete store[k]; } }, undefined,
    { scrollTo() {}, addEventListener() {} }, { onLine: true }, { log() {}, warn() {}, error() {} }, { hostname: "x", search: "" }, () => 0);
  A.els = els; return A;
}
const MCQ = { id: "fx-mc1", ch: 1, s: "L1", q: "Which is a prime number?", mc: ["21", "27", "29", "33", "39"], a: "C", h: "A prime has exactly two factors." };
// Every check: [name, () => bool]. The faults below must each make a named check fail.
function checks(A) {
  const out = [];
  const R = (u, q, why) => out.push([`right: "${u}" for "${q.a}"${why ? " (" + why + ")" : ""}`, () => A.markAnswer(u, q) === "right"]);
  const W = (u, q, why) => out.push([`wrong: "${u}" for "${q.a}"${why ? " (" + why + ")" : ""}`, () => A.markAnswer(u, q) === "wrong"]);
  const S = (u, q) => out.push([`simplest form asked: "${u}" for "${q.a}"`, () => A.markAnswer(u, q) === "simplest"]);
  const AP = (u, q) => out.push([`am/pm asked: "${u}" for "${q.a}"`, () => A.markAnswer(u, q) === "ampm"]);
  const FR = (u, q) => out.push([`fraction asked: "${u}" for "${q.a}"`, () => A.markAnswer(u, q) === "fraction"]);
  const MX = (u, q) => out.push([`mixed number asked: "${u}" for "${q.a}"`, () => A.markAnswer(u, q) === "mixed"]);
  const a = (x, extra) => Object.assign({ a: x, q: "" }, extra || {});
  // ---- 2: marking fixes for every question (no field needed)
  R("15yx", a("15xy"), "letters in any order"); R("15xy", a("15yx")); R("6ba(2a+3b)", a("6ab(2a+3b)")); R("6ba(3b+2a)", a("6ab(2a+3b)"));
  R("4nm(3n+2m)", a("4mn(2m+3n)")); R("yx²", a("x²y")); R("y x^2", a("x²y")); R("2rπ", a("2πr")); R("-3ba+5", a("5−3ab"));
  W("15x", a("15xy")); W("15xy²", a("15x²y"), "the powers stay with their letters"); W("6ab(2a+3a)", a("6ab(2a+3b)")); W("16yx", a("15xy"));
  W("prq", a("pqr"), "three letters in a row are a name or a word: kept"); W("sey", a("yes")); W("3 ro 4", a("x=3 or x=4"), "a word is not a monomial"); W("13 yb 9", a("13 by 9")); W("√15 mc", a("√15", { alts: ["√15 cm"] }), "a unit is not a monomial"); R("F=am", a("F=ma")); W("y=3", a("x=3"), "x = and y = stay different");
  R("3²×2³", a("2³×3²"), "prime powers in any order"); R("3^2*2^3", a("2³×3²")); R("2³·3²", a("2³×3²")); R("3^2·2^3", a("2³×3²"));
  R("2³3²", a("2³×3²"), "nothing between them"); R("2^3 3^2", a("2³×3²")); R("3² 2³", a("2³×3²")); R("5²×3×2³", a("2³×3×5²")); R("3*2^3*5^2", a("2³×3×5²"));
  W("2×2×2×3×3", a("2³×3²"), "not index form"); W("72", a("2³×3²")); W("2³×3³", a("2³×3²")); W("2^33^2", a("2³×3²"), "no space: 2 to the power 33");
  W("10²×5", a("5×10²"), "10 is not prime: the order is kept");
  for (const u of ["10×π", "10*π", "π×10", "π10", "π*10", "10 pi", "10π"]) R(u, a("10π"), "π forms");
  R("9π/2", a("4.5π")); R("4.5π", a("9π/2")); R("60+9π/2", a("60+4.5π")); R("9π/2+60", a("60+4.5π")); R("π/2", a("0.5π")); R("20π/6", a("10π/3"));
  W("10", a("10π")); W("π", a("10π")); W("9π/3", a("4.5π")); W("3.33π", a("10π/3"), "no rounding asked"); W("60+9π", a("60+4.5π")); W("31.4", a("10π"));
  for (const [u, x] of [["7 degrees", "7"], ["7°C", "7"], ["7 °C", "7"], ["−3 °C", "-3"], ["5 ha", "5"], ["60 km/h", "60"], ["3 m/s", "3"], ["250 mL", "250"],
    ["1.44 m³", "1.44"], ["5 units", "5"], ["20 units²", "20"], ["1 degree", "1"]]) R(u, a(x), "a unit");
  W("8 degrees", a("7")); W("7 degrees", a("−7")); W("5 ha", a("50"));
  // the wording still sets the rules
  W("8ab+12a", a("4a(2b+3)", { q: "Factorise 8ab + 12a." }), "Factorise: the expanded form is wrong"); R("4a(3+2b)", a("4a(2b+3)", { q: "Factorise 8ab + 12a." }));
  W("4(x+6)", a("4x+24", { q: "Expand 4(x + 6)." }), "Expand: the factored form is wrong"); R("24+4x", a("4x+24", { q: "Expand 4(x + 6)." }));
  W("31.42", a("31.4", { q: "Give the answer correct to 1 decimal place." }), "rounding: extra decimal places are wrong"); R("31.4", a("31.4", { q: "Give the answer correct to 1 decimal place." }));
  W("y=4", a("x=4"), "x = vs y ="); W("x=-2", a("y=−2"));
  // ---- 3: mixed numbers (mixed: true)
  const M = a("3/2", { mixed: true });
  R("1 1/2", M, "mixed number"); R("1½", M); R("1 ½", M); R("1 and 1/2", M); R("3/2", M); R("1.5", M);
  W("21/2", M, "no space: 21/2"); W("1 1/3", M); W("2 1/2", M); W("1 3/2", M, "not a mixed number");
  R("21/2", a("21/2", { mixed: true })); R("-1 1/2", a("−3/2", { mixed: true })); R("2 3/4", a("11/4", { mixed: true })); R("3/2", a("1 1/2", { mixed: true }), "the stored answer may be a mixed number");
  W("1 1/2", a("3/2"), "no field: marked as before"); R("1 1/2", a("11/2"), "no field: as before, 1 1/2 is typed as 11/2");
  // ---- 4: simplest form (simplest: true)
  const F = a("3/4", { simplest: true }), RT = a("2:3", { simplest: true });
  S("6/8", F); S("9/12", F); R("3/4", F); R("0.75", F); W("5/8", F); W("8/6", F);
  S("4:6", RT); S("4 : 6", RT); S("1:1.5", RT); R("2 : 3", RT); R("2:3", RT); W("3:2", RT); W("6:4", RT); W("2:5", RT);
  S("30/8", a("15/4", { simplest: true })); S("3 6/8", a("15/4", { simplest: true, mixed: true })); R("3 3/4", a("15/4", { simplest: true, mixed: true }));
  R("6/8", a("3/4"), "no field: marked as before"); W("4:6", a("2:3"), "no field: marked as before");
  // ---- form: "fraction" (PR #28 review): a decimal of the right value gets the fraction reply; a fraction is marked as before
  const FF = a("9/20", { form: "fraction", q: "Write 0.45 as a fraction in simplest form." }), FS = a("9/20", { form: "fraction", simplest: true });
  FR("0.45", FF); FR("0.450", FF); FR("0.45", FS); R("9/20", FF); R("18/40", FF, "no simplest field: as before"); S("18/40", FS); R("9/20", FS);
  W("0.46", FF); W("0.4", FF); W("45", FF); W("9/21", FF); W("0.45", a("9/21", { form: "fraction" }), "a decimal of another value");
  FR("0.75", a("3/4", { form: "fraction" })); FR("-0.5", a("−1/2", { form: "fraction" })); FR("0.33", a("1/3", { form: "fraction" })); W("0.3", a("1/3", { form: "fraction" }));
  R("0.45", a("9/20"), "no field: marked as before"); R("0.75", a("3/4", { simplest: true }), "simplest alone: a decimal stays right");
  // ---- form: "mixed" with mixed: true: an improper fraction or a decimal of the right value gets the mixed-number reply
  const FM = a("1 1/2", { mixed: true, form: "mixed", q: "Work out 2/3 ÷ 4/9. Give your answer as a mixed number." });
  MX("3/2", FM); MX("1.5", FM); MX("6/4", FM); MX("3 / 2", FM); R("1 1/2", FM); R("1½", FM); R("1 and 1/2", FM); R("1 2/4", FM, "simplest form is not asked");
  W("2/3", FM); W("1 1/3", FM); W("1.6", FM); W("5/2", FM); W("11/2", FM, "no space: 11/2, not 1 1/2");
  R("3/2", a("1 1/2", { mixed: true }), "mixed alone: as before");
  // ---- 5: word answers (kind 'word')
  const WD = a("categorical", { kind: "word", accept: ["categorical", "category"] });
  R("categorical", WD); R("Categorical", WD); R("  CATEGORICAL. ", WD, "case, spaces and a full stop"); R("category", WD, "a listed word"); R("cate gory", WD);
  W("numerical", WD); W("categories", WD, "plural not listed"); W("categorical data", WD); W("", WD);
  const WP = a("triangle", { kind: "word", accept: ["triangle(s)"] });
  R("triangles", WP, "plural s listed"); R("Triangle.", WP); W("triangless", WP); W("tri angles x", WP);
  // ---- 6: time answers (kind 'time')
  const T1 = a("8:35 pm", { kind: "time", q: "A film starts at 6:50 pm and runs for 1 h 45 min. When does it end?" });
  for (const u of ["8:35 pm", "8:35pm", "8.35 pm", "8.35pm", "20:35", "8:35 p.m.", "8:35 PM"]) R(u, T1, "time");
  AP("8:35", T1); AP("8.35", T1); W("8:35 am", T1); W("8.35 am", T1); W("20:36", T1); W("9.35", T1); W("8.5", T1); W("8.355", T1); W("8.60", T1); W("835", T1); W("20:35 pm", T1);
  const T2 = a("20:35", { kind: "time", q: "A train leaves at 19:50 and the trip takes 45 minutes. When does it arrive?" });
  R("8:35", T2, "the question has no am/pm"); R("20:35", T2); R("8:35 pm", T2); W("8:35 am", T2); W("9:35", T2); W("08:35", T2, "08:35 is morning");
  R("20.35", T1, "h.mm is h:mm"); R("8.35pm", T1); AP("8:35", a("8:35 pm", { kind: "time", q: "When does it end?" }));
  const T3 = a("10:30", { kind: "time", q: "A lesson starts at 9:45 and lasts 45 minutes. When does it end?" });
  R("10.30", T3, "h.mm is h:mm"); R("10:30", T3); W("10.3", T3); W("10.31", T3); W("1030", T3);
  R("12:05 am", a("00:05", { kind: "time", q: "" })); R("12:00 pm", a("12:00 pm", { kind: "time", q: "noon is 12:00 pm" })); W("12:00 am", a("12:00 pm", { kind: "time", q: "noon is 12:00 pm" }));
  out.push(["outside kind time, \"8.35\" is still a decimal (8.35 right, 8:35 and 8.350 as before)", () =>
    A.markAnswer("8.35", a("8.35")) === "right" && A.markAnswer("8.35", a("8:35")) === "wrong" && A.markAnswer("8.35", a("8.4")) === "wrong" && A.markAnswer("8.35", a("8:35 pm")) === "wrong"]);
  // ---- 7: multiple choice
  out.push(["MC: typed text never answers a multiple-choice question (not even the right letter)", () => ["C", "c", "29", "C: 29"].every(u => A.markAnswer(u, MCQ) === "wrong" && !A.isCorrect(u, MCQ))]);
  out.push(["MC: the card has 5 buttons A–E with the option text, no text box, no dispute link", () => {
    const h = A.mcCard(MCQ, 0), btn = [...h.matchAll(/<button type="button" class="mc-btn"[^>]*data-l="([A-E])"[^>]*><span class="mc-l">([A-E])<\/span><span class="mc-t">([^<]*)<\/span><\/button>/g)];
    return btn.length === 5 && btn.map(b => b[1] + b[2]).join() === "AA,BB,CC,DD,EE" && btn.map(b => b[3]).join() === MCQ.mc.join() && !/q-input|dispute-link/.test(h) && /role="group"/.test(h); }]);
  out.push(["MC: a practice set draws a multiple-choice card (not a text box) for an mc question", () => {
    A.start([MCQ, Object.assign({}, MCQ, { id: "fx-t", mc: undefined, a: "29" })]); A.buildQuestions(); const h = A.els.tabPractice.innerHTML;
    return (h.match(/class="mc-btn"/g) || []).length === 5 && (h.match(/class="q-input"/g) || []).length === 1; }]);
  out.push(["MC: a wrong first tap is the answer (mistakes book, no goal); a second tap changes nothing", () => {
    A.start([MCQ]); A.checkChoice(0, "B"); const s1 = A.state(); const wrong = s1.scores[0] === false && !!s1.mistakes[MCQ.id] && !(s1.history[A.sydneyDate()] > 0);
    A.checkChoice(0, "C"); const s2 = A.state(); return wrong && s2.scores[0] === false && !(s2.history[A.sydneyDate()] > 0) && !A.els.qf_0.innerHTML.includes("dispute"); }]);
  out.push(["MC: a right first tap without a hint counts for today's goal", () => { A.start([MCQ]); A.checkChoice(0, "C"); const s = A.state(); return s.scores[0] === true && s.history[A.sydneyDate()] === 1 && !s.mistakes[MCQ.id]; }]);
  out.push(["MC: a right tap after the hint does not count for today's goal", () => { A.start([MCQ]); A.showHint(0); A.checkChoice(0, "C"); const s = A.state(); return s.scores[0] === true && !(s.history[A.sydneyDate()] > 0) && /after a hint/.test(A.els.qf_0.textContent); }]);
  out.push(["MC: keys A–E pick a choice (lower case too); other keys and Ctrl+C do nothing", () => {
    A.start([MCQ]); let prevented = 0; const ev = (key, x) => Object.assign({ key, preventDefault() { prevented++; } }, x || {});
    A.mcKey(ev("x"), 0); A.mcKey(ev("c", { ctrlKey: true }), 0); const none = A.state().tried[0] === undefined && prevented === 0;
    A.mcKey(ev("c"), 0); return none && A.state().scores[0] === true && prevented === 1; }]);
  out.push(["MC: checkAnswer (Enter or Check) never marks a multiple-choice question", () => { A.start([MCQ]); A.els.qi_0 = Object.assign(A.els.qi_0 || {}, { value: "C" }); A.checkAnswer(0); return A.state().scores[0] === undefined && A.state().tried[0] === undefined; }]);
  // ---- simplest form in the practice flow: a message, not a mistake
  out.push(["simplest form: \"Correct value, but give it in simplest form.\"; not a mistake, not right; then the simplest form is right", () => {
    const q = { id: "fx-s", ch: 1, s: "L1", q: "Simplify 18/24.", a: "3/4", simplest: true, h: "" }; A.start([q]);
    const inp = A.els.qi_0 || (A.els.qi_0 = {}); inp.value = "6/8"; A.checkAnswer(0); const s1 = JSON.parse(JSON.stringify(A.state())), msg = A.els.qf_0.textContent, cls1 = A.els.qf_0.className;
    inp.value = "3/4"; A.checkAnswer(0); const s2 = A.state();
    return msg === "Correct value, but give it in simplest form." && cls1.includes("near") && !s1.mistakes[q.id] && s1.scores[0] === undefined && s2.scores[0] === true && !s2.mistakes[q.id]; }]);
  for (const [form, extra, typed, reply] of [["fraction", { a: "9/20" }, "0.45", "Give it as a fraction."], ["mixed", { a: "1 1/2", mixed: true }, "3/2", "Give it as a mixed number."]])
    out.push([`form "${form}": "${reply}"; not a mistake, not right, no dispute link, first try used; then the right form is right but not first try`, () => {
      const q = Object.assign({ id: "fx-f" + form, ch: 1, s: "L1", q: "Write it as a " + form + ".", form, h: "" }, extra); A.start([q]);
      const inp = A.els.qi_0 || (A.els.qi_0 = {}); inp.value = typed; A.checkAnswer(0); const s1 = JSON.parse(JSON.stringify(A.state())), msg = A.els.qf_0.textContent, cls = A.els.qf_0.className, html = A.els.qf_0.innerHTML;
      inp.value = q.a; A.checkAnswer(0); const s2 = A.state();
      return msg === reply && cls.includes("near") && !/dispute/.test(html) && !s1.mistakes[q.id] && s1.scores[0] === undefined && s1.tried[0] === true && s2.scores[0] === true && !s2.mistakes[q.id] && !(s2.history[A.sydneyDate()] > 0); }]);
  out.push(["am/pm nudge: \"Add am or pm.\"; not a mistake, not right, first try used; then \"8:35 pm\" is right but not first try", () => {
    const q = { id: "fx-t1", ch: 1, s: "L1", q: "A film starts at 6:50 pm and runs for 1 h 45 min. When does it end?", kind: "time", a: "8:35 pm", h: "" }; A.start([q]);
    const inp = A.els.qi_0 || (A.els.qi_0 = {}); inp.value = "8.35"; A.checkAnswer(0); const s1 = JSON.parse(JSON.stringify(A.state())), msg = A.els.qf_0.textContent, cls = A.els.qf_0.className;
    inp.value = "8:35 pm"; A.checkAnswer(0); const s2 = A.state();
    return msg === "Add am or pm." && cls.includes("near") && !s1.mistakes[q.id] && s1.scores[0] === undefined && s1.tried[0] === true && s2.scores[0] === true && !(s2.history[A.sydneyDate()] > 0); }]);
  return out;
}
function run(A) { const r = {}; for (const [n, f] of checks(A)) { let v = false; try { v = !!f(); } catch (e) { v = false; } r[n] = v; } return r; }
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const base = run(load(CODE));
for (const [n, v] of Object.entries(base)) ok(v, n);
// ---- deliberate faults: each must make at least one named check fail
const FAULTS = [
  ["mixed numbers off", "if(q.mixed){", "if(false){", 'right: "1 1/2" for "3/2" (mixed number)'],
  ["simplest form not enforced", "if(q.simplest&&notSimplest(val,q))return 'simplest';", "", 'simplest form asked: "6/8" for "3/4"'],
  ["form ignored", "const fm=formNudge(val,q);if(fm)return fm;", "", 'fraction asked: "0.45" for "9/20"'],
  ["form \"mixed\" ignored (improper fractions right again)", "if(q.form!=='fraction'&&!(q.form==='mixed'&&q.mixed))return null;", "if(q.form!=='fraction')return null;", 'mixed number asked: "3/2" for "1 1/2"'],
  ["word synonyms ignored", "...(q.accept||[]),", "", 'right: "category" for "categorical" (a listed word)'],
  ["time am/pm ignored", "+(m[4]==='pm'?720:0)", "", 'wrong: "8:35 am" for "8:35 pm"'],
  ["MC second tap counted", "if(!q||!q.mc||tried[idx]||", "if(!q||!q.mc||", "MC: a wrong first tap is the answer (mistakes book, no goal); a second tap changes nothing"],
  ["MC answer accepted from the text box", "if(!q||q.mc)return 'wrong';", "if(!q)return 'wrong';if(q.mc)return String(val).trim().toUpperCase()===q.a?'right':'wrong';",
    "MC: typed text never answers a multiple-choice question (not even the right letter)"],
];
for (const [name, from, to, expect] of FAULTS) {
  const n = CODE.split(from).length - 1;
  if (n !== 1) { ok(false, `deliberate fault (${name}): the code to change was found ${n} times (expected once)`); continue; }
  let r; try { r = run(load(CODE.replace(from, to))); } catch (e) { r = {}; }
  ok(r[expect] === false, `deliberate fault (${name}): caught ("${expect}" fails)`);
}
console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
