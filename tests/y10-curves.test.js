// Year 10 PR 4 ("y10-exp-log"): the exponential and logarithmic curves of the grid figure (`curves: [{fn: "exp", a, k}]` is y = k·a^x and
// `{fn: "log", a, h}` is y = log_a(x − h), both with a > 1, drawn without a label). Checks on the drawn SVG of the 4 graph questions
// (numbers 17, 26, 51 and 59 as the draft gave them, read from tests/sympy_y10_bank.py):
//   - one curve element (data-curve), no label on it, the figure is a numbered "Use the graph" grid; its alt text names the kind of curve;
//   - every point of the drawn polyline is on the curve of the figure's own data (within 0.03 of a unit) and inside the grid window;
//   - the curve rises from left to right, and where it leaves the window it ends on the window's edge (clipped at the exact value);
//   - the points the question reads (1, 3), (0, 3) and (1, 6), (2, 1) and (4, 0) are on the drawn line (within 0.03 of a unit);
//   - bad input draws no curve and no error (a = 1, a < 1, k <= 0, a window the curve is not in);
//   - the parabola and line figures are drawn byte for byte as main draws them (every grid figure of Year 9, the ability test, s2, s3, s4 and Year 10);
//   - deliberate faults (a changed base, a shifted curve, no clipping) are each caught by the checks.
// Usage: node y10-curves.test.js [index.html]
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/K\.fn==='exp'/.test(CODE) || !fs.existsSync(path.join(ROOT, "content", "y10.js"))) { ok(true, "this index.html has no exponential or log curve yet (main before y10-exp-log): nothing to check"); done(); }
const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,registerCourseContent,Y9_CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
}
const app = load(CODE);
const loadContent = name => { let g = null; new Function("registerCourseContent", fs.readFileSync(path.join(ROOT, "content", name + ".js"), "utf8"))(x => { g = x; }); return g; };
const Y10 = loadContent("y10");
const py = fs.readFileSync(path.join(__dirname, "sympy_y10_bank.py"), "utf8");
const NEW66 = py.match(/BANK_JSONL = r'''\n([\s\S]*?)'''/)[1].trim().split("\n").map(l => JSON.parse(l)).slice(234, 300);   // the 66 questions of PR 4 (PR 5 adds 99 more after them)
const ALLQ = Y10.units.flatMap(u => u.questionPool), byNo = n => ALLQ.find(q => q.q === NEW66[n - 1].q);

// ---- read the drawn curve back from the SVG: the figure's window and scale (data-grid), the axes (origin), the polyline of the curve (data-curve)
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => m[0]);
function read(fig, appx = app) {
  const html = appx.renderFig(JSON.parse(JSON.stringify(fig))), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const g = (html.match(/data-grid="([^"]+)"/) || [, ""])[1].split(" ").map(Number), [x0, x1, y0, y1, u] = g;
  const ax = tags(svg, "line").filter(t => /class="fax"/.test(t)).map(attrs), ox = ax.find(a => a.x1 === a.x2), oy = ax.find(a => a.y1 === a.y2);
  const cv = tags(svg, "path").filter(t => /data-curve=/.test(t)), d = cv.length ? attrs(cv[0]).d : "";
  const pts = d ? d.replace(/^M/, "").split(/\s*L/).map(p => p.trim().split(/\s+/).map(Number)) : [];
  const to = ([px, py]) => [(px - num(ox.x1)) / u, (num(oy.y1) - py) / u];
  return { html, svg, win: { x0, x1, y0, y1 }, u, n: cv.length, curve: cv[0] ? attrs(cv[0])["data-curve"] : null, label: /data-crv=/.test(svg), pts: pts.map(to), alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1] + (svg.match(/<title[^>]*>([^<]*)/) || [, ""])[1] };
}
const F_ = c => c.fn === "exp" ? x => (c.k == null ? 1 : c.k) * Math.pow(c.a, x) : x => Math.log(x - (c.h || 0)) / Math.log(c.a);   // y of the curve at x (exp), or at x for the log: see yOf below
const onCurve = (c, [x, y]) => c.fn === "exp" ? Math.abs(y - (c.k == null ? 1 : c.k) * Math.pow(c.a, x)) < 0.03 : Math.abs(x - ((c.h || 0) + Math.pow(c.a, y))) < 0.03;
const problems = (n, r, c) => { const pr = [], w = r.win, e = 0.03;
  if (r.n !== 1) pr.push(`no ${n}: ${r.n} curve elements`); if (r.label) pr.push(`no ${n}: a label on the curve`);
  if (r.pts.length < 50) pr.push(`no ${n}: only ${r.pts.length} points`);
  if (r.pts.some(p => !onCurve(c, p))) pr.push(`no ${n}: a point is not on the curve`);
  if (r.pts.some(([x, y]) => x < w.x0 - e || x > w.x1 + e || y < w.y0 - e || y > w.y1 + e)) pr.push(`no ${n}: a point is outside the window`);
  if (r.pts.some((p, i) => i && (p[0] < r.pts[i - 1][0] - 1e-6 || p[1] < r.pts[i - 1][1] - 1e-6))) pr.push(`no ${n}: the curve does not rise from left to right`);
  const a = r.pts[0] || [0, 0], b = r.pts[r.pts.length - 1] || [0, 0], edge = ([x, y]) => Math.abs(x - w.x0) < e || Math.abs(x - w.x1) < e || Math.abs(y - w.y0) < e || Math.abs(y - w.y1) < e;
  if (!edge(a) || !edge(b)) pr.push(`no ${n}: an end is not on the window's edge (not clipped exactly)`);
  if (!/exponential|logarithmic/.test(r.alt)) pr.push(`no ${n}: the alt text does not name the curve`);
  return pr; };
