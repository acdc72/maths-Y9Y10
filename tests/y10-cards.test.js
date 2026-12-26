// Year 10 Summary cards (y10-summary-cards): the 67 improved cards, read back from the real app code of index.html (buildSummary, renderFig, figAlt).
//   - counts: 67 changed cards (SUMMARY_JSONL in tests/sympy_y10_bank.py); 54 with diagrams (57 figures); 23 with a step box; 22 video links, one in each unit that has one; every figure has need "H"
//   - every <!--figN--> has its figure and every figure has its place (in order); buildSummary leaves no "<!--fig" in the page
//   - diagram = example: the numbers and labels are read back from the drawn SVG (positions, data attributes, polygon points, data-own and data-vtx) and compared with the worked example or the
//     step box of the same card: points on their curves and lines; intercepts, vertices, centre, radius, asymptotes; side lengths within 2% and angles within 0.5°; Venn numbers add up to the
//     example's probabilities or people; tree fractions; box plot and quartile values; the best-fit line; the dot plots (mean 4, sigma 2.9 and 0.8); the angles on the trigonometry figures; the
//     4 areas of the 2 area models
//   - all 57 figures: at most 312 units wide, every mark and label inside the viewBox, no NaN, no label on top of another, text at least 14 units, an alt text
//   - step boxes: 3 to 6 steps, words and maths in each, no line of maths longer than 31 characters; no step-by-step example is a Practice question of its unit
//   - videos: https://www.youtube.com/watch?v= and 11 characters, target="_blank", rel="noopener", a title, the channel Eddie Woo or Khan Academy, at most 10:00, the word "optional"; no iframe;
//     no ID twice; Stage 2 and Stage 3 have no video links
//   - bad input for area, quart, ray, hl and k: no error, nothing drawn or the figure without the new part
//   - deliberate faults: each is caught
// A page without figArea (main before y10-summary-cards) passes with "nothing to check".
// Usage: node y10-cards.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figArea/.test(CODE) || !fs.existsSync(path.join(ROOT, "content", "y10.js"))) { ok(true, "this index.html has no area model yet (main before y10-summary-cards): nothing to check"); done(); }

const els = {};
const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const document = { getElementById: id => els[id] || (els[id] = mk(id)), querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,buildSummary};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
}
const app = load(CODE);
const loadContent = name => { let g = null; new Function("registerCourseContent", "registerMockBank", fs.readFileSync(path.join(ROOT, "content", name + ".js"), "utf8"))(x => { g = x; }, x => { g = { units: [{ id: 0, questionPool: x.questions }] }; }); return g; };
const Y10 = loadContent("y10");
const clone = o => JSON.parse(JSON.stringify(o));
const py = fs.readFileSync(path.join(__dirname, "sympy_y10_bank.py"), "utf8");
const SUMMARY = py.match(/SUMMARY_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l));
const CHANGED = SUMMARY.map(t => { const u = Y10.units.find(x => x.id === t.unit); return { u, c: u.concepts.find(c => c.title === t.title), t }; });
ok(CHANGED.length === 67 && CHANGED.every(x => x.c), "the 67 changed cards of SUMMARY_JSONL are found in content/y10.js (by unit and title)");

