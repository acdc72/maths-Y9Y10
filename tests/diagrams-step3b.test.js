// feature/diagrams-step3b: parabolas and line graphs on the grid figure (docs/diagram-audit.md 5.10).
// 1. the 18 new questions (Ch 17: 4 A, 4 B, 4 C/D; Ch 11: 2 A, 2 B, 2 C/D) each have a grid figure, a hint and model answer;
// 2. every label is copied from the question (or card) text; a curve or line label carries data-crv and never needs the
//    last-resort spot (data-fb);
// 3. sketch rule (5.9) on the new figures: a numbered grid only when the question says "Use the graph" and the answer is a
//    number or a list of x-values (figure REQUIRED); every other new figure is a sketch (HELPFUL);
// 4. the answer never appears: no point, curve end or line end at an answer point, no marked turning point or intercept
//    that the question does not give, no drawn axis of symmetry, no label with the answer, alt text without the answer;
// 5. the curve lies on its equation: 10 points sampled along the drawn path are within 0.5 drawing units of the curve
//    y = f(x), with ONE unit for both axes (so equal units are checked too); the drawn curve covers the whole window;
//    the equation is read here by the test's own parser, not the app's;
// 6. alt text: "parabola opening upwards/downwards", the labels, and "Sketch" or the axis ranges;
// 7. Summary cards: Ch 17 "Graphs of quadratics" (sketch with a curve) and the Ch 11 C1 and C2 grid figures;
// 8. marking both ways: every answer and alt accepted, typical wrong answers rejected;
// 9. near-duplicates against every other Practice question and the assessment bank; cross-check collisions 0;
// 10. owner's review of PR #18: on every "Use the graph" grid (read: true) every whole number in the window has its number,
//    centred on its tick (within 1 unit), below the x-axis or left of the y-axis, with a halo, drawn after the curves and
//    lines; in every grid figure of the app (questions, cards, assessment bank) each point label's ink is at most 14 units
//    from its own point (the engine's ink estimate; figure_labels_ui.py measures the real ink), and no label needed the
//    last-resort spot.
// Usage: node diagrams-step3b.test.js [path/to/index.html]   (default: ../index.html)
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
    ";return{CHAPTERS,renderFig,figAlt,figCanvas,isCorrect,normalise,singleNumber,ASSESSMENT:typeof ASSESSMENT==='undefined'?[]:ASSESSMENT};")(document, { getItem: () => null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });
} catch (e) { console.log("FAIL the app script does not run: " + e.message); console.log("RESULT 0/1"); process.exit(1); }

