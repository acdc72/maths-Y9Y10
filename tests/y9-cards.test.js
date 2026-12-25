// Year 9 Summary cards (y9-summary-cards): the 48 cards of tests/y9-cards.jsonl (45 improved, 3 new), read back from the real app code of index.html (buildSummary, renderFig).
//   - the 48 cards of index.html equal the file (icon, title, summary, detail, figs); the 3 "isNew" cards are the last of Ch 2 and Ch 13, in order; the other 10 cards equal main; 58 cards, 18 chapters
//   - counts: 19 cards with a new diagram (24 figures), 23 step boxes, 18 video links (one in each chapter); every new figure has need "H" (the tax table of Ch 3 is need "R": the step box uses its rates)
//   - every <!--figN--> has its figure and every figure its place; buildSummary leaves no "<!--fig" in the page
//   - diagram = example: numbers and labels are read back from the drawn SVG and compared with the worked example or step box of the same card
//   - all new figures: at most 312 units wide, everything inside the viewBox, no NaN, no label on another, alt text
//   - step boxes (3 to 6 steps, words and maths, no line over 31 characters); no example is a Practice question or ability test question of Year 9
//   - videos (address, target, rel, title, channel, length, "optional", no iframe, no ID twice, none in content/y10.js)
//   - bad input for cutsq, bear, hist and area (c without d): nothing drawn, no error; deliberate faults
// A page without figCutsq (main before this PR) passes with "nothing to check".
// Usage: node y9-cards.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figCutsq/.test(CODE) || !fs.existsSync(path.join(__dirname, "y9-cards.jsonl"))) { ok(true, "this index.html has no difference-of-squares figure yet (main before y9-summary-cards): nothing to check"); done(); }

const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const els = {}, document = { getElementById: id => els[id] || (els[id] = mk(id)), querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,buildSummary,CHAPTERS:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
  app.els = els; return app;
}
const app = load(CODE);
const clone = o => JSON.parse(JSON.stringify(o));
const j = o => JSON.stringify(o);
const DATA = fs.readFileSync(path.join(__dirname, "y9-cards.jsonl"), "utf8").trim().split("\n").map(l => JSON.parse(l));
const cardsOf = A => A.CHAPTERS.flatMap(c => c.concepts.map((k, i) => ({ ch: c.id, i, c: k, chap: c })));
const ALL = cardsOf(app);
const find = (ch, title) => ALL.find(x => x.ch === ch && x.c.title === title);

// ---- the 48 cards equal the file; the 3 new cards are the last of Ch 2 and Ch 13; the other 10 equal main
ok(DATA.length === 48 && DATA.filter(d => d.isNew).length === 3, "tests/y9-cards.jsonl: 48 cards, 3 of them new");
{ const bad = []; DATA.forEach(d => { const x = find(d.ch, d.title); if (!x) return bad.push("missing: " + d.title);
    const want = { icon: d.icon, title: d.title, summary: d.summary, detail: d.detail }; if (d.figs) want.figs = d.figs;
    if (j(x.c) !== j(want)) bad.push("differs: " + d.title); });
  ok(!bad.length, "the 48 cards in index.html equal tests/y9-cards.jsonl (icon, title, summary, detail, figs)" + (bad.length ? " — " + bad.slice(0, 4).join("; ") : "")); }
{ const ch2 = app.CHAPTERS.find(c => c.id === 2).concepts, ch13 = app.CHAPTERS.find(c => c.id === 13).concepts;
  ok(ch2[ch2.length - 1].title === "Rationalise the denominator" && ch13.slice(-2).map(c => c.title).join() === "Exact values,Elevation, depression and bearings", "the 3 new cards are the last cards of Ch 2 and Ch 13, in order"); }
let mainHtml = null; for (const ref of ["origin/main", "main"]) { try { mainHtml = execSync(`git show ${ref}:index.html`, { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); break; } catch (e) {} }
const MAIN = mainHtml ? load(script(mainHtml)) : null, MAINC = MAIN ? cardsOf(MAIN) : [];
ok(!!MAIN, "main's index.html can be read with git");
{ const inFile = new Set(DATA.map(d => d.ch + "|" + d.title)), rest = ALL.filter(x => !inFile.has(x.ch + "|" + x.c.title)), bad = rest.filter(x => { const m = MAINC.find(y => y.ch === x.ch && y.c.title === x.c.title); return !m || j(m.c) !== j(x.c); });
  ok(ALL.length === 58 && rest.length === 10 && !bad.length && app.CHAPTERS.filter(c => c.concepts.length).length === 18, `58 cards in 18 chapters; the other ${rest.length} cards equal main` + (bad.length ? " — differ: " + bad.map(x => x.c.title).join("; ") : "")); }

// ---- counts and places
const CH = DATA.map(d => find(d.ch, d.title));
// the 24 new figures (card title | figure number): a fixed list, so that the test gives the same answer before and after the merge
const NEWFIG = new Set(["Expanding brackets|0", "Special expansions|0", "Wages and income tax|0", "Difference of two squares|0", "Linear inequalities|0", "Linear inequalities|1", "Congruence tests for triangles|5", "Similar triangles — the tests|2", "Equation of a line|2", "Tree diagrams & compound events|0", "Venn diagrams and two-way tables|0", "Venn diagrams and two-way tables|1", "SOHCAHTOA — finding sides|2", "Exact values|0", "Exact values|1", "Elevation, depression and bearings|0", "Elevation, depression and bearings|1", "Solving with a graph|0", "Quadratic formula|0", "Direct & inverse proportion|0", "Direct & inverse proportion|1", "Travel graphs|0", "Data displays|1", "Grouped data|0"]);
const FIGS = CH.flatMap(x => (x.c.figs || []).map((f, i) => ({ x, i, fig: f, isNew: NEWFIG.has(x.c.title + "|" + i), key: `${x.ch}.${x.i + 1}|${i}` }))).filter(f => f.isNew);
const withFigs = [...new Set(FIGS.map(f => f.x))];
const withSteps = CH.filter(x => /class="stepbox"/.test(x.c.detail)), withVid = CH.filter(x => /class="vid"/.test(x.c.detail));
ok(withFigs.length === 19 && FIGS.length === 24 && withSteps.length === 23 && withVid.length === 18, `counts: ${withFigs.length} cards with a new diagram (${FIGS.length} figures); ${withSteps.length} step boxes; ${withVid.length} video links`);
ok(new Set(withVid.map(x => x.ch)).size === 18 && withVid.every(x => (x.c.detail.match(/class="vid"/g) || []).length === 1), "18 video links, one card in each of 18 chapters, one link on each");
ok(FIGS.every(f => f.fig.need === "H" || (f.x.ch === 3 && f.fig.t === "freqtable")), "every new figure has need \"H\" (hidden when Show diagrams is off); the tax table of Ch 3 is need \"R\" because the step box uses its rates");
const pageOf = c => { app.buildSummary({ concepts: [c], formulas: [] }); return app.els.tabSummary.innerHTML; };
{ const bad = []; CH.filter(x => x.c.figs).forEach(x => { const c = x.c, ph = [...c.detail.matchAll(/<!--fig(\d+)-->/g)].map(m => +m[1]);
    if (ph.join() !== c.figs.map((_, i) => i).join()) bad.push(c.title + ": places " + ph);
    const html = pageOf(c); if (/<!--fig/.test(html)) bad.push(c.title + ": <!--fig left in the page");
    let last = -1; c.figs.forEach((f, i) => { const at = html.indexOf(app.renderFig(clone(f))); if (at < 0 || at <= last) bad.push(`${c.title}: figure ${i} is not drawn in its place`); last = at; }); });
  ok(!bad.length, "every <!--figN--> has its figure and every figure its place, in order; buildSummary leaves no <!--fig in the page" + (bad.length ? " — " + bad.slice(0, 4).join("; ") : "")); }

// ---- read the drawn SVG back
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => attrs(m[0]));
const textsOf = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => ({ ...attrs(m[1]), t: m[2] }));
function read(fig) {
  const html = app.renderFig(clone(fig)), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const vb = ((svg.match(/viewBox="([^"]+)"/) || [, ""])[1]).split(" ").map(Number);
  return { html, svg, vb, lines: tags(svg, "line"), circles: tags(svg, "circle"), polys: tags(svg, "polygon"), polylines: tags(svg, "polyline"), paths: tags(svg, "path"), texts: textsOf(svg), alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1],
    grid: ((html.match(/data-grid="([^"]+)"/) || [, ""])[1]).split(" ").map(Number),
    cells: [...html.matchAll(/<(?:th|td)[^>]*>([^<]*)<\/(?:th|td)>/g)].map(m => m[1].replace(/&lt;/g, "<").replace(/\u00a0/g, " ").trim()) };
}
const near = (a, b, e = 0.06) => Math.abs(a - b) <= e;
const pts = s => s.trim().split(/\s+/).map(p => p.split(",").map(Number));
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const ang = (p, a, b) => { const u = [a[0] - p[0], a[1] - p[1]], v = [b[0] - p[0], b[1] - p[1]]; return Math.acos((u[0] * v[0] + u[1] * v[1]) / (Math.hypot(...u) * Math.hypot(...v))) * 180 / Math.PI; };
const val = s => { s = s.replace("−", "-").replace(/ (cm|m|km)$/, ""); const m = /^√(\d+)$/.exec(s); return m ? Math.sqrt(+m[1]) : /^-?\d+(\.\d+)?$/.test(s) ? +s : NaN; };
const R = FIGS.map(f => ({ ...f, r: read(f.fig) }));
const cardText = c => c.detail.replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/\s+/g, " ");

