# maths-Y9Y10 — project rules for Claude Code

## Git workflow (every new feature or fix — no exceptions)
1. Before starting: switch to main, check the working tree is clean,
   pull so main matches origin/main.
2. Create a new branch from main: feature/<short-name> or fix/<short-name>
   or chore/<short-name>.
3. Build and test on the branch only. Test locally at
   http://localhost:8000 (python -m http.server 8000).
4. Commit and push the branch. Open a pull request to main with a
   summary and test results.
5. Never merge to main, push directly to main, or change GitHub Pages
   settings unless the repo owner says so in this session.
6. After the repo owner merges: switch to main, pull, delete the local branch,
   and delete the PR's remote branch. No separate approval is needed for the
   branch of a merged PR.

## Documentation rules (very important)
- All important .md files MUST be committed and pushed to GitHub with
  the change they belong to. Never leave them local only.
- This includes: CLAUDE.md, README.md, CHANGELOG.md, and everything in
  docs/ (plans, test reports, question review files, decisions).
- Every feature or fix must update:
  - CHANGELOG.md (date, branch, what changed, test results summary)
  - README.md if usage, structure or setup changed
  - CLAUDE.md if a rule or workflow changed
  - docs/ for any plan, review list or decision record
- Before every commit, run `git status` and confirm no new or changed
  .md file is left untracked or unstaged. Report this in the PR.
- Before merging, the last commit on the branch changes its CHANGELOG
  entry from Unreleased to released, with the date and PR number.
  Anything done after merge (for example a rules deploy) is recorded in
  the next PR's CHANGELOG entry.
- The repo is PUBLIC. Before committing any .md file, search it for the
  student's name and any personal data (emails, real names of family,
  account IDs other than the public ones listed below). Remove them.
  If found, stop and tell the repo owner.

## Content rules
- Never use the student's name anywhere: app, code, comments, .md
  files, commit messages, PR text.
- Never commit PDFs, screenshots, images or helper/secret files.
- The app is one HTML file, index.html, with Year 9 inline. A new course's
  content may be in `content/<course>.js` (owner decision, 2026-12-09):
  written only by its sympy script with `--write`, loaded only when the
  course is chosen. Its `version` in `COURSES` is the first 10 hex of the
  file's sha256 (checked by tests/course-layer.test.js); the script
  updates both.
- Textbook content (the ICE-EM chapters, including the Ch 10 and Ch 20 review chapters) is a
  source of skills only: write new questions with new numbers and contexts. Never copy
  textbook text into the repo.
- Every maths answer must be independently recomputed (sympy or script)
  before it goes into the app. If unsure, list it; do not change it.
- A question's ID is a hash of its text. When rewording a question, keep the
  old text in `idq` so the ID (and saved progress) does not change. Keep
  every number in the new text, unless it is shown in the question's own
  table figure (HTML text that screen readers read).

## Course rules (docs/courses-design.md)
- Year 9 question IDs never change: tests/ids-y9.json is the snapshot
  (tests/ids-snapshot.test.js). A new course's IDs are
  `<course>-hashId("<course>|" + (idq or q))`; never feed a course ID into
  the Year 9 hash.