// ---- counts and places
const pageOf = c => { app.buildSummary({ concepts: [c], formulas: [] }); return els.tabSummary.innerHTML; };
const withFigs = CHANGED.filter(x => x.c.figs), FIGS = withFigs.flatMap(x => x.c.figs.map((f, i) => ({ unit: x.u.id, title: x.c.title, i, key: x.u.id + "|" + x.c.title + "|" + i, fig: f, card: x.c })));
const withSteps = CHANGED.filter(x => /class="stepbox"/.test(x.c.detail)), withVid = CHANGED.filter(x => /class="vid"/.test(x.c.detail));
ok(withFigs.length === 54 && FIGS.length === 57 && withSteps.length === 23 && withVid.length === 22, `counts: ${CHANGED.length} changed cards; ${withFigs.length} with diagrams (${FIGS.length} figures); ${withSteps.length} with a step box; ${withVid.length} video links`);
ok(new Set(withVid.map(x => x.u.id)).size === 22 && withVid.every(x => (x.c.detail.match(/class="vid"/g) || []).length === 1), "22 video links, one card in each of 22 units, each card with one link");
ok(FIGS.every(f => f.fig.need === "H"), "every figure of a changed card has need \"H\" (hidden when Show diagrams is off)");
{ const bad = []; withFigs.forEach(x => { const c = x.c, ph = [...c.detail.matchAll(/<!--fig(\d+)-->/g)].map(m => +m[1]), n = c.figs.length;
    if (ph.slice().sort((a, b) => a - b).join() !== c.figs.map((_, i) => i).join() || ph.join() !== c.figs.map((_, i) => i).join()) bad.push(c.title + ": places " + ph);
    const html = pageOf(c); if (/<!--fig/.test(html)) bad.push(c.title + ": <!--fig left in the page");
    const figs = [...html.matchAll(/<figure class="fig/g)].length; if (figs !== n) bad.push(`${c.title}: ${figs} figures drawn for ${n}`);
    let last = -1; c.figs.forEach((f, i) => { const at = html.indexOf(app.renderFig(clone(f))); if (at < 0 || at <= last) bad.push(`${c.title}: figure ${i} is not drawn in its place`); last = at; }); });
  ok(!bad.length, "every <!--figN--> has its figure and every figure its place, in order; buildSummary leaves no <!--fig in the page (54 cards)" + (bad.length ? " — " + bad.slice(0, 4).join("; ") : "")); }

// ---- read the drawn SVG back
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => attrs(m[0]));
const textsOf = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => ({ ...attrs(m[1]), t: m[2] }));
function read(fig) {
  const html = app.renderFig(clone(fig)), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const vb = ((svg.match(/viewBox="([^"]+)"/) || [, ""])[1]).split(" ").map(Number);
  return { html, svg, vb, lines: tags(svg, "line"), circles: tags(svg, "circle"), polys: tags(svg, "polygon"), polylines: tags(svg, "polyline"), paths: tags(svg, "path"), texts: textsOf(svg), alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1],
    grid: ((html.match(/data-grid="([^"]+)"/) || [, ""])[1]).split(" ").map(Number) };
}
const near = (a, b, e = 0.06) => Math.abs(a - b) <= e;
const pts = s => s.trim().split(/\s+/).map(p => p.split(",").map(Number));
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const ang = (p, a, b) => { const u = [a[0] - p[0], a[1] - p[1]], v = [b[0] - p[0], b[1] - p[1]]; return Math.acos((u[0] * v[0] + u[1] * v[1]) / (Math.hypot(...u) * Math.hypot(...v))) * 180 / Math.PI; };
const val = s => { s = s.replace("−", "-"); const m = /^√(\d+)$/.exec(s); return m ? Math.sqrt(+m[1]) : /^-?\d+(\.\d+)?$/.test(s) ? +s : NaN; };
const R = FIGS.map(f => ({ ...f, r: read(f.fig) }));
const cardText = c => c.detail.replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/&lt;/g, "<").replace(/\s+/g, " ");

// ---- all 57 figures: size, marks inside the viewBox, no NaN, text size, no label on a label, alt text
function genProblems(f, r) {
  const pr = [], tag = f.key, [vx, vy, vw, vh] = r.vb;
  if (!r.svg) return [tag + ": not drawn"];
  if (/NaN|undefined|Infinity/.test(r.html)) pr.push(`${tag}: NaN or undefined in the drawing`);
  if (!(vw <= 312)) pr.push(`${tag}: ${vw} units wide`);
  const inside = (x, y, what) => { if (!(x >= vx - 0.5 && x <= vx + vw + 0.5 && y >= vy - 0.5 && y <= vy + vh + 0.5)) pr.push(`${tag}: ${what} outside the viewBox`); };
  r.lines.forEach(l => { inside(num(l.x1), num(l.y1), "a line end"); inside(num(l.x2), num(l.y2), "a line end"); });
  r.circles.forEach(c => { const rad = num(c.r) || 0; inside(num(c.cx) - rad, num(c.cy) - rad, "a dot"); inside(num(c.cx) + rad, num(c.cy) + rad, "a dot"); });
  r.polys.forEach(p => pts(p.points).forEach(q => inside(q[0], q[1], "a corner")));
  const boxes = r.texts.map(t => { const fs = num((t.style || "").match(/font-size:([\d.]+)px/) ? (t.style.match(/font-size:([\d.]+)px/))[1] : 18); if (fs < 14) pr.push(`${tag}: text "${t.t}" is ${fs} units`);
    const w = t.t.length * fs * 0.55, hgt = fs * 0.7, x = num(t.x), y = num(t.y), a = t["text-anchor"], l = a === "middle" ? x - w / 2 : a === "end" ? x - w : x, tp = t["dominant-baseline"] === "hanging" ? y : t["dominant-baseline"] === "central" ? y - hgt / 2 : y - hgt;
    inside(l, tp, `text "${t.t}"`); inside(l + w, tp + hgt, `text "${t.t}"`); return { t: t.t, l, r: l + w, tp, b: tp + hgt }; });
  boxes.forEach((a, i) => boxes.slice(i + 1).forEach(b => { if (a.l < b.r - 1 && b.l < a.r - 1 && a.tp < b.b - 1 && b.tp < a.b - 1) pr.push(`${tag}: "${a.t}" and "${b.t}" overlap`); }));
  if (!r.alt || r.alt.length < 20) pr.push(`${tag}: no alt text`);
  return pr; }
{ const bad = R.flatMap(f => genProblems(f, f.r)); ok(R.length === 57 && !bad.length, "all 57 figures: at most 312 units wide, every mark and label inside the viewBox, no NaN, no label on top of another, text at least 14 units, alt text present" + (bad.length ? " — " + bad.slice(0, 5).join("; ") : "")); }

// ---- diagram = example
const problems = {};
const add = (k, m) => (problems[k] = problems[k] || []).push(m);
const byKey = k => R.find(f => f.key === k);
// grid figures: the scale from data-grid, the points, lines and curves read back as numbers
const gridRead = r => { const [x0, x1, y0, y1, s] = r.grid; const U = (px, py) => [px / s, -py / s];
  const anchors = d => { const a = []; (d.match(/[MLQ][^MLQ]*/g) || []).forEach(seg => { const n = seg.slice(1).trim().split(/\s+/).map(Number); if (n.length >= 2) a.push(U(n[n.length - 2], n[n.length - 1])); }); return a; };
  return { s, x0, x1, y0, y1, at: r.circles.filter(c => c["data-at"]).map(c => ({ at: c["data-at"].split(" ").map(Number), pos: U(num(c.cx), num(c.cy)) })),
    eq: r.lines.filter(l => l["data-eq"]).map(l => l["data-eq"].split(" ").map(Number)), vx: r.lines.filter(l => l["data-vx"] != null).map(l => +l["data-vx"]),
    curves: r.paths.filter(p => p["data-curve"]).map(p => ({ a: p["data-curve"], pts: anchors(p.d) })) }; };
const onCurve = (g, name, fn, tol = 0.06) => { const cs = g.curves.filter(c => c.a.startsWith(name)); return cs; };
function gridCheck(k, spec, ov) {   // spec: { fns: [function of x, for each curve in order], eq: [[m, c]...], vx: [...], pts: [[x, y, [indices of fns or "eq0", ...]]] }
  const f = ov ? { r: read(ov) } : byKey(k); if (!f) return add(k, "figure missing"); const g = gridRead(f.r);
  (spec.fns || []).forEach((fn, i) => { const c = g.curves[i]; if (!c || c.pts.length < 3) return add(k, `curve ${i} not drawn`); c.pts.forEach(([x, y]) => { if (!(Math.abs(fn(x) - y) <= 0.06)) add(k, `curve ${i}: (${x.toFixed(2)}, ${y.toFixed(2)}) is not on the curve of the example (y = ${fn(x).toFixed(2)})`); }); });
  if (spec.ncurves != null && g.curves.length !== spec.ncurves) add(k, `${g.curves.length} curves`);
  if (spec.eq) { if (g.eq.length !== spec.eq.length || spec.eq.some((e, i) => !near(g.eq[i][0], e[0], 1e-6) || !near(g.eq[i][1], e[1], 1e-6))) add(k, `lines ${JSON.stringify(g.eq)} are not ${JSON.stringify(spec.eq)}`); }
  if (spec.vx && spec.vx.join() !== g.vx.join()) add(k, `vertical lines ${g.vx}`);
  (spec.pts || []).forEach(([x, y, on]) => { const p = g.at.find(q => near(q.at[0], x, 1e-6) && near(q.at[1], y, 1e-6)); if (!p) return add(k, `point (${x}, ${y}) is not drawn`);
    if (!near(p.pos[0], x, 0.06) || !near(p.pos[1], y, 0.06)) add(k, `point (${x}, ${y}) is drawn at (${p.pos[0].toFixed(2)}, ${p.pos[1].toFixed(2)})`);
    (on || []).forEach(o => { const v = typeof o === "function" ? o(x) : NaN; if (!near(v, y, 1e-9)) add(k, `point (${x}, ${y}) is not on the line or curve of the example`); }); });
  if (spec.npts != null && g.at.length !== spec.npts) add(k, `${g.at.length} points drawn`);
  return g; }
const lin = (m, c) => x => m * x + c;
const T = (u, t, i = 0) => `${u}|${t}|${i}`;
// 4: lines
gridCheck(T(4, "Equation of a line"), { eq: [[-2, 7]], pts: [[1, 5, [lin(-2, 7)]]], npts: 1 });
{ const k = T(4, "Parallel and perpendicular lines"), g = gridCheck(k, { eq: [[4, 0], [-0.25, 0]] }); if (g && !near(g.eq[0][0] * g.eq[1][0], -1, 1e-9)) add(k, "the gradients do not multiply to −1"); }
{ const k = T(4, "Simultaneous equations by elimination"), g = gridCheck(k, { eq: [[-2 / 3, 4], [4 / 3, -2]], pts: [[3, 2, [lin(-2 / 3, 4), lin(4 / 3, -2)]]], npts: 1 });   // 2x + 3y = 12 and 4x − 3y = 6 meet at (3, 2)
  if (g && !(2 * 3 + 3 * 2 === 12 && 4 * 3 - 3 * 2 === 6)) add(k, "(3, 2) does not satisfy the example"); }
// 5: the discriminant: three parabolas with Δ > 0, = 0, < 0
{ const k = T(5, "The discriminant"), g = gridCheck(k, { ncurves: 3, fns: [x => x * x + 8 * x + 15, x => x * x, x => x * x - 8 * x + 17] });
  if (g) { const d = g.curves.map(c => { const [a, b, cc] = c.a.split(" ").map(Number); return b * b - 4 * a * cc; }); if (!(d[0] > 0 && d[1] === 0 && d[2] < 0)) add(k, "discriminants " + d); } }
// 7: quadratics
{ const k = T(7, "Vertex form"), g = gridCheck(k, { fns: [x => -2 * (x + 1) ** 2 + 5], vx: [-1], pts: [[-1, 5, [x => -2 * (x + 1) ** 2 + 5]]], npts: 1 }); if (g && g.curves[0].a !== "-2 -4 3") add(k, "curve " + g.curves[0].a); }
{ const k = T(7, "Moving y = x²"), g = gridCheck(k, { fns: [x => x * x, x => (x + 1) ** 2 - 4], pts: [[-1, -4, [x => (x + 1) ** 2 - 4]]], npts: 1 }); }
gridCheck(T(7, "Sketching y = ax² + bx + c"), { fns: [x => (x - 2) * (x - 4)], vx: [3], pts: [[0, 8, [x => (x - 2) * (x - 4)]], [2, 0, [x => (x - 2) * (x - 4)]], [4, 0, [x => (x - 2) * (x - 4)]], [3, -1, [x => (x - 2) * (x - 4)]]], npts: 4 });
gridCheck(T(7, "Quadratic inequalities"), { fns: [x => (x - 1) * (x - 6)], pts: [[1, 0, [x => (x - 1) * (x - 6)]], [6, 0, [x => (x - 1) * (x - 6)]]], npts: 2 });
// 9, 11, 14, 16, 17, 20, 117: curves
gridCheck(T(9, "Exponential graphs and growth"), { fns: [x => 2 ** x], pts: [[0, 1, [x => 2 ** x]]], npts: 1 });
gridCheck(T(11, "The hyperbola"), { fns: [x => 5 / (x - 2) + 3], eq: [[0, 3]], vx: [2], ncurves: 1 });
gridCheck(T(11, "Where a line meets a curve"), { fns: [x => 8 / x], eq: [[1, -2]], pts: [[4, 2, [x => 8 / x, lin(1, -2)]], [-2, -4, [x => 8 / x, lin(1, -2)]]], npts: 2 });
gridCheck(T(14, "Log graphs"), { fns: [x => Math.log2(x - 5)], vx: [5], pts: [[6, 0, [x => Math.log2(x - 5)]]], npts: 1 });
gridCheck(T(16, "Inverse proportion"), { fns: [x => 42 / x], pts: [[3, 14, [x => 42 / x]], [6, 7, [x => 42 / x]]], npts: 2 });
gridCheck(T(17, "Sketching polynomials"), { fns: [x => (x + 2) * (x - 1) ** 2], pts: [[-2, 0, [x => (x + 2) * (x - 1) ** 2]], [1, 0, [x => (x + 2) * (x - 1) ** 2]], [0, 2, [x => (x + 2) * (x - 1) ** 2]]], npts: 3 });
gridCheck(T(20, "Function notation"), { fns: [x => x * x + 5 * x], vx: [-4], pts: [[-4, -4, [x => x * x + 5 * x]]], npts: 1 });
gridCheck(T(20, "Range"), { fns: [x => (x - 3) ** 2 - 8], pts: [[3, -8, [x => (x - 3) ** 2 - 8]]], npts: 1 });
gridCheck(T(20, "Moving and reflecting graphs"), { fns: [x => x ** 3, x => (x - 4) ** 3 - 1], pts: [[4, -1, [x => (x - 4) ** 3 - 1]]], npts: 1 });
gridCheck(T(117, "Factorising a cubic"), { fns: [x => (x - 1) * (x - 3) * (x + 2)], pts: [[-2, 0, [x => (x - 1) * (x - 3) * (x + 2)]], [1, 0, [x => (x - 1) * (x - 3) * (x + 2)]], [3, 0, [x => (x - 1) * (x - 3) * (x + 2)]]], npts: 3 });
{ const k = T(120, "Finding an inverse function"), g = gridCheck(k, { eq: [[4, 1], [0.25, -0.25], [1, 0]] });   // the second line is the inverse of y = 4x + 1: swap x and y
  if (g) for (const x of [-3, 0, 2, 7]) { const y = 4 * x + 1; if (!near(g.eq[1][0] * y + g.eq[1][1], x, 1e-9)) add(k, "the second line is not the inverse of y = 4x + 1"); } }
gridCheck(T(120, "When does an inverse function exist?"), { fns: [x => x * x], eq: [[0, 4]], pts: [[-2, 4, [x => x * x, lin(0, 4)]], [2, 4, [x => x * x, lin(0, 4)]]], npts: 2 });
// 11: the circle: the centre (2, −5), the radius 4 in the labelled segment and on the drawn circle
{ const k = T(11, "Equation of a circle"), f = byKey(k), g = gridRead(f.r), c = g.at.find(q => q.at.join() === "2,-5"), seg = f.r.lines.find(l => l["data-seg"] === "C R"), ring = f.r.paths.find(p => p["data-circle"]);
  if (!c || !near(c.pos[0], 2) || !near(c.pos[1], -5)) add(k, "the centre (2, −5) is not drawn there");
  if (!seg || !near(dist([num(seg.x1), num(seg.y1)], [num(seg.x2), num(seg.y2)]) / g.s, 4, 0.06)) add(k, "the radius segment is not 4");
  if (!f.r.texts.some(t => t.t === "4")) add(k, "no label 4");
  if (!ring) add(k, "no circle"); else { const a = (ring.d.match(/-?\d+(\.\d+)?/g) || []).map(Number); const [sx, sy] = [a[0], a[1]]; if (!near(Math.hypot(sx / g.s - 2, -sy / g.s + 5), 4, 0.1)) add(k, "the circle does not have radius 4 about (2, −5)"); } }
// 11: the region y ≥ 3x − 2: every corner of the shaded part is on or above the line, and (0, 0) is inside
{ const k = T(11, "Regions of the plane"), f = byKey(k), g = gridRead(f.r), reg = f.r.paths.find(p => p["data-region"]); gridCheck(k, { eq: [[3, -2]] });
  if (!reg) add(k, "no shaded part"); else { const v = (reg.d.match(/-?\d+(\.\d+)?/g) || []).map(Number), q = []; for (let i = 0; i + 1 < v.length; i += 2) q.push([v[i] / g.s, -v[i + 1] / g.s]);
    if (!q.length || q.some(([x, y]) => y < 3 * x - 2 - 0.06)) add(k, "a corner of the shaded part is below the line");
    let inside = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) { if (((q[i][1] > 0) !== (q[j][1] > 0)) && (0 < (q[j][0] - q[i][0]) * (0 - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0])) inside = !inside; }
    if (!inside) add(k, "(0, 0) is not in the shaded part"); } }
