// feature/diagrams-step3a: coordinate grid (docs/diagram-audit.md 4.1 step 3, 5.8). The 16 HELPFUL Ch 11 questions have
// a grid figure; labels are copied from the question text; the answer never appears (no point, label or line end at
// an answer coordinate, no gradient, distance or intercept label, the line of an "equation" question stops before the
// y-axis); every point is drawn at its given coordinates; the axes cover every point with a margin; equal units on
// both axes; a line drawn for a given equation passes through two checked points; nothing outside the viewBox; alt text.
// Sketch rule (docs/diagram-audit.md 5.9): when the answer is a coordinate, a centre or an equation the figure is a
// sketch (style "sketch"): axes, arrows, x, y, O, points and what is drawn, but no grid lines, tick marks or tick
// numbers. The test lists every numbered grid whose answer is a coordinate pair or an equation and fails if there is one.
// Usage: node diagrams-step3a.test.js [path/to/index.html]   (default: ../index.html)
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
    ";return{CHAPTERS,renderFig,figAlt,gridEq:typeof gridEq==='function'?gridEq:null};")(document, { getItem: () => null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });
} catch (e) { console.log("FAIL the app script does not run: " + e.message); console.log("RESULT 0/1"); process.exit(1); }
if (!app.gridEq) { console.log("FAIL the coordinate grid engine is missing"); console.log("RESULT 0/1"); process.exit(1); }

