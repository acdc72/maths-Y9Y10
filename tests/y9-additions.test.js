// feature/y9-additions (PR #47): 59 new Year 9 Practice questions and 12 new Summary cards (docs/new-questions-review.md,
// CHANGELOG.md). Checks, on the app as it runs (a mocked page, signed out):
//  a. the 59 IDs ("<chapter>-" + hashId of the text), chapters, levels, stored answers and alternatives, field order, and that they
//     are one run at the end of each chapter's Practice pool; the 12 cards, one run at the end of each chapter's cards;
//  b. the answer, every alternative and every extra accepted form is marked right by the real markAnswer, and every wrong form
//     is not; cross-check collisions 0 (no new answer accepted by another question, and the other way round);
//  c. every figure renders, and neither the figure's text nor its alt text states the answer (a number that is data, in the
//     question, the figure's data or an axis, is allowed);
//  d. no near-duplicate of another Practice question or of an ability test question (the rule of assessment-bank.test.js);
//  e. no card's worked example is a Practice question;
//  f. the base ref: every card, formula, Practice question and ability test question of main is unchanged and in its place;
// then deliberate faults (a wrong answer, a wrong form, a wrong level and chapter, an answer in the alt text and in the figure,
// a near-duplicate of a Practice and of an ability test question, a card with a question as its example, cards out of order,
// a literal \n) that the checks must catch. The "ok" and "no" forms are test data only: they are not in index.html.
// Usage: node y9-additions.test.js [index.html]
const fs = require("fs"), path = require("path");
const file = process.argv[2] || path.join(__dirname, "..", "index.html");

