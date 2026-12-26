// Phase 4a: the OC mock test engine (docs/mock-test-4a.md), as the app sees it with a mocked page (signed out). Phase 4b-1:
// the paper has two sources, the OC bank (content/oc.js; Phase 4b-2: 14 questions, 7 / 5 / 2) and s3 L3 (21: 10 / 9 / 2). Checks:
//  1. 1000 seeded papers: 35 different questions, each source's count per strand, strands Number and algebra 17,
//     Measurement and space 14, Statistics and probability 4 in all; at most 2 from one s3 unit or one oc topic; no two of
//     one unit or topic next to each other; each letter the key 5-9 times; nothing relaxed;
//  2. no-repeat: a paper shares no question with the last 2 papers (finished, or discarded after the start);
//  3. relax order when the pool is forced small: no-repeat first, then adjacency; strand counts, the unit cap and the key
//     spread never (no paper then);
//  4. the same seed gives the same paper;
//  5. scoring (a blank is wrong), the review list (wrong and blank only, paper order), the saved attempt;
//  6. merge (union by id, the same id keeps the earlier finishedAt), the 100 cap, cleaning of bad data;
//  7. the test flow: start, answer, flag, move, resume state on the device, discard, course switch and Parent view blocked,
//     nothing in Today, Review mistakes, scores or Mark Done; the card only in s3;
//  9. the study pages wait during a test: a unit (concepts and practice), Review mistakes, the gallery; Home and Me stay
//     open; everything opens again after submit and after discard;
//  8. mockTests in course documents, not in Year 9's legacy copy; the visibility hook; content/s2, s3, s4.js = main;
// then deliberate faults, one per rule, must each be caught. Usage: node mock-4a.test.js [index.html]
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..");
const HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const script = h => [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/, "");
const CODE = script(HTML);
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0); };
if (!/const MOCK_BLUEPRINT=/.test(CODE)) { ok(true, "this page has no OC mock test yet (main before Phase 4a): nothing to check"); done(); }
const realTimeout = setTimeout, wait = ms => new Promise(r => realTimeout(r, ms));
const clone = x => JSON.parse(JSON.stringify(x));
let NOW = Date.parse("2026-12-15T09:00:00+11:00");

function boot(src, store = {}) {
  const raw = {}; let A;
  const cl = () => ({ toggle() {}, add() {}, remove() {}, contains() { return false; } });
  const el = id => raw[id] || (raw[id] = { id, style: {}, textContent: "", innerHTML: "", value: "", className: "", classList: cl(), append() {}, appendChild() {}, querySelectorAll: () => [], setAttribute() {}, remove() {}, focus() {} });
  const document = { getElementById: el, querySelector: () => ({ style: {}, classList: cl() }), querySelectorAll: () => [], addEventListener() {},
    createElement: t => ({ tag: t, style: {}, className: "", textContent: "", innerHTML: "", append() {}, classList: cl(), appendChild() {}, setAttribute() {}, remove() {} }),
    head: { appendChild(s) { realTimeout(() => { const f = String(s.src).split("?")[0]; if (fs.existsSync(path.join(ROOT, f))) new Function("registerCourseContent", "registerMockBank", fs.readFileSync(path.join(ROOT, f), "utf8"))(A.registerCourseContent, A.registerMockBank || (() => {})); s.onload && s.onload(); }, 0); } },
    body: { appendChild() {}, classList: cl() } };
  const D = function (...a) { return a.length ? new Date(...a) : new Date(NOW); }; D.now = () => NOW; D.parse = Date.parse; D.UTC = Date.UTC; D.prototype = Date.prototype;
  const toasts = [];
  A = new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout", "setInterval", "clearInterval", "Date", src +
    `;showToast=t=>globalThis.__toasts.push(t);return {openChapter,openReview,renderGallery,openMe,get galleryMode(){return galleryMode},COURSES,COURSE_FIELDS,accountData,courseDocData,courseById,switchCourse,useCourse,registerCourseContent,renderHome,goHome,openParent,renderParentNow,mergeData,normData,snapshot,readLocal,cleanStudent,parentStats,saveProgress,
      MOCK_BLUEPRINT,MOCK_SOURCES,mkPool,registerMockBank:typeof registerMockBank==='function'?registerMockBank:null,loadOcBank:typeof loadOcBank==='function'?loadOcBank:null,mkQ:typeof mkQ==='function'?mkQ:(id=>QBYID.get(id)),get OC_BANK(){return typeof OC_BANK==='undefined'?null:OC_BANK},mkBuild,mkRng,mkScore,cleanMock,mergeMock,mkStart,mkChoose,mkFlag,mkGo,mkSubmitAsk,mkFinish,mkTick,mkCurrent,mkRecent,mkDiscard,mkDiscardAsk,mkResume,mkHomeHtml,mkParentHtml,mkResult,mkOnReturn,mkBusy,
      get mkRun(){return mkRun},set mkRun(v){mkRun=v},get mockTests(){return mockTests},set mockTests(v){mockTests=v},get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},get CHBYID(){return CHBYID},
      get history(){return history},get mistakes(){return mistakes},get chapterScores(){return chapterScores},get progress(){return progress},get goalByDay(){return goalByDay},set parentStudents(v){parentStudents=v}};`)(
    document, { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } }, undefined, { scrollTo() {}, addEventListener() {} }, { onLine: true },
    { log() {}, warn() {}, error() {} }, { hostname: "localhost", search: "" }, () => 0, () => 7, () => {}, D);
  globalThis.__toasts = toasts;
  return { A, el, store, toasts };
}
// s3, with the OC bank loaded (Phase 4b-1: the app loads it when a paper is built or reviewed; tests/oc-bank.test.js checks that path)
async function bootS3(src = CODE, store = {}) { const b = boot(src, store); b.A.renderHome(); const r = await b.A.switchCourse("s3"); await wait(5); if (b.A.loadOcBank) await b.A.loadOcBank(); await wait(2); return Object.assign(b, { switched: r }); }

