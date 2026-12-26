// Stage 2 Summary cards (s2-summary-cards): the 74 cards of tests/s2-cards.jsonl (72 improved, 2 new), read back from the real app code of index.html (buildSummary, renderFig) with content/s2.js loaded.
//   - the 74 cards of content/s2.js equal the file (icon, title, summary, detail, figs); the 2 "isNew" cards are the last of units 11 and 17; the other 15 cards equal main; 89 cards, 23 units; the 506 questions and their IDs equal main
//   - counts: 57 cards with a diagram (72 figures; 67 need "H", 5 need "R"), 17 step boxes, no video link
//   - every <!--figN--> has its figure and every figure its place; buildSummary leaves no "<!--fig" in the page
//   - diagram = example: numbers and labels are read back from the drawn SVG or table and compared with the worked example, step box or caption of the same card
//   - all figures: at most 312 units wide, everything inside the viewBox, no NaN, no label on another, alt text (tables: a caption or headings)
//   - step boxes (3 to 6 steps, words and maths, no line over 31 characters); no example is a question of the same Stage 2 unit or of another bank
//   - bad input for dots, tally, balance, compass and solids: nothing drawn, no error; deliberate faults
// A page without figDots (main before this PR) passes with "nothing to check".
// Usage: node s2-cards.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figDots/.test(CODE) || !fs.existsSync(path.join(__dirname, "s2-cards.jsonl"))) { ok(true, "this index.html has no dots figure yet (main before s2-summary-cards): nothing to check"); done(); }

