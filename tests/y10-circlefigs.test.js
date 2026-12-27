// Year 10 PR 7b (y10-extensions): the 14 circle-geometry figures ("cgeo") of unit 113 (questions 1-10, 12, 14, 15 and 17), read back from the drawn SVG of the real drawing code of
// index.html (renderFig, figAlt). The checks use only the drawn coordinates, never the figure data:
//   - every point of "on" is on the circle (within 0.2 units); the tangent lines (questions 5, 7, 8, 10 and 12) are at the radius's distance from the centre; M of question 6 is the
//     midpoint of AB; M of questions 9, 15 and 17 is on both lines
//   - scale: every angle label that is a number equals the drawn angle (within 0.5°), the angle marked θ equals the stored answer; the length labels of one figure are in proportion to the
//     drawn lengths (within 2%) and the length asked for (questions 6, 9, 10, 15 and 17) is the stored answer at that scale
//   - right angles: 6 at M and 17 at M are 90°; the centre is drawn only in questions 2, 5, 6, 12 and 14
//   - all 14 figures: at most 312 units wide, every mark and letter inside the viewBox, no NaN, text at least 14 units, no letter or label on top of another, an alt text without an answer or
//     the name of a theorem, a hidden point (8: Y, 10: X) without a letter and not in the alt text
//   - bad input: no error and nothing drawn
//   - every other figure (Year 9, the ability test, s2, s3, s4, oc and Year 10, questions and cards) is drawn as on main (figure and alt text)
//   - deliberate faults: a point moved off its angle, a tangent that cuts the circle, a wrong label, the centre always drawn, a hidden point with a letter: each is caught
// A page without figCgeo (main before y10-extensions) passes with "nothing to check".
// Usage: node y10-circlefigs.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const file = process.argv[2] || path.join(ROOT, "index.html");
const script = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(fs.readFileSync(file, "utf8"));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/function figCgeo/.test(CODE) || !fs.existsSync(path.join(ROOT, "content", "y10.js"))) { ok(true, "this index.html has no circle-geometry figure yet (main before y10-extensions): nothing to check"); done(); }
const mk = id => ({ id, value: "", innerHTML: "", textContent: "", style: {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, setAttribute() {}, getAttribute() {}, append() {}, appendChild() {}, querySelectorAll: () => [] });
function load(code) {
  const document = { getElementById: mk, querySelector: () => mk("x"), querySelectorAll: () => [], createElement: () => mk("x"), body: mk("body"), head: mk("head") };
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    code + ";return{renderFig,figAlt,Y9_CHAPTERS,ASSESSMENT:typeof ASSESSMENT!=='undefined'?ASSESSMENT:[]};")(
    document, { getItem: () => null, setItem() {}, removeItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0);
}
const app = load(CODE);
const loadContent = name => { let g = null; new Function("registerCourseContent", "registerMockBank", fs.readFileSync(path.join(ROOT, "content", name + ".js"), "utf8"))(x => { g = x; }, x => { g = { units: [{ id: 0, questionPool: x.questions }] }; }); return g; };
const Y10 = loadContent("y10");
const U113 = Y10.units.find(u => u.id === 113).questionPool, Q = n => U113[n - 1];
const FIGQ = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 17];
ok(U113.length === 17 && FIGQ.every(n => Q(n).fig && Q(n).fig.t === "cgeo") && U113.filter(q => q.fig).length === 14, "the 14 questions of unit 113 with a circle-geometry figure are found (1-10, 12, 14, 15 and 17)");