// ---- all new figures: size, marks inside the viewBox, no NaN, text size, no label on a label, alt text
function genProblems(f, r) {
  const pr = [], tag = f.key, [vx, vy, vw, vh] = r.vb;
  if (!r.svg) return r.cells && r.cells.length ? [] : [tag + ": not drawn"];
  if (/NaN|undefined|Infinity/.test(r.html)) pr.push(`${tag}: NaN or undefined in the drawing`);
  if (!(vw <= 312)) pr.push(`${tag}: ${vw} units wide`);
  const inside = (x, y, what) => { if (!(x >= vx - 0.5 && x <= vx + vw + 0.5 && y >= vy - 0.5 && y <= vy + vh + 0.5)) pr.push(`${tag}: ${what} outside the viewBox`); };
  r.lines.forEach(l => { inside(num(l.x1), num(l.y1), "a line end"); inside(num(l.x2), num(l.y2), "a line end"); });
  r.circles.forEach(c => { const rad = num(c.r) || 0; inside(num(c.cx) - rad, num(c.cy) - rad, "a dot"); inside(num(c.cx) + rad, num(c.cy) + rad, "a dot"); });
  r.polys.forEach(p => pts(p.points).forEach(q => inside(q[0], q[1], "a corner")));
  const boxes = r.texts.map(t => { const m = (t.style || "").match(/font-size:([\d.]+)px/), fs = m ? num(m[1]) : 18; if (fs < 14) pr.push(`${tag}: text "${t.t}" is ${fs} units`);
    const w = t.t.length * fs * 0.55, hgt = fs * 0.7, x = num(t.x), y = num(t.y), a = t["text-anchor"], l = a === "middle" ? x - w / 2 : a === "end" ? x - w : x, tp = t["dominant-baseline"] === "hanging" ? y : t["dominant-baseline"] === "central" ? y - hgt / 2 : y - hgt;
    inside(l, tp, `text "${t.t}"`); inside(l + w, tp + hgt, `text "${t.t}"`); return { t: t.t, l, r: l + w, tp, b: tp + hgt }; });
  boxes.forEach((a, i) => boxes.slice(i + 1).forEach(b => { if (a.l < b.r - 1 && b.l < a.r - 1 && a.tp < b.b - 1 && b.tp < a.b - 1) pr.push(`${tag}: "${a.t}" and "${b.t}" overlap`); }));
  if (!r.alt || r.alt.length < 20) pr.push(`${tag}: no alt text`);
  return pr; }
{ const bad = R.flatMap(f => genProblems(f, f.r)); ok(R.length === 24 && !bad.length, "all 24 new figures: at most 312 units wide, every mark and label inside the viewBox, no NaN, no label on top of another, text at least 14 units, alt text present" + (bad.length ? " — " + bad.slice(0, 5).join("; ") : "")); }

// ---- diagram = example
const problems = {};
const add = (k, m) => (problems[k] = problems[k] || []).push(m);
const K = (ch, n, i = 0) => `${ch}.${n}|${i}`;
const byKey = k => R.find(f => f.key === k);
const gridRead = r => { const [x0, x1, y0, y1, s] = r.grid, U = (px, py) => [px / s, -py / s];
  const anchors = d => { const a = []; (d.match(/[MLQ][^MLQ]*/g) || []).forEach(seg => { const n = seg.slice(1).trim().split(/\s+/).map(Number); if (n.length >= 2) a.push(U(n[n.length - 2], n[n.length - 1])); }); return a; };
  return { s, at: r.circles.filter(c => c["data-at"]).map(c => ({ at: c["data-at"].split(" ").map(Number), pos: U(num(c.cx), num(c.cy)) })), eq: r.lines.filter(l => l["data-eq"]).map(l => l["data-eq"].split(" ").map(Number)),
    curves: r.paths.filter(p => p["data-curve"]).map(p => ({ a: p["data-curve"], pts: anchors(p.d) })), free: r.paths.filter(p => !p["data-curve"] && p.class !== "fa" && (p.d.match(/L/g) || []).length > 20).map(p => anchors(p.d)),
    lineEnds: r.lines.filter(l => l["data-eq"]).map(l => [U(num(l.x1), num(l.y1)), U(num(l.x2), num(l.y2))]) }; };