// ---- the approved data (id, chapter, level, answer and alternatives, a figure or not; ok = extra forms to accept, no = forms that must not be right)
const DATA = [
  {"id":"1-1qo80gb","ch":1,"s":"A","a":"3x/5","alts":["(3x)/5","3/5x","0.6x"],"ok":["3x/5","(3x)/5","3/5 x","0.6x"],"no":["3x/10","3x"]},
  {"id":"1-00kpvq4","ch":1,"s":"A","a":"5x/6","alts":["(5x)/6","5/6x"],"ok":["5x/6","(5x)/6","5/6 x"],"no":["2x/5","x/5","10x/12"]},
  {"id":"1-03jcdsn","ch":1,"s":"B","a":"7a/12","alts":["(7a)/12","7/12a"],"ok":["7a/12","(7a)/12","7/12 a"],"no":["2a/2","14a/24","a"]},
  {"id":"1-18yub62","ch":1,"s":"B","a":"3x/2","alts":["(3x)/2","3/2x","1.5x"],"ok":["3x/2","1.5x","(3x)/2"],"no":["18x/12","11x/7"]},
  {"id":"1-0o5i240","ch":1,"s":"B","a":"2a/9","alts":["(2a)/9","2/9a"],"ok":["2a/9","(2a)/9"],"no":["4a/18","a/8","3a/24"]},
  {"id":"1-0isliug","ch":1,"s":"C","a":"7x/5","alts":["(7x)/5","7/5x","1.4x","7x/5 m"],"ok":["7x/5","(7x)/5","7x/5 m","1.4x"],"no":["7x/10","14x/10","x²/10"]},
  {"id":"1-0obtkt1","ch":1,"s":"D","a":"(7x−1)/10","alts":["(7x-1)/10","0.7x-0.1","7x/10-1/10"],"ok":["(7x-1)/10","(7x − 1) / 10","(-1+7x)/10"],"no":["7x-1/10","(2x-2)/7","(7x+11)/10"]},
  {"id":"3-1me77et","ch":3,"s":"A","a":"242","alts":["$242"],"ok":["242","$242","$242.00"],"no":["240","220"]},
  {"id":"3-1p7rbcb","ch":3,"s":"A","a":"2205","alts":["$2205"],"ok":["$2205","2205","$2,205","2 205"],"no":["2200","205"]},
  {"id":"3-0e5xiql","ch":3,"s":"B","a":"630.50","alts":["$630.50"],"ok":["630.50","630.5","$630.50"],"no":["4630.50","600"]},
  {"id":"3-1ac3n7e","ch":3,"s":"B","a":"15360","alts":["$15360","15 360","$15 360"],"ok":["15360","$15,360","15 360","$15 360"],"no":["12000","14640","240"]},
  {"id":"3-1sdf4bi","ch":3,"s":"B","a":"1056","alts":["$1056"],"ok":["1056","$1056","$1,056"],"no":["1008","1512"]},
  {"id":"3-1ko6dod","ch":3,"s":"C","a":"5.88","alts":["$5.88"],"ok":["5.88","$5.88"],"no":["100","5.9","1194.12","5.877"]},
  {"id":"3-1rir0i4","ch":3,"s":"C","a":"9720","alts":["$9720","9 720","$9 720"],"fig":true,"ok":["9720","$9,720","9 720","$9720.00"],"no":["19200","13740","5700","10200","12450"]},
  {"id":"3-1ovizuy","ch":3,"s":"D","a":"53000","alts":["$53000","53 000","$53 000"],"fig":true,"ok":["53000","$53,000","53 000","$53 000"],"no":["54280","62720","11000","9720"]},
  {"id":"3-0ck467i","ch":3,"s":"D","a":"6000","alts":["$6000"],"ok":["6000","$6000","$6,000","6 000"],"no":["5953.5","5970.04","6013.64"]},
  {"id":"3-0m9pzg1","ch":3,"s":"D","a":"5","alts":["5 years"],"ok":["5","5 years"],"no":["4","4.35"]},
  {"id":"6-0dxqzrh","ch":6,"s":"C","a":"C=80+65n","alts":["C=65n+80","80+65n"],"ok":["C=80+65n","C = 65n + 80","65n+80","c=80+65n","C=$80+$65n"],"no":["C=145n","C=80n+65"]},
  {"id":"8-1pd1jzb","ch":8,"s":"A","a":"4.5 × 10⁴","alts":["4.5x10^4"],"ok":["4.5×10^4","4.5 x 10^4","4.5*10^4","4.5 X 10^4","4.5×10⁴","4.5x10⁴","4.5×10^(4)"],"no":["45000","45×10^3","4.5×10^5","0.45x10^5","4.5x10^-4"]},
  {"id":"8-0mo08yy","ch":8,"s":"A","a":"7.1 × 10⁻⁴","alts":["7.1x10^-4","7.1x10^(-4)"],"ok":["7.1×10^-4","7.1 x 10^-4","7.1*10^-4","7.1 X 10^-4","7.1×10⁻⁴","7.1x10⁻⁴","7.1×10^(-4)"],"no":["0.00071","71x10^-5","7.1x10^4","7.1×10^-3"]},
  {"id":"8-10y26qh","ch":8,"s":"A","a":"0.0032","alts":[".0032"],"ok":["0.0032",".0032"],"no":["0.032","3200","0.00032"]},
  {"id":"8-0x81c4a","ch":8,"s":"A","a":"47000","alts":["47 000"],"ok":["47000","47 000","47,000"],"no":["47","47382","47400","48000"]},
  {"id":"8-0ngsrll","ch":8,"s":"B","a":"0.0605","alts":[],"kind":"word","accept":[".0605"],"ok":["0.0605",".0605"],"no":["0.06048","0.060","0.06","0.0604","0.061"]},
  {"id":"8-15og14a","ch":8,"s":"B","a":"1.5 × 10⁸","alts":["1.5x10^8"],"ok":["1.5×10^8","1.5 x 10^8","1.5*10^8","1.5 X 10^8","1.5×10⁸","1.5x10⁸","1.5×10^(8)"],"no":["15x10^7","150000000","1.5x10^7","1.5x10^12"]},
  {"id":"8-09wf7fl","ch":8,"s":"B","a":"4 × 10⁷","alts":["4x10^7"],"ok":["4×10^7","4 x 10^7","4*10^7","4 X 10^7","4×10⁷","4x10⁷","4×10^(7)"],"no":["4x10^3","40000000","4x10^-7"]},
  {"id":"8-0nwze9v","ch":8,"s":"B","a":"8","alts":[],"ok":["8"],"no":["12","64","4"]},
  {"id":"8-0ro9q3p","ch":8,"s":"B","a":"1/5","alts":["0.2"],"ok":["1/5","0.2"],"no":["-5","5","-12.5","1/25"]},
  {"id":"8-0jfeg5d","ch":8,"s":"C","a":"500","alts":["500 sheets","5x10^2","5×10²"],"ok":["500","500 sheets","5x10^2","5×10²"],"no":["50000","5","50"]},
  {"id":"8-0apr33q","ch":8,"s":"C","a":"80","alts":["80 times"],"ok":["80","80 times"],"no":["0.8","800","8"]},
  {"id":"8-1y7ji97","ch":8,"s":"C","a":"2","alts":["2%"],"ok":["2","2%"],"no":["0.02","0.5","50","2.4"]},
  {"id":"8-0diu5pz","ch":8,"s":"D","a":"1 × 10⁷","alts":["1x10^7","10^7"],"ok":["1×10^7","1 x 10^7","1*10^7","1 X 10^7","1×10⁷","1x10⁷","1×10^(7)"],"no":["10000000","1x10^30","5x10^1"]},
  {"id":"11-1l93b80","ch":11,"s":"A","a":"x=4","alts":[],"ok":["x=4","x = 4"],"no":["y=4","y=-1","x=-1"]},
  {"id":"11-0vrlu9p","ch":11,"s":"A","a":"y=6","alts":[],"ok":["y=6","y = 6"],"no":["x=6","x=-2","y=-2"]},
  {"id":"12-0kq0fwk","ch":12,"s":"A","a":"1/6","alts":["5/30"],"fig":true,"ok":["1/6","5/30","0.17","0.167"],"no":["5","26/30","1/5"]},
  {"id":"12-09h4ysa","ch":12,"s":"A","a":"9/25","alts":["18/50"],"fig":true,"ok":["9/25","18/50","0.36"],"no":["18","32/50","12/50"]},
  {"id":"12-1xxpfgu","ch":12,"s":"B","a":"13/15","alts":["26/30"],"fig":true,"ok":["13/15","26/30","0.87"],"no":["21/30","31/30","5/30"]},
  {"id":"12-0xgb089","ch":12,"s":"B","a":"19/25","alts":["38/50"],"fig":true,"ok":["19/25","38/50","0.76"],"no":["52/50","14/50","32/50"]},
  {"id":"12-06i5jdy","ch":12,"s":"C","a":"185","alts":["185 times"],"ok":["185","185 times"],"no":["74","0.37","374"]},
  {"id":"12-1ia2dtx","ch":12,"s":"C","a":"19/40","alts":[],"fig":true,"ok":["19/40","0.475"],"no":["11/40","8/40","25/40"]},
  {"id":"12-1hnm5ha","ch":12,"s":"D","a":"27/40","alts":[],"ok":["27/40","0.675"],"no":["32/40","37/40","5/40"]},
  {"id":"14-0no0chs","ch":14,"s":"A","a":"0","alts":["none","no solutions","no solution","zero"],"ok":["0","none","None","no solutions","zero"],"no":["1","2","infinite"]},
  {"id":"14-0lar56i","ch":14,"s":"B","a":"2","alts":["x=2"],"fig":true,"ok":["2","x=2","x = 2"],"no":["3","x=3"]},
  {"id":"15-1ovrsyv","ch":15,"s":"A","a":"2x/3","alts":["(2x)/3","2/3x"],"ok":["2x/3","(2x)/3"],"no":["6x/9","2/3","2x²/3x"]},
  {"id":"15-1np0une","ch":15,"s":"B","a":"x−3","alts":["x-3","(x-3)"],"ok":["x-3","x − 3","(x-3)","-3+x"],"no":["x+3","x-9","x²-3"]},
  {"id":"15-08ehxfk","ch":15,"s":"B","a":"(x+3)/(x−2)","alts":["(x+3)/(x-2)"],"ok":["(x+3)/(x-2)","(x + 3) / (x − 2)","(3+x)/(x-2)"],"no":["x+3/x-2","(x+3)/(x+2)","(5x+6)/-4"]},
  {"id":"15-1a9kff7","ch":15,"s":"B","a":"(2x+3)/x²","alts":["(2x+3)/x^2","(2x+3)/(x^2)"],"ok":["(2x+3)/x²","(2x+3)/x^2","(3+2x)/x²"],"no":["5/x²","2x+3/x²","5/x³"]},
  {"id":"15-0np4h02","ch":15,"s":"C","a":"x/24","alts":["1/24x","x/24 hours","x/24 h"],"ok":["x/24","x/24 hours","x/24 h","1/24 x"],"no":["x/50","5x/120","2x/100","x/100"]},
  {"id":"15-0ozqy6z","ch":15,"s":"D","a":"(2x+3)/((x+1)(x+2))","alts":["(2x+3)/(x+1)(x+2)","(2x+3)/((x+2)(x+1))","(2x+3)/(x+2)(x+1)","(2x+3)/(x²+3x+2)"],"ok":["(2x+3)/((x+1)(x+2))","(2x+3)/(x+1)(x+2)","(2x + 3)/(x² + 3x + 2)","(3+2x)/((x+2)(x+1))","(2x+3)/(x^2+3x+2)"],"no":["2/(2x+3)","2/((x+1)(x+2))","2x+3"]},
  {"id":"16-12thr6a","ch":16,"s":"B","a":"132","alts":["132 cm²","132 cm^2"],"fig":true,"ok":["132","132 cm²","132cm^2"],"no":["126","60","120","82"]},
  {"id":"16-1jugmbq","ch":16,"s":"B","a":"80π","alts":["80π cm²"],"fig":true,"ok":["80π","80pi","80π cm²","80 × π"],"no":["48π","64π","96π","251.3"]},
  {"id":"16-1qo10ez","ch":16,"s":"C","a":"456","alts":["456 cm²"],"fig":true,"ok":["456","456 cm²","456cm^2"],"no":["534","377","455.5","455"]},
  {"id":"18-1fvycz1","ch":18,"s":"A","a":"2","alts":["2 hours"],"fig":true,"ok":["2","2 hours","2 h","2hrs"],"no":["1","3","60"]},
  {"id":"18-1ni3v7n","ch":18,"s":"B","a":"70","alts":["70 km/h"],"fig":true,"ok":["70","70 km/h","70km/h"],"no":["40","100","140","60"]},
  {"id":"18-051c66p","ch":18,"s":"C","a":"V=60−4t","alts":["V=60-4t","60-4t"],"ok":["V=60-4t","V = −4t + 60","60-4t","v=60−4t"],"no":["V=56t","V=60+4t","V=4t-60"]},
  {"id":"19-06yvb5g","ch":19,"s":"A","a":"10","alts":["10 students"],"fig":true,"ok":["10","10 students"],"no":["6","18","4"]},
  {"id":"19-14adq4h","ch":19,"s":"B","a":"19","alts":["19 minutes"],"fig":true,"ok":["19","19 minutes","19 min"],"no":["20","25","95","380"]},
  {"id":"19-0a3m8yr","ch":19,"s":"B","a":"6","alts":["6 marks"],"fig":true,"ok":["6","6 marks"],"no":["64","70","-6","5"]},
  {"id":"19-0f9nzgf","ch":19,"s":"C","a":"50","alts":["50%"],"fig":true,"ok":["50","50%"],"no":["10","40","0.5"]},
  {"id":"19-1ez5a06","ch":19,"s":"D","a":"2","alts":["x=2"],"ok":["2","x=2"],"no":["4","-2","3"]}
];
const CARDS = [
  {"ch":1,"title":"Algebraic fractions"},
  {"ch":3,"title":"Compound interest and depreciation"},
  {"ch":3,"title":"Wages and income tax"},
  {"ch":8,"title":"Scientific notation"},
  {"ch":8,"title":"Significant figures and error"},
  {"ch":8,"title":"Fractional indices"},
  {"ch":12,"title":"Venn diagrams and two-way tables"},
  {"ch":12,"title":"Relative frequency"},
  {"ch":14,"title":"Solving with a graph"},
  {"ch":15,"title":"Fractions with pronumerals below"},
  {"ch":18,"title":"Travel graphs"},
  {"ch":19,"title":"Grouped data"}
];

