# Stage 4 questions — review list (Phase 1a: Year 7 units)

The s4 course ("Years 7–8 Review") is written only in `tests/sympy_s4_bank.py`. Its `--write` option writes
`content/s4.js`, the s4 `version` in `COURSES` (`index.html`) and the generated part of this file (below the marker).
Every answer and every alternative form is made from a value that sympy computes from the question's own numbers; none
is typed by hand. The inventory below was taken from `index.html` on `main` (`cb1af0b`) before Phase 1a, and it decides
which answer forms and figures the s4 questions may use (docs/courses-design.md 2.12).

## Inventory: answer forms that `isCorrect` accepts today

`isCorrect(reply, q)` compares the reply with the answer `a` and each alt after `normalise` (lower case, spaces
removed, − → -, superscripts → ^, × → *, a unit after a lone number removed, `$`, `%` and `°` removed, `x=` dropped
when every label is the same single letter, terms of a sum put in order). Then a single number is compared by value,
`x = … or …` answers as a set, and questions marked `unordered` as a set of numbers.

| Form | How it is marked | Year 9 example (ID: question → answer; alts) |
|---|---|---|
| Integers | by value; `x=` dropped | `1-14s8gvb`: Evaluate 3x + 2 when x = 5. → 17 |
| Decimals | by value ("7.50" = "7.5"); a tolerance only when the question asks for rounding | `5-1flj1pc`: Solve 3(2x − 5) = 2(x + 7) + 1. → 7.5; x=7.5, 15/2 |
| Fractions | by value: any equal fraction or decimal ("6/8" = "3/4"; for a non-terminating fraction a decimal rounded to at least 2 places, "0.33" for 1/3) | `8-1z0pzjj`: Write 2⁻³ as a fraction. → 1/8 |
| Mixed numbers | **not supported**: spaces are removed, so "2 1/2" is read as 21/2 (and is wrong for 5/2) | none in Year 9 |
| Money | `$` and thousands commas removed; by value ("$12.5" = "12.50") | `3-0a85bp5`: Find 25% of $360. → 90; $90 |
| Percentages | `%` removed; by value | `3-0xrm2ze`: A price increases from $50 to $65. What is the percentage increase? → 30; 30% |
| Units | a unit after a lone number is removed: km/h, m/s, km, cm, mm, mL, kg, min, h/hours, days, years, units, m, g, L, s, also ² and ³. **Not** removed: ha, °C (they match only through an alt written with them) | `2-1v7oie9`: Find the hypotenuse of a right triangle with legs 6 cm and 8 cm. → 10; 10 cm |
| Degrees | `°` removed | `7-1cp8zy3`: … call them x° and (x + 38)°. Find the smaller angle. → 71; 71° |
| π forms | as text: "200pi" = "200π" | `16-1i6e1h4`: Volume of a cylinder radius 5, height 8 cm (in terms of π). → 200π |
| Surds | as text: "sqrt(5)" = "√5" | `2-0bvcykf`: Simplify √50. → 5√2 |
| Expressions | as text, with the terms of a sum (and the factors of a product of brackets) in any order; "3x+12" is not "3(x+4)" | `1-10bwku3`: Expand 4(x + 3). → 4x+12 |
| Equations | as text, `y=` kept: "y=1+2x" = "y=2x+1" | `11-0mp6ob7`: Find the equation of the line through (1,3) and (3,7). → y=2x+1 |
| x = … or … | as a set of solutions; ± expands to both signs ("-7,7" = "x=±7"); one of two solutions is wrong | `4-1oredxt`: For what integer values of k does x² + kx + 9 factorise over integers? → k = ±6 or ±10 |
| Coordinates | as text: "(5,7)" or an alt "5,7" | `11-0gbeiy6`: Find the midpoint of (2,4) and (8,10). → (5,7); 5,7 |
| Ratios | as text, only through an alt ("5:3"); "10:6" is not accepted | `9-1j4wsjs`: … Scale factor (small to large)? → 5/3; 5:3, 1.67 |
| Lists | as text, in order ("110,70,110"); any order only when the question is marked `unordered` | `7-0w6f6d9`: A parallelogram has one angle of 70°. What are the other three angles? → 110°, 70°, 110° |
| Words | exact match only, no synonyms ("qualitative" is not "categorical") | `7-1wgg6y2`: Which congruence test …? → SAS |
| Proof | "proved": self-marked against a model proof (✅ I got it / Not yet) | `1-13bkty1`: Show that (a + b)² − (a − b)² = 4ab. → proved |

**What the s4 questions use:** integers, decimals, fractions (improper, never mixed), money, percentages, units (with
an alt for ha and °C), degrees, expressions (expanded or factorised, as the question asks), x = ±…, ordered lists, and
prime factors or a single power in index form ("2³×3²", "3⁵"; alts with ^). No word answers, no ratios, no coordinates,
no π, no surds and no proofs in the Year 7 units.

## Inventory: figure types `renderFig` draws today

| `t` | Variants | Notes |
|---|---|---|
| `rtri` | right triangle | legs, hypotenuse, angles (Ch 2, Ch 13) |
| `quad` | `rect`, `square`, `para`, `rhombus`, `trap` | sides, diagonals, angles, a dashed height; parallel arrows, ticks, right-angle marks. A trapezium's slanted sides cannot be set (only its parallel sides and height). No kite. |
| `tri` | any triangle, isosceles | three sides, or a base and a dashed height; midpoints |
| `tripair` | two triangles, or two sharing a side | congruence and similarity |
| `nested` | a line parallel to one side; `rt` two right triangles sharing a corner | similarity |
| `angles` | two angles on a straight line | only this: no angles at a point, no crossing lines, no parallel lines with a transversal |
| `grid` | numbered grid, sketch (`style: "sketch"`), "Use the graph" (`read: true`) | points, segments, lines, polygons, parabolas |
| `solid` | `cube`, `box`, `triprism`, `cyl`, `cone`, `sphere`, `hemicyl`, `pair` | Ch 16 and Ch 2 |
| `comp` | `semi`, `hole` (circle), `hex`, `split` (card only, no side labels) | composite 2D shapes |
| `stemleaf` | stem-and-leaf plot (an HTML table with a key) | |
| `freqtable` | frequency table (an HTML table) | |

**What the s4 questions use:** `quad` (rect, square, para, rhombus, trap), `tri`, `angles`, `stemleaf` and `freqtable`,
following every Year 9 diagram rule: labels copied from the question, the answer never on the figure, alt text, `need`
R (the tables, which hold the data) or H (every SVG figure: the question reads fully without it), drawn to scale. Shapes
the engine cannot draw (kite, L-shapes with labelled sides, parallel lines, dot plots, column and sector graphs) are
written so they can be solved from the words or a table, and are listed under "Deferred to Phase 2" below.

<!-- generated by tests/sympy_s4_bank.py --write: everything below this line -->

## Questions

220 questions in 10 units (8 L1, 8 L2, 6 L3 each). Every answer and alt below was computed with sympy from the
question's numbers and parsed back to the same value; "must be rejected" forms are checked against the app's marking.

### Unit 1 Integers (MA4-INT-C-01, Year 7)

