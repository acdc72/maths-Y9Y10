# maths-Y9Y10 — Year 9 Maths Review

A single-page review app for Year 9 maths, organised by the chapters of the
ICE-EM Mathematics Year 9 textbook (3rd edition).

**Live:** https://acdc72.github.io/maths-Y9Y10/

## What it does

- **18 chapters** (Algebra to Statistics), numbered as in the textbook.
- Textbook **Ch 10 and Ch 20** are "Review and problem-solving" chapters and have no page of their own. Questions in
  their style are mixed into the chapters they review, marked **"Ch 10 review"** (Ch 1–9) or **"Ch 20 review"**
  (Ch 11–19) on the question card. The home page says so after Ch 9 and after Ch 19.
- Questions are written for this app; textbook text is never copied (the repo is public).
- Switching between **Summary** and **Practice** keeps the set: typed answers, ticks and the score stay.
- Each chapter has a **Summary** tab (key concepts, worked examples, formula pills) and a **Practice** tab.
- Practice sets are drawn from a question pool in four sections:
  - **A** — direct practice, **B** — multi-step, **C** — word problems, **D** — challenge.
  - A set is 5 A + 5 B + 3 C + 2 D questions. Every chapter has at least 8 A, 8 B, 5 C and 4 D questions,
    so **New Questions** gives a fresh set.
- **Answer checking** accepts equivalent forms: `x^2` or `x²`, `sqrt(5)` or `√5`, `pi` or `π`,
  factors and terms in any order, solutions in any order, units after a number, and fractions or decimals of the same value.
  A rounding tolerance applies only when the question asks for rounding (d.p., nearest, correct to, …).
  When the question asks for a precision (N d.p., nearest degree / metre / whole number / cent), a reply with more
  decimal places than that is wrong: "56.3" for the nearest degree, "43.96" for 1 d.p. ("44" and "44.0" are fine).
- A **symbol toolbar** (x², x³, ^, √, π, ±, °, ≤, ≥, −, ( )) sits under every answer box.
- **Proof questions** show a model proof, then the student marks themselves with **I got it** / **Not yet**.
- **Hints** per question, and **All Hints** for the set.
- **Diagrams** are drawn from each question's own numbers (SVG, no image files): right triangles (Ch 2, 13),
  quadrilaterals, congruent and similar triangle pairs, nested triangles, general triangles and angle figures (Ch 2, 7, 9,
  13, 16, 17), and the Summary cards for congruence tests, special quadrilaterals, similar triangles and trigonometry. Open `index.html?gallery` to see every diagram in the app on one page, with its alt text. Answers are shown there
  only when the app runs locally (`localhost` or `127.0.0.1`), never on the live site.
  Plan and progress: `docs/diagram-audit.md`.
- **Mark Done** records the chapter as complete and saves the best score ("Best x / 15" on the chapter card).
  Scores saved before the current answer checker show greyed as "Old score — retake to update".

## Daily goal and streak

- The home page shows **Today: n / goal** with a progress bar, the current streak (🔥 days in a row with the goal met)
  and the best streak.
- Only **first-try correct answers without a hint** count, whether from Practice, Review mistakes or a proof's
  **I got it**. A question answered correctly after a wrong try, or after its hint was opened (Show hint or All Hints),
  still shows ✅ and counts in the set score, but not toward Today. Proofs are the exception for hints: reading the
  model proof is expected. Each question counts once per set; an empty Check is not a try.
- Changing the goal in the **Me** panel starts from **tomorrow**; today keeps the goal it started with
  ("New goal 5 starts tomorrow (today's goal stays 10)."). Each day is judged against its own goal.
- Days follow Sydney time. Today not yet met does not break the streak until the day ends; a whole missed day resets it to 0.

## Review mistakes

- Every wrong answer, and every proof marked **Not yet**, goes into the mistakes book.
- The **Review mistakes (N)** card on the home page opens up to 15 of them, oldest first. They use the same question
  cards, symbol toolbar, hints and checker as Practice.
- Use the chapter chips to review one chapter only.
- A question leaves the book after it is answered correctly on **2 different days**. A wrong answer starts that count again.

## Me panel (⚙️ Me, top right)

- **Disputed answers:** after a wrong answer, tap **I think my answer is right** to save it for a parent to check
  (once per question per day). The Me panel lists them with **Remove**. **Copy all** copies the list as plain text, ready
  to paste into an AI tool for checking.
- **Daily goal:** 5, 10, 15 or 20 correct answers a day (default 10).
- **Diagrams:** "Show diagrams" on or off (default on, saved on this device only). Off hides the diagrams that only
  help; diagrams a question needs always show.
- **Reset all scores and progress:** type `RESET` to confirm. It clears chapter scores and Mark Done ticks only. The
  mistakes book, daily history, streak and disputed answers are kept.

## Progress and sign-in

- Signed out, everything (progress, scores, mistakes book, disputes, daily history and goal) is saved in the browser
  (`localStorage`) on that device.
- **Sign in with Google** (top right) to save it to Firebase, so it follows the student across devices.
  - Data lives in one Firestore document per user: `users/{uid}`.
  - Security rules allow each signed-in user to read and write only their own document.
  - On the first sign-in, data saved on the device is merged into the cloud copy. The merge rules are in
    `docs/decisions-review-streak.md`.

## Run locally

```sh
python -m http.server 8000
```

Then open http://localhost:8000. Sign-in only works on domains listed under Firebase Authentication →
Settings → Authorised domains (`localhost` is allowed by default).

## Tests

```sh
python -m pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/run-all.py          # full run against the local index.html
python tests/run-all.py --live   # full run against the live site
```

Use `--no-browser` to skip the Playwright suites. `tests/README.md` lists what each suite covers.

## Repo structure

| Path | What it is |
|---|---|
| `index.html` | The whole app: HTML, CSS, JavaScript and all chapter content in one file. |
| `CLAUDE.md` | Project rules: git workflow, documentation, content and testing rules. |
| `CHANGELOG.md` | What changed in each release, with test summaries. |
| `docs/` | Plans, review lists and decision records: `docs/new-questions-review.md` (the added questions), `docs/decisions-review-streak.md` (data fields and merge rules for disputes, scores, Review mistakes and the daily streak), `docs/decisions-review-chapters.md` (how the Ch 10 / Ch 20 review chapters are covered) and `docs/diagram-audit.md` (which questions and Summary cards need diagrams, and the plan for a diagram engine). |
| `tests/` | Every test suite and `run-all.py`, the full test run (see `tests/README.md`). Output goes to the git-ignored `tests/output/`. |
| `.gitignore` | Ignores everything except the files above (the local folder also holds textbook PDFs). |

## How changes are made

Every change goes on its own branch and arrives through a pull request to `main`; GitHub Pages publishes
`main`. See `CLAUDE.md` for the full workflow and testing rules.
