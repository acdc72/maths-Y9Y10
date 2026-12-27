// Year 10 PR 7a (y10-functions): the 7 figures of Units 17, 19 and 20 that use the new figure forms, read back from the drawn SVG of the real drawing code of index.html (renderFig, figAlt).
//   - polynomial curves on the grid (questions 17, 22 and 33 of the draft): every point of the path is on the curve (within 0.06 units, from the scale of the grid), inside the window,
//     the path reaches the window's edge at both ends, no label; 17 has zeros at -2, 0 and 2; 22 passes through (0, 3); 33 touches the x-axis at -1 and crosses it at 2
//   - trigonometric graphs (50 and 57): the axes are in scale (13 grid positions from 0 to 360 degrees, the numbers 0, 90, 180, 270 and 360, every y number on its grid line), every point of the path
//     is on the curve, 50 is at -0.5 at 120 and 240 degrees, 57 has its greatest value 4 at 90 degrees and its least value -2 at 270 degrees
//   - the unit circle (42): two axes through the centre, longer than the radius, P at 120 degrees; the other circle figures have no axes
//   - all 7 figures: at most 312 units wide, every mark inside the viewBox, no NaN, text at least 14 units, an alt text without an equation, "amplitude" or an answer
//   - bad input: a polynomial without zeros, a trigonometric graph with step 0, without curves or with an unknown function: no error, and the trigonometric graph draws nothing
//   - every other figure (Year 9, the ability test, s2, s3, s4, oc and the other Year 10 units, questions and cards) is drawn as on main (figure and alt text)
//   - deliberate faults: a zero moved, a curve not clipped, a trigonometric curve shifted by 30 degrees, a y number on the wrong line, axes shorter than the radius: each is caught
// Usage: node y10-funcfigs.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figTrig/.test(CODE) || !fs.existsSync(path.join(ROOT, "content", "y10.js"))) { ok(true, "this index.html has no polynomial curve, trigonometric graph or circle axes yet (main before y10-functions): nothing to check"); done(); }
const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,Y9_CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
}
const app = load(CODE);
const loadContent = name => { let g = null; new Function("registerCourseContent", "registerMockBank", fs.readFileSync(path.join(ROOT, "content", name + ".js"), "utf8"))(x => { g = x; }, x => { g = { units: [{ id: 0, questionPool: x.questions }] }; }); return g; };
const Y10 = loadContent("y10");
const UQ = id => (Y10.units.find(u => u.id === id) || { questionPool: [] }).questionPool;
const find = (id, s) => UQ(id).find(q => q.q.startsWith(s));
const Q = { 17: find(17, "Use the graph of y = x³ − 4x"), 22: find(17, "The sketch shows the graph of y = a(x + 2)"), 33: find(17, "The sketch shows a cubic graph."), 42: find(19, "P is the point on the unit circle"),
  50: find(19, "Use the graph of y = cos x"), 57: find(19, "The graph shows y = a sin x + c."), 86: find(20, "Use the graph of y = f(x) to find the range") };
ok(Object.values(Q).every(q => q && q.fig), "the 7 questions of Units 17, 19 and 20 with a figure are found (polynomials 17, 22, 33; unit circle 42; trigonometric graphs 50, 57; parabola 86)");

// ---- read the drawn SVG back
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => attrs(m[0]));
const textsOf = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => ({ ...attrs(m[1]), t: m[2] }));
function read(fig, appx = app) {
  const html = appx.renderFig(JSON.parse(JSON.stringify(fig))), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const vb = ((svg.match(/viewBox="([^"]+)"/) || [, ""])[1]).split(" ").map(Number), gm = (html.match(/data-grid="([^"]+)"/) || [, ""])[1].split(" ").map(Number);
  return { html, svg, vb, grid: gm, lines: tags(svg, "line"), circles: tags(svg, "circle"), polys: tags(svg, "polygon"), paths: tags(svg, "path"), texts: textsOf(svg),
    alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1] };
}
const near = (a, b, e = 0.06) => Math.abs(a - b) <= e;
const D2R = Math.PI / 180;

