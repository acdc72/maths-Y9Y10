# Phase 2b-2: geometry and number figures (engine only)

Branch `feature/figures-2b2`. Ten new figure types for `renderFig` in `index.html`, for Phase 2c and later phases.
This follows Phase 2b-1 (`docs/figures-2b.md`) and keeps all its shared rules. **This PR changes no question.** The
Year 9 ID snapshot, the s4 version, `content/s4.js`, the Year 9 pixel check and the marking diff are unchanged. The
figures are shown only in the test-only fixture course `tests/fixtures/fx-figures-2b2.js` (`fxg`). That course is
added to `COURSES` by the tests, never by `index.html`.

## 1. Rules shared by every type

These are the 2b-1 rules (docs/figures-2b.md, section 1), plus what geometry figures add:

- **Drawing.** Inline SVG on the figure canvas, with `role="img"`, an `aria-label` and a `<title>`. Strokes and text use
  the existing classes, so light and dark follow the theme. Every mark is inside the viewBox, and every figure is at
  most 300 units wide.
- **Text.** Labels are 16 units and tick numbers 15, as in 2b-1. Nothing on a 320 px screen is smaller than the
  smallest Year 9 figure text there.
- **Wide fonts** (PR #28 review): every type is drawn for labels 1.3 times their estimated width, as in 2b-1
  (docs/figures-2b.md section 1); tests/figure_labels_ui.py checks every figure again in DejaVu Sans.
- **Label rules** (docs/diagram-audit.md 5.9, 5.11 and 5.12, and 2b-1):
  - no label on another label, a line, an arc, a tick mark, an arrow, a dot, a clock mark or a cube edge;
  - labels at least 8 units apart where they could stack, such as tree branch labels in 2b-1;
  - a side label is nearer its own side than any other line;
  - an angle label and a vertex name are nearer their own vertex than any other vertex;
  - a label with no room in place goes on a short pointer.
- **Angles in the data** are in degrees, anticlockwise from 3 o'clock (the maths convention). The SVG's y runs down;
  the engine turns the angle round.
- **The answer is never in the figure or its alt text.** The exception is a value given in the figure's data that the
  question asks the student to read, such as a shaded count or a stack height. In addition:
  - an unknown angle is drawn with its own letter (or "?") at its own place, never with its value;
  - a clock's alt text never writes the time as a time ("8:35", "half past", "o'clock");
  - a number line's alt text says where each mark is against the ticks, as a sighted student sees it ("on the tick
    for 4", "the 8th tick from the left", "halfway between …"), never a value the line does not show.
- **REQUIRED or HELPFUL.** A reading figure is REQUIRED: number line, clock, fraction model, cube stack, net, or a
  rectilinear shape with a "?". So is any angle figure whose positions the words do not give. A figure whose numbers
  and shape are all in the words is HELPFUL (`need: "H"`), and the question stays readable without it. As CLAUDE.md
  says, every number a geometry figure shows is also in the question text.
- **Accuracy.** Each type's rule below is checked on the drawn SVG (its coordinates) by `tests/figures-2b2.test.js`,
  and on the data where the data alone can be wrong.

## 2. The types

### a. `numberline`: number line

```js
fig: { t: "numberline", need: "R", from: 0, to: 2, step: "1/4", every: 4, fmt: "mixed", den: 4,
       pts: [{ v: "1/4", l: "S" }], arrows: [{ v: "7/4", l: "P" }],
       jumps: [{ from: "1/4", to: 1, l: "+3/4" }, { from: 1, to: "3/2", l: "+1/2" }], ask: [], hide: [] }
```

- **Fields.**
  - `from`, `to` and `step` are numbers or fractions as text ("1/4", "−3/2"). The line has 3 to 21 ticks.
  - `every: k` numbers every k-th tick (default every tick).
  - `fmt: "frac"` or `"mixed"` with `den` writes tick numbers as fractions ("3/4") or mixed numbers ("1 1/2").
    Otherwise they are written as decimals.
  - `ask` puts "?" under a tick in place of its number; `hide` leaves a tick unnumbered.
  - `pts` are dots on the line, each with a label above it (`open: true` for an open dot).
  - `arrows` point down at a value from above any jumps, with the label at the top.
  - `jumps` are arcs above the line from one value to another, with an arrowhead at the end and the label over the
    top. A label such as "+3/4" must equal `to − from` (data rule).
- **Drawing.**
  - The axis has arrowheads at both ends. The ticks are 18 to 48 units apart.
  - Tick numbers sit under their ticks, at least 4 units apart.
  - A point label sits straight above its point, moved up until it is clear.
- **Accuracy.** The ticks are evenly spaced. Every point, arrow end and jump end is exactly at its value's position:
  a straight line from the first tick to the last, checked to 0.11 units.

### b. `clock`: analogue clock

```js
fig: { t: "clock", need: "R", h: 8, m: 35 }
```

- **Fields.** `h` is the hour, 1 to 12; `m` is the minutes, 0 to 59.
- **Drawing.**
  - The face has radius 90. There is a mark for every minute: long ones at the numbers, short ones between.
  - The numbers 1 to 12 sit at radius 66.
  - The hour hand is 38 long and 5 thick; the minute hand is 54 long and 3 thick. There is a dot at the centre.
- **Accuracy.** The hour hand is at 30 × hour + 0.5 × minutes degrees, and the minute hand at 6 × minutes (clockwise
  from 12), each within 0.5°.
- **Alt text.** It names the number each hand points at, or the two numbers it is between. For the minute hand it
  adds how many minute marks past the number ("between 10 and 11, 2 minute marks past 10"). It never writes the time.

### c. `fraction`: fraction models

```js
fig: { t: "fraction", need: "R", model: "grid", rows: 10, cols: 10, shade: 37 }
fig: { t: "fraction", need: "R", models: [{ model: "circle", parts: 6, shade: 4, l: "A" },
                                          { model: "bar", parts: 12, shade: 9, l: "B" }] }
```

- **Fields.**
  - Each model is one of:
    - `model: "bar"` with `parts` (2 to 24);
    - `"circle"` with `parts` (2 to 12 equal sectors, from 12 o'clock, clockwise);
    - `"grid"` with `rows` and `cols` (up to 10 by 10, the area model; 10 × 10 for hundredths).
  - `shade: k` shades the first k parts. `which: [i, …]` shades chosen parts (counted from 0, row by row for a grid).
  - `l` is a name written on the model's left.
  - `models` stacks two or more models with a gap between them.
- **Drawing.** Every part is outlined. A shaded part is filled with the accent colour at 40%.
- **Accuracy.** All parts of a model are equal in size, to 0.5% (areas, or sector angles). The shaded count drawn is
  the count in the data.

### d. `circle`: circle and its parts

```js
fig: { t: "circle", need: "R", centre: "O", radius: { at: 150, l: "5 cm" },
       chord: { from: 216.8699, to: 323.1301, l: "8 cm" }, pts: { A: 216.8699, B: 323.1301 },
       sector: { from: 20, to: 92, l: "72°", shade: true }, arc: { from: 20, to: 92, l: "?" } }
```

- **Fields.**
  - `centre` names the centre and draws a dot there.
  - `radius: { at, l }` is a radius to the angle `at`.
  - `diameter: { at, l }` is a diameter through `at` and `at` + 180.
  - `chord: { from, to, l }` is a chord between two angles.
  - `arc: { from, to, l }` is drawn thick in the accent colour, anticlockwise from `from` to `to`.
  - `sector: { from, to, l, shade }` is two radii with an angle arc at the centre, labelled `l`, and shaded when
    `shade` is true.
  - `pts: { A: angle }` are named points on the circle.
  - Radius, diameter, chord, arc and sector may each be a list.
- **Drawing.**
  - The circle has radius 80.
  - A radius label is beside its radius, and a chord label beside its chord, on the centre's side.
  - An arc label is outside the circle at the arc's middle, and a point name outside its point.
- **Accuracy (to scale).** With a numbered radius r:
  - a numbered chord is 2r sin(θ/2) for its angle θ;
  - a numbered diameter is 2r;
  - a numbered arc length is rθ;
  - each to 0.5%.

  Each numbered sector angle is drawn within 0.5°.

### e. `polygon`: any polygon

```js
fig: { t: "polygon", need: "H", pts: [[0, 0], [3, 4], [0, 12.4853], [-3, 4]], ticks: [1, 2, 2, 1],
       sides: ["5 cm", "9 cm"] }                                   // a kite
fig: { t: "polygon", need: "H", regular: 6, names: ["A", "B", "C", "D", "E", "F"], ticks: [1, 1, 1, 1, 1, 1],
       par: [1, 0, 0, 1, 0, 0], sides: ["4 cm"], angles: [null, null, "120°"], ext: { at: 0, l: "x" } }
```

- **Fields.** Each list has one entry per side or vertex. Side i runs from vertex i to vertex i + 1.
  - `pts` are the vertices in data units (y up), drawn to scale. `regular: n` makes a regular n-gon (3 to 8) with
    a horizontal bottom side.
  - `names` are vertex names.
  - `sides` are side labels.
  - `ticks` are equal-side tick counts; sides with the same count must be equal.
  - `par` are parallel-arrow counts; sides with the same count must be parallel.
  - `angles` are interior angle labels, drawn with an arc.
  - `right` lists the vertices with a right-angle mark.
  - `ext: { at, l }` carries the side into vertex `at` on past it, and marks the exterior angle between that
    extension and the next side.
  - `diags: [[i, j, label], …]` are diagonals from vertex i to vertex j, each with an optional label (Phase 2c, for
    the s4 kite-area questions).
- **Drawing.**
  - The polygon is fitted into 220 × 165 units.
  - Ticks and arrows sit at the side's middle; with both on one side, the ticks go at 0.36 and the arrows at 0.64.
  - Every arrow of one parallel group (the same `par` count) points the same way: the way of the group's first side,
    from vertex i to vertex i + 1. In parallelogram ABCD, AB and DC both point left to right, and BC and AD both point
    up. Arrows that followed the side order would point opposite ways on DC and could read as "not parallel"
    (owner's review of PR #27). A reversed side keeps its arrows at the same place along it.
  - Side labels go outside their sides as in 2b-1. Two labels on sides that face each other across a gap are placed
    as described in section h.
  - An angle arc is 22 units (27 under 60°, 34 under 38°), with its label on the bisector, nearer its own vertex
    than any other.
  - A vertex name sits outside, on the bisector.
  - The extension is solid, 58 units long.
  - A diagonal is a solid line between its two vertices. Its label goes on a dimension line outside the shape, as
    the Year 9 quadrilaterals and the s4 rhombus do: parallel to the diagonal and as long, on the side where the
    shape reaches less far, 18 units beyond it, with a bar at each end; the label is beside it, away from the shape.
- **Accuracy.**
  - The drawing is similar to the data: every side to scale (0.5%) and every angle within 0.5°.
  - Every numbered side label ÷ its drawn length is the same for all of them (to scale), to 0.5%.
  - Every numbered angle label is within 0.5° of the drawn arc. With every angle given, they add to (n − 2) × 180.
  - Equal-side ticks only on equal sides (0.5%), and parallel arrows only on parallel sides (0.5°). The arrow heads of
    one group all point the same way, within 1°.
  - A right-angle mark only on a 90° angle. A numbered exterior angle is 180° minus the interior angle.

### f. `parallel`: parallel lines and a transversal

```js
fig: { t: "parallel", need: "R", names: { P: "P", Q: "Q" },
       angles: { "P.tl": "60°", "P.tr": "a", "Q.bl": "b", "Q.br": "c" } }
```

- **Fields.**
  - `angles` labels any of the 8 positions. `P` is the crossing on the top line and `Q` the one on the bottom line.
    `tl`, `tr`, `bl` and `br` are above-left, above-right, below-left and below-right of the crossing.
  - `theta` is the angle the transversal makes with the lines, going up to the right. It defaults to the value that
    the first numbered label gives (tr = bl = θ, tl = br = 180 − θ), else 60.
  - `names` names the two crossings.
- **Drawing.**
  - Two horizontal lines, 260 long and 96 apart, each with one arrow mark near its right end. With a long label the
    lines are further apart: 48 units more than the widest label at 1.3 times its estimated width (PR #28 review: the
    co-interior labels "(x + 20)°" and "(2x + 10)°" of `s4-0fhl9rn`, both between the lines, are 137 apart).
  - The transversal runs 52 units past each crossing.
  - Each labelled angle has an arc and its label, nearer its own crossing than the other. The label is placed for a
    wide font (1.3 times its estimated width, docs/figures-2b.md section 1), so the transversal never runs through a
    wide label such as "(3x + 20)°" (PR #28 review).
- **Accuracy.** The two lines are parallel (0.5°). Each numbered label is within 0.5° of its drawn angle. An unknown
  is drawn with its letter only, at its own position.

### g. `angpoint`: angles at a point, vertically opposite angles

```js
fig: { t: "angpoint", need: "R", rays: [30, 100, 210, 280], lines: [[0, 2], [1, 3]],
       labels: ["70°", "a", "b", "c"] }
```

- **Fields.**
  - `rays` are directions in degrees, in order from 0 to 359.
  - `labels[i]` is the angle from ray i to ray i + 1 (the last one goes round to ray 0).
  - `right` lists the angles to mark as right angles.
  - `lines` pairs the rays that make one straight line (vertically opposite angles, or angles on a straight line).
  - `names` and `centre` name the rays' ends and the point.
- **Drawing.**
  - The rays are 96 long, with a dot at the point.
  - Neighbouring arcs alternate between 22 and 28 units, so each reads as its own angle and not as one full circle.
- **Accuracy.**
  - Every ray is drawn at its direction (0.5°), and every numbered label is within 0.5° of its angle.
  - With every angle given (a full turn), they add to 360.
  - Paired rays are drawn as one straight line (0.5°). With two lines, vertically opposite angles are drawn equal
    (0.5°).

### h. `rectilinear`: L-shapes and other right-angled shapes

```js
fig: { t: "rectilinear", need: "R", pts: [[0, 0], [9, 0], [9, 4], [4, 4], [4, 8], [0, 8]],
       sides: ["9 m", "4 m", null, "4 m", "4 m", "8 m"], split: [[4, 0], [4, 4]],
       regions: [{ x: 2, y: 4, l: "A" }, { x: 6.5, y: 2, l: "B" }] }
```

- **Fields.**
  - `pts` are the corners in data units, going round. Every side is horizontal or vertical.
  - `sides` are side labels; "?" marks the one to find.
  - `split` is an optional dashed line.
  - `regions` are names placed inside the shape.
- **Drawing.**
  - The shape is fitted into 196 × 160 units, to scale.
  - Each side label sits outside its own side (on the outward normal), or on a pointer.
  - **Labels facing each other across a gap** (owner's review of PR #27). Two sides face each other when they are
    parallel, run opposite ways, each one's outside points towards the other, and they overlap along their length,
    as the two inner sides of a U's notch do. Their labels used to sit side by side on one line, and "?" and "4 cm"
    read as one label, "? 4 cm". Now these labels go in last, at different heights. Each label stays nearer its own
    side than any other side, and at least 8 units from every other label (12 when there is room). The two labels are
    at least 8 units apart along the sides. The pair nearest the middles of the sides wins. In fixture 23, "4 cm" sits
    near the top of its side and "?" at the middle of its side. If no pair fits, one label goes outside on a short
    pointer. The same rule applies to polygons.
  - There are no right-angle marks, because every corner is one. The alt text says so.
- **Accuracy.**
  - Every corner is 90° (in the data and drawn, 0.5°), and the shape is drawn to scale.
  - Every numbered label ÷ its side's length is the same, so the sides on opposite edges add up.
  - A "?" side is the only side in its direction (horizontal or vertical) without a number, so it can be worked out
    from the others.
  - Side labels, in polygons too: any two at least 8 units apart, each nearer its own side than any other side, and
    two labels facing each other across a gap at least 8 units apart along the sides (never side by side on one line).

### i. `cubes`: unit cubes in isometric view

```js
fig: { t: "cubes", need: "R", h: [[2, 2, 1], [2, 1, 0], [1, 0, 0]] }
```

- **Fields.** `h` is the height map: rows from the back to the front, each row from left to right, with heights 0 to
  4, on a base of up to 4 rows by 4 columns.
- **Drawing.**
  - Seen from the front right, above.
  - Each cube's top, front and right faces are drawn (light, mid and darker accent tints), unless another cube
    touches that face.
  - Cubes are drawn back to front, so a nearer cube covers the faces behind it.
- **Accuracy.**
  - Every cube stands on the table or on another cube: a height map cannot float a cube.
  - Every drawn face is in its cube's exact place. A face lifted off its stack fails as "floating".
  - Every face that no other cube touches is drawn.
  - The test counts the cubes from the height map. The fixture's busiest stack hides cubes (10 in the 4 × 4 stack,
    3 in the 3 × 3 one); the count includes them, and the question says that every cube rests on the table or on
    another cube.

### j. `net`: nets of a cube, rectangular prism, triangular prism and square pyramid

```js
fig: { t: "net", need: "R", solid: "cube", cols: [1, 1, 1, 1], rows: [1, 1, 1],
       cells: [[0, 1, "1"], [1, 0, "2"], [1, 1, "3"], [1, 2, "5"], [1, 3, "?"], [2, 1, "6"]] }
fig: { t: "net", need: "R", solid: "cuboid", cols: [2, 4, 2, 4], rows: [2, 3, 2],
       cells: [[1, 0], [1, 1], [1, 2], [1, 3], [0, 1], [2, 1]], lens: [{ face: 4, edge: 0, l: "4 cm" }] }
fig: { t: "net", need: "R", solid: "triprism", tri: [3, 4, 5], len: 6, at: [1, 2] }
fig: { t: "net", need: "R", solid: "pyramid", a: 6, s: 5, faces: ["Base"] }
```

- **Fields.**
  - **Cube and rectangular prism:** a grid of column widths and row heights. `cells` are the faces as
    [row, column, label].
  - **Triangular prism:** three rectangles in a row, widths `tri` (the triangle's sides in order round it) and height
    `len`. One triangle sits on the top of rectangle `at[0]` and one under rectangle `at[1]`.
  - **Square pyramid:** a square of side `a` with a triangle of height `s` on each side.
  - `faces` labels faces in the order they are built.
  - `lens` labels an edge of a face (`edge` 0 is a face's first edge: the top of a grid cell).
- **Drawing.**
  - Faces are filled lightly.
  - Every edge two faces share is a dashed fold line; every other edge is a solid cut line.
  - Face labels sit at the face centre.
- **Accuracy: the test folds the net.**
  - It reads the faces from the SVG and builds the tree of fold lines.
  - It turns each face about its fold by 180° minus the solid's dihedral angle: 90° for a box; for a triangular prism,
    the triangle's angle between two rectangles; for a pyramid, the base angle cos⁻¹((a/2)/s). Every face folds to the
    same side.
  - The net folds when every edge then meets exactly one other face's edge, and no two faces lie on top of each other.
  - Fold lines must be on shared edges only, and each shared edge has one.

## 3. Decisions the brief did not settle

1. **A separate design doc**, `docs/figures-2b2.md`, rather than a second half of docs/figures-2b.md, which is already
   300 lines long. The 2b-1 rules are referred to, not repeated.
2. **Angles in the data are maths angles**: degrees anticlockwise from 3 o'clock, the convention for a circle's
   points, rays and sectors. Clock hands and fraction circles go clockwise from 12, as a clock does.
3. **Labels are 16 units**, as in 2b-1, although the older Year 9 geometry figures use 18. The new types are one
   family, and 16 fits a 320 px phone with room for pointers.
4. **Number-line and clock alt texts say what a sighted student sees.** A mark is placed against the ticks, and a hand
   against the numbers. It is never given as a value the figure does not show. "Halfway between" is used only for an
   exact half.
5. **"An unknown angle is never drawn with its value" means its own label is its letter.** A given angle elsewhere
   that equals the answer (vertically opposite, corresponding) is the point of the question, so it is allowed. The
   answer check compares every label with its ° or unit taken off, so the answer drawn at the unknown's own place
   ("115°" for x) fails.
6. **Clock numbers are the clock's scale**, like tick numbers: a "how many minutes until 11:00?" answer of 8 does not
   count as printed because the face shows an 8.
7. **No right-angle marks on rectilinear shapes.** Every corner is a right angle by definition; marks on 6 to 8
   corners crowd the side labels. The alt text says the corners are right angles.
8. **Fraction circles start at 12 o'clock** and shade clockwise from there, as most textbooks do. A grid shades row
   by row from the top left.
9. **Cubes are seen from the front right**, rows from the back. Three tints of the accent colour (14%, 34%, 56% over
   the card) keep the top, front and right faces apart in light and dark.
10. **Nets are given as a grid** (cube, rectangular prism), **a strip with two triangles** (triangular prism) **or a
    star** (square pyramid). These cover every textbook net of these solids that the course uses. The test builds
    the faces again from the data, independently of the app, to work out the fixture answers (the face opposite "?",
    the surface areas).
11. **The rectilinear "?" rule** is that the "?" is the only side in its direction without a number. That covers every
    L, U and step shape; a shape that needs a second step to find its "?" is rejected.
12. **Three fixture angle figures are REQUIRED** (parallel lines twice, crossing lines), because the words cannot say
    where each letter is. The circle, polygon and angles-on-a-line questions give every number and the shape in
    words, so their figures are HELPFUL.
13. **Parallel arrows follow the group's first side** (owner's review of PR #27), not each side's own direction.
    The parallel-lines type already drew both arrows left to right; it is now checked the same way.
14. **"Facing" is decided by the sides, not by the labels' distance.** In fixture 23 the old labels were about 19 units
    apart and each was already nearer its own side, so the rules "8 units apart" and "nearer its own side" alone did not
    catch the fault. The extra rule is that facing labels are at least 8 units apart along the sides, which is what
    "not on one line" means. The tests check all three rules.
15. **Diagonal labels go on dimension lines outside the shape** (Phase 2c, s4 kites). Inside a kite at 320 px a
    label sat on the equal-side ticks, by the crossing (where it could belong to either diagonal), or, measured with
    the browser's font, nearer a side than its own diagonal (a wide label beside an upright line has its centre about
    30 units from it). Outside, on a dimension line, each label is clearly its own, as already decided for the s4
    rhombus (`s4-00uey64`). The s4 kites lie on their side (axis of symmetry horizontal). Scale checks read "0.5 m"
    and "30 cm" in one unit, so a kite with mixed units is still checked to scale.

## 4. As built: the fixture questions (`tests/fixtures/fx-figures-2b2.js`, course `fxg`)

| # | Type | Figure | Question | Answer |
|---|---|---|---|---|
| 1 | numberline | −5 to 5; A at −3, B at 4 | How far apart are A and B? | 7 |
| 2 | numberline | −1 to 1 in 0.2s, numbered −1, 0, 1; "?" at 0.4 | What number is at the ? | 0.4 |
| 3 | numberline (busiest) | 0 to 2 in quarters, mixed numbers; S at 1/4, jumps +3/4 and +1/2, arrow P at 7/4 | Where do you land? (mixed) | 1 1/2 |
| 4 | clock | 3:00 | What time is it? | 3:00 |
| 5 | clock | 8:35 (hour hand between 8 and 9) | What time is it? | 8:35 |
| 6 | clock | 10:52 | Minutes until 11:00? | 8 |
| 7 | fraction | bar of 8, 3 shaded | Fraction shaded? | 3/8 |
| 8 | fraction (hundredths) | 10 × 10 grid, 37 shaded | As a decimal? | 0.37 |
| 9 | fraction (two models) | A: circle of 6, 4 shaded; B: bar of 12, 9 shaded | B − A, simplest form | 1/12 |
| 10 | circle | centre O, radius 5 cm | Diameter? | 10 |
| 11 | circle (busiest) | radius 5 cm, chord AB 8 cm, shaded 72° sector, its arc "?" | Arc length as a multiple of π | 2π |
| 12 | polygon (kite) | sides 5 cm and 9 cm, ticks 1, 2, 2, 1 | Perimeter? | 28 |
| 13 | polygon (busiest: regular hexagon) | ABCDEF, ticks, AB ∥ DE, 120° at C, FA extended, exterior x | x? | 60 |
| 14 | polygon (trapezium) | 9 cm ∥ 6 cm, height 4 cm, right angles at two corners | Area? | 30 |
| 15 | polygon (parallelogram) | 60° at A, y at D | y? | 120 |
| 16 | parallel | 65° at P above right; x at Q above left | x? | 115 |
| 17 | parallel (busiest) | 60° at P above left; a, b, c at three more positions | a + b + c? | 300 |
| 18 | angpoint | 110°, 100°, x | x? | 150 |
| 19 | angpoint (vertically opposite) | two lines, 70°, a, b, c | a + b? | 180 |
| 20 | angpoint (straight line) | right angle, 50°, x on a line | x? | 40 |
| 21 | rectilinear | L-shape, one side "?" | ? | 5 |
| 22 | rectilinear (split) | L-shape split into A and B | Area? | 52 |
| 23 | rectilinear (busiest: U) | 8 sides, one "?" | Perimeter? | 40 |
| 24 | cubes | 2 × 2 base, 3 cubes | How many cubes? | 3 |
| 25 | cubes (3 rows, hidden cubes) | heights 2, 2, 1; 2, 1, 0; 1, 0, 0 | How many cubes? | 9 |
| 26 | cubes (busiest: 4 × 4, 4 high) | heights 4, 3, 2, 1; 3, 2, 1, 1; 2, 1, 1, 0; 1, 1, 0, 0 | How many cubes? | 23 |
| 27 | net (cube) | cross net of a dice, one face "?" | The number on ? | 4 |
| 28 | net (rectangular prism) | 4 × 3 × 2 | Surface area? | 52 |
| 29 | net (triangular prism) | 3-4-5 triangles, 6 cm long | Surface area? | 84 |
| 30 | net (square pyramid) | base 6 cm, triangles 5 cm high | Surface area? | 96 |

## 5. Tests

- `tests/figures-2b2.test.js` (node) checks every figure of the 10 types in Year 9, Stage 4, the bank and the fixture
  course:
  - the data rules and the drawn SVG for every rule in section 2, including folding every net in 3D;
  - the answer never printed and never in the alt text, plus the clock's no-time rule;
  - each fixture answer, worked out again from the figure's data;
  - the busiest cases are present (a clock at 8:35, a hundredths grid, a kite, a regular hexagon, an exterior angle,
    a 3-row stack with a hidden cube, a cube net and prism nets, and more).

  It also checks two rules from the owner's review of PR #27. The arrow heads of one parallel group point the same
  way (within 1°), in polygons and parallel lines. For side labels in polygons and rectilinear shapes: any two at least
  8 units apart, each nearer its own side than any other side, and labels facing each other across a gap at least
  8 units apart along the sides. Since Phase 2c: every diagonal joins its own two vertices, and a numbered diagonal
  label is in the same scale check as the side labels (lengths read in one unit, so "0.5 m" and "30 cm" compare).

  It also runs 34 deliberate faults, and each one must be caught:
  - number line: a tick off its spacing, a point off its value, a jump ending off its value;
  - clock: the hour hand on the hour at 8:35, the time in the alt text;
  - fraction: unequal parts, the wrong number shaded, the answer in the alt text;
  - angles drawn 5° off their label: parallel lines and a parallelogram;
  - parallel lines: lines not parallel, an unknown drawn with its value;
  - polygon: ticks on unequal sides, arrows on sides that are not parallel, angles that do not add up, a diagonal
    ending at the wrong vertex, a diagonal label not to scale (7 cm across a 6 cm diagonal);
  - parallel arrows in the old side-order direction (the hexagon, trapezium and parallelogram), and the two parallel
    lines' arrows pointing opposite ways;
  - the U-shape's notch labels side by side on one line (the old placement);
  - angles at a point: not adding to 360, vertically opposite angles drawn unequal;
  - rectilinear: a corner that is not 90°, a "?" that cannot be found, lengths that do not add up;
  - cubes: a floating cube, a visible face not drawn;
  - nets: a cube net that does not fold, a fold line on a cut edge, a prism triangle the wrong way round;
  - circle: a chord not to scale, a sector off its label.
- `tests/figures_2b2_ui.py` checks the fixture course on 320 px, iPhone, iPad and laptop, light and dark. Screenshots
  go to `tests/output/figures-2b2/` and are not committed.
- `tests/figure_labels_ui.py` measures every fixture figure with the label rules: overlaps; lines, arcs, marks and dots;
  side, angle and vertex labels nearest their own part. With browser font metrics, it checks the side labels of every
  polygon and rectilinear shape: any two at least 8 units apart, each nearer its own side, and facing labels at
  different heights. A copy of the U-shape with its "?" moved back to the old placement must fail. At 320 and 390 px it
  checks that ticks and arcs are readable in the Practice cards.
