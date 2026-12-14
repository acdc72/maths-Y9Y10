# Marking for Phase 3b-3: measures, clocks and probabilities (Stage 3)

For the repo owner's review (Phase 3b-3 brief, step C). Year 9, Stage 4 and Stage 2 marking do not change: every
change below is switched on by an s3-only course setting or by a field that only s3 questions have.

Most of 3b-3 is done with generated alts, as the brief prefers. The marker changes in three places, each gated:

| Change | Switched on by | Who has it |
|---|---|---|
| Units of 3b-3 read as units; a bare number right only in the answer's own unit | course setting `strictMeasures: true` | s3 only |
| "Write … in 24-hour time" / "in 12-hour time" | question field `clock: 24` or `clock: 12` | 10 s3 questions (unit 22) |
| A value is right only through a form of its own kind ("%" or not) | course setting `strictPercent: true` (from 3b-1) | s3 only |

The course is found from the question's ID prefix ("s3-…"), as for `strictUnits` (docs/marking-3a2.md) and
`strictPercent` (docs/marking-3b1.md). Year 9 IDs never match a course; s4 and s2 have neither setting, and none of
their questions has `clock`.

## 1. Units of measure (`strictMeasures`)

`strictUnits` (s2 and s3) already covers mm, cm, m, km, cm², m², km², mL, L, g, kg, h, min and s. 3b-3 adds what it did
not read as a unit: hectares (ha, hectare, hectares), cubic metres (m³, m3, "cubic metres", "m cubed"), kilolitres
(kL) and tonnes (t, tonne, tonnes).

- **Code.** `unitsIn(s, more)`: with `more` (s3) it reads m³, kL, t and ha first (`MORE_TOK`) and blanks them out of the
  string, so the "m" of m³ is not also read as metres. `unitClash` passes `more` from the course.
- **No clashes.** Checked in node: "5 t" → t, "5 times" → no unit, "6 m³" → m³, "2 ha" → ha, "3 kL" → kL,
  "2 h 30 min" → h and min, "1 t 90 kg" → t and kg, "45 min" → min (not metres). "t" is read only as a word of its own
  after a number ("5 t", "5t"), never inside a word.
- **A bare number** is right only if it is right against a form in the answer's own unit (or a form without a unit).
  So "1.3" is "Check the unit." for 1 300 g even though "1.3 kg" is an alt; "1300" and "1.3 kg" are right.
- **The unit the question names.** When the question says "in hectares", "in grams", "in litres" and so on, the
  generator writes alts in that unit only (`only=True`); otherwise it adds the same amount in the other unit of the
  family as alts (2.5 t and 2 500 kg; 1.5 L and 1 500 mL; 20 000 m² and 2 ha; and the compound "1 kg 300 g").

| Answer | Typed | Before (s3, 3b-2 marker) | After |
|---|---|---|---|
| 650 mL (alt 0.65 L) | 0.65 | right | Check the unit. |
| 1 300 g (alt 1.3 kg) | 1.3 | right | Check the unit. |
| 2.3 kg (alt 2 300 g) | 2300 | right | Check the unit. |
| 140 kg (alt 0.14 t) | 140000 | right | Check the unit. |
| 6 ha | 6 m² | Check the unit. | Check the unit. |
| 5 t | 5 kg, 5 m, 5 min | Check the unit. | Check the unit. |
| 5 t | 5 tonnes, 5t, 5 | right | right |
| 60 cm³ | 60 cm², 60 m³ | Check the unit. | Check the unit. |