const near = (r, x, y) => { const q = r.pts.reduce((m, p) => Math.hypot(p[0] - x, p[1] - y) < Math.hypot(m[0] - x, m[1] - y) ? p : m, [1e9, 1e9]); return Math.hypot(q[0] - x, q[1] - y) < 0.03 + 0.5 / r.u; };

// ---- the 4 graph questions
const G = [[17, "exp", { fn: "exp", a: 3 }, [[1, 3], [2, 9], [0, 1]]], [26, "exp", { fn: "exp", a: 2, k: 3 }, [[0, 3], [1, 6]]], [51, "log", { fn: "log", a: 2, h: 0 }, [[1, 0], [2, 1], [4, 2]]], [59, "log", { fn: "log", a: 2, h: 3 }, [[4, 0], [5, 1], [7, 2]]]];
G.forEach(([n, kind, c, through]) => { const q = byNo(n), r = read(q.fig);
  ok(q && JSON.stringify(q.fig.curves) === JSON.stringify([c]) && q.fig.t === "grid" && q.fig.read === true && /Use the graph/.test(q.q) && r.curve && r.curve.startsWith(kind + " "), `question ${n}: the figure data is ${JSON.stringify(c)}, a read grid, the question says "Use the graph", the drawn curve is ${r.curve}`);
  const pr = problems(n, r, c); ok(!pr.length, `question ${n}: one unlabelled curve of ${r.pts.length} points, every point on the curve, inside the window, rising, clipped on the window's edge, alt text names the curve` + (pr.length ? " — " + pr.join("; ") : ""));
  ok(through.every(([x, y]) => near(r, x, y)), `question ${n}: the curve passes through ${through.map(p => "(" + p + ")").join(", ")}`);
  ok(r.svg.length > 500 && !/NaN|Infinity|undefined/.test(r.html), `question ${n}: the SVG has no NaN, Infinity or undefined`); });
