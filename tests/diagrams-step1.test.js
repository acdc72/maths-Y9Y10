// feature/diagrams-step1: geometry core + right triangle (docs/diagram-audit.md 4.1 step 1, 4.4 format, 4.5 tests).
// Every label comes from the question (or card) text, the answer never appears in a figure, alt text, to-scale
// drawing or "Not to scale", the Show diagrams setting, the gallery, the Check button fix.
// Usage: node diagrams-step1.test.js [path/to/index.html]   (default: ../index.html)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || require("path").join(__dirname, "..", "index.html"), "utf8");
const code = [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
let pass = 0, fail = 0; const fails = [];
const ok = (c, m) => { c ? pass++ : (fail++, fails.push(m)); console.log((c ? "PASS " : "FAIL ") + m); };

function boot(store, host) {
  const raw = {}; store = store || {};
  const cls = new Set();
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", disabled: false, className: "",
    classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
  const body = { appendChild() {}, classList: { toggle: (c, on) => (on ? cls.add(c) : cls.delete(c)), contains: c => cls.has(c), add: c => cls.add(c), remove: c => cls.delete(c) } };
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {} } }), querySelectorAll: () => [],
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: { add() {} }, appendChild() {}, setAttribute() {}, remove() {} }), body };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } };
  const api = "{CHAPTERS,QBYID,isCorrect,isProof,renderFig,figAlt,rtSolve,buildQuestions,buildSummary,renderMe,renderGallery,goHome,setShowDiagrams,openMe," +
    "get show(){return showDiagrams},get gallery(){return galleryMode},set cq(v){currentQuestions=v}}";
  const app = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", code + ";return " + api + ";")(
    document, localStorage, undefined, { scrollTo() {}, isSecureContext: false }, {}, { log() {}, warn() {}, error() {} }, { hostname: host || "localhost", search: "" });
  return { app, els: new Proxy(raw, { get: (t, k) => el(k) }), body, store };
}
const { app, els, body, store } = boot();
const plain = s => String(s).replace(/<[^>]+>/g, " ").replace(/\\n/g, " ").replace(/&[a-z]+;/g, " ");
const squash = s => plain(s).replace(/\s+/g, "");
const labelsOf = f => [f.b, f.h, f.c, f.A, f.T, f.dep, f.obs2 && f.obs2.d, f.obs2 && f.obs2.a].filter(x => x && x.l).map(x => String(x.l))
  .concat((f.names || []).filter(Boolean), f.obs2 && f.obs2.name ? [f.obs2.name] : []);
const svgTexts = html => [...html.matchAll(/<text[^>]*>([^<]*)<\/text>/g)].map(m => m[1].replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">"));
const numsIn = s => (String(s).match(/-?\d+(?:\.\d+)?/g) || []).map(Number);

// ---- 1. Which questions have figures
const STEP1 = ["2-1v7oie9", "2-172168c", "2-0nizx3g", "2-1th0dxn", "2-0bfrmy3", "2-1cagjrt", "2-1sbo0jh",
  "13-15g989g", "13-0e1hg1b", "13-1b7ec7x", "13-0sdlwg0", "13-1yirok4", "13-0559a0l", "13-12gfy89", "13-04sd2jv", "13-0q93kok", "13-08t90n5",
  "13-0zkt1tl", "13-1b2r2cl", "13-0tjvb0v", "13-0f0qwee", "13-0zu895l", "13-0ebfdgl", "13-0p4mvn3", "13-0biqb8d", "13-0hiy6ox", "13-1bf09zn", "13-06n063h"];
const REQ = ["2-172168c", "13-08t90n5"];
const all = app.CHAPTERS.flatMap(c => c.questionPool);
const rt = all.filter(q => q.fig && q.fig.t === "rtri");
ok(rt.length === 28 && STEP1.every(id => app.QBYID.get(id) && app.QBYID.get(id).fig && app.QBYID.get(id).fig.t === "rtri"), `28 step-1 questions have a right-triangle figure (${rt.length})`);
ok(rt.filter(q => q.fig.need === "R").map(q => q.id).sort().join() === REQ.sort().join(), "2 REQUIRED (2-172168c, 13-08t90n5), the other 26 HELPFUL");
ok(rt.every(q => q.fig.need === "R" || q.fig.need === "H"), "every figure says REQUIRED or HELPFUL");

