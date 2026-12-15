// Phase 2b-3 (docs/figures-2b3.md): the grid map (gridmap), shapes on a unit-square grid (squares) and the side-by-side
// column graph (column with vals2 and names). For every such figure in Year 9, Stage 4, Stage 2, the assessment bank and the
// TEST-ONLY fixture course tests/fixtures/fx-figures-2b3.js (fxh), it checks the data rules and the drawn SVG:
//   - grid map: 2 to 8 columns and rows, cells at least 30 units and square; every interior grid line on its cell edge;
//     column letters A, B, C… centred under their columns, row numbers 1, 2, 3… centred beside their rows, counted from
//     the bottom up; every mark's dot and every route vertex at its cell centre (to 0.5 units); every route step
//     horizontal or vertical; a ring at the start and an arrowhead at the end, pointing along the last step; each mark
//     label in its own cell or on a pointer from its dot; labels at least 8 units from every other text and from the
//     route; the compass (only when asked for) outside the grid, above it on the right, at least 8 units from every label;
//   - squares: 2 to 12 squares wide and tall, cells at least 18 units; a grid line on every cell edge; every shaded
//     cell drawn exactly (a full square, or the half with its named corner: a bottom-left, b bottom-right, c top-right,
//     d top-left); each shape's area worked out from its data (full 1, half 0.5) equals the drawn area; up to 3 shapes in
//     the three cube tints, never on one cell; the dashed line exactly on its grid line or diagonal; shape labels
//     outside every shaded cell and 8 units apart; no number printed but the key's "1";
//   - side-by-side column graph: vals2 as long as vals, every value a multiple of the step, names given with vals2;
//     two touching bars per category in two tints (fbar, fbar2), every bar top on its grid line; a key above the plot;
//     category names of different categories at least 8 units apart (wide-font estimate);
//   - bad input is rejected: nothing is drawn;
//   - the answer never printed and never in the alt text, except a mark the question asks the student to read; a cell
//     the question asks for is never named in the alt text unless the question gives it;
//   - every existing column graph (Year 9, Stage 4, the bank and the fixture courses fxf and fxg) is drawn byte for byte
//     as main draws it.
// The fixture answers are worked out again from each figure's data, then deliberate faults must each be caught.
// Usage: node figures-2b3.test.js [index.html]
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const file = process.argv[2] || path.join(__dirname, "..", "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
if (!/function figGridmap\(/.test(CODE)) {  // --live tests main before Phase 2b-3
  console.log("PASS this page has no Phase 2b-3 figures yet (main before Phase 2b-3): nothing to check"); console.log("RESULT 1/1"); process.exit(0);
}
function load(code) {
  const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,figTW,CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {}, addEventListener() {} }, { onLine: true },
    { log() {}, warn() {}, error() {} }, { hostname: "x", search: "" }, () => 0);
}
function content(rel) {
  const p = path.join(__dirname, "..", rel); if (!fs.existsSync(p)) return [];
  let got = null; new Function("registerCourseContent", "registerMockBank", fs.readFileSync(p, "utf8"))(x => { got = x; },  // the OC bank (content/oc.js, Phase 4b-1) as one unit
    x => { got = { units: [{ id: "oc", num: "OC bank", concepts: [], questionPool: x.questions }] }; }); return got ? got.units : [];
}
const FIXTURE = content("tests/fixtures/fx-figures-2b3.js").flatMap(u => u.questionPool);
const isNew = f => f && (f.t === "gridmap" || f.t === "squares" || (f.t === "column" && (f.vals2 != null || f.names != null)));

// ---- the SVG, read back
const attrs = s => { const o = {}; for (const m of s.matchAll(/([\w-]+)="([^"]*)"/g)) o[m[1]] = m[2]; return o; };
const els = (svg, tag) => [...svg.matchAll(new RegExp(`<${tag}\\b([^>]*?)/?>`, "g"))].map(m => attrs(m[1]));
const unesc = s => s.replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const texts = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => Object.assign(attrs(m[1]), { s: unesc(m[2]) }));
const nums = s => [...String(s).matchAll(/-?\d+(?:\.\d+)?/g)].map(Number);
const pairs = s => { const n = nums(s), o = []; for (let i = 0; i + 1 < n.length; i += 2) o.push([n[i], n[i + 1]]); return o; };
const near = (a, b, e = 0.5) => Math.abs(a - b) <= e;
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const area = ps => Math.abs(ps.reduce((s, p, i) => s + p[0] * ps[(i + 1) % ps.length][1] - ps[(i + 1) % ps.length][0] * p[1], 0)) / 2;
let TW = null, SHAPE_GAP = [];
// the label's ink box as the engine lays it out (estimated width times 1.3, or 1.2 for digits: wide fonts, FIG_WIDE)
function inkBox(t) {
  const fs = +(((t.style || "").match(/font-size:([\d.]+)px/) || [])[1] || 18), wk = /^[−\-\d.,]+$/.test(t.s) ? 1.2 : 1.3, w = TW(t.s, fs) * (/\bfp\b/.test(t.class) ? 1.06 : 1) * wk, x = +t.x, y = +t.y, an = t["text-anchor"] || "middle", bl = t["dominant-baseline"] || "central";
  const x0 = an === "start" ? x : an === "end" ? x - w : x - w / 2, y0 = bl === "hanging" ? y : bl === "auto" ? y - 0.76 * fs : y - 0.4 * fs;
  return [x0, y0, x0 + w, y0 + 0.8 * fs + (/[(),gjpqy]/.test(t.s) ? 0.22 * fs : 0)];
}
const boxGap = (p, q) => Math.hypot(Math.max(0, p[0] - q[2], q[0] - p[2]), Math.max(0, p[1] - q[3], q[1] - p[3]));
const segBoxDist = (a, b, q) => { let d = 1e9; const n = Math.max(1, Math.ceil(dist(a, b) / 0.5)); for (let i = 0; i <= n; i++) { const p = [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]; d = Math.min(d, Math.hypot(Math.max(0, q[0] - p[0], p[0] - q[2]), Math.max(0, q[1] - p[1], p[1] - q[3]))); } return d; };
const lineEnds = l => [[+l.x1, +l.y1], [+l.x2, +l.y2]];
// squares tints (PR #30 review): one shape in the strongest tint, two in the lightest and the strongest, three in all three
const TINTS = [["fsq3"], ["fsq1", "fsq3"], ["fsq1", "fsq2", "fsq3"]];

