# Stage 2 (Years 3–4) questions — review list

Branches `feature/stage2-3a1` (Phase 3a-1, units 1–8, PR #31), `feature/stage2-3a2` (Phase 3a-2, units 9–16, PR #32)
and `feature/stage2-3a3` (Phase 3a-3, units 17–23, the figure swaps of units 11 and 14, s2 visible). This file lists
every question of the s2 course for the repo owner to solve by hand. Everything below the "generated" line is
written by `python tests/sympy_s2_bank.py --write`; edit the generator, never this part.

## Source and scope

- **Source:** the Stage 2 rows of the owner's content map (sheet "Content map", in sheet order = units 1–23), with its
  "Levels and strategies" and "Outcomes" sheets. The map's L1/L2/L3 examples show only the style and level: no example
  is copied, and every question has new numbers and a new context. The map file is never committed.
- **Phase 3a-1:** units 1–8 (Number and algebra: place value, additive relations, multiplicative relations).
- **Phase 3a-2:** units 9–16: unit fractions on a number line, equivalent fractions and fractions above 1 (Number and
  algebra), then length, grid maps, angles, shapes and their features, combining and moving shapes, and area
  (Measurement and space). Units 1–8 are unchanged: every question, answer, option, key, hint and card is byte-identical
  (checked against main by `tests/sympy_s2_bank.py` and `tests/s2-bank.test.js`).
- **Phase 3a-3:** units 17–23: objects, models and nets, capacity and volume, mass, time (Measurement and space), then
  collecting data and drawing graphs, reading tables, dot plots and column graphs, and chance experiments (Statistics
  and probability). All 23 unit numbers and titles are fixed (the table below), so a unit's number never changes. Units
  1–16 are unchanged but for the 7 figure swaps listed in the generated "3a-3 changes" (3 ruler questions in unit 11, 4
  lines-of-symmetry questions in unit 14); every other question, answer, option, key, hint and card of units 1–16 is
  byte-identical to main (checked by `tests/sympy_s2_bank.py` and `tests/s2-bank.test.js`). s2 is now offered: it is in
  the course picker, opens at start-up from a saved course, syncs and counts in the daily goal like s4.
- **Parts and years:** each unit has the map's part: A = Year 3, B = Year 4, A/B = both (shown on the unit card as
  "Year 3", "Year 4" or "Years 3–4"). The map's check notes are followed: unit 6 (Part A) uses only the facts of 2, 4,
  5 and 10; all facts to 10 × 10 are in unit 7 (Part B); unit 14 is Part A (features and lines of symmetry) and has no
  question on perpendicular lines, which are not in Stage 2.
