// The Extension switch (PR "y10-shell"): a unit with ext: true is an Extension unit, shown only while the course's extOn is true.
// Since PR 3 ("y10-measure-trig") and PR 7b ("y10-extensions") Year 10 ships four Extension units (108, 113, 117 and 120: "Unit 8 Ext", "Unit 13 Ext",
// "Unit 17 Ext" and "Unit 20 Ext"): the "as shipped" checks below test them (the section shows, default off, all 4 hidden; on, they show last, in that order,
// marked "Extension"; unit 108 is multiple choice; unit 120 opens). The switch checks themselves still use the TEST-ONLY fixture unit
// tests/fixtures/y10-ext-unit.js: it replaces the 4 Extension units in the content they load (a course with exactly one Extension unit, id 99), and a course
// without any Extension unit is Year 10 with its 4 Extension units taken out.
// Checks (mocked DOM and Firebase): off by default; hidden while off from the Home unit list, the progress total, Review mistakes
// (the card, the list, the chips), the practise-all pick list and the Parent view; shown at the end of the list, marked
// "Extension", while on; progress, mistakes and scores kept across off and on; extOn saved per course (local storage y10extOn, the
// course document users/{uid}/courses/y10), never in users/{uid} and never in Year 9's keys; a document without extOn, or with a
// value that is not true or false, reads as off; the Me section only for a course with an Extension unit; an open Extension
// unit page goes back to Home when the switch is turned off; the Parent view shows the state and the unit progress only when
// on; a course without an Extension unit looks as before (Year 9 Me page without the section). Deliberate faults: the switch on by
// default, the section shown for a course without Extension units, extOn written to users/{uid}, hiding that deletes progress.
// Usage: node y10-extension.test.js [path/to/index.html]   (default: ../index.html). All names and emails are made up.
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..");
const HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, "index.html"), "utf8");
const CODE = [...HTML.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
const clone = x => JSON.parse(JSON.stringify(x));
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const done = () => { console.log("RESULT " + P + "/" + (P + F)); process.exit(F ? 1 : 0); };
if (!/const COURSES=/.test(CODE) || !/\{id:'y10',[^\n]*ready:true/.test(CODE) || !/const extOn|let extOn/.test(CODE)) { ok(true, "this index.html has no Extension switch yet (main before y10-shell): nothing to check"); done(); }
const tick = (ms = 15) => new Promise(r => setTimeout(r, ms));
const FIXTURE = fs.readFileSync(path.join(__dirname, "fixtures", "y10-ext-unit.js"), "utf8");
const FXUNIT = (() => { let u = null; new Function("registerExtensionFixture", FIXTURE)(x => { u = x; }); return u; })();
const COURSE_JS = { y10: fs.readFileSync(path.join(ROOT, "content", "y10.js"), "utf8") };
const T = "2026-12-08T01:00:00.000Z";

// a fresh app: mocked DOM (cards are kept), localStorage and Firebase. withExt: the fixture unit is added to the y10 content.
function boot(code, { store = {}, cloud = {}, withExt = true, shipped = false } = {}) {
  const els = {};
  const mk = id => ({ id, style: {}, textContent: "", innerHTML: "", value: "", hidden: false, kids: [], classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append(...k) { this.kids.push(...k); },
    set className(v) {}, appendChild(k) { this.kids.push(k); return k; }, querySelectorAll: () => [], setAttribute() {}, remove() {}, select() {} });
  const el = id => els[id] || (els[id] = mk(id));
  els.navParent = Object.assign(mk("navParent"), { hidden: true });
  const qsel = {}; let A;
  const head = { appendChild(s) { setTimeout(() => { const src = String(s.src).split("?")[0];
    if (src === "content/y10.js") { new Function("registerCourseContent", COURSE_JS.y10)(x => { if (!shipped) x.units = x.units.filter(u => !u.ext); if (!shipped && withExt) x.units.push(clone(FXUNIT)); A.registerCourseContent(x); }); s.onload && s.onload(); } else s.onerror && s.onerror(); }, 0); } };
  const document = { title: "Year 9 Maths Review", getElementById: el, querySelector: s => qsel[s] || (qsel[s] = mk(s)), querySelectorAll: () => [], createElement: t => mk(t), body: mk("body"), head, execCommand: () => true };
  const localStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
  const writes = []; let authCb;
  const docRef = id => ({ get: async () => ({ exists: !!cloud[id], data: () => clone(cloud[id]) }),
    set: async (d, o) => { writes.push({ id, keys: Object.keys(d), o: o || null });
      cloud[id] = o && o.mergeFields ? Object.assign({ ...(cloud[id] || {}) }, ...o.mergeFields.map(f => ({ [f]: clone(d[f]) }))) : o && o.merge ? { ...(cloud[id] || {}), ...clone(d) } : clone(d); } });
  let firebase = { initializeApp() {}, auth: Object.assign(() => ({ onAuthStateChanged: cb => { authCb = cb; }, signOut() {} }), { GoogleAuthProvider: function () {} }),
    firestore: () => ({ collection: c => ({ doc: docRef, where: (f, op, v) => ({ get: async () => ({ docs: Object.entries(cloud).filter(([id, d]) => !id.includes("/") && op === "array-contains" && Array.isArray(d[f]) && d[f].includes(v)).map(([id, d]) => ({ id, data: () => clone(d) })) }) }) }) }) };
  firebase.firestore = require(path.join(__dirname, "fs-compat.js"))(firebase.firestore);
  A = new Function("document", "localStorage", "firebase", "alert", "navigator", "window", "console", code + `;return{
    get COURSES(){return COURSES},get ACTIVE(){return ACTIVE},get CHAPTERS(){return CHAPTERS},get QBYID(){return QBYID},get extOn(){return extOn},get progress(){return progress},get mistakes(){return mistakes},
    get chapterScores(){return chapterScores},get currentChapter(){return currentChapter},registerCourseContent,switchCourse,renderHome,renderMe,renderParent,openParent,pickParentCourse,openChapter,goHome,openReview,
    homeUnits,shownUnits,hasExt,setExtOn,extSectionHtml,reviewCardHtml,bookEntries,reviewBar,recordWrong,saveProgress,parentStats,courseById,normData,mergeData,pickF,COURSE_FIELDS,LEGACY_FIELDS,
    hashId,setProgress:p=>{progress=p},setScore:(k,v)=>{chapterScores[k]=v},get parentStudents(){return parentStudents}};`)(
    document, localStorage, firebase, () => {}, {}, { scrollTo() {} }, { log() {}, warn() {}, error() {}, info() {} });
  return { A, els, store, cloud, writes, document, signIn: u => authCb(u) };
}
const U1 = { uid: "u1", displayName: "Test Student A", email: "student.one@example.com", emailVerified: true };
const cards = b => b.els.chapterGrid.kids.filter(k => /chapter-card/.test(k.className || "") || k.innerHTML);
// the pages the course is switched to and its Year 10 units
async function y10(opts) { const b = boot(CODE, opts); b.A.renderHome(); if (!(await b.A.switchCourse("y10"))) throw new Error("could not switch to y10"); return b; }

(async () => {
  // ---------- the fixture unit is an Extension unit of Year 10; nothing else has one
  let b = await y10();
  const NR = b.A.CHAPTERS.length - 1;   // the review units Year 10 ships (4 in PR 1, 6 since PR 2); the fixture unit is the last one
  ok(b.A.ACTIVE.id === "y10" && b.A.hasExt() && NR >= 4 && b.A.CHAPTERS.length === NR + 1 && b.A.CHAPTERS[NR].ext === true && /^Extension: /.test(b.A.CHAPTERS[NR].title) && b.A.CHAPTERS.slice(0, NR).every(u => !u.ext), "Year 10 with the fixture unit: the review units and 1 Extension unit (ext: true, title \"Extension: …\")");
  ok(b.A.COURSE_FIELDS.includes("extOn") && !b.A.LEGACY_FIELDS.includes("extOn") && b.A.LEGACY_FIELDS.length === 8 && !b.A.LEGACY_FIELDS.includes("mockTests"), "COURSE_FIELDS has extOn; Year 9's legacy copy (LEGACY_FIELDS) keeps its eight fields");

  // ---------- default off, and hidden from every place while off
  const Q = b.A.QBYID, ext = [...Q.values()].filter(q => q.ch === 99), core = [...Q.values()].find(q => q.ch === 1);
  ok(b.A.extOn === false && b.A.shownUnits().length === NR && b.A.homeUnits().length === NR && !b.A.homeUnits().some(([, u]) => u.ext), "default off: the Home unit list has the review units only");
  b.A.setProgress({ 1: true, 99: true }); b.A.setScore(99, { v: 2, best: 3, of: 3, at: T }); b.A.recordWrong(ext[0]); b.A.recordWrong(core);
  b.A.renderHome();
  ok(b.els.progressLabel.textContent === `1 / ${NR} units complete`, "off: the progress total counts the review units only (1 done), not the Extension unit (" + b.els.progressLabel.textContent + ")");
  ok(b.A.bookEntries(null).length === 1 && b.A.bookEntries(null)[0][0] === core.id && /Review mistakes \(1\)/.test(b.A.reviewCardHtml()), "off: Review mistakes lists 1 (the mistake in Unit 1), not the one in the Extension unit; it is kept");
  b.A.openReview(null); ok(!/Unit 99/.test(b.A.reviewBar()) && /All chapters · 1/.test(b.A.reviewBar()), "off: the Review mistakes chips have no Extension unit");
  ok(Object.keys(b.A.mistakes).length === 2 && b.A.progress[99] === true && b.A.chapterScores[99].best === 3, "off: the Extension unit's progress, score and mistake are all still saved (hiding deletes nothing)");
  b.A.renderMe(); ok(/id="extSection"/.test(b.els.meView.innerHTML) && /Show Extension units \(harder, for Extension 1\)/.test(b.els.meView.innerHTML) && /id="extChips"/.test(b.els.meView.innerHTML), "the Me page has the Extension section with its text, next to the Diagrams section");
  ok(/aria-pressed="false" onclick="setExtOn\(true\)">On</.test(b.els.meView.innerHTML) && /rv-chip on" aria-pressed="true" onclick="setExtOn\(false\)">Off</.test(b.els.meView.innerHTML) && b.els.meView.innerHTML.indexOf('id="diagramChips"') < b.els.meView.innerHTML.indexOf('id="extSection"'), "off: the Off chip is pressed, the On chip is not; the section follows the Diagrams section");

  // ---------- on: shown at the end, marked Extension
  b.A.setExtOn(true); b.A.renderHome();
  ok(b.A.extOn === true && b.A.homeUnits().length === NR + 1 && b.A.homeUnits()[NR][1].ext === true && b.A.shownUnits().length === NR + 1, "on: the Extension unit is the last of the Home unit list");
  ok(/Unit 99 · Extension/.test(b.els.chapterGrid.kids.map(k => k.innerHTML || "").join("")) && !/Unit 1 · Extension/.test(b.els.chapterGrid.kids.map(k => k.innerHTML || "").join("")), "on: its card is marked \"Extension\"; the review units' cards are not");
  ok(b.els.progressLabel.textContent === `2 / ${NR + 1} units complete` && b.A.bookEntries(null).length === 2 && /Review mistakes \(2\)/.test(b.A.reviewCardHtml()), "on: the progress total (2 done, the Extension unit counted) and Review mistakes (2) include the Extension unit, with the data kept from before");
  b.A.renderMe(); ok(/rv-chip on" aria-pressed="true" onclick="setExtOn\(true\)">On</.test(b.els.meView.innerHTML), "on: the On chip is pressed");
  b.A.setExtOn(false); b.A.setExtOn(true);
  ok(b.A.progress[99] === true && b.A.chapterScores[99].best === 3 && Object.keys(b.A.mistakes).length === 2, "off and on again: progress, scores and mistakes are the same");
  b.A.setExtOn("yes"); ok(b.A.extOn === false, "setExtOn takes only true (anything else is off)");

  // ---------- saved: local storage (signed out)
  b = await y10(); b.A.setExtOn(true);
  ok(b.store.y10extOn === "true" && !("y9extOn" in b.store) && JSON.parse(b.store.y10progress || "{}") !== null, "signed out: extOn is in local storage as y10extOn (true); no Year 9 key holds it");
  b.A.setExtOn(false); ok(b.store.y10extOn === "false", "signed out: turned off, y10extOn is false");
  let b2 = boot(CODE, { store: { ...b.store, y10extOn: "true", courseCurrent: "y10" } }); b2.A.renderHome(); await b2.A.switchCourse("y10"); await tick(); ok(b2.A.extOn === true, "a new page load with y10extOn true reads on (after switching to Year 10)");
  for (const bad of ['"true"', "1", "null", '"yes"', "[true]", "{}"]) { const b3 = boot(CODE, { store: { y10extOn: bad } }); b3.A.renderHome(); await b3.A.switchCourse("y10"); ok(b3.A.extOn === false, `local storage y10extOn ${bad} reads as off`); }
  { const b3 = boot(CODE, {}); b3.A.renderHome(); await b3.A.switchCourse("y10"); ok(b3.A.extOn === false && !("y10extOn" in b3.store) || b3.store.y10extOn === "false", "no saved value reads as off"); }

  // ---------- saved: the course document (signed in), never users/{uid}
  let cloud = {};
  b = boot(CODE, { cloud }); b.A.renderHome(); await b.signIn(U1); await tick(30); await b.A.switchCourse("y10"); await tick(30);
  b.A.setExtOn(true); await tick(30);
  ok(cloud["u1/courses/y10"] && cloud["u1/courses/y10"].extOn === true, "signed in: users/{uid}/courses/y10 has extOn: true");
  ok(!("extOn" in (cloud.u1 || {})) && b.writes.filter(w => w.id === "u1").every(w => !w.keys.includes("extOn") && !(w.o && w.o.mergeFields || []).includes("extOn")), "signed in: users/{uid} never gets extOn (no write of it, no field)");
  b.A.setExtOn(false); await tick(30);
  ok(cloud["u1/courses/y10"].extOn === false && !("extOn" in cloud.u1), "turned off: extOn false in the course document, still none in users/{uid}");
  await b.A.switchCourse("y9"); await tick(30); b.A.renderMe();
  b.A.setProgress({ 1: true }); b.A.saveProgress(); await tick(30);
  ok(!("extOn" in (cloud["u1/courses/y9"] || {})) && !/extSection/.test(b.els.meView.innerHTML) && !("extOn" in cloud.u1), "Year 9 (after a save): its course document and users/{uid} have no extOn, and its Me page has no Extension section");
  // a document without extOn, or with a value that is not true or false, reads as off
  for (const [label, d] of [["without extOn", { progress: { 1: true } }], ["extOn 1", { extOn: 1 }], ['extOn "true"', { extOn: "true" }], ["extOn null", { extOn: null }], ["extOn {}", { extOn: {} }]]) {
    const cl = { u1: {}, "u1/courses/y10": { ...d, schema: 1 } }; const b4 = boot(CODE, { cloud: cl }); b4.A.renderHome(); await b4.signIn(U1); await tick(30); await b4.A.switchCourse("y10"); await tick(30);
    ok(b4.A.extOn === false, `a course document ${label} reads as off`);
  }
  { const cl = { u1: {}, "u1/courses/y10": { extOn: true, schema: 1 } }; const b4 = boot(CODE, { cloud: cl }); b4.A.renderHome(); await b4.signIn(U1); await tick(30); await b4.A.switchCourse("y10"); await tick(30);
    ok(b4.A.extOn === true, "a course document with extOn true reads as on"); }
  // merge: a boolean on one side is kept; a non-boolean is dropped
  ok(b.A.mergeData({ extOn: true }, {}).extOn === true && b.A.mergeData({}, { extOn: false }).extOn === false && !("extOn" in b.A.mergeData({}, {})) && !("extOn" in b.A.mergeData({ extOn: 1 }, { extOn: "x" })), "mergeData keeps a true or false extOn (the first side's wins), and has none when neither side has one");

  // ---------- the section only for a course with an Extension unit
  b = await y10({ withExt: false }); b.A.renderMe();
  ok(!b.A.hasExt() && b.A.extSectionHtml() === "" && !/extSection/.test(b.els.meView.innerHTML) && !/Extension/.test(b.els.meView.innerHTML), "a course without an Extension unit (Year 10 with its Extension units taken out): no Extension section on the Me page");
  b.A.renderHome(); ok(b.A.homeUnits().length === NR && b.els.progressLabel.textContent === `0 / ${NR} units complete`, "a course without an Extension unit: the review units only, none done");
  b.A.setProgress({ 1: true }); b.A.saveProgress(); ok(!("y10extOn" in b.store), "a course without an Extension unit saves no extOn (its keys are as before)");
  ok(b.A.setExtOn(true) === undefined && b.A.extOn === false, "setExtOn does nothing for a course without an Extension unit");

  // ---------- Year 10 as shipped (PR 3 and PR 7b): four Extension units, 108 "Extension: Congruence and similarity proofs" (all multiple choice), 113, 117 and 120
  b = await y10({ shipped: true }); const SR = b.A.CHAPTERS.filter(u => !u.ext).length;   // the review units (18); the 4 Extension units follow
  const EXTU = [[108, "Unit 8 Ext", "Extension: Congruence and similarity proofs"], [113, "Unit 13 Ext", "Extension: Circle geometry"], [117, "Unit 17 Ext", "Extension: Polynomial division and theorems"], [120, "Unit 20 Ext", "Extension: Inverse and composite functions"]];
  ok(b.A.ACTIVE.id === "y10" && b.A.hasExt() && SR === 18 && b.A.CHAPTERS.length === 22 && b.A.CHAPTERS.map(u => u.id).join() === "1,2,3,4,5,6,7,8,9,11,12,14,15,16,17,18,19,20,108,113,117,120" && EXTU.every(([id, num, title], k) => b.A.CHAPTERS[SR + k].id === id && b.A.CHAPTERS[SR + k].ext === true && b.A.CHAPTERS[SR + k].num === num && b.A.CHAPTERS[SR + k].title === title)
    && b.A.CHAPTERS.slice(0, SR).every(u => !u.ext), "Year 10 has four Extension units (108 \"Unit 8 Ext\", 113 \"Unit 13 Ext\", 117 \"Unit 17 Ext\", 120 \"Unit 20 Ext\"), the last four of 22 units; the other 18 are not Extension");
  b.A.renderMe(); ok(b.A.extSectionHtml() !== "" && /id="extSection"/.test(b.els.meView.innerHTML) && /Show Extension units \(harder, for Extension 1\)/.test(b.els.meView.innerHTML) && /rv-chip on" aria-pressed="true" onclick="setExtOn\(false\)">Off</.test(b.els.meView.innerHTML),
    "Year 10 as shipped: the Me page has the Extension section, default Off");
  const XQ = [...b.A.QBYID.values()].filter(q => q.ch === 108), CQ = [...b.A.QBYID.values()].find(q => q.ch === 1);
  ok(XQ.length === 17 && XQ.every(q => Array.isArray(q.mc) && q.mc.length === 4), "Year 10 as shipped: unit 108 has 17 questions, all multiple choice with 4 options");
  ok([113, 117, 120].every(id => [...b.A.QBYID.values()].filter(q => q.ch === id).length === 17), "Year 10 as shipped: units 113, 117 and 120 have 17 questions each");
  ok(b.A.extOn === false && b.A.shownUnits().length === 18 && b.A.homeUnits().length === 18 && !b.A.homeUnits().some(([, u]) => u.ext) && ![108, 113, 117, 120].some(id => b.A.homeUnits().some(([, u]) => u.id === id)), "Year 10 as shipped, default off: the Home unit list has the 18 review units, all 4 Extension units (108, 113, 117, 120) hidden");
  b.A.setProgress({ 1: true, 108: true }); b.A.setScore(108, { v: 2, best: 15, of: 15, at: T }); b.A.recordWrong(XQ[0]); b.A.recordWrong(CQ); b.A.renderHome();
  ok(b.els.progressLabel.textContent === "1 / 18 units complete" && b.A.bookEntries(null).length === 1 && b.A.bookEntries(null)[0][0] === CQ.id && /Review mistakes \(1\)/.test(b.A.reviewCardHtml()),
    "Year 10 as shipped, off: the progress total (1 / 18) and Review mistakes (1) leave unit 108 out; its progress and mistake are kept");
  b.A.openReview(null); ok(!/Unit 8 Ext/.test(b.A.reviewBar()) && !/Unit (13|17|20) Ext/.test(b.A.reviewBar()) && /All chapters · 1/.test(b.A.reviewBar()), "Year 10 as shipped, off: the Review mistakes chips have no Extension unit");
  b.A.setExtOn(true); b.A.renderHome();
  ok(b.A.extOn === true && b.A.homeUnits().length === 22 && b.A.homeUnits().slice(18).map(([, u]) => u.id).join() === "108,113,117,120" && b.A.homeUnits().slice(18).every(([, u]) => u.ext === true), "Year 10 as shipped, on: the 4 Extension units (108, 113, 117, 120) are the last four of the 22 Home units, in that order");
  const GH = b.els.chapterGrid.kids.map(k => k.innerHTML || "").join("");
  ok(/Unit 8 Ext · Extension/.test(GH) && /Unit 13 Ext · Extension/.test(GH) && /Unit 17 Ext · Extension/.test(GH) && /Unit 20 Ext · Extension/.test(GH) && !/Unit 1 · Extension/.test(GH), "Year 10 as shipped, on: the 4 cards are marked \"Extension\" (Unit 8 Ext · Extension, Unit 13 Ext · Extension, Unit 17 Ext · Extension, Unit 20 Ext · Extension)");
  ok(b.els.progressLabel.textContent === "2 / 22 units complete" && b.A.bookEntries(null).length === 2 && /Review mistakes \(2\)/.test(b.A.reviewCardHtml()), "Year 10 as shipped, on: the progress total (2 / 22) and Review mistakes (2) count unit 108, with the data kept from before");
  b.A.openChapter(b.A.CHAPTERS[SR]); ok(b.A.currentChapter && b.A.currentChapter.id === 108 && b.els.lessonView.style.display === "block", "Year 10 as shipped, on: unit 108 opens");
  b.A.openChapter(b.A.CHAPTERS[SR + 3]); ok(b.A.currentChapter && b.A.currentChapter.id === 120 && b.A.currentChapter.num === "Unit 20 Ext" && b.els.lessonView.style.display === "block", "Year 10 as shipped, on: unit 120 opens");
  b.A.setExtOn(false); ok(b.A.currentChapter === null && b.A.homeUnits().length === 18 && ![108, 113, 117, 120].some(id => b.A.homeUnits().some(([, u]) => u.id === id)), "Year 10 as shipped: turned off while unit 120 is open: back to Home, all 4 Extension units hidden");

  // ---------- an open Extension unit page goes back to Home when the switch is turned off
  b = await y10(); b.A.setExtOn(true); b.A.renderHome();
  b.A.openChapter(b.A.CHAPTERS[NR]);
  ok(b.A.currentChapter && b.A.currentChapter.ext && b.els.lessonView.style.display === "block", "an Extension unit's page is open");
  let err = null; try { b.A.setExtOn(false); } catch (e) { err = e; }
  ok(!err && b.A.currentChapter === null && b.els.homeView.style.display !== "none" && b.els.lessonView.style.display === "none" && b.A.homeUnits().length === NR, "turned off while it is open: back to Home, no error, the unit hidden" + (err ? " — " + err.message : ""));
  b.A.openChapter(b.A.CHAPTERS[0]); b.A.setExtOn(true); b.A.setExtOn(false);
  ok(b.A.currentChapter && b.A.currentChapter.id === 1, "turned off while a review unit's page is open: that page stays");

  // ---------- the Parent view: the state per course with an Extension unit, unit progress only when on
  const base = { progress: { 1: true, 2: true, 99: true }, scores: { 1: { v: 2, best: 13, of: 15, at: T }, 99: { v: 2, best: 3, of: 3, at: T } }, schema: 1 };
  const EXTQID = "y10-" + boot(CODE, {}).A.hashId("y10|" + FXUNIT.questionPool[0].q);
  const pcloud = on => ({ p1: { parentAccepted: ["s1"] }, s1: { displayName: "Test Student B", parentEmails: ["parent.one@example.com"], courseIds: ["y9", "y10"], history: {}, dailyGoal: 10 },
    "s1/courses/y10": { ...base, ...(on === undefined ? {} : { extOn: on }), mistakes: { [EXTQID]: { ch: 99, wrong: 2, at: T, added: T, lastWrong: "2026-12-08", correctDays: [] } } } });
  async function parentOf(on) { const bb = boot(CODE, { cloud: pcloud(on) }); bb.A.renderHome(); await bb.signIn({ uid: "p1", displayName: "Test Parent", email: "parent.one@example.com", emailVerified: true }); await tick(40);
    await bb.A.openParent(); await tick(40); bb.A.pickParentCourse("y10"); return bb; }
  for (const [label, on, wantOn] of [["off", false, false], ["on", true, true], ["not saved (off)", undefined, false]]) {
    const pb = await parentOf(on), html = pb.els.parentView.innerHTML;
    ok(/id="phExt"[^>]*>Extension units: (On|Off)</.test(html) && (wantOn ? /Extension units: On</.test(html) : /Extension units: Off</.test(html)), `Parent view, switch ${label}: it shows "Extension units: ${wantOn ? "On" : "Off"}"`);
    ok(/data-ch="1"/.test(html) && (wantOn ? /data-ch="99"/.test(html) && /Unit 99/.test(html) && new RegExp(`id="phDone">3 / ${NR + 1}<`).test(html) : !/data-ch="99"/.test(html) && !/Unit 99/.test(html) && new RegExp(`id="phDone">2 / ${NR}<`).test(html)),
      `Parent view, switch ${label}: Extension unit progress ${wantOn ? "is shown (3 done, the Extension unit counted)" : "is not shown (2 done)"}`);
  }
  { const pb = await parentOf(true); pb.A.pickParentCourse("y9"); ok(!/phExt/.test(pb.els.parentView.innerHTML), "Parent view: Year 9 has no Extension line"); }

  // ---------- deliberate faults: each makes a check above fail
  const faultRuns = [
    ["the switch on by default", c => c.replace("extOn:d.extOn===true}", "extOn:d.extOn!==false}"), async x => x.A.extOn === false],
    ["the section shown for a course without Extension units", c => c.replace("function extSectionHtml(){if(!hasExt())return '';", "function extSectionHtml(){"), async x => !/extSection/.test(x.els.meView.innerHTML), { withExt: false }],
    ["extOn written to users/{uid} (a Year 9 save)", c => c.replace("const LEGACY_FIELDS=COURSE_FIELDS.filter(f=>f!=='mockTests'&&f!=='extOn');", "const LEGACY_FIELDS=COURSE_FIELDS.filter(f=>f!=='mockTests');").replace("extOn:extOn||hasExt()?extOn:undefined", "extOn"), async x => { await x.A.switchCourse("y9"); await tick(30); x.A.setProgress({ 1: true }); x.A.saveProgress(); await tick(30); return !("extOn" in (x.cloud.u1 || {})); }, { signed: true }],
    ["hiding that deletes progress", c => c.replace("function setExtOn(on){on=on===true;if(!hasExt()||on===extOn)return;extOn=on;", "function setExtOn(on){on=on===true;if(!hasExt()||on===extOn)return;extOn=on;if(!on)progress={};"), async x => { x.A.setProgress({ 99: true }); x.A.setExtOn(true); x.A.setExtOn(false); return x.A.progress[99] === true; }],
  ];
  for (const [name, mutate, test, opts = {}] of faultRuns) {
    const code2 = mutate(CODE); let caught;
    if (code2 === CODE) caught = false; else { try { const cl = {}; const x = boot(code2, { cloud: cl, ...opts }); x.A.renderHome(); if (opts.signed) { await x.signIn(U1); await tick(30); } await x.A.switchCourse("y10"); await tick(30); x.A.renderMe(); caught = !(await test(x)); } catch (e) { caught = true; } }
    ok(caught, `deliberate fault: ${name} is caught`);
  }
  done();
})().catch(e => { console.log("FAIL the test crashed: " + e.stack); console.log("RESULT " + P + "/" + (P + F + 1)); process.exit(1); });
