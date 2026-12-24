// Year 10 PR 5 (y10-curves-chance): the 5 new grid figures: hyperbolas (questions 9 and 32 of Units 11), a circle (12) and shaded regions (20 and 27).
// What it checks, on the real drawing code of index.html (renderFig, figAlt), reading the drawn SVG back:
//   - 9 and 32: two branches, every point on the true curve y = a/x + k (within 0.03) and inside the window, no point joins the two branches (one side of the vertical asymptote each);
//     9 passes through (1, 3) and (-3, -1); 32 through (1, 3) and (-2, 0)
//   - 20 and 27: every whole-number and half point of the window that is not on a line is inside the drawn region exactly when the keyed option is true for it; the line of 20 is dashed, the lines of 27 are not
//   - 12: the circle has centre (1, 2) and radius 3 in grid units
//   - all 5: 30 px per unit, no NaN, an alt text that gives no answer value and no inequality sign
//   - bad input: a = 0 or no a draws no curve; a shade equation that is not a line draws no region; no error in any case
//   - every grid figure outside Units 11, 15 and 16 is drawn byte for byte as on main
//   - deliberate faults: a curve moved by 1 unit, "above" and "below" swapped, a missing branch, a region not clipped: each is caught
// Usage: node y10-regions.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/K\.fn==='hyp'/.test(CODE) || !fs.existsSync(path.join(ROOT, "content", "y10.js"))) { ok(true, "this index.html has no hyperbola or shaded region yet (main before y10-curves-chance): nothing to check"); done(); }
const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,registerCourseContent,Y9_CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
}
const app = load(CODE);
const loadContent = name => { let g = null; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, "content", name + ".js"), "utf8"))(x => { g = x; }); return g; };
const Y10 = loadContent("y10"), ALLQ = Y10.units.flatMap(u => u.questionPool);
const Q = s => ALLQ.find(q => q.q.startsWith(s));
const Q9 = Q("The graph shows y = a/x. Use"), Q32 = Q("The graph shows y = a/x + k."), Q12 = Q("The graph shows a circle."), Q20 = Q("The line in the graph is y = x + 1."), Q27 = Q("The lines in the graph are y = x and x + y = 4.");
ok([Q9, Q32, Q12, Q20, Q27].every(q => q && q.fig && q.fig.t === "grid"), "the 5 questions (9, 32, 12, 20 and 27 of PR 5) are found with a grid figure");

// ---- read the drawn SVG back: the window and scale (data-grid), the origin (axes), every path in data coordinates
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => m[0]);
function read(fig, appx = app) {
  const html = appx.renderFig(JSON.parse(JSON.stringify(fig))), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const g = (html.match(/data-grid="([^"]+)"/) || [, ""])[1].split(" ").map(Number), [x0, x1, y0, y1, u] = g;
  const ax = tags(svg, "line").filter(t => /class="fax"/.test(t)).map(attrs), ox = ax.find(a => a.x1 === a.x2), oy = ax.find(a => a.y1 === a.y2);
  const to = ([px, py]) => [(px - num(ox.x1)) / u, (num(oy.y1) - py) / u];
  const pts = d => d.replace(/[ML]/g, " ").trim().split(/\s+/).reduce((o, v, i, a) => (i % 2 ? o : [...o, [num(v), num(a[i + 1])]]), []).map(to);
  const hyp = tags(svg, "path").filter(t => /data-curve="hyp/.test(t)).map(attrs), reg = tags(svg, "path").filter(t => /data-region=/.test(t)).map(attrs);
  const circ = tags(svg, "path").filter(t => /data-circle=/.test(t)).map(attrs);
  return { html, svg, win: { x0, x1, y0, y1 }, u, hyp, reg, circ, branches: hyp.length ? hyp[0].d.split("M").filter(Boolean).map(pts) : [], region: reg.length ? pts(reg[0].d.replace(/Z/, "")) : null,
    dashed: tags(svg, "line").filter(t => /class="fd"/.test(t)).length, solid: tags(svg, "line").filter(t => /data-eq=/.test(t) && /class="fs"/.test(t)).length, alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1], toData: to, ox, oy };
}
const hypY = (c, x) => c.a / (x - (c.h || 0)) + (c.k || 0), hypX = (c, y) => c.a / (y - (c.k || 0)) + (c.h || 0);

