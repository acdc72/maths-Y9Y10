// Phase 2b-2 (docs/figures-2b2.md): the ten geometry and number figure types (numberline, clock, fraction,
// circle, polygon, parallel, angpoint, rectilinear, cubes, net). For every such figure in Year 9, Stage 4, Stage 2, the assessment
// bank and the fixture course tests/fixtures/fx-figures-2b2.js, it checks the data rules and the drawn SVG (its
// coordinates):
//   - number line: ticks evenly spaced; every point, arrow end and jump end exactly at its value; tick numbers clear;
//   - clock: both hands within 0.5° of 30 × hour + 0.5 × minutes and 6 × minutes; the alt text never gives the time;
//   - fraction: all parts equal (to 0.5%); the shaded count is the data's;
//   - circle and polygon: drawn to scale from the data; every numbered angle drawn within 0.5° of its label; a
//     polygon's interior angles add to (n − 2) × 180 when all are given; equal-side ticks only on equal sides (0.5%);
//     parallel arrows only on parallel sides;
//   - parallel lines: the two lines parallel; each numbered angle within 0.5°; an unknown never drawn with its value;
//   - angles at a point: 360 when all are given; vertically opposite angles drawn equal;
//   - parallel arrows (owner's review of PR #27): every arrow head of one group points the same way (within 1°);
//   - side labels (owner's review of PR #27): any two at least 8 units apart, each nearer its own side than any other side
//     of the outline; two labels on sides that face each other across a gap (a notch) never side by side on one line:
//     at least 8 units apart along the sides (different heights), unless one is outside on a pointer;
//   - rectilinear: every corner 90°, drawn to scale, lengths consistent, a "?" side worked out from the others;
//   - cubes: every cube supported, counted from the height map, every visible face drawn in its place;
//   - net: folded in 3D by this test into its solid with no faces overlapping; fold lines on shared edges only;
//   - no text under 14 units, at most 312 units wide, everything inside the viewBox, an alt text; the answer never
//     printed and never in the alt text (except a value given in the data, which the question asks the student to read).
// The fixture answers are worked out again from each figure's data, then deliberate faults must each be caught.
// Usage: node figures-2b2.test.js [index.html]
const fs = require("fs"), path = require("path");
const file = process.argv[2] || path.join(__dirname, "..", "index.html");
const CODE = [...fs.readFileSync(file, "utf8").matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
if (!/function figNumline\(/.test(CODE)) {  // --live tests main before Phase 2b-2
  console.log("PASS this page has no Phase 2b-2 figures yet (main before Phase 2b-2): nothing to check"); console.log("RESULT 1/1"); process.exit(0);
}
const TYPES = ["numberline", "clock", "fraction", "circle", "polygon", "parallel", "angpoint", "rectilinear", "cubes", "net"];
function load(code) {
  const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,figTW,CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {}, addEventListener() {} }, { onLine: true },
    { log() {}, warn() {}, error() {} }, { hostname: "x", search: "" }, () => 0);
}
function content(rel) {  // the units of a content file (registerCourseContent({...}))
  const p = path.join(__dirname, "..", rel); if (!fs.existsSync(p)) return [];
  let got = null; new Function("registerCourseContent", "registerMockBank", fs.readFileSync(p, "utf8"))(x => { got = x; },  // the OC bank (content/oc.js, Phase 4b-1) as one unit
    x => { got = { units: [{ id: "oc", num: "OC bank", concepts: [], questionPool: x.questions }] }; }); return got ? got.units : [];
}
const FIXTURE = content("tests/fixtures/fx-figures-2b2.js").flatMap(u => u.questionPool);

// ---- numbers: exact fractions, values in the data ("3/4", 0.25), numbers in labels ("65°", "5 cm")
const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a || 1; };
const fr = (n, d = 1) => { const g = gcd(n, d), s = d < 0 ? -1 : 1; return [s * n / g, s * d / g]; };
const fadd = (a, b) => fr(a[0] * b[1] + b[0] * a[1], a[1] * b[1]), fsub = (a, b) => fadd(a, [-b[0], b[1]]), fmul = (a, b) => fr(a[0] * b[0], a[1] * b[1]);
const fstr = a => a[1] === 1 ? String(a[0]) : a[0] + "/" + a[1];
function fparse(s) {
  s = String(s).trim().replace(/−/g, "-"); let m;
  if ((m = s.match(/^\+?(-?\d+)\/(\d+)$/))) return fr(+m[1], +m[2]);
  if ((m = s.match(/^\+?(-?)(\d*)\.?(\d*)$/)) && (m[2] || m[3])) { const d = 10 ** m[3].length; return fr((m[1] ? -1 : 1) * (+(m[2] || 0) * d + +(m[3] || 0)), d); }
  return null;
}
const num = v => { if (typeof v === "number") return v; const f = fparse(v); return f ? f[0] / f[1] : NaN; };
const degOf = s => { const m = String(s == null ? "" : s).match(/^(\d+(?:\.\d+)?)°$/); return m ? +m[1] : null; };
const lenOf = s => { const m = String(s == null ? "" : s).match(/^(\d+(?:\.\d+)?)\s*(mm|cm|m|km)?$/); return m ? +m[1] : null; };
// the same in one unit (cm), for the scale checks, so "0.5 m" and "30 cm" on one figure compare (Phase 2c: s4 kites)
const UNIT_CM = { mm: 0.1, cm: 1, m: 100, km: 100000 };
const lenCm = s => { const m = String(s == null ? "" : s).match(/^(\d+(?:\.\d+)?)\s*(mm|cm|m|km)?$/); return m ? +m[1] * (m[2] ? UNIT_CM[m[2]] : 1) : null; };
const isUnknown = s => /^(\?|[a-zθα-ω]°?)$/.test(String(s));
const mixed = a => { const [n, d] = a; if (d === 1 || Math.abs(n) < d) return fstr(a); return `${Math.trunc(n / d)} ${Math.abs(n) % d}/${d}`; };