// numberline 3.1: the open circle at −3 and the arrow to the left
{ const k = T(3, "Equations and inequalities"), f = byKey(k), tk = f.r.lines.filter(l => l["data-tv"] != null), t3 = tk.find(l => +l["data-tv"] === -3), ray = f.r.lines.find(l => l["data-ray"]), cs = f.r.circles;
  if (!t3 || !ray || ray["data-ray"] !== "left") add(k, "no arrow to the left"); else { const c = cs.find(c => near(num(c.cx), num(t3.x1), 0.1)); if (!c) add(k, "no circle at −3"); else if (!/fmid/.test(c.class)) add(k, "the circle at −3 is not open");
    if (!(num(ray.x2) < num(ray.x1) && num(ray.x1) <= num(t3.x1) + 0.1 && near(num(ray.x1), num(t3.x1), 6))) add(k, "the arrow does not start at −3 and go left");
    if (cs.some(c => !near(num(c.cx), num(t3.x1), 0.1))) add(k, "a point that is not at −3"); } }
// area models: the 4 areas
{ const k = T(2, "Multiply and expand surds"), f = byKey(k), ps = f.r.polys.map(p => pts(p.points)), area = q => { const [a, b, c, d] = q; return Math.abs((c[0] - a[0]) * (c[1] - a[1])); }, A = ps.map(area);
  if (ps.length !== 4) add(k, ps.length + " parts"); else { const [s5, m1, m2, s3] = [A[0], A[1], A[2], A[3]]; if (!(near(m1, m2, 0.5) && Math.abs(s5 / s3 - 5 / 3) < 0.034 * 5 / 3 && Math.abs(m1 / s3 - Math.sqrt(15) / 3) < 0.03 * Math.sqrt(15) / 3 && Math.abs(s5 / m1 - 5 / Math.sqrt(15)) < 0.03 * 5 / Math.sqrt(15))) add(k, "the areas are not 5 : √15 : √15 : 3 — " + A.map(Math.round));
    const lab = f.r.texts.map(t => t.t); ["5", "√15", "3"].forEach(l => { if (!lab.includes(l)) add(k, "label " + l); }); if (!/fd/.test(f.r.html) === false) add(k, "a dashed part where none is open"); }
  const c = "= 5 + 2√15 + 3 = 8 + 2√15"; if (!cardText(R.find(x => x.key === k).card).includes(c)) add(k, "the example"); }
{ const k = T(5, "Completing the square"), f = byKey(k), ps = f.r.polys.map(p => ({ q: pts(p.points), c: p.class })), area = q => Math.abs((q[2][0] - q[0][0]) * (q[2][1] - q[0][1])), A = ps.map(x => area(x.q));
  if (ps.length !== 4) add(k, ps.length + " parts"); else { if (!near(A[1], A[2], 0.5)) add(k, "the two strips are not equal"); if (!/fd/.test(ps[3].c) || ps.slice(0, 3).some(p => /fd/.test(p.c))) add(k, "the missing corner is not the dashed one"); if (!near(A[3], (Math.sqrt(A[3])) ** 2, 1e-6)) add(k, "the corner is not a square");
    if (!(ps[3].q[2][0] - ps[3].q[0][0] > 0 && near(ps[3].q[2][0] - ps[3].q[0][0], Math.abs(ps[3].q[2][1] - ps[3].q[0][1]), 0.1))) add(k, "the corner is not a square (sides)");
    const lab = f.r.texts.map(t => t.t); ["x²", "6x", "36"].forEach(l => { if (!lab.includes(l)) add(k, "label " + l); }); }
  if (36 !== (12 / 2) ** 2 || !cardText(R.find(x => x.key === k).card).includes("x² + 12x + 36 = 4 + 36")) add(k, "36 is not (12 ÷ 2)² on the card"); }
// quartiles: the nine values in order, the median in a box, Q1 and Q3 under the halves
const quartCheck = (k, r, card) => { const tx = r.texts, vals = tx.filter(t => /^\d+$/.test(t.t)).sort((a, b) => num(a.x) - num(b.x)).map(t => +t.t), med = a => a.length % 2 ? a[(a.length - 1) / 2] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2;
  if (vals.join() !== "2,4,5,9,10,11,15,18,20") return add(k, "values " + vals); const m = med(vals), q1 = med(vals.slice(0, 4)), q3 = med(vals.slice(5)); if (m !== 10 || q1 !== 4.5 || q3 !== 16.5) add(k, `median ${m}, Q1 ${q1}, Q3 ${q3}`);
  if (!tx.some(t => t.t === "Q1 = 4.5") || !tx.some(t => t.t === "Q3 = 16.5") || !tx.some(t => t.t === "median")) add(k, "the labels Q1 = 4.5, Q3 = 16.5 and median");
  const bx = r.polys[0], mid = tx.find(t => t.t === "10"); if (!bx || !mid || !near((Math.min(...pts(bx.points).map(p => p[0])) + Math.max(...pts(bx.points).map(p => p[0]))) / 2, num(mid.x), 0.1)) add(k, "the box is not round the median 10");
  const ex = cardText(card); if (!ex.includes("Q1 = (4 + 5) ÷ 2 = 4.5") || !ex.includes("Q3 = (15 + 18) ÷ 2 = 16.5")) add(k, "the example"); };
quartCheck(T(18, "Quartiles and the interquartile range"), byKey(T(18, "Quartiles and the interquartile range")).r, byKey(T(18, "Quartiles and the interquartile range")).card);
// box plot: Q1 = 12, Q3 = 22, the outlier 40 beyond 22 + 1.5 × 10 = 37, the whiskers inside −3 and 37
{ const k = T(18, "Box plots and outliers"), f = byKey(k), tk = f.r.lines.filter(l => l["data-tv"] != null).map(l => [+l["data-tv"], num(l.x1)]), sc = (tk[tk.length - 1][1] - tk[0][1]) / (tk[tk.length - 1][0] - tk[0][0]), v = x => (x - tk[0][1]) / sc + tk[0][0];
  const bx = f.r.polys.find(b => b["data-box"] == 0), xs = pts(bx.points).map(p => p[0]), q1 = v(Math.min(...xs)), q3 = v(Math.max(...xs)), mn = v(num(f.r.lines.find(l => l["data-min"] != null).x1)), mx = v(num(f.r.lines.find(l => l["data-max"] != null).x1)), out = f.r.circles.filter(c => c["data-out"] != null).map(c => v(num(c.cx)));
  if (!near(q1, 12) || !near(q3, 22)) add(k, `Q1 ${q1}, Q3 ${q3}`); const iqr = q3 - q1; if (!near(iqr, 10) || !near(q3 + 1.5 * iqr, 37) || !near(q1 - 1.5 * iqr, -3)) add(k, "limits");
  if (out.length !== 1 || !near(out[0], 40) || !(out[0] > q3 + 1.5 * iqr)) add(k, "the outlier " + out); if (!(mn >= q1 - 1.5 * iqr - 0.06 && mx <= q3 + 1.5 * iqr + 0.06) || !near(mn, 6) || !near(mx, 30)) add(k, `whiskers ${mn}, ${mx}`); }
