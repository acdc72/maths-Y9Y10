// Phase 2b-1 (docs/figures-2b.md): the eight data and graph figure types (dotplot, column, picture, sector, line, tree,
// twoway, venn). For every such figure in Year 9, Stage 4, Stage 2, the assessment bank and the fixture course
// tests/fixtures/fx-figures-2b.js, it checks the data rules and the drawn SVG (its coordinates):
//   - dot plot, column, picture, line: every value on a tick, a grid line or a half symbol; column and picture start at 0;
//     every line-graph point on a grid line crossing;
//   - sector: the drawn angles add to 360 and match the values to 0.5 degrees;
//   - two-way table: rows and columns add to the totals; each "?" solvable;
//   - tree: probabilities from one point add to 1 (exact fractions);
//   - Venn: the region values add to the universal total; each value drawn inside its own region;
//   - no text under 14 units, the figure at most 312 units wide, everything inside the viewBox, an alt text;
//   - the question's answer is never printed in its figure (tick numbers aside).
// The fixture answers are worked out again from each figure's data. Then deliberate faults (a bar off its grid line,
// sectors not adding to 360, a two-way total wrong, tree branches not adding to 1, a Venn total wrong, an answer
// printed on a figure) must each be caught.
// Usage: node figures-2b.test.js [index.html]
const fs = require("fs"), path = require("path");
const file = process.argv[2] || path.join(__dirname, "..", "index.html");
const CODE = [...fs.readFileSync(file, "utf8").matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
if (!/const FIG2B=/.test(CODE)) {  // --live tests main before Phase 2b-1
  console.log("PASS this page has no Phase 2b-1 figures yet (main before Phase 2b-1): nothing to check"); console.log("RESULT 1/1"); process.exit(0);
}
const TYPES = ["dotplot", "column", "picture", "sector", "line", "tree", "twoway", "venn"];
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
const FIXTURE = content("tests/fixtures/fx-figures-2b.js").flatMap(u => u.questionPool);

// ---- exact fractions
const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a || 1; };
const fr = (n, d = 1) => { const g = gcd(n, d), s = d < 0 ? -1 : 1; return [s * n / g, s * d / g]; };
const fadd = (a, b) => fr(a[0] * b[1] + b[0] * a[1], a[1] * b[1]), fmul = (a, b) => fr(a[0] * b[0], a[1] * b[1]), fsub = (a, b) => fadd(a, [-b[0], b[1]]);
const feq = (a, b) => a[0] === b[0] && a[1] === b[1], fstr = a => a[1] === 1 ? String(a[0]) : a[0] + "/" + a[1];
function fparse(s) {
  s = String(s).trim().replace("−", "-"); let m;
  if ((m = s.match(/^(-?\d+)\/(\d+)$/))) return fr(+m[1], +m[2]);
  if ((m = s.match(/^(-?)(\d*)\.?(\d*)$/)) && (m[2] || m[3])) { const d = 10 ** m[3].length; return fr((m[1] ? -1 : 1) * (+(m[2] || 0) * d + +(m[3] || 0)), d); }
  return null;
}
const fsum = xs => xs.reduce((s, x) => fadd(s, x), [0, 1]);