const unesc = s => s.replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const squash = s => unesc(String(s).replace(/<[^>]+>/g, " ")).replace(/\s+/g, "");
const attrs = t => Object.fromEntries([...t.matchAll(/([\w-]+)="([^"]*)"/g)].map(m => [m[1], unesc(m[2])]));
const tags = (html, name) => [...html.matchAll(new RegExp(`<${name}\\b[^>]*?/?>(?:([^<]*)</${name}>)?`, "g"))].map(m => Object.assign(attrs(m[0]), { _text: m[1] != null ? unesc(m[1]) : "" }));
const num = s => +String(s).replace(/−/g, "-");
const pairs = s => ((s || "").match(/-?\d+(\.\d+)?/g) || []).map(Number).reduce((a, v, i, arr) => i % 2 ? a : a.concat([[v, arr[i + 1]]]), []);
const parse = html => {
  const g = (html.match(/data-grid="([^"]+)"/) || [])[1], vb = (html.match(/viewBox="([^"]+)"/) || [])[1];
  if (!g || !vb) return null;
  const [x0, x1, y0, y1, u, step] = g.split(" ").map(Number), [vx, vy, vw, vh] = vb.split(" ").map(Number);
  return { x0, x1, y0, y1, u, step, vb: [vx, vy, vx + vw, vy + vh], texts: tags(html, "text"), lines: tags(html, "line"), circles: tags(html, "circle"),
    polys: tags(html, "polygon"), paths: tags(html, "path") };
};
const all = app.CHAPTERS.flatMap(c => c.questionPool);

// ---- 1. which questions
const IDS = ["11-1plqjo0", "11-0s1524v", "11-0637rfn", "11-0zb39gd", "11-08d5v6g", "11-077xaq3", "11-182h7ud", "11-0gbeiy6", "11-1x9uihf", "11-14m6b2r",
  "11-11e0i8g", "11-1i1s886", "11-0of6ihr", "11-0o5di72", "11-0vclqsv", "11-0mp6ob7"];
// step 3b (diagrams-step3b.test.js) adds more grid figures in Ch 11 and Ch 17 and on cards; this suite checks the 16 of step 3a
const grid = all.filter(q => q.fig && q.fig.t === "grid" && IDS.includes(q.id));
ok(grid.length === 16 && IDS.every(id => grid.some(q => q.id === id)), `the 16 HELPFUL Ch 11 questions from the audit have a grid figure (${grid.length})`);
ok(grid.every(q => q.fig.need === "H"), "all 16 are HELPFUL (hidden when Show diagrams is off)");
ok(app.CHAPTERS.filter(c => c.concepts.some(k => (k.figs || []).some(f => f.t === "grid"))).every(c => [11, 14, 17, 18].includes(c.id)), "grid figures on Summary cards only in Ch 11, 14, 17 and 18 (step 3b and y9-summary-cards; checked by diagrams-step3b.test.js)");

for (const q of grid) {
  const f = q.fig, html = app.renderFig(f), G = parse(html), id = q.id, text = squash(q.q);
  if (!G) { ok(false, `${id}: draws an SVG grid`); continue; }
  const pts = f.pts.map(p => p.at), xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const px = ([x, y]) => [x * G.u, -y * G.u], near = (a, b, e = 0.6) => Math.abs(a[0] - b[0]) <= e && Math.abs(a[1] - b[1]) <= e;
  // labels from the question text
  const ptLabels = G.texts.filter(t => t["data-pto"]), engine = G.texts.filter(t => /\bftk\b/.test(t.class || "") || ["x", "y", "O"].includes(t._text) && !t["data-pto"]);
  const other = G.texts.filter(t => !ptLabels.includes(t) && !engine.includes(t));
    // a label is the point's name (if any) and its coordinates, each as written in the question ("A(1,3)" for "A=(1,3)")
  const fromText = t => { const m = t.match(/^([A-Z]?)(\(.*\))$/); return m && text.includes(squash(m[2])) && (!m[1] || new RegExp(`(^|[^A-Za-z])${m[1]}([^A-Za-z]|$)`).test(unesc(q.q))); };
  ok(ptLabels.length === f.pts.filter(p => p.l).length && ptLabels.every(t => fromText(t._text)), `${id}: every point label is copied from the question (${ptLabels.map(t => t._text).join(", ")})`);
  ok(f.pts.every(p => { const m = p.l.match(/\(([^)]*)\)/); const c = m && m[1].split(",").map(num); return c && c[0] === p.at[0] && c[1] === p.at[1]; }), `${id}: each label's coordinates are the point's coordinates`);
  ok(other.every(t => t._text === "?"), `${id}: the only other label is "?" (${other.map(t => t._text).join(", ") || "none"})`);
  ok(engine.filter(t => /\bftk\b/.test(t.class)).every(t => Number.isInteger(num(t._text)) && num(t._text) !== 0 && num(t._text) % G.step === 0), `${id}: tick numbers are whole multiples of the step ${G.step}`);
  // every plotted point at its given coordinates
  const dots = G.circles.filter(c => /\bfpt\b/.test(c.class));
  ok(dots.length === pts.length && f.pts.every(p => dots.some(d => d["data-at"] === p.at.join(" ") && near([+d.cx, +d.cy], px(p.at)))), `${id}: every point is drawn at its given coordinates`);
  // axes cover every point with a margin, and include the origin
  ok(G.x0 <= Math.min(0, ...xs) - 0.5 && G.x1 >= Math.max(0, ...xs) + 0.5 && G.y0 <= Math.min(0, ...ys) - 0.5 && G.y1 >= Math.max(0, ...ys) + 0.5,
    `${id}: axes x ${G.x0}…${G.x1}, y ${G.y0}…${G.y1} cover every point with at least half a unit to spare`);
  // to scale: grid lines one unit apart on both axes
  const gl = G.lines.filter(l => /\bfgl\b/.test(l.class)), vx = [...new Set(gl.filter(l => l.x1 === l.x2).map(l => +l.x1))].sort((a, b) => a - b), hy = [...new Set(gl.filter(l => l.y1 === l.y2).map(l => +l.y1))].sort((a, b) => a - b);
  const steps = a => a.slice(1).map((v, i) => v - a[i]);
  if (f.style === "sketch") {
    const tickMarks = G.lines.filter(l => l.class === "fa" && Math.hypot(+l.x2 - +l.x1, +l.y2 - +l.y1) <= 6.1 && (+l.x1 === +l.x2 && Math.abs(+l.y1 + +l.y2) < 0.2 || +l.y1 === +l.y2 && Math.abs(+l.x1 + +l.x2) < 0.2));
    ok(gl.length === 0, `${id}: sketch has no grid lines (${gl.length})`);
    ok(!engine.some(t => /\bftk\b/.test(t.class || "")) && !G.texts.some(t => /^−?\d+$/.test(t._text)), `${id}: sketch has no tick numbers`);
    ok(tickMarks.length === 0, `${id}: sketch has no tick marks on the axes (${tickMarks.length})`);
    ok(/data-style="sketch"/.test(html) && G.lines.filter(l => /\bfax\b/.test(l.class)).length === 2 && G.paths.filter(p => p.class === "fa").length >= 2 && ["x", "y"].every(c => G.texts.some(t => t._text === c)),
      `${id}: sketch keeps both axes, their arrows, x and y`);
    // roughly to scale: the same unit on both axes, read from the plotted points (already checked against the data above)
    const ds = dots.map(d => [+d.cx, +d.cy]), dx = f.pts.map(p => p.at);
    ok(ds.length >= 2 && Math.abs((ds[1][0] - ds[0][0]) - (dx[1][0] - dx[0][0]) * G.u) < 0.3 && Math.abs((ds[1][1] - ds[0][1]) + (dx[1][1] - dx[0][1]) * G.u) < 0.3, `${id}: sketch is to scale, ${G.u} per unit on both axes`);
  } else
  ok(vx.length >= 3 && hy.length >= 3 && [...steps(vx), ...steps(hy)].every(d => Math.abs(d - G.u) < 0.15 || Math.abs(d - 2 * G.u) < 0.15), `${id}: equal units on both axes (${G.u} per unit)`);
  ok(G.u >= 13, `${id}: a unit is at least 13 drawing units (${G.u})`);
  // lines through two given points pass through both
  for (const l of G.lines.filter(l => l["data-line"])) {
    const [a, b] = l["data-line"].split(" ").map(n => px(f.pts.find(p => (p.n || "") === n).at)), A = [+l.x1, +l.y1], B = [+l.x2, +l.y2];
    const dist = p => Math.abs((B[0] - A[0]) * (A[1] - p[1]) - (A[0] - p[0]) * (B[1] - A[1])) / Math.hypot(B[0] - A[0], B[1] - A[1]);
    ok(dist(a) < 0.3 && dist(b) < 0.3, `${id}: the line passes through both given points`);
  }
  // the answer never appears
  const ans = q.a, ac = ans.match(/^\((−?-?\d+),(−?-?\d+)\)$/), labels = G.texts.filter(t => !/\bftk\b/.test(t.class || "")).map(t => t._text);
  ok(!labels.some(t => squash(t).includes(squash(ans)) && !text.includes(squash(t))), `${id}: no label shows the answer ${ans}`);
  if (ac) { const A = px([num(ac[1]), num(ac[2])]), ends = G.lines.filter(l => !/\bfgl\b|\bfax\b/.test(l.class) && !/^fa$/.test(l.class)).flatMap(l => [[+l.x1, +l.y1], [+l.x2, +l.y2]]);
    ok(!dots.some(d => near([+d.cx, +d.cy], A)) && !G.circles.some(c => near([+c.cx, +c.cy], A)) && !ends.some(e => near(e, A, 1)), `${id}: nothing is marked or ends at the answer point ${ans}`); }
  if (/^y=/.test(ans.replace(/\s/g, ""))) ok(G.lines.filter(l => l["data-line"]).every(l => Math.min(+l.x1, +l.x2) > 2), `${id}: the line stops before the y-axis (the intercept is part of the answer)`);
  // nothing outside the viewBox (strokes and estimated label boxes)
  const inVB = (x, y, e = 0) => x >= G.vb[0] - e && x <= G.vb[2] + e && y >= G.vb[1] - e && y <= G.vb[3] + e;
  const allPts = [...G.lines.flatMap(l => [[+l.x1, +l.y1], [+l.x2, +l.y2]]), ...G.circles.map(c => [+c.cx, +c.cy]), ...G.polys.flatMap(p => pairs(p.points)), ...G.paths.flatMap(p => { const a = p.d.match(/^M(\S+) (\S+) A(\S+)/); return a ? [[+a[1], +a[2] - +a[3]], [+a[1] - 2 * +a[3], +a[2] + +a[3]]] : pairs(p.d); })];
  ok(allPts.every(([x, y]) => inVB(x, y)), `${id}: every stroke inside the viewBox`);
  ok(G.texts.every(t => inVB(+t.x, +t.y)), `${id}: every label anchor inside the viewBox`);
  // alt text
  const alt = app.figAlt(f);
  // the answer may not appear in the alt text outside the copied point labels and the axis range
  const altRest = f.pts.reduce((a, p) => a.split(p.l).join(" "), alt).replace(/x from \S+ to \S+ and y from \S+ to \S+/, " ");
  const ansRe = new RegExp("(^|[^\\d.])" + squash(ans).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "([^\\d.]|$)");
  ok(alt.length > 40 && (f.style === "sketch" ? /^Sketch on x and y axes.*roughly to scale.*no grid and no scale numbers/.test(alt) : /same scale on both axes/.test(alt)) && f.pts.filter(p => p.l).every(p => alt.includes(p.l)) && !ansRe.test(altRest), `${id}: alt text names the grid and every point, without the answer`);
  ok(new RegExp(`aria-label="${alt.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/"/g, "&quot;").replace(/'/g, "&#39;")}"`).test(html.replace(/&amp;/g, "&")) || html.includes('role="img"'), `${id}: the SVG has role="img" and the alt text`);
}