Summary cards: Comparing and ordering integers; Adding and subtracting integers; Multiplying and dividing integers; Order of operations.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-0yk9fa3` | Which is greater: −7 or −3? | −3 |  | −3 is to the right of −7 on a number line, so −3 is greater. |  |  |
| L1 | `s4-003wts3` | Write these integers in ascending order, separated by commas: 4, −6, 0, −2, 9. | −6, −2, 0, 4, 9 |  | Smallest first: −6, −2, 0, 4, 9 |  |  |
| L1 | `s4-0ohjdoc` | Work out −8 + 13. | 5 |  | Start at −8 and move 13 to the right: 5 |  |  |
| L1 | `s4-08cemot` | Work out −5 − 9. | −14 |  | Start at −5 and move 9 to the left: −14 |  |  |
| L1 | `s4-0xcr1p2` | Work out 6 − (−11). | 17 |  | Subtracting −11 is adding 11: 6 + 11 = 17 |  |  |
| L1 | `s4-05izmf1` | Work out −7 × 6. | −42 |  | Different signs give a negative: 7 × 6 = 42, so −42 |  |  |
| L1 | `s4-1sp42le` | Work out −56 ÷ (−8). | 7 |  | Same signs give a positive: 56 ÷ 8 = 7 |  |  |
| L1 | `s4-1r4958o` | The temperature at dawn was −4 °C. By noon it had risen by 11 degrees. What was the temperature at noon, in °C? | 7 | 7 °C | −4 + 11 = 7 |  |  |
| L2 | `s4-0p6bp9w` | A diver is at −18 m (18 m below the surface). The diver rises 7 m, then goes down 12 m. What is the new position, in metres? | −23 |  | −18 + 7 = −11; −11 − 12 = −23 | Number line |  |
| L2 | `s4-0j3jh5w` | Work out −3 × (−4) − 5 × 2. | 2 |  | (−3) × (−4) = 12 and 5 × 2 = 10; 12 − 10 = 2 | Work step by step |  |
| L2 | `s4-009o28r` | The highest temperature recorded in a town one year was 14 °C and the lowest was −9 °C. What is the difference between them, in degrees Celsius? | 23 | 23 °C | 14 − (−9) = 14 + 9 = 23 | Number line |  |
| L2 | `s4-0qwsjj7` | The product of two integers is −24 and their sum is 5. What is the smaller integer? | −3 |  | Try factor pairs of 24 with one negative: 8 × (−3) = −24 and 8 + (−3) = 5. The smaller is −3. | Guess and check |  |
| L2 | `s4-0m665b3` | What number must be added to −15 to give 6? | 21 |  | −15 + n = 6, so n = 6 + 15 = 21 | Write an equation |  |
| L2 | `s4-07ef7sc` | Work out (−2)³ + (−3)². | 1 |  | (−2)³ = −8 and (−3)² = 9; −8 + 9 = 1 | Work step by step |  |
| L2 | `s4-0d33jy5` | An account is overdrawn: its balance is −$45. After one deposit the balance is $120. How much was deposited? | 165 | $165 | From −45 up to 120: 45 + 120 = 165 dollars | Number line |  |
| L2 | `s4-14mvt85` | The temperature fell by 3 degrees every hour for 6 hours and finished at −10 °C. What was the starting temperature, in °C? | 8 | 8 °C | It fell 3 × 6 = 18 degrees in all, so it started at −10 + 18 = 8 | Working backwards |  |
| L3 | `s4-1ogeb8s` | Three consecutive integers add to −36. What is the smallest of them? | −13 |  | n + (n + 1) + (n + 2) = −36, so 3n + 3 = −36, 3n = −39, n = −13 | Write an equation |  |
| L3 | `s4-1lhyodo` | A lift starts at floor 3. It goes down 7 floors, then up 4 floors, then down 9 floors. Floors below the ground floor (0) are negative. Which floor does it finish on? | −9 |  | 3 − 7 + 4 − 9 = −9 | Number line |  |
| L3 | `s4-0ykn76o` | Work out (−2) × (−3) × (−4) × (−5) ÷ (−6). | −20 |  | Four negatives multiply to a positive: 2 × 3 × 4 × 5 = 120. Dividing by a negative gives a negative: 120 ÷ (−6) = −20 | Spot the structure |  |
| L3 | `s4-1giiv5p` | A quiz gives +4 for a correct answer, −2 for a wrong answer and 0 for a blank. A student answered 20 questions, left 3 of them blank and scored 38. How many answers were wrong? | 5 |  | 17 answers were right or wrong. Try 12 right and 5 wrong: 4 × 12 − 2 × 5 = 38. | Guess and check |  |
| L3 | `s4-0tj5jqn` | Work out −1 + 2 − 3 + 4 − 5 + 6 − … − 99 + 100. | 50 |  | Pair the terms: (−1 + 2) + (−3 + 4) + … + (−99 + 100) is 50 pairs of 1, so the total is 50 | Spot the structure |  |
| L3 | `s4-1cxclhd` | A snail starts at the bottom of a well, at −20 m (20 m below the top). Each day it climbs 5 m and each night it slides back 3 m. On which day does it first reach the top (0 m)? | 9 |  | After each night it is 2 m higher: day 8 ends at −20 + 7 × 2 + 5 = −1 m; on day 9 it starts at −4 m and climbs 5 m to the top. | List systematically |  |

### Unit 2 Fractions and decimals (MA4-FRC-C-01, Year 7)

Summary cards: Adding and subtracting fractions; Multiplying and dividing fractions; Calculating with decimals; Terminating and recurring decimals.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-0a9vmuk` | Work out 2/5 + 1/3. Give your answer as a fraction. | 11/15 |  | 6/15 + 5/15 = 11/15 |  |  |
| L1 | `s4-1qzd19i` | Work out 5/6 − 1/4. Give your answer as a fraction. | 7/12 |  | 10/12 − 3/12 = 7/12 |  |  |
| L1 | `s4-16l5gwg` | Work out 3/4 × 8/9. Give your answer in simplest form. | 2/3 |  | 24/36 = 2/3 |  |  |
| L1 | `s4-14brblm` | Work out 2/3 ÷ 4/9. Give your answer as an improper fraction or a decimal. | 3/2 | 1.5 | 2/3 × 9/4 = 18/12 = 3/2 |  |  |
| L1 | `s4-0obh649` | Work out 3.27 + 14.8. | 18.07 | 1807/100 | Line up the points: 3.27 + 14.80 = 18.07 |  |  |
| L1 | `s4-0q581e2` | Work out 0.3 × 0.9. | 0.27 | 27/100 | 3 × 9 = 27 with two decimal places: 0.27 |  |  |
| L1 | `s4-12k6be1` | Write 7/20 as a decimal. | 0.35 | 7/20 | 7/20 = 35/100 = 0.35 |  |  |
| L1 | `s4-1hzfahp` | Write 0.45 as a fraction in simplest form. | 9/20 | 0.45 | 0.45 = 45/100 = 9/20 |  |  |
| L2 | `s4-0784t2c` | A recipe needs 3/4 of a cup of milk. How much milk is needed for 2/3 of the recipe? Give your answer as a fraction of a cup. | 1/2 | 0.5 | 2/3 of 3/4 = 2/3 × 3/4 = 6/12 = 1/2 | Bar model |  |
| L2 | `s4-0fyal4l` | Work out 1.2 ÷ 0.04. | 30 |  | Multiply both by 100: 120 ÷ 4 = 30 | Spot the structure |  |
| L2 | `s4-1pl79ha` | Write 0.636363… (the digits 63 repeat forever) as a fraction in simplest form. | 7/11 |  | Two repeating digits: 0.6363… = 63/99 = 7/11 | Spot the structure |  |
| L2 | `s4-1plh95t` | Only one of these fractions is a terminating decimal: 3/14, 9/24, 5/18. Write that one as a decimal. | 0.375 | 3/8 | In simplest form: 3/14, 3/8, 5/18. Only 8 = 2³ has no factor except 2, so 9/24 = 3/8 = 0.375 | Spot the structure |  |
| L2 | `s4-0dktsjy` | Work out 1/2 + 2/3 × 3/8. Give your answer as a fraction. | 3/4 | 0.75 | Multiply first: 2/3 × 3/8 = 1/4. Then 1/2 + 1/4 = 3/4 | Work step by step |  |
| L2 | `s4-0swycbt` | What fraction of an hour is 25 minutes? Give your answer in simplest form. | 5/12 |  | An hour is 60 minutes: 25/60 = 5/12 | Convert units first |  |
| L2 | `s4-0jm5g3r` | A ribbon 4.5 m long is cut into pieces 0.3 m long. How many pieces are there? | 15 |  | 4.5 ÷ 0.3 = 45 ÷ 3 = 15 | Split into parts |  |
| L2 | `s4-0ymjkab` | 0.25 times a number is 1.6. Find the number. | 6.4 | 32/5 | Undo × 0.25 by dividing: 1.6 ÷ 0.25 = 6.4 | Working backwards |  |
| L3 | `s4-1k242y6` | A student spends 2/5 of their money on a game and 1/4 of it on lunch. They have $28 left. How much did they start with? | 80 | $80 | The part left is 1 − 2/5 − 1/4 = 7/20. So 7/20 of the money is $28, and all of it is 28 ÷ 7/20 = $80 | Bar model |  |
| L3 | `s4-082rscf` | Find the fraction exactly halfway between 2/3 and 3/4. | 17/24 |  | 2/3 = 16/24 and 3/4 = 18/24; halfway is 17/24 | Number line |  |
| L3 | `s4-0bh8y0y` | Write 0.2333… (only the 3 repeats) as a fraction in simplest form. | 7/30 |  | 0.2333… = 0.2 + 0.0333… = 2/10 + 1/30 = 6/30 + 1/30 = 7/30 | Spot the structure |  |
| L3 | `s4-1654kei` | A tank is 3/8 full. After 45 L of water is added, it is 3/4 full. How many litres does the full tank hold? | 120 | 120 L | 3/4 − 3/8 = 3/8 of the tank is 45 L, so the tank holds 45 ÷ 3/8 = 120 L | Write an equation |  |
| L3 | `s4-0kvmmhy` | What is the 25th digit after the decimal point in the decimal for 4/7? | 5 |  | 4/7 = 0.571428 571428 …: the block of 6 digits repeats. 25 = 4 × 6 + 1, so the 25th digit is the 1st of the block: 5 | Spot the structure |  |
| L3 | `s4-0zd94mc` | Work out (1 − 1/2) × (1 − 1/3) × (1 − 1/4) × … × (1 − 1/10). Give your answer as a fraction. | 1/10 | 0.1 | 1/2 × 2/3 × 3/4 × … × 9/10: each numerator cancels the denominator before it, leaving 1/10 | Spot the structure |  |

