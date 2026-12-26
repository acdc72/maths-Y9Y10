# Stage 3 (Years 5–6) questions — review list

Branch `feature/stage3-3b3` (Phase 3b-1, units 1–8; Phase 3b-2, units 9–16; Phase 3b-3, units 17–24). This file lists every question of the s3 course for the repo owner
to solve by hand. Everything below the "generated" line is written by `python tests/sympy_s3_bank.py --write`; edit
the generator, never that part.

## Source and scope

- **Source:** the Stage 3 rows of the owner's content map (sheet "Content map", in sheet order = units 1–24). The map's
  L1/L2/L3 examples show only the style and level: no example is copied, and every question has new numbers and a new
  context. The map file is never committed.
- **Phase 3b-1:** units 1–8 (Number and algebra: numbers of any size and rounding, integers, decimals to 3 places,
  fractions, decimals and percentages, adding and subtracting, decimal problems, factors, multiples and primes, and
  multiplying and dividing larger numbers and decimals). All 24 unit numbers and titles are fixed now (the table
  below), so a unit's number never changes.
- **Phase 3b-2:** units 9–16 (order of operations and number sentences, comparing and adding fractions, related
  denominators and fractions of amounts, coordinates in the first quadrant and in all four quadrants, length,
  perimeter and metric units, angles, and shapes and transformations). Units 1–8 are byte-identical to main.
- **Phase 3b-3:** units 17–24 (area of rectangles, with cm², m² and hectares; area of parallelograms and triangles by
  splitting and rearranging; prisms, pyramids and nets; volume and capacity, with 1 cm³ = 1 mL taught in unit 20's
  Summary and the map's tank-in-litres question kept as an L2 skill with new numbers; mass and its units; 12- and
  24-hour time, timetables and durations; graphs with scales, line graphs and timelines; chance, with probability as a
  fraction, decimal or percentage and observed vs expected results, one-step experiments only). Units 1–16 are
  byte-identical to main.
- **Parts and years:** each unit has the map's part: A = Year 5, B = Year 6, A/B = Years 5–6 (shown on the unit card).
  The map's check notes are followed: percentages are in unit 4 (Part B: benchmark percentages such as 10%, 25% and 50%, and
  their use for discounts); unit 7 (Part A) multiplies at most 4 digits by 1 digit or 2–3 digits by 2 digits (no
  4-digit × 2-digit); in unit 8 every division by a 2-digit number is solved without a calculator by halving or
  doubling both numbers (or by simplifying first), and the worked hint shows it. Unit 10's L3 compares non-unit
  fractions (a Part B skill, allowed at L3 by the check note); unit 16 classifies shapes and their symmetry (Part A)
  and transforms, cuts and rearranges them (Part B).
- **Visible (Phase 3b-3).** s3 is `ready: true`: the course picker shows Year 9, Years 7–8, Years 3–4 and Years 5–6, and
  s3 is saved, synced and counted in the daily goal exactly like s2. (In Phases 3b-1 and 3b-2 it was hidden.)

## Writing rules

- Years 5–6 wording, Australian spelling (metres, litres), made-up first names from many backgrounds, no NESA wording
  and no NESA sample-test question. Dollars and cents are written $18.50; temperatures −5 °C with a real minus sign.
- Every number of 4 or more digits uses a narrow no-break space (U+202F) as the thousands separator (4 060 012), in
  questions, hints, answers, options and cards. The marker strips spaces and commas, so 4060012, 4 060 012 and
  4,060,012 are all right.
- **Levels:** 8 L1 (school level), 8 L2 (two-step) and 6 L3 (OC level) a unit; a practice set is 6 L1 + 5 L2 + 4 L3.
  Every L3 question is multiple choice with 5 different options: the right one and four real mistakes (each shown with
  its reason below). Each letter A–E is the key 5 to 14 times across the 48 L3 questions of each phase and 22 to 36
  times across all 144; the keys of an earlier phase never move.
- **Strategy tags:** the s2 list, plus the map's new unit strategies "Lowest common multiple" (unit 7), "Simplify
  before calculating" (unit 8), "Benchmark fractions" (unit 10) and, in 3b-3, "Subtract areas" (unit 17), "Split and
  rearrange" (unit 18), "Displacement" (unit 20), "Unit rate" (unit 21), "Find the rate" (unit 23) and "Expected =
  probability × trials" (unit 24).
- **Summary cards:** 3 or 4 a unit, each with a worked example and a common mistake.

## Answer forms (typed questions)

- A negative answer is written −5; "-5", "–5", "negative 5" and "minus 5" are right, "5" is wrong. A temperature
  answer also takes "−5°C", "−5 degrees" and the bare number.
- A decimal takes a missing leading zero (.36) and extra trailing zeros (0.360) unless the question asks for a number
  of decimal places.
- A fraction answer takes its words too where they are short ("three quarters"). "Write 10% as a fraction." asks for
  the fraction in simplest form (`form: "fraction"`, `simplest: true`, docs/marking-2a.md): "0.1" gets "Give it as a
  fraction.", "10/100" gets "Correct value, but give it in simplest form.", "1/10" and "one tenth" are right.
- A percentage answer is written 25%; "25 %", "25 percent" and "25 per cent" are right. Every percentage question says
  "as a percentage", so the bare "25" is right too. A typed "%" on an answer that is not a percentage is wrong: "0.4%"
  for 0.4 and "8%" for $8 (docs/marking-3b1.md).
- Money takes $5.75 and 5.75 (whole dollars also $12.00). A measure takes its unit or the bare number; another unit is
  "Check the unit." (strict units, as in s2).
- A rounding question ("Round … to the nearest …") accepts only the rounded value: the unrounded number is wrong.
- Phase 3b-3 (docs/marking-3b3.md). An area, volume, capacity or mass is written with its unit (40 cm², 6 ha, 60 cm³,
  2.5 L, 5 t); "cm2", "40 square centimetres", "6 hectares", "5 tonnes" and the bare number are right. When the question
  names the unit to answer in, only that unit is right; otherwise the same amount in another unit is an alt (1 300 g
  with "1.3 kg" and "1 kg 300 g"). Another unit, or the number of an alt in another unit typed bare ("1.3" for 1 300 g),
  gets "Check the unit.".
- A time says which clock it wants. "Write … in 24-hour time": 17:40, 1740, 17 40, "17:40 hours" and "1740 hours" are
  right; "5:40 pm" is wrong. Midnight is 00:00, noon 12:00. "Write … in 12-hour time": 8:25 am, 8:25am, 8.25 am and
  8:25 a.m. are right; "08:25", "8:25" and "8:25 pm" are wrong.
- A duration is written 1 h 45 min; "1 hour 45 minutes", "1h 45min" and "105 minutes" are right; "1.45 h" is wrong. An
  answer in minutes takes "135 min" and "135".
- A probability is a fraction (3/8), with its decimal (0.375), its percentage with "%" (37.5%, "37.5 per cent") and
  "3 in 8" where they are exact; "6/16" is right unless the question asks for simplest form. "37.5" without "%" and
  "3/8%" are wrong. Chance words: "impossible", "unlikely" (with "not likely") and "even chance" (with "50/50",
  "fifty-fifty", "equally likely").
- A reading between symbols of a picture graph is written 3.5; "3 1/2", "3½" and "3 and a half" are right.
- A mixed number is written 1 2/9; "1 and 2/9" is right too. A question that says "Write it as a mixed number" gives
  "3/2" or "1.5" the reply "Give it as a mixed number." (`form: "mixed"`).
- An angle is written 120°; "120", "120 °", "120 degrees" and "120 deg" are right; "120%" is wrong and "120 cm" gets
  "Check the unit.".
- A point is written (3, −2); "(3,-2)", "(3 , -2)" and "3, -2" are right; the swapped "(−2, 3)" is wrong.

## Figures

Existing types only: three number lines (unit 2, from −5 to 5; unit 3, two zoomed lines in hundredths) and one hundred
grid (`squares`, unit 4) in units 1–8. Units 9–16: a fraction bar (unit 10); 18 numbered coordinate grids (units 12
and 13: the Stage 3 "Use the grid" exception, docs/diagram-audit.md 5.13, REQUIRED, every point labelled with its letter
only); two rulers and two rectilinear shapes (unit 14); ten angles at a point (`angpoint`, unit 15); two polygons, two
`squares` figures and a grid map (unit 16). No figure gaps in units 1–16.

Units 17–24 (40 figures, existing types only): parallelograms and rectangles (`quad`, 4), a triangle and two
right-angled triangles (units 17 and 18; drawn to scale, base and height marked), a `squares` figure and a rectilinear
shape (unit 17); five nets (three cubes, a triangular prism, a rectangular prism; unit 19); three solids (`solid`: two
boxes and a cube) and a measuring jug (unit 20); a kitchen-scale dial (unit 21); a clock and three timetables (tables,
unit 22); three column graphs, four picture graphs (many-to-one keys and half symbols), two dot plots, four line graphs
and three timelines (unit 23, ages, not years); a fraction bar (unit 24). The answer is never in a figure or its alt text,
except where the question reads the figure: a bar, a table cell, a jug level, a dial reading, a point of a line graph or
a named event on a timeline is data, as in s2.

## Figure gaps (3b-3)

Each question below is written without the figure; it reads fully in words.

