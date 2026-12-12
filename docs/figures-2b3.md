# Phase 2b-3: grid maps, squares and side-by-side columns (engine only)

Branch `feature/figures-2b3`. Two new figure types and one addition to the column graph for `renderFig` in
`index.html`, for Stages 2 and 3. This follows Phase 2b-1 (`docs/figures-2b.md`) and Phase 2b-2
(`docs/figures-2b2.md`) and keeps all their shared rules. **This PR changes no question.** The Year 9 ID snapshot, the
s4 version, `content/s4.js`, the Year 9 pixel check and the marking diff are unchanged. The figures are shown only in
the test-only fixture course `tests/fixtures/fx-figures-2b3.js` (`fxh`). That course is added to `COURSES` by the
tests, never by `index.html`.

## 1. Rules shared by every type

These are the 2b-1 rules (docs/figures-2b.md, section 1) and the 2b-2 rules (docs/figures-2b2.md, section 1), not
repeated here: inline SVG with `role="img"`, an `aria-label` and a `<title>`; labels 16 units and tick numbers 15;
wide-font layout (`FIG_WIDE`: labels laid out for 1.3 times their estimated width, 1.2 for digits alone); labels at
least 8 units apart; everything inside the viewBox; at most 312 units wide; works at 320 px in light and dark; drawn to
scale; the answer never in the figure or its alt text, except given data the question asks the student to read;
REQUIRED or HELPFUL through `need`. What this phase adds:

- **Cells on a 320 px screen.** A grid map cell is at least 30 px on the screen, and a squares cell at least 18 px.
  `tests/figures_2b3_ui.py` measures them in the Practice cards.
- **Bad input draws nothing.** Each type checks its data (`f2gmOk`, `f2sqOk`, and the column check in `f2ok`). A
  figure that breaks a rule is not drawn, and `tests/figures-2b3.test.js` names the rule.
- **Existing column graphs are unchanged.** A column graph without `vals2` is drawn byte for byte as main draws it.

## 2. The types

### a. `gridmap`: grid map with cell references

```js
fig: { t: "gridmap", need: "R", cols: 6, rows: 5, marks: [{ at: "B3", l: "School" }, { at: "E1", l: "Park" }],
       route: ["A1", "D1", "D3"], compass: true }
```

- **Convention.** A grid map names cells, not points. Columns are lettered A, B, C… from left to right along the
  bottom. Rows are numbered 1, 2, 3… from the bottom up along the left side. A cell is its letter then its number:
  "B3" is column B, row 3. The alt text states this every time.
- **Fields.**
  - `cols` and `rows`: whole numbers from 2 to 8.
  - `marks` (optional): `{ at: cell, l: label }`, each on a cell of the grid, each with a label.
  - `route` (optional): 2 or more cells. Every step is horizontal or vertical. A diagonal step, or a step that stays
    in one cell, is rejected.
  - `compass` (optional): a compass rose. `compassAll: true` adds E, S and W to the N; `compassAll` without `compass`
    is rejected.