// ---- the rules, checked on one paper (spec numbers, not the page's)
const SPEC = { "Number and algebra": 17, "Measurement and space": 14, "Statistics and probability": 4 };
const SRC = { oc: { "Number and algebra": 10, "Measurement and space": 7, "Statistics and probability": 3 }, course: { "Number and algebra": 7, "Measurement and space": 7, "Statistics and probability": 1 } };
const SRC_N = { oc: 20, course: 15 };   // Phase 4b-3 (docs/mock-test-4a.md 9)
const isOc = id => /^oc-/.test(id);
function rules(A, paper, recent = new Set()) {
  const q = paper.qids.map(id => A.mkQ(id)), unit = q.map((x, i) => x && (isOc(paper.qids[i]) ? "oc:" + x.topic : x.ch)), strand = q.map((x, i) => x && (isOc(paper.qids[i]) ? x.strand : A.CHBYID.get(x.ch).strand)), bad = [];
  if (paper.qids.length !== 35 || new Set(paper.qids).size !== 35) bad.push("count");
  if (!q.every((x, i) => x && x.s === (isOc(paper.qids[i]) ? "OC" : "L3") && Array.isArray(x.mc) && /^[A-E]$/.test(x.a))) bad.push("source");
  const sc = {}; strand.forEach(s => sc[s] = (sc[s] || 0) + 1); if (JSON.stringify(Object.keys(SPEC).map(k => sc[k] || 0)) !== JSON.stringify(Object.values(SPEC)) || Object.keys(sc).length !== 3) bad.push("strands");
  for (const [src, want] of Object.entries(SRC)) { const c = {}; strand.forEach((s, i) => { if (isOc(paper.qids[i]) === (src === "oc")) c[s] = (c[s] || 0) + 1; });
    if (JSON.stringify(Object.keys(want).map(k => c[k] || 0)) !== JSON.stringify(Object.values(want))) { bad.push("strands"); break; } }
  const uc = {}; unit.forEach(u => uc[u] = (uc[u] || 0) + 1); if (Object.values(uc).some(n => n > 2)) bad.push("cap");
  if (unit.some((u, i) => i && unit[i - 1] === u)) bad.push("adjacency");
  const kc = { A: 0, B: 0, C: 0, D: 0, E: 0 }; q.forEach(x => x && kc[x.a]++); if (Object.values(kc).some(n => n < 5 || n > 9)) bad.push("keys");
  if (paper.qids.some(id => recent.has(id))) bad.push("no-repeat");
  return bad;
}
const tally = (A, n, seed0 = 1) => { const pool = A.mkPool(), out = {}; let fails = 0;
  for (let s = seed0; s < seed0 + n; s++) { const p = A.mkBuild(A.MOCK_BLUEPRINT, pool, new Set(), s); const b = p ? rules(A, p) : ["none"]; if (p && p.relaxed.length) b.push("relaxed"); b.forEach(x => out[x] = (out[x] || 0) + 1); if (b.length) fails++; }
  return { fails, out }; };
const seqRepeat = (A, n) => { const pool = A.mkPool(); let bad = 0; const papers = [];
  for (let s = 1; s <= n; s++) { const recent = new Set(papers.slice(-2).flat()), p = A.mkBuild(A.MOCK_BLUEPRINT, pool, recent, 9000 + s); if (!p || rules(A, p, recent).length || p.relaxed.length) bad++; papers.push(p ? p.qids : []); }
  return bad; };

