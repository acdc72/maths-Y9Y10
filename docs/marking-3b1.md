# Marking change for Phase 3b-1: a typed "%" must be the answer's (Stage 3)

For the repo owner's review (Phase 3b-1 brief, step 3). Year 9, Stage 4 and Stage 2 marking do not change.

## The quirk

- `markAnswer` reads a number with `numInfo`, which takes a "%" off the end. So "0.25%" was right for an answer of
  0.25, "40%" was not (40 ≠ 0.4), and "8%" was right for $8. A student who types the right digits with a "%" on a
  question that asks for a decimal, a fraction or an amount of money gets a tick for a wrong answer.
- Shown by a deliberate fault in `tests/sympy_s3_bank.py` and `tests/s3-bank.test.js`: a copy of the page without
  the new setting marks "0.4%" right for 0.4.

## The rule

- New course setting `strictPercent: true` in `COURSES`, set for **s3 only**. A question's course is found from its ID
  ("s3-…"), as for `strictUnits` (docs/marking-3a2.md); Year 9 IDs never match a course, and s4 and s2 do not have
  the setting.
- In such a course, when the typed answer has "%", "percent" or "per cent", the answer or one of its alts must have
  one too. Otherwise the answer is **wrong** (the usual reply: it is a mistake like any other).
- The rule only turns a "right" into "wrong"; it never makes a wrong answer right. A bare number is marked as before.
  Multiple-choice questions are not affected (they are answered by a tap).
- Code: `PCT_TOK` and `pctClash` in index.html; `markAnswer` = `markPlain`, then the unit check, then this check.

## Percentage answers

- A percentage answer is written "25%", with the alts "25 percent", "25 per cent" and "25" (written by the generator).
  "25 %" is read as "25%". Every question with a percentage answer says "as a percentage" (checked by the generator),
  so the bare number is right and is not a different value.
- "0.25" or "0.25%" for 25% stay wrong (0.25 ≠ 25).

## Before and after

| Answer | Typed | Before | After (s3) | Year 9, s4 and s2 |
|---|---|---|---|---|
| 0.4 | 0.4% | right | wrong | unchanged |
| 0.4 | 0.40 | right | right | unchanged |
| $8 | 8% | right | wrong | unchanged |
| 25% | 25 per cent | right | right | unchanged |
| 25% | 25 | right | right | unchanged |
| 25% | 0.25% | wrong | wrong | unchanged |

## Year 9, s4 and s2 unchanged

- `tests/s3-bank.test.js`: `pctClash` is false for every answer and alt of all 1 301 typed Year 9, s4 and s2
  questions, each also typed with "%" and with " percent". As `markAnswer` differs from before only where `pctClash` is
  true, their marking is unchanged.
- `node tests/marking-diff.test.js`: 0 changes over 11 838 Year 9 question and input pairs.
- `tests/s2-bank.test.js` and `tests/s4-bank.test.js` pass unchanged (their student forms included).
