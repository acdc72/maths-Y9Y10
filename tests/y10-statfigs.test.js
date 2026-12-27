// Year 10 PR 6 (y10-statistics): the 11 figures of Unit 18, read back from the drawn SVG of the real drawing code of index.html (renderFig, figAlt).
//   - box plots (questions 4, 5, 13 and 26): the number axis is in scale; the minimum, Q1, median, Q3, maximum and every outlier are each at the right place on it
//     (within 0.06 units); one box per plot; question 13 has the names Class A and Class B, each above its own box
//   - scatter plots (9 and 23): one dot per point, each on its grid crossing; no line joins the points; 9 has no line of best fit; 23 has exactly one,
//     through (0, 40), (4, 60) and (10, 90)
//   - the dot plot (16) and the line graph (21): each value on its tick or grid crossing
//   - all 11 SVG figures: at most 312 units wide, every mark inside the viewBox, no NaN, text at least 14 units, an alt text that never says median, quartile, range or an equation
//   - bad input: a box without 5 values, a scatter without points, step 0: nothing drawn and no error
//   - every figure outside Unit 18 (Year 9, the ability test, s2, s3, s4, oc and the other Year 10 units, questions and cards) is drawn as on main (figure and alt text)
//   - deliberate faults: Q1 moved one step, the median left out, the points joined, the line of best fit moved, a mark outside the viewBox: each is caught
// Usage: node y10-statfigs.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figBox/.test(CODE) || !fs.existsSync(path.join(ROOT, "content", "y10.js"))) { ok(true, "this index.html has no box plot or scatter plot yet (main before y10-statistics): nothing to check"); done(); }
const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,Y9_CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
}
const app = load(CODE);
const loadContent = name => { let g = null; new Function("registerCourseContent", "registerMockBank", fs.readFileSync(path.join(ROOT, "content", name + ".js"), "utf8"))(x => { g = x; }, x => { g = { units: [{ id: 0, questionPool: x.questions }] }; }); return g; };
const Y10 = loadContent("y10"), U18 = Y10.units.find(u => u.id === 18);
if (!U18) { ok(true, "no Unit 18 in this Year 10 content: nothing to check"); done(); }
const Q = s => U18.questionPool.find(q => q.q.startsWith(s));
const QB = { 4: Q("The box plot shows the ages"), 5: Q("The box plot shows the marks"), 13: Q("The box plots show"), 26: Q("The box plot shows the masses") };
const QS = { 9: Q("The scatter plot shows the temperature"), 23: Q("The scatter plot shows the hours of study") };
const QO = { 11: Q("The stem-and-leaf plot"), 12: Q("The table shows the number of goals"), 17: Q("The table shows the ratings"), 16: Q("The dot plot shows"), 21: Q("The graph shows the sales") };
const ALL = { ...QB, ...QS, ...QO };
ok(Object.values(ALL).every(q => q && q.fig) && Object.keys(ALL).length === 11, "the 11 questions of Unit 18 with a figure are found (box 4, 5, 13, 26; scatter 9, 23; stem-and-leaf 11; tables 12, 17; dot plot 16; line 21)");

// ---- read the drawn SVG back
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => attrs(m[0]));
const textsOf = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => ({ ...attrs(m[1]), t: m[2] }));
function read(fig, appx = app) {
  const html = appx.renderFig(JSON.parse(JSON.stringify(fig))), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const vb = ((svg.match(/viewBox="([^"]+)"/) || [, ""])[1]).split(" ").map(Number);
  return { html, svg, vb, lines: tags(svg, "line"), circles: tags(svg, "circle"), polys: tags(svg, "polygon"), polylines: tags(svg, "polyline"), paths: tags(svg, "path"), texts: textsOf(svg),
    alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1] };
}
const near = (a, b, e = 0.06) => Math.abs(a - b) <= e;

