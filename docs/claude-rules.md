# Detailed rules for Claude Code

Moved word for word from CLAUDE.md (chore/reduce-tokens). Before you change one of these, read its section only;
CLAUDE.md "Detailed rules" says which. Every rule here is as binding as a rule in CLAUDE.md.

## Figures
- Diagrams come from a question's own `fig` data (or a card's `figs`), drawn
  by `renderFig` in index.html. No image files. Plan and decisions:
  docs/diagram-audit.md.
- Figure labels are copied from the question text; SVG figures keep every
  number in the text too. A figure never shows the answer or any number the
  engine computed. Mark each figure `need: "R"` (always shown) or `"H"`
  (hidden when "Show diagrams" is off), and keep the question readable
  without a HELPFUL figure. Check new figures by eye at `index.html?gallery`.
- If the answer is a coordinate, a centre or an equation, the figure must be
  a sketch (`style: "sketch"`: axes, points and labels, no grid lines and no
  tick numbers), not a numbered grid. Numbered grids are for distance, area,
  perimeter and gradient. On a numbered grid, tick numbers keep at least one
  character width from every point label. See docs/diagram-audit.md 5.9.
  Stage 3 exception (owner decision, Phase 3b-2, docs/diagram-audit.md 5.13): in s3
  only, a question that says "Use the grid" and asks for a point's coordinates
  (or a coordinate) has a numbered grid (`read: true`, REQUIRED), like "Use the
  graph"; every point on it is labelled with its letter only, never its
  coordinates.
- Graphs (parabolas and lines on the grid figure, docs/diagram-audit.md 5.10):
  a numbered grid only when the question says "Use the graph" and the answer
  is a number or a list of x-values (that figure is REQUIRED); every other
  graph is a sketch. Never mark or draw a turning point, intercept or axis of
  symmetry that is the answer, and never end a curve or line at an answer
  point. Curve and line labels are copied from the question text; leave the
  curve unlabelled when its equation is the answer. On a "Use the graph"
  grid (`read: true`) every whole number is shown, centred on its tick, with
  a halo over the curve; numbers are never moved off their ticks. A point
  label's ink stays within 14 units of its own point, and at least one
  character further from any other crossing (a line meeting an axis, two
  lines meeting, O) (docs/diagram-audit.md 5.11). Graph questions are
  written in `tests/sympy_step3b.py` and put into index.html with `--write`.
- Solids and composite shapes (`t: "solid"`, `t: "comp"`, docs/diagram-audit.md
  5.12): one projection for every solid (the engine's orthographic view; a
  horizontal circle is an ellipse 0.4 times as tall as it is wide). Hidden
  edges are always dashed; on a cylinder's or cone's bottom ellipse the front
  is solid and the back dashed. Radius: a line from the centre of the top or
  base to the rim, labelled beside it. Height: a dashed perpendicular inside
  a cone, a dimension line beside a cylinder or prism. Slant height: on the
  slant edge. The unknown is the question's own letter or "?" in the accent
  colour; never draw a value the student must find. Every dimension label is
  nearer its own line than any other stroke (dashed ones and ellipse arcs
  included) and never crossed by one. A pointer crosses no other stroke;
  the one exception is a radius label's pointer, which may cross the curves
  round a radius too small for its label. Draw to scale; where that would be
  unreadable, or a size is not given, draw a readable shape with "Not to
  scale". A figure for a question from `tests/sympy_new_bank.py` goes in that
  script (`fig=`, and `idq=` for a rewording) and into index.html with
  `python tests/sympy_new_bank.py --write`; never hand-edit `EXTRA_QUESTIONS`.
- Data and graph figures (docs/figures-2b.md): `dotplot`, `column`, `picture`, `sector`, `line`,
  `tree`, `twoway`, `venn`, and (Year 10 PR 6, docs/figures-2b.md i and j) `box` and `scatter`. A box plot has its five values and every outlier on grid lines, the
  whiskers inside the 1.5 × IQR limits and an outlier drawn as a dot; a scatter plot has every point and both ends of an optional line of best fit on grid crossings and never joins the points;
  their alt text gives positions only, never "median", "quartile", "range" or an equation (tests/y10-statfigs.test.js). Every value sits on a tick, a grid line, a half symbol or a grid
  crossing (column and picture axes from 0); sectors match their values; tables, trees and Venn
  diagrams add up (a "?" must be solvable); the answer is never printed in the figure (tick
  numbers aside). tests/figures-2b.test.js checks every such figure in every course.
