# Requirements: ability test and exam

Status:
- **Part 1, the assessment bank:** built (PR #16, 2026-12-08). 162 questions in `ASSESSMENT` in `index.html` (source
  `tests/sympy_assessment_bank.py`, review list `docs/assessment-bank-review.md`).
- **Part 2, the ability test and study plan (A below):** built on branch `feature/ability-test` (2026-12-08), with
  results in `users/{uid}` and the Parent view's "Ability tests" section. The owner's detailed spec and the decisions
  made while building: `docs/ability-test.md`.
- **Year 10 ability test (PR 8a, 2026-12-25):** built on branch `feature/y10-ability` (`docs/ability-test.md` "Year 10"). 
- **Year 10 mock test (PR 8b, 2026-12-25):** built on branch `feature/y10-mock` (`docs/mock-test-y10.md`): 3 fixed mock tests x 2 papers of 15 typed questions, 30 minutes; 90 questions. This ends the Year 10 plan.
- **The exam (B below):** not built. The Parent view's "Exams" section is still empty.
Saved first on 2026-12-07 with the parent overview page (branch `feature/parent-page`), so the parent page can show
their results later. The Parent view already has empty “Ability tests” and “Exams” sections for them.

**Bank decisions (part 1, 2026-12-08):**
- 9 questions per chapter: 3 A (one step), 3 B (multi-step), 3 hard (C word problem or D challenge), about 1–2
  minutes each, so 9 fit a 15-minute part.
- Tags: chapter, level, concept (one of the chapter's Summary card titles), and for A questions one basic skill from
  the table below (written `fractions/decimals`, `negative numbers`, `factors/indices`, `basic algebra`,
  `linear equations`, `geometry`, `area/volume`, `ratios/percentages`, `Pythagoras`).
- Trigonometry A questions are tagged `fractions/decimals` (working with a ratio and a calculator value) or `geometry`
  (an angle from a ratio). The owner may change these when the study plan is built.
- Every question lists typical wrong answers; the tests check the app's marking rejects them.
- Near-duplicates are checked against all 519 Practice questions and within the bank: the same expression with
  letters renamed; a word problem of 12 or more words with 70% of its words the same; or the same numbers in the
  same order with shared wording.
- Cross-check, as for Practice: a collision is a question accepting another question's *different* answer. Two
  questions whose answer is the same value (for example both 4) are counted but are not collisions.

## A. Ability test → study plan

- **Four parts of 15 minutes each.** The parts can be done on different days. The study plan is built only when all
  four parts are done.
- **Adaptive.** A right answer gives a harder question in the same chapter. A wrong answer marks that chapter as weak.
- **The plan follows the topic dependency map** (below): weak basics come before the chapters that build on them.
- **Weak basics point to Year 8.** If the student is weak on a basic skill, the plan says “review Year 8 Ch X in the
  textbook”:

| Basic skill | Year 8 textbook chapter |
|---|---|
| Fractions and decimals | Ch 2 |
| Negative numbers | Ch 4 |
| Factors and indices | Ch 3 |
| Basic algebra | Ch 6 and Ch 11 |
| Linear equations | Ch 17 and Ch 18 |
| Geometry | Ch 5 |
| Area and volume | Ch 15 |
| Ratios and percentages | Ch 7 and Ch 10 |
| Pythagoras | Ch 8 |

## B. Exam test

- **30 minutes, about 15 questions.**
- **Chapters:** a chosen range of chapters, or all of them.
- **No hints and no feedback until the end.**
- **Report:** by chapter and by level A–D. Weak chapters are highlighted, with links to study them.

## Shared requirements (A and B)

- **A separate assessment question bank.** Its questions are never shown in Practice (only in the ability test).
- **Every question is tagged** with its chapter, concept and level (A–D).
- **Every answer is verified by sympy** (as for the Practice bank, see CLAUDE.md).
- Questions **may use diagrams** (the same `fig` engine and rules as Practice).
- **Auto-marked final answers only** (no proofs or “show that” questions).
- **Test answers do not count toward Today** (the daily goal and streak).
- **Results are saved for the parent page**, in the student's document `users/{uid}`, so a linked parent can read them
  (read only, under the same Firestore rules).
- Like the rest of the bank, questions are new: the textbook is a source of skills only.

## Topic dependency map (approved)

The chapters are the app's chapters (Year 9). An arrow means “learn this first”. Approved by the owner on 2026-12-07
(the draft plus four decisions, listed below the map).

| From | To |
|---|---|
| Ch 1 Algebra | Ch 4 Factorisation, Ch 5 Linear Equations & Inequalities, Ch 8 Index Laws |
| Ch 4 Factorisation | Ch 15 Further Factorisation |
| Ch 15 Further Factorisation | Ch 17 Quadratic Equations |
| Ch 5 Linear Equations & Inequalities | Ch 6 Formulas, Ch 11 Coordinate Geometry, Ch 14 Simultaneous Linear Equations |
| Ch 11 Coordinate Geometry | Ch 14 Simultaneous Linear Equations |
| Ch 6 Formulas | Ch 16 Measurement — Areas, Volumes & Time |
| Ch 2 Pythagoras' Theorem & Surds | Ch 11 Coordinate Geometry, Ch 13 Trigonometry, Ch 16 Measurement — Areas, Volumes & Time |
| Ch 7 Congruence & Special Quadrilaterals | Ch 9 Similarity & Enlargements |
| Ch 9 Similarity & Enlargements | Ch 13 Trigonometry |
| Ch 3 Consumer Arithmetic | Ch 18 Rates & Direct Proportion |
| Ch 12 Probability, Ch 19 Statistics | none (independent) |

The same map as chains:

```
Ch 1 → Ch 4 → Ch 15 → Ch 17
Ch 1 → Ch 5 → Ch 6 → Ch 16 ← Ch 2
Ch 1 → Ch 5 → Ch 11 → Ch 14 ← Ch 5
Ch 1 → Ch 8
Ch 2 → Ch 11
Ch 7 → Ch 9 → Ch 13 ← Ch 2
Ch 3 → Ch 18
Ch 12, Ch 19: independent
```

**Owner's decisions (2026-12-07):**
1. Ch 8 Index Laws: add **Ch 1 → Ch 8**. Ch 8 does **not** lead to Ch 2 (surds).
2. Add **Ch 11 → Ch 14** (solving simultaneous equations by graphing).
3. Add **Ch 6 → Ch 16** (using area and volume formulas).
4. Add **Ch 2 → Ch 11** (distance between two points uses Pythagoras).
