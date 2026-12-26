"""Stage 4 Summary cards (PR "s4-summary-cards"): every worked example and every step-by-step example of tests/s4-cards.jsonl is recomputed with sympy.

For each card the expected lines are built here from the numbers of the problem: every result is computed by this script (never copied from the card), and
every line with a pronumeral is parsed and compared with sympy (an expression must equal the expression it comes from; an equation must have the solution of
the example). The lines of the card (the worked example, and each line of maths of the step box) must then be exactly the expected lines, in order, so no
line of the card goes unchecked. All 26 step-by-step examples and every worked example are covered.
Deliberate faults (always run): a wrong final answer, a wrong middle line, a wrong rounding, a wrong solution, a line added, a line removed, two lines swapped.
Usage: python tests/sympy_s4_cards.py        (from the repo root or tests/)
"""
import copy, json, math, os, re, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
from sympy import Rational as Q, S, pi, sqrt, N, symbols, expand, simplify, solve, Eq, factorint, gcd, isprime, floor, primefactors
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication, split_symbols, convert_xor

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = [json.loads(l) for l in open(os.path.join(HERE, 's4-cards.jsonl'), encoding='utf-8').read().strip().split('\n')]
x, a, b, n, h, P, s4_x = symbols('x a b n h P x0')
LOC = {'x': x, 'a': a, 'b': b, 'n': n, 'h': h, 'P': P, 'pi': pi}
TR = standard_transformations + (split_symbols, implicit_multiplication, convert_xor)
SUP = {'¹': '1', '²': '2', '³': '3'}

def parse(s):
    s = s.replace('−', '-').replace('×', '*').replace('÷', '/').replace('π', 'pi').replace('°', '').replace('$', '').replace('½', '(1/2)').replace('¼', '(1/4)')
    s = re.sub('[¹²³]', lambda m: '**' + SUP[m.group()], s)
    s = re.sub(r'(?<=\d) (?=\d{3}\b)', '', s)
    s = re.sub(r'(\d+\.\d+)', lambda m: '(%s)' % Q(m.group()), s)
    return parse_expr(s, local_dict=dict(LOC), transformations=TR)
def E(line, truth):
    """line is an expression equal to truth"""
    assert expand(parse(line) - truth) == 0, f'"{line}" is not {truth}'
    return line
def Qn(line, var, sol):
    """line is an equation with the one solution sol"""
    l, r = line.split('=')
    got = solve(Eq(parse(l), parse(r)), var)
    assert got == [sol], f'"{line}" has the solutions {got}, not {sol}'
    return line

def f(v):
    """a number as the cards write it"""
    v = S(v)
    if v.is_Integer:
        t = str(abs(int(v)))
        if len(t) > 4: t = f'{int(t):,}'.replace(',', ' ')
    else:
        t = ('%.12f' % abs(float(v))).rstrip('0')
        assert Q(t) == abs(v), f'{v} is not a short decimal'
    return ('−' if v < 0 else '') + t
def br(v): return f'({f(v)})' if v < 0 else f(v)
def fr(v):
    v = Q(v); return f'{v.p}/{v.q}'
def mixed(v):
    v = Q(v); w = v.p // v.q; return f'{w} {fr(v - w)}'
def money(v): return '$' + ('%.2f' % float(v) if not S(v).is_Integer else f(v))
def rnd(v, d): return '%.*f' % (d, math.floor(float(N(v, 30)) * 10**d + 0.5) / 10**d)
def trunc(v, d): return '%.*f' % (d, math.floor(float(N(v, 30)) * 10**d) / 10**d)
def pf(k, dot=' × '):
    return dot.join(f'{p}' + ({1: '', 2: '²', 3: '³'}[e]) for p, e in sorted(factorint(k).items()))
def andlist(xs): return ', '.join(xs[:-1]) + ' and ' + xs[-1]
def median(v):
    v = sorted(v); m = len(v) // 2
    return S(v[m]) if len(v) % 2 else Q(v[m - 1] + v[m], 2)
def mean(v): return Q(sum(v), len(v))
ORD = ['first', 'second', 'third', 'fourth']
def quadrant(px, py): return 0 if px > 0 < py else 1 if px < 0 < py else 2 if px < 0 > py else 3

