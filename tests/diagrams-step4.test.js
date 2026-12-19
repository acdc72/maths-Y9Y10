// feature/diagrams-step4: solids and composite shapes (docs/diagram-audit.md 5.12).
// 1. the 21 questions (18 solids, 3 composite shapes) and the two Ch 16 Summary cards have a figure of the right type and
//    kind, REQUIRED only on 2-17akyuh, 16-08vbeb3 and the C1 concept figures;
// 2. every label is copied from the question (or card) text; the only exceptions are the unknown letters the owner chose
//    (s, r, h, d and "?") and "V = 72π cm³" on 16-1tu0954, whose "72π cm³" is in the text;
// 3. the answer appears in no label and not in the alt text; no label needs the last-resort spot;
// 4. the unknown: s on 16-0lpipgk, r on 16-1tu0954, h on 16-14kfffc, d on 16-14o3ouw, "?" on the 2-17akyuh stick, each in the
//    accent colour; nothing else is in the accent colour (and nothing at all on the cards);
// 5. hidden edges dashed, checked from the drawing itself: on a box, cube or prism the dashed edges are exactly the edges
//    at the one hidden corner, which lies inside the outline; on a cylinder, cone, sphere or hemisphere the dashed arc is
//    the back of its ellipse and the solid arc the front; the 2-17akyuh stick and a cone's height are dashed too;
// 6. radius, height and slant labels: each label's centre (or pointer start) is nearer its own line than any other line
//    of the figure (the engine's ink estimate here; tests/figure_labels_ui.py measures the real ink and every curve);
//    the radius label is by its radius line, a cone's height is a dashed perpendicular, a cylinder's or prism's height a
//    dimension line beside it, the slant height on the slant edge;
// 7. the hexagon: six equal sides with one tick each, and no line inside it (the six triangles are the method);
//    16-1f9k7jj: lawn shaded with the hole left white; 16-04f3ume: curved surface shaded; two-object figures: both solids
//    and an arrow, the water depth d in the tank;
// 8. alt text on every figure (role img, aria-label = title), naming every label; "Not to scale" exactly where a size had
//    to be made up (16-1raevxf, 16-1tu0954, 16-14kfffc, 16-14o3ouw, 1-05c3a3n);
// 9. 2-17akyuh: the 4.3 rewording, the old text as idq, the ID unchanged, every number kept, answers unchanged;
// 10. marking both ways for the 21 questions, and every answer unchanged from main;
// 11. deliberate faults, each caught by the checks above: the answer in a label, a radius label moved to the height line,
//    a hidden edge drawn solid, the hexagon's six triangles drawn, a missing alt text, the 2-17akyuh stick labelled with its
//    length, an unknown not in the accent colour, a cylinder's back arc drawn solid, a label not from the question;
//    from the PR #19 review: the 16-14o3ouw pointer drawn across the slant edge, the C1 card's A₁ back inside the shading,
//    the 16-14kfffc cylinder's radius pointer drawn across the height dimension line.
// 12. a pointer crosses no other stroke (a radius label's pointer may cross the curves round it); the C1 hole figure and
//    text name A₁ as the whole rectangle; 16-14o3ouw's height label is on its dashed line.
// Usage: node diagrams-step4.test.js [path/to/index.html]   (default: ../index.html)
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
    ";return{CHAPTERS,renderFig,figAlt,figCanvas,isCorrect,hashId};")(document, { getItem: () => null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" });
} catch (e) { console.log("FAIL the app script does not run: " + e.message); console.log("RESULT 0/1"); process.exit(1); }

const unesc = s => String(s).replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const plain = s => unesc(String(s).replace(/<[^>]+>/g, " "));
const squash = s => plain(s).replace(/\s+/g, "").replace(/−/g, "-").replace(/×/g, "x");
const attrs = t => Object.fromEntries([...t.matchAll(/([\w-]+)="([^"]*)"/g)].map(m => [m[1], unesc(m[2])]));
const tags = (html, name) => [...html.matchAll(new RegExp(`<${name}\\b[^>]*?/?>(?:([^<]*)</${name}>)?`, "g"))].map(m => Object.assign(attrs(m[0]), { _text: m[1] != null ? unesc(m[1]) : "" }));
const list = (a, n = 6) => a.length ? " — " + a.slice(0, n).join(" | ") + (a.length > n ? ` (+${a.length - n} more)` : "") : "";
const P = (x, y) => ({ x: +x, y: +y }), dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const dSeg = (p, a, b) => { const dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L)); return Math.hypot(a.x + t * dx - p.x, a.y + t * dy - p.y); };
const pathPts = d => { const n = (d.match(/-?[\d.]+/g) || []).map(Number), out = []; for (let i = 0; i + 1 < n.length; i += 2) out.push(P(n[i], n[i + 1])); return out; };
const nums = s => (plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").match(/\d+(?:\.\d+)?/g) || []).map(Number);
const CV = app.figCanvas();
const inkB = t => CV.ink(P(t.x, t.y), t._text, { anchor: t["text-anchor"], base: t["dominant-baseline"] });
const segSeg = (a, b, c, d) => { const o = (p, q, r) => (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x);
  if (o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0) return 0; return Math.min(dSeg(a, c, d), dSeg(b, c, d), dSeg(c, a, b), dSeg(d, a, b)); };
const segHitsBox = (p, q, b) => { const c = [P(b[0], b[1]), P(b[2], b[1]), P(b[2], b[3]), P(b[0], b[3])], inB = z => z.x > b[0] && z.x < b[2] && z.y > b[1] && z.y < b[3];
  return inB(p) || inB(q) || c.some((z, i) => segSeg(p, q, z, c[(i + 1) % 4]) === 0); };
const inkC = t => { const b = CV.ink(P(t.x, t.y), t._text, { anchor: t["text-anchor"], base: t["dominant-baseline"] }); return P((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); };

// ---- what each figure should be
const all = app.CHAPTERS.flatMap(c => c.questionPool.map(q => Object.assign({ chId: c.id }, q)));
const byId = id => all.find(q => q.id === id);
const EXPECT = {
  "16-1vmcgvw": ["solid", "cube"], "16-00x3vgj": ["solid", "cube"], "16-1s07agw": ["solid", "box"], "16-0vszacr": ["solid", "box"], "16-1d6d8m6": ["solid", "triprism"],
  "16-04f3ume": ["solid", "cyl"], "16-1i6e1h4": ["solid", "cyl"], "16-1raevxf": ["solid", "cyl"], "16-118ssbc": ["solid", "cyl"], "16-1tu0954": ["solid", "cyl"],
  "16-0lpipgk": ["solid", "cone"], "16-07go9cr": ["solid", "cone"], "16-0fzydhh": ["solid", "cone"], "16-14kfffc": ["solid", "pair", ["sphere", "cyl"]],
  "16-14o3ouw": ["solid", "pair", ["cone", "box"]], "16-1y0lpol": ["solid", "hemicyl"], "1-05c3a3n": ["solid", "box"], "2-17akyuh": ["solid", "cyl"],
  "16-08vbeb3": ["comp", "semi"], "16-1f9k7jj": ["comp", "hole"], "16-17jp8x4": ["comp", "hex"],
  // feature/y9-additions: three more Ch 16 solids (a triangular prism and two cylinders), HELPFUL, with the same per-figure checks
  "16-12thr6a": ["solid", "triprism"], "16-1jugmbq": ["solid", "cyl"], "16-1qo10ez": ["solid", "cyl"] };
const IDS = Object.keys(EXPECT), REQ = ["2-17akyuh", "16-08vbeb3"];
const UNKNOWN = { "16-0lpipgk": "s", "16-1tu0954": "r", "16-14kfffc": "h", "16-14o3ouw": "d", "2-17akyuh": "?" };
const NOTSCALE = ["16-1raevxf", "16-1tu0954", "16-14kfffc", "16-14o3ouw", "1-05c3a3n"];
const ANSWERS = { "16-1vmcgvw": "96", "16-00x3vgj": "13.5", "16-1s07agw": "108", "16-0vszacr": "60", "16-1d6d8m6": "120", "16-04f3ume": "80π", "16-1i6e1h4": "200π",
  "16-1raevxf": "2121", "16-118ssbc": "6280", "16-1tu0954": "3", "16-0lpipgk": "13", "16-07go9cr": "96π", "16-0fzydhh": "12π", "16-14kfffc": "4", "16-14o3ouw": "5.65",
  "16-1y0lpol": "504π", "1-05c3a3n": "x³+4x²", "2-17akyuh": "10.8", "16-08vbeb3": "69.8", "16-1f9k7jj": "211.7", "16-17jp8x4": "10.39",
  "16-12thr6a": "132", "16-1jugmbq": "80π", "16-1qo10ez": "456" };

// ---- the checks for one figure: returns a list of problems (empty = all good)
// ctx: { text (question or card text), answer (or null), unknown (letter or null), kind, notScale (true/false/null), card }
function check(html, ctx) {
  const pr = [], texts = tags(html, "text"), lines = tags(html, "line"), paths = tags(html, "path"), polys = tags(html, "polygon");
  const svg = (html.match(/<svg\b[^>]*>/) || [""])[0], sa = attrs(svg), title = ((html.match(/<title>([^<]*)<\/title>/) || [])[1] || "");
  const labs = texts.filter(t => t.class !== "fn"), alt = unesc(sa["aria-label"] || "");
  // alt text (8)
  if (sa.role !== "img" || !alt || unesc(title) !== alt) pr.push("no alt text (role img, aria-label equal to the title)");
  labs.forEach(t => { if (!alt.includes(t._text)) pr.push(`alt text does not name the label "${t._text}"`); });
  // labels copied from the text (2)
  const T = squash(ctx.text);
  labs.forEach(t => { const s = squash(t._text); if (t._text === ctx.unknown) return; if (t["data-role"] === "note" && T.includes(squash(t._text.replace(/^V\s*=\s*/, "")))) return;
    if (!T.includes(s)) pr.push(`label "${t._text}" is not in the text`); });
  // the answer nowhere (3)
  if (ctx.answer != null) { const a = squash(ctx.answer), an = nums(ctx.answer);
    labs.forEach(t => { const s = squash(t._text); if (s === a || (an.length === 1 && /^\d/.test(a) && nums(t._text).includes(an[0]) && !/[a-z]/i.test(a.replace(/π|cm|m/g, "")))) pr.push(`label "${t._text}" gives the answer ${ctx.answer}`); });
    if (an.length === 1 && /^[\d.]+π?$/.test(a) && nums(alt).includes(an[0]) && !nums(ctx.text).includes(an[0])) pr.push(`alt text gives the answer ${ctx.answer}`);
    if (!/^\d/.test(a) && squash(alt).includes(a)) pr.push(`alt text gives the answer ${ctx.answer}`); }
  if (/data-fb/.test(html)) pr.push("a label needed the last-resort spot");
  // the unknown in the accent colour, nothing else (4)
  const fu = labs.filter(t => /\bfu\b/.test(t.class)).map(t => t._text);
  if (ctx.unknown) { if (!labs.some(t => t._text === ctx.unknown)) pr.push(`the unknown "${ctx.unknown}" is not shown`); if (fu.join() !== ctx.unknown) pr.push(`accent colour on [${fu}] (should be only "${ctx.unknown}")`); }
  else if (fu.length) pr.push(`accent colour on [${fu}] but this figure has no unknown to mark`);
  // "Not to scale" (8)
  if (ctx.notScale != null && /Not to scale/.test(html) !== ctx.notScale) pr.push(ctx.notScale ? 'no "Not to scale" note' : '"Not to scale" on a figure drawn to scale');
  // hidden edges dashed, from the drawing (5)
  const edges = lines.filter(l => /\bf[sd]\b/.test(l.class) && !l["data-dim"] && !l["data-stick"] && !l["data-hline"] && !l["data-r"] && !l["data-wl"] && !l["data-ptrline"] && !l["data-join"] && !l["data-arrow"]);
  const kinds = ctx.kind === "pair" ? ctx.items : [ctx.kind];
  if (kinds.some(k => ["box", "cube", "triprism"].includes(k))) {
    const ends = l => [P(l.x1, l.y1), P(l.x2, l.y2)], dashed = edges.filter(l => /\bfd\b/.test(l.class)), solid = edges.filter(l => /\bfs\b/.test(l.class));
    const pts = edges.flatMap(ends), hull = (() => { const s = pts.slice().sort((a, b) => a.x - b.x || a.y - b.y), cr = (o, a, b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x), lo = [], up = [];
      s.forEach(p => { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }); s.slice().reverse().forEach(p => { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); });
      return lo.slice(0, -1).concat(up.slice(0, -1)); })();
    const inside = p => hull.every((a, i) => { const b = hull[(i + 1) % hull.length]; return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x) > 1; });
    const nPoly = kinds.filter(k => ["box", "cube", "triprism"].includes(k)).length;
    if (dashed.length !== 3 * nPoly) pr.push(`${dashed.length} dashed edges on the prism (should be 3, the edges at its hidden corner)`);
    else { const c = ends(dashed[0]).find(p => dashed.every(l => ends(l).some(q => dist(p, q) < 0.2)));
      if (!c) pr.push("the dashed edges do not meet at one hidden corner");
      else { if (ctx.kind !== "pair" && !inside(c)) pr.push("the corner where the dashed edges meet is not inside the outline (it would be seen)");
        if (solid.some(l => ends(l).some(q => dist(c, q) < 0.2))) pr.push("a solid edge runs to the hidden corner (it should be dashed)"); } }
    if (ctx.kind !== "pair") solid.forEach(l => { if (ends(l).every(p => inside(p))) pr.push("a solid edge lies wholly inside the outline (a hidden edge drawn solid)"); });
  }
  if (kinds.some(k => ["cyl", "cone", "sphere", "hemicyl"].includes(k))) {
    const dArc = paths.filter(p => /\bfd\b/.test(p.class)), sArc = paths.filter(p => /\bf[sa]\b/.test(p.class));
    if (!dArc.length) pr.push("no dashed back arc (the hidden half of the base ellipse is drawn solid or missing)");
    dArc.forEach(p => { const q = pathPts(p.d), cy = (Math.min(...q.map(z => z.y)) + Math.max(...q.map(z => z.y))) / 2, left = q[0], right = q[q.length - 1];
      // a back arc bulges upwards (towards the back) from the line between its ends
      if (!(Math.min(...q.map(z => z.y)) < Math.min(left.y, right.y) - 2)) pr.push("a dashed arc is not the back of its ellipse"); });
    // the solid arc of each bottom ellipse goes down (to the front) from its ends
    const fronts = sArc.filter(p => { const q = pathPts(p.d); return q.length > 4 && Math.max(...q.map(z => z.y)) > Math.max(q[0].y, q[q.length - 1].y) + 2 && dist(q[0], q[q.length - 1]) > 4; });
    if (fronts.length < dArc.length) pr.push("a base ellipse has no solid front arc");
    // a dashed back arc must not be also drawn solid over the same points
    dArc.forEach(p => { const q = pathPts(p.d), mid = q[Math.floor(q.length / 2)]; if (sArc.some(s => pathPts(s.d).some(z => dist(z, mid) < 0.6))) pr.push("the back arc is also drawn solid"); });
  }
  // radius, height and slant labels (6)
  const own = t => { const o = (t["data-own"] || "").split(" ").map(Number); return [P(o[0], o[1]), P(o[2], o[3])]; };
  const others = lines.filter(l => !/\bfa\b/.test(l.class) && Math.hypot(l.x2 - l.x1, l.y2 - l.y1) > 12 || l["data-arrow"]).map(l => [P(l.x1, l.y1), P(l.x2, l.y2)]);
  labs.filter(t => t["data-own"]).forEach(t => { const [a, b] = own(t), c = t["data-ptr"] ? P(...t["data-ptr"].split(" ")) : inkC(t), dO = dSeg(c, a, b);
    const segsAll = [...lines.map(l => [P(l.x1, l.y1), P(l.x2, l.y2)]), ...polys.flatMap(pg => { const v = pathPts(pg.points); return v.map((p, i) => [p, v[(i + 1) % v.length]]); })];
    // its own line: one stroke from a to b, or (a label written on its line, 5.12) two pieces of the line a–b, broken round the label
    const pcs = segsAll.filter(([p, q]) => dSeg(p, a, b) < 0.2 && dSeg(q, a, b) < 0.2), whole = segsAll.some(([p, q]) => (dist(p, a) < 0.2 && dist(q, b) < 0.2) || (dist(p, b) < 0.2 && dist(q, a) < 0.2));
    const broken = !whole && pcs.some(([p, q]) => dist(p, a) < 0.2 || dist(q, a) < 0.2) && pcs.some(([p, q]) => dist(p, b) < 0.2 || dist(q, b) < 0.2);
    if (!whole && !broken) pr.push(`label "${t._text}" has no line of its own`);
    if (broken) { const bx = inkB(t), arcs = paths.filter(p => !p["data-shade"] && !p["data-curved"] && !p["data-water"]).flatMap(p => { const v = pathPts(p.d); return v.slice(1).map((q, i) => [v[i], q]); });
      if ([...segsAll, ...arcs].some(([p, q]) => segHitsBox(p, q, bx))) pr.push(`label "${t._text}" on its line is crossed by a stroke (the line must be broken round it)`); }
    const near = others.filter(([p, q]) => !((dist(p, a) < 0.2 && dist(q, b) < 0.2) || (dist(p, b) < 0.2 && dist(q, a) < 0.2))).map(([p, q]) => dSeg(c, p, q)).filter(d => d <= dO);
    if (near.length) pr.push(`label "${t._text}" is ${dO.toFixed(1)} from its own line but ${Math.min(...near).toFixed(1)} from another`); });
  labs.filter(t => t["data-role"] === "r").forEach(t => { const [a, b] = own(t); if (!lines.some(l => l["data-r"] && ((dist(P(l.x1, l.y1), a) < 0.2 && dist(P(l.x2, l.y2), b) < 0.2)))) pr.push(`radius label "${t._text}" is not by its radius line`); });
  labs.filter(t => t["data-role"] === "h").forEach(t => { const [a, b] = own(t), L = lines.find(l => dist(P(l.x1, l.y1), a) < 0.2 && dist(P(l.x2, l.y2), b) < 0.2)
      || lines.find(l => l["data-hline"] && dSeg(P(l.x1, l.y1), a, b) < 0.2 && dSeg(P(l.x2, l.y2), a, b) < 0.2) || {};
    const cone = kinds.includes("cone") && L["data-hline"], dimL = L["data-dim"], tri = kinds.includes("triprism") && /\bfs\b/.test(L.class || "");
    if (!(cone && /\bfd\b/.test(L.class)) && !dimL && !tri) pr.push(`height label "${t._text}" is not on a dashed perpendicular (cone) or a dimension line`); });
  labs.filter(t => t["data-role"] === "s").forEach(t => { const [a, b] = own(t); if (!lines.some(l => l["data-slant"] && dist(P(l.x1, l.y1), a) < 0.2 && dist(P(l.x2, l.y2), b) < 0.2) && ctx.kind !== "hex") pr.push(`slant label "${t._text}" is not on the slant edge`); });
  // nothing drawn outside the viewBox
  const vb = (sa.viewBox || "0 0 0 0").split(" ").map(Number), inVB = p => p.x >= vb[0] - 0.5 && p.y >= vb[1] - 0.5 && p.x <= vb[0] + vb[2] + 0.5 && p.y <= vb[1] + vb[3] + 0.5;
  if (![...lines.flatMap(l => [P(l.x1, l.y1), P(l.x2, l.y2)]), ...paths.flatMap(p => pathPts(p.d))].every(inVB)) pr.push("a line is drawn outside the viewBox");
  // a pointer crosses no other stroke (PR #19 review). The one exception: a radius label's pointer may cross curves (the rim,
  // the equator, a circle outline) round a radius too small for its label; never a straight edge
  lines.filter(l => l["data-ptrline"]).forEach(pl => { const a = P(pl.x1, pl.y1), b = P(pl.x2, pl.y2), t = labs.find(t => t["data-ptr"] && dist(P(...t["data-ptr"].split(" ")), a) < 0.2) || {};
    const [oa, ob] = t["data-own"] ? own(t) : [P(1e9, 1e9), P(1e9, 1e9)], onOwn = z => dSeg(z, oa, ob) < 0.8;
    const strokes = [...lines.filter(l => l !== pl && !l["data-ptrline"] && !l["data-tick"]).map(l => ({ c: 0, s: [[P(l.x1, l.y1), P(l.x2, l.y2)]] })),
      ...polys.map(pg => { const v = pathPts(pg.points); return { c: 0, s: v.map((p, i) => [p, v[(i + 1) % v.length]]) }; }),
      ...paths.filter(p => !/\bfsh\b/.test(p.class)).map(p => { const v = pathPts(p.d); return { c: 1, s: v.slice(1).map((q, i) => [v[i], q]) }; })];
    const hit = strokes.find(st => !(st.c && t["data-role"] === "r") && st.s.some(([p, q]) => !(onOwn(p) && onOwn(q)) && segSeg(a, b, p, q) < 1));
    if (hit) pr.push(`the pointer of "${t._text}" crosses another stroke`); });
  // a shape with a hole: no label but the hole's sits in the shading, so the figure cannot read "A₁ = shaded area"
  // (PR #19 review); the whole rectangle's label (role whole) sits outside it with a pointer to the outline
  if (ctx.kind === "hole") { const sh = paths.find(p => p["data-shade"]), ho = paths.find(p => p["data-hole"]);
    if (sh && ho) { const v = pathPts(sh.d), hv = pathPts(ho.d), x0 = Math.min(...v.map(p => p.x)), x1 = Math.max(...v.map(p => p.x)), y0 = Math.min(...v.map(p => p.y)), y1 = Math.max(...v.map(p => p.y));
      const hc = P(hv.reduce((a, p) => a + p.x, 0) / hv.length, hv.reduce((a, p) => a + p.y, 0) / hv.length), hr = Math.max(...hv.map(p => dist(p, hc)));
      labs.filter(t => ["part", "whole"].includes(t["data-role"])).forEach(t => { const c = inkC(t), inRect = c.x > x0 && c.x < x1 && c.y > y0 && c.y < y1, inHole = dist(c, hc) < hr;
        if (inRect && !inHole) pr.push(`"${t._text}" is inside the shading (it would read as the shaded area)`);
        if (t["data-role"] === "whole" && (inRect || !t["data-ptr"])) pr.push(`"${t._text}" (the whole rectangle) is not outside it with a pointer to the outline`); }); } }
  // the hexagon (7)
  if (ctx.kind === "hex") { const pg = polys.find(p => /\bfs\b/.test(p.class)), v = pg ? pathPts(pg.points) : [];
    if (v.length !== 6) pr.push("the hexagon is not one six-sided outline");
    else { const sides = v.map((p, i) => dist(p, v[(i + 1) % 6])); if (Math.max(...sides) - Math.min(...sides) > 0.5) pr.push("the hexagon's sides are not equal");
      const cen = P(v.reduce((s, p) => s + p.x, 0) / 6, v.reduce((s, p) => s + p.y, 0) / 6), R = dist(cen, v[0]);
      const ticks = lines.filter(l => l["data-tick"]); if (ticks.length !== 6 || new Set(ticks.map(l => l["data-tick"])).size !== 6) pr.push(`${ticks.length} side ticks (should be one on each of the 6 sides)`);
      const inner = [...lines.filter(l => !l["data-tick"] && !l["data-ptrline"]), ...paths].filter(l => (l.d ? pathPts(l.d) : [P(l.x1, l.y1), P(l.x2, l.y2)]).some(p => dist(p, cen) < R * 0.8));
      if (inner.length) pr.push(`${inner.length} line(s) inside the hexagon (the six triangles are the method; do not draw them)`); } }
  return pr;
}
const ctxQ = q => ({ text: q.q, answer: q.a, unknown: UNKNOWN[q.id] || null, kind: q.fig.kind, items: (q.fig.items || []).map(g => g.kind), notScale: NOTSCALE.includes(q.id) });

