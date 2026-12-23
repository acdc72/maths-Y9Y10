# Diagram audit — Phase 0

**Status:** reviewed and approved by the repo owner (PR #8, merged 2026-12-06). The owner's decisions and progress
are in [section 5](#5-decisions-and-progress). Phase 0 itself was documentation only.
**Branch:** `chore/diagram-audit` · **Date:** 2026-12-06 (Sydney) · **App version audited:** main at `c3c3867` (PR #7 merged).

**Purpose:** find which questions and Summary cards need a diagram, so we can plan a *diagram engine*: a small,
data-driven SVG renderer that draws each figure from the question's own numbers (no image files).

## At a glance

- **519 questions** audited (450 original + 69 `rv` review questions):
  **13 REQUIRED**, **128 HELPFUL**, **378 NO**.
- **42 concept cards and 41 worked examples** audited: **8 REQUIRED**, **29 HELPFUL** (see section 2).
- Six chapters need no question diagrams at all: Ch 3, 6, 8, 14, 15 and 18.
- Almost all the value is in geometry: **right triangles, quadrilaterals, triangle pairs and coordinate grids
  cover 85 of the 141 questions that need a diagram**. These four share one drawing core (points, segments, labels,
  tick marks, angle arcs).
- The biggest **gaps** (textbook topics that rely on diagrams but have no matching app questions) are graphs:
  graphs of straight lines and parabolas (11D–11E, 17E–17G), solving by graph (14A), travel and proportion graphs (18A–18B),
  data displays (19A–19C), and figure-based angle reasoning (7A–7B).

### Summary table: diagram type × chapter (questions)

R = REQUIRED, H = HELPFUL. Types marked * are new types added in this audit. Chapters not shown have no question
diagrams.

| Diagram type | Ch1 | Ch2 | Ch4 | Ch5 | Ch7 | Ch9 | Ch11 | Ch12 | Ch13 | Ch16 | Ch17 | Ch19 | **REQUIRED** | **HELPFUL** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| quadrilateral |  | 2H |  |  | **3R** 19H |  |  |  |  | 2H | 1H |  | 3 | 24 |
| right triangle |  | **1R** 6H |  |  |  |  |  |  | **1R** 20H |  |  |  | 2 | 26 |
| prism/cylinder/pyramid (solids) | 1H | **1R** |  |  |  |  |  |  |  | 16H |  |  | 1 | 17 |
| coordinate grid |  |  |  |  |  |  | 16H |  |  |  |  |  |  | 16 |
| triangle pair |  |  |  |  | 5H | 9H |  |  |  |  |  |  |  | 14 |
| nested triangles* |  |  |  |  |  | **4R** |  |  |  |  |  |  | 4 | 0 |
| area model* | 4H |  | 3H |  |  |  |  |  |  |  | 2H |  |  | 9 |
| general triangle |  | 1H |  |  |  | 1H |  |  | 2H | 1H |  |  |  | 5 |
| Venn diagram |  |  |  |  |  |  |  | 5H |  |  |  |  |  | 5 |
| tree diagram |  |  |  |  |  |  |  | 5H |  |  |  |  |  | 5 |
| composite 2D shape |  |  |  |  |  |  |  |  |  | **1R** 2H |  |  | 1 | 2 |
| stem-and-leaf |  |  |  |  |  |  |  |  |  |  |  | **1R** | 1 | 0 |
| frequency table* |  |  |  |  |  |  |  |  |  |  |  | **1R** | 1 | 0 |
| bearings diagram |  |  |  |  |  |  |  |  | 2H |  |  |  |  | 2 |
| number line |  |  |  | 1H |  |  |  |  |  |  |  |  |  | 1 |
| angle figure |  |  |  |  | 1H |  |  |  |  |  |  |  |  | 1 |
| circle/sector |  |  |  |  |  |  |  | 1H |  |  |  |  |  | 1 |
| **Total** | 5H | **2R** 9H | 3H | 1H | **3R** 25H | **4R** 10H | 16H | 11H | **1R** 24H | **1R** 21H | 3H | **2R** 0H | **13** | **128** |

## How the audit was done

- **Source of questions:** `CHAPTERS[].questionPool` from `index.html` on main, extracted with `tests/dump-chapters.js`.
  The classification was made question by question and kept in a script so the counts and tables below are
  generated, not typed by hand. Totals check: 13 + 128 + 378 = 519.
- **Need:**
  - **REQUIRED**: the question is unclear or unnatural without a figure. For example, it uses labels it never defines
    (`2-172168c` “c = 13 and b = 5”), it describes a figure that is not shown (“A frequency table shows…”), or a
    Year 9 student could easily picture the wrong set-up.
  - **HELPFUL**: the text is complete, but a figure would help a Year 9 student (typical textbook figure; the
    student would sketch it anyway).
  - **NO**: a figure adds nothing, or would give the answer away.
- **Section:** the app does not store a textbook section. The *Sec* column gives the nearest ICE-EM Year 9 section
  for the skill being practised (judged by hand, for planning only).
- **Hidden / unknown:** what the figure must **not** show. It is labelled `x`, `h`, `θ` or `?` (the letter the
  question uses, else `?`). A figure must never show a value the student is asked to find. That includes marks that
  give the answer away, such as a right-angle mark when the answer is 90°.
- **Hint diagrams:** some NO questions would benefit from a figure **in the hint or model answer only**, because a
  figure in the question would show the answer (for example a number line for an inequality, or the graph of two
  lines that meet). They are marked *(hint: …)* in the NO lists and counted separately in section 4.
- No maths answer was changed or recomputed in this phase: the audit only reads the questions. Each figure's data
  is copied from the question text, so the figures will match the answers that are already checked by sympy.

## 1. Question audit (519 questions)

Each chapter lists its REQUIRED and HELPFUL questions in full (REQUIRED first), then every NO question in one line:
ID, level, section and the first words. `(rv)` marks a Ch 10 / Ch 20 review-style question.

### Ch 1 Algebra (28 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `1-13u2a4d` | C | 1E | A rectangle has length (2x + 3) cm and … | **HELPFUL** | area model* | rectangle, sides (2x + 3) cm and (x − 1) cm | area (no value inside) |
| `1-08en6t6` | C | 1E | A rectangle has length (x + 7) m and … | **HELPFUL** | area model* | rectangle, sides (x + 7) m and (x − 2) m | area |
| `1-05c3a3n` | C | 1E | A box has a square base of side x … | **HELPFUL** | prism/cylinder/pyramid (solids) | square-based box: base x by x cm, height (x + 4) cm | volume |
| `1-009qgyc` | C | 1F | A square has side length (x + 5) cm. … | **HELPFUL** | area model* | square, side (x + 5) cm | area |
| `1-0zzbpvf` | C (rv) | 1H | Rectangle A is x m wide and (x + … | **HELPFUL** | area model* | rectangle A: x by (x + 6); rectangle B: 1.5x by 1.25(x + 6), side by side | B's side lengths as ? (the student works out 1.5x and 1.25(x + 6)) |

**NO diagram (23):** `1-14s8gvb` A 1A “Evaluate 3x + 2 when x …”; `1-0pjvgq9` A 1A “Evaluate x² − 1 when x …”; `1-14qrgvz` A 1A “Evaluate 2a² + b when a …”; `1-12kxkwn` A 1A “Evaluate 4p − 3q when p …”; `1-1dwjfuu` A 1B “Simplify 5x + 3x − 2x.”; `1-10bwku3` A 1D “Expand 4(x + 3).”; `1-1fdi0qj` A 1D “Expand 2(3x − 5).”; `1-06ipmql` A 1D “Expand −3(2x − 1).”; `1-1owvoka` B 1D “Simplify 3(x + 2) − 2(x …”; `1-196rxk6` B 1D “Simplify 2x(x + 3) − x(x …”; `1-0guyci0` C 1D “Simplify 4(x + y) − 2(2x …”; `1-1hslhfu` B 1E “Expand and simplify (x + 5)(x …”; `1-1szsp0i` B 1E “Expand and simplify (2x − 3)(x …”; `1-1mvpxt3` B 1E “Expand and simplify (x − 4)(x …”; `1-13qs9lu` B rv 1E “(x + 5)(x + k) = …”; `1-0a8cyyb` B 1F “Expand (x + 7)².”; `1-0hyp6ke` B 1F “Expand (3x − 2)².”; `1-0i8w8jp` B rv 1F “Expand and simplify (x + 6)² …”; `1-13bkty1` D 1F “Show that (a + b)² − …”; `1-0uf5g8k` D 1F “If p + q = 7 …”; `1-03jrkbl` D 1F “If a − b = 4 …”; `1-1clm3k1` B 1G “Expand (x + 6)(x − 6).”; `1-14d6i4u` D 1G “Expand and simplify (x + 1)(x …”

### Ch 2 Pythagoras' Theorem & Surds (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `2-172168c` | A | 2A | Find the missing leg when c = 13 and … | **REQUIRED** | right triangle | sides labelled a, b, c with c the hypotenuse; c = 13, b = 5 | a = ? |
| `2-17akyuh` | C (rv) | 2G | A cylindrical jar has base radius 3 cm and … | **REQUIRED** | prism/cylinder/pyramid (solids) | cylinder radius 3 cm, height 9 cm; dashed stick from a bottom edge to the opposite top edge | stick length = ? |
| `2-1v7oie9` | A | 2A | Find the hypotenuse of a right triangle with legs … | **HELPFUL** | right triangle | legs 6 cm and 8 cm, right-angle mark | hypotenuse = x |
| `2-1sbo0jh` | A (rv) | 2A | The two shorter sides of a right-angled triangle are … | **HELPFUL** | right triangle | legs 9 cm and 40 cm | hypotenuse = x |
| `2-0nizx3g` | B | 2A | A ladder 10 m long leans against a wall … | **HELPFUL** | right triangle | scene: wall, ground, ladder 10 m, foot 6 m from wall | height up the wall = h |
| `2-1fs2asc` | B | 2A | Find the diagonal of a rectangle 5 cm × … | **HELPFUL** | quadrilateral | rectangle 5 cm × 12 cm with one diagonal | diagonal = x |
| `2-17ayzke` | B | 2A | A rectangle is 4 cm by 8 cm. Find … | **HELPFUL** | quadrilateral | rectangle 4 cm × 8 cm with one diagonal | diagonal = x |
| `2-1th0dxn` | C | 2A | A right triangle has hypotenuse 2√5 cm and one … | **HELPFUL** | right triangle | hypotenuse 2√5 cm, one leg √5 cm | other leg = x |
| `2-0bfrmy3` | C | 2A | A ship sails 9 km east and then 12 … | **HELPFUL** | right triangle | north arrow; path 9 km east then 12 km north; start S, end F | straight distance SF = ? |
| `2-05jzu6g` | C | 2A | An isosceles triangle has equal sides 10 cm and … | **HELPFUL** | general triangle | isosceles triangle: equal sides 10 cm (tick marks), base 12 cm, dashed height from apex | height = h |
| `2-1cagjrt` | D | 2A | A right-angled triangle has legs x cm and (x … | **HELPFUL** | right triangle | legs x cm and (x + 7) cm, hypotenuse 13 cm | x (already the pronumeral) |

**NO diagram (18):** `2-0ry394v` C 2A “Is a triangle with sides 7, …” *(hint: right triangle)*; `2-0bvcykf` A 2B “Simplify √50.”; `2-1p47va4` A 2B “Simplify √48.”; `2-0amhskm` A 2B “Simplify √200.”; `2-0umno44` A 2B “Simplify √75.”; `2-0rzvg4j` A 2B “Simplify √98.”; `2-1rh4ms5` D 2B “A square has area 50 cm². …”; `2-0etzy64` A 2C “Simplify √18 + √2.”; `2-17buj2z` B 2C “Simplify 3√8 + 2√18.”; `2-120uf03` B 2C “Simplify 4√5 − √20.”; `2-1gwi0yt` B 2D “Simplify √6 × √24.”; `2-17b0i7w` B 2E “Expand and simplify (√3 + 2)(√3 …”; `2-0llq6b2` B 2E “Expand and simplify √2(√6 + 3).”; `2-099imky` B rv 2E “Expand and simplify (3√2 − 1)².”; `2-16c8r7p` C 2E “Expand (√5 + √3)².”; `2-18mwcgj` D 2E “Simplify (3√2 + √3)(3√2 − √3).”; `2-0udlml1` D 2F “Rationalise the denominator: 6/√3.”; `2-0glxxkm` D rv 2F “Express 4/(√7 − √3) with a …”

### Ch 3 Consumer Arithmetic (29 questions)

**NO diagram (29):** `3-0a85bp5` A 3A “Find 25% of $360.”; `3-1j8imun` A 3A “Find 35% of $80.”; `3-0d5nw5y` A 3B “A shirt costs $80. Find the …”; `3-0a949q4` A 3B “GST is 10%. Find the GST …”; `3-024clkj` A 3B “A $60 item is discounted by …”; `3-1fc4rq0` B 3B “After a 15% discount, a jacket …”; `3-1mvfmvn` B 3B “A TV costs $680 after a …”; `3-1iiojm9` B 3B “An agent earns 2.5% commission on …”; `3-1etqx23` B 3B “After 10% GST is added, an …”; `3-1al04z4` B 3B “A salesperson earns $500 per week …”; `3-10ihq38` B rv 3B “After a 12% discount, a lamp …”; `3-1a19mul` A 3C “Calculate simple interest on $1500 at …”; `3-0oroswg` A 3C “Find the simple interest on $2400 …”; `3-0netpnj` B 3C “Tom invests $5000 at 6% p.a. …”; `3-0nngkx6` B 3C “How much must be invested at …”; `3-0hxmpzc` C 3C “Sam borrows $8000 at 7.5% p.a. …”; `3-061wqn3` C rv 3C “A $30 000 car loan is …”; `3-19llan3` D 3C “At 6% simple interest p.a., what …”; `3-1n065iw` D 3C “At what simple interest rate (% …”; `3-0xrm2ze` A 3D “A price increases from $50 to …”; `3-147wm9i` B 3D “A price rises from $40 to …”; `3-092ijs2` C 3D “Mia earns $1200/week and gets an …”; `3-0cmvq6j` C 3D “A shop buys a bike for …”; `3-0odr2j5` C 3D “A car bought for $25 000 …”; `3-1q8ci6z` D 3D “A price is increased by 25%. …”; `3-0ix4w1r` B rv 3E “What single percentage change is the …”; `3-1vxtm60` C 3E “A phone costs $900. It is …”; `3-1ghgbog` D 3E “A price increases by 20% then …”; `3-1j5vvei` D rv 3E “A worker earns $50 000 a …”

### Ch 4 Factorisation (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `4-1exu3do` | C | 4C | A rectangle has area x² + 8x + 15. … | **HELPFUL** | area model* | rectangle with “Area = x² + 8x + 15” inside | both side lengths = ? |
| `4-1q3fn5b` | C | 4C | A rectangle has area x² − x − 30. … | **HELPFUL** | area model* | rectangle with “Area = x² − x − 30” inside | both side lengths = ? |
| `4-1wac9q5` | C (rv) | 4C | A rectangle has area (x² + 9x + 20) … | **HELPFUL** | area model* | rectangle, area (x² + 9x + 20) cm² inside, width (x + 4) cm | length = ?, perimeter |

**NO diagram (26):** `4-0bu6a6w` A 4A “Factorise 4x + 8.”; `4-1tl5dma` A 4A “Factorise 6x² − 9x.”; `4-0xezzcn` A 4A “Factorise 5x² + 15x.”; `4-18miukz` A rv 4A “Factorise 8m²n + 12mn².”; `4-044ksq2` B 4A “Factorise 2x(x + 3) − 5(x …”; `4-0gcr5mh` B 4A “Factorise ab + 3a + 2b …”; `4-1eiyya8` A 4B “Factorise x² − 49.”; `4-07wkaa5` B 4B “Factorise 9x² − 16.”; `4-06mdeb4` B 4B “Factorise 25 − x².”; `4-04lejg2` B rv 4B “Factorise 25a² − 36b².”; `4-0dbtw9j` D 4B “Factorise (x + 1)² − 16.”; `4-076to9o` A 4C “Factorise x² + 5x + 6.”; `4-1g8jtys` A 4C “Factorise x² − 7x + 12.”; `4-0iouhfd` A 4C “Factorise x² + x − 12.”; `4-103d88x` A 4C “Factorise x² − 9x + 20.”; `4-0pqxvhm` B 4C “Factorise x² − 4x − 21.”; `4-0nn4bdi` B 4C “Factorise x² + 2x − 35.”; `4-1etr0fs` B rv 4C “Factorise x² − 4x − 45.”; `4-0g2plsa` C 4C “Factorise x² − 2x − 24, …”; `4-1t4972r` B 4D “Factorise 3x² − 12x + 12.”; `4-1uxusel` C 4D “Factorise x² − 10x + 25, …”; `4-1oredxt` D 4D “For what integer values of k …”; `4-1x1wm54` B 4E “Factorise fully: 4x² − 36.”; `4-044omp3` C 4E “Factorise fully: 2x² − 8.”; `4-01w9vze` D 4E “Factorise x⁴ − 81.”; `4-1ffsstj` D 4E “Factorise fully: 2x³ − 18x.”

### Ch 5 Linear Equations & Inequalities (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `5-1d73xkg` | D (rv) | 5E | Two cars leave a town 30 minutes apart on … | **HELPFUL** | number line | road line from the town; car 1 (75 km/h) leaves first, car 2 (90 km/h) 30 min later; catch-up point marked | distance to catch-up point = ? |

**NO diagram (28):** `5-1kgc5nr` A 5B “Solve 4x − 3 = 13.”; `5-10my5wj` A 5B “Solve 2x + 7 = 1.”; `5-03g8k1r` A 5B “Solve 5x + 4 = 29.”; `5-0z94wo5` A 5B “Solve 7 − 2x = 15.”; `5-1pwq7ve` B 5B “Solve 5x − 3 = 2x …”; `5-0kkk3mp` A 5C “Solve 3(x − 2) = 12.”; `5-1evhbd5` B 5C “Solve 4(x + 3) = 2x …”; `5-1o3befs` B 5C “Solve 2(x − 5) − 3(x …”; `5-1flj1pc` B rv 5C “Solve 3(2x − 5) = 2(x …”; `5-0mwyxch` A 5D “Solve x/5 = 7.”; `5-0zb5jcu` B 5D “Solve (x + 4)/2 = 7.”; `5-13qa93p` B 5D “Solve x/3 + x/4 = 7.”; `5-1hy3ld7` B 5D “Solve (3x − 1)/4 = 5.”; `5-1mx3ptx` C 5D “Solve x/2 − (x−3)/3 = 2.”; `5-01xmgqb` D 5D “Solve (2x+3)/3 − (x−1)/2 = 1.”; `5-0pz3t81` D 5D “Solve (x + 2)/5 − (x …”; `5-07pjfwt` C 5E “A number is doubled and 7 …”; `5-0bc7zi4` C 5E “Two consecutive even integers sum to …”; `5-0ejkz49` C 5E “Jo is 3 times as old …”; `5-094v2st` C 5E “A taxi charges $4 flagfall plus …”; `5-0y9igcp` C rv 5E “A father is four times as …”; `5-12g2wnt` A 5H “Solve 2x + 3 > 11.” *(hint: number line)*; `5-0b6agg1` A 5H “Solve −3x < 9.” *(hint: number line)*; `5-19k59cc` B 5H “Solve 4x − 1 ≤ 2x …” *(hint: number line)*; `5-0ve0xri` B 5H “Solve 5 − 3x ≥ 11.” *(hint: number line)*; `5-1aecvwf` B rv 5H “Solve 1 − 4x ≥ 17.” *(hint: number line)*; `5-1ngxjfz` D 5H “Find all integers n satisfying 2 …” *(hint: number line)*; `5-1yctrfs` D 5H “Find the largest integer x that …” *(hint: number line)*

### Ch 6 Formulas (29 questions)

**NO diagram (29):** `6-1hrcue1` A 6A “Using C = 2πr, find C …”; `6-0f4djc8` A 6A “Use A = ½bh to find …”; `6-0z1a791` A 6A “Use v = u + at …”; `6-02wzfpi` A 6A “Using P = 2(l + w), …”; `6-03pguaf` A 6A “Using A = πr², find A …”; `6-0wx8dh2` A 6A “Using F = 9C/5 + 32, …”; `6-1dlehhd` A rv 6A “Use s = ut + ½at² …”; `6-18gnt50` B 6A “Using s = ½gt², find s …”; `6-1jzbyq9` B 6A “A = ½(a+b)h. Find A when …”; `6-0r31b47` B 6A “Using V = ⅓πr²h, find V …”; `6-16zw64k` C 6A “A car travels at 90 km/h. …”; `6-0e176qp` C 6A “Using I = Prt, find t …”; `6-1mnxkqt` D 6A “Using A = P(1 + r)ⁿ, …”; `6-0rxrlwn` D rv 6A “Given 1/f = 1/u + 1/v, …”; `6-0vhfrzd` A 6B “Make x the subject of y …”; `6-1hrkovc` A 6B “Make b the subject of P …”; `6-1yrjkjp` B 6B “Make r the subject of A …”; `6-18kvo3d` B 6B “Make t the subject of s …”; `6-13alvpg` B 6B “Make a the subject of A …”; `6-0uc5d99` B 6B “Make h the subject of V …”; `6-1cbuqxv` B 6B “Make C the subject of F …”; `6-0y11zes` B rv 6B “Make n the subject of l …”; `6-0xjrcta` C 6B “Make P the subject of A …”; `6-0x3ibhn` C 6B “Make r the subject of I …”; `6-04e50q0` D 6B “Make v the subject of KE …”; `6-1oollw5` D 6B “Make L the subject of T …”; `6-1mbtage` D 6B “Make x the subject of y …”; `6-077ahuo` C 6C “Hiring a hall costs C = …”; `6-0u8qye8` C rv 6C “Petrol costs R dollars per litre. …”

### Ch 7 Congruence & Special Quadrilaterals (28 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `7-1awk89c` | C | 7D | Prove that the opposite angles of a parallelogram are … | **REQUIRED** | quadrilateral | parallelogram ABCD with diagonal AC; parallel arrows on both pairs | — |
| `7-0jq676x` | C | 7E | Prove that the diagonals of a rectangle are equal … | **REQUIRED** | quadrilateral | rectangle ABCD with diagonals AC and BD; right angles marked | — |
| `7-1nvn0aq` | D | 7E | Prove that the diagonals of a rhombus are perpendicular … | **REQUIRED** | quadrilateral | rhombus ABCD, diagonals meeting at M, equal sides ticked | ∠AMB (no right-angle mark) |
| `7-1cp8zy3` | A (rv) | 7A | Two angles are supplementary and one is 38° larger … | **HELPFUL** | angle figure | straight line with two adjacent angles x° and (x + 38)° | x |
| `7-0u4fvuw` | A | 7C | Which congruence test: right-angled triangles sharing a hypotenuse and … | **HELPFUL** | triangle pair | two right triangles sharing the hypotenuse, equal legs ticked, right-angle marks | name of the test |
| `7-1wgg6y2` | A | 7C | Which congruence test: two sides and the angle between … | **HELPFUL** | triangle pair | two triangles, two sides ticked and the included angle marked | name of the test |
| `7-13at71l` | A | 7C | Which congruence test: all three pairs of matching sides … | **HELPFUL** | triangle pair | two triangles, all three pairs of sides ticked | name of the test |
| `7-1wnbyzf` | B | 7C | In △PQR and △XYZ: PQ=XY, QR=YZ, ∠Q=∠Y. State the … | **HELPFUL** | triangle pair | △PQR and △XYZ with PQ = XY, QR = YZ, ∠Q = ∠Y marked | name of the test |
| `7-12bn1gi` | B | 7C | In △ABC and △DEF: ∠A = ∠D, ∠B = … | **HELPFUL** | triangle pair | △ABC and △DEF: ∠A = ∠D, ∠B = ∠E marked, BC = EF ticked | name of the test |
| `7-0w6f6d9` | A | 7D | A parallelogram has one angle of 70°. What are … | **HELPFUL** | quadrilateral | parallelogram, one angle 70° | other three angles = ? |
| `7-0fqi2b7` | A | 7D | In a parallelogram, one angle is 125°. Find an … | **HELPFUL** | quadrilateral | parallelogram, one angle 125° | adjacent angle = ? |
| `7-1o3ayj9` | B | 7D | ABCD is a parallelogram with AB=8 cm, BC=5 cm. … | **HELPFUL** | quadrilateral | parallelogram ABCD, AB = 8 cm, BC = 5 cm | CD = ?, AD = ? |
| `7-1b9o0j4` | B | 7D | In parallelogram PQRS, ∠P = 3x° and ∠Q = … | **HELPFUL** | quadrilateral | parallelogram PQRS, ∠P = 3x°, ∠Q = (x + 20)° | x |
| `7-06w4046` | B | 7D | The diagonals of a parallelogram are 14 cm and … | **HELPFUL** | quadrilateral | parallelogram with diagonals 14 cm and 20 cm, intersection marked | distance from intersection to each end = ? |
| `7-09ovyyz` | B (rv) | 7D | In a parallelogram, two adjacent angles are (3x + … | **HELPFUL** | quadrilateral | parallelogram, adjacent angles (3x + 10)° and (2x − 5)° | x |
| `7-018res3` | D | 7D | In quadrilateral ABCD, AB=CD and AB∥CD. Prove ABCD is … | **HELPFUL** | quadrilateral | quadrilateral ABCD, AB = CD (ticks), AB ∥ CD (arrows) | — |
| `7-1levgtu` | D | 7D | In parallelogram ABCD, ∠DAB is twice ∠ABC. Find ∠ABC. | **HELPFUL** | quadrilateral | parallelogram ABCD, ∠DAB = 2y, ∠ABC = y | ∠ABC = ? |
| `7-1nlbs3e` | D (rv) | 7D | In parallelogram ABCD, E is the midpoint of AB … | **HELPFUL** | quadrilateral | parallelogram ABCD, E midpoint of AB, F midpoint of CD (ticks), AECF drawn dashed | — |
| `7-1vxgehh` | A | 7E | In a rhombus, the diagonals intersect. What angle do … | **HELPFUL** | quadrilateral | rhombus with both diagonals (equal sides ticked) | the angle at the centre = ? (no right-angle mark) |
| `7-1tixxs7` | A | 7E | A rectangle has diagonals of length 10 cm. What … | **HELPFUL** | quadrilateral | rectangle with both diagonals, one labelled 10 cm | other diagonal = ? |
| `7-04jq400` | A | 7E | How many lines of symmetry does a rhombus that … | **HELPFUL** | quadrilateral | rhombus (not a square) | lines of symmetry (do not draw them) |
| `7-16l97qt` | B | 7E | A square has side 6 cm. Find its diagonal … | **HELPFUL** | quadrilateral | square side 6 cm with one diagonal | diagonal = x |
| `7-078n7h1` | B | 7E | A rhombus has side 13 cm and one diagonal … | **HELPFUL** | quadrilateral | rhombus, side 13 cm, one diagonal 24 cm | other diagonal = ? |
| `7-1mjrxab` | B | 7E | The diagonals of rectangle ABCD meet at M. If … | **HELPFUL** | quadrilateral | rectangle ABCD, diagonals meet at M, AC = 18 cm | BM = ? |
| `7-1wxlu89` | C | 7E | ABCD is a rhombus with ∠DAB = 60°. Find … | **HELPFUL** | quadrilateral | rhombus ABCD, ∠DAB = 60° | other angles = ? |
| `7-1uctyrd` | C | 7E | ABCD is a rectangle with AB = 15 cm … | **HELPFUL** | quadrilateral | rectangle ABCD, AB = 15 cm, BC = 8 cm, diagonal AC | AC = ? |
| `7-1kyu6ej` | C | 7E | A rhombus has diagonals 10 cm and 24 cm. … | **HELPFUL** | quadrilateral | rhombus with diagonals 10 cm and 24 cm | side = ? |
| `7-0qc9ldq` | D | 7E | A rhombus has diagonals 8 cm and 6 cm. … | **HELPFUL** | quadrilateral | rhombus with diagonals 8 cm and 6 cm | side = ?, perimeter |

### Ch 8 Index Laws (29 questions)

**NO diagram (29):** `8-01l6put` A 8A “Simplify x³ × x⁵.”; `8-10ung5s` A 8A “Simplify y⁷ ÷ y².”; `8-07rmafs` A 8A “Simplify (x³)⁴.”; `8-16co5iz` A 8A “Simplify a⁴ × a × a².”; `8-0q75jnd` A 8A “Simplify (a²)⁵ × a.”; `8-1hz3dqo` B 8A “Simplify (2x²)³.”; `8-1dkva16` B 8A “Simplify 6x⁵y² ÷ 2x²y.”; `8-1xmwqxe` B 8A “Simplify (3a²b³)².”; `8-0evdha1` B 8A “Simplify (4x³y)².”; `8-0c7weuj` B 8A “Simplify 12a⁷b³ ÷ 4a²b³.”; `8-1786tzf` B rv 8A “Simplify (2a³b)⁴ ÷ (4a⁵b²).”; `8-126zxvx` C 8A “Find n if 2ⁿ × 4 …”; `8-0qzlqcf` C 8A “Find n if 3ⁿ = 81 …”; `8-1u6s611` A 8B “Evaluate 3⁰.”; `8-1z0pzjj` A 8B “Write 2⁻³ as a fraction.”; `8-1s631ab` A 8B “Evaluate 5⁻² as a fraction.”; `8-0zilbir` B 8B “Evaluate 4⁻² × 4³.”; `8-1d9ds24` B 8B “Evaluate 3⁴ ÷ 3⁶ as a …”; `8-1g4cpp4` B 8B “Simplify (5x⁰)².”; `8-1he9ia9` B rv 8B “Simplify (3x⁻²y)⁻³, writing the answer with …”; `8-10hbhf8` C 8B “Simplify (x⁻²y³)² and write with positive …”; `8-10we4ku` C 8B “Simplify 2x⁻³ × 4x⁵.”; `8-1dqhgtd` C 8B “Write (2/3)⁻² as a fraction.”; `8-1yz2pxk` D 8B “Simplify (8x³y⁻²)/(4x⁻¹y³) with positive indices.”; `8-146yk03` D 8B “If aˣ = 8 and aʸ …”; `8-1xbcuuc` D 8B “Simplify (x²y⁻¹)³ ÷ (xy²)⁻¹, with positive …”; `8-1vytlk5` A rv 8C “Evaluate 27^(2/3) without a calculator.”; `8-1giakv7` D 8C “Solve 4ˣ = 32.”; `8-1xe4vvw` C rv 8D “Light travels at about 3 × …”

### Ch 9 Similarity & Enlargements (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `9-0a8rkv2` | B | 9C | In △ABC, D is on AB and E is … | **REQUIRED** | nested triangles* | △ABC with D on AB, E on AC, DE ∥ BC (arrows); AD = 3, DB = 6, DE = 5 | BC = ? |
| `9-06npq6r` | C (rv) | 9C | A girl 1.6 m tall stands 4 m from … | **REQUIRED** | nested triangles* | lamp post, girl 1.6 m standing 4 m away, her 1 m shadow; one ray from lamp top over her head to the shared shadow tip | lamp post height = h |
| `9-1woqx6t` | D | 9C | In △ABC, D is on AB and E is … | **REQUIRED** | nested triangles* | △ABC with DE ∥ BC; AD = 4, AB = 10; △ADE shaded, area 8 cm² | area of △ABC = ? |
| `9-179ijhq` | D (rv) | 9C | A straight ramp rises 1.5 m over a horizontal … | **REQUIRED** | nested triangles* | ramp: rise 1.5 m over run 6 m; vertical support 2 m from the bottom | support height = h |
| `9-0vbdpje` | A | 9B | Two similar triangles have sides 3 cm and 9 … | **HELPFUL** | triangle pair | two similar triangles, matching sides 3 cm and 9 cm | scale factor |
| `9-0ra14ln` | B | 9B | △ABC ~ △DEF with AB = 6, DE = … | **HELPFUL** | triangle pair | △ABC ~ △DEF, AB = 6, DE = 9, BC = 8 | EF = ? |
| `9-0knknom` | B | 9B | △PQR ~ △XYZ with PQ = 10, XY = … | **HELPFUL** | triangle pair | △PQR ~ △XYZ, PQ = 10, XY = 4, QR = 15 | YZ = ? |
| `9-15ozyug` | B (rv) | 9B | △ABC is similar to △PQR, with AB = 6 … | **HELPFUL** | triangle pair | △ABC (AB = 6, BC = 9) and △PQR (PQ = 10) | QR = ? |
| `9-1rnrxed` | A | 9C | △ABC ~ △PQR, ∠A=50°, ∠B=70°. Find ∠R. | **HELPFUL** | triangle pair | △ABC with ∠A = 50°, ∠B = 70°; similar △PQR | ∠R = ? |
| `9-1s4up4q` | A (rv) | 9C | A 1.5 m post casts a 2 m shadow … | **HELPFUL** | triangle pair | post 1.5 m, shadow 2 m; tree shadow 14 m | tree height = h |
| `9-0xjz7rq` | C | 9C | A 1.8 m person casts a 2.4 m shadow. … | **HELPFUL** | triangle pair | person 1.8 m with 2.4 m shadow; tree with 16 m shadow; sun rays parallel | tree height = h |
| `9-00hjdic` | C | 9C | A ramp rises 1.2 m over a horizontal run … | **HELPFUL** | triangle pair | ramp 1: rise 1.2 m, run 4 m; ramp 2: run 2.5 m | rise = ? |
| `9-13bx2kz` | D | 9D | In △ABC, D is midpoint of AB, E is … | **HELPFUL** | general triangle | △ABC, D midpoint of AB, E midpoint of AC (tick marks), DE drawn | DE : BC |
| `9-1mg6a9p` | B | 9E | Similar triangles: one has sides 3,4,5; the other has … | **HELPFUL** | triangle pair | triangle 3, 4, 5; similar triangle with smallest side 9 | other two sides = ? |

**NO diagram (15):** `9-1a26b2n` A 9A “A photo is enlarged with scale …”; `9-0y341zt` A 9A “A 6 cm line is enlarged …”; `9-1j00731` A 9A “A map has scale 1 : …”; `9-08tonqg` C 9A “A model car has scale 1:24. …”; `9-188w9as` C 9A “A 10 cm × 15 cm …”; `9-1igo0zu` C 9A “A pool is drawn at scale …”; `9-1j4wsjs` A 9B “Two similar rectangles have widths 6 …”; `9-0oizltw` A 9B “Two similar shapes have scale factor …”; `9-0jx1unt` A 9B “Two similar solids have side scale …”; `9-1o1tl2h` B 9B “Two similar triangles have areas 16 …”; `9-0i4ztji` B 9B “Two similar rectangles have areas 9 …”; `9-18zlz4j` B 9B “Two similar figures have scale factor …”; `9-08hh4uj` B 9B “Two similar triangles have areas 20 …”; `9-0j4174j` D 9B “Two similar cylinders have heights 4 …”; `9-156ejie` D 9B “Two similar jugs have heights 8 …”

### Ch 11 Coordinate Geometry (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `11-1plqjo0` | A | 11A | Find the distance between (0,0) and (3,4). | **HELPFUL** | coordinate grid | points (0, 0) and (3, 4), interval joined | length |
| `11-0s1524v` | A | 11A | Find the distance between (1,1) and (7,9). | **HELPFUL** | coordinate grid | points (1, 1) and (7, 9), interval joined | length |
| `11-0637rfn` | A (rv) | 11A | Find the distance between (−3, 4) and (5, −2). | **HELPFUL** | coordinate grid | points (−3, 4) and (5, −2), interval joined | length |
| `11-0zb39gd` | B | 11A | Find the distance between (−3,2) and (2,−10). | **HELPFUL** | coordinate grid | points (−3, 2) and (2, −10), interval joined | length |
| `11-08d5v6g` | C | 11A | Find the area of the triangle with vertices O(0,0), … | **HELPFUL** | coordinate grid | triangle O(0, 0), A(6, 0), B(2, 4) | area |
| `11-077xaq3` | D | 11A | Find the perimeter of the triangle with vertices A(0,0), … | **HELPFUL** | coordinate grid | triangle A(0, 0), B(8, 0), C(0, 6) | perimeter (no side lengths shown) |
| `11-182h7ud` | D (rv) | 11A | A is (−2, 0), B is (0, 4) and … | **HELPFUL** | coordinate grid | A(−2, 0), B(0, 4), C(8, 0) plotted, triangle drawn | area |
| `11-0gbeiy6` | A | 11B | Find the midpoint of (2,4) and (8,10). | **HELPFUL** | coordinate grid | points (2, 4) and (8, 10), interval joined | midpoint (not marked) |
| `11-1x9uihf` | A | 11B | Find the midpoint of (−2,5) and (6,−1). | **HELPFUL** | coordinate grid | points (−2, 5) and (6, −1), interval joined | midpoint |
| `11-14m6b2r` | C | 11B | M(3,5) is the midpoint of AB. If A=(1,3), find … | **HELPFUL** | coordinate grid | A(1, 3) and M(3, 5) plotted; interval A to M extended | B = ? |
| `11-11e0i8g` | C | 11B | A(−1,3) and B(5,7) are the ends of a diameter … | **HELPFUL** | coordinate grid | A(−1, 3), B(5, 7) and the circle with diameter AB | centre (not marked) |
| `11-1i1s886` | D | 11B | Vertices A(0,2), B(4,0), C(2,6). Find the length of the … | **HELPFUL** | coordinate grid | triangle A(0, 2), B(4, 0), C(2, 6); midpoint of BC marked M, median AM dashed | AM = ? |
| `11-0of6ihr` | A | 11C | Find the gradient of the line through (0,0) and … | **HELPFUL** | coordinate grid | points (0, 0) and (4, 8) plotted, line through them | gradient (no rise/run labels) |
| `11-0o5di72` | A | 11C | Find the gradient of the line through (1,2) and … | **HELPFUL** | coordinate grid | points (1, 2) and (4, 11), line through them | gradient |
| `11-0vclqsv` | C (rv) | 11C | A is (−2, 0), B is (0, 4) and … | **HELPFUL** | coordinate grid | A(−2, 0), B(0, 4), C(8, 0) plotted, triangle drawn | gradient of BC |
| `11-0mp6ob7` | B | 11F | Find the equation of the line through (1,3) and … | **HELPFUL** | coordinate grid | points (1, 3) and (3, 7), line through them | equation |

**NO diagram (13):** `11-07yc5wn` C 11C “The line through (2,k) and (5,11) …”; `11-1qvgmin` A 11D “What is the gradient of y …”; `11-0f8i7r2` A 11D “What is the y-intercept of y …”; `11-0473v83` B 11D “Find the equation of the line …”; `11-0fbhits` B 11D “Find the gradient of the line …”; `11-1qto9b1` B 11E “Find the x-intercept of y = …”; `11-0ychw14` D 11E “Find the point where the lines …” *(hint: coordinate grid)*; `11-0agp6sb` B 11F “Find the equation of the line …”; `11-07qbx3g` B 11G “Find the gradient of a line …”; `11-1vu1h5f` B 11G “Are the lines y = 3x …” *(hint: coordinate grid)*; `11-0lf25n4` B rv 11G “Find the equation of the line …”; `11-17f7cm2` C 11G “Find the equation of the line …”; `11-1twh33b` D 11G “Find the equation of the line …”

### Ch 12 Probability (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `12-1wytpna` | A | 12A | A spinner has 8 equal sectors numbered 1 to … | **HELPFUL** | circle/sector | spinner: 8 equal sectors numbered 1–8 | — |
| `12-14ejyqv` | B | 12B | A and B are mutually exclusive, with P(A) = … | **HELPFUL** | Venn diagram | two separate (non-overlapping) circles A (0.15) and B (0.73) | P(A or B) |
| `12-08uimqm` | C | 12B | In a class of 30, 16 play soccer, 10 … | **HELPFUL** | Venn diagram | rectangle U = 30; circles Soccer (16 total) and Tennis (10 total); overlap 4 | the other regions = ? |
| `12-0bcmymg` | D | 12B | P(A)=0.6, P(B)=0.5, P(A∩B)=0.3. Find P(A∪B). | **HELPFUL** | Venn diagram | circles A and B in U, labelled P(A) = 0.6, P(B) = 0.5, overlap 0.3 | P(A ∪ B) |
| `12-0i1rzvl` | D | 12B | P(A) = 0.5, P(B) = 0.48 and P(A∪B) = … | **HELPFUL** | Venn diagram | circles A and B, labelled P(A) = 0.5, P(B) = 0.48; union shaded with 0.7 | overlap = ? |
| `12-0c86go8` | D (rv) | 12B | In a group of 120 students, 45 play tennis, … | **HELPFUL** | Venn diagram | U = 120; circles Tennis (45 total) and Cricket (50 total); outside = 40 | overlap = ? |
| `12-11d087e` | B | 12D | Box: 4 white, 6 black counters. Two drawn without … | **HELPFUL** | tree diagram | 2-stage tree: White 4/10, Black 6/10; second-stage branches drawn | second-stage probabilities = ? |
| `12-00kyhxc` | B | 12D | A bag has 3 red and 7 white balls. … | **HELPFUL** | tree diagram | 2-stage tree: Red 3/10, White 7/10 (with replacement) | second-stage probabilities = ? |
| `12-0se8ugy` | C | 12D | Bag: 2 red, 3 blue. Two drawn without replacement. … | **HELPFUL** | tree diagram | 2-stage tree: Red 2/5, Blue 3/5; second-stage branches drawn | second-stage probabilities = ? |
| `12-1jam0np` | C | 12D | A box has 5 good and 2 faulty bulbs. … | **HELPFUL** | tree diagram | 2-stage tree: Good 5/7, Faulty 2/7 | second-stage probabilities = ? |
| `12-1xurun6` | D | 12D | A bag has 4 red and 3 blue marbles. … | **HELPFUL** | tree diagram | 3-stage tree: Red 4/7, Blue 3/7; later stages drawn | later-stage probabilities = ? |

**NO diagram (18):** `12-0aawwve` A 12A “A bag has 5 red and …”; `12-0lq8egc` A 12A “A die is rolled. What is …”; `12-0zs0gf8` A 12A “From a standard deck of 52, …”; `12-0aqr0qv` A 12A “A letter is chosen at random …”; `12-10r7vak` A rv 12A “A letter is chosen at random …”; `12-0m2s4x7` B 12A “A card is drawn from a …”; `12-0cklxge` A 12B “P(rain) = 0.3. What is P(no …”; `12-1348uyy` A 12B “P(win) = 3/7. Find P(not win).”; `12-0q9sevm` B rv 12B “Cards numbered 1 to 30 are …”; `12-04ensya` C 12B “Bag: 3 red, 4 green, 5 …”; `12-174r9ej` A 12D “Two coins are flipped. How many …” *(hint: tree diagram)*; `12-1meax3j` B 12D “Two dice rolled. Find P(both show …” *(hint: two-way table)*; `12-06qv4g2` B 12D “P(A)=0.4, P(B)=0.5, independent. Find P(A and …”; `12-18hn2sw` B 12D “Two coins are tossed. Find P(exactly …” *(hint: tree diagram)*; `12-063hs8v` B 12D “A die is rolled twice. Find …” *(hint: two-way table)*; `12-0dsskfl` C 12D “A die is rolled and a …” *(hint: two-way table)*; `12-07v2g03` C rv 12D “A card is drawn from a …”; `12-1jgp15o` D 12D “Three cards labelled 1,2,3 drawn one …”

### Ch 13 Trigonometry (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `13-08t90n5` | D | 13E | Two points A and B are 100 m apart … | **REQUIRED** | right triangle | tower with base and top T; A and B on the same side, AB = 100 m, B nearer; angles 30° at A, 45° at B | tower height = h |
| `13-15g989g` | A | 13B | In a right triangle, angle 30°, hypotenuse 10 cm. … | **HELPFUL** | right triangle | angle 30°, hypotenuse 10 cm | opposite side = x |
| `13-0e1hg1b` | A | 13B | In a right triangle, Opp=8, Adj=6. Find tan θ. | **HELPFUL** | right triangle | θ marked, opposite 8, adjacent 6 | tan θ |
| `13-1b7ec7x` | A | 13B | In a right triangle, angle 45°, adjacent=7 cm. Find … | **HELPFUL** | right triangle | angle 45°, adjacent 7 cm | hypotenuse = x |
| `13-0zkt1tl` | A | 13B | In a right-angled triangle, an angle is 40° and … | **HELPFUL** | right triangle | angle 40°, hypotenuse 12 cm | adjacent side = x |
| `13-1b2r2cl` | A | 13B | In a right-angled triangle, an angle is 35° and … | **HELPFUL** | right triangle | angle 35°, adjacent 8 cm | opposite side = x |
| `13-1yirok4` | B | 13C | Find angle θ when opposite = 9 and hypotenuse … | **HELPFUL** | right triangle | opposite 9, hypotenuse 15 | θ |
| `13-0zu895l` | B | 13C | A right-angled triangle has adjacent side 7 and hypotenuse … | **HELPFUL** | right triangle | adjacent 7, hypotenuse 10 | θ |
| `13-1rk3yw8` | D | 13D | Triangle sides 5, 7, 8. Find the largest angle … | **HELPFUL** | general triangle | triangle with sides 5, 7, 8 | largest angle θ (opposite the side 8) |
| `13-188z2tm` | D | 13D | Use the sine rule a/sin A = b/sin B: … | **HELPFUL** | general triangle | △ABC, A = 40°, B = 65°, a = 10 (side BC) | b = ? (side AC) |
| `13-1bf09zn` | A (rv) | 13E | A straight road rises at 5° to the horizontal. … | **HELPFUL** | right triangle | road 600 m long at 5° to the horizontal | rise = h |
| `13-0sdlwg0` | B | 13E | A ladder makes 65° with the ground and reaches … | **HELPFUL** | right triangle | scene: ladder against wall, 65° with ground, reaches 4.5 m up | ladder length = x |
| `13-0559a0l` | B | 13E | From top of a 50 m cliff, angle of … | **HELPFUL** | right triangle | cliff 50 m, horizontal line from the top, angle of depression 30° to boat | distance from base = x |
| `13-12gfy89` | B | 13E | Angle of elevation to top of 30 m flagpole … | **HELPFUL** | right triangle | flagpole 30 m, observer 40 m away, line of sight | angle of elevation θ |
| `13-0tjvb0v` | B | 13E | A kite string 40 m long makes an angle … | **HELPFUL** | right triangle | scene: kite string 40 m at 52° to the ground | height = h |
| `13-0f0qwee` | B | 13E | From 30 m away on level ground, the angle … | **HELPFUL** | right triangle | tree, observer 30 m away, angle of elevation 38° | height = h |
| `13-04sd2jv` | C | 13E | A ramp is 6 m long and rises 2 … | **HELPFUL** | right triangle | ramp length 6 m, rise 2 m | angle θ |
| `13-0q93kok` | C | 13E | A helicopter flies at 800 m. Angle of elevation … | **HELPFUL** | right triangle | helicopter at height 800 m, angle of elevation 25° from observer | horizontal distance = x |
| `13-0ebfdgl` | C | 13E | A boat is 200 m from the foot of … | **HELPFUL** | right triangle | cliff 60 m, boat 200 m from foot; horizontal line from the top | angle of depression θ |
| `13-0p4mvn3` | C | 13E | A road rises at 8° to the horizontal. How … | **HELPFUL** | right triangle | road 500 m long rising at 8° | vertical climb = h |
| `13-0biqb8d` | C | 13E | A plane takes off at 15° to the ground … | **HELPFUL** | right triangle | flight path 3 km at 15° to the ground | horizontal distance = x |
| `13-06n063h` | C (rv) | 13E | From the top of a cliff 80 m high, … | **HELPFUL** | right triangle | cliff 80 m, angle of depression 25° | distance from foot = x |
| `13-0hiy6ox` | D | 13E | From point P on level ground, the angle of … | **HELPFUL** | right triangle | tower; P and Q on the same side, PQ = 50 m, Q nearer; angles 28° at P, 42° at Q | height = h |
| `13-13ie7ga` | B (rv) | 13F | A plane flies 300 km on a bearing of … | **HELPFUL** | bearings diagram | north line at start, bearing 130°T, path 300 km | distance east = x |
| `13-0k58ts0` | D (rv) | 13F | A hiker walks 10 km on a bearing of … | **HELPFUL** | bearings diagram | north lines at each turn; leg 1: 10 km on 300°T; leg 2: 24 km on 030°T | distance from start = ? (no right-angle mark) |

**NO diagram (4):** `13-07n6s7u` A 13B “Find tan 60° as an exact …”; `13-1dos736` A 13B “Find cos 60° as an exact …”; `13-0x6el94` A 13B “Find sin 45° as an exact …”; `13-0nv2i5d` B 13C “Find θ to the nearest degree …”

### Ch 14 Simultaneous Linear Equations (29 questions)

**NO diagram (29):** `14-0450z8k` A 14B “Solve: y = x + 2 …”; `14-1cxvjno` A 14B “Solve: 2x + y = 7 …”; `14-0b9kcbs` A 14B “Solve: y = 3x and x …”; `14-04q3crv` A 14B “Solve: x + y = 10 …”; `14-0md9sys` A 14B “Solve: y = 2x and 3x …”; `14-1x7rl3c` A 14B “Solve: y = 4 and 2x …”; `14-1oguweb` A rv 14B “Solve: y = 3x − 2 …”; `14-195wqye` B 14B “Solve: 3x + 4y = 24 …”; `14-1e7bff6` B 14B “Solve: 5x − 2y = 4 …”; `14-0vn3dci` B 14B “Solve: y = 3x − 1 …” *(hint: coordinate grid)*; `14-193mdcz` A 14C “Solve: x + y = 8 …”; `14-0f07bf5` A 14C “Solve: x − y = 1 …”; `14-10xgatn` B 14C “Solve: 3x + 2y = 16 …”; `14-05v7m8z` B 14C “Solve: 2x + 3y = 13 …”; `14-0tx2itr` B 14C “Solve: 2x + y = 9 …”; `14-0qzup2u` B 14C “Solve: 4x + 3y = 26 …”; `14-020uqgo` B 14C “Solve: 2x + 5y = 1 …”; `14-1gxnk90` D 14C “Solve: (x+y)/2 = 5 and (x−y)/3 …”; `14-07aywqz` D 14C “Find a and b if 3a+2b=18 …”; `14-1aw5lqr` D 14C “Solve: x/2 + y/3 = 4 …”; `14-0gng0i7` C 14D “Two numbers sum to 50 and …”; `14-0zah7mu` C 14D “Adult tickets $12, child tickets $7. …”; `14-0f2fx8s` C 14D “A rectangle has perimeter 44 cm. …”; `14-11tkspt` C 14D “A café sells coffees for $4 …”; `14-194xh01` C 14D “Twice a first number plus a …”; `14-0psqhpf` C rv 14D “A farm has ducks and goats. …”; `14-0suqlq9` B rv 14E “The lines y = 2x − …” *(hint: coordinate grid)*; `14-0r3cn4q` D 14E “The line y = mx + …”; `14-1j3l6oh` D rv 14E “The lines y = x + …” *(hint: coordinate grid)*

### Ch 15 Further Factorisation (29 questions)

**NO diagram (29):** `15-03wmj49` B 15A “Factorise xy + 2y + 3x …”; `15-0jxv5i7` B rv 15A “Factorise by grouping: 6ab + 9b …”; `15-1qpcrxp` A 15B “Factorise 2x² + 5x + 3.”; `15-1vwecdy` A 15B “Factorise 3x² + 10x + 3.”; `15-048y7x4` A 15B “Factorise 4x² − 1.”; `15-0s6rhq6` A 15B “Factorise x² + 6x + 9.”; `15-0n279r1` A 15B “Factorise 6x² − 7x − 3.”; `15-1q3sye9` A 15B “Factorise 3x² + 7x + 2.”; `15-12fexvj` A 15B “Factorise 9x² − 25.”; `15-1f66jwy` A 15B “Factorise x² − 12x + 36.”; `15-1bc11a2` A rv 15B “Factorise 3x² − 48.”; `15-0k32f40` B 15B “Factorise 5x² − 13x − 6.”; `15-0jvyekz` B 15B “Factorise 4x² − 20x + 25.”; `15-1esduoz` B 15B “Factorise 2x² − 8 fully.”; `15-1ygqwa4` B 15B “Factorise 2x² − 7x + 3.”; `15-1ese2v1` B 15B “Factorise 4x² + 4x − 3.”; `15-1imbpcl` B 15B “Factorise 10x² − x − 3.”; `15-0d5s26g` B 15B “Factorise 9x² + 30x + 25.”; `15-1b246oh` B rv 15B “Factorise 6x² + 11x − 10.”; `15-184in57` C 15B “Factorise 6x² + 11xy + 4y².”; `15-0knyous` C 15B “Factorise fully: 3x³ − 12x.”; `15-09l07i3` C 15B “Factorise fully: 12x² − 27.”; `15-1812syz` C 15B “Factorise fully: 6x² + 15x − …”; `15-05ze5yp` C 15B “Factorise x² − 2xy − 15y².”; `15-1vqivyi` D 15B “Factorise 2x² + xy − y².”; `15-0fydd20` D 15B “Factorise 4x⁴ − 1 as far …”; `15-10g8nlv` D 15B “Factorise 3x² + 2xy − 8y².”; `15-18h5xir` C rv 15E “Write x² + 8x + 3 …”; `15-1gmi6k0` D 15E “For what value of k is …”

### Ch 16 Measurement — Areas, Volumes & Time (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `16-08vbeb3` | C | 16A | Composite shape: rectangle 12×5 cm with a semicircle (diameter … | **REQUIRED** | composite 2D shape | rectangle 12 × 5 cm with a semicircle on one 5 cm end | total area |
| `16-1ivwval` | A | 16A | Find the area of a triangle with base 10 … | **HELPFUL** | general triangle | triangle, base 10 cm, dashed perpendicular height 6 cm | area |
| `16-0f4kztm` | A | 16A | Area of a trapezium with parallel sides 6 cm, … | **HELPFUL** | quadrilateral | trapezium, parallel sides 6 cm and 10 cm, height 4 cm | area |
| `16-10nz0e4` | A | 16A | Find the area of a parallelogram with base 9 … | **HELPFUL** | quadrilateral | parallelogram, base 9 cm, dashed height 4 cm | area |
| `16-1f9k7jj` | C | 16A | A 20 m × 12 m lawn has a … | **HELPFUL** | composite 2D shape | rectangle 20 × 12 m with a circle r = 3 m removed (hatched) | remaining area |
| `16-17jp8x4` | D (rv) | 16A | A garden bed is a regular hexagon with side … | **HELPFUL** | composite 2D shape | regular hexagon, side 2 m (equal-side ticks) | area (do not draw the 6 triangles) |
| `16-1vmcgvw` | A | 16B | Surface area of a cube with side 4 cm. | **HELPFUL** | prism/cylinder/pyramid (solids) | cube, side 4 cm | surface area |
| `16-00x3vgj` | A (rv) | 16B | Find the surface area of a cube with side … | **HELPFUL** | prism/cylinder/pyramid (solids) | cube, side 1.5 m | surface area |
| `16-1s07agw` | B | 16B | Find the total surface area of a rectangular prism … | **HELPFUL** | prism/cylinder/pyramid (solids) | rectangular prism 6 × 4 × 3 cm | surface area |
| `16-0lpipgk` | C | 16B | A cone has radius 5 cm and perpendicular height … | **HELPFUL** | prism/cylinder/pyramid (solids) | cone r = 5 cm, perpendicular height 12 cm, slant edge labelled s | s |
| `16-07go9cr` | D | 16B | A cone has radius 6 cm and slant height … | **HELPFUL** | prism/cylinder/pyramid (solids) | cone r = 6 cm, slant height 10 cm | total surface area |
| `16-04f3ume` | B | 16C | Find the curved surface area of a cylinder with … | **HELPFUL** | prism/cylinder/pyramid (solids) | cylinder r = 4 cm, h = 10 cm, curved surface shaded | curved surface area |
| `16-0vszacr` | A | 16D | Volume of a rectangular prism 5×4×3 cm. | **HELPFUL** | prism/cylinder/pyramid (solids) | rectangular prism 5 × 4 × 3 cm | volume |
| `16-1i6e1h4` | B | 16D | Volume of a cylinder radius 5, height 8 cm … | **HELPFUL** | prism/cylinder/pyramid (solids) | cylinder r = 5 cm, h = 8 cm | volume |
| `16-0fzydhh` | B | 16D | Volume of a cone radius 3, height 4 cm … | **HELPFUL** | prism/cylinder/pyramid (solids) | cone r = 3 cm, h = 4 cm (perpendicular height dashed) | volume |
| `16-1d6d8m6` | B | 16D | A triangular prism has a triangular face with base … | **HELPFUL** | prism/cylinder/pyramid (solids) | triangular prism: triangle base 6 cm, height 4 cm; length 10 cm | volume |
| `16-1raevxf` | B (rv) | 16D | A child's pool is a cylinder of radius 1.5 … | **HELPFUL** | prism/cylinder/pyramid (solids) | cylinder pool r = 1.5 m, depth 30 cm | capacity |
| `16-14kfffc` | C | 16D | A sphere radius 3 cm is melted into a … | **HELPFUL** | prism/cylinder/pyramid (solids) | sphere r = 3 cm → arrow → cylinder r = 3 cm | cylinder height = h |
| `16-118ssbc` | C | 16D | A cylindrical tank has radius 1 m and height … | **HELPFUL** | prism/cylinder/pyramid (solids) | cylindrical tank r = 1 m, h = 2 m | capacity |
| `16-14o3ouw` | C (rv) | 16D | A cone of height 20 cm and radius 9 … | **HELPFUL** | prism/cylinder/pyramid (solids) | cone h = 20 cm, r = 9 cm → arrow → box base 15 × 20 cm, water depth d | d |
| `16-1tu0954` | D | 16D | A cylinder has volume 72π cm³ and height 8 … | **HELPFUL** | prism/cylinder/pyramid (solids) | cylinder h = 8 cm, radius labelled r, “V = 72π cm³” | r |
| `16-1y0lpol` | D | 16D | A hemisphere of radius 6 cm sits on top … | **HELPFUL** | prism/cylinder/pyramid (solids) | hemisphere r = 6 cm on a cylinder r = 6 cm, h = 10 cm | total volume |

**NO diagram (7):** `16-055wfr6` A 16A “Find the circumference of a circle …”; `16-0tl66w6` A 16A “Find the area of a circle …”; `16-017ddk7` B 16B “Surface area of a sphere radius …”; `16-10q75v1` B 16D “Find the volume of a sphere …”; `16-0rqgrjg` D 16D “A sphere has volume 36π cm³. …”; `16-1mzit1z` A 16E “Convert 2.5 hours to minutes.”; `16-0wghd9v` B 16E “A trip starts at 9:45 am …”

### Ch 17 Quadratic Equations (29 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `17-0ntjhgf` | C | 17D | A rectangle has area 24 cm². Its length is … | **HELPFUL** | area model* | rectangle, width x cm, length (x + 2) cm, “Area = 24 cm²” | x |
| `17-0dhastm` | D | 17D | A rectangle's length is 3 m more than its … | **HELPFUL** | quadrilateral | rectangle, width x m, length (x + 3) m, diagonal 15 m | x |
| `17-0qaseqz` | D (rv) | 17D | A rectangular lawn's length is 3 m shorter than … | **HELPFUL** | area model* | rectangle, width x m, length (2x − 3) m, “Area = 90 m²” | x |

**NO diagram (26):** `17-10425hu` A 17A “Solve x² − 7x + 12 …” *(hint: parabola graph*)*; `17-1tn4pkq` A 17A “Solve x² − 25 = 0.”; `17-0hfg60u` A 17A “Solve x(x − 4) = 0.”; `17-0z561c9` A 17A “Solve x² + 5x = 0.”; `17-0tf704c` A 17A “Solve x² − 9 = 0.”; `17-0u5uhre` A 17A “Solve x² − 36 = 0.”; `17-17frhpq` A 17A “Solve x² − 8x + 15 …”; `17-17b1q4b` A 17A “Solve (x − 2)(x + 7) …”; `17-1ajnsd4` A rv 17A “Solve x² − 3x − 40 …”; `17-13mcorq` B 17A “Solve x² + 3x − 10 …”; `17-10fr1mz` B 17A “Solve x² = 5x + 6.”; `17-1ver19l` B 17A “Solve x² + x − 12 …”; `17-0qsujy1` B 17A “Solve x² = 4x + 21.”; `17-05hy79y` C 17A “Find x where x² − 6x …”; `17-0znjfuq` B 17B “Solve 2x² − 3x − 2 …”; `17-0p1mtzs` B 17B “Solve 3x² + 12x = 0.”; `17-1jwqcmm` B 17B “Solve 2x² + 5x − 3 …”; `17-1ywbpiz` B rv 17B “Solve 6x² − x − 2 …”; `17-0b8719q` D 17C “Sum of a number and its …”; `17-1i4unlj` C 17D “The product of two consecutive positive …”; `17-0lsvtjw` C 17D “A ball's height is h = …” *(hint: parabola graph*)*; `17-0hdhxpw` C rv 17D “Jan rides 120 km at x …”; `17-1moxtbc` B 17F “Solve x² + 2x − 4 …”; `17-1n5eawe` C 17F “Solve using the quadratic formula: x² …”; `17-01nf855` D 17F “For what values of k does …”; `17-1hvcndl` D 17F “For what value of k does …”

### Ch 18 Rates & Direct Proportion (29 questions)

**NO diagram (29):** `18-0d0yqea` A 18A “A car travels 240 km in …”; `18-1x1bcb5` A 18A “Convert 90 km/h to m/s.”; `18-0rj96zo` A 18A “A cyclist rides 45 km in …”; `18-0321fsg` A 18A “Convert 20 m/s to km/h.”; `18-1mizsdr` A 18A “Apples cost $3.60 per kg. How …”; `18-1rv36g7` A 18A “A heart beats 72 times per …”; `18-0vv2vzt` A rv 18A “Convert 108 km/h to m/s.”; `18-0lodtg3` B 18A “A car uses 7.5 L of …”; `18-1v69f5y` B 18A “A printer prints 45 pages in …”; `18-1749e3y` B 18A “Which is better value: 500 g …”; `18-1fbr1zn` C 18A “40 litres of petrol costs $60. …”; `18-1skjjlt` C 18A “A tap fills a 120 L …”; `18-1oek1vw` C 18A “One pipe fills a tank in …”; `18-1n5psjg` C rv 18A “A car uses 11 L per …”; `18-10fzepf` D rv 18A “A jet flies from A to …”; `18-0sgujb1` A 18B “y is directly proportional to x …”; `18-1ulk2jg` A 18B “y is inversely proportional to x …”; `18-0e9dp97` B 18B “y ∝ x; y=18 when x=6. …”; `18-1vwg3a0` B 18B “y ∝ 1/x; y=5 when x=8. …”; `18-1qlquuz` B 18B “A tap fills a tank in …”; `18-1ycwyk8` B 18B “y ∝ x; y = 12 …”; `18-1e1hbx8` B 18B “y ∝ 1/x; y = 9 …”; `18-0eos7y7` B rv 18B “y ∝ x³, and y = …”; `18-0zllgfo` C 18B “6 workers build a wall in …”; `18-1pd0jf1` C 18B “A recipe for 4 people uses …”; `18-0j0dkha` D 18B “y is directly proportional to x². …”; `18-0vhsxdb` D 18B “y is inversely proportional to √x. …”; `18-1fvdn5z` D 18B “d is directly proportional to t². …”; `18-1bz3xnz` D 18B “The time T for a job …”

### Ch 19 Statistics (28 questions)

| ID | Lvl | Sec | Question starts | Need | Diagram | Shows (data) | Hidden / unknown |
|---|---|---|---|---|---|---|---|
| `19-0kbir1d` | B | 19A | Stem 1\|2 3 5 and Stem 2\|0 4 8. … | **REQUIRED** | stem-and-leaf | stem-and-leaf plot: 1 \| 2 3 5, 2 \| 0 4 8, with key 1 \| 2 = 12 | median |
| `19-1g6lstg` | B | 19B | A frequency table shows the value 1 three times, … | **REQUIRED** | frequency table* | frequency table: value 1, 2, 3; frequency 3, 5, 2 | mean |

**NO diagram (26):** `19-05c119p` A 19D “Find the mean of: 4, 7, …”; `19-19ecl9i` A 19D “Find the median of: 3, 1, …”; `19-13iyva8` A 19D “Find the mode of: 4, 7, …”; `19-0bsaj12` A 19D “Find the range of: 12, 5, …”; `19-1jmthxl` A 19D “Find the median of: 2, 5, …”; `19-1fmsd8e` A 19D “Find the mean of 12, 15, …”; `19-1770zu1` A 19D “Find the median of 9, 4, …”; `19-0tq9jfk` A 19D “Find the range of 23, 41, …”; `19-0xumob7` A rv 19D “Find the median of 14.2, 12.6, …”; `19-1a71t2j` B 19D “Mean of five numbers is 8. …”; `19-1wpe58x` B 19D “A data set of 8 values …”; `19-19ket8f` B 19D “Find the mode of 3, 5, …”; `19-1lxev85` B 19D “The mean of six numbers is …”; `19-17m849c` B 19D “Find the median of 3, 5, …”; `19-0q8ar1d` B 19D “Find the interquartile range of 2, …”; `19-122zwvl` B rv 19D “The mean of 9 numbers is …”; `19-01vr7kw` C 19D “Class A: 30 students, mean 70. …”; `19-02hwp9g` C 19D “Data: 5, 8, x, 12, 15 …”; `19-1cldwlh` C 19D “A student's marks on 4 tests …”; `19-1dd5g5k` C 19D “The data 3, 7, x, 12, …”; `19-1pn5stj` C 19D “Ten students have a mean height …”; `19-188yb00` C rv 19D “The mean of 8 numbers is …”; `19-0gg3cq4` D 19D “Mean of 10 values is 12. …”; `19-1wk0vn2` D 19D “Five whole numbers have mean 10, …”; `19-1e9hj4k` D 19D “The mean of a, b and …”; `19-02mfaku` D 19D “Every value in a data set …”

## 2. Summary card audit (42 concept cards, 41 worked examples)

Card numbers are the order of the cards on each chapter's Summary tab (C1 = first). On a card there is no unknown
to hide, so a figure can show everything, unless the worked example asks the reader to find something (the figure
then shows the question, and the worked steps give the answer). The formula lists at the top of each chapter were
not audited (text only).

| Ch | Card | Concept: need · diagram · what it shows | Worked example: need · diagram · data |
|---|---|---|---|
| 1 | C2 Expanding brackets | HELPFUL · area model · a(b + c) as one rectangle split in two | NO (the example has a negative term, which an area model shows badly) |
| 1 | C4 Special expansions | HELPFUL · area model · square of side (a + b) split into a², ab, ab, b² | NO |
| 2 | C1 Pythagoras' theorem | **REQUIRED** · right triangle · sides a, b, c with c opposite the right-angle mark. The text says “c is the hypotenuse” but shows no triangle. | HELPFUL · right triangle · a = 3, b = 4, c = ?; and c = 10, b = 6, a = ? |
| 4 | C3 Difference of two squares | HELPFUL · area model · a² with b² cut from a corner, rearranged into (a + b) by (a − b) | NO |
| 5 | C2 Linear inequalities | HELPFUL · number line · open and closed circles, arrow direction | HELPFUL · number line · x > 5 (open circle), x ≥ −4 (closed circle) |
| 7 | C1 Congruence tests | **REQUIRED** · triangle pair ×4 · SSS, SAS, AAS, RHS each with tick marks and angle arcs. Four tests in words only are hard to tell apart. | HELPFUL · triangle pair · △ABC, △DEF with AB = DE, BC = EF, ∠B = ∠E marked |
| 7 | C2 Special quadrilaterals | **REQUIRED** · quadrilateral ×4 · parallelogram, rectangle, rhombus, square with equal-side ticks, parallel arrows, right-angle marks, diagonals | — (no worked example) |
| 9 | C1 Scale factor | HELPFUL · triangle pair · small and large similar triangles, k = 3 | HELPFUL · triangle pair · AB = 4 cm, DE = 12 cm |
| 9 | C2 Similarity tests | HELPFUL · triangle pair · matching angles and side ratios | HELPFUL · triangle pair · ∠A = ∠P = 40°, ∠B = ∠Q = 60° |
| 11 | C1 Gradient, distance, midpoint | HELPFUL · coordinate grid · A, B, the rise/run triangle, midpoint M | HELPFUL · coordinate grid · A(1, 2), B(5, 10), M(3, 6) |
| 11 | C2 Equation of a line | HELPFUL · coordinate grid · a line with gradient and y-intercept marked | HELPFUL · coordinate grid · y = 3x − 1 through (2, 5) |
| 12 | C2 Tree diagrams | **REQUIRED** · tree diagram · the card is titled “Tree diagrams” but has no tree | HELPFUL · tree diagram · 3 red, 2 blue, two draws without replacement |
| 13 | C1 SOHCAHTOA | **REQUIRED** · right triangle · hypotenuse, opposite, adjacent labelled relative to θ | HELPFUL · right triangle · θ = 35°, hypotenuse 10, opposite = ? |
| 13 | C2 Finding angles | HELPFUL · right triangle · two known sides, θ unknown | HELPFUL · right triangle · opposite 5, hypotenuse 13, θ = ? |
| 14 | C1 Substitution method | HELPFUL · coordinate grid · the two lines meeting at the solution | HELPFUL · coordinate grid · y = 2x + 1 and 3x + y = 11 meet at (2, 5) |
| 14 | C2 Elimination method | NO (the C1 figure already shows the idea) | HELPFUL · coordinate grid · 2x + 3y = 12 and 2x − y = 4 meet at (3, 2) |
| 16 | C1 Composite shapes | **REQUIRED** · composite 2D shape · a shape split into parts (add) and a shape with a hole (subtract). “Break into parts” needs a picture. | HELPFUL · composite 2D shape · rectangle 8 × 5 with a semicircle of radius 4 on the 8 side |
| 16 | C2 Surface area and volume | HELPFUL · solids · prism, cylinder, sphere, cone with r and h marked | HELPFUL · solids · cylinder r = 3, h = 10 |
| 17 | C2 Quadratic formula | HELPFUL · parabola graph* · three parabolas for Δ > 0, Δ = 0, Δ < 0 | NO |
| 18 | C1 Rates | HELPFUL · distance–time graph · a straight-line journey, speed = gradient | NO |
| 18 | C2 Direct and inverse proportion | HELPFUL · coordinate grid · y = kx (line through O) beside y = k/x (curve) | HELPFUL · coordinate grid · y = 5x and y = 24/x |
| 19 | C2 Data displays | **REQUIRED** · stem-and-leaf + histogram · the card names both displays but shows neither as a real display | **REQUIRED** · stem-and-leaf · the 9-value plot (stems 2–4) is now plain text lines; draw it as a real plot with a key |

All other cards and worked examples: **NO**. These are Ch 1 C1, C3; Ch 2 C2, C3; Ch 3 C1–C3; Ch 4 C1, C2; Ch 5 C1, C3;
Ch 6 C1, C2; Ch 8 C1, C2; Ch 12 C1; Ch 15 C1, C2; Ch 17 C1; Ch 19 C1. Each of their worked examples is NO as well.

**Card totals:** concepts 7 REQUIRED + 14 HELPFUL; worked examples 1 REQUIRED + 15 HELPFUL, giving **8 REQUIRED, 29 HELPFUL**.

## 3. Gap check: textbook topics that rely on diagrams, with no matching app questions

Method: the local ICE-EM Year 9 chapter PDFs were read on this computer only (not committed; no text or images
copied). For each section's exercise, figure words were counted (“diagram”, “shown”, “graph”, “Venn”, “tree
diagram”, “histogram”, “bearing”, “number line” and so on), and then compared with the app's question pool.
References are by chapter and section only.

| Priority | Section(s) | What the exercises rely on | What the app has now | Diagram type needed |
|---|---|---|---|---|
| **High** | 17E, 17G Graphs of quadratics | Reading and sketching parabolas: intercepts, axis of symmetry, turning point | No graph questions (quadratics are solved by algebra only) | parabola graph* on coordinate grid |
| **High** | 11D, 11E Equation and graph of a line | Reading gradient and intercept from a drawn line; sketching lines | Lines only as equations or points | coordinate grid |
| **High** | 7A, 7B Angles and reasoning with angles | Angle chasing in figures: parallel lines, triangles, find the pronumeral | 1 question (supplementary angles) | angle figure |
| **High** | 19A–19C Stem-and-leaf, grouped data, histograms | Reading stem-and-leaf (also back-to-back), frequency tables, histograms, dot plots, column graphs | 1 stem-and-leaf and 1 frequency table, both written as text; no histograms | stem-and-leaf, frequency table*, histogram, dot plot, column graph |
| **High** | 12B–12E Venn diagrams, two-way tables, tree diagrams | Reading counts from a given Venn diagram or table; building trees | Probabilities given in words only | Venn diagram, two-way table, tree diagram |
| Medium | 18A, 18B Rates and direct proportion | Travel (distance–time) graphs; straight-line proportion graphs where gradient = k | Word problems only | distance–time graph, coordinate grid |
| Medium | 14A Solving simultaneous equations by graph | Reading the meeting point of two drawn lines | Algebra only | coordinate grid |
| Medium | 9A Enlargements | Enlarging a shape on a grid from a centre of enlargement | Scale factor in words only | coordinate grid (with polygon) |
| Medium | 9C–9E Similarity tests | Choosing the similarity test from a marked figure; overlapping triangles | Test names are not asked | triangle pair, nested triangles* |
| Medium | 7C, 7E Using congruence; tests for quadrilaterals | Congruence proofs from a labelled figure | 5 proof outlines, none with a figure; 3 use letters the question never defines (see 4.3) | triangle pair, quadrilateral |
| Medium | 13A, 13F Naming sides; true bearings | Naming hypotenuse, opposite and adjacent from a figure; bearings diagrams | 2 bearings questions; no naming questions | right triangle, bearings diagram |
| Medium | 2G Pythagoras in three dimensions | Space diagonals of boxes; pyramid heights | 1 question (cylinder jar) | solids |
| Low | 16A–16C Area and surface area | Composite figures and nets | 3 composite questions, several solids | composite 2D shape, solids |
| Low | 5G, 5H Inequalities | Reading and drawing intervals on a number line | Inequalities solved by algebra only | number line |
| Low | 6C Constructing formulas | Formulas from growing patterns on a grid | 2 word questions | composite 2D shape (pattern) |
| Low | 11H Equation of a circle | Circles centred at the origin on a grid | None | coordinate grid (circle) |
| Low | 2I Irrational numbers | Placing surds on a number line | None | number line |

Gaps need **new questions**, written from the skill with new numbers and contexts (CLAUDE.md content rule). They
are not part of Phase 0; they are listed to show which diagram types will be needed for future content.

## 4. Summary and priorities

### 4.1 Recommended build order (most value first)

| Step | Build | Questions it covers now | Cards | Gap topics it unlocks | Why this order |
|---|---|---|---|---|---|
| 0 | **Quick win: stem-and-leaf and frequency table as plain HTML tables** (no SVG) | 2 REQUIRED (`19-0kbir1d`, `19-1g6lstg`) | Ch 19 C2 (REQUIRED ×2) | 19A, 19B | Fixes 2 REQUIRED questions and 2 REQUIRED card items with almost no risk; tests the `fig` hook in the question card. |
| 1 | **Geometry core + right triangle** (points, segments, labels, right-angle mark, angle arc, “Not to scale”, alt text; scene presets: ladder, cliff, flagpole, ramp, kite, road) | 2 REQUIRED + 26 HELPFUL | Ch 2 C1, Ch 13 C1 (REQUIRED); 4 HELPFUL | 13A | Most questions of any type; the core is reused by every later geometry type. |
| 2 | **Quadrilateral, triangle pair, nested triangles, general triangle, angle figure** (adds tick marks, parallel arrows, diagonals, midpoints) | 7 REQUIRED + 44 HELPFUL | Ch 7 C1, C2 (REQUIRED); 5 HELPFUL | 7A–7E, 9C–9E | Ch 7 and Ch 9 hold 7 of the 13 REQUIRED questions, including the 3 proofs whose model answers use letters the question never defines. |
| 3 | **Coordinate grid** (axes, points, segments, lines, circle, shaded polygon) | 16 HELPFUL | 9 HELPFUL (Ch 11, 14, 18) | 11D, 11E, 11H, 14A, 18A, 18B, 9A; with step 3b: 17E, 17G | Unlocks the most gap topics. 3b: parabolas and distance–time graphs are plots on this grid. |
| 4 | **Solids** (cuboid, cube, triangular prism, cylinder, cone, sphere/hemisphere, dashed hidden edges) | 1 REQUIRED + 17 HELPFUL | 2 HELPFUL | 2G, 16B–16D | Many questions, but mostly HELPFUL; 3D drawing is the hardest to keep clear on a phone. |
| 5 | **Tree diagram, Venn diagram, two-way table** | 10 HELPFUL + 5 hint figures | Ch 12 C2 (REQUIRED); 1 HELPFUL | 12B–12E | Layout-based, not geometric; simple to draw once the label system exists. |
| 6 | **Area model and composite 2D shape** | 1 REQUIRED + 11 HELPFUL | Ch 16 C1 (REQUIRED); 4 HELPFUL | 16A, 6C | Reuses the quadrilateral and circle drawing. |
| 7 | **Histogram, dot plot, column graph** | — | Ch 19 C2 (histogram part) | 19B, 19C | Needed only for new gap questions. |
| 8 | **Bearings diagram, number line, circle/sector (spinner)** | 4 HELPFUL + 7 hint number lines | 2 HELPFUL (Ch 5 C2) | 13F, 5G, 5H, 2I | Small types, built last. |

Recommendation: approve steps 0–2 as **Phase 1** (81 questions, including 11 of the 13 REQUIRED, and 6 of the 8 REQUIRED card items), and take steps 3–8 in
later phases. Step 0 can ship alone first.

### 4.2 Hint diagrams (figure in the hint or model answer, not in the question)

These 20 NO questions would get a figure only after the student answers or opens the hint:

- **Number line:** `5-12g2wnt`, `5-0b6agg1`, `5-19k59cc`, `5-0ve0xri`, `5-1aecvwf` (rv), `5-1ngxjfz`, `5-1yctrfs` (the solution set).
- **Tree diagram / two-way table:** `12-174r9ej`, `12-18hn2sw` (coin trees); `12-1meax3j`, `12-063hs8v`, `12-0dsskfl` (6 × 6 or 6 × 2 outcome tables).
- **Coordinate grid:** `11-0ychw14`, `11-1vu1h5f`, `14-0vn3dci`, `14-0suqlq9` (rv), `14-1j3l6oh` (rv) (lines meeting, or parallel).
- **Parabola:** `17-0lsvtjw` (ball height), `17-10425hu` (roots as x-intercepts).
- **Right triangle:** `2-0ry394v` (7, 24, 25: show the right angle only after the answer).

### 4.3 Questions whose wording should change once they have a figure

Rule: **keep every number in the question text**, even when the figure shows it, for two reasons. Screen readers
need it, and `tests/sympy_new_bank.py` and the QA suites read the question text. Only the wording around the numbers
changes. Each change below needs the matching test text updated in the same PR, and the sympy check rerun.

| ID | Change | Why |
|---|---|---|
| `2-172168c` | “In the right-angled triangle, c = 13 and b = 5. Find a.” | Uses a, b, c with nothing to say which side is which. |
| `2-17akyuh` (rv) | “… Find the length of the longest straight stick (dashed) that fits inside …” | Many students take the stick as the height or the diameter. |
| `7-0jq676x` | “In rectangle ABCD, prove that the diagonals AC and BD are equal.” | The model proof uses ABCD, which the question never names. |
| `7-1awk89c` | “ABCD is a parallelogram. Prove that ∠ABC = ∠CDA.” | Same: the model proof uses ABCD and diagonal AC. |
| `7-1nvn0aq` | “The diagonals of rhombus ABCD meet at M. Prove that AC ⟂ BD.” | Same: the model proof uses A, B, C, D and M. |
| `7-0u4fvuw`, `7-1wgg6y2`, `7-13at71l` | “Which test shows that these two triangles are congruent?” (keep the words as well) | With a figure, the description becomes a figure to read. |
| `9-0a8rkv2` | “In the diagram, DE ∥ BC, AD = 3, DB = 6 and DE = 5. Find BC.” | Points to the figure. |
| `9-1woqx6t` | “In the diagram, DE ∥ BC …” | Points to the figure. |
| `9-06npq6r` (rv) | “The ray from the top of the lamp passes over the girl's head to the tip of her shadow …” | The current wording is hard to picture. |
| `9-179ijhq` (rv) | “… stands 2 m (horizontally) from the bottom end of the ramp …” | It is unclear which end of the ramp the 2 m is measured from. |
| `13-08t90n5` | “A and B are 100 m apart, in line with the base of the tower and on the same side of it, with B nearer …” | The hint assumes this set-up, but the text never says it. |
| `16-08vbeb3` | “The shape is a 12 cm × 5 cm rectangle with a semicircle on one 5 cm end. Find its area (1 d.p.).” | “Composite shape:” reads like a note, not a question. |
| `19-0kbir1d` | “Find the median of the data in the stem-and-leaf plot.” | The plot is squeezed into one line of text. |
| `19-1g6lstg` | “Find the mean of the data in the frequency table.” | “A frequency table shows…” but no table is shown. |

### 4.4 Draft `fig` data format (for review)

A question gets an optional `fig` object next to `q`, `a`, `h`. The engine draws it as inline SVG above the
question. Cards use the same object inside the card's data (`concepts[i].fig`, and a `fig` for each worked example).

**Rules for every type**

1. **Labels come from the question data.** Each side, angle or point has `l` (the label text, exactly as in the
   question, for example `"8 cm"`, `"30°"`, `"x"`, `"?"`) and, when known, `v` (the number used for drawing). The
   engine never prints a number it worked out itself.
2. **The unknown** is a label of `"x"` (or the question's own letter: `h`, `θ`, `r`) or `"?"`, with no `v`. Answer
   marks are switched off with `hide`, for example `"hide": ["rightMark"]`.
3. **Roughly to scale:** when enough `v` values are given, the engine draws to scale from them. When it has to
   distort (labels are algebra only, values conflict, or a shape would be too thin), it draws a typical shape and
   adds a small “Not to scale” note. `"scale": "none"` forces the note.
4. **Screen readers:** the SVG has `role="img"` and an `aria-label`. `alt` is written by hand for each figure, or
   `"auto"` builds one from the labels, for example “Right-angled triangle. Legs 6 cm and 8 cm. Hypotenuse x.”
5. **Light/dark and phones:** strokes and text use `currentColor` and the app's CSS colour variables (no fixed
   colours). The figure keeps its proportions in a `viewBox`, at width 100% (max 360 px). Text is at least 14 px
   at 320 px wide, and labels are placed outside the shape, away from each other.
6. **Points** are named with capitals in question order. Without names, the engine uses internal names that are not shown.

**Drafts by type** (each example uses a real question's data)

```js
// right triangle — 13-0559a0l (cliff, angle of depression)
fig: { t: "rtri", scene: "cliff", pts: ["T","F","B"], right: "F",
       sides: { TF: { v: 50, l: "50 m" }, FB: { l: "x" } },
       angles: { T: { v: 30, l: "30°", from: "horizontal" } }, alt: "auto" }

// right triangle with a, b, c labels — 2-172168c
fig: { t: "rtri", right: "C", sides: { c: { v: 13, l: "13" }, b: { v: 5, l: "5" }, a: { l: "a" } }, sideNames: true }

// general triangle — 13-1rk3yw8 (no right-angle mark, unknown angle)
fig: { t: "tri", sides: { a: { v: 8, l: "8" }, b: { v: 7, l: "7" }, c: { v: 5, l: "5" } }, angles: { A: { l: "θ" } } }

// triangle pair — 7-1wnbyzf (congruence marks; the answer is the test name)
fig: { t: "tripair", left: { pts: ["P","Q","R"] }, right: { pts: ["X","Y","Z"] },
       marks: [ { sides: ["PQ","XY"], ticks: 1 }, { sides: ["QR","YZ"], ticks: 2 }, { angles: ["Q","Y"], arcs: 1 } ] }

// nested triangles — 9-0a8rkv2
fig: { t: "nested", pts: ["A","B","C","D","E"], parallel: ["DE","BC"],
       sides: { AD: { v: 3, l: "3" }, DB: { v: 6, l: "6" }, DE: { v: 5, l: "5" }, BC: { l: "?" } } }

// quadrilateral — 7-1nvn0aq (proof figure; no right-angle mark at M)
fig: { t: "quad", kind: "rhombus", pts: ["A","B","C","D"], diagonals: true, meet: "M",
       ticks: { AB: 1, BC: 1, CD: 1, DA: 1 }, hide: ["rightMark"] }

// angle figure — 7-1cp8zy3
fig: { t: "angles", kind: "straight", parts: [ { l: "x°" }, { l: "(x + 38)°" } ] }

// coordinate grid — 11-1i1s886
fig: { t: "grid", x: [-1, 6], y: [-1, 7],
       points: [ { n: "A", at: [0, 2] }, { n: "B", at: [4, 0] }, { n: "C", at: [2, 6] }, { n: "M", mid: ["B","C"] } ],
       segs: [ ["A","B"], ["B","C"], ["C","A"], { from: "A", to: "M", dash: true, l: "?" } ] }
//   lines: [{ eq: "y=2x+1" }], circles: [{ diameter: ["A","B"] }], curves: [{ eq: "y=x^2-4x+3" }] are later options (step 3)

// composite 2D shape — 16-08vbeb3
fig: { t: "composite", parts: [ { shape: "rect", w: { v: 12, l: "12 cm" }, h: { v: 5, l: "5 cm" } },
                                { shape: "semicircle", on: "right", d: { v: 5 } } ] }
//   a hole: { shape: "circle", r: { v: 3, l: "3 m" }, op: "subtract" }  (16-1f9k7jj)

// area model — 4-1wac9q5
fig: { t: "areamodel", w: { l: "(x + 4) cm" }, len: { l: "?" }, inside: "x² + 9x + 20 cm²", scale: "none" }

// solids — 2-17akyuh
fig: { t: "solid", kind: "cylinder", r: { v: 3, l: "3 cm" }, h: { v: 9, l: "9 cm" },
       extra: [ { kind: "diagonal", dash: true, l: "?" } ] }
//   kind: "cuboid" | "cube" | "triprism" | "cylinder" | "cone" | "sphere" | "hemisphere-on-cylinder"

// bearings diagram — 13-0k58ts0 (no right-angle mark between the legs)
fig: { t: "bearings", legs: [ { brg: 300, d: { v: 10, l: "10 km" } }, { brg: 30, d: { v: 24, l: "24 km" } } ],
       close: { l: "?" }, hide: ["rightMark"] }

// tree diagram — 12-11d087e (second stage unknown)
fig: { t: "tree", stages: [ [ { l: "W", p: "4/10" }, { l: "B", p: "6/10" } ],
                            [ { l: "W", p: "?" }, { l: "B", p: "?" } ] ] }

// Venn diagram — 12-08uimqm
fig: { t: "venn", U: "30", sets: [ { n: "Soccer", total: "16" }, { n: "Tennis", total: "10" } ],
       regions: { "AB": "4", "A": "?", "B": "?", "none": "?" } }

// two-way table — hint for 12-063hs8v
fig: { t: "twoway", rows: ["1","2","3","4","5","6"], cols: ["1","2","3","4","5","6"], cell: "sum", highlight: 9 }

// stem-and-leaf — 19-0kbir1d (HTML table, step 0)
fig: { t: "stemleaf", rows: [ ["1", "2 3 5"], ["2", "0 4 8"] ], key: "1 | 2 = 12" }

// frequency table — 19-1g6lstg (HTML table, step 0)
fig: { t: "freqtable", head: ["Value", "Frequency"], rows: [ [1, 3], [2, 5], [3, 2] ] }

// histogram / column graph / dot plot (step 7)
fig: { t: "histogram", classes: ["0–10","10–20","20–30"], freq: [4, 7, 2], xLabel: "Score", yLabel: "Frequency" }
fig: { t: "column", cats: ["Mon","Tue","Wed"], vals: [3, 5, 2] }
fig: { t: "dotplot", x: [0, 10], data: [2, 3, 3, 5, 8] }

// distance–time graph (step 3b)
fig: { t: "dtgraph", x: { max: 4, l: "Time (h)" }, y: { max: 300, l: "Distance (km)" },
       pieces: [ [0, 0], [2, 160], [3, 160], [4, 300] ] }

// number line — hint for 5-12g2wnt
fig: { t: "numline", from: 0, to: 8, intervals: [ { from: 4, open: true, dir: "right" } ] }

// circle/sector (spinner) — 12-1wytpna
fig: { t: "spinner", sectors: ["1","2","3","4","5","6","7","8"] }
```

### 4.5 Notes for Phase 1

- **Tests to add with the engine:** a `fig` for every flagged question; every `fig` label must appear in that
  question's text (labels come from question data); no `fig` may contain the stored answer (hidden-unknown check);
  an alt text for every figure. A Playwright check at 320 / 390 px, iPad and laptop, light and dark: no overflow,
  labels inside the viewBox, contrast in dark mode. Cross-check collisions must stay at 0.
- **Single-file rule:** the engine is plain JavaScript inside `index.html` (no library, no image files).
- **Open questions for the owner:**
  1. Approve steps 0–2 as Phase 1?
  2. Should HELPFUL figures show by default, or behind a “Show diagram” button? Recommended: REQUIRED figures always
     shown; HELPFUL figures shown by default with a setting to hide them.
  3. Should the wording changes in 4.3 go in the same PR as each figure (recommended), or in one separate PR?

## 5. Decisions and progress

### 5.1 Owner's decisions on 4.5 (2026-12-06)

1. **Phase 1 = steps 0, 1 and 2**, each as its own PR.
2. **REQUIRED figures always show. HELPFUL figures show by default**, with a **“Show diagrams” on/off setting in the
   Me panel**. The setting arrives with the first HELPFUL figure (step 1); step 0's figures are all REQUIRED.
3. **Wording:** text-only fixes from 4.3 that make sense without a figure go in their own PR
   (`fix/wording-and-step0`, below). Wording that refers to “the diagram” goes in the same PR as that figure.
4. **Numbers in figures** (decided on PR #9): for **table** figures, the numbers may live only in the table and are not
   repeated in the question text. **SVG** figures keep every number in the question text.
5. **Step 1 line art** (decided when step 1 started): keep it simple, with no detailed scene pictures. Presets only
   position the triangle.
6. **Unknown colour** (decided on PR #10): the bold accent colour marks only what the student must find. A given θ
   (as on the Ch 13 C1 card) stays plain text.
7. **Ch 13 C2 “Finding angles” card** diagram goes into step 2 (decided on PR #10).
8. **Gallery answers** (decided on PR #10): `?gallery` shows answers only when the app runs on `localhost` or
   `127.0.0.1`. On the live site it shows the figures and alt text but no answers.

### 5.2 Progress

| PR | Branch | What | Status |
|---|---|---|---|
| #8 | `chore/diagram-audit` | This audit (Phase 0) | merged 2026-12-06 |
| #9 | `fix/wording-and-step0` | Text-only wording fixes (below) and **step 0**: stem-and-leaf and frequency table as HTML tables | merged 2026-12-06 |
| #10 | `feature/diagrams-step1` | **Step 1**: geometry core + right triangle (28 questions, 2 cards), “Show diagrams” setting, `?gallery`, Check button fix at 320 px (see 5.4) | merged 2026-12-06 |
| #11 | `fix/test-line-endings` | `.gitattributes` (LF on every checkout); gallery test accepts CRLF | merged 2026-12-07 |
| #12 | `feature/diagrams-step2` | **Step 2**: quadrilateral, triangle pair, nested triangles, general triangle, angle figure (51 questions, Ch 7 C1/C2, Ch 9 C1/C2 and Ch 13 C2 cards), 7 rewordings, label-overlap and label-ownership tests and the owner's review fixes (see 5.5, 5.6, 5.7) | merged 2026-12-07 |
| #15 | `feature/diagrams-step3a` | **Step 3a**: coordinate grid (the 16 HELPFUL Ch 11 questions), grid point-label ownership, grid tests (see 5.8); after the owner's review: sketch style for the 5 coordinate and equation answers, tick numbers kept clear of point labels (see 5.9) | merged 2026-12-08 |
| #18 | `feature/diagrams-step3b` | **Step 3b**: parabolas (`curves`) and labelled lines on the grid figure; 18 new graph questions (12 in Ch 17 for 17E/17G, 6 in Ch 11 for 11D/11E); Ch 17 card “Graphs of quadratics”; the Ch 11 C1 and C2 card figures (see 5.10); owner's review fixes (see 5.11) | merged 2026-12-08 |
| later | — | Distance–time graphs (Ch 18, gap 18A/18B), solving simultaneous equations by graph (Ch 14, gap 14A), the Ch 14 and Ch 18 card figures, the Ch 17 C2 three-parabola card figure (Δ > 0, = 0, < 0), 11H circles | not started |
| #19 | `feature/diagrams-step4` | **Step 4**: solids (18 questions: 16 in Ch 16, `1-05c3a3n`, `2-17akyuh` with its 4.3 rewording) and composite shapes (3 Ch 16 questions), the Ch 16 C1 and C2 card figures, `sympy_new_bank.py --write` for figures (see 5.12) | merged 2026-12-09 |
| later | — | Steps 5–8 (4.1); the area models of step 6 (Ch 1, 4 and 17 questions; the Ch 1 C2 and C4 and Ch 4 C3 cards) | not started |
| later | — | The 7 Ch 16 NO questions (circle, sphere, time) if a figure is wanted after all; figures for the assessment bank's Ch 16 questions | not started |
| later (low priority) | — | Read grids: when the window starts at −1, the x-axis “−1” and the y-axis “−1” sit stacked in the corner | not started |
| later (low priority) | — | The y = 3x − 2 read grid (Ch 11, `11-0hqurv7`): the halos of the y-axis numbers −3 and −4 break the line into short bits | not started |
| later (low priority) | — | `figure_labels_ui.py` measures with Segoe UI only. Step 4 added `--font Arial` (report only, 5.12): it finds the top y-axis number touching a thin line on 6 “Use the graph” grids; no other font is checked | not started |

**Wording from 4.3, done in `fix/wording-and-step0`** (every number kept; the answers were recomputed with sympy
and are unchanged):

| ID | New text |
|---|---|
| `7-0jq676x` | In rectangle ABCD, prove that the diagonals AC and BD are equal (outline the proof). |
| `7-1awk89c` | ABCD is a parallelogram. Prove that its opposite angles are equal, that is ∠B = ∠D and ∠A = ∠C (outline the proof). |
| `7-1nvn0aq` | The diagonals of rhombus ABCD meet at M. Prove that the diagonals are perpendicular (outline the proof). |
| `2-172168c` | A right-angled triangle has sides a, b and c, where c is the hypotenuse. If c = 13 and b = 5, find a. |
| `13-08t90n5` | Points A and B are 100 m apart on level ground, in line with the base of a tower and on the same side of it, with B nearer the tower. The angles of elevation of the top of the tower are 30° from A and 45° from B. Find the height of the tower (correct to 1 d.p.). |
| `9-179ijhq` | A straight ramp rises 1.5 m over a horizontal distance of 6 m. A vertical support stands under the ramp, 2 m (horizontally) from the bottom end of the ramp. How tall is the support? |
| `16-08vbeb3` | A shape is made from a 12 cm × 5 cm rectangle with a semicircle on one 5 cm end (the semicircle's diameter is 5 cm). Find the total area of the shape, correct to 1 d.p. |

**Step 0, done in `fix/wording-and-step0`:**

| ID / card | New text | Figure |
|---|---|---|
| `19-0kbir1d` | Find the median of the 6 values in the stem-and-leaf plot. | `{t:"stemleaf", rows:[["1","2 3 5"],["2","0 4 8"]], key:"1 \| 2 = 12"}` |
| `19-1g6lstg` | Find the mean of the 10 values in the frequency table. | `{t:"freqtable", head:["Value","Frequency"], rows:[[1,3],[2,5],[3,2]]}` |
| Ch 19 C2 “Data displays”, worked example | (unchanged) | `figs:[{t:"stemleaf", rows:[["2","1 3 5"],["3","0 2 4 7"],["4","1 8"]], key:"2 \| 1 = 21"}]`, placed where the card has `<!--fig0-->` |

The histogram part of the Ch 19 C2 card waits for step 7.

**Still to do from 4.3** (they refer to a figure, so each goes with its figure): `2-17akyuh` (solids, step 4; done in
PR #19, see 5.12), `7-0u4fvuw`, `7-1wgg6y2`, `7-13at71l`, `9-0a8rkv2`, `9-1woqx6t`, `9-06npq6r` (step 2).

### 5.3 How it is built (for the next steps)

- **Stable IDs.** A question's ID is a hash of its text. A reworded question keeps its old text in `idq`, so its ID,
  and every saved score, mistake and dispute linked to it, stays the same (`7-0jq676x` is still `7-0jq676x`).
- **The fig hook.** `renderFig(fig)` returns the figure's HTML, or an empty string when there is no `fig` or its type
  is not built yet. The question card and the proof card put it right under the question text. A Summary card has
  `figs: [...]`, and its HTML marks each place with `<!--fig0-->`, `<!--fig1-->` and so on.
- **Tables are HTML, not SVG:** `<table>` with a `<caption>`, `scope` on the header cells, and the key as a
  `<figcaption>`. Screen readers read them as tables. They use the app's colour variables, so they work in light and
  dark. Every label goes through `esc()`.
- **Numbers in tables:** the two step-0 questions no longer repeat their data in the text, because the table is real
  text that screen readers read and the tests check. **For the owner to confirm in this PR:** the 4.3 rule “keep
  every number in the text” was written with SVG figures in mind. SVG figures in later steps keep every number in the
  question text as well.

### 5.4 Step 1 as built: geometry core and right triangle

**What has figures:**
- All 28 step-1 questions: 2 REQUIRED (`2-172168c`, `13-08t90n5`) and 26 HELPFUL.
- Ch 2 C1 “Pythagoras' theorem”: the a/b/c triangle is REQUIRED; the 2 worked examples are HELPFUL.
- Ch 13 C1 “SOHCAHTOA”: the Hypotenuse/Opposite/Adjacent triangle is REQUIRED; the worked example is HELPFUL.
- Ch 13 C2 “Finding angles” (HELPFUL in section 2) was not in the owner's step-1 list; it goes into step 2.

**Wording:** no further changes were needed. The 4.3 items for right triangles (`2-172168c`, `13-08t90n5`) were already
reworded in PR #9, and every step-1 question still reads fully without its figure. This matters because HELPFUL
figures can be switched off. No figure is referred to as “the diagram”.

**Data format (as built)** — `fig: { t: "rtri", … }`:

| Field | Meaning |
|---|---|
| `need` | `"R"` (always shown) or `"H"` (hidden when “Show diagrams” is off) |
| `b`, `h`, `c` | horizontal leg, vertical leg, hypotenuse: `{ l: label, v: number }`; leave out `v` for the unknown |
| `A` | angle at the far end of the horizontal leg; `T` angle at the top; `dep` angle of depression at the top (dashed horizontal) |
| `obs2` | a second point further along the ground: `{ name, d: {l, v}, a: {l, v} }` (two-observer tower questions) |
| `names` | point names `[far end of b, right-angle corner, top]`, only when the question names them |
| `mirror` | right angle on the left (cliffs: the cliff is on the left, the boat on the right) |
| `ground` | draw a ground line; `north` draw a north arrow |
| `desc` | one plain sentence placed before the auto alt text (“A ladder leans against a wall.”) |
| `u` | on a label: `true`/`false` forces the unknown style (bold, accent colour) on or off |
| `alt`, `scale` | override the alt text; `scale: "none"` forces “Not to scale” |

**Rules as implemented:**
- **Labels:** every label is copied from the question (or card) text. The unknown is `?`, or the question's own
  letter (`a`, `θ`). The engine never prints a number it computed.
- **Scale:** the engine draws to scale from the given numbers:
  - two sides, or a side and an angle;
  - for the two-observer questions, the height from `d / (cot a₂ − cot a₁)`.
  - If the shape would be flatter than 0.3 or taller than 2.6 (height : base), or there are not enough numbers (algebra
    labels), it draws a typical shape and writes **Not to scale**.
  - That happens for 5 questions: `2-1cagjrt`, `2-1sbo0jh`, `13-0p4mvn3`, `13-0biqb8d`, `13-1bf09zn`.
- **Alt text:** `role="img"`, with an `aria-label` and a `<title>` built from the labels, for example
  “A ladder leans against a wall. Right-angled triangle: horizontal side 6 m; vertical side ? (to find); sloping side
  (hypotenuse) 10 m.”
- **Colours:** `currentColor` and the app's colour variables. Unknown labels use `--fig-u`, which is darker in light
  mode and lighter in dark mode so contrast stays at least 4.5:1. Labels have a halo in the background colour.
- **Size:** the SVG viewBox is fitted to the drawing and every label. At 320 px wide, label text is at least 14 px.
- **Show diagrams** (Me panel): on by default and saved on this device (`y9showDiagrams`). Off adds `no-helpful` to
  `<body>`, which hides `.fig[data-need="H"]`. REQUIRED figures never carry `data-need` and always show.
- **Gallery:** `index.html?gallery` lists every figure in the app (questions and cards) with its ID, need and alt text.
  On `localhost` or `127.0.0.1` it also shows each answer, so the owner can check by eye that no figure gives the
  answer away. On any other host (the live site) it shows no answers. It shows HELPFUL figures even when the
  setting is off. Screenshots of it are saved to `tests/output/screenshots/gallery-*.png` (git-ignored).
- **Check button at 320 px:** the answer input had a default minimum width that pushed Check past the card. It now
  has `min-width: 0`.

**Geometry core** (reused by step 2):
- `figCanvas()` provides lines, polygons, right-angle marks, angle arcs with labels, side labels pushed outward along
  the normal, and the fitted viewBox.
- `rtSolve()` and `figRtri()` are the right-triangle layer on top of it.

### 5.5 Step 2 as built: quadrilaterals, triangle pairs, nested triangles, general triangles, angle figures

**What has figures:** all 51 step-2 questions (7 REQUIRED, 44 HELPFUL) and three cards:
- **Ch 7 C1** “Congruence tests”: SSS, SAS, AAS and RHS pairs (REQUIRED, full size: one pair per row on phones, two
  per row on iPad and laptop), plus the worked example △ABC, △DEF (HELPFUL).
- **Ch 7 C2** “Special quadrilaterals”: parallelogram, rectangle, rhombus and square (REQUIRED).
- **Ch 13 C2** “Finding angles”: the O/A/H triangle with θ to find, and the worked example Opp = 5, Hyp = 13 (HELPFUL;
  right-triangle type from step 1).
- **Ch 9 C1** “Scale factor & similar figures” and **Ch 9 C2** “Similar triangles — the tests” (HELPFUL, added at the
  owner's review of PR #12): see 5.6.

**Wording changes** (old text kept as `idq`, so IDs do not change; every number kept; sympy 510/510):

| ID | New text | Why |
|---|---|---|
| `7-0u4fvuw`, `7-1wgg6y2`, `7-13at71l` | “Which congruence test shows these two triangles are congruent: …” (the old description is kept after the colon) | 4.3. The question still reads fully when HELPFUL figures are off. |
| `9-0a8rkv2` | “In the diagram, D is on AB and E is on AC of △ABC, with DE ∥ BC. AD = 3, DB = 6 and DE = 5. Find BC.” | 4.3; REQUIRED figure, always shown. |
| `9-1woqx6t` | “In the diagram, … AD = 4 and AB = 10. The area of the shaded △ADE is 8 cm². Find the area of △ABC.” | 4.3; the figure shades △ADE. |
| `9-06npq6r` | “… The ray of light from the top of the lamp post passes over her head to the tip of her 1 m shadow. …” | 4.3: the old wording was hard to picture. |
| `7-1cp8zy3` | “Two angles are supplementary and one is 38° larger than the other: call them x° and (x + 38)°. Find the smaller angle.” | New in step 2: the figure's labels x° and (x + 38)° must come from the text. **Accepted by the owner** (review of PR #12). |

“In the diagram” is used only where the figure is REQUIRED (always shown). A test checks this.

**Proof figures show only what the question gives:**
- `7-1nvn0aq` rhombus ABCD: four equal sides, diagonals meeting at M, **no right-angle mark** at M.
- `7-0jq676x` rectangle ABCD: four right angles and the diagonals AC and BD, **no equal marks** on them.
- `7-1awk89c` parallelogram ABCD: parallel arrows only; no diagonal, no angle marks.
- `7-018res3`: only AB = CD and AB ∥ CD are marked.
- `7-1nlbs3e`: parallelogram arrows, E and F as midpoints, AECF dashed with no marks.
- The same rule applies where the answer is a property: no right-angle mark where a rhombus's diagonals cross
  (`7-1vxgehh`, `7-078n7h1`, `7-1kyu6ej`, `7-0qc9ldq`), no equal marks on rectangle or parallelogram diagonals
  (`7-1tixxs7`, `7-06w4046`, `7-1mjrxab`), no symmetry lines (`7-04jq400`).

**Data format (as built).** One shared set of fields for `t: "quad" | "tri" | "tripair" | "nested" | "angles"`:

| Field | Meaning |
|---|---|
| `pts` | point names (default A, B, C, D counter-clockwise from the bottom left; triangles: A at the top, BC along the bottom) |
| `names` | `false` hides the point names (when the question does not name the points); the alt text then uses roles (“bottom side”, “diagonal”) or `roles` |
| `sides` | `{"AB": {l, v, t, side, in, dim}}`: label on a segment; `v` draws it to scale; `t` position along it; `dim: true` / `"out"` draws a dimension line |
| `angs` | `{"DAB": {l, v}}`: angle at the middle letter; `v` without `l` sets the shape without a label |
| `ticks`, `par`, `arcs` | equal-side ticks, parallel arrows (pointing from the 1st to the 2nd letter), equal-angle arcs (1, 2 or 3) |
| `right`, `segs`, `dash` | right-angle marks (`"ABC"` = at B), extra lines (diagonals), dashed lines |
| `mids`, `meet`, `height` | midpoints, the point where the diagonals meet, a dashed height with its foot and label |
| `kind` | quad: `para`, `rect`, `rhombus`, `square`, `trap`; nested: `rt` for two right triangles sharing a corner (lamp post, ramp) |
| `L`, `R`, `k`, `share` | triangle pair: the two triangles (matching vertices in the same order), scale factor (else from a matching pair of labelled sides, else 1), or a shared side |
| `shade`, `area` | shaded triangle and its area label |
| `cap`, `small` | caption under the figure (cards), small figure for the card grids |

**Rules as implemented** (the same as step 1):
- **Labels:** copied from the question or card text, with the unknown as `?` or the question's letter in colour.
- **Scale:** to scale from the numbers. Every labelled length is within 1.5% and every labelled angle within 1°, and
  a test checks both. **Not to scale** is shown only for algebra labels (`7-1cp8zy3`, `7-1b9o0j4`, `7-09ovyyz`) and
  for the two shadow pairs whose scale factor is over 3.2 (`9-1s4up4q`, `9-0xjz7rq`).
- **Size:** a figure wider than 255 units (295 for a triangle pair, 170 for the small card figures) is drawn smaller,
  but its text keeps its size. This keeps label text at least 14 px on a 320 px phone (a 295-unit pair shows its
  text at about 15 px there). The step-1 right triangles use the same rule.
- **Alt text** is built from the data, with numbers of marks written as words (“one mark”). The congruence and card
  figures have alt text written by hand.

### 5.6 Owner's review of PR #12 (2026-12-07): fixes on the same branch

**Decisions:** the `7-1cp8zy3` rewording is accepted. The Ch 9 C1 and C2 card figures go into this PR.

**New test: `tests/figure_labels_ui.py`** (in `run-all`). It opens `?gallery`, which draws every SVG figure in the app
(step 1 and step 2, questions and cards: 99 figures, 369 labels). It measures each label's ink box (the glyphs, from
the browser's font metrics) and fails when:
- two labels come closer than 2 units, or
- a drawn line, arc, arrow, tick or outline comes closer to a label than the label's halo (2 units) plus half the
  line's width, so the halo would cut or nick the line.

At 320 and 390 px, in the real Summary and Practice cards, it also checks that:
- every tick is at least 10 px long, and ticks are at least 4 px apart;
- arcs have a radius of at least 13 px and are at least 4 px apart;
- every side of a marked shape is at least 50 px long;
- there is no sideways scroll.

**What it found on the PR as first opened: 18 figures**, all now fixed.

| Figure | Problem | Fix |
|---|---|---|
| `9-1rnrxed` | 50° and 70° overlap inside the small △ABC (“5̸70°”) | Triangle pairs are larger (below). The question gives no lengths, so △ABC, which carries the labels, is now the larger triangle (k = 0.75). Each label sits inside its own angle. |
| `9-0a8rkv2` | “5” on side AC: **the line DE itself was not drawn**. It was also missing in `9-1woqx6t`, where only the shading showed it. | Nested triangles now always draw DE; “5” sits below DE. A new check in `diagrams-step2.test.js` makes sure every labelled, ticked or arrowed side is a drawn line. |
| `9-1woqx6t` | “8 cm²” crosses the sides of the small shaded △ADE | It was drawn at 18 px, not 15 (the stylesheet overrode its `font-size` attribute); it now uses an inline style. At scale, △ADE has no room for it with a clear margin, so the label sits just outside, to the right of AE, with a short pointer into the shaded part. |
| `13-0hiy6ox` | 28° on the ground line in a narrow angle | No room in the 28° wedge (checked by hand), so the label sits above PT with a short pointer to its arc. 42° moved clear. |
| `2-05jzu6g`, `9-179ijhq`, `13-15g989g`, `13-1b7ec7x`, `13-08t90n5`, `13-0zkt1tl`, `13-1b2r2cl`, `13-0zu895l`, `13-0ebfdgl`, `13-0p4mvn3`, `13-0biqb8d`, `13-188z2tm`, `13-1bf09zn` | A label on, or so close that its halo nicks, a line (mostly angle labels in narrow angles) | The label placement below. In `9-179ijhq` the right-angle nested figures are also wider (245 units) and “1.5 m” goes inside, beside the post, so “?” fits beside the short support. |

**Label placement (engine).** The canvas now remembers every stroke, closed shape and label it has drawn, and
estimates each label's ink box with per-character widths (and room below for ( ) g j p q y). A label is clear when it
stays 3.5 units (5 sideways, for glyph side bearings) from every stroke and 3 units from every other label. Each label
starts at its usual spot and, if that is not clear, moves out step by step:
- **Angle labels** move along the angle's bisector, so they stay inside their own angle at their own vertex. If no
  spot is clear, they are tried centred on the bisector.
- **Side labels** are first centred on the normal through the side's midpoint, so on a sloping side the label sits
  beside the middle and not towards one end. If that spot is never clear (a long label beside a shallow diagonal),
  the label goes back to the corner-anchored spot.
- **Area labels** move along the line from the corner to the opposite side.
- **Point names** move outward from their point.
- **Last resort (angle and area labels only):** the label goes just outside, with a short pointer line. An angle label
  goes beyond one of its own arms; an area label goes sideways first. A pointer label must be outside every closed
  shape, so it never sits in another part of the figure. It is used in 2 figures (`13-0hiy6ox`, `9-1woqx6t`).

**Triangle pairs.** The gap between the two triangles is now a fixed size in px (54, or 40 without point names),
not a share of the triangle's width. A pair may be up to 295 units wide. On a 390 px phone the Practice pairs are
40–55% wider than before (for example `9-0ra14ln`: 52 + 78 px → 74 + 111 px).

**`7-078n7h1`.** “13 cm” is now on the upper-left side AD, beside its midpoint, well away from the 24 cm dimension
line below. A test checks that it is within 26 units of a side's midpoint and at least twice that far from any
dimension line.

**Ch 7 C1 congruence pairs (REQUIRED).** These are no longer small card figures. Each pair gets a grid column of at
least 250 px (or the full width, if less), which gives one pair per row on phones and two per row on iPad and laptop.
The browser test checks the rows.

The marks are slightly larger everywhere:

| Mark | Before | Now |
|---|---|---|
| Equal-side tick | 12 units long, 5 apart | 14 units long, 6 apart |
| Equal-angle arc | radius 18, 5 apart | radius 20, 6 apart |

Figures inside a worked example may use 10 px of the worked box's side padding on each side, so a triangle pair with point names keeps its text at least 14 px on a 320 px phone. Measured on the four pairs:

| Width | Triangle width (before → now) | Tick (before → now) | Arc radius (before → now) |
|---|---|---|---|
| 320 px | 51 → 101 px | 12.0 → 11.6 px | 18.0 → 16.7 px |
| 390 px | 46 → 121 px | 10.8 → 13.9 px | 16.1 → 20.0 px |

**Ch 9 cards (HELPFUL triangle pairs).** Labels come from the card text only:

| Card | Where | Shows |
|---|---|---|
| C1 “Scale factor & similar figures” | after “Scale factor k = new length / original length” | Two similar triangles (k = 2), matching angles marked with 1, 2 and 3 arcs; no labels. |
| C1 worked example | inside the example | △ABC ~ △DEF with k = 3: AB = 4 cm, DE = 12 cm, point names. |
| C2 “Similar triangles — the tests” | after “AA: two pairs of equal angles.” | Two triangles of different sizes with two pairs of matching angles marked; no labels. SSS and SAS similarity would need ratio labels that the card does not give, so they have no figure. |
| C2 worked example | inside the example | △ABC with ∠A = 40°, ∠B = 60°, and the larger △PQR with ∠P = 40°, ∠Q = 60°. |

**Seen, not changed at first** (for the owner): in `7-1tixxs7` (“10 cm”), `7-1mjrxab` (“18 cm”) and `7-06w4046`
(“14 cm”, “20 cm”) the diagonal's label sat in the small triangle next to an outer side. The owner asked to move them:
see 5.7.

### 5.7 Owner's second review of PR #12 (2026-12-07): labels belong to their own part

**Decisions:** move the diagonal labels (the note at the end of 5.6). Every label must sit nearer the part it labels
than any other part. If all suites pass, PR #12 is approved.

**New checks in `tests/figure_labels_ui.py`.** The engine tags each label with what it labels: `data-own` (its own
segment), `data-vtx` (its own vertex), `data-ptr` (the start of its pointer line) and `data-tri` (the L or R triangle of
a pair). The test reads the label's ink box from the browser's font metrics and fails when:
- a side label's centre (or, with a pointer, the pointer's start) is not nearer its own segment than any other segment
  of the drawing. Segments are outlines, lines and dimension lines, not marks (ticks, arrows, arcs). Segments on the
  same straight line, and points of another segment that lie on the label's own segment, do not count;
- an angle label's centre (or its pointer's start) is not nearer its own vertex than any other vertex;
- a point name of one triangle of a pair is less than one character width from a name of the other triangle.

**What it found on the PR as last reviewed (75181d3): 22 figures**, all now fixed.

| Figure | Problem | Fix |
|---|---|---|
| `7-1tixxs7`, `7-1mjrxab`, `7-06w4046` | The diagonal's label sat in the small triangle next to an outer side (for example “10 cm” 28 units from its diagonal, 14 from the side) | The label sits against its own diagonal, beside its middle part. `7-06w4046`: diagonals meet at 80° (was 55°). |
| `7-1kyu6ej`, `9-179ijhq` (“?”), `13-0ebfdgl` | A side label about as near another segment as its own | The label moves along its own segment, or to its other side, until it is clearly nearer its own. In `9-179ijhq` the “?” for the short support has a pointer. |
| `9-0xjz7rq`, `9-00hjdic`, `9-1s4up4q`, `9-06npq6r`, `9-179ijhq` (“1.5 m”) | A post's or support's length sat nearer the ground or the slope | As above. |
| `7-1cp8zy3`, `13-0sdlwg0`, `13-08t90n5`, Ch 9 C2 worked example (40°) | An angle label nearer another vertex than its own | The label stays inside its angle only where it is nearer its own vertex; otherwise it goes just outside with a pointer to its arc (`13-08t90n5` 30°, the C2 example's 40°). The C2 example uses k = 1.15, so 60° fits inside at B. |
| `7-1wnbyzf`, `7-12bn1gi`, `9-1rnrxed`, `9-15ozyug`, `9-0ra14ln`, `9-0knknom`, Ch 7 C1 figure 4, Ch 9 C1 figure 1, Ch 9 C2 example | Facing point names of the two triangles less than a character apart (“C” and “Q”, “R” and “Y”) | A name keeps one character width from the other triangle's names; it moves below or above its point if needed. |

**Engine changes.**
- Side labels try spots at the asked position, then along the middle part of their segment (t = 0.5, 0.42, 0.58, 0.34,
  0.66, 0.27, 0.73), on both sides, at the usual offset and then at 5 units. The first spot that is clear **and**
  clearly nearer its own segment wins (1.5 times as near and 8 units nearer, measured from the label's centre). Then
  the first that is just nearer (by 3 units). Then a pointer from the segment's midpoint.
- Angle labels move along the bisector and are used only where clear and nearer their own vertex (by 3 units);
  otherwise the pointer.
- Point names are drawn before all labels, so labels keep clear of them.
- Quads with drawn diagonals may be 255 units wide (was 215). Nested right-angle figures may be 200 tall (was 180). A
  nested figure with a scale factor over 3.2 (already drawn not to scale) is drawn at 2.5 (was 3.2).
- `quad` with `kind: "para"` drawn from its diagonals takes an optional `dang`, the angle between the diagonals
  (default 55°). Only `7-06w4046` sets it (80°).

### 5.8 Step 3a as built: coordinate grid

**Questions:** the 16 HELPFUL Ch 11 questions from section 1 (11A distance, area and perimeter; 11B midpoint; 11C
gradient; 11F equation of a line). No card has a grid figure yet; the Ch 11, 14 and 18 cards come with step 3b.

**Format** (as in 4.4, with these names):

```js
fig: { t: "grid", need: "H",
       pts: [ { n: "A", at: [0, 2], l: "A(0,2)" }, ... ],   // l is copied from the question; a point the question
                                                            // does not name gets an internal name ("#0") that is never shown
       polys: [["A","B","C"]], segs: [["A","B"]],            // outlines and intervals
       lines: [ { through: ["P","Q"] }, { through: ["A","M"], ext: 1.4, past: "b", dash: true }, { eq: "y=2x+1" } ],
       circle: { diam: ["A","B"] },                          // a circle on a given diameter (its centre is never marked)
       mids: [ { of: ["B","C"], to: "A", l: "?" } ],         // midpoint marker: a tick on each half, no letter
       x: [-3, 9], y: [-2, 5],                               // optional; otherwise 1 unit past the points and O
       style: "sketch" }                                     // optional: no grid lines, tick marks or numbers (5.9)
```

**How it is drawn**

- **To scale:** one unit is the same length on both axes (19 to 30 drawing units here). The axes always include O.
  The figure is at most 300 units wide (on a 320 px phone it shrinks to about 0.85, so text stays at least 14 px).
- **Axes:** through O, with arrows and the letters x and y; O at the origin unless a point sits there.
- **Tick numbers:** whole numbers every 1 unit when a unit is at least 28 drawing units, otherwise every 2 (or 5).
  x numbers sit below the x-axis; y numbers left of the y-axis, or right of it when the left has no room. A number is
  left out when it would touch a label or a line, or sit within 9 units of another label (so “−1” never runs into O),
  or within two character widths (about 19 units) of a point label (5.9).
- **Grid lines** are light (38% of the muted colour) and are cut around every label and point, so no line runs through
  any text.
- **Point labels** are tried in 8 directions, outward first, at growing distances. The first spot that is clear, inside
  the grid and nearer its own point than any other point wins; then the same outside the grid.
- **The answer never appears:** no point, marker or line end at an answer coordinate (midpoints, centres, B in
  `11-14m6b2r`); no gradient, distance, area or intercept label. In `11-0mp6ob7` (equation of a line) the line is drawn
  only 0.6 units past each point, so it stops before the y-axis and does not show the intercept. In `11-14m6b2r` the
  line continues, dashed, 0.6 units past M, well short of B. These five are now sketches (5.9).
- **Midpoint marker** (`11-1i1s886`): a small open circle at the midpoint of BC, one tick on each half, and the dashed
  median from A labelled “?”. The question does not name the midpoint, so it has no letter.
- **Circle** (`11-11e0i8g`): drawn on the diameter AB; its centre (the answer) is not marked.
- **Alt text** is built from the figure: the axis ranges, “same scale on both axes”, every point label, and what is
  drawn (for example “triangle ABC drawn; midpoint of BC marked with equal ticks, dashed interval from A to it labelled
  ? (to find)”).

**Tests:** `diagrams-step3a.test.js` (Node) and `diagrams_step3a_ui.py` (browser), and `figure_labels_ui.py` now
covers the grids (overlap, lines through labels, and a new ownership rule: every grid point label is nearer its own
point than any other point). The Node test fails on each of these deliberate faults: a point drawn 9 units off, the
midpoint marked in a midpoint question, axes with no margin, unequal x and y units, the equation line reaching the
y-axis.

**Seen while building (for the owner):** tick numbers are left out where a label or line needs the room, so a few axes
show only some numbers (for example the y-axis of `11-11e0i8g`, where the circle crosses it). Every grid line is
still drawn, so the scale can be read by counting squares.

### 5.9 Owner's review of step 3a: sketch rule and tick spacing

**Rule (owner, 2026-12-08): if the answer is a coordinate, a centre or an equation, the figure must be a sketch, not
a numbered grid.** A numbered grid lets the answer be read off by counting squares. A sketch (`style: "sketch"` on a
`grid` figure) keeps the axes with arrows, x, y and O, the points and their labels, and the segments, lines and circle
the question gives, drawn roughly to scale (the same unit on both axes), but has **no grid lines, no tick marks and
no tick numbers**. The full numbered grid stays for distance, area, perimeter and gradient questions, where counting
squares is the skill.

- **Sketches (5):** `11-0gbeiy6` and `11-1x9uihf` (midpoint), `11-11e0i8g` (centre; the circle is kept),
  `11-14m6b2r` (find B; the dashed continuation now runs only 0.6 units past M and the axes fit A and M, not B),
  `11-0mp6ob7` (equation of a line).
- **Numbered grids (11):** the 4 distance, 3 area and perimeter, 3 gradient questions and the median question.
- **Alt text** of a sketch starts “Sketch on x and y axes through O, roughly to scale, with no grid and no scale
  numbers”, and gives no axis range.
- **Tests:** `diagrams-step3a.test.js` checks each sketch has no grid lines, tick marks or tick numbers and keeps the
  axes, arrows, x and y and equal units; and it lists every grid figure (questions and Summary cards) whose answer is
  a coordinate pair or an equation and is not a sketch, and fails if there is one. `diagrams_step3a_ui.py` checks the
  same on screen on every device, light and dark.

**Tick spacing (owner, 2026-12-08): a tick number keeps at least one character width from every point label.**
`figure_labels_ui.py` measures, in every numbered grid, the ink gap between each tick number and each point label and
fails when it is less than the ink width of “0” in the tick's font (9.0 units). The owner's example, “4” next to
“C(8, 0)” in `11-0vclqsv` and `11-182h7ud`, measured 15.3 units, about 1.7 characters, so it already met one
character and still read as crowded. The engine therefore keeps two character widths (about 19 units) in hand and
leaves a number out when it is closer. That drops “4” and the y-axis “−2” in those two figures, x “2” in `11-0of6ihr`
and `11-1plqjo0`, and y “3” in `11-1i1s886`. Every grid line is still drawn, so the scale can be read by counting.

### 5.10 Step 3b as built: parabolas and line graphs (Ch 17 and Ch 11)

**Scope:** gap topics 17E and 17G (graphs of quadratics) and 11D and 11E (the equation and graph of a line). Ch 14
(solving by graph), Ch 18 (distance–time graphs) and their cards are a later step (5.2).

**Format:** the existing `grid` figure gets two more parts. Everything in 5.8 and 5.9 still applies.

```js
fig: { t: "grid", need: "R", x: [-1, 7], y: [-5, 5],
       curves: [ { eq: "y=x^2-6x+5", l: "y = x² − 6x + 5" } ],  // a parabola y = ax² + bx + c; brackets allowed,
                                                              // e.g. "y=(x-2)^2+3"; l is copied from the question
       lines:  [ { eq: "y=2x+1", l: "..." }, { x: 1, dash: true, l: "x = 1" } ],  // a line may carry a label;
                                                              // { x: h } is a vertical line
       pts:    [ { at: [5, 1], dot: false } ],                // a corner with no dot (card rise/run triangle)
       segs:   [ ["A", "C", "d", "run", "B"] ],               // an interval with a label, placed away from point B
       style: "sketch" }
```

**How a curve is drawn**

- **From the equation:** `gridPoly` reads the equation (up to x², with brackets). The curve is drawn as exact
  quadratic Bézier pieces, one per unit of x: the control point is where the tangents at the two ends meet, so every
  point of the drawn path lies on the parabola. It is clipped exactly where it crosses the top or bottom of the
  window, and uses the same unit on both axes as everything else.
- **Curve and line labels** come from the question text only. A label is tried beside the end of each arm first, on
  the outside of the bend, at 10 to 26 units, inside the grid window first and then just outside it. It is placed
  only where it touches nothing else, its ink is 7 to 16 units from its own curve or line (never closer than the
  normal label gap), and every other line is more than 6 units further away. The label carries `data-crv`, matching its curve or line. A label that would need
  the last-resort spot is marked `data-fb`, and the tests fail on it; no figure needs it now.
- **Tick numbers on a “Use the graph” grid** (`read: true`, see 5.11): every whole number in the window is shown,
  centred on its tick, below the x-axis or left of the y-axis. Each has a wide halo and is drawn after the curves and
  lines, so a curve passing through a number runs behind it, and the crossing on the axis itself stays visible.
- **Alt text:** “a parabola opening upwards (or downwards), labelled …”, the labelled points, and “Sketch …” (5.9) or
  the axis ranges. A line from an equation with no label reads “a straight line across the grid”, so the equation is
  not given away; a vertical line reads “a dashed vertical line labelled x = 1”.

**Which figure (5.9 applied to graphs)**

- **Numbered grid** (REQUIRED) only when reading the graph is the skill: the question starts “Use the graph” and the
  answer is a number or a list of x-values (x-intercepts, number of solutions, a gradient or a y-intercept read off
  the grid). All six have tick step 1, so every whole number is labelled.
- **Sketch** (HELPFUL) for every other question: turning points, intercepts as points, axes of symmetry, equations,
  and the C/D questions. Each can be done from its text alone.
- **The answer never appears:** no turning point, intercept or axis of symmetry is marked or drawn unless the
  question gives it; no curve or line ends at an answer point (the windows were chosen so); a curve whose equation is
  the answer (`17-0bdg2v5`) has no label; the equation-of-a-line sketch stops 0.6 units past its points, before the
  y-axis.
- **Windows:** each question has its own `x` and `y` range, chosen so the arms and labels fit in 300 units, the label
  sits inside the grid, and the “Use the graph” grids keep a unit of 30.

**Questions (18; listed in `docs/new-questions-review.md`, section “Step 3b”):**

- **Ch 17:**
  - 4 A: read the x-intercepts from the graph; the y-intercept; the turning point and the axis of symmetry from
    turning-point form.
  - 4 B: x-intercepts by factorising; the turning point by completing the square; the number of solutions from the
    graph; the x-intercepts of a downward parabola from the graph.
  - 2 C: the equation from three labelled intercepts; b and c from the turning point.
  - 2 D: the value of k where y = k touches the parabola; the area of the triangle made by the intercepts.
- **Ch 11:**
  - 2 A: read the y-intercept; read the gradient.
  - 2 B: read a negative gradient; the equation through two labelled points.
  - 1 C: where the line through A and B crosses the x-axis.
  - 1 D: the area of the triangle cut off by a line.

Every answer and alternative is recomputed with sympy from the figure's own equation or points
(`tests/sympy_step3b.py`, also run by `sympy_check.py`).

**Cards**

- **Ch 17:** a new card, “Graphs of quadratics”. It has a summary, the turning-point form, the worked example
  “Sketch y = x² − 2x − 3” with a sketch of its intercepts, turning point and the dashed axis x = 1, and a new formula
  line. The curve on this card has no label: there was no clear spot beside the four point labels and the axis label.
- **Ch 11 C1** (gradient, distance and midpoint): a sketch of A(x₁, y₁), B(x₂, y₂), the dashed rise and run under AB,
  and M. The worked example gets a numbered grid with A(1,2), B(5,10) and M = (3,6); the card text already gives M,
  so nothing is given away.
- **Ch 11 C2** (equation of a line): a sketch of y = mx + b crossing the y-axis at (0, b); the card text now says so.
  The worked example gets a numbered grid with y = 3x−1 through (2,5).
- No card title changed, so the assessment bank's concept tags still match.

**Marking change:** an answer written “x = …” is no longer accepted when the reply is “y = …” with the same number,
or the other way round. The new tests found this: “y = −1” was accepted for the axis of symmetry x = −1.

**Tests:** `diagrams-step3b.test.js` (Node), `diagrams_step3b_ui.py` (browser) and `sympy_step3b.py`.
`figure_labels_ui.py` now also checks every curve and line label: at most 20 units from its own curve or line, and
nearer it than any other line. The Node test fails on each of these deliberate faults:

- the curve drawn 1 unit up, or 1 unit sideways;
- the turning point marked (with or without a label) when it is the answer;
- an x-intercept marked when it is the answer;
- a numbered grid on an equation question (line or parabola);
- a curve label not in the question text (a changed equation, or a word);
- the axis of symmetry drawn when it is the answer;
- a “Use the graph” figure made HELPFUL;
- a window that ends the curve at an answer point;
- alt text giving the wrong opening.

`figure_labels_ui.py` fails when the curve labels are moved 30 units away from their curves.

### 5.11 Owner's review of PR #18 (2026-12-08): labels by their own point, numbers on their ticks

The owner checked the 18 answers (all correct) and kept the x =/y = marking fix. Figure changes on the same branch:

- **Point labels stay by their own point.** On the Ch 17 card, “(3, 0)” sat by the place where the dashed line x = 1
  meets the x-axis, and read as a label for (1, 0). The rule now, for every grid figure (step 3a and the assessment
  bank too): a point label's ink is at most 14 units from its own point. For every crossing (a line or curve meeting
  an axis, two lines meeting, or O) other than one at the point itself, the label's centre is nearer its own point,
  and its ink is at least one character width (the ink width of “0”, about 9 units; 10 in the engine) further from
  the crossing than from its own point. The margin matters: the old “(3, 0)” was 12.4 units of ink from its own
  point and 13.0 from the crossing at (1, 0), so a bare “nearer” test passed it.
  - A label is tried in 16 directions: first with 2 units more than the usual sideways gap from every line, then
    with the usual gap. “(1, −4)” now stands clear of the dashed line.
  - **How the rule is read:** “no other line nearer than its own point” cannot hold for a point 1 unit from an
    axis. In `17-0pih24o`, any label beside the turning point (−2, 1) is nearer the x-axis than the point, at a unit
    of 30. So the engine and the tests apply the rule to crossings: the places a label could be mistaken for.
  - **Data changes to make room** (no number in any question changed):
    - the Ch 17 card's window is x −3 to 4 (it was −2 to 4; the room on the left lets the unit stay 30, so the spot
      beside (3, 0) is clear of the arrowhead and the figure stays narrow enough for 14 px labels at 320 px);
    - the Ch 11 C1 card sketch has A at (1, 2) and B at (5, 5) (the same slope; A was 1 unit from both axes);
    - `17-0pih24o` has the window x −5 to 1, y −1 to 9.
- **“Use the graph” grids: numbers stay on their ticks.** The 6 REQUIRED numbered grids have `read: true`.
  - The tick step is 1, and every whole number in the window is shown, centred on its tick, below the x-axis and
    left of the y-axis.
  - Each number has a 3.5-unit halo and is drawn after the curve or line.
  - Before, numbers next to a crossing were moved aside (“−1” above the axis in `17-0q1ok37`, “1” and “5” off their
    ticks in `17-018i56q`) or left out (y “3” in `11-1f3rd77`).
  - O is left out on these grids when it would come within a character of “−1”.
  - Other numbered grids keep the 5.9 rule: a number with no room is left out, never moved.
  - Short bits of grid line (6 units or less) left between labels are no longer drawn.
- **Curve labels keep the normal label gap:** at least 7 units from their own curve by the engine's estimate (5 or
  more on screen). In `17-0pih24o` the curve came 3.8 units from the “c”; it is now 6.1.

**New tests:**

- `figure_labels_ui.py`:
  - the point-label rule (ink at most 14 from its own point; centre nearer its own point than any other crossing, and
    ink at least a character further from it) for every grid figure, cards and bank included. It fails on the PR as
    first opened, on the Ch 17 card's “(3, 0)”;
  - curve labels at least 5 from their own curve;
  - on every read grid, each whole number present and centred on its tick (within 1 unit) on the normal side;
  - a curve or line may run behind a read-grid number only when the number is drawn after it;
  - a check that the 5 card grids are covered.
- `diagrams-step3b.test.js`:
  - `read` on exactly the “Use the graph” grids;
  - every whole number on its tick, on the normal side, with the halo, drawn after the curves;
  - every grid point label within 14 units (the engine's estimate) in all 42 grid figures;
  - no last-resort label anywhere.
- **Deliberate faults**, all caught:
  - The Node suite, besides the 13 faults of 5.10: a tick number moved 6 units off its tick, a number left out, the
    numbers drawn under the curve, a point label moved 40 units, and a point label in the last-resort spot.
  - `figure_labels_ui.py`: the label moved 40 units, the tick number moved, the numbers drawn under the curve, and
    the curve labels placed as first built (gap 4.5 in `17-0y2vbt8`), and the PR as first opened (the card's
    “(3, 0)”).

### 5.12 Step 4 as built: solids and composite shapes (Ch 16)

**Scope (owner's brief, 2026-12-09):** the 18 solid questions of section 1 (16 in Ch 16, `1-05c3a3n` in Ch 1, `2-17akyuh`
in Ch 2, REQUIRED), the 3 composite 2D shapes of Ch 16 (`16-08vbeb3` REQUIRED, `16-1f9k7jj`, `16-17jp8x4`) and the two
Ch 16 Summary cards. Composite shapes were step 6 in 4.1; they come here, and the area models stay for later (5.2).

**Format**

```js
// a solid: kind cube | box | triprism | cyl | cone | sphere | hemicyl, or pair (two solids and an arrow)
fig: { t: "solid", need: "H", kind: "cone", r: { l: "5 cm", v: 5 }, h: { l: "12 cm", v: 12 }, s: { l: "s" } }
//   cube: a; box: w (front), d (depth), h (height); triprism: b (base), h (triangle height), len; cyl, hemicyl: r, h;
//   cone: r, h (dashed, only when given), s (slant edge); sphere: r. Options: shade: "curved" (cylinder), rdir: "left"
//   (radius to the left), stick: { l: "?" } (the 2-17akyuh diagonal), note: "V = 72π cm³", water: { l: "d" } (a box as a
//   tank, the depth on a dimension line), area: { l: "A" } and shade: true (card prism), small, cap, desc, alt, scale.
fig: { t: "solid", kind: "pair", items: [ { kind: "sphere", r: { … } }, { kind: "cyl", r: { … }, h: { l: "h" } } ] }
//   in a pair an item may have zoom (drawn that many times larger; the pair is then not to scale), and a cone hon (its
//   height label written on the dashed height, from that fraction of it up; PR #19 review)
// a composite shape: kind semi (rectangle with a semicircle on the right end, or on: "top"), hole (shaded rectangle with a
// circle cut out), hex (regular hexagon), split (card: an L-shape split in two)
fig: { t: "comp", need: "R", kind: "semi", w: { l: "12 cm", v: 12 }, h: { l: "5 cm", v: 5 } }
```

**One projection for every solid:** a true orthographic view from 25° round and from above, with sin(elevation) = 0.4,
so every horizontal circle is an ellipse 0.4 times as tall as it is wide, and every box, prism and cylinder is drawn the
same way. Hidden edges come from the faces: a face is seen when its outward normal points towards the viewer, and an edge
next to no seen face is dashed (on a box, the three edges at the back bottom-left corner). Cylinders: the top ellipse
whole; the bottom ellipse solid at the front and dashed at the back. Cones: the slant sides touch the base ellipse where
sin t = (ellipse height) / (cone height); the base arc in front of those points is solid, the arc behind them dashed.
Sphere: an outline circle, the equator solid at the front and dashed at the back. Hemisphere on a cylinder: the join
ellipse dashed at the back (hidden by the dome).

**Marks**

- Radius: a line from the centre of the top (cylinder) or base (cone; it ends where the slant side touches the base, so
  height, radius and slant height make the right-angled triangle), with a dot at the centre and the label beside it.
- Height: a dashed perpendicular inside a cone, with a right-angle mark, only when the question gives the height; a
  dimension line with end ticks beside a cylinder or prism. Slant height: beside the slant edge.
- The unknown: the question's own letter or “?”, in the accent colour (s on `16-0lpipgk`, r on `16-1tu0954`, h on
  `16-14kfffc`, d on `16-14o3ouw`, “?” on the `2-17akyuh` stick). Nothing else is in the accent colour, and the cards'
  r, h and A are plain (decision 6, 5.1).
- `16-04f3ume`: the curved surface lightly shaded. `16-1f9k7jj`: the lawn shaded, the hole white (even-odd fill).
  `16-17jp8x4`: six equal sides, one tick each, no line inside. `16-08vbeb3`: the rectangle–semicircle join dashed.
- Two-object figures (`16-14kfffc`, `16-14o3ouw`): the two solids side by side, an arrow between them, the water shaded
  in the tank and its depth d on a dimension line.

**Labels.** Every label is copied from the question or card text. In three questions the text gives bare numbers with
one unit at the end (“5×4×3 cm”, “radius 5, height 8 cm”, “radius 3, height 4 cm”); their labels are the bare numbers and
the alt text starts “All lengths in cm.” A label is placed beside the middle part of its own line (t = 0.5, 0.42, 0.58,
…, both sides, gaps 5, 8, 12) at the first spot that is clear of every stroke and label and nearer its own line than any
other stroke, curves and dashed lines included (first 1.5 times as near and 8 units nearer, then 3 units nearer). If no
spot works, the label goes just outside with a short pointer from the middle of its line (up to 86 units out), never in
line with its own line. **A pointer crosses no other stroke** (outline, slant edge, rim, dashed edge; owner, PR #19
review). The one exception, chosen by the owner: a radius label's pointer may cross the curves round the radius (the rim,
the equator, a circle outline) when the radius is inside a closed rim too small for the label; never a straight edge.
Radius pointers (that exception): both “3 cm” in `16-14kfffc`, “9 cm” in `16-14o3ouw`, “3 m” in `16-1f9k7jj`, and “r” on
the small card cylinder, sphere and cone. Other pointers, crossing nothing: “15 cm” on the `16-14o3ouw` tank and A₁ on
the C1 card. No label needs the last-resort spot (`data-fb`).

**A label on its line** (PR #19 review). A pointer out of a cone crosses its slant edge, so in `16-14o3ouw` the height
label “20 cm” is written on the dashed height (`hon`), the dashes broken round it, at the first spot from 0.45 of the
height upwards that is 10 units clear of every other stroke; the cone is drawn twice as large and the tank 0.6 times
(`zoom`, in a “Not to scale” pair), so the label sits well inside the cone. Before, “20 cm” sat outside the right slant
edge with a pointer across it and read as the slant height.

**Size.** One solid at most 280 units wide (labels 16.3 px at 320 px), a pair at most 320 (about 16 px), the small card
figures 150, composite shapes 255. Drawn to scale from the given values. **“Not to scale”** on 5 figures:
`16-1raevxf` (30 cm deep against a 1.5 m radius: drawn 0.6 of the radius deep, a readable shape as the owner asked), `16-1tu0954` (the
radius is the unknown), `16-14kfffc` (the cylinder's height is the unknown), `16-14o3ouw` (the tank's height is not given
and the water depth is the unknown), `1-05c3a3n` (algebra only).

**Wording:** `2-17akyuh` now reads “… Find the length of the longest straight stick (dashed) that fits inside, correct to
1 decimal place.” (4.3). The old text is its `idq`, so the ID and saved progress are unchanged; every number is kept. No
other question text changed.

**Cards.**
- C1 “Area of composite shapes” (concept REQUIRED): an L-shape split by a dashed line into A₁ and A₂ (“Add the parts”) and
  a shaded rectangle with a hole A₂ (“Subtract the hole”), where A₁ names the whole rectangle: outside its top-left corner,
  with a short pointer to the outline, never inside the shading (PR #19 review: inside, it read as “A₁ = shaded area”). The
  card text gains one line naming both: “A = A₁ + A₂” and “shaded area = A₁ − A₂, where A₁ is the whole rectangle and A₂
  is the hole.”; the alt text says the same. Worked example (HELPFUL): rectangle 8 × 5 with a semicircle of radius 4 on the 8 side; the
  example's first line now says “on the 8 side”.
- C2 “Surface area & volume of solids” (HELPFUL): a prism (the triangular end face shaded and labelled A, the length h,
  for V = Ah), a cylinder (r, h), a sphere (r) and a cone (r, h), captioned; worked example: cylinder r = 3, h = 10 to
  scale. No card title changed, so the assessment bank's concept tags still match.

**Generated questions.** 14 of the 21 come from `tests/sympy_new_bank.py`. Their `fig` (and the `2-17akyuh` `idq`) is
in that script, and `python sympy_new_bank.py --write` writes them into `EXTRA_QUESTIONS` in place; `sympy_check.py` fails
if the two differ. The other 7 are original Ch 16 questions, edited in `CHAPTERS` as before.

**Tests:** `diagrams-step4.test.js` (Node), `diagrams_step4_ui.py` (browser) and the step 4 check in
`figure_labels_ui.py` (every dimension label nearer its own line than any other stroke, measured on the real strokes). The
Node suite fails, each for the right reason, on 12 deliberate faults: the answer in a label, a radius label moved to the
height line, a hidden edge drawn solid, the hexagon's six triangles drawn, a missing alt text, the `2-17akyuh` stick
labelled with its length, an unknown not in the accent colour, a cylinder's back arc drawn solid, a label not from the
question, and (PR #19 review and approval) the `16-14o3ouw` pointer drawn across the slant edge, the C1 card's A₁ back
inside the shading, and the `16-14kfffc` cylinder's radius pointer drawn across the height dimension line (a radius
pointer may cross curves, never a straight line). Both suites check that no pointer crosses another stroke (the radius exception above); both fail on the PR as
first opened (`16-14o3ouw`, and the Node suite also on the C1 card). `figure_labels_ui.py` fails when the label placer ignores the “nearer its own line” rule (“12 cm” in
`16-0lpipgk` ends up nearer the cone's dashed back arc), a stroke the earlier lines-only check did not measure.

**Font check (report only).** `figure_labels_ui.py --font Arial` draws every label in Arial: no problem in any step 4
figure; 6 problems in 6 step 3b “Use the graph” grids (`11-0hqurv7`, `11-0lyct16`, `11-1f3rd77`, `17-018i56q`,
`17-0q1ok37`, `17-19nysdo`), each the top y-axis number touching a thin line (`path.fa`). Listed under “later” in 5.2.

**Year 10 PR 3 (2026-12-22): the `pyramid` solid and the box and cube diagonal.** `kind: "pyramid"`: `w`, `d`, `h` (square or rectangular base, apex
above the middle of the base, hidden base edges dashed, dashed height with a right-angle mark; a height over 1.2 times the larger base side is drawn
at 1.2 times and the figure says "Not to scale"; with no `h` the height is 0.9 times and "Not to scale"). Options: `edge` (a slant-edge label on the right-hand outline edge) and `faceang`
(the angle between a sloping face and the base, an arc at the foot of a dashed centre-to-edge-midpoint line). The box and cube get `diag` (a dashed space diagonal, optionally
labelled; for a cube the mirror corner pair is used, because in this projection the plain diagonal runs along the edges), `base` (the dashed base diagonal) and `ang` (an arc and its
label where the diagonals meet). The height label falls back to a dimension line on the left when a pyramid is too narrow to carry it. Every other solid is drawn byte for byte as before
(tests/y10-figures.test.js). Known limits: composite solids, bearings and 3D towers have no figure.

### 5.13 Stage 3 coordinate grids (Phase 3b-2, owner decision 2026-12-14)

The sketch rule (5.9) asks for a sketch when the answer is a coordinate. Stage 3 units 12 and 13 (coordinates in the
first quadrant and in all four quadrants) teach reading a point's coordinates off a grid, which a sketch cannot show.
The repo owner chose a Stage 3 exception, like the "Use the graph" rule (5.10):

- **In s3 only**, a question that says "Use the grid" and asks for a point's coordinates, one coordinate, the point at
  given coordinates, or a count of points has a numbered grid: `t: "grid"`, `read: true` (every whole number on its
  tick, with its halo), `need: "R"` (REQUIRED).
- Every point is labelled with **its letter only**, never its coordinates; the alt text lists the range and the point
  letters. A question that names a point (which point is at (6, 3)?) may have that letter as its answer: the letters
  are data, like the labels of a multiple-choice figure.
- The four-quadrant grids run from −4 to 4 on both axes (30 units a step), so the tick numbers keep clear of each other
  and of O; every point is at least one unit from both axes.
- Year 9 and s4 keep the sketch rule unchanged. `tests/sympy_s3_bank.py` and `tests/s3-bank.test.js` check that every
  s3 grid is a REQUIRED "Use the grid" figure with letter-only labels; a grid point labelled with its coordinates is
  a deliberate fault in both.
- **Label check.** `figure_labels_ui.py` measures every s3 figure in the page's font and in DejaVu Sans. In DejaVu Sans
  a two-character tick number ("−3") is about 4 units wider than the engine's estimate, so a light grid line cut round
  it ends under the number's 3.5-unit halo (about 1.9 units from the ink). The tick numbers are drawn after the grid
  lines, so the halo covers that end. For s3 only (`MEASURE_S3`), a light grid line drawn before a tick number must stay
  at least 1 unit clear of its ink; every other line keeps the full halo, and Year 9, s4 and s2 are measured as before.

### 5.14 Year 9 additions (feature/y9-additions, PR #47)

59 new Practice questions and 12 new Summary cards for Year 9 (list: `docs/new-questions-review.md`, last section). 17 of the
questions have a figure of a type the engine already had; no new figure type and no card figure.

| Figure | Questions |
|---|---|
| Venn diagram, 2 circles (REQUIRED) | 12-0kq0fwk, 12-1xxpfgu (Music, Sport), 12-1ia2dtx (Soccer, Tennis; the overlap is "?") |
| Two-way table (REQUIRED) | 12-09h4ysa, 12-0xgb089 |
| Frequency table (REQUIRED) | 19-06yvb5g, 19-14adq4h, 19-0f9nzgf (grouped data); 3-1rir0i4, 3-1ovizuy (tax rates, `compact`); 19-0a3m8yr (back-to-back stem-and-leaf, `compact`) |
| Line graph (REQUIRED) | 18-1fvycz1, 18-1ni3v7n (a car's distance from home) |
| Numbered grid, two lines (REQUIRED, "Use the graph") | 14-0lar56i (`y = x + 1` and `y = −x + 5`; the answer is a number, so 5.10 allows the numbered grid) |
| Solids (HELPFUL) | 16-12thr6a (triangular prism), 16-1jugmbq and 16-1qo10ez (cylinders) |

- The three compact tables are the only Year 9 tables with `compact: true` (`tests/table-render.test.js`, `tests/table_fit_ui.py`).
- **One engine change:** a Venn set-name label that contains a descender letter (g, j, p, q, y) sits 4 units higher. With
  "Sport" the circle's top ran through the p (`tests/figure_labels_ui.py`). Every Venn figure whose names have no
  descender is drawn byte for byte as before (`tests/y9-additions.test.js`; owner decision for this PR).
- The stem-and-leaf table is a frequency-table figure with three columns (Class A leaves, Stem, Class B leaves), not a
  `stemleaf` figure (that type has one set of leaves).
- **Known limits.** The ability test (`ASSESSMENT`) does not cover the new topics yet. Inequalities on a number line and
  drawn histograms need new figure features and are not in this set.

### 5.15 Exponential and log curves on the grid figure (Year 10 PR 4 "y10-exp-log", owner decision 2026-12-22)

- **What.** The grid figure (`t: "grid"`) draws two more curve kinds: `{fn: "exp", a, k}` is y = k·a^x (a > 1, k > 0, k optional = 1) and `{fn: "log", a, h}` is y = log_a(x − h)
  (a > 1, h optional = 0). Both rise from left to right. They are drawn as a fine polyline (at least 80 points), clipped to the window at the exact value
  (the end is on the window's edge), registered with the label and crossing code like a parabola's pieces, and carry `data-curve="exp a k h"` or `"log a k h"`.
  The parabola and line code is not changed: every other grid figure is byte for byte as before (tests/y10-curves.test.js).
- **Rules.** Used only on a numbered "Use the graph" grid (`read: true`, `need: "R"`), never labelled, and the figure never draws a value the question asks for: the asymptote of the log curve is not drawn
  (question 59 asks for h). Bad input (a ≤ 1, k ≤ 0, no curve in the window) draws no curve and no error. The alt text names the kind of curve ("an exponential curve that rises from left to right, always above the x-axis…",
  "a logarithmic curve…") and gives no value.
- **The 4 figures** (Unit 9 questions 17 and 26, Unit 14 questions 51 and 59): y = 3^x (x −2 to 2, y 0 to 9), y = 3 × 2^x (x −3 to 2, y 0 to 8), y = log₂ x (x 0 to 7, y −3 to 3), y = log₂ (x − 3) (x 0 to 7, y −3 to 3).
  The windows start at 0 or −2/−3, not −1, so the "−1" labels of the two axes do not print over each other near the origin; all 4 draw at 30 px per unit (tests/y10-curves.test.js).
  Checked at 320 px, iPhone, iPad and laptop, light and dark (tests/y10_ui.py).

### 5.16 Hyperbolas and shaded regions on the grid figure (Year 10 PR 5 "y10-curves-chance", owner decision 2026-12-23)

- **What.** The grid figure (`t: "grid"`) draws two more things. `curves: [{fn: "hyp", a, h, k}]` is the rectangular hyperbola y = a/(x − h) + k (a not 0; h and k optional = 0): two branches, each a fine
  polyline (at least 80 points) clipped to the window at its exact ends, never labelled, `data-curve="hyp a h k"`. `shade: [{eq, side}]` is a list of half-planes, `side` "above" or "below" the line `eq` (a line `y = mx + c`);
  the region drawn is where all of them overlap, clipped to the window (`class="fsh" data-region="1"`, under the grid lines). The boundary lines are the figure's own `lines` (`dash: true` draws a dashed line for a strict inequality).
- **Rules.** Only on a numbered "Use the graph" read grid, 30 px per unit. The alt text names the figure ("a hyperbola with two separate branches, one at the upper right and one at the lower left"; "a dashed straight line across the grid; the region below the line is shaded";
  "a circle" for a circle on a diameter whose ends are not drawn) and never gives a, h, k or an inequality sign. Bad input (a = 0 or no a, a shade equation that is not a line) draws no curve and no region, and no error.
  The code for lines, parabolas, exponential and log curves, points and circles is unchanged: every other grid figure is byte for byte as on main (tests/y10-regions.test.js).
- **The 5 figures** (Unit 11): 9 y = a/x (window x and y −4 to 4); 12 a circle on the diameter PQ (x −3 to 5, y −2 to 6); 20 below the dashed line y = x + 1 (x and y −4 to 4); 27 above y = x and below x + y = 4, both solid (x −3 to 5, y −2 to 6);
  32 y = a/x + k with the dashed asymptote y = 1 (x −4 to 4, y −3 to 5). The other 6 figures of the PR (two-way table, 2 trees, 2 Venn diagrams, a line graph) use existing figure types.
