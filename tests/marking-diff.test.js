// Marking diff = 0 (docs/courses-design.md 2.9): for every Year 9 question (Practice and assessment bank), isCorrect on
// the stored answer, every alt, every other answer of the same chapter and level (the cross-check) and a few changed
// forms gives the same result with main's index.html and with this one. The course layer must not change marking.
// Usage: node marking-diff.test.js [index.html]   (main = git show origin/main:index.html, or main)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const file = process.argv[2] || path.join(__dirname, "..", "index.html");
function loadHtml(h) {
  const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
  const el = () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: el, querySelectorAll: () => [], createElement: el, body: el() };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{CHAPTERS:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT,isCorrect};")(
    document, { getItem: () => null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "x", search: "" }, () => 0);
}
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
let mainHtml = "";
for (const ref of ["origin/main", "main"]) { try { mainHtml = execSync(`git show ${ref}:index.html`, { cwd: path.join(__dirname, ".."), encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); break; } catch (e) {} }
if (!mainHtml) { ok(false, "main's index.html could not be read with git"); console.log("RESULT 0/1"); process.exit(1); }
const M = loadHtml(mainHtml), B = loadHtml(fs.readFileSync(file, "utf8"));
const qs = A => [...A.CHAPTERS.flatMap(c => c.questionPool), ...A.ASSESSMENT];
const mq = new Map(qs(M).map(q => [q.id, q])), bq = qs(B);
ok(bq.length === mq.size && bq.every(q => mq.has(q.id)), `the same ${bq.length} Year 9 questions on main and here`);
const tryMark = (A, u, q) => { try { return A.isCorrect(u, q); } catch (e) { return "error"; } };
let n = 0, diffs = [], correctOk = 0;
for (const q of bq) {
  const m = mq.get(q.id); if (!m) continue;
  const peers = bq.filter(o => o !== q && o.ch === q.ch && o.s === q.s).map(o => o.a);
  const inputs = [q.a, ...(q.alts || []), ...peers, q.a + "1", "-" + q.a, String(q.a).replace(/\d/, d => (+d + 1) % 10), "", "0"];
  for (const u of inputs) {
    if (typeof u !== "string") continue;
    const a = tryMark(M, u, m), b = tryMark(B, u, q); n++;
    if (a !== b) diffs.push(`${q.id} "${u}": main ${a}, here ${b}`);
  }
  if (tryMark(B, q.a, q) === true) correctOk++;
}
ok(!diffs.length, `marking diff = 0 over ${n} (question, answer) pairs` + (diffs.length ? " — " + diffs.slice(0, 5).join("; ") : ""));
ok(correctOk === bq.length, `every stored answer is marked correct here (${correctOk}/${bq.length})`);
console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