// ---- the hyperbolas: two branches, on the true curve, inside the window, never joined, through the given points
const hypProblems = (q, r) => { const c = q.fig.curves[0], pr = [], w = r.win, e = 0.03, H = c.h || 0;
  if (r.hyp.length !== 1 || r.branches.length !== 2) return [`${r.hyp.length} curve elements, ${r.branches.length} branches`];
  if (r.hyp[0]["data-crv"] != null || /data-crv=/.test(r.svg)) pr.push("a label tag on the curve");
  r.branches.forEach((b, i) => { if (b.length < 40) pr.push(`branch ${i}: only ${b.length} points`);
    b.forEach(([x, y]) => { if (!(Math.min(Math.abs(y - hypY(c, x)), Math.abs(x - hypX(c, y))) < e)) pr.push(`branch ${i}: (${x.toFixed(2)}, ${y.toFixed(2)}) is not on the curve`);
      if (x < w.x0 - e || x > w.x1 + e || y < w.y0 - e || y > w.y1 + e) pr.push(`branch ${i}: (${x.toFixed(2)}, ${y.toFixed(2)}) is outside the window`); }); });
  const side = r.branches.map(b => b.every(p => p[0] < H) ? "L" : b.every(p => p[0] > H) ? "R" : "X").join("");
  if (side !== "LR" && side !== "RL") pr.push("the branches are not on the two sides of the vertical asymptote: " + side);
  return [...new Set(pr)]; };
const near = (r, x, y) => r.branches.some(b => b.some(p => Math.hypot(p[0] - x, p[1] - y) < 0.1));
for (const [n, q, through] of [[9, Q9, [[1, 3], [-3, -1], [3, 1], [-1, -3]]], [32, Q32, [[1, 3], [-2, 0], [2, 2], [-1, -1]]]]) {
  const r = read(q.fig), pr = hypProblems(q, r);
  ok(!pr.length, `question ${n}: one unlabelled hyperbola of 2 branches, every point on the curve and inside the window, the branches on the two sides of the vertical asymptote, never joined` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : ""));
  ok(through.every(([x, y]) => near(r, x, y)), `question ${n}: the curve passes through ${through.map(p => "(" + p + ")").join(", ")}`);
}
{ const r = read(Q32.fig); ok(r.dashed === 1 && /data-eq="0 1"/.test(r.html), "question 32: the dashed asymptote y = 1 is drawn (one dashed line)"); }

// ---- the shaded regions: every whole-number and half point of the window that is not on a line is in the region exactly when the keyed option is true
const eqOf = e => { const m = String(e).replace(/\s/g, "").match(/^y=(-?\d*\.?\d*)x([+-]\d*\.?\d+)?$/), k = String(e).replace(/\s/g, "").match(/^y=(-?\d*\.?\d+)$/); return m ? { m: m[1] === "" ? 1 : m[1] === "-" ? -1 : +m[1], c: m[2] ? +m[2] : 0 } : k ? { m: 0, c: +k[1] } : null; };
const inPoly = (poly, [px, py]) => { let ins = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, yi] = poly[i], [xj, yj] = poly[j];
    const dx = xj - xi, dy = yj - yi, t = ((px - xi) * dx + (py - yi) * dy) / (dx * dx + dy * dy || 1), qx = xi + Math.max(0, Math.min(1, t)) * dx, qy = yi + Math.max(0, Math.min(1, t)) * dy;
    if (Math.hypot(px - qx, py - qy) < 1e-6) return true;   // on the boundary of the drawn region
    if ((yi > py) !== (yj > py) && px < (xj - xi) * (py - yi) / (yj - yi) + xi) ins = !ins; }
  return ins; };
const keyed = q => { const o = q.mc["ABCD".indexOf(q.a)].replace(/≤/g, "<=").replace(/≥/g, ">=").replace(/ and /g, " && "); return new Function("x", "y", "return " + o + ";"); };
const regionProblems = (q, r, fig = q.fig) => { const f = keyed(q), pr = [], L = fig.lines.map(l => eqOf(l.eq)), w = r.win; let n = 0;
  if (!r.region) return ["no region drawn"];
  for (let x = w.x0; x <= w.x1; x += 0.5) for (let y = w.y0; y <= w.y1; y += 0.5) { if (L.some(l => Math.abs(y - (l.m * x + l.c)) < 1e-9)) continue; n++;
    if (inPoly(r.region, [x, y]) !== f(x, y)) pr.push(`(${x}, ${y}) is ${inPoly(r.region, [x, y]) ? "inside" : "outside"} the drawn region but the keyed option is ${f(x, y)}`); }
  return n > 100 ? pr : ["only " + n + " points tested"]; };
for (const [n, q, dashed, solid] of [[20, Q20, 1, 0], [27, Q27, 0, 2]]) {
  const r = read(q.fig), pr = regionProblems(q, r);
  ok(!pr.length, `question ${n}: every whole and half point of the window off the lines is inside the drawn region exactly when the keyed option (${q.a}: ${q.mc["ABCD".indexOf(q.a)]}) is true` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : ""));
  ok(r.dashed === dashed && r.solid === solid && r.reg.length === 1, `question ${n}: ${dashed ? "the line is dashed" : "both lines are solid"}, one region`);
}

