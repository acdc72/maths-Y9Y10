"""Stage 4 (Years 7-8) course bank: the only source of the s4 content (docs/courses-design.md 2.5, 2.11, 2.12).

Phase 1a: the 10 Year 7 units, each 8 L1 (one step), 8 L2 (two steps or a twist) and 6 L3 (several steps, working
backwards or spotting structure) questions, and 3 or 4 Summary cards. Every question is written here with its numbers
as Python values; its answer is computed from those numbers with sympy (`val`) and the answer and every alternative
form are made from that value by the formatters below, never typed by hand. Each answer and alt is then parsed back
with sympy and compared with `val`. Worked examples in the Summary cards are computed the same way.

Usage (from the repo root or tests/):
  python tests/sympy_s4_bank.py            check everything (see CHECKS); content/s4.js, the s4 version in index.html
                                           and the generated part of docs/s4-questions-review.md must be up to date
  python tests/sympy_s4_bank.py --write    write content/s4.js, the s4 version in index.html and the review doc
Deliberate faults (always run in check mode): a wrong answer, a missing hint, a wrong level count, a stale version.
"""
import hashlib, itertools, json, os, re, subprocess, sys
from sympy import Rational, Integer, Poly, expand, symbols, factorint, sqrt, root, solve, Symbol, Eq, nsimplify, asin, pi, N as Nf
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 's4.js')
DOC = os.path.join(ROOT, 'docs', 's4-questions-review.md')
R = Rational
x, y, a, b, n, p, k, w, t = symbols('x y a b n p k w t')
SYMS = {s.name: s for s in [x, y, a, b, n, p, k, w, t]}
MINUS = '\u2212'
STRATEGIES = ['Working backwards', 'Bar model', 'List systematically', 'Spot the structure', 'Draw a diagram', 'Guess and check',
              'Convert units first', 'Count in layers / Visualise', 'Count the opposite', 'Write an equation', 'Use a formula',
              'Use the complement', 'Number line', 'Work step by step', 'Use a rate or ratio', 'Split into parts']
LEVELS = {'L1': 8, 'L2': 8, 'L3': 6}
UNITS_SPEC = [  # (title, outcome, strand) in this order, all Year 7
    ('Integers', 'MA4-INT-C-01', 'Number and algebra'),
    ('Fractions and decimals', 'MA4-FRC-C-01', 'Number and algebra'),
    ('Percentages', 'MA4-FRC-C-01', 'Number and algebra'),
    ('Algebraic expressions', 'MA4-ALG-C-01', 'Number and algebra'),
    ('Equations', 'MA4-EQU-C-01', 'Number and algebra'),
    ('Primes, roots and indices', 'MA4-IND-C-01', 'Number and algebra'),
    ('Perimeter', 'MA4-LEN-C-01', 'Measurement and space'),
    ('Area', 'MA4-ARE-C-01', 'Measurement and space'),
    ('Angle relationships', 'MA4-ANG-C-01', 'Measurement and space'),
    ('Data and graphs', 'MA4-DAT-C-01', 'Statistics and probability'),
]

# ============================================================================ formatters (value -> answer text)
SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')
UNSUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')
def sup(e): return str(e).translate(SUP)

def terminating(v):
    q = R(v).q
    for f in (2, 5):
        while q % f == 0: q //= f
    return q == 1

def numstr(v, frac=False):
    """Exact text of a rational: an integer, a terminating decimal, or p/q (also when frac=True). − for negatives."""
    v = R(v); neg = v < 0; v = abs(v)
    if v.q == 1: s = str(v.p)
    elif terminating(v) and not frac:
        e = 0
        while (v * 10 ** e).q != 1: e += 1
        d = str((v * 10 ** e).p).rjust(e + 1, '0'); s = d[:-e] + '.' + d[-e:]
    else: s = f'{v.p}/{v.q}'
    return (MINUS if neg else '') + s
N = numstr

def money(v):
    v = R(v); s = numstr(v)
    if v.q != 1:
        assert (v * 100).q == 1, v
        s = f'{float(abs(v)):.2f}'; s = (MINUS if v < 0 else '') + s
    return s

def pretty(e, const_first=False):
    """A polynomial as the app writes it: x²+5x−14 (terms by degree, then alphabetical; − for minus)."""
    e = expand(e); syms = sorted(e.free_symbols, key=str)
    if not syms: return numstr(e)
    P = Poly(e, *syms); terms = P.terms()
    terms.sort(key=lambda t_: (-sum(t_[0]), [-z for z in t_[0]]))
    if const_first: terms.sort(key=lambda t_: sum(t_[0]) != 0)
    out = ''
    for i, (mon, c) in enumerate(terms):
        c = R(c); m = ''.join(f'{s.name}{sup(z) if z != 1 else ""}' for s, z in zip(syms, mon) if z)
        body = (numstr(abs(c)) if (abs(c) != 1 or not m) else '') + m
        out += (MINUS if c < 0 else ('+' if i else '')) + body
    return out

def ascii_(s): return re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+', lambda m_: '^' + m_.group(0).translate(UNSUP), s).replace(MINUS, '-')

def pretty_factor(e):
    """Common factor taken out: 6x+15 -> 3(2x+5), 8ab+12a -> 4a(2b+3)."""
    e = expand(e); syms = sorted(e.free_symbols, key=str); P = Poly(e, *syms); terms = P.terms()
    from math import gcd
    g = 0
    for _, c in terms: g = gcd(g, int(c))
    mins = [min(t_[0][i] for t_ in terms) for i in range(len(syms))]
    pre = Integer(g)
    for s, z in zip(syms, mins): pre *= s ** z
    inner = expand(e / pre)
    return (pretty(pre) if pre != 1 else '') + '(' + pretty(inner) + ')', pre, inner

# ============================================================================ the bank
UNITS = []      # one dict per unit
BANK = []       # every question (dict)
CUR = None

def unit(i):
    global CUR
    title, outcome, strand = UNITS_SPEC[i - 1]
    CUR = dict(id=i, num=f'Unit {i}', title=title, strand=strand, year=7, outcome=outcome, concepts=[], questionPool=[])
    UNITS.append(CUR)

def card(icon, title, summary, idea, worked, mistake):
    """A Summary card in the Year 9 style: the idea, one worked example, one common mistake (the app's .tip style adds
    the words "Common mistake:")."""
    CUR['concepts'].append(dict(icon=icon, title=title, summary=summary,
        detail=f'<p>{idea}</p><div class="worked">{worked}</div><div class="tip">{mistake[0].upper() + mistake[1:]}</div>'))

def Q(s, q, val, kind='num', h='', strat=None, fig=None, unit_=None, var=None, const_first=False):
    """One question. kind: num | money | pct | deg | frac | expr | exprw (also the factored form) | factor | list | pm |
    pf (prime factors in index form) | power (one power, base^e). val is the sympy value the answer is made from."""
    e = dict(unit=CUR['id'], s=s, q=q, val=val, kind=kind, h=h, strategy=strat, fig=fig, unit_=unit_, var=var, const_first=const_first)
    e['a'], e['alts'] = answer_forms(e); e['w'] = wrong_forms(e)
    e['extra'] = [z for z in dict.fromkeys(extra_alts(e)) if z != e['a'] and z not in e['alts']]
    e['alts'] = e['alts'] + e['extra']
    BANK.append(e); CUR['questionPool'].append(e)

# ---- more correct forms a student may type (PR #22 follow-up). The app's isCorrect is not changed (Year 9 marking
# stays identical): these are alts, made here from the answer and checked by sympy like every other alt.
LETTERS_RE = re.compile(r'(?<![a-z])((?:[a-z](?:[⁰¹²³⁴⁵⁶⁷⁸⁹]+|\^\d+)?){2,})')
def letter_orders(form):
    """Every order of the letters in each monomial (number first): 15xy -> 15yx; 6ab(2a+3b) -> 6ba(2a+3b)."""
    toks = LETTERS_RE.findall(form)
    if not toks: return []
    units = [re.findall(r'[a-z](?:[⁰¹²³⁴⁵⁶⁷⁸⁹]+|\^\d+)?', t_) for t_ in toks]
    out = []
    for combo in itertools.product(*[[''.join(p_) for p_ in itertools.permutations(u_)] for u_ in units]):
        it = iter(combo); out.append(LETTERS_RE.sub(lambda m_: next(it), form))
    return [z for z in out if z != form]

def bracket_forms(v):
    """Equal forms with brackets: the common factor taken out, and c − (…) when every other term is negative."""
    v = expand(v); out = []
    f_, pre, inner = pretty_factor(v)
    if pre != 1: out.append(f_)
    c = v.as_coeff_Add()[0]; rest = expand(v - c)
    if c > 0 and rest != 0 and all(R(t_.as_coeff_Mul()[0]) < 0 for t_ in rest.as_ordered_terms()):
        out.append(f'{numstr(c)}{MINUS}({pretty(-rest)})')
    return out

def extra_alts(e):
    kd, v, out = e['kind'], e['val'], []
    if kd == 'pf':  # every order of the prime factors, with ×, * or · between them, powers as ² or ^2
        fs = sorted(factorint(int(v)).items())
        for perm in itertools.permutations(fs):
            for sep in ('×', '*', '·'):
                for pw in (lambda b_, z: f'{b_}{sup(z) if z > 1 else ""}', lambda b_, z: f'{b_}^{z}' if z > 1 else f'{b_}'):
                    out.append(sep.join(pw(b_, z) for b_, z in perm))
    if kd in ('expr', 'exprw', 'factor'):
        forms = [e['a']] + e['alts']
        if kd in ('expr', 'exprw') and 'Write an expression' in e['q'] and 'simplif' not in e['q'].lower():
            for f_ in bracket_forms(v): forms += [f_, ascii_(f_)]
        out += forms
        for f_ in forms: out += letter_orders(f_)
    return out

def answer_forms(e):
    v, kd, alts = e['val'], e['kind'], []
    if kd in ('num', 'pct', 'deg'):
        v = R(v); a_ = numstr(v); assert terminating(v), (e['q'], v)
        if v.q != 1: alts.append(numstr(v, frac=True))
        if kd == 'pct': alts.append(a_ + '%')
        if kd == 'deg': alts.append(a_ + '°')
        if e['unit_']: alts.append(a_ + ' ' + e['unit_'])
        if e['var']: alts.append(e['var'] + '=' + a_)
        return a_, alts
    if kd == 'money':
        a_ = money(v); alts = ['$' + a_]
        if '.' in a_ and a_.endswith('0'): alts.append(numstr(v))
        return a_, alts
    if kd == 'frac':
        v = R(v); a_ = numstr(v, frac=True)
        if v.q != 1 and terminating(v): alts.append(numstr(v))
        if e['unit_']: alts.append(a_ + ' ' + e['unit_'])
        return a_, alts
    if kd == 'expr':
        a_ = pretty(v, e.get('const_first')); return a_, [ascii_(a_)] if ascii_(a_) != a_ else []
    if kd == 'exprw':
        a_ = pretty(v); f_ = pretty_factor(v)[0]; alts = [ascii_(a_)] if ascii_(a_) != a_ else []
        if f_ != '(' + a_ + ')' and not f_.startswith('('): alts.append(f_)
        return a_, alts
    if kd == 'factor':
        a_ = pretty_factor(v)[0]; return a_, [ascii_(a_)] if ascii_(a_) != a_ else []
    if kd == 'list':
        return ', '.join(numstr(z) for z in v), []
    if kd == 'pm':
        r_ = numstr(v); var = e['var'] or 'x'
        return f'{var}=±{r_}', [f'{var}={r_} or {var}={MINUS}{r_}', f'{r_}, {MINUS}{r_}', f'±{r_}']
    if kd == 'pf':
        fs = sorted(factorint(int(v)).items())
        a_ = '×'.join(f'{b_}{sup(z) if z > 1 else ""}' for b_, z in fs)
        return a_, [ascii_(a_), ascii_(a_).replace('×', '*')]
    if kd == 'power':
        b_, z = v; return f'{b_}{sup(z)}', [f'{b_}^{z}']
    raise ValueError(kd)

def wrong_forms(e):
    """Typical wrong answers the app's marking must reject (checked with isCorrect)."""
    v, kd = e['val'], e['kind']
    if kd in ('num', 'pct', 'deg', 'money'):
        v = R(v); ws = [numstr(v + 1)] + ([numstr(-v)] if v else []) + ([numstr(v * 10)] if v else [])
        return ws
    if kd == 'frac':
        v = R(v); return [numstr(v + 1, frac=True)] + ([numstr(1 / v, frac=True)] if v not in (0, 1, -1) else [])
    if kd in ('expr', 'exprw'): return [pretty(v + 1), pretty(2 * v)]
    if kd == 'factor': return [pretty(v), pretty(v + 1)]
    if kd == 'list': return [', '.join(numstr(z) for z in reversed(v))] if list(v) != list(reversed(v)) else []
    if kd == 'pm': return [f'{e["var"] or "x"}={numstr(v)}', numstr(v)]
    if kd == 'pf': return [str(int(v)), str(int(v) + 1)]
    if kd == 'power': return [f'{v[0]}{sup(v[1] + 1)}', f'{v[1]}{sup(v[0])}'] if v[0] != v[1] else [f'{v[0]}{sup(v[1] + 1)}']
    return []

# ---- figures (only the existing types: docs/diagram-audit.md; labels copied from the question text)
RT4 = ['DAB', 'ABC', 'BCD', 'CDA']
def L(s, v=None): return {'l': s, 'v': v} if v is not None else {'l': s}
def f_rect(wl, wv, hl, hv): return {'t': 'quad', 'kind': 'rect', 'need': 'H', 'names': False, 'right': RT4, 'sides': {'AB': L(wl, wv), 'BC': L(hl, hv)}}
def f_square(sl, sv): return {'t': 'quad', 'kind': 'square', 'need': 'H', 'names': False, 'right': RT4, 'sides': {'AB': L(sl, sv)}}
def f_para(wl, wv, sl, sv): return {'t': 'quad', 'kind': 'para', 'need': 'H', 'names': False, 'par': {'AB': 1, 'DC': 1, 'AD': 2, 'BC': 2}, 'sides': {'AB': L(wl, wv), 'BC': L(sl, sv)}}
def f_para_h(bl, bv, hl, hv, side=None):
    f = {'t': 'quad', 'kind': 'para', 'need': 'H', 'names': False, 'par': {'AB': 1, 'DC': 1, 'AD': 2, 'BC': 2}, 'sides': {'AB': L(bl, bv)},
         'height': {'from': 'D', 'on': ['A', 'B'], 'foot': 'F', 'l': hl, 'v': hv}}
    if side:  # the slanted side is labelled too: its angle is set so the height is to scale
        f['sides']['BC'] = L(side[0], side[1]); f['angs'] = {'DAB': {'v': round(float(asin(R(hv) / R(side[1])) * 180 / pi), 3)}}
    return f