// ---- 2. Every figure: labels from the text, answer hidden, alt text, valid SVG
const cardFigs = [];
for (const c of app.CHAPTERS) for (const k of c.concepts) (k.figs || []).forEach((f, i) => cardFigs.push({ c, k, f, i }));
const items = rt.map(q => ({ name: q.id, f: q.fig, text: q.q, answer: q.a, q }))
  .concat(cardFigs.filter(x => x.f.t === "rtri").map(x => ({ name: `${x.c.num} card “${x.k.title}” fig ${x.i}`, f: x.f, text: x.k.detail + " " + x.k.summary })));
ok(cardFigs.filter(x => x.f.t === "rtri").length === 11, "11 right-triangle card figures (Ch 2 C1: 3, Ch 13 C1: 3, Ch 13 C2: 2, and from y9-summary-cards Ch 13 C3: 2, C4: 1)");
let labelsOk = 0, hiddenOk = 0, altOk = 0, svgOk = 0;
for (const it of items) {
  const html = app.renderFig(it.f), alt = app.figAlt(it.f), texts = svgTexts(html).filter(t => t !== "Not to scale" && t !== "N");
  const labs = labelsOf(it.f);
  const missing = labs.filter(l => l !== "?" && !squash(it.text).includes(l.replace(/\s+/g, "")));
  if (!missing.length && texts.every(t => labs.includes(t))) labelsOk++; else ok(false, `${it.name}: labels not in the text: ${missing.concat(texts.filter(t => !labs.includes(t))).join(" | ")}`);
  if (it.answer != null) {
    const ans = numsIn(it.answer), shown = texts.concat(alt).flatMap(numsIn);
    const leak = ans.length && ans.some(a => shown.some(v => Math.abs(v - a) < 1e-9)) && !numsIn(it.text).some(v => ans.includes(v));
    if (!leak && !texts.includes(it.answer)) hiddenOk++; else ok(false, `${it.name}: the answer ${it.answer} shows in the figure`);
  }
  const aria = (html.match(/aria-label="([^"]*)"/) || [])[1], title = (html.match(/<title>([^<]*)<\/title>/) || [])[1];
  if (aria && aria.length > 20 && aria === title && /role="img"/.test(html) && aria === alt.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;")
      && labs.filter(l => l !== "?").every(l => alt.includes(l))) altOk++;
  else ok(false, `${it.name}: alt text missing or incomplete (${aria})`);
  const vb = (html.match(/viewBox="([^"]+)"/) || [])[1];
  if (vb && vb.split(" ").map(Number).every(Number.isFinite) && +vb.split(" ")[2] > 100 && !/NaN|undefined|Infinity/.test(html)
      && html.startsWith(`<figure class="fig fig-svg"${it.f.need === "H" ? ' data-need="H"' : ""}><svg`)) svgOk++;
  else ok(false, `${it.name}: bad SVG (${vb})`);
}
ok(labelsOk === items.length, `every label appears in its question or card text, and every SVG text is a label (${labelsOk}/${items.length})`);
ok(hiddenOk === rt.length, `the answer never appears in a figure or its alt text (${hiddenOk}/${rt.length})`);
ok(altOk === items.length, `every figure has role="img", an aria-label equal to its <title>, naming every label (${altOk}/${items.length})`);
ok(svgOk === items.length, `every figure is a valid SVG with a viewBox; HELPFUL ones carry data-need="H" (${svgOk}/${items.length})`);
const unknownStyled = rt.filter(q => { const html = app.renderFig(q.fig); return /class="fu"[^>]*>\?<\/text>/.test(html) || !labelsOf(q.fig).includes("?"); });
ok(unknownStyled.length === rt.length, "every “?” is drawn in the unknown style");