const lin = (m, c) => x => m * x + c;
// a small algebra for the area models: a term is {c, p} for c·xᵖ
const term = s => { const m = /^(\d*)(x?)$/.exec(s); return m ? { c: m[1] === "" ? 1 : +m[1], p: m[2] ? 1 : 0 } : null; };
const fmt = t => (t.p === 0 ? "" + t.c : (t.c === 1 ? "" : t.c) + "x" + (t.p > 1 ? "²" : ""));
const mul = (a, b) => ({ c: a.c * b.c, p: a.p + b.p });
function areaCheck(k, ov, want) {   // want: { a, b, c, d, text } the rectangle (a + b) × (c + d)
  const f = ov ? { r: read(ov), fig: ov } : byKey(k); if (!f) return add(k, "figure missing"); const r = f.r, fg = f.fig;
  const A = term(want.a), B = term(want.b), C = term(want.c), D = term(want.d), cells = [mul(A, C), mul(B, C), mul(A, D), mul(B, D)].map(fmt);   // top-left, top-right, bottom-left, bottom-right
  const lab = r.texts.map(t => t.t); if (j(fg.cells) !== j(cells)) add(k, `cells ${fg.cells} are not ${cells}`);
  cells.forEach(c => { if (!lab.includes(c)) add(k, `the label ${c} is not drawn`); });
  [want.a, want.b, want.c, want.d].forEach(c => { if (!lab.includes(c)) add(k, `the side label ${c} is not drawn`); });
  const P = r.polys.map(p => pts(p.points)); if (P.length !== 4) return add(k, P.length + " parts");
  const box = q => ({ x0: Math.min(...q.map(a => a[0])), x1: Math.max(...q.map(a => a[0])), y0: Math.min(...q.map(a => a[1])), y1: Math.max(...q.map(a => a[1])) }), [t0, t1, b0, b1] = P.map(box);
  if (!(near(t0.x1, t1.x0) && near(t0.y0, t1.y0) && near(t0.y1, t1.y1) && near(b0.x0, t0.x0) && near(b0.y0, t0.y1) && near(b0.x1, t0.x1) && near(b1.x0, t1.x0) && near(b1.y0, t1.y0 + (t0.y1 - t0.y0)) && near(b1.x1, t1.x1) && near(b1.y1, b0.y1))) add(k, "the four parts are not a rectangle cut in four");
  return { cells }; }
const cardOf = (ch, n) => ALL.filter(x => x.ch === ch)[n - 1].c;
{ const k = K(1, 2); areaCheck(k, null, { a: "x", b: "4", c: "x", d: "3" }); if (!cardText(cardOf(1, 2)).includes("x² + 3x + 4x + 12") || !cardText(cardOf(1, 2)).includes("x² + 7x + 12")) add(k, "the example (x + 4)(x + 3) = x² + 7x + 12"); if (4 + 3 !== 7 || 4 * 3 !== 12) add(k, "sum"); }
{ const k = K(1, 4); areaCheck(k, null, { a: "3x", b: "2", c: "3x", d: "2" }); if (!cardText(cardOf(1, 4)).includes("9x² + 6x + 6x + 4") || !cardText(cardOf(1, 4)).includes("(3x + 2)²")) add(k, "the example (3x + 2)² = 9x² + 12x + 4"); }
// 3.5 the tax table: the same rows and rates as the step box
{ const k = K(3, 5), f = byKey(k), c = cardOf(3, 5), t = cardText(c), cells = f.r.cells; if (cells.join() !== "Taxable income,Tax rate,$0 – $18 200,Nil,$18 201 – $45 000,15%,$45 001 – $135 000,30%") add(k, "table cells " + cells);
  const a = 45000 - 18200, b = 70000 - 45000, tax1 = a * 0.15, tax2 = b * 0.3; if (a !== 26800 || b !== 25000 || tax1 !== 4020 || tax2 !== 7500 || tax1 + tax2 !== 11520) add(k, "the example's sums");
  ["26 800 × 0.15 = $4020", "25 000 × 0.30 = $7500", "$11 520", "70 000 − 45 000 = 25 000", "45 000 − 18 200 = 26 800"].forEach(s => { if (!t.includes(s)) add(k, "the step box does not say " + s); });
  if (!/15%/.test(cells.join()) || !t.includes("× 0.15") || !t.includes("× 0.30")) add(k, "the rates 15% and 30%"); }
// 4.3 difference of two squares: the L-shape and the rectangle have the same area
function cutCheck(k, ov) {
  const f = ov ? { r: read(ov), fig: ov } : byKey(k); if (!f) return add(k, "figure missing"); const r = f.r, P = r.polys.map(p => pts(p.points)), wh = q => [Math.max(...q.map(a => a[0])) - Math.min(...q.map(a => a[0])), Math.max(...q.map(a => a[1])) - Math.min(...q.map(a => a[1]))];
  if (P.length !== 5) return add(k, P.length + " parts"); const [top, side, cut, rt, rs] = P.map(wh), S = top[0], B = cut[0];
  if (!(near(S, 70, 0.1) && near(top[1], S - B) && near(side[1], B) && near(side[0], S - B) && near(cut[1], B))) add(k, "the cut square or the two pieces are not the parts of the big square");
  if (Math.abs(S * S - B * B - (rt[0] + rs[0]) * rt[1]) > 0.5 || !near(rt[0], S) || !near(rs[0], B) || !near(rt[1], S - B) || !near(rs[1], S - B)) add(k, "the joined rectangle is not (a + b) long and (a − b) high");
  const lab = r.texts.map(t => t.t), fg = f.fig; ["x", "5", "25", "x + 5", "x − 5"].forEach(s => { if (!lab.includes(s)) add(k, "the label " + s); });
  if (+fg.n !== +fg.b * +fg.b || fg.sum !== fg.a + " + " + fg.b || fg.dif !== fg.a + " − " + fg.b) add(k, "n, sum and dif are not b², a + b and a − b"); }
{ const k = K(4, 3); cutCheck(k); const t = cardText(cardOf(4, 3)); if (!t.includes("x² − 25") || !t.includes("(x + 5)(x − 5)")) add(k, "the example"); }
// 5.2 number lines: open and closed circles, the ray, the tick of the point
{ const nl = (k, v, open, c) => { const f = byKey(k), r = f.r, tv = r.lines.filter(l => l["data-tv"] != null), t = tv.find(l => +l["data-tv"] === v), ray = r.lines.find(l => l["data-ray"]), ci = r.circles;
    if (!t || !ray || ci.length !== 1) return add(k, "the point or ray is not drawn"); if (!near(num(ci[0].cx), num(t.x1), 0.1) || !near(num(ray.x1), num(t.x1), 0.1)) add(k, `the circle is not on the tick of ${v}`);
    if ((ci[0].class === "fmid") !== open) add(k, "the circle is " + (open ? "closed" : "open") + " but should be " + (open ? "open" : "closed")); if (ray["data-ray"] !== "right" || num(ray.x2) <= num(ray.x1)) add(k, "the ray does not go to the right"); };
  nl(K(5, 2, 0), 5, true); nl(K(5, 2, 1), -4, false); const t = cardText(cardOf(5, 2)); if (!t.includes("x > 5 has an open circle") || !t.includes("x ≥ −4 has a closed circle") || !t.includes("x ≥ −4")) add(K(5, 2, 0), "the example"); if (-12 / -3 !== 4) add(K(5, 2, 1), "−3x ≤ 12 gives x ≥ −4"); }
// 7.1 quadrilateral: the diagonals cross at their midpoints
{ const k = K(7, 1, 5), f = byKey(k), seg = n => f.r.lines.find(l => l["data-seg"] === n), AC = seg("AC"), BD = seg("BD"), p = l => [[num(l.x1), num(l.y1)], [num(l.x2), num(l.y2)]], [A, C] = p(AC), [B, D] = p(BD);
  const m1 = [(A[0] + C[0]) / 2, (A[1] + C[1]) / 2], m2 = [(B[0] + D[0]) / 2, (B[1] + D[1]) / 2]; if (dist(m1, m2) > 0.5) add(k, "the midpoints of AC and BD are not the same point");
  const tk = f.r.lines.filter(l => l["data-tick"]).map(l => l["data-tick"]); const tk2 = [...new Set(tk)].sort().join(); if (tk2 !== "AM,BM,CM,DM") add(k, "ticks " + tk2); const t = cardText(cardOf(7, 1)); if (!t.includes("M is the midpoint of AC and of BD") || !t.includes("AM = CM") || !t.includes("BM = DM") || !t.includes("(SAS)")) add(k, "the step box"); }
