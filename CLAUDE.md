# maths-Y9Y10 — project rules for Claude Code

## Git workflow (every new feature or fix — no exceptions)
1. Before starting: switch to main, check the working tree is clean,
   pull so main matches origin/main.
2. Create a new branch from main: feature/<short-name> or fix/<short-name>
   or chore/<short-name>.
3. Build and test on the branch only. Test locally at
   http://localhost:8000 (python -m http.server 8000).
4. Commit and push the branch. Open a pull request to main with a
   summary and test results.
5. Never merge to main, push directly to main, or change GitHub Pages
   settings unless the repo owner says so in this session.
6. After the repo owner merges: switch to main, pull, delete the local branch,
   and delete the PR's remote branch. No separate approval is needed for the
   branch of a merged PR.

## Documentation rules (very important)
- All important .md files MUST be committed and pushed to GitHub with
  the change they belong to. Never leave them local only.
- This includes: CLAUDE.md, README.md, CHANGELOG.md, and everything in
  docs/ (plans, test reports, question review files, decisions).
- Every feature or fix must update:
  - CHANGELOG.md (date, branch, what changed, test results summary)
  - README.md if usage, structure or setup changed
  - CLAUDE.md if a rule or workflow changed
  - docs/ for any plan, review list or decision record
- Before every commit, run `git status` and confirm no new or changed
  .md file is left untracked or unstaged. Report this in the PR.
- Before merging, the last commit on the branch changes its CHANGELOG
  entry from Unreleased to released, with the date and PR number.
  Anything done after merge (for example a rules deploy) is recorded in
  the next PR's CHANGELOG entry.
- The repo is PUBLIC. Before committing any .md file, search it for the
  student's name and any personal data (emails, real names of family,
  account IDs other than the public ones listed below). Remove them.
  If found, stop and tell the repo owner.

## Content rules
- Never use the student's name anywhere: app, code, comments, .md
  files, commit messages, PR text.
- Never commit PDFs, screenshots, images or helper/secret files.
- The app is one HTML file, index.html, with Year 9 inline. A new course's
  content may be in `content/<course>.js` (owner decision, 2026-12-09):
  written only by its sympy script with `--write`, loaded only when the
  course is chosen. Its `version` in `COURSES` is the first 10 hex of the
  file's sha256 (checked by tests/course-layer.test.js); the script
  updates both.
- Textbook content (the ICE-EM chapters, including the Ch 10 and Ch 20 review chapters) is a
  source of skills only: write new questions with new numbers and contexts. Never copy
  textbook text into the repo.
- Every maths answer must be independently recomputed (sympy or script)
  before it goes into the app. If unsure, list it; do not change it.
- A question's ID is a hash of its text. When rewording a question, keep the
  old text in `idq` so the ID (and saved progress) does not change. Keep
  every number in the new text, unless it is shown in the question's own
  table figure (HTML text that screen readers read).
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
- Assessment bank (`ASSESSMENT` in index.html): edit only
  `tests/sympy_assessment_bank.py` and run it with `--write` (it rewrites
  the bank line and docs/assessment-bank-review.md). Every question needs
  its tags, a sympy value and at least one wrong answer. Bank questions are
  shown only in the ability test (and the planned exam), never in Practice,
  Review mistakes or the gallery, and must not be near-duplicates of
  Practice questions. The ability test never shows a question's answer or
  hint, and its answers never reach the mistakes book or Today
  (docs/ability-test.md).
- Data and graph figures (docs/figures-2b.md): `dotplot`, `column`, `picture`, `sector`, `line`,
  `tree`, `twoway`, `venn`. Every value sits on a tick, a grid line, a half symbol or a grid
  crossing (column and picture axes from 0); sectors match their values; tables, trees and Venn
  diagrams add up (a "?" must be solvable); the answer is never printed in the figure (tick
  numbers aside). tests/figures-2b.test.js checks every such figure in every course.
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