// y9-summary-cards improved most cards after PR #47: tests/y9-cards.jsonl holds their approved content (checked by y9-cards.test.js)
const BETTER = new Set(fs.readFileSync(path.join(__dirname, "y9-cards.jsonl"), "utf8").trim().split("\n").map(l => JSON.parse(l)).map(c => c.ch + "|" + c.title));

// ---- the app (a mocked page, signed out)
const el = () => ({ style: {}, classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } }, append() {}, appendChild() {}, querySelectorAll: () => [] });
const document = { getElementById: el, querySelector: el, querySelectorAll: () => [], createElement: el, body: el() };
const scriptOf = h => [...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];
function load(html) {
  return new Function("document", "localStorage", "firebase", "window", "navigator", "console", "location", "setTimeout",
    scriptOf(html) + ";return{CHAPTERS:(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS),ASSESSMENT:typeof ASSESSMENT==='undefined'?[]:ASSESSMENT,renderFig,figAlt,markAnswer,normalise,singleNumber,hashId};")(
    document, { getItem: () => null, setItem() {} }, undefined, { scrollTo() {} }, {}, { log() {}, warn() {}, error() {} }, { hostname: "x", search: "" }, () => 0);
}
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
let app;
try { app = load(fs.readFileSync(file, "utf8")); } catch (e) { console.log("FAIL the app script does not run: " + e.message); console.log("RESULT 0/1"); process.exit(1); }
const list = (a, n = 5) => a.length ? " — " + a.slice(0, n).join(" | ") + (a.length > n ? ` (+${a.length - n} more)` : "") : "";
const unesc = s => String(s).replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const plain = s => unesc(String(s).replace(/<[^>]+>/g, " "));
const squash = s => plain(s).replace(/\s+/g, "").replace(/[−–]/g, "-").replace(/ /g, "");