// ---- 1b. sketch rule: a figure for a question whose answer is a coordinate pair (a point, a midpoint, a centre) or an
// equation is a sketch, never a numbered grid. Every grid figure in the app is checked (questions and Summary cards).
const isCoord = a => /^\(\s*[−-]?[\d.\/√]+\s*,\s*[−-]?[\d.\/√]+\s*\)$/.test(String(a).trim());
// a list of x-values ("x=1 or x=5", read off a "Use the graph" grid in step 3b) is not an equation
const isXList = a => /^x\s*=\s*[−-]?[\d.\/]+(\s*or\s*x\s*=\s*[−-]?[\d.\/]+)+$/.test(String(a).trim());
const isEq = a => /=/.test(String(a)) && !isXList(a);
const gridFigs = [...all.filter(q => q.fig && q.fig.t === "grid").map(q => ({ id: q.id, a: q.a, f: q.fig })),
  ...app.CHAPTERS.flatMap(c => c.concepts.flatMap((k, i) => (k.figs || []).filter(f => f.t === "grid").map(f => ({ id: `card ${c.id}.${i}`, a: f.ans || "", f }))))];
const bad = gridFigs.filter(g => (isCoord(g.a) || isEq(g.a)) && g.f.style !== "sketch");
ok(bad.length === 0, `sketch rule: no numbered grid for an answer that is a coordinate or an equation` + (bad.length ? ` — ${bad.map(g => g.id + " (" + g.a + ")").join(", ")}` : ""));
const SK = ["11-0gbeiy6", "11-1x9uihf", "11-11e0i8g", "11-14m6b2r", "11-0mp6ob7"], sk = gridFigs.filter(g => g.f.style === "sketch" && IDS.includes(g.id)).map(g => g.id);
ok(sk.length === 5 && SK.every(i => sk.includes(i)), `the 5 coordinate and equation questions are sketches (${sk.join(", ")})`);
ok(gridFigs.filter(g => g.f.style !== "sketch").every(g => !isCoord(g.a) && !isEq(g.a)) && gridFigs.filter(g => g.f.style !== "sketch" && IDS.includes(g.id)).length === 11, `the 11 distance, area, perimeter and gradient questions keep the full grid`);
ok(isCoord("(5,7)") && isCoord("(−2, 3)") && isEq("y=2x+1") && isEq("x=−1") && !isEq("x=1 or x=5") && !isCoord("5") && !isEq("√10") && !isCoord("−1/2"), "the rule's answer checks: (5,7) and (−2, 3) are coordinates, y=2x+1 and x=−1 equations; 5, √10, −1/2 and the list x=1 or x=5 are neither");
// the rule test itself fails on a numbered grid for a midpoint answer (deliberate fault)
const fake = [{ a: "(5,7)", f: { t: "grid" } }, { a: "y=3x", f: { t: "grid" } }, { a: "(1,1)", f: { t: "grid", style: "sketch" } }].filter(g => (isCoord(g.a) || isEq(g.a)) && g.f.style !== "sketch");
ok(fake.length === 2, "the rule check catches a numbered grid with a coordinate answer and one with an equation answer");
// 11-14m6b2r: the dashed continuation runs only a short way past M (at most 1 unit), well short of B
{ const q = all.find(q => q.id === "11-14m6b2r"), G = parse(app.renderFig(q.fig)), d = G && G.lines.find(l => l["data-line"] && l.class === "fd");
  const M = [3 * G.u, -5 * G.u], ends = d ? [[+d.x1, +d.y1], [+d.x2, +d.y2]] : [], far = Math.max(...ends.map(e => Math.hypot(e[0] - M[0], e[1] - M[1]))) / G.u * Math.SQRT1_2;
  ok(d && far > 0.2 && far <= 1 && !q.fig.x && !q.fig.y, `11-14m6b2r: the dashed line runs ${far.toFixed(2)} units past M (at most 1) and the axes fit the drawing, not B`); }