// ---- the SVG, read back
const attrs = s => { const o = {}; for (const m of s.matchAll(/([\w-]+)="([^"]*)"/g)) o[m[1]] = m[2]; return o; };
const els = (svg, tag) => [...svg.matchAll(new RegExp(`<${tag}\\b([^>]*?)/?>`, "g"))].map(m => attrs(m[1]));
const texts = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => Object.assign(attrs(m[1]), { s: m[2].replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'") }));
const near = (a, b, e = 0.06) => Math.abs(a - b) <= e;
const pathPts = d => [...d.matchAll(/-?\d+(?:\.\d+)?/g)].map(Number);

// ---- data rules (problems as text; [] when the figure's data is right)
// s3-summary-cards: the card "Scales" teaches how to read a bar halfway between two grid lines (Tue = 70, step 20): this one figure only
const isScales = f => f.t === "column" && f.step === 20 && f.vals.join() === "40,70,20";
function dataProblems(f) {
  const P = [], step = (v, from, st) => Math.abs((v - from) / st - Math.round((v - from) / st)) < 1e-9;
  if (f.t === "dotplot") {
    const n = Math.round((f.to - f.from) / f.step);
    if (n < 1 || n > 12 || !step(f.to, f.from, f.step)) P.push("dot plot: 2 to 13 ticks, to - from a whole number of steps");
    for (const [v, c] of Object.entries(f.counts || {})) { if (!step(+v, f.from, f.step) || +v < f.from || +v > f.to) P.push(`dot plot: value ${v} is not on a tick`); if (!(c >= 1 && c <= 8 && Number.isInteger(+c))) P.push(`dot plot: count ${c} not 1 to 8`); }
  }
  if (f.t === "column") {
    const mx = f.max != null ? f.max : Math.ceil(Math.max(f.step, ...f.vals) / f.step) * f.step;
    if (f.cats.length < 2 || f.cats.length > 6 || f.vals.length !== f.cats.length) P.push("column: 2 to 6 categories, one value each");
    f.vals.forEach((v, i) => { if (!step(v, 0, isScales(f) ? 10 : f.step) || v < 0) P.push(`column: ${f.cats[i]} = ${v} is not on a grid line (step ${f.step})`); });
    if (!step(mx, 0, f.step) || mx < Math.max(...f.vals) || mx / f.step > 10) P.push("column: max a multiple of step, at least the largest value, at most 10 steps");
  }
  if (f.t === "picture") {
    if (f.cats.length < 2 || f.cats.length > 6 || f.vals.length !== f.cats.length) P.push("picture: 2 to 6 rows, one value each");
    f.vals.forEach((v, i) => { if (!step(v, 0, f.per / 2) || v < 0) P.push(`picture: ${f.cats[i]} = ${v} is not whole or half symbols (each = ${f.per})`); if (v / f.per > 9) P.push(`picture: ${f.cats[i]} needs more than 9 symbols`); });
  }
  if (f.t === "sector") {
    const tot = f.vals.reduce((s, v) => s + v, 0);
    if (f.cats.length < 2 || f.cats.length > 6 || f.vals.length !== f.cats.length || f.vals.some(v => !(v > 0))) P.push("sector: 2 to 6 positive values");
    f.vals.forEach((v, i) => { if (360 * v / tot < 18) P.push(`sector: ${f.cats[i]} is under 18°`); });
  }
  if (f.t === "line") {
    for (const [k, a, lo, hi] of [["x", f.x, 2, 12], ["y", f.y, 2, 10]]) { const n = (a.to - a.from) / a.step; if (!Number.isInteger(Math.round(n * 1e9) / 1e9) || n < lo || n > hi) P.push(`line: ${k} axis needs ${lo} to ${hi} whole steps`); }
    if (!f.series || f.series.length < 1 || f.series.length > 2) P.push("line: one or two series");
    (f.series || []).forEach(s => s.pts.forEach(([x, y], i) => {
      if (!step(x, f.x.from, f.x.step) || !step(y, f.y.from, f.y.step) || x < f.x.from || x > f.x.to || y < f.y.from || y > f.y.to) P.push(`line: point (${x}, ${y}) is not on a grid line crossing`);
      if (i && x < s.pts[i - 1][0]) P.push("line: points not in order of x");
    }));
  }
  if (f.t === "tree") {
    let ends = 0;
    const walk = (n, d) => {
      const br = n.br || []; if (!br.length) { if (d) ends++; return d; }
      if (br.length < 2 || br.length > 3) P.push("tree: 2 or 3 branches from each point");
      const ps = br.map(b => String(b.l)), probs = ps.every(s => s === "?" || fparse(s));
      if (probs) {
        const known = ps.filter(s => s !== "?").map(fparse), q = ps.length - known.length, s = fsum(known);
        if (q === 0 && !feq(s, [1, 1])) P.push(`tree: branches ${ps.join(", ")} add to ${fstr(s)}, not 1`);
        if (q === 1 && !(s[0] < s[1] && s[0] >= 0)) P.push(`tree: branches ${ps.join(", ")}: the known ones must add to less than 1`);
        if (q > 1) P.push(`tree: branches ${ps.join(", ")}: more than one "?" from one point`);
      }
      return Math.max(...br.map(b => walk(b, d + 1)));
    };
    const D = walk(f, 0); if (D < 1 || D > 3) P.push("tree: 1 to 3 stages"); if (ends > 12) P.push("tree: more than 12 ends");
  }
  if (f.t === "twoway") {
    const R = f.rows.length, K = f.cols.length, c = f.cells.map(r => r.map(v => v === "?" ? null : +v));
    if (R < 3 || R > 4 || K < 3 || K > 4 || c.length !== R || c.some(r => r.length !== K)) P.push("twoway: 2 or 3 rows and columns plus a total, a cell for each");
    else {
      const lines = []; for (let i = 0; i < R; i++) lines.push(Array.from({ length: K }, (_, j) => [i, j])); for (let j = 0; j < K; j++) lines.push(Array.from({ length: R }, (_, i) => [i, j]));
      let go = true; while (go) { go = false; for (const L of lines) { const un = L.filter(([i, j]) => c[i][j] == null); if (un.length !== 1) continue;
        const [ui, uj] = un[0], last = L[L.length - 1], rest = L.slice(0, -1);
        c[ui][uj] = (ui === last[0] && uj === last[1]) ? rest.reduce((s, [i, j]) => s + c[i][j], 0) : c[last[0]][last[1]] - rest.filter(([i, j]) => !(i === ui && j === uj)).reduce((s, [i, j]) => s + c[i][j], 0); go = true; } }
      if (c.some(r => r.some(v => v == null))) P.push("twoway: a \"?\" cannot be found from the rest of its row or column");
      else {
        if (c.some(r => r.some(v => !Number.isInteger(v) || v < 0))) P.push("twoway: a cell works out negative or not whole");
        for (const L of lines) { const rest = L.slice(0, -1), last = L[L.length - 1]; if (rest.reduce((s, [i, j]) => s + c[i][j], 0) !== c[last[0]][last[1]]) P.push(`twoway: ${L[0][0] === L[1][0] ? "row " + f.rows[L[0][0]] : "column " + f.cols[L[0][1]]} does not add to its total`); }
      }
    }
  }
  if (f.t === "venn") {
    if (![2, 3].includes(f.sets.length)) P.push("venn: 2 or 3 sets");
    if (f.shade && (f.sets.length !== 2 || !["A∩B", "A∪B", "A only", "B only", "A′", "B′", "neither"].includes(f.shade))) P.push("venn: shading is for 2 sets, one of the 7 regions");
    if (f.n) {
      const keys = f.sets.length === 3 ? ["a", "b", "c", "ab", "ac", "bc", "abc", "out"] : ["a", "b", "ab", "out"], vs = keys.map(k => f.n[k]);
      if (vs.some(v => v == null)) P.push("venn: a value for every region");
      else if (f.total == null) P.push("venn: values need the universal total");
      else {
        const q = vs.filter(v => v === "?").length, s = fsum(vs.filter(v => v !== "?").map(fparse)), T = fparse(f.total);
        if (q === 0 && !feq(s, T)) P.push(`venn: the regions add to ${fstr(s)}, not the total ${fstr(T)}`);
        if (q === 1 && fsub(T, s)[0] < 0) P.push(`venn: the known regions add to ${fstr(s)}, more than the total ${fstr(T)}`);
        if (q > 1) P.push("venn: more than one \"?\"");
      }
    }
  }
  return P;
}

// ---- drawn rules (on the SVG the app draws)
let TW = null; const TREE_GAPS = [];
function drawnProblems(f, html) {
  const P = [], svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  if (!svg) return ["no SVG drawn"];
  const vb = attrs(svg.match(/<svg\b([^>]*)>/)[1]).viewBox.split(" ").map(Number), [vx, vy, vw, vh] = vb;
  if (!/role="img"/.test(svg) || !/aria-label="[^"]{20,}"/.test(svg) || !/<title>[^<]{20,}<\/title>/.test(svg)) P.push("no alt text (aria-label and title)");
  if (vw > 312) P.push(`figure ${vw.toFixed(0)} units wide (more than 312)`);
  const T = texts(svg);
  T.forEach(t => { const fsz = +(((t.style || "").match(/font-size:([\d.]+)px/) || [])[1] || 18); if (fsz < 14) P.push(`text "${t.s}" is ${fsz} units (under 14)`); });
  const inV = (x, y) => x >= vx - 0.1 && x <= vx + vw + 0.1 && y >= vy - 0.1 && y <= vy + vh + 0.1;
  for (const e of [...els(svg, "line"), ...els(svg, "circle"), ...T]) {
    for (const [x, y] of [[e.x1, e.y1], [e.x2, e.y2], [e.cx, e.cy], [e.x, e.y]]) if (x != null && !inV(+x, +y)) P.push(`a mark at (${x}, ${y}) is outside the viewBox`);
  }
  for (const e of [...els(svg, "polygon")]) { const n = pathPts(e.points); for (let i = 0; i < n.length; i += 2) if (!inV(n[i], n[i + 1])) P.push("a bar or outline is outside the viewBox"); }
  const lines = els(svg, "line"), circles = els(svg, "circle");
  if (f.t === "column") {
    const g = {}; lines.filter(l => l["data-gv"] != null).forEach(l => { g[+l["data-gv"]] = +l.y1; });
    const vs = Object.keys(g).map(Number).sort((a, b) => a - b);
    if (vs[0] !== 0) P.push("column: the y axis does not start at 0");
    const k = (g[vs[1]] - g[0]) / vs[1]; vs.forEach(v => { if (!near(g[v], g[0] + k * v)) P.push(`column: grid line ${v} is not in scale`); });
    if (isScales(f)) g[70] = (g[60] + g[80]) / 2;   // the top of the bar must be exactly halfway
    const bars = els(svg, "polygon").filter(p => p["data-bar"] != null);
    f.vals.forEach((v, i) => {
      const b = bars.find(p => +p["data-bar"] === i);
      if (!b) { if (v > 0) P.push(`column: no bar for ${f.cats[i]}`); return; }
      const ys = pathPts(b.points).filter((_, j) => j % 2), top = Math.min(...ys), bot = Math.max(...ys);
      if (!(v in g)) P.push(`column: ${f.cats[i]} = ${v} has no grid line`);
      else if (!near(top, g[v]) || !near(bot, g[0])) P.push(`column: the bar for ${f.cats[i]} (${v}) is off its grid line (top ${top}, grid line ${g[v]})`);
    });
  }
  if (f.t === "dotplot") {
    const tick = {}; lines.filter(l => l["data-tv"] != null).forEach(l => { tick[+l["data-tv"]] = +l.x1; });
    const n = Math.round((f.to - f.from) / f.step); if (Object.keys(tick).length !== n + 1) P.push("dot plot: not every tick drawn");
    for (const [v, c] of Object.entries(f.counts || {})) {
      const ds = circles.filter(d => +d["data-v"] === +v);
      if (ds.length !== +c) P.push(`dot plot: ${ds.length} dots above ${v}, not ${c}`);
      if (!(+v in tick) || ds.some(d => !near(+d.cx, tick[+v]))) P.push(`dot plot: dots for ${v} are not on its tick`);
      const ys = ds.map(d => +d.cy).sort((a, b) => b - a); for (let i = 1; i < ys.length; i++) if (!near(ys[i - 1] - ys[i], ys.length > 1 ? 14 : 0)) P.push(`dot plot: dots above ${v} are not evenly stacked`);
    }
  }
  if (f.t === "picture") {
    const syms = [...circles, ...els(svg, "path")].filter(s => s["data-row"] != null), x0s = new Set();
    f.vals.forEach((v, i) => {
      const r = syms.filter(s => +s["data-row"] === i), n = r.reduce((s, x) => s + +x["data-s"], 0);
      if (n * f.per !== v) P.push(`picture: ${f.cats[i]} shows ${n} symbols × ${f.per} = ${n * f.per}, not ${v}`);
      const full = r.filter(s => s.cx != null).map(s => +s.cx).sort((a, b) => a - b); if (full.length) x0s.add(full[0].toFixed(1));
    });
    if (x0s.size > 1) P.push("picture: the rows do not start at the same 0 line");
    if (!circles.some(c => c["data-key"]) || !T.some(t => new RegExp(`^= ${f.per}\\b`).test(t.s))) P.push("picture: no key");
  }
  if (f.t === "sector") {
    const tot = f.vals.reduce((s, v) => s + v, 0); let sum = 0;
    const secs = els(svg, "path").filter(p => p["data-sec"] != null);
    if (secs.length !== f.vals.length) P.push("sector: not one sector per value");
    secs.forEach(p => {
      const n = pathPts(p.d), i = +p["data-sec"], [x0, y0, R, , , large, , x1, y1] = n.slice(2), ang = (x, y) => (Math.atan2(x, -y) * 180 / Math.PI + 360) % 360;
      let da = (ang(x1, y1) - ang(x0, y0) + 360) % 360; if (large === 1 && da < 180) da += 360; if (da < 1e-6) da = 360;
      sum += da; if (Math.abs(da - 360 * f.vals[i] / tot) > 0.5) P.push(`sector: ${f.cats[i]} is drawn ${da.toFixed(1)}°, not ${(360 * f.vals[i] / tot).toFixed(1)}°`);
    });
    if (Math.abs(sum - 360) > 0.5) P.push(`sector: the drawn angles add to ${sum.toFixed(1)}°, not 360°`);
    f.cats.forEach((c, i) => { if (!T.some(t => t["data-role"] === "sec" + i && t.s.startsWith(c))) P.push(`sector: ${c} has no label`); });
  }
  if (f.t === "line") {
    const gx = {}, gy = {}; lines.forEach(l => { if (l["data-gx"] != null) gx[+l["data-gx"]] = +l.x1; if (l["data-gy"] != null) gy[+l["data-gy"]] = +l.y1; });
    f.series.forEach((s, si) => s.pts.forEach(([x, y]) => {
      const d = circles.find(c => +c["data-ser"] === si && +c["data-x"] === x && +c["data-y"] === y);
      if (!d || !(x in gx) || !(y in gy) || !near(+d.cx, gx[x]) || !near(+d.cy, gy[y])) P.push(`line: point (${x}, ${y}) is not on a grid line crossing`);
    }));
    f.series.forEach((s, si) => { const seg = lines.filter(l => +l["data-ser"] === si); if (seg.length !== s.pts.length - 1) P.push(`line: series ${si + 1} is not joined point to point`); });
  }
  if (f.t === "tree") {
    let n = 0; const walk = x => (x.br || []).forEach(b => { n++; walk(b); }); walk(f);
    if (lines.filter(l => l["data-br"] != null).length !== n) P.push("tree: not one line per branch");
    const labs = []; const w2 = x => (x.br || []).forEach(b => { if (b.l != null && b.l !== "") labs.push(String(b.l)); w2(b); }); w2(f);
    const own = T.filter(t => t["data-own"]); if (own.length !== labs.length) P.push(`tree: ${own.length} branch labels beside their branches, not ${labs.length}`);
    // any two branch labels at least 8 units apart (ink boxes, the canvas's estimate: glyph width, 0.8 of the font size tall)
    const box = t => { const fs = +(((t.style || "").match(/font-size:([\d.]+)px/) || [])[1] || 18), w = TW(t.s, fs), x = +t.x, y = +t.y, an = t["text-anchor"], bl = t["dominant-baseline"];
      const x0 = an === "start" ? x : an === "end" ? x - w : x - w / 2, y0 = bl === "hanging" ? y : bl === "auto" ? y - 0.76 * fs : y - 0.4 * fs; return [x0, y0, x0 + w, y0 + 0.8 * fs + (/[(),gjpqy]/.test(t.s) ? 0.22 * fs : 0)]; };
    const gap = (a, b) => Math.hypot(Math.max(0, a[0] - b[2], b[0] - a[2]), Math.max(0, a[1] - b[3], b[1] - a[3]));
    let g = 1e9, pair = ""; for (let i = 0; i < own.length; i++) for (let j = i + 1; j < own.length; j++) { const d = gap(box(own[i]), box(own[j])); if (d < g) { g = d; pair = `"${own[i].s}" and "${own[j].s}"`; } }
    TREE_GAPS.push(g); if (own.length > 1 && g < 8) P.push(`tree: branch labels ${pair} are ${g.toFixed(1)} units apart (at least 8)`);
  }
  if (f.t === "twoway") f.cells.forEach((r, i) => r.forEach((v, j) => { if (!T.some(t => t["data-role"] === `c${i}-${j}` && t.s === String(v))) P.push(`twoway: cell ${f.rows[i]}, ${f.cols[j]} is not drawn as ${v}`); }));
  if (f.t === "venn") {
    const cs = els(svg, "path").filter(p => p["data-r"] != null).map(p => ({ x: +p["data-cx"], y: +p["data-cy"], r: +p["data-r"] }));
    if (cs.length !== f.sets.length) P.push("venn: not one circle per set");
    for (const t of T.filter(t => /^r/.test(t["data-role"] || ""))) {
      const k = t["data-role"].slice(1), x = +t.x, y = +t.y, ins = cs.map(c => Math.hypot(x - c.x, y - c.y) < c.r);
      const okR = k === "out" ? ins.every(v => !v) : ins.every((v, i) => v === k.includes("abc"[i]));
      if (!okR || cs.some(c => Math.abs(Math.hypot(x - c.x, y - c.y) - c.r) < 6) || t["data-fb"]) P.push(`venn: the value for region ${k} is not well inside its region`);
    }
    if (f.n) for (const k of Object.keys(f.n)) if (!T.some(t => t["data-role"] === "r" + k && t.s === String(f.n[k]))) P.push(`venn: region ${k} value not drawn`);
    if (f.shade && !/data-shade=/.test(svg)) P.push("venn: shading not drawn");
  }
  return P;
}
// the answer never printed (tick numbers aside)
function answerPrinted(q, html) {
  const ans = [q.mc ? q.mc["ABCDE".indexOf(q.a)] : q.a, ...(q.alts || [])].map(s => String(s).replace(/−/g, "-").replace(/\s+/g, " ").trim());
  return texts(html).filter(t => !/\bftk\b/.test(t.class || "")).map(t => t.s.replace(/−/g, "-").trim())
    .filter(s => ans.some(a => s === a || s.split(/[\s=:(),]+/).includes(a))).map(s => `"${s}"`);
}
// the answer not in the alt text either, unless it is a value given in the figure's data (a value the question asks the
// student to read, e.g. a bar value); a computed value (an angle, a total) or set notation never
function dataNums(f) { const out = new Set(); const walk = (x, k) => { if (k === "shade" || k === "t" || k === "need") return; if (Array.isArray(x)) x.forEach(v => walk(v)); else if (x && typeof x === "object") Object.entries(x).forEach(([kk, v]) => { if (f.t === "dotplot" && kk === "counts") Object.keys(v).forEach(n => out.add(n)); walk(v, kk); }); else if (x != null && fparse(String(x))) out.add(fstr(fparse(String(x)))); }; walk(f); return out; }
function answerInAlt(q, alt) {
  const ans = [q.mc ? q.mc["ABCDE".indexOf(q.a)] : q.a, ...(q.alts || [])].map(s => String(s).replace(/−/g, "-").trim()), ok = dataNums(q.fig);
  const toks = String(alt).replace(/−/g, "-").split(/[\s,;:()=]+/).map(t => t.replace(/[.°%]+$/, "")).filter(Boolean);
  return [...new Set(toks.filter(t => ans.includes(t) && !(fparse(t) && ok.has(fstr(fparse(t))))))].map(t => `"${t}"`);
}
// the fixture answers, worked out from each figure's data (exact fractions)
const prob = s => fparse(s);
const FIXTURE_ANSWERS = [
  f => fstr([[2, 3, 4, 5].reduce((s, v) => s + (f.counts[v] || 0), 0), 1]),
  f => String(Object.entries(f.counts).filter(([v]) => +v > 15).reduce((s, [, c]) => s + c, 0)),
  f => String(f.vals.reduce((s, v) => s + v, 0)),
  f => String(f.vals.reduce((s, v) => s + v, 0)),
  f => String(f.vals[f.cats.indexOf("Blue")]),
  f => String(f.vals[f.cats.indexOf("Tuesday")] - f.vals[f.cats.indexOf("Thursday")]),
  f => fstr(fr(360 * f.vals[f.cats.indexOf("Car")], f.vals.reduce((s, v) => s + v, 0))),
  f => fstr(fr(400 * f.vals[f.cats.indexOf("Pop")], f.vals.reduce((s, v) => s + v, 0))),
  f => { const p = f.series[0].pts, e = p[p.length - 1]; return fstr(fr(e[1] - p[0][1], e[0] - p[0][0])); },
  f => String(f.series.reduce((s, x) => s + x.pts[x.pts.length - 1][1], 0)),
  f => fstr(fmul(prob(f.br[0].l), prob(f.br[0].br[0].l))),
  f => { let s = [0, 1]; const walk = (n, p, r) => { if (!n.br) { if (r === 1) s = fadd(s, p); return; } n.br.forEach(b => walk(b, fmul(p, prob(b.l)), r + (b.o === "R" ? 1 : 0))); }; walk(f, [1, 1], 0); return fstr(s); },
  f => { const p1 = f.br.map(b => b.l === "?" ? null : prob(b.l)), miss = fsub([1, 1], fsum(p1.filter(Boolean))), P1 = p1.map(x => x || miss);
         return fstr(fsum(f.br.map((b, i) => fmul(P1[i], prob(b.br.find(k => k.o === b.o).l))))); },
  f => String(f.cells[1][2] - f.cells[1][0]),
  f => { const r = f.cells[1], bus = r[3] - r[0] - r[2]; return fstr(fr(bus, r[3])); },
  f => String(f.n.a + f.n.b),
  f => String(f.total - ["a", "b", "c", "ab", "ac", "bc", "abc"].reduce((s, k) => s + f.n[k], 0)),
  f => { const s = fsum(["a", "b", "ab"].map(k => fparse(f.n[k]))); return String(s[0] / s[1]); },
  f => "A′",
];

function allFigures(A, fixture) {  // [where, question or null, fig]
  const out = [];
  const add = (where, q, f) => { if (f && TYPES.includes(f.t)) out.push([where, q, f]); };
  A.CHAPTERS.forEach(ch => { ch.questionPool.forEach(q => add(`Year 9 ${q.id || ch.num}`, q, q.fig)); (ch.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`Year 9 card ${c.title}`, null, f))); });
  (A.ASSESSMENT || []).forEach(q => add(`bank ${q.id}`, q, q.fig));
  content("content/s4.js").forEach(u => { u.questionPool.forEach(q => add(`s4 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s4 card ${c.title}`, null, f))); });
  content("content/s2.js").forEach(u => { u.questionPool.forEach(q => add(`s2 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s2 card ${c.title}`, null, f))); });  // Stage 2 (Phase 3a-2)
  content("content/s3.js").forEach(u => { u.questionPool.forEach(q => add(`s3 ${u.num}`, q, q.fig)); (u.concepts || []).forEach(c => (c.figs || []).forEach(f => add(`s3 card ${c.title}`, null, f))); });  // Stage 3 (Phase 3b-1)
  content("content/oc.js").forEach(u => u.questionPool.forEach(q => add(`oc ${q.topic}`, q, q.fig)));  // the OC bank (Phase 4b-1): used only by the mock test
  fixture.forEach((q, i) => add(`fixture ${i + 1}`, q, q.fig));
  return out;
}
function run(A, fixture) {  // name -> pass
  const r = {}; TW = A.figTW;
  for (const [where, q, f] of allFigures(A, fixture)) {
    let html = ""; try { html = A.renderFig(f); } catch (e) { html = ""; }
    const dp = dataProblems(f), dr = html ? drawnProblems(f, html) : ["nothing drawn"];
    r[`${where} (${f.t}): data rules`] = dp.length ? dp : true;
    r[`${where} (${f.t}): drawn rules`] = dr.length ? dr : true;
    if (q) { const pr = answerPrinted(q, html); r[`${where} (${f.t}): the answer is not printed in the figure`] = pr.length ? ["printed: " + pr.join(", ")] : true; }
    let alt = ""; try { alt = A.figAlt(f); } catch (e) {} r[`${where} (${f.t}): alt text in the gallery`] = alt && alt.length > 20 ? true : ["no alt text"];
    if (q) { const pa = answerInAlt(q, alt); r[`${where} (${f.t}): the answer is not in the alt text`] = pa.length ? ["in the alt text: " + pa.join(", ")] : true; }
  }
  return r;
}
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const A0 = load(CODE), base = run(A0, FIXTURE);
for (const [n, v] of Object.entries(base)) ok(v === true, n + (v === true ? "" : " — " + v.join("; ")));
const byType = TYPES.map(t => [t, FIXTURE.filter(q => q.fig && q.fig.t === t).length]);
ok(byType.every(([, n]) => n >= 2), `fixture: at least 2 questions per type (${byType.map(([t, n]) => t + " " + n).join(", ")})`);
ok(FIXTURE.length === FIXTURE_ANSWERS.length, `fixture: an answer check for each of the ${FIXTURE.length} questions`);
FIXTURE.forEach((q, i) => { let got = "?"; try { got = FIXTURE_ANSWERS[i](q.fig); } catch (e) {}
  ok(got === (q.mc ? q.mc["ABCDE".indexOf(q.a)] : q.a), `fixture ${i + 1} (${q.fig.t}): the answer ${q.a} is worked out again from the figure's data (${got})`); });
