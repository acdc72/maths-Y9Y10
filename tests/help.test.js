// Help for parents (help-page): the two texts (English and Traditional Chinese) have the same structure, give no contact
// details, name only buttons the app has, and still match what the app saves and which tests a course has. When a check of
// "what is saved" or "tests" fails after a change to the app, update BOTH texts of HELP, then the list here.
// Then deliberate faults must each be caught. Usage: node help.test.js [index.html]
const fs = require("fs"), path = require("path");
const HTML = fs.readFileSync(process.argv[2] || path.join(__dirname, "..", "index.html"), "utf8");
let P = 0, F = 0; const ok = (c, m) => { c ? P++ : F++; console.log((c ? "PASS " : "FAIL ") + m); };
const CONTACT = { en: "the person who introduced you to this website", zh: "介紹您使用這個網站的人" };
const BUTTONS = { "Sign in": "b.append('Sign in'", Summary: "📖 Summary</button>", Practice: "✏️ Practice</button>", "Review mistakes": ">Review mistakes (", Me: "⚙️ Me</button>",
  "Link a parent": "<h3>Link a parent</h3>", "Parent view": "👪<span class=\"nav-parent-text\"> Parent view</span>", "I think my answer is right": "I think my answer is right", Reset: "Reset all scores and progress" };
// what "What is saved when your child signs in" describes
const SAVED = { COURSE_FIELDS: "progress,scores,disputes,mistakes,mastered,disputesRemoved,resetAt,abilityTests,mockTests,extOn", DAILY_FIELDS: "history,goalByDay,dailyGoal,goalSetAt,goalFrom" };
const TESTS = { y9: "ability", s4: "", s2: "", s3: "mock", y10: "ability,mock" };

