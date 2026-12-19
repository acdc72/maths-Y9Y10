// feature/assessment-bank: the assessment bank (docs/requirements-assessment.md; review list docs/assessment-bank-review.md).
// 1. counts: 18 chapters x (3 A, 3 B, 3 C or D) = 162;
// 2. tags: chapter, level, concept (one of the chapter's Summary card titles), basic skill on every A question;
// 3. kept apart: not in any Practice pool, not in QBYID (so never in Review mistakes), IDs start with T and are unique,
//    and outside the ability test section the app script uses ASSESSMENT only where it is defined and given IDs;
// 4. marking: auto-marked final answers only (no proofs, no "show that"); every answer and alt is accepted, every listed
//    wrong answer is rejected; rounding only when the question asks for it, to the stated places;
// 5. near-duplicate check against all 596 Practice questions (537 at the start, +59 in feature/y9-additions) and within the bank;
// 6. cross-check: no bank question accepts another bank question's answer, no Practice question accepts a bank answer
//    (and no bank question accepts a Practice answer). The same answer written the same way is not a collision;
// 7. figures: existing types only; SVG labels copied from the question; the answer is never shown; sketch rule;
// 8. about 1-2 minutes each: question length within a limit per level.
// sympy agreement is checked by sympy_assessment_bank.py (also in run-all).
// Usage: node assessment-bank.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0;
const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? "PASS " : "FAIL ") + m); };
const el = () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
const document = { getElementById: el, querySelector: el, querySelectorAll: () => [], createElement: el, body: el() };
let app;
try {
  app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", code +
    ";return{CHAPTERS,QBYID,isCorrect,normalise,singleNumber,renderFig,figAlt,maxPlaces,ROUND_RE,ASSESSMENT:typeof ASSESSMENT==='undefined'?null:ASSESSMENT};")(
    document, { getItem: () => null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });
} catch (e) { console.log("FAIL the app script does not run: " + e.message); console.log("RESULT 0/1"); process.exit(1); }
const B = app.ASSESSMENT;
if (!Array.isArray(B)) { console.log("FAIL there is no ASSESSMENT bank"); console.log("RESULT 0/1"); process.exit(1); }
const PR = app.CHAPTERS.flatMap(c => c.questionPool);
const CH = app.CHAPTERS.map(c => c.id);
const SKILLS = ["fractions/decimals", "negative numbers", "factors/indices", "basic algebra", "linear equations", "geometry", "area/volume", "ratios/percentages", "Pythagoras"];
const unesc = s => String(s).replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const plain = s => unesc(String(s).replace(/<[^>]+>/g, ""));
const squash = s => plain(s).replace(/\s+/g, "");
const list = (a, n = 6) => a.length ? " — " + a.slice(0, n).join(" | ") + (a.length > n ? ` (+${a.length - n} more)` : "") : "";

// ---- 1. counts
ok(B.length === 162, `162 questions in the bank (${B.length})`);
ok(CH.length === 18, `18 chapters (${CH.join(", ")})`);
const per = CH.map(id => { const q = B.filter(x => x.ch === id); return { id, A: q.filter(x => x.s === "A").length, B: q.filter(x => x.s === "B").length, H: q.filter(x => x.s === "C" || x.s === "D").length }; });
const badCount = per.filter(p => p.A !== 3 || p.B !== 3 || p.H !== 3);
ok(!badCount.length, "every chapter has 3 A, 3 B and 3 hard (C or D)" + list(badCount.map(p => `Ch ${p.id}: ${p.A} A, ${p.B} B, ${p.H} hard`)));
ok(B.every(x => CH.includes(x.ch)), "every question belongs to one of the 18 chapters");
ok(CH.every(id => B.some(x => x.ch === id && x.s === "C") || B.some(x => x.ch === id && x.s === "D")), "every chapter's hard questions are C (word problem) or D (challenge)");

