# Phase 2b-4: ruler, jug, kitchen scale and symmetry lines (engine only)

Branch `feature/figures-2b4`. Three new figure types and one addition to the polygon for `renderFig` in `index.html`,
for measurement and symmetry in Stages 2 and 3. This follows Phase 2b-1 (`docs/figures-2b.md`), 2b-2
(`docs/figures-2b2.md`) and 2b-3 (`docs/figures-2b3.md`) and keeps all their shared rules. **This PR changes no
question.** The Year 9 ID snapshot, the s4 and s2 versions, `content/s4.js`, `content/s2.js`, the Year 9 pixel check
and the marking diff are unchanged. The figures are shown only in the test-only fixture course
`tests/fixtures/fx-figures-2b4.js` (`fxi`). That course is added to `COURSES` by the tests, never by `index.html`.

## 1. Rules shared by every type

These are the earlier 2b rules, not repeated here: inline SVG with `role="img"`, an `aria-label` and a `<title>`; labels
16 units and scale numbers 15; wide-font layout (labels laid out for 1.3 times their estimated width, 1.2 for digits
alone); labels at least 8 units apart; everything inside the viewBox; works at 320 px in light and dark with colours
from the existing palette; drawn to scale; REQUIRED or HELPFUL through `need`. What this phase adds:

- **Readings are data; computed amounts are not.** A ruler mark, a jug level and a scale reading are what the student
  reads, so the alt text gives them (a screen reader user reads them there). A length found by subtraction, an amount
  still to pour, a difference of two readings or a count of lines of symmetry is never in the figure or its alt text.
- **Bad input draws nothing.** Each type checks its data (`f2ruOk`, `f2jgOk`, `f2dlOk`, and `f2symOk` for the polygon).
  A figure that breaks a rule is not drawn, and `tests/figures-2b4.test.js` names the rule.
- **Every existing figure is unchanged.** All 372 figures of Year 9 (questions and cards), the bank, Stage 4, Stage 2
  and the fixture courses `fxf`, `fxg` and `fxh` are drawn byte for byte as main draws them, with the same alt text, in
  the Year 9 layout and in a course's wide-font layout. A polygon without `sym` draws exactly as before.

## 2. The types

### a. `ruler`: a horizontal centimetre ruler

```js
fig: { t: "ruler", need: "R", cm: 12, mm: true,
       objs: [{ from: 2, to: 9.5, l: "Pen" }, { from: 0, to: 6.8, l: "Ribbon" }] }
```

- **Fields.**
  - `cm`: the length, a whole number from 5 to 20.
  - `mm` (optional, default false): millimetre marks. Only up to 14 cm, so a millimetre is at least 1.8 units (1.5 px
    or more at 320 px).
  - `every` (optional, default 1): the step of the numbered centimetres, 1 to 10.
  - `objs` (optional): up to 2 objects, each `{ from, to, l }` in cm, `0 ≤ from < to ≤ cm`. Whole centimetres
    without `mm`; multiples of 0.1 with `mm`. An object may start at any mark, not only 0.
- **Scale.** A centimetre is `min(28, 252 / cm)` units (rounded down to 0.1), so the ruler is at most 252 units long
  plus 12 at each end.
- **Ticks.** A long tick (16) at every centimetre. With `mm`, a medium tick (11) at every half centimetre and a short
  tick (6) at every other millimetre. The numbers hang under the long ticks, centred on them, with "cm" at the right end.
- **Numbering step.** `every` (or 1) is kept when every two neighbouring numbers are at least 8 units apart in a wide
  font. Otherwise the step goes to 2, then 5. All 16 lengths: every 1 cm for 5–10 cm, every 2 cm for 11–18 cm (the
  two-digit numbers no longer fit), every 5 cm for 19 and 20 cm. The alt text says "numbered every 2 cm" when the step is not 1.
- **Objects.** Plain rounded bars (14 tall, corners 4) above the ruler: the first 10 units above it, the second 12 above
  everything of the first. Each bar's ends are exactly on its marks, with a thin dotted guide from each end straight
  down to the ruler. Two bars use two palette tints (`fc1`, `fc3`).
