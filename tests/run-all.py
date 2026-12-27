"""Full test run for maths-Y9Y10.

Usage (from the repo root or from tests/):
  python tests/run-all.py              test the local ../index.html (browser suites at http://localhost:8000)
  python tests/run-all.py --live       test https://acdc72.github.io/maths-Y9Y10/ (and check it matches origin/main)
  python tests/run-all.py --no-browser skip the Playwright suites
  python tests/run-all.py --quiet      print only failed suites (with their log path) and the final line;
                                       works with --live and --no-browser

Each suite prints a last line "RESULT <passed>/<total>". Logs and screenshots go to tests/output/ (git-ignored):
one log per suite in tests/output/logs/<local|live>-<suite>.log. In every mode the full summary table is also written
to tests/output/summary-<local|live>.md (UTF-8); the final line "N of M suites passed." names that file.
Exit code 0 only if every suite passes.

With --live, the suites that check a course's content (MAIN_COPY below) run as origin/main has them, from a copy of
origin/main's tests/, content/ and docs/ in tests/output/main-tree: the live page is origin/main's index.html, so its
content must be checked against origin/main's content and expectations, not against a branch's new units.
"""
import argparse, io, os, shutil, socket, subprocess, sys, tarfile, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'output')
LIVE = 'https://acdc72.github.io/maths-Y9Y10/'
PORT = 8000

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true', help='test the live site instead of the local file')
ap.add_argument('--no-browser', action='store_true', help='skip the Playwright suites')
ap.add_argument('--quiet', action='store_true', help='print only failed suites (with their log path) and the final line')
args = ap.parse_args()
mode = 'live' if args.live else 'local'
os.makedirs(os.path.join(OUT, 'logs'), exist_ok=True)
env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1')

# ---- what to test
if args.live:
    html = os.path.join(OUT, 'live-index.html')
    with urllib.request.urlopen(f'{LIVE}?nocache={int(time.time())}', timeout=30) as r:
        open(html, 'wb').write(r.read())
    url = LIVE
else:
    html = os.path.join(ROOT, 'index.html')
    url = f'http://localhost:{PORT}/'

