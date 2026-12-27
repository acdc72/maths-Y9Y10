# maths-Y9Y10 — Year 9 Maths Review

A single-page review app for Year 9 maths, organised by the chapters of the
ICE-EM Mathematics Year 9 textbook (3rd edition).

**Live:** https://acdc72.github.io/maths-Y9Y10/

## What it does

- **18 chapters** (Algebra to Statistics), numbered as in the textbook.
- Textbook **Ch 10 and Ch 20** are "Review and problem-solving" chapters and have no page of their own. Questions in
  their style are mixed into the chapters they review, marked **"Ch 10 review"** (Ch 1–9) or **"Ch 20 review"**
  (Ch 11–19) on the question card. The home page says so after Ch 9 and after Ch 19.
- Questions are written for this app; textbook text is never copied (the repo is public).
- Switching between **Summary** and **Practice** keeps the set: typed answers, ticks and the score stay.
- Each chapter has a **Summary** tab (key concepts, worked examples, formula pills) and a **Practice** tab.
- **Year 9 additions (PR #47):** 59 more Practice questions and 12 more Summary cards on topics the pools lacked: algebraic
  fractions (Ch 1, 15), compound interest, depreciation, wages and income tax with a rates table (Ch 3), scientific notation,
  significant figures, fractional indices and percentage error (Ch 8), the equations of vertical and horizontal lines (Ch 11),
  Venn diagrams, two-way tables and relative frequency (Ch 12), solving by a graph and parallel lines (Ch 14), surface area of
  prisms and cylinders (Ch 16), formulas from a rate (Ch 6) and travel graphs (Ch 18), and grouped data, back-to-back stem-and-leaf plots
  (Ch 19). Every Ch 1–19 pool is still drawn 5 A + 5 B + 3 C + 2 D. The ability test does not cover the new topics yet.
  Not built yet (they need new figure features): inequalities on a number line and drawn histograms. Review notes:
  `docs/new-questions-review.md` (the two tax questions use the ATO resident rates for 2026–27; review the year each July).
- Practice sets are drawn from a question pool in four sections:
  - **A** — direct practice, **B** — multi-step, **C** — word problems, **D** — challenge.
  - A set is 5 A + 5 B + 3 C + 2 D questions. Every chapter has at least 8 A, 8 B, 5 C and 4 D questions,
    so **New Questions** gives a fresh set.
- **Answer checking** accepts equivalent forms: `x^2` or `x²`, `sqrt(5)` or `√5`, `pi` or `π`,
  factors and terms in any order, solutions in any order, units after a number, and fractions or decimals of the same value.
  A rounding tolerance applies only when the question asks for rounding (d.p., nearest, correct to, …).
  When the question asks for a precision (N d.p., nearest degree / metre / whole number / cent), a reply with more
  decimal places than that is wrong: "56.3" for the nearest degree, "43.96" for 1 d.p. ("44" and "44.0" are fine).
  Letters of a monomial and prime powers may be in any order (15yx = 15xy, 3²×2³ = 2³·3²), π may be written
  10×π, π10 or 9π/2 = 4.5π, and units such as °C, degrees, ha, km/h, mL, m³ and units² after a number are ignored.
  "Factorise", "Expand", a stated rounding and "x = …" vs "y = …" still decide (`docs/marking-2a.md`).
- **Answer types set on a question** (`docs/marking-2a.md`): mixed numbers ("1 1/2", "1½", "1 and 1/2"), simplest form
  ("6/8" gets "Correct value, but give it in simplest form.", not a mistake), word answers with a list of accepted
  words, times ("8:35 pm" = "20:35" = "20.35"; "8.35" alone gets "Add am or pm."), and **multiple choice**: five tap buttons A–E (or keys A–E); the first tap is the
  answer, with the same goal and mistakes-book rules as a typed answer and no "I think my answer is right".
- A **symbol toolbar** (x², x³, ^, √, π, ±, °, ≤, ≥, −, ( )) sits under every answer box.
- **Proof questions** show a model proof, then the student marks themselves with **I got it** / **Not yet**.
- **Hints** per question, and **All Hints** for the set.
- **Diagrams** are drawn from each question's own numbers (SVG, no image files): right triangles (Ch 2, 13),
  quadrilaterals, congruent and similar triangle pairs, nested triangles, general triangles and angle figures (Ch 2, 7, 9,
  13, 16, 17), coordinate grids with points, intervals, lines, a circle and parabolas, drawn to scale (Ch 11 and 17; a sketch with no grid or scale numbers when the answer is a point or an equation; a numbered grid when the question says “Use the graph”), solids (cubes, prisms, cylinders, cones, spheres; hidden edges dashed) and composite shapes (Ch 1, 2 and 16), and the Summary cards for congruence tests, special quadrilaterals, similar triangles, trigonometry, gradient and the equation of a line, graphs of quadratics, composite areas, and surface area and volume. Open `index.html?gallery` to see every diagram in the app on one page, with its alt text. Answers are shown there
  only when the app runs locally (`localhost` or `127.0.0.1`), never on the live site.
  Plan and progress: `docs/diagram-audit.md`.
  **Data and graph figures** (used in Stage 2, Stage 3 and Stage 4, and in Year 9 Ch 3, 12, 14, 18 and 19 since PR #47; `docs/figures-2b.md`): dot plots, column graphs,
  picture graphs, sector graphs, line and distance–time graphs, tree diagrams, two-way tables and Venn diagrams, each
  value on a tick, a grid line or a half symbol so it can be read; the answer is never printed in the figure.
  **Geometry and number figures** (used in Stage 2, Stage 3 and Stage 4; `docs/figures-2b2.md`): number lines,
  analogue clocks, fraction models (bars, circles, hundredths grids), circles with their parts, any polygon (kites,
  regular polygons, exterior angles), parallel lines and a transversal, angles at a point, L-shapes and other
  right-angled shapes, cube stacks and nets, drawn to scale; the tests fold every net into its solid.
  **Grid maps and squares** (used in Stage 2 and Stage 3; `docs/figures-2b3.md`): grid maps with cell
  references (columns A, B, C… along the bottom, rows 1, 2, 3… from the bottom up), marks, a route and a compass; shapes
  on a unit-square grid with half squares, up to 3 shapes and a dashed mirror line; and side-by-side column graphs
  (two series with a key).
  **Rulers, jugs, kitchen scales and symmetry lines** (used in Stage 2 and Stage 3; `docs/figures-2b4.md`):
  a centimetre ruler (with millimetre marks, up to 2 objects lying along it), a measuring jug in mL or L, a round
  kitchen scale dial in g or kg, and dashed lines on any polygon from a vertex or a side's midpoint.
  **Timelines** (used in Stage 3; `docs/figures-2b5.md`): a horizontal timeline for years, days
  or hours, with ticks, numbers (spaced out automatically when they would be too close), an optional unit and up to 6
  events, each a dot with a leader to its label (or "?" for the event to find), above and below the line on two levels.
- **Mark Done** records the chapter as complete and saves the best score ("Best x / 15" on the chapter card).
  Scores saved before the current answer checker show greyed as "Old score — retake to update".

## Ability test and study plan

- The home page has a **🧭 Ability test** card: four parts of 15 minutes (Part 1 Ch 1–5, Part 2 Ch 6–9 and 11,
  Part 3 Ch 12–15, Part 4 Ch 16–19), done in one sitting each, on any days and in any order.
- **Adaptive:** in each chapter a B question first; right → a C/D question, wrong → an A question. Each chapter is
  rated **Strong** (both right), **Secure** (B right only), **Developing** (A right only) or **Weak** (both wrong).
- A timer counts down; at 0 the part ends. A chapter the time stopped (B not answered, or B wrong and A not
  answered) is **Not finished (time ran out)**, never Weak; B right with C/D not answered stays Secure. No hints and no marking during the
  test. Leaving the test screen ends the part; it restarts later with different questions.
- After all 4 parts: the rating of every chapter (never the questions or answers). Test answers do not go into Review
  mistakes, do not count toward Today and do not change chapter scores.
- **🧭 Your study plan** (home page) lists every chapter in an order that follows the topic dependency map, weakest
  first where the map allows: Weak and Developing → *Study fully*, Not finished → *Check this chapter* (ordered like
  Developing, no Year 8 pointer), Secure → *Review*, Strong → *Quick check*. A Weak
  chapter adds "Review Year 8 Ch X in the textbook" from the skill of the A question got wrong. Tap a chapter to open
  it; chapters marked Done are ticked.
- Re-test any time (suggested 4 weeks after the last). Every test is kept; the plan uses the latest complete one.
  A linked parent sees the ratings and the plan in the Parent view. Decisions: `docs/ability-test.md`.

## OC mock test (Years 5–6)

- In "Years 5–6 Review" only, the home page has a **📝 OC mock test** card: 35 multiple-choice questions (A–E), no
  calculator, **Timed (40 min)** or **Untimed**. Every paper is new and random, from the course's Level 3 questions:
  Number and algebra 17, Measurement and space 14, Statistics and probability 4; at most 2 from a unit, never two from
  one unit in a row, each letter the answer 5–9 times, and no question from the last 2 papers.
- One question per screen with Back / Next, a Flag toggle and a 35-box grid; no hints and no marking until Submit.
  Timed: a countdown, a warning at 5 minutes, and the paper submits itself at 0. A test can be left and resumed on the
  same device (the clock keeps running); Discard asks first. While a test is open, the course picker, the Parent
  view and the study pages (units, Review mistakes) wait until it is submitted or discarded.
- The result is the score out of 35 (a blank is wrong), then a review of only the wrong and unanswered questions with
  the right answer, the hint and the strategy. Mock answers never count toward Today and never go into Review mistakes.
  Results sync with the course (`mockTests`, the last 100); a linked parent sees an "OC mock tests" list. Decisions:
  `docs/mock-test-4a.md`.
- Each paper also has questions from our own **OC-style bank** (`content/oc.js`, generated by `tests/sympy_oc_bank.py`;
  review list `docs/oc-questions-review.md`): from Phase 4b-3, 20 of the bank's 150 questions and 15 from the course. The
  bank is not a course: it is loaded only for the mock test and shown nowhere else.

## Assessment bank

- A separate bank of **162 questions** for the ability test and the planned exam (`docs/requirements-assessment.md`):
  for each of the 18 chapters, 3 A (one step), 3 B (multi-step) and 3 hard (C word problem or D challenge).
- Every question is tagged with its chapter, level, concept (a Summary card title) and, for A questions, the basic
  skill it tests (each skill points to a Year 8 chapter). Auto-marked final answers only; every answer and its
  alternative forms are checked with sympy.
- Stored as `ASSESSMENT` in `index.html`, apart from the Practice pools. Only the ability test shows it: never
  Practice, Review mistakes or the gallery. The source is `tests/sympy_assessment_bank.py`; the review list is
  `docs/assessment-bank-review.md`.

## Daily goal and streak

- The home page shows **Today: n / goal** with a progress bar, the current streak (🔥 days in a row with the goal met)
  and the best streak.
- Only **first-try correct answers without a hint** count, whether from Practice, Review mistakes or a proof's
  **I got it**. A question answered correctly after a wrong try, or after its hint was opened (Show hint or All Hints),
  still shows ✅ and counts in the set score, but not toward Today. Proofs are the exception for hints: reading the
  model proof is expected. Each question counts once per set; an empty Check is not a try.
- Changing the goal in the **Me** panel starts from **tomorrow**; today keeps the goal it started with
  ("New goal 5 starts tomorrow (today's goal stays 10)."). Each day is judged against its own goal.
- Days follow Sydney time. Today not yet met does not break the streak until the day ends; a whole missed day resets it to 0.

## Review mistakes

- Every wrong answer, and every proof marked **Not yet**, goes into the mistakes book.
- The **Review mistakes (N)** card on the home page opens up to 15 of them, oldest first. They use the same question
  cards, symbol toolbar, hints and checker as Practice.
- Use the chapter chips to review one chapter only.
- A question leaves the book after it is answered correctly on **2 different days**. A wrong answer starts that count again.

## Me panel (⚙️ Me, top right)

- **Disputed answers:** after a wrong answer, tap **I think my answer is right** to save it for a parent to check
  (once per question per day). The Me panel lists them with **Remove**. **Copy all** copies the list as plain text, ready
  to paste into an AI tool for checking.
- **Daily goal:** 5, 10, 15 or 20 correct answers a day (default 10).
- **Diagrams:** "Show diagrams" on or off (default on, saved on this device only). Off hides the diagrams that only
  help; diagrams a question needs always show.
- **Link a parent:** signed in, type a parent's email (up to 2). That parent, signed in with that Google account,
  gets a read-only **Parent view**. Each linked email can be removed.
- **Reset all scores and progress:** type `RESET` to confirm. It clears chapter scores and Mark Done ticks only. The
  mistakes book, daily history, streak and disputed answers are kept.

## Help for parents (❓, home page)

- The home page of every course has a link **❓ Help for parents · 家長指南**. It opens a page in English or Traditional
  Chinese: how to start, sign in or not, what is saved, who can see it, how to delete the data, and problems.
- `https://acdc72.github.io/maths-Y9Y10/#help` opens it directly in English, `#help-zh` in Chinese.
- The page gives no contact details: families contact the person who introduced them to the website.

## Parent view (👪, top right, for a linked parent)

A parent whose email a student linked signs in with that Google account (a verified email). For each new student
the app asks once: “A student named … linked your account. Show their progress? Yes / No”. The nav then shows
**👪 Parent view** for the students the parent said Yes to (with a chooser if more than one). The parent's Me panel
lists the students shown and hidden, with **Hide** and **Show**. Everything read from a student's document is cleaned
and escaped before it is shown. It is read only and shows:
- **Summary:** chapters done out of 18, today's correct answers against the goal, current and best streak, last
  active date (Sydney time).
- **Daily history:** the last 30 days as bars against each day's goal, and the same numbers as a table.
- **Chapters:** the best Practice score per chapter; old scores (from before scores were kept per test) are greyed.
- **Review mistakes:** how many per chapter, and the 10 most-missed questions.
- **Disputed answers:** question, answer given, stored answer and date, with **Copy all**.
- **Ability tests** (Year 9): the latest complete test's rating per chapter (with up to 2 earlier tests), its study
  plan, which parts ran out of time, and a test in progress; "No ability test done yet." until one is done.
- **Exams** (Year 9): "Not available yet"; the exam is on hold (`docs/requirements-assessment.md`).
- **OC mock tests** (Years 5–6): every finished paper, newest first, with date, mode, score and time used.

## Progress and sign-in

- Signed out, everything (progress, scores, mistakes book, disputes, daily history and goal) is saved in the browser
  (`localStorage`) on that device.
- **Sign in with Google** (top right) to save it to Firebase, so it follows the student across devices.
  - Data lives in Firestore (the course layer, `docs/courses-design.md`): each course's progress in
    `users/{uid}/courses/{courseId}` (Year 9 is `y9`), and the account document `users/{uid}`, which holds the
    daily goal and history (one goal across all courses), `courseIds`, `lastCourse`, and, for older app versions,
    a copy of the Year 9 progress (the legacy fields, written with every Year 9 save).
  - The account document also holds `parentEmails` (linked parents, lower-case) and `displayName` (from Google, for
    the Parent view). A parent's own document holds `parentAccepted` and `parentDeclined` (student uids the parent
    said Yes or No to).
  - Security rules (`firestore.rules`): each signed-in user reads and writes only their own documents; a linked
    parent with a verified email may only read the student's account document and course documents. Index
    exemptions (`firestore.indexes.json`) turn off indexing of the progress maps. Both are deployed by hand, only
    when the repo owner says so (`tests/README.md`, "Deploying rules and indexes").
  - At every sign-in, data saved on the device (if it changed since its last merge) and the legacy fields are merged
    into the course document, in one batch. The merge rules are in `docs/decisions-review-streak.md`.
  - Nothing is written to the cloud until that sign-in read has worked. If it fails (offline), answers are saved on
    the device as when signed out, the Me panel says "Not synced yet", and the app tries again when it is back online,
    when the page is shown again, or on a save 30 s after the last try (`docs/courses-design.md` 2.12).
- Only courses that have content are offered, and all five are: "Years 3–4 Review" (Stage 2, `s2`), "Years 5–6
  Review" (Stage 3, `s3`), "Years 7–8 Review" (Stage 4, `s4`: 10 Year 7 units and 8 Year 8 units, 396 questions) and
  "Year 9 Maths Review" (`y9`) and "Year 10 Maths" (`y10`: 18 review units (Unit 1-9, 11, 12 and 14-20) and 4 Extension units (Unit 8 Ext, Unit 13 Ext, Unit 17 Ext, Unit 20 Ext), 582 questions and 79 cards, from `content/y10.js`; more units follow).
- In Year 9, "Your study plan" gives each chapter rated Weak or Developing one "Practise in Years 7–8: Unit N Title"
  button per matching Stage 4 unit (`S4_LINK`); it switches to Years 7–8 and opens that unit.
  The home page has a picker, youngest first (Years 3–4, Years 5–6, Years 7–8, Year 9, Year 10; the Parent view uses the same
  order); the app remembers the course last used on this device, and opens Year 9 when there is none. Years 3–4 and
  Years 5–6 group their unit cards under "Year 3 topics", "Years 3–4 topics", "Year 4 topics" (and Year 5 / 6).
- Year 10 Summary cards (phase "y10-summary-cards"): 67 of the 79 cards have a diagram (54 cards), a step-by-step example (23) or one optional YouTube link (22, a plain link at the bottom of the card, never an embed). The data is
  `SUMMARY_JSONL` in `tests/sympy_y10_bank.py` (still written to `content/y10.js` only by `--write`). `python tests/check_videos.py` checks the video links (needs the internet; not in `run-all.py`).
- Year 9 Summary cards (phase "y9-summary-cards"): 45 of the 55 cards are improved and 3 are new (58): 19 cards have a new diagram (24 figures), 23 a step-by-step example and 18 one optional YouTube link. The approved text is `tests/y9-cards.jsonl`; new figure forms `cutsq`, `bear` and `hist` (docs/figures-2b.md p). `python tests/check_videos.py` now checks 40 videos (22 Year 10 and 18 Year 9). The full run was then 103 suites.
- Stage 4 Summary cards (phase "s4-summary-cards"): 52 of the 72 cards are improved and 3 are new (75): 38 cards have a diagram, 26 a step-by-step example and 18 one optional YouTube link. The approved text is `tests/s4-cards.jsonl`, read by `tests/sympy_s4_bank.py`; new figure forms `ftree`, `bar`, `sect` and a one-row `area` (docs/figures-2b.md q). `python tests/check_videos.py` now checks 58 videos (22 Year 10, 18 Year 9, 18 Stage 4). The full run is 106 suites.
- Stage 3 Summary cards (phase "s3-summary-cards"): 59 of the 89 cards are improved and 1 is new (90): 51 cards have a diagram and 20 a step-by-step example. The approved text is `tests/s3-cards.jsonl`, read by `tests/sympy_s3_bank.py`; new figure types `cmp`, `nest`, `tank` and `prism`.
- Stage 2 Summary cards (phase "s2-summary-cards"): 72 of the 87 cards are improved and 2 are new (89): 57 cards have a diagram and 17 a step-by-step example. The approved text is `tests/s2-cards.jsonl`, read by `tests/sympy_s2_bank.py`; new figure types `dots`, `tally`, `balance`, `compass` and `solids` (docs/figures-2b.md s). The full run is 112 suites.
- Year 10 ability test (PR 8a, phase "y10-ability"): 5 parts, the 18 main units, the "Not learnt yet" button, a plan with Year 9 and Extension buttons; its 162 questions are in `content/y10-ability.js`, loaded only when a part starts and written only by
  `python tests/sympy_y10_ability.py --write` (review list `docs/y10-ability-review.md`; rules in `docs/ability-test.md` "Year 10").
- Year 10 mock test (PR 8b, phase "y10-mock"): 3 fixed mock tests (A, B, C) x 2 papers of 15 typed questions, 30 minutes or untimed; its 90 questions are in `content/y10-mock.js`, loaded only when a paper is started, resumed or reviewed, and written only by
  `python tests/sympy_y10_mock.py --write` (review list `docs/y10-mock-review.md`; rules in `docs/mock-test-y10.md`). Results are saved in `mockTests` with a `paper` field.
- Year 10 content (`content/y10.js`) is written only by `python tests/sympy_y10_bank.py --write`; the review list is
  `docs/y10-questions-review.md`. A unit with `ext: true` is an Extension unit, hidden unless the course's Extension switch
  (Me page, per course, off by default) is on; Year 10 has four (id 108, "Extension: Congruence and similarity proofs", "Unit 8 Ext", 17 multiple-choice questions; id 113 "Circle geometry", 117 "Polynomial division and theorems" and 120 "Inverse and composite functions", PR 7b). A compound inequality answer (`x≤−4 or x≥5`, `−7<x<4`) is
  also marked right as the same set of numbers in another form (docs/marking-ineq.md).
- Stage 4 content (`content/s4.js`) is written only by `python tests/sympy_s4_bank.py --write`, which computes every
  answer with sympy; the review list is `docs/s4-questions-review.md` (its "Phase 2c changes" section lists every
  question that got a Phase 2b figure or a new answer type, and every ID change).
- A Stage 2 course, "Years 3–4 Review" (`s2`, `content/s2.js`): all 23 units (506 questions, every Level 3 question
  multiple choice), from place value to chance, with 107 figures (rulers, jugs, scale dials, clocks, cubes, nets,
  graphs and tables among them). It is offered in the picker as "Years 3–4" (Phase 3a-3), syncs and counts in the
  daily goal like Years 7–8, and has no maths keypad (`keypad: false`). A typed unit must be the right one
  (`strictUnits`: length and area, `docs/marking-3a2.md`; capacity, mass, volume and time, and clock times in words,
  `docs/marking-3a3.md`). Its content is written only by `python tests/sympy_s2_bank.py --write`; the review list is
  `docs/s2-questions-review.md` (with the "Figure gaps" lists of figures that do not exist yet).
- A Stage 3 course, "Years 5–6 Review" (`s3`, `content/s3.js`): 24 units (Phases 3b-1 to 3b-3, 528 questions, every
  Level 3 question multiple choice). It is offered in the picker as "Years 5–6" (Phase 3b-3), syncs and counts in the
  daily goal like Years 3–4, and has no maths keypad. A typed unit must be the right one (`strictUnits`; hectares, cubic
  metres, kilolitres and tonnes too, `strictMeasures`), a value is right only through a form of its own kind, "%" or
  not (`strictPercent`, `docs/marking-3b1.md`, `docs/marking-3b3.md`), and a question that asks for 24-hour or 12-hour
  time takes only that clock (`clock`). Its content is written only by `python tests/sympy_s3_bank.py --write`; the
  review list is `docs/s3-questions-review.md` (with "Figure gaps (3b-3)").

## Run locally

```sh
python -m http.server 8000
```

Then open http://localhost:8000. Sign-in only works on domains listed under Firebase Authentication →
Settings → Authorised domains (`localhost` is allowed by default).

## Tests

```sh
python -m pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/run-all.py          # full run against the local index.html
python tests/run-all.py --live   # full run against the live site
python tests/run-all.py --quiet  # print only failed suites (with their log path) and the final line
```

The Firestore rule tests need Java 21 or later (the Firebase CLI is installed locally in `tests/rules/` on the first run).
Use `--no-browser` to skip the Playwright suites. `tests/README.md` lists what each suite covers. The final line of
run-all gives the number of suites; `--live` adds one check (that the live page matches origin/main). `--quiet` works
with `--live` and `--no-browser`. Every run writes the full summary table to `tests/output/summary-local.md` or
`summary-live.md`, and the final line names that file.

## Repo structure

| Path | What it is |
|---|---|
| `index.html` | The whole app: HTML, CSS, JavaScript, the course list (`COURSES`) and all Year 9 chapter content in one file. |
| `content/` | Content of the other courses, one file each (`content/s4.js`: Stage 4, "Years 7–8 Review", generated by `tests/sympy_s4_bank.py`; `content/s2.js`: Stage 2, "Years 3–4 Review", generated by `tests/sympy_s2_bank.py`; `content/s3.js`: Stage 3, "Years 5–6 Review", generated by `tests/sympy_s3_bank.py`; `content/y10.js`: Year 10, "Year 10 Maths", generated by `tests/sympy_y10_bank.py`), loaded only when the course is chosen; and `content/oc.js`, the OC-style bank (not a course), generated by `tests/sympy_oc_bank.py` and loaded only by the OC mock test. |
| `CLAUDE.md` | Project rules: git workflow, documentation, content and testing rules, and which section of `docs/claude-rules.md` to read before a change. |
| `CHANGELOG.md` | What changed in each release, with test summaries. |
| `docs/` | Plans, review lists and decision records: `docs/marking-2a.md` (marking fixes, answer types and the Year 9 marking changes for review), `docs/figures-2b.md` (the data and graph figure types: data formats, drawing and accuracy rules), `docs/figures-2b2.md` (the geometry and number figure types), `docs/figures-2b4.md` (rulers, jugs, kitchen scale dials and dashed lines on a polygon), `docs/figures-2b5.md` (the timeline), `docs/figures-2b3.md` (grid maps, squares and side-by-side column graphs), `docs/new-questions-review.md` (the added questions), `docs/decisions-review-streak.md` (data fields and merge rules for disputes, scores, Review mistakes and the daily streak), `docs/decisions-review-chapters.md` (how the Ch 10 / Ch 20 review chapters are covered) `docs/diagram-audit.md` (which questions and Summary cards need diagrams, and the plan for a diagram engine) `docs/requirements-assessment.md` (the ability test, built in PR #17, and the exam, on hold), `docs/claude-rules.md` (the detailed rules for figures, marking, the assessment bank, Stage 2, Stage 3, the OC mock test and bank, and courses and the picker, moved from `CLAUDE.md`), `docs/courses-design.md` (the course layer: more than one course; design, decisions and as-built notes), `docs/mock-test-4a.md` (the OC mock test: blueprint, relax order, resume rules, data shape), `docs/oc-questions-review.md` (the OC-style bank used only by the mock test: rules, mix and every question with its why notes) and `docs/s4-questions-review.md` (the Stage 4 questions, the answer-form and figure inventory, and the list deferred to Phase 2). |
| `firestore.rules` | Firestore security rules (tracked so changes are reviewed in PRs; tested in the emulator by `tests/rules_emulator.py`). |
| `firestore.indexes.json` | Firestore single-field index exemptions for the progress maps (deployed by hand, like the rules). |
| `tests/` | Every test suite and `run-all.py`, the full test run (see `tests/README.md`). Output goes to the git-ignored `tests/output/`. |
| `.gitignore` | Ignores everything except the files above (the local folder also holds textbook PDFs). |

## How changes are made

Every change goes on its own branch and arrives through a pull request to `main`; GitHub Pages publishes
`main`. See `CLAUDE.md` for the full workflow and testing rules.
