# Requirements: ability test and exam (on hold)

Status: **requirements only, not built.** Saved on 2026-12-07 with the parent overview page (branch
`feature/parent-page`), so the parent page can show their results later. The Parent view already has empty
“Ability tests” and “Exams” sections for them.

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

- **A separate assessment question bank.** Its questions are never shown in Practice.
- **Every question is tagged** with its chapter, concept and level (A–D).
- **Every answer is verified by sympy** (as for the Practice bank, see CLAUDE.md).
- Questions **may use diagrams** (the same `fig` engine and rules as Practice).
- **Auto-marked final answers only** (no proofs or “show that” questions).
- **Test answers do not count toward Today** (the daily goal and streak).
- **Results are saved for the parent page**, in the student's document `users/{uid}`, so a linked parent can read them
  (read only, under the same Firestore rules).
- Like the rest of the bank, questions are new: the textbook is a source of skills only.

## Topic dependency map (DRAFT, for the owner's approval)

The chapters are the app's chapters (Year 9). An arrow means “learn this first”.

| From | To |
|---|---|
| Ch 1 Algebra | Ch 4 Factorisation |
| Ch 4 Factorisation | Ch 15 Further Factorisation |
| Ch 15 Further Factorisation | Ch 17 Quadratic Equations |
| Ch 1 Algebra | Ch 5 Linear Equations & Inequalities |
| Ch 5 Linear Equations & Inequalities | Ch 6 Formulas, Ch 14 Simultaneous Linear Equations, Ch 11 Coordinate Geometry |
| Ch 2 Pythagoras' Theorem & Surds | Ch 13 Trigonometry |
| Ch 9 Similarity & Enlargements | Ch 13 Trigonometry |
| Ch 7 Congruence & Special Quadrilaterals | Ch 9 Similarity & Enlargements |
| Ch 3 Consumer Arithmetic | Ch 18 Rates & Direct Proportion |
| Ch 2 Pythagoras' Theorem & Surds | Ch 16 Measurement — Areas, Volumes & Time |
| Ch 12 Probability, Ch 19 Statistics | none (independent) |

The same map as chains:

```
Ch 1 → Ch 4 → Ch 15 → Ch 17
Ch 1 → Ch 5 → Ch 6, Ch 14, Ch 11
Ch 7 → Ch 9 → Ch 13 ← Ch 2
Ch 2 → Ch 16
Ch 3 → Ch 18
Ch 12, Ch 19: independent
```

**Questions for the owner:**
1. **Ch 8 Index Laws is not in the draft.** Should it be Ch 1 → Ch 8, and Ch 8 → Ch 2 (surds)?
2. Should Ch 11 Coordinate Geometry also lead to Ch 14 (solving simultaneous equations by graphing)?
3. Should Ch 6 Formulas lead to Ch 16 (using area and volume formulas)?