### Unit 3 Percentages (MA4-FRC-C-01, Year 7)

Summary cards: Percentages, fractions and decimals; One quantity as a percentage of another; Percentage of an amount; Percentage increase and decrease.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-0sclqhu` | Write 0.6 as a percentage. | 60 | 60% | 0.6 × 100 = 60% |  |  |
| L1 | `s4-15frhkw` | Write 45% as a fraction in simplest form. | 9/20 | 0.45 | 45/100 = 9/20 |  |  |
| L1 | `s4-05b2z6b` | Find 30% of 250. | 75 |  | 0.3 × 250 = 75 |  |  |
| L1 | `s4-1vw268a` | Write 18 out of 40 as a percentage. | 45 | 45% | 18 ÷ 40 × 100 = 45% |  |  |
| L1 | `s4-0qycio3` | Find 12.5% of $64. | 8 | $8 | 0.125 × 64 = 8 |  |  |
| L1 | `s4-1olegci` | Increase $90 by 10%. | 99 | $99 | 10% of 90 is 9; 90 + 9 = 99 |  |  |
| L1 | `s4-0isgvji` | Decrease 500 g by 20%. | 400 | 400 g | 500 × 0.8 = 400 g |  |  |
| L1 | `s4-0vd1vbc` | A test is out of 25 marks. A student scored 21. What percentage is that? | 84 | 84% | 21 ÷ 25 × 100 = 84% |  |  |
| L2 | `s4-0e0pcuv` | What percentage of 2 hours is 45 minutes? | 37.5 | 75/2, 37.5% | 2 hours = 120 minutes; 45 ÷ 120 × 100 = 37.5% | Convert units first |  |
| L2 | `s4-1taug40` | A $120 jacket is reduced by 35%. What is the sale price? | 78 | $78 | 100% − 35% = 65%; 0.65 × 120 = $78 | Use a rate or ratio |  |
| L2 | `s4-0po7s9w` | A town's population grew from 8000 to 8600. What is the percentage increase? | 7.5 | 15/2, 7.5% | Increase 600; 600 ÷ 8000 × 100 = 7.5% | Use a formula |  |
| L2 | `s4-0gsnso7` | After a 15% discount a bike costs $340. What was the original price? | 400 | $400 | $340 is 85% of the price: 340 ÷ 0.85 = $400 | Working backwards |  |
| L2 | `s4-1gku54n` | In a class of 28 students, 75% walk to school. How many students do not walk? | 7 |  | 25% do not walk: 0.25 × 28 = 7 | Use the complement |  |
| L2 | `s4-0pxfner` | A 2.5 kg bag of rice has 40% extra added for a special offer. How many grams of rice are in the special bag? | 3500 | 3500 g | 2.5 kg = 2500 g; 2500 × 1.4 = 3500 g | Convert units first |  |
| L2 | `s4-1n30fw9` | A price rises from $64 to $80. What is the percentage increase? | 25 | 25% | Increase $16; 16 ÷ 64 × 100 = 25% | Use a formula |  |
| L2 | `s4-1bhg6cz` | Which is the better result: 17 out of 20 or 41 out of 50? Give the better result as a percentage. | 85 | 85% | 17/20 = 85% and 41/50 = 82%; the better is 85% | Use a rate or ratio |  |
| L3 | `s4-1ixsyvy` | A price is increased by 20%, and then the new price is decreased by 20%. The final price is $96. What was the original price? | 100 | $100 | Original × 1.2 × 0.8 = 96, so original × 0.96 = 96, original = $100 | Working backwards |  |
| L3 | `s4-10midqk` | A shop sets its selling price 60% above the cost price. In a sale, the selling price is cut by 25%. What is the sale profit as a percentage of the cost price? | 20 | 20% | Cost × 1.6 × 0.75 = cost × 1.2, so the profit is 20% of the cost | Spot the structure |  |
| L3 | `s4-18sqh4b` | In a school, 45% of the students are in Year 7. Of the Year 7 students, 40% play in a band. There are 54 Year 7 band players. How many students are in the school? | 300 |  | 0.45 × 0.4 = 0.18 of the school is 54 students, so the school has 54 ÷ 0.18 = 300 | Working backwards |  |
| L3 | `s4-0g8j5ma` | In a jar of red and blue marbles, 30% are red. After 12 more red marbles are added, 50% are red. How many marbles were in the jar at first? | 30 |  | 0.3n + 12 = 0.5(n + 12); 0.3n + 12 = 0.5n + 6; 0.2n = 6; n = 30 | Write an equation |  |
| L3 | `s4-1xv2r48` | A phone plan costs $45 a month. The price goes up by 10% each year. What is the monthly cost after 2 years? | 54.45 | $54.45 | After 1 year: 45 × 1.1 = $49.50; after 2 years: 49.50 × 1.1 = $54.45 | Work step by step |  |
| L3 | `s4-1baoeoc` | A rectangle's length is increased by 10% and its width by 20%. By what percentage does its area increase? | 32 | 32% | New area = 1.1 × 1.2 = 1.32 times the old area: an increase of 32% | Draw a diagram |  |

### Unit 4 Algebraic expressions (MA4-ALG-C-01, Year 7)

Summary cards: Writing expressions; Simplifying expressions; Expanding brackets; Factorising.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-14ehflg` | Write an expression for 7 more than n. | n+7 |  | Add 7 to n: n+7 |  |  |
| L1 | `s4-00vtgnu` | Write an expression for the product of 4 and x, minus 3. | 4x−3 | 4x-3 | 4 × x = 4x; then subtract 3: 4x−3 |  |  |
| L1 | `s4-0ybijhf` | Simplify 5a + 3a − 2a. | 6a |  | 5 + 3 − 2 = 6, so 6a |  |  |
| L1 | `s4-0gec4ql` | Simplify 3x × 5y. | 15xy | 15yx | 3 × 5 = 15 and x × y = xy: 15xy |  |  |
| L1 | `s4-1et01l7` | Simplify 20ab ÷ 4b. | 5a |  | 20 ÷ 4 = 5 and ab ÷ b = a: 5a |  |  |
| L1 | `s4-0xlkcqa` | Expand 4(x + 6). | 4x+24 |  | 4 × x + 4 × 6 = 4x+24 |  |  |
| L1 | `s4-0t7pwyd` | Find the value of 3p + 7 when p = 5. | 22 |  | 3 × 5 + 7 = 15 + 7 = 22 |  |  |
| L1 | `s4-1paf6g3` | Factorise 6x + 15. | 3(2x+5) |  | The HCF of 6x and 15 is 3: 3(2x+5) |  |  |
| L2 | `s4-1elk7em` | Simplify 7x + 4y − 2x − 9y. | 5x−5y | 5x-5y | 7x − 2x = 5x and 4y − 9y = −5y: 5x−5y | Work step by step |  |
| L2 | `s4-014kzsj` | Expand and simplify 3(2a + 5) + 4a. | 10a+15 |  | 6a + 15 + 4a = 10a+15 | Work step by step |  |
| L2 | `s4-1bn4il8` | Expand −2(3x − 4). | −6x+8 | -6x+8 | −2 × 3x = −6x and −2 × (−4) = +8: −6x+8 | Spot the structure |  |
| L2 | `s4-0zd4i3e` | Factorise 8ab + 12a. | 4a(2b+3) |  | The HCF of 8ab and 12a is 4a: 4a(2b+3) | Spot the structure |  |
| L2 | `s4-1fkgyrh` | A pen costs p dollars and a book costs $6 more than a pen. Write an expression, in dollars, for the cost of 3 books. | 3p+18 | 3(p+6) | One book costs p + 6, so 3 books cost 3(p + 6) = 3p+18 | Bar model |  |
| L2 | `s4-014lmya` | A rectangle has length (2x + 3) cm and width x cm. Write a simplified expression for its perimeter, in centimetres. | 6x+6 | 6(x+1) | 2(2x + 3) + 2x = 4x + 6 + 2x = 6x+6 | Use a formula | quad/rect H |
| L2 | `s4-0wmtj42` | Find the value of 2a² − 3b when a = 4 and b = −2. | 38 |  | 2 × 16 − 3 × (−2) = 32 + 6 = 38 | Work step by step |  |
| L2 | `s4-1nbwczm` | Simplify (5x × 4xy) ÷ 10y. | 2x² | 2x^2 | 5x × 4xy = 20x²y; 20x²y ÷ 10y = 2x² | Spot the structure |  |
| L3 | `s4-0ml7hs3` | Expand and simplify 5(2x − 3) − 3(x − 4). | 7x−3 | 7x-3 | 10x − 15 − 3x + 12 = 7x−3 | Work step by step |  |
| L3 | `s4-12fw1wv` | Factorise fully 12a²b + 18ab². | 6ab(2a+3b) | 6ba(2a+3b) | The HCF is 6ab: 6ab(2a+3b) | Spot the structure |  |
| L3 | `s4-1mxg3do` | A rectangular garden is x metres long. Its width is 3 metres less than its length. Write a simplified expression for its perimeter, in metres. | 4x−6 | 4x-6, 2(2x−3) | Width = x − 3; perimeter = 2x + 2(x − 3) = 4x−6 | Draw a diagram |  |
| L3 | `s4-0rtcajn` | n is a whole number. Write a simplified expression for the sum of n and the next two whole numbers. | 3n+3 | 3(n+1) | n + (n + 1) + (n + 2) = 3n+3 | Spot the structure |  |
| L3 | `s4-1aup0t4` | Adult tickets cost $x and child tickets cost $y. A family buys 2 adult and 3 child tickets and pays with a $100 note. Write an expression for their change, in dollars. | 100−2x−3y | 100-2x-3y, 100−(2x+3y), 100-(2x+3y) | They spend 2x + 3y, so the change is 100−2x−3y | Work step by step |  |
| L3 | `s4-1k1rxfk` | 4(2x + k) − 3x expands and simplifies to 5x + 28. Find k. | 7 | k=7 | 4(2x + k) − 3x = 5x + 4k, so 4k = 28 and k = 7 | Working backwards |  |

