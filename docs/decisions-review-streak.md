# Decisions: disputes, score versions, Review mistakes, daily goal and streak

Branch: `feature/review-streak-disputes` · Date: 2026-12-05 (Australia/Sydney)

## 1. Question IDs

- `q.id = "<chapter id>-<hash>"`, where `<hash>` is a 32-bit FNV-1a hash of `"<chapter id>|<question text>"`,
  written in base 36 and padded to 7 characters (for example `5-0k3x9a2`).
- It is computed when the page loads. It does not depend on a question's position, so adding questions to a pool
  never changes existing IDs.
- Editing a question's text gives it a new ID. Old entries for it (mistakes, disputes) are then skipped silently.
- All 450 IDs are unique (checked by the test suite).

## 2. Saved data

The same fields are saved in two places:
- `localStorage` when signed out (keys `y9<field>`);
- the Firestore document `users/{uid}` when signed in.

| Field | Shape | Notes |
|---|---|---|
| `progress` | `{ "<ch>": true }` | Mark Done ticks. |
| `scores` | `{ "<ch>": {v:2, best, of, at, legacy?} }` or a plain number | A plain number is a score from before version 2. |
| `disputes` | `[{qid, ch, q, given, stored, alts, at, day}]` | At most one per question per Sydney day. |
| `disputesRemoved` | `{ "<qid>|<day>": at }` | Remembers removals so a merge cannot bring them back. |
| `mistakes` | `{ "<qid>": {ch, wrong, added, at, lastWrong, correctDays[]} }` | The Review mistakes book. |
| `mastered` | `{ "<qid>": at }` | When a question left the book. |
| `resetAt` | ISO time | Time of the last "Reset all scores and progress". |
| `history` | `{ "YYYY-MM-DD": count }` | Correct answers per Sydney day. Kept for a future parent page. |
| `goalByDay` | `{ "YYYY-MM-DD": goal }` | The goal in force that day. Past days are judged against their own goal, so changing the goal never breaks an old streak. |
| `dailyGoal` | 5, 10, 15 or 20 | Default 10. |
| `goalSetAt` | ISO time | When the goal was last chosen. |
| `goalFrom` | `YYYY-MM-DD` | The first Sydney day the chosen `dailyGoal` applies (the day after it was chosen). Added in `fix/streak-rules`. |

Dates use `Intl.DateTimeFormat` with `timeZone: 'Australia/Sydney'`, so they follow AEDT and AEST automatically.

## 3. Rules

### Score versions
- New scores are version 2.
- A pre-version-2 score is never deleted. It shows greyed as "Old score n — retake to update".
- After the first version-2 attempt the old value is kept as `legacy`, and it never counts as a best score.

### Reset
"Reset all scores and progress" needs the text `RESET` typed in. It clears `progress` and `scores` and sets `resetAt`.
It keeps `mistakes`, `disputes`, `history` and the goal.

### Review mistakes
- A wrong answer or a proof "Not yet" adds the question, or increases its wrong count, and clears its `correctDays`.
- A correct answer anywhere adds today's date to `correctDays`. When there are 2 different dates, the question is mastered and leaves the book.
- The review view shows up to 15 questions, oldest added first, with an optional single-chapter filter.

### Daily goal and streak
- Each question counts once per set. Re-checking an already-correct question does nothing.
- Practice, Review mistakes and proof "I got it" all count.
- **Only first-try correct answers count** (`fix/streak-rules`). Each question in the current set remembers whether it
  has been checked (`tried`, reset with the set). An empty input is not a try. Correct after a wrong try still shows ✅,
  still counts in the set score and still updates Review mistakes, but adds 0 to Today, with the feedback
  "✅ Correct! (Only first-try answers count toward today's goal.)". For proofs, only a first choice of "I got it"
  counts; "Not yet" then "I got it" adds 0, and toggling never adds more (`countedNow`).
- **Answers after a hint do not count** (`fix/hint-and-nav`). Opening a question's hint (Show hint or All Hints) before
  it is answered correctly sets `hinted` for that question in the current set (reset with the set). A later correct
  answer still shows ✅ and counts in the set score and Review mistakes, but adds 0 to Today, with the feedback
  "✅ Correct! (Answers after a hint don't count toward today's goal.)". A hint opened after a correct answer changes
  nothing. Proofs are excluded: reading the model proof is expected, so a first "I got it" still counts. The note
  under the Today bar and in the Me panel reads "Only first-try correct answers without a hint count toward the daily
  goal."
- **A goal change starts tomorrow** (`fix/streak-rules`). `setDailyGoal` first fixes today's goal in
  `goalByDay[today]` (the goal today started with), then saves the new `dailyGoal` with `goalFrom` = the next Sydney
  day. The Me panel shows "New goal 5 starts tomorrow (today's goal stays 10)." Changing again the same day: the
  latest choice wins, still from tomorrow. Days with answers always have their goal in `goalByDay`, so the streak
  uses the goal in force on each day. Existing `history` and `goalByDay` are not changed.
- The current streak counts back from today if today's goal is met, otherwise from yesterday. So an unmet today
  does not break the streak until the Sydney day ends.
- The best streak is the longest run of met days in `history`.
- Both streaks are always recalculated from `history`; they are not stored.

## 4. Merge rules (first sign-in, and later sign-ins if local data changed since)

| Data | Rule |
|---|---|
| Disputes | Union by question and day; duplicates removed; anything in `disputesRemoved` after it was saved is dropped. |
| Mistakes | Union by ID; higher wrong count; later `at` / `lastWrong`; earlier `added`; the **lower** correct-in-a-row count (fewer `correctDays`). A question mastered after its last wrong answer stays out. |
| Scores | A version-2 score beats an old one; between version-2 scores the higher best wins; the largest old value is kept as `legacy`. |
| Reset | The later `resetAt` wins. From the side with the older reset, only version-2 scores made after the reset are kept, so a reset on one device is not undone by another. |
| History | Per date, the higher count. |
| Goal | Per date, the lower `goalByDay` (a day that was met stays met; today's goal stays fixed). For the pending goal (`dailyGoal` with its `goalFrom`), the most recently chosen one (`goalSetAt`) wins. |

Local data is merged into the cloud document on the first sign-in for that account. After that it is merged again
only if local data changed since the last merge (`y9localUpdatedAt` compared with `y9mergedAt[uid]`).

## 5. Full-document cloud saves

The app used to save with `set(data, {merge: true})`. Firestore deep-merges maps with that option, so:
- a cleared mistake never left the book;
- a removed dispute stayed;
- a reset left the old scores in the cloud.

Saves now use `set(data)` and replace the whole `users/{uid}` document. The app owns every field in it.

## 6. The "← Home" button fix

`.nav-back` has `display:none` in CSS, and the app showed the button by setting its inline style to `''`. That only
removes the inline style, so the CSS rule still hid the button. The bug was also live on `main`.

The button now uses `display:inline-block` on every page except home. On screens up to 520px wide, the chapter title
in the nav is hidden so the nav still fits on one line; the title still appears at the top of the page.

## 7. Other

- Sign-in errors show an in-app message instead of `alert()`. The app has no `alert()` or `confirm()` calls.
- The Copy all text starts with a line asking the reader to check each answer for equivalence. It is meant to be
  pasted into an AI tool by a parent.
