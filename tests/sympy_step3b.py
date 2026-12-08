"""Diagram step 3b (docs/diagram-audit.md 5.10): new graph questions for Ch 17 (parabolas) and Ch 11 (lines).
Each question is written from the skill in the local ICE-EM Year 9 sections 17E, 17G, 11D and 11E (no textbook text,
numbers or questions copied). Every answer AND every alternative is recomputed here with sympy, from the question's
own equation or points, and must agree. The figure's curve or line must be the question's own (its equation, its
points), and each question must appear in index.html exactly as written here.

Usage:
  python sympy_step3b.py [index.html]          check (run-all)
  python sympy_step3b.py --write [index.html]  put the questions into EXTRA_QUESTIONS in index.html (replacing an
                                               earlier copy) and rewrite the step 3b section of docs/new-questions-review.md
"""
import json, os, re, subprocess, sys
from sympy import symbols, Rational, sqrt, solve, simplify, expand, Eq, Poly, S, nsimplify
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
x, y, b, c, k, m = symbols('x y b c k m')
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
SYM = {'x': x, 'y': y, 'b': b, 'c': c, 'k': k, 'm': m}

def P(s):
    """A maths string as written in the app (−, ², ¼, spaces) to a sympy expression."""
    s = str(s).replace('−', '-').replace('–', '-').replace('²', '**2').replace('¼', '+1/4').replace('½', '+1/2').replace(' ', '')
    return parse_expr(s, local_dict=SYM, transformations=TR)

def rhs(eq):
    """'y = x² − 6x + 5' (label or fig eq) to the expression in x."""
    l, r = str(eq).split('=')
    assert l.strip() == 'y', eq
    return expand(P(r))

QS = []
def Q(ch, s, q, a, alts, h, kind, val, fig, unordered=False, need_text=None):
    QS.append(dict(ch=ch, s=s, q=q, a=a, alts=alts, h=h, kind=kind, val=val, fig=fig, unordered=unordered))

def G(need, xr, yr, sketch=True, **kw):
    f = {'t': 'grid', 'need': need}
    if sketch: f['style'] = 'sketch'
    elif need == 'R': f['read'] = True   # a "Use the graph" grid: every whole number on its tick (5.10)
    f.update(kw); f['x'] = xr; f['y'] = yr
    return f

def pt(at, l, n=None):
    d = {'at': at, 'l': l}
    if n: d['n'] = n
    return d

# ======================================================================== Ch 17: graphs of quadratics (17E, 17G)
f = rhs('y = x² − 6x + 5')
Q(17, 'A', "Use the graph of y = x² − 6x + 5. What are the x-intercepts?", "x=1 or x=5", ["1 or 5", "1, 5", "1 and 5", "x = 1 or x = 5"],
  "Read where the curve crosses the x-axis: x = 1 and x = 5. Check: 1 − 6 + 5 = 0 and 25 − 30 + 5 = 0.",
  'set', set(solve(f, x)), G('R', [-1, 7], [-5, 5], sketch=False, curves=[{'eq': 'y=x^2-6x+5', 'l': 'y = x² − 6x + 5'}]))
f = rhs('y = x² − 2x − 8')
Q(17, 'A', "Find the y-intercept of y = x² − 2x − 8.", "−8", ["(0, −8)", "y = −8"],
  "Put x = 0: y = 0 − 0 − 8 = −8. The curve crosses the y-axis at (0, −8).",
  'yint', f.subs(x, 0), G('H', [-3, 6], [-10, 2], curves=[{'eq': 'y=x^2-2x-8', 'l': 'y = x² − 2x − 8'}]))
f = rhs('y = (x − 2)² + 3')
Q(17, 'A', "Write down the turning point of y = (x − 2)² + 3.", "(2,3)", ["(2, 3)", "2, 3"],
  "y = (x − h)² + k has its turning point at (h, k). Here h = 2 and k = 3, so the turning point is (2, 3).",
  'pt', 'vertex', G('H', [-1, 7], [-1, 9], curves=[{'eq': 'y=(x-2)^2+3', 'l': 'y = (x − 2)² + 3'}]))