// ---- 2. a line drawn from an equation passes through two checked points (engine check with a made-up figure)
for (const [eq, m, c] of [["y=2x+1", 2, 1], ["y = −x + 3", -1, 3], ["y=0.5x−2", 0.5, -2], ["y=3", 0, 3]]) {
  const e = app.gridEq(eq); ok(e && e.m === m && e.c === c, `equation ${eq} read as m = ${m}, c = ${c}`);
  const G = parse(app.renderFig({ t: "grid", x: [-4, 4], y: [-5, 6], pts: [], lines: [{ eq }] })), l = G && G.lines.find(l => l["data-eq"]);
  if (!l) { ok(false, `the line ${eq} is drawn`); continue; }
  const A = [+l.x1, +l.y1], B = [+l.x2, +l.y2], on = x => { const p = [x * G.u, -(m * x + c) * G.u]; return Math.abs((B[0] - A[0]) * (A[1] - p[1]) - (A[0] - p[0]) * (B[1] - A[1])) / Math.hypot(B[0] - A[0], B[1] - A[1]) < 0.3; };
  ok(on(0) && on(1), `the line ${eq} passes through (0, ${c}) and (1, ${m + c})`);
  ok([A, B].every(([x, y]) => x >= -4 * G.u - 0.2 && x <= 4 * G.u + 0.2 && y >= -6 * G.u - 0.2 && y <= 5 * G.u + 0.2), `the line ${eq} stays inside the grid`);
}

console.log("RESULT " + pass + "/" + (pass + fail)); process.exit(fail ? 1 : 0);
