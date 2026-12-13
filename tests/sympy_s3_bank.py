"""Stage 3 (Years 5-6) course bank: the only source of the s3 content (docs/courses-design.md Part 4).

Phase 3b-1: units 1-8 (Number and algebra: numbers of any size, integers, decimals to thousandths, percentages, adding
and subtracting, decimals in problems, factors, multiples and primes, multiplying and dividing). All 24 Stage 3 units of
the content map are in UNITS_SPEC so their numbers never change (3b-2: units 9-16, 3b-3: units 17-24).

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
changed question on main (ID stability, against a synthetic main), and a page without the s3 "%" rule.
Every check passes with the base ref (S3_BASE_REF, else origin/main) before and after the merge.
"""
import copy, json, os, re, subprocess, sys
from itertools import permutations
from sympy import Rational, Integer, isprime, divisors, ilcm
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sympy_s4_bank import hash_id, NODE_MARK, NODE_FORMS, version_of        # shared s4 helpers (unchanged)
import sympy_s2_bank as S2                                                  # shared s2 helpers (unchanged)
from sympy_s2_bank import G, plain, M, F, MX, frac_words, NUM_WORD, TS, NL, SQ, FR, place_keys, parse_num, parse_any, esc_md, US_SPELL, NODE_MC

ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 's3.js')
DOC = os.path.join(ROOT, 'docs', 's3-questions-review.md')
R = Rational
# Strategy tags: the s2 list, and the content map's Stage 3 unit strategies that are not in it (Phase 3b-1: units 7, 8)
STRATEGIES = S2.STRATEGIES + ['Lowest common multiple', 'Simplify before calculating']
NEW_TAGS = ['Lowest common multiple', 'Simplify before calculating']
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
BUILT = list(range(1, 9))   # the units with content: 1-8 (Phase 3b-1)
PHASE_OF = lambda i: '3b-1' if i <= 8 else '3b-2' if i <= 16 else '3b-3'
N_UNITS = len(BUILT); N_Q = N_UNITS * sum(LEVELS.values())
KEY_MIN, KEY_MAX = 5, 14    # each letter is the key 5 to 14 times across the 48 L3 questions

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
    amount in the unit u the question names: m, km, cm, mm, kg, g, L, mL or s). noun: (singular, plural) of the thing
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

def opt_text(v, fmt):
    if isinstance(v, str): return v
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
    if kd == 'mixed':
        return MX(v), []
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

# ============================================================================ key placement
KEYS = place_keys(BANK)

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
        if kd == 'mixed': return parse_any(s) == R(e['val'])
        if kd == 'pct': return parse_num(re.sub(r'\s*(%|percent|per cent)$', '', s)) == R(e['val'])
        if kd == 'temp': return parse_signed(re.sub(r'\s*(°C|degrees Celsius|degrees)$', '', s)) == R(e['val'])
        if kd == 'meas':
            t = re.sub(rf'\s*(?:{MEAS_RX[e["u"]]})$', '', s.replace(TS, ''), flags=re.I)
            return parse_num(t) == R(e['val'])
        for nn in sorted(e.get('noun') or (), key=len, reverse=True):
            if s.endswith(' ' + nn): s = s[:-len(nn) - 1]; break
        return parse_signed(s) == R(e['val'])
    except Exception:
        return False

def opt_value_ok(e, o):
    """An option's text parsed back equals its computed value (numbers, money, percentages, measures)."""
    if not e['numeric']: return True
    try:
        t = re.sub(r'\s*(°C|%|' + '|'.join(MEAS_W) + r')$', '', o['text'])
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
           'L3 keys: ' + ', '.join(f'{L_} {n_}' for L_, n_ in keys.items()) + '.', '']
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
                'Simplify', 'Their', 'Together', 'When', 'Where'}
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