// ---- the SVG, read back
const attrs = s => { const o = {}; for (const m of s.matchAll(/([\w-]+)="([^"]*)"/g)) o[m[1]] = m[2]; return o; };
const els = (svg, tag) => [...svg.matchAll(new RegExp(`<${tag}\\b([^>]*?)/?>`, "g"))].map(m => attrs(m[1]));
const texts = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => Object.assign(attrs(m[1]), { s: m[2].replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'") }));
const nums = s => [...String(s).matchAll(/-?\d+(?:\.\d+)?/g)].map(Number);
const pairs = s => { const n = nums(s), o = []; for (let i = 0; i + 1 < n.length; i += 2) o.push([n[i], n[i + 1]]); return o; };
const near = (a, b, e = 0.11) => Math.abs(a - b) <= e;
const D = 180 / Math.PI, dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const angSvg = (from, to) => (Math.atan2(-(to[1] - from[1]), to[0] - from[0]) * D + 360) % 360;   // math direction of a vector on the SVG
const lineEnds = l => [[+l.x1, +l.y1], [+l.x2, +l.y2]];
// the angle an arc path (M p0 A r r 0 large sweep p1, centred at data-at) sweeps, in degrees
function arcDeg(p) {
  const n = nums(p.d), c = nums(p["data-at"]), p0 = [n[0], n[1]], p1 = [n[n.length - 2], n[n.length - 1]], large = n[5], sweep = n[6];
  let a = (angSvg(c, p1) - angSvg(c, p0) + 360) % 360; if (sweep === 1) a = 360 - a; if (large === 1 && a < 180) a = 360 - a; if (large === 0 && a > 180) a = 360 - a; return a;
}
const area = ps => Math.abs(ps.reduce((s, p, i) => s + p[0] * ps[(i + 1) % ps.length][1] - ps[(i + 1) % ps.length][0] * p[1], 0)) / 2;
const interior = (ps, i) => {  // the interior angle at vertex i of a simple polygon (any orientation)
  const n = ps.length, a = ps[(i + n - 1) % n], v = ps[i], b = ps[(i + 1) % n], sa = ps.reduce((s, p, k) => s + p[0] * ps[(k + 1) % n][1] - ps[(k + 1) % n][0] * p[1], 0);
  const ang = Math.atan2(a[1] - v[1], a[0] - v[0]) - Math.atan2(b[1] - v[1], b[0] - v[0]); let d = ((ang * D) % 360 + 360) % 360; return sa > 0 ? d : 360 - d;
};
const dirDiff = (a, b) => { let d = Math.abs(a - b) % 180; return Math.min(d, 180 - d); };  // between two undirected directions

// ---- data rules (problems as text; [] when the figure's data is right)
function solvableSides(f) {  // rectilinear: each "?" side is the only side without a number in its direction
  const P = [], n = f.pts.length, S = f.sides || [];
  for (let i = 0; i < n; i++) if (String(S[i]) === "?") {
    const a = f.pts[i], b = f.pts[(i + 1) % n], hz = a[1] === b[1];
    const others = [...Array(n).keys()].filter(k => k !== i && (f.pts[k][1] === f.pts[(k + 1) % n][1]) === hz);
    if (others.some(k => lenOf(S[k]) == null)) P.push(`rectilinear: the side marked ? (side ${i + 1}) cannot be worked out: another ${hz ? "horizontal" : "vertical"} side has no length`);
  }
  return P;
}
function polyPts(f) { if (f.regular) { const n = f.regular; return Array.from({ length: n }, (_, k) => { const a = (-90 - 180 / n + 360 * k / n) / D; return [Math.cos(a), Math.sin(a)]; }); } return f.pts; }
function dataProblems(f) {
  const P = [];
  if (f.t === "numberline") {
    const fr0 = num(f.from), to = num(f.to), st = num(f.step), n = (to - fr0) / st;
    if (!(Math.abs(n - Math.round(n)) < 1e-9) || n < 2 || n > 20) P.push("number line: 3 to 21 ticks, to - from a whole number of steps");
    const inR = v => v >= fr0 - 1e-9 && v <= to + 1e-9, onT = v => Math.abs((v - fr0) / st - Math.round((v - fr0) / st)) < 1e-9;
    [...(f.pts || []).map(p => p.v), ...(f.arrows || []).map(a => a.v), ...(f.jumps || []).flatMap(j => [j.from, j.to])].forEach(v => { if (!inR(num(v))) P.push(`number line: ${v} is off the line`); });
    [...(f.ask || []), ...(f.hide || [])].forEach(v => { if (!onT(num(v)) || !inR(num(v))) P.push(`number line: ${v} is not a tick`); });
    // s2-summary-cards: a line with its own tick texts (labs) is not to scale, so a jump must fit the two texts it joins ($6.35 +$0.65 → $7)
    const plain = s => fparse(String(s == null ? "" : s).replace(/^\+/, "").replace("$", "")), at = v => { const t = f.labs && plain(f.labs[Math.round((num(v) - fr0) / st)]); return t ? t[0] / t[1] : num(v); };
    (f.jumps || []).forEach(j => { const l = plain(j.l); if (l && Math.abs(l[0] / l[1] - (at(j.to) - at(j.from))) > 1e-9) P.push(`number line: the jump ${j.l} does not go from ${j.from} to ${j.to}`); });
  }
  if (f.t === "clock" && !(Number.isInteger(f.h) && f.h >= 1 && f.h <= 12 && Number.isInteger(f.m || 0) && (f.m || 0) >= 0 && (f.m || 0) <= 59)) P.push("clock: hour 1 to 12, minutes 0 to 59");
  if (f.t === "fraction") (f.models || [f]).forEach((m, i) => {
    const n = m.model === "grid" ? m.rows * m.cols : m.parts, ok = m.model === "grid" ? m.rows >= 1 && m.rows <= 10 && m.cols >= 1 && m.cols <= 10 : m.model === "circle" ? n >= 2 && n <= 12 : n >= 2 && n <= 24;
    if (!ok) P.push(`fraction: model ${i + 1} has ${n} parts (bar 2 to 24, circle 2 to 12, grid up to 10 by 10)`);
    const sh = m.which || Array.from({ length: m.shade || 0 }, (_, k) => k); if (sh.some(k => k < 0 || k >= n) || new Set(sh).size !== sh.length) P.push(`fraction: model ${i + 1} shades a part it does not have`);
  });
  if (f.t === "circle") {
    const L = x => x == null ? [] : Array.isArray(x) ? x : [x], sw = (a, b) => ((b - a) % 360 + 360) % 360, r = L(f.radius).map(x => lenOf(x.l)).find(v => v != null);
    L(f.sector).forEach(s => { const d = degOf(s.l); if (d != null && Math.abs(d - sw(s.from, s.to)) > 0.5) P.push(`circle: the sector labelled ${s.l} is ${sw(s.from, s.to).toFixed(1)}°`); });
    if (r != null) {
      L(f.chord).forEach(c => { const v = lenOf(c.l); if (v != null && Math.abs(2 * r * Math.sin(sw(c.from, c.to) / 2 / D) / v - 1) > 0.005) P.push(`circle: the chord labelled ${c.l} is not to scale with the radius ${r}`); });
      L(f.diameter).forEach(c => { const v = lenOf(c.l); if (v != null && Math.abs(2 * r / v - 1) > 0.005) P.push(`circle: the diameter ${c.l} is not twice the radius ${r}`); });
      L(f.arc).forEach(c => { const v = lenOf(c.l); if (v != null && Math.abs(r * sw(c.from, c.to) / D / v - 1) > 0.005) P.push(`circle: the arc ${c.l} is not to scale`); });
    }
  }
  if (f.t === "polygon") {
    const ps = polyPts(f), n = ps.length, len = i => dist(ps[i], ps[(i + 1) % n]), dir = i => Math.atan2(ps[(i + 1) % n][1] - ps[i][1], ps[(i + 1) % n][0] - ps[i][0]) * D;
    if (n < 3 || n > 8) P.push("polygon: 3 to 8 vertices");
    const grp = (a, what, eq) => { const g = {}; (a || []).forEach((c, i) => { if (c) (g[c] = g[c] || []).push(i); }); Object.values(g).forEach(is => is.forEach(i => { if (!eq(is[0], i)) P.push(`polygon: ${what} on sides ${is[0] + 1} and ${i + 1}, which are not ${what === "equal-side ticks" ? "equal" : "parallel"}`); })); };
    grp(f.ticks, "equal-side ticks", (i, j) => Math.abs(len(i) / len(j) - 1) <= 0.005); grp(f.par, "parallel arrows", (i, j) => dirDiff(dir(i), dir(j)) <= 0.5);
    const A = f.angles || [], nums2 = A.map(degOf); nums2.forEach((d, i) => { if (d != null && Math.abs(d - interior(ps, i)) > 0.5) P.push(`polygon: the angle at vertex ${i + 1} is labelled ${A[i]} but is ${interior(ps, i).toFixed(1)}°`); });
    if (A.length === n && nums2.every(d => d != null) && Math.abs(nums2.reduce((s, v) => s + v, 0) - (n - 2) * 180) > 1e-6) P.push(`polygon: the angles add to ${nums2.reduce((s, v) => s + v, 0)}, not ${(n - 2) * 180}`);
    (f.right || []).forEach(i => { if (Math.abs(interior(ps, i) - 90) > 0.5) P.push(`polygon: a right-angle mark at vertex ${i + 1}, which is ${interior(ps, i).toFixed(1)}°`); });
    if (f.ext && degOf(f.ext.l) != null && Math.abs(degOf(f.ext.l) - (180 - interior(ps, f.ext.at))) > 0.5) P.push(`polygon: the exterior angle ${f.ext.l} is not 180° − the interior angle`);
    const sc = (f.sides || []).map((s, i) => lenOf(s) != null ? lenOf(s) / len(i) : null).filter(v => v != null); if (sc.some(v => Math.abs(v / sc[0] - 1) > 0.005)) P.push("polygon: the side lengths are not to scale");
  }
  if (f.t === "parallel") {
    const th = f.theta != null ? f.theta : (() => { for (const k of Object.keys(f.angles || {})) { const d = degOf(f.angles[k]); if (d != null) return /tr|bl/.test(k) ? d : 180 - d; } return 60; })();
    for (const [k, v] of Object.entries(f.angles || {})) {
      if (!/^[PQ]\.(tl|tr|bl|br)$/.test(k)) P.push(`parallel: ${k} is not one of the 8 positions`);
      const want = /tr|bl/.test(k) ? th : 180 - th, d = degOf(v); if (d != null && Math.abs(d - want) > 0.5) P.push(`parallel: ${k} is labelled ${v} but is ${want.toFixed(1)}°`);
    }
  }
  if (f.t === "angpoint") {
    const R = f.rays, n = R.length, g = i => ((R[(i + 1) % n] - R[i]) % 360 + 360) % 360 || 360, L = f.labels || [];
    if (R.some((a, i) => i && a <= R[i - 1]) || R[0] < 0 || R[n - 1] >= 360) P.push("angpoint: rays in order, from 0 to 359°");
    L.forEach((s, i) => { const d = degOf(s); if (d != null && Math.abs(d - g(i)) > 0.5) P.push(`angpoint: the angle labelled ${s} is ${g(i).toFixed(1)}°`); });
    (f.right || []).forEach(i => { if (Math.abs(g(i) - 90) > 0.5) P.push(`angpoint: a right-angle mark on a ${g(i)}° angle`); });
    const all = [...Array(n).keys()].map(i => (f.right || []).includes(i) ? 90 : degOf(L[i]));
    if (all.every(d => d != null) && Math.abs(all.reduce((s, v) => s + v, 0) - 360) > 1e-6) P.push(`angpoint: the angles add to ${all.reduce((s, v) => s + v, 0)}, not 360`);
    (f.lines || []).forEach(([i, j]) => { if (Math.abs(((R[j] - R[i]) % 360 + 360) % 360 - 180) > 0.5) P.push(`angpoint: rays ${i + 1} and ${j + 1} are not one straight line`); });
  }
  if (f.t === "rectilinear") {
    const ps = f.pts, n = ps.length;
    for (let i = 0; i < n; i++) { const a = ps[(i + n - 1) % n], v = ps[i], b = ps[(i + 1) % n]; if (!((a[0] === v[0]) !== (v[0] === b[0]) && (a[1] === v[1]) !== (v[1] === b[1]))) P.push(`rectilinear: the corner at (${v}) is not a right angle`); }
    const sc = (f.sides || []).map((s, i) => lenOf(s) != null ? lenOf(s) / dist(ps[i], ps[(i + 1) % n]) : null).filter(v => v != null);
    if (sc.some(v => Math.abs(v / sc[0] - 1) > 0.005)) P.push("rectilinear: the given lengths do not add up (not to scale)");
    P.push(...solvableSides(f));
  }
  if (f.t === "cubes") { const H = f.h || []; if (H.length < 1 || H.length > 4 || H.some(r => r.length < 1 || r.length > 4 || r.some(v => !Number.isInteger(v) || v < 0 || v > 4))) P.push("cubes: 1 to 4 rows and columns, heights 0 to 4"); }
  if (f.t === "net" && !["cube", "cuboid", "triprism", "pyramid"].includes(f.solid)) P.push("net: solid is cube, cuboid, triprism or pyramid");
  return P;
}

// ---- a net folded by this test: faces (2D polygons) joined along fold edges, each fold turned by 180° minus the solid's
// dihedral angle, every face to the same side. Then every edge must meet exactly one other face's edge, and no two
// faces may lie on top of each other.
function dihedral(f, i, j, faces) {
  if (f.solid === "cube" || f.solid === "cuboid") return 90;
  if (f.solid === "triprism") { if (faces[i].length === 4 && faces[j].length === 4) { const w = f.tri, a = Math.min(i, j), b = Math.max(i, j), k = (a === 0 && b === 2) ? [2, 0, 1] : [a, b, 3 - a - b]; return Math.acos((w[k[0]] ** 2 + w[k[1]] ** 2 - w[k[2]] ** 2) / (2 * w[k[0]] * w[k[1]])) * D; } return 90; }
  if (f.solid === "pyramid") return Math.acos((f.a / 2) / f.s) * D;
  return 90;
}
function fold(f, faces, folds) {  // faces: [[x, y], ...] per face; folds: [{a, b, f: [i, j]}]
  const n = faces.length, par = Array(n).fill(null), seen = new Set([0]), q = [0], cen = ps => [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length];
  while (q.length) { const i = q.shift(); folds.forEach(h => { const k = h.f[0] === i ? h.f[1] : h.f[1] === i ? h.f[0] : null; if (k != null && !seen.has(k)) { seen.add(k); par[k] = { from: i, h }; q.push(k); } }); }
  if (seen.size !== n) return { ok: false, why: "the faces are not all joined by fold lines" };
  const rot = (p, h, child) => {  // turn p about the hinge so that the child's side rises
    const a = h.a, b = h.b, u = [b[0] - a[0], b[1] - a[1]], L = Math.hypot(...u), ux = u[0] / L, uy = u[1] / L, c = cen(faces[child]);
    let nx = -uy, ny = ux; if ((c[0] - a[0]) * nx + (c[1] - a[1]) * ny < 0) { nx = -nx; ny = -ny; }
    const k = [ny, -nx, 0], th = (180 - dihedral(f, par[child].from, child, faces)) / D, v = [p[0] - a[0], p[1] - a[1], p[2]];
    const kv = k[0] * v[0] + k[1] * v[1] + k[2] * v[2], cr = [k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0]], C = Math.cos(th), S = Math.sin(th);
    return [a[0] + v[0] * C + cr[0] * S + k[0] * kv * (1 - C), a[1] + v[1] * C + cr[1] * S + k[1] * kv * (1 - C), v[2] * C + cr[2] * S + k[2] * kv * (1 - C)];
  };
  const F3 = faces.map((ps, i) => ps.map(p => { let x = [p[0], p[1], 0], j = i; while (par[j]) { x = rot(x, par[j].h, j); j = par[j].from; } return x; }));
  const ext = Math.max(...faces.flat().map(p => Math.abs(p[0])), ...faces.flat().map(p => Math.abs(p[1]))), d3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), tol = 0.004 * ext, edges = [];
  F3.forEach((ps, i) => ps.forEach((p, k) => edges.push([i, p, ps[(k + 1) % ps.length]])));
  for (const [i, a, b] of edges) { const m = edges.filter(([j, c, d]) => j !== i && ((d3(a, c) < tol && d3(b, d) < tol) || (d3(a, d) < tol && d3(b, c) < tol))).length; if (m !== 1) return { ok: false, why: `an edge of face ${i + 1} meets ${m} other edges when folded (1 expected)`, F3 }; }
  const c3 = F3.map(ps => [0, 1, 2].map(k => ps.reduce((s, p) => s + p[k], 0) / ps.length));
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) if (d3(c3[i], c3[j]) < tol) return { ok: false, why: `faces ${i + 1} and ${j + 1} lie on top of each other when folded`, F3 };
  return { ok: true, F3, c3 };
}
// the faces of a net from its data, built here independently of the app (grid cells; three rectangles and two triangles; a square and four triangles)
function netFaces(f) {
  if (f.solid === "cube" || f.solid === "cuboid") { const cw = f.cols, rh = f.rows, cx = i => cw.slice(0, i).reduce((s, v) => s + v, 0), ry = i => rh.slice(0, i).reduce((s, v) => s + v, 0);
    return f.cells.map(([r, c]) => [[cx(c), ry(r)], [cx(c) + cw[c], ry(r)], [cx(c) + cw[c], ry(r) + rh[r]], [cx(c), ry(r) + rh[r]]]); }
  if (f.solid === "triprism") { const w = f.tri, L = f.len, x = [0, w[0], w[0] + w[1]], out = [0, 1, 2].map(i => [[x[i], 0], [x[i] + w[i], 0], [x[i] + w[i], L], [x[i], L]]);
    const tri = (i, dn) => { const b = w[i], l = w[(i + 2) % 3], r = w[(i + 1) % 3], u = (b * b + l * l - r * r) / (2 * b), v = Math.sqrt(l * l - u * u); return dn ? [[x[i], L], [x[i] + b, L], [x[i] + u, L + v]] : [[x[i], 0], [x[i] + u, -v], [x[i] + b, 0]]; };
    return [...out, tri(f.at[0], false), tri(f.at[1], true)]; }
  if (f.solid === "pyramid") { const a = f.a, s = f.s; return [[[0, 0], [a, 0], [a, a], [0, a]], [[0, 0], [a / 2, -s], [a, 0]], [[a, 0], [a + s, a / 2], [a, a]], [[a, a], [a / 2, a + s], [0, a]], [[0, a], [-s, a / 2], [0, 0]]]; }
  return [];
}
function sharedFolds(faces) { const out = [], key = p => p.map(v => v.toFixed(3)).join(","); faces.forEach((A, i) => A.forEach((p, k) => { const q = A[(k + 1) % A.length];
  faces.forEach((B, j) => { if (j <= i) return; B.forEach((r, m) => { const s = B[(m + 1) % B.length]; if ((key(p) === key(s) && key(q) === key(r)) || (key(p) === key(r) && key(q) === key(s))) out.push({ a: p, b: q, f: [i, j] }); }); }); })); return out; }