// ---- cells and shapes, worked out by this test
const cellOf = (s, cols, rows) => { const m = /^([A-H])([1-8])$/.exec(String(s)); if (!m) return null; const c = m[1].charCodeAt(0) - 65, r = +m[2]; return c < cols && r <= rows ? { c, r } : null; };
const cellName = (c, r) => String.fromCharCode(65 + c) + r;
// a shape as quarter triangles (each cell cut by both diagonals into N, E, S and W quarters), named by their centres in
// quarter units: full = 4 quarters, a half = the 2 quarters on its shaded corner's sides
const QUART = { "#": ["N", "E", "S", "W"], a: ["W", "S"], b: ["S", "E"], c: ["N", "E"], d: ["N", "W"] };
const QC = { N: [2, 1], E: [3, 2], S: [2, 3], W: [1, 2] };
function quarters(z) { const out = []; z.rows.forEach((row, r) => [...row].forEach((ch, c) => (QUART[ch] || []).forEach(q => out.push([4 * c + QC[q][0], 4 * r + QC[q][1]])))); return out; }
const qkey = ps => ps.map(p => p.join(",")).sort().join(" ");
const qArea = z => quarters(z).length / 4;
function reflectQ(ps, L, w, h) {  // reflect over the figure's line (x: k, y: k, d: "/" or "\\" on a w-square grid)
  return ps.map(([x, y]) => L.x != null ? [8 * L.x - x, y] : L.y != null ? [x, 8 * L.y - y] : L.d === "/" ? [4 * w - y, 4 * w - x] : [y, x]);
}
function symLines(z) {  // lines of symmetry: only lines at 0°, 45°, 90° or 135° map grid squares to grid squares
  const ps = quarters(z), xs = ps.map(p => p[0]), ys = ps.map(p => p[1]), cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2, k0 = qkey(ps);
  const T = [([x, y]) => [2 * cx - x, y], ([x, y]) => [x, 2 * cy - y], ([x, y]) => [cx + (y - cy), cy + (x - cx)], ([x, y]) => [cx - (y - cy), cy - (x - cx)]];
  return T.filter(t => qkey(ps.map(t)) === k0).length;
}
function perimeter(z) { let p = 0; const full = (r, c) => r >= 0 && c >= 0 && r < z.rows.length && c < z.rows[0].length && z.rows[r][c] === "#";
  z.rows.forEach((row, r) => [...row].forEach((ch, c) => { if (ch === "#") [[r - 1, c], [r + 1, c], [r, c - 1], [r, c + 1]].forEach(([a, b]) => { if (!full(a, b)) p++; }); })); return p; }

