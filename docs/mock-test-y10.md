# Year 10 mock test (PR 8b, phase "y10-mock")

Owner-approved on 2026-12-25. This is the last PR of the Year 10 plan (docs/courses-design.md 6.11). It adds a mock test to the Year 10 course
(`mock: 'y10'`). The OC mock test of Phase 4a (`mock: true`, s3 only, docs/mock-test-4a.md) is unchanged.

## 1. Format

- Three fixed mock tests, **A, B and C**. Each has **2 papers** (Paper 1 and Paper 2), so 6 papers: A1, A2, B1, B2, C1, C2.
- Each paper has **15 typed questions** and **30 minutes** (wall clock), or **untimed**. In a paper: 3 A, 5 B, 4 C and 3 D questions, in that order.
- 90 new questions in all, in `content/y10-mock.js`. One question has a figure (A2 question 5, a nested-triangle figure).
- Typed answers only (no multiple choice). Only the final answer is typed and marked. A calculator is allowed.
- **Paper 1, Algebra and functions:** units 2, 3, 4, 5, 7, 9, 11, 14, 17, 20.
  **Paper 2, Geometry, trigonometry, chance and data:** units 1, 6, 8, 12, 15, 16, 18, 19. Each unit appears once or twice in its paper.
- Extension units (108, 113, 117, 120) are never in a mock test.

## 2. Rules

- The intro lists the units of the paper that are not marked Done, and says so if the paper was done before (the questions are the same each time).
- During the paper: no hints and no marking. The student can go back, change an answer, flag a question and jump with the 15-box grid.
- Submit asks first and says how many questions are blank. At 5 minutes left a warning shows. At 0 the paper is submitted with the answers typed so far.
- After the paper: the score out of 15 (a blank counts as wrong), the right answers by unit and by level, a "Study unit" button for every unit with a mistake,
  and the working of the wrong and blank questions only. Marking is the same `isCorrect` as Practice. The student cannot dispute a mark in the mock test.
- Test answers never go into Review mistakes, scores, Mark Done, Today or the daily goal.
- While a paper is in progress, the study pages, the ability test, course switching and the Parent view wait (the same rule as the OC mock test).

## 3. Saved results (`mockTests`, course field of `users/{uid}/courses/y10`)

`mockTests` is the course field of the OC mock test, so no rules or index change. A Year 10 result has a **`paper`** field ('A1' to 'C2'); an OC result never has one.
`cleanMockOne` chooses the shape from this field, **not from the open course**, because sync cleans every course's data while another course is open.
`ocTests()` and `ymTests()` separate the two kinds.

| Field | Type |
|---|---|
| `id` | `mk-<time base 36>-<6 random>` |
| `paper` | `A1`, `A2`, `B1`, `B2`, `C1` or `C2` |
| `startedAt`, `finishedAt` | ISO times |
| `mode` | `timed` or `untimed` |
| `secondsUsed` | whole seconds (timed at most 1800) |
| `autoSubmitted` | true when the time ran out |
| `qids` | 15 question IDs, paper order, `y10M<paper>-<7 characters>` |
| `answers` | 15 texts as typed, at most 80 characters each, `''` for not answered |
| `marks` | 15 true or false, the marks of the day (a blank is always false) |
| `flagsCount` | 0 to 15 |
| `score` | always the number of true marks |

Merge, cap (newest 100) and cleaning are those of `cleanMock` and `mergeMock`. Typed answers are always escaped when shown.

## 4. The paper in progress

On this device only, `localStorage` `mockRun:y10:<uid or 'local'>`, saved after every key, flag and move, cleaned on read, never in the cloud:
`{id, paper, startedAt, mode, endsAt (timed), qids, answers, flags, i}`. Another user who signs in on the same device does not see it.
If the time runs out while the page is closed, the paper is submitted on return with the saved answers, finished at the end time (30:00 used, `autoSubmitted: true`).
If the time ran out and the bank cannot load, the answers stay saved and the app tries again every 15 seconds.

## 5. The bank file

`content/y10-mock.js` is written only by `python tests/sympy_y10_mock.py --write`, which also writes the `YM_BANK` version in `index.html`
(the first 10 hex of the file's sha256) and `docs/y10-mock-review.md`. Every answer is recomputed with sympy; every alt and approved form is parsed back.
It is loaded only when a paper is started, resumed or reviewed (never on the home page or the intro). If it cannot load, a message shows and nothing starts.
Question IDs are `y10M<paper>-` plus `hashId("y10M|<paper>|" + (idq or q))`. The questions are not in Practice, Review mistakes or the gallery.

## 6. Owner decisions (2026-12-25)

1. Two papers of 30 minutes with 15 questions each, 3 A, 5 B, 4 C and 3 D.
2. Three fixed mock tests, not random papers.
3. Typed answers, calculator allowed.
4. Extension units are not in the mock test.
5. Results do not count toward Today or the daily goal, and do not go into Review mistakes.

## 7. Known limits

- The 30 minutes are an estimate.
- Only the final answer is marked, and the student cannot dispute a mark in the mock test.
- The second time a paper is done, the score tells less (the questions are the same).
- A device that still has an old version of the page open does not know Year 10 mock tests and can remove their results when it syncs. Reload the app on every device after the release.