def f_trap(bl, bv, tl, tv, hl, hv): return {'t': 'quad', 'kind': 'trap', 'need': 'H', 'names': False, 'par': {'AB': 1, 'DC': 1}, 'sides': {'AB': L(bl, bv), 'DC': L(tl, tv)}, 'height': {'from': 'D', 'on': ['A', 'B'], 'foot': 'F', 'l': hl, 'v': hv}}
def f_rhombus(pl, pv, ql, qv): return {'t': 'quad', 'kind': 'rhombus', 'need': 'H', 'names': False, 'segs': ['AC', 'BD'], 'sides': {'AC': L(pl, pv), 'BD': L(ql, qv)}}
def f_rhombus_side(sl, sv): return {'t': 'quad', 'kind': 'rhombus', 'need': 'H', 'names': False, 'ticks': {'AB': 1, 'BC': 1, 'CD': 1, 'DA': 1}, 'sides': {'AB': L(sl, sv)}}
def f_tri3(c_, b_, a_): return {'t': 'tri', 'need': 'H', 'names': False, 'sides': {'AB': L(*c_), 'AC': L(*b_), 'BC': L(*a_)}}
def f_tri_h(bl, bv, hl, hv): return {'t': 'tri', 'need': 'H', 'names': False, 'sides': {'BC': L(bl, bv)}, 'height': {'from': 'A', 'on': ['B', 'C'], 'foot': 'F', 'l': hl, 'v': hv}}
def f_line(known, kv, other='?'):  # two angles on a straight line: the known one drawn to size, the other "?"
    return {'t': 'angles', 'need': 'H', 'names': False, 'parts': [{'l': known, 'v': kv}, {'l': other}]}
def f_line_alg(l1, l2): return {'t': 'angles', 'need': 'H', 'names': False, 'parts': [{'l': l1}, {'l': l2}]}
def f_stem(rows, key): return {'t': 'stemleaf', 'need': 'R', 'rows': rows, 'key': key}
def f_table(head, rows): return {'t': 'freqtable', 'need': 'R', 'head': head, 'rows': rows}
def stem_values(rows):
    return [int(st) * 10 + int(lf) for st, lv in rows for lf in lv.split()]

# ============================================================================ Unit 1 Integers
unit(1)
o = [-4, 3, -9, 0, 7]
card('🔢', 'Comparing and ordering integers', 'Further right on a number line means greater.',
     'Integers are whole numbers and their negatives. On a number line, a number to the right is greater, so −2 &gt; −8.',
     f'Write {", ".join(N(z) for z in o)} in ascending order:\n= {", ".join(N(z) for z in sorted(o))}',
     f'thinking {N(-9)} is greater than {N(-4)} because 9 &gt; 4. The further below zero, the smaller the number.')
card('➕', 'Adding and subtracting integers', 'Subtracting a negative is the same as adding.',
     'Adding a negative moves left on the number line; subtracting a negative moves right.',
     f'{N(-6)} − ({N(-9)}) = {N(-6)} + 9 = {N(-6 + 9)}',
     f'writing {N(-6)} − ({N(-9)}) as {N(-6 - 9)}. Two minus signs next to each other make a plus.')
card('✖️', 'Multiplying and dividing integers', 'Same signs give a positive; different signs give a negative.',
     'Multiply or divide the numbers, then fix the sign: same signs → positive, different signs → negative.',
     f'({N(-7)}) × 4 = {N(-7 * 4)}\n({N(-36)}) ÷ ({N(-9)}) = {N(R(-36, -9))}',
     f'({N(-3)})² is {N((-3) ** 2)} but {N(-3)}² means −(3²) = {N(-(3 ** 2))}. Use brackets for a negative base.')
card('🧮', 'Order of operations', 'Brackets, powers, × and ÷, then + and −.',
     'Work out brackets first, then powers, then multiplication and division from left to right, then addition and subtraction from left to right.',
     f'{N(-2)} + 3 × ({N(-4)})\n= {N(-2)} + ({N(3 * -4)})\n= {N(-2 + 3 * -4)}',
     f'working left to right without the rules: ({N(-2)} + 3) × ({N(-4)}) = {N((-2 + 3) * -4)} is wrong here.')
vals = [4, -6, 0, -2, 9]
Q('L1', 'Which is greater: −7 or −3?', max(-7, -3), h='−3 is to the right of −7 on a number line, so −3 is greater.')
Q('L1', f'Write these integers in ascending order, separated by commas: {", ".join(N(z) for z in vals)}.', sorted(vals), 'list',
  h=f'Smallest first: {", ".join(N(z) for z in sorted(vals))}')
Q('L1', 'Work out −8 + 13.', R(-8 + 13), h=f'Start at −8 and move 13 to the right: {N(-8 + 13)}')
Q('L1', 'Work out −5 − 9.', R(-5 - 9), h=f'Start at −5 and move 9 to the left: {N(-5 - 9)}')
Q('L1', 'Work out 6 − (−11).', R(6 - (-11)), h=f'Subtracting −11 is adding 11: 6 + 11 = {N(6 + 11)}')
Q('L1', 'Work out −7 × 6.', R(-7 * 6), h=f'Different signs give a negative: 7 × 6 = 42, so {N(-42)}')
Q('L1', 'Work out −56 ÷ (−8).', R(-56, -8), h=f'Same signs give a positive: 56 ÷ 8 = {N(R(56, 8))}')
Q('L1', 'The temperature at dawn was −4 °C. By noon it had risen by 11 degrees. What was the temperature at noon, in °C?', R(-4 + 11), unit_='°C',
  h=f'−4 + 11 = {N(-4 + 11)}')
Q('L2', 'A diver is at −18 m (18 m below the surface). The diver rises 7 m, then goes down 12 m. What is the new position, in metres?', R(-18 + 7 - 12),
  strat='Number line', h=f'−18 + 7 = {N(-18 + 7)}; {N(-18 + 7)} − 12 = {N(-18 + 7 - 12)}')
Q('L2', 'Work out −3 × (−4) − 5 × 2.', R(-3 * -4 - 5 * 2), strat='Work step by step', h=f'(−3) × (−4) = 12 and 5 × 2 = 10; 12 − 10 = {N(-3 * -4 - 5 * 2)}')
Q('L2', 'The highest temperature recorded in a town one year was 14 °C and the lowest was −9 °C. What is the difference between them, in degrees Celsius?', R(14 - (-9)), unit_='°C',
  strat='Number line', h=f'14 − (−9) = 14 + 9 = {N(14 + 9)}')
pr = sorted(s_ for s_ in solve([Symbol('u') * Symbol('v') + 24, Symbol('u') + Symbol('v') - 5], [Symbol('u'), Symbol('v')], dict=True)[0].values())
Q('L2', 'The product of two integers is −24 and their sum is 5. What is the smaller integer?', pr[0], strat='Guess and check',
  h=f'Try factor pairs of 24 with one negative: {N(pr[1])} × ({N(pr[0])}) = −24 and {N(pr[1])} + ({N(pr[0])}) = 5. The smaller is {N(pr[0])}.')
sol = solve(Eq(-15 + x, 6), x)[0]
Q('L2', 'What number must be added to −15 to give 6?', sol, strat='Write an equation', h=f'−15 + n = 6, so n = 6 + 15 = {N(sol)}')
Q('L2', 'Work out (−2)³ + (−3)².', R((-2) ** 3 + (-3) ** 2), strat='Work step by step', h=f'(−2)³ = {N((-2) ** 3)} and (−3)² = {N((-3) ** 2)}; {N((-2) ** 3)} + 9 = {N((-2) ** 3 + 9)}')
Q('L2', 'An account is overdrawn: its balance is −$45. After one deposit the balance is $120. How much was deposited?', R(120 - (-45)), 'money',
  strat='Number line', h=f'From −45 up to 120: 45 + 120 = {money(165)} dollars')
st = -10 + 3 * 6
Q('L2', 'The temperature fell by 3 degrees every hour for 6 hours and finished at −10 °C. What was the starting temperature, in °C?', R(st), unit_='°C',
  strat='Working backwards', h=f'It fell 3 × 6 = 18 degrees in all, so it started at −10 + 18 = {N(st)}')
sol = solve(Eq(n + (n + 1) + (n + 2), -36), n)[0]
Q('L3', 'Three consecutive integers add to −36. What is the smallest of them?', sol, strat='Write an equation',
  h=f'n + (n + 1) + (n + 2) = −36, so 3n + 3 = −36, 3n = −39, n = {N(sol)}')
Q('L3', 'A lift starts at floor 3. It goes down 7 floors, then up 4 floors, then down 9 floors. Floors below the ground floor (0) are negative. Which floor does it finish on?', R(3 - 7 + 4 - 9),
  strat='Number line', h=f'3 − 7 + 4 − 9 = {N(3 - 7 + 4 - 9)}')
pv = R(-2 * -3 * -4 * -5, -6)
Q('L3', 'Work out (−2) × (−3) × (−4) × (−5) ÷ (−6).', pv, strat='Spot the structure',
  h=f'Four negatives multiply to a positive: 2 × 3 × 4 × 5 = 120. Dividing by a negative gives a negative: 120 ÷ (−6) = {N(pv)}')
cw = solve([Eq(Symbol('c') + Symbol('d'), 17), Eq(4 * Symbol('c') - 2 * Symbol('d'), 38)], [Symbol('c'), Symbol('d')])
Q('L3', 'A quiz gives +4 for a correct answer, −2 for a wrong answer and 0 for a blank. A student answered 20 questions, left 3 of them blank and scored 38. How many answers were wrong?',
  cw[Symbol('d')], strat='Guess and check', h=f'17 answers were right or wrong. Try {N(cw[Symbol("c")])} right and {N(cw[Symbol("d")])} wrong: 4 × {N(cw[Symbol("c")])} − 2 × {N(cw[Symbol("d")])} = 38.')
sm = sum((-1) ** i * i for i in range(1, 101))
Q('L3', 'Work out −1 + 2 − 3 + 4 − 5 + 6 − … − 99 + 100.', R(sm), strat='Spot the structure',
  h=f'Pair the terms: (−1 + 2) + (−3 + 4) + … + (−99 + 100) is 50 pairs of 1, so the total is {N(sm)}')
pos, day = -20, 0
while True:
    day += 1; pos += 5
    if pos >= 0: break
    pos -= 3
Q('L3', 'A snail starts at the bottom of a well, at −20 m (20 m below the top). Each day it climbs 5 m and each night it slides back 3 m. On which day does it first reach the top (0 m)?', R(day),
  strat='List systematically', h=f'After each night it is 2 m higher: day 8 ends at −20 + 7 × 2 + 5 = {N(-20 + 7 * 2 + 5)} m; on day {day} it starts at {N(-20 + 8 * 2)} m and climbs 5 m to the top.')

# ============================================================================ Unit 2 Fractions and decimals
unit(2)
card('➕', 'Adding and subtracting fractions', 'Make the denominators the same first.',
     'Write both fractions with a common denominator, then add or subtract the numerators. The denominator stays the same.',
     f'2/3 + 3/4 = 8/12 + 9/12 = {N(R(2, 3) + R(3, 4), frac=True)}',
     'adding the denominators: 2/3 + 3/4 is not 5/7.')
card('✖️', 'Multiplying and dividing fractions', 'Multiply across; to divide, multiply by the reciprocal.',
     'Multiply numerators together and denominators together. To divide by a fraction, multiply by its reciprocal (turn it upside down).',
     f'3/4 ÷ 2/5 = 3/4 × 5/2 = {N(R(3, 4) / R(2, 5), frac=True)}',
     'turning the first fraction upside down instead of the second.')
card('🔟', 'Calculating with decimals', 'Line up the decimal points; count decimal places when multiplying.',
     'To add or subtract, line up the decimal points. To multiply, multiply as whole numbers, then give the answer as many decimal places as the two numbers have together.',
     f'0.6 × 0.07: 6 × 7 = 42, and 1 + 2 = 3 decimal places, so the answer is {N(R("0.6") * R("0.07"))}',
     f'writing 0.6 × 0.07 = 0.42 (two decimal places instead of three).')
card('🔁', 'Terminating and recurring decimals', 'Simplest form with only 2s and 5s in the denominator → it terminates.',
     'Divide the numerator by the denominator. If the simplest denominator has no prime factor other than 2 and 5, the decimal stops (terminates); otherwise a block of digits repeats forever (recurring).',
     f'3/8 = {N(R(3, 8))} (8 = 2³, so it terminates)\n2/11 = 0.181818… (the block 18 repeats)',
     'deciding before simplifying: 3/12 looks like it recurs, but 3/12 = 1/4 = 0.25.')
Q('L1', 'Work out 2/5 + 1/3. Give your answer as a fraction.', R(2, 5) + R(1, 3), 'frac', h=f'6/15 + 5/15 = {N(R(11, 15), frac=True)}')
Q('L1', 'Work out 5/6 − 1/4. Give your answer as a fraction.', R(5, 6) - R(1, 4), 'frac', h=f'10/12 − 3/12 = {N(R(7, 12), frac=True)}')
Q('L1', 'Work out 3/4 × 8/9. Give your answer in simplest form.', R(3, 4) * R(8, 9), 'frac', h=f'24/36 = {N(R(2, 3), frac=True)}')
Q('L1', 'Work out 2/3 ÷ 4/9. Give your answer as an improper fraction or a decimal.', R(2, 3) / R(4, 9), 'frac', h=f'2/3 × 9/4 = 18/12 = {N(R(3, 2), frac=True)}')
Q('L1', 'Work out 3.27 + 14.8.', R('3.27') + R('14.8'), h=f'Line up the points: 3.27 + 14.80 = {N(R("3.27") + R("14.8"))}')
Q('L1', 'Work out 0.3 × 0.9.', R('0.3') * R('0.9'), h=f'3 × 9 = 27 with two decimal places: {N(R("0.3") * R("0.9"))}')
Q('L1', 'Write 7/20 as a decimal.', R(7, 20), h=f'7/20 = 35/100 = {N(R(7, 20))}')
Q('L1', 'Write 0.45 as a fraction in simplest form.', R('0.45'), 'frac', h=f'0.45 = 45/100 = {N(R(45, 100), frac=True)}')
Q('L2', 'A recipe needs 3/4 of a cup of milk. How much milk is needed for 2/3 of the recipe? Give your answer as a fraction of a cup.', R(2, 3) * R(3, 4), 'frac',
  strat='Bar model', h=f'2/3 of 3/4 = 2/3 × 3/4 = 6/12 = {N(R(1, 2), frac=True)}')
Q('L2', 'Work out 1.2 ÷ 0.04.', R('1.2') / R('0.04'), strat='Spot the structure', h=f'Multiply both by 100: 120 ÷ 4 = {N(R(120, 4))}')
rc = R(63, 99)
Q('L2', 'Write 0.636363… (the digits 63 repeat forever) as a fraction in simplest form.', rc, 'frac', strat='Spot the structure',
  h=f'Two repeating digits: 0.6363… = 63/99 = {N(rc, frac=True)}')
