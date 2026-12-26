# Course layer: design and inventory (Phase 0a)

Status: **Phase 0b built** (branch `feature/course-layer`), then Phase 1a (Year 7 units) and Phase 1b (Year 8 units,
the ability-test link): the owner's decisions are in 2.11, and what was built and how it differs from this design is
in 2.12. No app code, rules, tests or tools changed in Phase 0a. The Stage 2 course (Phase 3a) is in Part 3.
Line numbers refer to `main` at `ea80a27` (2026-12-09).

The app will hold more than one course:

| Course id | Content | Who | When |
|---|---|---|---|
| `y9` | the current Year 9 content (ICE-EM chapters) | the current student | now |
| `s4` | Stage 4, Years 7–8 (NSW syllabus) | the current student | next |
| `s3`, `s2` | Stage 3 and Stage 2, Years 5–6 and 3–4 (NSW OC prep) | a second student | later |

The second student signs in with their own Google account, so there are no in-app profiles. The student chooses the
course, and one account can have more than one course. No student is named anywhere (app, code, docs, tests).

**Recommendations in short**

| Decision | Recommendation |
|---|---|
| 8. Data model | **(a) one document per course**, `users/{uid}/courses/{courseId}`; account-level fields stay in `users/{uid}` |
| 11. Content files | **(a) Year 9 stays inline** in `index.html`; each new course goes in `content/<course>.js`, loaded only when chosen |
| 14. Daily goal | **(b) one goal across all courses**, kept in the existing top-level fields (no migration) |

---

## Part 1 — Inventory (facts)

### 1.1 Question IDs (item 3)

**The ID function** (`index.html:302–304`):

```js
// Stable question ID: chapter + short FNV-1a hash of the question text (never the array position).
function hashId(s){let x=0x811c9dc5;for(const c of s){x^=c.codePointAt(0);x=Math.imul(x,0x01000193)>>>0;}return x.toString(36).padStart(7,'0');}
CHAPTERS.forEach(ch=>ch.questionPool.forEach(q=>{q.ch=ch.id;q.id=ch.id+'-'+hashId(ch.id+'|'+(q.idq||q.q));}));
```

- Inputs: the chapter number `ch.id` and the question text: `q.idq` if present (the old text of a reworded question),
  else `q.q`. The text is hashed exactly as stored, HTML tags included.