## Course rules (docs/courses-design.md)
- Year 9 question IDs never change: tests/ids-y9.json is the snapshot
  (tests/ids-snapshot.test.js). A new course's IDs are
  `<course>-hashId("<course>|" + (idq or q))`; never feed a course ID into
  the Year 9 hash.
- A course document `users/{uid}/courses/{courseId}` holds only the course
  fields (`COURSE_FIELDS`: progress, scores, disputes, mistakes, mastered,
  disputesRemoved, resetAt, abilityTests, and mockTests since Phase 4a) plus
  schema and updatedAt. Year 9's legacy copy in `users/{uid}` keeps the first
  eight (never mockTests). The
  daily goal fields (history, goalByDay, dailyGoal, goalSetAt, goalFrom)
  are account-wide: only on `users/{uid}`, never in a course document.
  No course field goes to `users/{uid}` except Year 9's legacy copy.
- Dual write: Year 9 is also written to the legacy fields of `users/{uid}`
  until the repo owner says to stop. Never delete a legacy field without
  the owner's approval. Every write is one batch; the migration's merged
  markers are set only after the batch succeeds.
- Only courses with content are `ready` (offered). With one ready course
  there is no picker and nothing changes on screen.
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
- Picker order (fix/picker-order-year-groups, docs/courses-design.md 5.1): the picker and the Parent view show
  the courses youngest first, `PICK_ORDER` (Years 3–4, Years 5–6, Years 7–8, Year 9); `COURSES` keeps its own
  order (Year 9 first: the start-up course). A course whose units have `part` (s2, s3) groups its home cards
  under "<year> topics" headings, part A, A/B, B, unit-number order inside each, no empty heading and no
  per-card year line; a course without `part` (Year 9, s4) renders as before (tests/picker-order.test.js).
- tests/fixtures/ is test-only: index.html never refers to it.
- firestore.indexes.json is tracked, like firestore.rules: every change
  is in a PR with its full diff and tests, and is never deployed unless
  the repo owner says so in this session. Rules and index exemptions a PR
  needs are deployed before that PR is merged.

## Testing rules
- Before starting any new feature or fix: on an up-to-date main, run
  the full test run (tests/run-all) against the local file AND with
  --live. Report the summary table. If anything fails, stop and report
  to the repo owner before building.
- Every new feature must add its tests to tests/ and to run-all.
- Full test run: `python tests/run-all.py` (local) and
  `python tests/run-all.py --live`. See tests/README.md for setup.
- Before opening a PR, run every new or changed suite twice: (a) as now, against main, and (b) as if the branch were
  already merged (the base ref = the branch head: a temporary local clone with main and origin/main set to the branch
  head, tests/README.md "As if merged"). Both must pass; the PR body reports both counts. (Owner rule, PR #44; the
  lesson of PR #29, PR #35 and PR #43, whose checks failed only after the merge.)
- Rerun ALL existing test suites after any change, plus new tests for
  the change.
- Test both directions: correct answers must pass, wrong answers must
  fail. Cross-check collisions must stay at 0.
- Rounding tolerance only when the question text asks for rounding.
- Playwright check on iPhone, iPad and laptop, light and dark.
- firestore.rules is tracked in the repo. Any change to it must pass the
  emulator rule tests (tests/rules_emulator.py, in run-all), and the PR
  must show the full rules diff. Never deploy rules unless the repo
  owner says so in this session. Rule tests are never skipped: if the
  emulator cannot run, stop and tell the repo owner.
- Use Australia/Sydney local date for anything daily.

## Accounts (public info)
- GitHub: acdc72. Repo: acdc72/maths-Y9Y10.
- Live: https://acdc72.github.io/maths-Y9Y10/ (Pages from main, /)
- Firebase project: maths-y9y10. Firestore: users/{uid}. Rules: firestore.rules.
- Tests use only made-up names and emails (e.g. "Test Student A",
  parent.one@example.com). Real names exist only as runtime data.
- When testing sign-in, use the parent's Google account, not the student's.