// ---- data rules (problems as text; [] when the figure's data is right)
function dataProblems(f) {
  const P = [], I = (x, a, b) => Number.isInteger(x) && x >= a && x <= b;
  if (f.t === "gridmap") {
    if (!I(f.cols, 2, 8) || !I(f.rows, 2, 8)) P.push("gridmap: 2 to 8 columns and rows");
    const C = s => cellOf(s, f.cols, f.rows);
    (f.marks || []).forEach(m => { if (!m || !C(m.at)) P.push(`gridmap: the mark ${m && m.l} is not on a cell (${m && m.at})`); if (!m || m.l == null || String(m.l).trim() === "") P.push("gridmap: a mark without a label"); });
    if (f.route != null) { const R = f.route; if (!Array.isArray(R) || R.length < 2) P.push("gridmap: a route needs 2 or more cells");
      else { R.forEach(s => { if (!C(s)) P.push(`gridmap: the route cell ${s} is not on the grid`); });
        for (let i = 1; i < R.length; i++) { const a = C(R[i - 1]), b = C(R[i]); if (a && b && (a.c === b.c) === (a.r === b.r)) P.push(`gridmap: the route step ${R[i - 1]} to ${R[i]} is ${a.c === b.c ? "not a move" : "diagonal"}`); } } }
    if (f.compassAll && !f.compass) P.push("gridmap: compassAll without a compass");
  }
  if (f.t === "squares") {
    if (!I(f.w, 2, 12) || !I(f.h, 2, 12)) P.push("squares: 2 to 12 squares wide and tall");
    const S = f.shapes || []; if (S.length < 1 || S.length > 3) P.push("squares: 1 to 3 shapes");
    S.forEach((z, k) => { if (!Array.isArray(z.rows) || z.rows.length !== f.h || z.rows.some(r => typeof r !== "string" || r.length !== f.w)) P.push(`squares: shape ${k + 1} is not ${f.h} rows of ${f.w} cells`);
      else if (z.rows.some(r => !/^[.#abcd]*$/.test(r))) P.push(`squares: shape ${k + 1} has a cell that is not . # a b c d`); else if (!/[#abcd]/.test(z.rows.join(""))) P.push(`squares: shape ${k + 1} is empty`); });
    if (P.length === 0) for (let r = 0; r < f.h; r++) for (let c = 0; c < f.w; c++) if (S.filter(z => z.rows[r][c] !== ".").length > 1) P.push(`squares: two shapes on the cell in row ${r + 1}, column ${c + 1}`);
    const L = f.line; if (L) { if (L.x != null ? !I(L.x, 1, f.w - 1) : L.y != null ? !I(L.y, 1, f.h - 1) : !((L.d === "/" || L.d === "\\") && f.w === f.h)) P.push("squares: the line is not on an inside grid line or the diagonal of a square grid"); }
  }
  if (f.t === "column" && (f.vals2 != null || f.names != null)) {
    const st = +f.step || 1;
    if (!Array.isArray(f.vals2) || !Array.isArray(f.names) || f.names.length !== 2) P.push("column: vals2 and two names go together");
    else { if (f.vals2.length !== f.vals.length) P.push("column: vals2 is not as long as vals");
      [...f.vals, ...f.vals2].forEach(v => { if (!(v >= 0) || Math.abs(v / st - Math.round(v / st)) > 1e-9) P.push(`column: the value ${v} is not a multiple of the step ${st}`); }); }
  }
  return P;
}

// ---- drawn rules
function drawnProblems(f, html) {
  const P = [], svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  if (!svg) return ["no SVG drawn"];
  const [vx, vy, vw, vh] = attrs(svg.match(/<svg\b([^>]*)>/)[1]).viewBox.split(" ").map(Number);
  if (!/role="img"/.test(svg) || !/aria-label="[^"]{20,}"/.test(svg) || !/<title>[^<]{20,}<\/title>/.test(svg)) P.push("no alt text (aria-label and title)");
  if (vw > 312) P.push(`figure ${vw.toFixed(0)} units wide (more than 312)`);
  const T = texts(svg), L = els(svg, "line"), CI = els(svg, "circle"), PG = els(svg, "polygon");
  T.forEach(t => { const z = +(((t.style || "").match(/font-size:([\d.]+)px/) || [])[1] || 18); if (z < 14) P.push(`text "${t.s}" is ${z} units (under 14)`); });
  T.forEach(t => { const b = inkBox(t); if (b[0] < vx - 0.5 || b[2] > vx + vw + 0.5 || b[1] < vy - 0.5 || b[3] > vy + vh + 0.5) P.push(`text "${t.s}" is not inside the viewBox`); });
  const inV = (x, y) => x >= vx - 0.1 && x <= vx + vw + 0.1 && y >= vy - 0.1 && y <= vy + vh + 0.1;
  for (const e of [...L, ...CI]) for (const [x, y] of [[e.x1, e.y1], [e.x2, e.y2], [e.cx, e.cy]]) if (x != null && !inV(+x, +y)) P.push(`a mark at (${x}, ${y}) is outside the viewBox`);
  for (const e of PG) for (const [x, y] of pairs(e.points)) if (!inV(x, y)) P.push("an outline is outside the viewBox");
  const apart = (A, B, what) => { for (const a of A) for (const b of B) if (a !== b) { const g = boxGap(inkBox(a), inkBox(b)); if (g < 8 - 1e-6) P.push(`${what}: "${a.s}" and "${b.s}" are ${g.toFixed(1)} apart (at least 8)`); } };
  if (f.t === "gridmap") {
    const bd = PG.find(p => p["data-gm"] === "border"); if (!bd) return P.concat("gridmap: no grid border");
    const bp = pairs(bd.points), x0 = Math.min(...bp.map(p => p[0])), x1 = Math.max(...bp.map(p => p[0])), yT = Math.min(...bp.map(p => p[1])), yB = Math.max(...bp.map(p => p[1]));
    const s = (x1 - x0) / f.cols; if (!near((yB - yT) / f.rows, s, 0.05)) P.push("gridmap: the cells are not square"); if (s < 30) P.push(`gridmap: cells ${s.toFixed(1)} units (at least 30)`);
    const ctr = a => { const q = cellOf(a, f.cols, f.rows); return [x0 + (q.c + 0.5) * s, yB - (q.r - 0.5) * s]; };
    for (let k = 1; k < f.cols; k++) { const g = L.filter(l => l["data-gx"] === String(k)); if (!g.length) P.push(`gridmap: no grid line ${k}`); g.forEach(l => { if (!near(+l.x1, x0 + k * s, 0.06) || !near(+l.x2, x0 + k * s, 0.06)) P.push(`gridmap: grid line ${k} is not on its cell edge`); }); }
    for (let k = 1; k < f.rows; k++) { const g = L.filter(l => l["data-gy"] === String(k)); if (!g.length) P.push(`gridmap: no row line ${k}`); g.forEach(l => { if (!near(+l.y1, yB - k * s, 0.06) || !near(+l.y2, yB - k * s, 0.06)) P.push(`gridmap: row line ${k} is not on its cell edge`); }); }
    const cols = T.filter(t => t["data-role"] === "col"), rows = T.filter(t => t["data-role"] === "row");
    if (cols.length !== f.cols || cols.some((t, i) => t.s !== String.fromCharCode(65 + i) || !near(+t.x, x0 + (i + 0.5) * s) || t["text-anchor"] !== "middle" || +t.y <= yB)) P.push("gridmap: the column letters are not A, B, C… centred under their columns, left to right");
    if (rows.length !== f.rows || rows.some(t => { const r = +t.s; return !(r >= 1 && r <= f.rows) || !near(+t.y, yB - (r - 0.5) * s) || t["dominant-baseline"] !== "central" || +t.x >= x0; }) || new Set(rows.map(t => t.s)).size !== f.rows) P.push("gridmap: the row numbers are not 1, 2, 3… from the bottom up, centred beside their rows");
    const dots = CI.filter(c => c["data-at"] != null);
    // PR #30 review: each mark's own cell shaded (exactly that cell), no other cell, drawn before the grid lines and the route
    const mc = PG.filter(p => p["data-mcell"] != null), want = [...new Set((f.marks || []).map(m => m.at))];
    want.forEach(at => { const e = mc.filter(p => p["data-mcell"] === at), q = cellOf(at, f.cols, f.rows), X = x0 + q.c * s, Y = yB - q.r * s;
      if (e.length !== 1 || !/\bfgmc\b/.test(e[0].class) || !pairs(e[0].points).every(pt => [[X, Y], [X + s, Y], [X + s, Y + s], [X, Y + s]].some(c => dist(pt, c) < 0.06))) P.push(`gridmap: the cell ${at} of a mark is not shaded exactly`); });
    mc.filter(p => !want.includes(p["data-mcell"])).forEach(p => P.push(`gridmap: the cell ${p["data-mcell"]} is shaded but has no mark`));
    const pos = re => { const m = svg.search(re); return m < 0 ? 1e12 : m; }, lastShade = Math.max(-1, ...mc.map(p => svg.indexOf(`data-mcell="${p["data-mcell"]}"`)));
    if (mc.length && (lastShade > pos(/data-gx="/) || lastShade > pos(/data-gy="/) || lastShade > pos(/data-route="/))) P.push("gridmap: a shaded cell is drawn over the grid lines or the route");
    (f.marks || []).forEach(m => { const d = dots.filter(c => c["data-at"] === m.at), c = ctr(m.at); if (d.length !== 1 || !near(+d[0].cx, c[0]) || !near(+d[0].cy, c[1])) P.push(`gridmap: the dot for ${m.l} is not at the centre of ${m.at}`); });
    const rl = L.filter(l => l["data-route"] != null).sort((a, b) => +a["data-route"] - +b["data-route"]), R = f.route || [];
    if (rl.length !== Math.max(0, R.length - 1)) P.push(`gridmap: ${rl.length} route steps drawn for ${Math.max(0, R.length - 1)}`);
    rl.forEach((l, i) => { const [a, b] = lineEnds(l), ca = ctr(R[i]), cb = ctr(R[i + 1]); if (dist(a, ca) > 0.5 || dist(b, cb) > 0.5) P.push(`gridmap: route step ${i + 1} does not run from the centre of ${R[i]} to the centre of ${R[i + 1]}`);
      if (!near(a[0], b[0], 0.01) && !near(a[1], b[1], 0.01)) P.push(`gridmap: route step ${i + 1} is diagonal`); });
    if (R.length) { const st = CI.find(c => c["data-start"]), ar = PG.find(p => p["data-arrow"]), e = ctr(R[R.length - 1]), p0 = ctr(R[R.length - 2]);
      if (!st || dist([+st.cx, +st.cy], ctr(R[0])) > 0.5) P.push("gridmap: the route's start is not marked at its first cell");
      if (!ar) P.push("gridmap: no arrowhead at the route's end"); else { const ap = pairs(ar.points), tip = ap[0], base = [(ap[1][0] + ap[2][0]) / 2, (ap[1][1] + ap[2][1]) / 2], u = [e[0] - p0[0], e[1] - p0[1]], v = [tip[0] - base[0], tip[1] - base[1]];
        if (segBoxDist(base, tip, [e[0], e[1], e[0], e[1]]) > 0.5 || (u[0] * v[0] + u[1] * v[1]) / (Math.hypot(...u) * Math.hypot(...v)) < 0.999) P.push("gridmap: the arrowhead is not on the last cell, pointing along the last step"); } }
    const labs = T.filter(t => /^mark-/.test(t["data-role"] || "")), ptr = L.filter(l => l["data-mptr"] != null);
    labs.forEach(t => { const at = t["data-role"].slice(5), c = ctr(at), b = inkBox(t), q = cellOf(at, f.cols, f.rows), cx0 = x0 + q.c * s, cy0 = yB - q.r * s;
      const inCell = b[0] >= cx0 - 0.01 && b[2] <= cx0 + s + 0.01 && b[1] >= cy0 - 0.01 && b[3] <= cy0 + s + 0.01, pl = ptr.find(l => l["data-mptr"] === at);
      if (!inCell && !(pl && dist(lineEnds(pl)[0], c) <= 8 && segBoxDist(lineEnds(pl)[1], lineEnds(pl)[1], b) <= 8)) P.push(`gridmap: the label "${t.s}" is neither in ${at} nor on a pointer from its dot`);
      rl.forEach((l, i) => { const g = segBoxDist(...lineEnds(l), b); if (g < 8 - 1e-6) P.push(`gridmap: the label "${t.s}" is ${g.toFixed(1)} from route step ${i + 1} (at least 8)`); }); });
    if (labs.length !== (f.marks || []).length) P.push("gridmap: a mark without its label");
    apart(labs, T, "gridmap labels");
    const cpE = [...L, ...PG].filter(e => e["data-compass"]), cpT = T.filter(t => t["data-role"] === "compass");
    if (!!f.compass !== (cpE.length > 0)) P.push("gridmap: a compass " + (f.compass ? "is missing" : "that was not asked for"));
    if (f.compass) { const want = f.compassAll ? ["E", "N", "S", "W"] : ["N"]; if (cpT.map(t => t.s).sort().join() !== want.join()) P.push(`gridmap: the compass shows ${cpT.map(t => t.s).join(", ")} (should be ${want.join(", ")})`);
      const pts = [...cpE.flatMap(e => e.points ? pairs(e.points) : lineEnds(e)), ...cpT.flatMap(t => { const b = inkBox(t); return [[b[0], b[1]], [b[2], b[3]]]; })];
      if (pts.some(p => p[1] > yT - 4)) P.push("gridmap: the compass is not outside the grid, above it");
      if (pts.some(p => p[0] < x0 + (x1 - x0) / 2)) P.push("gridmap: the compass is not on the right");
      const cb = [Math.min(...pts.map(p => p[0])), Math.min(...pts.map(p => p[1])), Math.max(...pts.map(p => p[0])), Math.max(...pts.map(p => p[1]))];
      labs.forEach(t => { const g = boxGap(inkBox(t), cb); if (g < 8) P.push(`gridmap: the label "${t.s}" is ${g.toFixed(1)} from the compass (at least 8)`); }); }
  }
  if (f.t === "squares") {
    const gx = L.filter(l => l["data-gx"] != null), gy = L.filter(l => l["data-gy"] != null), xs0 = gx.filter(l => l["data-gx"] === "0"), s = gx.length ? (+gx.find(l => l["data-gx"] === "1").x1 - +xs0[0].x1) : 0, X0 = xs0.length ? +xs0[0].x1 : 0, Y0 = gy.length ? +gy.find(l => l["data-gy"] === "0").y1 : 0;
    if (s < 18) P.push(`squares: cells ${s.toFixed(1)} units (at least 18)`);
    for (let k = 0; k <= f.w; k++) { const g = gx.filter(l => l["data-gx"] === String(k)); if (!g.length || g.some(l => !near(+l.x1, X0 + k * s, 0.06) || !near(+l.x2, X0 + k * s, 0.06))) P.push(`squares: grid line ${k} missing or off its cell edge`); }
    for (let k = 0; k <= f.h; k++) { const g = gy.filter(l => l["data-gy"] === String(k)); if (!g.length || g.some(l => !near(+l.y1, Y0 + k * s, 0.06) || !near(+l.y2, Y0 + k * s, 0.06))) P.push(`squares: row line ${k} missing or off its cell edge`); }
    const H = { "#": (x, y) => [[x, y], [x + s, y], [x + s, y + s], [x, y + s]], a: (x, y) => [[x, y], [x + s, y + s], [x, y + s]], b: (x, y) => [[x, y + s], [x + s, y], [x + s, y + s]], c: (x, y) => [[x, y], [x + s, y], [x + s, y + s]], d: (x, y) => [[x, y], [x + s, y], [x, y + s]] };
    const same = (A, B) => A.length === B.length && A.every(p => B.some(q => dist(p, q) < 0.06));
    (f.shapes || []).forEach((z, k) => { const pg = PG.filter(p => p["data-sq"] === String(k)); let drawn = 0, want = 0;
      z.rows.forEach((row, r) => [...row].forEach((ch, c) => { if (ch === ".") return; want++; const e = pg.find(p => p["data-cell"] === `${r},${c},${ch}`);
        if (!e || !same(pairs(e.points), H[ch](X0 + c * s, Y0 + r * s))) P.push(`squares: shape ${k + 1}'s cell in row ${r + 1}, column ${c + 1} ("${ch}") is not drawn exactly`); }));
      pg.forEach(p => { drawn += area(pairs(p.points)) / (s * s); if (!new RegExp(`\\b${TINTS[f.shapes.length - 1][k]}\\b`).test(p.class)) P.push(`squares: shape ${k + 1} is not in its tint (${TINTS[f.shapes.length - 1][k]})`); });
      if (pg.length !== want || Math.abs(drawn - qArea(z)) > 1e-3) P.push(`squares: shape ${k + 1} has area ${qArea(z)} in its data but ${+drawn.toFixed(3)} drawn`); });
    const ln = L.filter(l => l["data-line"] != null), Lf = f.line;
    if (!!Lf !== (ln.length === 1)) P.push("squares: the line " + (Lf ? "is missing" : "was not asked for"));
    if (Lf && ln.length === 1) { const [a, b] = lineEnds(ln[0]), W = f.w * s, Hh = f.h * s, rel = p => [p[0] - X0, p[1] - Y0];
      const on = p => { const [x, y] = rel(p); return Lf.x != null ? near(x, Lf.x * s, 0.06) : Lf.y != null ? near(y, Lf.y * s, 0.06) : Lf.d === "/" ? near(x / W + y / Hh, 1, 0.001) : near(x, y, 0.06); };
      if (!on(a) || !on(b) || !/\bfd\b/.test(ln[0].class)) P.push("squares: the dashed line is not exactly on its grid line or diagonal"); }
    if (f.shapes.length === 1 && !PG.filter(p => p["data-sq"] === "0").every(p => /\bfsq3\b/.test(p.class))) P.push("squares: a single shape is not in the strongest tint (fsq3)");
    const outl = PG.filter(p => p["data-sq"] != null).flatMap(p => { const ps = pairs(p.points); return ps.map((q, i) => [q, ps[(i + 1) % ps.length]]); });
    T.filter(t => /^shape\d$/.test(t["data-role"] || "")).forEach(t => { const b = inkBox(t), g = Math.min(...outl.map(([a, c]) => segBoxDist(a, c, b))); SHAPE_GAP.push(g); if (g < 4) P.push(`squares: the label "${t.s}" is ${g.toFixed(1)} from a shape outline (at least 4)`); });
    const sl = T.filter(t => /^shape\d$/.test(t["data-role"] || "")), cells = PG.filter(p => p["data-sq"] != null).map(p => { const ps = pairs(p.points); return [Math.min(...ps.map(q => q[0])), Math.min(...ps.map(q => q[1])), Math.max(...ps.map(q => q[0])), Math.max(...ps.map(q => q[1]))]; });
    sl.forEach(t => { const b = inkBox(t); if (cells.some(c => c[0] < b[2] && b[0] < c[2] && c[1] < b[3] && b[1] < c[3])) P.push(`squares: the label "${t.s}" is on a shaded cell`); });
    apart(sl, T, "squares labels");
    T.forEach(t => { if (t["data-role"] === "unit") { if (t.s !== `Each square is 1 ${f.unit}`) P.push(`squares: the key reads "${t.s}"`); } else if (/\d/.test(t.s)) P.push(`squares: a number is printed ("${t.s}")`); });
    if (!!f.unit !== T.some(t => t["data-role"] === "unit")) P.push("squares: the key " + (f.unit ? "is missing" : "was not asked for"));
  }
  if (f.t === "column" && f.vals2) {
    const gv = {}; L.filter(l => l["data-gv"] != null).forEach(l => { gv[+l["data-gv"]] = +l.y1; });
    const b1 = PG.filter(p => p["data-bar"] != null), b2 = PG.filter(p => p["data-bar2"] != null), top = p => Math.min(...pairs(p.points).map(q => q[1])), xr = p => [Math.min(...pairs(p.points).map(q => q[0])), Math.max(...pairs(p.points).map(q => q[0]))];
    f.vals.forEach((v, i) => { const a = b1.find(p => p["data-bar"] === String(i)), b = b2.find(p => p["data-bar2"] === String(i)), u = f.vals2[i];
      for (const [e, val, nm] of [[a, v, f.names[0]], [b, u, f.names[1]]]) { if (val > 0 && !e) { P.push(`column: no ${nm} bar for ${f.cats[i]}`); continue; } if (!e) continue;
        if (gv[val] == null || !near(top(e), gv[val], 0.06)) P.push(`column: the ${nm} bar for ${f.cats[i]} (${val}) does not end on its grid line`); if (!/\bfbar\d?\b/.test(e.class)) P.push("column: a bar without a tint"); }
      if (a && b && !near(xr(a)[1], xr(b)[0], 0.06)) P.push(`column: the two bars for ${f.cats[i]} do not touch`);
      if (a && !/\bfbar\b/.test(a.class) || b && !/\bfbar2\b/.test(b.class)) P.push(`column: the bars for ${f.cats[i]} are not in two different tints`); });
    const keys = PG.filter(p => p["data-key"] != null), kt = T.filter(t => /^key\d$/.test(t["data-role"] || "")), topLine = Math.min(...Object.values(gv));
    if (keys.length !== 2 || !/\bfbar\b/.test(keys[0].class) || !/\bfbar2\b/.test(keys[1].class) || kt.map(t => t.s).join("|") !== f.names.join("|")) P.push("column: the key does not show the two names in the two tints");
    if ([...keys.flatMap(k => pairs(k.points).map(q => q[1])), ...kt.map(t => inkBox(t)[3])].some(y => y >= topLine)) P.push("column: the key is not above the plot");
    const cat = T.filter(t => /^cat\d+$/.test(t["data-role"] || "")); for (const a of cat) for (const b of cat) if (a["data-role"] < b["data-role"]) { const g = boxGap(inkBox(a), inkBox(b)); if (g < 8) P.push(`column: category names "${a.s}" and "${b.s}" are ${g.toFixed(1)} apart (at least 8)`); }
    apart(kt, T, "column key");
  }
  return P;
}

// ---- the answer never printed and never in the alt text
const fparse = s => { const m = String(s).trim().match(/^-?\d+(?:\.\d+)?$/); return m ? +m[0] : null; };
function dataNums(f) { const out = new Set(); const walk = (x, k) => { if (["t", "need"].includes(k)) return; if (Array.isArray(x)) x.forEach(v => walk(v)); else if (x && typeof x === "object") Object.entries(x).forEach(([kk, v]) => walk(v, kk)); else if (x != null && fparse(x) != null) out.add(String(fparse(x))); }; walk(f); return out; }
const answers = q => [q.mc ? q.mc["ABCDE".indexOf(q.a)] : q.a, ...(q.alts || [])].map(s => String(s).replace(/−/g, "-").replace(/\s+/g, " ").trim());
// given data the question asks the student to read: a gridmap mark whose cell the question names, or (multiple choice)
// one of the labelled shapes to choose from ("Shape Q")
const readMark = (q, a) => (q.fig.t === "gridmap" && (q.fig.marks || []).some(m => String(m.l) === a && new RegExp(`\\b${m.at}\\b`).test(q.q)))
  || (q.fig.t === "squares" && !!q.mc && (q.fig.shapes || []).some(z => z.l != null && a === "Shape " + z.l));
function answerPrinted(q, html) {
  return texts(html).filter(t => !/\bftk\b/.test(t.class || "") && t["data-role"] !== "compass" && t["data-role"] !== "unit").map(t => t.s.trim())
    .filter(s => answers(q).some(a => !readMark(q, a) && (s === a || s.split(/[\s=:(),]+/).includes(a)))).map(s => `"${s}"`);
}
function answerInAlt(q, alt) {
  const ok = dataNums(q.fig), out = [];
  for (const a of answers(q)) { if (readMark(q, a)) continue;
    const re = new RegExp(`(^|[^\\w./])${a.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![\\w/]|\\.\\d)`, /^[A-H][1-8]$/.test(a) ? "" : "i");
    if (re.test(alt) && !(fparse(a) != null && ok.has(String(fparse(a))) && !/^[A-H][1-8]$/.test(a))) out.push(`"${a}"`); }
  // a cell the question asks for is never named in the alt text unless the question gives it
  answers(q).filter(a => /^[A-H][1-8]$/.test(a) && !new RegExp(`\\b${a}\\b`).test(q.q) && new RegExp(`\\b${a}\\b`).test(alt)).forEach(a => { if (!out.includes(`"${a}"`)) out.push(`the cell ${a}`); });
  if (q.fig.t === "squares" && /half square/.test(alt) && !q.fig.shapes.some(z => /[abcd]/.test(z.rows.join("")))) out.push("\"half squares\" when the figure has none");
  if (q.fig.t === "squares") (q.fig.shapes || []).forEach(z => { const ar = qArea(z); if (new RegExp(`(^|[^\\w.])${ar}(?![\\w]|\\.\\d)`).test(alt) && ![q.fig.w, q.fig.h].includes(ar)) out.push(`a shape's area (${ar})`); });
  return out;
}
// the fixture answers, worked out from each figure's data (and the numbers the question gives)
const DIRS = ["North", "East", "South", "West"];
const FIXTURE_ANSWERS = [
  (f, q) => { const m = q.q.match(/(\d+) squares to the right of ([A-H]\d)/), c = cellOf(m[2], f.cols, f.rows); return cellName(c.c + +m[1], c.r); },
  f => String(f.route.slice(1).reduce((s, x, i) => { const a = cellOf(f.route[i], f.cols, f.rows), b = cellOf(x, f.cols, f.rows); return s + Math.abs(a.c - b.c) + Math.abs(a.r - b.r); }, 0)),
  (f, q) => { let d = DIRS.indexOf(q.q.match(/facing (\w+)/)[1].replace(/^./, c => c.toUpperCase())); if (/quarter turn to the right/.test(q.q)) d += 1; if (/half turn/.test(q.q)) d += 2; return DIRS[d % 4]; },
  (f, q) => String(f.marks.find(m => m.at === q.q.match(/square ([A-H]\d)/)[1]).l),
  f => String(qArea(f.shapes[0])), f => String(qArea(f.shapes[0])),
  f => String(symLines(f.shapes[0])),
  f => { const P = f.shapes.find(z => z.l === "P"), img = qkey(reflectQ(quarters(P), f.line, f.w, f.h)), hit = f.shapes.filter(z => z !== P && qkey(quarters(z)) === img).map(z => z.l);
    return hit.length === 1 ? "Shape " + hit[0] : hit.length === 2 ? `Both ${hit[0]} and ${hit[1]}` : "Neither Q nor R"; },
  f => String(perimeter(f.shapes[0])),
  (f, q) => String(+q.q.match(/(\d+) cubes high/)[1] * qArea(f.shapes[0])),
  f => String(qArea(f.shapes.find(z => z.l === "A")) - qArea(f.shapes.find(z => z.l === "B"))),
  (f, q) => { const i = f.cats.findIndex(c => q.q.toLowerCase().includes(c.toLowerCase())); return String(f.vals[i] + f.vals2[i]); },
  (f, q) => { const i = f.cats.findIndex(c => q.q.toLowerCase().includes(c.toLowerCase())); return String(f.vals2[i] - f.vals[i]); },
  (f, q) => { const k = f.names.findIndex(n => q.q.includes(n)); return String((k ? f.vals2 : f.vals).reduce((s, v) => s + v, 0)); },
];

function allFigures(A, fixture) {  // [where, question or null, fig]
  const out = [], add = (where, q, f) => { if (isNew(f)) out.push([where, q, f]); };
  A.CHAPTERS.forEach(ch => { ch.questionPool.forEach(q => add(`Year 9 ${q.id || ch.num}`, q, q.fig)); (ch.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`Year 9 card ${c.title}`, null, f))); });
  (A.ASSESSMENT || []).forEach(q => add(`bank ${q.id}`, q, q.fig));
  content("content/s4.js").forEach(u => { u.questionPool.forEach(q => add(`s4 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s4 card ${c.title}`, null, f))); });
  content("content/s2.js").forEach(u => { u.questionPool.forEach(q => add(`s2 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s2 card ${c.title}`, null, f))); });  // Stage 2 (Phase 3a-2)
  content("content/s3.js").forEach(u => { u.questionPool.forEach(q => add(`s3 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s3 card ${c.title}`, null, f))); });  // Stage 3 (Phase 3b-1)
  content("content/oc.js").forEach(u => u.questionPool.forEach(q => add(`oc ${q.topic}`, q, q.fig)));  // the OC bank (Phase 4b-1): used only by the mock test
  fixture.forEach((q, i) => add(`fixture ${i + 1}`, q, q.fig));
  return out;
}
function run(A, fixture) {  // name -> true or a list of problems
  const r = {}; TW = A.figTW;
  for (const [where, q, f] of allFigures(A, fixture)) {
    let html = ""; try { html = A.renderFig(f); } catch (e) { html = ""; }
    let dp, dr; try { dp = dataProblems(f); } catch (e) { dp = ["the data could not be read: " + e.message]; } try { dr = html ? drawnProblems(f, html) : ["nothing drawn"]; } catch (e) { dr = ["the drawing could not be read: " + e.message]; }
    r[`${where} (${f.t}): data rules`] = dp.length ? dp : true;
    r[`${where} (${f.t}): drawn rules`] = dr.length ? dr : true;
    if (q) { const pr = answerPrinted(q, html); r[`${where} (${f.t}): the answer is not printed in the figure`] = pr.length ? ["printed: " + pr.join(", ")] : true; }
    let alt = ""; try { alt = A.figAlt(f); } catch (e) {} r[`${where} (${f.t}): alt text`] = alt && alt.length > 20 ? true : ["no alt text"];
    if (q) { const pa = answerInAlt(q, alt); r[`${where} (${f.t}): the answer is not in the alt text`] = pa.length ? ["in the alt text: " + pa.join(", ")] : true; }
  }
  return r;
}
// every existing column graph (no vals2), drawn by this page and by main: [where, fig]
function oldColumns(A) {
  const out = [], add = (w, f) => { if (f && f.t === "column" && f.vals2 == null && f.names == null) out.push([w, f]); };
  A.CHAPTERS.forEach(ch => { ch.questionPool.forEach(q => add(`Year 9 ${q.id}`, q.fig)); (ch.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`Year 9 card ${c.title}`, f))); });
  (A.ASSESSMENT || []).forEach(q => add(`bank ${q.id}`, q.fig));
  for (const [nm, rel] of [["s4", "content/s4.js"], ["fxf", "tests/fixtures/fx-figures-2b.js"], ["fxg", "tests/fixtures/fx-figures-2b2.js"]])
    content(rel).forEach(u => { u.questionPool.forEach((q, i) => add(`${nm} ${u.num} question ${i + 1}`, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`${nm} card ${c.title}`, f))); });
  return out;
}
function mainCode() { for (const ref of ["origin/main", "main"]) { try { return [ref, script(execSync(`git show ${ref}:index.html`, { cwd: path.join(__dirname, ".."), encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }))]; } catch (e) {} } return [null, null]; }
function columnDiff(A, M) { const cs = oldColumns(A); return { n: cs.length, changed: cs.filter(([, f]) => A.renderFig(f) !== M.renderFig(f)).map(([w]) => w) }; }

