// Stage 4 Summary cards (s4-summary-cards): the 55 cards of tests/s4-cards.jsonl (52 improved, 3 new), read back from the real app code of index.html (buildSummary, renderFig) with content/s4.js loaded.
//   - the 55 cards of content/s4.js equal the file (icon, title, summary, detail, figs); the 3 "isNew" cards are the last of units 14, 16 and 18; the other 20 cards equal main; 75 cards, 18 units; the 396 questions and their IDs equal main
//   - counts: 38 cards with a diagram (45 figures; 33 need "H", 12 need "R"), 26 step boxes, 18 video links (one in each unit)
//   - every <!--figN--> has its figure and every figure its place; buildSummary leaves no "<!--fig" in the page
//   - diagram = example: numbers and labels are read back from the drawn SVG or table and compared with the worked example, step box or caption of the same card
//   - all figures: at most 312 units wide, everything inside the viewBox, no NaN, no label on another, alt text (tables: a caption or headings)
//   - step boxes (3 to 6 steps, words and maths, no line over 31 characters); no example is a question of a bank
//   - videos (address, target, rel, title, channel, length, "optional", no iframe, no ID twice, none in content/y10.js or index.html)
//   - bad input for ftree, bar, sect and area with 2 cells: nothing drawn, no error; deliberate faults
// A page without figFtree (main before this PR) passes with "nothing to check".
// Usage: node s4-cards.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figFtree/.test(CODE) || !fs.existsSync(path.join(__dirname, "s4-cards.jsonl"))) { ok(true, "this index.html has no factor-tree figure yet (main before s4-summary-cards): nothing to check"); done(); }

