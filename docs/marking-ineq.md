# Marking of compound inequalities (PR #49, "y10-quadratics")

Owner approved 2026-12-20. Code: `ineqMatch` (and `ineqParse`, `ineqNum`, `ineqEnd`, `ivInter`, `ivUnion`) in `index.html`, called
last in `markTyped`. Tests: `tests/marking-ineq.test.js`.

## The rule

- **When it applies.** Only when the question's stored answer (or one of its alts) is a *compound* inequality in one letter: two
  parts joined by "or" (`x≤−4 or x≥5`), or a double inequality (`−7<x<4`). A single inequality (`x≤−2`, `c>9`) and every other
  kind of answer is marked exactly as before.
- **How a reply is read.** As a set of intervals in one letter. Parts split on "or" and "," are joined (union); parts joined by
  "and" overlap (intersection); a double inequality may be written either way round (`−7<x<4` or `4>x>−7`); a part may have the
  letter on either side (`−4≥x` is `x≤−4`); `<=` and `>=` are `≤` and `≥`; case and spaces do not matter.
- **End points.** Two end points are equal by value when both are numbers or fractions (`−3/2` = `−1.5` = `−1.50`), otherwise
  by the marker's normalised text (`2−√5` = `2-√5`). A decimal is not accepted for a surd. Strict and non-strict ends must match:
  `x<−4 or x>5` stays wrong for `x≤−4 or x≥5`.
- **Right only when the sets are equal and the letter is the same.** `x>−7 or x<4` (every number) is wrong for `−7<x<4`; `y<4 and
  y>−7` is wrong for `x`; a reply with anything else in it, or one that cannot be read, is left to today's marking (wrong).
- **It only turns a wrong into a right.** It runs after every other check has said no. Year 9 marking does not change
  (`node tests/marking-diff.test.js`, no change; Year 9 has only single inequalities); s2, s3, s4 and oc are unchanged.

## Examples (question numbers are those of the PR's data)

Right: 50 `x≤−4, x≥5`, `−4≥x or x≥5`, `x ≥ 5 , x ≤ -4`; 51 `x<4 and x>−7`, `x < 4 and x > -7`; 62 `x≤2 and x≥−3/2`,
`2>=x>=-1.5`; 65 `k<4 and k>-4`; 66 `x>2-√5 and x<2+√5`.

Stay wrong: 50 `x<−4 or x>5`, `−4≤x≤5`, `x≤−4 and x≥5`; 51 `x>−7 or x<4`, `−7≤x≤4`, `x<4`, `y<4 and y>−7`; 62 `−3/2<x<2`, `x≤2`;
66 `2−√5≤x≤2+√5`, `x<2+√5`.

## Scope

The rule is in the shared `markAnswer`, so it applies to every course, but only to a question whose answer is a compound
inequality. Only Year 10 has any (7 questions: 6 from PR 2 and question 25 of PR 4, whose alt `4<x<5` is a double inequality); `tests/marking-ineq.test.js` checks that no other course has one, and that every
typed question of every course (33 000 forms) is marked as on the base ref except for those.

## Known limit (found in review, not fixed here)

`−4 < m < 4` typed with spaces and a plain hyphen is marked wrong, probably because "m" is read as metres. Year 10 Ch 4 and Ch 11 use
`m` for gradient, so it goes on the later list.