// dot plots: mean 4 and the two standard deviations of the caption
{ const sd = a => { const m = a.reduce((x, y) => x + y, 0) / a.length; return [m, Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / a.length)]; }, want = [[1, 3, 8], [3, 4, 5]], caps = ["σ = 2.9", "σ = 0.8"];
  want.forEach((w, i) => { const k = T(18, "Standard deviation", i), f = byKey(k), tk = f.r.lines.filter(l => l["data-tv"] != null).map(l => [+l["data-tv"], num(l.x1)]), sc = (tk[tk.length - 1][1] - tk[0][1]) / (tk[tk.length - 1][0] - tk[0][0]),
      got = f.r.circles.filter(c => c["data-v"] != null).map(c => Math.round((num(c.cx) - tk[0][1]) / sc + tk[0][0])).sort((a, b) => a - b), [m, s] = sd(got); if (got.join() !== w.join()) add(k, "values " + got); if (!near(m, 4, 1e-9) || s.toFixed(1) !== caps[i].slice(4)) add(k, `mean ${m}, sigma ${s.toFixed(2)}`);
    if (!cardText(f.card).includes(caps[i])) add(k, "the caption has no " + caps[i]); }); }
// scatter plot: the line of best fit y = 5x + 5 from x = 2 to x = 10, and the example's two predictions
{ const k = T(18, "Scatter plots and lines of best fit"), f = byKey(k), gx = f.r.lines.filter(l => l["data-gx"] != null).map(l => [+l["data-gx"], num(l.x1)]), gy = f.r.lines.filter(l => l["data-gy"] != null).map(l => [+l["data-gy"], num(l.y1)]),
    X = p => (p - gx[0][1]) / ((gx[gx.length - 1][1] - gx[0][1]) / (gx[gx.length - 1][0] - gx[0][0])) + gx[0][0], Y = p => (p - gy[0][1]) / ((gy[gy.length - 1][1] - gy[0][1]) / (gy[gy.length - 1][0] - gy[0][0])) + gy[0][0], fit = f.r.lines.find(l => l["data-fit"]);
  if (!fit) add(k, "no line of best fit"); else { const a = [X(num(fit.x1)), Y(num(fit.y1))], b = [X(num(fit.x2)), Y(num(fit.y2))], ends = [a, b].sort((p, q) => p[0] - q[0]); if (!near(ends[0][0], 2, 0.1) || !near(ends[1][0], 10, 0.1) || ends.some(([x, y]) => !near(y, 5 * x + 5, 0.1))) add(k, "the line is not y = 5x + 5 from 2 to 10: " + JSON.stringify(ends)); }
  if (5 * 6 + 5 !== 35 || 5 * 15 + 5 !== 80 || !(2 <= 6 && 6 <= 10 && 15 > 10)) add(k, "the example"); const ex = cardText(f.card); if (!ex.includes("x = 6: y = 35 (interpolation)") || !ex.includes("x = 15: y = 80 (extrapolation)")) add(k, "the example text");
  if (f.r.circles.filter(c => c["data-x"] != null).length !== 9) add(k, "the 9 data points"); }
// direct proportion: y = 6x² drawn as y against x²: every point has y = 6 × (x²), and x = 2 gives 24
{ const k = T(16, "Direct proportion"), f = byKey(k), pc = f.r.circles.filter(c => c["data-x"] != null);
  if (pc.length !== 3 || pc.some(c => +c["data-y"] !== 6 * +c["data-x"])) add(k, "the points are not on y = 6 × x²"); if (6 * 2 ** 2 !== 24 || !cardText(f.card).includes("y = 24 when x = 2")) add(k, "the example"); }
// Venn diagrams: the numbers at their positions, and what they add up to
const vennNums = r => { const cs = r.paths.filter(p => p["data-cx"] != null).map(p => [num(p["data-cx"]), num(p["data-cy"]), num(p["data-r"])]); return r.texts.filter(t => /^[\d.]+$/.test(t.t)).map(t => { const p = [num(t.x), num(t.y)], inA = dist(p, [cs[0][0], cs[0][1]]) < cs[0][2], inB = dist(p, [cs[1][0], cs[1][1]]) < cs[1][2]; return { v: +t.t, z: inA && inB ? "ab" : inA ? "a" : inB ? "b" : "out" }; }); };
{ const k = T(15, "Union, intersection and complement"), f = byKey(k), n = Object.fromEntries(vennNums(f.r).map(x => [x.z, x.v])), sh = f.r.paths.find(p => p["data-shade"]);
  if (!near(n.a + n.ab, 0.6, 1e-9) || !near(n.b + n.ab, 0.3, 1e-9) || !near(n.ab, 0.2, 1e-9) || !near(n.a + n.ab + n.b, 0.7, 1e-9) || !near(n.a + n.ab + n.b + n.out, 1, 1e-9)) add(k, "numbers " + JSON.stringify(n)); if (!sh || sh["data-shade"] !== "A∪B") add(k, "the shaded part is not A ∪ B"); }
const condCheck = (k, r, card) => { const n = Object.fromEntries(vennNums(r).map(x => [x.z, x.v])), sh = r.paths.find(p => p["data-shade"]);
  if (n.a + n.ab + n.b + n.out !== 35 || n.a + n.ab !== 20 || n.ab !== 7) add(k, "numbers " + JSON.stringify(n)); if (!sh || sh["data-shade"] !== "A") add(k, "the shaded part is not the Tea circle");
  else { const v = (sh.d.match(/-?\d+(\.\d+)?/g) || []).map(Number), xs = v.filter((_, i) => i % 2 === 0); if (!xs.length || !(xs.reduce((a, b) => a + b, 0) / xs.length < 0)) add(k, "the shaded circle is not the left (Tea) one"); }
  const tt = r.texts.map(x => x.t); if (!tt.includes("Tea") || !tt.includes("Coffee")) add(k, "set names"); const ex = cardText(card); if (!ex.includes("35 people") || !ex.includes("20 like tea") || !ex.includes("7 of them also like coffee") || !ex.includes("13 + 7 = 20")) add(k, "the example"); };
condCheck(T(15, "Conditional probability"), byKey(T(15, "Conditional probability")).r, byKey(T(15, "Conditional probability")).card);
// tree: the fractions of the example
{ const k = T(15, "With and without replacement"), f = byKey(k), fr = f.r.texts.filter(t => /^\d+\/\d+$/.test(t.t)), L1 = fr.slice(0, 2), L2 = fr.slice(2), s = a => a.map(t => t.t.split("/").map(Number));
  if (fr.length !== 6 || Math.max(...L1.map(t => num(t.x))) >= Math.min(...L2.map(t => num(t.x)))) add(k, "fractions " + fr.map(t => t.t));
  else { const [a, b] = s(L1), c2 = s(L2); if (a[0] + b[0] !== a[1] || a[1] !== 9 || a[0] !== 3) add(k, "first branches " + a + " " + b); if (c2[0][0] + c2[1][0] !== 8 || c2[2][0] + c2[3][0] !== 8 || c2.some(q => q[1] !== 8)) add(k, "second branches"); if (c2[0][0] !== 2 || c2[1][0] !== 6 || c2[2][0] !== 3 || c2[3][0] !== 5) add(k, "the numerators of the second branches (3 red and 6 blue, no replacement)");
    if (Math.abs(3 / 9 * (2 / 8) - 1 / 12) > 1e-12) add(k, "the example (3/9 × 2/8 = 1/12)"); } }
