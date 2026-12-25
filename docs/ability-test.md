# Ability test and study plan: decisions

Part 2 of the assessment feature (`docs/requirements-assessment.md`, part A), branch `feature/ability-test`,
2026-12-08. The questions come from the assessment bank (`ASSESSMENT`, part 1, `docs/assessment-bank-review.md`).

## What the owner asked for (2026-12-08)

1. Four parts, 15 minutes each, one sitting per part: Part 1 Ch 1–5, Part 2 Ch 6, 7, 8, 9, 11, Part 3 Ch 12–15,
   Part 4 Ch 16–19. Parts can be done on different days, in any order.
2. Adaptive, 2 questions per chapter: first a B question; right → a C/D question, wrong → an A question.
   Ratings: B✅ C/D✅ **Strong**; B✅ C/D❌ **Secure**; B❌ A✅ **Developing**; B❌ A❌ **Weak**. Avoid questions used in
   the previous ability test where possible.
3. Timer shown; at 0 the part ends and unanswered = wrong. No hints, no right/wrong feedback during the test. Leaving
   mid-part: that part restarts later with different questions.
4. After each part "Part N of 4 done". After all 4: chapter ratings only (no answers shown, to keep the bank fresh).
   Test answers do not go into Review mistakes and do not count toward Today.
5. Study plan (home card "Your study plan"): every chapter, in an order that follows the approved dependency map,
   weakest first where the map allows. Weak and Developing → "Study fully"; Secure → "Review"; Strong → "Quick check".
   Weak → "Review Year 8 Ch X in the textbook" from the basic-skill tag of the A question got wrong. Each item opens its
   chapter; a chapter marked Done shows ticked.
6. Re-test any time (suggested after 4 weeks). Every result kept; the plan uses the latest complete test.
7. Results in `users/{uid}` (same merge rules). Parent view "Ability tests": date, rating per chapter, plan. Every new
   field cleaned and escaped in the parent path; HTML-payload tests extended.
8. Light and dark, 320 and 390 px, iPad, laptop.

## Decisions made while building (for the owner to check)

1. **Question order in a part: all the B questions first, then the second questions.** Part 2, for example, asks the
   B question of Ch 6, 7, 8, 9 and 11, then the second question of Ch 6, 7, 8, 9 and 11. If the time runs out, the
   missing answers are spread over the chapters' second questions instead of whole chapters at the end.
2. **One question at a time, no going back.** "Next" (or Enter) records the answer. A blank answer needs "Skip
   (counts as wrong)", so an accidental Enter does not skip. The chapter is shown above each question; the level is not.
3. **Leaving a part** means leaving the test screen in the app (Home, ⚙️ Me, Parent view) or closing or reloading the
   page. The app buttons ask first ("Leave the test" / "Keep going"). Switching to another app or locking the phone
   does not end the part, but the timer keeps running on the clock, so the time is still 15 minutes in all.
4. **Different questions after leaving:** every question shown is saved at once (`seen`), so a restarted part never
   repeats a question shown in this test while the bank has another one. Each chapter has 3 B questions, so a part can
   be restarted twice with all-new B questions; after that, questions may repeat.
5. **Previous test:** where possible, a question is also not one shown in the previous test (the one before the test in
   progress). Not shown in this test comes first; not used in the previous test second.
6. **Time-out (changed by the owner, 2026-12-08):** a chapter is never rated Weak because the time ran out. It is
   **Not finished** when its B question was not answered, or when B was wrong and the A question was not answered.
   B right and the C/D question not answered stays **Secure**. In the study plan, Not finished → "Check this chapter",
   ordered like Developing (it holds back the chapters that depend on it), and never a Year 8 pointer (no skill is
   taken from a question that was not seen or not answered). The results screen and the Parent view show
   "Not finished (time ran out)". The end screen and the Parent view say how many questions were not answered.
   (First version: such a chapter was Weak, with a pointer from the A question it would have asked.)
7. **A part already done** in the test in progress cannot be sat again. A new test starts when the current one is
   complete. Starting a re-test while the plan is in use keeps the old plan until the new test is complete.
8. **Study plan order:** a chapter waits for a prerequisite in the dependency map only if that prerequisite is Weak,
   Developing or Not finished (a Strong or Secure prerequisite is already known). Among the chapters not waiting, the
   weakest comes first (Weak; then Developing and Not finished; Secure; Strong), then the lower chapter number. The
   tests check all three rules on 400 random sets of the 5 ratings.
9. **Home card:** before the first complete test, "🧭 Ability test" with the 4 part buttons. After it, "🧭 Your study
   plan": the first 5 chapters, the other 13 under "Show the whole plan", then the re-test line ("Suggested from
   <date>", 28 days after the last part) and the 4 part buttons.
10. **Intro screen** before each part: the chapters, the number of questions, 15 minutes and the rules. It says "A paper
    and a calculator are fine", because some bank questions (trigonometry, rounding) need a calculator. The timer
    starts only with "Start part N".
11. **Timer:** counts down from 15:00; in the last minute it turns red and says "1 minute left." once (`role=status`).
12. **No answers anywhere:** the end screen, the plan and the Parent view show ratings only, never a question, an
    answer or which answers were right.