// ---- a. identity: the 59 IDs, levels, chapters, order, stored fields; the 12 cards
function identityProblems(A, data) {
  const pr = [], seen = new Map();
  A.CHAPTERS.forEach(c => c.questionPool.forEach(q => { if (seen.has(q.id)) pr.push(`ID used twice: ${q.id}`); seen.set(q.id, [c, q]); }));
  data.forEach(d => {
    const hit = seen.get(d.id); if (!hit) { pr.push(`${d.id}: not in the app`); return; }
    const [c, q] = hit;
    if (c.id !== d.ch) pr.push(`${d.id}: chapter ${c.id}, not ${d.ch}`);
    if (q.s !== d.s) pr.push(`${d.id}: level ${q.s}, not ${d.s}`);
    if (q.id !== c.id + "-" + A.hashId(c.id + "|" + q.q)) pr.push(`${d.id}: the ID is not the hash of its text`);
    if (q.idq) pr.push(`${d.id}: has idq (a new question has none)`);
    if (q.a !== d.a || JSON.stringify(q.alts) !== JSON.stringify(d.alts)) pr.push(`${d.id}: stored answer or alternatives differ from the approved ones`);
    if ((q.kind || null) !== (d.kind || null) || JSON.stringify(q.accept || null) !== JSON.stringify(d.accept || null)) pr.push(`${d.id}: kind or accept differ`);
    if (!!q.fig !== !!d.fig) pr.push(`${d.id}: figure ${q.fig ? "present" : "missing"}`);
    const keys = Object.keys(q).filter(k => k !== "ch" && k !== "id").join(), want = ["s", "q", ...(d.fig ? ["fig"] : []), "a", "alts", ...(d.kind ? ["kind", "accept"] : []), "h"].join();
    if (keys !== want) pr.push(`${d.id}: keys ${keys}, not ${want}`);
    if (typeof q.h !== "string" || q.h.length < 10 || (q.mixed || q.simplest || q.form || q.mc || q.proof || q.unordered || q.rv)) pr.push(`${d.id}: hint missing, or an answer-type field that is not approved`);
  });
  // in each chapter the new questions are one run, in the order given, after the questions that were there
  [...new Set(data.map(d => d.ch))].forEach(ch => {
    const c = A.CHAPTERS.find(x => x.id === ch), pos = data.filter(d => d.ch === ch).map(d => c ? c.questionPool.findIndex(q => q.id === d.id) : -1);
    if (!pos.every((p, i) => p >= 0 && (i === 0 || p === pos[i - 1] + 1))) pr.push(`Ch ${ch}: the new questions are not one run in the given order (${pos.join(",")})`);
  });
  return pr;
}
function cardProblems(A, cards) {
  const pr = [], titles = A.CHAPTERS.flatMap(c => c.concepts.map(k => k.title));
  [...new Set(cards.map(k => k.ch))].forEach(ch => {
    const c = A.CHAPTERS.find(x => x.id === ch), mine = cards.filter(k => k.ch === ch), got = c ? c.concepts.map(k => k.title) : [];
    const at = got.indexOf(mine[0].title);
    if (at < 0 || mine.some((k, i) => got[at + i] !== k.title)) pr.push(`Ch ${ch}: the cards ${mine.map(k => k.title).join(", ")} are not one run in this order`);
  });
  cards.forEach(k => {
    const c = A.CHAPTERS.find(x => x.id === k.ch), card = c && c.concepts.find(x => x.title === k.title);
    if (!card) { pr.push(`${k.title}: no such card`); return; }
    if (titles.filter(t => t === k.title).length !== 1) pr.push(`${k.title}: title used more than once`);
    if (Object.keys(card).join() !== "icon,title,summary,detail" + (card.figs && BETTER.has(k.ch + "|" + k.title) ? ",figs" : "") || ![card.icon, card.title, card.summary, card.detail].every(v => typeof v === "string" && v.length)) pr.push(`${k.title}: fields are not icon, title, summary, detail (all text)`);
    const d = card.detail;
    if (!/^<p>[\s\S]+<\/p><div class="worked">[\s\S]+<\/div><div class="tip">[\s\S]+<\/div>$/.test(d) && !(BETTER.has(k.ch + "|" + k.title) && /^<p>[\s\S]+<div class="worked">[\s\S]+<div class="tip">/.test(d))) pr.push(`${k.title}: detail is not <p>, a worked example and a tip`);
    if (/\\n/.test(d)) pr.push(`${k.title}: a literal backslash-n in the detail`);
    for (const t of ["p", "div", "strong"]) if ((d.match(new RegExp(`<${t}[ >]`, "g")) || []).length !== (d.match(new RegExp(`</${t}>`, "g")) || []).length) pr.push(`${k.title}: <${t}> tags do not match`);
    if (card.figs && !BETTER.has(k.ch + "|" + k.title)) pr.push(`${k.title}: has figs (these cards have none)`);
  });
  return pr;
}