### Unit 5 Equations (MA4-EQU-C-01, Year 7)

Summary cards: One-step equations; Two-step equations; Equations like ax² = c; Writing equations from words.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-19yhjez` | Solve x + 9 = 23. | 14 | x=14 | Subtract 9: x = 23 − 9 = 14 |  |  |
| L1 | `s4-1wel43q` | Solve n − 6 = −2. | 4 | n=4 | Add 6: n = −2 + 6 = 4 |  |  |
| L1 | `s4-0etu56o` | Solve 7x = 63. | 9 | x=9 | Divide by 7: x = 63 ÷ 7 = 9 |  |  |
| L1 | `s4-1x6k938` | Solve x/5 = 8. | 40 | x=40 | Multiply by 5: x = 8 × 5 = 40 |  |  |
| L1 | `s4-0on0shy` | Solve 3x + 4 = 19. | 5 | x=5 | 3x = 15, so x = 5 |  |  |
| L1 | `s4-0l900dy` | Solve 2a − 7 = 11. | 9 | a=9 | 2a = 18, so a = 9 |  |  |
| L1 | `s4-079unj1` | Solve x² = 49. | x=±7 | x=7 or x=−7, 7, −7, ±7 | 7² = 49 and (−7)² = 49, so x = ±7 |  |  |
| L1 | `s4-13elwbg` | Solve 20 − x = 6. | 14 | x=14 | 20 − x = 6, so x = 20 − 6 = 14 |  |  |
| L2 | `s4-11yvgzv` | Solve (x + 4)/3 = 5. | 11 | x=11 | Multiply by 3: x + 4 = 15, so x = 11 | Working backwards |  |
| L2 | `s4-1h4uzof` | Solve 3x² = 75. | x=±5 | x=5 or x=−5, 5, −5, ±5 | x² = 25, so x = ±5 | Work step by step |  |
| L2 | `s4-0abi423` | Solve −4x + 10 = 30. | −5 | x=−5 | −4x = 20, so x = 20 ÷ (−4) = −5 | Work step by step |  |
| L2 | `s4-16yy5oz` | I think of a number, multiply it by 6 and subtract 11. The result is 31. What is my number? | 7 |  | 6n − 11 = 31; 6n = 42; n = 7 | Working backwards |  |
| L2 | `s4-06z6d0l` | A taxi charges $5 plus $2 per kilometre. A ride costs $29. How many kilometres long was the ride? | 12 | 12 km | 5 + 2k = 29; 2k = 24; k = 12 km | Write an equation |  |
| L2 | `s4-181ktfe` | The perimeter of a square is 52 cm. Find its side length, in centimetres. | 13 | 13 cm | 4s = 52, so s = 13 cm | Use a formula |  |
| L2 | `s4-0xrt4wv` | Solve x/4 + 7 = 2. | −20 | x=−20 | x/4 = −5, so x = −20 | Working backwards |  |
| L2 | `s4-08r88fm` | A square has an area of 144 cm². Find its side length, in centimetres. | 12 | 12 cm | s² = 144; a length is positive, so s = 12 cm | Write an equation |  |
| L3 | `s4-1mbcnjs` | Two numbers add to 47. One is 9 more than the other. Find the smaller number. | 19 |  | n + (n + 9) = 47; 2n = 38; n = 19 | Write an equation |  |
| L3 | `s4-1jh8ve1` | Solve 5x² − 7 = 173. | x=±6 | x=6 or x=−6, 6, −6, ±6 | 5x² = 180; x² = 36; x = ±6 | Working backwards |  |
| L3 | `s4-1osui16` | A phone plan costs $20 a month plus 15 cents per text. One month the bill was $26.75. How many texts were sent? | 45 |  | 15 cents = $0.15; 20 + 0.15t = 26.75; 0.15t = 6.75; t = 45 | Convert units first |  |
| L3 | `s4-0kqgru7` | Three angles lie on a straight line. They are x°, 2x° and 3x°. Find x. | 30 | x=30 | x + 2x + 3x = 180; 6x = 180; x = 30 | Write an equation |  |
| L3 | `s4-1gse45d` | A rectangle is 3 times as long as it is wide. Its area is 75 cm². Find its width, in centimetres. | 5 | 5 cm | Width w, length 3w: 3w × w = 75; w² = 25; w = 5 cm | Draw a diagram |  |
| L3 | `s4-1ls2308` | A student starts with $90 and saves the same amount every week. After 8 weeks they have $250. How much do they save each week? | 20 | $20 | 90 + 8s = 250; 8s = 160; s = $20 | Write an equation |  |

### Unit 6 Primes, roots and indices (MA4-IND-C-01, Year 7)

Summary cards: Prime factors in index form; Square roots and cube roots; Index laws; The zero index.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-0mbquvr` | Write 72 as a product of prime factors in index form. | 2³×3² | 2^3×3^2, 2^3*3^2, 2³*3², 2³·3², 2^3·3^2, 3²×2³, 3^2×2^3, 3²*2³, 3^2*2^3, 3²·2³, 3^2·2^3 | 72 = 8 × 9 = 2 × 2 × 2 × 3 × 3 = 2³ × 3² |  |  |
| L1 | `s4-0zdbu0x` | Find √196. | 14 |  | 14 × 14 = 196, so √196 = 14 |  |  |
| L1 | `s4-1a8zui0` | Find ∛64. | 4 |  | 4 × 4 × 4 = 64, so ∛64 = 4 |  |  |
| L1 | `s4-0uy31c3` | Write 3 × 3 × 3 × 3 × 3 in index form. | 3⁵ | 3^5 | Five 3s multiplied: 3⁵ |  |  |
| L1 | `s4-1l09wvo` | Simplify a⁴ × a⁶. | a¹⁰ | a^10 | Add the indices: 4 + 6 = 10, so a¹⁰ |  |  |
| L1 | `s4-0t6736b` | Simplify x⁹ ÷ x⁴. | x⁵ | x^5 | Subtract the indices: 9 − 4 = 5, so x⁵ |  |  |
| L1 | `s4-0bpb2tw` | Evaluate 9⁰. | 1 |  | Any non-zero number to the power 0 is 1 |  |  |
| L1 | `s4-10ro830` | Evaluate 2⁵. | 32 |  | 2 × 2 × 2 × 2 × 2 = 32 |  |  |
| L2 | `s4-09rlfs0` | Write 600 as a product of prime factors in index form. | 2³×3×5² | 2^3×3×5^2, 2^3*3*5^2, 2³*3*5², 2³·3·5², 2^3·3·5^2, 2³×5²×3, 2^3×5^2×3, 2³*5²*3, 2^3*5^2*3, 2³·5²·3, 2^3·5^2·3, 3×2³×5², 3×2^3×5^2, 3*2³*5², 3*2^3*5^2, 3·2³·5², 3·2^3·5^2, 3×5²×2³, 3×5^2×2^3, 3*5²*2³, 3*5^2*2^3, 3·5²·2³, 3·5^2·2^3, 5²×2³×3, 5^2×2^3×3, 5²*2³*3, 5^2*2^3*3, 5²·2³·3, 5^2·2^3·3, 5²×3×2³, 5^2×3×2^3, 5²*3*2³, 5^2*3*2^3, 5²·3·2³, 5^2·3·2^3 | 600 = 6 × 100 = 2 × 3 × 2² × 5² = 2³ × 3 × 5² | Draw a diagram |  |
| L2 | `s4-1bgb2x6` | Simplify (y³)⁴. | y¹² | y^12 | Multiply the indices: 3 × 4 = 12, so y¹² | Use a formula |  |
| L2 | `s4-1ppjy9e` | Simplify 3x² × 4x⁵. | 12x⁷ | 12x^7 | 3 × 4 = 12 and x² × x⁵ = x⁷: 12x⁷ | Work step by step |  |
| L2 | `s4-1jfhqzg` | Between which two consecutive whole numbers does √70 lie? Give the smaller number. | 8 |  | 8² = 64 and 9² = 81, so √70 is between 8 and 9 | Number line |  |
| L2 | `s4-02gblir` | Evaluate √(9 × 16) − ∛27. | 9 |  | √144 = 12 and ∛27 = 3; 12 − 3 = 9 | Work step by step |  |
| L2 | `s4-1vvooew` | Simplify 20a⁸ ÷ 5a³. | 4a⁵ | 4a^5 | 20 ÷ 5 = 4 and a⁸ ÷ a³ = a⁵: 4a⁵ | Spot the structure |  |
| L2 | `s4-0a3pu3z` | Evaluate 5x⁰ + (5x)⁰ when x = 3. | 6 |  | 5x⁰ = 5 × 1 = 5 and (5x)⁰ = 1; 5 + 1 = 6 | Spot the structure |  |
| L2 | `s4-1c15b6l` | What is the smallest whole number that 45 can be multiplied by to give a square number? | 5 |  | 45 = 3² × 5. Every prime needs an even index, so multiply by 5: 45 × 5 = 225 = 15² | Guess and check |  |
| L3 | `s4-1a7baug` | Use prime factors to find the highest common factor (HCF) of 84 and 120. | 12 |  | 84 = 2² × 3 × 7 and 120 = 2³ × 3 × 5. The common primes: 2² × 3 = 12 | List systematically |  |
| L3 | `s4-0rk6dtj` | Write 2⁵ × 4³ as a single power of 2. | 2¹¹ | 2^11 | 4 = 2², so 4³ = 2⁶; 2⁵ × 2⁶ = 2¹¹ | Spot the structure |  |
| L3 | `s4-05fzsls` | A square has an area of 2.25 m². Find its perimeter, in metres. | 6 | 6 m | Side = √2.25 = 1.5 m; perimeter = 4 × 1.5 = 6 m | Work step by step |  |
| L3 | `s4-0u874aj` | A cube has a volume of 343 cm³. Find the area of one face, in square centimetres. | 49 | 49 cm² | Side = ∛343 = 7 cm; one face = 7 × 7 = 49 cm² | Work step by step |  |
| L3 | `s4-165t7jv` | Find n if 3ⁿ × 3⁴ = 3¹⁰ ÷ 3². | 4 | n=4 | n + 4 = 10 − 2 = 8, so n = 4 | Write an equation |  |
| L3 | `s4-0mz7v32` | Which whole number between 2 and 100 is both a square number and a cube number? | 64 |  | Cubes up to 100: 8, 27, 64. Only 64 = 8² is also a square. | List systematically |  |