f = rhs('y = (x + 1)² − 4')
Q(17, 'A', "Write down the equation of the axis of symmetry of y = (x + 1)² − 4.", "x=−1", ["x = −1"],
  "The turning point of y = (x + 1)² − 4 is (−1, −4). The axis of symmetry is the vertical line through it: x = −1.",
  'eqx', 'axis', G('H', [-4, 5], [-5, 4], curves=[{'eq': 'y=(x+1)^2-4', 'l': 'y = (x + 1)² − 4'}]))
Q(17, 'B', "Find the x-intercepts of y = x² + 4x − 5.", "x=1 or x=−5", ["1 or −5", "1, −5", "1 and −5", "x = 1 or x = −5"],
  "Put y = 0: x² + 4x − 5 = 0, so (x + 5)(x − 1) = 0 and x = −5 or x = 1. The intercepts are (−5, 0) and (1, 0).",
  'set', 'roots', G('H', [-6, 4], [-10, 2], curves=[{'eq': 'y=x^2+4x-5', 'l': 'y = x² + 4x − 5'}]))
Q(17, 'B', "By completing the square, find the turning point of y = x² − 6x + 7.", "(3,−2)", ["(3, −2)", "3, −2"],
  "x² − 6x + 7 = (x² − 6x + 9) − 9 + 7 = (x − 3)² − 2, so the turning point is (3, −2).",
  'pt', 'vertex', G('H', [-1, 6], [-3, 6], curves=[{'eq': 'y=x^2-6x+7', 'l': 'y = x² − 6x + 7'}]))
Q(17, 'B', "Use the graph of y = x² − 4x + 6. How many solutions does x² − 4x + 6 = 0 have?", "0", ["none", "no solutions", "0 solutions"],
  "The lowest point of the curve is above the x-axis, so the curve never meets it: 0 solutions. Check: Δ = 16 − 24 = −8 < 0.",
  'count', 'count', G('R', [-1, 6], [-1, 8], sketch=False, curves=[{'eq': 'y=x^2-4x+6', 'l': 'y = x² − 4x + 6'}]))
Q(17, 'B', "Use the graph of y = −x² + 2x + 3. What are the x-intercepts?", "x=−1 or x=3", ["−1 or 3", "−1, 3", "−1 and 3", "x = −1 or x = 3"],
  "Read where the curve crosses the x-axis: x = −1 and x = 3. Check: −1 − 2 + 3 = 0 and −9 + 6 + 3 = 0.",
  'set', 'roots', G('R', [-2, 6], [-5, 5], sketch=False, curves=[{'eq': 'y=-x^2+2x+3', 'l': 'y = −x² + 2x + 3'}]))
Q(17, 'C', "A parabola crosses the x-axis at (−1, 0) and (4, 0), and the y-axis at (0, −4). Find its equation in the form y = x² + bx + c.",
  "y=x²−3x−4", ["y = x² − 3x − 4", "y=x^2-3x-4"],
  "The x-intercepts give y = (x + 1)(x − 4) = x² − 3x − 4. Check the y-intercept: x = 0 gives y = −4.",
  'eqy', 'through', G('H', [-2, 5], [-7, 4], pts=[pt([-1, 0], '(−1, 0)'), pt([4, 0], '(4, 0)'), pt([0, -4], '(0, −4)')], curves=[{'eq': 'y=x^2-3x-4'}]))
Q(17, 'C', "The parabola y = x² + bx + c has its turning point at (−2, 1). Find b and c.", "b=4, c=5", ["b = 4, c = 5", "c = 5, b = 4"],
  "With turning point (−2, 1): y = (x + 2)² + 1 = x² + 4x + 4 + 1 = x² + 4x + 5. So b = 4 and c = 5.",
  'pairs', 'bc', G('H', [-5, 1], [-1, 9], pts=[pt([-2, 1], '(−2, 1)')], curves=[{'eq': 'y=x^2+4x+5', 'l': 'y = x² + bx + c'}]))
