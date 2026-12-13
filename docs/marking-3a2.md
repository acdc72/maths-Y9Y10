# Marking change for Phase 3a-2 (PR #32 review): strict units for Stage 2

For the repo owner's review. Asked for in the PR #32 review, item 1. Year 9 and Stage 4 marking do not change.

## The rule

- `markAnswer` takes the unit off a number before it compares (docs/marking-2a.md), so "4 mm" was right for an answer
  of 4 cm, "300 m" for 300 cm and "10 m²" for 10 cm².
- New course setting `strictUnits: true` in `COURSES`, set for **s2 only**. A question's course is found from its ID
  ("s2-…"); Year 9 IDs start with a digit or T<digit>, so they never match a course.
- In such a course, when the student's answer has a **length or area unit after a number**, that unit must be one the
  answer or one of its alts has (the same list of units, so "2 m 45 cm" matches the alt "2 m 45 cm"). Otherwise the
  answer is **wrong**, with the reply "❌ Not quite — Check the unit." (a mistake like any other wrong answer: it goes
  in the mistakes book, the dispute link stays).
- Units read: mm, cm, m, km; their squares (cm², cm2, cm^2, "cm squared", "square cm", "sq cm"); the words, in
  Australian and US spelling (millimetre(s), millimeter(s), centimetre(s), centimeter(s), metre(s), meter(s),
  kilometre(s), kilometer(s), "square centimetres", "square meters", …).
- Not a unit: "squares", "square units", nouns ("18 tiles"), "turn", "$", "c". A **bare number** is marked exactly as
  before. The rule only turns a "right" into "wrong"; it never makes a wrong answer right, and a wrong value with a
  wrong unit gets the usual reply ("check your working, or tap the hint").
- Code: `unitsIn` and `unitClash` in index.html; `markAnswer` = the old marker (`markPlain`) plus this check. The new
  result `'unit'` is not a nudge (`NUDGE` has no entry for it), so it is a wrong answer.

## Before and after

| Answer | Typed | Before | After (s2) | Year 9 and s4 |
|---|---|---|---|---|
| 4 cm | 4 mm | right | wrong, "Check the unit." | right (unchanged) |
| 300 cm | 300 m | right | wrong, "Check the unit." | right (unchanged) |
| 7 m | 7 cm | right | wrong, "Check the unit." | right (unchanged) |
| 10 cm² | 10 cm | right | wrong, "Check the unit." | right (unchanged) |
| 10 cm² | 10 m² | right | wrong, "Check the unit." | right (unchanged) |
| 4 cm | 4 cm² | right | wrong, "Check the unit." | right (unchanged) |
| 4 cm | 4 cm, 4cm, 4, 4 centimetres, 4 centimeters | right | right | right |
| 2.45 m | 2 m 45 cm, 2 metres 45 centimetres | right | right | right |
| 10 cm² | 10, 10 squares, 10 square units, 10 sq cm | right | right | right |
| 18 (tiles) | 18 m | right | wrong, "Check the unit." | right (unchanged) |
| 4 cm | 5 mm | wrong | wrong ("check your working") | wrong |

## Every s2 question it affects