### Unit 7 Perimeter (MA4-LEN-C-01, Year 7)

Summary cards: Perimeter; Perimeter of quadrilaterals; Composite shapes; Converting length units.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-13l484a` | A rectangle is 15 cm long and 4 cm wide. Find its perimeter, in centimetres. | 38 | 38 cm | 15 + 4 + 15 + 4 = 38 cm |  | quad/rect H |
| L1 | `s4-1vdb038` | A square has sides of 9 mm. Find its perimeter, in millimetres. | 36 | 36 mm | 4 × 9 = 36 mm |  | quad/square H |
| L1 | `s4-0n2ou72` | A triangle has sides of 7 cm, 9 cm and 12 cm. Find its perimeter, in centimetres. | 28 | 28 cm | 7 + 9 + 12 = 28 cm |  | tri H |
| L1 | `s4-0zt0nzm` | A parallelogram has sides of 11 cm and 6 cm. Find its perimeter, in centimetres. | 34 | 34 cm | 2 × (11 + 6) = 34 cm |  | quad/para H |
| L1 | `s4-17echim` | A rhombus has sides of 7.5 cm. Find its perimeter, in centimetres. | 30 | 30 cm | 4 × 7.5 = 30 cm |  | quad/rhombus H |
| L1 | `s4-1n0u228` | A regular hexagon has sides of 5.5 cm. Find its perimeter, in centimetres. | 33 | 33 cm | 6 equal sides: 6 × 5.5 = 33 cm |  |  |
| L1 | `s4-09uxoad` | Convert 3.2 m to centimetres. | 320 | 320 cm | 1 m = 100 cm: 3.2 × 100 = 320 cm |  |  |
| L1 | `s4-1friqmw` | A kite has sides of 5 cm, 5 cm, 12 cm and 12 cm. Find its perimeter, in centimetres. | 34 | 34 cm | 5 + 5 + 12 + 12 = 34 cm |  |  |
| L2 | `s4-08f5ztp` | A rectangle has a perimeter of 50 cm and a length of 16 cm. Find its width, in centimetres. | 9 | 9 cm | Two lengths use 32 cm; 50 − 32 = 18 cm for two widths, so the width is 9 cm | Working backwards |  |
| L2 | `s4-18srg7c` | A square field has a perimeter of 2.4 km. Find its side length, in metres. | 600 | 600 m | 2.4 km = 2400 m; 2400 ÷ 4 = 600 m | Convert units first |  |
| L2 | `s4-03rmgp1` | Find the perimeter, in centimetres, of a rectangle 1.2 m long and 45 cm wide. | 330 | 330 cm | 1.2 m = 120 cm; 2 × (120 + 45) = 330 cm | Convert units first |  |
| L2 | `s4-01nek3h` | An L-shaped room is a 8 m by 6 m rectangle with a 3 m by 2 m rectangle removed from one corner. Find the perimeter of the room, in metres. | 28 | 28 m | Moving the two inner sides out to the corner gives the full 8 m by 6 m rectangle: 2 × (8 + 6) = 28 m | Spot the structure |  |
| L2 | `s4-13gkzf4` | A rectangle is twice as long as it is wide. Its perimeter is 42 cm. Find its length, in centimetres. | 14 | 14 cm | The perimeter is 6 widths: 42 ÷ 6 = 7, so the length is 2 × 7 = 14 cm | Bar model |  |
| L2 | `s4-0hspy64` | Fencing costs $12 per metre. How much does it cost to fence a rectangular paddock 25 m by 18 m? | 1032 | $1032 | Perimeter = 2 × (25 + 18) = 86 m; 86 × 12 = $1032 | Work step by step |  |
| L2 | `s4-0wmec1u` | A rhombus has a perimeter of 46 cm. Find its side length, in centimetres. | 11.5 | 23/2, 11.5 cm | 4 equal sides: 46 ÷ 4 = 11.5 cm | Working backwards |  |
| L2 | `s4-0ggar1b` | Two squares with sides of 5 cm are placed side by side to make a rectangle. Find the perimeter of the rectangle, in centimetres. | 30 | 30 cm | The rectangle is 10 cm by 5 cm: 2 × (10 + 5) = 30 cm | Draw a diagram |  |
| L3 | `s4-073tqwh` | A square and an equilateral triangle have the same perimeter. The sides of the triangle are 12 cm. Find the side length of the square, in centimetres. | 9 | 9 cm | The triangle's perimeter is 3 × 12 = 36 cm; the square's side is 36 ÷ 4 = 9 cm | Work step by step |  |
| L3 | `s4-1ubxzjb` | Square tiles with sides of 20 cm are laid in a single row to make a strip. The perimeter of the strip is 4.4 m. How many tiles are in the strip? | 10 |  | 4.4 m = 440 cm. A strip of n tiles is 20n cm by 20 cm: 2(20n + 20) = 440, so 20n = 200 and n = 10 | Convert units first |  |
| L3 | `s4-1alvqbs` | A garden bed is a 6 m by 4 m rectangle. A path 1 m wide goes all the way around the outside of it. Find the perimeter of the outer edge of the path, in metres. | 28 | 28 m | The outer edge is (6 + 2) m by (4 + 2) m = 8 m by 6 m: 2 × (8 + 6) = 28 m | Draw a diagram |  |
| L3 | `s4-0p9o66d` | A 12 cm by 8 cm rectangle has a 3 cm by 3 cm square notch cut into the middle of one of its long sides. Find the perimeter of the new shape, in centimetres. | 46 | 46 cm | The rectangle has perimeter 40 cm. The notch removes 3 cm of edge but adds 3 + 3 + 3 cm: 40 − 3 + 9 = 46 cm | Spot the structure |  |
| L3 | `s4-0h5a2w0` | A rectangle has whole-number side lengths, in centimetres, and a perimeter of 24 cm. How many different rectangles are possible? (A 5 by 7 rectangle is the same as a 7 by 5 one. A square counts as a rectangle.) | 6 |  | Length + width = 12: 1 by 11, 2 by 10, 3 by 9, 4 by 8, 5 by 7, 6 by 6. That is 6 rectangles. | List systematically |  |
| L3 | `s4-0guw37f` | A piece of wire 1 m long is bent into a rectangle whose length is 14 cm more than its width. Find the width, in centimetres. | 18 | 18 cm | 1 m = 100 cm; 2(w + w + 14) = 100; 4w + 28 = 100; w = 18 cm | Write an equation |  |

### Unit 8 Area (MA4-ARE-C-01, Year 7)

Summary cards: Rectangles and triangles; Parallelograms and trapeziums; Rhombuses and kites; Converting area units.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-09uqbeb` | A triangle has a base of 14 cm and a perpendicular height of 9 cm. Find its area, in square centimetres. | 63 | 63 cm² | ½ × 14 × 9 = 63 cm² |  | tri H |
| L1 | `s4-10724xa` | A parallelogram has a base of 12 cm and a perpendicular height of 7 cm. Find its area, in square centimetres. | 84 | 84 cm² | 12 × 7 = 84 cm² |  | quad/para H |
| L1 | `s4-061dqpk` | A trapezium has parallel sides of 10 m and 6 m and a perpendicular height of 5 m. Find its area, in square metres. | 40 | 40 m² | ½ × (10 + 6) × 5 = 40 m² |  | quad/trap H |
| L1 | `s4-00uey64` | A rhombus has diagonals of 16 cm and 10 cm. Find its area, in square centimetres. | 80 | 80 cm² | ½ × 16 × 10 = 80 cm² |  | quad/rhombus H |
| L1 | `s4-1inxybd` | A kite has diagonals of 9 cm and 12 cm. Find its area, in square centimetres. | 54 | 54 cm² | ½ × 9 × 12 = 54 cm² |  |  |
| L1 | `s4-07fumtz` | A rectangle is 13 m long and 7 m wide. Find its area, in square metres. | 91 | 91 m² | 13 × 7 = 91 m² |  | quad/rect H |
| L1 | `s4-1jnvn4h` | Convert 4 m² to square centimetres. | 40000 | 40000 cm² | 1 m² = 10 000 cm²: 4 × 10 000 = 40 000 cm² |  |  |
| L1 | `s4-09o6x3h` | Convert 25 000 m² to hectares. | 2.5 | 5/2, 2.5 ha | 1 ha = 10 000 m²: 25 000 ÷ 10 000 = 2.5 ha |  |  |
| L2 | `s4-0ngdyvb` | A triangle has an area of 36 cm² and a base of 8 cm. Find its perpendicular height, in centimetres. | 9 | 9 cm | ½ × 8 × h = 36, so 4h = 36 and h = 9 cm | Working backwards |  |
| L2 | `s4-0s738uc` | A trapezium has parallel sides of 7 m and 13 m and an area of 60 m². Find its perpendicular height, in metres. | 6 | 6 m | ½ × 20 × h = 60, so 10h = 60 and h = 6 m | Working backwards |  |
| L2 | `s4-1p07wh2` | Find the area, in square metres, of a rectangle 2.5 m long and 80 cm wide. | 2 | 2 m² | 80 cm = 0.8 m; 2.5 × 0.8 = 2 m² | Convert units first |  |
| L2 | `s4-0hk6x5u` | A kite has diagonals of 30 cm and 0.5 m. Find its area, in square centimetres. | 750 | 750 cm² | 0.5 m = 50 cm; ½ × 30 × 50 = 750 cm² | Convert units first |  |
| L2 | `s4-1crg7f9` | A square has the same area as a rectangle 16 cm by 9 cm. Find the side length of the square, in centimetres. | 12 | 12 cm | Area = 144 cm²; side = √144 = 12 cm | Use a formula |  |
| L2 | `s4-1p4284a` | A rhombus has an area of 96 cm² and one diagonal of 12 cm. Find the other diagonal, in centimetres. | 16 | 16 cm | ½ × 12 × d = 96, so 6d = 96 and d = 16 cm | Working backwards |  |
| L2 | `s4-0pw1blq` | A parallelogram has sides of 10 cm and 6 cm. Its perpendicular height, measured to the 10 cm side, is 5 cm. Find its area, in square centimetres. | 50 | 50 cm² | Use the base and the perpendicular height, not the slanted side: 10 × 5 = 50 cm² | Spot the structure | quad/para H |
| L2 | `s4-1jo9xwb` | How many square tiles with sides of 20 cm are needed to cover a floor 3 m by 2.4 m? | 180 |  | 300 ÷ 20 = 15 tiles along and 240 ÷ 20 = 12 rows: 15 × 12 = 180 tiles | Count in layers / Visualise |  |
| L3 | `s4-14gunzy` | A rectangular lawn is 12 m by 8 m. A path 1 m wide goes all the way around the outside of it. Find the area of the path, in square metres. | 44 | 44 m² | Lawn and path: 14 m by 10 m = 140 m². Lawn: 96 m². Path: 140 − 96 = 44 m² | Draw a diagram |  |
| L3 | `s4-05x5rq4` | A trapezium has a perpendicular height of 8 cm and an area of 100 cm². One parallel side is 4 cm longer than the other. Find the shorter parallel side, in centimetres. | 10.5 | 21/2, 10.5 cm | ½ × (a + a + 4) × 8 = 100; 4(2a + 4) = 100; 2a + 4 = 25; a = 10.5 cm | Write an equation |  |
| L3 | `s4-0ls40px` | A shape is a 10 cm by 6 cm rectangle with a triangle on top. The base of the triangle is the 10 cm side and its perpendicular height is 4 cm. Find the area of the shape, in square centimetres. | 80 | 80 cm² | Rectangle 10 × 6 = 60 cm²; triangle ½ × 10 × 4 = 20 cm²; total 80 cm² | Split into parts |  |
| L3 | `s4-0z9ctt0` | A farm has an area of 0.35 km². How many hectares is that? | 35 | 35 ha | 1 km² = 100 ha: 0.35 × 100 = 35 ha | Convert units first |  |
| L3 | `s4-0lotywa` | The diagonals of a square are 10 cm long. Find the area of the square, in square centimetres. | 50 | 50 cm² | A square is a rhombus, so A = ½ × 10 × 10 = 50 cm² | Spot the structure |  |
| L3 | `s4-0qbp5lg` | A triangle and a parallelogram have the same base and the same area. The perpendicular height of the parallelogram is 7 cm. Find the perpendicular height of the triangle, in centimetres. | 14 | 14 cm | ½ × b × h = b × 7, so h = 2 × 7 = 14 cm | Use a formula |  |