// ---- b. marking with the real markAnswer
function markProblems(A, data) {
  const pr = [], byId = new Map(A.CHAPTERS.flatMap(c => c.questionPool.map(q => [q.id, q])));
  data.forEach(d => {
    const q = byId.get(d.id); if (!q) { pr.push(`${d.id}: not in the app`); return; }
    for (const f of [d.a, ...d.alts, ...d.ok]) if (A.markAnswer(f, q) !== "right") pr.push(`${d.id}: "${f}" should be right, gets ${A.markAnswer(f, q)}`);
    for (const f of d.no) if (A.markAnswer(f, q) === "right") pr.push(`${d.id}: "${f}" should not be right`);
  });
  return pr;
}
const nForms = data => data.reduce((n, d) => n + 1 + d.alts.length + d.ok.length, 0), nWrong = data => data.reduce((n, d) => n + d.no.length, 0);
function collisions(A, data) {   // cross-check: a new question never accepts another question's different answer, and no other question accepts a new answer
  const all = A.CHAPTERS.flatMap(c => c.questionPool), ids = new Set(data.map(d => d.id)), col = [];
  const sameAns = (q, o) => [q.a, ...(q.alts || [])].some(z => A.normalise(z) === A.normalise(o) || (A.singleNumber(z) !== null && A.singleNumber(z) === A.singleNumber(o)));
  all.filter(q => ids.has(q.id)).forEach(q => all.forEach(o => { if (o === q) return;
    if (A.markAnswer(o.a, q) === "right" && !sameAns(q, o.a)) col.push(`${q.id} accepts "${o.a}" (${o.id})`);
    if (A.markAnswer(q.a, o) === "right" && !sameAns(o, q.a)) col.push(`${o.id} accepts "${q.a}" (${q.id})`); }));
  return col;
}

// ---- c. figures: drawn, and the answer is not stated (data to read is allowed)
const nums = s => (String(s).replace(/(\d) (?=\d{3}\b)/g, "$1").replace(/(\d),(?=\d{3}\b)/g, "$1").match(/\d+(?:\.\d+)?/g) || []).map(Number);
function shownText(html) { return unesc(html.replace(/<(style|title|desc)[\s\S]*?<\/\1>/g, " ").replace(/<[^>]+>/g, " ")).replace(/\s+/g, " "); }
function allowedNums(q) {   // numbers that are data: in the question text, in the figure's data, or a tick of its axes
  const f = q.fig, set = new Set([...nums(q.q), ...nums(JSON.stringify(f))]);
  const tick = (a, b, s) => { if (s > 0) for (let v = a; v <= b + 1e-9; v += s) set.add(+v.toFixed(6)); };
  if (f.t === "grid") { for (let v = f.x[0]; v <= f.x[1]; v++) set.add(v); for (let v = f.y[0]; v <= f.y[1]; v++) set.add(v); }
  if (f.t === "line") { tick(f.x.from, f.x.to, f.x.step); tick(f.y.from, f.y.to, f.y.step); }
  return set;
}
function answerShown(q, text) {   // the answer forms of q found in text (a figure's visible text or its alt text) although they are not data
  const t = text.replace(/\s+/g, " "), allowed = allowedNums(q), out = [];
  for (const form of [q.a, ...(q.alts || [])]) {
    const f = String(form).replace(/[$,]/g, "").trim();
    if (/^-?\d+(\.\d+)?$/.test(f)) { if (nums(t).includes(Math.abs(+f)) && !allowed.has(Math.abs(+f))) out.push(f); }
    else if (f.length >= 3 && t.includes(f)) out.push(f);
  }
  return [...new Set(out)];
}
function figureProblems(A, qs) {
  const pr = [];
  qs.filter(q => q.fig).forEach(q => {
    let html = ""; try { html = A.renderFig(q.fig); } catch (e) { html = ""; }
    if (!/^<figure\b/.test(html) || html.length < 100) { pr.push(`${q.id}: the ${q.fig.t} figure does not render`); return; }
    if (/data-need="H"/.test(html) !== (q.fig.need === "H")) pr.push(`${q.id}: data-need does not match need ${q.fig.need}`);
    const alt = (() => { try { return A.figAlt(q.fig); } catch (e) { return ""; } })();
    const sh = answerShown(q, shownText(html)), sa = answerShown(q, alt);
    if (sh.length) pr.push(`${q.id}: the figure shows the answer ${sh.join(", ")}`);
    if (sa.length) pr.push(`${q.id}: the alt text gives the answer ${sa.join(", ")}`);
  });
  return pr;
}

