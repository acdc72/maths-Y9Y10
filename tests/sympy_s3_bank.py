"""Stage 3 (Years 5-6) course bank: the only source of the s3 content (docs/courses-design.md Part 4).

Phase 3b-1: units 1-8 (Number and algebra: numbers of any size, integers, decimals to thousandths, percentages, adding
and subtracting, decimals in problems, factors, multiples and primes, multiplying and dividing). Phase 3b-2: units 9-16
(order of operations, fractions, coordinates in one and four quadrants, length and perimeter, angles, shapes and
transformations); units 1-8 stay byte-identical (their keys are placed first, on their own). All 24 Stage 3 units of
the content map are in UNITS_SPEC so their numbers never change (3b-3: units 17-24).

The same design as tests/sympy_s2_bank.py, whose helpers it imports (the number formatters G, M, F, MX, the fraction
words, the number-line and squares figure makers, place_keys and the figure summaries; sympy_s2_bank.py is unchanged),
with the s4 helpers both share (hash_id, the Node marking bridge, version_of). Each unit has 8 L1 (school level), 8 L2
(two steps) and 6 L3 (OC level) questions and 3 or 4 Summary cards. Every answer is computed here from the question's
numbers with sympy, every alt is made from that value and parsed back, and every L3 question is multiple choice with 5
options, the wrong ones from real mistakes (each named in docs/s3-questions-review.md).

Usage (from the repo root or tests/):
  python tests/sympy_s3_bank.py            check everything (see run_checks); content/s3.js, the s3 version in
                                           index.html and the generated part of docs/s3-questions-review.md must be
                                           up to date
  python tests/sympy_s3_bank.py --write    write content/s3.js, the s3 version in index.html and the review doc
Deliberate faults (always run in check mode): a wrong answer, a missing hint, a wrong level count, a wrong multiple-
choice key, a stale version, two equal options, a bad key spread, an ungrouped 4-digit number, the answer printed on a
number line, an unrounded value as an alt of a rounding question, a percentage question without "as a percentage", a
changed question on main (ID stability, against a synthetic main), a page without the s3 "%" rule, an unknown angle
labelled with its size, a grid point labelled with its coordinates, and a changed unit 1-8 question.
Every check passes with the base ref (S3_BASE_REF, else origin/main) before and after the merge.
"""
import copy, json, os, re, subprocess, sys
from itertools import permutations
from sympy import Rational, Integer, isprime, divisors, ilcm
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sympy_s4_bank import hash_id, NODE_MARK, NODE_FORMS, version_of        # shared s4 helpers (unchanged)
import sympy_s2_bank as S2                                                  # shared s2 helpers (unchanged)
from sympy_s2_bank import G, plain, M, F, MX, frac_words, NUM_WORD, TS, NL, SQ, FR, GM, place_keys, parse_num, parse_any, esc_md, US_SPELL, NODE_MC

ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 's3.js')
DOC = os.path.join(ROOT, 'docs', 's3-questions-review.md')
R = Rational
# Strategy tags: the s2 list, and the content map's Stage 3 unit strategies that are not in it (Phase 3b-1: units 7, 8;
# Phase 3b-2: unit 10)
STRATEGIES = S2.STRATEGIES + ['Lowest common multiple', 'Simplify before calculating', 'Benchmark fractions']
NEW_TAGS = ['Lowest common multiple', 'Simplify before calculating', 'Benchmark fractions']
LEVELS = {'L1': 8, 'L2': 8, 'L3': 6}
PICK = {'L1': 6, 'L2': 5, 'L3': 4}
LEVEL_NAMES = {'L1': 'Level 1 — School level', 'L2': 'Level 2 — Two-step', 'L3': 'Level 3 — OC level'}
YEAR_OF = {'A': 'Year 5', 'B': 'Year 6', 'A/B': 'Years 5–6'}
NA, MS, SP = 'Number and algebra', 'Measurement and space', 'Statistics and probability'
# All 24 Stage 3 units, in the content map's sheet order: (title, outcome, strand, part). Unit numbers never change.
UNITS_SPEC = [
    ('Numbers of any size; rounding', 'MA3-RN-01', NA, 'A'),
    ('Integers', 'MA3-RN-01', NA, 'B'),
    ('Decimals to 3 places', 'MA3-RN-02', NA, 'A'),
    ('Fractions, decimals, percentages; % of a quantity', 'MA3-RN-03', NA, 'B'),
    ('Adding and subtracting numbers of any size', 'MA3-AR-01', NA, 'A'),
    ('Decimals and problem solving', 'MA3-AR-01', NA, 'B'),
    ('Factors, multiples, primes; written methods', 'MA3-MR-01', NA, 'A'),
    ('Larger numbers and decimals (multiplying and dividing)', 'MA3-MR-01', NA, 'B'),
    ('Number sentences; order of operations', 'MA3-MR-02', NA, 'B'),
    ('Comparing; same-denominator addition', 'MA3-RQF-01', NA, 'A'),
    ('Related denominators; fraction of a quantity', 'MA3-RQF-01, MA3-RQF-02', NA, 'B'),
    ('Coordinates (first quadrant)', 'MA3-GM-01', MS, 'A'),
    ('Coordinates (four quadrants)', 'MA3-GM-01', MS, 'B'),
    ('Length, perimeter and metric units', 'MA3-GM-02', MS, 'A/B'),
    ('Angles', 'MA3-GM-03', MS, 'A/B'),
    ('Properties and transformations', 'MA3-2DS-01', MS, 'A/B'),
    ('Area of rectangles', 'MA3-2DS-02', MS, 'A'),
    ('Area of parallelograms and triangles', 'MA3-2DS-03', MS, 'B'),
    ('Prisms, pyramids and nets', 'MA3-3DS-01', MS, 'A/B'),
    ('Volume and capacity', 'MA3-3DS-02', MS, 'A/B'),
    ('Mass', 'MA3-NSM-01', MS, 'A/B'),
    ('12- and 24-hour time; duration', 'MA3-NSM-02', MS, 'A/B'),
    ('Graphs with scales; line graphs and timelines', 'MA3-DATA-01, MA3-DATA-02', SP, 'A/B'),
    ('Chance experiments; probability from 0 to 1', 'MA3-CHAN-01', SP, 'A/B'),
]
BUILT = list(range(1, 17))  # the units with content: 1-8 (Phase 3b-1), 9-16 (Phase 3b-2)
PHASE_OF = lambda i: '3b-1' if i <= 8 else '3b-2' if i <= 16 else '3b-3'
N_UNITS = len(BUILT); N_Q = N_UNITS * sum(LEVELS.values())
KEY_MIN, KEY_MAX = 5, 14    # each letter is the key 5 to 14 times across the 48 L3 questions of each phase
KEY_ALL = (14, 24)          # and 14 to 24 times across all 96 (units 1-16)

# ============================================================================ measures and words
MEAS_W = {'m': ('metre', 'metres'), 'km': ('kilometre', 'kilometres'), 'cm': ('centimetre', 'centimetres'), 'mm': ('millimetre', 'millimetres'),
          'kg': ('kilogram', 'kilograms'), 'g': ('gram', 'grams'), 'L': ('litre', 'litres'), 'mL': ('millilitre', 'millilitres'), 's': ('second', 'seconds')}
US_W = lambda w: w.replace('metre', 'meter').replace('litre', 'liter')
OTHER_U = {'m': 'cm', 'km': 'm', 'cm': 'mm', 'mm': 'cm', 'kg': 'g', 'g': 'kg', 'L': 'mL', 'mL': 'L', 's': 'min'}
MEAS_RX = {'m': r'm|met(?:re|er)s?', 'km': r'km|kilomet(?:re|er)s?', 'cm': r'cm|centimet(?:re|er)s?', 'mm': r'mm|millimet(?:re|er)s?',
           'kg': r'kg|kilograms?', 'g': r'g|grams?', 'L': r'l|lit(?:re|er)s?', 'mL': r'ml|millilit(?:re|er)s?', 's': r's|secs?|seconds?'}