// ---- drawn rules (on the SVG the app draws)
let TW = null;
// the estimated ink box of a label, as the engine works it out (figCanvas ink)
function inkBox(t) {
  const fs = +(((t.style || "").match(/font-size:([\d.]+)px/) || [])[1] || 18), w = TW(t.s, fs) * (/\bfp\b/.test(t.class) ? 1.06 : 1), x = +t.x, y = +t.y, an = t["text-anchor"] || "middle", bl = t["dominant-baseline"] || "central";
  const x0 = an === "start" ? x : an === "end" ? x - w : x - w / 2, y0 = bl === "hanging" ? y : bl === "auto" ? y - 0.76 * fs : y - 0.4 * fs;
  return [x0, y0, x0 + w, y0 + 0.8 * fs + (/[(),gjpqy]/.test(t.s) ? 0.22 * fs : 0)];
}
const boxGap = (p, q) => Math.hypot(Math.max(0, p[0] - q[2], q[0] - p[2]), Math.max(0, p[1] - q[3], q[1] - p[3]));
const segDist = (c, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy, t = L ? Math.max(0, Math.min(1, ((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / L)) : 0; return dist(c, [a[0] + t * dx, a[1] + t * dy]); };
// owner's review of PR #27: side labels apart, each nearer its own side; labels facing each other across a gap not on one line
function sideLabelProblems(T, ps) {
  const P = [], n = ps.length, own = T.filter(t => t["data-own"]).map(t => { const o = nums(t["data-own"]); return { s: t.s, a: [o[0], o[1]], b: [o[2], o[3]], bx: inkBox(t), ptr: t["data-ptr"] != null }; });
  for (let i = 0; i < own.length; i++) for (let j = i + 1; j < own.length; j++) { const g = boxGap(own[i].bx, own[j].bx); if (g < 8) P.push(`side labels "${own[i].s}" and "${own[j].s}" are ${g.toFixed(1)} apart (at least 8)`); }
  const sideOf = l => ps.findIndex((p, i) => (dist(p, l.a) < 0.2 && dist(ps[(i + 1) % n], l.b) < 0.2) || (dist(p, l.b) < 0.2 && dist(ps[(i + 1) % n], l.a) < 0.2));
  own.forEach(l => { const k = sideOf(l); if (k < 0 || l.ptr) return; const c = [(l.bx[0] + l.bx[2]) / 2, (l.bx[1] + l.bx[3]) / 2], dO = segDist(c, l.a, l.b);
    const other = ps.map((p, i) => i).filter(i => i !== k).map(i => segDist(c, ps[i], ps[(i + 1) % n])).filter(d => d <= dO);
    if (other.length) P.push(`side label "${l.s}" is ${dO.toFixed(1)} from its own side but ${Math.min(...other).toFixed(1)} from another side`); });
  // facing: own sides parallel and apart, overlapping along their length, and both labels between the two side lines
  for (let i = 0; i < own.length; i++) for (let j = i + 1; j < own.length; j++) { const A = own[i], B = own[j]; if (A.ptr || B.ptr) continue;
    const d = [(A.b[0] - A.a[0]) / dist(A.a, A.b), (A.b[1] - A.a[1]) / dist(A.a, A.b)], nn = [-d[1], d[0]], pr = (p, v) => p[0] * v[0] + p[1] * v[1];
    if (dirDiff(angSvg(A.a, A.b), angSvg(B.a, B.b)) > 0.5) continue;
    const sa = pr(A.a, nn), sb = pr(B.a, nn); if (Math.abs(sa - sb) < 1) continue;
    const ua = [pr(A.a, d), pr(A.b, d)].sort((x, y) => x - y), ub = [pr(B.a, d), pr(B.b, d)].sort((x, y) => x - y); if (Math.min(ua[1], ub[1]) - Math.max(ua[0], ub[0]) <= 1) continue;
    const lo = Math.min(sa, sb), hi = Math.max(sa, sb), mid = bx => pr([(bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2], nn); if (![A, B].every(l => mid(l.bx) > lo && mid(l.bx) < hi)) continue;
    const cs = bx => [[bx[0], bx[1]], [bx[2], bx[1]], [bx[0], bx[3]], [bx[2], bx[3]]].map(c => pr(c, d)), x = cs(A.bx), y = cs(B.bx), g = Math.max(0, Math.min(...y) - Math.max(...x), Math.min(...x) - Math.max(...y));
    if (g < 8) P.push(`side labels "${A.s}" and "${B.s}" face each other across a gap on one line (${g.toFixed(1)} apart along the sides, at least 8)`); }
  return P;
}
// owner's review of PR #27: the arrow heads of one parallel group all point the same way (within 1°)
function arrowProblems(PA, group) {
  const P = [], g = {};
  PA.filter(p => p["data-par"] != null).forEach(p => { const m = nums(p.d), w1 = [m[0], m[1]], tip = [m[2], m[3]], w2 = [m[4], m[5]], k = group(p["data-par"]); if (k == null) return; (g[k] = g[k] || []).push([p["data-par"], angSvg([(w1[0] + w2[0]) / 2, (w1[1] + w2[1]) / 2], tip)]); });
  Object.values(g).forEach(hs => hs.forEach(([s, a]) => { const dd = Math.abs(a - hs[0][1]) % 360; if (Math.min(dd, 360 - dd) > 1) P.push(`parallel arrows of one group point different ways (${hs[0][0]} at ${hs[0][1].toFixed(1)}°, ${s} at ${a.toFixed(1)}°)`); }));
  return P;
}
function drawnProblems(f, html) {
  const P = [], svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  if (!svg) return ["no SVG drawn"];
  const [vx, vy, vw, vh] = attrs(svg.match(/<svg\b([^>]*)>/)[1]).viewBox.split(" ").map(Number);
  if (!/role="img"/.test(svg) || !/aria-label="[^"]{20,}"/.test(svg) || !/<title>[^<]{20,}<\/title>/.test(svg)) P.push("no alt text (aria-label and title)");
  if (vw > 312) P.push(`figure ${vw.toFixed(0)} units wide (more than 312)`);
  const T = texts(svg), L = els(svg, "line"), C = els(svg, "circle"), PG = els(svg, "polygon"), PA = els(svg, "path");
  T.forEach(t => { const z = +(((t.style || "").match(/font-size:([\d.]+)px/) || [])[1] || 18); if (z < 14) P.push(`text "${t.s}" is ${z} units (under 14)`); });
  const inV = (x, y) => x >= vx - 0.1 && x <= vx + vw + 0.1 && y >= vy - 0.1 && y <= vy + vh + 0.1;
  for (const e of [...L, ...C, ...T]) for (const [x, y] of [[e.x1, e.y1], [e.x2, e.y2], [e.cx, e.cy], [e.x, e.y]]) if (x != null && !inV(+x, +y)) P.push(`a mark at (${x}, ${y}) is outside the viewBox`);
  for (const e of [...PG, ...els(svg, "polyline")]) for (const [x, y] of pairs(e.points)) if (!inV(x, y)) P.push("an outline is outside the viewBox");
  const role = r => T.filter(t => t["data-role"] === r), arcs = PA.filter(p => p["data-arc"] != null), arcOf = k => arcs.find(p => p["data-arc"] === k), labOf = k => role("ang-" + k)[0];
  const checkArc = (k, lab, what) => {  // a numbered angle drawn within 0.5° of its label; an unknown drawn with its own letter, never a value
    const a = arcOf(k); if (!a) { P.push(`${what}: no arc for ${lab}`); return; } const d = degOf(lab), t = labOf(k);
    if (d != null && Math.abs(arcDeg(a) - d) > 0.5) P.push(`${what}: the angle labelled ${lab} is drawn ${arcDeg(a).toFixed(1)}°`);
    if (!t || t.s !== String(lab)) P.push(`${what}: the label ${lab} is not drawn at its own angle`);
  };
  if (f.t === "numberline") {
    const tk = L.filter(l => l["data-tv"] != null).map(l => [+l["data-tv"], +l.x1]).sort((a, b) => a[0] - b[0]), fr0 = num(f.from), st = num(f.step), n = Math.round((num(f.to) - fr0) / st);
    if (tk.length !== n + 1) P.push(`number line: ${tk.length} ticks, not ${n + 1}`);
    const sp = (tk[tk.length - 1][1] - tk[0][1]) / n, X = v => tk[0][1] + (num(v) - fr0) / st * sp;
    tk.forEach(([v, x], k) => { if (!near(x, tk[0][1] + k * sp)) P.push(`number line: the tick for ${v} is off its spacing (at ${x}, not ${(tk[0][1] + k * sp).toFixed(1)})`); if (!near(v, fr0 + k * st, 1e-6)) P.push(`number line: the tick ${k + 1} is ${v}, not ${fr0 + k * st}`); });
    (f.pts || []).forEach((p, i) => { const c = C.find(c => f.ray && !i ? near(+c.cy, -14) : +c["data-npt"] === i); if (!c || !near(+c.cx, X(p.v)) || !near(+c.cy, f.ray && !i ? -14 : 0)) P.push(`number line: the point at ${p.v} is not exactly at its value`); });
    (f.arrows || []).forEach((a, i) => { const l = L.find(l => +l["data-arr"] === i); if (!l || !near(+l.x2, X(a.v)) || !near(+l.x1, X(a.v)) || +l.y2 < -4) P.push(`number line: the arrow at ${a.v} does not end at its value`); });
    (f.jumps || []).forEach((j, i) => { const p = PA.find(p => +p["data-jump"] === i), m = p ? nums(p.d) : []; if (!p || !near(m[0], X(j.from)) || !near(m[m.length - 2], X(j.to))) P.push(`number line: the jump from ${j.from} to ${j.to} does not start and end at its values`); });
    const tn = T.filter(t => /\bftk\b/.test(t.class)).map(t => { const w = TW(t.s, 15); return [+t.x - w / 2, +t.x + w / 2, t.s]; }).sort((a, b) => a[0] - b[0]);
    for (let i = 1; i < tn.length; i++) if (tn[i][0] - tn[i - 1][1] < 4) P.push(`number line: tick numbers ${tn[i - 1][2]} and ${tn[i][2]} are ${(tn[i][0] - tn[i - 1][1]).toFixed(1)} apart (at least 4)`);
  }
  if (f.t === "clock") {
    const hand = k => L.find(l => l["data-hand"] === k), ang = l => { const [a, b] = lineEnds(l); return (Math.atan2(b[0] - a[0], -(b[1] - a[1])) * D + 360) % 360; }, m = f.m || 0;
    for (const [k, want, nm] of [["h", (30 * (f.h % 12) + 0.5 * m) % 360, "hour"], ["m", 6 * m % 360, "minute"]]) { const l = hand(k); if (!l) { P.push(`clock: no ${nm} hand`); continue; }
      const d = Math.abs(ang(l) - want) % 360; if (Math.min(d, 360 - d) > 0.5) P.push(`clock: the ${nm} hand is at ${ang(l).toFixed(1)}°, not ${want.toFixed(1)}°`); }
    if (hand("h") && hand("m") && dist(...lineEnds(hand("h"))) >= dist(...lineEnds(hand("m")))) P.push("clock: the hour hand is not shorter than the minute hand");
    for (let k = 1; k <= 12; k++) { const t = role("n" + k)[0]; if (!t || t.s !== String(k) || Math.min(Math.abs((Math.atan2(+t.x, -+t.y) * D + 360) % 360 - (30 * k) % 360), 360 - Math.abs((Math.atan2(+t.x, -+t.y) * D + 360) % 360 - (30 * k) % 360)) > 0.5) P.push(`clock: the number ${k} is not in its place`); }
    if (L.filter(l => l["data-min"] != null).length !== 60) P.push("clock: not 60 minute marks");
  }
  if (f.t === "fraction") (f.models || [f]).forEach((m, mi) => {
    const parts = [...PG, ...PA].filter(e => (e["data-part"] || "").startsWith(mi + "-")), n = m.model === "grid" ? m.rows * m.cols : m.parts;
    if (parts.length !== n) P.push(`fraction: model ${mi + 1} is drawn in ${parts.length} parts, not ${n}`);
    const size = e => { if (e.points) return area(pairs(e.points)); const q = nums(e.d); if (n === 1) return 1; const c = nums(e["data-c"]); return (angSvg(c, [q[2], q[3]]) - angSvg(c, [q[q.length - 2], q[q.length - 1]]) + 360) % 360; };
    const s = parts.map(size), mean = s.reduce((a, b) => a + b, 0) / (s.length || 1); if (s.some(v => Math.abs(v / mean - 1) > 0.005)) P.push(`fraction: model ${mi + 1} has parts that are not equal (${Math.min(...s).toFixed(2)} to ${Math.max(...s).toFixed(2)})`);
    const want = (m.which || []).length || m.shade || 0, got = parts.filter(e => e["data-on"] === "1").length; if (got !== want) P.push(`fraction: model ${mi + 1} has ${got} parts shaded, not ${want}`);
  });
  if (f.t === "circle") {
    const R = +(PA.find(p => p["data-circle"]) || {})["data-circle"], on = p => near(Math.hypot(p[0], p[1]), R, 0.15), Lc = x => x == null ? [] : Array.isArray(x) ? x : [x];
    if (!R) P.push("circle: no circle drawn");
    L.filter(l => l["data-radius"] != null).forEach(l => { const [a, b] = lineEnds(l); if (!near(a[0], 0) || !near(a[1], 0) || !on(b)) P.push("circle: a radius is not from the centre to the circle"); });
    L.filter(l => l["data-diam"] != null).forEach(l => { const [a, b] = lineEnds(l); if (!on(a) || !on(b) || !near((a[0] + b[0]) / 2, 0) || !near((a[1] + b[1]) / 2, 0)) P.push("circle: a diameter is not through the centre"); });
    const chords = L.filter(l => l["data-chord"] != null); chords.forEach(l => { const [a, b] = lineEnds(l); if (!on(a) || !on(b)) P.push("circle: a chord does not end on the circle"); });
    Lc(f.sector).forEach((s, i) => { if (s.l) checkArc("s" + i, s.l, "circle"); });
    const r = Lc(f.radius).map(x => lenOf(x.l)).find(v => v != null);
    if (r != null) Lc(f.chord).forEach((c, i) => { const v = lenOf(c.l), l = chords[i]; if (v != null && l && Math.abs(dist(...lineEnds(l)) / R / (v / r) - 1) > 0.005) P.push(`circle: the chord ${c.l} is drawn ${(dist(...lineEnds(l)) / R * r).toFixed(2)} long (to scale with the radius ${r})`); });
  }
  if (f.t === "polygon" || f.t === "rectilinear") {
    const pg = PG.find(p => p["data-poly"] || p["data-rl"]), ps = pg ? pairs(pg.points) : [], dpts = f.t === "polygon" ? polyPts(f) : f.pts, n = dpts.length, what = f.t;
    if (ps.length !== n) P.push(`${what}: ${ps.length} vertices drawn, not ${n}`);
    else {
      const k = dist(ps[0], ps[1]) / dist(dpts[0], dpts[1]);
      for (let i = 0; i < n; i++) { const dl = dist(ps[i], ps[(i + 1) % n]), wl = k * dist(dpts[i], dpts[(i + 1) % n]); if (Math.abs(dl / wl - 1) > 0.005 && Math.abs(dl - wl) > 0.15) P.push(`${what}: side ${i + 1} is not drawn to scale`);
        const flip = ps.map(p => [p[0], -p[1]]); if (Math.abs(interior(flip, i) - interior(dpts, i)) > 0.5) P.push(`${what}: the angle at vertex ${i + 1} is drawn ${interior(flip, i).toFixed(1)}°, not ${interior(dpts, i).toFixed(1)}°`);
        if (what === "rectilinear" && Math.abs(interior(flip, i) - 90) > 0.5 && Math.abs(interior(flip, i) - 270) > 0.5) P.push(`rectilinear: the corner at vertex ${i + 1} is drawn ${interior(flip, i).toFixed(1)}°`); }
      // numbered side labels to scale with the drawing: label ÷ drawn length the same for every numbered side
      const own = T.filter(t => t["data-own"]).map(t => { const o = nums(t["data-own"]); return [t.s, [o[0], o[1]], [o[2], o[3]]]; }), sideOf = (a, b) => ps.findIndex((p, i) => (dist(p, a) < 0.2 && dist(ps[(i + 1) % n], b) < 0.2) || (dist(p, b) < 0.2 && dist(ps[(i + 1) % n], a) < 0.2));
      const sc = own.filter(([s]) => lenCm(s) != null).map(([s, a, b]) => lenCm(s) / dist(a, b)); if (sc.some(v => Math.abs(v / sc[0] - 1) > 0.005)) P.push(`${what}: the numbered side labels are not to scale with the drawing`);
      // diagonals (Phase 2c, s4 kites): each joins its own two vertices; a numbered one is in the scale check above
      (f.diags || []).forEach(([i, j]) => { const l = L.find(l => l["data-diag"] === `${i}-${j}`), e = l ? lineEnds(l) : null;
        if (!e || !((dist(e[0], ps[i]) < 0.2 && dist(e[1], ps[j]) < 0.2) || (dist(e[0], ps[j]) < 0.2 && dist(e[1], ps[i]) < 0.2))) P.push(`polygon: the diagonal ${i + 1}–${j + 1} does not join its two vertices`); });
      (f.sides || []).forEach((s, i) => { if (s && !own.some(([t, a, b]) => t === String(s) && sideOf(a, b) === i)) P.push(`${what}: the label ${s} is not beside side ${i + 1}`); });
      sideLabelProblems(T, ps).forEach(m => P.push(`${what}: ${m}`));
      if (what === "polygon") {
        const flip = ps.map(p => [p[0], -p[1]]), sides = i => [ps[i], ps[(i + 1) % n]], ln = i => dist(...sides(i)), dr = i => angSvg(...sides(i));
        const grp = (attr, ok, word) => { const g = {}; [...L, ...PA].filter(e => e[attr] != null).forEach(e => { g[e[attr]] = (g[e[attr]] || 0) + 1; }); const by = {}; Object.entries(g).forEach(([s, c]) => { const ct = attr === "data-tick" ? c : c; (by[ct] = by[ct] || []).push(+s.slice(1)); });
          Object.values(by).forEach(is => is.forEach(i => { if (!ok(is[0], i)) P.push(`polygon: ${word} on sides ${is[0] + 1} and ${i + 1}, which are not ${word === "equal-side ticks" ? "equal" : "parallel"}`); })); };
        grp("data-tick", (i, j) => Math.abs(ln(i) / ln(j) - 1) <= 0.005, "equal-side ticks"); grp("data-par", (i, j) => dirDiff(dr(i), dr(j)) <= 0.5, "parallel arrows");
        arrowProblems(PA, k => (f.par || [])[+k.slice(1)] || null).forEach(m => P.push("polygon: " + m));
        (f.angles || []).forEach((s, i) => { if (s != null && s !== "" && !(f.right || []).includes(i)) checkArc("v" + i, s, "polygon"); });
        if (f.ext) { checkArc("x" + f.ext.at, f.ext.l, "polygon"); const e = L.find(l => l["data-ext"] != null); if (!e) P.push("polygon: no extended side");
          else { const v = ps[f.ext.at], pv = ps[(f.ext.at + n - 1) % n], [a, b] = lineEnds(e); if (dist(a, v) > 0.2 || dirDiff(angSvg(pv, v), angSvg(a, b)) > 0.5) P.push("polygon: the extension is not the side carried on past its vertex"); } }
        (f.right || []).forEach(i => { if (!els(svg, "polyline").some(p => p["data-right"] === "v" + i)) P.push(`polygon: no right-angle mark at vertex ${i + 1}`); if (Math.abs(interior(flip, i) - 90) > 0.5) P.push(`polygon: a right-angle mark on a ${interior(flip, i).toFixed(1)}° angle`); });
        const A = (f.angles || []).map(degOf); if (A.length === n && A.every(d => d != null) && Math.abs([...Array(n).keys()].reduce((s, i) => s + interior(flip, i), 0) - (n - 2) * 180) > 0.5) P.push("polygon: the drawn angles do not add to (n − 2) × 180");
      }
      if (what === "rectilinear" && f.split) { const s = L.find(l => l["data-split"]); if (!s || !/fd/.test(s.class)) P.push("rectilinear: the split line is not drawn dashed"); }
    }
  }
  if (f.t === "parallel") {
    const pl = L.filter(l => l["data-pl"] != null).map(lineEnds);
    if (pl.length !== 2 || dirDiff(angSvg(...pl[0]), angSvg(...pl[1])) > 0.5) P.push(`parallel: the two lines are not parallel (${pl.length === 2 ? dirDiff(angSvg(...pl[0]), angSvg(...pl[1])).toFixed(1) + "° apart" : pl.length + " lines"})`);
    if (PA.filter(p => (p["data-par"] || "").startsWith("l")).length < 2) P.push("parallel: the lines have no arrow marks");
    arrowProblems(PA, k => k[0] === "l" ? "l" : null).forEach(m => P.push("parallel: " + m));
    for (const [k, v] of Object.entries(f.angles || {})) checkArc(k, v, "parallel");
  }
  if (f.t === "angpoint") {
    const rays = L.filter(l => l["data-ray"] != null).sort((a, b) => +a["data-ray"] - +b["data-ray"]).map(l => angSvg(...lineEnds(l)));
    f.rays.forEach((a, i) => { const d = Math.abs(rays[i] - a) % 360; if (Math.min(d, 360 - d) > 0.5) P.push(`angpoint: ray ${i + 1} is drawn at ${rays[i].toFixed(1)}°, not ${a}°`); });
    (f.labels || []).forEach((s, i) => { if (s != null && s !== "" && !(f.right || []).includes(i)) checkArc("g" + i, s, "angpoint"); });
    (f.lines || []).forEach(([i, j]) => { const d = ((rays[j] - rays[i]) % 360 + 360) % 360; if (Math.abs(d - 180) > 0.5) P.push(`angpoint: rays ${i + 1} and ${j + 1} are not drawn as one straight line`); });
    if ((f.lines || []).length >= 2) { const n = rays.length, gap = i => ((rays[(i + 1) % n] - rays[i]) % 360 + 360) % 360; for (let i = 0; i < n; i++) if (n === 4 && Math.abs(gap(i) - gap((i + 2) % 4)) > 0.5) P.push(`angpoint: vertically opposite angles drawn ${gap(i).toFixed(1)}° and ${gap((i + 2) % 4).toFixed(1)}°`); }
  }
  if (f.t === "cubes") {
    const H = f.h, NR = H.length, occ = (r, c, z) => r >= 0 && c >= 0 && r < NR && z >= 0 && z < ((H[r] || [])[c] || 0), faces = PG.filter(p => p["data-face"]).map(p => { const a = p["data-face"].split(","); return { r: +a[0], c: +a[1], z: +a[2], k: a[3], ps: pairs(p.points) }; });
    const t0 = faces.find(x => x.k === "top"); if (!t0) return P.concat(["cubes: no top face drawn"]);
    const cx = t0.ps[1][0] - t0.ps[0][0], s = (t0.ps[1][1] - t0.ps[0][1]) * 2, pj0 = [t0.ps[0][0] - (t0.c - t0.r) * cx, t0.ps[0][1] - ((t0.c + t0.r) * s / 2 - (t0.z + 1) * s)], pj = (r, c, z) => [pj0[0] + (c - r) * cx, pj0[1] + (c + r) * s / 2 - z * s];
    const want = { top: (r, c, z) => [pj(r, c, z + 1), pj(r, c + 1, z + 1), pj(r + 1, c + 1, z + 1), pj(r + 1, c, z + 1)], front: (r, c, z) => [pj(r + 1, c, z), pj(r + 1, c + 1, z), pj(r + 1, c + 1, z + 1), pj(r + 1, c, z + 1)], right: (r, c, z) => [pj(r, c + 1, z), pj(r + 1, c + 1, z), pj(r + 1, c + 1, z + 1), pj(r, c + 1, z + 1)] };
    const blocked = { top: (r, c, z) => occ(r, c, z + 1), front: (r, c, z) => occ(r + 1, c, z), right: (r, c, z) => occ(r, c + 1, z) };
    faces.forEach(x => { if (!occ(x.r, x.c, x.z)) P.push(`cubes: a face of a cube at row ${x.r + 1}, column ${x.c + 1}, level ${x.z + 1} that is not in the stack`);
      else if (!x.ps.every((p, i) => dist(p, want[x.k](x.r, x.c, x.z)[i]) < 0.2)) P.push(`cubes: the cube at row ${x.r + 1}, column ${x.c + 1}, level ${x.z + 1} is not drawn in its place (floating or sunk)`);
      if (blocked[x.k](x.r, x.c, x.z)) P.push(`cubes: a ${x.k} face drawn where another cube covers it`); });
    let hidden = 0;
    for (let r = 0; r < NR; r++) for (let c = 0; c < H[r].length; c++) for (let z = 0; z < H[r][c]; z++) { let vis = 0;
      for (const k of ["top", "front", "right"]) if (!blocked[k](r, c, z)) { vis++; if (!faces.some(x => x.r === r && x.c === c && x.z === z && x.k === k)) P.push(`cubes: the ${k} face of the cube at row ${r + 1}, column ${c + 1}, level ${z + 1} is not drawn`); }
      if (!vis) hidden++; }
    CUBE_HIDDEN.push(hidden);
  }
  if (f.t === "net") {
    const faces = PG.filter(p => p["data-nface"] != null).sort((a, b) => +a["data-nface"] - +b["data-nface"]).map(p => pairs(p.points));
    const fl = L.filter(l => l["data-fold"] != null).map(l => ({ a: lineEnds(l)[0], b: lineEnds(l)[1], f: l["data-fold"].split("-").map(Number), dash: /fd/.test(l.class) })), cut = L.filter(l => l["data-cut"]).map(lineEnds);
    const sh = sharedFolds(faces.map(ps => ps.map(p => [+p[0].toFixed(1), +p[1].toFixed(1)])));
    const same = (e, a, b) => (dist(e.a, a) < 0.2 && dist(e.b, b) < 0.2) || (dist(e.a, b) < 0.2 && dist(e.b, a) < 0.2);
    fl.forEach(e => { if (!e.dash) P.push("net: a fold line is not dashed"); if (!sh.some(s => same(e, s.a, s.b) && s.f.join() === [...e.f].sort((x, y) => x - y).join())) P.push(`net: a fold line between faces ${e.f.map(x => x + 1).join(" and ")} is not on an edge they share`); });
    sh.forEach(s => { if (!fl.some(e => same(e, s.a, s.b))) P.push(`net: the edge shared by faces ${s.f[0] + 1} and ${s.f[1] + 1} has no fold line`); if (cut.some(([a, b]) => same({ a, b }, s.a, s.b))) P.push("net: a shared edge is drawn as a cut"); });
    const want = { cube: 6, cuboid: 6, triprism: 5, pyramid: 5 }[f.solid]; if (faces.length !== want) P.push(`net: ${faces.length} faces, not ${want}`);
    const r = fold(f, faces, fl); if (!r.ok) P.push(`net: does not fold into a closed ${f.solid}: ${r.why}`); else NETS_FOLDED.push(f.solid);
  }
  return P;
}
// the answer never printed (tick numbers aside), and never in the alt text, unless it is a value given in the data
function dataNums(f) { const out = new Set(); const walk = (x, k) => { if (["t", "need", "solid", "model", "fmt"].includes(k)) return; if (Array.isArray(x)) x.forEach(v => walk(v)); else if (x && typeof x === "object") Object.entries(x).forEach(([kk, v]) => walk(v, kk)); else if (x != null && fparse(String(x))) out.add(fstr(fparse(String(x)))); }; walk(f); return out; }
const answers = q => [q.mc ? q.mc["ABCDE".indexOf(q.a)] : q.a, ...(q.alts || [])].map(s => String(s).replace(/−/g, "-").replace(/\s+/g, " ").trim());
// a net's face letters are names, like a grid point's letter: a "which face" answer is one of them (Phase 3b-3, s3 unit 19)
const faceNames = f => f.t === "net" ? (f.cells || []).map(c => c[2]).filter(Boolean) : [];
const answersOf = q => answers(q).filter(a => !faceNames(q.fig).includes(a));
function answerPrinted(q, html) {  // a label equal to the answer once its degree sign or unit is taken off; tick numbers and a clock's numbers are the scale
  const ans = answersOf(q); return texts(html).filter(t => !/\bftk\b/.test(t.class || "") && !/^n\d+$/.test(t["data-role"] || "")).map(t => t.s.replace(/−/g, "-").trim().replace(/°$/, "").replace(/\s*(mm|cm|m|km)$/, "")).filter(s => ans.some(a => s === a || s.split(/[\s=:(),]+/).includes(a))).map(s => `"${s}"`); }
function answerInAlt(q, alt) {
  const ok = dataNums(q.fig), A = String(alt).replace(/−/g, "-"), out = [];
  for (const a of answersOf(q)) {
    const re = new RegExp(`(^|[^\\w./])${a.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![\\w/]|\\.\\d)`);
    if (re.test(A) && !(fparse(a) && ok.has(fstr(fparse(a))))) out.push(`"${a}"`);
  }
  if (q.fig.t === "clock" && /\b\d{1,2}[:.]\d{2}\b|o'clock|half past|quarter (past|to)|minutes? (past|to)\b/i.test(A)) out.push("a time written as a time");
  return out;
}
// the fixture answers, worked out from each figure's data
const sum = a => a.reduce((s, v) => s + v, 0), rd = (v, d = 9) => +v.toFixed(d), tm = f => `${f.h}:${String(f.m).padStart(2, "0")}`;
const FIXTURE_ANSWERS = [
  f => String(Math.abs(num(f.pts[1].v) - num(f.pts[0].v))),
  f => String(rd(num(f.from) + Math.round((f.ask[0] - num(f.from)) / num(f.step)) * num(f.step))),
  f => { let x = fparse(f.pts[0].v); f.jumps.forEach(j => { x = fadd(x, fparse(j.l)); }); return mixed(x); },
  tm, tm,
  f => String(60 - f.m),
  f => fstr(fr(f.shade, f.parts)),
  f => String(f.shade / (f.rows * f.cols)),
  f => { const [A, B] = f.models; return fstr(fsub(fr(B.shade, B.parts), fr(A.shade, A.parts))); },
  f => String(2 * lenOf(f.radius.l)),
  f => { const c = fr(lenOf(f.radius.l) * Math.round((f.arc.to - f.arc.from) * 1000), 180000); return (c[1] === 1 ? c[0] : fstr(c)) + "π"; },
  f => { const L = f.pts.map((p, i) => dist(p, f.pts[(i + 1) % f.pts.length])), lab = {}; f.sides.forEach((s, i) => { if (s) lab[f.ticks[i]] = lenOf(s); }); return String(rd(sum(f.ticks.map(t => lab[t])), 6)); },
  f => String(180 - (f.regular - 2) * 180 / f.regular),
  f => { const s = f.sides.map(lenOf); return String((s[0] + s[2]) / 2 * s[3]); },
  f => String(180 - degOf(f.angles[0])),
  f => String(180 - degOf(f.angles["P.tr"])),
  f => { const t = 180 - degOf(f.angles["P.tl"]); return String(t + t + (180 - t)); },
  f => String(360 - degOf(f.labels[0]) - degOf(f.labels[1])),
  f => String((180 - degOf(f.labels[0])) + degOf(f.labels[0])),
  f => String(180 - 90 - degOf(f.labels[1])),
  f => { const s = f.sides.map(lenOf); return String(s[0] - s[4]); },
  f => { const s = f.sides.map(lenOf); return String(s[5] * s[4] + (s[0] - s[4]) * s[1]); },
  f => { const s = f.sides.map(lenOf), q = s[3] + s[7] - s[1]; return String(sum(s.map(v => v == null ? q : v))); },
  f => String(sum(f.h.flat())), f => String(sum(f.h.flat())), f => String(sum(f.h.flat())),
  f => { const F = netFaces(f), r = fold(f, F, sharedFolds(F)), i = f.cells.findIndex(c => c[2] === "?"), C0 = [0, 1, 2].map(k => sum(r.c3.map(c => c[k])) / 6);
    const j = r.c3.findIndex((c, k) => k !== i && [0, 1, 2].every(m => Math.abs(c[m] - C0[m] + (r.c3[i][m] - C0[m])) < 1e-6)); return String(7 - +f.cells[j][2]); },
  f => String(sum(netFaces(f).map(area))), f => String(rd(sum(netFaces(f).map(area)), 6)), f => String(rd(sum(netFaces(f).map(area)), 6)),
];

function allFigures(A, fixture) {  // [where, question or null, fig]
  const out = [], add = (where, q, f) => { if (f && TYPES.includes(f.t)) out.push([where, q, f]); };
  A.CHAPTERS.forEach(ch => { ch.questionPool.forEach(q => add(`Year 9 ${q.id || ch.num}`, q, q.fig)); (ch.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`Year 9 card ${c.title}`, null, f))); });
  (A.ASSESSMENT || []).forEach(q => add(`bank ${q.id}`, q, q.fig));
  content("content/s4.js").forEach(u => { u.questionPool.forEach(q => add(`s4 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s4 card ${c.title}`, null, f))); });
  content("content/s2.js").forEach(u => { u.questionPool.forEach(q => add(`s2 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s2 card ${c.title}`, null, f))); });  // Stage 2 (Phase 3a-2)
  content("content/s3.js").forEach(u => { u.questionPool.forEach(q => add(`s3 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s3 card ${c.title}`, null, f))); });  // Stage 3 (Phase 3b-1)
  content("content/oc.js").forEach(u => u.questionPool.forEach(q => add(`oc ${q.topic}`, q, q.fig)));  // the OC bank (Phase 4b-1): used only by the mock test
  fixture.forEach((q, i) => add(`fixture ${i + 1}`, q, q.fig));
  return out;
}
let CUBE_HIDDEN = [], NETS_FOLDED = [];
function run(A, fixture) {  // name -> true or a list of problems
  const r = {}; TW = A.figTW; CUBE_HIDDEN = []; NETS_FOLDED = [];
  for (const [where, q, f] of allFigures(A, fixture)) {
    let html = ""; try { html = A.renderFig(f); } catch (e) { html = ""; }
    let dp, dr; try { dp = dataProblems(f); } catch (e) { dp = ["the data could not be read: " + e.message]; } try { dr = html ? drawnProblems(f, html) : ["nothing drawn"]; } catch (e) { dr = ["the drawing could not be read: " + e.message]; }
    r[`${where} (${f.t}): data rules`] = dp.length ? dp : true;
    r[`${where} (${f.t}): drawn rules`] = dr.length ? dr : true;
    if (q) { const pr = answerPrinted(q, html); r[`${where} (${f.t}): the answer is not printed in the figure`] = pr.length ? ["printed: " + pr.join(", ")] : true; }
    let alt = ""; try { alt = A.figAlt(f); } catch (e) {} r[`${where} (${f.t}): alt text in the gallery`] = alt && alt.length > 20 ? true : ["no alt text"];
    if (q) { const pa = answerInAlt(q, alt); r[`${where} (${f.t}): the answer is not in the alt text`] = pa.length ? ["in the alt text: " + pa.join(", ")] : true; }
  }
  return r;
}
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const A0 = load(CODE), base = run(A0, FIXTURE), hidden0 = [...CUBE_HIDDEN], nets0 = [...NETS_FOLDED];
for (const [n, v] of Object.entries(base)) ok(v === true, n + (v === true ? "" : " — " + v.join("; ")));
const byType = TYPES.map(t => [t, FIXTURE.filter(q => q.fig && q.fig.t === t).length]);
ok(byType.every(([, n]) => n >= 2), `fixture: at least 2 questions per type (${byType.map(([t, n]) => t + " " + n).join(", ")})`);
ok(FIXTURE.length === FIXTURE_ANSWERS.length, `fixture: an answer check for each of the ${FIXTURE.length} questions`);
FIXTURE.forEach((q, i) => { let got = "?"; try { got = FIXTURE_ANSWERS[i](q.fig); } catch (e) { got = "error: " + e.message; }
  ok(got === (q.mc ? q.mc["ABCDE".indexOf(q.a)] : q.a), `fixture ${i + 1} (${q.fig.t}): the answer ${q.a} is worked out again from the figure's data (${got})`); });