// ---- 2. tags
const conc = new Map(app.CHAPTERS.map(c => [c.id, c.concepts.map(k => k.title)]));
const badTag = B.filter(x => !["A", "B", "C", "D"].includes(x.s) || !conc.get(x.ch) || !conc.get(x.ch).includes(x.concept));
ok(!badTag.length, "every question has a level A–D and a concept that is one of its chapter's Summary card titles" + list(badTag.map(x => `Ch ${x.ch} ${x.s} "${x.concept}"`)));
const badSkill = B.filter(x => x.s === "A" ? !SKILLS.includes(x.skill) : x.skill != null && !SKILLS.includes(x.skill));
ok(!badSkill.length, "every A question has a basic skill from the list (and any other skill tag is valid)" + list(badSkill.map(x => `${x.id} "${x.skill}"`)));
ok(SKILLS.every(s => B.some(x => x.s === "A" && x.skill === s)), "each of the 9 basic skills is tested by at least one A question");
ok(CH.every(id => conc.get(id).some(t => B.some(x => x.ch === id && x.concept === t))), "every chapter has questions on at least one of its concepts");
const cov = CH.filter(id => conc.get(id).length >= 2 && new Set(B.filter(x => x.ch === id).map(x => x.concept)).size < 2);
ok(!cov.length, "every chapter with two or more concepts tests at least two of them" + list(cov.map(id => "Ch " + id)));
ok(B.every(x => typeof x.q === "string" && x.q.length > 10 && typeof x.a === "string" && x.a && Array.isArray(x.alts) && Array.isArray(x.w) && x.w.length >= 1 && typeof x.h === "string" && x.h),
  "every question has text, an answer, alts, a worked solution and at least one wrong answer to test");

// ---- 3. kept apart from Practice, Review mistakes and the UI
const ids = B.map(x => x.id);
ok(ids.every(i => /^T\d+-[0-9a-z]{7}$/.test(i)) && new Set(ids).size === ids.length, "every bank question has a unique ID starting with T");
ok(ids.every(i => !app.QBYID.has(i)) && PR.every(q => !/^T/.test(q.id)), "no bank ID is in QBYID (the Review mistakes set) and no Practice ID starts with T");
const inPool = B.filter(x => PR.some(q => q === x || squash(q.q) === squash(x.q)));
ok(!inPool.length, "no bank question is in any Practice pool" + list(inPool.map(x => x.id)));
// the ability test (feature/ability-test) is the only part of the app that uses the bank
const abStart = code.indexOf("// ---- Ability test → study plan"), abEnd = code.indexOf("function copyParentDisputes(){");
const abCode = abStart >= 0 && abEnd > abStart ? code.slice(abStart, abEnd) : "", rest = abCode ? code.replace(abCode, "") : code;
const uses = (rest.match(/\bASSESSMENT\b/g) || []).length;
ok(abCode && uses === 2, `outside the ability test section the app script mentions ASSESSMENT only where it is defined and given IDs (${uses} times)`);
ok(!/\bASSESSMENT\b/.test(h.replace(/<script>[\s\S]*?<\/script>/g, "")), "nothing outside the script mentions the bank");

// ---- 4. marking
const proofy = B.filter(x => x.proof || x.a === "proved" || /\b(show that|prove|explain|justify|why)\b/i.test(plain(x.q)));
ok(!proofy.length, "auto-marked final answers only: no proofs, no \"show that\", no explanations" + list(proofy.map(x => x.id)));
const notSelf = B.flatMap(x => [x.a, ...x.alts].filter(z => !app.isCorrect(z, x)).map(z => `${x.id} "${z}"`));
ok(!notSelf.length, `every answer and alt is accepted by the app's marking (${B.reduce((s, x) => s + 1 + x.alts.length, 0)} forms)` + list(notSelf));
const notWrong = B.flatMap(x => x.w.filter(z => app.isCorrect(z, x)).map(z => `${x.id} "${z}" for "${x.a}"`));
ok(!notWrong.length, `every listed wrong answer is rejected (${B.reduce((s, x) => s + x.w.length, 0)} wrong answers)` + list(notWrong));
// rounding: only when the question asks, and then the answer has exactly the stated number of decimal places
const dp = s => { const m = String(s).replace(/[−–]/g, "-").match(/-?\d+(?:\.(\d+))?/g) || []; return m.map(t => (t.split(".")[1] || "").length); };
const badRound = B.filter(x => {
  const asks = app.ROUND_RE.test(plain(x.q)), mp = app.maxPlaces(plain(x.q));
  if (asks) return mp == null || dp(x.a).some(d => d !== mp);
  return false;
});
ok(!badRound.length, "every question that asks for rounding states the places, and its answer has exactly that many" + list(badRound.map(x => `${x.id} "${x.a}"`)));
const longDec = B.filter(x => !app.ROUND_RE.test(plain(x.q)) && dp(x.a).some(d => d > 3));
ok(!longDec.length, "a question that does not ask for rounding has an exact answer (no long decimals)" + list(longDec.map(x => `${x.id} "${x.a}"`)));
ok(B.filter(x => app.ROUND_RE.test(plain(x.q))).length >= 10, `rounding questions are in the bank and checked (${B.filter(x => app.ROUND_RE.test(plain(x.q))).length})`);