- Hash: 32-bit FNV-1a over code points (`>>>0`), in base 36, padded to 7 characters.
- Practice ID: `<chapter>-<7 chars>`, for example `16-14o3ouw`. 596 Practice questions in 18 chapters (Ch 1–9, 11–19; 537 at the start, 59 added in `feature/y9-additions`, PR #47),
  all IDs unique; 17 carry an `idq`.
- Assessment ID (`index.html:306–307`): `'T'+q.ch+'-'+hashId('T|'+q.ch+'|'+(q.idq||q.q))`, for example `T16-…`. 162
  questions. The `T` prefix keeps them apart from Practice IDs; they are not in `QBYID`.
- The question order (`index.html:298`): `EXTRA_QUESTIONS[ch.id]` is appended to each chapter's pool before the IDs are
  computed. The ID does not depend on the position.

**Where IDs are read or written**

| Where | What it does with the ID |
|---|---|
| `index.html:305` | `QBYID` map: ID → question (Practice only) |
| `index.html:308` | `CHBYID` map: chapter number → chapter |
| `index.html:337` | `mergeData`: dispute key `qid+'|'+day`; `disputesRemoved` keys use the same form |
| `index.html:341–347` | `mergeData`: `mistakes` and `mastered` keyed by ID |
| `index.html:355–358` | `recordWrong` / `recordRight`: write `mistakes[q.id]`, `mastered[q.id]` |
| `index.html:359` | `bookEntries`: keeps only IDs in `QBYID`; reads `QBYID.get(id).ch` |
| `index.html:362–366` | `disputeAnswer` writes `{qid: q.id, …}`; `removeDispute` writes `disputesRemoved[qid|day]` |
| `index.html:456–460` | `cleanStudent` (Parent view): drops mistakes / mastered whose ID is not in `QBYID`; disputes keep `qid` (≤ 80 chars) |
| `index.html:546` | `parentStats`: mistakes book from `QBYID` |
| `index.html:606` | `AB_ID_RE=/^T\d{1,2}-[0-9a-z]{7}$/`: the only accepted shape of an assessment ID in saved ability tests |
| `index.html:617` | `ABQ` map: assessment ID → question |
| `index.html:621–634` | `cleanAbility` / `abMergeTest`: `b`, `n`, `seen` must match `AB_ID_RE` |
| `index.html:644, 657–658` | `abRatings` (skill of a wrong A question), `abPick` (questions not seen in this test or the last one) |
| `index.html:675–699` | the test run: pushes to `seen`, writes `r.b`, `r.n` |
| `index.html:764, 768` | Review mistakes: questions and per-chapter counts from `QBYID` |
| `index.html:1379` | gallery: `id="g_<ID>"` on each item (the browser tests find figures by it) |
| `index.html:1505` (`proofCard`), `data-q` attributes (`index.html:583, 679`) | display only |

**Tests and tools that depend on IDs:** hard-coded IDs in `diagrams-step1…4.test.js`, `wording-step0.test.js`,
`ability-test.test.js`, `features.test.js`, `parent_xss*.{js,py}`, `step0_ui.py`, `diagrams_step*_ui.py`,
`figure_labels_ui.py`, `sympy_check.py`. `wording-step0.test.js` checks the 17 `idq` rewordings keep their IDs. **No
test today snapshots every ID** (see 10).

### 1.2 Everything keyed by chapter number (item 4)

| Item | Where | Keyed by |
|---|---|---|
| Chapter list `CHAPTERS` (`id`, `num`, `title`, `strand`, `concepts` = Summary cards, `questionPool`) | `index.html:290` | `id` = chapter number 1–9, 11–19 |
| Summary cards (`concepts`, card `figs`) | inside `CHAPTERS` | chapter, then card position (`toggleConcept(i)`, `cc_<i>`, `index.html:1382–1383`) |
| `EXTRA_QUESTIONS` | `index.html:292`, merged at `index.html:298` | `"1"`…`"19"` (string chapter numbers) |
| `ASSESSMENT` | `index.html:296`, IDs `index.html:307` | each item's `ch` |
| Question ID | `index.html:304` | chapter number is the ID prefix and part of the hash input |
| Review chapters Ch 10 and Ch 20 | `rv: 10` / `rv: 20` on 69 questions; notes `REVIEW_NOTES` `index.html:421–422` | chapter the question is mixed into |
| Dependency map `DEPS` | `index.html:615–616` | pairs of chapter numbers |
| Ability test parts `AB_PARTS`, `AB_LABEL` | `index.html:604–605` | part → chapter numbers |
| Study plan `studyPlan` | `index.html:645–651` | chapter ratings, `DEPS` order |
| Year 8 pointer `YEAR8` | `index.html:613–614` | basic skill → Year 8 textbook chapter (text) |
| Ability test question choice `abPick`, names `abChName`, `abOpen` | `index.html:654–658, 716` | chapter |
| Saved progress `progress`, `scores` | written `index.html:1509` (`markChapterDone`) | chapter number |
| Mistakes `{ch}`, disputes `{ch}` | `index.html:356, 364` | chapter stored with each item |
| Home grid, "x / 18 chapters complete" | `index.html:423` | `CHAPTERS` |
| Review mistakes chips | `index.html:763–769` | chapter |
| Gallery | `index.html:1376–1380` | all chapters' questions and cards |
| Parent view: `chOf`, `cleanStudent`, `parentStats`, `renderParent` (chapters, mistakes per chapter, disputes), `abParentHtml` | `index.html:441, 447–462, 544–549, 562–591, 732–745` | chapter |
| Disputes copy text ("Year 9 Maths Review") | `index.html:367` | `CHBYID` |
| Page title and header ("Year 9 Maths Review") | `index.html:6, 254, 263` | — |

### 1.3 Saved data (item 5)

**Firestore `users/{uid}`**: one document per signed-in user (`userDoc`, `index.html:406`). Every progress field is
written by `saveProgress` (`index.html:412`) with `set(snapshot(), {mergeFields: <all progress fields>})`, which replaces
each field whole. Other fields are written separately with `{merge: true}`.

| Field | Shape | Written by | Read by |
|---|---|---|---|
| `progress` | `{ "<ch>": true }` | `markChapterDone` 1509; `resetScores` 376 (clears) | `renderHome` 423, `parentStats` 544, `abParentHtml` 732 |
| `scores` | `{ "<ch>": number (legacy) \| {v:2, best, of, at: ISO, legacy?} }` | `markChapterDone` 1509; `resetScores` 376 | `renderHome` 423, `renderParent` 576, `lastActive` 536 |
| `disputes` | `[ {qid, ch, q (plain text), given, stored, alts[], at: ISO, day} ]` | `disputeAnswer` 362–364, `removeDispute` 366 | `renderMe` 752, `disputesText` 367, Parent view |
| `mistakes` | `{ "<ID>": {ch, wrong, added: ISO, at: ISO, lastWrong: day, correctDays: [day]} }` | `recordWrong` / `recordRight` 355–358 | `bookEntries` 359, `openReview` 763, Parent view |
| `mastered` | `{ "<ID>": ISO }` (tombstone: removes a mistake in a merge) | `recordRight` 358 | `mergeData` 341–347, `lastActive` |
| `disputesRemoved` | `{ "<ID>|<day>": ISO }` (tombstone) | `removeDispute` 366 | `mergeData` 336–337 |
| `resetAt` | ISO or `''` | `resetScores` 376 | `mergeData` 322–334 |
| `history` | `{ "<day>": count }` | `countCorrect` 389 | `renderToday` 394, streaks 384–387, Parent view |
| `goalByDay` | `{ "<day>": goal }` (today's goal, frozen) | `countCorrect` 389, `setDailyGoal` 391 | `goalFor` 383 |
| `dailyGoal` | 5, 10, 15 or 20 | `setDailyGoal` 391 | `goalFor`, Me panel |
| `goalSetAt` | ISO | `setDailyGoal` 391 | `mergeData` 349 (latest choice wins) |
| `goalFrom` | day | `setDailyGoal` 391 | `pendingGoalText` 393 |
| `abilityTests` | `[ {id: ISO, parts: {"1".."4": {at, un, res: {"<ch>": {b, bOk, n?, nOk, r, sk?}}}}, seen: [assessment ID]} ]` (comment at 598–603) | `abStart` 670, `abShow` 675, `abFinish` 694 | `abilityHtml` 721, `studyPlan` 647, `abPick` 657, Parent view 732 |
| `parentEmails` | `[lower-case email]`, at most 2 | `linkParent` / `unlinkParent` 470–481 (`merge: true`) | `loadCloudProgress` 414, rules, the parent's query in `findStudents` 492 |
| `displayName` | string (from Google) | `storeDisplayName` 468 at every sign-in (`merge: true`) | Parent view (`cleanStudent` 448, invite 510) |
| `parentAccepted`, `parentDeclined` | `[uid]` (≤ 50 each), **in a parent's own document** | `setChoice` 512–515 (`merge: true`) | `findStudents` 492 via `cleanChoice` 465 |

Sign-in (`index.html:414, 418`): read `users/{uid}`; if this device's local data changed since its last merge for this
uid (`y9localUpdatedAt` > `y9mergedAt[uid]`), `mergeData(local, cloud)`, else `mergeData(cloud, {})`; then
`saveProgress()`. `mergeData` (`index.html:321–353`) is pure and order-independent for every field (union with
"higher / later wins" rules and the two tombstone maps), which the migration below relies on.

**localStorage** (signed out the app saves here; signed in it does not write these):

| Key | Shape | Written by | Read by |
|---|---|---|---|
| `y9progress`, `y9scores`, `y9disputes`, `y9mistakes`, `y9mastered`, `y9disputesRemoved`, `y9resetAt`, `y9history`, `y9goalByDay`, `y9dailyGoal`, `y9goalSetAt`, `y9goalFrom`, `y9abilityTests` | JSON of the field of the same name (map `LS`, `index.html:407`) | `saveProgress` 412 (signed out) | `readLocal` 408, `loadProgress` 409, the sign-in merge 414 |
| `y9localUpdatedAt` | ms timestamp (string) | `saveProgress` 412 | `loadCloudProgress` 414 |
| `y9mergedAt` | `{ "<uid>": ms }` | `loadCloudProgress` 414 | `loadCloudProgress` 414 |
| `y9showDiagrams` | `'1'` / `'0'` (device setting) | `setShowDiagrams` 781 | `index.html:779` |

No `sessionStorage` or IndexedDB.

**Document size for a heavy Year 9 user.** Measured with Firestore's documented size rules (string = UTF-8 bytes + 1,
number 8, boolean 1, map = keys + 1 + values, + 32 per document) on a test record built from the real question IDs
(script in `tests/output/p0a/size.js`, not committed): a goal met every day; every chapter done with a score; 250
questions in the mistakes book (each with a correct day); every other Practice question (287) mastered; 200 disputes with
the real question text; 100 removed disputes; an ability test every 28 days with all four parts.

| Use | Size | Share of 1 MiB | Index entries (limit 40,000 per document) |
|---|---|---|---|
| 1 year | 115 KiB | 11.3% | about 13,800 |
| 2 years | 148 KiB | 14.5% | — |
| 3 years | 181 KiB | 17.7% | about 24,400 |

The biggest fields after 3 years: `abilityTests` 60 KB (grows 20 KB a year), `mistakes` 35 KB and `disputes` 33 KB
(both bounded by the question count), `history` and `goalByDay` 21 KB each (7 KB a year each). **The tighter limit is
index entries, not bytes**: Firestore indexes every field path of every map by default (two entries each), and the
date- and ID-keyed maps add one path per key. One Year 9 course alone is safe for years; two or more courses in one
document (with the legacy Year 9 copy kept, item 9) would pass 40,000 entries. That favours one document per course.

### 1.4 Firestore rules (item 6)

`firestore.rules` (28 lines), tested by `tests/rules/rules.test.js` (36 checks, run by `tests/rules_emulator.py`):

| Lines | Rule |
|---|---|
| 9–14 | `isLinkedParent()`: signed in, `email_verified == true`, email is a string, `email.lower() in resource.data.parentEmails` |
| 17–19 | `match /users/{userId}/{document=**}`: the owner (`request.auth.uid == userId`) may read and write their document **and everything under it** (sub-collections included) |
| 22–24 | `match /users/{userId}`: a linked parent may `get` and `list` the student document itself (the `list` serves the query `where('parentEmails','array-contains', <own email>)`); no write |
| 26 | everything else denied |

**What the Parent view reads:** the query `users where parentEmails array-contains <own verified email>`
(`findStudents`, `index.html:495`), the parent's own document for `parentAccepted` / `parentDeclined` (`index.html:497`),
and a `get` of `users/{studentUid}` on Refresh (`refreshStudent`, `index.html:530`). It writes only the parent's own
document (`setChoice`). The rules test checks that a parent **cannot** read below the student document
(`users/s1/extra/x`), so per-course documents need one new rule (2.1).

### 1.5 Tools that write into index.html, and tests that parse it (item 7)

| Tool | What it writes |
|---|---|
| `tests/sympy_new_bank.py --write` (`:418–`) | parses the `const EXTRA_QUESTIONS=` line as JSON, patches the `fig` / `idq` / `q` of matching entries in place, writes the line back; updates `docs/new-questions-review.md` |
| `tests/sympy_step3b.py --write` (`:225–244`) | parses the same line, replaces or appends its 18 questions, writes the line back; updates the review file |
| `tests/sympy_assessment_bank.py --write` (`:545, 571–594`) | replaces the whole `^const ASSESSMENT=.*;$` line; rewrites `docs/assessment-bank-review.md` |

All three depend on `EXTRA_QUESTIONS` and `ASSESSMENT` each being **one line** of `index.html` in that exact form.

**Tests that parse index.html:** every Node suite (22 `*.test.js`) takes the first `<script>…</script>` of `index.html`
and runs it with stubbed `document`, `localStorage` and `firebase`, then reads globals (`CHAPTERS`, `ASSESSMENT`,
`EXTRA_QUESTIONS`, `mergeData`, `cleanStudent`, …). `tests/dump-chapters.js:8` does the same for `sympy_check.py`
(which also matches the bank against `EXTRA_QUESTIONS`) and `sympy_step3b.py`. `privacy.py` scans every tracked file.
The browser suites load `http://localhost:8000/` (or the live URL) and seed `y9…` localStorage keys
(`browser_audit.py`, `feature_ui.py`, `diagrams_step1_ui.py`) or use the app's globals. `figure_labels_ui.py` adds the
assessment figures to its own copy of the page.

---

## Part 2 — Design

### 2.1 Data model (item 8)

**(a) One document per course**: `users/{uid}/courses/{courseId}`

```
users/{uid}                      account level (as today)
  displayName, parentEmails, parentAccepted, parentDeclined
  history, goalByDay, dailyGoal, goalSetAt, goalFrom          the one daily goal (2.7)
  courseIds: ["y9", "s4"]        the courses this account has chosen, in the order chosen
  lastCourse: "y9"               the course to open on a new device
  progress, scores, … abilityTests   LEGACY Year 9 fields: kept, still written during the transition (2.2)
users/{uid}/courses/{courseId}   one per course
  progress, scores, disputes, mistakes, mastered, disputesRemoved, resetAt, abilityTests   (same shapes as today)
  schema: 1, updatedAt: ISO
```

**(b) A per-course map inside `users/{uid}`**: `courses: { y9: {progress, …}, s4: {…} }`.

| | (a) per-course documents | (b) map in one document |
|---|---|---|
| Size and index entries | each course has its own 1 MiB and 40,000 entries; Year 9 heavy use ≈ 181 KiB / 24,400 entries after 3 years (1.3) | all courses **plus the legacy Year 9 copy** share one limit: Year 9 alone is counted twice (≈ 49,000 entries after 3 years) — over the limit, and writes would fail |
| Owner rules | none: `users/{userId}/{document=**}` already covers `courses/*` | none |
| Parent rules | one new, additive rule: a linked parent may `get`/`list` `users/{uid}/courses/{id}`, checked with `get()` of the student document | none |
| Parent reads | the query (as today) + one `get` per course | the query only |
| Writes | the course document and the account document together, in one batch | one write; nested `mergeFields` paths (`courses.y9.mistakes`) |
| Migration | new documents; the legacy fields are untouched | new map in the same document; legacy fields untouched, but they share its size |
| A new course | its own document; nothing else grows | the shared document grows |
| Cost | one more read per course at sign-in and in the Parent view | — |

**Recommendation: (a).** Per-course documents keep every course and the legacy copy inside its own limits, the owner
rule already allows them, and the only rule change is one additive parent rule.

New parent rule (Phase 0b; full diff in its PR):

```
// Linked parent of the student: read only the student's course documents (not anything else below the student).
function isLinkedParentOf(userId) {
  return request.auth != null && request.auth.token.email_verified == true && request.auth.token.email is string
    && request.auth.token.email.lower() in get(/databases/$(database)/documents/users/$(userId)).data.parentEmails;
}
match /users/{userId}/courses/{courseId} {
  allow get, list: if isLinkedParentOf(userId);
}
```

The existing rules stay as they are, so the old app and the old Parent view keep working. Each parent read of a course
document costs one extra document read (the `get()` in the rule).

### 2.2 Migration of the legacy Year 9 data (item 9)

**Principles:** idempotent; no field is ever deleted in Phase 0; the old live app keeps working until the new app is
published (and an old tab left open after that loses nothing).

**Cloud, at every sign-in (not once):**

1. Read `users/{uid}` and `users/{uid}/courses/y9`.
2. `remoteY9 = mergeData(courseDoc, legacyY9(userDoc))`, where `legacyY9` takes the eight legacy course fields
   (`progress, scores, disputes, mistakes, mastered, disputesRemoved, resetAt, abilityTests`).
3. The device merge as today: if this device's local Year 9 data changed since its last merge for this uid,
   `y9 = mergeData(localY9, remoteY9)`, else `y9 = remoteY9`. The daily fields merge the same way at account level.
4. Write in one batch: `courses/y9` = `y9` (+ `schema`, `updatedAt`); `users/{uid}`: the legacy fields = the same
   `y9` (dual write, below), the daily fields, `courseIds` (add `"y9"` if missing; an account with legacy data and no
   `courseIds` gets `["y9"]`), `lastCourse`.

Why it is safe:

- **Idempotent.** `mergeData` is a union with "higher / later / earlier-added wins" rules and two tombstone maps, so
  re-merging the legacy fields every time changes nothing once they are in. Checked on a test record for this design:
  `mergeData(mergeData(a,b), b)` equals `mergeData(a,b)`, and `mergeData(b,a)` equals it up to map key order (which
  Firestore does not keep). A mastered mistake
  or a removed dispute does not come back (the tombstones travel with the merge). Phase 0b tests this property directly.
- **Nothing deleted.** The legacy fields stay; they are even kept up to date.
- **Dual write during the transition.** The new app also writes Year 9 back to the legacy fields (same shapes, same
  `mergeFields` write as today). So: (1) the old app, still open on another device or tab, reads current progress; (2)
  rolling back the new app (reverting `index.html`) loses nothing. Size: the account document then holds one Year 9
  copy (≈ 181 KiB after 3 years) and each course document its own. Dual writing stops in a later phase that the owner
  approves; the legacy fields are deleted even later, never in Phase 0.
- **The old app writing after the migration** (an old tab): it replaces the legacy fields whole with its own view.
  Nothing is lost, because the next sign-in in the new app merges the legacy fields into `courses/y9` again (step 2).
  Writes between two open apps can still overwrite each other until the next load — the same as two devices today.
- **Sign-in merge during the migration:** a device that has signed-out Year 9 progress and signs in to an account
  with only legacy cloud data gets local ∪ legacy in `courses/y9` and in the legacy fields, in one batch. If the batch
  fails, nothing is written and the next sign-in tries again (the `y9mergedAt` marker is set only after a successful
  write — a change from today, where it is set after a write that is not awaited).

**localStorage:** no migration is needed for Year 9. The keys are already `y9`-prefixed, so they become the Year 9
course's local store unchanged. New courses use the same pattern with their own prefix (`s4progress`, …,
`s4localUpdatedAt`, `s4mergedAt`). The daily fields stay in `y9history`, `y9goalByDay`, `y9dailyGoal`, `y9goalSetAt`,
`y9goalFrom` and become account-wide (the names stay so an old copy of the app still finds them; the prefix is then a
historical name). New device-level keys: `courseCurrent` (the course last open on this device). `y9showDiagrams` stays
one setting for all courses.

**Rules during the transition:** the new parent rule is additive and is deployed before the new app is published
(the old app does not read course documents, so it is unaffected). No existing rule changes.

### 2.3 Question IDs (item 10)

**Year 9 IDs never change.** Year 9 keeps its exact function and inputs (`<chapter>-hashId(<chapter>|<idq or q>)`, and
`T<chapter>-…` for the assessment bank). The course layer adds `courseId: "y9"` to each Year 9 question but never feeds it
into the Year 9 hash, and saved Year 9 data keeps bare IDs.

**New courses:** `"<course>-" + hashId("<course>|" + (idq || q))`, for example `s4-0k3x9ab`; assessment questions
`"<course>T-" + hashId("<course>|T|" + (idq || q))`. The course is in both the prefix and the hash input, so no ID can
match a Year 9 ID (those start with a digit or `T<digit>`) or another course's. The unit is **not** in the ID, so moving
a question to another unit, topic or level never changes its ID (a Year 9 chapter move does; Year 9 keeps that). The
`idq` rule (keep the old text when rewording) applies to every course. Saved data keeps IDs as keys, so a course
document's maps are keyed exactly like today's. `AB_ID_RE` gets a per-course form.

**The ID snapshot test** (Phase 0b, `tests/ids-snapshot.test.js`, in run-all):

- A committed file `tests/ids-y9.json` made from `main` at the start of Phase 0b: for each of the 537 Practice and 162
  assessment questions, `{id, ch, level, text hash}`. (PR #47 added the 59 IDs of its new Practice questions, so the file holds
  758; the 699 older entries are unchanged.)
- The test computes the same list from `git show main:index.html` and from the working `index.html` (with the course
  layer loaded) and fails on **any** difference in either direction from the snapshot: an ID missing, an ID added, an
  ID that now belongs to a different question, or a question whose ID changed. A deliberate Year 9 addition updates the
  snapshot in the same PR, and the test prints the change.
