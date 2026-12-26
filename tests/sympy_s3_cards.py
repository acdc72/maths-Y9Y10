"""Stage 3 Summary cards (PR "s3-summary-cards"): every worked example and every step-by-step example of tests/s3-cards.jsonl is recomputed here.

For each card the expected lines are built from the numbers of the problem: every result is computed by this script with sympy (never copied from the card),
counts are counted one by one, and the lines of the card (the worked example, and each line of maths of the step box) must be exactly the expected lines, in
order, so no line of the card goes unchecked. All 20 step-by-step examples and every worked example are covered.
Deliberate faults (always run): a wrong final answer, a wrong middle line, a wrong count, a wrong time, a line added, a line removed, two lines swapped.
Usage: python tests/sympy_s3_cards.py        (from the repo root or tests/)
"""
import copy, json, os, re, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
from sympy import Rational as Q, S, lcm

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = [json.loads(l) for l in open(os.path.join(HERE, 's3-cards.jsonl'), encoding='utf-8').read().strip().split('\n')]
for c in CARDS: c['title'] = c['title'].replace('\u202f', ' ')      # thousands are written with a narrow no-break space

def f(v):
    """a number as the cards write it: a space between thousands from 1 000, a true minus sign"""
    v = S(v)
    if v.is_Integer:
        t = f'{abs(int(v)):,}'.replace(',', ' ')
    else:
        t = ('%.12f' % abs(float(v))).rstrip('0')
        assert Q(t) == abs(v), f'{v} is not a short decimal'
    return ('−' if v < 0 else '') + t
def D(s): return Q(s)                                   # an exact decimal
def fr(v, den=None):
    v = Q(v)
    if den:
        n = v * den; assert n.q == 1, f'{v} has no denominator {den}'
        return f'{n.p}/{den}'
    return f'{v.p}/{v.q}'
def mixed(v):
    v = Q(v); w = v.p // v.q; return f'{w} {fr(v - w)}'
