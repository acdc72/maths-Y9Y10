"""Stage 4 (Years 7-8) course bank: the only source of the s4 content (docs/courses-design.md 2.5, 2.11, 2.12).

Phase 1a: the 10 Year 7 units; Phase 1b: the 8 Year 8 units (11-18). Each unit has 8 L1 (one step), 8 L2 (two steps or a twist) and 6 L3 (several steps, working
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
import hashlib, json, os, re, subprocess, sys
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
UNITS_SPEC = [  # (title, outcome, strand, year) in this order: units 1-10 Year 7, units 11-18 Year 8
    ('Integers', 'MA4-INT-C-01', 'Number and algebra', 7),
    ('Fractions and decimals', 'MA4-FRC-C-01', 'Number and algebra', 7),
    ('Percentages', 'MA4-FRC-C-01', 'Number and algebra', 7),
    ('Algebraic expressions', 'MA4-ALG-C-01', 'Number and algebra', 7),
    ('Equations', 'MA4-EQU-C-01', 'Number and algebra', 7),
    ('Primes, roots and indices', 'MA4-IND-C-01', 'Number and algebra', 7),
    ('Perimeter', 'MA4-LEN-C-01', 'Measurement and space', 7),
    ('Area', 'MA4-ARE-C-01', 'Measurement and space', 7),
    ('Angle relationships', 'MA4-ANG-C-01', 'Measurement and space', 7),
    ('Data and graphs', 'MA4-DAT-C-01', 'Statistics and probability', 7),
    ("Pythagoras' theorem", 'MA4-PYT-C-01', 'Measurement and space', 8),
    ('Circles', 'MA4-LEN-C-01, MA4-ARE-C-01', 'Measurement and space', 8),
    ('Volume', 'MA4-VOL-C-01', 'Measurement and space', 8),
    ('Ratios and rates', 'MA4-RAT-C-01', 'Number and algebra', 8),
    ('Properties of geometrical figures', 'MA4-GEO-C-01', 'Measurement and space', 8),
    ('Data analysis', 'MA4-DAT-C-02', 'Statistics and probability', 8),
    ('Linear relationships', 'MA4-LIN-C-01', 'Number and algebra', 8),
    ('Probability', 'MA4-PRO-C-01', 'Statistics and probability', 8),
]
N_UNITS = len(UNITS_SPEC); N_Q = N_UNITS * sum(LEVELS.values())
# Year 9 chapter -> s4 units (decision 7): the study plan's "Practise in Years 7–8" buttons. Every chapter but the
# review chapters 10 and 20. --write puts it, with the unit titles, into index.html (S4_LINK) and the review doc.
Y9_TO_S4 = {1: [4], 2: [11, 6], 3: [3], 4: [4], 5: [5], 6: [5, 4], 7: [15, 9], 8: [6], 9: [14], 11: [17], 12: [18], 13: [11, 14],
            14: [5, 17], 15: [4], 16: [8, 12, 13, 7], 17: [5, 4], 18: [14], 19: [10, 16]}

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

def pistr(v):
    """An exact value in terms of π as the app writes it: 36π, 4.5π, 60+4.5π, 100−25π (the number first)."""
    v = expand(v); k = R(v.coeff(pi)); c = R(expand(v - k * pi))
    assert terminating(k) and terminating(c) and k != 0, v
    kp = ('' if abs(k) == 1 else numstr(abs(k))) + 'π'
    if c == 0: return (MINUS if k < 0 else '') + kp
    return numstr(c) + (MINUS if k < 0 else '+') + kp

from decimal import Decimal, ROUND_HALF_UP
def rnd(v, dp):
    """v rounded half up to dp decimal places, written with exactly dp places ("44.0", "603"). Never on a tie."""
    x = Decimal(str(Nf(v, 50))); step = Decimal(1).scaleb(-dp)
    frac = (x / step) % 1; assert abs(frac - Decimal('0.5')) > Decimal('1e-6'), (v, dp)
    return str(x.quantize(step, rounding=ROUND_HALF_UP))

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
    title, outcome, strand, year = UNITS_SPEC[i - 1]
    CUR = dict(id=i, num=f'Unit {i}', title=title, strand=strand, year=year, outcome=outcome, concepts=[], questionPool=[])
    UNITS.append(CUR)

def card(icon, title, summary, idea, worked, mistake):
    """A Summary card in the Year 9 style: the idea, one worked example, one common mistake (the app's .tip style adds
    the words "Common mistake:")."""
    CUR['concepts'].append(dict(icon=icon, title=title, summary=summary,
        detail=f'<p>{idea}</p><div class="worked">{worked}</div><div class="tip">{mistake[0].upper() + mistake[1:]}</div>'))

FIG2B = ('dotplot', 'column', 'picture', 'sector', 'line', 'tree', 'twoway', 'venn',
         'numberline', 'clock', 'fraction', 'circle', 'polygon', 'parallel', 'angpoint', 'rectilinear', 'cubes', 'net')
def Q(s, q, val, kind='num', h='', strat=None, fig=None, unit_=None, var=None, const_first=False, dp=None,
      idq=None, replaces=None, mixed=False, simplest=False, accept=None, wrong=None, form=None):
    """One question. kind: num | money | pct | deg | frac | expr | exprw (also the factored form) | factor | list | pm |
    pf (prime factors in index form) | power (one power, base^e) | pi (exact, in terms of π) | round (rounded to dp
    decimal places, as the question states) | ratio (a tuple of whole numbers) | word (val is the answer word; `accept`
    the other correct forms, `wrong` typical wrong forms). val is the sympy value the answer is made from.
    Phase 2c (docs/s4-questions-review.md, "Phase 2c changes"): `idq` is the old text of a reworded question, so its ID
    does not change; `replaces` is the old text of a question this one replaces (a new ID); `mixed` and `simplest` are
    the app's answer-type fields (docs/marking-2a.md). `form` (PR #28 review): 'fraction' on a question that says "as a
    fraction" (a decimal of the right value gets "Give it as a fraction."), 'mixed' on a mixed-number question (an
    improper fraction or a decimal gets "Give it as a mixed number."); such a question has no decimal alt (and no improper
    fraction alt for 'mixed')."""
    e = dict(unit=CUR['id'], s=s, q=q, val=val, kind=kind, h=h, strategy=strat, fig=fig, unit_=unit_, var=var, const_first=const_first, dp=dp,
             idq=idq, replaces=replaces, mixed=mixed, simplest=simplest, accept=accept or [], wrong=wrong or [], form=form)
    e['a'], e['alts'] = answer_forms(e); e['w'] = wrong_forms(e)
    e['extra'] = [z for z in dict.fromkeys(extra_alts(e)) if z != e['a'] and z not in e['alts']]
    e['alts'] = e['alts'] + e['extra']
    e['c2'] = bool(idq or replaces or mixed or simplest or form or kind == 'word' or (fig and fig['t'] in FIG2B))
    BANK.append(e); CUR['questionPool'].append(e)

def mixedstr(v):
    """A rational greater than 1 as a mixed number: 3/2 -> "1 1/2"."""
    v = R(v); assert v > 1 and v.q != 1, v
    return f'{v.p // v.q} {v.p % v.q}/{v.q}'

# ---- more correct forms a student may type (PR #22 follow-up). Since Phase 2a the app's marking accepts the letters of a
# monomial and prime powers in any order, with ×, *, · or nothing between them (docs/marking-2a.md), so those alts are
# gone; the forms with brackets are still alts, made here from the answer and checked by sympy like every other alt.
# The student forms below (STUDENT_FORMS) still check every order.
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
    if kd in ('expr', 'exprw') and 'Write an expression' in e['q'] and 'simplif' not in e['q'].lower():
        for f_ in bracket_forms(v): out += [f_, ascii_(f_)]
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
        if e['mixed']:  # the mixed number is the answer; the improper fraction and the decimal are alts (not with a form)
            a_ = mixedstr(v)
            if e.get('form') != 'mixed': alts.append(numstr(v, frac=True))
        if v.q != 1 and terminating(v) and not e.get('form'): alts.append(numstr(v))
        if e['unit_']: alts.append(a_ + ' ' + e['unit_'])
        return a_, alts
    if kd == 'word':
        return v, [z for z in e['accept'] if z != v]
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
    if kd == 'pi':
        a_ = pistr(v); alts = [a_.replace('π', 'pi')]
        if e['unit_']: alts.append(a_ + ' ' + e['unit_'])
        return a_, alts
    if kd == 'round':
        a_ = rnd(v, e['dp'])
        if e['unit_'] == '$': return a_, ['$' + a_]
        return a_, [a_ + ' ' + e['unit_']] if e['unit_'] else []
    if kd == 'ratio':
        return ':'.join(str(int(z)) for z in v), []
    raise ValueError(kd)

def wrong_forms(e):
    """Typical wrong answers the app's marking must reject (checked with isCorrect)."""
    v, kd = e['val'], e['kind']
    if kd in ('num', 'pct', 'deg', 'money'):
        v = R(v); ws = [numstr(v + 1)] + ([numstr(-v)] if v else []) + ([numstr(v * 10)] if v else [])
        return ws
    if kd == 'frac':
        v = R(v); ws = [numstr(v + 1, frac=True)] + ([numstr(1 / v, frac=True)] if v not in (0, 1, -1) else [])
        if e['mixed']: ws.append(f'{v.p // v.q}{v.p % v.q}/{v.q}')  # the mixed number typed with no space reads as one fraction
        return ws
    if kd == 'word': return list(e['wrong'])
    if kd in ('expr', 'exprw'): return [pretty(v + 1), pretty(2 * v)]
    if kd == 'factor': return [pretty(v), pretty(v + 1)]
    if kd == 'list': return [', '.join(numstr(z) for z in reversed(v))] if list(v) != list(reversed(v)) else []
    if kd == 'pm': return [f'{e["var"] or "x"}={numstr(v)}', numstr(v)]
    if kd == 'pf': return [str(int(v)), str(int(v) + 1)]
    if kd == 'power': return [f'{v[0]}{sup(v[1] + 1)}', f'{v[1]}{sup(v[0])}'] if v[0] != v[1] else [f'{v[0]}{sup(v[1] + 1)}']
    if kd == 'pi':  # double, the coefficient alone (π left out), and π replaced by 3.14 in a question that wants π
        k = R(expand(v).coeff(pi)); ws = [pistr(2 * v), numstr(k) if expand(v - k * pi) == 0 else numstr(R(expand(v - k * pi)))]
        return ws + [rnd(v, 2)]
    if kd == 'round':  # one unit out in the last place, and one more decimal place than asked
        dp = e['dp']; a_ = R(rnd(v, dp)); u_ = R(1, 10 ** dp)
        more = rnd(v, dp + 1); ws = [rnd(a_ + u_, dp)]
        if more.rstrip('0') != rnd(v, dp).rstrip('0') or dp == 0: ws.append(more)
        return ws
    if kd == 'ratio':
        ws = [':'.join(str(int(2 * z)) for z in v)]
        if list(v) != list(reversed(v)): ws.append(':'.join(str(int(z)) for z in reversed(v)))
        return ws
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
def f_rhombus(pl, pv, ql, qv):  # diagonal labels on dimension lines outside the shape, as in Year 9 (a label on a diagonal sat by the other one)
    return {'t': 'quad', 'kind': 'rhombus', 'need': 'H', 'names': False, 'segs': ['AC', 'BD'], 'sides': {'AC': dict(L(pl, pv), dim='out'), 'BD': dict(L(ql, qv), dim='out')}}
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

# ---- Year 8 figures (only existing types: rtri, tri, quad, solid, comp, grid; docs/diagram-audit.md 5.4-5.12)
def f_rt(b=None, h=None, c=None):  # right triangle: b horizontal leg, h vertical leg, c hypotenuse; each (label, value) or '?'
    f = {'t': 'rtri', 'need': 'H'}
    for k_, v_ in (('b', b), ('h', h), ('c', c)):
        if v_ == '?': f[k_] = L('?')
        elif v_: f[k_] = L(*v_)
    return f
def f_box(w_, d_, h_): return {'t': 'solid', 'kind': 'box', 'need': 'H', 'w': L(*w_), 'd': L(*d_), 'h': L(*h_)}
def f_cube(a_): return {'t': 'solid', 'kind': 'cube', 'need': 'H', 'a': L(*a_)}
def f_cyl(r_, h_): return {'t': 'solid', 'kind': 'cyl', 'need': 'H', 'r': L(*r_), 'h': L(*h_)}
def f_triprism(b_, h_, len_): return {'t': 'solid', 'kind': 'triprism', 'need': 'H', 'b': L(*b_), 'h': L(*h_), 'len': L(*len_)}
def f_semi(w_, h_): return {'t': 'comp', 'kind': 'semi', 'need': 'H', 'w': L(*w_), 'h': L(*h_)}  # semicircle on the right end (diameter h)
def f_hole(w_, h_, r_): return {'t': 'comp', 'kind': 'hole', 'need': 'H', 'w': L(*w_), 'h': L(*h_), 'r': L(*r_)}
def gpt(name, x_, y_, lab): return {'n': name, 'at': [x_, y_], 'l': lab}
def f_grid(pts, segs=(), polys=(), sketch=False):
    f = {'t': 'grid', 'need': 'H', 'pts': list(pts)}
    if segs: f['segs'] = [list(s_) for s_ in segs]
    if polys: f['polys'] = [list(p_) for p_ in polys]
    if sketch: f['style'] = 'sketch'
    return f
def cpt(lab, xy):  # a point label as the question writes it: "A(−3, 4)"
    return f'{lab}({N(xy[0])}, {N(xy[1])})'

# ---- Phase 2c figures (the Phase 2b types: docs/figures-2b.md and docs/figures-2b2.md). Each helper takes the same
# Python values the question text and the answer are made from.
def fl(v): return round(float(Nf(v, 30)), 4)
def poly_from_angles(angs, lens):
    """A polygon with the interior angles angs (degrees, in order, anticlockwise from vertex 0) and the first n − 2 side
    lengths lens; the last two sides are solved so it closes. Returns the vertices (data units)."""
    n_ = len(angs); assert sum(angs) == (n_ - 2) * 180, angs
    hd = [0]
    for i in range(1, n_): hd.append(hd[-1] + 180 - angs[i])
    d = [(Nf(cos_(z)), Nf(sin_(z))) for z in hd]
    sx = sum(L_ * d[i][0] for i, L_ in enumerate(lens)); sy = sum(L_ * d[i][1] for i, L_ in enumerate(lens))
    from sympy import Matrix
    sol = Matrix([[d[n_ - 2][0], d[n_ - 1][0]], [d[n_ - 2][1], d[n_ - 1][1]]]).solve(Matrix([-sx, -sy]))
    ls = list(lens) + [sol[0], sol[1]]; assert all(z > 0 for z in ls), ls
    pts_ = [(0, 0)]
    for i in range(n_ - 1): pts_.append((pts_[-1][0] + ls[i] * d[i][0], pts_[-1][1] + ls[i] * d[i][1]))
    return [[fl(p_[0]), fl(p_[1])] for p_ in pts_]
def cos_(deg): from sympy import cos; return cos(deg * pi / 180)
def sin_(deg): from sympy import sin; return sin(deg * pi / 180)
def f_poly(pts, need='H', **kw):
    f = {'t': 'polygon', 'need': need}; f.update({'pts': pts} if pts else {}); f.update({k_: v_ for k_, v_ in kw.items() if v_ is not None}); return f
def f_rectil(pts, sides, need='H'): return {'t': 'rectilinear', 'need': need, 'pts': pts, 'sides': sides}
def f_par(theta, angles, need='H'): return {'t': 'parallel', 'need': need, 'theta': theta, 'angles': angles}
def f_angpt(rays, labels, lines=None, need='H'):
    f = {'t': 'angpoint', 'need': need, 'rays': rays, 'labels': labels}
    if lines: f['lines'] = lines
    return f
def f_circle(need='H', **kw): f = {'t': 'circle', 'need': need}; f.update(kw); return f
def f_dot(counts, lo, hi, title): return {'t': 'dotplot', 'need': 'R', 'from': lo, 'to': hi, 'step': 1, 'counts': {str(k_): v_ for k_, v_ in counts}, 'title': title}
def f_col(rows, step, x_, y_, mx=None):
    f = {'t': 'column', 'need': 'R', 'cats': [c_ for c_, _ in rows], 'vals': [v_ for _, v_ in rows], 'step': step, 'x': x_, 'y': y_}
    if mx: f['max'] = mx
    return f
def f_sector(rows, need='H'): return {'t': 'sector', 'need': need, 'cats': [c_ for c_, _ in rows], 'vals': [v_ for _, v_ in rows]}
def f_lineg(pts, xa, ya): return {'t': 'line', 'need': 'R', 'x': xa, 'y': ya, 'series': [{'pts': [list(p_) for p_ in pts]}]}
def f_tree(stages):
    """A tree of equally likely outcomes, no branch labels (a probability label could print the answer); each end shows
    its whole outcome. stages: the outcomes at each stage, e.g. ['HT', 'HT']."""
    def br(k): return [dict({'o': str(o_), 'l': ''}, **({'br': br(k + 1)} if k + 1 < len(stages) else {})) for o_ in stages[k]]
    return {'t': 'tree', 'need': 'H', 'br': br(0), 'ends': True, 'sep': ''}
def f_twoway(rows, cols, cells): return {'t': 'twoway', 'need': 'R', 'corner': '', 'rows': rows + ['Total'], 'cols': cols + ['Total'], 'cells': cells}
def f_venn(sets, a_, b_, ab, out): return {'t': 'venn', 'need': 'R', 'sets': sets, 'n': {'a': a_, 'b': b_, 'ab': ab, 'out': out}, 'total': a_ + b_ + ab + out}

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
Q('L1', 'Work out 2/5 + 1/3. Give your answer as a fraction.', R(2, 5) + R(1, 3), 'frac', form='fraction', h=f'6/15 + 5/15 = {N(R(11, 15), frac=True)}')
Q('L1', 'Work out 5/6 − 1/4. Give your answer as a fraction.', R(5, 6) - R(1, 4), 'frac', form='fraction', h=f'10/12 − 3/12 = {N(R(7, 12), frac=True)}')
Q('L1', 'Work out 3/4 × 8/9. Give your answer in simplest form.', R(3, 4) * R(8, 9), 'frac', simplest=True, h=f'24/36 = {N(R(2, 3), frac=True)}')
Q('L1', 'Work out 2/3 ÷ 4/9. Give your answer as a mixed number.', R(2, 3) / R(4, 9), 'frac', mixed=True, form='mixed',
  idq='Work out 2/3 ÷ 4/9. Give your answer as an improper fraction or a decimal.', h=f'2/3 × 9/4 = 18/12 = {N(R(3, 2), frac=True)} = {mixedstr(R(3, 2))}')
Q('L1', 'Work out 3.27 + 14.8.', R('3.27') + R('14.8'), h=f'Line up the points: 3.27 + 14.80 = {N(R("3.27") + R("14.8"))}')
Q('L1', 'Work out 0.3 × 0.9.', R('0.3') * R('0.9'), h=f'3 × 9 = 27 with two decimal places: {N(R("0.3") * R("0.9"))}')
Q('L1', 'Write 7/20 as a decimal.', R(7, 20), h=f'7/20 = 35/100 = {N(R(7, 20))}')
Q('L1', 'Write 0.45 as a fraction in simplest form.', R('0.45'), 'frac', form='fraction', simplest=True, h=f'0.45 = 45/100 = {N(R(45, 100), frac=True)}')
Q('L2', 'A recipe needs 3/4 of a cup of milk. How much milk is needed for 2/3 of the recipe? Give your answer as a fraction of a cup.', R(2, 3) * R(3, 4), 'frac', form='fraction',
  strat='Bar model', h=f'2/3 of 3/4 = 2/3 × 3/4 = 6/12 = {N(R(1, 2), frac=True)}')