// ---- 1. the questions and their figures
const Q = IDS.map(byId);
ok(Q.every(Boolean), `all 24 questions are in the app (${Q.filter(Boolean).length})` + list(IDS.filter(i => !byId(i))));
const wrongT = IDS.filter(i => { const q = byId(i), e = EXPECT[i]; return !q || !q.fig || q.fig.t !== e[0] || q.fig.kind !== e[1] || (e[2] && (q.fig.items || []).map(g => g.kind).join() !== e[2].join()); });
ok(!wrongT.length, "every one has a figure of the right type: 19 solids in Ch 16 and the Ch 1 and Ch 2 solids (t: solid), 3 composite shapes (t: comp)" + list(wrongT));
if (wrongT.length || !Q.every(Boolean)) { console.log("RESULT " + pass + "/" + (pass + fail)); process.exit(1); }  // nothing more to check without the figures
ok(Q.filter(q => q.chId === 16).length === 22 && byId("1-05c3a3n").chId === 1 && byId("2-17akyuh").chId === 2, "22 in Ch 16, 1-05c3a3n in Ch 1, 2-17akyuh in Ch 2");
const needBad = IDS.filter(i => (byId(i).fig.need === "R") !== REQ.includes(i) || !["R", "H"].includes(byId(i).fig.need));
ok(!needBad.length, "REQUIRED only on 2-17akyuh and 16-08vbeb3; the other 22 HELPFUL" + list(needBad));
const newSolids = all.filter(q => q.fig && ["solid", "comp"].includes(q.fig.t)).map(q => q.id).filter(i => !IDS.includes(i));
ok(!newSolids.length, "no other question has a solid or composite figure (the assessment bank and the NO questions are later)" + list(newSolids));
const htmlQ = Object.fromEntries(Q.map(q => [q.id, app.renderFig(q.fig)]));
IDS.forEach(id => { const q = byId(id), pr = check(htmlQ[id], ctxQ(q)); ok(!pr.length, `${id}: ${q.fig.kind}${q.fig.items ? " (" + q.fig.items.map(g => g.kind).join(" → ") + ")" : ""}: labels from the text, no answer, unknown, hidden edges, labels by their own line, alt text` + list(pr, 8)); });
ok(IDS.every(id => new RegExp(`data-need="H"`).test(htmlQ[id]) === !REQ.includes(id)), "the figure carries data-need=\"H\" exactly when HELPFUL (so Show diagrams off hides it)");
ok(IDS.every(id => /^<figure class="fig fig-svg/.test(htmlQ[id]) && /data-(solid|comp)="/.test(htmlQ[id])), "every figure is an SVG figure tagged with its kind");