- **In scope only** (the map's "In scope" column): unit 9 uses halves, thirds, quarters and fifths; unit 10 adds eighths,
  sixths and tenths by halving, and quantities above 1; unit 11 uses m, cm and mm only (no km); unit 13 compares angles
  with a right angle and names acute, obtuse and straight angles, with no degrees; unit 16 counts squares, cm² and m²
  (rows × squares in a row, no formula). 3a-3: unit 18 uses L and mL, and volume only by counting 1 cm³ cubes; unit 19
  uses kg and g, with "one and a half kilograms", "a quarter of a kilogram" and "three quarters of a kilogram" in words
  (the map's note: fractions of a kg 1/2, 1/4, 3/4); unit 20 reads analogue and digital times and works with hours,
  minutes and seconds and durations; unit 21 draws and reads graphs with a given scale (a picture graph's key, a column
  graph's steps); unit 23 lists outcomes, records and compares results and uses the chance words, with no two-step
  experiment. Every ruler is 10 cm or shorter (L1, and every ruler with mm marks).
- **No NESA wording** and no NESA sample-test questions. Made-up first names from many backgrounds, Australian spelling
  (metres, centimetres), dollars and cents written $7.45. Every number of 4 or more digits is written with a thin space
  that never breaks a line (U+202F, narrow no-break space: 4 307, 36 450), everywhere in this course. (A plain thin
  space, U+2009, let the browser wrap "2 850" into "2" and "850" at 320 px.)
- **Close to a map example, so changed (3a-2):** unit 9 L3 (a ribbon cut into fifths became money spent: 1/3 of it is
  $7); unit 10 L1 (2/4 = ?/8 became 1/3 = ?/6), L2 (a mixed number from quarters of a pizza, not "write 7/4"), L3 (the
  two pizzas compare 3/8 and 1/4, not "what fraction is left"); unit 11 L1 (2.5 m, not 1.5 m), L2 (which is longest,
  not an order of three), L3 (bookmarks from 2 m 40 cm, not 25 cm pieces from 2 m); unit 12 L2 (a robot from E5, not
  A1 3 right 2 up), L3 (west, a half turn, a quarter turn anticlockwise); unit 13 L1 (6 o'clock, not 3:00), L2 (2 and 5
  o'clock, not 4:00), L3 (6:45 to 8:00, not 12:15 to 1:00); unit 14 L2 (the rectangle riddle, not the rhombus), L3 (a
  rhombus riddle, not the diagonals of a square); unit 15 L1 (cuts to make 4 squares, not one diagonal; Z, E or K, not
  N, L or F), L2 (3 squares make 2 shapes; the map has 4 squares); unit 16 L2 (7 by 3 or 5 by 4), L3 (12 tiles).

## Levels and multiple choice

- Per unit: 8 L1 (Level 1 — School level: one step), 8 L2 (Level 2 — Two-step) and 6 L3 (Level 3 — OC level: several
  steps, working backwards or spotting structure). A practice set picks 6 L1, 5 L2 and 4 L3.
- **Every L3 question is multiple choice:** 5 options, `a` "A"–"E", exactly one option right. Each wrong option is
  computed from a real mistake (shown in brackets below), and all 5 are different. Numeric options are listed in order
  (smallest first or largest first); text options keep their written order with the right one moved. The hint is a
  worked solution that ends with the right letter.
- **Key spread:** each letter is the key 20 to 36 times across the 138 L3 questions of units 1–23 (3a-3; before it, 12
  to 26 across the 96 of units 1–16). The keys of units 1–8 are placed first, on their own, exactly as in 3a-1 (A 7, B
  11, C 11, D 12, E 7); units 9–16 are then placed as in 3a-2, with the replaced questions still in their old places, so
  no unit 1–16 key moved; last, the 2 new L3 questions of unit 14 and units 17–23 are balanced on top. The counts are in
  the generated part below.
- **Strategies:** every question has one of 19 tags: the 12 of the map's "Levels and strategies" sheet, the map's three
  unit strategies "Number line" (unit 3 number lines and decimal ordering; unit 9 and 10 fraction lines), "Think about
  the remainder" (sharing with a remainder) and "Scaling" ("$3 for 4" rates; unit 16 doubling a side), and "Work step by
  step" (a forward two-step question), and (PR #32 review) the map's unit strategies of units 10, 13 and 14: "Use the
  same-size whole", "Visualise" and "Count systematically". Before that review these questions had stand-in tags; the
  30 retags are in the table "PR #32 review: retags" below. 3a-3 adds four of the map's unit strategies as new tags (23
  in all): "Balance reasoning" (unit 19), "Read the scale" (units 18–22: jugs, dials, clocks, graph keys and scales),
  "Find the missing value" (unit 22) and "Use the fraction" (unit 23). Unit 17's "Visualise" and unit 18's "Count in
  layers" were already tags. Unit 20's map strategy "Work forward step by step" is the existing tag "Work step by step"
  (the same idea; a second tag for it would split one strategy in two).

## Answers students type

Checked with the app's `markAnswer` for every question (`python tests/sympy_s2_bank.py` and `tests/s2-bank.test.js`):

- whole numbers with a thin space, a space, a comma or nothing: 4 307, 4307, 4,307;
- money with or without $: $5.75, 5.75 (and $12, 12, $12.00 for whole dollars);
- decimals with or without the leading zero: 0.7, .7 ("`.7`" is an alt, because the marking reads a number only with a
  digit before the point);
- word answers (`kind: "word"`): with and without "and", with a hyphen or a space, and with a comma after "thousand"
  when more words follow ("six thousand and fifty-eight", "six thousand fifty eight", "twenty-three thousand, nine
  hundred and six");
- a count of a thing the question names: the number alone, or the number and the noun in the singular or the plural
  ("1", "1 marble", "1 marbles"; "20 hundreds"; "6 rows"; 3a-2: "3 thirds", "6 corners", "4 right angles", "2 lines of
  symmetry"). The noun is given per question in the generator and added as alts; money answers and multiple-choice
  questions have none;
- a missing-value question is answered with the number only;
- **fractions (3a-2):** 3/4 and 3 / 4 (an equal fraction such as 6/8, or 0.75, is right too: no question asks for the
  simplest form, so none has `simplest`); fraction words only where the question allows them (the half turn: "a half",
  "half a turn");
- **mixed numbers (3a-2):** only where the question says "Write it as a mixed number" (`mixed: true`, `form: "mixed"`):
  1 3/4 and 1 and 3/4 are right; 7/4 and 1.75 get the reply "Give it as a mixed number." (not right, not a mistake);
- **lengths (3a-2):** with and without the unit and the space, and the unit in words: 35 cm, 35cm, 35, 35 centimetres;
  a length in metres also 2.45m, 2.45 and "2 m 45 cm" where that is natural (245 cm in metres); decimals with and
  without the leading zero. A centimetre answer is never an alt of a metre question (it would make the bare number
  right). PR #32 review: the US spellings (35 centimeters, 2.45 meters, 10 millimeters) and, for "2 m 45 cm", the long
  forms "2 metres 45 centimetres" and "2 meters 45 centimeters";
- **grid references (3a-2):** C4, c4, C 4 (accepted by the marking as it is);
- **angle and shape words (3a-2):** `kind: "word"` with `accept`: "right angle", "a right angle"; "acute", "an acute
  angle"; "obtuse"; "straight angle", "straight", "straight line", "a straight line" (PR #32 review); shape names in the singular and the plural ("pentagon", "a pentagon",
  "pentagons"); directions as words or letters ("south", "S");
- **areas (3a-2):** 12, 12 squares, 12 square units, 12 cm², 12 cm2, 12 square centimetres (and m², m2, square metres
  for an area in m²); PR #32 review: 12 square centimeters, 12 cm squared, 12 square cm, 12 sq cm (and the m² forms);
- **fraction words (PR #32 review):** a fraction answer of units 9 and 10 in halves, thirds, quarters, fifths, eighths or
  tenths also in words: "three quarters", "three-quarters", "two fifths"; a unit fraction also "a third", "a quarter".
  "What is each piece called?" also takes 1/2, "one half" and "one-half";
- **turns (PR #32 review):** "half turn", "half-turn", "1/2 turn" and "a 1/2 turn" for a half turn (unit 15 L2) and
  for the minute hand's 1/2 of a full turn (unit 13 L1);
- **capacity and mass (3a-3):** with and without the unit and the space, and the unit in words and US spelling: 350 mL,
  350ml, 350, 350 millilitres, 350 milliliters; 3.5 kg, 3.5kg, 3.5 kilograms. When the question names the unit ("in
  millilitres", "How many grams …") only that unit is accepted; when it does not, the other unit and the mixed form are
  alts too (3.5 kg: 3 1/2 kg, 3 500 g; 350 mL: 0.35 L; 1 250 mL: 1.25 L and 1 L 250 mL where the question allows it);
- **volume (3a-3):** 6 cm³, 6 cm3, 6, 6 cubic cm, 6 cubic centimetres, 6 cubic centimeters, 6 cubes;
- **durations (3a-3):** 120 minutes, 120 min, 120 mins, 120; 60 seconds, 60 s, 60 sec, 60 secs; 24 hours, 24 h, 24 hr,
  24 hrs; a duration in hours and minutes "1 h 40 min", "1 hour 40 minutes", "1 hr 40 mins", and "100 minutes" or
  "100 min" when the question does not ask for minutes only;
- **clock times (3a-3, `kind: "time"`):** 4:30 pm, 4.30 pm, 4:30pm, 16:30 (a time without am/pm gets the existing
  "am or pm?" reply where the answer has one); 3:00 also "3 o'clock", "three o'clock" (with or without the apostrophe);
  7:30 also "half past 7", "half past seven"; 10:15 also "quarter past 10", "a quarter past ten". The L1 that asks for a
  digital time (8:45) takes no words;
- **chance words (3a-3, `kind: "word"`):** certain, likely, unlikely, impossible, equally likely, even chance, each with
  and without "it is" or "it's"; "equally likely" and "even chance" accept each other.

Every form above is accepted through alts where the marking does not read it alone (".7", "12 cm2", "12 squares",
"2 m 45 cm", "35 centimetres"). **One marking change (PR #32 review): strict units for s2.** The marking takes the unit
off before it compares, so "35 m" was right for an answer of 35 cm. The course setting `strictUnits: true` (s2 only)
now makes a typed length or area unit count: it must be the answer's or an alt's unit, or the answer is wrong with
"Check the unit.". A bare number is marked as before; Year 9 and s4 are unchanged. The rule, the 21 questions whose
wrong unit was right before, and the before/after examples are in `docs/marking-3a2.md`. **3a-3 extends it** to
capacity, mass, volume and time units, and lets a clock time be typed in words where the question has word alts; both
changes and the questions they affect are in `docs/marking-3a3.md`.

## Screen

s2 has `keypad: false` in `COURSES`: its Practice and Review mistakes cards show no maths keypad (x², x³, ^, √, π, ±,
°, ≤, ≥, ( )) and no "Tip: you can also type x^2, sqrt(5), pi" line. Every other course is unchanged.

## Figures

**3a-3:** 107 figures in all: the 36 below, 3 rulers and 4 polygons with dashed lines in units 11 and 14 (the swaps),
and 64 in units 17–23: 9 cube models, 3 nets, 5 measuring jugs, 5 kitchen scale dials, 6 clocks, 5 picture graphs, 9
column graphs, 9 dot plots, 8 tables, 3 two-way tables and 2 spinners (fraction circles). All are existing types (the
measuring ones from docs/figures-2b4.md). A reading is data (docs/figures-2b4.md): a question that asks for a jug's
level, a dial's reading, a bar's value or a table cell has that reading in the alt text. A regular polygon's alt text
says its number of sides; for the hexagon and pentagon swaps that number is the shape the question names, not a worked
answer (the owner asked for these figures; see "3a-3 decisions"). The unit 20 L3 clock shows 4:40, not 4:50: a minute
hand on 10 or 11 crosses that two-digit number in the wide-font check.

Before 3a-3: only existing figure types (docs/figures-2b2.md, docs/figures-2b3.md): 36 figures in all, 3 from 3a-1 and 33 from 3a-2:
7 number lines (3 in unit 3; 4 in units 9 and 10, in fractions and mixed numbers), 2 fraction models, 6 grid maps,
4 angle figures, 3 clocks, 2 regular polygons and 12 squares grids. The answer is never a printed tick number, a label,
a marked cell or in the alt text. Two exceptions are by design: a clock's numbers are its scale (docs/figures-2b2.md
decision 6), and a question that names labelled choices ("Which angle is a right angle, a or b?", "Which shape has the
larger area, A or B?") shows those labels. The figure suites (`figures-2b.test.js`, `figures-2b2.test.js`,
`figures-2b3.test.js`) now check every s2 figure with the same rules as the fixtures, and `figure_labels_ui.py` checks
them at 320 px in the page's font and in DejaVu Sans.

Two figures were left out because their alt text would give the answer: the square in "How many lines of symmetry does
a square have?" (the alt text says "4 sides") and the regular hexagon in the L3 "How many lines of symmetry does a
regular hexagon have?" ("6 sides"). Both questions read fully without a figure.

## PR #32 review: replaced question

Unit 13 L2 "A triangle has one right angle. Can it also have an obtuse angle?" needed the angle sum of a triangle, which
is not Stage 2. It is replaced by "Which angle is acute: a, b or c?" (answer c; an angle figure with a right angle a,
an obtuse angle b and an acute angle c, each compared with the corner of a page in the hint). No other question changed.

## PR #32 review: retags

| Unit | Level | Question | Old tag | New tag |
|---|---|---|---|---|
| 10 | L1 | Mia has 5 quarters of an orange. Write this as a mixed number of oranges. | Draw a diagram | Use the same-size whole |
| 10 | L2 | A cake is cut into 10 equal pieces. Ruby eats 3/10 of it and Jack eats 2/10. What fraction of the cake is left? | Bar model | Use the same-size whole |
| 10 | L2 | Which is larger, 3/4 or 5/8? | Draw a diagram | Use the same-size whole |
| 10 | L2 | Hana has 11 quarters of a pizza. How many whole pizzas and quarters is that? Write it as a mixed number. | Draw a diagram | Use the same-size whole |
| 10 | L3 | Kai and Lena have pizzas of the same size. Kai cuts his into 8 equal slices and eats 3 of them. Lena cuts hers into 4 equal slices and eats 1. How much more pizza does Kai eat than Lena? | Draw a diagram | Use the same-size whole |
| 10 | L3 | A rope is 3 m long. It is cut into pieces that are each 1/4 m long. How many pieces are there? | Draw a diagram | Use the same-size whole |
| 10 | L3 | Jun has 2 1/2 pizzas. He cuts every pizza into quarters. How many quarters does he have? | Draw a diagram | Use the same-size whole |
| 13 | L1 | What is an angle smaller than a right angle called? | Count in layers / Visualise | Visualise |
| 13 | L1 | How many right angles make a half turn? | Count in layers / Visualise | Visualise |
| 13 | L1 | What do we call the angle of a quarter turn? | Count in layers / Visualise | Visualise |
| 13 | L1 | At 6 o'clock, what kind of angle do the clock hands make? | Count in layers / Visualise | Visualise |
| 13 | L1 | Is angle a smaller or larger than a right angle? | Count in layers / Visualise | Visualise |
| 13 | L1 | What is an angle that is larger than a right angle but smaller than a straight angle called? | Count in layers / Visualise | Visualise |
| 13 | L1 | The minute hand turns from 12 to 6. What fraction of a full turn is that? | Count in layers / Visualise | Visualise |
| 13 | L2 | At 2 o'clock, is the smaller angle between the clock hands acute, a right angle or obtuse? | Count in layers / Visualise | Visualise |
| 13 | L2 | At 5 o'clock, is the smaller angle between the clock hands acute, a right angle or obtuse? | Count in layers / Visualise | Visualise |
| 13 | L2 | The minute hand turns clockwise from 12 to 9. How many right angles does it turn? | Count in layers / Visualise | Visualise |
| 13 | L2 | Which angle is a right angle, a or b? | Count in layers / Visualise | Visualise |
| 13 | L2 | How many right angles does the minute hand turn from 3:00 to 4:00? | Count in layers / Visualise | Visualise |
| 13 | L2 | Which is larger: an obtuse angle or a straight angle? | Count in layers / Visualise | Visualise |
| 13 | L3 | How many right angles does the minute hand turn from 6:45 to 8:00? | Count in layers / Visualise | Visualise |
| 13 | L3 | At which time do the clock hands make an obtuse angle? | Count in layers / Visualise | Visualise |
| 13 | L3 | Lena faces north. She turns clockwise until she faces west. Then she turns clockwise again until she faces south. How many right angles has she turned altogether? | Count in layers / Visualise | Visualise |
| 13 | L3 | Angles a and b are side by side. What kind of angle do a and b make together? | Count in layers / Visualise | Visualise |
| 14 | L1 | What is a shape with 5 straight sides called? | List systematically | Count systematically |
| 14 | L1 | How many sides does an octagon have? | List systematically | Count systematically |
| 14 | L1 | How many corners does a hexagon have? | List systematically | Count systematically |
| 14 | L1 | What is a shape with 4 straight sides called? | List systematically | Count systematically |
| 14 | L2 | How many more sides does a hexagon have than a pentagon? | List systematically | Count systematically |
| 14 | L2 | How many of these capital letters have a line of symmetry: A, F, H, J? | List systematically | Count systematically |

## Figure gaps (3a-2)

These questions were written without a figure, because the figure they would need does not exist. No new figure type is
built in this PR.

| Unit | Question | Missing figure | What it would need |
|---|---|---|---|
| 11 | L1 "A pencil is 15 cm long. A crayon is 9 cm long. How much longer is the pencil?" (the first idea was to read both lengths off a ruler) | a ruler | a horizontal ruler in cm (and mm marks), 0 at the left, with one or two objects laid along it, each with a start and end at exact marks; the reading never printed; at 320 px the cm numbers at least 8 units apart |
| 14 | L1 "lines of symmetry of a rectangle", L2 "regular pentagon", L3 "regular hexagon" and "rhombus" (words only) | lines of symmetry on a polygon | a `polygon` field for dashed lines through the shape (from a vertex or a side's midpoint to another), clipped 10 units past the outline; the count of lines never in the alt text |
| 15 | L1 "Which letter looks the same after a half turn: Z, E or K?", L3 the six letters (words only) | letters as shapes | capital letters drawn as stroke shapes (not font text), with an optional half-turned or flipped copy beside each |
| 15 | L3 "Two equal right-angled triangles … joined along a full side. Which shape can they NOT make?" (words only) | two polygons in one figure | a `polygon` figure with 2 or more shapes, each with its own points and tint, able to share a side |

## 3a-3 decisions

- **Replacements:** the 7 questions in "3a-3 changes" (generated below) get new IDs. s2 has never been offered, so no
  student has progress on the old IDs. The s2 ID tests now allow exactly these: every other ID on main is still here,
  each listed old ID is gone and its new ID is here, and the test passes before and after the merge.
- **Unit 14 L3:** the rhombus riddle became "How many of the dashed lines are lines of symmetry?" (3 dashed lines on a
  rhombus: 2 are) and the hexagon question "The dashed lines are 3 of the lines of symmetry … How many altogether?" (6).
  Both stay multiple choice with 5 options from real mistakes. The rectangle L1 asks whether a dashed diagonal is a line
  of symmetry (no); the pentagon L2 shows 2 of its lines and asks how many more (3).
- **Unit 11:** the pencil/crayon question now reads both lengths off one ruler (8 cm and 5 cm, from 0); "Write 700 cm in
  metres" became "How long is the leaf?" (0 to 6 cm); the three pieces of wood became an eraser from 2 cm to 6.5 cm on a
  ruler with mm marks, answered in millimetres (45 mm). Every ruler is 10 cm long.
- **Unit 20:** "Work forward step by step" is tagged "Work step by step" (see Strategies).
- **Strict time units:** beyond the brief, s2 also checks time units (s, min, h and the words), so "120 hours" for 120
  minutes is "Check the unit." like "120 m" (docs/marking-3a3.md).
- **Unit 21 L3 halfway bar:** a column ending halfway between two grid lines needs a bar between lines, which the
  column graph does not draw (every value sits on a grid line, docs/figures-2b.md); the question gives the bar in words.

## Figure gaps (3a-3)

These questions were written without the figure they would need, because no figure type draws it. No new figure type is
built in this PR.

| Unit | Question | Missing figure | What it would need |
|---|---|---|---|
| 17 | the pyramid questions (faces, vertices, straws and balls of clay) | a pyramid as a solid | a `solid` kind for a square or triangular pyramid (the nets are drawn with `net` instead) |
| 19 | L2 "3 blocks that are all the same balance a 900 g mass" and the L3 balance riddles | a balance scale | a two-pan balance with objects and masses on each pan, level or tipped |
| 21 | L1 and L2 tally questions ("3 groups of 5 and 4 more marks") | a tally chart | tally marks in groups of 5 (4 strokes and a cross-stroke), one row per category |
| 21 | L3 "a bar ends halfway between two grid lines" | a column between grid lines | a column graph value between two grid lines (now every value sits on one) |
| 23 | spinners with letters or colours ("5 equal parts with the letters A, B, …", red and blue parts) | a labelled spinner | a circle in equal parts, each with its own letter, number or colour name, and a pointer |

<!-- generated by tests/sympy_s2_bank.py --write: everything below this line -->

## Units

| Unit | Title | Outcome | Part | Year | Phase | Built |
|---|---|---|---|---|---|---|
| 1 | Whole numbers to 9 999 | MA2-RN-01 | A | Year 3 | 3a-1 | yes |
| 2 | Larger numbers; 10, 100, 1000 times as large | MA2-RN-01 | B | Year 4 | 3a-1 | yes |
| 3 | Decimals to hundredths | MA2-RN-02 | B | Year 4 | 3a-1 | yes |
| 4 | Strategies to 3 digits; equality | MA2-AR-01, MA2-AR-02 | A | Year 3 | 3a-1 | yes |
| 5 | Regrouping to 1000+; money | MA2-AR-01 | B | Year 4 | 3a-1 | yes |
| 6 | Patterns; facts of 2, 4, 5, 10 | MA2-MR-01 | A | Year 3 | 3a-1 | yes |
| 7 | All facts to 10 × 10; division | MA2-MR-01 | B | Year 4 | 3a-1 | yes |
| 8 | Related multiples; missing values | MA2-MR-01, MA2-MR-02 | B | Year 4 | 3a-1 | yes |
| 9 | Unit fractions on a number line | MA2-PF-01 | A | Year 3 | 3a-2 | yes |
| 10 | Equivalent fractions; fractions above 1 | MA2-PF-01 | B | Year 4 | 3a-2 | yes |
| 11 | Length | MA2-GM-02 | A/B | Years 3–4 | 3a-2 | yes |
| 12 | Position on grid maps | MA2-GM-01 | B | Year 4 | 3a-2 | yes |
| 13 | Angles | MA2-GM-03 | A/B | Years 3–4 | 3a-2 | yes |
| 14 | Shapes and their features | MA2-2DS-01 | A | Year 3 | 3a-2 | yes |
| 15 | Combining, splitting and moving shapes | MA2-2DS-02 | A/B | Years 3–4 | 3a-2 | yes |
| 16 | Area | MA2-2DS-03 | A/B | Years 3–4 | 3a-2 | yes |
| 17 | Objects, models and nets | MA2-3DS-01 | A/B | Years 3–4 | 3a-3 | yes |
| 18 | Capacity and volume | MA2-3DS-02 | A/B | Years 3–4 | 3a-3 | yes |
| 19 | Mass | MA2-NSM-01 | A/B | Years 3–4 | 3a-3 | yes |
| 20 | Time | MA2-NSM-02 | A/B | Years 3–4 | 3a-3 | yes |
| 21 | Collecting data and drawing graphs | MA2-DATA-01 | A/B | Years 3–4 | 3a-3 | yes |
| 22 | Reading tables, dot plots and column graphs | MA2-DATA-02 | A/B | Years 3–4 | 3a-3 | yes |
| 23 | Chance experiments | MA2-CHAN-01 | A/B | Years 3–4 | 3a-3 | yes |

## 3a-3 changes

7 questions of units 11 and 14 were replaced by figure questions of the same level (Phase 3a-3: a ruler in unit 11, dashed lines on a
polygon in unit 14). They were on main, but s2 had never been shown to a student, so a new ID loses no progress. Each new question
takes the old one's place in its unit; the old ID is gone and no other unit 1–16 question changed (checked against origin/main).

| Old → new | Unit | Level | Old question | New question | Answer | Figure |
|---|---|---|---|---|---|---|
| `s2-00vqo6x` → `s2-023l91f` | 11 | L1 | A pencil is 15 cm long. A crayon is 9 cm long. How much longer is the pencil? | How much longer is the pencil than the crayon? | 3 cm | ruler 0 to 10 cm; Pencil from 0 to 8 cm, Crayon from 0 to 5 cm (REQUIRED) |
| `s2-1eqgo4b` → `s2-0vbn7n0` | 11 | L1 | Write 700 cm in metres. | How long is the leaf, in centimetres? | 6 cm | ruler 0 to 10 cm; Leaf from 0 to 6 cm (REQUIRED) |
| `s2-0tgfeai` → `s2-0u70tnk` | 11 | L2 | Three pieces of wood are 45 cm, 30 cm and 25 cm long. They are put end to end. How long are they altogether, in metres? | How long is the eraser, in millimetres? | 45 mm | ruler 0 to 10 cm with mm marks; Eraser from 2 to 6.5 cm (REQUIRED) |
| `s2-08sjb05` → `s2-1h03xhh` | 14 | L1 | How many lines of symmetry does a rectangle that is not a square have? | Is the dashed line a line of symmetry of rectangle ABCD? | no | polygon ABCD, 4 sides; dashed lines v1–v3 (v: a vertex, m: the midpoint of a side) (REQUIRED) |
| `s2-1vctqle` → `s2-04fjsd7` | 14 | L2 | How many lines of symmetry does a regular pentagon have? | Two lines of symmetry of this regular pentagon are drawn dashed. How many more lines of symmetry does it have? | 3 | regular polygon, 5 sides, no labels; dashed lines v0–m2, v1–m3 (v: a vertex, m: the midpoint of a side) (REQUIRED) |
| `s2-0uvzze2` → `s2-0xnm79h` | 14 | L3 | I have 4 sides. I have exactly 2 lines of symmetry and no right angles. What am I? | Rhombus ABCD has 3 dashed lines: AC, BD, and a line through the middles of sides AB and CD. How many of the dashed lines are lines of symmetry? | C: 2 | polygon ABCD, 4 sides; dashed lines v0–v2, v1–v3, m0–m2 (v: a vertex, m: the midpoint of a side) (REQUIRED) |
| `s2-0hrcnx8` → `s2-17x8g2y` | 14 | L3 | How many lines of symmetry does a regular hexagon have? | The dashed lines are 3 of the lines of symmetry of this regular hexagon. How many lines of symmetry does it have altogether? | C: 6 | regular polygon, 6 sides, no labels; dashed lines v0–v3, v1–v4, v2–v5 (v: a vertex, m: the midpoint of a side) (REQUIRED) |

## Questions

506 questions in 23 units (8 L1, 8 L2, 6 L3 each). Every answer, alt and option below was computed from the
question's numbers in tests/sympy_s2_bank.py and parsed back to the same value. Every L3 question is multiple choice;
the key is in bold and each wrong option shows the mistake it comes from.

L3 keys: A 26, B 29, C 29, D 28, E 26 (units 1–8: A 7, B 11, C 11, D 12, E 7; units 9–16: A 10, B 9, C 10, D 9, E 10; units 17–23: A 9, B 9, C 8, D 7, E 9).

### Unit 1 Whole numbers to 9 999 (MA2-RN-01, Part A, Year 3)

Summary cards: Thousands, hundreds, tens and ones; Numbers in words; Ordering numbers; Regrouping.

#### `s2-1t47co4` · L1 · Spot the structure

- **Question:** How do you write 6 058 in words?
- **Answer:** six thousand and fifty-eight
- **Alts:** six thousand and fifty eight, six thousand fifty-eight, six thousand fifty eight, six thousand, and fifty-eight, six thousand, and fifty eight, six thousand, fifty-eight, six thousand, fifty eight
- **Hint:** 6 058 is 6 thousands, 0 hundreds and 58. Say the thousands: six thousand. Then the rest: and fifty-eight. So it is six thousand and fifty-eight.

#### `s2-1dl6bg4` · L1 · Spot the structure

- **Question:** Write five thousand two hundred and nineteen as a number.
- **Answer:** 5 219
- **Alts:** 5219
- **Hint:** Five thousand is 5 in the thousands place. Two hundred is 2 in the hundreds place. Nineteen is 1 ten and 9 ones. So the number is 5 219.

#### `s2-0rhczjj` · L1 · Spot the structure

- **Question:** What is the value of the digit 7 in 3 762?
- **Answer:** 700
- **Alts:** (none)
- **Hint:** In 3 762 the 7 is in the hundreds place. So it is worth 7 hundreds = 700.

#### `s2-1uzd8j9` · L1 · Spot the structure

- **Question:** What number is 6 thousands, 4 hundreds, 0 tens and 9 ones?
- **Answer:** 6 409
- **Alts:** 6409
- **Hint:** 6 000 + 400 + 0 + 9 = 6 409. The 0 keeps the tens place empty.

#### `s2-1foxozx` · L1 · Spot the structure

- **Question:** Which number is the largest: 4 095, 4 509, 4 590 or 4 059?
- **Answer:** 4 590
- **Alts:** 4590
- **Hint:** All have 4 thousands. Compare the hundreds: 4 509 and 4 590 have 5 hundreds. Compare their tens: 9 tens is more than 0 tens. So 4 590 is the largest.

#### `s2-07d07eb` · L1 · Spot the structure

- **Question:** What number is 100 more than 2 960?
- **Answer:** 3 060
- **Alts:** 3060
- **Hint:** 2 960 has 9 hundreds. One more hundred makes 10 hundreds, which is 1 more thousand. 2 960 + 100 = 3 060.

#### `s2-0s0jo7i` · L1 · Spot the structure

- **Question:** What number is 1 less than 8 000?
- **Answer:** 7 999
- **Alts:** 7999
- **Hint:** Count back 1 from 8 000. The number just before 8 000 is 7 999.

#### `s2-1vy6vxj` · L1 · Spot the structure

- **Question:** How many hundreds are in 2 000?
- **Answer:** 20
- **Alts:** 20 hundred, 20 hundreds
- **Hint:** 1 thousand is 10 hundreds. So 2 thousands is 2 × 10 = 20 hundreds.

#### `s2-1dhd78v` · L2 · Spot the structure

- **Question:** What number is 3 thousands, 15 hundreds and 6 ones?
- **Answer:** 4 506
- **Alts:** 4506
- **Hint:** 15 hundreds = 1 thousand and 5 hundreds. So there are 4 thousands, 5 hundreds and 6 ones. 4 000 + 500 + 6 = 4 506.

#### `s2-1gxfpy8` · L2 · Spot the structure

- **Question:** Mia makes a number from 5 thousands, 12 tens and 4 ones. What is her number?
- **Answer:** 5 124
- **Alts:** 5124
- **Hint:** 12 tens = 1 hundred and 2 tens. So the number has 5 thousands, 1 hundred, 2 tens and 4 ones. 5 000 + 120 + 4 = 5 124.

#### `s2-1t26g20` · L2 · List systematically

- **Question:** Put 3 089, 3 908, 3 098 and 3 809 in order from smallest to largest. Which number is second?
- **Answer:** 3 098
- **Alts:** 3098
- **Hint:** All have 3 thousands. The two with 0 hundreds are smallest: 3 089 and 3 098. 8 tens is less than 9 tens, so the order is 3 089, 3 098, 3 809, 3 908. The second number is 3 098.

#### `s2-0skq5mg` · L2 · Spot the structure

- **Question:** A number has 7 thousands, 0 hundreds, 4 tens and 2 ones. Ravi adds 300 to it. What number does he get?
- **Answer:** 7 342
- **Alts:** 7342
- **Hint:** The number is 7 042. Adding 300 adds 3 to the hundreds digit. 7 042 + 300 = 7 342.

#### `s2-1t45bmi` · L2 · Spot the structure

- **Question:** 6 205 = 6 000 + ☐ + 5. What number goes in the box?
- **Answer:** 200
- **Alts:** (none)
- **Hint:** 6 205 has 6 thousands, 2 hundreds, 0 tens and 5 ones. The missing part is the 2 hundreds. So the box is 200.

#### `s2-0bn17j7` · L2 · Spot the structure

- **Question:** 4 300 = 3 000 + ☐ hundreds. How many hundreds go in the box?
- **Answer:** 13
- **Alts:** 13 hundred, 13 hundreds
- **Hint:** 4 300 − 3 000 = 1 300. 1 300 is 13 hundreds. So the box is 13.

#### `s2-0wtb3r4` · L2 · Spot the structure

- **Question:** Aisha has 2 450 points in a game. She wins 1 000 more points and then 30 more. How many points does she have now?
- **Answer:** 3 480
- **Alts:** 3480, 3 480 point, 3480 point, 3 480 points, 3480 points
- **Hint:** 2 450 + 1 000 = 3 450. 3 450 + 30 = 3 480.

#### `s2-0c9gtjw` · L2 · Spot the structure

- **Question:** In 3 438, how much more is the first 3 worth than the second 3?
- **Answer:** 2 970
- **Alts:** 2970
- **Hint:** The first 3 is in the thousands place: it is worth 3 000. The second 3 is in the tens place: it is worth 30. 3 000 − 30 = 2 970.

#### `s2-09beu2e` · L3 · Guess and check

- **Question:** Use each of the digits 4, 0, 8 and 1 once. What is the largest odd 4-digit number you can make?
- **Options:** A 4 081 (the smallest odd number) · B 8 041 (put 1 last but swapped the 4 and the 0) · C 8 140 (put the 1 in the hundreds place) · **D 8 401** (right) · E 8 410 (the largest number, but it is even)
- **Answer:** D
- **Hint:** An odd number ends in 1, 3, 5, 7 or 9. Here it must end in 1. Put the other digits in order from largest: 8, 4, 0. So the number is 8 401. So the answer is D: 8 401.

#### `s2-1ulzs6u` · L3 · Guess and check

- **Question:** I am a 4-digit number. My hundreds digit is 0. My thousands digit is 3 more than my ones digit. My tens digit is double my ones digit. My digits add up to 15. What number am I?
- **Options:** A 5 042 (tried a ones digit of 2: the digits add up to 11, not 15) · B 6 036 (swapped the tens and ones digits) · **C 6 063** (right) · D 6 603 (put the 0 in the tens place, not the hundreds place) · E 7 084 (tried a ones digit of 4: the digits add up to 19, not 15)
- **Answer:** C
- **Hint:** Try a ones digit. If it is 2: 5, 0, 4, 2 add up to 11. Too small. If it is 3: the thousands digit is 6 and the tens digit is 6. 6 + 0 + 6 + 3 = 15. That works. So the number is 6 063. So the answer is C: 6 063.

#### `s2-01ey4ph` · L3 · Spot the structure

- **Question:** Lena counts on by hundreds: 2 750, 2 850, 2 950, … What is the first number she says that is more than 3 400?
- **Options:** A 3 350 (stopped one count too early) · B 3 400 (not more than 3 400) · **C 3 450** (right) · D 3 500 (rounded to the next hundred instead of counting on) · E 4 450 (added a thousand instead of a hundred)
- **Answer:** C
- **Hint:** Keep adding 100: 3 050, 3 150, 3 250, 3 350, 3 450. 3 350 is less than 3 400, and 3 450 is more. The first number more than 3 400 is 3 450. So the answer is C: 3 450.

#### `s2-1eukrgz` · L3 · Spot the structure

- **Question:** Which of these is NOT the same as 5 300?
- **Options:** **A 5 thousands and 30 hundreds** (right) · B 53 hundreds (this is 5 300) · C 5 thousands and 3 hundreds (this is 5 300) · D 4 thousands and 13 hundreds (this is 5 300 too: 13 hundreds is 1 thousand and 3 hundreds) · E 530 tens (this is 5 300: 530 tens is 5 300 ones)
- **Answer:** A
- **Hint:** Work out each one. 30 hundreds is 3 thousands. So 5 thousands and 30 hundreds is 8 000, not 5 300. Every other choice is 5 300. So the answer is A: 5 thousands and 30 hundreds.

#### `s2-1afdubj` · L3 · Guess and check

- **Question:** A number between 6 000 and 7 000 reads the same forwards and backwards. Its tens digit is 4. What is the number?
- **Options:** A 4 664 (not between 6 000 and 7 000) · B 6 006 (reads the same backwards, but its tens digit is 0) · **C 6 446** (right) · D 6 464 (the digits do not read the same backwards) · E 6 646 (the tens digit is 4, but it does not read the same backwards)
- **Answer:** C
- **Hint:** The thousands digit is 6, so the ones digit is 6 too. The tens digit is 4, so the hundreds digit is 4 too. So the number is 6 446. So the answer is C: 6 446.

#### `s2-0l55ka0` · L3 · List systematically

- **Question:** Four children scored 2 315, 2 153, 2 351 and 2 135 points. Kai has the third-highest score. How many points does Kai have?
- **Options:** A 2 135 (the lowest score) · **B 2 153** (right) · C 2 315 (the second-highest score) · D 2 351 (the highest score) · E 2 513 (mixed up the digits of 2 153)
- **Answer:** B
- **Hint:** Order the scores from highest: 2 351, 2 315, 2 153, 2 135. The third one is 2 153. So the answer is B: 2 153.

### Unit 2 Larger numbers; 10, 100, 1000 times as large (MA2-RN-01, Part B, Year 4)

Summary cards: 10, 100 and 1 000 times as large; Place value to tens of thousands; Renaming numbers.

#### `s2-0nww0r6` · L1 · Spot the structure

- **Question:** What is 10 × 63?
- **Answer:** 630
- **Alts:** (none)
- **Hint:** 10 times as large: each digit moves one place left. 63 becomes 630.

#### `s2-0p5p9yi` · L1 · Spot the structure

- **Question:** What is 100 × 58?
- **Answer:** 5 800
- **Alts:** 5800
- **Hint:** 100 times as large: each digit moves two places left. 58 becomes 5 800.

#### `s2-0tsvia2` · L1 · Spot the structure

- **Question:** What number is 47 thousands, 3 hundreds and 6 ones?
- **Answer:** 47 306
- **Alts:** 47306
- **Hint:** 47 thousands = 47 000. 47 000 + 300 + 6 = 47 306. There are no tens, so the tens digit is 0.

#### `s2-1y7uw5z` · L1 · Spot the structure

- **Question:** What is the value of the digit 5 in 85 412?
- **Answer:** 5 000
- **Alts:** 5000
- **Hint:** In 85 412 the 5 is in the thousands place. So it is worth 5 000.

#### `s2-1p29v2v` · L1 · Spot the structure

- **Question:** How do you write 23 906 in words?
- **Answer:** twenty-three thousand nine hundred and six
- **Alts:** twenty three thousand nine hundred and six, twenty-three thousand nine hundred six, twenty three thousand nine hundred six, twenty-three thousand, nine hundred and six, twenty three thousand, nine hundred and six, twenty-three thousand, nine hundred six, twenty three thousand, nine hundred six
- **Hint:** 23 906 is 23 thousands and 906. Say: twenty-three thousand, then nine hundred and six. So it is twenty-three thousand nine hundred and six.

#### `s2-0016jwp` · L1 · Spot the structure

- **Question:** What is 1 000 × 9?
- **Answer:** 9 000
- **Alts:** 9000
- **Hint:** 1 000 times as large: the 9 moves three places left. 9 becomes 9 000.

#### `s2-0k8rvtg` · L1 · Spot the structure

- **Question:** How many hundreds are in 3 600?
- **Answer:** 36
- **Alts:** 36 hundred, 36 hundreds
- **Hint:** 3 600 is 3 thousands and 6 hundreds. 3 thousands is 30 hundreds. 30 + 6 = 36 hundreds.

#### `s2-0lialdh` · L1 · Spot the structure

- **Question:** What number is 10 000 more than 42 518?
- **Answer:** 52 518
- **Alts:** 52518
- **Hint:** Add 1 to the ten thousands digit: 4 becomes 5. 42 518 + 10 000 = 52 518.

#### `s2-0yamj3i` · L2 · Spot the structure

- **Question:** How many groups of 100 can you make from 52 780?
- **Answer:** 527
- **Alts:** 527 group, 527 groups
- **Hint:** Cover the tens and ones of 52 780: you see 527. So there are 527 whole hundreds (and 80 left over).

#### `s2-0uiur0w` · L2 · Spot the structure

- **Question:** 64 × 100 = ☐ × 10. What number goes in the box?
- **Answer:** 640
- **Alts:** (none)
- **Hint:** 64 × 100 = 6 400. What times 10 is 6 400? 6 400 ÷ 10 = 640. So the box is 640.

#### `s2-0h7tgjm` · L2 · Spot the structure

- **Question:** What number is 1 000 times as large as 34?
- **Answer:** 34 000
- **Alts:** 34000
- **Hint:** 1 000 times as large: each digit moves three places left. 34 becomes 34 000.

#### `s2-1lh7x2m` · L2 · Working backwards

- **Question:** Ten times a number is 7 200. What is the number?
- **Answer:** 720
- **Alts:** (none)
- **Hint:** Undo "times 10" by dividing by 10. 7 200 ÷ 10 = 720.

#### `s2-0acelhg` · L2 · Spot the structure

- **Question:** A shop has 38 boxes of 100 pencils and 6 loose pencils. How many pencils does it have?
- **Answer:** 3 806
- **Alts:** 3806, 3 806 pencil, 3806 pencil, 3 806 pencils, 3806 pencils
- **Hint:** 38 × 100 = 3 800. 3 800 + 6 = 3 806.

#### `s2-19ej6s3` · L2 · Spot the structure

- **Question:** What number is 100 times as large as 405?
- **Answer:** 40 500
- **Alts:** 40500
- **Hint:** 100 times as large: each digit moves two places left. 405 becomes 40 500.

#### `s2-1fiijk8` · L2 · Spot the structure

- **Question:** 60 284 = 60 000 + 200 + ☐. What number goes in the box?
- **Answer:** 84
- **Alts:** (none)
- **Hint:** 60 284 − 60 000 = 284. 284 − 200 = 84. So the box is 84.

#### `s2-0ubvbex` · L2 · Spot the structure

- **Question:** Omar counts his money. He has 4 bundles of $1 000, 7 bundles of $100 and 15 loose $1 coins. How many dollars does he have?
- **Answer:** 4 715
- **Alts:** 4715, 4 715 dollar, 4715 dollar, 4 715 dollars, 4715 dollars
- **Hint:** 4 × $1 000 = $4 000. 7 × $100 = $700. 15 ones is 1 ten and 5 ones. 4 000 + 700 + 15 = 4 715.

#### `s2-1kea1v7` · L3 · Work step by step

- **Question:** Start with 36. Make it 100 times as large, then take away 25. What number do you get?
- **Options:** A 335 (used 10 times as large) · **B 3 575** (right) · C 3 600 (forgot to take away 25) · D 3 625 (added 25 instead of taking it away) · E 35 975 (used 1000 times as large)
- **Answer:** B
- **Hint:** 100 × 36 = 3 600. 3 600 − 25 = 3 575. So the answer is B: 3 575.

#### `s2-0odqzn7` · L3 · Spot the structure

- **Question:** Which number is the same as 46 thousands, 13 hundreds and 2 tens?
- **Options:** A 46 132 (wrote the numbers 46, 13 and 2 one after another) · B 46 320 (used 3 hundreds, not 13 hundreds) · C 47 302 (read 2 tens as 2 ones) · **D 47 320** (right) · E 59 020 (read 13 hundreds as 13 thousands)
- **Answer:** D
- **Hint:** 13 hundreds = 1 300. 2 tens = 20. 46 000 + 1 300 + 20 = 47 320. So the answer is D: 47 320.

#### `s2-1j80hea` · L3 · Spot the structure

- **Question:** How many times as large as 70 is 70 000?
- **Options:** A 3 (counted the zeros that were added, not the times as large) · B 10 (moved the digits only one place) · C 100 (moved the digits only two places) · **D 1 000** (right) · E 10 000 (counted all four zeros in 70 000)
- **Answer:** D
- **Hint:** 70 → 700 is 10 times. 700 → 7 000 is 10 times. 7 000 → 70 000 is 10 times. 10 × 10 × 10 = 1 000. So 70 000 is 1 000 times as large as 70. So the answer is D: 1 000.

#### `s2-1rhyq2p` · L3 · Guess and check

- **Question:** Use each of the digits 5, 0, 2, 8 and 6 once. What is the smallest 5-digit number you can make?
- **Options:** A 2 568 (put the 0 first: that makes a 4-digit number) · **B 20 568** (right) · C 20 586 (swapped the last two digits) · D 25 068 (put the 0 in the hundreds place) · E 86 520 (made the largest number)
- **Answer:** B
- **Hint:** The first digit cannot be 0, so start with the smallest other digit, 2. Then use the rest from smallest: 0, 5, 6, 8. So the number is 20 568. So the answer is B: 20 568.

#### `s2-1ym89h9` · L3 · Working backwards

- **Question:** Jun's number is 10 times as large as Mei's number. Mei's number is 100 times as large as 48. What is Jun's number?
- **Options:** A 158 (added 100 and 10 instead of multiplying) · B 480 (used only 10 times as large) · C 4 800 (found Mei's number, not Jun's) · **D 48 000** (right) · E 480 000 (moved the digits one place too many)
- **Answer:** D
- **Hint:** Mei's number: 100 × 48 = 4 800. Jun's number: 10 × 4 800 = 48 000. So the answer is D: 48 000.

#### `s2-0q5va3i` · L3 · Spot the structure

- **Question:** How many whole thousands are in 305 600?
- **Options:** A 5 (gave only the thousands digit) · B 30 (counted the ten thousands) · **C 305** (right) · D 306 (rounded up: 600 is not a whole thousand) · E 3 056 (counted the hundreds, not the thousands)
- **Answer:** C
- **Hint:** Cover the hundreds, tens and ones of 305 600: you see 305. So there are 305 whole thousands (and 600 left over). So the answer is C: 305.

### Unit 3 Decimals to hundredths (MA2-RN-02, Part B, Year 4)

Summary cards: Tenths and hundredths; Comparing decimals; Decimals on a number line.

#### `s2-0qezrm8` · L1 · Spot the structure

- **Question:** How do you write three tenths as a decimal?
- **Answer:** 0.3
- **Alts:** .3
- **Hint:** Tenths go in the first place after the point. Three tenths = 0.3.

#### `s2-0ehid0v` · L1 · Spot the structure

- **Question:** Write 47 hundredths as a decimal.
- **Answer:** 0.47
- **Alts:** .47
- **Hint:** 47 hundredths is 4 tenths and 7 hundredths. So it is 0.47.

#### `s2-1xnjqla` · L1 · Spot the structure

- **Question:** Write 9/100 as a decimal.
- **Answer:** 0.09
- **Alts:** .09
- **Hint:** 9/100 is 9 hundredths and 0 tenths. The tenths place holds a 0: 0.09.

#### `s2-0roqeyb` · L1 · Spot the structure

- **Question:** What digit is in the hundredths place of 6.28?
- **Answer:** 8
- **Alts:** (none)
- **Hint:** In 6.28: 6 ones, 2 tenths, 8 hundredths. The hundredths digit is 8.

#### `s2-0k5totb` · L1 · Number line

- **Question:** Which is larger, 0.6 or 0.58?
- **Answer:** 0.6
- **Alts:** .6
- **Hint:** Compare the tenths: 0.6 has 6 tenths and 0.58 has 5 tenths. 6 tenths is more, so 0.6 is larger.

#### `s2-0sajv78` · L1 · Number line

- **Question:** The number line goes from 0 to 1 in tenths. What number is at the question mark?
- **Answer:** 0.7
- **Alts:** .7
- **Figure:** number line 0 to 1, step 0.1, "?" at 0.7 (REQUIRED)
- **Hint:** Each gap is one tenth. The question mark is 7 gaps from 0. So it is 0.7.

#### `s2-0tjbkih` · L1 · Spot the structure

- **Question:** One whole is cut into tenths. How many tenths are there?
- **Answer:** 10
- **Alts:** 10 tenth, 10 tenths
- **Hint:** One whole cut into 10 equal parts gives 10 tenths.

#### `s2-1f8lsfi` · L1 · Spot the structure

- **Question:** Write 2 ones and 5 tenths as a decimal.
- **Answer:** 2.5
- **Alts:** (none)
- **Hint:** 2 ones and 5 tenths = 2.5.

#### `s2-1t4hmbe` · L2 · Number line

- **Question:** Put 0.4, 0.38 and 0.08 in order from smallest to largest. Which number is in the middle?
- **Answer:** 0.38
- **Alts:** .38
- **Hint:** Write them with 2 places: 0.40, 0.38, 0.08. In order: 0.08, 0.38, 0.40. The middle number is 0.38.

#### `s2-0hjmhqb` · L2 · Spot the structure

- **Question:** What number is 0.1 more than 2.95?
- **Answer:** 3.05
- **Alts:** (none)
- **Hint:** 0.1 is one tenth. 2.95 has 9 tenths. One more tenth makes 10 tenths, which is 1 more whole. 2.95 + 0.1 = 3.05.

#### `s2-1nupxje` · L2 · Number line

- **Question:** What number is halfway between 1.3 and 1.4?
- **Answer:** 1.35
- **Alts:** (none)
- **Figure:** number line 1.3 to 1.4, step 0.01, "?" at 1.35 (HELPFUL)
- **Hint:** 1.3 = 1.30 and 1.4 = 1.40. There are 10 hundredths between them; halfway is 5 hundredths on. 1.30 + 0.05 = 1.35.

#### `s2-0q41nrn` · L2 · Spot the structure

- **Question:** What is 3 tenths and 7 hundredths as a decimal?
- **Answer:** 0.37
- **Alts:** .37
- **Hint:** 3 tenths go in the first place after the point, 7 hundredths in the second. So it is 0.37.

#### `s2-00h86gf` · L2 · Spot the structure

- **Question:** Write 23/100 + 4/10 as a decimal.
- **Answer:** 0.63
- **Alts:** .63
- **Hint:** 23/100 = 0.23 and 4/10 = 0.4 = 0.40. 0.23 + 0.40 = 0.63.

#### `s2-148x6sj` · L2 · Number line

- **Question:** Zara ran 1.8 km. Kai ran 1.75 km. Who ran further?
- **Answer:** Zara
- **Alts:** Zara ran further
- **Hint:** Write 1.8 as 1.80. 1.80 has 8 tenths; 1.75 has 7 tenths. So 1.8 km is further: Zara ran further.

#### `s2-1kdsbms` · L2 · Spot the structure

- **Question:** How many hundredths are in 0.6?
- **Answer:** 60
- **Alts:** 60 hundredth, 60 hundredths
- **Hint:** 1 tenth = 10 hundredths. 0.6 is 6 tenths = 6 × 10 = 60 hundredths.

#### `s2-0yqhbc0` · L2 · Spot the structure

- **Question:** What decimal is 3 tenths and 12 hundredths?
- **Answer:** 0.42
- **Alts:** .42
- **Hint:** 12 hundredths = 1 tenth and 2 hundredths. So there are 4 tenths and 2 hundredths: 0.42.

#### `s2-0j77ch9` · L3 · Number line

- **Question:** Which number is closest to 2?
- **Options:** A 1.9 (1 tenth from 2) · **B 1.98** (right) · C 2.05 (5 hundredths from 2: further than 1.98) · D 2.12 (more than 1 tenth from 2) · E 2.2 (only looked at the ones digit)
- **Answer:** B
- **Hint:** Find how far each is from 2. 1.98 is 0.02 away, 2.05 is 0.05 away, 1.9 is 0.10 away. 2.12 and 2.2 are further. So 1.98 is closest. So the answer is B: 1.98.

#### `s2-188r88b` · L3 · Number line

- **Question:** Which list is in order from smallest to largest?
- **Options:** A 0.3, 0.4, 0.05, 0.32 (ordered the digits after the point as whole numbers: 3, 4, 5, 32) · B 0.4, 0.32, 0.3, 0.05 (largest to smallest) · C 0.05, 0.3, 0.4, 0.32 (thought a longer decimal is always larger) · D 0.3, 0.32, 0.4, 0.05 (read 0.05 as 5 tenths) · **E 0.05, 0.3, 0.32, 0.4** (right)
- **Answer:** E
- **Hint:** Write each with 2 places: 0.30, 0.05, 0.32, 0.40. Now compare: 0.05 < 0.30 < 0.32 < 0.40. So the order is 0.05, 0.3, 0.32, 0.4. So the answer is E: 0.05, 0.3, 0.32, 0.4.

#### `s2-0ywylhf` · L3 · Spot the structure

- **Question:** Mei's number has 4 tenths and 15 hundredths. What is her number?
- **Options:** A 0.19 (added 4 and 15 as hundredths) · B 0.415 (wrote the digits 4, 1 and 5 one after another) · C 0.45 (used 5 hundredths, not 15 hundredths) · **D 0.55** (right) · E 4.15 (put the tenths in the ones place)
- **Answer:** D
- **Hint:** 15 hundredths = 1 tenth and 5 hundredths. So there are 5 tenths and 5 hundredths. The number is 0.55. So the answer is D: 0.55.

#### `s2-0vv7qw9` · L3 · Draw a diagram

- **Question:** Which decimal is the same as three quarters?
- **Options:** A 3.4 (put 3 in the ones place) · **B 0.75** (right) · C 0.43 (wrote the 4 and the 3 as digits) · D 0.34 (wrote the 3 and the 4 as digits) · E 0.3 (used only the 3)
- **Answer:** B
- **Hint:** One whole is 100 hundredths. One quarter of 100 is 25. So one quarter = 0.25, and three quarters = 3 × 25 = 75 hundredths. That is 0.75. So the answer is B: 0.75.

#### `s2-1i4srd6` · L3 · Number line

- **Question:** The number line goes from 0 to 1 in tenths. Point P is halfway between two ticks. What number is at P?
- **Options:** A 0.56 (swapped the tenths and hundredths) · B 0.6 (gave the tick just before P) · **C 0.65** (right) · D 0.7 (gave the tick just after P) · E 6.5 (forgot the line only goes up to 1)
- **Answer:** C
- **Figure:** number line 0 to 1, step 0.1, P at 0.65 (REQUIRED)
- **Hint:** Each gap is one tenth. P is between 0.6 and 0.7. Halfway between 0.60 and 0.70 is 0.65. So the answer is C: 0.65.

#### `s2-0yksk3y` · L3 · Number line

- **Question:** What number is 1 hundredth less than 3.4?
- **Options:** A 2.4 (took away 1 whole) · B 3.03 (took the 0.01 from the 4 tenths as if they were hundredths) · C 3.3 (took away 1 tenth) · **D 3.39** (right) · E 3.41 (added 1 hundredth)
- **Answer:** D
- **Hint:** 3.4 = 3.40, which is 340 hundredths. 340 − 1 = 339 hundredths = 3.39. So the answer is D: 3.39.

### Unit 4 Strategies to 3 digits; equality (MA2-AR-01, MA2-AR-02, Part A, Year 3)

Summary cards: Split the numbers; The equals sign; Bar models; Counting on to subtract.

#### `s2-0gtyob4` · L1 · Spot the structure

- **Question:** What is 356 + 231?
- **Answer:** 587
- **Alts:** (none)
- **Hint:** 300 + 200 = 500. 50 + 30 = 80. 6 + 1 = 7. 500 + 80 + 7 = 587.

#### `s2-1vug8za` · L1 · Spot the structure

- **Question:** What is 684 − 452?
- **Answer:** 232
- **Alts:** (none)
- **Hint:** 600 − 400 = 200. 80 − 50 = 30. 4 − 2 = 2. 200 + 30 + 2 = 232.

#### `s2-1kzkl7j` · L1 · Spot the structure

- **Question:** What is 247 + 136?
- **Answer:** 383
- **Alts:** (none)
- **Hint:** 200 + 100 = 300. 40 + 30 = 70. 7 + 6 = 13. 300 + 70 + 13 = 383.

#### `s2-0ckc5v5` · L1 · Spot the structure

- **Question:** What is 52 + 39?
- **Answer:** 91
- **Alts:** (none)
- **Hint:** Add 40, then take away 1. 52 + 40 = 92. 92 − 1 = 91.

#### `s2-0gymjxz` · L1 · Bar model

- **Question:** 28 + ☐ = 75. What number goes in the box?
- **Answer:** 47
- **Alts:** (none)
- **Hint:** Count on from 28 to 75. 28 + 2 = 30. 30 + 45 = 75. 2 + 45 = 47.

#### `s2-0346aaz` · L1 · Spot the structure

- **Question:** What is 500 − 120?
- **Answer:** 380
- **Alts:** (none)
- **Hint:** 500 − 100 = 400. 400 − 20 = 380.

#### `s2-1c2oyqe` · L1 · Spot the structure

- **Question:** Is 34 + 25 = 30 + 29 true or false?
- **Answer:** true
- **Alts:** (none)
- **Hint:** Left side: 34 + 25 = 59. Right side: 30 + 29 = 59. Both sides are 59, so it is true.

#### `s2-1mospvw` · L1 · Spot the structure

- **Question:** What is 145 + 55?
- **Answer:** 200
- **Alts:** (none)
- **Hint:** 5 + 5 = 10, so 145 + 55 makes a whole hundred. 145 + 55 = 200.

#### `s2-1nr6fxo` · L2 · Spot the structure

- **Question:** 36 + 28 = ☐ + 30. What number goes in the box?
- **Answer:** 34
- **Alts:** (none)
- **Hint:** Left side: 36 + 28 = 64. So ☐ + 30 = 64. ☐ = 64 − 30 = 34.

#### `s2-1yc8trd` · L2 · Spot the structure

- **Question:** 83 − 47 = 90 − ☐. What number goes in the box?
- **Answer:** 54
- **Alts:** (none)
- **Hint:** Left side: 83 − 47 = 36. So 90 − ☐ = 36. ☐ = 90 − 36 = 54.

#### `s2-0s5yuge` · L2 · Bar model

- **Question:** Tom has 245 marbles. He gives 68 marbles to Ben. How many marbles does Tom have left?
- **Answer:** 177
- **Alts:** 177 marble, 177 marbles
- **Hint:** 245 − 68: take away 70, then add 2 back. 245 − 70 = 175. 175 + 2 = 177.

#### `s2-1ask71e` · L2 · Bar model

- **Question:** A bus has 47 people on it. At a stop, 15 people get off and 28 get on. How many people are on the bus now?
- **Answer:** 60
- **Alts:** 60 person, 60 people
- **Hint:** 47 − 15 = 32. 32 + 28 = 60.

#### `s2-0i62v0j` · L2 · Spot the structure

- **Question:** What is 198 + 247?
- **Answer:** 445
- **Alts:** (none)
- **Hint:** 198 is 2 less than 200. 200 + 247 = 447. 447 − 2 = 445.

#### `s2-04s7p0d` · L2 · Bar model

- **Question:** What number added to 173 makes 400?
- **Answer:** 227
- **Alts:** (none)
- **Hint:** Count on from 173. 173 + 7 = 180. 180 + 20 = 200. 200 + 200 = 400. 7 + 20 + 200 = 227.

#### `s2-1jlb3l1` · L2 · Bar model

- **Question:** Priya read 126 pages on Saturday and 89 pages on Sunday. How many more pages did she read on Saturday?
- **Answer:** 37
- **Alts:** 37 page, 37 pages
- **Hint:** Count on from 89 to 126. 89 + 1 = 90. 90 + 36 = 126. 1 + 36 = 37.

#### `s2-04ag8c6` · L2 · Working backwards

- **Question:** ☐ − 45 = 38. What number goes in the box?
- **Answer:** 83
- **Alts:** (none)
- **Hint:** Undo "take away 45" by adding 45. 38 + 45 = 83.

#### `s2-04xdgkv` · L3 · Bar model

- **Question:** Kai and Lily have 124 cards between them. Kai has 18 cards more than Lily. How many of the cards are Kai's?
- **Options:** A 53 (found Lily's number) · B 62 (halved the total) · **C 71** (right) · D 106 (took 18 from the total and stopped) · E 142 (added 18 to the total and stopped)
- **Answer:** C
- **Hint:** Draw two bars. Kai's bar is 18 longer. Take away the extra: 124 − 18 = 106. Share equally: 106 ÷ 2 = 53. That is Lily. Kai has 53 + 18 = 71. So the answer is C: 71.

#### `s2-1mavxyv` · L3 · Spot the structure

- **Question:** ☐ + 156 = 200 + 89. What number goes in the box?
- **Options:** A 44 (left out the 89) · **B 133** (right) · C 143 (made a ten mistake in 289 − 156) · D 289 (gave the value of the right side) · E 445 (added all three numbers)
- **Answer:** B
- **Hint:** Right side: 200 + 89 = 289. So ☐ + 156 = 289. ☐ = 289 − 156 = 133. So the answer is B: 133.

#### `s2-10qc5ms` · L3 · Bar model

- **Question:** A book has 250 pages. Sam reads 87 pages on Monday and 96 pages on Tuesday. How many pages are left?
- **Options:** **A 67** (right) · B 77 (forgot to regroup a ten) · C 154 (took away only Tuesday) · D 163 (took away only Monday) · E 183 (found the pages Sam read)
- **Answer:** A
- **Hint:** Pages read: 87 + 96 = 183. Pages left: 250 − 183 = 67. So the answer is A: 67.

#### `s2-122uh8c` · L3 · Spot the structure

- **Question:** Which number sentence is true?
- **Options:** A 45 + 38 = 50 + 43 (added 5 to the 45 but did not take 5 off the 38) · B 62 − 17 = 60 − 19 (took 2 off both numbers: 45 is not 41) · C 62 − 17 = 65 − 15 (45 is not 50) · D 45 + 38 = 83 + 5 (wrote the answer, then added 5 more) · **E 45 + 38 = 40 + 43** (right)
- **Answer:** E
- **Hint:** Work out both sides of each. 45 + 38 = 83 and 40 + 43 = 83. They are equal. In every other sentence the two sides are different. So the answer is E: 45 + 38 = 40 + 43.

#### `s2-1w7lgev` · L3 · Bar model

- **Question:** The difference between two numbers is 45. The smaller number is 128. What is the sum of the two numbers?
- **Options:** A 83 (took 45 away from the smaller number) · B 173 (found the larger number and stopped) · C 256 (forgot the difference) · **D 301** (right) · E 346 (added the difference twice)
- **Answer:** D
- **Hint:** The larger number is 128 + 45 = 173. The sum is 128 + 173 = 301. So the answer is D: 301.

#### `s2-1l2hg69` · L3 · Working backwards

- **Question:** I think of a number. I add 64, then I take away 29. I get 100. What was my number?
- **Options:** A 7 (took away both numbers) · B 35 (left out the 100) · **C 65** (right) · D 135 (did the same steps again instead of undoing them) · E 193 (added both numbers)
- **Answer:** C
- **Hint:** Work backwards from 100. Undo "take away 29": 100 + 29 = 129. Undo "add 64": 129 − 64 = 65. So the answer is C: 65.

### Unit 5 Regrouping to 1000+; money (MA2-AR-01, Part B, Year 4)

Summary cards: Regrouping to subtract; Adding large numbers; Money and change; Friendly numbers.

#### `s2-03xg7nl` · L1 · Spot the structure

- **Question:** What is 604 − 279?
- **Answer:** 325
- **Alts:** (none)
- **Hint:** Take away 280, then add 1 back. 604 − 280 = 324. 324 + 1 = 325.

#### `s2-10c1pta` · L1 · Spot the structure

- **Question:** What is 1 465 + 2 378?
- **Answer:** 3 843
- **Alts:** 3843
- **Hint:** Ones: 5 + 8 = 13, carry 1. Tens: 6 + 7 + 1 = 14, carry 1. Hundreds: 4 + 3 + 1 = 8. Thousands: 1 + 2 = 3. So it is 3 843.

#### `s2-0y6pijd` · L1 · Spot the structure

- **Question:** What is $4.50 + $3.25?
- **Answer:** $7.75
- **Alts:** 7.75
- **Hint:** $4 + $3 = $7. 50c + 25c = 75c. So it is $7.75.

#### `s2-1i59t5l` · L1 · Spot the structure

- **Question:** How many 5c coins make $1?
- **Answer:** 20
- **Alts:** 20 coin, 20 coins
- **Hint:** $1 = 100 cents. 100 ÷ 5 = 20 coins.

#### `s2-0ky6594` · L1 · Bar model

- **Question:** What is 2 000 − 1 345?
- **Answer:** 655
- **Alts:** (none)
- **Hint:** Count on from 1 345: + 5 = 1 350, + 50 = 1 400, + 600 = 2 000. 5 + 50 + 600 = 655.

#### `s2-0k5hs56` · L1 · Bar model

- **Question:** Jack pays $10 for a toy that costs $6.40. How much change does he get?
- **Answer:** $3.60
- **Alts:** 3.60
- **Hint:** Count up from $6.40: + 60c = $7, + $3 = $10. Change: $3.60.

#### `s2-1if47nh` · L1 · Spot the structure

- **Question:** What is 738 + 465?
- **Answer:** 1 203
- **Alts:** 1203
- **Hint:** 700 + 400 = 1 100. 30 + 60 = 90. 8 + 5 = 13. 1 100 + 90 + 13 = 1 203.

#### `s2-0xxowrv` · L1 · Spot the structure

- **Question:** Write 245 cents in dollars.
- **Answer:** $2.45
- **Alts:** 2.45
- **Hint:** 100 cents = $1. 245 cents = 2 dollars and 45 cents = $2.45.

#### `s2-1wbjtpo` · L2 · Bar model

- **Question:** Hana has $20. She buys a book for $8.95 and a pen for $2.30. How much change does she get?
- **Answer:** $8.75
- **Alts:** 8.75
- **Hint:** Spent: $8.95 + $2.30 = $11.25. Change: $20 − $11.25 = $8.75.

#### `s2-164oe6b` · L2 · Spot the structure

- **Question:** What is 3 456 + 1 299?
- **Answer:** 4 755
- **Alts:** 4755
- **Hint:** 1 299 is 1 less than 1 300. 3 456 + 1 300 = 4 756. 4 756 − 1 = 4 755.

#### `s2-0fyqtmb` · L2 · Bar model

- **Question:** A school has 1 250 students. 386 go on an excursion. How many students stay at school?
- **Answer:** 864
- **Alts:** 864 student, 864 students
- **Hint:** Count on from 386: + 14 = 400, + 600 = 1 000, + 250 = 1 250. 14 + 600 + 250 = 864.

#### `s2-04vda1z` · L2 · Bar model

- **Question:** Yusuf has $15. He wants a game that costs $23.50. How much more money does he need?
- **Answer:** $8.50
- **Alts:** 8.50
- **Hint:** Count up from $15: + $5 = $20, + $3.50 = $23.50. $5 + $3.50 = $8.50.

#### `s2-1dtmj30` · L2 · Bar model

- **Question:** What is 5 000 − 2 763?
- **Answer:** 2 237
- **Alts:** 2237
- **Hint:** Count on from 2 763: + 7 = 2 770, + 30 = 2 800, + 200 = 3 000, + 2 000 = 5 000. 7 + 30 + 200 + 2 000 = 2 237.

#### `s2-0rk7d8s` · L2 · Spot the structure

- **Question:** A bakery sold 1 478 pies on Saturday and 965 pies on Sunday. How many pies did it sell in the two days?
- **Answer:** 2 443
- **Alts:** 2443, 2 443 pie, 2443 pie, 2 443 pies, 2443 pies
- **Hint:** 1 478 + 1 000 = 2 478. 965 is 35 less than 1 000: 2 478 − 35 = 2 443.

#### `s2-1ajfhg8` · L2 · Spot the structure

- **Question:** Ella buys a sandwich for $5.60 and a juice for $2.85. How much does she spend?
- **Answer:** $8.45
- **Alts:** 8.45
- **Hint:** $5 + $2 = $7. 60c + 85c = 145c = $1.45. $7 + $1.45 = $8.45.

#### `s2-1fzgl2f` · L2 · Bar model

- **Question:** ☐ + 2 750 = 4 000. What number goes in the box?
- **Answer:** 1 250
- **Alts:** 1250
- **Hint:** Count on from 2 750: + 250 = 3 000, + 1 000 = 4 000. 250 + 1 000 = 1 250.

#### `s2-0r3d3qw` · L3 · Bar model

- **Question:** Four numbers in a row, like 6, 7, 8 and 9, add up to 98. What is the largest of the four numbers?
- **Options:** A 27 (counted five numbers in a row) · **B 26** (right) · C 25 (about 98 ÷ 4, the middle) · D 24 (about 98 ÷ 4, the middle) · E 23 (gave the smallest number)
- **Answer:** B
- **Hint:** The four numbers are ☐, ☐ + 1, ☐ + 2 and ☐ + 3. The extra parts add up to 1 + 2 + 3 = 6. 98 − 6 = 92. 92 ÷ 4 = 23, so the numbers are 23, 24, 25 and 26. The largest is 26. So the answer is B: 26.

#### `s2-0k19m2t` · L3 · Bar model

- **Question:** Ruby has $50. She buys 2 shirts that cost $12.95 each and a cap for $8.50. How much money does she have left?
- **Options:** **A $15.60** (right) · B $16.60 (forgot to regroup a dollar) · C $24.10 (forgot the cap) · D $28.55 (paid for only one shirt) · E $41.50 (forgot the shirts)
- **Answer:** A
- **Hint:** Two shirts: $12.95 + $12.95 = $25.90. All three things: $25.90 + $8.50 = $34.40. Left: $50 − $34.40 = $15.60. So the answer is A: $15.60.

#### `s2-03dxlhv` · L3 · Working backwards

- **Question:** Max spent $7.85 and then $4.40. He had $7.75 left. How much money did he have at first?
- **Options:** A $4.50 (took away the money left instead of adding it) · B $12.15 (added back only the second amount) · C $15.60 (added back only the first amount) · D $19 (forgot to carry a dollar from the cents) · **E $20** (right)
- **Answer:** E
- **Hint:** Work backwards: add back what he spent. $7.75 + $4.40 = $12.15. $12.15 + $7.85 = $20. So the answer is E: $20.

#### `s2-06e0sh5` · L3 · Bar model

- **Question:** Cinema tickets cost $8.50 for an adult and $4.75 for a child. How much do 1 adult and 2 children pay?
- **Options:** A $13.25 (paid for only one child) · B $17 (forgot to carry a dollar from the cents) · **C $18** (right) · D $19 (carried a dollar too many) · E $21.75 (paid for 2 adults and 1 child)
- **Answer:** C
- **Hint:** Two children: $4.75 + $4.75 = $9.50. Add the adult: $9.50 + $8.50 = $18. So the answer is C: $18.

#### `s2-02dqqbz` · L3 · Guess and check

- **Question:** One digit is missing: 4☐62 + 1 358 = 6 020. What is the missing digit?
- **Options:** A 2 (used the hundreds digit of the answer) · B 4 (took 2 from 6 in the hundreds) · C 5 (did not carry the 1 from the tens) · **D 6** (right) · E 7 (carried 1 twice)
- **Answer:** D
- **Hint:** 6 020 − 1 358 = 4 662. So 4☐62 is 4 662 and the missing digit is 6. So the answer is D: 6.

#### `s2-16b900c` · L3 · Spot the structure

- **Question:** What is the total cost of $3.95, $2.10 and $4.05?
- **Options:** A $9.10 (forgot to carry a dollar from the cents) · B $10 (left out the 10 cents) · **C $10.10** (right) · D $10.20 (counted the 10 cents twice) · E $11.10 (carried a dollar too many)
- **Answer:** C
- **Hint:** Add the friendly pair first: $3.95 + $4.05 = $8. Then $8 + $2.10 = $10.10. So the answer is C: $10.10.

### Unit 6 Patterns; facts of 2, 4, 5, 10 (MA2-MR-01, Part A, Year 3)

Summary cards: Facts of 2, 4, 5 and 10; Number patterns; Sharing and remainders.

#### `s2-008w9f3` · L1 · Spot the structure

- **Question:** What is 5 × 6?
- **Answer:** 30
- **Alts:** (none)
- **Hint:** 10 × 6 = 60. Half of 60 is 30. So 5 × 6 = 30.

#### `s2-1uymw3o` · L1 · Spot the structure

- **Question:** What is 4 × 8?
- **Answer:** 32
- **Alts:** (none)
- **Hint:** Double 8 = 16. Double 16 = 32. So 4 × 8 = 32.

#### `s2-1vrit3r` · L1 · Spot the structure

- **Question:** What is 2 × 9?
- **Answer:** 18
- **Alts:** (none)
- **Hint:** Double 9 = 18.

#### `s2-18s9pjo` · L1 · Spot the structure

- **Question:** What is 10 × 7?
- **Answer:** 70
- **Alts:** (none)
- **Hint:** 10 × 7: the 7 moves one place left. 10 × 7 = 70.

#### `s2-1yx7bet` · L1 · Spot the structure

- **Question:** What is 40 ÷ 5?
- **Answer:** 8
- **Alts:** (none)
- **Hint:** Think: 5 × ☐ = 40. 5 × 8 = 40, so 40 ÷ 5 = 8.

#### `s2-1sahbdi` · L1 · Spot the structure

- **Question:** What is 24 ÷ 4?
- **Answer:** 6
- **Alts:** (none)
- **Hint:** Think: 4 × ☐ = 24. 4 × 6 = 24, so 24 ÷ 4 = 6.

#### `s2-19c2b6k` · L1 · Spot the structure

- **Question:** What number comes next: 4, 8, 12, 16, ☐?
- **Answer:** 20
- **Alts:** (none)
- **Hint:** The rule is "add 4". 16 + 4 = 20.

#### `s2-01c9u08` · L1 · Spot the structure

- **Question:** What is 20 ÷ 2?
- **Answer:** 10
- **Alts:** (none)
- **Hint:** Half of 20 is 10. So 20 ÷ 2 = 10.

#### `s2-0ogoh2u` · L2 · Spot the structure

- **Question:** What number comes next: 3, 7, 11, 15, ☐?
- **Answer:** 19
- **Alts:** (none)
- **Hint:** Each number is 4 more than the one before. 15 + 4 = 19.

#### `s2-0wu66xs` · L2 · Draw a diagram

- **Question:** Each bike has 2 wheels. How many wheels are on 7 bikes?
- **Answer:** 14
- **Alts:** 14 wheel, 14 wheels
- **Hint:** 7 bikes × 2 wheels. Double 7 = 14.

#### `s2-0gsmecb` · L2 · Draw a diagram

- **Question:** 50 stickers are shared equally among 5 children. How many stickers does each child get?
- **Answer:** 10
- **Alts:** 10 sticker, 10 stickers
- **Hint:** 50 ÷ 5: think 5 × ☐ = 50. 5 × 10 = 50, so each child gets 10.

#### `s2-0krth29` · L2 · Spot the structure

- **Question:** What number comes next: 60, 55, 50, ☐?
- **Answer:** 45
- **Alts:** (none)
- **Hint:** The rule is "take away 5". 50 − 5 = 45.

#### `s2-19lxok1` · L2 · Draw a diagram

- **Question:** Pens come in packs of 4. How many packs make 32 pens?
- **Answer:** 8
- **Alts:** 8 pack, 8 packs
- **Hint:** 32 ÷ 4: think 4 × ☐ = 32. 4 × 8 = 32, so 8 packs.

#### `s2-1c7216g` · L2 · Working backwards

- **Question:** 4 × ☐ = 36. What number goes in the box?
- **Answer:** 9
- **Alts:** (none)
- **Hint:** 36 ÷ 4: double 9 = 18, double 18 = 36. So 4 × 9 = 36 and the box is 9.

#### `s2-17vo54c` · L2 · Spot the structure

- **Question:** The rule is "double the number". The pattern starts 3, 6, 12. What number comes next?
- **Answer:** 24
- **Alts:** (none)
- **Hint:** Double 12 = 24.

#### `s2-1j1e3bo` · L2 · Spot the structure

- **Question:** How many 10c coins make $4?
- **Answer:** 40
- **Alts:** 40 coin, 40 coins
- **Hint:** $1 is ten 10c coins. $4 is 4 × 10 = 40 coins.

#### `s2-0jyo9rs` · L3 · Think about the remainder

- **Question:** Each car can take 5 children. 27 children go on an excursion. What is the smallest number of cars they need?
- **Options:** A 2 (gave the remainder) · B 5 (left out the remainder: 2 children have no car) · **C 6** (right) · D 22 (took away instead of dividing) · E 135 (multiplied instead of dividing)
- **Answer:** C
- **Hint:** 27 ÷ 5 = 5 remainder 2. 5 cars take 25 children. The 2 children left need one more car. So they need 6 cars. So the answer is C: 6.

#### `s2-12c8p58` · L3 · Think about the remainder

- **Question:** A box holds 4 cupcakes. Jack has 35 cupcakes. How many boxes can he fill completely?
- **Options:** A 3 (gave the remainder) · **B 8** (right) · C 9 (counted a box that is not full) · D 31 (took away instead of dividing) · E 140 (multiplied instead of dividing)
- **Answer:** B
- **Hint:** 35 ÷ 4 = 8 remainder 3. 8 boxes are full and 3 cupcakes are left over. So he fills 8 boxes. So the answer is B: 8.

#### `s2-0vosuld` · L3 · Spot the structure

- **Question:** A pattern goes 5, 9, 13, 17, … What is the 10th number in the pattern?
- **Options:** A 21 (stopped at the 5th number) · B 37 (stopped at the 9th number) · C 40 (used 10 × 4 and forgot the start) · **D 41** (right) · E 45 (added 4 ten times instead of nine times)
- **Answer:** D
- **Hint:** The rule is "add 4". From the 1st to the 10th number there are 9 steps. 9 × 4 = 36. 5 + 36 = 41. So the answer is D: 41.

#### `s2-1f8kpad` · L3 · Working backwards

- **Question:** I share my number into 5 equal groups. There are 7 in each group and 3 left over. What is my number?
- **Options:** A 12 (added 5 and 7) · B 15 (added the numbers) · C 32 (took the 3 away) · D 35 (forgot the 3 left over) · **E 38** (right)
- **Answer:** E
- **Hint:** 5 groups of 7 = 35. Add the 3 left over: 35 + 3 = 38. So the answer is E: 38.

#### `s2-1hx6huw` · L3 · Draw a diagram

- **Question:** How many legs do 6 dogs and 5 birds have altogether?
- **Options:** A 44 (gave every animal 4 legs) · **B 34** (right) · C 30 (multiplied 6 by 5) · D 22 (gave every animal 2 legs) · E 11 (counted heads, not legs)
- **Answer:** B
- **Hint:** Dogs: 6 × 4 = 24 legs. Birds: 5 × 2 = 10 legs. 24 + 10 = 34. So the answer is B: 34.

#### `s2-0j58cz1` · L3 · Spot the structure

- **Question:** Shape 1 is made from 4 sticks. Each new shape uses 4 more sticks than the one before. Which shape uses 40 sticks?
- **Options:** A 9 (counted one shape too few) · **B 10** (right) · C 11 (counted one shape too many) · D 36 (took 4 away from 40) · E 160 (multiplied instead of dividing)
- **Answer:** B
- **Hint:** Shape 1 uses 4, shape 2 uses 8, shape 3 uses 12: shape n uses 4 × n sticks. 4 × ☐ = 40, so ☐ = 10. So the answer is B: 10.

### Unit 7 All facts to 10 × 10; division (MA2-MR-01, Part B, Year 4)

Summary cards: Using facts you know; Multiplication and division go together; Working backwards.

#### `s2-053vqht` · L1 · Spot the structure

- **Question:** What is 6 × 7?
- **Answer:** 42
- **Alts:** (none)
- **Hint:** 5 × 7 = 35, and one more 7 is 42.

#### `s2-1hd82h7` · L1 · Spot the structure

- **Question:** What is 9 × 6?
- **Answer:** 54
- **Alts:** (none)
- **Hint:** 10 × 6 = 60, take away one 6. 60 − 6 = 54.

#### `s2-1opavu0` · L1 · Spot the structure

- **Question:** What is 8 × 8?
- **Answer:** 64
- **Alts:** (none)
- **Hint:** 4 × 8 = 32. Double it: 64.

#### `s2-12z82ca` · L1 · Spot the structure

- **Question:** What is 56 ÷ 7?
- **Answer:** 8
- **Alts:** (none)
- **Hint:** Think: 7 × ☐ = 56. 7 × 8 = 56, so 56 ÷ 7 = 8.

#### `s2-18lajv0` · L1 · Spot the structure

- **Question:** What is 81 ÷ 9?
- **Answer:** 9
- **Alts:** (none)
- **Hint:** Think: 9 × ☐ = 81. 9 × 9 = 81, so 81 ÷ 9 = 9.

#### `s2-0x9e5p8` · L1 · Spot the structure

- **Question:** What is 7 × 3?
- **Answer:** 21
- **Alts:** (none)
- **Hint:** 3 × 7 = 7 + 7 + 7 = 21.

#### `s2-1y3gwn0` · L1 · Spot the structure

- **Question:** What is 42 ÷ 6?
- **Answer:** 7
- **Alts:** (none)
- **Hint:** Think: 6 × ☐ = 42. 6 × 7 = 42, so 42 ÷ 6 = 7.

#### `s2-1hdb7z6` · L1 · Spot the structure

- **Question:** What is 9 × 7?
- **Answer:** 63
- **Alts:** (none)
- **Hint:** 10 × 7 = 70, take away one 7. 70 − 7 = 63.

#### `s2-0380wm4` · L2 · Draw a diagram

- **Question:** There are 54 chairs in rows of 9. How many rows are there?
- **Answer:** 6
- **Alts:** 6 row, 6 rows
- **Hint:** 54 ÷ 9: think 9 × ☐ = 54. 9 × 6 = 54, so there are 6 rows.

#### `s2-1hed5wz` · L2 · Draw a diagram

- **Question:** A box has 8 rows of 7 chocolates. Liam eats 5 chocolates. How many are left?
- **Answer:** 51
- **Alts:** 51 chocolate, 51 chocolates
- **Hint:** 8 × 7 = 56. 56 − 5 = 51.

#### `s2-1fkij8s` · L2 · Working backwards

- **Question:** ☐ × 8 = 72. What number goes in the box?
- **Answer:** 9
- **Alts:** (none)
- **Hint:** 72 ÷ 8: think 8 × ☐ = 72. 8 × 9 = 72, so the box is 9.

#### `s2-0anw0ro` · L2 · Draw a diagram

- **Question:** Arjun has 3 bags of 9 apples and 4 loose apples. How many apples does he have?
- **Answer:** 31
- **Alts:** 31 apple, 31 apples
- **Hint:** 3 × 9 = 27. 27 + 4 = 31.

#### `s2-19xf8az` · L2 · Spot the structure

- **Question:** 7 × 9 = 63. Use this fact to find 63 ÷ 9.
- **Answer:** 7
- **Alts:** (none)
- **Hint:** 63 ÷ 9 asks: 9 times what is 63? 7 × 9 = 63, so 63 ÷ 9 = 7.

#### `s2-0bbsgso` · L2 · Draw a diagram

- **Question:** Muffins cost $4 each. How many muffins can you buy with $32?
- **Answer:** 8
- **Alts:** 8 muffin, 8 muffins
- **Hint:** 32 ÷ 4: think 4 × ☐ = 32. 4 × 8 = 32, so you can buy 8 muffins.

#### `s2-09cyacr` · L2 · Spot the structure

- **Question:** A garden has 7 rows of 6 plants and 2 more rows of 6 plants. How many plants are there?
- **Answer:** 54
- **Alts:** 54 plant, 54 plants
- **Hint:** 7 rows + 2 rows = 9 rows of 6. 9 × 6 = 54.

#### `s2-0s9hwii` · L2 · Think about the remainder

- **Question:** 50 marbles are shared equally among 7 children. How many marbles are left over?
- **Answer:** 1
- **Alts:** 1 marble, 1 marbles
- **Hint:** 7 × 7 = 49, and 7 × 8 = 56 is too many. Each child gets 7, using 49 marbles. 50 − 49 = 1 left over.

#### `s2-1h70i08` · L3 · Working backwards

- **Question:** Ella thinks of a number. She multiplies it by 7 and then subtracts 5. The result is 51. What was Ella's number?
- **Options:** A 392 (multiplied by 7 instead of dividing) · B 352 (did the steps forwards again) · C 56 (undid "take away 5" but forgot to divide by 7) · **D 8** (right) · E 7 (divided first and left out the 5)
- **Answer:** D
- **Hint:** Work backwards from 51. Undo "take away 5": 51 + 5 = 56. Undo "multiply by 7": 56 ÷ 7 = 8. So the answer is D: 8.

#### `s2-02t1o77` · L3 · Draw a diagram

- **Question:** Lucas and his 4 friends share 60 stickers equally. How many stickers does each person get?
- **Options:** **A 12** (right) · B 15 (forgot to count Lucas) · C 20 (shared among 3 people) · D 56 (took away 4) · E 300 (multiplied instead of dividing)
- **Answer:** A
- **Hint:** Lucas and 4 friends make 5 people. 60 ÷ 5 = 12. So the answer is A: 12.

#### `s2-08z1o3w` · L3 · Working backwards

- **Question:** A number divided by 8 gives 7, with 3 left over. What is the number?
- **Options:** A 18 (added the numbers) · B 21 (multiplied 7 by 3) · C 53 (took the 3 away) · D 56 (forgot the 3 left over) · **E 59** (right)
- **Answer:** E
- **Hint:** 8 groups of 7 = 56. Add the 3 left over: 56 + 3 = 59. So the answer is E: 59.

#### `s2-0505cb3` · L3 · List systematically

- **Question:** Which number is in both the 6 times table and the 9 times table, and is between 20 and 40?
- **Options:** **A 36** (right) · B 30 (in the 6 times table only) · C 27 (in the 9 times table only) · D 24 (in the 6 times table only) · E 18 (in both tables, but not between 20 and 40)
- **Answer:** A
- **Hint:** 6s between 20 and 40: 24, 30, 36. 9s between 20 and 40: 27, 36. The number in both lists is 36. So the answer is A: 36.

#### `s2-0xmmtes` · L3 · Draw a diagram

- **Question:** A theatre has 9 rows of 8 seats. 65 people sit down. How many seats are empty?
- **Options:** **A 7** (right) · B 8 (gave the seats in one row) · C 15 (used 80 seats instead of 72) · D 72 (gave the number of seats) · E 137 (added the people)
- **Answer:** A
- **Hint:** Seats: 9 × 8 = 72. Empty: 72 − 65 = 7. So the answer is A: 7.

#### `s2-0f292mw` · L3 · Think about the remainder

- **Question:** Eggs come in cartons of 6. A café needs 50 eggs. How many cartons must it buy?
- **Options:** A 2 (gave the remainder) · B 8 (left out the remainder: 2 eggs short) · **C 9** (right) · D 44 (took away instead of dividing) · E 300 (multiplied instead of dividing)
- **Answer:** C
- **Hint:** 50 ÷ 6 = 8 remainder 2. 8 cartons hold 48 eggs, which is 2 short. So the café must buy 9 cartons. So the answer is C: 9.

### Unit 8 Related multiples; missing values (MA2-MR-01, MA2-MR-02, Part B, Year 4)

Summary cards: 3s and 6s; Missing numbers; Scaling up.

#### `s2-1uzrb1l` · L1 · Working backwards

- **Question:** ☐ × 3 = 27. What number goes in the box?
- **Answer:** 9
- **Alts:** (none)
- **Hint:** 27 ÷ 3: think 3 × ☐ = 27. 3 × 9 = 27, so the box is 9.

#### `s2-1qovs1r` · L1 · Working backwards

- **Question:** 6 × ☐ = 48. What number goes in the box?
- **Answer:** 8
- **Alts:** (none)
- **Hint:** 48 ÷ 6: think 6 × ☐ = 48. 6 × 8 = 48, so the box is 8.

#### `s2-08ggpsd` · L1 · Spot the structure

- **Question:** What number comes next: 3, 6, 9, 12, ☐?
- **Answer:** 15
- **Alts:** (none)
- **Hint:** Count by 3s: 12 + 3 = 15.

#### `s2-0ysl795` · L1 · Spot the structure

- **Question:** What number is missing: 6, 12, 18, ☐, 30?
- **Answer:** 24
- **Alts:** (none)
- **Hint:** Count by 6s: 18 + 6 = 24.

#### `s2-0vtrxrh` · L1 · Working backwards

- **Question:** 42 ÷ ☐ = 6. What number goes in the box?
- **Answer:** 7
- **Alts:** (none)
- **Hint:** 6 times what is 42? 6 × 7 = 42, so the box is 7.

#### `s2-1iyl9b4` · L1 · Spot the structure

- **Question:** 4 × 6 = 24. Use this fact to find 8 × 6.
- **Answer:** 48
- **Alts:** (none)
- **Hint:** 8 is double 4, so 8 × 6 is double 24. 24 + 24 = 48.

#### `s2-0qf6pbu` · L1 · Working backwards

- **Question:** ☐ ÷ 3 = 6. What number goes in the box?
- **Answer:** 18
- **Alts:** (none)
- **Hint:** Undo "÷ 3" by multiplying by 3. 6 × 3 = 18.

#### `s2-0ah3bp3` · L1 · Spot the structure

- **Question:** What is the 5th number when you count by 6s: 6, 12, …?
- **Answer:** 30
- **Alts:** (none)
- **Hint:** The 5th number is 5 × 6 = 30.

#### `s2-0yr3qky` · L2 · Spot the structure

- **Question:** 3 × 7 = 21. Use this fact to find 6 × 7.
- **Answer:** 42
- **Alts:** (none)
- **Hint:** 6 is double 3, so 6 × 7 is double 21. 21 + 21 = 42.

#### `s2-1qyhxvq` · L2 · Spot the structure

- **Question:** 6 × 9 = 54. Use this fact to find 12 × 9.
- **Answer:** 108
- **Alts:** (none)
- **Hint:** 12 is double 6, so 12 × 9 is double 54. 54 + 54 = 108.

#### `s2-133ribg` · L2 · Scaling

- **Question:** Apples cost $3 for 4. How much do 16 apples cost?
- **Answer:** $12
- **Alts:** 12, $12.00, 12.00
- **Hint:** 16 apples is 4 groups of 4. 4 × $3 = $12.

#### `s2-1rx33k0` · L2 · Spot the structure

- **Question:** ☐ × 4 = 6 × 6. What number goes in the box?
- **Answer:** 9
- **Alts:** (none)
- **Hint:** Right side: 6 × 6 = 36. ☐ × 4 = 36, so ☐ = 36 ÷ 4 = 9.

#### `s2-1shcciy` · L2 · Spot the structure

- **Question:** 48 ÷ ☐ = 4 × 2. What number goes in the box?
- **Answer:** 6
- **Alts:** (none)
- **Hint:** Right side: 4 × 2 = 8. 48 ÷ ☐ = 8, so ☐ = 48 ÷ 8 = 6.

#### `s2-1bi6kr0` · L2 · Scaling

- **Question:** A recipe uses 3 eggs for 1 cake. How many eggs are needed for 7 cakes?
- **Answer:** 21
- **Alts:** 21 egg, 21 eggs
- **Hint:** 7 cakes × 3 eggs. 7 × 3 = 21.

#### `s2-0qk4ees` · L2 · List systematically

- **Question:** Which number between 50 and 60 is a multiple of both 3 and 6?
- **Answer:** 54
- **Alts:** (none)
- **Hint:** Multiples of 6 between 50 and 60: 54. Every multiple of 6 is a multiple of 3 too. So the number is 54.

#### `s2-0hmip19` · L2 · Working backwards

- **Question:** ☐ − 9 = 3 × 8. What number goes in the box?
- **Answer:** 33
- **Alts:** (none)
- **Hint:** Right side: 3 × 8 = 24. ☐ − 9 = 24, so ☐ = 24 + 9 = 33.

#### `s2-0n3t1h4` · L3 · Scaling

- **Question:** Stickers cost $3 for 5. How much do 20 stickers cost?
- **Options:** A $4 (found the number of packs, not the cost) · **B $12** (right) · C $15 (multiplied 5 by 3) · D $23 (added 20 and 3) · E $60 (paid $3 for each sticker)
- **Answer:** B
- **Hint:** 20 stickers is 4 packs of 5 (20 ÷ 5 = 4). 4 × $3 = $12. So the answer is B: $12.

#### `s2-11m7b51` · L3 · Spot the structure

- **Question:** 6 × 7 = 42. Which of these is also equal to 42?
- **Options:** A 12 × 4 (doubled the 6 but did not halve the 7) · B 2 × 24 (this is 48) · C 3 × 12 (halved the 6 but did not double the 7) · D 6 × 6 (this is 36) · **E 3 × 14** (right)
- **Answer:** E
- **Hint:** Halve one number and double the other: the answer stays the same. Halve 6 → 3, double 7 → 14. 3 × 14 = 42. So the answer is E: 3 × 14.

#### `s2-1kjpdo9` · L3 · Write an equation

- **Question:** A number times 6 is the same as 9 times 4. What is the number?
- **Options:** **A 6** (right) · B 24 (multiplied 6 by 4) · C 30 (took away 6 instead of dividing) · D 36 (found 9 × 4 and stopped) · E 54 (multiplied 9 by 6)
- **Answer:** A
- **Hint:** 9 × 4 = 36. ☐ × 6 = 36, so ☐ = 36 ÷ 6 = 6. So the answer is A: 6.

#### `s2-1m8pogy` · L3 · Bar model

- **Question:** Mia and Leo share 48 cards. For every 1 card Leo gets, Mia gets 3 cards. How many cards does Leo get?
- **Options:** A 45 (took away 3) · B 36 (found Mia's cards) · C 24 (shared into 2 equal parts) · D 16 (shared into 3 parts, not 4) · **E 12** (right)
- **Answer:** E
- **Hint:** Each share is 1 card for Leo and 3 for Mia: 4 cards. 48 ÷ 4 = 12 shares, so Leo gets 12 cards. So the answer is E: 12.

#### `s2-08i0zwp` · L3 · Spot the structure

- **Question:** 8 × ☐ = 7 × 8 + 16. What number goes in the box?
- **Options:** A 72 (gave the value of the right side) · B 23 (added 7 and 16) · C 10 (counted 16 as 3 eights) · **D 9** (right) · E 7 (left out the + 16)
- **Answer:** D
- **Hint:** Right side: 7 × 8 = 56, and 56 + 16 = 72. 8 × ☐ = 72, so ☐ = 72 ÷ 8 = 9. Or think: 16 is 2 eights, so 7 + 2 = 9 eights. So the answer is D: 9.

#### `s2-0saa1zq` · L3 · List systematically

- **Question:** 12 is in both the 3 times table and the 4 times table. What is the next number that is in both?
- **Options:** A 7 (added 3 and 4) · B 12 (gave 12 again) · C 18 (in the 3 times table only) · **D 24** (right) · E 36 (skipped a number)
- **Answer:** D
- **Hint:** 3s after 12: 15, 18, 21, 24. 4s after 12: 16, 20, 24. The first number in both lists is 24. So the answer is D: 24.

### Unit 9 Unit fractions on a number line (MA2-PF-01, Part A, Year 3)

Summary cards: Unit fractions; Comparing unit fractions; Fractions on a number line; A fraction of a group.

#### `s2-1ndfjwv` · L1 · Spot the structure

- **Question:** How many thirds make one whole?
- **Answer:** 3
- **Alts:** 3 third, 3 thirds
- **Hint:** One whole cut into 3 equal parts gives 3 thirds. So 3 thirds make one whole.

#### `s2-0bdar0y` · L1 · Draw a diagram

- **Question:** A pizza is cut into 5 equal slices. What fraction of the pizza is one slice?
- **Answer:** 1/5
- **Alts:** one fifth, one-fifth, a fifth
- **Figure:** fraction circle, 5 equal parts, 1 shaded (HELPFUL)
- **Hint:** There are 5 equal slices. One slice is 1 of 5 equal parts. So it is 1/5 of the pizza.

#### `s2-1rnw19g` · L1 · Number line

- **Question:** The number line goes from 0 to 1 in quarters. What fraction is at the question mark?
- **Answer:** 3/4
- **Alts:** three quarters, three-quarters
- **Figure:** number line 0 to 1, step 1/4, "?" at 3/4 (REQUIRED)
- **Hint:** From 0 to 1 there are 4 equal gaps, so each gap is 1/4. The question mark is 3 gaps from 0. So it is 3/4.

#### `s2-1uetv8q` · L1 · Draw a diagram

- **Question:** Which is larger, 1/2 or 1/4?
- **Answer:** 1/2
- **Alts:** one half, one-half, a half
- **Hint:** Halves: 2 equal parts. Quarters: 4 equal parts of the same whole. Fewer parts are bigger parts. So 1/2 is larger.

#### `s2-0dpotap` · L1 · Draw a diagram

- **Question:** A ribbon is cut into 2 equal pieces. What is each piece called?
- **Answer:** a half
- **Alts:** half, one half, 1/2, one-half
- **Hint:** One whole cut into 2 equal parts gives 2 halves. So each piece is a half.

#### `s2-1p1lu74` · L1 · Spot the structure

- **Question:** How many halves are in 2 wholes?
- **Answer:** 4
- **Alts:** 4 half, 4 halves
- **Hint:** 1 whole is 2 halves. So 2 wholes are 2 × 2 = 4 halves.

#### `s2-09xuws5` · L1 · Draw a diagram

- **Question:** A cake is cut into 3 equal pieces. Ben eats 1 piece. What fraction of the cake does he eat?
- **Answer:** 1/3
- **Alts:** one third, one-third, a third
- **Hint:** There are 3 equal pieces. Ben eats 1 of the 3 pieces. So he eats 1/3 of the cake.

#### `s2-0p0qlhh` · L1 · Draw a diagram

- **Question:** The bar is cut into equal parts. What fraction of the bar is shaded?
- **Answer:** 2/5
- **Alts:** two fifths, two-fifths
- **Figure:** fraction bar, 5 equal parts, 2 shaded (REQUIRED)
- **Hint:** Count the equal parts: there are 5, so each part is 1/5. 2 parts are shaded. So 2/5 of the bar is shaded.

#### `s2-0rs469e` · L2 · Draw a diagram

- **Question:** Which is smaller, 1/3 or 1/4?
- **Answer:** 1/4
- **Alts:** one quarter, one-quarter, a quarter
- **Hint:** Thirds: 3 equal parts. Quarters: 4 equal parts of the same whole. More parts are smaller parts. So 1/4 is smaller.

#### `s2-0c9mwqg` · L2 · Bar model

- **Question:** A rope is 20 m long. It is cut into 4 equal pieces. How long is each piece?
- **Answer:** 5 m
- **Alts:** 5m, 5, 5 metres, 5 meters
- **Hint:** Each piece is 1/4 of the rope. 20 ÷ 4 = 5. So each piece is 5 m long.

#### `s2-0wjtwr3` · L2 · Bar model

- **Question:** There are 30 children in a class. One third of them walk to school. How many children walk to school?
- **Answer:** 10
- **Alts:** 10 child, 10 children
- **Hint:** One third means 1 of 3 equal groups. 30 ÷ 3 = 10. So 10 children walk to school.

#### `s2-0i9nlak` · L2 · Number line

- **Question:** Put 1/2, 1/5 and 1/3 in order from smallest to largest. Which fraction is in the middle?
- **Answer:** 1/3
- **Alts:** one third, one-third, a third
- **Hint:** More parts are smaller parts. Fifths are smallest, then thirds, then halves: 1/5, 1/3, 1/2. The middle one is 1/3.

#### `s2-19jueqi` · L2 · Number line

- **Question:** The number line from 0 to 1 is cut into fifths. What fraction is at point P?
- **Answer:** 3/5
- **Alts:** three fifths, three-fifths
- **Figure:** number line 0 to 1, step 1/5, P at 3/5 (REQUIRED)
- **Hint:** From 0 to 1 there are 5 equal gaps, so each gap is 1/5. P is 3 gaps from 0. So P is at 3/5.

#### `s2-1vi71ye` · L2 · Use the complement

- **Question:** Sam eats 1/4 of a pie. What fraction of the pie is left?
- **Answer:** 3/4
- **Alts:** three quarters, three-quarters
- **Hint:** The whole pie is 4 quarters. Sam eats 1 quarter. 4 − 1 = 3, so 3/4 of the pie is left.

#### `s2-1t2oaed` · L2 · Spot the structure

- **Question:** How many thirds are in 2 wholes?
- **Answer:** 6
- **Alts:** 6 third, 6 thirds
- **Hint:** 1 whole is 3 thirds. So 2 wholes are 2 × 3 = 6 thirds.

#### `s2-0m6udcn` · L2 · Bar model

- **Question:** Lily has 12 stickers. She gives 1/3 of them to Omar. How many stickers does she have left?
- **Answer:** 8
- **Alts:** 8 sticker, 8 stickers
- **Hint:** 1/3 of 12 is 12 ÷ 3 = 4. She gives away 4 stickers. 12 − 4 = 8 stickers left.

#### `s2-1ajxw2g` · L3 · Working backwards

- **Question:** Ella spends 1/3 of her money on a book. The book costs $7. How much money did she have at first?
- **Options:** A $28 (multiplied by 4, as if the book were 1/4) · **B $21** (right) · C $14 (gave the money left after the book) · D $10 (added 3 to 7) · E $7 (gave the cost of the book)
- **Answer:** B
- **Hint:** The book is 1 of 3 equal parts of her money. 1 part = $7, so 3 parts = 3 × $7 = $21. So the answer is B: $21.

#### `s2-1gajwf5` · L3 · Bar model

- **Question:** A cake is cut into 5 equal pieces. Mia eats 1 piece and Ravi eats 2 pieces. What fraction of the cake is left?
- **Options:** **A 2/5** (right) · B 1/2 (thought 2 pieces left means one half) · C 3/5 (gave the fraction eaten) · D 2/3 (compared the pieces left with the pieces eaten) · E 4/5 (took away only Mia's piece)
- **Answer:** A
- **Hint:** The cake is 5 fifths. Mia and Ravi eat 1 + 2 = 3 pieces. 5 − 3 = 2 pieces left, so 2/5 is left. So the answer is A: 2/5.

#### `s2-1dzhl06` · L3 · Number line

- **Question:** A frog jumps from 0 to 1 on a number line in jumps of 1/4. A snail goes from 0 to 1 in jumps of 1/2. How many more jumps does the frog make than the snail?
- **Options:** A 1 (counted the snail's ticks (3), not its jumps) · **B 2** (right) · C 3 (counted the frog's ticks (5), not its jumps) · D 4 (gave the frog's jumps only) · E 6 (added the jumps instead of finding the difference)
- **Answer:** B
- **Hint:** Jumps of 1/4: 4 jumps make 1. Jumps of 1/2: 2 jumps make 1. 4 − 2 = 2 more jumps. So the answer is B: 2.

#### `s2-0mi7irz` · L3 · Bar model

- **Question:** Tom has 15 marbles. 1/5 of them are blue and 1/3 of them are red. The rest are green. How many marbles are green?
- **Options:** A 12 (took away only the blue) · B 10 (took away only the red) · C 8 (gave the blue and red together) · **D 7** (right) · E 2 (found the difference between the red and the blue)
- **Answer:** D
- **Hint:** 1/5 of 15 = 15 ÷ 5 = 3 blue. 1/3 of 15 = 15 ÷ 3 = 5 red. 15 − 3 − 5 = 7 green. So the answer is D: 7.

#### `s2-1h1h0kd` · L3 · Working backwards

- **Question:** Mia walks 1/4 of the way to school, then stops at a shop. She still has 600 m to walk. How far is it from home to school?
- **Options:** A 150 m (found 1/4 of 600) · B 450 m (found 3/4 of 600) · C 750 m (added 1/4 of 600 to 600) · **D 800 m** (right) · E 2 400 m (treated 600 m as 1/4 of the way)
- **Answer:** D
- **Hint:** After 1/4 of the way, 3/4 of the way is left. 3 quarters = 600 m, so 1 quarter = 600 ÷ 3 = 200 m. The whole way is 4 × 200 = 800 m. So the answer is D: 800 m.

#### `s2-1uz9tdq` · L3 · Draw a diagram

- **Question:** A pizza is cut into 8 equal slices. Max eats 1/4 of the pizza. How many slices does he eat?
- **Options:** A 1 (thought one quarter is one slice) · **B 2** (right) · C 4 (thought 1/4 means 4 slices) · D 6 (gave the slices left) · E 12 (added 8 and 4)
- **Answer:** B
- **Hint:** 1/4 means 1 of 4 equal groups. 8 slices in 4 equal groups: 8 ÷ 4 = 2 slices in each. So Max eats 2 slices. So the answer is B: 2.

### Unit 10 Equivalent fractions; fractions above 1 (MA2-PF-01, Part B, Year 4)

Summary cards: Equivalent fractions; Fractions above 1; Fractions past 1 on a number line; Comparing fractions.

#### `s2-0tnk8x8` · L1 · Spot the structure

- **Question:** 1/3 = ☐/6. What number goes in the box?
- **Answer:** 2
- **Alts:** (none)
- **Hint:** Thirds cut in half make sixths. So 1 third is 2 sixths: 1/3 = 2/6. The box is 2.

#### `s2-1kwxy1x` · L1 · Spot the structure

- **Question:** How many eighths make one whole?
- **Answer:** 8
- **Alts:** 8 eighth, 8 eighths
- **Hint:** One whole cut into 8 equal parts gives 8 eighths.

#### `s2-1r1htd5` · L1 · Use the same-size whole

- **Question:** Mia has 5 quarters of an orange. Write this as a mixed number of oranges.
- **Answer:** 1 1/4
- **Alts:** (none)
- **Hint:** 4 quarters make 1 whole orange. 5 quarters = 1 whole and 1 quarter. So it is 1 1/4 oranges.

#### `s2-18e60r6` · L1 · Number line

- **Question:** Which is larger, 3/10 or 7/10?
- **Answer:** 7/10
- **Alts:** seven tenths, seven-tenths
- **Hint:** Both are tenths. 7 tenths is more than 3 tenths. So 7/10 is larger.

#### `s2-1ofmstk` · L1 · Spot the structure

- **Question:** 2/5 = ☐/10. What number goes in the box?
- **Answer:** 4
- **Alts:** (none)
- **Hint:** Fifths cut in half make tenths. Each fifth is 2 tenths, so 2 fifths are 4 tenths. 2/5 = 4/10, so the box is 4.

#### `s2-0pqjedp` · L1 · Spot the structure

- **Question:** How many halves are in 3 1/2?
- **Answer:** 7
- **Alts:** 7 half, 7 halves
- **Hint:** Each whole is 2 halves, so 3 wholes are 6 halves. Add the extra half: 6 + 1 = 7 halves.

#### `s2-1268n6x` · L1 · Number line

- **Question:** The number line goes from 0 to 2 in quarters. What number is at the question mark? Write it as a mixed number.
- **Answer:** 1 3/4
- **Alts:** (none)
- **Figure:** number line 0 to 2, step 1/4, "?" at 1 3/4 (REQUIRED)
- **Hint:** Each gap is 1/4. The question mark is 3 gaps after 1. So it is 1 3/4.

#### `s2-19pxtgc` · L1 · Spot the structure

- **Question:** 2 = ☐/3. What number goes in the box?
- **Answer:** 6
- **Alts:** (none)
- **Hint:** 1 whole is 3 thirds. So 2 wholes are 2 × 3 = 6 thirds: 2 = 6/3. The box is 6.

#### `s2-1yixxrm` · L2 · Use the same-size whole

- **Question:** A cake is cut into 10 equal pieces. Ruby eats 3/10 of it and Jack eats 2/10. What fraction of the cake is left?
- **Answer:** 1/2
- **Alts:** one half, one-half, a half
- **Hint:** The whole cake is 10/10. They eat 3/10 + 2/10 = 5/10. 10/10 − 5/10 = 5/10 left, which is the same as 1/2.

#### `s2-11jiqqy` · L2 · Use the same-size whole

- **Question:** Which is larger, 3/4 or 5/8?
- **Answer:** 3/4
- **Alts:** three quarters, three-quarters
- **Hint:** Change the quarters into eighths: 3/4 = 6/8. 6/8 is more than 5/8. So 3/4 is larger.

#### `s2-042d0mj` · L2 · Use the same-size whole

- **Question:** Hana has 11 quarters of a pizza. How many whole pizzas and quarters is that? Write it as a mixed number.
- **Answer:** 2 3/4
- **Alts:** (none)
- **Hint:** 4 quarters make 1 whole, so 8 quarters make 2 wholes. 11 − 8 = 3 quarters left over. So it is 2 3/4 pizzas.

#### `s2-19zps4e` · L2 · Spot the structure

- **Question:** How many thirds are in 2 1/3?
- **Answer:** 7
- **Alts:** 7 third, 7 thirds
- **Hint:** Each whole is 3 thirds, so 2 wholes are 6 thirds. Add the extra third: 6 + 1 = 7 thirds.

#### `s2-1dfgiwx` · L2 · Number line

- **Question:** Zara ran 7/4 km. Tom ran 1 1/2 km. Who ran further?
- **Answer:** Zara
- **Alts:** Zara ran further
- **Hint:** Write both in quarters: 7/4 km, and 1 1/2 = 6/4 km. 7/4 is more than 6/4. So Zara ran further.

#### `s2-0zdxn3e` · L2 · Number line

- **Question:** The number line goes from 0 to 2 in thirds. What number is at point P? Write it as a mixed number.
- **Answer:** 1 2/3
- **Alts:** (none)
- **Figure:** number line 0 to 2, step 1/3, P at 1 2/3 (REQUIRED)
- **Hint:** Each gap is 1/3. P is 2 gaps after 1. So P is at 1 2/3.

#### `s2-0d11gso` · L2 · Spot the structure

- **Question:** 2/3 = ☐/12. What number goes in the box?
- **Answer:** 8
- **Alts:** (none)
- **Hint:** 3 × 4 = 12, so each third is 4 twelfths. 2 thirds are 2 × 4 = 8 twelfths. The box is 8.

#### `s2-0bxxfc2` · L2 · Spot the structure

- **Question:** How many tenths are in 2 3/10?
- **Answer:** 23
- **Alts:** 23 tenth, 23 tenths
- **Hint:** Each whole is 10 tenths, so 2 wholes are 20 tenths. Add 3 tenths: 20 + 3 = 23 tenths.

#### `s2-0w9vmhw` · L3 · Use the same-size whole

- **Question:** Kai and Lena have pizzas of the same size. Kai cuts his into 8 equal slices and eats 3 of them. Lena cuts hers into 4 equal slices and eats 1. How much more pizza does Kai eat than Lena?
- **Options:** A 2/4 (took the top and bottom numbers away: (3 − 1)/(8 − 4)) · B 1/4 (gave how much Lena ate) · C 2 slices (compared slices of different sizes: 3 − 1) · D 5/8 (added the two amounts) · **E 1/8** (right)
- **Answer:** E
- **Hint:** Change Lena's quarter into eighths: 1/4 = 2/8. Kai eats 3/8 and Lena eats 2/8. 3/8 − 2/8 = 1/8. So the answer is E: 1/8.

#### `s2-1r1wzbu` · L3 · Spot the structure

- **Question:** Which fraction is NOT the same as 1/2?
- **Options:** **A 3/5** (right) · B 2/4 (did not see that 2 is half of 4) · C 3/6 (did not see that 3 is half of 6) · D 4/8 (did not see that 4 is half of 8) · E 5/10 (did not see that 5 is half of 10)
- **Answer:** A
- **Hint:** A fraction is the same as 1/2 when its top number is half of its bottom number. 2/4, 3/6, 4/8 and 5/10 all are. 3 is not half of 5, so 3/5 is not the same as 1/2. So the answer is A: 3/5.

#### `s2-0w6cq3d` · L3 · Use the same-size whole

- **Question:** A rope is 3 m long. It is cut into pieces that are each 1/4 m long. How many pieces are there?
- **Options:** A 3/4 (found 1/4 of 3) · B 4 (counted the pieces in 1 m only) · C 7 (added 3 and 4) · D 11 (counted the cuts, not the pieces) · **E 12** (right)
- **Answer:** E
- **Hint:** Each metre makes 4 quarter-metre pieces. 3 metres make 3 × 4 = 12 pieces. So the answer is E: 12.

#### `s2-1sjnjsa` · L3 · Number line

- **Question:** Which number is between 1 1/4 and 1 3/4?
- **Options:** A 1/2 (forgot the whole number 1) · B 1 1/8 (thought 1/8 is more than 1/4) · C 1 1/4 (chose one of the two ends) · **D 1 1/2** (right) · E 1 4/5 (thought 4/5 is less than 3/4)
- **Answer:** D
- **Hint:** In quarters: 1 1/4, then 1 2/4, then 1 3/4. 1 2/4 is the same as 1 1/2. So 1 1/2 is between them. So the answer is D: 1 1/2.

#### `s2-04iw3hf` · L3 · Use the same-size whole

- **Question:** Jun has 2 1/2 pizzas. He cuts every pizza into quarters. How many quarters does he have?
- **Options:** A 12 (counted 3 whole pizzas) · **B 10** (right) · C 9 (counted the half pizza as 1 quarter) · D 8 (forgot the half pizza) · E 5 (counted halves, not quarters)
- **Answer:** B
- **Hint:** Each whole pizza is 4 quarters: 2 × 4 = 8. Half a pizza is 2 quarters. 8 + 2 = 10 quarters. So the answer is B: 10.

#### `s2-09t1ocf` · L3 · Number line

- **Question:** Which list of fractions is in order from smallest to largest?
- **Options:** **A 3/8, 1/2, 5/8, 3/4** (right) · B 1/2, 3/4, 3/8, 5/8 (thought a bigger bottom number means a bigger fraction) · C 3/4, 5/8, 1/2, 3/8 (largest to smallest) · D 1/2, 3/8, 5/8, 3/4 (thought 3/8 is larger than 1/2 because 3 is larger than 1) · E 3/8, 5/8, 1/2, 3/4 (put the eighths first, then the other fractions)
- **Answer:** A
- **Hint:** Change them all into eighths: 3/4 = 6/8, 3/8, 1/2 = 4/8, 5/8. In order: 3/8, 4/8, 5/8, 6/8. So the order is 3/8, 1/2, 5/8, 3/4. So the answer is A: 3/8, 1/2, 5/8, 3/4.

### Unit 11 Length (MA2-GM-02, Part A/B, Years 3–4)

Summary cards: Metres, centimetres and millimetres; Changing metres to centimetres; Centimetres and millimetres; Comparing lengths; Reading a ruler.

#### `s2-18z8rv6` · L1 · Convert units first

- **Question:** How many centimetres are in 1 metre?
- **Answer:** 100 cm
- **Alts:** 100cm, 100, 100 centimetres, 100 centimeters
- **Hint:** 1 metre is 100 centimetres. So 1 m = 100 cm.

#### `s2-1xqqlbj` · L1 · Convert units first

- **Question:** How many millimetres are in 1 centimetre?
- **Answer:** 10 mm
- **Alts:** 10mm, 10, 10 millimetres, 10 millimeters
- **Hint:** 1 centimetre is 10 millimetres. So 1 cm = 10 mm.

#### `s2-0g79z91` · L1 · Convert units first

- **Question:** Write 3 m in centimetres.
- **Answer:** 300 cm
- **Alts:** 300cm, 300, 300 centimetres, 300 centimeters
- **Hint:** 1 m = 100 cm. 3 m = 3 × 100 = 300 cm.

#### `s2-0vb1dfb` · L1 · Convert units first

- **Question:** Write 2.5 m in centimetres.
- **Answer:** 250 cm
- **Alts:** 250cm, 250, 250 centimetres, 250 centimeters
- **Hint:** 2 m = 200 cm and half a metre = 50 cm. 200 + 50 = 250 cm.

#### `s2-1mmxhmx` · L1 · Convert units first

- **Question:** Write 40 mm in centimetres.
- **Answer:** 4 cm
- **Alts:** 4cm, 4, 4 centimetres, 4 centimeters
- **Hint:** 10 mm = 1 cm. 40 ÷ 10 = 4, so 40 mm = 4 cm.

#### `s2-1fyf3s6` · L1 · Convert units first

- **Question:** Which unit would you use to measure the length of a football field: mm, cm or m?
- **Answer:** m
- **Alts:** metres, metre
- **Hint:** A football field is very long. Millimetres and centimetres are too small. Use metres (m).

#### `s2-023l91f` · L1 · Read the scale

- **Question:** How much longer is the pencil than the crayon?
- **Answer:** 3 cm
- **Alts:** 3cm, 3, 3 centimetres, 3 centimeters
- **Figure:** ruler 0 to 10 cm; Pencil from 0 to 8 cm, Crayon from 0 to 5 cm (REQUIRED)
- **Hint:** Both start at 0 on the ruler. The pencil ends at 8 cm and the crayon ends at 5 cm. 8 − 5 = 3 cm longer.

#### `s2-0vbn7n0` · L1 · Read the scale

- **Question:** How long is the leaf, in centimetres?
- **Answer:** 6 cm
- **Alts:** 6cm, 6, 6 centimetres, 6 centimeters
- **Figure:** ruler 0 to 10 cm; Leaf from 0 to 6 cm (REQUIRED)
- **Hint:** The leaf starts at 0. Its other end is at 6 on the ruler. So the leaf is 6 cm long.

#### `s2-058mgp2` · L2 · Convert units first

- **Question:** Which is longest: 1.4 m, 145 cm or 1 m 38 cm?
- **Answer:** 145 cm
- **Alts:** 145cm, 145 centimetres, 145
- **Hint:** Change them all to centimetres. 1.4 m = 140 cm and 1 m 38 cm = 138 cm. 145 cm is the longest.

#### `s2-1w6d8o1` · L2 · Convert units first

- **Question:** A rope is 2 m long. Sam cuts off 65 cm. How much rope is left, in centimetres?
- **Answer:** 135 cm
- **Alts:** 135cm, 135, 135 centimetres, 135 centimeters
- **Hint:** 2 m = 200 cm. 200 − 65 = 135. So 135 cm is left.

#### `s2-0s4kgao` · L2 · Convert units first

- **Question:** Mia's ribbon is 1 m 20 cm long. Ravi's ribbon is 85 cm long. How much longer is Mia's ribbon, in centimetres?
- **Answer:** 35 cm
- **Alts:** 35cm, 35, 35 centimetres, 35 centimeters
- **Hint:** 1 m 20 cm = 120 cm. 120 − 85 = 35. Mia's ribbon is 35 cm longer.

#### `s2-01cz5hr` · L2 · Convert units first

- **Question:** Write 1 m 6 cm in centimetres.
- **Answer:** 106 cm
- **Alts:** 106cm, 106, 106 centimetres, 106 centimeters
- **Hint:** 1 m = 100 cm. 100 + 6 = 106, so 1 m 6 cm = 106 cm. It is not 160 cm: 6 cm is not 60 cm.

#### `s2-01fb989` · L2 · Convert units first

- **Question:** A snail crawls 8 mm every minute. How far does it crawl in 5 minutes? Give your answer in centimetres.
- **Answer:** 4 cm
- **Alts:** 4cm, 4, 4 centimetres, 4 centimeters
- **Hint:** 8 × 5 = 40 mm. 10 mm = 1 cm, so 40 mm = 4 cm.

#### `s2-1hwg8ef` · L2 · Convert units first

- **Question:** Write 245 cm in metres.
- **Answer:** 2.45 m
- **Alts:** 2.45m, 2.45, 2.45 metres, 2.45 meters, 2 m 45 cm, 2m 45cm, 2 metres 45 centimetres, 2 meters 45 centimeters
- **Hint:** 200 cm = 2 m and 45 cm = 0.45 m. So 245 cm = 2.45 m.

#### `s2-0u70tnk` · L2 · Read the scale

- **Question:** How long is the eraser, in millimetres?
- **Answer:** 45 mm
- **Alts:** 45mm, 45, 45 millimetres, 45 millimeters
- **Figure:** ruler 0 to 10 cm with mm marks; Eraser from 2 to 6.5 cm (REQUIRED)
- **Hint:** The eraser does not start at 0: it starts at 2 cm. It ends at 6.5 cm, and 6.5 − 2 = 4.5 cm. 4.5 cm = 4.5 × 10 = 45 mm.

#### `s2-0268hjs` · L2 · Convert units first

- **Question:** A path is 9 m long. Each tile is 50 cm long. How many tiles fit along the path, end to end?
- **Answer:** 18
- **Alts:** 18 tile, 18 tiles
- **Hint:** 9 m = 900 cm. 900 ÷ 50 = 18. So 18 tiles fit.

#### `s2-1lmzf7b` · L3 · Convert units first

- **Question:** Ella has a ribbon 2 m 40 cm long. Each bookmark needs 30 cm of ribbon. How many bookmarks can she make?
- **Options:** A 6 (used only the 2 m (200 ÷ 30 is 6 with some left over)) · B 7 (gave the number of cuts, not pieces) · **C 8** (right) · D 24 (divided by 10, not 30) · E 80 (divided by 3, not 30)
- **Answer:** C
- **Hint:** 2 m 40 cm = 240 cm. 240 ÷ 30 = 8. So she can make 8 bookmarks. So the answer is C: 8.

#### `s2-08d995h` · L3 · Convert units first

- **Question:** Which length is the longest?
- **Options:** A 1 m 58 cm (thought 58 cm is more than 0.6 m because 58 is more than 6) · B 1 500 mm (chose the biggest number without changing the units) · C 1.09 m (read 1.09 m as 1 m 90 cm) · D 145 cm (thought 145 is more than 1.6, so 145 cm is longer) · **E 1.6 m** (right)
- **Answer:** E
- **Hint:** Change each one to centimetres: 158 cm, 160 cm, 1 500 mm = 150 cm, 109 cm and 145 cm. 160 cm is the longest. So 1.6 m is the longest. So the answer is E: 1.6 m.

#### `s2-1290j4b` · L3 · Work step by step

- **Question:** Lucas has a stick 1 m long. He cuts off 3 pieces that are each 18 cm long. How long is the stick now?
- **Options:** **A 46 cm** (right) · B 54 cm (gave the length cut off) · C 64 cm (cut off only 2 pieces) · D 82 cm (cut off only 1 piece) · E 946 cm (used 1 m = 1 000 cm)
- **Answer:** A
- **Hint:** 3 pieces: 3 × 18 = 54 cm. 1 m = 100 cm. 100 − 54 = 46 cm. So the answer is A: 46 cm.

#### `s2-1vljzm7` · L3 · Convert units first

- **Question:** A caterpillar is 35 mm long. A worm is 4 times as long. How long is the worm, in centimetres?
- **Options:** A 1.4 cm (divided by 100, not 10) · B 3.9 cm (added 4, then changed to centimetres) · **C 14 cm** (right) · D 39 cm (added 4) · E 140 cm (gave millimetres, not centimetres)
- **Answer:** C
- **Hint:** 4 × 35 = 140 mm. 10 mm = 1 cm, so 140 mm = 14 cm. So the answer is C: 14 cm.

#### `s2-1wcbs4v` · L3 · Convert units first

- **Question:** A tree is 4 m tall. A bush is 85 cm tall. How much taller is the tree, in centimetres?
- **Options:** A 15 cm (took 85 cm from 1 m, not 4 m) · B 81 cm (took 4 from 85 without changing the units) · C 300 cm (rounded the bush up to 1 m) · **D 315 cm** (right) · E 485 cm (took the smaller digit from the larger in each column)
- **Answer:** D
- **Hint:** 4 m = 400 cm. 400 − 85 = 315. The tree is 315 cm taller. So the answer is D: 315 cm.

#### `s2-007hqw5` · L3 · Draw a diagram

- **Question:** Posts are put 2 m apart along a fence 10 m long. There is a post at each end. How many posts are there?
- **Options:** A 4 (forgot both end posts) · B 5 (forgot the post at one end) · **C 6** (right) · D 10 (put a post every metre) · E 20 (multiplied 10 by 2)
- **Answer:** C
- **Hint:** Draw it: posts at 0, 2, 4, 6, 8 and 10 m. 10 ÷ 2 = 5 gaps, and there is one more post than gaps. 5 + 1 = 6 posts. So the answer is C: 6.

### Unit 12 Position on grid maps (MA2-GM-01, Part B, Year 4)

Summary cards: Grid references; Directions; Quarter and half turns; Routes.

#### `s2-0h03l0y` · L1 · Draw a diagram

- **Question:** On the grid map, which square is 3 squares to the right of the tree?
- **Answer:** E4
- **Alts:** (none)
- **Figure:** grid map, columns A–F, rows 1–5; Tree in B4 (REQUIRED)
- **Hint:** The tree is in B4. Move 3 letters along: C, D, E. The row stays 4. So it is E4.

#### `s2-179iqce` · L1 · Draw a diagram

- **Question:** Which square is 3 squares up from D1?
- **Answer:** D4
- **Alts:** (none)
- **Hint:** Going up, the letter stays D. The row goes 1 → 2 → 3 → 4. So it is D4.

#### `s2-0l9sl4f` · L1 · Count in layers / Visualise

- **Question:** You face north and make a half turn. Which way do you face now?
- **Answer:** south
- **Alts:** S
- **Hint:** A half turn faces the opposite way. The opposite of north is south.

#### `s2-1jv4kcm` · L1 · Count in layers / Visualise

- **Question:** You face east and make a quarter turn anticlockwise. Which way do you face now?
- **Answer:** north
- **Alts:** N
- **Hint:** Anticlockwise from east goes back towards north. One quarter turn anticlockwise from east faces north.

#### `s2-19kgpoe` · L1 · Draw a diagram

- **Question:** In a grid reference like C5, does the letter tell you the column or the row?
- **Answer:** column
- **Alts:** the column
- **Hint:** The letter is first: it tells you the column. The number tells you the row.

#### `s2-1do1ach` · L1 · Draw a diagram

- **Question:** Follow the route on the grid map from the ring to the arrow. How many squares does it move to the right altogether?
- **Answer:** 5
- **Alts:** 5 square, 5 squares
- **Figure:** grid map, columns A–F, rows 1–4; route A1 → D1 → D3 → F3 (REQUIRED)
- **Hint:** Look at the parts that go right. A1 to D1 is 3 squares right; D3 to F3 is 2 squares right. 3 + 2 = 5 squares.

#### `s2-061kv9r` · L1 · Draw a diagram

- **Question:** Which square is 1 square left and 1 square down from C3?
- **Answer:** B2
- **Alts:** (none)
- **Hint:** 1 left: C becomes B. 1 down: 3 becomes 2. So it is B2.

#### `s2-0y3f5j9` · L1 · Count in layers / Visualise

- **Question:** Which direction is opposite west?
- **Answer:** east
- **Alts:** E
- **Hint:** West is to the left; the opposite way is to the right. That is east.

#### `s2-1yiuhvt` · L2 · Draw a diagram

- **Question:** A robot is in square E5. It moves 2 squares left and then 3 squares down. Which square is it in now?
- **Answer:** C2
- **Alts:** (none)
- **Figure:** grid map, columns A–F, rows 1–5; Robot in E5 (HELPFUL)
- **Hint:** 2 left: E → D → C. 3 down: 5 → 4 → 3 → 2. So the robot is in C2.

#### `s2-01p3ejd` · L2 · Count in layers / Visualise

- **Question:** You face south. You make a quarter turn clockwise, then another quarter turn clockwise. Which way do you face now?
- **Answer:** north
- **Alts:** N
- **Hint:** South → west is one quarter turn clockwise. West → north is the second. So you face north.

#### `s2-1m29nvk` · L2 · Draw a diagram

- **Question:** The route goes from home to school. How many squares long is the route?
- **Answer:** 7
- **Alts:** 7 square, 7 squares
- **Figure:** grid map, columns A–F, rows 1–4; Home in A1, School in E4; route A1 → A3 → E3 → E4 (REQUIRED)
- **Hint:** Count each straight part: up 2, right 4, up 1. 2 + 4 + 1 = 7 squares.

#### `s2-1snxm8j` · L2 · Draw a diagram

- **Question:** Which square is 1 square up and 1 square to the right of C2?
- **Answer:** D3
- **Alts:** (none)
- **Hint:** 1 right: C becomes D. 1 up: 2 becomes 3. So it is D3.

#### `s2-008y9ok` · L2 · Draw a diagram

- **Question:** On a grid map, north is up. Mia walks from C4 to C1. Which direction does she walk?
- **Answer:** south
- **Alts:** S
- **Hint:** The letter stays C, so she walks along a column. The row goes down from 4 to 1. Down the map is south.

#### `s2-1wypxz8` · L2 · Count in layers / Visualise

- **Question:** You face north. You make three quarter turns anticlockwise. Which way do you face now?
- **Answer:** east
- **Alts:** E
- **Hint:** Anticlockwise from north: west, then south, then east. So you face east.

#### `s2-0s0c73t` · L2 · Spot the structure

- **Question:** A grid map has columns A to F and rows 1 to 5. How many squares does it have?
- **Answer:** 30
- **Alts:** 30 square, 30 squares
- **Hint:** A to F is 6 columns. There are 5 rows. 6 × 5 = 30 squares.

#### `s2-1iawqyh` · L2 · Draw a diagram

- **Question:** The library is in D2. The pool is 3 squares left and 2 squares up from the library. Which square is the pool in?
- **Answer:** A4
- **Alts:** (none)
- **Hint:** 3 left: D → C → B → A. 2 up: 2 → 3 → 4. So the pool is in A4.

#### `s2-0akkvqe` · L3 · Count in layers / Visualise

- **Question:** You face west. You make a half turn, then a quarter turn anticlockwise. Which way do you face now?
- **Options:** A South (turned the quarter turn clockwise instead of anticlockwise) · B East (stopped after the half turn) · C West (thought a half turn brings you back to the start) · D North-west (made only half of the quarter turn) · **E North** (right)
- **Answer:** E
- **Hint:** A half turn from west faces east. A quarter turn anticlockwise from east faces north. So you face north. So the answer is E: North.

#### `s2-1vcabpr` · L3 · Draw a diagram

- **Question:** Kai walks from his home to the park. He moves only right or up, one square at a time. What is the smallest number of squares he moves?
- **Options:** A 3 (counted only the moves up) · B 4 (counted only the moves right) · **C 7** (right) · D 8 (counted the start square as well) · E 12 (multiplied the moves right by the moves up)
- **Answer:** C
- **Figure:** grid map, columns A–F, rows 1–5; Home in A1, Park in E4; compass (REQUIRED)
- **Hint:** Home is in A1 and the park is in E4. Right: A to E is 4 squares. Up: 1 to 4 is 3 squares. 4 + 3 = 7 squares. So the answer is C: 7.

#### `s2-03e5yxj` · L3 · Draw a diagram

- **Question:** On a treasure map you start in B2. You go 3 squares north, then 2 squares east, then 1 square south. Which square are you in?
- **Options:** **A D4** (right) · B D5 (missed the last move south) · C E3 (mixed up north and east) · D D6 (went 1 square north at the end, not south) · E C3 (counted the start square as one of the moves each time)
- **Answer:** A
- **Figure:** grid map, columns A–F, rows 1–6; Start in B2; compass (HELPFUL)
- **Hint:** North is up: B2 → B5. East is right: B5 → D5. South is down: D5 → D4. So the answer is A: D4.

#### `s2-0l5uap8` · L3 · Count in layers / Visualise

- **Question:** You face east. Which turn makes you face west?
- **Options:** A a quarter turn clockwise (a quarter turn clockwise from east faces south) · B a quarter turn anticlockwise (a quarter turn anticlockwise from east faces north) · C a full turn (a full turn brings you back to east) · D three quarter turns clockwise (three quarter turns clockwise from east face north) · **E a half turn** (right)
- **Answer:** E
- **Hint:** West is the opposite way to east. To face the opposite way, make a half turn. So the answer is E: a half turn.

#### `s2-1km96ui` · L3 · List systematically

- **Question:** A grid map has columns A to H and rows 1 to 6. How many squares are in column C or in row 2 (or in both)?
- **Options:** A 6 (counted only column C) · B 8 (counted only row 2) · **C 13** (right) · D 14 (counted square C2 twice) · E 48 (counted every square on the map)
- **Answer:** C
- **Hint:** Column C has 6 squares (rows 1 to 6). Row 2 has 8 squares (A to H). C2 is in both, so count it once: 6 + 8 − 1 = 13. So the answer is C: 13.

#### `s2-184pyp2` · L3 · Draw a diagram

- **Question:** Ruby starts in A1, facing north. She walks forward 3 squares, makes a quarter turn clockwise and walks forward 2 squares. Which square is she in?
- **Options:** **A C4** (right) · B B3 (counted the start square as one of the steps each time) · C D3 (walked east first, then north) · D A6 (walked all 5 squares north) · E C3 (walked only 2 squares north)
- **Answer:** A
- **Hint:** Facing north, forward 3: A1 → A4. A quarter turn clockwise from north faces east. Forward 2: A4 → C4. So the answer is A: C4.

### Unit 13 Angles (MA2-GM-03, Part A/B, Years 3–4)

Summary cards: Angles and turns; Right angles; Acute, obtuse and straight; Turns on a clock.

#### `s2-1wm1gvx` · L1 · Visualise

- **Question:** What is an angle smaller than a right angle called?
- **Answer:** acute
- **Alts:** acute angle, an acute angle
- **Hint:** An angle smaller than a right angle is acute.

#### `s2-0hsitnj` · L1 · Visualise

- **Question:** How many right angles make a half turn?
- **Answer:** 2
- **Alts:** 2 right angle, 2 right angles
- **Hint:** A quarter turn is 1 right angle. A half turn is 2 quarter turns, so it is 2 right angles.

#### `s2-0hz0tjr` · L1 · Visualise

- **Question:** What do we call the angle of a quarter turn?
- **Answer:** right angle
- **Alts:** a right angle, right angles
- **Hint:** A quarter turn is a right angle, like the corner of a page.

#### `s2-07weoze` · L1 · Visualise

- **Question:** At 6 o'clock, what kind of angle do the clock hands make?
- **Answer:** straight angle
- **Alts:** a straight angle, straight, straight line, a straight line
- **Figure:** clock, hands at 6:00 (HELPFUL)
- **Hint:** At 6 o'clock the hands point to 12 and 6. They make one straight line: a half turn. So it is a straight angle.

#### `s2-09ddoqn` · L1 · Spot the structure

- **Question:** How many right angles does a square have?
- **Answer:** 4
- **Alts:** 4 right angle, 4 right angles
- **Hint:** Every corner of a square is a right angle. A square has 4 corners, so it has 4 right angles.

#### `s2-0c4gkba` · L1 · Visualise

- **Question:** Is angle a smaller or larger than a right angle?
- **Answer:** larger
- **Alts:** bigger, larger than a right angle, bigger than a right angle
- **Figure:** angles at a point, rays at 0°, 130°; labels a (REQUIRED)
- **Hint:** Picture a square corner at the point. The arm of angle a turns further than the square corner. So angle a is larger than a right angle.

#### `s2-1kw66hx` · L1 · Visualise

- **Question:** What is an angle that is larger than a right angle but smaller than a straight angle called?
- **Answer:** obtuse
- **Alts:** obtuse angle, an obtuse angle
- **Hint:** Between a right angle and a straight angle is an obtuse angle.

#### `s2-0rqolny` · L1 · Visualise

- **Question:** The minute hand turns from 12 to 6. What fraction of a full turn is that?
- **Answer:** 1/2
- **Alts:** a half, half, a half turn, half a turn, half turn, half-turn, 1/2 turn, a 1/2 turn
- **Hint:** A full turn goes all the way round, from 12 back to 12. 12 to 6 is half of the way round. So it is 1/2 of a full turn.

#### `s2-0ww4amo` · L2 · Visualise

- **Question:** At 2 o'clock, is the smaller angle between the clock hands acute, a right angle or obtuse?
- **Answer:** acute
- **Alts:** acute angle, an acute angle
- **Figure:** clock, hands at 2:00 (HELPFUL)
- **Hint:** At 3 o'clock the hands make a right angle. At 2 o'clock the hour hand is closer to 12. So the angle is smaller than a right angle: acute.

#### `s2-1c6nmd5` · L2 · Visualise

- **Question:** At 5 o'clock, is the smaller angle between the clock hands acute, a right angle or obtuse?
- **Answer:** obtuse
- **Alts:** obtuse angle, an obtuse angle
- **Figure:** clock, hands at 5:00 (HELPFUL)
- **Hint:** At 3 o'clock the hands make a right angle; at 6 o'clock a straight angle. 5 o'clock is between them. So the angle is obtuse.

#### `s2-0kcfosc` · L2 · Visualise

- **Question:** The minute hand turns clockwise from 12 to 9. How many right angles does it turn?
- **Answer:** 3
- **Alts:** 3 right angle, 3 right angles
- **Hint:** 12 to 3 is 1 right angle, 3 to 6 is another, 6 to 9 is a third. So it turns 3 right angles.

#### `s2-1m72rqv` · L2 · Visualise

- **Question:** Which angle is a right angle, a or b?
- **Answer:** b
- **Alts:** angle b
- **Figure:** angles at a point, rays at 0°, 50°, 140°; labels a, b (REQUIRED)
- **Hint:** Picture the corner of a page at the point. Angle a is smaller than the corner. Angle b fits the corner exactly, so b is the right angle.

#### `s2-1h3ahm4` · L2 · Visualise

- **Question:** How many right angles does the minute hand turn from 3:00 to 4:00?
- **Answer:** 4
- **Alts:** 4 right angle, 4 right angles
- **Hint:** In one hour the minute hand goes all the way round. A full turn is 4 right angles.

#### `s2-1oq9hgc` · L2 · Visualise

- **Question:** Which is larger: an obtuse angle or a straight angle?
- **Answer:** straight angle
- **Alts:** a straight angle, straight
- **Hint:** An obtuse angle is always smaller than a straight angle. So the straight angle is larger.

#### `s2-1nhdwj6` · L2 · Spot the structure

- **Question:** How many right angles are in two full turns?
- **Answer:** 8
- **Alts:** 8 right angle, 8 right angles
- **Hint:** One full turn is 4 right angles. Two full turns are 2 × 4 = 8 right angles.

#### `s2-10ixs3m` · L2 · Visualise

- **Question:** Which angle is acute: a, b or c?
- **Answer:** c
- **Alts:** angle c
- **Figure:** angles at a point, rays at 0°, 90°, 210°, 260°; labels a, b, c (REQUIRED)
- **Hint:** Picture the corner of a page at the point. Angle a fits the corner exactly: it is a right angle. Angle b is larger than the corner: it is obtuse. Angle c is smaller than the corner, so c is acute.

#### `s2-0kc9bae` · L3 · Visualise

- **Question:** How many right angles does the minute hand turn from 6:45 to 8:00?
- **Options:** A 1 (counted only to 7:00) · B 4 (counted one full turn only) · **C 5** (right) · D 6 (counted the start quarter as well) · E 75 (gave the minutes, not the right angles)
- **Answer:** C
- **Hint:** From 6:45 to 7:00 the minute hand turns from 9 to 12: 1 right angle. From 7:00 to 8:00 it makes a full turn: 4 right angles. 1 + 4 = 5 right angles. So the answer is C: 5.

#### `s2-06mv9cq` · L3 · Visualise

- **Question:** At which time do the clock hands make an obtuse angle?
- **Options:** A 3 o'clock (3 o'clock makes a right angle, not an obtuse angle) · B 1 o'clock (1 o'clock makes an acute angle) · C 6 o'clock (6 o'clock makes a straight angle) · D 12 o'clock (at 12 o'clock both hands point the same way) · **E 4 o'clock** (right)
- **Answer:** E
- **Hint:** At 3 o'clock the hands make a right angle, and at 6 o'clock a straight angle. 4 o'clock is between them. So the angle at 4 o'clock is obtuse. So the answer is E: 4 o'clock.

#### `s2-0xlpzfv` · L3 · Visualise

- **Question:** Lena faces north. She turns clockwise until she faces west. Then she turns clockwise again until she faces south. How many right angles has she turned altogether?
- **Options:** A 2 (turned anticlockwise both times) · B 3 (counted only the first turn) · C 4 (went the short way from west to south) · D 5 (thought west and south are opposite) · **E 6** (right)
- **Answer:** E
- **Hint:** North to west clockwise: east, south, west = 3 right angles. West to south clockwise: north, east, south = 3 right angles. 3 + 3 = 6 right angles. So the answer is E: 6.

#### `s2-0m7ir8z` · L3 · Spot the structure

- **Question:** How many right angles make 3 straight angles?
- **Options:** A 3 (counted the straight angles, not the right angles) · B 5 (added 3 and 2) · **C 6** (right) · D 9 (thought a straight angle is 3 right angles) · E 12 (thought a straight angle is 4 right angles)
- **Answer:** C
- **Hint:** A straight angle is a half turn: 2 right angles. 3 straight angles are 3 × 2 = 6 right angles. So the answer is C: 6.

#### `s2-1vw39wr` · L3 · Spot the structure

- **Question:** How many right angles are there in 3 squares and 2 right-angled triangles altogether?
- **Options:** A 5 (counted the shapes) · B 12 (forgot the triangles) · **C 14** (right) · D 16 (gave each triangle 2 right angles) · E 18 (thought a triangle has 3 right angles)
- **Answer:** C
- **Hint:** Each square has 4 right angles: 3 × 4 = 12. Each right-angled triangle has 1: 2 × 1 = 2. 12 + 2 = 14 right angles. So the answer is C: 14.

#### `s2-1sikvjv` · L3 · Visualise

- **Question:** Angles a and b are side by side. What kind of angle do a and b make together?
- **Options:** **A a straight angle** (right) · B an obtuse angle (looked only at angle b) · C an acute angle (looked only at angle a) · D a right angle (thought an acute and an obtuse angle make a right angle) · E a full turn (also counted the angle below the line)
- **Answer:** A
- **Figure:** angles at a point, rays at 0°, 70°, 180°; labels a, b, a straight line (REQUIRED)
- **Hint:** The outer arms of a and b make one straight line. So a and b together make a half turn: a straight angle. So the answer is A: a straight angle.

### Unit 14 Shapes and their features (MA2-2DS-01, Part A, Year 3)

Summary cards: Naming shapes by their sides; Special quadrilaterals; Parallel sides; Lines of symmetry.

#### `s2-1mqndu1` · L1 · Count systematically

- **Question:** What is a shape with 5 straight sides called?
- **Answer:** pentagon
- **Alts:** a pentagon, pentagons
- **Hint:** A shape with 5 straight sides is a pentagon.

#### `s2-0jh94bh` · L1 · Count systematically

- **Question:** How many sides does an octagon have?
- **Answer:** 8
- **Alts:** 8 side, 8 sides
- **Hint:** Octo means 8. An octagon has 8 sides.

#### `s2-0y6p9bc` · L1 · Count systematically

- **Question:** How many corners does a hexagon have?
- **Answer:** 6
- **Alts:** 6 corner, 6 corners, 6 vertex, 6 vertices
- **Hint:** A hexagon has 6 sides. A shape has as many corners as sides, so it has 6 corners.

#### `s2-049eaq2` · L1 · Spot the structure

- **Question:** Which shape has 4 equal sides and 4 right angles?
- **Answer:** square
- **Alts:** a square, squares
- **Hint:** 4 equal sides and 4 right angles: that is a square.

#### `s2-1h03xhh` · L1 · Count in layers / Visualise

- **Question:** Is the dashed line a line of symmetry of rectangle ABCD?
- **Answer:** no
- **Alts:** (none)
- **Figure:** polygon ABCD, 4 sides; dashed lines v1–v3 (v: a vertex, m: the midpoint of a side) (REQUIRED)
- **Hint:** Imagine folding the rectangle along the dashed line from B to D. Corner A does not land on corner C: the two halves do not match. So no: this diagonal is not a line of symmetry.

#### `s2-1cade6t` · L1 · Count in layers / Visualise

- **Question:** How many lines of symmetry does a square have?
- **Answer:** 4
- **Alts:** 4 line, 4 lines, 4 line of symmetry, 4 lines of symmetry
- **Hint:** Up and down, across, and along both diagonals. So a square has 4 lines of symmetry.

#### `s2-1xu2s80` · L1 · Count systematically

- **Question:** What is a shape with 4 straight sides called?
- **Answer:** quadrilateral
- **Alts:** a quadrilateral, quadrilaterals
- **Hint:** Quad means 4. A shape with 4 straight sides is a quadrilateral.

#### `s2-0cq7co9` · L1 · Count in layers / Visualise

- **Question:** Is the dashed line a line of symmetry of the shaded shape?
- **Answer:** yes
- **Alts:** (none)
- **Figure:** squares grid 6 × 5, a shape of 8 squares, a dashed line x = 3 (REQUIRED)
- **Hint:** Fold along the dashed line. Each row has the same number of shaded squares on each side. The halves match, so yes.

#### `s2-0t59nl3` · L2 · Spot the structure

- **Question:** I have 4 sides. My opposite sides are equal and parallel, and all my angles are right angles, but my sides are not all equal. What am I?
- **Answer:** rectangle
- **Alts:** a rectangle, rectangles
- **Hint:** 4 right angles and opposite sides equal: a rectangle or a square. The sides are not all equal, so it is not a square. It is a rectangle.

#### `s2-124qk3v` · L2 · Count systematically

- **Question:** How many more sides does a hexagon have than a pentagon?
- **Answer:** 1
- **Alts:** 1 side, 1 sides
- **Hint:** A hexagon has 6 sides and a pentagon has 5. 6 − 5 = 1 more side.

#### `s2-0ulr7j3` · L2 · Work step by step

- **Question:** Jack draws 2 triangles and 3 squares. How many corners do his shapes have altogether?
- **Answer:** 18
- **Alts:** 18 corner, 18 corners
- **Hint:** 2 triangles: 2 × 3 = 6 corners. 3 squares: 3 × 4 = 12 corners. 6 + 12 = 18 corners.

#### `s2-1j0mma1` · L2 · Count in layers / Visualise

- **Question:** How many pairs of parallel sides does a regular hexagon have?
- **Answer:** 3
- **Alts:** 3 pair, 3 pairs
- **Figure:** regular polygon, 6 sides, no labels (HELPFUL)
- **Hint:** Each side of a regular hexagon is parallel to the side opposite it. 6 sides make 6 ÷ 2 = 3 pairs.

#### `s2-04fjsd7` · L2 · Count in layers / Visualise

- **Question:** Two lines of symmetry of this regular pentagon are drawn dashed. How many more lines of symmetry does it have?
- **Answer:** 3
- **Alts:** 3 line, 3 lines, 3 more line, 3 more lines, 3 line of symmetry, 3 lines of symmetry
- **Figure:** regular polygon, 5 sides, no labels; dashed lines v0–m2, v1–m3 (v: a vertex, m: the midpoint of a side) (REQUIRED)
- **Hint:** A regular pentagon has a line of symmetry from each corner to the middle of the opposite side: 5 lines. 2 of them are drawn. 5 − 2 = 3 more lines.

#### `s2-0f11emc` · L2 · Count systematically

- **Question:** How many of these capital letters have a line of symmetry: A, F, H, J?
- **Answer:** 2
- **Alts:** 2 letter, 2 letters
- **Hint:** A folds down the middle. H folds down the middle and across. F and J do not fold onto themselves. So 2 letters: A and H.

#### `s2-1x0fy14` · L2 · Spot the structure

- **Question:** A shape has 4 sides. Only 2 of its sides are parallel. Could it be a rectangle?
- **Answer:** no
- **Alts:** (none)
- **Hint:** A rectangle has 2 pairs of parallel sides: all 4 sides are in a pair. This shape has only 2 parallel sides, so it is not a rectangle.

#### `s2-1qyf4iy` · L2 · Count in layers / Visualise

- **Question:** Which has more lines of symmetry: a square or a rectangle that is not a square?
- **Answer:** square
- **Alts:** a square, the square
- **Hint:** A square has 4 lines of symmetry. A rectangle that is not a square has 2. So the square has more.

#### `s2-0xnm79h` · L3 · Spot the structure

- **Question:** Rhombus ABCD has 3 dashed lines: AC, BD, and a line through the middles of sides AB and CD. How many of the dashed lines are lines of symmetry?
- **Options:** A 0 (thought a shape needs right angles to have a line of symmetry) · B 1 (found only one of the diagonals) · **C 2** (right) · D 3 (thought the line through the middles of two sides folds a rhombus, as it does a rectangle) · E 4 (gave the lines of symmetry of a square)
- **Answer:** C
- **Figure:** polygon ABCD, 4 sides; dashed lines v0–v2, v1–v3, m0–m2 (v: a vertex, m: the midpoint of a side) (REQUIRED)
- **Hint:** Fold along AC: B lands on D. Fold along BD: A lands on C. Both diagonals are lines of symmetry. Fold along the line through the middles of AB and CD: the slanting sides do not match. So 2 of the dashed lines are lines of symmetry. So the answer is C: 2.

#### `s2-17x8g2y` · L3 · Count in layers / Visualise

- **Question:** The dashed lines are 3 of the lines of symmetry of this regular hexagon. How many lines of symmetry does it have altogether?
- **Options:** A 3 (counted only the dashed lines) · B 4 (added only the line across the middle) · **C 6** (right) · D 9 (added one line for each side to the 3 dashed lines) · E 12 (counted each line twice, once at each end)
- **Answer:** C
- **Figure:** regular polygon, 6 sides, no labels; dashed lines v0–v3, v1–v4, v2–v5 (v: a vertex, m: the midpoint of a side) (REQUIRED)
- **Hint:** The 3 dashed lines go through opposite corners. 3 more lines go through the middles of opposite sides. 3 + 3 = 6 lines of symmetry. So the answer is C: 6.

#### `s2-0io4wss` · L3 · Work step by step

- **Question:** Hana draws 3 triangles, 2 squares and 1 pentagon. How many sides do her shapes have altogether?
- **Options:** A 6 (counted the shapes, not the sides) · B 12 (counted the sides of one of each shape) · C 21 (thought a pentagon has 4 sides) · **D 22** (right) · E 23 (thought a pentagon has 6 sides)
- **Answer:** D
- **Hint:** 3 triangles: 3 × 3 = 9 sides. 2 squares: 2 × 4 = 8 sides. 1 pentagon: 5 sides. 9 + 8 + 5 = 22 sides. So the answer is D: 22.

#### `s2-043f3bg` · L3 · Count in layers / Visualise

- **Question:** How many lines of symmetry does the shaded shape have?
- **Options:** A 8 (counted each line twice, once at each end) · **B 4** (right) · C 3 (missed one of the slanting lines) · D 2 (found only the up-and-down and across lines) · E 1 (found only the up-and-down line)
- **Answer:** B
- **Figure:** squares grid 5 × 5, a shape of 5 squares (REQUIRED)
- **Hint:** Fold up and down, and across: the halves match. Fold along each slanting line through the corners of the middle square: they match too. So there are 4 lines of symmetry. So the answer is B: 4.

#### `s2-1xkdy7u` · L3 · Spot the structure

- **Question:** Which of these is true?
- **Options:** A A rectangle always has 4 equal sides. (mixed up a rectangle and a square) · B A triangle can have 2 parallel sides. (thought any 2 sides can be parallel) · C A hexagon has 8 corners. (mixed up a hexagon and an octagon) · D Every quadrilateral has a line of symmetry. (thought every 4-sided shape folds in half exactly) · **E A square is a special rectangle.** (right)
- **Answer:** E
- **Hint:** A square has 4 right angles and opposite sides equal, so it is a rectangle. It is a special one because all 4 sides are equal. So the answer is E: A square is a special rectangle..

#### `s2-0qno37m` · L3 · Count in layers / Visualise

- **Question:** How many pairs of parallel sides does a regular octagon have?
- **Options:** A 0 (thought slanting sides cannot be parallel) · B 2 (found only the top-and-bottom and left-and-right pairs) · C 3 (missed one of the slanting pairs) · **D 4** (right) · E 8 (counted the sides, not the pairs)
- **Answer:** D
- **Figure:** regular polygon, 8 sides, no labels (HELPFUL)
- **Hint:** Each side of a regular octagon is parallel to the side opposite it. 8 sides make 8 ÷ 2 = 4 pairs. So the answer is D: 4.

### Unit 15 Combining, splitting and moving shapes (MA2-2DS-02, Part A/B, Years 3–4)

Summary cards: Combining shapes; Splitting shapes; Slides, flips and turns; Half turns and quarter turns.

#### `s2-1a0vmit` · L1 · Draw a diagram

- **Question:** You cut a square into 4 equal smaller squares with straight cuts. How many cuts do you need?
- **Answer:** 2
- **Alts:** 2 cut, 2 cuts
- **Hint:** One cut down the middle makes 2 rectangles. One cut across the middle splits each of them in two. So 2 cuts.

#### `s2-1p8m5ua` · L1 · Count in layers / Visualise

- **Question:** When you slide a shape, does it change its size?
- **Answer:** no
- **Alts:** (none)
- **Hint:** A slide only moves the shape. Its size and shape stay the same.

#### `s2-0y5d53z` · L1 · Count in layers / Visualise

- **Question:** A shape is turned over like a page in a book. Is that a slide, a flip or a turn?
- **Answer:** flip
- **Alts:** a flip
- **Hint:** Turning a shape over makes its mirror image. That is a flip.

#### `s2-0yvpwb8` · L1 · Draw a diagram

- **Question:** A square is cut along both of its diagonals. How many triangles do you get?
- **Answer:** 4
- **Alts:** 4 triangle, 4 triangles
- **Hint:** The two diagonals cross in the middle. They cut the square into 4 equal triangles.

#### `s2-04d4r8g` · L1 · Count in layers / Visualise

- **Question:** A shape spins about a point, like the hands of a clock. Is that a slide, a flip or a turn?
- **Answer:** turn
- **Alts:** a turn
- **Hint:** Spinning about a point is a turn.

#### `s2-19q0l51` · L1 · Spot the structure

- **Question:** A rectangle is 3 squares long and 2 squares wide. How many small squares make it?
- **Answer:** 6
- **Alts:** 6 square, 6 squares
- **Hint:** There are 2 rows of 3 squares. 2 × 3 = 6 squares.

#### `s2-0rmf77x` · L1 · Count in layers / Visualise

- **Question:** Which letter looks the same after a half turn: Z, E or K?
- **Answer:** Z
- **Alts:** (none)
- **Hint:** Turn the page upside down. Z still looks like Z. E and K do not.

#### `s2-1xsn8dt` · L1 · Count in layers / Visualise

- **Question:** Shape A moves to shape B. Is that a slide, a flip or a turn?
- **Answer:** slide
- **Alts:** a slide
- **Figure:** squares grid 8 × 4, shape A of 4 squares, shape B of 4 squares (REQUIRED)
- **Hint:** Shape B is the same as shape A, facing the same way. It has only moved to the right. So it is a slide.

#### `s2-01y3tk3` · L2 · Draw a diagram

- **Question:** A rectangle 4 squares long and 2 squares wide is cut into 2 equal squares. How many small squares are in each piece?
- **Answer:** 4
- **Alts:** 4 square, 4 squares
- **Hint:** The rectangle has 4 × 2 = 8 small squares. Cut into 2 equal pieces: 8 ÷ 2 = 4 small squares in each.

#### `s2-16wda15` · L2 · Count in layers / Visualise

- **Question:** Which letter looks the same after a flip from left to right: B, A or R?
- **Answer:** A
- **Alts:** (none)
- **Hint:** A flip from left to right is a mirror image. A looks the same in a mirror held beside it. B and R face the other way.

#### `s2-0uocwta` · L2 · Count in layers / Visualise

- **Question:** You make a quarter turn and then another quarter turn the same way. Which single turn is that the same as?
- **Answer:** half turn
- **Alts:** a half turn, half a turn, half, half-turn, 1/2 turn, a 1/2 turn
- **Hint:** 2 quarter turns make a half turn.

#### `s2-0vrn2fc` · L2 · Work step by step

- **Question:** Shapes A and B are put together. How many squares do they cover altogether?
- **Answer:** 7
- **Alts:** 7 square, 7 squares
- **Figure:** squares grid 8 × 4, shape A of 3 squares, shape B of 4 squares (REQUIRED)
- **Hint:** Shape A covers 3 squares. Shape B covers 4 squares. 3 + 4 = 7 squares.

#### `s2-1gwzroz` · L2 · Draw a diagram

- **Question:** Two equal squares are joined side to side. What shape do they make?
- **Answer:** rectangle
- **Alts:** a rectangle
- **Hint:** The new shape is 2 squares long and 1 square wide. It has 4 right angles but not 4 equal sides: a rectangle.

#### `s2-0xvzbij` · L2 · Draw a diagram

- **Question:** One corner is cut off a square with one straight cut. How many corners does the new shape have?
- **Answer:** 5
- **Alts:** 5 corner, 5 corners
- **Hint:** The cut removes 1 corner of the square. It makes 2 new corners where it meets the sides. 4 − 1 + 2 = 5 corners.

#### `s2-1omiwni` · L2 · Count in layers / Visualise

- **Question:** A shape makes a half turn, and then another half turn. Does it look the same as it did at the start?
- **Answer:** yes
- **Alts:** (none)
- **Hint:** Two half turns make a full turn. After a full turn a shape is back where it started.

#### `s2-1ivaw71` · L2 · List systematically

- **Question:** How many different shapes can you make by joining 3 equal squares edge to edge? Flips and turns count as the same shape.
- **Answer:** 2
- **Alts:** 2 shape, 2 shapes
- **Hint:** All 3 in a row: a straight line. Two in a row and one on the side at an end: an L. Every other way is a flip or turn of these, so 2 shapes.

#### `s2-0sxv4zq` · L3 · Count in layers / Visualise

- **Question:** What move takes shape A to shape B?
- **Options:** **A a quarter turn** (right) · B a slide (looked only at the new place, not which way it faces) · C a flip (mixed up a flip and a turn) · D a half turn (turned twice as far) · E no move: they are different shapes (did not see that the shape has turned)
- **Answer:** A
- **Figure:** squares grid 8 × 4, shape A of 4 squares, shape B of 4 squares (REQUIRED)
- **Hint:** Shape B faces a different way, so it is not a slide. Turn shape A a quarter turn clockwise: its long side lies flat and its foot points down. That is shape B, so it is a quarter turn. So the answer is A: a quarter turn.

#### `s2-10csjgj` · L3 · Count in layers / Visualise

- **Question:** Two equal right-angled triangles are each half of a square. They are joined along a full side. Which shape can they NOT make?
- **Options:** A a square (joined along their longest sides they make a square) · B a larger triangle (did not try joining two short sides to make one straight side) · C a parallelogram (joined along a short side, turned, they make a parallelogram) · D a quadrilateral (a square and a parallelogram are both quadrilaterals) · **E a pentagon** (right)
- **Answer:** E
- **Hint:** Two triangles joined along a full side make a shape with 3 or 4 corners. A pentagon has 5 corners, so they cannot make one. So the answer is E: a pentagon.

#### `s2-1hxg3bb` · L3 · List systematically

- **Question:** How many of these capital letters look the same after a half turn: H, N, S, Z, X, T?
- **Options:** A 6 (thought T looks the same) · **B 5** (right) · C 4 (missed N, which looks the same after a half turn) · D 2 (counted only H and X, which also fold both ways) · E 1 (counted only X)
- **Answer:** B
- **Hint:** Turn each letter upside down. H, N, S, Z and X look the same; T does not. So 5 letters. So the answer is B: 5.

#### `s2-082t1ea` · L3 · Draw a diagram

- **Question:** A shape slides 3 squares to the right and 2 squares down on a grid map. The corner of the shape in C5 moves to which square?
- **Options:** **A F3** (right) · B F7 (moved up instead of down) · C E2 (swapped the moves right and down) · D A3 (moved left instead of right) · E F5 (forgot the move down)
- **Answer:** A
- **Hint:** 3 right: C → D → E → F. 2 down: 5 → 4 → 3. So it moves to F3. So the answer is A: F3.

#### `s2-1l56h0z` · L3 · Count in layers / Visualise

- **Question:** A shape makes a quarter turn clockwise 3 times. Which single turn takes it back to where it started?
- **Options:** A a quarter turn anticlockwise (turned back one quarter: that leaves a half turn) · B a half turn (thought 3 quarter turns make a half turn) · C a full turn (a full turn changes nothing, so it stays 3 quarters round) · D no turn is needed (thought 3 quarter turns make a full turn) · **E a quarter turn clockwise** (right)
- **Answer:** E
- **Hint:** A full turn is 4 quarter turns. It has made 3, so 1 more quarter turn clockwise takes it back to the start. So the answer is E: a quarter turn clockwise.

#### `s2-0c30vmj` · L3 · Spot the structure

- **Question:** Shapes A and B fit together, with no gaps, to make a rectangle 2 squares tall. How many squares long is the rectangle?
- **Options:** A 3 (counted only shape B) · **B 4** (right) · C 5 (counted only shape A) · D 8 (gave the number of squares, not the length) · E 16 (multiplied the squares by 2)
- **Answer:** B
- **Figure:** squares grid 9 × 5, shape A of 5 squares, shape B of 3 squares (REQUIRED)
- **Hint:** A covers 5 squares and B covers 3: 8 squares in all. The rectangle is 2 squares tall, so it is 8 ÷ 2 = 4 squares long. So the answer is B: 4.

### Unit 16 Area (MA2-2DS-03, Part A/B, Years 3–4)

Summary cards: Area is the space inside; Rows of squares; Square centimetres and square metres; Half squares.

#### `s2-1x8jdiy` · L1 · Spot the structure

- **Question:** Each square is 1 cm². What is the area of the shaded rectangle?
- **Answer:** 10 cm²
- **Alts:** 10 cm2, 10, 10 square centimetres, 10 squares, 10 square units, 10 square centimeters, 10 cm squared, 10 square cm, 10 sq cm
- **Figure:** squares grid 7 × 4, a shape of 10 squares, key "Each square is 1 cm²" (REQUIRED)
- **Hint:** There are 2 rows of 5 squares. 2 × 5 = 10. The area is 10 cm².

#### `s2-1opi7nt` · L1 · Spot the structure

- **Question:** A rectangle has 3 rows of 6 squares. How many squares cover it?
- **Answer:** 18
- **Alts:** 18 squares, 18 square units
- **Hint:** 3 rows of 6 squares. 3 × 6 = 18 squares.

#### `s2-0ou8ov9` · L1 · Convert units first

- **Question:** Which unit would you use for the area of a classroom floor: cm² or m²?
- **Answer:** m²
- **Alts:** m2, square metres, square metre
- **Hint:** A floor is large. Use square metres (m²).

#### `s2-0l0n7wy` · L1 · Spot the structure

- **Question:** Each square is 1 cm². What is the area of the shaded shape?
- **Answer:** 5 cm²
- **Alts:** 5 cm2, 5, 5 square centimetres, 5 squares, 5 square units, 5 square centimeters, 5 cm squared, 5 square cm, 5 sq cm
- **Figure:** squares grid 6 × 4, a shape of 5 squares, key "Each square is 1 cm²" (REQUIRED)
- **Hint:** Count the whole squares: 4. There are 2 half squares, which make 1 whole. 4 + 1 = 5 cm².

#### `s2-04ng56m` · L1 · Spot the structure

- **Question:** A square has sides 3 cm long. How many 1 cm squares cover it?
- **Answer:** 9
- **Alts:** 9 squares, 9 square units, 9 cm², 9 cm2, 9 square centimetres, 9 square centimeters
- **Hint:** It is 3 rows of 3 squares. 3 × 3 = 9 squares.

#### `s2-0msti2m` · L1 · Spot the structure

- **Question:** Which shape has the larger area, A or B?
- **Answer:** A
- **Alts:** shape A
- **Figure:** squares grid 8 × 4, shape A of 6 squares, shape B of 4 squares (REQUIRED)
- **Hint:** Count the squares. A covers 6 squares and B covers 4. So A has the larger area.

#### `s2-0v952uw` · L1 · Spot the structure

- **Question:** A rug is 2 m long and 1 m wide. What is its area?
- **Answer:** 2 m²
- **Alts:** 2 m2, 2, 2 square metres, 2 squares, 2 square units, 2 square meters, 2 m squared, 2 square m, 2 sq m
- **Hint:** It is covered by 2 squares of 1 m by 1 m. The area is 2 m².

#### `s2-10clphs` · L1 · Spot the structure

- **Question:** How many half squares make 4 whole squares?
- **Answer:** 8
- **Alts:** 8 half square, 8 half squares, 8 half, 8 halves
- **Hint:** Each whole square is 2 half squares. 4 × 2 = 8 half squares.

#### `s2-0at31iq` · L2 · Spot the structure

- **Question:** Rectangle P is 7 squares long and 3 squares wide. Rectangle Q is 5 squares long and 4 squares wide. Which rectangle has the larger area, P or Q?
- **Answer:** P
- **Alts:** rectangle P
- **Hint:** P: 3 rows of 7 = 21 squares. Q: 4 rows of 5 = 20 squares. 21 is more than 20, so P has the larger area.

#### `s2-1yp7i2o` · L2 · Work step by step

- **Question:** Each square is 1 m². What is the area of the shaded L-shape?
- **Answer:** 12 m²
- **Alts:** 12 m2, 12, 12 square metres, 12 squares, 12 square units, 12 square meters, 12 m squared, 12 square m, 12 sq m
- **Figure:** squares grid 6 × 6, a shape of 12 squares, key "Each square is 1 m²" (REQUIRED)
- **Hint:** Split it: the top part is 2 rows of 4 = 8 squares. The bottom part is 2 rows of 2 = 4 squares. 8 + 4 = 12 m².

#### `s2-1i8qxxb` · L2 · Spot the structure

- **Question:** A garden bed is 5 m long and 3 m wide. Kai covers it with paving squares that are 1 m by 1 m. How many paving squares does he need?
- **Answer:** 15
- **Alts:** 15 paving square, 15 paving squares, 15 square, 15 squares, 15 m², 15 m2, 15 square metres, 15 square meters
- **Hint:** 3 rows of 5 paving squares. 3 × 5 = 15 paving squares.

#### `s2-1jurybt` · L2 · Working backwards

- **Question:** A rectangle has an area of 24 cm². It is 6 cm long. How wide is it?
- **Answer:** 4 cm
- **Alts:** 4cm, 4, 4 centimetres, 4 centimeters
- **Hint:** Length × width = area. 6 × ☐ = 24. 6 × 4 = 24, so it is 4 cm wide.

#### `s2-09rwie2` · L2 · Working backwards

- **Question:** A square is cut in half. Each half has an area of 8 cm². What is the area of the whole square?
- **Answer:** 16 cm²
- **Alts:** 16 cm2, 16, 16 square centimetres, 16 squares, 16 square units, 16 square centimeters, 16 cm squared, 16 square cm, 16 sq cm
- **Hint:** The square is 2 equal halves. 2 × 8 = 16 cm².

#### `s2-1j4v0mu` · L2 · Work step by step

- **Question:** A wall has 4 rows of tiles with 7 tiles in each row. 5 of the tiles are broken. How many tiles are not broken?
- **Answer:** 23
- **Alts:** 23 tile, 23 tiles
- **Hint:** 4 × 7 = 28 tiles in all. 28 − 5 = 23 tiles are not broken.

#### `s2-0276fot` · L2 · Spot the structure

- **Question:** Each square is 1 cm². What is the area of the shaded triangle?
- **Answer:** 8 cm²
- **Alts:** 8 cm2, 8, 8 square centimetres, 8 squares, 8 square units, 8 square centimeters, 8 cm squared, 8 square cm, 8 sq cm
- **Figure:** squares grid 4 × 4, a shape of 8 squares, key "Each square is 1 cm²" (REQUIRED)
- **Hint:** Count the whole squares: 1 + 2 + 3 = 6. There are 4 half squares, which make 2 wholes. 6 + 2 = 8 cm².

#### `s2-0djyh8g` · L2 · Spot the structure

- **Question:** Do a rectangle 2 squares by 6 squares and a rectangle 3 squares by 4 squares have the same area?
- **Answer:** yes
- **Alts:** (none)
- **Hint:** 2 × 6 = 12 squares. 3 × 4 = 12 squares. Yes, they have the same area.

#### `s2-1b3v3yb` · L3 · List systematically

- **Question:** Ella has 12 square tiles. She uses all of them to make a rectangle. How many different rectangles can she make? (A 2 by 6 and a 6 by 2 count as the same.)
- **Options:** A 12 (gave the number of tiles) · B 6 (counted 2 by 6 and 6 by 2 as different) · C 4 (also counted 2 by 3, which uses only 6 tiles) · **D 3** (right) · E 2 (forgot the 1 by 12 row)
- **Answer:** D
- **Hint:** List the pairs that multiply to 12: 1 × 12, 2 × 6, 3 × 4. So she can make 3 different rectangles. So the answer is D: 3.

#### `s2-1etnqyg` · L3 · Work step by step

- **Question:** Each square is 1 cm². How much larger is the area of shape A than the area of shape B?
- **Options:** A 3 cm² (counted only the whole squares) · **B 3.5 cm²** (right) · C 4 cm² (counted each half square as a whole square) · D 7 cm² (gave the area of shape A) · E 10.5 cm² (added the two areas)
- **Answer:** B
- **Figure:** squares grid 9 × 4, shape A of 7 squares, shape B of 3.5 squares, key "Each square is 1 cm²" (REQUIRED)
- **Hint:** A: 6 whole squares and 2 half squares = 7 cm². B: 3 whole squares and 1 half square = 3.5 cm². 7 − 3.5 = 3.5 cm². So the answer is B: 3.5 cm².

#### `s2-0j18qq4` · L3 · Work step by step

- **Question:** A floor is 4 m long and 3 m wide. It is covered with tiles that are 1 m by 1 m. Each tile costs $5. How much do the tiles cost?
- **Options:** A $12 (gave the number of tiles, not the cost) · B $17 (added $5 instead of multiplying) · C $35 (added 4 and 3 instead of multiplying) · **D $60** (right) · E $70 (used the distance around the floor)
- **Answer:** D
- **Hint:** 4 × 3 = 12 tiles. 12 × $5 = $60. So the answer is D: $60.

#### `s2-0alus48` · L3 · Draw a diagram

- **Question:** A rectangle 6 cm long and 4 cm wide is cut into squares that are 2 cm by 2 cm. How many squares are there?
- **Options:** A 5 (added 3 and 2 instead of multiplying) · **B 6** (right) · C 10 (added the length and the width) · D 12 (divided the area by 2, not by the area of one square (4 cm²)) · E 24 (gave the area of the rectangle in cm²)
- **Answer:** B
- **Hint:** Along the length: 6 ÷ 2 = 3 squares. Along the width: 4 ÷ 2 = 2 squares. 3 rows... 2 rows of 3 = 6 squares. So the answer is B: 6.

#### `s2-0t7j340` · L3 · Scaling

- **Question:** A rectangle has an area of 20 squares. Its length is doubled and its width stays the same. What is its new area?
- **Options:** A 20 (thought the area stays the same) · B 25 (added 5 to the area) · C 30 (added 10 to the area) · **D 40** (right) · E 80 (doubled the length and the width)
- **Answer:** D
- **Hint:** Doubling the length makes 2 copies of the rectangle side by side. So the area doubles: 2 × 20 = 40 squares. So the answer is D: 40.

#### `s2-1e45klc` · L3 · Spot the structure

- **Question:** Which has the largest area?
- **Options:** **A a square 5 cm by 5 cm** (right) · B a rectangle 6 cm by 4 cm (thought it is larger because 6 cm is longer than 5 cm) · C a rectangle 9 cm by 2 cm (added the sides: 9 + 2 is the most) · D a rectangle 12 cm by 1 cm (chose the longest side) · E a square 4 cm by 4 cm (picked a square without checking its size)
- **Answer:** A
- **Hint:** Work out each area: 5 × 5 = 25, 6 × 4 = 24, 9 × 2 = 18, 12 × 1 = 12, 4 × 4 = 16 (cm²). 25 cm² is the largest: the 5 cm by 5 cm square. So the answer is A: a square 5 cm by 5 cm.

### Unit 17 Objects, models and nets (MA2-3DS-01, Part A/B, Years 3–4)

Summary cards: Faces, edges and vertices; Prisms and pyramids; Nets; Opposite faces of a cube; Counting cubes in a model.

#### `s2-1tpqjwp` · L1 · Visualise

- **Question:** How many faces does a rectangular prism have?
- **Answer:** 6
- **Alts:** 6 face, 6 faces
- **Hint:** Top and bottom: 2 faces. Front and back: 2 faces. Left and right: 2 faces. 2 + 2 + 2 = 6 faces.

#### `s2-1f42bx9` · L1 · Visualise

- **Question:** How many vertices (corners) does a cube have?
- **Answer:** 8
- **Alts:** 8 vertex, 8 vertices, 8 corner, 8 corners
- **Hint:** 4 corners on the top face and 4 on the bottom face. 4 + 4 = 8 vertices.

#### `s2-1i73ani` · L1 · Visualise

- **Question:** How many faces does a triangular prism have?
- **Answer:** 5
- **Alts:** 5 face, 5 faces
- **Hint:** 2 triangle ends and 3 rectangles joining them. 2 + 3 = 5 faces.

#### `s2-0a5w22v` · L1 · Spot the structure

- **Question:** A pyramid has a square base. What is it called?
- **Answer:** square pyramid
- **Alts:** a square pyramid, square-based pyramid, square based pyramid, a square-based pyramid, a square based pyramid
- **Hint:** A pyramid is named after the shape of its base. The base is a square, so it is a square pyramid.

#### `s2-0hznx1r` · L1 · Count in layers / Visualise

- **Question:** Every cube in this model rests on the table or on another cube. How many cubes are there?
- **Answer:** 4
- **Alts:** 4 cube, 4 cubes
- **Figure:** unit cubes, stack heights (back row first) 2, 1, 1 (REQUIRED)
- **Hint:** Count each stack: 2, 1 and 1. 2 + 1 + 1 = 4 cubes.

#### `s2-0wcjhr5` · L1 · Visualise

- **Question:** Which object does this net fold into: a cube or a square pyramid?
- **Answer:** square pyramid
- **Alts:** a square pyramid, pyramid, a pyramid
- **Figure:** net of a square pyramid (REQUIRED)
- **Hint:** The net has 1 square and 4 triangles. The triangles fold up to meet at a point. It is a square pyramid.

#### `s2-04u5aiy` · L1 · Visualise

- **Question:** How many faces of a square pyramid are triangles?
- **Answer:** 4
- **Alts:** 4 face, 4 faces, 4 triangle, 4 triangles
- **Hint:** The base is a square. One triangle stands on each of its 4 sides. So 4 faces are triangles.

#### `s2-0mskh0g` · L1 · Spot the structure

- **Question:** An object has 2 flat circle faces and one curved surface. Is it a cone, a cylinder or a sphere?
- **Answer:** cylinder
- **Alts:** a cylinder
- **Hint:** A cone has only 1 circle face and a sphere has none. 2 circle faces and a curved surface: a cylinder.

#### `s2-1fu4sab` · L2 · Visualise

- **Question:** Max makes a cube from straws. Each edge is one straw. How many straws does he use?
- **Answer:** 12
- **Alts:** 12 straw, 12 straws
- **Hint:** A cube has 4 edges on the top, 4 on the bottom and 4 going up the sides. 4 + 4 + 4 = 12 straws.

#### `s2-1pr3ge4` · L2 · Visualise

- **Question:** Lena makes a square pyramid from straws and balls of clay. A ball of clay goes at each corner. How many balls of clay does she need?
- **Answer:** 5
- **Alts:** 5 ball, 5 balls, 5 ball of clay, 5 balls of clay
- **Hint:** The square base has 4 corners. The point at the top is 1 more corner. 4 + 1 = 5 balls of clay.

#### `s2-008231w` · L2 · Count in layers / Visualise

- **Question:** Every cube in this model rests on the table or on another cube, and some may be hidden. How many cubes are there?
- **Answer:** 4
- **Alts:** 4 cube, 4 cubes
- **Figure:** unit cubes, stack heights (back row first) 2, 1 / 1, 0 (REQUIRED)
- **Hint:** Count the stacks from the back: 2 and 1, then 1 at the front. 2 + 1 + 1 = 4 cubes. The cube under the top one is hidden.

#### `s2-0t9qpn2` · L2 · Count in layers / Visualise

- **Question:** How many more cubes would make this model into a large cube 2 cubes long, 2 wide and 2 high?
- **Answer:** 3
- **Alts:** 3 cube, 3 cubes
- **Figure:** unit cubes, stack heights (back row first) 2, 1 / 1, 1 (REQUIRED)
- **Hint:** A 2 by 2 by 2 cube has 2 × 2 × 2 = 8 cubes. The model has 2 + 1 + 1 + 1 = 5 cubes. 8 − 5 = 3 more cubes.

#### `s2-1wt8vpp` · L2 · Visualise

- **Question:** This net folds into a cube. Which face ends up opposite face A: B, C or E?
- **Answer:** C
- **Alts:** face C
- **Figure:** cube net, faces E, A, B, C, D, F (REQUIRED)
- **Hint:** A, B, C and D are in a row of 4. Faces two apart in the row end up opposite. A is opposite C.

#### `s2-15i0men` · L2 · Work step by step

- **Question:** A triangular prism and a square pyramid are side by side. How many faces do they have altogether?
- **Answer:** 10
- **Alts:** 10 face, 10 faces
- **Hint:** Triangular prism: 2 triangles + 3 rectangles = 5 faces. Square pyramid: 1 square + 4 triangles = 5 faces. 5 + 5 = 10 faces.

#### `s2-1qrc1yk` · L2 · Work step by step

- **Question:** How many vertices do 2 triangular prisms have altogether?
- **Answer:** 12
- **Alts:** 12 vertex, 12 vertices, 12 corner, 12 corners
- **Hint:** Each triangle end has 3 corners, so one prism has 3 + 3 = 6 vertices. 2 × 6 = 12 vertices.

#### `s2-1rqet6s` · L2 · Visualise

- **Question:** How many more edges than faces does a triangular prism have?
- **Answer:** 4
- **Alts:** 4 edge, 4 edges, 4 more edge, 4 more edges
- **Hint:** Edges: 3 on each triangle end and 3 joining them: 3 + 3 + 3 = 9. Faces: 2 + 3 = 5. 9 − 5 = 4 more edges.

#### `s2-0uvcjfk` · L3 · Visualise

- **Question:** This net folds into a dice. The numbers on opposite faces add up to 7. Which number goes on the face marked ?
- **Options:** A 6 (used the face at the top) · **B 5** (right) · C 4 (chose the face next to it on the right) · D 3 (chose the face next to it on the left) · E 2 (gave the number on the opposite face, not the one that makes 7 with it)
- **Answer:** B
- **Figure:** cube net, faces 1, 2, 3, ?, 4, 6 (REQUIRED)
- **Hint:** Faces two apart in the row of 4 end up opposite. The ? face is opposite 2. 7 − 2 = 5. So the answer is B: 5.

#### `s2-02fz8lu` · L3 · Count in layers / Visualise

- **Question:** Every cube in this model rests on the table or on another cube. How many cubes are there, counting the hidden ones?
- **Options:** A 4 (left out the bottom layer) · B 6 (counted only the bottom layer) · C 7 (left out the middle layer) · D 9 (left out the top layer) · **E 10** (right)
- **Answer:** E
- **Figure:** unit cubes, stack heights (back row first) 3, 2, 1 / 2, 1, 0 / 1, 0, 0 (REQUIRED)
- **Hint:** Count in layers. Bottom layer: 6 cubes. Middle layer: 3 cubes. Top layer: 1 cube. 6 + 3 + 1 = 10 cubes. So the answer is E: 10.

#### `s2-1dqp47z` · L3 · Visualise

- **Question:** 4 cubes are joined in a row and put on a table. How many faces of the cubes can you see if you walk all the way round?
- **Options:** A 12 (forgot the two end faces) · **B 14** (right) · C 18 (counted the faces on the table too) · D 20 (took away only the faces on the table) · E 24 (counted every face of every cube)
- **Answer:** B
- **Figure:** unit cubes, stack heights (back row first) 1, 1, 1, 1 (HELPFUL)
- **Hint:** Top: 4 faces. Front: 4 faces. Back: 4 faces. The two ends: 2 faces. The faces that touch, and the bottoms, are hidden. 4 + 4 + 4 + 2 = 14 faces. So the answer is B: 14.

#### `s2-0rfemnj` · L3 · Spot the structure

- **Question:** A pyramid has a base with 6 sides (a hexagon). How many faces does it have?
- **Options:** A 12 (gave the number of edges) · B 9 (mixed up a hexagon (6 sides) and an octagon (8 sides)) · C 8 (gave the faces of a hexagonal prism (2 bases)) · **D 7** (right) · E 6 (forgot the base)
- **Answer:** D
- **Hint:** One triangle stands on each of the 6 sides of the base. The base is 1 more face. 6 + 1 = 7 faces. So the answer is D: 7.

#### `s2-1efywm0` · L3 · Work step by step

- **Question:** Omar makes a triangular prism from straws and balls of clay: a straw for each edge and a ball for each corner. How many straws and balls does he use altogether?
- **Options:** A 6 (counted only the balls of clay) · B 9 (counted only the straws) · C 11 (counted faces instead of edges) · **D 15** (right) · E 20 (used the edges and corners of a cube)
- **Answer:** D
- **Hint:** Edges: 3 + 3 + 3 = 9 straws. Corners: 3 + 3 = 6 balls. 9 + 6 = 15. So the answer is D: 15.

#### `s2-1skqyxv` · L3 · Spot the structure

- **Question:** On a dice, opposite faces add up to 7. You can see the faces 1, 2 and 3. What is the total of the three faces you cannot see?
- **Options:** A 6 (added the faces you can see) · B 11 (found only two of the hidden faces) · **C 15** (right) · D 18 (took away only the 3) · E 21 (added all six faces)
- **Answer:** C
- **Hint:** The hidden faces are opposite 1, 2 and 3. 7 − 1 = 6, 7 − 2 = 5 and 7 − 3 = 4. 6 + 5 + 4 = 15. So the answer is C: 15.

### Unit 18 Capacity and volume (MA2-3DS-02, Part A/B, Years 3–4)

Summary cards: Litres and millilitres; Reading a measuring jug; Volume in cubic centimetres; Comparing capacities.

#### `s2-1fk7eyo` · L1 · Convert units first

- **Question:** Write 4 L in millilitres.
- **Answer:** 4 000 mL
- **Alts:** 4 000mL, 4 000, 4 000 millilitres, 4 000 milliliters, 4000 mL, 4000
- **Hint:** 1 L = 1 000 mL. 4 × 1 000 = 4 000, so 4 L = 4 000 mL.

#### `s2-1jtj9bu` · L1 · Read the scale

- **Question:** How much water is in the jug, in millilitres?
- **Answer:** 700 mL
- **Alts:** 700mL, 700, 700 millilitres, 700 milliliters
- **Figure:** measuring jug to 1 000 mL, numbered every 200 mL, marks every 100 mL, water at 700 mL (REQUIRED)
- **Hint:** The numbers go up in 200 mL. There are 2 gaps between them, so each small mark is 100 mL. The water is one mark above 600. 600 + 100 = 700 mL.

#### `s2-0xkzt5s` · L1 · Read the scale

- **Question:** How much water is in this jug?
- **Answer:** 350 mL
- **Alts:** 350mL, 350, 350 millilitres, 350 milliliters, 0.35 L, 0.35L, 0.35 litres, 0.35 liters, .35 L
- **Figure:** measuring jug to 500 mL, numbered every 100 mL, marks every 50 mL, water at 350 mL (REQUIRED)
- **Hint:** The numbers go up in 100 mL. Each small mark is half of that: 50 mL. The water is halfway between 300 and 400. So there are 350 mL.

#### `s2-1yp3p0n` · L1 · Convert units first

- **Question:** Which unit would you use for the water in a bath: mL or L?
- **Answer:** L
- **Alts:** litres, litre, liters, liter
- **Hint:** A bath holds a lot of water. Millilitres are for small amounts, like a spoonful. Use litres (L).

#### `s2-1joq90y` · L1 · Count in layers / Visualise

- **Question:** Each cube is 1 cm³. What is the volume of this shape?
- **Answer:** 6 cm³
- **Alts:** 6 cm3, 6, 6 cubic cm, 6 cubic centimetres, 6 cubic centimeters, 6 cubes
- **Figure:** unit cubes, stack heights (back row first) 1, 1, 1 / 1, 1, 1 (REQUIRED)
- **Hint:** There are 2 rows of 3 cubes. 2 × 3 = 6 cubes. The volume is 6 cm³.

#### `s2-0b8sk4e` · L1 · Convert units first

- **Question:** A bottle holds 2 L. A jug holds 1 500 mL. Which holds more: the bottle or the jug?
- **Answer:** the bottle
- **Alts:** bottle
- **Hint:** 2 L = 2 000 mL. 2 000 mL is more than 1 500 mL. The bottle holds more.

#### `s2-0pw86kw` · L1 · Convert units first

- **Question:** Write 3 000 mL in litres.
- **Answer:** 3 L
- **Alts:** 3L, 3, 3 litres, 3 liters
- **Hint:** 1 000 mL = 1 L. 3 000 ÷ 1 000 = 3, so 3 000 mL = 3 L.

#### `s2-06871e0` · L1 · Work step by step

- **Question:** A cup holds 250 mL. How much do 2 of these cups hold?
- **Answer:** 500 mL
- **Alts:** 500mL, 500, 500 millilitres, 500 milliliters, 0.5 L, 0.5L, 0.5 litres, 0.5 liters, .5 L, 1/2 L
- **Hint:** 2 × 250 = 500. The 2 cups hold 500 mL.

#### `s2-1mulfcv` · L2 · Convert units first

- **Question:** A 2 L bottle of juice is poured into glasses that hold 400 mL each. How many glasses are filled?
- **Answer:** 5
- **Alts:** 5 glass, 5 glasses
- **Hint:** 2 L = 2 000 mL. 2 000 ÷ 400 = 5. So 5 glasses are filled.

#### `s2-1eeh869` · L2 · Read the scale

- **Question:** How much more water is needed to fill this jug to 1 L?
- **Answer:** 450 mL
- **Alts:** 450mL, 450, 450 millilitres, 450 milliliters, 0.45 L, 0.45L, 0.45 litres, 0.45 liters, .45 L
- **Figure:** measuring jug to 1 000 mL, numbered every 250 mL, marks every 50 mL, water at 550 mL (REQUIRED)
- **Hint:** The numbers go up in 250 mL with 5 gaps, so each small mark is 50 mL. The water is at 500 + 50 = 550 mL. 1 L = 1 000 mL, and 1 000 − 550 = 450 mL.

#### `s2-0q2o555` · L2 · Count in layers / Visualise

- **Question:** Each cube is 1 cm³. Every cube rests on the table or on another cube. What is the volume of this block?
- **Answer:** 12 cm³
- **Alts:** 12 cm3, 12, 12 cubic cm, 12 cubic centimetres, 12 cubic centimeters, 12 cubes
- **Figure:** unit cubes, stack heights (back row first) 2, 2, 2 / 2, 2, 2 (REQUIRED)
- **Hint:** Each layer has 2 rows of 3 cubes: 2 × 3 = 6 cubes. There are 2 layers: 2 × 6 = 12 cubes. The volume is 12 cm³.

#### `s2-1ln0nij` · L2 · Convert units first

- **Question:** Write 1 L 250 mL in millilitres.
- **Answer:** 1 250 mL
- **Alts:** 1 250mL, 1 250, 1 250 millilitres, 1 250 milliliters, 1250 mL, 1250
- **Hint:** 1 L = 1 000 mL. 1 000 + 250 = 1 250 mL.

#### `s2-1fz7llw` · L2 · Convert units first

- **Question:** A jug holds 1.5 L of water. Mia pours out 700 mL. How much water is left, in millilitres?
- **Answer:** 800 mL
- **Alts:** 800mL, 800, 800 millilitres, 800 milliliters
- **Hint:** 1.5 L = 1 500 mL. 1 500 − 700 = 800. So 800 mL is left.

#### `s2-0h70gja` · L2 · Read the scale

- **Question:** How many litres of water are in this jug?
- **Answer:** 1.75 L
- **Alts:** 1.75L, 1.75, 1.75 litres, 1.75 liters, 1 3/4 L
- **Figure:** measuring jug to 3 L, numbered every 1 L, marks every 0.25 L, water at 1.75 L (REQUIRED)
- **Hint:** The numbers go up in 1 L with 4 gaps, so each small mark is a quarter of a litre (0.25 L). The water is 3 marks above 1 L. 1 + 0.75 = 1.75 L.

#### `s2-0t65sx9` · L2 · Count in layers / Visualise

- **Question:** Every cube rests on the table or on another cube. How many more cubes would make this model into a block 3 cubes long, 2 wide and 2 high?
- **Answer:** 5
- **Alts:** 5 cube, 5 cubes
- **Figure:** unit cubes, stack heights (back row first) 2, 1, 2 / 1, 1, 0 (REQUIRED)
- **Hint:** The block has 3 × 2 × 2 = 12 cubes. The model has 2 + 1 + 2 + 1 + 1 = 7 cubes. 12 − 7 = 5 more cubes.

#### `s2-191pkua` · L2 · Convert units first

- **Question:** Which holds more: 3 bottles of 600 mL, or a jug of 2 L?
- **Answer:** the jug
- **Alts:** jug, the 2 L jug, a jug of 2 L
- **Hint:** 3 × 600 = 1 800 mL. 2 L = 2 000 mL. 2 000 mL is more, so the jug holds more.

#### `s2-1o7g4p4` · L3 · Convert units first

- **Question:** Ella fills a 2 L jug using a cup that holds 250 mL. How many cups of water does she pour in?
- **Options:** A 4 (used only 1 L) · **B 8** (right) · C 80 (used 1 L = 10 000 mL) · D 125 (divided 250 by 2) · E 500 (multiplied 2 by 250)
- **Answer:** B
- **Hint:** 2 L = 2 000 mL. 2 000 ÷ 250 = 8. So she pours 8 cups. So the answer is B: 8.

#### `s2-1tki1ma` · L3 · Count in layers / Visualise

- **Question:** Each cube is 1 cm³ and every cube rests on the table or on another cube. What is the volume of this shape?
- **Options:** A 8 cm³ (counted only the cubes in the top layer) · B 9 cm³ (counted the stacks, not the cubes) · **C 17 cm³** (right) · D 18 cm³ (thought every stack has 2 cubes) · E 34 cm³ (counted every cube twice)
- **Answer:** C
- **Figure:** unit cubes, stack heights (back row first) 2, 2, 2 / 2, 2, 2 / 2, 2, 1 (REQUIRED)
- **Hint:** Bottom layer: 3 rows of 3 = 9 cubes. Top layer: 9 − 1 = 8 cubes (one corner has no top cube). 9 + 8 = 17 cm³. So the answer is C: 17 cm³.

#### `s2-1fhh58e` · L3 · Read the scale

- **Question:** The water in this jug is shared equally between 3 bottles. How much water goes in each bottle?
- **Options:** A 225 mL (shared it between 4 bottles) · **B 300 mL** (right) · C 450 mL (shared it between 2 bottles) · D 900 mL (gave all the water) · E 2 700 mL (multiplied by 3)
- **Answer:** B
- **Figure:** measuring jug to 1 000 mL, numbered every 200 mL, marks every 50 mL, water at 900 mL (REQUIRED)
- **Hint:** The numbers go up in 200 mL with 4 gaps, so each small mark is 50 mL. The water is at 800 + 100 = 900 mL. 900 ÷ 3 = 300 mL. So the answer is B: 300 mL.

#### `s2-0vuz96a` · L3 · Convert units first

- **Question:** Which amount is the most?
- **Options:** **A 1.2 L** (right) · B 1 050 mL (compared 50 with 2 without changing the units) · C 1 L 30 mL (thought 30 mL is more than 0.2 L because 30 is more than 2) · D 1 100 mL (thought 1.2 L means 1 L 2 mL) · E 1 L 9 mL (read 1 L 9 mL as 1.9 L)
- **Answer:** A
- **Hint:** Change each one to millilitres: 1.2 L = 1 200 mL, 1 050 mL, 1 L 30 mL = 1 030 mL, 1 100 mL and 1 L 9 mL = 1 009 mL. 1 200 mL is the most. So 1.2 L is the most. So the answer is A: 1.2 L.

#### `s2-0czpw29` · L3 · Convert units first

- **Question:** A tank holds 10 L. It has 3 L 400 mL of water in it. How much more water is needed to fill it?
- **Options:** A 13 400 mL (added instead of taking away) · B 7 600 mL (took 3 from 10 and 400 from 1 000 without regrouping) · C 7 400 mL (took away the litres but kept the 400 mL) · **D 6 600 mL** (right) · E 3 400 mL (gave the water already in the tank)
- **Answer:** D
- **Hint:** 10 L = 10 000 mL and 3 L 400 mL = 3 400 mL. 10 000 − 3 400 = 6 600. So 6 600 mL more is needed. So the answer is D: 6 600 mL.

#### `s2-10dxpze` · L3 · Visualise

- **Question:** A large cube is made from 1 cm cubes. It is 3 cubes long, 3 wide and 3 high. How many of the small cubes are hidden inside, not touching the outside?
- **Options:** A 0 (thought every cube touches the outside) · **B 1** (right) · C 9 (counted the whole middle layer) · D 26 (gave the cubes on the outside) · E 27 (gave all the cubes)
- **Answer:** B
- **Hint:** The large cube has 3 × 3 × 3 = 27 cubes. Only the cube in the very middle of the middle layer touches no outside face. So 1 cube is hidden. So the answer is B: 1.

### Unit 19 Mass (MA2-NSM-01, Part A/B, Years 3–4)

Summary cards: Grams and kilograms; Reading a scale dial; Balancing; Comparing masses.

#### `s2-06kb7vb` · L1 · Convert units first

- **Question:** How many grams are in one and a half kilograms?
- **Answer:** 1 500 g
- **Alts:** 1 500g, 1 500, 1 500 grams, 1500 g, 1500
- **Hint:** 1 kg = 1 000 g and half a kilogram = 500 g. 1 000 + 500 = 1 500 g.

#### `s2-15fn59e` · L1 · Convert units first

- **Question:** How many grams are in a quarter of a kilogram?
- **Answer:** 250 g
- **Alts:** 250g, 250, 250 grams
- **Hint:** 1 kg = 1 000 g. A quarter of 1 000 is 1 000 ÷ 4 = 250. So a quarter of a kilogram is 250 g.

#### `s2-0wx4fnp` · L1 · Read the scale

- **Question:** How heavy is the bag of carrots, in grams?
- **Answer:** 650 g
- **Alts:** 650g, 650, 650 grams
- **Figure:** scale dial to 1 000 g, numbered every 200 g, marks every 50 g, pointer at 650 g (REQUIRED)
- **Hint:** The numbers go up in 200 g with 4 gaps, so each small mark is 50 g. The pointer is 1 mark past 600. 600 + 50 = 650 g.

#### `s2-0whhq51` · L1 · Read the scale

- **Question:** How heavy is the pumpkin?
- **Answer:** 3.5 kg
- **Alts:** 3.5kg, 3.5, 3.5 kilograms, 3 1/2 kg, 3 500 g, 3 500g, 3 500 grams, 3500 g, 3 kg 500 g, 3kg 500g, 3 kilograms 500 grams
- **Figure:** scale dial to 5 kg, numbered every 1 kg, marks every 0.5 kg, pointer at 3.5 kg (REQUIRED)
- **Hint:** The numbers go up in 1 kg with 2 gaps, so each small mark is half a kilogram. The pointer is halfway between 3 and 4. The pumpkin is 3.5 kg (three and a half kilograms).

#### `s2-0n2b6s6` · L1 · Convert units first

- **Question:** Write 2 kg in grams.
- **Answer:** 2 000 g
- **Alts:** 2 000g, 2 000, 2 000 grams, 2000 g, 2000
- **Hint:** 1 kg = 1 000 g. 2 × 1 000 = 2 000, so 2 kg = 2 000 g.

#### `s2-1jftu79` · L1 · Convert units first

- **Question:** Which unit would you use for the mass of a big bag of potatoes: g or kg?
- **Answer:** kg
- **Alts:** kilograms, kilogram
- **Hint:** A big bag of potatoes is heavy. Grams are for light things, like a pencil. Use kilograms (kg).

#### `s2-06xn1pa` · L1 · Convert units first

- **Question:** Write 3 000 g in kilograms.
- **Answer:** 3 kg
- **Alts:** 3kg, 3, 3 kilograms
- **Hint:** 1 000 g = 1 kg. 3 000 ÷ 1 000 = 3, so 3 000 g = 3 kg.

#### `s2-1gpghto` · L1 · Work step by step

- **Question:** A book has a mass of 400 g. What is the mass of 2 of these books?
- **Answer:** 800 g
- **Alts:** 800g, 800, 800 grams, 0.8 kg, 0.8kg, 0.8 kilograms, .8 kg
- **Hint:** 2 × 400 = 800. The 2 books have a mass of 800 g.

#### `s2-0lv7dhf` · L2 · Convert units first

- **Question:** Which is heavier: 1 kg 200 g or 1 050 g?
- **Answer:** 1 kg 200 g
- **Alts:** 1kg 200g, 1 kg 200g, 1 200 g, 1200 g, 1200g
- **Hint:** 1 kg 200 g = 1 000 + 200 = 1 200 g. 1 200 g is more than 1 050 g. So 1 kg 200 g is heavier.

#### `s2-0xeaoul` · L2 · Convert units first

- **Question:** A bag of flour has a mass of 2 kg. Ravi uses 750 g. How much flour is left, in grams?
- **Answer:** 1 250 g
- **Alts:** 1 250g, 1 250, 1 250 grams, 1250 g, 1250
- **Hint:** 2 kg = 2 000 g. 2 000 − 750 = 1 250. So 1 250 g is left.

#### `s2-0757s3c` · L2 · Read the scale

- **Question:** How much heavier than 1 kg is this parcel? Give your answer in grams.
- **Answer:** 700 g
- **Alts:** 700g, 700, 700 grams
- **Figure:** scale dial to 2 000 g, numbered every 500 g, marks every 100 g, pointer at 1 700 g (REQUIRED)
- **Hint:** The numbers go up in 500 g with 5 gaps, so each small mark is 100 g. The pointer is 2 marks past 1 500: 1 700 g. 1 700 − 1 000 = 700 g.

#### `s2-1nmwkr4` · L2 · Convert units first

- **Question:** Two melons each have a mass of three quarters of a kilogram. What is their total mass in grams?
- **Answer:** 1 500 g
- **Alts:** 1 500g, 1 500, 1 500 grams, 1500 g, 1500
- **Hint:** Three quarters of a kilogram is 750 g. 750 + 750 = 1 500 g.

#### `s2-1neyv3a` · L2 · Balance reasoning

- **Question:** 4 tins that are all the same have a total mass of 2 kg. What is the mass of one tin, in grams?
- **Answer:** 500 g
- **Alts:** 500g, 500, 500 grams
- **Hint:** 2 kg = 2 000 g. 2 000 ÷ 4 = 500. One tin is 500 g.

#### `s2-05i8xjt` · L2 · Balance reasoning

- **Question:** 3 blocks that are all the same balance a 900 g mass. What is the mass of one block?
- **Answer:** 300 g
- **Alts:** 300g, 300, 300 grams, 0.3 kg, 0.3kg, 0.3 kilograms, .3 kg
- **Hint:** The 3 blocks together are 900 g. 900 ÷ 3 = 300. One block is 300 g.

#### `s2-13jo5ir` · L2 · Read the scale

- **Question:** How heavy is this bag of rice, in grams?
- **Answer:** 1 750 g
- **Alts:** 1 750g, 1 750, 1 750 grams, 1750 g, 1750
- **Figure:** scale dial to 5 kg, numbered every 1 kg, marks every 0.25 kg, pointer at 1.75 kg (REQUIRED)
- **Hint:** The numbers go up in 1 kg with 4 gaps, so each small mark is a quarter of a kilogram. The pointer is 3 marks past 1: 1 and three quarter kilograms. 1 000 + 750 = 1 750 g.

#### `s2-0maom2j` · L2 · Convert units first

- **Question:** A dog has a mass of 12 kg 300 g. A cat has a mass of 4 kg 500 g. How much heavier is the dog, in grams?
- **Answer:** 7 800 g
- **Alts:** 7 800g, 7 800, 7 800 grams, 7800 g, 7800
- **Hint:** 12 kg 300 g = 12 300 g and 4 kg 500 g = 4 500 g. 12 300 − 4 500 = 7 800. The dog is 7 800 g heavier.

#### `s2-0cyr3gj` · L3 · Balance reasoning

- **Question:** 2 pineapples balance 6 apples. Each apple has a mass of 150 g. What is the mass of one pineapple?
- **Options:** A 75 g (divided 150 by 2) · B 300 g (used 2 apples for each pineapple) · **C 450 g** (right) · D 900 g (gave the mass of both pineapples) · E 1 800 g (multiplied by 2 instead of dividing)
- **Answer:** C
- **Hint:** 6 apples: 6 × 150 = 900 g. The 2 pineapples are 900 g together. 900 ÷ 2 = 450 g. So the answer is C: 450 g.

#### `s2-06xtd4k` · L3 · Work step by step

- **Question:** A box of 5 mangoes has a mass of 1 kg 700 g. The empty box has a mass of 200 g. What is the mass of one mango?
- **Options:** A 1 500 g (gave the mass of all the mangoes) · B 380 g (added the box instead of taking it away) · C 340 g (forgot to take away the box) · **D 300 g** (right) · E 140 g (took the box away from one mango)
- **Answer:** D
- **Hint:** 1 kg 700 g = 1 700 g. Mangoes: 1 700 − 200 = 1 500 g. 1 500 ÷ 5 = 300 g. So the answer is D: 300 g.

#### `s2-0vfrz2g` · L3 · Read the scale

- **Question:** The dial shows a bag of apples. 3 more apples of 120 g each are put in the bag. What will the dial show then?
- **Options:** A 360 g (gave only the mass of the apples put in) · B 670 g (added only one apple) · C 850 g (used 100 g for each apple) · **D 910 g** (right) · E 960 g (read the pointer as 600)
- **Answer:** D
- **Figure:** scale dial to 1 000 g, numbered every 200 g, marks every 50 g, pointer at 550 g (REQUIRED)
- **Hint:** The numbers go up in 200 g with 4 gaps, so each small mark is 50 g. The pointer is at 500 + 50 = 550 g. 3 × 120 = 360, and 550 + 360 = 910 g. So the answer is D: 910 g.

#### `s2-0nkz7kc` · L3 · Convert units first

- **Question:** Which mass is the heaviest?
- **Options:** **A 2.5 kg** (right) · B 2 kg 50 g (thought 50 g is more than 0.5 kg because 50 is more than 5) · C 2 100 g (chose the biggest number without changing the units) · D two and a quarter kilograms (thought a quarter is more than a half) · E 2 kg 400 g (thought 2.5 kg means 2 kg 5 g)
- **Answer:** A
- **Hint:** Change each one to grams: 2 050 g, 2 500 g, 2 100 g, 2 250 g and 2 400 g. 2 500 g is the heaviest. So 2.5 kg is the heaviest. So the answer is A: 2.5 kg.

#### `s2-0mu1q4v` · L3 · Balance reasoning

- **Question:** 4 oranges have a mass of 1 kg. 5 lemons also have a mass of 1 kg. How much heavier is one orange than one lemon?
- **Options:** A 1 g (took 4 from 5) · **B 50 g** (right) · C 200 g (gave the mass of one lemon) · D 250 g (gave the mass of one orange) · E 450 g (added the two masses)
- **Answer:** B
- **Hint:** One orange: 1 000 ÷ 4 = 250 g. One lemon: 1 000 ÷ 5 = 200 g. 250 − 200 = 50 g. So the answer is B: 50 g.

#### `s2-04nxrpn` · L3 · Work step by step

- **Question:** Lucas packs a bag of 18 kg for a trip. The limit is 20 kg. He adds 3 books of 750 g each. Which is true?
- **Options:** A It is under the limit by 1 250 g. (added only one book) · B It is under the limit by 500 g. (added only 2 books) · C It is over the limit by 2 250 g. (gave the mass of the books) · D It is exactly at the limit. (thought 3 books of 750 g make 2 kg) · **E It is over the limit by 250 g.** (right)
- **Answer:** E
- **Hint:** 3 × 750 = 2 250 g. 18 kg = 18 000 g, and 18 000 + 2 250 = 20 250 g. 20 kg = 20 000 g, so the bag is 250 g over. So the answer is E: It is over the limit by 250 g..

### Unit 20 Time (MA2-NSM-02, Part A/B, Years 3–4)

Summary cards: Reading an analog clock; Units of time; How long something takes; am and pm.

#### `s2-0yr0f67` · L1 · Read the scale

- **Question:** What time does the clock show?
- **Answer:** 3:00
- **Alts:** 3 o'clock, three o'clock, 3 oclock, 3
- **Figure:** clock, hands at 3:00 (REQUIRED)
- **Hint:** The long hand points to 12: that means o'clock. The short hand points to 3. The time is 3 o'clock (3:00).

#### `s2-1aaw1h4` · L1 · Read the scale

- **Question:** What time does this clock show?
- **Answer:** 7:30
- **Alts:** half past 7, half past seven
- **Figure:** clock, hands at 7:30 (REQUIRED)
- **Hint:** The long hand points to 6: 6 × 5 = 30 minutes past. The short hand is halfway between 7 and 8. The time is half past 7 (7:30).

#### `s2-0pl2l5p` · L1 · Read the scale

- **Question:** Write the time shown on this clock.
- **Answer:** 10:15
- **Alts:** quarter past 10, a quarter past 10, quarter past ten, a quarter past ten
- **Figure:** clock, hands at 10:15 (REQUIRED)
- **Hint:** The long hand points to 3: 3 × 5 = 15 minutes past. The short hand is just past 10. The time is a quarter past 10 (10:15).

#### `s2-1qsgw9h` · L1 · Convert units first

- **Question:** How many minutes are in 2 hours?
- **Answer:** 120 minutes
- **Alts:** 120 min, 120 mins, 120
- **Hint:** 1 hour = 60 minutes. 2 × 60 = 120 minutes.

#### `s2-02tu55v` · L1 · Convert units first

- **Question:** How many seconds are in 1 minute?
- **Answer:** 60 seconds
- **Alts:** 60 s, 60 sec, 60 secs, 60
- **Hint:** 1 minute = 60 seconds.

#### `s2-18brfpg` · L1 · Work step by step

- **Question:** A TV show starts at 4:00 pm and lasts 30 minutes. What time does it end?
- **Answer:** 4:30 pm
- **Alts:** (none)
- **Hint:** Count on 30 minutes from 4:00 pm. The show ends at 4:30 pm.

#### `s2-06aqh2z` · L1 · Convert units first

- **Question:** How many hours are in 1 day?
- **Answer:** 24 hours
- **Alts:** 24 h, 24 hr, 24 hrs, 24
- **Hint:** There are 24 hours in 1 day.

#### `s2-1lms7rd` · L1 · Read the scale

- **Question:** What time does the clock show? Write it as a digital time.
- **Answer:** 8:45
- **Alts:** (none)
- **Figure:** clock, hands at 8:45 (REQUIRED)
- **Hint:** The long hand points to 9: 9 × 5 = 45 minutes past. The short hand is nearly at 9, so it is still 8 something. The time is 8:45.

#### `s2-0hdiil4` · L2 · Work step by step

- **Question:** Swimming starts at 3:50 pm and lasts 25 minutes. When does it finish?
- **Answer:** 4:15 pm
- **Alts:** (none)
- **Hint:** 3:50 pm to 4:00 pm is 10 minutes. 25 − 10 = 15 minutes more. It finishes at 4:15 pm.

#### `s2-19nj211` · L2 · Work step by step

- **Question:** A movie starts at 2:30 pm and ends at 4:10 pm. How long is the movie?
- **Answer:** 1 h 40 min
- **Alts:** 1 h 40 mins, 1 h 40 minutes, 1 hr 40 min, 1 hr 40 mins, 1 hr 40 minutes, 1 hrs 40 min, 1 hrs 40 mins, 1 hrs 40 minutes, 1 hour 40 min, 1 hour 40 mins, 1 hour 40 minutes, 1 hour and 40 minutes, 1h 40min, 1h40min, 1 hour 40, 1 hr 40, 1 h 40, 1h40m, 1h 40m, 1 h 40 m, 1 hour and 40 min, 100 minutes, 100 min, 100 mins, 100
- **Hint:** 2:30 pm to 3:30 pm is 1 hour. 3:30 pm to 4:10 pm is 40 minutes. The movie is 1 h 40 min (100 minutes).

#### `s2-1war9ox` · L2 · Work step by step

- **Question:** How many minutes are there from 8:40 am to 9:15 am?
- **Answer:** 35 minutes
- **Alts:** 35 min, 35 mins, 35
- **Hint:** 8:40 am to 9:00 am is 20 minutes. 9:00 am to 9:15 am is 15 minutes. 20 + 15 = 35 minutes.

#### `s2-0ujh7qd` · L2 · Work step by step

- **Question:** Jack's bus leaves at 7:55 am. The trip takes 25 minutes. When does he arrive?
- **Answer:** 8:20 am
- **Alts:** (none)
- **Hint:** 7:55 am to 8:00 am is 5 minutes. 25 − 5 = 20 minutes more. He arrives at 8:20 am.

#### `s2-157evgw` · L2 · Work step by step

- **Question:** This clock shows when Mia starts her homework. She works for 45 minutes. What time does she finish?
- **Answer:** 3:20
- **Alts:** (none)
- **Figure:** clock, hands at 2:35 (REQUIRED)
- **Hint:** The long hand points to 7: 35 minutes past. The short hand is between 2 and 3, so she starts at 2:35. 2:35 to 3:00 is 25 minutes, and 45 − 25 = 20 minutes more. She finishes at 3:20.

#### `s2-1ehj06i` · L2 · Convert units first

- **Question:** A song is 3 minutes and 20 seconds long. How many seconds is that?
- **Answer:** 200 seconds
- **Alts:** 200 s, 200 sec, 200 secs, 200
- **Hint:** 3 minutes = 3 × 60 = 180 seconds. 180 + 20 = 200 seconds.

#### `s2-0omue4f` · L2 · Convert units first

- **Question:** Lunch is 1 hour and 15 minutes long. How many minutes is that?
- **Answer:** 75 minutes
- **Alts:** 75 min, 75 mins, 75
- **Hint:** 1 hour = 60 minutes. 60 + 15 = 75 minutes.

#### `s2-0z05vg3` · L2 · Work step by step

- **Question:** A train leaves at 10:40 am and arrives at 1:05 pm. How long is the trip?
- **Answer:** 2 h 25 min
- **Alts:** 2 h 25 mins, 2 h 25 minutes, 2 hr 25 min, 2 hr 25 mins, 2 hr 25 minutes, 2 hrs 25 min, 2 hrs 25 mins, 2 hrs 25 minutes, 2 hours 25 min, 2 hours 25 mins, 2 hours 25 minutes, 2 hours and 25 minutes, 2h 25min, 2h25min, 2 hours 25, 2 hr 25, 2 h 25, 2h25m, 2h 25m, 2 h 25 m, 2 hours and 25 min, 145 minutes, 145 min, 145 mins, 145
- **Hint:** 10:40 am to 11:00 am is 20 minutes. 11:00 am to 1:00 pm is 2 hours, then 5 more minutes. 2 h + 20 min + 5 min = 2 h 25 min (145 minutes).

#### `s2-1vm4885` · L3 · Work step by step

- **Question:** A cake goes into the oven at 5:35 pm and bakes for 1 hour and 40 minutes. When does it come out?
- **Options:** **A 7:15 pm** (right) · B 6:75 pm (added the minutes without changing 60 minutes into an hour) · C 7:15 am (changed pm to am) · D 6:15 pm (added only the 40 minutes) · E 7:55 pm (thought 1 hour and 40 minutes is 140 minutes)
- **Answer:** A
- **Hint:** 5:35 pm plus 1 hour is 6:35 pm. 6:35 pm to 7:00 pm is 25 minutes, and 40 − 25 = 15 minutes more. It comes out at 7:15 pm. So the answer is A: 7:15 pm.

#### `s2-1k394iw` · L3 · Working backwards

- **Question:** Football training lasts 1 hour and 30 minutes. It ends at 5:10 pm. When did it start?
- **Options:** A 4:40 pm (took away only the 30 minutes) · B 6:40 pm (added instead of taking away) · C 3:80 pm (took 1.30 from 5.10 as if they were decimals) · D 3:40 am (changed pm to am) · **E 3:40 pm** (right)
- **Answer:** E
- **Hint:** 5:10 pm take away 1 hour is 4:10 pm. 4:10 pm take away 30 minutes is 3:40 pm. So training started at 3:40 pm. So the answer is E: 3:40 pm.

#### `s2-0ecfstp` · L3 · Convert units first

- **Question:** Liam ran a race in 2 minutes and 15 seconds. Priya took 150 seconds. How many seconds faster was Liam?
- **Options:** **A 15** (right) · B 30 (forgot the 15 seconds) · C 65 (used 100 seconds in a minute) · D 135 (gave Liam's time) · E 285 (added the two times)
- **Answer:** A
- **Hint:** 2 minutes and 15 seconds = 120 + 15 = 135 seconds. 150 − 135 = 15. Liam was 15 seconds faster. So the answer is A: 15.

#### `s2-06plvea` · L3 · Read the scale

- **Question:** What time is shown on this clock?
- **Options:** A 5:40 (read the hour as 5 because the short hand is close to 5) · B 8:20 (mixed up the two hands) · C 4:20 (counted the minutes the wrong way round from 12) · D 5:20 (read "20 to 5" as 5:20) · **E 4:40** (right)
- **Answer:** E
- **Figure:** clock, hands at 4:40 (REQUIRED)
- **Hint:** The long hand points to 8: 8 × 5 = 40 minutes past. The short hand has not reached 5 yet, so the hour is 4. The time is 4:40. So the answer is E: 4:40.

#### `s2-0ed3840` · L3 · Work step by step

- **Question:** A school day runs from 8:50 am to 3:10 pm. How long is that?
- **Options:** **A 6 h 20 min** (right) · B 5 h 40 min (took 3:10 away from 8:50) · C 7 h 20 min (counted 8 am to 3 pm as 7 hours, then added 20 minutes) · D 6 h 60 min (took 8.50 from 15.10 as if they were decimals) · E 12 h (added 8:50 and 3:10)
- **Answer:** A
- **Hint:** 8:50 am to 9:00 am is 10 minutes. 9:00 am to 3:00 pm is 6 hours, and 3:00 pm to 3:10 pm is 10 minutes. 6 h + 10 min + 10 min = 6 h 20 min. So the answer is A: 6 h 20 min.

#### `s2-0rra2ub` · L3 · Convert units first

- **Question:** How many minutes are in a quarter of an hour plus half an hour?
- **Options:** A 15 (gave only the quarter of an hour) · B 30 (gave only the half hour) · C 40 (thought a quarter of an hour is 10 minutes) · **D 45** (right) · E 75 (used 100 minutes in an hour)
- **Answer:** D
- **Hint:** A quarter of an hour is 60 ÷ 4 = 15 minutes. Half an hour is 60 ÷ 2 = 30 minutes. 15 + 30 = 45 minutes. So the answer is D: 45.

### Unit 21 Collecting data and drawing graphs (MA2-DATA-01, Part A/B, Years 3–4)

Summary cards: Tally marks; Column graphs and their scale; Picture graphs and their key; Drawing a graph.

#### `s2-0586vxv` · L1 · Count systematically

- **Question:** A tally has 3 groups of 5 and 4 more marks. What number does it show?
- **Answer:** 19
- **Alts:** (none)
- **Hint:** Count the groups in fives: 5, 10, 15. Then add the 4 extra marks: 15 + 4 = 19.

#### `s2-14l3d88` · L1 · Read the scale

- **Question:** The picture graph shows the pets of some students. How many students have cats?
- **Answer:** 6
- **Alts:** 6 student, 6 students
- **Figure:** picture graph, each circle 2 students: Dogs 8, Cats 6, Fish 3, Birds 4 (REQUIRED)
- **Hint:** Each circle stands for 2 students. The Cats row has 3 circles. 3 × 2 = 6 students.

#### `s2-0oygym3` · L1 · Read the scale

- **Question:** The column graph shows the favourite fruit of some students. How many students chose banana?
- **Answer:** 6
- **Alts:** 6 student, 6 students
- **Figure:** column graph (Number of students by Fruit, scale in 2s): Apple 10, Banana 6, Orange 8, Pear 4 (REQUIRED)
- **Hint:** The scale goes up in 2s. The Banana bar reaches the grid line for 6. So 6 students chose banana.

#### `s2-1cid1qi` · L1 · Read the scale

- **Question:** In a picture graph, each circle stands for 5 cars. How many circles are needed to show 20 cars?
- **Answer:** 4
- **Alts:** 4 circle, 4 circles
- **Hint:** Each circle is 5 cars. 20 ÷ 5 = 4. So 4 circles are needed.

#### `s2-1h5xja0` · L1 · Read the scale

- **Question:** The dot plot shows how many brothers and sisters some students have. Each dot is one student. How many students have 3 brothers and sisters?
- **Answer:** 3
- **Alts:** 3 student, 3 students
- **Figure:** dot plot of Number of brothers and sisters, 0 to 5: 1 above 0, 4 above 1, 5 above 2, 3 above 3, 1 above 4 (REQUIRED)
- **Hint:** Find 3 on the line. Count the dots above it: 3 dots. So 3 students have 3 brothers and sisters.

#### `s2-10fejii` · L1 · Count systematically

- **Question:** In a survey, 7 students chose red, 5 chose blue and 9 chose green. How many students answered the survey?
- **Answer:** 21
- **Alts:** 21 student, 21 students
- **Hint:** Add the three groups. 7 + 5 + 9 = 21 students.

#### `s2-0yaa8sv` · L1 · Read the scale

- **Question:** The picture graph shows the books borrowed from a library. How many books were borrowed on Tuesday?
- **Answer:** 7
- **Alts:** 7 book, 7 books
- **Figure:** picture graph, each circle 2 books: Monday 10, Tuesday 7, Wednesday 4 (REQUIRED)
- **Hint:** Each circle stands for 2 books, so a half circle is 1 book. Tuesday has 3 whole circles and a half circle. 3 × 2 + 1 = 7 books.

#### `s2-0q2l1zz` · L1 · Count systematically

- **Question:** Sam asks 20 students for their favourite colour. What is a quick way to record each answer as he hears it: tally marks or full sentences?
- **Answer:** tally marks
- **Alts:** tally, a tally, tallies, tally mark
- **Hint:** Writing a sentence for each answer is slow. A tally mark for each answer is quick, and the groups of 5 are easy to count. Use tally marks.

#### `s2-1yta0lx` · L2 · Read the scale

- **Question:** The picture graph shows how some students get to school. How many more students walk than ride a bike?
- **Answer:** 8
- **Alts:** 8 student, 8 students, 8 more student, 8 more students
- **Figure:** picture graph, each circle 4 students: Walk 12, Bus 8, Car 10, Bike 4 (REQUIRED)
- **Hint:** Each circle stands for 4 students. Walk: 3 circles = 12 students. Bike: 1 circle = 4 students. 12 − 4 = 8 more students.

#### `s2-0pt5bqy` · L2 · Read the scale

- **Question:** The column graph shows the favourite sport of some students. How many students were asked altogether?
- **Answer:** 70
- **Alts:** 70 student, 70 students
- **Figure:** column graph (Number of students by Sport, scale in 5s): Soccer 25, Netball 15, Cricket 20, Tennis 10 (REQUIRED)
- **Hint:** The scale goes up in 5s. Soccer 25, Netball 15, Cricket 20, Tennis 10. 25 + 15 + 20 + 10 = 70 students.

#### `s2-13iskd8` · L2 · Read the scale

- **Question:** Each circle in a picture graph stands for 4 students. How many circles show 18 students?
- **Answer:** 4.5
- **Alts:** 4.5 circle, 4.5 circles, 4 1/2, 4 and a half, four and a half
- **Hint:** 18 ÷ 4 = 4 with 2 left over. 2 is half of 4, so draw a half circle. That is 4 and a half circles (4.5).

#### `s2-0buuk0d` · L2 · Work step by step

- **Question:** One tally shows 4 groups of 5 and 3 more marks. Another shows 2 groups of 5 and 4 more marks. What is the difference between them?
- **Answer:** 9
- **Alts:** (none)
- **Hint:** First tally: 4 × 5 + 3 = 23. Second tally: 2 × 5 + 4 = 14. 23 − 14 = 9.

#### `s2-0l1da92` · L2 · Count systematically

- **Question:** The dot plot shows how many brothers and sisters some students have. Each dot is one student. How many students are in the survey?
- **Answer:** 14
- **Alts:** 14 student, 14 students
- **Figure:** dot plot of Number of brothers and sisters, 0 to 5: 1 above 0, 4 above 1, 5 above 2, 3 above 3, 1 above 4 (REQUIRED)
- **Hint:** Count the dots above each number: 1, 4, 5, 3 and 1. 1 + 4 + 5 + 3 + 1 = 14 students.

#### `s2-06sjl68` · L2 · Read the scale

- **Question:** The picture graph shows the tickets sold for a school play. How many tickets were sold on Friday and Sunday together?
- **Answer:** 80
- **Alts:** 80 ticket, 80 tickets
- **Figure:** picture graph, each circle 10 tickets: Friday 35, Saturday 60, Sunday 45 (REQUIRED)
- **Hint:** Each circle stands for 10 tickets, so a half circle is 5. Friday: 3 and a half circles = 35. Sunday: 4 and a half circles = 45. 35 + 45 = 80 tickets.

#### `s2-1tmktnk` · L2 · Read the scale

- **Question:** The column graph shows the favourite fruit of some students. How many more students chose the most popular fruit than the least popular?
- **Answer:** 6
- **Alts:** 6 student, 6 students, 6 more student, 6 more students
- **Figure:** column graph (Number of students by Fruit, scale in 2s): Apple 10, Banana 6, Orange 8, Pear 4 (REQUIRED)
- **Hint:** The scale goes up in 2s. The tallest bar is Apple, 10. The shortest is Pear, 4. 10 − 4 = 6 more students.

#### `s2-0lhnp5a` · L2 · Read the scale

- **Question:** A class has 6 dogs, 4 cats and 2 fish as pets. They draw a picture graph where each symbol stands for 2 pets. How many symbols do they draw altogether?
- **Answer:** 6
- **Alts:** 6 symbol, 6 symbols
- **Hint:** Dogs: 6 ÷ 2 = 3 symbols. Cats: 4 ÷ 2 = 2 symbols. Fish: 2 ÷ 2 = 1 symbol. 3 + 2 + 1 = 6 symbols.

#### `s2-1rfw1it` · L3 · Read the scale

- **Question:** On a column graph the scale goes up in 4s. A bar ends halfway between the grid lines for 8 and 12. What number does the bar show?
- **Options:** A 12 (read the grid line above) · **B 10** (right) · C 9 (thought halfway is one more than 8) · D 8 (read the grid line below) · E 6 (took half of 12)
- **Answer:** B
- **Hint:** The grid lines for 8 and 12 are 4 apart. Half of 4 is 2. 8 + 2 = 10. So the answer is B: 10.

#### `s2-0jwv74c` · L3 · Read the scale

- **Question:** The picture graph shows the colours of the cars in a car park. How many cars are there altogether?
- **Options:** A 14 (counted the circles, not the cars) · B 15 (gave only the biggest row) · C 28 (used 2 cars for each circle) · **D 42** (right) · E 56 (used 4 cars for each circle)
- **Answer:** D
- **Figure:** picture graph, each circle 3 cars: Red 12, Blue 9, Green 6, Yellow 15 (REQUIRED)
- **Hint:** Each circle stands for 3 cars. There are 4 + 3 + 2 + 5 = 14 circles. 14 × 3 = 42 cars. So the answer is D: 42.

#### `s2-10wq2pf` · L3 · Read the scale

- **Question:** Zara makes a picture graph. Each symbol stands for 4 children. How many symbols does she draw to show 26 children?
- **Options:** A 26 symbols (drew one symbol for each child) · B 6 symbols (left out the half symbol) · C 7 symbols (rounded up to a whole symbol) · D 13 symbols (used 2 children for each symbol) · **E 6 and a half symbols** (right)
- **Answer:** E
- **Hint:** 26 ÷ 4 = 6 with 2 left over. 2 is half of 4, so the last symbol is a half symbol. She draws 6 and a half symbols. So the answer is E: 6 and a half symbols.

#### `s2-1st3d2d` · L3 · Read the scale

- **Question:** The dot plot shows the goals a team scored in each game. Each dot is one game. In how many games did the team score more than 2 goals?
- **Options:** A 3 (counted the numbers with dots, not the dots) · B 4 (counted only the games with 3 goals) · **C 7** (right) · D 10 (counted the games with 2 goals or fewer) · E 12 (counted 2 goals too)
- **Answer:** C
- **Figure:** dot plot of Goals scored in a game, 0 to 6: 2 above 0, 3 above 1, 5 above 2, 4 above 3, 2 above 4, 1 above 6 (REQUIRED)
- **Hint:** More than 2 goals means 3, 4, 5 or 6 goals. Dots: 4 above 3, 2 above 4, none above 5 and 1 above 6. 4 + 2 + 1 = 7 games. So the answer is C: 7.

#### `s2-1e7n3aj` · L3 · Count systematically

- **Question:** Ben uses tally marks in groups of 5. Which tally shows 38?
- **Options:** **A 7 groups of 5 and 3 more marks** (right) · B 3 groups of 5 and 8 more marks (used the digits 3 and 8 as they are) · C 6 groups of 5 and 8 more marks (stopped at 30 and added 8) · D 7 groups of 5 and 8 more marks (used the 8 of 38 as the extra marks) · E 3 groups of 10 and 8 more marks (counted in tens instead of fives)
- **Answer:** A
- **Hint:** 7 groups of 5 are 7 × 5 = 35. 38 − 35 = 3 more marks. So the tally is 7 groups of 5 and 3 more marks. So the answer is A: 7 groups of 5 and 3 more marks.

#### `s2-0ajb3x3` · L3 · Read the scale

- **Question:** The column graph shows the books borrowed from a library each day. On which day were twice as many books borrowed as on Wednesday?
- **Options:** A Tuesday (found 3 times as many) · B Thursday (read the Wednesday bar as 7) · C Friday (added 4 instead of doubling) · D Wednesday (chose the day in the question) · **E Monday** (right)
- **Answer:** E
- **Figure:** column graph (Number of books by Day, scale in 2s): Mon 12, Tue 18, Wed 6, Thu 14, Fri 10 (REQUIRED)
- **Hint:** The scale goes up in 2s. Wednesday is 6. Twice 6 is 12. The Monday bar reaches 12. So the answer is E: Monday.

### Unit 22 Reading tables, dot plots and column graphs (MA2-DATA-02, Part A/B, Years 3–4)

Summary cards: Reading a table; Dot plots; Comparing; Finding a missing value.

#### `s2-10it6vs` · L1 · Read the scale

- **Question:** The table shows the pets of some students. How many students have a cat?
- **Answer:** 7
- **Alts:** 7 student, 7 students
- **Figure:** table Pet / Number of students: Dog, 9; Cat, 7; Fish, 3; Bird, 2 (REQUIRED)
- **Hint:** Find the Cat row. Read across: 7. So 7 students have a cat.

#### `s2-1i7mk93` · L1 · Read the scale

- **Question:** The dot plot shows how many pets some students have. Each dot is one student. How many students have exactly 1 pet?
- **Answer:** 5
- **Alts:** 5 student, 5 students
- **Figure:** dot plot of Number of pets, 0 to 4: 3 above 0, 5 above 1, 4 above 2, 2 above 3 (REQUIRED)
- **Hint:** Find 1 on the line. There are 5 dots above it. So 5 students have 1 pet.

#### `s2-1u1era9` · L1 · Read the scale

- **Question:** The column graph shows how some students travel to school. How many students come by car?
- **Answer:** 9
- **Alts:** 9 student, 9 students
- **Figure:** column graph (Number of students by Travel, scale in 1s): Walk 8, Bus 5, Car 9, Bike 3 (REQUIRED)
- **Hint:** Find the Car bar. Its top is on the grid line for 9. So 9 students come by car.

#### `s2-0f15xn2` · L1 · Read the scale

- **Question:** Look at the dot plot of pets again. Which number of pets has the most dots above it?
- **Answer:** 1
- **Alts:** (none)
- **Figure:** dot plot of Number of pets, 0 to 4: 3 above 0, 5 above 1, 4 above 2, 2 above 3 (REQUIRED)
- **Hint:** Count the dots: 3 above 0, 5 above 1, 4 above 2 and 2 above 3. 5 is the most. So 1 pet has the most dots.

#### `s2-093fkqr` · L1 · Read the scale

- **Question:** The table shows the pets of some students. Which pet do the most students have?
- **Answer:** dog
- **Alts:** dogs, a dog
- **Figure:** table Pet / Number of students: Dog, 9; Cat, 7; Fish, 3; Bird, 2 (REQUIRED)
- **Hint:** Compare the numbers: 9, 7, 3 and 2. 9 is the biggest, in the Dog row. So the most students have a dog.

#### `s2-17k6oll` · L1 · Read the scale

- **Question:** The column graph shows how some students travel to school. Which way of travelling has the fewest students?
- **Answer:** bike
- **Alts:** by bike, a bike, bikes, ride a bike, cycling
- **Figure:** column graph (Number of students by Travel, scale in 1s): Walk 8, Bus 5, Car 9, Bike 3 (REQUIRED)
- **Hint:** The shortest bar is the fewest students. The Bike bar reaches only 3. So bike has the fewest.

#### `s2-0ff7o9m` · L1 · Read the scale

- **Question:** The table shows the answers of some students to the question "Do you have a pet?". How many girls said yes?
- **Answer:** 9
- **Alts:** 9 girl, 9 girls
- **Figure:** two-way table, rows Boys, Girls, Total; columns Yes, No, Total: 8, 5, 13 / 9, 6, 15 / 17, 11, 28 (REQUIRED)
- **Hint:** Find the Girls row. Read across to the Yes column: 9. So 9 girls said yes.

#### `s2-0qbrrs1` · L1 · Read the scale

- **Question:** Look at the dot plot of pets again. How many students have no pets?
- **Answer:** 3
- **Alts:** 3 student, 3 students
- **Figure:** dot plot of Number of pets, 0 to 4: 3 above 0, 5 above 1, 4 above 2, 2 above 3 (REQUIRED)
- **Hint:** No pets means 0 pets. There are 3 dots above 0. So 3 students have no pets.

#### `s2-0v71mpw` · L2 · Read the scale

- **Question:** The table shows the pets of some students. How many more students have a dog than a bird?
- **Answer:** 7
- **Alts:** 7 student, 7 students, 7 more student, 7 more students
- **Figure:** table Pet / Number of students: Dog, 9; Cat, 7; Fish, 3; Bird, 2 (REQUIRED)
- **Hint:** Dog: 9. Bird: 2. 9 − 2 = 7 more students.

#### `s2-0cmlj4c` · L2 · Read the scale

- **Question:** The dot plot shows how many pets some students have. How many students have 2 or more pets?
- **Answer:** 6
- **Alts:** 6 student, 6 students
- **Figure:** dot plot of Number of pets, 0 to 4: 3 above 0, 5 above 1, 4 above 2, 2 above 3 (REQUIRED)
- **Hint:** 2 or more pets means 2 pets or 3 pets. Dots: 4 above 2 and 2 above 3. 4 + 2 = 6 students.

#### `s2-1xmxp6f` · L2 · Read the scale

- **Question:** The column graph shows how some students travel to school. How many students are in the survey altogether?
- **Answer:** 25
- **Alts:** 25 student, 25 students
- **Figure:** column graph (Number of students by Travel, scale in 1s): Walk 8, Bus 5, Car 9, Bike 3 (REQUIRED)
- **Hint:** Walk 8, Bus 5, Car 9, Bike 3. 8 + 5 + 9 + 3 = 25 students.

#### `s2-084koq1` · L2 · Find the missing value

- **Question:** The table shows the answers of some students to the question "Can you swim?". How many girls said no?
- **Answer:** 6
- **Alts:** 6 girl, 6 girls
- **Figure:** two-way table, rows Boys, Girls, Total; columns Yes, No, Total: 7, 6, 13 / 10, ?, 16 / 17, 12, 29 (REQUIRED)
- **Hint:** The Girls row adds up to 16. 10 girls said yes. 16 − 10 = 6 girls said no.

#### `s2-0neb98y` · L2 · Find the missing value

- **Question:** 28 students choose a fruit: 11 choose apples, 9 choose bananas and the rest choose grapes. How many students choose grapes?
- **Answer:** 8
- **Alts:** 8 student, 8 students
- **Hint:** 11 + 9 = 20 students chose apples or bananas. 28 − 20 = 8. So 8 students choose grapes.

#### `s2-1ac6bk9` · L2 · Read the scale

- **Question:** The column graph shows the votes for a new team colour. How many fewer votes did blue get than red?
- **Answer:** 6
- **Alts:** 6 vote, 6 votes, 6 fewer vote, 6 fewer votes
- **Figure:** column graph (Number of votes by Colour, scale in 2s): Red 14, Blue 8, Green 10, Yellow 6 (REQUIRED)
- **Hint:** The scale goes up in 2s. Red 14 and Blue 8. 14 − 8 = 6 fewer votes.

#### `s2-0lfx047` · L2 · Read the scale

- **Question:** The dot plot shows the scores of some students in a quiz. Each dot is one student. How many students scored more than 3?
- **Answer:** 6
- **Alts:** 6 student, 6 students
- **Figure:** dot plot of Score out of 6, 0 to 6: 2 above 1, 3 above 2, 4 above 3, 3 above 4, 2 above 5, 1 above 6 (REQUIRED)
- **Hint:** More than 3 means 4, 5 or 6. Dots: 3 above 4, 2 above 5 and 1 above 6. 3 + 2 + 1 = 6 students.

#### `s2-16413ba` · L2 · Find the missing value

- **Question:** The table shows the favourite colours of 25 students. How many students chose blue?
- **Answer:** 11
- **Alts:** 11 student, 11 students
- **Figure:** table Colour / Number of students: Red, 6; Blue, ?; Green, 8; Total, 25 (REQUIRED)
- **Hint:** Red and green: 6 + 8 = 14. 25 − 14 = 11. So 11 students chose blue.

#### `s2-1rfdlh9` · L3 · Find the missing value

- **Question:** The table shows the favourite sport of 30 students. How many more students chose soccer than swimming?
- **Options:** **A 1** (right) · B 5 (took tennis away from soccer) · C 11 (gave the number for swimming) · D 18 (took soccer away from the total) · E 19 (added soccer and tennis)
- **Answer:** A
- **Figure:** table Sport / Number of students: Soccer, 12; Swimming, ?; Tennis, 7; Total, 30 (REQUIRED)
- **Hint:** Swimming: 30 − 12 − 7 = 11. Soccer: 12. 12 − 11 = 1 more student. So the answer is A: 1.

#### `s2-0rpt0y7` · L3 · Work step by step

- **Question:** The dot plot shows how many pets some students have. How many pets do the students have altogether?
- **Options:** A 38 (counted each pet twice) · **B 19** (right) · C 14 (counted the students, not the pets) · D 11 (counted the students who have a pet) · E 6 (added the numbers under the dots)
- **Answer:** B
- **Figure:** dot plot of Number of pets, 0 to 4: 3 above 0, 5 above 1, 4 above 2, 2 above 3 (REQUIRED)
- **Hint:** 5 students have 1 pet: 5. 4 students have 2 pets: 8. 2 students have 3 pets: 6. The 3 students with 0 pets add nothing. 5 + 8 + 6 = 19 pets. So the answer is B: 19.

#### `s2-104itaq` · L3 · Find the missing value

- **Question:** The table shows how some students get to school. How many girls walk?
- **Options:** A 7 (took 9 away from 16 (the boys who take the bus)) · **B 8** (right) · C 14 (gave the total number of girls) · D 17 (gave the total who walk) · E 26 (added 9 and 17)
- **Answer:** B
- **Figure:** two-way table, rows Boys, Girls, Total; columns Walk, Bus, Total: 9, ?, 16 / ?, 6, ? / 17, ?, 30 (REQUIRED)
- **Hint:** The Walk column adds up to 17. 9 boys walk. 17 − 9 = 8 girls walk. So the answer is B: 8.

#### `s2-1geumqh` · L3 · Read the scale

- **Question:** The column graph shows the books borrowed each day. How many more books were borrowed on the two busiest days than on the two quietest days?
- **Options:** A 8 (compared only the busiest and the quietest day) · B 10 (took Wednesday as a quiet day) · **C 12** (right) · D 18 (gave the two quietest days) · E 30 (gave the two busiest days)
- **Answer:** C
- **Figure:** column graph (Number of books by Day, scale in 2s): Mon 14, Tue 8, Wed 12, Thu 16, Fri 10 (REQUIRED)
- **Hint:** The busiest days are Thursday 16 and Monday 14: 16 + 14 = 30. The quietest days are Tuesday 8 and Friday 10: 8 + 10 = 18. 30 − 18 = 12 more books. So the answer is C: 12.

#### `s2-0iugvd7` · L3 · Find the missing value

- **Question:** 24 students chose a colour: 7 red, 5 blue, 4 green and the rest yellow. In a column graph with a scale that goes up in 2s, how many grid lines high is the yellow bar?
- **Options:** A 16 (multiplied by 2 instead of dividing) · B 12 (forgot the green students and the scale) · C 8 (gave the number of students, not grid lines) · D 6 (forgot the green students) · **E 4** (right)
- **Answer:** E
- **Hint:** Yellow: 24 − 7 − 5 − 4 = 8 students. Each grid line is 2 students. 8 ÷ 2 = 4 grid lines. So the answer is E: 4.

#### `s2-1mwcfny` · L3 · Read the scale

- **Question:** The table shows the favourite fruit of two classes. For which fruit is the difference between the two classes the biggest?
- **Options:** **A Banana** (right) · B Apple (chose the biggest number for Class 3A) · C Pear (chose the smallest difference) · D Apple and Banana (added the two classes and chose the biggest totals) · E None: the two classes are the same (compared the class totals (24 each))
- **Answer:** A
- **Figure:** table Fruit / Class 3A / Class 3B: Apple, 8, 6; Banana, 5, 9; Pear, 4, 4; Grape, 7, 5 (REQUIRED)
- **Hint:** Differences: Apple 8 − 6 = 2, Banana 9 − 5 = 4, Pear 4 − 4 = 0, Grape 7 − 5 = 2. 4 is the biggest. So Banana has the biggest difference. So the answer is A: Banana.

### Unit 23 Chance experiments (MA2-CHAN-01, Part A/B, Years 3–4)

Summary cards: Outcomes; Chance words; Recording results; Predicting.

#### `s2-0s1l8kw` · L1 · List systematically

- **Question:** You roll a normal dice. How many different outcomes are possible?
- **Answer:** 6
- **Alts:** 6 outcome, 6 outcomes
- **Hint:** A normal dice can land on 1, 2, 3, 4, 5 or 6. That is 6 outcomes.

#### `s2-0j9c2e1` · L1 · Use the fraction

- **Question:** This spinner has 5 equal parts and 2 of them are shaded. Is landing on a shaded part likely or unlikely?
- **Answer:** unlikely
- **Alts:** it is unlikely, it's unlikely, its unlikely, not likely, it is not likely, it's not likely, its not likely
- **Figure:** fraction circle, 5 equal parts, 2 shaded (HELPFUL)
- **Hint:** 2 parts out of 5 are shaded. That is less than half of the spinner. So landing on a shaded part is unlikely.

#### `s2-1q5n3ra` · L1 · Spot the structure

- **Question:** You roll a normal dice. Is rolling a 7 certain, likely, unlikely or impossible?
- **Answer:** impossible
- **Alts:** it is impossible, it's impossible, its impossible
- **Hint:** A normal dice has only 1 to 6 on it. There is no 7, so rolling a 7 is impossible.

#### `s2-18uuis9` · L1 · Spot the structure

- **Question:** A bag has only red marbles in it. You take one without looking. Is it certain, likely, unlikely or impossible that it is red?
- **Answer:** certain
- **Alts:** it is certain, it's certain, its certain
- **Hint:** Every marble in the bag is red. Whichever one you take, it must be red. So it is certain.

#### `s2-1grx74n` · L1 · Spot the structure

- **Question:** You toss a coin. Is getting heads more likely than, less likely than or equally likely as getting tails?
- **Answer:** equally likely
- **Alts:** it is equally likely, it's equally likely, its equally likely, even chance, it is even chance, it's even chance, its even chance, an even chance, it is an even chance, it's an even chance, its an even chance, 50/50, 50-50, 50 50, fifty-fifty, fifty fifty, a 50/50 chance
- **Hint:** A coin has 2 sides: heads and tails. Each side has the same chance. So heads and tails are equally likely.

#### `s2-0jggr5z` · L1 · Spot the structure

- **Question:** A bag has 9 blue counters and 1 yellow counter. You take one without looking. Which colour are you more likely to get?
- **Answer:** blue
- **Alts:** a blue counter, blue counter, blue one, the blue one, blue counters
- **Hint:** There are 9 blue counters and only 1 yellow one. There are more blue counters to pick from. So you are more likely to get blue.

#### `s2-06guluh` · L1 · List systematically

- **Question:** A spinner has the numbers 1 to 8 on 8 equal parts. How many different outcomes are possible?
- **Answer:** 8
- **Alts:** 8 outcome, 8 outcomes
- **Hint:** The spinner can land on 1, 2, 3, 4, 5, 6, 7 or 8. That is 8 outcomes.

#### `s2-0gtr0vj` · L1 · Read the scale

- **Question:** Kai spins a spinner 20 times and records the results in the table. Which colour did it land on more often?
- **Answer:** blue
- **Alts:** on blue
- **Figure:** table Colour / Number of times: Red, 7; Blue, 13 (REQUIRED)
- **Hint:** Red: 7 times. Blue: 13 times. 13 is more than 7. So it landed on blue more often.

#### `s2-099zqro` · L2 · Use the fraction

- **Question:** A spinner has 4 equal parts and 1 part is shaded. You spin it 20 times. About how many times should it land on the shaded part?
- **Answer:** 5
- **Alts:** 5 time, 5 times
- **Figure:** fraction circle, 4 equal parts, 1 shaded (HELPFUL)
- **Hint:** 1 part out of 4 is shaded: one quarter of the spinner. A quarter of 20 is 20 ÷ 4 = 5. So about 5 times.

#### `s2-0452ovh` · L2 · Find the missing value

- **Question:** A coin is tossed 30 times. It lands on heads 17 times. How many times does it land on tails?
- **Answer:** 13
- **Alts:** 13 time, 13 times
- **Hint:** Every toss is heads or tails. 30 − 17 = 13. So it lands on tails 13 times.

#### `s2-099n7u7` · L2 · List systematically

- **Question:** You roll a normal dice. How many of the possible outcomes are even numbers?
- **Answer:** 3
- **Alts:** 3 outcome, 3 outcomes, 3 number, 3 numbers
- **Hint:** List the outcomes: 1, 2, 3, 4, 5, 6. The even ones are 2, 4 and 6. That is 3 outcomes.

#### `s2-03pc23m` · L2 · Spot the structure

- **Question:** A bag has 5 red, 3 green and 2 yellow marbles. You take one without looking. Which colour are you least likely to get?
- **Answer:** yellow
- **Alts:** a yellow marble, yellow marble, the yellow one, yellow marbles
- **Hint:** There are 5 red, 3 green and only 2 yellow marbles. The fewest marbles are yellow. So yellow is the least likely.

#### `s2-1dzmn40` · L2 · Find the missing value

- **Question:** A spinner is spun 50 times. It lands on red 18 times and on blue 21 times. Every other spin lands on green. How many times does it land on green?
- **Answer:** 11
- **Alts:** 11 time, 11 times
- **Hint:** 18 + 21 = 39 spins are red or blue. 50 − 39 = 11. So it lands on green 11 times.

#### `s2-1c7bgc8` · L2 · List systematically

- **Question:** A spinner has 5 equal parts with the letters A, B, C, D and E. Is landing on a vowel (A or E) likely or unlikely?
- **Answer:** unlikely
- **Alts:** it is unlikely, it's unlikely, its unlikely, not likely, it is not likely, it's not likely, its not likely
- **Hint:** The vowels are A and E: 2 parts out of 5. That is less than half of the spinner. So landing on a vowel is unlikely.

#### `s2-0x06ns2` · L2 · Read the scale

- **Question:** Mei rolls a dice 30 times and records the results in the table. How many times does she roll a number more than 4?
- **Answer:** 12
- **Alts:** 12 time, 12 times
- **Figure:** table Number rolled / Number of times: 1, 4; 2, 6; 3, 5; 4, 3; 5, 7; 6, 5 (REQUIRED)
- **Hint:** More than 4 means 5 or 6. 5: 7 times. 6: 5 times. 7 + 5 = 12 times.

#### `s2-0diwske` · L2 · Use the fraction

- **Question:** A class has 12 students who walk to school and 12 who come by car. One student is chosen without looking. What is the chance that the student walks?
- **Answer:** even chance
- **Alts:** it is even chance, it's even chance, its even chance, equally likely, it is equally likely, it's equally likely, its equally likely, an even chance, it is an even chance, it's an even chance, its an even chance, 50/50, 50-50, 50 50, fifty-fifty, fifty fifty, a 50/50 chance
- **Hint:** 12 walk and 12 come by car: the two groups are the same size. Half of the class walks. So there is an even chance (equally likely).

#### `s2-0ydf7um` · L3 · Use the fraction

- **Question:** A spinner has 10 equal parts: 5 red, 3 blue and 2 green. It is spun 60 times. About how many times should it land on blue?
- **Options:** A 3 (gave the number of blue parts) · B 6 (found one tenth of 60, not three tenths) · **C 18** (right) · D 20 (thought each of the 3 colours has the same chance) · E 30 (used half)
- **Answer:** C
- **Hint:** 3 parts out of 10 are blue: three tenths. One tenth of 60 is 6, so three tenths is 3 × 6 = 18. So about 18 times. So the answer is C: 18.

#### `s2-084xtzd` · L3 · Spot the structure

- **Question:** Which of these is impossible?
- **Options:** A rolling a 6 on a normal dice (thought 6 is the hardest number to roll) · B taking a blue marble from a bag of 9 red and 1 blue (thought unlikely means impossible) · C tossing heads 3 times in a row (thought it cannot happen because it is unusual) · D rolling an even number on a normal dice (thought only odd numbers can come up) · **E rolling a 0 on a normal dice** (right)
- **Answer:** E
- **Hint:** A normal dice has 1 to 6 on it. There is no 0, so rolling a 0 cannot happen. The other things are unlikely or likely, but they can happen. So the answer is E: rolling a 0 on a normal dice.

#### `s2-1qq4qfk` · L3 · Spot the structure

- **Question:** Sam tosses a coin 20 times and gets 14 heads. He says the next toss is more likely to be tails. Which is true?
- **Options:** **A No: heads and tails are still equally likely.** (right) · B Yes: tails is due after so many heads. (thought the coin remembers the last tosses) · C Yes: tails came up less, so it must catch up. (thought results must even out on the next toss) · D No: heads is more likely now. (thought heads is on a lucky streak) · E No: tails is impossible now. (thought unlikely means impossible)
- **Answer:** A
- **Hint:** A coin does not remember what happened before. Each toss has the same 2 outcomes, heads and tails, with the same chance. So heads and tails are still equally likely. So the answer is A: No: heads and tails are still equally likely..

#### `s2-1y3pta2` · L3 · Spot the structure

- **Question:** A bag has 4 red, 4 blue and 2 green counters. You take one without looking. Which is true?
- **Options:** A Green is impossible. (thought unlikely means impossible) · B Red is certain. (thought the most likely colour is certain) · C Green is more likely than red. (thought fewer counters means a better chance) · D All three colours are equally likely. (thought 3 colours means each has the same chance) · **E Red and blue are equally likely.** (right)
- **Answer:** E
- **Hint:** There are 4 red and 4 blue counters: the same number. So red and blue are equally likely. Green has only 2, so it is less likely, but still possible. So the answer is E: Red and blue are equally likely..

#### `s2-15cuzej` · L3 · Use the fraction

- **Question:** A normal dice is rolled 60 times. About how many times would you expect to roll a 5?
- **Options:** A 5 (gave the number on the dice) · B 6 (thought 6 outcomes means 6 times) · **C 10** (right) · D 12 (divided by 5 instead of 6) · E 30 (thought it is an even chance)
- **Answer:** C
- **Hint:** A dice has 6 equal outcomes, so a 5 comes up about one sixth of the time. 60 ÷ 6 = 10. So about 10 times. So the answer is C: 10.

#### `s2-0ql5xvt` · L3 · Use the fraction

- **Question:** Ruby's spinner has 4 equal parts: 2 red, 1 blue and 1 yellow. She spins it 40 times. About how many more reds than blues should she expect?
- **Options:** A 0 (thought red and blue are equally likely) · B 1 (compared the parts, not the spins) · **C 10** (right) · D 20 (gave the number of reds) · E 30 (added the reds and the blues)
- **Answer:** C
- **Hint:** Red is 2 parts out of 4: half of 40 = 20. Blue is 1 part out of 4: a quarter of 40 = 10. 20 − 10 = 10 more reds. So the answer is C: 10.