const unesc = s => String(s).replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const plain = s => unesc(String(s).replace(/<[^>]+>/g, " "));
const squash = s => plain(s).replace(/\s+/g, "").replace(/−/g, "-");
const attrs = t => Object.fromEntries([...t.matchAll(/([\w-]+)="([^"]*)"/g)].map(m => [m[1], unesc(m[2])]));
const tags = (html, name) => [...html.matchAll(new RegExp(`<${name}\\b[^>]*?/?>(?:([^<]*)</${name}>)?`, "g"))].map(m => Object.assign(attrs(m[0]), { _text: m[1] != null ? unesc(m[1]) : "" }));
const num = s => +String(s).replace(/−/g, "-");
const list = (a, n = 6) => a.length ? " — " + a.slice(0, n).join(" | ") + (a.length > n ? ` (+${a.length - n} more)` : "") : "";
const parse = html => {
  const g = (html.match(/data-grid="([^"]+)"/) || [])[1], vb = (html.match(/viewBox="([^"]+)"/) || [])[1];
  if (!g || !vb) return null;
  const [x0, x1, y0, y1, u, step] = g.split(" ").map(Number), [vx, vy, vw, vh] = vb.split(" ").map(Number);
  return { x0, x1, y0, y1, u, step, sketch: /data-style="sketch"/.test(html), vb: [vx, vy, vx + vw, vy + vh], texts: tags(html, "text"), lines: tags(html, "line"),
    circles: tags(html, "circle"), polys: tags(html, "polygon"), paths: tags(html, "path") };
};
// the test's own reading of an equation y = f(x) (expanded or with brackets): returns f, or null
const fn = eq => { let t = String(eq).replace(/\s/g, "").replace(/[−–]/g, "-").replace(/²/g, "^2"); const m = t.match(/^y=(.+)$/); if (!m || /[a-wz]/i.test(m[1])) return null;
  t = m[1].replace(/(x|\([^()]*\))\^(\d)/g, "Math.pow($1,$2)").replace(/(\d|\))(?=[xM(])/g, "$1*").replace(/x(?=[\d(M])/g, "x*");
  try { const f = new Function("x", "return " + t); return isFinite(f(1.3)) ? f : null; } catch (e) { return null; } };
// points along a drawn path "M x y Q cx cy x y ..." (quadratic Bézier pieces), evaluated at t in pieces
const bez = d => { const runs = []; let cur = null; const tok = d.match(/[MQ]|-?[\d.]+/g); for (let i = 0; i < tok.length;) {
    if (tok[i] === "M") { cur = { p0: [+tok[i + 1], +tok[i + 2]], qs: [] }; runs.push(cur); i += 3; }
    else if (tok[i] === "Q") { const s = cur.qs.length ? cur.qs[cur.qs.length - 1].e : cur.p0; cur.qs.push({ s, c: [+tok[i + 1], +tok[i + 2]], e: [+tok[i + 3], +tok[i + 4]] }); i += 5; } else i++; }
  return runs; };
const at = (q, t) => [0, 1].map(k => (1 - t) * (1 - t) * q.s[k] + 2 * (1 - t) * t * q.c[k] + t * t * q.e[k]);

const all = app.CHAPTERS.flatMap(c => c.questionPool.map(q => Object.assign({ chId: c.id }, q)));
const S3A = ["11-1plqjo0", "11-0s1524v", "11-0637rfn", "11-0zb39gd", "11-08d5v6g", "11-077xaq3", "11-182h7ud", "11-0gbeiy6", "11-1x9uihf", "11-14m6b2r",
  "11-11e0i8g", "11-1i1s886", "11-0of6ihr", "11-0o5di72", "11-0vclqsv", "11-0mp6ob7"];
const NEWQ = all.filter(q => q.fig && q.fig.t === "grid" && !S3A.includes(q.id));
const lv = (qs, s) => qs.filter(q => s.includes(q.s)).length;

// ---- 1. which questions
const n17 = NEWQ.filter(q => q.chId === 17), n11 = NEWQ.filter(q => q.chId === 11);
ok(n17.length === 12 && lv(n17, "A") === 4 && lv(n17, "B") === 4 && lv(n17, "CD") === 4, `Ch 17: 12 new graph questions, 4 A, 4 B, 4 C/D (${n17.length}: ${lv(n17, "A")}, ${lv(n17, "B")}, ${lv(n17, "CD")})`);
ok(n11.length === 6 && lv(n11, "A") === 2 && lv(n11, "B") === 2 && lv(n11, "CD") === 2, `Ch 11: 6 new line questions, 2 A, 2 B, 2 C/D (${n11.length}: ${lv(n11, "A")}, ${lv(n11, "B")}, ${lv(n11, "CD")})`);
// feature/y9-additions adds one numbered grid with two lines in Ch 14 (14-0lar56i, "Use the graph of the lines ..."); it is the only exception
const Y9A = ["14-0lar56i"];
ok(NEWQ.length === 19 && NEWQ.every(q => q.chId === 11 || q.chId === 17 || Y9A.includes(q.id)) && NEWQ.filter(q => Y9A.includes(q.id)).length === 1,
  "the new grid figures are only in Ch 11 and Ch 17 (no other chapter in this step), and the one Year 9 additions grid in Ch 14 (14-0lar56i)");
ok(n17.every(q => (q.fig.curves || []).length === 1), "every new Ch 17 question draws its parabola (curves)");
ok(n11.every(q => (q.fig.lines || []).length === 1 && !q.fig.curves), "every new Ch 11 question draws one straight line");
ok(NEWQ.every(q => typeof q.h === "string" && q.h.length > 25 && q.a && Array.isArray(q.alts) && q.alts.length >= 1), "every new question has an answer, alternatives and a hint with the worked model answer");
ok(NEWQ.every(q => Array.isArray(q.fig.x) && Array.isArray(q.fig.y)), "every new figure gives its window (x and y ranges)");

// ---- 3. sketch rule (5.9) on the new figures
const isCoord = a => /^\(\s*[−-]?[\d.\/√]+\s*,\s*[−-]?[\d.\/√]+\s*\)$/.test(String(a).trim());
const isXList = a => /^x\s*=\s*[−-]?[\d.\/]+(\s*or\s*x\s*=\s*[−-]?[\d.\/]+)+$/.test(String(a).trim());
const isEq = a => /=/.test(String(a)) && !isXList(a);
const isNum = a => app.singleNumber(a) !== null;
const numbered = NEWQ.filter(q => q.fig.style !== "sketch"), sketches = NEWQ.filter(q => q.fig.style === "sketch");
ok(numbered.every(q => /^Use the graph/.test(q.q) && q.fig.need === "R" && (isNum(q.a) || isXList(q.a)) && !isCoord(q.a) && !isEq(q.a)),
  `numbered grids (${numbered.length}) only for "Use the graph" questions whose answer is a number or a list of x-values, and REQUIRED` + list(numbered.filter(q => !/^Use the graph/.test(q.q) || !(isNum(q.a) || isXList(q.a))).map(q => q.id)));
ok(sketches.every(q => !/Use the graph/.test(q.q) && q.fig.need === "H"), `every other new figure (${sketches.length}) is a HELPFUL sketch`);
ok(NEWQ.filter(q => isCoord(q.a) || isEq(q.a)).every(q => q.fig.style === "sketch"), "every new question whose answer is a coordinate or an equation has a sketch");
ok(NEWQ.every(q => !!q.fig.read === (q.fig.style !== "sketch" && /^Use the graph/.test(q.q))), 'the 7 "Use the graph" grids, and only they, are read grids (read: true)');
ok(numbered.length === 7 && sketches.length === 12, `7 numbered grids (3 in each chapter, and 1 in Ch 14) and 12 sketches (${numbered.length}, ${sketches.length})`);
ok(isXList("x=1 or x=5") && !isEq("x=1 or x=5") && isEq("x=−1") && isEq("y=x²−3x−4") && isEq("b=4, c=5") && isCoord("(3,−2)"), "the rule's answer checks: x=1 or x=5 is a list of x-values; x=−1, y=x²−3x−4 and b=4, c=5 are equations");

// ---- per figure checks (new questions and the new card figures)
const cardFigs = [];
app.CHAPTERS.forEach(c => c.concepts.forEach((k, i) => (k.figs || []).forEach((f, j) => { if (f.t === "grid") cardFigs.push({ id: `Ch ${c.id} card "${k.title}" fig ${j}`, text: plain(k.title + " " + k.summary + " " + k.detail), f, card: k }); })));
const items = [...NEWQ.map(q => ({ id: q.id, text: plain(q.q), f: q.fig, q })), ...cardFigs];
const pairsOf = s => ((s || "").match(/-?\d+(\.\d+)?/g) || []).map(Number).reduce((a, v, i, arr) => i % 2 ? a : a.concat([[v, arr[i + 1]]]), []);
let nCurve = 0, nSampled = 0;
for (const it of items) {
  const { id, f } = it, html = app.renderFig(f), G = parse(html), text = squash(it.text);
  if (!G) { ok(false, `${id}: draws an SVG grid`); continue; }
  const px = ([x, y]) => [x * G.u, -y * G.u], near = (a, b, e = 0.8) => Math.abs(a[0] - b[0]) <= e && Math.abs(a[1] - b[1]) <= e;
  const labels = G.texts.filter(t => !/\bftk\b/.test(t.class || "") && !(["x", "y", "O"].includes(t._text) && !t["data-pto"] && !t["data-crv"]));
  // 2. labels from the text
  const notIn = labels.filter(t => !text.includes(squash(t._text)));
  ok(!notIn.length && labels.length >= (f.pts || []).filter(p => p.l).length, `${id}: every label is copied from the text (${labels.map(t => t._text).join(", ") || "none"})` + list(notIn.map(t => t._text)));
  const named = [...(f.curves || []), ...(f.lines || [])].filter(K => K.l), crvT = G.texts.filter(t => t["data-crv"]);
  ok(crvT.length === named.length && named.every(K => crvT.some(t => t._text === K.l)) && !/data-fb/.test(html), `${id}: each curve or line label is drawn once, tagged with its curve, never in the last-resort spot`);
  ok(G.u >= 13 && (G.sketch || G.step === 1 || !/^Use the graph/.test(it.text)), `${id}: a unit is ${G.u} drawing units` + (G.sketch ? "" : `, tick step ${G.step}`) + (/^Use the graph/.test(it.text) ? " (a number on every unit)" : ""));
  if (G.sketch) {
    ok(!G.lines.some(l => /\bfgl\b/.test(l.class)) && !G.texts.some(t => /\bftk\b/.test(t.class || "")), `${id}: sketch has no grid lines and no tick numbers`);
  } else {
    const gl = G.lines.filter(l => /\bfgl\b/.test(l.class)), vx = [...new Set(gl.filter(l => l.x1 === l.x2).map(l => +l.x1))].sort((a, b) => a - b), hy = [...new Set(gl.filter(l => l.y1 === l.y2).map(l => +l.y1))].sort((a, b) => a - b);
    const st = a => a.slice(1).map((v, i) => v - a[i]);
    ok(vx.length >= 3 && hy.length >= 3 && [...st(vx), ...st(hy)].every(d => Math.abs(d - G.u) < 0.15 || Math.abs(d - 2 * G.u) < 0.15), `${id}: numbered grid, equal units on both axes (${G.u})`);
  }
  // read grid: every whole number, on its tick, normal side, halo, drawn after the curves and lines
  if (f.read) {
    const tk = G.texts.filter(t => /\bftk\b/.test(t.class || "")), miss = [];
    for (let k = G.x0; k <= G.x1; k++) if (k && !tk.some(t => num(t._text) === k && t["text-anchor"] === "middle" && Math.abs(+t.x - k * G.u) <= 1 && +t.y > 0 && t["dominant-baseline"] === "hanging")) miss.push("x " + k);
    for (let k = G.y0; k <= G.y1; k++) if (k && !tk.some(t => num(t._text) === k && t["text-anchor"] === "end" && Math.abs(+t.y + k * G.u) <= 1 && +t.x < 0 && t["dominant-baseline"] === "central")) miss.push("y " + k);
    const nW = (G.x1 - G.x0 + 1) + (G.y1 - G.y0 + 1) - 2 - (G.x0 <= 0 && G.x1 >= 0 ? 0 : 1) - (G.y0 <= 0 && G.y1 >= 0 ? 0 : 1);
    ok(!miss.length && tk.length === nW, `${id}: read grid: all ${nW} whole numbers shown, each centred on its tick, below the x-axis or left of the y-axis` + list(miss));
    const lastStroke = Math.max(-1, ...[...html.matchAll(/<path[^>]*data-curve|<line[^>]*data-(eq|line)=/g)].map(m => m.index)), firstTk = html.indexOf('class="ftk');
    ok(tk.every(t => /\bfth\b/.test(t.class)) && firstTk > lastStroke, `${id}: read grid: the numbers have the wide halo and are drawn after every curve and line`);
  }
  // every point at its coordinates
  const dots = G.circles.filter(c => /\bfpt\b/.test(c.class)), shown = (f.pts || []).filter(p => p.dot !== false);
  ok(dots.length === shown.length && shown.every(p => dots.some(d => near([+d.cx, +d.cy], px(p.at)))), `${id}: every point is drawn at its given coordinates (${dots.length})`);
  // 5. the curve on its equation
  for (const K of f.curves || []) {
    if (K.fn) continue;   // the hyperbola of the Ch 18 card: y9-cards.test.js
    nCurve++;
    const F = fn(K.eq), path = G.paths.filter(p => p["data-curve"])[f.curves.indexOf(K)];
    if (!F || !path) { ok(false, `${id}: the curve ${K.eq} is drawn and can be read`); continue; }
    if (K.l && !/[bc](?![a-z])/.test(K.l.replace(/^y/, ""))) { const L = fn(K.l); ok(L && [-2.5, -1, 0, 0.5, 2, 3.7].every(x => Math.abs(L(x) - F(x)) < 1e-9), `${id}: the curve's label ${K.l} is its equation ${K.eq}`); }
    const runs = bez(path.d), qs = runs.flatMap(r => r.qs), pts = [];
    for (let i = 0; i < 10; i++) { const k = i * qs.length / 10, q = qs[Math.floor(k)], t = (k % 1) * 0.8 + 0.1; pts.push(at(q, t)); }
    const dist = ([X, Y]) => { const x = X / G.u, y = -Y / G.u, d = (F(x + 1e-6) - F(x - 1e-6)) / 2e-6; return Math.abs(y - F(x)) * G.u / Math.sqrt(1 + d * d); };
    const worst = Math.max(...pts.map(dist)); nSampled += pts.length;
    ok(pts.length === 10 && worst <= 0.5, `${id}: 10 points along the drawn curve lie on ${K.eq} (worst ${worst.toFixed(2)} drawing units, one unit ${G.u} for both axes)`);
    // the drawn curve covers the window: every x where the curve is inside the window is drawn
    const xsIn = []; for (let x = G.x0; x <= G.x1 + 1e-9; x += 0.05) { const y = F(x); if (y >= G.y0 + 0.02 && y <= G.y1 - 0.02) xsIn.push(x); }
    const ext = runs.map(r => { const xs = [r.p0[0], ...r.qs.map(q => q.e[0])]; return [Math.min(...xs) / G.u, Math.max(...xs) / G.u]; });
    ok(xsIn.every(x => ext.some(([a, b]) => x >= a - 0.03 && x <= b + 0.03)), `${id}: the curve is drawn across the whole window (${ext.map(([a, b]) => a.toFixed(2) + "…" + b.toFixed(2)).join(", ")})`);
    // nothing but the given points on the curve: the turning point and the intercepts are marked only when the text gives them
    const a2 = (F(1) + F(-1) - 2 * F(0)) / 2, b1 = (F(1) - F(-1)) / 2, hx = -b1 / (2 * a2), key = [[hx, F(hx)], [0, F(0)]];
    const disc = b1 * b1 - 4 * a2 * F(0); if (disc >= 0) [-1, 1].forEach(s => key.push([(-b1 + s * Math.sqrt(disc)) / (2 * a2), 0]));
    const marked = key.filter(p => dots.some(d => near([+d.cx, +d.cy], px(p))) || G.circles.some(c => near([+c.cx, +c.cy], px(p))));
    const given = marked.every(p => (f.pts || []).some(q => near(q.at, p, 1e-6) && q.l && text.includes(squash(q.l))));
    ok(given, `${id}: no turning point or intercept of the curve is marked unless the text gives it` + list(marked.map(p => `(${p.map(v => +v.toFixed(2)).join(", ")})`)));
    const vert = G.lines.filter(l => !/\bfgl\b|\bfax\b/.test(l.class) && !(l.class === "fa" && Math.abs(+l.y1 - +l.y2) <= 8) &&Math.abs(+l.x1 - +l.x2) < 0.2 && Math.abs(+l.x1 - hx * G.u) < 1);
    ok(vert.every(l => l["data-crv"] && G.texts.some(t => t["data-crv"] === l["data-crv"] && text.includes(squash(t._text)))), `${id}: no axis of symmetry drawn unless the text gives it`);
  }
  // lines: a line from an equation passes through two of its points
  for (const l of G.lines.filter(l => l["data-eq"])) {
    const [m, c] = l["data-eq"].split(" ").map(Number), A = [+l.x1, +l.y1], B = [+l.x2, +l.y2];
    const on = x => { const p = [x * G.u, -(m * x + c) * G.u]; return Math.abs((B[0] - A[0]) * (A[1] - p[1]) - (A[0] - p[0]) * (B[1] - A[1])) / Math.hypot(B[0] - A[0], B[1] - A[1]) < 0.3; };
    // each drawn line is tested against its own equation (a figure may have two lines, Ch 14)
    const L = (f.lines || []).find(L => { const F = L.eq && fn(L.eq); return F && Math.abs(F(0) - c) < 1e-9 && Math.abs(F(1) - F(0) - m) < 1e-9; });
    ok(on(0) && on(1) && !!L, `${id}: the line ${L ? L.eq : "(no equation of the figure matches it)"} is drawn through (0, ${c}) and (1, ${m + c})`);
  }
  ok(G.lines.filter(l => l["data-eq"]).length === (f.lines || []).filter(L => L.eq).length && (f.lines || []).filter(L => L.eq).every(L => { const F = fn(L.eq); return F && G.lines.some(l => { if (!l["data-eq"]) return false; const [m, c] = l["data-eq"].split(" ").map(Number); return Math.abs(F(0) - c) < 1e-9 && Math.abs(F(1) - F(0) - m) < 1e-9; }); }),
    `${id}: every line of the figure is drawn, once, on its own equation (${(f.lines || []).filter(L => L.eq).length})`);
  // nothing outside the viewBox
  const inVB = (x, y) => x >= G.vb[0] - 0.5 && x <= G.vb[2] + 0.5 && y >= G.vb[1] - 0.5 && y <= G.vb[3] + 0.5;
  const strokes = [...G.lines.flatMap(l => [[+l.x1, +l.y1], [+l.x2, +l.y2]]), ...G.circles.map(c => [+c.cx, +c.cy]), ...G.polys.flatMap(p => pairsOf(p.points)), ...G.paths.flatMap(p => pairsOf(p.d.replace(/[MQL]/g, " ")))];
  ok(strokes.every(([x, y]) => inVB(x, y)) && G.texts.every(t => inVB(+t.x, +t.y)), `${id}: every stroke and label inside the viewBox`);
  // 6. alt text
  const alt = app.figAlt(f), K0 = (f.curves || [])[0];
  const opens = K0 && fn(K0.eq) ? ((F => F(1) + F(-1) - 2 * F(0))(fn(K0.eq)) > 0 ? "upwards" : "downwards") : null;
  ok(alt.length > 40 && (f.alt || (G.sketch ? /^Sketch on x and y axes.*no grid and no scale numbers/.test(alt) : /^Coordinate grid, x from \S+ to \S+ and y from \S+ to \S+, same scale on both axes/.test(alt)))
    && (!opens || f.alt || alt.includes("parabola opening " + opens)) && (f.pts || []).filter(p => p.l).every(p => alt.includes(p.l)) && named.every(K => alt.includes(K.l)),
    `${id}: alt text: ${G.sketch ? "sketch" : "axis ranges"}${opens ? ", opens " + opens : ""}, every label`);
  // 4. the answer never appears (questions)
  if (it.q) {
    const q = it.q, ans = q.a, altRest = [...(f.pts || []).map(p => p.l), ...named.map(K => K.l)].filter(Boolean).reduce((a, l) => a.split(l).join(" "), alt).replace(/x from \S+ to \S+ and y from \S+ to \S+/, " ");
    const forms = [ans, ...q.alts].map(squash).filter(s => s.length > 1 || !/^\d$/.test(s));
    const shownLabels = labels.map(t => squash(t._text)).filter(t => !text.includes(t));
    ok(!labels.some(t => forms.includes(squash(t._text)) && !text.includes(squash(t._text))) && !shownLabels.length, `${id}: no label shows the answer ${ans}`);
    const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    ok(!forms.filter(s => s.length >= 2).some(s => new RegExp("(^|[^\\d.])" + esc(s) + "([^\\d.]|$)").test(squash(altRest))), `${id}: the alt text does not give the answer`);
    // answer points: a coordinate answer, the points of a list of x-values (on the x-axis), a y-intercept (on the y-axis)
    const aps = []; const ac = squash(ans).match(/^\((-?[\d.]+),(-?[\d.]+)\)$/); if (ac) aps.push([+ac[1], +ac[2]]);
    if (isXList(ans)) squash(ans).split("or").forEach(s => aps.push([num(s.replace("x=", "")), 0]));
    if (/y-intercept/.test(q.q) && isNum(ans)) aps.push([0, app.singleNumber(ans)]);
    if (/^x=/.test(squash(ans)) && !isXList(ans)) { const hx = num(squash(ans).slice(2)); ok(!G.lines.some(l => !/\bfgl\b/.test(l.class) && Math.abs(+l.x1 - +l.x2) < 0.2 && Math.abs(+l.x1 - hx * G.u) < 1 && !(hx === 0 && /\bfax\b/.test(l.class))), `${id}: the axis of symmetry x = ${hx} (the answer) is not drawn`); }
    const ends = [...G.lines.filter(l => !/\bfgl\b|\bfax\b/.test(l.class) && l.class !== "fa").flatMap(l => [[+l.x1, +l.y1], [+l.x2, +l.y2]]), ...G.paths.filter(p => p["data-curve"]).flatMap(p => bez(p.d).flatMap(r => [r.p0, r.qs[r.qs.length - 1].e]))];
    ok(aps.every(p => !dots.some(d => near([+d.cx, +d.cy], px(p))) && !G.circles.some(c => near([+c.cx, +c.cy], px(p))) && !ends.some(e => near(e, px(p), 1))),
      `${id}: nothing is marked and no curve or line ends at an answer point` + (aps.length ? ` (${aps.map(p => `(${p.join(", ")})`).join(" ")})` : " (none)"));
    if (/^y=/.test(squash(ans))) ok(G.lines.filter(l => l["data-line"]).every(l => Math.min(+l.x1, +l.x2) > 2) && !G.texts.some(t => t["data-crv"] && squash(t._text) === squash(ans)), `${id}: the line stops before the y-axis and no curve label gives the equation`);
  }
}
// ---- 10. every grid figure in the app: point labels near their own point, no last-resort label
const allGrid = [...all.filter(q => q.fig && q.fig.t === "grid").map(q => [q.id, q.fig]), ...cardFigs.map(c => [c.id, c.f]), ...app.ASSESSMENT.filter(q => q.fig && q.fig.t === "grid").map(q => ["bank " + q.q.slice(0, 30), q.fig])];
const CV = app.figCanvas(), far = [], fbs = []; let nPto = 0;
allGrid.forEach(([id, f]) => { const html = app.renderFig(f);
  if (/data-fb/.test(html)) fbs.push(id);
  tags(html, "text").filter(t => t["data-pto"]).forEach(t => { nPto++; const [px_, py_] = t["data-pto"].split(" ").map(Number), o = { anchor: t["text-anchor"], base: t["dominant-baseline"] };
    const b = CV.ink({ x: +t.x, y: +t.y }, t._text, o), sb = c => /[()]/.test(c) ? 0 : 1.2, q = [b[0] + sb(t._text[0]), b[1], b[2] - sb(t._text.slice(-1)), b[3]];
    const d = Math.hypot(Math.max(q[0] - px_, 0, px_ - q[2]), Math.max(q[1] - py_, 0, py_ - q[3])); if (d > 14.05) far.push(`${id} "${t._text}" ${d.toFixed(1)}`); }); });
ok(allGrid.length >= 42 && nPto >= 40 && !far.length, `every grid point label is at most 14 units from its own point (${nPto} labels in ${allGrid.length} grid figures)` + list(far));
ok(!fbs.length, "no grid figure in the app needs the last-resort label spot" + list(fbs));
ok(nCurve === 16 && nSampled === 160, `curves checked: ${nCurve} (12 questions and 2 Ch 17 cards), ${nSampled} points sampled`);

// ---- 7. Summary cards
const card = (ch, title) => app.CHAPTERS.find(c => c.id === ch).concepts.find(k => k.title === title);
const g17 = card(17, "Graphs of quadratics"), c11a = card(11, "Gradient, distance & midpoint"), c11b = card(11, "Equation of a line");
ok(g17 && g17.figs && g17.figs.length === 1 && g17.figs[0].style === "sketch" && (g17.figs[0].curves || []).length === 1 && /<!--fig0-->/.test(g17.detail) && /worked/.test(g17.detail),
  'Ch 17 has a card "Graphs of quadratics" with a sketch of a parabola and a worked example');
ok([c11a, c11b].every(k => k && k.figs && k.figs.length === (k === c11b ? 3 : 2) && k.figs.every(f => f.t === "grid" && f.need === "H") && /<!--fig0-->/.test(k.detail) && /<!--fig1-->/.test(k.detail)),
  "the Ch 11 cards each have a concept figure and a worked-example figure on the grid (audit section 2), and Equation of a line one for its steps");
ok(cardFigs.length === 9, `9 grid figures on Summary cards (${cardFigs.length})`);

// ---- 8. marking both ways
const wrongs = q => { const a = q.a, w = new Set(), n = app.singleNumber(a);
  if (n !== null) { w.add(String(n + 1)); if (n) w.add(String(-n)); }
  const ac = squash(a).match(/^\((-?[\d.]+),(-?[\d.]+)\)$/); if (ac) { w.add(`(${ac[2]},${ac[1]})`); w.add(`(${-ac[1]},${ac[2]})`); w.add(`(${ac[1]},${-ac[2]})`); }
  if (isXList(a)) { const r = squash(a).split("or").map(s => num(s.replace("x=", ""))); w.add(`x=${r[0]}`); w.add(`x=${-r[0]} or x=${-r[1]}`); w.add(`x=${r[0] + 1} or x=${r[1]}`); }
  if (/^x=-?[\d.]+$/.test(squash(a))) { const v = num(squash(a).slice(2)); w.add(`x=${-v}`); w.add(`y=${v}`); }
  if (/^y=/.test(squash(a))) { w.add(squash(a).replace(/([+-])(\d+)$/, (m, s, d) => (s === "+" ? "-" : "+") + d)); w.add("y=x"); }
  if (/^b=/.test(squash(a))) { w.add("b=-4, c=5"); w.add("b=4, c=-5"); w.add("b=5, c=4"); }
  return [...w].filter(x => x && squash(x) !== squash(a)); };
const notAccepted = NEWQ.flatMap(q => [q.a, ...q.alts].filter(z => !app.isCorrect(z, q)).map(z => `${q.id} rejects "${z}"`));
ok(!notAccepted.length, "every answer and every alternative of the new questions is accepted" + list(notAccepted));
const accepted = NEWQ.flatMap(q => wrongs(q).filter(z => app.isCorrect(z, q)).map(z => `${q.id} accepts "${z}"`)), nW = NEWQ.reduce((s, q) => s + wrongs(q).length, 0);
ok(!accepted.length && nW >= 40, `typical wrong answers are rejected (${nW} tried)` + list(accepted));
const rev = NEWQ.filter(q => isXList(q.a)).map(q => { const r = squash(q.a).split("or"); return [q, `${r[1]} or ${r[0]}`]; });
ok(rev.length === 3 &&rev.every(([q, z]) => app.isCorrect(z, q)), "a list of x-values is accepted in either order");

// ---- 9. near-duplicates (the rule of assessment-bank.test.js) and cross-check
const SUPS = "⁰¹²³⁴⁵⁶⁷⁸⁹";
const words = s => plain(s).toLowerCase().match(/[a-z]{2,}/g) || [];
const numset = s => plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/g, c => " " + SUPS.indexOf(c) + " ").match(/\d+(?:\.\d+)?/g) || [];
const maths = s => plain(s).replace(/[−–]/g, "-").replace(/\b[a-z]{2,}\b/gi, " ").replace(/[\s.,?:;'"]/g, "");
const jac = (a, b) => { const A = new Set(a), Bs = new Set(b); let i = 0; A.forEach(t => Bs.has(t) && i++); return i / (A.size + Bs.size - i || 1); };
const letters = s => maths(s).replace(/[a-zθ]/gi, "v");
const nearDup = (x, y) => { const wx = words(x.q), wy = words(y.q), jw = jac(wx, wy), nx = numset(x.q), ny = numset(y.q), m1 = letters(x.q);
  return (m1.length >= 5 && m1 === letters(y.q)) || (wx.length >= 12 && wy.length >= 12 && jw >= 0.7)
    || (nx.join(",") === ny.join(",") && ((nx.length >= 3 && jw >= 0.3) || (nx.length === 2 && jw >= 0.6))) ? jw : null; };
const others = all.filter(q => !NEWQ.includes(q)), dP = [], dB = [], dN = [];
NEWQ.forEach(x => { others.forEach(q => { const j = nearDup(x, q); if (j != null) dP.push(`${x.id} ~ ${q.id}`); }); app.ASSESSMENT.forEach(b => { const j = nearDup(x, b); if (j != null) dB.push(`${x.id} ~ bank "${b.q.slice(0, 40)}"`); }); });
NEWQ.forEach((x, i) => NEWQ.slice(i + 1).forEach(y => { const j = nearDup(x, y); if (j != null) dN.push(`${x.id} ~ ${y.id}`); }));
ok(others.length === 577 && app.ASSESSMENT.length === 162, `the near-duplicate check covers the other ${others.length} Practice questions and the ${app.ASSESSMENT.length} bank questions`);
ok(!dP.length && !dB.length && !dN.length, "no new question is a near-duplicate of a Practice question, a bank question or another new question" + list([...dP, ...dB, ...dN]));
ok(nearDup({ q: "Use the graph of y = x² − 6x + 5. What are the x-intercepts?" }, NEWQ.find(q => /x² − 6x \+ 5/.test(q.q))) != null && nearDup({ q: "Find the x-intercepts of y = m² + 4m − 5." }, NEWQ.find(q => /x² \+ 4x − 5\./.test(q.q))) != null,
  "the near-duplicate check catches a copy and the same expression with the letter renamed");
const sameAns = (q, o) => [q.a, ...(q.alts || [])].some(z => app.normalise(z) === app.normalise(o) || (app.singleNumber(z) !== null && app.singleNumber(z) === app.singleNumber(o)));
const col = []; NEWQ.forEach(q => all.forEach(o => { if (o !== q) { if (app.isCorrect(o.a, q) && !sameAns(q, o.a)) col.push(`${q.id} accepts "${o.a}" (${o.id})`); if (app.isCorrect(q.a, o) && !sameAns(o, q.a)) col.push(`${o.id} accepts "${q.a}" (${q.id})`); } }));
ok(!col.length, `cross-check: no new question accepts another question's different answer, and no other question accepts a new answer (${col.length} collisions)` + list(col));

console.log("RESULT " + pass + "/" + (pass + fail)); process.exit(fail ? 1 : 0);
