# Phase 2b-5: the timeline (engine only)

Branch `feature/figures-2b5`. One new figure type for `renderFig` in `index.html`: a horizontal timeline, for history
dates, days and times of day in Stages 2 and 3. This follows Phase 2b-1 to 2b-4 (`docs/figures-2b.md`,
`docs/figures-2b2.md`, `docs/figures-2b3.md`, `docs/figures-2b4.md`) and keeps all their shared rules. **This PR changes
no question.** The Year 9 ID snapshot, the s4, s2 and s3 versions, `content/*.js`, the Year 9 pixel check and the marking
diff are unchanged. The timelines are shown only in the test-only fixture course `tests/fixtures/fx-figures-2b5.js`
(`fxj`). That course is added to `COURSES` by the tests, never by `index.html`.

## 1. Rules shared with the other 2b types

These are the earlier 2b rules, not repeated in full: inline SVG with `role="img"`, an `aria-label` and a `<title>`;
labels 16 units and scale numbers 15; wide-font layout (`F2_WIDE`: labels laid out for 1.3 times their estimated width,
1.2 for digits alone); texts at least 8 units apart; everything inside the viewBox; works at 320 px in light and dark
with colours from the existing palette; drawn to scale; REQUIRED or HELPFUL through `need`. As in 2b-4:

- **A reading is data; a computed amount is not.** The time of an event read off the line is what the student reads,
  so the alt text gives it. A time between two events, a time before or after one, or an order worked out is never in
  the figure or its alt text.
- **Bad input draws nothing.** `f2tlOk` checks the data and the layout. A timeline that breaks a rule, or whose labels
  cannot be laid out under the rules below, is not drawn, and `tests/figures-2b5.test.js` names the rule.
- **Every existing figure is unchanged.** All 501 figures of Year 9 (questions and cards), the bank, Stage 4, Stage 2,
  Stage 3 and the fixture courses `fxf`, `fxg`, `fxh` and `fxi` are drawn byte for byte as main draws them, with the
  same alt text, in the Year 9 layout and in a course's wide-font layout.

## 2. Fields

```js
fig: { t: "timeline", need: "R", from: 1900, to: 2000, step: 10, every: 20, unit: "Year",
       events: [{ at: 1930, l: "Bridge opened" }, { at: 1955, l: "?" }] }
```

- `from`, `to`: plain numbers (years, days, hours: 9 to 15 for a school day, 13 being 1 pm), `from < to`.
- `step`: the tick step. It divides `to − from` into 2 to 60 steps. Ticks are at `from`, `from + step`, … `to`.
- `every` (optional, default `step`): the numbering step, a multiple of `step` and no more than `to − from`. Numbers
  are at `from`, `from + every`, …
- `unit` (optional): a short word (16 characters at most), written under the right end of the line, e.g. "Year",
  "Hour", "Day".
- `events`: 1 to 6, each `{ at, l }`. `at` is a number from `from` to `to`, and may fall between ticks (e.g. 1965 on a
  line with a tick every 10). `l` is a short label (20 characters at most), or `"?"` for the event to find (at most
  one). Two dots are at least 9 units apart.
- `pos: true` (optional, on the `"?"` event only, and only when it is on a tick): the alt text may say which mark the
  `?` is on. Use it only when the question does **not** ask for the `?`'s time. Without it, the alt text says only that
  the `?` is on the line.

## 3. Layout

- **Scale.** The line is 264 units from `from` to `to` (a little more than the number line's 268, so the arrowhead fits
  the same width). It runs from 10 units left of `from` to 24 units right of `to`, with an arrowhead (a 7-unit chevron)
  at the right end only: time goes on.
- **Ticks.** A tick at every step, 6 units above and below the line, evenly spaced.
- **Numbers.** Under the ticks they belong to, centred, 10 units below the line. The asked `every` is kept when every two
  neighbouring numbers are at least 8 units apart in a wide font. Otherwise the engine takes the first of 2, 4, 5, 10,
  20, 25, 50 or 100 times it that fits. For example, 1900–2020 asked every 10 is numbered every 40 (1900, 1940, 1980,
  2020): every 10 and every 20 would put four-digit years closer than 8 units. The alt text gives the step used.
- **Unit.** Under the right end, below the numbers, right-aligned with the arrow's tip.
- **Events.** A dot (radius 4.5) on the line at `at`, and a straight vertical leader from the dot up or down to the
  label. The leader stops 5 units short of the label's ink, so it never runs into the label (its 2-unit halo, the
  stroke and a wider font). A `"?"` is bold, in the colour of every unknown in a figure (`fu`, `--fig-u`).