- It also fails if a new course's ID could be read as a Year 9 one (`/^T?\d/`), or if two IDs collide anywhere.

### 2.4 Content files (item 11)

| | (a) Year 9 inline; `content/<course>.js` for each new course | (b) move Year 9 out too |
|---|---|---|
| Year 9 risk | none: `index.html` content is unchanged byte for byte | every Year 9 question moves; IDs safe only if every byte of every text survives the move |
| `--write` tools | unchanged for Year 9; new course tools write `content/<course>.js` | all three rewritten for a new file |
| Tests | the 22 Node suites and `dump-chapters.js` keep reading `index.html`; new suites load `index.html` + `content/s4.js` | all 22 suites, `dump-chapters.js`, `sympy_check.py` and the browser tests change their loading |
| Page size | `index.html` stays 375 KB; a course file is fetched only when that course is chosen | `index.html` shrinks; Year 9 users fetch a second file |
| Consistency | two loading paths (inline and file) | one loading path |
| `CLAUDE.md` | the single-file rule needs an owner-approved change: "the app is `index.html`; course content may be in `content/<course>.js`" | the same change |

**Recommendation: (a).** It keeps Year 9 — the only course with live users and saved progress — exactly as it is,
and costs no tool or test rewrite. A course file sets `window.COURSES[<id>] = {…}` and is loaded with a cache-busting
version (`content/s4.js?v=<hash>`). Moving Year 9 out can be a later, separate decision with its own ID snapshot.

### 2.5 Course structure (item 12)

```
course   { id, title, short, years: [7, 8], levels: [...], units: [...], features: {ability, bank, diagrams} }
unit     { id, title, year?, topics: [...] }           Year 9: unit = chapter (id = the chapter number, num, strand)
topic    { id, title, concepts (Summary cards), questionPool }
question { s: level, q, a, alts, h, fig?, idq?, rv?, strategy? }
```

- **Year 9:** unit = chapter (Ch 1–9, 11–19; `id` = chapter number, so every saved key stays valid). Each chapter is one
  topic (its Summary cards and question pool as now). Levels A, B, C, D, unchanged. Ch 10 and Ch 20 stay review
  chapters (`rv`), mixed into the chapters they review. The ability test, `DEPS`, `YEAR8` and the assessment bank are
  Year 9 course data.