**Affected:** 7 s3 questions have an alt in another unit (units 20 and 21: 650 mL, 1 150 mL, 1 300 g, 350 g, 2.3 kg,
140 kg; and unit 14's 85 cm, whose bare "850" was already "Check the unit."); 6 questions have an answer or alt in
ha, m³, kL or t. Units 1–16: no marking change (all forms of all 256 typed questions compared with main's page).

## 2. 12- and 24-hour time (`clock`)

Every time question in unit 22 says which clock it wants, and the generator writes `clock: 24` or `clock: 12` on it
(`kind: "time"`, as in s2, so the answer is compared as a time, not as text).

- **24-hour** (`clock: 24`, 7 questions). Right: 17:40, 1740, 17 40, 17.40, "17:40 hours", "1740 hours". Wrong: any
  form with am or pm ("5:40 pm"), and a 12-hour reading of the hour ("5:40"). Midnight is 00:00 or 0000; noon is 12:00
  or 1200. Code: `time24(s)` reads hh:mm, hhmm, "hh mm" and a trailing "hours"/"hrs"/"h"; am or pm gives no value.
- **12-hour** (`clock: 12`, 3 questions). Right: 8:25 am, 8:25am, 8.25 am, 8:25 a.m., 8:25 AM. Wrong: a 24-hour form
  (08:25, 0825, 21:15) and the wrong half of the day ("8:25 pm"). "8:25" without am or pm is not right (it gets the
  existing "Add am or pm." reply, from Phase 2a).
- Midnight and noon. "Write noon in 24-hour time." takes 12:00 and 1200; "noon" and "12:00 pm" are wrong there (they
  are not 24-hour forms). 00:30 takes 0030 and 00 30; "12:30 am" and "24:30" are wrong. No 3b-3 question asks for
  midnight or noon in 12-hour time; if one does, "12:00 am", "12 midnight" and "midnight" (or "12:00 pm", "noon",
  "midday") are its generated alts, as the brief asks.
- **Durations** are as in s2 (no marker change): "1 h 45 min", "1 hour 45 minutes", "1h 45min", "1 hr 45 min" and
  "105 minutes" where the question does not name the unit; "1.45 h" is wrong; "2.5 hours" is right only where the
  question allows a decimal (none in 3b-3). An answer in minutes ("How many minutes …") takes "135 min" and "135".

**Affected:** the 10 unit 22 questions with `clock`. Without the field (every other question, in every course) time
marking is as before.

## 3. Probability and the "%" rule (`strictPercent`)

A probability answer is a fraction (3/8) with the generated alts: its decimal (0.375, .375), its percentage with "%"
(37.5%, "37.5 percent", "37.5 per cent") and "3 in 8" where they are exact, the fraction words where short ("one
quarter", "one sixth"), and an unsimplified fraction is right unless the question asks for simplest form (then it gets
"Correct value, but give it in simplest form."). A question that says "as a decimal" has the decimal as its answer.

The 3b-1 rule was: a typed "%" is wrong unless the answer or an alt has one. With the "%" alts of 3b-3 that is not
enough, so the rule now says a value is right only through a form of its own kind:

- typed with "%", it must be right against a form with "%" ("3/8%" and "0.375%" are wrong for 3/8; "37.5%" is right);
- typed without "%", a number is not right only through a "%" form ("37.5" is wrong for 3/8). A percentage answer keeps
  its bare-number alt, so "25" stays right for "25%" (every such question says "as a percentage").

| Answer | Typed | Before (3b-2 marker) | After |
|---|---|---|---|
| 3/8 (alts 0.375, 37.5%) | 37.5% | right | right |
| 3/8 | 37.5 | right | wrong |
| 3/8 | 3/8%, 0.375% | right | wrong |
| 1/2 | 50 | right | wrong |
| 0.7 (alt 70%) | 0.7% | right | wrong |
| 40% (alt 40) | 40, 40 per cent | right | right |
| 0.4 (no "%" form) | 0.4% | wrong | wrong |

**Affected:** 6 s3 questions have a "%" alt on an answer that is not a percentage (all in unit 24); 6 have a percentage
answer (units 4 and 24), unchanged. Units 1–16: no marking change.

## 4. Other alts (no marker change)

- **Chance words** (word answers with their accepted forms): "impossible", "unlikely" ("not likely"), "even chance"
  ("even", "evens", "50/50", "fifty-fifty", "50-50", "equally likely"). The marker matches whole answers, so "likely"
  and "unlikely" never match each other, nor "certain" and "uncertain" (checked in node).
- **Half symbols** of a picture graph: 3.5 with "3 1/2", "3½", "3 and a half", "3 and 1/2", "three and a half".
- **Counts** keep the noun alts of 3b-1 and 3b-2 ("24 tiles", "8 vertices", "11 years old").

## 5. Checks

- `tests/s3-bank.test.js`: student forms of every typed question (Phase 3b-3: times, durations, measures and
  probabilities, with the bare number of an alt in another unit "Check the unit."); **side by side**: every Year 9, s4
  and s2 typed answer and alt (47 355 forms, each also with "%", "per cent", a unit of every kind and am/pm) is marked
  exactly as by the base ref's page; deliberate faults: s3 without `strictMeasures` ("0.65" right for 650 mL), a marker
  without the 24-hour rule ("5:40 pm" right).
- `tests/sympy_s3_bank.py`: every typed form of the generator marked as expected by the page's `markAnswer`; faults: the
  page without `strictMeasures`, without the bare-number "%" rule, and a marker that ignores `clock`.
- `tests/marking-diff.test.js`: Year 9 marking unchanged (0 changes); the s4 and s2 node suites pass unchanged.
- `tests/s3_ui.py`: the forms above typed in the browser at every size.