### Unit 9 Angle relationships (MA4-ANG-C-01, Year 7)

Summary cards: Angles at a point and on a line; Complementary and supplementary angles; Parallel lines: corresponding and alternate angles; Co-interior angles.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-1ar6e4u` | Two angles lie on a straight line. One of them is 125°. Find the other angle, in degrees. | 55 | 55° | 180 − 125 = 55° |  | angles H |
| L1 | `s4-15qgjll` | Find the complement of 28°. | 62 | 62° | 90 − 28 = 62° |  |  |
| L1 | `s4-1y40uhz` | Find the supplement of 113°. | 67 | 67° | 180 − 113 = 67° |  |  |
| L1 | `s4-05tip78` | Three angles meet at a point. Two of them are 150° and 120°. Find the third angle, in degrees. | 90 | 90° | 360 − 150 − 120 = 90° |  |  |
| L1 | `s4-08hpdfi` | Two straight lines cross. One of the angles is 47°. Find the angle vertically opposite it, in degrees. | 47 | 47° | Vertically opposite angles are equal: 47° |  |  |
| L1 | `s4-10lrh29` | Two parallel lines are cut by a transversal. One angle is 74°. Find the angle corresponding to it, in degrees. | 74 | 74° | Corresponding angles on parallel lines are equal: 74° |  |  |
| L1 | `s4-1ejeg7l` | Two parallel lines are cut by a transversal. One of a pair of co-interior angles is 105°. Find the other, in degrees. | 75 | 75° | Co-interior angles add to 180°: 180 − 105 = 75° |  |  |
| L1 | `s4-1rh7gqg` | Two parallel lines are cut by a transversal. One angle is 58°. Find the angle alternate to it, in degrees. | 58 | 58° | Alternate angles on parallel lines are equal: 58° |  |  |
| L2 | `s4-04hetif` | Two angles on a straight line are 3x° and 2x°. Find x. | 36 | x=36 | 3x + 2x = 180; 5x = 180; x = 36 | Write an equation | angles H |
| L2 | `s4-1qmrh89` | Four angles meet at a point: 85°, 110°, 2y° and y°. Find y. | 55 | y=55 | 85 + 110 + 3y = 360; 3y = 165; y = 55 | Write an equation |  |
| L2 | `s4-00o9qd7` | Two straight lines cross. One angle is 4 times the size of the angle next to it. Find the smaller angle, in degrees. | 36 | 36° | Angles next to each other add to 180°: 1 part + 4 parts = 180°, so 1 part = 36° | Bar model |  |
| L2 | `s4-0fhl9rn` | Two parallel lines are cut by a transversal. A pair of co-interior angles are (x + 20)° and (2x + 10)°. Find x. | 50 | x=50 | (x + 20) + (2x + 10) = 180; 3x + 30 = 180; x = 50 | Write an equation |  |
| L2 | `s4-1gh6sh1` | Two parallel lines are cut by a transversal. One angle is 63°. Find the angle vertically opposite the co-interior angle to it, in degrees. | 117 | 117° | The co-interior angle is 180 − 63 = 117°; the angle vertically opposite it is also 117° | Work step by step |  |
| L2 | `s4-1a383nx` | An angle is 24° more than its complement. Find the angle, in degrees. | 57 | 57° | a + (a − 24) = 90; 2a = 114; a = 57° | Write an equation |  |
| L2 | `s4-0z1dqzv` | Two parallel lines are cut by a transversal. A pair of alternate angles are (5x − 12)° and (3x + 20)°. Find x. | 16 | x=16 | Alternate angles are equal: 5x − 12 = 3x + 20; 2x = 32; x = 16 | Write an equation |  |
| L2 | `s4-0409vsj` | Find the smaller angle between the hands of a clock at 4 o'clock, in degrees. | 120 | 120° | Each hour mark is 360 ÷ 12 = 30° apart; 4 marks apart: 4 × 30 = 120° | Draw a diagram |  |
| L3 | `s4-1onsqal` | Five angles meet at a point: x°, 2x°, 3x°, 4x° and 5x°. Find the largest of them, in degrees. | 120 | 120° | 15x = 360, so x = 24; the largest is 5 × 24 = 120° | Write an equation |  |
| L3 | `s4-1prbo7b` | Two parallel lines are cut by a transversal. One of the eight angles formed is 38°. Find the sum of all the obtuse angles formed, in degrees. | 568 | 568° | Four of the angles are 38° and the other four are 180 − 38 = 142°: 4 × 142 = 568° | Spot the structure |  |
| L3 | `s4-1djkpte` | The supplement of an angle is three times its complement. Find the angle, in degrees. | 45 | 45° | 180 − a = 3(90 − a); 180 − a = 270 − 3a; 2a = 90; a = 45° | Write an equation |  |
| L3 | `s4-0eys3is` | Find the smaller angle between the hands of a clock at 2:30, in degrees. | 105 | 105° | The minute hand is at 30 × 6 = 180°. The hour hand has moved halfway from 2 to 3: 60 + 15 = 75°. 180 − 75 = 105° | Draw a diagram |  |
| L3 | `s4-10y20n1` | Two parallel lines are cut by a transversal. A pair of co-interior angles are in the ratio 2 : 7. Find the larger of the two angles, in degrees. | 140 | 140° | They add to 180°: 9 parts = 180°, 1 part = 20°, 7 parts = 140° | Use a rate or ratio |  |
| L3 | `s4-025hvrt` | Three straight lines cross at one point, making six angles. Two angles next to each other are 50° and 70°. Find the size of the third different angle, in degrees. | 60 | 60° | Three angles next to each other make a straight line (the other three are vertically opposite them): 180 − 50 − 70 = 60° | Spot the structure |  |

### Unit 10 Data and graphs (MA4-DAT-C-01, Year 7)

Summary cards: Types of data; Dot plots and stem-and-leaf plots; Column graphs; Sector graphs.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-0yje4yt` | How many of these are numerical data: number of pets, eye colour, height, favourite sport, shoe size? | 3 |  | Number of pets, height and shoe size are numbers; eye colour and favourite sport are categories. That is 3. |  |  |
| L1 | `s4-1o2mihe` | How many of these are continuous data: mass of a parcel, number of goals scored, time to run 100 m, number of siblings? | 2 |  | Mass and time are measured (continuous); goals and siblings are counted (discrete). That is 2. |  |  |
| L1 | `s4-0onae9s` | How many values are shown in the stem-and-leaf plot? | 9 |  | Count the leaves: 3 + 4 + 2 = 9 |  | stemleaf R |
| L1 | `s4-04izlsa` | What is the largest value in the stem-and-leaf plot? | 34 |  | The last leaf on the last stem: 3 \| 4 = 34 |  | stemleaf R |
| L1 | `s4-1uj113a` | A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many games did the team play? | 15 |  | One dot for each game: 4 + 6 + 3 + 2 = 15 |  | freqtable R |
| L1 | `s4-1tt4ewr` | In a column graph of favourite fruit, the column for apples reaches 12 and the column for bananas reaches 7. How many more students chose apples than bananas? | 5 |  | 12 − 7 = 5 |  |  |
| L1 | `s4-1ay0tru` | A sector graph shows the choices of 60 students. One sector shows 15 students. What is the angle of that sector, in degrees? | 90 | 90° | 15/60 × 360 = 90° |  |  |
| L1 | `s4-1baljtg` | A sector in a sector graph has an angle of 72°. What percentage of the whole does it show? | 20 | 20% | 72/360 × 100 = 20% |  |  |
| L2 | `s4-1pkvvuq` | Find the range of the values in the stem-and-leaf plot. | 26 |  | Largest 67, smallest 41: 67 − 41 = 26 | Work step by step | stemleaf R |
| L2 | `s4-0jl9z0f` | Find the median of the values in the stem-and-leaf plot. | 52 |  | 9 values in order; the 5th is the median: 52 | List systematically | stemleaf R |
| L2 | `s4-05rr4jj` | A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many goals did the team score in the whole season? | 18 |  | 0 × 4 + 1 × 6 + 2 × 3 + 3 × 2 = 0 + 6 + 6 + 6 = 18 | Work step by step | freqtable R |
| L2 | `s4-1ie9fwv` | In a survey of 120 people, 45 chose rugby as their favourite sport. What angle should the rugby sector have in a sector graph, in degrees? | 135 | 135° | 45/120 × 360 = 135° | Use a rate or ratio |  |
| L2 | `s4-1snyux7` | A sector graph shows how a student spends the 24 hours of a day. The sector for sleep has an angle of 135°. How many hours of sleep is that? | 9 | 9 h | 135/360 × 24 = 9 hours | Use a rate or ratio |  |
| L2 | `s4-1j2as5r` | The table gives the heights of the columns in a column graph of how students travel to school. What percentage of these students travel by bus? | 37.5 | 75/2, 37.5% | Total = 9 + 15 + 12 + 4 = 40; 15/40 × 100 = 37.5% | Use a rate or ratio | freqtable R |
| L2 | `s4-05p16gd` | How many of these are continuous numerical data: temperature, number of cars in a car park, length of a leaf, postcode, time spent on homework? | 3 |  | Measured: temperature, length, time (3). Counted: number of cars. A label: postcode. | List systematically |  |
| L2 | `s4-0flj7t4` | In a dot plot of 20 test scores, 4 students scored 10, 6 scored 9, 7 scored 8 and everyone else scored 7. How many students scored 7? | 3 |  | 20 − 4 − 6 − 7 = 3 | Use the complement |  |
| L3 | `s4-18v5gcc` | A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. Find the mean number of goals per game. | 1.2 | 6/5 | Total goals = 18 and games = 15: 18 ÷ 15 = 1.2 | Work step by step | freqtable R |
| L3 | `s4-0lkg8iw` | A sector graph shows 90 votes. Two of its sectors have angles of 120° and 100°, and there is one other sector. How many votes does the other sector show? | 35 |  | The other sector is 360 − 120 − 100 = 140°: 140/360 × 90 = 35 votes | Use the complement |  |
| L3 | `s4-1mht80m` | Find the median of the 10 values in the stem-and-leaf plot. | 35 |  | 10 values: the median is halfway between the 5th and 6th, 34 and 36: 35 | Work step by step | stemleaf R |
| L3 | `s4-0maef3q` | Five numbers have a mean of 9. Four of them are 3, 7, 10 and 12. Find the fifth number. | 13 |  | The five numbers add to 5 × 9 = 45; 45 − 32 = 13 | Working backwards |  |
| L3 | `s4-1aj3ltq` | A column graph shows how many books 25 students read in a month: 3 read 0 books, 7 read 1 book, x read 2 books, 6 read 3 books and 4 read 4 books. Find x. | 5 | x=5 | 3 + 7 + x + 6 + 4 = 25, so x = 25 − 20 = 5 | Use the complement |  |
| L3 | `s4-1uet7xq` | In a sector graph, the sector for cricket is 40° larger than the sector for soccer. Together the two sectors make up half of the graph. Find the angle of the soccer sector, in degrees. | 70 | 70° | Half the graph is 180°: s + (s + 40) = 180; 2s = 140; s = 70° | Write an equation |  |