// ---- the circle of question 12: centre (1, 2), radius 3
{ const r = read(Q12.fig), a = r.circ.length ? r.circ[0].d.match(/^M([-\d.]+) ([-\d.]+) A([-\d.]+) ([-\d.]+) 0 1 0 ([-\d.]+) ([-\d.]+)/) : null;
  const c = a ? [[+a[1], +a[2]], [+a[5], +a[6]]].map(r.toData) : null, rad = a ? +a[3] / r.u : null;
  ok(a && r.circ.length === 1 && Math.abs((c[0][0] + c[1][0]) / 2 - 1) < 0.03 && Math.abs((c[0][1] + c[1][1]) / 2 - 2) < 0.03 && Math.abs(rad - 3) < 0.03 && Math.abs(+a[4] / r.u - 3) < 0.03,
    `question 12: the circle has centre (${c && ((c[0][0] + c[1][0]) / 2).toFixed(2)}, ${c && ((c[0][1] + c[1][1]) / 2).toFixed(2)}) and radius ${rad && rad.toFixed(2)} in grid units (1, 2 and 3)`); }

// ---- all 5: 30 px per unit, no NaN, an alt text with no answer value and no inequality sign
{ const R5 = [Q9, Q32, Q12, Q20, Q27].map(q => read(q.fig));
  ok(R5.every(r => r.u === 30 && /data-grid="-?[0-9.]+ -?[0-9.]+ -?[0-9.]+ -?[0-9.]+ 30 /.test(r.html)), "the 5 new grids (9, 32, 12, 20, 27) each have 30 px per unit in data-grid");
  ok(R5.every(r => r.svg.length > 500 && !/NaN|Infinity|undefined/.test(r.html)), "the 5 new grids: no NaN, Infinity or undefined in the SVG");
  ok([Q9, Q32, Q12, Q20, Q27].every(q => { const a = app.figAlt(q.fig), body = a.replace(/Coordinate grid.*?same scale on both axes/, ""); return a.length > 40 && !/[<>≤≥=]/.test(body) && !/\d/.test(body); }),
    "the alt texts give no number outside the grid window and no inequality sign or equals sign (" + [Q9, Q32, Q12, Q20, Q27].map(q => app.figAlt(q.fig).replace(/Coordinate grid.*?same scale on both axes; /, "")).join(" | ") + ")"); }

// ---- bad input draws no curve and no region, and no error
const base = Q9.fig, tryFig = f => { try { return read(f); } catch (e) { return { err: e }; } };
[{ fn: "hyp", a: 0 }, { fn: "hyp" }, { fn: "hyp", a: "x" }].forEach(c => { const r = tryFig({ ...base, curves: [c] }); ok(!r.err && r.hyp.length === 0 && r.svg.length > 300, `bad input ${JSON.stringify(c)}: no curve drawn, no error, the grid is still drawn`); });
[[{ eq: "y=x^2" }], [{ eq: "x=3", side: "above" }], [{ eq: "y=x+1", side: "above" }, { eq: "banana", side: "below" }]].forEach(s => { const r = tryFig({ ...Q20.fig, shade: s });
  ok(!r.err && r.svg.length > 300, `bad shade ${JSON.stringify(s)}: no error` + (s.every(x => eqOf(x.eq)) ? "" : ", no region drawn")); if (!r.err && !s.every(x => eqOf(x.eq))) ok(r.reg.length === 0, `bad shade ${JSON.stringify(s)}: no region`); });
{ const r = tryFig({ ...base, curves: [{ fn: "hyp", a: 3 }, { fn: "hyp", a: -3, h: 0, k: 0 }] }); ok(!r.err && r.hyp.length === 2, "two hyperbolas in one figure (a > 0 and a < 0): both are drawn"); }
{ const r = read({ ...base, curves: [{ fn: "hyp", a: -3 }] }), c = { a: -3 }, b = r.branches; ok(r.hyp.length === 1 && b.length === 2 && b.every(br => br.every(p => Math.min(Math.abs(p[1] - hypY(c, p[0])), Math.abs(p[0] - hypX(c, p[1]))) < 0.03)) && /upper left and one at the lower right/.test(r.alt), "a < 0: the branches are at the upper left and the lower right, on the curve, and the alt text says so"); }
{ const r = read({ ...base, curves: [{ fn: "hyp", a: 2, h: 1, k: -1 }] }); ok(r.branches.length === 2 && r.branches.every(br => br.every(p => Math.min(Math.abs(p[1] - hypY({ a: 2, h: 1, k: -1 }, p[0])), Math.abs(p[0] - hypX({ a: 2, h: 1, k: -1 }, p[1]))) < 0.03)), "y = 2/(x − 1) − 1: both branches on the curve"); }

// ---- every grid figure outside Units 11, 15 and 16 is drawn as main draws it (the shade and hyperbola code adds nothing to them)
let MAIN = null; try { MAIN = execSync("git show main:index.html", { cwd: ROOT, maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString(); } catch (e) { MAIN = null; }
if (!MAIN) ok(true, "no main branch to compare with here: the same-as-main check is skipped"); else {
  const old = load(script(MAIN)), figs = []; let skipped = 0;
  const mainCant = f => (f.curves || []).some(c => c.fn === "poly");   // PR 7a (y10-functions): the only 3 grid figures that main cannot draw yet (a polynomial curve); the parabola of question 86 stays in the check
  const take = (qs, tag) => qs.forEach(q => { if (q.fig && q.fig.t === "grid") { if (mainCant(q.fig)) skipped++; else figs.push([tag, q.fig]); } });
  app.Y9_CHAPTERS.forEach(c => { take(c.questionPool, "y9"); c.concepts && c.concepts.forEach(k => k.fig && take([k], "y9 card")); });
  take(app.ASSESSMENT, "bank");
  for (const f of ["s2", "s3", "s4"]) loadContent(f).units.forEach(u => take(u.questionPool, f));
  take(Y10.units.filter(u => ![11, 15, 16].includes(u.id)).flatMap(u => u.questionPool), "y10");
  const bad = []; figs.forEach(([tag, fig]) => { const a = app.renderFig(JSON.parse(JSON.stringify(fig))), b = old.renderFig(JSON.parse(JSON.stringify(fig)));
    if (a !== b || app.figAlt(fig) !== old.figAlt(fig)) bad.push(tag + " " + JSON.stringify(fig).slice(0, 80)); });
  ok(figs.length >= 60 && !bad.length && skipped === 3, `every one of the ${figs.length} grid figures outside Units 11, 15 and 16 (every kind: lines, parabolas, points, circles, exponential and log curves; Year 9, the ability test, s2, s3, s4 and Year 10), except the ${skipped} polynomial curves of PR 7a that main cannot draw yet, is drawn byte for byte as main draws it, with its alt text` + (bad.length ? " — " + bad.slice(0, 3).join(" | ") : "")); }

// ---- deliberate faults: each must make a check fail
const mutate = (from, to) => { if (CODE.split(from).length !== 2) return null; return load(CODE.replace(from, to)); };
const caughtHyp = (from, to, q) => { const m = mutate(from, to); if (!m) return false; try { const r = read(q.fig, m); return r.hyp.length !== 1 || hypProblems(q, r).length > 0 || !(near(r, 1, 3) || q === Q32); } catch (e) { return true; } };
const caughtReg = (from, to, q) => { const m = mutate(from, to); if (!m) return false; try { return regionProblems(q, read(q.fig, m)).length > 0; } catch (e) { return true; } };
ok(caughtHyp("const F=x=>A/(x-Hh)+Kk,", "const F=x=>A/(x-Hh+1)+Kk,", Q9), "deliberate fault: a hyperbola moved by one unit is caught");
ok(caughtHyp("[-1,1].forEach(s=>{const top", "[1].forEach(s=>{const top", Q9), "deliberate fault: a missing branch is caught");
ok(caughtHyp("const x=Hh+(near-Hh)*Math.pow(r,i/m);return gp(X(x),Y(F(x)));", "const x=Hh+(near-Hh)*Math.pow(r,i/m);return gp(X(x),Y(F(x)+0.2));", Q32), "deliberate fault: a hyperbola drawn 0.2 units too high is caught");
ok(caughtReg("(S.side==='above'?1:-1)", "(S.side==='above'?-1:1)", Q20) && caughtReg("(S.side==='above'?1:-1)", "(S.side==='above'?-1:1)", Q27), "deliberate fault: \"above\" and \"below\" swapped is caught (questions 20 and 27)");
ok(caughtReg("let pg=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]];", "let pg=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]];pg=pg.map(p=>[p[0]*0.9,p[1]*0.9]);", Q27), "deliberate fault: a region that is not clipped to the window edge is caught");
ok(caughtReg("if((a>0&&b<0)||(a<0&&b>0)){const t=a/(a-b);o.push([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t]);}", "", Q27), "deliberate fault: a region with no cut at the line is caught");
done();