- **Object labels.** To the right of the bar, else to the left, else above it: the first place 5 units from every bar,
  8 from the other label, clear of every guide, and within 36 units of the ruler's ends. The objects are stacked in
  their order, else the other way up (so a label above the lower bar is never crossed by the upper bar's guides). When
  neither order fits, the figure is not drawn.
- **Alt text.** "A centimetre ruler from 0 to 12 cm with millimetre marks, numbered every 2 cm. Pen lies along it from
  2 cm to 9.5 cm. Ribbon lies along it from 0 cm to 6.8 cm." No lengths.

### b. `jug`: a measuring jug

```js
fig: { t: "jug", need: "R", max: 2000, major: 500, minor: 250, unit: "L", level: 1250 }
```

- **Fields.** `max` (mL), `major` (the numbered step), `minor` (the unnumbered step), `level` (mL, a multiple of
  `minor`, 0 to `max`), `unit` (`"mL"` by default, or `"L"` to number in litres: 0.5 L, 1 L, 1.5 L), `l` (optional
  label under the jug). `major` divides `max` (2 to 9 numbered steps) and `minor` divides `major` (at most 40 marks).
- **Drawing.** Straight sides, so the scale is even: 0 at the inside of the base, `max` 180 units up, the wall 18
  units higher, a spout on the left and a handle on the right. A long tick (18) at every numbered step and a short one
  (9) at every other mark, from the left wall inwards; the numbers, with their unit, outside the left wall, so the
  water never touches them. No 0 label.
- **Thousands space.** In mL, the numbers from 1 000 up, and the alt text, have the narrow no-break space U+202F.
- **Water.** A light tint (`fliq`, the palette's `--fig-c6`, no stroke) up to the level, with a clear top line in the
  accent colour (`flvl`). There is no level label: the student reads it. An empty jug draws no water.
- **Alt text.** "A measuring jug marked from 0 to 2 L, labelled every 0.5 L, with marks every 0.25 L. The water is at
  1.25 L." In the jug's own unit. With `l`, it starts "Jug A: a measuring jug …".

### c. `dial`: a kitchen scale with a round dial

```js
fig: { t: "dial", need: "R", max: 5, major: 1, minor: 0.25, val: 2.75, unit: "kg" }
```

- **Fields.** `max`, `major`, `minor`, `val` (a multiple of `minor`, 0 to `max`), `unit` (`"g"` or `"kg"`). `major`
  divides `max` (2 to 12 numbered steps) and `minor` divides `major` (at most 66 marks).
- **Fixed geometry.** A face of radius 110. 0 at the top, clockwise, `max` 330° round (30° before 0, as on a real
  kitchen scale), so 0 and `max` never share a place.
- **Ticks and numbers.** A long tick (12) at every numbered step and a short one (6) at every other mark, round the
  edge. The numbers inside, each on its tick's line and as far out as its wide-font box allows while staying 5 units
  inside the long ticks (a wide number at 3 o'clock sits further in than one at 12).
- **Thousands space.** Numbers from 1 000 up, and the alt text, have the narrow no-break space U+202F.
- **Pointer.** One accent line from the centre, 44 units long, with a dot at the centre. Like the clock's hands it
  stops short of the numbers: the data check rejects a scale whose numbers would come within 4 units of the pointer's
  reach (5-digit numbers, for example), so the pointer never crosses one.
- **Unit.** Under the centre; above it when the pointer points down (between 110° and 250°), so the pointer never
  crosses it.
- **Alt text.** "A kitchen scale dial from 0 to 5 kg, labelled every 1 kg, with marks every 0.25 kg. The pointer is at
  2.75 kg."

### d. Dashed lines on a polygon: `polygon` with `sym`

```js
fig: { t: "polygon", need: "R", regular: 4, sym: [["m0", "m2"], ["v0", "v2"]] }
```

- **Field.** `sym` (optional): a list of lines, each `[p, q]`, where `p` and `q` are `"v<k>"` (vertex k) or `"m<k>"`
  (the midpoint of side k, from vertex k to vertex k + 1), counted from 0. Works for regular polygons and polygons given
  by points. Two different points, each on the polygon.
- **Drawing.** Dashed (6 4), in the accent colour (`fsl`), from `p` to `q` and carried 10 units past both. Drawn after
  the outline and the diagonals and before every label, so the labels keep clear of them.
- **Alt text.** The polygon's own alt text, then "A dashed line runs from vertex A to vertex C." or "… from the midpoint
  of side AB to the midpoint of side CD." for each line (with the vertex names, else "vertex 1", "side 1"). It never
  says how many lines of symmetry the shape has, nor whether a line is one.

## 3. Decisions the brief did not settle

1. **`every` can go to 5, not only 2.** At 20 cm a centimetre is 12.6 units, and "18" and "20" do not fit 8 units apart
   even every 2 cm (5.4 units apart). So the 19 and 20 cm rulers are numbered every 5 cm. The 11–18 cm rulers are
   numbered every 2 cm, the brief's case: two neighbouring two-digit numbers need about 20 units in a wide font.
2. **Millimetre marks only up to 14 cm.** Beyond that a millimetre would be under 1.8 units, less than 1.5 px at
   320 px.
3. **Object labels: right, left, then above; the stacking order flips when needed.** A long label on a bar that ends
   near the ruler's right end goes above the bar, and then the other object is stacked under it so its guides do not
   cross the label. A figure no order can lay out is rejected, not drawn badly.
4. **The jug has straight sides.** A real jug flares, but then its scale would not be even. Straight sides keep every
   mark at its true height. The scale is on the left, the handle on the right.
5. **Dial: radius 110 and a pointer of 44.** With numbers placed by their width, a 4-digit number at 3 or 9 o'clock
   sits about 73 from the centre and its inner side about 53, so a 44-unit pointer stays 6 or more units clear. The
   first draft (radius 100, numbers on a circle of 72) put "1500" on the long ticks in the browser check.
6. **The unit moves above the centre when the pointer points down,** so the pointer never crosses it.
7. **The two object bars differ in hue, not lightness.** The palette's tints all have about the same lightness
   (contrast 1.1 or less between any two in light mode), so the test checks that the two bars have different colours,
   each at least 1.1 against the card, and each carries its own label.
8. **One fixture figure is HELPFUL:** the regular hexagon with all its lines drawn (question 15), because "a regular
   hexagon" is enough to answer. The rest are REQUIRED.

## 4. As built: the fixture questions (`tests/fixtures/fx-figures-2b4.js`, course `fxi`)

Written by `node tests/make-fx-figures-2b4.js --write`, which computes every answer from the figure's data (lengths in
tenths of a centimetre, amounts in millilitres, masses in hundredths, all whole numbers; a line of symmetry by
reflecting every vertex). `tests/figures-2b4.test.js` checks the file is up to date and works each answer out again from
the drawn SVG.

| # | ID | Level | Figure | Question | Answer |
|---|---|---|---|---|---|
| 1 | `fxi-0q85oow` | L1 | ruler 10 cm, Pencil 0 to 7 | How long is the pencil, in cm? | 7 |
| 2 | `fxi-1hyr1s7` | L2 | ruler 12 cm (every 2), Crayon 3 to 11 | The crayon does not start at 0. How long is it? | 8 |
| 3 | `fxi-0uc2xy6` | L2 | ruler 10 cm with mm, Key 0 to 6.4 | How long is the key, in cm? | 6.4 (or 64 mm) |
| 4 | `fxi-0px83lj` | L1 | ruler 15 cm (every 2), Rope 4 to 14 | How long is the rope, in cm? | 10 |
| 5 | `fxi-1191efq` | L3 MC | ruler 12 cm with mm, Pen 2 to 9.5, Ribbon 0 to 6.8 | How much longer is the pen than the ribbon? | C (0.7 cm) |
| 6 | `fxi-1mhonwl` | L1 | jug 1000 mL, every 250, marks 50, level 600 | How much water is in the jug, in mL? | 600 |
| 7 | `fxi-0qd6ygp` | L1 | jug 500 mL, every 100, marks 25, level 175 | How many mL of water are in this small jug? | 175 |
| 8 | `fxi-1mj33e0` | L2 | jug 2 L in litres, every 0.5 L, marks 0.25 L, level 1.25 L | How many litres of water are in the jug? | 1.25 (or 1250 mL) |
| 9 | `fxi-0zr2vsd` | L3 MC | jug 1000 mL, every 200, marks 50, level 650 | How much more water to fill it to 1 L? | A (350 mL) |
| 10 | `fxi-1161vtc` | L1 | dial 1000 g, every 200, marks 50, pointer 450 | How heavy are the apples, in g? | 450 |
| 11 | `fxi-0l1hdf0` | L2 | dial 5 kg, every 1, marks 0.25, pointer 2.75 | How heavy is the bag of potatoes, in kg? | 2.75 (or 2750 g) |
| 12 | `fxi-01joyre` | L3 MC | dial 2000 g, every 500, marks 100, pointer 1300 | Some flour is taken out and the pointer moves to 800 g. How much was taken out? | E (500 g) |
| 13 | `fxi-1dvntec` | L1 | rectangle ABCD, dashed line through the midpoints of AB and CD | Is the dashed line a line of symmetry? | yes |
| 14 | `fxi-0s694lz` | L1 | rectangle ABCD, dashed diagonal AC | Is it a line of symmetry? | no |
| 15 | `fxi-13zn2td` | L2 | regular hexagon, all 6 lines drawn (HELPFUL) | How many lines of symmetry? | 6 |
| 16 | `fxi-1doikcg` | L3 MC | square, 2 lines drawn (a middle line and a diagonal) | How many more lines of symmetry? | B (2) |

Multiple-choice options (wrong ones from real mistakes): 5 is 2.7, 7.5, **0.7**, 6.8, 16.3 cm; 9 is **350**, 650,
450, 1650, 300 mL; 12 is 1300, 800, 2100, 400, **500** g; 16 is 4, **2**, 0, 1, 6. Questions 13 and 14 use
`kind: "word"`.

## 5. Gaps still open

- **Letters as shapes.** Symmetry questions about capital letters (A, H, M, S…) need letter outlines as polygons, or a
  letter figure type. Not built: a `polygon` with `pts` can draw a block letter, but there is no letter type.
- **Two polygons in one figure.** "Which shape has more lines of symmetry?" needs two polygons side by side. A figure
  draws one polygon; the `squares` type can show up to 3 shapes on a grid, but not polygons with dashed lines.

## 6. Tests

- `tests/figures-2b4.test.js` (node):
  - each fixture figure drawn to its data: ruler ticks even and on their tenths, numbers on their ticks, every object's
    ends on its marks (0.05 units) with guides straight down; jug ticks at their heights and the water's top line at
    its level; dial ticks and numbers at their angles, numbers 5 units inside the ticks, the pointer at its value
    (0.08 units at its tip) and crossing no text; each dashed line through its vertex or midpoint and 10 units past both;
  - every text inside the viewBox and 8 units from every other text; the alt text gives the readings and never a
    computed answer, never "symmetry" or a count of lines;
  - 15 edge cases (a pointer on a number, on 0 and at max; empty and full jugs; the longest rulers; labels going left
    or above; an irregular polygon's dashed lines);
  - the numbering step for every length from 5 to 20 cm (every 1, 2 or 5);
  - 24 bad inputs, nothing drawn;
  - the fixture up to date, every question different, each answer worked out again from the drawn SVG, every typed
    answer marked right;
  - every existing figure (372) byte for byte as main draws it, with its alt text, in both layouts;
  - 20 deliberate faults, each caught (ticks too far apart, an object end 1.5 units off, mm ticks on the wrong tenth,
    numbers touching, a guide stopping short, a label on its bar, a length in the alt text, the water one mark high,
    the jug's numbers on the water, an uneven jug scale, the pointer 3° off, the pointer reaching the numbers, a full
    turn dial, numbers on the ticks, a dashed line 6 units past, a dashed line to the wrong point, "symmetry" in the alt
    text, the lines counted, a clock face 1 unit larger and a polygon's alt text changed).
- `tests/figures_2b4_ui.py` (browser): the fixture course on 320 px, iPhone, iPad and laptop, light and dark; every
  figure with an alt text inside its card; a centimetre at least 12 px, a millimetre at least 1.5 px, the jug's and the
  dial's marks at least 3 px apart; no figure text smaller than the smallest Year 9 figure text; the water and the bars
  against the card; the water's top line, the pointer and the dashed lines in the accent colour; "Show diagrams" off
  hides only the HELPFUL figure; no sideways scroll, no page or console errors. Screenshots go to
  `tests/output/figures-2b4/` and are not committed.
- `tests/figure_labels_ui.py` measures every `fxi` figure with the label rules, in the page's font and in DejaVu Sans.
- With `--live`, both suites run as origin/main has them. Before this PR is merged, main has no copy, so the branch's
  copy runs and prints "nothing to check".
