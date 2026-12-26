// Stage 3 Summary cards (s3-summary-cards): the 60 cards of tests/s3-cards.jsonl (59 improved, 1 new), read back from the real app code of index.html (buildSummary, renderFig) with content/s3.js loaded.
//   - the 60 cards of content/s3.js equal the file (icon, title, summary, detail, figs); the "isNew" card is the last of unit 24; the other 30 cards equal main; 90 cards, 24 units; the 528 questions and their IDs equal main
//   - counts: 51 cards with a diagram (63 figures; 60 need "H", 3 need "R"), 20 step boxes, no video link
//   - every <!--figN--> has its figure and every figure its place; buildSummary leaves no "<!--fig" in the page
//   - diagram = example: numbers and labels are read back from the drawn SVG or table and compared with the worked example, step box or caption of the same card
//   - all figures: at most 312 units wide (one known exception, below), everything inside the viewBox, no NaN, no label on another, alt text (tables: a caption or headings)
//   - step boxes (3 to 6 steps, words and maths, no line over 31 characters); no example is a question of a bank
//   - bad input for cmp, nest, tank and prism: nothing drawn, no error; deliberate faults
// A page without figCmp (main before this PR) passes with "nothing to check".
// Usage: node s3-cards.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figCmp/.test(CODE) || !fs.existsSync(path.join(__dirname, "s3-cards.jsonl"))) { ok(true, "this index.html has no comparison bar figure yet (main before s3-summary-cards): nothing to check"); done(); }

