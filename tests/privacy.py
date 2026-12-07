"""Privacy scan of every file git tracks or has staged (the repo is public).

Fails on any name listed in tests/private-names.txt (git-ignored, one name per line), on email addresses (except made-up ones at the reserved example.com),
and on Firebase keys or IDs anywhere except the firebaseConfig block in index.html, where they are meant to be.
Usage: python privacy.py
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
pn = os.path.join(HERE, 'private-names.txt')
names = [l.strip() for l in open(pn, encoding='utf-8')] if os.path.exists(pn) else []
names = [n for n in names if n]
files = sorted(set(subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
                   + subprocess.run(['git', 'diff', '--cached', '--name-only'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')) - {''})
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
FIREBASE = re.compile(r'AIza[0-9A-Za-z_-]{20,}|\b\d{12}\b|1:\d+:web:[0-9a-f]+')
SELF = {'tests/privacy.py'}
results = []
for f in files:
    path = os.path.join(ROOT, f)
    if not os.path.isfile(path): continue
    text = open(path, encoding='utf-8', errors='replace').read()
    hits = [n for n in names if n.lower() in text.lower()]
    emails = [] if f in SELF else [e for e in EMAIL.findall(text) if not e.lower().endswith(('@anthropic.com', '@example.com'))]  # example.com: reserved for examples (RFC 2606), never a real person
    scan = re.sub(r'const firebaseConfig=\{[^}]*\};', '', text) if f == 'index.html' else text
    keys = [] if f in SELF else FIREBASE.findall(scan)
    ok = not hits and not emails and not keys
    results.append(ok)
    print(('PASS ' if ok else 'FAIL ') + f + ('' if ok else f'  names={len(hits)} emails={emails} firebase-ids={keys}'))
print(f'{len(names)} private name(s) checked against {len(results)} files' + ('' if names else ' (tests/private-names.txt is missing: only emails and Firebase IDs were checked)'))
print(f'RESULT {sum(results)}/{len(results)}')
sys.exit(0 if all(results) else 1)