ok(G.map(g => read(byNo(g[0]).fig).alt).every(a => !/[=(]\s*\d/.test(a.replace(/Coordinate grid.*?same scale on both axes/, ""))), "the alt texts give no value of the answer (only the grid window is numbered)");

ok(G.every(g => { const f = read(byNo(g[0]).fig); return f.u === 30 && /data-grid="-?[0-9.]+ -?[0-9.]+ -?[0-9.]+ -?[0-9.]+ 30 /.test(f.html); }), "the 4 graphs (17, 26, 51, 59) each have 30 px per unit in data-grid");

// ---- bad input draws no curve and no error
const base = byNo(17).fig, tryFig = c => { try { return read({ ...base, curves: [c] }); } catch (e) { return { err: e }; } };
[{ fn: "exp", a: 1 }, { fn: "exp", a: 0.5 }, { fn: "exp", a: 3, k: 0 }, { fn: "exp", a: 3, k: -2 }, { fn: "log", a: 1 }, { fn: "log", a: 0.5 }, { fn: "exp" }, { fn: "log", a: 2, h: 50 }].forEach(c => {
  const r = tryFig(c); ok(!r.err && r.n === 0 && r.svg.length > 300, `bad input ${JSON.stringify(c)}: no curve drawn, no error, the grid is still drawn`); });
{ const r = read({ ...base, curves: [{ fn: "exp", a: 3 }, { eq: "y=x^2-2x-3" }] }); ok(r.n === 2 && /data-curve="exp 3 1 0"/.test(r.html) && /data-curve="1 -2 -3"/.test(r.html), "an exponential curve and a parabola in one figure: both are drawn"); }

// ---- the parabola and line grid figures are drawn byte for byte as main draws them
let MAIN = null; try { MAIN = execSync("git show main:index.html", { cwd: ROOT, maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString(); } catch (e) { MAIN = null; }
if (!MAIN) ok(true, "no main branch to compare with here: the same-as-main check is skipped"); else {
  const old = load(script(MAIN)), figs = [];
  const take = (qs, tag) => qs.forEach(q => { if (q.fig && q.fig.t === "grid" && !(q.fig.curves || []).some(c => c.fn)) figs.push([tag, q.fig]); });
  app.Y9_CHAPTERS.forEach(c => { take(c.questionPool, "y9"); c.concepts && c.concepts.forEach(k => k.fig && take([k], "y9 card")); });
  take(app.ASSESSMENT, "bank");
  for (const f of ["s2", "s3", "s4"]) loadContent(f).units.forEach(u => take(u.questionPool, f));
  take(Y10.units.filter(u => ![11, 15, 16].includes(u.id)).flatMap(u => u.questionPool), "y10");   // not the grid figures of units 11, 15 and 16 (PR 5): main cannot draw them (tests/y10-regions.test.js checks those)
  const bad = []; figs.forEach(([tag, fig]) => { const a = app.renderFig(JSON.parse(JSON.stringify(fig))), b = old.renderFig(JSON.parse(JSON.stringify(fig)));
    if (a !== b || app.figAlt(fig) !== old.figAlt(fig)) bad.push(tag + " " + JSON.stringify(fig).slice(0, 80)); });
  ok(figs.length >= 40 && !bad.length, `every one of the ${figs.length} existing grid figures (lines, parabolas, points, circles; Year 9, the ability test, s2, s3, s4 and the older Year 10 one) is drawn byte for byte as main draws it, with its alt text` + (bad.length ? " — " + bad.slice(0, 3).join("; ") : "")); }

// ---- deliberate faults: each must be caught
const mutate = (from, to) => { if (CODE.split(from).length !== 2) return null; return load(CODE.replace(from, to)); };
const caught = (from, to, n) => { const m = mutate(from, to); if (!m) return false; const c = G.find(g => g[0] === n)[2]; let pr; try { pr = problems(n, read(byNo(n).fig, m), c); } catch (e) { return true; } return pr.length > 0; };
ok(caught("pts.push([x,Kk*Math.pow(A,x)])", "pts.push([x,Kk*Math.pow(A,x+1)])", 17), "deliberate fault: an exponential curve shifted by one unit is caught");
ok(caught("pts.push([Hh+Math.pow(A,y),y])", "pts.push([Math.pow(A,y),y])", 59), "deliberate fault: a log curve that ignores h is caught");
ok(caught("const lo=Math.max(x0,y0>0?Math.log(y0/Kk)/lg:-Infinity),hi=Math.min(x1,y1>0?Math.log(y1/Kk)/lg:Infinity)", "const lo=x0,hi=x1", 26), "deliberate fault: an exponential curve not clipped at the top of the window (question 26; the curve of 17 ends exactly at the top corner) is caught");
ok(caught("pts.push([x,Kk*Math.pow(A,x)])", "pts.push([x,Math.pow(A,x)])", 26), "deliberate fault: the factor k left out of y = k·a^x is caught");
ok(caught("class=\"fs\" data-curve=\"${K.fn}", "class=\"fs\" data-crv=\"c0\" data-curve=\"${K.fn}", 51), "deliberate fault: a label tag on a curve that must be unlabelled is caught");
done();