13. **Parent view "Ability tests":** a test in progress (which parts are done, and when), the latest complete test's
    date, a table of ratings per chapter for up to the 3 latest complete tests (side by side, so progress shows), any
    part where the time ran out, and the study plan with ✅ for chapters marked Done.
14. **Firestore rules unchanged:** the student already writes their own document and a linked parent can only read it.
    The new field is checked by cleaning in the parent path, like every other field.

## Saved data

`abilityTests` in `users/{uid}` (and `y9abilityTests` on the device when signed out), a list of tests, oldest first:

```
{ id: start time (ISO),
  parts: { "1".."4": { at: finished (ISO), un: number not answered,
                       res: { <chapter>: { b: B question ID, bOk: true/false,
                                           n: second question ID (only if it was shown), nOk: true/false,
                                           r: rating (one of the 5),
                                           sk: basic skill of the wrong A question (Weak only) } } } },
  seen: [ IDs of every question shown in this test, abandoned sittings included ] }
```

- The rating `r` is saved when the part ends (it needs to know which questions were answered). The plan and the
  Year 8 pointers are always worked out from the saved results; they are never stored.
- **Merge** (two devices, or local and cloud): tests are joined by `id`. A part done on either side is kept; a part done
  on both keeps the first sitting (earlier `at`); `seen` lists are joined.
- **Cleaning** (own data and the parent path): only lists of objects; `id` and `at` must be ISO times; parts only 1–4,
  each with a result for every one of its chapters; question IDs must look like `T<ch>-xxxxxxx`; the rating `r` must
  be one of the 5 (Strong, Secure, Developing, Weak, Not finished) and agree with right/wrong (Strong both right,
  Secure B only, Developing A only, Weak and Not finished neither); right/wrong count only when exactly `true`; the
  second question may be missing only for Not finished or Secure; `sk` only one of the 9 skills and only on Weak; `un` a whole number 0–20; at most 100 tests and 400 `seen` IDs.
  A part that fails any check is dropped.

## Year 10 (PR 8a "y10-ability", owner-approved 2026-12-25)

Same engine, own settings (`AB_SET`: parts, labels, dependency map, bank, ID shape, words; `abC()` is the open course's).

- **Parts (5, 15 minutes each, 2 questions per unit):** 1 = units 1, 2, 3, 4; 2 = 5, 7, 11, 17; 3 = 6, 8, 12, 19; 4 = 9, 14, 20; 5 = 15, 16, 18. Only the 18 main units; an Extension unit (108, 113, 117, 120) is never tested.
  Labels: Number and algebra, Quadratics and curves, Geometry and trigonometry, Exponentials and functions, Chance and data. Parts of 3 units have 6 questions.
- **Dependency map (`AB10_DEPS`, 13 pairs, prerequisite first):** 2→5, 2→12, 3→4, 3→5, 3→16, 4→11, 5→7, 5→11, 5→17, 7→20, 8→12, 9→14, 12→19. A unit waits only for a prerequisite that is Weak, Developing, Not finished or Not learnt yet.
- **Year 9 chapters (`Y10_Y9`), shown as buttons for a Weak or Developing unit:** 1→3; 2→2; 3→1, 4, 5; 4→11, 14; 5→15, 17; 6→16; 7→17; 8→7, 9; 9→8; 11→11, 14; 12→13; 14→8; 15→12; 16→18; 17→1, 15; 18→19; 19→13; 20→6, 11.
  Extension (`Y10_EXT`, a Strong unit, only with the Extension switch on): 8→108, 113; 17→117; 20→120. A button switches to Year 9 and opens the chapter (`abPractiseY9`) or opens the Extension unit.
- **"Not learnt yet":** a button on the first question of a unit, Year 10 only. The unit is rated "Not learnt yet" (`bOk` and `nOk` false, no second question, no `sk`); the part's question total goes down by 1 each time (8, 7, 6); it is not
  counted in `un`; pressing it after the time ran out ends the part as a time-out. Plan action "Learn from the start"; rank between Developing and Secure (1.5); it holds back dependants. Allowed only in a Year 10 test and only without a second question; cleaning drops anything else.
- **Bank:** `content/y10-ability.js`, 162 questions (9 per unit: 3 A, 3 B, 2 C, 1 D; 6 figures), written only by `tests/sympy_y10_ability.py --write` (review list `docs/y10-ability-review.md`). IDs `y10T<unit>-` + hashId("y10T|<unit>|" + (idq or q)). Loaded only when a part
  starts (`?v=` the first 10 hex of its sha256); a load error shows the message and starts nothing; leaving the intro while it loads starts nothing. Never in Practice, Review mistakes or the gallery.
- **Which course owns a saved test:** `abKind(t)` reads the question IDs (`seen` and every `b`): `y10T…` is Year 10, `T…` is Year 9, none is "either". `cleanAbility`, `abComplete` and `abCurrent` use it, never the open course, so sync keeps both courses' tests whichever course is open.
  Year 10 tests are in the Year 10 course document (`abilityTests`, a course field). The Parent view section uses the same code with "unit" words.
- **Known limits:** the 15 minutes are an estimate; only the final answer is marked; a device with an old version of the page open does not know Year 10 tests and can remove their results when it syncs: reload the app on every device after the release.

