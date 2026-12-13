// Writes the TEST-ONLY fixture course tests/fixtures/fx-figures-2b4.js ("fxi", Phase 2b-4, docs/figures-2b4.md): rulers,
// measuring jugs, kitchen scale dials and polygons with dashed lines. Every answer is computed here from the figure's
// data, never typed by hand: lengths in tenths of a centimetre, amounts in millilitres, masses in hundredths, all as
// whole numbers, so no rounding can creep in; a line of symmetry is found by reflecting every vertex of the polygon.
// tests/figures-2b4.test.js checks that the file is up to date and works every answer out again on its own.
// Usage: node tests/make-fx-figures-2b4.js [--write]     (without --write: print what would be written)
const fs = require("fs"), path = require("path");
const OUT = path.join(__dirname, "fixtures", "fx-figures-2b4.js");

// ---- exact helpers
const T = v => Math.round(v * 10);                 // cm -> tenths (the data are multiples of 0.1)
const fromT = t => (t / 10).toString();            // tenths -> "6.4"
const H = v => Math.round(v * 100);                // kg -> hundredths
const fromH = h => (h / 100).toString();
const rulerLength = o => T(o.to) - T(o.from);      // tenths

// ---- polygons: the engine's points (f2polyPts), and lines of symmetry by reflection
function polyPts(f) {
  if (f.regular) { const n = f.regular; return Array.from({ length: n }, (_, k) => { const a = (-90 - 180 / n + 360 * k / n) * Math.PI / 180; return [Math.cos(a), Math.sin(a)]; }); }
  return f.pts;
}
const symPoint = (P, t) => { const k = +t.slice(1), n = P.length; return t[0] === "v" ? P[k] : [(P[k][0] + P[(k + 1) % n][0]) / 2, (P[k][1] + P[(k + 1) % n][1]) / 2]; };
function reflect(p, a, b) { const dx = b[0] - a[0], dy = b[1] - a[1], t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy), fx = a[0] + t * dx, fy = a[1] + t * dy; return [2 * fx - p[0], 2 * fy - p[1]]; }
const same = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 1e-6;
// a line through a and b is a line of symmetry when it maps every vertex onto a vertex
const isSym = (P, a, b) => P.every(p => P.some(q => same(reflect(p, a, b), q)));
// every line of symmetry of the polygon (each through two of its vertices or side midpoints), without repeats
function allSym(P) {
  const n = P.length, cand = [...P.keys()].map(k => "v" + k).concat([...P.keys()].map(k => "m" + k)), out = [];
  for (let i = 0; i < cand.length; i++) for (let j = i + 1; j < cand.length; j++) {
    const a = symPoint(P, cand[i]), b = symPoint(P, cand[j]); if (same(a, b) || !isSym(P, a, b)) continue;
    if (!out.some(([c, d]) => Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) < 1e-6 && Math.abs((b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])) < 1e-6)) out.push([a, b]);
  }
  return out;
}
const drawnSym = f => { const P = polyPts(f); return f.sym.map(([p, q]) => isSym(P, symPoint(P, p), symPoint(P, q))); };

// ---- multiple choice: the key's letter is given; wrong options are real mistakes, each with its reason
const L = ["A", "B", "C", "D", "E"];
function mc(key, right, wrong) {
  if (wrong.length !== 4) throw new Error("4 wrong options");
  const opts = wrong.map(w => w[0]); opts.splice(L.indexOf(key), 0, right);
  if (new Set(opts).size !== 5) throw new Error("options not different: " + opts.join(", "));
  return { mc: opts, a: key, why: wrong.map(w => `${w[0]}: ${w[1]}`) };
}

const Q = [];
const add = q => Q.push(q);