Q('L2', 'Work out 1.2 ÷ 0.04.', R('1.2') / R('0.04'), strat='Spot the structure', h=f'Multiply both by 100: 120 ÷ 4 = {N(R(120, 4))}')
rc = R(63, 99)
Q('L2', 'Write 0.636363… (the digits 63 repeat forever) as a fraction in simplest form.', rc, 'frac', form='fraction', simplest=True, strat='Spot the structure',
  h=f'Two repeating digits: 0.6363… = 63/99 = {N(rc, frac=True)}')
fr = [R(3, 14), R(9, 24), R(5, 18)]; term = [f_ for f_ in fr if terminating(f_)]; assert len(term) == 1
Q('L2', 'Only one of these fractions is a terminating decimal: 3/14, 9/24, 5/18. Write that one as a decimal.', term[0], strat='Spot the structure',
  h=f'In simplest form: 3/14, 3/8, 5/18. Only 8 = 2³ has no factor except 2, so 9/24 = 3/8 = {N(term[0])}')
Q('L2', 'Work out 1/2 + 2/3 × 3/8. Give your answer as a fraction.', R(1, 2) + R(2, 3) * R(3, 8), 'frac', form='fraction', strat='Work step by step',
  h=f'Multiply first: 2/3 × 3/8 = 1/4. Then 1/2 + 1/4 = {N(R(3, 4), frac=True)}')