- **Spinner with several colours** (unit 24, three questions: "A spinner has 10 equal parts: 3 red, 4 blue and 3
  green …"). A one-colour spinner is drawn as a fraction circle (unit 24 L1); the engine has no spinner with parts in
  several colours.
- **Pyramid as a solid** (unit 19). `solid` draws boxes, cubes, prisms, cylinders, cones and spheres, but no pyramid;
  the pyramid questions count faces, edges and vertices in words (a pyramid's net exists but is not needed).
- **Balance scale** (unit 21). Mass is read from a kitchen-scale dial; comparing two masses on a balance is in words.
- **Protractor** (unit 15, known gap from Phase 3b-2): no protractor figure.

No protractor figure. Unit 15 uses angpoint with given sizes; protractor reading is a known gap. Every angle is drawn
to scale (within 1°); a given angle is labelled with its size; the unknown with a letter or "?", never its size, and
the answer is not in the figure or its alt text.

<!-- generated by tests/sympy_s3_bank.py --write: everything below this line -->

## Units

| Unit | Title | Outcome | Part | Year | Phase | Built |
|---|---|---|---|---|---|---|
| 1 | Numbers of any size; rounding | MA3-RN-01 | A | Year 5 | 3b-1 | yes |
| 2 | Integers | MA3-RN-01 | B | Year 6 | 3b-1 | yes |
| 3 | Decimals to 3 places | MA3-RN-02 | A | Year 5 | 3b-1 | yes |
| 4 | Fractions, decimals, percentages; % of a quantity | MA3-RN-03 | B | Year 6 | 3b-1 | yes |
| 5 | Adding and subtracting numbers of any size | MA3-AR-01 | A | Year 5 | 3b-1 | yes |
| 6 | Decimals and problem solving | MA3-AR-01 | B | Year 6 | 3b-1 | yes |
| 7 | Factors, multiples, primes; written methods | MA3-MR-01 | A | Year 5 | 3b-1 | yes |
| 8 | Larger numbers and decimals (multiplying and dividing) | MA3-MR-01 | B | Year 6 | 3b-1 | yes |
| 9 | Number sentences; order of operations | MA3-MR-02 | B | Year 6 | 3b-2 | yes |
| 10 | Comparing; same-denominator addition | MA3-RQF-01 | A | Year 5 | 3b-2 | yes |
| 11 | Related denominators; fraction of a quantity | MA3-RQF-01, MA3-RQF-02 | B | Year 6 | 3b-2 | yes |
| 12 | Coordinates (first quadrant) | MA3-GM-01 | A | Year 5 | 3b-2 | yes |
| 13 | Coordinates (four quadrants) | MA3-GM-01 | B | Year 6 | 3b-2 | yes |
| 14 | Length, perimeter and metric units | MA3-GM-02 | A/B | Years 5–6 | 3b-2 | yes |
| 15 | Angles | MA3-GM-03 | A/B | Years 5–6 | 3b-2 | yes |
| 16 | Properties and transformations | MA3-2DS-01 | A/B | Years 5–6 | 3b-2 | yes |
| 17 | Area of rectangles | MA3-2DS-02 | A | Year 5 | 3b-3 | yes |
| 18 | Area of parallelograms and triangles | MA3-2DS-03 | B | Year 6 | 3b-3 | yes |
| 19 | Prisms, pyramids and nets | MA3-3DS-01 | A/B | Years 5–6 | 3b-3 | yes |
| 20 | Volume and capacity | MA3-3DS-02 | A/B | Years 5–6 | 3b-3 | yes |
| 21 | Mass | MA3-NSM-01 | A/B | Years 5–6 | 3b-3 | yes |
| 22 | 12- and 24-hour time; duration | MA3-NSM-02 | A/B | Years 5–6 | 3b-3 | yes |
| 23 | Graphs with scales; line graphs and timelines | MA3-DATA-01, MA3-DATA-02 | A/B | Years 5–6 | 3b-3 | yes |
| 24 | Chance experiments; probability from 0 to 1 | MA3-CHAN-01 | A/B | Years 5–6 | 3b-3 | yes |

## Questions

528 questions in 24 units (8 L1, 8 L2, 6 L3 each). Every answer, alt and option below was computed from the
question's numbers in tests/sympy_s3_bank.py and parsed back to the same value. Every L3 question is multiple choice;
the key is in bold and each wrong option shows the mistake it comes from.

L3 keys: A 27, B 27, C 36, D 27, E 27 (units 1–8: A 8, B 12, C 8, D 12, E 8; units 9–16: A 11, B 7, C 14, D 6, E 10; units 17–24: A 8, B 8, C 14, D 9, E 9).

### Unit 1 Numbers of any size; rounding (MA3-RN-01, Part A, Year 5)

Summary cards: Place value to millions; Rounding; Comparing large numbers; Count the opposite.

#### `s3-117pfdv` · L1 · Spot the structure

- **Question:** Write four million, sixty thousand and twelve as a number.
- **Answer:** 4 060 012
- **Alts:** 4060012
- **Hint:** Four million is 4 000 000. Sixty thousand is 60 000. Twelve is 12. 4 000 000 + 60 000 + 12 = 4 060 012.

#### `s3-1m4irqx` · L1 · Spot the structure

- **Question:** What is the value of the digit 8 in 3 815 406?
- **Answer:** 800 000
- **Alts:** 800000
- **Hint:** In 3 815 406 the 8 is in the hundred thousands place. So it is worth 8 hundred thousands = 800 000.

#### `s3-0g6ts3n` · L1 · Number line

- **Question:** Round 73 519 to the nearest thousand.
- **Answer:** 74 000
- **Alts:** 74000
- **Hint:** The thousands digit is 3. The digit to its right (hundreds) is 5. 5 or more: round up. 73 519 → 74 000.

#### `s3-1o5n06h` · L1 · Number line

- **Question:** Round 6 847 to the nearest hundred.
- **Answer:** 6 800
- **Alts:** 6800
- **Hint:** The hundreds digit is 8. The tens digit is 4. 4 or less: keep the 8. 6 847 → 6 800.

#### `s3-1smntfv` · L1 · Spot the structure

- **Question:** Which number is larger: 1 090 000 or 999 999?
- **Answer:** 1 090 000
- **Alts:** 1090000
- **Hint:** 1 090 000 has 7 digits. 999 999 has 6 digits. More digits means larger. So 1 090 000 is larger.

#### `s3-13v64ef` · L1 · Spot the structure

- **Question:** What number is 100 000 more than 2 350 000?
- **Answer:** 2 450 000
- **Alts:** 2450000
- **Hint:** 100 000 more adds 1 to the hundred thousands digit. 2 350 000 + 100 000 = 2 450 000.

#### `s3-0wf9w4d` · L1 · Spot the structure

- **Question:** How many thousands are in 45 000?
- **Answer:** 45
- **Alts:** 45 thousand, 45 thousands
- **Hint:** 45 000 = 45 × 1 000. So there are 45 thousands.

#### `s3-164praa` · L1 · Number line

- **Question:** Round 2 649 501 to the nearest million.
- **Answer:** 3 000 000
- **Alts:** 3000000
- **Hint:** The millions digit is 2. The hundred thousands digit is 6. 5 or more: round up to 3 millions. 2 649 501 → 3 000 000.

#### `s3-1wsjrw6` · L2 · Spot the structure

- **Question:** What is 10 000 more than 3 994 500?
- **Answer:** 4 004 500
- **Alts:** 4004500
- **Hint:** Adding 10 000 adds 1 to the ten thousands digit, which is 9. 9 + 1 = 10 ten thousands = 1 hundred thousand more. 3 994 500 + 10 000 = 4 004 500.

#### `s3-00z0bqj` · L2 · Number line

- **Question:** A whole number rounds to 8 000 when it is rounded to the nearest thousand. What is the smallest it could be?
- **Answer:** 7 500
- **Alts:** 7500
- **Hint:** Numbers from halfway between 7 000 and 8 000 round up to 8 000. Halfway is 7 500. So the smallest is 7 500.

#### `s3-136r9wf` · L2 · Number line

- **Question:** What is the largest whole number that rounds to 50 000 when it is rounded to the nearest ten thousand?
- **Answer:** 54 999
- **Alts:** 54999
- **Hint:** Halfway between 50 000 and 60 000 is 55 000, which rounds up to 60 000. The whole number just before it is 54 999.

#### `s3-1gh21i7` · L2 · Spot the structure

- **Question:** 5 207 340 = 5 000 000 + ☐ + 7 000 + 340. What number goes in the box?
- **Answer:** 200 000
- **Alts:** 200000
- **Hint:** 5 207 340 has 5 millions, 2 hundred thousands, 0 ten thousands, 7 thousands and 340. The missing part is 2 hundred thousands = 200 000.

#### `s3-1koeads` · L2 · Spot the structure

- **Question:** What number is 3 millions and 25 hundred thousands?
- **Answer:** 5 500 000
- **Alts:** 5500000
- **Hint:** 25 hundred thousands = 2 500 000, which is 2 millions and 5 hundred thousands. 3 000 000 + 2 500 000 = 5 500 000.

#### `s3-1tz3dtf` · L2 · Work step by step

- **Question:** Leila rounds 48 652 to the nearest hundred. Ben rounds it to the nearest thousand. How far apart are their answers?
- **Answer:** 300
- **Alts:** (none)
- **Hint:** Leila: 48 652 → 48 700. Ben: 48 652 → 49 000. 49 000 − 48 700 = 300.

#### `s3-0ow8c94` · L2 · Count the opposite

- **Question:** How many whole numbers from 1 to 50 do not have the digit 3?
- **Answer:** 36
- **Alts:** 36 number, 36 numbers
- **Hint:** Count the ones that do have a 3: 3, 13, 23, 43 and 30 to 39. That is 4 + 10 = 14 numbers. 50 − 14 = 36.

#### `s3-15n7nfc` · L2 · List systematically

- **Question:** Put 2 040 500, 2 405 000, 2 045 000 and 2 400 500 in order from smallest to largest. Which number is third?
- **Answer:** 2 400 500
- **Alts:** 2400500
- **Hint:** All have 2 millions. Compare the hundred thousands: 0, 4, 0, 4. In order: 2 040 500, 2 045 000, 2 400 500, 2 405 000. The third is 2 400 500.

#### `s3-1it1yag` · L3 · Count the opposite

- **Question:** How many whole numbers from 1 to 500 have the digit 4 at least once?
- **Options:** A 50 (counted only the numbers that end in 4) · B 76 (forgot 400 to 499) · C 100 (counted only 400 to 499) · **D 176** (right) · E 324 (counted the numbers with no 4 and stopped there)
- **Answer:** D
- **Hint:** Count the opposite: numbers from 1 to 500 with no 4. 0 to 399: 4 hundreds digits × 9 × 9 = 324 (0 included), so 323 from 1 to 399. 500 has no 4, and 400 to 499 all have a 4: 324 numbers have no 4. 500 − 324 = 176. So the answer is D: 176.

#### `s3-1w9sifc` · L3 · Guess and check

- **Question:** Use each of the digits 0, 1, 2, 5, 7 and 9 once. Which 6-digit number is closest to 500 000?
- **Options:** **A 501 279** (right) · B 502 179 (swapped the 1 and the 2) · C 510 279 (put the 1 in the ten thousands place) · D 512 790 (put the 0 last instead of second) · E 975 210 (the largest number you can make)
- **Answer:** A
- **Hint:** Start with 5 and make the rest as small as you can: 5 0 1 2 7 9. 501 279 is 1 279 more than 500 000. The best below is 297 510, which is 202 490 less. So the closest is 501 279. So the answer is A: 501 279.

#### `s3-1caaeso` · L3 · Work step by step

- **Question:** A number rounds to 3 600 000 to the nearest hundred thousand and to 3 550 000 to the nearest ten thousand. Which number could it be?
- **Options:** A 3 540 000 (it rounds to 3 500 000 to the nearest hundred thousand) · B 3 545 100 (it rounds to 3 500 000 to the nearest hundred thousand) · C 3 548 200 (it rounds to 3 500 000 to the nearest hundred thousand) · D 3 549 999 (it rounds to 3 500 000 to the nearest hundred thousand) · **E 3 552 900** (right)
- **Answer:** E
- **Hint:** To the nearest ten thousand it is 3 550 000: it is from 3 545 000 to 3 554 999. To the nearest hundred thousand it is 3 600 000: it is 3 550 000 or more. Only 3 552 900 fits both. So the answer is E: 3 552 900.

#### `s3-0xnieyj` · L3 · Work step by step

- **Question:** Two towns have 128 640 and 96 380 people. Round each number to the nearest thousand, then find the difference.
- **Options:** A 225 000 (added the rounded numbers) · **B 33 000** (right) · C 32 260 (did not round) · D 32 000 (subtracted first, then rounded) · E 30 000 (rounded to the nearest ten thousand)
- **Answer:** B
- **Hint:** 128 640 → 129 000. 96 380 → 96 000. 129 000 − 96 000 = 33 000. So the answer is B: 33 000.

#### `s3-0b7iqlj` · L3 · List systematically

- **Question:** What is the smallest 7-digit number that has 7 different digits?
- **Options:** **A 1 023 456** (right) · B 1 023 465 (swapped the last two digits) · C 1 032 456 (swapped the 2 and the 3) · D 1 203 456 (put the 0 third instead of second) · E 1 234 567 (forgot that 0 can go second)
- **Answer:** A
- **Hint:** The first digit cannot be 0, so it is 1. Then use the smallest digits left in order: 0, 2, 3, 4, 5, 6. So the number is 1 023 456. So the answer is A: 1 023 456.

#### `s3-10omba9` · L3 · Number line

- **Question:** A number line goes from 0 to 1 000 000 in 10 equal gaps. An arrow points halfway between the 6th and 7th marks after 0. What number does it point to?
- **Options:** A 60 000 (took the 6th mark, with gaps of 10 thousand) · B 65 000 (took each gap as 10 thousand) · C 550 000 (counted 0 as the first mark) · D 600 000 (took the 6th mark) · **E 650 000** (right)
- **Answer:** E
- **Hint:** Each gap is 1 000 000 ÷ 10 = 100 000. The 6th mark is 600 000 and the 7th is 700 000. Halfway between them is 650 000. So the answer is E: 650 000.

### Unit 2 Integers (MA3-RN-01, Part B, Year 6)

Summary cards: Negative numbers; Temperature changes; Steps across zero.

#### `s3-1f7v06b` · L1 · Number line

- **Question:** Which is colder, −7 °C or −3 °C?
- **Answer:** −7 °C
- **Alts:** −7, −7°C, −7 degrees, −7 degrees Celsius, -7, negative 7, minus 7, -7 degrees, negative 7 degrees, minus 7 degrees, -7 °C, -7°C
- **Hint:** −7 is further left of 0 than −3. So −7 °C is colder.

#### `s3-00hwzno` · L1 · Number line

- **Question:** What number is 4 less than 1?
- **Answer:** −3
- **Alts:** -3, negative 3, minus 3
- **Hint:** Start at 1 and count back 4: 0, −1, −2, −3. So it is −3.

#### `s3-02yy6ip` · L1 · Number line

- **Question:** Which is greater: −8 or −12?
- **Answer:** −8
- **Alts:** -8, negative 8, minus 8
- **Hint:** −8 is closer to 0 than −12, so it is further right. So −8 is greater.

#### `s3-0bb2my1` · L1 · Number line

- **Question:** The number line goes from −5 to 5. What number is at the question mark?
- **Answer:** −3
- **Alts:** -3, negative 3, minus 3
- **Figure:** number line −5 to 5, step 1, "?" at −3 (REQUIRED)
- **Hint:** Each gap is 1. The question mark is 3 gaps left of 0. So it is −3.

#### `s3-04anpej` · L1 · Number line

- **Question:** It is 2 °C. The temperature falls 6 degrees. What is the new temperature?
- **Answer:** −4 °C
- **Alts:** −4, −4°C, −4 degrees, −4 degrees Celsius, -4, negative 4, minus 4, -4 degrees, negative 4 degrees, minus 4 degrees, -4 °C, -4°C
- **Hint:** Start at 2 and count back 6. 2 steps to 0, then 4 more: −4. So it is −4 °C.

#### `s3-16s534y` · L1 · Number line

- **Question:** Which number is the smallest: 3, −1, 0 or −10?
- **Answer:** −10
- **Alts:** -10, negative 10, minus 10
- **Hint:** The smallest number is the one furthest left on the number line. −10 is furthest left.

#### `s3-0t2os2i` · L1 · Number line

- **Question:** What number is 5 more than −2?
- **Answer:** 3
- **Alts:** (none)
- **Hint:** Start at −2 and count on 5: −1, 0, 1, 2, 3. So it is 3.

#### `s3-15pwla1` · L1 · Number line

- **Question:** Which integer is 1 less than −9?
- **Answer:** −10
- **Alts:** -10, negative 10, minus 10
- **Hint:** 1 less means one step left. One step left of −9 is −10.

#### `s3-0v28vbm` · L2 · Number line

- **Question:** At 6 am it is −5 °C. By noon it is 7 degrees warmer. What is the temperature at noon?
- **Answer:** 2 °C
- **Alts:** 2, 2°C, 2 degrees, 2 degrees Celsius
- **Hint:** −5 + 7: 5 steps up to 0, then 2 more. So it is 2 °C.

#### `s3-1tjx3n9` · L2 · Number line

- **Question:** The coldest it got today was −6 °C and the warmest was 9 °C. How many degrees apart are they?
- **Answer:** 15 °C
- **Alts:** 15, 15°C, 15 degrees, 15 degrees Celsius
- **Hint:** From −6 to 0 is 6 degrees. From 0 to 9 is 9 degrees. 6 + 9 = 15.

#### `s3-0ywmg1l` · L2 · Number line

- **Question:** A lift is at floor 3. It goes down 5 floors, then up 1 floor. The ground floor is 0. Which floor is it on now?
- **Answer:** −1
- **Alts:** -1, negative 1, minus 1
- **Hint:** 3 − 5 = −2. −2 + 1 = −1. So it is on floor −1.

#### `s3-1j2hhyj` · L2 · Number line

- **Question:** What is −4 + 10 − 3?
- **Answer:** 3
- **Alts:** (none)
- **Hint:** −4 + 10 = 6. 6 − 3 = 3.

#### `s3-044azek` · L2 · Number line

- **Question:** What number is halfway between −6 and 2?
- **Answer:** −2
- **Alts:** -2, negative 2, minus 2
- **Hint:** From −6 to 2 is 8 steps. Half of 8 is 4. −6 + 4 = −2.

#### `s3-0sarpxs` · L2 · Number line

- **Question:** Start at −7 on a number line. Jump 4 to the right, then 9 to the left. Where do you land?
- **Answer:** −12
- **Alts:** -12, negative 12, minus 12
- **Hint:** −7 + 4 = −3. −3 − 9 = −12.

#### `s3-1asuxf8` · L2 · List systematically

- **Question:** How many integers are there from −3 to 4, counting both −3 and 4?
- **Answer:** 8
- **Alts:** 8 integer, 8 integers
- **Hint:** −3, −2, −1, 0, 1, 2, 3, 4. That is 3 negative numbers, 0, and 4 positive numbers: 8.

#### `s3-10norxz` · L2 · Number line

- **Question:** Four nights were −2 °C, 1 °C, −5 °C and 0 °C. What is the difference between the warmest night and the coldest night?
- **Answer:** 6 °C
- **Alts:** 6, 6°C, 6 degrees, 6 degrees Celsius
- **Hint:** The warmest was 1 °C and the coldest was −5 °C. From −5 to 0 is 5, and from 0 to 1 is 1. 5 + 1 = 6.

#### `s3-0yremcn` · L3 · Number line

- **Question:** A lift starts at floor 2. It goes down 6 floors, up 3 floors, then down 4 floors. The ground floor is 0. Which floor does it stop at?
- **Options:** A −11 (treated every move as down) · **B −5** (right) · C −1 (forgot the last move down) · D 5 (lost the minus sign) · E 15 (added every number)
- **Answer:** B
- **Hint:** 2 − 6 = −4. −4 + 3 = −1. −1 − 4 = −5. So the answer is B: −5.

#### `s3-0zufx5g` · L3 · Number line

- **Question:** At midnight it was −8 °C. It got 3 degrees warmer every hour for 5 hours. What was the temperature then?
- **Options:** A −23 °C (went down instead of up) · B −5 °C (counted only one hour) · C 0 °C (added 3 and 5 instead of multiplying) · D 4 °C (counted only 4 hours) · **E 7 °C** (right)
- **Answer:** E
- **Hint:** 5 hours × 3 degrees = 15 degrees warmer. −8 + 15 = 7. So the answer is E: 7 °C.

#### `s3-1v620kb` · L3 · Number line

- **Question:** Two integers are 9 apart on a number line. One of them is −4. The other one is greater than 0. What is it?
- **Options:** A −13 (went left instead of right) · B 4 (counted only the steps to 0) · **C 5** (right) · D 9 (counted 9 from 0) · E 13 (took −4 as 4)
- **Answer:** C
- **Hint:** Start at −4 and count 9 to the right. 4 steps to 0, then 5 more. So the other integer is 5. So the answer is C: 5.

#### `s3-16s8ey9` · L3 · Number line

- **Question:** What number is halfway between −15 and 7?
- **Options:** A −11 (took 7 as −7) · B −8 (added the numbers but did not halve) · **C −4** (right) · D 4 (lost the minus sign) · E 11 (gave half the distance, not the number)
- **Answer:** C
- **Hint:** From −15 to 7 is 15 + 7 = 22 steps. Half of 22 is 11. −15 + 11 = −4. So the answer is C: −4.

#### `s3-0thmrlz` · L3 · Spot the structure

- **Question:** A pattern goes 14, 9, 4, −1, … What is the 7th number?
- **Options:** A 16 (lost the minus sign) · B −10 (took away 4 each time) · C −11 (gave the 6th number) · **D −16** (right) · E −21 (gave the 8th number)
- **Answer:** D
- **Hint:** Each number is 5 less than the one before. The 7th number is 6 steps after 14: 14 − 6 × 5 = 14 − 30 = −16. So the answer is D: −16.

#### `s3-04fdj96` · L3 · Work step by step

- **Question:** In Town A it was 4 °C. Town B was 17 degrees warmer than Town A. Town C was 22 degrees colder than Town B. What was the temperature in Town C?
- **Options:** A −35 °C (took both changes as colder) · **B −1 °C** (right) · C 1 °C (lost the minus sign) · D 9 °C (went the wrong way both times) · E 43 °C (added every number)
- **Answer:** B
- **Hint:** Town B: 4 + 17 = 21 °C. Town C: 21 − 22 = −1 °C. So the answer is B: −1 °C.

### Unit 3 Decimals to 3 places (MA3-RN-02, Part A, Year 5)

Summary cards: Thousandths; Comparing decimals; Halfway on a number line.

#### `s3-1wyvsus` · L1 · Spot the structure

- **Question:** Write 7 thousandths as a decimal.
- **Answer:** 0.007
- **Alts:** .007
- **Hint:** Thousandths are the third place after the point. 7 thousandths = 0.007.

#### `s3-1isps3q` · L1 · Spot the structure

- **Question:** What digit is in the thousandths place of 4.286?
- **Answer:** 6
- **Alts:** (none)
- **Hint:** In 4.286: 2 tenths, 8 hundredths, 6 thousandths. The thousandths digit is 6.

#### `s3-06tn9o7` · L1 · Number line

- **Question:** Which is larger: 0.45 or 0.405?
- **Answer:** 0.45
- **Alts:** .45
- **Hint:** Write both with 3 places: 0.450 and 0.405. 450 thousandths is more than 405 thousandths. So 0.45 is larger.

#### `s3-1ep9ace` · L1 · Spot the structure

- **Question:** Write 0.6 + 0.04 + 0.009 as one decimal.
- **Answer:** 0.649
- **Alts:** .649
- **Hint:** 6 tenths, 4 hundredths and 9 thousandths. So it is 0.649.

#### `s3-1xe8jnw` · L1 · Number line

- **Question:** The number line goes from 0.2 to 0.3 in hundredths. What number is at the question mark?
- **Answer:** 0.27
- **Alts:** .27
- **Figure:** number line 0.2 to 0.3, step 0.01, "?" at 0.27 (REQUIRED)
- **Hint:** Each gap is 0.01. The question mark is 7 gaps after 0.2. So it is 0.27.

#### `s3-1sa9h8b` · L1 · Spot the structure

- **Question:** Write 253/1 000 as a decimal.
- **Answer:** 0.253
- **Alts:** .253
- **Hint:** 253 thousandths fills the first three places after the point. So it is 0.253.

#### `s3-14jkuc3` · L1 · Spot the structure

- **Question:** How many thousandths are in 0.04?
- **Answer:** 40
- **Alts:** 40 thousandth, 40 thousandths
- **Hint:** 1 hundredth = 10 thousandths. 0.04 is 4 hundredths = 40 thousandths.

#### `s3-1ptrp9i` · L1 · Spot the structure

- **Question:** What is 0.01 more than 3.295?
- **Answer:** 3.305
- **Alts:** (none)
- **Hint:** 0.01 more adds 1 to the hundredths digit, which is 9. 9 + 1 = 10 hundredths = 1 more tenth. 3.295 + 0.01 = 3.305.

#### `s3-1fjdzvv` · L2 · Number line

- **Question:** Put 0.71, 0.701 and 0.7 in order from smallest to largest. Which number is in the middle?
- **Answer:** 0.701
- **Alts:** .701
- **Hint:** Write them with 3 places: 0.710, 0.701, 0.700. In order: 0.7, 0.701, 0.71. The middle number is 0.701.

#### `s3-0ckqyp6` · L2 · Spot the structure

- **Question:** 2.465 = 2 + 0.4 + ☐ + 0.005. What number goes in the box?
- **Answer:** 0.06
- **Alts:** .06
- **Hint:** 2.465 has 2 ones, 4 tenths, 6 hundredths and 5 thousandths. The missing part is 6 hundredths = 0.06.

#### `s3-0alszqe` · L2 · Work step by step

- **Question:** Lena jumped 3.48 m and Noah jumped 3.405 m. How many metres further did Lena jump?
- **Answer:** 0.075 m
- **Alts:** 0.075m, 0.075, 0.075 metres, 0.075 meters, .075 m, .075
- **Hint:** 3.48 = 3.480. 3.480 − 3.405 = 0.075. So Lena jumped 0.075 m further.

#### `s3-0fhg3fy` · L2 · Number line

- **Question:** Which decimal is exactly halfway between 0.7 and 0.71?
- **Answer:** 0.705
- **Alts:** .705
- **Hint:** Write them with 3 places: 0.700 and 0.710. Halfway is 0.705.

#### `s3-0uoeibq` · L2 · Spot the structure

- **Question:** A number has 4 ones, 0 tenths, 7 hundredths and 2 thousandths. What number do you get if you add 3 tenths to it?
- **Answer:** 4.372
- **Alts:** (none)
- **Hint:** The number is 4.072. Adding 3 tenths makes the tenths digit 3. 4.072 + 0.3 = 4.372.

#### `s3-1oj5swr` · L2 · Number line

- **Question:** Put 1.09, 1.9, 1.009 and 1.1 in order from largest to smallest. Which number is second?
- **Answer:** 1.1
- **Alts:** (none)
- **Hint:** Write them with 3 places: 1.090, 1.900, 1.009, 1.100. Largest to smallest: 1.9, 1.1, 1.09, 1.009. The second is 1.1.

#### `s3-0wqaicl` · L2 · Number line

- **Question:** The number line goes from 1.4 to 1.5 in hundredths. What number is 0.005 more than the number at the question mark?
- **Answer:** 1.435
- **Alts:** (none)
- **Figure:** number line 1.4 to 1.5, step 0.01, "?" at 1.43 (REQUIRED)
- **Hint:** The question mark is 3 gaps after 1.4: it is 1.43. 1.43 + 0.005 = 1.435.

#### `s3-106orgd` · L2 · Spot the structure

- **Question:** How many thousandths make 1.2?
- **Answer:** 1 200
- **Alts:** 1200, 1 200 thousandth, 1200 thousandth, 1 200 thousandths, 1200 thousandths
- **Hint:** 1 whole = 1 000 thousandths. 0.2 = 200 thousandths. 1 000 + 200 = 1 200.

#### `s3-0tc8n8t` · L3 · Number line

- **Question:** Which decimal is exactly halfway between 0.35 and 0.4?
- **Options:** A 0.025 (gave half the gap, not the number) · B 0.05 (gave the gap between them) · C 0.355 (took 0.4 as 0.36) · **D 0.375** (right) · E 0.75 (added the numbers but did not halve)
- **Answer:** D
- **Hint:** Write them with 3 places: 0.350 and 0.400. The gap is 0.05 and half of it is 0.025. 0.35 + 0.025 = 0.375. So the answer is D: 0.375.

#### `s3-197cog3` · L3 · Guess and check

- **Question:** Put the digits 3, 0 and 7 after "0." in any order, using each once. Which decimal is closest to 0.5?
- **Options:** A 0.037 (made the smallest decimal) · B 0.307 (put the digits in the order given) · **C 0.370** (right) · D 0.703 (took the smallest decimal above 0.5) · E 0.730 (made the largest decimal)
- **Answer:** C
- **Hint:** The decimals are 0.037, 0.073, 0.307, 0.370, 0.703, 0.730. 0.370 is 0.130 below 0.5; 0.703 is 0.203 above. So the closest is 0.370. So the answer is C: 0.370.

#### `s3-1f39fz6` · L3 · Number line

- **Question:** Which list is in order from smallest to largest?
- **Options:** **A 0.085, 0.5, 0.508, 0.58** (right) · B 0.5, 0.58, 0.085, 0.508 (read the digits after the point as whole numbers) · C 0.58, 0.508, 0.5, 0.085 (put them from largest to smallest) · D 0.085, 0.5, 0.58, 0.508 (thought 0.58 is less than 0.508 because 58 is less than 508) · E 0.5, 0.085, 0.508, 0.58 (put 0.5 first because it has the fewest digits)
- **Answer:** A
- **Hint:** Write them with 3 places: 0.508, 0.580, 0.500, 0.085. In order: 0.085, 0.500, 0.508, 0.580. So the answer is A: 0.085, 0.5, 0.508, 0.58.

#### `s3-1vjkne8` · L3 · Work step by step

- **Question:** Mei swam four races. Her times were 12.305 s, 12.35 s, 12.3 s and 12.035 s. How much faster was her fastest time than her slowest time?
- **Options:** A 0.045 s (took 12.305 s as the fastest) · B 0.05 s (took 12.3 s as the fastest) · C 0.265 s (took 12.3 s as the slowest) · D 0.27 s (took 12.305 s as the slowest) · **E 0.315 s** (right)
- **Answer:** E
- **Hint:** Write the times with 3 places: 12.305, 12.350, 12.300, 12.035. Fastest (smallest) 12.035 s; slowest (largest) 12.35 s. 12.350 − 12.035 = 0.315. So the answer is E: 0.315 s.

#### `s3-1hxve9e` · L3 · Spot the structure

- **Question:** I am a decimal between 2.4 and 2.5. My hundredths digit is 3. My thousandths digit is double my hundredths digit. What am I?
- **Options:** **A 2.436** (right) · B 2.433 (made the thousandths the same as the hundredths) · C 2.43 (left out the thousandths) · D 2.336 (used 3 tenths) · E 2.036 (left out the 4 tenths)
- **Answer:** A
- **Hint:** Between 2.4 and 2.5: 2 ones and 4 tenths. Hundredths 3, thousandths 2 × 3 = 6. So the number is 2.436. So the answer is A: 2.436.

#### `s3-03ewtu6` · L3 · Number line

- **Question:** On a number line, P is at 0.62 and Q is at 0.68. R is one third of the way from P to Q. Where is R?
- **Options:** A 0.02 (gave the size of the jump) · B 0.6 (moved the jump the wrong way, back from P) · C 0.63 (moved only one hundredth) · **D 0.64** (right) · E 0.65 (went halfway)
- **Answer:** D
- **Hint:** From 0.62 to 0.68 is 0.06. One third of 0.06 is 0.02. 0.62 + 0.02 = 0.64. So the answer is D: 0.64.

### Unit 4 Fractions, decimals, percentages; % of a quantity (MA3-RN-03, Part B, Year 6)

Summary cards: Per cent means out of 100; Benchmark percentages; Using 10%; Discounts.

#### `s3-1xjixzn` · L1 · Spot the structure

- **Question:** What is 3/4 as a percentage?
- **Answer:** 75%
- **Alts:** 75 percent, 75 per cent, 75
- **Hint:** 3/4 = 75/100. So it is 75%.

#### `s3-0kjfr1t` · L1 · Spot the structure

- **Question:** Write 40% as a decimal.
- **Answer:** 0.4
- **Alts:** .4
- **Hint:** 40% = 40/100 = 0.40 = 0.4.

#### `s3-1px3zgb` · L1 · Spot the structure

- **Question:** Write 10% as a fraction.
- **Answer:** 1/10
- **Alts:** one tenth, one-tenth, a tenth
- **Hint:** 10% = 10/100. In simplest form that is 1/10.

#### `s3-1v42l2h` · L1 · Spot the structure

- **Question:** What is 50% of 86?
- **Answer:** 43
- **Alts:** (none)
- **Hint:** 50% is a half. Half of 86 is 43.

#### `s3-0hbbjqe` · L1 · Spot the structure

- **Question:** What is 10% of 250?
- **Answer:** 25
- **Alts:** (none)
- **Hint:** 10% is a tenth. 250 ÷ 10 = 25.

#### `s3-1nnk7j1` · L1 · Spot the structure

- **Question:** What is 25% of 64?
- **Answer:** 16
- **Alts:** (none)
- **Hint:** 25% is a quarter. 64 ÷ 4 = 16.

#### `s3-0a977ct` · L1 · Draw a diagram

- **Question:** How much of the grid is shaded, as a percentage?
- **Answer:** 37%
- **Alts:** 37 percent, 37 per cent, 37
- **Figure:** squares grid 10 × 10, a shape of 37 squares (REQUIRED)
- **Hint:** The grid has 100 squares. 3 full rows of 10 and 7 more are shaded: 37 squares. 37 out of 100 = 37%.

#### `s3-1bd8ajy` · L1 · Spot the structure

- **Question:** Write 0.09 as a percentage.
- **Answer:** 9%
- **Alts:** 9 percent, 9 per cent, 9
- **Hint:** 0.09 = 9 hundredths = 9/100. So it is 9%.

#### `s3-1uj5xw5` · L2 · Work step by step

- **Question:** What is 75% of 36?
- **Answer:** 27
- **Alts:** (none)
- **Hint:** 25% of 36 = 36 ÷ 4 = 9. 75% = 3 × 9 = 27.

#### `s3-05ynavb` · L2 · Work step by step

- **Question:** What is 20% of $45?
- **Answer:** $9
- **Alts:** 9, $9.00, 9.00
- **Hint:** 10% of $45 = $4.50. 20% = 2 × $4.50 = $9.

#### `s3-1eilx2l` · L2 · Work step by step

- **Question:** A $40 game has 25% off. What is the sale price?
- **Answer:** $30
- **Alts:** 30, $30.00, 30.00
- **Hint:** 25% of $40 = $40 ÷ 4 = $10. $40 − $10 = $30.

#### `s3-0j8boiu` · L2 · Work step by step

- **Question:** What is 30% of 120?
- **Answer:** 36
- **Alts:** (none)
- **Hint:** 10% of 120 = 12. 30% = 3 × 12 = 36.

#### `s3-0t3x7z6` · L2 · Scaling

- **Question:** Ana got 18 out of 20 on a test. What is her score as a percentage?
- **Answer:** 90%
- **Alts:** 90 percent, 90 per cent, 90
- **Hint:** 18/20: multiply the top and bottom by 5. 18/20 = 90/100 = 90%.

#### `s3-1ce9v0v` · L2 · Work step by step

- **Question:** There are 25 students in a class. 60% of them walk to school. How many students walk?
- **Answer:** 15
- **Alts:** 15 student, 15 students
- **Hint:** 10% of 25 = 2.5. 60% = 6 × 2.5 = 15.

#### `s3-0jluctg` · L2 · Work step by step

- **Question:** Kofi has $120. He spends 25% on a game and 10% on a book. How much money does he have left?
- **Answer:** $78
- **Alts:** 78, $78.00, 78.00
- **Hint:** 25% of $120 = $30. 10% of $120 = $12. $120 − $30 − $12 = $78.

#### `s3-1330gfx` · L2 · Spot the structure

- **Question:** What is 1/8 as a percentage?
- **Answer:** 12.5%
- **Alts:** 12.5 percent, 12.5 per cent, 12.5
- **Hint:** 1/4 = 25%. 1/8 is half of 1/4, so it is half of 25%. 25 ÷ 2 = 12.5, so 12.5%.

#### `s3-1e9p3up` · L3 · Work step by step

- **Question:** A $160 jacket has 25% off. Then the shop takes a further 10% off the new price. What is the final price?
- **Options:** A $104 (took 35% off the first price) · **B $108** (right) · C $120 (forgot the second discount) · D $132 (added the 10% instead of taking it off) · E $144 (took off only 10%)
- **Answer:** B
- **Hint:** 25% of $160 = $40, so the price is $120. 10% of $120 = $12. $120 − $12 = $108. So the answer is B: $108.

#### `s3-01xihma` · L3 · Work step by step

- **Question:** A class has 30 students. 40% of them walk to school, 1/3 ride a bike and the rest come by car. How many come by car?
- **Options:** **A 8** (right) · B 10 (gave the bike riders) · C 12 (gave the walkers) · D 18 (forgot the bike riders) · E 20 (forgot the walkers)
- **Answer:** A
- **Hint:** 40% of 30 = 12 walk. 1/3 of 30 = 10 ride a bike. 30 − 12 − 10 = 8. So the answer is A: 8.

#### `s3-0eulhkl` · L3 · Spot the structure

- **Question:** Which is the largest: 0.7, 3/4, 72%, 0.705 or 7/10?
- **Options:** A 0.7 (it is 0.70, less than 0.75) · B 72% (chose it because 72 looks like the biggest number) · C 0.705 (chose it because it has the most digits) · D 7/10 (it is 0.7, the same as 0.7) · **E 3/4** (right)
- **Answer:** E
- **Hint:** Write each as a decimal: 0.7, 0.75, 0.72, 0.705, 0.7. The largest is 0.75, which is 3/4. So the answer is E: 3/4.

#### `s3-1cafovg` · L3 · Work step by step

- **Question:** 25% of a number is 18. What is 75% of the number?
- **Options:** A 13.5 (took 75% of 18) · B 24 (added 6 to 18) · C 36 (found 50%) · **D 54** (right) · E 72 (gave the whole number)
- **Answer:** D
- **Hint:** 25% is 18, so 75% is 3 times as much. 3 × 18 = 54. So the answer is D: 54.

#### `s3-0hk3z64` · L3 · Work step by step

- **Question:** Shop A sells a $50 bag with 20% off. Shop B sells the same bag for $48 with 10% off. How much cheaper is the cheaper shop?
- **Options:** A $2 (compared the first prices) · **B $3.20** (right) · C $5.20 (compared the discounts, not the prices) · D $40 (gave the cheaper price) · E $43.20 (gave the dearer price)
- **Answer:** B
- **Hint:** Shop A: 20% of $50 = $10, so $40. Shop B: 10% of $48 = $4.80, so $43.20. $43.20 − $40 = $3.20. So the answer is B: $3.20.

#### `s3-0w58w2t` · L3 · Work step by step

- **Question:** A grid has 100 squares. 35% of them are blue, 1/4 are red and 0.2 of them are green. How many squares are not coloured?
- **Options:** A 80 (gave the coloured squares) · B 41 (took 1/4 as 4 squares) · C 40 (forgot the green squares) · D 38 (took 0.2 as 2 squares) · **E 20** (right)
- **Answer:** E
- **Hint:** Blue: 35. Red: 1/4 of 100 = 25. Green: 0.2 of 100 = 20. 35 + 25 + 20 = 80 are coloured. 100 − 80 = 20. So the answer is E: 20.

### Unit 5 Adding and subtracting numbers of any size (MA3-AR-01, Part A, Year 5)

Summary cards: Column addition; Subtracting across zeros; Estimate to check; Bar model: sum and difference.

#### `s3-0bc3rfn` · L1 · Bar model

- **Question:** What is 6 357 + 2 816?
- **Answer:** 9 173
- **Alts:** 9173
- **Hint:** Add the ones, tens, hundreds and thousands, carrying when you need to. 6 357 + 2 816 = 9 173.

#### `s3-0bsmhho` · L1 · Bar model

- **Question:** What is 8 000 − 3 645?
- **Answer:** 4 355
- **Alts:** 4355
- **Hint:** Regroup 8 000 as 7 thousands, 9 hundreds, 9 tens and 10 ones. 8 000 − 3 645 = 4 355.

#### `s3-18ddhg1` · L1 · Bar model

- **Question:** What is 45 600 + 23 800?
- **Answer:** 69 400
- **Alts:** 69400
- **Hint:** 456 hundreds + 238 hundreds = 694 hundreds. So it is 69 400.

#### `s3-1ty88mm` · L1 · Bar model

- **Question:** What is 92 418 − 37 509?
- **Answer:** 54 909
- **Alts:** 54909
- **Hint:** Subtract column by column, regrouping where the top digit is smaller. 92 418 − 37 509 = 54 909.

#### `s3-1gkrszs` · L1 · Spot the structure

- **Question:** What is 125 000 + 375 000?
- **Answer:** 500 000
- **Alts:** 500000
- **Hint:** 125 thousands + 375 thousands = 500 thousands. So it is 500 000.

#### `s3-096mq75` · L1 · Work step by step

- **Question:** Round each number to the nearest thousand, then add: 4 812 + 3 296.
- **Answer:** 8 000
- **Alts:** 8000
- **Hint:** 4 812 → 5 000. 3 296 → 3 000. 5 000 + 3 000 = 8 000.

#### `s3-0xylvhk` · L1 · Spot the structure

- **Question:** What is 1 000 000 − 1?
- **Answer:** 999 999
- **Alts:** 999999
- **Hint:** The number just before 1 000 000 is 999 999.

#### `s3-121lxur` · L1 · Spot the structure

- **Question:** What is 3 047 + 5 960 + 999?
- **Answer:** 10 006
- **Alts:** 10006
- **Hint:** Add 999 as 1 000 − 1. 3 047 + 5 960 = 9 007. 9 007 + 1 000 − 1 = 10 006.

#### `s3-0q9kuzz` · L2 · Bar model

- **Question:** A school raised $12 450 in Term 1 and $9 785 in Term 2. Its goal is $25 000. How much more does it need?
- **Answer:** $2 765
- **Alts:** 2 765, $2765, 2765, $2765.00, 2765.00
- **Hint:** $12 450 + $9 785 = $22 235. $25 000 − $22 235 = $2 765.

#### `s3-0ou54zk` · L2 · Bar model

- **Question:** A stadium has 48 500 seats. 36 780 people are seated. Then 5 250 more people sit down. How many seats are empty?
- **Answer:** 6 470
- **Alts:** 6470, 6 470 seat, 6470 seat, 6 470 seats, 6470 seats
- **Hint:** 36 780 + 5 250 = 42 030 seats are taken. 48 500 − 42 030 = 6 470.

#### `s3-0yyjzoj` · L2 · Bar model

- **Question:** What number must be added to 3 785 to make 10 000?
- **Answer:** 6 215
- **Alts:** 6215
- **Hint:** 10 000 − 3 785 = 6 215. Check: 3 785 + 6 215 = 10 000.

#### `s3-1nnhjjn` · L2 · Bar model

- **Question:** Subtract 2 836 from 9 004.
- **Answer:** 6 168
- **Alts:** 6168
- **Hint:** Regroup 9 004 as 8 thousands, 9 hundreds, 9 tens and 14 ones. 9 004 − 2 836 = 6 168.

#### `s3-03yhvev` · L2 · Working backwards

- **Question:** A number take away 4 368 is 5 927. What is the number?
- **Answer:** 10 295
- **Alts:** 10295
- **Hint:** Work backwards: add 4 368 to 5 927. 5 927 + 4 368 = 10 295.

#### `s3-0v59o39` · L2 · Bar model

- **Question:** Ella's book has 1 248 pages. She reads 386 pages in week 1 and 457 pages in week 2. How many pages are left?
- **Answer:** 405
- **Alts:** 405 page, 405 pages
- **Hint:** 386 + 457 = 843 pages read. 1 248 − 843 = 405.

#### `s3-1k1xty3` · L2 · Work step by step

- **Question:** 29 870 + 40 210 is about 70 000. What is the exact answer?
- **Answer:** 70 080
- **Alts:** 70080
- **Hint:** Add the exact numbers: 29 870 + 40 210 = 70 080. It is close to the estimate, so it is sensible.

#### `s3-0kbr6lb` · L2 · Bar model

- **Question:** Three numbers add to 20 000. Two of them are 7 385 and 6 950. What is the third number?
- **Answer:** 5 665
- **Alts:** 5665
- **Hint:** 7 385 + 6 950 = 14 335. 20 000 − 14 335 = 5 665.

#### `s3-1gqds2i` · L3 · Bar model

- **Question:** Two numbers add to 2 000. Their difference is 384. What is the larger number?
- **Options:** A 808 (gave the smaller number) · B 1 000 (halved the total) · **C 1 192** (right) · D 1 616 (took the difference from the total and stopped) · E 2 384 (added but did not halve)
- **Answer:** C
- **Hint:** Take the difference away: 2 000 − 384 = 1 616, which is two smaller numbers. Smaller: 1 616 ÷ 2 = 808. Larger: 808 + 384 = 1 192. So the answer is C: 1 192.

#### `s3-1sruund` · L3 · Bar model

- **Question:** Jun scored 3 450 more points than Priya. Together they scored 12 150 points. How many points did Jun score?
- **Options:** A 3 450 (gave the difference) · B 4 350 (gave Priya's points) · C 6 075 (halved the total) · **D 7 800** (right) · E 8 700 (took the difference from the total and stopped)
- **Answer:** D
- **Hint:** Priya: (12 150 − 3 450) ÷ 2 = 4 350. Jun: 4 350 + 3 450 = 7 800. So the answer is D: 7 800.

#### `s3-0rd5e72` · L3 · Working backwards

- **Question:** In the sum 4☐76 + 28☐5 = 7 531, which digits go in the boxes (first box, then second box)?
- **Options:** **A 6 and 5** (right) · B 6 and 6 (forgot the carry from the ones) · C 7 and 5 (forgot the carry from the tens) · D 7 and 6 (forgot both carries) · E 5 and 6 (swapped the two digits)
- **Answer:** A
- **Hint:** Ones: 6 + 5 = 11, write 1, carry 1. Tens: 7 + ☐ + 1 ends in 3, so ☐ = 5 and 1 is carried. Hundreds: ☐ + 8 + 1 = 15, so ☐ = 6. So the digits are 6 and 5. So the answer is A: 6 and 5.

#### `s3-19a7mjx` · L3 · Work step by step

- **Question:** Which is the exact answer to 58 906 − 21 389 + 9 742?
- **Options:** A 47 359 (made a regrouping slip in the hundreds) · **B 47 259** (right) · C 46 259 (made a slip with the carried thousand) · D 37 517 (forgot the last number) · E 27 775 (took away the last number too)
- **Answer:** B
- **Hint:** Estimate: 59 000 − 21 000 + 10 000 = 48 000. 58 906 − 21 389 = 37 517. 37 517 + 9 742 = 47 259. So the answer is B: 47 259.

#### `s3-1e982ra` · L3 · Guess and check

- **Question:** A palindrome reads the same forwards and backwards, like 12 321. What is the smallest number you can add to 45 678 to make a palindrome?
- **Options:** A 24 (went down to the palindrome below) · **B 76** (right) · C 176 (went to the next palindrome after it) · D 41 976 (reversed the number and found the difference) · E 45 754 (gave the palindrome, not the number added)
- **Answer:** B
- **Hint:** The next palindrome after 45 678 is 45 754. 45 754 − 45 678 = 76. So the answer is B: 76.

#### `s3-13j3lty` · L3 · Bar model

- **Question:** A farmer has 12 600 sheep in three paddocks. Paddock A has 1 500 more sheep than Paddock B. Paddock B has 900 more than Paddock C. How many sheep are in Paddock A?
- **Options:** A 3 100 (gave Paddock C) · B 4 000 (gave Paddock B) · C 4 200 (shared the sheep equally) · **D 5 500** (right) · E 5 700 (added 1 500 to an equal share)
- **Answer:** D
- **Hint:** Take away the extras so all three match C: 12 600 − 900 − 2 400 = 9 300. C: 9 300 ÷ 3 = 3 100. B: 4 000. A: 4 000 + 1 500 = 5 500. So the answer is D: 5 500.

### Unit 6 Decimals and problem solving (MA3-AR-01, Part B, Year 6)

Summary cards: Line up the points; Subtracting from a whole number; Money in steps.

#### `s3-1uo26o8` · L1 · Spot the structure

- **Question:** What is 4.6 + 2.85?
- **Answer:** 7.45
- **Alts:** (none)
- **Hint:** 4.60 + 2.85 = 7.45.

#### `s3-0gufp1q` · L1 · Spot the structure

- **Question:** What is 9.2 − 3.75?
- **Answer:** 5.45
- **Alts:** (none)
- **Hint:** 9.20 − 3.75 = 5.45.

#### `s3-1slpzan` · L1 · Spot the structure

- **Question:** What is 0.375 + 0.25?
- **Answer:** 0.625
- **Alts:** .625
- **Hint:** 0.375 + 0.250 = 0.625.

#### `s3-180sjhn` · L1 · Spot the structure

- **Question:** What is 5 − 1.36?
- **Answer:** 3.64
- **Alts:** (none)
- **Hint:** 5.00 − 1.36 = 3.64.

#### `s3-10omafe` · L1 · Spot the structure

- **Question:** What is $7.85 + $12.40?
- **Answer:** $20.25
- **Alts:** 20.25
- **Hint:** $7.85 + $12.40 = $20.25.

#### `s3-101pmle` · L1 · Spot the structure

- **Question:** What is 12.06 − 4.7?
- **Answer:** 7.36
- **Alts:** (none)
- **Hint:** 12.06 − 4.70 = 7.36.

#### `s3-0pz3i6k` · L1 · Spot the structure

- **Question:** A ribbon is 2.4 m long. Tom cuts off 0.65 m. How many metres are left?
- **Answer:** 1.75 m
- **Alts:** 1.75m, 1.75, 1.75 metres, 1.75 meters
- **Hint:** 2.40 − 0.65 = 1.75. So 1.75 m are left.

#### `s3-1ced4ph` · L1 · Spot the structure

- **Question:** What is 3.125 + 1.875?
- **Answer:** 5
- **Alts:** (none)
- **Hint:** 0.125 + 0.875 = 1. 3 + 1 + 1 = 5.

#### `s3-1045b83` · L2 · Work step by step

- **Question:** What is $50 − ($18.45 + $9.90)?
- **Answer:** $21.65
- **Alts:** 21.65
- **Hint:** $18.45 + $9.90 = $28.35. $50 − $28.35 = $21.65.

#### `s3-0wb8tj6` · L2 · Work step by step

- **Question:** A bottle holds 2 L of juice. Hana pours out 0.35 L and then 0.8 L. How many litres are left?
- **Answer:** 0.85 L
- **Alts:** 0.85L, 0.85, 0.85 litres, 0.85 liters, .85 L, .85
- **Hint:** 0.35 + 0.8 = 1.15 L poured. 2 − 1.15 = 0.85. So 0.85 L are left.

#### `s3-1ipvjin` · L2 · Spot the structure

- **Question:** Kai ran 2.75 km on Monday, 3.4 km on Tuesday and 1.85 km on Wednesday. How many kilometres did he run in all?
- **Answer:** 8 km
- **Alts:** 8km, 8, 8 kilometres, 8 kilometers
- **Hint:** 2.75 + 1.85 = 4.6. 4.6 + 3.4 = 8. So he ran 8 km.

#### `s3-0udsin5` · L2 · Spot the structure

- **Question:** Three parcels weigh 1.25 kg, 0.875 kg and 2.4 kg. What is their total mass in kilograms?
- **Answer:** 4.525 kg
- **Alts:** 4.525kg, 4.525, 4.525 kilograms
- **Hint:** 1.250 + 0.875 + 2.400 = 4.525. So the total is 4.525 kg.

#### `s3-14uow9d` · L2 · Working backwards

- **Question:** A number plus 2.65 is 7.1. What is the number?
- **Answer:** 4.45
- **Alts:** (none)
- **Hint:** Work backwards: 7.1 − 2.65. 7.10 − 2.65 = 4.45.

#### `s3-0tzuzfa` · L2 · Work step by step

- **Question:** Ruby buys three things for $4.95, $2.50 and $6.75. She pays with $20. How much change does she get?
- **Answer:** $5.80
- **Alts:** 5.80
- **Hint:** $4.95 + $2.50 + $6.75 = $14.20. $20 − $14.20 = $5.80.

#### `s3-0qlh5fb` · L2 · Spot the structure

- **Question:** What is the difference between 10.4 and 3.875?
- **Answer:** 6.525
- **Alts:** (none)
- **Hint:** 10.400 − 3.875 = 6.525.

#### `s3-0q21uwx` · L2 · Work step by step

- **Question:** Sam jumped 3.62 m. Leo jumped 0.18 m less than Sam. Amir jumped 0.25 m more than Leo. How many metres did Amir jump?
- **Answer:** 3.69 m
- **Alts:** 3.69m, 3.69, 3.69 metres, 3.69 meters
- **Hint:** Leo: 3.62 − 0.18 = 3.44. Amir: 3.44 + 0.25 = 3.69.

#### `s3-1mdaww2` · L3 · Spot the structure

- **Question:** Four jumps add up to 14.2 m. Each jump is 0.3 m longer than the one before. How long is the longest jump?
- **Options:** A 3.1 m (gave the shortest jump) · B 3.55 m (shared 14.2 m equally) · C 3.85 m (added 0.3 m to an equal share) · **D 4 m** (right) · E 4.45 m (added 0.9 m to an equal share)
- **Answer:** D
- **Hint:** The extras are 0.3 + 0.6 + 0.9 = 1.8 m. 14.2 − 1.8 = 12.4, and 12.4 ÷ 4 = 3.1 m is the shortest. Longest: 3.1 + 0.9 = 4 m. So the answer is D: 4 m.

#### `s3-13hkpvx` · L3 · Work step by step

- **Question:** Ivy pays for 2 tickets at $14.85 each and a $6.95 snack with a $50 note. How much change does she get?
- **Options:** A $36.65 (gave the cost, not the change) · B $28.20 (paid for only one ticket) · C $20.30 (forgot the snack) · D $14.35 (made a carrying slip in the dollars) · **E $13.35** (right)
- **Answer:** E
- **Hint:** 2 × $14.85 = $29.70. $29.70 + $6.95 = $36.65. $50 − $36.65 = $13.35. So the answer is E: $13.35.

#### `s3-1pvc3t0` · L3 · Work step by step

- **Question:** A jug holds 1.5 L of water. Tom fills 4 cups with 0.275 L each. How much water is left in the jug?
- **Options:** A 0.04 L (moved the decimal point) · **B 0.4 L** (right) · C 1.1 L (gave the water poured) · D 1.225 L (took away only one cup) · E 1.39 L (read 1.1 as 0.11)
- **Answer:** B
- **Hint:** 4 × 0.275 = 1.1 L poured. 1.5 − 1.1 = 0.4. So the answer is B: 0.4 L.

#### `s3-1us7p3b` · L3 · Work step by step

- **Question:** Ben has $35.50. He buys 3 books at $8.95 each. How much money does he have left?
- **Options:** **A $8.65** (right) · B $9.65 (made a slip with the carried dollar) · C $26.55 (paid for only one book) · D $26.85 (gave the cost of the books) · E $62.35 (added instead of taking away)
- **Answer:** A
- **Hint:** 3 × $8.95 = $26.85. $35.50 − $26.85 = $8.65. So the answer is A: $8.65.

#### `s3-061twyd` · L3 · Spot the structure

- **Question:** A pattern goes 0.125, 0.25, 0.375, 0.5, … What is the 10th number?
- **Options:** A 0.625 (gave the 5th number) · B 1.025 (added 0.1 each time) · C 1.125 (gave the 9th number) · **D 1.25** (right) · E 1.375 (gave the 11th number)
- **Answer:** D
- **Hint:** Each number is 0.125 more than the one before. The 10th number is 9 steps after 0.125: 0.125 + 9 × 0.125 = 10 × 0.125 = 1.25. So the answer is D: 1.25.

#### `s3-120znnc` · L3 · Work step by step

- **Question:** Lily ran 400 m in 72.85 s. Max was 1.9 s faster than Lily. Zara was 0.65 s slower than Max. What was Zara's time?
- **Options:** A 70.3 s (took slower as fewer seconds) · B 70.95 s (gave Max's time) · **C 71.6 s** (right) · D 73.5 s (forgot that Max was faster) · E 75.4 s (thought faster means more seconds)
- **Answer:** C
- **Hint:** Max: 72.85 − 1.9 = 70.95 s. Zara: 70.95 + 0.65 = 71.6 s. So the answer is C: 71.6 s.

### Unit 7 Factors, multiples, primes; written methods (MA3-MR-01, Part A, Year 5)

Summary cards: Factors come in pairs; Prime numbers; Lowest common multiple; Written multiplication.

#### `s3-0he5wje` · L1 · List systematically

- **Question:** How many factors does 28 have?
- **Answer:** 6
- **Alts:** 6 factor, 6 factors
- **Hint:** Pairs: 1 × 28, 2 × 14, 4 × 7. Factors: 1, 2, 4, 7, 14, 28. That is 6 factors.

#### `s3-0i9apcm` · L1 · List systematically

- **Question:** What is the smallest prime number greater than 30?
- **Answer:** 31
- **Alts:** (none)
- **Hint:** 31 has only the factors 1 and 31. So 31 is the smallest prime greater than 30.

#### `s3-1vgaf00` · L1 · Spot the structure

- **Question:** What is 1 245 × 6?
- **Answer:** 7 470
- **Alts:** 7470
- **Hint:** 1 000 × 6 = 6 000, 200 × 6 = 1 200, 45 × 6 = 270. 6 000 + 1 200 + 270 = 7 470.

#### `s3-0kmyu4p` · L1 · Think about the remainder

- **Question:** What is the remainder when 87 is divided by 4?
- **Answer:** 3
- **Alts:** (none)
- **Hint:** 4 × 21 = 84. 87 − 84 = 3.

#### `s3-18f6zb0` · L1 · Lowest common multiple

- **Question:** What is the lowest common multiple of 6 and 8?
- **Answer:** 24
- **Alts:** (none)
- **Hint:** Multiples of 8: 8, 16, 24. 24 is also a multiple of 6. So the LCM is 24.

#### `s3-0nfnbo4` · L1 · Spot the structure

- **Question:** What is 34 × 26?
- **Answer:** 884
- **Alts:** (none)
- **Hint:** 34 × 20 = 680. 34 × 6 = 204. 680 + 204 = 884.

#### `s3-1ytuysq` · L1 · List systematically

- **Question:** What is the largest factor of 45 that is less than 45?
- **Answer:** 15
- **Alts:** (none)
- **Hint:** 45 = 3 × 15. The factors of 45 are 1, 3, 5, 9, 15 and 45. The largest below 45 is 15.

#### `s3-1mrmmf1` · L1 · List systematically

- **Question:** How many multiples of 7 are there from 1 to 50?
- **Answer:** 7
- **Alts:** 7 multiple, 7 multiples
- **Hint:** 7, 14, 21, 28, 35, 42, 49. That is 7 multiples (56 is more than 50).

#### `s3-1wrf653` · L2 · Spot the structure

- **Question:** What is 236 × 34?
- **Answer:** 8 024
- **Alts:** 8024
- **Hint:** 236 × 30 = 7 080. 236 × 4 = 944. 7 080 + 944 = 8 024.

#### `s3-0abc2mx` · L2 · Spot the structure

- **Question:** What is 2 465 × 8?
- **Answer:** 19 720
- **Alts:** 19720
- **Hint:** 2 000 × 8 = 16 000, 400 × 8 = 3 200, 65 × 8 = 520. 16 000 + 3 200 + 520 = 19 720.

#### `s3-0uv7yny` · L2 · Think about the remainder

- **Question:** Eggs are packed in boxes of 6. How many boxes can be filled with 143 eggs?
- **Answer:** 23
- **Alts:** 23 box, 23 boxes
- **Hint:** 143 ÷ 6 = 23 remainder 5. The 5 eggs left over do not fill a box. So 23 boxes are filled.

#### `s3-1mbyabm` · L2 · Think about the remainder

- **Question:** A minibus holds 9 people. How many minibuses are needed for 85 people?
- **Answer:** 10
- **Alts:** 10 minibus, 10 minibuses
- **Hint:** 85 ÷ 9 = 9 remainder 4. 9 minibuses carry 81 people; the other 4 need one more. So 10 minibuses.

#### `s3-1qkpput` · L2 · List systematically

- **Question:** What is the sum of all the prime numbers between 10 and 30?
- **Answer:** 112
- **Alts:** (none)
- **Hint:** The primes are 11, 13, 17, 19, 23, 29. Their sum is 112.

#### `s3-1vq17fu` · L2 · List systematically

- **Question:** Which number between 40 and 50 has the most factors?
- **Answer:** 48
- **Alts:** (none)
- **Hint:** 48 = 1 × 48 = 2 × 24 = 3 × 16 = 4 × 12 = 6 × 8: 10 factors. No other number from 41 to 49 has as many.

#### `s3-0bcv8ag` · L2 · Lowest common multiple

- **Question:** One light flashes every 4 seconds and another every 10 seconds. They flash together now. After how many seconds will they next flash together?
- **Answer:** 20 s
- **Alts:** 20s, 20, 20 seconds, 20 sec, 20 secs
- **Hint:** Multiples of 10: 10, 20. 20 is also a multiple of 4. So they flash together after 20 seconds.

#### `s3-1tx4p7l` · L2 · Spot the structure

- **Question:** What is 312 × 15?
- **Answer:** 4 680
- **Alts:** 4680
- **Hint:** 312 × 10 = 3 120. 312 × 5 = 1 560 (half of 3 120). 3 120 + 1 560 = 4 680.

#### `s3-0jyplx8` · L3 · Lowest common multiple

- **Question:** What is the smallest number greater than 2 that leaves a remainder of 2 when it is divided by 3, by 4 and by 5?
- **Options:** A 122 (gave the second such number) · **B 62** (right) · C 60 (gave the LCM and forgot the remainder) · D 22 (used only 4 and 5) · E 14 (used only 3 and 4)
- **Answer:** B
- **Hint:** A number 2 less than the answer is a multiple of 3, 4 and 5. LCM of 3, 4 and 5 = 60. 60 + 2 = 62. So the answer is B: 62.

#### `s3-15qpnkc` · L3 · Lowest common multiple

- **Question:** Bus A leaves every 12 minutes and Bus B leaves every 18 minutes. Both leave at 8:00 am. When do they next leave together?
- **Options:** A 11:36 am (multiplied 12 × 18 minutes) · B 8:30 am (added 12 and 18 minutes) · **C 8:36 am** (right) · D 8:06 am (took 12 from 18 minutes) · E 9:12 am (gave the second time they leave together)
- **Answer:** C
- **Hint:** Multiples of 18: 18, 36. 36 is also a multiple of 12. They leave together 36 minutes after 8:00 am: 8:36 am. So the answer is C: 8:36 am.

#### `s3-0owt2yn` · L3 · Count systematically

- **Question:** How many whole numbers from 1 to 100 are multiples of 3 or of 5 (or of both)?
- **Options:** A 6 (counted only the multiples of both) · B 33 (counted only the multiples of 3) · C 41 (took the multiples of 15 away twice) · **D 47** (right) · E 53 (counted the multiples of 15 twice)
- **Answer:** D
- **Hint:** Multiples of 3: 33. Multiples of 5: 20. Multiples of both (of 15) are counted twice: 6. 33 + 20 − 6 = 47. So the answer is D: 47.

#### `s3-1oinyyx` · L3 · List systematically

- **Question:** I am a 2-digit prime number greater than 50. My digits add up to 10. What am I?
- **Options:** A 91 (its digits add to 10, but it is not prime (7 × 13)) · **B 73** (right) · C 64 (its digits add to 10, but it is even) · D 55 (its digits add to 10, but it is not prime (5 × 11)) · E 37 (a prime with digits adding to 10, but less than 50)
- **Answer:** B
- **Hint:** Numbers above 50 with digits adding to 10: 55, 64, 73, 82, 91. 55 = 5 × 11, 64 and 82 are even, 91 = 7 × 13. Only 73 is prime. So the answer is B: 73.

#### `s3-1a5tg0l` · L3 · Work step by step

- **Question:** A theatre has 34 rows with 28 seats in each row. 879 tickets are sold. How many seats are empty?
- **Options:** A 45 (used one row too few) · **B 73** (right) · C 101 (used one row too many) · D 952 (gave the number of seats) · E 1 831 (added the tickets)
- **Answer:** B
- **Hint:** 34 × 28 = 34 × 20 + 34 × 8 = 680 + 272 = 952 seats. 952 − 879 = 73. So the answer is B: 73.

#### `s3-1x74zqk` · L3 · Think about the remainder

- **Question:** Lucas has 158 stickers. He shares them equally among 7 friends, as many as he can, and keeps the rest. How many does he keep?
- **Options:** A 154 (gave the stickers his friends get) · B 23 (rounded the share up) · C 22 (gave the number each friend gets) · D 6 (thought 7 × 22 = 152) · **E 4** (right)
- **Answer:** E
- **Hint:** 158 ÷ 7 = 22 remainder 4 (7 × 22 = 154). So he keeps 4. So the answer is E: 4.

### Unit 8 Larger numbers and decimals (multiplying and dividing) (MA3-MR-01, Part B, Year 6)

Summary cards: × and ÷ by 10, 100, 1 000; Simplify before dividing; 4 digits × 2 digits; Remainders in stories.

#### `s3-0z0w31l` · L1 · Spot the structure

- **Question:** What is 4.7 × 100?
- **Answer:** 470
- **Alts:** (none)
- **Hint:** × 100 moves the digits two places left. 4.7 × 100 = 470.

#### `s3-09q4uja` · L1 · Spot the structure

- **Question:** What is 56 ÷ 1 000?
- **Answer:** 0.056
- **Alts:** .056
- **Hint:** ÷ 1 000 moves the digits three places right. 56 ÷ 1 000 = 0.056.

#### `s3-1jrm5g3` · L1 · Spot the structure

- **Question:** What is 0.83 × 10?
- **Answer:** 8.3
- **Alts:** (none)
- **Hint:** × 10 moves the digits one place left. 0.83 × 10 = 8.3.

#### `s3-0pzjx3l` · L1 · Spot the structure

- **Question:** What is 395 ÷ 100?
- **Answer:** 3.95
- **Alts:** (none)
- **Hint:** ÷ 100 moves the digits two places right. 395 ÷ 100 = 3.95.

#### `s3-134rhja` · L1 · Simplify before calculating

- **Question:** What is 1 536 ÷ 12?
- **Answer:** 128
- **Alts:** (none)
- **Hint:** Halve both: 768 ÷ 6. 768 ÷ 6 = 128.

#### `s3-0ow29fr` · L1 · Spot the structure

- **Question:** What is 2 405 × 13?
- **Answer:** 31 265
- **Alts:** 31265
- **Hint:** 2 405 × 10 = 24 050. 2 405 × 3 = 7 215. 24 050 + 7 215 = 31 265.

#### `s3-0r6hun2` · L1 · Spot the structure

- **Question:** What is 7.2 × 1 000?
- **Answer:** 7 200
- **Alts:** 7200
- **Hint:** × 1 000 moves the digits three places left. 7.2 × 1 000 = 7 200.

#### `s3-0hwymly` · L1 · Spot the structure

- **Question:** What is 6.4 ÷ 10?
- **Answer:** 0.64
- **Alts:** .64
- **Hint:** ÷ 10 moves the digits one place right. 6.4 ÷ 10 = 0.64.

#### `s3-1m00iqe` · L2 · Simplify before calculating

- **Question:** What is 1 344 ÷ 24?
- **Answer:** 56
- **Alts:** (none)
- **Hint:** Halve both: 672 ÷ 12. Halve again: 336 ÷ 6. 336 ÷ 6 = 56.

#### `s3-04ngeea` · L2 · Simplify before calculating

- **Question:** A box holds 36 pens. How many pens are in 125 boxes?
- **Answer:** 4 500
- **Alts:** 4500, 4 500 pen, 4500 pen, 4 500 pens, 4500 pens
- **Hint:** 36 × 125 = 9 × 4 × 125 = 9 × 500. 9 × 500 = 4 500.

#### `s3-0x9wvhg` · L2 · Simplify before calculating

- **Question:** What is 2 856 ÷ 14?
- **Answer:** 204
- **Alts:** (none)
- **Hint:** Halve both: 1 428 ÷ 7. 1 428 ÷ 7 = 204.

#### `s3-09gh80n` · L2 · Spot the structure

- **Question:** A pile of 1 000 sheets of paper is 85 mm thick. How thick is one sheet, in millimetres?
- **Answer:** 0.085 mm
- **Alts:** 0.085mm, 0.085, 0.085 millimetres, 0.085 millimeters, .085 mm, .085
- **Hint:** Divide by 1 000: the digits move three places right. 85 ÷ 1 000 = 0.085. So one sheet is 0.085 mm thick.

#### `s3-0r0yful` · L2 · Spot the structure

- **Question:** One ticket costs $18.50. How much do 100 tickets cost?
- **Answer:** $1 850
- **Alts:** 1 850, $1850, 1850, $1850.00, 1850.00
- **Hint:** × 100 moves the digits two places left. $18.50 × 100 = $1 850.

#### `s3-0x5z2uy` · L2 · Simplify before calculating

- **Question:** 1 250 g of flour is shared equally into 25 bags. How many grams are in each bag?
- **Answer:** 50 g
- **Alts:** 50g, 50, 50 grams
- **Hint:** Double both: 1 250 ÷ 25 = 2 500 ÷ 50. Double again: 5 000 ÷ 100 = 50. So each bag has 50 g.

#### `s3-1oxyvu1` · L2 · Spot the structure

- **Question:** A rope 3.6 m long is cut into 10 equal pieces. How long is each piece, in metres?
- **Answer:** 0.36 m
- **Alts:** 0.36m, 0.36, 0.36 metres, 0.36 meters, .36 m, .36
- **Hint:** 3.6 ÷ 10 moves the digits one place right. 3.6 ÷ 10 = 0.36. So each piece is 0.36 m.

#### `s3-19zpsch` · L2 · Simplify before calculating

- **Question:** What is 48 × 25? Use 25 = 100 ÷ 4.
- **Answer:** 1 200
- **Alts:** 1200
- **Hint:** 48 × 25 = 48 × 100 ÷ 4. 48 ÷ 4 = 12, and 12 × 100 = 1 200.

#### `s3-0qbygby` · L3 · Simplify before calculating

- **Question:** A school buys 42 boxes of 72 markers. It shares them equally among 28 classes. How many markers does each class get?
- **Options:** A 54 (shared among 56 classes) · B 72 (forgot the number of boxes) · C 96 (simplified 42/28 as 4/3) · **D 108** (right) · E 216 (shared among 14 classes)
- **Answer:** D
- **Hint:** Simplify first: 42/28 = 3/2. 72 × 3 ÷ 2 = 216 ÷ 2 = 108. Check: 3 024 ÷ 28 = 108. So the answer is D: 108.

#### `s3-0iowbt4` · L3 · Spot the structure

- **Question:** What is 3.6 × 100 ÷ 1 000?
- **Options:** A 0.036 (divided by 10 000 instead) · **B 0.36** (right) · C 3.6 (thought × 100 and ÷ 1 000 cancel) · D 36 (divided by 10, not 1 000) · E 360 (forgot to divide)
- **Answer:** B
- **Hint:** 3.6 × 100 = 360. 360 ÷ 1 000 = 0.36. So the answer is B: 0.36.

#### `s3-15db9s8` · L3 · Think about the remainder

- **Question:** Hats cost $14 each. A school has $1 000 to spend. It buys as many hats as it can. How many dollars are left over?
- **Options:** **A 6** (right) · B 20 (stopped at 70 hats) · C 71 (gave the number of hats) · D 72 (rounded the number of hats up) · E 994 (gave the dollars spent)
- **Answer:** A
- **Hint:** Halve both: 1 000 ÷ 14 → 500 ÷ 7 = 71 remainder 3, so 71 hats. Halving changes the remainder, so find it from the original numbers. 14 × 71 = 994, and 1 000 − 994 = 6. So $6 is left over. So the answer is A: 6.

#### `s3-1tki47y` · L3 · Simplify before calculating

- **Question:** What is 4 368 ÷ 28? Simplify first.
- **Options:** A 1 092 (stopped at 1 092 ÷ 7) · B 546 (divided by 8, not 28) · C 312 (divided by 14, not 28) · **D 156** (right) · E 78 (halved 28 but doubled it back too far)
- **Answer:** D
- **Hint:** Halve both: 2 184 ÷ 14. Halve again: 1 092 ÷ 7. 1 092 ÷ 7 = 156. So the answer is D: 156.

#### `s3-18bhvit` · L3 · Spot the structure

- **Question:** 0.45 × 1 000 = 4.5 × ☐. What number goes in the box?
- **Options:** A 0.1 (turned it round) · B 10 (moved the digits one place too few) · **C 100** (right) · D 1 000 (copied the 1 000) · E 10 000 (moved the digits one place too many)
- **Answer:** C
- **Hint:** 0.45 × 1 000 = 450. 4.5 × 100 = 450. So the box is 100. So the answer is C: 100.

#### `s3-084ibmj` · L3 · Think about the remainder

- **Question:** A factory makes 2 450 bottles a day. They are packed 24 to a crate. How many full crates are packed in 4 days?
- **Options:** A 8 (gave the remainder) · B 102 (worked out one day only) · **C 408** (right) · D 409 (rounded up, but the last crate is not full) · E 9 800 (gave the number of bottles)
- **Answer:** C
- **Hint:** 2 450 × 4 = 9 800 bottles. Halve both twice: 9 800 ÷ 24 → 2 450 ÷ 6 = 408 remainder 2. Halving changes the remainder, so find it from the original numbers. 24 × 408 = 9 792, so 8 bottles are left over. Only full crates count: 408. So the answer is C: 408.

### Unit 9 Number sentences; order of operations (MA3-MR-02, Part B, Year 6)

Summary cards: Order of operations; Finding the unknown; Guess and check.

#### `s3-1bk4ap5` · L1 · Work step by step

- **Question:** What is 6 + 4 × 5?
- **Answer:** 26
- **Alts:** (none)
- **Hint:** Multiply first: 4 × 5 = 20. 6 + 20 = 26.

#### `s3-1htecxy` · L1 · Work step by step

- **Question:** What is (6 + 4) × 5?
- **Answer:** 50
- **Alts:** (none)
- **Hint:** Brackets first: 6 + 4 = 10. 10 × 5 = 50.

#### `s3-0d5odwx` · L1 · Work step by step

- **Question:** What is 30 − 15 ÷ 3?
- **Answer:** 25
- **Alts:** (none)
- **Hint:** Divide first: 15 ÷ 3 = 5. 30 − 5 = 25.

#### `s3-1lrpi2q` · L1 · Work step by step

- **Question:** What is 18 ÷ 3 × 2?
- **Answer:** 12
- **Alts:** (none)
- **Hint:** × and ÷ go from left to right. 18 ÷ 3 = 6, then 6 × 2 = 12.

#### `s3-1czgg5q` · L1 · Working backwards

- **Question:** What number goes in the box? ☐ + 27 = 63
- **Answer:** 36
- **Alts:** (none)
- **Hint:** Undo + 27 with − 27. 63 − 27 = 36.

#### `s3-1o46qxl` · L1 · Working backwards

- **Question:** What number goes in the box? 8 × ☐ = 104
- **Answer:** 13
- **Alts:** (none)
- **Hint:** Undo × 8 with ÷ 8. 104 ÷ 8 = 13.

#### `s3-1tlxtpn` · L1 · Work step by step

- **Question:** What is 50 − 6 × 7 + 3?
- **Answer:** 11
- **Alts:** (none)
- **Hint:** Multiply first: 6 × 7 = 42. Then left to right: 50 − 42 = 8, and 8 + 3 = 11.

#### `s3-05db0qk` · L1 · Work step by step

- **Question:** What is 7 × (12 − 4)?
- **Answer:** 56
- **Alts:** (none)
- **Hint:** Brackets first: 12 − 4 = 8. 7 × 8 = 56.

#### `s3-15vqe8j` · L2 · Work step by step

- **Question:** What is 4 × 9 − 24 ÷ 6?
- **Answer:** 32
- **Alts:** (none)
- **Hint:** 4 × 9 = 36 and 24 ÷ 6 = 4. 36 − 4 = 32.

#### `s3-1t6o6ky` · L2 · Work step by step

- **Question:** What is (45 − 9) ÷ (2 + 4)?
- **Answer:** 6
- **Alts:** (none)
- **Hint:** Both brackets first: 45 − 9 = 36 and 2 + 4 = 6. 36 ÷ 6 = 6.

#### `s3-00gokg5` · L2 · Balance reasoning

- **Question:** What number goes in the box? ☐ ÷ 6 = 14 + 3
- **Answer:** 102
- **Alts:** (none)
- **Hint:** The right side is 14 + 3 = 17. Undo ÷ 6 with × 6: 17 × 6 = 102.

#### `s3-13fcvw2` · L2 · Working backwards

- **Question:** What number goes in the box? 5 × ☐ − 8 = 52
- **Answer:** 12
- **Alts:** (none)
- **Hint:** Undo − 8: 52 + 8 = 60. Undo × 5: 60 ÷ 5 = 12.

#### `s3-11mk7xx` · L2 · Write an equation

- **Question:** Ravi buys 3 packs of 6 pens and gives away 7 pens. How many pens does he have left?
- **Answer:** 11
- **Alts:** 11 pen, 11 pens
- **Hint:** Number sentence: 3 × 6 − 7. 3 × 6 = 18, and 18 − 7 = 11.

#### `s3-0re2c63` · L2 · Work step by step

- **Question:** What is 100 − (8 + 7) × 4?
- **Answer:** 40
- **Alts:** (none)
- **Hint:** Brackets: 8 + 7 = 15. Multiply: 15 × 4 = 60. 100 − 60 = 40.

#### `s3-1efgpum` · L2 · Guess and check

- **Question:** The same whole number goes in all three boxes: ☐ × ☐ + ☐ = 30. What is the number?
- **Answer:** 5
- **Alts:** (none)
- **Hint:** Try 4: 4 × 4 + 4 = 20, too small. Try 5: 5 × 5 + 5 = 30. ✓ So the number is 5.

#### `s3-04s3c2n` · L2 · Work step by step

- **Question:** What is 72 ÷ (3 × 4) + 9?
- **Answer:** 15
- **Alts:** (none)
- **Hint:** Brackets: 3 × 4 = 12. 72 ÷ 12 = 6, and 6 + 9 = 15.

#### `s3-04nse6q` · L3 · Work step by step

- **Question:** What is 48 ÷ (6 − 2) × 3 + 1?
- **Options:** A 3 (ignored the brackets) · B 5 (multiplied 4 × 3 before dividing (÷ and × go left to right)) · C 36 (forgot to add 1) · **D 37** (right) · E 48 (added 3 + 1 before multiplying)
- **Answer:** D
- **Hint:** Brackets: 6 − 2 = 4. Left to right: 48 ÷ 4 = 12, then 12 × 3 = 36. 36 + 1 = 37. So the answer is D: 37.

#### `s3-1ms3fb5` · L3 · Guess and check

- **Question:** Where do the brackets go so that 3 + 5 × 4 − 2 = 30?
- **Options:** **A (3 + 5) × 4 − 2** (right) · B 3 + 5 × (4 − 2) (this gives 13) · C (3 + 5 × 4) − 2 (this gives 21, the same as with no brackets) · D (3 + 5) × (4 − 2) (this gives 16) · E 3 + (5 × 4 − 2) (this gives 21)
- **Answer:** A
- **Hint:** Try each one. (3 + 5) × 4 − 2 = 8 × 4 − 2 = 32 − 2 = 30. So the answer is A: (3 + 5) × 4 − 2.

#### `s3-1hm0eog` · L3 · Working backwards

- **Question:** Mia thinks of a number. She multiplies it by 4, then subtracts 9, and gets 35. What is her number?
- **Options:** A 6.5 (subtracted 9 instead of adding it back) · **B 11** (right) · C 26 (subtracted 9 again and stopped) · D 44 (undid the − 9 but forgot to divide by 4) · E 149 (did the steps forwards instead of undoing them)
- **Answer:** B
- **Hint:** Undo the steps in reverse order. Undo − 9: 35 + 9 = 44. Undo × 4: 44 ÷ 4 = 11. So the answer is B: 11.

#### `s3-0s6kt61` · L3 · Guess and check

- **Question:** Two whole numbers add to 23 and multiply to 132. What is the larger number?
- **Options:** A 11 (gave the smaller number) · **B 12** (right) · C 13 (stopped at 13 and 10, whose product 130 is close but not 132) · D 23 (gave the sum) · E 132 (gave the product)
- **Answer:** B
- **Hint:** Try pairs that add to 23. 13 × 10 = 130, close. 12 × 11 = 132. ✓ The larger number is 12. So the answer is B: 12.

#### `s3-03zn7n9` · L3 · Write an equation

- **Question:** Each shape stands for a number. ▲ + ▲ + ■ = 26 and ■ = ▲ + 2. What number is ■?
- **Options:** A 6 (shared 24 among 4 shapes instead of 3) · B 8 (found ▲, not ■) · **C 10** (right) · D 13 (halved 26 without using ■ = ▲ + 2) · E 24 (took away the 2 but did not share)
- **Answer:** C
- **Hint:** Swap ■ for ▲ + 2: ▲ + ▲ + ▲ + 2 = 26. So 3 lots of ▲ make 24, and ▲ = 8. ■ = 8 + 2 = 10. So the answer is C: 10.

#### `s3-0mpy8dt` · L3 · Spot the structure

- **Question:** Which of these is equal to 6 × 15?
- **Options:** A 6 × 10 + 5 (multiplied only the 10 by 6 (65)) · B 6 + 10 × 5 (this is 6 + 50 = 56) · C 6 × 10 × 5 (multiplied by 10 and by 5 (300)) · D 6 × 10 + 15 (added 15 instead of 6 × 5 (75)) · **E 6 × 10 + 6 × 5** (right)
- **Answer:** E
- **Hint:** Split 15 into 10 + 5. 6 × 15 = 6 × 10 + 6 × 5 = 60 + 30 = 90. So the answer is E: 6 × 10 + 6 × 5.

### Unit 10 Comparing; same-denominator addition (MA3-RQF-01, Part A, Year 5)

Summary cards: Comparing fractions; Benchmark fractions; Adding with the same denominator; More than one whole.

#### `s3-1tlyjmf` · L1 · Spot the structure

- **Question:** Which is larger, 3/8 or 5/8?
- **Answer:** 5/8
- **Alts:** five eighths, five-eighths
- **Hint:** Both are eighths. 5 parts is more than 3 parts. So 5/8 is larger.

#### `s3-0cqb1j0` · L1 · Draw a diagram

- **Question:** Which is smaller, 1/5 or 1/3?
- **Answer:** 1/5
- **Alts:** one fifth, one-fifth, a fifth
- **Hint:** Fifths are smaller than thirds: the whole is cut into more parts. So 1/5 is smaller.

#### `s3-1t89lis` · L1 · Spot the structure

- **Question:** What is 2/7 + 3/7?
- **Answer:** 5/7
- **Alts:** (none)
- **Hint:** Same denominator: add the numerators. 2 + 3 = 5, so 5/7.

#### `s3-0yv7mw5` · L1 · Spot the structure

- **Question:** What is 7/9 − 2/9?
- **Answer:** 5/9
- **Alts:** (none)
- **Hint:** Same denominator: subtract the numerators. 7 − 2 = 5, so 5/9.

#### `s3-02u5lwo` · L1 · Spot the structure

- **Question:** What is 3/10 + 4/10?
- **Answer:** 7/10
- **Alts:** seven tenths, seven-tenths
- **Hint:** Add the numerators: 3 + 4 = 7. So 7/10.

#### `s3-1qie8eo` · L1 · Spot the structure

- **Question:** How many fifths make one whole?
- **Answer:** 5
- **Alts:** 5 fifth, 5 fifths
- **Hint:** One whole cut into fifths has 5 parts. So 5 fifths make one whole.

#### `s3-0ax2hkt` · L1 · Benchmark fractions

- **Question:** Is 4/9 more or less than one half?
- **Answer:** less
- **Alts:** less than one half, less than a half, less than half
- **Hint:** Half of 9 is 4.5. 4 is less than 4.5. So 4/9 is less than one half.

#### `s3-1xx8phe` · L1 · Draw a diagram

- **Question:** What fraction of the bar is shaded?
- **Answer:** 3/8
- **Alts:** three eighths, three-eighths
- **Figure:** fraction bar, 8 equal parts, 3 shaded (REQUIRED)
- **Hint:** The bar has 8 equal parts. 3 of them are shaded. So 3/8 is shaded.

#### `s3-00297yy` · L2 · Spot the structure

- **Question:** Which is the largest: 3/4, 3/8 or 3/5?
- **Answer:** 3/4
- **Alts:** three quarters, three-quarters
- **Hint:** All have 3 parts. Quarters are the biggest parts of the three. So 3/4 is the largest.

#### `s3-12k9dff` · L2 · Spot the structure

- **Question:** What is 4/9 + 7/9? Write it as a mixed number.
- **Answer:** 1 2/9
- **Alts:** 1 and 2/9
- **Hint:** 4/9 + 7/9 = 11/9. 9/9 make 1 whole, with 2/9 left. So 1 2/9.

#### `s3-0pmrn3w` · L2 · Bar model

- **Question:** Lena ate 2/8 of a pizza and Kai ate 3/8 of it. What fraction of the pizza is left?
- **Answer:** 3/8
- **Alts:** three eighths, three-eighths
- **Hint:** They ate 2/8 + 3/8 = 5/8. The whole pizza is 8/8. 8/8 − 5/8 = 3/8.

#### `s3-0q7h7u8` · L2 · Use the complement

- **Question:** What is 1 − 3/10?
- **Answer:** 7/10
- **Alts:** seven tenths, seven-tenths
- **Hint:** 1 whole = 10/10. 10/10 − 3/10 = 7/10.

#### `s3-1xb6eb2` · L2 · Work step by step

- **Question:** What is 5/6 + 4/6 − 2/6? Write it as a mixed number.
- **Answer:** 1 1/6
- **Alts:** 1 and 1/6
- **Hint:** Numerators: 5 + 4 − 2 = 7. So 7/6. 6/6 make 1 whole, with 1/6 left: 1 1/6.

#### `s3-1081sla` · L2 · Number line

- **Question:** Which fraction is exactly halfway between 2/9 and 6/9?
- **Answer:** 4/9
- **Alts:** (none)
- **Hint:** The numerators go from 2 to 6. Halfway between 2 and 6 is 4. So 4/9.

#### `s3-1hjpche` · L2 · Spot the structure

- **Question:** How many quarters are in 3 wholes?
- **Answer:** 12
- **Alts:** 12 quarter, 12 quarters
- **Hint:** Each whole has 4 quarters. 3 × 4 = 12 quarters.

#### `s3-16aapff` · L2 · Benchmark fractions

- **Question:** Which is closer to one half: 5/9 or 4/7?
- **Answer:** 5/9
- **Alts:** (none)
- **Hint:** 5/9 is 1/18 more than 1/2 (10/18 − 9/18). 4/7 is 1/14 more than 1/2 (8/14 − 7/14). 1/18 is smaller than 1/14, so 5/9 is closer.

#### `s3-0ixlc4c` · L3 · Benchmark fractions

- **Question:** Which fraction is the largest?
- **Options:** A 2/3 (chose the smallest numbers) · B 3/4 (missed that 3/4 is 1/4 from 1, further than 5/6 is) · C 7/9 (chose the largest denominator) · D 4/5 (missed that 1/6 is less than 1/5, so 5/6 is closer to 1) · **E 5/6** (right)
- **Answer:** E
- **Hint:** Each fraction is one part away from 1, except 7/9 (two ninths away). 5/6 is 1/6 from 1; 4/5 is 1/5 from 1; 3/4 is 1/4 from 1; 2/3 is 1/3 from 1. 1/6 is the smallest gap, so 5/6 is the largest. So the answer is E: 5/6.

#### `s3-0e9qvun` · L3 · Bar model

- **Question:** Kofi walked 3/10 km on Monday, 4/10 km on Tuesday and 5/10 km on Wednesday. How far did he walk altogether?
- **Options:** **A 1 2/10 km** (right) · B 12/30 km (added the denominators too) · C 1 km (left out the last 2 tenths) · D 2/10 km (wrote 12 tenths as 2 tenths and lost the whole) · E 12 km (forgot that the parts are tenths)
- **Answer:** A
- **Hint:** 3/10 + 4/10 + 5/10 = 12/10. 10/10 is 1 whole, with 2/10 left. So 1 2/10 km. So the answer is A: 1 2/10 km.

#### `s3-1o1h0ty` · L3 · Benchmark fractions

- **Question:** Which fraction is between 1/2 and 3/4?
- **Options:** A 3/8 (thought eighths are bigger than halves) · B 2/5 (missed that 2/5 is less than 1/2) · **C 5/8** (right) · D 4/5 (missed that 4/5 is more than 3/4) · E 7/8 (chose a fraction above 3/4)
- **Answer:** C
- **Hint:** 1/2 = 4/8 and 3/4 = 6/8. 5/8 is between 4/8 and 6/8. So 5/8. So the answer is C: 5/8.

#### `s3-05eqlhy` · L3 · Work step by step

- **Question:** A jug is 7/8 full. Ana pours out 2/8 of the jug, then 3/8 of the jug. What fraction of the jug is full now?
- **Options:** **A 2/8** (right) · B 5/8 (gave the amount poured out) · C 4/8 (took away only the 3/8) · D 12/8 (added instead of taking away) · E 2/16 (added the denominators: 8 + 8 = 16)
- **Answer:** A
- **Hint:** Poured out: 2/8 + 3/8 = 5/8. 7/8 − 5/8 = 2/8. So the answer is A: 2/8.

#### `s3-1jsjuq1` · L3 · Use the complement

- **Question:** How many eighths must be added to 5/8 to make 2 wholes?
- **Options:** A 21 (added 16 + 5) · B 16 (gave the eighths in 2 wholes) · C 13 (added 5 + 8) · **D 11** (right) · E 3 (made 1 whole, not 2)
- **Answer:** D
- **Hint:** 2 wholes = 16/8. 16/8 − 5/8 = 11/8. So 11 eighths. So the answer is D: 11.

#### `s3-1exgz70` · L3 · Benchmark fractions

- **Question:** Which list of fractions is in order from smallest to largest?
- **Options:** **A 1/10, 2/5, 1/2, 5/8** (right) · B 1/2, 2/5, 5/8, 1/10 (ordered by the denominators) · C 1/10, 1/2, 2/5, 5/8 (ordered by the numerators) · D 5/8, 1/2, 2/5, 1/10 (ordered from largest to smallest) · E 1/10, 2/5, 5/8, 1/2 (thought 5/8 is less than 1/2)
- **Answer:** A
- **Hint:** Use benchmarks: 1/10 is near 0; 2/5 is just under 1/2; 5/8 is just over 1/2. So 1/10, 2/5, 1/2, 5/8. So the answer is A: 1/10, 2/5, 1/2, 5/8.

### Unit 11 Related denominators; fraction of a quantity (MA3-RQF-01, MA3-RQF-02, Part B, Year 6)

Summary cards: Related denominators; Fraction of an amount; Working backwards from a fraction.

#### `s3-1k7u3az` · L1 · Use the same-size whole

- **Question:** What is 1/2 + 1/4?
- **Answer:** 3/4
- **Alts:** three quarters, three-quarters
- **Hint:** 1/2 = 2/4. 2/4 + 1/4 = 3/4.

#### `s3-14pnoj6` · L1 · Use the same-size whole

- **Question:** What is 2/3 − 1/6?
- **Answer:** 1/2
- **Alts:** one half, one-half, a half
- **Hint:** 2/3 = 4/6. 4/6 − 1/6 = 3/6. 3/6 = 1/2.

#### `s3-1g4u2rv` · L1 · Use the same-size whole

- **Question:** What is 3/5 + 1/10?
- **Answer:** 7/10
- **Alts:** seven tenths, seven-tenths
- **Hint:** 3/5 = 6/10. 6/10 + 1/10 = 7/10.

#### `s3-0xqyvm8` · L1 · Use the fraction

- **Question:** What is 1/4 of 36?
- **Answer:** 9
- **Alts:** (none)
- **Hint:** Divide by 4: 36 ÷ 4 = 9.

#### `s3-1iob5s7` · L1 · Use the fraction

- **Question:** What is 3/4 of 20?
- **Answer:** 15
- **Alts:** (none)
- **Hint:** 1/4 of 20 = 5. 3/4 of 20 = 3 × 5 = 15.

#### `s3-1qiyoxw` · L1 · Use the fraction

- **Question:** What is 2/5 of 45?
- **Answer:** 18
- **Alts:** (none)
- **Hint:** 1/5 of 45 = 9. 2/5 of 45 = 2 × 9 = 18.

#### `s3-028autg` · L1 · Use the same-size whole

- **Question:** What is 5/8 − 1/4?
- **Answer:** 3/8
- **Alts:** three eighths, three-eighths
- **Hint:** 1/4 = 2/8. 5/8 − 2/8 = 3/8.

#### `s3-0vfqgps` · L1 · Use the fraction

- **Question:** What is 1/3 of $24?
- **Answer:** $8
- **Alts:** 8, $8.00, 8.00
- **Hint:** Divide by 3: $24 ÷ 3 = $8.

#### `s3-0llnr8d` · L2 · Use the complement

- **Question:** Sam has $40. He spends 3/8 of it. How much does he have left?
- **Answer:** $25
- **Alts:** 25, $25.00, 25.00
- **Hint:** 1/8 of $40 = $5. He spends 3 × $5 = $15. $40 − $15 = $25.

#### `s3-1ou0urm` · L2 · Use the same-size whole

- **Question:** What is 3/4 + 5/8? Write it as a mixed number.
- **Answer:** 1 3/8
- **Alts:** 1 and 3/8
- **Hint:** 3/4 = 6/8. 6/8 + 5/8 = 11/8. 11/8 = 1 3/8.

#### `s3-14hll49` · L2 · Use the same-size whole

- **Question:** What is 1 1/2 − 3/4?
- **Answer:** 3/4
- **Alts:** three quarters, three-quarters
- **Hint:** 1 1/2 = 6/4. 6/4 − 3/4 = 3/4.

#### `s3-0lqsdjr` · L2 · Working backwards

- **Question:** 2/3 of a number is 24. What is the number?
- **Answer:** 36
- **Alts:** (none)
- **Hint:** 2/3 is 24, so 1/3 is 24 ÷ 2 = 12. The whole is 3 × 12 = 36.

#### `s3-1e4o0vh` · L2 · Use the complement

- **Question:** A class has 28 students. 3/7 of them walk to school. How many students do not walk?
- **Answer:** 16
- **Alts:** 16 student, 16 students
- **Hint:** 1/7 of 28 = 4. 3/7 of 28 = 12 walk. 28 − 12 = 16 do not walk.

#### `s3-1ltp9qw` · L2 · Use the same-size whole

- **Question:** What is 5/6 + 1/3 − 1/2?
- **Answer:** 2/3
- **Alts:** two thirds, two-thirds
- **Hint:** Use sixths: 5/6 + 2/6 − 3/6. 5 + 2 − 3 = 4, so 4/6. 4/6 = 2/3.

#### `s3-1wgviki` · L2 · Use the complement

- **Question:** Ruby uses 3/10 of a bag of rice on Monday and 2/5 of the bag on Tuesday. What fraction of the bag is left?
- **Answer:** 3/10
- **Alts:** three tenths, three-tenths
- **Hint:** 2/5 = 4/10. Used: 3/10 + 4/10 = 7/10. Left: 10/10 − 7/10 = 3/10.

#### `s3-0ljv5cy` · L2 · Use the fraction

- **Question:** What is 7/10 of 250 m?
- **Answer:** 175 m
- **Alts:** 175m, 175, 175 metres, 175 meters
- **Hint:** 1/10 of 250 m = 25 m. 7/10 of 250 m = 7 × 25 = 175 m.

#### `s3-0337v1d` · L3 · Working backwards

- **Question:** Priya spent 1/4 of her money on a book, then 1/2 of what was left on lunch. She had $15 left. How much did she start with?
- **Options:** A $20 (took $15 as 3/4 of the money) · B $30 (undid only the lunch) · **C $40** (right) · D $60 (took 1/4 + 1/2 = 3/4 as spent, so $15 as 1/4 of the money) · E $120 (multiplied $15 by 8 instead of 8/3)
- **Answer:** C
- **Hint:** Before lunch she had 2 × $15 = $30. $30 is 3/4 of her money, so 1/4 is $10. She started with 4 × $10 = $40. So the answer is C: $40.

#### `s3-08bv5qd` · L3 · Use the same-size whole

- **Question:** What is 1/2 + 1/3 + 1/6?
- **Options:** A 3/11 (added the numerators and the denominators) · B 5/6 (left out the 1/6) · C 3/6 (added the numerators and kept the last denominator) · D 1/36 (multiplied instead of adding) · **E 1** (right)
- **Answer:** E
- **Hint:** Use sixths: 3/6 + 2/6 + 1/6 = 6/6. 6/6 = 1. So the answer is E: 1.

#### `s3-19kdlc7` · L3 · Work step by step

- **Question:** A rope is 24 m long. Yusuf cuts off 3/8 of it, then 1/3 of what is left. How long is the rope that is left now?
- **Options:** A 5 m (gave the second piece cut off) · B 7 m (took 1/3 of 24 m, not of what was left) · C 9 m (gave the first piece cut off) · **D 10 m** (right) · E 15 m (stopped after the first cut)
- **Answer:** D
- **Hint:** First cut: 3/8 of 24 = 9 m, leaving 15 m. Second cut: 1/3 of 15 = 5 m. 15 − 5 = 10 m. So the answer is D: 10 m.

#### `s3-1r0w83z` · L3 · Working backwards

- **Question:** 3/5 of the students in a club are girls. There are 12 boys. How many students are in the club?
- **Options:** A 18 (found 3/2 of 12) · B 20 (took the 12 boys as 3/5 of the club) · **C 30** (right) · D 36 (multiplied 12 by 3) · E 60 (multiplied 12 by 5)
- **Answer:** C
- **Hint:** The boys are 1 − 3/5 = 2/5 of the club. 2/5 is 12, so 1/5 is 6. The club has 5 × 6 = 30 students. So the answer is C: 30.

#### `s3-0itrn9m` · L3 · Use the same-size whole

- **Question:** What is 2 1/4 − 5/8?
- **Options:** A 3/8 (left out the whole number) · B 1 3/8 (renamed 2 1/4 as 1 8/8 and lost the 1/4) · **C 1 5/8** (right) · D 2 3/8 (took 1/4 away from 5/8 instead) · E 2 7/8 (added instead of taking away)
- **Answer:** C
- **Hint:** 2 1/4 = 2 2/8 = 1 10/8. 1 10/8 − 5/8 = 1 5/8. So the answer is C: 1 5/8.

#### `s3-1kh78ft` · L3 · Work step by step

- **Question:** A tank holds 600 L when it is full. It is 3/4 full. Then 1/5 of a full tank is used. How many litres are in the tank now?
- **Options:** A 120 L (gave the water used) · **B 330 L** (right) · C 360 L (took 1/5 of the water in the tank, not of a full tank) · D 450 L (stopped after finding 3/4) · E 480 L (started from a full tank)
- **Answer:** B
- **Hint:** 3/4 of 600 L = 450 L. 1/5 of 600 L = 120 L. 450 − 120 = 330 L. So the answer is B: 330 L.

### Unit 12 Coordinates (first quadrant) (MA3-GM-01, Part A, Year 5)

Summary cards: Reading coordinates; Moving a point; Shapes on a grid.

#### `s3-1u52t12` · L1 · Draw a diagram

- **Question:** Use the grid. What are the coordinates of point A?
- **Answer:** (2, 5)
- **Alts:** 2, 5
- **Figure:** grid (REQUIRED)
- **Hint:** A is 2 across from O and 5 up. Across first, then up: (2, 5).

#### `s3-1dt25ag` · L1 · Draw a diagram

- **Question:** Use the grid. Which point is at (6, 3)?
- **Answer:** B
- **Alts:** point B, Point B
- **Figure:** grid (REQUIRED)
- **Hint:** Go 6 across, then 3 up. The point there is B.

#### `s3-106wlsm` · L1 · Draw a diagram

- **Question:** Use the grid. What is the x-coordinate of point C?
- **Answer:** 4
- **Alts:** (none)
- **Figure:** grid (REQUIRED)
- **Hint:** The x-coordinate is how far across. C is 4 across. So it is 4.

#### `s3-1gflknw` · L1 · Draw a diagram

- **Question:** Use the grid. What is the y-coordinate of point D?
- **Answer:** 2
- **Alts:** (none)
- **Figure:** grid (REQUIRED)
- **Hint:** The y-coordinate is how far up. D is 2 up. So it is 2.

#### `s3-13oq0rl` · L1 · Draw a diagram

- **Question:** A point is 3 units to the right of the origin and 4 units up. What are its coordinates?
- **Answer:** (3, 4)
- **Alts:** 3, 4
- **Hint:** Across 3, then up 4. So (3, 4).

#### `s3-1t02la8` · L1 · Draw a diagram

- **Question:** Point P is at (5, 2). It moves 3 units up. What are its new coordinates?
- **Answer:** (5, 5)
- **Alts:** 5, 5
- **Hint:** Up changes only y: 2 + 3 = 5. x stays 5. So (5, 5).

#### `s3-0fbxc9y` · L1 · Draw a diagram

- **Question:** Point Q is at (7, 4). It moves 2 units to the left. What are its new coordinates?
- **Answer:** (5, 4)
- **Alts:** 5, 4
- **Hint:** Left changes only x: 7 − 2 = 5. y stays 4. So (5, 4).

#### `s3-1llgk1k` · L1 · Draw a diagram

- **Question:** A point is on the x-axis, 6 units from the origin. What are its coordinates?
- **Answer:** (6, 0)
- **Alts:** 6, 0
- **Hint:** On the x-axis the point is not up at all, so y = 0. It is 6 across. So (6, 0).

#### `s3-1hjsujw` · L2 · Draw a diagram

- **Question:** Use the grid. A, B and C are three corners of rectangle ABCD. What are the coordinates of D?
- **Answer:** (1, 4)
- **Alts:** 1, 4
- **Figure:** grid (REQUIRED)
- **Hint:** D is above A, so it has the x of A: 1. D is level with C, so it has the y of C: 4. So D is (1, 4).

#### `s3-0e5sosi` · L2 · Draw a diagram

- **Question:** Use the grid. How many units long is side AB of rectangle ABCD?
- **Answer:** 5
- **Alts:** 5 unit, 5 units
- **Figure:** grid (REQUIRED)
- **Hint:** A is at x = 1 and B is at x = 6. 6 − 1 = 5. So AB is 5 units.

#### `s3-18jjjuk` · L2 · Use a formula

- **Question:** Use the grid. What is the perimeter of rectangle ABCD, in units?
- **Answer:** 16
- **Alts:** 16 unit, 16 units
- **Figure:** grid (REQUIRED)
- **Hint:** AB = 5 units and BC = 3 units. Perimeter = 2 × (5 + 3) = 16 units.

#### `s3-0a3qvqq` · L2 · Draw a diagram

- **Question:** Point M is halfway between (2, 3) and (8, 3). What are the coordinates of M?
- **Answer:** (5, 3)
- **Alts:** 5, 3
- **Hint:** Both points have y = 3, so M does too. Halfway from 2 to 8 is 5. So M is (5, 3).

#### `s3-017plly` · L2 · Work step by step

- **Question:** Kai starts at (1, 2). He moves 4 units right and then 3 units up. Where is he now?
- **Answer:** (5, 5)
- **Alts:** 5, 5
- **Hint:** Right 4: x = 1 + 4 = 5. Up 3: y = 2 + 3 = 5. So (5, 5).

#### `s3-0ypbjdr` · L2 · Draw a diagram

- **Question:** Use the grid. Which point is 3 units right of point D and 2 units up?
- **Answer:** E
- **Alts:** point E, Point E
- **Figure:** grid (REQUIRED)
- **Hint:** D is at (1, 2). 3 right and 2 up: (4, 4). The point at (4, 4) is E.

#### `s3-18t54dy` · L2 · Draw a diagram

- **Question:** Square PQRS has corners P(2, 1), Q(5, 1) and R(5, 4). What are the coordinates of S?
- **Answer:** (2, 4)
- **Alts:** 2, 4
- **Hint:** S is above P, so x = 2. S is level with R, so y = 4. So S is (2, 4).

#### `s3-1cfc9zv` · L2 · Spot the structure

- **Question:** The points (1, 1), (2, 3), (3, 5) and (4, 7) follow a pattern. What is the y-coordinate when x = 6?
- **Answer:** 11
- **Alts:** (none)
- **Hint:** Each time x goes up 1, y goes up 2. x = 5 gives 9, and x = 6 gives 11. So y = 11.

#### `s3-1djazii` · L3 · Draw a diagram

- **Question:** A rectangle has corners at (1, 2), (7, 2), (7, 6) and (1, 6). What is its area, in square units?
- **Options:** A 10 (added the two side lengths) · B 12 (halved the area) · C 20 (found the perimeter) · **D 24** (right) · E 42 (multiplied the biggest numbers, 7 × 6)
- **Answer:** D
- **Hint:** Length: 7 − 1 = 6. Width: 6 − 2 = 4. Area = 6 × 4 = 24 square units. So the answer is D: 24.

#### `s3-1bxkb7d` · L3 · Draw a diagram

- **Question:** Ella walks from (0, 0) to (5, 0), then to (5, 4), then to (2, 4). How many units does she walk?
- **Options:** A 9 (left out the last part) · B 11 (took the last part as 2 units) · **C 12** (right) · D 13 (took the last part as 4 units) · E 14 (took the last part as 5 units)
- **Answer:** C
- **Hint:** (0, 0) to (5, 0): 5 units. (5, 0) to (5, 4): 4 units. (5, 4) to (2, 4): 3 units. 5 + 4 + 3 = 12. So the answer is C: 12.

#### `s3-0k6lplk` · L3 · Guess and check

- **Question:** A point has an x-coordinate that is 3 more than its y-coordinate. The two coordinates add to 11. What are its coordinates?
- **Options:** **A (7, 4)** (right) · B (4, 7) (wrote up before across) · C (8, 3) (made the sum 11 but the difference 5) · D (6, 5) (made the sum 11 but the difference 1) · E (7, 3) (took 3 as the y-coordinate)
- **Answer:** A
- **Hint:** Try pairs that add to 11: (6, 5) has a difference of 1; (7, 4) has a difference of 3. ✓ So (7, 4). So the answer is A: (7, 4).

#### `s3-0juueqs` · L3 · Draw a diagram

- **Question:** Use the grid. Point B moves 2 units left and 1 unit up. What are its new coordinates?
- **Options:** A (8, 4) (moved right instead of left) · B (4, 2) (moved down instead of up) · C (5, 5) (moved 1 left and 2 up (mixed up the moves)) · D (4, 3) (moved left but not up) · **E (4, 4)** (right)
- **Answer:** E
- **Figure:** grid (REQUIRED)
- **Hint:** B is at (6, 3). 2 left: x = 6 − 2 = 4. 1 up: y = 3 + 1 = 4. So (4, 4), where point E is. So the answer is E: (4, 4).

#### `s3-0xxzred` · L3 · Spot the structure

- **Question:** The points (2, 1), (4, 2) and (6, 3) are on a straight line. Which of these points is also on the line?
- **Options:** **A (10, 5)** (right) · B (5, 10) (swapped across and up) · C (8, 5) (made y go up by 2 each time) · D (9, 4) (made x go up by 3 instead of 2) · E (8, 3) (kept y the same)
- **Answer:** A
- **Hint:** Each step: x goes up 2 and y goes up 1, so y is half of x. (8, 4), then (10, 5). So (10, 5). So the answer is A: (10, 5).

#### `s3-0hddcbp` · L3 · List systematically

- **Question:** Use the grid. How many of the points A to F have an x-coordinate bigger than their y-coordinate?
- **Options:** A 1 (missed point C) · **B 2** (right) · C 3 (counted the points whose y-coordinate is bigger) · D 5 (counted every point but E) · E 6 (counted all six points)
- **Answer:** B
- **Figure:** grid (REQUIRED)
- **Hint:** A(2, 5) no; B(6, 3) yes; C(4, 1) yes; D(1, 2) no; E(4, 4) no (equal); F(3, 6) no. That is 2 points. So the answer is B: 2.

### Unit 13 Coordinates (four quadrants) (MA3-GM-01, Part B, Year 6)

Summary cards: Four quadrants; Moving across an axis; Reflecting in an axis.

#### `s3-0se7xwc` · L1 · Draw a diagram

- **Question:** Use the grid. Write the coordinates of point A.
- **Answer:** (−3, 2)
- **Alts:** −3, 2
- **Figure:** grid (REQUIRED)
- **Hint:** A is 3 left of O and 2 up. Left is negative: (−3, 2).

#### `s3-0agqauw` · L1 · Draw a diagram

- **Question:** Use the grid. Which point is at (3, −2)?
- **Answer:** B
- **Alts:** point B, Point B
- **Figure:** grid (REQUIRED)
- **Hint:** Go 3 right, then 2 down. The point there is B.

#### `s3-0gxiez3` · L1 · Draw a diagram

- **Question:** Use the grid. What is the y-coordinate of point C?
- **Answer:** −3
- **Alts:** -3, negative 3, minus 3
- **Figure:** grid (REQUIRED)
- **Hint:** C is 3 below the x-axis. Below is negative. So the y-coordinate is −3.

#### `s3-0o12sx0` · L1 · Spot the structure

- **Question:** In which quadrant is the point (−5, 7)?
- **Answer:** second
- **Alts:** 2nd, second quadrant, the second quadrant, 2nd quadrant, 2, quadrant 2, quadrant two, the 2nd quadrant
- **Hint:** x is negative (left) and y is positive (up). Top left is the second quadrant.

#### `s3-1huakct` · L1 · Number line

- **Question:** Point P is at (2, 3). It moves 5 units down. What are its new coordinates?
- **Answer:** (2, −2)
- **Alts:** 2, −2
- **Hint:** Down changes only y: 3 − 5 = −2. So (2, −2).

#### `s3-0ynnr84` · L1 · Number line

- **Question:** Point Q is at (−1, 4). It moves 3 units to the right. What are its new coordinates?
- **Answer:** (2, 4)
- **Alts:** 2, 4
- **Hint:** Right changes only x: −1 + 3 = 2. So (2, 4).

#### `s3-0iqhcrh` · L1 · Spot the structure

- **Question:** What is the x-coordinate of every point on the y-axis?
- **Answer:** 0
- **Alts:** (none)
- **Hint:** The y-axis goes straight up through O. Every point on it is 0 across. So x = 0.

#### `s3-106bh70` · L1 · Draw a diagram

- **Question:** Use the grid. What is the x-coordinate of point E?
- **Answer:** 1
- **Alts:** (none)
- **Figure:** grid (REQUIRED)
- **Hint:** E is 1 to the right of the y-axis. So its x-coordinate is 1.

#### `s3-0y2tz1t` · L2 · Number line

- **Question:** Use the grid. How many units is it from point A to point D?
- **Answer:** 6
- **Alts:** 6 unit, 6 units
- **Figure:** grid (REQUIRED)
- **Hint:** A and D are both at y = 2. From x = −3 to x = 3 is 3 + 3 = 6. So 6 units.

#### `s3-0c2p8i3` · L2 · Draw a diagram

- **Question:** A point is 3 units to the left of the y-axis and 5 units below the x-axis. What are its coordinates?
- **Answer:** (−3, −5)
- **Alts:** −3, −5
- **Hint:** Left 3: x = −3. Down 5: y = −5. So (−3, −5).

#### `s3-0hxue67` · L2 · Work step by step

- **Question:** Point R is at (−2, −3). It moves 6 units right and then 4 units up. Where is it now?
- **Answer:** (4, 1)
- **Alts:** 4, 1
- **Hint:** Right 6: −2 + 6 = 4. Up 4: −3 + 4 = 1. So (4, 1).

#### `s3-03yv927` · L2 · Visualise

- **Question:** The point (5, −2) is reflected in the x-axis. What are the coordinates of its image?
- **Answer:** (5, 2)
- **Alts:** 5, 2
- **Hint:** A reflection in the x-axis keeps x and changes the sign of y. −2 becomes 2. So (5, 2).

#### `s3-1oavczi` · L2 · Spot the structure

- **Question:** Use the grid. Which point is in the third quadrant?
- **Answer:** C
- **Alts:** point C, Point C
- **Figure:** grid (REQUIRED)
- **Hint:** The third quadrant is bottom left: x negative, y negative. Only C(−2, −3) is there.

#### `s3-0bwwolf` · L2 · Draw a diagram

- **Question:** A rectangle has corners at (−3, 1), (2, 1) and (2, −2). What are the coordinates of the fourth corner?
- **Answer:** (−3, −2)
- **Alts:** −3, −2
- **Hint:** The fourth corner lines up with (−3, 1), so x = −3. It lines up with (2, −2), so y = −2. So (−3, −2).

#### `s3-0v2m1xz` · L2 · Number line

- **Question:** How many units is it from (−4, 0) to (3, 0)?
- **Answer:** 7
- **Alts:** 7 unit, 7 units
- **Hint:** From −4 to 0 is 4 units, and from 0 to 3 is 3 units. 4 + 3 = 7 units.

#### `s3-10ikfjd` · L2 · Use a formula

- **Question:** A rectangle has corners at (−2, 3), (4, 3), (4, −1) and (−2, −1). What is its perimeter, in units?
- **Answer:** 20
- **Alts:** 20 unit, 20 units
- **Hint:** Length: from −2 to 4 is 6. Width: from −1 to 3 is 4. Perimeter = 2 × (6 + 4) = 20 units.

#### `s3-15lffgx` · L3 · Spot the structure

- **Question:** Which point is in the fourth quadrant?
- **Options:** A (−3, 5) (this is in the second quadrant (top left)) · B (−3, −5) (this is in the third quadrant (bottom left)) · C (5, 3) (this is in the first quadrant (top right)) · D (0, −5) (this is on the y-axis, not in a quadrant) · **E (3, −5)** (right)
- **Answer:** E
- **Hint:** The fourth quadrant is bottom right: x positive, y negative. So (3, −5). So the answer is E: (3, −5).

#### `s3-0fo7hes` · L3 · Work step by step

- **Question:** A spider starts at (−4, −3). It moves 6 units right, then 5 units up, then 3 units left. Where is it now?
- **Options:** **A (−1, 2)** (right) · B (2, −1) (wrote up before across) · C (5, 2) (moved 3 right instead of left) · D (−1, −8) (moved down instead of up) · E (1, 2) (lost the minus sign)
- **Answer:** A
- **Hint:** x: −4 + 6 − 3 = −1. y: −3 + 5 = 2. So (−1, 2). So the answer is A: (−1, 2).

#### `s3-1xi2i3v` · L3 · Visualise

- **Question:** Use the grid. Which two points are reflections of each other in the y-axis?
- **Options:** A B and F (chose two points on opposite sides of the y-axis at different heights) · B A and F (chose two points on the left) · C C and E (chose two points below the x-axis) · D B and E (chose two points in the fourth quadrant) · **E A and D** (right)
- **Answer:** E
- **Figure:** grid (REQUIRED)
- **Hint:** A reflection in the y-axis changes only the sign of x. A(−3, 2) and D(3, 2). So A and D. So the answer is E: A and D.

#### `s3-0xc5vn7` · L3 · Spot the structure

- **Question:** The points (−3, −1), (−1, 0) and (1, 1) follow a pattern. What is the next point?
- **Options:** **A (3, 2)** (right) · B (2, 3) (wrote up before across) · C (3, 3) (added 2 to both numbers) · D (2, 2) (added 1 to both numbers) · E (3, 1) (kept y the same)
- **Answer:** A
- **Hint:** Each step: x goes up 2 and y goes up 1. (1 + 2, 1 + 1) = (3, 2). So the answer is A: (3, 2).

#### `s3-1cyq8b9` · L3 · Draw a diagram

- **Question:** A square has two corners at (−2, −1) and (3, −1). The square is above these corners. What is the y-coordinate of its top side?
- **Options:** A −6 (went down instead of up) · B 3 (used the x-coordinate 3) · **C 4** (right) · D 5 (gave the side length) · E 6 (counted grid lines instead of gaps)
- **Answer:** C
- **Hint:** Side length: from −2 to 3 is 5. Up 5 from y = −1: −1 + 5 = 4. So y = 4. So the answer is C: 4.

#### `s3-1d6opoj` · L3 · Draw a diagram

- **Question:** Use the grid. Which point is furthest from the x-axis?
- **Options:** A F (measured across from the y-axis (3 units) instead of from the x-axis (1 unit)) · B D (D is high on the grid but only 2 units from the x-axis) · C E (E is 2 units below the x-axis; C is 3 below) · D B (B is far to the right but only 2 units from the x-axis) · **E C** (right)
- **Answer:** E
- **Figure:** grid (REQUIRED)
- **Hint:** The distance from the x-axis is the size of y. C has y = −3: 3 units, more than any other point. So C. So the answer is E: C.

### Unit 14 Length, perimeter and metric units (MA3-GM-02, Part A/B, Years 5–6)

Summary cards: Metric units; Converting lengths; Perimeter; Shapes with missing sides.

#### `s3-08lxt78` · L1 · Convert units first

- **Question:** How many metres are in 3.5 km?
- **Answer:** 3 500 m
- **Alts:** 3 500m, 3 500, 3 500 metres, 3 500 meters, 3500 m, 3500
- **Hint:** 1 km = 1 000 m. 3.5 × 1 000 = 3 500. So 3 500 m.

#### `s3-06ltkxs` · L1 · Convert units first

- **Question:** Write 245 cm in metres.
- **Answer:** 2.45 m
- **Alts:** 2.45m, 2.45, 2.45 metres, 2.45 meters
- **Hint:** 100 cm = 1 m, so divide by 100. 245 ÷ 100 = 2.45. So 2.45 m.

#### `s3-049vt09` · L1 · Convert units first

- **Question:** How many millimetres are in 8.4 cm?
- **Answer:** 84 mm
- **Alts:** 84mm, 84, 84 millimetres, 84 millimeters
- **Hint:** 1 cm = 10 mm. 8.4 × 10 = 84. So 84 mm.

#### `s3-1rb0l38` · L1 · Use a formula

- **Question:** What is the perimeter of a rectangle 9 cm long and 4 cm wide?
- **Answer:** 26 cm
- **Alts:** 26cm, 26, 26 centimetres, 26 centimeters
- **Hint:** Perimeter = 2 × (9 + 4). 2 × 13 = 26. So 26 cm.

#### `s3-1abhbho` · L1 · Use a formula

- **Question:** A square has sides of 7 m. What is its perimeter?
- **Answer:** 28 m
- **Alts:** 28m, 28, 28 metres, 28 meters
- **Hint:** A square has 4 equal sides. 4 × 7 = 28. So 28 m.

#### `s3-1lvjfhi` · L1 · Convert units first

- **Question:** Which unit would you use for the distance between two towns: mm, cm, m or km?
- **Answer:** km
- **Alts:** kilometres, kilometre, kilometers
- **Hint:** Towns are many thousands of metres apart. Long distances are measured in kilometres: km.

#### `s3-1widy7y` · L1 · Convert units first

- **Question:** Write 1 250 m in kilometres.
- **Answer:** 1.25 km
- **Alts:** 1.25km, 1.25, 1.25 kilometres, 1.25 kilometers
- **Hint:** 1 000 m = 1 km, so divide by 1 000. 1 250 ÷ 1 000 = 1.25. So 1.25 km.

#### `s3-0jagbbj` · L1 · Read the scale

- **Question:** Use the ruler. How long is the ribbon, in centimetres?
- **Answer:** 6.6 cm
- **Alts:** 6.6cm, 6.6, 6.6 centimetres, 6.6 centimeters
- **Figure:** ruler 0 to 10 cm with mm marks; Ribbon from 2 to 8.6 cm (REQUIRED)
- **Hint:** The ribbon starts at 2 cm and ends at 8.6 cm. 8.6 − 2 = 6.6. So 6.6 cm.

#### `s3-03br9mx` · L2 · Use a formula

- **Question:** A rectangular garden is 12.5 m long and 8 m wide. What is its perimeter?
- **Answer:** 41 m
- **Alts:** 41m, 41, 41 metres, 41 meters
- **Hint:** Perimeter = 2 × (12.5 + 8). 2 × 20.5 = 41. So 41 m.

#### `s3-01w3ohe` · L2 · Working backwards

- **Question:** The perimeter of a square is 36 cm. How long is each side?
- **Answer:** 9 cm
- **Alts:** 9cm, 9, 9 centimetres, 9 centimeters
- **Hint:** A square has 4 equal sides. 36 ÷ 4 = 9. So 9 cm.

#### `s3-1etzfd1` · L2 · Working backwards

- **Question:** A rectangle has a perimeter of 30 m. Its length is 9 m. How wide is it?
- **Answer:** 6 m
- **Alts:** 6m, 6, 6 metres, 6 meters
- **Hint:** Length + width is half the perimeter: 30 ÷ 2 = 15. 15 − 9 = 6. So 6 m.

#### `s3-1upyxew` · L2 · Work step by step

- **Question:** What is the perimeter of this shape?
- **Answer:** 34 m
- **Alts:** 34m, 34, 34 metres, 34 meters
- **Figure:** rectilinear (REQUIRED)
- **Hint:** Add every side: 10 + 4 + 4 + 3 + 6 + 7. = 34. So 34 m.

#### `s3-09567em` · L2 · Convert units first

- **Question:** Hana runs 4 laps of a 400 m track and then 750 m more. How many kilometres does she run?
- **Answer:** 2.35 km
- **Alts:** 2.35km, 2.35, 2.35 kilometres, 2.35 kilometers
- **Hint:** 4 × 400 = 1 600 m. 1 600 + 750 = 2 350 m. 2 350 m = 2.35 km.

#### `s3-0v2p468` · L2 · Convert units first

- **Question:** A plank is 2 m long. Arjun cuts off 65 cm and then 48 cm. How many centimetres of the plank are left?
- **Answer:** 87 cm
- **Alts:** 87cm, 87, 87 centimetres, 87 centimeters
- **Hint:** 2 m = 200 cm. 65 + 48 = 113 cm cut off. 200 − 113 = 87 cm.

#### `s3-1iypwgu` · L2 · Convert units first

- **Question:** Which is longest: 0.8 m, 85 cm or 790 mm?
- **Answer:** 85 cm
- **Alts:** 85cm, 85 centimetres, 85 centimeters, 0.85 m, 0.85m, 850 mm, 850mm
- **Hint:** Change them all to centimetres. 0.8 m = 80 cm and 790 mm = 79 cm. 85 cm is the longest.

#### `s3-0wd7nr1` · L2 · Work step by step

- **Question:** A rectangular paddock is 120 m long and 45 m wide. Fence posts go all the way round it, 5 m apart. How many posts are there?
- **Answer:** 66
- **Alts:** 66 post, 66 posts
- **Hint:** Perimeter = 2 × (120 + 45) = 330 m. All the way round, there is one post for each 5 m gap. 330 ÷ 5 = 66 posts.

#### `s3-0723qqu` · L3 · Spot the structure

- **Question:** Some sides of this shape have no label. What is its perimeter?
- **Options:** A 23 cm (added only the labelled sides) · B 32 cm (missed the top side) · **C 40 cm** (right) · D 46 cm (doubled the labelled sides) · E 96 cm (multiplied 12 by 8)
- **Answer:** C
- **Figure:** rectilinear (REQUIRED)
- **Hint:** The two top sides add to the bottom side: 12 cm. The two right sides add to the left side: 8 cm. Perimeter = 12 + 12 + 8 + 8 = 40 cm. So the answer is C: 40 cm.

#### `s3-1bjqnk0` · L3 · Convert units first

- **Question:** A snail crawls 4.5 mm each second. How far does it crawl in 1 minute, in centimetres?
- **Options:** A 0.27 cm (divided by 1 000) · B 2.7 cm (divided by 100 instead of 10) · **C 27 cm** (right) · D 45 cm (took a minute as 10 seconds) · E 270 cm (forgot to change millimetres to centimetres)
- **Answer:** C
- **Hint:** 60 seconds × 4.5 mm = 270 mm. 10 mm = 1 cm, so 270 ÷ 10 = 27. So 27 cm. So the answer is C: 27 cm.

#### `s3-1d1x8w3` · L3 · Bar model

- **Question:** A rectangle is twice as long as it is wide. Its perimeter is 48 m. How long is it?
- **Options:** A 8 m (gave the width) · B 12 m (took the shape as a square) · **C 16 m** (right) · D 24 m (halved the perimeter) · E 32 m (doubled the length)
- **Answer:** C
- **Hint:** Width + length = 48 ÷ 2 = 24. The length is 2 widths, so 3 widths = 24 and one width is 8. Length = 2 × 8 = 16 m. So the answer is C: 16 m.

#### `s3-1raxfjj` · L3 · Work step by step

- **Question:** Leila walks 1.2 km to school and 1.2 km back each day for 5 days. How many metres does she walk?
- **Options:** A 12 m (gave the answer in kilometres) · B 1 200 m (worked out only one trip) · C 6 000 m (forgot the walk back) · **D 12 000 m** (right) · E 120 000 m (multiplied by 10 000 instead of 1 000)
- **Answer:** D
- **Hint:** Each day: 2 × 1.2 = 2.4 km. 5 days: 5 × 2.4 = 12 km. 12 km = 12 × 1 000 = 12 000 m. So the answer is D: 12 000 m.

#### `s3-1yxawwq` · L3 · Convert units first

- **Question:** Which list goes from shortest to longest?
- **Options:** **A 45 mm, 5 cm, 0.6 m, 70 cm** (right) · B 0.6 m, 5 cm, 45 mm, 70 cm (ordered the numbers and ignored the units) · C 5 cm, 45 mm, 0.6 m, 70 cm (thought 45 mm is longer than 5 cm) · D 45 mm, 5 cm, 70 cm, 0.6 m (thought 0.6 m is longer than 70 cm) · E 70 cm, 0.6 m, 5 cm, 45 mm (ordered from longest to shortest)
- **Answer:** A
- **Hint:** In centimetres: 45 mm = 4.5 cm, 5 cm, 0.6 m = 60 cm, 70 cm. So 45 mm, 5 cm, 0.6 m, 70 cm. So the answer is A: 45 mm, 5 cm, 0.6 m, 70 cm.

#### `s3-0xnfw28` · L3 · Read the scale

- **Question:** Use the ruler. How many millimetres longer is the pen than the pencil?
- **Options:** A 0.9 mm (gave the answer in centimetres) · **B 9 mm** (right) · C 24 mm (read the pen from 0 instead of from where it starts) · D 77 mm (gave the length of the pen) · E 145 mm (added the two lengths)
- **Answer:** B
- **Figure:** ruler 0 to 10 cm with mm marks; Pen from 1.5 to 9.2 cm, Pencil from 0 to 6.8 cm (REQUIRED)
- **Hint:** Pen: 9.2 − 1.5 = 7.7 cm = 77 mm. Pencil: 6.8 cm = 68 mm. 77 − 68 = 9 mm. So the answer is B: 9 mm.

### Unit 15 Angles (MA3-GM-03, Part A/B, Years 5–6)

Summary cards: Types of angles; Angles on a straight line; Angles at a point; Estimating angles.

#### `s3-1aozz1k` · L1 · Spot the structure

- **Question:** What type of angle is 75°?
- **Answer:** acute
- **Alts:** an acute angle, acute angle
- **Hint:** 75° is less than 90°. So it is acute.

#### `s3-1s8fxn1` · L1 · Spot the structure

- **Question:** What type of angle is 210°?
- **Answer:** reflex
- **Alts:** a reflex angle, reflex angle
- **Hint:** 210° is more than 180° and less than 360°. So it is reflex.

#### `s3-1a83th5` · L1 · Spot the structure

- **Question:** How many degrees are in a right angle?
- **Answer:** 90°
- **Alts:** 90, 90 degrees, 90 deg
- **Hint:** A right angle is a quarter turn. 360° ÷ 4 = 90°.

#### `s3-020db7o` · L1 · Write an equation

- **Question:** The two angles are on a straight line. What is the size of angle a?
- **Answer:** 115°
- **Alts:** 115, 115 degrees, 115 deg
- **Figure:** angles at a point, rays at 0°, 65°, 180°; labels 65°, a, a straight line (REQUIRED)
- **Hint:** Angles on a straight line add to 180°. a = 180° − 65° = 115°.

#### `s3-0w7rlxf` · L1 · Write an equation

- **Question:** Three angles meet at a point. What is the size of angle x?
- **Answer:** 145°
- **Alts:** 145, 145 degrees, 145 deg
- **Figure:** angles at a point, rays at 0°, 95°, 215°; labels 95°, 120°, x (REQUIRED)
- **Hint:** Angles at a point add to 360°. x = 360° − 95° − 120° = 145°.

#### `s3-0ez46ts` · L1 · Spot the structure

- **Question:** Which of these angles is acute: 95°, 180°, 40° or 270°?
- **Answer:** 40°
- **Alts:** 40, 40 degrees, 40 deg
- **Hint:** Acute means less than 90°. Only 40° is less than 90°.

#### `s3-0qe8qt7` · L1 · Spot the structure

- **Question:** How many degrees are in a straight angle?
- **Answer:** 180°
- **Alts:** 180, 180 degrees, 180 deg
- **Hint:** A straight angle is a half turn. 360° ÷ 2 = 180°.

#### `s3-15wwhu6` · L1 · Visualise

- **Question:** Is the angle marked ? acute, right or obtuse?
- **Answer:** obtuse
- **Alts:** an obtuse angle, obtuse angle
- **Figure:** angles at a point, rays at 0°, 150°; labels ? (REQUIRED)
- **Hint:** The angle is wider than a right angle. It is less than a straight line. So it is obtuse.

#### `s3-1gr2st1` · L2 · Write an equation

- **Question:** Two straight lines cross. What is the size of angle p?
- **Answer:** 110°
- **Alts:** 110, 110 degrees, 110 deg
- **Figure:** angles at a point, rays at 20°, 90°, 200°, 270°; labels 70°, p, a straight line (REQUIRED)
- **Hint:** p and 70° are on a straight line. p = 180° − 70° = 110°.

#### `s3-1gpte3u` · L2 · Spot the structure

- **Question:** Two straight lines cross. What is the size of angle c?
- **Answer:** 125°
- **Alts:** 125, 125 degrees, 125 deg
- **Figure:** angles at a point, rays at 30°, 85°, 210°, 265°; labels 55°, c, a straight line (REQUIRED)
- **Hint:** The angle next to 55° on a straight line is 180° − 55° = 125°. c is vertically opposite that angle, and vertically opposite angles are equal. So c = 125°.

#### `s3-0ku5zbg` · L2 · Write an equation

- **Question:** One angle at the point is a right angle. What is the size of angle y?
- **Answer:** 200°
- **Alts:** 200, 200 degrees, 200 deg
- **Figure:** angles at a point, rays at 0°, 90°, 160°; labels 70°, y (REQUIRED)
- **Hint:** Angles at a point add to 360°. y = 360° − 90° − 70° = 200°.

#### `s3-0oyjlqm` · L2 · Write an equation

- **Question:** The three angles are on a straight line. What is the size of angle m?
- **Answer:** 75°
- **Alts:** 75, 75 degrees, 75 deg
- **Figure:** angles at a point, rays at 0°, 40°, 115°, 180°; labels 40°, m, 65°, a straight line (REQUIRED)
- **Hint:** Angles on a straight line add to 180°. m = 180° − 40° − 65° = 75°.

#### `s3-1org9gz` · L2 · Write an equation

- **Question:** Angles a and b are on a straight line. Angle a is 30° more than angle b. What is the size of angle a?
- **Answer:** 105°
- **Alts:** 105, 105 degrees, 105 deg
- **Hint:** a + b = 180° and a − b = 30°. Take away the extra 30°: 150° shared equally gives b = 75°. a = 75° + 30° = 105°.

#### `s3-1izllna` · L2 · Bar model

- **Question:** One angle is 3 times the size of the angle next to it, and together they make a straight line. What is the size of the larger angle?
- **Answer:** 135°
- **Alts:** 135, 135 degrees, 135 deg
- **Hint:** 4 equal parts make 180°, so one part is 45°. The larger angle is 3 × 45° = 135°.

#### `s3-1je6ny9` · L2 · Visualise

- **Question:** What is the angle between the hands of a clock at 3 o'clock?
- **Answer:** 90°
- **Alts:** 90, 90 degrees, 90 deg
- **Hint:** The hands point to 12 and 3: a quarter turn. 360° ÷ 4 = 90°.

#### `s3-01ldoe2` · L2 · Scaling

- **Question:** How many degrees does the minute hand of a clock turn in 20 minutes?
- **Answer:** 120°
- **Alts:** 120, 120 degrees, 120 deg
- **Hint:** 60 minutes is a full turn, 360°. 20 minutes is 1/3 of that: 360° ÷ 3 = 120°.

#### `s3-195ay26` · L3 · Write an equation

- **Question:** The two angles marked x are equal. What is the size of x?
- **Options:** A 35° (halved again) · **B 70°** (right) · C 100° (thought x matches the 100° angle) · D 120° (thought x matches the 120° angle) · E 140° (found both angles together)
- **Answer:** B
- **Figure:** angles at a point, rays at 0°, 100°, 170°, 240°; labels 100°, x, x, 120° (REQUIRED)
- **Hint:** Angles at a point add to 360°. 360° − 100° − 120° = 140° for the two x angles. x = 140° ÷ 2 = 70°. So the answer is B: 70°.

#### `s3-05d4lm3` · L3 · Spot the structure

- **Question:** Two straight lines cross. What is a + b + c?
- **Options:** A 180° (thought a, b and c are on one straight line) · B 260° (added only a and c) · **C 310°** (right) · D 360° (added all four angles, including the 50°) · E 390° (took b as 130° too)
- **Answer:** C
- **Figure:** angles at a point, rays at 0°, 50°, 180°, 230°; labels 50°, a, b, c, a straight line (REQUIRED)
- **Hint:** a = 180° − 50° = 130° (straight line). b = 50° (vertically opposite). c = 130° (vertically opposite a). 130° + 50° + 130° = 310°. So the answer is C: 310°.

#### `s3-1uc8g8m` · L3 · Spot the structure

- **Question:** What is the smaller angle between the hands of a clock at 4 o'clock?
- **Options:** A 40° (took each hour gap as 10°) · B 90° (used 3 o'clock) · **C 120°** (right) · D 150° (counted 5 hour gaps) · E 240° (gave the larger angle)
- **Answer:** C
- **Hint:** Each hour gap is 360° ÷ 12 = 30°. From 12 to 4 is 4 gaps: 4 × 30° = 120°. So the answer is C: 120°.

#### `s3-153tjbv` · L3 · Bar model

- **Question:** Two angles make a full turn. One is 3 times the size of the other. What is the size of the reflex angle?
- **Options:** A 90° (gave the smaller angle) · B 120° (shared 360° into 3 parts) · C 135° (used 180° instead of 360°) · D 240° (took 2 parts of 120°) · **E 270°** (right)
- **Answer:** E
- **Hint:** 4 equal parts make 360°, so one part is 90°. The larger angle is 3 × 90° = 270°, which is reflex. So the answer is E: 270°.

#### `s3-1xm0y4o` · L3 · Spot the structure

- **Question:** Which list has an acute angle, an obtuse angle and a reflex angle, in that order?
- **Options:** **A 35°, 120°, 200°** (right) · B 35°, 90°, 200° (90° is a right angle, not obtuse) · C 120°, 35°, 200° (the acute and obtuse angles are the wrong way round) · D 35°, 120°, 180° (180° is a straight angle, not reflex) · E 95°, 120°, 200° (95° is obtuse, not acute)
- **Answer:** A
- **Hint:** 35° is less than 90°: acute. 120° is between 90° and 180°: obtuse. 200° is between 180° and 360°: reflex. So the answer is A: 35°, 120°, 200°.

#### `s3-0py9xlb` · L3 · Visualise

- **Question:** Which is the best estimate of the angle marked ?
- **Options:** A 55° (read the angle on the other side of the line) · B 90° (took it as a right angle) · **C 125°** (right) · D 180° (took it as a straight line) · E 235° (gave the reflex angle outside)
- **Answer:** C
- **Figure:** angles at a point, rays at 0°, 125°; labels ? (REQUIRED)
- **Hint:** The angle is more than a right angle and less than a straight line. It is a little less than halfway between 90° and 180° (135°). So about 125°. So the answer is C: 125°.

### Unit 16 Properties and transformations (MA3-2DS-01, Part A/B, Years 5–6)

Summary cards: Triangles; Quadrilaterals; Line symmetry; Transformations.

#### `s3-02o3gq4` · L1 · Spot the structure

- **Question:** A triangle has all three sides equal. What type of triangle is it?
- **Answer:** equilateral
- **Alts:** equilateral triangle, an equilateral triangle
- **Hint:** Three equal sides: equilateral.

#### `s3-0231xyt` · L1 · Spot the structure

- **Question:** A triangle has exactly two equal sides. What type of triangle is it?
- **Answer:** isosceles
- **Alts:** isosceles triangle, an isosceles triangle, isoceles, isoceles triangle, an isoceles triangle
- **Hint:** Exactly two equal sides: isosceles.

#### `s3-03lnwu5` · L1 · Spot the structure

- **Question:** Which quadrilateral has 4 equal sides and 4 right angles?
- **Answer:** square
- **Alts:** a square
- **Hint:** 4 equal sides and 4 right angles: a square.

#### `s3-08xy2ac` · L1 · Visualise

- **Question:** How many lines of symmetry does a rectangle that is not a square have?
- **Answer:** 2
- **Alts:** 2 line, 2 lines
- **Hint:** One line down the middle and one across the middle. The diagonals are not lines of symmetry. So 2 lines.

#### `s3-1vpozs0` · L1 · Visualise

- **Question:** A shape slides 3 squares to the right without turning. What is this transformation called?
- **Answer:** translation
- **Alts:** a translation, translate, slide, a slide, translated
- **Hint:** A slide with no turning is a translation.

#### `s3-1oqa38c` · L1 · Visualise

- **Question:** A shape is flipped over a line to make its mirror image. What is this transformation called?
- **Answer:** reflection
- **Alts:** a reflection, reflect, flip, a flip, reflected
- **Hint:** Flipping over a line is a reflection.

#### `s3-19j7s0y` · L1 · Visualise

- **Question:** How many lines of symmetry does this regular hexagon have?
- **Answer:** 6
- **Alts:** 6 line, 6 lines
- **Figure:** regular polygon, 6 sides, no labels (HELPFUL)
- **Hint:** A regular polygon has as many lines of symmetry as sides. A hexagon has 6 sides. So 6 lines.

#### `s3-0j9vg3u` · L1 · Spot the structure

- **Question:** Which quadrilateral has exactly one pair of parallel sides?
- **Answer:** trapezium
- **Alts:** a trapezium
- **Hint:** Exactly one pair of parallel sides: a trapezium.

#### `s3-1ipogar` · L2 · Spot the structure

- **Question:** A triangle has sides of 5 cm, 7 cm and 9 cm. What type of triangle is it, by its sides?
- **Answer:** scalene
- **Alts:** scalene triangle, a scalene triangle
- **Hint:** No two sides are equal. So it is scalene.

#### `s3-0w2j9gt` · L2 · Spot the structure

- **Question:** A triangle has angles of 90°, 45° and 45°. What type of triangle is it, by its sides?
- **Answer:** isosceles
- **Alts:** isosceles triangle, right isosceles, right-angled isosceles, right angled isosceles, isoceles, isoceles triangle, an isoceles triangle
- **Hint:** Two equal angles (45° and 45°) means two equal sides. So it is isosceles.

#### `s3-19dphth` · L2 · Visualise

- **Question:** The shaded shape is reflected in the dashed line. How many squares do the shape and its reflection cover together?
- **Answer:** 12
- **Alts:** 12 square, 12 squares
- **Figure:** squares grid 8 × 5, a shape of 6 squares, a dashed line x = 4 (REQUIRED)
- **Hint:** The shape covers 6 squares. Its reflection is the same size: 6 squares. 6 + 6 = 12 squares.

#### `s3-0k90tno` · L2 · Draw a diagram

- **Question:** A counter on square B2 is translated 3 squares right and 2 squares up. On which square does it land?
- **Answer:** E4
- **Alts:** e4
- **Figure:** grid map, columns A–F, rows 1–5; Counter in B2 (REQUIRED)
- **Hint:** 3 right: B → C → D → E. 2 up: 2 → 3 → 4. So E4.

#### `s3-1fwj6mz` · L2 · Visualise

- **Question:** How many lines of symmetry does this kite have?
- **Answer:** 1
- **Alts:** 1 line, 1 lines
- **Figure:** polygon, 4 sides (REQUIRED)
- **Hint:** The kite folds onto itself only along the line from its top corner to its bottom corner. So 1 line.

#### `s3-0rdt8op` · L2 · Visualise

- **Question:** A square is cut along one of its diagonals. What two shapes are made?
- **Answer:** triangles
- **Alts:** 2 triangles, two triangles, right-angled triangles, isosceles triangles, two right-angled triangles, 2 right-angled triangles, two right angled triangles, 2 right angled triangles, 2 isosceles triangles, two isosceles triangles, 2 right-angled isosceles triangles
- **Hint:** A diagonal joins opposite corners. It cuts the square into 2 triangles (right-angled and isosceles).

#### `s3-086z2ku` · L2 · Visualise

- **Question:** How many degrees does a shape turn in a half turn?
- **Answer:** 180°
- **Alts:** 180, 180 degrees, 180 deg
- **Hint:** A full turn is 360°. Half of 360° is 180°.

#### `s3-18e8gvk` · L2 · Spot the structure

- **Question:** Which quadrilateral has 4 equal sides but no right angles?
- **Answer:** rhombus
- **Alts:** a rhombus
- **Hint:** 4 equal sides without right angles: a rhombus.

#### `s3-0exo4sb` · L3 · Spot the structure

- **Question:** Which statement is always true?
- **Options:** A A rhombus is a square. (only a rhombus with right angles is a square) · B A trapezium has two pairs of parallel sides. (that is a parallelogram; a trapezium has one pair) · C A rectangle has 4 lines of symmetry. (only a square has 4; a rectangle has 2) · D An isosceles triangle has 3 equal sides. (that is an equilateral triangle) · **E A square is a rhombus.** (right)
- **Answer:** E
- **Hint:** A square has 4 equal sides, so it is a rhombus. So "A square is a rhombus." is always true. So the answer is E: A square is a rhombus..

#### `s3-0ubfwqt` · L3 · Visualise

- **Question:** How many lines of symmetry does the shaded shape have?
- **Options:** A 4 (counted the lines of a square) · B 3 (counted the lines of a triangle) · C 2 (counted a line across as well) · **D 1** (right) · E 0 (missed the line down the middle)
- **Answer:** D
- **Figure:** squares grid 5 × 5, a shape of 5 squares (REQUIRED)
- **Hint:** Fold down the middle: the halves match. Fold across: the top bar does not match the stem. So 1 line. So the answer is D: 1.

#### `s3-1deuexo` · L3 · Spot the structure

- **Question:** A triangle has angles of 30°, 60° and 90°. Which name fits it?
- **Options:** **A right-angled scalene** (right) · B right-angled isosceles (isosceles needs two equal angles) · C obtuse-angled scalene (90° is a right angle, not obtuse) · D acute-angled scalene (a 90° angle is not acute) · E equilateral (every angle would be 60°)
- **Answer:** A
- **Hint:** It has a 90° angle: right-angled. No two angles are equal, so no two sides are equal: scalene. So the answer is A: right-angled scalene.

#### `s3-1w2sfjr` · L3 · Visualise

- **Question:** A flag on a pole points north. It is rotated a quarter turn clockwise. Which way does it point now?
- **Options:** A west (turned anticlockwise) · B south (made a half turn) · C north (made a full turn) · D north-east (made an eighth of a turn) · **E east** (right)
- **Answer:** E
- **Hint:** Clockwise from north: north → east is a quarter turn. So east. So the answer is E: east.

#### `s3-1pp3hjl` · L3 · Spot the structure

- **Question:** A rectangle 8 cm long and 2 cm wide is cut into two equal pieces. The pieces fit together to make a square with no gaps or overlaps. How long is a side of the square?
- **Options:** A 2 cm (kept the width of the rectangle) · **B 4 cm** (right) · C 5 cm (shared the perimeter, 20 cm, into 4) · D 8 cm (kept the length of the rectangle) · E 16 cm (gave the area)
- **Answer:** B
- **Hint:** The square covers the same area: 8 × 2 = 16 cm². 4 × 4 = 16, so a side is 4 cm. So the answer is B: 4 cm.

#### `s3-0jnf3sg` · L3 · List systematically

- **Question:** How many of these shapes have at least one line of symmetry: a square, a parallelogram that is not a rectangle, an isosceles triangle, a scalene triangle and a kite?
- **Options:** A 1 (counted only the square) · B 2 (missed the kite) · **C 3** (right) · D 4 (counted the parallelogram) · E 5 (counted every shape)
- **Answer:** C
- **Hint:** Square: yes. Parallelogram (not a rectangle): no. Isosceles triangle: yes. Scalene triangle: no. Kite: yes. So 3 shapes. So the answer is C: 3.

### Unit 17 Area of rectangles (MA3-2DS-02, Part A, Year 5)

Summary cards: Area of a rectangle; Square units; Subtract areas; Working backwards.

#### `s3-00nl6s4` · L1 · Use a formula

- **Question:** A rectangle is 8 cm long and 5 cm wide. What is its area?
- **Answer:** 40 cm²
- **Alts:** 40cm², 40 cm2, 40 square centimetres, 40 square centimeters, 40 sq cm, 40 cm squared, 40 square cm, 40
- **Figure:** rect, AB 8 cm, BC 5 cm (HELPFUL)
- **Hint:** Area = length × width. 8 × 5 = 40. The area is 40 cm².

#### `s3-11eqf6r` · L1 · Use a formula

- **Question:** A rug is 3 m long and 2 m wide. What is its area?
- **Answer:** 6 m²
- **Alts:** 6m², 6 m2, 6 square metres, 6 square meters, 6 sq m, 6 m squared, 6 square m, 6
- **Hint:** Area = length × width. 3 × 2 = 6. The area is 6 m².

#### `s3-0trnfqt` · L1 · Use a formula

- **Question:** A square tile has sides of 9 cm. What is its area?
- **Answer:** 81 cm²
- **Alts:** 81cm², 81 cm2, 81 square centimetres, 81 square centimeters, 81 sq cm, 81 cm squared, 81 square cm, 81
- **Figure:** square, AB 9 cm (HELPFUL)
- **Hint:** A square has 4 equal sides. Area = 9 × 9 = 81. The area is 81 cm².

#### `s3-0va0cdo` · L1 · Convert units first

- **Question:** How many square metres are in 1 hectare?
- **Answer:** 10 000 m²
- **Alts:** 10 000m², 10 000 m2, 10 000 square metres, 10 000 square meters, 10 000 sq m, 10 000 m squared, 10 000 square m, 10000 m², 10000m², 10 000, 10000
- **Hint:** A hectare is a square 100 m by 100 m. 100 × 100 = 10 000. So 1 ha = 10 000 m².

#### `s3-1p9xvbp` · L1 · Spot the structure

- **Question:** Which unit is best for the area of a farm: cm², m² or ha?
- **Answer:** ha
- **Alts:** hectares, hectare, in hectares
- **Hint:** A farm covers a lot of land. cm² is for small things and m² is for rooms and gardens. Hectares (ha) are for large areas of land.

#### `s3-15axi9w` · L1 · Count in layers / Visualise

- **Question:** This rectangle is covered by 1 cm squares. What is its area?
- **Answer:** 28 cm²
- **Alts:** 28cm², 28 cm2, 28 square centimetres, 28 square centimeters, 28 sq cm, 28 cm squared, 28 square cm, 28
- **Figure:** squares grid 7 × 4, a shape of 28 squares (REQUIRED)
- **Hint:** There are 4 rows of 7 squares. 4 × 7 = 28 squares. Each square is 1 cm², so the area is 28 cm².

#### `s3-1036hfx` · L1 · Working backwards

- **Question:** A rectangle has an area of 45 cm². Its length is 9 cm. What is its width?
- **Answer:** 5 cm
- **Alts:** 5cm, 5, 5 centimetres, 5 centimeters
- **Hint:** Area = length × width, so width = area ÷ length. 45 ÷ 9 = 5. The width is 5 cm.

#### `s3-1j568xk` · L1 · Convert units first

- **Question:** Write 3 hectares in square metres.
- **Answer:** 30 000 m²
- **Alts:** 30 000m², 30 000 m2, 30 000 square metres, 30 000 square meters, 30 000 sq m, 30 000 m squared, 30 000 square m, 30000 m², 30000m², 30 000, 30000
- **Hint:** 1 ha = 10 000 m². 3 × 10 000 = 30 000. So 3 ha = 30 000 m².

#### `s3-1ec3inu` · L2 · Working backwards

- **Question:** A square has an area of 64 m². How long is each side?
- **Answer:** 8 m
- **Alts:** 8m, 8, 8 metres, 8 meters
- **Hint:** Find the number that multiplies by itself to give 64. 8 × 8 = 64. Each side is 8 m.

#### `s3-0cb3hl3` · L2 · Convert units first

- **Question:** A park is 300 m long and 200 m wide. What is its area in hectares?
- **Answer:** 6 ha
- **Alts:** 6ha, 6 hectares, 6
- **Hint:** Area = 300 × 200 = 60 000 m². 1 ha = 10 000 m². 60 000 ÷ 10 000 = 6. The area is 6 ha.

#### `s3-0zlxvbu` · L2 · Subtract areas

- **Question:** A garden is 12 m long and 5 m wide. A shed 3 m by 2 m stands in the garden. What area of the garden is not covered by the shed?
- **Answer:** 54 m²
- **Alts:** 54m², 54 m2, 54 square metres, 54 square meters, 54 sq m, 54 m squared, 54 square m, 54
- **Hint:** Garden: 12 × 5 = 60 m². Shed: 3 × 2 = 6 m². 60 − 6 = 54 m².

#### `s3-19d5nt2` · L2 · Work step by step

- **Question:** A rectangle has a perimeter of 30 cm. Its length is 10 cm. What is its area?
- **Answer:** 50 cm²
- **Alts:** 50cm², 50 cm2, 50 square centimetres, 50 square centimeters, 50 sq cm, 50 cm squared, 50 square cm, 50
- **Hint:** Length + width = half the perimeter = 15 cm. Width = 15 − 10 = 5 cm. Area = 10 × 5 = 50 cm².

#### `s3-13dx4z5` · L2 · Convert units first

- **Question:** Square tiles have sides of 50 cm. How many tiles are needed to cover a floor 3 m long and 2 m wide?
- **Answer:** 24
- **Alts:** 24 tile, 24 tiles
- **Hint:** 3 m = 300 cm: 300 ÷ 50 = 6 tiles along the length. 2 m = 200 cm: 200 ÷ 50 = 4 tiles along the width. 6 × 4 = 24 tiles.

#### `s3-11qeyuk` · L2 · Subtract areas

- **Question:** What is the area of this L-shaped room?
- **Answer:** 68 m²
- **Alts:** 68m², 68 m2, 68 square metres, 68 square meters, 68 sq m, 68 m squared, 68 square m, 68
- **Figure:** rectilinear (REQUIRED)
- **Hint:** Make it a whole rectangle: 10 × 8 = 80 m². The missing corner is 4 m by 3 m = 12 m². 80 − 12 = 68 m².

#### `s3-0hvmv5k` · L2 · Work step by step

- **Question:** A rectangle has an area of 96 cm² and a width of 8 cm. What is its perimeter?
- **Answer:** 40 cm
- **Alts:** 40cm, 40, 40 centimetres, 40 centimeters
- **Hint:** Length = 96 ÷ 8 = 12 cm. Perimeter = 12 + 8 + 12 + 8 = 40 cm.

#### `s3-1smxy1f` · L2 · Convert units first

- **Question:** A paddock is 1.5 km long and 400 m wide. What is its area in hectares?
- **Answer:** 60 ha
- **Alts:** 60ha, 60 hectares, 60
- **Hint:** 1.5 km = 1 500 m. Area = 1 500 × 400 = 600 000 m². 600 000 ÷ 10 000 = 60 ha.

#### `s3-0g2oxvt` · L3 · Subtract areas

- **Question:** A pool is 10 m long and 6 m wide. A path 2 m wide goes all the way round it. What is the area of the path?
- **Options:** A 36 m² (added the path width only once to each length) · B 60 m² (gave the area of the pool) · C 64 m² (multiplied the perimeter of the pool by 2 m and missed the four corners) · **D 80 m²** (right) · E 140 m² (gave the area of the pool and the path together)
- **Answer:** D
- **Hint:** Pool and path: (10 + 2 + 2) × (6 + 2 + 2) = 14 × 10 = 140 m². Pool: 10 × 6 = 60 m². Path: 140 − 60 = 80 m². So the answer is D: 80 m².

#### `s3-0s0t580` · L3 · Work step by step

- **Question:** A square has the same perimeter as a rectangle 12 cm long and 6 cm wide. What is the area of the square?
- **Options:** A 36 cm² (gave the perimeter) · B 72 cm² (gave the area of the rectangle) · **C 81 cm²** (right) · D 324 cm² (used half the perimeter as the side) · E 1 296 cm² (multiplied the perimeter by itself)
- **Answer:** C
- **Hint:** Perimeter of the rectangle: 12 + 6 + 12 + 6 = 36 cm. Each side of the square: 36 ÷ 4 = 9 cm. Area: 9 × 9 = 81 cm². So the answer is C: 81 cm².

#### `s3-1v1xrg3` · L3 · Convert units first

- **Question:** A square field has sides of 400 m. What is its area in hectares?
- **Options:** A 1.6 ha (divided by 100 000 instead of 10 000) · **B 16 ha** (right) · C 160 ha (divided by 1 000 instead of 10 000) · D 1 600 ha (divided by 100 instead of 10 000) · E 160 000 ha (gave the area in square metres)
- **Answer:** B
- **Hint:** Area: 400 × 400 = 160 000 m². 1 ha = 10 000 m². 160 000 ÷ 10 000 = 16 ha. So the answer is B: 16 ha.

#### `s3-1iox0bh` · L3 · Subtract areas

- **Question:** A wall is 6 m wide and 3 m high. It has a window 2 m by 2 m. One tin of paint covers 4 m². How many tins are needed to paint the wall but not the window?
- **Options:** A 18 (gave the area of the whole wall) · B 14 (gave the area to paint) · C 5 (forgot to take away the window) · **D 4** (right) · E 3 (rounded down: 3 tins cover only 12 m²)
- **Answer:** D
- **Hint:** Wall: 6 × 3 = 18 m². Window: 2 × 2 = 4 m². To paint: 18 − 4 = 14 m². 14 ÷ 4 = 3.5, and 3 tins are not enough, so 4 tins. So the answer is D: 4.

#### `s3-0ej6txm` · L3 · Work step by step

- **Question:** Rectangle A is 8 m long and 6 m wide. Rectangle B has the same area and is 4 m wide. How much longer is rectangle B than rectangle A?
- **Options:** A 2 m (took the widths away: 6 − 4) · **B 4 m** (right) · C 6 m (compared the length of B with the width of A) · D 12 m (gave the length of B) · E 48 m (gave the area)
- **Answer:** B
- **Hint:** Area of A: 8 × 6 = 48 m². Length of B: 48 ÷ 4 = 12 m. 12 − 8 = 4 m. So the answer is B: 4 m.

#### `s3-0l4c7jz` · L3 · List systematically

- **Question:** A rectangle has an area of 24 cm². Its sides are whole numbers of centimetres. What is the largest perimeter it can have?
- **Options:** A 20 cm (gave the smallest perimeter (4 cm by 6 cm)) · B 24 cm (gave the area) · C 25 cm (added 1 and 24 only once) · D 28 cm (used 2 cm by 12 cm) · **E 50 cm** (right)
- **Answer:** E
- **Hint:** List the whole-number sides: 1 × 24, 2 × 12, 3 × 8, 4 × 6. Perimeters: 50, 28, 22, 20. The largest is 50 cm. So the answer is E: 50 cm.

### Unit 18 Area of parallelograms and triangles (MA3-2DS-03, Part B, Year 6)

Summary cards: Area of a parallelogram; Area of a triangle; Split and rearrange; Which height?.

#### `s3-1silw93` · L1 · Use a formula

- **Question:** A parallelogram has a base of 7 cm and a height of 4 cm. What is its area?
- **Answer:** 28 cm²
- **Alts:** 28cm², 28 cm2, 28 square centimetres, 28 square centimeters, 28 sq cm, 28 cm squared, 28 square cm, 28
- **Figure:** para, AB 7 cm, height 4 cm (HELPFUL)
- **Hint:** Area = base × height. 7 × 4 = 28. The area is 28 cm².

#### `s3-07anbwa` · L1 · Use a formula

- **Question:** A triangle has a base of 8 cm and a height of 5 cm. What is its area?
- **Answer:** 20 cm²
- **Alts:** 20cm², 20 cm2, 20 square centimetres, 20 square centimeters, 20 sq cm, 20 cm squared, 20 square cm, 20
- **Figure:** tri, BC 8 cm, height 5 cm (HELPFUL)
- **Hint:** Area = ½ × base × height. 8 × 5 = 40. 40 ÷ 2 = 20 cm².

#### `s3-0dz7rka` · L1 · Use a formula

- **Question:** A parallelogram has a base of 12 m and a height of 3 m. What is its area?
- **Answer:** 36 m²
- **Alts:** 36m², 36 m2, 36 square metres, 36 square meters, 36 sq m, 36 m squared, 36 square m, 36
- **Hint:** Area = base × height. 12 × 3 = 36 m².

#### `s3-1ddxero` · L1 · Use a formula

- **Question:** A triangle has a base of 9 cm and a height of 4 cm. What is its area?
- **Answer:** 18 cm²
- **Alts:** 18cm², 18 cm2, 18 square centimetres, 18 square centimeters, 18 sq cm, 18 cm squared, 18 square cm, 18
- **Hint:** 9 × 4 = 36. Half of 36 is 18. The area is 18 cm².

#### `s3-1nkbgmt` · L1 · Use a formula

- **Question:** The two shorter sides of a right-angled triangle are 6 cm and 7 cm. What is its area?
- **Answer:** 21 cm²
- **Alts:** 21cm², 21 cm2, 21 square centimetres, 21 square centimeters, 21 sq cm, 21 cm squared, 21 square cm, 21
- **Figure:** right-angled triangle, b 7 cm, h 6 cm (HELPFUL)
- **Hint:** The two shorter sides meet at the right angle, so one is the base and one is the height. 7 × 6 = 42. 42 ÷ 2 = 21 cm².

#### `s3-0jlu7vv` · L1 · Use a formula

- **Question:** A parallelogram has a base of 10 cm, a sloping side of 6 cm and a height of 5 cm. What is its area?
- **Answer:** 50 cm²
- **Alts:** 50cm², 50 cm2, 50 square centimetres, 50 square centimeters, 50 sq cm, 50 cm squared, 50 square cm, 50
- **Figure:** para, AB 10 cm, BC 6 cm, height 5 cm (HELPFUL)
- **Hint:** Use the height, not the sloping side. 10 × 5 = 50. The area is 50 cm².

#### `s3-0has70v` · L1 · Split and rearrange

- **Question:** A rectangle has an area of 50 cm². It is cut along a diagonal into two equal triangles. What is the area of each triangle?
- **Answer:** 25 cm²
- **Alts:** 25cm², 25 cm2, 25 square centimetres, 25 square centimeters, 25 sq cm, 25 cm squared, 25 square cm, 25
- **Hint:** The diagonal cuts the rectangle into two equal halves. 50 ÷ 2 = 25 cm².

#### `s3-1nl4j4r` · L1 · Split and rearrange

- **Question:** A triangle has an area of 12 cm². Two of these triangles fit together to make a parallelogram. What is the area of the parallelogram?
- **Answer:** 24 cm²
- **Alts:** 24cm², 24 cm2, 24 square centimetres, 24 square centimeters, 24 sq cm, 24 cm squared, 24 square cm, 24
- **Hint:** The parallelogram is made of 2 triangles. 2 × 12 = 24 cm².

#### `s3-0wjv9x5` · L2 · Working backwards

- **Question:** A triangle has an area of 28 cm² and a base of 8 cm. What is its height?
- **Answer:** 7 cm
- **Alts:** 7cm, 7, 7 centimetres, 7 centimeters
- **Hint:** Area = base × height ÷ 2, so base × height = 2 × 28 = 56. Height = 56 ÷ 8 = 7 cm.

#### `s3-055ptof` · L2 · Working backwards

- **Question:** A parallelogram has an area of 54 m² and a height of 6 m. How long is its base?
- **Answer:** 9 m
- **Alts:** 9m, 9, 9 metres, 9 meters
- **Hint:** Area = base × height. Base = 54 ÷ 6 = 9 m.

#### `s3-1kqdzkn` · L2 · Split and rearrange

- **Question:** The front of a cubby house is a square 6 m wide with a triangle on top. The triangle has a base of 6 m and a height of 4 m. What is the area of the front?
- **Answer:** 48 m²
- **Alts:** 48m², 48 m2, 48 square metres, 48 square meters, 48 sq m, 48 m squared, 48 square m, 48
- **Hint:** Square: 6 × 6 = 36 m². Triangle: 6 × 4 ÷ 2 = 12 m². 36 + 12 = 48 m².

#### `s3-0xqhijf` · L2 · Use a formula

- **Question:** A triangular sail has a base of 3 m and a height of 4.5 m. What is its area?
- **Answer:** 6.75 m²
- **Alts:** 6.75m², 6.75 m2, 6.75 square metres, 6.75 square meters, 6.75 sq m, 6.75 m squared, 6.75 square m, 6.75
- **Hint:** 3 × 4.5 = 13.5. 13.5 ÷ 2 = 6.75. The area is 6.75 m².

#### `s3-05c02dp` · L2 · Work step by step

- **Question:** A garden bed is a parallelogram with a base of 8 m and a height of 2.5 m. One bag of mulch covers 4 m². How many bags are needed?
- **Answer:** 5
- **Alts:** 5 bag, 5 bags
- **Hint:** Area = 8 × 2.5 = 20 m². 20 ÷ 4 = 5 bags.

#### `s3-0tdea2c` · L2 · Subtract areas

- **Question:** A square card has sides of 10 cm. A triangle is cut off one corner. The two sides of the triangle along the card are 4 cm each. What area of card is left?
- **Answer:** 92 cm²
- **Alts:** 92cm², 92 cm2, 92 square centimetres, 92 square centimeters, 92 sq cm, 92 cm squared, 92 square cm, 92
- **Hint:** Card: 10 × 10 = 100 cm². Triangle: 4 × 4 ÷ 2 = 8 cm². 100 − 8 = 92 cm².

#### `s3-037y36w` · L2 · Spot the structure

- **Question:** A triangle has an area of 15 cm². Its base is doubled and its height stays the same. What is its new area?
- **Answer:** 30 cm²
- **Alts:** 30cm², 30 cm2, 30 square centimetres, 30 square centimeters, 30 sq cm, 30 cm squared, 30 square cm, 30
- **Hint:** Area = base × height ÷ 2. Doubling the base doubles the area. 15 × 2 = 30 cm².

#### `s3-17h215s` · L2 · Split and rearrange

- **Question:** A parallelogram and a triangle both have a base of 9 cm and a height of 6 cm. How much larger is the area of the parallelogram?
- **Answer:** 27 cm²
- **Alts:** 27cm², 27 cm2, 27 square centimetres, 27 square centimeters, 27 sq cm, 27 cm squared, 27 square cm, 27
- **Hint:** Parallelogram: 9 × 6 = 54 cm². Triangle: 54 ÷ 2 = 27 cm². 54 − 27 = 27 cm².

#### `s3-1ke46ji` · L3 · Split and rearrange

- **Question:** A shape is a rectangle 10 cm long and 4 cm wide with a right-angled triangle joined to one end. The sides of the triangle that meet at the right angle are 4 cm and 3 cm. What is the area of the shape?
- **Options:** A 6 cm² (gave the triangle only) · B 21 cm² (added the lengths) · C 40 cm² (gave the rectangle only) · **D 46 cm²** (right) · E 52 cm² (forgot to halve the triangle)
- **Answer:** D
- **Hint:** Rectangle: 10 × 4 = 40 cm². Triangle: 4 × 3 ÷ 2 = 6 cm². 40 + 6 = 46 cm². So the answer is D: 46 cm².

#### `s3-1fjuj8n` · L3 · Working backwards

- **Question:** A triangle and a square have the same area. The square has sides of 6 cm. The triangle has a base of 8 cm. What is the height of the triangle?
- **Options:** A 4.5 cm (forgot that a triangle is half of base × height: 36 ÷ 8) · B 6 cm (used the side of the square) · **C 9 cm** (right) · D 28 cm (took the base away from the area) · E 72 cm (doubled the area and stopped)
- **Answer:** C
- **Hint:** Area of the square: 6 × 6 = 36 cm². Triangle: base × height = 2 × 36 = 72. Height = 72 ÷ 8 = 9 cm. So the answer is C: 9 cm.

#### `s3-1wkiqcw` · L3 · Working backwards

- **Question:** A parallelogram has sides of 12 cm and 8 cm. Its height onto the 12 cm side is 6 cm. What is its height onto the 8 cm side?
- **Options:** A 4.5 cm (halved as for a triangle) · B 6 cm (used the same height for both sides) · **C 9 cm** (right) · D 72 cm (gave the area) · E 96 cm (multiplied the two sides)
- **Answer:** C
- **Hint:** Area: 12 × 6 = 72 cm². The same area with the 8 cm side as the base: 72 ÷ 8 = 9 cm. So the answer is C: 9 cm.

#### `s3-07xgfnd` · L3 · Use a formula

- **Question:** A right-angled triangle has sides of 6 cm, 8 cm and 10 cm. What is its area?
- **Options:** **A 24 cm²** (right) · B 30 cm² (used the 6 cm and 10 cm sides) · C 40 cm² (used the 8 cm and 10 cm sides) · D 48 cm² (forgot to halve) · E 240 cm² (multiplied all three sides and halved)
- **Answer:** A
- **Figure:** right-angled triangle, b 8 cm, h 6 cm, c 10 cm (HELPFUL)
- **Hint:** The base and height meet at the right angle: they are the two shorter sides, 6 cm and 8 cm. 6 × 8 = 48. 48 ÷ 2 = 24 cm². So the answer is A: 24 cm².

#### `s3-01axcih` · L3 · Working backwards

- **Question:** A parallelogram has a base of 14 cm and a height of 5 cm. A triangle has the same area and a height of 10 cm. What is the base of the triangle?
- **Options:** A 5 cm (used the height of the parallelogram) · B 7 cm (forgot the triangle is half: 70 ÷ 10) · **C 14 cm** (right) · D 35 cm (halved the area) · E 70 cm (gave the area)
- **Answer:** C
- **Hint:** Area of the parallelogram: 14 × 5 = 70 cm². Triangle: base × 10 ÷ 2 = 70, so base × 10 = 140. Base = 140 ÷ 10 = 14 cm. So the answer is C: 14 cm.

#### `s3-1i7a14n` · L3 · Split and rearrange

- **Question:** A rectangle is 16 cm long and 10 cm high. Point P is anywhere on the top side. A triangle joins P to the two bottom corners. What is the area of the triangle?
- **Options:** A 26 cm² (added the two sides) · B 40 cm² (halved twice) · C 50 cm² (used the 10 cm side as the base: 10 × 10 ÷ 2) · **D 80 cm²** (right) · E 160 cm² (gave the area of the rectangle)
- **Answer:** D
- **Hint:** The base is the bottom side: 16 cm. The height is the height of the rectangle: 10 cm, wherever P is. 16 × 10 ÷ 2 = 80 cm². So the answer is D: 80 cm².

### Unit 19 Prisms, pyramids and nets (MA3-3DS-01, Part A/B, Years 5–6)

Summary cards: Prisms; Pyramids; Nets; Visualise.

#### `s3-0hd4m0g` · L1 · Visualise

- **Question:** How many faces does a square pyramid have?
- **Answer:** 5
- **Alts:** 5 face, 5 faces
- **Hint:** A square base and 4 triangles. 1 + 4 = 5 faces.

#### `s3-1j9tqeq` · L1 · Visualise

- **Question:** How many edges does a cube have?
- **Answer:** 12
- **Alts:** 12 edge, 12 edges
- **Hint:** 4 edges on the top, 4 on the bottom and 4 going up. 4 + 4 + 4 = 12 edges.

#### `s3-1mjru6x` · L1 · Spot the structure

- **Question:** What is the name of a pyramid whose base is a square?
- **Answer:** square pyramid
- **Alts:** a square pyramid, square-based pyramid, square based pyramid, a square-based pyramid, Square pyramid
- **Hint:** A pyramid is named after the shape of its base. A square base: a square pyramid.

#### `s3-0mwcxpv` · L1 · Visualise

- **Question:** How many vertices (corners) does a triangular prism have?
- **Answer:** 6
- **Alts:** 6 vertex, 6 vertices
- **Hint:** 3 corners on each triangle end. 3 + 3 = 6 vertices.

#### `s3-0ulm8pe` · L1 · Visualise

- **Question:** This net is folded up into a solid. How many vertices (corners) does the solid have?
- **Answer:** 8
- **Alts:** 8 vertex, 8 vertices
- **Figure:** cube net, faces , , , , ,  (REQUIRED)
- **Hint:** The 6 squares fold up into a cube. A cube has 4 corners on the top and 4 on the bottom. 4 + 4 = 8 vertices.

#### `s3-0koxzs6` · L1 · Visualise

- **Question:** This net is folded up into a solid. How many edges does the solid have?
- **Answer:** 9
- **Alts:** 9 edge, 9 edges
- **Figure:** net of a triangular prism (REQUIRED)
- **Hint:** The 2 triangles are the ends of a triangular prism. 3 edges on each triangle and 3 edges joining them. 3 + 3 + 3 = 9 edges.

#### `s3-0dn0s43` · L1 · Spot the structure

- **Question:** How many faces does a hexagonal prism have?
- **Answer:** 8
- **Alts:** 8 face, 8 faces
- **Hint:** 2 hexagon ends and one rectangle for each of the 6 sides. 2 + 6 = 8 faces.

#### `s3-0p0n1ea` · L1 · Spot the structure

- **Question:** A pyramid has a base with 6 sides. How many faces does it have?
- **Answer:** 7
- **Alts:** 7 face, 7 faces
- **Hint:** 1 base and 6 triangles, one on each side of the base. 1 + 6 = 7 faces.

#### `s3-1xde74q` · L2 · Spot the structure

- **Question:** A prism has 7 faces. How many edges does it have?
- **Answer:** 15
- **Alts:** 15 edge, 15 edges
- **Hint:** A prism has 2 ends and one rectangle for each side of an end. 7 − 2 = 5, so each end has 5 sides. Edges: 5 + 5 + 5 = 15.

#### `s3-0w85ixy` · L2 · Spot the structure

- **Question:** A pyramid has 10 edges. How many vertices does it have?
- **Answer:** 6
- **Alts:** 6 vertex, 6 vertices
- **Hint:** Half the edges are round the base: 10 ÷ 2 = 5 sides. Vertices: 5 corners of the base + 1 at the top = 6.

#### `s3-1sljnnm` · L2 · Visualise

- **Question:** The net is folded into a cube. Which face is opposite face B?
- **Answer:** D
- **Alts:** face D, Face D, d
- **Figure:** cube net, faces A, B, C, D, E, F (REQUIRED)
- **Hint:** In the row of 4 squares, faces two apart are opposite. B, C, D, E: B is two apart from D. So D is opposite B.

#### `s3-05iwied` · L2 · Spot the structure

- **Question:** A prism has 16 vertices. What shape are its ends?
- **Answer:** octagon
- **Alts:** octagons, an octagon, octagonal, Octagon, octagon (8 sides)
- **Hint:** The vertices are on the two ends. 16 ÷ 2 = 8 vertices on each end. An 8-sided shape is an octagon.

#### `s3-1llwpl1` · L2 · Visualise

- **Question:** A square pyramid and a square prism (a rectangular prism with square ends) have the same base. How many more edges does the prism have?
- **Answer:** 4
- **Alts:** 4 edge, 4 edges
- **Hint:** Square prism: 4 + 4 + 4 = 12 edges. Square pyramid: 4 + 4 = 8 edges. 12 − 8 = 4.

#### `s3-0g22jff` · L2 · Visualise

- **Question:** This net of 6 rectangles is folded up into a solid. How many edges does the solid have?
- **Answer:** 12
- **Alts:** 12 edge, 12 edges
- **Figure:** net of a rectangular prism (REQUIRED)
- **Hint:** The 6 rectangles fold up into a rectangular prism. 4 edges on the top, 4 on the bottom and 4 going up. 4 + 4 + 4 = 12 edges.

#### `s3-0ycu08w` · L2 · Visualise

- **Question:** A cube made of 8 small cubes (2 by 2 by 2) is painted on the outside. How many faces of each small cube are painted?
- **Answer:** 3
- **Alts:** 3 face, 3 faces
- **Hint:** Every small cube is at a corner of the big cube. A corner cube shows 3 faces. So 3 faces are painted.

#### `s3-0iicv78` · L2 · Visualise

- **Question:** Add the number of faces, edges and vertices of a cube. What is the total?
- **Answer:** 26
- **Alts:** (none)
- **Hint:** Faces: 6. Edges: 12. Vertices: 8. 6 + 12 + 8 = 26.

#### `s3-0a4oxye` · L3 · Spot the structure

- **Question:** A prism has 30 edges. How many faces does it have?
- **Options:** A 10 (gave the number of sides of each end) · B 11 (used the pyramid rule: 10 + 1) · **C 12** (right) · D 15 (halved the number of edges) · E 20 (gave the number of vertices)
- **Answer:** C
- **Hint:** A prism has 3 edges for each side of its end. 30 ÷ 3 = 10 sides on each end. Faces: 10 rectangles + 2 ends = 12. So the answer is C: 12.

#### `s3-120sg9b` · L3 · Visualise

- **Question:** A 5 cm cube is painted on the outside and cut into 1 cm cubes. How many small cubes have exactly one painted face?
- **Options:** A 150 (counted every small square on the outside) · **B 54** (right) · C 36 (counted the cubes with two painted faces) · D 27 (counted the cubes with no paint) · E 8 (counted the corner cubes)
- **Answer:** B
- **Hint:** On each face, only the middle cubes have one painted face: the inside 3 by 3 square. 3 × 3 = 9 on each face. 6 faces: 6 × 9 = 54. So the answer is B: 54.

#### `s3-1uprrum` · L3 · Visualise

- **Question:** The net is folded into a cube. Which face does NOT touch face R?
- **Options:** A S (S is next to R in the net, so they share an edge) · B Q (Q is next to R in the net) · C U (U is just below R in the net, so they share an edge) · D P (P is above T, but it folds down onto the top and touches R) · **E T** (right)
- **Answer:** E
- **Figure:** cube net, faces P, Q, R, S, T, U (REQUIRED)
- **Hint:** In the row of 4 squares (Q, R, S, T), faces two apart are opposite. R and T are two apart. So T is opposite R and does not touch it. So the answer is E: T.

#### `s3-0kvwpt9` · L3 · Spot the structure

- **Question:** A pyramid has 9 faces. How many edges does it have?
- **Options:** A 9 (gave the number of vertices) · **B 16** (right) · C 18 (doubled the number of faces) · D 24 (used the prism rule: 3 × 8) · E 27 (used the prism rule with the faces: 3 × 9)
- **Answer:** B
- **Hint:** A pyramid has 1 base and one triangle for each side of the base. 9 − 1 = 8 sides on the base. Edges: 8 round the base + 8 up to the top = 16. So the answer is B: 16.

#### `s3-0chjqrs` · L3 · Visualise

- **Question:** A rectangular prism is 5 cm long, 3 cm wide and 2 cm high. What is the total area of its net?
- **Options:** A 10 cm² (added the three lengths) · B 30 cm² (gave the volume: 5 × 3 × 2) · C 31 cm² (counted each pair of faces once) · **D 62 cm²** (right) · E 124 cm² (counted every face twice)
- **Answer:** D
- **Hint:** Top and bottom: 2 × 5 × 3 = 30 cm². Front and back: 2 × 5 × 2 = 20 cm². Two ends: 2 × 3 × 2 = 12 cm². 30 + 20 + 12 = 62 cm². So the answer is D: 62 cm².

#### `s3-0u9q2vz` · L3 · Visualise

- **Question:** A solid has 7 faces: 1 hexagon and 6 triangles. How many edges does it have?
- **Options:** A 6 (counted only the edges round the hexagon) · B 7 (gave the number of faces) · **C 12** (right) · D 18 (used the prism rule: 3 × 6) · E 24 (counted every side of every face)
- **Answer:** C
- **Hint:** It is a hexagonal pyramid. 6 edges round the hexagon and 6 edges up to the top. 6 + 6 = 12. So the answer is C: 12.

### Unit 20 Volume and capacity (MA3-3DS-02, Part A/B, Years 5–6)

Summary cards: Volume of a rectangular prism; Volume and capacity; Displacement; Capacity units.

#### `s3-12fs0i6` · L1 · Use a formula

- **Question:** A box is 5 cm long, 4 cm wide and 3 cm high. What is its volume?
- **Answer:** 60 cm³
- **Alts:** 60cm³, 60 cm3, 60 cubic centimetres, 60 cubic centimeters, 60 cubic cm, 60
- **Figure:** box, w 5 cm, d 4 cm, h 3 cm (HELPFUL)
- **Hint:** Volume = length × width × height. 5 × 4 = 20. 20 × 3 = 60 cm³.

#### `s3-1ko9ug9` · L1 · Use a formula

- **Question:** A cube has edges of 4 cm. What is its volume?
- **Answer:** 64 cm³
- **Alts:** 64cm³, 64 cm3, 64 cubic centimetres, 64 cubic centimeters, 64 cubic cm, 64
- **Figure:** cube, a 4 cm (HELPFUL)
- **Hint:** 4 × 4 = 16 cubes in each layer. 16 × 4 = 64 cm³.

#### `s3-0nae7sl` · L1 · Convert units first

- **Question:** How many millilitres are in 3 L?
- **Answer:** 3 000 mL
- **Alts:** 3 000mL, 3 000 millilitres, 3 000 milliliters, 3000 mL, 3000mL, 3 000, 3000
- **Hint:** 1 L = 1 000 mL. 3 × 1 000 = 3 000 mL.

#### `s3-187sr1z` · L1 · Convert units first

- **Question:** Write 2 500 mL in litres.
- **Answer:** 2.5 L
- **Alts:** 2.5L, 2.5 litres, 2.5 liters, 2.5
- **Hint:** Divide by 1 000. 2 500 ÷ 1 000 = 2.5 L.

#### `s3-0nn9lnx` · L1 · Convert units first

- **Question:** A container holds 750 cm³ of water. How many millilitres is that?
- **Answer:** 750 mL
- **Alts:** 750mL, 750 millilitres, 750 milliliters, 750
- **Hint:** 1 cm³ holds 1 mL. So 750 cm³ = 750 mL.

#### `s3-11msav4` · L1 · Convert units first

- **Question:** How many litres are in 2 kL?
- **Answer:** 2 000 L
- **Alts:** 2 000L, 2 000 litres, 2 000 liters, 2000 L, 2000L, 2 000, 2000
- **Hint:** 1 kL = 1 000 L. 2 × 1 000 = 2 000 L.

#### `s3-1xlv4f9` · L1 · Count in layers / Visualise

- **Question:** A prism is built from 1 cm cubes in 3 layers. Each layer has 8 cubes. What is its volume?
- **Answer:** 24 cm³
- **Alts:** 24cm³, 24 cm3, 24 cubic centimetres, 24 cubic centimeters, 24 cubic cm, 24
- **Hint:** 3 layers of 8 cubes: 3 × 8 = 24 cubes. Each cube is 1 cm³, so the volume is 24 cm³.

#### `s3-0ky3fxs` · L1 · Read the scale

- **Question:** How much water is in the jug?
- **Answer:** 650 mL
- **Alts:** 650mL, 650 millilitres, 650 milliliters, 650, 0.65 L, 0.65L, 0.65 litres, 0.65 liters, .65 L
- **Figure:** measuring jug to 1 000 mL, numbered every 200 mL, marks every 50 mL, water at 650 mL (REQUIRED)
- **Hint:** The numbers go up in 200 mL. There are 3 small marks between them, so each mark is 50 mL. The water is 1 mark above 600. 600 + 50 = 650 mL.

#### `s3-0eynskz` · L2 · Convert units first

- **Question:** A fish tank is 60 cm long, 30 cm wide and 40 cm high. How many litres does it hold when it is full?
- **Answer:** 72 L
- **Alts:** 72L, 72 litres, 72 liters, 72
- **Figure:** box, w 60 cm, d 30 cm, h 40 cm (HELPFUL)
- **Hint:** Volume: 60 × 30 × 40 = 72 000 cm³. 1 cm³ holds 1 mL, so it holds 72 000 mL. 72 000 ÷ 1 000 = 72 L.

#### `s3-12qs583` · L2 · Working backwards

- **Question:** A box has a volume of 120 cm³. It is 6 cm long and 5 cm wide. How high is it?
- **Answer:** 4 cm
- **Alts:** 4cm, 4, 4 centimetres, 4 centimeters
- **Hint:** Each layer: 6 × 5 = 30 cm³. 120 ÷ 30 = 4. It is 4 cm high.

#### `s3-01baes4` · L2 · Convert units first

- **Question:** A pond holds 3 m³ of water. How many litres is that?
- **Answer:** 3 000 L
- **Alts:** 3 000L, 3 000 litres, 3 000 liters, 3000 L, 3000L, 3 000, 3000
- **Hint:** 1 m³ holds 1 000 L. 3 × 1 000 = 3 000 L.

#### `s3-12s1nw1` · L2 · Displacement

- **Question:** A tank has a base 30 cm by 20 cm. The water is 15 cm deep. A rock is put in and the water rises to 17 cm. What is the volume of the rock?
- **Answer:** 1 200 cm³
- **Alts:** 1 200cm³, 1 200 cm3, 1 200 cubic centimetres, 1 200 cubic centimeters, 1 200 cubic cm, 1200 cm³, 1200cm³, 1 200, 1200
- **Hint:** The water rises 17 − 15 = 2 cm. Volume of the rock = 30 × 20 × 2 = 1 200 cm³.

#### `s3-0mfmp3p` · L2 · Convert units first

- **Question:** Mei pours 350 mL from a full 1.5 L bottle. How much is left in the bottle?
- **Answer:** 1 150 mL
- **Alts:** 1 150mL, 1 150 millilitres, 1 150 milliliters, 1150 mL, 1150mL, 1 150, 1150, 1.15 L, 1.15L, 1.15 litres, 1.15 liters, 1 L 150 mL, 1L 150mL, 1 litre 150 millilitres, 1 liter 150 milliliters
- **Hint:** 1.5 L = 1 500 mL. 1 500 − 350 = 1 150 mL.

#### `s3-0jfo284` · L2 · Convert units first

- **Question:** How many 250 mL cups can be filled from 2 L of juice?
- **Answer:** 8
- **Alts:** 8 cup, 8 cups
- **Hint:** 2 L = 2 000 mL. 2 000 ÷ 250 = 8 cups.

#### `s3-08etn3n` · L2 · Guess and check

- **Question:** A cube has a volume of 125 cm³. How long is each edge?
- **Answer:** 5 cm
- **Alts:** 5cm, 5, 5 centimetres, 5 centimeters
- **Hint:** Try numbers: 4 × 4 × 4 = 64, 5 × 5 × 5 = 125. Each edge is 5 cm.

#### `s3-0pnzeb4` · L2 · Convert units first

- **Question:** A carton is 20 cm long, 10 cm wide and 5 cm high. How many millilitres does it hold?
- **Answer:** 1 000 mL
- **Alts:** 1 000mL, 1 000 millilitres, 1 000 milliliters, 1000 mL, 1000mL, 1 000, 1000
- **Hint:** Volume: 20 × 10 × 5 = 1 000 cm³. 1 cm³ holds 1 mL. So it holds 1 000 mL.

#### `s3-0fnlgrq` · L3 · Count in layers / Visualise

- **Question:** How many 2 cm cubes fit exactly in a box 10 cm long, 6 cm wide and 4 cm high?
- **Options:** A 8 (gave the volume of one small cube) · **B 30** (right) · C 60 (halved only two of the lengths) · D 120 (divided the volume by 2) · E 240 (gave the volume of the box)
- **Answer:** B
- **Hint:** Along the length: 10 ÷ 2 = 5 cubes. Across: 6 ÷ 2 = 3. Up: 4 ÷ 2 = 2. 5 × 3 × 2 = 30. So the answer is B: 30.

#### `s3-1essw38` · L3 · Displacement

- **Question:** A container has a base 25 cm by 20 cm. The water is 12 cm deep. Five equal marbles are dropped in and the water rises to 12.4 cm. What is the volume of one marble?
- **Options:** **A 40 cm³** (right) · B 200 cm³ (gave the volume of all five marbles) · C 500 cm³ (gave the area of the base) · D 1 200 cm³ (used the old depth of the water: 25 × 20 × 12 ÷ 5) · E 1 240 cm³ (used the new depth of the water: 25 × 20 × 12.4 ÷ 5)
- **Answer:** A
- **Hint:** The water rises 12.4 − 12 = 0.4 cm. All five marbles: 25 × 20 × 0.4 = 200 cm³. One marble: 200 ÷ 5 = 40 cm³. So the answer is A: 40 cm³.

#### `s3-0isths9` · L3 · Convert units first

- **Question:** A tank is 2 m long, 1.5 m wide and 1 m high. How many kilolitres does it hold?
- **Options:** A 3 000 kL (gave the answer in litres) · B 30 kL (multiplied by 10) · C 4.5 kL (added the lengths: 2 + 1.5 + 1) · **D 3 kL** (right) · E 0.3 kL (divided by 10)
- **Answer:** D
- **Hint:** Volume: 2 × 1.5 × 1 = 3 m³. 1 m³ holds 1 000 L = 1 kL. So it holds 3 kL. So the answer is D: 3 kL.

#### `s3-1e9d3lz` · L3 · Convert units first

- **Question:** Water bottles hold 1.2 L each. How many bottles can be filled from a tank holding 30 000 cm³ of water?
- **Options:** A 2 500 (divided 30 000 by 12) · B 250 (divided 30 000 by 120) · C 36 (multiplied 30 by 1.2) · D 30 (used 1 L for each bottle) · **E 25** (right)
- **Answer:** E
- **Hint:** 30 000 cm³ = 30 000 mL = 30 L. 30 ÷ 1.2 = 25 bottles. So the answer is E: 25.

#### `s3-047sya3` · L3 · Working backwards

- **Question:** A box has a square base and a volume of 180 cm³. It is 5 cm high. How long is each side of the base?
- **Options:** **A 6 cm** (right) · B 9 cm (divided the area of the base by 4 sides) · C 18 cm (halved the area of the base) · D 36 cm (gave the area of the base) · E 175 cm (took 5 away from 180)
- **Answer:** A
- **Hint:** Area of the base: 180 ÷ 5 = 36 cm². The base is a square: 6 × 6 = 36. Each side is 6 cm. So the answer is A: 6 cm.

#### `s3-0thhg7z` · L3 · Convert units first

- **Question:** A pool holds 45 kL. A hose fills it with 150 L every minute. How many hours does it take to fill the pool?
- **Options:** A 0.3 h (divided 45 by 150) · B 3 h (used 100 minutes in an hour) · **C 5 h** (right) · D 30 h (used 4 500 L for 45 kL) · E 300 h (gave the time in minutes)
- **Answer:** C
- **Hint:** 45 kL = 45 000 L. 45 000 ÷ 150 = 300 minutes. 300 ÷ 60 = 5 hours. So the answer is C: 5 h.

### Unit 21 Mass (MA3-NSM-01, Part A/B, Years 5–6)

Summary cards: Units of mass; Choosing the unit; Comparing masses; Unit rate.

#### `s3-14mcm41` · L1 · Convert units first

- **Question:** Write 4 kg in grams.
- **Answer:** 4 000 g
- **Alts:** 4 000g, 4 000 grams, 4000 g, 4000g, 4 000, 4000
- **Hint:** 1 kg = 1 000 g. 4 × 1 000 = 4 000 g.

#### `s3-0ut3nfy` · L1 · Convert units first

- **Question:** Write 3 500 g in kilograms.
- **Answer:** 3.5 kg
- **Alts:** 3.5kg, 3.5 kilograms, 3.5
- **Hint:** Divide by 1 000. 3 500 ÷ 1 000 = 3.5 kg.

#### `s3-1c58tks` · L1 · Convert units first

- **Question:** Write 2 t in kilograms.
- **Answer:** 2 000 kg
- **Alts:** 2 000kg, 2 000 kilograms, 2000 kg, 2000kg, 2 000, 2000
- **Hint:** 1 t = 1 000 kg. 2 × 1 000 = 2 000 kg.

#### `s3-1oyhowm` · L1 · Spot the structure

- **Question:** Which unit is best for the mass of a truck: g, kg or t?
- **Answer:** t
- **Alts:** tonnes, tonne, in tonnes, tons, ton
- **Hint:** A truck is very heavy: thousands of kilograms. Tonnes (t) are used for very heavy things.

#### `s3-1l7iajo` · L1 · Read the scale

- **Question:** How heavy is the bag of potatoes?
- **Answer:** 1 300 g
- **Alts:** 1 300g, 1 300 grams, 1300 g, 1300g, 1 300, 1300, 1.3 kg, 1.3kg, 1.3 kilograms, 1 kg 300 g, 1kg 300g, 1 kilogram 300 grams
- **Figure:** scale dial to 2 000 g, numbered every 500 g, marks every 100 g, pointer at 1 300 g (REQUIRED)
- **Hint:** The numbers go up in 500 g. There are 4 small marks between them, so each mark is 100 g. The pointer is 3 marks past 1 000. 1 000 + 300 = 1 300 g.

#### `s3-1srg4y9` · L1 · Convert units first

- **Question:** Write 0.6 kg in grams.
- **Answer:** 600 g
- **Alts:** 600g, 600 grams, 600
- **Hint:** 0.6 × 1 000 = 600. So 0.6 kg = 600 g.

#### `s3-036atuj` · L1 · Convert units first

- **Question:** How many grams are in 1 kg 250 g?
- **Answer:** 1 250 g
- **Alts:** 1 250g, 1 250 grams, 1250 g, 1250g, 1 250, 1250
- **Hint:** 1 kg = 1 000 g. 1 000 + 250 = 1 250 g.

#### `s3-1bnv61c` · L1 · Unit rate

- **Question:** A bag of 5 equal apples weighs 1 kg. How many grams does one apple weigh?
- **Answer:** 200 g
- **Alts:** 200g, 200 grams, 200
- **Hint:** 1 kg = 1 000 g. 1 000 ÷ 5 = 200 g.

#### `s3-0ku9o8o` · L2 · Convert units first

- **Question:** A truck weighs 3.2 t when it is empty. It carries 1 800 kg of sand. What is the total mass in tonnes?
- **Answer:** 5 t
- **Alts:** 5t, 5 tonnes, 5
- **Hint:** 1 800 kg = 1.8 t. 3.2 + 1.8 = 5 t.

#### `s3-158upiz` · L2 · Convert units first

- **Question:** How many 250 g packets can be filled from 4 kg of rice?
- **Answer:** 16
- **Alts:** 16 packet, 16 packets
- **Hint:** 4 kg = 4 000 g. 4 000 ÷ 250 = 16 packets.

#### `s3-0da8qbl` · L2 · Unit rate

- **Question:** A box of 6 equal tins weighs 2.4 kg. The empty box weighs 300 g. How much does one tin weigh?
- **Answer:** 350 g
- **Alts:** 350g, 350 grams, 350, 0.35 kg, 0.35kg, 0.35 kilograms, .35 kg
- **Hint:** 2.4 kg = 2 400 g. The tins: 2 400 − 300 = 2 100 g. One tin: 2 100 ÷ 6 = 350 g.

#### `s3-1tlxksc` · L2 · Convert units first

- **Question:** Put 2.05 kg, 2 500 g and 2.3 kg in order from lightest to heaviest. Which mass is in the middle?
- **Answer:** 2.3 kg
- **Alts:** 2.3kg, 2.3 kilograms, 2.3, 2 300 g, 2 300g, 2 300 grams, 2300 g, 2300g, 2 kg 300 g, 2kg 300g, 2 kilograms 300 grams
- **Hint:** In grams: 2 050 g, 2 500 g, 2 300 g. In order: 2 050, 2 300, 2 500. The middle one is 2.3 kg.

#### `s3-1k7y67w` · L2 · Unit rate

- **Question:** Four bags of cement weigh 80 kg. How much do 7 bags weigh?
- **Answer:** 140 kg
- **Alts:** 140kg, 140 kilograms, 140, 140 000 g, 140 000g, 140 000 grams, 140000 g, 140000g, 0.14 t, 0.14t, 0.14 tonnes, .14 t
- **Hint:** One bag: 80 ÷ 4 = 20 kg. 7 bags: 7 × 20 = 140 kg.

#### `s3-1wur4vi` · L2 · Convert units first

- **Question:** A baby weighed 3.4 kg at birth and 5.15 kg two months later. How many grams did the baby gain?
- **Answer:** 1 750 g
- **Alts:** 1 750g, 1 750 grams, 1750 g, 1750g, 1 750, 1750
- **Hint:** 3.4 kg = 3 400 g and 5.15 kg = 5 150 g. 5 150 − 3 400 = 1 750 g.

#### `s3-1u7iqbk` · L2 · Convert units first

- **Question:** A lift can carry 0.9 t. How many people of 75 kg each can it carry?
- **Answer:** 12
- **Alts:** 12 person, 12 people
- **Hint:** 0.9 t = 900 kg. 900 ÷ 75 = 12 people.

#### `s3-16pk308` · L2 · Unit rate

- **Question:** One cake uses 350 g of flour. How many kilograms of flour are needed for 6 cakes?
- **Answer:** 2.1 kg
- **Alts:** 2.1kg, 2.1 kilograms, 2.1
- **Hint:** 6 × 350 = 2 100 g. 2 100 g = 2.1 kg.

#### `s3-0q4n527` · L3 · Convert units first

- **Question:** Which is the heaviest?
- **Options:** A 1 150 kg (compared only the numbers in front of the units) · B 1 t 90 kg (read 1 t 90 kg as 1.9 t) · C 1 199 000 g (chose the number with the most digits) · D 1.19 t (thought 1.19 is bigger than 1.2 because 19 is bigger than 2) · **E 1.2 t** (right)
- **Answer:** E
- **Hint:** Change them all to kilograms: 1.2 t = 1 200 kg, 1 150 kg, 1 t 90 kg = 1 090 kg, 1 199 000 g = 1 199 kg, 1.19 t = 1 190 kg. The largest is 1 200 kg = 1.2 t. So the answer is E: 1.2 t.

#### `s3-16ssgv0` · L3 · Unit rate

- **Question:** A pack of 8 equal books weighs 6 kg. Ana carries 5 of the books in a bag that weighs 0.75 kg. What is the total mass she carries?
- **Options:** A 1.5 kg (thought one book weighs the same as the bag and added two) · B 3.75 kg (forgot the bag) · **C 4.5 kg** (right) · D 6.75 kg (added the bag to all 8 books) · E 30.75 kg (multiplied 6 kg by 5 books)
- **Answer:** C
- **Hint:** One book: 6 ÷ 8 = 0.75 kg. 5 books: 5 × 0.75 = 3.75 kg. With the bag: 3.75 + 0.75 = 4.5 kg. So the answer is C: 4.5 kg.

#### `s3-09mpdix` · L3 · Bar model

- **Question:** A dog weighs 3 times as much as a cat. Together they weigh 16 kg. How much does the dog weigh?
- **Options:** A 4 kg (gave the mass of the cat) · B 8 kg (halved 16) · **C 12 kg** (right) · D 13 kg (took 3 away from 16) · E 48 kg (multiplied 16 by 3)
- **Answer:** C
- **Hint:** Cat: 1 part. Dog: 3 parts. Together: 4 parts. One part: 16 ÷ 4 = 4 kg. Dog: 3 × 4 = 12 kg. So the answer is C: 12 kg.

#### `s3-11eodh1` · L3 · Convert units first

- **Question:** A truck can carry 2.5 t. It is loaded with 18 bags of 120 kg each. How many more 120 kg bags can it carry?
- **Options:** **A 2** (right) · B 3 (rounded 340 ÷ 120 up) · C 20 (gave the number of bags it can carry in all) · D 21 (rounded 2 500 ÷ 120 up and gave the total) · E 340 (gave the kilograms still free)
- **Answer:** A
- **Hint:** 2.5 t = 2 500 kg. Loaded: 18 × 120 = 2 160 kg. Still free: 2 500 − 2 160 = 340 kg. 340 ÷ 120 = 2 bags, with 100 kg left over. So the answer is A: 2.

#### `s3-1sgaedp` · L3 · Unit rate

- **Question:** A 2 kg bag of flour costs $3.60. At the same rate, how much does 750 g cost?
- **Options:** A $0.48 (divided 3.60 by 7.5) · **B $1.35** (right) · C $1.80 (gave the cost of 1 kg) · D $2.70 (used 1.5 kg) · E $5.40 (multiplied $3.60 by 1.5)
- **Answer:** B
- **Hint:** 1 kg costs $3.60 ÷ 2 = $1.80. 750 g = 0.75 kg. 0.75 × $1.80 = $1.35. So the answer is B: $1.35.

#### `s3-0xx2lcr` · L3 · Spot the structure

- **Question:** Which is the best estimate of the mass of a loaf of bread?
- **Options:** A 7 g (about the mass of a few coins) · B 7 kg (about the mass of a bag of potting mix) · C 70 kg (about the mass of an adult) · D 0.7 t (about the mass of a small car) · **E 700 g** (right)
- **Answer:** E
- **Hint:** A loaf of bread is a little lighter than a 1 kg bag of flour. So about 700 g. So the answer is E: 700 g.

### Unit 22 12- and 24-hour time; duration (MA3-NSM-02, Part A/B, Years 5–6)

Summary cards: 24-hour time; Midnight and noon; Duration; Timetables.

#### `s3-1i6pear` · L1 · Spot the structure

- **Question:** Write 5:40 pm in 24-hour time.
- **Answer:** 17:40
- **Alts:** 1740, 17 40, 17:40 hours, 1740 hours
- **Hint:** pm: add 12 to the hour. 5 + 12 = 17. 5:40 pm = 17:40.

#### `s3-1iw11wj` · L1 · Spot the structure

- **Question:** Write 08:25 in 12-hour time.
- **Answer:** 8:25 am
- **Alts:** 8:25am, 8.25 am, 8:25 a.m.
- **Hint:** The hour is less than 12, so it is in the morning. 08:25 = 8:25 am.

#### `s3-03gc3d7` · L1 · Spot the structure

- **Question:** Write 21:15 in 12-hour time.
- **Answer:** 9:15 pm
- **Alts:** 9:15pm, 9.15 pm, 9:15 p.m.
- **Hint:** The hour is more than 12: take away 12. 21 − 12 = 9. 21:15 = 9:15 pm.

#### `s3-10cd117` · L1 · Spot the structure

- **Question:** Write 12:30 am in 24-hour time.
- **Answer:** 00:30
- **Alts:** 0030, 00 30, 00:30 hours, 0030 hours
- **Hint:** 12:30 am is half an hour after midnight. Midnight is 00:00. So 12:30 am = 00:30.

#### `s3-18y6zgz` · L1 · Convert units first

- **Question:** How many minutes are in 2 hours 15 minutes?
- **Answer:** 135 minutes
- **Alts:** 135 min, 135 mins, 135
- **Hint:** 2 hours = 2 × 60 = 120 minutes. 120 + 15 = 135 minutes.

#### `s3-0scl65w` · L1 · Work step by step

- **Question:** A film starts at 14:00 and ends at 15:45. How long is it?
- **Answer:** 1 h 45 min
- **Alts:** 1 h 45 mins, 1 h 45 minutes, 1 hr 45 min, 1 hr 45 mins, 1 hr 45 minutes, 1 hrs 45 min, 1 hrs 45 mins, 1 hrs 45 minutes, 1 hour 45 min, 1 hour 45 mins, 1 hour 45 minutes, 1 hour and 45 minutes, 1h 45min, 1h45min, 1 hour 45, 1 hr 45, 1 h 45, 1h45m, 1h 45m, 1 h 45 m, 1 hour and 45 min, 105 minutes, 105 min, 105 mins, 105
- **Hint:** 14:00 → 15:00: 1 hour. 15:00 → 15:45: 45 minutes. Total: 1 h 45 min.

#### `s3-0dy0y7f` · L1 · Read the scale

- **Question:** The clock shows a time in the evening. Write it in 24-hour time.
- **Answer:** 19:25
- **Alts:** 1925, 19 25, 19:25 hours, 1925 hours
- **Figure:** clock, hands at 7:25 (REQUIRED)
- **Hint:** The short hand is just past 7 and the long hand is on 5: 25 minutes past 7. In the evening: 7:25 pm. 7 + 12 = 19, so 19:25.

#### `s3-0eahssr` · L1 · Spot the structure

- **Question:** Write noon in 24-hour time.
- **Answer:** 12:00
- **Alts:** 1200, 12 00, 12:00 hours, 1200 hours
- **Hint:** Noon is 12 o’clock in the middle of the day. In 24-hour time it is 12:00.

#### `s3-09qfjxm` · L2 · Work step by step

- **Question:** A train leaves at 10:48. The trip takes 1 hour 35 minutes. When does it arrive? Give the time in 24-hour time.
- **Answer:** 12:23
- **Alts:** 1223, 12 23, 12:23 hours, 1223 hours
- **Hint:** 10:48 + 1 hour = 11:48. 11:48 + 12 minutes = 12:00. 35 − 12 = 23 more minutes: 12:23.

#### `s3-0xozbbn` · L2 · Work step by step

- **Question:** A movie starts at 7:50 pm and runs for 2 h 25 min. When does it end? Write the time in 12-hour time.
- **Answer:** 10:15 pm
- **Alts:** 10:15pm, 10.15 pm, 10:15 p.m.
- **Hint:** 7:50 pm + 2 hours = 9:50 pm. 9:50 pm + 10 minutes = 10:00 pm. 25 − 10 = 15 more minutes: 10:15 pm.

#### `s3-0at8s35` · L2 · Work step by step

- **Question:** How long is it from 09:40 to 13:15?
- **Answer:** 3 h 35 min
- **Alts:** 3 h 35 mins, 3 h 35 minutes, 3 hr 35 min, 3 hr 35 mins, 3 hr 35 minutes, 3 hrs 35 min, 3 hrs 35 mins, 3 hrs 35 minutes, 3 hours 35 min, 3 hours 35 mins, 3 hours 35 minutes, 3 hours and 35 minutes, 3h 35min, 3h35min, 3 hours 35, 3 hr 35, 3 h 35, 3h35m, 3h 35m, 3 h 35 m, 3 hours and 35 min, 215 minutes, 215 min, 215 mins, 215
- **Hint:** 09:40 → 10:00: 20 min. 10:00 → 13:00: 3 h. 13:00 → 13:15: 15 min. Total: 3 h 35 min.

#### `s3-0xru33i` · L2 · Read the scale

- **Question:** How long does Bus 1 take to go from Town Hall to School?
- **Answer:** 37 minutes
- **Alts:** 37 min, 37 mins, 37
- **Figure:** bus timetable: table Stop / Bus 1 / Bus 2: Town Hall, 07:45, 08:20; Park, 08:05, 08:40; School, 08:22, 08:57 (REQUIRED)
- **Hint:** Bus 1 leaves Town Hall at 07:45 and reaches School at 08:22. 07:45 → 08:00: 15 min. 08:00 → 08:22: 22 min. 15 + 22 = 37 minutes.

#### `s3-05ebtya` · L2 · Working backwards

- **Question:** Zara must be at School by 08:30. What is the latest time she can catch a bus at Park? Give it in 24-hour time.
- **Answer:** 08:05
- **Alts:** 0805, 08 05, 08:05 hours, 0805 hours
- **Figure:** bus timetable: table Stop / Bus 1 / Bus 2: Town Hall, 07:45, 08:20; Park, 08:05, 08:40; School, 08:22, 08:57 (REQUIRED)
- **Hint:** Bus 1 reaches School at 08:22, before 08:30. Bus 2 reaches it at 08:57, too late. Bus 1 leaves Park at 08:05.

#### `s3-0r69xso` · L2 · Work step by step

- **Question:** A shop is open from 08:30 to 17:15. How long is it open?
- **Answer:** 8 h 45 min
- **Alts:** 8 h 45 mins, 8 h 45 minutes, 8 hr 45 min, 8 hr 45 mins, 8 hr 45 minutes, 8 hrs 45 min, 8 hrs 45 mins, 8 hrs 45 minutes, 8 hours 45 min, 8 hours 45 mins, 8 hours 45 minutes, 8 hours and 45 minutes, 8h 45min, 8h45min, 8 hours 45, 8 hr 45, 8 h 45, 8h45m, 8h 45m, 8 h 45 m, 8 hours and 45 min, 525 minutes, 525 min, 525 mins, 525
- **Hint:** 08:30 → 09:00: 30 min. 09:00 → 17:00: 8 h. 17:00 → 17:15: 15 min. Total: 8 h 45 min.

#### `s3-0qgnyz2` · L2 · Work step by step

- **Question:** Ruby went to sleep at 21:40 and woke up at 06:10. How long did she sleep?
- **Answer:** 8 h 30 min
- **Alts:** 8 h 30 mins, 8 h 30 minutes, 8 hr 30 min, 8 hr 30 mins, 8 hr 30 minutes, 8 hrs 30 min, 8 hrs 30 mins, 8 hrs 30 minutes, 8 hours 30 min, 8 hours 30 mins, 8 hours 30 minutes, 8 hours and 30 minutes, 8h 30min, 8h30min, 8 hours 30, 8 hr 30, 8 h 30, 8h30m, 8h 30m, 8 h 30 m, 8 hours and 30 min, 510 minutes, 510 min, 510 mins, 510
- **Hint:** 21:40 → 22:00: 20 min. 22:00 → 06:00: 8 h. 06:00 → 06:10: 10 min. Total: 8 h 30 min.

#### `s3-1phwrby` · L2 · Work step by step

- **Question:** A flight leaves at 23:20 and lands 2 h 55 min later. What time does it land? Give the time in 24-hour time.
- **Answer:** 02:15
- **Alts:** 0215, 02 15, 02:15 hours, 0215 hours
- **Hint:** 23:20 + 40 min = 00:00 (midnight). 2 h 55 min − 40 min = 2 h 15 min. 00:00 + 2 h 15 min = 02:15.

#### `s3-09ehjv0` · L3 · List systematically

- **Question:** A bus leaves every 25 minutes, starting at 06:40. What is the time of the first bus after 09:00?
- **Options:** **A 09:10** (right) · B 09:05 (added 25 minutes to 08:40) · C 08:45 (gave the last bus before 09:00) · D 09:15 (counted in quarter hours) · E 09:25 (added 25 minutes to 09:00)
- **Answer:** A
- **Hint:** Count on in 25 minutes: 06:40, 07:05, 07:30, 07:55, 08:20, 08:45, 09:10. The first bus after 09:00 is at 09:10. So the answer is A: 09:10.

#### `s3-1ate0rp` · L3 · Work step by step

- **Question:** A school day starts at 08:55 and ends at 15:10. Lunch is 45 minutes and recess is 20 minutes. How much class time is there?
- **Options:** A 6 h 15 min (forgot to take away lunch and recess) · B 5 h 30 min (took away only lunch) · C 6 h 55 min (took the times away like decimals: 15.10 − 8.55) · D 7 h 20 min (added lunch and recess) · **E 5 h 10 min** (right)
- **Answer:** E
- **Hint:** 08:55 → 15:10 is 6 h 15 min = 375 min. Lunch and recess: 45 + 20 = 65 min. 375 − 65 = 310 min = 5 h 10 min. So the answer is E: 5 h 10 min.

#### `s3-0622dra` · L3 · Working backwards

- **Question:** A ferry trip takes 3 h 50 min. The ferry arrives at 01:15. At what time did it leave?
- **Options:** **A 21:25** (right) · B 22:25 (counted back only 2 h 50 min) · C 21:35 (counted back 3 h 40 min) · D 05:05 (added the time instead of counting back) · E 9:25 (gave a 12-hour time without am or pm)
- **Answer:** A
- **Hint:** 01:15 − 1 h 15 min = 00:00 (midnight). 3 h 50 min − 1 h 15 min = 2 h 35 min more. 00:00 − 2 h 35 min = 21:25 the day before. So the answer is A: 21:25.

#### `s3-1o8w287` · L3 · Read the scale

- **Question:** Lily gets to Hill station at 8:35 am and catches the next train. At what time does she reach City station?
- **Options:** A 08:55 (read the times of Train A, which left Hill at 08:12) · B 09:55 (read the times of Train C) · C 09:01 (read the row for Bay) · D 08:42 (gave the time the train leaves Hill) · **E 09:25** (right)
- **Answer:** E
- **Figure:** train timetable: columns A, B, C under the heading Train; table Station / A / B / C: Hill, 08:12, 08:42, 09:12; Bay, 08:31, 09:01, 09:31; City, 08:55, 09:25, 09:55 (REQUIRED)
- **Hint:** 8:35 am = 08:35. Train A left Hill at 08:12, so the next train is Train B at 08:42. Train B reaches City at 09:25. So the answer is E: 09:25.

#### `s3-0jx7jnp` · L3 · Convert units first

- **Question:** Which is the longest time?
- **Options:** A 2.5 hours (read 2.5 hours as 2 h 50 min) · B 155 minutes (chose the largest number of minutes without changing it) · C 9 600 seconds (chose the largest number) · D 2.6 hours (read 2.6 hours as 2 h 60 min) · **E 2 h 45 min** (right)
- **Answer:** E
- **Hint:** Change them all to minutes: 2.5 h = 150 min, 155 min, 2 h 45 min = 165 min, 9 600 s = 160 min, 2.6 h = 156 min. The longest is 2 h 45 min. So the answer is E: 2 h 45 min.

#### `s3-1dphn7i` · L3 · Work step by step

- **Question:** A clock loses 3 minutes every hour. It is set to the right time at 06:00. What time does it show at 18:00 that day?
- **Options:** **A 17:24** (right) · B 18:36 (added the lost minutes) · C 17:57 (took away 3 minutes only once) · D 17:42 (counted only 6 hours) · E 17:30 (rounded 36 minutes to 30 minutes)
- **Answer:** A
- **Hint:** 06:00 to 18:00 is 12 hours. 12 × 3 = 36 minutes lost. 18:00 − 36 min = 17:24. So the answer is A: 17:24.

### Unit 23 Graphs with scales; line graphs and timelines (MA3-DATA-01, MA3-DATA-02, Part A/B, Years 5–6)

Summary cards: Scales; Picture graphs with a key; Line graphs; Timelines.

#### `s3-0k4ca88` · L1 · Read the scale

- **Question:** How many students chose cricket?
- **Answer:** 30
- **Alts:** 30 student, 30 students
- **Figure:** column graph (Number of students by Sport, scale in 10s): Soccer 40, Netball 60, Cricket 30, Swimming 50 (REQUIRED)
- **Hint:** The scale goes up in 10s. The cricket column stops at 30. So 30 students chose cricket.

#### `s3-0lximq0` · L1 · Read the scale

- **Question:** How many books did Class B read?
- **Answer:** 35
- **Alts:** 35 book, 35 books
- **Figure:** picture graph, each circle 10 books: Class A 30, Class B 35, Class C 15 (REQUIRED)
- **Hint:** Each symbol stands for 10 books, and half a symbol for 5. Class B has 3½ symbols: 30 + 5 = 35 books.

#### `s3-17mbmvb` · L1 · Read the scale

- **Question:** How tall was the plant on day 4?
- **Answer:** 8 cm
- **Alts:** 8cm, 8, 8 centimetres, 8 centimeters
- **Figure:** line graph (Height of the plant (cm) by Day, scales in 1s and 2s): (0, 2), (1, 4), (2, 4), (3, 6), (4, 8), (5, 10), (6, 12) (REQUIRED)
- **Hint:** Find day 4 on the bottom scale and go up to the line. Read across: 8 cm.

#### `s3-1snf05o` · L1 · Spot the structure

- **Question:** Which type of graph is best to show how a puppy’s mass changes over 12 months?
- **Answer:** line graph
- **Alts:** a line graph, line, Line graph, line graphs
- **Hint:** The mass changes over time. A line graph shows change over time.

#### `s3-1nsgm65` · L1 · Read the scale

- **Question:** The timeline shows events in Leo’s life. The dot marked ? shows when he went on his first camp. How old was he?
- **Answer:** 11
- **Alts:** 11 year old, 11 years old
- **Figure:** timeline 0 to 12 (Age (years)), marks every 1, numbered every 2: Started school at 5, Learnt to swim at 9, ? at 11 (REQUIRED)
- **Hint:** The marks go up in 1 year, numbered every 2 years. The ? is one mark after 10. So Leo was 11.

#### `s3-0q61ny2` · L1 · Read the scale

- **Question:** The dot plot shows the goals a team scored in each game. In how many games did the team score 2 goals?
- **Answer:** 4
- **Alts:** 4 game, 4 games
- **Figure:** dot plot of Goals scored in a game, 0 to 4: 2 above 0, 3 above 1, 4 above 2, 2 above 3, 1 above 4 (REQUIRED)
- **Hint:** Each dot is one game. Count the dots above 2: 4 dots. So 4 games.

#### `s3-0fkidqt` · L1 · Read the scale

- **Question:** In a picture graph, each symbol stands for 6 cars. How many symbols show 21 cars?
- **Answer:** 3.5
- **Alts:** 3 1/2, 3½, 3 and a half, 3 and 1/2, three and a half, 3.5 symbols, 3 1/2 symbols, 3 and a half symbols
- **Hint:** 21 ÷ 6 = 3 remainder 3. 3 is half of 6, so half a symbol. 3½ symbols.

#### `s3-1usry1f` · L1 · Read the scale

- **Question:** The scale of a column graph goes 0, 50, 100, 150. A column stops halfway between 100 and 150. What value does it show?
- **Answer:** 125
- **Alts:** (none)
- **Hint:** Halfway between 100 and 150 is 125.

#### `s3-1h8sbrh` · L2 · Read the scale

- **Question:** How many more visitors came on Saturday than on Thursday?
- **Answer:** 60
- **Alts:** 60 visitor, 60 visitors
- **Figure:** column graph (Number of visitors by Day, scale in 20s): Thursday 80, Friday 60, Saturday 140, Sunday 100 (REQUIRED)
- **Hint:** The scale goes up in 20s. Saturday: 140. Thursday: 80. 140 − 80 = 60 more visitors.

#### `s3-0hkvmgl` · L2 · Find the rate

- **Question:** The line graph shows the height of a burning candle. How many centimetres does it burn each hour?
- **Answer:** 3 cm
- **Alts:** 3cm, 3, 3 centimetres, 3 centimeters
- **Figure:** line graph (Height of the candle (cm) by Hours burning, scales in 1s and 3s): (0, 24), (1, 21), (2, 18), (3, 15), (4, 12) (REQUIRED)
- **Hint:** At 0 hours it is 24 cm. At 4 hours it is 12 cm. It burns 24 − 12 = 12 cm in 4 hours. 12 ÷ 4 = 3 cm each hour.

#### `s3-1chkpw0` · L2 · Read the scale

- **Question:** How many books did the three classes read altogether?
- **Answer:** 80
- **Alts:** 80 book, 80 books
- **Figure:** picture graph, each circle 10 books: Class A 30, Class B 35, Class C 15 (REQUIRED)
- **Hint:** Each symbol is 10 books. Class A: 30. Class B: 35. Class C: 15. 30 + 35 + 15 = 80 books.

#### `s3-1pcr4fq` · L2 · Read the scale

- **Question:** In how many games did the team score more than 1 goal?
- **Answer:** 7
- **Alts:** 7 game, 7 games
- **Figure:** dot plot of Goals scored in a game, 0 to 4: 2 above 0, 3 above 1, 4 above 2, 2 above 3, 1 above 4 (REQUIRED)
- **Hint:** More than 1 goal: 2, 3 or 4 goals. 4 + 2 + 1 = 7 games.

#### `s3-0t0arvx` · L2 · Read the scale

- **Question:** How many years after Leo started school did he learn to swim?
- **Answer:** 4
- **Alts:** 4 year, 4 years
- **Figure:** timeline 0 to 12 (Age (years)), marks every 1, numbered every 2: Started school at 5, Learnt to swim at 9, ? at 11 (position given) (REQUIRED)
- **Hint:** Started school: 5. Learnt to swim: 9. 9 − 5 = 4 years.

#### `s3-0kxq6go` · L2 · Read the scale

- **Question:** How much did the plant grow from day 1 to day 5?
- **Answer:** 6 cm
- **Alts:** 6cm, 6, 6 centimetres, 6 centimeters
- **Figure:** line graph (Height of the plant (cm) by Day, scales in 1s and 2s): (0, 2), (1, 4), (2, 4), (3, 6), (4, 8), (5, 10), (6, 12) (REQUIRED)
- **Hint:** Day 1: 4 cm. Day 5: 10 cm. 10 − 4 = 6 cm.

#### `s3-0rge69y` · L2 · Read the scale

- **Question:** A column graph has a scale that goes up in 25s. A column stops two grid lines above 100. What value does it show?
- **Answer:** 150
- **Alts:** (none)
- **Hint:** Each grid line is 25 more. 100 + 25 + 25 = 150.

#### `s3-0s5anno` · L2 · Read the scale

- **Question:** How many cars went past in the afternoon?
- **Answer:** 36
- **Alts:** 36 car, 36 cars
- **Figure:** picture graph, each circle 8 cars: Morning 24, Afternoon 36, Evening 12 (REQUIRED)
- **Hint:** Each symbol stands for 8 cars, and half a symbol for 4. Afternoon: 4½ symbols. 4 × 8 + 4 = 36 cars.

#### `s3-1jc0zwc` · L3 · Find the rate

- **Question:** The line graph shows the height of a sunflower. It keeps growing at the same rate. In which week will it be 32 cm tall?
- **Options:** A 4 (gave the number of weeks still to go) · **B 7** (right) · C 8 (divided 32 by 4 and forgot the height at the start) · D 16 (gave how much it still has to grow after week 3) · E 28 (gave how much it grows from the start to 32 cm)
- **Answer:** B
- **Figure:** line graph (Height (cm) by Week, scales in 1s and 2s): (0, 4), (1, 8), (2, 12), (3, 16) (REQUIRED)
- **Hint:** It grows 4 cm each week: 4, 8, 12, 16. After week 3 it still has 32 − 16 = 16 cm to grow. 16 ÷ 4 = 4 more weeks: week 7. So the answer is B: 7.

#### `s3-0g70lr8` · L3 · Read the scale

- **Question:** The picture graph shows votes for a class lunch. How many more votes did pizza get than pasta?
- **Options:** A 2.5 (gave the difference in symbols) · B 12 (counted pizza as 5 symbols, not 5½) · **C 15** (right) · D 33 (gave the votes for pizza) · E 51 (added the votes)
- **Answer:** C
- **Figure:** picture graph, each circle 6 votes: Pizza 33, Pasta 18, Tacos 24 (REQUIRED)
- **Hint:** Each symbol stands for 6 votes. Pizza: 5½ symbols = 33. Pasta: 3 symbols = 18. 33 − 18 = 15. So the answer is C: 15.

#### `s3-1sx8e9d` · L3 · Read the scale

- **Question:** What fraction of all the tickets were sold on Saturday?
- **Options:** A 1/4 (used one day out of four) · B 3/10 (used 1 000 as the total) · **C 1/3** (right) · D 1/2 (compared Saturday with Friday and Sunday only) · E 2/3 (gave the fraction for the other days)
- **Answer:** C
- **Figure:** column graph (Tickets sold by Day, scale in 50s): Thursday 150, Friday 250, Saturday 300, Sunday 200 (REQUIRED)
- **Hint:** Total: 150 + 250 + 300 + 200 = 900 tickets. Saturday: 300. 300/900 = 1/3. So the answer is C: 1/3.

#### `s3-0sbu8cv` · L3 · Read the scale

- **Question:** Ivy is 3 years older than Leo. How old was Ivy when Leo started school?
- **Options:** A 2 (took 3 away) · B 5 (gave Leo’s age) · **C 8** (right) · D 12 (used the age when Leo learnt to swim) · E 15 (multiplied 5 by 3)
- **Answer:** C
- **Figure:** timeline 0 to 12 (Age (years)), marks every 1, numbered every 2: Started school at 5, Learnt to swim at 9, ? at 11 (position given) (REQUIRED)
- **Hint:** Leo started school at 5. Ivy is 3 years older: 5 + 3 = 8. So the answer is C: 8.

#### `s3-1wxmkx9` · L3 · Spot the structure

- **Question:** Which of these is best shown with a line graph?
- **Options:** A The favourite sport of each student in a class (a column graph shows how many chose each sport) · B The number of pets each student has (a dot plot shows numbers like this) · C The years when five things happened in history (a timeline shows when things happened) · **D The temperature every hour on one day** (right) · E The colours of the cars in a car park (a column graph or picture graph shows how many of each colour)
- **Answer:** D
- **Hint:** A line graph shows how something changes over time. The temperature changes from hour to hour. So the answer is D: The temperature every hour on one day.

#### `s3-1uls8sn` · L3 · Read the scale

- **Question:** Lena draws a column graph with a scale that goes up in 5s. Her largest value is 87. What is the smallest top number on the scale that fits every column?
- **Options:** A 85 (rounded down: 87 would not fit) · B 87 (used the largest value, which is not a multiple of 5) · **C 90** (right) · D 95 (added 5 more than needed) · E 100 (rounded to the nearest hundred)
- **Answer:** C
- **Hint:** The scale goes 0, 5, 10, … 80, 85, 90. 85 is less than 87, so the top must be 90. So the answer is C: 90.

### Unit 24 Chance experiments; probability from 0 to 1 (MA3-CHAN-01, Part A/B, Years 5–6)

Summary cards: Probability from 0 to 1; Equally likely outcomes; Expected results; Observed and expected; The chance that something does not happen.

#### `s3-1arn0s4` · L1 · Use the fraction

- **Question:** A bag has 5 red and 3 green counters. One counter is taken without looking. What is the probability that it is green?
- **Answer:** 3/8
- **Alts:** 0.375, .375, 37.5%, 37.5 percent, 37.5 per cent, 3 in 8, three eighths, three-eighths
- **Hint:** There are 5 + 3 = 8 counters. 3 of them are green. P(green) = 3/8.

#### `s3-1o7s21i` · L1 · Use the fraction

- **Question:** A fair die is rolled. What is the probability of rolling a 4?
- **Answer:** 1/6
- **Alts:** 1 in 6, one sixth, one-sixth, a sixth
- **Hint:** A die has 6 equally likely numbers. One of them is 4. P(4) = 1/6.

#### `s3-0d21i36` · L1 · Spot the structure

- **Question:** A normal die is rolled. Is it impossible, unlikely, an even chance, likely or certain that it shows a number greater than 6?
- **Answer:** impossible
- **Alts:** it is impossible, it's impossible, Impossible
- **Hint:** A die shows 1, 2, 3, 4, 5 or 6. None of them is greater than 6. So it is impossible.

#### `s3-0wvudu8` · L1 · Use the fraction

- **Question:** A spinner has 4 equal parts. One part is blue. What is the probability of spinning blue?
- **Answer:** 1/4
- **Alts:** 0.25, .25, 25%, 25 percent, 25 per cent, 1 in 4, one quarter, one-quarter, a quarter
- **Figure:** fraction circle, 4 equal parts, 1 shaded (HELPFUL)
- **Hint:** 1 part out of 4 equal parts is blue. P(blue) = 1/4.

#### `s3-158zt6l` · L1 · Spot the structure

- **Question:** Write the probability 0.75 as a fraction.
- **Answer:** 3/4
- **Alts:** three quarters, three-quarters
- **Hint:** 0.75 = 75 hundredths = 75/100. 75/100 = 3/4.

#### `s3-1ara80n` · L1 · Spot the structure

- **Question:** Write the probability 2/5 as a percentage.
- **Answer:** 40%
- **Alts:** 40 percent, 40 per cent, 40
- **Hint:** 2/5 = 4/10 = 40/100. So 2/5 = 40%.

#### `s3-1k60b7e` · L1 · Spot the structure

- **Question:** A bag has 1 red and 9 blue counters. One is taken without looking. Is it impossible, unlikely, an even chance, likely or certain that it is red?
- **Answer:** unlikely
- **Alts:** it is unlikely, it's unlikely, Unlikely, not likely
- **Hint:** Only 1 of the 10 counters is red. It can happen, but it is much less than an even chance. So it is unlikely.

#### `s3-0rbbtpe` · L1 · Spot the structure

- **Question:** Which word describes a probability of ½: impossible, unlikely, even chance, likely or certain?
- **Answer:** even chance
- **Alts:** even, evens, 50/50, fifty-fifty, fifty fifty, 50-50, equally likely, an even chance, Even chance
- **Hint:** ½ is halfway between 0 (impossible) and 1 (certain). So it is an even chance.

#### `s3-0hhxj1m` · L2 · Use the fraction

- **Question:** A box has 12 tickets numbered 1 to 12. One ticket is picked without looking. What is the probability that it is an even number?
- **Answer:** 1/2
- **Alts:** 0.5, .5, 50%, 50 percent, 50 per cent, 1 in 2, one half, one-half, a half, 6/12
- **Hint:** The even numbers are 2, 4, 6, 8, 10 and 12: 6 of them. P(even) = 6/12 = 1/2.

#### `s3-1krg9m4` · L2 · Expected = probability × trials

- **Question:** A coin is tossed 70 times. How many heads would you expect?
- **Answer:** 35
- **Alts:** 35 head, 35 heads
- **Hint:** P(head) = 1/2. Expected heads: 1/2 × 70 = 35.

#### `s3-185ra5d` · L2 · Expected = probability × trials

- **Question:** A fair die is rolled 120 times. How many times would you expect a number less than 3?
- **Answer:** 40
- **Alts:** 40 time, 40 times
- **Hint:** Numbers less than 3: 1 and 2, so P = 2/6 = 1/3. 1/3 × 120 = 40 times.

#### `s3-1ucg90a` · L2 · Use the complement

- **Question:** A spinner has 10 equal parts: 3 red, 4 blue and 3 green. What is the probability of NOT spinning blue?
- **Answer:** 3/5
- **Alts:** 0.6, .6, 60%, 60 percent, 60 per cent, 3 in 5, three fifths, three-fifths, 6/10
- **Hint:** Parts that are not blue: 3 red + 3 green = 6. P(not blue) = 6/10 = 3/5.

#### `s3-0t07zbf` · L2 · Expected = probability × trials

- **Question:** Kai rolled a fair die 60 times and got 13 sixes. How many more sixes is that than expected?
- **Answer:** 3
- **Alts:** 3 six, 3 sixes
- **Hint:** Expected sixes: 1/6 × 60 = 10. Observed: 13. 13 − 10 = 3 more.

#### `s3-0cmu2qf` · L2 · Use the complement

- **Question:** A bag has only red and blue marbles. The probability of taking a red marble is 0.3. What is the probability of taking a blue marble?
- **Answer:** 0.7
- **Alts:** 7/10, .7, 70%, 70 percent, 70 per cent, 7 in 10, seven tenths, seven-tenths
- **Hint:** The two probabilities add to 1. 1 − 0.3 = 0.7.

#### `s3-0i51mc8` · L2 · Use the fraction

- **Question:** A bag holds 20 counters. The probability of taking a yellow counter is 1/4. How many yellow counters are in the bag?
- **Answer:** 5
- **Alts:** 5 counter, 5 counters
- **Hint:** 1/4 of 20 = 20 ÷ 4 = 5 yellow counters.

#### `s3-0ckkx0b` · L2 · Use the fraction

- **Question:** A spinner landed on red 18 times in 50 spins. What fraction of the spins landed on red? Write it in simplest form.
- **Answer:** 9/25
- **Alts:** 0.36, .36, 36%, 36 percent, 36 per cent, 9 in 25
- **Hint:** Red: 18 out of 50 spins = 18/50. Divide the top and bottom by 2: 9/25.

#### `s3-1ob2238` · L3 · Expected = probability × trials

- **Question:** A spinner has 8 equal parts: 3 red, 4 blue and 1 yellow. It is spun 200 times. How many times would you expect it NOT to land on blue?
- **Options:** A 4 (gave the number of parts that are not blue) · B 25 (used the yellow part only) · C 75 (used the red parts only) · **D 100** (right) · E 150 (used 3/4 for "not blue")
- **Answer:** D
- **Hint:** Not blue: 3 red + 1 yellow = 4 of the 8 parts. P(not blue) = 4/8 = 1/2. 1/2 × 200 = 100. So the answer is D: 100.

#### `s3-0aqpb4y` · L3 · Expected = probability × trials

- **Question:** Mia rolls a fair die 90 times and gets 12 fives. How many fewer fives is that than expected?
- **Options:** A 78 (took 12 away from 90) · B 15 (gave the expected number) · C 12 (gave the number she got) · D 6 (used 1/5 for a five: 18 − 12) · **E 3** (right)
- **Answer:** E
- **Hint:** Expected fives: 1/6 × 90 = 15. She got 12. 15 − 12 = 3 fewer. So the answer is E: 3.

#### `s3-1fn36j1` · L3 · Bar model

- **Question:** A bag has 4 red, 6 blue and some green marbles. The probability of taking a green marble is 1/3. How many green marbles are there?
- **Options:** **A 5** (right) · B 10 (gave the red and blue marbles) · C 15 (gave the total number of marbles) · D 20 (doubled 10) · E 30 (multiplied 10 by 3)
- **Answer:** A
- **Hint:** Red and blue: 4 + 6 = 10 marbles, which is 2/3 of the bag. 1/3 of the bag is 10 ÷ 2 = 5. So there are 5 green marbles. So the answer is A: 5.

#### `s3-10lnrnp` · L3 · Use the fraction

- **Question:** Which event is the most likely?
- **Options:** A Rolling a 5 or a 6 on a fair die (compared the numbers 5 and 6 with the others) · **B Taking a blue marble from a bag of 2 blue and 3 white** (right) · C Spinning red when 3 of 8 equal parts are red (thought 3 red parts is more than 2 blue marbles) · D A 35% chance of rain (chose the largest number) · E Picking a multiple of 4 from the numbers 1 to 10 (counted 4 and 8 and forgot to divide by 10)
- **Answer:** B
- **Hint:** Write each as a decimal: 1/3 ≈ 0.33, 3/8 = 0.375, 2/5 = 0.4, 35% = 0.35, 2/10 = 0.2. The largest is 0.4: the blue marble. So the answer is B: Taking a blue marble from a bag of 2 blue and 3 white.

#### `s3-0gscjs7` · L3 · Use the complement

- **Question:** The probability of rain tomorrow is 0.35. What is the probability that it does not rain, as a percentage?
- **Options:** A 0.65% (wrote the decimal 0.65 with a % sign) · B 6.5% (moved the decimal point only one place) · C 35% (gave the chance of rain) · **D 65%** (right) · E 135% (added 1 instead of taking away from 1)
- **Answer:** D
- **Hint:** P(no rain) = 1 − 0.35 = 0.65. 0.65 = 65%. So the answer is D: 65%.

#### `s3-1s5ts1s` · L3 · Working backwards

- **Question:** Lucas wants a bag where the probability of taking a red counter is 1/4. He has 5 red counters. How many counters that are not red must he put in the bag?
- **Options:** A 4 (used the 4 from 1/4) · B 10 (thought 1/4 means 1 red for every 2 others) · **C 15** (right) · D 20 (gave the total number of counters) · E 25 (multiplied 5 by 5)
- **Answer:** C
- **Hint:** Red is 1/4 of the bag, so the bag has 4 × 5 = 20 counters. Not red: 20 − 5 = 15. So the answer is C: 15.