let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const A0 = load(CODE), base = run(A0, FIXTURE);
for (const [n, v] of Object.entries(base)) ok(v === true, n + (v === true ? "" : " — " + v.join("; ")));
const byType = [["gridmap", f => f.t === "gridmap"], ["squares", f => f.t === "squares"], ["side-by-side column", f => f.t === "column" && f.vals2]].map(([n, t]) => [n, FIXTURE.filter(q => t(q.fig)).length]);
ok(byType.every(([, n]) => n >= 3), `fixture: at least 3 questions per type (${byType.map(([t, n]) => t + " " + n).join(", ")})`);
ok(FIXTURE.length === FIXTURE_ANSWERS.length, `fixture: an answer check for each of the ${FIXTURE.length} questions`);
FIXTURE.forEach((q, i) => { let got = "?"; try { got = FIXTURE_ANSWERS[i](q.fig, q); } catch (e) { got = "error: " + e.message; }
  ok(got === answers(q)[0], `fixture ${i + 1} (${q.fig.t}): the answer ${answers(q)[0]} is worked out again from the figure's data (${got})`); });
ok(FIXTURE.some(q => q.fig.need === "H") && FIXTURE.some(q => q.fig.need === "R"), `fixture: REQUIRED (${FIXTURE.filter(q => q.fig.need === "R").length}) and HELPFUL (${FIXTURE.filter(q => q.fig.need === "H").length}) figures`);
const has = t => FIXTURE.some(q => t(q.fig));
[["a route", f => f.t === "gridmap" && f.route], ["a compass with N only", f => f.t === "gridmap" && f.compass && !f.compassAll], ["a compass with N, E, S and W", f => f.t === "gridmap" && f.compassAll],
 ["a grid map with 4 marks", f => f.t === "gridmap" && (f.marks || []).length >= 4], ["half squares of every corner a, b, c, d", null],
 ["three shapes and a mirror line", f => f.t === "squares" && f.shapes.length === 3 && f.line], ["two shapes with labels", f => f.t === "squares" && f.shapes.length === 2 && f.shapes.every(z => z.l)],
 ["a squares key", f => f.t === "squares" && f.unit], ["a side-by-side column graph with 4 categories", f => f.t === "column" && f.vals2 && f.cats.length === 4]].forEach(([n, t]) => {
  if (!t) { const ch = new Set(FIXTURE.filter(q => q.fig.t === "squares").flatMap(q => q.fig.shapes.flatMap(z => [...z.rows.join("")]))); ok(["a", "b", "c", "d"].filter(c => ch.has(c)).length >= 3, `fixture: includes half squares (${["a", "b", "c", "d"].filter(c => ch.has(c)).join(", ")})`); return; }
  ok(has(t), `fixture: includes ${n}`); });
