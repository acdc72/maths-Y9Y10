# Tests

Every suite runs against `index.html`, the app itself, with no build step. The runner prints one summary table.

## Run everything

```sh
python tests/run-all.py               # local ../index.html; browser suites at http://localhost:8000
python tests/run-all.py --live        # https://acdc72.github.io/maths-Y9Y10/, and check it equals origin/main
python tests/run-all.py --no-browser  # skip the Playwright suites (fast, about 5 seconds)
```

- The runner starts and stops its own `python -m http.server 8000` for local browser tests. Port 8000 must be free.
- With `--live` it downloads the live page to `tests/output/live-index.html`, tests that copy, and first checks that the
  live page is byte-for-byte the same as `origin/main:index.html`.
- Logs go to `tests/output/logs/` and screenshots to `tests/output/screenshots/`. Both are git-ignored.
- The exit code is 0 only if every suite passes.

## Setup (once)

- **Node.js** 18 or later (`node --version`).
- For the Firestore rule tests: **Java 21** or later (the Firebase CLI is a local package in `tests/rules/`; the
  runner finds a JDK 21+ in `JAVA_HOME` or the usual install folders if the default `java` is older). The packages in
  `tests/rules/` are installed on the first run. The emulator uses the project ID `demo-maths-rules`, so it never
  touches the real Firebase project.
- **Python** 3.10 or later, then:

```sh
python -m pip install -r tests/requirements.txt
python -m playwright install chromium
```

## The suites

Each suite can also be run on its own from `tests/`, for example `node qa.test.js` or `python sympy_check.py`. The Node
suites take an optional path to an `index.html`; the browser suites take an optional URL and screenshot folder. Every
suite ends with a line `RESULT <passed>/<total>`.