// ---- polynomial curves on the grid
const polyF = c => x => c.z.reduce((v, z) => v * (x - z), c.a == null ? 1 : c.a);
function polyRead(fig, r) {   // the polyline pieces in grid units
  const [x0, x1, y0, y1, u] = r.grid, ax = r.lines.filter(l => l.class === "fax"), oy = ax.find(a => a.x1 === a.x2), ox = ax.find(a => a.y1 === a.y2);
  const cv = r.paths.filter(p => p["data-curve"] && /^poly/.test(p["data-curve"]));
  const to = ([px, py]) => [(px - num(oy.x1)) / u, (num(ox.y1) - py) / u];
  const runs = cv.length ? cv[0].d.split("M").filter(Boolean).map(s => s.split("L").map(p => to(p.trim().split(/\s+/).map(Number)))) : [];
  return { n: cv.length, runs, pts: runs.flat(), win: { x0, x1, y0, y1 }, u };
}
function polyProblems(name, fig, r) {
  const pr = [], c = fig.curves[0], F_ = polyF(c), g = polyRead(fig, r), w = g.win, e = 0.06;
  if (g.n !== 1) return [`${name}: ${g.n} curve elements`];
  if (r.paths.some(p => p["data-crv"]) || r.lines.some(l => l["data-crv"]) || r.texts.some(t => /=|poly/.test(t.t))) pr.push(`${name}: a label on the curve`);
  if (g.pts.length < 60) pr.push(`${name}: only ${g.pts.length} points`);
  if (g.pts.some(([x, y]) => Math.abs(y - F_(x)) > e)) pr.push(`${name}: a point is not on the curve`);
  if (g.pts.some(([x, y]) => x < w.x0 - e || x > w.x1 + e || y < w.y0 - e || y > w.y1 + e)) pr.push(`${name}: a point is outside the window`);
  const edge = ([x, y]) => near(x, w.x0, 0.02) || near(x, w.x1, 0.02) || near(y, w.y0, 0.02) || near(y, w.y1, 0.02), a = g.pts[0] || [0, 0], b = g.pts[g.pts.length - 1] || [0, 0];
  if (!edge(a) || !edge(b)) pr.push(`${name}: an end is not on the window's edge (not clipped exactly)`);
  if (a[0] > w.x0 + 0.02 && !near(a[1], w.y0, 0.02) && !near(a[1], w.y1, 0.02)) pr.push(`${name}: the left end is inside the window`);
  return pr;
}
const crossings = (g, lo, hi) => { const out = []; g.runs.forEach(run => { let last = null; run.forEach(p => { const sg = p[1] > 0.03 ? 1 : p[1] < -0.03 ? -1 : 0; if (sg && last && sg !== last[0] && p[0] >= lo && p[0] <= hi) { const t = last[1][1] / (last[1][1] - p[1]); out.push(last[1][0] + (p[0] - last[1][0]) * t); } if (sg) last = [sg, p]; }); }); return out; };   // a sign change between two points clearly off the axis; a touch (the points on the axis) is not a crossing
{ const r = read(Q[17].fig), g = polyRead(Q[17].fig, r), pr = polyProblems("question 17", Q[17].fig, r), cr = crossings(g, -9, 9);
  ok(!pr.length && cr.length === 3 && [-2, 0, 2].every((z, i) => near(cr[i], z, 0.06)) && r.html.includes('data-curve="poly 1 -2 0 2"'),
    "question 17: the curve of y = x³ − 4x is on the numbered grid, every point on the curve, inside the window, ends on the window's edge, no label, and it crosses the x-axis at -2, 0 and 2" + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }
{ const r = read(Q[22].fig), g = polyRead(Q[22].fig, r), pr = polyProblems("question 22", Q[22].fig, r), q = g.pts.reduce((m, p) => Math.hypot(p[0], p[1] - 3) < Math.hypot(m[0], m[1] - 3) ? p : m, [9, 9]), cr = crossings(g, -9, 9);
  ok(!pr.length && Math.hypot(q[0], q[1] - 3) < 0.06 && cr.length === 3 && [-2, 1, 3].every((z, i) => near(cr[i], z, 0.06)),
    "question 22: the sketch curve passes through (0, 3) and crosses the x-axis at -2, 1 and 3, on the curve, inside the window, clipped at its edge, no label" + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }
{ const r = read(Q[33].fig), g = polyRead(Q[33].fig, r), pr = polyProblems("question 33", Q[33].fig, r), cr = crossings(g, -9, 9), nearMinus1 = g.pts.filter(p => Math.abs(p[0] + 1) < 0.5), touch = Math.min(...nearMinus1.map(p => Math.hypot(p[0] + 1, p[1])));
  ok(!pr.length && nearMinus1.length > 10 && nearMinus1.every(p => p[1] <= 0.01) && touch < 0.06 && cr.length === 1 && near(cr[0], 2, 0.06),
    "question 33: the curve touches the x-axis at -1 (y has the same sign on both sides) and crosses it at 2 only, on the curve, inside the window, clipped at its edge, no label" + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }

// ---- trigonometric graphs
function trigProblems(name, fig, r) {
  const pr = [], [lo, hi, st] = fig.y, n = Math.round((hi - lo) / st), ax = r.lines.filter(l => l["data-axis"]), ax_ = ax.find(l => l["data-axis"] === "x"), ay = ax.find(l => l["data-axis"] === "y");
  if (!ax_ || !ay) return [`${name}: an axis is missing`];
  const ox = num(ay.x1), oy = num(ax_.y1), gx = {}, gy = {};
  r.lines.forEach(l => { if (l["data-gx"] != null) gx[l["data-gx"]] = num(l.x1); if (l["data-gy"] != null) gy[l["data-gy"]] = num(l.y1); });
  const xs = Array.from({ length: 12 }, (_, k) => gx[30 * (k + 1)]);
  if (xs.some(v => v == null) || xs.some((v, k) => !near(v, ox + 19 * (k + 1), 0.06))) pr.push(`${name}: the grid lines are not every 30 degrees in scale`);
  const sy = Math.min(34, Math.floor(170 / n)), per = sy / st;   // units of the y axis, in px per unit
  for (let k = 0; k <= n; k++) { const v = +(lo + k * st).toFixed(6); if (Math.abs(v) < 1e-9) continue; if (gy[String(v)] == null || !near(gy[String(v)], oy - v * per, 0.06)) pr.push(`${name}: the grid line at y = ${v} is not in scale`); }
  const tx = r.texts.filter(t => /°$/.test(t.t)), want = ["0°", "90°", "180°", "270°", "360°"];
  if (tx.map(t => t.t).join() !== want.join()) pr.push(`${name}: the x numbers are ${tx.map(t => t.t)}`); else tx.forEach((t, i) => { if (!near(num(t.x), ox + 19 * 3 * i, 0.06)) pr.push(`${name}: the number ${t.t} is not at its place`); });
  const ty = r.texts.filter(t => t["text-anchor"] === "end");
  if (ty.length !== n + 1) pr.push(`${name}: ${ty.length} y numbers, not ${n + 1}`);
  ty.forEach(t => { const v = +t.t.replace("−", "-"), yy = oy - v * per; if (Math.abs(num(t.y) - yy) > 8) pr.push(`${name}: the number ${t.t} is not on its grid line`); });
  const cv = r.paths.filter(p => p["data-curve"]); if (cv.length !== fig.curves.length) return pr.concat(`${name}: ${cv.length} curves`);
  fig.curves.forEach((K, i) => { const a = K.a == null ? 1 : K.a, b = K.b || 1, c = K.c || 0, F_ = v => a * Math[K.fn](b * v * D2R) + c, pts = cv[i].d.replace(/^M/, "").split(/\s*L/).map(p => p.trim().split(/\s+/).map(Number)).map(([px, py]) => [(px - ox) / (19 / 30), (oy - py) / per]);
    if (pts.length !== 121) pr.push(`${name}: ${pts.length} points on the curve`);
    if (pts.some(([d, v]) => Math.abs(v - F_(d)) > 0.06 || d < -0.1 || d > 360.1)) pr.push(`${name}: a point is not on the curve`); });
  return pr;
}
{ const r = read(Q[50].fig), pr = trigProblems("question 50", Q[50].fig, r), [lo, hi, st] = Q[50].fig.y, per = Math.min(34, Math.floor(170 / Math.round((hi - lo) / st))) / st, ox = num(r.lines.find(l => l["data-axis"] === "y").x1), oy = num(r.lines.find(l => l["data-axis"] === "x").y1);
  const pts = r.paths.find(p => p["data-curve"]).d.replace(/^M/, "").split(/\s*L/).map(p => p.trim().split(/\s+/).map(Number)).map(([px, py]) => [Math.round((px - ox) / (19 / 30)), (oy - py) / per]);
  const at = d => pts.find(p => p[0] === d)[1];
  ok(!pr.length && near(at(120), -0.5) && near(at(240), -0.5) && near(at(0), 1) && near(at(180), -1) && pts.filter(p => near(p[1], -0.5, 0.03)).map(p => p[0]).join() === "120,240",
    "question 50: y = cos x on axes in scale (13 grid positions, numbers 0° to 360°, every y number on its grid line), every point on the curve, -0.5 at exactly 120° and 240°" + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }
{ const r = read(Q[57].fig), pr = trigProblems("question 57", Q[57].fig, r), [lo, hi, st] = Q[57].fig.y, per = Math.min(34, Math.floor(170 / Math.round((hi - lo) / st))) / st, ox = num(r.lines.find(l => l["data-axis"] === "y").x1), oy = num(r.lines.find(l => l["data-axis"] === "x").y1);
  const pts = r.paths.find(p => p["data-curve"]).d.replace(/^M/, "").split(/\s*L/).map(p => p.trim().split(/\s+/).map(Number)).map(([px, py]) => [Math.round((px - ox) / (19 / 30)), (oy - py) / per]), at = d => pts.find(p => p[0] === d)[1];
  ok(!pr.length && near(at(90), 4) && near(at(270), -2) && near(Math.max(...pts.map(p => p[1])), 4) && near(Math.min(...pts.map(p => p[1])), -2) && near(at(0), 1) && near(at(180), 1),
    "question 57: y = a sin x + c on axes in scale, every point on the curve, greatest value 4 at 90°, least value -2 at 270°, the middle line at 1" + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }

// ---- the unit circle with axes
function circProblems(name, fig, r) {
  const pr = [], c = r.circles.find(z => z["data-centre"]), ax = r.lines.filter(l => l["data-axis"]), big = r.circles.concat([]);
  if (!c) return [`${name}: no centre`];
  const cx = num(c.cx), cy = num(c.cy), ringEl = r.paths.find(z => z["data-circle"]), R = ringEl ? num(ringEl["data-circle"]) : 80;
  if (ax.length !== 2) return [`${name}: ${ax.length} axes`];
  const X = ax.find(l => l["data-axis"] === "x"), Y = ax.find(l => l["data-axis"] === "y");
  if (!X || !Y) return [`${name}: an axis is missing`];
  if (!(near(num(X.y1), cy) && near(num(X.y2), cy) && Math.min(num(X.x1), num(X.x2)) < cx - R - 6 && Math.max(num(X.x1), num(X.x2)) > cx + R + 6)) pr.push(`${name}: the x axis does not pass through the centre or is not longer than the radius`);
  if (!(near(num(Y.x1), cx) && near(num(Y.x2), cx) && Math.min(num(Y.y1), num(Y.y2)) < cy - R - 6 && Math.max(num(Y.y1), num(Y.y2)) > cy + R + 6)) pr.push(`${name}: the y axis does not pass through the centre or is not longer than the radius`);
  if (!r.texts.some(t => t.t === "x") || !r.texts.some(t => t.t === "y")) pr.push(`${name}: the axis letters x and y are missing`);
  const P_ = r.texts.find(t => t.t === "P"); if (!P_) pr.push(`${name}: no point P`);
  const dots = r.circles.filter(z => z["data-cpt"] === "P"); const pd = dots.find(z => Math.abs(Math.hypot(num(z.cx) - cx, num(z.cy) - cy) - R) < 1.5 && Math.abs(Math.atan2(cy - num(z.cy), num(z.cx) - cx) / D2R - fig.pts.P) < 0.5);
  if (!pd) pr.push(`${name}: no dot P on the circle at ${fig.pts.P} degrees`);
  return pr;
}
{ const r = read(Q[42].fig), pr = circProblems("question 42", Q[42].fig, r);
  const others = [];
  [...app.Y9_CHAPTERS.flatMap(c => c.questionPool), ...app.ASSESSMENT, ...Y10.units.flatMap(u => u.questionPool), ...["s2", "s3", "s4", "oc"].flatMap(n => loadContent(n).units.flatMap(u => [...(u.questionPool || []), ...(u.concepts || [])]))].forEach(q => { if (q.fig && q.fig.t === "circle" && !q.fig.axes) others.push(q.fig); });
  ok(!pr.length && others.length > 0 && others.every(f => !/data-axis/.test(app.renderFig(JSON.parse(JSON.stringify(f))))),
    `question 42: the circle has an x axis and a y axis through its centre, both longer than the radius and lettered, P at 120°; none of the ${others.length} other circle figures has an axis` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }

// ---- all 7 figures: size, marks inside the viewBox, no NaN, text size, the alt text
function genProblems(fig, r) {
  const pr = [], [vx, vy, vw, vh] = r.vb; if (!r.svg) return ["no svg"];
  if (/NaN|undefined|Infinity/.test(r.html)) pr.push("NaN or undefined in the drawing");
  if (!(vw <= 312)) pr.push("the figure is " + vw + " units wide");
  const inside = (x, y, what) => { if (!(x >= vx - 0.01 && x <= vx + vw + 0.01 && y >= vy - 0.01 && y <= vy + vh + 0.01)) pr.push(what + " outside the viewBox"); };
  r.lines.forEach(l => { inside(num(l.x1), num(l.y1), "a line end"); inside(num(l.x2), num(l.y2), "a line end"); });
  r.circles.forEach(c => { const rad = num(c.r); inside(num(c.cx) - rad, num(c.cy) - rad, "a dot"); inside(num(c.cx) + rad, num(c.cy) + rad, "a dot"); });
  r.paths.filter(p => /^[ML\d\s.\-]+$/.test(p.d || "")).forEach(p => { (p.d || "").replace(/[ML]/g, " ").trim().split(/\s+/).reduce((acc, v, i, arr) => { if (i % 2 === 0 && arr[i + 1] != null) inside(num(v), num(arr[i + 1]), "a path point"); return acc; }, 0); });
  r.texts.forEach(t => { const fs = t.style ? num((t.style.match(/font-size:([\d.]+)px/) || [, 0])[1]) : 16; if (fs < 14) pr.push(`text "${t.t}" is ${fs} units`);
    const w = t.t.length * fs * 0.62, x = num(t.x), a = t["text-anchor"], l = a === "middle" ? x - w / 2 : a === "end" ? x - w : x, rr = l + w; inside(l, num(t.y), `text "${t.t}"`); inside(rr, num(t.y), `text "${t.t}"`); });
  return pr;
}
const ANS = { 17: ["−2<x<0", "x>2"], 22: ["1/2", "0.5"], 33: ["25"], 42: ["√3/2", "(−1/2"], 50: ["120°", "240°"], 57: ["a=3", "c=1"], 86: ["y≥−3"] };
for (const [n, q] of Object.entries(Q)) { const r = read(q.fig), pr = genProblems(q.fig, r), alt = app.figAlt(q.fig);
  const badAlt = /=|equation|amplitude|period|solution|median/i.test(alt) || ANS[n].some(a => alt.includes(a));
  ok(!pr.length && !badAlt && alt.length > 20, `question ${n} (${q.fig.t}): at most 312 units wide, every mark inside the viewBox, no NaN, text at least 14 units, an alt text without an equation, "amplitude" or an answer` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "") + (badAlt ? " — alt: " + alt.slice(0, 120) : "")); }
ok(/smooth cubic curve/.test(app.figAlt(Q[22].fig)) && /crosses the x-axis at 3 points/.test(app.figAlt(Q[22].fig)) && /touches the x-axis/.test(app.figAlt(Q[33].fig)) && /crosses the x-axis at −2/.test(app.figAlt(Q[17].fig)) && /^Graph with x from 0° to 360°/.test(app.figAlt(Q[50].fig)) && /on x and y axes that cross at its centre/.test(app.figAlt(Q[42].fig)),
  "the alt texts: a smooth cubic curve (zeros named only on the numbered grid), a wave through five points of a trigonometric graph, the axes of the circle");

// ---- bad input: no error, and nothing drawn for a trigonometric graph
const tryFig = f => { try { return { html: app.renderFig(JSON.parse(JSON.stringify(f))), alt: app.figAlt(JSON.parse(JSON.stringify(f))) }; } catch (e) { return { err: e }; } };
const tg = Q[50].fig, gp_ = Q[17].fig;
[["a polynomial without z", { ...gp_, curves: [{ fn: "poly", a: 1 }] }], ["a polynomial with empty z", { ...gp_, curves: [{ fn: "poly", z: [] }] }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && !/data-curve="poly/.test(r.html), `bad input, ${nm}: no curve and no error`); });
[["a trigonometric graph with step 0", { ...tg, y: [-1, 1, 0] }], ["a trigonometric graph without curves", { ...tg, curves: undefined }], ["a trigonometric graph with an unknown function", { ...tg, curves: [{ fn: "tan" }] }], ["a trigonometric graph without y", { t: "trig", need: "R", curves: [{ fn: "sin" }] }],
  ["a trigonometric graph with the lowest value above 0", { ...tg, y: [1, 3, 1] }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && r.html === "", `bad input, ${nm}: nothing drawn and no error`); });

// ---- every figure outside these 7 is drawn as main draws it
let MAIN = null; try { MAIN = execSync("git show main:index.html", { cwd: ROOT, maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString(); } catch (e) { MAIN = null; }
if (!MAIN) ok(true, "no main branch to compare with here: the same-as-main check is skipped"); else {
  const old = load(script(MAIN)), figs = []; let skipped = 0;
  const spaceless = (f, s) => (f.t === "jug" && f.unit !== "L" || f.t === "dial") && f.max >= 1000 ? String(s).replace(/\u202f/g, "").replace(/viewBox="[^"]*" width="[^"]*"/, "").replace(/<text x="[^"]*" y="[^"]*"([^>]*data-role="scale")/g, "<text$1") : s;   // thousands-space: jug (mL) and dial scales from 1 000 up are compared without the space, the numbers' places and the viewBox (tests/figures-2b4.test.js checks those); everything else must be the same
  const newOpt = { fraction: ["r", "cell"] };
  const mainCant = f => ["dots", "tally", "balance", "compass", "solids"].includes(f.t) || (newOpt[f.t] || []).some(k => k in f);   // s2-summary-cards: the Stage 2 card figures in the 5 new forms or with a new option, which main cannot draw yet; every other figure, the Stage 3 cards included, is on main now and is compared
  const take = (items, tag) => items.forEach(q => { if (q.fig) figs.push([tag, q.fig]); (q.figs || []).forEach(f => { if (f) { if (mainCant(f)) skipped++; else figs.push([tag + " card", f]); } }); });
  app.Y9_CHAPTERS.forEach(c => { take(c.questionPool, "y9"); take(c.concepts || [], "y9 card"); });
  take(app.ASSESSMENT, "bank");
  for (const f of ["s2", "s3", "s4", "oc"]) loadContent(f).units.forEach(u => { take(u.questionPool || [], f); take(u.concepts || [], f + " card"); });
  Y10.units.forEach(u => { take(u.questionPool, "y10"); take(u.concepts || [], "y10 card"); });
  const bad = []; figs.forEach(([tag, fig]) => { const a = app.renderFig(JSON.parse(JSON.stringify(fig))), b = old.renderFig(JSON.parse(JSON.stringify(fig)));
    if (spaceless(fig, a) !== spaceless(fig, b) || spaceless(fig, app.figAlt(fig)) !== spaceless(fig, old.figAlt(fig))) bad.push(tag + " " + JSON.stringify(fig).slice(0, 80)); });
  ok(figs.length >= 560 && !bad.length && skipped === 14, `every one of the ${figs.length} other figures (Year 9, the ability test, s2, s3, s4, oc and Year 10; questions and cards; every figure kind, the 6 figures of PR 7a included) is drawn byte for byte as main draws it, with its alt text; ${skipped} Summary card figures main cannot draw yet` + (bad.length ? " — " + bad.slice(0, 3).join("; ") : "")); }

// ---- deliberate faults: each must make a check fail
const mutate = (from, to) => { if (CODE.split(from).length !== 2) return null; return load(CODE.replace(from, () => to)); };
const caught = (from, to, f) => { const m = mutate(from, to); if (!m) return false; try { return f(m).length > 0; } catch (e) { return true; } };
ok(caught("const F=x=>K.z.reduce((v,z)=>v*(x-z),+K.a||1)", "const F=x=>K.z.reduce((v,z)=>v*(x-z-(z===2?0.3:0)),+K.a||1)", m => { const r = read(Q[17].fig, m), g = polyRead(Q[17].fig, r); return [...polyProblems("q17", Q[17].fig, r), ...(crossings(g, -9, 9).every((z, i) => near(z, [-2, 0, 2][i], 0.06)) ? [] : ["zero moved"])]; }), "deliberate fault: a zero moved is caught (question 17)");
ok(caught("inn=y>=y0&&y<=y1,", "inn=true,", m => polyProblems("q17", Q[17].fig, read(Q[17].fig, m))), "deliberate fault: a curve that is not clipped to the window is caught (question 17)");
ok(caught("F=v=>a*Math[K.fn](b*v*D2R)+c,ps=Array.from", "F=v=>a*Math[K.fn](b*(v+30)*D2R)+c,ps=Array.from", m => trigProblems("q50", Q[50].fig, read(Q[50].fig, m))), "deliberate fault: a trigonometric curve shifted by 30° is caught (question 50)");
ok(caught("const v=tv(k);C.text(gp(-7,Y(v)),f2n(v)", "const v=tv(k);C.text(gp(-7,Y(v)+sy*0.5),f2n(v)", m => trigProblems("q57", Q[57].fig, read(Q[57].fig, m))), "deliberate fault: a y number on the wrong line is caught (question 57)");
ok(caught("const e=R+24;", "const e=R-24;", m => circProblems("q42", Q[42].fig, read(Q[42].fig, m))), "deliberate fault: axes shorter than the radius are caught (question 42)");
ok(caught("sx=19,sy=", "sx=20,sy=", m => trigProblems("q50", Q[50].fig, read(Q[50].fig, m))), "deliberate fault: grid lines every 30° at the wrong scale are caught (question 50)");
done();