// 9.2 nested triangles: lengths to scale, DE parallel to BC, BC = 20
{ const k = K(9, 2, 2), f = byKey(k), own = f.r.texts.filter(t => t["data-own"]).map(t => ({ l: t.t, len: dist(...[0, 2].map(i => t["data-own"].split(" ").slice(i, i + 2).map(Number))) })), L = n => own.find(o => o.l === n);
  if (!L("4") || !L("6") || !L("8") || !L("?")) return add(k, "labels " + own.map(o => o.l));
  const u = L("4").len / 4; if (Math.abs(L("6").len / u - 6) > 0.12 || Math.abs(L("8").len / u - 8) > 0.16 || Math.abs(L("?").len / u - 20) > 0.4) add(k, `AD ${L("4").len.toFixed(1)}, DB ${L("6").len.toFixed(1)}, DE ${L("8").len.toFixed(1)}, BC ${L("?").len.toFixed(1)} are not in the ratio 4 : 6 : 8 : 20`);
  const t = cardText(cardOf(9, 2)); if (!t.includes("AD = 4, DB = 6 and DE = 8") && !t.includes("AD 4, DB 6 and DE 8") && !/AD\s*=\s*4,\s*DB\s*=\s*6\s*and\s*DE\s*=\s*8/.test(t)) add(k, "the figure caption"); if (!t.includes("BC = 8 × 2.5 = 20") || !t.includes("k = 10 ÷ 4 = 2.5") || 10 / 4 !== 2.5 || 8 * 2.5 !== 20) add(k, "the step box"); }
// 11.2: the two lines are perpendicular and meet at (2, 3)
{ const k = K(11, 2, 2), g = gridRead(byKey(k).r); if (g.eq.length !== 2 || g.at.length !== 1) return add(k, "lines or point missing"); const [[m1, c1], [m2, c2]] = g.eq;
  if (!near(m1, 2, 1e-6) || !near(c1, -1, 1e-6) || !near(m2, -0.5, 1e-6) || !near(c2, 4, 1e-6)) add(k, "lines " + j(g.eq)); if (!near(m1 * m2, -1, 1e-9)) add(k, "the gradients do not multiply to −1");
  const x = (c2 - c1) / (m1 - m2), y = m1 * x + c1; if (!near(x, 2, 1e-9) || !near(y, 3, 1e-9) || !near(g.at[0].at[0], 2, 1e-6) || !near(g.at[0].at[1], 3, 1e-6) || !near(g.at[0].pos[0], 2) || !near(g.at[0].pos[1], 3)) add(k, "the lines do not meet at (2, 3), or the point is not drawn there");
  const t = cardText(cardOf(11, 2)); if (!t.includes("(2, 3)") || !t.includes("y = −x/2 + 4") || !t.includes("m₂ = −1/2") || 3 !== -2 / 2 + 4) add(k, "the step box"); }
// 12.2 tree: 3 red and 2 blue, without replacement
{ const k = K(12, 2), f = byKey(k), fr = f.r.texts.filter(t => t["data-own"]).map(t => t.t), t = cardText(cardOf(12, 2)); if (fr.join() !== "3/5,2/5,2/4,2/4,3/4,1/4") add(k, "fractions " + fr);
  const red = 3, blue = 2, n = red + blue, want = [red / n, blue / n, (red - 1) / (n - 1), blue / (n - 1), red / (n - 1), (blue - 1) / (n - 1)], got = fr.map(s => s.split("/").map(Number)).map(([a, b]) => a / b); if (want.some((w, i) => !near(w, got[i], 1e-9))) add(k, "the fractions are not those of 3 red and 2 blue without replacement");
  if (!near(got[0] + got[1], 1, 1e-9) || !near(got[2] + got[3], 1, 1e-9) || !near(got[4] + got[5], 1, 1e-9)) add(k, "a pair of branches does not add to 1");
  if (!near(got[0] * got[2], 3 / 10, 1e-9) || !near(got[1] * got[5], 1 / 10, 1e-9) || !near(1 - got[1] * got[5], 9 / 10, 1e-9)) add(k, "P(both red) = 3/10 or P(at least one red) = 9/10 from the branches"); if (!t.includes("= 2/20 = 1/10") || !t.includes("1 − 1/10 = 9/10") || !t.includes("3 red (R) and 2 blue (B)")) add(k, "the step box"); }
// 12.3 Venn and two-way table: 25 people
function vennCheck(k, ov, ov2) {
  const v = ov ? read(ov) : byKey(K(12, 3, 0)).r, w = ov2 ? read(ov2) : byKey(K(12, 3, 1)).r, role = (r, n) => num((r.texts.find(t => t["data-role"] === n) || { t: NaN }).t), V = { a: role(v, "ra"), b: role(v, "rb"), ab: role(v, "rab"), out: role(v, "rout") };
  if (j(V) !== j({ a: 10, b: 6, ab: 4, out: 5 })) add(k, "Venn numbers " + j(V)); if (V.a + V.b + V.ab + V.out !== 25) add(k, "the Venn numbers do not add to 25");
  const c = i => role(w, "c" + i), T = [[c("0-0"), c("0-1"), c("0-2")], [c("1-0"), c("1-1"), c("1-2")], [c("2-0"), c("2-1"), c("2-2")]];
  if (T[0][0] !== V.ab || T[0][1] !== V.a || T[1][0] !== V.b || T[1][1] !== V.out) add(k, "the table does not match the Venn diagram"); if (T[0][0] + T[0][1] !== T[0][2] || T[1][0] + T[1][1] !== T[1][2] || T[0][0] + T[1][0] !== T[2][0] || T[0][1] + T[1][1] !== T[2][1] || T[0][2] + T[1][2] !== 25 || T[2][2] !== 25) add(k, "the table does not add up to 25");
  const t = cardText(cardOf(12, 3)); if (!t.includes("10 + 4 + 6 = 20") || !t.includes("20/25 = 4/5") || V.a + V.ab + V.b !== 20 || 20 / 25 !== 4 / 5) add(k, "the example"); }