// ---- 3. Roughly to scale, else "Not to scale"
const D = Math.PI / 180;
function truth(f) { // independent of the app: the real shape from the given values, or null if not enough data
  const v = k => f[k] && f[k].v != null ? f[k].v : null; let b = v("b"), hh = v("h"), c = v("c"), A = v("A") ?? v("dep");
  if (f.obs2) return { b: hh = f.obs2.d.v / (1 / Math.tan(f.obs2.a.v * D) - 1 / Math.tan(A * D)), h: hh, ratio: Math.tan(A * D) };
  if (b && hh) return { ratio: hh / b }; if (c && b) return { ratio: Math.sqrt(c * c - b * b) / b }; if (c && hh) return { ratio: hh / Math.sqrt(c * c - hh * hh) };
  if (A) return { ratio: Math.tan(A * D) }; return null;
}
let scaleOk = 0; const nts = [];
for (const it of items) {
  const html = app.renderFig(it.f), t = truth(it.f), pts = (html.match(/<polygon points="([^"]+)"/) || [])[1].split(" ").map(p => p.split(",").map(Number));
  const [E, R, T] = pts, drawn = Math.abs(T[1] - R[1]) / Math.abs(E[0] - R[0]), note = html.includes(">Not to scale<");
  const toScale = t && t.ratio >= 0.3 && t.ratio <= 2.6;
  if (note) nts.push(it.name);
  if (toScale ? (!note && Math.abs(drawn / t.ratio - 1) < 0.01) : note) scaleOk++;
  else ok(false, `${it.name}: drawn ratio ${drawn.toFixed(3)} vs real ${t && t.ratio.toFixed(3)}, note ${note}`);
}
ok(scaleOk === items.length, `drawn to scale from the given numbers, or marked “Not to scale” when distorted or not enough data (${scaleOk}/${items.length})`);
ok(["2-1cagjrt", "2-1sbo0jh", "13-0p4mvn3", "13-0biqb8d", "13-1bf09zn"].every(id => nts.includes(id)), `“Not to scale” on the 5 expected figures: ${nts.join(", ")}`);
const tw = app.renderFig(app.QBYID.get("13-08t90n5").fig), lines = [...tw.matchAll(/<line x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)" class="fs"/g)].map(m => m.slice(1).map(Number));
ok(lines.length === 2 && /<polygon/.test(tw), "two-observer tower: the second sight line and the extra ground segment are drawn");

// ---- 4. Answers still checked both ways
const plainQs = rt.filter(q => !app.isProof(q));
ok(plainQs.every(q => [q.a, ...(q.alts || [])].every(x => app.isCorrect(x, q))) && plainQs.every(q => !app.isCorrect("999", q) && !app.isCorrect("", q)),
  `figure questions: stored answers pass, "999" and empty fail (${plainQs.length})`);

// ---- 5. Cards
const c2 = app.CHAPTERS.find(c => c.id === 2), c13 = app.CHAPTERS.find(c => c.id === 13);
ok(c2.concepts[0].figs.length === 3 && c2.concepts[0].figs[0].need === "R" && c2.concepts[0].figs.slice(1).every(f => f.need === "H"), "Ch 2 C1: REQUIRED a/b/c triangle + 2 HELPFUL worked figures");
ok(c13.concepts[0].figs.length === 3 && c13.concepts[0].figs[0].need === "R" && c13.concepts[0].figs.slice(1).every(f => f.need === "H"), "Ch 13 C1: REQUIRED Hypotenuse/Opposite/Adjacent triangle + 2 HELPFUL worked figures");
app.buildSummary(c2); let sh = els.tabSummary.innerHTML;
ok((sh.match(/<figure class="fig fig-svg/g) || []).length === 3 && !sh.includes("<!--fig") && sh.includes("c² = 9 + 16 = 25"), "Ch 2 Summary: 3 figures, no markers left, worked text kept");
app.buildSummary(c13); sh = els.tabSummary.innerHTML;
ok((sh.match(/<figure class="fig fig-svg/g) || []).length === 9 && sh.includes("Opp = 10 × sin 35°") && sh.includes("θ = sin⁻¹(5/13)"), "Ch 13 Summary: 9 figures (C1 to C4), worked text kept");
ok(/>Hypotenuse<\/text>/.test(sh) && />Opposite<\/text>/.test(sh) && />Adjacent<\/text>/.test(sh) && />θ<\/text>/.test(sh), "Ch 13 C1 figure names the three sides and θ");

// ---- 6. Practice cards
const q2 = app.QBYID.get("2-172168c"), q13 = app.QBYID.get("13-15g989g");
app.cq = [q2, q13, app.QBYID.get("2-0bvcykf")]; app.buildQuestions(); const ph = els.tabPractice.innerHTML;
ok(ph.includes(`<div class="q-text">${q2.q}</div><figure class="fig fig-svg"><svg`) && ph.includes(`<div class="q-text">${q13.q}</div><figure class="fig fig-svg" data-need="H"><svg`), "Practice: figures sit under the question text (REQUIRED without data-need, HELPFUL with it)");
ok((ph.match(/<figure/g) || []).length === 2, "Practice: a question without a figure has none");

// ---- 7. Show diagrams setting
ok(app.show === true && !body.classList.contains("no-helpful"), "Show diagrams is on by default");
els.meView.innerHTML = ""; app.renderMe();
ok(/<h3>Diagrams<\/h3>/.test(els.meView.innerHTML) && /aria-pressed="true" onclick="setShowDiagrams\(true\)">Show diagrams: on</.test(els.meView.innerHTML), "Me panel has a Diagrams section, “on” pressed");
app.setShowDiagrams(false);
ok(app.show === false && store.y9showDiagrams === "0" && body.classList.contains("no-helpful"), "turning it off saves y9showDiagrams=0 and hides HELPFUL figures (body.no-helpful)");
ok(/aria-pressed="true" onclick="setShowDiagrams\(false\)">Off</.test(els.meView.innerHTML), "Me panel shows Off pressed");
ok(h.includes('body.no-helpful .fig[data-need="H"]{display:none;}') && !/body\.no-helpful \.fig\{/.test(h), "CSS hides only HELPFUL figures; REQUIRED always show");
const b2 = boot({ y9showDiagrams: "0" });
ok(b2.app.show === false, "the setting is read back on the next visit");
app.setShowDiagrams(true);
ok(app.show === true && store.y9showDiagrams === "1" && !body.classList.contains("no-helpful"), "turning it on again shows them");

// ---- 8. Gallery
app.renderGallery(); const g = els.meView.innerHTML;
const figQs = all.filter(q => q.fig);
ok((g.match(/class="me-box gal-item"/g) || []).length === figQs.length + cardFigs.length, `gallery shows every figure: ${figQs.length} questions + ${cardFigs.length} card figures`);
ok(figQs.every(q => g.includes(`id="g_${q.id}"`)) && /Alt text: /.test(g), "gallery lists each question with its ID and alt text");
ok((g.match(/>Answer: /g) || []).length === figQs.length && /Answer: 12</.test(g), `on localhost the gallery shows every question's answer (${(g.match(/>Answer: /g) || []).length})`);
for (const host of ["127.0.0.1", "acdc72.github.io", "localhost.example.com", "example.com"]) {
  const bx = boot({}, host); bx.app.renderGallery(); const gx = bx.els.meView.innerHTML, n = (gx.match(/>Answer: /g) || []).length;
  const local = host === "127.0.0.1";
  ok(local ? n === figQs.length : n === 0 && (gx.match(/class="me-box gal-item"/g) || []).length === figQs.length + cardFigs.length && /Alt text: /.test(gx) && /Answers are shown only when/.test(gx),
    `gallery on ${host}: ${local ? "answers shown" : "figures and alt text, no answers"} (${n} answers)`);
}
ok(h.includes('.gallery .fig[data-need="H"]{display:block!important;}'), "gallery shows HELPFUL figures even when the setting is off");
ok(app.gallery === true, "gallery mode is on");
els.meView.innerHTML = ""; app.renderMe(); ok(/Diagram gallery/.test(els.meView.innerHTML), "a refresh of the Me view (e.g. after sign-in) keeps the gallery");
app.goHome(); ok(app.gallery === false, "Home leaves gallery mode");
app.renderGallery(); app.openMe(); ok(app.gallery === false && /<h3>Diagrams<\/h3>/.test(els.meView.innerHTML), "the Me button shows the Me panel, not the gallery");
ok(/applyDiagramPref\(\);if\(typeof location!=='undefined'&&\/\[\?&\]gallery\\b\/\.test\(location\.search\)\)setTimeout\(renderGallery,0\);\r?\nloadProgress\(\);renderHome\(\);\r?\n<\/script>/.test(h), "?gallery opens the gallery after the home page loads");

// ---- 9. Check button at 320px
ok(/\.q-input\{flex:1;min-width:0;/.test(h), "the answer input can shrink, so Check fits at 320px");

console.log(`diagram step-1 tests: ${pass} passed, ${fail} failed`); fails.forEach(f => console.log("  FAIL " + f));
console.log(`RESULT ${pass}/${pass + fail}`);
process.exit(fail ? 1 : 0);