// ---- specific figures
const H = id => htmlQ[id], T = (id, f) => tags(H(id), "text").filter(f);
const unk = Object.entries(UNKNOWN).filter(([id, l]) => !T(id, t => t._text === l && /\bfu\b/.test(t.class)).length);
ok(!unk.length, 'the unknowns are the question\'s own letters in the accent colour: s (16-0lpipgk), r (16-1tu0954), h (16-14kfffc), d (16-14o3ouw), "?" (2-17akyuh)' + list(unk.map(u => u[0])));
ok(T("16-0lpipgk", t => t._text === "s" && t["data-role"] === "s").length === 1 && T("16-07go9cr", t => t._text === "10 cm" && t["data-role"] === "s").length === 1, "slant heights sit on the slant edge (s on 16-0lpipgk, 10 cm on 16-07go9cr)");
ok(T("16-1tu0954", t => t._text === "r" && t["data-role"] === "r").length === 1 && T("16-14kfffc", t => t._text === "h" && t["data-role"] === "h").length === 1 && T("16-14o3ouw", t => t._text === "d" && t["data-role"] === "water").length === 1,
  "r is the radius label (16-1tu0954), h the cylinder's height (16-14kfffc), d the water depth in the tank (16-14o3ouw)");
ok(T("16-1tu0954", t => t._text === "V = 72π cm³" && t["data-role"] === "note").length === 1, '16-1tu0954: "V = 72π cm³" is written beside the cylinder');
ok(/data-curved="1"/.test(H("16-04f3ume")) && /class="fsh"[^>]*data-curved/.test(H("16-04f3ume")) && !/data-curved/.test(H("16-1i6e1h4")), "16-04f3ume: the curved surface is shaded lightly (and only there)");
ok(/fill-rule="evenodd" data-shade="1"/.test(H("16-1f9k7jj")) && /data-hole="1"/.test(H("16-1f9k7jj")), "16-1f9k7jj: the lawn is shaded and the circular hole left white (even-odd fill), with its outline drawn");
ok(/data-join="1"/.test(H("16-08vbeb3")) && /data-semi="1"/.test(H("16-08vbeb3")) && T("16-08vbeb3", () => true).map(t => t._text).sort().join() === "12 cm,5 cm", "16-08vbeb3: a 12 × 5 rectangle with a semicircle on one 5 cm end (the join dashed), labels 12 cm and 5 cm only");
ok(["16-14kfffc", "16-14o3ouw"].every(id => (H(id).match(/data-arrow="1"/g) || []).length === 1), "two-object figures: both solids side by side with one arrow between them");
ok(/data-water="1"/.test(H("16-14o3ouw")) && tags(H("16-14o3ouw"), "line").some(l => l["data-dim"]), "16-14o3ouw: water shaded in the tank, its depth d on a dimension line");
ok(["16-0lpipgk", "16-0fzydhh"].every(id => tags(H(id), "line").some(l => l["data-hline"] && /\bfd\b/.test(l.class))) && !tags(H("16-07go9cr"), "line").some(l => l["data-hline"]),
  "a cone's height is a dashed perpendicular when the question gives it (16-0lpipgk, 16-0fzydhh), and not drawn when it does not (16-07go9cr)");