const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code, content) {
  const els = {}, document = { getElementById: id => els[id] || (els[id] = mk(id)), querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,buildSummary,registerCourseContent,courseById,useCourse,get CHAPTERS(){return CHAPTERS},Y9:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
  app.els = els;
  new Function("registerCourseContent", content)(app.registerCourseContent); app.useCourse(app.courseById("s2")); app.units = app.CHAPTERS;
  return app;
}
const app = load(CODE, fs.readFileSync(path.join(ROOT, "content", "s2.js"), "utf8"));
const clone = o => JSON.parse(JSON.stringify(o));
const j = o => JSON.stringify(o);
// thousands are written with a narrow no-break space; text is compared with plain spaces
const norm = s => String(s).replace(/&nbsp;|[\u00a0\u202f]/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
const DATA = fs.readFileSync(path.join(__dirname, "s2-cards.jsonl"), "utf8").trim().split("\n").map(l => JSON.parse(l));
const cardsOf = A => A.units.flatMap(u => u.concepts.map((k, i) => ({ u: u.id, i, c: k })));
const ALL = cardsOf(app);
const find = (u, title) => ALL.find(x => x.u === u && x.c.title === title);
const gitShow = rel => { for (const ref of ["origin/main", "main"]) { try { return execSync(`git show ${ref}:${rel}`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {} } return null; };

// ---- the 74 cards equal the file; the new cards are the last of units 11 and 17; the other 15 equal main; the questions equal main
ok(DATA.length === 74 && DATA.filter(d => d.isNew).length === 2, "tests/s2-cards.jsonl: 74 cards, 2 of them new");
{ const bad = []; DATA.forEach(d => { const x = find(d.unit, d.title); if (!x) return bad.push("missing: " + d.title);
    const want = { icon: d.icon, title: d.title, summary: d.summary, detail: d.detail }; if (d.figs) want.figs = d.figs;
    if (j(x.c) !== j(want)) bad.push("differs: " + d.title); });
  ok(!bad.length, "the 74 cards in content/s2.js equal tests/s2-cards.jsonl (icon, title, summary, detail, figs)" + (bad.length ? " — " + bad.slice(0, 4).join("; ") : "")); }
{ const lasts = [11, 17].map(u => [u, app.units[u - 1].concepts.slice(-1)[0].title]);
  ok(j(lasts) === j([[11, "Reading a ruler"], [17, "Counting cubes in a model"]]) && j(DATA.filter(d => d.isNew).map(d => [d.unit, d.title])) === j(lasts), "the new cards are the last cards of units 11 and 17: " + lasts.map(l => l[1]).join(", ")); }
const mainHtml = gitShow("index.html"), mainS2 = gitShow("content/s2.js");
const MAIN = mainHtml && mainS2 ? load(script(mainHtml), mainS2) : null, MAINC = MAIN ? cardsOf(MAIN) : [];
ok(!!MAIN, "main's index.html and content/s2.js can be read with git");
{ const inFile = new Set(DATA.map(d => d.unit + "|" + d.title)), rest = ALL.filter(x => !inFile.has(x.u + "|" + x.c.title)), bad = rest.filter(x => { const m = MAINC.find(y => y.u === x.u && y.c.title === x.c.title); return !m || j(m.c) !== j(x.c); });
  ok(ALL.length === 89 && app.units.length === 23 && rest.length === 15 && !bad.length, `${ALL.length} cards in ${app.units.length} units; the other ${rest.length} cards equal main` + (bad.length ? " — differ: " + bad.map(x => x.c.title).join("; ") : "")); }
{ const q = A => A.units.map(u => u.questionPool.map(x => ({ ...x }))), ids = A => A.units.flatMap(u => u.questionPool.map(x => x.id));
  ok(!!MAIN && ids(app).length === 506 && j(ids(app)) === j(ids(MAIN)) && j(q(app)) === j(q(MAIN)), "the " + ids(app).length + " questions and their IDs equal main"); }

// ---- counts and places
const CH = DATA.map(d => find(d.unit, d.title));
const FIGS = CH.flatMap(x => (x.c.figs || []).map((f, i) => ({ x, i, fig: f, key: norm(x.c.title) + "|" + i })));
const withFigs = CH.filter(x => x.c.figs), withSteps = CH.filter(x => /class="stepbox"/.test(x.c.detail));
ok(withFigs.length === 57 && FIGS.length === 72 && withSteps.length === 17 && ALL.filter(x => x.c.figs).length === 57 && !ALL.some(x => /class="vid"|<iframe|youtube/i.test(x.c.detail)), `counts: ${withFigs.length} cards with a diagram (${FIGS.length} figures); ${withSteps.length} step boxes; no video link`);
{ const n = {}; FIGS.forEach(f => n[f.fig.t] = (n[f.fig.t] || 0) + 1);
  const want = { fraction: 12, squares: 9, polygon: 9, angpoint: 8, numberline: 7, freqtable: 5, dots: 2, gridmap: 2, clock: 2, solids: 2, net: 2, cubes: 2, cmp: 1, ruler: 1, compass: 1, jug: 1, dial: 1, balance: 1, tally: 1, column: 1, picture: 1, dotplot: 1 };
  ok(Object.keys(n).length === Object.keys(want).length && Object.entries(want).every(([t, k]) => n[t] === k), "figures by type: " + Object.entries(n).map(([t, k]) => k + " " + t).join(", ")); }
{ const R_ = ["Opposite faces of a cube|0", "Counting cubes in a model|0", "Reading a measuring jug|0", "Reading a scale dial|0", "Dot plots|0"];
  const r = FIGS.filter(f => f.fig.need === "R").map(f => f.key), h = FIGS.filter(f => f.fig.need === "H");
  ok(h.length === 67 && j(r.slice().sort()) === j(R_.slice().sort()), `${h.length} figures have need "H"; ${r.length} have need "R" (the example cannot be read without them): ${r.join(", ")}`); }
const pageOf = c => { app.buildSummary({ concepts: [c], formulas: [] }); return app.els.tabSummary.innerHTML; };
{ const bad = []; withFigs.forEach(x => { const c = x.c, ph = [...c.detail.matchAll(/<!--fig(\d+)-->/g)].map(m => +m[1]);
    if (ph.join() !== c.figs.map((_, i) => i).join()) bad.push(c.title + ": places " + ph);
    const html = pageOf(c); if (/<!--fig/.test(html)) bad.push(c.title + ": <!--fig left in the page");
    let last = -1; c.figs.forEach((f, i) => { const at = html.indexOf(app.renderFig(clone(f)), last + 1); if (at < 0) bad.push(`${c.title}: figure ${i} is not drawn in its place`); last = at; }); });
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
{ const bad = R.flatMap(f => genProblems(f, f.r)); ok(R.length === 72 && !bad.length, "all 72 figures: at most 312 units wide, every mark and label inside the viewBox, no NaN, no label on top of another, text at least 14 units, alt text (tables: caption or headings)" + (bad.length ? " — " + bad.slice(0, 5).join("; ") : "")); }

// ---- diagram = example: one check for each figure; a check returns the list of what is wrong
const boxed = q => ({ x0: Math.min(...q.map(a => a[0])), x1: Math.max(...q.map(a => a[0])), y0: Math.min(...q.map(a => a[1])), y1: Math.max(...q.map(a => a[1])) });
const says = (c, list) => { const t = cardText(c); return list.filter(s => !t.includes(norm(s))).map(s => `the card does not say "${s}"`); };
const want = (cond, msg) => cond ? [] : [msg];
const labels = (r, list) => { const have = r.texts.map(t => norm(t.t)); return list.filter(l => { const i = have.indexOf(norm(l)); if (i < 0) return true; have.splice(i, 1); return false; }).map(l => `the figure has no label "${l}"`); };
const table = (r, rows) => want(j(r.rows.map(a => a.map(norm))) === j(rows), "the table is " + j(r.rows));
const inPoly = (p, q) => { let c = false; for (let i = 0, k = q.length - 1; i < q.length; k = i++) if ((q[i][1] > p[1]) !== (q[k][1] > p[1]) && p[0] < (q[k][0] - q[i][0]) * (p[1] - q[i][1]) / (q[k][1] - q[i][1]) + q[i][0]) c = !c; return c; };
// number lines
const tickX = (r, k) => num(r.lines.filter(l => l["data-tv"] != null)[k].x1);
const ticks = (r, n) => { const t = r.lines.filter(l => l["data-tv"] != null).map(l => num(l.x1)); return want(t.length === n && t.every((x, i) => !i || near(x - t[i - 1], t[1] - t[0], 0.11)), `not ${n} evenly spaced ticks: ${t.length}`); };
const textAt = (r, l, x) => { const t = r.texts.find(q => norm(q.t) === l); return want(!!t && near(num(t.x), x, 0.11), `"${l}" is not at its tick`); };
const dotAt = (r, k) => { const d = r.circles.filter(q => q["data-npt"] != null); return want(d.some(q => near(num(q.cx), tickX(r, k), 0.11)), "no dot at tick " + k); };
const jumpsAt = (r, list) => { const J = r.paths.filter(p => p["data-jump"] != null), got = J.map(p => { const q = pathPts(p.d); return [q[0][0], q[q.length - 1][0]]; });
  return [...want(J.length === list.length && list.every(([a, b], i) => near(got[i][0], tickX(r, a), 0.11) && near(got[i][1], tickX(r, b), 0.11)), "the jumps are " + j(got)), ...labels(r, list.map(l => l[2]))]; };
// fraction models: [parts, shaded] for each model; bars and grids read from their polygons, circles from their sectors
const models = (r, list) => { const pr = []; list.forEach(([parts, on], i) => { const b = [...r.polys, ...r.paths].filter(p => (p["data-part"] || "").startsWith(i + "-")), k = b.filter(p => p["data-on"] === "1").length; if (b.length !== parts || k !== on) pr.push(`model ${i}: ${k} of ${b.length} shaded, not ${on} of ${parts}`); });
  if ([...r.polys, ...r.paths].some(p => (p["data-part"] || "").startsWith(list.length + "-"))) pr.push("a model too many"); return pr; };
const partSize = (r, i) => r.polys.filter(p => (p["data-part"] || "").startsWith(i + "-")).map(p => boxed(pts(p.points)));
const bars = (r, list) => { const pr = models(r, list); if (pr.length) return pr;
  const len = list.map((_, i) => { const w = partSize(r, i).map(q => q.x1 - q.x0); if (!w.every(v => near(v, w[0], 0.11))) pr.push("parts of different sizes"); return w.reduce((a, b) => a + b); });
  if (!len.every(v => near(v, len[0], 0.5))) pr.push("bars of different lengths: " + len.join(", ")); return pr; };
const barLen = r => partSize(r, 0).reduce((s, q) => s + q.x1 - q.x0, 0);
const grid100 = (c, r, on) => { const s = partSize(r, 0); return [...models(r, [[100, on]]), ...want(s.every(q => near(q.x1 - q.x0, q.y1 - q.y0, 0.11) && near(q.x1 - q.x0, s[0].x1 - s[0].x0, 0.11)), "not equal squares"), ...want(new Set(s.map(q => q.x0.toFixed(1))).size === 10 && new Set(s.map(q => q.y0.toFixed(1))).size === 10, "not 10 by 10")]; };
const circle = (r, parts, on, rad) => [...models(r, [[parts, on]]), ...want(r.paths.filter(p => p["data-c"]).every(p => p.d.includes(`A${rad} ${rad} `) || p.d.includes(`a${rad} ${rad} `)), "the radius is not " + rad)];
// boxes of dots: how many dots are inside each box, and the box's class
const groups = r => r.polys.map(p => { const q = boxed(pts(p.points)); return { n: r.circles.filter(c => num(c.cx) > q.x0 && num(c.cx) < q.x1 && num(c.cy) > q.y0 && num(c.cy) < q.y1).length, cls: p.class }; });
// squares
const cellsOf = (r, k) => r.polys.filter(p => p["data-sq"] === String(k)).map(p => p["data-cell"].split(",")).map(a => [+a[0], +a[1], a[2]]);
const full = r => r.polys.filter(p => p["data-sq"] != null && p["data-cell"].endsWith("#")).length;
const gridSize = (r, w, h) => want(r.lines.filter(l => l["data-gx"] != null).length === w + 1 && r.lines.filter(l => l["data-gy"] != null).length === h + 1, `the grid is not ${w} by ${h}`);
const block = (r, w, h, shapes) => [...gridSize(r, w, h), ...want(shapes.every((n, k) => cellsOf(r, k).length === n) && r.polys.filter(p => p["data-sq"] != null).length === shapes.reduce((a, b) => a + b), "shaded squares: " + shapes.map((_, k) => cellsOf(r, k).length))];
const norm0 = cells => { const r0 = Math.min(...cells.map(c => c[0])), c0 = Math.min(...cells.map(c => c[1])); return cells.map(c => (c[0] - r0) + "," + (c[1] - c0)).sort().join(" "); };
const turnCW = cells => cells.map(([y, x]) => [x, -y]), mirror = cells => cells.map(([y, x]) => [y, -x]);
const turns = cells => { const out = [cells]; for (let i = 0; i < 3; i++) out.push(turnCW(out[i])); return out.map(norm0); };
const move3 = (r, kind) => { const A = cellsOf(r, 0).map(c => [c[0], c[1]]), B = cellsOf(r, 1).map(c => [c[0], c[1]]);
  const got = norm0(B), ok_ = kind === "slide" ? got === norm0(A) && Math.min(...B.map(c => c[1])) > Math.min(...A.map(c => c[1])) : kind === "flip" ? got === norm0(mirror(A)) && !turns(A).includes(got) : got === norm0(turnCW(A)) && got !== norm0(A);
  return [...want(A.length === 5 && B.length === 5, "not 5 squares each"), ...want(ok_, "shape B is not shape A after a " + kind), ...labels(r, ["A", "B"])]; };
// shapes
const corners_ = r => pts(r.polys[0].points);
const sideMarks = (r, ticks_, right) => { const q = corners_(r), len = sides(q), n = q.length, T = q.map((_, i) => r.lines.filter(l => l["data-tick"] === "s" + i).length), M = r.html.match(/data-right="v(\d+)"/g) || [], pr = [];
  if (j(T) !== j(ticks_)) pr.push("equal-side marks " + T);
  if (M.length !== right) pr.push(M.length + " right-angle marks");
  for (let i = 0; i < n; i++) for (let k = i + 1; k < n; k++) if (T[i] && T[k] && (T[i] === T[k]) !== within(len[i], len[k], 0.005)) pr.push(`sides ${i} and ${k}: ${T[i] === T[k] ? "same marks, different lengths" : "different marks, same length"}`);
  if (right) corners(q).forEach((a, i) => { if (M.includes(`data-right="v${i}"`) && !deg(a, 90)) pr.push(`corner ${i} is marked and is not 90°`); });
  return pr; };
const regular = (r, n) => { const q = corners_(r), s = sides(q); return [...want(q.length === n && s.every(v => within(v, s[0], 0.005)), "not a regular polygon of " + n + " sides"), ...want(corners(q).every(a => deg(a, 180 - 360 / n)), "angles")]; };
const rightMarks = r => (r.html.match(/data-right="/g) || []).length;
const armsOf = r => r.lines.filter(l => l["data-ray"] != null).map(l => ({ a: cyc(Math.atan2(-num(l.y2), num(l.x2)) * 180 / Math.PI), len: Math.hypot(num(l.x2), num(l.y2)) }));
const arms = (r, dirs, rights, len) => { const d = armsOf(r); return [...want(d.length === dirs.length && d.every((x, i) => deg(x.a, dirs[i])), "the rays are at " + d.map(x => x.a.toFixed(1))), ...want(d.every(x => near(x.len, len, 0.11)), "arm lengths"), ...want(rightMarks(r) === rights, rightMarks(r) + " right-angle marks")]; };
const hands = (r, h, m) => { const A = k => { const l = r.lines.find(q => q["data-hand"] === k); return l ? cyc(Math.atan2(num(l.x2), -num(l.y2)) * 180 / Math.PI) : NaN; }; return want(deg(A("h"), cyc(30 * (h % 12) + m / 2)) && deg(A("m"), 6 * m), `the hands are at ${A("h")} and ${A("m")}`); };
// solids: every line of the drawing (and of the polygons' edges), each one once
const segments = (r, keep) => { const E = [...r.lines.map(ends), ...r.polys.flatMap(p => { const q = pts(p.points); return q.map((a, i) => [a, q[(i + 1) % q.length]]); })].filter(e => keep(e));
  const U = []; E.forEach(e => { if (!U.some(f => (dist(e[0], f[0]) < 0.5 && dist(e[1], f[1]) < 0.5) || (dist(e[0], f[1]) < 0.5 && dist(e[1], f[0]) < 0.5))) U.push(e); }); return U.length; };
// the cube model: how many cubes, per layer, and how many are wholly covered by faces drawn later
const cubeModel = r => { const F = r.polys.filter(p => p["data-face"]).map(p => ({ id: p["data-face"].split(",").slice(0, 3).join(","), q: pts(p.points) })), H = JSON.parse("[" + r.alt.split("left to right: ")[1].replace(/\.$/, "").split("; ").map(s => "[" + s + "]").join(",") + "]");
  const ids = H.flatMap((row, a) => row.flatMap((h, b) => Array.from({ length: h }, (_, z) => [a, b, z].join(","))));
  const shown = id => F.some((f, i) => f.id === id && [.1, .3, .5, .7, .9].some(u => [.1, .3, .5, .7, .9].some(v => { const [a, b, , d] = f.q, p = [a[0] + u * (b[0] - a[0]) + v * (d[0] - a[0]), a[1] + u * (b[1] - a[1]) + v * (d[1] - a[1])]; return !F.slice(i + 1).some(g => inPoly(p, g.q)); })));
  const layers = []; ids.forEach(id => { const z = +id.split(",")[2]; layers[z] = (layers[z] || 0) + 1; });
  return { H, n: ids.length, layers, hidden: ids.filter(id => !shown(id)).length }; };
const net = r => r.polys.filter(p => p["data-nface"] != null).map(p => ({ q: pts(p.points), b: boxed(pts(p.points)) }));
const scaleMarks = (r, list) => want(j(r.lines.filter(l => l["data-tv"] != null).map(l => +l["data-tv"])) === j(list), "the marks are not every 50");
const angle = (dirs, rights, len, text) => (c, r) => [...arms(r, dirs, rights, len), ...says(c, text)];

const CHECK = {
  "Thousands, hundreds, tens and ones|0": (c, r) => [...table(r, [["Th", "H", "T", "O"], ["8", "3", "0", "5"]]), ...want(+r.rows[1].join("") === 8305, "digits"), ...says(c, ["= 8 000 + 300 + 0 + 5", "= 8 305"])],
  "Ordering numbers|0": (c, r) => [...table(r, [["Th", "H", "T", "O"], ["2", "4", "9", "5"], ["2", "4", "5", "9"], ["2", "9", "4", "5"]]), ...want(j(r.rows.slice(1).map(a => +a.join("")).sort((a, b) => a - b)) === j([2459, 2495, 2945]), "the 3 numbers"), ...says(c, ["= 2 459, 2 495, 2 945"])],
  "10, 100 and 1 000 times as large|0": (c, r) => { const place = row => row.slice(1).map((d, i) => [d, i]).filter(x => x[0] !== ""), a = place(r.rows[1]), b = place(r.rows[2]);
    return [...table(r, [["", "Th", "H", "T", "O"], ["63", "", "", "6", "3"], ["× 100", "6", "3", "0", "0"]]), ...want(a.every(([d, i]) => r.rows[2][i - 2 + 1] === d), "a digit does not move 2 places"), ...want(+b.map(x => x[0]).join("") === 63 * 100, "6 300"), ...says(c, ["100 × 63", "= 6 300", "moves 2 places"])]; },
  "Tenths and hundredths|0": (c, r) => [...grid100(c, r, 83), ...says(c, ["83 of the 100 squares", "83 hundredths = 8 tenths + 3 hundredths", "= 0.83"])],
  "Comparing decimals|0": (c, r) => [...grid100(c, r, 70), ...says(c, ["0.7 is 70 of the 100 squares", "0.7 = 0.70"]), ...want(r.caption === "0.7", "caption " + r.caption)],
  "Comparing decimals|1": (c, r) => [...grid100(c, r, 64), ...says(c, ["0.64 is 64 of the 100 squares"]), ...want(r.caption === "0.64", "caption " + r.caption)],
  "Decimals on a number line|0": (c, r) => [...ticks(r, 11), ...dotAt(r, 5), ...want(near(tickX(r, 5) - tickX(r, 0), tickX(r, 10) - tickX(r, 5), 0.11), "not halfway"), ...textAt(r, "2.6", tickX(r, 0)), ...textAt(r, "2.7", tickX(r, 10)), ...labels(r, ["2.65"]), ...says(c, ["5 gaps on each side", "halfway is 2.65"])],
  "Bar models|0": (c, r) => { const [big, small, d] = r.polys.map(p => boxed(pts(p.points))), w = q => q.x1 - q.x0;
    return [...want(near(big.x0, small.x0) && near(small.x1, d.x0) && near(d.x1, big.x1), "the bars do not start together"), ...want(within(w(big) / w(small), 50 / 40), "50 and 40 are not to scale"), ...want(within(w(d) / w(big), 10 / 50), "the difference is not to scale"), ...labels(r, ["Larger", "Smaller", "10", "90"]), ...want(50 + 40 === 90 && 50 - 40 === 10, "sum"), ...says(c, ["add up to 90", "90 − 10 = 80, 80 ÷ 2 = 40", "40 and 50"])]; },
  "Counting on to subtract|0": (c, r) => [...ticks(r, 4), ...jumpsAt(r, [[0, 1, "+5"], [1, 2, "+30"], [2, 3, "+200"]]), ...["265", "270", "300", "500"].flatMap((l, k) => textAt(r, l, tickX(r, k))), ...want(5 + 30 + 200 === 500 - 265, "235"), ...says(c, ["265 + 5 = 270, 270 + 30 = 300, 300 + 200 = 500", "5 + 30 + 200 = 235"])],
  "Regrouping to subtract|0": (c, r) => { const v = row => 100 * +row[1] + 10 * +row[2] + +row[3];
    return [...table(r, [["", "H", "T", "O"], ["702", "7", "0", "2"], ["Regroup 702", "6", "9", "12"], ["Take away 358", "3", "5", "8"], ["Answer", "3", "4", "4"]]), ...want(v(r.rows[1]) === 702 && v(r.rows[2]) === 702 && v(r.rows[3]) === 358 && v(r.rows[4]) === 702 - 358, "the rows do not subtract"), ...says(c, ["6 hundreds, 9 tens and 12 ones", "702 − 358", "= 344"])]; },
  "Money and change|0": (c, r) => [...ticks(r, 3), ...jumpsAt(r, [[0, 1, "+$0.65"], [1, 2, "+$13"]]), ...["$6.35", "$7", "$20"].flatMap((l, k) => textAt(r, l, tickX(r, k))), ...want(635 + 65 === 700 && 700 + 1300 === 2000 && 65 + 1300 === 1365, "13.65"), ...says(c, ["$6.35 + $0.65 = $7, $7 + $13 = $20", "change = $13.65"])],
  "Sharing and remainders|0": (c, r) => { const g = groups(r); return [...want(j(g.map(x => x.n)) === j([4, 4, 4, 4, 4, 2]) && g[5].cls === "fd" && g.slice(0, 5).every(x => x.cls === "fs"), "boxes " + j(g)), ...want(r.circles.length === 22 && 5 * 4 + 2 === 22, "22 dots"), ...says(c, ["5 full tables", "2 children are left over", "22 ÷ 4 = 5 remainder 2"])]; },
  "Using facts you know|0": (c, r) => [...block(r, 8, 6, [24, 24]), ...want(cellsOf(r, 0).every(x => x[0] < 3) && cellsOf(r, 1).every(x => x[0] >= 3), "not 3 rows and 3 rows"), ...want(3 * 8 + 3 * 8 === 6 * 8, "48"), ...says(c, ["3 rows of 8 are 24", "3 × 8 = 24, double it", "= 48"])],
  "Multiplication and division go together|0": (c, r) => [...block(r, 7, 4, [28]), ...says(c, ["4 rows of 7 squares: 28 squares", "4 × 7 = 28", "28 ÷ 7 = 4 and 28 ÷ 4 = 7"])],
  "Unit fractions|0": (c, r) => [...bars(r, [[6, 1]]), ...says(c, ["6 equal parts. One part is shaded: 1/6", "6 × 1/6 = 1"])],
  "Comparing unit fractions|0": (c, r) => [...bars(r, [[3, 1], [5, 1]]), ...labels(r, ["1/3", "1/5"]), ...says(c, ["1/3 is larger"])],
  "Fractions on a number line|0": (c, r) => [...ticks(r, 7), ...dotAt(r, 5), ...textAt(r, "0", tickX(r, 0)), ...textAt(r, "1", tickX(r, 6)), ...labels(r, ["5/6"]), ...says(c, ["5 gaps from 0", "= 5/6"])],
  "A fraction of a group|0": (c, r) => { const g = groups(r); return [...want(j(g.map(x => x.n)) === j([6, 6, 6]) && j(g.map(x => x.cls)) === j(["fc1", "fs", "fs"]), "boxes " + j(g)), ...want(18 / 3 === 6, "6"), ...says(c, ["18 stickers in 3 equal groups", "18 ÷ 3 = 6"])]; },
  "Equivalent fractions|0": (c, r) => [...bars(r, [[2, 1], [4, 2], [8, 4]]), ...labels(r, ["1/2", "2/4", "4/8"]), ...says(c, ["1/2 = 2/4 = 4/8"])],
  "Fractions above 1|0": (c, r) => [...circle(r, 4, 4, 34), ...says(c, ["9 quarters are shaded: 2 whole circles and 1 quarter", "9/4 = 2 wholes and 1 quarter = 2 1/4"])],
  "Fractions above 1|1": (c, r) => [...circle(r, 4, 4, 34), ...want(4 + 4 + 1 === 9, "9"), ...says(c, ["8 quarters make 2 wholes"])],
  "Fractions above 1|2": (c, r) => [...circle(r, 4, 1, 34), ...says(c, ["2 1/4"])],
  "Fractions past 1 on a number line|0": (c, r) => [...ticks(r, 7), ...dotAt(r, 4), ...textAt(r, "0", tickX(r, 0)), ...textAt(r, "1", tickX(r, 3)), ...textAt(r, "2", tickX(r, 6)), ...labels(r, ["4/3 = 1 1/3"]), ...says(c, ["4 gaps of 1/3 from 0", "= 4/3", "= 1 1/3"])],
  "Comparing fractions|0": (c, r) => [...bars(r, [[9, 6], [9, 5]]), ...labels(r, ["2/3", "5/9"]), ...says(c, ["2/3 = 6/9", "6/9 > 5/9"])],
  "Reading a ruler|0": (c, r) => { const o = r.paths.find(p => p["data-obj"] === "0"), cm = k => num(r.lines.find(l => l["data-cm"] === String(k)).x1);
    return [...want(!!o && o["data-from"] === "2" && o["data-to"] === "9" && near(num(o["data-x0"]), cm(2), 0.11) && near(num(o["data-x1"]), cm(9), 0.11), "the key is not from 2 to 9"), ...labels(r, ["Key", "2", "9", "cm"]), ...want(9 - 2 === 7, "7"), ...says(c, ["starts at 2 cm and ends at 9 cm", "9 − 2 = 7", "7 cm long"])]; },
  "Grid references|0": (c, r) => { const d = r.circles.find(q => q["data-at"] === "B3"), x = t => num(r.texts.find(q => q.t === t).x), y = t => num(r.texts.find(q => q.t === t).y);
    return [...want(!!d && near(num(d.cx), x("B"), 0.11) && near(num(d.cy), y("3"), 0.11), "the dot is not in B3"), ...labels(r, ["B3"]), ...says(c, ["column B and row 3", "Start in B3"])]; },
  "Directions|0": (c, r) => { const t = l => { const q = r.texts.find(v => v.t === l); return q ? [num(q.x), num(q.y)] : [NaN, NaN]; }, [N, E, S_, W] = ["North", "East", "South", "West"].map(t);
    return [...want(near(N[0], 0) && N[1] < 0 && near(S_[0], 0) && S_[1] > 0 && near(E[1], 0) && E[0] > 0 && near(W[1], 0) && W[0] < 0, "a name is on the wrong side"), ...want(r.paths.some(p => p.class === "fhl" && / 0 0 1 /.test(p.d)), "no clockwise arrow"), ...says(c, ["quarter turn clockwise, from north to east", "You walk east"])]; },
  "Routes|0": (c, r) => { const x = t => num(r.texts.find(q => q.t === t).x), y = t => num(r.texts.find(q => q.t === t).y), L = r.lines.filter(l => l["data-route"]).map(ends), at = s => [x(s[0]), y(s[1])];
    return [...want(L.length === 2 && [["A2", "E2"], ["E2", "E4"]].every(([a, b], i) => dist(L[i][0], at(a)) < 0.5 && dist(L[i][1], at(b)) < 0.5), "the route is not A2, E2, E4"), ...want(r.circles.some(q => q["data-start"] && dist([num(q.cx), num(q.cy)], at("A2")) < 0.5), "no ring at A2"), ...want("ABCDE".indexOf("E") - "ABCDE".indexOf("A") === 4 && 4 - 2 === 2, "4 and 2"), ...says(c, ["A2 to E2, then E2 to E4", "4 squares right + 2 squares up", "= 6 squares"])]; },
  "Angles and turns|0": (c, r) => [...arms(r, [0, 30], 0, 62), ...want(r.caption === "A little open", r.caption), ...says(c, ["All the arms have the same length", "opens a little, then wide open"])],
  "Angles and turns|1": (c, r) => [...arms(r, [0, 115], 0, 62), ...want(r.caption === "Wide open", r.caption), ...says(c, ["the larger angle"])],
  "Right angles|0": angle([0, 90], 1, 52, ["1, then 2, then 4"]),
  "Right angles|1": angle([0, 90, 180], 2, 52, ["half turn"]),
  "Right angles|2": angle([0, 90, 180, 270], 4, 52, ["= 4 right angles"]),
  "Acute, obtuse and straight|0": angle([0, 45], 0, 62, ["Acute is smaller than a right angle"]),
  "Acute, obtuse and straight|1": angle([0, 130], 0, 62, ["Obtuse is larger"]),
  "Acute, obtuse and straight|2": angle([0, 180], 0, 62, ["Straight is a half turn"]),
  "Turns on a clock|0": (c, r) => [...hands(r, 12, 15), ...says(c, ["At 12:15 the minute hand points to 3", "1 right angle"])],
  "Naming shapes by their sides|0": (c, r) => [...regular(r, 5), ...want(r.caption === "Pentagon: 5 sides", r.caption), ...says(c, ["all the sides have the same length"])],
  "Naming shapes by their sides|1": (c, r) => [...regular(r, 6), ...want(r.caption === "Hexagon: 6 sides", r.caption), ...says(c, ["6 straight sides", "It is a hexagon"])],
  "Naming shapes by their sides|2": (c, r) => [...regular(r, 8), ...want(r.caption === "Octagon: 8 sides", r.caption), ...says(c, ["octagon 8"])],
  "Special quadrilaterals|0": (c, r) => [...sideMarks(r, [1, 1, 1, 1], 4), ...want(sides(corners_(r)).every((v, i, a) => within(v, a[0], 0.005)) && r.caption === "Square", "not a square"), ...says(c, ["A square has 4 equal sides and 4 right angles"])],
  "Special quadrilaterals|1": (c, r) => { const s = sides(corners_(r)); return [...sideMarks(r, [1, 2, 1, 2], 4), ...want(within(s[0], s[2]) && within(s[1], s[3]) && !within(s[0], s[1], 0.05) && r.caption === "Rectangle", "not a rectangle"), ...says(c, ["4 right angles and opposite sides equal"])]; },
  "Special quadrilaterals|2": (c, r) => { const s = sides(corners_(r)); return [...sideMarks(r, [1, 1, 1, 1], 0), ...want(s.every(v => within(v, s[0], 0.005)) && !deg(corners(corners_(r))[0], 90) && r.caption === "Rhombus", "not a rhombus"), ...says(c, ["A rhombus has 4 equal sides"])]; },
  "Parallel sides|0": (c, r) => { const q = corners_(r), A = q.map((_, i) => r.paths.filter(p => p["data-par"] === "s" + i).length), dir = i => Math.atan2(q[(i + 1) % 4][1] - q[i][1], q[(i + 1) % 4][0] - q[i][0]) * 180 / Math.PI;
    return [...want(j(A) === j([1, 2, 1, 2]), "arrows " + A), ...want([[0, 2], [1, 3]].every(([a, b]) => near(Math.abs(dir(a) - dir(b)), 180, 0.3)), "not parallel"), ...says(c, ["one pair has 1 arrow, the other pair has 2 arrows", "= 2 pairs"])]; },
  "Lines of symmetry|0": (c, r) => { const q = corners_(r), b = boxed(q), S = r.lines.filter(l => l["data-sym"]).map(ends), mx = (b.x0 + b.x1) / 2, my = (b.y0 + b.y1) / 2;
    return [...want(corners(q).every(a => deg(a, 90)) && !within(b.x1 - b.x0, b.y1 - b.y0, 0.05), "not a rectangle that is not a square"), ...want(S.length === 2 && S.some(([a, z]) => near(a[0], mx, 0.11) && near(z[0], mx, 0.11)) && S.some(([a, z]) => near(a[1], my, 0.11) && near(z[1], my, 0.11)), "the 2 fold lines are not through the middles of the sides"), ...says(c, ["= 2 lines of symmetry"])]; },
  "Combining shapes|0": (c, r) => { const d = r.lines.filter(l => l["data-diag"]), q = corners_(r); return [...want(q.length === 4 && corners(q).every(a => deg(a, 90)), "not a rectangle"), ...want(d.length === 1 && ends(d[0]).every(e => q.some(p => dist(p, e) < 0.5)) && near(dist(...ends(d[0])), dist(q[0], q[2]), 0.2), "not 1 diagonal"), ...says(c, ["Two equal triangles, joined along their longest sides"])]; },
  "Splitting shapes|0": (c, r) => { const inside = r.lines.filter(l => (l["data-gx"] != null && ["1", "2"].includes(l["data-gx"])) || (l["data-gy"] != null && ["1", "2"].includes(l["data-gy"]))); return [...block(r, 3, 3, [9]), ...want(inside.length === 4, inside.length + " lines inside"), ...says(c, ["The 4 lines inside the square are the cuts", "9 equal smaller squares", "= 4 cuts"])]; },
  "Slides, flips and turns|0": (c, r) => [...move3(r, "slide"), ...want(r.caption === "Slide", r.caption), ...says(c, ["Shape A moves to shape B"])],
  "Slides, flips and turns|1": (c, r) => [...move3(r, "flip"), ...want(r.caption === "Flip", r.caption), ...says(c, ["A flip turns it over"])],
  "Slides, flips and turns|2": (c, r) => [...move3(r, "turn"), ...want(r.caption === "Quarter turn clockwise", r.caption), ...says(c, ["A turn spins it"])],
  "Area is the space inside|0": (c, r) => [...block(r, 7, 2, [14]), ...says(c, ["2 rows with 7 squares in each row", "7 + 7 = 14"])],
  "Rows of squares|0": (c, r) => [...block(r, 8, 4, [32]), ...says(c, ["4 rows with 8 squares in each row", "4 × 8 = 32"])],
  "Half squares|0": (c, r) => { const half = r.polys.filter(p => p["data-sq"] === "0" && /[abcd]$/.test(p["data-cell"])); return [...gridSize(r, 7, 2), ...want(full(r) === 8 && half.length === 4 && half.every(p => pts(p.points).length === 3), `${full(r)} whole and ${half.length} half squares`), ...want(8 + 4 / 2 === 10, "10"), ...says(c, ["8 whole squares and 4 half squares", "8 + 2 = 10 squares"])]; },
  "Faces, edges and vertices|0": (c, r) => { const e = segments(r, () => true), dashed = r.lines.filter(l => l.class === "fd").length, hl = r.lines.filter(l => l.class === "fhl").length;
    return [...want(e === 12 && dashed === 3 && hl === 1 && r.circles.length === 1 && r.polys.length === 1, `${e} edges, ${dashed} dashed, ${hl} thick, ${r.circles.length} dots, ${r.polys.length} shaded faces`), ...labels(r, ["face", "edge", "vertex"]), ...says(c, ["6 faces, 12 edges, 8 vertices"])]; },
  "Prisms and pyramids|0": (c, r) => { const prism = segments(r, e => e.every(p => p[0] < 140)), pyr = segments(r, e => e.every(p => p[0] > 140));
    return [...want(prism === 9 && pyr === 8, `the prism has ${prism} edges and the pyramid ${pyr}`), ...labels(r, ["Prism", "Pyramid"]), ...says(c, ["The prism has two matching ends", "1 base + 5 triangles", "= 6 faces"])]; },
  "Nets|0": (c, r) => { const n = net(r).map(f => f.q.length); return [...want(n.filter(v => v === 4).length === 1 && n.filter(v => v === 3).length === 4 && r.lines.filter(l => l["data-fold"]).length === 4, "the net has " + n), ...says(c, ["1 square base + 4 triangles", "The square is the base"])]; },
  "Opposite faces of a cube|0": (c, r) => { const F = net(r), t = l => { const q = r.texts.find(v => v.t === l); return q ? [num(q.x), num(q.y)] : [NaN, NaN]; }, [P_, Q, R_, S_, T, U] = ["P", "Q", "R", "S", "T", "U"].map(t);
    return [...want(F.length === 6 && F.every(f => f.q.length === 4 && within(f.b.x1 - f.b.x0, f.b.y1 - f.b.y0, 0.005)), "not 6 squares"), ...want([Q, R_, S_].every((p, i) => near(p[1], P_[1], 0.11) && p[0] > [P_, Q, R_][i][0]), "P, Q, R, S are not in a row"), ...want(T[1] < P_[1] && U[1] > P_[1], "T is not above the row and U below"), ...says(c, ["T is above the row and U is below it", "P is opposite R", "Q is opposite S"])]; },
  "Counting cubes in a model|0": (c, r) => { const m = cubeModel(r); return [...want(m.n === 9 && j(m.layers) === j([5, 3, 1]), `${m.n} cubes in layers ${m.layers}`), ...want(j(m.H) === j([[3, 2, 2], [1, 1, 0]]), "stacks " + j(m.H)), ...want(m.hidden === 2, m.hidden + " hidden cubes"), ...says(c, ["5 cubes on the bottom, 3 in the middle and 1 on top", "5 + 3 + 1 = 9 cubes", "3 + 2 + 2 + 1 + 1 = 9", "two cubes are hidden"])]; },
  "Reading a measuring jug|0": (c, r) => { const y = v => num(r.lines.find(l => l["data-tv"] === String(v)).y1), lv = r.lines.find(l => l["data-level"] != null);
    return [...scaleMarks(r, Array.from({ length: 20 }, (_, i) => 50 * (i + 1))), ...want(!!lv && lv["data-level"] === "750" && near(num(lv.y1), y(750), 0.11), "the water is not at 750"), ...labels(r, ["200 mL", "400 mL", "600 mL", "800 mL", "1000 mL"].map(l => r.texts.some(t => norm(t.t) === l) ? l : l.replace("1000", "1 000"))), ...says(c, ["4 gaps between 600 and 800", "200 ÷ 4 = 50", "600, 650, 700, 750", "750 mL"])]; },
  "Volume in cubic centimetres|0": (c, r) => { const m = cubeModel(r); return [...want(m.n === 24 && j(m.layers) === j([12, 12]) && j(m.H) === j([[2, 2, 2, 2], [2, 2, 2, 2], [2, 2, 2, 2]]), "not 2 layers of 3 rows of 4: " + j(m.H)), ...says(c, ["3 rows of 4 cubes. There are 2 layers", "3 × 4 = 12 cubes", "2 × 12 = 24 cm³"])]; },
  "Reading a scale dial|0": (c, r) => { const n = r.lines.find(l => l["data-needle"] != null), a = cyc(Math.atan2(num(n.x2), -num(n.y2)) * 180 / Math.PI);
    return [...scaleMarks(r, Array.from({ length: 21 }, (_, i) => 50 * i)), ...want(n["data-needle"] === "450" && deg(a, 330 * 450 / 1000), "the pointer is not at 450"), ...labels(r, ["400", "600", "g"]), ...says(c, ["4 gaps between 400 and 600", "200 ÷ 4 = 50", "400 + 50 = 450 g"])]; },
  "Balancing|0": (c, r) => { const pears = r.paths.filter(p => p.class === "fc2"), pans = r.lines.filter(l => near(num(l.y1), num(l.y2)) && near(Math.abs(num(l.x2) - num(l.x1)), 116));
    return [...want(pears.length === 4, pears.length + " pears"), ...want(pans.length === 2 && near(num(pans[0].y1), num(pans[1].y1)), "the balance is not level"), ...labels(r, ["600 g"]), ...want(600 / 4 === 150, "150"), ...says(c, ["4 equal pears have the same mass as 600 g", "600 ÷ 4 = 150 g"])]; },
  "Reading an analog clock|0": (c, r) => [...hands(r, 4, 45), ...says(c, ["The long hand points to 9. The short hand is between 4 and 5", "4:45"])],
  "How long something takes|0": (c, r) => [...jumpsAt(r, [[0, 1, "15 min"], [1, 3, "30 min"]]), ...ticks(r, 4), ...["9:45", "10:00", "10:30"].flatMap((l, k) => textAt(r, l, tickX(r, [0, 1, 3][k]))), ...want(600 - 585 === 15 && 630 - 600 === 30, "15 and 30"), ...says(c, ["9:45 to 10:00 is 15 minutes, and 10:00 to 10:30 is 30 minutes", "15 + 30 = 45 minutes"])],
  "Tally marks|0": (c, r) => { const up = r.lines.filter(l => near(num(l.x1), num(l.x2))).length, across = r.lines.length - up; return [...want(r.lines.length === 17 && up === 14 && across === 3, `${r.lines.length} marks, ${across} across`), ...says(c, ["3 groups of 5 and 2 more marks", "15 + 2", "= 17"])]; },
  "Column graphs and their scale|0": (c, r) => { const gv = v => num(r.lines.find(l => l["data-gv"] === String(v)).y1), b = r.polys.filter(p => p["data-bar"] != null);
    return [...want(j(b.map(p => +p["data-v"])) === j([4, 6, 10]) && b.every(p => near(boxed(pts(p.points)).y0, gv(+p["data-v"]), 0.11)), "columns " + b.map(p => p["data-v"])), ...want(j([...new Set(r.lines.filter(l => l["data-gv"] != null).map(l => +l["data-gv"]))].sort((a, b) => a - b)) === j([0, 2, 4, 6, 8, 10]), "not in 2s"), ...labels(r, ["Milk", "Juice", "Water"]), ...want(3 * 2 === 6, "6"), ...says(c, ["The bar for juice reaches the third grid line", "3 × 2 = 6"])]; },
  "Picture graphs and their key|0": (c, r) => { const n = [0, 1, 2].map(i => [...r.circles, ...r.paths].filter(q => q["data-row"] === String(i)).reduce((s, q) => s + +q["data-s"], 0)); return [...want(j(n) === j([3.5, 2, 3]) && n[0] * 4 === 14, "symbols " + n), ...labels(r, ["Bus", "Car", "Walk", "= 4 students"]), ...says(c, ["3 and a half circles", "3 × 4 = 12", "12 + 2 = 14 students"])]; },
  "Reading a table|0": (c, r) => [...table(r, [["Fruit", "Number of students"], ["Apple", "8"], ["Pear", "5"], ["Plum", "12"]]), ...says(c, ['the row "Pear" and the number 5', "5 students chose pear"])],
  "Dot plots|0": (c, r) => { const n = [0, 1, 2, 3, 4].map(v => r.circles.filter(q => q["data-v"] === String(v)).length); return [...want(j(n) === j([2, 3, 4, 1, 0]), "dots " + n), ...want(n.reduce((s, k, v) => s + k * v, 0) === 14, "14 pets"), ...labels(r, ["Number of pets"]), ...says(c, ["4 dots above 2", "4 × 2 = 8", "0 + 3 + 8 + 3 = 14 pets"])]; },
  "Chance words|0": (c, r) => [...ticks(r, 5), ...["impossible", "unlikely", "even chance", "likely", "certain"].flatMap((l, k) => textAt(r, l, tickX(r, k))), ...dotAt(r, 1), ...dotAt(r, 3), ...says(c, ["The chance gets bigger from left to right", "is likely"])],
  "Predicting|0": (c, r) => [...circle(r, 2, 1, 46), ...says(c, ["Half of the spinner is shaded", "Half of 30 is 15"])],
  "Predicting|1": (c, r) => [...circle(r, 4, 1, 46), ...want(44 / 4 === 11 && 44 - 11 === 33, "11 and 33"), ...says(c, ["4 equal parts. 1 part is shaded", "44 ÷ 4 = 11", "44 − 11 = 33"])],
};
const checkFig = (f, r) => { const fn = CHECK[f.key]; try { return fn ? fn(f.x.c, r) : ["no check for this figure"]; } catch (e) { return ["the check stopped: " + e.message]; } };
{ const bad = R.flatMap(f => checkFig(f, f.r).map(m => f.key + ": " + m));
  ok(Object.keys(CHECK).length === 72 && R.length === 72 && R.every(f => CHECK[f.key]) && !bad.length, "diagram = example: the numbers and labels read from the drawn SVG or table of all 72 figures equal the worked example, step box or caption of the same card" + (bad.length ? " — " + bad.slice(0, 8).join(" | ") : "")); }
// all the bars of one card have the same length
{ const bad = []; ["Unit fractions", "Comparing unit fractions", "Equivalent fractions", "Comparing fractions"].forEach(t => { const L = R.filter(f => norm(f.x.c.title) === t).map(f => barLen(f.r)); if (!L.every(v => near(v, L[0], 0.5))) bad.push(t + " " + L); });
  ok(!bad.length, "all the bars of one card have the same length, to 0.5 units" + (bad.length ? " — " + bad.join("; ") : "")); }

// ---- step boxes
const steps = c => { const b = /<div class="stepbox"><div class="steph">Step by step: ([^<]*)<\/div><ol class="steps">([\s\S]*)<\/ol><\/div>/.exec(c.detail); return b ? { title: norm(b[1]), n: (b[2].match(/<li>/g) || []).length, li: [...b[2].matchAll(/<li>([^<]*)<div class="sm">((?:[^<]|<br>)*)<\/div><\/li>/g)].map(m => ({ w: m[1].trim(), m: m[2].split("<br>").map(norm) })) } : null; };
const stepProblems = cards => { const pr = []; cards.forEach(x => { const s = steps(x.c); if (!s) return pr.push(x.c.title + ": no step box"); if (s.li.length < 3 || s.li.length > 6 || s.li.length !== s.n) pr.push(`${x.c.title}: ${s.li.length} of ${s.n} steps`);
    s.li.forEach((l, i) => { if (!l.w || !/[A-Za-z]{1}/.test(l.w) || !l.m.join("").trim()) pr.push(`${x.c.title}: step ${i + 1} has no words or no maths`); l.m.forEach(m => { if (m.length > 31) pr.push(`${x.c.title}: step ${i + 1}: a line of maths of ${m.length} characters`); }); }); }); return pr; };
ok(withSteps.length === 17 && !stepProblems(withSteps).length, "the 17 step boxes: 3 to 6 steps, words and maths in each step, no line of maths longer than 31 characters" + (stepProblems(withSteps).length ? " — " + stepProblems(withSteps).slice(0, 4).join("; ") : ""));

// ---- no example (worked or step by step) is a question of the Stage 3 bank or of the other banks
const squash = s => norm(s.replace(/<\/?[a-z!][^>]*>/g, "")).replace(/\s+/g, "").replace(/[−–]/g, "-").toLowerCase();
const examples = c => { const out = []; const s = steps(c); if (s) out.push(s.title); [...c.detail.matchAll(/<div class="worked">([\s\S]*?)<\/div>/g)].forEach(m => m[1].replace(/<!--fig\d+-->/g, "").split("\n\n").forEach(p => { const first = p.split("\n")[0]; if (first) out.push(first.replace(/:$/, "")); })); return out; };
const questionsOf = f => [...fs.readFileSync(path.join(ROOT, "content", f), "utf8").matchAll(/"q":\s*("(?:[^"\\]|\\.)*")/g)].map(m => JSON.parse(m[1]));
const OTHER = [...app.Y9.flatMap(c => c.questionPool.map(q => q.q)), ...app.ASSESSMENT.map(q => q.q), ...fs.readdirSync(path.join(ROOT, "content")).filter(f => f.endsWith(".js") && f !== "s2.js").flatMap(questionsOf)].map(squash);
const poolOf = u => [...app.units[u - 1].questionPool.map(q => squash(q.q)), ...OTHER];
const practice = cards => { const pr = []; cards.forEach(x => { const POOL = poolOf(x.u); examples(x.c).forEach(e => { const t = squash(e); if (t.length < 8 || !/\d/.test(t)) return; const problem = (t.match(/\d+(\.\d+)?/g).length > 1 || t.length >= 25);   // a short label with one number is a heading, not a problem
    if (POOL.some(q => (problem && q.includes(t)) || (q.length >= 8 && t.includes(q)))) pr.push(`${x.c.title}: "${e.slice(0, 50)}" is a question of a bank`); }); }); return [...new Set(pr)]; };
{ const flagged = practice(CH);
  ok(OTHER.length > 2000 && !flagged.length, `no example (worked or step by step) of the 74 cards is a question of its own Stage 2 unit or of another bank (${OTHER.length} questions outside Stage 2)` + (flagged.length ? " — " + flagged.join("; ") : "")); }

// ---- bad input for the 5 new types: nothing drawn, no error
const tryFig = f => { try { return { html: app.renderFig(clone(f)) }; } catch (e) { return { err: e }; } };
const figOf = key => clone(FIGS.find(f => f.key === key).fig);
const dotsF = figOf("Sharing and remainders|0"), tallyF = figOf("Tally marks|0"), balF = figOf("Balancing|0"), compF = figOf("Directions|0"), boxF = figOf("Faces, edges and vertices|0"), pairF = figOf("Prisms and pyramids|0");
[["dots: no n", { ...dotsF, n: undefined }], ["dots: n = 0", { ...dotsF, n: 0 }], ["dots: no each", { ...dotsF, each: undefined }], ["dots: each = 0", { ...dotsF, each: 0 }],
  ["tally: no n", { ...tallyF, n: undefined }], ["tally: n = 0", { ...tallyF, n: 0 }],
  ["balance: no n", { ...balF, n: undefined }], ["balance: n = 0", { ...balF, n: 0 }], ["balance: no label", { ...balF, l: undefined }],
  ["solids: an unknown k", { ...boxF, k: "cone" }], ["solids: no k", { ...boxF, k: undefined }]]
  .forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && !/<svg|<figure/.test(r.html || ""), `bad input, ${nm}: no error, nothing drawn`); });
ok([dotsF, tallyF, balF, compF, boxF, pairF].every(f => /<svg/.test(app.renderFig(clone(f)))), "the good figures of the 5 new types are drawn");

// ---- deliberate faults: every one is caught
const fig = k => R.find(f => f.key === k);
const figFault = (name, k, mutate) => { const f = fig(k), g = clone(f.fig); mutate(g); ok(checkFig(f, read(g)).length > 0, "deliberate fault: " + name + " is caught"); };
figFault("a wrong digit in a place value table", "Thousands, hundreds, tens and ones|0", g => { g.rows[0][2] = "5"; });
figFault("one dot too few in a group", "Sharing and remainders|0", g => { g.left = 1; });
figFault("a point in the wrong place on a number line", "Fractions on a number line|0", g => { g.pts[0].v = "4/6"; });
figFault("a flip that is only a slide", "Slides, flips and turns|1", g => { g.shapes[1].rows = ["...##.", "...##.", "...#.."]; });
figFault("a wrong hour on a clock", "Reading an analog clock|0", g => { g.h = 3; });
figFault("an unequal rhombus", "Special quadrilaterals|2", g => { g.pts = [[0, 0], [6, 0], [9, 4], [3, 4]]; });
figFault("a cube too few in the model", "Counting cubes in a model|0", g => { g.h = [[3, 2, 1], [1, 1, 0]]; });
figFault("a wrong water level", "Reading a measuring jug|0", g => { g.level = 700; });
figFault("a wrong tally", "Tally marks|0", g => { g.n = 16; });
figFault("a wrong direction of the route", "Routes|0", g => { g.route = ["A2", "A4", "E4"]; });
{ const r = fig("Tally marks|0").r; ok(genProblems({ key: "fault" }, { ...r, vb: [r.vb[0], r.vb[1], 400, r.vb[3]] }).length > 0, "deliberate fault: a figure wider than 312 units is caught");
  const t = fig("Grid references|0").r; ok(genProblems({ key: "fault" }, { ...t, texts: [...t.texts, { ...t.texts[0] }] }).length > 0, "deliberate fault: a label on top of another label is caught");
  ok(genProblems({ key: "fault" }, { ...r, alt: "" }).length > 0, "deliberate fault: a figure without alt text is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/(<li>[^<]*<div class="sm">)([^<]*)/, "$1x = 1234567890123456789012345678901234567890"); ok(stepProblems([x]).length > 0, "deliberate fault: a line of maths of more than 31 characters is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<li>[^<]*<div class="sm">[^<]*(?:<br>[^<]*)*<\/div><\/li>/g, ""); ok(stepProblems([x]).length > 0, "deliberate fault: a step box with no steps is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<div class="worked">[^\n<]*/, '<div class="worked">' + app.units[0].questionPool.find(q => (q.q.match(/\d+/g) || []).length > 1).q); ok(practice([x]).length > 0, "deliberate fault: a worked example that is a Practice question is caught"); }
done();