const busy = [["a 3-circle Venn", q => q.fig.t === "venn" && q.fig.sets.length === 3], ["a 3-stage tree", q => q.fig.t === "tree" && q.fig.br[0].br && q.fig.br[0].br[0].br],
  ["a 6-category column graph", q => q.fig.t === "column" && q.fig.cats.length === 6], ["a 6-sector graph", q => q.fig.t === "sector" && q.fig.cats.length === 6],
  ["a 6-row picture graph", q => q.fig.t === "picture" && q.fig.cats.length === 6], ["a 13-tick dot plot", q => q.fig.t === "dotplot" && Math.round((q.fig.to - q.fig.from) / q.fig.step) === 12],
  ["a 2-series line graph with 12 x steps", q => q.fig.t === "line" && q.fig.series.length === 2 && (q.fig.x.to - q.fig.x.from) / q.fig.x.step === 12],
  ["a 3 × 3 two-way table", q => q.fig.t === "twoway" && q.fig.rows.length === 4 && q.fig.cols.length === 4], ["a shaded Venn", q => q.fig.t === "venn" && q.fig.shade]];
busy.forEach(([n, t]) => ok(FIXTURE.some(t), `fixture: includes the busiest allowed case: ${n}`));
ok(TREE_GAPS.length >= 3, `trees: the closest two branch labels are ${Math.min(...TREE_GAPS).toFixed(1)} units apart (at least 8; per tree ${TREE_GAPS.map(g => g.toFixed(1)).join(", ")})`);
const n2b = allFigures(A0, []).length; ok(true, `Year 9, Stage 4 and the bank: ${n2b} figure(s) of the new types, all checked above (this PR adds none)`);