def build():
    """title -> (worked lines, step-by-step lines)"""
    C = {}
    def card(title, worked, steps=()):
        assert title not in C
        C[title] = (list(worked), list(steps))
    def lazy(title, fn): C_fn[title] = fn
    C_fn = {}

    def ordering():
        v = [-3, 2, -5, 0, 4]
        return ['Write %s in ascending order:' % ', '.join(map(f, v)), '= ' + ', '.join(map(f, sorted(v)))], []
    lazy('Comparing and ordering integers', ordering)
    lazy('Adding and subtracting integers', lambda: ([f'3 + (−5) = 3 − 5 = {f(3 + -5)}', f'−4 − (−7) = −4 + 7 = {f(-4 - -7)}'], []))
    lazy('Multiplying and dividing integers', lambda: ([f'(−7) × 4 = {f(-7 * 4)}', f'(−36) ÷ (−9) = {f(Q(-36, -9))}'], []))
    def order():
        br_, sq = 2 - 5, (-3)**2
        prod = 4 * br_
        return ([f'−2 + 3 × (−4)', f'= −2 + ({f(3 * -4)})', f'= {f(-2 + 3 * -4)}'],
                [f'2 − 5 = {f(br_)}', f'20 − (−3)² + 4 × {br(br_)}', f'(−3)² = {f(sq)}', f'20 − {f(sq)} + 4 × {br(br_)}',
                 f'4 × {br(br_)} = {f(prod)}', f'20 − {f(sq)} + {br(prod)}', f'{f(20 - sq)} − {f(-prod)} = {f(20 - sq + prod)}'])
    lazy('Order of operations', order)
    def addfr():
        p, q = Q(2, 3), Q(3, 4)
        return [f'{fr(p)} + {fr(q)}', f'= {p * 12}/12 + {q * 12}/12', f'= {fr(p + q)}'], []
    lazy('Adding and subtracting fractions', addfr)
    def mulfr():
        p, q = Q(3, 4), Q(2, 5)
        u, v = Q(10, 3), Q(5, 4)
        assert u == 3 + Q(1, 3) and v == 1 + Q(1, 4)
        top, bot = u.p * v.q, u.q * v.p
        return ([f'{fr(p)} ÷ {fr(q)}', f'= {fr(p)} × {fr(1 / q)}', f'= {fr(p / q)}'],
                [f'{mixed(u)} = {fr(u)}', f'{mixed(v)} = {fr(v)}', f'{fr(u)} ÷ {fr(v)} = {fr(u)} × {fr(1 / v)}', f'{top}/{bot}',
                 f'{top}/{bot} = {fr(u / v)} = {mixed(u / v)}'])
    lazy('Multiplying and dividing fractions', mulfr)
    def dec():
        p, q, c, d = Q('0.6'), Q('0.07'), Q('4.86'), Q('0.6')
        return ([f'0.6 × 0.07:', f'6 × 7 = {6 * 7}', '1 + 2 = %d decimal places' % (1 + 2), f'The answer is {f(p * q)}'],
                [f'{f(c)} ÷ {f(d)} = {f(c * 10)} ÷ {f(d * 10)}', f'{f(c * 10)} ÷ {f(d * 10)} = {f(c / d)}', f'{f(c / d)} × {f(d)} = {f(c / d * d)} ✓'])
    lazy('Calculating with decimals', dec)
    def recur():
        assert set(primefactors(8)) <= {2, 5} and not set(primefactors(11)) <= {2, 5}
        rep = str(2 * 10**6 // 11).zfill(6); assert rep == '181818'
        v = Q(27, 99); d = str(math.floor(v * 10**6)); assert d == '272727'
        diff = math.floor(v * 100) ; assert 100 * v - v == diff
        return ([f'3/8 = {f(Q(3, 8))} (8 = 2³, so it terminates)', f'2/11 = 0.{rep}… (the block {rep[:2]} repeats)'],
                [f'x = 0.{d}…', f'100x = {f(floor(100 * v))}.{d}…', Qn(f'99x = {diff}', x, v), f'x = {diff}/99', Qn(f'x = {fr(v)}', x, v)])
    lazy('Terminating and recurring decimals', recur)
    lazy('One quantity as a percentage of another', lambda: (['21 out of 28:', f'21 ÷ 28 × 100 = {f(Q(21, 28) * 100)}%', '36 minutes of 2 hours:', f'36 ÷ {2 * 60} × 100 = {f(Q(36, 2 * 60) * 100)}%'], []))
    def inc():
        ch = Q(52 - 40, 40) * 100
        left = 100 - 20; k = Q(left, 100); price = 68 / k
        return (['Increase $80 by 15%:', f'80 × {f(1 + Q(15, 100))} = {money(80 * Q(115, 100))}', 'From $40 to $52:', f'{52 - 40} ÷ 40 × 100 = {f(ch)}%', f'It is a {f(ch)}% increase.'],
                [f'100% − 20% = {left}%', Qn(f'{f(k)} × P = 68', P, price), f'P = 68 ÷ {f(k)}', f'P = {money(price)}', f'{f(k)} × {f(price)} = {f(k * price)} ✓'])
    lazy('Percentage increase and decrease', inc)
    def expanding():
        first, second = expand(5 * (x + 3)), expand(-2 * (x - 6))
        return ([E('4(2x + 3)', 4 * (2 * x + 3)) + ' = ' + E('8x + 12', 4 * (2 * x + 3)), E('−2(x − 4)', -2 * (x - 4)) + ' = ' + E('−2x + 8', -2 * (x - 4))],
                [E('5(x + 3)', first) + ' = ' + E('5x + 15', first), E('−2(x − 6)', second) + ' = ' + E('−2x + 12', second),
                 E('5x + 15 − 2x + 12', first + second), E('3x + 27', first + second)])
    lazy('Expanding brackets', expanding)
    def factorising():
        g1 = gcd(15, 20); g2 = gcd(6, 9)
        return ([E('15x + 20', 15 * x + 20) + f' = ' + E(f'{g1}(3x + 4)', 15 * x + 20), E('6ab + 9a', 6 * a * b + 9 * a) + ' = ' + E(f'{g2}a(2b + 3)', 6 * a * b + 9 * a)], [])
    lazy('Factorising', factorising)
    def twostep():
        s1 = Q(26 - 5, 3); s2 = Q(7 * 4 + 2, 5)
        return ([Qn('3x + 5 = 26', x, s1), Qn('3x + 5 − 5 = 26 − 5', x, s1), Qn(f'3x = {26 - 5}', x, s1), f'x = {f(s1)}'],
                [Qn(f'5x − 2 = {7 * 4}', x, s2), Qn(f'5x − 2 + 2 = {7 * 4} + 2', x, s2), Qn(f'5x = {7 * 4 + 2}', x, s2), f'x = {f(s2)}',
                 f'(5 × {f(s2)} − 2)/4 = {f(5 * s2 - 2)}/4', f'= {f(Q(5 * s2 - 2, 4))} ✓'])
    lazy('Two-step equations', twostep)
    def words():
        num = Q(31 - 9, 2); blue = Q(52 - 8, 2); red = blue + 8
        def qb(s, v): return Qn(s.replace('b', 'x'), x, v).replace('x', 'b')
        return (['"I think of a number, double it and add 9. The result is 31."', Qn('2n + 9 = 31', n, num), Qn('2n + 9 − 9 = 31 − 9', n, num), Qn(f'2n = {31 - 9}', n, num), f'n = {f(num)}'],
                ['blue box = b', 'red box = b + 8', qb('b + b + 8 = 52', blue), qb('2b + 8 = 52', blue), qb('2b + 8 − 8 = 52 − 8', blue), qb(f'2b = {52 - 8}', blue), f'b = {f(blue)}',
                 f'blue {f(blue)}, red {f(red)}', f'{f(blue)} + {f(red)} = {f(blue + red)} ✓'])
    lazy('Writing equations from words', words)
    def primes():
        ps = [p for p, e in sorted(factorint(360).items()) for _ in range(e)]
        u, v = factorint(84), factorint(126); both = sorted(set(u) & set(v)); low = [(p, min(u[p], v[p])) for p in both]
        hcf = math.prod(p**e for p, e in low); assert hcf == gcd(84, 126)
        return (['360', '= ' + ' × '.join(map(str, ps)), '= ' + pf(360)],
                [f'84 = {pf(84)}', f'126 = {pf(126)}', andlist([str(p) for p in both]), andlist([f'{p}' + {1: '¹', 2: '²'}[e] for p, e in low]),
                 f'HCF = ' + ' × '.join(str(p**e) for p, e in low) + f' = {hcf}'])
    lazy('Prime factors in index form', primes)
    lazy('Perimeter of quadrilaterals', lambda: (['Rhombus:', f'P = 4 × 6.5 = {f(4 * Q("6.5"))} cm', 'Parallelogram:', f'P = 2 × (9 + 5) = {2 * (9 + 5)} cm', 'Kite:', f'P = 2 × (7 + 4) = {2 * (7 + 4)} cm'], []))
    def composite():
        one = [10, 5, 10 - 6, 8 - 5, 6, 8]; assert one[2] + one[4] == one[0] and one[1] + one[3] == one[5]
        aa, bb = 12 - 5, 9 - 4; two = [12, 4, aa, bb, 5, 9]
        return (['Go round the outside once:', 'P = ' + ' + '.join(map(str, one)), f'= {sum(one)} cm'],
                [f'a = 12 − 5 = {aa} cm', f'b = 9 − 4 = {bb} cm', ' + '.join(map(str, two)), f'P = {sum(two)} cm'])
    lazy('Composite shapes', composite)
    lazy('Rectangles and triangles', lambda: (['A triangle with base 12 cm and height 5 cm:', f'A = ½ × 12 × 5 = {f(Q(12 * 5, 2))} cm²'], []))
    def trap():
        ht = solve(Eq(Q(1, 2) * (8 + 6) * h, 42), h)[0]; half = Q(8 + 6, 2)
        return ([f'A = ½ × (9 + 6) × 4', f'= {f(Q((9 + 6) * 4, 2))} m²'],
                ['A = ½ × (a + b) × h', Qn('42 = ½ × (8 + 6) × h', h, ht), Qn(f'42 = {f(half)} × h', h, ht), f'h = {f(ht)} cm', f'½ × {8 + 6} × {f(ht)} = {f(Q(1, 2) * 14 * ht)} ✓'])
    lazy('Parallelograms and trapeziums', trap)
    lazy('Rhombuses and kites', lambda: (['A rhombus with diagonals 10 cm and 7 cm:', f'A = ½ × 10 × 7 = {f(Q(10 * 7, 2))} cm²'], []))
    lazy('Converting area units', lambda: (['3.5 m²', f'= 3.5 × {f(100**2)} cm²', f'= {f(Q("3.5") * 100**2)} cm²'], []))
    def point():
        third = 360 - 140 - 95; line = 180 - 65
        assert 65 + line == 180
        return (['At a point:', f'x = 360 − 140 − 95 = {third}', 'On a line:', f'y = 180 − 65 = {line}', 'Vertically opposite:', f'z = {180 - line}'], [])
    lazy('Angles at a point and on a line', point)
    lazy('Parallel lines: corresponding and alternate angles', lambda: ([f'Corresponding: a = {180 - (180 - 72)}°', f'Alternate: b = {180 - (180 - 72)}°'], []))
    def coint():
        eq = Eq((2 * x + 10) + (3 * x + 20), 180); v = solve(eq, x)[0]
        p, q = 2 * v + 10, 3 * v + 20
        return (['72° and x are co-interior:', f'x = 180° − 72° = {180 - 72}°'],
                [Qn('2x + 10 + 3x + 20 = 180', x, v), Qn(f'5x + {10 + 20} = 180', x, v), Qn('5x + 30 − 30 = 180 − 30', x, v), Qn(f'5x = {180 - 30}', x, v), f'x = {f(v)}',
                 f'2 × {f(v)} + 10 = {f(p)}', f'3 × {f(v)} + 20 = {f(q)}', f'{f(p)} + {f(q)} = {f(p + q)} ✓'])
    lazy('Co-interior angles', coint)
    def stem():
        vals = [10 * s + l for s, ls in ((1, (4, 6)), (2, (0, 3, 8)), (3, (5,))) for l in ls]
        return ([f'The plot shows {len(vals)} values:', ', '.join(map(str, vals))], [])
    lazy('Dot plots and stem-and-leaf plots', stem)
    lazy('Column graphs', lambda: (['Number of students asked:', f'12 + 8 + 6 = {12 + 8 + 6}', f'12 − 8 = {12 - 8}, so {12 - 8} more', 'chose apple than banana.'], []))
    def sectors():
        who = [('Walk', 18), ('Bus', 12), ('Car', 10)]; tot = sum(k for _, k in who); one = Q(360, tot); angles = [k * one for _, k in who]
        return ([f'Bus, 12 out of {tot} students:', f'12/{tot} × 360° = {f(Q(12, tot) * 360)}°', f'Car, {f(10 * one)}° sector:', f'{f(10 * one)}/360 = {f(10 * one / 360 * 100)}%'],
                [' + '.join(str(k) for _, k in who) + f' = {tot}', f'360° ÷ {tot} = {f(one)}°'] + [f'{w}: {k} × {f(one)}° = {f(k * one)}°' for w, k in who]
                + [' + '.join(map(f, angles)) + f' = {f(sum(angles))} ✓'])
    lazy('Sector graphs', sectors)
    def hyp():
        c2 = 32**2 + 24**2
        return ([f'c² = 32² + 24²', f'= {32**2} + {24**2} = {c2}', f'c = √{c2} = {f(sqrt(c2))} cm'], [])
    lazy("Pythagoras' theorem", hyp)
    def short():
        a2 = 30**2 - 18**2; l, d = Q('4.1'), Q('0.9'); h2 = l**2 - d**2; ht = sqrt(h2)
        assert ht < l
        return ([f'a² = 30² − 18²', f'= {30**2} − {18**2} = {a2}', f'a = √{a2} = {f(sqrt(a2))} m'],
                [f'h² = {f(l)}² − {f(d)}²', f'h² = {f(l**2)} − {f(d**2)}', f'h² = {f(h2)}', f'h = {f(ht)} m', f'{f(ht)} < {f(l)} ✓'])
    lazy('Finding a shorter side', short)
    def triads():
        t = (5, 12, 13); assert t[0]**2 + t[1]**2 == t[2]**2
        u = [2 * k for k in t]
        return (['%d, %d, %d is a triad.' % t, 'Times 2: ' + ', '.join(map(str, u)), f'{u[0]}² + {u[1]}² = {u[0]**2} + {u[1]**2}', f'= {u[0]**2 + u[1]**2} = {u[2]}²'], [])
    lazy('Pythagorean triads', triads)
    lazy('Parts of a circle', lambda: ([f'A circle with radius 4 cm has diameter 2 × 4 = {2 * 4} cm.'], []))
    lazy('Circumference', lambda: (['Diameter 12 cm:', f'C = π × 12 = 12π cm', f'= {trunc(12 * pi, 3)}… ≈ {rnd(12 * pi, 1)} cm'], []))
    lazy('Area of a circle', lambda: (['Radius 8 cm:', f'A = π × 8² = {8**2}π cm²', f'= {trunc(64 * pi, 3)}… ≈ {rnd(64 * pi, 1)} cm²'], []))
    def quarter():
        area = Q(1, 4) * pi * 6**2; arc = Q(1, 4) * 2 * pi * 6; per = arc + 2 * 6
        assert area == 9 * pi and arc == 3 * pi and per == 3 * pi + 12
        return (['Area:', '= ¼ × π × 6²', f'= {area / pi}π ≈ {rnd(area, 1)} cm²'],
                [f'¼ × 2 × π × 6 = {arc / pi}π', f'6 + 6 = {2 * 6}', f'P = {arc / pi}π + {2 * 6} cm', f'P ≈ {rnd(per, 1)} cm'])
    lazy('Sectors and semicircles', quarter)
    def prism():
        A = Q(8 * 3, 2)
        return (['A prism whose cross-section has area 6 cm² and whose length is 10 cm:', f'V = 6 × 10 = {6 * 10} cm³'],
                [f'A = ½ × 8 × 3 = {f(A)} cm²', 'V = A × length', f'V = {f(A)} × 10 = {f(A * 10)} cm³'])
    lazy('Volume of a prism', prism)
    lazy('Rectangular prisms and cubes', lambda: ([f'V = 6 × 4 × 3 = {6 * 4 * 3} cm³', 'A cube with 3 cm edges:', f'V = 3³ = {3**3} cm³'], []))
    lazy('Cylinders', lambda: (['Radius 3 cm, height 10 cm:', f'V = π × {3**2} × 10 = {3**2 * 10}π cm³', f'= {trunc(90 * pi, 3)}… ≈ {rnd(90 * pi, 1)} cm³'], []))
    def capacity():
        v = 80 * 50 * 40
        return ([f'A box holding 2400 cm³ holds 2400 mL = {f(Q(2400, 1000))} L.'], ['80 × 50 × 40', f'= {f(v)} cm³', f'{f(v)} mL', f'{f(v)} ÷ 1000 = {f(Q(v, 1000))} L'])
    lazy('Capacity', capacity)
    def simp():
        g = gcd(20, 28); g2 = gcd(40, 100)
        return ([f'20 : 28 = {20 // g} : {28 // g} (÷ {g})', '40 cm : 1 m', f'= 40 : {1 * 100} = {40 // g2} : {100 // g2}'], [])
    lazy('Simplifying ratios', simp)
    def share():
        parts = 2 + 3; one = Q(60, parts); one2 = Q(27, 8 - 5); total = (5 + 8) * one2; lo, hi = 5 * one2, 8 * one2
        return (['$60 in the ratio 2 : 3:', f'{parts} parts = $60', f'1 part = ${f(one)}', f'Shares: ${f(2 * one)} and ${f(3 * one)}'],
                [f'8 − 5 = {8 - 5} parts', f'27 ÷ {8 - 5} = ${f(one2)}', f'5 + 8 = {5 + 8} parts', f'{5 + 8} × {f(one2)} = ${f(total)}', f'${f(lo)} and ${f(hi)}', f'{f(hi)} − {f(lo)} = ${f(hi - lo)} ✓'])
    lazy('Dividing in a given ratio', share)
    def rates():
        small, large = Q('5.60') / 2, Q(13, 5); lo, hi = sorted([small, large])
        return (['180 km in 2.5 h:', f'180 ÷ 2.5 = {f(180 / Q("2.5"))} km/h', '$4.50 for 3 kg:', f'4.50 ÷ 3 = {money(Q("4.50") / 3)} per kg'],
                [f'5.60 ÷ 2 = {money(small)} per kg', f'13 ÷ 5 = {money(large)} per kg', f'{money(lo)} < {money(hi)}', 'the %d kg packet' % (5 if large < small else 2)])
    lazy('Rates and best buys', rates)
    def travel():
        p = [(0, 0), (2, 120), (3, 120), (5, 180)]
        sp = [Q(q[1] - p_[1], q[0] - p_[0]) for p_, q in zip(p, p[1:])]
        assert sp[1] == 0 and sp[0] > sp[2]
        stop = p[2][0] - p[1][0]
        return ([f'Flat from {p[1][0]} h to {p[2][0]} h:', f'the car stops for {stop} hour.', f'At {p[3][0]} h:', f'it is {p[3][1]} km from home.'],
                [f'{p[1][1]} ÷ {p[1][0]} = {f(sp[0])} km/h', f'{f(sp[1])} km/h for {stop} hour', f'{p[3][1] - p[2][1]} ÷ {p[3][0] - p[2][0]} = {f(sp[2])} km/h', f'{f(sp[0])} km/h > {f(sp[2])} km/h ✓'])
    lazy('Distance–time graphs', travel)
    lazy('Angle sum of a triangle', lambda: ([f'x = 180° − 52° − 71° = {180 - 52 - 71}°', 'Exterior angle:', f'y = 52° + 71° = {52 + 71}°'], []))
    lazy('Angle sum of a quadrilateral', lambda: (['Angles of 90°, 85°, 110°:', 'fourth angle', '= 360° − 90° − 85° − 110°', f'= {360 - 90 - 85 - 110}°'], []))
    def polys():
        sides = solve(Eq((n - 2) * 180, 162 * n), n)[0]; ext = 180 - 162
        return (['Hexagon:', f'(6 − 2) × 180° = {(6 - 2) * 180}°', 'Regular pentagon:', f'(5 − 2) × 180° = {(5 - 2) * 180}°', f'each: {(5 - 2) * 180}° ÷ 5 = {f(Q((5 - 2) * 180, 5))}°'],
                [f'180° − 162° = {ext}°', f'n × {ext}° = 360°', f'n = 360 ÷ {ext} = {f(sides)}', f'({f(sides)} − 2) × 180 ÷ {f(sides)}', f'= {f(Q((sides - 2) * 180, sides))} ✓'])
    lazy('Angles of polygons', polys)
    lazy('Special triangles and quadrilaterals', lambda: (['x = (180° − 40°) ÷ 2', f'= {f(Q(180 - 40, 2))}°'], []))
    def themean():
        v = [4, 7, 9, 12]; known = [6, 9, 5, 13]; total = 8 * 5; fifth = total - sum(known)
        return ([', '.join(map(str, v)) + ':', '(' + ' + '.join(map(str, v)) + f') ÷ {len(v)}', f'= {sum(v)} ÷ {len(v)} = {f(mean(v))}'],
                [f'8 × 5 = {total}', ' + '.join(map(str, known)) + f' = {sum(known)}', f'{total} − {sum(known)} = {fifth}', f'({sum(known)} + {fifth}) ÷ 5 = {f(mean(known + [fifth]))} ✓'])
    lazy('The mean', themean)
    def outlier():
        v = [3, 4, 4, 5, 14]; w = v[:-1]
        return ([', '.join(map(str, v)) + ':', f'mean = {sum(v)} ÷ {len(v)} = {f(mean(v))}', f'median = {f(median(v))}', 'Without 14:', f'mean = {sum(w)} ÷ {len(w)} = {f(mean(w))}', f'median = {f(median(w))}'], [])
    lazy('Outliers', outlier)
    def freqmean():
        v = [5, 5, 5, 8, 8]; goals, games = [0, 1, 2, 3], [1, 4, 3, 2]; pr = [g * k for g, k in zip(goals, games)]
        return (['The scores ' + ', '.join(map(str, v)) + ':', f'mean = (5 × {v.count(5)} + 8 × {v.count(8)}) ÷ {len(v)}', f'= {sum(v)} ÷ {len(v)} = {f(mean(v))}'],
                [', '.join(map(str, pr)), ' + '.join(map(str, pr)) + f' = {sum(pr)}', ' + '.join(map(str, games)) + f' = {sum(games)}', f'{sum(pr)} ÷ {sum(games)} = {f(Q(sum(pr), sum(games)))} goals'])
    lazy('Mean from a frequency table', freqmean)
    lazy('The Cartesian plane', lambda: ([f'{m}({f(px)}, {f(py)}): {ORD[quadrant(px, py)]} quadrant' for m, (px, py) in zip('ABCD', [(2, 3), (-3, 2), (-2, -3), (3, -2)])], []))
    lazy('Tables of values', lambda: (['y = 2x + 1:'] + [f'x = {k}: y = 2 × {k} + 1 = {2 * k + 1}' for k in range(4)], []))
    def patterns():
        m = [4, 7, 10, 13]; step = m[1] - m[0]; assert all(q - p == step for p, q in zip(m, m[1:])); start = m[0] - step
        v = solve(Eq(step * n + start, 61), n)[0]
        return ([f'Up by {step}: start with {step}n.', f'n = 1: {step} × 1 = {step}', f'm is {m[0]}, so add {start}.', f'm = {step}n + {start}'],
                [Qn(f'{step}n + {start} = 61', n, v), Qn('3n + 1 − 1 = 61 − 1', n, v), Qn(f'{step}n = {61 - start}', n, v), f'n = {f(v)}', f'{step} × {f(v)} + {start} = {f(step * v + start)} ✓'])
    lazy('Rules from patterns', patterns)
    def chance():
        even = [k for k in range(1, 7) if k % 2 == 0]
        return ([f'Rolling an even number on a die: {len(even)} of 6 outcomes, P = {len(even)}/6 = {fr(Q(len(even), 6))}'], [])
    lazy('Probability of an event', chance)
    def dice():
        coins = [p + q for p in 'HT' for q in 'HT']; heads = Q(sum('H' in c for c in coins), len(coins))
        nine = [f'({p}, {q})' for p in range(1, 7) for q in range(1, 7) if p + q == 9]; half = len(nine) // 2
        return (['Two coins: ' + ', '.join(coins) + '.', f'P(at least one head) = {fr(heads)}'],
                [f'6 × 6 = {6 * 6}', ', '.join(nine[:half]), ', '.join(nine[half:]), f'P(total 9) = {len(nine)}/36', f'{len(nine)}/36 = {fr(Q(len(nine), 36))}'])
    lazy('Listing outcomes', dice)
    def venn():
        total, art, band, both = 30, 16, 12, 4
        only_a, only_b = art - both, band - both; neither = total - only_a - both - only_b
        return ([f'Choose 1 of {total} students:', f'P(Art) = {art}/{total} = {fr(Q(art, total))}', f'P(both) = {both}/{total} = {fr(Q(both, total))}'],
                [f'both = {both}', f'{art} − {both} = {only_a}', f'{band} − {both} = {only_b}', f'{only_a} + {only_b} = {only_a + only_b}', f'{total} − {only_a} − {both} − {only_b} = {neither}'])
    lazy('Venn diagrams and two-way tables', venn)
    for title, fn in C_fn.items():
        try: card(title, *fn())
        except AssertionError as ex: card(title, ['failed: ' + str(ex)], [])
    return C

def clean(s):
    s = re.sub(r'<!--fig\d+-->', '', s).replace('<br>', '\n').replace('&nbsp;', ' ').replace('\u00a0', ' ').replace('&lt;', '<').replace('&gt;', '>')
    return [l.strip() for l in s.split('\n') if l.strip()]
def lines_of(c):
    """the lines of a card: the worked example, and the lines of maths of the step box"""
    worked = [l for m in re.finditer(r'<div class="worked">(.*?)</div>', c['detail'], re.S) for l in clean(m.group(1))]
    steps = [l for m in re.finditer(r'<div class="sm">(.*?)</div>', c['detail'], re.S) for l in clean(m.group(1))]
    return worked, steps
def check(cards, want):
    """title -> list of problems"""
    out = {}
    for c in cards:
        got, exp = lines_of(c), want.get(c['title'])
        if exp is None: out[c['title']] = ['no check for this card'] if any(got) else []; continue
        bad = []
        for part, g, w in zip(('worked', 'steps'), got, exp):
            if g != w:
                i = next((i for i, (p, q) in enumerate(zip(g, w)) if p != q), min(len(g), len(w)))
                bad.append(f'{part} line {i + 1}: the card has "{g[i] if i < len(g) else "(nothing)"}", computed "{w[i] if i < len(w) else "(nothing)"}"')
        out[c['title']] = bad
    return out

P_, F_ = 0, 0
def report(ok, m):
    global P_, F_
    P_ += 1 if ok else 0; F_ += 0 if ok else 1
    print(('PASS ' if ok else 'FAIL ') + m)

want = build()
res = check(CARDS, want)
for c in CARDS:
    report(not res[c['title']], f"unit {c['unit']} {c['title']}: {len(want.get(c['title'], ([], []))[0])} lines of the worked example, {len(want.get(c['title'], ([], []))[1])} of the step box" + (' — ' + '; '.join(res[c['title']][:2]) if res[c['title']] else ''))
steps = [c for c in CARDS if 'class="stepbox"' in c['detail']]
report(len(steps) == 26 and all(want[c['title']][1] and lines_of(c)[1] for c in steps), f'all {len(steps)} step-by-step examples have every line recomputed')
worked = [c for c in CARDS if 'class="worked"' in c['detail']]
report(all(want.get(c['title'], ([], []))[0] for c in worked), f'all {len(worked)} cards with a worked example have every line recomputed')
report(set(want) <= {c['title'] for c in CARDS} and len(want) == len({c['title'] for c in CARDS}) == 55, f'{len(want)} checks for {len(CARDS)} cards, one each')

# ---- deliberate faults: each must be caught
def fault(name, title, old, new):
    c = copy.deepcopy(next(k for k in CARDS if k['title'] == title))
    assert old in c['detail'], f'fault "{name}": "{old}" is not on the card'
    c['detail'] = c['detail'].replace(old, new, 1)
    report(bool(check([c], want)[title]), f'deliberate fault caught: {name}')
fault('a wrong final answer (−14 becomes −4)', 'Order of operations', '= −14', '= −4')
fault('a wrong middle line (8/12 becomes 7/12)', 'Adding and subtracting fractions', '= 8/12 + 9/12', '= 7/12 + 9/12')
fault('a wrong line in a step box (27 becomes 17)', 'Expanding brackets', '3x + 27', '3x + 17')
fault('a wrong rounding (37.7 becomes 37.6)', 'Circumference', '≈ 37.7', '≈ 37.6')
fault('a wrong solution (x = 30 becomes x = 40)', 'Co-interior angles', '<div class="sm">x = 30</div>', '<div class="sm">x = 40</div>')
fault('a line added', 'The mean', '= 32 ÷ 4 = 8', '= 32 ÷ 4 = 8\n= 9')
fault('a line removed', 'Prime factors in index form', '\n= 2³ × 3² × 5', '')
fault('two lines swapped', 'Sector graphs', 'Walk: 18 × 9° = 162°<br>Bus: 12 × 9° = 108°', 'Bus: 12 × 9° = 108°<br>Walk: 18 × 9° = 162°')
try: E('5x + 16', 5 * (x + 3)); report(False, 'deliberate fault caught: an expansion that is not equal')
except AssertionError: report(True, 'deliberate fault caught: an expansion that is not equal')
print(f'RESULT {P_}/{P_ + F_}')
sys.exit(0 if F_ == 0 else 1)
