// Writes CHAPTERS (with the merged question pools) as JSON for the sympy check.
// Usage: node dump-chapters.js <index.html> <out.json>
const fs = require("fs");
const [src, out] = process.argv.slice(2);
if (!src || !out || !out.endsWith(".json")) { console.error("Usage: node dump-chapters.js <index.html> <out.json>"); process.exit(2); }
const h = fs.readFileSync(src, "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const A = new Function("document", "localStorage", "firebase", "console", code + ";return{CHAPTERS};")({ getElementById: () => null }, { getItem: () => null, setItem() {} }, undefined, { warn() {}, error() {}, log() {} });
fs.writeFileSync(out, JSON.stringify(A.CHAPTERS, null, 1));