Q(17, 'D', "For what value of k does the horizontal line y = k touch the parabola y = x² − 4x + 1 at exactly one point?", "−3", ["k = −3"],
  "x² − 4x + 1 = (x − 2)² − 3, so the turning point is (2, −3). A horizontal line meets the curve at exactly one point only through the turning point: k = −3.",
  'num', 'touch', G('H', [-1, 5], [-4, 6], curves=[{'eq': 'y=x^2-4x+1', 'l': 'y = x² − 4x + 1'}]))
Q(17, 'D', "The parabola y = x² − x − 6 meets the x-axis at A and B, and the y-axis at C. Find the area of triangle ABC.", "15", ["15 units²", "15 square units"],
  "x² − x − 6 = (x − 3)(x + 2) = 0, so A and B are (−2, 0) and (3, 0): AB = 5. C is (0, −6), so the height is 6. Area = ½ × 5 × 6 = 15.",
  'num', 'area', G('H', [-3, 5], [-7, 3], pts=[pt([-2, 0], 'A', 'A'), pt([3, 0], 'B', 'B'), pt([0, -6], 'C', 'C')], polys=[['A', 'B', 'C']],
                   curves=[{'eq': 'y=x^2-x-6', 'l': 'y = x² − x − 6'}]))

# ======================================================================== Ch 11: lines on a graph (11D, 11E)
Q(11, 'A', "Use the graph: what is the y-intercept of the straight line shown?", "1", ["(0, 1)"],
  "The line crosses the y-axis at (0, 1), so the y-intercept is 1.",
  'yint', 'line', G('R', [-3, 3], [-4, 6], sketch=False, lines=[{'eq': 'y=2x+1'}]))
Q(11, 'A', "Use the graph: what is the gradient?", "3", ["m = 3"],
  "From (0, −2) to (1, 1) the line rises 3 for a run of 1, so the gradient is 3 ÷ 1 = 3.",
  'grad', 'line', G('R', [-2, 3], [-4, 5], sketch=False, lines=[{'eq': 'y=3x-2'}]))
Q(11, 'B', "Use the graph: find the gradient of this line, which slopes down.", "−1/2", ["−0.5", "m = −1/2"],
  "From (0, 3) to (2, 2) the line falls 1 for a run of 2, so the gradient is −1 ÷ 2 = −1/2.",
  'grad', 'line', G('R', [-1, 7], [-2, 5], sketch=False, lines=[{'eq': 'y=-0.5x+3'}]))
Q(11, 'B', "A straight line passes through the points (1, 1) and (3, −5) shown. Find its equation.", "y=−3x+4", ["y = −3x + 4", "y = 4 − 3x"],
  "m = (−5 − 1) ÷ (3 − 1) = −6 ÷ 2 = −3. Then y − 1 = −3(x − 1), so y = −3x + 4.",
  'eqy', 'line2', G('H', [-1, 4], [-6, 2], pts=[pt([1, 1], '(1, 1)'), pt([3, -5], '(3, −5)')], lines=[{'through': ['#0', '#1'], 'ext': 0.6}]))
Q(11, 'C', "A line passes through A(−1, −4) and B(2, 2). Find the point where it crosses the x-axis.", "(1,0)", ["(1, 0)", "1, 0"],
  "m = (2 − (−4)) ÷ (2 − (−1)) = 6 ÷ 3 = 2, so y = 2x + c, and −4 = −2 + c gives c = −2: y = 2x − 2. On the x-axis y = 0, so 2x − 2 = 0 and x = 1. The point is (1, 0).",
  'pt', 'xcross', G('H', [-2, 3], [-5, 3], pts=[pt([-1, -4], 'A(−1, −4)', 'A'), pt([2, 2], 'B(2, 2)', 'B')], lines=[{'through': ['A', 'B'], 'ext': 0.6}]))
