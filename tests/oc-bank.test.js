// Phases 4b-1 and 4b-2: the OC-style question bank (content/oc.js, docs/oc-questions-review.md) and its place in the OC mock
// test (docs/mock-test-4a.md), as the app sees it with a mocked page (signed out). Checks:
//  1. content/oc.js: the schema of every question (q, 5 different options, key A-E, hint ending "So the answer is X: <option>.",
//     strategy, figure of an existing type, strand, topic, type; no why notes in the app), the mix of each batch of 50 (batch 1
//     = the first 50, batch 2 the next 50, batch 3 the last 50: strands 25 / 17 / 8, types, at most 8 of a topic, keys 8-12; batch 2 at least 4 new (batch 3 at least 3)
//     topics) and of the bank (at most 20 of a topic), IDs unique and "oc-" + hashId("oc|" + (idq or q)), the same IDs as the
//     review doc, every question of the base ref (OC_BASE_REF, default origin/main) byte-identical and in its place, the version;
//  2. oc is not a course: not in COURSES or the picker, and no oc question, hint or figure in any course's units, home,
//     Practice, Review mistakes (even with an oc ID planted in the mistakes book), Today or the gallery; the bank is not
//     loaded on the s3 home, only when a paper is built (and when a paper with oc questions is reviewed);
//  3. 1000 seeded papers with MOCK_BLUEPRINT (4b-3: oc 20 = 10 / 7 / 3 + s3 L3 15 = 7 / 7 / 1), unit cap 2 for s3 units and oc
//     topics, no neighbours of one unit or topic, keys 5-9, nothing relaxed; no-repeat over 2 papers covers both sources;
//  4. reviews: an oc question shows its question, figure, options, the answer given, the key, the hint and the strategy; an
//     old all-s3 attempt still cleans and reviews (without loading the bank); an oc ID no longer in the bank says so;
//  5. content/s2.js, s3.js, s4.js and their versions byte-identical to main; index.html differs from main only inside the
//     OC mock test section;
// then deliberate faults (a wrong key, a duplicate option, an oc question in Practice, an oc figure in the gallery, a stale
// version, the bank loaded on the s3 home). Usage: node oc-bank.test.js [index.html]
const fs = require("fs"), path = require("path"), crypto = require("crypto"), { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const script = h => [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(HTML);
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0); };
if (!/const OC_BANK=/.test(CODE)) { ok(true, "this page has no OC bank yet (main before Phase 4b-1): nothing to check"); done(); }
const realTimeout = setTimeout, wait = ms => new Promise(r => realTimeout(r, ms));
const NOW0 = Date.parse("2026-12-15T09:00:00+11:00"); let NOW = NOW0;
const OC_FILE = path.join(ROOT, "content", "oc.js"), OC_TEXT = fs.readFileSync(OC_FILE, "utf8");
const BASE_REF = process.env.OC_BASE_REF || "origin/main";
const gitShow = rel => { for (const ref of [BASE_REF, "origin/main", "main"]) { try { return execSync(`git show ${ref}:${rel}`, { cwd: ROOT, maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {} } return null; };

function boot(src, store = {}, files = {}) {
  const raw = {}, loads = []; let A;
  const cl = () => ({ toggle() {}, add() {}, remove() {}, contains() { return false; } });
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: cl(), append() {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, focus() {} });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: cl() }), querySelectorAll: () => [], addEventListener() {},
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: cl(), appendChild() {}, setAttribute() {}, remove() {} }),
    head: { appendChild(s) { const f = String(s.src).split("?")[0]; loads.push(f); realTimeout(() => { const text = f in files ? files[f] : (fs.existsSync(path.join(ROOT, f)) ? fs.readFileSync(path.join(ROOT, f), "utf8") : null);
      if (text != null) { new Function("registerCourseContent", "registerMockBank", text)(A.registerCourseContent, A.registerMockBank); s.onload && s.onload(); } else s.onerror && s.onerror(); }, 0); } },
    body: { appendChild() {}, classList: cl() } };
  const D = function (...a) { return a.length ? new Date(...a) : new Date(NOW); }; D.now = () => NOW; D.parse = Date.parse; D.UTC = Date.UTC; D.prototype = Date.prototype;
  globalThis.__toasts = [];
  A = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout", "setInterval", "clearInterval", "Date", src +
    `;showToast=t=>globalThis.__toasts.push(t);return {COURSES,readyCourses,coursePickHtml,courseById,switchCourse,registerCourseContent,registerMockBank,loadOcBank,OC_BANK,hashId,renderFig,renderHome,goHome,openChapter,openReview,renderGallery,openMe,renderToday,
      MOCK_BLUEPRINT,mkPool,mkBuild,mkQ,mkStart,mkChoose,mkGo,mkFinish,mkResult,mkCurrent,mkTick,cleanMock,mkScore,
      get mkRun(){return mkRun},get mockTests(){return mockTests},set mockTests(v){mockTests=v},set mistakes(v){mistakes=v},get mistakes(){return mistakes},get history(){return history},get goalByDay(){return goalByDay},
      get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},get CHBYID(){return CHBYID},get currentQuestions(){return currentQuestions},get galleryMode(){return galleryMode}};`)(
    document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } }, undefined, { scrollTo() {}, addEventListener() {} }, { onLine: true },
    { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0, () => 7, () => {}, D);
  return { A, el, store, loads, raw };
}
async function bootS3(src = CODE, store = {}, files = {}) { const b = boot(src, store, files); b.A.renderHome(); await b.A.switchCourse("s3"); await wait(5); return b; }
const allHtml = b => Object.values(b.raw).map(x => String(x.innerHTML) + "\n" + String(x.textContent)).join("\n");

