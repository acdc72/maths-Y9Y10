"""Stage 2 Summary cards (PR "s2-summary-cards"): every worked example and every step-by-step example of tests/s2-cards.jsonl is recomputed here.

For each card the expected lines are built from the numbers of the problem: every result is computed by this script with sympy or counted (never copied from
the card), and the lines of the card (the worked example, and each line of maths of the step box) must be exactly the expected lines, in order, so no line of
the card goes unchecked. All 17 step-by-step examples and every worked example are covered.
Deliberate faults (always run): a wrong final answer, a wrong middle line, a wrong count, a wrong time, a line added, a line removed, two lines swapped.
Usage: python tests/sympy_s2_cards.py        (from the repo root or tests/)
"""
import copy, json, os, re, sys
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
from sympy import Rational as Q, S

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = [json.loads(l) for l in open(os.path.join(HERE, 's2-cards.jsonl'), encoding='utf-8').read().strip().split('\n')]
for c in CARDS: c['title'] = c['title'].replace('\u202f', ' ')      # thousands are written with a narrow no-break space

def f(v):
    """a number as the cards write it: a space between thousands from 1 000, a true minus sign"""
    v = S(v)
    if v.is_Integer: t = f'{abs(int(v)):,}'.replace(',', ' ')
    else:
        t = ('%.12f' % abs(float(v))).rstrip('0')
        assert Q(t) == abs(v), f'{v} is not a short decimal'
    return ('−' if v < 0 else '') + t
