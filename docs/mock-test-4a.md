# OC mock test engine — Phase 4a (Years 5–6 only)

Branch `feature/oc-mock-4a`. A 35-question multiple-choice (A–E) mock test, offered only in a course with `mock: true`
in `COURSES` (s3, Years 5–6). Year 9, s2 and s4 are unchanged. No course content changes (`content/s2.js`, `s3.js`,
`s4.js` and their versions are byte-identical), and `firestore.rules` and `firestore.indexes.json` are not changed.

## 1. The repo owner's decisions

| Topic | Decision |
|---|---|
| Sources | 4a: every question comes from s3 L3 (144 questions, all multiple choice). The mix is one object, `MOCK_BLUEPRINT`, so Phase 4b can add a second source ("oc", 20 of 35) without engine changes. From Phase 4b-1 (section 9): oc 7 + s3 L3 28. |
| Timer | Chosen for each attempt: "Timed (40 min)" or "Untimed". Timed uses the wall clock (an end time), as the ability test does. |
| Review | Only the wrong and unanswered questions, after the paper is submitted. No comparison with past attempts on the student's screen. |
| When | Any time; no waiting period between attempts. |
| Paper | A new random paper each time (section 2). |
| Daily goal | Mock test answers never count toward Today or the daily goal, and never go into Review mistakes, mastery or scores. |
| Storage | Option A: a new course field `mockTests` in `users/{uid}/courses/s3`, saved like `abilityTests` (section 4). |

## 2. The paper (`MOCK_BLUEPRINT`, `mkBuild` in `index.html`)

Phase 4a (one source; Phase 4b-1 changed `sources`, section 9):

```
{total: 35, minutes: 40, warnMinutes: 5, unitCap: 2, keyMin: 5, keyMax: 9, noRepeatPapers: 2,
 sources: [{id: 'course', level: 'L3', n: 35, strands: {'Number and algebra': 17, 'Measurement and space': 14,
                                                         'Statistics and probability': 4}}],
 relaxOrder: ['no-repeat', 'adjacency']}
```

