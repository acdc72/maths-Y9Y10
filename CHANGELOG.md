# Changelog

Newest first. Dates are Australia/Sydney. Early releases were committed directly to `main`,
before the branch workflow in `CLAUDE.md` was adopted.

## 2026-12-27 — Help page for parents (phase "help-page") — branch `feature/help-page` — released 2026-12-27 (PR #64)

- **The parent guide is inside the app, in English and Traditional Chinese** (text, link place and design owner-approved 2026-12-27). The home page of every course has one link, "❓ Help for parents · 家長指南", under the Today box; no other screen has it. An address ending in `#help` (English) or `#help-zh` (Chinese) opens the page directly. It has no name, email address or phone number.
- No question, answer, ID, `content/` file, marking code, Me page, Firestore rules or saved-data change. `index.html` sha256 starts `3ed8007e02`.
- **Tests:** new `tests/help.test.js` and `tests/help_ui.py` (both in `run-all.py`). `tests/y9_pixels_ui.py` takes the new link off the branch page before its screenshots while main has no such link, and checks separately that it is there once.
- **Docs:** README.md, tests/README.md, CLAUDE.md and docs/claude-rules.md (Help page).
- **Test results:** `help.test.js` 12/12, `help_ui.py` 13/13, `y9_pixels_ui.py` 41/41 on the branch; 12/12, 13/13, 33/33 as if merged. Full local run 113/114: one `y9_pixels_ui.py` check failed on a single pixel. Run again alone, the suite passed 41/41 twice, then 39/41 once. In the 3 failures looked at, one pixel's green value was off by exactly 32, twice in the screenshot of main's own page, so it is not from this change. No check was changed for it.

## 2026-12-27 — Thousands space in the jug and dial figures (phase "thousands-space") — branch `feature/thousands-space` — released 2026-12-27 (PR #63)

- **The measuring jug (mL) and the kitchen scale dial write "1 000", as the questions and cards do** (owner-approved 2026-12-27): 11 figures (6 jugs, 5 dials) in Stage 2, Stage 3 and the OC mock test, 2 of them on Summary cards. The numbers from 1 000 up, and the alt text, have the narrow no-break space U+202F. A jug in litres and a dial in kg do not change. No question, answer, ID, `content/` file, marking code, keypad or Firestore change.
- **Dial rule for bad data:** a number must now be 4 units past the pointer's reach (was 6), because "1 500" is a little wider than "1500" and with 6 the 2 000 g dials were not drawn. 5-digit numbers are still rejected.
- **`index.html`** (8 edits), sha256 starts `5613cb6496`.
- **Tests:** `figures-2b4.test.js` expects the space, with 2 more edge cases and 1 more deliberate fault. The "same as main" checks (`figures-2b4`, `figures-2b5`, `y10-circlefigs`, `y10-funcfigs`, `y10-statfigs`) leave out the space, the places of the scale numbers and the viewBox for mL jugs and dials from 1 000 up only. `s2-bank`, `s3-bank`, `sympy_s2_bank` and `sympy_s3_bank` read the alt text without the space when they look for the answer in it. Full local run 112/112; the 9 changed test files also pass as if merged.
- **Docs:** docs/figures-2b4.md (b, c), docs/claude-rules.md (Figures).
- **After the merge:** live run 113/113.

## 2026-12-27 — Stage 2 Summary cards (phase "s2-summary-cards") — branch `feature/s2-summary-cards` — released 2026-12-27 (PR #62)

- **72 of the 87 Stage 2 (Years 3–4) Summary cards are improved and 2 are new (89 cards).** 57 cards have a diagram (72 figures) and 17 a step-by-step example. No videos. Units 11 and 17 have 5 cards now. All 506 question IDs, every question and every existing figure are unchanged.
- **Content** (owner-approved 2026-12-27): `tests/s2-cards.jsonl` (74 lines, check value `0928e5950c`). `tests/sympy_s2_bank.py` now reads it, so `--write` puts it into `content/s2.js` (version `76eb4ec5d9`).
- **Drawing code (`index.html`, 5 edits):** new figure types `dots`, `tally`, `balance`, `compass` and `solids`; new options `r` and `cell` of `fraction`. `index.html` sha256 starts `512c24f250`.
- **Tests:** new `tests/s2-cards.test.js` (43/43), `tests/sympy_s2_cards.py` (83/83) and `tests/s2_cards_ui.py` (16/16); `run-all.py` has the 3 suites. Full local run 112/112; the 13 new or changed suites also pass as if merged. Some older checks changed with the content (listed in the PR).
- **Docs:** docs/claude-rules.md (Figures), docs/figures-2b.md (s), docs/courses-design.md 6.15, docs/s2-questions-review.md, README.md, tests/README.md.
- **After the merge:** live run 113/113.

## 2026-12-26 — Stage 3 Summary cards (phase "s3-summary-cards") — branch `feature/s3-summary-cards` — released 2026-12-26 (PR #61)

- **59 of the 89 Stage 3 (Years 5–6) Summary cards are improved and 1 is new (90 cards).** 51 cards have a diagram (63 figures) and 20 a step-by-step example. No videos. Unit 24 has 5 cards now. All 528 question IDs, every question and every existing figure are unchanged.
- **Content** (owner-approved 2026-12-26): `tests/s3-cards.jsonl` (60 lines, check value `aca7e379c9`). `tests/sympy_s3_bank.py` now reads it, so `--write` puts it into `content/s3.js` (version `d30ccb5b36`).
- **Drawing code (`index.html`, 10 edits):** new figure types `cmp` (two comparison bars), `nest` (a rectangle inside a rectangle), `tank` (water before and after) and `prism` (a regular prism or a triangular pyramid); new options `gap`, `labs`, `bare` (number line), `len` (angles), `max` (polygon), `cell` (squares), `bw` (fraction bars).
- **Tests:** new `tests/s3-cards.test.js` (43/43), `tests/sympy_s3_cards.py` (69/69) and `tests/s3_cards_ui.py` (16/16). Some older checks changed with the content (listed in the PR).
- **Fixed after the review:** the tank figure is narrower (at most 312 units, as the others); the heights in "Area of a parallelogram" (4 cm) and "Area of a triangle" (7 cm) are to scale; the example of "Volume of a rectangular prism" is 7 cm × 4 cm × 3 cm (6 × 4 × 3 is the box of a practice question).
- **Docs:** docs/claude-rules.md (Figures), docs/figures-2b.md (r), docs/courses-design.md 6.14, docs/s3-questions-review.md, README.md, tests/README.md.

## 2026-12-26 — Stage 4 Summary cards (phase "s4-summary-cards") — branch `feature/s4-summary-cards` — released 2026-12-26 (PR #60)

- **52 of the 72 Stage 4 (Years 7–8) Summary cards are improved and 3 are new (75 cards).** 38 cards have a diagram (45 figures), 26 a step-by-step example and 18 one optional YouTube link (a plain link, never an embed; one in each unit). The other 20 cards are unchanged. The new cards are the last cards of units 14, 16 and 18, so a unit now has 3 to 5 cards.
- **Content** (owner-approved 2026-12-26): `tests/s4-cards.jsonl` (55 lines, check value `f109409fec`). `tests/sympy_s4_bank.py` now reads it, so `--write` puts it into `content/s4.js` (sha256 starts `5c09a7ad7d`, 396 questions; `index.html` starts `58b1e70906`). All 396 Stage 4 question IDs, every question and every figure already drawn are unchanged. No marking code, keypad, Firestore rule, index, Stage 2, Stage 3, OC, Year 9 or Year 10 content changed.
- **Owner's review of PR #60:** four short examples have new numbers, because the old ones were practice questions.
- **Drawing code (`index.html`, 4 edits):** new figure forms `ftree` (factor tree), `bar` (an amount in equal parts), `sect` (a sector) and an `area` of one row, `c(a + b)`. Bad data draws nothing.
- **Tests:** new `tests/s4-cards.test.js`, `tests/sympy_s4_cards.py` (every worked and step example recomputed, 9 deliberate faults) and `tests/s4_cards_ui.py` (320, 390, 820 and 1366 px, light and dark, diagrams on and off); `run-all.py` has the 3 suites (106). Changed checks in existing tests, none deleted: a unit has 3 to 5 cards (s4-bank, sympy_s4_bank); "s4 is identical to main" now leaves out its Summary cards (mock-4a, oc-bank, sympy_s3_bank); table-render lists the compact Stage 4 tables exactly; y10-cards "no video links" is now Stages 2, 3 and OC; y10-circlefigs, funcfigs and statfigs compare the Year 9 card figures with main again. `python tests/check_videos.py`: 58/58. Results of this branch: see the PR.
- **Known limits:** only the title, channel and length of the videos can be checked by script; the owner chose them. A table drawn by `freqtable` or `stemleaf` ignores `need`, so the "Tables of values" table stays visible with diagrams off (its graph hides).
- **Docs:** docs/claude-rules.md (Figures, Marking), docs/figures-2b.md (q), docs/courses-design.md 6.13, docs/s4-questions-review.md, README.md, tests/README.md.

## 2026-12-25 — Year 9 Summary cards (phase "y9-summary-cards") — branch `feature/y9-summary-cards` — released 2026-12-25 (PR #59)