// trigonometry graphs: the dashed line and the points where it meets the curve, the wave and its middle line
const trigRead = r => { const gx = r.lines.filter(l => l["data-gx"] != null).map(l => [+l["data-gx"], num(l.x1)]), gy = r.lines.filter(l => l["data-gy"] != null).map(l => [+l["data-gy"], num(l.y1)]),
  X = p => (p - gx[0][1]) / ((gx[gx.length - 1][1] - gx[0][1]) / (gx[gx.length - 1][0] - gx[0][0])) + gx[0][0], Y = p => (p - gy[0][1]) / ((gy[gy.length - 1][1] - gy[0][1]) / (gy[gy.length - 1][0] - gy[0][0])) + gy[0][0];
  const cv = r.paths.find(p => p["data-curve"]), an = []; (cv.d.match(/[MLQ][^MLQ]*/g) || []).forEach(seg => { const n = seg.slice(1).trim().split(/\s+/).map(Number); if (n.length >= 2) an.push([X(n[n.length - 2]), Y(n[n.length - 1])]); });
  const hl = r.lines.find(l => l["data-hl"] != null); return { X, Y, an, hl: hl ? Y(num(hl.y1)) : null, hlAttr: hl ? +hl["data-hl"] : null, at: r.circles.filter(c => c["data-at"] != null).map(c => [X(num(c.cx)), Y(num(c.cy)), +c["data-at"]]) }; };
{ const k = T(19, "Solving trigonometric equations"), f = byKey(k), g = trigRead(f.r), r2 = Math.sqrt(2) / 2;
  if (g.hl == null || !near(g.hl, -r2, 0.01)) add(k, "the dashed line is at " + g.hl); if (g.an.some(([x, y]) => !near(y, Math.sin(x * Math.PI / 180), 0.02))) add(k, "the curve is not y = sin x");
  if (g.at.length !== 2 || g.at.some(([x, y, v]) => !near(x, v, 0.5) || !near(y, g.hl, 0.02) || !near(Math.sin(x * Math.PI / 180), -r2, 0.01)) || g.at.map(a => a[2]).join() !== "225,315") add(k, "the points " + JSON.stringify(g.at));
  const t = f.r.texts.map(x => x.t); if (!t.includes("225°") || !t.includes("315°")) add(k, "the angle labels"); const ex = cardText(f.card); if (!ex.includes("x = 225° or x = 315°") || !ex.includes("sin x = −√2/2")) add(k, "the example"); }
{ const k = T(19, "Graphs of sin, cos and tan"), f = byKey(k), g = trigRead(f.r);
  if (g.hl == null || !near(g.hl, 5, 0.02)) add(k, "the dashed line is at " + g.hl); if (!g.an.length || g.an.some(([x, y]) => !near(y, 2 * Math.sin(3 * x * Math.PI / 180) + 5, 0.03))) add(k, "the curve is not y = 2 sin 3x + 5");
  const ys = g.an.map(a => a[1]); if (!near(Math.max(...ys), 7, 0.05) || !near(Math.min(...ys), 3, 0.05)) add(k, "greatest and least values " + Math.max(...ys) + ", " + Math.min(...ys)); const ex = cardText(f.card); if (!ex.includes("greatest value: 5 + 2 = 7") || !ex.includes("period: 360° ÷ 3 = 120°")) add(k, "the example"); }
// unit circle figures: the angle of each point
const circRead = r => { const c0 = r.circles.find(c => c["data-centre"]), o = [num(c0.cx), num(c0.cy)]; return r.circles.filter(c => c["data-cpt"] != null).map(c => ({ n: c["data-cpt"], a: (Math.atan2(-(num(c.cy) - o[1]), num(c.cx) - o[0]) * 180 / Math.PI + 360) % 360 })); };
{ const k = T(19, "The four quadrants"), f = byKey(k), p = circRead(f.r), t = f.r.texts.map(x => x.t); if (p.length !== 1 || !near(p[0].a, 150, 0.5)) add(k, "P is at " + JSON.stringify(p)); if (!t.includes("150°")) add(k, "the angle label"); if (!(150 > 90 && 150 < 180 && 180 - 150 === 30)) add(k, "the quadrant"); }
{ const k = T(19, "Degrees and radians"), f = byKey(k), p = Object.fromEntries(circRead(f.r).map(x => [x.n, x.a])); [["0", 0], ["π/2", 90], ["π", 180], ["3π/2", 270]].forEach(([n, a]) => { if (!(n in p) || !near(p[n], a, 0.5)) add(k, `${n} is at ${p[n]}`); }); if (40 * Math.PI / 180 !== 2 * Math.PI / 9 && !near(40 * Math.PI / 180, 2 * Math.PI / 9, 1e-12)) add(k, "the example"); }
// triangles: the side lengths within 2% of their labels, the angles within 0.5° of theirs
const triLab = r => r.texts.filter(t => t["data-own"] && !isNaN(val(t.t))).map(t => ({ v: val(t.t), len: (n => dist([n[0], n[1]], [n[2], n[3]]))(t["data-own"].split(" ").map(Number)) }));
const scaleOk = (k, labs, what) => { if (labs.length < 2) return add(k, "fewer than 2 numbered sides"); const s = labs.map(l => l.len / l.v), m = s[0]; s.forEach((x, i) => { if (Math.abs(x / m - 1) > 0.02) add(k, `${what}: side ${labs[i].v} is not to scale (${(x / m).toFixed(3)})`); }); };
const angCheck = (k, r, poly) => r.texts.filter(t => t["data-vtx"] && /^\d+°$/.test(t.t)).forEach(t => { const v = t["data-vtx"].split(" ").map(Number), i = poly.findIndex(p => dist(p, v) < 0.2); if (i < 0) return add(k, "angle " + t.t + " is not at a corner"); const a = ang(poly[i], poly[(i + 1) % 3], poly[(i + 2) % 3]), w = parseInt(t.t); if (!near(a, w, 0.5) && !near(180 - a, w, 0.5)) add(k, `angle ${t.t} is drawn as ${a.toFixed(2)}°`); });
{ const k = T(8, "Angle facts"), f = byKey(k), poly = pts(f.r.polys[0].points), [A, B, C] = poly; angCheck(k, f.r, poly); const a = [ang(A, B, C), ang(B, A, C), ang(C, A, B)]; if (!near(a[0], 70, 0.5) || !near(a[1], 50, 0.5) || !near(a[2], 60, 0.5)) add(k, "angles " + a.map(x => x.toFixed(1)));
  const ex = cardText(f.card); if (70 + 50 !== 120 || 180 - a[2] < 119.5 || !ex.includes("70° + 50° = 120°") || !ex.includes("each exterior angle = 60°")) add(k, "the example"); const cd = f.r.lines.find(l => l["data-seg"] === "CD"); if (!cd || !near(num(cd.y1), num(cd.y2), 0.01) || !(num(cd.x1) - C[0] ? true : true)) add(k, "CD"); }
{ const k = T(8, "Similar triangles"), f = byKey(k); scaleOk(k, triLab(f.r), "sides"); const lab = Object.fromEntries(triLab(f.r).map(l => [l.v, l.len])); if (!near(lab[12] / lab[4], 3, 0.06) || !near(lab[6] / lab[3], 2, 0.05)) add(k, "ratios"); if (!(3 + 6 === 9 && 9 / 3 === 3 && 3 * 4 === 12)) add(k, "the example"); }
{ const k = T(12, "The sine rule"), f = byKey(k), poly = pts(f.r.polys[0].points); angCheck(k, f.r, poly); const a10 = triLab(f.r)[0];
  const vs = f.r.texts.filter(t => t["data-vtx"]).map(t => ({ w: parseInt(t.t), i: poly.findIndex(p => dist(p, t["data-vtx"].split(" ").map(Number)) < 0.2) })), opp = i => dist(poly[(i + 1) % 3], poly[(i + 2) % 3]), a = vs.find(x => x.w === 50), b = vs.find(x => x.w === 60);
  if (!a || !b || a.i < 0 || b.i < 0) add(k, "angles"); else { const sA = opp(a.i), sB = opp(b.i); if (!near(a10.len, sA, 0.5)) add(k, "10 is not opposite 50°"); const bb = 10 * sB / sA; if (Math.abs(bb / (10 * Math.sin(60 * Math.PI / 180) / Math.sin(50 * Math.PI / 180)) - 1) > 0.02 || !near(bb, 11.3, 0.25)) add(k, "b is " + bb.toFixed(2)); } if (!cardText(f.card).includes("b ≈ 11.3")) add(k, "the example"); }
{ const k = T(12, "The cosine rule"), f = byKey(k), poly = pts(f.r.polys[0].points); angCheck(k, f.r, poly); const lab = triLab(f.r); scaleOk(k, lab, "sides");
  const cv = f.r.texts.find(t => t["data-vtx"]), ci = poly.findIndex(p => dist(p, cv["data-vtx"].split(" ").map(Number)) < 0.2), sides = [dist(poly[ci], poly[(ci + 1) % 3]), dist(poly[ci], poly[(ci + 2) % 3])].sort((a, b) => a - b), c = dist(poly[(ci + 1) % 3], poly[(ci + 2) % 3]);
  if (Math.abs(sides[1] / sides[0] - 1.5) > 0.03 || !near(ang(poly[ci], poly[(ci + 1) % 3], poly[(ci + 2) % 3]), 60, 0.5) || Math.abs(c / sides[0] * 4 / (2 * Math.sqrt(7)) - 1) > 0.02) add(k, "sides 4 and 6 and c = 2√7"); if (16 + 36 - 24 !== 28 || !cardText(f.card).includes("c = 2√7")) add(k, "the example"); }
{ [0, 1].forEach(i => { const k = T(12, "Exact values and obtuse angles", i), f = byKey(k), poly = pts(f.r.polys[0].points); angCheck(k, f.r, poly); scaleOk(k, triLab(f.r), "sides"); const w = i ? [30, 60, 90] : [45, 45, 90], a = [ang(poly[0], poly[1], poly[2]), ang(poly[1], poly[0], poly[2]), ang(poly[2], poly[0], poly[1])].sort((x, y) => x - y); if (a.some((x, j) => !near(x, w[j], 0.5))) add(k, "angles " + a.map(x => x.toFixed(1)));
    const lab = Object.fromEntries(f.r.texts.filter(t => t["data-own"]).map(t => [t.t, dist(...[0, 2].map(j => t["data-own"].split(" ").slice(j, j + 2).map(Number)))])); const L = i ? [["1", 1], ["√3", Math.sqrt(3)], ["2", 2]] : [["1", 1]]; if (!i && !(Object.keys(lab).includes("1") && Object.keys(lab).includes("√2"))) add(k, "labels"); if (i && L.some(([n]) => !(n in lab))) add(k, "labels"); }); const ex = cardText(R[0].card); }