- **Levels.** Two levels above the line (label centres at 24 and 50 units up) and two below (37 and 63 units down, under
  the numbers). In time order, the labels go above, below, above, … in turn. A label may slide sideways along its own
  leader (by a quarter of its width, or until the leader is 5 units from its end).
- **Rules every label keeps:** at least 8 units from every other label, every number and the unit; at least 4 units
  from the line, every tick, every dot and every other leader. Its own leader stays 3 units from every other text, so a
  label below the line is only possible where its leader passes between two numbers.
- **Search.** Each label's places are tried in order of preference: its own side on the first level, its own side on
  the second level, the other side on the first level, then the other side on the second level, each centred first,
  then slid. A depth-first search (at most 20 000 steps) finds the first choice for all labels that keeps every rule. A
  label that does not fit moves an earlier one on, rather than going straight to the other side. When there is no
  such choice, the timeline is not drawn.

## 4. Alt text

`A timeline from <from> to <to>, with marks every <step>, numbered every <every>.` Then, for each event in the order
given:

- `<l> is at <at>.` for a named event (its time is data the student reads);
- `An event marked ? is on the line.` for the `"?"`. Its time is never given, because the question usually asks for it;
- `An event marked ? is at the <n>th mark from the left.` only with `pos: true` (the question does not ask for the `?`'s
  time; the first mark is the one at `from`).

The alt text never gives a computed answer: no time between two events, no "before", "after", "apart" or "later", and
no order.

## 5. Decisions the brief did not settle

1. **Labels below the line need a gap between two numbers.** The numbers are under the line, so a label below the line
   has a leader that passes the number row. When the event is on or near a numbered tick, the leader would cross the
   number, so that label goes above (on the second level if needed). In the fixture most labels sit above. Every
   timeline has numbers under it, so this rule applies to all of them.
2. **A search, not one pass.** Placing labels one at a time in time order could not lay out five close events (fixture
   question 9). The search moves an earlier label (slides it, or lifts it to the second level) so a later one fits. The
   step limit keeps a timeline that cannot be laid out from taking long.
3. **The unit sits under the right end**, under the arrow's tip, like "cm" at the end of the ruler. In the middle it
   would block the leaders of labels below the line.
4. **Two dots at least 9 units apart** (one dot's width and a half). Closer dots would merge, and their leaders would
   touch.
5. **`pos` is opt-in.** The brief asks for the mark number only when the `?`'s position is not the answer. The figure
   cannot know the question, so the safe default never tells where the `?` is, and the question's author adds
   `pos: true` when it may be told.
6. **The `"?"` uses the unknown colour (`--fig-u`), not `--accent`.** Every unknown in every figure uses `fu`. It is a
   shade of the accent with more contrast against the card.
7. **Leader to label: 5 units.** The first draft left 2 units. In the browser the leader then ran into the label's
   2-unit halo, in the page's font above the line and in DejaVu Sans below it (`figure_labels_ui.py`).

## 6. As built: the fixture questions (`tests/fixtures/fx-figures-2b5.js`, course `fxj`)

Written by `node tests/make-fx-figures-2b5.js --write`, which computes every answer from the figure's data (times in
tenths, as whole numbers). `tests/figures-2b5.test.js` checks the file is up to date and works each answer out again
from the dots in the drawn SVG.

| # | ID | Level | Figure | Question | Answer |
|---|---|---|---|---|---|
| 1 | `fxj-00qs8de` | L1 | 1900–2000, marks every 10, numbered every 20; Bridge opened 1930 | In what year did the bridge open? | 1930 |
| 2 | `fxj-1sq8fjf` | L2 | 1900–2000, every 10 / 20; Farm 1920, Train line 1965 | The train line opened halfway between two marks. In what year? | 1965 |
| 3 | `fxj-15rzprp` | L2 | 1940–2020, every 10 / 20; School built 1950, New library 1985 | How many years after the school was built did the new library open? | 35 |
| 4 | `fxj-1vxocgf` | L1 | 1960–2000, every 5 / 10; Park 1975, Pool 1965, Shop 1990 | Which opened first: the park, the pool or the shop? | pool (or "the pool") |
| 5 | `fxj-0e4s62s` | L2 | 1900–2000, every 10 / 20; Bridge 1930, ? 1955 | ? happened 25 years after the bridge opened. In what year? | 1955 |
| 6 | `fxj-1nozwz8` | L1 | 1900–2000, every 5 / 20; Town hall 1935 | The marks are 5 years apart. In what year was the town hall built? | 1935 |
| 7 | `fxj-05so2ce` | L2 | 9–15 (Hour), every 0.5 / 1; Recess 10.5, Lunch 13, Sport 14.5 | How many hours from the start of recess to the start of lunch? | 2.5 |
| 8 | `fxj-0q2ev0d` | L3 MC | 1800–1900, every 10 / 20; Gold found 1855, Railway 1880 | How many years after gold was found did the railway arrive? | D (25) |
| 9 | `fxj-0b5m2vg` | L3 MC | 2000–2020, every 1 / 5; Phone 2007, Tablet 2010, Robot 2012, Watch 2015, Camera 2009 | Which list puts the five events in order, earliest first? | B (Phone, Camera, Tablet, Robot, Watch) |
| 10 | `fxj-0oc7iff` | L3 MC | 1900–2000, every 5 / 20; Museum 1975, ? 1960 | The festival marked ? started 15 years before the museum opened. In what year? | C (1960) |
| 11 | `fxj-1tqlufn` | L2 | 1950–2010, every 10 / 20; ? 1970 (`pos`), Pool 1995 | The club began in the year marked ?. How many years later did the pool open? | 25 |

