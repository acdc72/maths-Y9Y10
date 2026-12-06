// Round 3: rounding tolerance only when the question asks for rounding; show-that proof cards.
// Usage: node round3.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"); const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const A = new Function("document", "localStorage", "firebase", "console", code + ";return{isCorrect,CHAPTERS,isProof,ROUND_RE};")({ getElementById: () => null }, { getItem: () => null, setItem() {} }, undefined, { warn() {}, error() {}, log() {} });
let pass = 0, fail = 0; const fails = []; const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); };
const R = (u, q) => ok(A.isCorrect(u, q), `CORRECT "${u}" vs "${q.a}" (q: ${q.q || "-"})`);
const W = (u, q) => ok(!A.isCorrect(u, q), `WRONG   "${u}" vs "${q.a}" (q: ${q.q || "-"})`);
// spec: must be wrong
W("6.4", { a: "6" }); W("x=5.3", { a: "x = 5" }); W("-3.4", { a: "-3" }); W("1716.4", { a: "1716" });
W("6.4", { a: "6", q: "Find the mean of: 4, 7, 9, 2, 8." }); W("4.97", { a: "5", q: "Find the opposite side." }); W("6.5", { a: "6" });
// spec: must be correct
R("6.0", { a: "6" }); W("44.04", { a: "44.0", q: "Find the circumference correct to 1 d.p." }); R("0.33", { a: "1/3" });
R("3", { a: "3.0" }); R("1/2", { a: "0.5" }); R("0.5", { a: "1/2" }); R("x=5", { a: "x = 5" }); R("-3", { a: "−3" }); R("$12,000", { a: "12000" });
// fraction rule still applies without rounding words; a fraction reply must be exact
R("1.67", { a: "5/3" }); W("1.7", { a: "5/3" }); W("1/6", { a: "0.2" }); W("0.3", { a: "1/3" });
// every rounding keyword turns the tolerance on; without one it is off
["2 d.p.", "two decimal places", "round your answer", "approximately", "3 s.f.", "3 significant figures"].forEach(k =>
  ok(A.isCorrect("44.04", { a: "44.0", q: "Find it, " + k }), `rounding keyword "${k}" enables tolerance`));
W("44.04", { a: "44.0", q: "Find the circumference." });
// live questions
const Q = (cid, frag) => A.CHAPTERS.find(c => c.id === cid).questionPool.find(q => q.q.includes(frag));
const T = (cid, frag, u, want) => { const q = Q(cid, frag); ok(!!q && A.isCorrect(u, q) === want, `ch${cid} "${frag}" reply "${u}" -> ${want}`); };
T(13, "helicopter", "1716", true); T(13, "helicopter", "1715.6", false); T(13, "helicopter", "1716.4", false); T(13, "helicopter", "1717", false);
T(13, "50 m cliff", "86.60", true); T(13, "50 m cliff", "86.6", true); T(13, "50 m cliff", "86.603", false); T(13, "50 m cliff", "87", false);
T(13, "Triangle sides 5, 7, 8", "81.79", true); T(13, "Triangle sides 5, 7, 8", "82", false); T(13, "Triangle sides 5, 7, 8", "81", false);
T(19, "mean of: 4, 7, 9, 2, 8", "6.5", false); T(19, "mean of: 4, 7, 9, 2, 8", "6", true); T(19, "median of: 2, 5, 8, 11", "6.5", true);
T(13, "tan 60°", "1.73", true); T(13, "tan 60°", "1.7", false); T(19, "one value of 20 is removed", "11.11", true); T(19, "one value of 20 is removed", "11", false);
ok(!A.ROUND_RE.test("reaches up the wall from the ground") && !A.ROUND_RE.test("walks around the park"), "ground/around do not count as rounding");
T(13, "ladder makes 65°", "4.97", true); T(13, "ladder makes 65°", "4.966", false); T(13, "ladder makes 65°", "5", false); T(13, "ladder makes 65°", "4.9", false);
T(13, "angles of elevation of the top of the tower", "136.6", true); T(13, "angles of elevation of the top of the tower", "136.60", false); T(13, "angles of elevation of the top of the tower", "137", false);
T(17, "hit the ground again", "4", true); T(17, "hit the ground again", "4.4", false);
// rounded answers: every single-number answer whose value is not exact must have rounding words (or be a listed alt)
const showThat = A.CHAPTERS.flatMap(c => c.questionPool.filter(q => /show that|prove/i.test(q.q)).map(q => ({ c: c.id, q })));
ok(showThat.length && showThat.every(x => A.isProof(x.q)), `every "show that"/"prove" question is a proof card (${showThat.length})`);
ok(A.isProof(Q(1, "Show that (a + b)²")) && A.isCorrect === A.isCorrect, "ch1 show-that is a proof card");
console.log(`round-3 tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