const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code, content) {
  const els = {}, document = { getElementById: id => els[id] || (els[id] = mk(id)), querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,buildSummary,registerCourseContent,courseById,useCourse,get CHAPTERS(){return CHAPTERS},Y9:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
  app.els = els;
  new Function("registerCourseContent", content)(app.registerCourseContent); app.useCourse(app.courseById("s4")); app.units = app.CHAPTERS;
  return app;
}
const app = load(CODE, fs.readFileSync(path.join(ROOT, "content", "s4.js"), "utf8"));
const clone = o => JSON.parse(JSON.stringify(o));
const j = o => JSON.stringify(o);
const DATA = fs.readFileSync(path.join(__dirname, "s4-cards.jsonl"), "utf8").trim().split("\n").map(l => JSON.parse(l));
const cardsOf = A => A.units.flatMap(u => u.concepts.map((k, i) => ({ u: u.id, i, c: k })));
const ALL = cardsOf(app);
const find = (u, title) => ALL.find(x => x.u === u && x.c.title === title);
const gitShow = rel => { for (const ref of ["origin/main", "main"]) { try { return execSync(`git show ${ref}:${rel}`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {} } return null; };

// ---- the 55 cards equal the file; the 3 new cards are the last of units 14, 16, 18; the other 20 equal main; the questions equal main
ok(DATA.length === 55 && DATA.filter(d => d.isNew).length === 3, "tests/s4-cards.jsonl: 55 cards, 3 of them new");
{ const bad = []; DATA.forEach(d => { const x = find(d.unit, d.title); if (!x) return bad.push("missing: " + d.title);
    const want = { icon: d.icon, title: d.title, summary: d.summary, detail: d.detail }; if (d.figs) want.figs = d.figs;
    if (j(x.c) !== j(want)) bad.push("differs: " + d.title); });
  ok(!bad.length, "the 55 cards in content/s4.js equal tests/s4-cards.jsonl (icon, title, summary, detail, figs)" + (bad.length ? " — " + bad.slice(0, 4).join("; ") : "")); }
{ const last = [14, 16, 18].map(n => app.units[n - 1].concepts.slice(-1)[0].title);
  ok(j(last) === j(["Distance–time graphs", "Mean from a frequency table", "Venn diagrams and two-way tables"]) && j(DATA.filter(d => d.isNew).map(d => [d.unit, d.title])) === j([[14, last[0]], [16, last[1]], [18, last[2]]]), "the 3 new cards are the last cards of units 14, 16 and 18: " + last.join(", ")); }
const mainHtml = gitShow("index.html"), mainS4 = gitShow("content/s4.js");
const MAIN = mainHtml && mainS4 ? load(script(mainHtml), mainS4) : null, MAINC = MAIN ? cardsOf(MAIN) : [];
ok(!!MAIN, "main's index.html and content/s4.js can be read with git");
{ const inFile = new Set(DATA.map(d => d.unit + "|" + d.title)), rest = ALL.filter(x => !inFile.has(x.u + "|" + x.c.title)), bad = rest.filter(x => { const m = MAINC.find(y => y.u === x.u && y.c.title === x.c.title); return !m || j(m.c) !== j(x.c); });
  ok(ALL.length === 75 && app.units.length === 18 && rest.length === 20 && !bad.length, `${ALL.length} cards in ${app.units.length} units; the other ${rest.length} cards equal main` + (bad.length ? " — differ: " + bad.map(x => x.c.title).join("; ") : "")); }
{ const q = A => A.units.map(u => u.questionPool.map(x => ({ ...x }))), ids = A => A.units.flatMap(u => u.questionPool.map(x => x.id));
  ok(!!MAIN && ids(app).length === 396 && j(ids(app)) === j(ids(MAIN)) && j(q(app)) === j(q(MAIN)), "the " + ids(app).length + " questions and their IDs equal main"); }

// ---- counts and places
const CH = DATA.map(d => find(d.unit, d.title));
const FIGS = CH.flatMap(x => (x.c.figs || []).map((f, i) => ({ x, i, fig: f, key: x.c.title + "|" + i })));
const withFigs = CH.filter(x => x.c.figs), withSteps = CH.filter(x => /class="stepbox"/.test(x.c.detail)), withVid = CH.filter(x => /class="vid"/.test(x.c.detail));
ok(withFigs.length === 38 && FIGS.length === 45 && withSteps.length === 26 && withVid.length === 18 && ALL.filter(x => x.c.figs).length === 38, `counts: ${withFigs.length} cards with a diagram (${FIGS.length} figures); ${withSteps.length} step boxes; ${withVid.length} video links`);
{ const n = {}; FIGS.forEach(f => n[f.fig.t] = (n[f.fig.t] || 0) + 1);
  const want = { quad: 5, polygon: 5, freqtable: 4, numberline: 3, solid: 3, rectilinear: 2, angpoint: 2, parallel: 2, rtri: 2, circle: 2, grid: 2, fraction: 1, area: 1, ftree: 1, tri: 1, stemleaf: 1, column: 1, sector: 1, sect: 1, bar: 1, line: 1, dotplot: 1, venn: 1, twoway: 1 };
  ok(Object.keys(n).length === Object.keys(want).length && Object.entries(want).every(([t, k]) => n[t] === k), "figures by type: " + Object.entries(n).map(([t, k]) => k + " " + t).join(", ")); }
ok(new Set(withVid.map(x => x.u)).size === 18 && withVid.every(x => (x.c.detail.match(/class="vid"/g) || []).length === 1), "18 video links, one card in each of the 18 units, one link on each");
{ const R_ = ["Composite shapes|0", "Composite shapes|1", "Parallel lines: corresponding and alternate angles|0", "Dot plots and stem-and-leaf plots|0", "Column graphs|0", "Sector graphs|0", "Sectors and semicircles|0", "Volume of a prism|0", "Distance–time graphs|0", "Mean from a frequency table|0", "Rules from patterns|0", "Listing outcomes|0"];
  const r = FIGS.filter(f => f.fig.need === "R").map(f => f.key), h = FIGS.filter(f => f.fig.need === "H");
  ok(h.length === 33 && r.length === 12 && j(r.slice().sort()) === j(R_.slice().sort()), `${h.length} figures have need "H"; ${r.length} have need "R" (the example cannot be read without them)`); }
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
const cardText = c => c.detail.replace(/<[^>]+>/g, " ").replace(/&nbsp;|\u00a0/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/\s+/g, " ");
// path data: the end points of every command, and for an arc its two ends
const pathPts = d => [...d.matchAll(/[MLAQ][^MLAQZ]*/g)].map(m => { const n = m[0].slice(1).trim().split(/[\s,]+/).map(Number); return [n[n.length - 2], n[n.length - 1]]; });
const arcAngle = p => { const at = p["data-at"].split(" ").map(Number), q = pathPts(p.d); return ang(at, q[0], q[q.length - 1]); };
const cyc = a => ((a % 360) + 360) % 360;

// ---- all figures: size, marks inside the viewBox, no NaN, text size, no label on a label, alt text
function genProblems(f, r) {
  const pr = [], tag = f.key, [vx, vy, vw, vh] = r.vb;
  if (/NaN|undefined|Infinity/.test(r.html)) pr.push(`${tag}: NaN or undefined in the drawing`);
  if (!r.svg) { if (!(r.rows.length > 1 && (r.caption || r.rows[0].every(c => c)))) pr.push(`${tag}: no table with a caption or headings`); return pr; }
  if (!(vw <= 312)) pr.push(`${tag}: ${vw} units wide`);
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
{ const bad = R.flatMap(f => genProblems(f, f.r)); ok(R.length === 45 && !bad.length, "all 45 figures: at most 312 units wide, every mark and label inside the viewBox, no NaN, no label on top of another, text at least 14 units, alt text (tables: caption or headings)" + (bad.length ? " — " + bad.slice(0, 5).join("; ") : "")); }

// ---- diagram = example: one check for each figure; a check returns the list of what is wrong
const says = (c, list) => { const t = cardText(c); return list.filter(s => !t.includes(s)).map(s => `the card does not say "${s}"`); };
const labels = (r, list) => list.filter(s => !r.texts.some(t => t.t === s)).map(s => `the label "${s}" is not drawn`);
const want = (cond, m) => (cond ? [] : [m]);
const jumps = (r, from, to, l, sum) => { const tick = v => r.lines.find(q => q["data-tv"] === String(v)), p = r.paths.find(q => q["data-jump"] != null); if (!p) return ["no jump"]; const q = pathPts(p.d);
  return [...want(+p["data-from"] === from && +p["data-to"] === to, `the jump goes ${p["data-from"]} → ${p["data-to"]}`), ...want(near(q[0][0], num(tick(from).x1), 0.1) && near(q[q.length - 1][0], num(tick(to).x1), 0.1), "the jump does not start and end on its ticks"), ...labels(r, [l]), ...want(to - from === +l.replace("−", "-"), "the label is not the length of the jump"), ...want(to === sum, "the jump does not end at the answer")]; };
const boxed = q => ({ x0: Math.min(...q.map(a => a[0])), x1: Math.max(...q.map(a => a[0])), y0: Math.min(...q.map(a => a[1])), y1: Math.max(...q.map(a => a[1])) });
function composite(c, r, lab, val, perim) {   // lab = the 6 labels going round, val = their lengths
  const q = pts(r.polys[0].points), len = sides(q), pr = [...labels(r, lab)];
  if (q.length !== 6) return [...pr, q.length + " corners"];
  const unit = len[0] / val[0]; len.forEach((l, i) => { if (!within(l, val[i] * unit)) pr.push(`side ${lab[i]} is ${(l / unit).toFixed(2)}, not ${val[i]}`); });
  const d = q.map((p, i) => [q[(i + 1) % 6][0] - p[0], q[(i + 1) % 6][1] - p[1]]);
  pr.push(...want(d.every(v => near(v[0], 0) || near(v[1], 0)) && near(d.reduce((s, v) => s + v[0], 0), 0) && near(d.reduce((s, v) => s + v[1], 0), 0) && val[0] === val[2] + val[4] && val[5] === val[1] + val[3], "the shape does not close"));
  pr.push(...want(val.reduce((a, b) => a + b, 0) === perim, "the perimeter is not " + perim));
  return pr; }
const triSides = (c, r, lab, val) => { const own = lab.map(l => r.texts.find(t => t.t === l && t["data-own"])); if (own.some(o => !o)) return ["labels " + r.texts.map(t => t.t)]; const u = ownLen(own[0]) / val[0];
  return [...own.map((o, i) => within(ownLen(o), val[i] * u) ? null : `side ${lab[i]} is not to scale`).filter(Boolean), ...want(val[0] ** 2 + val[1] ** 2 === val[2] ** 2, "not a right-angled triad"), ...want(deg(corners(pts(r.polys[0].points))[1], 90), "no right angle")]; };
const angles = (r, list) => { const arcs = r.paths.filter(p => p["data-arc"]); return list.flatMap(([arc, v]) => { const p = arcs.find(q => q["data-arc"] === arc); return !p ? ["no arc " + arc] : deg(arcAngle(p), v) ? [] : [`the angle ${arc} is ${arcAngle(p).toFixed(1)}°, not ${v}°`]; }); };
const rays = (r, gaps) => { const d = r.lines.filter(l => l["data-ray"] != null).map(l => cyc(Math.atan2(-num(l.y2), num(l.x2)) * 180 / Math.PI)); return want(d.length === gaps.length && d.every((a, i) => deg(cyc(d[(i + 1) % d.length] - a), gaps[i])), "the angles between the rays are " + d.map((a, i) => cyc(d[(i + 1) % d.length] - a).toFixed(1))); };
const table = (r, rows) => want(j(r.rows) === j(rows), "the table is " + j(r.rows));
// solids are an orthographic view in which a horizontal circle is 0.4 times as tall as it is wide: the true length of a horizontal edge, and of an upright one
const flat = t => { const [a, b, c, d] = t["data-own"].split(" ").map(Number); return Math.hypot(c - a, (d - b) / 0.4); };
const up = t => ownLen(t) / Math.sqrt(1 - 0.4 * 0.4);

const CHECK = {
  "Comparing and ordering integers|0": (c, r) => { const v = r.circles.filter(q => q["data-v"] != null); return [...v.filter(q => !near(num(q.cx), num(r.lines.find(l => l["data-tv"] === q["data-v"]).x1), 0.1)).map(q => "a point off its tick"), ...says(c, ["= " + v.map(q => q["data-v"].replace("-", "−")).join(", "), "Write −3, 2, −5, 0, 4 in ascending order"]), ...want(v.map(q => +q["data-v"]).join() === [-3, 2, -5, 0, 4].sort((a, b) => a - b).join(), "points")]; },
  "Adding and subtracting integers|0": (c, r) => [...jumps(r, 3, -2, "−5", 3 + -5), ...says(c, ["3 + (−5) = 3 − 5 = −2", "3 + (−5) moves 5 to the left"])],
  "Adding and subtracting integers|1": (c, r) => [...jumps(r, -4, 3, "+7", -4 - -7), ...says(c, ["−4 − (−7) = −4 + 7 = 3", "−4 − (−7) moves 7 to the right"])],
  "Adding and subtracting fractions|0": (c, r) => { const bar = i => r.polys.filter(p => (p["data-part"] || "").startsWith(i + "-")), on = i => bar(i).filter(p => p["data-on"] === "1").length;
    return [...want(bar(0).length === 12 && bar(1).length === 12 && on(0) === 8 && on(1) === 9, `shaded ${on(0)}/${bar(0).length} and ${on(1)}/${bar(1).length}`), ...want([...bar(0), ...bar(1)].every(p => within(boxed(pts(p.points)).x1 - boxed(pts(p.points)).x0, 228.3 / 12, 0.03)), "parts of different sizes"), ...labels(r, ["2/3", "3/4"]), ...says(c, [`= ${on(0)}/12 + ${on(1)}/12`, `${on(0) + on(1)}/12`])]; },
  "Expanding brackets|0": (c, r) => { const q = r.polys.map(p => boxed(pts(p.points))); return q.length !== 2 ? [q.length + " parts"] : [...labels(r, ["8x", "12", "2x", "3", "4"]), ...want(near(q[0].x1, q[1].x0) && near(q[0].y0, q[1].y0) && near(q[0].y1, q[1].y1), "the two parts are not side by side"), ...want(num(r.texts.find(t => t.t === "8x").x) < q[0].x1 && num(r.texts.find(t => t.t === "12").x) > q[1].x0, "an area is in the wrong part"), ...says(c, ["4(2x + 3) = 8x + 12", "The two parts are 8x and 12"])]; },
  "Prime factors in index form|0": (c, r) => { const at = t => [num(t.x), num(t.y)], nodes = r.texts.map(t => ({ v: +t.t, at: at(t), k: [] })), nearest = p => nodes.slice().sort((a, b) => dist(a.at, p) - dist(b.at, p))[0];
    r.lines.forEach(l => { const [a, b] = ends(l); nearest(a).k.push(nearest(b)); });
    const inner = nodes.filter(n => n.k.length), leaf = nodes.filter(n => !n.k.length), circled = r.circles.map(q => nearest([num(q.cx), num(q.cy)]));
    const prime = n => n > 1 && ![...Array(n).keys()].slice(2).some(d => n % d === 0);
    return [...want(inner.length === 5 && inner.every(n => n.k.length === 2 && n.k[0].v * n.k[1].v === n.v), "a number is not the product of its branches"), ...want(circled.length === leaf.length && leaf.every(n => circled.includes(n) && prime(n.v)), "the circled numbers are not the primes at the ends"),
      ...want(leaf.reduce((s, n) => s * n.v, 1) === 360 && inner.some(n => n.v === 360), "the circled primes do not multiply to 360"), ...says(c, ["= " + leaf.map(n => n.v).sort((a, b) => a - b).join(" × ")])]; },
  "Perimeter of quadrilaterals|0": (c, r) => { const len = sides(pts(r.polys[0].points)); return [...labels(r, ["6.5 cm"]), ...want(len.every(l => within(l, len[0])), "the rhombus sides are not equal"), ...want(4 * 6.5 === 26, "26"), ...says(c, ["P = 4 × 6.5 = 26 cm"])]; },
  "Perimeter of quadrilaterals|1": (c, r) => { const len = sides(pts(r.polys[0].points)); return [...labels(r, ["9 cm", "5 cm"]), ...want(within(len[0] / len[1], 9 / 5) && within(len[0], len[2]) && within(len[1], len[3]), "the sides are not 9 by 5"), ...says(c, ["P = 2 × (9 + 5) = 28 cm"])]; },
  "Perimeter of quadrilaterals|2": (c, r) => { const len = sides(pts(r.polys[0].points)), s = len.slice().sort((a, b) => a - b); return [...labels(r, ["7 cm", "4 cm"]), ...want(within(s[0], s[1]) && within(s[2], s[3]) && within(s[2] / s[0], 7 / 4), "the sides are not 7, 7, 4, 4"), ...says(c, ["P = 2 × (7 + 4) = 22 cm"])]; },
  "Composite shapes|0": (c, r) => [...composite(c, r, ["10 cm", "5 cm", "4 cm", "3 cm", "6 cm", "8 cm"], [10, 5, 4, 3, 6, 8], 36), ...says(c, ["P = 10 + 5 + 4 + 3 + 6 + 8 = 36 cm", "10 cm by 8 cm rectangle with a 4 cm by 3 cm corner"])],
  "Composite shapes|1": (c, r) => [...composite(c, r, ["12 cm", "4 cm", "a", "b", "5 cm", "9 cm"], [12, 4, 12 - 5, 9 - 4, 5, 9], 42), ...says(c, ["a = 12 − 5 = 7 cm", "b = 9 − 4 = 5 cm", "12 + 4 + 7 + 5 + 5 + 9", "P = 42 cm"])],
  "Rectangles and triangles|0": (c, r) => { const b = r.texts.find(t => t.t === "12 cm"), h = r.texts.find(t => t.t === "5 cm"), hl = r.lines.find(l => l["data-seg"] === "AF"); return !b || !h || !hl ? ["labels or height"] : [...want(within(ownLen(b) / ownLen(h), 12 / 5), "base : height is not 12 : 5"), ...want(near(num(hl.x1), num(hl.x2)), "the height is not perpendicular"), ...says(c, ["A = ½ × 12 × 5 = 30 cm²"])]; },
  "Parallelograms and trapeziums|0": (c, r) => { const L = s => r.texts.find(t => t.t === s); if (!L("9 m") || !L("6 m") || !L("4 m")) return ["labels"]; const u = ownLen(L("9 m")) / 9, q = pts(r.polys[0].points);
    return [...want(within(ownLen(L("6 m")), 6 * u) && within(ownLen(L("4 m")), 4 * u), "9 : 6 : 4 is not to scale"), ...want(near(q[0][1], q[1][1]) && near(q[2][1], q[3][1]), "the parallel sides are not parallel"), ...says(c, ["A = ½ × (9 + 6) × 4 = 30 m²"])]; },
  "Rhombuses and kites|0": (c, r) => { const s = n => ends(r.lines.find(l => l["data-seg"] === n)), [a, c2] = s("AC"), [b, d] = s("BD"), mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    return [...labels(r, ["10 cm", "7 cm"]), ...want(within(dist(a, c2) / dist(b, d), 10 / 7), "the diagonals are not 10 : 7"), ...want(deg(ang(mid(a, c2), a, b), 90) && dist(mid(a, c2), mid(b, d)) < 0.5, "the diagonals do not cross at right angles at their midpoints"), ...says(c, ["A = ½ × 10 × 7 = 35 cm²"])]; },
  "Converting area units|0": (c, r) => { const q = pts(r.polys[0].points); return [...want(r.texts.filter(t => t.t === "100 cm").length === 2, "two sides labelled 100 cm"), ...want(sides(q).every(l => within(l, sides(q)[0])) && corners(q).every(a => deg(a, 90)), "not a square"), ...says(c, ["1 m² = 100 × 100 = 10 000 cm²"])]; },
  "Angles at a point and on a line|0": (c, r) => [...rays(r, [95, 140, 360 - 95 - 140]), ...labels(r, ["95°", "140°", "x°"]), ...says(c, ["x = 360 − 140 − 95 = 125"])],
  "Angles at a point and on a line|1": (c, r) => [...rays(r, [65, 115, 65, 115]), ...labels(r, ["65°", "y°", "z°"]), ...says(c, ["y = 180 − 65 = 115", "z = 65"])],
  "Parallel lines: corresponding and alternate angles|0": (c, r) => [...angles(r, [["P.bl", 72], ["Q.bl", 72], ["Q.tr", 72]]), ...labels(r, ["72°", "a", "b"]), ...says(c, ["a = 72°", "b = 72°", "corresponding to 72°"])],
  "Co-interior angles|0": (c, r) => [...angles(r, [["P.bl", 72], ["Q.tl", 180 - 72]]), ...labels(r, ["72°", "x"]), ...says(c, ["x = 180° − 72° = 108°"])],
  "Dot plots and stem-and-leaf plots|0": (c, r) => { const v = r.rows.slice(1).flatMap(([s, l]) => l.split(" ").map(d => +s * 10 + +d)); return [...want(v.join() === "14,16,20,23,28,35", "values " + v), ...want(r.caption === "Key: 1 | 4 = 14", "key " + r.caption), ...says(c, [`The plot shows ${v.length} values: ${v.join(", ")}`])]; },
  "Column graphs|0": (c, r) => { const h = r.polys.map(p => { const b = boxed(pts(p.points)); return b.y1 - b.y0; }); return [...want(h.length === 3 && [12, 8, 6].every((v, i) => within(h[i] / h[0], v / 12, 0.005)), "column heights " + h), ...want(near(h[0], -num(r.lines.find(l => l["data-gv"] === "12").y1), 0.1), "the first column is not at 12"), ...labels(r, ["Apple", "Banana", "Pear"]), ...says(c, ["12 + 8 + 6 = 26", "12 − 8 = 4"])]; },
  "Sector graphs|0": (c, r) => { const a = r.paths.filter(p => p["data-sec"] != null).map(p => { const q = pathPts(p.d), at = v => Math.atan2(v[1], v[0]) * 180 / Math.PI; return cyc(at(q[2]) - at(q[1])); });
    return [...want(a.length === 3 && [162, 108, 90].every((v, i) => deg(a[i], v)), "sector angles " + a.map(v => v.toFixed(1))), ...labels(r, ["Walk", "Bus 108°", "Car"]), ...want([18, 12, 10].map(k => k * 360 / 40).join() === "162,108,90", "angles"), ...says(c, ["18 walk, 12 take the bus, 10 come by car", "Walk: 18 × 9° = 162°", "Bus: 12 × 9° = 108°", "Car: 10 × 9° = 90°"])]; },
  "Pythagoras' theorem|0": (c, r) => [...triSides(c, r, ["20 cm", "21 cm", "c"], [20, 21, 29]), ...says(c, ["c² = 21² + 20²", "c = √841 = 29 cm"])],
  "Finding a shorter side|0": (c, r) => [...triSides(c, r, ["5 m", "a", "13 m"], [5, 12, 13]), ...says(c, ["a² = 13² − 5²", "a = √144 = 12 m", "The hypotenuse, 13 m, is known"])],
  "Parts of a circle|0": (c, r) => { const rad = r.lines.find(l => l["data-radius"] != null), d = r.lines.find(l => l["data-diam"] != null); return [...labels(r, ["4 cm", "diameter 8 cm", "O"]), ...want(within(dist(...ends(d)), 2 * dist(...ends(rad))), "diameter is not 2 radii"), ...says(c, ["2 × 4 = 8 cm", "The radius is 4 cm"])]; },
  "Area of a circle|0": (c, r) => { const rad = r.lines.find(l => l["data-radius"] != null); return [...labels(r, ["6 cm", "O"]), ...want(within(dist(...ends(rad)), 80), "the radius does not reach the circle"), ...says(c, ["A = π × 6² = 36π cm²"])]; },
  "Sectors and semicircles|0": (c, r) => { const p = r.paths.find(q => q["data-ang"]), q = pathPts(p.d); return [...want(p["data-ang"] === "90" && deg(ang(q[0], q[1], q[2]), 90) && within(dist(q[0], q[1]), dist(q[0], q[2])), "not a quarter circle"), ...want(r.texts.filter(t => t.t === "6 cm").length === 2, "two radii of 6 cm"), ...says(c, ["A quarter circle", "¼ × π × 6²", "6 + 6 = 12"])]; },
  "Volume of a prism|0": (c, r) => { const L = s => r.texts.find(t => t.t === s); if (!L("8 cm") || !L("3 cm") || !L("10 cm")) return ["labels"]; const u = flat(L("8 cm")) / 8; return [...want(within(up(L("3 cm")), 3 * u) && within(flat(L("10 cm")), 10 * u), "8 : 3 : 10 is not to scale"), ...says(c, ["A = ½ × 8 × 3 = 12 cm²", "V = 12 × 10 = 120 cm³"])]; },
  "Rectangular prisms and cubes|0": (c, r) => { const L = s => r.texts.find(t => t.t === s); if (!L("6 cm") || !L("4 cm") || !L("3 cm")) return ["labels"]; const u = flat(L("6 cm")) / 6; return [...want(within(flat(L("4 cm")), 4 * u) && within(up(L("3 cm")), 3 * u), "6 : 4 : 3 is not to scale"), ...says(c, ["V = 6 × 4 × 3 = 72 cm³", "6 × 4 cubes", "3 layers"])]; },
  "Cylinders|0": (c, r) => { const L = s => r.texts.find(t => t.t === s); if (!L("3 cm") || !L("10 cm")) return ["labels"]; return [...want(within(up(L("10 cm")) / ownLen(L("3 cm")), 10 / 3), "radius : height is not 3 : 10"), ...says(c, ["Radius 3 cm, height 10 cm", "V = π × 9 × 10 = 90π cm³"])]; },
  "Dividing in a given ratio|0": (c, r) => { const part = r.polys.map(p => ({ k: p.class, w: boxed(pts(p.points)).x1 - boxed(pts(p.points)).x0 })), n2 = part.filter(p => p.k === "fc1").length, n3 = part.filter(p => p.k === "fc2").length;
    return [...want(part.length === 5 && part.every(p => near(p.w, part[0].w)) && n2 === 2 && n3 === 3, "not 5 equal parts, 2 and 3"), ...want(r.texts.filter(t => t.t === "$12").length === 5, "each part $12"), ...labels(r, ["$60", "$24", "$36"]), ...says(c, ["$60 in 5 equal parts of $12: 2 parts and 3 parts", "Shares: $24 and $36"])]; },
  "Distance–time graphs|0": (c, r) => { const q = r.circles.filter(x => x["data-ser"] != null).map(x => ({ x: +x["data-x"], y: +x["data-y"], cx: num(x.cx), cy: num(x.cy) })); if (j(q.map(p => [p.x, p.y])) !== j([[0, 0], [2, 120], [3, 120], [5, 180]])) return ["points " + j(q)];
    const sx = q[3].cx / 5, sy = q[3].cy / 180, sp = [1, 2, 3].map(i => (q[i].y - q[i - 1].y) / (q[i].x - q[i - 1].x));
    return [...want(q.every(p => near(p.cx, p.x * sx, 0.1) && near(p.cy, p.y * sy, 0.1)), "a point off its value"), ...want(j(sp) === j([60, 0, 30]), "speeds " + sp), ...says(c, ["120 ÷ 2 = 60 km/h", "0 km/h for 1 hour", "60 ÷ 2 = 30 km/h", "Flat from 2 h to 3 h", "180 km from home"])]; },
  "Outliers|0": (c, r) => { const v = r.circles.filter(q => q["data-v"] != null).map(q => +q["data-v"]).sort((a, b) => a - b); return [...want(v.join() === "3,4,4,5,14", "dots " + v), ...labels(r, ["Score"]), ...says(c, [v.join(", "), "14 is an outlier", "mean = 30 ÷ 5 = 6", "median = 4"])]; },
  "The Cartesian plane|0": (c, r) => { const g = r.circles.filter(q => q["data-at"]).map(q => ({ at: q["data-at"].split(" ").map(Number), pos: [num(q.cx), num(q.cy)] })); if (g.length !== 4) return [g.length + " points"];
    const t = cardText(c), quad = ([x, y]) => x > 0 && y > 0 ? "first" : x < 0 && y > 0 ? "second" : x < 0 && y < 0 ? "third" : "fourth";
    return g.flatMap((p, i) => { const n = "ABCD"[i], f = v => (v < 0 ? "−" : "") + Math.abs(v), lab = r.texts.find(q => q.t === n);
      return [...want(near(p.pos[0], p.at[0] * 30) && near(p.pos[1], -p.at[1] * 30), n + " is off its coordinates"), ...want(lab && dist([num(lab.x), num(lab.y)], p.pos) < 18, n + " is not labelled at its point"), ...want(t.includes(`${n}(${f(p.at[0])}, ${f(p.at[1])}): ${quad(p.at)} quadrant`), n + ": the point or its quadrant is not the example's")]; }); },
  "Tables of values|0": (c, r) => [...table(r, [["x", "0", "1", "2", "3"], ["y", "1", "3", "5", "7"]]), ...want([0, 1, 2, 3].every(x => +r.rows[1][x + 1] === 2 * x + 1), "not y = 2x + 1"), ...says(c, ["x = 3: y = 2 × 3 + 1 = 7"])],
  "Tables of values|1": (c, r) => { const l = r.lines.find(q => q["data-eq"]), g = r.circles.filter(q => q["data-at"]).map(q => q["data-at"].split(" ").map(Number)); if (!l) return ["no line"];
    return [...want(l["data-eq"] === "2 1" && ends(l).every(([x, y]) => near(-y / 30, 2 * x / 30 + 1, 0.01)), "the line is not y = 2x + 1"), ...want(j(g) === j([[0, 1], [1, 3], [2, 5], [3, 7]]), "the points are not those of the table: " + j(g)), ...labels(r, ["y = 2x + 1"]), ...says(c, ["y = 2x + 1"])]; },
  "Rules from patterns|0": (c, r) => [...table(r, [["Step n", "1", "2", "3", "4"], ["Matchsticks m", "4", "7", "10", "13"]]), ...want(r.rows[1].slice(1).every((m, i) => +m === 3 * (i + 1) + 1), "not m = 3n + 1"), ...says(c, ["m = 3n + 1", "m goes up by 3"])],
  "Mean from a frequency table|0": (c, r) => { const rows = r.rows.slice(1, -1).map(q => q.map(Number)); return [...table(r, [["Goals", "Games", "Goals × games"], ["0", "1", "0"], ["1", "4", "4"], ["2", "3", "6"], ["3", "2", "6"], ["Total", "10", "16"]]), ...want(rows.every(([g, k, p]) => g * k === p) && rows.reduce((s, q) => s + q[1], 0) === 10 && rows.reduce((s, q) => s + q[2], 0) === 16, "the table does not add up"), ...want(r.caption === "Goals in 10 games", "caption"), ...says(c, [rows.map(q => q[2]).join(" + ") + " = 16", rows.map(q => q[1]).join(" + ") + " = 10", "16 ÷ 10 = 1.6 goals"])]; },
  "Listing outcomes|0": (c, r) => { const cells = r.rows.slice(1).map(q => q.slice(1).map(Number)), all = cells.flat(); return [...want(all.length === 36 && cells.every((q, i) => q.every((v, k) => v === i + k + 2)) && r.rows[0].slice(1).join() === "1,2,3,4,5,6", "not the 36 totals"), ...want(all.filter(v => v === 9).length === 4, "not four 9s"), ...says(c, ["6 × 6 = 36", "There are 4", "P(total 9) = 4/36"])]; },
  "Venn diagrams and two-way tables|0": (c, r) => { const v = ["ra", "rb", "rab", "rout"].map(n => num((r.texts.find(t => t["data-role"] === n) || { t: "" }).t)), [a, b, ab, out] = v; return [...want(j(v) === j([12, 8, 4, 6]) && a + b + ab + out === 30, "Venn numbers " + v), ...labels(r, ["Art", "Band"]), ...want(a + ab === 16 && b + ab === 12, "16 do Art, 12 do Band"), ...says(c, ["16 do Art, 12 do Band and 4 do both", "P(Art) = 16/30 = 8/15", "P(both) = 4/30 = 2/15", "30 − 12 − 4 − 8 = 6"])]; },
  "Venn diagrams and two-way tables|1": (c, r) => { const n = (i, k) => num((r.texts.find(t => t["data-role"] === `c${i}-${k}`) || { t: "" }).t), T = [0, 1, 2].map(i => [0, 1, 2].map(k => n(i, k))); return [...want(j(T) === j([[4, 12, 16], [8, 6, 14], [12, 18, 30]]), "table " + j(T)), ...want(T.every(q => q[0] + q[1] === q[2]) && [0, 1, 2].every(k => T[0][k] + T[1][k] === T[2][k]), "the table does not add up"), ...labels(r, ["Art", "No art", "Band", "No band", "Total"]), ...says(c, ["The same 30 students in two ways"])]; },
  "Angle sum of a triangle|0": (c, r) => [...angles(r, [["v0", 52], ["v1", 180 - 52 - 71], ["v2", 71], ["x1", 52 + 71]]), ...labels(r, ["52°", "x", "71°", "y"]), ...says(c, ["x = 180° − 52° − 71° = 57°", "y = 52° + 71° = 123°"])],
  "Angle sum of a quadrilateral|0": (c, r) => { const q = pts(r.polys[0].points); return [...want(q.length === 4 && r.lines.filter(l => l["data-diag"]).length === 1, "not a quadrilateral with one diagonal"), ...want(deg(corners(q)[0], 90) && deg(corners(q).reduce((a, b) => a + b, 0), 360), "the right angle or the angle sum"), ...says(c, ["One diagonal makes two triangles: 2 × 180° = 360°"])]; },
  "Angles of polygons|0": (c, r) => { const q = pts(r.polys[0].points), d = r.lines.filter(l => l["data-diag"]).map(l => l["data-diag"]); return [...want(q.length === 6 && sides(q).every(l => within(l, sides(q)[0])) && corners(q).every(a => deg(a, 120)), "not a regular hexagon"), ...want(d.join() === "0-2,0-3,0-4", "the diagonals do not make 4 triangles from one corner: " + d), ...says(c, ["6 sides, 4 triangles: 6 − 2 = 4", "(6 − 2) × 180° = 720°"])]; },
  "Special triangles and quadrilaterals|0": (c, r) => { const q = pts(r.polys[0].points), len = sides(q); return [...angles(r, [["v0", 70], ["v1", 70], ["v2", 40]]), ...want(within(len[1], len[2]) && r.lines.filter(l => l["data-tick"]).map(l => l["data-tick"]).join() === "s1,s2", "the two equal sides"), ...labels(r, ["x", "40°"]), ...says(c, ["x = (180° − 40°) ÷ 2 = 70°"])]; },
};
const checkFig = (f, r) => { const fn = CHECK[f.key]; try { return fn ? fn(f.x.c, r) : ["no check for this figure"]; } catch (e) { return ["the check stopped: " + e.message]; } };
{ const bad = R.flatMap(f => checkFig(f, f.r).map(m => f.key + ": " + m));
  ok(Object.keys(CHECK).length === 45 && R.length === 45 && R.every(f => CHECK[f.key]) && !bad.length, "diagram = example: the numbers and labels read from the drawn SVG or table of all 45 figures equal the worked example, step box or caption of the same card (number lines, shaded bars, areas, factor tree, sides to scale within 2% and angles within 0.7°, composite shapes 36 and 42, parallel lines, stem-and-leaf, columns, sectors 162/108/90, right-angled triangles, quarter circle, solids, bar model, distance–time graph, dot plot, points and quadrants, table and line y = 2x + 1, matchsticks, goals, dice totals, Venn and two-way table)" + (bad.length ? " — " + bad.slice(0, 6).join(" | ") : "")); }

// ---- step boxes
const steps = c => { const b = /<div class="stepbox"><div class="steph">Step by step: ([^<]*)<\/div><ol class="steps">([\s\S]*)<\/ol><\/div>/.exec(c.detail); return b ? { title: b[1].replace(/&nbsp;/g, " ").replace(/&lt;/g, "<"), n: (b[2].match(/<li>/g) || []).length, li: [...b[2].matchAll(/<li>([^<]*)<div class="sm">((?:[^<]|<br>)*)<\/div><\/li>/g)].map(m => ({ w: m[1].trim(), m: m[2].split("<br>").map(s => s.replace(/&nbsp;/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">")) })) } : null; };
const stepProblems = cards => { const pr = []; cards.forEach(x => { const s = steps(x.c); if (!s) return pr.push(x.c.title + ": no step box"); if (s.li.length < 3 || s.li.length > 6 || s.li.length !== s.n) pr.push(`${x.c.title}: ${s.li.length} of ${s.n} steps`);
    s.li.forEach((l, i) => { if (!l.w || !/[A-Za-z]{3}/.test(l.w) || !l.m.join("").trim()) pr.push(`${x.c.title}: step ${i + 1} has no words or no maths`); l.m.forEach(m => { if (m.length > 31) pr.push(`${x.c.title}: step ${i + 1}: a line of maths of ${m.length} characters`); }); }); }); return pr; };
ok(withSteps.length === 26 && !stepProblems(withSteps).length, "the 26 step boxes: 3 to 6 steps, words and maths in each step, no line of maths longer than 31 characters" + (stepProblems(withSteps).length ? " — " + stepProblems(withSteps).slice(0, 4).join("; ") : ""));

// ---- no example (worked or step by step) is a question of the Stage 4 bank or of the other banks
const squash = s => s.replace(/<[^>]+>/g, "").replace(/&nbsp;/g, "").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/\s+/g, "").replace(/[−–]/g, "-").toLowerCase();
const examples = c => { const out = []; const s = steps(c); if (s) out.push(s.title); [...c.detail.matchAll(/<div class="worked">([\s\S]*?)<\/div>/g)].forEach(m => m[1].replace(/<!--fig\d+-->/g, "").split("\n\n").forEach(p => { const first = p.split("\n")[0]; if (first) out.push(first.replace(/:$/, "")); })); return out; };
const POOL = [...app.units.flatMap(u => u.questionPool.map(q => q.q)), ...app.Y9.flatMap(c => c.questionPool.map(q => q.q)), ...app.ASSESSMENT.map(q => q.q),
  ...fs.readdirSync(path.join(ROOT, "content")).filter(f => f.endsWith(".js") && f !== "s4.js").flatMap(f => [...fs.readFileSync(path.join(ROOT, "content", f), "utf8").matchAll(/"q":\s*("(?:[^"\\]|\\.)*")/g)].map(m => JSON.parse(m[1])))].map(squash);
const practice = cards => { const pr = []; cards.forEach(x => examples(x.c).forEach(e => { const t = squash(e); if (t.length < 8 || !/\d/.test(t)) return; const problem = (t.match(/\d+(\.\d+)?/g).length > 1 || t.length >= 25);   // a short label with one number ("Radius 6 cm") is a heading, not a problem
    if (POOL.some(q => (problem && q.includes(t)) || (q.length >= 8 && t.includes(q)))) pr.push(`${x.c.title}: "${e.slice(0, 50)}" is a question of a bank`); })); return [...new Set(pr)]; };
// an example that is a question of a bank and is kept: main's card already had it, and the approved text keeps it (for the owner to decide)
const KNOWN_PRACTICE = ['Percentage increase and decrease: "From $50 to $65"'];
{ const flagged = practice(CH), extra = flagged.filter(m => !KNOWN_PRACTICE.some(k => m.startsWith(k)));
  ok(KNOWN_PRACTICE.every(k => flagged.some(m => m.startsWith(k))), "KNOWN_PRACTICE lists only examples that are still a question of a bank (empty it when the example is changed): " + KNOWN_PRACTICE.join("; "));
  ok(POOL.length > 2500 && !extra.length, `no example (worked or step by step) of the 55 cards is one of the ${POOL.length} questions of the banks (Stage 4, the other courses, the tests), apart from the KNOWN_PRACTICE list` + (extra.length ? " — " + extra.slice(0, 6).join("; ") : "")); }

// ---- videos
const VIDRE = /<a class="vid" href="([^"]*)" target="_blank" rel="noopener"><span aria-hidden="true">▶<\/span><span><b>([^<]*)<\/b><small>([^<]*?) · (\d+):(\d\d) · optional, opens YouTube<\/small><\/span><\/a>$/;
const vids = cards => cards.map(x => { const m = VIDRE.exec(x.c.detail); return m ? { u: x.u, href: m[1], title: m[2], ch: m[3], sec: +m[4] * 60 + +m[5] } : { u: x.u, bad: true }; });
const vidProblems = (cards, all, taken) => { const pr = [], v = vids(cards); v.forEach(x => { if (x.bad) return pr.push("unit " + x.u + ": a link that is not in the usual form"); const m = /^https:\/\/www\.youtube\.com\/watch\?v=([A-Za-z0-9_-]{11})$/.exec(x.href); if (!m) pr.push(`unit ${x.u}: address ${x.href}`);
    if (!x.title.trim()) pr.push("no title"); if (!["Eddie Woo", "Khan Academy"].includes(x.ch)) pr.push(`unit ${x.u}: channel ${x.ch}`); if (!(x.sec > 0 && x.sec <= 600)) pr.push(`unit ${x.u}: length ${x.sec} s`); });
  const ids = v.filter(x => !x.bad).map(x => x.href.slice(-11)); if (new Set(ids).size !== ids.length) pr.push("an ID twice"); if (ids.some(i => taken.includes(i))) pr.push("an ID that is in content/y10.js or index.html"); if (all.some(c => /<iframe|<embed|<object/i.test(c.detail))) pr.push("an embedded player"); return pr; };
const idsIn = s => [...s.matchAll(/watch\?v=([A-Za-z0-9_-]{11})/g)].map(m => m[1]);
const html0 = fs.readFileSync(file, "utf8"), Y10IDS = idsIn(fs.readFileSync(path.join(ROOT, "content", "y10.js"), "utf8")), Y9IDS = idsIn(html0), TAKEN = [...Y10IDS, ...Y9IDS];
{ const p = vidProblems(withVid, ALL.map(x => x.c), TAKEN);
  ok(withVid.length === 18 && !p.length, "18 videos: https://www.youtube.com/watch?v= and 11 characters, target=\"_blank\", rel=\"noopener\", a title, channel Eddie Woo or Khan Academy, at most 10:00, the word \"optional\", no ID twice, none in content/y10.js or index.html, no iframe in any card" + (p.length ? " — " + p.slice(0, 4).join("; ") : "")); }
ok(Y10IDS.length >= 22 && Y9IDS.length >= 18, `content/y10.js (${Y10IDS.length}) and index.html (${Y9IDS.length}) have their video IDs to compare with`);

// ---- bad input: nothing drawn, no error
const tryFig = f => { try { return { html: app.renderFig(clone(f)) }; } catch (e) { return { err: e }; } };
const figOf = key => clone(FIGS.find(f => f.key === key).fig);
const treeF = figOf("Prime factors in index form|0"), barF = figOf("Dividing in a given ratio|0"), sectF = figOf("Sectors and semicircles|0"), areaF = figOf("Expanding brackets|0");
[["ftree: no tree", { ...treeF, tree: undefined }], ["ftree: a tree with one branch", { ...treeF, tree: [6, 2] }], ["ftree: a tree that is a number", { ...treeF, tree: 6 }],
  ["bar: groups that do not add up to n", { ...barF, groups: [{ n: 2 }, { n: 2 }] }], ["bar: no groups", { ...barF, groups: undefined }], ["bar: n = 0", { ...barF, n: 0, groups: [] }],
  ["sect: angle 0", { ...sectF, ang: 0 }], ["sect: angle 360", { ...sectF, ang: 360 }], ["sect: angle as a word", { ...sectF, ang: "x" }], ["sect: no r", { ...sectF, r: undefined }],
  ["area, 2 cells: no h", { ...areaF, h: undefined }], ["area, 2 cells: h = 0", { ...areaF, h: 0 }], ["area, 2 cells: r = 0", { ...areaF, r: 0 }], ["area, 2 cells: no c", { ...areaF, c: undefined }]]
  .forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && !/<svg|<figure/.test(r.html || ""), `bad input, ${nm}: no error, nothing drawn`); });
ok([treeF, barF, sectF, areaF].every(f => /<svg/.test(app.renderFig(clone(f)))), "the good figures of the 4 new forms are drawn");

// ---- deliberate faults: every one is caught
const fig = key => R.find(f => f.key === key);
const figFault = (name, key, mutate) => { const f = fig(key), g = clone(f.fig); mutate(g); ok(checkFig(f, read(g)).length > 0, "deliberate fault: " + name + " is caught"); };
figFault("a factor tree number that is not the product of its branches", "Prime factors in index form|0", g => { g.tree[1][1] = [4, 2, 3]; });
figFault("a bar model with the wrong split", "Dividing in a given ratio|0", g => { g.groups = [{ n: 3, l: "$24" }, { n: 2, l: "$36" }]; });
figFault("a composite shape with a side out of scale", "Composite shapes|1", g => { g.pts[2] = [12, 3]; g.pts[3] = [5, 3]; });
figFault("a wrong point on the distance–time graph", "Distance–time graphs|0", g => { g.series[0].pts[2] = [4, 120]; });
figFault("a wrong cell in the dice table", "Listing outcomes|0", g => { g.rows[2][3] = "9"; });
figFault("a Venn number that changes the total", "Venn diagrams and two-way tables|0", g => { g.n.ab = 5; });
figFault("a shaded part too many", "Adding and subtracting fractions|0", g => { g.models[0].shade = 9; });
figFault("a sector with the wrong angle", "Sector graphs|0", g => { g.vals = [18, 10, 12]; });
{ const r = fig("Cylinders|0").r; ok(genProblems({ key: "fault" }, { ...r, vb: [r.vb[0], r.vb[1], 400, r.vb[3]] }).length > 0, "deliberate fault: a figure wider than 312 units is caught");
  ok(genProblems({ key: "fault" }, { ...r, texts: [...r.texts, { ...r.texts[0] }] }).length > 0, "deliberate fault: a label on top of another label is caught");
  ok(genProblems({ key: "fault" }, { ...r, alt: "" }).length > 0, "deliberate fault: a figure without alt text is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/(<li>[^<]*<div class="sm">)([^<]*)/, "$1x = 1234567890123456789012345678901234567890"); ok(stepProblems([x]).length > 0, "deliberate fault: a line of maths of more than 31 characters is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<li>[^<]*<div class="sm">[^<]*(?:<br>[^<]*)*<\/div><\/li>/g, ""); ok(stepProblems([x]).length > 0, "deliberate fault: a step box with no steps is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<div class="worked">[^\n<]*/, '<div class="worked">' + app.units[0].questionPool[0].q); ok(practice([x]).length > 0, "deliberate fault: a worked example that is a Practice question is caught"); }
{ const a = clone(withVid[0]), b = clone(withVid[1]); b.c.detail = b.c.detail.replace(/v=[A-Za-z0-9_-]{11}/, a.c.detail.match(/v=[A-Za-z0-9_-]{11}/)[0]); ok(vidProblems([a, b], [a.c, b.c], TAKEN).length > 0, "deliberate fault: a video ID used twice is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/v=[A-Za-z0-9_-]{11}/, "v=" + Y10IDS[0]); ok(vidProblems([x], [x.c], TAKEN).length > 0, "deliberate fault: a video that is also in content/y10.js is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/ · (\d+):(\d\d) · /, " · 12:30 · "); ok(vidProblems([x], [x.c], TAKEN).length > 0, "deliberate fault: a video longer than 10:00 is caught"); }
done();