const has = t => FIXTURE.some(q => t(q.fig));
[["a clock with the hour hand clearly between two numbers (8:35)", f => f.t === "clock" && f.h === 8 && f.m === 35],
 ["a fraction model for hundredths (10 by 10)", f => f.t === "fraction" && (f.models || [f]).some(m => m.model === "grid" && m.rows * m.cols === 100)],
 ["a kite", f => f.t === "polygon" && f.pts && f.pts.length === 4 && f.ticks && f.ticks.join() === "1,2,2,1"],
 ["a regular hexagon", f => f.t === "polygon" && f.regular === 6], ["an exterior angle", f => f.t === "polygon" && f.ext],
 ["a 3-row cube stack with a hidden cube", f => f.t === "cubes" && f.h.length === 3], ["a 4 by 4 cube stack 4 high", f => f.t === "cubes" && f.h.length === 4 && Math.max(...f.h.flat()) === 4],
 ["a cube net", f => f.t === "net" && f.solid === "cube"], ["a prism net", f => f.t === "net" && /cuboid|triprism/.test(f.solid)],
 ["a number line with fractions, jumps, a point and an arrow", f => f.t === "numberline" && f.fmt && f.jumps && f.pts && f.arrows],
 ["a circle with a radius, a chord, a sector, an arc and named points", f => f.t === "circle" && f.radius && f.chord && f.sector && f.arc && f.pts],
 ["parallel lines with angles at both crossings", f => f.t === "parallel" && Object.keys(f.angles).some(k => k[0] === "P") && Object.keys(f.angles).some(k => k[0] === "Q")],
 ["vertically opposite angles", f => f.t === "angpoint" && (f.lines || []).length === 2], ["a rectilinear shape with a split line", f => f.t === "rectilinear" && f.split],
 ["two fraction models side by side", f => f.t === "fraction" && (f.models || []).length === 2]].forEach(([n, t]) => ok(has(t), `fixture: includes ${n}`));