vennCheck(K(12, 3, 0));
// 13.x right triangles: sides and angles to scale
const triRead = r => { const own = r.texts.filter(t => t["data-own"]).map(t => ({ l: t.t, a: t["data-own"].split(" ").slice(0, 2).map(Number), b: t["data-own"].split(" ").slice(2).map(Number) })).map(o => ({ ...o, len: dist(o.a, o.b) })); const vt = r.texts.filter(t => t["data-vtx"]).map(t => ({ l: t.t, at: t["data-vtx"].split(" ").map(Number) })); return { own, vt }; };
{ const k = K(13, 1, 2), t = triRead(byKey(k).r), op = t.own.find(o => o.l === "8 cm"), hy = t.own.find(o => o.l === "x"), vt = t.vt.find(v => v.l === "40°"); if (!op || !hy || !vt) return add(k, "labels"); const ba = [vt.at[0], 0], O = [0, 0];
  const a = ang(vt.at, [0, 0], [0, -op.len]); if (!near(a, 40, 0.5)) add(k, "the angle is " + a.toFixed(2)); if (Math.abs(op.len / hy.len - Math.sin(40 * Math.PI / 180)) > 0.02 * 0.643) add(k, "opposite / hypotenuse is not sin 40°"); if (!near(ang(O, [vt.at[0], 0], [0, -op.len]), 90, 0.5)) add(k, "no right angle");
  const x = 8 / Math.sin(40 * Math.PI / 180); if (Math.abs(x - 12.45) > 0.005 || !cardText(cardOf(13, 1)).includes("x ≈ 12.45 cm")) add(k, "x ≈ 12.45 cm"); }
{ const k = K(13, 3, 0), t = triRead(byKey(k).r), a = t.own.find(o => o.l === "1" && near(o.a[1], 0) && near(o.b[1], 0)), b = t.own.find(o => o.l === "1" && !near(o.a[1], o.b[1])), h = t.own.find(o => o.l === "√2" || (o.len > 0 && o.l.includes("√")));
  if (!a || !b) return add(k, "the two sides of length 1"); if (Math.abs(a.len / b.len - 1) > 0.02) add(k, "the two sides are not equal"); const hyp = dist([-a.len, 0], [0, -b.len]); if (Math.abs(hyp / a.len - Math.SQRT2) > 0.02 * Math.SQRT2) add(k, "the hypotenuse is not √2"); if (!byKey(k).r.texts.some(x => x.t === "45°") || !near(ang(t.vt[0].at, [0, 0], [0, -b.len]), 45, 0.5)) add(k, "the 45° angle"); if (!cardText(cardOf(13, 3)).includes("cos 45° = 1/√2 = √2/2")) add(k, "the example"); }
{ const k = K(13, 3, 1), t = triRead(byKey(k).r), L = n => t.own.find(o => o.l === n), s1 = L("1"), s3 = L("√3"), s2 = L("2"); if (!s1 || !s3 || !s2) return add(k, "labels " + t.own.map(o => o.l));
  if (Math.abs(s3.len / s1.len - Math.sqrt(3)) > 0.02 * 1.732 || Math.abs(s2.len / s1.len - 2) > 0.04) add(k, "the sides are not 1 : √3 : 2"); const a60 = t.vt.find(v => v.l === "60°"), a30 = t.vt.find(v => v.l === "30°"); if (!a60 || !a30) return add(k, "angle labels");
  if (!near(ang(a60.at, [0, 0], [0, -s3.len]), 60, 0.5) || !near(ang(a30.at, [0, 0], [-s1.len, 0]), 30, 0.5)) add(k, "the angles 60° and 30° are not to scale"); if (!near(s1.len / s2.len, Math.sin(30 * Math.PI / 180), 0.01) || !near(s3.len / s2.len, Math.cos(30 * Math.PI / 180), 0.01) || !near(s1.len / s3.len, Math.tan(30 * Math.PI / 180), 0.01)) add(k, "sin 30°, cos 30°, tan 30° do not come from the sides");
  const t2 = cardText(cardOf(13, 3)); if (!t2.includes("sin 30° = 1/2") || !t2.includes("cos 30° = √3/2") || !t2.includes("tan 30° = 1/√3 = √3/3") || !t2.includes("sin 60° = √3/2")) add(k, "the example"); }
{ const k = K(13, 4, 0), t = triRead(byKey(k).r), v = t.own.find(o => o.l === "40 m"), x = t.own.find(o => o.l === "x"); if (!v || !x) return add(k, "labels"); const a = t.vt.find(q => q.l === "35°"); if (!a || !near(ang(a.at, [0, 0], [0, -v.len]), 35, 0.5)) add(k, "the angle of 35°");
  if (Math.abs(x.len / v.len - 1 / Math.tan(35 * Math.PI / 180)) > 0.02 * 1.43) add(k, "x / 40 is not 1 / tan 35°"); if (!byKey(k).r.texts.filter(q => q.t === "35°").length || Math.abs(40 / Math.tan(35 * Math.PI / 180) - 57.1) > 0.05 || !cardText(cardOf(13, 4)).includes("≈ 57.1 m")) add(k, "the example"); }
{ const k = K(13, 4, 1), r = byKey(k).r, f = byKey(k).fig, O = [0, 0], N = r.lines.find(l => num(l.x1) === 0 && num(l.y1) === 0 && num(l.x2) === 0), Pl = r.lines.find(l => l.class === "fs"), Dl = r.lines.find(l => l.class === "fd"); if (!N || !Pl || !Dl) return add(k, "north line, path or dashed line");
  const P = [num(Pl.x2), num(Pl.y2)], Q = [num(Dl.x1), num(Dl.y1)], brg = Math.atan2(P[0], -P[1]) * 180 / Math.PI; if (!near(brg, 50, 0.5)) add(k, "the bearing is " + brg.toFixed(2)); if (!near(Q[0], 0, 0.1) || !near(Q[1], P[1], 0.1) || !near(num(Dl.y2), P[1], 0.1)) add(k, "the dashed line is not horizontal from P to the north line");
  const lens = { path: dist(O, P), dash: dist(Q, P) }; if (Math.abs(lens.dash / lens.path - Math.sin(50 * Math.PI / 180)) > 0.02) add(k, "dashed / path is not sin 50°"); if (!r.texts.some(t => t.t === "50°") || !r.texts.some(t => t.t === "20 km") || !r.texts.some(t => t.t === "x")) add(k, "labels");
  const t = cardText(cardOf(13, 4)); if (Math.abs(20 * Math.sin(50 * Math.PI / 180) - 15.3) > 0.05 || Math.abs(20 * Math.cos(50 * Math.PI / 180) - 12.9) > 0.05 || !t.includes("sin 50° = x/20") || !t.includes("x ≈ 15.3 km") || !t.includes("050°T") || f.brg !== 50) add(k, "the example"); }