const SG0 = [...SHAPE_GAP], ones = FIXTURE.filter(q => q.fig.t === "squares" && q.fig.shapes.length === 1);
ok(ones.length >= 5 && ones.every(q => (A0.renderFig(q.fig).match(/class="fsq\d"/g) || []).every(c => c === 'class="fsq3"')), `squares: every single-shape figure uses the strongest tint, fsq3 (${ones.length} figures)`);
ok(SG0.length >= 5 && Math.min(...SG0) >= 4, `squares: every shape label at least 4 units from every shape outline (estimated wide-font box; ${SG0.length} labels, closest ${Math.min(...SG0).toFixed(1)})`);
const all3 = allFigures(A0, []), n3 = all3.filter(([w]) => !/^(s[23]|oc) /.test(w)).length, s23 = all3.filter(([w]) => /^s2 /.test(w)).length, s33 = all3.filter(([w]) => /^s3 /.test(w)).length, oc3 = all3.filter(([w]) => /^oc /.test(w)).length;
ok(n3 === 0 && s23 >= 12, `Year 9, Stage 4 and the bank: ${n3} figure(s) of the new types; Stage 2 (Phase 3a-2): ${s23}; Stage 3 (Phase 3b-1): ${s33}; the OC bank (Phase 4b-1): ${oc3}; each checked above with the fixture's rules`);