- **Strands** (each unit's `strand`): Number and algebra 17, Measurement and space 14, Statistics and probability 4.
  The counts are per source, so 4b gives each source its own counts.
- **Unit cap:** at most 2 questions from one unit, across the whole paper.
- **Order:** random, and never two questions from the same unit next to each other.
- **No repeat:** no question from the last 2 papers. A paper counts as used once it is started, whether it was finished
  or discarded. The last 2 are taken by start time from the finished attempts (`mockTests`, from any device) and from
  the papers started on this device (`mockPapers:<course>:<uid or local>`, at most 5, discarded ones included).
- **Key spread:** each letter A–E is the answer key 5 to 9 times in the paper.
- **Options** are shown in their stored order (no shuffling), so the keys stay those that sympy checked.
- **Relaxing:** if the rules cannot all be met, they are relaxed in this order: (a) no-repeat (questions from the recent
  papers allowed, as few as possible), then (b) adjacency. The strand counts, the unit cap and the key spread are never
  relaxed: if they cannot be met there is no paper, and the student sees "Could not make a paper". The attempt records
  in `relaxed` each rule the paper actually breaks.
- **Seeded:** `mkBuild(blueprint, pool, recentIds, seed)` is pure. The same seed always gives the same paper.
- **How it works:** for each source and strand, the questions are shuffled and picked greedily under the unit cap. Then
  swaps within the same source and strand bring every letter into 5–9. Then the order is built so no two neighbours
  share a unit. Each step retries with new random numbers (40 tries at each relax level).
- **The paper is fixed:** each attempt stores its 35 question IDs in order, so its review always shows that exact paper.

With 144 questions, 6 per unit, no-repeat is never relaxed in normal use. Statistics and probability has 12 questions
in 2 units, and 2 papers use 8 of them, which leaves exactly 2 per unit for the 4 places.

## 3. The test

- **Home card** (s3 only, `#mockCard`): "OC mock test", "35 questions, multiple choice A–E, no calculator.", the buttons
  "Timed (40 min)" and "Untimed", and the last result if there is one ("Last: 24 / 35, timed, 15 Dec" with a "See the
  review" link). During a test the card shows "Resume test" and "Discard" instead. Discard asks first, and a discarded
  test is not stored in the results.
- **During the test:**
  - One question per screen, with its figure and its options as A–E buttons. Back and Next.
  - Any answer can be changed. A "Flag" toggle marks a question.
  - A 35-box grid shows answered (filled), flagged (⚑) and blank boxes, and jumps to any question.
  - Timed shows "Time left": at 5 minutes a warning (note and message), and at 0 the paper submits automatically.
    Untimed shows "Time used".
  - No hint, strategy, keypad, "Tip" line or right/wrong mark is ever on screen.
- **Submit:** if any question is blank, "N questions are not answered. Submit anyway?" (Submit / Keep going).
- **Leaving:** "Leave for now" or Home leaves the test open. A timed test's clock keeps running. Home, Me and its
  settings, Resume test and Discard stay available.
- **Blocked during a test** (timed or untimed): course switching, the Parent view, and every s3 page that shows
  questions, hints, strategies or concept notes. That means opening a unit (its concepts and its practice), Review
  mistakes (all, or one unit's), and the question gallery. Each shows "Finish or discard the OC mock test first." After
  submit or discard, everything opens again (the repo owner's decision, 2026-12-15).
- **Nothing else changes:** answers never reach Review mistakes, mastery, chapter scores, Mark Done, Today or the daily
  goal.

## 4. Resume and timing

- The test in progress is saved on the device only, after every answer, flag and move, at `localStorage`
  `mockRun:<course>:<uid or 'local'>`. It holds `{id, startedAt, mode, endsAt (timed), qids, answers, flags, i,
  relaxed}`, is cleaned on read, and is never written to the cloud.
- **Coming back:** after a reload, closing the tab, a phone lock or switching apps, the home card shows "Resume test".
  - Timed: the clock kept running, because the end time is saved.
  - If the end time has passed, the paper is submitted on return with the saved answers (finished at the end time,
    40:00 used, `autoSubmitted: true`), and the result is shown. This is checked whenever the home page is drawn and
    when the page becomes visible again.
- **Not supported:** switching device in the middle of a test. The test in progress is only on the device where it
  started, and another device starts a new paper. Results are synced once a paper is submitted.
- If the user signs in or out during a test, that test stays saved under the user who started it, and the app goes
  back to Home.

## 5. Saved results (`mockTests`)

`mockTests` is a course field (in `COURSE_FIELDS`), saved like `abilityTests`. When signed out it is in
`localStorage` (`s3mockTests`). When signed in it is in `users/{uid}/courses/s3`, with the same sync, merge and
batch rules. Year 9's legacy copy in `users/{uid}` (the dual write) keeps its eight fields and never gets `mockTests`.

Each finished attempt, oldest first:

| Field | Type |
|---|---|
| `id` | `mk-<time base 36>-<6 random>` |
| `startedAt`, `finishedAt` | ISO times |
| `mode` | `timed` or `untimed` |
| `secondsUsed` | whole seconds (timed at most 2400) |
| `autoSubmitted` | true when the time ran out |
| `qids` | 35 question IDs, paper order |
| `answers` | 35 letters A–E, or `''` for not answered |
| `flagsCount` | 0–35 |
| `score` | right answers; a blank is wrong, no penalty |
| `relaxed` | the rules this paper broke, from `relaxOrder` |

- **Cap:** the newest 100 attempts by `finishedAt` are kept, and the oldest are dropped.
- **Merge** (`mergeMock`, inside `mergeData`): the union by `id`. If both sides have the same `id`, the copy with the
  earlier `finishedAt` is kept. A tie is decided the same way on both sides, so the merge is symmetric and idempotent.
- **Cleaning** (`cleanMock`, every read: own data and the parent path):
  - An attempt with a bad id, date or mode, or without 35 `qids` and 35 `answers`, is dropped.
  - Letters other than A–E become `''`. A malformed question ID becomes `''`.
  - Numbers are bounded. The score is at most the number of answers given.
  - Only true counts as `autoSubmitted`, and only the known rule names stay in `relaxed`.
  - In the review, a question ID that is no longer in the course is listed with a note ("no longer in the course").
- **Parent view** (s3): an "OC mock tests" list, newest first: date, mode, score / 35, time used (and "time ran out").
  Every value comes from `cleanMock` and is escaped.

## 6. Result and review

- **Result:** the score out of 35 (unanswered counts as wrong, no penalty), the mode, the time used and the date.
- **Review:** only the wrong and unanswered questions, in paper order. Each one shows the question, its figure, the
  options (the right one in green, the chosen wrong one in red), "Your answer: X · option" or "Not answered", "Correct
  answer: Y · option", the hint, and the strategy.
- The student's screen shows no comparison with past attempts.

## 7. My decisions, for the owner to check

1. **"No-repeat" counts papers started, not just finished.** A discarded paper is remembered only on the device where
   it was started (`mockPapers`, which never goes to the cloud), as the brief asks.
2. **Untimed "time used" is wall-clock time from the start** to the submit, time away included. It is the same clock as
   timed mode and needs no extra state. A paper left open overnight shows a long time.
3. **Relaxing no-repeat is partial:** the paper uses as few recent questions as it can, not the whole pool. `relaxed`
   lists a rule only when the paper really breaks it.
4. **Study pages are blocked during a test** (the repo owner's decision, 2026-12-15, after the first review of PR #42):
   a unit's concepts and practice, Review mistakes and the gallery wait, as do course switching and the Parent view.
   Leaving to Home or Me is still allowed (Resume test and Discard are on Home).
5. **Signed in, but the cloud not synced yet:** a finished attempt is saved on the device and merged at the next sync,
   like every other field.
6. **`mockTests` is in every course document** (an empty list outside s3), as `abilityTests` already is. It is not in
   Year 9's legacy copy in `users/{uid}`.
7. **Index exemption:** `firestore.indexes.json` was not changed, so `mockTests` has Firestore's default single-field
   index. That is harmless: it is never queried and the attempts are small. A later, approved PR could add an exemption
   like the other map and array fields.
8. **"See the review"** on the home card reopens the last attempt's result and review. The brief asked for the last
   result. Older attempts are not listed for the student, so there is no comparison.
9. **The 5-minute warning** is a line above the question, shown from 5:00 left, plus one message. The timer turns red.
10. **A paper that cannot be made** (impossible here with 144 questions) shows "Could not make a paper. Try again
    later." and starts nothing.
11. **On the test screen** the question number is shown, but not the unit or topic.

## 8. Tests

- `tests/mock-4a.test.js` (Node): 1000 seeded papers meet every rule, and no-repeat holds over 300 papers in a row. A
  forced small pool checks the relax order and that the other rules are never relaxed. It also checks:
  - the same seed gives the same paper;
  - scoring, the review list and the flow: start, answer, flag, move, reload, resume, the 5-minute warning, submit at 0,
    submit on return, discard, the blank warning;
  - course switching, the Parent view and the study pages (a unit, Review mistakes, the gallery) are blocked during a
    test and open again after submit and after discard; nothing reaches Today, mistakes or scores;
  - the card is only in s3;
  - merge, the 100 cap and cleaning;
  - 14 deliberate faults are caught.
- `tests/mock_4a_ui.py` (Playwright, fake clock, signed out): the same flows in a browser at 320 and 390 px, light and
  dark, with screenshots in `tests/output/mock-4a/`.
- `tests/parent_xss.test.js` and `tests/parent_xss_ui.py`: a payload in every `mockTests` field of the student's s3
  course document. The parent's s3 view adds no element, runs no script, and shows only the valid attempts.

## 9. Phase 4b-1: the OC-style bank as a second source

Branch `feature/oc-bank-4b1`. The OC-style question bank, batch 1 (50 questions, `content/oc.js`, written only by
`python tests/sympy_oc_bank.py --write`; every question in `docs/oc-questions-review.md`), is the paper's second source.
The engine (`mkSelect`, `mkArrange`, `mkBuild`) is unchanged; only `MOCK_BLUEPRINT.sources`, `MOCK_SOURCES` and the
question lookup changed.

```
sources: [{id: 'oc', level: 'OC', n: 7, strands: {'Number and algebra': 4, 'Measurement and space': 2,
                                                  'Statistics and probability': 1}},
          {id: 'course', level: 'L3', n: 28, strands: {'Number and algebra': 13, 'Measurement and space': 12,
                                                       'Statistics and probability': 3}}]
```

- **Totals stay** Number and algebra 17, Measurement and space 14, Statistics and probability 4 (35).
- **The oc "unit" is the topic** (`oc:<topic>`, never equal to an s3 unit number). The unit cap of 2 and the
  no-neighbours rule apply to s3 units and oc topics alike; no-repeat over the last 2 papers covers both sources; the
  key spread (each letter 5–9 times) is over the whole paper, and its swaps stay within one source and strand.
- **oc is not a course.** It has no picker entry, home page, Practice, Review mistakes, daily goal or gallery. The bank
  is `OC_BANK` in `index.html` (`content/oc.js?v=<version>`, the first 10 hex of the file's sha256, written by the
  generator). IDs are `"oc-" + hashId("oc|" + (idq or q))`, the same `idq` rule as the courses.
- **Loaded only when needed:** the s3 home does not load it. The first tap on Timed or Untimed loads it (once), then
  builds the paper; if it cannot load, the student sees "Could not load the test questions. Check your connection and
  try again." and no paper starts. A paper or review with oc questions on a fresh page (resume, the result, "See the
  review", the time running out while away) loads it first. An old all-s3 attempt (Phase 4a) never loads it.
- **Review:** an oc question shows the same as an s3 question: the question, its figure, the options, the answer
  given, the key, the hint and the strategy. The `mockTests` shape is unchanged (qids may start with `oc-`); a qid that
  is in neither the bank nor s3 still says "no longer in the course" and is never counted right.

**The mixes** (all three built; the plan is done):

| After | oc | s3 L3 | Total |
|---|---|---|---|
| 4b-1 (PR #43, 50 oc questions) | 7 (4 / 2 / 1) | 28 (13 / 12 / 3) | 35 (17 / 14 / 4) |
| 4b-2 (PR #44, 100 oc questions) | 14 (7 / 5 / 2) | 21 (10 / 9 / 2) | 35 (17 / 14 / 4) |
| 4b-3 (this mix now, 150 oc questions) | 20 (10 / 7 / 3) | 15 (7 / 7 / 1) | 35 (17 / 14 / 4) |

(Number and algebra / Measurement and space / Statistics and probability.) Each later batch changes only the counts in
`MOCK_BLUEPRINT.sources` and adds questions to `content/oc.js`.

**Phase 4b-2** (branch `feature/oc-bank-4b2`): batch 2 adds 50 questions (100 in the bank; batch 1 byte-identical) and
the mix becomes oc 14 + s3 L3 21. With 2 s3 Statistics and probability places and 2 s3 S&P units, the forced relax test
keeps one fresh s3 S&P question, so exactly one is reused. With 14 oc places from 15 topics, the unit cap and the
no-neighbours rule hold in all 1000 seeded papers with nothing relaxed.

**Phase 4b-3** (branch `feature/oc-bank-4b3`, the last planned batch): batch 3 adds 50 questions (150 in the bank;
batches 1 and 2 byte-identical) and the mix becomes oc 20 + s3 L3 15. With 1 s3 Statistics and probability place, the
forced relax test keeps no fresh s3 S&P question (every one was in the last papers), so exactly one is reused. With 20
oc places from 18 topics (unit cap 2), all 1000 seeded papers meet every rule with nothing relaxed.

**Tests (Phase 4b-1):** `tests/oc-bank.test.js` (the bank, its isolation, 1000 papers from both sources, reviews, old
attempts), `tests/sympy_oc_bank.py` (every answer and option), `tests/mock-4a.test.js` (now per source),
`tests/mock_4a_ui.py` (a paper with oc questions and its review at 320 and 390 px), and the figure suites, which
include every oc figure (docs/oc-questions-review.md).