## Deferred to Phase 2

| Where | What | Why, and what the questions do now |
|---|---|---|
| Unit 2 | Mixed-number answers ("2 1/2") | Not supported: the marker removes spaces, so "2 1/2" reads as 21/2. Questions ask for an improper fraction or a decimal instead. |
| Unit 2 | Recurring decimal answers with dots (0.1̇8̇) | No way to type or mark the dot notation. Questions ask for the fraction instead. |
| Unit 2, 3 | "Simplest form" is not enforced | The marker accepts any equal fraction (6/8 for 3/4), as in Year 9. Phase 2: an option to require simplest form. |
| Unit 7 | Composite shape (L-shape, notch) figure with side labels | The comp "split" figure has no side labels. The questions describe the shape in words. |
| Unit 8 | Kite figure | No kite figure type. The kite questions have no figure. |
| Unit 9 | Parallel lines and a transversal figure | No figure type for parallel lines cut by a transversal (corresponding, alternate, co-interior). The questions name the angle pair in words. |
| Unit 9 | Angles at a point, vertically opposite angles, clock faces | The angles figure only draws two angles on a straight line. These questions have no figure. |
| Unit 10 | Dot plot, column graph and sector graph figures | No graph figure types. The data are given in a table (freqtable) or in words. |
| Unit 10 | Word answers ("categorical", "continuous", "discrete") | Short word answers are marked only by exact match (no synonyms). The questions ask "how many of these are …" instead. |
| All | Strategy tags on screen | L2 and L3 questions carry a strategy tag in the data and in this review list; the app does not show it yet. |