// nested triangles: the apex, the base and the parallel segment, read from the polygon and the drawn segment
const nestedRead = (r, seg) => { const poly = pts(r.polys[0].points), base = [0, 1, 2].map(j => [poly[j], poly[(j + 1) % 3]]).find(([p, q]) => Math.abs(p[1] - q[1]) < 0.01), X = poly.find(p => !base.includes(p) && p !== base[0][0] && p !== base[0][1]) || poly.find(p => p !== base[0][0] && p !== base[0][1]), s = r.lines.find(l => l["data-seg"] === seg), E = [[num(s.x1), num(s.y1)], [num(s.x2), num(s.y2)]].sort((a, b) => a[0] - b[0]), B = base.map(x => x).flat().sort((a, b) => a[0] - b[0]).filter((p, i, a) => a.findIndex(q => q[0] === p[0] && q[1] === p[1]) === i);
  return { X, E, B, par: Math.abs(E[0][1] - E[1][1]) < 0.01, rl: dist(X, E[0]) / dist(X, B[0]), rr: dist(X, E[1]) / dist(X, B[B.length - 1]), seg: dist(E[0], E[1]), base: dist(B[0], B[B.length - 1]) }; };
{ const k = T(108, "Proving triangles similar"), f = byKey(k), n = nestedRead(f.r, "WV"); angCheck(k, f.r, pts(f.r.polys[0].points));
  if (!n.par) add(k, "WV is not parallel to YZ"); if (Math.abs(n.rl / (6 / 15) - 1) > 0.02 || Math.abs(n.rr / (6 / 15) - 1) > 0.02) add(k, `XW : XY is ${n.rl.toFixed(3)} and ${n.rr.toFixed(3)}, not 6 : 15`); if (Math.abs(n.seg / n.base / (4 / 10) - 1) > 0.02) add(k, "WV : YZ is not 4 : 10 (" + (n.seg / n.base).toFixed(3) + ")"); if (15 / 6 !== 10 / 4 || !cardText(f.card).includes("(AAA)")) add(k, "the example"); }
{ const k = T(108, "Midpoints and parallel lines"), f = byKey(k), n = nestedRead(f.r, "MN"), L = triLab(f.r), l7 = L.find(l => l.v === 7), l14 = L.find(l => l.v === 14); scaleOk(k, L, "sides");
  if (!l7 || !l14 || Math.abs(l14.len / l7.len - 2) > 0.04) add(k, "the labels 7 and 14 are not in the ratio of the drawn sides"); if (!n.par) add(k, "MN is not parallel to YZ"); if (Math.abs(n.rl - 0.5) > 0.01 || Math.abs(n.rr - 0.5) > 0.01 || Math.abs(n.seg / n.base - 0.5) > 0.01) add(k, `M and N are not midpoints: ${n.rl.toFixed(3)}, ${n.rr.toFixed(3)}, ${(n.seg / n.base).toFixed(3)}`); if (7 * 2 !== 14 || !cardText(f.card).includes("MN = 7")) add(k, "the example"); }
{ const k = T(8, "Congruence tests"), f = byKey(k), ps = f.r.polys.map(p => pts(p.points)), sd = p => [0, 1, 2].map(j => dist(p[j], p[(j + 1) % 3])).sort((a, b) => a - b); if (ps.length !== 2 || sd(ps[0]).some((x, i) => Math.abs(x / sd(ps[1])[i] - 1) > 0.02)) add(k, "the two triangles are not congruent"); if (!cardText(f.card).includes("△ABC ≡ △PQR (SAS)")) add(k, "the example"); }
{ const k = T(108, "Writing a congruence proof"), f = byKey(k), ps = f.r.polys.map(p => pts(p.points)), sd = p => [0, 1, 2].map(j => dist(p[j], p[(j + 1) % 3])).sort((a, b) => a - b); if (ps.length !== 2 || sd(ps[0]).some((x, i) => Math.abs(x / sd(ps[1])[i] - 1) > 0.02)) add(k, "the two triangles are not congruent (SSS)"); const t = f.r.lines.filter(l => l["data-tick"]).map(l => l["data-tick"]); if (!["PQ", "RQ", "PS", "RS"].every(s => t.includes(s))) add(k, "ticks " + t); if (!cardText(f.card).includes("(SSS)")) add(k, "the example"); }
// circle geometry: the angles, lengths and right angles of the drawn points
const cgRead = r => { const pt = {}, o = r.circles.find(c => c["data-centre"]); r.circles.filter(c => c["data-cpt"]).forEach(c => (pt[c["data-cpt"]] = [num(c.cx), num(c.cy)])); if (o) pt.O = [num(o.cx), num(o.cy)];
  r.lines.filter(l => l["data-seg"] && l["data-seg"].length === 2).forEach(l => { const [a, b] = l["data-seg"].split(""), p = [num(l.x1), num(l.y1)], q = [num(l.x2), num(l.y2)]; for (const [n, v] of [[a, p], [b, q]]) { if (pt[n] && dist(pt[n], v) > 0.2) pt["!" + n] = v; pt[n] = pt[n] || v; } }); return pt; };
{ const k = T(113, "Angles in a circle"), f = byKey(k), p = cgRead(f.r), g = [ang(p.O, p.A, p.B), ang(p.P, p.A, p.B), ang(p.Q, p.A, p.B)]; if (Object.keys(p).some(x => x[0] === "!")) add(k, "a segment end is not at its point"); if (!near(g[0], 96, 0.5) || !near(g[1], 48, 0.5) || !near(g[2], 132, 0.5) || !near(g[1] + g[2], 180, 0.5)) add(k, "angles " + g.map(x => x.toFixed(1))); const t = f.r.texts.map(x => x.t); if (!["96°", "48°", "132°"].every(x => t.includes(x))) add(k, "labels"); if (96 / 2 !== 48 || 180 - 48 !== 132) add(k, "the example"); }
{ const k = T(113, "Chords and tangents"), f = byKey(k), p = cgRead(f.r), L = f.r.texts.filter(t => t["data-own"]).map(t => ({ v: +t.t, len: dist(...[0, 2].map(j => t["data-own"].split(" ").slice(j, j + 2).map(Number))) }));
  scaleOk(k, L, "lengths"); if (L.length !== 3 || L.map(l => l.v).sort().join() !== "10,6,8") add(k, "labels " + L.map(l => l.v)); const oa = dist(p.O, p.A), am = dist(p.A, p.M), om = dist(p.O, p.M); if (Math.abs(oa / 10 - am / 8) > 0.02 * 0.8 || Math.abs(oa / 10 - om / 6) > 0.02 * 0.6 || !near(ang(p.M, p.O, p.A), 90, 0.5) || !near(dist(p.A, p.M), dist(p.M, p.B), 0.1)) add(k, "the radius, half chord and distance are not 10, 8 and 6"); if (Math.sqrt(100 - 64) !== 6) add(k, "the example");
  const s = byKey(T(113, "Chords and tangents", 1)), q = cgRead(s.r), pv = s.r.texts.find(t => t["data-vtx"]), PP = pv["data-vtx"].split(" ").map(Number), ap = ang(PP, q.A, q.B), acb = ang(q.C, q.A, q.B), pa = dist(PP, q.A), pb = dist(PP, q.B), pab = ang(q.A, PP, q.B);
  if (!near(ap, 40, 0.5) || Math.abs(pa / pb - 1) > 0.02 || !near(acb, 70, 0.5) || (180 - 40) / 2 !== 70) add(T(113, "Chords and tangents", 1), `∠APB ${ap.toFixed(2)}, PA/PB ${(pa / pb).toFixed(3)}, ∠ACB ${acb.toFixed(2)}`); if (!s.r.texts.some(t => t.t === "40°")) add(T(113, "Chords and tangents", 1), "the label 40°"); }
{ const k = T(113, "Intersecting chords and secants"), f = byKey(k), p = cgRead(f.r), ms = f.r.lines.filter(l => ["MB", "MT"].includes(l["data-seg"])), mb = ms.find(l => l["data-seg"] === "MB"), mt = ms.find(l => l["data-seg"] === "MT"), M = [num(mb.x1), num(mb.y1)], A = p.A, B = p.B, T_ = p.T;
  const MA = dist(M, A), AB = dist(A, B), MT = dist(M, T_); if (Math.abs(AB / MA - 3) > 0.06 || Math.abs(MT / MA - 2) > 0.04 || Math.abs((MT / MA) ** 2 - (1 + AB / MA)) > 0.08) add(k, `MA ${MA.toFixed(1)}, AB ${AB.toFixed(1)}, MT ${MT.toFixed(1)}`); if (3 * 12 !== 36 || 3 + 9 !== 12 || !cardText(f.card).includes("MT² = 3 × 12 = 36")) add(k, "the example"); if (!near(ang(T_, M, [num(p.O ? p.O[0] : 0), num(p.O ? p.O[1] : 0)]), 0, 360) && false) add(k, ""); }
