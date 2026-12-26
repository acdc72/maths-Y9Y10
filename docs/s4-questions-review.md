# Stage 4 questions — review list (Phase 1a: Year 7 units; Phase 1b: Year 8 units)

The s4 course ("Years 7–8 Review") is written only in `tests/sympy_s4_bank.py`. Its `--write` option writes
`content/s4.js`, the s4 `version` in `COURSES` (`index.html`) and the generated part of this file (below the marker).
Every answer and every alternative form is made from a value that sympy computes from the question's own numbers; none
is typed by hand. The inventory below was taken from `index.html` on `main` (`cb1af0b`) before Phase 1a, and extended
from `main` (`499eb98`) before Phase 1b with the forms and figures the Year 8 units need. It decides which answer forms
and figures the s4 questions may use (docs/courses-design.md 2.12). `isCorrect` and `renderFig` were not changed.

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

### Phase 1b: the forms the Year 8 units need

Checked on `main` (`499eb98`) by reading `isCorrect` and by the student-form test in `tests/sympy_s4_bank.py` (the
typed forms below go through the app's own `isCorrect`).

| Form | How it is marked | Year 9 example (ID: question → answer; alts) | Used in s4 |
|---|---|---|---|
| In terms of π: a multiple ("10π", "36π") | as text after `normalise`: "pi" = "π", spaces removed ("10 π cm" = "10πcm", so the alt "10π cm" covers a unit). A decimal ("31.42") is wrong, as it should be when π is asked for | `16-0tl66w6`: Find the area of a circle with radius 5 cm (in terms of π). → 25π; 25π cm² | yes: answer "10π", alts "10pi", "10π cm" |
| In terms of π: a number and a multiple ("100−25π") | as text; the terms of a sum in any order, so "−25π+100" and "100-25pi" are accepted. "75π" is wrong | none in Year 9 (checked by the student-form test) | yes: Unit 12 |
| Rounded to a stated number of decimal places | the question must say so (`ROUND_RE`: "decimal place", "nearest", …). A reply with more places than `maxPlaces` allows is wrong ("31.42" where 1 decimal place is asked); otherwise a reply within half a unit of the last place of the stored answer is right. The stored answer has exactly the places asked ("44.0", not "44") | `13-13ie7ga`: … How far east of its starting point is it? Answer correct to 1 decimal place. → 229.8; 229.8 km | yes: "correct to 1 decimal place", "to the nearest metre / millilitre" |
| Ratios ("3:4", "3 : 4") | as text: spaces are removed, so "3 : 4" = "3:4"; ":" stops the reordering of terms. "4:3", "6:8" and "3/4" are wrong | `9-0jx1unt`: Two similar solids have side scale factor 2. What is the ratio of their volumes (large : small)? → 8:1; 8, 8 : 1 | yes: the answer itself is the ratio in simplest form |
| Probability as a fraction or a decimal | by value, as for fractions: "1/4" = "0.25" = "2/8"; a non-terminating fraction also accepts a decimal to at least 2 places ("0.33" for 1/3). "25%" is wrong (the `%` is removed and 25 ≠ 0.25) | `12-07v2g03`: A card is drawn from a standard pack of 52, returned, and a second card is drawn. Find the probability that both cards a… → 1/4; 0.25 | yes: Unit 18 (fractions; a decimal answer when the question gives decimals) |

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

**What the s4 Year 7 units use:** `quad` (rect, square, para, rhombus, trap), `tri`, `angles`, `stemleaf` and `freqtable`,
following every Year 9 diagram rule: labels copied from the question, the answer never on the figure, alt text, `need`
R (the tables, which hold the data) or H (every SVG figure: the question reads fully without it), drawn to scale. Shapes
the engine cannot draw (kite, L-shapes with labelled sides, parallel lines, dot plots, column and sector graphs) are
written so they can be solved from the words or a table, and are listed under "Deferred to Phase 2" below.

**Phase 1b, the figure types the Year 8 units use** (each already drawn for Year 9, with its rules in
docs/diagram-audit.md):

| Shape | `t` (variant) | Year 9 rule | Year 8 units |
|---|---|---|---|
| Right triangle | `rtri`: horizontal leg `b`, vertical leg `h`, hypotenuse `c` ("?" for the side to find) | 5.4 (step 1); drawn to scale while the legs are between 0.3 and 2.6 times each other | 11 |
| Triangle with angles, isosceles triangle with a height | `tri` (`angs`, `ticks`, `height`) | 5.5 (step 2) | 11, 15 |
| Rectangle with a diagonal | `quad` (`rect`, `segs: ["AC"]`) | 5.5 | 11 |
| Circle or semicircle in a composite shape | `comp` (`semi`: a rectangle with a semicircle on one end; `hole`: a circle cut out of a rectangle) | 5.12 (step 4) | 12 |
| Cylinder and prisms | `solid` (`cyl`, `box`, `cube`, `triprism`) | 5.12: one projection, hidden edges dashed, a radius from the centre of the top | 11, 13 |
| Coordinate grid | `grid`: numbered for a length, area or perimeter; `style: "sketch"` when the answer is a coordinate (5.9); point labels by their own point (5.11) | 5.8, 5.9, 5.11 | 17 |
| Data tables | `stemleaf`, `freqtable` (REQUIRED: they hold the data) | step 0 | 14 (distance–time tables), 16, 17 |

Every SVG figure is HELPFUL (`need: "H"`): the question gives every number in words. `tests/figure_labels_ui.py`
now measures every s4 figure (Year 7 and Year 8) with the Year 9 label rules; that found one Year 7 figure from
Phase 1a (`s4-00uey64`, the rhombus with diagonals 16 cm and 10 cm), whose "10 cm" sat nearer the other diagonal than
its own. Its diagonal labels are now on dimension lines outside the shape, as in Year 9 (data only; the question and
its ID are unchanged).

## Deferred to Phase 2

This table is written by hand (it was in the generated part until Phase 2b-1). Rows marked **Done in 2c** were done in
Phase 2c: each changed question is listed, with its old and new text, answer type and figure, in the generated
"Phase 2c changes" section below. The other rows stay open.

| Where | What | Why, and what the questions do now |
|---|---|---|
| Unit 2 | Mixed-number answers ("2 1/2") | **Done in 2c.** `mixed: true` (docs/marking-2a.md) on the one question where a mixed number is natural (2/3 ÷ 4/9, now "Give your answer as a mixed number"): "1 1/2", "1½", "3/2" and "1.5" are right. Its ID is unchanged. |
| Unit 2 | Recurring decimal answers with dots (0.1̇8̇) | No way to type or mark the dot notation. Questions ask for the fraction instead. |
| Unit 2, 3 | "Simplest form" is not enforced | **Done in 2c.** `simplest: true` on the 7 fraction questions that say "simplest form" (6 in Unit 2, 1 in Unit 3): an equal fraction not in simplest form ("24/36") gets "Correct value, but give it in simplest form." and is not a mistake; the decimal is still right. IDs unchanged. |
| Unit 7 | Composite shape (L-shape, notch) figure with side labels | **Done in 2c.** `rectilinear` figures on the L-shaped room and the notched rectangle (HELPFUL). The kite perimeter question stays in words. |
| Unit 8 | Kite figure | **Done in 2c.** `polygon` kites with their diagonals, labelled on dimension lines outside the shape (a new `diags` field, docs/figures-2b2.md) on the two kite-area questions (HELPFUL). |
| Unit 9 | Parallel lines and a transversal figure | **Done in 2c.** `parallel` figures on the 7 corresponding, alternate and co-interior questions (HELPFUL). |
| Unit 9 | Angles at a point, vertically opposite angles | **Done in 2c.** `angpoint` figures on the 5 angles-at-a-point and vertically-opposite questions (HELPFUL). |
| Unit 9 | Clock faces | Open. No Unit 9 question asks about the angle between clock hands yet; the `clock` figure is ready (docs/figures-2b2.md). |
| Unit 10 | Dot plot, column graph and sector graph figures | **Done in 2c.** The dot-plot questions now show the dot plot (REQUIRED; their table is gone), two column-graph questions show the graph (REQUIRED; new data that fit the graph rules, so new IDs), and the two sector-graph questions show the sectors with their names (HELPFUL). |
| Unit 10 | Word answers ("categorical", "continuous", "discrete") | **Done in 2c.** The three "how many of these are …" questions are replaced by word answers (`kind: "word"` with an accept list): eye colour (categorical), mass of a parcel (continuous), cars in a car park (discrete numerical). New IDs. |
| Unit 11 | Surd answers (√58) | Year 9 marks surds as text, but Year 8 gives lengths as numbers: a length that is not whole is asked "correct to 1 decimal place". |
| Unit 12 | Circle and sector figures | **Done in 2c.** `circle` figures (a radius or diameter, a shaded sector with its angle) on 8 questions (HELPFUL). Semicircles, the running track and the path around a garden stay in words. |
| Unit 12, 13 | π = 3.14 answers | Rounded answers use the π key. Every rounded answer with π is checked to round the same with 3.14; the one that does not (160π) says "Using the π key". |
| Unit 13 | Composite solids and prisms with other cross-sections | The solid figures draw a cube, a rectangular prism, a right-angled triangular prism and a cylinder (and others not used here). Other prisms are given by their cross-section area in words. |
| Unit 14 | Distance–time graph figure | **Done in 2c.** The two distance–time tables are now `line` graphs (REQUIRED). The cyclist keeps its ID; the car trip has new numbers (135 km and 165 km do not sit on a graph scale of 2 to 10 steps), so a new ID. |
| Unit 14 | Ratio answers in other forms (3/4 for 3 : 4, unsimplified 6 : 8) | A ratio is marked as text: "3:4" and "3 : 4" are accepted, "6:8" and "3/4" are not. Questions say "in simplest form" where it matters. |
| Unit 15 | Word answers for triangle and quadrilateral types ("isosceles", "rhombus") | **Done in 2c.** Two questions replaced by word answers: a triangle with angles 50°, 65°, 65° (isosceles) and a quadrilateral's most specific name (rhombus). "Isosceles" and "isosceles triangle" are right; "isoceles" is wrong. New IDs. |
| Unit 15 | Polygon, kite and parallelogram angle figures | **Done in 2c.** `polygon` figures with angle arcs on 6 questions (quadrilateral, regular hexagon, parallelogram, kite, pentagon, rhombus; HELPFUL). The exterior-angle question (its answer is the number of sides) stays without a figure. |
| Unit 17 | Plotting points by tapping; coordinate-pair answers; "Use the graph" line graphs | No plotting input. Coordinates are marked as text in Year 9, but these questions ask for one coordinate or a number. Grids are numbered only for a length, area or perimeter, otherwise sketches (5.9). |
| Unit 18 | Probability as a percentage ("25%") | A probability is a fraction or a decimal: "25%" is marked wrong (checked). |
| Unit 18 | Tree diagrams and two-way tables | **Done in 2c.** Tree diagrams (no probabilities on the branches, which would show an answer) on the two-coin and three-coin questions (HELPFUL); a two-way table and a Venn diagram question (REQUIRED) replace two plain questions (new IDs). The coin-and-die question stays without a tree: a tree has 2 or 3 branches from each point, and a die needs 6. |
| All | Strategy tags on screen | L2 and L3 questions carry a strategy tag in the data and in this review list; the app does not show it yet. |

<!-- generated by tests/sympy_s4_bank.py --write: everything below this line -->

## Phase 2c changes

60 questions changed in Phase 2c: new figures (the Phase 2b types) and new answer types. A reworded question keeps
its ID (its old text is kept as `idq`); a question replaced by a different one has a new ID (old → new). The figure
need is R (REQUIRED: the data are only in the figure, and the words do not repeat them) or H (HELPFUL).

| Per unit | Unit 2 | Unit 3 | Unit 7 | Unit 8 | Unit 9 | Unit 10 | Unit 12 | Unit 14 | Unit 15 | Unit 18 |
|---|---|---|---|---|---|---|---|---|---|---|
| Changed | 11 | 1 | 2 | 2 | 12 | 10 | 8 | 2 | 8 | 4 |

| ID | Unit, level | Old text | New text | Answer | Alts | Answer type | Figure |
|---|---|---|---|---|---|---|---|
| `s4-0a9vmuk` | 2 L1 | (unchanged) | Work out 2/5 + 1/3. Give your answer as a fraction. | 11/15 |  | fraction (`form: "fraction"`) |  |
| `s4-1qzd19i` | 2 L1 | (unchanged) | Work out 5/6 − 1/4. Give your answer as a fraction. | 7/12 |  | fraction (`form: "fraction"`) |  |
| `s4-16l5gwg` | 2 L1 | (unchanged) | Work out 3/4 × 8/9. Give your answer in simplest form. | 2/3 |  | fraction, simplest form (`simplest: true`) |  |
| `s4-14brblm` | 2 L1 | Work out 2/3 ÷ 4/9. Give your answer as an improper fraction or a decimal. | Work out 2/3 ÷ 4/9. Give your answer as a mixed number. | 1 1/2 |  | mixed number (`mixed: true`, `form: "mixed"`) |  |
| `s4-1hzfahp` | 2 L1 | (unchanged) | Write 0.45 as a fraction in simplest form. | 9/20 |  | fraction, simplest form (`simplest: true`, `form: "fraction"`) |  |
| `s4-0784t2c` | 2 L2 | (unchanged) | A recipe needs 3/4 of a cup of milk. How much milk is needed for 2/3 of the recipe? Give your answer as a fraction of a cup. | 1/2 |  | fraction (`form: "fraction"`) |  |
| `s4-1pl79ha` | 2 L2 | (unchanged) | Write 0.636363… (the digits 63 repeat forever) as a fraction in simplest form. | 7/11 |  | fraction, simplest form (`simplest: true`, `form: "fraction"`) |  |
| `s4-0dktsjy` | 2 L2 | (unchanged) | Work out 1/2 + 2/3 × 3/8. Give your answer as a fraction. | 3/4 |  | fraction (`form: "fraction"`) |  |
| `s4-0swycbt` | 2 L2 | (unchanged) | What fraction of an hour is 25 minutes? Give your answer in simplest form. | 5/12 |  | fraction, simplest form (`simplest: true`) |  |
| `s4-0bh8y0y` | 2 L3 | (unchanged) | Write 0.2333… (only the 3 repeats) as a fraction in simplest form. | 7/30 |  | fraction, simplest form (`simplest: true`, `form: "fraction"`) |  |
| `s4-0zd94mc` | 2 L3 | (unchanged) | Work out (1 − 1/2) × (1 − 1/3) × (1 − 1/4) × … × (1 − 1/10). Give your answer as a fraction. | 1/10 |  | fraction (`form: "fraction"`) |  |
| `s4-15frhkw` | 3 L1 | (unchanged) | Write 45% as a fraction in simplest form. | 9/20 |  | fraction, simplest form (`simplest: true`, `form: "fraction"`) |  |
| `s4-01nek3h` | 7 L2 | An L-shaped room is a 8 m by 6 m rectangle with a 3 m by 2 m rectangle removed from one corner. Find the perimeter of the room, in metres. | An L-shaped room is an 8 m by 6 m rectangle with a 3 m by 2 m rectangle removed from one corner. Find the perimeter of the room, in metres. | 28 | 28 m | number | rectilinear H |
| `s4-0p9o66d` | 7 L3 | (unchanged) | A 12 cm by 8 cm rectangle has a 3 cm by 3 cm square notch cut into the middle of one of its long sides. Find the perimeter of the new shape, in centimetres. | 46 | 46 cm | number | rectilinear H |
| `s4-1inxybd` | 8 L1 | (unchanged) | A kite has diagonals of 9 cm and 12 cm. Find its area, in square centimetres. | 54 | 54 cm² | number | polygon H |
| `s4-0hk6x5u` | 8 L2 | (unchanged) | A kite has diagonals of 30 cm and 0.5 m. Find its area, in square centimetres. | 750 | 750 cm² | number | polygon H |
| `s4-05tip78` | 9 L1 | (unchanged) | Three angles meet at a point. Two of them are 150° and 120°. Find the third angle, in degrees. | 90 | 90° | number (degrees) | angpoint H |
| `s4-08hpdfi` | 9 L1 | (unchanged) | Two straight lines cross. One of the angles is 47°. Find the angle vertically opposite it, in degrees. | 47 | 47° | number (degrees) | angpoint H |
| `s4-10lrh29` | 9 L1 | (unchanged) | Two parallel lines are cut by a transversal. One angle is 74°. Find the angle corresponding to it, in degrees. | 74 | 74° | number (degrees) | parallel H |
| `s4-1ejeg7l` | 9 L1 | (unchanged) | Two parallel lines are cut by a transversal. One of a pair of co-interior angles is 105°. Find the other, in degrees. | 75 | 75° | number (degrees) | parallel H |
| `s4-1rh7gqg` | 9 L1 | (unchanged) | Two parallel lines are cut by a transversal. One angle is 58°. Find the angle alternate to it, in degrees. | 58 | 58° | number (degrees) | parallel H |
| `s4-1qmrh89` | 9 L2 | (unchanged) | Four angles meet at a point: 85°, 110°, 2y° and y°. Find y. | 55 | y=55 | number | angpoint H |
| `s4-0fhl9rn` | 9 L2 | (unchanged) | Two parallel lines are cut by a transversal. A pair of co-interior angles are (x + 20)° and (2x + 10)°. Find x. | 50 | x=50 | number | parallel H |
| `s4-1gh6sh1` | 9 L2 | (unchanged) | Two parallel lines are cut by a transversal. One angle is 63°. Find the angle vertically opposite the co-interior angle to it, in degrees. | 117 | 117° | number (degrees) | parallel H |
| `s4-0z1dqzv` | 9 L2 | (unchanged) | Two parallel lines are cut by a transversal. A pair of alternate angles are (5x − 12)° and (3x + 20)°. Find x. | 16 | x=16 | number | parallel H |
| `s4-1onsqal` | 9 L3 | (unchanged) | Five angles meet at a point: x°, 2x°, 3x°, 4x° and 5x°. Find the largest of them, in degrees. | 120 | 120° | number (degrees) | angpoint H |
| `s4-1prbo7b` | 9 L3 | (unchanged) | Two parallel lines are cut by a transversal. One of the eight angles formed is 38°. Find the sum of all the obtuse angles formed, in degrees. | 568 | 568° | number (degrees) | parallel H |
| `s4-025hvrt` | 9 L3 | (unchanged) | Three straight lines cross at one point, making six angles. Two angles next to each other are 50° and 70°. Find the size of the third different angle, in degrees. | 60 | 60° | number (degrees) | angpoint H |
| `s4-0yje4yt` → `s4-04mpawt` | 10 L1 | How many of these are numerical data: number of pets, eye colour, height, favourite sport, shoe size? | The eye colour of each student in a class is recorded. Is this categorical data or numerical data? | categorical | categorical data, qualitative, qualitative data | word (`kind: "word"`, accept list) |  |
| `s4-1o2mihe` → `s4-1aw1moy` | 10 L1 | How many of these are continuous data: mass of a parcel, number of goals scored, time to run 100 m, number of siblings? | The mass of a parcel is measured. Is this discrete data or continuous data? | continuous | continuous data, continuous numerical, continuous numerical data, numerical continuous | word (`kind: "word"`, accept list) |  |
| `s4-1uj113a` | 10 L1 | A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many games did the team play? | The dot plot shows the number of goals a team scored in each game of a season. How many games did the team play? | 15 |  | number | dotplot R |
| `s4-1tt4ewr` → `s4-1xaaxtl` | 10 L1 | In a column graph of favourite fruit, the column for apples reaches 12 and the column for bananas reaches 7. How many more students chose apples than bananas? | The column graph shows the favourite fruit of the students in a class: apples, bananas, pears or grapes. How many more students chose apples than bananas? | 4 |  | number | column R |
| `s4-05rr4jj` | 10 L2 | A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many goals did the team score in the whole season? | The dot plot shows the number of goals a team scored in each game of a season. How many goals did the team score in the whole season? | 18 |  | number | dotplot R |
| `s4-1snyux7` | 10 L2 | A sector graph shows how a student spends the 24 hours of a day. The sector for sleep has an angle of 135°. How many hours of sleep is that? | A sector graph shows how a student spends the 24 hours of a day: sleep, school and other. The sector for sleep has an angle of 135°. How many hours of sleep is that? | 9 | 9 h | number | sector H |
| `s4-1j2as5r` → `s4-0yivmfa` | 10 L2 | The table gives the heights of the columns in a column graph of how students travel to school. What percentage of these students travel by bus? | The column graph shows how the students in a class travel to school: walk, bus, car or bike. What percentage of these students travel by bus? | 37.5 | 75/2, 37.5% | number (per cent) | column R |
| `s4-05p16gd` → `s4-0tabuzc` | 10 L2 | How many of these are continuous numerical data: temperature, number of cars in a car park, length of a leaf, postcode, time spent on homework? | The number of cars in a car park is counted. Is this data categorical, discrete numerical or continuous numerical? | discrete numerical | discrete numerical data, numerical discrete, discrete, discrete data, numerical, discrete, discrete, numerical, numerical and discrete, discrete and numerical | word (`kind: "word"`, accept list) |  |
| `s4-18v5gcc` | 10 L3 | A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. Find the mean number of goals per game. | The dot plot shows the number of goals a team scored in each game of a season. Find the mean number of goals per game. | 1.2 | 6/5 | number | dotplot R |
| `s4-0lkg8iw` | 10 L3 | A sector graph shows 90 votes. Two of its sectors have angles of 120° and 100°, and there is one other sector. How many votes does the other sector show? | A sector graph shows 90 votes for three options, A, B and C. The sectors for A and B have angles of 120° and 100°. How many votes does the sector for C show? | 35 |  | number | sector H |
| `s4-15wi7s9` | 12 L1 | (unchanged) | A circle has a radius of 5 cm. Find its circumference, in centimetres, in terms of π. | 10π | 10pi, 10π cm | exact, in terms of π | circle H |
| `s4-1ilaakl` | 12 L1 | (unchanged) | A circle has a radius of 6 m. Find its area, in square metres, in terms of π. | 36π | 36pi, 36π m² | exact, in terms of π | circle H |
| `s4-14mha90` | 12 L1 | (unchanged) | A circular garden bed has a diameter of 10 m. Find its circumference, in metres, correct to 1 decimal place. | 31.4 | 31.4 m | rounded | circle H |
| `s4-1x1m9bh` | 12 L1 | (unchanged) | A circle has a radius of 3 cm. Find its area, in square centimetres, correct to 1 decimal place. | 28.3 | 28.3 cm² | rounded | circle H |
| `s4-0icttkb` | 12 L1 | (unchanged) | A circle has a radius of 7.5 cm. Find its diameter, in centimetres. | 15 | 15 cm | number | circle H |
| `s4-1cpqyyo` | 12 L1 | (unchanged) | A quarter circle (a sector with an angle of 90°) has a radius of 10 cm. Find its area, in square centimetres, in terms of π. | 25π | 25pi, 25π cm² | exact, in terms of π | circle H |
| `s4-0owhtb6` | 12 L2 | (unchanged) | A sector has a radius of 6 cm and an angle of 120°. Find its area, in square centimetres, in terms of π. | 12π | 12pi, 12π cm² | exact, in terms of π | circle H |
| `s4-0p691na` | 12 L3 | (unchanged) | A sector has a radius of 9 cm and an angle of 80°. Find its perimeter, in centimetres, correct to 1 decimal place. | 30.6 | 30.6 cm | rounded | circle H |
| `s4-1x00zw2` → `s4-1t0ai0u` | 14 L2 | The table shows how far a car had travelled from home at three times on one trip. Find its average speed between 9:00 am and 11:00 am, in km/h. | The distance–time graph shows how far a car was from home on a trip that started at 9:00 am. Find its average speed between 9:00 am and 11:00 am, in km/h. | 80 | 80 km/h | number | line R |
| `s4-0rtvpq9` | 14 L3 | The table shows how far a cyclist was from home at four times. Find the cyclist's fastest average speed over one of the three time intervals, in km/h. | The distance–time graph shows how far a cyclist was from home during a ride in three parts. Find the cyclist's fastest average speed over one of the three parts, in km/h. | 24 | 24 km/h | number | line R |
| `s4-1t6o1x4` | 15 L1 | (unchanged) | Three angles of a quadrilateral are 95°, 110° and 70°. Find the fourth angle, in degrees. | 85 | 85° | number (degrees) | polygon H |
| `s4-01y7evq` | 15 L1 | (unchanged) | Find the size of each interior angle of a regular hexagon, in degrees. | 120 | 120° | number (degrees) | polygon H |
| `s4-0yxxopl` → `s4-13ac0zb` | 15 L1 | Find the size of each angle of an equilateral triangle, in degrees. | A triangle has angles of 50°, 65° and 65°. Is it scalene, isosceles or equilateral? | isosceles | isosceles triangle, an isosceles triangle, it is isosceles | word (`kind: "word"`, accept list) |  |
| `s4-01nkxxq` | 15 L1 | (unchanged) | A parallelogram has one angle of 65°. Find the size of an angle next to it, in degrees. | 115 | 115° | number (degrees) | polygon H |
| `s4-04hmfga` | 15 L1 | (unchanged) | A kite has angles of 110° and 60°, and its other two angles are equal. Find one of the equal angles, in degrees. | 95 | 95° | number (degrees) | polygon H |
| `s4-0go1s2f` → `s4-17ra9np` | 15 L2 | An isosceles triangle has an angle of 36° between its two equal sides. Find one of its other angles, in degrees. | A quadrilateral has four equal sides, and its angles are 70°, 110°, 70° and 110°. What is its most specific name: square, rectangle, rhombus or parallelogram? | rhombus | a rhombus, it is a rhombus | word (`kind: "word"`, accept list) |  |
| `s4-1y3lps3` | 15 L2 | (unchanged) | Four of the angles of a pentagon are 100°, 120°, 95° and 110°. Find the fifth angle, in degrees. | 115 | 115° | number (degrees) | polygon H |
| `s4-1lfngjp` | 15 L2 | (unchanged) | A rhombus has one angle of 70°. Find the size of one of its obtuse angles, in degrees. | 110 | 110° | number (degrees) | polygon H |
| `s4-08ygok8` → `s4-0qaqtv9` | 18 L1 | A card is chosen at random from cards numbered 1 to 20. Find the probability that its number is a multiple of 5. | The two-way table shows the boys and girls in a class, by sport or no sport. A student is chosen at random. Find the probability that the student is a girl who plays a sport. | 1/3 |  | fraction | twoway R |
| `s4-0kvmzno` | 18 L2 | (unchanged) | Two coins are tossed. Find the probability of getting exactly one head. | 1/2 | 0.5 | fraction | tree H |
| `s4-1erkvie` → `s4-04j1vph` | 18 L2 | A fair die is rolled. Find the probability of not rolling a 6. | The Venn diagram shows how many students in a class play netball and how many play tennis. A student is chosen at random. Find the probability that the student plays exactly one of netball and tennis. | 16/25 | 0.64 | fraction | venn R |
| `s4-1uo8xtq` | 18 L3 | (unchanged) | Three coins are tossed. Find the probability of getting at least one head. | 7/8 | 0.875 | fraction | tree H |

## Questions

396 questions in 18 units (8 L1, 8 L2, 6 L3 each): units 1–10 Year 7, units 11–18 Year 8. Every answer and alt below was computed with sympy from the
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
| L1 | `s4-14brblm` | Work out 2/3 ÷ 4/9. Give your answer as a mixed number. | 1 1/2 |  | 2/3 × 9/4 = 18/12 = 3/2 = 1 1/2 |  |  |
| L1 | `s4-0obh649` | Work out 3.27 + 14.8. | 18.07 | 1807/100 | Line up the points: 3.27 + 14.80 = 18.07 |  |  |
| L1 | `s4-0q581e2` | Work out 0.3 × 0.9. | 0.27 | 27/100 | 3 × 9 = 27 with two decimal places: 0.27 |  |  |
| L1 | `s4-12k6be1` | Write 7/20 as a decimal. | 0.35 | 7/20 | 7/20 = 35/100 = 0.35 |  |  |
| L1 | `s4-1hzfahp` | Write 0.45 as a fraction in simplest form. | 9/20 |  | 0.45 = 45/100 = 9/20 |  |  |
| L2 | `s4-0784t2c` | A recipe needs 3/4 of a cup of milk. How much milk is needed for 2/3 of the recipe? Give your answer as a fraction of a cup. | 1/2 |  | 2/3 of 3/4 = 2/3 × 3/4 = 6/12 = 1/2 | Bar model |  |
| L2 | `s4-0fyal4l` | Work out 1.2 ÷ 0.04. | 30 |  | Multiply both by 100: 120 ÷ 4 = 30 | Spot the structure |  |
| L2 | `s4-1pl79ha` | Write 0.636363… (the digits 63 repeat forever) as a fraction in simplest form. | 7/11 |  | Two repeating digits: 0.6363… = 63/99 = 7/11 | Spot the structure |  |
| L2 | `s4-1plh95t` | Only one of these fractions is a terminating decimal: 3/14, 9/24, 5/18. Write that one as a decimal. | 0.375 | 3/8 | In simplest form: 3/14, 3/8, 5/18. Only 8 = 2³ has no factor except 2, so 9/24 = 3/8 = 0.375 | Spot the structure |  |
| L2 | `s4-0dktsjy` | Work out 1/2 + 2/3 × 3/8. Give your answer as a fraction. | 3/4 |  | Multiply first: 2/3 × 3/8 = 1/4. Then 1/2 + 1/4 = 3/4 | Work step by step |  |
| L2 | `s4-0swycbt` | What fraction of an hour is 25 minutes? Give your answer in simplest form. | 5/12 |  | An hour is 60 minutes: 25/60 = 5/12 | Convert units first |  |
| L2 | `s4-0jm5g3r` | A ribbon 4.5 m long is cut into pieces 0.3 m long. How many pieces are there? | 15 |  | 4.5 ÷ 0.3 = 45 ÷ 3 = 15 | Split into parts |  |
| L2 | `s4-0ymjkab` | 0.25 times a number is 1.6. Find the number. | 6.4 | 32/5 | Undo × 0.25 by dividing: 1.6 ÷ 0.25 = 6.4 | Working backwards |  |
| L3 | `s4-1k242y6` | A student spends 2/5 of their money on a game and 1/4 of it on lunch. They have $28 left. How much did they start with? | 80 | $80 | The part left is 1 − 2/5 − 1/4 = 7/20. So 7/20 of the money is $28, and all of it is 28 ÷ 7/20 = $80 | Bar model |  |
| L3 | `s4-082rscf` | Find the fraction exactly halfway between 2/3 and 3/4. | 17/24 |  | 2/3 = 16/24 and 3/4 = 18/24; halfway is 17/24 | Number line |  |
| L3 | `s4-0bh8y0y` | Write 0.2333… (only the 3 repeats) as a fraction in simplest form. | 7/30 |  | 0.2333… = 0.2 + 0.0333… = 2/10 + 1/30 = 6/30 + 1/30 = 7/30 | Spot the structure |  |
| L3 | `s4-1654kei` | A tank is 3/8 full. After 45 L of water is added, it is 3/4 full. How many litres does the full tank hold? | 120 | 120 L | 3/4 − 3/8 = 3/8 of the tank is 45 L, so the tank holds 45 ÷ 3/8 = 120 L | Write an equation |  |
| L3 | `s4-0kvmmhy` | What is the 25th digit after the decimal point in the decimal for 4/7? | 5 |  | 4/7 = 0.571428 571428 …: the block of 6 digits repeats. 25 = 4 × 6 + 1, so the 25th digit is the 1st of the block: 5 | Spot the structure |  |
| L3 | `s4-0zd94mc` | Work out (1 − 1/2) × (1 − 1/3) × (1 − 1/4) × … × (1 − 1/10). Give your answer as a fraction. | 1/10 |  | 1/2 × 2/3 × 3/4 × … × 9/10: each numerator cancels the denominator before it, leaving 1/10 | Spot the structure |  |

### Unit 3 Percentages (MA4-FRC-C-01, Year 7)

Summary cards: Percentages, fractions and decimals; One quantity as a percentage of another; Percentage of an amount; Percentage increase and decrease.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-0sclqhu` | Write 0.6 as a percentage. | 60 | 60% | 0.6 × 100 = 60% |  |  |
| L1 | `s4-15frhkw` | Write 45% as a fraction in simplest form. | 9/20 |  | 45/100 = 9/20 |  |  |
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
| L1 | `s4-0gec4ql` | Simplify 3x × 5y. | 15xy |  | 3 × 5 = 15 and x × y = xy: 15xy |  |  |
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
| L3 | `s4-12fw1wv` | Factorise fully 12a²b + 18ab². | 6ab(2a+3b) |  | The HCF is 6ab: 6ab(2a+3b) | Spot the structure |  |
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
| L1 | `s4-0mbquvr` | Write 72 as a product of prime factors in index form. | 2³×3² | 2^3×3^2, 2^3*3^2 | 72 = 8 × 9 = 2 × 2 × 2 × 3 × 3 = 2³ × 3² |  |  |
| L1 | `s4-0zdbu0x` | Find √196. | 14 |  | 14 × 14 = 196, so √196 = 14 |  |  |
| L1 | `s4-1a8zui0` | Find ∛64. | 4 |  | 4 × 4 × 4 = 64, so ∛64 = 4 |  |  |
| L1 | `s4-0uy31c3` | Write 3 × 3 × 3 × 3 × 3 in index form. | 3⁵ | 3^5 | Five 3s multiplied: 3⁵ |  |  |
| L1 | `s4-1l09wvo` | Simplify a⁴ × a⁶. | a¹⁰ | a^10 | Add the indices: 4 + 6 = 10, so a¹⁰ |  |  |
| L1 | `s4-0t6736b` | Simplify x⁹ ÷ x⁴. | x⁵ | x^5 | Subtract the indices: 9 − 4 = 5, so x⁵ |  |  |
| L1 | `s4-0bpb2tw` | Evaluate 9⁰. | 1 |  | Any non-zero number to the power 0 is 1 |  |  |
| L1 | `s4-10ro830` | Evaluate 2⁵. | 32 |  | 2 × 2 × 2 × 2 × 2 = 32 |  |  |
| L2 | `s4-09rlfs0` | Write 600 as a product of prime factors in index form. | 2³×3×5² | 2^3×3×5^2, 2^3*3*5^2 | 600 = 6 × 100 = 2 × 3 × 2² × 5² = 2³ × 3 × 5² | Draw a diagram |  |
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
| L2 | `s4-01nek3h` | An L-shaped room is an 8 m by 6 m rectangle with a 3 m by 2 m rectangle removed from one corner. Find the perimeter of the room, in metres. | 28 | 28 m | Moving the two inner sides out to the corner gives the full 8 m by 6 m rectangle: 2 × (8 + 6) = 28 m | Spot the structure | rectilinear H |
| L2 | `s4-13gkzf4` | A rectangle is twice as long as it is wide. Its perimeter is 42 cm. Find its length, in centimetres. | 14 | 14 cm | The perimeter is 6 widths: 42 ÷ 6 = 7, so the length is 2 × 7 = 14 cm | Bar model |  |
| L2 | `s4-0hspy64` | Fencing costs $12 per metre. How much does it cost to fence a rectangular paddock 25 m by 18 m? | 1032 | $1032 | Perimeter = 2 × (25 + 18) = 86 m; 86 × 12 = $1032 | Work step by step |  |
| L2 | `s4-0wmec1u` | A rhombus has a perimeter of 46 cm. Find its side length, in centimetres. | 11.5 | 23/2, 11.5 cm | 4 equal sides: 46 ÷ 4 = 11.5 cm | Working backwards |  |
| L2 | `s4-0ggar1b` | Two squares with sides of 5 cm are placed side by side to make a rectangle. Find the perimeter of the rectangle, in centimetres. | 30 | 30 cm | The rectangle is 10 cm by 5 cm: 2 × (10 + 5) = 30 cm | Draw a diagram |  |
| L3 | `s4-073tqwh` | A square and an equilateral triangle have the same perimeter. The sides of the triangle are 12 cm. Find the side length of the square, in centimetres. | 9 | 9 cm | The triangle's perimeter is 3 × 12 = 36 cm; the square's side is 36 ÷ 4 = 9 cm | Work step by step |  |
| L3 | `s4-1ubxzjb` | Square tiles with sides of 20 cm are laid in a single row to make a strip. The perimeter of the strip is 4.4 m. How many tiles are in the strip? | 10 |  | 4.4 m = 440 cm. A strip of n tiles is 20n cm by 20 cm: 2(20n + 20) = 440, so 20n = 200 and n = 10 | Convert units first |  |
| L3 | `s4-1alvqbs` | A garden bed is a 6 m by 4 m rectangle. A path 1 m wide goes all the way around the outside of it. Find the perimeter of the outer edge of the path, in metres. | 28 | 28 m | The outer edge is (6 + 2) m by (4 + 2) m = 8 m by 6 m: 2 × (8 + 6) = 28 m | Draw a diagram |  |
| L3 | `s4-0p9o66d` | A 12 cm by 8 cm rectangle has a 3 cm by 3 cm square notch cut into the middle of one of its long sides. Find the perimeter of the new shape, in centimetres. | 46 | 46 cm | The rectangle has perimeter 40 cm. The notch removes 3 cm of edge but adds 3 + 3 + 3 cm: 40 − 3 + 9 = 46 cm | Spot the structure | rectilinear H |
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
| L1 | `s4-1inxybd` | A kite has diagonals of 9 cm and 12 cm. Find its area, in square centimetres. | 54 | 54 cm² | ½ × 9 × 12 = 54 cm² |  | polygon H |
| L1 | `s4-07fumtz` | A rectangle is 13 m long and 7 m wide. Find its area, in square metres. | 91 | 91 m² | 13 × 7 = 91 m² |  | quad/rect H |
| L1 | `s4-1jnvn4h` | Convert 4 m² to square centimetres. | 40000 | 40000 cm² | 1 m² = 10 000 cm²: 4 × 10 000 = 40 000 cm² |  |  |
| L1 | `s4-09o6x3h` | Convert 25 000 m² to hectares. | 2.5 | 5/2, 2.5 ha | 1 ha = 10 000 m²: 25 000 ÷ 10 000 = 2.5 ha |  |  |
| L2 | `s4-0ngdyvb` | A triangle has an area of 36 cm² and a base of 8 cm. Find its perpendicular height, in centimetres. | 9 | 9 cm | ½ × 8 × h = 36, so 4h = 36 and h = 9 cm | Working backwards |  |
| L2 | `s4-0s738uc` | A trapezium has parallel sides of 7 m and 13 m and an area of 60 m². Find its perpendicular height, in metres. | 6 | 6 m | ½ × 20 × h = 60, so 10h = 60 and h = 6 m | Working backwards |  |
| L2 | `s4-1p07wh2` | Find the area, in square metres, of a rectangle 2.5 m long and 80 cm wide. | 2 | 2 m² | 80 cm = 0.8 m; 2.5 × 0.8 = 2 m² | Convert units first |  |
| L2 | `s4-0hk6x5u` | A kite has diagonals of 30 cm and 0.5 m. Find its area, in square centimetres. | 750 | 750 cm² | 0.5 m = 50 cm; ½ × 30 × 50 = 750 cm² | Convert units first | polygon H |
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
| L1 | `s4-05tip78` | Three angles meet at a point. Two of them are 150° and 120°. Find the third angle, in degrees. | 90 | 90° | 360 − 150 − 120 = 90° |  | angpoint H |
| L1 | `s4-08hpdfi` | Two straight lines cross. One of the angles is 47°. Find the angle vertically opposite it, in degrees. | 47 | 47° | Vertically opposite angles are equal: 47° |  | angpoint H |
| L1 | `s4-10lrh29` | Two parallel lines are cut by a transversal. One angle is 74°. Find the angle corresponding to it, in degrees. | 74 | 74° | Corresponding angles on parallel lines are equal: 74° |  | parallel H |
| L1 | `s4-1ejeg7l` | Two parallel lines are cut by a transversal. One of a pair of co-interior angles is 105°. Find the other, in degrees. | 75 | 75° | Co-interior angles add to 180°: 180 − 105 = 75° |  | parallel H |
| L1 | `s4-1rh7gqg` | Two parallel lines are cut by a transversal. One angle is 58°. Find the angle alternate to it, in degrees. | 58 | 58° | Alternate angles on parallel lines are equal: 58° |  | parallel H |
| L2 | `s4-04hetif` | Two angles on a straight line are 3x° and 2x°. Find x. | 36 | x=36 | 3x + 2x = 180; 5x = 180; x = 36 | Write an equation | angles H |
| L2 | `s4-1qmrh89` | Four angles meet at a point: 85°, 110°, 2y° and y°. Find y. | 55 | y=55 | 85 + 110 + 3y = 360; 3y = 165; y = 55 | Write an equation | angpoint H |
| L2 | `s4-00o9qd7` | Two straight lines cross. One angle is 4 times the size of the angle next to it. Find the smaller angle, in degrees. | 36 | 36° | Angles next to each other add to 180°: 1 part + 4 parts = 180°, so 1 part = 36° | Bar model |  |
| L2 | `s4-0fhl9rn` | Two parallel lines are cut by a transversal. A pair of co-interior angles are (x + 20)° and (2x + 10)°. Find x. | 50 | x=50 | (x + 20) + (2x + 10) = 180; 3x + 30 = 180; x = 50 | Write an equation | parallel H |
| L2 | `s4-1gh6sh1` | Two parallel lines are cut by a transversal. One angle is 63°. Find the angle vertically opposite the co-interior angle to it, in degrees. | 117 | 117° | The co-interior angle is 180 − 63 = 117°; the angle vertically opposite it is also 117° | Work step by step | parallel H |
| L2 | `s4-1a383nx` | An angle is 24° more than its complement. Find the angle, in degrees. | 57 | 57° | a + (a − 24) = 90; 2a = 114; a = 57° | Write an equation |  |
| L2 | `s4-0z1dqzv` | Two parallel lines are cut by a transversal. A pair of alternate angles are (5x − 12)° and (3x + 20)°. Find x. | 16 | x=16 | Alternate angles are equal: 5x − 12 = 3x + 20; 2x = 32; x = 16 | Write an equation | parallel H |
| L2 | `s4-0409vsj` | Find the smaller angle between the hands of a clock at 4 o'clock, in degrees. | 120 | 120° | Each hour mark is 360 ÷ 12 = 30° apart; 4 marks apart: 4 × 30 = 120° | Draw a diagram |  |
| L3 | `s4-1onsqal` | Five angles meet at a point: x°, 2x°, 3x°, 4x° and 5x°. Find the largest of them, in degrees. | 120 | 120° | 15x = 360, so x = 24; the largest is 5 × 24 = 120° | Write an equation | angpoint H |
| L3 | `s4-1prbo7b` | Two parallel lines are cut by a transversal. One of the eight angles formed is 38°. Find the sum of all the obtuse angles formed, in degrees. | 568 | 568° | Four of the angles are 38° and the other four are 180 − 38 = 142°: 4 × 142 = 568° | Spot the structure | parallel H |
| L3 | `s4-1djkpte` | The supplement of an angle is three times its complement. Find the angle, in degrees. | 45 | 45° | 180 − a = 3(90 − a); 180 − a = 270 − 3a; 2a = 90; a = 45° | Write an equation |  |
| L3 | `s4-0eys3is` | Find the smaller angle between the hands of a clock at 2:30, in degrees. | 105 | 105° | The minute hand is at 30 × 6 = 180°. The hour hand has moved halfway from 2 to 3: 60 + 15 = 75°. 180 − 75 = 105° | Draw a diagram |  |
| L3 | `s4-10y20n1` | Two parallel lines are cut by a transversal. A pair of co-interior angles are in the ratio 2 : 7. Find the larger of the two angles, in degrees. | 140 | 140° | They add to 180°: 9 parts = 180°, 1 part = 20°, 7 parts = 140° | Use a rate or ratio |  |
| L3 | `s4-025hvrt` | Three straight lines cross at one point, making six angles. Two angles next to each other are 50° and 70°. Find the size of the third different angle, in degrees. | 60 | 60° | Three angles next to each other make a straight line (the other three are vertically opposite them): 180 − 50 − 70 = 60° | Spot the structure | angpoint H |

### Unit 10 Data and graphs (MA4-DAT-C-01, Year 7)

Summary cards: Types of data; Dot plots and stem-and-leaf plots; Column graphs; Sector graphs.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-04mpawt` | The eye colour of each student in a class is recorded. Is this categorical data or numerical data? | categorical | categorical data, qualitative, qualitative data | Eye colours are names (brown, blue, green), not numbers, so the data are categorical. |  |  |
| L1 | `s4-1aw1moy` | The mass of a parcel is measured. Is this discrete data or continuous data? | continuous | continuous data, continuous numerical, continuous numerical data, numerical continuous | Mass is measured, and it can be any value in a range (2.35 kg, 2.351 kg …), so it is continuous. |  |  |
| L1 | `s4-0onae9s` | How many values are shown in the stem-and-leaf plot? | 9 |  | Count the leaves: 3 + 4 + 2 = 9 |  | stemleaf R |
| L1 | `s4-04izlsa` | What is the largest value in the stem-and-leaf plot? | 34 |  | The last leaf on the last stem: 3 \| 4 = 34 |  | stemleaf R |
| L1 | `s4-1uj113a` | The dot plot shows the number of goals a team scored in each game of a season. How many games did the team play? | 15 |  | One dot for each game: 4 + 6 + 3 + 2 = 15 |  | dotplot R |
| L1 | `s4-1xaaxtl` | The column graph shows the favourite fruit of the students in a class: apples, bananas, pears or grapes. How many more students chose apples than bananas? | 4 |  | Read each column against the scale: apples 12, bananas 8. 12 − 8 = 4 |  | column R |
| L1 | `s4-1ay0tru` | A sector graph shows the choices of 60 students. One sector shows 15 students. What is the angle of that sector, in degrees? | 90 | 90° | 15/60 × 360 = 90° |  |  |
| L1 | `s4-1baljtg` | A sector in a sector graph has an angle of 72°. What percentage of the whole does it show? | 20 | 20% | 72/360 × 100 = 20% |  |  |
| L2 | `s4-1pkvvuq` | Find the range of the values in the stem-and-leaf plot. | 26 |  | Largest 67, smallest 41: 67 − 41 = 26 | Work step by step | stemleaf R |
| L2 | `s4-0jl9z0f` | Find the median of the values in the stem-and-leaf plot. | 52 |  | 9 values in order; the 5th is the median: 52 | List systematically | stemleaf R |
| L2 | `s4-05rr4jj` | The dot plot shows the number of goals a team scored in each game of a season. How many goals did the team score in the whole season? | 18 |  | 0 × 4 + 1 × 6 + 2 × 3 + 3 × 2 = 0 + 6 + 6 + 6 = 18 | Work step by step | dotplot R |
| L2 | `s4-1ie9fwv` | In a survey of 120 people, 45 chose rugby as their favourite sport. What angle should the rugby sector have in a sector graph, in degrees? | 135 | 135° | 45/120 × 360 = 135° | Use a rate or ratio |  |
| L2 | `s4-1snyux7` | A sector graph shows how a student spends the 24 hours of a day: sleep, school and other. The sector for sleep has an angle of 135°. How many hours of sleep is that? | 9 | 9 h | 135/360 × 24 = 9 hours | Use a rate or ratio | sector H |
| L2 | `s4-0yivmfa` | The column graph shows how the students in a class travel to school: walk, bus, car or bike. What percentage of these students travel by bus? | 37.5 | 75/2, 37.5% | Total = 10 + 15 + 10 + 5 = 40; 15/40 × 100 = 37.5% | Use a rate or ratio | column R |
| L2 | `s4-0tabuzc` | The number of cars in a car park is counted. Is this data categorical, discrete numerical or continuous numerical? | discrete numerical | discrete numerical data, numerical discrete, discrete, discrete data, numerical, discrete, discrete, numerical, numerical and discrete, discrete and numerical | The data are numbers, so they are numerical. Cars are counted (0, 1, 2 …, never 2.5), so the data are discrete. | Work step by step |  |
| L2 | `s4-0flj7t4` | In a dot plot of 20 test scores, 4 students scored 10, 6 scored 9, 7 scored 8 and everyone else scored 7. How many students scored 7? | 3 |  | 20 − 4 − 6 − 7 = 3 | Use the complement |  |
| L3 | `s4-18v5gcc` | The dot plot shows the number of goals a team scored in each game of a season. Find the mean number of goals per game. | 1.2 | 6/5 | Total goals = 18 and games = 15: 18 ÷ 15 = 1.2 | Work step by step | dotplot R |
| L3 | `s4-0lkg8iw` | A sector graph shows 90 votes for three options, A, B and C. The sectors for A and B have angles of 120° and 100°. How many votes does the sector for C show? | 35 |  | The other sector is 360 − 120 − 100 = 140°: 140/360 × 90 = 35 votes | Use the complement | sector H |
| L3 | `s4-1mht80m` | Find the median of the 10 values in the stem-and-leaf plot. | 35 |  | 10 values: the median is halfway between the 5th and 6th, 34 and 36: 35 | Work step by step | stemleaf R |
| L3 | `s4-0maef3q` | Five numbers have a mean of 9. Four of them are 3, 7, 10 and 12. Find the fifth number. | 13 |  | The five numbers add to 5 × 9 = 45; 45 − 32 = 13 | Working backwards |  |
| L3 | `s4-1aj3ltq` | A column graph shows how many books 25 students read in a month: 3 read 0 books, 7 read 1 book, x read 2 books, 6 read 3 books and 4 read 4 books. Find x. | 5 | x=5 | 3 + 7 + x + 6 + 4 = 25, so x = 25 − 20 = 5 | Use the complement |  |
| L3 | `s4-1uet7xq` | In a sector graph, the sector for cricket is 40° larger than the sector for soccer. Together the two sectors make up half of the graph. Find the angle of the soccer sector, in degrees. | 70 | 70° | Half the graph is 180°: s + (s + 40) = 180; 2s = 140; s = 70° | Write an equation |  |

### Unit 11 Pythagoras' theorem (MA4-PYT-C-01, Year 8)

Summary cards: Pythagoras' theorem; Finding a shorter side; Is it right-angled?; Pythagorean triads.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-1xwsdj8` | A right-angled triangle has shorter sides of 6 cm and 8 cm. Find the length of the hypotenuse, in centimetres. | 10 | 10 cm | c² = 36 + 64 = 100, so c = √100 = 10 cm |  | rtri H |
| L1 | `s4-0lz7pkl` | A right-angled triangle has shorter sides of 5 m and 12 m. Find the length of the hypotenuse, in metres. | 13 | 13 m | c² = 25 + 144 = 169, so c = 13 m |  | rtri H |
| L1 | `s4-0ckmulp` | A right-angled triangle has a hypotenuse of 17 cm and one shorter side of 8 cm. Find the other shorter side, in centimetres. | 15 | 15 cm | a² = 289 − 64 = 225, so a = 15 cm |  | rtri H |
| L1 | `s4-0jl4gr5` | A right-angled triangle has shorter sides of 20 mm and 21 mm. Find the length of the hypotenuse, in millimetres. | 29 | 29 mm | c² = 400 + 441 = 841, so c = 29 mm |  | rtri H |
| L1 | `s4-1v6ihs3` | A right-angled triangle has a hypotenuse of 10 m and one shorter side of 6 m. Find the other shorter side, in metres. | 8 | 8 m | a² = 100 − 36 = 64, so a = 8 m |  | rtri H |
| L1 | `s4-1ovqryw` | A right-angled triangle has shorter sides of 3 cm and 7 cm. Find the length of the hypotenuse, in centimetres, correct to 1 decimal place. | 7.6 | 7.6 cm | c² = 9 + 49 = 58, so c = √58 = 7.6158… ≈ 7.6 cm |  | rtri H |
| L1 | `s4-1iqu7z2` | A triangle has sides of 9 cm, 40 cm and 41 cm. Work out 41² − (9² + 40²). | 0 |  | 41² = 1681 and 9² + 40² = 81 + 1600 = 1681, so the difference is 0: the triangle is right-angled. |  |  |
| L1 | `s4-1topj9w` | Find c if c² = 7² + 24² and c is positive. | 25 | c=25 | c² = 49 + 576 = 625, so c = 25 |  |  |
| L2 | `s4-1ie8fv0` | A 5 m ladder leans against a vertical wall. Its foot is 1.4 m from the wall on level ground. How high up the wall does it reach, in metres? | 4.8 | 24/5, 4.8 m | The ladder is the hypotenuse: h² = 25 − 1.96 = 23.04, so h = 4.8 m | Draw a diagram |  |
| L2 | `s4-0vx1xq0` | A rectangle is 12 cm long and 5 cm wide. Find the length of its diagonal, in centimetres. | 13 | 13 cm | The diagonal is the hypotenuse of a right-angled triangle with sides 12 and 5: √(144 + 25) = 13 cm | Draw a diagram | quad/rect H |
| L2 | `s4-16srf43` | How many of these triangles are right-angled? Sides 6, 8, 10; sides 5, 6, 8; sides 7, 24, 25; sides 4, 5, 6. | 2 |  | 6² + 8² = 100, 10² = 100; 5² + 6² = 61, 8² = 64; 7² + 24² = 625, 25² = 625; 4² + 5² = 41, 6² = 36. Equal twice: 2 | List systematically |  |
| L2 | `s4-023ibvc` | A square has sides of 7 cm. Find the length of its diagonal, in centimetres, correct to 1 decimal place. | 9.9 | 9.9 cm | d² = 49 + 49 = 98, so d = √98 = 9.899… ≈ 9.9 cm | Use a formula |  |
| L2 | `s4-0dy4ph5` | An isosceles triangle has two equal sides of 13 cm and a base of 10 cm. Find its perpendicular height, in centimetres. | 12 | 12 cm | The height cuts the base in half: a right-angled triangle with hypotenuse 13 and side 5. h = √(169 − 25) = 12 cm | Split into parts | tri H |
| L2 | `s4-1h9f18d` | A hiker walks 9 km north and then 12 km east. How far is the hiker from the starting point, in a straight line, in kilometres? | 15 | 15 km | North and east are at right angles: √(81 + 144) = 15 km | Draw a diagram |  |
| L2 | `s4-09vl7xu` | A TV screen is 48 cm wide and 36 cm high. Find the length of its diagonal, in centimetres. | 60 | 60 cm | 48 = 4 × 12 and 36 = 3 × 12: a 3, 4, 5 triangle times 12, so the diagonal is 5 × 12 = 60 cm | Spot the structure |  |
| L2 | `s4-14c6e84` | A right-angled triangle has a hypotenuse of 2.5 m and one shorter side of 0.7 m. Find the other shorter side, in metres. | 2.4 | 12/5, 2.4 m | a² = 6.25 − 0.49 = 5.76, so a = 2.4 m | Use a formula |  |
| L3 | `s4-1k8ykeo` | A closed box is a rectangular prism 12 cm long, 4 cm wide and 3 cm high. Find the length of the longest straight rod that fits inside it, from one corner to the opposite corner, in centimetres. | 13 | 13 cm | The base diagonal is √(144 + 16) = √160. Then √(160 + 9) = √169 = 13 cm | Work step by step | solid/box H |
| L3 | `s4-13rud6i` | The sides of a right-angled triangle are x cm, (x + 7) cm and 13 cm, where 13 cm is the hypotenuse. Find x. | 5 | x=5 | x² + (x + 7)² = 169; 2x² + 14x − 120 = 0; x² + 7x − 60 = 0; (x + 12)(x − 5) = 0, so x = 5 | Write an equation |  |
| L3 | `s4-121wfa2` | A right-angled triangle has a hypotenuse of 26 cm. Its two shorter sides are in the ratio 5 : 12. Find the shortest side, in centimetres. | 10 | 10 cm | 5, 12, 13 is a triad and 26 = 2 × 13, so the sides are 2 × 5 and 2 × 12: the shortest is 10 cm | Use a rate or ratio |  |
| L3 | `s4-0ntw349` | A boat sails 5 km east, then 10 km north, then 19 km east. How far is it from its starting point, in a straight line, in kilometres? | 26 | 26 km | Altogether it went 24 km east and 10 km north: √(576 + 100) = √676 = 26 km | Draw a diagram |  |
| L3 | `s4-0iwgwsf` | How many different right-angled triangles have whole-number side lengths, in centimetres, and a hypotenuse of 25 cm? (A 7 by 24 triangle is the same as a 24 by 7 one.) | 2 |  | Try each shorter side a = 1, 2, 3, … and check whether 625 − a² is a square: 7, 24 and 15, 20. That is 2. | List systematically |  |
| L3 | `s4-092d813` | A 6.5 m ladder reaches 6 m up a vertical wall. Its foot is then moved 0.8 m closer to the wall. How high up the wall does it reach now, in metres, correct to 1 decimal place? | 6.3 | 6.3 m | At first the foot is √(42.25 − 36) = 2.5 m out. Then it is 1.7 m out, so the height is √(42.25 − 2.89) = 6.274… ≈ 6.3 m | Work step by step |  |

### Unit 12 Circles (MA4-LEN-C-01, MA4-ARE-C-01, Year 8)

Summary cards: Parts of a circle; Circumference; Area of a circle; Sectors and semicircles.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-15wi7s9` | A circle has a radius of 5 cm. Find its circumference, in centimetres, in terms of π. | 10π | 10pi, 10π cm | C = 2πr = 2 × π × 5 = 10π cm |  | circle H |
| L1 | `s4-1ilaakl` | A circle has a radius of 6 m. Find its area, in square metres, in terms of π. | 36π | 36pi, 36π m² | A = πr² = π × 36 = 36π m² |  | circle H |
| L1 | `s4-14mha90` | A circular garden bed has a diameter of 10 m. Find its circumference, in metres, correct to 1 decimal place. | 31.4 | 31.4 m | C = πd = 10π = 31.416… ≈ 31.4 m |  | circle H |
| L1 | `s4-1x1m9bh` | A circle has a radius of 3 cm. Find its area, in square centimetres, correct to 1 decimal place. | 28.3 | 28.3 cm² | A = π × 3² = 9π = 28.274… ≈ 28.3 cm² |  | circle H |
| L1 | `s4-0icttkb` | A circle has a radius of 7.5 cm. Find its diameter, in centimetres. | 15 | 15 cm | d = 2r = 2 × 7.5 = 15 cm |  | circle H |
| L1 | `s4-1jxm533` | Find the area of a semicircle with a radius of 4 cm, in square centimetres, in terms of π. | 8π | 8pi, 8π cm² | Half of π × 4² = half of 16π = 8π cm² |  |  |
| L1 | `s4-1o2l8ci` | A circle has a circumference of 20π cm. Find its diameter, in centimetres. | 20 | 20 cm | C = πd, so 20π = π × d and d = 20 cm |  |  |
| L1 | `s4-1cpqyyo` | A quarter circle (a sector with an angle of 90°) has a radius of 10 cm. Find its area, in square centimetres, in terms of π. | 25π | 25pi, 25π cm² | ¼ × π × 10² = ¼ × 100π = 25π cm² |  | circle H |
| L2 | `s4-10p12d6` | A circle has an area of 49π cm². Find its radius, in centimetres. | 7 | 7 cm | πr² = 49π, so r² = 49 and r = 7 cm | Working backwards |  |
| L2 | `s4-1opd3hw` | A wheel has a diameter of 60 cm. How far does it roll in 10 full turns? Give your answer in metres, correct to 1 decimal place. | 18.8 | 18.8 m | One turn is π × 60 = 60π cm; 10 turns are 600π cm = 6π m = 18.850… ≈ 18.8 m | Convert units first |  |
| L2 | `s4-0dql21n` | Find the perimeter of a semicircle with a radius of 5 cm (the curved edge and the diameter), in centimetres, correct to 1 decimal place. | 25.7 | 25.7 cm | Curved edge: ½ × 2π × 5 = 5π; diameter 10. Total 5π + 10 = 25.708… ≈ 25.7 cm | Split into parts |  |
| L2 | `s4-0owhtb6` | A sector has a radius of 6 cm and an angle of 120°. Find its area, in square centimetres, in terms of π. | 12π | 12pi, 12π cm² | 120/360 = 1/3 of the circle: ⅓ × π × 36 = 12π cm² | Use a formula | circle H |
| L2 | `s4-0pap10i` | A shape is a rectangle 10 cm long and 6 cm wide with a semicircle on one of its 6 cm ends. Find the area of the shape, in square centimetres, in terms of π. | 60+4.5π | 60+4.5pi, 60+4.5π cm² | Rectangle 10 × 6 = 60. The semicircle has radius 3: ½ × π × 9 = 4.5π. Total 60+4.5π cm² | Split into parts | comp/semi H |
| L2 | `s4-0pvxzoq` | A circle with a radius of 5 cm is cut out of a square with sides of 10 cm. Find the area that is left, in square centimetres, in terms of π. | 100−25π | 100−25pi, 100−25π cm² | Square 10 × 10 = 100; circle π × 5² = 25π; left: 100−25π cm² | Split into parts | comp/hole H |
| L2 | `s4-0e8sq2y` | A circular pond has a circumference of 31.4 m. Using π = 3.14, find its radius, in metres. | 5 | 5 m | 2 × 3.14 × r = 31.4, so 6.28r = 31.4 and r = 5 m | Working backwards |  |
| L2 | `s4-1j96ti2` | The minute hand of a clock is 12 cm long. How far does its tip travel in 15 minutes? Give your answer in centimetres, in terms of π. | 6π | 6pi, 6π cm | 15 minutes is ¼ of a turn: ¼ × 2π × 12 = 6π cm | Use a rate or ratio |  |
| L3 | `s4-0imudow` | For one circle, the number for its circumference in centimetres equals the number for its area in square centimetres. Find its radius, in centimetres. | 2 | 2 cm | 2πr = πr². Divide both sides by πr: 2 = r, so r = 2 cm | Write an equation |  |
| L3 | `s4-0gjf8gy` | A running track has two straight sections, each 100 m long, joined by two semicircular ends. Each end has a diameter of 60 m. Find the length of one lap, to the nearest metre. | 388 | 388 m | The two ends make one full circle: π × 60 = 60π. Lap = 200 + 60π = 388.50… ≈ 388 m | Split into parts |  |
| L3 | `s4-1vtoqbs` | One pizza with a diameter of 30 cm costs the same as two pizzas with diameters of 20 cm. How many more square centimetres of pizza does the one large pizza give? Give your answer in terms of π. | 25π | 25pi, 25π cm² | Large: π × 15² = 225π. Two small: 2 × π × 10² = 200π. Difference: 25π cm² | Spot the structure |  |
| L3 | `s4-0p691na` | A sector has a radius of 9 cm and an angle of 80°. Find its perimeter, in centimetres, correct to 1 decimal place. | 30.6 | 30.6 cm | Arc: 80/360 × 2π × 9 = 4π. Perimeter = 9 + 9 + 4π = 30.566… ≈ 30.6 cm | Split into parts | circle H |
| L3 | `s4-09vcryo` | The radius of a circle is doubled. How many times as large is its new area? | 4 |  | π(2r)² = 4πr²: the area is 4 times as large | Spot the structure |  |
| L3 | `s4-0emvp0i` | A circular garden has a radius of 7 m. A path 1 m wide goes around the outside of it. Find the area of the path, in square metres, in terms of π. | 15π | 15pi, 15π m² | The outer circle has radius 8: π × 64 − π × 49 = 15π m² | Draw a diagram |  |

### Unit 13 Volume (MA4-VOL-C-01, Year 8)

Summary cards: Volume of a prism; Rectangular prisms and cubes; Cylinders; Capacity.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-14gtgfl` | A rectangular prism is 8 cm long, 5 cm wide and 3 cm high. Find its volume, in cubic centimetres. | 120 | 120 cm³ | V = 8 × 5 × 3 = 120 cm³ |  | solid/box H |
| L1 | `s4-0b9e6wq` | A cube has edges of 6 cm. Find its volume, in cubic centimetres. | 216 | 216 cm³ | V = 6³ = 6 × 6 × 6 = 216 cm³ |  | solid/cube H |
| L1 | `s4-0huhhyx` | A prism has a cross-section with an area of 24 cm² and a length of 7 cm. Find its volume, in cubic centimetres. | 168 | 168 cm³ | V = Ah = 24 × 7 = 168 cm³ |  |  |
| L1 | `s4-0l7bwev` | A triangular prism has a right-angled triangle as its cross-section, with a base of 6 cm and a height of 4 cm. The prism is 9 cm long. Find its volume, in cubic centimetres. | 108 | 108 cm³ | Cross-section ½ × 6 × 4 = 12 cm²; V = 12 × 9 = 108 cm³ |  | solid/triprism H |
| L1 | `s4-19nv0iu` | A cylinder has a radius of 2 cm and a height of 5 cm. Find its volume, in cubic centimetres, in terms of π. | 20π | 20pi, 20π cm³ | V = πr²h = π × 4 × 5 = 20π cm³ |  | solid/cyl H |
| L1 | `s4-1ked00s` | Convert 3500 mL to litres. | 3.5 | 7/2, 3.5 L | 1000 mL = 1 L: 3500 ÷ 1000 = 3.5 L |  |  |
| L1 | `s4-1cf2zz8` | A bottle holds 2.5 L. How many cubic centimetres is that? | 2500 | 2500 cm³ | 1 L = 1000 cm³: 2.5 × 1000 = 2500 cm³ |  |  |
| L1 | `s4-0g6n7x7` | A cylinder has a radius of 4 cm and a height of 10 cm. Using the π key on a calculator, find its volume, in cubic centimetres, correct to 1 decimal place. | 502.7 | 502.7 cm³ | V = π × 16 × 10 = 160π = 502.655… ≈ 502.7 cm³ |  | solid/cyl H |
| L2 | `s4-07wc6t7` | A fish tank is 60 cm long, 30 cm wide and 40 cm high. How many litres of water does it hold when full? | 72 | 72 L | V = 60 × 30 × 40 = 72 000 cm³ = 72 000 mL = 72 L | Convert units first | solid/box H |
| L2 | `s4-05zapsp` | A rectangular prism has a volume of 360 cm³. Its base is 10 cm by 6 cm. Find its height, in centimetres. | 6 | 6 cm | Base area 10 × 6 = 60 cm²; height = 360 ÷ 60 = 6 cm | Working backwards |  |
| L2 | `s4-1lk2z2e` | A cylindrical can has a diameter of 8 cm and a height of 12 cm. Find its capacity, in millilitres, correct to the nearest millilitre. | 603 | 603 mL | Radius 4: V = π × 16 × 12 = 192π = 603.19… cm³, which is about 603 mL | Convert units first |  |
| L2 | `s4-074xui5` | A cube has a volume of 125 cm³. Find the length of one edge, in centimetres. | 5 | 5 cm | s³ = 125 and 5 × 5 × 5 = 125, so s = 5 cm | Working backwards |  |
| L2 | `s4-1ppfxma` | A triangular prism has a right-angled triangle as its cross-section, with shorter sides of 12 cm and 5 cm. The prism is 20 cm long. Find its volume, in cubic centimetres. | 600 | 600 cm³ | Cross-section ½ × 12 × 5 = 30 cm²; V = 30 × 20 = 600 cm³ | Use a formula | solid/triprism H |
| L2 | `s4-04ulbf2` | How many cubes with edges of 2 cm fit exactly inside a box that is 10 cm by 6 cm by 4 cm? | 30 |  | 5 cubes along, 3 across and 2 layers: 5 × 3 × 2 = 30 | Count in layers / Visualise |  |
| L2 | `s4-03tco2m` | A swimming pool is 25 m long and 10 m wide, and the water is 1.5 m deep all over. How many litres of water are in it? (1 m³ = 1000 L) | 375000 | 375000 L | V = 25 × 10 × 1.5 = 375 m³; 375 × 1000 = 375000 L | Convert units first |  |
| L2 | `s4-03yblxb` | A cylinder has a volume of 72π cm³ and a radius of 3 cm. Find its height, in centimetres. | 8 | 8 cm | π × 9 × h = 72π, so 9h = 72 and h = 8 cm | Working backwards |  |
| L3 | `s4-1ljxfcs` | A cylindrical glass with a radius of 4 cm holds water 10 cm deep. All of the water is poured into a dish whose base is a rectangle 16 cm by 10 cm. How deep is the water in the dish, in centimetres, correct to 1 decimal place? | 3.1 | 3.1 cm | Water: π × 16 × 10 = 160π cm³. Depth = 160π ÷ (16 × 10) = π = 3.142… ≈ 3.1 cm | Work step by step |  |
| L3 | `s4-0x865pu` | The edges of a rectangular prism are in the ratio 1 : 2 : 3. Its volume is 750 cm³. Find the length of its longest edge, in centimetres. | 15 | 15 cm | Edges k, 2k, 3k: 6k³ = 750, k³ = 125, k = 5; the longest is 3k = 15 cm | Write an equation |  |
| L3 | `s4-0powd04` | A concrete path is 20 m long and 1.2 m wide, and the concrete is 10 cm thick. How many cubic metres of concrete are needed? | 2.4 | 12/5, 2.4 m³ | 10 cm = 0.1 m; V = 20 × 1.2 × 0.1 = 2.4 m³ | Convert units first |  |
| L3 | `s4-18xczwj` | A pipe 100 cm long is a cylinder with an outer radius of 5 cm and a hollow centre with a radius of 4 cm. Find the volume of the material in the pipe, in cubic centimetres, in terms of π. | 900π | 900pi, 900π cm³ | Outer cylinder π × 25 × 100 = 2500π; hollow π × 16 × 100 = 1600π; material 900π cm³ | Split into parts |  |
| L3 | `s4-1o2gain` | An open box is made from a sheet of card 20 cm by 14 cm by cutting a 3 cm square from each corner and folding up the sides. Find the volume of the box, in cubic centimetres. | 336 | 336 cm³ | The base is (20 − 6) by (14 − 6) = 14 by 8 and the height is 3: V = 14 × 8 × 3 = 336 cm³ | Draw a diagram |  |
| L3 | `s4-1mrgagc` | Every edge of a cube is made 3 times as long. How many times as large is its volume? | 27 |  | (3s)³ = 27s³: 27 times as large | Spot the structure |  |

### Unit 14 Ratios and rates (MA4-RAT-C-01, Year 8)

Summary cards: Simplifying ratios; Dividing in a given ratio; Rates and best buys; Average speed; Distance–time graphs.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-1vyw4yo` | Simplify the ratio 18 : 24. | 3:4 |  | The HCF of 18 and 24 is 6: 18 : 24 = 3 : 4 |  |  |
| L1 | `s4-0gndes9` | Simplify the ratio 50 cm : 2 m. | 1:4 |  | 2 m = 200 cm; 50 : 200 = 1 : 4 |  |  |
| L1 | `s4-1vm9log` | Share $72 in the ratio 5 : 3. How much is the larger share? | 45 | $45 | 8 parts = $72, so 1 part = $9; the larger share is 5 × 9 = $45 |  |  |
| L1 | `s4-124a4ri` | A car travels 240 km in 3 hours. Find its average speed, in km/h. | 80 | 80 km/h | 240 ÷ 3 = 80 km/h |  |  |
| L1 | `s4-03ngtas` | Apples cost $6.30 for 1.5 kg. Find the price per kilogram. | 4.20 | $4.20, 4.2 | 6.30 ÷ 1.5 = $4.20 per kg |  |  |
| L1 | `s4-1frw5z4` | A tap fills a tank at 12 L per minute. How many litres does it put in the tank in 7.5 minutes? | 90 | 90 L | 12 × 7.5 = 90 L |  |  |
| L1 | `s4-032zfes` | The ratio of boys to girls in a class is 4 : 5. There are 12 boys. How many girls are there? | 15 |  | 12 boys is 4 parts, so 1 part is 3 students; girls: 5 × 3 = 15 |  |  |
| L1 | `s4-1uey6nr` | Write the ratio 2.5 : 4 in simplest form, using whole numbers. | 5:8 |  | Multiply both by 10: 25 : 40; divide by 5: 5 : 8 |  |  |
| L2 | `s4-0umwing` | Which is the better buy: 500 g of rice for $3.40 or 750 g for $4.95? Give the price per 100 g of the better buy, in dollars. | 0.66 | $0.66 | 500 g: 3.40 ÷ 5 = $0.68 per 100 g; 750 g: 4.95 ÷ 7.5 = $0.66 per 100 g. The better buy costs $0.66 | Use a rate or ratio |  |
| L2 | `s4-057z16z` | Share 84 lollies among three friends in the ratio 2 : 3 : 7. How many lollies does the friend with the largest share get? | 49 |  | 12 parts = 84, so 1 part = 7; the largest share is 7 × 7 = 49 | Bar model |  |
| L2 | `s4-0ufwvi5` | A cyclist rides 18 km in 45 minutes. Find the average speed, in km/h. | 24 | 24 km/h | 45 minutes = 0.75 h; 18 ÷ 0.75 = 24 km/h | Convert units first |  |
| L2 | `s4-0xoi8w5` | A runner keeps up a speed of 5 m/s. How far, in kilometres, does the runner go in 1 hour? | 18 | 18 km | 1 hour = 3600 s; 5 × 3600 = 18 000 m = 18 km | Convert units first |  |
| L2 | `s4-1t0ai0u` | The distance–time graph shows how far a car was from home on a trip that started at 9:00 am. Find its average speed between 9:00 am and 11:00 am, in km/h. | 80 | 80 km/h | 11:00 am is 2 hours after 9:00 am, and the graph is at 160 km then: 160 ÷ 2 = 80 km/h | Use a formula | line R |
| L2 | `s4-1h8jtrs` | Concrete is made by mixing cement, sand and gravel in the ratio 1 : 2 : 4 by mass. How many kilograms of sand are needed for 350 kg of concrete? | 100 | 100 kg | 7 parts = 350 kg, so 1 part = 50 kg; sand is 2 parts = 100 kg | Bar model |  |
| L2 | `s4-1te9wjt` | The ratio of red to blue counters in a bag is 3 : 8. There are 40 more blue counters than red ones. How many counters are in the bag? | 88 |  | The difference is 8 − 3 = 5 parts = 40, so 1 part = 8; the bag has 11 parts = 88 counters | Bar model |  |
| L2 | `s4-1y9ioy2` | A printer prints 18 pages in 45 seconds. How many pages does it print in 4 minutes? | 96 |  | 4 minutes = 240 s; 18 ÷ 45 = 0.4 pages per second; 0.4 × 240 = 96 pages | Use a rate or ratio |  |
| L3 | `s4-04ah0wx` | A car travels 150 km at 100 km/h and then another 150 km at 60 km/h. Find its average speed for the whole trip, in km/h. | 75 | 75 km/h | Times: 150 ÷ 100 = 1.5 h and 150 ÷ 60 = 2.5 h. 300 km ÷ 4 h = 75 km/h | Work step by step |  |
| L3 | `s4-0qfjnky` | The ratio a : b is 2 : 3 and the ratio b : c is 4 : 5. Find the ratio a : c in simplest form. | 8:15 |  | Make b the same: a : b = 8 : 12 and b : c = 12 : 15, so a : c = 8 : 15 | Spot the structure |  |
| L3 | `s4-1qlbrou` | Two numbers are in the ratio 5 : 7. When 6 is added to each of them, the ratio becomes 3 : 4. Find the smaller number. | 30 |  | Call them 5k and 7k: (5k + 6) : (7k + 6) = 3 : 4, so 4(5k + 6) = 3(7k + 6); 20k + 24 = 21k + 18; k = 6; the smaller is 30 | Write an equation |  |
| L3 | `s4-1etezdu` | A tap drips once every second, and 20 drops make 1 mL. How many litres drip in one week? | 30.24 | 756/25, 30.24 L | 1 week = 7 × 24 × 3600 = 604 800 s, so 604 800 drops = 604 800 ÷ 20 = 30 240 mL = 30.24 L | Convert units first |  |
| L3 | `s4-0vdc33d` | Train A leaves a station at 9:00 am at 80 km/h. Train B leaves the same station at 10:00 am along the same track in the same direction at 120 km/h. How far from the station does train B catch up with train A, in kilometres? | 240 | 240 km | After t hours from 9:00 am: 80t = 120(t − 1), so 40t = 120 and t = 3; distance 80 × 3 = 240 km | Write an equation |  |
| L3 | `s4-0rtvpq9` | The distance–time graph shows how far a cyclist was from home during a ride in three parts. Find the cyclist's fastest average speed over one of the three parts, in km/h. | 24 | 24 km/h | 0 to 20 min: 6 km in ⅓ h = 18 km/h; 20 to 50 min: no distance (resting); 50 to 80 min: 12 km in ½ h = 24 km/h. Fastest: 24 km/h | Use a rate or ratio | line R |

### Unit 15 Properties of geometrical figures (MA4-GEO-C-01, Year 8)

Summary cards: Angle sum of a triangle; Angle sum of a quadrilateral; Angles of polygons; Special triangles and quadrilaterals.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-02g6ryt` | Two angles of a triangle are 48° and 77°. Find the third angle, in degrees. | 55 | 55° | 180 − 48 − 77 = 55° |  | tri H |
| L1 | `s4-1t6o1x4` | Three angles of a quadrilateral are 95°, 110° and 70°. Find the fourth angle, in degrees. | 85 | 85° | 360 − 95 − 110 − 70 = 85° |  | polygon H |
| L1 | `s4-06wm3i7` | Find the sum of the interior angles of an octagon (8 sides), in degrees. | 1080 | 1080° | (8 − 2) × 180 = 1080° |  |  |
| L1 | `s4-01y7evq` | Find the size of each interior angle of a regular hexagon, in degrees. | 120 | 120° | (6 − 2) × 180 = 720°; 720 ÷ 6 = 120° |  | polygon H |
| L1 | `s4-0btfvc6` | An isosceles triangle has two equal angles of 52°. Find its third angle, in degrees. | 76 | 76° | 180 − 52 − 52 = 76° |  |  |
| L1 | `s4-13ac0zb` | A triangle has angles of 50°, 65° and 65°. Is it scalene, isosceles or equilateral? | isosceles | isosceles triangle, an isosceles triangle, it is isosceles | Two angles are equal (65° and 65°), so two sides are equal: the triangle is isosceles. |  |  |
| L1 | `s4-01nkxxq` | A parallelogram has one angle of 65°. Find the size of an angle next to it, in degrees. | 115 | 115° | Angles next to each other in a parallelogram add to 180°: 180 − 65 = 115° |  | polygon H |
| L1 | `s4-04hmfga` | A kite has angles of 110° and 60°, and its other two angles are equal. Find one of the equal angles, in degrees. | 95 | 95° | 360 − 110 − 60 = 190; 190 ÷ 2 = 95° |  | polygon H |
| L2 | `s4-064nv5e` | The angles of a triangle are x°, 2x° and 3x°. Find x. | 30 | x=30 | 6x = 180, so x = 30 | Write an equation |  |
| L2 | `s4-17ra9np` | A quadrilateral has four equal sides, and its angles are 70°, 110°, 70° and 110°. What is its most specific name: square, rectangle, rhombus or parallelogram? | rhombus | a rhombus, it is a rhombus | Four equal sides make it a rhombus or a square. Its angles are not 90°, so it is not a square: it is a rhombus. | Work step by step |  |
| L2 | `s4-1917z65` | Each interior angle of a regular polygon is 140°. How many sides does it have? | 9 |  | (n − 2) × 180 = 140n; 180n − 360 = 140n; 40n = 360; n = 9 | Write an equation |  |
| L2 | `s4-1y3lps3` | Four of the angles of a pentagon are 100°, 120°, 95° and 110°. Find the fifth angle, in degrees. | 115 | 115° | A pentagon's angles add to (5 − 2) × 180 = 540°; 540 − 425 = 115° | Use a formula | polygon H |
| L2 | `s4-1lfngjp` | A rhombus has one angle of 70°. Find the size of one of its obtuse angles, in degrees. | 110 | 110° | A rhombus is a parallelogram: angles next to each other add to 180°, so the obtuse angles are 180 − 70 = 110° | Spot the structure | polygon H |
| L2 | `s4-00vbbai` | An isosceles triangle has two equal sides. One of the angles opposite them is 64°. Find the angle between the two equal sides, in degrees. | 52 | 52° | The other base angle is also 64°: 180 − 64 − 64 = 52° | Spot the structure | tri H |
| L2 | `s4-09b2o33` | The exterior angles of any polygon add to 360°. Each exterior angle of a regular polygon is 24°. How many sides does it have? | 15 |  | 360 ÷ 24 = 15 sides | Use a formula |  |
| L2 | `s4-0izcm12` | The angles of a quadrilateral are in the ratio 2 : 3 : 3 : 4. Find the largest angle, in degrees. | 120 | 120° | 12 parts = 360°, so 1 part = 30°; the largest is 4 × 30 = 120° | Use a rate or ratio |  |
| L3 | `s4-131ti70` | The interior angles of a polygon add to 1620°. How many sides does it have? | 11 |  | (n − 2) × 180 = 1620; n − 2 = 9; n = 11 | Working backwards |  |
| L3 | `s4-1rm9ruu` | A square and a regular hexagon are placed side by side so that they share one side. At one end of the shared side, find the angle in the gap between the square and the hexagon, in degrees. | 150 | 150° | The angles at a point add to 360°: 360 − 90 (square) − 120 (hexagon) = 150° | Draw a diagram |  |
| L3 | `s4-1i73nxx` | In a triangle, the first angle is twice the second angle, and the third angle is 30° more than the second. Find the first angle, in degrees. | 75 | 75° | Second angle b: 2b + b + (b + 30) = 180; 4b = 150; b = 37.5; the first is 2b = 75° | Write an equation |  |
| L3 | `s4-0gmnykg` | A diagonal joins two corners of a polygon that are not next to each other. How many diagonals does a hexagon have? | 9 |  | From each of the 6 corners, 3 diagonals go to the corners that are not next to it: 6 × 3 = 18, but that counts each diagonal twice: 9 | List systematically |  |
| L3 | `s4-0yo4y27` | Each interior angle of a regular polygon is 4 times its exterior angle. How many sides does the polygon have? | 10 |  | Interior + exterior = 180°: 4e + e = 180, so e = 36°. The exterior angles add to 360°: 360 ÷ 36 = 10 sides | Write an equation |  |
| L3 | `s4-01687nf` | In a parallelogram, one angle is 3 times the size of the angle next to it. Find the larger angle, in degrees. | 135 | 135° | Angles next to each other add to 180°: 1 part + 3 parts = 180°, so 1 part = 45° and the larger is 135° | Bar model |  |

### Unit 16 Data analysis (MA4-DAT-C-02, Year 8)

Summary cards: The mean; The median; Mode and range; Outliers; Mean from a frequency table.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-1x5n7fd` | Find the mean of 6, 9, 4, 11 and 10. | 8 |  | Sum = 40; 40 ÷ 5 = 8 |  |  |
| L1 | `s4-0ocl687` | Find the median of 13, 7, 9, 21 and 15. | 13 |  | In order: 7, 9, 13, 15, 21. The middle value is 13 |  |  |
| L1 | `s4-19xqi7k` | Find the mode of 3, 5, 5, 7, 8, 5, 3. | 5 |  | 5 appears three times, more than any other value: mode 5 |  |  |
| L1 | `s4-0fc18e0` | Find the range of 23, 41, 17, 35 and 29. | 24 |  | Largest 41, smallest 17: 41 − 17 = 24 |  |  |
| L1 | `s4-0r4tyfs` | Find the median of 2, 9, 4, 7, 12 and 5. | 6 |  | In order: 2, 4, 5, 7, 9, 12. Halfway between 5 and 7 is 6 |  |  |
| L1 | `s4-0fugawa` | The table shows how many pets each student in a class has. How many students are in the class? | 20 |  | Add the numbers of students: 4 + 8 + 5 + 3 = 20 |  | freqtable R |
| L1 | `s4-096dgre` | Five test scores are 72, 85, 64, 90 and 79. Find the mean score. | 78 |  | Sum = 390; 390 ÷ 5 = 78 |  |  |
| L1 | `s4-1b733m2` | Find the mean of the values in the stem-and-leaf plot. | 22 |  | Values 12, 15, 20, 23, 28, 34: sum 132 ÷ 6 = 22 |  | stemleaf R |
| L2 | `s4-1f890bh` | The mean of four numbers is 15. Three of them are 12, 18 and 9. Find the fourth number. | 21 |  | The four numbers add to 4 × 15 = 60; 60 − 39 = 21 | Working backwards |  |
| L2 | `s4-0r4llep` | The heights of seven students, in centimetres, are 152, 160, 148, 155, 163, 150 and 157. A student 191 cm tall joins them. By how many centimetres does the mean height increase? | 4.5 | 9/2, 4.5 cm | Mean of 7: 1085 ÷ 7 = 155. Mean of 8: 1276 ÷ 8 = 159.5. Increase 4.5 cm | Work step by step |  |
| L2 | `s4-1l6rybi` | The values 4, 6, 6, 7, 8, 9 and 37 include an outlier. How much larger is the mean than the median? | 4 |  | Mean = 77 ÷ 7 = 11; median = 7; difference 4 | Spot the structure |  |
| L2 | `s4-0am3qtt` | The table shows how many pets each student in a class has. Find the mean number of pets per student. | 1.35 | 27/20 | Total pets = 0 × 4 + 1 × 8 + 2 × 5 + 3 × 3 = 27; students = 20; mean = 1.35 | Work step by step | freqtable R |
| L2 | `s4-16h7ye1` | Four numbers in order from smallest to largest are 3, 8, x and 15. Their median is 10. Find x. | 12 | x=12 | The median is halfway between 8 and x: (8 + x) ÷ 2 = 10, so x = 12 | Write an equation |  |
| L2 | `s4-1wwn4g4` | One class of 20 students has a mean mark of 70. Another class of 30 students has a mean mark of 80. Find the mean mark of all 50 students. | 76 |  | Total marks: 20 × 70 + 30 × 80 = 1400 + 2400 = 3800; 3800 ÷ 50 = 76 | Split into parts |  |
| L2 | `s4-0j7s5bh` | Five numbers have a range of 18. The smallest is 27. Find the largest. | 45 |  | Largest − 27 = 18, so the largest is 45 | Working backwards |  |
| L2 | `s4-186gd50` | The stem-and-leaf plot shows the ages of nine people at a party. Find the median age. | 40 |  | 9 values, already in order; the 5th is the median: 40 | List systematically | stemleaf R |
| L3 | `s4-19la4lz` | Five whole numbers have a mean of 10, a median of 9, a mode of 6 and a range of 12. Find the largest of them. | 18 |  | The median is the 3rd value, 9. The mode 6 must appear at least twice, so the 1st and 2nd values are 6. The range is 12, so the largest is 6 + 12 = 18 (and the 4th is 50 − 6 − 6 − 9 − 18 = 11). | Guess and check |  |
| L3 | `s4-1vtfjbu` | The mean of six numbers is 14. When one of the numbers is removed, the mean of the other five is 15. Which number was removed? | 9 |  | Six numbers add to 84; five add to 75; the removed number is 84 − 75 = 9 | Working backwards |  |
| L3 | `s4-1w5ho1p` | A student's mean score over 4 tests is 72. What must the student score on a 5th test to make the mean 75? | 87 |  | The 4 tests total 288; 5 tests must total 375; 375 − 288 = 87 | Working backwards |  |
| L3 | `s4-1lgc1b5` | A list of 9 numbers has a median of 20. The number 35, which is larger than all of them, is added to the list. The new median is 21. What was the 6th number in the original list, in order from smallest? | 22 |  | The old median was the 5th number, 20. With 10 numbers the median is halfway between the 5th and 6th: (20 + sixth) ÷ 2 = 21, so the 6th is 22. | Spot the structure |  |
| L3 | `s4-0xx998z` | The table shows the scores of a group of students on a short quiz. Find the mean score. | 6.55 | 131/20 | Total = 5 × 3 + 6 × 7 + 7 × 6 + 8 × 4 = 131; students = 20; mean = 6.55 | Work step by step | freqtable R |
| L3 | `s4-1s0dblk` | The mean of a, b and c is 12. The mean of a, b, c, d and e is 15. Find the mean of d and e. | 19.5 | 39/2 | a + b + c = 36 and a + b + c + d + e = 75, so d + e = 39 and their mean is 19.5 | Split into parts |  |

### Unit 17 Linear relationships (MA4-LIN-C-01, Year 8)

Summary cards: The Cartesian plane; Tables of values; Rules from patterns; Is the point on the line?.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-1uoa5c2` | Find y when x = 4 for the rule y = 3x − 2. | 10 |  | y = 3 × 4 − 2 = 12 − 2 = 10 |  |  |
| L1 | `s4-0w001eg` | The points A(2, 3) and B(8, 3) are plotted on a grid. Find the length of the interval AB, in units. | 6 | 6 units | Both points have y = 3, so count across: 8 − 2 = 6 units |  | grid H |
| L1 | `s4-0pkxlzn` | Find y when x = 7 for the rule y = 5 − x. | −2 |  | y = 5 − 7 = −2 |  |  |
| L1 | `s4-1nz9g5j` | A pattern of matchstick triangles in a row uses 3, 5, 7, 9, … matchsticks. How many matchsticks are in the 10th pattern? | 21 |  | Up by 2 each time, starting at 3: rule m = 2n + 1, so m = 2 × 10 + 1 = 21 |  |  |
| L1 | `s4-0uas0dj` | How many of these points lie on the line y = x + 2: (1, 3), (2, 5), (0, 2), (−1, 1)? | 3 |  | Check y = x + 2 for each: 1 + 2 = 3 yes; 2 + 2 = 4 not 5; 0 + 2 = 2 yes; −1 + 2 = 1 yes. That is 3. |  |  |
| L1 | `s4-1x3172i` | A rectangle has corners A(1, 1), B(5, 1), C(5, 4) and D(1, 4). Find its area, in square units. | 12 | 12 units² | Length 5 − 1 = 4 and width 4 − 1 = 3: area 4 × 3 = 12 square units |  | grid H |
| L1 | `s4-1nocv3e` | For the rule y = 4x + 1, find x when y = 29. | 7 | x=7 | 4x + 1 = 29, so 4x = 28 and x = 7 |  |  |
| L1 | `s4-1t16qe8` | How many of these points are in the second quadrant (x negative and y positive): (−2, 5), (3, −1), (−4, −4), (−1, 2), (6, 3)? | 2 |  | x negative and y positive: (−2, 5) and (−1, 2). That is 2. |  |  |
| L2 | `s4-0y6eb1m` | The table of values shows a linear relationship between x and y. Find y when x = 10. | 32 |  | y goes up by 3 when x goes up by 1, and 3 × 1 + 2 = 5, so the rule is y = 3x + 2. When x = 10, y = 32. | Spot the structure | freqtable R |
| L2 | `s4-16q59p9` | A rectangle has corners A(−3, −1), B(4, −1), C(4, 3) and D(−3, 3). Find its perimeter, in units. | 22 | 22 units | Length 4 − (−3) = 7 and width 3 − (−1) = 4: perimeter 2 × (7 + 4) = 22 units | Draw a diagram | grid H |
| L2 | `s4-071jwqw` | A triangle has corners P(0, 0), Q(6, 0) and R(2, 5). Find its area, in square units. | 15 | 15 units² | Base PQ = 6 along the x-axis; height = 5 (the y-coordinate of R): ½ × 6 × 5 = 15 square units | Use a formula | grid H |
| L2 | `s4-108nk7u` | The line y = 2x + k passes through the point (3, 11). Find k. | 5 | k=5 | 11 = 2 × 3 + k, so k = 11 − 6 = 5 | Write an equation |  |
| L2 | `s4-1mbul2n` | A taxi fare is C = 2.5d + 4, where C is the cost in dollars and d is the distance in kilometres. A trip costs $34. How long was the trip, in kilometres? | 12 | 12 km | Undo the steps: 34 − 4 = 30, then 30 ÷ 2.5 = 12 km | Working backwards |  |
| L2 | `s4-0qufc7k` | A(−2, 3), B(4, 3) and C(4, −1) are three corners of rectangle ABCD. Find the y-coordinate of D. | −1 |  | D is below A, level with C: same x as A and same y as C, so its y-coordinate is −1 | Draw a diagram | grid H |
| L2 | `s4-055nth2` | A tile pattern uses 6 tiles in the 1st step, 10 in the 2nd and 14 in the 3rd, going up by the same number each time. Which step uses 54 tiles? | 13 |  | Up by 4 each step: t = 4n + 2. 4n + 2 = 54, so n = 13 | Spot the structure |  |
| L2 | `s4-0x04l5r` | The points (1, 4), (3, 10) and (5, 16) lie on a straight line. Find y when x = 9. | 28 |  | Each time x goes up by 2, y goes up by 6, so y goes up by 3 for each 1 in x: y = 3x + 1. When x = 9, y = 28. | Spot the structure |  |
| L3 | `s4-0ciy408` | A square has corners A(4, 1), B(7, 2), C(6, 5) and D(3, 4). Find its area, in square units. | 10 | 10 units² | Draw the square around it from x = 3 to 7 and y = 1 to 5: area 16. Take away the 4 corner triangles, each ½ × 3 × 1 = 1.5: 16 − 6 = 10 | Split into parts | grid H |
| L3 | `s4-1gu3004` | For which value of x do the rules y = 2x + 3 and y = 5x − 9 give the same value of y? | 4 | x=4 | 2x + 3 = 5x − 9; 12 = 3x; x = 4 | Write an equation |  |
| L3 | `s4-0gj08l2` | A candle is 30 cm tall and burns down 2.5 cm every hour. After how many hours is it 12.5 cm tall? | 7 | 7 h | 30 − 2.5t = 12.5; 2.5t = 17.5; t = 7 hours | Write an equation |  |
| L3 | `s4-1w4pfwf` | The points (2, 7), (5, k) and (8, 19) lie on a straight line. Find k. | 13 | k=13 | x = 5 is halfway between 2 and 8, so k is halfway between 7 and 19: (7 + 19) ÷ 2 = 13 | Spot the structure |  |
| L3 | `s4-1c9r2pm` | A rule y = ax + b gives y = 5 when x = 1, and y = 17 when x = 4. Find y when x = 10. | 41 |  | From x = 1 to x = 4, y goes up 12, so a = 12 ÷ 3 = 4; then 5 = 4 + b, so b = 1. y = 4 × 10 + 1 = 41 | Work step by step |  |
| L3 | `s4-0qs4as0` | In the pattern 7, 11, 15, 19, …, what is the first term greater than 200? | 203 |  | The rule is 4n + 3. 4n + 3 > 200 gives n > 49.25, so n = 50 and the term is 4 × 50 + 3 = 203 | Write an equation |  |

### Unit 18 Probability (MA4-PRO-C-01, Year 8)

Summary cards: Probability of an event; Complementary events; Listing outcomes; Experimental probability; Venn diagrams and two-way tables.

| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |
|---|---|---|---|---|---|---|---|
| L1 | `s4-1ok9x41` | A fair six-sided die is rolled. Find the probability of rolling a number greater than 4. | 1/3 |  | 5 and 6: 2 of the 6 outcomes, P = 2/6 = 1/3 |  |  |
| L1 | `s4-1lrek15` | A bag holds 3 red, 5 blue and 2 green marbles. One marble is taken at random. Find the probability that it is blue. | 1/2 | 0.5 | 5 blue of 10 marbles: 5/10 = 1/2 |  |  |
| L1 | `s4-1qs02ce` | The probability that it rains tomorrow is 0.35. Find the probability that it does not rain tomorrow. | 0.65 | 13/20 | 1 − 0.35 = 0.65 |  |  |
| L1 | `s4-06f990j` | A letter is chosen at random from the word MATHEMATICS. Find the probability that it is the letter M. | 2/11 |  | 2 of the 11 letters are M: 2/11 |  |  |
| L1 | `s4-07z58fa` | A spinner has 8 equal sectors numbered 1 to 8. Find the probability of spinning a multiple of 3. | 1/4 | 0.25 | 3 and 6: 2 of 8, P = 2/8 = 1/4 |  |  |
| L1 | `s4-1xp3zhq` | Two coins are tossed. How many different outcomes are there? | 4 |  | HH, HT, TH, TT: 4 outcomes |  |  |
| L1 | `s4-0qaqtv9` | The two-way table shows the boys and girls in a class, by sport or no sport. A student is chosen at random. Find the probability that the student is a girl who plays a sport. | 1/3 |  | Girls who play a sport: 10, of 30 students. P = 10/30 = 1/3 |  | twoway R |
| L1 | `s4-0osptiv` | A coin was tossed 50 times and landed heads 22 times. What is the experimental probability of heads? | 11/25 | 0.44 | 22/50 = 11/25 = 0.44 |  |  |
| L2 | `s4-0kvmzno` | Two coins are tossed. Find the probability of getting exactly one head. | 1/2 | 0.5 | HH, HT, TH, TT: exactly one head in HT and TH, so P = 2/4 = 1/2 | List systematically | tree H |
| L2 | `s4-0ejt8wp` | Two fair dice are rolled and the two numbers are added. Find the probability that the total is 7. | 1/6 |  | (1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1): 6 of 36, P = 1/6 | List systematically |  |
| L2 | `s4-0r7ip17` | A bag holds only red and blue counters. The probability of taking a red counter is 3/8. There are 15 blue counters. How many counters are in the bag? | 24 |  | P(blue) = 1 − 3/8 = 5/8, so 5/8 of the counters are 15 and the bag holds 15 ÷ 5/8 = 24 | Use the complement |  |
| L2 | `s4-04j1vph` | The Venn diagram shows how many students in a class play netball and how many play tennis. A student is chosen at random. Find the probability that the student plays exactly one of netball and tennis. | 16/25 | 0.64 | Exactly one: netball only 7 + tennis only 9 = 16, of 25 students. P = 16/25 | Work step by step | venn R |
| L2 | `s4-1gx8p9s` | A letter is chosen at random from the word SEPTEMBER. Find the probability that it is the letter E. | 1/3 |  | S, E, P, T, E, M, B, E, R: 3 of the 9 letters are E, P = 3/9 = 1/3 | List systematically |  |
| L2 | `s4-17hst8m` | A spinner landed on red 18 times in 60 spins. Using this result, how many times would you expect it to land on red in 200 spins? | 60 |  | 18/60 = 0.3 of the spins; 0.3 × 200 = 60 | Use a rate or ratio |  |
| L2 | `s4-0bji90i` | A coin is tossed and a die is rolled. Find the probability of getting a head and an even number. | 1/4 | 0.25 | 12 outcomes (H1 … H6, T1 … T6); H2, H4, H6 are wanted: 3/12 = 1/4 | List systematically |  |
| L2 | `s4-09bxsq9` | A game can be won, drawn or lost. The probability of a win is 0.45 and of a draw is 0.2. Find the probability of a loss. | 0.35 | 7/20 | The three probabilities add to 1: 1 − 0.45 − 0.2 = 0.35 | Use the complement |  |
| L3 | `s4-1uo8xtq` | Three coins are tossed. Find the probability of getting at least one head. | 7/8 | 0.875 | There are 8 outcomes; only TTT has no head. P = 1 − 1/8 = 7/8 | Count the opposite | tree H |
| L3 | `s4-1pskcvn` | Two fair dice are rolled. Find the probability that the two numbers are different. | 5/6 |  | 6 of the 36 outcomes are doubles, so P(different) = 1 − 6/36 = 30/36 = 5/6 | Use the complement |  |
| L3 | `s4-07caovp` | A bag holds 4 red marbles and some green ones. After 6 more green marbles are added, the probability of taking a red marble is 1/5. How many green marbles were in the bag at first? | 10 |  | 4 red must be 1/5 of the marbles, so there are 20 marbles: 4 + g + 6 = 20, g = 10 | Write an equation |  |
| L3 | `s4-0h7je8v` | Two fair dice are rolled and the two numbers are multiplied. Find the probability that the product is odd. | 1/4 | 0.25 | The product is odd only when both numbers are odd: 3 × 3 = 9 of 36 outcomes, P = 1/4 | Spot the structure |  |
| L3 | `s4-1el09n2` | A 2-digit number is made using two different digits from 1, 2, 3 and 4. How many different numbers can be made? | 12 |  | 12, 13, 14, 21, 23, 24, 31, 32, 34, 41, 42, 43: 4 choices for the first digit and 3 for the second, 4 × 3 = 12 | List systematically |  |
| L3 | `s4-0084kk2` | A whole number from 1 to 50 is chosen at random. Find the probability that it is a perfect square. | 7/50 | 0.14 | 1, 4, 9, 16, 25, 36, 49: 7 of the 50 numbers, P = 7/50 | List systematically |  |

## Year 9 chapter → s4 units (the study plan link, decision 7)

For a chapter rated Weak or Developing in the latest ability test, the study plan shows one "Practise in Years 7–8"
button per unit below. The same data is `S4_LINK` in `index.html` (written by `--write`). Chapters 10 and 20 are
review chapters and have no ability test rating.

| Year 9 chapter | s4 units |
|---|---|
| 1 | Unit 4 Algebraic expressions |
| 2 | Unit 11 Pythagoras' theorem; Unit 6 Primes, roots and indices |
| 3 | Unit 3 Percentages |
| 4 | Unit 4 Algebraic expressions |
| 5 | Unit 5 Equations |
| 6 | Unit 5 Equations; Unit 4 Algebraic expressions |
| 7 | Unit 15 Properties of geometrical figures; Unit 9 Angle relationships |
| 8 | Unit 6 Primes, roots and indices |
| 9 | Unit 14 Ratios and rates |
| 11 | Unit 17 Linear relationships |
| 12 | Unit 18 Probability |
| 13 | Unit 11 Pythagoras' theorem; Unit 14 Ratios and rates |
| 14 | Unit 5 Equations; Unit 17 Linear relationships |
| 15 | Unit 4 Algebraic expressions |
| 16 | Unit 8 Area; Unit 12 Circles; Unit 13 Volume; Unit 7 Perimeter |
| 17 | Unit 5 Equations; Unit 4 Algebraic expressions |
| 18 | Unit 14 Ratios and rates |
| 19 | Unit 10 Data and graphs; Unit 16 Data analysis |