// ---- box plots: the axis scale from the ticks (data-tv), then every value read back as a data value
function boxProblems(fig, r) {
  const pr = [], ticks = r.lines.filter(l => l["data-tv"] != null).map(l => [+l["data-tv"], num(l.x1)]);
  if (ticks.length !== Math.round((fig.to - fig.from) / fig.step) + 1) pr.push(`${ticks.length} ticks`);
  const sc = (ticks[ticks.length - 1][1] - ticks[0][1]) / (ticks[ticks.length - 1][0] - ticks[0][0]), x0 = ticks[0][1] - sc * ticks[0][0];
  if (!(sc > 0) || ticks.some(([v, x]) => Math.abs(x0 + sc * v - x) > 0.06 * sc)) pr.push("the number axis is not in scale");
  const val = x => (x - x0) / sc, chk = (name, got, want) => { if (!(near(val(got), want))) pr.push(`${name}: ${val(got).toFixed(2)}, want ${want}`); };
  if (r.polys.length !== fig.plots.length) pr.push(`${r.polys.length} boxes for ${fig.plots.length} plots`);
  fig.plots.forEach((p, i) => {
    const bx = r.polys.find(b => b["data-box"] == i), at = k => r.lines.find(l => l["data-box"] == i && l[k] != null);
    if (!bx) { pr.push(`plot ${i}: no box`); return; }
    const xs = bx.points.split(" ").map(s => num(s.split(",")[0])); chk(`plot ${i} Q1`, Math.min(...xs), p.v[1]); chk(`plot ${i} Q3`, Math.max(...xs), p.v[3]);
    const m = at("data-med"), mn = at("data-min"), mx = at("data-max");
    if (!m) pr.push(`plot ${i}: no median line`); else chk(`plot ${i} median`, num(m.x1), p.v[2]);
    if (!mn) pr.push(`plot ${i}: no minimum`); else chk(`plot ${i} minimum`, num(mn.x1), p.v[0]);
    if (!mx) pr.push(`plot ${i}: no maximum`); else chk(`plot ${i} maximum`, num(mx.x1), p.v[4]);
    const wh = r.lines.filter(l => l["data-box"] == i && l["data-min"] == null && l["data-max"] == null && l["data-med"] == null && l.y1 === l.y2);   // the two whiskers: from the end cap to the box
    if (wh.length !== 2) pr.push(`plot ${i}: ${wh.length} whisker lines`);
    else { const ends = wh.map(l => [num(l.x1), num(l.x2)].sort((a, b) => a - b)).sort((a, b) => a[0] - b[0]); chk(`plot ${i} left whisker start`, ends[0][0], p.v[0]); chk(`plot ${i} left whisker end`, ends[0][1], p.v[1]); chk(`plot ${i} right whisker start`, ends[1][0], p.v[3]); chk(`plot ${i} right whisker end`, ends[1][1], p.v[4]); }
  });
  const outs = r.circles.filter(c => c["data-out"] != null), want = fig.plots.flatMap(p => p.out || []);
  if (outs.length !== want.length) pr.push(`${outs.length} outlier dots for ${want.length}`); else outs.forEach((c, k) => { chk("outlier " + c["data-out"], num(c.cx), +c["data-out"]); if (!want.includes(+c["data-out"])) pr.push("an outlier that is not in the data"); });
  const names = fig.plots.map(p => p.l).filter(Boolean);
  names.forEach(nm => { const i = fig.plots.findIndex(p => p.l === nm), t = r.texts.find(z => z.t === nm), bx = r.polys.find(b => b["data-box"] == i);
    if (!t) { pr.push(`name ${nm} missing`); return; }
    const top = Math.min(...bx.points.split(" ").map(s => num(s.split(",")[1]))), others = r.polys.filter(b => b !== bx).map(b => Math.max(...b.points.split(" ").map(s => num(s.split(",")[1]))));
    if (!(num(t.y) < top && num(t.y) > Math.max(-1e9, ...others.filter(o => o < top)) )) pr.push(`name ${nm} is not above its own box`); });
  return pr;
}
for (const n of [4, 5, 13, 26]) { const q = QB[n], r = read(q.fig), pr = boxProblems(q.fig, r);
  ok(!pr.length, `question ${n}: ${q.fig.plots.length} box plot${q.fig.plots.length > 1 ? "s" : ""}, the axis in scale, every minimum, Q1, median, Q3, maximum${q.fig.plots.some(p => p.out) ? " and outlier" : ""} at its place (within 0.06 units), one box per plot` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }
{ const r = read(QB[13].fig), bx = r.polys.map(b => b["data-box"]), nm = r.texts.filter(t => t["data-role"]);
  ok(bx.join() === "0,1" && nm.map(t => t.t + ":" + t["data-role"]).join() === "Class A:box0,Class B:box1", "question 13: the names Class A and Class B, each with its own box (box0 and box1)"); }
{ const r = read(QB[5].fig); ok(r.circles.filter(c => c["data-out"] === "25").length === 1 && r.circles.length === 1, "question 5: the outlier 25 is one separate dot"); }

// ---- scatter plots
function gridMap(r) { const gx = {}, gy = {}; r.lines.forEach(l => { if (l["data-gx"] != null && l.x1 === l.x2) gx[l["data-gx"]] = num(l.x1); if (l["data-gy"] != null && l.y1 === l.y2) gy[l["data-gy"]] = num(l.y1); }); return { gx, gy }; }
function scatProblems(fig, r) {
  const pr = [], { gx, gy } = gridMap(r), dots = r.circles.filter(c => c.class === "fpt");
  if (dots.length !== fig.pts.length) pr.push(`${dots.length} dots for ${fig.pts.length} points`);
  fig.pts.forEach(([x, y], i) => { const d = dots[i]; if (!d) return; if (gx[x] == null || gy[y] == null || !near(num(d.cx), gx[x]) || !near(num(d.cy), gy[y])) pr.push(`point (${x}, ${y}) is not on its grid crossing`); });
  if (r.polylines.length || r.paths.length || r.lines.some(l => l.class === "fs" && l["data-fit"] == null)) pr.push("a line or path joins the points");
  const fit = r.lines.filter(l => l["data-fit"] != null);
  if (fig.fit) { if (fit.length !== 1) pr.push(`${fit.length} lines of best fit`); else { const l = fit[0], at = (px, py) => Object.entries(gx).find(([, v]) => near(v, px)) && Object.entries(gy).find(([, v]) => near(v, py));
    const ends = [[num(l.x1), num(l.y1)], [num(l.x2), num(l.y2)]].map(([px, py]) => [+(Object.entries(gx).find(([, v]) => near(v, px)) || [NaN])[0], +(Object.entries(gy).find(([, v]) => near(v, py)) || [NaN])[0]]);
    if (JSON.stringify(ends) !== JSON.stringify(fig.fit)) pr.push("the line ends at " + JSON.stringify(ends)); } }
  else if (fit.length) pr.push("a line of best fit that is not in the data");
  return pr;
}
for (const n of [9, 23]) { const q = QS[n], r = read(q.fig), pr = scat_(q, r); function scat_(q_, r_) { return scatProblems(q_.fig, r_); }
  ok(!pr.length, `question ${n}: one dot per point (${q.fig.pts.length}), each on its grid crossing, no line joins the points, ${n === 9 ? "no line of best fit" : "exactly one line of best fit between the two given ends"}` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }
{ const q = QS[23], r = read(q.fig), { gx, gy } = gridMap(r), l = r.lines.find(z => z["data-fit"] != null);
  const X = x => gx[x], Y = y => gy[y], yAt = x => num(l.y1) + (num(l.y2) - num(l.y1)) * (X(x) - num(l.x1)) / (num(l.x2) - num(l.x1));
  ok([[0, 40], [4, 60], [10, 90]].every(([x, y]) => near(yAt(x), Y(y), 0.1)), "question 23: the line of best fit passes through (0, 40), (4, 60) and (10, 90)"); }

// ---- the dot plot and the line graph: each value on its tick or grid crossing
{ const q = QO[16], r = read(q.fig), tick = {}; r.lines.forEach(l => { if (l["data-tv"] != null) tick[l["data-tv"]] = num(l.x1); });
  const dots = r.circles.filter(c => c["data-v"] != null), want = Object.entries(q.fig.counts), pr = [];
  if (dots.length !== want.reduce((s, [, c]) => s + c, 0)) pr.push(dots.length + " dots");
  dots.forEach(d => { if (tick[d["data-v"]] == null || !near(num(d.cx), tick[d["data-v"]])) pr.push("a dot off its tick (" + d["data-v"] + ")"); });
  want.forEach(([v, c]) => { if (dots.filter(d => d["data-v"] === v).length !== c) pr.push("value " + v + " has the wrong count"); });
  ok(!pr.length && Object.keys(tick).length === 8, "question 16: the dot plot has 18 dots, each exactly above its tick, the right number above each value" + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }
{ const q = QO[21], r = read(q.fig), { gx, gy } = gridMap(r), dots = r.circles.filter(c => c.class === "fpt"), pts = q.fig.series[0].pts, pr = [];
  if (dots.length !== pts.length) pr.push(dots.length + " dots");
  pts.forEach(([x, y], i) => { const d = dots[i]; if (d && (gx[x] == null || gy[y] == null || !near(num(d.cx), gx[x]) || !near(num(d.cy), gy[y]))) pr.push(`point (${x}, ${y}) off its crossing`); });
  const seg = r.lines.filter(l => l.class === "fs" && l["data-ser"] != null); if (seg.length !== pts.length - 1) pr.push(seg.length + " segments");
  ok(!pr.length, "question 21: the line graph has 8 points, each on its grid crossing, joined by 7 segments" + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }

// ---- all 11 figures: size, marks inside the viewBox, no NaN, text size, the alt text
function genProblems(fig, r) {
  const pr = [], [vx, vy, vw, vh] = r.vb; if (!r.svg) return ["no svg"];
  if (/NaN|undefined|Infinity/.test(r.html)) pr.push("NaN or undefined in the drawing");
  if (!(vw <= 312)) pr.push("the figure is " + vw + " units wide");
  const inside = (x, y, what) => { if (!(x >= vx - 0.01 && x <= vx + vw + 0.01 && y >= vy - 0.01 && y <= vy + vh + 0.01)) pr.push(what + " outside the viewBox"); };
  r.lines.forEach(l => { inside(num(l.x1), num(l.y1), "a line end"); inside(num(l.x2), num(l.y2), "a line end"); });
  r.circles.forEach(c => { const rad = num(c.r); inside(num(c.cx) - rad, num(c.cy) - rad, "a dot"); inside(num(c.cx) + rad, num(c.cy) + rad, "a dot"); });
  r.polys.forEach(p => p.points.split(" ").forEach(s => inside(num(s.split(",")[0]), num(s.split(",")[1]), "a polygon corner")));
  r.texts.forEach(t => { const fs = num((t.style.match(/font-size:([\d.]+)px/) || [, 0])[1]); if (fs < 14) pr.push(`text "${t.t}" is ${fs} units`);
    const w = t.t.length * fs * 0.62, x = num(t.x), a = t["text-anchor"], l = a === "middle" ? x - w / 2 : a === "end" ? x - w : x, rr = l + w; inside(l, num(t.y), `text "${t.t}"`); inside(rr, num(t.y), `text "${t.t}"`); });
  if (/median|quartile|range|equation|=/i.test(r.alt)) pr.push("the alt text says median, quartile, range, an equation or '=': " + r.alt.slice(0, 80));
  return pr;
}
for (const [n, q] of Object.entries(ALL)) { const svgFig = !["stemleaf", "freqtable"].includes(q.fig.t); if (!svgFig) continue; const r = read(q.fig), pr = genProblems(q.fig, r), alt = app.figAlt(q.fig);
  ok(!pr.length && !/median|quartile|range|equation/i.test(alt), `question ${n} (${q.fig.t}): at most 312 units wide, every mark inside the viewBox, no NaN, text at least 14 units, an alt text without median, quartile, range or an equation` + (pr.length ? " — " + pr.slice(0, 3).join("; ") : "")); }
ok(Object.values(QB).every(q => /Box plot/.test(app.figAlt(q.fig))) && /Scatter plot\./.test(app.figAlt(QS[9].fig)) && /A straight line of best fit goes from \(0, 40\) to \(10, 90\)/.test(app.figAlt(QS[23].fig)) && !/best fit/.test(app.figAlt(QS[9].fig)),
  "the alt texts: \"Box plot\" for each box plot, \"Scatter plot\" for each scatter plot, the two ends of the line of best fit given for question 23 only");

// ---- bad input: nothing drawn and no error
const tryFig = f => { try { return { html: app.renderFig(JSON.parse(JSON.stringify(f))), alt: app.figAlt(JSON.parse(JSON.stringify(f))) }; } catch (e) { return { err: e }; } };
const bb = QB[4].fig, ss = QS[9].fig;
[["a box with 4 values", { ...bb, plots: [{ v: [10, 20, 35, 50] }] }], ["a box with 6 values", { ...bb, plots: [{ v: [10, 20, 35, 50, 60, 75] }] }], ["a box with no plots", { ...bb, plots: [] }], ["a box with step 0", { ...bb, step: 0 }], ["a box with to below from", { ...bb, to: -5 }], ["a box with a value that is not a number", { ...bb, plots: [{ v: [10, 20, "x", 50, 75] }] }],
 ["a scatter without points", { ...ss, pts: undefined }], ["a scatter with step 0", { ...ss, x: { ...ss.x, step: 0 } }], ["a scatter without axes", { t: "scatter", need: "R", pts: [[1, 1]] }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && r.html === "", `bad input, ${nm}: nothing drawn and no error`); });

// ---- every figure outside Unit 18 is drawn as main draws it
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
  Y10.units.filter(u => u.id !== 18).forEach(u => { take(u.questionPool, "y10"); take(u.concepts || [], "y10 card"); });
  const bad = []; figs.forEach(([tag, fig]) => { const a = app.renderFig(JSON.parse(JSON.stringify(fig))), b = old.renderFig(JSON.parse(JSON.stringify(fig)));
    if (spaceless(fig, a) !== spaceless(fig, b) || spaceless(fig, app.figAlt(fig)) !== spaceless(fig, old.figAlt(fig))) bad.push(tag + " " + JSON.stringify(fig).slice(0, 80)); });
  ok(figs.length >= 500 && !bad.length && skipped === 14, `every one of the ${figs.length} figures outside Unit 18 (Year 9, the ability test, s2, s3, s4, oc and Year 10; questions and cards; every figure kind), except the ${skipped} Summary card figures (y10-summary-cards) that main cannot draw yet, is drawn byte for byte as main draws it, with its alt text` + (bad.length ? " — " + bad.slice(0, 3).join("; ") : "")); }

// ---- deliberate faults: each must make a check fail
const mutate = (from, to) => { if (CODE.split(from).length !== 2) return null; return load(CODE.replace(from, to)); };
const caughtBox = (from, to, q) => { const m = mutate(from, to); if (!m) return false; try { return boxProblems(q.fig, read(q.fig, m)).length > 0; } catch (e) { return true; } };
const caughtScat = (from, to, q) => { const m = mutate(from, to); if (!m) return false; try { return scatProblems(q.fig, read(q.fig, m)).length > 0; } catch (e) { return true; } };
ok(caughtBox("[a,q1,m,q3,b]=p.v.map(X)", "[a,q1,m,q3,b]=p.v.map(X).map((z,k)=>k===1?z-st*sp/st:z)", QB[4]) || caughtBox("[a,q1,m,q3,b]=p.v.map(X)", "[a,q1,m,q3,b]=p.v.map(X).map((z,k)=>k===1?z-sp:z)", QB[4]), "deliberate fault: Q1 moved one step is caught");
ok(caughtBox("C.line(gp(m,y-B),gp(m,y+B),'fs',d+` data-med=\"${p.v[2]}\"`);", "", QB[4]), "deliberate fault: the median line left out is caught");
ok(caughtBox("(p.out||[]).forEach(o=>C.circle(gp(X(o),y),4,'fpt',` data-out=\"${o}\"`));", "(p.out||[]).forEach(o=>C.circle(gp(X(o)+sp,y),4,'fpt',` data-out=\"${o}\"`));", QB[5]), "deliberate fault: an outlier dot moved one step is caught");
ok(caughtBox("sp=Math.min(26,260/n),X=v=>(v-f.from)/st*sp,", "sp=Math.min(26,260/n),X=v=>(v-f.from)/st*sp*1.1,", QB[13]), "deliberate fault: the boxes drawn on a different scale from the axis are caught");
ok(caughtScat("if(sc&&f.fit)C.line(", "if(sc&&f.fit)C.line(gp(0,0),gp(1,1),'fs');C.line(", QS[23]) || caughtScat("if(!sc)ser.forEach(", "ser.forEach(", QS[9]), "deliberate fault: the points of a scatter plot joined by lines is caught");
ok(caughtScat("gp(X(f.fit[1][0]),Y(f.fit[1][1])),'fs',' data-fit=\"1\"'", "gp(X(f.fit[1][0]),Y(f.fit[1][1]-10)),'fs',' data-fit=\"1\"'", QS[23]), "deliberate fault: a line of best fit moved is caught");
done();
