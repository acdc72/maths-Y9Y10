// feature/diagrams-step2: quadrilateral, triangle pair, nested triangles, general triangle, angle figure
// (docs/diagram-audit.md 4.1 step 2). Labels come from the question (or card) text, the answer never appears in a figure,
// alt text, nothing outside the viewBox, drawn to scale or marked "Not to scale", proof figures do not mark what is to
// be proved, the step-2 rewordings keep their IDs and numbers.
// Usage: node diagrams-step2.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); console.log((c ? "PASS " : "FAIL ") + m); };

function boot() {
  const raw = {}, store = {};
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", disabled: false, className: "",
    classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }),
    body: { appendChild() {}, classList: { toggle() {}, contains: () => false, add() {}, remove() {} } } };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  let app;
  try {
    app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", code +
      ";return {CHAPTERS,QBYID,isCorrect,isProof,renderFig,figAlt,figLayout:typeof figLayout==='function'?figLayout:null,geoDraw:typeof geoDraw==='function'?geoDraw:null,hashId,buildQuestions,buildSummary,set cq(v){currentQuestions=v}};")(
      document, localStorage, undefined, { scrollTo() {}, isSecureContext: false }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });
  } catch (e) { console.log("FAIL the app script does not run: " + e.message); console.log("RESULT 0/1"); process.exit(1); }
  return { app, els: new Proxy(raw, { get: (t, k) => el(k) }) };
}
const { app, els } = boot();
if (!app.figLayout) { console.log("FAIL figLayout is not defined (step-2 engine missing)"); console.log("RESULT 0/1"); process.exit(1); }
const plain = s => String(s).replace(/<[^>]+>/g, " ").replace(/\\n/g, " ").replace(/&[a-z]+;/g, " ");
const squash = s => plain(s).replace(/\s+/g, "");
const unesc = s => s.replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const svgTexts = html => [...html.matchAll(/<text[^>]*>([^<]*)<\/text>/g)].map(m => unesc(m[1]));
const numsIn = s => (String(s).match(/\d+(?:\.\d+)?/g) || []).map(Number);
const GEO = ["quad", "tri", "tripair", "nested", "angles"];
const all = app.CHAPTERS.flatMap(c => c.questionPool);

// ---- 1. Which questions have figures
const REQ = ["7-1awk89c", "7-0jq676x", "7-1nvn0aq", "9-0a8rkv2", "9-06npq6r", "9-1woqx6t", "9-179ijhq"];
const HELP = ["2-1fs2asc", "2-17ayzke", "2-05jzu6g", "7-1cp8zy3", "7-0u4fvuw", "7-1wgg6y2", "7-13at71l", "7-1wnbyzf", "7-12bn1gi", "7-0w6f6d9", "7-0fqi2b7",
  "7-1o3ayj9", "7-1b9o0j4", "7-06w4046", "7-09ovyyz", "7-018res3", "7-1levgtu", "7-1nlbs3e", "7-1vxgehh", "7-1tixxs7", "7-04jq400", "7-16l97qt", "7-078n7h1",
  "7-1mjrxab", "7-1wxlu89", "7-1uctyrd", "7-1kyu6ej", "7-0qc9ldq", "9-0vbdpje", "9-0ra14ln", "9-0knknom", "9-15ozyug", "9-1rnrxed", "9-1s4up4q", "9-0xjz7rq",
  "9-00hjdic", "9-13bx2kz", "9-1mg6a9p", "13-1rk3yw8", "13-188z2tm", "16-1ivwval", "16-0f4kztm", "16-10nz0e4", "17-0dhastm"];
const geoQs = all.filter(q => q.fig && GEO.includes(q.fig.t));
ok(REQ.length === 7 && HELP.length === 44, "the step-2 list is 7 REQUIRED + 44 HELPFUL");
ok(geoQs.length === 51 && REQ.concat(HELP).every(id => { const q = app.QBYID.get(id); return q && q.fig && GEO.includes(q.fig.t); }),
  `all 51 step-2 questions have a step-2 figure (${geoQs.length})`);
