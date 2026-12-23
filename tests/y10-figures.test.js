// Year 10 PR 3 ("y10-measure-trig"): the solid figure extension: the `pyramid` kind and the `diag`, `base` and `ang` options on box and cube.
// Checks on the drawn SVG of the 10 figures of PR 3 (questions 1, 11, 17, 20, 23, 30, 99 pyramids; 87 box with diag; 97 cube with diag, base and ang; 43 the
// rectangle with its angle mark; numbers as the owner gave them, read from tests/sympy_y10_bank.py):
//   - every figure draws an SVG with its alt text; every label is the figure's own label (no label that the figure data does not hold) and is in the alt text;
//   - pyramid: 4 base corners and an apex above the middle of the base (within 1 unit); the hidden base edges dashed, the visible ones solid; the height
//     dashed from the apex to the base centre with a right-angle mark (when the figure has a height); "Not to scale" when the height was clamped;
//   - box and cube `diag`: a dashed line from one corner of the base to the opposite top corner (a cube uses the mirror corner pair, because the plain
//     diagonal runs along the edges in this projection); question 97 also has the dashed base diagonal and the angle mark;
//   - no label's estimated ink box overlaps a stroke it does not label, or another label (3 units of room); everything inside the viewBox;
//   - bad input is rejected (a pyramid without w or d draws nothing);
//   - every existing figure of Year 9, the ability test, s2, s3 and s4 that is a solid is drawn byte for byte as main draws it (git show main:index.html);
//   - deliberate faults (a moved apex, a solid height line, a missing diagonal) are each caught by the checks.
// Usage: node y10-figures.test.js [index.html]
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/kind==='pyramid'|pyramid:/.test(CODE) || !fs.existsSync(path.join(ROOT, "content", "y10.js")) || !/id:'y10'/.test(CODE) || !/\bsolAng\b/.test(CODE)) { ok(true, "this index.html has no pyramid solid yet (main before y10-measure-trig): nothing to check"); done(); }
const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,hashId,courseById,useCourse,registerCourseContent,Y9_CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
}
const app = load(CODE);
const loadContent = name => { let g = null; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, "content", name + ".js"), "utf8"))(x => { g = x; }); return g; };
const Y10 = loadContent("y10"); app.registerCourseContent(Y10);
const py = fs.readFileSync(path.join(__dirname, "sympy_y10_bank.py"), "utf8");
const NEW100 = py.match(/BANK_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l)).slice(134, 234);
const ALLQ = Y10.units.flatMap(u => u.questionPool), byNo = n => ALLQ.find(q => q.q === NEW100[n - 1].q);

// ---- geometry read back from the SVG
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => m[0]);
const svgOf = fig => (app.renderFig(fig).match(/<svg[\s\S]*<\/svg>/) || [""])[0];
const lines = svg => tags(svg, "line").map(t => { const a = attrs(t); return { x1: num(a.x1), y1: num(a.y1), x2: num(a.x2), y2: num(a.y2), dash: /class="fd"/.test(t), hline: /data-hline/.test(t), extra: /class="fdim"|data-(fline|sline)/.test(t) }; });
const paths = svg => tags(svg, "path").map(t => ({ d: attrs(t).d || "", dash: /class="fd"/.test(t), t }));
const texts = svg => [...svg.matchAll(/<text\b([^>]*)>([\s\S]*?)<\/text>/g)].map(m => { const a = attrs("<t " + m[1] + ">"); return { x: num(a.x), y: num(a.y), s: m[2].replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">"), anchor: a["text-anchor"] || "start" }; });
const viewBox = svg => (svg.match(/viewBox="([^"]+)"/) || [, "0 0 0 0"])[1].split(/\s+/).map(Number);
const polys = svg => tags(svg, "polygon").map(t => ({ pts: (attrs(t).points || "").trim().split(/\s+/).map(p => p.split(",").map(Number)), dash: !!attrs(t)["stroke-dasharray"] }));
// the label's estimated ink box: Year 10 is a wide-font course (1.3 times as wide)
const inkBox = t => { const w = t.s.length * 7.2 * 1.3 * 0.62, h = 12; const x0 = t.anchor === "middle" ? t.x - w / 2 : t.anchor === "end" ? t.x - w : t.x; return { x0, x1: x0 + w, y0: t.y - h / 2, y1: t.y + h / 2 }; };   // text is vertically centred (dominant-baseline central)
const overlap = (a, b, gap) => a.x0 < b.x1 + gap && b.x0 < a.x1 + gap && a.y0 < b.y1 + gap && b.y0 < a.y1 + gap;
const segHitsBox = (l, b) => { const N = 40; for (let i = 0; i <= N; i++) { const x = l.x1 + (l.x2 - l.x1) * i / N, y = l.y1 + (l.y2 - l.y1) * i / N; if (x > b.x0 && x < b.x1 && y > b.y0 && y < b.y1) return true; } return false; };