// the bank as the file holds it
let BANKX = null; new Function("registerCourseContent", "registerMockBank", OC_TEXT)(() => {}, x => { BANKX = x; });
const QS = BANKX ? BANKX.questions : [];
const STRANDS = { "Number and algebra": 25, "Measurement and space": 17, "Statistics and probability": 8 }, TYPES = ["word", "pattern", "spatial", "data"];
const FIG_TYPES = new Set(["squares", "cubes", "net", "column", "picture", "dotplot", "freqtable", "twoway", "venn", "sector", "polygon", "numberline", "gridmap", "clock", "fraction", "angpoint", "rectilinear", "ruler", "jug", "dial", "timeline", "line", "grid"]);
const NB = 3;   // batches of 50 (Phase 4b-3)
const NEW_MIN = [0, 4, 3];   // topics no earlier batch has: batch 2 at least 4, batch 3 at least 3
// the mix this phase sets (docs/mock-test-4a.md 9): the app's MOCK_BLUEPRINT must be exactly this
const WANT = { oc: { "Number and algebra": 10, "Measurement and space": 7, "Statistics and probability": 3 }, course: { "Number and algebra": 7, "Measurement and space": 7, "Statistics and probability": 1 } };
const OC_N = 20;
const KEYS = new Set(["s", "q", "mc", "a", "h", "strategy", "fig", "strand", "topic", "type", "idq"]);
function schemaBad(qs) {
  const bad = [];
  qs.forEach((q, i) => {
    const w = m => bad.push(`#${i} ${m}`);
    if (q.s !== "OC" || typeof q.q !== "string" || !q.q.trim()) w("level or question");
    if (!Array.isArray(q.mc) || q.mc.length !== 5 || new Set(q.mc.map(o => String(o).trim().toLowerCase())).size !== 5 || q.mc.some(o => typeof o !== "string" || !o.trim())) w("not 5 different options");
    if (!/^[A-E]$/.test(q.a)) w("key");
    else if (typeof q.h !== "string" || !q.h.endsWith(`<br>So the answer is ${q.a}: ${q.mc["ABCDE".indexOf(q.a)].replace(/\.$/, "")}.`) || q.h.endsWith("..") || (q.h.match(/<br>/g) || []).length < 2) w("hint does not end with the key's option");
    if (typeof q.strategy !== "string" || !q.strategy) w("strategy");
    if (q.fig && (typeof q.fig !== "object" || !FIG_TYPES.has(q.fig.t) || !["R", "H"].includes(q.fig.need))) w("figure type");
    if (!(q.strand in STRANDS) || typeof q.topic !== "string" || !q.topic || !TYPES.includes(q.type)) w("strand, topic or type");
    if (Object.keys(q).some(k => !KEYS.has(k))) w("a field the app must not have: " + Object.keys(q).filter(k => !KEYS.has(k)));
  });
  return bad;
}