def num_word(n):
    """A whole number below 1 000 000 000 in words, Australian style: "four million, sixty thousand and twelve"."""
    def three(k):
        h, r = divmod(k, 100); out = []
        if h: out.append(S2.ONES[h] + ' hundred')
        if r:
            if h: out.append('and')
            out.append(S2.ONES[r] if r < 20 else S2.TENS[r // 10] + ('-' + S2.ONES[r % 10] if r % 10 else ''))
        return ' '.join(out)
    assert 0 < n < 10 ** 9
    mi, r = divmod(n, 10 ** 6); th, on = divmod(r, 1000); parts = []
    if mi: parts.append(three(mi) + ' million')
    if th: parts.append(three(th) + ' thousand')
    if on: parts.append(('and ' if on < 100 and parts else '') + three(on))
    if len(parts) == 1: return parts[0]
    return ', '.join(parts[:-1]) + (' ' if parts[-1].startswith('and ') else ', ') + parts[-1]

def rnd(n, k):
    """n rounded to 10**(-k) (k = -3: the nearest thousand), halves up as taught (Python's round() sends halves to even)."""
    m_ = 10 ** (-k); return (n + m_ // 2) // m_ * m_

# ============================================================================ the bank
UNITS = []; BANK = []; CUR = None
def unit(i):
    global CUR
    title, outcome, strand, part = UNITS_SPEC[i - 1]
    CUR = dict(id=i, num=f'Unit {i}', title=title, strand=strand, outcome=outcome, part=part, year=YEAR_OF[part], concepts=[], questionPool=[])
    UNITS.append(CUR)

def card(icon, title, summary, idea, worked, mistake):
    """A Summary card: the idea, one worked example (its numbers computed here), one common mistake."""
    CUR['concepts'].append(dict(icon=icon, title=title, summary=summary,
        detail=f'<p>{idea}</p><div class="worked">{worked}</div><div class="tip">{mistake[0].upper() + mistake[1:]}</div>'))

def Q(s, q, val, kind='num', h='', strat=None, fig=None, accept=None, wrong=None, noun=None, u=None, unrounded=None, form=None, simplest=False):
    """A typed question. kind: num (a whole number, a decimal or a negative number) | money | pct (a percentage: val is
    the number of percent; the question says "as a percentage", so the bare number is an alt) | temp (a temperature in
    °C) | frac | mixed | word (val is the answer word; accept: other correct forms; wrong: typical wrong forms) | meas (an
    amount in the unit u the question names: m, km, cm, mm, kg, g, L, mL or s) | angle (degrees: 50°, with 50, 50 degrees,
    50 deg) | coord (a point (x, y), val a pair: "(3, −2)" with "3, −2"). noun: (singular, plural) of the thing
    a count answer counts. unrounded: for a rounding question, the value before rounding (a wrong form). form: "fraction"
    (the right value as a decimal gets "Give it as a fraction."); simplest: an unsimplified fraction gets "Correct value,
    but give it in simplest form." (docs/marking-2a.md)."""
    e = dict(unit=CUR['id'], s=s, q=q, val=val, kind=kind, h=h, strategy=strat, fig=fig, accept=accept or [], wrong=wrong or [], mc=None, noun=noun,
             u=u, unrounded=unrounded)
    if kind == 'mixed': e['mixed'] = True; e['form'] = 'mixed'
    if form: e['form'] = form
    if simplest: e['simplest'] = True
    e['a'], e['alts'] = answer_forms(e); e['w'] = wrong_forms(e)
    BANK.append(e); CUR['questionPool'].append(e)

def D3(v):
    """A decimal written with exactly 3 places (0.370), for options that compare thousandths."""
    t = f'{float(R(v)):.3f}'; assert R(t) == R(v), v; return t

def GRID(pts, x, y, segs=None, need='R'):
    """A numbered coordinate grid for a "Use the grid" question (Phase 3b-2, owner decision): every whole number on its
    tick (read: true), each point labelled with its letter only, never its coordinates."""
    f = {'t': 'grid', 'need': need, 'read': True, 'x': x, 'y': y, 'pts': [{'n': n_, 'at': [a_, b_], 'l': n_} for n_, a_, b_ in pts]}
    if segs: f['segs'] = segs
    return f

def ANG(rays, labels, lines=None, right=None, need='R'):
    """Angles at a point (docs/figures-2b2.md g), drawn to scale: a given angle is labelled with its size, the unknown
    with a letter or "?", never its size."""
    f = {'t': 'angpoint', 'need': need, 'rays': rays, 'labels': labels}
    if lines: f['lines'] = lines
    if right: f['right'] = right
    return f

def opt_text(v, fmt):
    if isinstance(v, str): return v
    if fmt == '°': return f'{G(v)}°'
    if fmt == 'mixed': return MX(v)
    if fmt == 'money': return M(v)
    if fmt == 'frac': return F(v)
    if fmt == 'pct': return f'{G(v)}%'
    if fmt == '°C': return f'{G(v)} °C'
    if fmt == '3dp': return D3(v)
    if fmt in MEAS_W: return f'{G(v)} {fmt}'
    return G(v)

def MC(q, val, options, h, strat, fmt='num', fig=None):
    """A multiple-choice question (every L3): options = [(value, reason)], the right one with reason None; text options
    as (text, value, reason). Numeric options are listed smallest first or largest first, text options in the order
    written here with the right one moved to the letter place_keys gives it."""
    opts = []
    for o in options:
        if len(o) == 3: opts.append(dict(text=o[0], v=o[1], why=o[2]))
        else: opts.append(dict(text=opt_text(o[0], fmt), v=o[0], why=o[1]))
    e = dict(unit=CUR['id'], s='L3', q=q, val=val, kind='mc', h=h, strategy=strat, fig=fig, accept=[], wrong=[], opts=opts, fmt=fmt,
             numeric=all(len(o) == 2 and not isinstance(o[0], (str, bool, tuple)) for o in options))
    BANK.append(e); CUR['questionPool'].append(e)

def neg_forms(v, unit_=''):
    """−5: "-5" (hyphen), "negative 5", "minus 5" (the minus sign − and the en dash – are read as minus by the marking)."""
    p_ = G(-v); out = [f'-{plain(-v)}{unit_}', f'negative {p_}{unit_}', f'minus {p_}{unit_}']
    if TS in p_: out += [f'negative {plain(-v)}{unit_}', f'minus {plain(-v)}{unit_}']
    return out

def answer_forms(e):
    v, kd = e['val'], e['kind']
    if kd == 'num':
        v = R(v); a_ = G(v); alts = []
        if TS in a_: alts.append(plain(v))
        if 0 < v < 1: alts.append(a_[1:])          # ".7": the marking reads it only as an alt
        if v < 0: alts += neg_forms(v)
        for nn in (e.get('noun') or ()):
            alts += [f'{a_} {nn}'] + ([f'{plain(v)} {nn}'] if TS in a_ else [])
        return a_, alts
    if kd == 'money':
        v = R(v); a_ = M(v); alts = [a_[1:]] + ([f'${plain(v)}', plain(v)] if TS in a_ else [])
        if v.q == 1: alts += [f'${plain(v)}.00', f'{plain(v)}.00']
        return a_, list(dict.fromkeys(alts))
    if kd == 'pct':                                  # 25%: 25 percent, 25 per cent, and 25 (the question says "as a percentage")
        v = R(v); g_ = G(v); return f'{g_}%', [f'{g_} percent', f'{g_} per cent', g_]
    if kd == 'temp':                                 # −5 °C: −5, −5°C, −5 degrees, negative 5, minus 5 (and with "degrees")
        v = R(v); g_ = G(v); alts = [g_, f'{g_}°C', f'{g_} degrees', f'{g_} degrees Celsius']
        if v < 0: alts += neg_forms(v) + neg_forms(v, ' degrees') + [f'-{plain(-v)} °C', f'-{plain(-v)}°C']
        return f'{g_} °C', alts
    if kd == 'word':
        return v, [z for z in e['accept'] if z != v]
    if kd == 'frac':                                 # 3/4 (3 / 4 and 0.75 are right in the marking already); fraction words
        e['accept'] = e['accept'] + [z for z in frac_words(R(v)) if z not in e['accept']]
        return F(v), list(e['accept'])
    if kd == 'mixed':                                # 1 2/9: also "1 and 2/9"
        v = R(v); w_, r_ = divmod(v.p, v.q); return MX(v), [f'{w_} and {r_}/{v.q}']
    if kd == 'angle':                                # 50°: 50, 50 degrees, 50 deg (the marking strips "°" and "degrees")
        v = R(v); g_ = G(v); return f'{g_}°', [g_, f'{g_} degrees', f'{g_} deg']
    if kd == 'coord':                                # (3, −2): also without brackets, 3, −2 (the order is kept: (−2, 3) is wrong)
        x_, y_ = (G(z) for z in v); return f'({x_}, {y_})', [f'{x_}, {y_}']
    if kd == 'meas':                                 # 0.85 L: 0.85L, 0.85, .85 L, 0.85 litres (and liters); only the unit the question names
        v = R(v); u = e['u']; g_ = G(v); w_ = MEAS_W[u][0 if v == 1 else 1]
        alts = [f'{g_}{u}', g_, f'{g_} {w_}'] + ([f'{g_} {US_W(w_)}'] if US_W(w_) != w_ else [])
        if u == 's': alts += [f'{g_} sec', f'{g_} secs']
        if TS in g_: alts += [f'{plain(v)} {u}', plain(v)]
        if 0 < v < 1: alts += [f'{g_[1:]} {u}', g_[1:]]
        return f'{g_} {u}', alts
    raise ValueError(kd)

def wrong_forms(e):
    """Typical wrong answers the marking must reject. Every typed number but a percentage also gets "<answer>%": the
    marking strips "%", so only the s3 "%" rule (strictPercent, docs/marking-3b1.md) rejects it."""
    v, kd = e['val'], e['kind']
    if kd == 'num':
        v = R(v); out = [G(v + 1), G(v * 10)] if v else [G(1)]
        if v < 0: out.append(G(-v))                  # "5" for −5
        if e.get('unrounded') is not None: out += [G(e['unrounded']), plain(e['unrounded'])]
        return out + [f'{G(v)}%']
    if kd == 'money': v = R(v); return [M(v + 1), M(v * 10), f'{M(v)[1:]}%']
    if kd == 'pct': v = R(v); return [G(v / 100), f'{G(v / 100)}%', f'{G(v + 1)}%']
    if kd == 'temp': v = R(v); return [f'{G(v + 1)} °C'] + ([f'{G(-v)} °C', G(-v)] if v else [])
    if kd == 'word': return list(e['wrong'])
    if kd == 'frac': v = R(v); return [F(v + R(1, v.q)), F(v * 2), f'{F(v)}%']
    if kd == 'mixed': v = R(v); return [MX(v + 1), MX(v + R(1, v.q))]
    if kd == 'meas': v = R(v); return [f'{G(v + 1)} {e["u"]}', f'{G(v * 10)} {e["u"]}', f'{G(v)} {OTHER_U[e["u"]]}']
    if kd == 'angle': v = R(v); return [f'{G(v + 1)}°', f'{G(v)}%', f'{G(v)} cm']
    if kd == 'coord':
        x_, y_ = v; out = [f'({G(x_ + 1)}, {G(y_)})', f'({G(x_)}, {G(y_ + 1)})', G(x_)]
        if x_ != y_: out += [f'({G(y_)}, {G(x_)})', f'{G(y_)}, {G(x_)}']
        return out
    return []

# ============================================================================ Unit 1 Numbers of any size; rounding (Year 5)
unit(1)
pv = (3, 4, 0, 5, 0, 2, 0)
pvn = int(''.join(map(str, pv)))
card('🔢', 'Place value to millions', 'Each place is 10 times the place to its right.',
     'After thousands come ten thousands, hundred thousands and millions. Read a large number in groups of three digits.',
     f'{G(pvn)}\n= {G(3 * 10 ** 6)} + {G(4 * 10 ** 5)} + {G(5 * 10 ** 3)} + 20\n= {num_word(pvn)}',
     f'leaving out a zero and writing {G(int("340520"))}. Each zero holds a place.')
rn = 58271
card('🎯', 'Rounding', 'Look at the digit just to the right of the place you round to.',
     'If that digit is 5 or more, round up. If it is 4 or less, keep the digit and change the places after it to zeros.',
     f'Round {G(rn)} to the nearest thousand.\nThe hundreds digit is 2, so round down.\n{G(rn)} → {G(rnd(rn, -3))}',
     f'dropping the zeros and writing {rnd(rn, -3) // 1000}, or rounding up to {G(59000)} because 8 is big. Only the hundreds digit decides.')
od = [987654, 1002003]
card('📊', 'Comparing large numbers', 'Count the digits first.',
     'A number with more digits is larger. When two numbers have the same number of digits, compare from the left.',
     f'{G(od[0])} or {G(od[1])}?\n{G(od[0])} has 6 digits; {G(od[1])} has 7 digits\nso {G(max(od))} is larger',
     f'thinking {G(od[0])} is larger because it starts with a 9.')
no5 = sum(1 for n in range(1, 101) if '5' not in str(n))
card('🔄', 'Count the opposite', 'Sometimes it is easier to count what you do not want.',
     'To count the numbers that have a digit, count the numbers that do not have it, then take that from the total.',
     f'How many numbers from 1 to 100 have a 5?\nNo 5 in 0 to 99: 9 tens digits × 9 ones digits = 81 (0 is one of them)\nswap 0 for 100: {no5} numbers from 1 to 100 have no 5\n100 − {no5} = {100 - no5}',
     'counting only the numbers that end in 5 and forgetting 50 to 59.')
n_ = 4060012
Q('L1', 'Write four million, sixty thousand and twelve as a number.', n_, strat='Spot the structure',
  h=f'Four million is {G(4 * 10 ** 6)}.\nSixty thousand is {G(60000)}.\nTwelve is 12.\n{G(4 * 10 ** 6)} + {G(60000)} + 12 = {G(n_)}.')
Q('L1', f'What is the value of the digit 8 in {G(3815406)}?', 800000, strat='Spot the structure',
  h=f'In {G(3815406)} the 8 is in the hundred thousands place.\nSo it is worth 8 hundred thousands = {G(800000)}.')
x_ = 73519
Q('L1', f'Round {G(x_)} to the nearest thousand.', rnd(x_, -3), strat='Number line', unrounded=x_,
  h=f'The thousands digit is 3. The digit to its right (hundreds) is 5.\n5 or more: round up.\n{G(x_)} → {G(rnd(x_, -3))}.')
x_ = 6847
Q('L1', f'Round {G(x_)} to the nearest hundred.', rnd(x_, -2), strat='Number line', unrounded=x_,
  h=f'The hundreds digit is 8. The tens digit is 4.\n4 or less: keep the 8.\n{G(x_)} → {G(rnd(x_, -2))}.')
L1o = [1090000, 999999]
Q('L1', f'Which number is larger: {G(L1o[0])} or {G(L1o[1])}?', max(L1o), strat='Spot the structure',
  h=f'{G(L1o[0])} has 7 digits. {G(L1o[1])} has 6 digits.\nMore digits means larger.\nSo {G(max(L1o))} is larger.')
Q('L1', f'What number is {G(100000)} more than {G(2350000)}?', 2350000 + 100000, strat='Spot the structure',
  h=f'{G(100000)} more adds 1 to the hundred thousands digit.\n{G(2350000)} + {G(100000)} = {G(2450000)}.')
Q('L1', f'How many thousands are in {G(45000)}?', R(45000, 1000), strat='Spot the structure', noun=('thousand', 'thousands'),
  h=f'{G(45000)} = 45 × {G(1000)}.\nSo there are 45 thousands.')
x_ = 2649501
Q('L1', f'Round {G(x_)} to the nearest million.', rnd(x_, -6), strat='Number line', unrounded=x_,
  h=f'The millions digit is 2. The hundred thousands digit is 6.\n5 or more: round up to 3 millions.\n{G(x_)} → {G(rnd(x_, -6))}.')
Q('L2', f'What is {G(10000)} more than {G(3994500)}?', 3994500 + 10000, strat='Spot the structure',
  h=f'Adding {G(10000)} adds 1 to the ten thousands digit, which is 9.\n9 + 1 = 10 ten thousands = 1 hundred thousand more.\n{G(3994500)} + {G(10000)} = {G(4004500)}.')
lo_ = min(n for n in range(7000, 9000) if rnd(n, -3) == 8000)
Q('L2', f'A whole number rounds to {G(8000)} when it is rounded to the nearest thousand. What is the smallest it could be?', lo_, strat='Number line',
  h=f'Numbers from halfway between {G(7000)} and {G(8000)} round up to {G(8000)}.\nHalfway is {G(7500)}.\nSo the smallest is {G(lo_)}.')
hi_ = max(n for n in range(40000, 60000) if rnd(n, -4) == 50000)
Q('L2', f'What is the largest whole number that rounds to {G(50000)} when it is rounded to the nearest ten thousand?', hi_, strat='Number line',
  h=f'Halfway between {G(50000)} and {G(60000)} is {G(55000)}, which rounds up to {G(60000)}.\nThe whole number just before it is {G(hi_)}.')
x_ = 5207340
Q('L2', f'{G(x_)} = {G(5000000)} + ☐ + {G(7000)} + 340. What number goes in the box?', x_ - 5000000 - 7000 - 340, strat='Spot the structure',
  h=f'{G(x_)} has 5 millions, 2 hundred thousands, 0 ten thousands, 7 thousands and 340.\nThe missing part is 2 hundred thousands = {G(200000)}.')
Q('L2', 'What number is 3 millions and 25 hundred thousands?', 3000000 + 2500000, strat='Spot the structure',
  h=f'25 hundred thousands = {G(2500000)}, which is 2 millions and 5 hundred thousands.\n{G(3000000)} + {G(2500000)} = {G(5500000)}.')
x_ = 48652
Q('L2', f'Leila rounds {G(x_)} to the nearest hundred. Ben rounds it to the nearest thousand. How far apart are their answers?', abs(rnd(x_, -3) - rnd(x_, -2)),
  strat='Work step by step', h=f'Leila: {G(x_)} → {G(rnd(x_, -2))}.\nBen: {G(x_)} → {G(rnd(x_, -3))}.\n{G(rnd(x_, -3))} − {G(rnd(x_, -2))} = {abs(rnd(x_, -3) - rnd(x_, -2))}.')
no3 = sum(1 for n in range(1, 51) if '3' not in str(n))
Q('L2', 'How many whole numbers from 1 to 50 do not have the digit 3?', no3, strat='Count the opposite', noun=('number', 'numbers'),
  h=f'Count the ones that do have a 3: 3, 13, 23, 43 and 30 to 39.\nThat is 4 + 10 = {50 - no3} numbers.\n50 − {50 - no3} = {no3}.')
L2o = [2040500, 2405000, 2045000, 2400500]
Q('L2', f'Put {", ".join(G(z) for z in L2o[:-1])} and {G(L2o[-1])} in order from smallest to largest. Which number is third?', sorted(L2o)[2], strat='List systematically',
  h=f'All have 2 millions.\nCompare the hundred thousands: 0, 4, 0, 4.\nIn order: {", ".join(G(z) for z in sorted(L2o))}.\nThe third is {G(sorted(L2o)[2])}.')
has4 = sum(1 for n in range(1, 501) if '4' in str(n)); no4 = 500 - has4
ones4 = sum(1 for n in range(1, 501) if n % 10 == 4)
MC('How many whole numbers from 1 to 500 have the digit 4 at least once?', has4,
   [(has4, None), (no4, 'counted the numbers with no 4 and stopped there'), (ones4, 'counted only the numbers that end in 4'),
    (100, 'counted only 400 to 499'), (has4 - 100, 'forgot 400 to 499')],
   f'Count the opposite: numbers from 1 to 500 with no 4.\n0 to 399: 4 hundreds digits × 9 × 9 = 324 (0 included), so 323 from 1 to 399.\n500 has no 4, and 400 to 499 all have a 4: {no4} numbers have no 4.\n500 − {no4} = {has4}',
   'Count the opposite')
dg = [0, 1, 2, 5, 7, 9]
nums6 = [int(''.join(map(str, p_))) for p_ in permutations(dg) if p_[0] != 0]
close = min(nums6, key=lambda z: abs(z - 500000)); below = max(z for z in nums6 if z < 500000)
MC('Use each of the digits 0, 1, 2, 5, 7 and 9 once. Which 6-digit number is closest to 500 000?'.replace('500 000', G(500000)), close,
   [(close, None), (max(nums6), 'the largest number you can make'), (510279, 'put the 1 in the ten thousands place'),
    (502179, 'swapped the 1 and the 2'), (512790, 'put the 0 last instead of second')],
   f'Start with 5 and make the rest as small as you can: 5 0 1 2 7 9.\n{G(close)} is {G(close - 500000)} more than {G(500000)}.\nThe best below is {G(below)}, which is {G(500000 - below)} less.\nSo the closest is {G(close)}',
   'Guess and check')
def rnd_reason(z):
    a_, b_ = rnd(z, -5), rnd(z, -4)
    if a_ != 3600000: return f'it rounds to {G(a_)} to the nearest hundred thousand'
    return f'it rounds to {G(b_)} to the nearest ten thousand'
cands = [3552900, 3548200, 3545100, 3540000, 3549999]
right_ = [z for z in cands if rnd(z, -5) == 3600000 and rnd(z, -4) == 3550000]; assert len(right_) == 1
MC(f'A number rounds to {G(3600000)} to the nearest hundred thousand and to {G(3550000)} to the nearest ten thousand. Which number could it be?', right_[0],
   [(z, None if z == right_[0] else rnd_reason(z)) for z in cands],
   f'To the nearest ten thousand it is {G(3550000)}: it is from {G(3545000)} to {G(3554999)}.\nTo the nearest hundred thousand it is {G(3600000)}: it is {G(3550000)} or more.\nOnly {G(right_[0])} fits both',
   'Work step by step')
ta, tb = 128640, 96380
ra, rb = rnd(ta, -3), rnd(tb, -3)
MC(f'Two towns have {G(ta)} and {G(tb)} people. Round each number to the nearest thousand, then find the difference.', ra - rb,
   [(ra - rb, None), (rnd(ta - tb, -3), 'subtracted first, then rounded'), (ta - tb, 'did not round'),
    (ra + rb, 'added the rounded numbers'), (rnd(ta, -4) - rnd(tb, -4), 'rounded to the nearest ten thousand')],
   f'{G(ta)} → {G(ra)}.\n{G(tb)} → {G(rb)}.\n{G(ra)} − {G(rb)} = {G(ra - rb)}', 'Work step by step')
sm7 = min(n for n in range(10 ** 6, 2 * 10 ** 6) if len(set(str(n))) == 7)
MC('What is the smallest 7-digit number that has 7 different digits?', sm7,
   [(sm7, None), (1203456, 'put the 0 third instead of second'), (1234567, 'forgot that 0 can go second'),
    (1032456, 'swapped the 2 and the 3'), (1023465, 'swapped the last two digits')],
   f'The first digit cannot be 0, so it is 1.\nThen use the smallest digits left in order: 0, 2, 3, 4, 5, 6.\nSo the number is {G(sm7)}', 'List systematically')
gap = R(10 ** 6, 10); pt = gap * 6 + gap / 2
MC(f'A number line goes from 0 to {G(10 ** 6)} in 10 equal gaps. An arrow points halfway between the 6th and 7th marks after 0. What number does it point to?', pt,
   [(pt, None), (gap * 6, 'took the 6th mark'), (gap * 5 + gap / 2, 'counted 0 as the first mark'), (pt / 10, 'took each gap as 10 thousand'),
    (gap * 6 / 10, 'took the 6th mark, with gaps of 10 thousand')],
   f'Each gap is {G(10 ** 6)} ÷ 10 = {G(gap)}.\nThe 6th mark is {G(gap * 6)} and the 7th is {G(gap * 7)}.\nHalfway between them is {G(pt)}', 'Number line')

# ============================================================================ Unit 2 Integers (Year 6)
unit(2)
card('↔️', 'Negative numbers', 'Numbers to the left of 0 are negative.',
     'On a number line, the further left a number is, the smaller it is. −6 is further left than −2.',
     f'−6 or −2: which is smaller?\n−6 is 6 steps left of 0; −2 is 2 steps left\nso {G(min(-6, -2))} is smaller',
     'thinking −6 is larger than −2 because 6 is larger than 2.')
card('🌡️', 'Temperature changes', 'Warmer means move right; colder means move left.',
     'Start at the first temperature and count on or back. Crossing 0 is just another step.',
     f'−4 °C, then 9 degrees warmer:\n−4 + 9 = {G(-4 + 9)}\nso it is {G(-4 + 9)} °C',
     'answering −13 °C, which goes the wrong way.')
card('👣', 'Steps across zero', 'Count to 0, then count on.',
     'The distance between a negative number and a positive number is the steps to 0 plus the steps after 0.',
     f'From −3 to 5:\n3 steps to 0, then 5 more\n3 + 5 = {5 - (-3)} steps',
     'taking 3 from 5 and getting 2.')
Q('L1', 'Which is colder, −7 °C or −3 °C?', min(-7, -3), kind='temp', strat='Number line',
  h='−7 is further left of 0 than −3.\nSo −7 °C is colder.')
Q('L1', 'What number is 4 less than 1?', 1 - 4, strat='Number line', h='Start at 1 and count back 4: 0, −1, −2, −3.\nSo it is −3.')
Q('L1', 'Which is greater: −8 or −12?', max(-8, -12), strat='Number line', h='−8 is closer to 0 than −12, so it is further right.\nSo −8 is greater.')
Q('L1', 'The number line goes from −5 to 5. What number is at the question mark?', -3, strat='Number line', fig=NL(-5, 5, 1, every=5, ask=[-3]),
  h='Each gap is 1.\nThe question mark is 3 gaps left of 0.\nSo it is −3.')
Q('L1', 'It is 2 °C. The temperature falls 6 degrees. What is the new temperature?', 2 - 6, kind='temp', strat='Number line',
  h='Start at 2 and count back 6.\n2 steps to 0, then 4 more: −4.\nSo it is −4 °C.')
L1n = [3, -1, 0, -10]
Q('L1', 'Which number is the smallest: 3, −1, 0 or −10?', min(L1n), strat='Number line', h='The smallest number is the one furthest left on the number line.\n−10 is furthest left.')
Q('L1', 'What number is 5 more than −2?', -2 + 5, strat='Number line', h='Start at −2 and count on 5: −1, 0, 1, 2, 3.\nSo it is 3.')
Q('L1', 'Which integer is 1 less than −9?', -9 - 1, strat='Number line', h='1 less means one step left.\nOne step left of −9 is −10.')
Q('L2', 'At 6 am it is −5 °C. By noon it is 7 degrees warmer. What is the temperature at noon?', -5 + 7, kind='temp', strat='Number line',
  h='−5 + 7: 5 steps up to 0, then 2 more.\nSo it is 2 °C.')
Q('L2', 'The coldest it got today was −6 °C and the warmest was 9 °C. How many degrees apart are they?', 9 - (-6), kind='temp', strat='Number line',
  h='From −6 to 0 is 6 degrees.\nFrom 0 to 9 is 9 degrees.\n6 + 9 = 15.')
Q('L2', 'A lift is at floor 3. It goes down 5 floors, then up 1 floor. The ground floor is 0. Which floor is it on now?', 3 - 5 + 1, strat='Number line',
  h='3 − 5 = −2.\n−2 + 1 = −1.\nSo it is on floor −1.')
Q('L2', 'What is −4 + 10 − 3?', -4 + 10 - 3, strat='Number line', h='−4 + 10 = 6.\n6 − 3 = 3.')
Q('L2', 'What number is halfway between −6 and 2?', R(-6 + 2, 2), strat='Number line',
  h='From −6 to 2 is 8 steps.\nHalf of 8 is 4.\n−6 + 4 = −2.')
Q('L2', 'Start at −7 on a number line. Jump 4 to the right, then 9 to the left. Where do you land?', -7 + 4 - 9, strat='Number line',
  h='−7 + 4 = −3.\n−3 − 9 = −12.')
Q('L2', 'How many integers are there from −3 to 4, counting both −3 and 4?', len(range(-3, 5)), strat='List systematically', noun=('integer', 'integers'),
  h='−3, −2, −1, 0, 1, 2, 3, 4.\nThat is 3 negative numbers, 0, and 4 positive numbers: 8.')
tt = [-2, 1, -5, 0]
Q('L2', 'Four nights were −2 °C, 1 °C, −5 °C and 0 °C. What is the difference between the warmest night and the coldest night?', max(tt) - min(tt), kind='temp', strat='Number line',
  h='The warmest was 1 °C and the coldest was −5 °C.\nFrom −5 to 0 is 5, and from 0 to 1 is 1.\n5 + 1 = 6.')
lf = 2 - 6 + 3 - 4
MC('A lift starts at floor 2. It goes down 6 floors, up 3 floors, then down 4 floors. The ground floor is 0. Which floor does it stop at?', lf,
   [(lf, None), (2 - 6 - 3 - 4, 'treated every move as down'), (2 - 6 + 3, 'forgot the last move down'), (-lf, 'lost the minus sign'),
    (2 + 6 + 3 + 4, 'added every number')],
   f'2 − 6 = −4.\n−4 + 3 = −1.\n−1 − 4 = {G(lf)}', 'Number line')
tm = -8 + 3 * 5
MC('At midnight it was −8 °C. It got 3 degrees warmer every hour for 5 hours. What was the temperature then?', tm,
   [(tm, None), (-8 - 15, 'went down instead of up'), (-8 + 3 + 5, 'added 3 and 5 instead of multiplying'), (-8 + 3 * 4, 'counted only 4 hours'),
    (-8 + 3, 'counted only one hour')],
   f'5 hours × 3 degrees = 15 degrees warmer.\n−8 + 15 = {tm}', 'Number line', fmt='°C')
MC('Two integers are 9 apart on a number line. One of them is −4. The other one is greater than 0. What is it?', -4 + 9,
   [(-4 + 9, None), (4 + 9, 'took −4 as 4'), (-4 - 9, 'went left instead of right'), (9, 'counted 9 from 0'), (4, 'counted only the steps to 0')],
   f'Start at −4 and count 9 to the right.\n4 steps to 0, then 5 more.\nSo the other integer is {-4 + 9}', 'Number line')
hw = R(-15 + 7, 2)
MC('What number is halfway between −15 and 7?', hw,
   [(hw, None), (R(7 - (-15), 2), 'gave half the distance, not the number'), (-15 + 7, 'added the numbers but did not halve'),
    (-hw, 'lost the minus sign'), (R(-15 - 7, 2), 'took 7 as −7')],
   f'From −15 to 7 is 15 + 7 = 22 steps.\nHalf of 22 is 11.\n−15 + 11 = {G(hw)}', 'Number line')
s7 = 14 - 5 * 6
MC('A pattern goes 14, 9, 4, −1, … What is the 7th number?', s7,
   [(s7, None), (14 - 5 * 5, 'gave the 6th number'), (14 - 5 * 7, 'gave the 8th number'), (-s7, 'lost the minus sign'),
    (14 - 4 * 6, 'took away 4 each time')],
   f'Each number is 5 less than the one before.\nThe 7th number is 6 steps after 14: 14 − 6 × 5 = 14 − 30 = {G(s7)}', 'Spot the structure')
tc = 4 + 17 - 22
MC('In Town A it was 4 °C. Town B was 17 degrees warmer than Town A. Town C was 22 degrees colder than Town B. What was the temperature in Town C?', tc,
   [(tc, None), (-tc, 'lost the minus sign'), (4 - 17 + 22, 'went the wrong way both times'), (4 + 17 + 22, 'added every number'),
    (4 - 17 - 22, 'took both changes as colder')],
   f'Town B: 4 + 17 = 21 °C.\nTown C: 21 − 22 = {G(tc)} °C', 'Work step by step', fmt='°C')

# ============================================================================ Unit 3 Decimals to 3 places (Year 5)
unit(3)
card('🔍', 'Thousandths', 'The third place after the point is thousandths.',
     'One whole is 1 000 thousandths. 0.375 is 3 tenths, 7 hundredths and 5 thousandths.'.replace('1 000', G(1000)),
     f'0.3 + 0.07 + 0.005 = {G(R("0.375"))}', 'writing 5 thousandths as 0.5 or 0.05. It is 0.005.')
card('⚖️', 'Comparing decimals', 'Give each number the same number of places.',
     'Write zeros at the end so the numbers have the same number of decimal places. Then compare them like whole numbers.',
     f'0.305 or 0.35?\n0.305 and 0.350\n350 thousandths > 305 thousandths, so {G(max(R("0.305"), R("0.35")))} is larger',
     'thinking the number with more digits is larger.')
card('📏', 'Halfway on a number line', 'Add a zero, then find the middle.',
     'To find halfway between two decimals, write them with one more place. The middle is then easy to see.',
     f'Halfway between 0.4 and 0.5:\n0.40 and 0.50\nhalfway is {G((R("0.4") + R("0.5")) / 2)}',
     'writing 0.405, which is much closer to 0.4.')
Q('L1', 'Write 7 thousandths as a decimal.', R(7, 1000), strat='Spot the structure', h='Thousandths are the third place after the point.\n7 thousandths = 0.007.')
Q('L1', f'What digit is in the thousandths place of {G(R("4.286"))}?', 6, strat='Spot the structure', h='In 4.286: 2 tenths, 8 hundredths, 6 thousandths.\nThe thousandths digit is 6.')
Q('L1', 'Which is larger: 0.45 or 0.405?', max(R('0.45'), R('0.405')), strat='Number line', h='Write both with 3 places: 0.450 and 0.405.\n450 thousandths is more than 405 thousandths.\nSo 0.45 is larger.')
Q('L1', 'Write 0.6 + 0.04 + 0.009 as one decimal.', R('0.6') + R('0.04') + R('0.009'), strat='Spot the structure', h='6 tenths, 4 hundredths and 9 thousandths.\nSo it is 0.649.')
Q('L1', 'The number line goes from 0.2 to 0.3 in hundredths. What number is at the question mark?', R('0.27'), strat='Number line',
  fig=NL(0.2, 0.3, 0.01, every=5, ask=[0.27]), h='Each gap is 0.01.\nThe question mark is 7 gaps after 0.2.\nSo it is 0.27.')
Q('L1', 'Write 253/1000 as a decimal.'.replace('1000', G(1000)), R(253, 1000), strat='Spot the structure', h='253 thousandths fills the first three places after the point.\nSo it is 0.253.')
Q('L1', 'How many thousandths are in 0.04?', R('0.04') * 1000, strat='Spot the structure', noun=('thousandth', 'thousandths'),
  h='1 hundredth = 10 thousandths.\n0.04 is 4 hundredths = 40 thousandths.')
Q('L1', 'What is 0.01 more than 3.295?', R('3.295') + R('0.01'), strat='Spot the structure', h='0.01 more adds 1 to the hundredths digit, which is 9.\n9 + 1 = 10 hundredths = 1 more tenth.\n3.295 + 0.01 = 3.305.')
o3 = [R('0.71'), R('0.701'), R('0.7')]
Q('L2', 'Put 0.71, 0.701 and 0.7 in order from smallest to largest. Which number is in the middle?', sorted(o3)[1], strat='Number line',
  h='Write them with 3 places: 0.710, 0.701, 0.700.\nIn order: 0.7, 0.701, 0.71.\nThe middle number is 0.701.')
Q('L2', '2.465 = 2 + 0.4 + ☐ + 0.005. What number goes in the box?', R('2.465') - 2 - R('0.4') - R('0.005'), strat='Spot the structure',
  h='2.465 has 2 ones, 4 tenths, 6 hundredths and 5 thousandths.\nThe missing part is 6 hundredths = 0.06.')
Q('L2', 'Lena jumped 3.48 m and Noah jumped 3.405 m. How many metres further did Lena jump?', R('3.48') - R('3.405'), kind='meas', u='m', strat='Work step by step',
  h='3.48 = 3.480.\n3.480 − 3.405 = 0.075.\nSo Lena jumped 0.075 m further.')
Q('L2', 'Which decimal is exactly halfway between 0.7 and 0.71?', (R('0.7') + R('0.71')) / 2, strat='Number line',
  h='Write them with 3 places: 0.700 and 0.710.\nHalfway is 0.705.')
Q('L2', 'A number has 4 ones, 0 tenths, 7 hundredths and 2 thousandths. What number do you get if you add 3 tenths to it?', R('4.072') + R('0.3'), strat='Spot the structure',
  h='The number is 4.072.\nAdding 3 tenths makes the tenths digit 3.\n4.072 + 0.3 = 4.372.')
o4 = [R('1.09'), R('1.9'), R('1.009'), R('1.1')]
Q('L2', 'Put 1.09, 1.9, 1.009 and 1.1 in order from largest to smallest. Which number is second?', sorted(o4, reverse=True)[1], strat='Number line',
  h='Write them with 3 places: 1.090, 1.900, 1.009, 1.100.\nLargest to smallest: 1.9, 1.1, 1.09, 1.009.\nThe second is 1.1.')
Q('L2', 'The number line goes from 1.4 to 1.5 in hundredths. What number is 0.005 more than the number at the question mark?', R('1.43') + R('0.005'), strat='Number line',
  fig=NL(1.4, 1.5, 0.01, every=5, ask=[1.43]), h='The question mark is 3 gaps after 1.4: it is 1.43.\n1.43 + 0.005 = 1.435.')
Q('L2', 'How many thousandths make 1.2?', R('1.2') * 1000, strat='Spot the structure', noun=('thousandth', 'thousandths'),
  h=f'1 whole = {G(1000)} thousandths.\n0.2 = 200 thousandths.\n{G(1000)} + 200 = {G(1200)}.')
mid = (R('0.35') + R('0.4')) / 2
MC('Which decimal is exactly halfway between 0.35 and 0.4?', mid,
   [(mid, None), (R('0.35') + R('0.4'), 'added the numbers but did not halve'), ((R('0.4') - R('0.35')) / 2, 'gave half the gap, not the number'),
    (R('0.4') - R('0.35'), 'gave the gap between them'), (R('0.355'), 'took 0.4 as 0.36')],
   f'Write them with 3 places: 0.350 and 0.400.\nThe gap is 0.05 and half of it is 0.025.\n0.35 + 0.025 = {G(mid)}', 'Number line')
d3 = [R('0.' + ''.join(p_)) for p_ in permutations('307')]
best = min(d3, key=lambda z: abs(z - R(1, 2)))
MC('Put the digits 3, 0 and 7 after "0." in any order, using each once. Which decimal is closest to 0.5?', best,
   [(best, None), (max(d3), 'made the largest decimal'), (min(d3), 'made the smallest decimal'),
    (min(z for z in d3 if z > R(1, 2)), 'took the smallest decimal above 0.5'), (R('0.307'), 'put the digits in the order given')],
   f'The decimals are {", ".join(D3(z) for z in sorted(d3))}.\n0.370 is 0.130 below 0.5; 0.703 is 0.203 above.\nSo the closest is {D3(best)}', 'Guess and check', fmt='3dp')
ord_r = '0.085, 0.5, 0.508, 0.58'
MC('Which list is in order from smallest to largest?', 'right',
   [(ord_r, 'right', None), ('0.5, 0.58, 0.085, 0.508', 'w1', 'read the digits after the point as whole numbers'),
    ('0.58, 0.508, 0.5, 0.085', 'w2', 'put them from largest to smallest'), ('0.085, 0.5, 0.58, 0.508', 'w3', 'thought 0.58 is less than 0.508 because 58 is less than 508'),
    ('0.5, 0.085, 0.508, 0.58', 'w4', 'put 0.5 first because it has the fewest digits')],
   'Write them with 3 places: 0.508, 0.580, 0.500, 0.085.\nIn order: 0.085, 0.500, 0.508, 0.580', 'Number line')
tms = [R('12.305'), R('12.35'), R('12.3'), R('12.035')]
MC('Mei swam four races. Her times were 12.305 s, 12.35 s, 12.3 s and 12.035 s. How much faster was her fastest time than her slowest time?', max(tms) - min(tms),
   [(max(tms) - min(tms), None), (R('12.35') - R('12.3'), 'took 12.3 s as the fastest'), (R('12.305') - R('12.035'), 'took 12.305 s as the slowest'),
    (R('12.35') - R('12.305'), 'took 12.305 s as the fastest'), (R('12.3') - R('12.035'), 'took 12.3 s as the slowest')],
   f'Write the times with 3 places: 12.305, 12.350, 12.300, 12.035.\nFastest (smallest) 12.035 s; slowest (largest) 12.35 s.\n12.350 − 12.035 = {G(max(tms) - min(tms))}', 'Work step by step', fmt='s')
MC('I am a decimal between 2.4 and 2.5. My hundredths digit is 3. My thousandths digit is double my hundredths digit. What am I?', R('2.436'),
   [(R('2.436'), None), (R('2.036'), 'left out the 4 tenths'), (R('2.336'), 'used 3 tenths'), (R('2.433'), 'made the thousandths the same as the hundredths'),
    (R('2.43'), 'left out the thousandths')],
   'Between 2.4 and 2.5: 2 ones and 4 tenths.\nHundredths 3, thousandths 2 × 3 = 6.\nSo the number is 2.436', 'Spot the structure')
P_, Q_ = R('0.62'), R('0.68')
MC('On a number line, P is at 0.62 and Q is at 0.68. R is one third of the way from P to Q. Where is R?', P_ + (Q_ - P_) / 3,
   [(P_ + (Q_ - P_) / 3, None), (P_ - (Q_ - P_) / 3, 'moved the jump the wrong way, back from P'), ((P_ + Q_) / 2, 'went halfway'), ((Q_ - P_) / 3, 'gave the size of the jump'),
    (P_ + R('0.01'), 'moved only one hundredth')],
   f'From 0.62 to 0.68 is 0.06.\nOne third of 0.06 is 0.02.\n0.62 + 0.02 = {G(P_ + (Q_ - P_) / 3)}', 'Number line')

# ============================================================================ Unit 4 Fractions, decimals, percentages; % of a quantity (Year 6)
unit(4)
card('💯', 'Per cent means out of 100', 'A percentage is a fraction out of 100.',
     '35% means 35 out of 100. It is the fraction 35/100 and the decimal 0.35.',
     f'35% = 35/100 = {G(R(35, 100))}', 'writing 35% as 3.5. It is 0.35.')
card('🧭', 'Benchmark percentages', '50% is a half, 25% is a quarter, 10% is a tenth.',
     'Learn the benchmarks: 50% = 1/2, 25% = 1/4, 75% = 3/4, 10% = 1/10, 1% = 1/100. They make finding a percentage quick.',
     f'25% of 36\n= 1/4 of 36\n= 36 ÷ 4 = {36 // 4}', 'thinking 25% of 36 is 25, or 36 − 25 = 11.')
card('🔟', 'Using 10%', 'Find 10%, then build up.',
     'To find 10%, divide by 10. Then 20% is double that, 30% is three times, 5% is half.',
     f'30% of 70\n10% of 70 = 7\n30% = 3 × 7 = {3 * 7}', 'dividing 70 by 30. A percentage is out of 100, not out of the number.')
card('🏷️', 'Discounts', 'Find the discount, then take it away.',
     'A discount is a percentage of the price. Work out the discount in dollars, then take it from the price.',
     f'$60 with 25% off\n25% of $60 = ${60 // 4}\n$60 − ${60 // 4} = ${60 - 60 // 4}', 'stopping at the discount ($15) and forgetting to take it away.')
Q('L1', 'What is 3/4 as a percentage?', 75, kind='pct', strat='Spot the structure', h='3/4 = 75/100.\nSo it is 75%.')
Q('L1', 'Write 40% as a decimal.', R(40, 100), strat='Spot the structure', h='40% = 40/100 = 0.40 = 0.4.')
Q('L1', 'Write 10% as a fraction.', R(1, 10), kind='frac', form='fraction', simplest=True, strat='Spot the structure', h='10% = 10/100.\nIn simplest form that is 1/10.')
Q('L1', 'What is 50% of 86?', R(86, 2), strat='Spot the structure', h='50% is a half.\nHalf of 86 is 43.')
Q('L1', 'What is 10% of 250?', R(250, 10), strat='Spot the structure', h='10% is a tenth.\n250 ÷ 10 = 25.')
Q('L1', 'What is 25% of 64?', R(64, 4), strat='Spot the structure', h='25% is a quarter.\n64 ÷ 4 = 16.')
grid = ['#' * 10] * 3 + ['#' * 7 + '...'] + ['.' * 10] * 6
Q('L1', 'How much of the grid is shaded, as a percentage?', 37, kind='pct', strat='Draw a diagram', fig=SQ(10, 10, [grid[::-1]]),
  h='The grid has 100 squares.\n3 full rows of 10 and 7 more are shaded: 37 squares.\n37 out of 100 = 37%.')
Q('L1', 'Write 0.09 as a percentage.', 9, kind='pct', strat='Spot the structure', h='0.09 = 9 hundredths = 9/100.\nSo it is 9%.')
Q('L2', 'What is 75% of 36?', R(75, 100) * 36, strat='Work step by step', h='25% of 36 = 36 ÷ 4 = 9.\n75% = 3 × 9 = 27.')
Q('L2', 'What is 20% of $45?', R(20, 100) * 45, kind='money', strat='Work step by step', h='10% of $45 = $4.50.\n20% = 2 × $4.50 = $9.')
Q('L2', 'A $40 game has 25% off. What is the sale price?', 40 - R(25, 100) * 40, kind='money', strat='Work step by step',
  h='25% of $40 = $40 ÷ 4 = $10.\n$40 − $10 = $30.')
Q('L2', 'What is 30% of 120?', R(30, 100) * 120, strat='Work step by step', h='10% of 120 = 12.\n30% = 3 × 12 = 36.')
Q('L2', 'Ana got 18 out of 20 on a test. What is her score as a percentage?', R(18, 20) * 100, kind='pct', strat='Scaling',
  h='18/20: multiply the top and bottom by 5.\n18/20 = 90/100 = 90%.')
Q('L2', 'There are 25 students in a class. 60% of them walk to school. How many students walk?', R(60, 100) * 25, strat='Work step by step', noun=('student', 'students'),
  h='10% of 25 = 2.5.\n60% = 6 × 2.5 = 15.')
Q('L2', 'Kofi has $120. He spends 25% on a game and 10% on a book. How much money does he have left?', 120 - R(25, 100) * 120 - R(10, 100) * 120, kind='money', strat='Work step by step',
  h='25% of $120 = $30.\n10% of $120 = $12.\n$120 − $30 − $12 = $78.')
Q('L2', 'What is 1/8 as a percentage?', R(100, 8), kind='pct', strat='Spot the structure', h='1/4 = 25%.\n1/8 is half of 1/4, so it is half of 25%.\n25 ÷ 2 = 12.5, so 12.5%.')
p0 = 160; p1 = p0 - p0 * R(25, 100); p2 = p1 - p1 * R(10, 100)
MC('A $160 jacket has 25% off. Then the shop takes a further 10% off the new price. What is the final price?', p2,
   [(p2, None), (p0 - p0 * R(35, 100), 'took 35% off the first price'), (p1, 'forgot the second discount'), (p1 + p1 * R(10, 100), 'added the 10% instead of taking it off'),
    (p0 - p0 * R(10, 100), 'took off only 10%')],
   f'25% of $160 = $40, so the price is $120.\n10% of $120 = $12.\n$120 − $12 = {M(p2)}', 'Work step by step', fmt='money')
cl = 30; wk = R(40, 100) * cl; bk = R(1, 3) * cl
MC('A class has 30 students. 40% of them walk to school, 1/3 ride a bike and the rest come by car. How many come by car?', cl - wk - bk,
   [(cl - wk - bk, None), (bk, 'gave the bike riders'), (wk, 'gave the walkers'), (cl - wk, 'forgot the bike riders'), (cl - bk, 'forgot the walkers')],
   f'40% of 30 = 12 walk.\n1/3 of 30 = 10 ride a bike.\n30 − 12 − 10 = {cl - wk - bk}', 'Work step by step')
vals = [('0.7', R('0.7')), ('3/4', R(3, 4)), ('72%', R(72, 100)), ('0.705', R('0.705')), ('7/10', R(7, 10))]
big = max(vals, key=lambda z: z[1])[0]
why = {'0.7': 'it is 0.70, less than 0.75', '72%': 'chose it because 72 looks like the biggest number', '0.705': 'chose it because it has the most digits', '7/10': 'it is 0.7, the same as 0.7'}
MC('Which is the largest: 0.7, 3/4, 72%, 0.705 or 7/10?', big,
   [(t_, t_, None if t_ == big else why[t_]) for t_, _ in vals],
   'Write each as a decimal: 0.7, 0.75, 0.72, 0.705, 0.7.\nThe largest is 0.75, which is 3/4', 'Spot the structure')
q25 = 18; whole = q25 * 4
MC('25% of a number is 18. What is 75% of the number?', whole * R(3, 4),
   [(whole * R(3, 4), None), (whole, 'gave the whole number'), (q25 * R(3, 4), 'took 75% of 18'), (q25 * 2, 'found 50%'), (q25 + 6, 'added 6 to 18')],
   f'25% is 18, so 75% is 3 times as much.\n3 × 18 = {whole * 3 // 4}', 'Work step by step')
sa = 50 - 50 * R(20, 100); sb = 48 - 48 * R(10, 100)
MC('Shop A sells a $50 bag with 20% off. Shop B sells the same bag for $48 with 10% off. How much cheaper is the cheaper shop?', abs(sa - sb),
   [(abs(sa - sb), None), (R(2), 'compared the first prices'), (abs(50 * R(20, 100) - 48 * R(10, 100)), 'compared the discounts, not the prices'),
    (min(sa, sb), 'gave the cheaper price'), (max(sa, sb), 'gave the dearer price')],
   f'Shop A: 20% of $50 = $10, so {M(sa)}.\nShop B: 10% of $48 = $4.80, so {M(sb)}.\n{M(sb)} − {M(sa)} = {M(abs(sa - sb))}', 'Work step by step', fmt='money')
bl = R(35, 100) * 100; rd = R(1, 4) * 100; gr = R('0.2') * 100
MC('A grid has 100 squares. 35% of them are blue, 1/4 are red and 0.2 of them are green. How many squares are not coloured?', 100 - bl - rd - gr,
   [(100 - bl - rd - gr, None), (bl + rd + gr, 'gave the coloured squares'), (100 - bl - rd, 'forgot the green squares'), (100 - bl - rd - 2, 'took 0.2 as 2 squares'),
    (100 - bl - 4 - gr, 'took 1/4 as 4 squares')],
   f'Blue: 35. Red: 1/4 of 100 = 25. Green: 0.2 of 100 = 20.\n35 + 25 + 20 = 80 are coloured.\n100 − 80 = {100 - bl - rd - gr}', 'Work step by step')

# ============================================================================ Unit 5 Adding and subtracting numbers of any size (Year 5)
unit(5)
card('➕', 'Column addition', 'Line up the places and regroup.',
     'Add the ones first. When a column adds to 10 or more, carry the ten to the next column.',
     f'{G(5678)} + {G(2845)}\nones 8 + 5 = 13: write 3, carry 1\n= {G(5678 + 2845)}', 'forgetting to carry and getting a number that is too small.')
def colwise(a_, b_):
    """Subtract each column the "easy" way: the smaller digit from the larger (the common mistake)."""
    sa_, sb_ = str(a_), str(b_).rjust(len(str(a_)), '0')
    return int(''.join(str(abs(int(x) - int(y))) for x, y in zip(sa_, sb_)))
card('➖', 'Subtracting across zeros', 'Regroup from the first digit that is not 0.',
     f'To take {G(2368)} from {G(7000)}, rename {G(7000)} as 6 thousands, 9 hundreds, 9 tens and 10 ones.',
     f'{G(7000)} − {G(2368)}\n= {G(7000 - 2368)}', f'taking the smaller digit from the larger in each column and getting {G(colwise(7000, 2368))}.')
ea, eb = 38912, 21305
card('🤔', 'Estimate to check', 'Round first to see if your answer is sensible.',
     'Round each number to make an easy sum. Your exact answer should be close to it.',
     f'{G(ea)} + {G(eb)}\nabout {G(rnd(ea, -3))} + {G(rnd(eb, -3))} = {G(rnd(ea, -3) + rnd(eb, -3))}\nexact: {G(ea + eb)}', 'not checking, and missing an answer that is 10 times too big.')
card('📊', 'Bar model: sum and difference', 'Take away the difference, then halve.',
     'If two numbers add to a total and you know their difference, the larger is (total + difference) ÷ 2.',
     f'They add to 500 and differ by 120.\nlarger = (500 + 120) ÷ 2 = {(500 + 120) // 2}\nsmaller = {(500 + 120) // 2} − 120 = {(500 - 120) // 2}', 'taking 120 from 500 and stopping at 380.')
Q('L1', f'What is {G(6357)} + {G(2816)}?', 6357 + 2816, strat='Bar model', h=f'Add the ones, tens, hundreds and thousands, carrying when you need to.\n{G(6357)} + {G(2816)} = {G(6357 + 2816)}.')
Q('L1', f'What is {G(8000)} − {G(3645)}?', 8000 - 3645, strat='Bar model', h=f'Regroup {G(8000)} as 7 thousands, 9 hundreds, 9 tens and 10 ones.\n{G(8000)} − {G(3645)} = {G(8000 - 3645)}.')
Q('L1', f'What is {G(45600)} + {G(23800)}?', 45600 + 23800, strat='Bar model', h=f'456 hundreds + 238 hundreds = 694 hundreds.\nSo it is {G(69400)}.')
Q('L1', f'What is {G(92418)} − {G(37509)}?', 92418 - 37509, strat='Bar model', h=f'Subtract column by column, regrouping where the top digit is smaller.\n{G(92418)} − {G(37509)} = {G(92418 - 37509)}.')
Q('L1', f'What is {G(125000)} + {G(375000)}?', 125000 + 375000, strat='Spot the structure', h=f'125 thousands + 375 thousands = 500 thousands.\nSo it is {G(500000)}.')
Q('L1', f'Round each number to the nearest thousand, then add: {G(4812)} + {G(3296)}.', rnd(4812, -3) + rnd(3296, -3), strat='Work step by step', unrounded=4812 + 3296,
  h=f'{G(4812)} → {G(5000)}.\n{G(3296)} → {G(3000)}.\n{G(5000)} + {G(3000)} = {G(8000)}.')
Q('L1', f'What is {G(10 ** 6)} − 1?', 10 ** 6 - 1, strat='Spot the structure', h=f'The number just before {G(10 ** 6)} is {G(999999)}.')
Q('L1', f'What is {G(3047)} + {G(5960)} + 999?', 3047 + 5960 + 999, strat='Spot the structure', h=f'Add 999 as {G(1000)} − 1.\n{G(3047)} + {G(5960)} = {G(9007)}.\n{G(9007)} + {G(1000)} − 1 = {G(10006)}.')
Q('L2', f'A school raised {M(12450)} in Term 1 and {M(9785)} in Term 2. Its goal is {M(25000)}. How much more does it need?', 25000 - 12450 - 9785, kind='money', strat='Bar model',
  h=f'{M(12450)} + {M(9785)} = {M(22235)}.\n{M(25000)} − {M(22235)} = {M(2765)}.')
Q('L2', f'A stadium has {G(48500)} seats. {G(36780)} people are seated. Then {G(5250)} more people sit down. How many seats are empty?', 48500 - 36780 - 5250, strat='Bar model', noun=('seat', 'seats'),
  h=f'{G(36780)} + {G(5250)} = {G(42030)} seats are taken.\n{G(48500)} − {G(42030)} = {G(6470)}.')
Q('L2', f'What number must be added to {G(3785)} to make {G(10000)}?', 10000 - 3785, strat='Bar model', h=f'{G(10000)} − {G(3785)} = {G(6215)}.\nCheck: {G(3785)} + {G(6215)} = {G(10000)}.')
Q('L2', f'Subtract {G(2836)} from {G(9004)}.', 9004 - 2836, strat='Bar model', h=f'Regroup {G(9004)} as 8 thousands, 9 hundreds, 9 tens and 14 ones.\n{G(9004)} − {G(2836)} = {G(6168)}.')
Q('L2', f'A number take away {G(4368)} is {G(5927)}. What is the number?', 5927 + 4368, strat='Working backwards', h=f'Work backwards: add {G(4368)} to {G(5927)}.\n{G(5927)} + {G(4368)} = {G(10295)}.')
Q('L2', f"Ella's book has {G(1248)} pages. She reads 386 pages in week 1 and 457 pages in week 2. How many pages are left?", 1248 - 386 - 457, strat='Bar model', noun=('page', 'pages'),
  h=f'386 + 457 = 843 pages read.\n{G(1248)} − 843 = 405.')
Q('L2', f'{G(29870)} + {G(40210)} is about {G(70000)}. What is the exact answer?', 29870 + 40210, strat='Work step by step',
  h=f'Add the exact numbers: {G(29870)} + {G(40210)} = {G(70080)}.\nIt is close to the estimate, so it is sensible.')
Q('L2', f'Three numbers add to {G(20000)}. Two of them are {G(7385)} and {G(6950)}. What is the third number?', 20000 - 7385 - 6950, strat='Bar model',
  h=f'{G(7385)} + {G(6950)} = {G(14335)}.\n{G(20000)} − {G(14335)} = {G(5665)}.')
tot, dif = 2000, 384
MC(f'Two numbers add to {G(tot)}. Their difference is {dif}. What is the larger number?', R(tot + dif, 2),
   [(R(tot + dif, 2), None), (R(tot - dif, 2), 'gave the smaller number'), (tot - dif, 'took the difference from the total and stopped'), (tot + dif, 'added but did not halve'),
    (R(tot, 2), 'halved the total')],
   f'Take the difference away: {G(tot)} − {dif} = {G(tot - dif)}, which is two smaller numbers.\nSmaller: {G(tot - dif)} ÷ 2 = {G(R(tot - dif, 2))}.\nLarger: {G(R(tot - dif, 2))} + {dif} = {G(R(tot + dif, 2))}', 'Bar model')
tg, dg_ = 12150, 3450
MC(f'Jun scored {G(dg_)} more points than Priya. Together they scored {G(tg)} points. How many points did Jun score?', R(tg + dg_, 2),
   [(R(tg + dg_, 2), None), (R(tg - dg_, 2), 'gave Priya\'s points'), (tg - dg_, 'took the difference from the total and stopped'), (dg_, 'gave the difference'),
    (R(tg, 2), 'halved the total')],
   f'Priya: ({G(tg)} − {G(dg_)}) ÷ 2 = {G(R(tg - dg_, 2))}.\nJun: {G(R(tg - dg_, 2))} + {G(dg_)} = {G(R(tg + dg_, 2))}', 'Bar model')
def box_digits(carry_ones=True, carry_tens=True):
    """4 a 7 6 + 2 8 b 5 = 7 5 3 1: the digits a and b, with or without the carries."""
    c1 = 1 if carry_ones else 0
    b_ = (13 - 7 - c1) % 10; c2 = 1 if (carry_tens and 7 + b_ + c1 >= 10) else 0
    a_ = (15 - 8 - c2) % 10
    return f'{a_} and {b_}'
rgt = box_digits()
assert int(f'4{rgt[0]}76') + int(f'28{rgt[-1]}5') == 7531
MC('In the sum 4☐76 + 28☐5 = 7531, which digits go in the boxes (first box, then second box)?'.replace('7531', G(7531)), rgt,
   [(rgt, rgt, None), (box_digits(carry_ones=False), box_digits(carry_ones=False), 'forgot the carry from the ones'),
    (box_digits(carry_tens=False), box_digits(carry_tens=False), 'forgot the carry from the tens'),
    (box_digits(False, False), box_digits(False, False), 'forgot both carries'), (f'{rgt[-1]} and {rgt[0]}', 'swap', 'swapped the two digits')],
   f'Ones: 6 + 5 = 11, write 1, carry 1.\nTens: 7 + ☐ + 1 ends in 3, so ☐ = 5 and 1 is carried.\nHundreds: ☐ + 8 + 1 = 15, so ☐ = 6.\nSo the digits are {rgt}', 'Working backwards')
ex = 58906 - 21389 + 9742
MC(f'Which is the exact answer to {G(58906)} − {G(21389)} + {G(9742)}?', ex,
   [(ex, None), (58906 - 21389 - 9742, 'took away the last number too'), (ex - 1000, 'made a slip with the carried thousand'), (58906 - 21389, 'forgot the last number'),
    (ex + 100, 'made a regrouping slip in the hundreds')],
   f'Estimate: {G(59000)} − {G(21000)} + {G(10000)} = {G(48000)}.\n{G(58906)} − {G(21389)} = {G(37517)}.\n{G(37517)} + {G(9742)} = {G(ex)}', 'Work step by step')
st_ = 45678; pal = next(n for n in range(st_ + 1, st_ + 10000) if str(n) == str(n)[::-1]); pbel = max(n for n in range(st_ - 10000, st_) if str(n) == str(n)[::-1])
MC(f'A palindrome reads the same forwards and backwards, like {G(12321)}. What is the smallest number you can add to {G(st_)} to make a palindrome?', pal - st_,
   [(pal - st_, None), (pal, 'gave the palindrome, not the number added'), (st_ - pbel, 'went down to the palindrome below'),
    (int(str(st_)[::-1]) - st_, 'reversed the number and found the difference'), (pal - st_ + 100, 'went to the next palindrome after it')],
   f'The next palindrome after {G(st_)} is {G(pal)}.\n{G(pal)} − {G(st_)} = {pal - st_}', 'Guess and check')
sh = 12600; c_ = R(sh - 900 - (900 + 1500), 3); b_ = c_ + 900; a_ = b_ + 1500
assert a_ + b_ + c_ == sh
MC(f'A farmer has {G(sh)} sheep in three paddocks. Paddock A has {G(1500)} more sheep than Paddock B. Paddock B has 900 more than Paddock C. How many sheep are in Paddock A?', a_,
   [(a_, None), (R(sh, 3), 'shared the sheep equally'), (R(sh, 3) + 1500, 'added 1 500 to an equal share'.replace('1 500', G(1500))), (c_, 'gave Paddock C'), (b_, 'gave Paddock B')],
   f'Take away the extras so all three match C: {G(sh)} − 900 − {G(2400)} = {G(sh - 3300)}.\nC: {G(sh - 3300)} ÷ 3 = {G(c_)}. B: {G(b_)}.\nA: {G(b_)} + {G(1500)} = {G(a_)}', 'Bar model')

# ============================================================================ Unit 6 Decimals and problem solving (Year 6)
unit(6)
card('📐', 'Line up the points', 'Put the decimal points under each other.',
     'Write zeros so the numbers have the same number of places. Then add or subtract as with whole numbers.',
     f'4.5 + 2.375\n= 4.500 + 2.375\n= {G(R("4.5") + R("2.375"))}', 'lining up the last digits instead of the points, which adds tenths to thousandths.')
card('0️⃣', 'Subtracting from a whole number', 'Write the whole number with zeros after the point.',
     'To take a decimal from a whole number, write the whole number with the same number of places.',
     f'7 − 2.48\n= 7.00 − 2.48\n= {G(7 - R("2.48"))}', 'taking 2 from 7 and keeping the .48, which gives 5.48.')
card('🛒', 'Money in steps', 'Add the costs first, then subtract.',
     'In a problem with brackets or several costs, work out each step and write it down.',
     f'$20 − ($6.85 + $4.50)\n$6.85 + $4.50 = $11.35\n$20 − $11.35 = {M(20 - R("11.35"))}', 'taking away only one of the costs.')
Q('L1', 'What is 4.6 + 2.85?', R('4.6') + R('2.85'), strat='Spot the structure', h='4.60 + 2.85 = 7.45.')
Q('L1', 'What is 9.2 − 3.75?', R('9.2') - R('3.75'), strat='Spot the structure', h='9.20 − 3.75 = 5.45.')
Q('L1', 'What is 0.375 + 0.25?', R('0.375') + R('0.25'), strat='Spot the structure', h='0.375 + 0.250 = 0.625.')
Q('L1', 'What is 5 − 1.36?', 5 - R('1.36'), strat='Spot the structure', h='5.00 − 1.36 = 3.64.')
Q('L1', 'What is $7.85 + $12.40?', R('7.85') + R('12.40'), kind='money', strat='Spot the structure', h='$7.85 + $12.40 = $20.25.')
Q('L1', 'What is 12.06 − 4.7?', R('12.06') - R('4.7'), strat='Spot the structure', h='12.06 − 4.70 = 7.36.')
Q('L1', 'A ribbon is 2.4 m long. Tom cuts off 0.65 m. How many metres are left?', R('2.4') - R('0.65'), kind='meas', u='m', strat='Spot the structure',
  h='2.40 − 0.65 = 1.75.\nSo 1.75 m are left.')
Q('L1', 'What is 3.125 + 1.875?', R('3.125') + R('1.875'), strat='Spot the structure', h='0.125 + 0.875 = 1.\n3 + 1 + 1 = 5.')
Q('L2', 'What is $50 − ($18.45 + $9.90)?', 50 - (R('18.45') + R('9.90')), kind='money', strat='Work step by step', h='$18.45 + $9.90 = $28.35.\n$50 − $28.35 = $21.65.')
Q('L2', 'A bottle holds 2 L of juice. Hana pours out 0.35 L and then 0.8 L. How many litres are left?', 2 - R('0.35') - R('0.8'), kind='meas', u='L', strat='Work step by step',
  h='0.35 + 0.8 = 1.15 L poured.\n2 − 1.15 = 0.85.\nSo 0.85 L are left.')
Q('L2', 'Kai ran 2.75 km on Monday, 3.4 km on Tuesday and 1.85 km on Wednesday. How many kilometres did he run in all?', R('2.75') + R('3.4') + R('1.85'), kind='meas', u='km', strat='Spot the structure',
  h='2.75 + 1.85 = 4.6.\n4.6 + 3.4 = 8.\nSo he ran 8 km.')
Q('L2', 'Three parcels weigh 1.25 kg, 0.875 kg and 2.4 kg. What is their total mass in kilograms?', R('1.25') + R('0.875') + R('2.4'), kind='meas', u='kg', strat='Spot the structure',
  h='1.250 + 0.875 + 2.400 = 4.525.\nSo the total is 4.525 kg.')
Q('L2', 'A number plus 2.65 is 7.1. What is the number?', R('7.1') - R('2.65'), strat='Working backwards', h='Work backwards: 7.1 − 2.65.\n7.10 − 2.65 = 4.45.')
Q('L2', 'Ruby buys three things for $4.95, $2.50 and $6.75. She pays with $20. How much change does she get?', 20 - R('4.95') - R('2.50') - R('6.75'), kind='money', strat='Work step by step',
  h='$4.95 + $2.50 + $6.75 = $14.20.\n$20 − $14.20 = $5.80.')
Q('L2', 'What is the difference between 10.4 and 3.875?', R('10.4') - R('3.875'), strat='Spot the structure', h='10.400 − 3.875 = 6.525.')
sj = R('3.62'); lj = sj - R('0.18'); aj = lj + R('0.25')
Q('L2', "Sam jumped 3.62 m. Leo jumped 0.18 m less than Sam. Amir jumped 0.25 m more than Leo. How many metres did Amir jump?", aj, kind='meas', u='m', strat='Work step by step',
  h=f'Leo: 3.62 − 0.18 = {G(lj)}.\nAmir: {G(lj)} + 0.25 = {G(aj)}.')
tj, st = R('14.2'), R('0.3'); a1 = (tj - 6 * st) / 4
MC('Four jumps add up to 14.2 m. Each jump is 0.3 m longer than the one before. How long is the longest jump?', a1 + 3 * st,
   [(a1 + 3 * st, None), (a1, 'gave the shortest jump'), (tj / 4, 'shared 14.2 m equally'), (tj / 4 + st, 'added 0.3 m to an equal share'),
    (tj / 4 + 3 * st, 'added 0.9 m to an equal share')],
   f'The extras are 0.3 + 0.6 + 0.9 = 1.8 m.\n14.2 − 1.8 = 12.4, and 12.4 ÷ 4 = {G(a1)} m is the shortest.\nLongest: {G(a1)} + 0.9 = {G(a1 + 3 * st)} m', 'Spot the structure', fmt='m')
tk, sn = R('14.85'), R('6.95')
MC('Ivy pays for 2 tickets at $14.85 each and a $6.95 snack with a $50 note. How much change does she get?', 50 - 2 * tk - sn,
   [(50 - 2 * tk - sn, None), (50 - tk - sn, 'paid for only one ticket'), (50 - 2 * tk, 'forgot the snack'), (2 * tk + sn, 'gave the cost, not the change'),
    (50 - 2 * tk - sn + 1, 'made a carrying slip in the dollars')],
   f'2 × $14.85 = $29.70.\n$29.70 + $6.95 = $36.65.\n$50 − $36.65 = {M(50 - 2 * tk - sn)}', 'Work step by step', fmt='money')
cup = R('0.275')
MC('A jug holds 1.5 L of water. Tom fills 4 cups with 0.275 L each. How much water is left in the jug?', R('1.5') - 4 * cup,
   [(R('1.5') - 4 * cup, None), (R('1.5') - cup, 'took away only one cup'), (4 * cup, 'gave the water poured'), (R('1.5') - R('0.11'), 'read 1.1 as 0.11'),
    ((R('1.5') - 4 * cup) / 10, 'moved the decimal point')],
   f'4 × 0.275 = 1.1 L poured.\n1.5 − 1.1 = {G(R("1.5") - 4 * cup)}', 'Work step by step', fmt='L')
bk_, mn = R('8.95'), R('35.50')
MC('Ben has $35.50. He buys 3 books at $8.95 each. How much money does he have left?', mn - 3 * bk_,
   [(mn - 3 * bk_, None), (mn - bk_, 'paid for only one book'), (3 * bk_, 'gave the cost of the books'), (mn - 3 * bk_ + 1, 'made a slip with the carried dollar'),
    (mn + 3 * bk_, 'added instead of taking away')],
   f'3 × $8.95 = $26.85.\n$35.50 − $26.85 = {M(mn - 3 * bk_)}', 'Work step by step', fmt='money')
s0, sd_ = R('0.125'), R('0.125')
MC('A pattern goes 0.125, 0.25, 0.375, 0.5, … What is the 10th number?', s0 + 9 * sd_,
   [(s0 + 9 * sd_, None), (s0 + 8 * sd_, 'gave the 9th number'), (s0 + 10 * sd_, 'gave the 11th number'), (s0 * 5, 'gave the 5th number'),
    (s0 + 9 * R('0.1'), 'added 0.1 each time')],
   f'Each number is 0.125 more than the one before.\nThe 10th number is 9 steps after 0.125: 0.125 + 9 × 0.125 = 10 × 0.125 = {G(s0 + 9 * sd_)}', 'Spot the structure')
ly, mxf, zs = R('72.85'), R('1.9'), R('0.65')
MC('Lily ran 400 m in 72.85 s. Max was 1.9 s faster than Lily. Zara was 0.65 s slower than Max. What was Zara\'s time?', ly - mxf + zs,
   [(ly - mxf + zs, None), (ly + mxf + zs, 'thought faster means more seconds'), (ly - mxf, 'gave Max\'s time'), (ly - mxf - zs, 'took slower as fewer seconds'),
    (ly + zs, 'forgot that Max was faster')],
   f'Max: 72.85 − 1.9 = {G(ly - mxf)} s.\nZara: {G(ly - mxf)} + 0.65 = {G(ly - mxf + zs)} s', 'Work step by step', fmt='s')

# ============================================================================ Unit 7 Factors, multiples, primes; written methods (Year 5)
unit(7)
card('🧩', 'Factors come in pairs', 'Find factors in pairs that multiply to the number.',
     'Start at 1 and work up. Stop when the pairs start to repeat.',
     f'36: 1 × 36, 2 × 18, 3 × 12, 4 × 9, 6 × 6\nfactors: {", ".join(map(str, divisors(36)))} ({len(divisors(36))} factors)', 'forgetting 1 and the number itself.')
card('🔑', 'Prime numbers', 'A prime has exactly two factors: 1 and itself.',
     '1 is not prime (it has one factor). 2 is the only even prime. A number with more than two factors is composite.',
     f'The primes below 20:\n{", ".join(str(p_) for p_ in range(2, 20) if isprime(p_))}', 'thinking 9 is prime because it is odd. 9 = 3 × 3.')
card('🔁', 'Lowest common multiple', 'List multiples until they match.',
     'The lowest common multiple (LCM) of two numbers is the smallest number both go into.',
     f'Multiples of 4: 4, 8, 12, 16, …\nMultiples of 6: 6, 12, …\nLCM = {ilcm(4, 6)}', 'multiplying 4 × 6 = 24. 24 is a common multiple, but not the lowest.')
card('✖️', 'Written multiplication', 'Split the 2-digit number into tens and ones.',
     'Multiply by the ones, then by the tens (a multiple of 10), then add the two parts.',
     f'346 × 27\n= 346 × 20 + 346 × 7\n= {G(346 * 20)} + {G(346 * 7)}\n= {G(346 * 27)}', f'multiplying by 2 instead of 20 in the second row and getting {G(346 * 2 + 346 * 7)}.')
Q('L1', 'How many factors does 28 have?', len(divisors(28)), strat='List systematically', noun=('factor', 'factors'),
  h=f'Pairs: 1 × 28, 2 × 14, 4 × 7.\nFactors: {", ".join(map(str, divisors(28)))}.\nThat is {len(divisors(28))} factors.')
Q('L1', 'What is the smallest prime number greater than 30?', next(p_ for p_ in range(31, 100) if isprime(p_)), strat='List systematically',
  h='31 has only the factors 1 and 31.\nSo 31 is the smallest prime greater than 30.')
Q('L1', f'What is {G(1245)} × 6?', 1245 * 6, strat='Spot the structure', h=f'{G(1000)} × 6 = {G(6000)}, 200 × 6 = {G(1200)}, 45 × 6 = 270.\n{G(6000)} + {G(1200)} + 270 = {G(7470)}.')
Q('L1', 'What is the remainder when 87 is divided by 4?', 87 % 4, strat='Think about the remainder', h=f'4 × 21 = 84.\n87 − 84 = {87 % 4}.')
Q('L1', 'What is the lowest common multiple of 6 and 8?', ilcm(6, 8), strat='Lowest common multiple', h='Multiples of 8: 8, 16, 24.\n24 is also a multiple of 6.\nSo the LCM is 24.')
Q('L1', 'What is 34 × 26?', 34 * 26, strat='Spot the structure', h=f'34 × 20 = 680.\n34 × 6 = 204.\n680 + 204 = 884.')
Q('L1', 'What is the largest factor of 45 that is less than 45?', max(d for d in divisors(45) if d < 45), strat='List systematically', h='45 = 3 × 15.\nThe factors of 45 are 1, 3, 5, 9, 15 and 45.\nThe largest below 45 is 15.')
Q('L1', 'How many multiples of 7 are there from 1 to 50?', 50 // 7, strat='List systematically', noun=('multiple', 'multiples'),
  h='7, 14, 21, 28, 35, 42, 49.\nThat is 7 multiples (56 is more than 50).')
Q('L2', 'What is 236 × 34?', 236 * 34, strat='Spot the structure', h=f'236 × 30 = {G(7080)}.\n236 × 4 = 944.\n{G(7080)} + 944 = {G(8024)}.')
Q('L2', f'What is {G(2465)} × 8?', 2465 * 8, strat='Spot the structure', h=f'{G(2000)} × 8 = {G(16000)}, 400 × 8 = {G(3200)}, 65 × 8 = 520.\n{G(16000)} + {G(3200)} + 520 = {G(19720)}.')
Q('L2', 'Eggs are packed in boxes of 6. How many boxes can be filled with 143 eggs?', 143 // 6, strat='Think about the remainder', noun=('box', 'boxes'),
  h='143 ÷ 6 = 23 remainder 5.\nThe 5 eggs left over do not fill a box.\nSo 23 boxes are filled.')
Q('L2', 'A minibus holds 9 people. How many minibuses are needed for 85 people?', -(-85 // 9), strat='Think about the remainder', noun=('minibus', 'minibuses'),
  h='85 ÷ 9 = 9 remainder 4.\n9 minibuses carry 81 people; the other 4 need one more.\nSo 10 minibuses.')
pr = [p_ for p_ in range(11, 30) if isprime(p_)]
Q('L2', 'What is the sum of all the prime numbers between 10 and 30?', sum(pr), strat='List systematically',
  h=f'The primes are {", ".join(map(str, pr))}.\nTheir sum is {sum(pr)}.')
mf = max(range(41, 50), key=lambda n: len(divisors(n)))
assert sorted(len(divisors(n)) for n in range(41, 50))[-2] < len(divisors(mf))
Q('L2', 'Which number between 40 and 50 has the most factors?', mf, strat='List systematically',
  h=f'48 = 1 × 48 = 2 × 24 = 3 × 16 = 4 × 12 = 6 × 8: {len(divisors(48))} factors.\nNo other number from 41 to 49 has as many.')
Q('L2', 'One light flashes every 4 seconds and another every 10 seconds. They flash together now. After how many seconds will they next flash together?', ilcm(4, 10), kind='meas', u='s',
  strat='Lowest common multiple', h='Multiples of 10: 10, 20.\n20 is also a multiple of 4.\nSo they flash together after 20 seconds.')
Q('L2', 'What is 312 × 15?', 312 * 15, strat='Spot the structure', h=f'312 × 10 = {G(3120)}.\n312 × 5 = {G(1560)} (half of {G(3120)}).\n{G(3120)} + {G(1560)} = {G(4680)}.')
lc = ilcm(3, ilcm(4, 5)); sol = lc + 2
assert all(sol % d == 2 for d in (3, 4, 5)) and not any(all(n % d == 2 for d in (3, 4, 5)) for n in range(3, sol))
MC('What is the smallest number greater than 2 that leaves a remainder of 2 when it is divided by 3, by 4 and by 5?', sol,
   [(sol, None), (lc, 'gave the LCM and forgot the remainder'), (2 * lc + 2, 'gave the second such number'), (ilcm(4, 5) + 2, 'used only 4 and 5'),
    (ilcm(3, 4) + 2, 'used only 3 and 4')],
   f'A number 2 less than the answer is a multiple of 3, 4 and 5.\nLCM of 3, 4 and 5 = {lc}.\n{lc} + 2 = {sol}', 'Lowest common multiple')
def at(mins): h_, m_ = divmod(8 * 60 + mins, 60); return f'{(h_ - 1) % 12 + 1}:{m_:02d} am' if h_ < 12 else f'{(h_ - 1) % 12 + 1}:{m_:02d} pm'
lb = ilcm(12, 18)
MC('Bus A leaves every 12 minutes and Bus B leaves every 18 minutes. Both leave at 8:00 am. When do they next leave together?', at(lb),
   [(at(lb), at(lb), None), (at(12 * 18), at(12 * 18), 'multiplied 12 × 18 minutes'), (at(12 + 18), at(12 + 18), 'added 12 and 18 minutes'),
    (at(18 - 12), at(18 - 12), 'took 12 from 18 minutes'), (at(2 * lb), at(2 * lb), 'gave the second time they leave together')],
   f'Multiples of 18: 18, 36.\n36 is also a multiple of 12.\nThey leave together 36 minutes after 8:00 am: {at(lb)}', 'Lowest common multiple')
m3, m5, m15 = 100 // 3, 100 // 5, 100 // 15
MC('How many whole numbers from 1 to 100 are multiples of 3 or of 5 (or of both)?', m3 + m5 - m15,
   [(m3 + m5 - m15, None), (m3 + m5, 'counted the multiples of 15 twice'), (m3 + m5 - 2 * m15, 'took the multiples of 15 away twice'), (m15, 'counted only the multiples of both'),
    (m3, 'counted only the multiples of 3')],
   f'Multiples of 3: {m3}. Multiples of 5: {m5}.\nMultiples of both (of 15) are counted twice: {m15}.\n{m3} + {m5} − {m15} = {m3 + m5 - m15}', 'Count systematically')
pz = [n for n in range(51, 100) if isprime(n) and sum(map(int, str(n))) == 10]; assert pz == [73]
MC('I am a 2-digit prime number greater than 50. My digits add up to 10. What am I?', 73,
   [(73, None), (55, 'its digits add to 10, but it is not prime (5 × 11)'), (37, 'a prime with digits adding to 10, but less than 50'),
    (91, 'its digits add to 10, but it is not prime (7 × 13)'), (64, 'its digits add to 10, but it is even')],
   'Numbers above 50 with digits adding to 10: 55, 64, 73, 82, 91.\n55 = 5 × 11, 64 and 82 are even, 91 = 7 × 13.\nOnly 73 is prime', 'List systematically')
rows_, seats_, sold = 34, 28, 879
MC(f'A theatre has {rows_} rows with {seats_} seats in each row. {sold} tickets are sold. How many seats are empty?', rows_ * seats_ - sold,
   [(rows_ * seats_ - sold, None), (rows_ * seats_, 'gave the number of seats'), (rows_ * seats_ + sold, 'added the tickets'),
    ((rows_ + 1) * seats_ - sold, 'used one row too many'), ((rows_ - 1) * seats_ - sold, 'used one row too few')],
   f'34 × 28 = 34 × 20 + 34 × 8 = 680 + 272 = 952 seats.\n952 − 879 = {rows_ * seats_ - sold}', 'Work step by step')
stk = 158
MC(f'Lucas has {stk} stickers. He shares them equally among 7 friends, as many as he can, and keeps the rest. How many does he keep?', stk % 7,
   [(stk % 7, None), (stk // 7, 'gave the number each friend gets'), (stk // 7 + 1, 'rounded the share up'), (7 * (stk // 7), 'gave the stickers his friends get'),
    (stk - 7 * 22 + 2, 'thought 7 × 22 = 152')],
   f'158 ÷ 7 = 22 remainder {stk % 7} (7 × 22 = 154).\nSo he keeps {stk % 7}', 'Think about the remainder')

# ============================================================================ Unit 8 Larger numbers and decimals (Year 6)
unit(8)
card('➡️', '× and ÷ by 10, 100, 1 000'.replace('1 000', G(1000)), 'Each × 10 moves every digit one place to the left.',
     '× 10, × 100, × 1 000 move the digits 1, 2, 3 places left; ÷ moves them right. Zeros fill the empty places.'.replace('1 000', G(1000)),
     f'4.75 × 100 = {G(R("4.75") * 100)}\n36 ÷ {G(1000)} = {G(R(36, 1000))}', 'writing 4.75 × 100 as 4.7500. Adding zeros at the end of a decimal does not change it.')
card('✂️', 'Simplify before dividing', 'Halve both numbers until the division is easy.',
     'Halving both numbers keeps the answer the same. Keep halving until the divisor is small.',
     f'{G(1344)} ÷ 32\n= 672 ÷ 16\n= 336 ÷ 8\n= {1344 // 32}', 'halving only one of the numbers, which halves or doubles the answer.')
card('🧮', '4 digits × 2 digits', 'Multiply by the tens, then the ones, then add.',
     'Split the 2-digit number. Remember the 0 when you multiply by a multiple of 10.',
     f'{G(2315)} × 24\n= {G(2315)} × 20 + {G(2315)} × 4\n= {G(2315 * 20)} + {G(2315 * 4)}\n= {G(2315 * 24)}', f'forgetting the 0 when multiplying by 20 and writing {G(2315 * 2)} for {G(2315)} × 20.')
card('🚌', 'Remainders in stories', 'Decide what the remainder means.',
     'Sometimes you round up (you need another bus); sometimes you drop the remainder (only full boxes count).',
     f'{G(1000)} people, 48 seats in each bus\n{G(1000)} ÷ 48 = {1000 // 48} remainder {1000 % 48}\nso {1000 // 48 + 1} buses are needed', f'answering {1000 // 48} buses and leaving {1000 % 48} people behind.')
Q('L1', 'What is 4.7 × 100?', R('4.7') * 100, strat='Spot the structure', h='× 100 moves the digits two places left.\n4.7 × 100 = 470.')
Q('L1', f'What is 56 ÷ {G(1000)}?', R(56, 1000), strat='Spot the structure', h=f'÷ {G(1000)} moves the digits three places right.\n56 ÷ {G(1000)} = 0.056.')
Q('L1', 'What is 0.83 × 10?', R('0.83') * 10, strat='Spot the structure', h='× 10 moves the digits one place left.\n0.83 × 10 = 8.3.')
Q('L1', 'What is 395 ÷ 100?', R(395, 100), strat='Spot the structure', h='÷ 100 moves the digits two places right.\n395 ÷ 100 = 3.95.')
Q('L1', f'What is {G(1536)} ÷ 12?', R(1536, 12), strat='Simplify before calculating', h=f'Halve both: 768 ÷ 6.\n768 ÷ 6 = 128.')
Q('L1', f'What is {G(2405)} × 13?', 2405 * 13, strat='Spot the structure', h=f'{G(2405)} × 10 = {G(24050)}.\n{G(2405)} × 3 = {G(7215)}.\n{G(24050)} + {G(7215)} = {G(31265)}.')
Q('L1', f'What is 7.2 × {G(1000)}?', R('7.2') * 1000, strat='Spot the structure', h=f'× {G(1000)} moves the digits three places left.\n7.2 × {G(1000)} = {G(7200)}.')
Q('L1', 'What is 6.4 ÷ 10?', R('6.4') / 10, strat='Spot the structure', h='÷ 10 moves the digits one place right.\n6.4 ÷ 10 = 0.64.')
Q('L2', f'What is {G(1344)} ÷ 24?', R(1344, 24), strat='Simplify before calculating', h=f'Halve both: 672 ÷ 12.\nHalve again: 336 ÷ 6.\n336 ÷ 6 = 56.')
Q('L2', 'A box holds 36 pens. How many pens are in 125 boxes?', 36 * 125, strat='Simplify before calculating', noun=('pen', 'pens'),
  h=f'36 × 125 = 9 × 4 × 125 = 9 × 500.\n9 × 500 = {G(4500)}.')
Q('L2', f'What is {G(2856)} ÷ 14?', R(2856, 14), strat='Simplify before calculating', h=f'Halve both: {G(1428)} ÷ 7.\n{G(1428)} ÷ 7 = 204.')
Q('L2', f'A pile of {G(1000)} sheets of paper is 85 mm thick. How thick is one sheet, in millimetres?', R(85, 1000), kind='meas', u='mm', strat='Spot the structure',
  h=f'Divide by {G(1000)}: the digits move three places right.\n85 ÷ {G(1000)} = 0.085.\nSo one sheet is 0.085 mm thick.')
Q('L2', 'One ticket costs $18.50. How much do 100 tickets cost?', R('18.50') * 100, kind='money', strat='Spot the structure', h=f'× 100 moves the digits two places left.\n$18.50 × 100 = {M(1850)}.')
Q('L2', f'{G(1250)} g of flour is shared equally into 25 bags. How many grams are in each bag?', R(1250, 25), kind='meas', u='g', strat='Simplify before calculating',
  h=f'Double both: {G(1250)} ÷ 25 = {G(2500)} ÷ 50.\nDouble again: {G(5000)} ÷ 100 = 50.\nSo each bag has 50 g.')
Q('L2', 'A rope 3.6 m long is cut into 10 equal pieces. How long is each piece, in metres?', R('3.6') / 10, kind='meas', u='m', strat='Spot the structure',
  h='3.6 ÷ 10 moves the digits one place right.\n3.6 ÷ 10 = 0.36.\nSo each piece is 0.36 m.')
Q('L2', 'What is 48 × 25? Use 25 = 100 ÷ 4.', 48 * 25, strat='Simplify before calculating', h=f'48 × 25 = 48 × 100 ÷ 4.\n48 ÷ 4 = 12, and 12 × 100 = {G(1200)}.')
bx, per, cls = 42, 72, 28
MC(f'A school buys {bx} boxes of {per} markers. It shares them equally among {cls} classes. How many markers does each class get?', R(bx * per, cls),
   [(R(bx * per, cls), None), (R(bx * per, cls // 2), 'shared among 14 classes'), (per * R(4, 3), 'simplified 42/28 as 4/3'),
    (R(bx * per, cls * 2), 'shared among 56 classes'), (per, 'forgot the number of boxes')],
   f'Simplify first: {bx}/{cls} = 3/2.\n{per} × 3 ÷ 2 = 216 ÷ 2 = {R(bx * per, cls)}.\nCheck: {G(bx * per)} ÷ {cls} = {R(bx * per, cls)}', 'Simplify before calculating')
v0 = R('3.6') * 100 / 1000
MC(f'What is 3.6 × 100 ÷ {G(1000)}?', v0,
   [(v0, None), (R('3.6'), 'thought × 100 and ÷ 1 000 cancel'.replace('1 000', G(1000))), (R('3.6') * 100 / 10, 'divided by 10, not 1 000'.replace('1 000', G(1000))),
    (R('3.6') * 100, 'forgot to divide'), (R('3.6') / 100, 'divided by 10 000 instead'.replace('10 000', G(10000)))],
   f'3.6 × 100 = 360.\n360 ÷ {G(1000)} = {G(v0)}', 'Spot the structure')
hat, cash = 14, 1000
MC(f'Hats cost $14 each. A school has {M(cash)} to spend. It buys as many hats as it can. How many dollars are left over?', cash % hat,
   [(cash % hat, None), (hat * (cash // hat), 'gave the dollars spent'), (cash // hat, 'gave the number of hats'), (cash // hat + 1, 'rounded the number of hats up'),
    (cash - hat * 70, 'stopped at 70 hats')],
   f'Halve both: {G(cash)} ÷ 14 → {cash // 2} ÷ 7 = {cash // 2 // 7} remainder {cash // 2 % 7}, so {cash // hat} hats.\nHalving changes the remainder, so find it from the original numbers.\n14 × {cash // hat} = {hat * (cash // hat)}, and {G(cash)} − {hat * (cash // hat)} = {cash % hat}.\nSo ${cash % hat} is left over', 'Think about the remainder')
dv = R(4368, 28)
MC(f'What is {G(4368)} ÷ 28? Simplify first.', dv,
   [(dv, None), (R(4368, 14), 'divided by 14, not 28'), (R(4368, 56), 'halved 28 but doubled it back too far'), (R(4368 // 4, 1), 'stopped at 1 092 ÷ 7'.replace('1 092', G(1092))),
    (R(4368, 8), 'divided by 8, not 28')],
   f'Halve both: {G(2184)} ÷ 14.\nHalve again: {G(1092)} ÷ 7.\n{G(1092)} ÷ 7 = {dv}', 'Simplify before calculating')
MC(f'0.45 × {G(1000)} = 4.5 × ☐. What number goes in the box?', R('0.45') * 1000 / R('4.5'),
   [(R('0.45') * 1000 / R('4.5'), None), (R(10), 'moved the digits one place too few'), (R(1000), 'copied the 1 000'.replace('1 000', G(1000))),
    (R(10000), 'moved the digits one place too many'), (R(1, 10), 'turned it round')],
   f'0.45 × {G(1000)} = 450.\n4.5 × 100 = 450.\nSo the box is 100', 'Spot the structure')
bt, crate, days = 2450, 24, 4
MC(f'A factory makes {G(bt)} bottles a day. They are packed 24 to a crate. How many full crates are packed in {days} days?', bt * days // crate,
   [(bt * days // crate, None), (bt * days // crate + 1, 'rounded up, but the last crate is not full'), (bt // crate, 'worked out one day only'),
    (bt * days, 'gave the number of bottles'), (bt * days % crate, 'gave the remainder')],
   f'{G(bt)} × 4 = {G(bt * days)} bottles.\nHalve both twice: {G(bt * days)} ÷ 24 → {G(bt * days // 4)} ÷ 6 = {bt * days // 4 // 6} remainder {bt * days // 4 % 6}.\nHalving changes the remainder, so find it from the original numbers.\n24 × {bt * days // crate} = {G(crate * (bt * days // crate))}, so {bt * days % crate} bottles are left over.\nOnly full crates count: {bt * days // crate}', 'Think about the remainder')

# ============================================================================ Unit 9 Number sentences; order of operations (Year 6)
unit(9)
card('🧮', 'Order of operations', 'Brackets first, then × and ÷, then + and −.',
     'Work inside brackets first. Then do × and ÷ from left to right. Then do + and − from left to right.',
     f'8 + 6 × 3 − 4\n= 8 + 18 − 4\n= {8 + 6 * 3 - 4}',
     'working from left to right and doing 8 + 6 first: 14 × 3 − 4 = 38. Multiply before you add.')
card('🔲', 'Finding the unknown', 'Undo the operation to find the number in the box.',
     'Use the inverse operation: undo + with −, undo × with ÷. For two steps, undo the last step first.',
     f'4 × ☐ + 7 = 39\n4 × ☐ = 39 − 7 = 32\n☐ = 32 ÷ 4 = {(39 - 7) // 4}',
     'dividing first: 39 ÷ 4 is not a whole number. Undo the + 7 before the × 4.')
card('🎯', 'Guess and check', 'Try a number, check it, then adjust.',
     'Make a sensible guess, work out the result, and see if it is too big or too small. Change the guess and try again.',
     f'Two whole numbers add to 15 and multiply to 56.\nTry 6 and 9: 6 × 9 = 54, too small.\nTry 7 and 8: 7 × 8 = {7 * 8}. ✓',
     'stopping at a guess that is close. The check must give exactly the numbers in the question.')
Q('L1', 'What is 6 + 4 × 5?', 6 + 4 * 5, strat='Work step by step', h=f'Multiply first: 4 × 5 = 20.\n6 + 20 = {6 + 4 * 5}.')
Q('L1', 'What is (6 + 4) × 5?', (6 + 4) * 5, strat='Work step by step', h=f'Brackets first: 6 + 4 = 10.\n10 × 5 = {(6 + 4) * 5}.')
Q('L1', 'What is 30 − 15 ÷ 3?', 30 - 15 // 3, strat='Work step by step', h=f'Divide first: 15 ÷ 3 = 5.\n30 − 5 = {30 - 15 // 3}.')
Q('L1', 'What is 18 ÷ 3 × 2?', 18 // 3 * 2, strat='Work step by step', h=f'× and ÷ go from left to right.\n18 ÷ 3 = 6, then 6 × 2 = {18 // 3 * 2}.')
Q('L1', 'What number goes in the box? ☐ + 27 = 63', 63 - 27, strat='Working backwards', h=f'Undo + 27 with − 27.\n63 − 27 = {63 - 27}.')
Q('L1', 'What number goes in the box? 8 × ☐ = 104', 104 // 8, strat='Working backwards', h=f'Undo × 8 with ÷ 8.\n104 ÷ 8 = {104 // 8}.')
Q('L1', 'What is 50 − 6 × 7 + 3?', 50 - 6 * 7 + 3, strat='Work step by step', h=f'Multiply first: 6 × 7 = 42.\nThen left to right: 50 − 42 = 8, and 8 + 3 = {50 - 6 * 7 + 3}.')
Q('L1', 'What is 7 × (12 − 4)?', 7 * (12 - 4), strat='Work step by step', h=f'Brackets first: 12 − 4 = 8.\n7 × 8 = {7 * (12 - 4)}.')
Q('L2', 'What is 4 × 9 − 24 ÷ 6?', 4 * 9 - 24 // 6, strat='Work step by step', h=f'4 × 9 = 36 and 24 ÷ 6 = 4.\n36 − 4 = {4 * 9 - 24 // 6}.')
Q('L2', 'What is (45 − 9) ÷ (2 + 4)?', (45 - 9) // (2 + 4), strat='Work step by step', h=f'Both brackets first: 45 − 9 = 36 and 2 + 4 = 6.\n36 ÷ 6 = {(45 - 9) // (2 + 4)}.')
Q('L2', 'What number goes in the box? ☐ ÷ 6 = 14 + 3', 6 * (14 + 3), strat='Balance reasoning', h=f'The right side is 14 + 3 = 17.\nUndo ÷ 6 with × 6: 17 × 6 = {6 * (14 + 3)}.')
Q('L2', 'What number goes in the box? 5 × ☐ − 8 = 52', (52 + 8) // 5, strat='Working backwards', h=f'Undo − 8: 52 + 8 = 60.\nUndo × 5: 60 ÷ 5 = {(52 + 8) // 5}.')
Q('L2', 'Ravi buys 3 packs of 6 pens and gives away 7 pens. How many pens does he have left?', 3 * 6 - 7, strat='Write an equation', noun=('pen', 'pens'),
  h=f'Number sentence: 3 × 6 − 7.\n3 × 6 = 18, and 18 − 7 = {3 * 6 - 7}.')
Q('L2', 'What is 100 − (8 + 7) × 4?', 100 - (8 + 7) * 4, strat='Work step by step', h=f'Brackets: 8 + 7 = 15.\nMultiply: 15 × 4 = 60.\n100 − 60 = {100 - (8 + 7) * 4}.')
Q('L2', 'The same whole number goes in all three boxes: ☐ × ☐ + ☐ = 30. What is the number?', 5, strat='Guess and check',
  h='Try 4: 4 × 4 + 4 = 20, too small.\nTry 5: 5 × 5 + 5 = 30. ✓\nSo the number is 5.')
assert 5 * 5 + 5 == 30 and all(k * k + k != 30 for k in range(1, 30) if k != 5)
Q('L2', 'What is 72 ÷ (3 × 4) + 9?', 72 // (3 * 4) + 9, strat='Work step by step', h=f'Brackets: 3 × 4 = 12.\n72 ÷ 12 = 6, and 6 + 9 = {72 // (3 * 4) + 9}.')
oo = 48 // (6 - 2) * 3 + 1
MC('What is 48 ÷ (6 − 2) × 3 + 1?', oo,
   [(oo, None), (48 // (4 * 3) + 1, 'multiplied 4 × 3 before dividing (÷ and × go left to right)'), (48 // 6 - 2 * 3 + 1, 'ignored the brackets'),
    (oo - 1, 'forgot to add 1'), (48 // (6 - 2) * (3 + 1), 'added 3 + 1 before multiplying')],
   f'Brackets: 6 − 2 = 4.\nLeft to right: 48 ÷ 4 = 12, then 12 × 3 = 36.\n36 + 1 = {oo}', 'Work step by step')
br = lambda s_: eval(s_.replace('×', '*').replace('−', '-'))
assert br('(3 + 5) × 4 − 2') == 30
MC('Where do the brackets go so that 3 + 5 × 4 − 2 = 30?', 'right',
   [('(3 + 5) × 4 − 2', 'right', None), ('3 + 5 × (4 − 2)', 'w1', f'this gives {br("3 + 5 × (4 − 2)")}'), ('(3 + 5 × 4) − 2', 'w2', f'this gives {br("(3 + 5 × 4) − 2")}, the same as with no brackets'),
    ('(3 + 5) × (4 − 2)', 'w3', f'this gives {br("(3 + 5) × (4 − 2)")}'), ('3 + (5 × 4 − 2)', 'w4', f'this gives {br("3 + (5 × 4 − 2)")}')],
   f'Try each one.\n(3 + 5) × 4 − 2 = 8 × 4 − 2 = 32 − 2 = 30', 'Guess and check')
mn = (35 + 9) // 4
MC('Mia thinks of a number. She multiplies it by 4, then subtracts 9, and gets 35. What is her number?', mn,
   [(mn, None), (35 + 9, 'undid the − 9 but forgot to divide by 4'), (R(35 - 9, 4), 'subtracted 9 instead of adding it back'),
    (35 * 4 + 9, 'did the steps forwards instead of undoing them'), (35 - 9, 'subtracted 9 again and stopped')],
   f'Undo the steps in reverse order.\nUndo − 9: 35 + 9 = 44.\nUndo × 4: 44 ÷ 4 = {mn}', 'Working backwards')
assert mn * 4 - 9 == 35
gs = [(a_, 23 - a_) for a_ in range(1, 23) if a_ * (23 - a_) == 132 and a_ <= 23 - a_]
assert gs == [(11, 12)]
MC('Two whole numbers add to 23 and multiply to 132. What is the larger number?', 12,
   [(12, None), (11, 'gave the smaller number'), (23, 'gave the sum'), (132, 'gave the product'), (13, 'stopped at 13 and 10, whose product 130 is close but not 132')],
   'Try pairs that add to 23.\n13 × 10 = 130, close.\n12 × 11 = 132. ✓\nThe larger number is 12', 'Guess and check')
tri = (26 - 2) // 3; sq_ = tri + 2
assert 3 * tri + 2 == 26
MC('Each shape stands for a number. ▲ + ▲ + ■ = 26 and ■ = ▲ + 2. What number is ■?', sq_,
   [(sq_, None), (tri, 'found ▲, not ■'), (13, 'halved 26 without using ■ = ▲ + 2'), (24, 'took away the 2 but did not share'), (6, 'shared 24 among 4 shapes instead of 3')],
   f'Swap ■ for ▲ + 2: ▲ + ▲ + ▲ + 2 = 26.\nSo 3 lots of ▲ make 24, and ▲ = 8.\n■ = 8 + 2 = {sq_}', 'Write an equation')
MC('Which of these is equal to 6 × 15?', 'right',
   [('6 × 10 + 6 × 5', 'right', None), ('6 × 10 + 5', 'w1', 'multiplied only the 10 by 6 (65)'), ('6 + 10 × 5', 'w2', 'this is 6 + 50 = 56'),
    ('6 × 10 × 5', 'w3', 'multiplied by 10 and by 5 (300)'), ('6 × 10 + 15', 'w4', 'added 15 instead of 6 × 5 (75)')],
   'Split 15 into 10 + 5.\n6 × 15 = 6 × 10 + 6 × 5 = 60 + 30 = 90', 'Spot the structure')

# ============================================================================ Unit 10 Comparing; same-denominator addition (Year 5)
unit(10)
card('⚖️', 'Comparing fractions', 'Same denominator: compare the numerators. Same numerator: the smaller denominator wins.',
     'With the same denominator the parts are the same size, so more parts is more. With the same numerator, fewer equal parts means bigger parts.',
     '3/7 < 5/7 (same sevenths, 3 parts < 5 parts)\n2/5 > 2/9 (fifths are bigger than ninths)',
     'thinking 1/9 is bigger than 1/5 because 9 is bigger than 5. More parts make each part smaller.')
card('🎯', 'Benchmark fractions', 'Compare with 0, 1/2 and 1.',
     'A fraction is more than one half when its numerator is more than half its denominator. Close to 1 means the numerator is close to the denominator.',
     '4/9: half of 9 is 4.5, and 4 < 4.5, so 4/9 < 1/2.\n7/8 is 1/8 away from 1.',
     'saying 4/9 is more than a half because 4 is close to 5. Compare the numerator with half the denominator.')
card('➕', 'Adding with the same denominator', 'Add or subtract the numerators; keep the denominator.',
     'The denominator names the size of the parts. Adding sevenths gives sevenths.',
     f'2/7 + 3/7 = 5/7\n8/9 − 3/9 = 5/9',
     'adding the denominators too: 2/7 + 3/7 = 5/14 is wrong. The parts are still sevenths.')
card('🍕', 'More than one whole', 'A fraction bigger than 1 can be written as a mixed number.',
     'When the numerator is bigger than the denominator, take out the wholes.',
     f'4/9 + 7/9 = 11/9\n11/9 = 9/9 + 2/9 = 1 2/9',
     'leaving 11/9 as 1 1/9. Take out one whole (9/9) and keep what is left: 2/9.')
Q('L1', 'Which is larger, 3/8 or 5/8?', R(5, 8), kind='frac', strat='Spot the structure', h='Both are eighths.\n5 parts is more than 3 parts.\nSo 5/8 is larger.')
Q('L1', 'Which is smaller, 1/5 or 1/3?', R(1, 5), kind='frac', strat='Draw a diagram', h='Fifths are smaller than thirds: the whole is cut into more parts.\nSo 1/5 is smaller.')
Q('L1', 'What is 2/7 + 3/7?', R(2, 7) + R(3, 7), kind='frac', strat='Spot the structure', h='Same denominator: add the numerators.\n2 + 3 = 5, so 5/7.')
Q('L1', 'What is 7/9 − 2/9?', R(7, 9) - R(2, 9), kind='frac', strat='Spot the structure', h='Same denominator: subtract the numerators.\n7 − 2 = 5, so 5/9.')
Q('L1', 'What is 3/10 + 4/10?', R(3, 10) + R(4, 10), kind='frac', strat='Spot the structure', h='Add the numerators: 3 + 4 = 7.\nSo 7/10.')
Q('L1', 'How many fifths make one whole?', 5, strat='Spot the structure', noun=('fifth', 'fifths'), h='One whole cut into fifths has 5 parts.\nSo 5 fifths make one whole.')
Q('L1', 'Is 4/9 more or less than one half?', 'less', kind='word', accept=['less than one half', 'less than a half', 'less than half'], wrong=['more', 'more than one half'],
  strat='Benchmark fractions', h='Half of 9 is 4.5.\n4 is less than 4.5.\nSo 4/9 is less than one half.')
Q('L1', 'What fraction of the bar is shaded?', R(3, 8), kind='frac', strat='Draw a diagram', fig=FR('bar', 8, 3),
  h='The bar has 8 equal parts.\n3 of them are shaded.\nSo 3/8 is shaded.')
Q('L2', 'Which is the largest: 3/4, 3/8 or 3/5?', R(3, 4), kind='frac', strat='Spot the structure',
  h='All have 3 parts.\nQuarters are the biggest parts of the three.\nSo 3/4 is the largest.')
Q('L2', 'What is 4/9 + 7/9? Write it as a mixed number.', R(11, 9), kind='mixed', strat='Spot the structure',
  h='4/9 + 7/9 = 11/9.\n9/9 make 1 whole, with 2/9 left.\nSo 1 2/9.')
Q('L2', 'Lena ate 2/8 of a pizza and Kai ate 3/8 of it. What fraction of the pizza is left?', 1 - R(2, 8) - R(3, 8), kind='frac', strat='Bar model',
  h='They ate 2/8 + 3/8 = 5/8.\nThe whole pizza is 8/8.\n8/8 − 5/8 = 3/8.')
Q('L2', 'What is 1 − 3/10?', 1 - R(3, 10), kind='frac', strat='Use the complement', h='1 whole = 10/10.\n10/10 − 3/10 = 7/10.')
Q('L2', 'What is 5/6 + 4/6 − 2/6? Write it as a mixed number.', R(7, 6), kind='mixed', strat='Work step by step',
  h='Numerators: 5 + 4 − 2 = 7.\nSo 7/6.\n6/6 make 1 whole, with 1/6 left: 1 1/6.')
Q('L2', 'Which fraction is exactly halfway between 2/9 and 6/9?', R(4, 9), kind='frac', strat='Number line',
  h='The numerators go from 2 to 6.\nHalfway between 2 and 6 is 4.\nSo 4/9.')
Q('L2', 'How many quarters are in 3 wholes?', 12, strat='Spot the structure', noun=('quarter', 'quarters'), h='Each whole has 4 quarters.\n3 × 4 = 12 quarters.')
Q('L2', 'Which is closer to one half: 5/9 or 4/7?', R(5, 9), kind='frac', strat='Benchmark fractions',
  h='5/9 is 1/18 more than 1/2 (10/18 − 9/18).\n4/7 is 1/14 more than 1/2 (8/14 − 7/14).\n1/18 is smaller than 1/14, so 5/9 is closer.')
assert abs(R(5, 9) - R(1, 2)) < abs(R(4, 7) - R(1, 2))
lg = [R(5, 6), R(7, 9), R(3, 4), R(4, 5), R(2, 3)]
assert max(lg) == R(5, 6)
MC('Which fraction is the largest?', R(5, 6),
   [(R(5, 6), None), (R(7, 9), 'chose the largest denominator'), (R(3, 4), 'missed that 3/4 is 1/4 from 1, further than 5/6 is'),
    (R(4, 5), 'missed that 1/6 is less than 1/5, so 5/6 is closer to 1'), (R(2, 3), 'chose the smallest numbers')],
   'Each fraction is one part away from 1, except 7/9 (two ninths away).\n5/6 is 1/6 from 1; 4/5 is 1/5 from 1; 3/4 is 1/4 from 1; 2/3 is 1/3 from 1.\n1/6 is the smallest gap, so 5/6 is the largest', 'Benchmark fractions', fmt='frac')
assert R(3, 10) + R(4, 10) + R(5, 10) == R(6, 5)
MC('Kofi walked 3/10 km on Monday, 4/10 km on Tuesday and 5/10 km on Wednesday. How far did he walk altogether?', 'right',
   [('1 2/10 km', 'right', None), ('12/30 km', 'w1', 'added the denominators too'), ('1 km', 'w2', 'left out the last 2 tenths'),
    ('2/10 km', 'w3', 'wrote 12 tenths as 2 tenths and lost the whole'), ('12 km', 'w4', 'forgot that the parts are tenths')],
   '3/10 + 4/10 + 5/10 = 12/10.\n10/10 is 1 whole, with 2/10 left.\nSo 1 2/10 km', 'Bar model')
bt_ = [R(5, 8), R(3, 8), R(7, 8), R(2, 5), R(4, 5)]
assert [z for z in bt_ if R(1, 2) < z < R(3, 4)] == [R(5, 8)]
MC('Which fraction is between 1/2 and 3/4?', R(5, 8),
   [(R(5, 8), None), (R(3, 8), 'thought eighths are bigger than halves'), (R(7, 8), 'chose a fraction above 3/4'),
    (R(2, 5), 'missed that 2/5 is less than 1/2'), (R(4, 5), 'missed that 4/5 is more than 3/4')],
   '1/2 = 4/8 and 3/4 = 6/8.\n5/8 is between 4/8 and 6/8.\nSo 5/8', 'Benchmark fractions', fmt='frac')
assert R(7, 8) - R(2, 8) - R(3, 8) == R(2, 8)
MC('A jug is 7/8 full. Ana pours out 2/8 of the jug, then 3/8 of the jug. What fraction of the jug is full now?', 'right',
   [('2/8', 'right', None), ('5/8', 'w1', 'gave the amount poured out'), ('4/8', 'w2', 'took away only the 3/8'),
    ('12/8', 'w3', 'added instead of taking away'), ('2/16', 'w4', 'added the denominators: 8 + 8 = 16')],
   'Poured out: 2/8 + 3/8 = 5/8.\n7/8 − 5/8 = 2/8', 'Work step by step')
ne = 16 - 5
MC('How many eighths must be added to 5/8 to make 2 wholes?', ne,
   [(ne, None), (3, 'made 1 whole, not 2'), (13, 'added 5 + 8'), (21, 'added 16 + 5'), (16, 'gave the eighths in 2 wholes')],
   f'2 wholes = 16/8.\n16/8 − 5/8 = 11/8.\nSo {ne} eighths', 'Use the complement')
ol = [R(1, 10), R(2, 5), R(1, 2), R(5, 8)]
assert ol == sorted(ol)
MC('Which list of fractions is in order from smallest to largest?', 'right',
   [('1/10, 2/5, 1/2, 5/8', 'right', None), ('1/2, 2/5, 5/8, 1/10', 'w1', 'ordered by the denominators'),
    ('1/10, 1/2, 2/5, 5/8', 'w2', 'ordered by the numerators'), ('5/8, 1/2, 2/5, 1/10', 'w3', 'ordered from largest to smallest'),
    ('1/10, 2/5, 5/8, 1/2', 'w4', 'thought 5/8 is less than 1/2')],
   'Use benchmarks: 1/10 is near 0; 2/5 is just under 1/2; 5/8 is just over 1/2.\nSo 1/10, 2/5, 1/2, 5/8', 'Benchmark fractions')

# ============================================================================ Unit 11 Related denominators; fraction of a quantity (Year 6)
unit(11)
card('🔗', 'Related denominators', 'Change one fraction so both have the same denominator.',
     'When one denominator is a multiple of the other, rename the fraction with the smaller denominator. Then add or subtract the numerators.',
     f'1/2 + 1/4 = 2/4 + 1/4 = 3/4\n2/3 − 1/6 = 4/6 − 1/6 = 3/6 = 1/2',
     'adding numerators and denominators: 1/2 + 1/4 = 2/6 is wrong. Make the denominators the same first.')
card('🍰', 'Fraction of an amount', 'Divide by the denominator, multiply by the numerator.',
     'To find 3/4 of a number, find 1/4 of it (divide by 4), then take 3 of those.',
     f'3/4 of 20\n1/4 of 20 = 20 ÷ 4 = 5\n3/4 of 20 = 3 × 5 = {R(3, 4) * 20}',
     'multiplying by the denominator: 20 × 4 = 80. Divide by the bottom number, multiply by the top.')
card('⏪', 'Working backwards from a fraction', 'If you know a part, find one share, then the whole.',
     'If 2/3 of a number is 24, then 1/3 is 24 ÷ 2 = 12, and the whole is 3 × 12.',
     f'2/3 of a number is 24.\n1/3 is 12.\nThe number is 3 × 12 = {3 * 12}.',
     'finding 2/3 of 24 instead (16). The 24 is the part, not the whole.')
Q('L1', 'What is 1/2 + 1/4?', R(1, 2) + R(1, 4), kind='frac', strat='Use the same-size whole', h='1/2 = 2/4.\n2/4 + 1/4 = 3/4.')
Q('L1', 'What is 2/3 − 1/6?', R(2, 3) - R(1, 6), kind='frac', strat='Use the same-size whole', h='2/3 = 4/6.\n4/6 − 1/6 = 3/6.\n3/6 = 1/2.')
Q('L1', 'What is 3/5 + 1/10?', R(3, 5) + R(1, 10), kind='frac', strat='Use the same-size whole', h='3/5 = 6/10.\n6/10 + 1/10 = 7/10.')
Q('L1', 'What is 1/4 of 36?', R(1, 4) * 36, strat='Use the fraction', h='Divide by 4: 36 ÷ 4 = 9.')
Q('L1', 'What is 3/4 of 20?', R(3, 4) * 20, strat='Use the fraction', h='1/4 of 20 = 5.\n3/4 of 20 = 3 × 5 = 15.')
Q('L1', 'What is 2/5 of 45?', R(2, 5) * 45, strat='Use the fraction', h='1/5 of 45 = 9.\n2/5 of 45 = 2 × 9 = 18.')
Q('L1', 'What is 5/8 − 1/4?', R(5, 8) - R(1, 4), kind='frac', strat='Use the same-size whole', h='1/4 = 2/8.\n5/8 − 2/8 = 3/8.')
Q('L1', 'What is 1/3 of $24?', R(1, 3) * 24, kind='money', strat='Use the fraction', h='Divide by 3: $24 ÷ 3 = $8.')
Q('L2', 'Sam has $40. He spends 3/8 of it. How much does he have left?', 40 - R(3, 8) * 40, kind='money', strat='Use the complement',
  h='1/8 of $40 = $5.\nHe spends 3 × $5 = $15.\n$40 − $15 = $25.')
Q('L2', 'What is 3/4 + 5/8? Write it as a mixed number.', R(3, 4) + R(5, 8), kind='mixed', strat='Use the same-size whole',
  h='3/4 = 6/8.\n6/8 + 5/8 = 11/8.\n11/8 = 1 3/8.')
Q('L2', 'What is 1 1/2 − 3/4?', R(3, 2) - R(3, 4), kind='frac', strat='Use the same-size whole', h='1 1/2 = 6/4.\n6/4 − 3/4 = 3/4.')
Q('L2', '2/3 of a number is 24. What is the number?', 24 / R(2, 3), strat='Working backwards', h='2/3 is 24, so 1/3 is 24 ÷ 2 = 12.\nThe whole is 3 × 12 = 36.')
Q('L2', 'A class has 28 students. 3/7 of them walk to school. How many students do not walk?', 28 - R(3, 7) * 28, strat='Use the complement', noun=('student', 'students'),
  h='1/7 of 28 = 4.\n3/7 of 28 = 12 walk.\n28 − 12 = 16 do not walk.')
Q('L2', 'What is 5/6 + 1/3 − 1/2?', R(5, 6) + R(1, 3) - R(1, 2), kind='frac', strat='Use the same-size whole',
  h='Use sixths: 5/6 + 2/6 − 3/6.\n5 + 2 − 3 = 4, so 4/6.\n4/6 = 2/3.')
Q('L2', 'Ruby uses 3/10 of a bag of rice on Monday and 2/5 of the bag on Tuesday. What fraction of the bag is left?', 1 - R(3, 10) - R(2, 5), kind='frac', strat='Use the complement',
  h='2/5 = 4/10.\nUsed: 3/10 + 4/10 = 7/10.\nLeft: 10/10 − 7/10 = 3/10.')
Q('L2', 'What is 7/10 of 250 m?', R(7, 10) * 250, kind='meas', u='m', strat='Use the fraction', h='1/10 of 250 m = 25 m.\n7/10 of 250 m = 7 × 25 = 175 m.')
pm_ = R(15) / (R(3, 4) * R(1, 2))
assert pm_ == 40
MC('Priya spent 1/4 of her money on a book, then 1/2 of what was left on lunch. She had $15 left. How much did she start with?', pm_,
   [(pm_, None), (60, 'took 1/4 + 1/2 = 3/4 as spent, so $15 as 1/4 of the money'), (30, 'undid only the lunch'),
    (120, 'multiplied $15 by 8 instead of 8/3'), (20, 'took $15 as 3/4 of the money')],
   'Before lunch she had 2 × $15 = $30.\n$30 is 3/4 of her money, so 1/4 is $10.\nShe started with 4 × $10 = $40', 'Working backwards', fmt='money')
assert R(1, 2) + R(1, 3) + R(1, 6) == 1
MC('What is 1/2 + 1/3 + 1/6?', 'right',
   [('1', 'right', None), ('3/11', 'w1', 'added the numerators and the denominators'), ('5/6', 'w2', 'left out the 1/6'),
    ('3/6', 'w3', 'added the numerators and kept the last denominator'), ('1/36', 'w4', 'multiplied instead of adding')],
   'Use sixths: 3/6 + 2/6 + 1/6 = 6/6.\n6/6 = 1', 'Use the same-size whole')
c1 = R(3, 8) * 24; left1 = 24 - c1; c2 = left1 / 3; left2 = left1 - c2
assert (c1, left1, c2, left2) == (9, 15, 5, 10)
MC('A rope is 24 m long. Yusuf cuts off 3/8 of it, then 1/3 of what is left. How long is the rope that is left now?', left2,
   [(left2, None), (24 - c1 - 8, 'took 1/3 of 24 m, not of what was left'), (left1, 'stopped after the first cut'),
    (c2, 'gave the second piece cut off'), (c1, 'gave the first piece cut off')],
   f'First cut: 3/8 of 24 = 9 m, leaving 15 m.\nSecond cut: 1/3 of 15 = 5 m.\n15 − 5 = {left2} m', 'Work step by step', fmt='m')
cl = 12 / R(2, 5)
assert cl == 30
MC('3/5 of the students in a club are girls. There are 12 boys. How many students are in the club?', cl,
   [(cl, None), (20, 'took the 12 boys as 3/5 of the club'), (18, 'found 3/2 of 12'), (60, 'multiplied 12 by 5'), (36, 'multiplied 12 by 3')],
   'The boys are 1 − 3/5 = 2/5 of the club.\n2/5 is 12, so 1/5 is 6.\nThe club has 5 × 6 = 30 students', 'Working backwards')
mx_ = R(9, 4) - R(5, 8)
assert mx_ == R(13, 8)
MC('What is 2 1/4 − 5/8?', mx_,
   [(mx_, None), (2 + R(5, 8) - R(2, 8), 'took 1/4 away from 5/8 instead'), (1 + R(8, 8) - R(5, 8), 'renamed 2 1/4 as 1 8/8 and lost the 1/4'),
    (R(3, 8), 'left out the whole number'), (R(9, 4) + R(5, 8), 'added instead of taking away')],
   '2 1/4 = 2 2/8 = 1 10/8.\n1 10/8 − 5/8 = 1 5/8', 'Use the same-size whole', fmt='mixed')
tk = R(3, 4) * 600 - R(1, 5) * 600
assert tk == 330
MC('A tank holds 600 L when it is full. It is 3/4 full. Then 1/5 of a full tank is used. How many litres are in the tank now?', tk,
   [(tk, None), (R(3, 4) * 600 * R(4, 5), 'took 1/5 of the water in the tank, not of a full tank'), (R(3, 4) * 600, 'stopped after finding 3/4'),
    (R(1, 5) * 600, 'gave the water used'), (600 - R(1, 5) * 600, 'started from a full tank')],
   f'3/4 of 600 L = 450 L.\n1/5 of 600 L = 120 L.\n450 − 120 = {tk} L', 'Work step by step', fmt='L')

# ============================================================================ Unit 12 Coordinates (first quadrant) (Year 5)
unit(12)
P1 = [('A', 2, 5), ('B', 6, 3), ('C', 4, 1), ('D', 1, 2), ('E', 4, 4), ('F', 3, 6)]
P1F = GRID(P1, x=[0, 8], y=[0, 7])
card('📍', 'Reading coordinates', 'Across first, then up: (x, y).',
     'Start at the origin, O, where the axes meet. The first number says how far across (x). The second says how far up (y).',
     'A point 2 across and 5 up is at (2, 5).\nThe origin is (0, 0).',
     'reading up first and writing (5, 2) for 2 across and 5 up. Across comes first, like walking in before going upstairs.')
card('➡️', 'Moving a point', 'Right adds to x, left takes from x; up adds to y, down takes from y.',
     'A move along the grid changes one number at a time. The other number stays the same.',
     '(5, 2) moved 3 up\n= (5, 2 + 3)\n= (5, 5)',
     'changing the x-number for a move up. Up and down change only the second number.')
card('▭', 'Shapes on a grid', 'Corners of a rectangle line up in pairs.',
     'Two corners on the same horizontal side have the same y. Two on the same vertical side have the same x.',
     'Rectangle: A(1, 1), B(6, 1), C(6, 4).\nD has the x of A and the y of C: D(1, 4).',
     'mixing the numbers and writing D(4, 1). Check: D must line up with A and with C.')
Q('L1', 'Use the grid. What are the coordinates of point A?', (2, 5), kind='coord', strat='Draw a diagram', fig=P1F,
  h='A is 2 across from O and 5 up.\nAcross first, then up: (2, 5).')
Q('L1', 'Use the grid. Which point is at (6, 3)?', 'B', kind='word', accept=['point B', 'Point B'], wrong=['F', 'A', 'E', 'point C'], strat='Draw a diagram', fig=P1F,
  h='Go 6 across, then 3 up.\nThe point there is B.')
Q('L1', 'Use the grid. What is the x-coordinate of point C?', 4, strat='Draw a diagram', fig=P1F, h='The x-coordinate is how far across.\nC is 4 across.\nSo it is 4.')
Q('L1', 'Use the grid. What is the y-coordinate of point D?', 2, strat='Draw a diagram', fig=P1F, h='The y-coordinate is how far up.\nD is 2 up.\nSo it is 2.')
Q('L1', 'A point is 3 units to the right of the origin and 4 units up. What are its coordinates?', (3, 4), kind='coord', strat='Draw a diagram',
  h='Across 3, then up 4.\nSo (3, 4).')
Q('L1', 'Point P is at (5, 2). It moves 3 units up. What are its new coordinates?', (5, 5), kind='coord', strat='Draw a diagram',
  h='Up changes only y: 2 + 3 = 5.\nx stays 5.\nSo (5, 5).')
Q('L1', 'Point Q is at (7, 4). It moves 2 units to the left. What are its new coordinates?', (5, 4), kind='coord', strat='Draw a diagram',
  h='Left changes only x: 7 − 2 = 5.\ny stays 4.\nSo (5, 4).')
Q('L1', 'A point is on the x-axis, 6 units from the origin. What are its coordinates?', (6, 0), kind='coord', strat='Draw a diagram',
  h='On the x-axis the point is not up at all, so y = 0.\nIt is 6 across.\nSo (6, 0).')
P2 = [('A', 1, 1), ('B', 6, 1), ('C', 6, 4)]
Q('L2', 'Use the grid. A, B and C are three corners of rectangle ABCD. What are the coordinates of D?', (1, 4), kind='coord', strat='Draw a diagram',
  fig=GRID(P2, x=[0, 7], y=[0, 6], segs=[['A', 'B'], ['B', 'C']]),
  h='D is above A, so it has the x of A: 1.\nD is level with C, so it has the y of C: 4.\nSo D is (1, 4).')
P2D = GRID(P2 + [('D', 1, 4)], x=[0, 7], y=[0, 6], segs=[['A', 'B'], ['B', 'C'], ['C', 'D'], ['D', 'A']])
Q('L2', 'Use the grid. How many units long is side AB of rectangle ABCD?', 6 - 1, strat='Draw a diagram', fig=P2D, noun=('unit', 'units'),
  h='A is at x = 1 and B is at x = 6.\n6 − 1 = 5.\nSo AB is 5 units.')
Q('L2', 'Use the grid. What is the perimeter of rectangle ABCD, in units?', 2 * (5 + 3), strat='Use a formula', fig=P2D, noun=('unit', 'units'),
  h='AB = 5 units and BC = 3 units.\nPerimeter = 2 × (5 + 3) = 16 units.')
Q('L2', 'Point M is halfway between (2, 3) and (8, 3). What are the coordinates of M?', (5, 3), kind='coord', strat='Draw a diagram',
  h='Both points have y = 3, so M does too.\nHalfway from 2 to 8 is 5.\nSo M is (5, 3).')
Q('L2', 'Kai starts at (1, 2). He moves 4 units right and then 3 units up. Where is he now?', (5, 5), kind='coord', strat='Work step by step',
  h='Right 4: x = 1 + 4 = 5.\nUp 3: y = 2 + 3 = 5.\nSo (5, 5).')
Q('L2', 'Use the grid. Which point is 3 units right of point D and 2 units up?', 'E', kind='word', accept=['point E', 'Point E'], wrong=['C', 'F', 'A'], strat='Draw a diagram', fig=P1F,
  h='D is at (1, 2).\n3 right and 2 up: (4, 4).\nThe point at (4, 4) is E.')
Q('L2', 'Square PQRS has corners P(2, 1), Q(5, 1) and R(5, 4). What are the coordinates of S?', (2, 4), kind='coord', strat='Draw a diagram',
  h='S is above P, so x = 2.\nS is level with R, so y = 4.\nSo S is (2, 4).')
Q('L2', 'The points (1, 1), (2, 3), (3, 5) and (4, 7) follow a pattern. What is the y-coordinate when x = 6?', 2 * 6 - 1, strat='Spot the structure',
  h='Each time x goes up 1, y goes up 2.\nx = 5 gives 9, and x = 6 gives 11.\nSo y = 11.')
MC('A rectangle has corners at (1, 2), (7, 2), (7, 6) and (1, 6). What is its area, in square units?', (7 - 1) * (6 - 2),
   [((7 - 1) * (6 - 2), None), (2 * (6 + 4), 'found the perimeter'), (6 + 4, 'added the two side lengths'),
    (7 * 6, 'multiplied the biggest numbers, 7 × 6'), (12, 'halved the area')],
   'Length: 7 − 1 = 6.\nWidth: 6 − 2 = 4.\nArea = 6 × 4 = 24 square units', 'Draw a diagram')
MC('Ella walks from (0, 0) to (5, 0), then to (5, 4), then to (2, 4). How many units does she walk?', 5 + 4 + 3,
   [(12, None), (9, 'left out the last part'), (11, 'took the last part as 2 units'), (14, 'took the last part as 5 units'), (13, 'took the last part as 4 units')],
   '(0, 0) to (5, 0): 5 units.\n(5, 0) to (5, 4): 4 units.\n(5, 4) to (2, 4): 3 units.\n5 + 4 + 3 = 12', 'Draw a diagram')
assert [(x_, 11 - x_) for x_ in range(12) if x_ - (11 - x_) == 3] == [(7, 4)]
MC('A point has an x-coordinate that is 3 more than its y-coordinate. The two coordinates add to 11. What are its coordinates?', 'right',
   [('(7, 4)', 'right', None), ('(4, 7)', 'w1', 'wrote up before across'), ('(8, 3)', 'w2', 'made the sum 11 but the difference 5'),
    ('(6, 5)', 'w3', 'made the sum 11 but the difference 1'), ('(7, 3)', 'w4', 'took 3 as the y-coordinate')],
   'Try pairs that add to 11: (6, 5) has a difference of 1; (7, 4) has a difference of 3. ✓\nSo (7, 4)', 'Guess and check')
MC('Use the grid. Point B moves 2 units left and 1 unit up. What are its new coordinates?', 'right',
   [('(4, 4)', 'right', None), ('(8, 4)', 'w1', 'moved right instead of left'), ('(4, 2)', 'w2', 'moved down instead of up'),
    ('(5, 5)', 'w3', 'moved 1 left and 2 up (mixed up the moves)'), ('(4, 3)', 'w4', 'moved left but not up')],
   'B is at (6, 3).\n2 left: x = 6 − 2 = 4.\n1 up: y = 3 + 1 = 4.\nSo (4, 4), where point E is', 'Draw a diagram', fig=P1F)
line_ = lambda x_, y_: R(y_) == R(x_, 2)
assert all(line_(*p_) for p_ in [(2, 1), (4, 2), (6, 3), (10, 5)]) and not any(line_(*p_) for p_ in [(5, 10), (8, 5), (9, 4), (8, 3)])
MC('The points (2, 1), (4, 2) and (6, 3) are on a straight line. Which of these points is also on the line?', 'right',
   [('(10, 5)', 'right', None), ('(5, 10)', 'w1', 'swapped across and up'), ('(8, 5)', 'w2', 'made y go up by 2 each time'),
    ('(9, 4)', 'w3', 'made x go up by 3 instead of 2'), ('(8, 3)', 'w4', 'kept y the same')],
   'Each step: x goes up 2 and y goes up 1, so y is half of x.\n(8, 4), then (10, 5).\nSo (10, 5)', 'Spot the structure')
nx = sum(1 for _, x_, y_ in P1 if x_ > y_)
assert nx == 2 and sum(1 for _, x_, y_ in P1 if y_ > x_) == 3
MC('Use the grid. How many of the points A to F have an x-coordinate bigger than their y-coordinate?', nx,
   [(nx, None), (3, 'counted the points whose y-coordinate is bigger'), (6, 'counted all six points'), (1, 'missed point C'), (5, 'counted every point but E')],
   'A(2, 5) no; B(6, 3) yes; C(4, 1) yes; D(1, 2) no; E(4, 4) no (equal); F(3, 6) no.\nThat is 2 points', 'List systematically', fig=P1F)

# ============================================================================ Unit 13 Coordinates (four quadrants) (Year 6)
unit(13)
P3 = [('A', -3, 2), ('B', 3, -2), ('C', -2, -3), ('D', 3, 2), ('E', 1, -2), ('F', -3, 1)]
P3F = GRID(P3, x=[-4, 4], y=[-4, 4])   # 8 units each way: 30 units a step, so the tick numbers keep clear of each other
card('➕', 'Four quadrants', 'The axes cut the grid into four quadrants.',
     'Left of the y-axis, x is negative. Below the x-axis, y is negative. The first quadrant (top right) is (+, +); going anticlockwise: second (−, +), third (−, −), fourth (+, −).',
     '(−3, 2): 3 left, 2 up, in the second quadrant.\n(4, −1): 4 right, 1 down, in the fourth quadrant.',
     'forgetting the minus sign for a point left of the y-axis. Left of O means a negative x.')
card('↕️', 'Moving across an axis', 'Count the steps: the numbers go through 0.',
     'Moving down 5 from y = 3 goes 3, 2, 1, 0, −1, −2. Adding moves right or up; taking away moves left or down.',
     '(2, 3) moved 5 down\ny = 3 − 5 = −2\nSo (2, −2)',
     'stopping at 0, or writing 2 instead of −2. Count past the axis.')
card('🪞', 'Reflecting in an axis', 'A reflection in an axis changes the sign of one coordinate.',
     'Reflect in the x-axis: y changes sign. Reflect in the y-axis: x changes sign.',
     '(5, −2) reflected in the x-axis is (5, 2).\n(−3, 2) reflected in the y-axis is (3, 2).',
     'changing both signs. That is a half turn about O, not a reflection.')
Q('L1', 'Use the grid. Write the coordinates of point A.', (-3, 2), kind='coord', strat='Draw a diagram', fig=P3F,
  h='A is 3 left of O and 2 up.\nLeft is negative: (−3, 2).')
Q('L1', 'Use the grid. Which point is at (3, −2)?', 'B', kind='word', accept=['point B', 'Point B'], wrong=['F', 'E', 'D', 'point C'], strat='Draw a diagram', fig=P3F,
  h='Go 3 right, then 2 down.\nThe point there is B.')
Q('L1', 'Use the grid. What is the y-coordinate of point C?', -3, strat='Draw a diagram', fig=P3F, h='C is 3 below the x-axis.\nBelow is negative.\nSo the y-coordinate is −3.')
Q('L1', 'In which quadrant is the point (−5, 7)?', 'second', kind='word', accept=['2nd', 'second quadrant', 'the second quadrant', '2nd quadrant',
          '2', 'quadrant 2', 'quadrant two', 'the 2nd quadrant'],   # PR #37 last alts
  wrong=['first', 'third', 'fourth', '3'], strat='Spot the structure', h='x is negative (left) and y is positive (up).\nTop left is the second quadrant.')
Q('L1', 'Point P is at (2, 3). It moves 5 units down. What are its new coordinates?', (2, -2), kind='coord', strat='Number line',
  h='Down changes only y: 3 − 5 = −2.\nSo (2, −2).')
Q('L1', 'Point Q is at (−1, 4). It moves 3 units to the right. What are its new coordinates?', (2, 4), kind='coord', strat='Number line',
  h='Right changes only x: −1 + 3 = 2.\nSo (2, 4).')
Q('L1', 'What is the x-coordinate of every point on the y-axis?', 0, strat='Spot the structure', h='The y-axis goes straight up through O.\nEvery point on it is 0 across.\nSo x = 0.')
Q('L1', 'Use the grid. What is the x-coordinate of point E?', 1, strat='Draw a diagram', fig=P3F, h='E is 1 to the right of the y-axis.\nSo its x-coordinate is 1.')
Q('L2', 'Use the grid. How many units is it from point A to point D?', 3 - (-3), strat='Number line', fig=P3F, noun=('unit', 'units'),
  h='A and D are both at y = 2.\nFrom x = −3 to x = 3 is 3 + 3 = 6.\nSo 6 units.')
Q('L2', 'A point is 3 units to the left of the y-axis and 5 units below the x-axis. What are its coordinates?', (-3, -5), kind='coord', strat='Draw a diagram',
  h='Left 3: x = −3.\nDown 5: y = −5.\nSo (−3, −5).')
Q('L2', 'Point R is at (−2, −3). It moves 6 units right and then 4 units up. Where is it now?', (4, 1), kind='coord', strat='Work step by step',
  h='Right 6: −2 + 6 = 4.\nUp 4: −3 + 4 = 1.\nSo (4, 1).')
Q('L2', 'The point (5, −2) is reflected in the x-axis. What are the coordinates of its image?', (5, 2), kind='coord', strat='Visualise',
  h='A reflection in the x-axis keeps x and changes the sign of y.\n−2 becomes 2.\nSo (5, 2).')
Q('L2', 'Use the grid. Which point is in the third quadrant?', 'C', kind='word', accept=['point C', 'Point C'], wrong=['A', 'E', 'F'], strat='Spot the structure', fig=P3F,
  h='The third quadrant is bottom left: x negative, y negative.\nOnly C(−2, −3) is there.')
Q('L2', 'A rectangle has corners at (−3, 1), (2, 1) and (2, −2). What are the coordinates of the fourth corner?', (-3, -2), kind='coord', strat='Draw a diagram',
  h='The fourth corner lines up with (−3, 1), so x = −3.\nIt lines up with (2, −2), so y = −2.\nSo (−3, −2).')
Q('L2', 'How many units is it from (−4, 0) to (3, 0)?', 3 - (-4), strat='Number line', noun=('unit', 'units'),
  h='From −4 to 0 is 4 units, and from 0 to 3 is 3 units.\n4 + 3 = 7 units.')
Q('L2', 'A rectangle has corners at (−2, 3), (4, 3), (4, −1) and (−2, −1). What is its perimeter, in units?', 2 * (6 + 4), strat='Use a formula', noun=('unit', 'units'),
  h='Length: from −2 to 4 is 6.\nWidth: from −1 to 3 is 4.\nPerimeter = 2 × (6 + 4) = 20 units.')
MC('Which point is in the fourth quadrant?', 'right',
   [('(3, −5)', 'right', None), ('(−3, 5)', 'w1', 'this is in the second quadrant (top left)'), ('(−3, −5)', 'w2', 'this is in the third quadrant (bottom left)'),
    ('(5, 3)', 'w3', 'this is in the first quadrant (top right)'), ('(0, −5)', 'w4', 'this is on the y-axis, not in a quadrant')],
   'The fourth quadrant is bottom right: x positive, y negative.\nSo (3, −5)', 'Spot the structure')
sp = (-4 + 6 - 3, -3 + 5)
assert sp == (-1, 2)
MC('A spider starts at (−4, −3). It moves 6 units right, then 5 units up, then 3 units left. Where is it now?', 'right',
   [('(−1, 2)', 'right', None), ('(2, −1)', 'w1', 'wrote up before across'), ('(5, 2)', 'w2', 'moved 3 right instead of left'),
    ('(−1, −8)', 'w3', 'moved down instead of up'), ('(1, 2)', 'w4', 'lost the minus sign')],
   'x: −4 + 6 − 3 = −1.\ny: −3 + 5 = 2.\nSo (−1, 2)', 'Work step by step')
assert [(a_[0], b_[0]) for a_ in P3 for b_ in P3 if a_[0] < b_[0] and a_[1] == -b_[1] and a_[2] == b_[2]] == [('A', 'D')]
MC('Use the grid. Which two points are reflections of each other in the y-axis?', 'right',
   [('A and D', 'right', None), ('B and F', 'w1', 'chose two points on opposite sides of the y-axis at different heights'), ('A and F', 'w2', 'chose two points on the left'),
    ('C and E', 'w3', 'chose two points below the x-axis'), ('B and E', 'w4', 'chose two points in the fourth quadrant')],
   'A reflection in the y-axis changes only the sign of x.\nA(−3, 2) and D(3, 2).\nSo A and D', 'Visualise', fig=P3F)
MC('The points (−3, −1), (−1, 0) and (1, 1) follow a pattern. What is the next point?', 'right',
   [('(3, 2)', 'right', None), ('(2, 3)', 'w1', 'wrote up before across'), ('(3, 3)', 'w2', 'added 2 to both numbers'),
    ('(2, 2)', 'w3', 'added 1 to both numbers'), ('(3, 1)', 'w4', 'kept y the same')],
   'Each step: x goes up 2 and y goes up 1.\n(1 + 2, 1 + 1) = (3, 2)', 'Spot the structure')
ty_ = -1 + (3 - (-2))
MC('A square has two corners at (−2, −1) and (3, −1). The square is above these corners. What is the y-coordinate of its top side?', ty_,
   [(ty_, None), (5, 'gave the side length'), (6, 'counted grid lines instead of gaps'), (-6, 'went down instead of up'), (3, 'used the x-coordinate 3')],
   'Side length: from −2 to 3 is 5.\nUp 5 from y = −1: −1 + 5 = 4.\nSo y = 4', 'Draw a diagram')
assert max(P3, key=lambda p_: abs(p_[2]))[0] == 'C' and sorted(abs(p_[2]) for p_ in P3)[-2] < 3
assert [n_ for n_, x_, y_ in P3 if x_ < 0 and y_ < 0] == ['C']
MC('Use the grid. Which point is furthest from the x-axis?', 'right',
   [('C', 'right', None), ('F', 'w1', 'measured across from the y-axis (3 units) instead of from the x-axis (1 unit)'), ('D', 'w2', 'D is high on the grid but only 2 units from the x-axis'),
    ('E', 'w3', 'E is 2 units below the x-axis; C is 3 below'), ('B', 'w4', 'B is far to the right but only 2 units from the x-axis')],
   'The distance from the x-axis is the size of y.\nC has y = −3: 3 units, more than any other point.\nSo C', 'Draw a diagram', fig=P3F)

# ============================================================================ Unit 14 Length, perimeter and metric units (Years 5–6)
unit(14)
card('📏', 'Metric units', f'10 mm = 1 cm, 100 cm = 1 m, {G(1000)} m = 1 km.',
     'Millimetres measure small things, centimetres everyday objects, metres rooms and fields, kilometres long distances.',
     f'1 km = {G(1000)} m\n1 m = 100 cm = {G(1000)} mm\n1 cm = 10 mm',
     f'thinking 1 m = {G(1000)} cm. A metre is 100 cm; it is a kilometre that is {G(1000)} m.')
card('🔁', 'Converting lengths', 'To a smaller unit, multiply; to a larger unit, divide.',
     'Going to a smaller unit gives more of them: multiply. Going to a larger unit gives fewer: divide.',
     f'3.5 km = 3.5 × {G(1000)} = {G(3500)} m\n245 cm = 245 ÷ 100 = 2.45 m',
     'dividing when changing to a smaller unit. More, smaller units means a bigger number.')
card('🔲', 'Perimeter', 'The perimeter is the distance all the way round.',
     'Add every side. For a rectangle, perimeter = 2 × (length + width).',
     f'Rectangle 9 cm by 4 cm:\n2 × (9 + 4) = 2 × 13 = {2 * 13} cm',
     'adding only two sides: 9 + 4 = 13 cm. A rectangle has four sides.')
card('🧩', 'Shapes with missing sides', 'Opposite sides of a right-angled shape add to the same total.',
     'In an L-shape, the two short horizontal sides add to the long horizontal side. The same is true for the vertical sides.',
     'L-shape: bottom 10 m, top 6 m, inner step 4 m (6 + 4 = 10).\nPerimeter = 2 × (10 + 7) = 34 m',
     'leaving out the sides that have no label. Work them out first, then add every side.')
Q('L1', 'How many metres are in 3.5 km?', R('3.5') * 1000, kind='meas', u='m', strat='Convert units first', h=f'1 km = {G(1000)} m.\n3.5 × {G(1000)} = {G(3500)}.\nSo {G(3500)} m.')
Q('L1', 'Write 245 cm in metres.', R(245, 100), kind='meas', u='m', strat='Convert units first', h='100 cm = 1 m, so divide by 100.\n245 ÷ 100 = 2.45.\nSo 2.45 m.')
Q('L1', 'How many millimetres are in 8.4 cm?', R('8.4') * 10, kind='meas', u='mm', strat='Convert units first', h='1 cm = 10 mm.\n8.4 × 10 = 84.\nSo 84 mm.')
Q('L1', 'What is the perimeter of a rectangle 9 cm long and 4 cm wide?', 2 * (9 + 4), kind='meas', u='cm', strat='Use a formula', h='Perimeter = 2 × (9 + 4).\n2 × 13 = 26.\nSo 26 cm.')
Q('L1', 'A square has sides of 7 m. What is its perimeter?', 4 * 7, kind='meas', u='m', strat='Use a formula', h='A square has 4 equal sides.\n4 × 7 = 28.\nSo 28 m.')
Q('L1', 'Which unit would you use for the distance between two towns: mm, cm, m or km?', 'km', kind='word', accept=['kilometres', 'kilometre', 'kilometers'],
  wrong=['m', 'cm', 'mm'], strat='Convert units first', h='Towns are many thousands of metres apart.\nLong distances are measured in kilometres: km.')
Q('L1', f'Write {G(1250)} m in kilometres.', R(1250, 1000), kind='meas', u='km', strat='Convert units first', h=f'{G(1000)} m = 1 km, so divide by {G(1000)}.\n{G(1250)} ÷ {G(1000)} = 1.25.\nSo 1.25 km.')
Q('L1', 'Use the ruler. How long is the ribbon, in centimetres?', R('8.6') - 2, kind='meas', u='cm', strat='Read the scale',
  fig={'t': 'ruler', 'need': 'R', 'cm': 10, 'mm': True, 'objs': [{'from': 2, 'to': 8.6, 'l': 'Ribbon'}]},
  h='The ribbon starts at 2 cm and ends at 8.6 cm.\n8.6 − 2 = 6.6.\nSo 6.6 cm.')
Q('L2', 'A rectangular garden is 12.5 m long and 8 m wide. What is its perimeter?', 2 * (R('12.5') + 8), kind='meas', u='m', strat='Use a formula',
  h='Perimeter = 2 × (12.5 + 8).\n2 × 20.5 = 41.\nSo 41 m.')
Q('L2', 'The perimeter of a square is 36 cm. How long is each side?', R(36, 4), kind='meas', u='cm', strat='Working backwards', h='A square has 4 equal sides.\n36 ÷ 4 = 9.\nSo 9 cm.')
Q('L2', 'A rectangle has a perimeter of 30 m. Its length is 9 m. How wide is it?', R(30, 2) - 9, kind='meas', u='m', strat='Working backwards',
  h='Length + width is half the perimeter: 30 ÷ 2 = 15.\n15 − 9 = 6.\nSo 6 m.')
LSH = {'t': 'rectilinear', 'need': 'R', 'pts': [[0, 0], [10, 0], [10, 4], [6, 4], [6, 7], [0, 7]], 'sides': ['10 m', '4 m', '4 m', '3 m', '6 m', '7 m']}
Q('L2', 'What is the perimeter of this shape?', 10 + 4 + 4 + 3 + 6 + 7, kind='meas', u='m', strat='Work step by step', fig=LSH,
  h='Add every side: 10 + 4 + 4 + 3 + 6 + 7.\n= 34.\nSo 34 m.')
assert 10 + 4 + 4 + 3 + 6 + 7 == 2 * (10 + 7)
Q('L2', 'Hana runs 4 laps of a 400 m track and then 750 m more. How many kilometres does she run?', R(4 * 400 + 750, 1000), kind='meas', u='km', strat='Convert units first',
  h=f'4 × 400 = {G(1600)} m.\n{G(1600)} + 750 = {G(2350)} m.\n{G(2350)} m = 2.35 km.')
Q('L2', 'A plank is 2 m long. Arjun cuts off 65 cm and then 48 cm. How many centimetres of the plank are left?', 200 - 65 - 48, kind='meas', u='cm', strat='Convert units first',
  h='2 m = 200 cm.\n65 + 48 = 113 cm cut off.\n200 − 113 = 87 cm.')
Q('L2', 'Which is longest: 0.8 m, 85 cm or 790 mm?', '85 cm', kind='word', accept=['85cm', '85 centimetres', '85 centimeters', '0.85 m', '0.85m', '850 mm', '850mm'], wrong=['0.8 m', '790 mm'],
  strat='Convert units first', h='Change them all to centimetres.\n0.8 m = 80 cm and 790 mm = 79 cm.\n85 cm is the longest.')
po = 2 * (120 + 45) // 5
Q('L2', 'A rectangular paddock is 120 m long and 45 m wide. Fence posts go all the way round it, 5 m apart. How many posts are there?', po, strat='Work step by step', noun=('post', 'posts'),
  h=f'Perimeter = 2 × (120 + 45) = 330 m.\nAll the way round, there is one post for each 5 m gap.\n330 ÷ 5 = {po} posts.')
L2S = {'t': 'rectilinear', 'need': 'R', 'pts': [[0, 0], [12, 0], [12, 3], [8, 3], [8, 8], [0, 8]], 'sides': ['12 cm', '3 cm', None, None, None, '8 cm']}
pr2 = 2 * (12 + 8)
MC('Some sides of this shape have no label. What is its perimeter?', pr2,
   [(pr2, None), (12 + 3 + 8, 'added only the labelled sides'), (2 * (12 + 3 + 8), 'doubled the labelled sides'),
    (pr2 - 8, 'missed the top side'), (12 * 8, 'multiplied 12 by 8')],
   'The two top sides add to the bottom side: 12 cm.\nThe two right sides add to the left side: 8 cm.\nPerimeter = 12 + 12 + 8 + 8 = 40 cm', 'Spot the structure', fmt='cm', fig=L2S)
assert 12 + 4 + 8 + 5 + 3 + 8 == pr2   # bottom 12, right 3, step across 4, step down 5, top 8, left 8
sn = R('4.5') * 60 / 10
MC('A snail crawls 4.5 mm each second. How far does it crawl in 1 minute, in centimetres?', sn,
   [(sn, None), (R('4.5') * 60, 'forgot to change millimetres to centimetres'), (R('4.5') * 60 / 100, 'divided by 100 instead of 10'),
    (R('4.5') * 10, 'took a minute as 10 seconds'), (R('4.5') * 60 / 1000, f'divided by {G(1000)}')],
   '60 seconds × 4.5 mm = 270 mm.\n10 mm = 1 cm, so 270 ÷ 10 = 27.\nSo 27 cm', 'Convert units first', fmt='cm')
wd = R(48, 6); ln_ = 2 * wd
MC('A rectangle is twice as long as it is wide. Its perimeter is 48 m. How long is it?', ln_,
   [(ln_, None), (wd, 'gave the width'), (24, 'halved the perimeter'), (12, 'took the shape as a square'), (32, 'doubled the length')],
   'Width + length = 48 ÷ 2 = 24.\nThe length is 2 widths, so 3 widths = 24 and one width is 8.\nLength = 2 × 8 = 16 m', 'Bar model', fmt='m')
lw = R('1.2') * 2 * 5 * 1000
MC('Leila walks 1.2 km to school and 1.2 km back each day for 5 days. How many metres does she walk?', lw,
   [(lw, None), (lw / 2, 'forgot the walk back'), (R('1.2') * 1000, 'worked out only one trip'), (lw * 10, f'multiplied by {G(10000)} instead of {G(1000)}'), (12, 'gave the answer in kilometres')],
   f'Each day: 2 × 1.2 = 2.4 km.\n5 days: 5 × 2.4 = 12 km.\n12 km = 12 × {G(1000)} = {G(lw)} m', 'Work step by step', fmt='m')
lens = [R('4.5'), 5, 60, 70]
assert lens == sorted(lens)
MC('Which list goes from shortest to longest?', 'right',
   [('45 mm, 5 cm, 0.6 m, 70 cm', 'right', None), ('0.6 m, 5 cm, 45 mm, 70 cm', 'w1', 'ordered the numbers and ignored the units'),
    ('5 cm, 45 mm, 0.6 m, 70 cm', 'w2', 'thought 45 mm is longer than 5 cm'), ('45 mm, 5 cm, 70 cm, 0.6 m', 'w3', 'thought 0.6 m is longer than 70 cm'),
    ('70 cm, 0.6 m, 5 cm, 45 mm', 'w4', 'ordered from longest to shortest')],
   'In centimetres: 45 mm = 4.5 cm, 5 cm, 0.6 m = 60 cm, 70 cm.\nSo 45 mm, 5 cm, 0.6 m, 70 cm', 'Convert units first')
pen, pcl = R('9.2') - R('1.5'), R('6.8')
df = (pen - pcl) * 10
assert df == 9
MC('Use the ruler. How many millimetres longer is the pen than the pencil?', df,
   [(df, None), ((R('9.2') - pcl) * 10, 'read the pen from 0 instead of from where it starts'), (pen * 10, 'gave the length of the pen'),
    ((pen + pcl) * 10, 'added the two lengths'), (pen - pcl, 'gave the answer in centimetres')],
   'Pen: 9.2 − 1.5 = 7.7 cm = 77 mm.\nPencil: 6.8 cm = 68 mm.\n77 − 68 = 9 mm', 'Read the scale', fmt='mm',
   fig={'t': 'ruler', 'need': 'R', 'cm': 10, 'mm': True, 'objs': [{'from': 1.5, 'to': 9.2, 'l': 'Pen'}, {'from': 0, 'to': 6.8, 'l': 'Pencil'}]})

# ============================================================================ Unit 15 Angles (Years 5–6)
unit(15)
card('📐', 'Types of angles', 'Acute < 90° < obtuse < 180° < reflex < 360°.',
     'An acute angle is less than a right angle (90°). An obtuse angle is between 90° and 180°. A straight angle is 180°, a reflex angle is between 180° and 360°, and a full turn (revolution) is 360°.',
     '40°: acute\n125°: obtuse\n210°: reflex',
     'calling 180° obtuse. 180° is a straight angle; obtuse angles are less than 180°.')
card('➖', 'Angles on a straight line', 'Angles on a straight line add to 180°.',
     'Find the missing angle by taking the angles you know away from 180°.',
     f'On a straight line, 65° and a.\na = 180° − 65° = {180 - 65}°',
     'taking the angle away from 90° or 360°. A straight line is a half turn: 180°.')
card('⭕', 'Angles at a point', 'Angles round a point add to 360°.',
     'Add the angles you know and take the total away from 360°. When two lines cross, the angles opposite each other (vertically opposite) are equal.',
     f'At a point: 95°, 120° and x.\nx = 360° − 95° − 120° = {360 - 95 - 120}°',
     'using 180° for angles all the way round a point. A full turn is 360°.')
card('👀', 'Estimating angles', 'Compare with a right angle and a straight line.',
     'Is the angle smaller than a right angle, between a right angle and a straight line, or more than a straight line? Then think about halfway points like 45° and 135°.',
     'An angle a little more than halfway between 90° and 180° is about 140°.',
     'reading the angle from the wrong side. Look at the arc: it shows which angle is meant.')
Q('L1', 'What type of angle is 75°?', 'acute', kind='word', accept=['an acute angle', 'acute angle'], wrong=['obtuse', 'reflex', 'right'],
  strat='Spot the structure', h='75° is less than 90°.\nSo it is acute.')
Q('L1', 'What type of angle is 210°?', 'reflex', kind='word', accept=['a reflex angle', 'reflex angle'], wrong=['obtuse', 'acute', 'straight'],
  strat='Spot the structure', h='210° is more than 180° and less than 360°.\nSo it is reflex.')
Q('L1', 'How many degrees are in a right angle?', 90, kind='angle', strat='Spot the structure', h='A right angle is a quarter turn.\n360° ÷ 4 = 90°.')
Q('L1', 'The two angles are on a straight line. What is the size of angle a?', 180 - 65, kind='angle', strat='Write an equation',
  fig=ANG([0, 65, 180], ['65°', 'a', None], lines=[[0, 2]]), h='Angles on a straight line add to 180°.\na = 180° − 65° = 115°.')
Q('L1', 'Three angles meet at a point. What is the size of angle x?', 360 - 95 - 120, kind='angle', strat='Write an equation',
  fig=ANG([0, 95, 215], ['95°', '120°', 'x']), h='Angles at a point add to 360°.\nx = 360° − 95° − 120° = 145°.')
Q('L1', 'Which of these angles is acute: 95°, 180°, 40° or 270°?', 40, kind='angle', strat='Spot the structure', h='Acute means less than 90°.\nOnly 40° is less than 90°.')
Q('L1', 'How many degrees are in a straight angle?', 180, kind='angle', strat='Spot the structure', h='A straight angle is a half turn.\n360° ÷ 2 = 180°.')
Q('L1', 'Is the angle marked ? acute, right or obtuse?', 'obtuse', kind='word', accept=['an obtuse angle', 'obtuse angle'], wrong=['acute', 'right'],
  strat='Visualise', fig=ANG([0, 150], ['?', None]), h='The angle is wider than a right angle.\nIt is less than a straight line.\nSo it is obtuse.')
Q('L2', 'Two straight lines cross. What is the size of angle p?', 180 - 70, kind='angle', strat='Write an equation',
  fig=ANG([20, 90, 200, 270], ['70°', 'p', None, None], lines=[[0, 2], [1, 3]]), h='p and 70° are on a straight line.\np = 180° − 70° = 110°.')
Q('L2', 'Two straight lines cross. What is the size of angle c?', 180 - 55, kind='angle', strat='Spot the structure',
  fig=ANG([30, 85, 210, 265], ['55°', None, None, 'c'], lines=[[0, 2], [1, 3]]),
  h='The angle next to 55° on a straight line is 180° − 55° = 125°.\nc is vertically opposite that angle, and vertically opposite angles are equal.\nSo c = 125°.')
Q('L2', 'One angle at the point is a right angle. What is the size of angle y?', 360 - 90 - 70, kind='angle', strat='Write an equation',
  fig=ANG([0, 90, 160], [None, '70°', 'y'], right=[0]), h='Angles at a point add to 360°.\ny = 360° − 90° − 70° = 200°.')
Q('L2', 'The three angles are on a straight line. What is the size of angle m?', 180 - 40 - 65, kind='angle', strat='Write an equation',
  fig=ANG([0, 40, 115, 180], ['40°', 'm', '65°', None], lines=[[0, 3]]), h='Angles on a straight line add to 180°.\nm = 180° − 40° − 65° = 75°.')
Q('L2', 'Angles a and b are on a straight line. Angle a is 30° more than angle b. What is the size of angle a?', (180 + 30) // 2, kind='angle', strat='Write an equation',
  h='a + b = 180° and a − b = 30°.\nTake away the extra 30°: 150° shared equally gives b = 75°.\na = 75° + 30° = 105°.')
Q('L2', 'One angle is 3 times the size of the angle next to it, and together they make a straight line. What is the size of the larger angle?', 3 * (180 // 4), kind='angle', strat='Bar model',
  h='4 equal parts make 180°, so one part is 45°.\nThe larger angle is 3 × 45° = 135°.')
Q('L2', 'What is the angle between the hands of a clock at 3 o\'clock?', 90, kind='angle', strat='Visualise', h='The hands point to 12 and 3: a quarter turn.\n360° ÷ 4 = 90°.')
Q('L2', 'How many degrees does the minute hand of a clock turn in 20 minutes?', 360 * 20 // 60, kind='angle', strat='Scaling', h='60 minutes is a full turn, 360°.\n20 minutes is 1/3 of that: 360° ÷ 3 = 120°.')
x2 = (360 - 100 - 120) // 2
MC('The two angles marked x are equal. What is the size of x?', x2,
   [(x2, None), (2 * x2, 'found both angles together'), (120, 'thought x matches the 120° angle'), (100, 'thought x matches the 100° angle'), (x2 // 2, 'halved again')],
   f'Angles at a point add to 360°.\n360° − 100° − 120° = 140° for the two x angles.\nx = 140° ÷ 2 = {x2}°', 'Write an equation', fmt='°',
   fig=ANG([0, 100, 170, 240], ['100°', 'x', 'x', '120°']))
abc = 130 + 50 + 130
MC('Two straight lines cross. What is a + b + c?', abc,
   [(abc, None), (360, 'added all four angles, including the 50°'), (3 * 130, 'took b as 130° too'), (180, 'thought a, b and c are on one straight line'), (260, 'added only a and c')],
   'a = 180° − 50° = 130° (straight line).\nb = 50° (vertically opposite).\nc = 130° (vertically opposite a).\n130° + 50° + 130° = 310°', 'Spot the structure', fmt='°',
   fig=ANG([0, 50, 180, 230], ['50°', 'a', 'b', 'c'], lines=[[0, 2], [1, 3]]))
MC('What is the smaller angle between the hands of a clock at 4 o\'clock?', 4 * 30,
   [(120, None), (240, 'gave the larger angle'), (90, 'used 3 o\'clock'), (150, 'counted 5 hour gaps'), (40, 'took each hour gap as 10°')],
   'Each hour gap is 360° ÷ 12 = 30°.\nFrom 12 to 4 is 4 gaps: 4 × 30° = 120°', 'Spot the structure', fmt='°')
MC('Two angles make a full turn. One is 3 times the size of the other. What is the size of the reflex angle?', 3 * (360 // 4),
   [(270, None), (90, 'gave the smaller angle'), (135, 'used 180° instead of 360°'), (120, 'shared 360° into 3 parts'), (240, 'took 2 parts of 120°')],
   '4 equal parts make 360°, so one part is 90°.\nThe larger angle is 3 × 90° = 270°, which is reflex', 'Bar model', fmt='°')
MC('Which list has an acute angle, an obtuse angle and a reflex angle, in that order?', 'right',
   [('35°, 120°, 200°', 'right', None), ('35°, 90°, 200°', 'w1', '90° is a right angle, not obtuse'), ('120°, 35°, 200°', 'w2', 'the acute and obtuse angles are the wrong way round'),
    ('35°, 120°, 180°', 'w3', '180° is a straight angle, not reflex'), ('95°, 120°, 200°', 'w4', '95° is obtuse, not acute')],
   '35° is less than 90°: acute.\n120° is between 90° and 180°: obtuse.\n200° is between 180° and 360°: reflex', 'Spot the structure')
MC('Which is the best estimate of the angle marked ?', 125,
   [(125, None), (55, 'read the angle on the other side of the line'), (90, 'took it as a right angle'), (235, 'gave the reflex angle outside'), (180, 'took it as a straight line')],
   'The angle is more than a right angle and less than a straight line.\nIt is a little less than halfway between 90° and 180° (135°).\nSo about 125°', 'Visualise', fmt='°',
   fig=ANG([0, 125], ['?', None]))

# ============================================================================ Unit 16 Properties and transformations (Years 5–6)
unit(16)
card('🔺', 'Triangles', 'Name a triangle by its sides and by its angles.',
     'By sides: equilateral (3 equal sides), isosceles (2 equal sides), scalene (no equal sides). By angles: right-angled, acute-angled or obtuse-angled.',
     'Sides 5 cm, 5 cm, 8 cm: isosceles.\nAngles 30°, 60°, 90°: right-angled scalene.',
     'calling every triangle with a right angle isosceles. Check the sides: a right-angled triangle can be scalene.')
card('◻️', 'Quadrilaterals', 'Sides, angles and parallel sides name a quadrilateral.',
     'Square: 4 equal sides, 4 right angles. Rectangle: 4 right angles. Rhombus: 4 equal sides. Parallelogram: 2 pairs of parallel sides. Trapezium: 1 pair of parallel sides. Kite: 2 pairs of equal sides next to each other.',
     'A square is a special rectangle and a special rhombus.',
     'thinking a rhombus is always a square. A rhombus needs right angles to be a square.')
card('🪞', 'Line symmetry', 'A line of symmetry folds a shape onto itself.',
     'Each half is the mirror image of the other. A regular polygon has as many lines of symmetry as it has sides.',
     'Rectangle (not square): 2 lines.\nSquare: 4 lines.\nRegular hexagon: 6 lines.',
     'counting the diagonals of a rectangle as lines of symmetry. Folding along a diagonal does not match the halves.')
card('🔄', 'Transformations', 'Translate (slide), reflect (flip), rotate (turn).',
     'A translation moves a shape without turning it. A reflection flips it over a line. A rotation turns it about a point. The shape keeps its size.',
     'Slide 3 squares right: translation.\nFlip over a line: reflection.\nQuarter turn: rotation of 90°.',
     'mixing up a reflection and a rotation. A reflection makes a mirror image; a rotation only turns.')
Q('L1', 'A triangle has all three sides equal. What type of triangle is it?', 'equilateral', kind='word', accept=['equilateral triangle', 'an equilateral triangle'],
  wrong=['isosceles', 'scalene'], strat='Spot the structure', h='Three equal sides: equilateral.')
Q('L1', 'A triangle has exactly two equal sides. What type of triangle is it?', 'isosceles', kind='word', accept=['isosceles triangle', 'an isosceles triangle', 'isoceles', 'isoceles triangle', 'an isoceles triangle'],
  wrong=['equilateral', 'scalene'], strat='Spot the structure', h='Exactly two equal sides: isosceles.')
Q('L1', 'Which quadrilateral has 4 equal sides and 4 right angles?', 'square', kind='word', accept=['a square'], wrong=['rhombus', 'rectangle'],
  strat='Spot the structure', h='4 equal sides and 4 right angles: a square.')
Q('L1', 'How many lines of symmetry does a rectangle that is not a square have?', 2, strat='Visualise', noun=('line', 'lines'),
  h='One line down the middle and one across the middle.\nThe diagonals are not lines of symmetry.\nSo 2 lines.')
Q('L1', 'A shape slides 3 squares to the right without turning. What is this transformation called?', 'translation', kind='word',
  accept=['a translation', 'translate', 'slide', 'a slide', 'translated'], wrong=['reflection', 'rotation'], strat='Visualise', h='A slide with no turning is a translation.')
Q('L1', 'A shape is flipped over a line to make its mirror image. What is this transformation called?', 'reflection', kind='word',
  accept=['a reflection', 'reflect', 'flip', 'a flip', 'reflected'], wrong=['translation', 'rotation'], strat='Visualise', h='Flipping over a line is a reflection.')
Q('L1', 'How many lines of symmetry does this regular hexagon have?', 6, strat='Visualise', noun=('line', 'lines'),
  fig={'t': 'polygon', 'need': 'H', 'regular': 6}, h='A regular polygon has as many lines of symmetry as sides.\nA hexagon has 6 sides.\nSo 6 lines.')
Q('L1', 'Which quadrilateral has exactly one pair of parallel sides?', 'trapezium', kind='word', accept=['a trapezium'], wrong=['parallelogram', 'rhombus'],
  strat='Spot the structure', h='Exactly one pair of parallel sides: a trapezium.')
Q('L2', 'A triangle has sides of 5 cm, 7 cm and 9 cm. What type of triangle is it, by its sides?', 'scalene', kind='word', accept=['scalene triangle', 'a scalene triangle'],
  wrong=['isosceles', 'equilateral'], strat='Spot the structure', h='No two sides are equal.\nSo it is scalene.')
Q('L2', 'A triangle has angles of 90°, 45° and 45°. What type of triangle is it, by its sides?', 'isosceles', kind='word',
  accept=['isosceles triangle', 'right isosceles', 'right-angled isosceles', 'right angled isosceles', 'isoceles', 'isoceles triangle', 'an isoceles triangle'], wrong=['scalene', 'equilateral'],
  strat='Spot the structure', h='Two equal angles (45° and 45°) means two equal sides.\nSo it is isosceles.')
REF = SQ(8, 5, [['........', '.##.....', '.###....', '.#......', '........']], line={'x': 4})
Q('L2', 'The shaded shape is reflected in the dashed line. How many squares do the shape and its reflection cover together?', 2 * 6, strat='Visualise', noun=('square', 'squares'),
  fig=REF, h='The shape covers 6 squares.\nIts reflection is the same size: 6 squares.\n6 + 6 = 12 squares.')
assert sum(r_.count('#') for r_ in REF['shapes'][0]['rows']) == 6
Q('L2', 'A counter on square B2 is translated 3 squares right and 2 squares up. On which square does it land?', 'E4', kind='word', accept=['e4'], wrong=['D4', 'E3', 'D3'],
  strat='Draw a diagram', fig=GM(6, 5, marks=[('B2', 'Counter')]), h='3 right: B → C → D → E.\n2 up: 2 → 3 → 4.\nSo E4.')
KITE = {'t': 'polygon', 'need': 'R', 'pts': [[0, 0], [3, 4], [0, 9], [-3, 4]], 'ticks': [1, 2, 2, 1]}
Q('L2', 'How many lines of symmetry does this kite have?', 1, strat='Visualise', noun=('line', 'lines'), fig=KITE,
  h='The kite folds onto itself only along the line from its top corner to its bottom corner.\nSo 1 line.')
Q('L2', 'A square is cut along one of its diagonals. What two shapes are made?', 'triangles', kind='word',
  accept=['2 triangles', 'two triangles', 'right-angled triangles', 'isosceles triangles', 'two right-angled triangles', '2 right-angled triangles',
          'two right angled triangles', '2 right angled triangles', '2 isosceles triangles', 'two isosceles triangles', '2 right-angled isosceles triangles'],
  wrong=['squares', 'rectangles'], strat='Visualise', h='A diagonal joins opposite corners.\nIt cuts the square into 2 triangles (right-angled and isosceles).')
Q('L2', 'How many degrees does a shape turn in a half turn?', 180, kind='angle', strat='Visualise', h='A full turn is 360°.\nHalf of 360° is 180°.')
Q('L2', 'Which quadrilateral has 4 equal sides but no right angles?', 'rhombus', kind='word', accept=['a rhombus'], wrong=['square', 'kite'],
  strat='Spot the structure', h='4 equal sides without right angles: a rhombus.')
MC('Which statement is always true?', 'right',
   [('A square is a rhombus.', 'right', None), ('A rhombus is a square.', 'w1', 'only a rhombus with right angles is a square'),
    ('A trapezium has two pairs of parallel sides.', 'w2', 'that is a parallelogram; a trapezium has one pair'),
    ('A rectangle has 4 lines of symmetry.', 'w3', 'only a square has 4; a rectangle has 2'), ('An isosceles triangle has 3 equal sides.', 'w4', 'that is an equilateral triangle')],
   'A square has 4 equal sides, so it is a rhombus.\nSo "A square is a rhombus." is always true', 'Spot the structure')
TSH = SQ(5, 5, [['.....', '.###.', '..#..', '..#..', '.....']])
MC('How many lines of symmetry does the shaded shape have?', 1,
   [(1, None), (0, 'missed the line down the middle'), (2, 'counted a line across as well'), (3, 'counted the lines of a triangle'), (4, 'counted the lines of a square')],
   'Fold down the middle: the halves match.\nFold across: the top bar does not match the stem.\nSo 1 line', 'Visualise', fig=TSH)
MC('A triangle has angles of 30°, 60° and 90°. Which name fits it?', 'right',
   [('right-angled scalene', 'right', None), ('right-angled isosceles', 'w1', 'isosceles needs two equal angles'), ('obtuse-angled scalene', 'w2', '90° is a right angle, not obtuse'),
    ('acute-angled scalene', 'w3', 'a 90° angle is not acute'), ('equilateral', 'w4', 'every angle would be 60°')],
   'It has a 90° angle: right-angled.\nNo two angles are equal, so no two sides are equal: scalene', 'Spot the structure')
MC('A flag on a pole points north. It is rotated a quarter turn clockwise. Which way does it point now?', 'right',
   [('east', 'right', None), ('west', 'w1', 'turned anticlockwise'), ('south', 'w2', 'made a half turn'), ('north', 'w3', 'made a full turn'), ('north-east', 'w4', 'made an eighth of a turn')],
   'Clockwise from north: north → east is a quarter turn.\nSo east', 'Visualise')
sd = 4
assert sd * sd == 8 * 2
MC('A rectangle 8 cm long and 2 cm wide is cut into two equal pieces. The pieces fit together to make a square with no gaps or overlaps. How long is a side of the square?', sd,
   [(sd, None), (8, 'kept the length of the rectangle'), (5, 'shared the perimeter, 20 cm, into 4'), (16, 'gave the area'), (2, 'kept the width of the rectangle')],
   'The square covers the same area: 8 × 2 = 16 cm².\n4 × 4 = 16, so a side is 4 cm', 'Spot the structure', fmt='cm')
ns = ['square', 'isosceles triangle', 'kite']
MC('How many of these shapes have at least one line of symmetry: a square, a parallelogram that is not a rectangle, an isosceles triangle, a scalene triangle and a kite?', len(ns),
   [(3, None), (4, 'counted the parallelogram'), (5, 'counted every shape'), (2, 'missed the kite'), (1, 'counted only the square')],
   'Square: yes. Parallelogram (not a rectangle): no. Isosceles triangle: yes. Scalene triangle: no. Kite: yes.\nSo 3 shapes', 'List systematically')

# ============================================================================ key placement
# Units 1-8 first and on their own (exactly as in Phase 3b-1, so no unit 1-8 key moves), then units 9-16 on top.
KEYS_1_8 = place_keys([e for e in BANK if e['unit'] <= 8])
KEYS = place_keys([e for e in BANK if 9 <= e['unit'] <= 16], KEYS_1_8)

# ============================================================================ checks
NEG_WORD = re.compile(r'^(?:negative|minus)\s+(.*)$')
def parse_signed(s):
    t = str(s).strip()
    m_ = NEG_WORD.match(t)
    return -parse_num(m_.group(1)) if m_ else parse_num(t)

def same_value(e, s):
    """Parse a typed answer or alt back and compare it with the computed value."""
    try:
        kd = e['kind']
        if kd == 'word': return s.strip().lower() in [z.lower() for z in [e['val']] + e['accept']]
        if kd == 'frac':
            if s in e['accept']: return True
            return parse_any(s) == R(e['val'])
        if kd == 'mixed': return parse_any(s.replace(' and ', ' ')) == R(e['val'])
        if kd == 'pct': return parse_num(re.sub(r'\s*(%|percent|per cent)$', '', s)) == R(e['val'])
        if kd == 'temp': return parse_signed(re.sub(r'\s*(°C|degrees Celsius|degrees)$', '', s)) == R(e['val'])
        if kd == 'meas':
            t = re.sub(rf'\s*(?:{MEAS_RX[e["u"]]})$', '', s.replace(TS, ''), flags=re.I)
            return parse_num(t) == R(e['val'])
        if kd == 'angle': return parse_num(re.sub(r'\s*(°|degrees|deg)$', '', s)) == R(e['val'])
        if kd == 'coord':
            m_ = re.fullmatch(r'\(?\s*([−-]?[\d.]+)\s*,\s*([−-]?[\d.]+)\s*\)?', s)
            return bool(m_) and (parse_signed(m_.group(1)), parse_signed(m_.group(2))) == tuple(R(z) for z in e['val'])
        for nn in sorted(e.get('noun') or (), key=len, reverse=True):
            if s.endswith(' ' + nn): s = s[:-len(nn) - 1]; break
        return parse_signed(s) == R(e['val'])
    except Exception:
        return False

def opt_value_ok(e, o):
    """An option's text parsed back equals its computed value (numbers, money, percentages, measures)."""
    if not e['numeric']: return True
    try:
        if e.get('fmt') == 'mixed': return parse_any(o['text']) == R(o['v'])
        t = re.sub(r'\s*(°C|°|%|' + '|'.join(MEAS_W) + r')$', '', o['text'])
        return parse_num(t) == R(o['v'])
    except Exception: return False

def qid(e): return 's3-' + hash_id('s3|' + (e.get('idq') or e['q']))
def old_qid(q, idq=None): return 's3-' + hash_id('s3|' + (idq or q))
def hint(e): return e.get('h_full') or e['h']
def item(e):
    o = {'s': e['s'], 'q': e['q']}
    if e['kind'] == 'mc': o['mc'] = e['mc']; o['a'] = e['a']
    else: o['a'] = e['a']; o['alts'] = e['alts']
    if e.get('mixed'): o['mixed'] = True
    if e.get('form'): o['form'] = e['form']
    if e.get('simplest'): o['simplest'] = True
    o['h'] = hint(e).replace('\n', '<br>')
    if e['kind'] == 'word': o['kind'] = 'word'; o['accept'] = [e['a']] + e['alts']
    o['strategy'] = e['strategy']
    if e['fig']: o['fig'] = e['fig']
    return o

HEADER = ('// Stage 3 (Years 5-6) course content: docs/courses-design.md Part 4. Loaded by index.html only when the course\n'
          '// is chosen (COURSES entry \'s3\', with this file\'s content hash as its version). GENERATED by\n'
          '// tests/sympy_s3_bank.py --write: do not edit by hand. Every answer, alt and option is computed there.\n')
def content_js(units=None):
    units = units or UNITS; lines = []
    for u in units:
        o = {k_: u[k_] for k_ in ('id', 'num', 'title', 'strand', 'outcome', 'part', 'year', 'concepts')}
        o['questionPool'] = [item(e) for e in u['questionPool']]
        lines.append('    ' + json.dumps(o, ensure_ascii=False, separators=(',', ':')))
    return (HEADER + "registerCourseContent({\n  id: 's3',\n  pick: " + json.dumps(PICK).replace('"', '').replace(':', ': ').replace('{', '{ ').replace('}', ' }') + ",\n"
            "  levelNames: { " + ', '.join(f"{k_}: '{v_}'" for k_, v_ in LEVEL_NAMES.items()) + " },\n"
            '  units: [\n' + ',\n'.join(lines) + '\n  ]\n});\n')
S3_RE = re.compile(r"(\{id:'s3',[^\n]*?version:')([0-9a-f]{10}|<generated>)(')")

MARKER = '<!-- generated by tests/sympy_s3_bank.py --write: everything below this line -->'
def fig_summary(f): return S2.fig_summary(f)
def review_part():
    md = [MARKER, '', '## Units', '', '| Unit | Title | Outcome | Part | Year | Phase | Built |', '|---|---|---|---|---|---|---|']
    for i_, (t_, o_, s_, p_) in enumerate(UNITS_SPEC, 1):
        md.append(f'| {i_} | {esc_md(t_)} | {o_} | {p_} | {YEAR_OF[p_]} | {PHASE_OF(i_)} | {"yes" if i_ in BUILT else "no"} |')
    keys = {L_: sum(1 for e in BANK if e['kind'] == 'mc' and e['a'] == L_) for L_ in 'ABCDE'}
    md += ['', '## Questions', '',
           f'{len(BANK)} questions in {len(UNITS)} units (8 L1, 8 L2, 6 L3 each). Every answer, alt and option below was computed from the',
           "question's numbers in tests/sympy_s3_bank.py and parsed back to the same value. Every L3 question is multiple choice;",
           'the key is in bold and each wrong option shows the mistake it comes from.', '',
           'L3 keys: ' + ', '.join(f'{L_} {n_}' for L_, n_ in keys.items()) + ' (units 1–8: '
           + ', '.join(f"{L_} {sum(1 for e in BANK if e['kind'] == 'mc' and e['a'] == L_ and e['unit'] <= 8)}" for L_ in 'ABCDE') + '; units 9–16: '
           + ', '.join(f"{L_} {sum(1 for e in BANK if e['kind'] == 'mc' and e['a'] == L_ and 9 <= e['unit'] <= 16)}" for L_ in 'ABCDE') + ').', '']
    for u in UNITS:
        md += [f"### {u['num']} {u['title']} ({u['outcome']}, Part {u['part']}, {u['year']})", '',
               'Summary cards: ' + '; '.join(c_['title'] for c_ in u['concepts']) + '.', '']
        for e in u['questionPool']:
            md.append(f"#### `{qid(e)}` · {e['s']} · {e['strategy']}")
            md.append('')
            md.append(f"- **Question:** {esc_md(e['q'])}")
            if e['kind'] == 'mc':
                md.append('- **Options:** ' + ' · '.join((f"**{L_} {esc_md(o['text'])}** (right)" if o['why'] is None else f"{L_} {esc_md(o['text'])} ({o['why']})") for L_, o in zip('ABCDE', e['opts'])))
                md.append(f"- **Answer:** {e['a']}")
            else:
                md.append(f"- **Answer:** {esc_md(e['a'])}")
                md.append(f"- **Alts:** {esc_md(', '.join(e['alts'])) or '(none)'}")
            if e['fig']: md.append(f"- **Figure:** {fig_summary(e['fig'])}")
            md.append(f"- **Hint:** {esc_md(hint(e)).replace(chr(10), ' ')}")
            md.append('')
    return '\n'.join(md) + '\n'

NAMES = S2.NAMES | {'Noah', 'Ana', 'Kofi', 'Leila', 'Ivy', 'Amir', 'Hana'}
COMMON_WORDS = {'A', 'Add', 'After', 'An', 'Ana', 'At', 'Both', 'Bus', 'By', 'Each', 'Eggs', 'Four', 'Halve', 'Hats', 'He', 'How', 'I', 'In', 'It', 'Its',
                'Monday', 'My', 'On', 'One', 'Paddock', 'Put', 'Round', 'Shop', 'She', 'Start', 'Subtract', 'Term', 'The', 'Then', 'There', 'They',
                'Three', 'Town', 'Tuesday', 'Two', 'Use', 'Wednesday', 'What', 'Which', 'Who', 'Write', 'B', 'C', 'P', 'Q', 'R', 'Her', 'Jump', 'L',
                'Simplify', 'Their', 'Together', 'When', 'Where',
                'Angle', 'Angles', 'D', 'E', 'F', 'Fence', 'Is', 'M', 'Point', 'S', 'Some', 'Square'}   # Phase 3b-2
MARK_HTML = [HTML]

def student_forms(e):
    """What Years 5-6 students really type, made from the answer: (form, accepted?)."""
    v = e['val']; out = []; kd = e['kind']; dp = 'decimal place' in e['q']
    if kd == 'num':
        v = R(v)
        if v.q == 1 and abs(v) >= 1000:
            p_ = plain(v); out += [(p_, True), (G(v).replace(TS, ' '), True), (re.sub(r'(?<=\d)(?=(\d{3})+$)', ',', p_), True), (G(v), True)]
        if 0 < v < 1: out += [(G(v), True), (G(v)[1:], True)]
        if v.q != 1 and not dp and len(G(v).split('.')[1]) < 3: out.append((G(v) + '0', True))   # 0.50 for 0.5
        if v < 0:
            p_ = G(-v); out += [(f'-{p_}', True), (f'−{p_}', True), (f'–{p_}', True), (f'negative {p_}', True), (f'minus {p_}', True), (p_, False)]
        for nn in (e.get('noun') or ())[:1]: out.append((f'{G(v)} {nn}', True))
        if e.get('unrounded') is not None: out += [(G(e['unrounded']), False), (plain(e['unrounded']), False)]
        out += [(G(v + 1), False), (f'{G(v)}%', False)]
    elif kd == 'money':
        v = R(v); out += [(M(v), True), (M(v)[1:], True), (f'{float(v):.2f}', True), ('$' + f'{float(v):.2f}', True), (M(v + R(1, 10)), False), (M(v)[1:] + '%', False)]
    elif kd == 'pct':
        v = R(v); g_ = G(v)
        out += [(f'{g_}%', True), (f'{g_} %', True), (f'{g_} percent', True), (f'{g_} per cent', True), (g_, True), (G(v / 100), False), (f'{G(v / 100)}%', False), (f'{G(v + 1)}%', False)]
    elif kd == 'temp':
        v = R(v); g_ = G(v)
        out += [(f'{g_} °C', True), (f'{g_}°C', True), (g_, True), (f'{g_} degrees', True), (f'{G(v + 1)} °C', False)]
        if v < 0:
            p_ = G(-v); out += [(f'-{p_}', True), (f'–{p_}', True), (f'-{p_} °C', True), (f'negative {p_}', True), (f'minus {p_}', True), (f'{p_} °C', False), (p_, False)]
    elif kd == 'word':
        out += [(z, True) for z in [e['val']] + e['accept']] + [(z, False) for z in e['wrong']]
    elif kd == 'frac':
        v = R(v); out += [(F(v), True), (F(v).replace('/', ' / '), True), (F(v + R(1, v.q)), False), (f'{F(v)}%', False)] + [(z, True) for z in e['accept']]
    elif kd == 'mixed':
        v = R(v); out += [(MX(v), True), (MX(v).replace(' ', ' and ', 1), True), (F(v), False), (MX(v + 1), False)]
    elif kd == 'angle':
        v = R(v); g_ = G(v)
        out += [(f'{g_}°', True), (g_, True), (f'{g_} °', True), (f'{g_} degrees', True), (f'{g_} deg', True), (f'{G(v + 1)}°', False), (f'{g_}%', False)]
    elif kd == 'coord':
        x_, y_ = v; h_ = lambda z: str(z).replace('−', '-') if z >= 0 else f'-{G(-z)}'
        out += [(f'({G(x_)}, {G(y_)})', True), (f'({h_(x_)},{h_(y_)})', True), (f'{h_(x_)}, {h_(y_)}', True), (f'({h_(x_)} , {h_(y_)})', True),
                (f'({G(x_)}, {G(y_ + 1)})', False), (G(x_), False)]
        if x_ != y_: out += [(f'({G(y_)}, {G(x_)})', False), (f'{h_(y_)}, {h_(x_)}', False)]
        if x_ < 0 or y_ < 0: out += [(f'({G(x_).replace("−", "–")}, {G(y_).replace("−", "–")})', True), (f'({G(abs(x_))}, {G(abs(y_))})', False)]
    elif kd == 'meas':
        v = R(v); u = e['u']; g_ = G(v); w_ = MEAS_W[u][0 if v == 1 else 1]; ou = OTHER_U[u]
        out += [(f'{g_} {u}', True), (f'{g_}{u}', True), (f'{g_}{u.lower()}', True), (g_, True), (f'{g_} {w_}', True), (f'{G(v + 1)} {u}', False), (f'{g_} {ou}', False)]
        if 0 < v < 1: out += [(g_[1:], True), (f'{g_[1:]} {u}', True)]
    return out

def unit_lines(text):
    return {int(m_.group(1)): m_.group(0).rstrip(',') for m_ in re.finditer(r'^    \{"id":(\d+),.*$', text, re.M)}
BASE_REF = os.environ.get('S3_BASE_REF') or 'origin/main'
def git_show(ref, rel):
    try: return subprocess.run(['git', 'show', f'{ref}:{rel}'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout or ''
    except Exception: return ''
BASE_S3 = git_show(BASE_REF, 'content/s3.js')
def ids_of(text):
    """Every question ID of a content/s3.js text."""
    out = []
    for ln in unit_lines(text).values():
        out += [old_qid(x_['q'], x_.get('idq')) for x_ in json.loads(ln)['questionPool']]
    return out
def stable(ids, base_text):
    """Every ID of the base content is still here (no s3 question has been replaced yet)."""
    old = ids_of(base_text) if base_text else []
    return old, [i_ for i_ in old if i_ not in set(ids)]

FIG_TYPES = {'numberline', 'squares', 'fraction', 'grid', 'angpoint', 'rectilinear', 'ruler', 'polygon', 'gridmap'}
def ans_text(e):
    if e['kind'] == 'mc':
        t_ = next(o['text'] for o in e['opts'] if o['why'] is None)
        return re.sub(r'\s*(°C|°|%|' + '|'.join(MEAS_W) + r')$', '', t_.lstrip('$'))
    v = e['val']
    if e['kind'] == 'word': return str(v)
    if e['kind'] == 'coord': return f'({G(v[0])}, {G(v[1])})'
    if e['kind'] == 'frac': return F(v)
    if e['kind'] == 'mixed': return MX(v)
    return G(R(v))

def run_checks(bank, units, content_text, html_text, doc_text, base_text=None):
    res = []
    def chk(name, okv, detail=''): res.append((name, bool(okv), detail))
    base_text = BASE_S3 if base_text is None else base_text
    by = {}
    for e in bank: by.setdefault(e['unit'], {}).setdefault(e['s'], []).append(e)
    chk(f'counts: {N_UNITS} units × (8 L1 + 8 L2 + 6 L3) = {N_Q} questions', len(bank) == N_Q and len(units) == N_UNITS and all(len(by.get(u['id'], {}).get(l_, [])) == c_ for u in units for l_, c_ in LEVELS.items()),
        json.dumps({u['id']: {l_: len(by.get(u['id'], {}).get(l_, [])) for l_ in LEVELS} for u in units}))
    chk(f'units: units 1–{BUILT[-1]} in order, with the content map\'s titles, outcomes, strands and parts; year from the part (A Year 5, B Year 6, A/B Years 5–6); 24 units in the spec',
        len(UNITS_SPEC) == 24 and [(u['id'], u['num'], u['title'], u['outcome'], u['strand'], u['part'], u['year']) for u in units]
        == [(i_, f'Unit {i_}', *UNITS_SPEC[i_ - 1][:3], UNITS_SPEC[i_ - 1][3], YEAR_OF[UNITS_SPEC[i_ - 1][3]]) for i_ in BUILT])
    typed = [e for e in bank if e['kind'] != 'mc']; mcs = [e for e in bank if e['kind'] == 'mc']; ids = [qid(e) for e in bank]
    bad = [f"{e['unit']} {e['s']} {e['q'][:40]}: {z}" for e in typed for z in [e['a']] + e['alts'] if not same_value(e, z)]
    chk('sympy: every typed answer and alt parses back to the computed value', not bad, '; '.join(bad[:5]))
    rbad = [qid(e) for e in typed if re.match(r'Round', e['q']) and (e.get('unrounded') is None or any(same_value(dict(e, val=e['unrounded']), z) for z in [e['a']] + e['alts']))]
    chk('rounding: every rounding question has its unrounded value as a wrong form, and no alt is the unrounded value', not rbad, '; '.join(rbad[:4]))
    pbad = [qid(e) for e in typed if e['kind'] == 'pct' and 'as a percentage' not in e['q']]
    chk('percentages: every percentage answer\'s question says "as a percentage" (so the bare number is an alt)', not pbad, '; '.join(pbad[:4]))
    chk('levels: every L3 question is multiple choice and no L1 or L2 question is', all((e['kind'] == 'mc') == (e['s'] == 'L3') for e in bank))
    mbad = []
    for e in mcs:
        if len(e['mc']) != 5 or len(set(e['mc'])) != 5: mbad.append(f"{qid(e)} not 5 different options")
        if e['a'] not in 'ABCDE' or len(e['a']) != 1: mbad.append(f"{qid(e)} key {e['a']}")
        hits = [L_ for L_, o in zip('ABCDE', e['opts']) if o['v'] == e['val']]
        if hits != [e['a']]: mbad.append(f"{qid(e)} the computed answer is option(s) {hits}, key {e['a']}")
        if any(not o['why'] for o in e['opts'] if o['v'] != e['val']): mbad.append(f"{qid(e)} a wrong option without its mistake")
        if not all(opt_value_ok(e, o) for o in e['opts']): mbad.append(f"{qid(e)} an option text is not its value")
    chk('multiple choice: 5 different options, a key A–E, exactly one option equal to the computed answer (the key), every wrong option from a named mistake', not mbad, '; '.join(mbad[:5]))
    kof = lambda es: {L_: sum(1 for e in es if e['a'] == L_) for L_ in 'ABCDE'}
    k18, k916, keys = kof([e for e in mcs if e['unit'] <= 8]), kof([e for e in mcs if 9 <= e['unit'] <= 16]), kof(mcs)
    sk = lambda d: ', '.join(f'{k_} {v_}' for k_, v_ in d.items())
    chk(f'key spread: each of A–E is the key {KEY_MIN} to {KEY_MAX} times across the 48 L3 questions of units 9–16 ({sk(k916)}), and of units 1–8 ({sk(k18)})',
        sum(k916.values()) == 48 and sum(k18.values()) == 48 and all(KEY_MIN <= v_ <= KEY_MAX for d in (k18, k916) for v_ in d.values()), json.dumps([k18, k916]))
    chk(f'key spread: each of A–E is the key {KEY_ALL[0]} to {KEY_ALL[1]} times across all {len(mcs)} L3 questions ({sk(keys)})',
        len(mcs) == 6 * N_UNITS and all(KEY_ALL[0] <= v_ <= KEY_ALL[1] for v_ in keys.values()), json.dumps(keys))
    chk('every question has a hint; every multiple-choice hint names the right option and says why', all(str(e['h']).strip() for e in bank)
        and all(f"answer is {e['a']}:" in hint(e) for e in mcs), '; '.join(e['q'][:40] for e in bank if not str(e['h']).strip()))
    chk(f'strategy tags: every question has one from the {len(STRATEGIES)} tags (the s2 list and the map\'s {", ".join(NEW_TAGS)})', all(e['strategy'] in STRATEGIES for e in bank),
        '; '.join(f"{qid(e)} {e['strategy']}" for e in bank if e['strategy'] not in STRATEGIES))
    chk('Summary cards: 3 or 4 per unit, each with the idea, a worked example and a common mistake',
        all(3 <= len(u['concepts']) <= 4 and all('<p>' in c_['detail'] and 'class="worked"' in c_['detail'] and re.search(r'class="tip">[^<]{10,}', c_['detail']) for c_ in u['concepts']) for u in units))
    y9 = set(i_['id'] for i_ in json.load(open(os.path.join(HERE, 'ids-y9.json'), encoding='utf-8')).get('ids', []))
    chk('IDs: unique, "s3-" + hash("s3|" + text), none is a Year 9 ID', len(set(ids)) == len(ids) and all(i.startswith('s3-') for i in ids) and not (set(ids) & y9),
        f'{len(set(ids))} unique of {len(ids)}')
    bl, nl_ = unit_lines(base_text or ''), unit_lines(content_js(units))
    ch18 = [i_ for i_ in range(1, 9) if bl and nl_.get(i_) != bl.get(i_)]
    chk(f'units 1–8 unchanged: every question, answer, alt, option, key, hint, figure and Summary card of units 1–8 is byte-identical to {BASE_REF}\'s content/s3.js'
        + ('' if bl else f' ({BASE_REF} has no content/s3.js yet: skipped)'), not ch18, f'changed units: {ch18}')
    old, gone = stable(ids, base_text)
    chk(f'IDs: every s3 ID in {BASE_REF}\'s content/s3.js ({len(old)}) is still here' + ('' if base_text else f' ({BASE_REF} has no content/s3.js yet: skipped)'), not gone, f'gone: {gone[:4]}')
    nbad = [f"{qid(e)}: {m_}" for e in bank for txt in [e['q'], hint(e), e['a']] + (e['mc'] or []) for m_ in re.findall(r'(?<![\d.])\d{4,}(?![\d])', txt)]
    nbad += [f"{qid(e)}: {m_}" for e in bank for txt in [e['q'], hint(e)] + (e['mc'] or []) for m_ in re.findall(r'\d{1,3}(?:[ ,]\d{3})+(?!\d)', txt)]
    ctx = [c_['summary'] + ' ' + c_['detail'] + ' ' + c_['title'] for u in units for c_ in u['concepts']]
    nbad += [f"card: {m_}" for t_ in ctx for m_ in re.findall(r'(?<![\d.])\d{4,}(?![\d])|\d{1,3}(?:[ ,]\d{3})+(?!\d)', t_)]
    chk('numbers: every number of 4 or more digits is written with a narrow no-break space (36 450) in questions, hints, answers, options and Summary cards', not nbad, '; '.join(nbad[:5]))
    wb = [qid(e) for e in bank if US_SPELL.search(e['q'] + ' ' + hint(e)) or 'NESA' in e['q']]
    used = {w_ for e in bank for w_ in re.findall(r"\b([A-Z][a-z]*)(?:'s)?\b", e['q'])}
    names = sorted(used & NAMES); odd = sorted(w_ for w_ in used if w_ not in NAMES and w_ not in COMMON_WORDS)
    chk(f'wording: Australian spelling, no NESA wording, first names only from the made-up list ({len(names)} used)', not wb and not odd, f'{wb} unknown capitalised words: {odd}')
    fbad = []
    for e in bank:
        f = e['fig']
        if not f: continue
        if f['t'] not in FIG_TYPES or f.get('need') not in ('R', 'H'): fbad.append(f"{qid(e)} type {f['t']} {f.get('need')}")
        if f['t'] == 'numberline' and not isinstance(e['val'], (str, bool, tuple)):
            lo, hi, st_ = R(str(f['from'])), R(str(f['to'])), R(str(f['step'])); n_ = int((hi - lo) / st_) + 1; ev = f.get('every', 1)
            shown = [lo + st_ * i_ for i_ in range(n_) if i_ % ev == 0 and float(lo + st_ * i_) not in [float(z) for z in f.get('ask', []) + f.get('hide', [])]]
            if R(e['val']) in shown or any(p_['l'] == ans_text(e) for p_ in f.get('pts', [])): fbad.append(f"{qid(e)} the answer {ans_text(e)} is printed on the line")
        if f['t'] == 'grid':   # Phase 3b-2 (owner decision): a numbered "Use the grid" figure, REQUIRED; points labelled with their letter only
            if not (f.get('read') and f.get('need') == 'R' and 'Use the grid' in e['q']): fbad.append(f"{qid(e)} a grid that is not a REQUIRED \"Use the grid\" figure")
            fbad += [f"{qid(e)} point {p_['n']} labelled {p_.get('l')!r}" for p_ in f['pts'] if p_.get('l') != p_['n'] or not re.fullmatch(r'[A-Z]', p_['n'])]
        if f['t'] == 'angpoint':   # drawn to scale; a given angle labelled with its size (within 1°); the unknown with a letter or "?"
            rays = f['rays']; n_ = len(rays)
            for i_, l_ in enumerate(f.get('labels', [])):
                if l_ is None: continue
                size = (rays[(i_ + 1) % n_] - rays[i_]) % 360 or 360
                m_ = re.fullmatch(r'(\d+)°', l_)
                if m_ and abs(int(m_.group(1)) - size) > 1: fbad.append(f"{qid(e)} angle {i_} labelled {l_} but drawn {size}°")
                if not m_ and not re.fullmatch(r'[a-z]|\?', l_): fbad.append(f"{qid(e)} label {l_!r} is not a size, a letter or ?")
                if m_ and (e['kind'] == 'angle' or e.get('fmt') == '°') and R(m_.group(1)) == R(e['val']): fbad.append(f"{qid(e)} the answer {l_} is a label in the figure")
            if not any(l_ and re.fullmatch(r'[a-z]|\?', l_) for l_ in f.get('labels', [])): fbad.append(f"{qid(e)} no unknown angle (letter or ?)")
    chk(f'figures: existing types only ({", ".join(sorted(FIG_TYPES))}), R or H, the answer never printed in the figure; every grid a REQUIRED "Use the grid" figure with letter-only point labels; every angle drawn to scale (1°), given sizes labelled, the unknown a letter or "?"', not fbad, '; '.join(fbad[:5]))
    payload = json.dumps([dict(item(e), id=qid(e), unit=e['unit'], w=e['w'], alts=e['alts']) for e in bank], ensure_ascii=False)
    pr_ = subprocess.run(['node', '-e', NODE_MARK, MARK_HTML[0]], input=payload, capture_output=True, text=True, encoding='utf-8')
    try: mk = json.loads(pr_.stdout)
    except Exception: mk = None
    if mk is None:
        chk('marking: every typed answer and alt accepted, every typical wrong answer rejected', False, (pr_.stderr or '')[-300:])
        chk("cross-check: within each unit and level no question accepts another question's answer", False)
    else:
        acc = [f"{e['q'][:40]}: {z}" for e, r_ in zip(bank, mk['out']) if e['kind'] != 'mc' for z, okv in zip([e['a']] + e['alts'], [r_['a']] + r_['alts']) if not okv]
        rej = [f"{e['q'][:40]}: {z}" for e, r_ in zip(bank, mk['out']) for z, okv in zip(e['w'], r_['w']) if okv]
        mcr = [qid(e) for e, r_ in zip(bank, mk['out']) if e['kind'] == 'mc' and r_['a']]
        chk('marking: every typed answer and alt accepted, every typical wrong answer rejected (with "<answer>%" on every typed number but a percentage), no typed text accepted for a multiple-choice question',
            not acc and not rej and not mcr, f"{sum(len(e['w']) for e in bank)} wrong forms; not accepted: {acc[:4]}; not rejected: {rej[:4]}; mc: {mcr[:3]}")
        chk("cross-check: within each unit and level no question accepts another question's answer", not mk['col'], f"{len(mk['col'])} collisions: {mk['col'][:4]}")
    rows = [(e, f_, want) for e in bank for f_, want in student_forms(e)]
    pf_ = subprocess.run(['node', '-e', NODE_FORMS, MARK_HTML[0]], input=json.dumps([{'f': f_, 'q': dict(item(e), id=qid(e))} for e, f_, _ in rows], ensure_ascii=False),
                         capture_output=True, text=True, encoding='utf-8')
    try: got = json.loads(pf_.stdout)
    except Exception: got = None
    sbad = [] if got is None else [f"{qid(e)} {e['q'][:25]}: {f_!r} -> {g_}" for (e, f_, want), g_ in zip(rows, got) if (g_ == 'right') != want]
    chk(f'student forms: {len(rows)} typed forms marked as expected (4307, 4 307, 4,307; −5, -5, –5, negative 5, minus 5 and 5 wrong; 0.5, .5, 0.50; 25%, 25 percent, 25 per cent, 25, and 0.25 or 0.25% wrong; $5.75, 5.75; rounded only; "<answer>%" wrong)',
        got is not None and not sbad, f"{sbad[:4]} {(pf_.stderr or '')[-200:] if got is None else ''}")
    pm_ = subprocess.run(['node', '-e', NODE_MC, MARK_HTML[0]], input=json.dumps([dict(item(e), id=qid(e)) for e in bank], ensure_ascii=False), capture_output=True, text=True, encoding='utf-8')
    try: gm = json.loads(pm_.stdout)
    except Exception: gm = None
    gbad = ['node failed: ' + (pm_.stderr or '')[-200:]] if gm is None else []
    if gm is not None:
        for e, g_ in zip(bank, gm):
            if e['fig']:
                ans = ans_text(e)
                if not g_['fig']['ok']: gbad.append(f"{qid(e)} figure not drawn")
                elif ans and not (e['fig']['t'] == 'grid' and ans in [p_['n'] for p_ in e['fig']['pts']]) and re.search(r'(?<![\w.−-])' + re.escape(ans.lstrip('−')) + r'(?![\w/.])', re.sub(r'\b(ray|vertex|side) \d+|with \d+ sides', 'x', g_['fig']['alt']), re.I) and ans.lstrip('−') not in re.sub(r'[^0-9.−\s]', ' ', e['q']).split():
                    gbad.append(f"{qid(e)} alt text gives {ans}: {g_['fig']['alt']}")
    chk('figures: every figure is drawn by renderFig, and the answer is not in its alt text', not gbad, '; '.join(gbad[:4]))
    s2s4 = [rel for rel in ('content/s2.js', 'content/s4.js', 'docs/s2-questions-review.md', 'docs/s4-questions-review.md')
            if open(os.path.join(ROOT, rel), encoding='utf-8', newline='').read() != git_show(BASE_REF, rel)]
    chk(f's2 and s4 unchanged: content/s2.js, content/s4.js and their review lists are byte-identical to {BASE_REF}', not s2s4, ', '.join(s2s4))
    chk('content/s3.js equals the --write output', content_text == content_js(units))
    mm = S3_RE.search(html_text)
    chk('index.html: the s3 version in COURSES = sha256(content/s3.js)[:10]', bool(mm) and mm.group(2) == version_of(content_text), mm.group(2) if mm else 'no s3 entry')
    chk('docs/s3-questions-review.md: the generated part is up to date', MARKER in doc_text and doc_text.split(MARKER, 1)[1] == review_part().split(MARKER, 1)[1])
    return res

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if '--write' in sys.argv:
        pre = run_checks(BANK, UNITS, content_js(), open(HTML, encoding='utf-8').read(), '')
        bad = [r_ for r_ in pre if not r_[1] and not r_[0].startswith(('content/', 'index.html', 'docs/'))]
        for r_ in bad: print('FAIL', r_[0], r_[2])
        if bad: sys.exit('not written: fix the problems first')
        text = content_js(); os.makedirs(os.path.dirname(CONTENT), exist_ok=True)
        open(CONTENT, 'w', encoding='utf-8', newline='\n').write(text)
        h_ = open(HTML, encoding='utf-8', newline='').read(); new, k_ = S3_RE.subn(lambda m_: m_.group(1) + version_of(text) + m_.group(3), h_, count=1)
        if k_ != 1: sys.exit('index.html has no s3 COURSES entry with a version')
        open(HTML, 'w', encoding='utf-8', newline='').write(new)
        old = open(DOC, encoding='utf-8').read() if os.path.exists(DOC) else '# Stage 3 questions — review list\n\n'
        open(DOC, 'w', encoding='utf-8', newline='\n').write(old.split(MARKER, 1)[0] + review_part())
        print(f'wrote content/s3.js ({len(BANK)} questions, version {version_of(text)}), the s3 version in index.html and {os.path.relpath(DOC, ROOT)}')
        sys.exit(0)
    src_html = sys.argv[1] if len(sys.argv) > 1 else HTML
    MARK_HTML[0] = src_html
    html_text = open(src_html, encoding='utf-8').read()
    if not re.search(r"\{id:'s3',", html_text):  # --live tests main before Phase 3b-1
        print('PASS this index.html has no s3 course yet (main before Phase 3b-1): nothing to check'); print('RESULT 1/1'); sys.exit(0)
    content_text = open(CONTENT, encoding='utf-8').read() if os.path.exists(CONTENT) else ''
    doc_text = open(DOC, encoding='utf-8').read() if os.path.exists(DOC) else ''
    results = run_checks(BANK, UNITS, content_text, html_text, doc_text)
    for name, okv, detail in results: print(('PASS ' if okv else 'FAIL ') + name + ('' if okv or not detail else f'  ({detail})'))
    if not BASE_S3: print(f'NOTE {BASE_REF} has no content/s3.js yet: the ID-stability check against it is skipped (its deliberate fault runs against a synthetic main)')
    def faulty(mut, html_path=None, base_text=None):
        B = copy.deepcopy(BANK); U = copy.deepcopy(UNITS)
        for u in U: u['questionPool'] = [e for e in B if e['unit'] == u['id']]
        ct = mut(B, U)
        if html_path: MARK_HTML[0] = html_path
        try: return {r_[0]: r_[1] for r_ in run_checks(B, U, ct if ct is not None else content_text, html_text, doc_text, base_text=base_text)}
        finally: MARK_HTML[0] = src_html
    def wrong_answer(B, U): e = next(z for z in B if z['kind'] == 'num'); e['a'] = G(R(e['val']) + 1)
    def missing_hint(B, U): B[5]['h'] = ''; B[5].pop('h_full', None)
    def level_count(B, U): e = next(z for z in B if z['s'] == 'L1'); B.remove(e); [u['questionPool'].remove(e) for u in U if e in u['questionPool']]
    def wrong_key(B, U): e = next(z for z in B if z['kind'] == 'mc'); e['a'] = 'B' if e['a'] != 'B' else 'C'; e['h_full'] = e['h'] + f".\nSo the answer is {e['a']}: x."
    def stale_version(B, U): return content_text + '// changed\n'
    def equal_options(B, U): e = next(z for z in B if z['kind'] == 'mc'); i_ = 0 if e['a'] != 'A' else 1; e['mc'][i_ + 1 if i_ + 1 != 'ABCDE'.index(e['a']) else i_ + 2] = e['mc'][i_]
    def key_spread(B, U):
        for e in B:
            if e['kind'] == 'mc' and e['a'] != 'A':
                k_ = 'ABCDE'.index(e['a']); e['opts'][0], e['opts'][k_] = e['opts'][k_], e['opts'][0]; e['mc'] = [o['text'] for o in e['opts']]; e['a'] = 'A'
                e['h_full'] = e['h'] + f".\nSo the answer is A: {e['opts'][0]['text']}."
    def ungrouped(B, U): e = next(z for z in B if TS in z['q']); e['q'] = e['q'].replace(TS, '', 1)
    def drawn_answer(B, U): e = next(z for z in B if z['fig'] and z['fig']['t'] == 'numberline' and z['fig'].get('ask')); e['fig'] = dict(e['fig'], every=1); e['fig'].pop('ask')
    def unrounded_alt(B, U): e = next(z for z in B if z.get('unrounded') is not None); e['alts'] = e['alts'] + [G(e['unrounded'])]
    def pct_phrase(B, U): e = next(z for z in B if z['kind'] == 'pct'); e['q'] = e['q'].replace('as a percentage', 'in per cent')
    def angle_size(B, U):   # the unknown angle of a unit 15 figure labelled with its size
        e = next(z for z in B if z['unit'] == 15 and z['fig'] and z['fig']['t'] == 'angpoint' and z['kind'] == 'angle')
        e['fig'] = copy.deepcopy(e['fig']); i_ = next(k_ for k_, l_ in enumerate(e['fig']['labels']) if l_ and re.fullmatch(r'[a-z]', l_))
        e['fig']['labels'][i_] = f"{G(R(e['val']))}°"
    def grid_coords(B, U):  # a grid point labelled with its coordinates
        e = next(z for z in B if z['fig'] and z['fig']['t'] == 'grid'); e['fig'] = copy.deepcopy(e['fig'])
        p_ = e['fig']['pts'][0]; p_['l'] = f"{p_['n']}({G(p_['at'][0])}, {G(p_['at'][1])})"
    def unit18_changed(B, U): e = next(z for z in B if z['unit'] == 2 and z['kind'] != 'mc'); e['h'] = e['h'] + ' (changed)'
    names = [r_[0] for r_ in results]
    pick = lambda pre_: next(n_ for n_ in names if n_.startswith(pre_))
    FAULTS = [('a wrong answer', wrong_answer, pick('sympy:')), ('a missing hint', missing_hint, pick('every question has a hint')),
              ('a wrong level count', level_count, pick('counts:')), ('a wrong multiple-choice key', wrong_key, pick('multiple choice:')),
              ('a stale version', stale_version, pick('index.html: the s3 version')), ('two equal options', equal_options, pick('multiple choice:')),
              ('every key moved to A', key_spread, pick('key spread')), ('a 4-digit number without its narrow space', ungrouped, pick('numbers:')),
              ('the answer printed on a number line', drawn_answer, pick('figures: existing types')),
              ('the unrounded value as an alt of a rounding question', unrounded_alt, pick('rounding:')),
              ('a percentage question without "as a percentage"', pct_phrase, pick('percentages:')),
              ('a unit 15 figure that labels the unknown angle with its size', angle_size, pick('figures: existing types')),
              ('a grid figure that labels a point with its coordinates', grid_coords, pick('figures: existing types'))]
    fres = []
    for name, mut, expect in FAULTS:
        got = faulty(mut); stem = expect.split(' (')[0]
        okv = [v_ for k_, v_ in got.items() if k_.split(' (')[0] == stem] == [False]
        fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught ("{expect[:70]}" fails)')
    # a changed unit 1-8 question, against a synthetic main (this content): exactly the "units 1-8 unchanged" check fails
    got = faulty(unit18_changed, base_text=content_text); stem = pick('units 1–8 unchanged').split(' (')[0]
    okv = bool(content_text) and [v_ for k_, v_ in got.items() if k_.split(' (')[0] == stem] == [False]
    fres.append(okv); print(('PASS ' if okv else 'FAIL ') + 'deliberate fault (a changed unit 1–8 hint): caught by "units 1–8 unchanged" (against a synthetic main: this content)')
    # ID stability against a synthetic main: this branch's own content as the base (so the check passes), then one question
    # reworded without idq (so exactly its old ID is gone). It works whether or not the base ref has content/s3.js.
    _, gone0 = stable([qid(e) for e in BANK], content_text)
    B2 = copy.deepcopy(BANK); e2 = next(e for e in B2 if e['q'] == 'Write 7 thousandths as a decimal.'); e2['q'] = 'Write seven thousandths as a decimal.'
    _, gone1 = stable([qid(e) for e in B2], content_text)
    okv = bool(content_text) and not gone0 and gone1 == [qid(next(e for e in BANK if e['q'] == 'Write 7 thousandths as a decimal.'))]
    fres.append(okv); print(('PASS ' if okv else 'FAIL ') + 'deliberate fault (a reworded question without idq): against a synthetic main (this content) the ID-stability check passes as it is and reports exactly the one changed ID')
    # the s3 "%" rule: a page without strictPercent accepts "0.25%" for 0.25, so the marking check fails
    nopct = os.path.join(ROOT, 'tests', 'output', 's3-nopct.html')
    os.makedirs(os.path.dirname(nopct), exist_ok=True)
    open(nopct, 'w', encoding='utf-8', newline='').write(html_text.replace("strictPercent:true,", ""))
    got = faulty(lambda B, U: None, html_path=nopct)
    stem = pick('marking:').split(' (')[0]
    okv = "strictPercent:true," in html_text and [v_ for k_, v_ in got.items() if k_.split(' (')[0] == stem] == [False]
    fres.append(okv); print(('PASS ' if okv else 'FAIL ') + 'deliberate fault (the s3 entry without strictPercent): caught ("marking: …" fails: "<answer>%" would be right)')
    passed = sum(1 for r_ in results if r_[1]) + sum(fres); total = len(results) + len(fres)
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