ok(["16-04f3ume", "16-1i6e1h4", "16-118ssbc", "16-1tu0954", "2-17akyuh", "16-1y0lpol", "16-1s07agw"].every(id => T(id, t => t["data-role"] === "h").every(t => tags(H(id), "line").some(l => l["data-dim"] && l["data-dim"] && t["data-own"].startsWith(Number(l.x1).toFixed(1))))),
  "a cylinder's or prism's height is on a dimension line beside it");
const radius = IDS.flatMap(id => T(id, t => t["data-role"] === "r").map(t => id));
ok(radius.length === 16, `all 16 radius labels in the 24 questions are tagged; every radius label is tagged and checked against its own radius line (${radius.length})`);
const notes = IDS.filter(id => /Not to scale/.test(H(id)));
ok(notes.sort().join() === NOTSCALE.slice().sort().join(), `"Not to scale" on exactly ${NOTSCALE.join(", ")} (a size made up, or 16-1raevxf: 30 cm deep against a 1.5 m radius)` + list(notes));

// ---- 9. 2-17akyuh rewording
const jar = byId("2-17akyuh"), OLD = "A cylindrical jar has base radius 3 cm and height 9 cm. Find the length of the longest straight stick that fits inside, correct to 1 decimal place.";
ok(jar.q === "A cylindrical jar has base radius 3 cm and height 9 cm. Find the length of the longest straight stick (dashed) that fits inside, correct to 1 decimal place.", '2-17akyuh: reworded as in 4.3 ("the longest straight stick (dashed)")');
ok(jar.idq === OLD && jar.id === "2-" + app.hashId("2|" + OLD), "2-17akyuh: the old text is kept as idq, so the ID (and saved progress) does not change");
ok(nums(OLD).join() === nums(jar.q).join(), `2-17akyuh: every number kept (${nums(jar.q).join(", ")})`);
ok(!h.includes(`"q":"${OLD}"`), "2-17akyuh: the old wording is no longer used as question text");
const stick = tags(H("2-17akyuh"), "line").find(l => l["data-stick"]), st = stick ? [P(stick.x1, stick.y1), P(stick.x2, stick.y2)] : null;
ok(stick && /\bfd\b/.test(stick.class) && st[0].y > st[1].y && st[0].x < st[1].x && T("2-17akyuh", t => t._text === "?" && t["data-role"] === "stick" && /\bfu\b/.test(t.class)).length === 1,
  '2-17akyuh: a dashed stick from a bottom edge up to the opposite top edge, labelled "?" in the accent colour');