ok(REQ.every(id => app.QBYID.get(id).fig.need === "R") && HELP.every(id => app.QBYID.get(id).fig.need === "H"), "7 REQUIRED, 44 HELPFUL, as in the audit");
const byType = {}; geoQs.forEach(q => byType[q.fig.t] = (byType[q.fig.t] || 0) + 1);
ok(byType.quad === 27 && byType.tripair === 14 && byType.nested === 4 && byType.tri === 5 && byType.angles === 1,
  `types: quadrilateral 27, triangle pair 14, nested 4, general triangle 5, angle figure 1 (${JSON.stringify(byType)})`);

// ---- 2. Cards
const ch7 = app.CHAPTERS.find(c => c.id === 7), ch13 = app.CHAPTERS.find(c => c.id === 13);
const c71 = ch7.concepts[0], c72 = ch7.concepts[1], c132 = ch13.concepts[1];
ok(c71.figs && c71.figs.length === 6 && c71.figs.slice(0, 4).every(f => f.need === "R" && f.t === "tripair") && c71.figs.slice(4).every(f => f.need === "H")
  && c71.figs.slice(0, 4).map(f => f.cap).join() === "SSS,SAS,AAS,RHS", "Ch 7 C1: SSS, SAS, AAS, RHS pairs (REQUIRED) + the worked example and the step-by-step proof (HELPFUL)");
ok(c71.figs.every(f => !f.small), "Ch 7 C1: the congruence pairs are full size (not small card figures)");
ok(c72.figs && c72.figs.length === 4 && c72.figs.every(f => f.need === "R" && f.t === "quad") && c72.figs.map(f => f.cap).join() === "Parallelogram,Rectangle,Rhombus,Square",
  "Ch 7 C2: parallelogram, rectangle, rhombus, square (REQUIRED)");
