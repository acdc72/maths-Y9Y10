// Table figures (chore/table-fit-fonts): a table without compact: true is drawn and styled exactly as main draws it.
//   - every table figure (freqtable, stemleaf) of Year 9 (questions and cards), the assessment bank, Stage 4, Stage 2,
//     Stage 3 and the fixture courses renders byte for byte as origin/main's renderFig renders it, in the Year 9 layout
//     and in a course's (wide-font) layout, and only a figure with compact: true has the fig-compact class;
//   - every CSS rule that styles a table figure (a selector naming fig-table, fig-freq or fig-stemleaf) is the same as
//     main's, except rules whose every selector needs .fig-compact (those reach compact tables only);
//   - the compact tables: their rules set a smaller font and narrower cells, and the s3 timetables (train and bus) are
//     the compact ones.
// Then deliberate faults must each be caught. Usage: node table-render.test.js [index.html]
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const HTML = fs.readFileSync(file, "utf8");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const style = html => [...html.matchAll(/<style>([\s\S]*?)<\/style>/g)].map(m => m[1]).join("\n");
function load(code) {
  const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[],setActive(c){const o=ACTIVE;ACTIVE=c;return o;}};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {}, addEventListener() {} }, { onLine: true },
    { log() {}, warn() {}, error() {} }, { hostname: "x", search: "" }, () => 0);
}
function content(rel) {
  const p = path.join(ROOT, rel); if (!fs.existsSync(p)) return [];
  let got = null; new Function("registerCourseContent", "registerMockBank", fs.readFileSync(p, "utf8"))(x => { got = x; },  // the OC bank (content/oc.js, Phase 4b-1) as one unit
    x => { got = { units: [{ id: "oc", num: "OC bank", concepts: [], questionPool: x.questions }] }; }); return got ? got.units : [];
}
const COURSES = [["s4", "content/s4.js"], ["s2", "content/s2.js"], ["s3", "content/s3.js"], ["oc", "content/oc.js"], ["fx", "tests/fixtures/fx-course.js"],
  ["fxf", "tests/fixtures/fx-figures-2b.js"], ["fxg", "tests/fixtures/fx-figures-2b2.js"], ["fxh", "tests/fixtures/fx-figures-2b3.js"],
  ["fxi", "tests/fixtures/fx-figures-2b4.js"], ["fxj", "tests/fixtures/fx-figures-2b5.js"], ["fxm", "tests/fixtures/fx-marking.js"]];
