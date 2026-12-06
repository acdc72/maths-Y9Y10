# Decisions: questions from the review chapters (textbook Ch 10 and Ch 20)

Branch: `feature/review-chapter-questions` · Date: 2026-12-06 (Australia/Sydney)

## What the chapters are

In the ICE-EM Mathematics Year 9 textbook (3rd edition), Ch 10 and Ch 20 are "Review and problem-solving":

- **10A / 20A, Review:** short questions on each earlier chapter (Ch 1–9 and Ch 11–19).
- **10B / 20B, Problem-solving:** longer, multi-step problems in real contexts (loans, pay offers, speeds,
  bearings, filling tanks, similar triangles), plus a few open projects.

They teach nothing new, so they still get **no page of their own** (the app keeps 18 chapter pages and the textbook
numbers).

## Decisions

1. **Mix them into the chapters they review.** Each new question goes into the chapter whose skill it mainly uses
   (for example a cone of water poured into a tank goes into Ch 16). Review-style questions are mostly Section A or B;
   problem-solving questions are Section C or D, where the pools had the fewest multi-step problems.
2. **Mark them.** Each has `rv: 10` or `rv: 20`. The card shows "· Ch 10 review" / "· Ch 20 review", so the student
   can see what the textbook review covers. Otherwise they behave like every other question (score, Today, Review
   mistakes, hints, proofs).
3. **Write new questions, never copy.** The repo is public and the book is copyright, so each question uses the same
   skill and structure with new numbers and a new context. No textbook text is committed. Rule added to `CLAUDE.md`.
4. **Text only.** Questions that need a diagram were left out, or reworded so the words give every length and angle.
   The open projects (sextant, shoe laces, packaging) were left out: they have no single answer to check.
5. **Size.** 69 questions: 34 from Ch 10 (3–4 per chapter in Ch 1–9) and 35 from Ch 20 (3–4 per chapter in Ch 11–19),
   each chapter with at least one C or D. A set is still 15 questions, so these appear among the existing ones
   rather than adding length.
6. **Checking.** Every answer is recomputed with sympy in `tests/sympy_new_bank.py` and listed in
   `docs/new-questions-review.md` (marked "Ch 10/20 review and problem-solving style"). Wrong forms were tried too:
   unsimplified answers (for example `x^2+8x+3` for "write in the form (x + h)² + k"), too many decimal places and
   swapped values are all marked wrong.
7. **Home notes** after Ch 9 and Ch 19 explain where the review chapters went.