PY, NODE = sys.executable, 'node'
MAIN_COPY = {'s2-cards.test.js', 'sympy_s2_cards.py', 's2_cards_ui.py', 's3-cards.test.js', 'sympy_s3_cards.py', 's3_cards_ui.py', 's4-bank.test.js', 'sympy_s4_bank.py', 's4_ui.py', 's2-bank.test.js', 'sympy_s2_bank.py', 's2_ui.py', 'figures-2b4.test.js', 'figures_2b4_ui.py', 'figures-2b5.test.js', 'figures_2b5_ui.py', 's3-bank.test.js', 'sympy_s3_bank.py', 's3_ui.py', 'mock-4a.test.js', 'oc-bank.test.js', 'sympy_oc_bank.py', 'y10-bank.test.js', 'sympy_y10_bank.py', 'y10-extension.test.js', 'y10-figures.test.js', 'y10-curves.test.js', 'y10-regions.test.js', 'y10-statfigs.test.js', 'y10-funcfigs.test.js', 'y10-circlefigs.test.js', 'y10-cards.test.js', 'y10_ui.py', 'marking-ineq.test.js', 'sympy_y10_ability.py', 'y10-ability.test.js', 'y10_ability_ui.py', 'sympy_y10_mock.py', 'y10-mock.test.js', 'y10_mock_ui.py', 'y9-cards.test.js', 'sympy_y9_cards.py', 'y9_cards_ui.py', 's4-cards.test.js', 'sympy_s4_cards.py', 's4_cards_ui.py'}  # with --live: origin/main's copy of these suites
MAIN_TREE = os.path.join(OUT, 'main-tree')
shots = os.path.join(OUT, 'screenshots', mode)
SUITES = [
    ('Privacy scan (tracked files)', [PY, 'privacy.py']),
    ('QA suite (equivalence, must-be-wrong, cross-check)', [NODE, 'qa.test.js', html]),
    ('Round 2 (tolerance, unordered, proofs, pools)', [NODE, 'round2.test.js', html]),
    ('Round 3 (rounding only when asked)', [NODE, 'round3.test.js', html]),
    ('Toolbar and flexible forms', [NODE, 'toolbar.test.js', html]),
    ('False positives', [NODE, 'false-positive.test.js', html]),
    ('Sign-in and sync (mock Firebase)', [NODE, 'signin-sync.test.js', html]),
    ('Features: disputes, scores, Review mistakes', [NODE, 'features.test.js', html]),
    ('Daily goal and streak', [NODE, 'streak.test.js', html]),
    ('Tab switch, rounding instruction, content', [NODE, 'tab-rounding.test.js', html]),
    ('First-try goal and goal change from tomorrow', [NODE, 'first-try-goal.test.js', html]),
    ('Hint rule and nav', [NODE, 'hint-nav.test.js', html]),
    ('Review questions (Ch 10 and Ch 20)', [NODE, 'review-questions.test.js', html]),
    ('Wording fixes and step-0 tables', [NODE, 'wording-step0.test.js', html]),
    ('Year 9 additions (59 Practice questions and 12 cards: IDs, marking, figures, no duplicates, base unchanged, deliberate faults)', [NODE, 'y9-additions.test.js', html]),
    ('Year 10 bank in the app (course entry, 22 units, 582 IDs, marking, multiple choice, no near-duplicates, cards, practice set, deliberate faults)', [NODE, 'y10-bank.test.js', html]),
    ('Year 10 solid figures (pyramid, box and cube diagonal; geometry, labels, every existing solid unchanged, deliberate faults)', [NODE, 'y10-figures.test.js', html]),
    ('Year 10 exponential and log curves (the 4 graph questions: points on the curve, clipped, unlabelled, bad input, every other grid figure unchanged, deliberate faults)', [NODE, 'y10-curves.test.js', html]),
    ('Year 10 hyperbolas, circle and shaded regions (the 5 new grid figures of units 11: two branches on the curve, regions exactly as the keyed option, circle, bad input, every other grid figure unchanged, deliberate faults)', [NODE, 'y10-regions.test.js', html]),
    ('Year 10 statistics figures (the 11 figures of Unit 18: box plots and scatter plots read back from the SVG, scales, marks inside, alt text, bad input, every other figure unchanged, deliberate faults)', [NODE, 'y10-statfigs.test.js', html]),
    ('Year 10 function figures (the 7 figures of Units 17, 19 and 20: polynomial curves, sin and cos graphs and the unit circle with axes read back from the SVG, scales, marks inside, alt text, bad input, every other figure unchanged, deliberate faults)', [NODE, 'y10-funcfigs.test.js', html]),
    ('Year 10 circle-geometry figures (the 14 figures of unit 113: points on the circle, tangents, angles and lengths to scale, right angles, alt text, bad input, every other figure unchanged, deliberate faults)', [NODE, 'y10-circlefigs.test.js', html]),
    ('Year 10 Summary cards (the 67 improved cards: 57 figures read back from the SVG and compared with the examples, 23 step boxes, 22 video links, places, bad input, deliberate faults)', [NODE, 'y10-cards.test.js', html]),
    ('Year 10 Extension switch (off by default, 4 Extension units hidden and shown, saved per course, Parent view, deliberate faults)', [NODE, 'y10-extension.test.js', html]),
    ('Diagrams step 1 (right triangle, setting, gallery)', [NODE, 'diagrams-step1.test.js', html]),
    ('Diagrams step 2 (quadrilaterals, triangle pairs, proofs)', [NODE, 'diagrams-step2.test.js', html]),
    ('Diagrams step 3a (coordinate grid)', [NODE, 'diagrams-step3a.test.js', html]),
    ('Diagrams step 3b (parabolas and line graphs)', [NODE, 'diagrams-step3b.test.js', html]),
    ('Diagrams step 4 (solids and composite shapes, deliberate faults)', [NODE, 'diagrams-step4.test.js', html]),
    ('Parent link and Parent view (mock Firebase)', [NODE, 'parent.test.js', html]),
    ('Parent view security: HTML in every field (mock Firebase)', [NODE, 'parent_xss.test.js', html]),
    ('Firestore rules (emulator)', [PY, 'rules_emulator.py']),
    ('sympy: every computable answer', [PY, 'sympy_check.py', html]),
    ('sympy: every step 3b graph answer and alt (from the figure)', [PY, 'sympy_step3b.py', html]),
    ('Assessment bank (counts, tags, kept apart, near-duplicates, cross-check)', [NODE, 'assessment-bank.test.js', html]),
    ('sympy: every assessment bank answer and alt', [PY, 'sympy_assessment_bank.py', html]),
    ('Ability test and study plan', [NODE, 'ability-test.test.js', html]),
    ('Year 9 ID snapshot (= main, deliberate faults 1-3)', [NODE, 'ids-snapshot.test.js', html]),
    ('Marking diff = the approved list (Year 9, main and this page; tests/marking-changes-2a.json)', [NODE, 'marking-diff.test.js', html]),
    ('Marking of compound inequalities (the owner\'s forms, every course side by side with the base ref, deliberate faults)', [NODE, 'marking-ineq.test.js', html]),
    ('Course layer (registry, switching, localStorage, Parent view, indexes, fault 10)', [NODE, 'course-layer.test.js', html]),
    ('Course migration (emulator, deliberate faults 4-9 and 11)', [PY, 'rules_emulator.py', 'migration.test.js', html]),
    ('No cloud write before a successful sync (faults 11-12)', [NODE, 'sync-guard.test.js', html]),
    ('Stage 4 bank in the app (IDs, marking, cross-check, practice set, figures, faults)', [NODE, 's4-bank.test.js', html]),
    ('sympy: every Stage 4 answer and alt (generated files, version, faults)', [PY, 'sympy_s4_bank.py', html]),
    ('sympy: every Year 10 answer and alt (generated files, version, faults)', [PY, 'sympy_y10_bank.py', html]),
    ('sympy: every Year 10 ability test answer and alt (generated files, version, faults)', [PY, 'sympy_y10_ability.py', html]),
    ('Year 10 ability test (5 parts, Not learnt yet, the bank loaded on demand, plan, course of a saved test, data safety, no answers shown, deliberate faults)', [NODE, 'y10-ability.test.js', html]),
    ('sympy: every Year 10 mock test answer and alt (generated files, version, faults)', [PY, 'sympy_y10_mock.py', html]),
    ('Year 10 mock test (6 papers, the bank loaded on demand, flow, time, marking, result, course of a saved result, data safety, OC mock test unchanged, deliberate faults)', [NODE, 'y10-mock.test.js', html]),
    ('sympy: every Year 9 Summary card example recomputed (worked and step by step, deliberate faults)', [PY, 'sympy_y9_cards.py']),
    ('Year 9 Summary cards (the 48 cards, 24 new diagrams read back from the SVG, step boxes, 18 videos, bad input, deliberate faults)', [NODE, 'y9-cards.test.js', html]),
    ('sympy: every Stage 4 Summary card example recomputed (worked and step by step, every line, deliberate faults)', [PY, 'sympy_s4_cards.py']),
    ('Stage 4 Summary cards (the 55 cards, 45 diagrams read back from the SVG, step boxes, 18 videos, bad input, deliberate faults)', [NODE, 's4-cards.test.js', html]),
    ('sympy: every Stage 2 Summary card example recomputed (worked and step by step, every line, deliberate faults)', [PY, 'sympy_s2_cards.py']),
    ('Stage 2 Summary cards (the 74 cards, 72 diagrams read back from the SVG, step boxes, bad input, deliberate faults)', [NODE, 's2-cards.test.js', html]),
    ('sympy: every Stage 3 Summary card example recomputed (worked and step by step, every line, deliberate faults)', [PY, 'sympy_s3_cards.py']),
    ('Stage 3 Summary cards (the 60 cards, 63 diagrams read back from the SVG, step boxes, bad input, deliberate faults)', [NODE, 's3-cards.test.js', html]),
    ('Phase 2a marking: fixes, new answer types, multiple choice (deliberate faults)', [NODE, 'marking-2a.test.js', html]),
    ('Phase 2b-1 data and graph figures: data and drawing rules, fixture answers (deliberate faults)', [NODE, 'figures-2b.test.js', html]),
    ('Phase 2b-2 geometry and number figures: data and drawing rules, nets folded, fixture answers (deliberate faults)', [NODE, 'figures-2b2.test.js', html]),
    ('Phase 2b-3 grid maps, squares and side-by-side columns: data and drawing rules, bad input, fixture answers, column graphs = main (deliberate faults)', [NODE, 'figures-2b3.test.js', html]),
    ('Phase 2b-4 ruler, jug, kitchen scale dial and polygon dashed lines: scale and drawing rules, alt text, bad input, fixture answers, every existing figure = main (deliberate faults)', [NODE, 'figures-2b4.test.js', html]),
    ('Phase 2b-5 timeline: ticks, numbers, events and leaders, label levels, alt text, bad input, fixture answers, every existing figure = main (deliberate faults)', [NODE, 'figures-2b5.test.js', html]),
    ('Help page (English and Chinese: same structure, contact wording, no contact details, button names, saved data and tests as in the app, #help addresses, deliberate faults)', [NODE, 'help.test.js', html]),
    ('Picker order (Years 3–4, 5–6, 7–8, Year 9) and topics by year: Parent view order, start-up and saved course, code = main elsewhere (deliberate faults)', [NODE, 'picker-order.test.js', html]),
    ('OC mock test (Phase 4a, s3): 1000 seeded papers (oc 20 + s3 L3 15 from Phase 4b-3; strands 17/14/4, unit cap 2, no neighbours from one unit or topic, keys 5-9), no-repeat over 2 papers, relax order, seed, scoring, review, resume, timer, blocks, merge, 100 cap, cleaning (deliberate faults)', [NODE, 'mock-4a.test.js', html]),
    ('OC-style bank (Phases 4b-1 to 4b-3): schema, every figure drawn, mix per batch, earlier batches byte-identical to the base ref, IDs, version, not a course (nothing outside the mock test), loaded only for a paper, 1000 papers from both sources, oc and old all-s3 reviews, content and code = main elsewhere (deliberate faults)', [NODE, 'oc-bank.test.js', html]),
    ('sympy: every OC bank answer and option (mix, keys, why notes, nets folded, level, names, generated files, version, faults)', [PY, 'sympy_oc_bank.py', html]),
    ('Table figures: every table without compact renders and is styled byte for byte as main; compact rules reach compact tables only (deliberate faults)', [NODE, 'table-render.test.js', html]),
    ('Stage 2 bank in the app (visible course, 23 units, IDs and replacements, multiple choice, key spread, marking, strict units, student forms, practice set, figures, faults)', [NODE, 's2-bank.test.js', html]),
    ('sympy: every Stage 2 answer, alt and option (generated files, version, faults)', [PY, 'sympy_s2_bank.py', html]),
    ('Stage 3 bank in the app (visible course, units 1-24, IDs, multiple choice, key spread, marking, "%" rule, measures, clocks, student forms, Year 9/s4/s2 side by side, practice set, figures, faults)', [NODE, 's3-bank.test.js', html]),
    ('sympy: every Stage 3 answer, alt and option (generated files, version, s2 and s4 unchanged, faults)', [PY, 'sympy_s3_bank.py', html]),
]
if not args.no_browser:
    SUITES += [
        ('Browser audit (3 devices x light/dark)', [PY, 'browser_audit.py', url, shots]),
        ('Browser: proof cards', [PY, 'proof_card.py', url, shots]),
        ('Browser: features and streak', [PY, 'feature_ui.py', url, shots]),
        ('Browser: tab switch and rounding', [PY, 'tab_switch_ui.py', url, shots]),
        ('Browser: first-try feedback and goal message', [PY, 'first_try_ui.py', url, shots]),
        ('Browser: hint feedback and one-line nav', [PY, 'hint_nav_ui.py', url, shots]),
        ('Browser: review questions and notes', [PY, 'review_questions_ui.py', url, shots]),
        ('Browser: step-0 tables (stem-and-leaf, frequency)', [PY, 'step0_ui.py', url, shots]),
        ('Browser: diagrams step 1 and gallery', [PY, 'diagrams_step1_ui.py', url, shots]),
        ('Browser: diagrams step 2 and cards', [PY, 'diagrams_step2_ui.py', url, shots]),
        ('Browser: diagrams step 3a (coordinate grids)', [PY, 'diagrams_step3a_ui.py', url, shots]),
        ('Browser: diagrams step 3b (parabolas and line graphs)', [PY, 'diagrams_step3b_ui.py', url, shots]),
        ('Browser: diagrams step 4 (solids and composite shapes)', [PY, 'diagrams_step4_ui.py', url, shots]),
        ('Browser: figure labels (overlap, lines, marks at 320/390 px; every course, the OC bank and the fixtures)', [PY, 'figure_labels_ui.py', url]),
        ('Browser: parent link and Parent view', [PY, 'parent_view_ui.py', url, shots]),
        ('Browser: parent view security (HTML payload)', [PY, 'parent_xss_ui.py', url]),
        ('Browser: assessment bank never shown', [PY, 'assessment_bank_ui.py', url]),
        ('Browser: ability test and study plan', [PY, 'ability_test_ui.py', url, shots]),
        ('Browser: Year 10 ability test (home card, Not learnt yet, 5 parts, results, plan, Extension buttons, Parent view, figures)', [PY, 'y10_ability_ui.py', url, shots]),
        ('Browser: Year 10 mock test (home card, intro, question, figure, grid, submit, result, resume, time-out, Parent view, all 90 questions)', [PY, 'y10_mock_ui.py', url, shots]),
        ('Browser: Year 9 Summary cards (all 58 cards open, diagrams on and off, 320 to 1366 px, light and dark, video links 44 px)', [PY, 'y9_cards_ui.py', url, shots]),
        ('Browser: Stage 4 Summary cards (all 75 cards open, diagrams on and off, 320 to 1366 px, light and dark, video links 44 px)', [PY, 's4_cards_ui.py', url, shots]),
        ('Browser: Stage 2 Summary cards (all 89 cards open, diagrams on and off, 320 to 1366 px, light and dark)', [PY, 's2_cards_ui.py', url, shots]),
        ('Browser: Stage 3 Summary cards (all 90 cards open, diagrams on and off, 320 to 1366 px, light and dark)', [PY, 's3_cards_ui.py', url, shots]),
        ('Browser: course picker and switching (fixture course)', [PY, 'course_ui.py', url, shots]),
        ('Browser: Year 10 course (picker, 18 units, practice, cards, surd, inequality and trigonometry answers, solid figures, exponential and log graphs, the 4 Extension units 108, 113, 117 and 120 and their switch)', [PY, 'y10_ui.py', url, shots]),
        ('Browser: not synced yet (status line, retry when online)', [PY, 'sync_status_ui.py', url, shots]),
        ('Browser: Stage 4 course (picker, practice, Summary, gallery, signed in)', [PY, 's4_ui.py', url, shots]),
        ('Browser: Phase 2a answer types and multiple choice (fixture course)', [PY, 'marking_2a_ui.py', url, shots]),
        ('Browser: Phase 2b-1 data and graph figures (fixture course, 4 devices, light and dark)', [PY, 'figures_2b_ui.py', url]),
        ('Browser: Phase 2b-2 geometry and number figures (fixture course, 4 devices, light and dark)', [PY, 'figures_2b2_ui.py', url]),
        ('Browser: Phase 2b-3 grid maps, squares and side-by-side columns (fixture course, 4 devices, light and dark)', [PY, 'figures_2b3_ui.py', url]),
        ('Browser: Phase 2b-4 ruler, jug, kitchen scale dial and dashed lines (fixture course, 4 devices, light and dark)', [PY, 'figures_2b4_ui.py', url]),
    ('Browser: Phase 2b-5 timeline (fixture course, 4 devices, light and dark)', [PY, 'figures_2b5_ui.py', url]),
        ('Browser: Stage 2 course (visible: picker order, start-up, daily goal, 23 units under Year 3, Years 3–4 and Year 4 topics, practice, multiple choice, hint, Summary, gallery)', [PY, 's2_ui.py', url, shots]),
        ('Browser: Stage 3 course (visible: picker of 4 youngest first at 320 px, start-up, daily goal; 24 units under Year 5, Years 5–6 and Year 6 topics, practice, multiple choice, typed forms, hint, Summary, figures, gallery)', [PY, 's3_ui.py', url, shots]),
        ('Browser: OC mock test (s3, fake clock, 320 and 390 px, light and dark: start, timed and untimed, grid and flags, reload and resume, 5-minute warning, auto-submit, blank warning, discard, blocks, review, Parent view list; a paper with OC bank questions and its review)', [PY, 'mock_4a_ui.py', url, os.path.join(OUT, 'mock-4a')]),
        ('Browser: every table figure (Year 9, s4, s2, s3, OC bank, fixtures) fits its figure box at 320 px with 4 px to spare, light and dark, in the page font and in DejaVu Sans', [PY, 'table_fit_ui.py', url]),
        ('Browser: Help page (link on the home page of every course, both languages, 320 to 1366 px, light and dark, #help addresses, tests in progress kept)', [PY, 'help_ui.py', url, shots]),
        ('Browser: Year 9 home, practice set and Me pixel-identical to main', [PY, 'y9_pixels_ui.py', url, shots]),
    ]