// ---- deliberate faults: each must make a named check fail
const clone = x => JSON.parse(JSON.stringify(x)), fx = (i, ch) => { const F2 = clone(FIXTURE); ch(F2[i]); return F2; };
const FAULTS = [  // [name, code change or null, fixture change or null, the check that must fail]
  ["a bar off its grid line (drawn 3 units too tall)", ["gp(xc+bw/2,Y(v)),gp(xc+bw/2,0)],'fbar'", "gp(xc+bw/2,Y(v)-3),gp(xc+bw/2,0)],'fbar'"], null, "fixture 3 (column): drawn rules"],
  ["a bar value off its grid line (data: 7 with steps of 2)", null, fx(2, q => { q.fig.vals[1] = 7; }), "fixture 3 (column): data rules"],
  ["sectors not adding to 360 (the engine's total off)", ["const da=360*v/tot", "const da=350*v/tot"], null, "fixture 7 (sector): drawn rules"],
  ["a two-way total wrong", null, fx(13, q => { q.fig.cells[0][2] = 21; }), "fixture 14 (twoway): data rules"],
  ["a two-way \"?\" that cannot be found", null, fx(13, q => { q.fig.cells[1][0] = "?"; q.fig.cells[2][0] = "?"; }), "fixture 14 (twoway): data rules"],
  ["tree branches not adding to 1", null, fx(11, q => { q.fig.br[1].br[1].l = "3/5"; }), "fixture 12 (tree): data rules"],
  ["a Venn total wrong", null, fx(15, q => { q.fig.total = 21; }), "fixture 16 (venn): data rules"],
  ["an answer printed on a figure (bar values shown)", null, fx(2, q => { q.a = "14"; q.fig.show = true; }), "fixture 3 (column): the answer is not printed in the figure"],
  ["a line-graph point off its grid line crossing", ["Y(p[1])),si?4:3.5", "Y(p[1])+2),si?4:3.5"], null, "fixture 9 (line): drawn rules"],
  ["a dot off its tick", ["C.circle(gp(X(+v),", "C.circle(gp(X(+v)+3,"], null, "fixture 1 (dotplot): drawn rules"],
  ["tree ends at the old spacing (no extra gap between groups)", ["const F2_TREE_GAP=18;", "const F2_TREE_GAP=0;"], null, "fixture 11 (tree): drawn rules"],
  ["sector angles back in the alt text", ["`${c} ${f2n(vals[i])}${f.pct?", "`${c} ${f2n(Math.round(360*vals[i]/tot*10)/10)}°${f.pct?"], null, "fixture 7 (sector): the answer is not in the alt text"],
  ["Venn shading named in set notation in the alt text", ["' '+VENN_SH[f.shade].replace(", "' The region '+f.shade+' is shaded. '+VENN_SH[f.shade].replace("], null, "fixture 19 (venn): the answer is not in the alt text"],
  ["a Venn value drawn in the wrong region", ["if(!inK(p,k))continue;", "if(!inK(p,k==='a'?'b':k))continue;"], null, "fixture 16 (venn): drawn rules"],
];
for (const [name, code, fixture, expect] of FAULTS) {
  let c2 = CODE;
  if (code) { const n = CODE.split(code[0]).length - 1; if (n !== 1) { ok(false, `deliberate fault (${name}): the code to change was found ${n} times (expected once)`); continue; } c2 = CODE.replace(code[0], code[1]); }
  let r; try { r = run(code ? load(c2) : A0, fixture || FIXTURE); } catch (e) { r = {}; }
  ok(r[expect] !== undefined && r[expect] !== true, `deliberate fault (${name}): caught ("${expect}" fails${Array.isArray(r[expect]) ? ": " + r[expect][0] : ""})`);
}
console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0);