(async () => {
  // ---- 1. the file
  ok(QS.length === NB * 50 && BANKX.id === "oc" && BANKX.level === "OC", `content/oc.js: registerMockBank({id:'oc', level:'OC'}) with ${QS.length} questions (${NB} batches of 50)`);
  const sb = schemaBad(QS);
  ok(!sb.length, "schema: every question has q, 5 different options, a key A–E, a hint of at least 3 lines ending \"So the answer is X: <option>.\", a strategy, a figure of an existing type (if any), strand, topic, type, and no why notes" + (sb.length ? ` — ${sb.slice(0, 3)}` : ""));
  const cnt = (qs, f) => qs.reduce((o, q) => (o[f(q)] = (o[f(q)] || 0) + 1, o), {});
  for (let b = 0; b < NB; b++) {
    const qs = QS.slice(50 * b, 50 * b + 50), sc = cnt(qs, q => q.strand), tc = cnt(qs, q => q.type), tp = cnt(qs, q => q.topic), kc = cnt(qs, q => q.a);
    const earlier = new Set(QS.slice(0, 50 * b).map(q => q.topic)), fresh = Object.keys(tp).filter(t => !earlier.has(t));
    ok(JSON.stringify(Object.keys(STRANDS).map(k => sc[k])) === JSON.stringify(Object.values(STRANDS)) && TYPES.every(t => tc[t] >= 8) && (b ? fresh.length >= NEW_MIN[b] : Object.keys(tp).length >= 8) && Math.max(...Object.values(tp)) <= 8
      && "ABCDE".split("").every(L => kc[L] >= 8 && kc[L] <= 12), `batch ${b + 1} mix: strands 25 / 17 / 8, every type at least 8 (${JSON.stringify(tc)}), ${b ? fresh.length + " topics no earlier batch has (at least " + NEW_MIN[b] + ")" : Object.keys(tp).length + " topics"}, at most 8 in one, keys 8–12 each (${JSON.stringify(kc)})`);
  }
  { const tp = cnt(QS, q => q.topic), ts = {}; QS.forEach(q => (ts[q.topic] = ts[q.topic] || new Set()).add(q.strand));
    ok(Math.max(...Object.values(tp)) <= 20 && Object.values(ts).every(x => x.size === 1), `the bank: at most 20 questions in one topic, each topic in one strand (${JSON.stringify(tp)})`); }
  const b0 = boot(CODE);
  { // Phase 4b-3: every figure is drawn (the engine returns "" for a figure it refuses, e.g. a ruler with mm marks over 14 cm)
    const nf = QS.filter(q => q.fig), empty = nf.filter(q => !b0.A.renderFig(q.fig)).map(q => q.q.slice(0, 40));
    ok(nf.length > 0 && !empty.length, `figures: every one of the ${nf.length} oc figures is drawn by renderFig` + (empty.length ? ` — not drawn: ${empty.slice(0, 3).join(" | ")}` : "")); }
  const ids = QS.map(q => "oc-" + b0.A.hashId("oc|" + (q.idq || q.q)));
  ok(new Set(ids).size === QS.length && ids.every(id => /^oc-[0-9a-z]{7}$/.test(id)), `IDs: ${QS.length} different oc- IDs, "oc-" + hashId("oc|" + (idq or q))`);
  const docIds = [...fs.readFileSync(path.join(ROOT, "docs", "oc-questions-review.md"), "utf8").matchAll(/^##### `(oc-[0-9a-z]{7})`/gm)].map(m => m[1]);   // question headers only (a "Replaces" note names an old ID)
  ok(docIds.length === ids.length && JSON.stringify([...docIds].sort()) === JSON.stringify([...ids].sort()), "IDs: the same IDs as the question headers of docs/oc-questions-review.md (the reviewed list, grouped by strand and topic)");
  const mainOc = gitShow("content/oc.js");
  if (mainOc) { let mq = []; new Function("registerCourseContent", "registerMockBank", mainOc.toString("utf8"))(() => {}, x => { mq = x.questions; });
    const mids = mq.map(q => "oc-" + b0.A.hashId("oc|" + (q.idq || q.q))); ok(mids.every(id => ids.includes(id)), `IDs stable: every ID of ${BASE_REF}'s content/oc.js is still here (${mids.length})`);
    const same = mq.filter((q, i) => JSON.stringify(q) === JSON.stringify(QS[i])).length;
    ok(same === mq.length, `the base ref's ${mq.length} questions (${BASE_REF}) are byte-identical and in the same places (text, options, keys, hints, figures): ${same} of ${mq.length}`); }
  else { ok(true, "IDs stable: the base ref has no content/oc.js yet (the first batch); later batches are checked against it"); ok(true, "the base ref has no questions to keep byte-identical"); }
  const v = crypto.createHash("sha256").update(fs.readFileSync(OC_FILE)).digest("hex").slice(0, 10);
  ok(b0.A.OC_BANK.version === v && b0.A.OC_BANK.file === "content/oc.js", `version: OC_BANK.version = ${v}, the first 10 hex of the sha256 of content/oc.js`);
  // the idq rule: a reworded question with idq keeps its ID
  { const q = { ...QS[0], q: QS[0].q + " (reworded)", idq: QS[0].q }, x = { id: "oc", level: "OC", questions: [q] }, b = boot(CODE); b.A.registerMockBank(x);
    ok(b.A.OC_BANK.questions[0].id === ids[0], "idq: a reworded question that keeps its old text in idq keeps its ID"); }

  // ---- 2. not a course; nothing outside the mock test
  const reach = async (src = CODE) => {
    const out = [];
    const b = boot(src); b.A.renderHome();
    if (b.A.COURSES.some(c => c.id === "oc") || b.A.readyCourses().some(c => c.id === "oc") || /data-course="oc"/.test(b.A.coursePickHtml())) out.push("picker");
    if (b.A.OC_BANK.loaded || b.loads.some(f => /oc\.js/.test(f))) out.push("loaded at start-up");
    for (const id of ["y9", "s2", "s4", "s3", "y9", "s2", "s4"]) {   // then every course again with the bank in memory
      await b.A.switchCourse(id); await wait(3); b.A.renderHome();
      if (id === "s3" && (b.A.OC_BANK.loaded || b.loads.some(f => /oc\.js/.test(f)))) out.push("loaded on the s3 home");
      if (id === "s3") await b.A.loadOcBank();   // from here on the bank is in memory: it must still reach nothing
      const oq = b.A.OC_BANK.questions, txt = new Set(oq.map(q => q.q)), hints = oq.map(q => q.h.slice(0, 40));
      if (b.A.CHAPTERS.some(u => u.questionPool.some(q => /^oc-/.test(q.id) || txt.has(q.q))) || [...b.A.QBYID.keys()].some(k => /^oc-/.test(k))) out.push(id + " units");
      for (const u of b.A.CHAPTERS) { b.A.openChapter(u); if (b.A.currentQuestions.some(q => q && (/^oc-/.test(q.id) || txt.has(q.q)))) { out.push(id + " practice"); break; } }
      b.A.mistakes = Object.fromEntries(oq.slice(0, 5).map(q => [q.id, { added: "2026-12-14", days: [] }])); b.A.openReview(null);
      if (b.A.currentQuestions.some(q => q && /^oc-/.test(q.id))) out.push(id + " review mistakes"); b.A.mistakes = {};
      b.A.goHome(); b.A.renderToday(); b.A.renderGallery();
      const html = allHtml(b);
      if (oq.length && (oq.some(q => html.includes(q.q)) || hints.some(h => html.includes(h)) || /id="g_oc-/.test(html))) out.push(id + " page text (home, Today, gallery)");
      b.A.goHome();
    }
    return { out, loaded: b.A.OC_BANK.loaded };
  };
  {
    const R = await reach();
    ok(!R.out.length && R.loaded, "oc is not a course: not in COURSES or the picker; not loaded at start-up or on the s3 home; with the bank in memory no oc question, hint or figure is in any course's units, Practice, Review mistakes (oc IDs planted in the mistakes book), home, Today or the gallery" + (R.out.length ? ` — ${R.out}` : ""));
  }
  {
    const b = await bootS3();
    ok(!b.A.OC_BANK.loaded && !b.loads.some(f => /oc\.js/.test(f)), "s3 home with the mock card: the OC bank is not loaded");
    const first = b.A.mkStart("timed"); ok(first === false && !b.A.mkRun && b.loads.filter(f => /oc\.js/.test(f)).length === 1, "Timed: the first tap loads content/oc.js (once) before the paper is built");
    await wait(10);
    const r = b.A.mkRun, oc = r ? r.qids.filter(id => /^oc-/.test(id)) : [];
    ok(r && b.A.OC_BANK.loaded && oc.length === OC_N && r.qids.length === 35, `then the paper starts: 35 questions, ${oc.length} from the OC bank (MOCK_BLUEPRINT: ${OC_N})`);
    const tv = () => b.el("testView").innerHTML; const k = r.qids.findIndex(id => /^oc-/.test(id)), q = b.A.mkQ(r.qids[k]); b.A.mkGo(k);
    ok(tv().includes(q.q) && q.mc.every(o => tv().includes(o)) && !tv().includes(q.h.slice(0, 30)) && !/Strategy:/.test(tv()), "an oc question on the test screen: its question and 5 options, no hint, no strategy");
    ok(q.fig ? /<figure|<svg|<table/.test(tv()) : true, "an oc question's figure is drawn on the test screen (when it has one)");
  }
  {
    // a failed load: a message, no paper, and the next tap tries again
    const files = { "content/oc.js": null }, bb = await bootS3(CODE, {}, files);
    bb.A.mkStart("untimed"); await wait(10); const fail = !bb.A.mkRun && !bb.A.OC_BANK.loaded && globalThis.__toasts.some(t => /Could not load the test questions/.test(t));
    delete files["content/oc.js"]; bb.A.mkStart("untimed"); await wait(10);
    ok(fail && bb.A.mkRun && bb.loads.filter(f => /oc\.js/.test(f)).length === 2, "the bank cannot load: \"Could not load the test questions…\", no paper; the next tap loads it and starts");
  }
  // ---- 3. 1000 seeded papers, both sources
  const b3 = await bootS3(); await b3.A.loadOcBank(); const A = b3.A, pool = A.mkPool();
  const SRC = Object.fromEntries(A.MOCK_BLUEPRINT.sources.map(x => [x.id, x.strands])), MIX = A.MOCK_BLUEPRINT.sources.map(x => `${x.id} ${x.n} (${Object.values(x.strands).join(" / ")})`).join(" + ");
  const info = id => { const q = A.mkQ(id), o = /^oc-/.test(id); return q && { src: o ? "oc" : "course", unit: o ? "oc:" + q.topic : "u" + q.ch, strand: o ? q.strand : A.CHBYID.get(q.ch).strand, key: q.a, s: q.s }; };
  const rules = (p, recent = new Set()) => { const bad = [], x = p.qids.map(info);
    if (p.qids.length !== 35 || new Set(p.qids).size !== 35 || x.some(z => !z || z.s !== (z.src === "oc" ? "OC" : "L3"))) bad.push("count");
    for (const [s, want] of Object.entries(SRC)) for (const [st, n] of Object.entries(want)) if (x.filter(z => z.src === s && z.strand === st).length !== n) bad.push("strands");
    const u = {}; x.forEach(z => u[z.unit] = (u[z.unit] || 0) + 1); if (Object.values(u).some(n => n > 2)) bad.push("cap");
    if (x.some((z, i) => i && x[i - 1].unit === z.unit)) bad.push("adjacency");
    const k = {}; x.forEach(z => k[z.key] = (k[z.key] || 0) + 1); if ("ABCDE".split("").some(L => (k[L] || 0) < 5 || (k[L] || 0) > 9)) bad.push("keys");
    if (p.qids.some(id => recent.has(id))) bad.push("no-repeat"); if (p.relaxed.length) bad.push("relaxed");
    return [...new Set(bad)]; };
  const tally = (n, seed0 = 1) => { const out = {}, seen = new Set(); let fails = 0;
    for (let s = seed0; s < seed0 + n; s++) { const p = A.mkBuild(A.MOCK_BLUEPRINT, pool, new Set(), s); const b = p ? rules(p) : ["none"]; if (p) p.qids.forEach(id => seen.add(id)); b.forEach(z => out[z] = (out[z] || 0) + 1); if (b.length) fails++; }
    return { fails, out, seen }; };
  const T = tally(1000);
  ok(T.fails === 0 && JSON.stringify(SRC) === JSON.stringify(WANT), `1000 seeded papers: ${MIX}; at most 2 per s3 unit or oc topic; no neighbours of one unit or topic; keys 5–9; nothing relaxed (${JSON.stringify(T.out)})`);
  ok(QS.every((q, i) => T.seen.has(ids[i])), `every one of the ${QS.length} oc questions appears in at least one of the 1000 papers`);
  { let bad = 0; const papers = [];
    for (let s = 1; s <= 300; s++) { const recent = new Set(papers.slice(-2).flat()), p = A.mkBuild(A.MOCK_BLUEPRINT, pool, recent, 7000 + s); if (!p || rules(p, recent).length) bad++; papers.push(p ? p.qids : []); }
    ok(bad === 0, "300 papers in a row: none shares an oc or s3 question with the 2 before it, every other rule met"); }

  // ---- 4. reviews
  const p1 = A.mkBuild(A.MOCK_BLUEPRINT, pool, new Set(), 42);
  {
    const mk = (qids, n) => ({ id: "mk-" + (1e9 + n).toString(36) + "-abcdef", startedAt: new Date(NOW + n * 60000).toISOString(), finishedAt: new Date(NOW + n * 60000 + 600000).toISOString(),
      mode: "untimed", secondsUsed: 600, autoSubmitted: false, qids, answers: qids.map(() => "A"), flagsCount: 0, score: 0, relaxed: [] });
    const t = mk(p1.qids, 1); A.mockTests = A.cleanMock([t]);
    ok(A.mockTests.length === 1 && A.mockTests[0].qids.join() === p1.qids.join(), "cleaning keeps a paper with oc- IDs (the mockTests shape is unchanged)");
    A.mkResult(t.id); const rv = b3.el("testView").innerHTML;
    const k = p1.qids.findIndex(id => /^oc-/.test(id) && A.mkQ(id).a !== "A"), q = A.mkQ(p1.qids[k]), blk = rv.split(`data-q="${p1.qids[k]}"`)[1] || "";
    const part = blk.split('class="mk-rev"')[0];
    ok(k >= 0 && part.includes(q.q) && q.mc.every(o => part.includes(o)) && /Your answer: <b>A<\/b>/.test(part) && part.includes(`Correct answer: <b>${q.a}</b>`) && part.includes(q.h.slice(0, 40)) && part.includes("Strategy: " + q.strategy) && (!q.fig || /<figure|<svg|<table/.test(part)),
      "review of an oc question: the question, its figure, the 5 options, the answer given, the key and its option, the hint and the strategy");
    // an old all-s3 attempt (4a): cleans and reviews without loading the bank
    const c = await bootS3(); const s3pool = c.A.CHAPTERS.flatMap(u => u.questionPool.filter(q => q.s === "L3").map(q => q.id));
    const old = mk(s3pool.slice(0, 35), 2); c.A.mockTests = c.A.cleanMock([old]); c.A.mkResult(old.id); const orv = c.el("testView").innerHTML;
    ok(c.A.mockTests.length === 1 && /id="mkReview"/.test(orv) && (orv.match(/class="mk-rev"/g) || []).length === old.qids.filter(id => c.A.QBYID.get(id).a !== "A").length && !c.A.OC_BANK.loaded && !c.loads.some(f => /oc\.js/.test(f)),
      "an old all-s3 attempt (Phase 4a): cleaned, reviewed (every wrong one listed), and the OC bank is not loaded for it");
    // a later review of an oc paper on a fresh page loads the bank first
    const d = await bootS3(); d.A.mockTests = d.A.cleanMock([t]); d.A.mkResult(t.id); const before = d.el("testView").innerHTML; await wait(10);
    ok(d.A.OC_BANK.loaded && d.el("testView").innerHTML.includes(q.q) && !before.includes("mk-gone"), "on a fresh page, the review of a paper with oc questions loads the bank first, then shows them (never \"no longer in the course\")");
    // an oc ID no longer in the bank
    const gone = mk(p1.qids.map((id, i) => i === k ? "oc-zzzzzzz" : id), 3); A.mockTests = A.cleanMock([gone]); A.mkResult(gone.id);
    ok(/mk-gone/.test(b3.el("testView").innerHTML) && /no longer in the course/.test(b3.el("testView").innerHTML) && A.mkScore(gone.qids, gone.qids.map(id => (A.mkQ(id) || {}).a || "A")) === 34, "an oc ID no longer in the bank: \"no longer in the course\", and it is never counted right");
  }
  // the whole flow with oc questions: answers scored with the oc keys; nothing in Today, the goal or Review mistakes
  {
    const e = await bootS3(); e.A.mkStart("untimed"); await wait(10); const r = e.A.mkRun, h0 = JSON.stringify([e.A.history, e.A.goalByDay, e.A.mistakes]);
    r.qids.forEach((id, i) => { e.A.mkGo(i); e.A.mkChoose(/^oc-/.test(id) ? e.A.mkQ(id).a : "") ; });
    e.A.mkFinish(false); const t = e.A.mockTests[e.A.mockTests.length - 1];
    ok(t && t.score === OC_N && t.qids.filter(id => /^oc-/.test(id)).length === OC_N && JSON.stringify([e.A.history, e.A.goalByDay, e.A.mistakes]) === h0, `a paper with only its ${OC_N} oc questions answered right scores ${OC_N}; nothing in Today, the goal or Review mistakes`);
  }

  // ---- 5. no other content change; index.html changed only in the mock section
  const noCards = b => { let d; new Function("registerCourseContent", String(b))(x => d = x); d.units.forEach(u => delete u.concepts); return JSON.stringify(d); };   // s3-summary-cards changes the Summary cards of s3 only: everything else in the file is compared
  for (const c of ["s2", "s3", "s4"]) {
    const main = gitShow(`content/${c}.js`), here = fs.readFileSync(path.join(ROOT, "content", c + ".js")), vv = crypto.createHash("sha256").update(here).digest("hex").slice(0, 10);
    ok(main && (c === "s3" ? noCards(main) === noCards(here) : Buffer.compare(main, here) === 0) && b0.A.courseById(c).version === vv, `content/${c}.js ${c === "s3" ? "equal to main apart from its Summary cards" : "byte-identical to main"}, version ${vv}`);
  }
  {
  // PR 8b (Year 10 mock test): these are the only lines inside the OC mock test section that PR 8b changes (the hooks that separate an OC result from a Year 10 result:
  // cleanMockOne, ocTests, mkHere, mkBusy, mkBusyMsg, mkBlock, mkRecent, mkOnReturn, mkResult, mkHomeHtml, mkParentHtml). They are listed exactly, old line and new line, and are not counted.
  // Any other change inside the section still fails as before.
  const PR8B_OLD = ["function cleanMockOne(t){if(!isObj(t))return null;const id=typeof t.id==='string'&&MK_ID_RE.test(t.id)?t.id:'',startedAt=cleanIso(t.startedAt),finishedAt=cleanIso(t.finishedAt);", "const mkHere=()=>!!(ACTIVE&&ACTIVE.mock&&ACTIVE.loaded);", "const mkBusy=()=>!!mkCurrent();", "const MK_BUSY_MSG='Finish or discard the OC mock test first.';", "function mkBlock(){if(!mkBusy())return false;showToast(MK_BUSY_MSG);return true;}", "function mkRecent(bp=MOCK_BLUEPRINT){const by=new Map();for(const p of [...mkPapers(),...mockTests])by.set(p.id,p);", "function mkOnReturn(){const r=mkCurrent();if(r&&mkLeft(r)<=0){mkFinish(true);return true;}return false;}", "function mkResult(id){const t=mockTests.find(x=>x.id===id);if(!t)return goHome();if(mkNeedOc(t.qids))return mkWithOc(()=>mkResult(id));reviewMode=false;galleryMode=false;showView('testView');document.getElementById('navTitle').textContent='OC mock test';mkShown=null;", "function mkHomeHtml(){const r=mkCurrent(),last=mockTests[mockTests.length-1],e=esc;", "function mkParentHtml(list){const e=esc,L=[...(Array.isArray(list)?list:[])].reverse();let h='<section class=\"me-box\" id=\"phMock\"><h3>OC mock tests</h3>';"];
  const PR8B_NEW = ["function cleanMockOne(t){if(!isObj(t))return null;if('paper' in t)return ymCleanOne(t);  // a Year 10 mock test", "  const id=typeof t.id==='string'&&MK_ID_RE.test(t.id)?t.id:'',startedAt=cleanIso(t.startedAt),finishedAt=cleanIso(t.finishedAt);", "const ocTests=()=>mockTests.filter(t=>!t.paper);  // a Year 10 mock test has a paper field", "const mkHere=()=>!!(ACTIVE&&ACTIVE.mock===true&&ACTIVE.loaded);", "const mkBusy=()=>!!(mkCurrent()||ymCurrent());", "const MK_BUSY_MSG='Finish or discard the OC mock test first.',mkBusyMsg=()=>ymHere()?'Finish or discard the mock test first.':MK_BUSY_MSG;", "function mkBlock(){if(!mkBusy())return false;showToast(mkBusyMsg());return true;}", "function mkRecent(bp=MOCK_BLUEPRINT){const by=new Map();for(const p of [...mkPapers(),...ocTests()])by.set(p.id,p);", "function mkOnReturn(){const r=mkCurrent();if(r&&mkLeft(r)<=0){mkFinish(true);return true;}return ymOnReturn();}", "function mkResult(id){const t=ocTests().find(x=>x.id===id);if(!t)return goHome();if(mkNeedOc(t.qids))return mkWithOc(()=>mkResult(id));reviewMode=false;galleryMode=false;showView('testView');document.getElementById('navTitle').textContent='OC mock test';mkShown=null;", "function mkHomeHtml(){const r=mkCurrent(),last=ocTests().pop(),e=esc;", "function mkParentHtml(list){const e=esc,L=(Array.isArray(list)?list:[]).filter(t=>!t.paper).reverse();let h='<section class=\"me-box\" id=\"phMock\"><h3>OC mock tests</h3>';"];
    const mainHtml = gitShow("index.html"); const a = mainHtml ? mainHtml.toString("utf8").split("\n") : [], bL = HTML.split("\n");
    // a line diff (longest common subsequence): every changed line must be inside the OC mock test section, on both sides
    const n = a.length, m = bL.length, L = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = a[i] === bL[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const ch = { a: [], b: [] }; let i = 0, j = 0;
    while (i < n || j < m) { if (i < n && j < m && a[i] === bL[j]) { i++; j++; } else if (j < m && (i === n || L[i][j + 1] >= L[i + 1][j])) ch.b.push(j++); else ch.a.push(i++); }
    const sec = lines => [lines.findIndex(x => x.startsWith("// ---- OC mock test")), lines.findIndex(x => x.startsWith("// ---- Views: Me panel"))];
    const [a0, a1] = sec(a), [c0, c1] = sec(bL), out = [...ch.a.filter(k => k <= a0 || k >= a1).map(k => "main " + (k + 1)), ...ch.b.filter(k => k <= c0 || k >= c1).map(k => "here " + (k + 1))];
    // PR #47 (Year 9 additions): this check belongs to PR #45, which changed only the OC mock test section. It is limited so that it
    // does not block later PRs: when a change touches a line of the section, every changed line must still be inside it (as
    // before); when no line of the section changes, the section is main's, byte for byte, and other PRs have their own suites.
    const inSec = [...ch.a.filter(k => k > a0 && k < a1 && !PR8B_OLD.includes(a[k])), ...ch.b.filter(k => k > c0 && k < c1 && !PR8B_NEW.includes(bL[k]))];
    const hooks = ch.a.filter(k => k > a0 && k < a1 && PR8B_OLD.includes(a[k])).length + ch.b.filter(k => k > c0 && k < c1 && PR8B_NEW.includes(bL[k])).length;
    ok(mainHtml && a0 > 0 && c0 > 0 && (!inSec.length || !out.length),
      inSec.length ? `index.html: ${ch.a.length} lines out and ${ch.b.length} lines in, all inside the OC mock test section (no figure engine, marking, course or other change)` + (out.length ? ` — outside: ${out.slice(0, 5)}` : "")
        : `index.html: the OC mock test section is main's, line for line` + (hooks ? ` except the ${hooks} hook lines of PR 8b listed in PR8B_OLD and PR8B_NEW` : "") + ` (${ch.a.length} lines out and ${ch.b.length} lines in); the "only inside the section" limit applies to any other change of the section`);
  }

  // ---- deliberate faults
  const fileFault = (name, mut) => { const qs = JSON.parse(JSON.stringify(QS)); mut(qs); ok(schemaBad(qs).length > 0, `deliberate fault caught: ${name}`); };
  fileFault("a wrong key (the hint names another option)", qs => { qs[0].a = qs[0].a === "B" ? "C" : "B"; });
  fileFault("a duplicate option", qs => { qs[4].mc[1] = qs[4].mc[0]; });
  fileFault("a why note in the app's content", qs => { qs[6].why = ["added instead of multiplied"]; });
  {
    const R = await reach(CODE.replace("Object.assign(OC_BANK,{questions:x.questions,", "CHAPTERS[0].questionPool.push(...x.questions);Object.assign(OC_BANK,{questions:x.questions,"));
    ok(R.out.length > 0, `deliberate fault caught: an oc question in Practice (${R.out.slice(0, 2)})`);
    const G = await reach(CODE.replace("CHAPTERS.forEach(ch=>{const qs=ch.questionPool.filter(q=>q.fig)", "[...CHAPTERS,{num:'OC',title:'bank',concepts:[],questionPool:OC_BANK.questions}].forEach(ch=>{const qs=ch.questionPool.filter(q=>q.fig)"));
    ok(G.out.some(x => /page text/.test(x)), `deliberate fault caught: oc figures in the gallery (${G.out.slice(0, 2)})`);
    const H = await reach(CODE.replace("function renderHome(){loadProgress();", "function renderHome(){loadProgress();if(ACTIVE.mock)loadOcBank();"));
    ok(H.out.some(x => /loaded on the s3 home/.test(x)), "deliberate fault caught: the bank loaded on the s3 home");
    const bv = boot(CODE.replace(/(const OC_BANK=\{id:'oc',file:'content\/oc\.js',version:')[0-9a-f]{10}/, "$10123456789"));
    ok(bv.A.OC_BANK.version !== v, "deliberate fault caught: a stale version");
    const S = await (async () => { const b = await bootS3(CODE.replace("oc:src=>OC_BANK.questions.filter(", "oc:src=>[].filter(")); await b.A.loadOcBank(); return b.A.mkBuild(b.A.MOCK_BLUEPRINT, b.A.mkPool(), new Set(), 1); })();
    ok(S === null, "deliberate fault caught: no oc source -> no paper (the oc strand counts are never relaxed)");
  }
  done();
})();