- Grid and square figures (docs/figures-2b3.md): `gridmap` and `squares`. A grid map names cells: columns A, B, C…
  from the left along the bottom, rows 1, 2, 3… from the bottom up; every mark and route vertex at its cell centre, every
  route step horizontal or vertical, the compass outside the grid. `squares` rows are `.` empty, `#` full, and a half
  cell named by its shaded corner (a bottom-left, b bottom-right, c top-right, d top-left); up to 3 shapes; no area or
  count printed or in the alt text. A cell the question asks for is never in the alt text unless the question gives it.
  A column graph may have `vals2` with two `names` (two touching bars, a key above); every column graph without them is
  drawn byte for byte as before. tests/figures-2b3.test.js checks every such figure in every course.
- Measuring and symmetry figures (docs/figures-2b4.md): `ruler`, `jug`, `dial` and `sym` on `polygon`. Every object end,
  water level and pointer exactly on its value; ruler numbers every 1, 2 or 5 cm so neighbours stay 8 units apart; jug
  numbers outside the wall; dial numbers inside the ticks, never reached by the pointer; dashed lines from a vertex or a
  side's midpoint, 10 units past both. The alt text gives every reading (data) but never a computed answer (a length by
  subtraction, an amount to add, a difference), never "symmetry" and never a count of lines. The fixture
  (tests/fixtures/fx-figures-2b4.js) is written only by `node tests/make-fx-figures-2b4.js --write`, which computes
  every answer. A new figure type leaves every existing figure byte-identical to main (tests/figures-2b4.test.js).
- Timelines (docs/figures-2b5.md): `timeline`. Every tick, number and event dot exactly on its value; numbers at least 8
  units apart (the engine numbers every 2, 4, 5… times `every` when they would be closer); 1–6 events, each a dot with
  a straight leader to its label, labels on two levels above and below the line, 8 units from every text and 4 from
  every stroke; a timeline that cannot be laid out is not drawn. The alt text gives each named event's time (data);
  a "?" is only "on the line" unless the event has `pos: true` (its position is not the answer); never a time worked out.
  The fixture (tests/fixtures/fx-figures-2b5.js) is written only by `node tests/make-fx-figures-2b5.js --write`, and
  every existing figure stays byte-identical to main (tests/figures-2b5.test.js).
