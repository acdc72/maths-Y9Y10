// Round 2: tolerance rule, unordered flag, proof questions, pool sizes, near-duplicates.
// Usage: node round2.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"); const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const A = new Function("document", "localStorage", "firebase", "console", code + ";return{isCorrect,CHAPTERS,isProof,pickQuestions};")({ getElementById: () => null }, { getItem: () => null, setItem() {} }, undefined, { warn() {}, error() {}, log() {} });
let pass = 0, fail = 0; const fails = []; const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); };
const R = (u, a, alts, extra) => ok(A.isCorrect(u, { a, alts, ...extra }), `CORRECT "${u}" vs "${a}"`);
const W = (u, a, alts, extra) => ok(!A.isCorrect(u, { a, alts, ...extra }), `WRONG   "${u}" vs "${a}"`);
// 1. tolerance: half a unit of the last decimal place
W("43.95", "44.0", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); W("44.05", "44.0", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); W("43.94", "44.0", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); W("44.06", "44.0", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); R("44", "44.0"); R("44.000", "44.0");
R("1715.5", "1716", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); R("1716.5", "1716", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); W("1715.4", "1716", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); W("1716.6", "1716", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" });
R("11999.5", "$12,000", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); R("$12,000", "12000"); W("11999.4", "$12,000", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); R("12000.5", "$12,000", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" });
R("82.5", "82.50"); R("$82.50", "82.50"); W("82.6", "82.50", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); R("1/2", "0.5"); R("0.5", "1/2");
R("1.67", "5/3"); W("1.7", "5/3"); W("2", "5/3"); R("10/6", "5/3"); W("1.66", "5/3");
W("4.9", "4.97", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); R("5", "4.97", ["5.0"]); W("4.94", "4.97", ["5.0"]); R("24.9", "25", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); W("24.4", "25", undefined, { q: "(correct to the nearest whole number / 1 d.p.)" }); R("36.9", "36.87°", ["36.9°", "37°"]);
const Q = (cid, frag) => A.CHAPTERS.find(c => c.id === cid).questionPool.find(q => q.q.includes(frag));
ok(A.isCorrect("1.73", Q(13, "tan 60°")) && !A.isCorrect("1.7", Q(13, "tan 60°")), "tan 60°: 1.73 accepted, 1.7 rejected");
ok(!A.isCorrect("5", Q(13, "ladder makes 65°")) && !A.isCorrect("5.0", Q(13, "ladder makes 65°")) && A.isCorrect("4.97", Q(13, "ladder makes 65°")), "ladder: 5 and 5.0 wrong (2 d.p. asked), 4.97 right");
// 4. unordered
const U = (cid, frag, reply, want) => { const q = Q(cid, frag); ok(!!q && A.isCorrect(reply, q) === want, `unordered ch${cid} "${frag}" "${reply}" -> ${want}`); };
U(5, "consecutive even", "24 and 22", true); U(5, "consecutive even", "22, 24", true); U(5, "consecutive even", "22", false); U(5, "consecutive even", "22 and 26", false); U(5, "consecutive even", "22 and 24 and 26", false);
U(9, "smallest side 9", "15 and 12", true); U(9, "smallest side 9", "15, 12 cm", true); U(14, "sum to 50", "18, 32", true);
U(14, "perimeter 44", "9 and 13", true); U(17, "area 24 cm²", "6 and 4", true); U(17, "consecutive positive integers", "12 and 11", true); U(17, "consecutive positive integers", "11 and 13", false);
ok(!A.isCorrect("27, 23", Q(14, "Adult tickets")), "not unordered: adults/children order still matters");
ok(!A.isCorrect("120, 60, 120, 60", Q(7, "rhombus with ∠DAB")), "not unordered: named angle list ∠A..∠D order still matters");
ok(!A.isCorrect("5 and 9", Q(14, "Twice a first number")), "not unordered: first/second number order still matters");
ok(!A.isCorrect("x+22, 24", Q(5, "consecutive even")), "unordered rejects extra algebra");
// 3. proof questions
const proofs = A.CHAPTERS.flatMap(c => c.questionPool.filter(A.isProof).map(q => `ch${c.id}: ${q.q.slice(0, 50)}`));
ok(proofs.length === 5, `5 proof questions found (${proofs.length}): ${proofs.join(" | ")}`);
ok(A.CHAPTERS.every(c => c.questionPool.filter(A.isProof).every(q => q.h && q.h.length > 60)), "every proof question has a model proof");
// 2. pool sizes and regen
A.CHAPTERS.forEach(ch => { const n = { A: 0, B: 0, C: 0, D: 0 }; ch.questionPool.forEach(q => n[q.s]++);
  ok(n.A >= 8 && n.B >= 8 && n.C >= 5 && n.D >= 4, `ch${ch.id} pool ${JSON.stringify(n)}`);
  let fresh = 0; for (let i = 0; i < 50; i++) { const s1 = new Set(A.pickQuestions(ch.questionPool)), s2 = A.pickQuestions(ch.questionPool); if (s2.some(q => !s1.has(q))) fresh++; }
  ok(fresh >= 45, `ch${ch.id} New Questions gives a different set (${fresh}/50)`); });
// near-duplicates: word overlap between any two questions in a chapter
const words = s => new Set(s.toLowerCase().replace(/<[^>]+>/g, " ").match(/[a-z]+|\d+(?:\.\d+)?|[²³√π]/g) || []);
const dup = []; A.CHAPTERS.forEach(ch => { const P = ch.questionPool; for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) {
  const a = words(P[i].q), b = words(P[j].q); const inter = [...a].filter(t => b.has(t)).length, jac = inter / (a.size + b.size - inter);
  if (jac >= 0.6) dup.push(`ch${ch.id} (${jac.toFixed(2)}) "${P[i].q}"  ~  "${P[j].q}"`); } });
console.log(`round-2 tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`info: similar-wording pairs (word overlap ≥ 0.6; pass "v" to list): ${dup.length}`); if (process.argv[3] === "v") dup.forEach(d => console.log("  " + d));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