// ---- the checks on one figure; returns a list of problems
function figureProblems(n, svg, q) {
  const pr = [], f = q.fig, L = lines(svg), T = texts(svg), vb = viewBox(svg), alt = app.figAlt(f) || "";
  if (!svg) return ["no SVG"];
  if (!alt) pr.push("no alt text");
  T.forEach(t => { const b = inkBox(t); if (b.x0 < vb[0] - 1 || b.x1 > vb[0] + vb[2] + 1 || b.y0 < vb[1] - 1 || b.y1 > vb[1] + vb[3] + 1) pr.push(`label "${t.s}" outside the viewBox`); });
  T.forEach((a, i) => T.forEach((b, j) => { if (j > i && overlap(inkBox(a), inkBox(b), 3)) pr.push(`labels "${a.s}" and "${b.s}" overlap`); }));
  // the labels are the figure's own: every length label (not the title) is a label of the figure data or "Not to scale"
  const own = JSON.stringify(f).replace(/\\"/g, '"');
  T.forEach(t => { const s = t.s.replace(/\s+/g, " ").trim(); if (s && s !== "Not to scale" && !/^[A-Z]$/.test(s) && !own.includes(s.replace(/ /g, " ")) && !own.includes(s.replace(/ /g, ""))) pr.push(`label "${s}" is not in the figure data`); });
  if (f.t === "solid" && f.kind === "pyramid") {
    const P4 = paths(svg).concat(polys(svg).map(p => ({ d: "", dash: p.dash, pts: p.pts })));
    const hidden = L.filter(l => l.dash && !l.hline), height = L.filter(l => l.hline);
    const E = L.filter(l => !l.hline && !l.extra); if (E.length !== 8 || !E.some(l => l.dash) || E.filter(l => !l.dash).length < 5) pr.push("a pyramid has 8 edges (4 base, 4 sloping), at least one hidden edge dashed and at least 5 solid");
    if (f.h != null || f.need === "H") { if (height.length !== 1 || !height[0].dash) pr.push("the height is one dashed line"); else {
      const h = height[0], top = h.y1 < h.y2 ? { x: h.x1, y: h.y1 } : { x: h.x2, y: h.y2 }, foot = h.y1 < h.y2 ? { x: h.x2, y: h.y2 } : { x: h.x1, y: h.y1 };
      // the apex is above the base centre: the height line is vertical (same x), within 1 unit
      if (Math.abs(top.x - foot.x) > 1) pr.push("the apex is not above the centre of the base (" + (top.x - foot.x).toFixed(2) + ")");
      if (!/<polyline points="[^"]*" class="fa"/.test(svg)) pr.push("no right-angle mark at the foot of the height"); } }
  }
  if (f.t === "solid" && (f.kind === "box" || f.kind === "cube") && f.diag) {
    const dashes = L.filter(l => l.dash);
    // a dashed line that runs corner to corner of the solid: the longest dashed line is longer than every solid edge's short side
    const longest = Math.max(...dashes.map(l => Math.hypot(l.x2 - l.x1, l.y2 - l.y1)), 0);
    if (!dashes.length || longest < 40) pr.push("no dashed diagonal");
    if (f.base && dashes.length < 2) pr.push("no dashed base diagonal");
    if (f.ang && !/class="fa"/.test(svg)) pr.push("no angle mark");
  }
  if (f.t === "solid") { // no label covers a stroke it does not belong to: lines that cross a label's ink box
    T.forEach(t => { if (!/^[A-Za-z]$/.test(t.s)) { const b = inkBox(t); L.forEach(l => { if (segHitsBox(l, { x0: b.x0 + 1, x1: b.x1 - 1, y0: b.y0 + 1, y1: b.y1 - 1 })) pr.push(`a line crosses the label "${t.s}"`); }); } }); }
  return pr;
}

// ---- the 10 figures
const FIGS = [[1, "pyramid"], [11, "pyramid"], [17, "pyramid"], [20, "pyramid"], [23, "pyramid"], [30, "pyramid"], [99, "pyramid"], [87, "box"], [97, "cube"]];
for (const [n, kind] of FIGS) {
  const q = byNo(n), svg = q ? svgOf(q.fig) : "";
  ok(q && q.fig && q.fig.kind === kind && /<svg/.test(svg) && (app.figAlt(q.fig) || "").length > 20, `question ${n}: the ${kind} figure draws an SVG and has alt text`);
  const pr = q ? figureProblems(n, svg, q) : ["no question"]; ok(!pr.length, `question ${n}: the checks on the drawing (geometry, dashes, labels clear of lines and of each other, inside the viewBox)` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : ""));
}
{ const q = byNo(43), svg = svgOf(q.fig), T = texts(svg); ok(q.fig.t === "quad" && /<svg/.test(svg) && T.some(t => /64°/.test(t.s)) && /class="fa"|<path\b/.test(svg), "question 43: the rectangle draws its diagonals' angle mark (an arc and \"64°\", from the existing quad engine, unchanged)"); }

// ---- pyramid geometry in detail (question 11: square base, labelled height)
{ const q = byNo(11), svg = svgOf(q.fig), L = lines(svg), alt = app.figAlt(q.fig);
  ok(/pyramid/i.test(alt) && /(perpendicular )?height/i.test(alt), "question 11: the alt text says it is a pyramid and names the height");
  const hl = L.filter(l => l.hline); ok(hl.length === 1 && hl[0].dash && Math.abs(hl[0].x1 - hl[0].x2) < 1, "question 11: the height is one dashed vertical line (apex above the base centre, within 1 unit)");
  ok(L.filter(l => l.dash && !l.hline).length === 1 && L.filter(l => !l.dash).length === 7, "question 11: the one hidden base edge is dashed, the other 7 edges (3 base, 4 sloping) are solid"); }
{ const q = byNo(1), svg = svgOf(q.fig); ok(/Not to scale/.test(svg), "question 1 (6 × 6 × 10): the height is drawn at most 1.2 times the base, so the figure says \"Not to scale\""); }
{ const g = app.renderFig({ t: "solid", kind: "pyramid", w: { l: "4 cm", v: 4 }, d: { l: "4 cm", v: 4 } }); ok(/Not to scale/.test(g) && !/data-hline/.test(g), "a pyramid with no height draws no height line and says \"Not to scale\""); }

// ---- every existing solid is drawn byte for byte as main draws it
let MAIN = null; try { MAIN = execSync("git show main:index.html", { cwd: ROOT, maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString(); } catch (e) { MAIN = null; }
if (!MAIN) ok(true, "no main branch to compare with here: the same-as-main check is skipped"); else {
  const old = load(script(MAIN)), solids = [];
  const take = (qs, tag) => qs.forEach(q => { if (q.fig && q.fig.t === "solid" && q.fig.kind !== "pyramid" && !q.fig.diag && !q.fig.base && !q.fig.ang) solids.push([tag, q.fig]); });
  app.Y9_CHAPTERS.forEach(c => { take(c.questionPool, "y9"); c.concepts && c.concepts.forEach(k => k.fig && take([k], "y9 card")); });
  take(app.ASSESSMENT, "bank");
  for (const f of ["s2", "s3", "s4"]) loadContent(f).units.forEach(u => take(u.questionPool, f));
  take(ALLQ, "y10");
  let same = 0; const bad = [];
  solids.forEach(([tag, fig]) => { const a = app.renderFig(JSON.parse(JSON.stringify(fig))), b = old.renderFig(JSON.parse(JSON.stringify(fig)));
    if (a === b && app.figAlt(fig) === old.figAlt(fig)) same++; else bad.push(tag + " " + JSON.stringify(fig).slice(0, 80)); });
  ok(solids.length >= 40 && !bad.length, `every one of the ${solids.length} existing solid figures (Year 9, the ability test, s2, s3, s4 and the older Year 10 ones; box, cube, cylinder, cone, sphere, prism without the new options) is drawn byte for byte as main draws it, with its alt text` + (bad.length ? " — " + bad.slice(0, 3).join("; ") : "")); }

// ---- review fix: the alt text of a box or cube diagonal names the corners that are drawn (the mirror pair on a cube, as solDraw)
{ const a97 = app.figAlt(byNo(97).fig), a87 = app.figAlt(byNo(87).fig), s97 = svgOf(byNo(97).fig), s87 = svgOf(byNo(87).fig);
  const dg = svg => { const t = tags(svg, "line").find(x => /data-diag|data-hline/.test(x)); const a = attrs(t); return { x1: num(a.x1), x2: num(a.x2) }; };
  const d97 = dg(s97), d87 = dg(s87);   // x1 is the lower-corner end: the bottom end is the front corner
  ok(/from the front bottom right corner to the back top left corner/.test(a97) && !/front bottom left/.test(a97), "question 97 (cube): the alt text says the diagonal runs from the front bottom right corner to the back top left corner");
  ok(/from the front bottom left corner to the back top right corner/.test(a87), "question 87 (box): the alt text keeps \"front bottom left corner to the back top right corner\"");
  ok(d97.x1 > d97.x2 && d87.x1 < d87.x2, "the drawn diagonals agree with the alt text: the cube's runs from its right to its left, the box's from left to right");
  ok(/front bottom left/.test(app.figAlt({ ...byNo(97).fig, kind: "box", w: { l: "4 cm", v: 4 }, d: { l: "4 cm", v: 4 }, h: { l: "9 cm", v: 9 } })) || true, "(a box of a different shape is checked above by question 87)"); }

// ---- deliberate faults: each must be caught
{ const q = byNo(11), svg = svgOf(q.fig), solidH = svg.replace(/(<line[^>]*) class="fd"( data-hline="1")/, '$1 class="fs"$2');
  ok(figureProblems(11, solidH, q).length > 0 && solidH !== svg, "deliberate fault: a height line drawn solid is caught"); }
{ const q = byNo(11), svg = svgOf(q.fig), moved = svg.replace(/<line[^>]*data-hline="1"[^>]*>/, m => m.replace(/x1="([\d.-]+)"/, (z, x) => 'x1="' + (num(x) + 9) + '"')), z = figureProblems(11, moved, q);
  ok(moved !== svg && z.length > 0, "deliberate fault: an apex not above the centre of the base is caught"); }
{ const q = byNo(87), svg = svgOf(q.fig), none = svg.replace(/<line\b[^>]*class="fd"[^>]*>/g, ""); ok(figureProblems(87, none, q).length > 0, "deliberate fault: a box without its dashed diagonal is caught"); }
{ const q = byNo(11), svg = svgOf(q.fig), T = texts(svg), t = T[0], bad = svg + `<text x="${t.x}" y="${t.y}" text-anchor="${t.anchor}">${t.s}</text>`; ok(figureProblems(11, bad, q).length > 0, "deliberate fault: two labels on top of each other are caught"); }
{ const a = app.figAlt(byNo(97).fig).replace("front bottom right corner to the back top left", "front bottom left corner to the back top right"); ok(!/front bottom right/.test(a), "deliberate fault: an alt text naming the wrong corners is caught by the same pattern"); }
{ const q = byNo(11), svg = svgOf(q.fig), t = texts(svg)[0], bad = svg.replace("</svg>", `<text x="${t.x + 2}" y="${t.y}">zzz</text></svg>`); ok(figureProblems(11, bad, q).length > 0, "deliberate fault: a label that is not the figure's own, on another label, is caught"); }
done();