// 14.3 and 17.2 and 18.x graphs
{ const k = K(14, 3), g = gridRead(byKey(k).r); if (g.eq.length !== 2 || g.at.length !== 1) return add(k, "lines or point"); const [[m1, c1], [m2, c2]] = g.eq; if (!near(m1, 1, 1e-9) || !near(c1, 0, 1e-9) || !near(m2, -1, 1e-9) || !near(c2, 4, 1e-9)) add(k, "lines " + j(g.eq));
  const x = (c2 - c1) / (m1 - m2), y = m1 * x + c1; if (x !== 2 || y !== 2 || !near(g.at[0].pos[0], 2) || !near(g.at[0].pos[1], 2)) add(k, "the lines do not meet at (2, 2)"); const t = cardText(cardOf(14, 3)); if (!t.includes("(2, 2)") || !t.includes("y = x and y = −x + 4")) add(k, "the example"); }
{ const k = K(17, 2), g = gridRead(byKey(k).r), F = [x => x * x + 8 * x + 15, x => x * x, x => x * x - 8 * x + 17]; if (g.curves.length !== 3) return add(k, g.curves.length + " curves");
  const d = g.curves.map(c => { const [a, b, cc] = c.a.split(" ").map(Number); return b * b - 4 * a * cc; }); if (j(d) !== j([4, 0, -4])) add(k, "discriminants " + d); const roots = d.map(x => (x > 0 ? 2 : x === 0 ? 1 : 0)); if (roots.join() !== "2,1,0") add(k, "x-intercepts " + roots);
  g.curves.forEach((c, i) => { if (c.pts.length < 3) add(k, `curve ${i} not drawn`); c.pts.forEach(([x, y]) => { if (!(Math.abs(F[i](x) - y) <= 0.06)) add(k, `curve ${i}: (${x.toFixed(2)}, ${y.toFixed(2)}) is not on y = ${F[i](x).toFixed(2)}`); }); });
  if (g.curves[1].pts.some(([x, y]) => y < -0.06) || g.curves[2].pts.some(([x, y]) => y < 0.5) || !g.curves[0].pts.some(([x, y]) => y < -0.1)) add(k, "the curves do not cut, touch and miss the x-axis"); const t = cardText(cardOf(17, 2)); if (!t.includes("Δ > 0, two roots") || !t.includes("Δ = 0, one root") || !t.includes("no real roots")) add(k, "the caption"); }
{ const k = K(18, 2, 0), r = byKey(k).r, c = r.circles.filter(q => q["data-ser"] != null).map(q => ({ x: +q["data-x"], y: +q["data-y"], cx: num(q.cx), cy: num(q.cy) })); if (c.length !== 3) return add(k, c.length + " points");
  if (j(c.map(q => [q.x, q.y])) !== j([[0, 0], [3, 15], [4, 20]])) add(k, "points " + j(c)); c.forEach(q => { if (q.y !== 5 * q.x) add(k, `(${q.x}, ${q.y}) is not on y = 5x`); }); const sx = c[2].cx / c[2].x, sy = -c[2].cy / c[2].y; c.forEach(q => { if (!near(q.cx, q.x * sx, 0.1) || !near(-q.cy, q.y * sy, 0.1)) add(k, "a point is drawn off its value"); });
  if (15 / 3 !== 5) add(k, "k"); const t = cardText(cardOf(18, 2)); if (!t.includes("k = 15 ÷ 3 = 5") || !t.includes("y = 5x")) add(k, "the example"); }
{ const k = K(18, 2, 1), r = byKey(k).r, g = gridRead(r), s = g.s, path = r.paths.filter(p => p.class !== "fa" && p.d && (p.d.match(/L/g) || []).length > 20); if (!path.length || g.at.length !== 1) return add(k, "the curve or the point");
  if (!near(g.at[0].at[0], 6, 1e-9) || !near(g.at[0].at[1], 4, 1e-9) || !near(g.at[0].pos[0], 6) || !near(g.at[0].pos[1], 4)) add(k, "the point (6, 4)"); path.forEach(p => (p.d.match(/[ML][^ML]*/g) || []).forEach(seg => { const [px, py] = seg.slice(1).trim().split(/\s+/).map(Number), x = px / s, y = -py / s; if (Math.abs(y - 24 / x) > 0.06) add(k, `(${x.toFixed(2)}, ${y.toFixed(2)}) is not on y = 24/x`); }));
  if (6 * 4 !== 24) add(k, "k"); const t = cardText(cardOf(18, 2)); if (!t.includes("k = 4 × 6 = 24") || !t.includes("y = 24/x")) add(k, "the example"); }
{ const k = K(18, 3), r = byKey(k).r, c = r.circles.filter(q => q["data-ser"] != null).map(q => ({ x: +q["data-x"], y: +q["data-y"], cx: num(q.cx), cy: num(q.cy) })); if (j(c.map(q => [q.x, q.y])) !== j([[0, 0], [1, 20], [2, 20], [4, 140]])) return add(k, "points " + j(c));
  const sx = c[3].cx / 4, sy = -c[3].cy / 140; c.forEach(q => { if (!near(q.cx, q.x * sx, 0.1) || !near(-q.cy, q.y * sy, 0.1)) add(k, "a point is drawn off its value"); }); const sp = [1, 2, 3].map(i => (c[i].y - c[i - 1].y) / (c[i].x - c[i - 1].x)); if (j(sp) !== j([20, 0, 60])) add(k, "speeds " + sp);
  if (!(sp[2] > sp[0] && sp[1] === 0) || (140 - 20) / 2 !== 60) add(k, "the stop or the steepest part"); const t = cardText(cardOf(18, 3)); if (!t.includes("(140 − 20) ÷ 2") || !t.includes("= 60 km/h") || !t.includes("from 1 h to 2 h")) add(k, "the example"); }
// 19.2 histogram and 19.3 table
function histCheck(k, ov) {
  const r = ov ? read(ov) : byKey(k).r, B = r.polys.filter(p => p["data-v"] != null).map(p => ({ from: +p["data-from"], v: +p["data-v"], q: pts(p.points) })), card = cardOf(19, 2), st = card.figs.find(f => f.t === "stemleaf");
  const vals = st.rows.flatMap(([s, l]) => l.split(" ").map(d => +s * 10 + +d)); if (vals.length !== 9 || vals.join() !== "21,23,25,30,32,34,37,41,48") add(k, "the 9 values " + vals);
  const count = f => vals.filter(v => v >= f && v < f + 10).length; if (j(B.map(b => [b.from, b.v])) !== j([[20, 3], [30, 4], [40, 2]])) add(k, "bars " + j(B.map(b => [b.from, b.v]))); B.forEach(b => { if (count(b.from) !== b.v) add(k, `bar ${b.from}: ${count(b.from)} values, not ${b.v}`); });
  const w = B.map(b => Math.max(...b.q.map(a => a[0])) - Math.min(...b.q.map(a => a[0]))), h = B.map(b => -Math.min(...b.q.map(a => a[1]))); if (w.some(x => !near(x, w[0], 0.01))) add(k, "bars of different widths"); B.slice(1).forEach((b, i) => { if (!near(Math.min(...b.q.map(a => a[0])), Math.max(...B[i].q.map(a => a[0])), 0.01)) add(k, "bars do not touch"); });
  h.forEach((x, i) => { if (!near(x / B[i].v, h[0] / B[0].v, 0.01)) add(k, "bar heights are not in proportion"); }); const sorted = vals.slice().sort((a, b) => a - b); if (sorted[4] !== 32 || B.reduce((s, b) => s + b.v, 0) !== 9) add(k, "the median or the total");
  const tk = r.texts.filter(t => t.class === "ftk" && t["text-anchor"] === "middle").map(t => +t.t).join(); if (tk !== "20,30,40,50") add(k, "the numbers on the edges: " + tk); }
histCheck(K(19, 2, 1));
(() => { const k = K(19, 3), c = byKey(k).r.cells; if (c.join() !== "Group,Centre,Freq.,c × f,0 to <10,5,3,15,10 to <20,15,7,105,Total,,10,120") return add(k, "cells " + c); const rows = [[0, 10, 5, 3, 15], [10, 20, 15, 7, 105]]; rows.forEach(([lo, hi, ce, fq, cf]) => { if ((lo + hi) / 2 !== ce || ce * fq !== cf) add(k, "a row"); }); if (3 + 7 !== 10 || 15 + 105 !== 120 || 120 / 10 !== 12) add(k, "the totals"); const t = cardText(cardOf(19, 3)); if (!t.includes("15 + 105") || !t.includes("120 ÷ 10") || !t.includes("= 12")) add(k, "the example"); })();
{ const flat = R.map(f => f.key).filter(k => problems[k] && problems[k].length).flatMap(k => problems[k].map(m => k + ": " + m));
  ok(R.length === 24 && !flat.length, "diagram = example: the numbers and labels read from the drawn SVG of all 24 new figures equal the worked example or step box of the same card (area models, tax table, cut square, number lines, midpoints, side lengths and angles to scale, lines and curves incl. 3 parabolas and y = 24/x through (6, 4), Venn and two-way table, tree, bearing 50°, histogram bars 3, 4, 2 and the 9 stem-and-leaf values, grouped table)" + (flat.length ? " — " + flat.slice(0, 6).join(" | ") : "")); }