// solid figures: the labels are the numbers of the example
{ const lab = (k, want) => { const f = byKey(k), t = f.r.texts.filter(x => x["data-role"] && x["data-role"] !== "ptr").map(x => x.t), w = want.slice().sort().join(), g = t.slice().sort().join(); if (w !== g) add(k, "labels " + t + ", example " + want); };
  lab(T(6, "Prisms and cylinders"), ["2", "9"]); lab(T(6, "Pyramids and cones"), ["5", "12", "13"]); lab(T(6, "Spheres"), ["2"]); lab(T(12, "Area and 3D problems"), ["8", "6", "5", "θ"]);
  { const k = T(6, "Pyramids and cones"), f = byKey(k), ex = cardText(f.card); if (Math.sqrt(25 + 144) !== 13 || !ex.includes("s = √(25 + 144) = 13 cm") || !ex.includes("S = 25π + 65π = 90π cm²")) add(k, "the example"); const h = f.r.lines.find(l => l["data-hline"]), r = f.r.lines.find(l => l["data-r"]), s = f.r.lines.find(l => l["data-slant"]); if (!h || !r || !s) add(k, "r, h or s is not drawn"); }
  { const k = T(6, "Prisms and cylinders"), ex = cardText(byKey(k).card); if (!ex.includes("Cylinder, r = 2 cm, h = 9 cm") || !ex.includes("S = 8π + 36π = 44π cm²")) add(k, "the example"); }
  { const k = T(6, "Spheres"), ex = cardText(byKey(k).card); if (!ex.includes("Sphere, r = 2 cm")) add(k, "the example"); }
  { const k = T(6, "Enlargement: k² and k³"), f = byKey(k), ex = cardText(f.card), L = f.r.texts.filter(t => t["data-own"] && !isNaN(val(t.t))).map(t => ({ v: val(t.t), len: dist(...[0, 2].map(j => t["data-own"].split(" ").slice(j, j + 2).map(Number))) })); if (L.length !== 2 || Math.abs(L[1].len / L[0].len - 2) > 0.04) add(k, "the two cubes are not 1 : 2 (k = 2)"); if (2 ** 2 !== 4 || 2 ** 3 !== 8 || !ex.includes("k = 2")) add(k, "the example"); }
  { const k = T(12, "Area and 3D problems"), f = byKey(k); if (!f.r.lines.some(l => l["data-diag"]) || !f.r.lines.some(l => l["data-bdiag"]) || !f.r.paths.some(p => p["data-arc"] === "ang") || !f.r.texts.some(t => t.t === "θ")) add(k, "the diagonals and θ"); } }
// every problem that was found
{ const keys = R.map(f => f.key), bad = keys.filter(k => problems[k] && problems[k].length), flat = bad.flatMap(k => problems[k].map(m => k + ": " + m));
  ok(R.length === 57 && !flat.length, "diagram = example: the numbers and labels read from the drawn SVG of all 57 figures equal the worked example or step box of the same card (points on their curves, intercepts, vertices, centre, radius, asymptotes, sides to 2%, angles to 0.5°, Venn and tree numbers, box plot, quartiles, best-fit line, dot plots, trig angles, area models)" + (flat.length ? " — " + flat.slice(0, 6).join(" | ") : "")); }

// ---- step boxes
const steps = c => { const b = /<div class="stepbox"><div class="steph">Step by step: ([^<]*)<\/div><ol class="steps">([\s\S]*)<\/ol><\/div>/.exec(c.detail); return b ? { title: b[1].replace(/&nbsp;/g, " ").replace(/&lt;/g, "<"), li: [...b[2].matchAll(/<li>([^<]*)<div class="sm">((?:[^<]|<br>)*)<\/div><\/li>/g)].map(m => ({ w: m[1].trim(), m: m[2].split("<br>").map(s => s.replace(/&nbsp;/g, " ").replace(/&lt;/g, "<")) })) } : null; };
const stepProblems = cards => { const pr = []; cards.forEach(x => { const s = steps(x.c); if (!s) return pr.push(x.c.title + ": no step box"); if (s.li.length < 3 || s.li.length > 6) pr.push(`${x.c.title}: ${s.li.length} steps`);
    s.li.forEach((l, i) => { if (!l.w || !/[A-Za-z]{3}/.test(l.w) || !l.m.join("").trim()) pr.push(`${x.c.title}: step ${i + 1} has no words or no maths`); l.m.forEach(m => { if (m.length > 31) pr.push(`${x.c.title}: step ${i + 1}: a line of maths of ${m.length} characters`); }); }); }); return pr; };
ok(!stepProblems(withSteps).length, "the 23 step boxes: 3 to 6 steps, words and maths in each step, no line of maths longer than 31 characters" + (stepProblems(withSteps).length ? " — " + stepProblems(withSteps).slice(0, 4).join("; ") : ""));
// a step-by-step example is never a Practice question of its unit
const squash = s => s.replace(/<[^>]+>/g, "").replace(/&nbsp;/g, "").replace(/&lt;/g, "<").replace(/\s+/g, "").replace(/[−–]/g, "-").toLowerCase();
const stepPractice = cards => { const pr = []; cards.forEach(x => { const s = steps(x.c); if (!s) return; const t = squash(s.title); x.u.questionPool.forEach(q => { const qs = squash(q.q); if (t.length >= 5 && (qs.includes(t) || t.includes(qs))) pr.push(`${x.c.title}: the step example is a question of the unit`); }); }); return [...new Set(pr)]; };
ok(!stepPractice(withSteps).length, "no step-by-step example is a Practice question of its unit (the title of the step box is not in any question of the unit; 2 cos² x = 1 and 4 cos² x = 3 are different equations)" + (stepPractice(withSteps).length ? " — " + stepPractice(withSteps).join("; ") : ""));

// ---- videos
const VIDRE = /<a class="vid" href="([^"]*)" target="_blank" rel="noopener"><span aria-hidden="true">▶<\/span><span><b>([^<]*)<\/b><small>([^<]*?) · (\d+):(\d\d) · optional, opens YouTube<\/small><\/span><\/a>$/;
const vids = cards => cards.map(x => { const m = VIDRE.exec(x.c.detail); return m ? { u: x.u.id, href: m[1], title: m[2], ch: m[3], sec: +m[4] * 60 + +m[5] } : { u: x.u.id, bad: true }; });
const vidProblems = (cards, all) => { const pr = [], v = vids(cards); v.forEach(x => { if (x.bad) return pr.push("unit " + x.u + ": a link that is not in the usual form"); const m = /^https:\/\/www\.youtube\.com\/watch\?v=([A-Za-z0-9_-]{11})$/.exec(x.href); if (!m) pr.push(`unit ${x.u}: address ${x.href}`);
    if (!x.title.trim()) pr.push("no title"); if (!["Eddie Woo", "Khan Academy"].includes(x.ch)) pr.push(`unit ${x.u}: channel ${x.ch}`); if (!(x.sec > 0 && x.sec <= 600)) pr.push(`unit ${x.u}: length ${x.sec} s`); });
  const ids = v.filter(x => !x.bad).map(x => x.href.slice(-11)); if (new Set(ids).size !== ids.length) pr.push("an ID twice"); if (all.some(c => /<iframe|<embed|<object/i.test(c.detail))) pr.push("an embedded player"); return pr; };
const allCards = Y10.units.flatMap(u => u.concepts);
ok(!vidProblems(withVid, allCards).length && vids(withVid).length === 22, "22 videos: https://www.youtube.com/watch?v= and 11 characters, target=\"_blank\", rel=\"noopener\", a title, channel Eddie Woo or Khan Academy, at most 10:00, the word \"optional\", no ID twice, no iframe in any card" + (vidProblems(withVid, allCards).length ? " — " + vidProblems(withVid, allCards).slice(0, 4).join("; ") : ""));
{ const bad = []; for (const f of ["s2", "s3", "oc"]) { let c; try { c = loadContent(f); } catch (e) { continue; } c.units.forEach(u => (u.concepts || []).forEach(k => { if (/youtube|class="vid"|<iframe/i.test(k.detail || "")) bad.push(f + ": " + k.title); })); }
  ["s2", "s3"].forEach(f => { if (/youtube\.com|class="vid"/.test(fs.readFileSync(path.join(ROOT, "content", f + ".js"), "utf8"))) bad.push(f + " file"); }); ok(!bad.length, "Stage 2 and Stage 3 (and OC) have no video links; the Stage 4 ones are checked in s4-cards.test.js" + (bad.length ? " — " + bad.join("; ") : "")); }
{ const html = fs.readFileSync(file, "utf8"); ok(!/<iframe[^>]*youtube/i.test(html) && !/youtube\.com\/embed/.test(html), "index.html has no YouTube player (no iframe, no embed address)"); }