**21 questions with a length or area answer**, where a wrong unit was right before and is wrong now (the forms
listed are the answer's number with each other unit):

| Unit | Level | Question | Answer | Now wrong (were right) |
|---|---|---|---|---|
| 9 | L2 | A rope is 20 m long. It is cut into 4 equal pieces. How long is each piece? | 5 m | "5 mm", "5 cm", "5 km", "5 cm²", "5 m²" |
| 11 | L1 | How many centimetres are in 1 metre? | 100 cm | "100 mm", "100 m", "100 km", "100 cm²", "100 m²" |
| 11 | L1 | How many millimetres are in 1 centimetre? | 10 mm | "10 cm", "10 m", "10 km", "10 cm²", "10 m²" |
| 11 | L1 | Write 3 m in centimetres. | 300 cm | "300 mm", "300 m", "300 km", "300 cm²", "300 m²" |
| 11 | L1 | Write 2.5 m in centimetres. | 250 cm | "250 mm", "250 m", "250 km", "250 cm²", "250 m²" |
| 11 | L1 | Write 40 mm in centimetres. | 4 cm | "4 mm", "4 m", "4 km", "4 cm²", "4 m²" |
| 11 | L1 | A pencil is 15 cm long. A crayon is 9 cm long. How much longer is the pencil? | 6 cm | "6 mm", "6 m", "6 km", "6 cm²", "6 m²" |
| 11 | L1 | Write 700 cm in metres. | 7 m | "7 mm", "7 cm", "7 km", "7 cm²", "7 m²" |
| 11 | L2 | A rope is 2 m long. Sam cuts off 65 cm. How much rope is left, in centimetres? | 135 cm | "135 mm", "135 m", "135 km", "135 cm²", "135 m²" |
| 11 | L2 | Mia's ribbon is 1 m 20 cm long. Ravi's ribbon is 85 cm long. How much longer is Mia's ribbon, in centimetres? | 35 cm | "35 mm", "35 m", "35 km", "35 cm²", "35 m²" |
| 11 | L2 | Write 1 m 6 cm in centimetres. | 106 cm | "106 mm", "106 m", "106 km", "106 cm²", "106 m²" |
| 11 | L2 | A snail crawls 8 mm every minute. How far does it crawl in 5 minutes? Give your answer in centimetres. | 4 cm | "4 mm", "4 m", "4 km", "4 cm²", "4 m²" |
| 11 | L2 | Write 245 cm in metres. | 2.45 m | "2.45 mm", "2.45 cm", "2.45 km", "2.45 cm²", "2.45 m²" |
| 11 | L2 | Three pieces of wood are 45 cm, 30 cm and 25 cm long. They are put end to end. How long are they altogether, in metres? | 1 m | "1 mm", "1 cm", "1 km", "1 cm²", "1 m²" |
| 16 | L1 | Each square is 1 cm². What is the area of the shaded rectangle? | 10 cm² | "10 mm", "10 cm", "10 m", "10 km", "10 m²" |
| 16 | L1 | Each square is 1 cm². What is the area of the shaded shape? | 5 cm² | "5 mm", "5 cm", "5 m", "5 km", "5 m²" |
| 16 | L1 | A rug is 2 m long and 1 m wide. What is its area? | 2 m² | "2 mm", "2 cm", "2 m", "2 km", "2 cm²" |
| 16 | L2 | Each square is 1 m². What is the area of the shaded L-shape? | 12 m² | "12 mm", "12 cm", "12 m", "12 km", "12 cm²" |
| 16 | L2 | A rectangle has an area of 24 cm². It is 6 cm long. How wide is it? | 4 cm | "4 mm", "4 m", "4 km", "4 cm²", "4 m²" |
| 16 | L2 | A square is cut in half. Each half has an area of 8 cm². What is the area of the whole square? | 16 cm² | "16 mm", "16 cm", "16 m", "16 km", "16 m²" |
| 16 | L2 | Each square is 1 cm². What is the area of the shaded triangle? | 8 cm² | "8 mm", "8 cm", "8 m", "8 km", "8 m²" |

Not affected: unit 11 L2 "Which is longest: 1.4 m, 145 cm or 1 m 38 cm?" (a word answer: only its listed forms were
ever right). Multiple-choice questions are tapped, not typed.

**171 typed questions with an answer without a unit** (every other typed s2 question with a number answer, units 1–16):
the right number followed by a length or area unit ("700 m" for the value of a digit, "18 m" for 18 tiles) was right
and is now wrong. Two of them were flagged for the owner, who decided (second review round) that they accept the
area, through alts in `tests/sympy_s2_bank.py` (no marker change):

- unit 16 L1 "A square has sides 3 cm long. How many 1 cm squares cover it?" (answer 9): "9 cm²", "9 cm2", "9 square
  centimetres", "9 square centimeters" are right; "9 m²" and "9 cm" are wrong ("Check the unit.");
- unit 16 L2 "… paving squares that are 1 m by 1 m. How many paving squares does he need?" (answer 15): "15 m²", "15
  m2", "15 square metres", "15 square meters" are right; "15 cm²" and "15 m" are wrong ("Check the unit.").

## Checks

- `tests/s2-bank.test.js`: "strict units (s2 only)": the examples above on real s2 questions ("unit" for each wrong
  unit, right for each listed form), and the same questions given an s4 or a Year 9 ID are marked exactly as by the
  marker without the rule; a deliberate fault (s2 without `strictUnits`) accepts "4 mm" for 4 cm. The student-forms
  check types a wrong unit for every length and area answer in the sample (expected wrong).
- `tests/sympy_s2_bank.py`: every answer and alt still right, every typical wrong answer wrong, student forms with a
  wrong unit wrong, cross-check collisions 0 (the questions are sent to the marker with their s2 IDs).
- `tests/s2_ui.py`: "100 mm" for 100 cm shows "Check the unit.", is marked wrong and goes in the mistakes book.
- `tests/marking-diff.test.js`: Year 9 marking unchanged (the approved list is not changed).