const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code, content) {
  const els = {}, document = { getElementById: id => els[id] || (els[id] = mk(id)), querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,buildSummary,registerCourseContent,courseById,useCourse,get CHAPTERS(){return CHAPTERS},Y9:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
  app.els = els;
  new Function("registerCourseContent", content)(app.registerCourseContent); app.useCourse(app.courseById("s3")); app.units = app.CHAPTERS;
  return app;
}
const app = load(CODE, fs.readFileSync(path.join(ROOT, "content", "s3.js"), "utf8"));
const clone = o => JSON.parse(JSON.stringify(o));
const j = o => JSON.stringify(o);
// thousands are written with a narrow no-break space; text is compared with plain spaces
const norm = s => String(s).replace(/&nbsp;|[\u00a0\u202f]/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
const DATA = fs.readFileSync(path.join(__dirname, "s3-cards.jsonl"), "utf8").trim().split("\n").map(l => JSON.parse(l));
const cardsOf = A => A.units.flatMap(u => u.concepts.map((k, i) => ({ u: u.id, i, c: k })));
const ALL = cardsOf(app);
const find = (u, title) => ALL.find(x => x.u === u && x.c.title === title);
const gitShow = rel => { for (const ref of ["origin/main", "main"]) { try { return execSync(`git show ${ref}:${rel}`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {} } return null; };

// ---- the 60 cards equal the file; the new card is the last of unit 24; the other 30 equal main; the questions equal main
ok(DATA.length === 60 && DATA.filter(d => d.isNew).length === 1, "tests/s3-cards.jsonl: 60 cards, 1 of them new");
{ const bad = []; DATA.forEach(d => { const x = find(d.unit, d.title); if (!x) return bad.push("missing: " + d.title);
    const want = { icon: d.icon, title: d.title, summary: d.summary, detail: d.detail }; if (d.figs) want.figs = d.figs;
    if (j(x.c) !== j(want)) bad.push("differs: " + d.title); });
  ok(!bad.length, "the 60 cards in content/s3.js equal tests/s3-cards.jsonl (icon, title, summary, detail, figs)" + (bad.length ? " — " + bad.slice(0, 4).join("; ") : "")); }
{ const last = app.units[23].concepts.slice(-1)[0].title;
  ok(last === "The chance that something does not happen" && j(DATA.filter(d => d.isNew).map(d => [d.unit, d.title])) === j([[24, last]]), "the new card is the last card of unit 24: " + last); }
const mainHtml = gitShow("index.html"), mainS3 = gitShow("content/s3.js");
const MAIN = mainHtml && mainS3 ? load(script(mainHtml), mainS3) : null, MAINC = MAIN ? cardsOf(MAIN) : [];
ok(!!MAIN, "main's index.html and content/s3.js can be read with git");
{ const inFile = new Set(DATA.map(d => d.unit + "|" + d.title)), rest = ALL.filter(x => !inFile.has(x.u + "|" + x.c.title)), bad = rest.filter(x => { const m = MAINC.find(y => y.u === x.u && y.c.title === x.c.title); return !m || j(m.c) !== j(x.c); });
  ok(ALL.length === 90 && app.units.length === 24 && rest.length === 30 && !bad.length, `${ALL.length} cards in ${app.units.length} units; the other ${rest.length} cards equal main` + (bad.length ? " — differ: " + bad.map(x => x.c.title).join("; ") : "")); }
{ const q = A => A.units.map(u => u.questionPool.map(x => ({ ...x }))), ids = A => A.units.flatMap(u => u.questionPool.map(x => x.id));
  ok(!!MAIN && ids(app).length === 528 && j(ids(app)) === j(ids(MAIN)) && j(q(app)) === j(q(MAIN)), "the " + ids(app).length + " questions and their IDs equal main"); }

// ---- counts and places
const CH = DATA.map(d => find(d.unit, d.title));
const FIGS = CH.flatMap(x => (x.c.figs || []).map((f, i) => ({ x, i, fig: f, key: norm(x.c.title) + "|" + i })));
const withFigs = CH.filter(x => x.c.figs), withSteps = CH.filter(x => /class="stepbox"/.test(x.c.detail));
ok(withFigs.length === 51 && FIGS.length === 63 && withSteps.length === 20 && ALL.filter(x => x.c.figs).length === 51 && !ALL.some(x => /class="vid"|<iframe|youtube/i.test(x.c.detail)), `counts: ${withFigs.length} cards with a diagram (${FIGS.length} figures); ${withSteps.length} step boxes; no video link`);
{ const n = {}; FIGS.forEach(f => n[f.fig.t] = (n[f.fig.t] || 0) + 1);
  const want = { polygon: 10, numberline: 7, fraction: 6, angpoint: 6, grid: 5, freqtable: 4, squares: 4, bar: 2, rectilinear: 2, nest: 2, quad: 2, prism: 2, cmp: 1, area: 1, tri: 1, net: 1, cubes: 1, solid: 1, tank: 1, column: 1, picture: 1, line: 1, timeline: 1 };
  ok(Object.keys(n).length === Object.keys(want).length && Object.entries(want).every(([t, k]) => n[t] === k), "figures by type: " + Object.entries(n).map(([t, k]) => k + " " + t).join(", ")); }
{ const R_ = ["Shapes with missing sides|1", "Angles at a point|1", "Timetables|0"];
  const r = FIGS.filter(f => f.fig.need === "R").map(f => f.key), h = FIGS.filter(f => f.fig.need === "H");
  ok(h.length === 60 && j(r.slice().sort()) === j(R_.slice().sort()), `${h.length} figures have need "H"; ${r.length} have need "R" (the example cannot be read without them): ${r.join(", ")}`); }
const pageOf = c => { app.buildSummary({ concepts: [c], formulas: [] }); return app.els.tabSummary.innerHTML; };
{ const bad = []; withFigs.forEach(x => { const c = x.c, ph = [...c.detail.matchAll(/<!--fig(\d+)-->/g)].map(m => +m[1]);
    if (ph.join() !== c.figs.map((_, i) => i).join()) bad.push(c.title + ": places " + ph);
    const html = pageOf(c); if (/<!--fig/.test(html)) bad.push(c.title + ": <!--fig left in the page");
    let last = -1; c.figs.forEach((f, i) => { const at = html.indexOf(app.renderFig(clone(f))); if (at < 0 || at <= last) bad.push(`${c.title}: figure ${i} is not drawn in its place`); last = at; }); });
  ok(!bad.length, "every <!--figN--> has its figure and every figure its place, in order; buildSummary leaves no <!--fig in the page" + (bad.length ? " — " + bad.slice(0, 4).join("; ") : "")); }

// ---- read the drawn SVG or table back
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => attrs(m[0]));
const textsOf = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => ({ ...attrs(m[1]), t: m[2] }));
function read(fig) {
  const html = app.renderFig(clone(fig)), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const vb = ((svg.match(/viewBox="([^"]+)"/) || [, ""])[1]).split(" ").map(Number);
  return { html, svg, vb, lines: tags(svg, "line"), circles: tags(svg, "circle"), polys: tags(svg, "polygon"), paths: tags(svg, "path"), texts: textsOf(svg), alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1],
    rows: [...html.matchAll(/<tr>([\s\S]*?)<\/tr>/g)].map(m => [...m[1].matchAll(/<t[hd](?:\s[^>]*)?>([^<]*)<\/t[hd]>/g)].map(c => c[1].trim())), caption: (html.match(/<figcaption>([^<]*)</) || html.match(/<caption>([^<]*)</) || [, ""])[1] };
}
const R = FIGS.map(f => ({ ...f, r: read(f.fig) }));
const near = (a, b, e = 0.06) => Math.abs(a - b) <= e;
const within = (a, b, pc = 0.02) => Math.abs(a / b - 1) <= pc;   // side lengths to scale: within 2%
const deg = (a, b) => near(a, b, 0.7);                            // angles: within 0.7°
const pts = s => s.trim().split(/\s+/).map(p => p.split(",").map(Number));
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const ang = (p, a, b) => { const u = [a[0] - p[0], a[1] - p[1]], v = [b[0] - p[0], b[1] - p[1]]; return Math.acos(Math.max(-1, Math.min(1, (u[0] * v[0] + u[1] * v[1]) / (Math.hypot(...u) * Math.hypot(...v))))) * 180 / Math.PI; };
const sides = q => q.map((p, i) => dist(p, q[(i + 1) % q.length]));
const corners = q => q.map((p, i) => ang(p, q[(i + q.length - 1) % q.length], q[(i + 1) % q.length]));
const ends = l => [[num(l.x1), num(l.y1)], [num(l.x2), num(l.y2)]];
const ownLen = t => { const [a, b, c, d] = t["data-own"].split(" ").map(Number); return Math.hypot(c - a, d - b); };
const cardText = c => norm(c.detail.replace(/<\/?[a-z!][^>]*>/g, " ")).replace(/\s+/g, " ");
// path data: the end points of every command, and for an arc its two ends
const pathPts = d => [...d.matchAll(/[MLAQ][^MLAQZ]*/g)].map(m => { const n = m[0].slice(1).trim().split(/[\s,]+/).map(Number); return [n[n.length - 2], n[n.length - 1]]; });
const arcAngle = p => { const at = p["data-at"].split(" ").map(Number), q = pathPts(p.d); return ang(at, q[0], q[q.length - 1]); };
const cyc = a => ((a % 360) + 360) % 360;

// ---- all figures: size, marks inside the viewBox, no NaN, text size, no label on a label, alt text
// KNOWN: the tank figure of "Displacement" is 330 units wide with the approved drawing code (two tanks and a label on each side). It is shrunk to the card. For the owner to decide.
const WIDE = { "Displacement|0": 331 };
function genProblems(f, r) {
  const pr = [], tag = f.key, [vx, vy, vw, vh] = r.vb;
  if (/NaN|undefined|Infinity/.test(r.html)) pr.push(`${tag}: NaN or undefined in the drawing`);
  if (!r.svg) { if (!(r.rows.length > 1 && (r.caption || r.rows[0].every(c => c)))) pr.push(`${tag}: no table with a caption or headings`); return pr; }
  if (!(vw <= (WIDE[tag] || 312))) pr.push(`${tag}: ${vw} units wide`);
  const inside = (x, y, what) => { if (!(x >= vx - 0.5 && x <= vx + vw + 0.5 && y >= vy - 0.5 && y <= vy + vh + 0.5)) pr.push(`${tag}: ${what} outside the viewBox`); };
  r.lines.forEach(l => ends(l).forEach(q => inside(q[0], q[1], "a line end")));
  r.circles.forEach(c => { const rad = num(c.r) || 0; inside(num(c.cx) - rad, num(c.cy) - rad, "a dot"); inside(num(c.cx) + rad, num(c.cy) + rad, "a dot"); });
  r.polys.forEach(p => pts(p.points).forEach(q => inside(q[0], q[1], "a corner")));
  const boxes = r.texts.map(t => { const m = (t.style || "").match(/font-size:([\d.]+)px/), fs = m ? num(m[1]) : 18; if (fs < 14) pr.push(`${tag}: text "${t.t}" is ${fs} units`);
    const w = t.t.length * fs * 0.55, hgt = fs * 0.7, x = num(t.x), y = num(t.y), a = t["text-anchor"], l = a === "middle" ? x - w / 2 : a === "end" ? x - w : x, tp = t["dominant-baseline"] === "hanging" ? y : t["dominant-baseline"] === "central" ? y - hgt / 2 : y - hgt;
    inside(l, tp, `text "${t.t}"`); inside(l + w, tp + hgt, `text "${t.t}"`); return { t: t.t, l, r: l + w, tp, b: tp + hgt }; });
  boxes.forEach((a, i) => boxes.slice(i + 1).forEach(b => { if (a.l < b.r - 1 && b.l < a.r - 1 && a.tp < b.b - 1 && b.tp < a.b - 1) pr.push(`${tag}: "${a.t}" and "${b.t}" overlap`); }));
  if (!r.alt || r.alt.length < 20) pr.push(`${tag}: no alt text`);
  return pr; }
{ const bad = R.flatMap(f => genProblems(f, f.r)); ok(R.length === 63 && !bad.length && R.filter(f => f.r.vb[2] > 312).map(f => f.key).join() === Object.keys(WIDE).join(), "all 63 figures: at most 312 units wide (except the known Displacement tank, 330), every mark and label inside the viewBox, no NaN, no label on top of another, text at least 14 units, alt text (tables: caption or headings)" + (bad.length ? " — " + bad.slice(0, 5).join("; ") : "")); }

// ---- diagram = example: one check for each figure; a check returns the list of what is wrong
const boxed = q => ({ x0: Math.min(...q.map(a => a[0])), x1: Math.max(...q.map(a => a[0])), y0: Math.min(...q.map(a => a[1])), y1: Math.max(...q.map(a => a[1])) });
const says = (c, list) => { const t = cardText(c); return list.filter(s => !t.includes(norm(s))).map(s => `the card does not say "${s}"`); };
const labels = (r, list) => list.filter(s => !r.texts.some(t => norm(t.t) === norm(s))).map(s => `the label "${s}" is not drawn`);
const want = (cond, m) => (cond ? [] : [m]);
const tick = (r, v) => r.lines.find(q => q["data-tv"] != null && near(+q["data-tv"], v, 1e-6));
const tx = (r, v) => num(tick(r, v).x1);
const dots = r => r.circles.filter(q => q["data-v"] != null);
// the dot of value v is where v falls between the two ticks a and b
const at = (r, v, a, b) => { const d = dots(r).find(q => near(+q["data-v"], v, 1e-6)); return d ? want(near(num(d.cx), tx(r, a) + (v - a) / (b - a) * (tx(r, b) - tx(r, a)), 0.11), `the dot for ${v} is not in its place`) : [`no dot for ${v}`]; };
const jumps = (r, list) => { const J = r.paths.filter(p => p["data-jump"] != null); return J.length !== list.length ? [J.length + " jumps"] : list.flatMap(([from, to, l], i) => { const p = J[i], q = pathPts(p.d.replace(/Q[\d.-]+ [\d.-]+ /, "L"));
  return [...want(+p["data-from"] === from && +p["data-to"] === to, `jump ${i} goes ${p["data-from"]} → ${p["data-to"]}`), ...want(near(q[0][0], tx(r, from), 0.11) && near(q[q.length - 1][0], tx(r, to), 0.11), "a jump does not start and end on its ticks"), ...labels(r, [l])]; }); };
const table = (r, rows) => want(j(r.rows.map(q => q.map(norm))) === j(rows), "the table is " + j(r.rows));
// bar models of figFraction: parts and shaded parts of each bar; all bars of a card the same length
const bars = (r, list) => { const bar = i => r.polys.filter(p => (p["data-part"] || "").startsWith(i + "-")), pr = [];
  list.forEach(([parts, on], i) => { const b = bar(i), k = b.filter(p => p["data-on"] === "1").length; if (b.length !== parts || k !== on) pr.push(`bar ${i}: ${k} of ${b.length} shaded, not ${on} of ${parts}`);
    else { const w = b.map(p => { const q = boxed(pts(p.points)); return q.x1 - q.x0; }); if (!w.every(v => near(v, w[0], 0.11))) pr.push("parts of different sizes"); } });
  if (bar(list.length).length) pr.push("a bar too many");
  const len = list.map((_, i) => { const q = boxed(bar(i).flatMap(p => pts(p.points))); return q.x1 - q.x0; }); if (!len.every(v => near(v, len[0], 0.5))) pr.push("bars of different lengths: " + len.join(", "));
  return pr; };
// the grids: every point at its coordinates; names (or the coordinates) as labels at their points; quadrant
const grid = (r, P, segs) => { const s = +r.html.match(/data-grid="([^"]*)"/)[1].split(" ")[4], g = r.circles.filter(q => q["data-at"]), pr = [];
  if (g.length !== P.length) return [g.length + " points"];
  P.forEach(([x, y, l]) => { const p = g.find(q => q["data-at"] === `${x} ${y}`); if (!p) return pr.push(`no point (${x}, ${y})`); if (!(near(num(p.cx), x * s, 0.11) && near(num(p.cy), -y * s, 0.11))) pr.push(`(${x}, ${y}) is off its coordinates`);
    const t = r.texts.find(q => norm(q.t) === norm(l)); if (!t || dist([num(t.x), num(t.y)], [num(p.cx), num(p.cy)]) > 40) pr.push(`"${l}" is not at (${x}, ${y})`); });
  const got = r.lines.filter(l => l["data-seg"]).map(l => l["data-seg"] + (l.class === "fd" ? " dashed" : "")); if (j(got) !== j(segs)) pr.push("lines " + j(got));
  return pr; };
// a polygon: its sides with the same equal-side marks are equal, with different marks differ; the same arrows are parallel
const marks = (r, ticks, pars) => { const q = pts(r.polys[0].points), len = sides(q), n = q.length, count = (list, k) => list.filter(e => e === "s" + k).length;
  const T = q.map((_, i) => count(r.lines.map(l => l["data-tick"]), i)), A = q.map((_, i) => count(r.paths.map(p => p["data-par"]), i)), pr = [];
  if (j(T) !== j(ticks)) pr.push("equal-side marks " + T);
  if (j(A) !== j(pars)) pr.push("parallel arrows " + A);
  const dir = i => Math.atan2(q[(i + 1) % n][1] - q[i][1], q[(i + 1) % n][0] - q[i][0]) * 180 / Math.PI;
  for (let i = 0; i < n; i++) for (let k = i + 1; k < n; k++) { if (T[i] && T[k] && (T[i] === T[k]) !== within(len[i], len[k], 0.005)) pr.push(`sides ${i} and ${k}: ${T[i] === T[k] ? "same marks, different lengths" : "different marks, same length"}`);
    if (A[i] && A[i] === A[k] && !near(((dir(i) - dir(k)) % 180 + 180) % 180 % 179.99, 0, 0.3)) pr.push(`sides ${i} and ${k} have the same arrows and are not parallel`); }
  return pr; };
// a polygon or a shape of straight sides with labelled sides, all to one scale
const scaled = (r, lab, val) => { const own = r.texts.filter(t => t["data-own"]); const pr = labels(r, lab.filter(Boolean)); const o = lab.map((l, i) => own[i]);
  if (own.length !== lab.length) return [...pr, own.length + " side labels"];
  const k = val.findIndex(v => v), u = ownLen(o[k]) / val[k];
  return [...pr, ...o.map((t, i) => norm(t.t) !== norm(lab[i]) ? `side ${i} is labelled ${t.t}` : within(ownLen(t), val[i] * u) ? null : `side ${lab[i]} is not to scale`).filter(Boolean)]; };
const rectil = (r, lab, val, perim) => { const q = pts(r.polys[0].points); if (q.length !== 6) return [q.length + " corners"];
  const d = q.map((p, i) => [q[(i + 1) % 6][0] - p[0], q[(i + 1) % 6][1] - p[1]]);
  return [...scaled(r, lab, val), ...want(d.every(v => near(v[0], 0) || near(v[1], 0)), "not all right angles"), ...want(val[0] === val[2] + val[4] && val[5] === val[1] + val[3], "the shape does not close"), ...want(val.reduce((a, b) => a + b, 0) === perim, "the perimeter is not " + perim)]; };
const rays = (r, gaps) => { const d = r.lines.filter(l => l["data-ray"] != null).map(l => cyc(Math.atan2(-num(l.y2), num(l.x2)) * 180 / Math.PI)); return want(d.length === gaps.length && d.every((a, i) => deg(cyc(d[(i + 1) % d.length] - a), gaps[i])), "the angles between the rays are " + d.map((a, i) => cyc(d[(i + 1) % d.length] - a).toFixed(1))); };
const angle = (deg_) => (c, r) => [...rays(r, [deg_, 360 - deg_]), ...labels(r, [deg_ + "°"]), ...says(c, [`${deg_}°: `])];
const cells = (r, k) => r.polys.filter(p => p["data-sq"] === String(k)).map(p => p["data-cell"].split(",").slice(0, 2).map(Number));
const key = list => j(list.map(c => c.join(",")).sort());
const L_SHAPE = [[0, 0], [1, 0], [2, 0], [2, 1]];                    // the L of the three moves: [row, column]
const moved = (r, fn, what) => [...want(key(cells(r, 0)) === key(L_SHAPE), "the first shape is not the L"), ...want(key(cells(r, 1)) === key(L_SHAPE.map(fn)), "the second shape is not " + what)];
const nest = (r, W, H, w, h) => { const [o, i] = r.polys.map(p => boxed(pts(p.points))), u = (o.x1 - o.x0) / W;
  return [...want(within(o.y1 - o.y0, H * u) && within(i.x1 - i.x0, w * u) && within(i.y1 - i.y0, h * u), `${W} by ${H} and ${w} by ${h} are not to scale`), ...want(near(i.x0 - o.x0, o.x1 - i.x1, 0.11) && near(i.y0 - o.y0, o.y1 - i.y1, 0.11), "the inside rectangle is not in the middle")]; };
const prismCount = r => { const poly = r.polys[0] ? pts(r.polys[0].points) : [], E = [...r.lines.map(ends), ...poly.map((p, i) => [p, poly[(i + 1) % poly.length]])];
  const V = []; E.flat().forEach(p => { if (!V.some(q => dist(p, q) < 0.5)) V.push(p); }); return { edges: E.length, vertices: V.length, dashed: r.lines.filter(l => l.class === "fd").length }; };
// solids are an orthographic view in which a horizontal circle is 0.4 times as tall as it is wide
const flat = t => { const [a, b, c, d] = t["data-own"].split(" ").map(Number); return Math.hypot(c - a, (d - b) / 0.4); };
const up = t => ownLen(t) / Math.sqrt(1 - 0.4 * 0.4);
const mins = t => { const [h, m] = t.split(":").map(Number); return 60 * h + m; };

// KNOWN, for the owner to decide: these two figures have no angle, so the drawing code uses its own slant (65°) and the height is not to the scale of the base:
// the "4 cm" height of the 11 cm parallelogram is drawn as 4.53 cm (13% too long), the "7 cm" height of the 12 cm one as 7.30 cm (4% too long)
const DRAWN_H = { para: 4.53, tri: 7.30 };
const CHECK = {
  "Place value to millions|0": (c, r) => [...table(r, [["M", "HTh", "TTh", "Th", "H", "T", "O"], ["3", "4", "0", "5", "0", "2", "0"]]), ...want(+r.rows[1].join("") === 3405020, "digits"), ...says(c, ["3 405 020", "= 3 000 000 + 400 000 + 5 000 + 20"])],
  "Rounding|0": (c, r) => [...at(r, 58271, 58000, 59000), ...want(r.lines.filter(l => l["data-tv"]).length === 11 && near((num(dots(r)[0].cx) - tx(r, 58000)) / (tx(r, 58100) - tx(r, 58000)), 2.71, 0.01), "not 2.71 of 10 spaces"), ...labels(r, ["58 000", "59 000", "58 271"]), ...says(c, ["58 271 → 58 000", "closer to 58 000 than to 59 000"])],
  "Negative numbers|0": (c, r) => [...[-6, -2, 0].flatMap(v => at(r, v, -7, 1)), ...want(dots(r).length === 3, "3 dots"), ...says(c, ["−6 or −2: which is smaller?", "so −6 is smaller"])],
  "Temperature changes|0": (c, r) => [...jumps(r, [[-4, 5, "+9"]]), ...want(-4 + 9 === 5, "5"), ...says(c, ["−4 + 9 = 5", "move 9 to the right"])],
  "Thousandths|0": (c, r) => [...table(r, [["1", "1/10", "1/100", "1/1 000"], ["0", "3", "7", "5"]]), ...says(c, ["0.3 + 0.07 + 0.005 = 0.375"])],
  "Halfway on a number line|0": (c, r) => [...at(r, 0.45, 0.4, 0.5), ...want(r.lines.filter(l => l["data-tv"]).length === 11 && near(num(dots(r)[0].cx) - tx(r, 0.4), tx(r, 0.5) - num(dots(r)[0].cx), 0.11), "not 5 spaces on each side"), ...labels(r, ["0.4", "0.45", "0.5"]), ...says(c, ["halfway is 0.45"])],
  "Per cent means out of 100|0": (c, r) => [...want(r.polys.length === 100 && r.polys.filter(p => p["data-on"] === "1").length === 35, "35 of 100 squares"), ...says(c, ["35% = 35/100 = 0.35", "35 of the 100 squares"])],
  "Benchmark percentages|0": (c, r) => [...bars(r, [[2, 1], [4, 1], [10, 1]]), ...labels(r, ["50%", "25%", "10%"]), ...says(c, ["1/2, 1/4 and 1/10 are shaded", "25% of 48", "= 48 ÷ 4 = 12"])],
  "Bar model: sum and difference|0": (c, r) => { const [big, small, d] = r.polys.map(p => boxed(pts(p.points))), w = q => q.x1 - q.x0;
    return [...want(near(big.x0, small.x0) && near(small.x1, d.x0) && near(d.x1, big.x1), "the bars do not start together"), ...want(within(w(big) / w(small), 310 / 190), "310 and 190 are not to scale"), ...want(within(w(d) / w(big), 120 / 310), "the difference is not to scale"), ...labels(r, ["Larger", "Smaller", "120", "500"]), ...says(c, ["(500 + 120) ÷ 2 = 310", "310 − 120 = 190"])]; },
  "Written multiplication|0": (c, r) => [...labels(r, ["6 920", "2 422", "20", "7", "346"]), ...want(346 * 20 === 6920 && 346 * 7 === 2422 && r.polys.length === 2, "areas"), ...want(num(r.texts.find(t => norm(t.t) === "6 920").x) < num(r.texts.find(t => norm(t.t) === "2 422").x) && num(r.texts.find(t => t.t === "20").x) < num(r.texts.find(t => t.t === "7").x), "a part is in the wrong place"), ...says(c, ["= 6 920 + 2 422", "= 9 342"])],
  "× and ÷ by 10, 100, 1 000|0": (c, r) => { const col = q => q.slice(1).join("").length, first = q => q.slice(1).findIndex(v => v !== "");
    return [...table(r, [["", "100", "10", "1", "1/10", "1/100"], ["4.75", "", "", "4", "7", "5"], ["×100", "4", "7", "5", "", ""]]), ...want(first(r.rows[1]) - first(r.rows[2]) === 2 && col(r.rows[1]) === col(r.rows[2]), "the digits do not move 2 places"), ...says(c, ["4.75 × 100 = 475", "moves 2 places"])]; },
  "Comparing fractions|0": (c, r) => [...bars(r, [[5, 2], [9, 2]]), ...labels(r, ["2/5", "2/9"]), ...says(c, ["2/5 > 2/9"])],
  "Benchmark fractions|0": (c, r) => [...at(r, 3 / 7, 0, 1), ...at(r, 9 / 10, 0, 1), ...want(near(tx(r, 0.5), (tx(r, 0) + tx(r, 1)) / 2, 0.11), "1/2 is not in the middle"), ...labels(r, ["0", "1/2", "1", "3/7", "9/10"]), ...says(c, ["3/7 < 1/2", "9/10 is 1/10 away from 1"])],
  "Adding with the same denominator|0": (c, r) => [...bars(r, [[7, 4], [7, 2], [7, 6]]), ...labels(r, ["4/7", "2/7", "6/7"]), ...says(c, ["4/7 + 2/7 = 6/7"])],
  "More than one whole|0": (c, r) => [...bars(r, [[5, 5], [5, 2]]), ...says(c, ["7/5 = 5/5 + 2/5 = 1 2/5"])],
  "Related denominators|0": (c, r) => [...bars(r, [[8, 4], [8, 3]]), ...labels(r, ["1/2", "3/8"]), ...says(c, ["1/2 + 3/8 = 4/8 + 3/8 = 7/8"])],
  "Fraction of an amount|0": (c, r) => [...want(r.polys.length === 4 && r.polys.filter(p => p.class === "fc1").length === 3 && r.texts.filter(t => t.t === "7").length === 4, "4 parts of 7, 3 of them"), ...labels(r, ["28", "3/4"]), ...want(4 * 7 === 28, "28"), ...says(c, ["28 ÷ 4 = 7", "3 × 7 = 21"])],
  "Working backwards from a fraction|0": (c, r) => [...want(r.polys.length === 3 && r.polys.filter(p => p.class === "fc1").length === 2 && r.texts.filter(t => t.t === "9").length === 3, "3 parts of 9, 2 of them"), ...labels(r, ["18", "?"]), ...want(2 * 9 === 18, "18"), ...says(c, ["2/3 of a number is 18", "1/3 is 9", "3 × 9 = 27"])],
  "Reading coordinates|0": (c, r) => [...grid(r, [[7, 3, "(7, 3)"]], ["X P dashed"]), ...says(c, ["7 across and 3 up is at (7, 3)", "Go 7 across first, then 3 up"])],
  "Shapes on a grid|0": (c, r) => [...grid(r, [[3, 2, "A"], [7, 2, "B"], [7, 5, "C"], [3, 5, "D"]], ["A B", "B C", "C D dashed", "D A dashed"]), ...says(c, ["A(3, 2), B(7, 2), C(7, 5)", "D(3, 5)"])],
  "Four quadrants|0": (c, r) => [...grid(r, [[3, 2, "A"], [-4, 1, "B"], [-2, -4, "C"], [5, -3, "D"]], []), ...says(c, ["B(−4, 1): 4 left, 1 up, in the second quadrant", "D(5, −3): 5 right, 3 down, in the fourth quadrant", "C in the third"])],
  "Moving across an axis|0": (c, r) => [...grid(r, [[4, 2, "(4, 2)"], [4, -4, "(4, −4)"]], ["P Q dashed"]), ...want(2 - 6 === -4, "−4"), ...says(c, ["y = 2 − 6 = −4", "goes down 6 steps"])],
  "Reflecting in an axis|0": (c, r) => [...grid(r, [[4, -3, "P"], [4, 3, "Q"], [-4, -3, "R"]], ["P Q dashed", "P R dashed"]), ...says(c, ["x-axis is Q(4, 3)", "y-axis is R(−4, −3)"])],
  "Perimeter|0": (c, r) => [...scaled(r, ["13 cm", "6 cm", "13 cm", "6 cm"], [13, 6, 13, 6]), ...want(corners(pts(r.polys[0].points)).every(a => deg(a, 90)), "not a rectangle"), ...says(c, ["2 × (13 + 6) = 2 × 19 = 38 cm"])],
  "Shapes with missing sides|0": (c, r) => [...rectil(r, ["11 m", "3 m", "4 m", "5 m", "7 m", "8 m"], [11, 3, 4, 5, 7, 8], 38), ...says(c, ["bottom 11 m, top 7 m, inner step 4 m", "2 × (11 + 8) = 38 m"])],
  "Shapes with missing sides|1": (c, r) => [...rectil(r, ["14 cm", "6 cm", "a", "b", "5 cm", "13 cm"], [14, 6, 14 - 5, 13 - 6, 5, 13], 54), ...says(c, ["a = 14 − 5 = 9 cm", "b = 13 − 6 = 7 cm", "14 + 6 + 9 + 7 + 5 + 13", "54 cm"])],
  "Types of angles|0": angle(70), "Types of angles|1": angle(130), "Types of angles|2": angle(240),
  "Angles on a straight line|0": (c, r) => [...rays(r, [64, 116, 180]), ...labels(r, ["64°", "a"]), ...says(c, ["a = 180° − 64° = 116°"])],
  "Angles at a point|0": (c, r) => [...rays(r, [105, 118, 137]), ...labels(r, ["105°", "118°", "x"]), ...says(c, ["x = 360° − 105° − 118° = 137°"])],
  "Angles at a point|1": (c, r) => [...rays(r, [52, 128, 52, 128]), ...labels(r, ["52°", "a", "b", "c"]), ...says(c, ["a = 180° − 52° = 128°", "b = 52°", "c = 128°"])],
  "Triangles|0": (c, r) => [...marks(r, [1, 1, 1], [0, 0, 0]), ...want(sides(pts(r.polys[0].points)).every((l, i, a) => within(l, a[0], 0.005)), "not equilateral"), ...says(c, ["Equilateral"])],
  "Triangles|1": (c, r) => { const s = sides(pts(r.polys[0].points)); return [...marks(r, [0, 1, 1], [0, 0, 0]), ...want(!within(s[0], s[1], 0.05), "equilateral"), ...says(c, ["Sides 7 cm, 7 cm, 5 cm: isosceles"])]; },
  "Triangles|2": (c, r) => { const s = sides(pts(r.polys[0].points)); return [...marks(r, [1, 2, 3], [0, 0, 0]), ...want(!within(s[0], s[1], 0.05) && !within(s[1], s[2], 0.05) && !within(s[0], s[2], 0.05), "not scalene"), ...says(c, ["scalene"])]; },
  "Quadrilaterals|0": (c, r) => { const s = sides(pts(r.polys[0].points)); return [...marks(r, [0, 0, 0, 0], [1, 2, 1, 2]), ...want(within(s[0], s[2]) && within(s[1], s[3]) && !within(s[0], s[1], 0.05), "not a parallelogram"), ...says(c, ["Parallelogram, trapezium and kite"])]; },
  "Quadrilaterals|1": (c, r) => { const s = sides(pts(r.polys[0].points)); return [...marks(r, [0, 0, 0, 0], [1, 0, 1, 0]), ...want(!within(s[0], s[2], 0.05), "the parallel sides are equal"), ...says(c, ["Arrows show parallel sides"])]; },
  "Quadrilaterals|2": (c, r) => { const s = sides(pts(r.polys[0].points)); return [...marks(r, [2, 1, 1, 2], [0, 0, 0, 0]), ...want(within(s[0], s[3]) && within(s[1], s[2]) && !within(s[0], s[1], 0.05), "not a kite"), ...says(c, ["Marks show equal sides"])]; },
  "Line symmetry|0": (c, r) => { const q = pts(r.polys[0].points), S = r.lines.filter(l => l["data-sym"]), mirror = (p, l) => { const [[x1, y1], [x2, y2]] = ends(l), dx = x2 - x1, dy = y2 - y1, t = ((p[0] - x1) * dx + (p[1] - y1) * dy) / (dx * dx + dy * dy); return [2 * (x1 + t * dx) - p[0], 2 * (y1 + t * dy) - p[1]]; };
    return [...want(q.length === 5 && sides(q).every(l => within(l, sides(q)[0])), "not a regular pentagon"), ...want(S.length === 5 && new Set(S.map(l => l["data-sym"])).size === 5 && S.every(l => q.every(p => q.some(o => dist(mirror(p, l), o) < 1.5))), "not 5 lines of symmetry"), ...says(c, ["5 sides and 5 lines of symmetry", "Regular pentagon: 5 lines"])]; },
  "Transformations|0": (c, r) => [...moved(r, ([y, x]) => [y, x + 4], "the L slid 4 to the right"), ...says(c, ["Slide 4 squares right: translation"])],
  "Transformations|1": (c, r) => [...moved(r, ([y, x]) => [y, 3 - x], "the L flipped over the line"), ...want(r.lines.some(l => l["data-line"] === "x:2"), "no mirror line"), ...says(c, ["Flip over a line: reflection"])],
  "Transformations|2": (c, r) => [...moved(r, ([y, x]) => [1 + x, 3 + 2 - y], "the L turned a quarter turn"), ...says(c, ["Quarter turn: rotation of 90°"])],
  "Area of a rectangle|0": (c, r) => { const q = cells(r, 0); return [...want(q.length === 54 && new Set(q.map(a => a[0])).size === 6 && new Set(q.map(a => a[1])).size === 9, "not 6 rows of 9"), ...labels(r, ["Each square is 1 cm²"]), ...says(c, ["6 rows of 9 squares", "9 cm × 6 cm = 54 cm²"])]; },
  "Subtract areas|0": (c, r) => [...nest(r, 10, 7, 6, 3), ...labels(r, ["10 m", "7 m", "6 m", "3 m"]), ...says(c, ["garden 10 m by 7 m has a pond 6 m by 3 m", "70 − 18 = 52 m²"])],
  "Subtract areas|1": (c, r) => [...nest(r, 11, 7, 9, 5), ...labels(r, ["9 m", "5 m"]), ...want(r.texts.filter(t => t.t === "?").length === 2 && 11 - 9 === 2 * 1 && 7 - 5 === 2 * 1, "not a path 1 m wide on every side"), ...says(c, ["The path is 1 m wide on every side", "9 + 1 + 1 = 11 m", "5 + 1 + 1 = 7 m"])],
  "Area of a parallelogram|0": (c, r) => { const b = r.texts.find(t => t.t === "11 cm"), h = r.texts.find(t => t.t === "4 cm"), l = r.lines.find(q => q["data-seg"] === "DF"); return !b || !h || !l ? ["labels or height"] : [...want(within(ownLen(b) / ownLen(h), 11 / DRAWN_H.para), "the drawn height changed"), ...want(near(num(l.x1), num(l.x2)), "the height is not upright"), ...says(c, ["11 × 4 = 44 cm²"])]; },
  "Area of a parallelogram|1": (c, r) => { const q = boxed(pts(r.polys[0].points)), d = r.lines.find(l => l["data-diag"]); return [...labels(r, ["11 cm", "4 cm"]), ...want(within((q.x1 - q.x0) / (q.y1 - q.y0), 11 / 4), "the rectangle is not 11 by 4"), ...want(d && near(num(d.x2), q.x1) && num(d.x1) > q.x0 && num(d.x1) < q.x1, "no line showing the moved triangle"), ...says(c, ["The rectangle has the same area"])]; },
  "Area of a triangle|0": (c, r) => { const q = pts(r.polys[0].points), d = r.lines.find(l => l["data-seg"] === "BD"), b = r.texts.find(t => t.t === "12 cm"), h = r.texts.find(t => t.t === "7 cm"), s = sides(q);
    return !d || !b || !h ? ["labels or diagonal"] : [...want(within(s[0], s[2], 0.005) && within(s[1], s[3], 0.005), "not a parallelogram"), ...want(ends(d).every(e => q.some(p => dist(p, e) < 0.5)) && near(dist(...ends(d)), dist(q[1], q[3]), 0.2), "the line is not a diagonal"), ...want(within(ownLen(b) / ownLen(h), 12 / DRAWN_H.tri), "the drawn height changed"), ...says(c, ["half of the parallelogram", "84 ÷ 2 = 42 cm²"])]; },
  "Split and rearrange|0": (c, r) => { const d = r.lines.find(l => l["data-diag"]); return [...scaled(r, ["7 cm", "5 cm", "4 cm", "5 cm"], [7, 5, 4, 5]), ...want(d && near(num(d.y1), num(d.y2)), "no line between the rectangle and the triangle"), ...says(c, ["rectangle 7 cm by 5 cm with a triangle of base 7 cm and height 4 cm", "35 + 14 = 49 cm²"])]; },
  "Which height?|0": (c, r) => { const q = pts(r.polys[0].points), b = r.texts.find(t => t.t === "6 cm"), h = r.texts.find(t => t.t === "5 cm"), hl = r.lines.find(l => l["data-seg"] === "AF"), base = r.lines.find(l => l["data-seg"] === "CF"); if (!b || !h || !hl || !base) return ["labels or lines"];
    const foot = num(hl.x2), xs = [q[1][0], q[2][0]]; return [...want(within(ownLen(b) / ownLen(h), 6 / 5), "not 6 by 5"), ...want(near(num(hl.x1), foot) && (foot > Math.max(...xs) + 5 || foot < Math.min(...xs) - 5), "the height is not outside the triangle"), ...want(near(num(base.x2), foot), "the base line does not reach the height"), ...says(c, ["outside the triangle", "6 × 5 ÷ 2 = 15 cm²"])]; },
  "Prisms|0": (c, r) => { const k = prismCount(r); return [...want(k.edges === 15 && k.vertices === 10 && k.dashed > 0, `${k.edges} edges, ${k.vertices} vertices drawn`), ...want(sides(pts(r.polys[0].points)).length === 5, "the end is not a pentagon"), ...says(c, ["5 + 2 = 7", "3 × 5 = 15", "2 × 5 = 10"])]; },
  "Pyramids|0": (c, r) => { const k = prismCount(r); return [...want(k.edges === 6 && k.vertices === 4 && k.dashed === 1, `${k.edges} edges, ${k.vertices} vertices, ${k.dashed} dashed`), ...says(c, ["2 × 3 = 6", "vertices 3 + 1 = 4", "The base is a triangle"])]; },
  "Nets|0": (c, r) => { const f = r.polys.filter(p => p["data-nface"] != null).map(p => pts(p.points).length); return [...want(f.length === 5 && f.filter(n => n === 3).length === 2 && f.filter(n => n === 4).length === 3, "the net has " + f), ...want(r.lines.filter(l => l["data-fold"]).length === 4, "4 folds"), ...says(c, ["2 triangles and 3 rectangles", "2 + 3 = 5 shapes"])]; },
  "Visualise|0": (c, r) => { const n = s => r.polys.filter(p => (p["data-face"] || "").endsWith(s)).length; return [...want(n(",top") === 16 && n(",front") === 16 && n(",right") === 16, "not a 4 by 4 by 4 cube"), ...want(/(4, 4, 4, 4; ){3}4, 4, 4, 4/.test(r.alt), "heights"), ...says(c, ["4 × 4 × 4 cube has 64 small cubes"])]; },
  "Volume of a rectangular prism|0": (c, r) => { const L = s => r.texts.find(t => t.t === s); if (!L("6 cm") || !L("4 cm") || !L("3 cm")) return ["labels"]; const u = flat(L("6 cm")) / 6; return [...want(within(flat(L("4 cm")), 4 * u) && within(up(L("3 cm")), 3 * u), "6 : 4 : 3 is not to scale"), ...says(c, ["6 cm × 4 cm × 3 cm", "24 × 3 = 72 cm³"])]; },
  "Displacement|0": (c, r) => { const water = r.lines.filter(l => l.class === "fa" && near(num(l.y1), num(l.y2)) && near(num(l.x2) - num(l.x1), 88)), depth = water.map(l => 112 - num(l.y1));
    return [...want(water.length === 2 && within(depth[0] / depth[1], 8 / 11) && within(depth[0] / 112, 8 / 14), "the depths 8 and 11 of 14 are not to scale: " + depth), ...labels(r, ["8 cm", "3 cm", "Before", "After"]), ...want(11 - 8 === 3, "3"), ...says(c, ["rises 3 cm, from 8 cm to 11 cm", "20 × 15 × 3 = 900 cm³"])]; },
  "Duration|0": (c, r) => { const T = ["09:35", "10:00", "13:00", "13:10"], d = [25, 180, 10]; return [...jumps(r, [[0, 1, "25 min"], [1, 2, "3 h"], [2, 3, "10 min"]]), ...labels(r, T), ...want(d.every((v, i) => mins(T[i + 1]) - mins(T[i]) === v) && d.reduce((a, b) => a + b) === 215, "the jumps do not add to 3 h 35 min"), ...says(c, ["09:35 → 10:00: 25 min", "10:00 → 13:00: 3 h", "13:00 → 13:10: 10 min", "Total: 3 h 35 min"])]; },
  "Timetables|0": (c, r) => { const rows = [["Stop", "Bus 1", "Bus 2", "Bus 3"], ["Station", "08:15", "08:50", "09:30"], ["Library", "08:34", "09:09", "09:49"], ["School", "09:02", "09:37", "10:17"]], school = r.rows[3].slice(1), last = school.filter(t => mins(t) <= mins("09:45")).length;
    return [...table(r, rows), ...want(mins(r.rows[3][1]) - mins(r.rows[1][1]) === 47, "Bus 1 does not take 47 min"), ...want(last === 2 && r.rows[0][last] === "Bus 2", "the last bus by 09:45 is not Bus 2"), ...says(c, ["leaves at 08:15 and reaches the school at 09:02", "47 min", "Library: " + r.rows[2][last], school.join(", ")])]; },
  "Scales|0": (c, r) => { const h = r.polys.filter(p => p["data-bar"] != null).map(p => { const b = boxed(pts(p.points)); return b.y1 - b.y0; }), gv = v => -num(r.lines.find(l => l["data-gv"] === String(v)).y1);
    return [...want(h.length === 3 && [40, 70, 20].every((v, i) => near(h[i], v * gv(20) / 20, 0.11)), "column heights " + h), ...want(near(h[1], (gv(60) + gv(80)) / 2, 0.11), "Tuesday is not halfway between 60 and 80"), ...labels(r, ["0", "20", "40", "60", "80", "Mon", "Tue", "Wed"]), ...says(c, ["halfway between 60 and 80 shows 70", "The bar for Tuesday"])]; },
  "Picture graphs with a key|0": (c, r) => { const n = [0, 1, 2].map(i => [...r.circles, ...r.paths].filter(q => q["data-row"] === String(i)).reduce((s, q) => s + +q["data-s"], 0)); return [...want(j(n) === j([3, 2.5, 1.5]) && n[1] * 8 === 20, "symbols " + n), ...labels(r, ["Fiction", "Sport", "Science", "= 8 books"]), ...says(c, ["Sport has 2½ symbols", "2 × 8 + 4 = 20 books"])]; },
  "Line graphs|0": (c, r) => { const q = r.circles.filter(x => x["data-ser"] != null), v = q.map(p => [+p["data-x"], +p["data-y"]]), x0 = num(q[0].cx), sx = (num(q[4].cx) - x0) / 4, sy = -num(q[0].cy) / 12;
    return [...want(j(v) === j([[9, 12], [10, 14], [11, 16], [12, 18], [13, 20]]), "points " + j(v)), ...want(q.every((p, i) => near(num(p.cx), x0 + (v[i][0] - 9) * sx, 0.11) && near(num(p.cy), -v[i][1] * sy, 0.11) && v[i][1] % 2 === 0), "a point is not on a crossing"), ...labels(r, ["9", "13", "12", "20"]), ...says(c, ["12 °C at 9 am and 20 °C at 1 pm"])]; },
  "Timelines|0": (c, r) => { const d = r.circles.find(q => q["data-at"] === "6"); return [...want(!!d && near(num(d.cx), tx(r, 6), 0.11) && near(tx(r, 6), tx(r, 4) + (tx(r, 8) - tx(r, 4)) / 2, 0.11), "the dot is not at 6"), ...labels(r, ["0", "4", "8", "6", "Years"]), ...want(r.lines.filter(l => l["data-tv"]).map(l => +l["data-tv"]).join() === "0,2,4,6,8", "marks every 2"), ...says(c, ["numbered 0, 4, 8", "one mark after 4 is at 6", "Each space is 2 years"])]; },
  "Probability from 0 to 1|0": (c, r) => [...[0, 0.5, 1].flatMap(v => at(r, v, 0, 1)), ...want(near(tx(r, 0.5), (tx(r, 0) + tx(r, 1)) / 2, 0.11), "even chance is not in the middle"), ...want(["impossible", "even", "certain"].every((l, i) => { const t = r.texts.find(q => q.t === l); return t && near(num(t.x), tx(r, i / 2), 0.11); }), "a word is not at its value"), ...says(c, ["P(7) = 0 (impossible)", "= 1 (certain)", "Even means even chance"])],
};
const checkFig = (f, r) => { const fn = CHECK[f.key]; try { return fn ? fn(f.x.c, r) : ["no check for this figure"]; } catch (e) { return ["the check stopped: " + e.message]; } };
{ const bad = R.flatMap(f => checkFig(f, f.r).map(m => f.key + ": " + m));
  ok(Object.keys(CHECK).length === 63 && R.length === 63 && R.every(f => CHECK[f.key]) && !bad.length, "diagram = example: the numbers and labels read from the drawn SVG or table of all 63 figures equal the worked example, step box or caption of the same card" + (bad.length ? " — " + bad.slice(0, 8).join(" | ") : "")); }

// ---- step boxes
const steps = c => { const b = /<div class="stepbox"><div class="steph">Step by step: ([^<]*)<\/div><ol class="steps">([\s\S]*)<\/ol><\/div>/.exec(c.detail); return b ? { title: norm(b[1]), n: (b[2].match(/<li>/g) || []).length, li: [...b[2].matchAll(/<li>([^<]*)<div class="sm">((?:[^<]|<br>)*)<\/div><\/li>/g)].map(m => ({ w: m[1].trim(), m: m[2].split("<br>").map(norm) })) } : null; };
const stepProblems = cards => { const pr = []; cards.forEach(x => { const s = steps(x.c); if (!s) return pr.push(x.c.title + ": no step box"); if (s.li.length < 3 || s.li.length > 6 || s.li.length !== s.n) pr.push(`${x.c.title}: ${s.li.length} of ${s.n} steps`);
    s.li.forEach((l, i) => { if (!l.w || !/[A-Za-z]{1}/.test(l.w) || !l.m.join("").trim()) pr.push(`${x.c.title}: step ${i + 1} has no words or no maths`); l.m.forEach(m => { if (m.length > 31) pr.push(`${x.c.title}: step ${i + 1}: a line of maths of ${m.length} characters`); }); }); }); return pr; };
ok(withSteps.length === 20 && !stepProblems(withSteps).length, "the 20 step boxes: 3 to 6 steps, words and maths in each step, no line of maths longer than 31 characters" + (stepProblems(withSteps).length ? " — " + stepProblems(withSteps).slice(0, 4).join("; ") : ""));

// ---- no example (worked or step by step) is a question of the Stage 3 bank or of the other banks
const squash = s => norm(s.replace(/<\/?[a-z!][^>]*>/g, "")).replace(/\s+/g, "").replace(/[−–]/g, "-").toLowerCase();
const examples = c => { const out = []; const s = steps(c); if (s) out.push(s.title); [...c.detail.matchAll(/<div class="worked">([\s\S]*?)<\/div>/g)].forEach(m => m[1].replace(/<!--fig\d+-->/g, "").split("\n\n").forEach(p => { const first = p.split("\n")[0]; if (first) out.push(first.replace(/:$/, "")); })); return out; };
const POOL = [...app.units.flatMap(u => u.questionPool.map(q => q.q)), ...app.Y9.flatMap(c => c.questionPool.map(q => q.q)), ...app.ASSESSMENT.map(q => q.q),
  ...fs.readdirSync(path.join(ROOT, "content")).filter(f => f.endsWith(".js") && f !== "s3.js").flatMap(f => [...fs.readFileSync(path.join(ROOT, "content", f), "utf8").matchAll(/"q":\s*("(?:[^"\\]|\\.)*")/g)].map(m => JSON.parse(m[1])))].map(squash);
const practice = cards => { const pr = []; cards.forEach(x => examples(x.c).forEach(e => { const t = squash(e); if (t.length < 8 || !/\d/.test(t)) return; const problem = (t.match(/\d+(\.\d+)?/g).length > 1 || t.length >= 25);   // a short label with one number is a heading, not a problem
    if (POOL.some(q => (problem && q.includes(t)) || (q.length >= 8 && t.includes(q)))) pr.push(`${x.c.title}: "${e.slice(0, 50)}" is a question of a bank`); })); return [...new Set(pr)]; };
// an example that is a question of a bank and is kept by the approved text (for the owner to decide)
// Volume of a rectangular prism: a bank question asks for the total SURFACE AREA of a 6 by 4 by 3 prism; the card (as on main) finds the volume
const KNOWN_PRACTICE = ['Volume of a rectangular prism: "6 cm × 4 cm × 3 cm"'];
{ const flagged = practice(CH), extra = flagged.filter(m => !KNOWN_PRACTICE.some(k => m.startsWith(k)));
  ok(KNOWN_PRACTICE.every(k => flagged.some(m => m.startsWith(k))), "KNOWN_PRACTICE lists only examples that are still a question of a bank: " + (KNOWN_PRACTICE.join("; ") || "(none)"));
  ok(POOL.length > 2500 && !extra.length, `no example (worked or step by step) of the 60 cards is one of the ${POOL.length} questions of the banks (Stage 3, the other courses, the tests)` + (KNOWN_PRACTICE.length ? ", apart from the KNOWN_PRACTICE list" : "") + (extra.length ? " — " + extra.join("; ") : "")); }

// ---- bad input for the 4 new types: nothing drawn, no error
const tryFig = f => { try { return { html: app.renderFig(clone(f)) }; } catch (e) { return { err: e }; } };
const figOf = key => clone(FIGS.find(f => f.key === key).fig);
const cmpF = figOf("Bar model: sum and difference|0"), nestF = figOf("Subtract areas|0"), tankF = figOf("Displacement|0"), prismF = figOf("Prisms|0");
[["cmp: rows in the wrong order", { ...cmpF, rows: cmpF.rows.slice().reverse() }], ["cmp: one row", { ...cmpF, rows: [cmpF.rows[0]] }], ["cmp: no rows", { ...cmpF, rows: undefined }],
  ["nest: the inside as wide as the outside", { ...nestF, w: nestF.W }], ["nest: the inside higher than the outside", { ...nestF, h: nestF.H + 1 }], ["nest: no labels", { ...nestF, l: undefined }],
  ["tank: b not more than a", { ...tankF, b: tankF.a }], ["tank: b above the height", { ...tankF, b: tankF.h + 1 }], ["tank: a = 0", { ...tankF, a: 0 }],
  ["prism: n = 2", { ...prismF, n: 2 }], ["prism: no n", { ...prismF, n: undefined }]]
  .forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && !/<svg|<figure/.test(r.html || ""), `bad input, ${nm}: no error, nothing drawn`); });
ok([cmpF, nestF, tankF, prismF, figOf("Pyramids|0")].every(f => /<svg/.test(app.renderFig(clone(f)))), "the good figures of the 4 new types are drawn");

// ---- deliberate faults: every one is caught
const fig = k => R.find(f => f.key === k);
const figFault = (name, k, mutate) => { const f = fig(k), g = clone(f.fig); mutate(g); ok(checkFig(f, read(g)).length > 0, "deliberate fault: " + name + " is caught"); };
figFault("a point of the wrong value on a number line", "Rounding|0", g => { g.pts[0].v = 58721; });
figFault("a bar model with the wrong split", "Fraction of an amount|0", g => { g.groups = [{ n: 2, l: "3/4" }, { n: 2 }]; });
figFault("a composite shape with a side out of scale", "Shapes with missing sides|1", g => { g.pts[2] = [14, 8]; g.pts[3] = [5, 8]; });
figFault("a wrong angle", "Angles at a point|0", g => { g.rays = [0, 105, 213]; });
figFault("a wrong time in the timetable", "Timetables|0", g => { g.rows[2][3] = "09:47"; });
figFault("a shape that was not reflected", "Transformations|1", g => { g.shapes[1].rows = ["..#.", "..#.", "..##"]; });
figFault("a wrong column", "Scales|0", g => { g.vals = [40, 60, 20]; });
figFault("an inside rectangle out of scale", "Subtract areas|1", g => { g.w = 8; });
figFault("a tank with the wrong depth", "Displacement|0", g => { g.b = 12; });
figFault("a prism with the wrong end", "Prisms|0", g => { g.n = 6; });
{ const r = fig("Scales|0").r; ok(genProblems({ key: "fault" }, { ...r, vb: [r.vb[0], r.vb[1], 400, r.vb[3]] }).length > 0, "deliberate fault: a figure wider than 312 units is caught");
  ok(genProblems({ key: "fault" }, { ...r, texts: [...r.texts, { ...r.texts[0] }] }).length > 0, "deliberate fault: a label on top of another label is caught");
  ok(genProblems({ key: "fault" }, { ...r, alt: "" }).length > 0, "deliberate fault: a figure without alt text is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/(<li>[^<]*<div class="sm">)([^<]*)/, "$1x = 1234567890123456789012345678901234567890"); ok(stepProblems([x]).length > 0, "deliberate fault: a line of maths of more than 31 characters is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<li>[^<]*<div class="sm">[^<]*(?:<br>[^<]*)*<\/div><\/li>/g, ""); ok(stepProblems([x]).length > 0, "deliberate fault: a step box with no steps is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<div class="worked">[^\n<]*/, '<div class="worked">' + app.units[0].questionPool.find(q => (q.q.match(/\d+/g) || []).length > 1).q); ok(practice([x]).length > 0, "deliberate fault: a worked example that is a Practice question is caught"); }
done();
