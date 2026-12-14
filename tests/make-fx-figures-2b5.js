// Writes the TEST-ONLY fixture course tests/fixtures/fx-figures-2b5.js ("fxj", Phase 2b-5, docs/figures-2b5.md):
// timelines. Every answer is computed here from the figure's data, never typed by hand: times are kept in tenths as whole
// numbers, so no rounding can creep in. tests/figures-2b5.test.js checks that the file is up to date and works every
// answer out again on its own, from the drawn SVG.
// Usage: node tests/make-fx-figures-2b5.js [--write]     (without --write: print what would be written)
const fs = require("fs"), path = require("path");
const OUT = path.join(__dirname, "fixtures", "fx-figures-2b5.js");

// ---- exact helpers: times in tenths
const T = v => Math.round(v * 10), fromT = t => String(t / 10);
const at = (f, l) => { const e = f.events.find(x => x.l === l); if (!e) throw new Error("no event " + l); return T(e.at); };
const gap = (f, a, b) => at(f, b) - at(f, a);                                    // tenths
const onTick = (f, l) => (at(f, l) - T(f.from)) % T(f.step) === 0;
const firstOf = (f, ls) => ls.slice().sort((a, b) => at(f, a) - at(f, b))[0];
const inOrder = (f, ls) => ls.slice().sort((a, b) => at(f, a) - at(f, b));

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

// 1. an event's year on a tick that has no number
{ const f = { t: "timeline", need: "R", from: 1900, to: 2000, step: 10, every: 20, unit: "Year", events: [{ at: 1930, l: "Bridge opened" }] };
  if (!onTick(f, "Bridge opened") || (at(f, "Bridge opened") - T(f.from)) % T(f.every) === 0) throw new Error("1: not on an unnumbered tick");
  add({ s: "L1", q: "Fixture: in what year did the bridge open?", a: fromT(at(f, "Bridge opened")), h: "The marks go up in 10 years. The dot is one mark after 1920.", fig: f }); }
// 2. an event between two ticks (halfway)
{ const f = { t: "timeline", need: "R", from: 1900, to: 2000, step: 10, every: 20, unit: "Year", events: [{ at: 1920, l: "Farm" }, { at: 1965, l: "Train line" }] };
  if (onTick(f, "Train line")) throw new Error("2: on a tick");
  add({ s: "L2", q: "Fixture: the train line opened halfway between two marks. In what year did it open?", a: fromT(at(f, "Train line")), h: "The dot is halfway between 1960 and 1970. Half of 10 years is 5 years.", fig: f }); }
// 3. years between two events
{ const f = { t: "timeline", need: "R", from: 1940, to: 2020, step: 10, every: 20, unit: "Year", events: [{ at: 1950, l: "School built" }, { at: 1985, l: "New library" }] }, d = gap(f, "School built", "New library");
  add({ s: "L2", q: "Fixture: how many years after the school was built did the new library open?", a: fromT(d), h: `Read both years from the timeline, then take the earlier year from the later one.`, fig: f }); }
// 4. which event came first
{ const f = { t: "timeline", need: "R", from: 1960, to: 2000, step: 5, every: 10, unit: "Year", events: [{ at: 1975, l: "Park" }, { at: 1965, l: "Pool" }, { at: 1990, l: "Shop" }] };
  const w = firstOf(f, ["Park", "Pool", "Shop"]).toLowerCase();
  add({ s: "L1", q: "Fixture: which opened first: the park, the pool or the shop?", a: w, kind: "word", accept: [w, "the " + w], h: "Earlier years are further left on a timeline.", fig: f }); }
// 5. place "?" from a clue: its position is the answer, so the alt text only says it is on the line
{ const f = { t: "timeline", need: "R", from: 1900, to: 2000, step: 10, every: 20, unit: "Year", events: [{ at: 1930, l: "Bridge" }, { at: 1955, l: "?" }] }, later = 250;
  if (at(f, "?") - at(f, "Bridge") !== later) throw new Error("5: the ? is not 25 years after the bridge");
  add({ s: "L2", q: "Fixture: the event marked ? happened 25 years after the bridge opened. In what year did it happen?", a: fromT(at(f, "Bridge") + later), h: "Read the year the bridge opened, then add 25 years. Check that the ? is there on the timeline.", fig: f }); }
// 6. numbered every 20 with ticks every 5
{ const f = { t: "timeline", need: "R", from: 1900, to: 2000, step: 5, every: 20, events: [{ at: 1935, l: "Town hall" }] };
  if (!onTick(f, "Town hall")) throw new Error("6: not on a tick");
  add({ s: "L1", q: "Fixture: the marks are 5 years apart. In what year was the town hall built?", a: fromT(at(f, "Town hall")), h: "Count on in 5s from 1920: 1925, 1930, …", fig: f }); }
// 7. a school day in hours (numbers 9 to 15, a mark every half hour)
{ const f = { t: "timeline", need: "R", from: 9, to: 15, step: 0.5, every: 1, unit: "Hour", events: [{ at: 10.5, l: "Recess" }, { at: 13, l: "Lunch" }, { at: 14.5, l: "Sport" }] }, d = gap(f, "Recess", "Lunch");
  add({ s: "L2", q: "Fixture: the timeline shows a school day in hours (13 is 1 pm). How many hours is it from the start of recess to the start of lunch?", a: fromT(d), h: "Each mark is half an hour. Count the hours from recess to lunch.", fig: f }); }