| Suite | File | What it covers |
|---|---|---|
| Privacy scan | `privacy.py` | Every file git tracks or has staged: no private names, no email addresses (made-up ones at the reserved `example.com` are allowed), no Firebase keys or IDs outside `index.html`'s `firebaseConfig`. Names come from `tests/private-names.txt` (one per line). That file is **git-ignored on purpose**, so the names never enter this public repo; create it locally. |
| QA suite | `qa.test.js` | Equivalent forms that must be correct (factor and term order, solution sets, fractions, inequalities), the must-be-wrong list, one test per content fix, every stored answer and alternative accepted, and a **cross-check: no question accepts another question's answer (must be 0)**. |
| Round 2 | `round2.test.js` | Half-unit rounding tolerance, unordered "find the numbers" answers, proof questions, pool sizes (at least 8 A / 8 B / 5 C / 4 D), New Questions giving a fresh set. |
| Round 3 | `round3.test.js` | Rounding tolerance only when the question asks for it, every rounding keyword, the "ground" bug, "show that" questions as proof cards. |
| Toolbar | `toolbar.test.js` | Symbol toolbar inserts at the cursor or replaces a selection; `x^2`, `sqrt`, `pi`, `±`, `≥`, `×` and units are read correctly. |
| False positives | `false-positive.test.js` | Partial and near-miss answers stay wrong; the required right answers stay right. |
| Sign-in and sync | `signin-sync.test.js` | Signed-out saves to `localStorage`, merge on sign-in, signed-in saves to `users/{uid}`, sign-out fallback, nav widget. Uses a mocked Firebase; no network. |
| Features | `features.test.js` | Stable question IDs, Sydney dates, disputes (one per question per day, Copy all, Remove), score versions and reset, Review mistakes (mastery on 2 different days, order, filters), merge rules, whole-document cloud writes. |
| Daily goal and streak | `streak.test.js` | 3 days in a row = 3, a skipped day = 0, today unmet keeps the streak, 23:59 and 00:01 in summer and winter time, no double counting, goal setting, reset, merges. |
| Tab switch and rounding | `tab-rounding.test.js` | Switching Summary / Practice keeps the set, score, last answers and Today; re-checking adds nothing; New Questions resets the set only. A reply with more decimal places than the question asks for is wrong (`maxPlaces`: N d.p., nearest degree / metre / whole / cent / tenth); no stored answer breaks its own rule. Ch 19 median tip; Ch 10 review note between Ch 9 and Ch 11. |
| First-try goal | `first-try-goal.test.js` | Only first-try correct answers count toward Today (wrong then right adds 0 but counts in the set and stays in Review mistakes; empty input is not a try; proofs; Review sets; re-check, tab switch, reload). A goal change starts tomorrow: 21:00 example, latest change wins, 23:59 / 00:01 in summer and winter, merges with mock Firebase, old data unchanged. |
| Hint rule and nav | `hint-nav.test.js` | Show hint or All Hints before a correct answer: 0 toward Today, still in the set score, hint feedback; a hint after a correct answer changes nothing; new sets start without hints; proofs unaffected; Review sets; the updated note; nav logo markup and CSS. |
| Review questions | `review-questions.test.js` | 69 questions in the style of textbook Ch 10 / Ch 20 (`rv`): only in the chapters they review, 3+ per chapter with a C or D problem, right answers pass and wrong ones fail, they turn up in Practice sets, card labels, they count toward Today, the two home notes, still 18 chapter pages. |
| Wording fixes and step-0 tables | `wording-step0.test.js` | The 7 text-only rewordings from `docs/diagram-audit.md` 4.3: new text in place, old text kept only as `idq`, **IDs unchanged**, answers unchanged, numbers kept, right replies pass and wrong ones fail, every point a model proof uses is named in its question. Step 0: `19-0kbir1d` and `19-1g6lstg` have `fig` tables whose data give the stored answers (median 17.5, mean 1.9); `renderFig` output (caption, `scope` headers, key, escaping, nothing for unknown types); tables sit under the question text; the Ch 19 “Data displays” card shows its stem-and-leaf table (9 values, median 32). |
| sympy | `sympy_check.py` | Recomputes every computable answer from the question's givens. Original questions use `sympy_original.py`; questions added later use the bank in `sympy_new_bank.py`, which must match `index.html` exactly. Answers that cannot be computed (RHS, SAS, proofs) are listed as manual. `dump-chapters.js` extracts the question pools for it. |
| Browser audit | `browser_audit.py` | Playwright on iPhone, iPad and laptop, light and dark: every chapter's Summary and Practice, no console errors, no sideways scroll, toolbar buttons at least 36px, New Questions mix, Enter, hints, All Hints, Mark Done, reload. |
| Proof cards | `proof_card.py` | Show model proof, then **I got it** / **Not yet** (counts, can change, button sizes). |
| Tab switch in the browser | `tab_switch_ui.py` | Typed answers, ticks, score and Today survive Summary → Practice; New Questions; "56.3" wrong for the nearest degree; the Ch 10 review note and Ch 19 tip; 3 devices in light and dark. |
| First-try in the browser | `first_try_ui.py` | The first-try feedback line, the note under the Today bar and in the Me panel, and "New goal 5 starts tomorrow (today's goal stays 10).", on 3 devices in light and dark. |
| Review questions in the browser | `review_questions_ui.py` | The Ch 10 and Ch 20 home notes (place, full width), the “Ch 10 review” / “Ch 20 review” card labels (fit in the card), answering right and wrong, the review proof card; 320 and 390px phones, iPad and laptop, light and dark. |
| Diagrams step 1 | `diagrams-step1.test.js` | The 28 right-triangle questions (2 REQUIRED, 26 HELPFUL) and 5 card figures: every label is in the question or card text and every SVG text is a label; the answer never appears in a figure or its alt text; alt text (`role="img"`, `aria-label` = `<title>`) names every label; drawn to scale from the given numbers or marked “Not to scale” (checked against an independent calculation); stored answers pass and wrong ones fail; figures sit under the question text; the Show diagrams setting (default on, saved, hides HELPFUL only); the `?gallery` page, with answers on `localhost`/`127.0.0.1` and none on any other host; the Check button fix. |
| Diagrams step 2 | `diagrams-step2.test.js` | The 51 step-2 questions (7 REQUIRED, 44 HELPFUL: quadrilateral 27, triangle pair 14, nested 4, general triangle 5, angle figure 1) and the Ch 7 C1/C2, Ch 9 C1/C2 and Ch 13 C2 card figures (the Ch 7 C1 pairs full size): every label, shown point name and caption is in the question or card text, and every SVG text is a label; the answer never appears in a figure or its alt text; alt text names every label; every line and shape is inside the viewBox; every labelled, ticked or arrowed side is a drawn line; drawn to scale (labelled lengths within 1.5%, angles within 1°, each label's value equals its printed number) or “Not to scale” for a reason; the drawing matches the layout; proof and property figures do not mark what is to be proved (no right-angle mark at the rhombus's M, no equal marks on rectangle diagonals, …); the 7 rewordings keep their IDs and numbers; “in the diagram” only with REQUIRED figures; answers pass and wrong ones fail. Fails against main and against deliberately broken copies. |
| Diagrams step 2 in the browser | `diagrams_step2_ui.py` | Every step-2 figure in Ch 2, 7, 9, 13, 16 and 17 Practice, the five cards and the gallery: visible, inside the card, labels inside the drawing, label text at least 14px, contrast at least 4.5:1, alt text, no sideways scroll, Check buttons fit; a proof card with its figure; Show diagrams off keeps only REQUIRED figures (3 Ch 7 proofs, 4 Ch 9 nested triangles, 4 Ch 7 C1 pairs); the Ch 7 C1 pairs sit one per row on phones and two per row on iPad and laptop. 320 and 390px phones, iPad, laptop, light and dark. |
| Parent link and Parent view | `parent.test.js` | Mock Firebase with Firestore's `merge` / `mergeFields`. Link (trimmed, lower-case, refuses invalid, own, duplicate and third emails), unlink, display name stored at sign-in, sign-in merge and progress saves keep `parentEmails`. Parent: one query by own lower-case email, a prompt per new student (name only), Yes / No saved in the parent's own document, choices kept at the next sign-in, Hide and Show (undo) in the Me panel, Parent view numbers from a made-up data set (chapters done, today vs goal, current and best streak, last active, 30 days, scores, mistakes per chapter and top 10, disputes), never writes to a student, no Parent view for an unverified email or a refused query. |
| Firestore rules (emulator) | `rules_emulator.py` + `rules/rules.test.js` | `firestore.rules` in the Firebase emulator: owner read/write; linked parent read and query; parent write, set, update and delete denied; unlinked, unverified, no-email and signed-out users denied; no listing of users (plain, with a limit, by another email, `array-contains-any`, other fields); sign-in emails with capitals; other collections denied. Fails on the old rules and on a too-wide rule. |
| Parent view security (HTML payload) | `parent_xss.test.js` | A made-up student document with an HTML payload in every field (`displayName`, history keys and values, `goalByDay`, `dailyGoal`, `goalFrom`, scores, progress, mistakes, mastered, disputes, `parentEmails`). The prompt, every Parent view section, Refresh and the Me panel contain no unescaped element; every count, goal and score is a finite non-negative number; dates are `YYYY-MM-DD`. Takes an `index.html` path, so it can be run on an older commit. |
| Parent view security in the browser | `parent_xss_ui.py` | The same payload in a real browser (fake Firebase): after the prompt, the Parent view, the open history table, Refresh, the Me panel and Home, no element was added, no script ran and no dialog opened. 320 px phone and laptop, light and dark. |
| Parent view in the browser | `parent_view_ui.py` | Fake Firebase served in place of the Google scripts. Student: home as before, link two parents, email box hidden at 2, Remove, own email refused. Parent: the prompt for each new student, Yes and No, only the accepted student shown, Hide / Show in the Me panel, nav button on one line, summary numbers, 30-day chart and table, chapters with old score greyed, mistakes, disputes and Copy all, placeholders, student chooser, no write to any student, no sideways scroll. 320 and 390px phones, iPad, laptop, light and dark. |
| Figure labels in the browser | `figure_labels_ui.py` | Every SVG figure in the app (`?gallery`: step 1 and step 2, questions and cards). From the browser's font metrics: no two labels closer than 2 units, and no line, arc, arrow, tick or outline closer to a label than its 2-unit halo plus half the line's width. Every failing figure is listed. `7-078n7h1`: “13 cm” beside a side's midpoint, far from the dimension lines. At 320 and 390px, in the real cards: ticks at least 10px long and 4px apart, arcs at least 13px in radius and 4px apart, marked sides at least 50px, no sideways scroll. Ownership: every side label's centre (or pointer start) nearer its own segment than any other segment, every angle label nearer its own vertex than any other vertex, point names of the two triangles of a pair at least one character width apart. Fails on the PR as first opened (18 figures, the rhombus label, and the marks on the Ch 7 C1 cards) and, for ownership, on the PR as last reviewed (22 figures). |
| Diagrams step 1 in the browser | `diagrams_step1_ui.py` | Every Ch 2 and Ch 13 figure in Practice, the two Summary cards and the gallery: visible, inside the card, every label inside the drawing, label text at least 14px, contrast at least 4.5:1, alt text, no sideways scroll, the Check button inside every card; Show diagrams off/on (REQUIRED still shown, survives a reload); `?gallery` shows all 36 figures even with diagrams off, with answers only on `localhost`/`127.0.0.1` (a local run also opens the gallery under a made-up host name and checks no answer shows; with `--live` it checks the live gallery shows none). 320 and 390px phones, iPad and laptop, light and dark. Gallery screenshots go to `tests/output/screenshots/`. |
| Step-0 tables in the browser | `step0_ui.py` | The stem-and-leaf and frequency tables in Ch 19 Practice and the “Data displays” Summary card: visible, inside the card (no overflow), data cells at least 14px, text contrast at least 4.5:1, answering right and wrong, the reworded rhombus proof card; 320 and 390px phones, iPad and laptop, light and dark. |
| Hint and nav in the browser | `hint_nav_ui.py` | The nav fits on one line (no wrapped text, one row, no sideways scroll) at 320 / 360 / 375 / 390px, iPad and laptop, light and dark, signed in and out, in the home, chapter and Me views; the hint feedback line and updated note. |
| Features in the browser | `feature_ui.py` | Disputes, the Me panel, Copy all, reset with `RESET`, Review mistakes, the daily goal and streak, the Home button and nav width, on 3 devices in light and dark. |

## Adding tests

Every new feature adds its tests here and a line to `SUITES` in `run-all.py` (see `CLAUDE.md`). A new suite must end
with `RESULT <passed>/<total>` and exit non-zero on failure.

To add new questions, add them to `sympy_new_bank.py` with a sympy value. `python sympy_new_bank.py <out.js> <review.md>`
regenerates the `EXTRA_QUESTIONS` block for `index.html` and the review list in `docs/`.