fr = [R(3, 14), R(9, 24), R(5, 18)]; term = [f_ for f_ in fr if terminating(f_)]; assert len(term) == 1
Q('L2', 'Only one of these fractions is a terminating decimal: 3/14, 9/24, 5/18. Write that one as a decimal.', term[0], strat='Spot the structure',
  h=f'In simplest form: 3/14, 3/8, 5/18. Only 8 = 2³ has no factor except 2, so 9/24 = 3/8 = {N(term[0])}')
Q('L2', 'Work out 1/2 + 2/3 × 3/8. Give your answer as a fraction.', R(1, 2) + R(2, 3) * R(3, 8), 'frac', strat='Work step by step',
  h=f'Multiply first: 2/3 × 3/8 = 1/4. Then 1/2 + 1/4 = {N(R(3, 4), frac=True)}')
Q('L2', 'What fraction of an hour is 25 minutes? Give your answer in simplest form.', R(25, 60), 'frac', strat='Convert units first',
  h=f'An hour is 60 minutes: 25/60 = {N(R(25, 60), frac=True)}')
Q('L2', 'A ribbon 4.5 m long is cut into pieces 0.3 m long. How many pieces are there?', R('4.5') / R('0.3'), strat='Split into parts',
  h=f'4.5 ÷ 0.3 = 45 ÷ 3 = {N(R(45, 3))}')
sol = solve(Eq(R('0.25') * x, R('1.6')), x)[0]
Q('L2', '0.25 times a number is 1.6. Find the number.', sol, strat='Working backwards', h=f'Undo × 0.25 by dividing: 1.6 ÷ 0.25 = {N(sol)}')
left = 1 - R(2, 5) - R(1, 4); start = R(28) / left
Q('L3', 'A student spends 2/5 of their money on a game and 1/4 of it on lunch. They have $28 left. How much did they start with?', start, 'money',
  strat='Bar model', h=f'The part left is 1 − 2/5 − 1/4 = {N(left, frac=True)}. So {N(left, frac=True)} of the money is $28, and all of it is 28 ÷ {N(left, frac=True)} = ${money(start)}')
mid = (R(2, 3) + R(3, 4)) / 2
Q('L3', 'Find the fraction exactly halfway between 2/3 and 3/4.', mid, 'frac', strat='Number line',
  h=f'2/3 = 16/24 and 3/4 = 18/24; halfway is {N(mid, frac=True)}')
rc2 = R(2, 10) + R(3, 90)
Q('L3', 'Write 0.2333… (only the 3 repeats) as a fraction in simplest form.', rc2, 'frac', strat='Spot the structure',
  h=f'0.2333… = 0.2 + 0.0333… = 2/10 + 1/30 = 6/30 + 1/30 = {N(rc2, frac=True)}')
cap = R(45) / (R(3, 4) - R(3, 8))
Q('L3', 'A tank is 3/8 full. After 45 L of water is added, it is 3/4 full. How many litres does the full tank hold?', cap, unit_='L', strat='Write an equation',
  h=f'3/4 − 3/8 = 3/8 of the tank is 45 L, so the tank holds 45 ÷ 3/8 = {N(cap)} L')