// ---- a. rulers
{ const f = { t: "ruler", need: "R", cm: 10, objs: [{ from: 0, to: 7, l: "Pencil" }] }, len = rulerLength(f.objs[0]);
  add({ s: "L1", q: "Fixture: how long is the pencil, in centimetres?", a: fromT(len), h: `The pencil starts at 0 and ends at the ${f.objs[0].to} cm mark.`, fig: f }); }
{ const f = { t: "ruler", need: "R", cm: 12, objs: [{ from: 3, to: 11, l: "Crayon" }] }, o = f.objs[0], len = rulerLength(o);
  add({ s: "L2", q: "Fixture: the crayon does not start at 0. How long is it, in centimetres?", a: fromT(len), h: `It goes from ${o.from} cm to ${o.to} cm: ${o.to} − ${o.from} = ${fromT(len)} cm.`, fig: f }); }
{ const f = { t: "ruler", need: "R", cm: 10, mm: true, objs: [{ from: 0, to: 6.4, l: "Key" }] }, o = f.objs[0], len = rulerLength(o);
  add({ s: "L2", q: "Fixture: how long is the key, in centimetres? Use the millimetre marks.", a: fromT(len), alts: [`${len} mm`], h: `The key ends ${Math.floor(len / 10)} cm and ${len % 10} mm from 0: ${fromT(len)} cm.`, fig: f }); }
{ const f = { t: "ruler", need: "R", cm: 15, objs: [{ from: 4, to: 14, l: "Rope" }] }, o = f.objs[0], len = rulerLength(o);
  add({ s: "L1", q: "Fixture: how long is the rope, in centimetres?", a: fromT(len), h: `Count the centimetres from ${o.from} to ${o.to}: ${o.to} − ${o.from} = ${fromT(len)}.`, fig: f }); }
{ const f = { t: "ruler", need: "R", cm: 12, mm: true, objs: [{ from: 2, to: 9.5, l: "Pen" }, { from: 0, to: 6.8, l: "Ribbon" }] }, [pen, rib] = f.objs;
  const lp = rulerLength(pen), lr = rulerLength(rib), d = lp - lr, cm = t => fromT(t) + " cm";
  const m = mc("C", cm(d), [[cm(T(pen.to) - lr), "read the pen from 0, not from where it starts"], [cm(lp), "gave the pen's length"], [cm(lr), "gave the ribbon's length"], [cm(T(pen.to) + T(rib.to)), "added the two end marks"]]);
  add({ s: "L3", q: "Fixture: how much longer is the pen than the ribbon?", mc: m.mc, a: m.a, why: m.why,
    h: `Pen: ${pen.to} − ${pen.from} = ${fromT(lp)} cm. Ribbon: ${fromT(lr)} cm.<br>${fromT(lp)} − ${fromT(lr)} = ${fromT(d)} cm, so the answer is ${m.a}.`, fig: f }); }

// ---- b. measuring jugs
{ const f = { t: "jug", need: "R", max: 1000, major: 250, minor: 50, level: 600 };
  add({ s: "L1", q: "Fixture: how much water is in the jug, in millilitres?", a: String(f.level), h: `Each small mark is ${f.minor} mL. The water is ${(f.level - 500) / f.minor} small marks above 500 mL.`, fig: f }); }
{ const f = { t: "jug", need: "R", max: 500, major: 100, minor: 25, level: 175 };
  add({ s: "L1", q: "Fixture: how many millilitres of water are in this small jug?", a: String(f.level), h: `Each small mark is ${f.minor} mL. Count up from 100 mL.`, fig: f }); }
{ const f = { t: "jug", need: "R", max: 2000, major: 500, minor: 250, unit: "L", level: 1250 };
  add({ s: "L2", q: "Fixture: how many litres of water are in the jug?", a: String(f.level / 1000), alts: [`${f.level} mL`], h: `The marks go up in ${f.minor / 1000} L. The water is one mark above 1 L.`, fig: f }); }
{ const f = { t: "jug", need: "R", max: 1000, major: 200, minor: 50, level: 650 }, more = 1000 - f.level, ml = v => v + " mL";
  const m = mc("A", ml(more), [[ml(f.level), "gave the amount in the jug"], [ml(more + f.minor * 2), "counted the marks from 600 mL, not from the water"], [ml(1000 + f.level), "added instead of taking away"], [ml(more - f.minor), "counted one mark too few"]]);
  add({ s: "L3", q: "Fixture: how much more water is needed to fill the jug to 1 L?", mc: m.mc, a: m.a, why: m.why,
    h: `1 L = 1000 mL. The water is at ${f.level} mL.<br>1000 − ${f.level} = ${more} mL, so the answer is ${m.a}.`, fig: f }); }

// ---- c. kitchen scale dials
{ const f = { t: "dial", need: "R", max: 1000, major: 200, minor: 50, val: 450, unit: "g" };
  add({ s: "L1", q: "Fixture: how heavy are the apples on the scale, in grams?", a: String(f.val), h: `Each small mark is ${f.minor} g. The pointer is one mark past 400 g.`, fig: f }); }
{ const f = { t: "dial", need: "R", max: 5, major: 1, minor: 0.25, val: 2.75, unit: "kg" };
  add({ s: "L2", q: "Fixture: how heavy is the bag of potatoes, in kilograms?", a: fromH(H(f.val)), alts: [`${H(f.val) * 10} g`], h: `Each small mark is ${f.minor} kg. The pointer is three marks past 2 kg.`, fig: f }); }
{ const f = { t: "dial", need: "R", max: 2000, major: 500, minor: 100, val: 1300, unit: "g" }, after = 800, took = f.val - after, g = v => v + " g";
  const m = mc("E", g(took), [[g(f.val), "gave the first reading"], [g(after), "gave the second reading"], [g(f.val + after), "added the two readings"], [g(took - f.minor), "counted one mark too few"]]);
  add({ s: "L3", q: `Fixture: the dial shows a bag of flour. Ravi takes some flour out and the pointer moves to ${after} g. How much flour did he take out?`, mc: m.mc, a: m.a, why: m.why,
    h: `The first reading is ${f.val} g.<br>${f.val} − ${after} = ${took} g, so the answer is ${m.a}.`, fig: f }); }