- **s4 (Stage 4):** units = the NSW Stage 4 focus areas (the list is to be taken from the current NSW syllabus when the
  content is written; open question 4), each tagged `year: 7` or `year: 8`, so the home screen can show Year 7 and Year
  8 groups. Levels `L1`, `L2`, `L3`. An optional `strategy` tag on a question (for example "draw a diagram", "work
  backwards") for problem-solving practice, more important for `s3` / `s2` (OC prep). Saved progress is keyed by unit
  id; the daily goal is shared (2.7).
- `pickQuestions` (`index.html:420`) takes its counts per level from the course (Year 9: 5 A, 5 B, 3 C, 2 D).

### 2.6 UI (item 13)

- **Picker:** the home header (where "Year 9 Maths Review" is, `index.html:263`) shows the current course as a button
  ("Year 9 ▾"). Tapping it opens a list: the account's courses, then "Add a course". The nav logo text and page title
  follow the course. The Me panel gets "My courses" (add; hide a course from the list — its data is kept).
- **Default:** an account with legacy Year 9 data (or signed-out `y9…` keys) opens Year 9 with no question asked. A new
  account or device with no data sees the picker once. Afterwards: `courseCurrent` on this device, else `lastCourse` in
  the account.
- **Switching:** loads `content/<course>.js` if needed (with a "Loading…" state and an error message if it fails), keeps
  the signed-in state, and shows that course's home. A running ability test asks first (`abGuard`, as today).
- **Hidden for a course without an ability test or assessment bank:** the ability test card and "Your study plan"
  (`abilitySlot`), the Parent view's Ability tests and Exams sections, and the Year 8 pointer. Also course-specific:
  `REVIEW_NOTES` (Year 9 only), the dependency map. Today, Review mistakes, disputes, the gallery (course figures only)
  and "Show diagrams" work in every course.

### 2.7 Daily goal (item 14)

| | (a) one goal per course | (b) one goal across all courses |
|---|---|---|
| Habit | separate streaks; practising another course does not count for this one | one daily habit and one streak, whatever the course |
| Data | `history`, `goalByDay`, `dailyGoal`, `goalSetAt`, `goalFrom` move into each course document: a migration | **no migration**: these fields stay in `users/{uid}` and `y9history`, … as today |
| Old app during the transition | its daily fields would split from the new app's | the old and new apps share the same daily fields and rules |
| Parent view | one chart per course | one chart, as today |
| Second student | own account, so own goal either way | the same |

The counting rules stay exactly as they are: only first-try correct answers without a hint count (proofs: the first "I
got it"); each question in a set counts once; a goal change starts the next Sydney day; today's goal is frozen in
`goalByDay`; ability test answers never count.

**Recommendation: (b).** The goal is about practising every day, the fields stay where they are (no migration), and the
old app and the new app agree during the transition. The Today box can say which course the counted answers came from
later, if wanted (it would need a per-course count, not part of Phase 0).

### 2.8 Parent view (item 15)

- After the student query (as today), read `courseIds` and `get` each `users/{uid}/courses/{id}`. If `courses/y9` does
  not exist yet (the student has not opened the new app), show Year 9 from the legacy fields. Each course document goes
  through the same cleaning as today (`cleanStudent`, extended per course: IDs checked against that course's questions,
  chapter / unit keys against that course's units, ≤ limits). A course whose content file is not loaded is loaded first.
- Layout: the summary and the daily history once (account level); then one chip per course ("Year 9", "Stage 4"), and
  below it that course's units, mistakes, disputes and (if the course has one) ability tests.
- Rules: a linked parent may read the student document (as today) and the student's `courses/*` documents (2.1), never
  write, never read anything else below the student; the parent's own choices stay in the parent's own document.

### 2.9 Test plan for Phase 0b (item 16)

| Test | Checks |
|---|---|
| ID snapshot (`ids-snapshot.test.js`) | every Year 9 Practice and assessment ID equal to the committed snapshot and to `main`; no new-course ID can look like a Year 9 one; no collision (2.3) |
| Marking diff = 0 | for every Year 9 question, `isCorrect` on the stored answer, every alt and the existing must-be-wrong lists gives the same result on `main` and on the branch (diff 0); the existing marking suites pass unchanged |
| Migration (emulator) | legacy-only account → `courses/y9` equals the legacy data and the legacy fields are unchanged; run twice → no change (idempotent); legacy + `courses/y9` differing → the merge; mastered and removed tombstones not resurrected; old app writes after migration → picked up at the next sign-in; signed-out local data + legacy cloud → union in both places; failed batch → nothing written and `y9mergedAt` not set |
| Rules (emulator) | owner reads and writes `users/{uid}` and `courses/*`; linked parent `get` / `list` of `courses/*`, cannot write them, cannot read other paths below the student (`extra/x` still denied); unlinked, unverified, signed-out and other students denied; **the old path still works** (every existing rules check passes unchanged) |
| localStorage | an old-app snapshot of every `y9…` key → the new app shows the same Year 9 progress, goal and streak; no `y9…` key renamed or deleted; a new course writes only its own prefix |
| Course picker (browser) | the default for a legacy account (Year 9, no question), for a new account (the picker), switching and back keeps progress, a missing course file shows an error, hidden sections for a course with no ability test; iPhone, iPad, laptop, light and dark |
| Parent view (browser) | per-course chips; a student with only legacy data; a course document with hostile values (the XSS suite extended) |
| Privacy scan | as today, on every tracked file including `content/*.js` |
| Deliberate faults | the ID snapshot fails when (1) a Year 9 question text changes without `idq`, (2) `courseId` is fed into the Year 9 hash, (3) a Year 9 question is removed; the migration tests fail when (4) the migration deletes a legacy field, (5) a mastered mistake comes back after a second migration, (6) the local data is dropped in the sign-in merge, (7) the parent rule allows a write, (8) the parent rule allows reading `users/{uid}/extra/*` |

### 2.10 Risks and open questions for the repo owner (item 17)

1. **Single-file rule.** `CLAUDE.md` says "Keep the single-file HTML design for the app." Recommendation 2.4 (a) needs
   it changed to allow `content/<course>.js`. Approve?
2. **Daily goal across courses** (2.7 b): one streak for all of an account's courses. Approve, or one per course?
3. **Dual write** of Year 9 to the legacy fields during the transition (2.2): approve, and who decides when it stops
   (a later phase)? It roughly doubles Year 9's stored data until then.
4. **s4 units:** confirm the source for the Stage 4 focus areas (the current NSW Mathematics K–10 syllabus) and how each
   one is tagged Year 7 or Year 8 (the syllabus groups by stage, not year: the school's scope and sequence, or the
   owner's choice?).
5. **Levels:** `L1`/`L2`/`L3` for s4 — what does each level mean, and how many questions per level in a practice set?
6. **Ability test for s4:** none at first (sections hidden, 2.6). Is a later s4 ability test wanted?
7. **Year 8 pointer:** `YEAR8` (`index.html:614`) points a weak basic skill to a Year 8 textbook chapter. Once s4
   exists, should it point to the matching s4 unit instead?
8. **Course choice for the second student:** may any account add any course, or should `s3`/`s2` be offered only when
   chosen? (No profiles; the student chooses.)
9. **Parent view with two students** on different courses: the chips per student and per course — acceptable layout?
10. **Index-entry limit:** heavy use is far below the limits per course (1.3), but `abilityTests` and the daily maps grow
    without end. Add single-field index exemptions for the date-keyed maps (they are never queried), or cap them later?
11. **Old tabs after the switch-over:** an old app left open can overwrite the legacy fields; the new app recovers at
    the next sign-in (2.2). Acceptable, or show "a new version is available — reload" in the new app only?
12. **Content tools for s4:** a new generator (like `sympy_new_bank.py`) writing `content/s4.js` with sympy-checked
    answers — confirm the same rules (every answer recomputed, `idq` for rewordings, review list in `docs/`).
13. **Textbook source for s4:** which textbook or syllabus examples are the skills source (the "never copy" rule applies
    as for ICE-EM)?
14. **Rules deploy:** the additive parent rule must be deployed (by the owner's say-so) before the new app is published;
    confirm that order.

### 2.11 Decisions (owner, 2026-12-09)

1. **Single-file rule:** approved. New courses may live in `content/<course>.js`; Year 9 stays inline in `index.html`.
2. **One daily goal across all courses:** approved (2.7 b).
3. **Dual write of Year 9 to the legacy fields:** approved. It stops only when the owner says so; the legacy fields are
   never deleted without the owner's approval.
4. **s4 units:** the 18 Stage 4 topics of the owner's content map, one unit each, tagged year 7 or 8 (the list will be
   given in the Phase 1 prompt).
5. **s4 levels:** L1 school level, L2 two-step, L3 extension. Practice set: 6 L1 + 5 L2 + 4 L3. Bank: 8 L1 + 8 L2 + 6 L3
   per unit.
6. **No s4 ability test** for now.
7. **Year 8 pointer:** will link to the matching s4 unit in Phase 1.
8. **Courses offered:** only courses that have content.
9. **Parent view layout** (2.8): approved.
10. **Index growth:** add single-field index exemptions (Phase 0b).
11. **Old tabs:** accepted; a "new version, reload" check is a later item.
12. **s4 generator:** `tests/sympy_s4_bank.py --write` → `content/s4.js`, every answer checked by sympy, `idq` for
    rewordings, review list `docs/s4-questions-review.md`.
13. **s4 content:** own questions only; no NESA or textbook wording.
14. **Deploy order:** the rules and the index exemptions are deployed (only on the owner's say-so) before the Phase 0b PR
    is merged.

### 2.12 As built (Phase 0b, branch `feature/course-layer`)

**Registry and content (2.4, 2.5, decision 1).** `COURSES` in `index.html`: `y9` (inline, ready, ability test, pick
5 A + 5 B + 3 C + 2 D, the four section names) and `s4` (`content/s4.js`, `ready: false`, no units yet; pick
6 L1 + 5 L2 + 4 L3). `content/s4.js` calls `registerCourseContent({...})`, which gives every question its ID
`s4-hashId("s4|" + (idq or q))`. A content file is loaded with a script tag `?v=<version>`, where `version` is the first
10 hex of the file's sha256 (`1ffb868bb4` for the stub), checked by `tests/course-layer.test.js`. `CHAPTERS`, `QBYID`
and `CHBYID` are now `let` and point at the current course (`useCourse`); `Y9_CHAPTERS` keeps Year 9. The practice set
(`pickQuestions`), the section headings, a question's level label ("Section A" in Year 9, "Level 1" in another course),
"chapters" / "units", the ability test card and `REVIEW_NOTES` come from the current course.

**Data (2.1, 2.2, 2.7).** As designed. Every cloud write is one batch: the current course's document (only the eight
course fields + `schema: 1` + `updatedAt`; since Phase 4a also `mockTests`, never in Year 9's legacy copy:
docs/mock-test-4a.md) and the account document with `mergeFields` (the daily fields, `courseIds`,
`lastCourse`, and for Year 9 the legacy copy). At every sign-in `syncCloud` reads the account document and the course
documents of Year 9 and the current course, merges as in 2.2 (legacy fields into `courses/y9`; local data when this
device changed since its last merge), writes one batch and sets the merged markers (`y9mergedAt`, which also covers the
daily fields, or `<course>mergedAt`) only after the batch succeeds. Signed out, a course other than Year 9 saves to
`<course><field>` keys (`fxprogress`, ...) and `<course>localUpdatedAt`; the daily fields stay in the `y9...` keys.

**Synced state: no cloud write before a successful sync (PR #21 follow-up; a data-loss bug that `main` also has).** If
the sign-in read failed (offline, a flaky network), the app kept its signed-out local state and the next save replaced
the cloud course document and the legacy fields with it: one answer could wipe a student's cloud progress (the same in
`switchCourse` when the new course's read failed). Now the app keeps a per-user, per-course synced state (`synced`:
the uid, the course ids, the daily fields), set only when `syncCloud`'s read succeeded: Year 9, the current course and
the daily fields at sign-in, a course when it is switched to. While signed in but not synced:
- `saveProgress` saves to localStorage exactly as when signed out (same keys, and `y9localUpdatedAt` /
  `<course>localUpdatedAt`), so the next successful sync merges it (the local copy counts as changed); it never calls
  `cloudSave`. The display name is written only after a successful read, and linking a parent is refused ("Not synced
  yet. Try again when you are back online.") because the linked parents are not loaded.
- `syncCloud` is retried on the window `online` event, when the page becomes visible, and on a save at least 30 s after
  the last try. On success it continues as at sign-in (one batch, the merged markers after the batch succeeds).
- The Me panel shows one quiet line: "Not synced yet. Your answers are saved on this device and will be synced when you
  are back online." Nothing else changes on screen; synced, the page is as before (screenshots pixel-identical to `main`).
- `switchCourse`, signed in: the new course opens only when its read succeeds (with Year 9 and the daily fields too, if
  they never synced). Otherwise the current course stays open with "Could not load <course>. Check the connection and
  try again." and nothing is written.
Tests: `tests/sync-guard.test.js` (faults 11, 12), the migration suite's offline scenario with the real rules (fault 11)
and `tests/sync_status_ui.py`.

**Rules and indexes (2.1, decision 10).** `firestore.rules`: the parent rule of 2.1 added after the existing rules,
which are unchanged. `firestore.indexes.json`: single-field exemptions (`"indexes": []`) for `users`: progress, scores,
disputes, mistakes, mastered, disputesRemoved, history, goalByDay, abilityTests; for `courses`: the same course fields
(progress, scores, disputes, mistakes, mastered, disputesRemoved, abilityTests; `resetAt` is a short string, left as it
is, as on `users`). `parentEmails` keeps its index. Firebase's documentation (index overview, "index exemptions") says
an exemption on a map field is inherited by its subfields, so one entry covers every key of `progress` etc.; a
`fieldOverrides` entry is `{collectionGroup, fieldPath, indexes}` and `courses` as a collection group covers every
`users/{uid}/courses`. Deployed with the rules on 2026-12-10 at 15:48 (Sydney), on the owner's say-so (decision 14);
`firebase firestore:indexes` then listed the 16 exemptions and no exemption for `parentEmails`. How to deploy is in
`tests/README.md`.

**Parent view (2.8).** As designed: course documents read after the student query and on Refresh; Year 9 from
`courses/y9`, or from the legacy fields when it does not exist; each course cleaned against its own units and
questions. Course chips appear only when the student has two or more courses this app offers, so with Year 9 only the
Parent view is the same as on `main` (tested string for string).

**Phase 1a (branch `feature/s4-year7`): Stage 4, the Year 7 units.** `s4` is ready: title "Years 7–8 Review", short
"Years 7–8", nav title "Years 7–8" (the long title overflowed the nav bar at 390 px). `content/s4.js` holds the 10 Year 7
units (`year: 7`, an `outcome` each), 220 questions (8 L1 + 8 L2 + 6 L3 a unit) with hints and, on L2 and L3, a
`strategy` tag (data only; not shown yet), and 3–4 Summary cards a unit. It is written only by
`tests/sympy_s4_bank.py --write`, which also sets the s4 `version` and the generated part of
`docs/s4-questions-review.md`. Notes:
- With two ready courses the picker is shown (decision 8). Home puts a heading ("Year 7") before the first unit of each
  year when units have a `year`; Year 9's chapters have none, so its home is unchanged. The gallery's level label is
  `levelLabel(q.s)` ("Section A" for Year 9, as before; "Level 1" for s4).
- Answers use only the forms `isCorrect` accepts today (inventory in `docs/s4-questions-review.md`). Units follow Year 9:
  the answer is the bare number, alts add the unit, `$`, `%` or `°`. ha and °C are not in the marker's unit list, so
  their alts are written with the unit ("2.5 ha"). Short word answers do work by exact match (Year 9 has "SAS", "yes"),
  but with no synonyms; as asked, the Year 7 units avoid them.
- The Phase 0b tests for "one ready course" (`course-layer.test.js`, `course_ui.py`) switch s4 off in their own copy of
  the page; new checks cover the real registry.

**Phase 1b (branch `feature/s4-year8`): Stage 4, the Year 8 units, and the ability-test link (decision 7).**
`content/s4.js` adds units 11–18 (`year: 8`): Pythagoras' theorem, Circles, Volume, Ratios and rates, Properties of
geometrical figures, Data analysis, Linear relationships, Probability; 176 questions (396 in all), written as in
Phase 1a by `tests/sympy_s4_bank.py --write`. Home shows "Year 7" and "Year 8" headings over 18 unit cards. Notes:
- Answer forms are the ones `isCorrect` already accepts (inventory in `docs/s4-questions-review.md`): exact π
  ("10π", "100−25π"), rounding to a stated precision (the stored answer has exactly that many places; one more is
  marked wrong), ratios as text in simplest form ("3:4" = "3 : 4"), probabilities as fractions or decimals.
  `isCorrect` and `renderFig` are unchanged; Year 9's ID snapshot and marking diff = 0 pass untouched.
- Figures are existing types (`rtri`, `tri`, `quad`, `solid`, `comp`, `grid`, tables). Grids follow 5.9 and 5.11 of
  `docs/diagram-audit.md` (numbered only for a length, area or perimeter). The label test (`figure_labels_ui.py`)
  now covers every s4 figure; it found one Phase 1a figure to fix (the rhombus `s4-00uey64`, data only).
- **The link:** `S4_LINK = {map, titles}` in `index.html`, written by `--write` from `Y9_TO_S4` in the script
  (1→4; 2→11,6; 3→3; 4→4; 5→5; 6→5,4; 7→15,9; 8→6; 9→14; 11→17; 12→18; 13→11,14; 14→5,17; 15→4; 16→8,12,13,7;
  17→5,4; 18→14; 19→10,16). The titles are in `index.html` because the plan is drawn in Year 9, before `content/s4.js`
  is loaded; the tests check they equal the units' titles. In "Your study plan" a Weak or Developing chapter keeps its
  Year 8 textbook pointer (Weak only, as before) and gets one "Practise in Years 7–8: Unit N Title" button per unit,
  below its plan item (a separate button, not inside the item's button). A tap calls `switchCourse('s4')` (Loading…,
  or the error and Year 9 stays open), then opens the unit. Nothing about the ability test changes, and the Parent
  view's study plan has no buttons.
- `run-all.py --live` runs origin/main's copy of the three Stage 4 suites (the live page is origin/main's), so a
  branch that adds units does not fail `--live` before it is merged.

**Differences from the design.**

1. **Picker (2.6):** built as one chip per ready course under the home title, shown only when two or more courses are
   ready (decision 8), not the "Year 9 ▾" list with "Add a course" and "My courses". The "new account sees the picker
   once" step and choosing the course from `lastCourse` (written, not yet read) wait for the phase that offers a
   second course. `courseCurrent` reopens the course last used on this device, if it is ready.
2. **Display name write after the sign-in read (new).** `storeDisplayName` used to run just before the sign-in read.
   In the emulator (Node SDK), a read made while that write was still pending returned only `{displayName}`, so the
   migration merged against an empty account and wrote empty course fields. The write now runs after the sign-in read
   and merge. It is not known whether the browser SDK does the same; `main` has the old order. The migration test has
   a deliberate fault for it.
3. **The sign-in batch is not awaited by the screen:** the app shows the merged data at once; the markers wait for
   the batch (as 2.2 requires).
4. **Index exemptions for `courses`** cover the seven map and array course fields, not `resetAt` (see above).
5. **`tests/rules_emulator.py`** now takes the script to run (`migration.test.js <index.html>`); with no argument it
   runs the rules tests as before.

---

## Part 3 — Stage 2 course (`s2`, "Years 3–4 Review")

### 3.1 Phase 3a-1 (branch `feature/stage2-3a1`): units 1–8, hidden (until 3a-3)

- **Source.** The owner's Stage 2 content map (a spreadsheet kept out of the repo, under `tests/output/`): the 23
  Stage 2 rows of its "Content map" sheet in sheet order are units 1–23. All 23 numbers, titles, strands, outcomes and
  parts are in `UNITS_SPEC` in `tests/sympy_s2_bank.py`; Phase 3a-1 builds units 1–8 (Number and algebra). The map's
  level examples only show style and level: none is copied; seven questions that came close were reworded.
- **One source.** `content/s2.js` is written only by `python tests/sympy_s2_bank.py --write`, which also writes the
  s2 `version` in `index.html` and the generated part of `docs/s2-questions-review.md`. It reuses the s4 helpers
  (`hash_id`, the Node marking bridge, `version_of`) by import; `content/s4.js`, the s4 version and
  `docs/s4-questions-review.md` are unchanged.
- **Units** carry `part` (A = Year 3, B = Year 4, A/B = both) and `year` ("Year 3", "Year 4", "Years 3–4"). The home
  card of a unit with `part` shows its year on a line under the strand; s4 keeps its "Year 7"/"Year 8" headings and
  Year 9 shows neither (the Year 9 pixels suite checks it). Unit 7 is Part B: the map's check note says Part A has only
  the facts of 2, 4, 5 and 10.
- **Levels.** 8 L1, 8 L2 and 6 L3 a unit (176 questions); a practice set is 6 L1 + 5 L2 + 4 L3; the level names are
  "Level 1 — School level", "Level 2 — Two-step", "Level 3 — OC level".
- **Every L3 question is multiple choice** (`mc`, 5 options, `a` "A"–"E", exactly one right). The wrong options come
  from real mistakes computed in the generator (each with its reason in the review list), all 5 differ, and the hint
  ends "So the answer is C: …". The key letters are spread so each is used 5 to 12 times across the 48 (A 7, B 11,
  C 11, D 12, E 7).
- **Numbers.** Every number of 4 or more digits is written with a narrow no-break space (U+202F) as the thousands
  separator (4 307, 36 450), in questions, hints, answers, options and cards. A plain thin space (U+2009) let
  the browser break "2 850" over two lines at 320 px. The marking strips any space and the comma, so 4307, 4 307 and
  4,307 are all right; ".7" is an alt of 0.7, and money answers take $5.75 and 5.75 (whole dollars also $12.00).
  No marking change was needed, so there is no `docs/marking-3a1.md`.
- **Figures.** Only existing types: three number lines in unit 3 (two REQUIRED, one HELPFUL). No question was written
  without a figure it needs, and no figure type is missing for units 1–8.
- **No maths keypad** (PR #31 review): a course entry may have `keypad: false`; s2 has it. Its Practice and Review
  mistakes cards then show no symbol keypad and no "Tip: you can also type x^2, sqrt(5), pi" line; the answer box and
  Check button are unchanged. A course without the field (Year 9, s4) shows both as before (`y9_pixels_ui.py`,
  `s4_ui.py`). The Year 9 ability test keeps its keypad.
- **Typed-answer alts** (PR #31 review): a word answer with "thousand" and more words also takes a comma after
  "thousand", in every variant; a count of a thing the question names also takes "<number> <noun>", singular and
  plural (the noun given per question in the generator). No marking change.
- **Strategy tags** (PR #31 review): 16 tags: the map's 12, its three unit strategies "Number line", "Think about the
  remainder" and "Scaling", and "Work step by step" for a forward two-step question.
- **Hidden.** `ready: false`: no picker chip, `switchCourse('s2')` refuses, a saved `courseCurrent` of s2 opens
  Year 9, the parent view lists only ready courses, and nothing of s2 is synced or counted in the daily goal. No app
  code changed for this: every route already checks `ready`. Only the tests (and the gallery, from a test) open it,
  by setting `ready` in their own page.

### 3.2 Phase 3a-2 (branch `feature/stage2-3a2`): units 9–16, hidden (until 3a-3)

- **Units.** 9 Unit fractions on a number line (A), 10 Equivalent fractions; fractions above 1 (B), 11 Length (A/B),
  12 Position on grid maps (B), 13 Angles (A/B), 14 Shapes and their features (A: features and lines of symmetry, no
  perpendicular), 15 Combining, splitting and moving shapes (A/B), 16 Area (A/B): 176 more questions (352 in all), the
  same 8/8/6 a unit, 3–4 Summary cards a unit, the same generator and rules as 3a-1 and its review fixes.
- **Units 1–8 unchanged.** Every unit 1–8 line of `content/s2.js` is byte-identical to main's (only the old last line
  gained its comma). `place_keys` places the keys of units 1–8 first, on their own, exactly as before, then balances
  units 9–16 on top of those counts. The sympy suite and `s2-bank.test.js` both compare units 1–8 with origin/main.
- **Key spread.** Each of A–E is the key 12 to 26 times across the 96 L3 questions (units 1–8 stay A 7, B 11, C 11,
  D 12, E 7).
- **Answer kinds** in the generator, each made from its computed value and parsed back: `frac` (3/4), `mixed` (1 3/4,
  with `mixed: true` and `form: "mixed"`, only where the question says "Write it as a mixed number"), `len` (35 cm, with
  35cm, 35, 35 centimetres, .5 m and "2 m 45 cm" where natural), `area` (12 cm², with 12 cm2, 12, 12 squares, 12 square
  units, 12 square centimetres) and `cell` (C4; c4 and C 4 are right in the marking already). Angle and shape words
  are `kind: "word"` with `accept`. PR #32 review: US spellings, "cm squared", "sq m", fraction words in units 9–10
  ("three quarters", "a third"), "1/2 turn" and "straight line" are alts too.
- **Strict units (PR #32 review, `docs/marking-3a2.md`).** A course setting `strictUnits: true`, set for s2 only: a
  typed length or area unit must be the answer's or an alt's, or the answer is wrong with "Check the unit." ("4 mm" for
  4 cm, "10 m²" for 10 cm²). A bare number is marked as before. The marker finds a question's course from its ID
  prefix, so Year 9 and s4 marking do not change (marking-diff unchanged).
- **Figures.** Only existing types: 33 new figures (4 number lines in fractions and mixed numbers, 2 fraction models,
  6 grid maps, 4 angle figures, 3 clocks, 2 regular polygons, 12 squares grids). The figure-type suites
  (`figures-2b.test.js`, `figures-2b2.test.js`, `figures-2b3.test.js`) now include `content/s2.js`, so every s2 figure
  meets the same data and drawing rules as the fixtures, and `figure_labels_ui.py` checks them in both fonts. The
  questions that would need a figure the engine does not have (a ruler, lines of symmetry on a polygon, letters as
  shapes, two polygons in one figure) are written without one and listed under "Figure gaps (3a-2)" in
  `docs/s2-questions-review.md`.
- **Strategies.** The map's unit strategies "Use the same-size whole" (unit 10), "Visualise" (unit 13) and "Count
  systematically" (unit 14) are tags of their own (PR #32 review: 19 tags; 30 questions retagged from their stand-ins
  "Draw a diagram" or "Bar model", "Count in layers / Visualise" and "List systematically").
- **PR #32 review.** Unit 13 L2 "A triangle has one right angle. Can it also have an obtuse angle?" (it needs the angle
  sum of a triangle) is replaced by "Which angle is acute: a, b or c?" with an angle figure.

### 3.3 Phase 3a-3 (branch `feature/stage2-3a3`): units 17–23, figure swaps, s2 visible

- **Complete.** 17 Objects, models and nets, 18 Capacity and volume, 19 Mass, 20 Time (Measurement and space), 21
  Collecting data and drawing graphs, 22 Reading tables, dot plots and column graphs, 23 Chance experiments
  (Statistics and probability), all Part A/B: 154 more questions, 506 in all (23 units × 8 L1 + 8 L2 + 6 L3, 138 L3
  multiple choice), 3–4 Summary cards a unit. The same generator, rules and review fixes as 3a-1 and 3a-2; the map's
  "In scope" and "Check notes" are followed (volume only by counting 1 cm³ cubes, fractions of a kilogram 1/2, 1/4, 3/4
  in words in unit 19, no two-step chance experiment, every ruler 10 cm or shorter).
- **Figure swaps.** The figure gaps of 3a-2 that Phase 2b-4 filled: 3 unit 11 questions became ruler questions (one
  object not starting at 0) and the 4 words-only symmetry questions of unit 14 became polygon questions with dashed
  lines, each at its old level (the 2 L3 still multiple choice). Each new question has `replaces` in the generator and
  takes the old one's place; the old IDs are gone and are listed old → new in "3a-3 changes" in
  `docs/s2-questions-review.md`. s2 had never been offered, so no progress is lost. The ID tests allow exactly these:
  every other s2 ID on main is still here, and they pass before and after the merge. No other unit 1–16 question,
  key, hint or card changed (checked against main by the sympy suite and `s2-bank.test.js`).
- **Key spread.** Each of A–E is the key 20 to 36 times across the 138 L3 questions (A 26, B 29, C 29, D 28, E 26).
  Units 1–16 keep their keys: `place_keys` places units 1–8, then 9–16 with the replaced questions in their old places,
  then the 2 new unit 14 L3 questions and units 17–23.
- **Answer kinds** in the generator: `cap` (mL, L), `mass` (g, kg), `vol` (cm³), `dur` (s, min, h; "1 h 40 min") and
  `time` (a clock time, `kind: "time"` in the app, with "3 o'clock", "half past 7", "a quarter past 10" alts where the
  question allows words). When a question names the unit to answer in, only that unit is an alt; otherwise the other
  unit and the mixed form are too (3.5 kg: 3 1/2 kg, 3 500 g). Chance words are `kind: "word"`.
- **Marking (`docs/marking-3a3.md`).** `strictUnits` now also reads capacity, mass, volume and time units, and the
  typed amount must match an alt written in the same unit ("350 L" is not 0.35 L); a clock time in words is right when
  it is one of the question's own alts. Year 9 and s4 marking are unchanged (marking-diff: 0 changes).
- **Strategies.** 23 tags: the map's unit strategies "Balance reasoning" (19), "Read the scale" (21, also used for
  jugs, dials and clocks), "Find the missing value" (22) and "Use the fraction" (23) are new; unit 20's "Work forward
  step by step" is the existing "Work step by step".
- **Figures.** 107 s2 figures, all existing types: 64 new in units 17–23 (cubes, nets, jugs, dials, clocks, picture
  and column graphs, dot plots, tables, two-way tables, spinners as fraction circles) and the 7 swaps. Figures the
  units would need but the engine lacks (a pyramid solid, a balance scale, a tally chart, a column between grid lines,
  a labelled spinner) are listed under "Figure gaps (3a-3)".
- **Visible.** `ready: true`: s2 is in the course picker after Year 9 and Years 7–8, a saved `courseCurrent` of s2 opens
  it, it syncs to `users/{uid}/courses/s2` and counts toward the account-wide daily goal exactly like s4, and the parent
  view lists it for a student with s2 data. No app code changed for this (every route checks only `ready`), and
  firestore.rules do not restrict course IDs, so they are unchanged. `keypad: false` stays. The tests that expected s2
  hidden now check the visible behaviour, and Year 9 and s4 are checked to behave as before (picker order, start-up,
  pixel-identical Year 9 screens with the new chip switched off for the comparison).

### 3.4 Plan

- Figure types for the 3a-3 gaps, if wanted (each its own engine phase, like 2b-4).

## Part 4 — Stage 3 course (`s3`, "Years 5–6 Review")

### 4.1 Plan

- **Source.** The owner's content map (kept out of the repo, under `tests/output/`): the 24 Stage 3 rows of its
  "Content map" sheet in sheet order are units 1–24. All 24 numbers, titles, strands, outcomes and parts are in
  `UNITS_SPEC` in `tests/sympy_s3_bank.py`, so a unit's number never changes. Parts: A = Year 5, B = Year 6,
  A/B = Years 5–6.
- **Phases.** 3b-1 builds units 1–8 (Number and algebra), 3b-2 units 9–16, 3b-3 units 17–24. s3 was hidden
  (`ready: false`) until 3b-3, which made it visible as 3a-3 did for s2 (4.4).
- **Protractor.** No protractor figure. Unit 15 uses angpoint with given sizes; protractor reading is a known gap
  (repo owner, Phase 3b-2).

### 4.2 Phase 3b-1 (branch `feature/stage3-3b1`): units 1–8, hidden (until 3b-3)

- **One source.** `content/s3.js` is written only by `python tests/sympy_s3_bank.py --write`, which also writes the
  s3 `version` in `index.html` and the generated part of `docs/s3-questions-review.md`. It imports the s2 and s4
  helpers (`sympy_s2_bank.py`, `sympy_s4_bank.py`) unchanged; `content/s2.js`, `content/s4.js`, their versions and
  review lists stay byte-identical (checked against main by the s3 sympy suite), and both generators' check modes pass.
- **IDs:** `"s3-" + hashId("s3|" + (idq or q))`, like every course.
- **Levels.** 8 L1, 8 L2 and 6 L3 a unit (176 questions); practice set 6 L1 + 5 L2 + 4 L3; level names as s2. Every
  L3 is multiple choice with 5 options from real mistakes; each letter is the key 5 to 14 times across the 48
  (A 8, B 12, C 8, D 12, E 8). 3 or 4 Summary cards a unit.
- **Scope.** The map's "In scope" and "Check notes": percentages in unit 4 (Part B); unit 7 (Part A) multiplies at most
  4 digits × 1 digit or 2–3 digits × 2 digits; in unit 8 every division by a 2-digit number is worked by halving or
  doubling both numbers, or by simplifying first (the hint shows it).
- **Numbers and answers.** U+202F as the thousands separator, as s2. New answer kinds in the generator: negative
  numbers (−5 with "-5", "negative 5", "minus 5"; "5" wrong), temperatures (−5 °C), percentages (25% with "25 percent",
  "25 per cent" and "25"; every such question says "as a percentage"), and rounding answers (only the rounded value;
  the generator checks every "Round …" question has its unrounded value as a wrong form).
- **Marking (`docs/marking-3b1.md`).** New course setting `strictPercent` (s3 only): a typed "%", "percent" or
  "per cent" is wrong unless the answer or an alt has one, so "0.4%" is no longer right for 0.4. `strictUnits` is set
  for s3 too. Year 9, s4 and s2 marking are unchanged (marking-diff: 0 changes; `pctClash` false for every Year 9, s4
  and s2 answer and alt).
- **Strategies.** 25 tags: the s2 list and the map's unit strategies "Lowest common multiple" (unit 7) and "Simplify
  before calculating" (unit 8).
- **Figures.** 4, all existing types: 3 number lines (units 2 and 3) and 1 hundred grid (`squares`, unit 4). No
  figure gaps for units 1–8.
- **Hidden.** `ready: false`, `keypad: false`: no picker chip, `switchCourse('s3')` refuses, a saved `courseCurrent`
  of s3 opens Year 9, the parent view lists only ready courses, nothing of s3 is synced or counted in the daily goal.
  No app code changed for this. The tests open it by setting `ready` in their own page.
- **Tests.** `tests/s3-bank.test.js`, `tests/sympy_s3_bank.py` (check mode), `tests/s3_ui.py`; the figure suites and
  `tests/figure_labels_ui.py` (both fonts) cover every s3 figure. The ID-stability check against the base ref
  (`S3_BASE_REF`, default origin/main) is skipped with a note while it has no `content/s3.js`; its deliberate fault
  uses a synthetic main, so every check passes before and after the merge.

### 4.3 Phase 3b-2 (branch `feature/stage3-3b2`): units 9–16, hidden (until 3b-3)

- **Units** (the map's rows, checked: number, title, outcome, part and strand match): 9 Number sentences; order of
  operations (MA3-MR-02, B), 10 Comparing; same-denominator addition (MA3-RQF-01, A), 11 Related denominators;
  fraction of a quantity (MA3-RQF-01, MA3-RQF-02, B), 12 Coordinates (first quadrant) (MA3-GM-01, A), 13 Coordinates
  (four quadrants) (MA3-GM-01, B), 14 Length, perimeter and metric units (MA3-GM-02, A/B), 15 Angles (MA3-GM-03, A/B),
  16 Properties and transformations (MA3-2DS-01, A/B). Units 9–11 are Number and algebra, 12–16 Measurement and space.
  The map's Year column says "Years 5–6" on every row; the year shown comes from the part, as in 3b-1.
- **Levels.** 176 more questions (352 in all), 8 L1 + 8 L2 + 6 L3 a unit; every L3 multiple choice with 5 options from
  real mistakes. Keys of units 9–16: A 11, B 7, C 14, D 6, E 10 (5 to 14 each); over all 96: A 19, B 19, C 22, D 18,
  E 18. `place_keys` places units 1–8 first and on their own, exactly as in 3b-1, then units 9–16 on top. 3 or 4
  Summary cards a unit.
- **Units 1–8 unchanged.** Every question, answer, alt, option, key, hint, figure and card of units 1–8 is
  byte-identical to main (`e1cd887`): checked by the sympy suite and by `s3-bank.test.js` against the base ref; a
  changed unit 1–8 question is a deliberate fault in both.
- **Answer kinds** (generator): angles (120° with "120", "120 degrees" and "120 deg"), points ("(3, −2)" with
  "3, −2"; the swapped "(−2, 3)" is wrong), mixed numbers ("1 2/9" with "1 and 2/9"; where the question asks for a
  mixed number, `form: "mixed"`). No marking change: the marker already strips "°" and "degrees", and "120°" does not
  clash with `strictUnits` or `strictPercent` ("120%" is wrong, "120 cm" gets "Check the unit."). No
  `docs/marking-3b2.md`.
- **Figures** (existing types only, 35 new): unit 10 a fraction bar; unit 12 ten numbered grids, unit 13 eight (the
  Stage 3 "Use the grid" exception, docs/diagram-audit.md 5.13: REQUIRED, `read: true`, points labelled with their
  letter only); unit 14 two rulers and two rectilinear shapes; unit 15 ten `angpoint` figures (given sizes, drawn to
  scale within 1°, the unknown a letter or "?"); unit 16 two polygons (a regular hexagon, a kite with equal-side ticks),
  two `squares` figures (a reflection in a dashed line, a T-shape) and a grid map. No figure gaps: every
  transformation question is answered from an existing figure or in words.
- **Strategies.** 26 tags: one new, "Benchmark fractions" (the map's unit 10 strategy).
- **Tests.** The s3 suites cover units 1–16: counts, IDs, multiple choice, the key spread of each phase and of all 96,
  every answer and alt, student forms (angles and points too), hints, tags, cards, practice set, figures (the grid and
  angle rules), units 1–8 unchanged. New deliberate faults: an unknown angle labelled with its size, a grid point
  labelled with its coordinates, a changed unit 1–8 question. `figure_labels_ui.py` measures the s3 grids with
  `MEASURE_S3` (5.13); figures-2b4 allows its new kinds in s3.

### 4.4 Phase 3b-3 (branch `feature/stage3-3b3`): units 17–24, s3 complete and visible

- **Units** (the map's rows): 17 Area of rectangles (MA3-2DS-02, A), 18 Area of parallelograms and triangles
  (MA3-2DS-03, B), 19 Prisms, pyramids and nets (MA3-3DS-01, A/B), 20 Volume and capacity (MA3-3DS-02, A/B), 21 Mass
  (MA3-NSM-01, A/B), 22 12- and 24-hour time; duration (MA3-NSM-02, A/B), 23 Graphs with scales; line graphs and
  timelines (MA3-DATA-01, MA3-DATA-02, A/B), 24 Chance experiments; probability from 0 to 1 (MA3-CHAN-01, A/B). Units
  17–22 are Measurement and space, 23–24 Statistics and probability. In scope as the map says: cm², m² and hectares;
  areas by splitting and rearranging; volume in cm³ and m³, capacity units and displacement (the map's tank-in-litres
  question kept as an L2 skill with new numbers; unit 20's Summary teaches 1 cm³ = 1 mL); choosing and converting g,
  kg and t; 12- and 24-hour time, timetables and durations; scales, line graphs and timelines; equally likely
  outcomes, probability as a fraction, decimal or percentage, observed vs expected, and no two-step experiments.
- **Levels.** 176 more questions (528 in all), 8 L1 + 8 L2 + 6 L3 a unit. Keys of units 17–24: A 8, B 8, C 14, D 9,
  E 9 (5 to 14 each); units 1–16 unchanged (A 19, B 19, C 22, D 18, E 18); all 144: A 27, B 27, C 36, D 27, E 27
  (22 to 36 each). `place_keys` places units 1–8, then 9–16, exactly as before, then 17–24.
- **Units 1–16 unchanged** (byte-identical to main `c31522f`; checked by the sympy suite and `s3-bank.test.js` against
  the base ref, with deliberate faults for a changed unit 1–8 and 9–16 question).
- **Answer kinds and marking** (`docs/marking-3b3.md`): areas, volumes, capacities and masses with their units (alts in
  the other unit of the family unless the question names one); durations as in s2; times with `clock: 24` or
  `clock: 12`; probabilities with their decimal, "%" and "1 in n" forms; chance words; half symbols. Marker changes,
  each s3-only: `strictMeasures` (ha, m³, kL and t read as units; a bare number right only in the answer's own unit),
  the `clock` field, and the "%" rule made two-way (a value right only through a form of its own kind). Year 9, s4 and
  s2: marking-diff 0 changes; every Year 9, s4 and s2 form (47 355) marked as by main's page.
- **Strategies.** 32 tags: six new from the map ("Subtract areas", "Split and rearrange", "Displacement", "Unit rate",
  "Find the rate", "Expected = probability × trials").
- **Figures** (existing types only, 40 new): `quad`, `tri` and `rtri` for areas (to scale, base and height marked), a
  `squares` figure and a rectilinear shape (17, 18); five nets (19); three `solid` boxes and cubes and a jug (20); a
  dial (21); a clock and three timetables (`freqtable` with a caption, 22); column graphs, picture graphs with
  many-to-one keys and half symbols, dot plots, line graphs and timelines (23; ages rather than years, so no 4-digit
  numbers); a fraction circle as a one-colour spinner (24). Figure gaps (3b-3), listed in `docs/s3-questions-review.md`
  and written in words: a spinner with several colours, a pyramid as a solid, a balance scale; and the known protractor
  gap (unit 15).
- **Visible.** `ready: true` (still `keypad: false`, `strictUnits`, `strictPercent`): the picker shows Year 9, Years
  7–8, Years 3–4 and Years 5–6 (they wrap at 320 px; nothing cut off), a saved `courseCurrent` of s3 opens it, and s3
  is saved, synced and counted in the daily goal exactly like s2 (no code names s3). No change to `firestore.rules`.
  The tests that expected s3 hidden now check it visible, and check Year 9, s4 and s2 as before (`course-layer`,
  `course_ui`, `s2-bank`, `s2_ui`, `s4_ui`; `y9_pixels_ui` handles the new chip as it did s2's). With `--live` before the
  merge, main's page still hides s3, so each such check runs the hidden form there.
- **Tests.** The s3 suites cover all 24 units; new checks for the new kinds, the key spread over 144, the side-by-side
  marking of Year 9, s4 and s2, and the visible course; `figure_labels_ui.py` measures every new s3 figure in both
  fonts; `s3_ui.py` takes a 320 px screenshot of every figure of units 17–24 in light and dark.

## Part 5 — Course picker and home page

### 5.1 Picker order and topics by year (branch `fix/picker-order-year-groups`, UI only)

- **Picker order.** The picker and the Parent view's course chips show the courses youngest first: Years 3–4 (s2),
  Years 5–6 (s3), Years 7–8 (s4), Year 9 (`PICK_ORDER`; `readyCourses()` sorts by it, a course not listed comes last in
  `COURSES` order). `COURSES` itself is unchanged, so Year 9 is still the start-up course for an account or device with
  no saved course; a saved `courseCurrent`, `lastCourse` and sync are unchanged (the rest of the script is main's, byte
  for byte: tests/picker-order.test.js).
- **Topics by year.** A course whose units have `part` (s2, s3) shows its unit cards under headings in the order part A,
  A/B, B: "Year 3 topics", "Years 3–4 topics", "Year 4 topics" (s2) and "Year 5 topics", "Years 5–6 topics", "Year 6
  topics" (s3), the heading text being the units' `year` plus " topics". Unit-number order inside each group; "Unit N"
  labels kept; a group with no units has no heading; the per-card year line is gone (the heading replaces it). Year 9
  and s4 (no `part`) render as before (s4 keeps its "Year 7" and "Year 8" headings).
- **Next unit.** The app has no "next unit" or "continue" suggestion, so nothing else follows the shown order.
- **Tests.** `picker-order.test.js` (new); `s2_ui.py` and `s3_ui.py` check the headings, their order, the units under
  each (from `part`), no empty heading, no year line, nothing cut off at 320 px and the picker order; `s4_ui.py`,
  `s2-bank`, `s3-bank` check the new order; `y9_pixels_ui.py` sets main's chip order on this page for the pixel
  comparison and checks that the only picker change is the order (same chips, text, width and height).

## Part 6 — Year 10 course (`y10`, "Year 10 Maths")

### 6.1 Plan and PR 1 "y10-shell" (branch `feature/y10-shell`, PR #48)

- **Plan in one line:** Year 10 is built in 8 PRs, and this is PR 1 of 8: the course entry, 4 review units (ICE-EM Year 10
  Ch 1–4, used for topics only), the Extension switch (no Extension unit yet); the rest of the units, the Extension units, then
  the ability test and the mock test (PR 8) follow.
- **Course entry (`COURSES`):** `{id:'y10', title:'Year 10 Maths', navTitle:'Year 10', short:'Year 10', ready:true,
  file:'content/y10.js', version:<first 10 hex of the file's sha256>, unitWord:'units'}`. No ability test, no mock test, no strict
  marking flags, the maths keypad as Year 9. `PICK_ORDER` is `s2, s3, s4, y9, y10` (Year 10 after Year 9); `COURSES[0]` stays Year 9.
  Question IDs are `y10-` + hashId("y10|" + text) (section 2.3).
- **Units:** the unit `id` is the ICE-EM Year 10 chapter number, so later units are 5–9 and 11–20 and the ids are not
  consecutive. PR 1: id 1 "Consumer arithmetic", 2 "Review of surds", 3 "Algebra review", 4 "Lines and linear equations"
  (`num` "Unit 1" to "Unit 4"; fields id, num, title, concepts, questionPool; no strand). Each has 17 questions (A5 B5 C4 D3;
  the set is 5 A + 5 B + 3 C + 2 D, labelled "Section A–D" as in Year 9) and 3 Summary cards. The owner approved the 68
  questions and 12 cards on 2026-12-20. The Core and Advanced tags exist only in `docs/y10-questions-review.md`.
- **Content source:** `content/y10.js` is written only by `python tests/sympy_y10_bank.py --write` (also the y10 version in
  `index.html` and the generated part of `docs/y10-questions-review.md`). Each answer is computed there with sympy from the
  numbers in the question, never copied; every answer, alt and approved "ok" form is parsed back and compared, every "no"
  form must differ in value or (a surd) in form; the computed ID must equal the approved one.
- **Extension units and the switch:** a unit with `ext: true` is an Extension unit (title "Extension: …"). The Me page has a
  section "Show Extension units (harder, for Extension 1)" with On and Off chips (like Diagrams), only for a course with at least
  one Extension unit. State: the course field `extOn` (in `COURSE_FIELDS`, never in `LEGACY_FIELDS`), saved per course in
  `users/{uid}/courses/{id}` and, signed out, in local storage (`y10extOn`); only `true` is on; absent or any other value is off;
  `mergeData` keeps the first side's boolean. While off the Extension units are hidden from the Home list, the progress
  total, Review mistakes (card, list, chips), the study plan and the Parent view; while on they are at the end of the Home list,
  marked "Extension". Hiding deletes nothing. If the switch is turned off while an Extension unit's page is open, the app goes back
  to Home. The Parent view shows "Extension units: On/Off" for a course with Extension units, and their progress only when on.
  A course without an Extension unit saves no `extOn` and shows no section (all current courses). No Firestore rules or index change.
- **Tests:** `y10-bank.test.js`, `y10-extension.test.js` (with the TEST-ONLY fixture unit `tests/fixtures/y10-ext-unit.js`),
  `y10_ui.py`, `sympy_y10_bank.py`. Narrow changes for the fifth course and the new field: `course-layer.test.js`,
  `picker-order.test.js`, `s2-bank.test.js`, `s3-bank.test.js`, `course_ui.py` (see CHANGELOG).
- **Known limits:** no Extension unit yet; no ability test or mock test for Year 10 yet (PR 8). (Three approved questions that matched an
  existing Year 9 question were replaced before the merge.)

### 6.2 PR 2 "y10-quadratics" (branch `feature/y10-quadratics`, PR #49): units 5 and 7

- **This is PR 2 of 8.** Two units are added to the four of PR 1: id 5 "Quadratic equations" (`num` "Unit 5") and id 7 "The parabola"
  (`num` "Unit 7"). The unit id is still the ICE-EM Year 10 chapter number, so there is **no Unit 6 until PR 3**. Order on Home: 1, 2,
  3, 4, 5, 7. Each new unit has 33 questions (A10 B10 C7 D6; the Practice set is still 5 A + 5 B + 3 C + 2 D) and 4 Summary cards;
  units 1-4 are unchanged (17 questions, 3 cards). Course total: 134 questions, 20 cards. The owner approved the content on 2026-12-20.
- **Content:** still only `tests/sympy_y10_bank.py --write` (PR 1's lines are unchanged; the new data follows them). New answer kinds
  computed and compared there: a set of solutions (with ± and surds), a rounded pair, a point with fractions, an equation compared
  after expanding, named values (b = −6, c = 7), a word (maximum), an inequality as a set of intervals, a count of solutions and a
  y-intercept. Question key order is s, q, a, alts, h, then `kind` and `accept` (question 37, the one word question) and `fig`
  (question 43, "Use the graph of y = x² − 2x − 3 to solve …": the Year 9 grid figure, `read: true`, copied exactly; the figure engine is
  not changed).
- **Marking:** one small rule for compound inequalities (docs/marking-ineq.md); no other marking change.
- **Tests:** `y10-bank.test.js` (6 units, 134 questions, 20 cards), `marking-ineq.test.js` (new), `y10_ui.py` (Unit 5 and Unit 7, a surd
  answer, inequality answers, the graph), `sympy_y10_bank.py`; narrow count changes in `y10-extension.test.js` (the review-unit
  count is read from the page).
- **Known limits:** (PR 3 has since added Unit 6 and the first Extension unit; see 6.3.) No ability test or mock test (PR 8). `−4 < m < 4` with spaces
  and a plain hyphen is marked wrong ("m" read as metres; Year 10 Ch 4 and Ch 11 use m for gradient; later list). At 320 px some
  expressions wrap at their spaces in questions, hints and cards (the text is approved and unchanged); the graph of question 43 has
  crowded negative x numbers (−3, −2) on the engine's grid.

### 6.3 PR 3 "y10-measure-trig" (branch `feature/y10-measure-trig`): units 6, 8, 12 and the Extension unit 108

- **This is PR 3 of 8.** Four units are added: id 6 "Surface area and volume" (33 questions, 4 cards), id 8 "Review of congruence and similarity" (17, 3),
  id 12 "Further trigonometry" (33, 4) and the first real Extension unit, id 108 "Extension: Congruence and similarity proofs" (`num` "Unit 8 Ext", `ext: true`,
  17 multiple-choice questions A/B/C/D, key counts A4 B4 C5 D4, 3 cards). Course total: 10 units, 234 questions, 34 cards. Home order (switch off): 1, 2, 3, 4, 5, 6, 7, 8, 12 (nine
  units); switch on: unit 108 is last. The owner approved the content and the figure plan on 2026-12-22. Questions are written in `BANK_JSONL` in the order the owner gave
  them (the 100 new rows follow the 134 older ones); `content/y10.js` has the units in the order above.
- **Content:** still only `tests/sympy_y10_bank.py --write`. New computed kinds: an exact value in π, a value to N decimal places or degrees, a ratio, a surd expression, a pair of degrees (the ambiguous case),
  a yes or no word, and a multiple-choice key (the keyed option is the computed answer, the hint ends "So the answer is X: <option>."). Every figure label is copied from the question text, with no exception (review fix: question 21, the water tank, has no figure, because its radius is a step of the working).
- **Extension switch:** no code change. Year 10 now has a unit with `ext: true`, so the Me page shows the section (Off by default); unit 108 is hidden from Home, the progress total, Review mistakes,
  the study plan, the practise-all list and the Parent view while off, and is last and marked "Extension" while on (tests/y10-extension.test.js, tests/y10_ui.py). Multiple choice uses the existing
  `mcCard` and `checkChoice` (letters A to D here; no answer box). The tip text "press A–E" is unchanged, a minor wording nit with 4 options.
- **Figures (the only engine change):** the `pyramid` solid and the `diag`, `base` and `ang` options on box and cube (docs/diagram-audit.md 5.12). 10 figures: 7 pyramids (questions 1, 11, 17, 20, 23, 30, 99), a box with its diagonal (87), a cube
  with diagonal, base diagonal and angle (97), and the rectangle of question 43, which the existing quad engine already draws with its angle mark (`angs` kept, engine unchanged). Every existing solid is byte for byte as before.
- **Differences from the owner's figure plan:** the cube's diagonal uses the mirror corner pair; question 30's `edge` label is on the right-hand outline edge (the front-right edge is interior, with no room); a pyramid's height is clamped to 1.2 times its base
  ("Not to scale", question 1); a height label that does not fit beside a narrow pyramid is written on a left dimension line.
- **Tests:** `y10-bank.test.js` (10 units, 234 IDs, multiple choice by the real choice check), `y10-extension.test.js` (Year 10 as shipped), `y10_ui.py`, `y10-figures.test.js` (new), `sympy_y10_bank.py` (81 checks, 14 deliberate faults).
- **Known limits:** composite solids, bearings and 3D towers have no figure; the Extension unit has no figures; no ability test or mock test for Year 10 (PR 8).

### 6.4 PR 4 "y10-exp-log" (branch `feature/y10-exp-log`): units 9 and 14

- **This is PR 4 of 8.** Two units are added: id 9 "Indices, exponentials and logarithms 1" (ICE-EM Ch 9) and id 14 "Indices, exponentials and logarithms 2" (Ch 14), each 33 questions (A10 B10 C7 D6) and 4 cards:
  66 questions and 8 cards, owner-approved on 2026-12-22. Course total: 12 units (11 review units and the Extension unit 108), 300 questions, 42 cards. Home order (switch off): 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 14.
  No Extension unit in this PR. The new rows follow the older ones in `BANK_JSONL`; `content/y10.js` has the units in chapter order.
- **Owner decisions.** (1) Exponential and log curves are added to the grid figure (docs/diagram-audit.md 5.15) for questions 17, 26, 51 and 59. (2) No question asks the student to type a logarithm:
  answers are numbers or expressions, and questions 40 and 42 of the draft (unit 14) are multiple choice (keys C and D). Marking and the keypad are unchanged.
- **Content:** only `tests/sympy_y10_bank.py --write`. New computed kinds: scientific notation (mantissa from 1 up to 10), two consecutive whole numbers, an x-intercept, a number rounded to N decimal places
  from logarithms, an expression in p and q, and `y = …` without logs. Every answer is computed with sympy from the numbers of the question; all 66 equal the draft's.
- **Marking: no code change.** The draft listed some other right forms that the app does not accept as typed (`3.08x10^-4`, `2.4x10^4`, `5x10^8`, `(0, 5)`, `(1, 0)`, `32 000 bacteria`, `17 911 people`, `4, 5`, `4<x<5`);
  they are stored as `alts` (the existing mechanism). Every wrong form of the draft is still wrong. `4<x<5` is a double inequality, so `tests/marking-ineq.test.js` now counts 7 Year 10 questions with a compound answer (was 6).
- **Tests:** `y10-bank.test.js` (12 units, 300 IDs, 19 multiple-choice questions), `y10-extension.test.js`, `y10_ui.py`, `sympy_y10_bank.py` (the new kinds and 4 more deliberate faults), `y10-curves.test.js` (new).
- **Known limits:** no ability test or mock test for Year 10 (PR 8); no hand-sketched graphs, proofs of the log laws or simultaneous exponential equations.

### 6.5 PR 5 "y10-curves-chance" (branch `feature/y10-curves-chance`): units 11, 15 and 16

- **This is PR 5 of 8.** Three units are added: id 11 "Circles, hyperbolas and simultaneous equations" (ICE-EM Ch 11), id 15 "Probability" (Ch 15) and id 16 "Direct and inverse proportion" (Ch 16), each 33 questions (A10 B10 C7 D6)
  and 4 cards: 99 questions and 12 cards, owner-approved on 2026-12-23. Course total: 15 units (14 review units and the Extension unit 108), 399 questions, 54 cards. Home order (switch off): 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16.
  No new Extension unit. `pick` stays A5 B5 C3 D2. The new rows follow the PR 4 rows in `BANK_JSONL`; `content/y10.js` has the units in chapter order.
- **Owner decisions.** (1) Hyperbolas and shaded regions are added to the grid figure (docs/diagram-audit.md 5.16), for questions 9, 20, 27 and 32 of Unit 11 (and the circle of question 12 uses the existing circle). (2) No marking change:
  other orders of a circle equation or of a pair of points are stored as `alts`.
- **Content:** only `tests/sympy_y10_bank.py --write`. New computed kinds: a circle equation (the two brackets in either order, the right side as a number or as 7², or the expanded form: the two sides differ from the computed circle only by zero),
  a point, two points, an asymptote, `a = …, k = …`, a formula with or without its left side (`xy = 60` also), inside / on / outside, and multiple choice by testing points, the shaded region or the product xy.
  Every answer is computed with sympy (or by counting outcomes with exact fractions) from the numbers of the question; all 99 equal the draft's. 5 multiple-choice questions (10 C, 20 A, 27 B in Unit 11; 43 D in Unit 15; 71 B in Unit 16),
  4 questions with `kind: "word"` in the course (the older "maximum" and "yes" ones and 8 and 47), 11 figures (5 grids, a two-way table, 2 trees, 2 Venn diagrams, a line graph).
- **Tests:** `y10-bank.test.js` (15 units, 399 IDs, 24 multiple-choice questions), `y10-extension.test.js` (14 units with the switch off, 15 on), `y10-curves.test.js`, `y10-regions.test.js` (new), `y10_ui.py`, `sympy_y10_bank.py` (the new kinds and 6 more deliberate faults).
- **Known limits:** no ability test or mock test for Year 10 (PR 8); no sketching of graphs; a circle equation in another form (for example with all terms on one side) is marked wrong unless it is stored as an alt.

### 6.6 PR 6 "y10-statistics" (branch `feature/y10-statistics`): unit 18

- **This is PR 6 of 8.** One unit is added: id 18 "Statistics" (ICE-EM Ch 18), 33 questions (A10 B10 C7 D6) and 4 cards, owner-approved on 2026-12-23. Course total: 16 units (15 review units and the Extension unit 108), 432 questions, 58 cards.
  Home order (switch off): 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 18. No new Extension unit. `pick` stays A5 B5 C3 D2. The new rows follow the PR 5 rows in `BANK_JSONL`; `content/y10.js` has the units in chapter order (18 before 108).
- **Owner decisions.** (1) Box plots and scatter plots are added to the data figures (docs/figures-2b.md i and j). (2) The 1.5 × IQR outlier rule is kept (questions 14, 15 and 31, tag Advanced). (3) The standard deviation is the population one
  (divide by n, the calculator's σ), to 1 decimal place; the sample value (divide by n − 1) is a "no" form.
- **Content:** only `tests/sympy_y10_bank.py --write`. Quartiles use the ICE-EM method (the median is left out of both halves when the number of values is odd), computed by our own function, not a library one. 3 multiple-choice questions
  (7 D, 9 B, 16 C), 2 questions with `kind: "word"` (22 Maths, 25 extrapolation), 11 figures (4 box plots, 2 scatter plots, a stem-and-leaf plot, 2 frequency tables, a dot plot, a line graph). Marking is unchanged (the forms
  `Q1=`, `Q3=`, `IQR=`, `σ=`, `x=`, `y=`, units and "x=11, y=25" in either order are read by the existing marker).
- **Tests:** `y10-bank.test.js` (16 units, 432 IDs, 27 multiple-choice questions), `y10-extension.test.js` (15 units with the switch off, 16 on), `y10-statfigs.test.js` (new), `y10_ui.py`, `sympy_y10_bank.py` (the new checks and 9 more deliberate faults).
- **Known limits:** the student does not draw box plots or lines of best fit; some calculators and spreadsheets use another quartile method and can give a different answer from the ICE-EM one.

### 6.7 PR 7a "y10-functions" (branch `feature/y10-functions`): units 17, 19 and 20

- **This is PR 7a of 8.** PR 7 was split (owner decision, 2026-12-24): 7a adds the three review units; 7b adds the Extension units 113, 117 and 120 and a circle geometry figure. Three units are added: id 17 "Polynomials",
  id 19 "Trigonometric functions" and id 20 "Functions" (ICE-EM Ch 17, 19 and 20), each 33 questions (A10 B10 C7 D6) and 4 cards, owner-approved on 2026-12-24. Course total: 19 units (18 review units and the Extension unit 108), 531 questions,
  70 cards. Home order (switch off): 1-9, 11, 12, 14-20 (unit 17 goes before unit 18). No new Extension unit. `pick` stays A5 B5 C3 D2. The new rows follow the PR 6 rows in `BANK_JSONL`; `content/y10.js` has the units in chapter order.
- **Owner decisions.** (1) PR 7 is split into 7a and 7b. (2) Polynomial curves, sin and cos graphs and the unit circle (axes on the circle figure) are added to the figures (docs/figures-2b.md k, l and m). (3) Unit 19 uses degrees,
  with 4 questions in radians (51, 52, 59 and 66).
- **Content:** only `tests/sympy_y10_bank.py --write`; every answer is computed from the numbers of the question or its figure. New answer kinds: a number with a prefix (`f(−2)=`, `P(−2)=`, `h=`, `t=`, `tan θ=`), a fully factorised product (a quadratic factor is a "no" form),
  a set of inequalities in x, y, t or A (end points kept; `x≠1` in the alts of question 30), a set of whole degrees from 0 to 360 (every solution tested, one missing is a "no" form), a set of radians, an angle in radians, −sin 20°, a point with or without brackets,
  `y = …` with `<sup>` or `^`. 4 multiple-choice questions (7 C, 18 B, 35 D, 73 C), 1 word question (34), 7 figures (3 polynomial curves, the unit circle with axes, 2 trigonometric graphs, a parabola). Marking is unchanged.
- **Tests:** `y10-funcfigs.test.js` (new), `y10-bank.test.js` (19 units, 531 IDs, 31 multiple-choice and 7 word questions, 500 typed), `y10-extension.test.js` (18 units with the switch off, 19 on), `y10-regions.test.js` and `y10-statfigs.test.js`
  (the same-as-main check skips only the figures main cannot draw), `marking-ineq.test.js` (19 questions with a compound-inequality answer), `y10_ui.py`, `sympy_y10_bank.py` (the new checks and 17 more deliberate faults).
- **Known limits:** the student does not draw graphs; trigonometric equations use x, because the marker does not read "θ=30° or θ=150°" as a set of solutions; ≠ is not on the keypad, so no question needs it (question 30 stores it only as an alt).

### 6.8 PR 7b "y10-extensions" (branch `feature/y10-extensions`): units 113, 117 and 120

- **This is PR 7b of 8 and completes PR 7.** Three Extension units are added, one for each of ICE-EM Ch 13, 17 and 20: id 113 "Extension: Circle geometry" ("Unit 13 Ext"), id 117 "Extension: Polynomial division and theorems" ("Unit 17 Ext") and
  id 120 "Extension: Inverse and composite functions" ("Unit 20 Ext"), each 17 questions (A5 B5 C4 D3) and 3 cards, owner-approved on 2026-12-24. Course total: 22 units (18 review units and 4 Extension units 108, 113, 117, 120, last in that order),
  582 questions, 79 cards. The Extension switch code is unchanged (it hides every unit with `ext: true`). `pick` stays A5 B5 C3 D2. PR 8 is the Year 10 ability test and mock test.
- **Owner decisions.** (1) Three separate Extension units, one for each chapter (13, 17, 20). (2) A circle geometry figure is added (docs/figures-2b.md n).
- **Content:** only `tests/sympy_y10_bank.py --write`. New answer kinds: a number with a name before it (`g(13)=`, `g(f(4))=`), an inverse function (`y=`, `f⁻¹(x)=`, `f^−1(x)=`, `f<sup>−1</sup>(x)=`, `g(x)=` or nothing). 6 multiple-choice questions (11 A, 12 D, 13 B, 20 D, 39 C, 47 B), 14 figures. Marking is unchanged.
- **Known limits:** no written proofs; the proof steps are multiple choice (11, 12, 13).
- **Tests:** `y10-circlefigs.test.js` (new), `y10-bank.test.js`, `y10-extension.test.js`, `y10-funcfigs.test.js`, `y10-statfigs.test.js`, `y10-regions.test.js`, `marking-ineq.test.js`, `y10_ui.py`, `sympy_y10_bank.py`, `run-all.py`.

### 6.9 "y10-summary-cards" (branch `feature/y10-summary-cards`): diagrams, step-by-step examples and videos on the Summary cards

- Owner-approved 2026-12-24. 67 of the 79 Year 10 Summary cards change: 54 get a diagram (57 figures), 23 a step-by-step example and 22 one optional YouTube link. The other 12 cards and all 582 questions and IDs are unchanged. Y10 version `78538c15eb`.
- **Data.** `SUMMARY_JSONL` in `tests/sympy_y10_bank.py`: one JSON line per changed card, found by `unit` and `title` (`worked` = a new short example, `tip` = [old, new], `figs` and `cap` = diagrams and caption, `row` = side by side, `late` = after the example, `sfig` and `scap` = a diagram for the steps, `steps` = title and lines, `video`). `CARDS_JSONL` keeps the text of the first version. `content/y10.js` is still written only by `--write`; a card with diagrams has `figs` as its last field.
- **Card layout.** note, [diagrams and caption], worked example, [step diagram, caption and step box], tip, [video link] ("Area and 3D problems": the diagram comes after the example). With "Show diagrams" off the diagrams and captions are hidden; step boxes and video links stay.
- **Rules.** docs/claude-rules.md "Marking" (Summary card rules). Videos are a plain link (no embed, no iframe, nothing loaded from YouTube until the student taps), 22 in all; `python tests/check_videos.py` checks them (internet needed, not in run-all).
- **Next step (not started).** The same for Year 9, then Stages 2 to 4. No videos in Stage 2 and Stage 3 for now.

### 6.10 PR 8a "y10-ability" (branch `feature/y10-ability`): the Year 10 ability test and study plan

- Owner-approved 2026-12-25. This is PR 8a of the last Year 10 step; **PR 8b is the OC-style mock test** (not in this PR). Details: docs/ability-test.md "Year 10".
- 5 parts, the 18 main units, its own dependency map and bank (162 questions, `content/y10-ability.js`, loaded only when a part starts), and the new rating "Not learnt yet". Weak and Developing units link to Year 9 chapters; Strong units link to their Extension unit when the switch is on.
- `cleanAbility` finds a saved test's course from its question IDs (`abKind`), never from the open course.
- No Firestore rules or index change; no deploy.

### 6.11 PR 8b "y10-mock" (branch `feature/y10-mock`): the Year 10 mock test

- Owner-approved 2026-12-25. **This PR ends the Year 10 plan (PR 8 of 8).** Details: docs/mock-test-y10.md.
- Course setting `mock: 'y10'` (the OC mock test keeps `mock: true`). 3 fixed mock tests (A, B, C), 2 papers each, 15 typed questions, 30 minutes or untimed; 90 questions in `content/y10-mock.js` (version `5430ce5cec`), loaded only when a paper starts, resumes or is reviewed.
- Results go in the course field `mockTests` with a `paper` field; the kind of a saved result is read from that field, never from the open course (sync cleans every course while another is open). No rules or index change.
- Owner decisions: two papers of 30 minutes (3 A, 5 B, 4 C, 3 D); fixed papers; typed answers, calculator allowed; no Extension units; results do not count toward Today or the goal and do not go into Review mistakes.

### 6.12 "y9-summary-cards" (branch `feature/y9-summary-cards`): the same for the Year 9 Summary cards

- Owner-approved 2026-12-25. 45 of the 55 Year 9 cards change and 3 are new (58): 19 cards get a diagram (24 figures), 23 a step-by-step example and 18 one optional YouTube link. The other 10 cards, all 758 question IDs and every question are unchanged.
- **Data.** `tests/y9-cards.jsonl` (48 lines, committed) is the approved content; the tests read it. It was put into `index.html` once, by a script. Card rules: docs/claude-rules.md "Marking" (Summary card rules); new figure forms: docs/figures-2b.md p.
- **New cards.** "Rationalise the denominator" (Ch 2), "Exact values" and "Elevation, depression and bearings" (Ch 13), the last cards of those chapters.
- **Next step (not started).** The same for Stages 2 to 4. No videos in Stage 2 and Stage 3 for now.

### 6.13 "s4-summary-cards" (branch `feature/s4-summary-cards`): the same for the Stage 4 Summary cards

- Owner-approved 2026-12-26. 52 of the 72 Stage 4 cards change and 3 are new (75): 38 cards have a diagram, 26 a step-by-step example and 18 one optional YouTube link (one per unit). All 396 question IDs and every question are unchanged.
- **Data.** `tests/s4-cards.jsonl` (55 lines, committed) is the approved content that `tests/sympy_s4_bank.py` reads: change a card there, then run it with `--write`. New figure forms: docs/figures-2b.md q.
- **New cards.** The last cards of units 14, 16 and 18. A unit has 3 to 5 cards now.
- **Next step.** Stage 3: done (6.14). Stage 2: done (6.15). No videos in those two for now.

### 6.14 "s3-summary-cards" (branch `feature/s3-summary-cards`): the same for the Stage 3 Summary cards

- Owner-approved 2026-12-26. 59 of the 89 Stage 3 cards change and 1 is new (90): 51 cards have a diagram and 20 a step-by-step example; no videos. All 528 question IDs, questions and existing figures stay.
- **Data.** `tests/s3-cards.jsonl` (60 lines, committed) is the approved content that `tests/sympy_s3_bank.py` reads: change a card there, then run it with `--write`. New figure types: docs/figures-2b.md r.
- **New card.** "The chance that something does not happen", last of unit 24. A unit has 3 to 5 cards now.
- **Next step.** Stage 2: done (6.15). No videos.

### 6.15 "s2-summary-cards" (branch `feature/s2-summary-cards`): the same for the Stage 2 Summary cards

- Owner-approved 2026-12-27. 72 of the 87 Stage 2 cards change and 2 are new (89): 57 cards have a diagram and 17 a step-by-step example; no videos. All 506 question IDs, questions and existing figures stay.
- **Data.** `tests/s2-cards.jsonl` (74 lines, committed) is the approved content that `tests/sympy_s2_bank.py` reads: change a card there, then run it with `--write`. New figure types: docs/figures-2b.md s.
- **New cards.** "Reading a ruler" (last of unit 11) and "Counting cubes in a model" (last of unit 17). A unit has 3 to 5 cards now.
- **Next step.** The Summary card work is now done for Stages 2, 3 and 4, Year 9 and Year 10.