Q(11, 'D', "The line through (−2, 7) and (4, −5) meets the x-axis at P and the y-axis at Q. O is the origin. Find the area of triangle OPQ.", "2.25", ["9/4", "2¼", "2.25 units²"],
  "m = (−5 − 7) ÷ (4 − (−2)) = −12 ÷ 6 = −2, so y = −2x + c with 7 = 4 + c, c = 3: y = −2x + 3. So Q = (0, 3), and y = 0 gives x = 1.5, so P = (1.5, 0). Area = ½ × 1.5 × 3 = 2.25.",
  'num', 'opq', G('H', [-3, 5], [-6, 8], pts=[pt([-2, 7], '(−2, 7)'), pt([4, -5], '(4, −5)'), pt([1.5, 0], 'P', 'P'), pt([0, 3], 'Q', 'Q')],
                  lines=[{'through': ['#0', '#1'], 'ext': 0.6}]))

# ------------------------------------------------------------------------ truth, recomputed from the figure's own data
def fig_curve(e):
    return rhs((e['fig'].get('curves') or [{}])[0].get('eq', 'y=0'))

def fig_line(e):
    L = e['fig']['lines'][0]
    if 'eq' in L: return rhs(L['eq'])
    pts = {p.get('n') or f'#{i}': p['at'] for i, p in enumerate(e['fig']['pts'])}
    (x1, y1), (x2, y2) = [[nsimplify(v) for v in pts[n]] for n in L['through']]
    mm = (y2 - y1) / (x2 - x1)
    return expand(mm * (x - x1) + y1)

def truth(e):
    v = e['val']
    if v not in ('vertex', 'axis', 'roots', 'count', 'through', 'bc', 'touch', 'area', 'line', 'line2', 'xcross', 'opq'):
        return v
    if v == 'line':
        f = fig_line(e)
        return f.subs(x, 0) if e['kind'] == 'yint' else Poly(f, x).coeff_monomial(x)
    if v == 'line2': return fig_line(e)
    if v == 'xcross': return (solve(fig_line(e), x)[0], 0)
    if v == 'opq':
        f = fig_line(e); px = solve(f, x)[0]; qy = f.subs(x, 0)
        # P and Q in the figure must be where the line meets the axes
        pts = {p.get('n'): p['at'] for p in e['fig']['pts']}
        assert nsimplify(pts['P'][0]) == px and pts['P'][1] == 0 and pts['Q'][0] == 0 and nsimplify(pts['Q'][1]) == qy, 'P, Q not on the line'
        return Rational(1, 2) * abs(px) * abs(qy)
    f = fig_curve(e)
    a2, b1 = Poly(f, x).coeff_monomial(x**2), Poly(f, x).coeff_monomial(x)
    h = -b1 / (2 * a2)
    if v == 'vertex': return (h, f.subs(x, h))
    if v == 'axis': return h
    if v == 'roots': return set(solve(f, x))
    if v == 'count': return len([r for r in solve(f, x) if r.is_real])
    if v == 'touch': return f.subs(x, h)
    if v == 'through':
        # the curve through the labelled points, and those points on it
        for p in e['fig']['pts']: assert f.subs(x, nsimplify(p['at'][0])) == nsimplify(p['at'][1]), 'labelled point not on the curve'
        return f
    if v == 'bc':
        tp = e['fig']['pts'][0]['at']
        assert (h, f.subs(x, h)) == (nsimplify(tp[0]), nsimplify(tp[1])), 'labelled turning point is not the turning point'
        return {b: b1, c: f.subs(x, 0)}
    if v == 'area':
        pts = {p['n']: p['at'] for p in e['fig']['pts']}
        rs = sorted(solve(f, x)); assert [pts['A'][0], pts['B'][0]] == rs and pts['A'][1] == pts['B'][1] == 0, 'A, B are not the x-intercepts'
        assert pts['C'] == [0, f.subs(x, 0)], 'C is not the y-intercept'
        return Rational(1, 2) * (rs[1] - rs[0]) * abs(f.subs(x, 0))
    raise ValueError(v)