Q('L2', 'What fraction of an hour is 25 minutes? Give your answer in simplest form.', R(25, 60), 'frac', simplest=True, strat='Convert units first',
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
Q('L3', 'Write 0.2333… (only the 3 repeats) as a fraction in simplest form.', rc2, 'frac', form='fraction', simplest=True, strat='Spot the structure',
  h=f'0.2333… = 0.2 + 0.0333… = 2/10 + 1/30 = 6/30 + 1/30 = {N(rc2, frac=True)}')
cap = R(45) / (R(3, 4) - R(3, 8))
Q('L3', 'A tank is 3/8 full. After 45 L of water is added, it is 3/4 full. How many litres does the full tank hold?', cap, unit_='L', strat='Write an equation',
  h=f'3/4 − 3/8 = 3/8 of the tank is 45 L, so the tank holds 45 ÷ 3/8 = {N(cap)} L')
dig = int(str(R(4, 7).p * 10 ** 30 // R(4, 7).q)[24])
Q('L3', 'What is the 25th digit after the decimal point in the decimal for 4/7?', R(dig), strat='Spot the structure',
  h=f'4/7 = 0.571428 571428 …: the block of 6 digits repeats. 25 = 4 × 6 + 1, so the 25th digit is the 1st of the block: {dig}')
tel = 1
for i in range(2, 11): tel *= 1 - R(1, i)
Q('L3', 'Work out (1 − 1/2) × (1 − 1/3) × (1 − 1/4) × … × (1 − 1/10). Give your answer as a fraction.', tel, 'frac', form='fraction', strat='Spot the structure',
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
Q('L1', 'Write 45% as a fraction in simplest form.', R(45, 100), 'frac', form='fraction', simplest=True, h=f'45/100 = {N(R(45, 100), frac=True)}')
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
LW, LH, LX, LY = 8, 6, 3, 2  # the room: LW by LH, with an LX by LY corner removed (top right)
Q('L2', f'An L-shaped room is an {LW} m by {LH} m rectangle with a {LX} m by {LY} m rectangle removed from one corner. Find the perimeter of the room, in metres.', R(2 * (LW + LH)), unit_='m', strat='Spot the structure',
  idq=f'An L-shaped room is a {LW} m by {LH} m rectangle with a {LX} m by {LY} m rectangle removed from one corner. Find the perimeter of the room, in metres.',
  fig=f_rectil([[0, 0], [LW, 0], [LW, LH - LY], [LW - LX, LH - LY], [LW - LX, LH], [0, LH]], [f'{LW} m', None, f'{LX} m', f'{LY} m', None, f'{LH} m']),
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
NW, NH, NS = 12, 8, 3  # an NW by NH rectangle with an NS by NS notch in the middle of the top (long) side
NX0, NX1 = R(NW - NS, 2), R(NW + NS, 2)
Q('L3', f'A {NW} cm by {NH} cm rectangle has a {NS} cm by {NS} cm square notch cut into the middle of one of its long sides. Find the perimeter of the new shape, in centimetres.', R(2 * (NW + NH) + 2 * NS), unit_='cm', strat='Spot the structure',
  fig=f_rectil([[0, 0], [NW, 0], [NW, NH], [fl(NX1), NH], [fl(NX1), NH - NS], [fl(NX0), NH - NS], [fl(NX0), NH], [0, NH]], [f'{NW} cm', f'{NH} cm', None, f'{NS} cm', f'{NS} cm', None, None, None]),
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
def f_kite(cross, axis, at, cl, al):  # a kite on its side: the axis (symmetry diagonal) from left to right, the cross diagonal `at` of the way along
    x_ = fl(R(axis) * at)
    return f_poly([[0, 0], [x_, fl(-R(cross, 2))], [axis, 0], [x_, fl(R(cross, 2))]], ticks=[1, 2, 2, 1], diags=[[0, 2, al], [1, 3, cl]])
KD1, KD2 = 9, 12
Q('L1', f'A kite has diagonals of {KD1} cm and {KD2} cm. Find its area, in square centimetres.', R(1, 2) * KD1 * KD2, unit_='cm²', h='½ × 9 × 12 = 54 cm²',
  fig=f_kite(KD1, KD2, R(1, 3), f'{KD1} cm', f'{KD2} cm'))
Q('L1', 'A rectangle is 13 m long and 7 m wide. Find its area, in square metres.', R(13 * 7), unit_='m²', fig=f_rect('13 m', 13, '7 m', 7), h='13 × 7 = 91 m²')
Q('L1', 'Convert 4 m² to square centimetres.', R(4 * 10000), unit_='cm²', h='1 m² = 10 000 cm²: 4 × 10 000 = 40 000 cm²')
Q('L1', 'Convert 25 000 m² to hectares.', R(25000, 10000), unit_='ha', h='1 ha = 10 000 m²: 25 000 ÷ 10 000 = 2.5 ha')
Q('L2', 'A triangle has an area of 36 cm² and a base of 8 cm. Find its perpendicular height, in centimetres.', solve(Eq(R(1, 2) * 8 * x, 36), x)[0], unit_='cm', strat='Working backwards',
  h='½ × 8 × h = 36, so 4h = 36 and h = 9 cm')
Q('L2', 'A trapezium has parallel sides of 7 m and 13 m and an area of 60 m². Find its perpendicular height, in metres.', solve(Eq(R(1, 2) * (7 + 13) * x, 60), x)[0], unit_='m', strat='Working backwards',
  h='½ × 20 × h = 60, so 10h = 60 and h = 6 m')
Q('L2', 'Find the area, in square metres, of a rectangle 2.5 m long and 80 cm wide.', R('2.5') * R('0.8'), unit_='m²', strat='Convert units first', h='80 cm = 0.8 m; 2.5 × 0.8 = 2 m²')
Q('L2', 'A kite has diagonals of 30 cm and 0.5 m. Find its area, in square centimetres.', R(1, 2) * 30 * 50, unit_='cm²', strat='Convert units first', h='0.5 m = 50 cm; ½ × 30 × 50 = 750 cm²',
  fig=f_kite(30, 50, R(3, 10), '30 cm', '0.5 m'))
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
A3 = [150, 120]
Q('L1', f'Three angles meet at a point. Two of them are {A3[0]}° and {A3[1]}°. Find the third angle, in degrees.', R(360 - sum(A3)), 'deg', h='360 − 150 − 120 = 90°',
  fig=f_angpt([20, 20 + A3[0], 20 + A3[0] + A3[1]], [f'{A3[0]}°', f'{A3[1]}°', '?']))
VO = 47
Q('L1', f'Two straight lines cross. One of the angles is {VO}°. Find the angle vertically opposite it, in degrees.', R(VO), 'deg', h='Vertically opposite angles are equal: 47°',
  fig=f_angpt([10, 10 + VO, 190, 190 + VO], [f'{VO}°', None, '?', None], lines=[[0, 2], [1, 3]]))
# parallel figure positions (docs/figures-2b2.md f): tr = bl = theta, tl = br = 180 − theta, at P (top line) and Q (bottom)
PC, PI, PA = 74, 105, 58  # corresponding (P.tr and Q.tr), co-interior (P.br and Q.tr), alternate (P.bl and Q.tr)
Q('L1', f'Two parallel lines are cut by a transversal. One angle is {PC}°. Find the angle corresponding to it, in degrees.', R(PC), 'deg', h='Corresponding angles on parallel lines are equal: 74°',
  fig=f_par(PC, {'P.tr': f'{PC}°', 'Q.tr': '?'}))
Q('L1', f'Two parallel lines are cut by a transversal. One of a pair of co-interior angles is {PI}°. Find the other, in degrees.', R(180 - PI), 'deg', h='Co-interior angles add to 180°: 180 − 105 = 75°',
  fig=f_par(180 - PI, {'P.br': f'{PI}°', 'Q.tr': '?'}))
Q('L1', f'Two parallel lines are cut by a transversal. One angle is {PA}°. Find the angle alternate to it, in degrees.', R(PA), 'deg', h='Alternate angles on parallel lines are equal: 58°',
  fig=f_par(PA, {'P.bl': f'{PA}°', 'Q.tr': '?'}))
xq = solve(Eq(3 * x + 2 * x, 180), x)[0]
Q('L2', 'Two angles on a straight line are 3x° and 2x°. Find x.', xq, var='x', strat='Write an equation', fig=f_line_alg('3x°', '2x°'), h=f'3x + 2x = 180; 5x = 180; x = {N(xq)}')
yq = solve(Eq(85 + 110 + 2 * y + y, 360), y)[0]
Q('L2', 'Four angles meet at a point: 85°, 110°, 2y° and y°. Find y.', yq, var='y', strat='Write an equation',
  fig=f_angpt([15, 15 + 85, 15 + 85 + 110, int(15 + 85 + 110 + 2 * yq)], ['85°', '110°', '2y°', 'y°']), h=f'85 + 110 + 3y = 360; 3y = 165; y = {N(yq)}')
sa = R(180, 5)
Q('L2', 'Two straight lines cross. One angle is 4 times the size of the angle next to it. Find the smaller angle, in degrees.', sa, 'deg', strat='Bar model',
  h=f'Angles next to each other add to 180°: 1 part + 4 parts = 180°, so 1 part = {N(sa)}°')
xc = solve(Eq(x + 20 + 2 * x + 10, 180), x)[0]
Q('L2', 'Two parallel lines are cut by a transversal. A pair of co-interior angles are (x + 20)° and (2x + 10)°. Find x.', xc, var='x', strat='Write an equation',
  fig=f_par(int(xc + 20), {'Q.tr': '(x + 20)°', 'P.br': '(2x + 10)°'}),
  h=f'(x + 20) + (2x + 10) = 180; 3x + 30 = 180; x = {N(xc)}')
Q('L2', 'Two parallel lines are cut by a transversal. One angle is 63°. Find the angle vertically opposite the co-interior angle to it, in degrees.', R(180 - 63), 'deg', strat='Work step by step',
  fig=f_par(180 - 63, {'P.br': '63°', 'Q.bl': '?'}),
  h='The co-interior angle is 180 − 63 = 117°; the angle vertically opposite it is also 117°')
ca = solve(Eq(x + (x - 24), 90), x)[0]
Q('L2', 'An angle is 24° more than its complement. Find the angle, in degrees.', ca, 'deg', strat='Write an equation', h=f'a + (a − 24) = 90; 2a = 114; a = {N(ca)}°')
xz = solve(Eq(5 * x - 12, 3 * x + 20), x)[0]
Q('L2', 'Two parallel lines are cut by a transversal. A pair of alternate angles are (5x − 12)° and (3x + 20)°. Find x.', xz, var='x', strat='Write an equation',
  fig=f_par(int(5 * xz - 12), {'P.bl': '(5x − 12)°', 'Q.tr': '(3x + 20)°'}),
  h=f'Alternate angles are equal: 5x − 12 = 3x + 20; 2x = 32; x = {N(xz)}')
Q('L2', 'Find the smaller angle between the hands of a clock at 4 o\'clock, in degrees.', R(4 * 30), 'deg', strat='Draw a diagram',
  h='Each hour mark is 360 ÷ 12 = 30° apart; 4 marks apart: 4 × 30 = 120°')
xp = solve(Eq(15 * x, 360), x)[0]
Q('L3', 'Five angles meet at a point: x°, 2x°, 3x°, 4x° and 5x°. Find the largest of them, in degrees.', 5 * xp, 'deg', strat='Write an equation',
  fig=f_angpt([int(sum(range(1, k_ + 1)) * xp) for k_ in range(5)], ['x°', '2x°', '3x°', '4x°', '5x°']),
  h=f'15x = 360, so x = {N(xp)}; the largest is 5 × {N(xp)} = {N(5 * xp)}°')
Q('L3', 'Two parallel lines are cut by a transversal. One of the eight angles formed is 38°. Find the sum of all the obtuse angles formed, in degrees.', R(4 * (180 - 38)), 'deg', strat='Spot the structure',
  fig=f_par(38, {'P.bl': '38°'}),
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
  fig=f_angpt([0, 50, 120, 180, 230, 300], ['50°', '70°', '?', None, None, None], lines=[[0, 3], [1, 4], [2, 5]]),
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
Q('L1', 'The eye colour of each student in a class is recorded. Is this categorical data or numerical data?', 'categorical', 'word',
  replaces='How many of these are numerical data: number of pets, eye colour, height, favourite sport, shoe size?',
  accept=['categorical data', 'qualitative', 'qualitative data'], wrong=['numerical', 'numerical data', 'discrete', 'continuous', 'catagorical', 'category'],
  h='Eye colours are names (brown, blue, green), not numbers, so the data are categorical.')
Q('L1', 'The mass of a parcel is measured. Is this discrete data or continuous data?', 'continuous', 'word',
  replaces='How many of these are continuous data: mass of a parcel, number of goals scored, time to run 100 m, number of siblings?',
  accept=['continuous data', 'continuous numerical', 'continuous numerical data', 'numerical continuous'], wrong=['discrete', 'discrete data', 'categorical', 'continous', 'numerical'],
  h='Mass is measured, and it can be any value in a range (2.35 kg, 2.351 kg …), so it is continuous.')
SL1 = [['1', '2 5 7'], ['2', '0 3 3 8'], ['3', '1 4']]
Q('L1', 'How many values are shown in the stem-and-leaf plot?', R(len(stem_values(SL1))), fig=f_stem(SL1, '1 | 2 = 12'), h='Count the leaves: 3 + 4 + 2 = 9')
Q('L1', 'What is the largest value in the stem-and-leaf plot?', R(max(stem_values(SL1))), fig=f_stem(SL1, '1 | 2 = 12'), h='The last leaf on the last stem: 3 | 4 = 34')
DOT = [[0, 4], [1, 6], [2, 3], [3, 2]]
DOTF = f_dot(DOT, 0, 4, 'Goals in a game')
DOTQ = 'The dot plot shows the number of goals a team scored in each game of a season.'
Q('L1', f'{DOTQ} How many games did the team play?', R(sum(c_ for _, c_ in DOT)),
  idq='A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many games did the team play?',
  fig=DOTF, h='One dot for each game: 4 + 6 + 3 + 2 = 15')
FRU = [['Apples', 12], ['Bananas', 8], ['Pears', 6], ['Grapes', 10]]
Q('L1', 'The column graph shows the favourite fruit of the students in a class: apples, bananas, pears or grapes. How many more students chose apples than bananas?', R(FRU[0][1] - FRU[1][1]),
  replaces='In a column graph of favourite fruit, the column for apples reaches 12 and the column for bananas reaches 7. How many more students chose apples than bananas?',
  fig=f_col(FRU, 2, 'Fruit', 'Number of students'), h=f'Read each column against the scale: apples {FRU[0][1]}, bananas {FRU[1][1]}. {FRU[0][1]} − {FRU[1][1]} = {FRU[0][1] - FRU[1][1]}')
Q('L1', 'A sector graph shows the choices of 60 students. One sector shows 15 students. What is the angle of that sector, in degrees?', R(15, 60) * 360, 'deg', h='15/60 × 360 = 90°')
Q('L1', 'A sector in a sector graph has an angle of 72°. What percentage of the whole does it show?', R(72, 360) * 100, 'pct', h='72/360 × 100 = 20%')
SL2 = [['4', '1 6 8'], ['5', '0 2 2 9'], ['6', '3 7']]
v2 = stem_values(SL2)
Q('L2', 'Find the range of the values in the stem-and-leaf plot.', R(max(v2) - min(v2)), fig=f_stem(SL2, '4 | 1 = 41'), strat='Work step by step', h=f'Largest 67, smallest 41: 67 − 41 = {max(v2) - min(v2)}')
v2s = sorted(v2); med2 = R(v2s[len(v2s) // 2])
Q('L2', 'Find the median of the values in the stem-and-leaf plot.', med2, fig=f_stem(SL2, '4 | 1 = 41'), strat='List systematically', h=f'9 values in order; the 5th is the median: {N(med2)}')
Q('L2', f'{DOTQ} How many goals did the team score in the whole season?', R(sum(g_ * c_ for g_, c_ in DOT)),
  idq='A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. How many goals did the team score in the whole season?',
  fig=DOTF, strat='Work step by step', h='0 × 4 + 1 × 6 + 2 × 3 + 3 × 2 = 0 + 6 + 6 + 6 = 18')
Q('L2', 'In a survey of 120 people, 45 chose rugby as their favourite sport. What angle should the rugby sector have in a sector graph, in degrees?', R(45, 120) * 360, 'deg', strat='Use a rate or ratio', h='45/120 × 360 = 135°')
SLP = [['Sleep', 9], ['School', 7], ['Other', 8]]  # hours; the sleep sector's angle is 9/24 of 360°
Q('L2', f'A sector graph shows how a student spends the {sum(v_ for _, v_ in SLP)} hours of a day: sleep, school and other. The sector for sleep has an angle of {R(SLP[0][1], 24) * 360}°. How many hours of sleep is that?', R(135, 360) * 24, unit_='h', strat='Use a rate or ratio', h='135/360 × 24 = 9 hours',
  idq='A sector graph shows how a student spends the 24 hours of a day. The sector for sleep has an angle of 135°. How many hours of sleep is that?', fig=f_sector(SLP))
TRV = [['Walk', 10], ['Bus', 15], ['Car', 10], ['Bike', 5]]
Q('L2', 'The column graph shows how the students in a class travel to school: walk, bus, car or bike. What percentage of these students travel by bus?', R(TRV[1][1], sum(c_ for _, c_ in TRV)) * 100, 'pct',
  replaces='The table gives the heights of the columns in a column graph of how students travel to school. What percentage of these students travel by bus?',
  fig=f_col(TRV, 5, 'Travel', 'Number of students'), strat='Use a rate or ratio',
  h=f'Total = {" + ".join(str(v_) for _, v_ in TRV)} = {sum(v_ for _, v_ in TRV)}; {TRV[1][1]}/{sum(v_ for _, v_ in TRV)} × 100 = {N(R(TRV[1][1], sum(v_ for _, v_ in TRV)) * 100)}%')
Q('L2', 'The number of cars in a car park is counted. Is this data categorical, discrete numerical or continuous numerical?', 'discrete numerical', 'word', strat='Work step by step',
  replaces='How many of these are continuous numerical data: temperature, number of cars in a car park, length of a leaf, postcode, time spent on homework?',
  accept=['discrete numerical data', 'numerical discrete', 'discrete', 'discrete data', 'numerical, discrete', 'discrete, numerical', 'numerical and discrete', 'discrete and numerical'],
  wrong=['continuous numerical', 'continuous', 'categorical', 'numerical', 'discreet numerical', 'discreet'],
  h='The data are numbers, so they are numerical. Cars are counted (0, 1, 2 …, never 2.5), so the data are discrete.')
Q('L2', 'In a dot plot of 20 test scores, 4 students scored 10, 6 scored 9, 7 scored 8 and everyone else scored 7. How many students scored 7?', R(20 - 4 - 6 - 7), strat='Use the complement', h='20 − 4 − 6 − 7 = 3')
mean3 = R(sum(g_ * c_ for g_, c_ in DOT), sum(c_ for _, c_ in DOT))
Q('L3', f'{DOTQ} Find the mean number of goals per game.', mean3,
  idq='A dot plot shows the number of goals a team scored in each game of a season. The table gives the number of dots above each value. Find the mean number of goals per game.',
  fig=DOTF, strat='Work step by step', h=f'Total goals = 18 and games = 15: 18 ÷ 15 = {N(mean3)}')
third = R(360 - 120 - 100, 360) * 90
VOT = [['A', R(120, 360) * 90], ['B', R(100, 360) * 90], ['C', third]]  # votes; sectors of 120°, 100° and the rest
Q('L3', 'A sector graph shows 90 votes for three options, A, B and C. The sectors for A and B have angles of 120° and 100°. How many votes does the sector for C show?', third, strat='Use the complement',
  idq='A sector graph shows 90 votes. Two of its sectors have angles of 120° and 100°, and there is one other sector. How many votes does the other sector show?', fig=f_sector([[c_, int(v_)] for c_, v_ in VOT]),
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

# ============================================================================ Unit 11 Pythagoras' theorem
unit(11)
hy = lambda p_, q_: sqrt(R(p_) ** 2 + R(q_) ** 2)
lg = lambda c_, p_: sqrt(R(c_) ** 2 - R(p_) ** 2)
card('📐', "Pythagoras' theorem", 'In a right-angled triangle, c² = a² + b², where c is the hypotenuse.',
     'The hypotenuse is the longest side, opposite the right angle. The square on the hypotenuse equals the sum of the squares on the other two sides.',
     f'Shorter sides 9 cm and 12 cm:\nc² = 81 + 144 = 225\nc = √225 = {N(hy(9, 12))} cm',
     f'adding the sides instead of their squares: 9 + 12 = 21 is not the hypotenuse.')
card('➖', 'Finding a shorter side', 'Subtract: a² = c² − b².',
     'When the hypotenuse is known, square it, subtract the square of the other known side, then take the square root.',
     f'Hypotenuse 13 m, one side 5 m:\na² = 169 − 25 = 144\na = {N(lg(13, 5))} m',
     'adding the squares when the hypotenuse is one of the known sides. The answer must be shorter than the hypotenuse.')
card('✅', 'Is it right-angled?', 'Check whether longest² = sum of the squares of the other two.',
     'Square the longest side and compare it with the sum of the squares of the other two sides. If they are equal, the triangle has a right angle opposite the longest side.',
     f'8, 15, 17: 17² = {17 ** 2} and 8² + 15² = {8 ** 2 + 15 ** 2}, so it is right-angled.\n7, 9, 12: 12² = {12 ** 2} but 7² + 9² = {7 ** 2 + 9 ** 2}, so it is not.',
     'testing with a side that is not the longest one.')
card('🔢', 'Pythagorean triads', 'Whole numbers that fit c² = a² + b²: 3, 4, 5; 5, 12, 13; 8, 15, 17.',
     'A Pythagorean triad is three whole numbers that make a right-angled triangle. Any multiple of a triad is a triad too.',
     f'3, 4, 5 times 2 is 6, 8, 10: 6² + 8² = {6 ** 2 + 8 ** 2} = 10²',
     'thinking any three numbers in a row work: 2² + 3² = 13, not 4² = 16.')
Q('L1', 'A right-angled triangle has shorter sides of 6 cm and 8 cm. Find the length of the hypotenuse, in centimetres.', hy(6, 8), unit_='cm',
  fig=f_rt(('8 cm', 8), ('6 cm', 6), '?'), h=f'c² = 36 + 64 = 100, so c = √100 = {N(hy(6, 8))} cm')
Q('L1', 'A right-angled triangle has shorter sides of 5 m and 12 m. Find the length of the hypotenuse, in metres.', hy(5, 12), unit_='m',
  fig=f_rt(('12 m', 12), ('5 m', 5), '?'), h=f'c² = 25 + 144 = 169, so c = {N(hy(5, 12))} m')
Q('L1', 'A right-angled triangle has a hypotenuse of 17 cm and one shorter side of 8 cm. Find the other shorter side, in centimetres.', lg(17, 8), unit_='cm',
  fig=f_rt('?', ('8 cm', 8), ('17 cm', 17)), h=f'a² = 289 − 64 = 225, so a = {N(lg(17, 8))} cm')
Q('L1', 'A right-angled triangle has shorter sides of 20 mm and 21 mm. Find the length of the hypotenuse, in millimetres.', hy(20, 21), unit_='mm',
  fig=f_rt(('21 mm', 21), ('20 mm', 20), '?'), h=f'c² = 400 + 441 = 841, so c = {N(hy(20, 21))} mm')
Q('L1', 'A right-angled triangle has a hypotenuse of 10 m and one shorter side of 6 m. Find the other shorter side, in metres.', lg(10, 6), unit_='m',
  fig=f_rt(('6 m', 6), '?', ('10 m', 10)), h=f'a² = 100 − 36 = 64, so a = {N(lg(10, 6))} m')
Q('L1', 'A right-angled triangle has shorter sides of 3 cm and 7 cm. Find the length of the hypotenuse, in centimetres, correct to 1 decimal place.', hy(3, 7), 'round', dp=1, unit_='cm',
  fig=f_rt(('7 cm', 7), ('3 cm', 3), '?'), h=f'c² = 9 + 49 = 58, so c = √58 = {rnd(hy(3, 7), 4)}… ≈ {rnd(hy(3, 7), 1)} cm')
Q('L1', 'A triangle has sides of 9 cm, 40 cm and 41 cm. Work out 41² − (9² + 40²).', R(41 ** 2 - (9 ** 2 + 40 ** 2)),
  h=f'41² = 1681 and 9² + 40² = 81 + 1600 = 1681, so the difference is {41 ** 2 - 81 - 1600}: the triangle is right-angled.')
Q('L1', 'Find c if c² = 7² + 24² and c is positive.', hy(7, 24), var='c', h=f'c² = 49 + 576 = 625, so c = {N(hy(7, 24))}')
ld = lg(5, R('1.4'))
Q('L2', 'A 5 m ladder leans against a vertical wall. Its foot is 1.4 m from the wall on level ground. How high up the wall does it reach, in metres?', ld, unit_='m',
  strat='Draw a diagram', h=f'The ladder is the hypotenuse: h² = 25 − 1.96 = 23.04, so h = {N(ld)} m')
f_ = f_rect('12 cm', 12, '5 cm', 5); f_['segs'] = ['AC']; f_['sides']['AC'] = L('?')
Q('L2', 'A rectangle is 12 cm long and 5 cm wide. Find the length of its diagonal, in centimetres.', hy(12, 5), unit_='cm', strat='Draw a diagram', fig=f_,
  h=f'The diagonal is the hypotenuse of a right-angled triangle with sides 12 and 5: √(144 + 25) = {N(hy(12, 5))} cm')
TRI = [(6, 8, 10), (5, 6, 8), (7, 24, 25), (4, 5, 6)]; nr = sum(1 for p_, q_, r_ in TRI if p_ ** 2 + q_ ** 2 == r_ ** 2)
Q('L2', 'How many of these triangles are right-angled? Sides 6, 8, 10; sides 5, 6, 8; sides 7, 24, 25; sides 4, 5, 6.', R(nr), strat='List systematically',
  h='; '.join(f'{p_}² + {q_}² = {p_ ** 2 + q_ ** 2}, {r_}² = {r_ ** 2}' for p_, q_, r_ in TRI) + f'. Equal twice: {nr}')
Q('L2', 'A square has sides of 7 cm. Find the length of its diagonal, in centimetres, correct to 1 decimal place.', hy(7, 7), 'round', dp=1, unit_='cm', strat='Use a formula',
  h=f'd² = 49 + 49 = 98, so d = √98 = {rnd(hy(7, 7), 3)}… ≈ {rnd(hy(7, 7), 1)} cm')
f_ = f_tri3(('13 cm', 13), ('13 cm', 13), ('10 cm', 10)); f_['iso'] = True; f_['height'] = {'from': 'A', 'on': ['B', 'C'], 'foot': 'F', 'l': '?'}
Q('L2', 'An isosceles triangle has two equal sides of 13 cm and a base of 10 cm. Find its perpendicular height, in centimetres.', lg(13, 5), unit_='cm', strat='Split into parts', fig=f_,
  h=f'The height cuts the base in half: a right-angled triangle with hypotenuse 13 and side 5. h = √(169 − 25) = {N(lg(13, 5))} cm')
Q('L2', 'A hiker walks 9 km north and then 12 km east. How far is the hiker from the starting point, in a straight line, in kilometres?', hy(9, 12), unit_='km', strat='Draw a diagram',
  h=f'North and east are at right angles: √(81 + 144) = {N(hy(9, 12))} km')
Q('L2', 'A TV screen is 48 cm wide and 36 cm high. Find the length of its diagonal, in centimetres.', hy(48, 36), unit_='cm', strat='Spot the structure',
  h=f'48 = 4 × 12 and 36 = 3 × 12: a 3, 4, 5 triangle times 12, so the diagonal is 5 × 12 = {N(hy(48, 36))} cm')
Q('L2', 'A right-angled triangle has a hypotenuse of 2.5 m and one shorter side of 0.7 m. Find the other shorter side, in metres.', lg(R('2.5'), R('0.7')), unit_='m', strat='Use a formula',
  h=f'a² = 6.25 − 0.49 = 5.76, so a = {N(lg(R("2.5"), R("0.7")))} m')
bd = sqrt(R(12) ** 2 + 4 ** 2 + 3 ** 2)
Q('L3', 'A closed box is a rectangular prism 12 cm long, 4 cm wide and 3 cm high. Find the length of the longest straight rod that fits inside it, from one corner to the opposite corner, in centimetres.', bd, unit_='cm',
  strat='Work step by step', fig=f_box(('12 cm', 12), ('4 cm', 4), ('3 cm', 3)), h=f'The base diagonal is √(144 + 16) = √160. Then √(160 + 9) = √169 = {N(bd)} cm')
xs = [z for z in solve(Eq(x ** 2 + (x + 7) ** 2, 13 ** 2), x) if z > 0][0]
Q('L3', 'The sides of a right-angled triangle are x cm, (x + 7) cm and 13 cm, where 13 cm is the hypotenuse. Find x.', xs, var='x', strat='Write an equation',
  h=f'x² + (x + 7)² = 169; 2x² + 14x − 120 = 0; x² + 7x − 60 = 0; (x + 12)(x − 5) = 0, so x = {N(xs)}')
kk = [z for z in solve(Eq((5 * k) ** 2 + (12 * k) ** 2, 26 ** 2), k) if z > 0][0]
Q('L3', 'A right-angled triangle has a hypotenuse of 26 cm. Its two shorter sides are in the ratio 5 : 12. Find the shortest side, in centimetres.', 5 * kk, unit_='cm', strat='Use a rate or ratio',
  h=f'5, 12, 13 is a triad and 26 = 2 × 13, so the sides are 2 × 5 and 2 × 12: the shortest is {N(5 * kk)} cm')
Q('L3', 'A boat sails 5 km east, then 10 km north, then 19 km east. How far is it from its starting point, in a straight line, in kilometres?', hy(5 + 19, 10), unit_='km', strat='Draw a diagram',
  h=f'Altogether it went 24 km east and 10 km north: √(576 + 100) = √676 = {N(hy(24, 10))} km')
legs = [(p_, q_) for p_ in range(1, 25) for q_ in range(p_, 25) if p_ ** 2 + q_ ** 2 == 625]
Q('L3', 'How many different right-angled triangles have whole-number side lengths, in centimetres, and a hypotenuse of 25 cm? (A 7 by 24 triangle is the same as a 24 by 7 one.)', R(len(legs)), strat='List systematically',
  h=f'Try each shorter side a = 1, 2, 3, … and check whether 625 − a² is a square: ' + ' and '.join(f'{p_}, {q_}' for p_, q_ in legs) + f'. That is {len(legs)}.')
b0 = lg(R('6.5'), 6); b1 = b0 - R('0.8'); h1 = lg(R('6.5'), b1)
Q('L3', 'A 6.5 m ladder reaches 6 m up a vertical wall. Its foot is then moved 0.8 m closer to the wall. How high up the wall does it reach now, in metres, correct to 1 decimal place?', h1, 'round', dp=1, unit_='m',
  strat='Work step by step', h=f'At first the foot is √(42.25 − 36) = {N(b0)} m out. Then it is {N(b1)} m out, so the height is √(42.25 − {N(b1 ** 2)}) = {rnd(h1, 3)}… ≈ {rnd(h1, 1)} m')

# ============================================================================ Unit 12 Circles
unit(12)
card('⭕', 'Parts of a circle', 'Diameter = 2 × radius.',
     'The radius goes from the centre to the circle; the diameter goes right across through the centre; the circumference is the distance around.',
     'A circle with radius 4 cm has diameter 2 × 4 = 8 cm.',
     'using the diameter in a formula that needs the radius.')
card('🔄', 'Circumference', 'C = πd = 2πr.',
     'The circumference of every circle is π times its diameter. Give it exactly "in terms of π", or use the π key and round as the question says.',
     f'Diameter 10 cm:\nC = π × 10 = 10π cm\n= {rnd(10 * pi, 4)}… ≈ {rnd(10 * pi, 1)} cm (1 decimal place)',
     'using πr² (the area) for the distance around.')
card('🟠', 'Area of a circle', 'A = πr².',
     'Square the radius, then multiply by π.',
     f'Radius 6 cm:\nA = π × 6² = 36π cm²\n= {rnd(36 * pi, 3)}… ≈ {rnd(36 * pi, 1)} cm² (1 decimal place)',
     'squaring the diameter, or working out (π × 6)² instead of π × 6².')
card('🍕', 'Sectors and semicircles', 'A sector is the fraction θ/360 of the whole circle.',
     'For a sector with angle θ, multiply the circle\'s area (or circumference) by θ/360. Its perimeter is the curved arc plus the two straight radii.',
     f'A quarter circle with radius 4 cm:\nArea = ¼ × π × 16 = 4π cm²\nPerimeter = ¼ × 8π + 4 + 4 = 2π + 8 cm',
     'leaving out the two radii (or the diameter of a semicircle) when finding the perimeter.')
Q('L1', 'A circle has a radius of 5 cm. Find its circumference, in centimetres, in terms of π.', 2 * 5 * pi, 'pi', fig=f_circle(centre='O', radius={'at': 30, 'l': '5 cm'}), unit_='cm', h='C = 2πr = 2 × π × 5 = 10π cm')
Q('L1', 'A circle has a radius of 6 m. Find its area, in square metres, in terms of π.', pi * 6 ** 2, 'pi', fig=f_circle(centre='O', radius={'at': 30, 'l': '6 m'}), unit_='m²', h='A = πr² = π × 36 = 36π m²')
Q('L1', 'A circular garden bed has a diameter of 10 m. Find its circumference, in metres, correct to 1 decimal place.', 10 * pi, 'round', dp=1, fig=f_circle(centre='O', diameter={'at': 20, 'l': '10 m'}), unit_='m',
  h=f'C = πd = 10π = {rnd(10 * pi, 3)}… ≈ {rnd(10 * pi, 1)} m')
Q('L1', 'A circle has a radius of 3 cm. Find its area, in square centimetres, correct to 1 decimal place.', pi * 9, 'round', dp=1, fig=f_circle(centre='O', radius={'at': 150, 'l': '3 cm'}), unit_='cm²',
  h=f'A = π × 3² = 9π = {rnd(9 * pi, 3)}… ≈ {rnd(9 * pi, 1)} cm²')
Q('L1', 'A circle has a radius of 7.5 cm. Find its diameter, in centimetres.', 2 * R('7.5'), fig=f_circle(centre='O', radius={'at': 30, 'l': '7.5 cm'}), unit_='cm', h='d = 2r = 2 × 7.5 = 15 cm')
Q('L1', 'Find the area of a semicircle with a radius of 4 cm, in square centimetres, in terms of π.', pi * 16 / 2, 'pi', unit_='cm²', h='Half of π × 4² = half of 16π = 8π cm²')
Q('L1', 'A circle has a circumference of 20π cm. Find its diameter, in centimetres.', R(20), unit_='cm', h='C = πd, so 20π = π × d and d = 20 cm')
Q('L1', 'A quarter circle (a sector with an angle of 90°) has a radius of 10 cm. Find its area, in square centimetres, in terms of π.', pi * 100 / 4, 'pi', fig=f_circle(centre='O', radius={'at': 0, 'l': '10 cm'}, sector={'from': 0, 'to': 90, 'l': '90°', 'shade': True}), unit_='cm²',
  h='¼ × π × 10² = ¼ × 100π = 25π cm²')
Q('L2', 'A circle has an area of 49π cm². Find its radius, in centimetres.', sqrt(49), unit_='cm', strat='Working backwards', h='πr² = 49π, so r² = 49 and r = 7 cm')
wh = 10 * 60 * pi / 100
Q('L2', 'A wheel has a diameter of 60 cm. How far does it roll in 10 full turns? Give your answer in metres, correct to 1 decimal place.', wh, 'round', dp=1, unit_='m', strat='Convert units first',
  h=f'One turn is π × 60 = 60π cm; 10 turns are 600π cm = 6π m = {rnd(wh, 3)}… ≈ {rnd(wh, 1)} m')
sp = 5 * pi + 10
Q('L2', 'Find the perimeter of a semicircle with a radius of 5 cm (the curved edge and the diameter), in centimetres, correct to 1 decimal place.', sp, 'round', dp=1, unit_='cm', strat='Split into parts',
  h=f'Curved edge: ½ × 2π × 5 = 5π; diameter 10. Total 5π + 10 = {rnd(sp, 3)}… ≈ {rnd(sp, 1)} cm')
Q('L2', 'A sector has a radius of 6 cm and an angle of 120°. Find its area, in square centimetres, in terms of π.', R(120, 360) * pi * 36, 'pi', fig=f_circle(centre='O', radius={'at': 20, 'l': '6 cm'}, sector={'from': 20, 'to': 140, 'l': '120°', 'shade': True}), unit_='cm²', strat='Use a formula',
  h='120/360 = 1/3 of the circle: ⅓ × π × 36 = 12π cm²')
ra = 10 * 6 + pi * 3 ** 2 / 2
Q('L2', 'A shape is a rectangle 10 cm long and 6 cm wide with a semicircle on one of its 6 cm ends. Find the area of the shape, in square centimetres, in terms of π.', ra, 'pi', unit_='cm²',
  strat='Split into parts', fig=f_semi(('10 cm', 10), ('6 cm', 6)), h=f'Rectangle 10 × 6 = 60. The semicircle has radius 3: ½ × π × 9 = 4.5π. Total {pistr(ra)} cm²')
sq = 10 * 10 - pi * 5 ** 2
Q('L2', 'A circle with a radius of 5 cm is cut out of a square with sides of 10 cm. Find the area that is left, in square centimetres, in terms of π.', sq, 'pi', unit_='cm²',
  strat='Split into parts', fig=f_hole(('10 cm', 10), ('10 cm', 10), ('5 cm', 5)), h=f'Square 10 × 10 = 100; circle π × 5² = 25π; left: {pistr(sq)} cm²')
rp = solve(Eq(2 * R('3.14') * x, R('31.4')), x)[0]
Q('L2', 'A circular pond has a circumference of 31.4 m. Using π = 3.14, find its radius, in metres.', rp, unit_='m', strat='Working backwards',
  h=f'2 × 3.14 × r = 31.4, so 6.28r = 31.4 and r = {N(rp)} m')
Q('L2', 'The minute hand of a clock is 12 cm long. How far does its tip travel in 15 minutes? Give your answer in centimetres, in terms of π.', R(15, 60) * 2 * pi * 12, 'pi', unit_='cm',
  strat='Use a rate or ratio', h='15 minutes is ¼ of a turn: ¼ × 2π × 12 = 6π cm')
rr = [z for z in solve(Eq(2 * pi * x, pi * x ** 2), x) if z > 0][0]
Q('L3', 'For one circle, the number for its circumference in centimetres equals the number for its area in square centimetres. Find its radius, in centimetres.', rr, unit_='cm', strat='Write an equation',
  h=f'2πr = πr². Divide both sides by πr: 2 = r, so r = {N(rr)} cm')
lap = 2 * 100 + 60 * pi
Q('L3', 'A running track has two straight sections, each 100 m long, joined by two semicircular ends. Each end has a diameter of 60 m. Find the length of one lap, to the nearest metre.', lap, 'round', dp=0, unit_='m',
  strat='Split into parts', h=f'The two ends make one full circle: π × 60 = 60π. Lap = 200 + 60π = {rnd(lap, 2)}… ≈ {rnd(lap, 0)} m')
pz = pi * 15 ** 2 - 2 * pi * 10 ** 2
Q('L3', 'One pizza with a diameter of 30 cm costs the same as two pizzas with diameters of 20 cm. How many more square centimetres of pizza does the one large pizza give? Give your answer in terms of π.', pz, 'pi', unit_='cm²',
  strat='Spot the structure', h=f'Large: π × 15² = 225π. Two small: 2 × π × 10² = 200π. Difference: {pistr(pz)} cm²')
sct = 2 * 9 + R(80, 360) * 2 * pi * 9
Q('L3', 'A sector has a radius of 9 cm and an angle of 80°. Find its perimeter, in centimetres, correct to 1 decimal place.', sct, 'round', dp=1, fig=f_circle(centre='O', radius={'at': 50, 'l': '9 cm'}, sector={'from': 50, 'to': 130, 'l': '80°', 'shade': True}), unit_='cm', strat='Split into parts',
  h=f'Arc: 80/360 × 2π × 9 = 4π. Perimeter = 9 + 9 + 4π = {rnd(sct, 3)}… ≈ {rnd(sct, 1)} cm')
Q('L3', 'The radius of a circle is doubled. How many times as large is its new area?', R(pi * 2 ** 2 / pi), strat='Spot the structure',
  h='π(2r)² = 4πr²: the area is 4 times as large')
pa = pi * 8 ** 2 - pi * 7 ** 2
Q('L3', 'A circular garden has a radius of 7 m. A path 1 m wide goes around the outside of it. Find the area of the path, in square metres, in terms of π.', pa, 'pi', unit_='m²', strat='Draw a diagram',
  h=f'The outer circle has radius 8: π × 64 − π × 49 = {pistr(pa)} m²')

# ============================================================================ Unit 13 Volume
unit(13)
card('🧱', 'Volume of a prism', 'V = Ah: the cross-section area times the length (height).',
     'A prism has the same cross-section all the way along. Its volume is the area of that cross-section times the length.',
     'A prism whose cross-section has area 6 cm² and whose length is 10 cm:\nV = 6 × 10 = 60 cm³',
     'multiplying the length by a side of the cross-section instead of by its area.')
card('📦', 'Rectangular prisms and cubes', 'V = lwh; a cube V = s³.',
     'A rectangular prism\'s cross-section is a rectangle, so its volume is length × width × height.',
     f'5 cm by 4 cm by 3 cm: V = 5 × 4 × 3 = {5 * 4 * 3} cm³\nA cube with 3 cm edges: V = 3³ = {3 ** 3} cm³',
     'adding the three lengths (5 + 4 + 3), which gives a length, not a volume.')
card('🥫', 'Cylinders', 'V = πr²h.',
     'A cylinder is like a prism with a circle as its cross-section: the area of the circle times the height.',
     f'Radius 3 cm, height 10 cm:\nV = π × 9 × 10 = 90π cm³\n= {rnd(90 * pi, 3)}… ≈ {rnd(90 * pi, 1)} cm³',
     'using the diameter instead of the radius.')
card('🧪', 'Capacity', '1 cm³ = 1 mL, 1000 cm³ = 1 L, 1 m³ = 1000 L.',
     'Capacity is how much a container holds. A cube with 1 cm edges holds 1 mL; a cube with 10 cm edges holds 1000 mL = 1 L.',
     f'A box holding 2400 cm³ holds 2400 mL = {N(R(2400, 1000))} L.',
     'dividing by 100 instead of 1000 to change mL to L.')
Q('L1', 'A rectangular prism is 8 cm long, 5 cm wide and 3 cm high. Find its volume, in cubic centimetres.', R(8 * 5 * 3), unit_='cm³', fig=f_box(('8 cm', 8), ('5 cm', 5), ('3 cm', 3)), h='V = 8 × 5 × 3 = 120 cm³')
Q('L1', 'A cube has edges of 6 cm. Find its volume, in cubic centimetres.', R(6 ** 3), unit_='cm³', fig=f_cube(('6 cm', 6)), h='V = 6³ = 6 × 6 × 6 = 216 cm³')
Q('L1', 'A prism has a cross-section with an area of 24 cm² and a length of 7 cm. Find its volume, in cubic centimetres.', R(24 * 7), unit_='cm³', h='V = Ah = 24 × 7 = 168 cm³')
Q('L1', 'A triangular prism has a right-angled triangle as its cross-section, with a base of 6 cm and a height of 4 cm. The prism is 9 cm long. Find its volume, in cubic centimetres.', R(1, 2) * 6 * 4 * 9, unit_='cm³',
  fig=f_triprism(('6 cm', 6), ('4 cm', 4), ('9 cm', 9)), h='Cross-section ½ × 6 × 4 = 12 cm²; V = 12 × 9 = 108 cm³')
Q('L1', 'A cylinder has a radius of 2 cm and a height of 5 cm. Find its volume, in cubic centimetres, in terms of π.', pi * 4 * 5, 'pi', unit_='cm³', fig=f_cyl(('2 cm', 2), ('5 cm', 5)),
  h='V = πr²h = π × 4 × 5 = 20π cm³')
Q('L1', 'Convert 3500 mL to litres.', R(3500, 1000), unit_='L', h='1000 mL = 1 L: 3500 ÷ 1000 = 3.5 L')
Q('L1', 'A bottle holds 2.5 L. How many cubic centimetres is that?', R('2.5') * 1000, unit_='cm³', h='1 L = 1000 cm³: 2.5 × 1000 = 2500 cm³')
Q('L1', 'A cylinder has a radius of 4 cm and a height of 10 cm. Using the π key on a calculator, find its volume, in cubic centimetres, correct to 1 decimal place.', pi * 16 * 10, 'round', dp=1, unit_='cm³', fig=f_cyl(('4 cm', 4), ('10 cm', 10)),
  h=f'V = π × 16 × 10 = 160π = {rnd(160 * pi, 3)}… ≈ {rnd(160 * pi, 1)} cm³')
Q('L2', 'A fish tank is 60 cm long, 30 cm wide and 40 cm high. How many litres of water does it hold when full?', R(60 * 30 * 40, 1000), unit_='L', strat='Convert units first',
  fig=f_box(('60 cm', 60), ('30 cm', 30), ('40 cm', 40)), h='V = 60 × 30 × 40 = 72 000 cm³ = 72 000 mL = 72 L')
Q('L2', 'A rectangular prism has a volume of 360 cm³. Its base is 10 cm by 6 cm. Find its height, in centimetres.', R(360, 60), unit_='cm', strat='Working backwards', h='Base area 10 × 6 = 60 cm²; height = 360 ÷ 60 = 6 cm')
cn = pi * 4 ** 2 * 12
Q('L2', 'A cylindrical can has a diameter of 8 cm and a height of 12 cm. Find its capacity, in millilitres, correct to the nearest millilitre.', cn, 'round', dp=0, unit_='mL', strat='Convert units first',
  h=f'Radius 4: V = π × 16 × 12 = 192π = {rnd(cn, 2)}… cm³, which is about {rnd(cn, 0)} mL')
Q('L2', 'A cube has a volume of 125 cm³. Find the length of one edge, in centimetres.', root(125, 3), unit_='cm', strat='Working backwards', h='s³ = 125 and 5 × 5 × 5 = 125, so s = 5 cm')
Q('L2', 'A triangular prism has a right-angled triangle as its cross-section, with shorter sides of 12 cm and 5 cm. The prism is 20 cm long. Find its volume, in cubic centimetres.', R(1, 2) * 12 * 5 * 20, unit_='cm³',
  strat='Use a formula', fig=f_triprism(('12 cm', 12), ('5 cm', 5), ('20 cm', 20)), h='Cross-section ½ × 12 × 5 = 30 cm²; V = 30 × 20 = 600 cm³')
Q('L2', 'How many cubes with edges of 2 cm fit exactly inside a box that is 10 cm by 6 cm by 4 cm?', R(10 // 2) * R(6 // 2) * R(4 // 2), strat='Count in layers / Visualise',
  h='5 cubes along, 3 across and 2 layers: 5 × 3 × 2 = 30')
pl = 25 * 10 * R('1.5') * 1000
Q('L2', 'A swimming pool is 25 m long and 10 m wide, and the water is 1.5 m deep all over. How many litres of water are in it? (1 m³ = 1000 L)', pl, unit_='L', strat='Convert units first',
  h=f'V = 25 × 10 × 1.5 = 375 m³; 375 × 1000 = {N(pl)} L')
Q('L2', 'A cylinder has a volume of 72π cm³ and a radius of 3 cm. Find its height, in centimetres.', solve(Eq(pi * 9 * x, 72 * pi), x)[0], unit_='cm', strat='Working backwards',
  h='π × 9 × h = 72π, so 9h = 72 and h = 8 cm')
dep = pi * 16 * 10 / (16 * 10)
Q('L3', 'A cylindrical glass with a radius of 4 cm holds water 10 cm deep. All of the water is poured into a dish whose base is a rectangle 16 cm by 10 cm. How deep is the water in the dish, in centimetres, correct to 1 decimal place?', dep, 'round', dp=1, unit_='cm',
  strat='Work step by step', h=f'Water: π × 16 × 10 = 160π cm³. Depth = 160π ÷ (16 × 10) = π = {rnd(dep, 3)}… ≈ {rnd(dep, 1)} cm')
ek = [z for z in solve(Eq(x * 2 * x * 3 * x, 750), x) if z.is_real][0]
Q('L3', 'The edges of a rectangular prism are in the ratio 1 : 2 : 3. Its volume is 750 cm³. Find the length of its longest edge, in centimetres.', 3 * ek, unit_='cm', strat='Write an equation',
  h=f'Edges k, 2k, 3k: 6k³ = 750, k³ = 125, k = {N(ek)}; the longest is 3k = {N(3 * ek)} cm')
Q('L3', 'A concrete path is 20 m long and 1.2 m wide, and the concrete is 10 cm thick. How many cubic metres of concrete are needed?', 20 * R('1.2') * R('0.1'), unit_='m³', strat='Convert units first',
  h='10 cm = 0.1 m; V = 20 × 1.2 × 0.1 = 2.4 m³')
Q('L3', 'A pipe 100 cm long is a cylinder with an outer radius of 5 cm and a hollow centre with a radius of 4 cm. Find the volume of the material in the pipe, in cubic centimetres, in terms of π.', pi * (25 - 16) * 100, 'pi', unit_='cm³',
  strat='Split into parts', h='Outer cylinder π × 25 × 100 = 2500π; hollow π × 16 × 100 = 1600π; material 900π cm³')
Q('L3', 'An open box is made from a sheet of card 20 cm by 14 cm by cutting a 3 cm square from each corner and folding up the sides. Find the volume of the box, in cubic centimetres.', R((20 - 6) * (14 - 6) * 3), unit_='cm³',
  strat='Draw a diagram', h='The base is (20 − 6) by (14 − 6) = 14 by 8 and the height is 3: V = 14 × 8 × 3 = 336 cm³')
Q('L3', 'Every edge of a cube is made 3 times as long. How many times as large is its volume?', R(3 ** 3), strat='Spot the structure', h='(3s)³ = 27s³: 27 times as large')

# ============================================================================ Unit 14 Ratios and rates
unit(14)
def simp(*zs):
    from math import gcd
    g = 0
    for z in zs: g = gcd(g, int(z))
    return tuple(R(int(z) // g) for z in zs)
card('⚖️', 'Simplifying ratios', 'Divide every part by the highest common factor; use the same units.',
     'A ratio compares quantities in the same units. Divide each part by the HCF. To clear decimals, multiply every part by 10 or 100 first.',
     f'12 : 18 = {":".join(N(z) for z in simp(12, 18))} (÷ 6)\n50 cm : 2 m = 50 : 200 = {":".join(N(z) for z in simp(50, 200))}',
     'mixing units: 50 cm : 2 m is not 25 : 1.')
card('🍫', 'Dividing in a given ratio', 'Add the parts, find one part, then multiply.',
     'To share an amount in a ratio, add the numbers in the ratio to get the total number of parts. Divide the amount by that to find one part.',
     f'Share $60 in the ratio 2 : 3:\n5 parts = $60, 1 part = ${money(R(60, 5))}\nShares ${money(R(60, 5) * 2)} and ${money(R(60, 5) * 3)}',
     'dividing $60 by 2 and by 3 separately.')
card('⏱️', 'Rates and best buys', 'A rate compares different units: km/h, $/kg, L/min.',
     'A rate tells you how much of one quantity for one unit of another. To compare prices, find the unit price (the price for the same amount of each).',
     f'180 km in 2.5 h: 180 ÷ 2.5 = {N(R(180) / R("2.5"))} km/h\n$4.50 for 3 kg: 4.50 ÷ 3 = ${money(R("4.5") / 3)} per kg',
     'dividing the wrong way: 2.5 ÷ 180 gives hours per kilometre, not km/h.')
card('🚗', 'Average speed', 'Average speed = total distance ÷ total time.',
     'For a trip in parts, add the distances and add the times, then divide. Do not average the speeds.',
     f'60 km in 1 h, then 60 km in 2 h:\n120 km ÷ 3 h = {N(R(120, 3))} km/h (not the average of 60 and 30, which is 45)',
     'averaging the speeds of the two parts when they took different times.')
Q('L1', 'Simplify the ratio 18 : 24.', simp(18, 24), 'ratio', h='The HCF of 18 and 24 is 6: 18 : 24 = 3 : 4')
Q('L1', 'Simplify the ratio 50 cm : 2 m.', simp(50, 200), 'ratio', h='2 m = 200 cm; 50 : 200 = 1 : 4')
Q('L1', 'Share $72 in the ratio 5 : 3. How much is the larger share?', R(72, 8) * 5, 'money', h=f'8 parts = $72, so 1 part = $9; the larger share is 5 × 9 = ${money(45)}')
Q('L1', 'A car travels 240 km in 3 hours. Find its average speed, in km/h.', R(240, 3), unit_='km/h', h='240 ÷ 3 = 80 km/h')
Q('L1', 'Apples cost $6.30 for 1.5 kg. Find the price per kilogram.', R('6.3') / R('1.5'), 'money', h=f'6.30 ÷ 1.5 = ${money(R("6.3") / R("1.5"))} per kg')
Q('L1', 'A tap fills a tank at 12 L per minute. How many litres does it put in the tank in 7.5 minutes?', 12 * R('7.5'), unit_='L', h='12 × 7.5 = 90 L')
Q('L1', 'The ratio of boys to girls in a class is 4 : 5. There are 12 boys. How many girls are there?', R(12, 4) * 5, h='12 boys is 4 parts, so 1 part is 3 students; girls: 5 × 3 = 15')
Q('L1', 'Write the ratio 2.5 : 4 in simplest form, using whole numbers.', simp(25, 40), 'ratio', h='Multiply both by 10: 25 : 40; divide by 5: 5 : 8')
up = [R('3.4') / 5, R('4.95') / R('7.5')]
Q('L2', 'Which is the better buy: 500 g of rice for $3.40 or 750 g for $4.95? Give the price per 100 g of the better buy, in dollars.', min(up), 'money', strat='Use a rate or ratio',
  h=f'500 g: 3.40 ÷ 5 = ${money(up[0])} per 100 g; 750 g: 4.95 ÷ 7.5 = ${money(up[1])} per 100 g. The better buy costs ${money(min(up))}')
Q('L2', 'Share 84 lollies among three friends in the ratio 2 : 3 : 7. How many lollies does the friend with the largest share get?', R(84, 12) * 7, strat='Bar model',
  h='12 parts = 84, so 1 part = 7; the largest share is 7 × 7 = 49')
Q('L2', 'A cyclist rides 18 km in 45 minutes. Find the average speed, in km/h.', R(18) / R(45, 60), unit_='km/h', strat='Convert units first', h='45 minutes = 0.75 h; 18 ÷ 0.75 = 24 km/h')
Q('L2', 'A runner keeps up a speed of 5 m/s. How far, in kilometres, does the runner go in 1 hour?', R(5 * 3600, 1000), unit_='km', strat='Convert units first',
  h='1 hour = 3600 s; 5 × 3600 = 18 000 m = 18 km')
TT = [[0, 0], [R(3, 2), 120], [2, 160]]  # (hours after 9:00 am, km from home)
Q('L2', 'The distance–time graph shows how far a car was from home on a trip that started at 9:00 am. Find its average speed between 9:00 am and 11:00 am, in km/h.', R(TT[2][1], TT[2][0]), unit_='km/h', strat='Use a formula',
  replaces='The table shows how far a car had travelled from home at three times on one trip. Find its average speed between 9:00 am and 11:00 am, in km/h.',
  fig=f_lineg([[fl(x_), y_] for x_, y_ in TT], {'from': 0, 'to': 3, 'step': 0.5, 'title': 'Hours after 9:00 am'}, {'from': 0, 'to': 180, 'step': 20, 'title': 'Distance from home (km)'}),
  h=f'11:00 am is {N(TT[2][0])} hours after 9:00 am, and the graph is at {TT[2][1]} km then: {TT[2][1]} ÷ {N(TT[2][0])} = {N(R(TT[2][1], TT[2][0]))} km/h')
Q('L2', 'Concrete is made by mixing cement, sand and gravel in the ratio 1 : 2 : 4 by mass. How many kilograms of sand are needed for 350 kg of concrete?', R(350, 7) * 2, unit_='kg', strat='Bar model',
  h='7 parts = 350 kg, so 1 part = 50 kg; sand is 2 parts = 100 kg')
rb = solve(Eq(8 * k - 3 * k, 40), k)[0]
Q('L2', 'The ratio of red to blue counters in a bag is 3 : 8. There are 40 more blue counters than red ones. How many counters are in the bag?', 11 * rb, strat='Bar model',
  h=f'The difference is 8 − 3 = 5 parts = 40, so 1 part = {N(rb)}; the bag has 11 parts = {N(11 * rb)} counters')
Q('L2', 'A printer prints 18 pages in 45 seconds. How many pages does it print in 4 minutes?', R(18, 45) * 240, strat='Use a rate or ratio',
  h='4 minutes = 240 s; 18 ÷ 45 = 0.4 pages per second; 0.4 × 240 = 96 pages')
av = R(300) / (R(150, 100) + R(150, 60))
Q('L3', 'A car travels 150 km at 100 km/h and then another 150 km at 60 km/h. Find its average speed for the whole trip, in km/h.', av, unit_='km/h', strat='Work step by step',
  h=f'Times: 150 ÷ 100 = 1.5 h and 150 ÷ 60 = 2.5 h. 300 km ÷ 4 h = {N(av)} km/h')
Q('L3', 'The ratio a : b is 2 : 3 and the ratio b : c is 4 : 5. Find the ratio a : c in simplest form.', simp(2 * 4, 3 * 5), 'ratio', strat='Spot the structure',
  h='Make b the same: a : b = 8 : 12 and b : c = 12 : 15, so a : c = 8 : 15')
kr = solve(Eq(4 * (5 * k + 6), 3 * (7 * k + 6)), k)[0]
Q('L3', 'Two numbers are in the ratio 5 : 7. When 6 is added to each of them, the ratio becomes 3 : 4. Find the smaller number.', 5 * kr, strat='Write an equation',
  h=f'Call them 5k and 7k: (5k + 6) : (7k + 6) = 3 : 4, so 4(5k + 6) = 3(7k + 6); 20k + 24 = 21k + 18; k = {N(kr)}; the smaller is {N(5 * kr)}')
dr = R(7 * 24 * 3600, 20 * 1000)
Q('L3', 'A tap drips once every second, and 20 drops make 1 mL. How many litres drip in one week?', dr, unit_='L', strat='Convert units first',
  h=f'1 week = 7 × 24 × 3600 = 604 800 s, so 604 800 drops = 604 800 ÷ 20 = 30 240 mL = {N(dr)} L')
tc = solve(Eq(80 * t, 120 * (t - 1)), t)[0]
Q('L3', 'Train A leaves a station at 9:00 am at 80 km/h. Train B leaves the same station at 10:00 am along the same track in the same direction at 120 km/h. How far from the station does train B catch up with train A, in kilometres?', 80 * tc, unit_='km',
  strat='Write an equation', h=f'After t hours from 9:00 am: 80t = 120(t − 1), so 40t = 120 and t = {N(tc)}; distance 80 × {N(tc)} = {N(80 * tc)} km')
CT = [['0', 0], ['20', 6], ['50', 6], ['80', 18]]
sps = [R(CT[i + 1][1] - CT[i][1]) / (R(int(CT[i + 1][0]) - int(CT[i][0]), 60)) for i in range(3)]
Q('L3', 'The distance–time graph shows how far a cyclist was from home during a ride in three parts. Find the cyclist\'s fastest average speed over one of the three parts, in km/h.', max(sps), unit_='km/h',
  idq='The table shows how far a cyclist was from home at four times. Find the cyclist\'s fastest average speed over one of the three time intervals, in km/h.',
  strat='Use a rate or ratio', fig=f_lineg([[int(t_), d_] for t_, d_ in CT], {'from': 0, 'to': 80, 'step': 10, 'title': 'Time (minutes after leaving)'}, {'from': 0, 'to': 18, 'step': 3, 'title': 'Distance from home (km)'}),
  h=f'0 to 20 min: 6 km in ⅓ h = {N(sps[0])} km/h; 20 to 50 min: no distance (resting); 50 to 80 min: 12 km in ½ h = {N(sps[2])} km/h. Fastest: {N(max(sps))} km/h')

# ============================================================================ Unit 15 Properties of geometrical figures
unit(15)
card('🔺', 'Angle sum of a triangle', 'The angles of a triangle add to 180°.',
     'Whatever its shape, the three angles inside a triangle add to 180°. An exterior angle equals the sum of the two opposite interior angles.',
     f'Angles of 52° and 71°:\nthird angle = 180 − 52 − 71 = {180 - 52 - 71}°',
     'using 360° for a triangle.')
card('⬜', 'Angle sum of a quadrilateral', 'The angles of a quadrilateral add to 360°.',
     'A diagonal splits a quadrilateral into two triangles, so its angles add to 2 × 180° = 360°.',
     f'Angles of 90°, 85° and 110°:\nfourth angle = 360 − 90 − 85 − 110 = {360 - 90 - 85 - 110}°',
     'using 180° for a quadrilateral.')
card('⬡', 'Angles of polygons', 'Angle sum = (n − 2) × 180°.',
     'A polygon with n sides splits into n − 2 triangles from one corner. In a regular polygon all angles are equal, and the exterior angles add to 360°.',
     f'Hexagon: (6 − 2) × 180 = {4 * 180}°\nRegular hexagon: each angle {4 * 180} ÷ 6 = {4 * 180 // 6}°',
     'using n × 180° instead of (n − 2) × 180°.')
card('📏', 'Special triangles and quadrilaterals', 'Isosceles: two equal angles. Equilateral: 60° each. Parallelogram: opposite angles equal.',
     'An isosceles triangle has two equal sides and the angles opposite them are equal. In a parallelogram (and a rhombus) opposite angles are equal and angles next to each other add to 180°.',
     f'Isosceles triangle with a 40° angle between its equal sides:\neach base angle = (180 − 40) ÷ 2 = {(180 - 40) // 2}°',
     'treating the angle between the equal sides as one of the equal pair.')
ftri = {'t': 'tri', 'need': 'H', 'names': False, 'angs': {'ABC': L('48°', 48), 'ACB': L('77°', 77), 'BAC': L('?')}}
Q('L1', 'Two angles of a triangle are 48° and 77°. Find the third angle, in degrees.', R(180 - 48 - 77), 'deg', fig=ftri, h='180 − 48 − 77 = 55°')
QA4 = [95, 110, 70]
Q('L1', f'Three angles of a quadrilateral are {QA4[0]}°, {QA4[1]}° and {QA4[2]}°. Find the fourth angle, in degrees.', R(360 - sum(QA4)), 'deg',
  fig=f_poly(poly_from_angles(QA4 + [360 - sum(QA4)], [6, 5]), angles=[f'{a_}°' for a_ in QA4] + ['?']), h='360 − 95 − 110 − 70 = 85°')
Q('L1', 'Find the sum of the interior angles of an octagon (8 sides), in degrees.', R((8 - 2) * 180), 'deg', h='(8 − 2) × 180 = 1080°')
Q('L1', 'Find the size of each interior angle of a regular hexagon, in degrees.', R((6 - 2) * 180, 6), 'deg',
  fig=f_poly(None, regular=6, ticks=[1] * 6, angles=['?']), h='(6 − 2) × 180 = 720°; 720 ÷ 6 = 120°')
Q('L1', 'An isosceles triangle has two equal angles of 52°. Find its third angle, in degrees.', R(180 - 2 * 52), 'deg', h='180 − 52 − 52 = 76°')
TRA = [50, 65, 65]
Q('L1', f'A triangle has angles of {TRA[0]}°, {TRA[1]}° and {TRA[2]}°. Is it scalene, isosceles or equilateral?', 'isosceles', 'word',
  replaces='Find the size of each angle of an equilateral triangle, in degrees.',
  accept=['isosceles triangle', 'an isosceles triangle', 'it is isosceles'], wrong=['isoceles', 'scalene', 'equilateral', 'right-angled', 'iscoceles'],
  h='Two angles are equal (65° and 65°), so two sides are equal: the triangle is isosceles.')
Q('L1', 'A parallelogram has one angle of 65°. Find the size of an angle next to it, in degrees.', R(180 - 65), 'deg',
  fig=f_poly(poly_from_angles([65, 115, 65, 115], [6, 4]), par=[1, 2, 1, 2], angles=['65°', '?']), h='Angles next to each other in a parallelogram add to 180°: 180 − 65 = 115°')
KTA, KTB = 110, 60  # the kite's two unequal angles; its axis of symmetry joins them, so the long sides meet at KTB
Q('L1', f'A kite has angles of {KTA}° and {KTB}°, and its other two angles are equal. Find one of the equal angles, in degrees.', R(360 - KTA - KTB, 2), 'deg',
  fig=f_poly(poly_from_angles([KTB, R(360 - KTA - KTB, 2), KTA, R(360 - KTA - KTB, 2)], [6, 6 * sin_(R(KTB, 2)) / sin_(R(KTA, 2))]), ticks=[1, 2, 2, 1],
             angles=[f'{KTB}°', '?', f'{KTA}°', None]), h='360 − 110 − 60 = 190; 190 ÷ 2 = 95°')
xa = solve(Eq(x + 2 * x + 3 * x, 180), x)[0]
Q('L2', 'The angles of a triangle are x°, 2x° and 3x°. Find x.', xa, var='x', strat='Write an equation', h=f'6x = 180, so x = {N(xa)}')
RHA = [70, 110, 70, 110]
Q('L2', f'A quadrilateral has four equal sides, and its angles are {RHA[0]}°, {RHA[1]}°, {RHA[2]}° and {RHA[3]}°. What is its most specific name: square, rectangle, rhombus or parallelogram?', 'rhombus', 'word', strat='Work step by step',
  replaces='An isosceles triangle has an angle of 36° between its two equal sides. Find one of its other angles, in degrees.',
  accept=['a rhombus', 'it is a rhombus'], wrong=['square', 'parallelogram', 'rectangle', 'kite', 'rhombas', 'rombus', 'diamond'],
  h='Four equal sides make it a rhombus or a square. Its angles are not 90°, so it is not a square: it is a rhombus.')
ns = solve(Eq((n - 2) * 180, 140 * n), n)[0]
Q('L2', 'Each interior angle of a regular polygon is 140°. How many sides does it have?', ns, strat='Write an equation', h=f'(n − 2) × 180 = 140n; 180n − 360 = 140n; 40n = 360; n = {N(ns)}')
PEA = [100, 120, 95, 110]
Q('L2', f'Four of the angles of a pentagon are {PEA[0]}°, {PEA[1]}°, {PEA[2]}° and {PEA[3]}°. Find the fifth angle, in degrees.', R(540 - sum(PEA)), 'deg', strat='Use a formula',
  fig=f_poly(poly_from_angles(PEA + [540 - sum(PEA)], [5, 4, 4]), angles=[f'{a_}°' for a_ in PEA] + ['?']),
  h='A pentagon\'s angles add to (5 − 2) × 180 = 540°; 540 − 425 = 115°')
Q('L2', 'A rhombus has one angle of 70°. Find the size of one of its obtuse angles, in degrees.', R(180 - 70), 'deg', strat='Spot the structure',
  fig=f_poly(poly_from_angles([70, 110, 70, 110], [5, 5]), ticks=[1, 1, 1, 1], angles=['70°', '?']),
  h='A rhombus is a parallelogram: angles next to each other add to 180°, so the obtuse angles are 180 − 70 = 110°')
fiso = {'t': 'tri', 'need': 'H', 'names': False, 'ticks': {'AB': 1, 'AC': 1}, 'angs': {'ABC': L('64°', 64), 'ACB': {'v': 64}, 'BAC': L('?')}}
Q('L2', 'An isosceles triangle has two equal sides. One of the angles opposite them is 64°. Find the angle between the two equal sides, in degrees.', R(180 - 2 * 64), 'deg', strat='Spot the structure',
  fig=fiso, h='The other base angle is also 64°: 180 − 64 − 64 = 52°')
Q('L2', 'The exterior angles of any polygon add to 360°. Each exterior angle of a regular polygon is 24°. How many sides does it have?', R(360, 24), strat='Use a formula', h='360 ÷ 24 = 15 sides')
Q('L2', 'The angles of a quadrilateral are in the ratio 2 : 3 : 3 : 4. Find the largest angle, in degrees.', R(360, 12) * 4, 'deg', strat='Use a rate or ratio',
  h='12 parts = 360°, so 1 part = 30°; the largest is 4 × 30 = 120°')
Q('L3', 'The interior angles of a polygon add to 1620°. How many sides does it have?', solve(Eq((n - 2) * 180, 1620), n)[0], strat='Working backwards',
  h='(n − 2) × 180 = 1620; n − 2 = 9; n = 11')
Q('L3', 'A square and a regular hexagon are placed side by side so that they share one side. At one end of the shared side, find the angle in the gap between the square and the hexagon, in degrees.', R(360 - 90 - 120), 'deg',
  strat='Draw a diagram', h='The angles at a point add to 360°: 360 − 90 (square) − 120 (hexagon) = 150°')
bb = solve(Eq(2 * x + x + (x + 30), 180), x)[0]
Q('L3', 'In a triangle, the first angle is twice the second angle, and the third angle is 30° more than the second. Find the first angle, in degrees.', 2 * bb, 'deg', strat='Write an equation',
  h=f'Second angle b: 2b + b + (b + 30) = 180; 4b = 150; b = {N(bb)}; the first is 2b = {N(2 * bb)}°')
nd = len([(i, j) for i in range(6) for j in range(i + 1, 6) if (j - i) % 6 not in (1, 5)])
Q('L3', 'A diagonal joins two corners of a polygon that are not next to each other. How many diagonals does a hexagon have?', R(nd), strat='List systematically',
  h=f'From each of the 6 corners, 3 diagonals go to the corners that are not next to it: 6 × 3 = 18, but that counts each diagonal twice: {nd}')
ex = solve(Eq(4 * x + x, 180), x)[0]
Q('L3', 'Each interior angle of a regular polygon is 4 times its exterior angle. How many sides does the polygon have?', R(360) / ex, strat='Write an equation',
  h=f'Interior + exterior = 180°: 4e + e = 180, so e = {N(ex)}°. The exterior angles add to 360°: 360 ÷ {N(ex)} = {N(R(360) / ex)} sides')
pg = solve(Eq(x + 3 * x, 180), x)[0]
Q('L3', 'In a parallelogram, one angle is 3 times the size of the angle next to it. Find the larger angle, in degrees.', 3 * pg, 'deg', strat='Bar model',
  h=f'Angles next to each other add to 180°: 1 part + 3 parts = 180°, so 1 part = {N(pg)}° and the larger is {N(3 * pg)}°')

# ============================================================================ Unit 16 Data analysis
unit(16)
from statistics import median as med_
mean_ = lambda zs: R(sum(zs), len(zs))
card('➗', 'The mean', 'Mean = sum of the values ÷ number of values.',
     'Add all the values, then divide by how many there are.',
     f'4, 7, 9, 12: (4 + 7 + 9 + 12) ÷ 4 = {N(mean_([4, 7, 9, 12]))}',
     'dividing by the wrong count, or forgetting to divide at all.')
card('🎯', 'The median', 'The middle value once the data are in order.',
     'Put the values in order. With an odd number of values the median is the middle one; with an even number it is halfway between the two middle values.',
     f'3, 8, 5, 10 → 3, 5, 8, 10:\nmedian = (5 + 8) ÷ 2 = {N(R(5 + 8, 2))}',
     'taking the middle value without putting the data in order first.')
card('📊', 'Mode and range', 'Mode: the most common value. Range: largest − smallest.',
     'The mode is the value that occurs most often (there may be more than one, or none). The range measures the spread: the largest value minus the smallest.',
     '2, 5, 5, 6, 9: mode 5, range 9 − 2 = 7',
     'writing the range as "2 to 9" instead of the difference 7.')
card('🚩', 'Outliers', 'An outlier changes the mean much more than the median.',
     'An outlier is a value far from the rest. It pulls the mean towards it, but the median hardly moves, so the median can describe such data better.',
     f'4, 5, 5, 6, 30: mean = {N(mean_([4, 5, 5, 6, 30]))}, median = 5',
     'always using the mean, even when one value is far from the others.')
D1 = [6, 9, 4, 11, 10]
Q('L1', 'Find the mean of 6, 9, 4, 11 and 10.', mean_(D1), h=f'Sum = {sum(D1)}; {sum(D1)} ÷ 5 = {N(mean_(D1))}')
D2 = [13, 7, 9, 21, 15]
Q('L1', 'Find the median of 13, 7, 9, 21 and 15.', R(med_(D2)), h=f'In order: {", ".join(map(str, sorted(D2)))}. The middle value is {med_(D2)}')
D3 = [3, 5, 5, 7, 8, 5, 3]
Q('L1', 'Find the mode of 3, 5, 5, 7, 8, 5, 3.', R(max(set(D3), key=D3.count)), h='5 appears three times, more than any other value: mode 5')
D4 = [23, 41, 17, 35, 29]
Q('L1', 'Find the range of 23, 41, 17, 35 and 29.', R(max(D4) - min(D4)), h=f'Largest 41, smallest 17: 41 − 17 = {max(D4) - min(D4)}')
D5 = [2, 9, 4, 7, 12, 5]
Q('L1', 'Find the median of 2, 9, 4, 7, 12 and 5.', R(sum(sorted(D5)[2:4]), 2), h=f'In order: {", ".join(map(str, sorted(D5)))}. Halfway between {sorted(D5)[2]} and {sorted(D5)[3]} is {N(R(sum(sorted(D5)[2:4]), 2))}')
PETS = [['0', 4], ['1', 8], ['2', 5], ['3', 3]]
PETF = f_table(['Number of pets', 'Number of students'], PETS)
Q('L1', 'The table shows how many pets each student in a class has. How many students are in the class?', R(sum(c_ for _, c_ in PETS)), fig=PETF,
  h=f'Add the numbers of students: {" + ".join(str(c_) for _, c_ in PETS)} = {sum(c_ for _, c_ in PETS)}')
D7 = [72, 85, 64, 90, 79]
Q('L1', 'Five test scores are 72, 85, 64, 90 and 79. Find the mean score.', mean_(D7), h=f'Sum = {sum(D7)}; {sum(D7)} ÷ 5 = {N(mean_(D7))}')
SL4 = [['1', '2 5'], ['2', '0 3 8'], ['3', '4']]
Q('L1', 'Find the mean of the values in the stem-and-leaf plot.', mean_(stem_values(SL4)), fig=f_stem(SL4, '1 | 2 = 12'),
  h=f'Values {", ".join(map(str, stem_values(SL4)))}: sum {sum(stem_values(SL4))} ÷ {len(stem_values(SL4))} = {N(mean_(stem_values(SL4)))}')
Q('L2', 'The mean of four numbers is 15. Three of them are 12, 18 and 9. Find the fourth number.', R(4 * 15 - (12 + 18 + 9)), strat='Working backwards',
  h='The four numbers add to 4 × 15 = 60; 60 − 39 = 21')
HT = [152, 160, 148, 155, 163, 150, 157]; inc = mean_(HT + [191]) - mean_(HT)
Q('L2', 'The heights of seven students, in centimetres, are 152, 160, 148, 155, 163, 150 and 157. A student 191 cm tall joins them. By how many centimetres does the mean height increase?', inc, unit_='cm', strat='Work step by step',
  h=f'Mean of 7: {sum(HT)} ÷ 7 = {N(mean_(HT))}. Mean of 8: {sum(HT) + 191} ÷ 8 = {N(mean_(HT + [191]))}. Increase {N(inc)} cm')
OD = [4, 6, 6, 7, 8, 9, 37]
Q('L2', 'The values 4, 6, 6, 7, 8, 9 and 37 include an outlier. How much larger is the mean than the median?', mean_(OD) - R(med_(OD)), strat='Spot the structure',
  h=f'Mean = {sum(OD)} ÷ 7 = {N(mean_(OD))}; median = {med_(OD)}; difference {N(mean_(OD) - R(med_(OD)))}')
pm = R(sum(int(a_) * c_ for a_, c_ in PETS), sum(c_ for _, c_ in PETS))
Q('L2', 'The table shows how many pets each student in a class has. Find the mean number of pets per student.', pm, fig=PETF, strat='Work step by step',
  h=f'Total pets = 0 × 4 + 1 × 8 + 2 × 5 + 3 × 3 = {sum(int(a_) * c_ for a_, c_ in PETS)}; students = {sum(c_ for _, c_ in PETS)}; mean = {N(pm)}')
xm = solve(Eq((8 + x) / 2, 10), x)[0]
Q('L2', 'Four numbers in order from smallest to largest are 3, 8, x and 15. Their median is 10. Find x.', xm, var='x', strat='Write an equation', h=f'The median is halfway between 8 and x: (8 + x) ÷ 2 = 10, so x = {N(xm)}')
Q('L2', 'One class of 20 students has a mean mark of 70. Another class of 30 students has a mean mark of 80. Find the mean mark of all 50 students.', R(20 * 70 + 30 * 80, 50), strat='Split into parts',
  h='Total marks: 20 × 70 + 30 × 80 = 1400 + 2400 = 3800; 3800 ÷ 50 = 76')
Q('L2', 'Five numbers have a range of 18. The smallest is 27. Find the largest.', R(27 + 18), strat='Working backwards', h='Largest − 27 = 18, so the largest is 45')
SL5 = [['3', '1 4 4 9'], ['4', '0 2 6'], ['5', '3 5']]
Q('L2', 'The stem-and-leaf plot shows the ages of nine people at a party. Find the median age.', R(sorted(stem_values(SL5))[4]), fig=f_stem(SL5, '3 | 1 = 31'), strat='List systematically',
  h=f'9 values, already in order; the 5th is the median: {sorted(stem_values(SL5))[4]}')
Q('L3', 'Five whole numbers have a mean of 10, a median of 9, a mode of 6 and a range of 12. Find the largest of them.', R(6 + 12), strat='Guess and check',
  h='The median is the 3rd value, 9. The mode 6 must appear at least twice, so the 1st and 2nd values are 6. The range is 12, so the largest is 6 + 12 = 18 (and the 4th is 50 − 6 − 6 − 9 − 18 = 11).')
Q('L3', 'The mean of six numbers is 14. When one of the numbers is removed, the mean of the other five is 15. Which number was removed?', R(6 * 14 - 5 * 15), strat='Working backwards',
  h='Six numbers add to 84; five add to 75; the removed number is 84 − 75 = 9')
Q('L3', 'A student\'s mean score over 4 tests is 72. What must the student score on a 5th test to make the mean 75?', R(5 * 75 - 4 * 72), strat='Working backwards',
  h='The 4 tests total 288; 5 tests must total 375; 375 − 288 = 87')
Q('L3', 'A list of 9 numbers has a median of 20. The number 35, which is larger than all of them, is added to the list. The new median is 21. What was the 6th number in the original list, in order from smallest?', R(2 * 21 - 20), strat='Spot the structure',
  h='The old median was the 5th number, 20. With 10 numbers the median is halfway between the 5th and 6th: (20 + sixth) ÷ 2 = 21, so the 6th is 22.')
SC = [['5', 3], ['6', 7], ['7', 6], ['8', 4]]
sm_ = R(sum(int(a_) * c_ for a_, c_ in SC), sum(c_ for _, c_ in SC))
Q('L3', 'The table shows the scores of a group of students on a short quiz. Find the mean score.', sm_, fig=f_table(['Score', 'Number of students'], SC), strat='Work step by step',
  h=f'Total = 5 × 3 + 6 × 7 + 7 × 6 + 8 × 4 = {sum(int(a_) * c_ for a_, c_ in SC)}; students = {sum(c_ for _, c_ in SC)}; mean = {N(sm_)}')
Q('L3', 'The mean of a, b and c is 12. The mean of a, b, c, d and e is 15. Find the mean of d and e.', R(5 * 15 - 3 * 12, 2), strat='Split into parts',
  h='a + b + c = 36 and a + b + c + d + e = 75, so d + e = 39 and their mean is 19.5')

# ============================================================================ Unit 17 Linear relationships
unit(17)
card('📍', 'The Cartesian plane', 'A point is (x, y): across first, then up or down.',
     'The x-axis goes across and the y-axis goes up. The axes cross at the origin O(0, 0) and split the plane into four quadrants.',
     '(−3, 2) is 3 units left of O and 2 units up: it is in the second quadrant (top left).',
     'plotting (y, x) instead of (x, y).')
card('🧾', 'Tables of values', 'Substitute each x into the rule to get y.',
     'A rule such as y = 2x + 1 gives one y for each x. A table of values lists them; plotted, the points of a linear rule lie on a straight line.',
     f'y = 2x + 1:\nx = 0, 1, 2, 3 gives y = {", ".join(str(2 * i + 1) for i in range(4))}',
     'multiplying after adding: for x = 3, 2 × 3 + 1 = 7, not 2 × 4 = 8.')
card('🔁', 'Rules from patterns', 'Goes up by the same amount each time → rule y = (step) × n + (start).',
     'If a pattern increases by the same amount each step, that amount multiplies n. Then adjust with a number so the first term is right.',
     'Matchsticks 4, 7, 10, 13 …: up by 3 each time, so m = 3n + 1 (check: n = 1 gives 4)',
     'using the first term as the multiplier: m = 4n gives 8 for n = 2, not 7.')
card('✔️', 'Is the point on the line?', 'Substitute x and check that the rule gives the point\'s y.',
     'A point lies on the graph of a rule only if its coordinates make the rule true.',
     f'Is (4, 9) on y = 2x + 1? 2 × 4 + 1 = {2 * 4 + 1}, so yes.\nIs (3, 6)? 2 × 3 + 1 = 7, not 6, so no.',
     'substituting the y-coordinate in place of x.')
Q('L1', 'Find y when x = 4 for the rule y = 3x − 2.', R(3 * 4 - 2), h='y = 3 × 4 − 2 = 12 − 2 = 10')
pA, pB = (2, 3), (8, 3)
Q('L1', f'The points {cpt("A", pA)} and {cpt("B", pB)} are plotted on a grid. Find the length of the interval AB, in units.', R(pB[0] - pA[0]), unit_='units',
  fig=f_grid([gpt('A', *pA, cpt('A', pA)), gpt('B', *pB, cpt('B', pB))], segs=[('A', 'B')]), h='Both points have y = 3, so count across: 8 − 2 = 6 units')
Q('L1', 'Find y when x = 7 for the rule y = 5 − x.', R(5 - 7), h=f'y = 5 − 7 = {N(5 - 7)}')
Q('L1', 'A pattern of matchstick triangles in a row uses 3, 5, 7, 9, … matchsticks. How many matchsticks are in the 10th pattern?', R(2 * 10 + 1), h='Up by 2 each time, starting at 3: rule m = 2n + 1, so m = 2 × 10 + 1 = 21')
PL = [(1, 3), (2, 5), (0, 2), (-1, 1)]
Q('L1', 'How many of these points lie on the line y = x + 2: (1, 3), (2, 5), (0, 2), (−1, 1)?', R(sum(1 for p_, q_ in PL if q_ == p_ + 2)),
  h='Check y = x + 2 for each: 1 + 2 = 3 yes; 2 + 2 = 4 not 5; 0 + 2 = 2 yes; −1 + 2 = 1 yes. That is 3.')
RA = {'A': (1, 1), 'B': (5, 1), 'C': (5, 4), 'D': (1, 4)}
Q('L1', f'A rectangle has corners {cpt("A", RA["A"])}, {cpt("B", RA["B"])}, {cpt("C", RA["C"])} and {cpt("D", RA["D"])}. Find its area, in square units.', R((5 - 1) * (4 - 1)), unit_='units²',
  fig=f_grid([gpt(k_, *v_, cpt(k_, v_)) for k_, v_ in RA.items()], segs=[('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A')]), h='Length 5 − 1 = 4 and width 4 − 1 = 3: area 4 × 3 = 12 square units')
Q('L1', 'For the rule y = 4x + 1, find x when y = 29.', solve(Eq(4 * x + 1, 29), x)[0], var='x', h='4x + 1 = 29, so 4x = 28 and x = 7')
QP = [(-2, 5), (3, -1), (-4, -4), (-1, 2), (6, 3)]
Q('L1', 'How many of these points are in the second quadrant (x negative and y positive): (−2, 5), (3, −1), (−4, −4), (−1, 2), (6, 3)?', R(sum(1 for p_, q_ in QP if p_ < 0 < q_)),
  h='x negative and y positive: (−2, 5) and (−1, 2). That is 2.')
TV = [(1, 5), (2, 8), (3, 11), (4, 14)]
Q('L2', 'The table of values shows a linear relationship between x and y. Find y when x = 10.', R(3 * 10 + 2), fig=f_table(['x'] + [str(p_) for p_, _ in TV], [['y'] + [str(q_) for _, q_ in TV]]),
  strat='Spot the structure', h='y goes up by 3 when x goes up by 1, and 3 × 1 + 2 = 5, so the rule is y = 3x + 2. When x = 10, y = 32.')
RB = {'A': (-3, -1), 'B': (4, -1), 'C': (4, 3), 'D': (-3, 3)}
Q('L2', f'A rectangle has corners {cpt("A", RB["A"])}, {cpt("B", RB["B"])}, {cpt("C", RB["C"])} and {cpt("D", RB["D"])}. Find its perimeter, in units.', R(2 * (7 + 4)), unit_='units',
  strat='Draw a diagram', fig=f_grid([gpt(k_, *v_, cpt(k_, v_)) for k_, v_ in RB.items()], segs=[('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A')]),
  h='Length 4 − (−3) = 7 and width 3 − (−1) = 4: perimeter 2 × (7 + 4) = 22 units')
TP = {'P': (0, 0), 'Q': (6, 0), 'R': (2, 5)}
Q('L2', f'A triangle has corners {cpt("P", TP["P"])}, {cpt("Q", TP["Q"])} and {cpt("R", TP["R"])}. Find its area, in square units.', R(1, 2) * 6 * 5, unit_='units²', strat='Use a formula',
  fig=f_grid([gpt(k_, *v_, cpt(k_, v_)) for k_, v_ in TP.items()], polys=[('P', 'Q', 'R')]), h='Base PQ = 6 along the x-axis; height = 5 (the y-coordinate of R): ½ × 6 × 5 = 15 square units')
kl = solve(Eq(2 * 3 + k, 11), k)[0]
Q('L2', 'The line y = 2x + k passes through the point (3, 11). Find k.', kl, var='k', strat='Write an equation', h=f'11 = 2 × 3 + k, so k = 11 − 6 = {N(kl)}')
dk = solve(Eq(R('2.5') * x + 4, 34), x)[0]
Q('L2', 'A taxi fare is C = 2.5d + 4, where C is the cost in dollars and d is the distance in kilometres. A trip costs $34. How long was the trip, in kilometres?', dk, unit_='km', strat='Working backwards',
  h=f'Undo the steps: 34 − 4 = 30, then 30 ÷ 2.5 = {N(dk)} km')
RC = {'A': (-2, 3), 'B': (4, 3), 'C': (4, -1)}
Q('L2', f'{cpt("A", RC["A"])}, {cpt("B", RC["B"])} and {cpt("C", RC["C"])} are three corners of rectangle ABCD. Find the y-coordinate of D.', R(RC['C'][1]), strat='Draw a diagram',
  fig=f_grid([gpt(k_, *v_, cpt(k_, v_)) for k_, v_ in RC.items()], segs=[('A', 'B'), ('B', 'C')], sketch=True),
  h=f'D is below A, level with C: same x as A and same y as C, so its y-coordinate is {N(RC["C"][1])}')
pn = solve(Eq(4 * n + 2, 54), n)[0]
Q('L2', 'A tile pattern uses 6 tiles in the 1st step, 10 in the 2nd and 14 in the 3rd, going up by the same number each time. Which step uses 54 tiles?', pn, strat='Spot the structure',
  h=f'Up by 4 each step: t = 4n + 2. 4n + 2 = 54, so n = {N(pn)}')
Q('L2', 'The points (1, 4), (3, 10) and (5, 16) lie on a straight line. Find y when x = 9.', R(3 * 9 + 1), strat='Spot the structure',
  h='Each time x goes up by 2, y goes up by 6, so y goes up by 3 for each 1 in x: y = 3x + 1. When x = 9, y = 28.')
SQ = {'A': (4, 1), 'B': (7, 2), 'C': (6, 5), 'D': (3, 4)}
sx_ = [v_[0] for v_ in SQ.values()]; sy_ = [v_[1] for v_ in SQ.values()]
side2 = (SQ['B'][0] - SQ['A'][0]) ** 2 + (SQ['B'][1] - SQ['A'][1]) ** 2
Q('L3', f'A square has corners {cpt("A", SQ["A"])}, {cpt("B", SQ["B"])}, {cpt("C", SQ["C"])} and {cpt("D", SQ["D"])}. Find its area, in square units.', R(side2), unit_='units²', strat='Split into parts',
  fig=f_grid([gpt(k_, *v_, cpt(k_, v_)) for k_, v_ in SQ.items()], segs=[('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A')]),
  h=f'Draw the square around it from x = {min(sx_)} to {max(sx_)} and y = {min(sy_)} to {max(sy_)}: area {(max(sx_) - min(sx_)) ** 2}. Take away the 4 corner triangles, each ½ × 3 × 1 = 1.5: {(max(sx_) - min(sx_)) ** 2} − 6 = {side2}')
xe = solve(Eq(2 * x + 3, 5 * x - 9), x)[0]
Q('L3', 'For which value of x do the rules y = 2x + 3 and y = 5x − 9 give the same value of y?', xe, var='x', strat='Write an equation', h=f'2x + 3 = 5x − 9; 12 = 3x; x = {N(xe)}')
hc = solve(Eq(30 - R('2.5') * t, R('12.5')), t)[0]
Q('L3', 'A candle is 30 cm tall and burns down 2.5 cm every hour. After how many hours is it 12.5 cm tall?', hc, unit_='h', strat='Write an equation', h=f'30 − 2.5t = 12.5; 2.5t = 17.5; t = {N(hc)} hours')
Q('L3', 'The points (2, 7), (5, k) and (8, 19) lie on a straight line. Find k.', R(7 + 19, 2), var='k', strat='Spot the structure',
  h='x = 5 is halfway between 2 and 8, so k is halfway between 7 and 19: (7 + 19) ÷ 2 = 13')
sab = solve([Eq(a + b, 5), Eq(4 * a + b, 17)], [a, b])
Q('L3', 'A rule y = ax + b gives y = 5 when x = 1, and y = 17 when x = 4. Find y when x = 10.', sab[a] * 10 + sab[b], strat='Work step by step',
  h=f'From x = 1 to x = 4, y goes up 12, so a = 12 ÷ 3 = {N(sab[a])}; then 5 = {N(sab[a])} + b, so b = {N(sab[b])}. y = {N(sab[a])} × 10 + {N(sab[b])} = {N(sab[a] * 10 + sab[b])}')
fn = next(i for i in range(1, 100) if 4 * i + 3 > 200)
Q('L3', 'In the pattern 7, 11, 15, 19, …, what is the first term greater than 200?', R(4 * fn + 3), strat='Write an equation',
  h=f'The rule is 4n + 3. 4n + 3 > 200 gives n > 49.25, so n = {fn} and the term is 4 × {fn} + 3 = {4 * fn + 3}')

# ============================================================================ Unit 18 Probability
unit(18)
from itertools import product as iprod
card('🎲', 'Probability of an event', 'P(event) = favourable outcomes ÷ total outcomes (equally likely).',
     'Probability is a number from 0 (impossible) to 1 (certain). When all outcomes are equally likely, count the outcomes you want and divide by the number of outcomes.',
     f'Rolling an even number on a die: 3 of 6 outcomes, P = 3/6 = {N(R(3, 6), frac=True)}',
     'giving a probability greater than 1, or counting an outcome twice.')
card('🔄', 'Complementary events', 'P(not A) = 1 − P(A).',
     'An event and its complement (the event not happening) cover every outcome, so their probabilities add to 1.',
     f'P(rain) = 0.3, so P(no rain) = 1 − 0.3 = {N(1 - R("0.3"))}',
     'subtracting from 100 when the probability is a fraction or a decimal.')
card('📝', 'Listing outcomes', 'List every outcome in order, or use a table.',
     'For two steps (two coins, two dice) list the outcomes systematically or draw a table, so none is missed or counted twice.',
     f'Two coins: HH, HT, TH, TT. P(one head and one tail) = 2/4 = {N(R(2, 4), frac=True)}',
     'counting HT and TH as one outcome.')
card('🧪', 'Experimental probability', 'Relative frequency = number of times ÷ number of trials.',
     'From an experiment, the relative frequency estimates the probability. More trials give a better estimate.',
     f'18 heads in 50 tosses: 18/50 = {N(R(18, 50))}',
     'expecting exactly half heads in every experiment.')
die = range(1, 7)
Q('L1', 'A fair six-sided die is rolled. Find the probability of rolling a number greater than 4.', R(sum(1 for d_ in die if d_ > 4), 6), 'frac', h='5 and 6: 2 of the 6 outcomes, P = 2/6 = 1/3')
Q('L1', 'A bag holds 3 red, 5 blue and 2 green marbles. One marble is taken at random. Find the probability that it is blue.', R(5, 3 + 5 + 2), 'frac', h='5 blue of 10 marbles: 5/10 = 1/2')
Q('L1', 'The probability that it rains tomorrow is 0.35. Find the probability that it does not rain tomorrow.', 1 - R('0.35'), h='1 − 0.35 = 0.65')
WD = 'MATHEMATICS'
Q('L1', 'A letter is chosen at random from the word MATHEMATICS. Find the probability that it is the letter M.', R(WD.count('M'), len(WD)), 'frac', h='2 of the 11 letters are M: 2/11')
Q('L1', 'A spinner has 8 equal sectors numbered 1 to 8. Find the probability of spinning a multiple of 3.', R(sum(1 for i in range(1, 9) if i % 3 == 0), 8), 'frac', h='3 and 6: 2 of 8, P = 2/8 = 1/4')
Q('L1', 'Two coins are tossed. How many different outcomes are there?', R(len(list(iprod('HT', repeat=2)))), h='HH, HT, TH, TT: 4 outcomes')
TWR, TWC, TWN = ['Boys', 'Girls'], ['Sport', 'No sport'], [[8, 6], [10, 6]]  # students by gender and sport
TWT = [r_ + [sum(r_)] for r_ in TWN]; TWT.append([sum(r_[j] for r_ in TWT) for j in range(3)])
Q('L1', 'The two-way table shows the boys and girls in a class, by sport or no sport. A student is chosen at random. Find the probability that the student is a girl who plays a sport.', R(TWN[1][0], TWT[2][2]), 'frac',
  replaces='A card is chosen at random from cards numbered 1 to 20. Find the probability that its number is a multiple of 5.',
  fig=f_twoway(TWR, TWC, TWT), h=f'Girls who play a sport: {TWN[1][0]}, of {TWT[2][2]} students. P = {TWN[1][0]}/{TWT[2][2]} = {N(R(TWN[1][0], TWT[2][2]), frac=True)}')
Q('L1', 'A coin was tossed 50 times and landed heads 22 times. What is the experimental probability of heads?', R(22, 50), 'frac', h='22/50 = 11/25 = 0.44')
C2 = list(iprod('HT', repeat=2))
Q('L2', 'Two coins are tossed. Find the probability of getting exactly one head.', R(sum(1 for c_ in C2 if c_.count('H') == 1), len(C2)), 'frac', strat='List systematically', fig=f_tree(['HT', 'HT']),
  h='HH, HT, TH, TT: exactly one head in HT and TH, so P = 2/4 = 1/2')
D2_ = list(iprod(die, repeat=2))
Q('L2', 'Two fair dice are rolled and the two numbers are added. Find the probability that the total is 7.', R(sum(1 for p_, q_ in D2_ if p_ + q_ == 7), 36), 'frac', strat='List systematically',
  h='(1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1): 6 of 36, P = 1/6')
tb = solve(Eq((1 - R(3, 8)) * x, 15), x)[0]
Q('L2', 'A bag holds only red and blue counters. The probability of taking a red counter is 3/8. There are 15 blue counters. How many counters are in the bag?', tb, strat='Use the complement',
  h=f'P(blue) = 1 − 3/8 = 5/8, so 5/8 of the counters are 15 and the bag holds 15 ÷ 5/8 = {N(tb)}')
VN = dict(a=7, b=9, ab=4, out=5)  # netball only, tennis only, both, neither
Q('L2', 'The Venn diagram shows how many students in a class play netball and how many play tennis. A student is chosen at random. Find the probability that the student plays exactly one of netball and tennis.',
  R(VN['a'] + VN['b'], sum(VN.values())), 'frac', strat='Work step by step',
  replaces='A fair die is rolled. Find the probability of not rolling a 6.', fig=f_venn(['Netball', 'Tennis'], VN['a'], VN['b'], VN['ab'], VN['out']),
  h=f"Exactly one: netball only {VN['a']} + tennis only {VN['b']} = {VN['a'] + VN['b']}, of {sum(VN.values())} students. P = {N(R(VN['a'] + VN['b'], sum(VN.values())), frac=True)}")
WS = 'SEPTEMBER'
Q('L2', 'A letter is chosen at random from the word SEPTEMBER. Find the probability that it is the letter E.', R(WS.count('E'), len(WS)), 'frac', strat='List systematically',
  h='S, E, P, T, E, M, B, E, R: 3 of the 9 letters are E, P = 3/9 = 1/3')
Q('L2', 'A spinner landed on red 18 times in 60 spins. Using this result, how many times would you expect it to land on red in 200 spins?', R(18, 60) * 200, strat='Use a rate or ratio',
  h='18/60 = 0.3 of the spins; 0.3 × 200 = 60')
CD = list(iprod('HT', die))
Q('L2', 'A coin is tossed and a die is rolled. Find the probability of getting a head and an even number.', R(sum(1 for c_, d_ in CD if c_ == 'H' and d_ % 2 == 0), len(CD)), 'frac', strat='List systematically',
  h='12 outcomes (H1 … H6, T1 … T6); H2, H4, H6 are wanted: 3/12 = 1/4')
Q('L2', 'A game can be won, drawn or lost. The probability of a win is 0.45 and of a draw is 0.2. Find the probability of a loss.', 1 - R('0.45') - R('0.2'), strat='Use the complement',
  h='The three probabilities add to 1: 1 − 0.45 − 0.2 = 0.35')
C3 = list(iprod('HT', repeat=3))
Q('L3', 'Three coins are tossed. Find the probability of getting at least one head.', R(sum(1 for c_ in C3 if 'H' in c_), len(C3)), 'frac', strat='Count the opposite', fig=f_tree(['HT', 'HT', 'HT']),
  h='There are 8 outcomes; only TTT has no head. P = 1 − 1/8 = 7/8')
Q('L3', 'Two fair dice are rolled. Find the probability that the two numbers are different.', R(sum(1 for p_, q_ in D2_ if p_ != q_), 36), 'frac', strat='Use the complement',
  h='6 of the 36 outcomes are doubles, so P(different) = 1 − 6/36 = 30/36 = 5/6')
gm = solve(Eq(R(4) / (4 + x + 6), R(1, 5)), x)[0]
Q('L3', 'A bag holds 4 red marbles and some green ones. After 6 more green marbles are added, the probability of taking a red marble is 1/5. How many green marbles were in the bag at first?', gm, strat='Write an equation',
  h=f'4 red must be 1/5 of the marbles, so there are 20 marbles: 4 + g + 6 = 20, g = {N(gm)}')
Q('L3', 'Two fair dice are rolled and the two numbers are multiplied. Find the probability that the product is odd.', R(sum(1 for p_, q_ in D2_ if (p_ * q_) % 2), 36), 'frac', strat='Spot the structure',
  h='The product is odd only when both numbers are odd: 3 × 3 = 9 of 36 outcomes, P = 1/4')
tw = len([(p_, q_) for p_ in range(1, 5) for q_ in range(1, 5) if p_ != q_])
Q('L3', 'A 2-digit number is made using two different digits from 1, 2, 3 and 4. How many different numbers can be made?', R(tw), strat='List systematically',
  h='12, 13, 14, 21, 23, 24, 31, 32, 34, 41, 42, 43: 4 choices for the first digit and 3 for the second, 4 × 3 = 12')
Q('L3', 'A whole number from 1 to 50 is chosen at random. Find the probability that it is a perfect square.', R(sum(1 for i in range(1, 51) if int(i ** 0.5) ** 2 == i), 50), 'frac', strat='List systematically',
  h='1, 4, 9, 16, 25, 36, 49: 7 of the 50 numbers, P = 7/50')

# The "Deferred to Phase 2" table is hand-written in docs/s4-questions-review.md, above the generated part (Phase 2b-1).

# ============================================================================ checks
def num_back(s):
    t = s.replace(MINUS, '-').replace(' ', '')
    t = re.sub(r'^[a-z]=', '', t).replace('$', '')
    t = re.sub(r'(units²|units|km/h|m/s|cm²|m²|mm²|km²|cm³|m³|mL|cm|mm|km|kg|ha|°C|m|g|L|h)$', '', t)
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
        if kd == 'word': return s.strip().lower() in [z.lower() for z in [v] + e['accept']]
        mm_ = re.match(r'^(\d+) (\d+)/(\d+)$', s)
        if kd == 'frac' and e.get('mixed') and mm_:  # "1 1/2": whole number, a space, a proper fraction
            w_, p_, q_ = (int(z) for z in mm_.groups()); return p_ < q_ and w_ + R(p_, q_) == R(v)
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
        if kd == 'pi':
            t = re.sub(r'\s*(cm²|m²|cm³|m³|cm|m)$', '', s).replace(MINUS, '-').replace('pi', 'π')
            t = re.sub(r'(^|[-+])π', r'\g<1>1π', t).replace('π', '*pi')
            return expand(parse_expr(t, local_dict={'pi': pi}) - v) == 0
        if kd == 'round':
            return num_back(s) == R(rnd(v, e['dp'])) and (s != e['a'] or len((s.split('.') + [''])[1]) == e['dp'])
        if kd == 'ratio':
            parts = [int(z) for z in s.replace(' ', '').split(':')]
            from math import gcd
            g = 0
            for z in parts: g = gcd(g, z)
            return parts == [int(z) for z in v] and g == 1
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

SOLID_KEYS = ('a', 'w', 'd', 'h', 'r', 'b', 'c', 'len', 's')
def fig_labels(f):
    """The labels a figure prints that must be copied from the question text (the answer is never one of them)."""
    if not f: return []
    if f['t'] in ('stemleaf', 'freqtable', 'dotplot', 'line', 'tree', 'column', 'sector', 'twoway', 'venn'): return []
    if f['t'] in ('polygon', 'rectilinear'):
        return [str(z) for z in (f.get('sides') or []) + (f.get('angles') or []) + [d_[2] for d_ in f.get('diags', []) if len(d_) > 2] if z]
    if f['t'] == 'parallel': return [str(z) for z in f['angles'].values()]
    if f['t'] == 'angpoint': return [str(z) for z in f['labels'] if z]
    if f['t'] == 'circle':
        L_ = lambda z: z if isinstance(z, list) else ([z] if z else [])
        return [str(o['l']) for k_ in ('radius', 'diameter', 'chord', 'sector', 'arc') for o in L_(f.get(k_)) if o.get('l')]
    if f['t'] in ('rtri', 'solid', 'comp'): return [f[k_]['l'] for k_ in SOLID_KEYS + ('A', 'T') if isinstance(f.get(k_), dict) and f[k_].get('l')]
    if f['t'] == 'grid': return [p_['l'] for p_ in f.get('pts', []) if p_.get('l')]
    ls = [o['l'] for grp in ('sides', 'angs') for o in (f.get(grp) or {}).values() if o.get('l')]
    ls += [pp['l'] for pp in f.get('parts', [])]
    if f.get('height', {}).get('l'): ls.append(f['height']['l'])
    return ls
def fig_names(f):
    """Category names a data figure prints (copied from the question, case aside); headings "Total" and tree outcomes aside."""
    if not f: return []
    if f['t'] in ('column', 'sector'): return list(f['cats'])
    if f['t'] == 'twoway': return [z for z in f['rows'] + f['cols'] if z != 'Total']
    if f['t'] == 'venn': return list(f['sets'])
    return []
def fig_data(f):
    """The numbers a REQUIRED data figure holds (the question text must not repeat them)."""
    if f['t'] == 'dotplot': return [R(k_) for k_ in f['counts']] + [R(v_) for v_ in f['counts'].values()]
    if f['t'] == 'column': return [R(v_) for v_ in f['vals']]
    if f['t'] == 'line': return [R(z) for p_ in f['series'][0]['pts'] for z in p_ if z]
    if f['t'] == 'twoway': return [R(c_) for r_ in f['cells'] for c_ in r_ if c_ != '?']
    if f['t'] == 'venn': return [R(v_) for v_ in f['n'].values()] + [R(f['total'])]
    return []
def fig_text(f):
    if not f: return ''
    if f['t'] == 'stemleaf': return ' '.join(' '.join(r_) for r_ in f['rows']) + ' ' + f.get('key', '')
    if f['t'] == 'freqtable': return ' '.join(map(str, f['head'])) + ' ' + ' '.join(str(c_) for r_ in f['rows'] for c_ in r_)
    return ' '.join(fig_labels(f))
nums_in = lambda s: [R(z) for z in re.findall(r'\d+(?:\.\d+)?', str(s).replace(MINUS, '-'))]
squash = lambda s: re.sub(r'\s+', '', s)

def item(e):
    o = {'s': e['s'], 'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'h': e['h']}
    if e.get('idq'): o['idq'] = e['idq']
    if e.get('mixed'): o['mixed'] = True
    if e.get('simplest'): o['simplest'] = True
    if e.get('form'): o['form'] = e.get('form')
    if e['kind'] == 'word': o['kind'] = 'word'; o['accept'] = [e['a']] + e['alts']
    if e['strategy']: o['strategy'] = e['strategy']
    if e['fig']: o['fig'] = e['fig']
    return o

# ---- s4-summary-cards: tests/s4-cards.jsonl is the approved text and figures of 55 Summary cards (52 improved, 3 new). A line replaces the
# card() with the same unit and title above; a line with "isNew" is added after the last card of its unit.
def put_cards(path=os.path.join(ROOT, 'tests', 's4-cards.jsonl')):
    lines = [json.loads(l_) for l_ in open(path, encoding='utf-8').read().strip().split('\n')]
    for d in lines:
        cs = UNITS[d['unit'] - 1]['concepts']; at = [i for i, c_ in enumerate(cs) if c_['title'] == d['title']]
        assert len(at) == (0 if d.get('isNew') else 1), ('one card for each line of s4-cards.jsonl', d['unit'], d['title'])
        new = {k_: d[k_] for k_ in ('icon', 'title', 'summary', 'detail', 'figs') if k_ in d}
        if at: cs[at[0]] = new
        else: cs.append(new)
    assert len(lines) == 55 and sum(len(u['concepts']) for u in UNITS) == 75, 's4-cards.jsonl: 55 lines, 75 cards in all'
put_cards()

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

S4LINK_RE = re.compile(r'const S4_LINK=\{[^\n]*\};')
def s4link_js(units=None, link_map=None):
    """The line --write puts in index.html: Year 9 chapter -> s4 units, and the title of every unit it names."""
    units = units or UNITS; link_map = Y9_TO_S4 if link_map is None else link_map
    used = sorted({u_ for us in link_map.values() for u_ in us}); t_ = {u['id']: u['title'] for u in units}
    return ('const S4_LINK={map:' + json.dumps({str(c_): us for c_, us in sorted(link_map.items())}, separators=(',', ':'))
            + ',titles:' + json.dumps({str(u_): t_.get(u_, '') for u_ in used}, ensure_ascii=False, separators=(',', ':')) + '};')

MARKER = '<!-- generated by tests/sympy_s4_bank.py --write: everything below this line -->'
def esc_md(s): return str(s).replace('|', '\\|').replace('\n', ' ')
def old_id(e): return 's4-' + hash_id('s4|' + e['replaces']) if e.get('replaces') else qid(e)
def atype(e):
    if e['kind'] == 'word': return 'word (`kind: "word"`, accept list)'
    if e['mixed']: return 'mixed number (`mixed: true`' + (', `form: "mixed"`' if e.get('form') == 'mixed' else '') + ')'
    if e['simplest']: return 'fraction, simplest form (`simplest: true`' + (', `form: "fraction"`' if e.get('form') == 'fraction' else '') + ')'
    if e.get('form') == 'fraction': return 'fraction (`form: "fraction"`)'
    return {'frac': 'fraction', 'deg': 'number (degrees)', 'pct': 'number (per cent)', 'pi': 'exact, in terms of π', 'round': 'rounded'}.get(e['kind'], 'number')
def phase2c_part():
    ch = [e for e in BANK if e['c2']]
    md = ['## Phase 2c changes', '',
          f'{len(ch)} questions changed in Phase 2c: new figures (the Phase 2b types) and new answer types. A reworded question keeps',
          'its ID (its old text is kept as `idq`); a question replaced by a different one has a new ID (old → new). The figure',
          'need is R (REQUIRED: the data are only in the figure, and the words do not repeat them) or H (HELPFUL).', '',
          '| Per unit | ' + ' | '.join(f'Unit {u_}' for u_ in sorted({e['unit'] for e in ch})) + ' |',
          '|---|' + '---|' * len({e['unit'] for e in ch}),
          '| Changed | ' + ' | '.join(str(sum(1 for e in ch if e['unit'] == u_)) for u_ in sorted({e['unit'] for e in ch})) + ' |', '',
          '| ID | Unit, level | Old text | New text | Answer | Alts | Answer type | Figure |', '|---|---|---|---|---|---|---|---|']
    for e in ch:
        i_ = f"`{old_id(e)}` → `{qid(e)}`" if e.get('replaces') else f"`{qid(e)}`"
        old_ = e.get('replaces') or e.get('idq') or '(unchanged)'
        fg = (e['fig']['t'] + ' ' + e['fig']['need']) if e['fig'] else ''
        md.append(f"| {i_} | {e['unit']} {e['s']} | {esc_md(old_)} | {esc_md(e['q'])} | {esc_md(e['a'])} | {esc_md(', '.join(e['alts']))} | {atype(e)} | {fg} |")
    return md + ['']
def review_part():
    md = [MARKER, ''] + phase2c_part() + ['## Questions', '',
          f'{len(BANK)} questions in {len(UNITS)} units (8 L1, 8 L2, 6 L3 each): units 1–10 Year 7, units 11–18 Year 8. Every answer and alt below was computed with sympy from the',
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
    tt = {u['id']: u['title'] for u in UNITS}
    md += ['## Year 9 chapter → s4 units (the study plan link, decision 7)', '',
           'For a chapter rated Weak or Developing in the latest ability test, the study plan shows one "Practise in Years 7–8"',
           'button per unit below. The same data is `S4_LINK` in `index.html` (written by `--write`). Chapters 10 and 20 are',
           'review chapters and have no ability test rating.', '', '| Year 9 chapter | s4 units |', '|---|---|']
    md += [f'| {c_} | ' + '; '.join(f'Unit {u_} {tt[u_]}' for u_ in us) + ' |' for c_, us in sorted(Y9_TO_S4.items())]
    return '\n'.join(md) + '\n'

# What students type, per question type: (start of the question, form, accepted?). The forms of the PR #22 follow-up,
# Phase 2c: the answer types of docs/marking-2a.md (True = right, False = not right, 'simplest' = the "simplest form"
# reply, 'fraction' = "Give it as a fraction.", 'mixed' = "Give it as a mixed number."; the replies are not right and not
# a mistake).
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
    ('Work out 2/3 ÷ 4/9.', '3/2', 'mixed'), ('Work out 2/3 ÷ 4/9.', '1.5', 'mixed'), ('Work out 2/3 ÷ 4/9.', '1 1/2', True),
    ('Expand 4(x + 6).', '4(x+6)', False),
    # Phase 1b: π, rounding, ratios and probability (docs/s4-questions-review.md, inventory)
    ('A circle has a radius of 5 cm. Find its circumference', '10π', True), ('A circle has a radius of 5 cm. Find its circumference', '10pi', True),
    ('A circle has a radius of 5 cm. Find its circumference', '10 π cm', True), ('A circle has a radius of 5 cm. Find its circumference', '31.4', False),
    ('A circle with a radius of 5 cm is cut out', '100−25π', True), ('A circle with a radius of 5 cm is cut out', '100-25pi', True),
    ('A circle with a radius of 5 cm is cut out', '-25π+100', True), ('A circle with a radius of 5 cm is cut out', '75π', False),
    ('A circular garden bed', '31.4', True), ('A circular garden bed', '31.4 m', True), ('A circular garden bed', '31.42', False),
    ('A circular garden bed', '31.40', False), ('A circular garden bed', '31.3', False), ('A circular garden bed', '10π', False),
    ('A running track', '388', True), ('A running track', '388.5', False),
    ('Simplify the ratio 18 : 24.', '3:4', True), ('Simplify the ratio 18 : 24.', '3 : 4', True), ('Simplify the ratio 18 : 24.', '4:3', False),
    ('Simplify the ratio 18 : 24.', '6:8', False), ('Simplify the ratio 18 : 24.', '3/4', False),
    ('A spinner has 8 equal sectors', '0.25', True), ('A spinner has 8 equal sectors', '1/4', True), ('A spinner has 8 equal sectors', '2/8', True),
    ('A spinner has 8 equal sectors', '25%', False), ('A fair six-sided die is rolled. Find the probability of rolling a number greater', '0.33', True),
    ('A fair six-sided die is rolled. Find the probability of rolling a number greater', '0.3', False),    # Phase 2a: accepted by the marking itself (docs/marking-2a.md), no alt needed
    ('Write 72 as a product', '2^3 3^2', True), ('Write 72 as a product', '3²2³', True), ('Write 72 as a product', '2^33^2', False),
    ('A circle has a radius of 5 cm. Find its circumference', '10×π', True), ('A circle has a radius of 5 cm. Find its circumference', 'π10', True),
    ('A shape is a rectangle 10 cm long and 6 cm wide', '60+9π/2', True), ('A shape is a rectangle 10 cm long and 6 cm wide', '9π/2+60', True),
    ('A shape is a rectangle 10 cm long and 6 cm wide', '60+9π', False),
    # Phase 2c: mixed numbers (mixed: true)
    ('Work out 2/3 ÷ 4/9.', '1½', True), ('Work out 2/3 ÷ 4/9.', '2 1/2', False), ('Work out 2/3 ÷ 4/9.', '11/2', False),
    ('Work out 2/3 ÷ 4/9.', '1 2/4', True), ('Work out 2/3 ÷ 4/9.', '6/4', 'mixed'), ('Work out 2/3 ÷ 4/9.', '2/3', False),  # mixed: true does not ask for simplest form (docs/marking-2a.md); form "mixed": an improper fraction gets the reply
    ('Work out 2/3 ÷ 4/9.', '1 and 1/2', True), ('Work out 2/3 ÷ 4/9.', '1.6', False),
    # Phase 2c: simplest form (simplest: true): the right value not simplified gets the nudge; a decimal is still right
    ('Work out 3/4 × 8/9.', '2/3', True), ('Work out 3/4 × 8/9.', '24/36', 'simplest'), ('Work out 3/4 × 8/9.', '6/9', 'simplest'),
    ('Work out 3/4 × 8/9.', '3/2', False), ('Write 0.45 as a fraction', '9/20', True), ('Write 0.45 as a fraction', '45/100', 'simplest'),
    ('Write 0.45 as a fraction', '0.45', 'fraction'), ('Write 45% as a fraction', '0.45', 'fraction'), ('Write 45% as a fraction', '9/20', True),
    ('Work out 1/2 + 2/3 × 3/8.', '0.75', 'fraction'), ('Work out 1/2 + 2/3 × 3/8.', '3/4', True), ('Work out 1/2 + 2/3 × 3/8.', '0.7', False),
    ('A recipe needs 3/4 of a cup', '0.5', 'fraction'), ('A recipe needs 3/4 of a cup', '1/2', True), ('Write 45% as a fraction', '45/100', 'simplest'),
    ('Write 45% as a fraction', '20/9', False), ('What fraction of an hour is 25 minutes?', '5/12', True),
    ('What fraction of an hour is 25 minutes?', '25/60', 'simplest'), ('What fraction of an hour is 25 minutes?', '10/24', 'simplest'),
    ('Write 0.636363…', '7/11', True), ('Write 0.636363…', '63/99', 'simplest'), ('Write 0.2333…', '7/30', True), ('Write 0.2333…', '21/90', 'simplest'),
    # Phase 2c: word answers (kind: "word"): case, spaces and a full stop ignored; a misspelling or another type is wrong
    ('A triangle has angles of 50°', 'isosceles', True), ('A triangle has angles of 50°', 'Isosceles', True),
    ('A triangle has angles of 50°', 'isosceles triangle', True), ('A triangle has angles of 50°', 'ISOSCELES.', True),
    ('A triangle has angles of 50°', 'isoceles', False), ('A triangle has angles of 50°', 'scalene', False), ('A triangle has angles of 50°', 'equilateral', False),
    ('A quadrilateral has four equal sides', 'rhombus', True), ('A quadrilateral has four equal sides', 'Rhombus', True), ('A quadrilateral has four equal sides', 'a rhombus', True),
    ('A quadrilateral has four equal sides', 'square', False), ('A quadrilateral has four equal sides', 'parallelogram', False), ('A quadrilateral has four equal sides', 'rhombas', False),
    ('The eye colour of each student', 'categorical', True), ('The eye colour of each student', 'Categorical data', True),
    ('The eye colour of each student', 'numerical', False), ('The eye colour of each student', 'catagorical', False),
    ('The mass of a parcel is measured.', 'continuous', True), ('The mass of a parcel is measured.', 'Continuous data', True),
    ('The mass of a parcel is measured.', 'discrete', False), ('The mass of a parcel is measured.', 'continous', False),
    ('The number of cars in a car park', 'discrete numerical', True), ('The number of cars in a car park', 'Discrete', True),
    ('The number of cars in a car park', 'numerical discrete', True), ('The number of cars in a car park', 'discreet', False),
    ('The number of cars in a car park', 'continuous numerical', False), ('The number of cars in a car park', 'categorical', False),
]
NODE_FORMS = r"""
const fs=require('fs');const h=fs.readFileSync(process.argv[1],'utf8');const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/,'');
const A=new Function('document','localStorage','firebase','console',code+';return{markAnswer};')({getElementById:()=>null},{getItem:()=>null,setItem(){}},undefined,{warn(){},error(){},log(){}});
process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(x=>A.markAnswer(x.f,x.q))));"""

NODE_MARK = r"""
const fs=require('fs');const h=fs.readFileSync(process.argv[1],'utf8');const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/,'');
const A=new Function('document','localStorage','firebase','console',code+';return{isCorrect,normalise,singleNumber};')({getElementById:()=>null},{getItem:()=>null,setItem(){}},undefined,{warn(){},error(){},log(){}});
const qs=JSON.parse(fs.readFileSync(0,'utf8'));const out=qs.map(q=>({a:A.isCorrect(q.a,q),alts:q.alts.map(z=>A.isCorrect(z,q)),w:q.w.map(z=>A.isCorrect(z,q))}));
const col=[];const groups={};qs.forEach((q,i)=>(groups[q.unit+q.s]=groups[q.unit+q.s]||[]).push(i));
for(const g of Object.values(groups))for(const i of g)for(const j of g){if(i===j)continue;const q=qs[i],o=qs[j];if(!A.isCorrect(o.a,q))continue;
  const same=[q.a,...q.alts].some(z=>A.normalise(z)===A.normalise(o.a)||(A.singleNumber(z)!==null&&A.singleNumber(z)===A.singleNumber(o.a)));if(!same)col.push(`unit ${q.unit} ${q.s}: "${o.a}" accepted for "${q.a}"`);}
process.stdout.write(JSON.stringify({out,col}));"""

MARK_HTML = [HTML]  # the page whose isCorrect marks the answers (the page under test)
def run_checks(bank, units, content_text, html_text, doc_text, quiet=False, link_map=None):
    """Every named check -> list of (name, ok, detail)."""
    res = []; link_map = Y9_TO_S4 if link_map is None else link_map
    def chk(name, okv, detail=''): res.append((name, bool(okv), detail))
    by = {}
    for e in bank: by.setdefault(e['unit'], {}).setdefault(e['s'], []).append(e)
    chk(f'counts: {N_UNITS} units × (8 L1 + 8 L2 + 6 L3) = {N_Q} questions', len(bank) == N_Q and len(units) == N_UNITS and all(len(by.get(u['id'], {}).get(l_, [])) == c_ for u in units for l_, c_ in LEVELS.items()),
        json.dumps({u['id']: {l_: len(by.get(u['id'], {}).get(l_, [])) for l_ in LEVELS} for u in units}))
    chk('units: the 10 Year 7 units then the 8 Year 8 units, in order, with their outcomes and years',
        [(u['id'], u['title'], u['outcome'], u['year']) for u in units] == [(i_ + 1, t_, o_, y_) for i_, (t_, o_, _, y_) in enumerate(UNITS_SPEC)]
        and [u['year'] for u in units] == [7] * 10 + [8] * 8)
    bad = [f"{e['unit']} {e['s']} {e['q'][:50]}: {z}" for e in bank for z in [e['a']] + e['alts'] if not same_value(e, z)]
    chk('sympy: every answer and alt parses back to the computed value', not bad, '; '.join(bad[:5]))
    chk('every question has a hint', all(str(e['h']).strip() for e in bank), '; '.join(e['q'][:40] for e in bank if not str(e['h']).strip()))
    chk('strategy tags: every L2 and L3 question has one from the 16 tags; L1 has none', all((e['strategy'] in STRATEGIES) if e['s'] != 'L1' else e['strategy'] is None for e in bank))
    chk('Summary cards: 3 or 4 per unit, each with the idea, a worked example and a common mistake',
        all(3 <= len(u['concepts']) <= 5 and all('<p>' in c_['detail'] and 'class="worked"' in c_['detail'] and re.search(r'class="tip">[^<]{10,}', c_['detail']) and 'Common mistake' not in c_['detail'] for c_ in u['concepts']) for u in units))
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
    # Phase 2c: category names copied from the question; a REQUIRED data figure holds data the words do not repeat;
    # every other new figure is HELPFUL (the words give every number)
    gbad = []
    for e in bank:
        f = e['fig']
        if not f or f['t'] not in FIG2B: continue
        for nm_ in fig_names(f):
            if nm_.lower() not in e['q'].lower(): gbad.append(f"{qid(e)} name {nm_} not in the question")
        if f['need'] == 'R':
            rep_ = [z for z in fig_data(f) if z in nums_in(e['q'])]
            if not fig_data(f) or rep_: gbad.append(f"{qid(e)} REQUIRED but the words repeat its data ({', '.join(N(z) for z in rep_)})")
        elif f['t'] in ('dotplot', 'column', 'line', 'twoway', 'venn'): gbad.append(f"{qid(e)} a data figure that holds the data must be REQUIRED")
    chk('figures (Phase 2c): names copied from the question; a REQUIRED data figure holds data the words do not repeat; other new figures HELPFUL', not gbad, '; '.join(gbad[:5]))
    wbad = [qid(e) for e in bank if e['kind'] == 'word' and not (e['w'] and len(e['alts']) >= 1)]
    mbad = [qid(e) for e in bank if (e['mixed'] or e['simplest']) and e['kind'] != 'frac']
    chk('answer types (Phase 2c): every word answer has other correct forms and typical wrong forms; mixed and simplest only on fraction answers', not wbad and not mbad, '; '.join(wbad + mbad))
    fbad = [qid(e) for e in bank if ('as a fraction' in e['q']) != (e.get('form') == 'fraction')]
    fbad += [f"{qid(e)} decimal alt {z}" for e in bank if e.get('form') for z in e['alts'] if re.fullmatch(r'-?\d*\.\d+', z)]
    fbad += [f"{qid(e)} form mixed: alt {z}" for e in bank if e.get('form') == 'mixed' for z in e['alts'] if re.fullmatch(r'-?\d+/\d+', z)]
    fbad += [qid(e) for e in bank if e.get('form') == 'mixed' and not e['mixed']]
    chk('answer types (PR #28 review): form "fraction" exactly on the questions that say "as a fraction", none with a decimal alt; form "mixed" only with mixed: true, with no improper fraction or decimal alt',
        not fbad and sum(e.get('form') == 'fraction' for e in bank) >= 5 and any(e.get('form') == 'mixed' for e in bank), '; '.join(fbad[:6]))
    sbad = [qid(e) for e in bank if e['kind'] == 'frac' and ('simplest form' in e['q']) != bool(e['simplest'])]
    chk('answer types (Phase 2c): simplest: true exactly on the fraction questions that say "simplest form"', not sbad, '; '.join(sbad))
    # IDs: a reworded question keeps the ID of its old text; a replaced one gets a new ID (listed in the Phase 2c section)
    ibad = [qid(e) for e in bank if e.get('replaces') and e.get('idq')]
    chk('IDs (Phase 2c): a reworded question keeps its old ID (idq), a replaced one has a new ID, never both', not ibad, '; '.join(ibad))
    payload = json.dumps([dict(item(e), unit=e['unit'], w=e['w']) for e in bank], ensure_ascii=False)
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
    big = [e['q'][:50] for e in bank if 'Give your answer as a fraction' in e['q'] and e['kind'] not in ('pi', 'ratio') and R(e['val']) > 1]
    chk('wording: no question with an answer greater than 1 asks for "a fraction" (it asks for "an improper fraction or a decimal")', not big, '; '.join(big))
    PREC = {0: r'to the nearest (whole number|metre|millilitre|centimetre|degree)', 1: r'correct to 1 decimal place', 2: r'correct to 2 decimal places'}
    rb = [e['q'][:50] for e in bank if e['kind'] == 'round' and not (re.search(PREC[e['dp']], e['q']) and len(re.findall(r'decimal place|nearest', e['q'])) == 1)]
    rb += [e['q'][:50] for e in bank if e['kind'] != 'round' and re.search(r'd\.p|decimal place|nearest|correct to|\bround|approx|s\.f|significant', e['q'], re.I)]
    chk('wording: every rounded answer\'s question states its precision once (and only those questions ask for rounding)', not rb, '; '.join(rb))
    d314 = [e['q'][:50] for e in bank if e['kind'] == 'round' and e['val'].has(pi) and 'π key' not in e['q'] and rnd(e['val'].subs(pi, R('3.14')), e['dp']) != rnd(e['val'], e['dp'])]
    chk('wording: a rounded answer with π is the same with π = 3.14, or the question says to use the π key', not d314, '; '.join(d314))
    pb = [e['q'][:50] for e in bank if (e['kind'] == 'pi') != ('in terms of π' in e['q'])]
    chk('wording: every answer exact in π says "in terms of π" (and no other question does)', not pb, '; '.join(pb))
    ids_u = {u['id'] for u in units}
    mbad = [f'Ch {c_} → {u_}' for c_, us in link_map.items() for u_ in us if u_ not in ids_u]
    chk('map: every Year 9 chapter but 10 and 20 maps to s4 units, and only to units that exist',
        sorted(link_map) == [c_ for c_ in range(1, 20) if c_ != 10] and all(link_map[c_] for c_ in link_map) and not mbad, '; '.join(mbad))
    lm = S4LINK_RE.search(html_text)
    chk('index.html: S4_LINK (the map and the unit titles) equals the --write output', bool(lm) and lm.group(0) == s4link_js(units, link_map), 'no S4_LINK line' if not lm else '')
    rows, miss = [], []
    for start, form, want in STUDENT_FORMS:
        hit = [e for e in bank if e['q'].startswith(start)]
        if len(hit) != 1: miss.append(start); continue
        rows.append((hit[0], form, want))
    pf_ = subprocess.run(['node', '-e', NODE_FORMS, MARK_HTML[0]], input=json.dumps([{'f': f_, 'q': item(e)} for e, f_, _ in rows], ensure_ascii=False),
                         capture_output=True, text=True, encoding='utf-8')
    try: got = json.loads(pf_.stdout)
    except Exception: got = None
    # want: True = right, False = not right, 'simplest', 'fraction' or 'mixed' = that reply (not right, not a mistake)
    exp_ = lambda want: 'right' if want is True else want
    bad = [] if got is None else [f"{e['q'][:30]}: {f_} -> {g_}, expected {exp_(want) if want is not False else 'not right'}" for (e, f_, want), g_ in zip(rows, got)
                                  if (g_ == 'right') != (want is True) or (isinstance(want, str) and g_ != want)]
    chk(f'student forms: {len(STUDENT_FORMS)} typed forms marked as expected by the app (other factor and letter orders, brackets, 10π, 10×π, 9π/2, 31.4, 3 : 4, 0.25 and 1/4 accepted; 31.42, 4:3 rejected; Phase 2c: "1 1/2" and "1½" right for a mixed number, "3/2" and "1.5" get the mixed-number reply; "0.45" and "0.75" get the fraction reply; "24/36" gets the simplest-form reply; "Isosceles" and "isosceles triangle" right, "isoceles" wrong)',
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
        bad = [r_ for r_ in pre[:10] if not r_[1]] + [r_ for r_ in pre if r_[0].startswith(('wording', 'map:', 'marking', 'cross-check', 'figures')) and not r_[1]]
        for r_ in bad: print('FAIL', r_[0], r_[2])
        if bad: sys.exit('not written: fix the problems first')
        text = content_js(); os.makedirs(os.path.dirname(CONTENT), exist_ok=True)
        open(CONTENT, 'w', encoding='utf-8', newline='\n').write(text)
        h_ = open(HTML, encoding='utf-8', newline='').read(); new, k_ = S4_RE.subn(lambda m_: m_.group(1) + version_of(text) + m_.group(3), h_, count=1)
        if k_ != 1: sys.exit('index.html has no s4 COURSES entry with a version')
        new, k_ = S4LINK_RE.subn(lambda m_: s4link_js(), new, count=1)
        if k_ != 1: sys.exit('index.html has no S4_LINK line')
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
        out = mut(B, U); ct, ht = out[:2]; lmap = out[2] if len(out) > 2 else None
        return {r_[0]: r_[1] for r_ in run_checks(B, U, ct if ct is not None else content_text, ht if ht is not None else html_text, doc_text, link_map=lmap)}
    def wrong_answer(B, U): e = B[0]; e['a'] = numstr(R(e['val']) + 1); return None, None
    def missing_hint(B, U): B[5]['h'] = ''; return None, None
    def level_count(B, U): e = next(z for z in B if z['s'] == 'L1'); B.remove(e); [u['questionPool'].remove(e) for u in U if e in u['questionPool']]; return None, None
    def stale_version(B, U): return content_text + '// changed\n', None
    def no_extra(B, U):
        for e in B: e['alts'] = [z for z in e['alts'] if z not in e['extra']]; e['extra'] = []
        return None, None
    def map_missing(B, U): m_ = {c_: list(us) for c_, us in Y9_TO_S4.items()}; m_[9] = [14, 19]; return None, None, m_
    MAPNAME = next(r_[0] for r_ in results if r_[0].startswith('map:'))
    FAULTS = [('a wrong answer', wrong_answer, 'sympy: every answer and alt parses back to the computed value'),
              ('a missing hint', missing_hint, 'every question has a hint'),
              ('a wrong level count', level_count, f'counts: {N_UNITS} units × (8 L1 + 8 L2 + 6 L3) = {N_Q} questions'),
              ('a map entry pointing at a missing unit (Ch 9 → Unit 19)', map_missing, MAPNAME),
              ('a stale version', stale_version, 'index.html: the s4 version in COURSES = sha256(content/s4.js)[:10]'),
              ('the added alts removed', no_extra, next(r_[0] for r_ in results if r_[0].startswith('student forms')))]
    fres = []
    for name, mut, expect in FAULTS:
        got = faulty(mut); okv = got.get(expect) is False
        fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught ("{expect}" fails)')
    passed = sum(1 for r_ in results if r_[1]) + sum(fres); total = len(results) + len(fres)
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