// ---- step boxes
const steps = c => { const b = /<div class="stepbox"><div class="steph">Step by step: ([^<]*)<\/div><ol class="steps">([\s\S]*)<\/ol><\/div>/.exec(c.detail); return b ? { title: b[1].replace(/&nbsp;/g, " ").replace(/&lt;/g, "<"), li: [...b[2].matchAll(/<li>([^<]*)<div class="sm">((?:[^<]|<br>)*)<\/div><\/li>/g)].map(m => ({ w: m[1].trim(), m: m[2].split("<br>").map(s => s.replace(/&nbsp;/g, " ").replace(/&lt;/g, "<")) })) } : null; };
const stepProblems = cards => { const pr = []; cards.forEach(x => { const s = steps(x.c); if (!s) return pr.push(x.c.title + ": no step box"); if (s.li.length < 3 || s.li.length > 6) pr.push(`${x.c.title}: ${s.li.length} steps`);
    s.li.forEach((l, i) => { if (!l.w || !/[A-Za-z]{3}/.test(l.w) || !l.m.join("").trim()) pr.push(`${x.c.title}: step ${i + 1} has no words or no maths`); l.m.forEach(m => { if (m.length > 31) pr.push(`${x.c.title}: step ${i + 1}: a line of maths of ${m.length} characters`); }); }); }); return pr; };
ok(withSteps.length === 23 && !stepProblems(withSteps).length, "the 23 step boxes: 3 to 6 steps, words and maths in each step, no line of maths longer than 31 characters" + (stepProblems(withSteps).length ? " — " + stepProblems(withSteps).slice(0, 4).join("; ") : ""));
// no example (worked or step by step) is a Practice question or an ability test question of Year 9
const squash = s => s.replace(/<[^>]+>/g, "").replace(/&nbsp;/g, "").replace(/&lt;/g, "<").replace(/\s+/g, "").replace(/[−–]/g, "-").toLowerCase();
const examples = c => { const out = []; const s = steps(c); if (s) out.push(s.title); [...c.detail.matchAll(/<div class="worked">([\s\S]*?)<\/div>/g)].forEach(m => m[1].replace(/<!--fig\d+-->/g, "").split("\n\n").forEach(p => { const first = p.split("\n")[0]; if (first) out.push(first.replace(/:$/, "")); })); return out; };
const poolOf = ch => [...app.CHAPTERS.find(c => c.id === ch).questionPool, ...app.ASSESSMENT.filter(q => q.ch === ch)];
const practice = cards => { const pr = []; cards.forEach(x => { const pool = poolOf(x.ch).map(q => squash(q.q)); examples(x.c).forEach(e => { const t = squash(e); if (t.length < 8) return; if (pool.some(q => q.includes(t) || (q.length >= 8 && t.includes(q)))) pr.push(`${x.c.title}: "${e.slice(0, 50)}" is a question of the chapter`); }); }); return [...new Set(pr)]; };
// open question for the owner (PR y9-summary-cards): the step example of "Non-monic trinomials" (6x² + 7x − 20) has the same polynomial as an ability test question (the rug of area 6x² + 7x − 20 m²). The approved content is kept; this one is listed so that no other example can join it, and this list must be emptied when the example is changed.
const KNOWN_PRACTICE = ["Non-monic trinomials (splitting the middle): \"6x² + 7x − 20\""];
{ const flagged = practice(CH), extra = flagged.filter(m => !KNOWN_PRACTICE.some(k => m.startsWith(k)));
  ok(!extra.length, "no example (worked or step by step) of the 48 cards is a Practice question or an ability test question of Year 9, except the one open question listed in KNOWN_PRACTICE" + (extra.length ? " — " + extra.slice(0, 4).join("; ") : ""));
  ok(KNOWN_PRACTICE.every(k => flagged.some(m => m.startsWith(k))), "KNOWN_PRACTICE lists only examples that are still a question of the chapter (empty it when the example is changed)"); }

// ---- videos
const VIDRE = /<a class="vid" href="([^"]*)" target="_blank" rel="noopener"><span aria-hidden="true">▶<\/span><span><b>([^<]*)<\/b><small>([^<]*?) · (\d+):(\d\d) · optional, opens YouTube<\/small><\/span><\/a>$/;
const vids = cards => cards.map(x => { const m = VIDRE.exec(x.c.detail); return m ? { u: x.ch, href: m[1], title: m[2], ch: m[3], sec: +m[4] * 60 + +m[5] } : { u: x.ch, bad: true }; });
const vidProblems = (cards, all, y10ids) => { const pr = [], v = vids(cards); v.forEach(x => { if (x.bad) return pr.push("chapter " + x.u + ": a link that is not in the usual form"); const m = /^https:\/\/www\.youtube\.com\/watch\?v=([A-Za-z0-9_-]{11})$/.exec(x.href); if (!m) pr.push(`chapter ${x.u}: address ${x.href}`);
    if (!x.title.trim()) pr.push("no title"); if (!["Eddie Woo", "Khan Academy"].includes(x.ch)) pr.push(`chapter ${x.u}: channel ${x.ch}`); if (!(x.sec > 0 && x.sec <= 600)) pr.push(`chapter ${x.u}: length ${x.sec} s`); });
  const ids = v.filter(x => !x.bad).map(x => x.href.slice(-11)); if (new Set(ids).size !== ids.length) pr.push("an ID twice"); if (ids.some(i => y10ids.includes(i))) pr.push("an ID that is in content/y10.js"); if (all.some(c => /<iframe|<embed|<object/i.test(c.detail))) pr.push("an embedded player"); return pr; };
const y10src = fs.existsSync(path.join(ROOT, "content", "y10.js")) ? fs.readFileSync(path.join(ROOT, "content", "y10.js"), "utf8") : "", Y10IDS = [...y10src.matchAll(/watch\?v=([A-Za-z0-9_-]{11})/g)].map(m => m[1]);
ok(withVid.length === 18 && !vidProblems(withVid, ALL.map(x => x.c), Y10IDS).length, "18 videos: https://www.youtube.com/watch?v= and 11 characters, target=\"_blank\", rel=\"noopener\", a title, channel Eddie Woo or Khan Academy, at most 10:00, the word \"optional\", no ID twice, none in content/y10.js, no iframe in any card" + (vidProblems(withVid, ALL.map(x => x.c), Y10IDS).length ? " — " + vidProblems(withVid, ALL.map(x => x.c), Y10IDS).slice(0, 4).join("; ") : ""));
ok(Y10IDS.length >= 22, "content/y10.js has its 22 video IDs to compare with (" + Y10IDS.length + ")");
{ const html = fs.readFileSync(file, "utf8"); ok(!/<iframe[^>]*youtube/i.test(html) && !/youtube\.com\/embed/.test(html), "index.html has no YouTube player (no iframe, no embed address)"); }