WORDS0 = {'none', 'no solutions', '0 solutions', 'no solution', 'zero'}
def read(kind, s):
    """An answer as the student might type it (one of the stored forms) to its value."""
    t = s.replace('−', '-').strip()
    if kind == 'set':
        t = re.sub(r'x\s*=\s*', '', t)
        return {P(v) for v in re.split(r'\s*(?:,|\bor\b|\band\b)\s*', t) if v}
    if kind == 'pt':
        u = t.strip('()').split(',');  return (P(u[0]), P(u[1]))
    if kind == 'yint':
        if t.startswith('('):
            u = t.strip('()').split(','); assert P(u[0]) == 0; return P(u[1])
        return P(re.sub(r'^y\s*=', '', t))
    if kind == 'grad': return P(re.sub(r'^m\s*=', '', t))
    if kind == 'eqx':
        assert re.match(r'^x\s*=', t); return P(t.split('=')[1])
    if kind == 'eqy':
        assert re.match(r'^y\s*=', t); return expand(P(t.split('=', 1)[1]))
    if kind == 'pairs':
        return {SYM[a.strip()]: P(v) for a, v in (p.split('=') for p in t.split(','))}
    if kind == 'count': return 0 if t in WORDS0 else P(t.replace('solutions', ''))
    if kind == 'num':
        return P(re.sub(r'^k\s*=', '', re.sub(r'\s*(units²|square units)$', '', t)))
    raise ValueError(kind)

def same(a, b):
    if isinstance(a, set): return {simplify(v) for v in a} == {simplify(v) for v in b}
    if isinstance(a, tuple): return len(a) == len(b) and all(simplify(p - q) == 0 for p, q in zip(a, b))
    if isinstance(a, dict): return set(a) == set(b) and all(simplify(a[k_] - b[k_]) == 0 for k_ in a)
    return simplify(a - b) == 0

def check_fig(e):
    """The figure draws the question's own curve: its label (if any) and the question text give the same equation."""
    probs = []
    for K in e['fig'].get('curves', []):
        if K.get('l'):
            if K['l'] not in e['q']: probs.append(f"curve label {K['l']} is not in the question text")
            if 'b' not in K['l'] and simplify(rhs(K['l']) - rhs(K['eq'])) != 0: probs.append(f"curve {K['eq']} is not its label {K['l']}")
    eqs = re.findall(r'y = [−\-\d(x][^.?:,]*?(?=\. |\? |\?$|\.$| has | at | touch| meets|$)', e['q'])
    for K in e['fig'].get('curves', []):
        if eqs and 'b' not in eqs[0] and simplify(rhs(eqs[0]) - rhs(K['eq'])) != 0: probs.append(f"the curve {K['eq']} is not the question's {eqs[0]}")
    for p in e['fig'].get('pts', []):
        if p['l'] not in e['q']: probs.append(f"point label {p['l']} is not in the question text")
    return probs

def verify(e):
    """[] when the answer and every alt agree with sympy's value, and the figure is the question's own."""
    tv = truth(e); probs = check_fig(e)
    for s in [e['a'], *e['alts']]:
        try:
            if not same(tv, read(e['kind'], s)): probs.append(f'"{s}" is not {tv}')
        except Exception as ex: probs.append(f'"{s}" cannot be read ({ex})')
    return probs

def as_app(e):
    o = {'s': e['s'], 'q': e['q'], 'fig': e['fig'], 'a': e['a'], 'alts': e['alts'], 'h': e['h']}
    if e['unordered']: o['unordered'] = True
    return o

NEW = QS  # for sympy_check.py