ok(jar.fig.need === "R" && /Find/.test(jar.q), "2-17akyuh: the figure is REQUIRED (the question refers to the dashed stick)");

// ---- 10. answers unchanged, marking both ways
const ansBad = IDS.filter(id => byId(id).a !== ANSWERS[id]);
ok(!ansBad.length, "every answer is unchanged (as recomputed by sympy_check.py and sympy_new_bank.py)" + list(ansBad));
const notAcc = Q.flatMap(q => [q.a, ...(q.alts || [])].filter(z => !app.isCorrect(z, q)).map(z => `${q.id} rejects "${z}"`));
ok(!notAcc.length, "every answer and alternative is accepted" + list(notAcc));
const wr = q => { const n = parseFloat(q.a); if (!isNaN(n) && /^[\d.]+$/.test(q.a)) return [String(n + 1), String(n * 2), String(Math.round(n / 2))]; if (/π$/.test(q.a)) { const k = parseFloat(q.a); return [`${k * 2}π`, `${k}`, `${k + 1}π`]; } return ["x³+4x", "x²+4x", "4x³"]; };
const accW = Q.flatMap(q => wr(q).filter(z => app.isCorrect(z, q)).map(z => `${q.id} accepts "${z}"`));
ok(!accW.length, `wrong answers are rejected (${Q.reduce((s, q) => s + wr(q).length, 0)} tried)` + list(accW));