- Wide fonts (PR #28 review): labels use system fonts, so a phone may draw them wider than this
  PC. Every Phase 2b figure and every figure of a course other than Year 9 is drawn for labels 1.3
  times the estimated width (`FIG_WIDE`); column category names at least 8 units apart; every label
  inside the viewBox. tests/figure_labels_ui.py checks them twice: in the page's font and in DejaVu
  Sans (docs/figures-2b.md section 1). Year 9 figures stay as they are.
- Venn set names (PR #47): a set-name label that contains a descender letter (g, j, p, q, y) sits 4 units higher than one that
  does not, so the circle's top never runs through it ("Sport"); every Venn figure whose names have no descender is drawn as before
  (tests/y9-additions.test.js).
- Exponential and log curves (Year 10 PR 4, docs/diagram-audit.md 5.15): `curves: [{fn: "exp", a, k}]` (y = k·a^x, a > 1, k > 0, k optional = 1) and `{fn: "log", a, h}` (y = log_a(x − h), a > 1, h optional = 0) on the grid figure; never labelled (the equation or its constant is the answer); only on a "Use the graph" read grid; bad input draws no curve; the parabola and line code is untouched (tests/y10-curves.test.js).
- Hyperbolas and shaded regions (Year 10 PR 5, docs/diagram-audit.md 5.16): `curves: [{fn: "hyp", a, h, k}]` (y = a/(x − h) + k, a not 0, two branches clipped exactly, never labelled) and `shade: [{eq, side: "above"|"below"}]` (where every half-plane overlaps; `lines` draws the boundaries, `dash: true` for a strict inequality) on the grid figure; the alt text gives no a, h, k or inequality sign; every other grid figure is byte for byte as on main (tests/y10-regions.test.js).
- Summary card diagrams (y10-summary-cards, docs/figures-2b.md o): `t: "area"` (area model of a square with side a + b; `open` = the last cell is dashed), `t: "quart"` (an odd number of values, the median in a box, Q1 and Q3 under the halves), `ray` on `numberline`, shade `"A"` on `venn`, `hl` and `at` on `trig`, `k` on `fn: "poly"`, `tall` on `rtri`. The numbers in a card's diagram match an example on the same card (the worked example or the step box), read back from the drawn SVG (tests/y10-cards.test.js); with "Show diagrams" off the diagram and its caption are both hidden and the card must still make sense.
- Year 9 Summary card forms (y9-summary-cards, docs/figures-2b.md p): `t: "cutsq"` (`a, b, n, sum, dif, r`; r between 0 and 1), `t: "bear"` (`brg` more than 0 and less than 90, `l, d, e`), `t: "hist"` (`from, step, vals, x, y`; equal groups, bars touch, numbers on the edges) and `area` with `c`, `d`, `r2` (a rectangle with different sides); `alt` is required and bad data draws nothing. The numbers of a card's diagram are read back from the drawn SVG and must equal the card's example (tests/y9-cards.test.js); the approved card text is `tests/y9-cards.jsonl`.
- Polynomial curves, sin and cos graphs and circle axes (Year 10 PR 7a, docs/figures-2b.md k, l and m): `curves: [{fn: "poly", a, z: [zeros]}]` on the grid figure (y = a(x − z1)(x − z2)…, a repeated zero listed twice, clipped exactly, never labelled), `t: "trig"` (x from 0° to 360° with a light grid line every 30°, `y: [lowest, highest, step]`, curves `{fn: "sin" | "cos", a, b, c}`) and `axes: 1` on the circle figure; the alt text gives only what a sighted student reads, never an equation, an amplitude or a solution; every other figure is byte for byte as on main (tests/y10-funcfigs.test.js).
- Circle geometry (Year 10 PR 7b, docs/figures-2b.md n): `t: "cgeo"`, `{need, on, pts, segs, angs, lens, right, hide}` on a circle of radius 1 with centre O; `on` = points on the circle by angle, `pts` = other points by rule (`["tan",A,B]`, `["tl",A,k]`, `["meet",A,B,C,D]`, `["on",A,B,t]`), the centre is drawn only when a line uses O, a hidden point has no letter and is not in the alt text; angle labels equal the drawn angle, length labels are in proportion to the drawn lengths; bad data draws nothing; the alt text never gives the answer or a theorem name (tests/y10-circlefigs.test.js).
- Solids (Year 10 PR 3, docs/diagram-audit.md 5.12): `kind: "pyramid"` (w, d, h; apex above the base centre; height clamped to 1.2 times the base, then "Not to scale"; options `edge`, `faceang`) and the box and cube options `diag`, `base`, `ang`; no other solid is redrawn (tests/y10-figures.test.js).
- Table figures (chore/table-fit-fonts): every table figure fits its figure box on a 320 px card with 4 px to spare,
  light and dark, in the page's font and in DejaVu Sans (tests/table_fit_ui.py). A table too wide for that gets
  `compact: true` (a smaller font, narrower cells); a table without it renders and is styled byte for byte as main
  (tests/table-render.test.js).
- Geometry and number figures (docs/figures-2b2.md): `numberline`, `clock`, `fraction`, `circle`,
  `polygon`, `parallel`, `angpoint`, `rectilinear`, `cubes`, `net`. Drawn to scale; every numbered
  angle within 0.5° of its label; ticks, points and clock hands exact; equal-side ticks and parallel
  arrows only where true, every arrow of one group pointing the same way; side labels at least 8 units
  apart, and two facing each other across a notch at different heights; a net must fold into its
  solid; an unknown angle carries only its letter; a clock's alt text never gives the time. tests/figures-2b2.test.js checks every such figure in every course.
- Stage 4 card forms (docs/figures-2b.md q): `ftree` (factor tree, primes circled), `bar` (equal parts with
  bracketed groups), `sect` (a sector) and `area` with one row, `c(a + b)` (no `d`; needs `alt`). Bad data draws nothing.
- Stage 3 card forms (docs/figures-2b.md r): `cmp`, `nest`, `tank`, `prism`, and the options `gap`, `labs`, `bare`,
  `len`, `max`, `cell`, `bw`. Only the card "Scales" may have a column that ends halfway between grid lines.
- Stage 2 card forms (docs/figures-2b.md s): `dots`, `tally`, `balance`, `compass`, `solids`, and the options `r` (circle
  radius) and `cell` (grid square) of `fraction`; the alt text is made by the code and bad data draws nothing.
- Jug (mL) and dial numbers from 1 000 up, and their alt text, use the narrow no-break space U+202F.

## Marking
- Marking (docs/marking-2a.md): `markAnswer` in index.html is shared by every
  course. Every question accepts letters of a monomial and prime powers in any
  order, π forms (10×π = π10 = 10π, 9π/2 = 4.5π) and the units the marker
  strips; nothing is expanded or worked out, so "Factorise", "Expand", a stated
  rounding and "x = …" vs "y = …" still decide. Other answer types are a field
  on the question: `mixed: true`, `simplest: true`, `form: "fraction"` or
  `"mixed"` (the right value in the wrong form gets a reply, not a mistake), `kind: "word"` with
  `accept`, `kind: "time"`, `mc` (5 options, `a` "A"–"E"). A question without
  a field is marked as before. Any change to Year 9 marking must be in
  tests/marking-changes-2a.json (`node tests/marking-diff.test.js --write`,
  reviewed by the repo owner); a change from right to wrong is never allowed.
  A course may set `strictUnits: true` (s2 and s3, docs/marking-3a2.md, docs/marking-3a3.md): there a typed length,
  area, volume, capacity, mass or time unit must be the answer's or an alt's, with the typed amount right against an
  alt in that unit, or the answer is wrong ("Check the unit."); the course is found from the question's ID prefix, so
  Year 9 and s4 are not affected. A `kind: "time"` answer typed in words ("3 o'clock", "half past 7") is right only
  when it is one of the question's own alts. A course may set `strictPercent: true` (s3 only, docs/marking-3b1.md):
  there a typed "%", "percent" or "per cent" is right only against a "%" form, and a number typed without one is
  not right only through a "%" form (docs/marking-3b3.md). `strictMeasures: true` (s3 only) reads ha, m³, kL and t as
  units and takes a bare number only in the answer's own unit; a question's `clock: 24` or `clock: 12` takes only that
  clock's forms. Year 9, s4 and s2 are not affected (s3-bank.test.js compares every Year 9, s4 and s2 form with the
  base ref's page).
- Summary card rules (y10-summary-cards, docs/courses-design.md 6.9), for every course's cards: (1) one short example on every card; a step-by-step example (a numbered box of 3 to 6 steps, words and maths in each, no line of maths over 31 characters) only on harder or comparison cards; (2) when a number is added to both sides, show it on both sides before adding up, for example x² + 12x + 36 = 4 + 36, then (x + 6)² = 40; (3) an example is never a Practice question; (4) videos: optional, a plain link at the bottom of the card (no embed, no iframe), with title, channel and length shown, 10 minutes or less, Australian teachers first, then Khan Academy, chosen or approved by the owner; run `python tests/check_videos.py` when a video is added or changed. Only the title, channel and length of a video can be checked by script; the owner chose the videos. A figure that the example cannot be read without has need "R".
- Compound inequalities (PR #49, docs/marking-ineq.md): when the stored answer or an alt is `x≤−4 or x≥5` or `−7<x<4`, a reply that is
  the same set of numbers in the same letter is also right ("x≤−4, x≥5", "4>x>−7", "x<4 and x>−7"; end points equal by value or normalised
  text, strict and non-strict kept apart). It runs last in `markTyped`, so it only turns a wrong into a right; single inequalities and every
  other answer are marked as before (tests/marking-ineq.test.js).

## Assessment bank
- Assessment bank (`ASSESSMENT` in index.html): edit only
  `tests/sympy_assessment_bank.py` and run it with `--write` (it rewrites
  the bank line and docs/assessment-bank-review.md). Every question needs
  its tags, a sympy value and at least one wrong answer. Bank questions are
  shown only in the ability test (and the planned exam), never in Practice,
  Review mistakes or the gallery, and must not be near-duplicates of
  Practice questions. The ability test never shows a question's answer or
  hint, and its answers never reach the mistakes book or Today
  (docs/ability-test.md).
- Year 10 ability test bank (`content/y10-ability.js`, PR 8a): edit only `tests/sympy_y10_ability.py` and run it with `--write`
  (it also writes the AB10_BANK version in index.html and docs/y10-ability-review.md). Never in Practice, Review mistakes or the gallery;
  never an Extension unit; no multiple choice. A saved ability test's course is found from its question IDs (`abKind`), never from the open course.
- Year 10 mock test bank (`content/y10-mock.js`, PR 8b): edit only `tests/sympy_y10_mock.py` and run it with `--write` (it also writes the `YM_BANK` version in index.html and docs/y10-mock-review.md).
  Never in Practice, Review mistakes or the gallery; never an Extension unit; no multiple choice. A saved result's kind is found from its `paper` field (`cleanMockOne`), never from the open course; `mock: true` is the OC mock test (s3), `mock: 'y10'` the Year 10 one (docs/mock-test-y10.md).

## Stage 2
- Stage 2 (`s2`, docs/courses-design.md Part 3): `content/s2.js` is written only by
  `python tests/sympy_s2_bank.py --write` (it also writes the s2 version and docs/s2-questions-review.md). Every L3
  question is multiple choice: 5 different options from real mistakes, `a` "A"–"E", each letter 20 to 36 times across
  the 138 L3 questions of units 1–23 (a later change never moves an earlier unit's key: place_keys places the earlier
  units first), and the hint names the right option. Numbers of 4+ digits use U+202F as the thousands separator.
  A change leaves every other s2 question byte-identical to main (checked against main); a question replaced by a
  better one (Phase 3a-3: figure swaps) has `replaces` in the generator, keeps its place and level, and is listed old
  ID → new ID under "3a-3 changes" (the s2 ID tests allow exactly the listed IDs to go). Fractions, mixed numbers (only
  when the question asks for one), lengths, areas, grid cells, capacities, masses, volumes, durations and clock times
  are answer kinds in the generator; a figure the course needs but the engine lacks is listed under "Figure gaps" in
  docs/s2-questions-review.md, not built in a content PR. s2 is offered (`ready: true`, Phase 3a-3: picker, sync,
  daily goal like s4) and has `keypad: false` (no maths keypad or "Tip" line on its cards); a course without the field
  keeps both.

## Stage 3
- Stage 3 (`s3`, docs/courses-design.md Part 4): `content/s3.js` is written only by `python tests/sympy_s3_bank.py
  --write` (it also writes the s3 version and docs/s3-questions-review.md), which imports the s2 and s4 helpers and
  leaves s2 and s4 byte-identical. 24 units from the map (3b-1 = 1–8, 3b-2 = 9–16, 3b-3 = 17–24); s3 is offered
  (`ready: true`, Phase 3b-3: picker, sync, daily goal like s2). Every L3 is multiple choice with 5 options from real
  mistakes, each letter the key 5 to 14 times across the 48 L3 questions of each phase and 22 to 36 times across all
  144 (a later phase never moves an earlier unit's key: place_keys places the earlier units first); U+202F thousands
  separator. A time question says "24-hour time" or "12-hour time" and has `clock: 24` or `clock: 12`; a question that
  names its unit takes only that unit, otherwise the same amount in another unit is an alt (docs/marking-3b3.md). A percentage answer's
  question says "as a percentage"; a "Round …" question's unrounded value is a wrong form. A later phase leaves every
  earlier unit byte-identical to main (checked against the base ref). No protractor figure: unit 15 uses `angpoint`
  with given sizes, each angle drawn to scale (within 1°), the unknown labelled with a letter or "?" and never its size
  (protractor reading is a known gap). Every s3 check passes with the base ref (`S3_BASE_REF`) before and after a
  merge.

## OC mock test and OC bank
- OC mock test (Phase 4a, docs/mock-test-4a.md): only a course with `mock: true` (s3) shows it. The paper's mix is the
  one object `MOCK_BLUEPRINT` (sources with their strand counts; unit cap 2, no two of one unit next to each other, each
  key 5–9 times, no question of the last 2 papers); rules are relaxed only in its `relaxOrder` (no-repeat, then
  adjacency), never the strand counts, the unit cap or the key spread. Options keep their stored order. Mock answers
  never reach Review mistakes, mastery, scores, Mark Done, Today or the daily goal. The test in progress is on the
  device only (localStorage `mockRun:<course>:<uid or local>`, never the cloud); finished attempts are the course field
  `mockTests` (last 100, cleaned on every read, merged by id keeping the earlier finishedAt). While a test is in
  progress, course switching, the Parent view and every study page that shows questions, hints, strategies or concept
  notes (a unit, Review mistakes, the gallery) are blocked; Home, Me, Resume and Discard stay open
  (tests/mock-4a.test.js, tests/mock_4a_ui.py).
- OC-style bank (Phases 4b-1 to 4b-3, docs/oc-questions-review.md): `content/oc.js` is generated; edit tests/sympy_oc_bank.py and
  run it with `--write` (it rewrites content/oc.js, the `OC_BANK` version in index.html and the generated part of the
  review doc). The bank is NOT a course: no picker entry, home page, Practice, Review mistakes, daily goal or gallery;
  index.html loads it only when an OC mock paper is built or reviewed (tests/oc-bank.test.js). IDs are
  `oc-` + hashId("oc|" + (idq or q)) (the same idq rule). Every question is our own (no NESA, Cambridge or commercial
  OC-prep wording, not even reworded), 5 different options, each wrong option with a why note (review doc only), the key
  computed in the generator; existing figure types only. The mock's oc source uses the topic as the unit; the mix per
  source is in MOCK_BLUEPRINT (4b-3: oc 20 + s3 L3 15; the mixes are in docs/mock-test-4a.md 9). The bank grows in batches
  of 50 (strands 25 / 17 / 8, each type at least 8, at most 8 of a topic, keys 8–12 per letter, placed per batch); every
  earlier batch stays byte-identical to main (its questions are the first lines of content/oc.js); at most 20 questions
  of one topic in the bank; a new batch has new topics (batch 2 at least 4, batch 3 at least 3), no near-duplicate of an
  earlier question, and a "differs from batch 1 (batches 1 and 2) because …" note (review doc only) on each question in
  an earlier topic. Chance is one-step only (Stage 3: no two spins, rolls or draws). Every oc figure must be drawn by
  the engine (oc-bank.test.js).

## Help page
- `HELP` in index.html holds the parent guide in English (`en`) and Traditional Chinese (`zh`). Every change is made in
  both texts, with the same sections, lists, tables and links (tests/help.test.js).
- When sign-in, linked parents, the saved data, Reset, deletion or the tests of a course change, check both texts in
  the same PR. tests/help.test.js fails when a saved field or a course's tests change.
- Never put a name, email address, phone number or chat link in it (the site and the repo are public). Families contact
  "the person who introduced you to this website" (owner decision, 2026-12-27).
- The link is on the home page of every course only, not on study or test screens (owner decision, 2026-12-27).
- Deletion is done by hand by the owner; the app has no "delete my data" button.

## Courses and picker
- Only courses with content are `ready` (offered). With one ready course
  there is no picker and nothing changes on screen.
- Picker order (fix/picker-order-year-groups, docs/courses-design.md 5.1): the picker and the Parent view show
  the courses youngest first, `PICK_ORDER` (Years 3–4, Years 5–6, Years 7–8, Year 9); `COURSES` keeps its own
  order (Year 9 first: the start-up course). A course whose units have `part` (s2, s3) groups its home cards
  under "<year> topics" headings, part A, A/B, B, unit-number order inside each, no empty heading and no
  per-card year line; a course without `part` (Year 9, s4) renders as before (tests/picker-order.test.js).
- `PICK_ORDER` now ends with Year 10: `['s2','s3','s4','y9','y10']` (PR #48, docs/courses-design.md part 6).
- Extension units (PR #48): a unit with `ext: true` in a content file is an Extension unit; its title starts with
  "Extension: ". The switch is per course, the course field `extOn` (boolean, a course document and local storage, never in
  Year 9's legacy copy of `users/{uid}`; only `true` reads as on, a missing or any other value is off). It is off by default and
  its section on the Me page shows only for a course with at least one Extension unit. While it is off, Extension units are hidden
  everywhere units are listed or counted (Home, progress totals, Review mistakes, the study plan, the Parent view). Hiding never
  deletes: progress, scores and mistakes are kept. A course with no Extension unit must look and behave as before.