def extra_line(src):
    i = src.index('const EXTRA_QUESTIONS='); j = src.index('\n', i)
    return i, j, json.loads(src[i + len('const EXTRA_QUESTIONS='):j].rstrip(';'))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--write']
    html = args[0] if args else os.path.join(HERE, '..', 'index.html')
    passed = total = 0
    for e in QS:
        total += 1; pr = verify(e)
        if pr: print(f"FAIL Ch {e['ch']} {e['s']} {e['q']}: " + '; '.join(pr))
        else: passed += 1; print(f"PASS Ch {e['ch']} {e['s']} {e['q']} = {e['a']} (and {len(e['alts'])} alts)")
    src = open(html, encoding='utf-8', newline='').read()
    i, j, EX = extra_line(src)
    if '--write' in sys.argv:
        assert passed == total, 'fix the failures before writing'
        mine = {e['q'] for e in QS}
        for ch in ('11', '17'):
            EX[ch] = [q for q in EX[ch] if q['q'] not in mine] + [as_app(e) for e in QS if str(e['ch']) == ch]
        src = src[:i] + 'const EXTRA_QUESTIONS=' + json.dumps(EX, ensure_ascii=False, separators=(',', ':')) + ';' + src[j:]
        open(html, 'w', encoding='utf-8', newline='').write(src)
        # review list: IDs from the app itself
        dump = os.path.join(HERE, 'output', 'chapters-3b.json'); os.makedirs(os.path.dirname(dump), exist_ok=True)
        subprocess.run(['node', os.path.join(HERE, 'dump-chapters.js'), html, dump], check=True)
        ids = {(c['id'], q['q']): q['id'] for c in json.load(open(dump, encoding='utf-8')) for q in c['questionPool']}
        md_p = os.path.join(HERE, '..', 'docs', 'new-questions-review.md'); md = open(md_p, encoding='utf-8', newline='').read()
        A, Z = '<!-- step3b:start -->', '<!-- step3b:end -->'
        out = [A, '## Step 3b: graph questions (Ch 17 parabolas, Ch 11 lines)', '',
               f'{len(QS)} new questions (branch `feature/diagrams-step3b`, docs/diagram-audit.md 5.10). Written from the skills of '
               'ICE-EM Year 9 sections 17E, 17G, 11D and 11E; no textbook question, number or text is used. Every answer and every '
               'alternative is recomputed with sympy from the question\'s own equation or points (`tests/sympy_step3b.py`). '
               '**Figure:** *numbered grid* (reading the graph is the skill; the question says "Use the graph"; the figure is '
               'REQUIRED) or *sketch* (axes, the curve or line and the given points only; no grid, no numbers; HELPFUL). The '
               'figure never marks the answer: no turning point, axis of symmetry or intercept unless the question gives it.', '']
        for ch in (17, 11):
            out.append(f'### Chapter {ch}')
            for e in [e for e in QS if e['ch'] == ch]:
                f = e['fig']; kind = 'sketch' if f.get('style') == 'sketch' else 'numbered grid'
                what = '; '.join([*(f"parabola {K['eq']}" + (f" labelled “{K['l']}”" if K.get('l') else ' (no label: the equation is the answer)') for K in f.get('curves', [])),
                                  *(f"line {L['eq']} (no label)" if 'eq' in L else 'line through the given points, a little past each' for L in f.get('lines', [])),
                                  *([f"points {', '.join(p['l'] for p in f['pts'])}"] if f.get('pts') else []),
                                  *([f"triangle {''.join(pp)}" for pp in f.get('polys', [])])])
                out.append(f"- **[{e['s']}]** `{ids.get((ch, e['q']), '?')}` {e['q']}  \n  **Answer:** {e['a']}" + (' *(any order)*' if e['unordered'] else '')
                           + f" — also accepts: {', '.join(e['alts'])}  \n  *Hint/model:* {e['h']}  \n"
                           + f"  *Figure:* {kind}, {'REQUIRED' if f['need'] == 'R' else 'HELPFUL'}, x {f['x'][0]} to {f['x'][1]}, y {f['y'][0]} to {f['y'][1]}: {what}  \n"
                           + f"  *Checked by:* sympy, answer and all {len(e['alts'])} alternatives")
            out.append('')
        out.append(Z)
        block = '\n'.join(out)
        md = re.sub(re.escape(A) + r'[\s\S]*?' + re.escape(Z), lambda _: block, md) if A in md else md.rstrip('\n') + '\n\n' + block + '\n'
        open(md_p, 'w', encoding='utf-8', newline='').write(md)
        print('wrote', len(QS), 'questions to', html, 'and the step 3b section of docs/new-questions-review.md')
    else:
        # each question is in index.html exactly as written here
        have = {(int(ch), q['q']): q for ch, qs in EX.items() for q in qs}
        for e in QS:
            total += 1
            if have.get((e['ch'], e['q'])) == as_app(e): passed += 1
            else: print(f"FAIL not in index.html as written here: Ch {e['ch']} {e['q']}")
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
