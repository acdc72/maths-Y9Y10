# maths-Y9Y10 — Year 9 Maths Review

A single-page review app for Year 9 maths, organised by the chapters of the
ICE-EM Mathematics Year 9 textbook (3rd edition).

**Live:** https://acdc72.github.io/maths-Y9Y10/

## What it does

- **18 chapters** (Algebra to Statistics; Chapter 10 is a review chapter and is not included).
- Each chapter has a **Summary** tab (key concepts, worked examples, formula pills) and a **Practice** tab.
- Practice sets are drawn from a question pool in four sections:
  - **A** — direct practice, **B** — multi-step, **C** — word problems, **D** — challenge.
  - A set is 5 A + 5 B + 3 C + 2 D questions. Every chapter has at least 8 A, 8 B, 5 C and 4 D questions,
    so **New Questions** gives a fresh set.
- **Answer checking** accepts equivalent forms: `x^2` or `x²`, `sqrt(5)` or `√5`, `pi` or `π`,
  factors and terms in any order, solutions in any order, units after a number, and fractions or decimals of the same value.
  A rounding tolerance applies only when the question asks for rounding (d.p., nearest, correct to, …).
- A **symbol toolbar** (x², x³, ^, √, π, ±, °, ≤, ≥, −, ( )) sits under every answer box.
- **Proof questions** show a model proof, then the student marks themselves with **I got it** / **Not yet**.
- **Hints** per question, and **All Hints** for the set.
- **Mark Done** records the chapter as complete and saves the best score.

## Progress and sign-in

- Signed out, progress is saved in the browser (`localStorage`) on that device.
- **Sign in with Google** (top right) to save progress to Firebase, so it follows the student across devices.
  - Data lives in one Firestore document per user: `users/{uid}`.
  - Security rules allow each signed-in user to read and write only their own document.
  - On the first sign-in, progress saved on the device is merged into the cloud copy.

## Run locally

```sh
python -m http.server 8000
```

Then open http://localhost:8000. Sign-in only works on domains listed under Firebase Authentication →
Settings → Authorised domains (`localhost` is allowed by default).

## Repo structure

| Path | What it is |
|---|---|
| `index.html` | The whole app: HTML, CSS, JavaScript and all chapter content in one file. |
| `CLAUDE.md` | Project rules: git workflow, documentation, content and testing rules. |
| `CHANGELOG.md` | What changed in each release, with test summaries. |
| `docs/` | Plans, review lists and decision records (e.g. `docs/new-questions-review.md`). |
| `.gitignore` | Ignores everything except the files above (the local folder also holds textbook PDFs). |

## How changes are made

Every change goes on its own branch and arrives through a pull request to `main`; GitHub Pages publishes
`main`. See `CLAUDE.md` for the full workflow and testing rules.