dig = int(str(R(4, 7).p * 10 ** 30 // R(4, 7).q)[24])
Q('L3', 'What is the 25th digit after the decimal point in the decimal for 4/7?', R(dig), strat='Spot the structure',
  h=f'4/7 = 0.571428 571428 …: the block of 6 digits repeats. 25 = 4 × 6 + 1, so the 25th digit is the 1st of the block: {dig}')
tel = 1
for i in range(2, 11): tel *= 1 - R(1, i)
Q('L3', 'Work out (1 − 1/2) × (1 − 1/3) × (1 − 1/4) × … × (1 − 1/10). Give your answer as a fraction.', tel, 'frac', strat='Spot the structure',
  h=f'1/2 × 2/3 × 3/4 × … × 9/10: each numerator cancels the denominator before it, leaving {N(tel, frac=True)}')

# ============================================================================ Unit 3 Percentages
unit(3)
card('💯', 'Percentages, fractions and decimals', 'Per cent means out of 100.',
     'To change a percentage to a fraction, write it over 100 and simplify. To change it to a decimal, divide by 100.',
     f'35% = 35/100 = {N(R(35, 100), frac=True)} = {N(R(35, 100))}',
     'writing 5% as 0.5. It is 5/100 = 0.05.')
card('➗', 'One quantity as a percentage of another', 'Part ÷ whole × 100, in the same units.',
     'Divide the part by the whole and multiply by 100. Both amounts must be in the same units first.',
     f'18 out of 24: 18 ÷ 24 × 100 = {N(R(18, 24) * 100)}%\n45 minutes of 2 hours: 45 ÷ 120 × 100 = {N(R(45, 120) * 100)}%',
     'dividing the whole by the part, or mixing units (45 ÷ 2).')
card('🏷️', 'Percentage of an amount', 'Change the percentage to a decimal and multiply.',
     'To find a percentage of an amount, multiply the amount by the percentage written as a decimal (or a fraction).',
     f'15% of $240 = 0.15 × 240 = ${money(R("0.15") * 240)}',
     'dividing by the percentage instead of multiplying.')
card('📈', 'Percentage increase and decrease', 'Multiply by (1 + rate) or (1 − rate).',
     'To increase by r%, multiply by 1 + r/100. To decrease by r%, multiply by 1 − r/100. Percentage change = change ÷ original × 100.',
     f'Increase $80 by 15%: 80 × 1.15 = ${money(80 * R("1.15"))}\nFrom $50 to $65: 15 ÷ 50 × 100 = {N(R(15, 50) * 100)}% increase',
     'thinking a 20% decrease followed by a 20% increase gets you back where you started. 100 × 0.8 × 1.2 = 96, not 100.')
Q('L1', 'Write 0.6 as a percentage.', R('0.6') * 100, 'pct', h=f'0.6 × 100 = {N(60)}%')
Q('L1', 'Write 45% as a fraction in simplest form.', R(45, 100), 'frac', h=f'45/100 = {N(R(45, 100), frac=True)}')
Q('L1', 'Find 30% of 250.', R(30, 100) * 250, h=f'0.3 × 250 = {N(75)}')
Q('L1', 'Write 18 out of 40 as a percentage.', R(18, 40) * 100, 'pct', h=f'18 ÷ 40 × 100 = {N(45)}%')
Q('L1', 'Find 12.5% of $64.', R('0.125') * 64, 'money', h=f'0.125 × 64 = {money(8)}')
Q('L1', 'Increase $90 by 10%.', 90 * R('1.1'), 'money', h=f'10% of 90 is 9; 90 + 9 = {money(99)}')
Q('L1', 'Decrease 500 g by 20%.', 500 * R('0.8'), unit_='g', h=f'500 × 0.8 = {N(400)} g')
Q('L1', 'A test is out of 25 marks. A student scored 21. What percentage is that?', R(21, 25) * 100, 'pct', h=f'21 ÷ 25 × 100 = {N(84)}%')
Q('L2', 'What percentage of 2 hours is 45 minutes?', R(45, 120) * 100, 'pct', strat='Convert units first', h=f'2 hours = 120 minutes; 45 ÷ 120 × 100 = {N(R(45, 120) * 100)}%')
Q('L2', 'A $120 jacket is reduced by 35%. What is the sale price?', 120 * R('0.65'), 'money', strat='Use a rate or ratio', h=f'100% − 35% = 65%; 0.65 × 120 = ${money(78)}')
Q('L2', "A town's population grew from 8000 to 8600. What is the percentage increase?", R(600, 8000) * 100, 'pct', strat='Use a formula',
  h=f'Increase 600; 600 ÷ 8000 × 100 = {N(R(600, 8000) * 100)}%')
orig = R(340) / R('0.85')
Q('L2', 'After a 15% discount a bike costs $340. What was the original price?', orig, 'money', strat='Working backwards', h=f'$340 is 85% of the price: 340 ÷ 0.85 = ${money(orig)}')
Q('L2', 'In a class of 28 students, 75% walk to school. How many students do not walk?', 28 * R('0.25'), strat='Use the complement', h=f'25% do not walk: 0.25 × 28 = {N(7)}')
Q('L2', 'A 2.5 kg bag of rice has 40% extra added for a special offer. How many grams of rice are in the special bag?', 2500 * R('1.4'), unit_='g',
  strat='Convert units first', h=f'2.5 kg = 2500 g; 2500 × 1.4 = {N(3500)} g')
Q('L2', 'A price rises from $64 to $80. What is the percentage increase?', R(16, 64) * 100, 'pct', strat='Use a formula', h=f'Increase $16; 16 ÷ 64 × 100 = {N(25)}%')
best = max(R(17, 20), R(41, 50)) * 100
Q('L2', 'Which is the better result: 17 out of 20 or 41 out of 50? Give the better result as a percentage.', best, 'pct', strat='Use a rate or ratio',
  h=f'17/20 = {N(R(17, 20) * 100)}% and 41/50 = {N(R(41, 50) * 100)}%; the better is {N(best)}%')
o3 = R(96) / (R('1.2') * R('0.8'))
Q('L3', 'A price is increased by 20%, and then the new price is decreased by 20%. The final price is $96. What was the original price?', o3, 'money',
  strat='Working backwards', h=f'Original × 1.2 × 0.8 = 96, so original × 0.96 = 96, original = ${money(o3)}')
pf3 = (R('1.6') * R('0.75') - 1) * 100
Q('L3', 'A shop sets its selling price 60% above the cost price. In a sale, the selling price is cut by 25%. What is the sale profit as a percentage of the cost price?', pf3, 'pct',
  strat='Spot the structure', h=f'Cost × 1.6 × 0.75 = cost × 1.2, so the profit is {N(pf3)}% of the cost')
tot = R(54) / (R('0.45') * R('0.4'))
Q('L3', 'In a school, 45% of the students are in Year 7. Of the Year 7 students, 40% play in a band. There are 54 Year 7 band players. How many students are in the school?', tot,
  strat='Working backwards', h=f'0.45 × 0.4 = 0.18 of the school is 54 students, so the school has 54 ÷ 0.18 = {N(tot)}')
Nm = solve(Eq(R('0.3') * x + 12, R('0.5') * (x + 12)), x)[0]
Q('L3', 'In a jar of red and blue marbles, 30% are red. After 12 more red marbles are added, 50% are red. How many marbles were in the jar at first?', Nm,
  strat='Write an equation', h=f'0.3n + 12 = 0.5(n + 12); 0.3n + 12 = 0.5n + 6; 0.2n = 6; n = {N(Nm)}')
Q('L3', 'A phone plan costs $45 a month. The price goes up by 10% each year. What is the monthly cost after 2 years?', 45 * R('1.1') ** 2, 'money',
  strat='Work step by step', h=f'After 1 year: 45 × 1.1 = ${money(45 * R("1.1"))}; after 2 years: {money(45 * R("1.1"))} × 1.1 = ${money(45 * R("1.1") ** 2)}')
ai = (R('1.1') * R('1.2') - 1) * 100
Q('L3', "A rectangle's length is increased by 10% and its width by 20%. By what percentage does its area increase?", ai, 'pct',
  strat='Draw a diagram', h=f'New area = 1.1 × 1.2 = 1.32 times the old area: an increase of {N(ai)}%')

# ============================================================================ Unit 4 Algebraic expressions
unit(4)
card('✏️', 'Writing expressions', 'A pronumeral stands for a number.',
     'Turn words into symbols one step at a time. "More than" adds, "less than" subtracts (in reverse order), "times" or "product" multiplies.',
     '"5 more than three times n"\n= 3n + 5\n"4 less than y" = y − 4',
     'writing "5 more than three times n" as 3(n + 5).')
card('🧩', 'Simplifying expressions', 'Only like terms can be added or subtracted.',
     'Like terms have exactly the same pronumerals with the same powers. Add or subtract their coefficients. When multiplying, multiply the numbers and write the pronumerals together.',
     f'4a + 3b − a + 5b = {pretty(4 * a + 3 * b - a + 5 * b)}\n3a × 4b = {pretty(3 * a * 4 * b)}',
     '4a + 3b = 7ab. Unlike terms cannot be combined.')
card('📦', 'Expanding brackets', 'Multiply every term inside the bracket.',
     'The distributive law: a(b + c) = ab + ac. Multiply the term outside by each term inside, keeping the signs.',
     f'3(2x − 5) = {pretty(3 * (2 * x - 5))}\n−2(x − 4) = {pretty(-2 * (x - 4))}',
     f'multiplying only the first term: 3(2x − 5) is not 6x − 5.')
card('🔓', 'Factorising', 'Take out the highest common factor.',
     'Factorising is expanding in reverse: find the highest common factor (HCF) of all the terms, write it outside a bracket, and divide each term by it.',
     f'12x + 18 = {pretty_factor(12 * x + 18)[0]}\n8ab + 12a = {pretty_factor(8 * a * b + 12 * a)[0]}',
     '3(4x + 6) is not fully factorised: 4x + 6 still has a common factor 2.')
Q('L1', 'Write an expression for 7 more than n.', n + 7, 'expr', h=f'Add 7 to n: {pretty(n + 7)}')
Q('L1', 'Write an expression for the product of 4 and x, minus 3.', 4 * x - 3, 'expr', h=f'4 × x = 4x; then subtract 3: {pretty(4 * x - 3)}')
Q('L1', 'Simplify 5a + 3a − 2a.', 5 * a + 3 * a - 2 * a, 'expr', h=f'5 + 3 − 2 = 6, so {pretty(6 * a)}')
Q('L1', 'Simplify 3x × 5y.', 3 * x * 5 * y, 'expr', h=f'3 × 5 = 15 and x × y = xy: {pretty(15 * x * y)}')
Q('L1', 'Simplify 20ab ÷ 4b.', 20 * a * b / (4 * b), 'expr', h=f'20 ÷ 4 = 5 and ab ÷ b = a: {pretty(5 * a)}')
Q('L1', 'Expand 4(x + 6).', 4 * (x + 6), 'expr', h=f'4 × x + 4 × 6 = {pretty(4 * (x + 6))}')
Q('L1', 'Find the value of 3p + 7 when p = 5.', R(3 * 5 + 7), h=f'3 × 5 + 7 = 15 + 7 = {N(22)}')
Q('L1', 'Factorise 6x + 15.', 6 * x + 15, 'factor', h=f'The HCF of 6x and 15 is 3: {pretty_factor(6 * x + 15)[0]}')
Q('L2', 'Simplify 7x + 4y − 2x − 9y.', 7 * x + 4 * y - 2 * x - 9 * y, 'expr', strat='Work step by step', h=f'7x − 2x = 5x and 4y − 9y = −5y: {pretty(5 * x - 5 * y)}')
Q('L2', 'Expand and simplify 3(2a + 5) + 4a.', 3 * (2 * a + 5) + 4 * a, 'expr', strat='Work step by step', h=f'6a + 15 + 4a = {pretty(10 * a + 15)}')
Q('L2', 'Expand −2(3x − 4).', -2 * (3 * x - 4), 'expr', strat='Spot the structure', h=f'−2 × 3x = −6x and −2 × (−4) = +8: {pretty(-6 * x + 8)}')
Q('L2', 'Factorise 8ab + 12a.', 8 * a * b + 12 * a, 'factor', strat='Spot the structure', h=f'The HCF of 8ab and 12a is 4a: {pretty_factor(8 * a * b + 12 * a)[0]}')
Q('L2', 'A pen costs p dollars and a book costs $6 more than a pen. Write an expression, in dollars, for the cost of 3 books.', 3 * (p + 6), 'exprw', strat='Bar model',
  h=f'One book costs p + 6, so 3 books cost 3(p + 6) = {pretty(3 * (p + 6))}')
Q('L2', 'A rectangle has length (2x + 3) cm and width x cm. Write a simplified expression for its perimeter, in centimetres.', 2 * (2 * x + 3) + 2 * x, 'exprw',
  strat='Use a formula', fig=f_rect('(2x + 3) cm', None, 'x cm', None), h=f'2(2x + 3) + 2x = 4x + 6 + 2x = {pretty(6 * x + 6)}')
Q('L2', 'Find the value of 2a² − 3b when a = 4 and b = −2.', R(2 * 4 ** 2 - 3 * (-2)), strat='Work step by step', h=f'2 × 16 − 3 × (−2) = 32 + 6 = {N(38)}')
Q('L2', 'Simplify (5x × 4xy) ÷ 10y.', 5 * x * 4 * x * y / (10 * y), 'expr', strat='Spot the structure', h=f'5x × 4xy = 20x²y; 20x²y ÷ 10y = {pretty(2 * x ** 2)}')
Q('L3', 'Expand and simplify 5(2x − 3) − 3(x − 4).', 5 * (2 * x - 3) - 3 * (x - 4), 'expr', strat='Work step by step',
  h=f'10x − 15 − 3x + 12 = {pretty(7 * x - 3)}')
Q('L3', 'Factorise fully 12a²b + 18ab².', 12 * a ** 2 * b + 18 * a * b ** 2, 'factor', strat='Spot the structure',
  h=f'The HCF is 6ab: {pretty_factor(12 * a ** 2 * b + 18 * a * b ** 2)[0]}')
Q('L3', 'A rectangular garden is x metres long. Its width is 3 metres less than its length. Write a simplified expression for its perimeter, in metres.', 2 * x + 2 * (x - 3), 'exprw',
  strat='Draw a diagram', h=f'Width = x − 3; perimeter = 2x + 2(x − 3) = {pretty(4 * x - 6)}')
Q('L3', 'n is a whole number. Write a simplified expression for the sum of n and the next two whole numbers.', n + (n + 1) + (n + 2), 'exprw', strat='Spot the structure',
  h=f'n + (n + 1) + (n + 2) = {pretty(3 * n + 3)}')
Q('L3', 'Adult tickets cost $x and child tickets cost $y. A family buys 2 adult and 3 child tickets and pays with a $100 note. Write an expression for their change, in dollars.', 100 - 2 * x - 3 * y, 'expr', const_first=True,
  strat='Work step by step', h=f'They spend 2x + 3y, so the change is {pretty(100 - 2 * x - 3 * y, True)}')
kk = solve(Eq(expand(4 * (2 * x + k) - 3 * x), 5 * x + 28), k)[0]
Q('L3', '4(2x + k) − 3x expands and simplifies to 5x + 28. Find k.', kk, var='k', strat='Working backwards',
  h=f'4(2x + k) − 3x = 5x + 4k, so 4k = 28 and k = {N(kk)}')

# ============================================================================ Unit 5 Equations
unit(5)
card('⚖️', 'One-step equations', 'Do the opposite operation to both sides.',
     'An equation is balanced. Undo what is done to x with the inverse operation, on both sides.',
     f'x − 7 = 12\nx = 12 + 7 = {N(19)}',
     'doing the same operation instead of the opposite: x − 7 = 12 does not give x = 5.')
card('🪜', 'Two-step equations', 'Undo + or − first, then × or ÷.',
     'Undo the operations in reverse order: first the adding or subtracting, then the multiplying or dividing.',
     f'3x + 5 = 26\n3x = 21\nx = {N(7)}',
     'dividing first and forgetting to divide every term: 3x + 5 = 26 does not give x + 5 = 26/3.')
card('±', 'Equations like ax² = c', 'Get x² alone, then take the square root: two answers.',
     'Divide by a to get x² on its own. A positive number has two square roots, so x = ± the square root.',
     f'2x² = 50\nx² = 25\nx = ±{N(5)}',
     'giving only the positive answer. (−5)² = 25 too.')
card('🗣️', 'Writing equations from words', 'Let a pronumeral be the unknown, then write the sentence in symbols.',
     'Choose a pronumeral for the unknown number, write the equation, solve it, and check the answer in the words.',
     f'"I think of a number, double it and add 9. The result is 31."\n2n + 9 = 31\nn = {N(11)}',
     'not checking: 2 × 11 + 9 = 31 ✓.')
Q('L1', 'Solve x + 9 = 23.', solve(Eq(x + 9, 23), x)[0], var='x', h='Subtract 9: x = 23 − 9 = 14')
Q('L1', 'Solve n − 6 = −2.', solve(Eq(n - 6, -2), n)[0], var='n', h='Add 6: n = −2 + 6 = 4')
Q('L1', 'Solve 7x = 63.', solve(Eq(7 * x, 63), x)[0], var='x', h='Divide by 7: x = 63 ÷ 7 = 9')
Q('L1', 'Solve x/5 = 8.', solve(Eq(x / 5, 8), x)[0], var='x', h='Multiply by 5: x = 8 × 5 = 40')
Q('L1', 'Solve 3x + 4 = 19.', solve(Eq(3 * x + 4, 19), x)[0], var='x', h='3x = 15, so x = 5')
Q('L1', 'Solve 2a − 7 = 11.', solve(Eq(2 * a - 7, 11), a)[0], var='a', h='2a = 18, so a = 9')
Q('L1', 'Solve x² = 49.', max(solve(Eq(x ** 2, 49), x)), 'pm', var='x', h='7² = 49 and (−7)² = 49, so x = ±7')
Q('L1', 'Solve 20 − x = 6.', solve(Eq(20 - x, 6), x)[0], var='x', h='20 − x = 6, so x = 20 − 6 = 14')
Q('L2', 'Solve (x + 4)/3 = 5.', solve(Eq((x + 4) / 3, 5), x)[0], var='x', strat='Working backwards', h='Multiply by 3: x + 4 = 15, so x = 11')
Q('L2', 'Solve 3x² = 75.', max(solve(Eq(3 * x ** 2, 75), x)), 'pm', var='x', strat='Work step by step', h='x² = 25, so x = ±5')
Q('L2', 'Solve −4x + 10 = 30.', solve(Eq(-4 * x + 10, 30), x)[0], var='x', strat='Work step by step', h='−4x = 20, so x = 20 ÷ (−4) = −5')
Q('L2', 'I think of a number, multiply it by 6 and subtract 11. The result is 31. What is my number?', solve(Eq(6 * n - 11, 31), n)[0], strat='Working backwards',
  h='6n − 11 = 31; 6n = 42; n = 7')
Q('L2', 'A taxi charges $5 plus $2 per kilometre. A ride costs $29. How many kilometres long was the ride?', solve(Eq(5 + 2 * k, 29), k)[0], unit_='km',
  strat='Write an equation', h='5 + 2k = 29; 2k = 24; k = 12 km')
Q('L2', 'The perimeter of a square is 52 cm. Find its side length, in centimetres.', solve(Eq(4 * x, 52), x)[0], unit_='cm', strat='Use a formula', h='4s = 52, so s = 13 cm')
Q('L2', 'Solve x/4 + 7 = 2.', solve(Eq(x / 4 + 7, 2), x)[0], var='x', strat='Working backwards', h='x/4 = −5, so x = −20')
Q('L2', 'A square has an area of 144 cm². Find its side length, in centimetres.', max(solve(Eq(x ** 2, 144), x)), unit_='cm', strat='Write an equation',
  h='s² = 144; a length is positive, so s = 12 cm')
v1 = solve(Eq(x + (x + 9), 47), x)[0]
Q('L3', 'Two numbers add to 47. One is 9 more than the other. Find the smaller number.', v1, strat='Write an equation', h=f'n + (n + 9) = 47; 2n = 38; n = {N(v1)}')
Q('L3', 'Solve 5x² − 7 = 173.', max(solve(Eq(5 * x ** 2 - 7, 173), x)), 'pm', var='x', strat='Working backwards', h='5x² = 180; x² = 36; x = ±6')
tx = solve(Eq(20 + R('0.15') * x, R('26.75')), x)[0]
Q('L3', 'A phone plan costs $20 a month plus 15 cents per text. One month the bill was $26.75. How many texts were sent?', tx, strat='Convert units first',
  h=f'15 cents = $0.15; 20 + 0.15t = 26.75; 0.15t = 6.75; t = {N(tx)}')
xa = solve(Eq(x + 2 * x + 3 * x, 180), x)[0]
Q('L3', 'Three angles lie on a straight line. They are x°, 2x° and 3x°. Find x.', xa, var='x', strat='Write an equation', h=f'x + 2x + 3x = 180; 6x = 180; x = {N(xa)}')
wd = max(solve(Eq(3 * w * w, 75), w))
Q('L3', 'A rectangle is 3 times as long as it is wide. Its area is 75 cm². Find its width, in centimetres.', wd, unit_='cm', strat='Draw a diagram',
  h=f'Width w, length 3w: 3w × w = 75; w² = 25; w = {N(wd)} cm')
sv = solve(Eq(90 + 8 * x, 250), x)[0]
Q('L3', 'A student starts with $90 and saves the same amount every week. After 8 weeks they have $250. How much do they save each week?', sv, 'money',
  strat='Write an equation', h=f'90 + 8s = 250; 8s = 160; s = ${money(sv)}')

# ============================================================================ Unit 6 Primes, roots and indices
unit(6)
card('🌳', 'Prime factors in index form', 'Break a number into primes; write repeats as powers.',
     'A prime has exactly two factors, 1 and itself. Divide by primes (a factor tree) until every branch ends in a prime, then write repeated factors with an index.',
     f'360 = 2 × 2 × 2 × 3 × 3 × 5\n= {"×".join(f"{b_}{sup(z) if z > 1 else chr(0)}" for b_, z in sorted(factorint(360).items())).replace(chr(0), "")}',
     'counting 1 as a prime, or stopping at a factor that is not prime (such as 9).')
card('√', 'Square roots and cube roots', '√ undoes squaring; ∛ undoes cubing.',
     'The square root of a number is the positive number that squares to it. The cube root is the number that cubes to it.',
     f'√144 = {N(sqrt(144))} because 12² = 144\n∛125 = {N(root(125, 3))} because 5³ = 125',
     'halving instead: √16 is 4, not 8.')
card('📐', 'Index laws', 'Same base: multiply → add indices; divide → subtract; power of a power → multiply.',
     'aᵐ × aⁿ = aᵐ⁺ⁿ, aᵐ ÷ aⁿ = aᵐ⁻ⁿ, (aᵐ)ⁿ = aᵐⁿ. The bases must be the same.',
     f'x⁵ × x³ = {pretty(x ** 8)}\n(2³)² = 2⁶ = {N(2 ** 6)}',
     'multiplying the indices when multiplying: x⁵ × x³ is not x¹⁵.')
card('0️⃣', 'The zero index', 'Any number (not 0) to the power 0 is 1.',
     'a⁰ = 1 for any a ≠ 0, because aⁿ ÷ aⁿ = 1. Only the base right next to the 0 is affected.',
     f'7⁰ = 1\n5x⁰ = 5 × 1 = {N(5)}, but (5x)⁰ = 1',
     'writing 7⁰ = 0 or 7⁰ = 7.')
Q('L1', 'Write 72 as a product of prime factors in index form.', 72, 'pf', h='72 = 8 × 9 = 2 × 2 × 2 × 3 × 3 = 2³ × 3²')
Q('L1', 'Find √196.', sqrt(196), h='14 × 14 = 196, so √196 = 14')
Q('L1', 'Find ∛64.', root(64, 3), h='4 × 4 × 4 = 64, so ∛64 = 4')
Q('L1', 'Write 3 × 3 × 3 × 3 × 3 in index form.', (3, 5), 'power', h='Five 3s multiplied: 3⁵')
Q('L1', 'Simplify a⁴ × a⁶.', a ** 4 * a ** 6, 'expr', h='Add the indices: 4 + 6 = 10, so a¹⁰')
Q('L1', 'Simplify x⁹ ÷ x⁴.', x ** 9 / x ** 4, 'expr', h='Subtract the indices: 9 − 4 = 5, so x⁵')
Q('L1', 'Evaluate 9⁰.', Integer(9) ** 0, h='Any non-zero number to the power 0 is 1')
Q('L1', 'Evaluate 2⁵.', Integer(2) ** 5, h='2 × 2 × 2 × 2 × 2 = 32')
Q('L2', 'Write 600 as a product of prime factors in index form.', 600, 'pf', strat='Draw a diagram', h='600 = 6 × 100 = 2 × 3 × 2² × 5² = 2³ × 3 × 5²')
Q('L2', 'Simplify (y³)⁴.', (y ** 3) ** 4, 'expr', strat='Use a formula', h='Multiply the indices: 3 × 4 = 12, so y¹²')
Q('L2', 'Simplify 3x² × 4x⁵.', 3 * x ** 2 * 4 * x ** 5, 'expr', strat='Work step by step', h='3 × 4 = 12 and x² × x⁵ = x⁷: 12x⁷')
lo = max(i for i in range(20) if i * i < 70)
Q('L2', 'Between which two consecutive whole numbers does √70 lie? Give the smaller number.', R(lo), strat='Number line', h=f'{lo}² = {lo * lo} and {lo + 1}² = {(lo + 1) ** 2}, so √70 is between {lo} and {lo + 1}')
Q('L2', 'Evaluate √(9 × 16) − ∛27.', sqrt(9 * 16) - root(27, 3), strat='Work step by step', h='√144 = 12 and ∛27 = 3; 12 − 3 = 9')
Q('L2', 'Simplify 20a⁸ ÷ 5a³.', 20 * a ** 8 / (5 * a ** 3), 'expr', strat='Spot the structure', h='20 ÷ 5 = 4 and a⁸ ÷ a³ = a⁵: 4a⁵')
Q('L2', 'Evaluate 5x⁰ + (5x)⁰ when x = 3.', 5 * Integer(3) ** 0 + (5 * Integer(3)) ** 0, strat='Spot the structure', h='5x⁰ = 5 × 1 = 5 and (5x)⁰ = 1; 5 + 1 = 6')
sq = next(i for i in range(1, 100) if sqrt(45 * i).is_Integer)
Q('L2', 'What is the smallest whole number that 45 can be multiplied by to give a square number?', R(sq), strat='Guess and check',
  h=f'45 = 3² × 5. Every prime needs an even index, so multiply by {sq}: 45 × {sq} = {45 * sq} = {int(sqrt(45 * sq))}²')
from math import gcd as _g
Q('L3', 'Use prime factors to find the highest common factor (HCF) of 84 and 120.', R(_g(84, 120)), strat='List systematically',
  h=f'84 = 2² × 3 × 7 and 120 = 2³ × 3 × 5. The common primes: 2² × 3 = {_g(84, 120)}')
Q('L3', 'Write 2⁵ × 4³ as a single power of 2.', (2, 5 + 2 * 3), 'power', strat='Spot the structure', h='4 = 2², so 4³ = 2⁶; 2⁵ × 2⁶ = 2¹¹')
sd = sqrt(R('2.25'))
Q('L3', 'A square has an area of 2.25 m². Find its perimeter, in metres.', 4 * sd, unit_='m', strat='Work step by step', h=f'Side = √2.25 = {N(sd)} m; perimeter = 4 × {N(sd)} = {N(4 * sd)} m')
cs = root(343, 3)
Q('L3', 'A cube has a volume of 343 cm³. Find the area of one face, in square centimetres.', cs ** 2, unit_='cm²', strat='Work step by step',
  h=f'Side = ∛343 = {N(cs)} cm; one face = {N(cs)} × {N(cs)} = {N(cs ** 2)} cm²')
nn = solve(Eq(n + 4, 10 - 2), n)[0]
Q('L3', 'Find n if 3ⁿ × 3⁴ = 3¹⁰ ÷ 3².', nn, var='n', strat='Write an equation', h=f'n + 4 = 10 − 2 = 8, so n = {N(nn)}')
both = [i for i in range(2, 101) if round(i ** 0.5) ** 2 == i and round(i ** (1 / 3)) ** 3 == i]; assert len(both) == 1
Q('L3', 'Which whole number between 2 and 100 is both a square number and a cube number?', R(both[0]), strat='List systematically',
  h=f'Cubes up to 100: 8, 27, 64. Only {both[0]} = 8² is also a square.')

# ============================================================================ Unit 7 Perimeter
unit(7)
card('📏', 'Perimeter', 'The total distance around the outside.',
     'Add the lengths of all the sides. Make sure every length is in the same unit, and write the unit in the answer.',
     f'A rectangle 9 cm by 4 cm:\nP = 9 + 4 + 9 + 4 = {N(2 * (9 + 4))} cm',
     'adding only the two sides you can see labelled. A rectangle has four sides.')
card('⬛', 'Perimeter of quadrilaterals', 'Rectangle 2(l + w); square and rhombus 4s; parallelogram 2(a + b).',
     'Opposite sides of a rectangle and a parallelogram are equal; all four sides of a square and a rhombus are equal; a kite has two pairs of equal sides next to each other.',
     f'A rhombus with sides 6.5 cm: P = 4 × 6.5 = {N(4 * R("6.5"))} cm',
     'using 2s instead of 4s for a square or rhombus.')
card('🧱', 'Composite shapes', 'Work out the missing sides first, then go round once.',
     'For a shape made of rectangles, find each missing side from the lengths that are given, then add every outside edge once. Inside joins are not part of the perimeter.',
     f'A 10 cm by 8 cm rectangle with a 4 cm by 3 cm corner cut out has sides 10, 5, 4, 3, 6 and 8:\nP = 10 + 5 + 4 + 3 + 6 + 8 = {N(10 + 5 + 4 + 3 + 6 + 8)} cm',
     'adding the length of the cut (an inside line) or missing the short sides.')
card('🔄', 'Converting length units', '10 mm = 1 cm, 100 cm = 1 m, 1000 m = 1 km.',
     'To change to a smaller unit, multiply; to change to a larger unit, divide. Convert before adding lengths.',
     f'2.4 m + 35 cm = 240 cm + 35 cm = {N(240 + 35)} cm',
     'adding numbers in different units: 2.4 + 35 is not 37.4 of anything.')
Q('L1', 'A rectangle is 15 cm long and 4 cm wide. Find its perimeter, in centimetres.', R(2 * (15 + 4)), unit_='cm', fig=f_rect('15 cm', 15, '4 cm', 4), h='15 + 4 + 15 + 4 = 38 cm')
Q('L1', 'A square has sides of 9 mm. Find its perimeter, in millimetres.', R(4 * 9), unit_='mm', fig=f_square('9 mm', 9), h='4 × 9 = 36 mm')
Q('L1', 'A triangle has sides of 7 cm, 9 cm and 12 cm. Find its perimeter, in centimetres.', R(7 + 9 + 12), unit_='cm', fig=f_tri3(('7 cm', 7), ('9 cm', 9), ('12 cm', 12)), h='7 + 9 + 12 = 28 cm')
Q('L1', 'A parallelogram has sides of 11 cm and 6 cm. Find its perimeter, in centimetres.', R(2 * (11 + 6)), unit_='cm', fig=f_para('11 cm', 11, '6 cm', 6), h='2 × (11 + 6) = 34 cm')
Q('L1', 'A rhombus has sides of 7.5 cm. Find its perimeter, in centimetres.', 4 * R('7.5'), unit_='cm', fig=f_rhombus_side('7.5 cm', 7.5), h='4 × 7.5 = 30 cm')
Q('L1', 'A regular hexagon has sides of 5.5 cm. Find its perimeter, in centimetres.', 6 * R('5.5'), unit_='cm', h='6 equal sides: 6 × 5.5 = 33 cm')
Q('L1', 'Convert 3.2 m to centimetres.', R('3.2') * 100, unit_='cm', h='1 m = 100 cm: 3.2 × 100 = 320 cm')
Q('L1', 'A kite has sides of 5 cm, 5 cm, 12 cm and 12 cm. Find its perimeter, in centimetres.', R(5 + 5 + 12 + 12), unit_='cm', h='5 + 5 + 12 + 12 = 34 cm')
Q('L2', 'A rectangle has a perimeter of 50 cm and a length of 16 cm. Find its width, in centimetres.', R(50 - 2 * 16, 2), unit_='cm', strat='Working backwards',
  h='Two lengths use 32 cm; 50 − 32 = 18 cm for two widths, so the width is 9 cm')
Q('L2', 'A square field has a perimeter of 2.4 km. Find its side length, in metres.', R('2.4') * 1000 / 4, unit_='m', strat='Convert units first', h='2.4 km = 2400 m; 2400 ÷ 4 = 600 m')
Q('L2', 'Find the perimeter, in centimetres, of a rectangle 1.2 m long and 45 cm wide.', 2 * (R('1.2') * 100 + 45), unit_='cm', strat='Convert units first', h='1.2 m = 120 cm; 2 × (120 + 45) = 330 cm')
Q('L2', 'An L-shaped room is a 8 m by 6 m rectangle with a 3 m by 2 m rectangle removed from one corner. Find the perimeter of the room, in metres.', R(2 * (8 + 6)), unit_='m', strat='Spot the structure',
  h='Moving the two inner sides out to the corner gives the full 8 m by 6 m rectangle: 2 × (8 + 6) = 28 m')
wq = solve(Eq(2 * (2 * w + w), 42), w)[0]
Q('L2', 'A rectangle is twice as long as it is wide. Its perimeter is 42 cm. Find its length, in centimetres.', 2 * wq, unit_='cm', strat='Bar model',
  h=f'The perimeter is 6 widths: 42 ÷ 6 = {N(wq)}, so the length is 2 × {N(wq)} = {N(2 * wq)} cm')
Q('L2', 'Fencing costs $12 per metre. How much does it cost to fence a rectangular paddock 25 m by 18 m?', 12 * 2 * (25 + 18), 'money', strat='Work step by step',
  h='Perimeter = 2 × (25 + 18) = 86 m; 86 × 12 = $1032')
Q('L2', 'A rhombus has a perimeter of 46 cm. Find its side length, in centimetres.', R(46, 4), unit_='cm', strat='Working backwards', h='4 equal sides: 46 ÷ 4 = 11.5 cm')
Q('L2', 'Two squares with sides of 5 cm are placed side by side to make a rectangle. Find the perimeter of the rectangle, in centimetres.', R(2 * (10 + 5)), unit_='cm', strat='Draw a diagram',
  h='The rectangle is 10 cm by 5 cm: 2 × (10 + 5) = 30 cm')
Q('L3', 'A square and an equilateral triangle have the same perimeter. The sides of the triangle are 12 cm. Find the side length of the square, in centimetres.', R(3 * 12, 4), unit_='cm', strat='Work step by step',
  h='The triangle\'s perimeter is 3 × 12 = 36 cm; the square\'s side is 36 ÷ 4 = 9 cm')
nt = solve(Eq(2 * (20 * n + 20), 440), n)[0]
Q('L3', 'Square tiles with sides of 20 cm are laid in a single row to make a strip. The perimeter of the strip is 4.4 m. How many tiles are in the strip?', nt, strat='Convert units first',
  h=f'4.4 m = 440 cm. A strip of n tiles is 20n cm by 20 cm: 2(20n + 20) = 440, so 20n = 200 and n = {N(nt)}')
Q('L3', 'A garden bed is a 6 m by 4 m rectangle. A path 1 m wide goes all the way around the outside of it. Find the perimeter of the outer edge of the path, in metres.', R(2 * (8 + 6)), unit_='m', strat='Draw a diagram',
  h='The outer edge is (6 + 2) m by (4 + 2) m = 8 m by 6 m: 2 × (8 + 6) = 28 m')
Q('L3', 'A 12 cm by 8 cm rectangle has a 3 cm by 3 cm square notch cut into the middle of one of its long sides. Find the perimeter of the new shape, in centimetres.', R(2 * (12 + 8) + 2 * 3), unit_='cm', strat='Spot the structure',
  h='The rectangle has perimeter 40 cm. The notch removes 3 cm of edge but adds 3 + 3 + 3 cm: 40 − 3 + 9 = 46 cm')
cnt = len([(i, 12 - i) for i in range(1, 7)])
Q('L3', 'A rectangle has whole-number side lengths, in centimetres, and a perimeter of 24 cm. How many different rectangles are possible? (A 5 by 7 rectangle is the same as a 7 by 5 one. A square counts as a rectangle.)', R(cnt), strat='List systematically',
  h='Length + width = 12: 1 by 11, 2 by 10, 3 by 9, 4 by 8, 5 by 7, 6 by 6. That is 6 rectangles.')
wr = solve(Eq(2 * (w + w + 14), 100), w)[0]
Q('L3', 'A piece of wire 1 m long is bent into a rectangle whose length is 14 cm more than its width. Find the width, in centimetres.', wr, unit_='cm', strat='Write an equation',
  h=f'1 m = 100 cm; 2(w + w + 14) = 100; 4w + 28 = 100; w = {N(wr)} cm')

# ============================================================================ Unit 8 Area
unit(8)
card('🔺', 'Rectangles and triangles', 'Rectangle A = lw; triangle A = ½bh.',
     'Area is the space inside a shape, in square units. A triangle is half of a rectangle with the same base and perpendicular height.',
     f'A triangle with base 12 cm and height 5 cm:\nA = ½ × 12 × 5 = {N(R(1, 2) * 12 * 5)} cm²',
     'using a slanted side instead of the perpendicular height.')
card('▱', 'Parallelograms and trapeziums', 'Parallelogram A = bh; trapezium A = ½(a + b)h.',
     'For a parallelogram, multiply the base by the perpendicular height. For a trapezium, average the two parallel sides and multiply by the height.',
     f'A trapezium with parallel sides 9 m and 5 m and height 4 m:\nA = ½ × (9 + 5) × 4 = {N(R(1, 2) * (9 + 5) * 4)} m²',
     'multiplying the two parallel sides together.')
card('🪁', 'Rhombuses and kites', 'A = ½ × diagonal × diagonal.',
     'The diagonals of a rhombus or a kite cross at right angles. The area is half the product of the two diagonals.',
     f'A rhombus with diagonals 10 cm and 7 cm:\nA = ½ × 10 × 7 = {N(R(1, 2) * 10 * 7)} cm²',
     'forgetting the half (that gives the area of the rectangle around the shape).')
card('🔁', 'Converting area units', '1 cm² = 100 mm², 1 m² = 10 000 cm², 1 ha = 10 000 m².',
     'An area unit is a length unit squared, so the conversion number is squared too: 1 m = 100 cm, so 1 m² = 100 × 100 cm².',
     f'3.5 m² = 3.5 × 10 000 = {N(R("3.5") * 10000)} cm²',
     'multiplying by 100 to change m² to cm².')
Q('L1', 'A triangle has a base of 14 cm and a perpendicular height of 9 cm. Find its area, in square centimetres.', R(1, 2) * 14 * 9, unit_='cm²', fig=f_tri_h('14 cm', 14, '9 cm', 9), h='½ × 14 × 9 = 63 cm²')
Q('L1', 'A parallelogram has a base of 12 cm and a perpendicular height of 7 cm. Find its area, in square centimetres.', R(12 * 7), unit_='cm²', fig=f_para_h('12 cm', 12, '7 cm', 7), h='12 × 7 = 84 cm²')
Q('L1', 'A trapezium has parallel sides of 10 m and 6 m and a perpendicular height of 5 m. Find its area, in square metres.', R(1, 2) * (10 + 6) * 5, unit_='m²', fig=f_trap('10 m', 10, '6 m', 6, '5 m', 5), h='½ × (10 + 6) × 5 = 40 m²')
Q('L1', 'A rhombus has diagonals of 16 cm and 10 cm. Find its area, in square centimetres.', R(1, 2) * 16 * 10, unit_='cm²', fig=f_rhombus('16 cm', 16, '10 cm', 10), h='½ × 16 × 10 = 80 cm²')
Q('L1', 'A kite has diagonals of 9 cm and 12 cm. Find its area, in square centimetres.', R(1, 2) * 9 * 12, unit_='cm²', h='½ × 9 × 12 = 54 cm²')
Q('L1', 'A rectangle is 13 m long and 7 m wide. Find its area, in square metres.', R(13 * 7), unit_='m²', fig=f_rect('13 m', 13, '7 m', 7), h='13 × 7 = 91 m²')
Q('L1', 'Convert 4 m² to square centimetres.', R(4 * 10000), unit_='cm²', h='1 m² = 10 000 cm²: 4 × 10 000 = 40 000 cm²')
Q('L1', 'Convert 25 000 m² to hectares.', R(25000, 10000), unit_='ha', h='1 ha = 10 000 m²: 25 000 ÷ 10 000 = 2.5 ha')
Q('L2', 'A triangle has an area of 36 cm² and a base of 8 cm. Find its perpendicular height, in centimetres.', solve(Eq(R(1, 2) * 8 * x, 36), x)[0], unit_='cm', strat='Working backwards',
  h='½ × 8 × h = 36, so 4h = 36 and h = 9 cm')
Q('L2', 'A trapezium has parallel sides of 7 m and 13 m and an area of 60 m². Find its perpendicular height, in metres.', solve(Eq(R(1, 2) * (7 + 13) * x, 60), x)[0], unit_='m', strat='Working backwards',
  h='½ × 20 × h = 60, so 10h = 60 and h = 6 m')
Q('L2', 'Find the area, in square metres, of a rectangle 2.5 m long and 80 cm wide.', R('2.5') * R('0.8'), unit_='m²', strat='Convert units first', h='80 cm = 0.8 m; 2.5 × 0.8 = 2 m²')
Q('L2', 'A kite has diagonals of 30 cm and 0.5 m. Find its area, in square centimetres.', R(1, 2) * 30 * 50, unit_='cm²', strat='Convert units first', h='0.5 m = 50 cm; ½ × 30 × 50 = 750 cm²')
Q('L2', 'A square has the same area as a rectangle 16 cm by 9 cm. Find the side length of the square, in centimetres.', sqrt(16 * 9), unit_='cm', strat='Use a formula', h='Area = 144 cm²; side = √144 = 12 cm')
Q('L2', 'A rhombus has an area of 96 cm² and one diagonal of 12 cm. Find the other diagonal, in centimetres.', solve(Eq(R(1, 2) * 12 * x, 96), x)[0], unit_='cm', strat='Working backwards',
  h='½ × 12 × d = 96, so 6d = 96 and d = 16 cm')
Q('L2', 'A parallelogram has sides of 10 cm and 6 cm. Its perpendicular height, measured to the 10 cm side, is 5 cm. Find its area, in square centimetres.', R(10 * 5), unit_='cm²', strat='Spot the structure',
  fig=f_para_h('10 cm', 10, '5 cm', 5, side=('6 cm', 6)), h='Use the base and the perpendicular height, not the slanted side: 10 × 5 = 50 cm²')
Q('L2', 'How many square tiles with sides of 20 cm are needed to cover a floor 3 m by 2.4 m?', R(300 // 20) * R(240 // 20), strat='Count in layers / Visualise',
  h='300 ÷ 20 = 15 tiles along and 240 ÷ 20 = 12 rows: 15 × 12 = 180 tiles')
Q('L3', 'A rectangular lawn is 12 m by 8 m. A path 1 m wide goes all the way around the outside of it. Find the area of the path, in square metres.', R(14 * 10 - 12 * 8), unit_='m²', strat='Draw a diagram',
  h='Lawn and path: 14 m by 10 m = 140 m². Lawn: 96 m². Path: 140 − 96 = 44 m²')
tr = solve(Eq(R(1, 2) * (x + x + 4) * 8, 100), x)[0]
Q('L3', 'A trapezium has a perpendicular height of 8 cm and an area of 100 cm². One parallel side is 4 cm longer than the other. Find the shorter parallel side, in centimetres.', tr, unit_='cm', strat='Write an equation',
  h=f'½ × (a + a + 4) × 8 = 100; 4(2a + 4) = 100; 2a + 4 = 25; a = {N(tr)} cm')
Q('L3', 'A shape is a 10 cm by 6 cm rectangle with a triangle on top. The base of the triangle is the 10 cm side and its perpendicular height is 4 cm. Find the area of the shape, in square centimetres.', R(10 * 6) + R(1, 2) * 10 * 4, unit_='cm²', strat='Split into parts',
  h='Rectangle 10 × 6 = 60 cm²; triangle ½ × 10 × 4 = 20 cm²; total 80 cm²')
Q('L3', 'A farm has an area of 0.35 km². How many hectares is that?', R('0.35') * 100, unit_='ha', strat='Convert units first', h='1 km² = 100 ha: 0.35 × 100 = 35 ha')
Q('L3', 'The diagonals of a square are 10 cm long. Find the area of the square, in square centimetres.', R(1, 2) * 10 * 10, unit_='cm²', strat='Spot the structure',
  h='A square is a rhombus, so A = ½ × 10 × 10 = 50 cm²')
th = solve(Eq(R(1, 2) * x * Symbol('B'), Symbol('B') * 7), x)[0]
Q('L3', 'A triangle and a parallelogram have the same base and the same area. The perpendicular height of the parallelogram is 7 cm. Find the perpendicular height of the triangle, in centimetres.', th, unit_='cm', strat='Use a formula',
  h=f'½ × b × h = b × 7, so h = 2 × 7 = {N(th)} cm')

# ============================================================================ Unit 9 Angle relationships
unit(9)
card('🔵', 'Angles at a point and on a line', 'At a point: 360°. On a straight line: 180°. Vertically opposite angles are equal.',
     'Angles that meet at a point add to 360°. Angles that make a straight line add to 180°. When two lines cross, the opposite angles are equal.',
     f'Angles of 140°, 95° and x° meet at a point:\nx = 360 − 140 − 95 = {N(360 - 140 - 95)}',
     'using 180° for angles at a point.')
card('📐', 'Complementary and supplementary angles', 'Complementary add to 90°; supplementary add to 180°.',
     'Two angles are complementary if they add to 90° and supplementary if they add to 180°.',
     f'The complement of 37° is 90 − 37 = {N(90 - 37)}°\nThe supplement of 37° is 180 − 37 = {N(180 - 37)}°',
     'mixing up the two words.')
card('🛤️', 'Parallel lines: corresponding and alternate angles', 'Corresponding angles are equal; alternate angles are equal.',
     'A line crossing two parallel lines is a transversal. Corresponding angles (the same position at each crossing, an F shape) are equal. Alternate angles (on opposite sides of the transversal, between the parallel lines, a Z shape) are equal.',
     'If one angle is 72°, the angle corresponding to it is 72° and the angle alternate to it is 72°.',
     'using these rules when the lines are not parallel.')
card('🔗', 'Co-interior angles', 'Co-interior angles add to 180°.',
     'Co-interior angles are on the same side of the transversal, between the parallel lines (a C shape). They are supplementary.',
     f'If one co-interior angle is 72°, the other is 180 − 72 = {N(180 - 72)}°',
     'thinking co-interior angles are equal.')
Q('L1', 'Two angles lie on a straight line. One of them is 125°. Find the other angle, in degrees.', R(180 - 125), 'deg', fig=f_line('125°', 125), h='180 − 125 = 55°')
Q('L1', 'Find the complement of 28°.', R(90 - 28), 'deg', h='90 − 28 = 62°')
Q('L1', 'Find the supplement of 113°.', R(180 - 113), 'deg', h='180 − 113 = 67°')
Q('L1', 'Three angles meet at a point. Two of them are 150° and 120°. Find the third angle, in degrees.', R(360 - 150 - 120), 'deg', h='360 − 150 − 120 = 90°')
Q('L1', 'Two straight lines cross. One of the angles is 47°. Find the angle vertically opposite it, in degrees.', R(47), 'deg', h='Vertically opposite angles are equal: 47°')
Q('L1', 'Two parallel lines are cut by a transversal. One angle is 74°. Find the angle corresponding to it, in degrees.', R(74), 'deg', h='Corresponding angles on parallel lines are equal: 74°')
Q('L1', 'Two parallel lines are cut by a transversal. One of a pair of co-interior angles is 105°. Find the other, in degrees.', R(180 - 105), 'deg', h='Co-interior angles add to 180°: 180 − 105 = 75°')
Q('L1', 'Two parallel lines are cut by a transversal. One angle is 58°. Find the angle alternate to it, in degrees.', R(58), 'deg', h='Alternate angles on parallel lines are equal: 58°')
xq = solve(Eq(3 * x + 2 * x, 180), x)[0]
Q('L2', 'Two angles on a straight line are 3x° and 2x°. Find x.', xq, var='x', strat='Write an equation', fig=f_line_alg('3x°', '2x°'), h=f'3x + 2x = 180; 5x = 180; x = {N(xq)}')
yq = solve(Eq(85 + 110 + 2 * y + y, 360), y)[0]
Q('L2', 'Four angles meet at a point: 85°, 110°, 2y° and y°. Find y.', yq, var='y', strat='Write an equation', h=f'85 + 110 + 3y = 360; 3y = 165; y = {N(yq)}')
sa = R(180, 5)
Q('L2', 'Two straight lines cross. One angle is 4 times the size of the angle next to it. Find the smaller angle, in degrees.', sa, 'deg', strat='Bar model',
  h=f'Angles next to each other add to 180°: 1 part + 4 parts = 180°, so 1 part = {N(sa)}°')
xc = solve(Eq(x + 20 + 2 * x + 10, 180), x)[0]
Q('L2', 'Two parallel lines are cut by a transversal. A pair of co-interior angles are (x + 20)° and (2x + 10)°. Find x.', xc, var='x', strat='Write an equation',
  h=f'(x + 20) + (2x + 10) = 180; 3x + 30 = 180; x = {N(xc)}')
Q('L2', 'Two parallel lines are cut by a transversal. One angle is 63°. Find the angle vertically opposite the co-interior angle to it, in degrees.', R(180 - 63), 'deg', strat='Work step by step',
  h='The co-interior angle is 180 − 63 = 117°; the angle vertically opposite it is also 117°')
ca = solve(Eq(x + (x - 24), 90), x)[0]
Q('L2', 'An angle is 24° more than its complement. Find the angle, in degrees.', ca, 'deg', strat='Write an equation', h=f'a + (a − 24) = 90; 2a = 114; a = {N(ca)}°')
xz = solve(Eq(5 * x - 12, 3 * x + 20), x)[0]
Q('L2', 'Two parallel lines are cut by a transversal. A pair of alternate angles are (5x − 12)° and (3x + 20)°. Find x.', xz, var='x', strat='Write an equation',
  h=f'Alternate angles are equal: 5x − 12 = 3x + 20; 2x = 32; x = {N(xz)}')
Q('L2', 'Find the smaller angle between the hands of a clock at 4 o\'clock, in degrees.', R(4 * 30), 'deg', strat='Draw a diagram',
  h='Each hour mark is 360 ÷ 12 = 30° apart; 4 marks apart: 4 × 30 = 120°')
xp = solve(Eq(15 * x, 360), x)[0]
Q('L3', 'Five angles meet at a point: x°, 2x°, 3x°, 4x° and 5x°. Find the largest of them, in degrees.', 5 * xp, 'deg', strat='Write an equation',
  h=f'15x = 360, so x = {N(xp)}; the largest is 5 × {N(xp)} = {N(5 * xp)}°')
Q('L3', 'Two parallel lines are cut by a transversal. One of the eight angles formed is 38°. Find the sum of all the obtuse angles formed, in degrees.', R(4 * (180 - 38)), 'deg', strat='Spot the structure',
  h='Four of the angles are 38° and the other four are 180 − 38 = 142°: 4 × 142 = 568°')
sx = solve(Eq(180 - x, 3 * (90 - x)), x)[0]
Q('L3', 'The supplement of an angle is three times its complement. Find the angle, in degrees.', sx, 'deg', strat='Write an equation',
  h=f'180 − a = 3(90 − a); 180 − a = 270 − 3a; 2a = 90; a = {N(sx)}°')
hh, mm = R(2 * 30) + R(30, 60) * 30, R(30 * 6)
Q('L3', 'Find the smaller angle between the hands of a clock at 2:30, in degrees.', mm - hh, 'deg', strat='Draw a diagram',
  h=f'The minute hand is at 30 × 6 = 180°. The hour hand has moved halfway from 2 to 3: 60 + 15 = 75°. 180 − 75 = {N(mm - hh)}°')
Q('L3', 'Two parallel lines are cut by a transversal. A pair of co-interior angles are in the ratio 2 : 7. Find the larger of the two angles, in degrees.', R(180 * 7, 9), 'deg', strat='Use a rate or ratio',
  h='They add to 180°: 9 parts = 180°, 1 part = 20°, 7 parts = 140°')
Q('L3', 'Three straight lines cross at one point, making six angles. Two angles next to each other are 50° and 70°. Find the size of the third different angle, in degrees.', R(180 - 50 - 70), 'deg', strat='Spot the structure',
  h='Three angles next to each other make a straight line (the other three are vertically opposite them): 180 − 50 − 70 = 60°')

# ============================================================================ Unit 10 Data and graphs
unit(10)
card('🗂️', 'Types of data', 'Categorical (words or groups) or numerical (counted or measured).',
     'Categorical data are labels or groups (eye colour, sport). Numerical data are numbers: discrete if counted (number of pets), continuous if measured (height, time).',
     'Shoe size: numerical, discrete\nTime to run 100 m: numerical, continuous\nFavourite fruit: categorical',
     'calling a postcode numerical. It is a number used as a label, so it is categorical.')
stem_card = [['1', '4 6'], ['2', '0 3 8'], ['3', '5']]
card('📊', 'Dot plots and stem-and-leaf plots', 'Each dot or leaf is one value.',
     'A dot plot puts one dot above a number line for each value. A stem-and-leaf plot splits each value into a stem (tens) and a leaf (units); the key shows how to read it.',
     f'Key 1 | 4 = 14. The rows 1 | 4 6, 2 | 0 3 8 and 3 | 5 are the values {", ".join(str(v_) for v_ in stem_values(stem_card))}.',
     'reading a leaf on its own (4 instead of 14) or forgetting to use the key.')
card('📶', 'Column graphs', 'The height of a column is the frequency.',
     'A column graph shows a category or value on one axis and its frequency on the other. Read each column against the frequency scale, which should start at 0.',
     f'Columns of 12 (apples), 7 (bananas) and 5 (pears) mean {12 + 7 + 5} students were asked, and {12 - 7} more chose apples than bananas.',
     'comparing columns on a scale that does not start at 0, which makes small differences look large.')
card('🥧', 'Sector graphs', 'Sector angle = fraction of the total × 360°.',
     'A sector (pie) graph shows each category as a slice of a circle. The whole circle, 360°, is the total.',
     f'15 out of 60 students: 15/60 × 360° = {N(R(15, 60) * 360)}°\nA 72° sector is 72/360 = {N(R(72, 360) * 100)}% of the total',
     'using 100 instead of 360 for the whole circle.')
Q('L1', 'How many of these are numerical data: number of pets, eye colour, height, favourite sport, shoe size?', R(3), h='Number of pets, height and shoe size are numbers; eye colour and favourite sport are categories. That is 3.')
Q('L1', 'How many of these are continuous data: mass of a parcel, number of goals scored, time to run 100 m, number of siblings?', R(2), h='Mass and time are measured (continuous); goals and siblings are counted (discrete). That is 2.')
SL1 = [['1', '2 5 7'], ['2', '0 3 3 8'], ['3', '1 4']]
Q('L1', 'How many values are shown in the stem-and-leaf plot?', R(len(stem_values(SL1))), fig=f_stem(SL1, '1 | 2 = 12'), h='Count the leaves: 3 + 4 + 2 = 9')
Q('L1', 'What is the largest value in the stem-and-leaf plot?', R(max(stem_values(SL1))), fig=f_stem(SL1, '1 | 2 = 12'), h='The last leaf on the last stem: 3 | 4 = 34')
DOT = [[0, 4], [1, 6], [2, 3], [3, 2]]
DOTF = f_table(['Goals in a game', 'Number of dots'], DOT)
Q('L1', 'A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many games did the team play?', R(sum(c_ for _, c_ in DOT)),
  fig=DOTF, h='One dot for each game: 4 + 6 + 3 + 2 = 15')
Q('L1', 'In a column graph of favourite fruit, the column for apples reaches 12 and the column for bananas reaches 7. How many more students chose apples than bananas?', R(12 - 7), h='12 − 7 = 5')
Q('L1', 'A sector graph shows the choices of 60 students. One sector shows 15 students. What is the angle of that sector, in degrees?', R(15, 60) * 360, 'deg', h='15/60 × 360 = 90°')
Q('L1', 'A sector in a sector graph has an angle of 72°. What percentage of the whole does it show?', R(72, 360) * 100, 'pct', h='72/360 × 100 = 20%')
SL2 = [['4', '1 6 8'], ['5', '0 2 2 9'], ['6', '3 7']]
v2 = stem_values(SL2)
Q('L2', 'Find the range of the values in the stem-and-leaf plot.', R(max(v2) - min(v2)), fig=f_stem(SL2, '4 | 1 = 41'), strat='Work step by step', h=f'Largest 67, smallest 41: 67 − 41 = {max(v2) - min(v2)}')
v2s = sorted(v2); med2 = R(v2s[len(v2s) // 2])
Q('L2', 'Find the median of the values in the stem-and-leaf plot.', med2, fig=f_stem(SL2, '4 | 1 = 41'), strat='List systematically', h=f'9 values in order; the 5th is the median: {N(med2)}')
Q('L2', 'A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many goals did the team score in the whole season?', R(sum(g_ * c_ for g_, c_ in DOT)),
  fig=DOTF, strat='Work step by step', h='0 × 4 + 1 × 6 + 2 × 3 + 3 × 2 = 0 + 6 + 6 + 6 = 18')
Q('L2', 'In a survey of 120 people, 45 chose rugby as their favourite sport. What angle should the rugby sector have in a sector graph, in degrees?', R(45, 120) * 360, 'deg', strat='Use a rate or ratio', h='45/120 × 360 = 135°')
Q('L2', 'A sector graph shows how a student spends the 24 hours of a day. The sector for sleep has an angle of 135°. How many hours of sleep is that?', R(135, 360) * 24, unit_='h', strat='Use a rate or ratio', h='135/360 × 24 = 9 hours')
TRV = [['Walk', 9], ['Bus', 15], ['Car', 12], ['Bike', 4]]
Q('L2', 'The table gives the heights of the columns in a column graph of how students travel to school. What percentage of these students travel by bus?', R(15, sum(c_ for _, c_ in TRV)) * 100, 'pct',
  fig=f_table(['Travel', 'Number of students'], TRV), strat='Use a rate or ratio', h='Total = 9 + 15 + 12 + 4 = 40; 15/40 × 100 = 37.5%')
Q('L2', 'How many of these are continuous numerical data: temperature, number of cars in a car park, length of a leaf, postcode, time spent on homework?', R(3), strat='List systematically',
  h='Measured: temperature, length, time (3). Counted: number of cars. A label: postcode.')
Q('L2', 'In a dot plot of 20 test scores, 4 students scored 10, 6 scored 9, 7 scored 8 and everyone else scored 7. How many students scored 7?', R(20 - 4 - 6 - 7), strat='Use the complement', h='20 − 4 − 6 − 7 = 3')
mean3 = R(sum(g_ * c_ for g_, c_ in DOT), sum(c_ for _, c_ in DOT))
Q('L3', 'A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. Find the mean number of goals per game.', mean3,
  fig=DOTF, strat='Work step by step', h=f'Total goals = 18 and games = 15: 18 ÷ 15 = {N(mean3)}')
third = R(360 - 120 - 100, 360) * 90
Q('L3', 'A sector graph shows 90 votes. Two of its sectors have angles of 120° and 100°, and there is one other sector. How many votes does the other sector show?', third, strat='Use the complement',
  h=f'The other sector is 360 − 120 − 100 = 140°: 140/360 × 90 = {N(third)} votes')
SL3 = [['2', '3 5 8'], ['3', '0 4 6 9'], ['4', '1 2 7']]
v3 = sorted(stem_values(SL3)); med3 = R(v3[4] + v3[5], 2)
Q('L3', 'Find the median of the 10 values in the stem-and-leaf plot.', med3, fig=f_stem(SL3, '2 | 3 = 23'), strat='Work step by step',
  h=f'10 values: the median is halfway between the 5th and 6th, {v3[4]} and {v3[5]}: {N(med3)}')
fifth = 5 * 9 - (3 + 7 + 10 + 12)
Q('L3', 'Five numbers have a mean of 9. Four of them are 3, 7, 10 and 12. Find the fifth number.', R(fifth), strat='Working backwards', h=f'The five numbers add to 5 × 9 = 45; 45 − 32 = {fifth}')
Q('L3', 'A column graph shows how many books 25 students read in a month: 3 read 0 books, 7 read 1 book, x read 2 books, 6 read 3 books and 4 read 4 books. Find x.', R(25 - 3 - 7 - 6 - 4), var='x', strat='Use the complement',
  h='3 + 7 + x + 6 + 4 = 25, so x = 25 − 20 = 5')
sc = solve(Eq(x + x + 40, 180), x)[0]
Q('L3', 'In a sector graph, the sector for cricket is 40° larger than the sector for soccer. Together the two sectors make up half of the graph. Find the angle of the soccer sector, in degrees.', sc, 'deg', strat='Write an equation',
  h=f'Half the graph is 180°: s + (s + 40) = 180; 2s = 140; s = {N(sc)}°')

# ============================================================================ deferred to Phase 2
DEFERRED = [
    ('Unit 2', 'Mixed-number answers ("2 1/2")', 'Not supported: the marker removes spaces, so "2 1/2" reads as 21/2. Questions ask for an improper fraction or a decimal instead.'),
    ('Unit 2', 'Recurring decimal answers with dots (0.1̇8̇)', 'No way to type or mark the dot notation. Questions ask for the fraction instead.'),
    ('Unit 2, 3', '"Simplest form" is not enforced', 'The marker accepts any equal fraction (6/8 for 3/4), as in Year 9. Phase 2: an option to require simplest form.'),
    ('Unit 7', 'Composite shape (L-shape, notch) figure with side labels', 'The comp "split" figure has no side labels. The questions describe the shape in words.'),
    ('Unit 8', 'Kite figure', 'No kite figure type. The kite questions have no figure.'),
    ('Unit 9', 'Parallel lines and a transversal figure', 'No figure type for parallel lines cut by a transversal (corresponding, alternate, co-interior). The questions name the angle pair in words.'),
    ('Unit 9', 'Angles at a point, vertically opposite angles, clock faces', 'The angles figure only draws two angles on a straight line. These questions have no figure.'),
    ('Unit 10', 'Dot plot, column graph and sector graph figures', 'No graph figure types. The data are given in a table (freqtable) or in words.'),
    ('Unit 10', 'Word answers ("categorical", "continuous", "discrete")', 'Short word answers are marked only by exact match (no synonyms). The questions ask "how many of these are …" instead.'),
    ('All', 'Strategy tags on screen', 'L2 and L3 questions carry a strategy tag in the data and in this review list; the app does not show it yet.'),
]

# ============================================================================ checks
def num_back(s):
    t = s.replace(MINUS, '-').replace(' ', '')
    t = re.sub(r'^[a-z]=', '', t).replace('$', '')
    t = re.sub(r'(cm²|m²|mm²|km²|cm³|cm|mm|km|kg|ha|°C|m|g|L|h)$', '', t)
    return R(t.rstrip('%°'))

TR = standard_transformations + (implicit_multiplication_application, convert_xor)
def expr_back(s, evaluate=True):
    t = s.replace(MINUS, '-').replace('×', '*').replace('·', '*').replace('÷', '/')
    t = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m_: '**' + m_.group(0).translate(UNSUP), t)
    return parse_expr(t, local_dict=dict(SYMS), transformations=TR, evaluate=evaluate)

def same_value(e, s):
    """Parse an answer or alt back with sympy and compare it with the computed value."""
    kd, v = e['kind'], e['val']
    try:
        if kd in ('num', 'pct', 'deg', 'money', 'frac'): return num_back(s) == R(v)
        if kd in ('expr', 'exprw'): return expand(expr_back(s) - v) == 0
        if kd == 'factor':
            g = expr_back(s, evaluate=False); return expand(g - v) == 0 and g.is_Mul
        if kd == 'list': return [num_back(z) for z in s.split(',')] == [R(z) for z in v]
        if kd == 'pm':
            got = set()
            for part in re.split(r',| or ', s):
                part = re.sub(r'^[a-z]=', '', part.strip().replace(MINUS, '-').replace(' ', ''))
                if part.startswith('±'): got |= {R(part[1:]), -R(part[1:])}
                else: got.add(R(part))
            return got == {R(v), -R(v)}
        if kd == 'pf':
            parts = re.split(r'[×*·]', s); prod = 1; bases = []
            for pt in parts:
                mm = re.match(r'^(\d+)(?:\^(\d+)|([⁰¹²³⁴⁵⁶⁷⁸⁹]+))?$', pt)
                b_ = int(mm.group(1)); z = int(mm.group(2) or (mm.group(3) or '1').translate(UNSUP))
                if len(factorint(b_)) != 1 or factorint(b_).get(b_) != 1: return False
                bases.append(b_); prod *= b_ ** z
            return prod == int(v) and len(bases) == len(set(bases))
        if kd == 'power':
            mm = re.match(r'^(\d+)(?:\^(\d+)|([⁰¹²³⁴⁵⁶⁷⁸⁹]+))$', s)
            return int(mm.group(1)) == v[0] and int(mm.group(2) or mm.group(3).translate(UNSUP)) == v[1]
    except Exception:
        return False
    return False

def hash_id(s):
    h_ = 0x811c9dc5
    for ch in s: h_ ^= ord(ch); h_ = (h_ * 0x01000193) & 0xffffffff
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; out = ''
    while h_: out = d[h_ % 36] + out; h_ //= 36
    return (out or '0').rjust(7, '0')
def qid(e): return 's4-' + hash_id('s4|' + (e.get('idq') or e['q']))

def fig_labels(f):
    if not f: return []
    if f['t'] in ('stemleaf', 'freqtable'): return []
    ls = [o['l'] for grp in ('sides', 'angs') for o in (f.get(grp) or {}).values() if o.get('l')]
    ls += [pp['l'] for pp in f.get('parts', [])]
    if f.get('height', {}).get('l'): ls.append(f['height']['l'])
    return ls
def fig_text(f):
    if not f: return ''
    if f['t'] == 'stemleaf': return ' '.join(' '.join(r_) for r_ in f['rows']) + ' ' + f.get('key', '')
    if f['t'] == 'freqtable': return ' '.join(map(str, f['head'])) + ' ' + ' '.join(str(c_) for r_ in f['rows'] for c_ in r_)
    return ' '.join(fig_labels(f))
nums_in = lambda s: [R(z) for z in re.findall(r'\d+(?:\.\d+)?', str(s).replace(MINUS, '-'))]
squash = lambda s: re.sub(r'\s+', '', s)

def item(e):
    o = {'s': e['s'], 'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'h': e['h']}
    if e['strategy']: o['strategy'] = e['strategy']
    if e['fig']: o['fig'] = e['fig']
    return o

HEADER = ('// Stage 4 (Years 7-8) course content: docs/courses-design.md 2.5, 2.11 and 2.12. Loaded by index.html only when the\n'
          '// course is chosen (COURSES entry \'s4\', with this file\'s content hash as its version). GENERATED by\n'
          '// tests/sympy_s4_bank.py --write: do not edit by hand. Every answer and alt is computed with sympy there.\n')
def content_js(units=None, bank=None):
    units = units or UNITS
    lines = []
    for u in units:
        o = {k_: u[k_] for k_ in ('id', 'num', 'title', 'strand', 'year', 'outcome', 'concepts')}
        o['questionPool'] = [item(e) for e in u['questionPool']]
        lines.append('    ' + json.dumps(o, ensure_ascii=False, separators=(',', ':')))
    return (HEADER + "registerCourseContent({\n  id: 's4',\n  pick: { L1: 6, L2: 5, L3: 4 },\n"
            "  levelNames: { L1: 'Level 1 — School level', L2: 'Level 2 — Two-step', L3: 'Level 3 — Extension' },\n"
            '  units: [\n' + ',\n'.join(lines) + '\n  ]\n});\n')
version_of = lambda text: hashlib.sha256(text.encode('utf-8')).hexdigest()[:10]
S4_RE = re.compile(r"(\{id:'s4',[^\n]*?version:')([0-9a-f]{10})(')")

MARKER = '<!-- generated by tests/sympy_s4_bank.py --write: everything below this line -->'
def esc_md(s): return str(s).replace('|', '\\|').replace('\n', ' ')
def review_part():
    md = [MARKER, '', '## Questions', '',
          f'{len(BANK)} questions in {len(UNITS)} units (8 L1, 8 L2, 6 L3 each). Every answer and alt below was computed with sympy from the',
          'question\'s numbers and parsed back to the same value; "must be rejected" forms are checked against the app\'s marking.', '']
    for u in UNITS:
        md += [f"### {u['num']} {u['title']} ({u['outcome']}, Year {u['year']})", '',
               'Summary cards: ' + '; '.join(c_['title'] for c_ in u['concepts']) + '.', '',
               '| Level | ID | Question | Answer | Alts | Hint | Strategy | Fig |', '|---|---|---|---|---|---|---|---|']
        for e in u['questionPool']:
            fg = ''
            if e['fig']: fg = e['fig']['t'] + ('/' + e['fig']['kind'] if e['fig'].get('kind') else '') + ' ' + e['fig']['need']
            md.append(f"| {e['s']} | `{qid(e)}` | {esc_md(e['q'])} | {esc_md(e['a'])} | {esc_md(', '.join(e['alts']))} | {esc_md(e['h'])} | {e['strategy'] or ''} | {fg} |")
        md.append('')
    md += ['## Deferred to Phase 2', '', '| Where | What | Why, and what the questions do now |', '|---|---|---|']
    md += [f'| {w_} | {esc_md(t_)} | {esc_md(r_)} |' for w_, t_, r_ in DEFERRED]
    return '\n'.join(md) + '\n'

# What students type, per question type: (start of the question, form, accepted?). The forms of the PR #22 follow-up,
# and a mixed number for an improper-fraction question, which must still be rejected.
STUDENT_FORMS = [
    ('Write 72 as a product', '3²×2³', True), ('Write 72 as a product', '3^2*2^3', True), ('Write 72 as a product', '2³·3²', True),
    ('Write 72 as a product', '3^2·2^3', True), ('Write 72 as a product', '2×2×2×3×3', False),
    ('Write 600 as a product', '5²×3×2³', True), ('Write 600 as a product', '3*2^3*5^2', True), ('Write 600 as a product', '2³·3·5²', True),
    ('Simplify 3x × 5y.', '15yx', True), ('Simplify 3x × 5y.', '15xy', True), ('Simplify 3x × 5y.', '15x', False),
    ('Simplify 20ab ÷ 4b.', '5a', True),
    ('Factorise 8ab + 12a.', '4a(2b+3)', True), ('Factorise 8ab + 12a.', '4a(3+2b)', True),
    ('Factorise fully 12a²b + 18ab².', '6ba(2a+3b)', True), ('Factorise fully 12a²b + 18ab².', '6ab(3b+2a)', True),
    ('Factorise fully 12a²b + 18ab².', '6ba(3b+2a)', True), ('Factorise fully 12a²b + 18ab².', '6a(2ab+3b^2)', False),
    ('Adult tickets cost', '100−(2x+3y)', True), ('Adult tickets cost', '100-(2x+3y)', True), ('Adult tickets cost', '-(2x+3y)+100', True),
    ('Adult tickets cost', '100-2x-3y', True), ('Adult tickets cost', '100-(2x-3y)', False),
    ('A pen costs p dollars', '3(p+6)', True), ('A pen costs p dollars', '3(6+p)', True), ('A pen costs p dollars', '3p+18', True),
    ('Work out 2/3 ÷ 4/9.', '3/2', True), ('Work out 2/3 ÷ 4/9.', '1.5', True), ('Work out 2/3 ÷ 4/9.', '1 1/2', False),
    ('Expand 4(x + 6).', '4(x+6)', False),
]
NODE_FORMS = r"""
const fs=require('fs');const h=fs.readFileSync(process.argv[1],'utf8');const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/,'');
const A=new Function('document','localStorage','firebase','console',code+';return{isCorrect};')({getElementById:()=>null},{getItem:()=>null,setItem(){}},undefined,{warn(){},error(){},log(){}});
process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(x=>A.isCorrect(x.f,x.q))));"""

NODE_MARK = r"""
const fs=require('fs');const h=fs.readFileSync(process.argv[1],'utf8');const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/,'');
const A=new Function('document','localStorage','firebase','console',code+';return{isCorrect,normalise,singleNumber};')({getElementById:()=>null},{getItem:()=>null,setItem(){}},undefined,{warn(){},error(){},log(){}});
const qs=JSON.parse(fs.readFileSync(0,'utf8'));const out=qs.map(q=>({a:A.isCorrect(q.a,q),alts:q.alts.map(z=>A.isCorrect(z,q)),w:q.w.map(z=>A.isCorrect(z,q))}));
const col=[];const groups={};qs.forEach((q,i)=>(groups[q.unit+q.s]=groups[q.unit+q.s]||[]).push(i));
for(const g of Object.values(groups))for(const i of g)for(const j of g){if(i===j)continue;const q=qs[i],o=qs[j];if(!A.isCorrect(o.a,q))continue;
  const same=[q.a,...q.alts].some(z=>A.normalise(z)===A.normalise(o.a)||(A.singleNumber(z)!==null&&A.singleNumber(z)===A.singleNumber(o.a)));if(!same)col.push(`unit ${q.unit} ${q.s}: "${o.a}" accepted for "${q.a}"`);}
process.stdout.write(JSON.stringify({out,col}));"""

MARK_HTML = [HTML]  # the page whose isCorrect marks the answers (the page under test)
def run_checks(bank, units, content_text, html_text, doc_text, quiet=False):
    """Every named check -> list of (name, ok, detail)."""
    res = []
    def chk(name, okv, detail=''): res.append((name, bool(okv), detail))
    by = {}
    for e in bank: by.setdefault(e['unit'], {}).setdefault(e['s'], []).append(e)
    chk('counts: 10 units × (8 L1 + 8 L2 + 6 L3) = 220 questions', len(bank) == 220 and len(units) == 10 and all(len(by.get(u['id'], {}).get(l_, [])) == c_ for u in units for l_, c_ in LEVELS.items()),
        json.dumps({u['id']: {l_: len(by.get(u['id'], {}).get(l_, [])) for l_ in LEVELS} for u in units}))
    chk('units: the 10 Year 7 units in order, with their outcomes, all year 7', [(u['title'], u['outcome']) for u in units] == [(t_, o_) for t_, o_, _ in UNITS_SPEC] and all(u['year'] == 7 for u in units))
    bad = [f"{e['unit']} {e['s']} {e['q'][:50]}: {z}" for e in bank for z in [e['a']] + e['alts'] if not same_value(e, z)]
    chk('sympy: every answer and alt parses back to the computed value', not bad, '; '.join(bad[:5]))
    chk('every question has a hint', all(str(e['h']).strip() for e in bank), '; '.join(e['q'][:40] for e in bank if not str(e['h']).strip()))
    chk('strategy tags: every L2 and L3 question has one from the 16 tags; L1 has none', all((e['strategy'] in STRATEGIES) if e['s'] != 'L1' else e['strategy'] is None for e in bank))
    chk('Summary cards: 3 or 4 per unit, each with the idea, a worked example and a common mistake',
        all(3 <= len(u['concepts']) <= 4 and all('<p>' in c_['detail'] and 'class="worked"' in c_['detail'] and re.search(r'class="tip">[^<]{10,}', c_['detail']) and 'Common mistake' not in c_['detail'] for c_ in u['concepts']) for u in units))
    ids = [qid(e) for e in bank]
    y9 = set(i_['id'] for i_ in json.load(open(os.path.join(HERE, 'ids-y9.json'), encoding='utf-8')).get('ids', [])) if os.path.exists(os.path.join(HERE, 'ids-y9.json')) else set()
    chk('IDs: unique, start with "s4-", none is a Year 9 ID', len(set(ids)) == len(ids) and all(i.startswith('s4-') for i in ids) and not (set(ids) & y9), f'{len(set(ids))} unique of {len(ids)}; Year 9 IDs known: {len(y9)}')
    fbad = []
    for e in bank:
        f = e['fig']
        if not f: continue
        if f.get('need') not in ('R', 'H'): fbad.append(f"{qid(e)} need")
        for l_ in fig_labels(f):
            if l_ != '?' and squash(l_) not in squash(e['q']): fbad.append(f"{qid(e)} label {l_} not in the question")
        given = nums_in(e['q']); ans = [z for z in nums_in(e['a']) if z not in given]
        if any(z in nums_in(fig_text(f)) for z in ans): fbad.append(f"{qid(e)} the answer {e['a']} shows in the figure")
    chk('figures: R or H, labels copied from the question, the answer never shown', not fbad, '; '.join(fbad[:5]))
    payload = json.dumps([{'unit': e['unit'], 's': e['s'], 'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'w': e['w']} for e in bank], ensure_ascii=False)
    pr_ = subprocess.run(['node', '-e', NODE_MARK, MARK_HTML[0]], input=payload, capture_output=True, text=True, encoding='utf-8')
    try: mk = json.loads(pr_.stdout)
    except Exception: mk = None
    if mk is None:
        chk('marking: every answer and alt accepted, every typical wrong answer rejected', False, (pr_.stderr or '')[-300:]); chk('cross-check: within each unit and level no question accepts another question\'s answer', False)
    else:
        acc = [f"{e['q'][:40]}: {z}" for e, r_ in zip(bank, mk['out']) for z, okv in zip([e['a']] + e['alts'], [r_['a']] + r_['alts']) if not okv]
        rej = [f"{e['q'][:40]}: {z}" for e, r_ in zip(bank, mk['out']) for z, okv in zip(e['w'], r_['w']) if okv]
        chk('marking: every answer and alt accepted, every typical wrong answer rejected', not acc and not rej,
            f"{sum(len(e['w']) for e in bank)} wrong forms; not accepted: {acc[:4]}; not rejected: {rej[:4]}")
        chk("cross-check: within each unit and level no question accepts another question's answer", not mk['col'], f"{len(mk['col'])} collisions: {mk['col'][:4]}")
    big = [e['q'][:50] for e in bank if 'Give your answer as a fraction' in e['q'] and R(e['val']) > 1]
    chk('wording: no question with an answer greater than 1 asks for "a fraction" (it asks for "an improper fraction or a decimal")', not big, '; '.join(big))
    rows, miss = [], []
    for start, form, want in STUDENT_FORMS:
        hit = [e for e in bank if e['q'].startswith(start)]
        if len(hit) != 1: miss.append(start); continue
        rows.append((hit[0], form, want))
    pf_ = subprocess.run(['node', '-e', NODE_FORMS, MARK_HTML[0]], input=json.dumps([{'f': f_, 'q': {'q': e['q'], 'a': e['a'], 'alts': e['alts']}} for e, f_, _ in rows], ensure_ascii=False),
                         capture_output=True, text=True, encoding='utf-8')
    try: got = json.loads(pf_.stdout)
    except Exception: got = None
    bad = [f"{e['q'][:30]}: {f_} -> {g_}" for (e, f_, want), g_ in zip(rows, got or [])] if got is None else [f"{e['q'][:30]}: {f_} {'rejected' if want else 'accepted'}" for (e, f_, want), g_ in zip(rows, got) if g_ != want]
    chk(f'student forms: {len(STUDENT_FORMS)} typed forms marked as expected by the app (other factor and letter orders, brackets accepted; "1 1/2" rejected)',
        got is not None and not bad and not miss, f"{bad[:4]} {('not found: ' + ', '.join(miss)) if miss else ''} {(pf_.stderr or '')[-200:] if got is None else ''}")
    chk('content/s4.js equals the --write output', content_text == content_js(units, bank))
    mm = S4_RE.search(html_text)
    chk('index.html: the s4 version in COURSES = sha256(content/s4.js)[:10]', bool(mm) and mm.group(2) == version_of(content_text), mm.group(2) if mm else 'no s4 entry')
    chk('docs/s4-questions-review.md: the generated part is up to date', MARKER in doc_text and doc_text.split(MARKER, 1)[1] == review_part().split(MARKER, 1)[1])
    return res

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if '--write' in sys.argv:
        pre = run_checks(BANK, UNITS, content_js(), open(HTML, encoding='utf-8').read(), '', quiet=True)
        bad = [r_ for r_ in pre[:10] if not r_[1]]
        for r_ in bad: print('FAIL', r_[0], r_[2])
        if bad: sys.exit('not written: fix the problems first')
        text = content_js(); os.makedirs(os.path.dirname(CONTENT), exist_ok=True)
        open(CONTENT, 'w', encoding='utf-8', newline='\n').write(text)
        h_ = open(HTML, encoding='utf-8', newline='').read(); new, k_ = S4_RE.subn(lambda m_: m_.group(1) + version_of(text) + m_.group(3), h_, count=1)
        if k_ != 1: sys.exit('index.html has no s4 COURSES entry with a version')
        open(HTML, 'w', encoding='utf-8', newline='').write(new)
        old = open(DOC, encoding='utf-8').read() if os.path.exists(DOC) else '# Stage 4 questions — review list\n\n'
        head = old.split(MARKER, 1)[0]
        open(DOC, 'w', encoding='utf-8', newline='\n').write(head + review_part())
        print(f'wrote content/s4.js ({len(BANK)} questions, version {version_of(text)}), the s4 version in index.html and {os.path.relpath(DOC, ROOT)}')
        sys.exit(0)
    src_html = sys.argv[1] if len(sys.argv) > 1 else HTML
    MARK_HTML[0] = src_html
    html_text = open(src_html, encoding='utf-8').read()
    content_text = open(CONTENT, encoding='utf-8').read() if os.path.exists(CONTENT) else ''
    doc_text = open(DOC, encoding='utf-8').read() if os.path.exists(DOC) else ''
    if not re.search(r"\{id:'s4',[^\n]*ready:true", html_text):  # --live tests main before Phase 1a
        print('PASS this index.html does not offer the s4 course yet (main before Phase 1a): nothing to check'); print('RESULT 1/1'); sys.exit(0)
    results = run_checks(BANK, UNITS, content_text, html_text, doc_text)
    for name, okv, detail in results: print(('PASS ' if okv else 'FAIL ') + name + ('' if okv or not detail else f'  ({detail})'))
    # ---- deliberate faults: each must make its named check fail
    import copy
    def faulty(mut):
        B = copy.deepcopy(BANK); U = copy.deepcopy(UNITS)
        # questionPool entries in U are copies too: rebuild them from B
        for u in U: u['questionPool'] = [e for e in B if e['unit'] == u['id']]
        ct, ht = mut(B, U)
        return {r_[0]: r_[1] for r_ in run_checks(B, U, ct if ct is not None else content_text, ht if ht is not None else html_text, doc_text)}
    def wrong_answer(B, U): e = B[0]; e['a'] = numstr(R(e['val']) + 1); return None, None
    def missing_hint(B, U): B[5]['h'] = ''; return None, None
    def level_count(B, U): e = next(z for z in B if z['s'] == 'L1'); B.remove(e); [u['questionPool'].remove(e) for u in U if e in u['questionPool']]; return None, None
    def stale_version(B, U): return content_text + '// changed\n', None
    def no_extra(B, U):
        for e in B: e['alts'] = [z for z in e['alts'] if z not in e['extra']]; e['extra'] = []
        return None, None
    FAULTS = [('a wrong answer', wrong_answer, 'sympy: every answer and alt parses back to the computed value'),
              ('a missing hint', missing_hint, 'every question has a hint'),
              ('a wrong level count', level_count, 'counts: 10 units × (8 L1 + 8 L2 + 6 L3) = 220 questions'),
              ('a stale version', stale_version, 'index.html: the s4 version in COURSES = sha256(content/s4.js)[:10]'),
              ('the added alts removed', no_extra, next(r_[0] for r_ in results if r_[0].startswith('student forms')))]
    fres = []
    for name, mut, expect in FAULTS:
        got = faulty(mut); okv = got.get(expect) is False
        fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught ("{expect}" fails)')
    passed = sum(1 for r_ in results if r_[1]) + sum(fres); total = len(results) + len(fres)
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
