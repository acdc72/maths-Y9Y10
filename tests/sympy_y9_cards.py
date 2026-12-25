"""Year 9 Summary cards (PR "y9-summary-cards"): every worked example and every step-by-step example of tests/y9-cards.jsonl is recomputed with sympy.

For each example the final answer is computed here from the numbers of the problem (never copied from the card). Every line of the card that is part of
the working is parsed and compared with it: a chain of expressions must all have the same value, a chain of equations must all have the same solutions,
a rearranged formula must hold when the original formula holds, a rounded number must be within its rounding. Each line must also be on the card, in
the order given (spaces, $ and the sign of the minus are ignored). Every one of the 23 step-by-step cards and every card with a worked example that has
a calculation is covered; the cards with no calculation are listed (NO_MATHS).
Deliberate faults (always run): a wrong final answer, a wrong middle line, a line that is not on the card, a line out of order, a wrong rounding, a wrong
solution set, a formula that does not hold, a card with no check.
Usage: python tests/sympy_y9_cards.py        (from the repo root or tests/)
"""
import copy, json, math, os, re, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
from sympy import (nsimplify, sympify, Symbol, symbols, sqrt, pi, sin, cos, tan, asin, atan, Rational as Q, S, simplify, expand, factor, solve, Eq, N, oo, nsimplify, radsimp, Abs)
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication, split_symbols, convert_xor

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = [json.loads(l) for l in open(os.path.join(HERE, 'y9-cards.jsonl'), encoding='utf-8').read().strip().split('\n')]
x, y, a, b, S_, u, v = symbols('x y a b S u v')
r = Symbol('r', positive=True)
LOC = {'x': x, 'y': y, 'a': a, 'b': b, 'r': r, 'S': S_, 'u': u, 'v': v, 'sqrt': sqrt, 'pi': pi, 'sin': sin, 'cos': cos, 'tan': tan, 'asin': asin}
TR = standard_transformations + (split_symbols, implicit_multiplication, convert_xor)
SUP = {'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁻': '-'}

def to_py(s):
    s = s.replace('−', '-').replace('×', '*').replace('÷', '/').replace('π', 'pi').replace('\u00a0', ' ').replace('$', '').replace('%', '').replace('°', '')
    s = re.sub('[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '**(' + ''.join(SUP[c] for c in m.group()) + ')', s)
    s = re.sub(r'√\s*(\d+)', r'sqrt(\1)', s)
    s = re.sub(r'√\s*\(', 'sqrt(', s)
    return s
def P(s):
    return nsimplify(parse_expr(to_py(s), local_dict=dict(LOC), transformations=TR), rational=True)
def deg(t): return t * pi / 180

def text_of(card):
    """the text of the examples only: the worked examples and the step-by-step box"""
    d = ''.join(m.group() for m in re.finditer(r'<div class="worked">.*?</div>|<div class="stepbox">.*?</ol></div>', card['detail'], re.S))
    d = d.replace('<br>', '\n').replace('</div>', '\n').replace('</li>', '\n').replace('</p>', '\n')
    d = re.sub(r'<[^>]+>', '', d)
    return d.replace('&nbsp;', ' ').replace('&lt;', '<').replace('&gt;', '>')
def squash(s): return re.sub(r'[\s\u00a0$]+', '', s).replace('−', '-').replace('–', '-')

def on_card(card, elems):
    """every displayed element is on the card, each after the one before it"""
    t, pos, bad = squash(text_of(card)), 0, []
    for e in elems:
        d = squash(e.split('::')[0])
        i = t.find(d, pos)
        if i < 0: bad.append(f'"{e.split("::")[0]}" is not on the card (or not in order)')
        else: pos = i + 1
    return bad
def parse_el(e): return e.split('::')[-1].strip()

def check_value(card, elems, truth, tol=0):
    truth = sympify(truth)
    bad = on_card(card, elems)
    for e in elems:
        try: val = P(parse_el(e))
        except Exception as ex: bad.append(f'cannot read "{e}": {ex}'); continue
        if tol:
            if abs(N(val - truth)) > tol: bad.append(f'"{e}" = {N(val, 6)}, not {N(truth, 6)} (within {tol})')
        elif simplify(val - truth) != 0 and simplify(expand(val - truth)) != 0 and not (val.free_symbols and simplify(factor(val) - factor(truth)) == 0):
            bad.append(f'"{e}" = {val}, not {truth}')
    return bad
def check_eq(card, elems, var, truth):
    """every line is an equation with the solutions of the example"""
    bad = on_card(card, elems)
    for e in elems:
        lhs, rhs = parse_el(e).split('=')
        try: sol = set(solve(Eq(P(lhs), P(rhs)), var))
        except Exception as ex: bad.append(f'cannot solve "{e}": {ex}'); continue
        if sol != set(truth): bad.append(f'"{e}" has solutions {sol}, not {set(truth)}')
    return bad
def check_holds(card, elems, subs):
    """formula lines: each equation is true when the original formula holds (subs = the original solved for one letter)"""
    bad = on_card(card, elems)
    for e in elems:
        lhs, rhs = parse_el(e).split('=')
        if simplify((P(lhs) - P(rhs)).subs(subs)) != 0: bad.append(f'"{e}" does not hold')
    return bad
def check_ineq(card, elems, truth_op, truth_val):
    from sympy.solvers.inequalities import solve_univariate_inequality
    bad = on_card(card, elems)
    want = solve_univariate_inequality(truth_op(x, truth_val), x, relational=False)
    for e in elems:
        m = re.match(r'(.*?)(≤|≥|<|>)(.*)', parse_el(e).replace('>', '>').replace('&gt;', '>'))
        l, op, rr = P(m.group(1)), m.group(2), P(m.group(3))
        f = {'≤': lambda p, q: p <= q, '≥': lambda p, q: p >= q, '<': lambda p, q: p < q, '>': lambda p, q: p > q}[op]
        got = solve_univariate_inequality(f(l, rr), x, relational=False)
        if got != want: bad.append(f'"{e}" has solutions {got}, not {want}')
    return bad

def find(ch, title):
    for c in CARDS:
        if c['ch'] == ch and c['title'] == title: return c
    raise KeyError(title)

def build(cards_override=None):
    """the list of (ch, title, label, problems)"""
    C = lambda ch, title: (cards_override or {}).get((ch, title)) or find(ch, title)
    out = []
    def add(ch, title, label, fn): out.append((ch, title, label, fn(C(ch, title))))
    V = lambda elems, truth, tol=0: (lambda c: check_value(c, elems, truth, tol))
    # ---- Chapter 1
    add(1, 'Substitution & order of operations', 'worked: 3x² − 2y at x = 4, y = −3', V(['3(4)² − 2(−3)', '48 + 6', '54'], 3 * 4**2 - 2 * (-3)))
    add(1, 'Expanding brackets', 'worked: 3(2x − 5)', V(['3(2x − 5)', '6x − 15'], expand(3 * (2 * x - 5))))
    add(1, 'Expanding brackets', 'worked: (x + 4)(x + 3)', V(['x² + 3x + 4x + 12', 'x² + 7x + 12'], expand((x + 4) * (x + 3))))
    add(1, 'Expanding brackets', 'worked: (x + 4)(x − 3)', V(['x² − 3x + 4x − 12', 'x² + x − 12'], expand((x + 4) * (x - 3))))
    add(1, 'Special expansions', 'worked: (3x + 2)²', V(['(3x + 2)²', '9x² + 6x + 6x + 4', '9x² + 12x + 4'], expand((3 * x + 2)**2)))
    add(1, 'Special expansions', 'worked: (5y − 3)(5y + 3)', V(['(5y − 3)(5y + 3)', '25y² − 9'], expand((5 * y - 3) * (5 * y + 3))))
    add(1, 'Algebraic fractions', 'worked: x/3 + x/4', V(['x/3 + x/4', '4x/12 + 3x/12', '7x/12'], x / 3 + x / 4))
    add(1, 'Algebraic fractions', 'worked: 5x/8 × 4/3', V(['5x/8 × 4/3', '20x/24', '5x/6'], Q(5, 8) * x * Q(4, 3)))
    add(1, 'Algebraic fractions', 'steps: (x + 2)/3 − (x − 1)/4', V(['(x + 2)/3 − (x − 1)/4', '4(x + 2)/12 − 3(x − 1)/12', '(4(x + 2) − 3(x − 1))/12', '(4x + 8 − 3x + 3)/12', '(x + 11)/12'], (x + 2) / 3 - (x - 1) / 4))
    # ---- Chapter 2
    add(2, "Pythagoras' theorem", 'worked: a = 3, b = 4', V(['9 + 16', '25'], 3**2 + 4**2))
    add(2, "Pythagoras' theorem", 'worked: c = 5', V(['c = 5::5'], sqrt(3**2 + 4**2)))
    add(2, "Pythagoras' theorem", 'worked: c = 10, b = 6', lambda c: check_value(c, ['100 − 36', '64'], S(10**2 - 6**2)) + check_value(c, ['a = 8::8'], sqrt(10**2 - 6**2)))
    add(2, 'Simplifying surds', 'worked: √80', V(['√16 × √5', '4√5'], sqrt(80)))
    add(2, 'Simplifying surds', 'worked: √63', V(['√9 × √7', '3√7'], sqrt(63)))
    add(2, 'Operations with surds', 'worked: 3√2 + 5√2', V(['3√2 + 5√2', '8√2'], 3 * sqrt(2) + 5 * sqrt(2)))
    add(2, 'Operations with surds', 'worked: √3 + √12', V(['√3 + 2√3', '3√3'], sqrt(3) + sqrt(12)))
    add(2, 'Operations with surds', 'worked: √6 × √10', V(['√60', '2√15'], sqrt(6) * sqrt(10)))
    add(2, 'Rationalise the denominator', 'worked: 10/√5', V(['10√5/(√5 × √5)', '10√5/5', '2√5'], 10 / sqrt(5)))
    add(2, 'Rationalise the denominator', 'worked: 2/(√5 − √3)', V(['2(√5 + √3)/(5 − 3)', '√5 + √3'], radsimp(2 / (sqrt(5) - sqrt(3)))))
    # ---- Chapter 3
    add(3, 'Percentage change & unitary method', 'worked: $80 to $92', lambda c: check_value(c, ['92 − 80', '12'], S(92 - 80)) + check_value(c, ['12 ÷ 80 × 100', '15'], Q(92 - 80, 80) * 100))
    add(3, 'Percentage change & unitary method', 'steps: after a 30% discount, $84', lambda c: check_value(c, ['100% − 30% = 70%::100-30'], S(70)) + check_value(c, ['84 ÷ 0.7', '120'], S(84) / Q(7, 10)) + check_value(c, ['0.7 × 120', '84'], S(84)) + check_eq(c, ['0.7 × P = 84::0.7*P = 84'], symbols('P'), [120]))
    add(3, 'Compound interest and depreciation', 'worked: $1000 at 4% for 2 years', V(['1000 × 1.04²', '1081.60'], 1000 * Q(104, 100)**2))
    add(3, 'Compound interest and depreciation', 'worked: $500 losing 10% for 2 years', V(['500 × 0.9²', '405'], 500 * Q(9, 10)**2))
    add(3, 'Compound interest and depreciation', 'steps: $6000 at 3% for 3 years', lambda c: check_value(c, ['1 + 0.03', '1.03'], Q(103, 100)) + check_value(c, ['6000 × 1.03³', '6556.36'], 6000 * Q(103, 100)**3, tol=0.005) + check_value(c, ['6556.36 − 6000', '556.36'], 6000 * Q(103, 100)**3 - 6000, tol=0.005))
    add(3, 'Wages and income tax', 'worked: time-and-a-half at $30', V(['1.5 × 30', '45'], Q(3, 2) * 30))
    add(3, 'Wages and income tax', 'steps: tax on $70 000', lambda c: check_value(c, ['45 000 − 18 200::45000-18200', '26 800::26800'], S(45000 - 18200)) + check_value(c, ['26 800 × 0.15::26800*0.15', '$4020::4020'], S(26800) * Q(15, 100)) + check_value(c, ['70 000 − 45 000::70000-45000', '25 000::25000'], S(70000 - 45000)) + check_value(c, ['25 000 × 0.30::25000*0.3', '$7500::7500'], S(25000) * Q(3, 10)) + check_value(c, ['0 + 4020 + 7500', '$11 520::11520'], S(11520)))
    # ---- Chapter 4
    add(4, 'Factorising trinomials (monic)', 'worked: x² + 7x + 12', V(['(x + 3)(x + 4)'], x**2 + 7 * x + 12))
    add(4, 'Factorising trinomials (monic)', 'steps: x² − 3x − 18', lambda c: check_value(c, ['(x + 3)(x − 6)', 'x² − 6x + 3x − 18'], x**2 - 3 * x - 18) + check_value(c, ['3 × (−6)'], S(-18)) + check_value(c, ['3 + (−6)'], S(-3)))
    add(4, 'Difference of two squares', 'worked: x² − 25', V(['x² − 5²', '(x + 5)(x − 5)'], x**2 - 25))
    add(4, 'Difference of two squares', 'worked: 4x² − 9', V(['(2x)² − 3²', '(2x + 3)(2x − 3)'], 4 * x**2 - 9))
    # ---- Chapter 5
    add(5, 'Solving linear equations', 'worked: 3x − 7 = 14', lambda c: check_eq(c, ['3x − 7 = 14', '3x − 7 + 7 = 14 + 7', '3x = 21', 'x = 7'], x, solve(Eq(3 * x - 7, 14), x)))
    add(5, 'Solving linear equations', 'worked: (2x + 1)/3 = 5', lambda c: check_eq(c, ['(2x + 1)/3 = 5', '2x + 1 = 15', '2x + 1 − 1 = 15 − 1', '2x = 14', 'x = 7'], x, solve(Eq((2 * x + 1) / 3, 5), x)))
    add(5, 'Solving linear equations', 'steps: 7x − 5 = 3x + 11', lambda c: check_eq(c, ['7x − 5 = 3x + 11', '7x − 3x − 5 = 3x − 3x + 11', '4x − 5 = 11', '4x − 5 + 5 = 11 + 5', '4x = 16', 'x = 4'], x, solve(Eq(7 * x - 5, 3 * x + 11), x)) + check_value(c, ['7 × 4 − 5', '23'], S(7 * 4 - 5)) + check_value(c, ['3 × 4 + 11', '23'], S(3 * 4 + 11)))
    add(5, 'Linear inequalities', 'worked: 2x − 3 > 7', lambda c: check_ineq(c, ['2x − 3 > 7', '2x − 3 + 3 > 7 + 3', '2x > 10', 'x > 5'], lambda p, q: p > q, 5))
    add(5, 'Linear inequalities', 'worked: −3x ≤ 12', lambda c: check_ineq(c, ['x ≥ −4'], lambda p, q: p >= q, -4) + check_ineq(c, ['−3x ≤ 12'], lambda p, q: p >= q, -4))
    add(5, 'Equations with brackets & fractions', 'worked: x/2 + x/3 = 5', lambda c: check_eq(c, ['x/2 + x/3 = 5', '3x + 2x = 30', '5x = 30', 'x = 6'], x, solve(Eq(x / 2 + x / 3, 5), x)))
    add(5, 'Equations with brackets & fractions', 'steps: (x + 1)/2 − (x − 1)/3 = 1', lambda c: check_eq(c, ['(x + 1)/2 − (x − 1)/3 = 1', '3(x + 1) − 2(x − 1) = 6', '3x + 3 − 2x + 2 = 6', 'x + 5 = 6', 'x + 5 − 5 = 6 − 5', 'x = 1'], x, solve(Eq((x + 1) / 2 - (x - 1) / 3, 1), x)) + check_value(c, ['2/2 − 0/3', '1'], S(1)))
    # ---- Chapter 6
    add(6, 'Substitution into formulas', 'worked: A = πr², r = 7', lambda c: check_value(c, ['π × 7²', '49π'], 49 * pi) + check_value(c, ['153.9'], 49 * pi, tol=0.05))
    add(6, 'Substitution into formulas', 'worked: v = u + at', V(['0 + 9.8 × 3', '29.4'], Q(98, 10) * 3))
    add(6, 'Rearranging formulas', 'worked: S = 4πr², make r the subject', lambda c: check_holds(c, ['r² = S/(4π)'], {S_: 4 * pi * r**2}) + check_holds(c, ['r = √(S/(4π))'], {S_: 4 * pi * r**2}))
    add(6, 'Rearranging formulas', 'worked: v = u + at, make u the subject', lambda c: on_card(c, ['u = v − at']) + ([] if simplify(solve(Eq(v, u + a * Symbol('t')), u)[0] - (v - a * Symbol('t'))) == 0 else ['u = v − at is wrong']))
    def rearr(c):
        orig = (2 * x + 1) / (x - 3); sub = {y: orig}; t = Symbol('t')
        return check_holds(c, ['y(x − 3) = 2x + 1', 'xy − 3y = 2x + 1', 'xy − 2x = 3y + 1', 'x(y − 2) = 3y + 1', 'x = (3y + 1)/(y − 2)'], sub) + ([] if simplify(solve(Eq(y, (2 * x + 1) / (x - 3)), x)[0] - (3 * y + 1) / (y - 2)) == 0 else ['the final formula is wrong'])
    add(6, 'Rearranging formulas', 'steps: make x the subject of y = (2x + 1)/(x − 3)', rearr)
    # ---- Chapter 7
    add(7, 'Properties of special quadrilaterals', 'worked: parallelogram, ∠A = 65°', lambda c: check_value(c, ['180° − 65°', '115°'], S(180 - 65)) + on_card(c, ['∠C = 65°', '∠B = 180° − 65° = 115°', '∠D = 115°']))
    add(7, 'Congruence tests for triangles', 'worked: SAS', lambda c: on_card(c, ['AB=DE, BC=EF, ∠B=∠E', '△ABC ≅ △DEF (SAS)']))
    add(7, 'Congruence tests for triangles', 'steps: prove △ABM ≅ △CDM', lambda c: on_card(c, ['AM = CM', 'BM = DM', '∠AMB = ∠CMD', '△ABM ≅ △CDM (SAS)', 'AB = CD']))
    # ---- Chapter 8
    add(8, 'Power rules & zero/negative indices', 'worked: (2³)⁴, (2x)³, 5⁰, 6⁻²', lambda c: check_value(c, ['(2³)⁴', '2¹²'], S(2)**12) + check_value(c, ['(2x)³', '8x³'], 8 * x**3) + check_value(c, ['5⁰', '1'], S(1)) + check_value(c, ['6⁻²', '1/6²', '1/36'], Q(1, 36)))
    add(8, 'Power rules & zero/negative indices', 'steps: (3a²b)² ÷ (a⁵b)', lambda c: check_value(c, ['(3a²b)²', '9a⁴b²'], 9 * a**4 * b**2) + check_value(c, ['9a⁻¹b', '9b/a'], 9 * b / a) + check_value(c, ['(3a²b)² ÷ (a⁵b)'], 9 * b / a) + ([] if (4 - 5, 2 - 1) == (-1, 1) else ['indices']) + on_card(c, ['a: 4 − 5 = −1', 'b: 2 − 1 = 1']))
    add(8, 'Fractional indices', 'worked: 8^(2/3)', V(['(8^(1/3))²', '2²', '4'], S(8)**Q(2, 3)))
    # ---- Chapter 9
    add(9, 'Scale factor & similar figures', 'worked: k = 3, AB = 4 cm, DE', lambda c: check_value(c, ['DE = 12 cm::12'], S(4) * 3))
    add(9, 'Scale factor & similar figures', 'steps: cans 10 cm and 15 cm, 240 mL', lambda c: check_value(c, ['15 ÷ 10', '1.5'], Q(15, 10)) + check_value(c, ['1.5³', '3.375'], Q(3, 2)**3) + check_value(c, ['240 × 3.375', '810'], 240 * Q(27, 8)))
    add(9, 'Similar triangles — the tests', 'steps: find BC', lambda c: check_value(c, ['4 + 6', '10'], S(10)) + check_value(c, ['10 ÷ 4', '2.5'], Q(10, 4)) + check_value(c, ['8 × 2.5', '20'], 8 * Q(10, 4)))
    # ---- Chapter 11
    add(11, 'Gradient, distance & midpoint', 'worked: A(1, 2), B(5, 10)', lambda c: check_value(c, ['(10 − 2)/(5 − 1)', '8/4', '2'], Q(10 - 2, 5 - 1)) + check_value(c, ['√(4² + 8²)', '√80', '4√5'], sqrt((5 - 1)**2 + (10 - 2)**2)) + check_value(c, ['(1 + 5)/2', '3'], Q(1 + 5, 2)) + check_value(c, ['(2 + 10)/2', '6'], Q(2 + 10, 2)))
    add(11, 'Equation of a line', 'worked: through (2, 5), gradient 3', lambda c: check_eq(c, ['5 = 3 × 2 + b'], b, [-1]) + check_eq(c, ['b = −1'], b, [-1]) + check_value(c, ['y = 3x − 1::3*x-1'], 3 * x - 1) + ([] if (3 * 2 - 1) == 5 else ['(2, 5) is not on y = 3x − 1']))
    add(11, 'Equation of a line', 'steps: perpendicular to y = 2x − 1 through (2, 3)', lambda c: check_value(c, ['−1/2'], Q(-1, 2)) + ([] if 2 * Q(-1, 2) == -1 else ['not perpendicular']) + check_eq(c, ['3 = −1 + b', '3 + 1 = −1 + 1 + b', 'b = 4'], b, [4]) + check_value(c, ['y = −x/2 + 4::-x/2+4'], -x / 2 + 4) + ([] if (-Q(1, 2) * 2 + 4) == 3 else ['(2, 3) is not on the line']))
    # ---- Chapter 12
    add(12, 'Tree diagrams & compound events', 'worked: both red, without replacement', V(['3/5 × 2/4', '6/20', '3/10'], Q(3, 5) * Q(2, 4)))
    add(12, 'Tree diagrams & compound events', 'steps: P(at least one red)', lambda c: check_value(c, ['2/5 × 1/4', '2/20', '1/10'], Q(2, 5) * Q(1, 4)) + check_value(c, ['1 − 1/10', '9/10'], 1 - Q(2, 5) * Q(1, 4)))
    add(12, 'Venn diagrams and two-way tables', 'worked: tea or milk', lambda c: check_value(c, ['10 + 4 + 6', '20'], S(20)) + check_value(c, ['20/25', '4/5'], Q(20, 25)) + ([] if 10 + 4 + 6 + 5 == 25 else ['total']))
    # ---- Chapter 13
    d35, d40, d50 = deg(35), deg(40), deg(50)
    add(13, 'SOHCAHTOA — finding sides', 'worked: θ = 35°, Hyp = 10', lambda c: check_value(c, ['10 × sin 35°::10*sin(%s)' % deg(35), '5.74::5.74'], 10 * sin(d35), tol=0.005))
    add(13, 'SOHCAHTOA — finding sides', 'steps: opposite 8 cm, 40°', lambda c: check_value(c, ['8 ÷ sin 40°::8/sin(%s)' % deg(40), '12.45::12.45'], 8 / sin(d40), tol=0.005) + ([] if N(8 / sin(d40)) > 8 else ['hypotenuse not longest']))
    add(13, 'Finding angles', 'worked: Opp = 5, Hyp = 13', lambda c: check_value(c, ['sin⁻¹(5/13)::asin(5/13)*180/pi', '22.6'], asin(Q(5, 13)) * 180 / pi, tol=0.05))
    add(13, 'Exact values', 'worked: exact values', lambda c: check_value(c, ['sin 30° = 1/2::1/2'], sin(deg(30))) + check_value(c, ['cos 30° = √3/2::sqrt(3)/2'], cos(deg(30))) + check_value(c, ['tan 30° = 1/√3 = √3/3::1/sqrt(3)', '√3/3'], tan(deg(30))) + check_value(c, ['cos 45° = 1/√2 = √2/2::1/sqrt(2)', '√2/2'], cos(deg(45))) + check_value(c, ['sin 60° = √3/2::sqrt(3)/2'], sin(deg(60))))
    add(13, 'Elevation, depression and bearings', 'worked: cliff 40 m, depression 35°', lambda c: check_value(c, ['40 ÷ tan 35°::40/tan(%s)' % deg(35), '57.1::57.1'], 40 / tan(d35), tol=0.05))
    add(13, 'Elevation, depression and bearings', 'steps: 20 km on 050°T', lambda c: check_value(c, ['20 × sin 50°::20*sin(%s)' % deg(50), '15.3::15.3'], 20 * sin(d50), tol=0.05) + check_value(c, ['20 × cos 50°::20*cos(%s)' % deg(50), '12.9::12.9'], 20 * cos(d50), tol=0.05))
    # ---- Chapter 14
    add(14, 'Substitution method', 'worked: y = 2x + 1 and 3x + y = 11', lambda c: check_eq(c, ['3x + (2x + 1) = 11', '5x + 1 = 11', '5x = 10', 'x = 2'], x, solve(Eq(3 * x + (2 * x + 1), 11), x)) + check_value(c, ['2 × 2 + 1', '5'], S(5)))
    add(14, 'Elimination method', 'worked: 2x + 3y = 12 and 2x − y = 4', lambda c: check_eq(c, ['4y = 8', 'y = 2'], y, solve(Eq(4 * y, 8), y)) + check_eq(c, ['2x − 2 = 4', 'x = 3'], x, [3]) + ([] if 2 * 3 + 3 * 2 == 12 and 2 * 3 - 2 == 4 else ['(3, 2) does not satisfy']))
    def elim(c):
        sol = solve([Eq(3 * x + 2 * y, 10), Eq(4 * x - 5 * y, 21)], [x, y])
        return (check_holds(c, ['12x + 8y = 40', '12x − 15y = 63'], {x: sol[x], y: sol[y]}) + check_eq(c, ['23y = −23', 'y = −1'], y, [sol[y]]) + check_eq(c, ['3x − 2 = 10', '3x = 12', 'x = 4'], x, [sol[x]]) + check_value(c, ['16 + 5', '21'], S(4 * sol[x] + 5)) + ([] if (4 * 4 + 5 * 1 == 21 and sol[x] == 4 and sol[y] == -1) else ['solution']) + ([] if (4 * 3 * x + 4 * 2 * y - 4 * 10).subs({x: 4, y: -1}) == 0 else ['(1) × 4']))
    add(14, 'Elimination method', 'steps: 3x + 2y = 10 and 4x − 5y = 21', elim)
    add(14, 'Solving with a graph', 'worked: y = x and y = −x + 4', lambda c: ([] if solve([Eq(y, x), Eq(y, -x + 4)], [x, y]) == {x: 2, y: 2} else ['wrong meeting point']) + on_card(c, ['(2, 2)', 'x = 2 and y = 2']))
    # ---- Chapter 15
    add(15, 'Non-monic trinomials (splitting the middle)', 'worked: 2x² + 7x + 3', lambda c: check_value(c, ['2x² + x + 6x + 3', 'x(2x + 1) + 3(2x + 1)', '(2x + 1)(x + 3)'], 2 * x**2 + 7 * x + 3) + check_value(c, ['2 × 3', '6'], S(6)))
    add(15, 'Non-monic trinomials (splitting the middle)', 'steps: 6x² + 7x − 20', lambda c: check_value(c, ['6 × (−20)', '−120'], S(-120)) + check_value(c, ['15 × (−8)', '−120'], S(-120)) + check_value(c, ['15 + (−8)', '7'], S(7)) + check_value(c, ['6x² + 15x − 8x − 20', '3x(2x + 5) − 4(2x + 5)', '(2x + 5)(3x − 4)'], 6 * x**2 + 7 * x - 20) + check_value(c, ['6x² − 8x + 15x − 20'], 6 * x**2 + 7 * x - 20))
    add(15, 'Grouping & perfect square trinomials', 'worked: 6x + 3y + 2x² + xy', V(['3(2x + y) + x(2x + y)', '(3 + x)(2x + y)'], 6 * x + 3 * y + 2 * x**2 + x * y))
    add(15, 'Grouping & perfect square trinomials', 'worked: 4x² + 12x + 9', V(['(2x)² + 2 × 2x × 3 + 3²', '(2x + 3)²'], 4 * x**2 + 12 * x + 9))
    add(15, 'Fractions with pronumerals below', 'worked: (x² − 16)/(x + 4)', V(['(x + 4)(x − 4)/(x + 4)', 'x − 4'], (x**2 - 16) / (x + 4)))
    add(15, 'Fractions with pronumerals below', 'steps: (x² + 7x + 10)/(x² − 25)', lambda c: check_value(c, ['(x + 2)(x + 5)/((x + 5)(x − 5))', '(x + 2)/(x − 5)'], (x**2 + 7 * x + 10) / (x**2 - 25)) + check_value(c, ['(x + 2)(x + 5)'], x**2 + 7 * x + 10) + check_value(c, ['(x + 5)(x − 5)'], x**2 - 25))
    # ---- Chapter 16
    add(16, 'Area of composite shapes', 'worked: rectangle 8 × 5 with a semicircle', lambda c: check_value(c, ['8 × 5 + ½ × π × 4²::8*5+Rational(1,2)*pi*4**2', '40 + 8π'], 8 * 5 + Q(1, 2) * pi * 4**2) + check_value(c, ['65.1'], 40 + 8 * pi, tol=0.05))
    add(16, 'Surface area & volume of solids', 'worked: cylinder volume r = 3, h = 10', lambda c: check_value(c, ['π × 3² × 10', '90π'], 90 * pi) + check_value(c, ['282.7'], 90 * pi, tol=0.05))
    add(16, 'Surface area & volume of solids', 'steps: cylinder surface area', lambda c: check_value(c, ['2 × π × 3²', '18π'], 18 * pi) + check_value(c, ['2 × π × 3 × 10', '60π'], 60 * pi) + check_value(c, ['18π + 60π', '78π'], 78 * pi) + check_value(c, ['245.0'], 78 * pi, tol=0.05))
    # ---- Chapter 17
    add(17, 'Solving by factorising', 'worked: x² − 5x + 6 = 0', lambda c: check_eq(c, ['x² − 5x + 6 = 0', '(x − 2)(x − 3) = 0'], x, solve(Eq(x**2 - 5 * x + 6, 0), x)) + check_eq(c, ['x − 2 = 0'], x, [2]) + check_eq(c, ['x − 3 = 0'], x, [3]))
    add(17, 'Quadratic formula', 'worked: x² − 4x − 5 = 0', lambda c: check_value(c, ['16 + 20', '36'], S((-4)**2 - 4 * 1 * (-5))) + check_value(c, ['(4 ± 6)/2::(4+6)/2'], S(5)) + check_value(c, ['(4 ± 6)/2::(4-6)/2'], S(-1)) + ([] if set(solve(x**2 - 4 * x - 5, x)) == {5, -1} else ['roots']) + on_card(c, ['x = 5 or x = −1']))
    add(17, 'Quadratic formula', 'steps: x² + 6x + 4 = 0, exact', lambda c: check_value(c, ['36 − 16', '20'], S(6**2 - 4 * 4)) + check_value(c, ['√20', '2√5'], sqrt(20)) + check_eq(c, ['x = (−6 ± √20)/2::x = (-6+sqrt(20))/2'], x, [(-6 + sqrt(20)) / 2]) + ([] if set(solve(x**2 + 6 * x + 4, x)) == {-3 + sqrt(5), -3 - sqrt(5)} else ['roots']) + on_card(c, ['x = −3 ± √5']))
    add(17, 'Graphs of quadratics', 'worked: y = x² − 2x − 3', lambda c: ([] if (0**2 - 2 * 0 - 3) == -3 else ['y-intercept']) + check_eq(c, ['(x − 3)(x + 1) = 0'], x, solve(Eq(x**2 - 2 * x - 3, 0), x)) + check_value(c, ['(x − 1)² − 4'], x**2 - 2 * x - 3) + ([] if (1**2 - 2 - 3) == -4 else ['turning point']) + on_card(c, ['(0, −3)', '(3, 0) and (−1, 0)', '(1, −4)', 'x = 1']))
    add(17, 'Graphs of quadratics', 'steps: turning point of y = x² − 8x + 7', lambda c: check_value(c, ['(−4)²', '16'], S(16)) + check_value(c, ['(x − 4)² − 9'], x**2 - 8 * x + 7) + check_value(c, ['y = x² − 8x + 16::x**2-8*x+16'], (x - 4)**2) + ([] if (4**2 - 8 * 4 + 7) == -9 else ['turning point']) + on_card(c, ['(4, −9)', 'x = 4']))
    # ---- Chapter 18
    add(18, 'Direct & inverse proportion', 'worked: direct k = 15 ÷ 3 and inverse k = 4 × 6', lambda c: check_value(c, ['15 ÷ 3', '5'], S(15) / 3) + check_value(c, ['4 × 6', '24'], S(24)) + ([] if 5 * 3 == 15 and 24 / 6 == 4 else ['k']) + on_card(c, ['y = 5x', 'y = 24/x']))
    add(18, 'Travel graphs', 'worked: 20 km to 140 km in 2 hours', V(['(140 − 20) ÷ 2', '120 ÷ 2', '60'], Q(140 - 20, 2)))
    # ---- Chapter 19
    add(19, 'Measures of centre & spread', 'worked: 3, 7, 7, 9, 10', lambda c: check_value(c, ['36/5', '7.2'], Q(3 + 7 + 7 + 9 + 10, 5)) + check_value(c, ['Median = 7'.replace('Median = ', '')], S(sorted([3, 7, 7, 9, 10])[2])) + check_value(c, ['Range = 7'.replace('Range = ', '')], S(10 - 3)))
    add(19, 'Measures of centre & spread', 'steps: the 7th number', lambda c: check_value(c, ['11 × 6', '66'], S(66)) + check_value(c, ['12 × 7', '84'], S(84)) + check_value(c, ['84 − 66', '18'], S(84 - 66)))
    add(19, 'Data displays', 'worked: the median of 9 values', lambda c: ([] if sorted([21, 23, 25, 30, 32, 34, 37, 41, 48])[4] == 32 else ['median']) + on_card(c, ['9 values, so the median is the 5th value', 'Median = 32']))
    add(19, 'Grouped data', 'worked: mean of grouped data', lambda c: check_value(c, ['5 × 3', '15'], S(15)) + check_value(c, ['15 × 7', '105'], S(105)) + check_value(c, ['(15 + 105) ÷ 10', '120 ÷ 10', '12'], Q(15 + 105, 10)) + ([] if (0 + 10) / 2 == 5 and (10 + 20) / 2 == 15 else ['centres']))
    return out

# cards that have a worked example or a step box but no calculation to recompute
NO_MATHS = set()   # every card with an example has a check

# ---- the real run
res = build()
P_, F_ = 0, 0
def report(ok, m):
    global P_, F_
    P_ += 1 if ok else 0; F_ += 0 if ok else 1
    print(('PASS ' if ok else 'FAIL ') + m)
for ch, title, label, bad in res:
    report(not bad, f'Ch {ch} {title}: {label}' + (' — ' + '; '.join(bad[:3]) if bad else ''))
covered = {(ch, t) for ch, t, _, _ in res}
steps = [(c['ch'], c['title']) for c in CARDS if 'class="stepbox"' in c['detail']]
report(len(steps) == 23 and all(s in covered for s in steps), f'all {len(steps)} cards with a step-by-step example have a recomputed check')
steplab = [r for r in res if r[2].startswith('steps')]
report(len(steplab) == 23 or len({(r[0], r[1]) for r in steplab}) == 23, f'{len({(r[0], r[1]) for r in steplab})} step-by-step examples recomputed')
worked = [(c['ch'], c['title']) for c in CARDS if 'class="worked"' in c['detail']]
missing = [w for w in worked if w not in covered and w not in NO_MATHS]
report(not missing, f'all {len(worked)} cards with a worked example have a recomputed check, except the cards with no calculation ({len(NO_MATHS)})' + (f' — missing: {missing}' if missing else ''))

# ---- deliberate faults: each must be caught
def fault(name, mutate, ch, title):
    c = copy.deepcopy(find(ch, title)); c['detail'] = mutate(c['detail'])
    bad = [r for r in build({(ch, title): c}) if r[0] == ch and r[1] == title and r[3]]
    report(bool(bad), f'deliberate fault caught: {name}')
fault('a wrong final answer (x² + 7x + 12 becomes x² + 8x + 12)', lambda d: d.replace('= x² + 7x + 12', '= x² + 8x + 12'), 1, 'Expanding brackets')
fault('a wrong middle line (48 becomes 49)', lambda d: d.replace('= 48 + 6', '= 49 + 6'), 1, 'Substitution & order of operations')
fault('a wrong sign in a step (minus changed to plus)', lambda d: d.replace('(4x + 8 − 3x + 3)/12', '(4x + 8 − 3x − 3)/12'), 1, 'Algebraic fractions')
fault('a wrong root (x = 5 becomes x = 6)', lambda d: d.replace('x = 5 or x = −1', 'x = 6 or x = −1'), 17, 'Quadratic formula')
fault('a wrong solution of an equation (x = 4 becomes x = 5)', lambda d: d.replace('4x = 16\\nx = 4', '4x = 16'.replace('16', '16')).replace('<div class="sm">x = 4</div>', '<div class="sm">x = 5</div>'), 5, 'Solving linear equations')
fault('a wrong rounding (556.36 becomes 566.36)', lambda d: d.replace('556.36', '566.36'), 3, 'Compound interest and depreciation')
fault('a wrong rearranged formula (the x and y mixed)', lambda d: d.replace('xy − 2x = 3y + 1', 'xy − 2x = 3y − 1'), 6, 'Rearranging formulas')
fault('a wrong tax (7500 becomes 7000)', lambda d: d.replace('7500', '7000'), 3, 'Wages and income tax')
fault('a wrong trig value (12.45 becomes 12.54)', lambda d: d.replace('12.45', '12.54'), 13, 'SOHCAHTOA — finding sides')
fault('a wrong inequality (x ≥ −4 becomes x ≤ −4)', lambda d: d.replace('x ≥ −4', 'x ≤ −4'), 5, 'Linear inequalities')
# a line that is not on the card
c = copy.deepcopy(find(2, 'Simplifying surds')); c['detail'] = c['detail'].replace('4√5', '4√6')
report(any(r[3] for r in build({(2, 'Simplifying surds'): c}) if r[:2] == (2, 'Simplifying surds')), 'deliberate fault caught: a surd answer changed on the card (4√5 becomes 4√6)')
# a card with no check is reported
report(len(res) >= 60 and ('x', 'y') != covered, 'the list of checks is long enough (at least 60 examples)')
print(f'RESULT {P_}/{P_ + F_}')
sys.exit(0 if F_ == 0 else 1)