const TABLE = f => f && (f.t === "freqtable" || f.t === "stemleaf");
function tables(A) {   // this branch's content (main's engine draws the same data)
  const out = [], add = (w, f) => { if (TABLE(f)) out.push([w, f]); };
  A.CHAPTERS.forEach(ch => { ch.questionPool.forEach(q => add(`Year 9 ${q.id}`, q.fig)); (ch.concepts || []).forEach((c, k) => (c.figs || []).forEach((f, j) => add(`Year 9 ch ${ch.id} card ${k} fig ${j}`, f))); });
  A.ASSESSMENT.forEach(q => add(`bank ${q.id}`, q.fig));
  for (const [nm, rel] of COURSES) content(rel).forEach(u => { u.questionPool.forEach((q, i) => add(`${nm} unit ${u.id} q${i + 1}`, q.fig)); (u.concepts || []).forEach((c, k) => (c.figs || []).forEach((f, j) => add(`${nm} unit ${u.id} card ${k} fig ${j}`, f))); });
  return out;
}
const LAYOUTS = [null, { id: "zz", inline: false }];   // Year 9's layout, and any other course's (wide-font) layout
const draw = (A, f) => LAYOUTS.map(c => { const o = c ? A.setActive(c) : null; try { return A.renderFig(f); } catch (e) { return "error " + e.message; } finally { if (c) A.setActive(o); } }).join("\u0000");
// CSS rules, innermost (inside @media too): [selector list, body]
const rules = css => [...css.replace(/\/\*[\s\S]*?\*\//g, "").matchAll(/([^{}]+)\{([^{}]*)\}/g)].map(m => [m[1].trim().replace(/\s+/g, " "), m[2].trim()]);
const TABLE_SEL = /fig-table|fig-freq|fig-stemleaf/;
const compactOnly = sel => sel.split(",").every(s => /\.fig-compact\b/.test(s));
const tableRules = css => rules(css).filter(([s]) => TABLE_SEL.test(s) && !compactOnly(s)).map(r => r.join("{"));

let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
let MAIN = null, REF = null;
for (const ref of ["origin/main", "main"]) { try { MAIN = execSync(`git show ${ref}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); REF = ref; break; } catch (e) {} }
if (!MAIN) { ok(false, "main's index.html could not be read (git show origin/main:index.html)"); console.log(`RESULT ${P}/${P + F}`); process.exit(1); }
const M0 = load(script(MAIN));

function check(html, tag, quiet) {
  const A = load(script(html)), T = tables(A), res = [];
  const plain = T.filter(([, f]) => !f.compact), comp = T.filter(([, f]) => f.compact);
  const changed = plain.filter(([, f]) => draw(A, f) !== draw(M0, f)).map(([w]) => w);
  res.push([plain.length >= 20 && !changed.length, `${tag}every table figure without compact (${plain.length}: Year 9, the bank, s4, s2, s3, fixtures) renders byte for byte as ${REF} renders it, in the Year 9 and the course layout (${changed.length} changed${changed.length ? ": " + changed.slice(0, 4).join(", ") : ""})`]);
  const cls = T.filter(([, f]) => /fig-compact/.test(A.renderFig(f)) !== !!f.compact).map(([w]) => w);
  res.push([!cls.length, `${tag}only a table with compact: true has the fig-compact class (${comp.length} compact, ${plain.length} not)` + (cls.length ? " — " + cls.slice(0, 4).join(", ") : "")]);
  const mine = tableRules(style(html)), theirs = tableRules(style(MAIN));
  const gone = theirs.filter(r => !mine.includes(r)), added = mine.filter(r => !theirs.includes(r));
  res.push([mine.length >= 8 && !gone.length && !added.length && mine.join("}") === theirs.join("}"), `${tag}every CSS rule for table figures that is not for .fig-compact only (${mine.length} rules) is the same as ${REF}'s, in the same order` + (gone.length || added.length ? ` — gone: ${gone.slice(0, 2).join(" | ")}; new: ${added.slice(0, 2).join(" | ")}` : "")]);
  const cr = rules(style(html)).filter(([s]) => /fig-compact/.test(s));
  res.push([cr.length >= 1 && cr.every(([s]) => compactOnly(s)), `${tag}every rule naming fig-compact needs it in each of its selectors (${cr.map(([s]) => s).join(" ; ")})`]);
  if (!quiet) return res;
  return res.every(r => r[0]);
}
const A0 = load(script(HTML));
check(HTML, "").forEach(([c, m]) => ok(c, m));
const cr = rules(style(HTML)).filter(([s]) => /fig-compact/.test(s));
const fsz = (cr.find(([s, b]) => /font-size/.test(b)) || [, ""])[1], pad = (cr.find(([s, b]) => /padding/.test(b)) || [, ""])[1];
ok(/font-size:\s*\.88rem/.test(fsz) && /padding:\s*7px 8px/.test(pad), `compact tables: font-size .88rem (others .95rem) and cells 7px 8px (others 7px 16px) — "${fsz}", "${pad}"`);
const s4c = tables(A0).filter(([w, f]) => f.compact && w.startsWith("s4 "));
ok(!s4c.length || s4c.map(([w]) => w).sort().join() === "s4 unit 16 card 4 fig 0,s4 unit 17 card 1 fig 0,s4 unit 17 card 2 fig 0,s4 unit 18 card 2 fig 0", `s4-summary-cards: the compact Stage 4 tables are on 4 cards: ${s4c.map(([w]) => w).join(", ")}`);
const isS3card = w => /^s3 unit \d+ card /.test(w), s3k = tables(A0).filter(([w, f]) => f.compact && isS3card(w));
ok(!s3k.length || s3k.map(([w, f]) => w.replace(/ card .*/, ": ") + f.caption).sort().join("|") === "s3 unit 1: Place value|s3 unit 22: Bus timetable|s3 unit 3: Place value|s3 unit 8: 4.75 × 100", `s3-summary-cards: the compact Stage 3 card tables are on 4 cards: ${s3k.map(([w, f]) => `${w} (${f.caption})`).join(", ")}`);
const isS2card = w => /^s2 unit \d+ card /.test(w), s2k = tables(A0).filter(([w, f]) => f.compact && isS2card(w));
ok(!s2k.length || s2k.map(([w, f]) => w.replace(/ card .*/, ": ") + f.caption).sort().join("|") === "s2 unit 1: Place value|s2 unit 1: Place value|s2 unit 22: Favourite fruit|s2 unit 2: 100 × 63|s2 unit 5: 702 − 358", `s2-summary-cards: the compact Stage 2 card tables are on 5 cards: ${s2k.map(([w, f]) => `${w} (${f.caption})`).join(", ")}`);
const s3c = tables(A0).filter(([w, f]) => f.compact && !w.startsWith("oc ") && !w.startsWith("Year 9 ") && !w.startsWith("s4 ") && !isS3card(w) && !isS2card(w)), occ = tables(A0).filter(([w, f]) => f.compact && w.startsWith("oc "));
ok(s3c.length === 3 && s3c.every(([w]) => w.startsWith("s3 unit 22")) && new Set(s3c.map(([, f]) => f.caption)).size === 2 && s3c.some(([, f]) => f.caption === "Bus timetable") && s3c.some(([, f]) => f.caption === "Train timetable"),
  `the compact tables are the s3 unit 22 timetables: ${s3c.map(([w, f]) => `${w} (${f.caption})`).join(", ")}`);
// feature/y9-additions: three compact Year 9 tables in questions, the two tax tables (Ch 3) and the back-to-back stem-and-leaf table (Ch 19); y9-summary-cards: two on cards
const y9c = tables(A0).filter(([w, f]) => f.compact && w.startsWith("Year 9 "));
ok(y9c.map(([w]) => w).sort().join() === ["Year 9 19-0a3m8yr", "Year 9 3-1ovizuy", "Year 9 3-1rir0i4", "Year 9 ch 3 card 4 fig 0", "Year 9 ch 19 card 2 fig 0"].sort().join(),
  `the compact Year 9 tables are the two tax tables the back-to-back stem-and-leaf table, and the tables of the cards "Wages and income tax" and "Grouped data": ${y9c.map(([w, f]) => `${w} (${f.caption})`).join(", ")}`);
ok(occ.length === 1 && occ[0][1].caption === "Bus timetable", `the OC bank (Phase 4b-2) has one compact table, its bus timetable: ${occ.map(([w, f]) => `${w} (${f.caption})`).join(", ")}`);

// deliberate faults: each must be caught
function fault(name, from, to) {
  if (!HTML.includes(from)) { ok(false, `deliberate fault (${name}): the code to change was not found`); return; }
  let caught; try { caught = !check(HTML.replace(from, to), "", true); } catch (e) { caught = true; }
  ok(caught, `deliberate fault (${name}): caught`);
}
fault("smaller font for every table", ".fig-table.fig-compact{font-size:.88rem;}", ".fig-table{font-size:.88rem;}");
fault("narrower cells for every table", ".fig-table.fig-compact th,.fig-table.fig-compact td{padding:7px 8px;}", ".fig-table.fig-compact th,.fig-table td{padding:7px 8px;}");
fault("every frequency table drawn compact", "<table class=\"fig-table fig-freq${f.compact?' fig-compact':''}\">", "<table class=\"fig-table fig-freq fig-compact\">");
fault("a stem-and-leaf plot drawn differently", "<caption>${esc(f.caption||'Stem-and-leaf plot')}</caption>", "<caption>${esc(f.caption||'Stem and leaf plot')}</caption>");
console.log(`RESULT ${P}/${P + F}`);
process.exit(F ? 1 : 0);