- A course document `users/{uid}/courses/{courseId}` holds only the course
  fields (`COURSE_FIELDS`: progress, scores, disputes, mistakes, mastered,
  disputesRemoved, resetAt, abilityTests, mockTests since Phase 4a, and extOn
  since PR #48) plus schema and updatedAt. Year 9's legacy copy in `users/{uid}`
  keeps the first eight (never mockTests or extOn). The
  daily goal fields (history, goalByDay, dailyGoal, goalSetAt, goalFrom)
  are account-wide: only on `users/{uid}`, never in a course document.
  No course field goes to `users/{uid}` except Year 9's legacy copy.
- Dual write: Year 9 is also written to the legacy fields of `users/{uid}`
  until the repo owner says to stop. Never delete a legacy field without
  the owner's approval. Every write is one batch; the migration's merged
  markers are set only after the batch succeeds.
- tests/fixtures/ is test-only: index.html never refers to it.
- firestore.indexes.json is tracked, like firestore.rules: every change
  is in a PR with its full diff and tests, and is never deployed unless
  the repo owner says so in this session. Rules and index exemptions a PR
  needs are deployed before that PR is merged.

## Testing rules
- Before starting any new feature or fix: on an up-to-date main, run
  the full test run (tests/run-all) against the local file AND with
  --live. Report the final count and any failed suites. If anything fails, stop and report
  to the repo owner before building.
- Every new feature must add its tests to tests/ and to run-all.
- Full test run: `python tests/run-all.py --quiet` (local) and
  `python tests/run-all.py --live --quiet`. See tests/README.md for setup.
- Before opening a PR, run every new or changed suite twice: (a) as now, against main, and (b) as if the branch were
  already merged (the base ref = the branch head: a temporary local clone with main and origin/main set to the branch
  head, tests/README.md "As if merged"). Both must pass; the PR body reports both counts. (Owner rule, PR #44; the
  lesson of PR #29, PR #35 and PR #43, whose checks failed only after the merge.)
- Rerun ALL existing test suites after any change, plus new tests for
  the change.
- Test both directions: correct answers must pass, wrong answers must
  fail. Cross-check collisions must stay at 0.
- Rounding tolerance only when the question text asks for rounding.
- Playwright check on iPhone, iPad and laptop, light and dark.
- firestore.rules is tracked in the repo. Any change to it must pass the
  emulator rule tests (tests/rules_emulator.py, in run-all), and the PR
  must show the full rules diff. Never deploy rules unless the repo
  owner says so in this session. Rule tests are never skipped: if the
  emulator cannot run, stop and tell the repo owner.
- Use Australia/Sydney local date for anything daily.

## Detailed rules (MUST read before the change)
Before you change one of these, you MUST read its section in docs/claude-rules.md. Read that section only.

| What you are changing | Section to read |
|---|---|
| A figure or the figure engine (`renderFig`), or adding or changing any question or card that has a figure | Figures |
| Marking (`markAnswer`, answer types, units), or any course content (also read that course's section) | Marking |
| The assessment bank (`ASSESSMENT`, the ability test's questions) | Assessment bank |
| Stage 2 (`s2`, `content/s2.js`, `tests/sympy_s2_bank.py`) | Stage 2 |
| Stage 3 (`s3`, `content/s3.js`, `tests/sympy_s3_bank.py`) | Stage 3 |
| The OC mock test or the OC-style bank (`MOCK_BLUEPRINT`, `content/oc.js`, `tests/sympy_oc_bank.py`) | OC mock test and OC bank |
| Which courses are offered (`ready`), the picker or the Parent view's course order | Courses and picker |
| The Help page (`HELP`), or anything it describes: sign-in, linked parents, what is saved, Reset, the tests of a course | Help page |

Any course content change also needs the Marking section.

## Reading and output rules (save tokens)
- CHANGELOG.md: read only the first 60 lines.
- Never read a whole docs/*-questions-review.md, docs/diagram-audit.md, docs/courses-design.md, tests/README.md,
  index.html or content/*.js. Search first, then read only the lines needed.
- Use run-all with --quiet. Open a log only for a failed suite.
- Run long test runs in the background and look once when finished; do not poll.
- Put new detailed rules in docs/claude-rules.md, not in CLAUDE.md.

## Accounts (public info)
- GitHub: acdc72. Repo: acdc72/maths-Y9Y10.
- Live: https://acdc72.github.io/maths-Y9Y10/ (Pages from main, /)
- Firebase project: maths-y9y10. Firestore: users/{uid}. Rules: firestore.rules.
- Tests use only made-up names and emails (e.g. "Test Student A",
  parent.one@example.com). Real names exist only as runtime data.
- When testing sign-in, use the parent's Google account, not the student's.