- **Drawing.**
  - Square cells of 30 to 40 units (236 ÷ `cols`, kept in that range). A solid border, light grid lines (cut around
    labels, as in 2b-1), the column letters centred under their columns and the row numbers centred beside their
    rows, both in the tick-number style.
  - Each mark's own cell is lightly shaded (`fgmc`, 25% accent over the card; contrast 1.37 in light and 1.35 in dark
    against the card, at least 1.3), so the cell a mark belongs to is clear even when its label sits in another cell on
    a pointer (PR #30 review). The shading is drawn first, under the grid lines, the route and every label; no other
    cell is shaded.
  - A mark is a dot at the exact cell centre. Its label goes in the cell beside the dot when it fits. Otherwise it goes
    beside the cell on a short pointer from the dot: inside the grid first, then outside it. The label is anchored
    6 units past the pointer's end, on the side away from the dot, so the gap is the same in any font. A label stays at least
    8 units from every other text (other labels, letters, numbers, the compass) and from the route line, and clear of
    every dot, the border and every other pointer.
  - The route is a thick accent line through the cell centres, with a ring on its first cell and an arrowhead on its
    last, pointing along the last step.
  - The compass sits outside the grid, above its top right corner: an arrow marked N, or a cross marked N, E, S and
    W. It is drawn before the labels, so they keep 8 units from it.
- **Accuracy.** Every mark's cell, and no other, is shaded exactly, under the grid lines and the route. Every mark and
  route vertex is at its cell centre to 0.5 units, and every route step is horizontal or
  vertical. Every grid line is on its cell edge. The letters and numbers are centred on their cells, and the numbers
  run from the bottom up. The compass is outside the grid, above it on the right, and at least 8 units from every
  label.
- **Alt text.** The grid size, the convention, each mark with its cell ("School is in B3"), the route as a cell list
  with its start and end, and the compass. When a question asks for a cell, that cell is never named in the alt text,
  unless the question gives it (the test checks this). So the fixture asks "which square is 2 to the right of B3?" on
  a map whose only mark is in B3, and never "which square is the park in?".

### b. `squares`: shapes on a unit-square grid

```js
fig: { t: "squares", need: "R", w: 8, h: 6,
       shapes: [{ rows: ["........", ".####...", ".####...", ".###a...", "........", "........"] }],
       line: { x: 4 }, unit: "cm²" }
```

- **Fields.**
  - `w` and `h`: whole numbers from 2 to 12.
  - `shapes`: 1 to 3 shapes. Each has `rows`, `h` strings from top to bottom, each `w` characters long, one per cell:
    - `.` empty, `#` full;
    - `a`, `b`, `c` or `d` for a half cell split on a diagonal. The letter names the shaded corner triangle:
      **a = bottom-left, b = bottom-right, c = top-right, d = top-left.**
  - A shape may have a label `l`, drawn outside it. No cell belongs to two shapes, and no shape is empty.
  - `line` (optional): one dashed line on an inside grid line (`x: k` from the left, 1 to `w` − 1; `y: k` from the
    top, 1 to `h` − 1), or on the main diagonal of a square grid (`d: "/"` bottom left to top right, `d: "\\"` top left
    to bottom right).
  - `unit` (optional): a key under the grid, "Each square is 1 cm²".
- **Drawing.**
  - Cells of 18 to 30 units. Thin grid lines on every cell edge, including the border.
  - Each shaded cell is drawn as its own square or triangle with an outline, so the cells can be counted.
  - Tints (PR #30 review): `fsq1`, `fsq2`, `fsq3`, 40%, 60% and 82% accent over the card. Every tint has contrast at
    least 1.5 against the card in light and dark (measured: 1.69, 2.27, 3.20 in light; 1.66, 2.25, 3.04 in dark), and
    the three are at least 1.1 apart (1.35 or more). One shape uses the strongest tint (`fsq3`); two shapes use `fsq1`
    and `fsq3`; three use all three. The first draft reused the cube tints, whose lightest (14%) was only 1.19 (light)
    and 1.17 (dark) against the card, so shaded and empty cells looked almost the same in dark mode.
  - A shape's label goes above the shape, or below, left or right of it. It is at least 4 units from every shape
    outline (measured with the browser's font, in both font runs; the estimated wide-font box keeps 5), clear of the
    line, and at least 8 units from every other text.
  - The line is dashed and runs 10 units past the grid at each end, exactly on its grid line or diagonal.
- **Accuracy.** The test works out each shape's area from its data (full 1, half 0.5). It checks that every shaded cell
  is drawn exactly (the square, or the half with the named corner) and that the drawn area equals the data's. The line
  is exactly on its grid line or diagonal. No area or count is printed: the only number in the figure is the key's "1".
- **Alt text.** The grid size, "half squares" only when the figure has some, the line's position, each shape's shading
  (light, medium or dark, only when there is more than one shape), and each shape by its cell rows, in words and without its area:
  "second row: one empty, four full; fourth row: one empty, three full, one half square (bottom-left half shaded)".
  Counts are words, not digits, so a row's description never reads as an answer.

### c. Side-by-side column graph (Stage 3): `column` with `vals2` and `names`

```js
fig: { t: "column", need: "R", cats: ["Soccer", "Netball", "Swimming", "Dance"], vals: [6, 8, 4, 2],
       vals2: [7, 6, 9, 8], names: ["Boys", "Girls"], step: 1, y: "Children", x: "Sport" }
```

- **Fields.** `vals2` (the same length as `vals`, multiples of `step`) and `names` (two names) are optional and go
  together. One without the other, or `vals2` of another length, is rejected.
- **Drawing.**
  - Two touching bars for each category: the first series in the usual bar tint (`fbar`, 35% accent), the second
    darker (`fbar2`, 85% accent over the card). The browser test measures their contrast in light and dark (at least
    1.5 between them).
  - A key above the plot: a swatch and the name for each series.
  - Slots start at 72 units (56 for one series), and the category-name rules of 2b-1 still apply to each pair's slot:
    at least 8 units apart in the wide font, with wider slots or a second row.
  - `show` (numbers on the bars) is not used with two series.
- **Accuracy.** Every bar top of both series is on its grid line, the two bars of a category touch, and each series
  keeps its own tint.
- **Alt text.** "Column graph of Children by Sport, with two bars side by side for each category: Boys (lighter,
  left) and Girls (darker, right)… Bars: Soccer: Boys 6, Girls 7; …".
- **Every existing column graph is unchanged.** `tests/figures-2b3.test.js` draws every column graph in Year 9, the
  bank, Stage 4 and the fixture courses `fxf` and `fxg` with this page and with main's `index.html`, and compares the
  SVG strings. There are 4: 3 in Stage 4 and 1 in `fxf`. Year 9, the bank and `fxg` have none.

## 3. Decisions the brief did not settle

1. **Cell size.** Grid map cells are 30 to 40 units and squares cells 18 to 30 units, by the number of columns.
   Because the SVG is never scaled up and the figures stay under the card's width at 320 px, a grid map cell is
   36.6 px and a squares cell at least 23.4 px on a 320 px screen (measured).
2. **Mark labels go on a pointer when they do not fit in the cell.** A 30 to 40-unit cell holds a one-letter label
   beside its dot, not "School". Such a label sits in another cell, so (PR #30 review) the mark's own cell is shaded:
   a child asked "what is in E5?" sees that Farm's cell is F5, not the cells its label covers.
3. **The compass sits above the grid, not beside it.** At 8 columns a compass to the right would push the figure
   past the card's width at 320 px.
4. **The route is an accent line with a ring at the start**, so it never looks like a grid line. The arrowhead's tip
   is 8 units past the last cell centre, so it covers the line's round end; the vertex itself is at the centre.
5. **Column letters and row numbers use the tick-number style** (`ftk`). They are the grid's scale, like tick
   numbers, so a route length that equals a row number does not count as "printed".
6. **Given data the student reads is allowed.** "Which place is in square D2?" reads "Library" from the figure and
   the alt text ("Library is in D2"), as a dot plot's count is read. The test allows a mark's label as the answer only
   when the question names the mark's cell.
7. **Multiple choice with drawn pictures uses labelled shapes.** A question has one figure, and multiple-choice
   options are text. So the flip question draws shape P, the dashed line, and two labelled candidates Q and R (the
   brief's 3-shape limit). The five options are "Shape Q", "Shape R", "Both Q and R", "Neither Q nor R" and "Shape P".
   The test allows a shape's label in an option. It works out the flip by reflecting P's cells over the line and
   comparing them with Q and R.
8. **Half cells are worked out as quarter triangles** in the test. Each cell is cut by both diagonals into four
   quarters; a full cell is four and a half cell is the two on its shaded corner's sides. Areas, flips and lines of
   symmetry are then exact comparisons of quarter sets. A line of symmetry can only be at 0°, 45°, 90° or 135°, through
   the middle of the shape.
9. **Alt-text counts in words.** A squares description uses "four full", not "4 full". It describes the cells, as the
   brief asks, without putting a digit that could be the answer (a count of lines of symmetry, an area) into the alt
   text.
10. **The second bar series is darker, not another hue.** The same accent at 85% over the card stays clearly
    different from the 35% tint in light and dark (contrast 2.1 in light), and does not depend on telling colours
    apart.
11. **The flip is drawn across a vertical line only in the fixture.** The engine also takes `y: k` and the two
    diagonals, and the bad-input tests reject a diagonal on a grid that is not square.

12. **Shading by count of shapes** (PR #30 review): the strongest tint for a single shape, so a counting question's
    shaded cells always stand out; the lightest and strongest for two shapes, so the pair differ as much as possible.

## 4. As built: the fixture questions (`tests/fixtures/fx-figures-2b3.js`, course `fxh`)

| # | ID | Type | Figure | Question | Answer |
|---|---|---|---|---|---|
| 1 | `fxh-15y2loh` | gridmap (HELPFUL) | 6 × 5, Shop in B3 | Which square is 2 to the right of B3? | D3 |
| 2 | `fxh-11vk4qr` | gridmap | 6 × 5, School B3, Park E1, route A1 → D1 → D4 → F4, compass N E S W | How many squares does the route move? | 8 |
| 3 | `fxh-0ndtsdd` | gridmap (HELPFUL) | 4 × 3, You in B2, compass N | Face north, quarter turn right, then a half turn: which way? (MC) | D (West) |
| 4 | `fxh-0mve94p` | gridmap | 6 × 5, Pool A4, Library D2, Farm F5, Café B1, compass N | Which place is in square D2? | Library |
| 5 | `fxh-09lh77o` | squares | 7 × 5, a 4 × 3 rectangle, key cm² | Area? | 12 |
| 6 | `fxh-04fli4b` | squares | 6 × 5, 7 full and 1 half (a), key cm² | Area? | 7.5 |
| 7 | `fxh-1s0zzha` | squares | 5 × 5, an H shape | Lines of symmetry? (MC 0 to 4) | C (2) |
| 8 | `fxh-1los95z` | squares | 8 × 8, P, Q (its flip), R (P slid), dashed line x = 4 | Which shape is the flip of P? (MC) | A (Shape Q) |
| 9 | `fxh-1rvof5f` | squares | 5 × 4, a T of 4 squares | Perimeter? | 10 |
| 10 | `fxh-02q6kq5` | squares | 5 × 4, a top view of 5 squares | Cubes, each stack 2 high? | 10 |
| 11 | `fxh-1jlo0np` | squares | 10 × 5, A (6 full, 1 half d) and B (5 full), key cm² | Area of A − area of B? | 1.5 |
| 12 | `fxh-1r1ykin` | column (pairs) | Boys 6, 8, 4, 2; Girls 7, 6, 9, 8 | Netball altogether? | 14 |
| 13 | `fxh-0zptge0` | column (pairs) | the same graph | How many more girls than boys chose swimming? | 5 |
| 14 | `fxh-1k9xfdj` | column (pairs) | Year 3 10, 15, 5; Year 4 20, 5, 10 (step 5) | Year 4 altogether? | 35 |

Questions 1 to 4 use `kind: "word"` (with `accept`) or multiple choice; the rest are typed numbers. Questions 1 and 3
are HELPFUL (the words give everything); the other 12 are REQUIRED.

## 5. Tests

- `tests/figures-2b3.test.js` (node) checks every figure of the new types in Year 9, Stage 4, the bank and the fixture
  course (this PR adds none outside the fixture):
  - the data rules, and the drawn SVG for every rule in section 2;
  - bad input draws nothing (19 cases, from a 9-column map to `vals2` without `names`), and the data rules name it;
  - the answer never printed and never in the alt text, with the cell rule and the two exceptions of decisions 6 and 7;
  - each fixture answer, worked out again from the figure's data and the numbers the question gives;
  - every existing column graph byte for byte as main draws it (4 compared, 0 changed);
  - PR #30 review: each mark's cell shaded exactly, no other cell, under the grid lines and the route; every
    single-shape figure in `fsq3`; every shape label at least 4 units from every shape outline;
  - 29 deliberate faults, each caught. Added in the review: a single shape in the lightest tint, a shape label 2 units
    above its shape, "half squares" in the alt text of a figure with none, a mark's cell not shaded, a cell shaded with
    no mark, and the shaded cells drawn over the grid lines and the route. The first 23: a mark off its cell centre, a route vertex off its centre, a diagonal route
    step, column letters off their columns, rows numbered from the top, the compass on the grid, the compass on the
    left, a label on the route, the asked cell in the alt text, a half square with the wrong corner, a half square
    drawn full, a shaded cell not drawn, the mirror line off its grid line, two shapes in one tint, a shape's count in
    the alt text, two shapes on one cell, a shape label on a shaded cell, a second-series value off the step, a bar
    top off its grid line, two bars not touching, both series in one tint, the key inside the plot, and an existing
    column graph drawn with slots of 58 instead of 56 (caught by the byte-for-byte check).
- `tests/figures_2b3_ui.py` checks the fixture course on 320 px, iPhone, iPad and laptop, light and dark: every figure
  shown with an alt text inside its card; grid map cells at least 30 px and squares cells at least 18 px; no figure text
  smaller than the smallest Year 9 figure text at 320 px; the two bar tints, and the three shape tints, clearly
  different from each other and from the card (contrast ratios: bars at least 1.5 apart; every shape tint at least 1.5
  against the card and the three at least 1.1 apart; the shaded mark cells at least 1.3 against the card); the route and arrowhead in the accent colour;
  "Show diagrams" off hides only the HELPFUL figures; no sideways scroll, no page or console errors. Screenshots go to
  `tests/output/figures-2b3/` and are not committed.
- `tests/figure_labels_ui.py` measures every `fxh` figure with the label rules, in the page's font and in DejaVu Sans:
  no label on another label, a line, a dot or a bar; every text inside the viewBox; column category names at least
  8 units apart; grid map mark labels at least 8 units from each other, from every other text and from the route, and
  each in its own cell or on a pointer from its own dot; every shape label at least 4 units from every shape outline
  (closest 7.0, "Q" in `fxh-1los95z`, in both fonts).