ok(c132.figs && c132.figs.length === 2 && c132.figs.every(f => f.t === "rtri" && f.need === "H"), "Ch 13 C2 “Finding angles”: 2 HELPFUL right triangles (θ to find)");
app.buildSummary(ch7); let sh = els.tabSummary.innerHTML;
ok((sh.match(/<figure class="fig fig-svg/g) || []).length === 10 && !sh.includes("<!--fig") && (sh.match(/<div class="fig-grid">/g) || []).length === 1 && (sh.match(/<div class="fig-grid fig-grid-wide">/g) || []).length === 1
  && sh.includes("△ABC ≅ △DEF (SAS)") && /<figcaption>RHS<\/figcaption>/.test(sh), "Ch 7 Summary: 10 figures in place, the wide grid for C1 and the small grid for C2, captions, worked text kept");
const ch9 = app.CHAPTERS.find(c => c.id === 9), c91 = ch9.concepts[0], c92 = ch9.concepts[1];
ok([c91, c92].every(k => k.figs && k.figs.slice(0, 2).every(f => f.t === "tripair" && f.need === "H")) && c91.figs.length === 2 && c92.figs.length === 3 && c92.figs[2].t === "nested" && c92.figs[2].need === "H", "Ch 9 C1 and C2: 2 HELPFUL triangle pairs each (concept + worked example), and C2 has the nested triangles of its steps");
app.buildSummary(ch9); sh = els.tabSummary.innerHTML;
ok((sh.match(/<figure class="fig fig-svg" data-need="H"/g) || []).length === 5 && !sh.includes("<!--fig") && sh.includes("By AA, △ABC ~ △PQR.<figure") && sh.includes("DE = 12 cm<figure"),
  "Ch 9 Summary: 5 figures in place, the worked figures inside their worked examples, worked text kept");
app.buildSummary(ch13); sh = els.tabSummary.innerHTML;
ok((sh.match(/<figure class="fig fig-svg/g) || []).length === 9 && sh.includes("θ = sin⁻¹(5/13)\n≈ 22.6°") && !sh.includes("<!--fig"), "Ch 13 Summary: C2 figures in place, worked text kept");

// ---- 3. Every step-2 figure: labels from the text, answer hidden, alt text, inside the viewBox
const cardItems = [[c71, ch7], [c72, ch7], [c91, ch9], [c92, ch9], [c132, ch13]].flatMap(([k, c]) => (k.figs || []).map((f, i) => ({ name: `${c.num} card “${k.title}” fig ${i}`, f, text: k.detail + " " + k.summary })));
const items = geoQs.map(q => ({ name: q.id, f: q.fig, text: q.q, answer: q.a, q })).concat(cardItems.filter(x => GEO.includes(x.f.t)));
function labelsOf(f) {
  const ls = [];
  for (const o of [f.sides, f.angs]) for (const k in o || {}) if (o[k].l) ls.push(String(o[k].l));
  (f.parts || []).forEach(p => ls.push(String(p.l))); if (f.height && f.height.l) ls.push(String(f.height.l)); if (f.area) ls.push(String(f.area.l));
  return ls;
}
function namesShown(f) { if (f.names === false) return []; const P = app.figLayout(f).P; return (f.show || Object.keys(P)).filter(k => !(f.hide || []).includes(k)); }
let lab = 0, hid = 0, alt = 0, inside = 0;
for (const it of items) {
  const html = app.renderFig(it.f), texts = svgTexts(html).filter(t => t !== "Not to scale"), labs = labelsOf(it.f), names = namesShown(it.f);
  const missing = labs.concat(names, it.f.cap ? [it.f.cap] : []).filter(l => l !== "?" && !squash(it.text).includes(l.replace(/\s+/g, "")));
  const stray = texts.filter(t => !labs.includes(t) && !names.includes(t));
  if (!missing.length && !stray.length) lab++; else ok(false, `${it.name}: labels not in the text: ${missing.join(" | ")}; texts that are not labels: ${stray.join(" | ")}`);
  const a = app.figAlt(it.f);
  if (it.answer != null) {
    const given = numsIn(it.text), ans = numsIn(it.answer).filter(v => !given.includes(v)), shown = texts.concat(a).flatMap(numsIn);
    if (!ans.some(v => shown.includes(v))) hid++; else ok(false, `${it.name}: the answer ${it.answer} shows in the figure or its alt text`);
  }
  const aria = (html.match(/aria-label="([^"]*)"/) || [])[1], title = (html.match(/<title>([^<]*)<\/title>/) || [])[1];
  if (aria && aria.length > 20 && aria === title && /role="img"/.test(html) && unesc(aria) === a && labs.filter(l => l !== "?").every(l => a.includes(l))) alt++;
  else ok(false, `${it.name}: alt text missing or does not name every label (${aria})`);
  const vb = (html.match(/viewBox="([^"]+)"/) || [])[1].split(" ").map(Number), [x0, y0, w, hh] = vb;
  const coords = [...html.matchAll(/<(?:line|polygon|polyline)[^>]*>/g)].flatMap(m => [...m[0].matchAll(/(?:x1|x2|y1|y2|points)="([^"]+)"/g)].map(z => z[0][0] + "|" + z[1]));
  const outside = [];
  for (const c of coords) { const [kind, val] = c.split("|"); const nums = val.split(/[ ,]/).map(Number);
    nums.forEach((v, i) => { const isX = kind === "x" || (kind === "p" && i % 2 === 0); if (isX ? v < x0 - 0.5 || v > x0 + w + 0.5 : v < y0 - 0.5 || v > y0 + hh + 0.5) outside.push(v); }); }
  if (vb.every(Number.isFinite) && w > 60 && !/NaN|undefined|Infinity/.test(html) && !outside.length) inside++;
  else ok(false, `${it.name}: something outside the viewBox (${outside.slice(0, 4)}) or bad numbers`);
}
ok(lab === items.length, `every label (and shown point name, caption) appears in its question or card text, and every SVG text is a label (${lab}/${items.length})`);
ok(hid === geoQs.length, `the answer never appears in a figure or its alt text (${hid}/${geoQs.length})`);
ok(alt === items.length, `every figure has role="img" and alt text (aria-label = <title>) naming every label (${alt}/${items.length})`);
ok(inside === items.length, `every line and shape is inside the viewBox; no NaN (${inside}/${items.length})`);
ok(geoQs.every(q => { const html = app.renderFig(q.fig); return !labelsOf(q.fig).includes("?") || /class="fu"[^>]*>\?<\/text>/.test(html); }), "every “?” is drawn in the unknown style");
ok(app.renderFig(c132.figs[0]).includes('class="fu"') && /class="fu"[^>]*>θ</.test(app.renderFig(c132.figs[1])) && !/class="fu"[^>]*>θ</.test(app.renderFig(app.CHAPTERS.find(c => c.id === 13).concepts[0].figs[0])),
  "θ is coloured where it is to be found (Ch 13 C2) and plain where it is given (Ch 13 C1)");

// a labelled, ticked or arrowed side is a drawn line: its two ends and its midpoint lie on one stroke of the drawing
const onSeg = (p, s) => { const dx = s[1].x - s[0].x, dy = s[1].y - s[0].y, L2 = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((p.x - s[0].x) * dx + (p.y - s[0].y) * dy) / L2));
  return Math.hypot(s[0].x + t * dx - p.x, s[0].y + t * dy - p.y) < 0.6; };
const undrawn = [];
for (const it of items) { const r = app.geoDraw(it.f, 1), P = r.P;
  const keys = [...Object.keys(it.f.sides || {}).filter(k => !it.f.sides[k].dim && it.f.sides[k].l), ...Object.keys(it.f.ticks || {}), ...Object.keys(it.f.par || {})];
  for (const k of keys) { const a = P[k[0]], b = P[k[1]], m = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    if (!(r.C.segs || []).some(s => onSeg(a, s) && onSeg(b, s) && onSeg(m, s))) undrawn.push(`${it.name} ${k}`); } }
ok(!undrawn.length, `every labelled, ticked or arrowed side is drawn${undrawn.length ? " — not drawn: " + undrawn.join(", ") : ""}`);
ok(/data-seg="DE"/.test(app.renderFig(app.QBYID.get("9-0a8rkv2").fig)) && /data-seg="DE"/.test(app.renderFig(app.QBYID.get("9-1woqx6t").fig)), "9-0a8rkv2 and 9-1woqx6t: the parallel line DE is drawn");

// ---- 4. Roughly to scale, or "Not to scale"
const D = Math.PI / 180, dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const angAt = (P, k) => { const v = P[k[1]], a = P[k[0]], b = P[k[2]], u = { x: a.x - v.x, y: a.y - v.y }, w = { x: b.x - v.x, y: b.y - v.y };
  return Math.acos((u.x * w.x + u.y * w.y) / Math.hypot(u.x, u.y) / Math.hypot(w.x, w.y)) / D; };
const exprLabel = l => l.v == null && /[a-z]/.test(String(l.l).replace(/\b(cm|m)\b/g, "")) && !/^[a-zθ?]$/.test(String(l.l)) && l.u == null;
let scaleOk = 0; const nts = [];
for (const it of items) {
  const f = it.f, L = app.figLayout(f), P = L.P, html = app.renderFig(f), note = html.includes(">Not to scale<");
  const ratios = Object.entries(f.sides || {}).filter(([k, s]) => s.v != null).map(([k, s]) => dist(P[k[0]], P[k[1]]) / s.v);
  if (f.height && f.height.v) ratios.push(dist(P[f.height.from], P[f.height.foot]) / f.height.v);
  const tripairK = f.t === "tripair" && !f.k ? null : null;
  const lensOk = ratios.every(r => Math.abs(r / ratios[0] - 1) < 0.015);
  const angsOk = Object.entries(f.angs || {}).filter(([k, a]) => a.v != null && k.length === 3).every(([k, a]) => Math.abs(angAt(P, k) - a.v) < 1);
  const hasExpr = [f.sides, f.angs].some(o => Object.values(o || {}).some(exprLabel)) || (f.parts || []).some(exprLabel);
  if (note) nts.push(it.name);
  if (note ? (hasExpr || !lensOk || f.t === "tripair") : lensOk && angsOk && !hasExpr) scaleOk++;
  else ok(false, `${it.name}: lengths ${ratios.map(r => r.toFixed(3))}, angles ok ${angsOk}, expression labels ${hasExpr}, note ${note}`);
}
ok(scaleOk === items.length, `every figure is drawn to scale from its numbers (lengths within 1.5%, angles within 1°), or says “Not to scale” for a reason (${scaleOk}/${items.length})`);
ok(["7-1cp8zy3", "7-1b9o0j4", "7-09ovyyz", "9-1s4up4q", "9-0xjz7rq"].every(n => nts.includes(n)) && nts.length === 5,
  `“Not to scale” only on the 3 algebra-label figures and the 2 shadow pairs with a scale factor over 3.2 (${nts.join(", ")})`);
// a label's drawing value is the number printed in it (e.g. "8 cm" has v 8; "a = 10" has v 10)
const vBad = [];
for (const it of items) for (const o of [it.f.sides, it.f.angs, it.f.height ? { h: it.f.height } : null]) for (const k in o || {}) {
  const l = o[k]; if (l.v == null || !l.l) continue; const n = numsIn(l.l); if (n.length !== 1 || Math.abs(n[0] - l.v) > 1e-9) vBad.push(`${it.name} ${k} “${l.l}” v ${l.v}`); }
ok(!vBad.length, `every labelled value draws the number its label shows ${vBad.length ? "— " + vBad.slice(0, 3).join("; ") : ""}`);
// the SVG is the layout: every polygon of the drawing has the same shape as the layout's
let same = 0;
for (const q of geoQs) {
  const L = app.figLayout(q.fig), html = app.renderFig(q.fig), polys = [...html.matchAll(/<polygon points="([^"]+)" class="fs"/g)].map(m => m[1].split(" ").map(p => p.split(",").map(Number)));
  const want = L.polys.map(p => p.map(k => L.P[k]));
  const okp = polys.length === want.length && polys.every((pp, i) => { const ww = want[i]; const d0 = Math.hypot(pp[0][0] - pp[1][0], pp[0][1] - pp[1][1]) / dist(ww[0], ww[1]);
    return pp.every((p, j) => pp.every((r, k2) => Math.abs(Math.hypot(p[0] - r[0], p[1] - r[1]) - d0 * dist(ww[j], ww[k2])) < 0.6)); });
  if (okp) same++; else ok(false, `${q.id}: the drawn shape differs from the layout`);
}
ok(same === geoQs.length, `the drawn shapes match the layout (${same}/${geoQs.length})`);

// ---- 5. Proof and property figures show only what the question gives
const attrs = (id, a) => [...app.renderFig(app.QBYID.get(id).fig).matchAll(new RegExp(`data-${a}="([^"]+)"`, "g"))].map(m => m[1]);
const NOT = [
  ["7-1nvn0aq", "no right-angle mark (perpendicular diagonals are what is proved)", () => !attrs("7-1nvn0aq", "right").length && !attrs("7-1nvn0aq", "arc").length && !attrs("7-1nvn0aq", "ang").length],
  ["7-1nvn0aq", "only the rhombus's sides are ticked, not the diagonal parts", () => attrs("7-1nvn0aq", "tick").every(s => /^(AB|BC|CD|DA)$/.test(s))],
  ["7-0jq676x", "no marks on the diagonals (their equality is what is proved)", () => !attrs("7-0jq676x", "tick").length && attrs("7-0jq676x", "right").length === 4],
  ["7-1awk89c", "no angle marks and no diagonal (equal opposite angles are what is proved)", () => !attrs("7-1awk89c", "arc").length && !attrs("7-1awk89c", "ang").length && !attrs("7-1awk89c", "seg").length && !attrs("7-1awk89c", "tick").length],
  ["7-018res3", "only AB = CD and AB ∥ CD are marked (BC and AD are what is proved)", () => attrs("7-018res3", "par").every(s => /^(AB|DC)$/.test(s)) && attrs("7-018res3", "tick").every(s => /^(AB|DC)$/.test(s))],
  ["7-1nlbs3e", "AECF is dashed, with no parallel or equal marks on EC or AF", () => attrs("7-1nlbs3e", "par").every(s => /^(AB|DC|AD|BC)$/.test(s)) && attrs("7-1nlbs3e", "tick").every(s => /^(AE|EB|CF|FD)$/.test(s))],
  ["7-1vxgehh", "no right-angle mark where the diagonals cross (90° is the answer)", () => !attrs("7-1vxgehh", "right").length],
  ["7-1tixxs7", "no marks on the diagonals (their equality is the answer)", () => !attrs("7-1tixxs7", "tick").length],
  ["7-04jq400", "no lines of symmetry or diagonals drawn", () => !attrs("7-04jq400", "seg").length],
  ["7-06w4046", "no tick marks on the diagonal parts (the bisection is the answer)", () => !attrs("7-06w4046", "tick").length],
  ["7-1mjrxab", "no tick marks on the diagonal parts", () => !attrs("7-1mjrxab", "tick").length],
  ["7-078n7h1 / 7-1kyu6ej / 7-0qc9ldq", "no right-angle mark where the diagonals cross", () => ["7-078n7h1", "7-1kyu6ej", "7-0qc9ldq"].every(id => !attrs(id, "right").length)],
];
for (const [id, what, fn] of NOT) ok(fn(), `${id}: ${what}`);

// ---- 6. Step-2 rewordings
const NEW = { "7-0u4fvuw": "Which congruence test: right-angled triangles sharing a hypotenuse and one equal leg?",
  "7-1wgg6y2": "Which congruence test: two sides and the angle between them are equal?",
  "7-13at71l": "Which congruence test: all three pairs of matching sides are equal?",
  "7-1cp8zy3": "Two angles are supplementary and one is 38° larger than the other. Find the smaller angle.",
  "9-0a8rkv2": "In △ABC, D is on AB and E is on AC with DE ∥ BC. AD = 3, DB = 6 and DE = 5. Find BC.",
  "9-1woqx6t": "In △ABC, D is on AB and E is on AC with DE ∥ BC. AD = 4 and AB = 10. The area of △ADE is 8 cm². Find the area of △ABC.",
  "9-06npq6r": "A girl 1.6 m tall stands 4 m from a lamp post. The tip of her 1 m shadow is exactly at the tip of the lamp post's shadow. How tall is the lamp post?" };
for (const [id, old] of Object.entries(NEW)) {
  const q = app.QBYID.get(id);
  ok(q && q.idq === old && q.q !== old && q.id === q.ch + "-" + app.hashId(q.ch + "|" + old), `${id}: reworded, old text kept as idq, ID unchanged`);
  ok(numsIn(old).every(n => numsIn(q.q).includes(n)), `${id}: every number of the old text is still in the question`);
  ok(![`,q:"${old}"`, `{s:"${q.s}",q:"${old}"`, `"q":"${old}"`].some(t => h.includes(t)), `${id}: old text no longer used as question text`);
}
ok(all.filter(q => /diagram/i.test(q.q)).every(q => q.fig && q.fig.need === "R"), "every question that says “the diagram” has a REQUIRED figure (always shown)");
ok(geoQs.filter(q => q.fig.need === "H").every(q => !/diagram|shown|below|above/i.test(q.q)), "no HELPFUL question depends on its figure");

// ---- 7. Answers still checked both ways
const plainQs = geoQs.filter(q => !app.isProof(q) && q.a !== "proved");
ok(plainQs.every(q => [q.a, ...(q.alts || [])].every(x => app.isCorrect(x, q))), `stored answers pass (${plainQs.length})`);
ok(plainQs.every(q => !app.isCorrect("999", q) && !app.isCorrect("", q) && !app.isCorrect("XYZ", q)), "wrong answers fail");

// ---- 8. Practice cards
const pq = [app.QBYID.get("9-0a8rkv2"), app.QBYID.get("7-0w6f6d9"), app.QBYID.get("7-1nvn0aq")];
app.cq = pq; app.buildQuestions(); const ph = els.tabPractice.innerHTML;
ok(ph.includes(`<div class="q-text">${pq[0].q}</div><figure class="fig fig-svg"><svg`) && ph.includes(`<div class="q-text">${pq[1].q}</div><figure class="fig fig-svg" data-need="H"><svg`)
  && ph.includes(`<div class="q-text">${pq[2].q}</div><figure class="fig fig-svg"><svg`), "Practice: figures sit under the question text, on normal and proof cards (REQUIRED without data-need)");

console.log(`diagram step-2 tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
