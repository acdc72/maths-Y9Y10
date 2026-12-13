# Marking changes for Phase 3a-3: capacity, mass, volume and time units, and times in words (Stage 2)

For the repo owner's review (Phase 3a-3 brief, part D). Year 9 and Stage 4 marking do not change: the marking-diff
suite (`node tests/marking-diff.test.js`: 0 changes over 11 838 Year 9 question and input pairs) and a side-by-side run
of main's and this branch's `markAnswer` on every Year 9, assessment-bank and s4 question with 27 typed units and 10
time and chance phrases each (73 894 pairs, 0 differences) both pass.

Two changes to the marker in index.html, both for s2 only in effect. Everything else is done with alts written by
`tests/sympy_s2_bank.py`.

## 1. Strict units: also capacity, mass, volume and time (s2 only)

- The rule of Phase 3a-2 (docs/marking-3a2.md) is unchanged: in a course with `strictUnits: true` (s2 only, found
  from the question's ID), a unit typed after a number must be one the answer or one of its alts has, or the answer is
  **wrong** with "❌ Not quite — Check the unit.". A bare number is marked as before.
- `unitsIn` now also reads:
  - **volume:** cm³, cm3, cm^3, "cm cubed", "cubic cm", "cubic centimetre(s)", "cubic centimeter(s)". It is read first,
    so "6 cm³" is never a length in cm;
  - **capacity:** mL, ml, L, l, millilitre(s), milliliter(s), litre(s), liter(s);
  - **mass:** g, kg, gram(s), kilogram(s);
  - **time:** s, sec(s), second(s), min(s), minute(s), h, hr(s), hour(s).
- A unit must not run on into a letter, so "45 min" is minutes (never metres), "20 hundreds" is not hours and "6 cubes"
  is not a unit at all. Length and area are read as before.
- **Time units were not in the brief.** I added them because without them "120 hours" would be right for 120 minutes
  (the marker takes the unit off). "45 min", "45 mins", "45 minutes" stay right for 45 minutes; "45 m" and
  "45 hours" are "Check the unit.".
- **One more rule: the same unit with a different amount.** An alt such as "0.35 L" for 350 mL made any number typed
  with "L" pass the unit check, so "350 L" was right. Now the typed answer must be right **against an alt written in
  that same unit**: "0.35 L" is right, "350 L" and "0.35 mL" are "Check the unit.". For a length or area question of
  3a-2 nothing changes (every one of the 3a-2 strict-unit tests passes unchanged).
- When a question names the unit to answer in ("in millilitres", "How many grams …", "in litres"), only that unit is
  an alt, so the other unit is not accepted ("1.5 kg" for "How many grams are in one and a half kilograms?" is wrong).
  When it does not, the generator adds the equivalent forms: 3.5 kg also 3 1/2 kg and 3 500 g; 350 mL also 0.35 L;
  1 L 250 mL forms where the question allows them; a duration of 1 h 40 min also "1 hour 40 minutes", "100 minutes".

## 2. A clock time in words (`kind: "time"`, s2 only in effect)

- `timeMark` read only digital times (3:00, 3.00, 3:00 pm, 15:00). Now, when the typed value is not a digital time, it
  is right if it equals one of the question's own alts that is not a digital time, ignoring case, spaces and the
  apostrophe ("3 o'clock", "3 oclock", "Three O'Clock" and "3 o’clock" are the same).
- Only a question with such alts is affected: no Year 9 or s4 question has one (the marking-diff run shows 0 changes).
- Alts written by the generator: 3:00 → "3 o'clock", "three o'clock"; 7:30 → "half past 7", "half past seven"; 10:15 →
  "quarter past 10", "a quarter past 10", "quarter past ten", "a quarter past ten". A time of the form "quarter to"
  gets "quarter to 9", "a quarter to nine" in the same way (no unit 20 typed answer is one now). The L1 "Write it as a
  digital time" (8:45) and every am/pm answer take no words.
- The existing am/pm nudge is unchanged: "8:20" for 8:20 am gets "am or pm?".

## Chance words (no marker change)

`kind: "word"` with `accept`: certain, likely, unlikely, impossible, "equally likely", "even chance", "an even chance",
each also with "it is", "it's" and "its" in front; "equally likely" and "even chance" accept each other. Case does not
matter. Other answers in unit 23 are counts with nouns ("13 times", "6 outcomes") or colours ("blue", "a blue counter").

## PR #34 review: the last alts (no marker change)

Alts only, written by the generator; no question, answer, option, key, hint or figure changed, and the marker did not
need to change (every form below is right through the existing alt matching, and under `strictUnits` each short
duration form carries the same units as its own alt).

| Questions | New alts | Wrong neighbours tested |
|---|---|---|
| Unit 20 L1 3:00 (the one whole-hour typed answer) | "3", "3 oclock" | "2:00", "2", "4 oclock" |
| Unit 20 L2 1 h 40 min and 2 h 25 min | "1 hour 40", "1 hr 40", "1 h 40", "1h40m", "1h 40m", "1 h 40 m", "1 hour and 40 min" (and the same for 2 h 25 min) | "1 h 40 h", "1 h 41", "1h41m", "2 h 40 m" |
| Unit 23 L1 and L2 even-chance answers (the coin; walkers and car riders) | "50/50", "50-50", "50 50", "fifty-fifty", "fifty fifty", "a 50/50 chance" | "50/60", "likely", "unlikely" |
| Unit 23 L1 and L2 unlikely answers (the 5-part spinner; the vowel spinner) | "not likely", "it is not likely", "it's not likely", "its not likely" | "likely", "not unlikely" |
| Unit 21 L2 4.5 circles | "4 and a half", "four and a half" | "5 and a half", "four and a quarter" |

Cross-check collisions stay 0 (sympy suite and `tests/s2-bank.test.js`).

## Before and after (s2)

| Answer | Typed | Before (main's marker) | Now |
|---|---|---|---|
| 350 mL | 350 L | right | wrong, "Check the unit." |
| 350 mL | 0.35 mL | right | wrong, "Check the unit." |
| 350 mL | 350 g | right | wrong, "Check the unit." |
| 350 mL | 350 mL, 350ml, 0.35 L, 350, 350 millilitres | right | right |
| 4 000 mL | 4000 L | right | wrong, "Check the unit." |
| 4 000 mL | 4000 mL, 4000 | right | right |
| 1 500 g ("How many grams …") | 1500 kg | right | wrong, "Check the unit." |
| 1 500 g ("How many grams …") | 1.5 kg | wrong | wrong |
| 3.5 kg | 3.5 g, 3500 kg | right | wrong, "Check the unit." |
| 3.5 kg | 3 1/2 kg, 3500 g, 3.5 kilograms | right | right |
| 6 cm³ | 6 cm, 6 mL | right | wrong, "Check the unit." |
| 6 cm³ | 6 cm³, 6 cm3, 6 cubic centimetres, 6 cubes, 6 | right | right |
| 120 minutes | 120 hours, 120 s | right | wrong, "Check the unit." |
| 120 minutes | 120 min, 120 mins, 120 | right | right |
| 1 h 40 min | 100 hours | right | wrong, "Check the unit." |
| 1 h 40 min | 1 h 40 min, 1 hour 40 minutes, 100 minutes | right | right |
| 3:00 | 3 o'clock, three oclock | wrong | right |
| 7:30 | half past 7, half past seven | wrong | right |
| 7:30 | half past 8 | wrong | wrong |
| 10:15 | quarter past 10, a quarter past ten | wrong | right |
| 10:15 | quarter to 10 | wrong | wrong |
| 6 (faces) | 6 kg, 6 min, 6 mL | right | wrong, "Check the unit." |
| 6 (faces) | 6 faces | right | right |
| 4 cm | 4 min | right | wrong, "Check the unit." |

## How many s2 questions each rule affects

Counted by running main's marker and this branch's on this branch's content/s2.js (`tests/output/cmp-s2.js`, not
committed): a question counts in a column when its answer's number, typed with a unit of that kind, is marked
differently. Every change is from right to "Check the unit." for a wrongly typed unit, except the last column, which
is from wrong to right. No alt and no answer changed from right to wrong (the generator and `tests/s2-bank.test.js`
check every one).

| Unit | Typed questions | Capacity units | Mass units | Volume units | Time units | Length units | Time in words |
|---|---|---|---|---|---|---|---|
| 1 | 16 | 15 | 15 | 0 | 15 | 0 | 0 |
| 2 | 16 | 15 | 15 | 0 | 15 | 0 | 0 |
| 3 | 16 | 15 | 15 | 0 | 15 | 0 | 0 |
| 4 | 16 | 15 | 15 | 0 | 15 | 0 | 0 |
| 5 | 16 | 16 | 16 | 0 | 16 | 0 | 0 |
| 6 | 16 | 16 | 16 | 0 | 16 | 0 | 0 |
| 7 | 16 | 16 | 16 | 0 | 16 | 0 | 0 |
| 8 | 16 | 16 | 16 | 0 | 16 | 0 | 0 |
| 9 | 16 | 15 | 15 | 0 | 15 | 0 | 0 |
| 10 | 16 | 15 | 15 | 0 | 15 | 0 | 0 |
| 11 | 16 | 14 | 14 | 10 | 14 | 0 | 0 |
| 12 | 16 | 3 | 3 | 0 | 3 | 0 | 0 |
| 13 | 16 | 6 | 6 | 0 | 6 | 0 | 0 |
| 14 | 16 | 8 | 8 | 0 | 8 | 0 | 0 |
| 15 | 16 | 7 | 7 | 0 | 7 | 0 | 0 |
| 16 | 16 | 12 | 12 | 1 | 12 | 0 | 0 |
| 17 | 16 | 12 | 12 | 0 | 12 | 0 | 0 |
| 18 | 16 | 13 | 13 | 0 | 13 | 2 | 0 |
| 19 | 16 | 14 | 14 | 0 | 14 | 0 | 0 |
| 20 | 16 | 8 | 8 | 0 | 8 | 0 | 3 |
| 21 | 16 | 15 | 15 | 0 | 15 | 0 | 0 |
| 22 | 16 | 14 | 14 | 0 | 14 | 0 | 0 |
| 23 | 16 | 7 | 7 | 0 | 7 | 0 | 0 |
| all | 368 | 287 | 287 | 11 | 287 | 2 | 3 |

- **Capacity, mass and time units, 287 questions each:** every typed s2 answer that is a number (a count, a length, an
  area, a missing value) or a capacity, mass or duration; "6 kg" for 6 faces was right and is now "Check the unit.".
  Word, grid-reference and clock-time answers are not affected (their typed text is not a number with a unit).
- **Volume units, 11 questions:** 10 length answers in unit 11 and 1 area answer in unit 16, where "cm3" used to be read
  as cm ("35 cm3" was right for 35 cm).
- **Length units, 2 questions:** the unit 18 volume answers, where "6 cm" was right for 6 cm³.
- **Time in words, 3 questions:** unit 20 L1 3:00, 7:30 and 10:15.

## Tests

- `tests/s2-bank.test.js`: the strict-unit forms of 3a-2 plus capacity, mass, volume and time forms; "35 min",
  "35 minutes", "35 mins" right and "35 m", "35 hours" "Check the unit." for a duration; chance words; the same
  questions as s4 or Year 9 are marked exactly as without the rule; a deliberate fault (s2 without `strictUnits` would
  accept "4 mm" for 4 cm and "350 L" for 350 mL).
- `tests/sympy_s2_bank.py`: every answer and alt right, the typical wrong forms of each kind wrong (another unit, one
  more, the other time of day, a word time an hour off), the student forms of every unit.
- `tests/s2_ui.py`: "350ml", "3500 g", "6 cm3", "1 hour 40 minutes", "three o'clock", "half past 7", "8.20 am" and
  "it's unlikely" typed in the browser are right; "350 L" and "120 hours" are "Check the unit.".
- `tests/marking-diff.test.js`: Year 9 unchanged (0 changes, the approved list untouched).