def money(v): return '$' + ('%.2f' % float(v) if not S(v).is_Integer else f(v))
def words(n):
    one = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
    ten = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()
    def under1000(k):
        out = []
        if k >= 100: out.append(one[k // 100] + ' hundred'); k %= 100; out += ['and'] if k else []
        if k >= 20: out.append(ten[k // 10 - 2] + ('-' + one[k % 10] if k % 10 else ''))
        elif k: out.append(one[k])
        return ' '.join(out)
    m, t, u = n // 10**6, n // 1000 % 1000, n % 1000
    s = under1000(m) + ' million, ' + under1000(t) + ' thousand'
    return s + (' and ' if u < 100 else ', ') + under1000(u)
def mins(t): h, m = map(int, t.split(':')); return 60 * h + m
def clock(x): return '%02d:%02d' % (x // 60 % 24, x % 60)
def dur(x): h, m = divmod(x, 60); return ' '.join(([f'{h} h'] if h else []) + ([f'{m} min'] if m else []))
def h12(t):
    h, m = divmod(mins(t), 60); return f'{h % 12 or 12}:{m:02d} {"am" if h < 12 else "pm"}'
def move(p, dx, dy): return (p[0] + dx, p[1] + dy)
def P(p): return f'({f(p[0])}, {f(p[1])})'
def quad(p): return ['first', 'second', 'third', 'fourth'][0 if p[0] > 0 < p[1] else 1 if p[0] < 0 < p[1] else 2 if p[0] < 0 > p[1] else 3]

def build():
    """title -> a function giving (worked lines, step-by-step lines)"""
    C = {}
    def card(title):
        def deco(fn):
            assert title not in C
            C[title] = fn
            return fn
        return deco

    @card('Place value to millions')
    def _():
        n = 3405020; parts = [d * 10**i for i, d in enumerate(map(int, str(n)[::-1])) if d][::-1]
        assert sum(parts) == n
        return [f(n), '= ' + ' + '.join(map(f, parts)), '= ' + words(n)], []
    @card('Rounding')
    def _():
        n = 58271; r = ((n + 500) // 1000) * 1000
        near = [k for k in range(6000, 7000) if (k + 50) // 100 * 100 == 6300]     # every whole number that rounds to 6 300
        top = max(near); half = top + 1
        assert (half + 50) // 100 * 100 == 6400 and top // 10 % 10 == 4
        return ([f'Round {f(n)} to the nearest thousand.', f'The hundreds digit is {n // 100 % 10}, so round down.', f'{f(n)} → {f(r)}'],
                [f'{f(6300)} and {f(6400)}', f'halfway: {f(Q(6300 + 6400, 2))}', f'{f(half)} → {f(6400)}', f'{f(half)} − 1 = {f(top)}', f'{f(top)} → {f((top + 50) // 100 * 100)} ✓'])
    @card('Count the opposite')
    def _():
        has5 = sum('5' in str(k) for k in range(1, 101)); no5 = sum('5' not in str(k) for k in range(0, 100))
        assert 100 - no5 == has5 and no5 == 9 * 9 and sum('5' not in str(k) for k in range(1, 101)) == no5
        no7 = sum('7' not in str(k) for k in range(0, 200)); has7 = sum('7' in str(k) for k in range(1, 201))
        assert no7 == 2 * 9 * 9 and sum('7' not in str(k) for k in range(1, 201)) == no7 and 200 - no7 == has7
        return (['How many numbers from 1 to 100 have a 5?', f'No 5 in 0 to 99: 9 tens digits × 9 ones digits = {no5} (0 is one of them)', f'swap 0 for 100: {no5} numbers from 1 to 100 have no 5', f'100 − {no5} = {has5}'],
                [f'2 × 9 × 9 = {no7}', f'still {no7} numbers with no 7', f'200 − {no7} = {has7}', f'{has7} numbers have the digit 7'])
    @card('Negative numbers')
    def _():
        a, b = -6, -2
        return [f'{f(a)} or {f(b)}: which is smaller?', f'{f(a)} is {0 - a} steps left of 0; {f(b)} is {0 - b} steps left', f'so {f(min(a, b))} is smaller'], []
    @card('Temperature changes')
    def _():
        return ['−4 °C, then 9 degrees warmer:', f'−4 + 9 = {f(-4 + 9)}', f'so it is {f(-4 + 9)} °C'], []
    @card('Thousandths')
    def _():
        return [f'0.3 + 0.07 + 0.005 = {f(D("0.3") + D("0.07") + D("0.005"))}'], []
    @card('Halfway on a number line')
    def _():
        a, b = D('0.4'), D('0.5')
        return ['Halfway between 0.4 and 0.5:', '0.40 and 0.50', f'halfway is {f((a + b) / 2)}'], []
    @card('Per cent means out of 100')
    def _():
        return [f'35% = 35/100 = {f(Q(35, 100))}'], []
    @card('Benchmark percentages')
    def _():
        p = Q(25, 100); assert p == Q(1, 4)
        return ['25% of 48', f'= {fr(p)} of 48', f'= 48 ÷ {p.q} = {f(p * 48)}'], []
    @card('Discounts')
    def _():
        d = Q(30, 100) * 70; a = Q(20, 100) * 90; new = 90 - a; b = Q(25, 100) * new; end = new - b; one = Q(45, 100) * 90
        assert end != 90 - one
        return (['$70 with 30% off', f'30% of $70 = {money(d)}', f'$70 − {money(d)} = {money(70 - d)}'],
                [f'20% of $90 = {money(a)}', f'$90 − {money(a)} = {money(new)}', f'25% of {money(new)} = {money(b)}', f'{money(new)} − {money(b)} = {money(end)}', f'45% of $90 = {money(one)}', f'$90 − {money(one)} = {money(90 - one)}'])
    @card('Bar model: sum and difference')
    def _():
        big = Q(500 + 120, 2); small = big - 120; assert big + small == 500
        ben = Q(84 - 18, 2); ana = ben + 18
        return (['They add to 500 and differ by 120.', f'larger = (500 + 120) ÷ 2 = {f(big)}', f'smaller = {f(big)} − 120 = {f(small)}'],
                [f'84 − 18 = {84 - 18}', f'Ben: {84 - 18} ÷ 2 = {f(ben)}', f'Ana: {f(ben)} + 18 = {f(ana)}', f'{f(ana)} + {f(ben)} = {f(ana + ben)} ✓'])
    @card('Lowest common multiple')
    def _():
        def upto(k, top): return [str(m) for m in range(k, top + 1, k)]
        l, L = lcm(4, 6), lcm(9, 12); t = clock(mins('09:00') + L)
        return ([f'Multiples of 4: {", ".join(upto(4, 16))}, …', f'Multiples of 6: {", ".join(upto(6, l))}, …', f'LCM = {l}'],
                [", ".join(upto(9, L)) + ', …', ", ".join(upto(12, L)) + ', …', f'LCM = {L}', f'{L} minutes after 9:00 am', f'= {h12(t)}'])
    @card('Written multiplication')
    def _():
        a, b = 346 * 20, 346 * 7; assert a + b == 346 * 27
        return ['346 × 27', '= 346 × 20 + 346 × 7', f'= {f(a)} + {f(b)}', f'= {f(346 * 27)}'], []
    @card('× and ÷ by 10, 100, 1 000')
    def _():
        return [f'4.75 × 100 = {f(D("4.75") * 100)}', f'36 ÷ 1 000 = {f(Q(36, 1000))}'], []
    @card('Order of operations')
    def _():
        v = S(8 + 6 * 3 - 4); br = 9 + 4; m = br * 3; s = 60 - m; e = s + 5; assert e == 60 - (9 + 4) * 3 + 5
        return (['8 + 6 × 3 − 4', f'= 8 + {6 * 3} − 4', f'= {v}'], [f'60 − {br} × 3 + 5', f'60 − {m} + 5', f'{s} + 5', f'{e}'])
    @card('Comparing fractions')
    def _():
        assert Q(3, 7) < Q(5, 7) and Q(2, 5) > Q(2, 9)
        return ['3/7 < 5/7 (same sevenths, 3 parts < 5 parts)', '2/5 > 2/9 (fifths are bigger than ninths)'], []
    @card('Benchmark fractions')
    def _():
        assert Q(3) < Q(7, 2) and Q(3, 7) < Q(1, 2)
        return [f'3/7: half of 7 is {f(Q(7, 2))}, and 3 < {f(Q(7, 2))}, so 3/7 < 1/2.', f'9/10 is {fr(1 - Q(9, 10))} away from 1.'], []
    @card('Adding with the same denominator')
    def _():
        return [f'4/7 + 2/7 = {fr(Q(4, 7) + Q(2, 7), 7)}', f'10/11 − 3/11 = {fr(Q(10, 11) - Q(3, 11), 11)}'], []
    @card('More than one whole')
    def _():
        v = Q(3, 5) + Q(4, 5)
        return [f'3/5 + 4/5 = {fr(v, 5)}', f'{fr(v, 5)} = 5/5 + {fr(v - 1, 5)} = {mixed(v)}'], []
    @card('Related denominators')
    def _():
        a, b = Q(1, 2) + Q(3, 8), Q(3, 4) - Q(1, 8); den = lcm(lcm(4, 6), 2); r = Q(3, 4) + Q(1, 6) - Q(1, 2)
        t = [fr(v, den) for v in (Q(3, 4), Q(1, 6), Q(1, 2))]
        return ([f'1/2 + 3/8 = {fr(Q(1, 2), 8)} + 3/8 = {fr(a, 8)}', f'3/4 − 1/8 = {fr(Q(3, 4), 8)} − 1/8 = {fr(b, 8)}'],
                [f'{den}', f'3/4 = {t[0]}', f'1/6 = {t[1]}', f'1/2 = {t[2]}', f'{t[0]} + {t[1]} − {t[2]} = {fr(r, den)}', f'The answer is {fr(r)}'])
    @card('Fraction of an amount')
    def _():
        one = Q(28, 4)
        return ['3/4 of 28', f'1/4 of 28 = 28 ÷ 4 = {f(one)}', f'3/4 of 28 = 3 × {f(one)} = {f(Q(3, 4) * 28)}'], []
    @card('Working backwards from a fraction')
    def _():
        whole = 18 / Q(2, 3); left = 1 - Q(3, 5); book = 48 / left; fifth = book / 5; read = Q(3, 5) * book
        return (['2/3 of a number is 18.', f'1/3 is {f(18 / S(2))}.', f'The number is 3 × {f(18 / S(2))} = {f(whole)}.'],
                [f'1 − 3/5 = {fr(left)}', f'{fr(left)} of the book = 48 pages', f'1/5 = 48 ÷ {left.p} = {f(fifth)} pages', f'5 × {f(fifth)} = {f(book)} pages', f'3/5 of {f(book)} = {f(read)}', f'{f(book)} − {f(read)} = {f(book - read)} ✓'])
    @card('Reading coordinates')
    def _():
        return [f'A point 7 across and 3 up is at {P((7, 3))}.', f'The origin is {P((0, 0))}.'], []
    @card('Moving a point')
    def _():
        p = move((6, 1), 0, 4)
        return [f'{P((6, 1))} moved 4 up', '= (6, 1 + 4)', f'= {P(p)}'], []
    @card('Shapes on a grid')
    def _():
        A, B, Cc = (3, 2), (7, 2), (7, 5); d = (A[0], Cc[1])
        return [f'Rectangle: A{P(A)}, B{P(B)}, C{P(Cc)}.', f'D has the x of A and the y of C: D{P(d)}.'], []
    @card('Four quadrants')
    def _():
        B, Dd = (-4, 1), (5, -3)
        return [f'B{P(B)}: {-B[0]} left, {B[1]} up, in the {quad(B)} quadrant.', f'D{P(Dd)}: {Dd[0]} right, {-Dd[1]} down, in the {quad(Dd)} quadrant.'], []
    @card('Moving across an axis')
    def _():
        p = move((4, 2), 0, -6)
        return [f'{P((4, 2))} moved 6 down', f'y = 2 − 6 = {f(p[1])}', f'So {P(p)}'], []
    @card('Reflecting in an axis')
    def _():
        p = (4, -3)
        return [f'P{P(p)} reflected in the x-axis is Q{P((p[0], -p[1]))}.', f'P{P(p)} reflected in the y-axis is R{P((-p[0], p[1]))}.'], []
    @card('Converting lengths')
    def _():
        return [f'2.6 km = 2.6 × 1 000 = {f(D("2.6") * 1000)} m', f'380 cm = 380 ÷ 100 = {f(Q(380, 100))} m'], []
    @card('Perimeter')
    def _():
        return ['Rectangle 13 cm by 6 cm:', f'2 × (13 + 6) = 2 × {13 + 6} = {2 * (13 + 6)} cm'], []
    @card('Shapes with missing sides')
    def _():
        a, b = 14 - 5, 13 - 6; per = 14 + 6 + a + b + 5 + 13; assert per == 2 * (14 + 13) and 7 + 4 == 11
        return (['L-shape: bottom 11 m, top 7 m, inner step 4 m (7 + 4 = 11).', f'Perimeter = 2 × (11 + 8) = {2 * (11 + 8)} m'],
                [f'a = 14 − 5 = {a} cm', f'b = 13 − 6 = {b} cm', f'14 + 6 + {a} + {b} + 5 + 13', f'{per} cm'])
    @card('Types of angles')
    def _():
        kind = lambda a: 'acute' if a < 90 else 'obtuse' if 90 < a < 180 else 'reflex' if 180 < a < 360 else '?'
        return [f'{a}°: {kind(a)}' for a in (70, 130, 240)], []
    @card('Angles on a straight line')
    def _():
        return ['On a straight line, 64° and a.', f'a = 180° − 64° = {180 - 64}°'], []
    @card('Angles at a point')
    def _():
        a = 180 - 52
        assert 52 + a + 52 + a == 360
        return (['At a point: 105°, 118° and x.', f'x = 360° − 105° − 118° = {360 - 105 - 118}°'],
                [f'a = 180° − 52° = {a}°', 'b = 52°', f'c = {a}°', f'52 + {a} + 52 + {a} = {52 + a + 52 + a} ✓'])
    @card('Triangles')
    def _():
        side = lambda s: ['scalene', 'isosceles', 'equilateral'][3 - len(set(s))]
        ang = (35, 55, 90); assert sum(ang) == 180 and len(set(ang)) == 3 and 90 in ang
        return [f'Sides 7 cm, 7 cm, 5 cm: {side((7, 7, 5))}.', 'Angles 35°, 55°, 90°: right-angled scalene.'], []
    @card('Quadrilaterals')
    def _():
        return ['A square is a special rectangle and a special rhombus.'], []
    def axes(n):
        """lines of symmetry of a regular n-gon: count the reflections i -> k - i of its corners"""
        return sum({(k - i) % n for i in range(n)} == set(range(n)) for k in range(n))
    @card('Line symmetry')
    def _():
        return [f'Equilateral triangle: {axes(3)} lines.', f'Square: {axes(4)} lines.', f'Regular pentagon: {axes(5)} lines.'], []
    @card('Transformations')
    def _():
        return ['Slide 4 squares right: translation.', 'Flip over a line: reflection.', f'Quarter turn: rotation of {360 // 4}°.'], []
    @card('Area of a rectangle')
    def _():
        return [f'9 cm × 6 cm = {sum(1 for _r in range(6) for _c in range(9))} cm²'], []
    @card('Square units')
    def _():
        a = 250 * 200; ha = 10000; km = D('1.4') * 1000; b = km * 300
        return (['A field 250 m by 200 m:', f'250 × 200 = {f(a)} m²', f'{f(a)} ÷ {f(ha)} = {f(Q(a, ha))} ha'],
                [f'1.4 km = {f(km)} m', f'{f(km)} × 300 = {f(b)} m²', f'{f(b)} ÷ {f(ha)} = {f(b / ha)} ha'])
    @card('Subtract areas')
    def _():
        w, h = 9 + 1 + 1, 5 + 1 + 1
        ring = sum(1 for x in range(w) for y in range(h) if not (1 <= x < 10 and 1 <= y < 6))      # 1 m squares of the path, counted
        assert ring == w * h - 45
        return (['A garden 10 m by 7 m has a pond 6 m by 3 m.', f'Garden: 10 × 7 = {10 * 7} m²', f'Pond: 6 × 3 = {6 * 3} m²', f'Left: {10 * 7} − {6 * 3} = {10 * 7 - 6 * 3} m²'],
                [f'9 + 1 + 1 = {w} m', f'5 + 1 + 1 = {h} m', f'{w} × {h} = {w * h} m²', f'9 × 5 = {9 * 5} m²', f'{w * h} − {9 * 5} = {ring} m²'])
    @card('Area of a parallelogram')
    def _():
        return ['Base 11 cm, height 4 cm:', f'11 × 4 = {11 * 4} cm²'], []
    @card('Area of a triangle')
    def _():
        h = Q(40 * 2, 10)
        return (['Base 12 cm, height 7 cm:', f'12 × 7 = {12 * 7}', f'{12 * 7} ÷ 2 = {f(Q(12 * 7, 2))} cm²'],
                [f'40 × 2 = {40 * 2} cm²', f'{40 * 2} ÷ 10 = {f(h)} cm', f'10 × {f(h)} ÷ 2 = {f(10 * h / 2)} ✓'])
    @card('Split and rearrange')
    def _():
        a, b = 7 * 5, Q(7 * 4, 2)
        return (['A rectangle 7 cm by 5 cm with a triangle of base 7 cm and height 4 cm on top:', f'7 × 5 = {a}', f'7 × 4 ÷ 2 = {f(b)}', f'{a} + {f(b)} = {f(a + b)} cm²'], [])
    @card('Which height?')
    def _():
        return ['Base 6 cm, height 5 cm (outside the triangle):', f'6 × 5 ÷ 2 = {f(Q(6 * 5, 2))} cm²'], []
    @card('Prisms')
    def _():
        n = 5; top = [('t', i) for i in range(n)]; bot = [('b', i) for i in range(n)]
        edges = [(e[i], e[(i + 1) % n]) for e in (top, bot) for i in range(n)] + list(zip(top, bot)); faces = [top, bot] + [[i] for i in range(n)]
        return ['Pentagonal prism (n = 5):', f'faces 5 + 2 = {len(faces)}', f'edges 3 × 5 = {len(edges)}', f'vertices 2 × 5 = {len(top + bot)}'], []
    @card('Pyramids')
    def _():
        n = 3; base = list(range(n)); edges = [(i, (i + 1) % n) for i in base] + [(i, 'apex') for i in base]
        return ['Triangular pyramid (n = 3):', f'faces 3 + 1 = {1 + len(base)}', f'edges 2 × 3 = {len(edges)}', f'vertices 3 + 1 = {len(base) + 1}'], []
    @card('Nets')
    def _():
        return ['A triangular prism has 2 triangles and 3 rectangles.', f'Its net has 2 + 3 = {2 + 3} shapes.'], []
    @card('Visualise')
    def _():
        n = 4; painted = [sum(c in (0, n - 1) for c in (x, y, z)) for x in range(n) for y in range(n) for z in range(n)]     # every small cube
        k = [painted.count(i) for i in range(4)]
        assert sum(k) == n ** 3
        return ([f'A 4 × 4 × 4 cube is painted and cut up.', f'Corner cubes have 3 painted faces: there are {k[3]} corners.'],
                [f'{k[3]} cubes', f'12 × 2 = {k[2]} cubes', f'6 × 4 = {k[1]} cubes', f'2 × 2 × 2 = {k[0]} cubes', f'{k[3]} + {k[2]} + {k[1]} + {k[0]} = {sum(k)} ✓'])
    @card('Volume of a rectangular prism')
    def _():
        return ['6 cm × 4 cm × 3 cm', f'6 × 4 = {6 * 4} cubes in each layer', f'{6 * 4} × 3 = {6 * 4 * 3} cm³'], []
    @card('Volume and capacity')
    def _():
        v = 40 * 30 * 25; l = D('0.6') * 100; w = l * 40 * 35
        return (['A tank 40 cm × 30 cm × 25 cm:', f'40 × 30 × 25 = {f(v)} cm³', f'= {f(v)} mL', f'= {f(Q(v, 1000))} L'],
                [f'0.6 m = {f(l)} cm', f'{f(l)} × 40 × 35 = {f(w)} cm³', f'{f(w)} mL', f'{f(w / 1000)} L'])
    @card('Displacement')
    def _():
        rise = D('16.5') - 14; base = 40 * 25
        return (['Container 20 cm by 15 cm, the water rises 3 cm:', f'20 × 15 × 3 = {20 * 15 * 3} cm³'],
                [f'16.5 − 14 = {f(rise)} cm', f'40 × 25 × {f(rise)}', f'{f(base)} × {f(rise)} = {f(base * rise)} cm³'])
    def legs(times):
        return [(a, b, (mins(b) - mins(a)) % 1440) for a, b in zip(times, times[1:])]
    @card('Duration')
    def _():
        a = legs(['09:35', '10:00', '13:00', '13:10']); total = sum(x[2] for x in a); assert total == mins('13:10') - mins('09:35')
        b = legs(['22:35', '23:00', '00:00', '05:00', '05:20']); tb = sum(x[2] for x in b); assert tb == (mins('05:20') - mins('22:35')) % 1440
        hours = ' + '.join(dur(x[2]) for x in b if x[2] >= 60) + ' + ' + ' + '.join(dur(x[2]) for x in b if x[2] < 60)
        return (['09:35 to 13:10'] + [f'{p} → {q}: {dur(d)}' for p, q, d in a] + [f'Total: {dur(total)}'],
                [f'{p} → {q}: {dur(d)}' for p, q, d in b] + [hours, f'= {dur(tb)}'])
    BUS = [['08:15', '08:34', '09:02'], ['08:50', '09:09', '09:37'], ['09:30', '09:49', '10:17']]
    @card('Timetables')
    def _():
        d = mins(BUS[0][2]) - mins(BUS[0][0]); first = mins('09:00') - mins(BUS[0][0])
        ok = [i for i, b in enumerate(BUS) if mins(b[2]) <= mins('09:45')]; last = max(ok)
        assert last == 1
        return ([f'Bus 1 leaves at {BUS[0][0]} and reaches the school at {BUS[0][2]}.', f'{BUS[0][0]} → 09:00: {first} min, then {d - first} min: {d} min'],
                [', '.join(b[2] for b in BUS), BUS[last][2], f'Library: {BUS[last][1]}', f'Bus {last + 2} is at School at {BUS[last + 1][2]}', 'This is too late.'])
    @card('Scales')
    def _():
        marks = list(range(0, 81, 20))
        return [f'The scale goes {", ".join(map(str, marks))}.', f'A bar halfway between 60 and 80 shows {f(Q(60 + 80, 2))}.'], []
    @card('Picture graphs with a key')
    def _():
        return ['Key: 1 symbol = 8 books.', f'2½ symbols: 2 × 8 + 4 = {f(Q(5, 2) * 8)} books'], []
    @card('Line graphs')
    def _():
        ch = 20 - 12; t = (13 - 9); drop = 23 - 8; hrs = 6 - 1; rate = Q(drop, hrs)
        return (['12 °C at 9 am and 20 °C at 1 pm:', f'20 − 12 = {ch} °C in {t} hours', f'{ch} ÷ {t} = {f(Q(ch, t))} °C each hour'],
                [f'23 − 8 = {drop} °C', f'1 pm to 6 pm is {hrs} hours', f'{drop} ÷ {hrs} = {f(rate)} °C each hour', f'23 − 2 × {f(rate)} = {f(23 - 2 * rate)} °C'])
    @card('Timelines')
    def _():
        marks = list(range(0, 9, 2))
        return [f'Marks every {marks[1] - marks[0]} years, numbered {", ".join(map(str, range(0, 9, 4)))}.', f'A dot one mark after 4 is at {marks[marks.index(4) + 1]}.'], []
    @card('Probability from 0 to 1')
    def _():
        die = range(1, 7); p = lambda test: Q(sum(map(test, die)), len(die))
        even = p(lambda k: k % 2 == 0); assert even == Q(1, 2)
        return (['A normal die:', f'P(7) = {p(lambda k: k == 7)} (impossible)', f'P(a number less than 7) = {p(lambda k: k < 7)} (certain)', f'P(an even number) = {sum(k % 2 == 0 for k in die)}/{len(die)} = ½'], [])
    @card('The chance that something does not happen')
    def _():
        w = D('0.15'); r, b = D('0.2'), D('0.35'); g = 1 - (r + b)
        return (['P(win) = 0.15', f'P(not win) = 1 − 0.15 = {f(1 - w)}', f'As a percentage: 100% − {f(w * 100)}% = {f((1 - w) * 100)}%'],
                [f'{f(r)} + {f(b)} + P(green) = 1', f'{f(r)} + {f(b)} = {f(r + b)}', f'P(green) = 1 − {f(r + b)} = {f(g)}', f'{f(r)} + {f(b)} + {f(g)} = {f(r + b + g)} ✓'])
    return C

def clean(s): return s.replace('&lt;', '<').replace('&gt;', '>').replace('&nbsp;', ' ').replace('\u00a0', ' ').replace('\u202f', ' ').replace('&amp;', '&')
def lines_of(card):
    d = card['detail']
    worked = [x for m in re.findall(r'<div class="worked">([\s\S]*?)</div>', d) for x in clean(re.sub(r'<!--fig\d+-->', '', m)).split('\n') if x]
    steps = [x for m in re.findall(r'<div class="sm">([\s\S]*?)</div>', d) for x in clean(m).split('<br>')]
    return worked, steps

BUILD = build()
EXPECT = {t: fn() for t, fn in BUILD.items()}

def check(card):
    """the list of what is wrong with a card: its lines against the recomputed ones"""
    if card['title'] not in EXPECT: return ['no recomputation for this card']
    got, want, out = lines_of(card), EXPECT[card['title']], []
    for name, g, w in (('worked', got[0], want[0]), ('step', got[1], want[1])):
        if g != w:
            i = next((i for i, (a, b) in enumerate(zip(g, w)) if a != b), min(len(g), len(w)))
            out.append(f'{name} line {i + 1}: card "{g[i] if i < len(g) else "(none)"}", recomputed "{w[i] if i < len(w) else "(none)"}"')
    return out

res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

worked = [c for c in CARDS if 'class="worked"' in c['detail']]; stepped = [c for c in CARDS if 'class="stepbox"' in c['detail']]
ok(len(CARDS) == 60 and len(stepped) == 20 and set(EXPECT) == {c['title'] for c in CARDS}, f'{len(CARDS)} cards, {len(stepped)} step boxes; every card has its recomputation and there is no extra one')
for c in CARDS:
    bad = check(c)
    ok(not bad, f'unit {c["unit"]}, {c["title"]}: {len(lines_of(c)[0])} worked and {len(lines_of(c)[1])} step lines recomputed' + (' — ' + '; '.join(bad) if bad else ''))

# ---- deliberate faults: every one is caught
def fault(name, title, mutate):
    c = copy.deepcopy(next(c for c in CARDS if c['title'] == title)); before = c['detail']; mutate(c)
    ok(c['detail'] != before and check(c), 'deliberate fault: ' + name + ' is caught')
def sub(a, b): return lambda c: c.__setitem__('detail', c['detail'].replace(a, b, 1))
fault('a wrong final answer', 'Written multiplication', sub('= 9\u202f342', '= 9\u202f324'))
fault('a wrong middle line', 'Fraction of an amount', sub('28 ÷ 4 = 7', '28 ÷ 4 = 8'))
fault('a wrong count', 'Count the opposite', sub('200 − 162 = 38', '200 − 162 = 37'))
fault('a wrong time', 'Duration', sub('6 h 45 min', '6 h 35 min'))
fault('a line added', 'Perimeter', sub('38 cm</div>', '38 cm\n= 39 cm</div>'))
fault('a line removed', 'Rounding', lambda c: c.__setitem__('detail', re.sub(r'<br>halfway: [^<]*', '', c['detail'])))
fault('two lines swapped', 'Order of operations', lambda c: c.__setitem__('detail', c['detail'].replace('= 8 + 18 − 4\n= 22', '= 22\n= 8 + 18 − 4')))
fault('a wrong decimal', 'The chance that something does not happen', sub('= 1 − 0.55 = 0.45', '= 1 − 0.55 = 0.55'))

print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