def D(s): return Q(s)
def fr(v):
    v = Q(v); return f'{v.p}/{v.q}'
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
    return under1000(n // 1000) + ' thousand ' + under1000(n % 1000)
def digits(n, k): return [n // 10**i % 10 for i in range(k)][::-1]
DIRS = ['north', 'east', 'south', 'west']                                   # clockwise
def turn(d, quarters): return DIRS[(DIRS.index(d) + quarters) % 4]
def clock(m): return f'{(m // 60 - 1) % 12 + 1}:{m % 60:02d}'

def build():
    """title -> a function giving (worked lines, step-by-step lines)"""
    C = {}
    def card(title):
        def deco(fn):
            assert title not in C
            C[title] = fn
            return fn
        return deco

    @card('Thousands, hundreds, tens and ones')
    def _():
        d = [8, 3, 0, 5]; parts = [x * 10**(3 - i) for i, x in enumerate(d)]
        return [f'{d[0]} thousands, {d[1]} hundreds, {d[2]} tens and {d[3]} ones:', '= ' + ' + '.join(map(f, parts)), f'= {f(sum(parts))}'], []
    @card('Ordering numbers')
    def _():
        given = [2495, 2459, 2945]
        return [f'Order {", ".join(map(f, given))} from smallest to largest:', '= ' + ', '.join(map(f, sorted(given)))], []
    @card('Regrouping')
    def _():
        h, o = 17, 5; th, rest = divmod(h, 10); n = 4000 + h * 100 + o; d = digits(n, 4); assert d == [4 + th, rest, 0, o]
        return (['2 thousands and 14 hundreds:', f'= {f(2 * 1000)} + {f(14 * 100)}', f'= {f(2 * 1000 + 14 * 100)}'],
                [f'{h} hundreds', f'= {th} thousand {rest} hundreds', f'4 + {th} = {4 + th} thousands', f'{d[0]} thousands, {d[1]} hundreds,', f'{d[2]} tens, {d[3]} ones', f(n)])
    @card('10, 100 and 1 000 times as large')
    def _():
        n = 63; r = 100 * n; th, h, t, o = digits(r, 4); assert (th, h, t, o) == (n // 10, n % 10, 0, 0)
        return [f'100 × {n}:', f'the {n // 10} tens become {th} thousands and the {n % 10} ones become {h} hundreds', f'= {f(r)}'], []
    @card('Place value to tens of thousands')
    def _():
        n = 58204; parts = [x * 10**(4 - i) for i, x in enumerate(digits(n, 5)) if x]; assert sum(parts) == n
        return [f'{f(n)} = ' + ' + '.join(map(f, parts)), f'Read it as: {words(n)}'], []
    @card('Renaming numbers')
    def _():
        n = 36450
        return [f'Whole hundreds in {f(n)}:', f'cover the {n % 100:02d} → {n // 100} hundreds', f'= {n // 100}'], []
    @card('Tenths and hundredths')
    def _():
        n = 83; t, h = divmod(n, 10); v = Q(t, 10) + Q(h, 100); assert v == Q(n, 100)
        return [f'{n} hundredths = {t} tenths + {h} hundredths', f'= {f(v)}'], []
    @card('Comparing decimals')
    def _():
        a, b = D('0.7'), D('0.64'); assert a > b
        return ['0.7 or 0.64?', f'0.7 = 0.70, which has {int(a * 10)} tenths; 0.64 has {int(b * 10)} tenths', f'so {f(max(a, b))} is larger'], []
    @card('Decimals on a number line')
    def _():
        a, b = D('2.6'), D('2.7')
        return [f'Halfway between {f(a)} and {f(b)}:', '2.6 = 2.60 and 2.7 = 2.70', f'halfway is {f((a + b) / 2)}'], []
    @card('Split the numbers')
    def _():
        a, b = 325, 248; (h1, t1, o1), (h2, t2, o2) = digits(a, 3), digits(b, 3)
        h, t, o = 100 * (h1 + h2), 10 * (t1 + t2), o1 + o2; assert h + t + o == a + b
        return [f'{a} + {b}:', f'{100 * h1} + {100 * h2} = {h}, {10 * t1} + {10 * t2} = {t}, {o1} + {o2} = {o}', f'{h} + {t} + {o} = {a + b}'], []
    @card('The equals sign')
    def _():
        left = 47 + 25; box = left - 32; other = 57 + 35; n = other - 64
        return (['47 + 25 = ☐ + 32', f'the left side is {left}, so ☐ + 32 = {left}', f'☐ = {box}'],
                [f'57 + 35 = {other}', f'64 + ☐ = {other}', f'☐ = {other} − 64 = {n}', f'64 + {n} = {64 + n} ✓'])
    @card('Bar models')
    def _():
        total, more = 90, 10; small = Q(total - more, 2); b = Q(58 - 6, 2); a = b + 6
        return ([f'Two numbers add up to {total}. One is {more} more than the other.', f'{total} − {more} = {total - more}, {total - more} ÷ 2 = {f(small)}', f'the numbers are {f(small)} and {f(small + more)}'],
                [f'58 − 6 = {58 - 6}', f'Class B: {58 - 6} ÷ 2 = {f(b)}', f'Class A: {f(b)} + 6 = {f(a)}', f'{f(a)} + {f(b)} = {f(a + b)} ✓'])
    @card('Counting on to subtract')
    def _():
        a, b = 265, 500; stops = [a, a + (10 - a % 10) % 10]; stops += [(stops[1] // 100 + 1) * 100, b]; j = [y - x for x, y in zip(stops, stops[1:])]; assert sum(j) == b - a
        return [f'{b} − {a}: ' + ', '.join(f'{x} + {d} = {x + d}' for x, d in zip(stops, j)), ' + '.join(map(str, j)) + f' = {b - a}'], []
    @card('Regrouping to subtract')
    def _():
        h, t, o = digits(702, 3); re1 = (h - 1, t + 9, o + 10); assert re1[0] * 100 + re1[1] * 10 + re1[2] == 702
        H, T, O = digits(805, 3); h2, t2, o2 = digits(467, 3); assert O < o2 and T == 0
        first = (H - 1, T + 10, O); second = (H - 1, first[1] - 1, O + 10); d = (second[2] - o2, second[1] - t2, second[0] - h2); ans = 805 - 467
        assert d[2] * 100 + d[1] * 10 + d[0] == ans
        return (['702 − 358:', f'regroup {h} hundreds {t} tens {o} ones as {re1[0]} hundreds {re1[1]} tens {re1[2]} ones', f'= {702 - 358}'],
                [f'805 = {H} H, {T} T, {O} O', '%d H, %d T, %d O' % first, '%d H, %d T, %d O' % second, f'{second[2]} − {o2} = {d[0]} ones', f'{second[1]} − {t2} = {d[1]} tens', f'{second[0]} − {h2} = {d[2]} hundreds', f'805 − 467 = {ans}', f'{ans} + 467 = {ans + 467} ✓'])
    @card('Money and change')
    def _():
        paid, cost = 20, D('6.35'); nxt = cost.p // cost.q + 1
        total = D('7.8') + D('3.5'); up = total.p // total.q + 1; change = paid - total
        return ([f'Pay ${paid} for something that costs {money(cost)}:', f'{money(cost)} + {money(nxt - cost)} = ${nxt}, ${nxt} + ${paid - nxt} = ${paid}', f'change = {money(paid - cost)}'],
                [f'$7.80 + $3.50 = {money(total)}', f'{money(total)} + {money(up - total)} = ${up}', f'${up} + ${paid - up} = ${paid}', f'change = {money(change)}', f'{money(total)} + {money(change)} = ${f(total + change)} ✓'])
    @card('Facts of 2, 4, 5 and 10')
    def _():
        d = 7 + 7; t = 10 * 9; assert d + d == 4 * 7 and t // 2 == 5 * 9
        return [f'4 × 7: double 7 = {d}, double {d} = {d + d}', f'5 × 9: 10 × 9 = {t}, half of {t} = {t // 2}'], []
    @card('Number patterns')
    def _():
        a = [7, 12, 17, 22]; (d,) = {y - x for x, y in zip(a, a[1:])}
        b = [4, 10, 16, 22]; (e,) = {y - x for x, y in zip(b, b[1:])}; tenth = b[0]
        for _i in range(9): tenth += e
        return ([', '.join(map(str, a)) + ', …', f'the rule is "add {d}", so the next number is {a[-1] + d}'],
                [f'add {e}', f'10 − 1 = {10 - 1} steps', f'9 × {e} = {9 * e}', f'{b[0]} + {9 * e} = {tenth}'])
    @card('Sharing and remainders')
    def _():
        q, r = divmod(22, 4); q2, r2 = divmod(31, 5); assert r and r2
        return ([f'22 children, 4 at each table:', f'22 ÷ 4 = {q} remainder {r}', f'the {r} children left need a table too, so {q + 1} tables'],
                [f'31 ÷ 5 = {q2} remainder {r2}', f'{q2} full boxes', f'{q2} + 1 = {q2 + 1} boxes'])
    @card('Using facts you know')
    def _():
        half = 3 * 8; assert 2 * half == 6 * 8
        return [f'6 × 8: 3 × 8 = {half}, double it', f'= {2 * half}'], []
    @card('Multiplication and division go together')
    def _():
        p = 4 * 7
        return [f'4 × 7 = {p}', f'so {p} ÷ 7 = {p // 7} and {p} ÷ 4 = {p // 4}'], []
    @card('3s and 6s')
    def _():
        t = 3 * 6; assert t + t == 6 * 6
        return [f'3 × 6 = {t}', f'so 6 × 6 = {t} + {t} = {6 * 6}'], []
    @card('Scaling up')
    def _():
        g = Q(18, 6); g2 = Q(24, 6); cost = g2 * 7
        return (['6 pears cost $5. How much for 18 pears?', f'18 is {g} groups of 6, so {g} × $5 = ${g * 5}'],
                [f'24 ÷ 6 = {g2} groups', f'{g2} × $7 = ${cost}', f'$50 − ${cost} = ${50 - cost}', f'The change is ${50 - cost}'])
    @card('Unit fractions')
    def _():
        n = 6
        return [f'A strip is cut into {n} equal parts.', f'Each part is {fr(Q(1, n))} of the strip.', f'{n} sixths make 1 whole: {n} × {fr(Q(1, n))} = {n * Q(1, n)}'], []
    @card('Comparing unit fractions')
    def _():
        a, b = Q(1, 3), Q(1, 5); assert a > b
        return ['Which is larger, 1/3 or 1/5?', f'Thirds: the whole is cut into {a.q} equal parts.', f'Fifths: the same whole is cut into {b.q} equal parts.', f'Fewer parts are bigger parts, so {fr(max(a, b))} is larger'], []
    @card('Fractions on a number line')
    def _():
        v = sum([Q(1, 6)] * 5)
        return ['0 to 1 in sixths; the point is 5 gaps from 0', f'= 5 × {fr(Q(1, 6))}', f'= {fr(v)}'], []
    @card('A fraction of a group')
    def _():
        n = 18 // 3; assert n == Q(1, 3) * 18
        return ['1/3 of 18 stickers:', f'18 ÷ 3 = {n}', f'So 1/3 of 18 is {n} stickers'], []
    @card('Equivalent fractions')
    def _():
        box = Q(1, 2) * 8
        return ['1/2 = ☐/8', 'halves → quarters → eighths: each part is cut in 2, then in 2 again', f'1/2 = {Q(1, 2) * 4}/4 = {box}/8, so the box is {box}'], []
    @card('Fractions above 1')
    def _():
        v = Q(9, 4); w, r = divmod(v.p, v.q)
        return ['Write 9/4 as a mixed number.', f'4 quarters make 1 whole, so {w * 4} quarters make {w} wholes', f'{fr(v)} = {w} wholes and {r} quarter = {mixed(v)}'], []
    @card('Fractions past 1 on a number line')
    def _():
        v = 4 * Q(1, 3)
        return ['4 gaps of 1/3 from 0:', f'= {fr(v)}', f'= {mixed(v)}'], []
    @card('Comparing fractions')
    def _():
        a, b = Q(2, 3), Q(5, 9); x, y = Q(9, 4), 2 + Q(3, 8); assert a > b and y > x and x // 1 == y // 1 == 2
        return (['2/3 or 5/9?', f'2/3 = {a * 9}/9', f'{a * 9}/9 > {fr(b)}, so 2/3 is larger'],
                [f'{fr(x)} = {mixed(x)}', f'{fr(x - 2)} and {fr(y - 2)}', f'{fr(x - 2)} = {(x - 2) * 8}/8', f'{(x - 2) * 8}/8 < {fr(y - 2)}', f'{mixed(max(x, y))} is larger'])
    @card('Changing metres to centimetres')
    def _():
        m = D('4.5'); whole = m.p // m.q
        return ['Write 4.5 m in centimetres.', f'{whole} m = {whole * 100} cm and {f(m - whole)} m = {f((m - whole) * 100)} cm', f'{f(m)} m = {f(m * 100)} cm'], []
    @card('Comparing lengths')
    def _():
        L = [('1.7 m', D('1.7') * 100), ('168 cm', S(168)), ('1 m 72 cm', S(172))]
        return ['Which is longest: 1.7 m, 168 cm or 1 m 72 cm?', '= ' + ', '.join(f'{f(v)} cm' for _n, v in L), f'The longest is {max(L, key=lambda p: p[1])[0]}'], []
    @card('Reading a ruler')
    def _():
        start, end = 2 * 10 + 5, 9 * 10
        return (['The key goes from 2 cm to 9 cm.', f'9 − 2 = {9 - 2}', f'The key is {9 - 2} cm long'],
                [f'2 cm 5 mm = {start} mm', f'9 cm = {end} mm', f'{end} − {start} = {end - start}', f'The nail is {end - start} mm long'])
    @card('Grid references')
    def _():
        col, row = 'B', 3; letters = [chr(ord(col) + i) for i in range(3)]
        return [f'Start in {col}{row} and move 2 squares right.', f'The row stays {row}; the letter moves on 2: ' + ', '.join(letters), f'You are in {letters[-1]}{row}'], []
    @card('Directions')
    def _():
        assert ord('E') > ord('B')      # the letters grow to the right, and right is east
        return ['From B2 you walk to E2.', 'The letter goes from B to E, so you walk to the right', f'You walk {turn("north", 1)}'], []
    @card('Quarter and half turns')
    def _():
        a = [turn('south', k) for k in range(4)]; assert turn('south', -1) == a[3]
        return ([f'Face west. Make a half turn.', f'West → {turn("west", 1)} → {turn("west", 2)} (2 quarter turns)', f'You face {turn("west", 2)}'],
                [f'{a[0]} → {a[1]}', f'{a[1]} → {a[2]}', f'{a[2]} → {a[3]}', f'{a[0]} → {a[3]} ✓'])
    @card('Routes')
    def _():
        p = {'A2': (0, 2), 'E2': (4, 2), 'E4': (4, 4)}; right = p['E2'][0] - p['A2'][0]; up = p['E4'][1] - p['E2'][1]
        return ['A2 to E2, then E2 to E4:', f'{right} squares right + {up} squares up', f'= {right + up} squares'], []
    @card('Angles and turns')
    def _():
        return ['A door opens a little, then wide open.', 'The arms are the same length both times', 'The wide-open door makes the larger angle'], []
    @card('Right angles')
    def _():
        n = Q(360, 90)
        return ['How many right angles in a full turn?', f'a quarter turn is 1 right angle; a full turn is {n} quarter turns', f'= {n} right angles'], []
    @card('Acute, obtuse and straight')
    def _():
        a = 1 * Q(360, 12); assert a < 90
        return ["At 1 o'clock the hands are close together", 'the angle is smaller than a right angle', 'so it is acute'], []
    @card('Turns on a clock')
    def _():
        a = (8 - 2) * Q(360, 12); n = a / 90
        return ['The minute hand turns from 2 to 8.', f'2 → {2 + 3} → {2 + 3 * n}', f'= {n} right angles'], []
    @card('Naming shapes by their sides')
    def _():
        name = {3: 'triangle', 4: 'quadrilateral', 5: 'pentagon', 6: 'hexagon', 8: 'octagon'}
        return ['A shape has 6 straight sides.', 'It has 6 corners too', f'It is a {name[6]}'], []
    @card('Special quadrilaterals')
    def _():
        sq = [(0, 0), (1, 0), (1, 1), (0, 1)]; e = [(sq[(i + 1) % 4][0] - sq[i][0], sq[(i + 1) % 4][1] - sq[i][1]) for i in range(4)]
        assert all(e[i][0] * e[(i + 1) % 4][0] + e[i][1] * e[(i + 1) % 4][1] == 0 for i in range(4)) and all(e[i][0]**2 + e[i][1]**2 == e[(i + 2) % 4][0]**2 + e[(i + 2) % 4][1]**2 for i in range(4))
        return ['Is a square a rectangle?', 'A square has 4 right angles and its opposite sides are equal', 'So yes: a square is a special rectangle'], []
    @card('Parallel sides')
    def _():
        pairs = ['top and bottom', 'left and right']
        return ['How many pairs of parallel sides has a rectangle?', '; '.join(pairs), f'= {len(pairs)} pairs'], []
    @card('Lines of symmetry')
    def _():
        pts = {(0, 0), (7, 0), (7, 4), (0, 4)}
        lines = [lambda x, y: (7 - x, y), lambda x, y: (x, 4 - y)]; assert all({m(*p) for p in pts} == pts for m in lines)
        assert {(y, x) for x, y in pts} != pts
        return ['A rectangle that is not a square:', '1 line down the middle + 1 line across the middle', f'= {len(lines)} lines of symmetry'], []
    @card('Combining shapes')
    def _():
        return ['Join 2 equal right-angled triangles along their longest sides.', 'The 2 square corners are opposite each other', 'They can make a rectangle'], []
    @card('Splitting shapes')
    def _():
        n = 9; side = int(S(n)**Q(1, 2)); down = across = side - 1
        return [f'Cut a square into {n} equal smaller squares.', f'{down} cuts down and {across} cuts across', f'= {down + across} cuts'], []
    @card('Slides, flips and turns')
    def _():
        return ['The letter F slides 3 squares to the right.', 'It still faces the same way', 'It is a slide, not a flip'], []
    @card('Half turns and quarter turns')
    def _():
        need = Q(360, 90)
        return ['Make 1 quarter turn clockwise.', f'To get back to the start you need {need} quarter turns', f'= {need - 1} more quarter turns clockwise'], []
    @card('Area is the space inside')
    def _():
        n = len([(r, c) for r in range(2) for c in range(7)])
        return ['A rectangle is covered by 2 rows of 7 squares.', f'7 + 7 = {n}', f'Its area is {n} squares'], []
    @card('Rows of squares')
    def _():
        return ['4 rows of 8 squares:', f'4 × 8 = {4 * 8}', f'Area = {4 * 8} squares'], []
    @card('Square centimetres and square metres')
    def _():
        return ['A mat is 3 m long and 1 m wide.', f'It is covered by {3 * 1} squares of 1 m by 1 m', f'Area = {3 * 1} m²'], []
    @card('Half squares')
    def _():
        wholes = 4 * Q(1, 2)
        return ['8 whole squares and 4 half squares:', f'4 halves make {wholes} wholes', f'8 + {wholes} = {8 + wholes} squares'], []
    @card('Faces, edges and vertices')
    def _():
        V = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]; E = [(a, b) for i, a in enumerate(V) for b in V[i + 1:] if sum(p != q for p, q in zip(a, b)) == 1]
        return ['A rectangular prism (a box):', f'{3 * 2} faces, {len(E)} edges, {len(V)} vertices'], []
    @card('Prisms and pyramids')
    def _():
        return ['A pyramid has a base with 5 sides:', '1 base + 5 triangles', f'= {1 + 5} faces'], []
    @card('Nets')
    def _():
        return ['A net of a square pyramid:', f'1 square base + {4} triangles', 'The triangles fold up and meet at the top'], []
    @card('Opposite faces of a cube')
    def _():
        row = 'PQRS'; opp = {row[i]: row[(i + 2) % 4] for i in range(4)}
        return ['A row of 4 squares: ' + ', '.join(row) + '.', f'P is opposite {opp["P"]}', f'Q is opposite {opp["Q"]}', 'T and U are opposite each other'], []
    @card('Counting cubes in a model')
    def _():
        H = [[3, 2, 2], [1, 1, 0]]; layers = [sum(h > z for r in H for h in r) for z in range(3)]; total = sum(map(sum, H)); assert sum(layers) == total
        front = [h for h in H[1] if h]
        return ([f'Bottom layer {layers[0]}, middle layer {layers[1]}, top layer {layers[2]}', ' + '.join(map(str, layers)) + f' = {total} cubes'],
                [f'{H[0][0]}, {H[0][1]} and {H[0][2]}', f'{front[0]} and {front[1]}', ' + '.join(map(str, H[0] + front)) + f' = {total}', ' + '.join(map(str, layers)) + f' = {total} ✓'])
    @card('Litres and millilitres')
    def _():
        v = 5 * 1000
        return ['Write 5 L in millilitres.', f'5 × {f(1000)} = {f(v)}', f'So 5 L = {f(v)} mL'], []
    @card('Reading a measuring jug')
    def _():
        step = Q(800 - 600, 4); seq = [600 + k * step for k in range(4)]; level = seq[-1]
        return (['The numbers go up in 200 mL and there are 4 gaps between them.', f'200 ÷ 4 = {step}', f'Each small mark is {step} mL'],
                ['600 and 800', '4 gaps', f'200 ÷ 4 = {step} mL', ', '.join(map(f, seq)), f'{level} mL'])
    @card('Volume in cubic centimetres')
    def _():
        layer = len([(r, c) for r in range(3) for c in range(4)])
        return ['2 layers, each 3 rows of 4 cubes.', f'One layer: 3 × 4 = {layer} cubes', f'2 layers: 2 × {layer} = {2 * layer} cm³'], []
    @card('Grams and kilograms')
    def _():
        a, b = 3 * 1000, 1000 // 2
        return ['Three and a half kilograms in grams:', f'3 kg = {f(a)} g and half a kilogram = {b} g', f'{f(a)} + {b} = {f(a + b)} g'], []
    @card('Reading a scale dial')
    def _():
        step = Q(600 - 400, 4); marks = (450 - 400) / step
        return (['The numbers go up in 200 g with 4 gaps between them.', f'200 ÷ 4 = {step}', f'Each small mark is {step} g'],
                ['400', f'200 ÷ 4 = {step} g', f'{marks} mark', f'400 + {marks * step} = {400 + marks * step} g'])
    @card('Balancing')
    def _():
        return ['4 pears balance 600 g.', f'One pear: 600 ÷ 4 = {Q(600, 4)} g'], []
    @card('Comparing masses')
    def _():
        a, b = 2 * 1000 + 300, 2050; assert a > b
        return ['Which is heavier: 2 kg 300 g or 2 050 g?', f'2 kg 300 g = {f(a)} g', f'{f(max(a, b))} g is more, so 2 kg 300 g is heavier'], []
    @card('Reading an analog clock')
    def _():
        m = 9 * 5
        return ['The long hand points to 9 and the short hand is just before 5.', f'9 × 5 = {m} minutes past 4', f'The time is {clock(4 * 60 + m)} (a quarter to {4 + 1})'], []
    @card('How long something takes')
    def _():
        a, b = 9 * 60 + 45, 10 * 60 + 30; o = 10 * 60
        s, e = 9 * 60 + 50, 13 * 60 + 15; up, last = (s // 60 + 1) * 60, e // 60 * 60; h, m = divmod(e - s, 60)
        assert (up - s) + (last - up) + (e - last) == e - s
        return ([f'From {clock(a)} to {clock(b)}.', f'{clock(a)} to {clock(o)} is {o - a} minutes, and {clock(o)} to {clock(b)} is {b - o} minutes', f'{o - a} + {b - o} = {b - a} minutes'],
                [f'{clock(s)} → {clock(up)}', f'{up - s} minutes', f'{clock(up)} am → {clock(last)} pm', f'{(last - up) // 60} hours', f'{clock(last)} → {clock(e)}', f'{e - last} minutes', f'{h} hours {m} minutes'])
    @card('Tally marks')
    def _():
        fives = [5] * 3
        return ['A tally has 3 groups of 5 and 2 more marks.', ' + '.join(map(str, fives)) + f' = {sum(fives)}, then {sum(fives)} + 2', f'= {sum(fives) + 2}'], []
    @card('Column graphs and their scale')
    def _():
        v = 3 * 2
        return ['The scale goes up in 2s. The bar for juice reaches the third grid line.', f'3 × 2 = {v}', f'The bar shows {v}'], []
    @card('Picture graphs and their key')
    def _():
        whole, half = 3 * 4, Q(4, 2)
        return ['Each circle stands for 4 students. The row for bus has 3 and a half circles.', f'3 × 4 = {whole} and half of 4 is {half}', f'{whole} + {half} = {whole + half} students'], []
    @card('Reading a table')
    def _():
        table = {'Apple': 8, 'Pear': 5, 'Plum': 12}
        return [f'A table has the row "Pear" and the number {table["Pear"]} under "Number of students".', 'Read across the Pear row', f'{table["Pear"]} students chose pear'], []
    @card('Dot plots')
    def _():
        counts = {0: 2, 1: 3, 2: 4, 3: 1}; products = [n * k for k, n in counts.items()]
        return (['There are 4 dots above "2" on a dot plot of pets.', f'{counts[2]} students have 2 pets each', f'That is {counts[2]} × 2 = {counts[2] * 2} pets'],
                [f'{n} × {k} = {n * k}' for k, n in counts.items()] + [' + '.join(map(str, products)) + f' = {sum(products)} pets'])
    @card('Chance words')
    def _():
        p = Q(3, 4); assert Q(1, 2) < p < 1
        return ['A spinner has 4 equal parts and 3 are shaded.', 'More than half of it is shaded', 'Landing on a shaded part is likely'], []
    @card('Predicting')
    def _():
        p = Q(1, 4); red = p * 44
        return (['Half of a spinner is red. It is spun 30 times.', f'Half of 30 is {Q(30, 2)}', f'Expect about {Q(30, 2)} reds'],
                [f'{fr(p)} of the spinner', f'44 ÷ 4 = {red}', f'44 − {red} = {44 - red}', f'about {red} red, about {44 - red} not red'])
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
ok(len(CARDS) == 74 and len(worked) == 74 and len(stepped) == 17 and set(EXPECT) == {c['title'] for c in CARDS}, f'{len(CARDS)} cards, {len(stepped)} step boxes; every card has its recomputation and there is no extra one')
for c in CARDS:
    bad = check(c)
    ok(not bad, f'unit {c["unit"]}, {c["title"]}: {len(lines_of(c)[0])} worked and {len(lines_of(c)[1])} step lines recomputed' + (' — ' + '; '.join(bad) if bad else ''))

# ---- deliberate faults: every one is caught
def fault(name, title, mutate):
    c = copy.deepcopy(next(c for c in CARDS if c['title'] == title)); before = c['detail']; mutate(c)
    ok(c['detail'] != before and check(c), 'deliberate fault: ' + name + ' is caught')
def sub(a, b): return lambda c: c.__setitem__('detail', c['detail'].replace(a, b, 1))
fault('a wrong final answer', 'Dot plots', sub('= 14 pets', '= 15 pets'))
fault('a wrong middle line', 'Money and change', sub('$11.30 + $0.70 = $12', '$11.30 + $0.60 = $12'))
fault('a wrong count', 'Counting cubes in a model', sub('5 + 3 + 1 = 9 cubes', '5 + 3 + 1 = 8 cubes'))
fault('a wrong time', 'How long something takes', sub('3 hours 25 minutes', '3 hours 35 minutes'))
fault('a line added', 'Rows of squares', sub('32 squares</div>', '32 squares\n= 33 squares</div>'))
fault('a line removed', 'The equals sign', lambda c: c.__setitem__('detail', re.sub(r'<div class="sm">64 \+ ☐ = 92</div>', '', c['detail'])))
fault('two lines swapped', 'Ordering numbers', lambda c: c.__setitem__('detail', re.sub(r'(Order [^\n]*)\n(= [^<]*)', r'\2\n\1', c['detail'])))
fault('a wrong decimal', 'Tenths and hundredths', sub('= 0.83', '= 8.3'))

print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