ok(hidden0.some(h => h >= 1), `cubes: the busiest stack hides a cube that the count still includes (hidden cubes per stack: ${hidden0.join(", ")})`);
ok(["cube", "cuboid", "triprism", "pyramid"].every(s => nets0.includes(s)), `nets: every net folds into its solid (${nets0.join(", ")})`);
const n2b = allFigures(A0, []).length; ok(true, `Year 9, Stage 4 and the bank: ${n2b} figure(s) of the new types, all checked above (this PR adds none)`);

// ---- deliberate faults: each must make a named check fail
const clone = x => JSON.parse(JSON.stringify(x)), fx = (i, ch) => { const F2 = clone(FIXTURE); ch(F2[i]); return F2; };
const FAULTS = [  // [name, code change or null, fixture change or null, the check that must fail]
  ["a number-line tick off its spacing", ["C.line(gp(k*sp,-6),gp(k*sp,6),'fax'", "C.line(gp(k*sp+(k===2?3:0),-6),gp(k*sp+(k===2?3:0),6),'fax'"], null, "fixture 1 (numberline): drawn rules"],
  ["a number-line point off its value", ["C.circle(gp(X(p.v),0),4.5", "C.circle(gp(X(p.v)+2,0),4.5"], null, "fixture 1 (numberline): drawn rules"],
  ["a jump ending off its value", ["${f2f1(x1)} -4`,'fa'", "${f2f1(x1+3)} -4`,'fa'"], null, "fixture 3 (numberline): drawn rules"],
  ["the clock's hour hand on the hour at 8:35", ["(30*(h%12)+0.5*m)%360", "(30*(h%12))%360"], null, "fixture 5 (clock): drawn rules"],
  ["the time written in the clock's alt text", ["`Analogue clock face with", "`Analogue clock face showing ${h}:${String(m).padStart(2,'0')}, with"], null, "fixture 5 (clock): the answer is not in the alt text"],
  ["unequal fraction parts", ["x0=lw+Wd*i/n,", "x0=lw+Wd*i/n+(i===1?4:0),"], null, "fixture 7 (fraction): drawn rules"],
  ["the wrong number of parts shaded", ["Array.from({length:+m.shade||0},(_,i)=>i)", "Array.from({length:(+m.shade||0)+1},(_,i)=>i)"], null, "fixture 7 (fraction): drawn rules"],
  ["an angle drawn 5° off its label (parallel lines at 70° for a 65° label)", null, fx(15, q => { q.fig.theta = 70; }), "fixture 16 (parallel): drawn rules"],
  ["a polygon angle drawn 5° off its label (60° at A of a parallelogram drawn at 65°)", null, fx(14, q => { const t = Math.tan(65 / D); q.fig.pts = [[0, 0], [6, 0], [6 + 3.4641 / t, 3.4641], [3.4641 / t, 3.4641]]; }), "fixture 15 (polygon): drawn rules"],
  ["lines that are not parallel", ["C.line(gp(0,G),gp(260,G),'fs'", "C.line(gp(0,G),gp(260,G+8),'fs'"], null, "fixture 16 (parallel): drawn rules"],
  ["an unknown angle drawn with its value", null, fx(15, q => { q.fig.angles["Q.tl"] = "115°"; q.a = "115"; }), "fixture 16 (parallel): the answer is not printed in the figure"],
  ["equal-side ticks on sides that are not equal (kite)", null, fx(11, q => { q.fig.ticks = [1, 1, 2, 2]; }), "fixture 12 (polygon): data rules"],
  ["parallel arrows on sides that are not parallel (trapezium)", null, fx(13, q => { q.fig.par = [1, 1, 0, 0]; }), "fixture 14 (polygon): data rules"],
  ["interior angles that do not add to (n − 2) × 180", null, fx(14, q => { q.fig.angles = ["60°", "120°", "60°", "130°"]; }), "fixture 15 (polygon): data rules"],
  ["angles at a point that do not add to 360", null, fx(17, q => { q.fig.labels = ["110°", "100°", "140°"]; }), "fixture 18 (angpoint): data rules"],
  ["vertically opposite angles drawn unequal", null, fx(18, q => { q.fig.rays = [30, 100, 214, 280]; }), "fixture 19 (angpoint): drawn rules"],
  ["a rectilinear corner that is not 90°", null, fx(20, q => { q.fig.pts[2] = [8.5, 3]; }), "fixture 21 (rectilinear): data rules"],
  ["a \"?\" side that cannot be worked out", null, fx(20, q => { q.fig.sides[4] = null; }), "fixture 21 (rectilinear): data rules"],
  ["given lengths that do not add up", null, fx(20, q => { q.fig.sides[0] = "9 cm"; }), "fixture 21 (rectilinear): data rules"],
  ["a floating cube", ["cubes.forEach(([r,c,z])=>{const id=`${r},${c},${z}`;", "cubes.forEach(([r,c,z0])=>{const z=z0+(r===0&&c===0&&z0===H[0][0]-1?1:0),id=`${r},${c},${z0}`;"], null, "fixture 26 (cubes): drawn rules"],
  ["a visible cube face not drawn", ["if(!occ(r,c+1,z))C.poly(", "if(!occ(r,c+1,z)&&r)C.poly("], null, "fixture 24 (cubes): drawn rules"],
  ["a net that does not fold (five squares in a row and one more)", null, fx(26, q => { q.fig.cols = [1, 1, 1, 1, 1]; q.fig.cells = [[0, 0, "1"], [0, 1, "2"], [0, 2, "3"], [0, 3, "5"], [0, 4, "?"], [1, 0, "6"]]; }), "fixture 27 (net): drawn rules"],
  ["a fold line on a cut edge", ["if(e.f.length>1)C.line(T(e.a),T(e.b),'fd'", "if(e.f.length>1||e.a[0]===0)C.line(T(e.a),T(e.b),'fd'"], null, "fixture 28 (net): drawn rules"],
  ["a triangular-prism net with a triangle the wrong way round", ["const b=w[i],l=w[(i+2)%3],r=w[(i+1)%3]", "const b=w[i],l=w[(i+1)%3],r=w[(i+2)%3]"], null, "fixture 29 (net): drawn rules"],
  ["parallel arrows following the side order in the parallelogram (AB \">\" but DC \"<\": the old direction)", ["rev=(b.x-a.x)*pdir[PA[i]].x+(b.y-a.y)*pdir[PA[i]].y<0", "rev=false"], null, "fixture 15 (polygon): drawn rules"],
  ["parallel arrows following the side order in the hexagon (the old direction)", ["rev=(b.x-a.x)*pdir[PA[i]].x+(b.y-a.y)*pdir[PA[i]].y<0", "rev=false"], null, "fixture 13 (polygon): drawn rules"],
  ["parallel arrows following the side order in the trapezium (the old direction)", ["rev=(b.x-a.x)*pdir[PA[i]].x+(b.y-a.y)*pdir[PA[i]].y<0", "rev=false"], null, "fixture 14 (polygon): drawn rules"],
  ["the two parallel lines' arrows pointing opposite ways", ["f2chev(C,gp(0,G),gp(260,G),1,'l1',0.9)", "f2chev(C,gp(260,G),gp(0,G),1,'l1',0.1)"], null, "fixture 16 (parallel): drawn rules"],
  ["U-shape notch labels side by side on one line (\"? 4 cm\": the old placement)", ["if(dot(A.d,B.d)>-0.999||", "if(1||"], null, "fixture 23 (rectilinear): drawn rules"],
  ["a diagonal ending at the wrong vertex (kite)", ["C.line(ps[i],ps[j],'fs'", "C.line(ps[i],ps[(j+1)%n],'fs'"], fx(11, q => { q.fig.diags = [[0, 2], [1, 3, "6 cm"]]; }), "fixture 12 (polygon): drawn rules"],
  ["a diagonal label not to scale (kite: 7 cm across a 6 cm diagonal)", null, fx(11, q => { q.fig.diags = [[0, 2], [1, 3, "7 cm"]]; }), "fixture 12 (polygon): drawn rules"],
  ["a chord not to scale with the radius", null, fx(10, q => { q.fig.chord.to = 330; }), "fixture 11 (circle): data rules"],
  ["a sector drawn off its angle label", null, fx(10, q => { q.fig.sector.to = 97; }), "fixture 11 (circle): drawn rules"],
  ["the answer in the alt text (the shaded count read as a decimal)", ["`${m.l?m.l+': ':''}${what}, ${k}", "`${m.l?m.l+': ':''}${what}, ${m.model==='grid'?k/(+m.rows*+m.cols)+' of it, ':''}${k}"], null, "fixture 8 (fraction): the answer is not in the alt text"],
];
for (const [name, code, fixture, expect] of FAULTS) {
  let c2 = CODE;
  if (code) { const n = CODE.split(code[0]).length - 1; if (n !== 1) { ok(false, `deliberate fault (${name}): the code to change was found ${n} times (expected once)`); continue; } c2 = CODE.replace(code[0], code[1]); }
  let r; try { r = run(code ? load(c2) : A0, fixture || FIXTURE); } catch (e) { r = {}; }
  ok(r[expect] !== undefined && r[expect] !== true, `deliberate fault (${name}): caught ("${expect}" fails${Array.isArray(r[expect]) ? ": " + r[expect][0] : ""})`);
}
console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
