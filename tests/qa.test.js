// QA suite: equivalence, must-be-wrong, per-fix tests, self-match, cross-check, typed-forms audit.
// Usage: node qa.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"); const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8"); const show = process.argv[3];
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const A = new Function("document", "localStorage", "firebase", "console", code + ";return{isCorrect,normalise,CHAPTERS,SYMS,singleNumber};")({ getElementById: () => null }, { getItem: () => null, setItem() {} }, undefined, { warn() {}, error() {}, log() {} });
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); if (show === "v") console.log((c ? "PASS " : "FAIL ") + m); };
const R = (u, a, alts) => ok(A.isCorrect(u, { a, alts }), `CORRECT "${u}" vs "${a}"`);
const W = (u, a, alts) => ok(!A.isCorrect(u, { a, alts }), `WRONG   "${u}" vs "${a}"`);
// --- spec: must be correct
R("(x-2)(x+3)", "(x+3)(x−2)"); R("(3+x)", "(x+3)"); R("(x+3)(3+x)", "(x+3)²".replace("²", "(x+3)").replace("(x+3)(x+3)", "(x+3)(x+3)"));
R("x=3 or x=2", "x = 2 or x = 3"); R("3,-2", "x = −2 or x = 3"); R("-2 or 3", "x = 3 or x = −2"); R("1/2", "0.5"); R("0.5", "1/2"); R("3<x", "x>3"); R("-3<x", "x>−3");
R("2(x-2)(x+2)", "2(x+2)(x−2)"); R("(x+3)(x²+9)(x-3)", "(x²+9)(x+3)(x−3)"); R("y=1+2x", "y=2x+1"); R("3-6x", "-6x+3"); R("x=±5", "x=5 or x=−5");
R("2-√5 or 2+√5", "x=2±√5"); R("x=2+sqrt(5) or x=2-sqrt(5)", "x=2±√5"); R("y=5, x=3", "x=3, y=5"); R("3,5", "x=3, y=5"); R("x=6.5, y=3.5", "x=13/2, y=7/2");
R("-1/2", "−1/2"); R("-0.5", "−1/2"); R("(y-2)÷3", "x=(y−2)/3"); R("10,6,-6,-10", "k = ±6 or ±10"); R("5/8", "0.625");
// --- spec: must be wrong (old + new)
W("x^2+5x-10", "x²+3x−10"); W("x^2+3x", "x²+3x−10"); W("2m^2+3", "2m²+3m"); W("x^3", "x²"); W("√6", "√5"); W("2.5", "25"); W("25", "2.5");
W("(x-2)(x+4)", "(x+3)(x−2)"); W("x=2 or x=4", "x = 2 or x = 3"); W("y=3, x=5", "x=3, y=5"); W("5,3", "x=3, y=5"); W("x=4", "x=4, y=5/3", ["(4, 5/3)"]);
W("3", "x=3 or x=4"); W("3 or 4 or 5", "x=3 or x=4"); W("x<3", "x>3"); W("3>x", "x>3"); W("(x+2)(x-3)", "(x+3)(x−2)"); W("x-3", "3-x"); W("1/3", "0.5");
W("110,110,70", "110°, 70°, 110°", ["110,70,110"]); W("x=5", "x=5 or x=−5");
// --- previous suites' cases still hold
R("x^2+3x-10", "x²+3x−10"); R("2m^2+3m", "2m²+3m"); R("25 cm²", "25"); ok(A.isCorrect("24.9", { a: "25", q: "correct to 1 d.p." }), "CORRECT 24.9 vs 25 when 1 d.p. asked"); ok(!A.isCorrect("24.9", { a: "25", q: "nearest whole number" }), "WRONG 24.9 vs 25 when the nearest whole number is asked"); R("5", "x = 5"); R("x=5", "x = 5"); R("x^12", "x¹²");
R("3(x-2)^2", "3(x−2)²"); R("2sqrt(3)", "2√3"); R("+-6 or +-10", "±6 or ±10"); R("$1,200", "1200"); R("3.5m", "3.5");
// --- one test per content fix (uses the live pools)
const Q = (cid, frag) => A.CHAPTERS.find(c => c.id === cid).questionPool.find(q => q.q.includes(frag));
const T = (cid, frag, u, want) => { const q = Q(cid, frag); ok(!!q && A.isCorrect(u, q) === want, `fix ch${cid} "${frag}" reply "${u}" -> ${want ? "correct" : "wrong"}`); };
T(5, "(2x+3)/3", "-3", true); T(5, "(2x+3)/3", "x=−3", true); T(5, "(2x+3)/3", "1", false);
T(11, "median from A", "√10", true); T(11, "median from A", "sqrt(10)", true); T(11, "median from A", "3√2", false);
T(14, "3a+2b=18", "a=4, b=3", true); ok(Q(14, "3a+2b=18") && /2a−b=5/.test(Q(14, "3a+2b=18").q), "fix ch14 question now reads 2a−b=5 (consistent with a=4, b=3)");
T(14, "2x + 3y = 13", "x=4", false); T(14, "2x + 3y = 13", "x=4, y=5/3", true); T(14, "2x + 3y = 13", "y=5/3, x=4", true);
T(16, "circumference of a circle radius 7", "44.0", true); T(16, "circumference of a circle radius 7", "44", true);
T(13, "helicopter", "1716", true); T(13, "helicopter", "1715.6", false);
T(7, "AB=8 cm, BC=5 cm", "8 and 5", true); T(7, "AB=8 cm, BC=5 cm", "5 and 8", false);
T(9, "DE:BC", "1/2", true); T(9, "DE:BC", "2", false);
T(11, "perpendicular to 2x − 3y", "y=-1.5x+2.5", true); T(11, "perpendicular to 2x − 3y", "y=2.5-1.5x", true);
T(14, "sum to 50", "18 and 32", true); T(14, "Adult tickets", "23, 27", true); T(14, "Adult tickets", "27, 23", false);
T(14, "perimeter 44", "13 by 9", true); T(15, "perfect square?", "-24 or 24", true); T(17, "area 24 cm²", "6 by 4", true);
ok(A.SYMS[0][0] === "x²" && A.SYMS[0][1] === "²", "toolbar ² button labelled x², inserts ²");
ok(/a<sup>x−3y<\/sup>/.test(Q(8, "aˣ = 8").q), "ch8 a^(x−3y) shown as superscript");
ok(!/average of 5th and 6th/.test(h) && /median is the 5th value\.\\nMedian = 32/.test(h), "ch19 stem-and-leaf median example fixed");
ok(/id="progressLabel"></.test(h), "home label no longer hard-codes 19");
// --- all stored answers + alts self-match
let n = 0, bad = []; A.CHAPTERS.forEach(ch => ch.questionPool.filter(q => !(q.proof || q.a === "proved")).forEach(q => [q.a, ...(q.alts || [])].forEach(x => { n++; if (!A.isCorrect(x, q)) bad.push(`ch${ch.id}: "${x}"`); })));
ok(!bad.length, `self-match: all ${n} stored answers/alts accepted` + (bad.length ? " — failing: " + bad.join(" | ") : ""));
// --- cross-check: another question's answer accepted
const col = []; let same = 0;
A.CHAPTERS.forEach(ch => { const P = ch.questionPool.filter(q => !(q.proof || q.a === "proved")); P.forEach((q, i) => P.forEach((o, j) => { if (i !== j && A.isCorrect(o.a, q)) { if ([q.a, ...(q.alts || [])].some(z => A.normalise(z) === A.normalise(o.a) || (A.singleNumber(z) !== null && A.singleNumber(z) === A.singleNumber(o.a)))) same++; else col.push(`ch${ch.id}: "${o.a}" accepted for "${q.a}"`); } })); });
ok(col.length === 0, `cross-check: no question accepts another question's answer (${col.length} collisions)`);
console.log(`tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`cross-check: ${col.length} collisions (+${same} pairs of questions with the same answer)`); col.forEach(c => console.log("  " + c));
if (show === "forms") {
  const forms = [[3, "net percentage", ["-4", "-4%", "4% decrease", "−4 %", "decrease of 4%"]], [5, "consecutive even", ["22 and 24", "22,24", "22, 24", "24 and 22", "22 & 24"]],
    [5, "2 < 3n", ["2,3,4,5", "n=2,3,4,5", "2, 3, 4 or 5", "5,4,3,2", "2 3 4 5"]], [7, "one angle of 70", ["110,70,110", "110°, 70°, 110°", "70,110,110"]],
    [7, "rhombus with ∠DAB", ["60,120,60,120", "60°,120°,60°,120°"]], [2, "7, 24, 25", ["yes", "Yes", "right-angled", "yes it is"]],
    [9, "smallest side 9", ["12 and 15", "12,15", "15 and 12"]], [11, "midpoint of (2,4)", ["(5,7)", "5,7", "(5, 7)"]],
    [12, "P(red)?", ["5/8", "0.625", "62.5%"]], [13, "tan 60°", ["√3", "sqrt3", "1.73", "1.732"]], [16, "cylinder radius 5", ["200π", "200pi", "628.3"]],
    [17, "x² − 25 = 0", ["x=±5", "±5", "5,-5", "-5 or 5", "x=5 or x=-5"]], [17, "x² − 4x − 1", ["x=2±√5", "2+√5,2-√5", "2±sqrt(5)"]], [17, "reciprocal", ["3 or 1/3", "1/3, 3", "x=1/3 or x=3"]],
    [18, "3 identical taps", ["80", "80 min", "1 hour 20 min", "1h20m"]], [18, "55 litres", ["82.50", "$82.5", "82.5"]], [6, "T = 2π√(L/g)", ["L=gT²/(4π²)", "gT^2/(4pi^2)", "gT²/4π²"]],
    [6, "y = 3x + 2", ["x=(y−2)/3", "(y-2)/3", "(y-2)÷3", "y/3-2/3"]], [14, "y = x + 2 and 2x", ["x=3, y=5", "(3,5)", "y=5, x=3", "x=3 and y=5", "3, 5"]],
    [19, "100/9", []]];
  console.log("\nTYPED-FORMS AUDIT");
  forms.forEach(([c, f, tries]) => { const q = Q(c, f); if (!q) return console.log("  (question not found: " + f + ")"); tries.forEach(t => console.log(`  ch${c} [${q.a}] "${t}" -> ${A.isCorrect(t, q) ? "accepted" : "rejected"}`)); });
}
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
