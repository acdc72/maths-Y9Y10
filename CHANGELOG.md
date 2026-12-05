# Changelog

Newest first. Dates are Australia/Sydney. Early releases were committed directly to `main`,
before the branch workflow in `CLAUDE.md` was adopted.

## Unreleased — 2026-12-05 — branch `feature/review-streak-disputes`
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