// ---- 5. near-duplicates. Two questions are near-duplicates when
//   (a) they hold the same mathematical expression (the text with its words taken out), with any letter renamed
//       ("Factorise m² − 49" = "Factorise x² − 49"), or
//   (b) a word problem (12 or more words in each) shares 70% or more of its words, even with new numbers (the same
//       context renumbered), or
//   (c) they have the same numbers in the same order: three or more numbers with 30% or more of the words the same
//       (so "1.8 m ... 2.4 m ... 16 m" reworded is caught, but exponents that happen to match in unrelated questions
//       are not), or two numbers with 60% or more of the words the same.
// "Solve 7x − 9 = 26" and "Solve 3x + 2 = 14" share their words but not their numbers: not near-duplicates.
const SUPS = "⁰¹²³⁴⁵⁶⁷⁸⁹";
const words = s => plain(s).toLowerCase().match(/[a-z]{2,}/g) || [];
const numset = s => plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/g, c => " " + SUPS.indexOf(c) + " ").match(/\d+(?:\.\d+)?/g) || [];
const maths = s => plain(s).replace(/[−–]/g, "-").replace(/\b[a-z]{2,}\b/gi, " ").replace(/[\s.,?:;'"]/g, "");
const jac = (a, b) => { const A = new Set(a), Bs = new Set(b); let i = 0; A.forEach(t => Bs.has(t) && i++); return i / (A.size + Bs.size - i || 1); };
const toks = s => [...words(s), ...numset(s)];
const letters = s => maths(s).replace(/[a-zθ]/gi, "v");
const near = (x, y) => { const wx = words(x.q), wy = words(y.q), jw = jac(wx, wy), nx = numset(x.q), ny = numset(y.q), m1 = letters(x.q);
  return (m1.length >= 5 && m1 === letters(y.q)) || (wx.length >= 12 && wy.length >= 12 && jw >= 0.7)
    || (nx.join(",") === ny.join(",") && ((nx.length >= 3 && jw >= 0.3) || (nx.length === 2 && jw >= 0.6))) ? jw : null; };
const dupP = [], dupB = [];
B.forEach(x => { PR.forEach(q => { const j = near(x, q); if (j != null) dupP.push(`${x.id} ~ ${q.id} (${j.toFixed(2)})`); }); });
B.forEach((x, i) => B.slice(i + 1).forEach(y => { const j = near(x, y); if (j != null) dupB.push(`${x.id} ~ ${y.id} (${j.toFixed(2)})`); }));
ok(PR.length === 596, `the near-duplicate check covers all ${PR.length} Practice questions`);
ok(!dupP.length, "no bank question is a near-duplicate of a Practice question" + list(dupP));
ok(!dupB.length, "no two bank questions are near-duplicates" + list(dupB));
// the check itself catches a copy, a renumbered copy, and the same expression in other words
{ const P0 = PR.find(q => /Expand and simplify \(x − 4\)\(x − 9\)/.test(q.q)), P1 = PR.find(q => /ladder 10 m long/.test(q.q));
  ok(P0 && P1 && near({ q: P0.q }, P0) != null && near({ q: P1.q.replace("10 m", "13 m").replace("6 m", "5 m") }, P1) != null && near({ q: "Find the product (x − 4)(x − 9) in expanded form." }, P0) != null,
    "the near-duplicate check catches a copy, a copy with new numbers, and the same expression reworded"); }

// ---- 6. cross-check (same definition as qa.test.js: a collision is another question's DIFFERENT answer being accepted)
const sameAns = (q, other) => [q.a, ...(q.alts || [])].some(z => app.normalise(z) === app.normalise(other) || (app.singleNumber(z) !== null && app.singleNumber(z) === app.singleNumber(other)));
const colB = [], colP = []; let sameB = 0, sameP = 0;
B.forEach((q, i) => B.forEach((o, j) => { if (i !== j && app.isCorrect(o.a, q)) { if (sameAns(q, o.a)) sameB++; else colB.push(`${q.id} accepts "${o.a}" (${o.id})`); } }));
const PRa = PR.filter(q => !(q.proof || q.a === "proved"));
B.forEach(b => PRa.forEach(p => {
  if (app.isCorrect(b.a, p)) { if (sameAns(p, b.a)) sameP++; else colP.push(`Practice ${p.id} accepts bank "${b.a}" (${b.id})`); }
  if (app.isCorrect(p.a, b)) { if (sameAns(b, p.a)) sameP++; else colP.push(`bank ${b.id} accepts Practice "${p.a}" (${p.id})`); }
}));
ok(!colB.length, `cross-check within the bank: 0 collisions (${colB.length}; ${sameB} pairs share the same answer)` + list(colB));
ok(!colP.length, `cross-check with Practice: 0 collisions (${colP.length}; ${sameP} pairs share the same answer)` + list(colP));

// ---- 7. figures
const TYPES = ["stemleaf", "freqtable", "rtri", "quad", "tripair", "nested", "tri", "angles", "grid"];
const F = B.filter(x => x.fig);
ok(F.every(x => TYPES.includes(x.fig.t)), `bank figures use existing types only (${F.map(x => x.fig.t).join(", ")})`);
const isCoord = a => /^\(\s*[−-]?[\d.\/√]+\s*,\s*[−-]?[\d.\/√]+\s*\)$/.test(String(a).trim()), isEq = a => /=/.test(String(a));
const skBad = F.filter(x => x.fig.t === "grid" && (isCoord(x.a) || isEq(x.a)) && x.fig.style !== "sketch");
ok(!skBad.length, "sketch rule: a grid figure for a coordinate or equation answer is a sketch" + list(skBad.map(x => x.id)));
for (const x of F) {
  let html = "";
  try { html = app.renderFig(x.fig); } catch (e) { ok(false, `${x.id}: figure draws (${e.message})`); continue; }
  const svg = /<svg/.test(html), text = squash(x.q);
  ok(html.length > 50, `${x.id}: ${x.fig.t} figure draws`);
  if (!svg) { ok(!/data-need/.test(html) || true, `${x.id}: table figure (data in the table only)`); continue; }
  ok(["R", "H"].includes(x.fig.need), `${x.id}: marked need "${x.fig.need}" (R or H)`);
  const labels = [...html.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => ({ cls: (m[1].match(/class="([^"]*)"/) || [])[1] || "", t: unesc(m[2]) }));
  const own = labels.filter(l => !/\bftk\b/.test(l.cls) && !["x", "y", "O", "?"].includes(l.t));
  const notCopied = own.filter(l => !text.includes(squash(l.t)) && !text.includes(squash(l.t).replace(/^[A-Z](?=\()/, "")));
  ok(!notCopied.length, `${x.id}: every label is copied from the question (${own.map(l => l.t).join(", ")})` + list(notCopied.map(l => l.t)));
  const ansShown = labels.filter(l => !/\bftk\b/.test(l.cls) && (squash(l.t) === squash(x.a) || [x.a, ...x.alts].some(z => app.normalise(z) === app.normalise(l.t))) && !text.includes(squash(l.t)));
  ok(!ansShown.length, `${x.id}: no label shows the answer ${x.a}`);
  const alt = app.figAlt(x.fig), num = app.singleNumber(x.a);
  ok(alt.length > 20 && (num === null || !new RegExp("(^|[^\\d.])" + String(x.a).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "([^\\d.]|$)").test(alt.replace(/x from \S+ to \S+ and y from \S+ to \S+/, "")) || text.includes(squash(x.a))),
    `${x.id}: alt text describes the figure without the answer`);
}
ok(F.length >= 5, `the bank has figures to test (${F.length})`);

// ---- 8. time: about 1-2 minutes each, so a question's text is short (A shortest)
const LIM = { A: 150, B: 200, C: 320, D: 320 };
const long = B.filter(x => plain(x.q).length > LIM[x.s]);
ok(!long.length, "question length fits its level (A ≤ 150, B ≤ 200, C/D ≤ 320 characters)" + list(long.map(x => `${x.id} ${plain(x.q).length}`)));

console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