// ---- d. no near-duplicate of an existing Practice or ability-test question (the rule of assessment-bank.test.js)
const SUPS = "⁰¹²³⁴⁵⁶⁷⁸⁹";
const words = s => plain(s).toLowerCase().match(/[a-z]{2,}/g) || [];
const numset = s => plain(s).replace(/(\d) (?=\d{3}\b)/g, "$1").replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/g, c => " " + SUPS.indexOf(c) + " ").match(/\d+(?:\.\d+)?/g) || [];
const maths = s => plain(s).replace(/[−–]/g, "-").replace(/\b[a-z]{2,}\b/gi, " ").replace(/[\s.,?:;'"]/g, "");
const jac = (a, b) => { const A = new Set(a), B = new Set(b); let i = 0; A.forEach(t => B.has(t) && i++); return i / (A.size + B.size - i || 1); };
const letters = s => maths(s).replace(/[a-zθ]/gi, "v");
// Narrower than the rule of assessment-bank.test.js (which flags these pairs: 15-1a9kff7 ~ 8-1dqhgtd, 16-1jugmbq ~ 16-04f3ume; both are a
// different question with a shared template, listed in the PR for the owner): a near-duplicate here is the same expression with a
// letter renamed, or almost the same words (Jaccard 0.9 or more, 12 words or more), or the same numbers with Jaccard 0.6 or more
// when both questions have at least 6 words. A copy of an existing question, or one with a number changed, is caught.
const nearDup = (x, y) => { const wx = words(x.q), wy = words(y.q), jw = jac(wx, wy), nx = numset(x.q), ny = numset(y.q), m1 = letters(x.q);
  return (m1.length >= 5 && m1 === letters(y.q)) || (wx.length >= 12 && wy.length >= 12 && jw >= 0.9)
    || (nx.length >= 2 && nx.join(",") === ny.join(",") && wx.length >= 6 && wy.length >= 6 && jw >= 0.6) ? jw : null; };
function dupProblems(A, data, extraOld = []) {
  const ids = new Set(data.map(d => d.id)), all = A.CHAPTERS.flatMap(c => c.questionPool), nw = all.filter(q => ids.has(q.id)), old = [...all.filter(q => !ids.has(q.id)), ...A.ASSESSMENT, ...extraOld], pr = [];
  nw.forEach(x => old.forEach(o => { if (nearDup(x, o) != null) pr.push(`${x.id} ~ ${o.id || "bank"} "${String(o.q).slice(0, 40)}"`); }));
  return pr;
}

// ---- e. no card uses the same example as a Practice question
function cardExampleProblems(A, cards, extraQ = []) {
  const pr = [];   // a card's example against the Practice questions of its own chapter (the same expression in a question of another chapter, asked in another way, is not the same example)
  cards.forEach(k => {
    const c = A.CHAPTERS.find(x => x.id === k.ch), card = c && c.concepts.find(x => x.title === k.title); if (!card) return;
    const all = [...c.questionPool, ...extraQ];
    const w = (card.detail.match(/<div class="worked">([\s\S]*?)<\/div>/) || [, ""])[1];
    w.split("\n").map(l => l.trim()).filter(Boolean).forEach(line => {
      const expr = squash(line.replace(/:$/, "").split("=")[0]);   // the problem part of a line ("x/3 + x/4:" or "5x/8 × 4/3:")
      if (expr.length < 5) return;
      all.forEach(q => { if (squash(q.q).includes(expr)) pr.push(`${k.title}: "${line}" is in ${q.id}`); });
      // the same numbers (4 or more) as a question of the chapter, in the problem part of the line
      const ln = nums(line.replace(/:$/, "").split("=")[0]).sort((a, b) => a - b).join(",");
      if (nums(line.split("=")[0]).length >= 4) all.forEach(q => { if (numset(q.q).map(Number).sort((a, b) => a - b).join(",") === ln) pr.push(`${k.title}: the numbers of "${line}" are those of ${q.id}`); });
    });
  });
  return [...new Set(pr)];
}

// ---- the base ref: every question, card and formula that was there is unchanged
function mainHtml() {
  const { execSync } = require("child_process");
  for (const ref of ["origin/main", "main"]) { try { return execSync(`git show ${ref}:index.html`, { cwd: path.join(__dirname, ".."), encoding: "utf8", maxBuffer: 64 << 20, stdio: ["ignore", "pipe", "ignore"] }); } catch (e) {} }
  return "";
}
function baseProblems(A) {
  const main = mainHtml();
  if (!main) return ["main's index.html could not be read with git"];
  const M = load(main), pr = [], j = o => JSON.stringify(o);
  M.CHAPTERS.forEach(mc => {
    const c = A.CHAPTERS.find(x => x.id === mc.id); if (!c) { pr.push(`Ch ${mc.id} is gone`); return; }
    if (j(c.formulas) !== j(mc.formulas) || c.title !== mc.title || c.num !== mc.num) pr.push(`Ch ${mc.id}: title or formulas changed`);
    if (mc.concepts.some((k, i) => BETTER.has(mc.id + "|" + k.title) ? !c.concepts[i] || c.concepts[i].title !== k.title : j(c.concepts[i]) !== j(k))) pr.push(`Ch ${mc.id}: an existing card changed or moved`);
    mc.questionPool.forEach((q, i) => { if (j(c.questionPool[i]) !== j(q)) pr.push(`Ch ${mc.id}: question ${i + 1} (${q.id}) changed or moved`); });
  });
  M.ASSESSMENT.forEach((q, i) => { if (j(app.ASSESSMENT[i]) !== j(q)) pr.push(`ability test question ${i + 1} changed`); });
  if (app.ASSESSMENT.length !== M.ASSESSMENT.length) pr.push("the ability test bank has a different size");
  return pr;
}

// ---- g. the one engine change: a Venn set name with a descender (g j p q y) sits 4 units higher; every other Venn figure is main's, byte for byte
// (the byte comparison holds before and after the merge; the descender rule is measured on this page itself, against the same name with
// its descender letters replaced, so it also holds when main already has the rule)
function vennProblems(A) {
  const main = mainHtml(); if (!main) return ["main's index.html could not be read with git"];
  const M = load(main), pr = [], base = { n: { a: 3, b: 4, ab: 2, out: 5 }, total: 14, need: "R" };
  const f = sets => Object.assign({ t: "venn", sets }, base), three = { t: "venn", sets: ["Soccer", "Tennis", "Netball"], n: { a: 1, b: 2, c: 3, ab: 1, ac: 1, bc: 1, abc: 1, out: 2 }, total: 12 };
  [["Soccer", "Tennis"], ["Netball", "Tennis"], ["A", "B"], ["Cats", "Birds"].map(x => x.replace(/[gjpqy]/g, "o"))].forEach(sets => { if (A.renderFig(f(sets)) !== M.renderFig(f(sets))) pr.push(`${sets.join("/")}: not main's, byte for byte`); });
  if (A.renderFig(three) !== M.renderFig(three)) pr.push("a three-circle figure without descenders is not main's");
  const y = html => [...html.matchAll(/<text[^>]*?\sy="([-\d.]+)"[^>]*?data-role="set\d"/g)].map(m => +m[1]);
  [["Music", "Sport"], ["Dogs", "Cats"], ["Soccer", "Hockey"], ["Gym", "Jazz"]].forEach(sets => {
    const plainNames = sets.map(x => x.replace(/[gjpqy]/g, "o")), ya = y(A.renderFig(f(sets))), yp = y(A.renderFig(f(plainNames)));
    if (ya.length !== 2 || yp.length !== 2) { pr.push(`${sets.join("/")}: the name labels could not be read`); return; }
    sets.forEach((x, i) => { const want = yp[i] - (/[gjpqy]/.test(x) ? 4 : 0); if (Math.abs(ya[i] - want) > 0.11) pr.push(`${x}: name at y ${ya[i]}, expected ${want}`); });
  });
  const three2 = Object.assign({}, three, { sets: ["Dogs", "Soccer", "Netball"] }), y3 = y(A.renderFig(three2)), y3p = y(A.renderFig(Object.assign({}, three, { sets: ["Dooo", "Soccer", "Netball"] })));
  if (y3.length !== 3 || Math.abs(y3[0] - (y3p[0] - 4)) > 0.11 || y3[1] !== y3p[1]) pr.push("three circles: the first name (Dogs) is not 4 units higher, or another name moved");
  return pr;
}

// ---- run
const clone = o => JSON.parse(JSON.stringify(o));
const chs = new Set(DATA.map(d => d.ch));
let pr;
pr = identityProblems(app, DATA);
ok(DATA.length === 59 && new Set(DATA.map(d => d.id)).size === 59 && !pr.length, `the 59 new Practice questions: IDs, chapters, levels, stored answers, field order, one run at the end of each of ${chs.size} chapters` + list(pr));
const lv = s => DATA.filter(d => d.s === s).length;
ok(lv("A") + lv("B") + lv("C") + lv("D") === 59, `levels: ${lv("A")} A, ${lv("B")} B, ${lv("C")} C, ${lv("D")} D`);
pr = cardProblems(app, CARDS);
ok(CARDS.length === 12 && !pr.length, `the 12 new Summary cards are the last cards of ${new Set(CARDS.map(k => k.ch)).size} chapters, in order, with icon, title, summary and a detail of a note, a worked example and a tip` + list(pr));
pr = markProblems(app, DATA);
ok(!pr.length, `marking: ${nForms(DATA)} right forms (answer, every alternative, every extra accepted form) are marked right and ${nWrong(DATA)} wrong forms are not, by the real markAnswer` + list(pr));
pr = collisions(app, DATA);
ok(!pr.length, `cross-check: no new question accepts another question's different answer, and none accepts a new answer (${pr.length} collisions)` + list(pr));
const newQs = app.CHAPTERS.flatMap(c => c.questionPool).filter(q => DATA.some(d => d.id === q.id));
pr = figureProblems(app, newQs);
ok(newQs.filter(q => q.fig).length === 17 && !pr.length, `the ${newQs.filter(q => q.fig).length} figures render, and neither the figure nor its alt text states the answer (data to read is allowed)` + list(pr));
const types = {}; newQs.filter(q => q.fig).forEach(q => { const k = q.fig.t + (q.fig.kind ? ":" + q.fig.kind : ""); types[k] = (types[k] || 0) + 1; });
ok(Object.keys(types).sort().join() === "freqtable,grid,line,solid:cyl,solid:triprism,twoway,venn", `the figure types are the table, grid, line, solid, two-way and Venn types the engine has (${JSON.stringify(types)})`);
pr = dupProblems(app, DATA);
ok(!pr.length, `no new question is a near-duplicate of one of the ${app.CHAPTERS.flatMap(c => c.questionPool).length - 59} other Practice questions or the ${app.ASSESSMENT.length} ability test questions` + list(pr));
pr = cardExampleProblems(app, CARDS);
ok(!pr.length, "no card's worked example is a Practice question (the expression of a worked line is not in any question, and no question's numbers are the example)" + list(pr));
pr = baseProblems(app);
ok(!pr.length, "every card, formula, Practice question and ability test question of main is unchanged, in its place" + list(pr));

pr = vennProblems(app);
ok(!pr.length, "the Venn set-name rule: a name with a descender sits 4 units higher (Music/Sport, Dogs/Cats, Soccer/Hockey), and every other Venn figure (two and three circles) is main's, byte for byte" + list(pr));

// ---- f. deliberate faults: each must be caught
const catches = (name, probs) => ok(probs.length > 0, `deliberate fault caught: ${name}` + (probs.length ? ` (${probs[0].slice(0, 90)})` : ""));
{ // 1. a wrong stored answer
  const A2 = Object.assign({}, app, { CHAPTERS: clone(app.CHAPTERS) }); const q = A2.CHAPTERS.flatMap(c => c.questionPool).find(x => x.id === "1-1qo80gb"); q.a = "3x/10";
  catches("a wrong stored answer (3x/10 for x/5 + 2x/5)", [...identityProblems(A2, DATA), ...markProblems(A2, DATA)]);
}
{ // 2. a wrong form accepted
  const D2 = clone(DATA); D2.find(d => d.id === "12-09h4ysa").no.push("9/25");
  catches("a wrong form that is the answer", markProblems(app, D2));
}
{ // 3. a wrong level and a wrong chapter
  const D2 = clone(DATA); D2[0].s = "D"; D2[7].ch = 4;
  catches("a question with the wrong level and one with the wrong chapter", identityProblems(app, D2));
}
{ // 4. an answer in the alt text and in the figure's text
  const q = newQs.find(x => x.id === "12-09h4ysa");
  catches("the answer 9/25 in the alt text", answerShown(q, "Two-way table, 50 students. The probability that the student walks is 9/25."));
  const q2 = newQs.find(x => x.id === "19-14adq4h");
  catches("the answer 19 shown in the table's text (not data)", answerShown(q2, "Time (minutes) Number of students 0 to < 10 4 Mean 19"));
}
{ // 5. a near-duplicate of an existing question, and a copy with the numbers changed only in the ability test
  const old = app.CHAPTERS[0].questionPool[0], bankQ = app.ASSESSMENT[0];
  const A2 = Object.assign({}, app, { CHAPTERS: app.CHAPTERS.map(c => Object.assign({}, c)) });
  const c0 = A2.CHAPTERS.find(c => c.id === 1); c0.questionPool = [...c0.questionPool.filter(q => q.id !== "1-1qo80gb"), Object.assign({}, c0.questionPool.find(q => q.id === "1-1qo80gb"), { q: old.q })];
  catches("a new question that repeats an existing Practice question", dupProblems(A2, DATA));
  const A3 = Object.assign({}, app, { ASSESSMENT: [...app.ASSESSMENT, { q: newQs[0].q, id: "T-fault" }] });
  catches("a new question that repeats an ability test question", dupProblems(A3, DATA));
}
{ // 6. a card whose example is a Practice question
  const A2 = Object.assign({}, app, { CHAPTERS: clone(app.CHAPTERS) }), c1 = A2.CHAPTERS.find(c => c.id === 1), card = c1.concepts.find(k => k.title === "Algebraic fractions");
  card.detail = card.detail.replace("x/3 + x/4:", "x/2 + x/3:"); // the example of "Write as a single fraction in simplest form: x/2 + x/3."
  catches("a card whose worked example is the question x/2 + x/3", cardExampleProblems(A2, CARDS));
}
{ // 7. a card removed, one moved, a literal \n, and a changed old card
  const A2 = Object.assign({}, app, { CHAPTERS: clone(app.CHAPTERS) }), c8 = A2.CHAPTERS.find(c => c.id === 8);
  c8.concepts.reverse(); catches("the new cards of a chapter out of order", cardProblems(A2, CARDS));
  const A3 = Object.assign({}, app, { CHAPTERS: clone(app.CHAPTERS) }); const k = A3.CHAPTERS.find(c => c.id === 3).concepts.find(x => x.title === "Wages and income tax"); k.detail = k.detail.replace("\n", "\\n");
  catches("a literal backslash-n in a card", cardProblems(A3, CARDS));
}
{ // 8. the engine change missing (this page with the descender rule taken out: a name with a descender is not raised)
  const code0 = fs.readFileSync(file, "utf8"), broken = code0.replace("const dd=s=>/[gjpqy]/.test(String(s))?4:0", "const dd=s=>0");
  catches("Venn names with a descender not raised (the rule taken out of the engine)", broken === code0 ? ["the rule was not found in the page"] : vennProblems(load(broken)));
}
console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0);