Multiple-choice options (wrong ones from real mistakes): 8 is 30 (read 1855 as 1850), 20 (read it as 1860), 1880 (the
railway's year), **25**, 5 (counted marks, not years); 9 is the reverse order, **the right order**, the two earliest
swapped, the middle two swapped, and the order the labels are listed in; 10 is 1990 (added 15), 1975 (the museum's
year), **1960**, 1965 (2 marks back), 1955 (4 marks back). Question 4 uses `kind: "word"`.

In questions 5 and 10 the `?` is drawn at its true place, so a student can check the clue against the line. The alt
text says only that the `?` is on the line. In question 11 the `?`'s time is not the answer, so its alt text says it is
at the 3rd mark from the left.

Layout in the fixture: 22 labels above on the first level, 1 on the second level above (question 9,
"Camera"), 2 below (question 4 "Park", question 9 "Robot"). The edge cases in the test add more of each.

## 7. Tests

- `tests/figures-2b5.test.js` (node):
  - each fixture timeline drawn to its data: the line from −10 to the arrow's tip, with the arrowhead at the right
    end; a tick at every step, evenly spaced and in place; the numbers at every `every` from `from`, centred under
    their ticks, at least 8 units apart, and the asked step kept whenever it fits; the unit under the line; each dot
    on its time (0.05 units); each leader straight from its dot, ending 4 to 6 units from its label's ink; each label
    over or under its leader, on one of the four levels, 8 units from every text, 4 from the line, the ticks, the dots
    and the other leaders, and no leader within 3 units of another text; the `?` in the unknown colour;
  - every text inside the viewBox;
  - the alt text: the first sentence exactly, each named event's time, the `?` "on the line" (or its mark with `pos`),
    nothing worked out ("apart", "after", "before", "later", "between"), and never the question's computed answer;
  - 7 edge cases (the numbering step chosen by the engine, six events, events at both ends, 30 days, a `?` with its
    mark told, years between ticks over 400 years, quarter hours), and labels above, on the second level and below;
  - 19 bad inputs, nothing drawn;
  - the fixture up to date, every question different, each answer worked out again from the dots in the drawn SVG,
    every typed answer marked right;
  - every existing figure (501) byte for byte as main draws it, with its alt text, in both layouts;
  - 17 deliberate faults, each caught (ticks 1% apart, a dot 3 units off, no arrowhead, numbers touching, a larger
    step than needed, labels 2 units apart, no second level, labels on the numbers, a leader through a number, a leader
    10 units short, a leader into its label, the unit on the numbers, the `?`'s time in the alt text, the years
    between two events in the alt text, the `?` not in the unknown colour, a clock 1 unit larger, a ruler's numbers 1
    unit lower).
- `tests/figures_2b5_ui.py` (browser): the fixture course on 320 px, iPhone, iPad and laptop, light and dark; every
  figure with an alt text inside its card; the ticks at least 3 px apart and each dot at least 6 px across on the
  screen; with the browser's own font, every text inside its figure and 4 units from every other text, and no label on
  a line, a tick, a dot or a leader; at 320 px no figure text smaller than the smallest Year 9 figure text; the `?` in
  `--fig-u`, the dots against the card (contrast at least 3); "Show diagrams" off keeps every REQUIRED figure; no
  sideways scroll, no page or console errors. Screenshots of every figure at 320 px, light and dark, go to
  `tests/output/figures-2b5/` and are not committed.
- `tests/figure_labels_ui.py` measures every `fxj` figure with the label rules, in the page's font and in DejaVu Sans.
- With `--live`, both suites run as origin/main has them. Before this PR is merged, main has no copy, so the branch's
  copy runs and prints "nothing to check".