(async () => {
  const { A, el, store } = await bootS3();
  ok(A.ACTIVE.id === "s3" && A.ACTIVE.mock === true && A.COURSES.filter(c => c.mock === true).map(c => c.id).join() === "s3" && A.COURSES.filter(c => c.mock && c.mock !== true).every(c => c.id === "y10" && c.mock === "y10") && A.COURSES.filter(c => c.mock).length <= 2,
    "registry: mock: true on s3 only; y10 has mock: 'y10' (PR 8b; a page before it has none); y9, s2, s4 have no mock test");
  const pool = A.mkPool(), poolC = pool.filter(x => x.src === "course"), poolO = pool.filter(x => x.src === "oc");
  ok(poolC.length === 144 && poolC.every(x => A.QBYID.get(x.id).s === "L3" && x.key === A.QBYID.get(x.id).a), `the pool: every s3 L3 question (${poolC.length}), key = its answer letter`);
  ok(poolO.length === A.OC_BANK.questions.length && poolO.length >= 50 && poolO.every(x => isOc(x.id) && x.unit === "oc:" + A.mkQ(x.id).topic && x.strand === A.mkQ(x.id).strand && x.key === A.mkQ(x.id).a) && pool.length === poolC.length + poolO.length,
    `the pool: every OC bank question (${poolO.length}), its topic as the unit, key = its answer letter`);
  ok(JSON.stringify(A.MOCK_BLUEPRINT.sources.map(s => [s.id, s.n, s.strands])) === JSON.stringify([["oc", SRC_N.oc, SRC.oc], ["course", SRC_N.course, SRC.course]]) && A.MOCK_BLUEPRINT.total === 35 && A.MOCK_BLUEPRINT.unitCap === 2 && A.MOCK_BLUEPRINT.keyMin === 5 && A.MOCK_BLUEPRINT.keyMax === 9 && A.MOCK_BLUEPRINT.noRepeatPapers === 2 && A.MOCK_BLUEPRINT.minutes === 40,
    "MOCK_BLUEPRINT: oc 14 (7 + 5 + 2) and s3 L3 21 (10 + 9 + 2), 35 in all, unit cap 2, keys 5-9, no repeat over 2 papers, 40 minutes");
  ok(JSON.stringify(A.MOCK_BLUEPRINT.relaxOrder) === '["no-repeat","adjacency"]', "relax order: no-repeat, then adjacency");

  // 1. 1000 seeded papers
  const T = tally(A, 1000);
  ok(T.fails === 0, `1000 seeded papers: every rule met, nothing relaxed (${JSON.stringify(T.out)})`);
  // 4. same seed
  const p1 = A.mkBuild(A.MOCK_BLUEPRINT, pool, new Set(), 42), p1b = A.mkBuild(A.MOCK_BLUEPRINT, pool, new Set(), 42), p2 = A.mkBuild(A.MOCK_BLUEPRINT, pool, new Set(), 43);
  ok(JSON.stringify(p1) === JSON.stringify(p1b) && JSON.stringify(p1) !== JSON.stringify(p2), "the same seed gives the same paper; another seed another one");
  const firsts = new Set(Array.from({ length: 50 }, (_, i) => A.mkBuild(A.MOCK_BLUEPRINT, pool, new Set(), 500 + i).qids.join()));
  ok(firsts.size === 50, "50 seeds give 50 different papers");
  // 2. no-repeat over the last 2 papers
  ok(seqRepeat(A, 300) === 0, "300 papers in a row: each shares no question with the 2 before it, every other rule met");

  // 3. relax order with a forced small pool
  const SP = "Statistics and probability", sp = pool.filter(x => x.strand === SP && x.src === "course"), spUnits = [...new Set(sp.map(x => x.unit))];
  {
    // every s3 S&P question but (places - 1) was in the last papers, so one place has no fresh question -> no-repeat must
    // relax and exactly one is reused (4b-3: 1 place, no fresh one; the oc S&P places still have fresh questions)
    const keep = spUnits.slice(0, SRC.course[SP] - 1).map(u => sp.find(x => x.unit === u).id), recent = new Set(sp.filter(x => !keep.includes(x.id)).map(x => x.id)), need = SRC.course[SP] - keep.length;
    let good = 0, n = 60;
    for (let s = 1; s <= n; s++) { const p = A.mkBuild(A.MOCK_BLUEPRINT, pool, recent, s), b = p ? rules(A, p, recent) : ["none"];
      const reused = p ? p.qids.filter(id => recent.has(id)).length : -1;
      if (p && JSON.stringify(p.relaxed) === '["no-repeat"]' && JSON.stringify(b) === '["no-repeat"]' && reused === need && keep.every(id => p.qids.includes(id))) good++; }
    ok(need >= 1 && good === n, `forced: ${keep.length} fresh s3 S&P questions for ${SRC.course[SP]} places -> no-repeat relaxed (recorded), only ${need} reused, every fresh one used, adjacency, strands, cap and keys kept (${good}/${n})`);
  }
  {
    // a tiny blueprint: 2 questions, only one unit -> adjacency must relax; with both recent, no-repeat too, in that order
    const bp = { total: 2, unitCap: 2, keyMin: 0, keyMax: 2, noRepeatPapers: 2, sources: [{ id: "t", n: 2, strands: { S: 2 } }], relaxOrder: ["no-repeat", "adjacency"] };
    const tiny = [{ id: "t-1", unit: 1, strand: "S", key: "A", src: "t" }, { id: "t-2", unit: 1, strand: "S", key: "B", src: "t" }];
    const a = A.mkBuild(bp, tiny, new Set(), 1), b = A.mkBuild(bp, tiny, new Set(["t-1"]), 1);
    ok(a && JSON.stringify(a.relaxed) === '["adjacency"]' && b && JSON.stringify(b.relaxed) === '["no-repeat","adjacency"]', "forced: one unit only -> adjacency relaxed; with a recent question as well -> both, listed no-repeat first");
    const tiny2 = [...tiny, { id: "t-3", unit: 2, strand: "S", key: "C", src: "t" }];
    const c = A.mkBuild(bp, tiny2, new Set(["t-3"]), 3);
    ok(c && JSON.stringify(c.relaxed) === '["no-repeat"]' && new Set(c.qids.map(id => tiny2.find(x => x.id === id).unit)).size === 2, "forced: adjacency is kept when relaxing no-repeat is enough (the recent question of the other unit is used)");
    ok(A.mkBuild(Object.assign({}, bp, { unitCap: 1 }), tiny, new Set(), 1) === null, "the unit cap is never relaxed: one unit, cap 1, 2 places -> no paper");
    ok(A.mkBuild(Object.assign({}, bp, { sources: [{ id: "t", n: 3, strands: { S: 3 } }], total: 3 }), tiny, new Set(), 1) === null, "strand counts are never relaxed: 3 places, 2 questions -> no paper");
    ok(A.mkBuild(Object.assign({}, bp, { keyMax: 0 }), tiny, new Set(), 1) === null, "the key spread is never relaxed: keys at most 0 times -> no paper");
  }

  // 5. scoring
  {
    const ids = p1.qids, key = id => A.mkQ(id).a, wrong = L => "ABCDE"[("ABCDE".indexOf(L) + 1) % 5];
    ok(A.mkScore(ids, ids.map(key)) === 35 && A.mkScore(ids, ids.map(() => "")) === 0 && A.mkScore(ids, ids.map(id => wrong(key(id)))) === 0, "score: all right 35, all blank 0, all wrong 0");
    const ans = ids.map((id, i) => i % 3 === 0 ? key(id) : i % 3 === 1 ? "" : wrong(key(id)));
    ok(A.mkScore(ids, ans) === 12, "score: 12 right, 12 blank, 11 wrong -> 12 / 35 (a blank is wrong, no penalty)");
  }

  // 7. the flow (signed out)
  {
    ok(/id="mockCard"/.test(el("mockSlot").innerHTML) && /id="mkTimed"/.test(el("mockSlot").innerHTML) && /Timed \(40 min\)/.test(el("mockSlot").innerHTML) && /id="mkUntimed"/.test(el("mockSlot").innerHTML) && /35 questions, multiple choice A–E, no calculator\./.test(el("mockSlot").innerHTML),
      "s3 home: the OC mock test card: 35 questions, multiple choice A–E, no calculator; Timed (40 min) and Untimed");
    const before = clone({ h: A.history, m: A.mistakes, s: A.chapterScores, p: A.progress, g: A.goalByDay });
    ok(A.mkStart("timed") === true && A.mkRun && A.mkRun.mode === "timed" && Date.parse(A.mkRun.endsAt) - NOW === 40 * 60000, "Timed: a paper starts, ends 40 minutes later (wall clock)");
    const R = A.mkRun, saved = () => JSON.parse(store["mockRun:s3:local"] || "null");
    ok(saved() && saved().qids.join() === R.qids.join() && saved().mode === "timed" && saved().endsAt === R.endsAt && saved().i === 0, "the paper in progress is saved on the device (mockRun:s3:local): paper, mode, end time, place");
    ok(rules(A, R).length === 0, "the app's paper meets every rule");
    const tv = () => el("testView").innerHTML, q0 = A.mkQ(R.qids[0]);
    ok(/Question 1 of 35/.test(tv()) && /id="mkTimer"/.test(tv()) && /Time left/.test(tv()) && (tv().match(/class="mc-btn mk-opt/g) || []).length === 5 && (tv().match(/class="mk-cell/g) || []).length === 35, "test screen: question 1 of 35, the countdown, 5 options, the 35-box grid");
    const leak = R.qids.every(id => { const q = A.mkQ(id); return !q.h || !tv().includes(q.h.slice(0, 30)); }) && !/Strategy:|q-hint|sym-bar|sym-tip|Not quite|✅|❌/.test(tv());
    ok(leak, "test screen: no hint, no strategy, no keypad or Tip line, no right/wrong mark");
    ok(q0.mc.every((o, k) => tv().indexOf('data-l="' + "ABCDE"[k] + '"') >= 0) && tv().indexOf('id="mk_A"') < tv().indexOf('id="mk_E"'), "options in their stored order A–E");
    A.mkChoose("C"); ok(A.mkRun.answers[0] === "C" && saved().answers[0] === "C" && /id="mk_C"[^>]*aria-pressed="true"/.test(tv()), "choosing C: selected and saved");
    A.mkChoose("B"); ok(A.mkRun.answers[0] === "B" && saved().answers[0] === "B", "an answer can be changed (B) and is saved");
    A.mkFlag(); ok(A.mkRun.flags[0] === true && saved().flags[0] === true && /mk-cell ans flag cur/.test(tv()), "Flag: saved, the grid box shows answered + flagged");
    A.mkGo(1); ok(A.mkRun.i === 1 && saved().i === 1 && /Question 2 of 35/.test(tv()), "Next: question 2, the place is saved");
    A.mkGo(34); ok(/Question 35 of 35/.test(tv()) && /id="mkNext"[^>]*disabled/.test(tv()), "grid jump to 35; Next is off on the last question");
    A.mkGo(0); ok(/id="mkBack"[^>]*disabled/.test(tv()) && /id="mk_B"[^>]*aria-pressed="true"/.test(tv()), "Back to 1: the answer is still there; Back is off on the first question");
    // course switch and Parent view blocked
    ok(await A.switchCourse("s4") === false && A.ACTIVE.id === "s3" && globalThis.__toasts.some(t => /Finish or discard the OC mock test first/.test(t)), "a course switch is blocked during the test (message)");
    A.parentStudents = [{ uid: "p1", data: {} }]; globalThis.__toasts.length = 0; await A.openParent();
    ok(el("parentView").style.display !== "block" && globalThis.__toasts.some(t => /Finish or discard/.test(t)), "the Parent view is blocked during the test (message)"); A.parentStudents = [];
    // home: resume / discard
    A.goHome(); ok(/id="mkResume"/.test(el("mockSlot").innerHTML) && /id="mkDiscard"/.test(el("mockSlot").innerHTML) && !/id="mkTimed"/.test(el("mockSlot").innerHTML) && /1 of 35 answered/.test(el("mockSlot").innerHTML), "home during a test: Resume test and Discard instead of the start buttons");
    // reload: a new page reads the saved paper
    NOW += 10 * 60000; const B = await bootS3(CODE, store);
    ok(B.A.mkCurrent() && B.A.mkCurrent().answers[0] === "B" && B.A.mkCurrent().flags[0] && /mkResume/.test(B.el("mockSlot").innerHTML) && /30:00 left/.test(B.el("mockSlot").innerHTML), "reload: Resume test; answers and flags kept; the clock kept running (30:00 left after 10 minutes away)");
    B.A.mkResume(); ok(/Question 1 of 35/.test(B.el("testView").innerHTML) && /30:00/.test(B.el("testView").innerHTML), "resume: back at the saved question with the time left");
    // 5-minute warning and auto-submit at 0
    NOW += 25 * 60000 + 1000; B.A.mkTick(); ok(/5 minutes left/.test(B.el("mkNote").textContent) && globalThis.__toasts.some(t => /5 minutes left/.test(t)), "5 minutes left: the warning");
    B.A.mkChoose("A"); B.A.mkGo(1); B.A.mkChoose(B.A.mkQ(B.A.mkRun.qids[1]).a);
    NOW += 5 * 60000; B.A.mkTick();
    const t1 = B.A.mockTests[B.A.mockTests.length - 1];
    ok(!B.A.mkRun && !B.store["mockRun:s3:local"] && t1 && t1.autoSubmitted && t1.secondsUsed === 2400 && t1.finishedAt === R.endsAt && /id="mkResult"/.test(B.el("testView").innerHTML), "at 0 the paper is submitted: the saved answers, 40:00 used, finished at the end time, the result shown");
    const k0 = B.A.mkQ(t1.qids[0]).a;
    ok(t1.answers[0] === "A" && t1.score === (k0 === "A" ? 1 : 0) + 1 && t1.flagsCount === 1 && t1.qids.join() === R.qids.join() && t1.mode === "timed", "the attempt: answers, score (blanks wrong), flags count, the exact paper");
    const rv = B.el("testView").innerHTML, idx = [...rv.matchAll(/class="mk-rev" data-i="(\d+)"/g)].map(m => +m[1]);
    const want = t1.qids.map((id, i) => i).filter(i => t1.answers[i] !== B.A.mkQ(t1.qids[i]).a);
    ok(JSON.stringify(idx) === JSON.stringify(want) && idx.length === 34 - (k0 === "A" ? 1 : 0), "review: only the wrong and unanswered questions, in paper order");
    ok(/Not answered/.test(rv) && /Correct answer: <b>/.test(rv) && /mk-hint/.test(rv) && /Strategy:/.test(rv) && /Your answer: <b>/.test(rv), "review: your choice or Not answered, the correct letter and option, the hint and the strategy");
    ok(JSON.stringify({ h: B.A.history, m: B.A.mistakes, s: B.A.chapterScores, p: B.A.progress, g: B.A.goalByDay }) === JSON.stringify(before), "the test changes nothing in Today, the goal, Review mistakes, scores or Mark Done");
    ok(JSON.parse(B.store.s3mockTests).length === 1 && JSON.parse(B.store.s3mockTests)[0].id === t1.id, "signed out: the result is saved on the device (s3mockTests)");
    B.A.goHome(); ok(/Last: \d+ \/ 35, timed, 15 Dec/.test(B.el("mockSlot").innerHTML) && /id="mkTimed"/.test(B.el("mockSlot").innerHTML), "home: the last result (score, mode, date) and the start buttons again");
    // no-repeat through the app (finished + discarded) and discard
    B.A.mkStart("untimed"); const u = B.A.mkRun;
    ok(u.mode === "untimed" && !u.endsAt && u.qids.every(id => !t1.qids.includes(id)) && /Time used/.test(B.el("testView").innerHTML), "Untimed: time used shown; the new paper avoids the last paper");
    B.A.goHome(); B.A.mkDiscardAsk(); ok(/id="mkDiscardYes"/.test(B.el("mkDiscardPanel").innerHTML), "Discard asks first");
    B.A.mkDiscard(); ok(!B.A.mkRun && !B.store["mockRun:s3:local"] && B.A.mockTests.length === 1, "discard: the paper is gone and not stored in results");
    B.A.mkStart("untimed"); const u2 = B.A.mkRun;
    ok(u2.qids.every(id => !t1.qids.includes(id) && !u.qids.includes(id)), "the next paper avoids the last 2 papers (one finished, one discarded)");
    // untimed: blank warning, submit
    B.A.mkSubmitAsk(); ok(/35 questions are not answered\. Submit anyway\?/.test(B.el("mkAsk").innerHTML) && /id="mkKeep"/.test(B.el("mkAsk").innerHTML) && B.A.mkRun, "Submit with blanks: \"35 questions are not answered. Submit anyway?\" (Submit / Keep going)");
    NOW += 125000; B.A.mkFinish(false); const t2 = B.A.mockTests[B.A.mockTests.length - 1];
    ok(t2.mode === "untimed" && t2.secondsUsed === 125 && t2.score === 0 && !t2.autoSubmitted, "untimed submit: time used 2:05, score 0, not auto-submitted");
    // expired while away -> auto-submit on return
    B.A.mkStart("timed"); B.A.mkChoose("A"); NOW += 41 * 60000; const C = await bootS3(CODE, B.store);
    const t3 = C.A.mockTests[C.A.mockTests.length - 1];
    ok(t3 && t3.autoSubmitted && t3.secondsUsed === 2400 && t3.answers[0] === "A" && !C.store["mockRun:s3:local"] && /id="mkResult"/.test(C.el("testView").innerHTML), "the end time passed while away: on return the paper is submitted with the saved answers and the result shown");
    // the card is only in s3
    for (const id of ["y9", "s2", "s4"]) { const D = boot(CODE, {}); D.A.renderHome(); if (id !== "y9") await D.A.switchCourse(id); await wait(2);
      ok(D.A.ACTIVE.id === id && D.el("mockSlot").innerHTML === "" && D.A.mkStart("timed") === false, `${id}: no OC mock test card, no paper`); }
  }

  // 6. merge, cap, cleaning
  {
    const mk = (n, extra = {}) => Object.assign({ id: "mk-" + (1e9 + n).toString(36) + "-abcdef", startedAt: new Date(NOW + n * 60000).toISOString(), finishedAt: new Date(NOW + n * 60000 + 600000).toISOString(),
      mode: "timed", secondsUsed: 600, autoSubmitted: false, qids: p1.qids, answers: p1.qids.map(() => "A"), flagsCount: 2, score: 7, relaxed: [] }, extra);
    const a = [mk(1), mk(2)], b = [mk(2, { finishedAt: new Date(NOW + 2 * 60000 + 300000).toISOString(), score: 9 }), mk(3)];
    const m1 = A.mergeMock(a, b), m2 = A.mergeMock(b, a);
    ok(m1.length === 3 && JSON.stringify(m1) === JSON.stringify(m2) && m1.find(t => t.id === mk(2).id).score === 9, "merge: union by id; the same id keeps the earlier finishedAt; the same both ways");
    ok(JSON.stringify(A.mergeMock(m1, m1)) === JSON.stringify(m1) && JSON.stringify(A.mergeData({ mockTests: a }, { mockTests: b }).mockTests) === JSON.stringify(m1), "merge: idempotent; mergeData merges mockTests");
    ok("mockTests" in A.snapshot() && A.normData({}).mockTests.length === 0, "mockTests is part of the saved data");
    const many = Array.from({ length: 130 }, (_, i) => mk(i)), kept = A.cleanMock(many);
    ok(kept.length === 100 && kept[0].id === mk(30).id && kept[99].id === mk(129).id, "the last 100 attempts are kept (the oldest dropped)");
    const X = '<img src=x onerror=alert(1)>';
    const dirty = [X, null, mk(1, { id: X }), mk(2, { mode: X }), mk(3, { qids: p1.qids.slice(1) }), mk(4, { answers: ["A"] }), mk(5, { finishedAt: X }), mk(6, { startedAt: 5 }),
      mk(7, { answers: p1.qids.map((_, i) => i ? (i % 2 ? "e" : X) : "D"), qids: p1.qids.map((q, i) => i ? q : X), score: 99, flagsCount: -3, secondsUsed: 1e12, autoSubmitted: "yes", relaxed: [X, "adjacency", "no-repeat"] })];
    const c = A.cleanMock(dirty);
    ok(c.length === 1 && c[0].id === mk(7).id, "cleaning: bad shapes dropped (not an object, bad id, bad mode, wrong lengths, bad dates)");
    const t = c[0];
    ok(t.answers[0] === "D" && t.answers.slice(1).every(x => x === "") && t.qids[0] === "" && t.qids[1] === p1.qids[1] && t.score === 1 && t.flagsCount === 0 && t.secondsUsed === 2400 && t.autoSubmitted === false && JSON.stringify(t.relaxed) === '["no-repeat","adjacency"]',
      "cleaning: letters A–E only, bad question IDs blanked, score at most the answers given, numbers bounded, flags only true, relaxed only known rules");
    A.mockTests = A.cleanMock([mk(8, { qids: p1.qids.map((q, i) => i === 3 ? "s3-zzzzzzz" : q), answers: p1.qids.map(() => "") })]); A.mkResult(A.mockTests[0].id);
    ok(/mk-gone/.test(el("testView").innerHTML) && /no longer in the course/.test(el("testView").innerHTML), "review: a question no longer in the course is listed with a note");
    const ph = A.mkParentHtml(A.cleanMock([mk(1), mk(2, { mode: "untimed", secondsUsed: 3725, autoSubmitted: false })]));
    ok(/id="phMock"/.test(ph) && ph.indexOf(mk(2).id) < ph.indexOf(mk(1).id) && /Untimed/.test(ph) && /1:02:05/.test(ph) && /7 \/ 35/.test(ph), "Parent view: OC mock tests, newest first: date, mode, score / 35, time used");
  }

  // 9. study pages blocked during a test (the repo owner's decision, 2026-12-15)
  const studyBlocked = async (src = CODE) => {
    const G = await bootS3(src), A2 = G.A, shown = v => G.el(v).style.display === "block", u = A2.CHAPTERS[0], R = {};
    const tryAll = () => { const o = {}; G.el("lessonView").style.display = "none";
      A2.openChapter(u); o.unit = shown("lessonView"); A2.goHome();
      A2.openReview(null); o.review = shown("lessonView"); A2.goHome();
      A2.openReview(u.id); o.reviewUnit = shown("lessonView"); A2.goHome();
      return o; };
    R.before = tryAll();
    A2.mkStart("untimed"); A2.goHome(); globalThis.__toasts.length = 0;
    R.during = tryAll(); R.toasts = globalThis.__toasts.filter(t => t === "Finish or discard the OC mock test first.").length;
    G.el("meView").innerHTML = ""; A2.renderGallery(); R.gallery = A2.galleryMode || /id="g_/.test(G.el("meView").innerHTML);
    A2.openMe(); R.me = shown("meView"); A2.goHome(); R.home = G.el("homeView").style.display !== "none" && /id="mkResume"/.test(G.el("mockSlot").innerHTML);
    A2.mkFinish(false); R.afterSubmit = tryAll();
    A2.mkStart("timed"); R.during2 = tryAll(); A2.goHome(); A2.mkDiscard(); R.afterDiscard = tryAll();
    return R; };
  {
    const R = await studyBlocked(), all = o => o.unit && o.review && o.reviewUnit, none = o => !o.unit && !o.review && !o.reviewUnit;
    ok(all(R.before), "before a test: a unit, Review mistakes and a unit's Review mistakes open");
    ok(none(R.during) && none(R.during2) && R.toasts === 3, "during a test (untimed and timed): a unit (concepts and practice), Review mistakes and a unit's Review mistakes do not open; each says \"Finish or discard the OC mock test first.\"");
    ok(!R.gallery, "during a test: the gallery (every question and hint) does not open");
    ok(R.me && R.home, "during a test: Me and Home open; Home offers Resume test");
    ok(all(R.afterSubmit) && all(R.afterDiscard), "after submit and after discard: every study page opens again");
  }

  // 8. storage shape, the page hooks, no content change
  {
    const acct = A.accountData({}, { y9: { progress: { 1: true }, abilityTests: [], mockTests: [{ id: "x" }] } }), doc = A.courseDocData({ progress: {}, mockTests: [] });
    ok(A.COURSE_FIELDS.includes("mockTests") && !("mockTests" in acct) && "abilityTests" in acct && "mockTests" in doc, "mockTests is a course field (course documents); Year 9's legacy copy in users/{uid} keeps its eight fields, without mockTests");
    ok(/addEventListener\('visibilitychange',\(\)=>\{if\(document\.visibilityState==='visible'\)\{retrySync\(\);mkOnReturn\(\);\}\}\)/.test(CODE), "the page becoming visible again also checks the test's end time (mkOnReturn, next to retrySync)");
    const { execSync } = require("child_process"), crypto = require("crypto");
    const noCards = b => { let d; new Function("registerCourseContent", String(b))(x => d = x); d.units.forEach(u => delete u.concepts); return JSON.stringify(d); };   // s4-summary-cards changed the Summary cards of s4 only: everything else in the file is compared
    for (const c of ["s2", "s3", "s4"]) {
      let main = null; for (const ref of ["origin/main", "main"]) { try { main = execSync(`git show ${ref}:content/${c}.js`, { cwd: ROOT, maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); break; } catch (e) {} }
      const here = fs.readFileSync(path.join(ROOT, "content", c + ".js")), v = crypto.createHash("sha256").update(here).digest("hex").slice(0, 10);
      ok(main && (c === "s4" ? noCards(main) === noCards(here) : Buffer.compare(main, here) === 0) && A.courseById(c).version === v, `content/${c}.js ${c === "s4" ? "equal to main apart from its Summary cards" : "byte-identical to main"}, version ${v}`);
    }
  }

  // ---- deliberate faults: each must be caught by the checks above
  const fault = async (name, from, to, check) => {
    if (!CODE.includes(from)) return ok(false, `fault ${name}: the code to change was not found`);
    const b = await bootS3(CODE.replace(from, to));
    let caught = false; try { caught = await check(b.A, b); } catch (e) { caught = true; }
    ok(caught, `deliberate fault caught: ${name}`);
  };
  const bad = (A, rule, n = 300) => (tally(A, n).out[rule] || 0) > 0;
  await fault("no unit cap", "if((per[x.unit]||0)>=bp.unitCap)continue;", "", A => bad(A, "cap"));
  await fault("no adjacency order", "const a=mkArrange(s,rnd);", "const a=mkShuffle(s,rnd);", A => bad(A, "adjacency"));
  await fault("no key spread", "if(!over.length&&!under.length)return out;", "return out;", A => bad(A, "keys"));
  await fault("wrong strand counts", "'Measurement and space':7,'Statistics and probability':1}", "'Measurement and space':6,'Statistics and probability':2}", A => bad(A, "strands", 20));
  await fault("recent papers ignored", "ok=x=>reuse||!recent.has(x.id)", "ok=x=>true", A => seqRepeat(A, 60) > 0);
  await fault("not seeded", "const rnd=mkRng(seed);", "const rnd=Math.random;", A => JSON.stringify(A.mkBuild(A.MOCK_BLUEPRINT, A.mkPool(), new Set(), 42)) !== JSON.stringify(A.mkBuild(A.MOCK_BLUEPRINT, A.mkPool(), new Set(), 42)));
  await fault("adjacency relaxed before no-repeat", "for(const reuse of [false,true])", "for(const reuse of [false])", A => {
    const bp = { total: 2, unitCap: 2, keyMin: 0, keyMax: 2, noRepeatPapers: 2, sources: [{ id: "t", n: 2, strands: { S: 2 } }], relaxOrder: ["no-repeat", "adjacency"] };
    const tiny2 = [{ id: "t-1", unit: 1, strand: "S", key: "A", src: "t" }, { id: "t-2", unit: 1, strand: "S", key: "B", src: "t" }, { id: "t-3", unit: 2, strand: "S", key: "C", src: "t" }];
    return [1, 2, 3, 4, 5, 6, 7, 8].some(s => { const c = A.mkBuild(bp, tiny2, new Set(["t-3"]), s); return !c || JSON.stringify(c.relaxed) !== '["no-repeat"]'; }); });
  await fault("a blank counted right", "!!answers[i]&&answers[i]===key(id)", "(answers[i]===key(id)||!answers[i])", A => A.mkScore(["s3-x"], [""], () => "A") !== 0);
  await fault("merge keeps the later copy", "if(!cur||key(t)<key(cur))", "if(!cur||key(t)>key(cur))", A => {
    const base = { qids: Array(35).fill("s3-aaaaaaa"), answers: Array(35).fill(""), mode: "timed", startedAt: "2026-12-15T00:00:00.000Z", secondsUsed: 1, score: 0, flagsCount: 0 };
    const m = A.mergeMock([{ ...base, id: "mk-aaaaaa-bbbbbb", finishedAt: "2026-12-15T00:10:00.000Z" }], [{ ...base, id: "mk-aaaaaa-bbbbbb", finishedAt: "2026-12-15T00:05:00.000Z" }]);
    return m[0].finishedAt !== "2026-12-15T00:05:00.000Z"; });
  await fault("no 100 cap", ".slice(-MK_MAX)", "", A => A.cleanMock(Array.from({ length: 101 }, (_, i) => ({ id: "mk-" + (1e9 + i).toString(36) + "-abcdef", startedAt: "2026-12-15T00:00:00.000Z", finishedAt: new Date(Date.parse("2026-12-15T00:10:00.000Z") + i * 1000).toISOString(),
    mode: "timed", secondsUsed: 1, qids: Array(35).fill("s3-aaaaaaa"), answers: Array(35).fill(""), score: 0, flagsCount: 0 }))).length !== 100);
  await fault("letters not cleaned", "answers=t.answers.map(a=>typeof a==='string'&&MC_LETTERS.includes(a)?a:'')", "answers=t.answers.map(a=>a)", A => A.cleanMock([{ id: "mk-aaaaaa-bbbbbb", startedAt: "2026-12-15T00:00:00.000Z", finishedAt: "2026-12-15T00:10:00.000Z",
    mode: "timed", secondsUsed: 1, qids: Array(35).fill("s3-aaaaaaa"), answers: Array(35).fill("<b>"), score: 0, flagsCount: 0 }])[0].answers[0] !== "");
  await fault("a unit opens during a test", "function openChapter(ch){if(mkBlock())return;", "function openChapter(ch){", async () => { const R = await studyBlocked(CODE.replace("function openChapter(ch){if(mkBlock())return;", "function openChapter(ch){")); return R.during.unit; });
  await fault("Review mistakes opens during a test", "function openReview(chId){if(mkBlock())return;", "function openReview(chId){", async () => { const R = await studyBlocked(CODE.replace("function openReview(chId){if(mkBlock())return;", "function openReview(chId){")); return R.during.review; });
  await fault("hint shown during the test", "'<div class=\"q-text\" id=\"mkText\">'+q.q+'</div>'", "'<div class=\"q-text\" id=\"mkText\">'+q.q+'</div><div class=\"q-hint\">'+q.h+'</div>'", (A, b) => { A.mkStart("untimed"); return /q-hint/.test(b.el("testView").innerHTML); });
  done();
})();