// ---- cards
const c16 = app.CHAPTERS.find(c => c.id === 16).concepts, C1 = c16.find(k => k.title === "Area of composite shapes"), C2 = c16.find(k => k.title === "Surface area & volume of solids");
ok(C1 && C1.figs && C1.figs.length === 3 && /<!--fig0-->/.test(C1.detail) && /<!--fig1-->/.test(C1.detail) && /<!--fig2-->/.test(C1.detail), 'C1 "Area of composite shapes": two concept figures and the worked example figure');
ok(C1.figs[0].kind === "split" && C1.figs[1].kind === "hole" && C1.figs[0].need === "R" && C1.figs[1].need === "R", "C1: a shape split into parts (add) and a shape with a hole (subtract), both REQUIRED");
ok(C1.figs[2].kind === "semi" && C1.figs[2].on === "top" && C1.figs[2].w.v === 8 && C1.figs[2].h.v === 5 && C1.figs[2].r.v === 4 && C1.figs[2].need === "H", "C1 worked example: rectangle 8 × 5 with a semicircle of radius 4 on the 8 side (HELPFUL)");
ok(C2 && C2.figs && C2.figs.length === 5 && [0, 1, 2, 3, 4].every(i => new RegExp(`<!--fig${i}-->`).test(C2.detail)), 'C2 "Surface area & volume of solids": four solids and the worked example figure');
ok(C2.figs.slice(0, 4).map(f => f.kind).join() === "triprism,cyl,sphere,cone" && C2.figs.slice(0, 4).map(f => f.cap).join() === "Prism,Cylinder,Sphere,Cone" && C2.figs.every(f => f.need === "H"), "C2: prism, cylinder, sphere and cone, captioned, HELPFUL");
const c2l = C2.figs.slice(0, 4).map(f => tags(app.renderFig(f), "text").filter(t => t.class !== "fn").map(t => t._text).sort().join(""));
ok(c2l.join("|") === "Ah|hr|r|hr", `C2: r and h marked on the cylinder and cone, r on the sphere, A and h on the prism (${c2l.join(" | ")})`);
ok(C2.figs[4].kind === "cyl" && C2.figs[4].r.v === 3 && C2.figs[4].h.v === 10, "C2 worked example: cylinder r = 3, h = 10, drawn to scale");
const cardCk = [...C1.figs.map((f, i) => [`C1 fig ${i}`, f, C1]), ...C2.figs.map((f, i) => [`C2 fig ${i}`, f, C2])].map(([n, f, k]) =>
  [n, check(app.renderFig(f), { text: k.title + " " + k.summary + " " + k.detail, answer: null, unknown: null, kind: f.kind, items: [], notScale: false, card: true })]);