// 8. years between two events, one between ticks (multiple choice)
{ const f = { t: "timeline", need: "R", from: 1800, to: 1900, step: 10, every: 20, unit: "Year", events: [{ at: 1855, l: "Gold found" }, { at: 1880, l: "Railway" }] }, d = gap(f, "Gold found", "Railway"), y = t => fromT(t);
  const m = mc("D", y(d), [[y(d + 50), "read 1855 as 1850"], [y(d - 50), "read 1855 as 1860"], [y(at(f, "Railway")), "gave the year of the railway"], [y(d / 5), "counted the marks between them, not the years"]]);
  add({ s: "L3", q: "Fixture: how many years after gold was found did the railway arrive?", mc: m.mc, a: m.a, why: m.why, h: `Gold was found halfway between 1850 and 1860. Take that year from the railway's year, so the answer is ${m.a}.`, fig: f }); }
// 9. four events close together (labels on two levels): the order (multiple choice)
{ const f = { t: "timeline", need: "R", from: 2000, to: 2020, step: 1, every: 5, unit: "Year", events: [{ at: 2007, l: "Phone" }, { at: 2010, l: "Tablet" }, { at: 2012, l: "Robot" }, { at: 2015, l: "Watch" }, { at: 2009, l: "Camera" }] };
  const o = inOrder(f, f.events.map(e => e.l)), s = a => a.join(", "), sw = (a, i, j) => { const b = a.slice(); [b[i], b[j]] = [b[j], b[i]]; return b; };
  const m = mc("B", s(o), [[s(o.slice().reverse()), "put them latest first"], [s(sw(o, 0, 1)), "swapped the two earliest"], [s(sw(o, 2, 3)), "swapped the middle two"], [s(f.events.map(e => e.l)), "kept the order of the labels in the list, not the years"]]);
  add({ s: "L3", q: "Fixture: which list puts the five events in order, earliest first?", mc: m.mc, a: m.a, why: m.why, h: `Earlier years are further left. Read each event's year, then order them, so the answer is ${m.a}.`, fig: f }); }
// 10. place "?" from a clue, counting back (multiple choice)
{ const f = { t: "timeline", need: "R", from: 1900, to: 2000, step: 5, every: 20, unit: "Year", events: [{ at: 1975, l: "Museum" }, { at: 1960, l: "?" }] }, before = 150, y = t => fromT(t);
  if (at(f, "Museum") - at(f, "?") !== before) throw new Error("10: the ? is not 15 years before the museum");
  const r = at(f, "Museum") - before;
  const m = mc("C", y(r), [[y(at(f, "Museum") + before), "added 15 years instead of taking them away"], [y(at(f, "Museum")), "gave the museum's year"], [y(r + 50), "counted 2 marks back, not 3"], [y(r - 50), "counted 4 marks back, not 3"]]);
  add({ s: "L3", q: "Fixture: the festival marked ? started 15 years before the museum opened. In what year did the festival start?", mc: m.mc, a: m.a, why: m.why, h: `The marks are 5 years apart, so 15 years is 3 marks back from the museum, so the answer is ${m.a}.`, fig: f }); }
// 11. "?" on a tick whose position is not the answer (the alt text may say which mark it is on)
{ const f = { t: "timeline", need: "R", from: 1950, to: 2010, step: 10, every: 20, unit: "Year", events: [{ at: 1970, l: "?", pos: true }, { at: 1995, l: "Pool" }] }, d = gap(f, "?", "Pool");
  add({ s: "L2", q: "Fixture: the swimming club began in the year marked ?. How many years later did the pool open?", a: fromT(d), h: "Read the year at the ? and the year of the pool, then take one from the other.", fig: f }); }

// ---- the file
const lit = v => JSON.stringify(v).replace(/"(\w+)":/g, "$1: ");
const body = Q.map(q => {
  const o = { s: q.s, q: q.q }; if (q.mc) { o.mc = q.mc; o.a = q.a; } else { o.a = q.a; if (q.alts) o.alts = q.alts; }
  if (q.kind) { o.kind = q.kind; o.accept = q.accept; } o.h = q.h; o.fig = q.fig; return "      " + lit(o) + ",";
}).join("\n");
const text = `// TEST-ONLY fixture course "fxj" (Phase 2b-5, docs/figures-2b5.md): timelines. Never referenced by index.html; the
// tests add a COURSES entry for it.
// Generated by tests/make-fx-figures-2b5.js (every answer computed there); do not edit by hand.
registerCourseContent({
  id: 'fxj',
  pick: { L1: 40, L2: 40, L3: 40 },
  levelNames: { L1: 'Level 1 — Fixture figures', L2: 'Level 2 — Fixture figures', L3: 'Level 3 — Fixture figures' },
  units: [
    { id: 1, num: 'Unit 1', title: 'Fixture timelines', strand: 'Test only', questionPool: [
${body}
    ] }
  ]
});
`;
module.exports = { text, Q, OUT };
if (require.main === module) {
  if (process.argv.includes("--write")) { fs.writeFileSync(OUT, text); console.log(`wrote ${path.relative(path.join(__dirname, ".."), OUT)} (${Q.length} questions)`); }
  else process.stdout.write(text);
}