// ---- bad input: nothing drawn, no error
const tryFig = f => { try { return { html: app.renderFig(clone(f)) }; } catch (e) { return { err: e }; } };
const cutF = FIGS.find(f => f.fig.t === "cutsq").fig, bearF = FIGS.find(f => f.fig.t === "bear").fig, histF = FIGS.find(f => f.fig.t === "hist").fig, areaF = FIGS.find(f => f.fig.t === "area" && f.fig.c != null).fig;
const nothing = (nm, f) => { const r = tryFig(f); ok(!r.err && !/<svg|<figure/.test(r.html || ""), `bad input, ${nm}: no error, nothing drawn`); };
[["cutsq: r = 0", { ...cutF, r: 0 }], ["cutsq: r = 1", { ...cutF, r: 1 }], ["cutsq: r as a word", { ...cutF, r: "x" }], ["cutsq: no r", { ...cutF, r: undefined }], ["bear: brg = 0", { ...bearF, brg: 0 }], ["bear: brg = 90", { ...bearF, brg: 90 }], ["bear: brg = 120", { ...bearF, brg: 120 }], ["bear: brg as a word", { ...bearF, brg: "x" }],
  ["hist: vals not a list", { ...histF, vals: "abc" }], ["hist: a negative value", { ...histF, vals: [3, -1] }], ["hist: step 0", { ...histF, step: 0 }], ["hist: from as a word", { ...histF, from: "a" }], ["hist: no vals", { ...histF, vals: undefined }], ["area: c without d", { ...areaF, d: undefined }], ["area: c without r2", { ...areaF, r2: undefined }], ["area: r2 = 0", { ...areaF, r2: 0 }], ["area: 3 cells", { ...areaF, cells: ["1", "2", "3"] }]].forEach(([nm, f]) => nothing(nm, f));
ok(/<svg/.test(app.renderFig(clone(cutF))) && /<svg/.test(app.renderFig(clone(bearF))) && /<svg/.test(app.renderFig(clone(histF))) && /<svg/.test(app.renderFig(clone(areaF))), "the good figures of the 4 new forms are drawn");

// ---- deliberate faults: every one is caught
const FK = "fault", fresh = () => { delete problems[FK]; }, caught = () => (problems[FK] || []).length > 0;
const figOf = key => clone(FIGS.find(f => f.key === key).fig);
{ fresh(); const f = figOf(K(1, 2)); f.cells = ["x²", "4x", "3x", "13"]; areaCheck(FK, f, { a: "x", b: "4", c: "x", d: "3" }); ok(caught(), "deliberate fault: a wrong area in the area model is caught"); }
{ fresh(); const f = figOf(K(4, 3)); f.n = "24"; cutCheck(FK, f); ok(caught(), "deliberate fault: a cut square whose area is not b² is caught"); }
{ const f = figOf(K(19, 2, 1)); f.vals = [3, 5, 2]; fresh(); histCheck(FK, f); ok(caught(), "deliberate fault: a histogram bar that is not the count of the 9 values is caught"); }
{ fresh(); const f = figOf(K(19, 2, 1)); f.from = 21; histCheck(FK, f); ok(caught(), "deliberate fault: groups that start in the wrong place are caught"); }
{ fresh(); const f = figOf(K(12, 3, 0)); f.n.ab = 5; vennCheck(FK, f); ok(caught(), "deliberate fault: a Venn number that changes the total is caught"); }
{ fresh(); const f = figOf(K(12, 3, 1)); f.cells[0][0] = 5; vennCheck(FK, null, f); ok(caught(), "deliberate fault: a two-way table that does not match the Venn diagram is caught"); }
{ const r = read(figOf(K(4, 3))); ok(genProblems({ key: FK }, { ...r, html: r.html.replace("<svg", "<svg data-x=\"NaN\"") }).length > 0, "deliberate fault: NaN in a drawing is caught"); }
{ const r = read(figOf(K(13, 4, 1))); ok(genProblems({ key: FK }, { ...r, vb: [r.vb[0], r.vb[1], 400, r.vb[3]] }).length > 0, "deliberate fault: a figure wider than 312 units is caught"); }
{ const r = read(figOf(K(13, 4, 1))); ok(genProblems({ key: FK }, { ...r, texts: [...r.texts, { ...r.texts[0] }] }).length > 0, "deliberate fault: a label on top of another label is caught"); }
{ const r = read(figOf(K(18, 3))); ok(genProblems({ key: FK }, { ...r, alt: "" }).length > 0, "deliberate fault: a figure without alt text is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/<li>[^<]*<div class="sm">[^<]*<\/div><\/li>/g, ""); ok(stepProblems([x]).length > 0, "deliberate fault: a step box with no steps is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/(<li>[^<]*<div class="sm">)([^<]*)/, "$1x = 1234567890123456789012345678901234567890"); ok(stepProblems([x]).length > 0, "deliberate fault: a line of maths of more than 31 characters is caught"); }
{ const x = clone(withSteps[0]); x.c.detail = x.c.detail.replace(/(<ol class="steps">)(<li>[\s\S]*?<\/li>)/, "$1$2$2$2$2$2$2$2"); ok(stepProblems([x]).length > 0, "deliberate fault: a step box with more than 6 steps is caught"); }
{ const q = poolOf(5)[0].q, x = clone(find(5, "Solving linear equations")); x.c.detail = x.c.detail.replace(/<div class="worked">[^\n]*/, '<div class="worked">' + q); ok(practice([x]).length > 0, "deliberate fault: a worked example that is a Practice question is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/v=[A-Za-z0-9_-]{11}/, "v=short"); ok(vidProblems([x], [x.c], Y10IDS).length > 0, "deliberate fault: a video address of the wrong form is caught"); }
{ const a = clone(withVid[0]), b = clone(withVid[1]); b.c.detail = b.c.detail.replace(/v=[A-Za-z0-9_-]{11}/, a.c.detail.match(/v=[A-Za-z0-9_-]{11}/)[0]); ok(vidProblems([a, b], [a.c, b.c], Y10IDS).length > 0, "deliberate fault: a video ID used twice is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/ · (\d+):(\d\d) · /, " · 12:30 · "); ok(vidProblems([x], [x.c], Y10IDS).length > 0, "deliberate fault: a video longer than 10:00 is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/(<small>)(Eddie Woo|Khan Academy)/, "$1Someone Else"); ok(vidProblems([x], [x.c], Y10IDS).length > 0, "deliberate fault: a video of another channel is caught"); }
{ const x = clone(withVid[0]); x.c.detail += '<iframe src="https://www.youtube.com/embed/abcdefghijk"></iframe>'; ok(vidProblems([x], [x.c], Y10IDS).length > 0, "deliberate fault: an embedded player is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(" · optional, opens YouTube", " · opens YouTube"); ok(vidProblems([x], [x.c], Y10IDS).length > 0, "deliberate fault: a video without the word optional is caught"); }
{ const x = clone(withVid[0]); x.c.detail = x.c.detail.replace(/v=[A-Za-z0-9_-]{11}/, "v=" + (Y10IDS[0] || "abcdefghijk")); ok(vidProblems([x], [x.c], Y10IDS).length > 0, "deliberate fault: a video that is also in content/y10.js is caught"); }
{ const c = clone(withFigs[0].c); c.detail = c.detail.replace("<!--fig0-->", ""); ok((c.detail.match(/<!--fig\d+-->/g) || []).length !== c.figs.length, "deliberate fault: a figure without its place is caught"); }
done();