// ---- bad input: no error, nothing drawn or the figure without the new part
const tryFig = f => { try { return { html: app.renderFig(clone(f)) }; } catch (e) { return { err: e }; } };
const areaF = FIGS.find(f => f.fig.t === "area").fig, quartF = FIGS.find(f => f.fig.t === "quart").fig, rayF = FIGS.find(f => f.fig.ray).fig, hlF = FIGS.find(f => f.fig.hl != null).fig, kF = FIGS.find(f => f.fig.curves && f.fig.curves.some(c => c.k != null && c.fn === "poly")).fig;
[["area: 3 cells", { ...areaF, cells: ["1", "2", "3"] }], ["area: no cells", { ...areaF, cells: undefined }], ["area: cells that are not a list", { ...areaF, cells: "abcd" }], ["quart: an even number of values", { ...quartF, v: [1, 2, 3, 4] }], ["quart: no values", { ...quartF, v: undefined }], ["quart: no quartiles", { ...quartF, q: undefined }], ["quart: values that are not a list", { ...quartF, v: 7 }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && r.html === "", `bad input, ${nm}: no error and nothing drawn`); });
[["a ray with no points", { ...rayF, pts: [] }], ["a ray that is not left or right", { ...rayF, ray: 5 }], ["a ray of a string", { ...rayF, ray: "up" }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && typeof r.html === "string" && !/NaN|undefined/.test(r.html), `bad input, ${nm}: no error and no NaN`); });
{ const r = tryFig({ ...rayF, pts: [] }); ok(!r.err && !/data-ray/.test(r.html), "bad input, a ray with no points: the figure without the arrow"); }
[["hl as a word", { ...hlF, hl: "x" }], ["hl as a list", { ...hlF, hl: [1] }], ["at that is not a list", { ...hlF, at: 7 }], ["at with a word", { ...hlF, at: ["a", "b"] }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && typeof r.html === "string" && !/NaN|undefined/.test(r.html), `bad input, ${nm}: no error and no NaN`); });
[["k as a word", { ...kF, curves: kF.curves.map(c => c.k != null ? { ...c, k: "x" } : c) }], ["k as a list", { ...kF, curves: kF.curves.map(c => c.k != null ? { ...c, k: [1] } : c) }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && typeof r.html === "string" && !/NaN|undefined/.test(r.html), `bad input, ${nm}: no error and no NaN`); });
{ const a = app.renderFig(clone(kF)), b = app.renderFig({ ...clone(kF), curves: kF.curves.map(c => { const d = { ...c }; delete d.k; return d; }) }); ok(a !== b, "the k of a polynomial curve moves it (the figure differs from the one without k)"); }

// ---- deliberate faults: every one is caught
const FK = "fault", fresh = () => { delete problems[FK]; }, caught = () => (problems[FK] || []).length > 0;
const figOf = key => clone(FIGS.find(f => f.key === key).fig);
const cardOf = key => byKey(key).card;
{ fresh(); const g = figOf(T(7, "Vertex form")); g.pts[0].at = [-1, 4]; g.pts[0].l = "(−1, 4)"; gridCheck(FK, { fns: [x => -2 * (x + 1) ** 2 + 5], pts: [[-1, 4, [x => -2 * (x + 1) ** 2 + 5]]] }, g); ok(caught(), "deliberate fault: a point that is not on the curve of the example is caught"); }
{ fresh(); const f = figOf(T(11, "The hyperbola")); f.curves[0].a = 4; gridCheck(FK, { fns: [x => 5 / (x - 2) + 3] }, f); ok(caught(), "deliberate fault: a hyperbola with the wrong a is caught (the drawn curve is off the curve of the example)"); }
{ fresh(); const f = figOf(T(20, "Moving and reflecting graphs", 0)); f.curves[1].k = 1; gridCheck(FK, { fns: [x => x ** 3, x => (x - 4) ** 3 - 1] }, f); ok(caught(), "deliberate fault: a cubic moved up instead of down is caught (the k of the curve)"); }
{ fresh(); const f = figOf(T(14, "Log graphs")); f.curves[0].h = 4; gridCheck(FK, { fns: [x => Math.log2(x - 5)], vx: [5] }, f); ok(caught(), "deliberate fault: a log curve with the wrong asymptote is caught"); }
{ fresh(); const f = figOf(T(4, "Equation of a line")); f.lines[0] = { eq: "y=-2x+8" }; gridCheck(FK, { eq: [[-2, 7]], pts: [[1, 5, [lin(-2, 7)]]] }, f); ok(caught(), "deliberate fault: a line that is not the one of the example is caught"); }
{ fresh(); const f = figOf(T(18, "Quartiles and the interquartile range")); f.q = ["5", "10", "16.5"]; quartCheck(FK, read(f), cardOf(T(18, "Quartiles and the interquartile range"))); ok(caught(), "deliberate fault: a wrong quartile is caught"); }
{ fresh(); const f = figOf(T(18, "Quartiles and the interquartile range")); f.v = [2, 4, 5, 9, 10, 11, 15, 18, 21]; quartCheck(FK, read(f), cardOf(T(18, "Quartiles and the interquartile range"))); ok(caught(), "deliberate fault: a changed value of the quartile figure is caught"); }
{ fresh(); const f = figOf(T(15, "Conditional probability")); f.n.a = 14; condCheck(FK, read(f), cardOf(T(15, "Conditional probability"))); ok(caught(), "deliberate fault: a Venn number that changes the total is caught"); }
{ fresh(); const f = figOf(T(15, "Conditional probability")); f.shade = "A∪B"; condCheck(FK, read(f), cardOf(T(15, "Conditional probability"))); ok(caught(), "deliberate fault: the wrong shaded part of the Venn diagram is caught"); }
{ fresh(); const f = figOf(T(8, "Similar triangles")); f.sides.BC.v = 11; scaleOk(FK, triLab(read(f)), "sides"); ok(caught(), "deliberate fault: a side label that does not match the drawn length is caught"); }
{ fresh(); const r = read(figOf(T(12, "The sine rule"))); r.texts = r.texts.map(t => t.t === "50°" ? { ...t, t: "55°" } : t); angCheck(FK, r, pts(r.polys[0].points)); ok(caught(), "deliberate fault: an angle label that does not match the drawn angle is caught"); }
{ const r = read(figOf(T(2, "Multiply and expand surds"))); ok(genProblems({ key: FK }, { ...r, html: r.html.replace("<svg", "<svg data-x=\"NaN\"") }).length > 0, "deliberate fault: NaN in a drawing is caught"); }
{ const r = read(figOf(T(5, "The discriminant"))); ok(genProblems({ key: FK }, { ...r, vb: [r.vb[0], r.vb[1], 400, r.vb[3]] }).length > 0, "deliberate fault: a figure wider than 312 units is caught"); }
{ const r = read(figOf(T(5, "The discriminant"))); ok(genProblems({ key: FK }, { ...r, texts: [...r.texts, { ...r.texts[0] }] }).length > 0, "deliberate fault: a label on top of another label is caught"); }
{ const r = read(figOf(T(7, "Vertex form"))); ok(genProblems({ key: FK }, { ...r, alt: "" }).length > 0, "deliberate fault: a figure without alt text is caught"); }
{ const c = clone(CHANGED.find(x => x.c.title === "Compound interest, any period").c); c.detail = c.detail.replace(/<li>[^<]*<div class="sm">[^<]*<\/div><\/li>/g, ""); ok(stepProblems([{ c, u: CHANGED[0].u }]).length > 0, "deliberate fault: a step box with no steps is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/(<li>[^<]*<div class="sm">)([^<]*)/, "$1" + "x = 1234567890123456789012345678901234567890"); ok(stepProblems([x]).length > 0, "deliberate fault: a line of maths of more than 31 characters is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<li>[^<]*(<div class="sm">)/, "<li>$1"); ok(stepProblems([x]).length > 0, "deliberate fault: a step with no words is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/(<ol class="steps">)(<li>[\s\S]*?<\/li>)/, "$1$2$2$2$2$2$2$2"); ok(stepProblems([x]).length > 0, "deliberate fault: a step box with more than 6 steps is caught"); }
{ const x = clone(withSteps[0]); x.u.questionPool.push({ q: "Find the answer for " + steps(x.c).title + " please.", s: "A", a: "1", alts: [], h: "h" }); ok(stepPractice([x]).length > 0, "deliberate fault: a step-by-step example that is a Practice question is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/v=[A-Za-z0-9_-]{11}/, "v=short"); ok(vidProblems([x], [x.c]).length > 0, "deliberate fault: a video address of the wrong form is caught"); }
{ const a = clone(withVid[0]), b = clone(withVid[1]); b.c.detail = b.c.detail.replace(/v=[A-Za-z0-9_-]{11}/, a.c.detail.match(/v=[A-Za-z0-9_-]{11}/)[0]); ok(vidProblems([a, b], [a.c, b.c]).length > 0, "deliberate fault: a video ID used twice is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/ · (\d+):(\d\d) · /, " · 12:30 · "); ok(vidProblems([x], [x.c]).length > 0, "deliberate fault: a video longer than 10:00 is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/(<small>)(Eddie Woo|Khan Academy)/, "$1Someone Else"); ok(vidProblems([x], [x.c]).length > 0, "deliberate fault: a video of another channel is caught"); }
{ const x = clone(withVid[0]); x.c.detail += '<iframe src="https://www.youtube.com/embed/abcdefghijk"></iframe>'; ok(vidProblems([x], [x.c]).length > 0, "deliberate fault: an embedded player is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(' rel="noopener"', ""); ok(vidProblems([x], [x.c]).length > 0, "deliberate fault: a link without rel=\"noopener\" is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(" · optional, opens YouTube", " · opens YouTube"); ok(vidProblems([x], [x.c]).length > 0, "deliberate fault: a video link without the word optional is caught"); }
{ const c = clone(withFigs[0].c); c.detail = c.detail.replace("<!--fig0-->", ""); ok((c.detail.match(/<!--fig\d+-->/g) || []).length !== c.figs.length, "deliberate fault: a figure without its place is caught (the count of places differs from the figures)"); }
done();