cardCk.forEach(([n, pr]) => ok(!pr.length, `${n}: labels from the card text, nothing in the accent colour, hidden edges dashed, labels by their own line, alt text, drawn to scale` + list(pr, 8)));
ok([...C1.figs, ...C2.figs].every(f => !f.cap || squash(C1.detail + C2.detail).includes(squash(f.cap))), "every card caption is in the card text");

// ---- 11. deliberate faults: each must be caught by check()
const sub = (s, a, b) => { if (!s.includes(a)) throw new Error("fault set-up: not found: " + a.slice(0, 60)); return s.replace(a, b); };
const tagOf = (html, f) => (html.match(/<text\b[^>]*>[^<]*<\/text>/g) || []).find(f);
const faults = [
  ["the answer put in a label (16-0lpipgk: s → 13 cm)", /gives the answer/, "16-0lpipgk", s => s.replace(/(<text[^>]*class="fu"[^>]*>)s</, "$1" + "13 cm<")],
  ["a radius label moved to the height line (16-0lpipgk)", /"5 cm" is [\d.]+ from its own line but/, "16-0lpipgk", s => { const t = tagOf(s, x => /data-role="r"/.test(x)), hl = tags(s, "line").find(l => l["data-hline"]), m = P((+hl.x1 + +hl.x2) / 2 - 26, (+hl.y1 + +hl.y2) / 2);
    return sub(s, t, t.replace(/ x="[^"]*" y="[^"]*"/, ` x="${m.x.toFixed(1)}" y="${m.y.toFixed(1)}"`)); }],
  ["a hidden edge drawn solid (16-1s07agw)", /dashed edges|hidden corner|wholly inside/, "16-1s07agw", s => s.replace(/class="fd" data-hid="1"/, 'class="fs"')],
  ["the hexagon's six triangles drawn (16-17jp8x4)", /inside the hexagon/, "16-17jp8x4", s => { const v = pathPts(tags(s, "polygon").find(p => /\bfs\b/.test(p.class)).points), c = P(v.reduce((a, p) => a + p.x, 0) / 6, v.reduce((a, p) => a + p.y, 0) / 6);
    return s.replace("</svg>", v.map(p => `<line x1="${c.x}" y1="${c.y}" x2="${p.x}" y2="${p.y}" class="fa"/>`).join("") + "</svg>"); }],
  ["a missing alt text (16-118ssbc)", /^no alt text/, "16-118ssbc", s => s.replace(/ role="img" aria-label="[^"]*"/, "").replace(/<title>[^<]*<\/title>/, "")],
  ["the 2-17akyuh stick labelled with its length", /gives the answer/, "2-17akyuh", s => s.replace(/(<text[^>]*data-role="stick"[^>]*>)\?</, "$1" + "10.8 cm<")],
  ["an unknown not in the accent colour (16-14kfffc: h)", /accent colour/, "16-14kfffc", s => s.replace(/class="fu"([^>]*>)h</, 'class="fl"$1h<')],
  ["a cylinder's back arc drawn solid (16-1i6e1h4)", /dashed back arc/, "16-1i6e1h4", s => s.replace(/class="fd" data-hid="1"/, 'class="fs"')],
  ["a label not from the question (16-1s07agw: 3 cm → 3.5 cm)", /"3.5 cm" is not in the text/, "16-1s07agw", s => s.replace(/>3 cm</, ">3.5 cm<")],
];
faults.forEach(([name, why, id, f]) => { let pr; try { pr = check(f(H(id)), ctxQ(byId(id))); } catch (e) { pr = null; console.log("  " + e.message); }
  const hit = pr ? pr.filter(m => why.test(m)) : [];
  ok(hit.length > 0, `deliberate fault caught for the right reason: ${name}` + (hit.length ? list(hit, 1) : pr ? " — only: " + list(pr, 3) : " (could not set up)")); });
// two more from the PR #19 review: a pointer drawn across the slant edge, and the C1 card's A₁ back inside the shading
{ const s0 = H("16-14o3ouw"), t = tagOf(s0, x => /data-role="h"/.test(x)), hl = tags(s0, "line").filter(l => l["data-hline"]), sl = tags(s0, "line").find(l => l["data-slant"]);
  let pr = null; if (t && hl.length && sl) { const st = P(+hl[0].x1, (+hl[0].y1 + +hl[hl.length - 1].y2) / 2), y = st.y, sx = +sl.x1 + (+sl.x2 - +sl.x1) * (y - +sl.y1) / (+sl.y2 - +sl.y1), end = P(sx + 30, y);
    const bad = sub(s0, t, `<line x1="${st.x}" y1="${y}" x2="${end.x}" y2="${y}" class="fa" data-ptrline="1"/>` + t.replace(/ x="[^"]*" y="[^"]*"/, ` x="${end.x + 26}" y="${y}"`).replace(/data-role="h"/, `data-ptr="${st.x} ${y}" data-role="h"`));
    pr = check(bad, ctxQ(byId("16-14o3ouw"))); }
  const hit = pr ? pr.filter(m => /pointer of "20 cm" crosses another stroke/.test(m)) : [];
  ok(hit.length > 0, "deliberate fault caught for the right reason: the 16-14o3ouw pointer drawn across the slant edge" + (hit.length ? list(hit, 1) : pr ? " — only: " + list(pr, 3) : " (could not set up)")); }
{ const f = Object.assign({}, C1.figs[1]), A = f.outA; delete f.outA; f.inA = A;
  const pr = A ? check(app.renderFig(f), { text: C1.title + " " + C1.summary + " " + C1.detail, answer: null, unknown: null, kind: "hole", items: [], notScale: false, card: true }) : null;
  const hit = pr ? pr.filter(m => /"A₁" is inside the shading/.test(m)) : [];
  ok(hit.length > 0, "deliberate fault caught for the right reason: the C1 card's A₁ back inside the shading" + (hit.length ? list(hit, 1) : pr ? " — only: " + list(pr, 3) : " (could not set up)")); }
// a radius pointer may cross curves, never a straight line: the cylinder's "3 cm" pointer in 16-14kfffc redrawn across the
// height dimension line (owner, PR #19 approval)
{ const s0 = H("16-14kfffc"), rs = tags(s0, "text").filter(x => x["data-role"] === "r" && x["data-ptr"]), dim = tags(s0, "line").find(l => l["data-dim"]);
  let pr = null; if (rs.length === 2 && dim) { const t = rs.sort((a, b) => +a["data-ptr"].split(" ")[0] - +b["data-ptr"].split(" ")[0])[1], st = P(...t["data-ptr"].split(" "));
    const pl = (s0.match(/<line\b[^>]*data-ptrline="1"[^>]*>/g) || []).find(x => { const a = attrs(x); return dist(P(a.x1, a.y1), st) < 0.2; });
    const end = P(Math.max(+dim.x1, +dim.x2) + 20, (+dim.y1 + +dim.y2) / 2), tag = (s0.match(/<text\b[^>]*>[^<]*<\/text>/g) || []).find(x => x.includes(`data-ptr="${t["data-ptr"]}"`));
    if (pl && tag) { const bad = sub(sub(s0, pl, `<line x1="${st.x}" y1="${st.y}" x2="${end.x}" y2="${end.y}" class="fa" data-ptrline="1"/>`), tag, tag.replace(/ x="[^"]*" y="[^"]*"/, ` x="${end.x + 22}" y="${end.y}"`));
      pr = check(bad, ctxQ(byId("16-14kfffc"))); } }
  const hit = pr ? pr.filter(m => /pointer of "3 cm" crosses another stroke/.test(m)) : [];
  ok(hit.length > 0, "deliberate fault caught for the right reason: the 16-14kfffc cylinder's radius pointer drawn across the height dimension line" + (hit.length ? list(hit, 1) : pr ? " — only: " + list(pr, 3) : " (could not set up)")); }
ok(faults.length + 3 >= 6, `${faults.length + 3} deliberate faults tried`);
// the C1 "Subtract the hole" figure and text (PR #19 review): A₁ is the whole rectangle, outside the shading with a pointer
ok(C1.figs[1].outA && C1.figs[1].outA.l === "A₁" && !C1.figs[1].inA && C1.figs[1].inB.l === "A₂", "C1 hole figure: A₁ on the outer rectangle (outside, with a pointer), A₂ in the hole");
ok(C1.detail.includes("shaded area = A₁ − A₂, where A₁ is the whole rectangle and A₂ is the hole."), "C1 text: A₁ is the whole rectangle and A₂ is the hole");
ok(/A₁, with a pointer to the outline, is the whole rectangle, and A₂ is the hole/.test(app.figAlt(C1.figs[1])) && !/shaded part is labelled/.test(app.figAlt(C1.figs[1])), "C1 hole figure alt text: A₁ is the whole rectangle");
// 16-14o3ouw (PR #19 review): "20 cm" on the dashed height, inside the cone, with no pointer
{ const s0 = H("16-14o3ouw"), t = tags(s0, "text").find(x => x["data-role"] === "h"), hl = tags(s0, "line").filter(l => l["data-hline"]);
  ok(t && t._text === "20 cm" && !t["data-ptr"] && hl.length === 2 && Math.abs(+t.x - +hl[0].x1) < 0.5, '16-14o3ouw: "20 cm" written on the dashed height (broken round it), no pointer'); }

console.log("RESULT " + pass + "/" + (pass + fail)); process.exit(fail ? 1 : 0);