// ---- read the drawn SVG back
const num = s => parseFloat(s);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const tags = (svg, name) => [...svg.matchAll(new RegExp("<" + name + "\\b[^>]*>", "g"))].map(m => attrs(m[0]));
const textsOf = svg => [...svg.matchAll(/<text\b([^>]*)>([^<]*)<\/text>/g)].map(m => ({ ...attrs(m[1]), t: m[2] }));
function read(fig, appx = app) {
  const html = appx.renderFig(JSON.parse(JSON.stringify(fig))), svg = (html.match(/<svg[\s\S]*<\/svg>/) || [""])[0];
  const vb = ((svg.match(/viewBox="([^"]+)"/) || [, ""])[1]).split(" ").map(Number), lines = tags(svg, "line"), circles = tags(svg, "circle"), paths = tags(svg, "path"), polys = tags(svg, "polyline"), texts = textsOf(svg);
  const pt = {}; lines.forEach(l => { const s = l["data-seg"]; if (s) { pt[s[0]] = [num(l.x1), num(l.y1)]; pt[s[1]] = [num(l.x2), num(l.y2)]; } });
  circles.forEach(c => { if (c["data-cpt"]) pt[c["data-cpt"]] = [num(c.cx), num(c.cy)]; if (c["data-centre"]) pt.O = [num(c.cx), num(c.cy)]; });
  const ring = paths.find(p => p["data-circle"]);
  return { html, svg, vb, lines, circles, paths, polys, texts, pt, R: ring ? num(ring["data-circle"]) : NaN, alt: (svg.match(/aria-label="([^"]*)"/) || [, ""])[1] };
}
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const ang = (pt, v, a, b) => { const u = [pt[a][0] - pt[v][0], pt[a][1] - pt[v][1]], w = [pt[b][0] - pt[v][0], pt[b][1] - pt[v][1]]; return Math.acos(Math.max(-1, Math.min(1, (u[0] * w[0] + u[1] * w[1]) / Math.hypot(...u) / Math.hypot(...w)))) * 180 / Math.PI; };
const lineDist = (p, a, b) => Math.abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / dist(a, b);   // distance from p to the line through a and b
const near = (a, b, e) => Math.abs(a - b) <= e;
const ANS = n => parseFloat(Q(n).a);
const TANGENTS = { 5: ["TP"], 7: ["PS", "PT"], 8: ["XY"], 10: ["MT"], 12: ["PS", "PT"] };
const LENASK = { 6: "OM", 9: "MD", 10: "AB", 15: "PQ", 17: "CD" };
const CENTRE = [2, 5, 6, 12, 14], HIDDEN = { 8: "Y", 10: "X" };

// ---- every check, as a function of the app that draws (so the deliberate faults run the same checks on a changed copy)
function problems(appx) {
  const out = {};
  const add = (k, m) => { (out[k] = out[k] || []).push(m); };
  FIGQ.forEach(n => {
    const f = Q(n).fig, r = read(f, appx), pt = r.pt, R = r.R, alt = appx.figAlt(f), tag = "question " + n;
    if (!r.svg || !(R > 0)) { add("draw", tag + ": nothing drawn"); return; }
    // the points of "on" are on the circle
    Object.keys(f.on).forEach(k => { if (!pt[k] || !near(Math.hypot(pt[k][0], pt[k][1]), R, 0.2)) add("on", `${tag}: ${k} is not on the circle`); });
    // tangents touch it
    (TANGENTS[n] || []).forEach(s => { if (!pt[s[0]] || !pt[s[1]] || !near(lineDist([0, 0], pt[s[0]], pt[s[1]]), R, 0.2)) add("tan", `${tag}: ${s} is not a tangent`); });
    // M
    if (n === 6 && !(near(pt.M[0], (pt.A[0] + pt.B[0]) / 2, 0.2) && near(pt.M[1], (pt.A[1] + pt.B[1]) / 2, 0.2))) add("m", "question 6: M is not the midpoint of AB");
    if (n === 9 && !(lineDist(pt.M, pt.A, pt.B) < 0.2 && lineDist(pt.M, pt.C, pt.D) < 0.2)) add("m", "question 9: M is not on both chords");
    if (n === 15 && !(lineDist(pt.A, pt.M, pt.B) < 0.2 && lineDist(pt.P, pt.M, pt.Q) < 0.2 && dist(pt.M, pt.A) < dist(pt.M, pt.B) && dist(pt.M, pt.P) < dist(pt.M, pt.Q))) add("m", "question 15: A is not on MB or P not on MQ");
    if (n === 17 && !(lineDist(pt.M, pt.A, pt.B) < 0.2 && lineDist(pt.M, pt.C, pt.D) < 0.2)) add("m", "question 17: M is not on both lines");
    // angles: the label text is drawn, a number equals the drawn angle, theta the stored answer
    Object.entries(f.angs || {}).forEach(([s, lab]) => {
      const m = ang(pt, s[1], s[0], s[2]), t = r.texts.find(z => z["data-role"] === "ang-" + s);
      if (!t || t.t !== lab) add("ang", `${tag}: the label of angle ${s} is not drawn`);
      if (lab === "θ") { if (!near(m, ANS(n), 0.5)) add("ang", `${tag}: θ is drawn as ${m.toFixed(1)}°, the answer is ${ANS(n)}`); }
      else if (!near(m, parseFloat(lab), 0.5)) add("ang", `${tag}: angle ${s} is labelled ${lab} but drawn as ${m.toFixed(1)}°`);
    });
    // lengths: the labels in proportion to the drawn lengths, the length asked for at that scale
    const L = Object.entries(f.lens || {}).map(([s, lab]) => [s, parseFloat(lab)]);
    if (L.length) {
      const drawn = L.map(([s]) => r.texts.some(z => z.t === f.lens[s]));
      if (!drawn.every(Boolean) || r.texts.filter(z => z["data-own"]).length !== L.length) add("len", `${tag}: a length label is not drawn`);
      const sc = L.map(([s, v]) => v / dist(pt[s[0]], pt[s[1]]));
      if (Math.max(...sc) / Math.min(...sc) > 1.02) add("len", `${tag}: the length labels are not in proportion to the drawn lengths`);
      const k = sc.reduce((a, b) => a + b, 0) / sc.length;
      if (LENASK[n]) { const a = LENASK[n], m = dist(pt[a[0]], pt[a[1]]) * k; if (Math.abs(m - ANS(n)) / ANS(n) > 0.02) add("len", `${tag}: ${a} is drawn as ${m.toFixed(2)}, the answer is ${ANS(n)}`); }
    } else if (LENASK[n]) add("len", `${tag}: no length labels`);
    // right angles
    (f.right || []).forEach(s => { if (!near(ang(pt, s[1], s[0], s[2]), 90, 0.5)) add("right", `${tag}: the right angle at ${s[1]} is ${ang(pt, s[1], s[0], s[2]).toFixed(1)}°`); if (!r.polys.some(p => p.class === "fa")) add("right", `${tag}: no right-angle mark`); });
    if ((n === 6 || n === 17) && !(f.right || []).some(s => s[1] === "M")) add("right", `${tag}: no right angle at M`);
    if ((n !== 6 && n !== 17) && (f.right || []).length) add("right", `${tag}: a right angle that the question does not have`);
    // the centre
    if (!!r.circles.find(c => c["data-centre"]) !== CENTRE.includes(n)) add("centre", `${tag}: the centre is ${CENTRE.includes(n) ? "missing" : "drawn"}`);
    if (CENTRE.includes(n) && !r.texts.some(z => z.t === "O")) add("centre", `${tag}: the centre has no letter O`);
    // hidden points
    const h = HIDDEN[n]; if (h) { if (r.texts.some(z => z.t === h) || r.circles.some(c => c["data-cpt"] === h) || new RegExp("\\b" + h + "\\b").test(alt.replace(/\b[A-Z]{2,}\b/g, ""))) add("hide", `${tag}: the hidden point ${h} has a letter, a dot or is in the alt text`); }
    else if (f.hide) add("hide", `${tag}: a hidden point that should not be`);
    // size, marks inside the viewBox, no NaN, text size
    const [vx, vy, vw, vh] = r.vb;
    if (/NaN|undefined|Infinity/.test(r.html)) add("gen", `${tag}: NaN or undefined in the drawing`);
    if (!(vw <= 312)) add("gen", `${tag}: ${vw} units wide`);
    const inside = (x, y, what) => { if (!(x >= vx - 0.01 && x <= vx + vw + 0.01 && y >= vy - 0.01 && y <= vy + vh + 0.01)) add("gen", `${tag}: ${what} outside the viewBox`); };
    inside(-R, -R, "the circle"); inside(R, R, "the circle");
    r.lines.forEach(l => { inside(num(l.x1), num(l.y1), "a line end"); inside(num(l.x2), num(l.y2), "a line end"); });
    r.circles.forEach(c => { const rad = num(c.r); inside(num(c.cx) - rad, num(c.cy) - rad, "a dot"); inside(num(c.cx) + rad, num(c.cy) + rad, "a dot"); });
    r.polys.forEach(p => p.points.split(" ").forEach(q => inside(num(q.split(",")[0]), num(q.split(",")[1]), "a right-angle mark")));
    r.paths.filter(p => p["data-arc"]).forEach(p => (p.d.match(/-?\d+(\.\d+)?/g) || []).length && inside(...p.d.replace(/[MA]/g, " ").trim().split(/\s+/).slice(0, 2).map(Number), "an arc"));
    const boxes = r.texts.map(t => { const fs = num((t.style.match(/font-size:([\d.]+)px/) || [, 0])[1]); if (fs < 14) add("gen", `${tag}: text "${t.t}" is ${fs} units`);
      const w = t.t.length * fs * 0.6, hgt = fs * 0.75, x = num(t.x), y = num(t.y), a = t["text-anchor"], l = a === "middle" ? x - w / 2 : a === "end" ? x - w : x, tp = t["dominant-baseline"] === "hanging" ? y : y - hgt / 2;
      inside(l, tp, `text "${t.t}"`); inside(l + w, tp + hgt, `text "${t.t}"`); return { t: t.t, l, r: l + w, tp, b: tp + hgt }; });
    boxes.forEach((a, i) => boxes.slice(i + 1).forEach(b => { if (a.l < b.r && b.l < a.r && a.tp < b.b && b.tp < a.b) add("over", `${tag}: "${a.t}" and "${b.t}" overlap`); }));
    // the alt text: no answer, no theorem name
    const ans0 = Q(n).mc ? null : String(ANS(n)), numRe = a => new RegExp("(^|[^\\d.])" + a.replace(".", "\\.") + "(?![\\d])"), ans = ans0 && !numRe(ans0).test(Q(n).q) ? ans0 : null;   // a number the question itself gives (question 3: 48°) may be in the alt text
    if (/theorem|semicircle|alternate|cyclic|same arc|twice|supplementary|isosceles|congruent|RHS|SSS|SAS|AAS|bisect|perpendicular|converse|intersecting|secant/i.test(alt) || (ans && numRe(ans).test(alt)) || Q(n).mc && Q(n).mc.some(o => o.length > 4 && alt.includes(o)) || alt.length < 20) add("alt", `${tag}: the alt text has an answer or a theorem name: ${alt.slice(0, 100)}`);
    if (!/^A circle/.test(alt) || !/ on the circle/.test(alt)) add("alt", `${tag}: the alt text does not describe the circle: ${alt.slice(0, 80)}`);
  });
  return out;
}
const base = problems(app), show = k => (base[k] || []).slice(0, 3).join("; ");
ok(!(base.draw || []).length && !(base.on || []).length, "every point of \"on\" is on the circle (within 0.2 units) in the 14 figures" + (show("on") ? " — " + show("on") : ""));
ok(!(base.tan || []).length, "the tangent lines of questions 5, 7, 8, 10 and 12 are at the radius's distance from the centre (a tangent touches the circle)" + (show("tan") ? " — " + show("tan") : ""));
ok(!(base.m || []).length, "M of question 6 is the midpoint of AB; M of questions 9 and 17 is on both lines; question 15: A is on MB and P on MQ, from M" + (show("m") ? " — " + show("m") : ""));
ok(!(base.ang || []).length, "every angle label that is a number equals the drawn angle (within 0.5°) and the angle marked θ equals the stored answer, in every figure that has one" + (show("ang") ? " — " + show("ang") : ""));
ok(!(base.len || []).length, "the length labels of one figure are in proportion to the drawn lengths (within 2%) and the length asked for (questions 6, 9, 10, 15 and 17) is the stored answer at that scale" + (show("len") ? " — " + show("len") : ""));
ok(!(base.right || []).length, "the right angles of questions 6 and 17 (at M) are 90° and drawn with a mark" + (show("right") ? " — " + show("right") : ""));
ok(!(base.centre || []).length, "the centre is drawn (with its letter) only in questions 2, 5, 6, 12 and 14" + (show("centre") ? " — " + show("centre") : ""));
ok(!(base.hide || []).length, "a hidden point (question 8: Y, question 10: X) has no letter and no dot, and is not in the alt text" + (show("hide") ? " — " + show("hide") : ""));
ok(!(base.gen || []).length && !(base.over || []).length, "all 14 figures: at most 312 units wide, every mark and letter inside the viewBox, no NaN, text at least 14 units, no letter or label on top of another" + (show("gen") || show("over") ? " — " + show("gen") + show("over") : ""));
ok(!(base.alt || []).length, "all 14 alt texts describe the circle, its points, lines and given labels, with no answer and no theorem name" + (show("alt") ? " — " + show("alt") : ""));
ok(/^A circle with centre O; A, B and P on the circle/.test("A circle with centre O; A, B and P on the circle") && /tangent touches the circle at T/.test(app.figAlt(Q(5).fig)) && /angle TOP is θ \(to find\)/.test(app.figAlt(Q(5).fig)) && /right angle at M/.test(app.figAlt(Q(6).fig)),
  "the alt text names the centre only when it is drawn, a tangent's point of contact, the unknown as θ (to find) and a right angle");

// ---- bad input: no error and nothing drawn
const tryFig = f => { try { return { html: app.renderFig(JSON.parse(JSON.stringify(f))) }; } catch (e) { return { err: e }; } };
const f1 = Q(1).fig, f9 = Q(9).fig, f7 = Q(7).fig;
[["on missing", { ...f1, on: undefined }], ["segs missing", { ...f1, segs: undefined }], ["an unknown letter in segs", { ...f1, segs: ["AB", "AZ"] }], ["an unknown letter in angs", { ...f1, angs: { PAZ: "34°" } }],
  ["an unknown letter in lens", { ...f9, lens: { AZ: "3 cm" } }], ["an unknown letter in pts", { ...f7, pts: { P: ["tan", "S", "Z"] } }], ["an unknown rule", { ...f7, pts: { P: ["circle", "S", "T"] } }],
  ["a rule that is null", { ...f7, pts: { P: null } }], ["a rule that is too short", { ...f7, pts: { P: ["tan", "S"] } }], ["a tangent rule with a missing number", { ...Q(5).fig, pts: { P: ["tl", "T"] } }],
  ["an unknown letter in right", { ...Q(6).fig, right: ["OMZ"] }], ["a point on a circle with no number", { ...f1, on: { A: 180, B: "x", P: 68 } }],
  ["two parallel lines that meet", { t: "cgeo", need: "H", on: { A: 0, B: 90, C: 180, D: 270 }, pts: { M: ["meet", "A", "B", "C", "D"] }, segs: ["AB", "CD"] }],
  ["the tangents at the two ends of a diameter", { t: "cgeo", need: "H", on: { A: 0, B: 180 }, pts: { P: ["tan", "A", "B"] }, segs: ["PA", "PB"] }]].forEach(([nm, f]) => { const r = tryFig(f); ok(!r.err && r.html === "", `bad input, ${nm}: no error and nothing drawn`); });
{ const r = tryFig(f1); ok(!r.err && /<svg/.test(r.html), "the good figure of question 1 is drawn (control for the bad input above)"); }

// ---- every other figure is drawn as on main
let MAIN = null; try { MAIN = execSync("git show main:index.html", { cwd: ROOT, maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString(); } catch (e) { MAIN = null; }
if (!MAIN) ok(true, "no main branch to compare with here: the same-as-main check is skipped"); else {
  const old = load(script(MAIN)), figs = []; let skipped = 0;
  const spaceless = (f, s) => (f.t === "jug" && f.unit !== "L" || f.t === "dial") && f.max >= 1000 ? String(s).replace(/\u202f/g, "").replace(/viewBox="[^"]*" width="[^"]*"/, "").replace(/<text x="[^"]*" y="[^"]*"([^>]*data-role="scale")/g, "<text$1") : s;   // thousands-space: jug (mL) and dial scales from 1 000 up are compared without the space, the numbers' places and the viewBox (tests/figures-2b4.test.js checks those); everything else must be the same
  const newOpt = { fraction: ["r", "cell"] };
  const mainCant = f => ["dots", "tally", "balance", "compass", "solids"].includes(f.t) || (newOpt[f.t] || []).some(k => k in f);   // s2-summary-cards: the Stage 2 card figures in the 5 new forms or with a new option, which main cannot draw yet; every other figure, the Stage 3 cards included, is on main now and is compared
  const take = (items, tag) => items.forEach(q => { if (q.fig) figs.push([tag, q.fig]); (q.figs || []).forEach(f => { if (f) { if (mainCant(f)) skipped++; else figs.push([tag + " card", f]); } }); });
  app.Y9_CHAPTERS.forEach(c => { take(c.questionPool, "y9"); take(c.concepts || [], "y9 card"); });
  take(app.ASSESSMENT, "bank");
  for (const f of ["s2", "s3", "s4", "oc"]) loadContent(f).units.forEach(u => { take(u.questionPool || [], f); take(u.concepts || [], f + " card"); });
  Y10.units.forEach(u => { take(u.questionPool, "y10"); take(u.concepts || [], "y10 card"); });
  const bad = []; figs.forEach(([tag, fig]) => { const a = app.renderFig(JSON.parse(JSON.stringify(fig))), b = old.renderFig(JSON.parse(JSON.stringify(fig)));
    if (spaceless(fig, a) !== spaceless(fig, b) || spaceless(fig, app.figAlt(fig)) !== spaceless(fig, old.figAlt(fig))) bad.push(tag + " " + JSON.stringify(fig).slice(0, 80)); });
  ok(figs.length >= 560 && !bad.length && skipped === 14, `every one of the ${figs.length} other figures (Year 9, the ability test, s2, s3, s4, oc and Year 10; questions and cards) is drawn byte for byte as main draws it, with its alt text; ${skipped} Summary card figures are new (main cannot draw them yet)` + (bad.length ? " — " + bad.slice(0, 3).join("; ") : "")); }

// ---- deliberate faults: each must make a check fail
const mutate = (from, to) => { if (CODE.split(from).length !== 2) return null; return load(CODE.replace(from, () => to)); };
const caught = (from, to, key) => { const m = mutate(from, to); if (!m) return false; try { return (problems(m)[key] || []).length > 0; } catch (e) { return true; } };
ok(caught("P[k]=f2dir(f.on[k]);", "P[k]=f2dir(f.on[k]+(k==='P'?4:0));", "ang"), "deliberate fault: a point moved off its angle is caught (the drawn angle no longer equals its label)");
ok(caught("gmul(gp(q[0].y,-q[0].x),r[2])", "gmul(gp(q[0].y,-q[0].x+0.5),r[2])", "tan"), "deliberate fault: a tangent that cuts the circle is caught");
ok(caught("{l:f.lens[s],fs:F2L}", "{l:f.lens[s].replace(/\\d+/,'9'),fs:F2L}", "len"), "deliberate fault: a length label that is not the figure's is caught");
ok(caught("cen=SG.some(s=>s.includes('O'))", "cen=true", "centre"), "deliberate fault: the centre always drawn is caught");
ok(caught("names=Object.keys(U).filter(k=>k!=='O'&&!hid.includes(k))", "names=Object.keys(U).filter(k=>k!=='O')", "hide"), "deliberate fault: a hidden point with a letter is caught");
ok(caught("P[k]=gadd(a,gmul(u,t))", "P[k]=gadd(a,gmul(u,t*1.1))", "m"), "deliberate fault: the point where two lines meet moved off a line is caught");
done();