- **45 of the 55 Year 9 Summary cards are improved and 3 are new (58 cards).** 19 cards get a new diagram (24 figures), 23 a step-by-step example and 18 one optional YouTube link (a plain link at the bottom of the card, never an embed; one in each chapter; Eddie Woo or Khan Academy, 10 minutes or less). The other 10 cards are unchanged. New cards: "Rationalise the denominator" (Ch 2), "Exact values" and "Elevation, depression and bearings" (Ch 13). The 12 cards of PR #47 are improved too; the current text is in `tests/y9-cards.jsonl`.
- **Content** (owner-approved 2026-12-25): `tests/y9-cards.jsonl` (48 lines, check value `ef302c5bf0`), put into `index.html` by a one-time script (check value of the 58 cards `980e746e87`; `index.html` sha256 starts `d9e4176567`). No question, ID, formula, marking code, keypad, ability test question or `content/*.js` changed; all 758 Year 9 question IDs and every existing figure are unchanged.
- **Drawing code (`index.html`, 3 edits):** new figure forms `cutsq` (difference of two squares), `bear` (a bearing) and `hist` (a histogram with equal groups), and `area` with `c`, `d` and `r2` (a rectangle with different sides). Bad data draws nothing.
- **Tests:** new `tests/y9-cards.test.js` (57/57, 24 figures read back from the SVG, 22 deliberate faults), `tests/sympy_y9_cards.py` (every worked and step example recomputed, 11 deliberate faults) and `tests/y9_cards_ui.py` (320, 390, 820 and 1366 px, light and dark, diagrams on and off); `run-all.py` has the 3 suites. 49 checks of existing tests changed (counts of Year 9 card figures, step lines, the "same as main" lists of y10-circlefigs, y10-funcfigs and y10-statfigs, y9-additions); no check was deleted. `python tests/check_videos.py`: 40/40. Results of this branch: see the PR.
- **Owner decision (review of PR #59):** the step example of "Non-monic trinomials" is now 6x² + 13x − 15, because the first one (6x² + 7x − 20) gave the answer of an ability test question.
- **Known limit:** only the title, channel and length of the videos can be checked by script; the owner chose them.
- **Docs:** docs/claude-rules.md (Figures), docs/figures-2b.md (p), docs/courses-design.md 6.12, docs/new-questions-review.md, README.md, tests/README.md.

## 2026-12-25 — Year 10 mock test (PR 8b, phase "y10-mock") — branch `feature/y10-mock` — released 2026-12-25 (PR #58)

- **Year 10 now has a mock test** (owner-approved format and questions, 2026-12-25): 3 fixed mock tests (A, B, C), each with 2 papers of 15 typed questions and 30 minutes (or untimed), 3 A, 5 B, 4 C and 3 D in each paper; 90 new questions in
  `content/y10-mock.js` (version `5430ce5cec`), written only by `tests/sympy_y10_mock.py --write` (with `docs/y10-mock-review.md`). Paper 1 uses units 2, 3, 4, 5, 7, 9, 11, 14, 17, 20; Paper 2 units 1, 6, 8, 12, 15, 16, 18, 19; never an Extension unit; one figure (A2 question 5).
- No hints and no marking until submit; submit asks first; a wall-clock timer with a 5-minute warning and an automatic submit (also on return if the page was closed); the paper in progress is on the device only and resumes after a reload. The result shows the score out of 15,
  right answers by unit and by level, a "Study unit" button for each unit with a mistake, and the working of the wrong and blank questions. Results do not go into Today, the goal, Review mistakes, scores or Mark Done.
- **Data:** results are saved in `mockTests` with a `paper` field; `cleanMockOne` chooses the shape from that field, not from the open course. `ocTests()` and `ymTests()` keep the OC mock test (s3) and the Year 10 one apart. The OC mock test screens are unchanged (a test compares them with main).
  No change to marking, keypad, figure engine, ability tests, MOCK_BLUEPRINT, content/y10.js, y10-ability.js, s2, s3, s4, oc, Firestore rules or indexes; nothing deployed.
- **App code (`index.html`, the 20 edits of the prompt, used as given):** `ymXxx` functions and `YM_*` constants; hooks in `cleanMockOne`, `mkHere`, `mkOnReturn`, `mkBusy`, `mkBusyMsg`, `mkBlock`, `mkRecent`, `mkResult`, `mkHomeHtml`, `mkParentHtml`, the Parent view, `abIntro` (blocked during a paper) and the sign-in hook.
- **Tests:** new `tests/sympy_y10_mock.py` (17/17), `tests/y10-mock.test.js` (155/155, 18 deliberate faults), `tests/y10_mock_ui.py` (184/184); changed checks: `mock-4a.test.js` (registry: y10 has mock 'y10'), `oc-bank.test.js` (the 11 hook lines of PR 8b are listed, old and new, and not counted; any other change in the OC section still fails),
  `y10-bank.test.js` and `y10_ui.py` (Year 10 now has the mock card with 6 paper buttons; both accept the page before this PR), `parent_xss.test.js` (a payload in every field of a Year 10 mock test), `run-all.py` (3 suites added). Baseline: main `--live` 98/98 before this PR. Results of this branch: see the PR.
- **Known limits:** the 30 minutes are an estimate; only the final answer is marked and a mark cannot be disputed in the mock test; the second time a paper is done the score tells less; a device with an old version of the page open does not know Year 10 mock tests and can remove their results when it syncs, so reload the app on every device after the release.
- **Docs:** docs/mock-test-y10.md, docs/y10-mock-review.md, docs/courses-design.md 6.11, docs/claude-rules.md (Assessment bank), docs/requirements-assessment.md, README.md, tests/README.md.

## 2026-12-25 — Year 10 ability test and study plan (PR 8a, phase "y10-ability") — branch `feature/y10-ability` — released 2026-12-25 (PR #57)

- **Year 10 now has an ability test and a study plan** (owner-approved format and questions, 2026-12-25), with the engine of the Year 9 ability test: 5 parts of 15 minutes (units 1-4; 5, 7, 11, 17; 6, 8, 12, 19; 9, 14, 20; 15, 16, 18),
  2 questions per unit, only the 18 main units (never an Extension unit), its own dependency map (13 pairs) and its own bank: **162 new questions, 9 per unit (3 A, 3 B, 2 C, 1 D), 6 figures**, in `content/y10-ability.js` (version `9f3e5ac147`),
  written only by `tests/sympy_y10_ability.py --write` (with `docs/y10-ability-review.md`). The bank is loaded only when a part starts (not on the home page or the intro); if it cannot load, a message shows and nothing starts.
- **New button "Not learnt yet"** (Year 10 only, first question of a unit only): the unit is rated "Not learnt yet" and gets no second question; the question total goes down by 1 (8, 7, 6); it is not counted as "not answered". In the plan the action is
  "Learn from the start", after Weak, Developing and Not finished and before Secure; the unit holds back the units that depend on it. Plan buttons: a Weak or Developing unit links to its Year 9 chapters ("Practise in Year 9: …", `Y10_Y9`);
  with the Extension switch on, a Strong unit links to its Extension unit ("Ready for Extension: …", `Y10_EXT`). Extension units are never tested and are not in the Parent view's table. The word "unit" replaces "chapter" in Year 10 screens.
- **Whose test is it?** `cleanAbility` finds the course of a saved test from its question IDs (`abKind`), not from the open course, because sync cleans and merges every course's data while another course is open. A Year 9 test in the Year 10
  document is never shown as a Year 10 test, and the other way round; both are kept. "Not learnt yet" is dropped from a Year 9 test and from a result with a second question.
- **App code (`index.html`, the 47 edits of the prompt, used as given):** `AB_SET`/`abC()` (settings per course), `AB10_*`, `Y10_Y9`, `Y10_EXT`, `AB10_BANK`/`registerAbilityBank`/`loadAbilityBank`, `abNotLearnt`, `ab10Html`, `abPractiseY9`; `ability: true` on the y10 course.
  The Year 9 ability test screens are byte-identical to main (a test compares 8 of them). No change to marking, keypad, figure engine, Extension switch, ASSESSMENT, content/y10.js, s2, s3, s4, oc, Firestore rules or indexes; nothing deployed.
- **Tests:** new `tests/sympy_y10_ability.py` (16/16: every answer recomputed with sympy, alts, ok and no forms, counts, concepts are card titles, figures, version, 15 deliberate faults); new `tests/y10-ability.test.js` (149/149: structure, loading, the 4 paths, Not learnt yet,
  time-out, 200 random plans, buttons, data safety with y9, s2, s3, s4 and y10 open and signed in, cleaning, no answers shown, marking, near-duplicates, Year 9 screens same as main, 14 deliberate faults); new `tests/y10_ability_ui.py` (256/256: 320, 390, iPad, laptop,
  light and dark, fake clock); changed checks: `y10-bank.test.js` and `y10_ui.py` (Year 10 now has the ability card with 5 parts, still no mock test card; both accept the page before this PR), `parent_xss.test.js` (a payload in every field of `abilityTests` of the y10 course document), `run-all.py` (3 suites added).
- **Owner decisions (2026-12-25):** (1) 5 parts of 15 minutes; (2) "Not learnt yet"; (3) Extension units are not tested, only "Ready for Extension" in the plan; (4) weak units link to Year 9 chapters; (5) the ability test and the mock test are two PRs (the mock test, PR 8b, is not in this PR).
- **Known limits:** the 15 minutes are an estimate; only the final answer is marked; a device that still has an old version of the page open does not know Year 10 tests and can remove their results when it syncs, so reload the app on every device after the release. The "Not learnt yet" button is 32 px tall, like Skip and Leave.
- **Docs:** docs/ability-test.md ("Year 10"), docs/courses-design.md 6.10, docs/claude-rules.md (Assessment bank), docs/requirements-assessment.md, docs/y10-ability-review.md, README.md, tests/README.md.

## 2026-12-25 — Year 10 Summary cards: diagrams, step-by-step examples and videos (phase "y10-summary-cards") — branch `feature/y10-summary-cards` — released 2026-12-25 (PR #56)

- **67 of the 79 Year 10 Summary cards improved (owner-approved 2026-12-24); the other 12 are unchanged:** 54 cards get a diagram (57 figures), 23 get a step-by-step example (a numbered box, 3 to 6 steps, each with words and maths) and
  22 get one optional YouTube link (one in each of 22 units; Eddie Woo or Khan Academy, 10 minutes or less; a plain link at the bottom, no embed, with title, channel and length). 7 short examples were rewritten (pyramids and cones, similar
  triangles, equation of a circle, conditional probability, scatter plots, sketching polynomials, intersecting chords and secants); the others only have new lines or line breaks. All 582 questions and their IDs are unchanged.
  The data is `SUMMARY_JSONL` in `tests/sympy_y10_bank.py` (one line per changed card, found by unit and title; `CARDS_JSONL` keeps the text of the first version); `content/y10.js` is written only by `--write`. Y10 content version `78538c15eb`.
- **App code (`index.html`, the 8 edits of the prompt):** two new figure forms (`t: "area"`, an area model of (a + b)², and `t: "quart"`, quartiles of an odd number of values); `ray` on `numberline`, shade `"A"` on `venn`, `hl` and `at` on `trig`,
  `k` on `fn: "poly"` curves, `tall` on `rtri`; the card classes `figrow`, `figcap`, `stepbox`, `steph`, `steps`, `sm` and `vid`. With "Show diagrams" off the diagram and its caption are hidden, and the step boxes and video links stay.
  Every existing figure is drawn byte for byte as on main (checked on 590 figures, with the same alt text).
- **Two faults found in the given code and fixed (not in the prompt):** (1) `triSolve` could not draw two sides and the angle between them to scale (the cosine rule figure, 4, 6 and 60°, came out as a default shape with a 47° angle): one line added
  for "two sides and the angle between them"; no existing figure changes. (2) A bad `hl` (not a number) or `at` (not a list) on `trig` gave NaN or an error: both are now ignored (the figure without the dashed line).
- **Tests:** new `tests/y10-cards.test.js` (58 checks, 28 deliberate faults: counts, places, the 57 figures read back from the SVG and compared with the examples, 23 step boxes, 22 videos, bad input);
  new `tests/check_videos.py` (needs the internet, so NOT in run-all: 22/22 on 2026-12-25); `sympy_y10_bank.py` (7 changed example checks, 44 new card checks, 10 more deliberate faults);
  `y10-bank.test.js` (card fields with optional `figs`; the card parts in their places; "the 79 cards are the approved ones": the 12 unchanged cards equal `CARDS_JSONL`, the 67 others equal `SUMMARY_JSONL`);
  `y10-circlefigs`, `y10-funcfigs` and `y10-statfigs` ("same as main": the 14 circle figures are compared again; exactly 10 card figures, 9 in `y10-statfigs`, are skipped by their new data fields, because main cannot draw them yet);
  `y10_ui.py` (all 22 units, every card open, diagrams on and off, all sizes, light and dark); `run-all.py` (the new suite). Test results: full local run 94/94 suites on the branch (head 7e3be47); as if merged, all new and changed suites pass; check_videos.py 22/22.
- **Known limit:** only the title, channel and length of a video can be checked by script; the owner chose the videos.
- **Docs:** README.md, tests/README.md, docs/claude-rules.md (Figures, Marking), docs/figures-2b.md o, docs/courses-design.md 6.9, docs/y10-questions-review.md.

## 2026-12-24 — Year 10 Extension units 113, 117 and 120 and circle geometry figures (PR 7b of 8, completes PR 7) — branch `feature/y10-extensions` — released 2026-12-24 (PR #55)

- **Three Extension units added to Year 10 (`content/y10.js`, only through `tests/sympy_y10_bank.py --write`):** id 113 "Extension: Circle geometry" ("Unit 13 Ext"), id 117 "Extension: Polynomial division and theorems" ("Unit 17 Ext") and
  id 120 "Extension: Inverse and composite functions" ("Unit 20 Ext"), each 17 questions (A5 B5 C4 D3) and 3 cards: 51 questions and 9 cards, owner-approved on 2026-12-24. Year 10 now has 22 units (18 review units and 4 Extension units
  108, 113, 117 and 120, last in that order), 582 questions and 79 cards; the older units are byte for byte unchanged. Y10 content version `1a6fda008d`. Every answer was computed with sympy (circle answers also measured on coordinates;
  inverses checked both ways; fully factorised answers; question 32 with three different polynomials). 6 multiple-choice questions (11 A, 12 D, 13 B, 20 D, 39 C, 47 B).
- **Figure engine (`index.html`: cgPts, cgOk, figCgeo, f2ok and FIG2B only):** `t: "cgeo"`, a circle of radius 1 with centre O, points on it by angle, points by rule (`tan`, `tl`, `meet`, `on`), lines, angle and length labels, right angles, hidden points.
  14 questions use it (unit 113: 1-10, 12, 14, 15 and 17). Every other figure (576) is drawn byte for byte as before. docs/figures-2b.md n.
- **Owner decisions:** (1) three separate Extension units, one for each chapter (13, 17, 20); (2) a circle geometry figure is added.
- **Known limits:** no written proofs; the proof steps are multiple choice (11, 12, 13).
- **Tests:** new `tests/y10-circlefigs.test.js` (34 checks, 6 deliberate faults); `y10-bank.test.js` (22 units, 582 IDs, 79 cards, 37 multiple-choice and 7 word questions, 545 typed; the 14 figures; faults for each new unit; one listed pair for the card
  "Composite functions", whose general `f(g(x))` is also in question 42), `y10-extension.test.js` (18 units off, 22 on; all 4 hidden when off; unit 120 opens), `y10-funcfigs.test.js` and `y10-statfigs.test.js` (the same-as-main check
  skips only the 14 cgeo figures), `y10-regions.test.js` (nothing skipped), `marking-ineq.test.js` (18 questions with a compound-inequality answer: the tags `<sup>` and `</sup>` are removed first; the earlier 19 counted `y=−2<sup>x</sup>−5`),
  `y10_ui.py` (NU + 4 cards, a page before this PR still passes), `sympy_y10_bank.py` (new kinds, 9 card checks, 14 figure checks, 14 more deliberate faults; `card_checks` and `same_value` are cached so the faults run in about 90 seconds) and
  `run-all.py` updated. Marking code, keypad, switch code, rules and indexes are unchanged. Test results: see the PR.
- **Docs:** README.md, tests/README.md, docs/claude-rules.md (Figures), docs/figures-2b.md n, docs/courses-design.md 6.8, docs/y10-questions-review.md.

## 2026-12-24 — Year 10 units 17, 19 and 20 (Polynomials, Trigonometric functions, Functions) and polynomial curves, sin and cos graphs and circle axes (PR 7a of 8) — branch `feature/y10-functions` — released 2026-12-24 (PR #54)

- **Three units added to Year 10 (`content/y10.js`, only through `tests/sympy_y10_bank.py --write`):** id 17 "Polynomials", id 19 "Trigonometric functions" and id 20 "Functions", each 33 questions (A10 B10 C7 D6) and 4 cards: 99 questions and 12 cards,
  owner-approved on 2026-12-24. Year 10 now has 19 units (18 review units and the Extension unit 108), 531 questions and 70 cards; the older units are byte for byte unchanged. Home order with the Extension switch off: 1-9, 11, 12, 14-20.
  Every answer was computed with sympy from the data of the question or its figure (every whole degree from 0 to 360 tested for the trigonometric equations; sets compared on the real line; fully factorised answers); all 99 equal the draft's.
  Y10 content version `0eb14e02ae`.
- **Figure engine (`index.html`: gridDraw, gridAlt, figCircle, the new figTrig, f2ok and FIG2B only):** `curves: [{fn: "poly", a, z}]` on the grid figure, `t: "trig"` (sin and cos graphs, x from 0° to 360°) and `axes: 1` on the circle figure.
  7 questions use them (17, 22, 33, 42, 50, 57 and the existing parabola of 86). Every other figure (570) is drawn byte for byte as before, with the same alt text. docs/figures-2b.md k, l and m.
- **Owner decisions:** (1) PR 7 is split into 7a (this PR) and 7b (the Extension units 113, 117 and 120 and a circle geometry figure); (2) polynomial curves, sin and cos graphs and the unit circle are added to the figures; (3) Unit 19 uses degrees,
  with 4 questions in radians (51, 52, 59 and 66).
- **Known limits:** no drawing of graphs; trigonometric equations use x, because the marker does not read "θ=30° or θ=150°" as a set of solutions; ≠ is not on the keypad, so no question needs it.
- **Tests:** new `tests/y10-funcfigs.test.js` (29 checks, 6 deliberate faults); `y10-bank.test.js` (counts: 19 units, 531 questions, 70 cards, 7 word and 31 multiple-choice questions, 500 typed; the 7 figures; one fault for each new unit),
  `y10-extension.test.js` (18 units off, 19 on), `y10-regions.test.js` and `y10-statfigs.test.js` (the same-as-main check skips only the figures main cannot draw: 3 and 6), `marking-ineq.test.js` (19 questions with a compound-inequality answer, was 7),
  `y10_ui.py` (18 units, the new answers, the 7 figures), `sympy_y10_bank.py` (the new kinds, 12 card checks, 7 figure checks, 17 more deliberate faults) and `run-all.py` updated. Test results: see the PR.
- **Docs:** README.md, tests/README.md, docs/claude-rules.md (Figures), docs/figures-2b.md, docs/courses-design.md 6.7, docs/y10-questions-review.md.

## 2026-12-24 — Year 10 unit 18 (Statistics) and box plots and scatter plots (PR 6 of 8) — branch `feature/y10-statistics` — released 2026-12-24 (PR #53)

- **One unit added to Year 10 (`content/y10.js`, only through `tests/sympy_y10_bank.py --write`):** id 18 "Statistics", 33 questions (A10 B10 C7 D6) and 4 cards, owner-approved on 2026-12-23. Year 10 now has 16 units
  (15 review units and the Extension unit 108), 432 questions and 58 cards; the older units are byte for byte unchanged. Home order with the Extension switch off: 1-9, 11, 12, 14-16, 18. Every answer was computed with sympy from the
  data in the question or its figure (quartiles by the ICE-EM method, population standard deviation, the 1.5 × IQR rule, correlation for the multiple-choice question, a regression-free line through two points); all 33 equal the draft's. Y10 content version `0f36b97913`.
- **Figure engine (`index.html`: figLine, the new figBox, f2ok and FIG2B only):** `t: "box"` (1 to 3 box plots on one number axis, optional outlier dots and names) and `t: "scatter"` (the line figure's axes and grid with unjoined points
  and an optional straight line of best fit). 6 questions use them (4, 5, 13, 26 and 9, 23). Every other figure (558) is drawn byte for byte as before, with the same alt text. One fix to the supplied code: the box plot's grid lines now stop 4 units
  below the top of the plot so no mark is outside the viewBox. docs/figures-2b.md i and j.
- **Owner decisions:** (1) box plots and scatter plots are added to the data figures; (2) the 1.5 × IQR outlier rule is kept (questions 14, 15 and 31, tag Advanced); (3) the standard deviation is the population one, to 1 decimal place.
- **Known limits:** the student does not draw plots or lines of best fit; some calculators and spreadsheets use another quartile method and can give a different answer.
- **Tests:** new `tests/y10-statfigs.test.js` (37 checks, 6 deliberate faults); `y10-bank.test.js` (counts: 16 units, 432 questions, 58 cards, 6 word and 27 multiple-choice questions, 405 typed; new PR 6 figure and word checks and a unit 18 fault),
  `y10-extension.test.js` (15 units off, 16 on), `y10_ui.py`, `sympy_y10_bank.py` (the new kinds, 4 PR 6 card checks, 9 more deliberate faults) and `run-all.py` updated. Test results: see the PR.
- **Docs:** README.md, tests/README.md, docs/claude-rules.md (Figures), docs/figures-2b.md, docs/courses-design.md 6.6, docs/y10-questions-review.md.

## 2026-12-23 — Year 10 units 11, 15 and 16 (circles and hyperbolas, probability, proportion) and hyperbolas and shaded regions on the grid figure (PR 5 of 8) — branch `feature/y10-curves-chance` (released, PR #52)

- **Three units added to Year 10 (`content/y10.js`, only through `tests/sympy_y10_bank.py --write`):** id 11 "Circles, hyperbolas and simultaneous equations", id 15 "Probability" and id 16 "Direct and inverse proportion",
  each 33 questions (A10 B10 C7 D6) and 4 cards: 99 questions and 12 cards, owner-approved on 2026-12-23. Year 10 now has 15 units (14 review units and the Extension unit 108), 399 questions and 54 cards; the older units are unchanged.
  Home order with the Extension switch off: 1-9, 11, 12, 14-16. Every answer was computed with sympy from the numbers of the question (new kinds: a circle equation, a point, two points, an asymptote, `a = …, k = …`, a formula, inside / on / outside,
  multiple choice by testing points, regions or xy; probabilities by exact fractions); all 99 equal the draft's. Y10 content version `c8a619b7ac`.
- **Figure engine (`index.html`, gridDraw, gridAlt and the comment above `GRID_W` only):** the grid figure draws hyperbolas (`curves: [{fn: "hyp", a, h, k}]`, two branches, clipped, never labelled) and shaded regions (`shade: [{eq, side}]`). Four questions use them
  (9, 32, 20, 27) and the circle of 12 uses the existing circle. Every other figure (513 before this PR) is drawn byte for byte as before. docs/diagram-audit.md 5.16.
- **Owner decisions:** (1) hyperbolas and shaded regions are added to the grid figure; (2) no marking change: other orders of a circle equation or point pair are stored as alts.
- **Known limits:** no sketching of graphs; a circle equation in another form (for example all terms on one side) is marked wrong unless it is stored as an alt. Question 32's figure shows the dashed asymptote y = 1, which tells the student k (as approved).
- **Tests:** new `tests/y10-regions.test.js` (33 checks, 6 deliberate faults); `y10-bank.test.js`, `y10-extension.test.js`, `y10-curves.test.js`, `y10_ui.py`, `sympy_y10_bank.py` and `run-all.py` updated. Test results: see the PR.
- **Docs:** README.md, tests/README.md, docs/claude-rules.md (Figures), docs/diagram-audit.md 5.16, docs/courses-design.md 6.5, docs/y10-questions-review.md.

## 2026-12-23 — Year 10 units 9 and 14 (Indices, exponentials and logarithms) and exponential and log curves (PR 4 of 8) — branch `feature/y10-exp-log` (released, PR #51)

- **Two units added to Year 10 (`content/y10.js`, only through `tests/sympy_y10_bank.py --write`):** id 9 "Indices, exponentials and logarithms 1" and id 14 "Indices, exponentials and logarithms 2",
  each 33 questions (A10 B10 C7 D6) and 4 cards: 66 questions and 8 cards, owner-approved on 2026-12-22. Year 10 now has 12 units (11 review units and the Extension unit 108), 300 questions and 42 cards;
  the older units are unchanged. Home order with the Extension switch off: 1-9, 12, 14. No new Extension unit. Every answer was computed with sympy from the numbers of the question (new kinds: scientific notation,
  two consecutive whole numbers, an x-intercept, numbers to N decimal places from logarithms, an expression in p and q, `y = …` without logs, a multiple-choice key); all 66 equal the draft's and the computed IDs equal the approved ones.
- **Owner decisions:** (1) exponential and log curves are added to the grid figure; (2) no question asks the student to type a logarithm (numbers, expressions, or multiple choice: questions 40 and 42 of the draft, keys C and D, in unit 14).
- **Figure engine (the only code change):** `curves: [{fn: "exp", a, k}]` (y = k·a^x) and `{fn: "log", a, h}` (y = log_a(x − h)) on the grid figure, a fine polyline clipped exactly at the window, never labelled, with alt text that names the
  kind of curve and gives no value; bad input (a ≤ 1, k ≤ 0, no curve in the window) draws no curve and no error. 4 figures: questions 17, 26 (unit 9), 51 and 59 (unit 14). Every other grid figure (Year 9, ability test, s2, s3, s4, Year 10) is drawn byte for byte as on main (docs/diagram-audit.md 5.15).
- **Marking: no code change.** 10 of the draft's "other right forms" are not accepted by the app as typed (`3.08x10^-4`, `3.08x10^(-4)`, `2.4x10^4`, `5x10^8`, `(0, 5)`, `(1, 0)`, `32 000 bacteria`, `17 911 people`, `4, 5`, `4<x<5`); they are stored as `alts`.
  Every wrong form of the draft is still wrong. Question 25's alt `4<x<5` is a double inequality, so `marking-ineq.test.js` counts 7 Year 10 questions with a compound answer (was 6; the rule itself is unchanged).
- **Review fixes (one round):** (1) indices now show as real superscripts (`<sup>`) and logarithm bases as `<sub>`, not typed `125^(1/3)` (9 questions and 2 cards; those 9 question IDs changed, none answered yet); (2) question 25 accepts "5 and 4" (`unordered`); (3) the 4 graphs use new windows (17: x −2 to 2, y 0 to 9; 26: x −3 to 2, y 0 to 8; 51 and 59: x 0 to 7, y −3 to 3) so the axis "−1" labels no longer overlap, all at 30 px per unit. Content version 0817ed6b95; no marking or figure engine code changed.
- **No change** to Year 9 content or IDs, `content/s2.js`, `s3.js`, `s4.js`, `oc.js`, the ability test bank, `firestore.rules` or `firestore.indexes.json`; nothing deployed.
- **Tests:** new `y10-curves.test.js` (32 checks; in run-all: 89 suites); `y10-bank.test.js` (12 units, 300 IDs, 19 multiple-choice questions, 44 checks), `y10-extension.test.js` (65), `y10_ui.py` (544: the 4 graphs, typed answers and the unit 14 multiple choice at 320 px, iPhone, iPad and laptop, light and dark),
  `marking-ineq.test.js` (11), `sympy_y10_bank.py` (95 checks and faults, 22 deliberate faults). Local run: 89 of 89 suites passed.
  Docs: `docs/courses-design.md` (6.4), `docs/diagram-audit.md` (5.15), `docs/claude-rules.md` (Figures), `docs/marking-ineq.md`, `docs/y10-questions-review.md`, `README.md`, `tests/README.md`.
- **Known limits:** no ability test or mock test for Year 10 (PR 8); no hand-sketched graphs, proofs of the log laws or simultaneous exponential equations; the log curve's asymptote is not drawn (question 59 asks for h).

## 2026-12-22 — Year 10 units 6, 8, 12 and the first Extension unit (PR 3 of 8) — branch `feature/y10-measure-trig` (released, PR #50)

- **Four units added to Year 10 (`content/y10.js`, only through `tests/sympy_y10_bank.py --write`):** id 6 "Surface area and volume" (33 questions, 4 cards), id 8 "Review of
  congruence and similarity" (17, 3), id 12 "Further trigonometry" (33, 4) and id 108 "Extension: Congruence and similarity proofs" (`num` "Unit 8 Ext", `ext: true`, 17 multiple-choice questions, 3 cards):
  100 questions and 14 cards, owner-approved on 2026-12-22. Year 10 now has 10 units, 234 questions and 34 cards; units 1-5 and 7 are unchanged. Every answer was computed with sympy (new kinds: exact π values, decimals and degrees,
  ratios, surd expressions, the ambiguous case, a yes or no word, a multiple-choice key); all stored answers, alts and approved forms matched and the computed IDs equal the approved ones.
- **The Extension switch now shows for Year 10 (no code change):** Off by default; unit 108 is hidden from Home, the progress total, Review mistakes, the study plan and the Parent view, and is last and marked "Extension" when on. Multiple choice uses the existing choice card (A to D).
- **Figure engine (solid figure only):** the `pyramid` solid kind (`w`, `d`, `h`, options `edge`, `faceang`) and the `diag`, `base` and `ang` options on box and cube. 10 figures (questions 1, 11, 17, 20, 23, 30, 99 pyramids, 87 box, 97 cube, 43 rectangle: the existing quad engine already draws its angle mark). Every existing solid figure is byte for byte as main draws it.
- **Differences from the plan:** a cube's diagonal uses the mirror corner pair (the plain one runs along the edges in this projection); question 30's edge label is on the right-hand outline edge; a pyramid's height is clamped to 1.2 times its base ("Not to scale");
  a height label that does not fit is written on a left dimension line.
- **Review fixes (PR #50):** question 80's angle at B is labelled "?" (was "B", next to the vertex name); question 21 (the tank) has no figure (31 figures among the 100 new questions; its text and ID are unchanged); the alt text of a cube's diagonal names the corners actually drawn (front bottom right to back top left, from one shared mirror test `solMir`; the box keeps its text); the multiple-choice tip says "A–D" for 4 options (5-option cards are byte for byte as main), and a letter with no option (E on a 4-option card) now does nothing.
- **No change** to marking, Year 9 content or IDs, `content/s2.js`, `s3.js`, `s4.js`, `oc.js`, the ability test bank, `firestore.rules` or `firestore.indexes.json`; nothing deployed.
- **Tests:** new `y10-figures.test.js` (in run-all: 88 suites); `y10-bank.test.js` (10 units, 234 IDs, multiple choice, 17 deliberate faults), `y10-extension.test.js` (Year 10 as shipped; the fixture checks are kept), `y10_ui.py` (Units 6, 8, 12, the figures, the Extension unit and its multiple choice) and `sympy_y10_bank.py` extended; narrow changes only, no check removed.
  Docs: `docs/courses-design.md` (6.3), `docs/diagram-audit.md` (5.12), `docs/claude-rules.md` (Figures), `docs/y10-questions-review.md`, `README.md`, `tests/README.md`.
- **Known limits:** composite solids, bearings and 3D towers have no figure; the Extension unit has no figures; no ability test or mock test for Year 10 (PR 8); the tip "press A–E" on multiple choice says 5 letters with 4 options.

## 2026-12-21 — Year 10 units 5 and 7 (Quadratic equations, The parabola) and compound inequality marking (PR 2 of 8) — branch `feature/y10-quadratics` (released, PR #49)

- **Two units added to Year 10 (`content/y10.js`, only through `tests/sympy_y10_bank.py --write`):** id 5 "Quadratic equations" and id 7
  "The parabola" (unit id = ICE-EM Year 10 chapter number; there is no Unit 6 until PR 3). Each has 33 Practice questions (A10 B10 C7 D6;
  the set is still 5 A + 5 B + 3 C + 2 D) and 4 Summary cards: 66 questions and 8 cards, owner-approved on 2026-12-20. Year 10 now has 6 units,
  134 questions and 20 cards. PR 1's data is unchanged. Question 37 has `kind: "word"` (maximum or minimum), question 43 the Year 9 grid
  figure (`read: true`, copied exactly). Every answer was computed with sympy from the numbers in the question (new kinds: a set of
  solutions with ± and surds, a rounded pair, a point with fractions, an equation, named values, a word, an inequality as a set of
  intervals); all stored answers, alts and approved forms matched, and the computed IDs equal the approved ones. The review list
  `docs/y10-questions-review.md` has the two units.
- **Marking (the only marking change):** a compound inequality answer (`x≤−4 or x≥5`, `−7<x<4`) is also right when the reply is the same
  set of numbers in the same letter (`x≤−4, x≥5`, `−4≥x or x≥5`, `x<4 and x>−7`, `2>=x>=-1.5`, `x>2-√5 and x<2+√5`); end points are equal by
  value (−3/2 = −1.5) or by normalised text, strict and non-strict ends are kept apart, "or" is not "and", the letter must match. It runs last
  in `markTyped`, so it only turns a wrong into a right. Only Year 10 has such answers (6 questions); Year 9 marking is unchanged (`marking-diff`
  shows no change); s2, s3, s4 and oc are marked exactly as before. See `docs/marking-ineq.md`.
- **No change** to the figure engine, Year 9 content or IDs, `content/s2.js`, `s3.js`, `s4.js`, `oc.js`, the ability test bank,
  `firestore.rules` or `firestore.indexes.json`; nothing deployed.
- **Question 43's graph** now uses the x range −2 to 4 (was −3 to 5) and no curve label, so it draws at 30 px per unit and the two "−1" axis numbers no longer overprint (both owner-approved). The question, ID, y range and curve are unchanged.
- **Tests:** new `marking-ineq.test.js` (11/11, in run-all: 87 suites); `y10-bank.test.js` (6 units, 134 IDs, word and graph questions,
  no near-duplicates, no exception), `sympy_y10_bank.py`, `y10_ui.py` (Unit 5 and Unit 7, a surd answer, inequality answers, question 43's
  graph, the longest questions) extended; `y10-extension.test.js` reads the number of review units from the page instead of the fixed 4
  (narrow change, no check removed). Docs: `docs/marking-ineq.md` (new), `docs/claude-rules.md` (Marking), `docs/courses-design.md`
  (6.2), `README.md`, `tests/README.md`.
- **Known limits:** Year 10 has no Unit 6 yet (PR 3), no Extension unit, no ability or mock test (PR 8). `−4 < m < 4` typed with spaces and a plain
  hyphen is marked wrong, probably because "m" is read as metres (found in review, not fixed here; Year 10 Ch 4 and Ch 11 use m for gradient, so it goes on the later
  list). At 320 px some expressions wrap at their spaces (for example "(x + 4)² − 7", "(x − 2)(x − 4)", "−7 < x < 4" in a hint, "6 < x < 1" in a card tip); the
  text is approved and unchanged. The graph of question 43 (the Year 9 grid figure as given) has crowded x-axis numbers −3 and −2 at every screen size.

## 2026-12-20 — Year 10 course shell: 4 review units and the Extension switch (PR 1 of 8) — branch `feature/y10-shell` (released, PR #48)

- **New course `y10`, "Year 10 Maths" (`index.html` `COURSES`, `content/y10.js`):** offered in the picker after Year 9
  (`PICK_ORDER` ends with `y10`; `COURSES[0]` stays Year 9). 4 review units (ICE-EM Year 10 Ch 1–4, used for topics only; unit
  ids = chapter numbers): 1 Consumer arithmetic, 2 Review of surds, 3 Algebra review, 4 Lines and linear equations. 68 Practice
  questions (17 per unit: A5 B5 C4 D3; the set is 5 A + 5 B + 3 C + 2 D, "Section A–D") and 12 Summary cards (3 per unit). The
  owner approved the content on 2026-12-20. No ability test and no mock test for Year 10 yet.
- **`content/y10.js` and `docs/y10-questions-review.md`** are written only by the new `tests/sympy_y10_bank.py --write` (also the
  y10 version in `index.html`). Every answer was computed there with sympy from the numbers in the question; the answer, every alt
  and every approved "ok" form parse back to it, every "no" form differs (in value, or for a surd in form). Computed IDs
  (`y10-` + hashId("y10|" + text)) equal the approved ones. The Core and Advanced tags are only in the review doc.
- **Extension switch (`index.html`):** a unit with `ext: true` is an Extension unit. New course field `extOn` (in `COURSE_FIELDS`;
  `LEGACY_FIELDS` still has its eight fields): saved per course in `users/{uid}/courses/{id}` and in local storage, off by default,
  only `true` is on. The Me page has a section "Show Extension units (harder, for Extension 1)" (On/Off chips next to Diagrams),
  shown only for a course with an Extension unit. While off, Extension units are hidden from the Home list, the progress total,
  Review mistakes and the Parent view; while on they are last on Home, marked "Extension". Hiding deletes nothing. Turning it off
  while an Extension unit's page is open goes back to Home. The Parent view shows "Extension units: On/Off" and their progress only
  when on. A course without an Extension unit saves no `extOn` and looks as before (Year 9 Me page unchanged). Year 10 has no
  Extension unit yet. A unit without `strand` shows no strand label on its home card.
- **No change** to marking, the figure engine, Year 9 content or IDs, `content/s2.js`, `s3.js`, `s4.js`, `oc.js`, the ability test
  bank, `firestore.rules` or `firestore.indexes.json`; nothing deployed.
- **Tests:** new `y10-bank.test.js` (23/23), `y10-extension.test.js` (54/54), `sympy_y10_bank.py` (37/37), `y10_ui.py` (168/168, 4
  devices, light and dark), fixture `tests/fixtures/y10-ext-unit.js`, all in run-all (86 suites; the sympy check runs as its own
  suite, like the other courses'). Narrow changes for the fifth course and the new field, each allowing exactly `y10` and `extOn` and
  nothing else: `course-layer.test.js`, `picker-order.test.js`, `s2-bank.test.js`, `s3-bank.test.js`, `course_ui.py`, `s2_ui.py`, `s3_ui.py`,
  `s4_ui.py`. Docs: `CLAUDE.md` (the `COURSE_FIELDS` rule), `docs/claude-rules.md` ("Courses and picker"), `docs/courses-design.md`
  (part 6), `README.md`, `tests/README.md`.
- **Owner review fixes (same PR):** the 3 questions that repeated a Year 9 or ability test question were replaced in the same place
  (`y10-0l2wm9e` -> `y10-0g1hpnu` "Find 35% of $260."; `y10-0ix18cd` -> `y10-1povxz0` "Expand and simplify (3x − 2)(x + 5).";
  `y10-14pe9iu` -> `y10-0zocase` perpendicular to 3x − 4y + 8 = 0), so there are no known duplicates now (the `KNOWN` list in
  `y10-bank.test.js` is empty and gone). 3 card examples changed: GST ($330, not the $220 of question 6), and compound interest and
  rationalise the denominator (each step on its own line, so nothing splits at 320 px). Nothing was live, so no saved progress is lost.
- **Known limits:** no Extension unit yet; no ability test or mock test for Year 10 (PR 8).
- Test results: main 88d157d, before the change: local 82/82 and `--live` 83/83. On the branch (head f8dec6a, before this entry): full
  local `--quiet` 86/86, and as if merged (a temporary clone with `main` and `origin/main` at f8dec6a) 86/86. An earlier as-if-merged run
  (head 28784b2) was 85/86: `picker-order.test.js` compared main's picker lines with the branch's; fixed in f8dec6a by undoing the
  two y10-shell changes on both sides. Looked at at 320 px, light and dark: the picker, the Year 10 home, a practice page per unit,
  the 12 cards expanded and the Me page with the switch on and off: no sideways scroll, no number or surd split, no empty strand label.

## 2026-12-20 — Year 9 additions: 59 Practice questions and 12 Summary cards — branch `feature/y9-additions` (released, PR #47)

- **Practice (`index.html`, `EXTRA_QUESTIONS`, only through `tests/sympy_new_bank.py --write`):** 59 new questions, each at the end
  of its chapter's pool: Ch 1 (7, algebraic fractions), Ch 3 (10, compound interest, depreciation, wages, income tax with a
  rates table), Ch 6 (1), Ch 8 (13, scientific notation, significant figures, fractional indices, percentage error), Ch 11 (2),
  Ch 12 (7, Venn diagrams, two-way tables, relative frequency), Ch 14 (2, parallel lines, solving by a graph), Ch 15 (6, algebraic
  fractions), Ch 16 (3, surface area), Ch 18 (3, travel graph, formula), Ch 19 (5, grouped data, back-to-back stem-and-leaf).
  17 have a figure of an existing type (Venn, two-way table, frequency table, line graph, numbered grid, triangular prism,
  cylinder). Every answer recomputed by sympy from the numbers in the question; every ID equals the approved check value.
  `8-0ngsrll` (round to 3 s.f.) has `kind: "word"` with `accept`, on purpose. The two tax questions use the ATO resident
  rates for 2026–27 (checked 2026-12-16): review the year each July. No question or ID of main changed.
- **Summary cards (`index.html`, `CHAPTERS`):** 12 new cards at the end of the cards of Ch 1, 3 (2), 8 (3), 12 (2), 14, 15, 18
  and 19. Existing cards, formulas and the base question pools are byte-identical.
- **`tests/sympy_new_bank.py`:** kinds `dec` and `sci`, superscript minus in `parse()`, the question ID as a check value,
  `--write` appends the new questions (safe to run twice), the review file gets one new section.
  **`docs/new-questions-review.md`:** that section (59 entries).
- **One figure-engine change (owner's choice, for the review):** a Venn set-name label that contains g, j, p, q or y sits 4
  units higher. The circle's top ran through the p of "Sport" in 12-0kq0fwk and 12-1xxpfgu (`figure_labels_ui.py`). No other
  Venn figure changed, byte for byte (tested). No change to marking, `content/*.js`, the ability test bank, rules or indexes.
- **Tests:** new `tests/y9-additions.test.js` (in run-all): IDs, levels, chapters, stored answers, the 12 cards, every right
  form marked right and every wrong form not by the real `markAnswer`, cross-check collisions 0, figures render and do not
  state the answer, no near-duplicate, no card example that is a Practice question, main's content unchanged, the Venn rule,
  and 11 deliberate faults. Narrowed, each for the new content only: `assessment-bank.test.js` and `assessment_bank_ui.py`
  (537 → 596 Practice), `diagrams-step3b.test.js` (the Ch 14 grid, 577 other Practice, each line against its own equation),
  `diagrams-step4.test.js` (3 more solids), `ids-snapshot.test.js` + `ids-y9.json` (59 IDs added, 699 unchanged),
  `marking-diff.test.js` (59 new listed, their answers right), `oc-bank.test.js` (the "only inside the OC section" limit now
  applies to a change of that section), `table-render.test.js` (3 compact Year 9 tables), `wording-step0.test.js` (6 table
  figures), `y9_pixels_ui.py` (the pools are cut to main's questions for the screenshots). Docs: README, `docs/claude-rules.md`,
  `docs/courses-design.md`, `docs/diagram-audit.md` (5.14), `tests/README.md`.
- **Known limits:** the ability test does not cover the new topics; inequalities on a number line and drawn histograms need
  new figure features.
- Test results: before the change (main 65b02ff) local 81/81 and `--live` 82/82. On the branch (head 2b77e66): full local `--quiet`
  82/82 (81 suites plus the new one), and as if merged (a temporary clone with `main` and `origin/main` at the branch head)
  82/82. New suite 22/22 in both. An earlier full run on the first commit was 81/82: `y9_pixels_ui.py` failed once on a
  difference of 1 colour level in the top bar (320 px dark, all 3 tries); the same suite passed 33/33 twice on its own and in
  both full runs after. The first full run also failed `figure_labels_ui.py` (the p of "Sport" in the Venn figures): fixed by
  the Venn set-name rule above (99/99 after). Screenshots of the 17 figures and the 12 cards at 320 px, light and dark: no
  sideways scroll, no figure outside its box, no number split over two lines, no label touching a line (not committed).

## 2026-12-19 — Reduce token use: --quiet runner, rules split — branch `chore/reduce-tokens` (released, PR #46)

- **`tests/run-all.py`:** new `--quiet` (works with `--live` and `--no-browser`): prints only each failed suite with its
  log path and the final "N of M suites passed." line. Every run, quiet or not, writes the full summary table to
  `tests/output/summary-<local|live>.md` (UTF-8), named in the final line. Without `--quiet` the progress lines and the
  table print as before; exit codes unchanged. Fix: the course migration suite wrote `<mode>-rules_emulator.log` and
  overwrote the rules suite's log; it now writes `<mode>-migration.log`. Usage text updated.
- **`CLAUDE.md` → `docs/claude-rules.md`:** the figure, marking, assessment bank, Stage 2, Stage 3, OC mock test and
  bank, and courses and picker bullets moved word for word to `docs/claude-rules.md` (one section each). `CLAUDE.md`
  keeps the git, documentation, testing and account rules and the core content and course rules, and gains "Detailed
  rules (MUST read before the change)" (which section to read for which change) and "Reading and output rules (save
  tokens)". Testing rules: the full run uses `--quiet`; "Report the summary table" is now "Report the final count and
  any failed suites". `CLAUDE.md` 23,215 → 8,146 characters. Rule check (scratch script, not committed): all 58 bullets
  of main's `CLAUDE.md` found exactly once across the two files, except the 2 changed Testing bullets; removing one
  bullet makes the check fail.
- **`README.md`:** no fixed suite counts; figure groups say which courses use them (no longer "engine only"); Stage 3
  is offered (not "hidden until Phase 3b-3"); all four offered courses named; the Parent view's Ability tests, Exams and
  OC mock tests described as built; the docs row says the ability test is built and only the exam is on hold, and lists
  `docs/claude-rules.md`; `--quiet` and the summary file. **`tests/README.md`:** no fixed suite counts; `--quiet`, the
  summary file and the migration log name.
- No change to `index.html`, `content/`, any test suite, any question, `firestore.rules` or `firestore.indexes.json`.
- Test results: before the change (main 8abe246) local 81/81 and `--live` 82/82; on the branch `--no-browser --quiet`
  49/49 and full local `--quiet` 81/81. Characters printed by a full local run: 38,419 before, 64 with `--quiet`. A
  deliberate fault in a temporary clone: `--quiet` printed the FAIL line with its log path and exited 1. No suite
  changed, so the two-way check (against main and as if merged) does not apply.

## 2026-12-16 — Phase 4b-3: OC-style question bank, batch 3 (the last 50, 150 in all) — PR #45, branch `feature/oc-bank-4b3`

- **Batch 3** (50 new questions in `content/oc.js`, written only by `python tests/sympy_oc_bank.py --write`; every
  question, option, why note, hint, figure and "differs from batches 1 and 2 because …" note in
  `docs/oc-questions-review.md`). Strands 25 / 17 / 8; types word 17, pattern 14, spatial 11, data 8; keys A 10, B 10,
  C 12, D 9, E 9. Three new topics: Multiplication and division 7, Position, maps and directions 5, 3D objects and views
  4; the other 34 questions are in earlier topics, each with its note (logic puzzles in Logic and chance). 18 topics in
  the bank, at most 15 in one (the cap is now 20). One-step chance only. 7 figures of existing types (two grid maps,
  cubes, a ruler, a two-set column graph, a dot plot, a picture graph).
- **Batches 1 and 2 unchanged:** their 100 questions are the first 100 of `content/oc.js`, byte-identical to main.
- **Mock test** (`MOCK_BLUEPRINT` counts only; the engine is unchanged): oc 20 (10 / 7 / 3) + s3 L3 15 (7 / 7 / 1),
  totals 17 / 14 / 4, the last planned mix (`docs/mock-test-4a.md` 9: the plan is done).
- **Generator:** batches 1–3; new topics per batch (batch 2 at least 4, batch 3 at least 3); bank topic cap 20;
  "differs" notes and the near-duplicate check against every earlier batch; the review doc's topic table has a column
  per batch; a two-set column graph's summary names both sets.
- **Tests:** `oc-bank.test.js` (3 batches, new-topic minimums, bank cap 20, the new blueprint in 1000 seeded papers, and
  a new check that the engine draws every oc figure: a 15 cm ruler with millimetre marks was drawn as nothing and only
  the browser suites noticed); `mock-4a.test.js` (4b-3 source counts; the forced relax test keeps places − 1 fresh s3
  S&P questions, none now); `mock_4a_ui.py` (a 20-oc paper; batch-3 figures, light and dark, and an oc review to
  `tests/output/oc-4b3/`).
- No change to `content/s2.js`, `s3.js`, `s4.js`, their versions, `firestore.rules` or `firestore.indexes.json`.
- Test results: local run-all 81/81 suites, (a) against main and (b) as if merged (a temporary clone with main and
  origin/main at the branch head 2f02bd9); the new or changed suites the same both ways: `sympy_oc_bank.py` 54/54,
  `oc-bank.test.js` 41/41, `mock-4a.test.js` 85/85, `mock_4a_ui.py` 166/166, `figure_labels_ui.py` 99/99,
  `table_fit_ui.py` 54/54, `table-render.test.js` 11/11, figures-2b 256, 2b2 404, 2b3 208, 2b4 87, 2b5 67.

## 2026-12-15 — Phase 4b-2: OC-style question bank, batch 2 (50 more, 100 in all) — PR #44, branch `feature/oc-bank-4b2`

- **Batch 2** (50 new questions in `content/oc.js`, written only by `python tests/sympy_oc_bank.py --write`; every
  question, option, why note, hint, figure and "differs from batch 1 because …" note in `docs/oc-questions-review.md`).
  Strands 25 / 17 / 8; types word 20, pattern 12, spatial 10, data 8; keys A 9, B 10, C 12, D 10, E 9. Six new topics:
  Fractions and decimals 7, Place value and estimation 6, Area and volume 6, Angles 4, Length, mass and capacity 4,
  Chance and likelihood 4; the other 19 questions are in batch-1 topics, each with its "differs" note. 15 topics in the
  bank, at most 11 in one (the cap is 14). 12 figures of existing types (rectilinear, squares, fraction bar, jug, dial,
  two angpoints, column, line, sector, two tables; the bus timetable is `compact`).
- **Batch 1 unchanged:** its 50 questions are the first 50 of `content/oc.js`, byte-identical to main (same text,
  options, keys, hints, figures and IDs). There is no batch field in the content (it would change batch 1's bytes); the
  batch is the position, and the review doc shows it. Keys are placed per batch, so a later batch never moves a key.
- **Mock test** (`MOCK_BLUEPRINT` counts only; the engine is unchanged): oc 14 (7 / 5 / 2) + s3 L3 21 (10 / 9 / 2),
  totals 17 / 14 / 4 (`docs/mock-test-4a.md` 9). After 4b-3 (not built): oc 20 + s3 15.
- **Generator checks:** per batch (count, strands, types, topics, keys), batch 2 at least 4 new topics, the bank at most
  14 of a topic, batch 1 byte-identical to `OC_BASE_REF` (default origin/main), a "differs" note on every batch-2
  question in a batch-1 topic, no near-duplicate (word overlap 60% or more, numbers and names aside); 4 new faults.
- **Test fix from PR #43** (the first commit here): the `--live` run after the PR #43 merge gave 81/82, because
  `oc-bank.test.js`'s line-diff check required at least one changed line; a page identical to main now passes (changes
  are still allowed only inside the OC mock test section).
- **New rule** (CLAUDE.md, tests/README.md "As if merged"): before a PR, run every new or changed suite twice, against
  main and as if the branch were merged (a temporary clone with main and origin/main at the branch head); both must
  pass and the PR reports both counts.
- **Tests:** `oc-bank.test.js` (per-batch mix, bank topic cap, 100 IDs, every base-ref question byte-identical and in
  place, 1000 seeded papers with the new blueprint); `mock-4a.test.js` (4b-2 source counts; the forced relax test keeps
  one fresh s3 S&P question); `mock_4a_ui.py` (a 14-oc paper; batch-2 figures, light and dark, and an oc review to
  `tests/output/oc-4b2/`); `table-render.test.js` (the oc bus timetable is the bank's one compact table).
- **Fix round (PR #44 review):** question 94, a two-spin total (two-step chance, Stage 4), is replaced in its place by a
  one-step spinner question (blue or green out of 8 equal parts; key D; topic, type and strand unchanged; new ID
  `oc-0bhx090` for `oc-0szvnfg`, listed in the review doc). New generator check: one-step chance only (no two spins,
  rolls or draws, no coin and die), with 2 deliberate faults; the rule is in `docs/oc-questions-review.md`. Batch 1 and
  the other 49 batch-2 questions are byte-identical.
- No change to `content/s2.js`, `s3.js`, `s4.js`, their versions, `firestore.rules` or `firestore.indexes.json`.
- Test results: local run-all 81/81 suites, (a) against main and (b) as if merged (a temporary clone with main and
  origin/main at the branch head). New or changed suites, (a) / (b): `sympy_oc_bank.py` 46/46 / 46/46, `oc-bank.test.js`
  39/39 / 39/39, `mock-4a.test.js` 85/85 / 85/85, `mock_4a_ui.py` 166/166 / 166/166, `table-render.test.js` 11/11 / 11/11,
  `figure_labels_ui.py` 99/99 / 99/99, `table_fit_ui.py` 54/54 / 54/54, figures-2b 256, 2b2 399, 2b3 198, 2b4 87, 2b5 67
  both ways. The first as-if-merged run caught one failure (`sympy_oc_bank.py` 45/46: its batch-1 check wanted exactly
  50 base lines, and the merged base has 100); fixed (the base ref may hold whole batches) and both runs repeated.
  After the fix round (question 94, one-step chance check): run-all 81/81 against main and 81/81 as if merged;
  `sympy_oc_bank.py` 49/49 (22 faults), `oc-bank.test.js` 39/39.

## 2026-12-15 — Phase 4b-1: OC-style question bank, batch 1 (50 questions) in the OC mock test — PR #43, branch `feature/oc-bank-4b1`

- **OC-style bank** (`content/oc.js`, 50 questions, written only by `python tests/sympy_oc_bank.py --write`; every
  question, option, why note, hint and figure in `docs/oc-questions-review.md`). Our own questions at OC Mathematical
  Reasoning level (Stage 2–3 content, no calculator, no Stage 4 content). Strands: Number and algebra 25, Measurement
  and space 17, Statistics and probability 8; types word 16, pattern 13, spatial 13, data 8; 9 topics (at most 7 in
  one); keys A–E 10 each. Every key computed (sympy, exact counting code, a cube-folding routine, a model check); every
  wrong option models a named mistake. 13 figures of existing types (nets, cube stacks, squares, column, picture, dot
  plot, two-way table, table).
- **Not a course:** no picker entry, home page, Practice, Review mistakes, daily goal or gallery. `index.html` loads
  the bank (`OC_BANK`, `content/oc.js?v=<sha256 prefix>`) only when an OC mock paper is built or a paper with oc
  questions is reviewed. IDs `"oc-" + hashId("oc|" + (idq or q))`.
- **Mock test** (`MOCK_BLUEPRINT` only; the engine is unchanged): oc 7 (4 / 2 / 1) + s3 L3 28 (13 / 12 / 3), totals
  17 / 14 / 4. The oc topic is the unit for the unit cap and the no-neighbours rule; no-repeat covers both sources;
  key spread 5–9 over the whole paper. A load failure says "Could not load the test questions…" and starts nothing.
  An oc question reviews like an s3 one; old all-s3 attempts review as before; the `mockTests` shape is unchanged.
  Later mixes documented, not built: after 4b-2 oc 14 + s3 21; after 4b-3 oc 20 + s3 15 (`docs/mock-test-4a.md` 9).
- **Tests:** new `tests/sympy_oc_bank.py` and `tests/oc-bank.test.js` (in run-all); `tests/mock-4a.test.js` per
  source; `tests/mock_4a_ui.py` runs and reviews a paper with oc questions at 320 and 390 px and saves every oc figure
  (light and dark) and an oc review to `tests/output/oc-4b1/`; the oc figures are in `figures-2b`, `figures-2b2`,
  `figures-2b3`, `table-render`, `figure_labels_ui` (both fonts) and `table_fit_ui`. `run-all.py --live` runs main's
  copies of `mock-4a.test.js`, `oc-bank.test.js` and `sympy_oc_bank.py`.
- No change to `content/s2.js`, `s3.js`, `s4.js`, their versions, `firestore.rules` or `firestore.indexes.json`.
- Test results: local run-all 81/81 suites (79 on main + `oc-bank.test.js` 36/36 and `sympy_oc_bank.py` 33/33);
  `mock-4a.test.js` 85/85, `mock_4a_ui.py` 166/166, `figure_labels_ui.py` 99/99, `table_fit_ui.py` 54/54. Before the
  branch: main local 79/79, live 80/80.

## 2026-12-15 — Phase 4a: OC mock test engine (s3) — PR #42, branch `feature/oc-mock-4a`

- **OC mock test** (Years 5–6 only: `mock: true` on s3; Year 9, s2 and s4 unchanged). The home card offers 35 multiple-choice
  questions (A–E, no calculator), **Timed (40 min)** or **Untimed**, with the last result. Each paper is new and random,
  made by `mkBuild` from the one config object `MOCK_BLUEPRINT`. 4a uses one source, s3 L3 (144 questions):
  - strands: Number and algebra 17, Measurement and space 14, Statistics and probability 4;
  - at most 2 questions from one unit, and never two from one unit next to each other;
  - each letter is the key 5–9 times;
  - no question from the last 2 papers (finished or discarded);
  - options in their stored order;
  - relax order: no-repeat, then adjacency (recorded in `relaxed`). Strand counts, the unit cap and the key spread are
    never relaxed.
  Phase 4b can add an "oc" source without engine changes.
- **The test:**
  - One question per screen, with Back / Next, a Flag toggle and a 35-box grid.
  - No hint, strategy, keypad or marking. Timed: a countdown on the wall clock, a 5-minute warning, auto-submit at 0.
    Untimed: time used.
  - Submit with blanks asks "N questions are not answered. Submit anyway?".
  - The test in progress is saved on the device after every answer, flag and move (`mockRun:<course>:<uid or local>`,
    never in the cloud). Reload, phone lock and closing the tab resume it, and the clock keeps running; if the end time
    passed, the paper is submitted on return. Discard asks first and stores nothing.
  - Course switching, the Parent view and every s3 study page (a unit's concepts and practice, Review mistakes, the
    gallery) wait until the test is submitted or discarded: "Finish or discard the OC mock test first." (the repo
    owner's decision, 2026-12-15). Home, Me, Resume test and Discard stay open.
  - Mock answers never reach Review mistakes, mastery, scores, Mark Done, Today or the daily goal.
- **Result and review:** the score out of 35 (a blank is wrong), the mode and the time used. Then only the wrong and
  unanswered questions, in paper order, with the choice or "Not answered", the correct letter and option, the hint and
  the strategy. No comparison with past attempts.
- **Storage (option A):** a new course field `mockTests` (`COURSE_FIELDS`), saved like `abilityTests` (`s3mockTests`
  when signed out; `users/{uid}/courses/s3` when signed in). It holds the last 100 attempts, merged by id keeping the
  earlier `finishedAt`, and is cleaned on every read. Year 9's legacy copy in `users/{uid}` never gets it. No change to
  `firestore.rules`, `firestore.indexes.json` or any content file (`content/s2.js`, `s3.js`, `s4.js` and their versions
  unchanged).
- **Parent view (s3):** an "OC mock tests" list, newest first: date, mode, score / 35, time used. Every value is cleaned
  and escaped.
- **Tests:**
  - New `tests/mock-4a.test.js` (84 checks): 1000 seeded papers, no-repeat over 300 papers, the relax order on forced
    pools, seed, scoring, the flow, the blocked study pages, merge, cap, cleaning, content = main, and 14 deliberate
    faults.
  - New `tests/mock_4a_ui.py` (152 checks): fake clock, 320 and 390 px, light and dark. A unit card or Review mistakes
    tapped during a test gives the message and no question page. The reload check accepts 29:50–30:09 left, because a
    slower page load moves the fake clock a few seconds.
  - `parent_xss.test.js` and `parent_xss_ui.py`: a payload in every `mockTests` field of the s3 course document.
  - `rules/migration.test.js`: a course document may hold `mockTests`.
  - `picker-order.test.js`: since PR #41 is merged, its "rest of the script = main" check now compares the picker's own
    lines with main's.
  - Screenshots: `tests/output/mock-4a/` (not committed). Results: see the PR.
- Docs: `docs/mock-test-4a.md` (new), CLAUDE.md (course field and mock test rules), README, tests/README.md,
  docs/courses-design.md.

## 2026-12-15 — Picker order and topics by year — PR #41, branch `fix/picker-order-year-groups`

- **Picker order** (UI only, no content change): the course picker and the Parent view's course chips show the courses
  youngest first, Years 3–4, Years 5–6, Years 7–8, Year 9 (`PICK_ORDER` in `index.html`; `readyCourses()` sorts by it).
  `COURSES` keeps its order, so Year 9 is still the start-up course; each account's saved course and sync are unchanged
  (the rest of the script is main's, byte for byte).
- **Topics by year** on the home page of a course whose units have `part` (s2, s3), headings in the order part A, A/B, B:
  - s2: "Year 3 topics" units 1, 4, 6, 9, 14; "Years 3–4 topics" units 11, 13, 15–23; "Year 4 topics" units 2, 3, 5,
    7, 8, 10, 12.
  - s3: "Year 5 topics" units 1, 3, 5, 7, 10, 12, 17; "Years 5–6 topics" units 14, 15, 16, 19–24; "Year 6 topics"
    units 2, 4, 6, 8, 9, 11, 13, 18.
  Unit-number order inside each group, "Unit N" kept, no empty heading; the per-card year line is gone (and its unused
  `.card-year` style). Year 9 and s4 render as before. The app has no "next unit" suggestion, so nothing else follows
  the order.
- **Tests:** new `tests/picker-order.test.js` (in run-all): order in the picker and the Parent view, `COURSES` order,
  start-up and saved course for s2, s3, s4, switching saves the course, the grouping, code = main elsewhere, 5
  deliberate faults. `s2_ui.py` and `s3_ui.py` check the headings, their order, the units under each (from `part`), no
  empty heading, no year line, nothing cut off at 320 px light and dark, and the picker order; `s4_ui.py`,
  `s2-bank.test.js`, `s3-bank.test.js` expect the new order. `y9_pixels_ui.py`: the one change is that, when main's page
  shows the chips in another order, this page's `PICK_ORDER` is set to main's order before the screenshots (so the rest
  of Year 9 is still compared pixel for pixel), and a new check per device shows the only picker change is the order
  (main's chips, each with the same text, width and height). `python tests/run-all.py` 77 of 77 suites. Screenshots of the picker and of the s2 and s3 home
  pages at 320 px, light and dark: tests/output/ (not committed).
- Docs: README (picker), CLAUDE.md (picker order rule), docs/courses-design.md Part 5, tests/README.md.

## 2026-12-15 — Tables fit with wider fonts too — PR #40, branch `chore/table-fit-fonts`

- **Wider fonts** (no question, answer, option, alt or key change): `tests/table_fit_ui.py` now runs every check twice,
  in the page's font and with every table in DejaVu Sans (as `figure_labels_ui.py` does), light and dark at 320 px,
  and needs 4 px to spare: with the figure box made 4 px narrower the table still does not scroll sideways (a table whose
  head words wrap fills its box and passes if it could still fit 4 px narrower). In DejaVu Sans the s3 train timetable
  needed 264.5 px in its 246 px box, and the s3 bus timetable 242.5 px (0.5 px over the 242 px the 4 px rule allows).
- **Compact tables** (`index.html`, CSS only): a table with `compact: true` now has font size .88rem (others .95rem) and
  cells 7px 8px (others 7px 16px; before, compact cells were 7px 10px). The train timetable is 208 px in the page's font
  and 238.8 px in DejaVu Sans.
- **Bus timetable** (owner-approved content change): `compact: true` on the s3 unit 22 bus timetable (`BUS` in
  `tests/sympy_s3_bank.py`, `--write`); 207 px in DejaVu Sans, nothing wrapped. A by-ID diff of `content/s3.js`
  against main: 528 questions, the same IDs; only s3-0xru33i and s3-05ebtya changed, and only by `fig.compact`. s3
  version 1eb4ed1c… → c3a862ea3b.
- **New suite** `tests/table-render.test.js` (in run-all): every table figure without `compact` (24) renders byte for
  byte as main renders it, in the Year 9 and a course's layout; only compact tables have the `fig-compact` class; every
  CSS rule for table figures not for `.fig-compact` only is main's; the compact tables are the three s3 unit 22
  timetable questions; 4 deliberate faults caught. CLAUDE.md records the table rule; tests/README.md both suites.
- **Tests:** `table_fit_ui.py` 50/50 (s3 widest 208.1 px page font, 238.8 px DejaVu Sans; s4 and s2 tables with
  wrapped heads 242 px in a box 4 px narrower); `table-render.test.js` 10/10; `sympy_s3_bank.py` 45/45 and
  `s3-bank.test.js` 47/47, each with `S3_BASE_REF=origin/main` and with a synthetic after-merge commit; `python tests/run-all.py` 76 of 76 suites.
  Screenshots of the train and bus questions at 320 px, page font and DejaVu Sans, light and dark: tests/output/
  (not committed). s2, s4, firestore.rules and indexes unchanged.

## 2026-12-14 — Phase 3b-3: Stage 3 course, units 17–24, s3 visible — PR #39, branch `feature/stage3-3b3`

- **Units 17–24 of `s3`** (`content/s3.js`, written only by `python tests/sympy_s3_bank.py --write`; docs/courses-design.md
  4.4): area of rectangles (cm², m², hectares), area of parallelograms and triangles, prisms, pyramids and nets, volume
  and capacity (1 cm³ = 1 mL in unit 20's Summary), mass, 12- and 24-hour time and timetables, graphs with scales, line
  graphs and timelines, and chance (one-step experiments only). 176 new questions (528 in all), every L3 multiple choice
  with 5 options from real mistakes. Keys of units 17–24: A 8, B 8, C 14, D 9, E 9; all 144: A 27, B 27, C 36, D 27,
  E 27 (22 to 36 each). Units 1–16 are byte-identical to main, and their keys did not move. Six new strategy tags from the
  map (32 in all).
- **Figures** (existing types only, 40 new): quad 4, tri 1, rtri 2, squares 1, rectilinear 1, net 5, solid 3, jug 1,
  dial 1, clock 1, timetable tables 3, column 3, picture 4, dotplot 2, line 4, timeline 3, fraction 1. Figure gaps
  (3b-3), written in words: a spinner with several colours, a pyramid as a solid, a balance scale (and the known
  protractor gap).
- **Marking, s3 only** (`docs/marking-3b3.md`): new course setting `strictMeasures` (ha, m³, kL and t read as units; a
  bare number right only in the answer's own unit); a question field `clock: 24` / `clock: 12` (24-hour forms such as
  1740 and "17:40 hours" for one, am/pm forms for the other); the "%" rule made two-way (a value right only through a
  form of its own kind: "3/8%" and "37.5" wrong for 3/8, "37.5%" right). Generated alts for the rest (the other unit
  of the family unless the question names one, durations, probabilities as fraction, decimal, "%" and "1 in n", chance
  words, half symbols). Year 9, s4 and s2: marking-diff 0 changes, and all 47 355 Year 9, s4 and s2 forms are marked
  exactly as by main's page.
- **s3 visible:** `ready: true`. The picker shows Year 9, Years 7–8, Years 3–4 and Years 5–6 (wrapping at 320 px,
  nothing cut off), and s3 syncs and counts in the daily goal like s2. No change to `firestore.rules`. Tests that
  expected s3 hidden now check it visible and check Year 9, s4 and s2 as before; with `--live` before the merge they
  check main's hidden s3.
- **Tests:** `sympy_s3_bank.py` 45/45 and `s3-bank.test.js` 47/47 (both also with `S3_BASE_REF` = a synthetic
  after-merge commit); `s3_ui.py` 144/144; `figure_labels_ui.py` 93/93 (every new s3 figure, both fonts). The
  Phase 2b-2 suite treats a net's face letters as names (a "which face" answer is one of them). Screenshots of every
  unit 17–24 figure at 320 px, light and dark, in tests/output (not committed).
- **Review fixes (PR #39):** no question text, answer, option, key or hint changed.
  - The train timetable (unit 22 L3) fits the 246 px figure box of a 320 px card (241 px; it was 280). Its columns are
    "A", "B", "C" under one "Train" heading, with narrower cells. These are two new optional `freqtable` fields, `group`
    (a heading over every column but the first) and `compact` (cells padded 10 px instead of 16 px). A table without
    them is drawn as before.
  - New suite `table_fit_ui.py`: every table figure in every course and fixture fits its figure box at 320 px, light
    and dark (y9 2, s4 11, s2 8, s3 3; the fixtures have none). Only the train timetable failed it before the fix.
  - Unit 23 L1 "… first camp. How old was he?" has its own copy of the timeline without `pos: true`, so its alt text
    says only "An event marked ? is on the line."; the other two questions keep `pos: true`.
  - Alts: "tons" and "ton" for the truck's unit (unit 21); "3.5 symbols", "3 1/2 symbols" and "3 and a half symbols"
    for the picture-graph symbol count (unit 23).
- **After PR #38's merge:** `python tests/run-all.py --live` passed 75/75 (main `c31522f`); local on main 74/74.
  This branch: full local run 75 of 75 suites passed (74 plus the new `table_fit_ui.py`).

## 2026-12-14 — Phase 2b-5: timeline figure (engine only) — PR #38, branch `feature/figures-2b5`

- **New figure type `timeline`** (`docs/figures-2b5.md`): a horizontal line with an arrowhead at the right, a tick
  every `step`, numbers every `every` (the engine takes 2, 4, 5, 10… times it when numbers would come closer than 8
  units in a wide font), an optional `unit` under the right end, and 1–6 events, each a dot with a leader to its label
  (or "?"). Labels go above and below in turn, move to a second level when they would crowd, and a search moves earlier
  labels so a later one fits; a timeline that cannot be laid out is not drawn. The alt text gives each named event's
  time, says a "?" is "on the line" (or, with `pos: true`, which mark it is on), and never gives a computed answer.
- **No question changes.** No course content, ID, version or marking changes. Every existing figure (501: Year 9, the
  bank, s4, s2, s3 and the fixtures `fxf`–`fxi`) is drawn byte for byte as main draws it, in both layouts.
- **Fixture course `fxj`** (`tests/fixtures/fx-figures-2b5.js`, test only), written with its answers by
  `node tests/make-fx-figures-2b5.js --write`: 11 questions (L1 3, L2 5, L3 3 multiple choice).
- **After PR #37's merge:** `python tests/run-all.py --live` passed 73/73 (main `9cf1dbf`).
- **Tests:** new `figures-2b5.test.js` 67/67 (17 deliberate faults) and `figures_2b5_ui.py` 60/60 (320 px, iPhone,
  iPad, laptop, light and dark); `figure_labels_ui.py` measures every `fxj` figure in the page's font and in DejaVu Sans
  (91/91). Both new suites run from main's copy with `--live` (before the merge: "nothing to check"). Full local run: 74 of 74
  suites passed (72 on main plus the 2 new ones).

## 2026-12-14 — Phase 3b-2: Stage 3 course, units 9–16 (hidden) — PR #37, branch `feature/stage3-3b2`

- **Units 9–16 of `s3`** (`content/s3.js`, written only by `python tests/sympy_s3_bank.py --write`; docs/courses-design.md
  4.3): order of operations, comparing and adding fractions, related denominators and fractions of amounts,
  coordinates (first quadrant, four quadrants), length, perimeter and metric units, angles, shapes and transformations.
  176 new questions (352 in all), every L3 multiple choice with 5 options from real mistakes (keys of units 9–16:
  A 11, B 7, C 14, D 6, E 10; all 96: A 19, B 19, C 22, D 18, E 18), 3–4 Summary cards a unit. The map rows were checked
  (number, title, outcome, part, strand: all match; the map's Year column says "Years 5–6" on every row, so the year
  comes from the part, as in 3b-1).
- **Units 1–8 byte-identical** to main (`e1cd887`): their keys are placed first, on their own; both s3 suites compare
  them with the base ref.
- **Still hidden** (`ready: false`). Nothing else in the app changes; Year 9, s4 and s2 are unchanged.
- **Marking:** no change. Angles (120°, 120, 120 degrees, 120 deg), points ((3, −2), (3,-2), 3, -2; the swapped point
  wrong) and mixed numbers (1 2/9, 1 and 2/9) are handled with alts; "°" does not clash with `strictUnits` or
  `strictPercent`.
- **Figures:** 35 new, existing types only: a fraction bar; 18 numbered "Use the grid" coordinate grids (owner decision:
  a Stage 3 exception to the sketch rule, letter-only point labels, docs/diagram-audit.md 5.13, CLAUDE.md); 2 rulers,
  2 rectilinear shapes; 10 `angpoint` figures with given sizes, drawn to scale; 2 polygons, 2 `squares` figures, a grid
  map. No figure gaps. No protractor figure: unit 15 uses angpoint with given sizes; protractor reading is a known gap.
- **New strategy tag:** "Benchmark fractions" (26 in all).
- **Last alts (owner review):** alts only (no question, answer, option, key, hint or figure change; no marker change;
  no ID changes). The quadrant question takes "2", "quadrant 2", "quadrant two", "the 2nd quadrant" (with the existing
  "the second quadrant", "2nd quadrant"); the four "Which point…?" questions take "point X" and "Point X"; both
  isosceles answers take "isoceles", "isoceles triangle", "an isoceles triangle"; the translation and reflection
  questions take "translated" and "reflected" (no typed answer is a rotation, so "rotated" fits none); the square cut
  along a diagonal takes two right angled / right-angled / isosceles triangles; "Which is longest" takes "0.85 m",
  "0.85m", "850 mm", "850mm". Test-only wrong forms: "3" for the quadrant question, "point C" where B is the answer.
  Cross-check collisions stay 0. `s3-bank.test.js` adds a check of these 54 forms (40/40).
- **Tests:** `sympy_s3_bank.py` 42/42 (key spread per phase and over 96, units 1–8 unchanged, grid and angle rules; new
  faults: an unknown angle labelled with its size, a grid point labelled with its coordinates, a changed unit 1–8
  question), `s3-bank.test.js` 39/39 (the same, with origin/main and with a synthetic after-merge commit), `s3_ui.py`
  136/136 (16 unit cards). `figure_labels_ui.py` measures s3 with `MEASURE_S3` (a light grid line may end under a tick
  number's halo, 1 unit clear of its ink; 5.13). figures-2b4 allows its new kinds in s3.

## 2026-12-14 — Phase 3b-1: Stage 3 course, units 1–8 (hidden) — PR #36, branch `feature/stage3-3b1`

- **New course `s3`, "Years 5–6 Review"** (`content/s3.js`, written only by `python tests/sympy_s3_bank.py --write`;
  docs/courses-design.md Part 4). All 24 Stage 3 units of the owner's content map are in the spec (numbers, titles,
  outcomes, strands, parts: A = Year 5, B = Year 6, A/B = Years 5–6); units 1–8 (Number and algebra) are built: 176
  questions (8 L1 + 8 L2 + 6 L3 a unit), every L3 multiple choice with 5 options from real mistakes (keys A 8, B 12,
  C 8, D 12, E 8), 3–4 Summary cards a unit, practice set 6 + 5 + 4. Years 5–6 wording, made-up names from many
  backgrounds, U+202F thousands separator, no NESA wording, no map example copied. The map's check notes are followed
  (percentages in Part B; unit 7 no 4-digit × 2-digit; unit 8 divides by 2-digit numbers by halving or doubling,
  shown in the hint).
- **Hidden** until Phase 3b-3 (`ready: false`): not in the picker, never opened, synced or counted in the daily goal.
  `keypad: false`, `strictUnits: true`. Year 9, s4 and s2 screens are unchanged.
- **Marking (`docs/marking-3b1.md`):** the marker took a "%" off, so "0.4%" was right for 0.4 and "8%" for $8. New
  course setting `strictPercent: true` (s3 only, found from the ID prefix): a typed "%", "percent" or "per cent" is wrong
  unless the answer or an alt has one. Year 9, s4 and s2 marking unchanged (marking-diff 0 changes over 11 838 pairs;
  the "%" check is false for every answer and alt of 1 301 typed Year 9, s4 and s2 questions).
- **Answer forms:** negatives (−5, -5, –5, "negative 5", "minus 5"; "5" wrong), temperatures, leading and trailing
  zeros, fractions in words, percentages (25%, 25 %, 25 percent, 25 per cent, and 25 when the question says "as a
  percentage"), money ($5.75, 5.75), measures (strict units), rounding (the unrounded value wrong).
- **Figures:** 4, existing types only: 3 number lines (units 2, 3), 1 hundred grid (`squares`, unit 4). No figure gaps.
  The protractor figure for unit 15 is to be decided before Phase 3b-2.
- **New strategy tags:** "Lowest common multiple" and "Simplify before calculating" (25 in all).
- **Tests:** new `tests/sympy_s3_bank.py` (check mode, 37/37), `tests/s3-bank.test.js` (34/34), `tests/s3_ui.py`
  (136/136), all in run-all (with main's copies under `--live` once main has them). The figure suites
  (2b, 2b2, 2b3, 2b4) and `figure_labels_ui.py` (both fonts) now cover s3. `s2-bank.test.js` allows a hidden course
  after s2. ID stability: `S3_BASE_REF=origin/main` skips with a note (main has no `content/s3.js`);
  `S3_BASE_REF=<branch head>` (a synthetic after-merge main) checks all 176 IDs: 32/32 both ways (34/34 after the review fixes, with `S3_BASE_REF=origin/main` and `S3_BASE_REF=efb7100`: every ID as in efb7100); `sympy_s3_bank.py` 37/37 both ways. s2 and s4 content,
  versions and docs byte-identical; `sympy_s2_bank.py` 35/35, `sympy_s4_bank.py` 31/31. Local full run: 72 of 72 suites passed (Stage 2 192/192 and Stage 4 257/257 in the browser, Year 9 pixel-identical 25/25, figure labels 87/87 with every s3 figure in both fonts).
- **PR #36 review fixes** (generator only, no question text changed, so every s3 ID is as in efb7100):
  "Write 10% as a fraction." has `form: "fraction"` and `simplest: true` ("0.1" → "Give it as a fraction.", "10/100" →
  "Correct value, but give it in simplest form.", "1/10" and "one tenth" right); the options of "Put the digits 3, 0 and
  7 after "0." …" are written with 3 decimal places (0.037, 0.307, 0.370, 0.703, 0.730; key C and order kept), and so
  are the six decimals in its hint; the unit 8 hats and bottles hints add "Halving changes the remainder, so find it
  from the original numbers."; the figure suites keep their "// Stage 2 (Phase 3a-2)" comment on the s2 line.
  `s3-bank.test.js` checks the three replies and the 3-place options. Content version `bc49925047`.
- **Docs:** docs/s3-questions-review.md, docs/marking-3b1.md, docs/courses-design.md Part 4, README, CLAUDE.md,
  tests/README (72 suites locally, 73 with `--live`).

## 2026-12-13 — Fix: s2 replacement fault check works before and after a merge — PR #35, branch `fix/s2-replacement-fault`

- **Why:** after PR #34 merged, the live run was 69 of 70. In `tests/s2-bank.test.js` (origin/main's copy), the deliberate
  fault "a replacement missing from "3a-3 changes" is caught by the stability check" failed (39/40). It took its base from
  the base ref. After the merge, that base already holds the new IDs, so leaving a pair out of the list made no ID go missing.
  The real ID checks passed; the app and the content were fine.
- **Fix (test only):** this fault check now builds its own base, a synthetic "before" main. It copies the current content
  and puts each listed replacement back to its old text (taken from the "3a-3 changes" table), so the old IDs are present
  whatever the base ref holds. The check also asserts that this copy has all 7 old IDs and none of the new ones, and that
  the full list passes against it. It then leaves the first pair out and expects exactly that old ID to be reported gone.
  The test's header comment adds: "Every check here must pass with the base ref before and after a merge." No other
  check, no content and nothing in the app changed.
- **Tests:** `node tests/s2-bank.test.js`: 40/40 with `S2_BASE_REF=origin/main` (after the merge) and with
  `S2_BASE_REF=9133bbe` (before it). `node tests/s4-bank.test.js`: 35/35 with `S4_BASE_REF=origin/main` and with
  `S4_BASE_REF=1c2e4bd^` (7184896); unchanged. Local full run: 69 of 69 suites passed.

## 2026-12-13 — Phase 3a-3: Stage 2 course, units 17–23, figure swaps, s2 visible — PR #34, branch `feature/stage2-3a3`
- **Units 17–23** of the Stage 2 course (`content/s2.js`, written only by `python tests/sympy_s2_bank.py --write`):
  17 Objects, models and nets, 18 Capacity and volume, 19 Mass, 20 Time, 21 Collecting data and drawing graphs, 22
  Reading tables, dot plots and column graphs, 23 Chance experiments. 154 new questions (506 in all), 8 L1 + 8 L2 + 6 L3
  a unit, every L3 multiple choice with 5 options from real mistakes, 3–4 Summary cards a unit, the map's "In scope"
  and "Check notes" followed (volume by counting cubes, "one and a half kg" style in unit 19, no two-step chance
  experiment, rulers 10 cm or shorter). 64 new figures of existing types (cubes, nets, jugs, dials, clocks, picture
  and column graphs, dot plots, tables, two-way tables, spinners). New strategy tags from the map: "Balance
  reasoning", "Read the scale", "Find the missing value", "Use the fraction" (23 in all).
- **Figure swaps in units 11 and 14:** 3 length questions became ruler questions (one object from 2 cm) and the 4
  words-only symmetry questions became polygons with dashed lines, each at its old level and place (`replaces` in the
  generator). Their 7 old IDs are gone; the old → new list is "3a-3 changes" in `docs/s2-questions-review.md`, and the
  s2 ID tests allow exactly these. No other unit 1–16 question, key, hint or card changed.
- **Key spread:** each of A–E is the key 20–36 times over the 138 L3 questions (A 26, B 29, C 29, D 28, E 26); units
  1–16 keep their keys.
- **Marking (s2 only, `docs/marking-3a3.md`):** `strictUnits` also reads capacity, mass, volume and time units, and the
  typed amount must match an alt in the same unit ("350 L" for 350 mL, "120 hours" for 120 minutes and "6 cm" for
  6 cm³ are "Check the unit."); a clock time in words ("3 o'clock", "half past 7") is right when it is one of the
  question's own alts. Year 9 and s4 unchanged (marking-diff 0 changes; 73 894 Year 9, bank and s4 pairs marked as on
  main).
- **s2 is visible:** `ready: true`. It is in the course picker as "Years 3–4", opens from a saved course, syncs and
  counts in the daily goal like s4. `keypad: false` stays; firestore.rules and indexes unchanged.
- **Tests:** `sympy_s2_bank.py` 35 checks (3 new faults: an unlisted unit 14 change, a replacement without `replaces`,
  every unit 17–23 key E); `s2-bank.test.js` 39 (visible course, 23 units, replacements, strict units for the new
  kinds, time and chance forms, figure readings); `s2_ui.py` 192 (picker, start-up, daily goal, new typed forms, every
  s2 figure screenshot at 320 px light and dark); `course-layer.test.js`, `course_ui.py`, `s4_ui.py`,
  `figure_labels_ui.py`, `figures-2b4.test.js` and `y9_pixels_ui.py` updated for a third ready course (Year 9 still
  pixel-identical to main with the new chip switched off; the picker checked on its own). Local full run: 69 of 69 suites passed.
- **PR #34 review, last alts (no marker change):** the bare hour and "3 oclock" for 3:00; short forms of 1 h 40 min and
  2 h 25 min ("1 hour 40", "1h40m", "1 h 40 m", "1 hour and 40 min" …); "50/50", "fifty-fifty" and the like for an even
  chance; "not likely" for unlikely; "4 and a half", "four and a half" for 4.5 circles. `s2-bank.test.js` 40 (a new
  check of every new form, with "2:00" and "1 h 40 h" wrong); cross-check collisions 0. Local full run: 69 of 69 suites passed.
- **Docs:** `docs/s2-questions-review.md` (3a-3 sections, "Figure gaps (3a-3)", generated part for 23 units and the
  replacements), new `docs/marking-3a3.md`, `docs/courses-design.md` 3.3, README, CLAUDE.md, tests/README.

## 2026-12-13 — Phase 2b-4: ruler, jug, kitchen scale and symmetry lines (engine only) — PR #33, branch `feature/figures-2b4`
- **Three new figure types and dashed lines on a polygon** for `renderFig` (`docs/figures-2b4.md`). No question uses
  them yet; no question, ID, version or marking changes.
  - `ruler`: a centimetre ruler of 5–20 cm, with millimetre marks up to 14 cm, numbered every 1 cm, or every 2 or 5 cm
    when the numbers would come closer than 8 units (11–18 cm: every 2; 19–20 cm: every 5). Up to 2 objects as rounded
    bars above it, each end exactly on its mark with a dotted guide down; an object may start at any mark.
  - `jug`: a measuring jug with an even scale, numbered in mL or L outside the left wall, water in a light tint with
    an accent top line, a handle and a spout.
  - `dial`: a kitchen scale dial in g or kg, 0 at the top and max 330° round, numbers inside the ticks, a pointer that
    stops short of them, the unit under (or above) the centre.
  - `polygon` `sym`: dashed accent lines from a vertex or a side's midpoint to another, 10 units past both ends; the
    alt text describes each line and never says whether it is a line of symmetry or how many there are.
  - The alt text gives every reading (object marks, water level, pointer) and never a computed answer. Bad input draws
    nothing (24 cases).
- **Every existing figure unchanged:** all 372 (Year 9 questions and cards, the bank, Stage 4, Stage 2, fixtures `fxf`,
  `fxg`, `fxh`) drawn byte for byte as main draws them, with their alt text, in both layouts (new check).
- **Test-only fixture course `fxi`** (`tests/fixtures/fx-figures-2b4.js`, 16 questions, L1–L3, 4 multiple choice),
  written with its answers by `node tests/make-fx-figures-2b4.js --write`.
- **Tests:** new `tests/figures-2b4.test.js` (87 checks, 20 deliberate faults) and `tests/figures_2b4_ui.py` (60
  checks, 4 devices, light and dark); `figure_labels_ui.py` measures every `fxi` figure in both fonts. Both new suites
  are in `run-all.py`, and with `--live` they run as origin/main has them. Local full run: 69 of 69 suites passed.
- Docs: `docs/figures-2b4.md` (new), README, CLAUDE.md (the figure rule), tests/README.

## 2026-12-13 — Phase 3a-2: Stage 2 course, units 9–16 — PR #32, branch `feature/stage2-3a2`
- **Units 9–16 of the hidden `s2` course** (`docs/courses-design.md` 3.2): unit fractions on a number line, equivalent
  fractions and fractions above 1, length, grid maps, angles, shapes and their features (Part A, no perpendicular),
  combining and moving shapes, area. 176 more questions (352 in all), 8 L1 + 8 L2 + 6 L3 a unit, 3–4 Summary cards a
  unit. Every L3 is multiple choice with wrong options from real mistakes. No map example is copied; the ones that came
  close are listed in `docs/s2-questions-review.md`.
- **Units 1–8 unchanged**: every question, answer, option, key, hint and card byte-identical to main (new checks in
  `sympy_s2_bank.py` and `s2-bank.test.js`). The keys of units 1–8 are placed first, as before; units 9–16 balance the
  spread: A 18, B 21, C 19, D 21, E 17 across the 96 (units 9–16: A 11, B 10, C 8, D 9, E 10); rule 12–26 per letter.
- **New answer kinds in the generator**: fractions (3/4, 3 / 4), mixed numbers (only when the question asks; 7/4 gets
  "Give it as a mixed number."), lengths (35 cm, 35cm, 35, 35 centimetres, 2 m 45 cm), areas (12 cm², 12 cm2, 12
  squares, 12 square units, 12 square centimetres), grid cells (C4, c4, C 4), angle and shape words.
- **PR #32 review fixes** (all 176 new answers checked by hand by the owner):
  - **Strict units for s2** (marker change, opt-in, `docs/marking-3a2.md` for review): course setting
    `strictUnits: true`, s2 only. A typed length or area unit must be the answer's or an alt's, or the answer is wrong
    with "Check the unit." ("4 mm" for 4 cm, "300 m" for 300 cm, "10 m²" for 10 cm²); a bare number is marked as before.
    It turns 21 right-but-wrong-unit cases wrong, and a typed unit on any of 171 unitless answers. Year 9 and s4
    unchanged (marking-diff 5/5, the approved list unchanged).
  - Unit 13 L2 "A triangle has one right angle. Can it also have an obtuse angle?" (needs the triangle angle sum) is
    replaced by "Which angle is acute: a, b or c?" (answer c, an angle figure). No other question changed.
  - Owner's second round: "9 cm²" (and cm2, square centimetres, square centimeters) for "How many 1 cm squares cover
    it?" and "15 m²" (and m2, square metres, square meters) for the paving squares: 8 alts, in the student-forms check.
  - 82 new alts: fraction words in units 9–10 ("three quarters", "three-quarters", "a third"; 1/2 and "one-half" for
    "What is each piece called?"), US spellings of lengths and areas, "cm squared", "square cm", "sq cm" (and m), "2
    metres 45 centimetres", "half-turn" and "1/2 turn", "straight line". Cross-check collisions 0.
  - Strategy tags "Use the same-size whole", "Visualise" and "Count systematically" added (19 tags); 30 questions of
    units 10, 13 and 14 retagged from their stand-ins (the list is in `docs/s2-questions-review.md`).
- **Figures**: 33 new, existing types only: 4 number lines (fractions, mixed numbers), 2 fraction models, 6 grid maps,
  4 angle figures, 3 clocks, 2 regular polygons, 12 squares grids. The figure-type suites (2b, 2b-2, 2b-3) now check
  every s2 figure too. Questions that would need a ruler, lines of symmetry on a polygon, letters as shapes or two
  polygons in one figure are written without one and listed under "Figure gaps (3a-2)".
- `s2` stays `ready: false` and `keypad: false`. `content/s4.js`, the s4 version and Year 9 are unchanged.
- **Tests**: `sympy_s2_bank.py` 31/31 (2 new faults: a changed unit 2 hint, the answer printed on a number line;
  student forms with US spellings and a wrong unit); `s2-bank.test.js` 33/33 (strict units on both sides, fault: s2
  without the setting; new student forms); `s2_ui.py` 168/168 (16 cards, all 36 figures, new typed forms, the
  mixed-number reply, "Check the unit.", screenshots of every s2 figure at 320 px light and dark);
  `figures-2b2.test.js` 299/299 and `figures-2b3.test.js` 168/168 with s2; `figure_labels_ui.py` 77/77 (36 s2
  figures, both fonts); `marking-diff.test.js` 5/5.
- **Test results**: local 67/67 suites (after the review fixes too). Baseline on main b0e398c after the PR #31 merge: local 67/67, live 68/68 (the
  three s2 suites testing s2: 29/29, 28/28, 152/152).
- Docs: `docs/s2-questions-review.md` (units 9–16, figure gaps, the replaced question, retags), `docs/marking-3a2.md`
  (new), `docs/courses-design.md` 3.2 (strictUnits), README, CLAUDE.md (strictUnits rule), tests/README.

## 2026-12-13 — Phase 3a-1: Stage 2 course, units 1–8 — PR #31, branch `feature/stage2-3a1`
- **New course `s2`, "Years 3–4 Review"** (`docs/courses-design.md` Part 3), from the owner's Stage 2 content map
  (kept out of the repo). All 23 units are in the spec; units 1–8 (Number and algebra) are built: 176 questions
  (8 L1 + 8 L2 + 6 L3 a unit), 3–4 Summary cards a unit with a worked example and a common mistake. A practice set is
  6 L1 + 5 L2 + 4 L3. No map example is copied.
- **Every Level 3 question is multiple choice**: 5 different options built from real mistakes, one right, key A–E
  spread A 7, B 11, C 11, D 12, E 7 across the 48; the hint is a worked solution that ends with the right option.
- **Hidden** (`ready: false`): never offered, opened or synced; only the tests open it. The home card of a unit with a
  `part` shows its year ("Year 3", "Year 4"); Year 9 and s4 screens are unchanged (Year 9 pixels suite).
- **One source**: `tests/sympy_s2_bank.py --write` writes `content/s2.js`, its version in `COURSES` and the generated
  part of `docs/s2-questions-review.md`. It reuses the s4 helpers; `content/s4.js`, the s4 version and
  `docs/s4-questions-review.md` are byte-identical.
- **Numbers** of 4+ digits use a narrow no-break space (U+202F) so they never break over two lines. Typed forms 4307,
  4 307, 4,307, .7, $5.75 and 5.75 and the word variants are right. **No marking change** (no `docs/marking-3a1.md`).
- **Figures**: three number lines in unit 3 (existing type). No question lacks a figure it needs; no figure type gap.
- **Tests**: new `sympy_s2_bank.py` (28 checks, 8 deliberate faults), `s2-bank.test.js` (28 checks, 6 faults) and
  `s2_ui.py` (136 checks); `figure_labels_ui.py` checks the s2 number lines in both fonts; the three s2 suites use
  origin/main's copy with `--live`, like s4 (against today's live page each prints "nothing to check").
- **Test results**: local 67/67 suites (64 + 3 new). Baseline on main d16f799: local 64/64, live 65/65. `sympy_s4_bank.py` 31/31 with `content/s4.js` and `docs/s4-questions-review.md` unchanged.
- Docs: `docs/s2-questions-review.md` (new), `docs/courses-design.md` Part 3, README, tests/README, CLAUDE.md.
- **PR #31 review fixes** (no question text, answer, option or key changed; every ID unchanged):
  - `keypad: false` for s2: no maths keypad and no "Tip: you can also type …" line on its Practice and Review mistakes
    cards. Year 9 and s4 unchanged (`y9_pixels_ui.py`; new `s4_ui.py` check that the keypad is still there).
  - 8 comma forms for the two word answers with "thousand" ("twenty-three thousand, nine hundred and six").
  - 60 noun alts on 26 typed count questions ("1 marble", "1 marbles", "20 hundreds", "6 rows"). Cross-check
    collisions 0.
  - Strategy tags: "Number line", "Think about the remainder", "Scaling" and "Work step by step" added; 17 questions
    retagged (listed in the PR).
  - Unit 8 card "Scaling up": the mistake line now reads "Adding instead of multiplying: 12 apples are 3 groups of 4,
    so the cost is 3 × $3 = $9, not $3 + $8 = $11."
  - Tests: `s2-bank.test.js` 29 (comma and noun forms), `s2_ui.py` 152 (no keypad in Practice and Review mistakes),
    `s4_ui.py` 257 (the keypad is still there). Local run 67/67 suites; Year 9 pixels 25/25.

## 2026-12-12 — Phase 2b-3: grid maps, squares and side-by-side columns (engine only) — PR #30, branch `feature/figures-2b3`
- **Two new figure types and one column addition** for `renderFig` in `index.html`, for Stages 2 and 3
  (`docs/figures-2b3.md`):
  - `gridmap`: a grid map with cell references. Columns A, B, C… from the left along the bottom, rows 1, 2, 3… from
    the bottom up (stated in the alt text). 2 to 8 columns and rows, cells 30 to 40 units. Marks (a dot at the cell
    centre, the label in the cell or on a pointer), an optional route through cell centres (horizontal and vertical
    steps only, a ring at the start, an arrowhead at the end) and an optional compass above the top right corner (N,
    or N, E, S and W with `compassAll`).
  - `squares`: shapes on a unit-square grid, 2 to 12 squares each way, cells 18 to 30 units. Rows of `.` empty, `#`
    full and half cells `a`, `b`, `c`, `d` (the shaded corner: bottom-left, bottom-right, top-right, top-left). Up to
    3 shapes in the three cube tints, each with an optional label outside it; an optional dashed line on a grid line or
    the diagonal of a square grid; an optional key ("Each square is 1 cm²"). No area or count is printed or in the alt
    text, which describes each shape row by row in words.
  - `column` takes optional `vals2` and two `names`: two touching bars per category (the second series darker, `fbar2`)
    and a key above the plot. **Every existing column graph is drawn byte for byte as main draws it** (4 compared:
    3 in Stage 4, 1 in `fxf`; 0 changed).
  - Bad input (a 9-column map, a diagonal route step, a row of the wrong length, two shapes on one cell, `vals2`
    without `names`, and more) draws nothing.
- **No question changes.** Year 9 IDs, the s4 version and `content/s4.js`, the Year 9 pixels and the marking diff are
  unchanged. `f2grid` takes an optional line class (the default `fgl` draws exactly as before).
- **Fixture course** `fxh` (TEST-ONLY, `tests/fixtures/fx-figures-2b3.js`, added to `COURSES` by the tests only): 14
  questions in our own words: 4 grid map (a cell 2 to the right, a route length, a compass turn, the place in D2),
  7 squares (a 4 × 3 area, an area with a half square, lines of symmetry, which shape is the flip, the perimeter of
  4 squares, a cube-stack top view, the difference of two areas) and 3 side-by-side column (a category total, a
  difference, a series total). 2 HELPFUL and 12 REQUIRED. Every answer is worked out again by the test from the data.
- **Tests.** New `tests/figures-2b3.test.js` (data and drawing rules, 19 bad inputs, the answer not in the figure or
  its alt text, fixture answers, existing column graphs = main, 23 deliberate faults) and `tests/figures_2b3_ui.py`
  (320 px, iPhone, iPad and laptop, light and dark; cell sizes on screen; tint contrast; screenshots in
  `tests/output/figures-2b3/`, not committed). `tests/figure_labels_ui.py` measures every `fxh` figure in the page's
  font and in DejaVu Sans, with grid map label rules (8 units from every text and from the route, in the cell or on a
  pointer). Both new suites are in `tests/run-all.py`.
- **Docs.** `docs/figures-2b3.md` (new), `README.md`, `CLAUDE.md` (a Grid and square figures rule), `tests/README.md`.
- **After the review (PR #30):**
  - Shape tints: new `fsq1`–`fsq3` (40%, 60%, 82% accent), each at least 1.5 against the card in light and dark
    (1.69/2.27/3.20 light, 1.66/2.25/3.04 dark) and at least 1.1 apart; a single shape uses the strongest. The cube
    tints are unchanged.
  - Grid maps: each mark's own cell lightly shaded (`fgmc`, 1.37 light / 1.35 dark against the card), under the grid
    lines and the route.
  - Shape labels at least 4 units from every shape outline (closest 7.0 in both fonts).
  - The squares alt text says "half squares" only when there are some, and names the shading only for 2 or 3 shapes.
  - Tests: figures-2b3.test.js 148/148 (29 deliberate faults); figures_2b3_ui.py 84/84 (contrast thresholds 1.5 for
    shape tints, 1.3 for mark cells); figure_labels_ui.py 73/73 (shape label to outline, both fonts).
- **Test results (local, 2026-12-12):** 64 of 64 suites passed (main before this branch: 62 of 62 local, 63 of 63
  live). figures-2b3 140/140, figures_2b3_ui 68/68, figure_labels_ui 71/71 (both fonts), Year 9 ID snapshot 10/10,
  marking diff 5/5, Year 9 pixels 25/25, privacy 98/98.

## 2026-12-12 — s4 ID check passes after a merge — PR #29, branch `fix/s4-id-check-after-merge`
- **Test-only fix** (no app or content change). `tests/s4-bank.test.js` required the 10 replaced questions' old IDs to
  be on main, so since the merge of PR #28 it failed on main itself (31/32, also in `--live`). Now, for every
  replacement listed old → new in `docs/s4-questions-review.md`: the old ID is not in the app, the new ID is, and main's
  `content/s4.js` holds the old ID (before the merge) or the new one (after it), never neither. "Every ID equals main's
  `content/s4.js` but the listed replacements" is unchanged.
- **`S4_BASE_REF`**: an optional environment variable for the ref the test reads `content/s4.js` from (default
  origin/main, then main).
- **3 new deliberate faults:** a listed old ID still in the app; a listed new ID missing from the app; a listed pair
  with neither ID in main's `content/s4.js`.
- **Test results (local, 2026-12-12):** s4-bank 35/35 with `S4_BASE_REF=d6aeea8` (main before PR #28: 10 old IDs
  on it) and 35/35 with the default (main after it: 10 new IDs); full local suite 62 of 62 suites passed (main
  before this fix: 61 of 62, s4-bank 31/32).

## 2026-12-12 — Phase 2c: s4 questions use the new figures and answer types — PR #28, branch `feature/s4-retrofit-2c`
- **60 s4 questions changed** (all in `tests/sympy_s4_bank.py`, written with `--write`); each is listed with its old
  and new text, answer and alts, answer type and figure in the new generated section "Phase 2c changes" of
  `docs/s4-questions-review.md`. Per unit: Unit 2: 11, Unit 3: 1, Unit 7: 2, Unit 8: 2, Unit 9: 12, Unit 10: 10,
  Unit 12: 8, Unit 14: 2, Unit 15: 8, Unit 18: 4. Counts stay 8 L1 + 8 L2 + 6 L3 per unit (396).
  - Answer types (docs/marking-2a.md): `mixed: true` on 2/3 ÷ 4/9 (now "Give your answer as a mixed number");
    `simplest: true` on the 7 fraction questions that say "simplest form"; `kind: "word"` with an accept list on 5
    new questions (categorical, continuous, discrete numerical, isosceles, rhombus).
  - Figures (the Phase 2b types): `rectilinear` (Unit 7), `polygon` kites with diagonals (Unit 8), `parallel` and
    `angpoint` (Unit 9), `dotplot`, `column` and `sector` (Unit 10), `circle` (Unit 12), `line` distance–time graphs
    (Unit 14), `polygon` with angle arcs (Unit 15), `tree`, `twoway` and `venn` (Unit 18). Data figures that hold the
    data are REQUIRED (the words do not repeat their numbers); every other figure is HELPFUL.
- **IDs.** A reworded question keeps its ID (`idq` holds the old text). 10 questions were replaced and have new IDs:
  `s4-0yje4yt` → `s4-04mpawt`, `s4-1o2mihe` → `s4-1aw1moy`, `s4-1tt4ewr` → `s4-1xaaxtl`, `s4-1j2as5r` → `s4-0yivmfa`,
  `s4-05p16gd` → `s4-0tabuzc` (Unit 10); `s4-1x00zw2` → `s4-1t0ai0u` (Unit 14); `s4-0yxxopl` → `s4-13ac0zb`,
  `s4-0go1s2f` → `s4-17ra9np` (Unit 15); `s4-08ygok8` → `s4-0qaqtv9`, `s4-1erkvie` → `s4-04j1vph` (Unit 18). Saved
  progress that still holds a removed ID is ignored by the mistakes book and Review (unchanged code; now tested).
- **Engine (2b-2 code only).** `polygon` gets `diags: [[i, j, label]]`: diagonals, each label on a dimension line
  outside the shape, as the Year 9 quadrilaterals and the s4 rhombus do (docs/figures-2b2.md, decision 15). No Year 9
  figure uses it.
- **Tests.** `sympy_s4_bank.py`: Phase 2c checks (word answers, mixed and simplest only on fractions, simplest exactly
  where the question says so, REQUIRED data figures, idq or replaces) and 123 student forms through `markAnswer`.
  `s4-bank.test.js`: every ID equals main's but the listed replacements; the Phase 2b types. `figures-2b2.test.js`:
  diagonals join their vertices, labels in mixed units checked to scale; 2 new faults. `s4_ui.py`: every Phase 2c
  figure in a practice set, the new answer types typed in the browser, saved progress with removed IDs (and a fault).
- **No Year 9 change:** the ID snapshot, the marking diff and the Year 9 pixel check are unchanged.
- **Fix round (owner's review of PR #28, 2026-12-12):**
  - **Wide fonts.** The app's labels use system fonts, so on Linux, iPhone or iPad they can be wider than in Segoe UI
    (DejaVu Sans: up to 1.29 times the canvas's estimate). Every Phase 2b figure and every figure of a course other
    than Year 9 is now placed and sized for labels 1.3 times the estimate (1.2 for digits alone): `FIG_WIDE` in
    `renderFig` (docs/figures-2b.md section 1). Year 9 figures are unchanged (pixel check 25/25).
  - **Column graphs:** category names at least 8 units apart for any name: wider slots, else every second name on a
    second row. `s4-1xaaxtl` (Apples, Bananas, Pears, Grapes) and fixture 4 (six colours) now have two rows;
    `s4-0yivmfa` and fixture 3, which already fit, are pixel-identical (their SVG compared with main's engine).
  - **Trees:** the viewBox holds every end label ("HHH" …) with room to spare (`s4-1uo8xtq`).
  - **Parallel lines:** angle labels placed for a wide font, and the lines further apart for long labels, so the
    transversal no longer runs through "(x + 20)°" (`s4-0fhl9rn`) or "(3x + 20)°" (`s4-0z1dqzv`).
  - The wider-font run also found, and this round fixes: "No sport" on its column lines in the two-way table
    `s4-0qaqtv9` (columns sized for a wide font), sector names outside the 300-unit width (smaller radius when
    needed), and s4 grid point labels, a Venn label and a right-triangle label (placed by the wide estimate).
  - **Marking: `form`** (docs/marking-2a.md, s4 only): `form: "fraction"` on the 9 s4 questions that say "as a
    fraction" (a decimal of the right value gets "Give it as a fraction."), `form: "mixed"` on 2/3 ÷ 4/9 ("3/2" or
    "1.5" gets "Give it as a mixed number."; "1 1/2", "1½", "1 and 1/2", "1 2/4" right). Neither reply is a mistake;
    the first try is used. Their decimal alts and the alts 3/2 and 1.5 are gone. No ID changes; 5 more questions
    are listed in the Phase 2c section (2/5 + 1/3, 5/6 − 1/4, the recipe, 1/2 + 2/3 × 3/8, the product to 1 − 1/10).
  - **Wording:** "an 8 m by 6 m rectangle" (`s4-01nek3h`, ID kept with `idq`).
  - **Tests:** `figure_labels_ui.py` measures every s4 and fixture figure (text inside the viewBox, tree end labels,
    column names 8 apart, transversal clearance) twice, in the page's font and in DejaVu Sans (font checked as loaded
    and wider), with 2 new faults (the old column spacing, the old tree viewBox). `marking-2a.test.js`: the form
    rules, the practice-flow replies and 2 faults. `sympy_s4_bank.py`: form "fraction" exactly on the "as a fraction"
    questions, no decimal alt; 123 student forms. `s4_ui.py`: "0.45", "3/2" and "1.5" typed at every size, the reply
    inside the card, no dispute link, no mistake.
- **Test results (local, 2026-12-12): 62 of 62 suites passed**, among them sympy_s4_bank 31/31, s4-bank 32/32,
  s4_ui 249/249, marking-2a 209/209, figures-2b 176/176, figures-2b2 264/264, figure_labels_ui 63/63 (both fonts),
  Year 9 ID snapshot 10/10, marking diff 5/5, Year 9 pixels 25/25, privacy scan 98/98.**

## 2026-12-12 — Phase 2b-2: geometry and number figures (engine only) — PR #27, branch `feature/figures-2b2`
- **Ten new figure types for `renderFig`** (`index.html`; formats, drawing and accuracy rules and decisions in
  `docs/figures-2b2.md`):
  - `numberline`: whole numbers, negatives, fractions, mixed numbers or decimals; points, arrows, jumps and "?";
  - `clock`: an analogue face with minute marks and both hands;
  - `fraction`: bars, circles and grids (hundredths), one or more models;
  - `circle`: centre, radius, diameter, chords, an arc, a sector with its angle, named points;
  - `polygon`: any polygon or a regular one, with side labels, equal-side ticks, parallel arrows, angle arcs,
    right-angle marks and an exterior angle;
  - `parallel`: two parallel lines and a transversal, angles at any of the 8 positions;
  - `angpoint`: angles at a point, vertically opposite angles, angles on a straight line;
  - `rectilinear`: L-, U- and step shapes with side labels, "?" and a dashed split line;
  - `cubes`: unit-cube stacks in isometric view from a height map;
  - `net`: nets of a cube, rectangular prism, triangular prism and square pyramid, with dashed fold lines.

  All are SVG, light and dark, inside the viewBox, at most 300 units wide, with an alt text. Labels are 16 units and
  tick numbers 15, under the label rules 5.9, 5.11 and 5.12 and the 2b-1 rules. The answer is never in a figure or its
  alt text. A clock's alt text names where the hands point, never the time. A number line's alt text places marks
  against the ticks.
- **No question changes.** The Year 9 ID snapshot, the s4 version (35fd044df8), `content/s4.js`, the Year 9 pixel check
  and the marking diff are unchanged. The figures are used only by the TEST-ONLY fixture course
  `tests/fixtures/fx-figures-2b2.js` (30 questions, 2 to 4 per type, the busiest allowed cases included). Its
  answers can be checked by hand: see the table in `docs/figures-2b2.md`.
- **The canvas is unchanged.** The new types use the 2b-1 helpers. There is new CSS only for clock hands, a highlighted
  arc, fraction parts, net faces and three cube-face tints.
- **Fixes from the owner's review of PR #27** (2026-12-12):
  - **Parallel arrows point the same way on every side of one group.** They followed the side order, so in fixtures
    13 (hexagon: AB ">" but ED "<"), 14 (trapezium) and 15 (parallelogram: AB ">" but DC "<", BC up but DA down) the
    pairs pointed opposite ways. Now every arrow of a group points the way of the group's first side. The
    parallel-lines type already did this and is now checked too.
  - **U-shape notch labels at different heights.** In fixture 23 the inner sides' "?" and "4 cm" sat side by side on one
    line and read as "? 4 cm". Labels on sides that face each other across a gap now go in last, at different heights:
    each nearer its own side, at least 8 units from every other label (12 when there is room), and at least 8 apart
    along the sides; if no pair fits, one goes outside on a pointer. Now "4 cm" sits near the top of its side and "?"
    at the middle.
  - Only the 2b-2 polygon and rectilinear code changed (`f2sides`, new). The shared `sideLabel` and every Year 9 and s4
    figure are unchanged (Year 9 pixel check identical to main).
- **Docs.**
  - `docs/figures-2b2.md` (new), `README.md`, `CLAUDE.md` (a Geometry and number figures rule) and `tests/README.md`.
  - After the review: `docs/figures-2b2.md` (arrow direction, facing labels, decisions 13 and 14, tests),
    `CLAUDE.md` (the same two rules in Geometry and number figures) and `tests/README.md`.
  - In docs/s4-questions-review.md's hand-written "Deferred to Phase 2" table, the L-shape, kite, parallel lines,
    angles at a point (and clock), circle and sector, and polygon angle rows say "Engine ready, used in 2c".
- **Tests.** New: `tests/figures-2b2.test.js`, 232/232 with 32 deliberate faults, all caught. After the review it
  also checks that the arrow heads of one parallel group point the same way (within 1°), and that side labels are at
  least 8 units apart, each nearer its own side, with facing labels at least 8 apart along the sides. New faults: the
  old arrow direction in fixtures 13, 14 and 15, opposite arrows on parallel lines, and the old notch-label placement.
  On the old placement the labels were about 19 units apart and each already nearer its own side, so only the facing
  rule catches it. It folds every net in 3D
  and works out every fixture answer again from the data. `tests/figures_2b2_ui.py` passes 68/68 on 4 devices in light
  and dark, with screenshots in `tests/output/figures-2b2/` (not committed). `tests/figure_labels_ui.py` now also
  measures every fixture figure and the Practice-card marks at 320 and 390 px. After the review it also checks the
  same side-label rules with browser font metrics, with a copy of the U-shape at the old placement as a fault (35/35). Both new suites are in
  `run-all.py`. Full local run: **62 of 62 suites passed**. The Year 9 ID snapshot (10/10), Year 9 pixels identical to
  main (25/25), the marking diff equal to the approved list (5/5), and `content/s4.js` and its version are unchanged.

## 2026-12-12 — Stable Year 9 pixel check — PR #26, branch `fix/y9-pixels-ready`
- **`tests/y9_pixels_ui.py` waits for a ready state, not a fixed time.** It waited 700 ms after loading, so on the live
  site it sometimes took the screenshot before Firebase had drawn the sign-in area (PR #25's live run: one mismatch in
  the top strip, y 12–48, of the 320 px light practice page; 4 reruns passed). Now, on both pages being compared, each
  screenshot waits for `document.fonts.ready`, for Firebase to report the signed-out state with the "Sign in" button
  drawn (or for Firebase to have failed to load), and then for two drawn frames. The fixed waits are kept only as upper
  limits (10 s after loading, 3 s after each screen); a new 25th check fails if one is reached.
- **A retake only for 1-level anti-aliasing noise.** The first of the 5 live runs below still failed once, after the
  ready state: 40 pixels at the rounded corners of the top-bar buttons (rows 12 and 48 of the iPhone dark Me page),
  each off by 1 colour level, the same strip as in PR #25. It is Chromium drawing the same page slightly differently
  between loads, not a timing problem: 44 repeat screenshots of one page all matched, so it is rare (about 1 in 100
  comparisons). Now, when every differing pixel is off by at most 1 level, both pages are screenshot again in fresh tabs
  (up to 2 more times); a pair still passes only on an exact match, and the line says when a retake was needed. Any
  larger difference fails at once. Checked by hand with two faults in main's copy (scratch, not committed): a 1-level
  background change fails after 3 tries; a 10-level one fails with no retake.
- **No app change.** `index.html` and every other suite are unchanged.
- **Tests:** full local run before the change 60/60 (main e102cf6). After: local 60/60 (pixel suite 25/25);
  `y9_pixels_ui.py` against the live site 5 times in a row (the URL `--live` uses): 25/25 every time, no retake needed.
  The first try, with the ready state only, gave 24/25 (the corner noise above), which led to the retake rule.

## 2026-12-11 — Phase 2b-1: data and graph figures (engine only) — PR #25, branch `feature/figures-2b1`
- **Eight new figure types for `renderFig`** (`index.html`; formats, drawing rules and decisions in `docs/figures-2b.md`):
  - `dotplot`, `column` and `picture`;
  - `sector` (pie chart);
  - `line` (one or two series, for distance–time graphs too);
  - `tree` (1–3 stages, 2–3 branches);
  - `twoway` (two-way table with totals);
  - `venn` (2 or 3 circles, shading for 2).

  All are SVG, light and dark, with an alt text that gives the data. Every value is on a tick, a grid line, a half
  symbol or a grid crossing; column and picture axes start at 0. Labels are 16 units and tick numbers 15. Each figure
  is at most 300 units wide.
- **No question changes.** The Year 9 ID snapshot, the s4 version (35fd044df8), `content/s4.js` and the Year 9 pixel
  check are unchanged, and the marking diff shows no new change. The figures are used only by the TEST-ONLY fixture
  course `tests/fixtures/fx-figures-2b.js`, which has 19 questions with at least 2 per type, the busiest allowed cases
  included.
- **The figure canvas gained three options that leave existing figures unchanged:**
  - `circle`;
  - attributes on `poly`;
  - a font size on `sideLabel`.
- **docs/s4-questions-review.md:**
  - The "Deferred to Phase 2" table moved above the generated part and is now hand-written; `sympy_s4_bank.py` no
    longer writes it.
  - Dot plot, column and sector graphs (Unit 10), the distance–time graph (Unit 14), and tree diagrams and two-way
    tables (Unit 18) are marked "engine ready, used in 2c".
- **Tests:**
  - `figures-2b.test.js` checks every rule in docs/figures-2b.md section 3 on the data and on the drawn SVG, with 14
    deliberate faults.
  - `figures_2b_ui.py` checks the fixture course on 4 devices, light and dark, and saves screenshots to
    `tests/output/figures-2b/`, which are not committed.
  - `figure_labels_ui.py` now also measures every fixture figure: overlaps, lines, bars, dots and symbols, and
    tree-label ownership.
  - Both new suites are in `run-all.py`.
  - Owner's review of PR #25, on the same branch:
    - **Tree labels.** Between two groups of ends from different points there is now 18 units more for each stage
      back to where their paths split, so labels of neighbouring branches no longer stack ("1/2" over "1/2" was 3.8
      units apart). The closest two branch labels are now 17.8 units apart by the canvas's estimate and 18.3 by the
      browser's font metrics.
    - **New rule.** Any two branch labels are at least 8 units apart. It is checked in `figures-2b.test.js` (with a
      deliberate fault: the old spacing) and in `figure_labels_ui.py` (with the browser's font metrics).
    - **Alt texts.**
      - Sector: each value as given, and the % with `pct`; no computed angle.
      - Venn shading: in words only ("Everything outside circle A is shaded."), never in set notation.
      - Tree: every path from the start to an end.
    - **New check.** The answer is never in the alt text, unless it is a value given in the figure's data. It has
      deliberate faults for sector angles back in the alt text and for Venn shading in set notation.
  - Two existing tests changed after PR #24 merged:
    - `marking-diff.test.js` called an entry "stale" when it was no longer a difference from main. Now that the 111
      changes are on main, that flagged them all. An entry is now stale when this page no longer gives its approved
      result; a deliberately broken "degrees" unit is still caught.
    - `wording-step0.test.js` expected `{t: "venn"}` to draw nothing, as a type not built yet. A data figure without
      its required fields still draws nothing, and the test message now says so.
- **Test results:** see the PR.

## 2026-12-11 — Phase 2a: marking fixes and new answer types — PR #24, branch `feature/marking-2a`
- **Marking fixes for every course** (`markAnswer` in `index.html`; plan and decisions in `docs/marking-2a.md`): the
  letters of a monomial in any order (15yx = 15xy, 6ba(2a+3b) = 6ab(2a+3b), A/(1+tr) = A/(1+rt)); primes and prime
  powers multiplied in any order, with ×, *, · or nothing between them (3²×2³ = 2³·3² = 2^3 3^2); π products and
  quotients (10×π = 10*π = π×10 = π10 = 10π, 9π/2 = 4.5π, 60+9π/2 = 60+4.5π); `°C`, `degrees` and `ha` added to the
  units stripped after a number (km/h, m/s, mL, m³, units and units² were already stripped and are now tested). The
  words "or" and "by" and the units cm, mm, km, kg, mL, ha are never reordered ("3 ro 4" stays wrong), and three
  letters in a row are kept (names like PQR). Nothing is expanded or worked out, so "Factorise", "Expand", a stated
  rounding and "x = …" vs "y = …" decide as before.
- **New answer types, set by a field on the question** (a question without one is marked as before): `mixed: true`
  ("1 1/2", "1½", "1 and 1/2" = 3/2; "21/2" is still 21/2); `simplest: true` (an equal fraction or ratio not in
  simplest form gets "Correct value, but give it in simplest form.", not a mistake); `kind: "word"` with `accept`
  (case, spaces and a final full stop ignored; a plural only when listed as "word(s)"); `kind: "time"` ("h.mm" read as
  "h:mm": "8:35 pm" = "8:35pm" = "8.35 pm" = "20:35" = "20.35", "10.30" = "10:30"; when the answer has am/pm, "8:35" or
  "8.35" gets "Add am or pm.", not a mistake, first try used, and "8:35 am" stays wrong; outside time questions "8.35"
  is still a decimal); `mc` (5 options, `a` "A"–"E"):
  five tap buttons, at least 44 px, letter A–E with the option text beside it, no text box; the first tap is the
  answer, with the typed-answer rules for the goal and the mistakes book (first try, no hint); the hint is open
  before the tap; no "I think my answer is right"; keys A–E; screen readers read "A: 21" in a group named by the
  question. No question uses the new fields yet (retrofits come in Phase 2c).
- **Year 9 safety:** "marking diff = 0" is now "marking diff = the approved list". `marking-diff.test.js` runs every
  Year 9 Practice and assessment question (699) with its stored answer, alts, the cross-check inputs and the Phase 2a
  student forms (letter orders, factor orders, π forms, mixed numbers, units): 111 inputs are marked differently from
  main, all wrong → right, listed in `tests/marking-changes-2a.json` and in `docs/marking-2a.md` for review (48 a
  number with "degrees", 38 π forms, 23 letter orders, 2 with the dot sign). The test fails on a change from right
  to wrong, an unlisted change, or a stale entry. The Year 9 ID snapshot is unchanged, and Year 9's home, a practice
  set and Me are pixel-identical to main.
- **Stage 4:** `sympy_s4_bank.py` no longer adds the letter-order and prime-factor-order alts (345 → 301 alts); the
  bracket forms stay. The student-form checks still pass, with 8 more (2^3 3^2, 3²2³, 10×π, π10, 60+9π/2 and 9π/2+60
  accepted; 2^33^2 and 60+9π rejected). Questions and IDs unchanged; `content/s4.js` and its version change.
- **Tests:** `marking-2a.test.js` (new, 175 checks: every rule with right and wrong forms, the multiple-choice
  flow on a stub page, and 6 deliberate faults: mixed numbers off, simplest not enforced, word synonyms ignored, time
  am/pm ignored, a second MC tap counted, an MC answer accepted from the text box). `marking_2a_ui.py` (new,
  106 browser checks with the TEST-ONLY fixture course `tests/fixtures/fx-marking.js` at 320 px, iPhone, iPad and
  laptop, light and dark). `y9_pixels_ui.py` (new, 24 pixel comparisons). `.gitignore` allows
  `tests/marking-changes-2a.json`.
- **Test results:** baseline on main before the branch: local 55/55 and `--live` 56/56 suites (the two emulator
  suites re-run on their own after a port clash from running both at once). On the branch: local `run-all.py` 58/58
  suites; `--live` (the live page is main, before this PR) 59/59: the new 2a suites report "nothing to check" on
  main, the marking diff is 0 there, and the Year 9 pixel check passes.
- **Owner fix on PR #24 (time answers):** "h.mm" read as "h:mm" in `kind: "time"` questions, and the "Add am or pm."
  nudge (`'ampm'`). After the fix: local `run-all.py` 58/58 suites; the marking diff is still the same 111 approved
  Year 9 changes and no new one.

## 2026-12-11 — Phase 1b: Stage 4 Year 8 units and the ability-test link — PR #23, branch `feature/s4-year8`
- **Eight Year 8 units in "Years 7–8 Review" (`s4`):** 11 Pythagoras' theorem (MA4-PYT-C-01), 12 Circles (MA4-LEN-C-01,
  MA4-ARE-C-01), 13 Volume (MA4-VOL-C-01), 14 Ratios and rates (MA4-RAT-C-01), 15 Properties of geometrical figures
  (MA4-GEO-C-01), 16 Data analysis (MA4-DAT-C-02), 17 Linear relationships (MA4-LIN-C-01), 18 Probability
  (MA4-PRO-C-01), each `year: 8`, 8 L1 + 8 L2 + 6 L3 (176 new questions, 396 in all), a hint on every question, a
  strategy tag on every L2 and L3 question, 4 Summary cards a unit. The s4 home shows "Year 7" over units 1–10 and
  "Year 8" over units 11–18. Own wording and numbers; no syllabus or textbook text.
- **Answer forms (no change to `isCorrect`):** exact answers "in terms of π" ("10π", "100−25π"; alts "10pi" and with
  the unit); answers rounded to a stated precision ("correct to 1 decimal place", "to the nearest metre"), stored with
  exactly that many places; ratios in simplest form ("3:4", also typed "3 : 4"); probabilities as fractions or
  decimals. Inventory, with a Year 9 example of each, in `docs/s4-questions-review.md`. New checks: every rounded
  answer's question states its precision once and no other question asks for rounding; every π answer's question says
  "in terms of π" and no other does; a rounded answer with π is the same with π = 3.14, or the question says to use
  the π key (one question does).
- **Figures (existing types only):** right triangles (`rtri`), solids (`cyl`, `box`, `cube`, `triprism`), composite
  shapes (`comp` `semi` and `hole`), coordinate grids (numbered only for a length, area or perimeter; a sketch when
  the answer is a coordinate) and tables; 34 figures in the Year 8 units, 57 in s4. Deferred to Phase 2 (list in the
  review doc): circle and sector figures, a distance–time graph, polygon and kite angle figures, word answers for
  triangle and quadrilateral types, surd answers, probability as a percentage, plotting by tapping, and more.
- **Year 7 figure fix (from the new label check):** the rhombus `s4-00uey64` had "10 cm" nearer the other diagonal
  than its own; its diagonal labels are now on dimension lines outside, as in Year 9 (data only; question and ID kept).
- **Ability test link (decision 7):** `S4_LINK` in `index.html` (written by `sympy_s4_bank.py --write` from its
  `Y9_TO_S4`) maps each Year 9 chapter except 10 and 20 to s4 units. In "Your study plan", a chapter rated Weak or
  Developing keeps its Year 8 textbook pointer and gets one button per mapped unit, "Practise in Years 7–8: Unit N
  Title". It switches to s4 with the normal `switchCourse` ("Loading…", or "Could not load Years 7–8 …" and Year 9
  stays open) and opens the unit. The ability test results stay in Year 9, unchanged; the Parent view is unchanged.
- **Tests:** `sympy_s4_bank.py` 26 checks (counts 18 × 22 = 396, units and years, the wording checks above, the map,
  `S4_LINK` equal to the `--write` output, 57 typed student forms including 10π, 10pi, 100−25π, 31.4 accepted and
  31.42 rejected for 1 decimal place, 3:4 and 3 : 4, 0.25 and 1/4, "25%" rejected; 1108 typical wrong answers
  rejected; faults: a wrong answer, a missing hint, a wrong level count, a map entry pointing at a missing unit, a stale
  version, the added alts removed). `s4-bank.test.js` 29 checks (adds the Year 7 IDs unchanged from main's
  `content/s4.js`, the map against the real units and titles, the right-triangle, solid, composite and grid figures as
  drawn and to scale, and the map fault). `s4_ui.py` 208 browser checks (adds the "Year 7" / "Year 8" headings and 18
  cards, a Year 8 practice set and figures at 320 px, light and dark, and the study plan buttons: a made-up result
  with Weak Ch 2 and Developing Ch 16 shows 6 buttons, tapping one opens that unit, switching back shows Year 9 and the
  same plan, a failed load shows the error). `figure_labels_ui.py` now measures every s4 figure with the Year 9 label
  rules. `course-layer.test.js`: the s4 start-up check counts any number of units (Year 7, then Year 8).
  `run-all.py --live`: the three Stage 4 suites run as origin/main has them (a copy in `tests/output/main-tree`), since
  the live page is origin/main's.
- **Year 9 unchanged:** ID snapshot and marking diff = 0 pass untouched.
- **Test results:** local `run-all.py` 55/55 suites. `--live` (the live page is main, before this PR) 55/56: the
  new s4 check in `figure_labels_ui.py` fails on the live Year 7 rhombus `s4-00uey64`, the problem this PR fixes; the
  three Stage 4 suites pass as origin/main's copies (24/24, 20/20, 144/144).

## 2026-12-10 — Phase 1a: Stage 4 course, Year 7 units — PR #22, branch `feature/s4-year7`
- **New course offered: "Years 7–8 Review" (`s4`, short "Years 7–8").** Home shows a picker (Year 9, Years 7–8). The
  s4 home has a "Year 7" heading over its 10 unit cards (Year 8 comes in Phase 1b); Year 9's home has no heading and is
  unchanged. Units, in order: Integers, Fractions and decimals, Percentages, Algebraic expressions, Equations, Primes,
  roots and indices, Perimeter, Area, Angle relationships, Data and graphs (outcomes MA4-INT-C-01 … MA4-DAT-C-01; every
  unit `year: 7`). Each unit has 8 L1, 8 L2 and 6 L3 questions (220 in all), each with a hint, a strategy tag on every
  L2 and L3 question (from the 16 tags), and 3 or 4 Summary cards (the idea, a worked example, a common mistake). A
  practice set is 6 L1 + 5 L2 + 4 L3, labelled "Level 1/2/3". Own wording and numbers throughout; no syllabus or
  textbook text.
- **Single source:** `tests/sympy_s4_bank.py`. Every answer and alt is made from a value sympy computes from the
  question's numbers and parsed back to that value; 614 typical wrong answers are checked as rejected by the app's
  marking. `--write` writes `content/s4.js`, the s4 `version` in `COURSES` and the generated part of
  `docs/s4-questions-review.md` (every question in a table, and the list deferred to Phase 2).
- **Answer forms and figures:** only forms the marking accepts today and only existing figure types (`quad`, `tri`,
  `angles`, `stemleaf`, `freqtable`; 23 figures). Inventory in `docs/s4-questions-review.md`. Not supported, so left
  out and listed for Phase 2: mixed numbers, recurring-decimal dot notation, word answers (data types are asked as
  "how many of these are …"), kite, L-shape, parallel-lines, angles-at-a-point, dot plot, column and sector graph figures.
- **App changes (small):** the s4 registry entry (ready, titles, version); a year heading on home only when units have a
  `year`; the gallery labels a figure with the course's level label (Year 9 still "Section A"). The nav title is
  "Years 7–8": "Years 7–8 Review" pushed the sign-in button off screen at 390 px.
- **Tests:** new `s4-bank.test.js` (24 checks: counts, IDs unique / "s4-" / not Year 9 / equal to the review list,
  marking, cross-check collisions per unit and level = 0, hints, strategy tags, cards, practice set, every figure as
  drawn; faults: a wrong answer, a missing hint, a wrong level count), `sympy_s4_bank.py` (17 checks with the faults
  a wrong answer, a missing hint, a wrong level count and a stale version) and `s4_ui.py` (136 browser checks at
  320 px, iPhone, iPad and laptop, light and dark, signed out and signed in with a fake Firebase: s4 progress only in
  `users/{uid}/courses/s4`, the daily goal counting answers from both courses). `course-layer.test.js` and
  `course_ui.py`: the Phase 0b "one ready course" checks now switch s4 off in their test copy only; new checks for
  the real registry (both ready, the picker, `courseCurrent` s4 opening the course). `feature_ui.py`: the Review
  mistakes chip count no longer counts the course picker's chips (they share the `rv-chip` style).
  `course-layer.test.js` with `--live` reads the content files from `origin/main` (the live page's), not the branch.
- **More correct forms accepted (Stage 4 only; `isCorrect` unchanged, Year 9 marking diff = 0).** `sympy_s4_bank.py`
  now adds alts automatically, each parsed back by sympy: prime factors in every order with ×, * or · (and ² or ^2);
  every letter order in a monomial, number first (15yx, 6ba(2a+3b)); and for "Write an expression" questions that do
  not say "simplified", the equal bracketed forms (100−(2x+3y) for the change question). 46 alts on 5 questions.
- **Wording (IDs change; nothing is saved for s4 yet):** "Work out 2/3 ÷ 4/9. Give your answer as a fraction." now
  says "… as an improper fraction or a decimal." (`s4-1qlclbt` → `s4-14brblm`); the perimeter-24 rectangles question
  adds "A square counts as a rectangle." (`s4-14ut086` → `s4-0h5a2w0`). A check fails if a question with an answer
  greater than 1 asks for "a fraction".
- **Home greeting** uses the course word: "Tap a unit to review and practise." in s4; Year 9 unchanged.
- **Tests:** `sympy_s4_bank.py` 20 checks (was 17): 30 typed student forms marked as expected by the app's
  `isCorrect` (other factor and letter orders and the bracketed form accepted; "1 1/2", a non-index product and an
  expanded form where factorising was not asked rejected), the wording rule, and a fifth deliberate fault (the added
  alts removed: the student-form check fails). `s4_ui.py` 144 checks (was 136): the greeting in both courses. Year 9 ID snapshot and marking
  diff = 0 unchanged.

## 2026-12-10 — Phase 0b: course layer (no visible change for Year 9) — PR #21, branch `feature/course-layer`
- **Course registry** (`COURSES` in `index.html`, `docs/courses-design.md` 2.12): `y9` inline and ready; `s4` in the
  new `content/s4.js` (a stub with no units), `ready: false`. Only ready courses are offered; with one there is no
  picker, so the home page, title, practice sets, Me panel and Parent view are exactly as on `main` (screenshots at
  320 px light and dark, and string checks, identical). A course file is loaded only when chosen ("Loading…", an error
  message if it fails), with `?v=` its content hash. Practice set, level names, question labels, "chapters" / "units",
  the ability test card and the review notes come from the current course.
- **Data:** each course in `users/{uid}/courses/{courseId}` (only the eight course fields, `schema`, `updatedAt`); the
  account document keeps the daily goal fields (one goal for all courses), `courseIds`, `lastCourse` and the Year 9
  legacy copy (dual write). Every write is one batch. **Migration at every sign-in** (2.2): legacy fields and the
  course document merged, local data merged when it changed, one batch; the merged marker is set only after the batch
  succeeds; nothing deleted. Signed out, another course uses its own `<course>…` keys; the `y9…` keys are unchanged.
- **Display name written after the sign-in read** (was before): in the emulator a read made while that write was
  pending returned only the display name, which emptied the merged progress. `main` has the old order.
- **Rules:** one added rule: a linked parent may `get` and `list` `users/{uid}/courses/{courseId}`. Existing rules
  unchanged. **Index exemptions:** new `firestore.indexes.json` (9 `users` and 7 `courses` map/array fields; `parentEmails`
  still indexed). **Deployed 2026-12-10 15:48 (Sydney)** on the owner's say-so (decision 14), from this branch:
  `firebase deploy --only firestore:rules,firestore:indexes --project maths-y9y10` with a local `firebase.json` that
  names both files; no index deletion was offered (none were deployed before). `firebase firestore:indexes` then listed
  the 16 field overrides of the file, no exemption for `parentEmails` and no composite index.
- **Fix: no cloud write before a successful sync (a data-loss bug that `main` also has).** If the sign-in read failed
  (offline, a flaky network), the app kept its signed-out state and the next save replaced the cloud course document
  and the legacy fields with it: one answer could wipe a student's cloud progress; the same in `switchCourse`. Now a
  per-user, per-course synced state is set only when the read succeeded. Until then saves go to localStorage as when
  signed out (merged at the next sync), `cloudSave` is never called, the display name is not written and linking a
  parent is refused; the sync is retried on `online`, when the page becomes visible, and on a save 30 s after the last
  try. The Me panel shows one quiet line, "Not synced yet. …"; synced, nothing on screen changes. `switchCourse`: if
  the new course's read fails, the current course stays open with "Could not load …" (`docs/courses-design.md` 2.12).
- **Parent view:** reads the course documents (falls back to the legacy fields when `courses/y9` does not exist),
  Refresh re-reads them, each course cleaned against its own questions; course chips only for two or more courses.
- **CLAUDE.md:** the single-file rule updated (decision 1); new "Course rules" section. README, `tests/README.md`
  (new suites; how to deploy rules and indexes) and `docs/courses-design.md` 2.12 (as built, differences) updated.
- **Tests (new):** Year 9 ID snapshot (`tests/ids-y9.json`, 699 IDs from `main` 06419df; faults 1–3), marking diff = 0
  (11,753 pairs), course layer (Node; fault 10), course migration in the emulator (faults 4–9 and the display-name
  order), course picker in the browser (fixture course `tests/fixtures/fx-course.js`, test-only), 24 new rules checks.
  The Node and browser Firebase mocks gain sub-collections and `batch()` (`tests/fs-compat.js`).
- **Test results:** local 50 of 50 suites passed (5,678 checks; was 45 suites on `main`): rules 60/60 (36 unchanged +
  24 new), migration 35/35, course layer 39/39, ID snapshot 10/10, marking diff 3/3 (0 differences), course picker
  72/72; every earlier suite unchanged in count. Screenshots of home, a practice set, the Me panel and the Parent view at
  320 px, light and dark: pixel-identical to `main`. `--live` (still `main`): 51 of 51 suites passed (the course suites report "no course layer yet" on `main`).
- **Test results after the sync fix:** local 52 of 52 suites passed (5,740 checks): new `sync-guard.test.js` 32/32
  (fault 11, the guard removed: the cloud progress of chapters 1 and 2 is overwritten, caught; fault 12, `switchCourse`
  opening a course whose sync failed, caught), new `sync_status_ui.py` 24/24 (iPhone, iPad, laptop, light and dark),
  migration 41/41 (35 + 5 offline checks with the real rules + fault 11); every other suite unchanged in count.
  Screenshots of home, a practice set, the Me panel signed out and signed in (synced) and the Parent view at 320 px,
  light and dark: pixel-identical to `main`. `--live` (still `main`): 53 of 53 suites passed.

## 2026-12-09 — Phase 0a: course layer design — PR #20, branch `feature/course-layer-design`
- **Design only, no app change** (`docs/courses-design.md`): how the app will hold more than one course (`y9` now;
  `s4`, Years 7–8, next; `s3` and `s2` later), each student on their own Google account choosing the course.
- **Inventory** with line references: question IDs and every reader and writer, everything keyed by chapter, every
  Firestore field and localStorage key (shape, writer, reader), the rules and the Parent view's reads, and the tools and
  tests that parse `index.html`. A heavy Year 9 record (3 years) is about 181 KiB (17.7% of 1 MiB) and about 24,400 of
  the 40,000 index entries a document may have.
- **Recommendations for the owner:** one Firestore document per course (`users/{uid}/courses/{courseId}`) with one
  additive parent rule; Year 9 stays inline in `index.html` and each new course goes in `content/<course>.js`; one daily
  goal across all courses (no migration). Idempotent migration with the legacy fields kept and written during the
  transition; Year 9 IDs never change (an ID snapshot test); new-course IDs include the course. 14 open questions,
  decided by the owner on 2026-12-09 (2.11).
- **Tests:** none changed. Baseline on `main` (`ea80a27`): local 45 of 45 suites passed, `--live` 46 of 46.

## 2026-12-09 — Diagrams step 4: solids and composite shapes (Ch 16) — PR #19, branch `feature/diagrams-step4`
- **Solids** (`t: "solid"`, `docs/diagram-audit.md` 5.12): cube, rectangular prism, triangular prism, cylinder, cone,
  sphere, hemisphere on a cylinder, and two solids with an arrow. One orthographic projection for every solid, hidden
  edges found from the faces and drawn dashed; on a cylinder's or cone's base the front arc is solid and the back arc
  dashed. Radius from the centre to the rim, a cone's height as a dashed perpendicular, a cylinder's or prism's height as a
  dimension line, the slant height on the slant edge. Each label is placed beside its own line, nearer it than any other
  stroke, or outside with a pointer.
- **Composite shapes** (`t: "comp"`): a rectangle with a semicircle (join dashed), a shaded rectangle with a hole left
  white, a regular hexagon with six equal ticks and no inner lines, and (card) an L-shape split in two.
- **21 questions** get a figure: 18 solids (16 in Ch 16, `1-05c3a3n`, and `2-17akyuh`, REQUIRED) and 3 composite shapes
  (`16-08vbeb3` REQUIRED, `16-1f9k7jj`, `16-17jp8x4`). The unknown is the question's own letter in the accent colour
  (s, r, h, d, and “?” on the `2-17akyuh` stick); no answer is drawn. “Not to scale” on 5 (`16-1raevxf`, `16-1tu0954`,
  `16-14kfffc`, `16-14o3ouw`, `1-05c3a3n`).
- **Wording:** `2-17akyuh` reads “… the longest straight stick (dashed) that fits inside …” (4.3); the old text is its
  `idq`, so the ID is unchanged; every number kept. No other question text changed; every answer unchanged (sympy).
- **Cards:** Ch 16 C1 “Area of composite shapes”: “Add the parts” and “Subtract the hole” figures (REQUIRED) and the
  worked example (8 × 5 rectangle with a semicircle of radius 4 on the 8 side); one line of card text added and the
  example's first line made precise. C2 “Surface area & volume of solids”: prism, cylinder, sphere and cone with r and h
  (and A), and the worked example cylinder r = 3, h = 10.
- **Generated questions:** `sympy_new_bank.py --write` writes a question's `fig` and `idq` from the script into
  `EXTRA_QUESTIONS` in place (14 of the 21); `sympy_check.py` fails if they differ.
- **Tests:** new `diagrams-step4.test.js` (83 after the review, with 12 deliberate faults each caught for the right reason) and
  `diagrams_step4_ui.py` (146), both in run-all; `figure_labels_ui.py` checks every solid and composite label against all
  strokes (arcs and dashed lines included) and that no pointer crosses a stroke, and has a report-only `--font Arial` mode; `wording-step0.test.js` counts 17
  reworded questions and uses a still-unbuilt type. Local run: 45 of 45 suites passed. Arial font check: no problem in a
  step 4 figure; 6 step 3b “Use the graph” grids have the top y-axis number touching a thin line (listed as later).
- Later (5.2): area models (Ch 1, 4, 17 and their cards), the 7 Ch 16 NO questions, the bank's Ch 16 figures.
- **Owner's review of PR #19** (`docs/diagram-audit.md` 5.12):
  - C1 card “Subtract the hole”: A₁ now names the whole rectangle, outside its corner with a pointer to the outline (it sat
    inside the shading and read as “A₁ = shaded area”); text “shaded area = A₁ − A₂, where A₁ is the whole rectangle and A₂
    is the hole.”; alt text to match.
  - `16-14o3ouw`: “20 cm” is written on the cone's dashed height, the line broken round it (its pointer crossed the slant
    edge and read as the slant height); the cone is drawn larger in the pair (still “Not to scale”).
  - New rule: a pointer crosses no other stroke; owner's exception: a radius label's pointer may cross the curves round a
    radius too small for its label. In the engine, `diagrams-step4.test.js` and `figure_labels_ui.py`; 2 new deliberate
    faults (the pointer across the slant edge, A₁ inside the shading), both caught; on approval, a third (a radius
    pointer across the `16-14kfffc` height dimension line: radius pointers may cross curves, never a straight line),
    caught. Answers unchanged.

## 2026-12-08 — Diagrams step 3b: parabolas and line graphs (Ch 17 and Ch 11) — PR #18, branch `feature/diagrams-step3b`
- **Grid figure: curves and labelled lines** (`docs/diagram-audit.md` 5.10). `curves: [{eq, l}]` draws a parabola from
  its equation (brackets allowed) as exact quadratic Bézier pieces, clipped to the window, same unit on both axes, in
  both styles (numbered grid and sketch). Lines may now carry a label, and `{x: h}` draws a vertical line. Curve and
  line labels are copied from the text and placed beside their own curve (ink at most 16 units away, every other line
  further). Tick numbers at a crossing move aside. Alt text says which way the parabola opens.
- **18 new questions** (`docs/new-questions-review.md`, step 3b): Ch 17, 12 (4 A, 4 B, 2 C, 2 D: intercepts, turning
  point, axis of symmetry, number of solutions, equation from intercepts, b and c from the turning point, y = k
  touching, triangle area); Ch 11, 6 (2 A, 2 B, 1 C, 1 D: read the gradient and y-intercept, equation through two
  points, x-axis crossing, triangle area). 6 “Use the graph” questions have a REQUIRED numbered grid; the other 12 a
  HELPFUL sketch. The answer is never on the figure. Written from the skills of ICE-EM Year 9 17E, 17G, 11D and 11E;
  nothing copied. Every answer and alt recomputed with sympy (`tests/sympy_step3b.py`).
- **Cards:** Ch 17 new card “Graphs of quadratics” (worked example with a sketch); Ch 11 C1 and C2 each get a concept
  sketch and a worked-example grid (audit section 2).
- **Marking fix:** a reply “y = …” is no longer accepted for an answer “x = …” with the same number (or the other way
  round). Found by the new tests (axis of symmetry x = −1).
- **Tests:** new `diagrams-step3b.test.js` (323 after the review), `diagrams_step3b_ui.py` (122) and `sympy_step3b.py` (36), all in
  run-all; `figure_labels_ui.py` checks curve and line label ownership; `sympy_check.py` also checks the 18;
  step 3a suites now scoped to their 16 figures; Practice count 519 → 537 in the bank suites. 13 deliberate faults
  caught by the Node suite, and the ownership fault by `figure_labels_ui.py`. Local run: see the PR.
- **Owner's review of PR #18** (`docs/diagram-audit.md` 5.11): answers and the marking fix kept.
  - Point labels: ink at most 14 units from their own point, and at least one character further from any other
    crossing (a line meeting an axis, two lines meeting, O), in every grid figure. Fixes
    "(3, 0)" on the Ch 17 card, which read as a label for (1, 0), and "(1, −4)" against the dashed line. The card
    and 17-0pih24o windows and the Ch 11 C1 sketch points were adjusted to make room; no question number changed.
  - "Use the graph" grids (`read: true`): every whole number shown, centred on its tick, with a halo, drawn over
    the curve. Fixes 17-0q1ok37, 17-018i56q and 11-1f3rd77. No number is moved off its tick on any grid.
  - Curve labels keep the normal gap (17-0pih24o: 3.8 → 6.1 units).
  - Tests: the point-label, tick-number and curve-gap rules in `figure_labels_ui.py` and
    `diagrams-step3b.test.js`; 5 new deliberate faults caught by the Node suite and 4 by the label test.
- Later (5.2, not started): distance–time graphs (Ch 18), solving by graph (Ch 14), the Ch 14 and 18 cards.

## 2026-12-08 — Ability test and study plan (assessment part 2) — PR #17, branch `feature/ability-test`
- **Ability test → study plan, part 2 of 2** (`docs/requirements-assessment.md` part A; spec and decisions in the new
  `docs/ability-test.md`). Home card **🧭 Ability test**: four parts of 15 minutes (Ch 1–5; Ch 6–9 and 11; Ch 12–15;
  Ch 16–19), one sitting each, any day and any order. Adaptive, 2 questions per chapter from the assessment bank: B
  first; right → C/D, wrong → A. Ratings Strong / Secure / Developing / Weak. Questions not shown before in this test
  (a restarted part gets new ones) and, where possible, not used in the previous test.
- Test screen: one question at a time, timer from 15:00 (red with "1 minute left." in the last minute; at 0 the part
  ends and unanswered = wrong), symbol toolbar, Next / Enter, Skip (counts as wrong). No hints and no right/wrong
  feedback. Leaving (Home, Me, Parent view) asks first, then ends the part unsaved; a reload also ends it.
- After each part "Part N of 4 done"; after all 4, the rating of every chapter only. No question or answer is shown
  anywhere after the test. Test answers never go into Review mistakes, never count toward Today and never change
  chapter scores or Mark Done.
- **🧭 Your study plan** (home): every chapter in dependency-map order, weakest first where the map allows (a chapter
  waits only for a Weak, Developing or Not finished prerequisite). Study fully / Check this chapter / Review / Quick check; Weak chapters add "Review Year 8
  Ch X in the textbook" from the wrong A question's skill. Each item opens its chapter; Done chapters are ticked. Re-test
  any time (suggested 4 weeks after the last); every test kept; the plan uses the latest complete test.
- **Not finished (time ran out)** (owner's change to decision 3): a chapter is never Weak because the time ran out.
  B not answered, or B wrong and A not answered → "Not finished": shown as "Not finished (time ran out)" on the
  results and in the Parent view; in the plan "Check this chapter", ordered like Developing, no Year 8 pointer. B right
  and C/D not answered stays Secure. The rating is now saved per chapter (`r`) and cleaned: a value that is not one of
  the 5, or that disagrees with right/wrong, drops the part. Building this found that a timed-out part could be dropped
  on reload (Secure with no second question); fixed and tested.
- **Saved data:** new field `abilityTests` in `users/{uid}` (and `y9abilityTests` when signed out), merged like the
  other fields (tests joined; a part done on two devices keeps the first sitting). Cleaned on load and in the parent
  path. Firestore rules unchanged (no new permission needed).
- **Parent view "Ability tests"** (was a placeholder): a test in progress, the latest complete test's date, ratings
  for up to the 3 latest complete tests side by side, parts where the time ran out, and the study plan with Done
  ticks. "Last active" now counts ability test parts.
- **Docs:** README (new section), CLAUDE.md content rule (bank shown only in the ability test; no answers, hints,
  mistakes book or Today), `docs/requirements-assessment.md` status, `docs/ability-test.md`, tests/README; the bank
  review list header and the assessment bank tests now allow the bank in the ability test only.
- **Tests:** new `ability-test.test.js` (Node, 122 checks; catches all 21 deliberate faults, 8 of them for
  Not finished) and `ability_test_ui.py` (browser, fake clock, 320/390 px, iPad, laptop, light and dark, 240 checks),
  both in `run-all`. `parent_xss.test.js` (27) and `parent_xss_ui.py` (48) now put the HTML payload in `abilityTests`
  too, including a payload rating and a Not finished chapter. `assessment-bank.test.js` allows the bank only in the ability test section. Pre-check on main (f2c3a0d): local
  38 of 38, `--live` 39 of 39. Branch, local: **40 of 40 suites pass**.

## 2026-12-08 — Assessment bank, part 1 (no UI) — PR #16, branch `feature/assessment-bank`
- **Assessment bank, part 1 of 2 (no UI yet)** (`docs/requirements-assessment.md`). New `ASSESSMENT` structure in
  `index.html`, apart from the Practice pools: **162 questions**, 3 A (one step), 3 B (multi-step) and 3 hard (C word
  problem or D challenge) for each of the 18 chapters. Each is tagged with chapter, level, concept (one of the
  chapter's Summary card titles) and, for A questions, one of the 9 basic skills from the requirements (each points to
  a Year 8 chapter). IDs start with `T` and are not in the Review mistakes set. Nothing in the app shows the bank yet.
- New questions written from the chapters' skills (no textbook text, no reuse of Practice). Auto-marked final answers
  only. Every answer **and every alternative form** recomputed with sympy (congruence tests and data sets by script).
  Rounding only when the question asks, to the stated places. 9 questions have figures of existing types (right
  triangle, nested triangles, numbered grid, grid sketch for the midpoint answer, frequency table, stem-and-leaf).
- **Review list:** `docs/assessment-bank-review.md` (every question with chapter, level, concept, skill, answer, alts,
  wrong answers tested and working), generated with the bank by `tests/sympy_assessment_bank.py --write`.
- While the bank was written, the checks found these, and they were replaced: one exact copy of a Practice question (`Factorise
  x² − 4x − 21`), several renumbered Practice contexts (cliff, post shadow, jugs, rhombus diagonals, ball thrown up,
  taxi, sphere into cylinder, car speed), one question using a Practice question's exact numbers, a spinner answer
  (0.48) that a Practice question (10/21) would accept, and a grid label sitting on an axis.
- **CLAUDE.md (content rules):** how to change the bank, and that it stays out of the UI until the test UI is built.
- **Tests:** new `assessment-bank.test.js` (Node), `sympy_assessment_bank.py` (sympy) and `assessment_bank_ui.py`
  (browser), all in `run-all`; `figure_labels_ui.py` now also checks the bank's figures. Bank Node 71/71 (cross-check 0
  within the bank and 0 with Practice; 330 answer forms accepted, 326 wrong answers rejected), sympy 164/164 (162
  answers with every alt, plus the bank and review file in step with the source), browser 35/35, figure labels 16/16.
  Each new check was tried on a deliberately broken copy and failed as it should. Full run: local 38 of 38 suites
  pass. `--live` (main, without this PR) 35 of 39: the 4 suites that need the bank fail there only
  because the live page has no `ASSESSMENT` yet. Pre-check on main (f6fddf1): local 35 of 35, `--live` 36 of 36.

## 2026-12-08 — Diagram step 3a: coordinate grid — PR #15, branch `feature/diagrams-step3a`
- **Diagram step 3a: coordinate grid** (`docs/diagram-audit.md` 4.1 step 3; as built in 5.8). New figure type `grid`:
  axes through O with arrows and x, y; light grid lines cut around every label; whole-number tick numbers every 1, 2
  or 5 units (left out where there is no room); points with the question's own names and coordinates; intervals,
  triangles, straight lines across the grid (through two given points, or from an equation), a circle on a given
  diameter, and a midpoint marker. Drawn to scale (same unit on both axes), light and dark, phone to laptop.
- **16 HELPFUL Ch 11 questions** now have a grid figure (distance 4, area and perimeter 3, midpoint 4, gradient 3,
  equation 1, plus the median question). Labels are copied from the question text. The answer never appears: no
  midpoint, centre or end point that the question asks for is marked, no gradient, distance or area label, and the
  line in the equation question stops before the y-axis (no intercept shown). They show in `?gallery`.
- `figure_labels_ui.py` now covers the grids, with a new ownership rule: every grid point label is nearer its own
  point than any other point. On the first draft it found 16 grid figures with a grid line or an axis too close to a
  label; fixed by cutting grid lines further around labels and moving x and y away from the arrows.
- Fixed an out-of-date comment in `index.html` (the Firestore rules are deployed).
- **Tests:** new `diagrams-step3a.test.js` and `diagrams_step3a_ui.py`, both in `run-all`. `wording-step0.test.js`
  now uses `solid` as its example of a figure type not built yet (it used `grid`). Full run: local 35 of 35 suites pass (step 3a Node 232/232, browser 74/74, figure labels 14/14). `--live` (main, without this PR) 33 of 36: the three suites that need the grids fail there as expected.
- **Owner's review (2026-12-08), same branch** (`docs/diagram-audit.md` 5.9):
  - **Sketch style** for the grid type (`style: "sketch"`): axes with arrows, x, y and O, the points and their
    labels, and what the question gives, roughly to scale, but no grid lines, tick marks or tick numbers, so a
    coordinate or equation answer cannot be read off the figure. Used for the 5 questions whose answer is a point, a
    centre or an equation (`11-0gbeiy6`, `11-1x9uihf`, `11-11e0i8g` with its circle, `11-14m6b2r` with the dashed
    line now only 0.6 units past M, `11-0mp6ob7`). The other 11 keep the full grid.
  - **New rule** (CLAUDE.md content rules, 5.9): if the answer is a coordinate, a centre or an equation, the figure
    must be a sketch. A test lists every numbered grid with such an answer and fails if there is one.
  - **Tick numbers** keep at least one character width from every point label (new check in
    `figure_labels_ui.py`). The engine keeps two in hand, which leaves out “4” next to “C(8, 0)” in `11-0vclqsv` and
    `11-182h7ud` (it was 1.7 characters away) and four other numbers that sat close to a label.
  - **Tests:** `diagrams-step3a.test.js` 258/258 (sketch checks and the rule test; it fails on a sketch with grid
    lines or tick numbers and on a numbered grid with a coordinate answer), `diagrams_step3a_ui.py` 98/98,
    `figure_labels_ui.py` 15/15 (178 tick-to-label gaps measured; it fails when the engine margin is removed).
    Full run: local 35 of 35 suites pass.

## 2026-12-07 — Release notes for PR #13 — PR #14, branch `chore/release-notes-pr13`
- **Docs only.** The PR #13 entry below is marked released (2026-12-07, merge commit 85df508), and its rules are
  recorded as deployed.
- **After the PR #13 merge:** the Firestore rules from `firestore.rules` were deployed to project `maths-y9y10` on
  2026-12-07, on the owner's instruction (`firebase deploy --only firestore:rules --project maths-y9y10`): compiled
  and released without errors. Then `run-all --live` passed 34 of 34 suites.
- **CLAUDE.md (Documentation rules):** before merging, the branch's last commit changes its CHANGELOG entry from
  Unreleased to released (date and PR number); anything done after a merge is recorded in the next PR's entry.
- Privacy scan: 53/53. No code or test changed.

## 2026-12-07 — Parent overview page — PR #13 (85df508), branch `feature/parent-page`
- **Requirements for the on-hold ability test and exam** (docs only, nothing built): `docs/requirements-assessment.md`,
  and the topic dependency map, approved by the owner with four changes: Ch 1 → Ch 8 (Ch 8 does not lead to Ch 2),
  Ch 11 → Ch 14, Ch 6 → Ch 16, Ch 2 → Ch 11.
- **Link a parent (Me panel).** A signed-in student types a parent's email (at most 2). It is stored trimmed and
  lower-case in `parentEmails` in `users/{uid}`; each can be removed. The student's own email, a duplicate and a third
  parent are refused. The student's Google display name is stored in the document at sign-in (runtime data only).
- **Parent view.** After sign-in, a user whose verified email a student linked sees **👪 Parent view** in the nav
  (a chooser if more than one student), but only for students the parent accepted (below). Read-only sections: Summary (chapters done / 18, today's count vs goal,
  current and best streak, last active date), Daily history (last 30 days, SVG bars against each day's goal, plus the
  same numbers as a table), Chapters (best version-2 score; old scores greyed), Review mistakes (count per chapter, 10
  most missed), Disputed answers (with Copy all), and empty Ability tests and Exams sections. It only reads; it never
  writes to a student's document.
- **Security fix: HTML in a student's document (XSS, found in the owner's review).** Any signed-in user can write
  their own document and list a parent's email, so the Parent view treats every student document as untrusted:
  - `cleanStudent()` cleans every value before use: counts, goals and scores become finite non-negative whole numbers
    (otherwise 0; caps 10000 per day, goal 100, score 1000); day keys and dates must be `YYYY-MM-DD` and times ISO
    (otherwise ignored); Done flags must be `true`; chapter and question keys must be real ones; strings are cut
    (name 60, question 2000, answers 300) and lose control and text-direction characters; at most 200 disputes.
  - Every value put into HTML in the Parent view, its chart and table, the prompt and the Me panel goes through
    `esc()`, numbers included.
  - New tests put an HTML payload in every field (`displayName`, history keys and values, `goalByDay`, `dailyGoal`,
    `goalFrom`, scores, progress, mistakes, mastered, disputes, `parentEmails`). On the PR's first commit (ff3245b) they
    fail: Node 8/17 (59 unescaped elements in the Parent view), browser 12/32 (36 elements added, the payload's script
    ran 24 times on opening the Parent view). With the fix: Node 19/19, browser 40/40.
- **A parent accepts each new student once.** When a parent signs in and a new student has linked their email, a
  prompt says “A student named <name> linked your account. Show their progress? Yes / No” (the name escaped, cut to 60
  characters). The choice is saved in the parent's own document (`parentAccepted` / `parentDeclined`, lists of student
  uids). Only accepted students appear in the Parent view. For a student not accepted, only the uid and the cleaned
  name are kept; nothing else from that document is stored or shown. The parent's Me panel lists the students shown and
  hidden, with **Hide** and **Show** (undo either way). The Firestore rules did not change (the parent writes only their
  own document).
- **Saves never overwrite the parent list.** Progress saves now use `set(..., {mergeFields: [...]})`: each progress
  field is still replaced whole (so removed mistakes and resets stay removed), but `parentEmails` and `displayName`
  are left as they are. A stale copy on another device cannot bring back a removed parent. Link, unlink and the display
  name use `set(..., {merge: true})` on those fields only.
- **Firestore rules** (`firestore.rules`, now tracked in the repo): the owner reads and writes their own document as
  before; a linked parent (verified email, compared lower-case) may only read the student's document, including the
  query `where('parentEmails', 'array-contains', <own email>)`; parents can never write; nothing else is allowed (no
  listing of users). **Deployed on 2026-12-07** after the merge, on the owner's instruction (see the entry above).
  Before that, the parent query was refused and no Parent view appeared; linking already worked.
- On phones the Parent view button shows its icon only, and the logo shows its icon only while that button is shown,
  so the nav stays on one line at 320 px.
- **Tests:** new `rules_emulator.py` + `rules/rules.test.js` (Firebase emulator, `@firebase/rules-unit-testing`; Java 21
  needed), `parent.test.js`, `parent_view_ui.py`, all in `run-all`. The rule tests fail on the old rules (30/36) and on a
  rule that lets any signed-in user read (23/36). The mocks in `features.test.js`, `streak.test.js` and
  `first-try-goal.test.js` now follow Firestore's `merge` / `mergeFields`; the features check “cloud writes replace the
  whole doc” is now “cloud writes replace whole fields (no deep merge)”. The privacy scan accepts made-up emails at the reserved `example.com` only. Then `parent_xss.test.js` and `parent_xss_ui.py` (above); `parent.test.js` and `parent_view_ui.py` now also cover accept, decline, undo and the kept choices. Full run: local 33 of 33 suites pass (parent Node 59/59, security Node 19/19, rules 36/36, parent browser 312/312, security browser 40/40). `--live` (main, without this PR): the parent and security suites fail there as expected.

## 2026-12-07 — Diagram step 2 — PR #12 (439282b), branch `feature/diagrams-step2`
- **Step 2 of the diagram engine** (`docs/diagram-audit.md` 4.1; as built in 5.5): quadrilateral, triangle pair,
  nested triangles, general triangle and angle figure, on the step-1 geometry core. New marks: equal-side ticks,
  parallel arrows, equal-angle arcs (single, double, triple), diagonals and their meeting point, midpoints, dashed
  heights, dimension lines, a shaded part with its area.
  - 51 questions: 7 REQUIRED (the 3 Ch 7 proofs, the 4 Ch 9 nested-triangle questions) and 44 HELPFUL.
  - Cards: Ch 7 C1 (SSS, SAS, AAS, RHS + worked example), Ch 7 C2 (parallelogram, rectangle, rhombus, square) and
    Ch 13 C2 “Finding angles” (agreed for step 2).
  - Proof figures show only what the question gives, e.g. no right-angle mark where the rhombus's diagonals meet.
  - Labels from the question text; unknowns as `?` or the question's letter in colour; never the answer; alt text;
    to scale, or “Not to scale” for algebra labels and two shadow pairs with a scale factor over 3.2.
  - Wide figures are drawn smaller (text size kept) so labels stay at least 14px on a 320px phone; this also applies
    to the step-1 right triangles.
- **Wording** (IDs kept with `idq`, every number kept, sympy 510/510): the 3 congruence-test questions (“Which
  congruence test shows these two triangles are congruent: …”), `9-0a8rkv2` and `9-1woqx6t` (“In the diagram, …”;
  REQUIRED figures), `9-06npq6r` (the ray from the lamp), and `7-1cp8zy3` (names the angles x° and (x + 38)°, so
  the figure's labels come from the text; accepted by the owner).
- Docs: `docs/diagram-audit.md` 5.2 progress and 5.5 step 2 as built; `docs/new-questions-review.md` shows the 5
  reworded added questions; README.
- **Tests:** new `diagrams-step2.test.js` (57) and `diagrams_step2_ui.py` (616), both in `run-all`. The Node suite
  fails against main and against broken copies (a right-angle mark added to the rhombus proof, an answer as a label, a
  label not in the text, a value that does not match its label). Step-1 and step-0 suites updated for the new counts
  (gallery size now counted, Ch 13 card figures, 16 `idq`).
- **Owner's review of PR #12** (same branch; details in `docs/diagram-audit.md` 5.6):
  - **New label test** `figure_labels_ui.py` covers all 99 SVG figures (step 1 and step 2). It fails when two
    labels' ink boxes come closer than 2 units, or when a line comes close enough to a label for its halo to cut it.
    It also checks tick and arc sizes at 320 and 390 px. On the PR as first opened it found **18 figures**, all now
    fixed: `2-05jzu6g`, `9-1rnrxed`, `9-0a8rkv2`, `9-1woqx6t`, `9-179ijhq`, and 13 in Ch 13 (mostly angle labels in
    narrow angles).
  - **Label placement:** angle, side and area labels and point names move out step by step until they are clear of
    every line and label. Side labels are centred beside the middle of a sloping side. Where there is no room at all
    (`13-0hiy6ox` 28°, `9-1woqx6t` 8 cm²), the label sits just outside with a short pointer line.
  - **`9-1rnrxed`:** larger triangle pairs (the gap between them is now a fixed size, and pairs may be up to 295 units
    wide). △ABC, which carries the 50° and 70° labels, is now the larger triangle, and each label sits at its own
    vertex.
  - **Bug found by the test:** nested triangles never drew the line DE (`9-0a8rkv2`, REQUIRED; `9-1woqx6t`). It is
    now drawn, and a new check makes sure every labelled, ticked or arrowed side is a drawn line. The “8 cm²” area
    label was drawn at 18 px instead of 15 px (the stylesheet overrode its `font-size` attribute).
  - **Ch 7 C1 congruence pairs:** full size, one pair per row on phones, two on iPad and laptop. Ticks are now 14
    units long and 6 apart; arcs start at radius 20, 6 apart. At 320 px each triangle is 101 px wide (was 51), with
    ticks of 11.6 px and arcs of 16.7 px radius. At 390 px: 121 px wide (was 46), 13.9 px and 20 px.
  - **`7-078n7h1`:** “13 cm” is on side AD, beside its midpoint, away from the 24 cm dimension line.
  - **Decisions:** the `7-1cp8zy3` rewording is accepted. **Ch 9 C1 and C2 card figures** added (4 HELPFUL triangle
    pairs: k = 2 with matching angles; the worked example AB = 4 cm, DE = 12 cm; AA; the worked example 40°/60°).
  - The two right-angle nested figures (lamp post, ramp) are wider (245 units), and the ramp's “1.5 m” is inside, so
    the “?” fits beside the short support. Nested triangles with DE ∥ BC may be taller (180 units).
  - No question text or answer changed; IDs unchanged.
  - **Tests:** `diagrams-step2.test.js` now has 62 checks (Ch 9 cards, wide grid, drawn sides).
    `diagrams_step2_ui.py` covers the Ch 9 cards and the Ch 7 C1 rows. `figure_labels_ui.py` is in `run-all`. The new
    checks fail against the PR as first opened, and the drawn-side check fails against a copy that does not draw DE.
    Full run: local 28 of 28 suites pass (step 2 Node 62/62, step 2 browser 736/736, figure labels 12/12, sympy 510/510). `--live` (main, without this PR) 23 of 29: the step-2 suites and the new label suite fail there as expected.
- **Owner's second review of PR #12** (same branch; details in `docs/diagram-audit.md` 5.7):
  - **New checks in `figure_labels_ui.py`.** Each label now records what it labels. The test fails when a side label's
    centre (or its pointer's start) is not nearer its own segment than any other segment, when an angle label is not
    nearer its own vertex than any other vertex, or when point names of the two triangles of a pair are less than one
    character width apart. On the PR as last reviewed (75181d3) it caught **22 figures**: `7-1tixxs7`, `7-1mjrxab`,
    `7-06w4046`, `7-1kyu6ej`, `7-1cp8zy3`, `7-1wnbyzf`, `7-12bn1gi`, `9-1rnrxed`, `9-15ozyug`, `9-0ra14ln`,
    `9-0knknom`, `9-0xjz7rq`, `9-00hjdic`, `9-1s4up4q`, `9-06npq6r`, `9-179ijhq`, `13-0sdlwg0`, `13-08t90n5`,
    `13-0ebfdgl`, and one card figure each in Ch 7 C1, Ch 9 C1 and Ch 9 C2. All are fixed.
  - **Diagonal labels** (`7-1tixxs7`, `7-1mjrxab`, `7-06w4046`) sit against their own diagonal, beside its middle part,
    never next to an outer side. Side labels try spots along the middle part of their segment, on both sides, and take
    the first that is clear and clearly nearer its own segment (1.5 times as near, and 8 units nearer); only if there
    is none do they take one that is just nearer, then a pointer. Quads with drawn diagonals may be 255 units wide
    (was 215). `7-06w4046`: the diagonals meet at 80° (new optional `dang`, default 55°), so the small triangles have
    room; the sides are still unequal, so it still looks like a parallelogram, not a rhombus.
  - **Angle labels** must be nearer their own vertex (by 3 units) than any other vertex; if no spot inside the angle
    is, the label goes just outside with a pointer to its arc. The Ch 9 C2 worked example uses k = 1.15 (was 1.25), so
    60° fits inside at B; the narrow 40° at A has a pointer.
  - **Pair names:** point names are drawn before the labels, so labels keep clear of them. A name of one triangle
    keeps at least one character width from the other triangle's names (it moves below or above its point if needed).
  - Nested right-angle figures may be 200 units tall (was 180). A nested figure whose scale factor is over 3.2 was
    already drawn not to scale at 3.2; it is now drawn at 2.5, so the small end has room for its label.
  - No question text or answer changed; IDs unchanged.
  - **Tests:** full run: local 28 of 28 suites pass (figure labels 14/14, step 2 browser 736/736, step 1 browser 344/344, step 2 Node 62/62, sympy 510/510).

## 2026-12-07 — LF line endings; gallery test accepts CRLF — PR #11 (8ecd50d), branch `fix/test-line-endings`
- **Line endings:** new `.gitattributes` (`* text=auto eol=lf`, PDFs and PNGs binary), so every text file is checked
  out with LF on any computer. `.gitignore` now allows `.gitattributes`. `git add --renormalize .` changed no file
  content (the repo already stored LF); only the Windows working copy, which had CRLF, was refreshed.
- **Test fix:** the `diagrams-step1.test.js` check “?gallery opens the gallery after the home page loads” now accepts
  `\r?\n`. Before, it failed on a CRLF working copy (local run on main after PR #10: 24 of 25) while passing live.
  It now passes on both an LF and a CRLF copy of `index.html`.
- **Tests:** full local and `--live` runs, all suites pass (see the PR).

## 2026-12-06 — Diagram step 1 — PR #10 (99f6f9a), branch `feature/diagrams-step1`
- **Step 1 of the diagram engine: geometry core + right triangle** (`docs/diagram-audit.md` 4.1, format in 5.4).
  Figures are SVG drawn from each question's own numbers, in plain line art:
  - 28 questions: 7 in Ch 2 (Pythagoras) and 21 in Ch 13 (trigonometry). 2 are REQUIRED (`2-172168c`, `13-08t90n5`
    with its two observers) and 26 HELPFUL.
  - Summary cards: Ch 2 C1 (a/b/c triangle, plus one figure per worked example) and Ch 13 C1
    (Hypotenuse/Opposite/Adjacent, plus the worked example).
  - Every label is copied from the question text; the unknown is `?` (or the question's own letter) in a bold
    accent colour. No computed number is ever drawn, so no figure gives the answer away.
  - Drawn to scale from the given numbers. Very flat or tall shapes, and algebra-only labels, get a typical shape
    and a “Not to scale” note (5 questions).
  - Each figure has alt text (`role="img"`, `aria-label` and `<title>`), works in light and dark, and keeps label
    text at least 14px on a 320px phone.
- **Show diagrams** setting in the Me panel: on by default, saved on this device. Off hides HELPFUL figures; REQUIRED
  figures always show.
- **Gallery:** `index.html?gallery` shows every figure in the app with its ID and alt text, for checking by eye.
  Answers are shown only on `localhost` / `127.0.0.1`; on the live site the gallery shows no answers.
- `CLAUDE.md` Git workflow step 6: after a PR is merged, its remote branch is deleted as part of clean-up.
- Owner decisions recorded in `docs/diagram-audit.md` 5.1: unknown colour only for what the student must find; the
  Ch 13 C2 card diagram goes into step 2; gallery answers only locally.
- **Fix:** on a 320px phone the Check button stuck out past the card; the answer box can now shrink.
- **No wording changes were needed:** the two right-triangle rewordings were done in PR #9, and every step-1 question
  still reads fully without its figure (HELPFUL figures can be switched off). All 519 IDs unchanged.
- Docs: `docs/diagram-audit.md` section 5 records the owner's decision on numbers in figures (table figures may hold
  numbers only in the table; SVG figures keep every number in the text), the progress table and step 1 as built (5.4).
  README covers diagrams, the setting and the gallery.
- **Tests:** new `diagrams-step1.test.js` and `diagrams_step1_ui.py` (both check the gallery shows answers on
  localhost and none on another host; browser suite: 320 and 390px phones, iPad, laptop ×
  light/dark; gallery screenshots in `tests/output/screenshots/`, git-ignored), both in `run-all`. A mutation check
  (putting the answer “10 cm” into a figure) makes the Node suite fail. `wording-step0.test.js` now counts table
  figures only (right triangles exist now).

## 2026-12-06 — Wording fixes and diagram step 0 — PR #9 (cf47e1b), branch `fix/wording-and-step0`
- **Wording fixes** (text-only items from `docs/diagram-audit.md` 4.3). Every number is kept, and every answer was
  recomputed with sympy and is unchanged:
  - the 3 Ch 7 proofs now name ABCD (and M), the letters their model proofs use (`7-0jq676x`, `7-1awk89c`, `7-1nvn0aq`)
  - `2-172168c` says c is the hypotenuse
  - `13-08t90n5` says A and B are on the same side of the tower, with B nearer
  - `9-179ijhq` says the 2 m is measured from the bottom end of the ramp
  - `16-08vbeb3` is now a full question
- **Question IDs do not change when a question is reworded.** The ID is a hash of the question text, so a reworded
  question keeps its old text in a new `idq` field and the ID is hashed from that. Saved scores, Review mistakes and
  disputes stay linked. All 519 IDs are the same as on main.
- **Step 0 of the diagram engine:** a `fig` hook (`renderFig`) draws a question's figure under the question text, on
  normal and proof cards. A Summary card can have `figs`, placed where its HTML has `<!--fig0-->`. The first two types
  are HTML tables, which work in light and dark and on phones, and which screen readers read as tables:
  - stem-and-leaf (with key): `19-0kbir1d` (“Find the median of the 6 values in the stem-and-leaf plot.”) and the
    worked example on the Ch 19 “Data displays” card (was plain text lines)
  - frequency table: `19-1g6lstg` (“Find the mean of the 10 values in the frequency table.”)
- Docs: the owner's decisions on the audit and the progress are recorded in `docs/diagram-audit.md` section 5.
  `CLAUDE.md` content rules cover `idq` and `fig`. `docs/new-questions-review.md` shows the 4 reworded added questions.
- **Tests:** new `wording-step0.test.js` (74) and `step0_ui.py` (128: 320 and 390px phones, iPad, laptop × light/dark),
  both in `run-all`. Against `main` the new Node suite fails (`renderFig` is not defined). `features.test.js` now
  hashes `idq || q`; `round3.test.js` finds the tower question by its new words; `sympy_new_bank.py` has the 3 reworded
  added questions plus the new `19-1g6lstg` text. sympy 510/510, cross-check collisions 0.

## 2026-12-06 — Diagram audit (Phase 0) — PR #8 (ac8e3ee), branch `chore/diagram-audit`
- **Diagram audit, Phase 0 (documentation only; `index.html` is not changed).** New `docs/diagram-audit.md` finds which
  questions and Summary cards need a diagram, to plan a data-driven SVG diagram engine.
  - All 519 questions (including the 69 `rv` questions): **13 REQUIRED, 128 HELPFUL, 378 NO**, each with diagram type,
    the data to show and the unknown to hide. 20 NO questions are listed for a figure in the hint only.
  - 42 concept cards and 41 worked examples: 8 REQUIRED, 29 HELPFUL.
  - Gap check against the local ICE-EM Year 9 PDFs (not committed; referenced by chapter and section only): the
    biggest gaps are graphs of lines and parabolas, data displays, Venn/tree/two-way tables, and figure-based angle
    reasoning.
  - Summary table (diagram type × chapter), a recommended build order (step 0: stem-and-leaf and frequency table; then
    the geometry core and right triangles; then quadrilaterals and triangle pairs), a draft `fig` data format for
    each type, and 16 questions whose wording should change once they have a figure.
- README: the `docs/` row lists every docs file.
- **Tests:** no code changed. Full run on the updated main before branching: local 21/21 suites, `--live` 22/22
  suites (sympy 510/510, cross-check collisions 0). Rerun on this branch: see the PR.

## 2026-12-06 — Review chapter questions — PR #7 (c3c3867), branch `feature/review-chapter-questions`
- **Questions from the textbook's review chapters.** Textbook Ch 10 and Ch 20 are "Review and problem-solving" chapters
  (10A/20A review the earlier chapters; 10B/20B are multi-step problems). They still have no page of their own. Instead,
  69 new questions in their style are mixed into the chapters they review: 34 marked "Ch 10 review" in Ch 1–9 and 35
  marked "Ch 20 review" in Ch 11–19. Every chapter gets 3 or 4, at least one of them a problem-solving (C or D)
  question. One is a proof (Ch 7). They count like any other question (score, Today, Review mistakes).
- The questions are **written new**, with new numbers and contexts. No textbook text is copied (the repo is public and
  the book is copyright). Questions that need a diagram were left out or reworded so the text gives everything.
- The question card shows "· Ch 10 review" or "· Ch 20 review" after the section.
- Home page notes: after Ch 9, "Ch 10 (Review and problem-solving) has no page of its own. Its questions are mixed into
  Ch 1–9, marked “Ch 10 review”." and the same for Ch 20 after Ch 19 (replaces "Ch 10 is a review chapter in the
  textbook and is not included.").
- Every new answer was recomputed with sympy (`tests/sympy_new_bank.py`, `rv=10` / `rv=20`); the full list is in
  `docs/new-questions-review.md`. Decision record: `docs/decisions-review-chapters.md`.
- **Tests:** new `review-questions.test.js` (57) and `review_questions_ui.py` (88: 320 and 390px phones, iPad, laptop ×
  light / dark), both in `run-all`. Against `main` the Node suite fails 42 of 48. sympy now checks 510 answers (was
  442); cross-check collisions 0. `round2.test.js` now expects 6 proof questions (was 5); the Ch 10 note wording is
  updated in `tab-rounding.test.js` and `tab_switch_ui.py`.

## 2026-12-06 — Hint rule and one-line nav — PR #6 (fcd1462), branch `fix/hint-and-nav`
- **Answers after a hint don't count toward Today.** If a question's hint was opened (Show hint or All Hints) before
  it was answered correctly, the answer still shows ✅ and counts in the set score, but adds 0 to Today, with "✅ Correct!
  (Answers after a hint don't count toward today's goal.)". Not for proofs (the model proof is expected). A hint opened
  after a correct answer changes nothing.
- Note under the Today bar and in the Me panel: "Only first-try correct answers without a hint count toward the daily
  goal."
- **Nav on one line on phones.** The Home button, logo, Me and sign-in no longer wrap (they wrapped in the chapter and Me
  views from 320 to 390px, and on the home page at 320px). Tighter spacing at 400px and below; below 390px, screens with
  the Home button show the logo as 📐 only. The home page keeps the full "Year 9 Review".
- **Tests:** new `hint-nav.test.js` (20) and `hint_nav_ui.py` (252: 320 / 360 / 375 / 390px, iPad and laptop × light /
  dark × signed in / out × home, chapter and Me views). Against `main` the Node suite fails 14 of 20 and the browser
  suite fails on the phone nav. The test harnesses' fake `document.querySelector` now has a `classList`; the note wording
  is updated in the first-try suites. Local full run: 19/19 suites pass.

## 2026-12-05 — First-try goal and goal change from tomorrow — PR #5 (8194551), branch `fix/streak-rules`
- **Only first-try correct answers count toward the daily goal.** Each question in the set remembers whether it was
  checked (an empty input is not a try). Correct after a wrong try still shows ✅, counts in the set score and updates
  Review mistakes, but adds 0 to Today, with "✅ Correct! (Only first-try answers count toward today's goal.)".
  Proofs: only a first "I got it" counts; toggling never adds more. Same in Review mistakes sets.
- "Only first-try correct answers count toward the daily goal." under the Today bar and in the Me panel.
- **A goal change starts tomorrow.** Today keeps the goal it started with (fixed in `goalByDay`); the new goal is saved
  with its start date `goalFrom` (next Sydney day). The Me panel shows "New goal 5 starts tomorrow (today's goal stays
  10)." The latest choice of the day wins. Merge keeps today's goal; the most recently chosen pending goal wins.
- Existing daily history is unchanged.
- **Tests:** new `first-try-goal.test.js` (43) and `first_try_ui.py` (90, iPhone / iPad / laptop × light / dark), both
  in `run-all`. Against `main`'s `index.html` the new Node suite fails 31 of 43. Older checks updated for the new rules:
  streak (goal change now applies from the next day), tab-rounding (fixing a wrong answer adds 0), feature UI (the
  goal message, and today's goal staying 10). Local full run: 17/17 suites pass.

## 2026-12-05 — Tab switch fix and rounding instructions — PR #4 (a3def8c), branch `fix/tab-switch-and-rounding`
- **High — switching tabs reset the practice set.** `switchTab()` called `buildQuestions()`, which cleared the set's
  answers, ticks and score, so answering again counted twice toward Today. The Summary and the question set are now
  built once in `openChapter()` (and `regenQuestions()` / `openReview()`); `switchTab()` only shows or hides the tabs.
- **Rounding instruction is followed.** When a question asks for a precision (N d.p., nearest degree / metre / whole
  number / cent / tenth), a reply with more decimal places is wrong: "56.3" for the nearest degree, "43.96" for 1 d.p.
  "44" and "44.0" are still right for 1 d.p. New `maxPlaces()` and `tooPrecise()` in `isCorrect()`.
- Removed 3 alternatives that broke their own question's rule: Ch 13 helicopter "1715.6" (nearest metre), Ch 13
  tan θ = 1.5 "56.3°" (nearest degree), Ch 16 circumference r = 7 "43.96" (1 d.p.). Also removed from the sympy bank
  and `docs/new-questions-review.md`.
- Removed 8 alternatives with **fewer** decimal places than the question asks (all Ch 13, all 2 d.p.):
  - Q5 opposite 9, hypotenuse 15: `36.9°`, `37°`
  - Q7 flagpole: `36.9°`
  - Q8 ramp: `19.5°`
  - Q10 largest angle: `81.8°`, `82°`
  - the ladder question: `5.0`
  A scan of every question found no others. Same-value forms such as `9.9` for `9.90` and `44` for `44.0` stay.
  None of these were in the sympy bank or `docs/new-questions-review.md`.
- Ch 19 Summary tip: "The median of an even number of data points is the average of the two middle values."
- Home page: "Ch 10 is a review chapter in the textbook and is not included." after Ch 9. Chapter numbers unchanged.
- `solutionSet()` is unchanged.
- **Tests:** new `tab-rounding.test.js` (85) and `tab_switch_ui.py` (96, 3 devices × light/dark), both in `run-all`.
  Against `main`'s `index.html` the new Node suite fails, catching the bug; each removed alternative is tested as wrong
  and its stored answer as right. 16 older test cases expected
  extra decimal places to pass (QA 2, false positives 1, round 2: 3, round 3: 10). They now expect wrong, or use a
  precision the reply fits; round 3 dropped 2 keyword cases ("nearest metre", "correct to 1 d.p.") that no longer apply. Local full run: 15/15 suites
  pass (QA 92/92, round 2 86/86, round 3 57/57, false positives 19/19, tab and rounding 85/85, sympy 442/442, cross-check collisions 0, no
  console errors or sideways scroll).

## 2026-12-05 — Full test run — PR #3 (ba6eb4d), branch `chore/test-suite`
- All test suites are now in the repo under `tests/`, with no hard-coded paths: QA, round 2, round 3, toolbar,
  false positives, sign-in and sync (mock Firebase), features, streak, sympy, browser audit, proof cards and
  browser feature checks.
- `tests/run-all.py` runs every suite and prints a summary table. Options: `--live` (test the live site and check it
  equals `origin/main`) and `--no-browser`.
- The sympy check now covers every computable answer, both the original questions and the ones added later (442).
- The QA suite fails if the cross-check finds any collision.
- New privacy suite (`tests/privacy.py`): scans every tracked file for private names (listed in the git-ignored
  `tests/private-names.txt`), emails and Firebase IDs. The name check in the features test also reads that file, so no
  name is written into the repo.
- `tests/README.md` (what each suite covers, setup) and `tests/requirements.txt`.
- `.gitignore` allows `tests/**/*.js|py|md` and `tests/requirements.txt`; test output goes to the git-ignored
  `tests/output/`.
- `CLAUDE.md`: run the full test run (local and `--live`) on an up-to-date main before any new feature or fix; every
  feature adds its tests to `tests/` and `run-all`.
- **Tests:**
  - Local: 13/13 suites pass (privacy 25/25, QA 91/91, round 2 86/86, round 3 59/59, toolbar 20/20,
    false positives 18/18, sign-in 10/10, features 46/46, streak 25/25, sympy 442/442, browser audit 18/18,
    proof cards 11/11, browser features 186/186).
  - `--live`: 14/14, including live `index.html` = `origin/main`.
  - Planted faults are caught: two wrong answers fail the sympy check, and a private name in the page fails the
    features test.

## 2026-12-05 — Disputes, score versions, Review mistakes, daily goal and streak — PR #2 (62fec03), branch `feature/review-streak-disputes`
- **Disputes:** after a wrong answer, "I think my answer is right" saves the question, the answer given and the stored
  answer (one per question per Sydney day). The new **⚙️ Me** panel lists them with **Remove** and **Copy all**.
- **Score versions and reset:** scores are now version 2. Older scores show greyed as "Old score — retake to update" and
  never count as a version-2 best. **Reset all scores and progress** (type `RESET` to confirm) clears only chapter
  scores and Mark Done ticks.
- **Review mistakes:** wrong answers and proof "Not yet" go into a mistakes book. A home card opens up to 15 questions,
  oldest first, with a per-chapter filter. Two correct answers on two different days clear a question.
- **Daily goal and streak:** a goal of 5 / 10 / 15 / 20 correct answers a day (default 10), set in the Me panel. Home
  shows "Today: n / goal", the current streak and the best streak, all calculated from a daily history.
- Stable question IDs (chapter + hash of the question text).
- All new data is saved in `localStorage` or `users/{uid}`, and merged on sign-in. Cloud saves now replace the whole
  document, so removals and resets stick.
- **Fixes:**
  - The "← Home" button never showed.
  - Sign-in errors used `alert()`.
  - The nav was too wide on small phones.
  - A correct question's Check button could be pressed again.
- Decision record: `docs/decisions-review-streak.md`.
- **Tests:**
  - New suites: features 46/46, streak 25/25.
  - Earlier suites: QA suite 90/90 (cross-check collisions 0), round 2 86/86, round 3 59/59; toolbar and
    false-positive suites pass; sign-in and sync 10/10.
  - Browser at localhost:8000: 186/186 checks on iPhone, iPad and laptop, light and dark; no console errors,
    no horizontal scroll.

## 2026-12-05 — Project documentation — PR #1 (f37ddbf), branch `chore/project-docs`
- Added `CLAUDE.md` (project rules), `README.md` and this changelog.
- `.gitignore` now also allows `CLAUDE.md`, `README.md`, `CHANGELOG.md` and `docs/**/*.md`, and still blocks
  PDFs, images, screenshots, helper JSON, Firebase CLI files, `node_modules` and Python caches.
- Moved the new-question review list to `docs/new-questions-review.md`.
- **Tests:** documentation only; `index.html` is unchanged.

## 2026-12-05 — Rounding tolerance only when asked — `main` (30c6ecf)
- A single-number reply must equal the answer exactly ("6.4" is no longer accepted for "6").
  "3" = "3.0" and "1/2" = "0.5" still match.
- The half-unit tolerance applies only when the question says d.p., decimal place, nearest, correct to,
  round, approx, s.f. or significant.
- Added rounding wording to Ch 13 questions whose answers were rounded but did not say so.
- Ch 1 "Show that (a + b)² − (a − b)² = 4ab" became a self-marked proof card.
- Fixed "ground" being read as a request to round.
- **Tests:** new suite 59/59; QA suite 90/90; earlier suites pass; cross-check collisions 0.

## 2026-12-05 — Bigger pools, half-unit tolerance, proofs, unordered answers — `main` (c664e64)
- Every chapter now has at least 8 A, 8 B, 5 C, 4 D questions: 239 → 450 questions (211 new).
  The new questions are listed in `docs/new-questions-review.md`.
- Numeric tolerance became half a unit of the last decimal place (replacing 2%); fraction replies must be exact.
- Proof questions use a model proof with **I got it** / **Not yet** self-marking.
- Optional `unordered` flag for "find the two numbers" questions.
- **Tests:** 211/211 new answers recomputed with sympy; round-2 suite 86/86; QA suite 90/90;
  Playwright on iPhone, iPad and laptop, light and dark, with no console errors or horizontal scroll.

## 2026-12-05 — QA audit fixes — `main` (b89cf68)
- Fixed maths errors: Ch 5 Q13 (x = −3), Ch 11 Q11 (√10), Ch 14 Q10 (question made consistent),
  Ch 16 Q1 (44.0 to 1 d.p.), Ch 13 Q9 (1716), Ch 19 summary median (32).
- Answer checking accepts reordered factors and terms, solutions in any order, fractions as numbers
  and reversed inequalities; labelled pairs are compared pair by pair.
- Toolbar labels x² and x³; shorter sign-in button on phones.
- **Tests:** QA suite 90/90 (44/90 before); 556/556 stored answers and alternatives self-match;
  sympy found 0 wrong answers; Playwright found no console errors.

## 2026-12-05 — Fix false positives in answer checking — `main` (d12750b)
- The numeric tolerance applies only to single-number answers; partial answers are no longer accepted.
- Units are removed only after a number, so variables such as `m` are kept.
- **Tests:** all required right/wrong cases pass; 514 stored answers self-match;
  cross-check collisions 496 → 2.

## 2026-12-05 — Maths symbol toolbar and flexible answer checking — `main` (26cbb9e)
- Symbol buttons under every answer box insert at the cursor and keep focus.
- Equivalent forms accepted: superscripts and `^`, `sqrt`, `pi`, `±`/`+-`, `≥`/`>=`, `≤`/`<=`, `−`/`-`, `×`/`*`.
- **Tests:** all 6 required matches pass, toolbar insert in the middle of text works,
  514 stored answers self-match.

## 2026-12-05 — Initial release — `main` (d3129dd)
- Year 9 review app published on GitHub Pages.
- Firebase Google sign-in and Firestore sync (`users/{uid}`), with a `localStorage` fallback when signed out
  and a merge on first sign-in.
- **Tests:** 10/10 sign-in and sync checks against a mocked Firebase.