// ---- bad input: nothing is drawn
const BAD = [
  ["a grid map with 9 columns", { t: "gridmap", cols: 9, rows: 5 }], ["a grid map with 1 row", { t: "gridmap", cols: 4, rows: 1 }],
  ["a mark off the grid (G1 on 6 columns)", { t: "gridmap", cols: 6, rows: 5, marks: [{ at: "G1", l: "X" }] }], ["a mark without a label", { t: "gridmap", cols: 6, rows: 5, marks: [{ at: "B2" }] }],
  ["a diagonal route step", { t: "gridmap", cols: 6, rows: 5, route: ["A1", "B2"] }], ["a route that stays in one cell", { t: "gridmap", cols: 6, rows: 5, route: ["A1", "A1", "A3"] }],
  ["a route of one cell", { t: "gridmap", cols: 6, rows: 5, route: ["A1"] }], ["compassAll without a compass", { t: "gridmap", cols: 6, rows: 5, compassAll: true }],
  ["squares 13 wide", { t: "squares", w: 13, h: 4, shapes: [{ rows: ["#".repeat(13), ".".repeat(13), ".".repeat(13), ".".repeat(13)] }] }],
  ["a row of the wrong length", { t: "squares", w: 4, h: 2, shapes: [{ rows: ["##..", "#.."] }] }], ["a cell that is not . # a b c d", { t: "squares", w: 3, h: 2, shapes: [{ rows: ["#x.", "..."] }] }],
  ["four shapes", { t: "squares", w: 4, h: 2, shapes: [0, 1, 2, 3].map(k => ({ rows: [[0, 1, 2, 3].map(j => j === k ? "#" : ".").join(""), "...."] })) }],
  ["two shapes on one cell", { t: "squares", w: 3, h: 2, shapes: [{ rows: ["##.", "..."] }, { rows: [".#.", "..."] }] }],
  ["a line on the grid's edge", { t: "squares", w: 3, h: 2, shapes: [{ rows: ["#..", "..."] }], line: { x: 0 } }],
  ["a diagonal line on a grid that is not square", { t: "squares", w: 3, h: 2, shapes: [{ rows: ["#..", "..."] }], line: { d: "/" } }],
  ["an empty shape", { t: "squares", w: 3, h: 2, shapes: [{ rows: ["...", "..."] }] }],
  ["vals2 without names", { t: "column", cats: ["A", "B"], vals: [1, 2], vals2: [2, 1], step: 1 }], ["three names", { t: "column", cats: ["A", "B"], vals: [1, 2], vals2: [2, 1], names: ["x", "y", "z"], step: 1 }],
  ["vals2 shorter than vals", { t: "column", cats: ["A", "B"], vals: [1, 2], vals2: [2], names: ["x", "y"], step: 1 }]];