FIG_TYPES = {'numberline', 'squares', 'fraction'}
def ans_text(e):
    if e['kind'] == 'mc':
        t_ = next(o['text'] for o in e['opts'] if o['why'] is None)
        return re.sub(r'\s*(°C|%|' + '|'.join(MEAS_W) + r')$', '', t_.lstrip('$'))
    v = e['val']
    if e['kind'] == 'word': return str(v)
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
    keys = {L_: sum(1 for e in mcs if e['a'] == L_) for L_ in 'ABCDE'}
    chk(f'key spread: each of A–E is the key {KEY_MIN} to {KEY_MAX} times across the {len(mcs)} L3 questions ({", ".join(f"{k_} {v_}" for k_, v_ in keys.items())})',
        len(mcs) == 6 * N_UNITS and all(KEY_MIN <= v_ <= KEY_MAX for v_ in keys.values()), json.dumps(keys))
    chk('every question has a hint; every multiple-choice hint names the right option and says why', all(str(e['h']).strip() for e in bank)
        and all(f"answer is {e['a']}:" in hint(e) for e in mcs), '; '.join(e['q'][:40] for e in bank if not str(e['h']).strip()))
    chk(f'strategy tags: every question has one from the {len(STRATEGIES)} tags (the s2 list and the map\'s {", ".join(NEW_TAGS)})', all(e['strategy'] in STRATEGIES for e in bank),
        '; '.join(f"{qid(e)} {e['strategy']}" for e in bank if e['strategy'] not in STRATEGIES))
    chk('Summary cards: 3 or 4 per unit, each with the idea, a worked example and a common mistake',
        all(3 <= len(u['concepts']) <= 4 and all('<p>' in c_['detail'] and 'class="worked"' in c_['detail'] and re.search(r'class="tip">[^<]{10,}', c_['detail']) for c_ in u['concepts']) for u in units))
    y9 = set(i_['id'] for i_ in json.load(open(os.path.join(HERE, 'ids-y9.json'), encoding='utf-8')).get('ids', []))
    chk('IDs: unique, "s3-" + hash("s3|" + text), none is a Year 9 ID', len(set(ids)) == len(ids) and all(i.startswith('s3-') for i in ids) and not (set(ids) & y9),
        f'{len(set(ids))} unique of {len(ids)}')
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
    chk(f'figures: existing types only ({", ".join(sorted(FIG_TYPES))}), R or H, the answer never printed in the figure', not fbad, '; '.join(fbad[:5]))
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
                elif ans and re.search(r'(?<![\w.−-])' + re.escape(ans.lstrip('−')) + r'(?![\w/.])', g_['fig']['alt'], re.I) and ans.lstrip('−') not in re.sub(r'[^0-9.−\s]', ' ', e['q']).split():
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
    names = [r_[0] for r_ in results]
    pick = lambda pre_: next(n_ for n_ in names if n_.startswith(pre_))
    FAULTS = [('a wrong answer', wrong_answer, pick('sympy:')), ('a missing hint', missing_hint, pick('every question has a hint')),
              ('a wrong level count', level_count, pick('counts:')), ('a wrong multiple-choice key', wrong_key, pick('multiple choice:')),
              ('a stale version', stale_version, pick('index.html: the s3 version')), ('two equal options', equal_options, pick('multiple choice:')),
              ('every key moved to A', key_spread, pick('key spread')), ('a 4-digit number without its narrow space', ungrouped, pick('numbers:')),
              ('the answer printed on a number line', drawn_answer, pick('figures: existing types')),
              ('the unrounded value as an alt of a rounding question', unrounded_alt, pick('rounding:')),
              ('a percentage question without "as a percentage"', pct_phrase, pick('percentages:'))]
    fres = []
    for name, mut, expect in FAULTS:
        got = faulty(mut); stem = expect.split(' (')[0]
        okv = [v_ for k_, v_ in got.items() if k_.split(' (')[0] == stem] == [False]
        fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught ("{expect[:70]}" fails)')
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