function check(html) {
  const bad = [], m = /const HELP=\{en:`([^`]*)`,\s*zh:`([^`]*)`\};/.exec(html);
  if (!m) return ["texts: HELP not found"];
  const H = { en: m[1], zh: m[2] }, tags = s => (s.match(/<[^>]+>/g) || []).filter(t => !/^<\/?b>$/.test(t)).join("");
  if (tags(H.en) !== tags(H.zh)) bad.push("structure: the two texts have different sections, lists, tables or links");
  for (const [l, s] of Object.entries(H)) {
    const text = s.replace(/<[^>]+>/g, " ");
    if (/@|\+?\d[\d ()-]{7,}\d|wa\.me|whatsapp|mailto:|tel:/i.test(s.replace(/https:\/\/support\.google\.com\/families\/answer\/\d+/g, ""))) bad.push(`contact: ${l} has an email address, a phone number or a chat link`);
    if (s.split(CONTACT[l]).length !== 3) bad.push(`contact: ${l} says "${CONTACT[l]}" twice (delete, problems)`);
    if (/<(script|style|iframe|img|svg)|\son\w+=|\sstyle=|\$\{/i.test(s)) bad.push(`markup: ${l} has a script, a style or an image`);
    for (const a of s.match(/<a [^>]*>/g) || []) if (!/^<a href="https:\/\/support\.google\.com\/[^"]+" target="_blank" rel="noopener">$/.test(a)) bad.push(`markup: ${l} link ${a}`);
    for (const b of Object.keys(BUTTONS)) if (!s.includes(`<b>${b}</b>`)) bad.push(`buttons: ${l} does not name "${b}"`);
    if (!/YouTube/.test(text) || !/Google Firebase/.test(text)) bad.push(`facts: ${l} names YouTube and Google Firebase`);
  }
  for (const [b, code] of Object.entries(BUTTONS)) if (!html.replace(m[0], "").includes(code)) bad.push(`buttons: the app has no "${b}" any more`);
  for (const [k, want] of Object.entries(SAVED)) { const f = new RegExp(`const ${k}=\\[([^\\]]*)\\]`).exec(html); if (!f || f[1].replace(/['"\s]/g, "") !== want) bad.push(`saved: ${k} changed: check "What is saved" in both texts`); }
  for (const [id, want] of Object.entries(TESTS)) { const c = new RegExp(`\\{id:'${id}',title:[^\\n]*`).exec(html), got = c ? [/\bability:true/.test(c[0]) && "ability", /\bmock:/.test(c[0]) && "mock"].filter(Boolean).join() : "?"; if (got !== want) bad.push(`tests: ${id} has "${got}", the texts say "${want}"`); }
  const extra = [...html.matchAll(/\{id:'([a-z0-9]+)',title:'[^']*',navTitle/g)].map(x => x[1]).filter(id => !(id in TESTS)); if (extra.length) bad.push("tests: a new course " + extra + ": check both texts");
  const home = html.slice(html.indexOf('<div id="homeView"'), html.indexOf('<div id="lessonView"'));
  if (html.split('id="helpLink"').length !== 2 || !home.includes('id="helpLink" onclick="openHelp()"')) bad.push("place: one Help link, on the home page");
  if (!/\['homeView',[^\]]*'helpView'\]/.test(html) || !html.includes('<div id="helpView" class="lesson me"></div>')) bad.push("place: showView hides the Help page when another screen opens");
  return bad;
}
{ const b = check(HTML); ok(!b.length, "the Help page: same structure in both languages, contact wording, no contact details, safe markup, button names, saved data, tests per course, one link on the home page" + (b.length ? " — " + b.join("; ") : "")); }

// the address: #help and #help-zh only, cleaned after use
{ const src = /function helpHash\(\)\{[^\n]*\n/.exec(HTML), run = hash => { let put = null; const window = { history: { replaceState: (a, b, u) => { put = u; } } };
    const r = src ? new Function("location", "window", src[0] + "return helpHash();")({ hash, pathname: "/x/", search: "?a=1" }, window) : "?"; return r + "|" + put; };
  ok(run("#help") === "en|/x/?a=1" && run("#help-zh") === "zh|/x/?a=1", "#help opens English, #help-zh opens Chinese, and the address is cleaned (the query stays)");
  ok(["", "#", "#helpful", "#help-en", "#x-help", "#HELP"].every(h => run(h) === "|null"), "any other address is left alone"); }
// opening the page asks first during an ability test, and never saves
{ const f = /function openHelp\([\s\S]*?\nfunction renderHelp\([\s\S]*?\n[^\n]*\n/.exec(HTML);
  ok(f && /if\(abGuard\(\(\)=>openHelp\(lang\)\)\)return;/.test(f[0]) && !/saveProgress|localStorage|cloud|fbDb|innerHTML=.*lang\+/.test(f[0]), "openHelp uses the ability test's guard; the Help code saves nothing"); }

function fault(name, from, to, want) {
  const h = HTML.replace(from, to); if (h === HTML) return ok(false, `deliberate fault (${name}): the text to change was not found`);
  const b = check(h); ok(b.some(x => x.startsWith(want)), `deliberate fault (${name}) is caught`);
}
fault("an email address in the text", "A screenshot helps.", "A screenshot helps: help@example.com", "contact:");
fault("a phone number in the Chinese text", "附上截圖會更容易處理。", "附上截圖會更容易處理。0400 000 000", "contact:");
fault("the contact wording changed in one place", CONTACT.en, "the owner", "contact:");
fault("one Chinese list item removed", /<li>您連結的家長電郵地址。<\/li>/, "", "structure:");
fault("a new saved field", "'mockTests','extOn']", "'mockTests','extOn','age']", "saved:");
fault("a mock test added to Year 9", /(\{id:'y9',[^\n]*?ready:true)/, "$1,mock:'y9'", "tests:");
fault("a script in the text", "<h2>Help for parents</h2>", "<h2>Help for parents</h2><script>1</scr" + "ipt>", "markup:");
fault("the Help page not hidden by other screens", ",'helpView']", "]", "place:");
console.log(`RESULT ${P}/${P + F}`); process.exit(F ? 1 : 0);
