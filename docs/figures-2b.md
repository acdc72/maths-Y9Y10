# Phase 2b-1: data and graph figures (engine only)

Branch `feature/figures-2b1`. Eight new figure types for `renderFig` in `index.html`, so later phases (2c, Stage 2,
Stage 3, Year 9 Ch 12) can use them. **This PR changes no question.** The Year 9 ID snapshot, the s4 version,
`content/s4.js` and the Year 9 pixel check are unchanged, and the marking diff shows no new change. The figures are
shown only in the test-only fixture course `tests/fixtures/fx-figures-2b.js` (`fxf`). That course is added to
`COURSES` by the tests, never by `index.html`.

## 1. Rules shared by every type

- **Drawing.** Every type is an inline SVG drawn by the existing figure canvas (`figCanvas`). Each figure has:
  - `role="img"`, an `aria-label` and a `<title>`;
  - the stroke and text classes of the other figures (`fs`, `fa`, `fd`, `fax`, `fgl`, `ftk`, `fl`, `fu`), so it
    follows light and dark through the CSS variables;
  - every mark inside the viewBox.
- **Wide fonts (PR #28 review).** Labels are drawn in the system font (`'Segoe UI', system-ui`), so a phone or tablet
  may draw them wider than this PC: DejaVu Sans, a common Linux system font, is up to 1.29 times the canvas's width
  estimate. Every figure of these types, every Phase 2b-2 figure and every figure of a course other than Year 9 is
  drawn for labels `F2_WIDE` = 1.3 times the estimate (`FIG_WIDE` in `renderFig`):
  - a label is placed only where a label that wide would be clear of every line and label;
  - a label of digits alone (a tick number, a value) is allowed 1.2 times (`F2_WIDE_DIG`; DejaVu Sans digits are 1.16
    times the estimate);
  - the viewBox keeps a label that wide at least 2 units inside (with its 6-unit pad, so a figure whose labels already
    fit keeps its viewBox).

  Year 9's figures are drawn as before (the Year 9 pixel check is unchanged).

  Sector and Venn fills use six new CSS variables, `--fig-c1` … `--fig-c6`. Each is one light tint and one dark
  tint, and every fill also has a label, so colour never carries meaning alone.
- **Common fields.**
  - `need: "R"` or `"H"`, as for every figure. A data graph almost always holds the data, so it is `"R"`.
  - `alt` overrides the generated alt text. `desc` is put in front of it.
  - `cap` is a caption under the figure, e.g. a graph title.
- **Text size.** Labels are 16 units and tick numbers 15 units; nothing is under 14 units. The existing minimum is
  13 units, used for "Not to scale". Every figure is at most 300 units wide (`GRID_W`), like the numbered grid. On a
  320 px screen, every text is checked to be at least as large as the smallest text in the Year 9 figures there.
- **Label rules.** These are the label rules of docs/diagram-audit.md 5.9, 5.11 and 5.12, as they apply to charts:
  - no label within 2 units of another label;
  - no stroke, bar, dot or symbol closer to a label than the label's halo plus half the stroke width;
  - grid lines are cut around a label that sits inside the plot area;
  - every label belongs to its own mark: a branch label is nearest its own branch, a sector name is inside its own
    sector or on a pointer from it, and a region value is inside its own Venn region.
- **The answer is never printed in a figure, and never in its alt text** (owner's review of PR #25: the alt text is
  part of the figure). Tick numbers on an axis are the exception, as now. In the alt text, a value given in the
  figure's data may appear, because it is what the question asks the student to read (a bar value, a count). A
  computed value (a sector angle, a total) or set notation for a shaded region may not. Question writers therefore
  leave out the value that is asked for: `show: false` on a column graph, "?" in a table, Venn or tree.
- **Accuracy.** Each type's accuracy rule is below. Each one is checked in `tests/figures-2b.test.js` on the drawn
  SVG (its coordinates), not just on the data.

## 2. The types

### a. `dotplot`: dot plot

```js
fig: { t: "dotplot", need: "R", from: 0, to: 6, step: 1, counts: { 1: 2, 2: 4, 3: 1, 5: 3 },
       title: "Goals scored" }
```

- **Fields.**
  - `from`, `to`, `step` give the number axis: 2 to 13 ticks, and every tick is numbered.
  - `counts` maps a tick value to a count from 1 to 8. A value that is not on a tick is an error.
  - `title` is the axis title, centred under the numbers.
- **Drawing.**
  - Dots of radius 6 are stacked straight up from the axis, 14 units apart, centred on their tick.
  - The ticks are at least 22 units apart.

### b. `column`: column graph

```js
fig: { t: "column", need: "R", cats: ["Mon", "Tue", "Wed"], vals: [12, 8, 14], step: 2, max: 16,
       x: "Day", y: "Number of students", show: false }
```

- **Fields.**
  - `cats` holds 2 to 6 short names. A name may wrap at its spaces onto two lines, and each line must fit under its
    own bar.
  - `vals` are whole multiples of `step`.
  - `max` is the top of the y axis, a multiple of `step` and at least the largest value. It defaults to the largest
    value rounded up to a step. There are at most 10 steps.
  - `x` and `y` are the axis titles.
  - `show: true` prints each value above its bar.
- **Drawing.**
  - The y axis starts at 0.
  - There is a grid line and a number at every step, and the steps are at least 16 units apart.
  - Each bar's top is on its own grid line.
  - The y title is above the y axis, written across the page (rotated text is hard to read on a phone). The x title is
    under the category names.
  - **Category names at least 8 units apart, in a wide font too** (PR #28 review). Each bar has a slot of 56 units
    (less when 6 bars would pass the grid width). When two neighbouring names, at 1.3 times their estimated width,
    would come closer than 8 units, the slots get wider, up to the grid width. If that is still not enough, every
    second name goes on a second row, 8 units below the line of the first row. A graph whose names already fit is drawn exactly as
    before: of the column graphs in the app and the fixture, `s4-0yivmfa` (Walk, Bus, Car, Bike) and fixture 3 (Mon to
    Thu) are unchanged; `s4-1xaaxtl` (Apples, Bananas, Pears, Grapes) and fixture 4 (six colours) have two rows.

### c. `picture`: picture graph

```js
fig: { t: "picture", need: "R", cats: ["Red", "Blue", "Green"], vals: [8, 14, 6], per: 4, unit: "cars" }
```

- **Fields.**
  - `cats` holds 2 to 6 rows.
  - `per` is the value of one symbol, a whole number from 2 up. Every value is a multiple of `per / 2`, so the
    graph uses whole and half symbols only.
  - A row has at most 9 symbols.
  - `unit` is optional and is added to the key.
- **Drawing.**
  - The symbol is a plain filled circle, with no emoji or icon. A half symbol is the left half of a circle.
  - Every row starts at the same 0 line, a thin vertical line. The symbols are 22 units apart.
  - A key under the graph shows one symbol and "= 4 cars". The alt text says "Key: each circle stands for 4 cars".

### d. `sector`: sector graph (pie chart)

```js
fig: { t: "sector", need: "R", cats: ["Walk", "Bus", "Car", "Bike"], vals: [9, 12, 10, 5], pct: false }
```

- **Fields.**
  - `cats` holds 2 to 6 names, and `vals` holds positive numbers.
  - Each sector's angle is `360 × value / total`, and every angle is at least 18°.
  - `pct: true` adds the percentage to each name, e.g. "Bus 33.3%", to 1 decimal place and only when needed.
- **Drawing.**
  - The first sector starts at 12 o'clock and the sectors run clockwise, in order. The radius is 75 units, or less
    (in steps of 5, down to 55) when names outside the circle, in a wide font, would make the figure wider than 300.
  - Every sector has a fill (`--fig-c1` …) and a name. The name goes inside the sector when it fits. Otherwise it
    goes just outside, on a short pointer from the middle of the arc.
- **Accuracy.** The sector angles, measured from the drawn arcs, add to 360° and each one matches its value to 0.5°.

### e. `line`: line graph, and distance–time graph

```js
fig: { t: "line", need: "R",
       x: { from: 0, to: 6, step: 1, title: "Time (h)" },
       y: { from: 0, to: 300, step: 50, title: "Distance (km)" },
       series: [ { pts: [[0,0],[2,150],[3,150],[5,300]], l: "Car" },
                 { pts: [[0,0],[6,300]], l: "Truck" } ] }
```

- **Fields.**
  - `x` and `y` are the axes: 2 to 12 steps in x and 2 to 10 in y. The title gives the units.
  - `series` holds one or two lists of points, in order of x. Each point is on a whole step in x and in y.
  - `l` names a series. It is shown in a key only when there are two series.
- **Drawing.**
  - There is a grid line and a number at every step: x steps are at least 20 units apart, y steps at least 16.
  - The points are dots of radius 3.5, joined by straight segments. A flat segment (a stop) is allowed.
  - The second series is dashed and has hollow dots.
  - The y title is above the y axis and the x title under the x numbers. A key under the graph shows a short solid
    and a short dashed line with the names.
- **Accuracy.** Every point is on a grid line crossing.

### f. `tree`: tree diagram

```js
fig: { t: "tree", need: "R", br: [
         { o: "H", l: "1/2", br: [ { o: "H", l: "1/2" }, { o: "T", l: "?" } ] },
         { o: "T", l: "1/2", br: [ { o: "H", l: "1/2" }, { o: "T", l: "1/2" } ] } ],
       ends: true, sep: "" }
```

- **Fields.**
  - Each branch has:
    - `o`, the outcome at its end (e.g. "H");
    - `l`, the label on the branch (a probability such as "1/2", "0.3" or "?", or any short text);
    - `br`, the next stage.
  - There are 1 to 3 stages, with 2 or 3 branches from each point, and at most 12 ends.
  - `ends: true` writes the whole outcome at each end, e.g. "HT": the outcomes joined by `sep`, or the end's own
    `end` text.
- **Drawing.**
  - The tree grows left to right. The ends of one point are 32 to 46 units apart. Between two groups of ends from
    different points there is 18 units more for each stage back to where their paths split (decision 9).
  - Each branch is a straight line from one outcome to the next.
  - Each branch label sits beside its own branch: above the top branch, below the bottom one, above a middle one. It
    is nearer its own branch than any other line (as in 5.7).
  - **Any two branch labels are at least 8 units apart** (their ink boxes; owner's review of PR #25).
  - **The viewBox holds every end label** ("HHH", "HHT", …) in a wide font, with room to spare (PR #28 review): room
    for 1.3 times its estimated width and 6 units more, then the 6-unit pad. Before, the box allowed 0.56 of the font
    size for each letter, and "HHH" in a three-coin tree ran up to 2.7 units past the right edge.
  - The alt text lists every path from the start to an end, e.g. "Paths: H (1/2) then H (1/2), ends HH; H (1/2) then
    T (1/2), ends HT; …". An unknown is written "T, label ? (to find)".
- **Accuracy.** When every label from one point is a probability (a fraction, a decimal or "?"), the known ones add to
  1 exactly. If there is one "?", the known ones add to less than 1, so the "?" can be found.

### g. `twoway`: two-way table

```js
fig: { t: "twoway", need: "R", corner: "", rows: ["Boys", "Girls", "Total"], cols: ["Yes", "No", "Total"],
       cells: [[12, 8, 20], [9, "?", 25], [21, 24, 45]] }
```

- **Fields.**
  - `rows` and `cols` each have 2 or 3 headings plus "Total" (the last row and the last column are the totals).
  - `cells` holds a number or "?" in each cell, totals included.
- **Drawing.**
  - The table is drawn in SVG, with a line between rows and between columns. The total row and the total column
    have a heavier line before them.
  - The headings are bold.
  - Each column is wide enough for its heading and its numbers in a wide font (1.3 times the estimate), with 6 units
    each side (PR #28 review: "No sport" in `s4-0qaqtv9` touched its column lines in DejaVu Sans).
  - The alt text reads the table row by row.
- **Accuracy.**
  - When every cell is given, each row adds to its total and each column adds to its total.
  - Each "?" must be solvable: it is the only unknown in its row or column, or it can be found after other "?"s have
    been found that way. Solving all of them gives whole numbers, 0 or more, and every sum is then right.

### h. `venn`: Venn diagram

```js
fig: { t: "venn", need: "R", sets: ["Soccer", "Tennis"], n: { a: 8, b: 5, ab: 4, out: 3 }, total: 20,
       u: "ξ", shade: "" }
fig: { t: "venn", need: "R", sets: ["A", "B", "C"],
       n: { a: 5, b: 4, c: 6, ab: 2, ac: 3, bc: 1, abc: 2, out: "?" }, total: 25 }
```

- **Fields.**
  - `sets` has 2 or 3 names, shown beside their circles.
  - `n` gives a value for each region:
    - 2 sets: `a` (A only), `b`, `ab` and `out` (outside every circle);
    - 3 sets: `a`, `b`, `c`, `ab`, `ac`, `bc`, `abc` and `out`.

    Each value is a count, a probability or "?". `n` may be left out to give a diagram for set notation with
    shading only.
  - `total` is the universal total: a count, or 1 for probabilities.
  - `u` is the label in the rectangle's corner (default "ξ").
  - `shade` works with 2 sets only. It is one of `"A∩B"`, `"A∪B"`, `"A only"`, `"B only"`, `"A′"`, `"B′"` or
    `"neither"`, and fills that region.
- **Drawing.**
  - The circles are inside a rectangle for the universal set. Each value sits in its own region, clear of every arc.
  - With shading, the region is filled and the alt text names it.
- **Accuracy.** The region values add to `total` exactly. With one "?", the rest add to `total` or less, so the "?"
  can be found. More than one "?" is an error.

### i. `box`: box plot (Year 10 PR 6)

```js
fig: { t: "box", need: "R", from: 20, to: 100, step: 5, every: 2, title: "Mark",
       plots: [ { l: "Class A", v: [40, 50, 60, 70, 85] },
                { l: "Class B", v: [30, 45, 65, 80, 95], out: [] } ] }
```

- **Fields.** `from`, `to`, `step` (a light grid line at every step), `every` (a number at every `every`-th step), `title` under the axis. 1 to 3 `plots`: `v` = [minimum, Q1, median, Q3, maximum] in order, `l` an optional name above the plot,
  `out` optional outliers (dots). Every value is on a grid line. Bad input (not 5 values, step 0, `to` not above `from`) draws nothing.
- **Drawing.** One number axis; a box from Q1 to Q3 with a line at the median, whiskers to the minimum and maximum with end caps, dots for outliers. The grid lines stop at the top of the figure (inside the viewBox).
- **Alt text.** The positions a sighted student reads (where each whisker ends, the box from and to, the line inside it, a separate dot); never the words "median", "quartile" or "range".

### j. `scatter`: scatter plot (Year 10 PR 6)

```js
fig: { t: "scatter", need: "R", x: { from: 0, to: 10, step: 1, title: "Hours of study (x)" }, y: { from: 0, to: 100, step: 10, title: "Test mark (y)" },
       pts: [[1, 50], [2, 40]], fit: [[0, 40], [10, 90]] }
```

- **Fields.** `x` and `y` as in the line figure; `pts` the points; `fit` optional, two points of a straight line of best fit. Every point and both ends of the line are on grid crossings. No `pts` or a step of 0 draws nothing.
- **Drawing.** The line figure's axes, grid and dots, with no segments between the points; the line of best fit is one straight line. The alt text lists the points and, if there is a `fit`, its two ends; never an equation.
- **Tests.** tests/y10-statfigs.test.js reads both types back from the drawn SVG; every other figure is byte for byte as on main.

### k. `poly`: a polynomial curve on the grid figure (Year 10 PR 7a)

```js
fig: { t: "grid", need: "R", read: true, x: [-3, 3], y: [-4, 4], curves: [{ fn: "poly", a: 1, z: [-2, 0, 2] }] }
```

- **Fields.** The curve is y = a(x − z1)(x − z2)(x − z3): `z` lists the zeros, a repeated zero twice (the curve touches the x-axis there); `a` is optional (1). No `z` (or an empty one) draws no curve.
- **Drawing.** A fine polyline (40 points a unit), clipped exactly at the window (bisection to the edge), so it ends on the window's edge; never labelled (the equation, a zero or `a` is the answer). A numbered grid only for "Use the graph"; every other polynomial is a sketch (`style: "sketch"`).
- **Alt text.** "a smooth cubic curve that crosses the x-axis at 3 points" (a sketch or a grid that is not read), or each zero as it crosses or touches (a read grid), then whether it rises or falls to the right; never an equation.

### l. `trig`: sin and cos graphs (Year 10 PR 7a)

```js
fig: { t: "trig", need: "R", y: [-3, 5, 1], curves: [{ fn: "sin", a: 3, c: 1 }] }
```

- **Fields.** x always goes from 0° to 360°: a light grid line every 30° and a number every 90°. `y: [lowest, highest, step]` (lowest at most 0, highest above 0, step above 0; every y number is on its grid line). Each curve is y = a·sin(bx) + c or a·cos(bx) + c (`a` and `b` are 1 and `c` is 0 if left out); the second curve is dashed.
  Bad input (step 0, no curves, an unknown function) draws nothing.
- **Alt text.** The window and a wave through the values at 0°, 90°, 180°, 270° and 360°; never an equation, an amplitude or a solution.

### m. `axes`: x and y axes on the circle figure (Year 10 PR 7a)

- `axes: 1` on `t: "circle"` draws an x axis and a y axis through the centre (with arrows and the letters x and y), each longer than the radius, for the unit circle. A circle figure without `axes` is drawn byte for byte as before. The alt text adds "on x and y axes that cross at its centre".
- **Tests.** tests/y10-funcfigs.test.js reads the three forms back from the drawn SVG; every other figure is byte for byte as on main.

### n. `cgeo`: circle geometry (Year 10 PR 7b)

- `{ t: "cgeo", need: "H", on, pts, segs, angs, lens, right, hide }`. The circle has radius 1 and centre O. `on`: points on the circle with their angle in degrees. `pts`: other points, in order: `["tan", A, B]` where the tangents at A and B meet,
  `["tl", A, k]` on the tangent at A, k radii along, `["meet", A, B, C, D]` where line AB meets line CD, `["on", A, B, t]` on AB at t of the way. `segs`: the lines to draw. `angs`: angle labels (`{ABC: "34°"}`, the unknown is "θ").
  `lens`: length labels (`{AB: "3 cm"}`). `right`: right-angle marks. `hide`: points drawn without a letter. The centre is drawn only when a line uses O. Bad data (an unknown letter, a bad rule, parallel lines that meet, tangents at the ends of a diameter) draws nothing and gives no error.
- Drawn to scale: every numeric angle label equals the drawn angle, length labels are in proportion to the drawn lengths. The alt text gives only what a sighted student can read, never the answer or the name of a theorem.
- **Tests.** tests/y10-circlefigs.test.js reads the 14 figures back from the drawn SVG; every other figure is byte for byte as on main.

### o. `area`, `quart` and small additions (Year 10 y10-summary-cards)

- `{ t: "area", need: "H", a, b, r, cells: [4 labels], open, alt }`: an area model of a square with side a + b. `r` = the size of b compared with a (the part b is at least 52 units). `cells`: the four areas (top left, top right, bottom left, bottom right). `open`: the last cell is not there yet (dashed). `alt` is required; fewer or more than 4 cells draws nothing.
- `{ t: "quart", need: "H", v: [an odd number of values in order], q: [Q1, median, Q3], alt }`: the values in a row, the middle one in a box with the word "median", a line under each half with its quartile. An even number of values, or no `q`, draws nothing.
- `numberline`: `ray: "left" | "right"` draws an arrow from the first point (open or closed as the point). `venn`: `shade: "A"` shades the whole first circle. `trig`: `hl` = a dashed horizontal line (a number), `at` = the angles where it meets the curve (a list of numbers); anything else is ignored. `grid` curve `fn: "poly"`: `k` moves it up or down. `rtri`: `tall` = a taller triangle, so that a 30° label fits. Bad data never gives NaN or an error. `triSolve` also draws two sides and the angle between them to scale.
- Card HTML classes: `figrow`, `figcap`, `stepbox`, `steph`, `steps`, `sm`, `vid`. **Tests.** tests/y10-cards.test.js reads the 57 figures of the cards back from the drawn SVG; every other figure is byte for byte as on main (y10-circlefigs, y10-funcfigs and y10-statfigs).

### p. `cutsq`, `bear`, `hist` and a rectangle `area` (Year 9 y9-summary-cards)

- `{ t: "cutsq", need: "H", a, b, n, sum, dif, r, alt }`: a square of side a with a small square (side b, area n, dashed) cut from a corner, and the two pieces joined to a rectangle (sum long, dif high). `r` = the size of b compared with a, more than 0 and less than 1.
- `{ t: "bear", need: "H", brg, l, d, e, alt }`: a north line, a path O to P at `brg` degrees clockwise from north (more than 0, less than 90), the angle label `l`, the length label `d` and a dashed line from P to the north line with the label `e`.
- `{ t: "hist", need: "H", from, step, vals, x, y, alt }`: a histogram with equal groups; the bars touch and the numbers are on the edges of the bars; `x` and `y` are the axis titles.
- `area` with `c`, `d` and `r2`: a rectangle with sides a + b and c + d, for example (x + 4)(x + 3). Without `c` it is the square of section o.
- **Tests.** tests/y9-cards.test.js reads the 24 new Year 9 card figures back from the SVG; every other figure stays byte for byte as on main (y10-circlefigs, y10-funcfigs, y10-statfigs).
### q. `ftree`, `bar`, `sect` and a one-row `area` (Stage 4 s4-summary-cards)

- `{ t: "ftree", tree }`: a factor tree. A node is `[number, child, child]`; a leaf is the number and is circled.
- `{ t: "bar", n, cell, top, groups: [{ n, l }] }`: a bar of `n` equal parts, each labelled `cell`, with the total `top` above and each group of parts bracketed below with its label.
- `{ t: "sect", ang, r, arc }`: a sector with angle `ang`, radius label `r` and arc label `arc`.
- `area` with one row: a rectangle `c(a + b)`, with `r` and `h` and no `d`; `alt` is required.
- **Tests.** tests/s4-cards.test.js reads the 45 Stage 4 card figures back from the SVG.

### r. `cmp`, `nest`, `tank`, `prism` and small options (Stage 3 s3-summary-cards)

- `{t:"cmp", rows:[[name,value],[name,value]], d, tot}`: two bars to scale, the larger first. `{t:"nest", W, H, w, h, l:[4 labels]}`: a rectangle in the middle of a rectangle, to scale (`"?"` = unknown).
- `{t:"tank", h, a, b, l:[2]}`: a tank before and after, depths to scale. `{t:"prism", n}`: a regular n-sided prism, hidden edges dashed; `n:3, pyr:1` is a triangular pyramid.
- Options: `numberline` `gap` (distance between ticks), `labs` (tick text by index), `bare` (no arrows); `angpoint` `len`; `polygon` `max`; `squares` `cell`; `fraction` `bw` (fixed bar length).
- Alt text is written by the code. Bad data draws nothing.

### s. `dots`, `tally`, `balance`, `compass`, `solids` and two options (Stage 2 s2-summary-cards)

- `{t:"dots", n, each, left, shade}`: n equal groups (boxes) of `each` dots; `left` = the dots left over, in a dashed box; `shade` = the number of shaded groups. `{t:"tally", n}`: tally marks in groups of 5.
- `{t:"balance", n, l}`: a level balance, n equal pears and one mass labelled l. `{t:"compass"}`: the 4 directions, with a quarter turn clockwise. `{t:"solids", k}`: `"box"` (a face, an edge and a vertex named) or `"pair"` (a triangular prism beside a square pyramid).
- Options of `fraction`: `r` = the radius of the circles, `cell` = the size of a grid square; a figure without them is drawn as before.
- Alt text is written by the code. Bad data draws nothing.

## 3. Decisions the brief did not settle

1. **The y axis title is above the axis, written across the page.** This is for column and line graphs. Rotated
   text is hard to read on a phone, and the label test measures text boxes unrotated.
2. **The two-way table is SVG, as the brief says, not an HTML table.** The existing `freqtable` is an HTML table. To
   make up for that, the two-way table's alt text reads every cell, row by row.
3. **Picture graphs are horizontal**: one row per category, all starting at the same 0 line. A half symbol is the
   left half.
4. **Pie chart sectors are at least 18°**, so every name fits inside its sector or on a short pointer without
   overlapping. A sector graph with a smaller slice is rejected by the test.
5. **The Venn universal label defaults to "ξ"**, the symbol in the NSW syllabus. Use `u` to change it, e.g.
   "ξ (30 students)" when the total should show.
6. **Data checks live in the test, not in the app.** `tests/figures-2b.test.js` checks every figure of the 8 types,
   in every course and fixture, on its data and on its drawn SVG. The app draws what it is given.
7. **Every fixture answer is computed again by the test from the figure's data** (CLAUDE.md: every answer
   recomputed by script).
8. **A data graph's alt text gives its data, as given, and nothing computed from it**, e.g. "Bars: Mon 12, Tue 8, …".
   A screen-reader user needs the values to answer a "read the graph" question. Values the figure does not show
   ("?") are read as "? (to find)". After the owner's review of PR #25:
   - a sector graph's alt text gives each sector's value (and its % when `pct` is on), not its angle: "Car 10", not
     "Car 100°";
   - a shaded Venn region is described in words only, e.g. "Everything outside circle A is shaded.", never as "A′";
   - a tree's alt text lists every path, with "? (to find)" for an unknown label;
   - `figures-2b.test.js` fails when a question's answer is in its figure's alt text, unless it is a value given in
     the figure's data.
9. **Tree spacing.** The ends of one point are 32 units apart, or 34 in a 3-stage tree.

   Between two groups of ends from different points there is 18 units more for each stage back to where their paths
   split (owner's review of PR #25). For example, in the coin tree the H group and the T group are 18 apart, and in the
   3-stage tree the RR and RB groups are 18 apart while the R and B halves are 36 apart. Before this, the labels of
   neighbouring branches from different points stacked 3.8 units apart ("1/2" over "1/2"). The closest pair is now
   17.8 units by the canvas's estimate and 18.3 by the browser's font metrics, against a minimum of 8. The extra
   space adds height only, so the width at 320 px is unchanged.

   When any point has 3 branches:
   - the ends are 46 units apart;
   - each 2-stage branch is 80 units long, not 64;
   - the middle branch's label sits near the branch's end (about 0.78 of the way along), where the gap to the top
     branch is widest.

   A label is centred on the normal to its branch, at least 7 units clear. That is more than the canvas's ink
   estimate, which does not allow for the descent of "/". If no such spot is nearest its own branch, it falls back
   to the canvas's `sideLabel`.
10. **The figure canvas gained three small, backwards-compatible options:**
    - `circle(...)` for dots and symbols;
    - an attribute string on `poly(...)`, for the bar data the test reads;
    - an optional `fs` on a `sideLabel` label.

    Existing figures draw exactly as before: the Year 9 pixel check is unchanged.
11. **The "Deferred to Phase 2" table in docs/s4-questions-review.md is now hand-written, above the generated part.**
    `tests/sympy_s4_bank.py` no longer writes it. Running `--write` gives the same `content/s4.js` and s4 version.

## 4. As built: the fixture questions (`tests/fixtures/fx-figures-2b.js`, course `fxf`)

| # | Type | Figure | Question | Answer |
|---|---|---|---|---|
| 1 | dotplot | 0 to 5; counts 0:1, 1:3, 2:4, 3:2, 5:1 | How many students have 2 or more pets? | 7 |
| 2 | dotplot (13 ticks) | 0 to 24 in 2s; 4:1, 6:2, 8:5, 10:8, 12:6, 14:4, 16:3, 20:2, 22:1, 24:1 | How many waited more than 15 minutes? | 7 |
| 3 | column | Mon 12, Tue 8, Wed 14, Thu 6 (steps of 2) | Students over the four days? | 40 |
| 4 | column (6 bars, values shown) | Red 6, Blue 9, Green 4, White 10, Black 7, Pink 8 (steps of 1) | How many students were surveyed? | 44 |
| 5 | picture | Red 8, Blue 14, Green 6; each circle = 4 cars | How many cars are blue? | 14 |
| 6 | picture (6 rows) | Mon 45, Tue 90, Wed 60, Thu 25, Fri 80, Sat 35; each = 10 books | Tuesday minus Thursday? | 65 |
| 7 | sector | Walk 9, Bus 12, Car 10, Bike 5 | Angle of the Car sector? | 100 (°) |
| 8 | sector (6, with %) | Rock 30, Pop 25, Jazz 15, Rap 12, Folk 10, Other 8 | Of 400 people, how many chose Pop? | 100 |
| 9 | line (distance–time) | (0,0), (2,150), (3,150), (5,300) | Average speed for the trip (km/h)? | 60 |
| 10 | line (2 series, 12 x steps) | Ali ends at 100 km, Ben at 90 km | Total distance walked together? | 190 |
| 11 | tree (2 stages) | coin, 1/2 on every branch, one "?" | P(two heads)? | 1/4 |
| 12 | tree (3 stages, 8 ends) | R 3/5, B 2/5 at each stage | P(exactly one R)? | 36/125 |
| 13 | tree (3 branches) | R 1/2, G 1/3, B ? then R 1/2, G 1/3, B 1/6 | P(same colour twice)? | 7/18 |
| 14 | twoway (2 × 2) | Boys 12, 8, 20; Girls 9, ?, 25; Total 21, ?, 45 | Girls who answered No? | 16 |
| 15 | twoway (3 × 3) | Year 8 row 25, ?, 20, 80 | Fraction of Year 8 by bus (simplest)? | 7/16 |
| 16 | venn (2 sets) | Soccer only 8, both 4, Tennis only 5, outside 3; total 20 | Exactly one sport? | 13 |
| 17 | venn (3 sets) | 5, 4, 7, 2, 3, 1, 2, outside ?; total 30 | In none of the groups? | 6 |
| 18 | venn (shaded A∪B) | 0.3, 0.2, 0.1, outside ?; total 1 | P(A ∪ B)? | 0.6 |
| 19 | venn (shaded A′, no values) | A′ shaded | Which set is shaded? (multiple choice) | E (A′) |

## 5. Tests

- `tests/figures-2b.test.js` (node) checks every figure of the 8 types in Year 9, Stage 4, the bank and the fixture
  course:
  - the data rules and the drawn SVG;
  - the answer never printed;
  - the answer never in the alt text, unless it is a value given in the data;
  - any two branch labels in a tree at least 8 units apart;
  - each fixture answer, worked out again.

  It also runs 14 deliberate faults, and each one must be caught. Three of them come from the review of PR #25:
  - the old tree spacing;
  - sector angles back in the alt text;
  - Venn shading in set notation in the alt text.
- `tests/figures_2b_ui.py` checks the fixture course on 320 px, iPhone, iPad and laptop, light and dark. Screenshots
  go to `tests/output/figures-2b/` and are not committed.
- `tests/figure_labels_ui.py` measures every fixture figure with the label rules: overlaps, and lines, bars, dots and
  symbols. It also checks that every tree branch label is nearest its own branch.
  - PR #28 review: every Stage 4 figure and every figure of both fixture courses, with the browser's own font metrics:
    every text element inside the viewBox, tree end labels at least 4 units from the right edge, column category
    names at least 8 units apart, and the clearance of parallel-line angle labels from the transversal (reported).
  - It runs twice: in the page's own font, and with every figure label in `"DejaVu Sans", "Liberation Sans", Arial,
    sans-serif` (the run checks that the font loaded and made the labels wider). Both runs must pass.
  - Deliberate faults: the column names of `s4-1xaaxtl` at the old spacing (caught in the wide-font run; in Segoe UI
    they were 8.4 units apart), and the three-coin tree `s4-1uo8xtq` with the old viewBox (caught in both).
