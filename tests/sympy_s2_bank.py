"""Stage 2 (Years 3-4) course bank: the only source of the s2 content (docs/courses-design.md section 3).

Phase 3a-1: units 1-8 (Number and algebra: place value, additive and multiplicative relations). Phase 3a-2: units 9-16
(fractions, then Measurement and space: length, grid maps, angles, shapes, moving shapes, area). All 23 units are in
UNITS_SPEC so their numbers never change; units 17-23 come in Phase 3a-3. Units 1-8 are unchanged by 3a-2: their keys are
placed first, on their own, exactly as in 3a-1 (place_keys), and a check compares them with origin/main's content/s2.js.

Each unit has 8 L1 (school level), 8 L2 (two steps) and 6 L3 (OC level) questions, and 3 or 4 Summary cards. Every
question is written here with its numbers as Python values; its answer is computed from those numbers with sympy, and
the answer and every alternative form are made from that value by the formatters below, never typed by hand. Each
answer and alt is then parsed back and compared with the computed value. Every L3 question is multiple choice: 5
options, each wrong option computed from a real mistake (its reason is listed in docs/s2-questions-review.md), exactly
one option equal to the computed answer, and the right letter spread over A-E.

Usage (from the repo root or tests/):
  python tests/sympy_s2_bank.py            check everything (see run_checks); content/s2.js, the s2 version in
                                           index.html and the generated part of docs/s2-questions-review.md must be
                                           up to date
  python tests/sympy_s2_bank.py --write    write content/s2.js, the s2 version in index.html and the review doc
Deliberate faults (always run in check mode): a wrong answer, a missing hint, a wrong level count, a wrong multiple-
choice key, a stale version, two equal options, a bad key spread, an ungrouped 5-digit number, a changed unit 1-8 question,
the answer drawn in a figure.
"""
import hashlib, json, os, re, subprocess, sys
from sympy import Rational, Integer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sympy_s4_bank import hash_id, NODE_MARK, NODE_FORMS, version_of  # shared s4 helpers (sympy_s4_bank.py is unchanged)

ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 's2.js')
DOC = os.path.join(ROOT, 'docs', 's2-questions-review.md')
R = Rational
TS = '\u202f'   # narrow no-break space (a thin space that never breaks a line): the thousands separator in every
                # number of 4 or more digits (36 450, 4 307); the marking's \s strips it like any space
# Strategy tags: the list in the content map's "Levels and strategies" sheet (every question has one)
STRATEGIES = ['Working backwards', 'Bar model', 'List systematically', 'Spot the structure', 'Draw a diagram', 'Guess and check',
              'Convert units first', 'Count in layers / Visualise', 'Count the opposite', 'Write an equation', 'Use a formula',
              'Use the complement',
              # the content map's unit strategies that are not in that list (PR #31 review), and a forward two-step one
              'Number line', 'Think about the remainder', 'Scaling', 'Work step by step',
              # PR #32 review: the map's unit strategies of units 10, 13 and 14
              'Use the same-size whole', 'Visualise', 'Count systematically']
LEVELS = {'L1': 8, 'L2': 8, 'L3': 6}
PICK = {'L1': 6, 'L2': 5, 'L3': 4}
LEVEL_NAMES = {'L1': 'Level 1 — School level', 'L2': 'Level 2 — Two-step', 'L3': 'Level 3 — OC level'}
YEAR_OF = {'A': 'Year 3', 'B': 'Year 4', 'A/B': 'Years 3–4'}
NA, MS, SP = 'Number and algebra', 'Measurement and space', 'Statistics and probability'
# All 23 Stage 2 units, in the content map's sheet order: (title, outcome, strand, part). Unit numbers never change.
UNITS_SPEC = [
    ('Whole numbers to 9 999', 'MA2-RN-01', NA, 'A'),
    ('Larger numbers; 10, 100, 1000 times as large', 'MA2-RN-01', NA, 'B'),
    ('Decimals to hundredths', 'MA2-RN-02', NA, 'B'),
    ('Strategies to 3 digits; equality', 'MA2-AR-01, MA2-AR-02', NA, 'A'),
    ('Regrouping to 1000+; money', 'MA2-AR-01', NA, 'B'),
    ('Patterns; facts of 2, 4, 5, 10', 'MA2-MR-01', NA, 'A'),
    ('All facts to 10 × 10; division', 'MA2-MR-01', NA, 'B'),
    ('Related multiples; missing values', 'MA2-MR-01, MA2-MR-02', NA, 'B'),
    ('Unit fractions on a number line', 'MA2-PF-01', NA, 'A'),
    ('Equivalent fractions; fractions above 1', 'MA2-PF-01', NA, 'B'),
    ('Length', 'MA2-GM-02', MS, 'A/B'),
    ('Position on grid maps', 'MA2-GM-01', MS, 'B'),
    ('Angles', 'MA2-GM-03', MS, 'A/B'),
    ('Shapes and their features', 'MA2-2DS-01', MS, 'A'),
    ('Combining, splitting and moving shapes', 'MA2-2DS-02', MS, 'A/B'),
    ('Area', 'MA2-2DS-03', MS, 'A/B'),
    ('Objects, models and nets', 'MA2-3DS-01', MS, 'A/B'),
    ('Capacity and volume', 'MA2-3DS-02', MS, 'A/B'),
    ('Mass', 'MA2-NSM-01', MS, 'A/B'),
    ('Time', 'MA2-NSM-02', MS, 'A/B'),
    ('Collecting data and drawing graphs', 'MA2-DATA-01', SP, 'A/B'),
    ('Reading tables, dot plots and column graphs', 'MA2-DATA-02', SP, 'A/B'),
    ('Chance experiments', 'MA2-CHAN-01', SP, 'A/B'),
]
BUILT = list(range(1, 17))   # the units with content: 1-8 (Phase 3a-1) and 9-16 (Phase 3a-2)
PHASE_OF = lambda i: '3a-1' if i <= 8 else '3a-2' if i <= 16 else '3a-3'
N_UNITS = len(BUILT); N_Q = N_UNITS * sum(LEVELS.values())

# ============================================================================ formatters (value -> text)
def G(v):
    """A number as the questions write it: whole numbers of 4 or more digits grouped with a thin space (36 450), decimals
    as they are (0.45, 2.5)."""
    v = R(v); neg = v < 0; v = abs(v)
    if v.q == 1: s = str(v.p)
    else:
        q_ = v.q
        for f_ in (2, 5):
            while q_ % f_ == 0: q_ //= f_
        assert q_ == 1, f'{v} has no exact decimal: write it with F or MX'
        e = 0
        while (v * 10 ** e).q != 1: e += 1
        assert e <= 3, v
        d = str((v * 10 ** e).p).rjust(e + 1, '0'); s = d[:-e] + '.' + d[-e:]
    ip, _, fp = s.partition('.')
    if len(ip) >= 4: ip = re.sub(r'(?<=\d)(?=(\d{3})+$)', TS, ip)
    return ('−' if neg else '') + ip + ('.' + fp if fp else '')

def plain(v): return G(v).replace(TS, '')
def M(v):
    """Money: $7.45, $12 (whole dollars without cents), $0.85."""
    v = R(v); assert (v * 100).q == 1, v
    return '$' + (G(v) if v.q == 1 else f'{float(v):.2f}')

ONES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
        'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen']
TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
def words(n, and_=True, hy=True):
    """A whole number below 100 000 in words, Australian style ("six thousand and fifty-eight"); and_=False leaves out
    "and", hy=False writes "fifty eight"."""
    def two(k): return ONES[k] if k < 20 else TENS[k // 10] + (('-' if hy else ' ') + ONES[k % 10] if k % 10 else '')
    def three(k):
        h, r = divmod(k, 100); out = []
        if h: out.append(ONES[h] + ' hundred')
        if r:
            if h and and_: out.append('and')
            out.append(two(r))
        return ' '.join(out)
    assert 0 < n < 100000
    th, r = divmod(n, 1000); out = []
    if th: out.append(three(th) + ' thousand')
    if r:
        if th and r < 100 and and_: out.append('and')
        out.append(three(r))
    return ' '.join(out)
def word_forms(n):
    """Every written form: with and without "and", hyphen or space; and each with a comma after "thousand" when more
    words follow ("twenty-three thousand, nine hundred and six")."""
    fs = list(dict.fromkeys(words(n, a_, h_) for a_ in (True, False) for h_ in (True, False)))
    return fs + [f.replace('thousand ', 'thousand, ', 1) for f in fs if 'thousand ' in f]

# ============================================================================ the bank
UNITS = []; BANK = []; CUR = None
def unit(i):
    global CUR
    title, outcome, strand, part = UNITS_SPEC[i - 1]
    CUR = dict(id=i, num=f'Unit {i}', title=title, strand=strand, outcome=outcome, part=part, year=YEAR_OF[part], concepts=[], questionPool=[])
    UNITS.append(CUR)

def card(icon, title, summary, idea, worked, mistake):
    """A Summary card: the idea, one worked example (its numbers computed here), one common mistake (the app's .tip
    style adds the words "Common mistake:")."""
    CUR['concepts'].append(dict(icon=icon, title=title, summary=summary,
        detail=f'<p>{idea}</p><div class="worked">{worked}</div><div class="tip">{mistake[0].upper() + mistake[1:]}</div>'))

def Q(s, q, val, kind='num', h='', strat=None, fig=None, accept=None, wrong=None, noun=None, unit=None, mcm=False, also=None):
    """A typed question. kind: num (a whole number or a decimal) | money | word (val is the answer word; accept: the
    other correct forms; wrong: typical wrong forms). noun: (singular, plural) of the thing the answer counts, named in
    the question: "<answer> <noun>" is an alt in both forms ("1 marble", "1 marbles"); more pairs may follow.
    Phase 3a-2 kinds: frac (a fraction, 3/4; accept: word forms where the question allows them) | mixed (a mixed number,
    1 3/4, only when the question asks for one: 7/4 then gets the reply "Give it as a mixed number") | len (a length; unit
    cm, m or mm; mcm: "2 m 45 cm" is an alt too) | area (unit cm², m² or squares) | cell (a grid map cell, C4)."""
    e = dict(unit=CUR['id'], s=s, q=q, val=val, kind=kind, h=h, strategy=strat, fig=fig, accept=accept or [], wrong=wrong or [], mc=None, noun=noun,
             u=unit, mcm=mcm)
    if kind == 'mixed': e['mixed'] = True; e['form'] = 'mixed'
    e['a'], e['alts'] = answer_forms(e); e['w'] = wrong_forms(e)
    if also: e['also'] = list(also); e['alts'] += [z for z in also if z not in e['alts']]   # extra alts with a unit (PR #32 review)
    BANK.append(e); CUR['questionPool'].append(e)

def opt_text(v, fmt):
    if isinstance(v, str): return v
    if fmt == 'money': return M(v)
    if fmt == 'frac': return F(v)
    if fmt == 'mixed': return MX(v)
    if fmt in ('cm', 'm', 'mm', 'cm²', 'm²'): return f'{G(v)} {fmt}'
    return G(v)

def MC(q, val, options, h, strat, fmt='num', fig=None):
    """A multiple-choice question (every L3): options = [(value, reason)], the right one with reason None; values are
    computed numbers (or text, or a truth value with the text given as (text, value, reason)). Numeric options are
    listed in order, smallest first or largest first (whichever spreads the keys: see place_keys); text options in the
    order written here, with the right one moved to the letter place_keys gives it."""
    opts = []
    for o in options:
        if len(o) == 3: opts.append(dict(text=o[0], v=o[1], why=o[2]))
        else: opts.append(dict(text=opt_text(o[0], fmt), v=o[0], why=o[1]))
    e = dict(unit=CUR['id'], s='L3', q=q, val=val, kind='mc', h=h, strategy=strat, fig=fig, accept=[], wrong=[], opts=opts, fmt=fmt,
             numeric=all(len(o) == 2 and not isinstance(o[0], (str, bool, tuple)) for o in options))
    BANK.append(e); CUR['questionPool'].append(e)

def answer_forms(e):
    v, kd = e['val'], e['kind']
    if kd == 'num':
        v = R(v); a_ = G(v); alts = []
        if TS in a_: alts.append(plain(v))
        if 0 < v < 1: alts.append(a_[1:])         # ".7" (no leading zero): the marking reads it only as an alt
        if e.get('noun'):                          # "6 rows", "1 marble", "1 marbles" (PR #31 review)
            for nn in e['noun']:
                alts += [f'{a_} {nn}'] + ([f'{plain(v)} {nn}'] if TS in a_ else [])
        return a_, alts
    if kd == 'money':
        v = R(v); a_ = M(v); alts = [a_[1:]]
        if v.q == 1: alts += [f'${plain(v)}.00', f'{plain(v)}.00']
        return a_, alts
    if kd == 'word':
        return v, [z for z in e['accept'] if z != v]
    if kd == 'frac':                                # 3/4 (3 / 4, 0.75 and 6/8 are right in the marking already)
        if e['unit'] in (9, 10):                    # units 9-10: "three quarters", "three-quarters", "a quarter" (PR #32 review)
            e['accept'] = e['accept'] + [z for z in frac_words(R(v)) if z not in e['accept']]
        return F(v), [z for z in e['accept']]
    if kd == 'mixed':                               # 1 3/4 ("1 and 3/4" is right in the marking already)
        return MX(v), []
    if kd == 'len':                                 # 35 cm: 35cm, 35, 35 centimetres; .5 m; 2 m 45 cm where natural
        v = R(v); u = e['u']; g_ = G(v); a_ = f'{g_} {u}'; w_ = UNIT_WORD[u][0 if v == 1 else 1]
        alts = [f'{g_}{u}', g_, f'{g_} {w_}', f'{g_} {US_WORD[w_]}']
        if TS in g_: alts += [f'{plain(v)} {u}', plain(v)]
        if 0 < v < 1: alts += [f'{g_[1:]} {u}', g_[1:]]
        if e['mcm']:
            m_, c_ = divmod(v * 100, 100); assert u == 'm' and c_.q == 1 and m_ >= 1 and c_ > 0, v
            alts += [f'{m_} m {c_} cm', f'{m_}m {c_}cm', f'{m_} {UNIT_WORD["m"][m_ != 1]} {c_} {UNIT_WORD["cm"][c_ != 1]}',
                     f'{m_} {US_WORD[UNIT_WORD["m"][m_ != 1]]} {c_} {US_WORD[UNIT_WORD["cm"][c_ != 1]]}']
        return a_, alts
    if kd == 'area':                                # 12 cm²: 12, 12 cm2, 12 squares, 12 square units, 12 square centimetres
        v = R(v); u = e['u']; g_ = G(v)
        if u == 'cm²': return f'{g_} cm²', [f'{g_} cm2', g_, f'{g_} square centimetres', f'{g_} squares', f'{g_} square units'] + AREA_MORE(g_, 'cm')
        if u == 'm²': return f'{g_} m²', [f'{g_} m2', g_, f'{g_} square metres', f'{g_} squares', f'{g_} square units'] + AREA_MORE(g_, 'm')
        if u == 'squares': return g_, [f'{g_} squares', f'{g_} square units']
        raise ValueError(u)
    if kd == 'cell':                                # C4 (c4 and C 4 are right in the marking already)
        return v, []
    raise ValueError(kd)

NUM_WORD = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
DEN_WORD = {2: ('half', 'halves'), 3: ('third', 'thirds'), 4: ('quarter', 'quarters'), 5: ('fifth', 'fifths'), 8: ('eighth', 'eighths'),
            10: ('tenth', 'tenths')}
def frac_words(v):
    """A proper fraction in words (halves to tenths, no sixths or sevenths): two fifths, two-fifths; a unit fraction also
    "a fifth"."""
    if not (0 < v < 1) or v.q not in DEN_WORD: return []
    w_ = DEN_WORD[v.q][v.p != 1]; n_ = NUM_WORD[v.p]
    return [f'{n_} {w_}', f'{n_}-{w_}'] + ([f'a {w_}'] if v.p == 1 else [])
US_WORD = {'centimetre': 'centimeter', 'centimetres': 'centimeters', 'metre': 'meter', 'metres': 'meters', 'millimetre': 'millimeter',
           'millimetres': 'millimeters'}
AREA_MORE = lambda g_, u: [f'{g_} square {US_WORD[UNIT_WORD[u][1]]}', f'{g_} {u} squared', f'{g_} square {u}', f'{g_} sq {u}']

def wrong_forms(e):
    v, kd = e['val'], e['kind']
    if kd == 'num': v = R(v); return [G(v + 1), G(v * 10)] if v else [G(1)]
    if kd == 'money': v = R(v); return [M(v + 1), M(v * 10)]
    if kd == 'word': return list(e['wrong'])
    if kd == 'frac': v = R(v); return [F(v + R(1, v.q)), F(v * 2)]
    if kd == 'mixed': v = R(v); return [MX(v + 1), MX(v + R(1, v.q))]
    if kd == 'len': v = R(v); return [f'{G(v + 1)} {e["u"]}', f'{G(v * 10)} {e["u"]}']
    if kd == 'area': v = R(v); return [G(v + 1), f'{G(v * 2)} squares']
    if kd == 'cell': return [cell_move(v, 1, 0) if v[0] != COLS[-1] else cell_move(v, -1, 0), cell_move(v, 0, 1)]
    return []

def NL(lo, hi, step, every=None, need='R', ask=None, pts=None):
    """A number line (docs/figures-2b2.md 2a), decimals as numbers."""
    f = {'t': 'numberline', 'need': need, 'from': lo, 'to': hi, 'step': step}
    if every: f['every'] = every
    if ask: f['ask'] = ask
    if pts: f['pts'] = pts
    return f
fl = lambda v: float(R(v))

# ============================================================================ Unit 1 Whole numbers to 9 999 (Year 3)
unit(1)
pv = (6, 4, 0, 9)
card('🔢', 'Thousands, hundreds, tens and ones', 'Each place is 10 times the place to its right.',
     'A 4-digit number has a thousands, a hundreds, a tens and a ones place. A zero keeps a place empty.',
     f'{pv[0]} thousands, {pv[1]} hundreds, {pv[2]} tens and {pv[3]} ones:\n= {G(pv[0] * 1000)} + {pv[1] * 100} + {pv[2] * 10} + {pv[3]}\n= {G(pv[0] * 1000 + pv[1] * 100 + pv[2] * 10 + pv[3])}',
     f'leaving out the zero and writing {pv[0]}{pv[1]}{pv[3]}. The 0 holds the tens place.')
wn = 3052
card('✏️', 'Numbers in words', 'Say the thousands, then the hundreds, then the rest.',
     'Read the thousands first, then the hundreds, then the tens and ones. Write a hyphen in numbers like fifty-two.',
     f'{G(wn)} in words:\n= {words(wn)}', f'writing {G(wn)} as 300\u202f052, because you hear "three thousand" and then "fifty-two".')
od = [2495, 2459, 2945]
card('📊', 'Ordering numbers', 'Compare the thousands first, then the hundreds, then the tens.',
     'To order numbers, look at the biggest place first. Only look at the next place when the digits are the same.',
     f'Order {", ".join(G(z) for z in od)} from smallest to largest:\n= {", ".join(G(z) for z in sorted(od))}',
     f'looking at the last digit first and thinking {G(2459)} is the largest because 9 is big.')
card('🔁', 'Regrouping', '10 hundreds make 1 thousand; 10 tens make 1 hundred.',
     'You can rename a number in different ways. 10 hundreds is the same as 1 thousand.',
     f'2 thousands and 14 hundreds:\n= {G(2000)} + {G(1400)}\n= {G(2000 + 1400)}',
     f'writing 2 thousands and 14 hundreds as {G(2140)}. The 14 hundreds is 1 thousand and 4 hundreds.')
n1 = 6058
Q('L1', f'How do you write {G(n1)} in words?', words(n1), 'word', accept=word_forms(n1), wrong=[words(n1 + 500), words(n1 * 10 if n1 * 10 < 100000 else n1 + 1)],
  strat='Spot the structure', h=f'{G(n1)} is 6 thousands, 0 hundreds and 58.\nSay the thousands: six thousand.\nThen the rest: and fifty-eight.\nSo it is {words(n1)}.')
Q('L1', 'Write five thousand two hundred and nineteen as a number.', 5219, strat='Spot the structure',
  h=f'Five thousand is 5 in the thousands place.\nTwo hundred is 2 in the hundreds place.\nNineteen is 1 ten and 9 ones.\nSo the number is {G(5219)}.')
Q('L1', f'What is the value of the digit 7 in {G(3762)}?', 700, strat='Spot the structure',
  h=f'In {G(3762)} the 7 is in the hundreds place.\nSo it is worth 7 hundreds = 700.')
Q('L1', 'What number is 6 thousands, 4 hundreds, 0 tens and 9 ones?', 6409, strat='Spot the structure',
  h=f'{G(6000)} + 400 + 0 + 9 = {G(6409)}.\nThe 0 keeps the tens place empty.')
L1o = [4095, 4509, 4590, 4059]
Q('L1', f'Which number is the largest: {", ".join(G(z) for z in L1o[:-1])} or {G(L1o[-1])}?', max(L1o), strat='Spot the structure',
  h=f'All have 4 thousands.\nCompare the hundreds: {G(4509)} and {G(4590)} have 5 hundreds.\nCompare their tens: 9 tens is more than 0 tens.\nSo {G(max(L1o))} is the largest.')
Q('L1', f'What number is 100 more than {G(2960)}?', 2960 + 100, strat='Spot the structure',
  h=f'{G(2960)} has 9 hundreds. One more hundred makes 10 hundreds, which is 1 more thousand.\n{G(2960)} + 100 = {G(3060)}.')
Q('L1', f'What number is 1 less than {G(8000)}?', 8000 - 1, strat='Spot the structure',
  h=f'Count back 1 from {G(8000)}.\nThe number just before {G(8000)} is {G(7999)}.')
Q('L1', f'How many hundreds are in {G(2000)}?', R(2000, 100), strat='Spot the structure',
  h=f'1 thousand is 10 hundreds.\nSo 2 thousands is 2 × 10 = 20 hundreds.', noun=('hundred', 'hundreds'))
Q('L2', 'What number is 3 thousands, 15 hundreds and 6 ones?', 3000 + 1500 + 6, strat='Spot the structure',
  h=f'15 hundreds = 1 thousand and 5 hundreds.\nSo there are 4 thousands, 5 hundreds and 6 ones.\n{G(4000)} + 500 + 6 = {G(4506)}.')
Q('L2', 'Mia makes a number from 5 thousands, 12 tens and 4 ones. What is her number?', 5000 + 120 + 4, strat='Spot the structure',
  h=f'12 tens = 1 hundred and 2 tens.\nSo the number has 5 thousands, 1 hundred, 2 tens and 4 ones.\n{G(5000)} + 120 + 4 = {G(5124)}.')
L2o = [3089, 3908, 3098, 3809]
Q('L2', f'Put {", ".join(G(z) for z in L2o[:-1])} and {G(L2o[-1])} in order from smallest to largest. Which number is second?', sorted(L2o)[1], strat='List systematically',
  h=f'All have 3 thousands.\nThe two with 0 hundreds are smallest: {G(3089)} and {G(3098)}.\n8 tens is less than 9 tens, so the order is {", ".join(G(z) for z in sorted(L2o))}.\nThe second number is {G(sorted(L2o)[1])}.')
Q('L2', 'A number has 7 thousands, 0 hundreds, 4 tens and 2 ones. Ravi adds 300 to it. What number does he get?', 7042 + 300, strat='Spot the structure',
  h=f'The number is {G(7042)}.\nAdding 300 adds 3 to the hundreds digit.\n{G(7042)} + 300 = {G(7342)}.')
Q('L2', f'{G(6205)} = {G(6000)} + ☐ + 5. What number goes in the box?', 6205 - 6000 - 5, strat='Spot the structure',
  h=f'{G(6205)} has 6 thousands, 2 hundreds, 0 tens and 5 ones.\nThe missing part is the 2 hundreds.\nSo the box is 200.')
Q('L2', f'{G(4300)} = {G(3000)} + ☐ hundreds. How many hundreds go in the box?', R(4300 - 3000, 100), strat='Spot the structure',
  h=f'{G(4300)} − {G(3000)} = {G(1300)}.\n{G(1300)} is 13 hundreds.\nSo the box is 13.', noun=('hundred', 'hundreds'))
Q('L2', f'Aisha has {G(2450)} points in a game. She wins {G(1000)} more points and then 30 more. How many points does she have now?', 2450 + 1000 + 30, strat='Spot the structure',
  h=f'{G(2450)} + {G(1000)} = {G(3450)}.\n{G(3450)} + 30 = {G(3480)}.', noun=('point', 'points'))
Q('L2', f'In {G(3438)}, how much more is the first 3 worth than the second 3?', 3000 - 30, strat='Spot the structure',
  h=f'The first 3 is in the thousands place: it is worth {G(3000)}.\nThe second 3 is in the tens place: it is worth 30.\n{G(3000)} − 30 = {G(2970)}.')
dg = [4, 0, 8, 1]
from itertools import permutations
nums4 = sorted(int(''.join(map(str, p_))) for p_ in permutations(dg) if p_[0] != 0)
odd4 = [z for z in nums4 if z % 2]
MC('Use each of the digits 4, 0, 8 and 1 once. What is the largest odd 4-digit number you can make?', max(odd4),
   [(max(odd4), None), (max(nums4), 'the largest number, but it is even'), (min(odd4), 'the smallest odd number'),
    (8041, 'put 1 last but swapped the 4 and the 0'), (8140, 'put the 1 in the hundreds place')],
   f'An odd number ends in 1, 3, 5, 7 or 9. Here it must end in 1.\nPut the other digits in order from largest: 8, 4, 0.\nSo the number is {G(max(odd4))}.', 'Guess and check')
d_ = next(d for d in range(1, 10) if 4 * d + 3 == 15)
MC('I am a 4-digit number. My hundreds digit is 0. My thousands digit is 3 more than my ones digit. My tens digit is double my ones digit. My digits add up to 15. What number am I?',
   (d_ + 3) * 1000 + 2 * d_ * 10 + d_,
   [((d_ + 3) * 1000 + 2 * d_ * 10 + d_, None), ((d_ + 3) * 1000 + d_ * 10 + 2 * d_, 'swapped the tens and ones digits'),
    ((d_ + 3) * 1000 + 100 * 2 * d_ + d_, 'put the 0 in the tens place, not the hundreds place'),
    ((d_ + 2) * 1000 + 2 * (d_ - 1) * 10 + d_ - 1, 'tried a ones digit of 2: the digits add up to 11, not 15'),
    ((d_ + 4) * 1000 + 2 * (d_ + 1) * 10 + d_ + 1, 'tried a ones digit of 4: the digits add up to 19, not 15')],
   f'Try a ones digit. If it is 2: 5, 0, 4, 2 add up to 11. Too small.\nIf it is 3: the thousands digit is 6 and the tens digit is 6.\n6 + 0 + 6 + 3 = 15. That works.\nSo the number is {G((d_ + 3) * 1000 + 2 * d_ * 10 + d_)}.', 'Guess and check')
st = 2750; first = next(st + 100 * k for k in range(100) if st + 100 * k > 3400)
MC(f'Lena counts on by hundreds: {G(2750)}, {G(2850)}, {G(2950)}, … What is the first number she says that is more than {G(3400)}?', first,
   [(first, None), (3500, 'rounded to the next hundred instead of counting on'), (3400, 'not more than 3 400'),
    (first - 100, 'stopped one count too early'), (first + 1000, 'added a thousand instead of a hundred')],
   f'Keep adding 100: {G(3050)}, {G(3150)}, {G(3250)}, {G(3350)}, {G(3450)}.\n{G(3350)} is less than {G(3400)}, and {G(3450)} is more.\nThe first number more than {G(3400)} is {G(first)}.', 'Spot the structure')
MC(f'Which of these is NOT the same as {G(5300)}?', 5000 + 3000,
   [('53 hundreds', 5300, 'this is 5 300'), ('5 thousands and 3 hundreds', 5300, 'this is 5 300'),
    ('4 thousands and 13 hundreds', 4000 + 1300, 'this is 5 300 too: 13 hundreds is 1 thousand and 3 hundreds'),
    ('530 tens', 5300, 'this is 5 300: 530 tens is 5 300 ones'), ('5 thousands and 30 hundreds', 5000 + 3000, None)],
   f'Work out each one. 30 hundreds is 3 thousands.\nSo 5 thousands and 30 hundreds is {G(8000)}, not {G(5300)}.\nEvery other choice is {G(5300)}.', 'Spot the structure')
pal = [z for z in range(6000, 7000) if str(z) == str(z)[::-1] and str(z)[2] == '4']
MC('A number between 6 000 and 7 000 reads the same forwards and backwards. Its tens digit is 4. What is the number?'.replace('6 000', G(6000)).replace('7 000', G(7000)), pal[0],
   [(pal[0], None), (6464, 'the digits do not read the same backwards'), (4664, 'not between 6 000 and 7 000'),
    (6646, 'the tens digit is 4, but it does not read the same backwards'), (6006, 'reads the same backwards, but its tens digit is 0')],
   f'The thousands digit is 6, so the ones digit is 6 too.\nThe tens digit is 4, so the hundreds digit is 4 too.\nSo the number is {G(pal[0])}.', 'Guess and check')
sc = [2315, 2153, 2351, 2135]
MC(f'Four children scored {", ".join(G(z) for z in sc[:-1])} and {G(sc[-1])} points. Kai has the third-highest score. How many points does Kai have?', sorted(sc, reverse=True)[2],
   [(sorted(sc, reverse=True)[2], None), (sorted(sc, reverse=True)[1], 'the second-highest score'), (min(sc), 'the lowest score'),
    (max(sc), 'the highest score'), (2513, 'mixed up the digits of 2 153')],
   f'Order the scores from highest: {", ".join(G(z) for z in sorted(sc, reverse=True))}.\nThe third one is {G(sorted(sc, reverse=True)[2])}.', 'List systematically')

# ============================================================================ Unit 2 Larger numbers (Year 4)
unit(2)
card('✖️', '10, 100 and 1\u202f000 times as large', 'Each digit moves 1, 2 or 3 places to the left.',
     'When a number is 10 times as large, every digit moves one place to the left and a 0 fills the ones place. For 100 times it moves two places; for 1\u202f000 times, three places.',
     f'100 × 63:\nthe 6 tens become 6 thousands and the 3 ones become 3 hundreds\n= {G(100 * 63)}',
     f'writing 100 × 63 = 630. That is only 10 times as large.')
card('🏷️', 'Place value to tens of thousands', 'Ten thousands, thousands, hundreds, tens, ones.',
     'A 5-digit number has a ten thousands place. Group the digits in threes from the right to read it.',
     f'{G(47306)} = {G(40000)} + {G(7000)} + 300 + 6\nRead it as: {words(47306)}',
     f'forgetting the 0 and writing {G(47306)} as {G(4736)}.')
card('🔁', 'Renaming numbers', 'How many hundreds? Cover the tens and ones.',
     'To find how many whole hundreds are in a number, look at all the digits from the hundreds place to the left.',
     f'Whole hundreds in {G(52780)}:\ncover the 80 → 527 hundreds\n= {int(R(52780, 100))}',
     f'answering 7, the hundreds digit. There are 527 hundreds in {G(52780)}.')
Q('L1', 'What is 10 × 63?', 10 * 63, strat='Spot the structure', h='10 times as large: each digit moves one place left.\n63 becomes 630.')
Q('L1', 'What is 100 × 58?', 100 * 58, strat='Spot the structure', h=f'100 times as large: each digit moves two places left.\n58 becomes {G(5800)}.')
Q('L1', 'What number is 47 thousands, 3 hundreds and 6 ones?', 47306, strat='Spot the structure',
  h=f'47 thousands = {G(47000)}.\n{G(47000)} + 300 + 6 = {G(47306)}.\nThere are no tens, so the tens digit is 0.')
Q('L1', f'What is the value of the digit 5 in {G(85412)}?', 5000, strat='Spot the structure', h=f'In {G(85412)} the 5 is in the thousands place.\nSo it is worth {G(5000)}.')
n2 = 23906
Q('L1', f'How do you write {G(n2)} in words?', words(n2), 'word', accept=word_forms(n2), wrong=[words(n2 + 90), words(23960)], strat='Spot the structure',
  h=f'{G(n2)} is 23 thousands and 906.\nSay: twenty-three thousand, then nine hundred and six.\nSo it is {words(n2)}.')
Q('L1', f'What is {G(1000)} × 9?', 1000 * 9, strat='Spot the structure', h=f'1\u202f000 times as large: the 9 moves three places left.\n9 becomes {G(9000)}.')
Q('L1', f'How many hundreds are in {G(3600)}?', R(3600, 100), strat='Spot the structure', h=f'{G(3600)} is 3 thousands and 6 hundreds.\n3 thousands is 30 hundreds.\n30 + 6 = 36 hundreds.', noun=('hundred', 'hundreds'))
Q('L1', f'What number is {G(10000)} more than {G(42518)}?', 42518 + 10000, strat='Spot the structure',
  h=f'Add 1 to the ten thousands digit: 4 becomes 5.\n{G(42518)} + {G(10000)} = {G(52518)}.')
Q('L2', f'How many groups of 100 can you make from {G(52780)}?', int(R(52780, 100)), strat='Spot the structure',
  h=f'Cover the tens and ones of {G(52780)}: you see 527.\nSo there are 527 whole hundreds (and 80 left over).', noun=('group', 'groups'))
Q('L2', '64 × 100 = ☐ × 10. What number goes in the box?', R(64 * 100, 10), strat='Spot the structure',
  h=f'64 × 100 = {G(6400)}.\nWhat times 10 is {G(6400)}? {G(6400)} ÷ 10 = 640.\nSo the box is 640.')
Q('L2', 'What number is 1\u202f000 times as large as 34?', 1000 * 34, strat='Spot the structure', h=f'1\u202f000 times as large: each digit moves three places left.\n34 becomes {G(34000)}.')
Q('L2', f'Ten times a number is {G(7200)}. What is the number?', R(7200, 10), strat='Working backwards',
  h=f'Undo "times 10" by dividing by 10.\n{G(7200)} ÷ 10 = 720.')
Q('L2', 'A shop has 38 boxes of 100 pencils and 6 loose pencils. How many pencils does it have?', 38 * 100 + 6, strat='Spot the structure',
  h=f'38 × 100 = {G(3800)}.\n{G(3800)} + 6 = {G(3806)}.', noun=('pencil', 'pencils'))
Q('L2', 'What number is 100 times as large as 405?', 100 * 405, strat='Spot the structure', h=f'100 times as large: each digit moves two places left.\n405 becomes {G(40500)}.')
Q('L2', f'{G(60284)} = {G(60000)} + 200 + ☐. What number goes in the box?', 60284 - 60000 - 200, strat='Spot the structure',
  h=f'{G(60284)} − {G(60000)} = 284.\n284 − 200 = 84.\nSo the box is 84.')
Q('L2', 'Omar counts his money. He has 4 bundles of $1\u202f000, 7 bundles of $100 and 15 loose $1 coins. How many dollars does he have?', 4 * 1000 + 7 * 100 + 15, strat='Spot the structure',
  h=f'4 × $1\u202f000 = ${G(4000)}. 7 × $100 = $700.\n15 ones is 1 ten and 5 ones.\n{G(4000)} + 700 + 15 = {G(4715)}.', noun=('dollar', 'dollars'))
MC('Start with 36. Make it 100 times as large, then take away 25. What number do you get?', 100 * 36 - 25,
   [(100 * 36 - 25, None), (10 * 36 - 25, 'used 10 times as large'), (1000 * 36 - 25, 'used 1000 times as large'),
    (100 * 36 + 25, 'added 25 instead of taking it away'), (100 * 36, 'forgot to take away 25')],
   f'100 × 36 = {G(3600)}.\n{G(3600)} − 25 = {G(3575)}.', 'Work step by step')
MC('Which number is the same as 46 thousands, 13 hundreds and 2 tens?', 46000 + 1300 + 20,
   [(46000 + 1300 + 20, None), (46132, 'wrote the numbers 46, 13 and 2 one after another'), (46000 + 300 + 20, 'used 3 hundreds, not 13 hundreds'),
    (46000 + 13000 + 20, 'read 13 hundreds as 13 thousands'), (46000 + 1300 + 2, 'read 2 tens as 2 ones')],
   f'13 hundreds = {G(1300)}. 2 tens = 20.\n{G(46000)} + {G(1300)} + 20 = {G(47320)}.', 'Spot the structure')
MC(f'How many times as large as 70 is {G(70000)}?', R(70000, 70),
   [(R(70000, 70), None), (100, 'moved the digits only two places'), (10000, 'counted all four zeros in 70 000'), (10, 'moved the digits only one place'),
    (3, 'counted the zeros that were added, not the times as large')],
   f'70 → 700 is 10 times. 700 → {G(7000)} is 10 times. {G(7000)} → {G(70000)} is 10 times.\n10 × 10 × 10 = {G(1000)}.\nSo {G(70000)} is {G(1000)} times as large as 70.', 'Spot the structure')
dg5 = [5, 0, 2, 8, 6]
small5 = min(int(''.join(map(str, p_))) for p_ in permutations(dg5) if p_[0] != 0)
MC('Use each of the digits 5, 0, 2, 8 and 6 once. What is the smallest 5-digit number you can make?', small5,
   [(small5, None), (int(''.join(map(str, sorted(dg5)))), 'put the 0 first: that makes a 4-digit number'),
    (int(''.join(map(str, sorted(dg5, reverse=True)))), 'made the largest number'), (20586, 'swapped the last two digits'),
    (25068, 'put the 0 in the hundreds place')],
   f'The first digit cannot be 0, so start with the smallest other digit, 2.\nThen use the rest from smallest: 0, 5, 6, 8.\nSo the number is {G(small5)}.', 'Guess and check')
jun = 10 * (100 * 48)
MC("Jun's number is 10 times as large as Mei's number. Mei's number is 100 times as large as 48. What is Jun's number?", jun,
   [(jun, None), (100 * 48, "found Mei's number, not Jun's"), (10 * 48, 'used only 10 times as large'),
    (jun * 10, 'moved the digits one place too many'), (48 + 100 + 10, 'added 100 and 10 instead of multiplying')],
   f"Mei's number: 100 × 48 = {G(4800)}.\nJun's number: 10 × {G(4800)} = {G(jun)}.", 'Working backwards')
MC(f'How many whole thousands are in {G(305600)}?', int(R(305600, 1000)),
   [(int(R(305600, 1000)), None), (int(R(305600, 100)), 'counted the hundreds, not the thousands'), (30, 'counted the ten thousands'),
    (5, 'gave only the thousands digit'), (306, 'rounded up: 600 is not a whole thousand')],
   f'Cover the hundreds, tens and ones of {G(305600)}: you see 305.\nSo there are 305 whole thousands (and 600 left over).', 'Spot the structure')

# ============================================================================ Unit 3 Decimals to hundredths (Year 4)
unit(3)
card('🔟', 'Tenths and hundredths', 'The first place after the point is tenths; the second is hundredths.',
     'One whole is 10 tenths or 100 hundredths. 0.47 means 4 tenths and 7 hundredths, which is 47 hundredths.',
     f'47 hundredths = 4 tenths + 7 hundredths\n= {G(R(47, 100))}',
     f'writing 7 hundredths as 0.7. 0.7 is 7 tenths; 7 hundredths is {G(R(7, 100))}.')
card('⚖️', 'Comparing decimals', 'Compare the tenths first, then the hundredths.',
     'Line up the decimal points. The number with more tenths is larger. Only look at the hundredths when the tenths are the same.',
     f'0.6 or 0.58?\n0.6 = 0.60, which has 6 tenths; 0.58 has 5 tenths\nso {G(max(R("0.6"), R("0.58")))} is larger',
     'thinking 0.58 is larger than 0.6 because 58 is larger than 6.')
card('📏', 'Decimals on a number line', 'Count the gaps between the ticks, not the ticks.',
     'From 0 to 1 in 10 equal gaps, each gap is one tenth. Halfway between two tenths is a number of hundredths.',
     f'Halfway between 1.3 and 1.4:\n1.3 = 1.30 and 1.4 = 1.40\nhalfway is {G((R("1.3") + R("1.4")) / 2)}',
     'counting the tick marks instead of the gaps, and getting one too many.')
Q('L1', 'How do you write three tenths as a decimal?', R(3, 10), strat='Spot the structure', h='Tenths go in the first place after the point.\nThree tenths = 0.3.')
Q('L1', 'Write 47 hundredths as a decimal.', R(47, 100), strat='Spot the structure', h='47 hundredths is 4 tenths and 7 hundredths.\nSo it is 0.47.')
Q('L1', 'Write 9/100 as a decimal.', R(9, 100), strat='Spot the structure', h='9/100 is 9 hundredths and 0 tenths.\nThe tenths place holds a 0: 0.09.')
Q('L1', f'What digit is in the hundredths place of {G(R("6.28"))}?', 8, strat='Spot the structure', h='In 6.28: 6 ones, 2 tenths, 8 hundredths.\nThe hundredths digit is 8.')
Q('L1', 'Which is larger, 0.6 or 0.58?', max(R('0.6'), R('0.58')), strat='Number line', h='Compare the tenths: 0.6 has 6 tenths and 0.58 has 5 tenths.\n6 tenths is more, so 0.6 is larger.')
Q('L1', 'The number line goes from 0 to 1 in tenths. What number is at the question mark?', R(7, 10), strat='Number line',
  fig=NL(0, 1, 0.1, every=5, ask=[0.7]), h='Each gap is one tenth.\nThe question mark is 7 gaps from 0.\nSo it is 0.7.')
Q('L1', 'One whole is cut into tenths. How many tenths are there?', 10, strat='Spot the structure', h='One whole cut into 10 equal parts gives 10 tenths.', noun=('tenth', 'tenths'))
Q('L1', 'Write 2 ones and 5 tenths as a decimal.', R(25, 10), strat='Spot the structure', h='2 ones and 5 tenths = 2.5.')
o3 = [R('0.4'), R('0.38'), R('0.08')]
Q('L2', 'Put 0.4, 0.38 and 0.08 in order from smallest to largest. Which number is in the middle?', sorted(o3)[1], strat='Number line',
  h='Write them with 2 places: 0.40, 0.38, 0.08.\nIn order: 0.08, 0.38, 0.40.\nThe middle number is 0.38.')
Q('L2', 'What number is 0.1 more than 2.95?', R('2.95') + R('0.1'), strat='Spot the structure',
  h='0.1 is one tenth. 2.95 has 9 tenths.\nOne more tenth makes 10 tenths, which is 1 more whole.\n2.95 + 0.1 = 3.05.')
Q('L2', 'What number is halfway between 1.3 and 1.4?', (R('1.3') + R('1.4')) / 2, strat='Number line',
  fig=NL(1.3, 1.4, 0.01, every=10, need='H', ask=[1.35]),
  h='1.3 = 1.30 and 1.4 = 1.40.\nThere are 10 hundredths between them; halfway is 5 hundredths on.\n1.30 + 0.05 = 1.35.')
Q('L2', 'What is 3 tenths and 7 hundredths as a decimal?', R(3, 10) + R(7, 100), strat='Spot the structure', h='3 tenths go in the first place after the point, 7 hundredths in the second.\nSo it is 0.37.')
Q('L2', 'Write 23/100 + 4/10 as a decimal.', R(23, 100) + R(4, 10), strat='Spot the structure',
  h='23/100 = 0.23 and 4/10 = 0.4 = 0.40.\n0.23 + 0.40 = 0.63.')
Q('L2', 'Zara ran 1.8 km. Kai ran 1.75 km. Who ran further?', 'Zara', 'word', accept=['Zara', 'Zara ran further'], wrong=['Kai'], strat='Number line',
  h='Write 1.8 as 1.80.\n1.80 has 8 tenths; 1.75 has 7 tenths.\nSo 1.8 km is further: Zara ran further.')
Q('L2', 'How many hundredths are in 0.6?', 60, strat='Spot the structure', h='1 tenth = 10 hundredths.\n0.6 is 6 tenths = 6 × 10 = 60 hundredths.', noun=('hundredth', 'hundredths'))
Q('L2', 'What decimal is 3 tenths and 12 hundredths?', R(3, 10) + R(12, 100), strat='Spot the structure',
  h='12 hundredths = 1 tenth and 2 hundredths.\nSo there are 4 tenths and 2 hundredths: 0.42.')
c1 = [R('1.9'), R('2.12'), R('1.98'), R('2.2'), R('2.05')]
best = min(c1, key=lambda z: abs(z - 2))
MC('Which number is closest to 2?', best,
   [(best, None), (R('2.05'), '5 hundredths from 2: further than 1.98'), (R('1.9'), '1 tenth from 2'), (R('2.12'), 'more than 1 tenth from 2'),
    (R('2.2'), 'only looked at the ones digit')],
   f'Find how far each is from 2.\n1.98 is 0.02 away, 2.05 is 0.05 away, 1.9 is 0.10 away.\n2.12 and 2.2 are further.\nSo 1.98 is closest.', 'Number line')
dv = [R('0.3'), R('0.05'), R('0.32'), R('0.4')]
srt = tuple(sorted(dv)); lst = lambda t: ', '.join(G(z) for z in t)
MC('Which list is in order from smallest to largest?', srt,
   [(lst(srt), srt, None), (lst((R('0.3'), R('0.4'), R('0.05'), R('0.32'))), (R('0.3'), R('0.4'), R('0.05'), R('0.32')), 'ordered the digits after the point as whole numbers: 3, 4, 5, 32'),
    (lst(tuple(sorted(dv, reverse=True))), tuple(sorted(dv, reverse=True)), 'largest to smallest'),
    (lst((R('0.05'), R('0.3'), R('0.4'), R('0.32'))), (R('0.05'), R('0.3'), R('0.4'), R('0.32')), 'thought a longer decimal is always larger'),
    (lst((R('0.3'), R('0.32'), R('0.4'), R('0.05'))), (R('0.3'), R('0.32'), R('0.4'), R('0.05')), 'read 0.05 as 5 tenths')],
   'Write each with 2 places: 0.30, 0.05, 0.32, 0.40.\nNow compare: 0.05 < 0.30 < 0.32 < 0.40.\nSo the order is 0.05, 0.3, 0.32, 0.4.', 'Number line')
v3 = R(4, 10) + R(15, 100)
MC("Mei's number has 4 tenths and 15 hundredths. What is her number?", v3,
   [(v3, None), (R('4.15'), 'put the tenths in the ones place'), (R('0.415'), 'wrote the digits 4, 1 and 5 one after another'),
    (R(4 + 15, 100), 'added 4 and 15 as hundredths'), (R('0.45'), 'used 5 hundredths, not 15 hundredths')],
   '15 hundredths = 1 tenth and 5 hundredths.\nSo there are 5 tenths and 5 hundredths.\nThe number is 0.55.', 'Spot the structure')
MC('Which decimal is the same as three quarters?', R(3, 4),
   [(R(3, 4), None), (R('0.34'), 'wrote the 3 and the 4 as digits'), (R('0.43'), 'wrote the 4 and the 3 as digits'),
    (R('3.4'), 'put 3 in the ones place'), (R('0.3'), 'used only the 3')],
   'One whole is 100 hundredths. One quarter of 100 is 25.\nSo one quarter = 0.25, and three quarters = 3 × 25 = 75 hundredths.\nThat is 0.75.', 'Draw a diagram')
MC('The number line goes from 0 to 1 in tenths. Point P is halfway between two ticks. What number is at P?', R('0.65'),
   [(R('0.65'), None), (R('0.6'), 'gave the tick just before P'), (R('0.7'), 'gave the tick just after P'),
    (R('6.5'), 'forgot the line only goes up to 1'), (R('0.56'), 'swapped the tenths and hundredths')],
   'Each gap is one tenth. P is between 0.6 and 0.7.\nHalfway between 0.60 and 0.70 is 0.65.', 'Number line', fig=NL(0, 1, 0.1, every=5, pts=[{'v': 0.65, 'l': 'P'}]))
MC('What number is 1 hundredth less than 3.4?', R('3.4') - R('0.01'),
   [(R('3.4') - R('0.01'), None), (R('3.3'), 'took away 1 tenth'), (R('3.41'), 'added 1 hundredth'), (R('2.4'), 'took away 1 whole'),
    (R('3.03'), 'took the 0.01 from the 4 tenths as if they were hundredths')],
   '3.4 = 3.40, which is 340 hundredths.\n340 − 1 = 339 hundredths = 3.39.', 'Number line')

# ============================================================================ Unit 4 Strategies to 3 digits; equality (Year 3)
unit(4)
card('🧩', 'Split the numbers', 'Add the hundreds, the tens and the ones, then put them together.',
     'To add in your head, split each number into hundreds, tens and ones. Add each part, then join the parts.',
     f'247 + 136:\n200 + 100 = 300, 40 + 30 = 70, 7 + 6 = 13\n300 + 70 + 13 = {247 + 136}',
     'forgetting the ten in 7 + 6 = 13 and writing 373.')
card('🟰', 'The equals sign', 'Both sides of = have the same value.',
     'The equals sign does not mean "the answer comes next". It means both sides are worth the same.',
     f'36 + 28 = ☐ + 30\nthe left side is {36 + 28}, so ☐ + 30 = {36 + 28}\n☐ = {36 + 28 - 30}',
     f'writing {36 + 28} in the box. Then the right side is {36 + 28 + 30}, not {36 + 28}.')
card('📊', 'Bar models', 'Draw bars to see the parts and the whole.',
     'When one amount is "more than" another, draw two bars. Take the extra part away, then share what is left equally.',
     f'Two numbers add up to 90. One is 10 more than the other.\n90 − 10 = 80, 80 ÷ 2 = 40\nthe numbers are 40 and {40 + 10}',
     'halving the total (45 and 45) and forgetting that one bar is longer.')
card('🔙', 'Counting on to subtract', 'Count up from the smaller number.',
     'To find a difference, count on from the smaller number to the larger one in easy jumps.',
     f'400 − 173: 173 + 7 = 180, 180 + 20 = 200, 200 + 200 = 400\n7 + 20 + 200 = {400 - 173}',
     'taking the smaller digit from the larger digit in each column: 400 − 173 is not 373.')
Q('L1', 'What is 356 + 231?', 356 + 231, strat='Spot the structure', h='300 + 200 = 500. 50 + 30 = 80. 6 + 1 = 7.\n500 + 80 + 7 = 587.')
Q('L1', 'What is 684 − 452?', 684 - 452, strat='Spot the structure', h='600 − 400 = 200. 80 − 50 = 30. 4 − 2 = 2.\n200 + 30 + 2 = 232.')
Q('L1', 'What is 247 + 136?', 247 + 136, strat='Spot the structure', h='200 + 100 = 300. 40 + 30 = 70. 7 + 6 = 13.\n300 + 70 + 13 = 383.')
Q('L1', 'What is 52 + 39?', 52 + 39, strat='Spot the structure', h='Add 40, then take away 1.\n52 + 40 = 92. 92 − 1 = 91.')
Q('L1', '28 + ☐ = 75. What number goes in the box?', 75 - 28, strat='Bar model', h='Count on from 28 to 75.\n28 + 2 = 30. 30 + 45 = 75.\n2 + 45 = 47.')
Q('L1', 'What is 500 − 120?', 500 - 120, strat='Spot the structure', h='500 − 100 = 400. 400 − 20 = 380.')
Q('L1', 'Is 34 + 25 = 30 + 29 true or false?', 'true' if 34 + 25 == 30 + 29 else 'false', 'word', accept=['true'], wrong=['false'], strat='Spot the structure',
  h='Left side: 34 + 25 = 59.\nRight side: 30 + 29 = 59.\nBoth sides are 59, so it is true.')
Q('L1', 'What is 145 + 55?', 145 + 55, strat='Spot the structure', h='5 + 5 = 10, so 145 + 55 makes a whole hundred.\n145 + 55 = 200.')
Q('L2', '36 + 28 = ☐ + 30. What number goes in the box?', 36 + 28 - 30, strat='Spot the structure',
  h='Left side: 36 + 28 = 64.\nSo ☐ + 30 = 64.\n☐ = 64 − 30 = 34.')
Q('L2', '83 − 47 = 90 − ☐. What number goes in the box?', 90 - (83 - 47), strat='Spot the structure',
  h='Left side: 83 − 47 = 36.\nSo 90 − ☐ = 36.\n☐ = 90 − 36 = 54.')
Q('L2', 'Tom has 245 marbles. He gives 68 marbles to Ben. How many marbles does Tom have left?', 245 - 68, strat='Bar model',
  h='245 − 68: take away 70, then add 2 back.\n245 − 70 = 175. 175 + 2 = 177.', noun=('marble', 'marbles'))
Q('L2', 'A bus has 47 people on it. At a stop, 15 people get off and 28 get on. How many people are on the bus now?', 47 - 15 + 28, strat='Bar model',
  h='47 − 15 = 32.\n32 + 28 = 60.', noun=('person', 'people'))
Q('L2', 'What is 198 + 247?', 198 + 247, strat='Spot the structure', h='198 is 2 less than 200.\n200 + 247 = 447. 447 − 2 = 445.')
Q('L2', 'What number added to 173 makes 400?', 400 - 173, strat='Bar model', h='Count on from 173.\n173 + 7 = 180. 180 + 20 = 200. 200 + 200 = 400.\n7 + 20 + 200 = 227.')
Q('L2', 'Priya read 126 pages on Saturday and 89 pages on Sunday. How many more pages did she read on Saturday?', 126 - 89, strat='Bar model',
  h='Count on from 89 to 126.\n89 + 1 = 90. 90 + 36 = 126.\n1 + 36 = 37.', noun=('page', 'pages'))
Q('L2', '☐ − 45 = 38. What number goes in the box?', 38 + 45, strat='Working backwards', h='Undo "take away 45" by adding 45.\n38 + 45 = 83.')
kt, kd = 124, 18
MC("Kai and Lily have 124 cards between them. Kai has 18 cards more than Lily. How many of the cards are Kai's?", (kt + kd) // 2,
   [((kt + kd) // 2, None), ((kt - kd) // 2, "found Lily's number"), (kt // 2, 'halved the total'), (kt - kd, 'took 18 from the total and stopped'),
    (kt + kd, 'added 18 to the total and stopped')],
   f"Draw two bars. Kai's bar is 18 longer.\nTake away the extra: 124 − 18 = 106.\nShare equally: 106 ÷ 2 = 53. That is Lily.\nKai has 53 + 18 = {(kt + kd) // 2}.", 'Bar model')
MC('☐ + 156 = 200 + 89. What number goes in the box?', 200 + 89 - 156,
   [(200 + 89 - 156, None), (200 + 89 + 156, 'added all three numbers'), (200 + 89, 'gave the value of the right side'),
    (200 - 156, 'left out the 89'), (200 + 89 - 156 + 10, 'made a ten mistake in 289 − 156')],
   'Right side: 200 + 89 = 289.\nSo ☐ + 156 = 289.\n☐ = 289 − 156 = 133.', 'Spot the structure')
bk = 250 - 87 - 96
MC('A book has 250 pages. Sam reads 87 pages on Monday and 96 pages on Tuesday. How many pages are left?', bk,
   [(bk, None), (87 + 96, 'found the pages Sam read'), (250 - 87, 'took away only Monday'), (250 - 96, 'took away only Tuesday'),
    (bk + 10, 'forgot to regroup a ten')],
   f'Pages read: 87 + 96 = 183.\nPages left: 250 − 183 = {bk}.', 'Bar model')
MC('Which number sentence is true?', True,
   [('45 + 38 = 40 + 43', 45 + 38 == 40 + 43, None), ('45 + 38 = 50 + 43', 45 + 38 == 50 + 43, 'added 5 to the 45 but did not take 5 off the 38'),
    ('62 − 17 = 60 − 19', 62 - 17 == 60 - 19, 'took 2 off both numbers: 45 is not 41'),
    ('62 − 17 = 65 − 15', 62 - 17 == 65 - 15, '45 is not 50'), ('45 + 38 = 83 + 5', 45 + 38 == 83 + 5, 'wrote the answer, then added 5 more')],
   'Work out both sides of each.\n45 + 38 = 83 and 40 + 43 = 83. They are equal.\nIn every other sentence the two sides are different.', 'Spot the structure')
sm, df = 128, 45
MC('The difference between two numbers is 45. The smaller number is 128. What is the sum of the two numbers?', sm + sm + df,
   [(sm + sm + df, None), (sm + df, 'found the larger number and stopped'), (sm - df, 'took 45 away from the smaller number'),
    (sm + sm, 'forgot the difference'), (sm + sm + df + df, 'added the difference twice')],
   f'The larger number is 128 + 45 = 173.\nThe sum is 128 + 173 = {sm + sm + df}.', 'Bar model')
MC('I think of a number. I add 64, then I take away 29. I get 100. What was my number?', 100 + 29 - 64,
   [(100 + 29 - 64, None), (100 + 64 - 29, 'did the same steps again instead of undoing them'), (100 + 64 + 29, 'added both numbers'),
    (100 - 64 - 29, 'took away both numbers'), (64 - 29, 'left out the 100')],
   'Work backwards from 100.\nUndo "take away 29": 100 + 29 = 129.\nUndo "add 64": 129 − 64 = 65.', 'Working backwards')

# ============================================================================ Unit 5 Regrouping to 1000+; money (Year 4)
unit(5)
card('➖', 'Regrouping to subtract', 'If the top digit is too small, regroup from the next place.',
     'When you cannot take away in a column, change 1 ten into 10 ones (or 1 hundred into 10 tens) and then subtract.',
     f'702 − 358:\nregroup 7 hundreds 0 tens 2 ones as 6 hundreds 9 tens 12 ones\n= {702 - 358}',
     'taking the smaller digit from the larger digit in each column: 702 − 358 is not 456.')
card('➕', 'Adding large numbers', 'Line up the places and carry when a column makes 10 or more.',
     'Write the numbers with the ones under the ones. When a column adds to 10 or more, carry 1 to the next place.',
     f'{G(2568)} + {G(1754)}\n8 + 4 = 12, carry 1; 6 + 5 + 1 = 12, carry 1; 5 + 7 + 1 = 13, carry 1\n= {G(2568 + 1754)}',
     f'forgetting to carry and writing {G(3212)}.')
card('💵', 'Money and change', 'Count up from the cost to the money you paid.',
     'Dollars and cents: 100 cents = $1. To find change, count up from the price to the amount you paid.',
     f'Pay $20 for something that costs $6.35:\n$6.35 + $0.65 = $7, $7 + $13 = $20\nchange = {M(20 - R("6.35"))}',
     f'mixing up dollars and cents: $13.65 is 13 dollars and 65 cents, not {G(1365)} dollars.')
card('🎯', 'Friendly numbers', 'Round one number to a friendly one, then fix it.',
     'A number close to a whole thousand or hundred is easy to add. Add the friendly number, then take away the extra.',
     f'{G(2998)} + {G(1456)}\n= {G(3000)} + {G(1456)} − 2\n= {G(2998 + 1456)}',
     'adding the friendly number and forgetting to take away the 2.')
Q('L1', 'What is 604 − 279?', 604 - 279, strat='Spot the structure', h='Take away 280, then add 1 back.\n604 − 280 = 324. 324 + 1 = 325.')
Q('L1', f'What is {G(1465)} + {G(2378)}?', 1465 + 2378, strat='Spot the structure',
  h=f'Ones: 5 + 8 = 13, carry 1. Tens: 6 + 7 + 1 = 14, carry 1.\nHundreds: 4 + 3 + 1 = 8. Thousands: 1 + 2 = 3.\nSo it is {G(3843)}.')
Q('L1', 'What is $4.50 + $3.25?', R('4.50') + R('3.25'), 'money', strat='Spot the structure', h='$4 + $3 = $7. 50c + 25c = 75c.\nSo it is $7.75.')
Q('L1', 'How many 5c coins make $1?', R(100, 5), strat='Spot the structure', h='$1 = 100 cents.\n100 ÷ 5 = 20 coins.', noun=('coin', 'coins'))
Q('L1', f'What is {G(2000)} − {G(1345)}?', 2000 - 1345, strat='Bar model',
  h=f'Count on from {G(1345)}: + 5 = {G(1350)}, + 50 = {G(1400)}, + 600 = {G(2000)}.\n5 + 50 + 600 = 655.')
Q('L1', 'Jack pays $10 for a toy that costs $6.40. How much change does he get?', 10 - R('6.40'), 'money', strat='Bar model',
  h='Count up from $6.40: + 60c = $7, + $3 = $10.\nChange: $3.60.')
Q('L1', 'What is 738 + 465?', 738 + 465, strat='Spot the structure', h=f'700 + 400 = {G(1100)}. 30 + 60 = 90. 8 + 5 = 13.\n{G(1100)} + 90 + 13 = {G(1203)}.')
Q('L1', 'Write 245 cents in dollars.', R(245, 100), 'money', strat='Spot the structure', h='100 cents = $1.\n245 cents = 2 dollars and 45 cents = $2.45.')
Q('L2', 'Hana has $20. She buys a book for $8.95 and a pen for $2.30. How much change does she get?', 20 - R('8.95') - R('2.30'), 'money', strat='Bar model',
  h='Spent: $8.95 + $2.30 = $11.25.\nChange: $20 − $11.25 = $8.75.')
Q('L2', f'What is {G(3456)} + {G(1299)}?', 3456 + 1299, strat='Spot the structure',
  h=f'{G(1299)} is 1 less than {G(1300)}.\n{G(3456)} + {G(1300)} = {G(4756)}. {G(4756)} − 1 = {G(4755)}.')
Q('L2', f'A school has {G(1250)} students. 386 go on an excursion. How many students stay at school?', 1250 - 386, strat='Bar model',
  h=f'Count on from 386: + 14 = 400, + 600 = {G(1000)}, + 250 = {G(1250)}.\n14 + 600 + 250 = 864.', noun=('student', 'students'))
Q('L2', 'Yusuf has $15. He wants a game that costs $23.50. How much more money does he need?', R('23.50') - 15, 'money', strat='Bar model',
  h='Count up from $15: + $5 = $20, + $3.50 = $23.50.\n$5 + $3.50 = $8.50.')
Q('L2', f'What is {G(5000)} − {G(2763)}?', 5000 - 2763, strat='Bar model',
  h=f'Count on from {G(2763)}: + 7 = {G(2770)}, + 30 = {G(2800)}, + 200 = {G(3000)}, + {G(2000)} = {G(5000)}.\n7 + 30 + 200 + {G(2000)} = {G(2237)}.')
Q('L2', f'A bakery sold {G(1478)} pies on Saturday and 965 pies on Sunday. How many pies did it sell in the two days?', 1478 + 965, strat='Spot the structure',
  h=f'{G(1478)} + {G(1000)} = {G(2478)}.\n965 is 35 less than {G(1000)}: {G(2478)} − 35 = {G(2443)}.', noun=('pie', 'pies'))
Q('L2', 'Ella buys a sandwich for $5.60 and a juice for $2.85. How much does she spend?', R('5.60') + R('2.85'), 'money', strat='Spot the structure',
  h='$5 + $2 = $7. 60c + 85c = 145c = $1.45.\n$7 + $1.45 = $8.45.')
Q('L2', f'☐ + {G(2750)} = {G(4000)}. What number goes in the box?', 4000 - 2750, strat='Bar model',
  h=f'Count on from {G(2750)}: + 250 = {G(3000)}, + {G(1000)} = {G(4000)}.\n250 + {G(1000)} = {G(1250)}.')
a5 = next(z for z in range(100) if 4 * z + 6 == 98)
MC('Four numbers in a row, like 6, 7, 8 and 9, add up to 98. What is the largest of the four numbers?', a5 + 3,
   [(a5 + 3, None), (a5, 'gave the smallest number'), (a5 + 1, 'about 98 ÷ 4, the middle'), (a5 + 2, 'about 98 ÷ 4, the middle'),
    (a5 + 4, 'counted five numbers in a row')],
   f'The four numbers are ☐, ☐ + 1, ☐ + 2 and ☐ + 3.\nThe extra parts add up to 1 + 2 + 3 = 6. 98 − 6 = 92.\n92 ÷ 4 = {a5}, so the numbers are {a5}, {a5 + 1}, {a5 + 2} and {a5 + 3}.\nThe largest is {a5 + 3}.', 'Bar model', fmt='num')
rb = 50 - 2 * R('12.95') - R('8.50')
MC('Ruby has $50. She buys 2 shirts that cost $12.95 each and a cap for $8.50. How much money does she have left?', rb,
   [(rb, None), (50 - R('12.95') - R('8.50'), 'paid for only one shirt'), (50 - 2 * R('12.95'), 'forgot the cap'),
    (rb + 1, 'forgot to regroup a dollar'), (50 - R('8.50'), 'forgot the shirts')],
   f'Two shirts: $12.95 + $12.95 = $25.90.\nAll three things: $25.90 + $8.50 = $34.40.\nLeft: $50 − $34.40 = {M(rb)}.', 'Bar model', fmt='money')
mx = R('7.75') + R('7.85') + R('4.40')
MC('Max spent $7.85 and then $4.40. He had $7.75 left. How much money did he have at first?', mx,
   [(mx, None), (R('7.75') + R('7.85'), 'added back only the first amount'), (R('7.75') + R('4.40'), 'added back only the second amount'),
    (R('7.85') + R('4.40') - R('7.75'), 'took away the money left instead of adding it'), (mx - 1, 'forgot to carry a dollar from the cents')],
   f'Work backwards: add back what he spent.\n$7.75 + $4.40 = $12.15.\n$12.15 + $7.85 = {M(mx)}.', 'Working backwards', fmt='money')
tk = R('8.50') + 2 * R('4.75')
MC('Cinema tickets cost $8.50 for an adult and $4.75 for a child. How much do 1 adult and 2 children pay?', tk,
   [(tk, None), (R('8.50') + R('4.75'), 'paid for only one child'), (2 * R('8.50') + R('4.75'), 'paid for 2 adults and 1 child'),
    (tk - 1, 'forgot to carry a dollar from the cents'), (tk + 1, 'carried a dollar too many')],
   f'Two children: $4.75 + $4.75 = $9.50.\nAdd the adult: $9.50 + $8.50 = {M(tk)}.', 'Bar model', fmt='money')
md = next(d for d in range(10) if 4062 + 100 * d + 1358 == 6020)
MC('One digit is missing: 4☐62 + 1358 = 6020. What is the missing digit?'.replace('1358', G(1358)).replace('6020', G(6020)), md,
   [(md, None), (md - 1, 'did not carry the 1 from the tens'), (md + 1, 'carried 1 twice'), (md - 2, 'took 2 from 6 in the hundreds'),
    (2, 'used the hundreds digit of the answer')],
   f'{G(6020)} − {G(1358)} = {G(6020 - 1358)}.\nSo 4☐62 is {G(4662)} and the missing digit is {md}.', 'Guess and check')
tt = R('3.95') + R('2.10') + R('4.05')
MC('What is the total cost of $3.95, $2.10 and $4.05?', tt,
   [(tt, None), (tt - 1, 'forgot to carry a dollar from the cents'), (tt + 1, 'carried a dollar too many'), (tt - R('0.10'), 'left out the 10 cents'),
    (tt + R('0.10'), 'counted the 10 cents twice')],
   f'Add the friendly pair first: $3.95 + $4.05 = $8.\nThen $8 + $2.10 = {M(tt)}.', 'Spot the structure', fmt='money')

# ============================================================================ Unit 6 Patterns; facts of 2, 4, 5, 10 (Year 3)
unit(6)
card('✖️', 'Facts of 2, 4, 5 and 10', 'Double for 2s; double again for 4s; half of 10s for 5s.',
     'To times by 2, double. To times by 4, double and double again. To times by 5, times by 10 and halve.',
     f'4 × 9: double 9 = 18, double 18 = {4 * 9}\n5 × 8: 10 × 8 = 80, half of 80 = {5 * 8}',
     'mixing up the facts: 4 × 9 is not 32.')
card('🔢', 'Number patterns', 'Find the rule, then use it to find the next number.',
     'Look at how each number changes to get the next one. That is the rule.',
     f'7, 12, 17, 22, …\nthe rule is "add 5", so the next number is {22 + 5}',
     'saying the rule is "add 7" because the pattern starts at 7.')
card('➗', 'Sharing and remainders', 'Share equally; what is left over is the remainder.',
     'Division shares into equal groups. In a word problem, think about what the remainder means.',
     f'22 children, 4 at each table:\n22 ÷ 4 = 5 remainder 2\nthe 2 children left need a table too, so {(22 + 3) // 4} tables',
     'answering 5 tables, so 2 children have nowhere to sit.')
Q('L1', 'What is 5 × 6?', 5 * 6, strat='Spot the structure', h='10 × 6 = 60. Half of 60 is 30.\nSo 5 × 6 = 30.')
Q('L1', 'What is 4 × 8?', 4 * 8, strat='Spot the structure', h='Double 8 = 16. Double 16 = 32.\nSo 4 × 8 = 32.')
Q('L1', 'What is 2 × 9?', 2 * 9, strat='Spot the structure', h='Double 9 = 18.')
Q('L1', 'What is 10 × 7?', 10 * 7, strat='Spot the structure', h='10 × 7: the 7 moves one place left.\n10 × 7 = 70.')
Q('L1', 'What is 40 ÷ 5?', R(40, 5), strat='Spot the structure', h='Think: 5 × ☐ = 40.\n5 × 8 = 40, so 40 ÷ 5 = 8.')
Q('L1', 'What is 24 ÷ 4?', R(24, 4), strat='Spot the structure', h='Think: 4 × ☐ = 24.\n4 × 6 = 24, so 24 ÷ 4 = 6.')
Q('L1', 'What number comes next: 4, 8, 12, 16, ☐?', 16 + 4, strat='Spot the structure', h='The rule is "add 4".\n16 + 4 = 20.')
Q('L1', 'What is 20 ÷ 2?', R(20, 2), strat='Spot the structure', h='Half of 20 is 10.\nSo 20 ÷ 2 = 10.')
Q('L2', 'What number comes next: 3, 7, 11, 15, ☐?', 15 + 4, strat='Spot the structure', h='Each number is 4 more than the one before.\n15 + 4 = 19.')
Q('L2', 'Each bike has 2 wheels. How many wheels are on 7 bikes?', 2 * 7, strat='Draw a diagram', h='7 bikes × 2 wheels.\nDouble 7 = 14.', noun=('wheel', 'wheels'))
Q('L2', '50 stickers are shared equally among 5 children. How many stickers does each child get?', R(50, 5), strat='Draw a diagram', h='50 ÷ 5: think 5 × ☐ = 50.\n5 × 10 = 50, so each child gets 10.', noun=('sticker', 'stickers'))
Q('L2', 'What number comes next: 60, 55, 50, ☐?', 50 - 5, strat='Spot the structure', h='The rule is "take away 5".\n50 − 5 = 45.')
Q('L2', 'Pens come in packs of 4. How many packs make 32 pens?', R(32, 4), strat='Draw a diagram', h='32 ÷ 4: think 4 × ☐ = 32.\n4 × 8 = 32, so 8 packs.', noun=('pack', 'packs'))
Q('L2', '4 × ☐ = 36. What number goes in the box?', R(36, 4), strat='Working backwards', h='36 ÷ 4: double 9 = 18, double 18 = 36.\nSo 4 × 9 = 36 and the box is 9.')
Q('L2', 'The rule is "double the number". The pattern starts 3, 6, 12. What number comes next?', 12 * 2, strat='Spot the structure', h='Double 12 = 24.')
Q('L2', 'How many 10c coins make $4?', R(400, 10), strat='Spot the structure', h='$1 is ten 10c coins.\n$4 is 4 × 10 = 40 coins.', noun=('coin', 'coins'))
ch, per = 27, 5
MC('Each car can take 5 children. 27 children go on an excursion. What is the smallest number of cars they need?', -(-ch // per),
   [(-(-ch // per), None), (ch // per, 'left out the remainder: 2 children have no car'), (ch % per, 'gave the remainder'),
    (ch * per, 'multiplied instead of dividing'), (ch - per, 'took away instead of dividing')],
   f'27 ÷ 5 = 5 remainder 2.\n5 cars take 25 children. The 2 children left need one more car.\nSo they need {-(-ch // per)} cars.', 'Think about the remainder')
cc, bx = 35, 4
MC('A box holds 4 cupcakes. Jack has 35 cupcakes. How many boxes can he fill completely?', cc // bx,
   [(cc // bx, None), (-(-cc // bx), 'counted a box that is not full'), (cc % bx, 'gave the remainder'), (cc * bx, 'multiplied instead of dividing'),
    (cc - bx, 'took away instead of dividing')],
   f'35 ÷ 4 = 8 remainder 3.\n8 boxes are full and 3 cupcakes are left over.\nSo he fills {cc // bx} boxes.', 'Think about the remainder')
t10 = 5 + 9 * 4
MC('A pattern goes 5, 9, 13, 17, … What is the 10th number in the pattern?', t10,
   [(t10, None), (10 * 4 + 5, 'added 4 ten times instead of nine times'), (10 * 4, 'used 10 × 4 and forgot the start'), (5 + 8 * 4, 'stopped at the 9th number'),
    (5 + 4 * 4, 'stopped at the 5th number')],
   f'The rule is "add 4". From the 1st to the 10th number there are 9 steps.\n9 × 4 = 36. 5 + 36 = {t10}.', 'Spot the structure')
nm = 5 * 7 + 3
MC('I share my number into 5 equal groups. There are 7 in each group and 3 left over. What is my number?', nm,
   [(nm, None), (5 * 7, 'forgot the 3 left over'), (5 * 7 - 3, 'took the 3 away'), (5 + 7 + 3, 'added the numbers'), (5 + 7, 'added 5 and 7')],
   f'5 groups of 7 = 35.\nAdd the 3 left over: 35 + 3 = {nm}.', 'Working backwards')
lg = 6 * 4 + 5 * 2
MC('How many legs do 6 dogs and 5 birds have altogether?', lg,
   [(lg, None), (11 * 4, 'gave every animal 4 legs'), (11 * 2, 'gave every animal 2 legs'), (6 + 5, 'counted heads, not legs'), (6 * 5, 'multiplied 6 by 5')],
   f'Dogs: 6 × 4 = 24 legs. Birds: 5 × 2 = 10 legs.\n24 + 10 = {lg}.', 'Draw a diagram')
sh = 40 // 4
MC('Shape 1 is made from 4 sticks. Each new shape uses 4 more sticks than the one before. Which shape uses 40 sticks?', sh,
   [(sh, None), (sh - 1, 'counted one shape too few'), (sh + 1, 'counted one shape too many'), (40 - 4, 'took 4 away from 40'), (40 * 4, 'multiplied instead of dividing')],
   f'Shape 1 uses 4, shape 2 uses 8, shape 3 uses 12: shape n uses 4 × n sticks.\n4 × ☐ = 40, so ☐ = {sh}.', 'Spot the structure')

# ============================================================================ Unit 7 All facts to 10 × 10; division (Year 4)
unit(7)
card('🧠', 'Using facts you know', 'Build a hard fact from an easy one.',
     'Use a fact you know: double it, or add or take one more group.',
     f'6 × 8: 3 × 8 = 24, double it\n= {6 * 8}',
     'saying 6 × 8 = 46. Check: 5 × 8 = 40 and one more 8 is 48.')
card('🔄', 'Multiplication and division go together', 'Every × fact gives two ÷ facts.',
     'If you know a times fact, you also know the division facts that undo it.',
     f'7 × 8 = 56\nso 56 ÷ 8 = {56 // 8} and 56 ÷ 7 = {56 // 7}',
     'dividing the wrong way round: 8 ÷ 56 is not 7.')
card('🔙', 'Working backwards', 'Undo each step in reverse order.',
     'When you know the end of a puzzle, start there. Undo the last step first.',
     f'I times a number by 4 and add 3. I get 31.\nundo + 3: 31 − 3 = 28\nundo × 4: 28 ÷ 4 = {28 // 4}',
     'undoing the steps in the wrong order: 31 ÷ 4 first does not work.')
Q('L1', 'What is 6 × 7?', 6 * 7, strat='Spot the structure', h='5 × 7 = 35, and one more 7 is 42.')
Q('L1', 'What is 9 × 6?', 9 * 6, strat='Spot the structure', h='10 × 6 = 60, take away one 6.\n60 − 6 = 54.')
Q('L1', 'What is 8 × 8?', 8 * 8, strat='Spot the structure', h='4 × 8 = 32. Double it: 64.')
Q('L1', 'What is 56 ÷ 7?', R(56, 7), strat='Spot the structure', h='Think: 7 × ☐ = 56.\n7 × 8 = 56, so 56 ÷ 7 = 8.')
Q('L1', 'What is 81 ÷ 9?', R(81, 9), strat='Spot the structure', h='Think: 9 × ☐ = 81.\n9 × 9 = 81, so 81 ÷ 9 = 9.')
Q('L1', 'What is 7 × 3?', 7 * 3, strat='Spot the structure', h='3 × 7 = 7 + 7 + 7 = 21.')
Q('L1', 'What is 42 ÷ 6?', R(42, 6), strat='Spot the structure', h='Think: 6 × ☐ = 42.\n6 × 7 = 42, so 42 ÷ 6 = 7.')
Q('L1', 'What is 9 × 7?', 9 * 7, strat='Spot the structure', h='10 × 7 = 70, take away one 7.\n70 − 7 = 63.')
Q('L2', 'There are 54 chairs in rows of 9. How many rows are there?', R(54, 9), strat='Draw a diagram', h='54 ÷ 9: think 9 × ☐ = 54.\n9 × 6 = 54, so there are 6 rows.', noun=('row', 'rows'))
Q('L2', 'A box has 8 rows of 7 chocolates. Liam eats 5 chocolates. How many are left?', 8 * 7 - 5, strat='Draw a diagram', h='8 × 7 = 56.\n56 − 5 = 51.', noun=('chocolate', 'chocolates'))
Q('L2', '☐ × 8 = 72. What number goes in the box?', R(72, 8), strat='Working backwards', h='72 ÷ 8: think 8 × ☐ = 72.\n8 × 9 = 72, so the box is 9.')
Q('L2', 'Arjun has 3 bags of 9 apples and 4 loose apples. How many apples does he have?', 3 * 9 + 4, strat='Draw a diagram', h='3 × 9 = 27.\n27 + 4 = 31.', noun=('apple', 'apples'))
Q('L2', '7 × 9 = 63. Use this fact to find 63 ÷ 9.', R(63, 9), strat='Spot the structure', h='63 ÷ 9 asks: 9 times what is 63?\n7 × 9 = 63, so 63 ÷ 9 = 7.')
Q('L2', 'Muffins cost $4 each. How many muffins can you buy with $32?', R(32, 4), strat='Draw a diagram', h='32 ÷ 4: think 4 × ☐ = 32.\n4 × 8 = 32, so you can buy 8 muffins.', noun=('muffin', 'muffins'))
Q('L2', 'A garden has 7 rows of 6 plants and 2 more rows of 6 plants. How many plants are there?', 7 * 6 + 2 * 6, strat='Spot the structure',
  h='7 rows + 2 rows = 9 rows of 6.\n9 × 6 = 54.', noun=('plant', 'plants'))
Q('L2', '50 marbles are shared equally among 7 children. How many marbles are left over?', 50 % 7, strat='Think about the remainder',
  h='7 × 7 = 49, and 7 × 8 = 56 is too many.\nEach child gets 7, using 49 marbles.\n50 − 49 = 1 left over.', noun=('marble', 'marbles'))
w7 = (51 + 5) // 7
MC("Ella thinks of a number. She multiplies it by 7 and then subtracts 5. The result is 51. What was Ella's number?", w7,
   [(w7, None), (51 + 5, 'undid "take away 5" but forgot to divide by 7'), (51 * 7 - 5, 'did the steps forwards again'),
    ((51 + 5) * 7, 'multiplied by 7 instead of dividing'), (51 // 7, 'divided first and left out the 5')],
   f'Work backwards from 51.\nUndo "take away 5": 51 + 5 = 56.\nUndo "multiply by 7": 56 ÷ 7 = {w7}.', 'Working backwards')
lu = 60 // 5
MC('Lucas and his 4 friends share 60 stickers equally. How many stickers does each person get?', lu,
   [(lu, None), (60 // 4, 'forgot to count Lucas'), (60 - 4, 'took away 4'), (60 * 5, 'multiplied instead of dividing'), (60 // 3, 'shared among 3 people')],
   f'Lucas and 4 friends make 5 people.\n60 ÷ 5 = {lu}.', 'Draw a diagram')
dn = 8 * 7 + 3
MC('A number divided by 8 gives 7, with 3 left over. What is the number?', dn,
   [(dn, None), (8 * 7, 'forgot the 3 left over'), (8 * 7 - 3, 'took the 3 away'), (8 + 7 + 3, 'added the numbers'), (7 * 3, 'multiplied 7 by 3')],
   f'8 groups of 7 = 56.\nAdd the 3 left over: 56 + 3 = {dn}.', 'Working backwards')
both = [z for z in range(21, 40) if z % 6 == 0 and z % 9 == 0]
MC('Which number is in both the 6 times table and the 9 times table, and is between 20 and 40?', both[0],
   [(both[0], None), (18, 'in both tables, but not between 20 and 40'), (27, 'in the 9 times table only'), (24, 'in the 6 times table only'),
    (30, 'in the 6 times table only')],
   f'6s between 20 and 40: 24, 30, 36.\n9s between 20 and 40: 27, 36.\nThe number in both lists is {both[0]}.', 'List systematically')
es = 9 * 8 - 65
MC('A theatre has 9 rows of 8 seats. 65 people sit down. How many seats are empty?', es,
   [(es, None), (9 * 8, 'gave the number of seats'), (9 * 8 + 65, 'added the people'), (80 - 65, 'used 80 seats instead of 72'), (8, 'gave the seats in one row')],
   f'Seats: 9 × 8 = 72.\nEmpty: 72 − 65 = {es}.', 'Draw a diagram')
eg = -(-50 // 6)
MC('Eggs come in cartons of 6. A café needs 50 eggs. How many cartons must it buy?', eg,
   [(eg, None), (50 // 6, 'left out the remainder: 2 eggs short'), (50 % 6, 'gave the remainder'), (50 * 6, 'multiplied instead of dividing'), (50 - 6, 'took away instead of dividing')],
   f'50 ÷ 6 = 8 remainder 2.\n8 cartons hold 48 eggs, which is 2 short.\nSo the café must buy {eg} cartons.', 'Think about the remainder')

# ============================================================================ Unit 8 Related multiples; missing values (Year 4)
unit(8)
card('👯', '3s and 6s', 'Each 6s fact is double the 3s fact.',
     'The 6 times table is double the 3 times table. If you know 3 × 7, double it to get 6 × 7.',
     f'3 × 7 = 21\nso 6 × 7 = 21 + 21 = {6 * 7}',
     'adding 3 instead of doubling: 6 × 7 is not 24.')
card('☐', 'Missing numbers', 'Use the opposite operation to find the box.',
     'To find a missing number in a times sentence, divide. In a division sentence, multiply.',
     f'☐ × 6 = 54\n☐ = 54 ÷ 6 = {54 // 6}',
     'taking away instead of dividing: 54 − 6 = 48 is not the box.')
card('📈', 'Scaling up', 'If you have 3 times as many, you pay 3 times as much.',
     'When things come in groups, find how many groups you need, then times the price of one group.',
     f'4 apples cost $3. How much for 12 apples?\n12 is 3 groups of 4, so 3 × $3 = {M(3 * 3)}',
     f'adding instead of multiplying: 12 apples are {12 // 4} groups of 4, so the cost is {12 // 4} × $3 = {M(12 // 4 * 3)}, not $3 + ${12 - 4} = {M(3 + 12 - 4)}.')
Q('L1', '☐ × 3 = 27. What number goes in the box?', R(27, 3), strat='Working backwards', h='27 ÷ 3: think 3 × ☐ = 27.\n3 × 9 = 27, so the box is 9.')
Q('L1', '6 × ☐ = 48. What number goes in the box?', R(48, 6), strat='Working backwards', h='48 ÷ 6: think 6 × ☐ = 48.\n6 × 8 = 48, so the box is 8.')
Q('L1', 'What number comes next: 3, 6, 9, 12, ☐?', 12 + 3, strat='Spot the structure', h='Count by 3s: 12 + 3 = 15.')
Q('L1', 'What number is missing: 6, 12, 18, ☐, 30?', 18 + 6, strat='Spot the structure', h='Count by 6s: 18 + 6 = 24.')
Q('L1', '42 ÷ ☐ = 6. What number goes in the box?', R(42, 6), strat='Working backwards', h='6 times what is 42?\n6 × 7 = 42, so the box is 7.')
Q('L1', '4 × 6 = 24. Use this fact to find 8 × 6.', 8 * 6, strat='Spot the structure', h='8 is double 4, so 8 × 6 is double 24.\n24 + 24 = 48.')
Q('L1', '☐ ÷ 3 = 6. What number goes in the box?', 3 * 6, strat='Working backwards', h='Undo "÷ 3" by multiplying by 3.\n6 × 3 = 18.')
Q('L1', 'What is the 5th number when you count by 6s: 6, 12, …?', 5 * 6, strat='Spot the structure', h='The 5th number is 5 × 6 = 30.')
Q('L2', '3 × 7 = 21. Use this fact to find 6 × 7.', 6 * 7, strat='Spot the structure', h='6 is double 3, so 6 × 7 is double 21.\n21 + 21 = 42.')
Q('L2', '6 × 9 = 54. Use this fact to find 12 × 9.', 12 * 9, strat='Spot the structure', h='12 is double 6, so 12 × 9 is double 54.\n54 + 54 = 108.')
Q('L2', 'Apples cost $3 for 4. How much do 16 apples cost?', R(16, 4) * 3, 'money', strat='Scaling', h='16 apples is 4 groups of 4.\n4 × $3 = $12.')
Q('L2', '☐ × 4 = 6 × 6. What number goes in the box?', R(36, 4), strat='Spot the structure', h='Right side: 6 × 6 = 36.\n☐ × 4 = 36, so ☐ = 36 ÷ 4 = 9.')
Q('L2', '48 ÷ ☐ = 4 × 2. What number goes in the box?', R(48, 8), strat='Spot the structure', h='Right side: 4 × 2 = 8.\n48 ÷ ☐ = 8, so ☐ = 48 ÷ 8 = 6.')
Q('L2', 'A recipe uses 3 eggs for 1 cake. How many eggs are needed for 7 cakes?', 3 * 7, strat='Scaling', h='7 cakes × 3 eggs.\n7 × 3 = 21.', noun=('egg', 'eggs'))
m36 = [z for z in range(51, 60) if z % 3 == 0 and z % 6 == 0]
Q('L2', 'Which number between 50 and 60 is a multiple of both 3 and 6?', m36[0], strat='List systematically', h='Multiples of 6 between 50 and 60: 54.\nEvery multiple of 6 is a multiple of 3 too.\nSo the number is 54.')
Q('L2', '☐ − 9 = 3 × 8. What number goes in the box?', 3 * 8 + 9, strat='Working backwards', h='Right side: 3 × 8 = 24.\n☐ − 9 = 24, so ☐ = 24 + 9 = 33.')
sk = R(20, 5) * 3
MC('Stickers cost $3 for 5. How much do 20 stickers cost?', sk,
   [(sk, None), (20 * 3, 'paid $3 for each sticker'), (R(20, 5), 'found the number of packs, not the cost'), (5 * 3, 'multiplied 5 by 3'),
    (20 + 3, 'added 20 and 3')],
   f'20 stickers is 4 packs of 5 (20 ÷ 5 = 4).\n4 × $3 = {M(sk)}.', 'Scaling', fmt='money')
MC('6 × 7 = 42. Which of these is also equal to 42?', 42,
   [('3 × 14', 3 * 14, None), ('12 × 4', 12 * 4, 'doubled the 6 but did not halve the 7'), ('2 × 24', 2 * 24, 'this is 48'),
    ('3 × 12', 3 * 12, 'halved the 6 but did not double the 7'), ('6 × 6', 6 * 6, 'this is 36')],
   'Halve one number and double the other: the answer stays the same.\nHalve 6 → 3, double 7 → 14.\n3 × 14 = 42.', 'Spot the structure')
x6 = R(9 * 4, 6)
MC('A number times 6 is the same as 9 times 4. What is the number?', x6,
   [(x6, None), (9 * 4, 'found 9 × 4 and stopped'), (6 * 4, 'multiplied 6 by 4'), (9 * 6, 'multiplied 9 by 6'), (9 * 4 - 6, 'took away 6 instead of dividing')],
   f'9 × 4 = 36.\n☐ × 6 = 36, so ☐ = 36 ÷ 6 = {x6}.', 'Write an equation')
lc = 48 // 4
MC('Mia and Leo share 48 cards. For every 1 card Leo gets, Mia gets 3 cards. How many cards does Leo get?', lc,
   [(lc, None), (3 * lc, "found Mia's cards"), (48 // 3, 'shared into 3 parts, not 4'), (48 // 2, 'shared into 2 equal parts'), (48 - 3, 'took away 3')],
   f'Each share is 1 card for Leo and 3 for Mia: 4 cards.\n48 ÷ 4 = {lc} shares, so Leo gets {lc} cards.', 'Bar model')
b8 = R(7 * 8 + 16, 8)
MC('8 × ☐ = 7 × 8 + 16. What number goes in the box?', b8,
   [(b8, None), (7 * 8 + 16, 'gave the value of the right side'), (7, 'left out the + 16'), (b8 + 1, 'counted 16 as 3 eights'), (7 + 16, 'added 7 and 16')],
   f'Right side: 7 × 8 = 56, and 56 + 16 = 72.\n8 × ☐ = 72, so ☐ = 72 ÷ 8 = {b8}.\nOr think: 16 is 2 eights, so 7 + 2 = 9 eights.', 'Spot the structure')
c34 = [z for z in range(13, 100) if z % 3 == 0 and z % 4 == 0]
MC('12 is in both the 3 times table and the 4 times table. What is the next number that is in both?', c34[0],
   [(c34[0], None), (12, 'gave 12 again'), (c34[1], 'skipped a number'), (3 + 4, 'added 3 and 4'), (18, 'in the 3 times table only')],
   f'3s after 12: 15, 18, 21, 24.\n4s after 12: 16, 20, 24.\nThe first number in both lists is {c34[0]}.', 'List systematically')

# ============================================================================ Phase 3a-2 helpers (units 9-16)
def F(v):
    """A fraction as the questions write it: 3/4, 2 (a whole number stays whole)."""
    v = R(v); return str(v.p) if v.q == 1 else f'{v.p}/{v.q}'
def MX(v):
    """A mixed number: 1 3/4 (a proper fraction stays 3/4, a whole number stays 2)."""
    v = R(v); w_, r_ = divmod(v.p, v.q)
    return str(w_) if r_ == 0 else (f'{w_} ' if w_ else '') + f'{r_}/{v.q}'
UNIT_WORD = {'cm': ('centimetre', 'centimetres'), 'm': ('metre', 'metres'), 'mm': ('millimetre', 'millimetres')}
def sq_area(rows):
    """The area of a squares shape from its rows: a full cell 1, a half cell 1/2."""
    return sum(R(1) if c == '#' else R(1, 2) for r_ in rows for c in r_ if c != '.')
def sq_rot(cells):
    """A set of (row, col) cells turned a quarter turn clockwise, moved back to row 0 and column 0."""
    h_ = max(r_ for r_, _ in cells) + 1
    out = {(c, h_ - 1 - r_) for r_, c in cells}; mr, mc = min(r_ for r_, _ in out), min(c for _, c in out)
    return {(r_ - mr, c - mc) for r_, c in out}
def sq_rows(cells, w, h, dr=0, dc=0, grid=None):
    """Put a set of (row, col) cells into a w × h squares grid at (dr, dc); grid: rows to add them to."""
    g = [list(r_) for r_ in (grid or ['.' * w] * h)]
    for r_, c in cells:
        assert g[r_ + dr][c + dc] == '.', (r_, c); g[r_ + dr][c + dc] = '#'
    return [''.join(r_) for r_ in g]
COLS = 'ABCDEFGH'
def cell_move(cell, right=0, up=0):
    """A grid map cell moved right and up (negative: left and down)."""
    return COLS[COLS.index(cell[0]) + right] + str(int(cell[1:]) + up)
DIRS = ['north', 'east', 'south', 'west']
def turn(face, quarters):
    """The direction faced after a number of quarter turns (positive clockwise, negative anticlockwise)."""
    return DIRS[(DIRS.index(face) + quarters) % 4]
def hands_angle(h):
    """The smaller angle between the hands of a clock at h o'clock, in degrees (for classifying only, never shown)."""
    a_ = (30 * h) % 360; return min(a_, 360 - a_)
def angle_kind(deg):
    return 'acute' if deg < 90 else 'right angle' if deg == 90 else 'obtuse' if deg < 180 else 'straight angle' if deg == 180 else 'reflex'
def NLF(lo, hi, step, den, every=None, need='R', ask=None, pts=None, fmt='frac'):
    """A number line in fractions (docs/figures-2b2.md 2a): tick numbers as fractions or mixed numbers."""
    f = NL(lo, hi, step, every=every, need=need, ask=ask, pts=pts); f['fmt'] = fmt; f['den'] = den
    return f
def FR(model, parts, shade, need='R'):
    return {'t': 'fraction', 'need': need, 'model': model, 'parts': parts, 'shade': shade}
def GM(cols, rows, marks=None, route=None, compass=False, need='R'):
    f = {'t': 'gridmap', 'need': need, 'cols': cols, 'rows': rows}
    if marks: f['marks'] = [{'at': a_, 'l': l_} for a_, l_ in marks]
    if route: f['route'] = route
    if compass: f['compass'] = True
    return f
def SQ(w, h, shapes, unit=None, line=None, need='R'):
    f = {'t': 'squares', 'need': need, 'w': w, 'h': h, 'shapes': [({'rows': s_[0], 'l': s_[1]} if isinstance(s_, tuple) else {'rows': s_}) for s_ in shapes]}
    if line: f['line'] = line
    if unit: f['unit'] = unit
    return f

# ============================================================================ Unit 9 Unit fractions on a number line (Year 3)
unit(9)
card('🍕', 'Unit fractions', 'One whole cut into equal parts: each part is a unit fraction.',
     'Cut one whole into equal parts. If there are 5 equal parts, each part is one fifth, written 1/5. The parts must all be the same size.',
     f'A strip is cut into 5 equal parts.\nEach part is {F(R(1, 5))} of the strip.\n5 fifths make 1 whole: 5 × {F(R(1, 5))} = {F(5 * R(1, 5))}',
     'calling the parts fifths when they are not all the same size.')
card('⚖️', 'Comparing unit fractions', 'More parts means smaller parts.',
     'The more equal parts a whole is cut into, the smaller each part is. So one third is larger than one fifth.',
     f'Which is larger, 1/3 or 1/5?\nThirds: the whole is cut into 3 equal parts.\nFifths: the same whole is cut into 5 equal parts.\nFewer parts are bigger parts, so {F(max(R(1, 3), R(1, 5)))} is larger',
     'thinking 1/5 is larger than 1/3 because 5 is larger than 3.')
card('📏', 'Fractions on a number line', 'Count the equal gaps from 0.',
     'Split the line from 0 to 1 into equal gaps. With 4 gaps, each gap is one quarter. A point 3 gaps from 0 is at 3/4.',
     f'0 to 1 in quarters; the point is 3 gaps from 0\n= 3 × {F(R(1, 4))}\n= {F(3 * R(1, 4))}',
     'counting the ticks instead of the gaps, and getting one too many.')
card('🍬', 'A fraction of a group', 'To find one third of a group, share it into 3 equal groups.',
     'One third of a group is one of 3 equal shares. Divide by the bottom number of the unit fraction.',
     f'1/3 of 12 stickers:\n12 ÷ 3 = {12 // 3}\nSo 1/3 of 12 is {12 // 3} stickers',
     'multiplying 12 by 3 instead of sharing 12 into 3 equal groups.')
Q('L1', 'How many thirds make one whole?', R(1) / R(1, 3), strat='Spot the structure', noun=('third', 'thirds'),
  h='One whole cut into 3 equal parts gives 3 thirds.\nSo 3 thirds make one whole.')
Q('L1', 'A pizza is cut into 5 equal slices. What fraction of the pizza is one slice?', R(1, 5), 'frac', strat='Draw a diagram',
  fig=FR('circle', 5, 1, need='H'), h='There are 5 equal slices.\nOne slice is 1 of 5 equal parts.\nSo it is 1/5 of the pizza.')
Q('L1', 'The number line goes from 0 to 1 in quarters. What fraction is at the question mark?', 3 * R(1, 4), 'frac', strat='Number line',
  fig=NLF(0, 1, '1/4', 4, every=4, ask=['3/4']), h='From 0 to 1 there are 4 equal gaps, so each gap is 1/4.\nThe question mark is 3 gaps from 0.\nSo it is 3/4.')
Q('L1', 'Which is larger, 1/2 or 1/4?', max(R(1, 2), R(1, 4)), 'frac', strat='Draw a diagram',
  h='Halves: 2 equal parts. Quarters: 4 equal parts of the same whole.\nFewer parts are bigger parts.\nSo 1/2 is larger.')
Q('L1', 'A ribbon is cut into 2 equal pieces. What is each piece called?', 'a half', 'word', accept=['half', 'a half', 'one half', '1/2', 'one-half'],
  wrong=['a quarter', 'a third'], strat='Draw a diagram', h='One whole cut into 2 equal parts gives 2 halves.\nSo each piece is a half.')
Q('L1', 'How many halves are in 2 wholes?', 2 / R(1, 2), strat='Spot the structure', noun=('half', 'halves'),
  h='1 whole is 2 halves.\nSo 2 wholes are 2 × 2 = 4 halves.')
Q('L1', 'A cake is cut into 3 equal pieces. Ben eats 1 piece. What fraction of the cake does he eat?', R(1, 3), 'frac', strat='Draw a diagram',
  h='There are 3 equal pieces.\nBen eats 1 of the 3 pieces.\nSo he eats 1/3 of the cake.')
Q('L1', 'The bar is cut into equal parts. What fraction of the bar is shaded?', R(2, 5), 'frac', strat='Draw a diagram',
  fig=FR('bar', 5, 2), h='Count the equal parts: there are 5, so each part is 1/5.\n2 parts are shaded.\nSo 2/5 of the bar is shaded.')
Q('L2', 'Which is smaller, 1/3 or 1/4?', min(R(1, 3), R(1, 4)), 'frac', strat='Draw a diagram',
  h='Thirds: 3 equal parts. Quarters: 4 equal parts of the same whole.\nMore parts are smaller parts.\nSo 1/4 is smaller.')
Q('L2', 'A rope is 20 m long. It is cut into 4 equal pieces. How long is each piece?', R(20, 4), 'len', unit='m', strat='Bar model',
  h='Each piece is 1/4 of the rope.\n20 ÷ 4 = 5.\nSo each piece is 5 m long.')
Q('L2', 'There are 30 children in a class. One third of them walk to school. How many children walk to school?', R(30, 3), strat='Bar model',
  noun=('child', 'children'), h='One third means 1 of 3 equal groups.\n30 ÷ 3 = 10.\nSo 10 children walk to school.')
Q('L2', 'Put 1/2, 1/5 and 1/3 in order from smallest to largest. Which fraction is in the middle?', sorted([R(1, 2), R(1, 5), R(1, 3)])[1], 'frac', strat='Number line',
  h='More parts are smaller parts.\nFifths are smallest, then thirds, then halves: 1/5, 1/3, 1/2.\nThe middle one is 1/3.')
Q('L2', 'The number line from 0 to 1 is cut into fifths. What fraction is at point P?', R(3, 5), 'frac', strat='Number line',
  fig=NLF(0, 1, '1/5', 5, every=5, pts=[{'v': '3/5', 'l': 'P'}]), h='From 0 to 1 there are 5 equal gaps, so each gap is 1/5.\nP is 3 gaps from 0.\nSo P is at 3/5.')
Q('L2', 'Sam eats 1/4 of a pie. What fraction of the pie is left?', 1 - R(1, 4), 'frac', strat='Use the complement',
  h='The whole pie is 4 quarters.\nSam eats 1 quarter.\n4 − 1 = 3, so 3/4 of the pie is left.')
Q('L2', 'How many thirds are in 2 wholes?', 2 / R(1, 3), strat='Spot the structure', noun=('third', 'thirds'),
  h='1 whole is 3 thirds.\nSo 2 wholes are 2 × 3 = 6 thirds.')
Q('L2', 'Lily has 12 stickers. She gives 1/3 of them to Omar. How many stickers does she have left?', 12 - R(12, 3), strat='Bar model',
  noun=('sticker', 'stickers'), h='1/3 of 12 is 12 ÷ 3 = 4.\nShe gives away 4 stickers.\n12 − 4 = 8 stickers left.')
bk9 = R(7) / R(1, 3)
MC('Ella spends 1/3 of her money on a book. The book costs $7. How much money did she have at first?', bk9,
   [(bk9, None), (R(7), 'gave the cost of the book'), (bk9 - 7, 'gave the money left after the book'), (R(7 + 3), 'added 3 to 7'),
    (R(7 * 4), 'multiplied by 4, as if the book were 1/4')],
   'The book is 1 of 3 equal parts of her money.\n1 part = $7, so 3 parts = 3 × $7 = $21.', 'Working backwards', fmt='money')
ck = R(5); left9 = R(ck - 1 - 2, ck)
MC('A cake is cut into 5 equal pieces. Mia eats 1 piece and Ravi eats 2 pieces. What fraction of the cake is left?', left9,
   [(left9, None), (R(3, 5), 'gave the fraction eaten'), (R(4, 5), "took away only Mia's piece"), (R(2, 3), 'compared the pieces left with the pieces eaten'),
    (R(1, 2), 'thought 2 pieces left means one half')],
   'The cake is 5 fifths.\nMia and Ravi eat 1 + 2 = 3 pieces.\n5 − 3 = 2 pieces left, so 2/5 is left.', 'Bar model', fmt='frac')
fj, sj = R(1) / R(1, 4), R(1) / R(1, 2)
MC('A frog jumps from 0 to 1 on a number line in jumps of 1/4. A snail goes from 0 to 1 in jumps of 1/2. How many more jumps does the frog make than the snail?', fj - sj,
   [(fj - sj, None), (fj, "gave the frog's jumps only"), (fj + sj, 'added the jumps instead of finding the difference'),
    (fj + 1 - sj, "counted the frog's ticks (5), not its jumps"), (fj - (sj + 1), "counted the snail's ticks (3), not its jumps")],
   'Jumps of 1/4: 4 jumps make 1.\nJumps of 1/2: 2 jumps make 1.\n4 − 2 = 2 more jumps.', 'Number line')
mb = 15; bl, rd = mb // 5, mb // 3; gr = mb - bl - rd
MC('Tom has 15 marbles. 1/5 of them are blue and 1/3 of them are red. The rest are green. How many marbles are green?', gr,
   [(gr, None), (bl + rd, 'gave the blue and red together'), (mb - rd, 'took away only the red'), (mb - bl, 'took away only the blue'),
    (rd - bl, 'found the difference between the red and the blue')],
   f'1/5 of 15 = 15 ÷ 5 = {bl} blue.\n1/3 of 15 = 15 ÷ 3 = {rd} red.\n15 − {bl} − {rd} = {gr} green.', 'Bar model')
wl = R(600) / (1 - R(1, 4))
MC('Mia walks 1/4 of the way to school, then stops at a shop. She still has 600 m to walk. How far is it from home to school?', wl,
   [(wl, None), (R(600, 4), 'found 1/4 of 600'), (R(600) * R(3, 4), 'found 3/4 of 600'), (600 + R(600, 4), 'added 1/4 of 600 to 600'),
    (R(600 * 4), 'treated 600 m as 1/4 of the way')],
   'After 1/4 of the way, 3/4 of the way is left.\n3 quarters = 600 m, so 1 quarter = 600 ÷ 3 = 200 m.\nThe whole way is 4 × 200 = 800 m.', 'Working backwards', fmt='m')
sl = R(8, 4)
MC('A pizza is cut into 8 equal slices. Max eats 1/4 of the pizza. How many slices does he eat?', sl,
   [(sl, None), (R(4), 'thought 1/4 means 4 slices'), (8 - sl, 'gave the slices left'), (R(1), 'thought one quarter is one slice'), (R(8 + 4), 'added 8 and 4')],
   '1/4 means 1 of 4 equal groups.\n8 slices in 4 equal groups: 8 ÷ 4 = 2 slices in each.\nSo Max eats 2 slices.', 'Draw a diagram')

# ============================================================================ Unit 10 Equivalent fractions; fractions above 1 (Year 4)
unit(10)
card('🟰', 'Equivalent fractions', 'Halving every part gives a fraction that is the same size.',
     'Cut every half in half and you get quarters: 1/2 = 2/4. Cut every quarter in half and you get eighths: 2/4 = 4/8. The top and bottom numbers are both doubled.',
     f'1/2 = ☐/8\nhalves → quarters → eighths: each part is cut in 2, then in 2 again\n1/2 = 2/4 = 4/8, so the box is {R(1, 2) * 8}',
     'adding the same number to the top and bottom (1/2 = 7/8 is wrong).')
card('🔢', 'Fractions above 1', 'A fraction with a top number larger than its bottom number is more than 1.',
     'Four quarters make one whole. Five quarters is one whole and one more quarter: 5/4 = 1 1/4, a mixed number.',
     f'Write 9/4 as a mixed number.\n4 quarters make 1 whole, so 8 quarters make 2 wholes\n9/4 = 2 wholes and 1 quarter = {MX(R(9, 4))}',
     'writing 9/4 as 9 1/4 or 4 1/9.')
card('📏', 'Fractions past 1 on a number line', 'Keep counting the same gaps after 1.',
     'On a number line in thirds, the ticks after 1 are 1 1/3, 1 2/3, then 2. Each gap is still one third.',
     f'4 gaps of 1/3 from 0:\n= 4/3\n= {MX(R(4, 3))}',
     'starting again at 1/3 after the whole number 1, instead of 1 1/3.')
card('🍫', 'Comparing fractions', 'Make the bottom numbers the same, then compare the top numbers.',
     'To compare 3/4 and 5/8, change the quarters into eighths: 3/4 = 6/8. Now 6/8 is more than 5/8.',
     f'3/4 or 5/8?\n3/4 = 6/8\n6/8 > 5/8, so {F(max(R(3, 4), R(5, 8)))} is larger',
     'thinking 5/8 is larger because 5 and 8 are bigger numbers than 3 and 4.')
Q('L1', '1/3 = ☐/6. What number goes in the box?', R(1, 3) * 6, strat='Spot the structure',
  h='Thirds cut in half make sixths.\nSo 1 third is 2 sixths: 1/3 = 2/6.\nThe box is 2.')
Q('L1', 'How many eighths make one whole?', R(1) / R(1, 8), strat='Spot the structure', noun=('eighth', 'eighths'),
  h='One whole cut into 8 equal parts gives 8 eighths.')
Q('L1', 'Mia has 5 quarters of an orange. Write this as a mixed number of oranges.', R(5, 4), 'mixed', strat='Use the same-size whole',
  h='4 quarters make 1 whole orange.\n5 quarters = 1 whole and 1 quarter.\nSo it is 1 1/4 oranges.')
Q('L1', 'Which is larger, 3/10 or 7/10?', max(R(3, 10), R(7, 10)), 'frac', strat='Number line',
  h='Both are tenths.\n7 tenths is more than 3 tenths.\nSo 7/10 is larger.')
Q('L1', '2/5 = ☐/10. What number goes in the box?', R(2, 5) * 10, strat='Spot the structure',
  h='Fifths cut in half make tenths.\nEach fifth is 2 tenths, so 2 fifths are 4 tenths.\n2/5 = 4/10, so the box is 4.')
Q('L1', 'How many halves are in 3 1/2?', (3 + R(1, 2)) / R(1, 2), strat='Spot the structure', noun=('half', 'halves'),
  h='Each whole is 2 halves, so 3 wholes are 6 halves.\nAdd the extra half: 6 + 1 = 7 halves.')
Q('L1', 'The number line goes from 0 to 2 in quarters. What number is at the question mark? Write it as a mixed number.', R(7, 4), 'mixed', strat='Number line',
  fig=NLF(0, 2, '1/4', 4, every=4, ask=['7/4'], fmt='mixed'), h='Each gap is 1/4.\nThe question mark is 3 gaps after 1.\nSo it is 1 3/4.')
Q('L1', '2 = ☐/3. What number goes in the box?', 2 * 3, strat='Spot the structure',
  h='1 whole is 3 thirds.\nSo 2 wholes are 2 × 3 = 6 thirds: 2 = 6/3.\nThe box is 6.')
Q('L2', 'A cake is cut into 10 equal pieces. Ruby eats 3/10 of it and Jack eats 2/10. What fraction of the cake is left?', 1 - R(3, 10) - R(2, 10), 'frac', strat='Use the same-size whole',
  h='The whole cake is 10/10.\nThey eat 3/10 + 2/10 = 5/10.\n10/10 − 5/10 = 5/10 left, which is the same as 1/2.')
Q('L2', 'Which is larger, 3/4 or 5/8?', max(R(3, 4), R(5, 8)), 'frac', strat='Use the same-size whole',
  h='Change the quarters into eighths: 3/4 = 6/8.\n6/8 is more than 5/8.\nSo 3/4 is larger.')
Q('L2', 'Hana has 11 quarters of a pizza. How many whole pizzas and quarters is that? Write it as a mixed number.', R(11, 4), 'mixed', strat='Use the same-size whole',
  h='4 quarters make 1 whole, so 8 quarters make 2 wholes.\n11 − 8 = 3 quarters left over.\nSo it is 2 3/4 pizzas.')
Q('L2', 'How many thirds are in 2 1/3?', (2 + R(1, 3)) / R(1, 3), strat='Spot the structure', noun=('third', 'thirds'),
  h='Each whole is 3 thirds, so 2 wholes are 6 thirds.\nAdd the extra third: 6 + 1 = 7 thirds.')
Q('L2', 'Zara ran 7/4 km. Tom ran 1 1/2 km. Who ran further?', 'Zara', 'word', accept=['Zara', 'Zara ran further'], wrong=['Tom'], strat='Number line',
  h='Write both in quarters: 7/4 km, and 1 1/2 = 6/4 km.\n7/4 is more than 6/4.\nSo Zara ran further.')
Q('L2', 'The number line goes from 0 to 2 in thirds. What number is at point P? Write it as a mixed number.', R(5, 3), 'mixed', strat='Number line',
  fig=NLF(0, 2, '1/3', 3, every=3, pts=[{'v': '5/3', 'l': 'P'}], fmt='mixed'), h='Each gap is 1/3.\nP is 2 gaps after 1.\nSo P is at 1 2/3.')
Q('L2', '2/3 = ☐/12. What number goes in the box?', R(2, 3) * 12, strat='Spot the structure',
  h='3 × 4 = 12, so each third is 4 twelfths.\n2 thirds are 2 × 4 = 8 twelfths.\nThe box is 8.')
Q('L2', 'How many tenths are in 2 3/10?', (2 + R(3, 10)) / R(1, 10), strat='Spot the structure', noun=('tenth', 'tenths'),
  h='Each whole is 10 tenths, so 2 wholes are 20 tenths.\nAdd 3 tenths: 20 + 3 = 23 tenths.')
kp, lp = R(3, 8), R(1, 4)
MC('Kai and Lena have pizzas of the same size. Kai cuts his into 8 equal slices and eats 3 of them. Lena cuts hers into 4 equal slices and eats 1. How much more pizza does Kai eat than Lena?', kp - lp,
   [(F(kp - lp), kp - lp, None), ('2/4', R(2, 4), 'took the top and bottom numbers away: (3 − 1)/(8 − 4)'), (F(lp), lp, 'gave how much Lena ate'),
    ('2 slices', R(2), 'compared slices of different sizes: 3 − 1'), (F(kp + lp), kp + lp, 'added the two amounts')],
   'Change Lena\'s quarter into eighths: 1/4 = 2/8.\nKai eats 3/8 and Lena eats 2/8.\n3/8 − 2/8 = 1/8.', 'Use the same-size whole')
MC('Which fraction is NOT the same as 1/2?', True,
   [('2/4', False, 'did not see that 2 is half of 4'), ('3/6', False, 'did not see that 3 is half of 6'), ('3/5', True, None),
    ('4/8', False, 'did not see that 4 is half of 8'), ('5/10', False, 'did not see that 5 is half of 10')],
   'A fraction is the same as 1/2 when its top number is half of its bottom number.\n2/4, 3/6, 4/8 and 5/10 all are.\n3 is not half of 5, so 3/5 is not the same as 1/2.', 'Spot the structure')
rp = R(3) / R(1, 4)
MC('A rope is 3 m long. It is cut into pieces that are each 1/4 m long. How many pieces are there?', rp,
   [(rp, None), (R(4), 'counted the pieces in 1 m only'), (R(3 + 4), 'added 3 and 4'), (R(3, 4), 'found 1/4 of 3'), (rp - 1, 'counted the cuts, not the pieces')],
   'Each metre makes 4 quarter-metre pieces.\n3 metres make 3 × 4 = 12 pieces.', 'Use the same-size whole', fmt='frac')
MC('Which number is between 1 1/4 and 1 3/4?', 1 + R(1, 2),
   [(1 + R(1, 2), None), (R(1, 2), 'forgot the whole number 1'), (1 + R(1, 8), 'thought 1/8 is more than 1/4'),
    (1 + R(4, 5), 'thought 4/5 is less than 3/4'), (1 + R(1, 4), 'chose one of the two ends')],
   'In quarters: 1 1/4, then 1 2/4, then 1 3/4.\n1 2/4 is the same as 1 1/2.\nSo 1 1/2 is between them.', 'Number line', fmt='mixed')
pz = (2 + R(1, 2)) / R(1, 4)
MC('Jun has 2 1/2 pizzas. He cuts every pizza into quarters. How many quarters does he have?', pz,
   [(pz, None), (R(2 * 4 + 1), 'counted the half pizza as 1 quarter'), (R(2 * 4), 'forgot the half pizza'), (R(3 * 4), 'counted 3 whole pizzas'),
    (R(5), 'counted halves, not quarters')],
   'Each whole pizza is 4 quarters: 2 × 4 = 8.\nHalf a pizza is 2 quarters.\n8 + 2 = 10 quarters.', 'Use the same-size whole')
fr10 = [R(3, 4), R(3, 8), R(1, 2), R(5, 8)]
s10 = tuple(sorted(fr10)); lf = lambda t: ', '.join(F(z) for z in t)
w1 = tuple(sorted(fr10, key=lambda z: (z.q, z.p)))
w2 = tuple(sorted(fr10, reverse=True))
w3 = (R(1, 2), R(3, 8), R(5, 8), R(3, 4))
w4 = (R(3, 8), R(5, 8), R(1, 2), R(3, 4))
MC('Which list of fractions is in order from smallest to largest?', s10,
   [(lf(s10), s10, None), (lf(w1), w1, 'thought a bigger bottom number means a bigger fraction'), (lf(w2), w2, 'largest to smallest'),
    (lf(w3), w3, 'thought 3/8 is larger than 1/2 because 3 is larger than 1'), (lf(w4), w4, 'put the eighths first, then the other fractions')],
   'Change them all into eighths: 3/4 = 6/8, 3/8, 1/2 = 4/8, 5/8.\nIn order: 3/8, 4/8, 5/8, 6/8.\nSo the order is 3/8, 1/2, 5/8, 3/4.', 'Number line')

# ============================================================================ Unit 11 Length (Years 3-4)
unit(11)
card('📏', 'Metres, centimetres and millimetres', '1 m = 100 cm and 1 cm = 10 mm.',
     'Use metres (m) for long things like a room, centimetres (cm) for a book, and millimetres (mm) for very small things like an ant.',
     f'A door is 2 m tall.\n2 m = 2 × 100 cm\n= {2 * 100} cm',
     'thinking 1 m is 10 cm or 1 000 cm.'.replace('1 000', G(1000)))
card('🔁', 'Changing metres to centimetres', 'Multiply by 100 to change metres to centimetres.',
     'Every metre is 100 cm. A length like 1.5 m is 1 m and half a metre, which is 100 cm + 50 cm.',
     f'Write 2.5 m in centimetres.\n2 m = 200 cm and 0.5 m = 50 cm\n2.5 m = {G(R("2.5") * 100)} cm',
     'writing 2.5 m as 25 cm or 205 cm.')
card('🔎', 'Centimetres and millimetres', 'Multiply by 10 to change centimetres to millimetres.',
     'Every centimetre is 10 mm. To change millimetres to centimetres, divide by 10.',
     f'Write 45 mm in centimetres.\n45 ÷ 10 = {G(R(45, 10))}\nSo 45 mm = {G(R(45, 10))} cm',
     'dividing by 100 instead of 10 when changing millimetres to centimetres.')
card('⚖️', 'Comparing lengths', 'Change every length into the same unit first.',
     'To compare 1.4 m, 145 cm and 1 m 38 cm, write each one in centimetres: 140 cm, 145 cm and 138 cm.',
     f'Which is longest: 1.4 m, 145 cm or 1 m 38 cm?\n= 140 cm, 145 cm, 138 cm\nThe longest is {max(140, 145, 138)} cm',
     'choosing 1 m 38 cm because 38 looks like the biggest number.')
Q('L1', 'How many centimetres are in 1 metre?', 100, 'len', unit='cm', strat='Convert units first', h='1 metre is 100 centimetres.\nSo 1 m = 100 cm.')
Q('L1', 'How many millimetres are in 1 centimetre?', 10, 'len', unit='mm', strat='Convert units first', h='1 centimetre is 10 millimetres.\nSo 1 cm = 10 mm.')
Q('L1', 'Write 3 m in centimetres.', 3 * 100, 'len', unit='cm', strat='Convert units first', h='1 m = 100 cm.\n3 m = 3 × 100 = 300 cm.')
Q('L1', 'Write 2.5 m in centimetres.', R('2.5') * 100, 'len', unit='cm', strat='Convert units first', h='2 m = 200 cm and half a metre = 50 cm.\n200 + 50 = 250 cm.')
Q('L1', 'Write 40 mm in centimetres.', R(40, 10), 'len', unit='cm', strat='Convert units first', h='10 mm = 1 cm.\n40 ÷ 10 = 4, so 40 mm = 4 cm.')
Q('L1', 'Which unit would you use to measure the length of a football field: mm, cm or m?', 'm', 'word', accept=['m', 'metres', 'metre'], wrong=['cm', 'mm'],
  strat='Convert units first', h='A football field is very long.\nMillimetres and centimetres are too small.\nUse metres (m).')
Q('L1', 'A pencil is 15 cm long. A crayon is 9 cm long. How much longer is the pencil?', 15 - 9, 'len', unit='cm', strat='Bar model',
  h='Find the difference.\n15 − 9 = 6.\nThe pencil is 6 cm longer.')
Q('L1', 'Write 700 cm in metres.', R(700, 100), 'len', unit='m', strat='Convert units first', h='100 cm = 1 m.\n700 ÷ 100 = 7, so 700 cm = 7 m.')
Q('L2', 'Which is longest: 1.4 m, 145 cm or 1 m 38 cm?', '145 cm', 'word', accept=['145 cm', '145cm', '145 centimetres', '145'], wrong=['1.4 m', '1 m 38 cm'],
  strat='Convert units first', h='Change them all to centimetres.\n1.4 m = 140 cm and 1 m 38 cm = 138 cm.\n145 cm is the longest.')
Q('L2', 'A rope is 2 m long. Sam cuts off 65 cm. How much rope is left, in centimetres?', 2 * 100 - 65, 'len', unit='cm', strat='Convert units first',
  h='2 m = 200 cm.\n200 − 65 = 135.\nSo 135 cm is left.')
Q('L2', "Mia's ribbon is 1 m 20 cm long. Ravi's ribbon is 85 cm long. How much longer is Mia's ribbon, in centimetres?", 100 + 20 - 85, 'len', unit='cm',
  strat='Convert units first', h='1 m 20 cm = 120 cm.\n120 − 85 = 35.\nMia\'s ribbon is 35 cm longer.')
Q('L2', 'Write 1 m 6 cm in centimetres.', 100 + 6, 'len', unit='cm', strat='Convert units first', h='1 m = 100 cm.\n100 + 6 = 106, so 1 m 6 cm = 106 cm.\nIt is not 160 cm: 6 cm is not 60 cm.')
Q('L2', 'A snail crawls 8 mm every minute. How far does it crawl in 5 minutes? Give your answer in centimetres.', R(8 * 5, 10), 'len', unit='cm', strat='Convert units first',
  h='8 × 5 = 40 mm.\n10 mm = 1 cm, so 40 mm = 4 cm.')
Q('L2', 'Write 245 cm in metres.', R(245, 100), 'len', unit='m', mcm=True, strat='Convert units first', h='200 cm = 2 m and 45 cm = 0.45 m.\nSo 245 cm = 2.45 m.')
Q('L2', 'Three pieces of wood are 45 cm, 30 cm and 25 cm long. They are put end to end. How long are they altogether, in metres?', R(45 + 30 + 25, 100), 'len', unit='m',
  strat='Convert units first', h='45 + 30 + 25 = 100 cm.\n100 cm = 1 m.')
Q('L2', 'A path is 9 m long. Each tile is 50 cm long. How many tiles fit along the path, end to end?', R(9 * 100, 50), strat='Convert units first',
  noun=('tile', 'tiles'), h='9 m = 900 cm.\n900 ÷ 50 = 18.\nSo 18 tiles fit.')
bm = R(2 * 100 + 40, 30)
MC('Ella has a ribbon 2 m 40 cm long. Each bookmark needs 30 cm of ribbon. How many bookmarks can she make?', bm,
   [(bm, None), (R(200 // 30), 'used only the 2 m (200 ÷ 30 is 6 with some left over)'), (R(240, 3), 'divided by 3, not 30'),
    (R(240, 10), 'divided by 10, not 30'), (bm - 1, 'gave the number of cuts, not pieces')],
   '2 m 40 cm = 240 cm.\n240 ÷ 30 = 8.\nSo she can make 8 bookmarks.', 'Convert units first')
MC('Which length is the longest?', True,
   [('1 m 58 cm', False, 'thought 58 cm is more than 0.6 m because 58 is more than 6'), ('1.6 m', True, None),
    (f'{G(1500)} mm', False, 'chose the biggest number without changing the units'), ('1.09 m', False, 'read 1.09 m as 1 m 90 cm'),
    ('145 cm', False, 'thought 145 is more than 1.6, so 145 cm is longer')],
   f'Change each one to centimetres: 158 cm, 160 cm, {G(1500)} mm = 150 cm, 109 cm and 145 cm.\n160 cm is the longest.\nSo 1.6 m is the longest.', 'Convert units first')
st = 100 - 3 * 18
MC('Lucas has a stick 1 m long. He cuts off 3 pieces that are each 18 cm long. How long is the stick now?', st,
   [(st, None), (R(3 * 18), 'gave the length cut off'), (R(100 - 2 * 18), 'cut off only 2 pieces'), (R(100 - 18), 'cut off only 1 piece'),
    (R(1000 - 3 * 18), 'used 1 m = 1 000 cm')],
   '3 pieces: 3 × 18 = 54 cm.\n1 m = 100 cm.\n100 − 54 = 46 cm.', 'Work step by step', fmt='cm')
wm = R(35 * 4, 10)
MC('A caterpillar is 35 mm long. A worm is 4 times as long. How long is the worm, in centimetres?', wm,
   [(wm, None), (R(35 * 4), 'gave millimetres, not centimetres'), (R(35 + 4), 'added 4'), (R(35 * 4, 100), 'divided by 100, not 10'),
    (R(35 + 4, 10), 'added 4, then changed to centimetres')],
   '4 × 35 = 140 mm.\n10 mm = 1 cm, so 140 mm = 14 cm.', 'Convert units first', fmt='cm')
tb = 4 * 100 - 85
MC('A tree is 4 m tall. A bush is 85 cm tall. How much taller is the tree, in centimetres?', tb,
   [(tb, None), (R(85 - 4), 'took 4 from 85 without changing the units'), (R(485), 'took the smaller digit from the larger in each column'),
    (R(100 - 85), 'took 85 cm from 1 m, not 4 m'), (R(4 * 100 - 100), 'rounded the bush up to 1 m')],
   '4 m = 400 cm.\n400 − 85 = 315.\nThe tree is 315 cm taller.', 'Convert units first', fmt='cm')
fp = R(10, 2) + 1
MC('Posts are put 2 m apart along a fence 10 m long. There is a post at each end. How many posts are there?', fp,
   [(fp, None), (fp - 1, 'forgot the post at one end'), (fp - 2, 'forgot both end posts'), (R(10), 'put a post every metre'), (R(10 * 2), 'multiplied 10 by 2')],
   'Draw it: posts at 0, 2, 4, 6, 8 and 10 m.\n10 ÷ 2 = 5 gaps, and there is one more post than gaps.\n5 + 1 = 6 posts.', 'Draw a diagram')

# ============================================================================ Unit 12 Position on grid maps (Year 4)
unit(12)
card('🗺️', 'Grid references', 'Say the column letter first, then the row number.',
     'On a grid map the columns are lettered A, B, C… from the left, and the rows are numbered 1, 2, 3… from the bottom. B3 means column B, row 3.',
     f'Start in B3 and move 2 squares right.\nThe row stays 3; the letter moves on 2: B, C, D\nYou are in {cell_move("B3", 2, 0)}',
     'giving the row number first, like 3B, or counting the start square as one of the moves.')
card('🧭', 'Directions', 'North is up, south is down, east is right and west is left.',
     'A compass shows north (N). Going clockwise from north you meet east, south and west. North is opposite south; east is opposite west.',
     f'From C4 you walk to C1.\nThe row number goes down from 4 to 1, so you walk down the map\nYou walk south',
     'mixing up east and west.')
card('🔄', 'Quarter and half turns', 'A quarter turn moves you to the next direction; a half turn faces the opposite way.',
     'Clockwise is the way clock hands turn. A quarter turn clockwise from north faces east. A half turn is 2 quarter turns.',
     f'Face north. Make a half turn.\nNorth → east → south (2 quarter turns)\nYou face {turn("north", 2)}',
     'turning anticlockwise when the question says clockwise.')
card('🚶', 'Routes', 'Count the squares along each straight part, then add.',
     'A route moves along rows and columns. Count the squares moved in each straight part of the route, then add the parts.',
     f'A1 to D1, then D1 to D3:\n3 squares right + 2 squares up\n= {3 + 2} squares',
     'counting the start square as one of the squares moved.')
Q('L1', 'On the grid map, which square is 3 squares to the right of the tree?', cell_move('B4', 3, 0), 'cell', strat='Draw a diagram',
  fig=GM(6, 5, marks=[('B4', 'Tree')], need='R'), h='The tree is in B4.\nMove 3 letters along: C, D, E. The row stays 4.\nSo it is E4.')
Q('L1', 'Which square is 3 squares up from D1?', cell_move('D1', 0, 3), 'cell', strat='Draw a diagram',
  h='Going up, the letter stays D.\nThe row goes 1 → 2 → 3 → 4.\nSo it is D4.')
Q('L1', 'You face north and make a half turn. Which way do you face now?', turn('north', 2), 'word', accept=['south', 'S'], wrong=['north', 'east', 'west'],
  strat='Count in layers / Visualise', h='A half turn faces the opposite way.\nThe opposite of north is south.')
Q('L1', 'You face east and make a quarter turn anticlockwise. Which way do you face now?', turn('east', -1), 'word', accept=['north', 'N'], wrong=['south', 'west'],
  strat='Count in layers / Visualise', h='Anticlockwise from east goes back towards north.\nOne quarter turn anticlockwise from east faces north.')
Q('L1', 'In a grid reference like C5, does the letter tell you the column or the row?', 'column', 'word', accept=['column', 'the column'], wrong=['row', 'the row'],
  strat='Draw a diagram', h='The letter is first: it tells you the column.\nThe number tells you the row.')
rt = ['A1', 'D1', 'D3', 'F3']
Q('L1', 'Follow the route on the grid map from the ring to the arrow. How many squares does it move to the right altogether?', 3 + 2, strat='Draw a diagram',
  noun=('square', 'squares'), fig=GM(6, 4, route=rt), h='Look at the parts that go right.\nA1 to D1 is 3 squares right; D3 to F3 is 2 squares right.\n3 + 2 = 5 squares.')
Q('L1', 'Which square is 1 square left and 1 square down from C3?', cell_move('C3', -1, -1), 'cell', strat='Draw a diagram',
  h='1 left: C becomes B.\n1 down: 3 becomes 2.\nSo it is B2.')
Q('L1', 'Which direction is opposite west?', turn('west', 2), 'word', accept=['east', 'E'], wrong=['west', 'north', 'south'],
  strat='Count in layers / Visualise', h='West is to the left; the opposite way is to the right.\nThat is east.')
Q('L2', 'A robot is in square E5. It moves 2 squares left and then 3 squares down. Which square is it in now?', cell_move('E5', -2, -3), 'cell',
  strat='Draw a diagram', fig=GM(6, 5, marks=[('E5', 'Robot')], need='H'), h='2 left: E → D → C.\n3 down: 5 → 4 → 3 → 2.\nSo the robot is in C2.')
Q('L2', 'You face south. You make a quarter turn clockwise, then another quarter turn clockwise. Which way do you face now?', turn('south', 2), 'word',
  accept=['north', 'N'], wrong=['south', 'east', 'west'], strat='Count in layers / Visualise',
  h='South → west is one quarter turn clockwise.\nWest → north is the second.\nSo you face north.')
r2 = ['A1', 'A3', 'E3', 'E4']
Q('L2', 'The route goes from home to school. How many squares long is the route?', 2 + 4 + 1, strat='Draw a diagram', noun=('square', 'squares'),
  fig=GM(6, 4, marks=[('A1', 'Home'), ('E4', 'School')], route=r2), h='Count each straight part: up 2, right 4, up 1.\n2 + 4 + 1 = 7 squares.')
Q('L2', 'Which square is 1 square up and 1 square to the right of C2?', cell_move('C2', 1, 1), 'cell', strat='Draw a diagram',
  h='1 right: C becomes D.\n1 up: 2 becomes 3.\nSo it is D3.')
Q('L2', 'On a grid map, north is up. Mia walks from C4 to C1. Which direction does she walk?', 'south', 'word', accept=['south', 'S'], wrong=['north', 'east', 'west'],
  strat='Draw a diagram', h='The letter stays C, so she walks along a column.\nThe row goes down from 4 to 1.\nDown the map is south.')
Q('L2', 'You face north. You make three quarter turns anticlockwise. Which way do you face now?', turn('north', -3), 'word', accept=['east', 'E'], wrong=['west', 'north', 'south'],
  strat='Count in layers / Visualise', h='Anticlockwise from north: west, then south, then east.\nSo you face east.')
Q('L2', 'A grid map has columns A to F and rows 1 to 5. How many squares does it have?', 6 * 5, strat='Spot the structure', noun=('square', 'squares'),
  h='A to F is 6 columns.\nThere are 5 rows.\n6 × 5 = 30 squares.')
Q('L2', 'The library is in D2. The pool is 3 squares left and 2 squares up from the library. Which square is the pool in?', cell_move('D2', -3, 2), 'cell',
  strat='Draw a diagram', h='3 left: D → C → B → A.\n2 up: 2 → 3 → 4.\nSo the pool is in A4.')
f12 = turn(turn('west', 2), -1)
MC('You face west. You make a half turn, then a quarter turn anticlockwise. Which way do you face now?', f12.capitalize(),
   [('North', 'North', None), ('South', 'South', 'turned the quarter turn clockwise instead of anticlockwise'), ('East', 'East', 'stopped after the half turn'),
    ('West', 'West', 'thought a half turn brings you back to the start'), ('North-west', 'North-west', 'made only half of the quarter turn')],
   'A half turn from west faces east.\nA quarter turn anticlockwise from east faces north.\nSo you face north.', 'Count in layers / Visualise')
MC('Kai walks from his home to the park. He moves only right or up, one square at a time. What is the smallest number of squares he moves?', 4 + 3,
   [(R(4 + 3), None), (R(3), 'counted only the moves up'), (R(4), 'counted only the moves right'), (R(4 + 3 + 1), 'counted the start square as well'),
    (R(4 * 3), 'multiplied the moves right by the moves up')],
   'Home is in A1 and the park is in E4.\nRight: A to E is 4 squares. Up: 1 to 4 is 3 squares.\n4 + 3 = 7 squares.', 'Draw a diagram',
   fig=GM(6, 5, marks=[('A1', 'Home'), ('E4', 'Park')], compass=True, need='R'))
t3 = cell_move(cell_move(cell_move('B2', 0, 3), 2, 0), 0, -1)
MC('On a treasure map you start in B2. You go 3 squares north, then 2 squares east, then 1 square south. Which square are you in?', t3,
   [(t3, t3, None), (cell_move('B2', 2, 3), cell_move('B2', 2, 3), 'missed the last move south'),
    (cell_move('B2', 3, 1), cell_move('B2', 3, 1), 'mixed up north and east'),
    (cell_move('B2', 2, 4), cell_move('B2', 2, 4), 'went 1 square north at the end, not south'),
    (cell_move('B2', 1, 1), cell_move('B2', 1, 1), 'counted the start square as one of the moves each time')],
   'North is up: B2 → B5.\nEast is right: B5 → D5.\nSouth is down: D5 → D4.', 'Draw a diagram', fig=GM(6, 6, marks=[('B2', 'Start')], compass=True, need='H'))
MC('You face east. Which turn makes you face west?', True,
   [('a quarter turn clockwise', False, 'a quarter turn clockwise from east faces south'), ('a half turn', True, None),
    ('a quarter turn anticlockwise', False, 'a quarter turn anticlockwise from east faces north'), ('a full turn', False, 'a full turn brings you back to east'),
    ('three quarter turns clockwise', False, 'three quarter turns clockwise from east face north')],
   'West is the opposite way to east.\nTo face the opposite way, make a half turn.', 'Count in layers / Visualise')
nc, nr = 8, 6
MC('A grid map has columns A to H and rows 1 to 6. How many squares are in column C or in row 2 (or in both)?', nr + nc - 1,
   [(R(nr + nc - 1), None), (R(nr + nc), 'counted square C2 twice'), (R(nc * nr), 'counted every square on the map'), (R(nr), 'counted only column C'),
    (R(nc), 'counted only row 2')],
   'Column C has 6 squares (rows 1 to 6).\nRow 2 has 8 squares (A to H).\nC2 is in both, so count it once: 6 + 8 − 1 = 13.', 'List systematically')
p6 = cell_move(cell_move('A1', 0, 3), 2, 0)
MC('Ruby starts in A1, facing north. She walks forward 3 squares, makes a quarter turn clockwise and walks forward 2 squares. Which square is she in?', p6,
   [(p6, p6, None), ('B3', 'B3', 'counted the start square as one of the steps each time'), ('D3', 'D3', 'walked east first, then north'),
    ('A6', 'A6', 'walked all 5 squares north'), ('C3', 'C3', 'walked only 2 squares north')],
   'Facing north, forward 3: A1 → A4.\nA quarter turn clockwise from north faces east.\nForward 2: A4 → C4.', 'Draw a diagram')

# ============================================================================ Unit 13 Angles (Years 3-4)
unit(13)
card('📐', 'Angles and turns', 'An angle is the amount of turn between two arms.',
     'An angle is made where two lines meet. The size of the angle is how far one arm turns to reach the other, not how long the arms are.',
     'A door opens a little, then wide open.\nThe arms are the same length both times\nThe wide-open door makes the larger angle',
     'thinking an angle with longer arms is a larger angle.')
card('⬛', 'Right angles', 'A right angle is a quarter turn, like the corner of a page.',
     'A right angle is a square corner. Two right angles make a straight angle (a half turn). Four right angles make a full turn.',
     f'How many right angles in a full turn?\na quarter turn is 1 right angle; a full turn is 4 quarter turns\n= {4} right angles',
     'thinking a half turn is 1 right angle.')
card('🔺', 'Acute, obtuse and straight', 'Compare each angle with a right angle.',
     'An acute angle is smaller than a right angle. An obtuse angle is larger than a right angle but smaller than a straight angle. A straight angle is a half turn.',
     f'At 2 o\'clock the hands are close together\nthe angle is smaller than a right angle\nso it is {angle_kind(hands_angle(2))}',
     'calling every angle that is not a right angle obtuse.')
card('🕒', 'Turns on a clock', 'The minute hand makes a quarter turn every 15 minutes.',
     'From 12 to 3 the minute hand turns one right angle (15 minutes). In one hour it makes a full turn: 4 right angles.',
     f'The minute hand turns from 12 to 9.\n12 → 3 → 6 → 9\n= {3} right angles',
     'turning the minute hand the wrong way round the clock.')
Q('L1', 'What is an angle smaller than a right angle called?', 'acute', 'word', accept=['acute', 'acute angle', 'an acute angle'], wrong=['obtuse', 'right angle'],
  strat='Visualise', h='An angle smaller than a right angle is acute.')
Q('L1', 'How many right angles make a half turn?', 2, strat='Visualise', noun=('right angle', 'right angles'),
  h='A quarter turn is 1 right angle.\nA half turn is 2 quarter turns, so it is 2 right angles.')
Q('L1', 'What do we call the angle of a quarter turn?', 'right angle', 'word', accept=['right angle', 'a right angle', 'right angles'], wrong=['acute', 'straight angle'],
  strat='Visualise', h='A quarter turn is a right angle, like the corner of a page.')
Q('L1', "At 6 o'clock, what kind of angle do the clock hands make?", angle_kind(hands_angle(6)), 'word',
  accept=['straight angle', 'a straight angle', 'straight', 'straight line', 'a straight line'],
  wrong=['right angle', 'obtuse'], strat='Visualise', fig={'t': 'clock', 'need': 'H', 'h': 6, 'm': 0},
  h='At 6 o\'clock the hands point to 12 and 6.\nThey make one straight line: a half turn.\nSo it is a straight angle.')
Q('L1', 'How many right angles does a square have?', 4, strat='Spot the structure', noun=('right angle', 'right angles'),
  h='Every corner of a square is a right angle.\nA square has 4 corners, so it has 4 right angles.')
Q('L1', 'Is angle a smaller or larger than a right angle?', 'larger', 'word', accept=['larger', 'bigger', 'larger than a right angle', 'bigger than a right angle'],
  wrong=['smaller', 'smaller than a right angle'], strat='Visualise', fig={'t': 'angpoint', 'need': 'R', 'rays': [0, 130], 'labels': ['a', None]},
  h='Picture a square corner at the point.\nThe arm of angle a turns further than the square corner.\nSo angle a is larger than a right angle.')
Q('L1', 'What is an angle that is larger than a right angle but smaller than a straight angle called?', 'obtuse', 'word', accept=['obtuse', 'obtuse angle', 'an obtuse angle'],
  wrong=['acute', 'right angle'], strat='Visualise', h='Between a right angle and a straight angle is an obtuse angle.')
Q('L1', 'The minute hand turns from 12 to 6. What fraction of a full turn is that?', R(6, 12), 'frac', accept=['a half', 'half', 'a half turn', 'half a turn', 'half turn', 'half-turn', '1/2 turn', 'a 1/2 turn'],
  strat='Visualise', h='A full turn goes all the way round, from 12 back to 12.\n12 to 6 is half of the way round.\nSo it is 1/2 of a full turn.')
Q('L2', "At 2 o'clock, is the smaller angle between the clock hands acute, a right angle or obtuse?", angle_kind(hands_angle(2)), 'word',
  accept=['acute', 'acute angle', 'an acute angle'], wrong=['obtuse', 'right angle'], strat='Visualise',
  fig={'t': 'clock', 'need': 'H', 'h': 2, 'm': 0}, h='At 3 o\'clock the hands make a right angle.\nAt 2 o\'clock the hour hand is closer to 12.\nSo the angle is smaller than a right angle: acute.')
Q('L2', "At 5 o'clock, is the smaller angle between the clock hands acute, a right angle or obtuse?", angle_kind(hands_angle(5)), 'word',
  accept=['obtuse', 'obtuse angle', 'an obtuse angle'], wrong=['acute', 'right angle'], strat='Visualise',
  fig={'t': 'clock', 'need': 'H', 'h': 5, 'm': 0}, h='At 3 o\'clock the hands make a right angle; at 6 o\'clock a straight angle.\n5 o\'clock is between them.\nSo the angle is obtuse.')
Q('L2', 'The minute hand turns clockwise from 12 to 9. How many right angles does it turn?', 3, strat='Visualise', noun=('right angle', 'right angles'),
  h='12 to 3 is 1 right angle, 3 to 6 is another, 6 to 9 is a third.\nSo it turns 3 right angles.')
Q('L2', 'Which angle is a right angle, a or b?', 'b', 'word', accept=['b', 'angle b'], wrong=['a', 'angle a'], strat='Visualise',
  fig={'t': 'angpoint', 'need': 'R', 'rays': [0, 50, 140], 'labels': ['a', 'b', None]}, h='Picture the corner of a page at the point.\nAngle a is smaller than the corner.\nAngle b fits the corner exactly, so b is the right angle.')
Q('L2', 'How many right angles does the minute hand turn from 3:00 to 4:00?', 4, strat='Visualise', noun=('right angle', 'right angles'),
  h='In one hour the minute hand goes all the way round.\nA full turn is 4 right angles.')
Q('L2', 'Which is larger: an obtuse angle or a straight angle?', 'straight angle', 'word', accept=['straight angle', 'a straight angle', 'straight'],
  wrong=['obtuse angle', 'an obtuse angle', 'obtuse'], strat='Visualise', h='An obtuse angle is always smaller than a straight angle.\nSo the straight angle is larger.')
Q('L2', 'How many right angles are in two full turns?', 2 * 4, strat='Spot the structure', noun=('right angle', 'right angles'),
  h='One full turn is 4 right angles.\nTwo full turns are 2 × 4 = 8 right angles.')
Q('L2', 'Which angle is acute: a, b or c?', 'c', 'word', accept=['c', 'angle c'], wrong=['a', 'b', 'angle a', 'angle b'], strat='Visualise',
  fig={'t': 'angpoint', 'need': 'R', 'rays': [0, 90, 210, 260], 'labels': ['a', 'b', 'c', None]},
  h='Picture the corner of a page at the point.\nAngle a fits the corner exactly: it is a right angle.\nAngle b is larger than the corner: it is obtuse.\nAngle c is smaller than the corner, so c is acute.')
mt = (60 + 15) // 15
MC('How many right angles does the minute hand turn from 6:45 to 8:00?', mt,
   [(R(mt), None), (R(1), 'counted only to 7:00'), (R(4), 'counted one full turn only'), (R(mt + 1), 'counted the start quarter as well'), (R(75), 'gave the minutes, not the right angles')],
   'From 6:45 to 7:00 the minute hand turns from 9 to 12: 1 right angle.\nFrom 7:00 to 8:00 it makes a full turn: 4 right angles.\n1 + 4 = 5 right angles.', 'Visualise')
MC('At which time do the clock hands make an obtuse angle?', True,
   [("3 o'clock", False, "3 o'clock makes a right angle, not an obtuse angle"), ("1 o'clock", False, "1 o'clock makes an acute angle"),
    ("4 o'clock", True, None), ("6 o'clock", False, "6 o'clock makes a straight angle"), ("12 o'clock", False, "at 12 o'clock both hands point the same way")],
   "At 3 o'clock the hands make a right angle, and at 6 o'clock a straight angle.\n4 o'clock is between them.\nSo the angle at 4 o'clock is obtuse.", 'Visualise')
q1, q2 = DIRS.index('west') - DIRS.index('north'), (DIRS.index('south') - DIRS.index('west')) % 4
MC('Lena faces north. She turns clockwise until she faces west. Then she turns clockwise again until she faces south. How many right angles has she turned altogether?', q1 + q2,
   [(R(q1 + q2), None), (R(1 + 1), 'turned anticlockwise both times'), (R(q1), 'counted only the first turn'), (R(q1 + 1), 'went the short way from west to south'),
    (R(q1 + 2), 'thought west and south are opposite')],
   'North to west clockwise: east, south, west = 3 right angles.\nWest to south clockwise: north, east, south = 3 right angles.\n3 + 3 = 6 right angles.', 'Visualise')
rs = 3 * 2
MC('How many right angles make 3 straight angles?', rs,
   [(R(rs), None), (R(3), 'counted the straight angles, not the right angles'), (R(3 * 3), 'thought a straight angle is 3 right angles'),
    (R(3 * 4), 'thought a straight angle is 4 right angles'), (R(3 + 2), 'added 3 and 2')],
   'A straight angle is a half turn: 2 right angles.\n3 straight angles are 3 × 2 = 6 right angles.', 'Spot the structure')
ra = 3 * 4 + 2 * 1
MC('How many right angles are there in 3 squares and 2 right-angled triangles altogether?', ra,
   [(R(ra), None), (R(3 * 4), 'forgot the triangles'), (R(3 + 2), 'counted the shapes'), (R(3 * 4 + 2 * 2), 'gave each triangle 2 right angles'),
    (R(3 * 4 + 2 * 3), 'thought a triangle has 3 right angles')],
   'Each square has 4 right angles: 3 × 4 = 12.\nEach right-angled triangle has 1: 2 × 1 = 2.\n12 + 2 = 14 right angles.', 'Spot the structure')
MC('Angles a and b are side by side. What kind of angle do a and b make together?', True,
   [('a straight angle', True, None), ('an obtuse angle', False, 'looked only at angle b'), ('an acute angle', False, 'looked only at angle a'),
    ('a right angle', False, 'thought an acute and an obtuse angle make a right angle'), ('a full turn', False, 'also counted the angle below the line')],
   'The outer arms of a and b make one straight line.\nSo a and b together make a half turn: a straight angle.', 'Visualise',
   fig={'t': 'angpoint', 'need': 'R', 'rays': [0, 70, 180], 'lines': [[0, 2]], 'labels': ['a', 'b', None]})

# ============================================================================ Unit 14 Shapes and their features (Year 3)
unit(14)
card('🔷', 'Naming shapes by their sides', 'Count the straight sides to name the shape.',
     'A triangle has 3 sides, a quadrilateral 4, a pentagon 5, a hexagon 6 and an octagon 8. A shape has as many corners as sides.',
     f'A shape has 6 straight sides.\nIt has 6 corners too\nIt is a hexagon',
     'mixing up hexagon (6 sides) and octagon (8 sides).')
card('▭', 'Special quadrilaterals', 'Look at the sides and the corners.',
     'A square has 4 equal sides and 4 right angles. A rectangle has 4 right angles and opposite sides equal. A rhombus has 4 equal sides but need not have right angles.',
     'Is a square a rectangle?\nA square has 4 right angles and its opposite sides are equal\nSo yes: a square is a special rectangle',
     'thinking a shape cannot be a square and a rectangle at the same time.')
card('🛤️', 'Parallel sides', 'Parallel lines go the same way and never meet.',
     'Two sides are parallel when they point the same way and stay the same distance apart, like the rails of a train track.',
     f'How many pairs of parallel sides has a rectangle?\ntop and bottom; left and right\n= {2} pairs',
     'thinking sides must be the same length to be parallel.')
card('🦋', 'Lines of symmetry', 'Fold along the line: the two halves match exactly.',
     'A line of symmetry cuts a shape into two halves that match when you fold. A square has 4 lines of symmetry; a rectangle that is not a square has 2.',
     f'A regular hexagon:\n3 lines through opposite corners + 3 lines through the middles of opposite sides\n= {3 + 3} lines of symmetry',
     'counting the diagonals of a rectangle as lines of symmetry.')
Q('L1', 'What is a shape with 5 straight sides called?', 'pentagon', 'word', accept=['pentagon', 'a pentagon', 'pentagons'], wrong=['hexagon', 'octagon'],
  strat='Count systematically', h='A shape with 5 straight sides is a pentagon.')
Q('L1', 'How many sides does an octagon have?', 8, strat='Count systematically', noun=('side', 'sides'), h='Octo means 8.\nAn octagon has 8 sides.')
Q('L1', 'How many corners does a hexagon have?', 6, strat='Count systematically', noun=('corner', 'corners', 'vertex', 'vertices'),
  h='A hexagon has 6 sides.\nA shape has as many corners as sides, so it has 6 corners.')
Q('L1', 'Which shape has 4 equal sides and 4 right angles?', 'square', 'word', accept=['square', 'a square', 'squares'], wrong=['rectangle', 'rhombus'],
  strat='Spot the structure', h='4 equal sides and 4 right angles: that is a square.')
Q('L1', 'How many lines of symmetry does a rectangle that is not a square have?', 2, strat='Count in layers / Visualise', noun=('line', 'lines', 'line of symmetry', 'lines of symmetry'),
  h='Fold it top to bottom: the halves match. Fold it left to right: they match.\nFolding along a diagonal does not match.\nSo it has 2 lines of symmetry.')
Q('L1', 'How many lines of symmetry does a square have?', 4, strat='Count in layers / Visualise', noun=('line', 'lines', 'line of symmetry', 'lines of symmetry'),
  h='Up and down, across, and along both diagonals.\nSo a square has 4 lines of symmetry.')
Q('L1', 'What is a shape with 4 straight sides called?', 'quadrilateral', 'word', accept=['quadrilateral', 'a quadrilateral', 'quadrilaterals'], wrong=['pentagon', 'triangle'],
  strat='Count systematically', h='Quad means 4.\nA shape with 4 straight sides is a quadrilateral.')
sy = ['......', '.####.', '..##..', '..##..', '......']
Q('L1', 'Is the dashed line a line of symmetry of the shaded shape?', 'yes', 'word', accept=['yes'], wrong=['no'], strat='Count in layers / Visualise',
  fig=SQ(6, 5, [sy], line={'x': 3}), h='Fold along the dashed line.\nEach row has the same number of shaded squares on each side.\nThe halves match, so yes.')
Q('L2', 'I have 4 sides. My opposite sides are equal and parallel, and all my angles are right angles, but my sides are not all equal. What am I?', 'rectangle', 'word',
  accept=['rectangle', 'a rectangle', 'rectangles'], wrong=['square', 'rhombus'], strat='Spot the structure',
  h='4 right angles and opposite sides equal: a rectangle or a square.\nThe sides are not all equal, so it is not a square.\nIt is a rectangle.')
Q('L2', 'How many more sides does a hexagon have than a pentagon?', 6 - 5, strat='Count systematically', noun=('side', 'sides'),
  h='A hexagon has 6 sides and a pentagon has 5.\n6 − 5 = 1 more side.')
Q('L2', 'Jack draws 2 triangles and 3 squares. How many corners do his shapes have altogether?', 2 * 3 + 3 * 4, strat='Work step by step', noun=('corner', 'corners'),
  h='2 triangles: 2 × 3 = 6 corners.\n3 squares: 3 × 4 = 12 corners.\n6 + 12 = 18 corners.')
Q('L2', 'How many pairs of parallel sides does a regular hexagon have?', 6 // 2, strat='Count in layers / Visualise', noun=('pair', 'pairs'),
  fig={'t': 'polygon', 'need': 'H', 'regular': 6}, h='Each side of a regular hexagon is parallel to the side opposite it.\n6 sides make 6 ÷ 2 = 3 pairs.')
Q('L2', 'How many lines of symmetry does a regular pentagon have?', 5, strat='Count in layers / Visualise', noun=('line', 'lines', 'line of symmetry', 'lines of symmetry'),
  h='Each line goes from a corner to the middle of the opposite side.\nThere are 5 corners, so there are 5 lines of symmetry.')
Q('L2', 'How many of these capital letters have a line of symmetry: A, F, H, J?', 2, strat='Count systematically', noun=('letter', 'letters'),
  h='A folds down the middle. H folds down the middle and across.\nF and J do not fold onto themselves.\nSo 2 letters: A and H.')
Q('L2', 'A shape has 4 sides. Only 2 of its sides are parallel. Could it be a rectangle?', 'no', 'word', accept=['no'], wrong=['yes'], strat='Spot the structure',
  h='A rectangle has 2 pairs of parallel sides: all 4 sides are in a pair.\nThis shape has only 2 parallel sides, so it is not a rectangle.')
Q('L2', 'Which has more lines of symmetry: a square or a rectangle that is not a square?', 'square', 'word', accept=['square', 'a square', 'the square'],
  wrong=['rectangle', 'a rectangle'], strat='Count in layers / Visualise', h='A square has 4 lines of symmetry.\nA rectangle that is not a square has 2.\nSo the square has more.')
MC('I have 4 sides. I have exactly 2 lines of symmetry and no right angles. What am I?', True,
   [('a square', False, 'a square has 4 lines of symmetry and 4 right angles'), ('a rectangle', False, 'a rectangle has right angles'), ('a rhombus', True, None),
    ('a kite', False, 'a kite has only 1 line of symmetry'), ('a parallelogram', False, 'a parallelogram (not a rhombus or rectangle) has no line of symmetry')],
   'No right angles: not a square or a rectangle.\nA kite has 1 line of symmetry and a parallelogram has none.\nA rhombus folds along both diagonals: 2 lines.', 'Spot the structure')
MC('How many lines of symmetry does a regular hexagon have?', 6,
   [(R(6), None), (R(3), 'counted only the lines through opposite corners'), (R(2), 'counted only the up-and-down and across lines'),
    (R(12), 'counted each line twice, once at each end'), (R(1), 'counted only the up-and-down line')],
   '3 lines go through opposite corners.\n3 lines go through the middles of opposite sides.\n3 + 3 = 6 lines of symmetry.', 'Count in layers / Visualise')
sd = 3 * 3 + 2 * 4 + 5
MC('Hana draws 3 triangles, 2 squares and 1 pentagon. How many sides do her shapes have altogether?', sd,
   [(R(sd), None), (R(3 + 2 + 1), 'counted the shapes, not the sides'), (R(3 * 3 + 2 * 4 + 4), 'thought a pentagon has 4 sides'),
    (R(3 * 3 + 2 * 4 + 6), 'thought a pentagon has 6 sides'), (R(3 + 4 + 5), 'counted the sides of one of each shape')],
   '3 triangles: 3 × 3 = 9 sides.\n2 squares: 2 × 4 = 8 sides.\n1 pentagon: 5 sides.\n9 + 8 + 5 = 22 sides.', 'Work step by step')
plus = ['.....', '..#..', '.###.', '..#..', '.....']
MC('How many lines of symmetry does the shaded shape have?', 4,
   [(R(4), None), (R(1), 'found only the up-and-down line'), (R(2), 'found only the up-and-down and across lines'), (R(3), 'missed one of the slanting lines'),
    (R(8), 'counted each line twice, once at each end')],
   'Fold up and down, and across: the halves match.\nFold along each slanting line through the corners of the middle square: they match too.\nSo there are 4 lines of symmetry.',
   'Count in layers / Visualise', fig=SQ(5, 5, [plus]))
MC('Which of these is true?', True,
   [('A square is a special rectangle.', True, None), ('A rectangle always has 4 equal sides.', False, 'mixed up a rectangle and a square'),
    ('A triangle can have 2 parallel sides.', False, 'thought any 2 sides can be parallel'), ('A hexagon has 8 corners.', False, 'mixed up a hexagon and an octagon'),
    ('Every quadrilateral has a line of symmetry.', False, 'thought every 4-sided shape folds in half exactly')],
   'A square has 4 right angles and opposite sides equal, so it is a rectangle.\nIt is a special one because all 4 sides are equal.', 'Spot the structure')
MC('How many pairs of parallel sides does a regular octagon have?', 8 // 2,
   [(R(4), None), (R(8), 'counted the sides, not the pairs'), (R(2), 'found only the top-and-bottom and left-and-right pairs'), (R(3), 'missed one of the slanting pairs'),
    (R(0), 'thought slanting sides cannot be parallel')],
   'Each side of a regular octagon is parallel to the side opposite it.\n8 sides make 8 ÷ 2 = 4 pairs.', 'Count in layers / Visualise',
   fig={'t': 'polygon', 'need': 'H', 'regular': 8})

# ============================================================================ Unit 15 Combining, splitting and moving shapes (Years 3-4)
unit(15)
card('🧩', 'Combining shapes', 'Join shapes along matching sides to make new shapes.',
     'Two equal squares joined side to side make a rectangle. Two equal right-angled triangles can make a square, a larger triangle or a parallelogram.',
     'Join 2 equal squares along one side.\n2 squares side by side: 2 long, 1 wide\nThey make a rectangle',
     'joining shapes with a gap or an overlap.')
card('✂️', 'Splitting shapes', 'Cut a shape into parts; the parts together are the whole shape.',
     'A cut along a diagonal splits a square into 2 equal triangles. Cutting along both diagonals makes 4 equal triangles.',
     f'Cut a square into 4 equal smaller squares.\none cut down the middle, one cut across\n= {2} cuts',
     'thinking every cut makes only one new piece.')
card('↔️', 'Slides, flips and turns', 'A slide moves, a flip mirrors, a turn spins.',
     'A slide moves a shape without turning it. A flip turns it over, like a mirror image. A turn spins it about a point, like a clock hand.',
     'The letter F slides 3 squares to the right.\nIt still faces the same way\nIt is a slide, not a flip',
     'calling a flip a turn because the shape looks different.')
card('🔁', 'Half turns and quarter turns', 'Some shapes look the same after a half turn.',
     'A half turn is two quarter turns. Letters like S, Z and N look the same after a half turn; letters like F and L do not.',
     f'Make 3 quarter turns clockwise.\nTo get back to the start you need 4 quarter turns\n= {4 - 3} more quarter turn clockwise',
     'thinking a turn and a flip always give the same shape.')
Q('L1', 'You cut a square into 4 equal smaller squares with straight cuts. How many cuts do you need?', 2, strat='Draw a diagram', noun=('cut', 'cuts'),
  h='One cut down the middle makes 2 rectangles.\nOne cut across the middle splits each of them in two.\nSo 2 cuts.')
Q('L1', 'When you slide a shape, does it change its size?', 'no', 'word', accept=['no'], wrong=['yes'], strat='Count in layers / Visualise',
  h='A slide only moves the shape.\nIts size and shape stay the same.')
Q('L1', 'A shape is turned over like a page in a book. Is that a slide, a flip or a turn?', 'flip', 'word', accept=['flip', 'a flip'], wrong=['slide', 'turn'],
  strat='Count in layers / Visualise', h='Turning a shape over makes its mirror image.\nThat is a flip.')
Q('L1', 'A square is cut along both of its diagonals. How many triangles do you get?', 4, strat='Draw a diagram', noun=('triangle', 'triangles'),
  h='The two diagonals cross in the middle.\nThey cut the square into 4 equal triangles.')
Q('L1', 'A shape spins about a point, like the hands of a clock. Is that a slide, a flip or a turn?', 'turn', 'word', accept=['turn', 'a turn'], wrong=['slide', 'flip'],
  strat='Count in layers / Visualise', h='Spinning about a point is a turn.')
Q('L1', 'A rectangle is 3 squares long and 2 squares wide. How many small squares make it?', 3 * 2, strat='Spot the structure', noun=('square', 'squares'),
  h='There are 2 rows of 3 squares.\n2 × 3 = 6 squares.')
Q('L1', 'Which letter looks the same after a half turn: Z, E or K?', 'Z', 'word', accept=['Z'], wrong=['E', 'K'], strat='Count in layers / Visualise',
  h='Turn the page upside down.\nZ still looks like Z. E and K do not.')
la = {(0, 0), (1, 0), (2, 0), (2, 1)}
Q('L1', 'Shape A moves to shape B. Is that a slide, a flip or a turn?', 'slide', 'word', accept=['slide', 'a slide'], wrong=['flip', 'turn'],
  strat='Count in layers / Visualise', fig=SQ(8, 4, [(sq_rows(la, 8, 4, 1, 1), 'A'), (sq_rows(la, 8, 4, 1, 5), 'B')]),
  h='Shape B is the same as shape A, facing the same way.\nIt has only moved to the right.\nSo it is a slide.')
Q('L2', 'A rectangle 4 squares long and 2 squares wide is cut into 2 equal squares. How many small squares are in each piece?', R(4 * 2, 2), strat='Draw a diagram',
  noun=('square', 'squares'), h='The rectangle has 4 × 2 = 8 small squares.\nCut into 2 equal pieces: 8 ÷ 2 = 4 small squares in each.')
Q('L2', 'Which letter looks the same after a flip from left to right: B, A or R?', 'A', 'word', accept=['A'], wrong=['B', 'R'], strat='Count in layers / Visualise',
  h='A flip from left to right is a mirror image.\nA looks the same in a mirror held beside it. B and R face the other way.')
Q('L2', 'You make a quarter turn and then another quarter turn the same way. Which single turn is that the same as?', 'half turn', 'word',
  accept=['half turn', 'a half turn', 'half a turn', 'half', 'half-turn', '1/2 turn', 'a 1/2 turn'], wrong=['quarter turn', 'full turn'], strat='Count in layers / Visualise',
  h='2 quarter turns make a half turn.')
sa, sb = {(0, 0), (0, 1), (1, 1)}, {(0, 0), (1, 0), (1, 1), (1, 2)}
Q('L2', 'Shapes A and B are put together. How many squares do they cover altogether?', len(sa) + len(sb), strat='Work step by step', noun=('square', 'squares'),
  fig=SQ(8, 4, [(sq_rows(sa, 8, 4, 1, 1), 'A'), (sq_rows(sb, 8, 4, 1, 4), 'B')]), h='Shape A covers 3 squares.\nShape B covers 4 squares.\n3 + 4 = 7 squares.')
Q('L2', 'Two equal squares are joined side to side. What shape do they make?', 'rectangle', 'word', accept=['rectangle', 'a rectangle'], wrong=['square', 'triangle'],
  strat='Draw a diagram', h='The new shape is 2 squares long and 1 square wide.\nIt has 4 right angles but not 4 equal sides: a rectangle.')
Q('L2', 'One corner is cut off a square with one straight cut. How many corners does the new shape have?', 4 - 1 + 2, strat='Draw a diagram', noun=('corner', 'corners'),
  h='The cut removes 1 corner of the square.\nIt makes 2 new corners where it meets the sides.\n4 − 1 + 2 = 5 corners.')
Q('L2', 'A shape makes a half turn, and then another half turn. Does it look the same as it did at the start?', 'yes', 'word', accept=['yes'], wrong=['no'],
  strat='Count in layers / Visualise', h='Two half turns make a full turn.\nAfter a full turn a shape is back where it started.')
Q('L2', 'How many different shapes can you make by joining 3 equal squares edge to edge? Flips and turns count as the same shape.', 2, strat='List systematically',
  noun=('shape', 'shapes'), h='All 3 in a row: a straight line.\nTwo in a row and one on the side at an end: an L.\nEvery other way is a flip or turn of these, so 2 shapes.')
lt = sq_rot(la)
MC('What move takes shape A to shape B?', True,
   [('a slide', False, 'looked only at the new place, not which way it faces'), ('a flip', False, 'mixed up a flip and a turn'),
    ('a quarter turn', True, None), ('a half turn', False, 'turned twice as far'), ('no move: they are different shapes', False, 'did not see that the shape has turned')],
   'Shape B faces a different way, so it is not a slide.\nTurn shape A a quarter turn clockwise: its long side lies flat and its foot points down.\nThat is shape B, so it is a quarter turn.',
   'Count in layers / Visualise', fig=SQ(8, 4, [(sq_rows(la, 8, 4, 1, 1), 'A'), (sq_rows(lt, 8, 4, 1, 4), 'B')]))
MC('Two equal right-angled triangles are each half of a square. They are joined along a full side. Which shape can they NOT make?', True,
   [('a square', False, 'joined along their longest sides they make a square'), ('a larger triangle', False, 'did not try joining two short sides to make one straight side'),
    ('a parallelogram', False, 'joined along a short side, turned, they make a parallelogram'), ('a pentagon', True, None),
    ('a quadrilateral', False, 'a square and a parallelogram are both quadrilaterals')],
   'Two triangles joined along a full side make a shape with 3 or 4 corners.\nA pentagon has 5 corners, so they cannot make one.', 'Count in layers / Visualise')
hl = [L_ for L_ in 'HNSZXT' if L_ != 'T']
MC('How many of these capital letters look the same after a half turn: H, N, S, Z, X, T?', len(hl),
   [(R(len(hl)), None), (R(len(hl) + 1), 'thought T looks the same'), (R(2), 'counted only H and X, which also fold both ways'),
    (R(len(hl) - 1), 'missed N, which looks the same after a half turn'), (R(1), 'counted only X')],
   'Turn each letter upside down.\nH, N, S, Z and X look the same; T does not.\nSo 5 letters.', 'List systematically')
d15 = cell_move('C5', 3, -2)
MC('A shape slides 3 squares to the right and 2 squares down on a grid map. The corner of the shape in C5 moves to which square?', d15,
   [(d15, d15, None), (cell_move('C5', 3, 2), cell_move('C5', 3, 2), 'moved up instead of down'), (cell_move('C5', 2, -3), cell_move('C5', 2, -3), 'swapped the moves right and down'),
    (cell_move('C5', -2, -2), cell_move('C5', -2, -2), 'moved left instead of right'), (cell_move('C5', 3, 0), cell_move('C5', 3, 0), 'forgot the move down')],
   '3 right: C → D → E → F.\n2 down: 5 → 4 → 3.\nSo it moves to F3.', 'Draw a diagram')
MC('A shape makes a quarter turn clockwise 3 times. Which single turn takes it back to where it started?', True,
   [('a quarter turn clockwise', True, None), ('a quarter turn anticlockwise', False, 'turned back one quarter: that leaves a half turn'),
    ('a half turn', False, 'thought 3 quarter turns make a half turn'), ('a full turn', False, 'a full turn changes nothing, so it stays 3 quarters round'),
    ('no turn is needed', False, 'thought 3 quarter turns make a full turn')],
   'A full turn is 4 quarter turns.\nIt has made 3, so 1 more quarter turn clockwise takes it back to the start.', 'Count in layers / Visualise')
pa, pb = {(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)}, {(0, 1), (1, 0), (1, 1)}
assert len(pa | {(r_, c + 2) for r_, c in pb}) == 8 and (pa | {(r_, c + 2) for r_, c in pb}) == {(r_, c) for r_ in range(2) for c in range(4)}
rl = R(len(pa) + len(pb), 2)
MC('Shapes A and B fit together, with no gaps, to make a rectangle 2 squares tall. How many squares long is the rectangle?', rl,
   [(rl, None), (R(len(pa) + len(pb)), 'gave the number of squares, not the length'), (R(len(pa)), 'counted only shape A'), (R(len(pb)), 'counted only shape B'),
    (R(2 * (len(pa) + len(pb))), 'multiplied the squares by 2')],
   'A covers 5 squares and B covers 3: 8 squares in all.\nThe rectangle is 2 squares tall, so it is 8 ÷ 2 = 4 squares long.', 'Spot the structure',
   fig=SQ(9, 5, [(sq_rows(pa, 9, 5, 1, 1), 'A'), (sq_rows(pb, 9, 5, 1, 5), 'B')]))

# ============================================================================ Unit 16 Area (Years 3-4)
unit(16)
card('🟩', 'Area is the space inside', 'Count the squares that cover a shape.',
     'Area is how much surface a shape covers. Cover the shape with equal squares, with no gaps or overlaps, and count them.',
     f'A rectangle is covered by 2 rows of 5 squares.\n5 + 5 = {5 + 5}\nIts area is 10 squares',
     'counting the squares around the edge only.')
card('🧮', 'Rows of squares', 'Rows × squares in each row gives the area.',
     'Instead of counting one by one, count the squares in one row and multiply by the number of rows.',
     f'3 rows of 6 squares:\n3 × 6 = {3 * 6}\nArea = 18 squares',
     'adding the rows and the squares in a row (3 + 6) instead of multiplying.')
card('📐', 'Square centimetres and square metres', '1 cm² is a square 1 cm by 1 cm.',
     'Small areas, like a stamp, are measured in square centimetres (cm²). Large areas, like a floor, are measured in square metres (m²).',
     f'A rug is 2 m long and 1 m wide.\nIt is covered by 2 squares of 1 m by 1 m\nArea = {2 * 1} m²',
     'writing the area of a floor in cm, not m².')
card('◩', 'Half squares', 'Two half squares make one whole square.',
     'When a shape has half squares, count the whole squares, then add one whole square for every two halves.',
     f'4 whole squares and 2 half squares:\n2 halves make 1 whole\n4 + 1 = {4 + 1} squares',
     'counting each half square as a whole square.')
r16 = ['.......', '.#####.', '.#####.', '.......']
Q('L1', 'Each square is 1 cm². What is the area of the shaded rectangle?', sq_area(r16), 'area', unit='cm²', strat='Spot the structure',
  fig=SQ(7, 4, [r16], unit='cm²'), h='There are 2 rows of 5 squares.\n2 × 5 = 10.\nThe area is 10 cm².')
Q('L1', 'A rectangle has 3 rows of 6 squares. How many squares cover it?', 3 * 6, 'area', unit='squares', strat='Spot the structure',
  h='3 rows of 6 squares.\n3 × 6 = 18 squares.')
Q('L1', 'Which unit would you use for the area of a classroom floor: cm² or m²?', 'm²', 'word', accept=['m²', 'm2', 'square metres', 'square metre'], wrong=['cm²', 'cm2'],
  strat='Convert units first', h='A floor is large.\nUse square metres (m²).')
hs = ['......', '.##a..', '.##b..', '......']
Q('L1', 'Each square is 1 cm². What is the area of the shaded shape?', sq_area(hs), 'area', unit='cm²', strat='Spot the structure',
  fig=SQ(6, 4, [hs], unit='cm²'), h='Count the whole squares: 4.\nThere are 2 half squares, which make 1 whole.\n4 + 1 = 5 cm².')
Q('L1', 'A square has sides 3 cm long. How many 1 cm squares cover it?', 3 * 3, 'area', unit='squares', strat='Spot the structure',
  also=['9 cm²', '9 cm2', '9 square centimetres', '9 square centimeters'],
  h='It is 3 rows of 3 squares.\n3 × 3 = 9 squares.')
cb_rows = ['........', '.....###', '.....#..', '........']
ca_rows = ['........', '.##.....', '.##.....', '.##.....']
assert sq_area(ca_rows) > sq_area(cb_rows)
Q('L1', 'Which shape has the larger area, A or B?', 'A', 'word', accept=['A', 'shape A'], wrong=['B', 'shape B'], strat='Spot the structure',
  fig=SQ(8, 4, [(ca_rows, 'A'), (cb_rows, 'B')]), h='Count the squares.\nA covers 6 squares and B covers 4.\nSo A has the larger area.')
Q('L1', 'A rug is 2 m long and 1 m wide. What is its area?', 2 * 1, 'area', unit='m²', strat='Spot the structure',
  h='It is covered by 2 squares of 1 m by 1 m.\nThe area is 2 m².')
Q('L1', 'How many half squares make 4 whole squares?', 4 * 2, strat='Spot the structure', noun=('half square', 'half squares', 'half', 'halves'),
  h='Each whole square is 2 half squares.\n4 × 2 = 8 half squares.')
Q('L2', 'Rectangle P is 7 squares long and 3 squares wide. Rectangle Q is 5 squares long and 4 squares wide. Which rectangle has the larger area, P or Q?',
  'P' if 7 * 3 > 5 * 4 else 'Q', 'word', accept=['P', 'rectangle P'], wrong=['Q', 'rectangle Q'], strat='Spot the structure',
  h='P: 3 rows of 7 = 21 squares.\nQ: 4 rows of 5 = 20 squares.\n21 is more than 20, so P has the larger area.')
lsh = ['......', '.####.', '.####.', '.##...', '.##...', '......']
Q('L2', 'Each square is 1 m². What is the area of the shaded L-shape?', sq_area(lsh), 'area', unit='m²', strat='Work step by step',
  fig=SQ(6, 6, [lsh], unit='m²'), h='Split it: the top part is 2 rows of 4 = 8 squares.\nThe bottom part is 2 rows of 2 = 4 squares.\n8 + 4 = 12 m².')
Q('L2', 'A garden bed is 5 m long and 3 m wide. Kai covers it with paving squares that are 1 m by 1 m. How many paving squares does he need?', 5 * 3,
  strat='Spot the structure', noun=('paving square', 'paving squares', 'square', 'squares'), also=['15 m²', '15 m2', '15 square metres', '15 square meters'],
  h='3 rows of 5 paving squares.\n3 × 5 = 15 paving squares.')
Q('L2', 'A rectangle has an area of 24 cm². It is 6 cm long. How wide is it?', R(24, 6), 'len', unit='cm', strat='Working backwards',
  h='Length × width = area.\n6 × ☐ = 24.\n6 × 4 = 24, so it is 4 cm wide.')
Q('L2', 'A square is cut in half. Each half has an area of 8 cm². What is the area of the whole square?', 2 * 8, 'area', unit='cm²', strat='Working backwards',
  h='The square is 2 equal halves.\n2 × 8 = 16 cm².')
Q('L2', 'A wall has 4 rows of tiles with 7 tiles in each row. 5 of the tiles are broken. How many tiles are not broken?', 4 * 7 - 5, strat='Work step by step',
  noun=('tile', 'tiles'), h='4 × 7 = 28 tiles in all.\n28 − 5 = 23 tiles are not broken.')
tri = ['a...', '#a..', '##a.', '###a']
Q('L2', 'Each square is 1 cm². What is the area of the shaded triangle?', sq_area(tri), 'area', unit='cm²', strat='Spot the structure',
  fig=SQ(4, 4, [tri], unit='cm²'), h='Count the whole squares: 1 + 2 + 3 = 6.\nThere are 4 half squares, which make 2 wholes.\n6 + 2 = 8 cm².')
Q('L2', 'Do a rectangle 2 squares by 6 squares and a rectangle 3 squares by 4 squares have the same area?', 'yes' if 2 * 6 == 3 * 4 else 'no', 'word',
  accept=['yes'], wrong=['no'], strat='Spot the structure', h='2 × 6 = 12 squares.\n3 × 4 = 12 squares.\nYes, they have the same area.')
nt = 12; rects = [(a_, nt // a_) for a_ in range(1, nt + 1) if nt % a_ == 0 and a_ <= nt // a_]
MC('Ella has 12 square tiles. She uses all of them to make a rectangle. How many different rectangles can she make? (A 2 by 6 and a 6 by 2 count as the same.)', len(rects),
   [(R(len(rects)), None), (R(2 * len(rects)), 'counted 2 by 6 and 6 by 2 as different'), (R(len(rects) - 1), 'forgot the 1 by 12 row'),
    (R(len(rects) + 1), 'also counted 2 by 3, which uses only 6 tiles'), (R(nt), 'gave the number of tiles')],
   'List the pairs that multiply to 12: 1 × 12, 2 × 6, 3 × 4.\nSo she can make 3 different rectangles.', 'List systematically')
sha = ['.........', '.###b....', '.###a....', '.........']
shb = ['.........', '.......#.', '......##.', '.......a.']
dA, dB = sq_area(sha), sq_area(shb)
fullA, fullB = sum(r_.count('#') for r_ in sha), sum(r_.count('#') for r_ in shb)
allA, allB = sum(len(r_) - r_.count('.') for r_ in sha), sum(len(r_) - r_.count('.') for r_ in shb)
MC('Each square is 1 cm². How much larger is the area of shape A than the area of shape B?', dA - dB,
   [(dA - dB, None), (R(fullA - fullB), 'counted only the whole squares'), (R(allA - allB), 'counted each half square as a whole square'),
    (dA + dB, 'added the two areas'), (dA, 'gave the area of shape A')],
   f'A: {fullA} whole squares and {allA - fullA} half squares = {G(dA)} cm².\nB: {fullB} whole squares and {allB - fullB} half square = {G(dB)} cm².\n{G(dA)} − {G(dB)} = {G(dA - dB)} cm².', 'Work step by step',
   fig=SQ(9, 4, [(sha, 'A'), (shb, 'B')], unit='cm²'), fmt='cm²')
fl16 = 4 * 3 * 5
MC('A floor is 4 m long and 3 m wide. It is covered with tiles that are 1 m by 1 m. Each tile costs $5. How much do the tiles cost?', fl16,
   [(R(fl16), None), (R((4 + 3) * 5), 'added 4 and 3 instead of multiplying'), (R(4 * 3), 'gave the number of tiles, not the cost'),
    (R((4 + 3 + 4 + 3) * 5), 'used the distance around the floor'), (R(4 * 3 + 5), 'added $5 instead of multiplying')],
   '4 × 3 = 12 tiles.\n12 × $5 = $60.', 'Work step by step', fmt='money')
cut = (6 // 2) * (4 // 2)
MC('A rectangle 6 cm long and 4 cm wide is cut into squares that are 2 cm by 2 cm. How many squares are there?', cut,
   [(R(cut), None), (R(6 * 4), 'gave the area of the rectangle in cm²'), (R(6 * 4, 2), 'divided the area by 2, not by the area of one square (4 cm²)'),
    (R(6 // 2 + 4 // 2), 'added 3 and 2 instead of multiplying'), (R(6 + 4), 'added the length and the width')],
   'Along the length: 6 ÷ 2 = 3 squares.\nAlong the width: 4 ÷ 2 = 2 squares.\n3 rows... 2 rows of 3 = 6 squares.', 'Draw a diagram')
dbl = 20 * 2
MC('A rectangle has an area of 20 squares. Its length is doubled and its width stays the same. What is its new area?', dbl,
   [(R(dbl), None), (R(20 * 4), 'doubled the length and the width'), (R(20 + 5), 'added 5 to the area'), (R(20), 'thought the area stays the same'),
    (R(20 + 10), 'added 10 to the area')],
   'Doubling the length makes 2 copies of the rectangle side by side.\nSo the area doubles: 2 × 20 = 40 squares.', 'Scaling')
sz = [(5, 5), (6, 4), (9, 2), (12, 1), (4, 4)]
big = max(sz, key=lambda p_: p_[0] * p_[1])
MC('Which has the largest area?', True,
   [('a square 5 cm by 5 cm', True, None), ('a rectangle 6 cm by 4 cm', False, 'thought it is larger because 6 cm is longer than 5 cm'),
    ('a rectangle 9 cm by 2 cm', False, 'added the sides: 9 + 2 is the most'), ('a rectangle 12 cm by 1 cm', False, 'chose the longest side'),
    ('a square 4 cm by 4 cm', False, 'picked a square without checking its size')],
   'Work out each area: 5 × 5 = 25, 6 × 4 = 24, 9 × 2 = 18, 12 × 1 = 12, 4 × 4 = 16 (cm²).\n25 cm² is the largest: the 5 cm by 5 cm square.', 'Spot the structure')
assert big == (5, 5)

# ============================================================================ key placement
def place_keys(bank, base=None):
    """Put the options of every multiple-choice question in order and set its key. Numeric options go smallest first or
    largest first; text options keep their order with the right one moved to a chosen letter. The choices are made so the
    keys spread over A-E as evenly as possible (a greedy pass, then single changes while they make the spread more even).
    Deterministic: the same bank gives the same keys. base: the key counts already placed (Phase 3a-2 places units 9-16
    on top of the keys of units 1-8, which are placed first on their own and so are exactly as in Phase 3a-1).
    Returns the counts."""
    mcs = [e for e in bank if e['kind'] == 'mc']
    def orders(e):
        right = next(o for o in e['opts'] if o['why'] is None)
        if e['numeric']:
            asc = sorted(e['opts'], key=lambda o: R(o['v'])); return [asc, asc[::-1]]
        rest = [o for o in e['opts'] if o is not right]
        return [rest[:k_] + [right] + rest[k_:] for k_ in range(5)]
    choices = [orders(e) for e in mcs]
    keyof = lambda e, o: 'ABCDE'[[z['why'] for z in o].index(None)]
    cnt = dict(base) if base else {L_: 0 for L_ in 'ABCDE'}; pick = []; total = len(mcs) + (sum(base.values()) if base else 0)
    for e, ch in zip(mcs, choices):
        j = min(range(len(ch)), key=lambda j_: (cnt[keyof(e, ch[j_])], j_)); pick.append(j); cnt[keyof(e, ch[j])] += 1
    cost = lambda c: sum((v_ * 5 - total) ** 2 for v_ in c.values())
    better = True
    while better:
        better = False
        for i_, (e, ch) in enumerate(zip(mcs, choices)):
            for j in range(len(ch)):
                if j == pick[i_]: continue
                c2 = dict(cnt); c2[keyof(e, ch[pick[i_]])] -= 1; c2[keyof(e, ch[j])] += 1
                if cost(c2) < cost(cnt): cnt, pick[i_], better = c2, j, True
    for e, ch, j in zip(mcs, choices, pick):
        order = ch[j]; right = next(o for o in order if o['why'] is None)
        e['opts'] = order; e['a'] = keyof(e, order)
        e['mc'] = [o['text'] for o in order]; e['alts'] = []; e['w'] = []
        e['h_full'] = e['h'].rstrip('.') + f'.\nSo the answer is {e["a"]}: {right["text"]}.'
    return cnt
KEYS_1_8 = place_keys([e for e in BANK if e['unit'] <= 8])
place_keys([e for e in BANK if e['unit'] > 8], KEYS_1_8)

# ============================================================================ checks
def parse_num(s):
    t = str(s).replace(TS, '').replace(' ', '').replace(',', '').replace('$', '').replace('−', '-')
    return R(t)

UNIT_RE = re.compile(r'\s*(square centimet(?:re|er)s|square met(?:re|er)s|square units|squares|cm squared|m squared|square cm|square m|sq cm|sq m|'
                     r'centimet(?:re|er)s?|millimet(?:re|er)s?|met(?:re|er)s?|cm²|cm2|m²|m2|cm|mm|m)$')
def parse_any(s):
    """A typed number with a unit, a fraction or a mixed number, parsed (Phase 3a-2): "35 cm", "12 cm²", "1 3/4", "3/8",
    ".5 m"; "2 m 45 cm" in metres."""
    t = str(s).replace(TS, '').strip()
    m_ = re.fullmatch(r'(\d+)\s*(?:m|met(?:re|er)s?)\s+(\d+)\s*(?:cm|centimet(?:re|er)s?)', t)
    if m_: return R(m_.group(1)) + R(int(m_.group(2)), 100)
    t = UNIT_RE.sub('', t).strip()
    m_ = re.fullmatch(r'(\d+)\s+(\d+)/(\d+)', t)
    if m_: return R(m_.group(1)) + R(int(m_.group(2)), int(m_.group(3)))
    return parse_num(t)

def same_value(e, s):
    """Parse a typed answer or alt back and compare it with the computed value."""
    try:
        if e['kind'] == 'word': return s.strip().lower() in [z.lower() for z in [e['val']] + e['accept']]
        if e['kind'] == 'cell': return s.replace(' ', '').upper() == e['val']
        if s in e.get('also', ()): return parse_any(s) == R(e['val'])
        if e['kind'] == 'frac' and s in e['accept']: return True
        if e['kind'] in ('frac', 'mixed', 'len', 'area'):
            for nn in e.get('noun') or ():
                if s.endswith(' ' + nn): s = s[:-len(nn) - 1]; break
            return parse_any(s) == R(e['val'])
        for nn in e.get('noun') or ():           # "<answer> <noun>": the noun must be the question's own, then the number
            if s.endswith(' ' + nn): s = s[:-len(nn) - 1]; break
        return parse_num(s) == R(e['val'])
    except Exception:
        return False

def opt_value_ok(e, o):
    """An option's text parsed back equals its computed value (numbers and money); text options are checked by value."""
    if not e['numeric']: return True
    try: return parse_any(o['text']) == R(o['v'])
    except Exception: return False

def qid(e): return 's2-' + hash_id('s2|' + (e.get('idq') or e['q']))

def hint(e): return e.get('h_full') or e['h']
def item(e):
    o = {'s': e['s'], 'q': e['q']}
    if e['kind'] == 'mc': o['mc'] = e['mc']; o['a'] = e['a']
    else: o['a'] = e['a']; o['alts'] = e['alts']
    if e.get('mixed'): o['mixed'] = True
    if e.get('form'): o['form'] = e['form']
    o['h'] = hint(e).replace('\n', '<br>')
    if e['kind'] == 'word': o['kind'] = 'word'; o['accept'] = [e['a']] + e['alts']
    o['strategy'] = e['strategy']
    if e['fig']: o['fig'] = e['fig']
    return o

HEADER = ('// Stage 2 (Years 3-4) course content: docs/courses-design.md section 3. Loaded by index.html only when the course\n'
          '// is chosen (COURSES entry \'s2\', with this file\'s content hash as its version). GENERATED by\n'
          '// tests/sympy_s2_bank.py --write: do not edit by hand. Every answer, alt and option is computed there.\n')
def content_js(units=None):
    units = units or UNITS; lines = []
    for u in units:
        o = {k_: u[k_] for k_ in ('id', 'num', 'title', 'strand', 'outcome', 'part', 'year', 'concepts')}
        o['questionPool'] = [item(e) for e in u['questionPool']]
        lines.append('    ' + json.dumps(o, ensure_ascii=False, separators=(',', ':')))
    return (HEADER + "registerCourseContent({\n  id: 's2',\n  pick: " + json.dumps(PICK).replace('"', '').replace(':', ': ').replace('{', '{ ').replace('}', ' }') + ",\n"
            "  levelNames: { " + ', '.join(f"{k_}: '{v_}'" for k_, v_ in LEVEL_NAMES.items()) + " },\n"
            '  units: [\n' + ',\n'.join(lines) + '\n  ]\n});\n')
S2_RE = re.compile(r"(\{id:'s2',[^\n]*?version:')([0-9a-f]{10})(')")

MARKER = '<!-- generated by tests/sympy_s2_bank.py --write: everything below this line -->'
def esc_md(s): return str(s).replace('|', '\\|').replace('\n', ' ')
def fig_summary(f):
    if not f: return ''
    if f['t'] == 'numberline':
        nv = lambda z: {'frac': F, 'mixed': MX}.get(f.get('fmt'), G)(R(str(z)))   # fractions as fractions (Phase 3a-2)
        s = f"number line {nv(f['from'])} to {nv(f['to'])}, step {f['step']}"
        if f.get('ask'): s += ', "?" at ' + ', '.join(nv(z) for z in f['ask'])
        if f.get('pts'): s += ', ' + ', '.join(f"{p_['l']} at {nv(p_['v'])}" for p_ in f['pts'])
        return s + f" ({'REQUIRED' if f['need'] == 'R' else 'HELPFUL'})"
    nd = f" ({'REQUIRED' if f['need'] == 'R' else 'HELPFUL'})"
    if f['t'] == 'fraction': return f"fraction {f['model']}, {f['parts']} equal parts, {f['shade']} shaded" + nd
    if f['t'] == 'gridmap':
        s = f"grid map, columns A–{COLS[f['cols'] - 1]}, rows 1–{f['rows']}"
        if f.get('marks'): s += '; ' + ', '.join(f"{m_['l']} in {m_['at']}" for m_ in f['marks'])
        if f.get('route'): s += '; route ' + ' → '.join(f['route'])
        if f.get('compass'): s += '; compass'
        return s + nd
    if f['t'] == 'clock': return f"clock, hands at {f['h']}:{f['m']:02d}" + nd
    if f['t'] == 'angpoint':
        return 'angles at a point, rays at ' + ', '.join(f'{r_}°' for r_ in f['rays']) + '; labels ' + ', '.join(l_ for l_ in f['labels'] if l_) + (', a straight line' if f.get('lines') else '') + nd
    if f['t'] == 'polygon': return (f"regular polygon, {f['regular']} sides, no labels" if f.get('regular') else f"polygon, {len(f['pts'])} sides") + nd
    if f['t'] == 'squares':
        s = f"squares grid {f['w']} × {f['h']}, " + ', '.join((f"shape {sh['l']}" if sh.get('l') else 'a shape') + f" of {G(sq_area(sh['rows']))} squares" for sh in f['shapes'])
        if f.get('line'): s += ', a dashed line ' + ', '.join(f'{k_} = {v_}' for k_, v_ in f['line'].items())
        if f.get('unit'): s += f", key \"Each square is 1 {f['unit']}\""
        return s + nd
    return f"{f['t']}" + nd
def review_part():
    md = [MARKER, '', '## Units', '', '| Unit | Title | Outcome | Part | Year | Phase | Built |', '|---|---|---|---|---|---|---|']
    for i_, (t_, o_, s_, p_) in enumerate(UNITS_SPEC, 1):
        md.append(f'| {i_} | {t_} | {o_} | {p_} | {YEAR_OF[p_]} | {PHASE_OF(i_)} | {"yes" if i_ in BUILT else "no"} |')
    keys = {L_: sum(1 for e in BANK if e['kind'] == 'mc' and e['a'] == L_) for L_ in 'ABCDE'}
    kp = lambda lo, hi: ', '.join(f"{L_} {sum(1 for e in BANK if e['kind'] == 'mc' and e['a'] == L_ and lo <= e['unit'] <= hi)}" for L_ in 'ABCDE')
    md += ['', '## Questions', '',
           f'{len(BANK)} questions in {len(UNITS)} units (8 L1, 8 L2, 6 L3 each). Every answer, alt and option below was computed from the',
           "question's numbers in tests/sympy_s2_bank.py and parsed back to the same value. Every L3 question is multiple choice;",
           'the key is in bold and each wrong option shows the mistake it comes from.', '',
           'L3 keys: ' + ', '.join(f'{L_} {n_}' for L_, n_ in keys.items()) + f' (units 1–8: {kp(1, 8)}; units 9–16: {kp(9, 16)}).', '']
    for u in UNITS:
        md += [f"### {u['num']} {u['title']} ({u['outcome']}, Part {u['part']}, {u['year']})", '',
               'Summary cards: ' + '; '.join(c_['title'] for c_ in u['concepts']) + '.', '']
        for e in u['questionPool']:
            md.append(f"#### `{qid(e)}` · {e['s']} · {e['strategy']}")
            md.append('')
            md.append(f"- **Question:** {esc_md(e['q'])}")
            if e['kind'] == 'mc':
                md.append('- **Options:** ' + ' · '.join((f"**{L_} {o['text']}** (right)" if o['why'] is None else f"{L_} {o['text']} ({o['why']})") for L_, o in zip('ABCDE', e['opts'])))
                md.append(f"- **Answer:** {e['a']}")
            else:
                md.append(f"- **Answer:** {esc_md(e['a'])}")
                md.append(f"- **Alts:** {esc_md(', '.join(e['alts'])) or '(none)'}")
            if e['fig']: md.append(f"- **Figure:** {fig_summary(e['fig'])}")
            md.append(f"- **Hint:** {esc_md(hint(e)).replace(chr(10), ' ')}")
            md.append('')
    return '\n'.join(md) + '\n'

US_SPELL = re.compile(r'\b(color|favorite|center|meter|liter|gray|neighbor|organize|realize|practice[sd]?\b(?= )|math\b)', re.I)
NAMES = {'Mia', 'Ravi', 'Aisha', 'Tom', 'Ben', 'Lena', 'Kai', 'Lily', 'Zara', 'Omar', 'Mei', 'Jun', 'Jack', 'Priya', 'Sam', 'Hana', 'Yusuf',
         'Ella', 'Ruby', 'Max', 'Arjun', 'Liam', 'Lucas', 'Leo'}
NODE_MC = r"""
const fs=require('fs');const h=fs.readFileSync(process.argv[1],'utf8');const code=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1].replace(/loadProgress\(\);renderHome\(\);\s*$/,'');
const A=new Function('document','localStorage','firebase','console',code+';return{markAnswer,figAlt,renderFig};')({getElementById:()=>null},{getItem:()=>null,setItem(){}},undefined,{warn(){},error(){},log(){}});
const qs=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(qs.map(q=>({typed:A.markAnswer(q.a,q),fig:q.fig?(()=>{try{const s=A.renderFig(q.fig);return{ok:/<svg/.test(s),alt:A.figAlt(q.fig)||''};}catch(e){return{ok:false,alt:String(e)}}})():null}))));"""

MARK_HTML = [HTML]
def student_forms(e):
    """What Years 3-4 students really type, made from the answer: (form, accepted?)."""
    v = e['val']; out = []
    if e['kind'] == 'num':
        v = R(v)
        if v.q == 1 and v >= 1000:
            p_ = plain(v); out += [(p_, True), (G(v).replace(TS, ' '), True), (re.sub(r'(?<=\d)(?=(\d{3})+$)', ',', p_), True), (G(v), True)]
        if 0 < v < 1: out += [(G(v), True), (G(v)[1:], True), (G(v) + '0' if len(G(v)) < 4 else G(v), True)]
        out += [(G(v + 1), False)]
    elif e['kind'] == 'money':
        v = R(v); out += [(M(v), True), (M(v)[1:], True), (f'{float(v):.2f}', True), ('$' + f'{float(v):.2f}', True), (M(v + R(1, 10)), False)]
    elif e['kind'] == 'word':
        out += [(z, True) for z in [e['val']] + e['accept']] + [(z.upper(), True) for z in [e['val']]] + [(z, False) for z in e['wrong']]
    elif e['kind'] == 'frac':
        v = R(v); out += [(F(v), True), (F(v).replace('/', ' / '), True), (F(v + R(1, v.q)), False)] + [(z, True) for z in e['accept']]
    elif e['kind'] == 'mixed':                    # 1 3/4, 1 and 3/4; 7/4 gets the "mixed number" reply (not right, not a mistake)
        v = R(v); out += [(MX(v), True), (MX(v).replace(' ', ' and ', 1), True), (F(v), False), (MX(v + 1), False)]
    elif e['kind'] == 'len':                      # 35 cm, 35cm, 35, 35 centimetres; .5 m; 2 m 45 cm
        v = R(v); u = e['u']; g_ = G(v)
        w_ = UNIT_WORD[u][0 if v == 1 else 1]; ou = {'cm': 'mm', 'mm': 'cm', 'm': 'cm'}[u]
        out += [(f'{g_} {u}', True), (f'{g_}{u}', True), (g_, True), (f'{g_} {w_}', True), (f'{g_} {US_WORD[w_]}', True), (f'{G(v + 1)} {u}', False),
                (f'{g_} {ou}', False), (f'{g_}{ou}', False), (f'{g_} {UNIT_WORD[ou][1]}', False), (f'{g_} {u}²', False)]
        if 0 < v < 1: out += [(g_[1:], True), (f'{g_[1:]} {u}', True)]
        if e['mcm']: m_, c_ = divmod(v * 100, 100); out += [(f'{m_} m {c_} cm', True), (f'{m_}m{c_}cm', True), (f'{m_} metres {c_} centimetres', True),
                                                             (f'{m_} meters {c_} centimeters', True), (f'{m_} m {c_} mm', False)]
    elif e['kind'] == 'area':                     # 12, 12 squares, 12 square units, 12 cm², 12 cm2, 12 square centimetres
        v = R(v); g_ = G(v); u = e['u']
        out += [(g_, True), (f'{g_} squares', True), (f'{g_} square units', True), (f'{G(v + 1)} squares', False)]
        if u == 'cm²': out += [(f'{g_} cm²', True), (f'{g_} cm2', True), (f'{g_}cm2', True), (f'{g_} square centimetres', True), (f'{g_} square centimeters', True),
                               (f'{g_} cm squared', True), (f'{g_} square cm', True), (f'{g_} sq cm', True), (f'{g_} cm', False), (f'{g_} m²', False), (f'{g_} m2', False)]
        if u == 'm²': out += [(f'{g_} m²', True), (f'{g_} m2', True), (f'{g_} square metres', True), (f'{g_} square meters', True), (f'{g_} m squared', True),
                              (f'{g_} sq m', True), (f'{g_} m', False), (f'{g_} cm²', False)]
    elif e['kind'] == 'cell':                     # C4, c4, C 4
        out += [(v, True), (v.lower(), True), (v[0] + ' ' + v[1:], True), (v[0].lower() + ' ' + v[1:], True), (cell_move(v, 0, 1), False)]
    return out

def run_checks(bank, units, content_text, html_text, doc_text):
    res = []
    def chk(name, okv, detail=''): res.append((name, bool(okv), detail))
    by = {}
    for e in bank: by.setdefault(e['unit'], {}).setdefault(e['s'], []).append(e)
    chk(f'counts: {N_UNITS} units × (8 L1 + 8 L2 + 6 L3) = {N_Q} questions', len(bank) == N_Q and len(units) == N_UNITS and all(len(by.get(u['id'], {}).get(l_, [])) == c_ for u in units for l_, c_ in LEVELS.items()),
        json.dumps({u['id']: {l_: len(by.get(u['id'], {}).get(l_, [])) for l_ in LEVELS} for u in units}))
    chk(f'units: units 1–{BUILT[-1]} in order, with the content map\'s titles, outcomes, strands and parts; year from the part (A Year 3, B Year 4, A/B Years 3–4); 23 units in the spec',
        len(UNITS_SPEC) == 23 and [(u['id'], u['num'], u['title'], u['outcome'], u['strand'], u['part'], u['year']) for u in units]
        == [(i_, f'Unit {i_}', *UNITS_SPEC[i_ - 1][:3], UNITS_SPEC[i_ - 1][3], YEAR_OF[UNITS_SPEC[i_ - 1][3]]) for i_ in BUILT])
    typed = [e for e in bank if e['kind'] != 'mc']; mcs = [e for e in bank if e['kind'] == 'mc']
    bad = [f"{e['unit']} {e['s']} {e['q'][:40]}: {z}" for e in typed for z in [e['a']] + e['alts'] if not same_value(e, z)]
    chk('sympy: every typed answer and alt parses back to the computed value', not bad, '; '.join(bad[:5]))
    chk('levels: every L3 question is multiple choice and no L1 or L2 question is', all((e['kind'] == 'mc') == (e['s'] == 'L3') for e in bank))
    mbad = []
    for e in mcs:
        if len(e['mc']) != 5 or len(set(e['mc'])) != 5: mbad.append(f"{qid(e)} not 5 different options")
        if e['a'] not in 'ABCDE' or len(e['a']) != 1: mbad.append(f"{qid(e)} key {e['a']}")
        hits = [L_ for L_, o in zip('ABCDE', e['opts']) if (o['v'] == e['val'] if not isinstance(e['val'], bool) else o['v'] is True)]
        if hits != [e['a']]: mbad.append(f"{qid(e)} the computed answer is option(s) {hits}, key {e['a']}")
        if any(not o['why'] for o in e['opts'] if o['v'] != e['val']): mbad.append(f"{qid(e)} a wrong option without its mistake")
        if not all(opt_value_ok(e, o) for o in e['opts']): mbad.append(f"{qid(e)} an option text is not its value")
    chk('multiple choice: 5 different options, a key A–E, exactly one option equal to the computed answer (the key), every wrong option from a named mistake', not mbad, '; '.join(mbad[:5]))
    keys = {L_: sum(1 for e in mcs if e['a'] == L_) for L_ in 'ABCDE'}
    chk(f'key spread: each of A–E is the key 12 to 26 times across the {len(mcs)} L3 questions of units 1–16 ({", ".join(f"{k_} {v_}" for k_, v_ in keys.items())})',
        len(mcs) == 6 * N_UNITS and all(12 <= v_ <= 26 for v_ in keys.values()), json.dumps(keys))
    old = unit_lines(BASE_S2) if BASE_S2 else {}
    new = unit_lines(content_js(units))
    gone = [i_ for i_ in range(1, 9) if old.get(i_) != new.get(i_)]
    chk('units 1–8 unchanged: every unit 1–8 line of content/s2.js (questions, answers, alts, options, keys, hints, cards) is byte-identical to origin/main\'s'
        + ('' if BASE_S2 else ' (origin/main has no content/s2.js: skipped)'), not BASE_S2 or (len(old) >= 8 and not gone), f'changed: units {gone}')
    chk('every question has a hint; every multiple-choice hint names the right option and says why', all(str(e['h']).strip() for e in bank)
        and all(f"answer is {e['a']}:" in hint(e) for e in mcs), '; '.join(e['q'][:40] for e in bank if not str(e['h']).strip()))
    chk(f'strategy tags: every question has one from the {len(STRATEGIES)} tags of the content map', all(e['strategy'] in STRATEGIES for e in bank),
        '; '.join(f"{qid(e)} {e['strategy']}" for e in bank if e['strategy'] not in STRATEGIES))
    chk('Summary cards: 3 or 4 per unit, each with the idea, a worked example and a common mistake',
        all(3 <= len(u['concepts']) <= 4 and all('<p>' in c_['detail'] and 'class="worked"' in c_['detail'] and re.search(r'class="tip">[^<]{10,}', c_['detail']) for c_ in u['concepts']) for u in units))
    ids = [qid(e) for e in bank]
    y9 = set(i_['id'] for i_ in json.load(open(os.path.join(HERE, 'ids-y9.json'), encoding='utf-8')).get('ids', []))
    chk('IDs: unique, start with "s2-", none is a Year 9 ID', len(set(ids)) == len(ids) and all(i.startswith('s2-') for i in ids) and not (set(ids) & y9),
        f'{len(set(ids))} unique of {len(ids)}')
    # numbers: 4 or more digits always grouped with a thin space; never a plain space or a comma as the separator
    nbad = [f"{qid(e)}: {m_}" for e in bank for txt in [e['q'], hint(e), e['a']] + (e['mc'] or []) for m_ in re.findall(r'(?<![\d.])\d{4,}(?![\d])', txt)]
    nbad += [f"{qid(e)}: {m_}" for e in bank for txt in [e['q'], hint(e)] + (e['mc'] or []) for m_ in re.findall(r'\d{1,3}(?:[ ,]\d{3})+(?!\d)', txt)]
    ctx = [c_['summary'] + ' ' + c_['detail'] for u in units for c_ in u['concepts']]
    nbad += [f"card: {m_}" for t_ in ctx for m_ in re.findall(r'(?<![\d.])\d{4,}(?![\d])|\d{1,3}(?:[ ,]\d{3})+(?!\d)', t_)]
    chk('numbers: every number of 4 or more digits is written with a thin space (36 450, 4 307) in questions, hints, answers, options and Summary cards', not nbad, '; '.join(nbad[:5]))
    wb = [qid(e) for e in bank if US_SPELL.search(e['q'] + ' ' + hint(e)) or 'NESA' in e['q']]
    used = {w_ for e in bank for w_ in re.findall(r"\b([A-Z][a-z]+)(?:'s)?\b", e['q'])}
    names = sorted(used & NAMES); odd = sorted(w_ for w_ in used if w_ not in NAMES and w_ not in COMMON_WORDS)
    chk(f'wording: Australian spelling, no NESA wording, first names only from the made-up list ({len(names)} used)', not wb and not odd, f'{wb} unknown capitalised words: {odd}')
    fbad = []
    for e in bank:
        f = e['fig']
        if not f: continue
        if f['t'] not in FIG_TYPES or f.get('need') not in ('R', 'H'): fbad.append(f"{qid(e)} type {f['t']} {f.get('need')}")
        at_ = ans_text(e).lower()
        given = at_ and re.search(r'(?<![\w])' + re.escape(ans_text(e)) + r'(?![\w])', e['q'])   # a labelled choice the question names ("a or b?")
        if at_ and not given and any(t_.strip().lower() == at_ for t_ in fig_texts(f)): fbad.append(f"{qid(e)} the answer {ans_text(e)} is a label in the figure")
        if f['t'] == 'gridmap' and e['kind'] in ('cell', 'mc'):
            cells = [m_['at'] for m_ in f.get('marks', [])] + f.get('route', [])
            if ans_text(e) in cells and ans_text(e) not in e['q']: fbad.append(f"{qid(e)} the answer cell {ans_text(e)} is marked on the map")
        if f['t'] == 'numberline' and not isinstance(e['val'], (str, bool, tuple)):
            lo, hi, st = R(str(f['from'])), R(str(f['to'])), R(str(f['step'])); n_ = int((hi - lo) / st) + 1; ev = f.get('every', 1)
            shown = [lo + st * i_ for i_ in range(n_) if i_ % ev == 0 and fl(lo + st * i_) not in [fl(z) for z in f.get('ask', []) + f.get('hide', [])]]
            ans = R(e['val']) if e['kind'] != 'mc' else R(e['val'])
            if ans in shown or any(p_['l'] == ans_text(e) for p_ in f.get('pts', [])): fbad.append(f"{qid(e)} the answer {ans_text(e)} is printed on the line")
    chk(f'figures: existing types only ({", ".join(sorted(FIG_TYPES))}), R or H, the answer never printed in the figure (a label, a tick number, a marked cell)', not fbad, '; '.join(fbad[:5]))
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
        chk('marking: every typed answer and alt accepted, every typical wrong answer rejected, no typed text accepted for a multiple-choice question', not acc and not rej and not mcr,
            f"{sum(len(e['w']) for e in bank)} wrong forms; not accepted: {acc[:4]}; not rejected: {rej[:4]}; mc: {mcr[:3]}")
        chk("cross-check: within each unit and level no question accepts another question's answer", not mk['col'], f"{len(mk['col'])} collisions: {mk['col'][:4]}")
    rows = [(e, f_, want) for e in bank for f_, want in student_forms(e)]
    pf_ = subprocess.run(['node', '-e', NODE_FORMS, MARK_HTML[0]], input=json.dumps([{'f': f_, 'q': dict(item(e), id=qid(e))} for e, f_, _ in rows], ensure_ascii=False),
                         capture_output=True, text=True, encoding='utf-8')
    try: got = json.loads(pf_.stdout)
    except Exception: got = None
    sbad = [] if got is None else [f"{qid(e)} {e['q'][:25]}: {f_!r} -> {g_}" for (e, f_, want), g_ in zip(rows, got) if (g_ == 'right') != want]
    chk(f'student forms: {len(rows)} typed forms marked as expected (4307, 4 307, 4,307; $5.75 and 5.75; 0.7 and .7; words with and without "and" and hyphens; one more is wrong)',
        got is not None and not sbad, f"{sbad[:4]} {(pf_.stderr or '')[-200:] if got is None else ''}")
    pm_ = subprocess.run(['node', '-e', NODE_MC, MARK_HTML[0]], input=json.dumps([dict(item(e), id=qid(e)) for e in bank], ensure_ascii=False), capture_output=True, text=True, encoding='utf-8')
    try: gm = json.loads(pm_.stdout)
    except Exception: gm = None
    gbad = ['node failed: ' + (pm_.stderr or '')[-200:]] if gm is None else []
    if gm is not None:
        for e, g_ in zip(bank, gm):
            if e['fig']:
                ans = ans_text(e) if e['fig']['t'] != 'clock' else ''   # a clock's numbers are its scale (docs/figures-2b2.md 3.6)
                if ans and re.search(r'(?<![\w])' + re.escape(ans) + r'(?![\w])', e['q']): ans = ''   # a labelled choice the question names
                if not g_['fig']['ok']: gbad.append(f"{qid(e)} figure not drawn")
                elif ans and re.search(r'(?<![\w.])' + re.escape(ans) + r'(?![\w/])', g_['fig']['alt'], re.I): gbad.append(f"{qid(e)} alt text gives {ans}: {g_['fig']['alt']}")
    chk('figures: every figure is drawn by renderFig, and the answer is not in its alt text', not gbad, '; '.join(gbad[:4]))
    chk('content/s2.js equals the --write output', content_text == content_js(units))
    mm = S2_RE.search(html_text)
    chk('index.html: the s2 version in COURSES = sha256(content/s2.js)[:10]', bool(mm) and mm.group(2) == version_of(content_text), mm.group(2) if mm else 'no s2 entry')
    chk('docs/s2-questions-review.md: the generated part is up to date', MARKER in doc_text and doc_text.split(MARKER, 1)[1] == review_part().split(MARKER, 1)[1])
    return res
FIG_TYPES = {'numberline', 'fraction', 'gridmap', 'angpoint', 'clock', 'polygon', 'squares', 'rectilinear', 'circle'}
def fig_texts(f):
    """Every text a figure draws (labels, names, side and angle labels), for the answer check."""
    out = []
    def walk(x, key=None):
        if isinstance(x, dict):
            for k_, v_ in x.items():
                if k_ in ('l', 'labels', 'sides', 'angles', 'names', 'centre') or isinstance(v_, (dict, list)): walk(v_, k_)
        elif isinstance(x, list):
            for v_ in x: walk(v_, key)
        elif isinstance(x, str) and key in ('l', 'labels', 'sides', 'angles', 'names', 'centre'): out.append(x)
    walk(f); return out
def ans_text(e):
    """The answer as a student reads it, without its unit: the right option of a multiple-choice question."""
    if e['kind'] == 'mc':
        t_ = next(o['text'] for o in e['opts'] if o['why'] is None)
        return re.sub(r'\s*(cm²|m²|cm|mm|m)$', '', t_.lstrip('$'))
    v = e['val']
    if e['kind'] in ('word', 'cell'): return str(v)
    if e['kind'] == 'frac': return F(v)
    if e['kind'] == 'mixed': return MX(v)
    return G(R(v))
def unit_lines(text):
    """content/s2.js: {unit id: its line}."""
    return {int(m_.group(1)): m_.group(0).rstrip(',') for m_ in re.finditer(r'^    \{"id":(\d+),.*$', text, re.M)}   # the last unit has no comma
try: BASE_S2 = subprocess.run(['git', 'show', 'origin/main:content/s2.js'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout or ''
except Exception: BASE_S2 = ''
COMMON_WORDS = {'Angles', 'Can', 'Could', 'Do', 'Does', 'Flips', 'Follow', 'Give', 'It', 'On', 'Only', 'Posts', 'Rectangle', 'Shapes', 'They', 'When',
                'You', 'Make', 'Start', 'For', 'He', 'She', 'Who', 'What', 'Write', 'Which', 'How', 'Use', 'Put', 'In', 'Is', 'Each', 'The', 'Ten', 'Four', 'Three', 'Two', 'One', 'Five', 'Six', 'Seven',
                'Eight', 'Nine', 'Then', 'Point', 'Saturday', 'Sunday', 'Monday', 'Tuesday', 'Together', 'Shape', 'Cinema', 'At', 'Pens', 'Eggs',
                'Muffins', 'Apples', 'Stickers', 'There', 'If', 'Every', 'All', 'My', 'Its', 'Mei', 'Jun', 'Max', 'Lucas', 'Leo', 'Count', 'Ten'}

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if '--write' in sys.argv:
        pre = run_checks(BANK, UNITS, content_js(), open(HTML, encoding='utf-8').read(), '')
        bad = [r_ for r_ in pre if not r_[1] and not r_[0].startswith(('content/', 'index.html', 'docs/'))]
        for r_ in bad: print('FAIL', r_[0], r_[2])
        if bad: sys.exit('not written: fix the problems first')
        text = content_js(); os.makedirs(os.path.dirname(CONTENT), exist_ok=True)
        open(CONTENT, 'w', encoding='utf-8', newline='\n').write(text)
        h_ = open(HTML, encoding='utf-8', newline='').read(); new, k_ = S2_RE.subn(lambda m_: m_.group(1) + version_of(text) + m_.group(3), h_, count=1)
        if k_ != 1: sys.exit('index.html has no s2 COURSES entry with a version')
        open(HTML, 'w', encoding='utf-8', newline='').write(new)
        old = open(DOC, encoding='utf-8').read() if os.path.exists(DOC) else '# Stage 2 questions — review list\n\n'
        open(DOC, 'w', encoding='utf-8', newline='\n').write(old.split(MARKER, 1)[0] + review_part())
        print(f'wrote content/s2.js ({len(BANK)} questions, version {version_of(text)}), the s2 version in index.html and {os.path.relpath(DOC, ROOT)}')
        sys.exit(0)
    src_html = sys.argv[1] if len(sys.argv) > 1 else HTML
    MARK_HTML[0] = src_html
    html_text = open(src_html, encoding='utf-8').read()
    if not re.search(r"\{id:'s2',", html_text):  # --live tests main before Phase 3a-1
        print('PASS this index.html has no s2 course yet (main before Phase 3a-1): nothing to check'); print('RESULT 1/1'); sys.exit(0)
    content_text = open(CONTENT, encoding='utf-8').read() if os.path.exists(CONTENT) else ''
    doc_text = open(DOC, encoding='utf-8').read() if os.path.exists(DOC) else ''
    results = run_checks(BANK, UNITS, content_text, html_text, doc_text)
    for name, okv, detail in results: print(('PASS ' if okv else 'FAIL ') + name + ('' if okv or not detail else f'  ({detail})'))
    import copy
    def faulty(mut):
        B = copy.deepcopy(BANK); U = copy.deepcopy(UNITS)
        for u in U: u['questionPool'] = [e for e in B if e['unit'] == u['id']]
        ct = mut(B, U)
        return {r_[0]: r_[1] for r_ in run_checks(B, U, ct if ct is not None else content_text, html_text, doc_text)}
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
    def unit1_changed(B, U): e = next(z for z in B if z['unit'] == 2 and z['kind'] == 'mc'); e['h_full'] = e['h_full'].replace('So the answer', 'So, the answer')
    def drawn_answer(B, U): e = next(z for z in B if z['fig'] and z['fig']['t'] == 'numberline' and z['fig'].get('ask') and z['unit'] > 8); e['fig'] = dict(e['fig'], every=1); e['fig'].pop('ask')   # every tick numbered, no '?': the answer is printed
    names = [r_[0] for r_ in results]
    pick = lambda pre_: next(n_ for n_ in names if n_.startswith(pre_))
    FAULTS = [('a wrong answer', wrong_answer, pick('sympy:')), ('a missing hint', missing_hint, pick('every question has a hint')),
              ('a wrong level count', level_count, pick('counts:')), ('a wrong multiple-choice key', wrong_key, pick('multiple choice:')),
              ('a stale version', stale_version, pick('index.html: the s2 version')), ('two equal options', equal_options, pick('multiple choice:')),
              ('every key moved to A', key_spread, pick('key spread')), ('a 4-digit number without its thin space', ungrouped, pick('numbers:')),
              ('a changed hint in unit 2', unit1_changed, pick('units 1–8 unchanged')), ('the answer printed on a number line', drawn_answer, pick('figures: existing types'))]
    fres = []
    for name, mut, expect in FAULTS:
        got = faulty(mut); stem = expect.split(' (')[0]
        okv = [v_ for k_, v_ in got.items() if k_.split(' (')[0] == stem] == [False]
        fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught ("{expect[:70]}" fails)')
    passed = sum(1 for r_ in results if r_[1]) + sum(fres); total = len(results) + len(fres)
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