# ---- local web server for the browser suites
server = None
if not args.live and not args.no_browser:
    with socket.socket() as s:
        if s.connect_ex(('127.0.0.1', PORT)) == 0:
            sys.exit(f'Port {PORT} is already in use; stop the other server first.')
    server = subprocess.Popen([PY, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try: urllib.request.urlopen(url, timeout=1); break
        except Exception: time.sleep(0.2)

rows = []
def record(name, passed, total, secs, ok, note='', log=''):
    rows.append((name, passed, total, secs, ok, note))
    if args.quiet:
        if not ok:
            print(f"FAIL  {name}: {passed}/{total}{'  ' + note if note else ''}{'  log: ' + log if log and log not in note else ''}", flush=True)
        return
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {passed}/{total}  ({secs:.1f}s){'  ' + note if note else ''}", flush=True)

try:
    if args.live:  # the live page must be exactly main's index.html
        t0 = time.time()
        subprocess.run(['git', 'fetch', '-q', 'origin', 'main'], cwd=ROOT, check=False)
        main_html = subprocess.run(['git', 'show', 'origin/main:index.html'], cwd=ROOT, capture_output=True).stdout
        same = bool(main_html) and main_html == open(html, 'rb').read()
        record('Live index.html = origin/main', int(same), 1, time.time() - t0, same, '' if same else 'live differs from origin/main')
        shutil.rmtree(MAIN_TREE, ignore_errors=True)
        tar = subprocess.run(['git', 'archive', '--format=tar', 'origin/main', 'tests', 'content', 'docs'], cwd=ROOT, capture_output=True).stdout
        tarfile.open(fileobj=io.BytesIO(tar)).extractall(MAIN_TREE, filter='data')
    for name, cmd in SUITES:
        t0 = time.time()
        cwd = HERE
        if args.live and cmd[1] in MAIN_COPY and os.path.exists(os.path.join(MAIN_TREE, 'tests', cmd[1])):
            cwd = os.path.join(MAIN_TREE, 'tests'); name += " (origin/main's copy)"
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
        log = p.stdout + p.stderr
        slug = cmd[1].split('.')[0]
        if len(cmd) > 2 and cmd[2].endswith(('.js', '.py')):  # a runner with its own suite (rules_emulator.py migration.test.js)
            slug = cmd[2].split('.')[0]
        open(os.path.join(OUT, 'logs', f'{mode}-{slug}.log'), 'w', encoding='utf-8').write(log)
        res = [l for l in log.splitlines() if l.startswith('RESULT ')]
        if res:
            a, b = res[-1].split()[1].split('/'); a, b = int(a), int(b)
        else:
            a, b = 0, 0
        ok = p.returncode == 0 and bool(res) and a == b
        logpath = f'tests/output/logs/{mode}-{slug}.log'
        note = '' if ok else ('crashed: ' + (log.strip().splitlines() or ['no output'])[-1][:120] if not res else 'see ' + logpath)
        record(name, a, b, time.time() - t0, ok, note, logpath)
finally:
    if server: server.terminate()

# ---- summary table (printed unless --quiet; always written to tests/output/summary-<mode>.md)
w = max(len(r[0]) for r in rows)
table = [f'Summary ({mode}: {LIVE if args.live else "local index.html"})', '',
         f"| {'Suite'.ljust(w)} | Passed / total | Time | Result |",
         f"|{'-' * (w + 2)}|----------------|------|--------|"]
for name, a, b, secs, ok, _ in rows:
    table.append(f"| {name.ljust(w)} | {f'{a} / {b}'.rjust(14)} | {f'{secs:.0f}s'.rjust(4)} | {('pass' if ok else 'FAIL').ljust(6)} |")
bad = [r for r in rows if not r[4]]
summary_file = f'tests/output/summary-{mode}.md'
final = f'{len(rows) - len(bad)} of {len(rows)} suites passed.' + (' Failed: ' + ', '.join(r[0] for r in bad) + '.' if bad else '') + f' Summary: {summary_file}'
open(os.path.join(OUT, f'summary-{mode}.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(table + ['', final]) + '\n')
if not args.quiet:
    print('\n' + '\n'.join(table))
print(('\n' if not args.quiet else '') + final)
sys.exit(1 if bad else 0)