BAD.forEach(([n, f]) => { let h = "x"; try { h = A0.renderFig(f); } catch (e) { h = "error: " + e.message; } ok(h === "" && dataProblems(f).length > 0, `bad input rejected (${n}): nothing drawn, and the data rules name it (${dataProblems(f)[0] || "none"})`); });

// ---- every existing column graph byte for byte as main
const [REF, MCODE] = mainCode(), M0 = MCODE ? load(MCODE) : null;
let CD = null;
if (M0) { CD = columnDiff(A0, M0); ok(CD.n >= 4 && CD.changed.length === 0, `every existing column graph drawn byte for byte as ${REF} draws it (${CD.n} compared, ${CD.changed.length} changed${CD.changed.length ? ": " + CD.changed.join(", ") : ""})`); }
else ok(false, "main's index.html could not be read (git show origin/main:index.html)");

// ---- deliberate faults: each must make a named check fail
const clone = x => JSON.parse(JSON.stringify(x)), fx = (i, ch) => { const F2 = clone(FIXTURE); ch(F2[i]); return F2; };
const FAULTS = [  // [name, code change or null, fixture change or null, the check that must fail]
  ["a mark's dot off its cell centre", ["M.forEach(m=>C.circle(m.p,4,'fpt'", "M.forEach(m=>C.circle(gadd(m.p,gp(2,0)),4,'fpt'"], null, "fixture 2 (gridmap): drawn rules"],
  ["a route vertex off its cell centre", ["rs.forEach(([a,b],i)=>C.line(a,b,'fhl'", "rs.forEach(([a,b],i)=>C.line(a,gadd(b,gp(0,2)),'fhl'"], null, "fixture 2 (gridmap): drawn rules"],
  ["a diagonal route step", null, fx(1, q => { q.fig.route = ["A1", "D1", "E2", "F4"]; }), "fixture 2 (gridmap): data rules"],
  ["column letters off their columns", ["C.text(gp((c+0.5)*s,8),LT[c]", "C.text(gp((c+0.6)*s,8),LT[c]"], null, "fixture 1 (gridmap): drawn rules"],
  ["rows numbered from the top", ["C.text(gp(-8,-(r-0.5)*s),String(r)", "C.text(gp(-8,-(r-0.5)*s),String(nr+1-r)"], null, "fixture 1 (gridmap): drawn rules"],
  ["the compass on the grid", ["const cx=W-10,cy=-H-20;", "const cx=W-10,cy=-H+20;"], null, "fixture 3 (gridmap): drawn rules"],
  ["the compass on the left", ["const cx=W-32,cy=-H-38;", "const cx=40,cy=-H-38;"], null, "fixture 2 (gridmap): drawn rules"],
  ["a label placed on the route (its clearance not checked)", ["if(!C.clear(z.b)||!far(z.b))continue;", "if(0)continue;"], fx(1, q => { q.fig.marks = [{ at: "B2", l: "School" }]; q.fig.route = ["A3", "D3", "D1"]; }), "fixture 2 (gridmap): drawn rules"],
  ["the asked cell named in the alt text", null, fx(0, q => { q.fig.marks.push({ at: "D3", l: "Bank" }); }), "fixture 1 (gridmap): the answer is not in the alt text"],
  ["a half square with the wrong corner", ["a:[TL,BR,BL],", "a:[TL,TR,BL],"], null, "fixture 6 (squares): drawn rules"],
  ["a half square drawn full", ["a:[TL,BR,BL],", "a:[TL,TR,BR,BL],"], null, "fixture 6 (squares): drawn rules"],
  ["a shaded cell not drawn", ["if(ch!=='.')C.poly(f2sqCell(", "if(ch!=='.'&&!(r===1&&c===1))C.poly(f2sqCell("], null, "fixture 5 (squares): drawn rules"],
  ["the mirror line off its grid line", ["[gp(L.x*s,-e),gp(L.x*s,H+e)]", "[gp(L.x*s+3,-e),gp(L.x*s+3,H+e)]"], null, "fixture 8 (squares): drawn rules"],
  ["two shapes in one tint", ["['fsq1','fsq2','fsq3']][S.length-1]", "['fsq1','fsq1','fsq3']][S.length-1]"], null, "fixture 8 (squares): drawn rules"],
  ["a single shape in the lightest tint", ["TC=[['fsq3'],", "TC=[['fsq1'],"], null, "fixture 5 (squares): drawn rules"],
  ["a shape label 2 units above its shape", ["const tries=[[gp(xm,r0*s-9),{anchor:'middle',base:'auto'}],", "const tries=[[gp(xm,r0*s-2),{anchor:'middle',base:'auto'}]],T1=["], null, "fixture 8 (squares): drawn rules"],
  ["\"half squares\" in the alt text of a figure with none", ["with shaded squares${S.some(", "with shaded squares and half squares${0&&S.some("], null, "fixture 5 (squares): the answer is not in the alt text"],
  ["a mark's cell not shaded", ["C.items.unshift(...[...new Set(M.map(m=>m.at))]", "C.items.unshift(...[...new Set(M.slice(1).map(m=>m.at))]"], null, "fixture 2 (gridmap): drawn rules"],
  ["a cell shaded with no mark", ["C.items.unshift(...[...new Set(M.map(m=>m.at))]", "C.items.unshift(...[...new Set([...M.map(m=>m.at),'A1'])]"], null, "fixture 2 (gridmap): drawn rules"],
  ["the shaded cells drawn over the grid lines and the route", ["C.items.unshift(...[...new Set(M.map(m=>m.at))]", "C.items.push(...[...new Set(M.map(m=>m.at))]"], null, "fixture 2 (gridmap): drawn rules"],
  ["a shape's count in the alt text", ["with shaded squares${S.some(", "with shaded squares, ${S.map(z=>z.rows.join('').replace(/\\./g,'').length).join(' and ')} of them${0&&S.some("], null, "fixture 5 (squares): the answer is not in the alt text"],
  ["two shapes on one cell", null, fx(10, q => { q.fig.shapes[1].rows[1] = ".##...##.."; }), "fixture 11 (squares): data rules"],
  ["a shape label on a shaded cell", ["const tries=[[gp(xm,r0*s-9),", "const tries=[[gp(xm,ym),{anchor:'middle',base:'central'}]],T0=[[gp(xm,r0*s-9),"], null, "fixture 8 (squares): drawn rules"],
  ["a second-series value off the step", null, fx(13, q => { q.fig.vals2 = [20, 5, 12]; }), "fixture 14 (column): data rules"],
  ["a bar top off its grid line", ["if(u>0)C.poly([gp(xc,0),gp(xc,Y(u)),gp(xc+b2,Y(u)),gp(xc+b2,0)]", "if(u>0)C.poly([gp(xc,0),gp(xc,Y(u)-3),gp(xc+b2,Y(u)-3),gp(xc+b2,0)]"], null, "fixture 12 (column): drawn rules"],
  ["the two bars not touching", ["if(u>0)C.poly([gp(xc,0),gp(xc,Y(u)),gp(xc+b2,Y(u)),gp(xc+b2,0)]", "if(u>0)C.poly([gp(xc+3,0),gp(xc+3,Y(u)),gp(xc+b2+3,Y(u)),gp(xc+b2+3,0)]"], null, "fixture 12 (column): drawn rules"],
  ["both series in one tint", ["'fbar2',` data-bar2=", "'fbar',` data-bar2="], null, "fixture 12 (column): drawn rules"],
  ["the key inside the plot", ["const yk=Y(mx)-14-(f.y?26:0);", "const yk=Y(mx)+30;"], null, "fixture 12 (column): drawn rules"],
];
for (const [name, code, fixture, expect] of FAULTS) {
  let c2 = CODE;
  if (code) { const n = CODE.split(code[0]).length - 1; if (n !== 1) { ok(false, `deliberate fault (${name}): the code to change was found ${n} times (expected once)`); continue; } c2 = CODE.replace(code[0], code[1]); }
  let r; try { r = run(code ? load(c2) : A0, fixture || FIXTURE); } catch (e) { r = {}; }
  ok(r[expect] !== undefined && r[expect] !== true, `deliberate fault (${name}): caught ("${expect}" fails${Array.isArray(r[expect]) ? ": " + r[expect][0] : ""})`);
}
// an existing column graph drawn differently (the slot width 56 → 58): the byte-for-byte check must name it
if (M0) { const c2 = CODE.replace("PW0=Math.min(n*(two?72:56)", "PW0=Math.min(n*(two?72:58)"), d = c2 !== CODE ? columnDiff(load(c2), M0) : { changed: [] };
  ok(d.changed.length > 0, `deliberate fault (an existing column graph drawn with slots of 58 instead of 56): caught by the byte-for-byte check (${d.changed.length} changed)`); }
console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