// ---- d. polygons with dashed lines
const RECT = [[0, 0], [6, 0], [6, 3.5], [0, 3.5]];
{ const f = { t: "polygon", need: "R", pts: RECT, names: ["A", "B", "C", "D"], sym: [["m0", "m2"]] }, yes = drawnSym(f)[0];
  add({ s: "L1", q: "Fixture: is the dashed line a line of symmetry of rectangle ABCD?", a: yes ? "yes" : "no", kind: "word", accept: [yes ? "yes" : "no"],
    h: "Fold the rectangle along the dashed line. Do the two halves fit exactly on top of each other?", fig: f }); }
{ const f = { t: "polygon", need: "R", pts: RECT, names: ["A", "B", "C", "D"], sym: [["v0", "v2"]] }, yes = drawnSym(f)[0];
  add({ s: "L1", q: "Fixture: the dashed line is the diagonal AC. Is it a line of symmetry of rectangle ABCD?", a: yes ? "yes" : "no", kind: "word", accept: [yes ? "yes" : "no"],
    h: "Fold along the diagonal AC. Corner B lands outside the rectangle, so the two halves do not fit on top of each other.", fig: f }); }
{ const f = { t: "polygon", need: "H", regular: 6, sym: [["v0", "v3"], ["v1", "v4"], ["v2", "v5"], ["m0", "m3"], ["m1", "m4"], ["m2", "m5"]] };
  const all = allSym(polyPts(f)), drawn = drawnSym(f);
  if (!drawn.every(Boolean) || drawn.length !== all.length) throw new Error("the hexagon's dashed lines are not exactly its lines of symmetry");
  add({ s: "L2", q: "Fixture: the dashed lines are all the lines of symmetry of this regular hexagon. How many lines of symmetry does it have?", a: String(all.length),
    h: "Count the dashed lines: three go from a corner to the opposite corner, and three from the middle of a side to the middle of the opposite side.", fig: f }); }
{ const f = { t: "polygon", need: "R", regular: 4, sym: [["m0", "m2"], ["v0", "v2"]] }, all = allSym(polyPts(f)), drawn = drawnSym(f);
  if (!drawn.every(Boolean)) throw new Error("a dashed line of the square is not a line of symmetry");
  const more = all.length - drawn.length;
  const m = mc("B", String(more), [[String(all.length), "gave how many a square has, not how many more"], [String(0), "thought the two drawn lines were all of them"], [String(more - 1), "missed the other diagonal or the other middle line"], [String(drawn.length + all.length), "added the drawn lines to all the lines"]]);
  add({ s: "L3", q: "Fixture: two lines of symmetry of the square are drawn. How many more lines of symmetry does the square have?", mc: m.mc, a: m.a, why: m.why,
    h: `A square has ${all.length} lines of symmetry: 2 diagonals and 2 lines through the middles of opposite sides.<br>${all.length} − ${drawn.length} = ${more}, so the answer is ${m.a}.`, fig: f }); }

// ---- the file
const lit = v => JSON.stringify(v).replace(/"(\w+)":/g, "$1: ");
const body = Q.map(q => {
  const o = { s: q.s, q: q.q }; if (q.mc) { o.mc = q.mc; o.a = q.a; } else { o.a = q.a; if (q.alts) o.alts = q.alts; }
  if (q.kind) { o.kind = q.kind; o.accept = q.accept; } o.h = q.h; o.fig = q.fig; return "      " + lit(o) + ",";
}).join("\n");
const text = `// TEST-ONLY fixture course "fxi" (Phase 2b-4, docs/figures-2b4.md): rulers, measuring jugs, kitchen scale dials and
// polygons with dashed lines. Never referenced by index.html; the tests add a COURSES entry for it.
// Generated by tests/make-fx-figures-2b4.js (every answer computed there); do not edit by hand.
registerCourseContent({
  id: 'fxi',
  pick: { L1: 40, L2: 40, L3: 40 },
  levelNames: { L1: 'Level 1 — Fixture figures', L2: 'Level 2 — Fixture figures', L3: 'Level 3 — Fixture figures' },
  units: [
    { id: 1, num: 'Unit 1', title: 'Fixture rulers, jugs, scales and dashed lines', strand: 'Test only', questionPool: [
${body}
    ] }
  ]
});
`;
module.exports = { text, Q, OUT, allSym, polyPts, symPoint, isSym };
if (require.main === module) {
  if (process.argv.includes("--write")) { fs.writeFileSync(OUT, text); console.log(`wrote ${path.relative(path.join(__dirname, ".."), OUT)} (${Q.length} questions)`); }
  else process.stdout.write(text);
}
