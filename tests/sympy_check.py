"""Recompute every computable answer in index.html with sympy and compare with the stored answer.

- Original questions: expected values in sympy_original.py (keyed by chapter.index of the original pools).
- Questions added later: the bank in sympy_new_bank.py (with the step 4 figures and the 2-17akyuh old text, which must match index.html), and the step 3b graph questions in sympy_step3b.py; each must appear in index.html with the same
  answer and alternatives, and its answer must agree with the bank's sympy value.
- Answers that cannot be computed (RHS, SAS, proofs) are listed as MANUAL and not counted.

Usage: python sympy_check.py [path/to/index.html]   (default: ../index.html)
"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'index.html')
out_dir = os.path.join(HERE, 'output'); os.makedirs(out_dir, exist_ok=True)
dump = os.path.join(out_dir, 'chapters.json')
subprocess.run(['node', os.path.join(HERE, 'dump-chapters.js'), src, dump], check=True)
chapters = json.load(open(dump, encoding='utf-8'))

import sympy_original as orig
import sympy_new_bank as bank
import sympy_step3b as step3b   # step 3b graph questions: every answer and alt checked there

passed = total = manual = 0; problems = []
for line in orig.run(chapters):
    qid, status = line.split(' ', 1)
    if status.startswith('MANUAL'): manual += 1; continue
    total += 1
    if status == 'ok': passed += 1
    else: problems.append(f'original {qid}: {status}')

added = {}
for c in chapters:
    for q in c['questionPool'][orig.OLD_COUNTS[c['id']]:]:
        added[(c['id'], q['q'])] = q
for e in bank.NEW:
    q = added.pop((e['ch'], e['q']), None)
    if q is None: total += 1; problems.append(f"added ch{e['ch']}: not found in index.html: {e['q']}"); continue
    if e['kind'] == 'proof': manual += 1; continue
    total += 1
    same = q['a'] == e['a'] and q.get('alts', []) == e['alts']
    # step 4: a figure or old text (idq) in the bank must be in index.html exactly (written there by sympy_new_bank.py --write)
    if (e.get('fig') and q.get('fig') != e['fig']) or (e.get('idq') and q.get('idq') != e['idq']):
        problems.append(f"added ch{e['ch']}: {e['q']} | its fig or idq differs from sympy_new_bank.py (run sympy_new_bank.py --write)"); continue
    if same and bank.verify(e): passed += 1
    else: problems.append(f"added ch{e['ch']}: {e['q']} | stored {q['a']} | bank {e['a']} | sympy agrees: {bank.verify(e)}")
for e in step3b.NEW:
    q = added.pop((e['ch'], e['q']), None); total += 1
    pr = ['not found in index.html'] if q is None else (['answer or alts differ'] if (q['a'], q.get('alts', [])) != (e['a'], e['alts']) else step3b.verify(e))
    if pr: problems.append(f"step 3b ch{e['ch']}: {e['q']}: {'; '.join(pr)}")
    else: passed += 1
for (ch, text) in added:
    total += 1; problems.append(f'added ch{ch}: question in index.html has no sympy entry: {text}')

for p in problems: print('FAIL', p)
print(f'sympy: {passed} of {total} computable answers agree; {manual} manual (RHS/SAS/proofs, not computable)')
print(f'RESULT {passed}/{total}')
sys.exit(0 if passed == total else 1)
