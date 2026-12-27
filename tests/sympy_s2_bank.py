"""Stage 2 (Years 3-4) course bank: the only source of the s2 content (docs/courses-design.md section 3).

Phase 3a-1: units 1-8 (Number and algebra: place value, additive and multiplicative relations). Phase 3a-2: units 9-16
(fractions, then Measurement and space: length, grid maps, angles, shapes, moving shapes, area). Phase 3a-3: units 17-23
(objects and nets, capacity and volume, mass, time, then Statistics and probability: data, graphs, tables, chance) and
7 figure swaps in units 11 and 14 (a question with replaces= takes the place of the retired one above it). All 23 units
are in UNITS_SPEC so their numbers never change. No change moves an earlier unit's key: place_keys places units 1-8,
then 9-16 with the retired questions in their old places, then the rest; a check compares units 1-16 question by
question with origin/main's content/s2.js and allows only the listed replacements.

Each unit has 8 L1 (school level), 8 L2 (two steps) and 6 L3 (OC level) questions, and 3 to 5 Summary cards. Every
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
choice key, a stale version, two equal options, a bad key spread, an ungrouped 5-digit number, a changed unit 2 hint,
the answer drawn in a figure, a changed unit 14 question not listed, a replacement without replaces, every unit 17-23 key E.
"""
import hashlib, json, math, os, re, subprocess, sys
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
              'Use the same-size whole', 'Visualise', 'Count systematically',
              # Phase 3a-3: the map's unit strategies of units 19, 21, 22 and 23 (unit 20's "Work forward step by step" is
              # "Work step by step", added in 3a-1 for a forward two-step question)
              'Balance reasoning', 'Read the scale', 'Find the missing value', 'Use the fraction']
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
BUILT = list(range(1, 24))   # the units with content: 1-8 (Phase 3a-1), 9-16 (Phase 3a-2) and 17-23 (Phase 3a-3)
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
ORDER = []     # every question written, in order, including the retired ones a Phase 3a-3 question replaces (for place_keys)
RETIRED = []   # Phase 3a-3: the unit 11 and 14 questions replaced by figure questions (kept here so units 9-16 keep their keys)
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

def Q(s, q, val, kind='num', h='', strat=None, fig=None, accept=None, wrong=None, noun=None, unit=None, mcm=False, also=None, only=False, words=False,
      replaces=None, retired=False):
    """A typed question. kind: num (a whole number or a decimal) | money | word (val is the answer word; accept: the
    other correct forms; wrong: typical wrong forms). noun: (singular, plural) of the thing the answer counts, named in
    the question: "<answer> <noun>" is an alt in both forms ("1 marble", "1 marbles"); more pairs may follow.
    Phase 3a-2 kinds: frac (a fraction, 3/4; accept: word forms where the question allows them) | mixed (a mixed number,
    1 3/4, only when the question asks for one: 7/4 then gets the reply "Give it as a mixed number") | len (a length; unit
    cm, m or mm; mcm: "2 m 45 cm" is an alt too) | area (unit cm², m² or squares) | cell (a grid map cell, C4).
    Phase 3a-3 kinds: cap (capacity; unit mL or L) | mass (unit g or kg) | vol (cm³) | dur (a duration; unit s, min or h; in
    minutes of an hour or more: "1 h 40 min" and "100 minutes") | time (a clock time, val (hour, minute, 'am'/'pm'/None);
    words: "3 o'clock", "half past 7", "a quarter past 10", "a quarter to 9" are alts too). only: the question names the unit
    to answer in ("in grams"), so only that unit's forms are alts; without it the same amount in the other unit is an alt
    too (1.5 kg: 1 1/2 kg, 1500 g, 1 kg 500 g). replaces: the text of the question this one replaces (Phase 3a-3: a new
    ID, listed in the review list); retired: an old question kept only for its place in place_keys, not in the bank."""
    e = dict(unit=CUR['id'], s=s, q=q, val=val, kind=kind, h=h, strategy=strat, fig=fig, accept=accept or [], wrong=wrong or [], mc=None, noun=noun,
             u=unit, mcm=mcm, only=only, words=words, replaces=replaces)
    if kind == 'mixed': e['mixed'] = True; e['form'] = 'mixed'
    e['a'], e['alts'] = answer_forms(e); e['w'] = wrong_forms(e)
    if also: e['also'] = list(also); e['alts'] += [z for z in also if z not in e['alts']]   # extra alts with a unit (PR #32 review)
    add_q(e, retired)

def add_q(e, retired):
    ORDER.append(e)
    if retired: e['retired'] = True; RETIRED.append(e); return
    BANK.append(e); CUR['questionPool'].append(e)

def opt_text(v, fmt):
    if isinstance(v, str): return v
    if fmt == 'money': return M(v)
    if fmt == 'frac': return F(v)
    if fmt == 'mixed': return MX(v)
    if fmt in ('cm', 'm', 'mm', 'cm²', 'm²', 'mL', 'L', 'g', 'kg', 'cm³'): return f'{G(v)} {fmt}'
    return G(v)

def MC(q, val, options, h, strat, fmt='num', fig=None, replaces=None, retired=False):
    """A multiple-choice question (every L3): options = [(value, reason)], the right one with reason None; values are
    computed numbers (or text, or a truth value with the text given as (text, value, reason)). Numeric options are
    listed in order, smallest first or largest first (whichever spreads the keys: see place_keys); text options in the
    order written here, with the right one moved to the letter place_keys gives it."""
    opts = []
    for o in options:
        if len(o) == 3: opts.append(dict(text=o[0], v=o[1], why=o[2]))
        else: opts.append(dict(text=opt_text(o[0], fmt), v=o[0], why=o[1]))
    e = dict(unit=CUR['id'], s='L3', q=q, val=val, kind='mc', h=h, strategy=strat, fig=fig, accept=[], wrong=[], opts=opts, fmt=fmt,
             numeric=all(len(o) == 2 and not isinstance(o[0], (str, bool, tuple)) for o in options), replaces=replaces)
    add_q(e, retired)

# Phase 3a-3 measures: capacity, mass, volume, durations and clock times (docs/marking-3a3.md)
MEAS_WORD = {'mL': ('millilitre', 'millilitres'), 'L': ('litre', 'litres'), 'g': ('gram', 'grams'), 'kg': ('kilogram', 'kilograms')}
US_MEAS = {'millilitre': 'milliliter', 'millilitres': 'milliliters', 'litre': 'liter', 'litres': 'liters'}
OTHER_UNIT = {'mL': ('L', R(1, 1000)), 'L': ('mL', R(1000)), 'g': ('kg', R(1, 1000)), 'kg': ('g', R(1000))}
TO_SMALL = {'mL': ('mL', R(1)), 'L': ('mL', R(1000)), 'g': ('g', R(1)), 'kg': ('g', R(1000))}
BIG_OF = {'mL': 'L', 'g': 'kg'}
def exact_dec(v):
    """v has an exact decimal of at most 3 places (so G can write it)."""
    v = R(v); q_ = v.q
    for f_ in (2, 5):
        while q_ % f_ == 0: q_ //= f_
    return q_ == 1 and (v * 1000).q == 1
def meas_forms(v, u):
    """v in the one unit u: 250 mL, 250mL, 250, 250 millilitres (and the US spelling); .5 L; 1 1/2 kg for a half or a quarter."""
    v = R(v); g_ = G(v); w_ = MEAS_WORD[u][0 if v == 1 else 1]
    out = [f'{g_} {u}', f'{g_}{u}', g_, f'{g_} {w_}'] + ([f'{g_} {US_MEAS[w_]}'] if w_ in US_MEAS else [])
    if TS in g_: out += [f'{plain(v)} {u}', plain(v)]
    if 0 < v < 1: out += [f'{g_[1:]} {u}', g_[1:]]
    if v.q in (2, 4): out += [f'{MX(v)} {u}']
    return out
def meas_compound(v, u):
    """1 kg 500 g, 1kg 500g, 1 kilogram 500 grams, for an amount over 1 000 of the small unit that is not a whole big unit."""
    su, k_ = TO_SMALL[u]; sv = R(v) * k_
    if sv <= 1000 or sv.q != 1 or sv % 1000 == 0: return []
    b_, r_ = divmod(int(sv), 1000); bu = BIG_OF[su]; bw = MEAS_WORD[bu][0 if b_ == 1 else 1]; sw = MEAS_WORD[su][0 if r_ == 1 else 1]
    out = [f'{b_} {bu} {r_} {su}', f'{b_}{bu} {r_}{su}', f'{b_} {bw} {r_} {sw}']
    if bw in US_MEAS: out.append(f'{b_} {US_MEAS[bw]} {r_} {US_MEAS[sw]}')
    return out
DUR_WORD = {'s': ('second', 'seconds'), 'min': ('minute', 'minutes'), 'h': ('hour', 'hours')}
DUR_AB = {'s': ['s', 'sec', 'secs'], 'min': ['min', 'mins'], 'h': ['h', 'hr', 'hrs']}
def dur_forms(v, u):
    return [f'{v} {DUR_WORD[u][0 if v == 1 else 1]}'] + [f'{v} {ab}' for ab in DUR_AB[u]] + [str(v)]
def dur_hm(v):
    """A duration of an hour or more in minutes as hours and minutes: every way of writing "1 h 40 min"."""
    h_, m_ = divmod(int(v), 60); hw = 'hour' if h_ == 1 else 'hours'; mw = 'minute' if m_ == 1 else 'minutes'
    out = []
    for H in ['h', 'hr', 'hrs', hw]:
        for M in ['min', 'mins', mw]: out.append(f'{h_} {H} {m_} {M}')
    out += [f'{h_} {hw} and {m_} {mw}', f'{h_}h {m_}min', f'{h_}h{m_}min']
    # owner's last alts: the minutes without a unit or with "m", and "and" with "min"
    out += [f'{h_} {hw} {m_}', f'{h_} hr {m_}', f'{h_} h {m_}', f'{h_}h{m_}m', f'{h_}h {m_}m', f'{h_} h {m_} m', f'{h_} {hw} and {m_} min']
    return list(dict.fromkeys(out))
def time_text(h_, m_, ap=None): return f'{h_}:{m_:02d}' + (f' {ap}' if ap else '')
def time_words(h_, m_):
    """o'clock, half past, a quarter past and a quarter to, in figures and in words."""
    nx = h_ % 12 + 1
    if m_ == 0: return [f"{h_} o'clock", f"{ONES[h_]} o'clock", f'{h_} oclock', str(h_)]   # owner's last alts: the bare hour, no apostrophe
    if m_ == 30: return [f'half past {h_}', f'half past {ONES[h_]}']
    if m_ == 15: return [f'quarter past {h_}', f'a quarter past {h_}', f'quarter past {ONES[h_]}', f'a quarter past {ONES[h_]}']
    if m_ == 45: return [f'quarter to {nx}', f'a quarter to {nx}', f'quarter to {ONES[nx]}', f'a quarter to {ONES[nx]}']
    return []
def clock_add(t, mins):
    """A clock time (hour 1-12, minute, 'am'/'pm'/None) plus a number of minutes (negative: minus). Without am/pm it wraps at 12."""
    h_, m_, ap = t
    t_ = (h_ % 12) * 60 + m_ + (720 if ap == 'pm' else 0) + mins
    t_ %= 720 if ap is None else 1440
    hh, mm = divmod(t_, 60)
    return (hh % 12 or 12, mm, None if ap is None else ('pm' if hh >= 12 else 'am'))
def clock_diff(t1, t2):
    """Minutes from clock time t1 to the later time t2 (both with am/pm, the same day)."""
    m_ = lambda t: (t[0] % 12) * 60 + t[1] + (720 if t[2] == 'pm' else 0)
    return m_(t2) - m_(t1)
def hm_text(v):
    """A duration in minutes as the options write it: 6 h 20 min, 12 h, 45 min."""
    h_, m_ = divmod(int(v), 60)
    return (f'{h_} h' if h_ else '') + (' ' if h_ and m_ else '') + (f'{m_} min' if m_ or not h_ else '')
re_unit = lambda z: bool(re.search(r'[a-zA-Z]', z))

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
    if kd in ('cap', 'mass'):                       # 250 mL: 250mL, 250, 250 millilitres; and 0.25 L unless the question names the unit
        v = R(v); u = e['u']; f_ = meas_forms(v, u); alts = f_[1:]
        if not e['only']:
            ou, k_ = OTHER_UNIT[u]
            if exact_dec(v * k_): alts += [z for z in meas_forms(v * k_, ou) if re_unit(z) and z not in alts]
            alts += [z for z in meas_compound(v, u) if z not in alts]
        return f_[0], alts
    if kd == 'vol':                                 # 12 cm³: 12 cm3, 12, 12 cubic cm, 12 cubic centimetres, 12 cubes
        v = R(v); g_ = G(v)
        alts = [f'{g_} cm3', g_, f'{g_} cubic cm', f'{g_} cubic centimetres', f'{g_} cubic centimeters', f'{g_} cubes']
        if TS in g_: alts += [f'{plain(v)} cm³', plain(v)]
        return f'{g_} cm³', alts
    if kd == 'dur':                                 # 45 minutes: 45 min, 45 mins, 45; 1 h 40 min: 1 hour 40 minutes, 100 minutes
        v = int(v); u = e['u']
        if u != 'min' or e['only'] or v < 60: f_ = dur_forms(v, u); return f_[0], f_[1:]
        h_, m_ = divmod(v, 60)
        if m_ == 0: f_ = dur_forms(h_, 'h'); return f_[0], f_[1:] + dur_forms(v, 'min')
        f_ = dur_hm(v); return f_[0], f_[1:] + dur_forms(v, 'min')
    if kd == 'time':                                # 8:35 pm (the marking reads 8.35 pm, 20:35); 3:00 also "3 o'clock" where words are allowed
        h_, m_, ap = v
        return time_text(h_, m_, ap), (time_words(h_, m_) if e['words'] and not ap else [])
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
    if kd in ('cap', 'mass'): v = R(v); return [f'{G(v * 10)} {e["u"]}', f'{G(v)} {OTHER_UNIT[e["u"]][0]}']
    if kd == 'vol': v = R(v); return [G(v + 1), f'{G(v)} cm²']
    if kd == 'dur':
        v = int(v); u = e['u']; ou = {'s': 'min', 'min': 'h', 'h': 'min'}[u]
        return [f'{v + 1} {DUR_WORD[u][1]}', f'{v} {DUR_WORD[ou][1]}']
    if kd == 'time':
        h_, m_, ap = v; return [time_text(h_ % 12 + 1, m_, ap), time_text(h_, (m_ + 5) % 60, ap)]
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

# ============================================================================ Phase 3a-3 figure helpers (units 11, 14, 17-23)
def jn(v):
    """A number for a figure's data (JSON): a whole number stays whole, a decimal is a float."""
    v = R(v); return int(v) if v.q == 1 else float(v)
def RU(cm, objs, mm=False, need='R'):
    """A ruler (docs/figures-2b4.md 2a): objs = (from, to, label) in cm."""
    f = {'t': 'ruler', 'need': need, 'cm': cm}
    if mm: f['mm'] = True
    f['objs'] = [{'from': jn(a_), 'to': jn(b_), 'l': l_} for a_, b_, l_ in objs]; return f
def JUG(mx, major, minor, level, unit=None, need='R'):
    """A measuring jug (docs/figures-2b4.md 2b), every amount in mL; unit 'L' numbers the scale in litres."""
    f = {'t': 'jug', 'need': need, 'max': jn(mx), 'major': jn(major), 'minor': jn(minor)}
    if unit: f['unit'] = unit
    f['level'] = jn(level); return f
def DIAL(mx, major, minor, val, unit, need='R'):
    """A kitchen scale dial (docs/figures-2b4.md 2c), in g or kg."""
    return {'t': 'dial', 'need': need, 'max': jn(mx), 'major': jn(major), 'minor': jn(minor), 'val': jn(val), 'unit': unit}
def CLK(h, m, need='R'): return {'t': 'clock', 'need': need, 'h': h, 'm': m}
def CUBES(h, need='R'): return {'t': 'cubes', 'need': need, 'h': h}
def cube_count(h): return sum(sum(r_) for r_ in h)
def NETCUBE(cells, need='R'):
    """A cube net on a 4 × 3 grid of unit squares; cells: (row, col, label)."""
    return {'t': 'net', 'need': need, 'solid': 'cube', 'cols': [1, 1, 1, 1], 'rows': [1, 1, 1], 'cells': [[r_, c_, l_] for r_, c_, l_ in cells]}
def cube_opposite(cells, at):
    """The face opposite `at` when a cross-shaped cube net (a row of 4, one square above and one below) is folded: in the
    row, faces two apart are opposite; the square above is opposite the square below."""
    row = sorted(c_ for r_, c_, _ in cells if r_ == 1); top = [c_ for r_, c_, _ in cells if r_ == 0]; bot = [c_ for r_, c_, _ in cells if r_ == 2]
    assert row == [0, 1, 2, 3] and len(top) == 1 and len(bot) == 1, cells
    r_, c_ = at
    if r_ == 0: return (2, bot[0])
    if r_ == 2: return (0, top[0])
    return (1, (c_ + 2) % 4)
def COL(cats, vals, step, x, y, need='R'): return {'t': 'column', 'need': need, 'cats': cats, 'vals': vals, 'step': step, 'x': x, 'y': y}
def PIC(cats, vals, per, unit, need='R'): return {'t': 'picture', 'need': need, 'cats': cats, 'vals': vals, 'per': per, 'unit': unit}
def DOT(lo, hi, counts, title, need='R'): return {'t': 'dotplot', 'need': need, 'from': lo, 'to': hi, 'step': 1, 'counts': {str(k_): v_ for k_, v_ in counts.items()}, 'title': title}
def TAB(head, rows, need='R'): return {'t': 'freqtable', 'need': need, 'head': head, 'rows': [[str(r_[0])] + list(r_[1:]) for r_ in rows]}
def TW(rows, cols, cells, need='R'): return {'t': 'twoway', 'need': need, 'corner': '', 'rows': rows, 'cols': cols, 'cells': cells}
def POLY(need='R', regular=None, pts=None, names=None, sym=None):
    f = {'t': 'polygon', 'need': need}
    if regular: f['regular'] = regular
    if pts: f['pts'] = pts
    if names: f['names'] = names
    if sym: f['sym'] = sym
    return f
def poly_pts(f):
    """The polygon's vertices as the engine places them (f2polyPts)."""
    if f.get('regular'):
        n_ = f['regular']; return [(math.cos(math.radians(-90 - 180 / n_ + 360 * k_ / n_)), math.sin(math.radians(-90 - 180 / n_ + 360 * k_ / n_))) for k_ in range(n_)]
    return [tuple(map(float, q_)) for q_ in f['pts']]
def sym_end(P, t):
    """A dashed line's end: v<k> is vertex k, m<k> the midpoint of side k (from vertex k to vertex k + 1)."""
    k_ = int(t[1:])
    if t[0] == 'v': return P[k_]
    a_, b_ = P[k_], P[(k_ + 1) % len(P)]; return ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
def is_sym(f, line):
    """True when the line through the two ends is a line of symmetry: reflecting every vertex in it gives the same vertices."""
    P = poly_pts(f); A, B = sym_end(P, line[0]), sym_end(P, line[1])
    dx, dy = B[0] - A[0], B[1] - A[1]; L2 = dx * dx + dy * dy
    def refl(q_):
        t_ = ((q_[0] - A[0]) * dx + (q_[1] - A[1]) * dy) / L2; fx, fy = A[0] + t_ * dx, A[1] + t_ * dy
        return (2 * fx - q_[0], 2 * fy - q_[1])
    return all(any(abs(r_[0] - q_[0]) < 1e-9 and abs(r_[1] - q_[1]) < 1e-9 for q_ in P) for r_ in map(refl, P))
def all_sym(f):
    """Every line of symmetry of the polygon (as v/m ends), each line once."""
    n_ = len(poly_pts(f)); ends = [f'v{k_}' for k_ in range(n_)] + [f'm{k_}' for k_ in range(n_)]; out = []; seen = []
    P = poly_pts(f)
    for i_, a_ in enumerate(ends):
        for b_ in ends[i_ + 1:]:
            if not is_sym(f, [a_, b_]): continue
            A, B = sym_end(P, a_), sym_end(P, b_)
            if any(abs((B[0] - A[0]) * (q_[1] - A[1]) - (B[1] - A[1]) * (q_[0] - A[0])) < 1e-9 and abs((B[0] - A[0]) * (r_[1] - A[1]) - (B[1] - A[1]) * (r_[0] - A[0])) < 1e-9 for q_, r_ in seen): continue
            seen.append((A, B)); out.append([a_, b_])
    return out
def chance(w):
    """A chance word: with and without "it is" (it's, its); "even chance" and "equally likely" mean the same."""
    ws = [w] + {'even chance': ['equally likely', 'an even chance'], 'equally likely': ['even chance', 'an even chance'], 'unlikely': ['not likely']}.get(w, [])
    out = []
    for z in ws: out += [z, f'it is {z}', f"it's {z}", f'its {z}']
    if w in ('even chance', 'equally likely'):   # owner's last alts
        out += ['50/50', '50-50', '50 50', 'fifty-fifty', 'fifty fifty', 'a 50/50 chance']
    return list(dict.fromkeys(out))
CHANCE_WRONG = {'likely': ['unlikely', 'certain'], 'unlikely': ['likely', 'impossible'], 'impossible': ['unlikely', 'certain'], 'certain': ['likely', 'impossible'],
                'equally likely': ['likely', 'unlikely'], 'even chance': ['likely', 'unlikely']}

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
  h='Find the difference.\n15 − 9 = 6.\nThe pencil is 6 cm longer.', retired=True)
# Phase 3a-3: the figure swaps of units 11 and 14 (docs/s2-questions-review.md, "3a-3 changes"): each new question takes the place of the one above it
ru1 = RU(10, [(0, 8, 'Pencil'), (0, 5, 'Crayon')])
Q('L1', 'How much longer is the pencil than the crayon?', 8 - 5, 'len', unit='cm', strat='Read the scale', fig=ru1,
  replaces='A pencil is 15 cm long. A crayon is 9 cm long. How much longer is the pencil?',
  h='Both start at 0 on the ruler.\nThe pencil ends at 8 cm and the crayon ends at 5 cm.\n8 − 5 = 3 cm longer.')
Q('L1', 'Write 700 cm in metres.', R(700, 100), 'len', unit='m', strat='Convert units first', h='100 cm = 1 m.\n700 ÷ 100 = 7, so 700 cm = 7 m.', retired=True)
Q('L1', 'How long is the leaf, in centimetres?', 6, 'len', unit='cm', strat='Read the scale', fig=RU(10, [(0, 6, 'Leaf')]), replaces='Write 700 cm in metres.',
  h='The leaf starts at 0.\nIts other end is at 6 on the ruler.\nSo the leaf is 6 cm long.')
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
  strat='Convert units first', h='45 + 30 + 25 = 100 cm.\n100 cm = 1 m.', retired=True)
er0, er1 = R(2), R('6.5')
Q('L2', 'How long is the eraser, in millimetres?', (er1 - er0) * 10, 'len', unit='mm', strat='Read the scale', fig=RU(10, [(er0, er1, 'Eraser')], mm=True),
  replaces='Three pieces of wood are 45 cm, 30 cm and 25 cm long. They are put end to end. How long are they altogether, in metres?',
  h=f'The eraser does not start at 0: it starts at 2 cm.\nIt ends at 6.5 cm, and 6.5 − 2 = 4.5 cm.\n4.5 cm = 4.5 × 10 = {G((er1 - er0) * 10)} mm.')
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
  h='Fold it top to bottom: the halves match. Fold it left to right: they match.\nFolding along a diagonal does not match.\nSo it has 2 lines of symmetry.', retired=True)
rc = POLY(pts=[[0, 0], [7, 0], [7, 4], [0, 4]], names=['A', 'B', 'C', 'D'], sym=[['v1', 'v3']])
Q('L1', 'Is the dashed line a line of symmetry of rectangle ABCD?', 'yes' if is_sym(rc, rc['sym'][0]) else 'no', 'word', accept=['no'], wrong=['yes'],
  strat='Count in layers / Visualise', fig=rc, replaces='How many lines of symmetry does a rectangle that is not a square have?',
  h='Imagine folding the rectangle along the dashed line from B to D.\nCorner A does not land on corner C: the two halves do not match.\nSo no: this diagonal is not a line of symmetry.')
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
  h='Each line goes from a corner to the middle of the opposite side.\nThere are 5 corners, so there are 5 lines of symmetry.', retired=True)
pg5 = POLY(regular=5); pg5['sym'] = all_sym(pg5)[:2]; pg5n = len(all_sym(POLY(regular=5)))
Q('L2', 'Two lines of symmetry of this regular pentagon are drawn dashed. How many more lines of symmetry does it have?', pg5n - len(pg5['sym']),
  strat='Count in layers / Visualise', noun=('line', 'lines', 'more line', 'more lines', 'line of symmetry', 'lines of symmetry'), fig=pg5,
  replaces='How many lines of symmetry does a regular pentagon have?',
  h=f'A regular pentagon has a line of symmetry from each corner to the middle of the opposite side: {pg5n} lines.\n2 of them are drawn.\n{pg5n} − 2 = {pg5n - 2} more lines.')
Q('L2', 'How many of these capital letters have a line of symmetry: A, F, H, J?', 2, strat='Count systematically', noun=('letter', 'letters'),
  h='A folds down the middle. H folds down the middle and across.\nF and J do not fold onto themselves.\nSo 2 letters: A and H.')
Q('L2', 'A shape has 4 sides. Only 2 of its sides are parallel. Could it be a rectangle?', 'no', 'word', accept=['no'], wrong=['yes'], strat='Spot the structure',
  h='A rectangle has 2 pairs of parallel sides: all 4 sides are in a pair.\nThis shape has only 2 parallel sides, so it is not a rectangle.')
Q('L2', 'Which has more lines of symmetry: a square or a rectangle that is not a square?', 'square', 'word', accept=['square', 'a square', 'the square'],
  wrong=['rectangle', 'a rectangle'], strat='Count in layers / Visualise', h='A square has 4 lines of symmetry.\nA rectangle that is not a square has 2.\nSo the square has more.')
MC('I have 4 sides. I have exactly 2 lines of symmetry and no right angles. What am I?', True,
   [('a square', False, 'a square has 4 lines of symmetry and 4 right angles'), ('a rectangle', False, 'a rectangle has right angles'), ('a rhombus', True, None),
    ('a kite', False, 'a kite has only 1 line of symmetry'), ('a parallelogram', False, 'a parallelogram (not a rhombus or rectangle) has no line of symmetry')],
   'No right angles: not a square or a rectangle.\nA kite has 1 line of symmetry and a parallelogram has none.\nA rhombus folds along both diagonals: 2 lines.', 'Spot the structure', retired=True)
rh = POLY(pts=[[0, 0], [5, 0], [8, 4], [3, 4]], names=['A', 'B', 'C', 'D'], sym=[['v0', 'v2'], ['v1', 'v3'], ['m0', 'm2']])
rhn = sum(1 for l_ in rh['sym'] if is_sym(rh, l_))
MC('Rhombus ABCD has 3 dashed lines: AC, BD, and a line through the middles of sides AB and CD. How many of the dashed lines are lines of symmetry?', rhn,
   [(R(rhn), None), (R(3), 'thought the line through the middles of two sides folds a rhombus, as it does a rectangle'), (R(1), 'found only one of the diagonals'),
    (R(0), 'thought a shape needs right angles to have a line of symmetry'), (R(4), 'gave the lines of symmetry of a square')],
   'Fold along AC: B lands on D. Fold along BD: A lands on C. Both diagonals are lines of symmetry.\nFold along the line through the middles of AB and CD: the slanting sides do not match.\nSo 2 of the dashed lines are lines of symmetry.',
   'Spot the structure', fig=rh, replaces='I have 4 sides. I have exactly 2 lines of symmetry and no right angles. What am I?')
MC('How many lines of symmetry does a regular hexagon have?', 6,
   [(R(6), None), (R(3), 'counted only the lines through opposite corners'), (R(2), 'counted only the up-and-down and across lines'),
    (R(12), 'counted each line twice, once at each end'), (R(1), 'counted only the up-and-down line')],
   '3 lines go through opposite corners.\n3 lines go through the middles of opposite sides.\n3 + 3 = 6 lines of symmetry.', 'Count in layers / Visualise', retired=True)
hx6 = POLY(regular=6); hx6all = all_sym(hx6); hx6['sym'] = [l_ for l_ in hx6all if l_[0][0] == 'v' and l_[1][0] == 'v']; hxn = len(hx6all)
MC('The dashed lines are 3 of the lines of symmetry of this regular hexagon. How many lines of symmetry does it have altogether?', hxn,
   [(R(hxn), None), (R(len(hx6['sym'])), 'counted only the dashed lines'), (R(2 * hxn), 'counted each line twice, once at each end'),
    (R(len(hx6['sym']) + 6), 'added one line for each side to the 3 dashed lines'), (R(len(hx6['sym']) + 1), 'added only the line across the middle')],
   f'The 3 dashed lines go through opposite corners.\n3 more lines go through the middles of opposite sides.\n3 + 3 = {hxn} lines of symmetry.', 'Count in layers / Visualise', fig=hx6,
   replaces='How many lines of symmetry does a regular hexagon have?')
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

# ============================================================================ Unit 17 Objects, models and nets (Years 3-4)
unit(17)
card('🧊', 'Faces, edges and vertices', 'A face is flat, an edge is where two faces meet, a vertex is a corner.',
     'Count each kind carefully, including the ones at the back that you cannot see in a picture.',
     f'A rectangular prism (a box):\n{6} faces, {12} edges, {8} vertices',
     'counting only the edges you can see in a drawing.')
card('🔺', 'Prisms and pyramids', 'A prism has two matching ends; a pyramid has one base and a point on top.',
     'The ends of a prism are joined by rectangles. The faces of a pyramid that are not the base are triangles that meet at one point.',
     f'A triangular prism:\n2 triangle ends + 3 rectangles\n= {2 + 3} faces',
     'calling a pyramid a prism because both can have triangles.')
card('📦', 'Nets', 'A net is a flat shape that folds up into an object.',
     'A cube net is 6 squares joined edge to edge. Not every 6 squares will fold into a cube: check that no two faces would land on top of each other.',
     'A net of a square pyramid:\n1 square base + 4 triangles\nThe triangles fold up and meet at the top',
     'thinking any 6 squares joined together will fold into a cube.')
card('🎲', 'Opposite faces of a cube', 'In a row of 4 squares on a cube net, squares two apart are opposite.',
     'When the net folds, the square above the row and the square below it also end up opposite each other.',
     'A row of 4 squares: P, Q, R, S.\nP is opposite R\nQ is opposite S',
     'thinking two squares that touch on the net end up opposite.')
Q('L1', 'How many faces does a rectangular prism have?', 6, strat='Visualise', noun=('face', 'faces'),
  h='Top and bottom: 2 faces.\nFront and back: 2 faces.\nLeft and right: 2 faces.\n2 + 2 + 2 = 6 faces.')
Q('L1', 'How many vertices (corners) does a cube have?', 4 + 4, strat='Visualise', noun=('vertex', 'vertices', 'corner', 'corners'),
  h='4 corners on the top face and 4 on the bottom face.\n4 + 4 = 8 vertices.')
Q('L1', 'How many faces does a triangular prism have?', 2 + 3, strat='Visualise', noun=('face', 'faces'),
  h='2 triangle ends and 3 rectangles joining them.\n2 + 3 = 5 faces.')
Q('L1', 'A pyramid has a square base. What is it called?', 'square pyramid', 'word',
  accept=['square pyramid', 'a square pyramid', 'square-based pyramid', 'square based pyramid', 'a square-based pyramid', 'a square based pyramid'], wrong=['cube', 'triangular prism'],
  strat='Spot the structure', h='A pyramid is named after the shape of its base.\nThe base is a square, so it is a square pyramid.')
c1 = [[2, 1, 1]]
Q('L1', 'Every cube in this model rests on the table or on another cube. How many cubes are there?', cube_count(c1), strat='Count in layers / Visualise', noun=('cube', 'cubes'),
  fig=CUBES(c1), h='Count each stack: 2, 1 and 1.\n2 + 1 + 1 = 4 cubes.')
Q('L1', 'Which object does this net fold into: a cube or a square pyramid?', 'square pyramid', 'word', accept=['square pyramid', 'a square pyramid', 'pyramid', 'a pyramid'],
  wrong=['cube', 'a cube'], strat='Visualise', fig={'t': 'net', 'need': 'R', 'solid': 'pyramid', 'a': 6, 's': 5},
  h='The net has 1 square and 4 triangles.\nThe triangles fold up to meet at a point.\nIt is a square pyramid.')
Q('L1', 'How many faces of a square pyramid are triangles?', 4, strat='Visualise', noun=('face', 'faces', 'triangle', 'triangles'),
  h='The base is a square.\nOne triangle stands on each of its 4 sides.\nSo 4 faces are triangles.')
Q('L1', 'An object has 2 flat circle faces and one curved surface. Is it a cone, a cylinder or a sphere?', 'cylinder', 'word', accept=['cylinder', 'a cylinder'],
  wrong=['cone', 'sphere'], strat='Spot the structure', h='A cone has only 1 circle face and a sphere has none.\n2 circle faces and a curved surface: a cylinder.')
Q('L2', 'Max makes a cube from straws. Each edge is one straw. How many straws does he use?', 4 + 4 + 4, strat='Visualise', noun=('straw', 'straws'),
  h='A cube has 4 edges on the top, 4 on the bottom and 4 going up the sides.\n4 + 4 + 4 = 12 straws.')
Q('L2', 'Lena makes a square pyramid from straws and balls of clay. A ball of clay goes at each corner. How many balls of clay does she need?', 4 + 1, strat='Visualise',
  noun=('ball', 'balls', 'ball of clay', 'balls of clay'), h='The square base has 4 corners.\nThe point at the top is 1 more corner.\n4 + 1 = 5 balls of clay.')
c2 = [[2, 1], [1, 0]]
Q('L2', 'Every cube in this model rests on the table or on another cube, and some may be hidden. How many cubes are there?', cube_count(c2), strat='Count in layers / Visualise',
  noun=('cube', 'cubes'), fig=CUBES(c2), h=f'Count the stacks from the back: 2 and 1, then 1 at the front.\n2 + 1 + 1 = {cube_count(c2)} cubes.\nThe cube under the top one is hidden.')
c3 = [[2, 1], [1, 1]]
Q('L2', 'How many more cubes would make this model into a large cube 2 cubes long, 2 wide and 2 high?', 2 * 2 * 2 - cube_count(c3), strat='Count in layers / Visualise',
  noun=('cube', 'cubes'), fig=CUBES(c3),
  h=f'A 2 by 2 by 2 cube has 2 × 2 × 2 = 8 cubes.\nThe model has 2 + 1 + 1 + 1 = {cube_count(c3)} cubes.\n8 − {cube_count(c3)} = {8 - cube_count(c3)} more cubes.')
n1 = [(0, 1, 'E'), (1, 0, 'A'), (1, 1, 'B'), (1, 2, 'C'), (1, 3, 'D'), (2, 1, 'F')]
opp_l = next(l_ for r_, c_, l_ in n1 if (r_, c_) == cube_opposite(n1, (1, 0)))
Q('L2', 'This net folds into a cube. Which face ends up opposite face A: B, C or E?', opp_l, 'word', accept=[opp_l, f'face {opp_l}'], wrong=['B', 'E'], strat='Visualise',
  fig=NETCUBE(n1), h=f'A, B, C and D are in a row of 4.\nFaces two apart in the row end up opposite.\nA is opposite {opp_l}.')
Q('L2', 'A triangular prism and a square pyramid are side by side. How many faces do they have altogether?', (2 + 3) + (1 + 4), strat='Work step by step', noun=('face', 'faces'),
  h='Triangular prism: 2 triangles + 3 rectangles = 5 faces.\nSquare pyramid: 1 square + 4 triangles = 5 faces.\n5 + 5 = 10 faces.')
Q('L2', 'How many vertices do 2 triangular prisms have altogether?', 2 * (3 + 3), strat='Work step by step', noun=('vertex', 'vertices', 'corner', 'corners'),
  h='Each triangle end has 3 corners, so one prism has 3 + 3 = 6 vertices.\n2 × 6 = 12 vertices.')
Q('L2', 'How many more edges than faces does a triangular prism have?', (3 + 3 + 3) - (2 + 3), strat='Visualise', noun=('edge', 'edges', 'more edge', 'more edges'),
  h='Edges: 3 on each triangle end and 3 joining them: 3 + 3 + 3 = 9.\nFaces: 2 + 3 = 5.\n9 − 5 = 4 more edges.')
d1 = [(0, 1, '1'), (1, 0, '2'), (1, 1, '3'), (1, 2, '?'), (1, 3, '4'), (2, 1, '6')]
d_opp = int(next(l_ for r_, c_, l_ in d1 if (r_, c_) == cube_opposite(d1, (1, 2)))); dq = 7 - d_opp
MC('This net folds into a dice. The numbers on opposite faces add up to 7. Which number goes on the face marked ?', dq,
   [(R(dq), None), (R(3), 'chose the face next to it on the left'), (R(4), 'chose the face next to it on the right'),
    (R(d_opp), 'gave the number on the opposite face, not the one that makes 7 with it'), (R(7 - 1), 'used the face at the top')],
   f'Faces two apart in the row of 4 end up opposite.\nThe ? face is opposite {d_opp}.\n7 − {d_opp} = {dq}.', 'Visualise', fig=NETCUBE(d1))
c4 = [[3, 2, 1], [2, 1, 0], [1, 0, 0]]
lay = [sum(1 for r_ in c4 for v_ in r_ if v_ >= k_) for k_ in (1, 2, 3)]
MC('Every cube in this model rests on the table or on another cube. How many cubes are there, counting the hidden ones?', cube_count(c4),
   [(R(cube_count(c4)), None), (R(lay[0]), 'counted only the bottom layer'), (R(lay[0] + lay[1]), 'left out the top layer'),
    (R(lay[0] + lay[2]), 'left out the middle layer'), (R(lay[1] + lay[2]), 'left out the bottom layer')],
   f'Count in layers.\nBottom layer: {lay[0]} cubes. Middle layer: {lay[1]} cubes. Top layer: {lay[2]} cube.\n{lay[0]} + {lay[1]} + {lay[2]} = {cube_count(c4)} cubes.',
   'Count in layers / Visualise', fig=CUBES(c4))
nr = 4; seen = nr * 3 + 2
MC('4 cubes are joined in a row and put on a table. How many faces of the cubes can you see if you walk all the way round?', seen,
   [(R(seen), None), (R(nr * 6), 'counted every face of every cube'), (R(nr * 5), 'took away only the faces on the table'),
    (R(nr * 4 + 2), 'counted the faces on the table too'), (R(nr * 3), 'forgot the two end faces')],
   f'Top: {nr} faces. Front: {nr} faces. Back: {nr} faces.\nThe two ends: 2 faces. The faces that touch, and the bottoms, are hidden.\n{nr} + {nr} + {nr} + 2 = {seen} faces.',
   'Visualise', fig=CUBES([[1, 1, 1, 1]], need='H'))
hx = 6 + 1
MC('A pyramid has a base with 6 sides (a hexagon). How many faces does it have?', hx,
   [(R(hx), None), (R(6), 'forgot the base'), (R(6 + 2), 'gave the faces of a hexagonal prism (2 bases)'), (R(6 * 2), 'gave the number of edges'),
    (R(8 + 1), 'mixed up a hexagon (6 sides) and an octagon (8 sides)')],
   'One triangle stands on each of the 6 sides of the base.\nThe base is 1 more face.\n6 + 1 = 7 faces.', 'Spot the structure')
st_ = (3 + 3 + 3) + (3 + 3)
MC('Omar makes a triangular prism from straws and balls of clay: a straw for each edge and a ball for each corner. How many straws and balls does he use altogether?', st_,
   [(R(st_), None), (R(9), 'counted only the straws'), (R(6), 'counted only the balls of clay'), (R(5 + 6), 'counted faces instead of edges'),
    (R(12 + 8), 'used the edges and corners of a cube')],
   f'Edges: 3 + 3 + 3 = 9 straws.\nCorners: 3 + 3 = 6 balls.\n9 + 6 = {st_}.', 'Work step by step')
hid = (7 - 1) + (7 - 2) + (7 - 3)
MC('On a dice, opposite faces add up to 7. You can see the faces 1, 2 and 3. What is the total of the three faces you cannot see?', hid,
   [(R(hid), None), (R(1 + 2 + 3), 'added the faces you can see'), (R(21), 'added all six faces'), (R((7 - 1) + (7 - 2)), 'found only two of the hidden faces'),
    (R(21 - 3), 'took away only the 3')],
   f'The hidden faces are opposite 1, 2 and 3.\n7 − 1 = 6, 7 − 2 = 5 and 7 − 3 = 4.\n6 + 5 + 4 = {hid}.', 'Spot the structure')

# ============================================================================ Unit 18 Capacity and volume (Years 3-4)
unit(18)
card('🥛', 'Litres and millilitres', f'1 L = {G(1000)} mL.',
     'Capacity is how much a container holds. Use litres (L) for big containers like a bucket and millilitres (mL) for small ones like a spoon.',
     f'Write 3 L in millilitres.\n3 × {G(1000)} = {G(3 * 1000)}\nSo 3 L = {G(3 * 1000)} mL',
     f'thinking 1 L is 100 mL instead of {G(1000)} mL.')
card('🫗', 'Reading a measuring jug', 'Work out what each small mark is worth first.',
     'Find two numbered marks next to each other. Count the gaps between them and share the difference equally.',
     f'The numbers go up in 200 mL and there are 4 gaps between them.\n200 ÷ 4 = {200 // 4}\nEach small mark is {200 // 4} mL',
     'counting each small mark as 1 mL or 10 mL without checking.')
card('🧊', 'Volume in cubic centimetres', 'Volume is how many 1 cm cubes fill a shape: cm³.',
     'A cube with edges 1 cm long has a volume of 1 cubic centimetre (1 cm³). Count the cubes layer by layer.',
     f'2 layers, each 3 rows of 4 cubes.\nOne layer: 3 × 4 = {3 * 4} cubes\n2 layers: 2 × {3 * 4} = {2 * 3 * 4} cm³',
     'counting only the cubes you can see on the outside.')
card('⚖️', 'Comparing capacities', 'Change both amounts to millilitres first.',
     f'To compare 1.5 L and {G(1200)} mL, write 1.5 L as {G(1500)} mL. Then compare the numbers.',
     f'Which is more: 1.5 L or {G(1200)} mL?\n1.5 L = {G(1500)} mL\n{G(1500)} mL is more than {G(1200)} mL, so 1.5 L is more',
     f'thinking {G(1200)} mL is more because {G(1200)} is bigger than 1.5.')
Q('L1', 'Write 4 L in millilitres.', 4 * 1000, 'cap', unit='mL', only=True, strat='Convert units first', h=f'1 L = {G(1000)} mL.\n4 × {G(1000)} = {G(4000)}, so 4 L = {G(4000)} mL.')
Q('L1', 'How much water is in the jug, in millilitres?', 700, 'cap', unit='mL', only=True, strat='Read the scale', fig=JUG(1000, 200, 100, 700),
  h='The numbers go up in 200 mL. There are 2 gaps between them, so each small mark is 100 mL.\nThe water is one mark above 600.\n600 + 100 = 700 mL.')
Q('L1', 'How much water is in this jug?', 350, 'cap', unit='mL', strat='Read the scale', fig=JUG(500, 100, 50, 350),
  h='The numbers go up in 100 mL. Each small mark is half of that: 50 mL.\nThe water is halfway between 300 and 400.\nSo there are 350 mL.')
Q('L1', 'Which unit would you use for the water in a bath: mL or L?', 'L', 'word', accept=['L', 'litres', 'litre', 'liters', 'liter'], wrong=['mL', 'millilitres'],
  strat='Convert units first', h='A bath holds a lot of water.\nMillilitres are for small amounts, like a spoonful.\nUse litres (L).')
v1 = [[1, 1, 1], [1, 1, 1]]
Q('L1', 'Each cube is 1 cm³. What is the volume of this shape?', cube_count(v1), 'vol', strat='Count in layers / Visualise', fig=CUBES(v1),
  h='There are 2 rows of 3 cubes.\n2 × 3 = 6 cubes.\nThe volume is 6 cm³.')
Q('L1', f'A bottle holds 2 L. A jug holds {G(1500)} mL. Which holds more: the bottle or the jug?', 'the bottle', 'word', accept=['bottle', 'the bottle'],
  wrong=['the jug', 'jug'], strat='Convert units first', h=f'2 L = {G(2000)} mL.\n{G(2000)} mL is more than {G(1500)} mL.\nThe bottle holds more.')
Q('L1', f'Write {G(3000)} mL in litres.', R(3000, 1000), 'cap', unit='L', only=True, strat='Convert units first', h=f'{G(1000)} mL = 1 L.\n{G(3000)} ÷ {G(1000)} = 3, so {G(3000)} mL = 3 L.')
Q('L1', 'A cup holds 250 mL. How much do 2 of these cups hold?', 2 * 250, 'cap', unit='mL', strat='Work step by step', h='2 × 250 = 500.\nThe 2 cups hold 500 mL.')
Q('L2', 'A 2 L bottle of juice is poured into glasses that hold 400 mL each. How many glasses are filled?', R(2 * 1000, 400), strat='Convert units first', noun=('glass', 'glasses'),
  h=f'2 L = {G(2000)} mL.\n{G(2000)} ÷ 400 = 5.\nSo 5 glasses are filled.')
Q('L2', 'How much more water is needed to fill this jug to 1 L?', 1000 - 550, 'cap', unit='mL', strat='Read the scale', fig=JUG(1000, 250, 50, 550),
  h=f'The numbers go up in 250 mL with 5 gaps, so each small mark is 50 mL.\nThe water is at 500 + 50 = 550 mL.\n1 L = {G(1000)} mL, and {G(1000)} − 550 = 450 mL.')
v2 = [[2, 2, 2], [2, 2, 2]]
Q('L2', 'Each cube is 1 cm³. Every cube rests on the table or on another cube. What is the volume of this block?', cube_count(v2), 'vol', strat='Count in layers / Visualise',
  fig=CUBES(v2), h='Each layer has 2 rows of 3 cubes: 2 × 3 = 6 cubes.\nThere are 2 layers: 2 × 6 = 12 cubes.\nThe volume is 12 cm³.')
Q('L2', 'Write 1 L 250 mL in millilitres.', 1000 + 250, 'cap', unit='mL', only=True, strat='Convert units first', h=f'1 L = {G(1000)} mL.\n{G(1000)} + 250 = {G(1250)} mL.')
Q('L2', 'A jug holds 1.5 L of water. Mia pours out 700 mL. How much water is left, in millilitres?', R('1.5') * 1000 - 700, 'cap', unit='mL', only=True,
  strat='Convert units first', h=f'1.5 L = {G(1500)} mL.\n{G(1500)} − 700 = 800.\nSo 800 mL is left.')
Q('L2', 'How many litres of water are in this jug?', R(1750, 1000), 'cap', unit='L', only=True, strat='Read the scale', fig=JUG(3000, 1000, 250, 1750, unit='L'),
  h='The numbers go up in 1 L with 4 gaps, so each small mark is a quarter of a litre (0.25 L).\nThe water is 3 marks above 1 L.\n1 + 0.75 = 1.75 L.')
v3 = [[2, 1, 2], [1, 1, 0]]
Q('L2', 'Every cube rests on the table or on another cube. How many more cubes would make this model into a block 3 cubes long, 2 wide and 2 high?', 3 * 2 * 2 - cube_count(v3),
  strat='Count in layers / Visualise', noun=('cube', 'cubes'), fig=CUBES(v3),
  h=f'The block has 3 × 2 × 2 = 12 cubes.\nThe model has 2 + 1 + 2 + 1 + 1 = {cube_count(v3)} cubes.\n12 − {cube_count(v3)} = {12 - cube_count(v3)} more cubes.')
Q('L2', 'Which holds more: 3 bottles of 600 mL, or a jug of 2 L?', 'the jug', 'word', accept=['jug', 'the jug', 'the 2 L jug', 'a jug of 2 L'], wrong=['the bottles', 'bottles'],
  strat='Convert units first', h=f'3 × 600 = {G(1800)} mL.\n2 L = {G(2000)} mL.\n{G(2000)} mL is more, so the jug holds more.')
cu = R(2 * 1000, 250)
MC('Ella fills a 2 L jug using a cup that holds 250 mL. How many cups of water does she pour in?', cu,
   [(cu, None), (R(1000, 250), 'used only 1 L'), (R(2 * 10000, 250), f'used 1 L = {G(10000)} mL'), (R(2 * 250), 'multiplied 2 by 250'), (R(250, 2), 'divided 250 by 2')],
   f'2 L = {G(2000)} mL.\n{G(2000)} ÷ 250 = 8.\nSo she pours 8 cups.', 'Convert units first')
v4 = [[2, 2, 2], [2, 2, 2], [2, 2, 1]]
MC('Each cube is 1 cm³ and every cube rests on the table or on another cube. What is the volume of this shape?', cube_count(v4),
   [(R(cube_count(v4)), None), (R(9 * 2), 'thought every stack has 2 cubes'), (R(9), 'counted the stacks, not the cubes'),
    (R(sum(1 for r_ in v4 for x_ in r_ if x_ == 2)), 'counted only the cubes in the top layer'), (R(2 * cube_count(v4)), 'counted every cube twice')],
   f'Bottom layer: 3 rows of 3 = 9 cubes.\nTop layer: 9 − 1 = 8 cubes (one corner has no top cube).\n9 + 8 = {cube_count(v4)} cm³.', 'Count in layers / Visualise', fig=CUBES(v4), fmt='cm³')
sh = R(900, 3)
MC('The water in this jug is shared equally between 3 bottles. How much water goes in each bottle?', sh,
   [(sh, None), (R(900), 'gave all the water'), (R(900 * 3), 'multiplied by 3'), (R(900, 2), 'shared it between 2 bottles'), (R(900, 4), 'shared it between 4 bottles')],
   'The numbers go up in 200 mL with 4 gaps, so each small mark is 50 mL.\nThe water is at 800 + 100 = 900 mL.\n900 ÷ 3 = 300 mL.', 'Read the scale',
   fig=JUG(1000, 200, 50, 900), fmt='mL')
MC('Which amount is the most?', True,
   [('1.2 L', True, None), (f'{G(1050)} mL', False, 'compared 50 with 2 without changing the units'),
    ('1 L 30 mL', False, 'thought 30 mL is more than 0.2 L because 30 is more than 2'), (f'{G(1100)} mL', False, 'thought 1.2 L means 1 L 2 mL'),
    ('1 L 9 mL', False, 'read 1 L 9 mL as 1.9 L')],
   f'Change each one to millilitres: 1.2 L = {G(1200)} mL, {G(1050)} mL, 1 L 30 mL = {G(1030)} mL, {G(1100)} mL and 1 L 9 mL = {G(1009)} mL.\n{G(1200)} mL is the most.\nSo 1.2 L is the most.',
   'Convert units first')
tk = 10 * 1000 - (3 * 1000 + 400)
MC('A tank holds 10 L. It has 3 L 400 mL of water in it. How much more water is needed to fill it?', tk,
   [(R(tk), None), (R(7 * 1000 + 400), 'took away the litres but kept the 400 mL'), (R(7 * 1000 + 600), f'took 3 from 10 and 400 from {G(1000)} without regrouping'),
    (R(13 * 1000 + 400), 'added instead of taking away'), (R(3 * 1000 + 400), 'gave the water already in the tank')],
   f'10 L = {G(10000)} mL and 3 L 400 mL = {G(3400)} mL.\n{G(10000)} − {G(3400)} = {G(6600)}.\nSo {G(6600)} mL more is needed.', 'Convert units first', fmt='mL')
MC('A large cube is made from 1 cm cubes. It is 3 cubes long, 3 wide and 3 high. How many of the small cubes are hidden inside, not touching the outside?', 1,
   [(R(1), None), (R(0), 'thought every cube touches the outside'), (R(3 * 3 * 3), 'gave all the cubes'), (R(3 * 3 * 3 - 1), 'gave the cubes on the outside'),
    (R(3 * 3), 'counted the whole middle layer')],
   f'The large cube has 3 × 3 × 3 = 27 cubes.\nOnly the cube in the very middle of the middle layer touches no outside face.\nSo 1 cube is hidden.', 'Visualise')

# ============================================================================ Unit 19 Mass (Years 3-4)
unit(19)
card('⚖️', 'Grams and kilograms', f'1 kg = {G(1000)} g.',
     f'Half a kilogram is 500 g, a quarter of a kilogram is 250 g and three quarters of a kilogram is 750 g.',
     f'One and a half kilograms in grams:\n1 kg = {G(1000)} g and half a kilogram = 500 g\n{G(1000)} + 500 = {G(1500)} g',
     f'thinking 1 kg is 100 g instead of {G(1000)} g.')
card('🎯', 'Reading a scale dial', 'Work out what each small mark is worth, then count on from a number.',
     'Find two numbers next to each other on the dial. Count the gaps between them and share the difference equally.',
     f'The numbers go up in 200 g with 4 gaps between them.\n200 ÷ 4 = {200 // 4}\nEach small mark is {200 // 4} g',
     'reading the number before the pointer and forgetting the small marks after it.')
card('🪨', 'Balancing', 'When a balance is level, both sides have the same mass.',
     'If several of the same object balance a known mass, share that mass equally between them.',
     f'4 pears balance 600 g.\nOne pear: 600 ÷ 4 = {600 // 4} g',
     'forgetting that objects that are all the same have the same mass.')
card('📏', 'Comparing masses', 'Change every mass to grams first.',
     f'To compare 1 kg 200 g and {G(1050)} g, write 1 kg 200 g as {G(1200)} g.',
     f'Which is heavier: 1 kg 200 g or {G(1050)} g?\n1 kg 200 g = {G(1200)} g\n{G(1200)} g is more, so 1 kg 200 g is heavier',
     'thinking 1 kg 200 g is lighter because 200 is less than 1 050.'.replace('1 050', G(1050)))
Q('L1', 'How many grams are in one and a half kilograms?', R(3, 2) * 1000, 'mass', unit='g', only=True, strat='Convert units first',
  h=f'1 kg = {G(1000)} g and half a kilogram = 500 g.\n{G(1000)} + 500 = {G(1500)} g.')
Q('L1', 'How many grams are in a quarter of a kilogram?', R(1, 4) * 1000, 'mass', unit='g', only=True, strat='Convert units first',
  h=f'1 kg = {G(1000)} g.\nA quarter of {G(1000)} is {G(1000)} ÷ 4 = 250.\nSo a quarter of a kilogram is 250 g.')
Q('L1', 'How heavy is the bag of carrots, in grams?', 650, 'mass', unit='g', only=True, strat='Read the scale', fig=DIAL(1000, 200, 50, 650, 'g'),
  h='The numbers go up in 200 g with 4 gaps, so each small mark is 50 g.\nThe pointer is 1 mark past 600.\n600 + 50 = 650 g.')
Q('L1', 'How heavy is the pumpkin?', R(7, 2), 'mass', unit='kg', strat='Read the scale', fig=DIAL(5, 1, R(1, 2), R(7, 2), 'kg'),
  h='The numbers go up in 1 kg with 2 gaps, so each small mark is half a kilogram.\nThe pointer is halfway between 3 and 4.\nThe pumpkin is 3.5 kg (three and a half kilograms).')
Q('L1', 'Write 2 kg in grams.', 2 * 1000, 'mass', unit='g', only=True, strat='Convert units first', h=f'1 kg = {G(1000)} g.\n2 × {G(1000)} = {G(2000)}, so 2 kg = {G(2000)} g.')
Q('L1', 'Which unit would you use for the mass of a big bag of potatoes: g or kg?', 'kg', 'word', accept=['kg', 'kilograms', 'kilogram'], wrong=['g', 'grams'],
  strat='Convert units first', h='A big bag of potatoes is heavy.\nGrams are for light things, like a pencil.\nUse kilograms (kg).')
Q('L1', f'Write {G(3000)} g in kilograms.', R(3000, 1000), 'mass', unit='kg', only=True, strat='Convert units first', h=f'{G(1000)} g = 1 kg.\n{G(3000)} ÷ {G(1000)} = 3, so {G(3000)} g = 3 kg.')
Q('L1', 'A book has a mass of 400 g. What is the mass of 2 of these books?', 2 * 400, 'mass', unit='g', strat='Work step by step', h='2 × 400 = 800.\nThe 2 books have a mass of 800 g.')
Q('L2', f'Which is heavier: 1 kg 200 g or {G(1050)} g?', '1 kg 200 g', 'word', accept=['1 kg 200 g', '1kg 200g', '1 kg 200g', f'{G(1200)} g', '1200 g', '1200g'],
  wrong=[f'{G(1050)} g', '1050 g'], strat='Convert units first', h=f'1 kg 200 g = {G(1000)} + 200 = {G(1200)} g.\n{G(1200)} g is more than {G(1050)} g.\nSo 1 kg 200 g is heavier.')
Q('L2', 'A bag of flour has a mass of 2 kg. Ravi uses 750 g. How much flour is left, in grams?', 2 * 1000 - 750, 'mass', unit='g', only=True, strat='Convert units first',
  h=f'2 kg = {G(2000)} g.\n{G(2000)} − 750 = {G(1250)}.\nSo {G(1250)} g is left.')
Q('L2', 'How much heavier than 1 kg is this parcel? Give your answer in grams.', 1700 - 1000, 'mass', unit='g', only=True, strat='Read the scale', fig=DIAL(2000, 500, 100, 1700, 'g'),
  h=f'The numbers go up in 500 g with 5 gaps, so each small mark is 100 g.\nThe pointer is 2 marks past {G(1500)}: {G(1700)} g.\n{G(1700)} − {G(1000)} = 700 g.')
Q('L2', 'Two melons each have a mass of three quarters of a kilogram. What is their total mass in grams?', 2 * R(3, 4) * 1000, 'mass', unit='g', only=True, strat='Convert units first',
  h=f'Three quarters of a kilogram is 750 g.\n750 + 750 = {G(1500)} g.')
Q('L2', '4 tins that are all the same have a total mass of 2 kg. What is the mass of one tin, in grams?', R(2 * 1000, 4), 'mass', unit='g', only=True, strat='Balance reasoning',
  h=f'2 kg = {G(2000)} g.\n{G(2000)} ÷ 4 = 500.\nOne tin is 500 g.')
Q('L2', '3 blocks that are all the same balance a 900 g mass. What is the mass of one block?', R(900, 3), 'mass', unit='g', strat='Balance reasoning',
  h='The 3 blocks together are 900 g.\n900 ÷ 3 = 300.\nOne block is 300 g.')
Q('L2', 'How heavy is this bag of rice, in grams?', R(7, 4) * 1000, 'mass', unit='g', only=True, strat='Read the scale', fig=DIAL(5, 1, R(1, 4), R(7, 4), 'kg'),
  h=f'The numbers go up in 1 kg with 4 gaps, so each small mark is a quarter of a kilogram.\nThe pointer is 3 marks past 1: 1 and three quarter kilograms.\n{G(1000)} + 750 = {G(1750)} g.')
Q('L2', 'A dog has a mass of 12 kg 300 g. A cat has a mass of 4 kg 500 g. How much heavier is the dog, in grams?', (12 * 1000 + 300) - (4 * 1000 + 500), 'mass', unit='g', only=True,
  strat='Convert units first', h=f'12 kg 300 g = {G(12300)} g and 4 kg 500 g = {G(4500)} g.\n{G(12300)} − {G(4500)} = {G(7800)}.\nThe dog is {G(7800)} g heavier.')
pa = R(6 * 150, 2)
MC('2 pineapples balance 6 apples. Each apple has a mass of 150 g. What is the mass of one pineapple?', pa,
   [(pa, None), (R(6 * 150), 'gave the mass of both pineapples'), (R(2 * 150), 'used 2 apples for each pineapple'), (R(150, 2), 'divided 150 by 2'),
    (R(6 * 150 * 2), 'multiplied by 2 instead of dividing')],
   '6 apples: 6 × 150 = 900 g.\nThe 2 pineapples are 900 g together.\n900 ÷ 2 = 450 g.', 'Balance reasoning', fmt='g')
mg = R(1700 - 200, 5)
MC('A box of 5 mangoes has a mass of 1 kg 700 g. The empty box has a mass of 200 g. What is the mass of one mango?', mg,
   [(mg, None), (R(1700, 5), 'forgot to take away the box'), (R(1700 + 200, 5), 'added the box instead of taking it away'),
    (R(1700 - 200), 'gave the mass of all the mangoes'), (R(1700, 5) - 200, 'took the box away from one mango')],
   f'1 kg 700 g = {G(1700)} g.\nMangoes: {G(1700)} − 200 = {G(1500)} g.\n{G(1500)} ÷ 5 = 300 g.', 'Work step by step', fmt='g')
ap = 550 + 3 * 120
MC('The dial shows a bag of apples. 3 more apples of 120 g each are put in the bag. What will the dial show then?', ap,
   [(R(ap), None), (R(550 + 120), 'added only one apple'), (R(600 + 3 * 120), 'read the pointer as 600'), (R(3 * 120), 'gave only the mass of the apples put in'),
    (R(550 + 3 * 100), 'used 100 g for each apple')],
   'The numbers go up in 200 g with 4 gaps, so each small mark is 50 g.\nThe pointer is at 500 + 50 = 550 g.\n3 × 120 = 360, and 550 + 360 = 910 g.', 'Read the scale',
   fig=DIAL(1000, 200, 50, 550, 'g'), fmt='g')
MC('Which mass is the heaviest?', True,
   [('2 kg 50 g', False, 'thought 50 g is more than 0.5 kg because 50 is more than 5'), ('2.5 kg', True, None), (f'{G(2100)} g', False, 'chose the biggest number without changing the units'),
    ('two and a quarter kilograms', False, 'thought a quarter is more than a half'), ('2 kg 400 g', False, 'thought 2.5 kg means 2 kg 5 g')],
   f'Change each one to grams: {G(2050)} g, {G(2500)} g, {G(2100)} g, {G(2250)} g and {G(2400)} g.\n{G(2500)} g is the heaviest.\nSo 2.5 kg is the heaviest.', 'Convert units first')
og = R(1000, 4) - R(1000, 5)
MC('4 oranges have a mass of 1 kg. 5 lemons also have a mass of 1 kg. How much heavier is one orange than one lemon?', og,
   [(og, None), (R(5 - 4), 'took 4 from 5'), (R(1000, 4) + R(1000, 5), 'added the two masses'), (R(1000, 4), 'gave the mass of one orange'), (R(1000, 5), 'gave the mass of one lemon')],
   f'One orange: {G(1000)} ÷ 4 = 250 g.\nOne lemon: {G(1000)} ÷ 5 = 200 g.\n250 − 200 = 50 g.', 'Balance reasoning', fmt='g')
lim, bag, bk = 20 * 1000, 18 * 1000, 750
lt = lambda m_: f'It is over the limit by {G(m_ - lim)} g.' if m_ > lim else f'It is under the limit by {G(lim - m_)} g.' if m_ < lim else 'It is exactly at the limit.'
MC('Lucas packs a bag of 18 kg for a trip. The limit is 20 kg. He adds 3 books of 750 g each. Which is true?', True,
   [(lt(bag + 3 * bk), True, None), (lt(bag + bk), False, 'added only one book'), (lt(bag + 2 * bk), False, 'added only 2 books'),
    (f'It is over the limit by {G(3 * bk)} g.', False, 'gave the mass of the books'), (lt(bag + 2000), False, 'thought 3 books of 750 g make 2 kg')],
   f'3 × 750 = {G(2250)} g.\n18 kg = {G(18000)} g, and {G(18000)} + {G(2250)} = {G(20250)} g.\n20 kg = {G(20000)} g, so the bag is {G(20250 - 20000)} g over.', 'Work step by step')

# ============================================================================ Unit 20 Time (Years 3-4)
unit(20)
card('🕒', 'Reading an analog clock', 'The short hand shows the hour; the long hand shows the minutes.',
     'Each number on the clock is 5 minutes for the long hand: 1 is 5 minutes past, 2 is 10 minutes past, and so on round to 12.',
     'The long hand points to 9 and the short hand is just before 5.\n9 × 5 = 45 minutes past 4\nThe time is 4:45 (a quarter to 5)',
     'reading the hour from the long hand instead of the short hand.')
card('⏱️', 'Units of time', '60 seconds = 1 minute, 60 minutes = 1 hour, 24 hours = 1 day.',
     'To change hours to minutes, multiply by 60. To change minutes to seconds, multiply by 60 again.',
     f'How many minutes are in 3 hours?\n3 × 60 = {3 * 60}\nThere are {3 * 60} minutes in 3 hours',
     'using 100 minutes in an hour, as if time were a decimal.')
card('⏳', 'How long something takes', "Count on to the next o'clock, then count on to the end.",
     'Jump to the next whole hour first, then add the whole hours, then the minutes that are left.',
     f'From 9:45 to 10:30.\n9:45 to 10:00 is 15 minutes, and 10:00 to 10:30 is 30 minutes\n15 + 30 = {15 + 30} minutes',
     'taking 9.45 away from 10.30 as if they were decimals, which gives 85 minutes.')
card('🌙', 'am and pm', 'am is from midnight to midday; pm is from midday to midnight.',
     'When a time passes 12 midday, am changes to pm. When it passes 12 midnight, pm changes to am.',
     '11:30 am plus 1 hour\n= 12:30 pm (it is now after midday)',
     'keeping am after the time has passed 12 midday.')
Q('L1', 'What time does the clock show?', (3, 0, None), 'time', words=True, strat='Read the scale', fig=CLK(3, 0),
  h="The long hand points to 12: that means o'clock.\nThe short hand points to 3.\nThe time is 3 o'clock (3:00).")
Q('L1', 'What time does this clock show?', (7, 30, None), 'time', words=True, strat='Read the scale', fig=CLK(7, 30),
  h='The long hand points to 6: 6 × 5 = 30 minutes past.\nThe short hand is halfway between 7 and 8.\nThe time is half past 7 (7:30).')
Q('L1', 'Write the time shown on this clock.', (10, 15, None), 'time', words=True, strat='Read the scale', fig=CLK(10, 15),
  h='The long hand points to 3: 3 × 5 = 15 minutes past.\nThe short hand is just past 10.\nThe time is a quarter past 10 (10:15).')
Q('L1', 'How many minutes are in 2 hours?', 2 * 60, 'dur', unit='min', only=True, strat='Convert units first', h='1 hour = 60 minutes.\n2 × 60 = 120 minutes.')
Q('L1', 'How many seconds are in 1 minute?', 60, 'dur', unit='s', only=True, strat='Convert units first', h='1 minute = 60 seconds.')
Q('L1', 'A TV show starts at 4:00 pm and lasts 30 minutes. What time does it end?', clock_add((4, 0, 'pm'), 30), 'time', strat='Work step by step',
  h='Count on 30 minutes from 4:00 pm.\nThe show ends at 4:30 pm.')
Q('L1', 'How many hours are in 1 day?', 24, 'dur', unit='h', only=True, strat='Convert units first', h='There are 24 hours in 1 day.')
Q('L1', 'What time does the clock show? Write it as a digital time.', (8, 45, None), 'time', strat='Read the scale', fig=CLK(8, 45),
  h='The long hand points to 9: 9 × 5 = 45 minutes past.\nThe short hand is nearly at 9, so it is still 8 something.\nThe time is 8:45.')
Q('L2', 'Swimming starts at 3:50 pm and lasts 25 minutes. When does it finish?', clock_add((3, 50, 'pm'), 25), 'time', strat='Work step by step',
  h='3:50 pm to 4:00 pm is 10 minutes.\n25 − 10 = 15 minutes more.\nIt finishes at 4:15 pm.')
Q('L2', 'A movie starts at 2:30 pm and ends at 4:10 pm. How long is the movie?', clock_diff((2, 30, 'pm'), (4, 10, 'pm')), 'dur', unit='min', strat='Work step by step',
  h='2:30 pm to 3:30 pm is 1 hour.\n3:30 pm to 4:10 pm is 40 minutes.\nThe movie is 1 h 40 min (100 minutes).')
Q('L2', 'How many minutes are there from 8:40 am to 9:15 am?', clock_diff((8, 40, 'am'), (9, 15, 'am')), 'dur', unit='min', only=True, strat='Work step by step',
  h='8:40 am to 9:00 am is 20 minutes.\n9:00 am to 9:15 am is 15 minutes.\n20 + 15 = 35 minutes.')
Q('L2', "Jack's bus leaves at 7:55 am. The trip takes 25 minutes. When does he arrive?", clock_add((7, 55, 'am'), 25), 'time', strat='Work step by step',
  h='7:55 am to 8:00 am is 5 minutes.\n25 − 5 = 20 minutes more.\nHe arrives at 8:20 am.')
Q('L2', 'This clock shows when Mia starts her homework. She works for 45 minutes. What time does she finish?', clock_add((2, 35, None), 45), 'time', strat='Work step by step', fig=CLK(2, 35),
  h='The long hand points to 7: 35 minutes past. The short hand is between 2 and 3, so she starts at 2:35.\n2:35 to 3:00 is 25 minutes, and 45 − 25 = 20 minutes more.\nShe finishes at 3:20.')
Q('L2', 'A song is 3 minutes and 20 seconds long. How many seconds is that?', 3 * 60 + 20, 'dur', unit='s', only=True, strat='Convert units first',
  h='3 minutes = 3 × 60 = 180 seconds.\n180 + 20 = 200 seconds.')
Q('L2', 'Lunch is 1 hour and 15 minutes long. How many minutes is that?', 60 + 15, 'dur', unit='min', only=True, strat='Convert units first',
  h='1 hour = 60 minutes.\n60 + 15 = 75 minutes.')
Q('L2', 'A train leaves at 10:40 am and arrives at 1:05 pm. How long is the trip?', clock_diff((10, 40, 'am'), (1, 5, 'pm')), 'dur', unit='min', strat='Work step by step',
  h='10:40 am to 11:00 am is 20 minutes.\n11:00 am to 1:00 pm is 2 hours, then 5 more minutes.\n2 h + 20 min + 5 min = 2 h 25 min (145 minutes).')
ck = clock_add((5, 35, 'pm'), 60 + 40)
MC('A cake goes into the oven at 5:35 pm and bakes for 1 hour and 40 minutes. When does it come out?', True,
   [(time_text(*ck), True, None), (f'{5 + 1}:{35 + 40} pm', False, 'added the minutes without changing 60 minutes into an hour'),
    (time_text(ck[0], ck[1], 'am'), False, 'changed pm to am'), (time_text(*clock_add((5, 35, 'pm'), 40)), False, 'added only the 40 minutes'),
    (time_text(*clock_add((5, 35, 'pm'), 140)), False, 'thought 1 hour and 40 minutes is 140 minutes')],
   '5:35 pm plus 1 hour is 6:35 pm.\n6:35 pm to 7:00 pm is 25 minutes, and 40 − 25 = 15 minutes more.\nIt comes out at 7:15 pm.', 'Work step by step')
fb = clock_add((5, 10, 'pm'), -(60 + 30))
MC('Football training lasts 1 hour and 30 minutes. It ends at 5:10 pm. When did it start?', True,
   [(time_text(*fb), True, None), (time_text(*clock_add((5, 10, 'pm'), -30)), False, 'took away only the 30 minutes'),
    (time_text(*clock_add((5, 10, 'pm'), 90)), False, 'added instead of taking away'),
    (f'{(510 - 130) // 100}:{(510 - 130) % 100} pm', False, 'took 1.30 from 5.10 as if they were decimals'), (time_text(fb[0], fb[1], 'am'), False, 'changed pm to am')],
   '5:10 pm take away 1 hour is 4:10 pm.\n4:10 pm take away 30 minutes is 3:40 pm.\nSo training started at 3:40 pm.', 'Working backwards')
r1, r2 = 2 * 60 + 15, 150
MC('Liam ran a race in 2 minutes and 15 seconds. Priya took 150 seconds. How many seconds faster was Liam?', r2 - r1,
   [(R(r2 - r1), None), (R(215 - r2), 'used 100 seconds in a minute'), (R(r1), "gave Liam's time"), (R(r1 + r2), 'added the two times'), (R(r2 - 2 * 60), 'forgot the 15 seconds')],
   f'2 minutes and 15 seconds = 120 + 15 = {r1} seconds.\n{r2} − {r1} = {r2 - r1}.\nLiam was {r2 - r1} seconds faster.', 'Convert units first')
MC('What time is shown on this clock?', True,
   [(time_text(4, 40), True, None), ('5:40', False, 'read the hour as 5 because the short hand is close to 5'), ('8:20', False, 'mixed up the two hands'),
    ('4:20', False, 'counted the minutes the wrong way round from 12'), ('5:20', False, 'read "20 to 5" as 5:20')],
   f'The long hand points to 8: 8 × 5 = {8 * 5} minutes past.\nThe short hand has not reached 5 yet, so the hour is 4.\nThe time is {time_text(4, 40)}.', 'Read the scale', fig=CLK(4, 40))
# (4:40, not 4:50: a minute hand on 10 or 11 crosses that two-digit number in the wide-font check, figure_labels_ui.py)
sd_ = clock_diff((8, 50, 'am'), (3, 10, 'pm'))
MC('A school day runs from 8:50 am to 3:10 pm. How long is that?', True,
   [(hm_text(sd_), True, None), (hm_text((8 * 60 + 50) - (3 * 60 + 10)), False, 'took 3:10 away from 8:50'),
    (hm_text((15 - 8) * 60 + 20), False, 'counted 8 am to 3 pm as 7 hours, then added 20 minutes'),
    (f'{(1510 - 850) // 100} h {(1510 - 850) % 100} min', False, 'took 8.50 from 15.10 as if they were decimals'),
    (hm_text((8 * 60 + 50) + (3 * 60 + 10)), False, 'added 8:50 and 3:10')],
   '8:50 am to 9:00 am is 10 minutes.\n9:00 am to 3:00 pm is 6 hours, and 3:00 pm to 3:10 pm is 10 minutes.\n6 h + 10 min + 10 min = 6 h 20 min.', 'Work step by step')
qh = 15 + 30
MC('How many minutes are in a quarter of an hour plus half an hour?', qh,
   [(R(qh), None), (R(25 + 50), 'used 100 minutes in an hour'), (R(30), 'gave only the half hour'), (R(15), 'gave only the quarter of an hour'),
    (R(10 + 30), 'thought a quarter of an hour is 10 minutes')],
   'A quarter of an hour is 60 ÷ 4 = 15 minutes.\nHalf an hour is 60 ÷ 2 = 30 minutes.\n15 + 30 = 45 minutes.', 'Convert units first')

# ============================================================================ Unit 21 Collecting data and drawing graphs (Years 3-4)
unit(21)
card('✏️', 'Tally marks', 'Tally marks are drawn in groups of 5: four lines and a fifth line across them.',
     'Groups of 5 make tallies quick to count: count in fives, then add the marks left over.',
     f'A tally has 3 groups of 5 and 2 more marks.\n5 + 5 + 5 = 15, then 15 + 2\n= {3 * 5 + 2}',
     'counting the line across a group as a sixth mark.')
card('📊', 'Column graphs and their scale', 'Read the scale on the side before you read a bar.',
     'The numbers on the side of a column graph may go up in 2s, 5s or 10s. Find the grid line at the top of the bar and read its number.',
     f'The scale goes up in 2s and a bar reaches the third grid line.\n3 × 2 = {3 * 2}\nThe bar shows {3 * 2}',
     'counting grid lines as if each one were worth 1.')
card('🔵', 'Picture graphs and their key', 'The key tells you what one symbol stands for.',
     'A half symbol stands for half of the key. Multiply the number of whole symbols by the key, then add the half.',
     f'Each circle stands for 4 students. A row has 3 and a half circles.\n3 × 4 = 12 and half of 4 is 2\n12 + 2 = {12 + 2} students',
     'counting the symbols instead of using the key.')
card('🧮', 'Drawing a graph', 'Choose a scale or key that fits the biggest number.',
     'Start the scale at 0. If the biggest number is 36, a scale in 5s up to 40 fits on the page.',
     f'Each symbol stands for 2 students. How many symbols show 9 students?\n9 ÷ 2 = 4 and a half\nDraw 4 whole symbols and a half symbol',
     'starting the scale at a number other than 0.')
Q('L1', 'A tally has 3 groups of 5 and 4 more marks. What number does it show?', 3 * 5 + 4, strat='Count systematically',
  h='Count the groups in fives: 5, 10, 15.\nThen add the 4 extra marks: 15 + 4 = 19.')
p1 = PIC(['Dogs', 'Cats', 'Fish', 'Birds'], [8, 6, 3, 4], 2, 'students')
Q('L1', 'The picture graph shows the pets of some students. How many students have cats?', 6, strat='Read the scale', fig=p1, noun=('student', 'students'),
  h='Each circle stands for 2 students.\nThe Cats row has 3 circles.\n3 × 2 = 6 students.')
c1_ = COL(['Apple', 'Banana', 'Orange', 'Pear'], [10, 6, 8, 4], 2, 'Fruit', 'Number of students')
Q('L1', 'The column graph shows the favourite fruit of some students. How many students chose banana?', 6, strat='Read the scale', fig=c1_, noun=('student', 'students'),
  h='The scale goes up in 2s.\nThe Banana bar reaches the grid line for 6.\nSo 6 students chose banana.')
Q('L1', 'In a picture graph, each circle stands for 5 cars. How many circles are needed to show 20 cars?', R(20, 5), strat='Read the scale', noun=('circle', 'circles'),
  h='Each circle is 5 cars.\n20 ÷ 5 = 4.\nSo 4 circles are needed.')
d1_ = DOT(0, 5, {0: 1, 1: 4, 2: 5, 3: 3, 4: 1}, 'Number of brothers and sisters')
Q('L1', 'The dot plot shows how many brothers and sisters some students have. Each dot is one student. How many students have 3 brothers and sisters?', 3,
  strat='Read the scale', fig=d1_, noun=('student', 'students'), h='Find 3 on the line.\nCount the dots above it: 3 dots.\nSo 3 students have 3 brothers and sisters.')
Q('L1', 'In a survey, 7 students chose red, 5 chose blue and 9 chose green. How many students answered the survey?', 7 + 5 + 9, strat='Count systematically',
  noun=('student', 'students'), h='Add the three groups.\n7 + 5 + 9 = 21 students.')
p2 = PIC(['Monday', 'Tuesday', 'Wednesday'], [10, 7, 4], 2, 'books')
Q('L1', 'The picture graph shows the books borrowed from a library. How many books were borrowed on Tuesday?', 7, strat='Read the scale', fig=p2, noun=('book', 'books'),
  h='Each circle stands for 2 books, so a half circle is 1 book.\nTuesday has 3 whole circles and a half circle.\n3 × 2 + 1 = 7 books.')
Q('L1', 'Sam asks 20 students for their favourite colour. What is a quick way to record each answer as he hears it: tally marks or full sentences?', 'tally marks', 'word',
  accept=['tally marks', 'tally', 'a tally', 'tallies', 'tally mark'], wrong=['full sentences', 'sentences'], strat='Count systematically',
  h='Writing a sentence for each answer is slow.\nA tally mark for each answer is quick, and the groups of 5 are easy to count.\nUse tally marks.')
p3 = PIC(['Walk', 'Bus', 'Car', 'Bike'], [12, 8, 10, 4], 4, 'students')
Q('L2', 'The picture graph shows how some students get to school. How many more students walk than ride a bike?', 12 - 4, strat='Read the scale', fig=p3,
  noun=('student', 'students', 'more student', 'more students'), h='Each circle stands for 4 students.\nWalk: 3 circles = 12 students. Bike: 1 circle = 4 students.\n12 − 4 = 8 more students.')
c2_ = COL(['Soccer', 'Netball', 'Cricket', 'Tennis'], [25, 15, 20, 10], 5, 'Sport', 'Number of students')
Q('L2', 'The column graph shows the favourite sport of some students. How many students were asked altogether?', 25 + 15 + 20 + 10, strat='Read the scale', fig=c2_,
  noun=('student', 'students'), h='The scale goes up in 5s.\nSoccer 25, Netball 15, Cricket 20, Tennis 10.\n25 + 15 + 20 + 10 = 70 students.')
Q('L2', 'Each circle in a picture graph stands for 4 students. How many circles show 18 students?', R(18, 4), strat='Read the scale', also=['4 1/2', '4 and a half', 'four and a half'],
  noun=('circle', 'circles'), h='18 ÷ 4 = 4 with 2 left over.\n2 is half of 4, so draw a half circle.\nThat is 4 and a half circles (4.5).')
Q('L2', 'One tally shows 4 groups of 5 and 3 more marks. Another shows 2 groups of 5 and 4 more marks. What is the difference between them?', (4 * 5 + 3) - (2 * 5 + 4),
  strat='Work step by step', h='First tally: 4 × 5 + 3 = 23.\nSecond tally: 2 × 5 + 4 = 14.\n23 − 14 = 9.')
Q('L2', 'The dot plot shows how many brothers and sisters some students have. Each dot is one student. How many students are in the survey?', 1 + 4 + 5 + 3 + 1,
  strat='Count systematically', fig=d1_, noun=('student', 'students'), h='Count the dots above each number: 1, 4, 5, 3 and 1.\n1 + 4 + 5 + 3 + 1 = 14 students.')
p4 = PIC(['Friday', 'Saturday', 'Sunday'], [35, 60, 45], 10, 'tickets')
Q('L2', 'The picture graph shows the tickets sold for a school play. How many tickets were sold on Friday and Sunday together?', 35 + 45, strat='Read the scale', fig=p4,
  noun=('ticket', 'tickets'), h='Each circle stands for 10 tickets, so a half circle is 5.\nFriday: 3 and a half circles = 35. Sunday: 4 and a half circles = 45.\n35 + 45 = 80 tickets.')
Q('L2', 'The column graph shows the favourite fruit of some students. How many more students chose the most popular fruit than the least popular?', 10 - 4,
  strat='Read the scale', fig=c1_, noun=('student', 'students', 'more student', 'more students'),
  h='The scale goes up in 2s.\nThe tallest bar is Apple, 10. The shortest is Pear, 4.\n10 − 4 = 6 more students.')
Q('L2', 'A class has 6 dogs, 4 cats and 2 fish as pets. They draw a picture graph where each symbol stands for 2 pets. How many symbols do they draw altogether?',
  R(6, 2) + R(4, 2) + R(2, 2), strat='Read the scale', noun=('symbol', 'symbols'),
  h='Dogs: 6 ÷ 2 = 3 symbols. Cats: 4 ÷ 2 = 2 symbols. Fish: 2 ÷ 2 = 1 symbol.\n3 + 2 + 1 = 6 symbols.')
MC('On a column graph the scale goes up in 4s. A bar ends halfway between the grid lines for 8 and 12. What number does the bar show?', R(8 + 12, 2),
   [(R(10), None), (R(9), 'thought halfway is one more than 8'), (R(12), 'read the grid line above'), (R(8), 'read the grid line below'), (R(12, 2), 'took half of 12')],
   'The grid lines for 8 and 12 are 4 apart.\nHalf of 4 is 2.\n8 + 2 = 10.', 'Read the scale')
p5 = PIC(['Red', 'Blue', 'Green', 'Yellow'], [12, 9, 6, 15], 3, 'cars')
nc = (12 + 9 + 6 + 15) // 3
MC('The picture graph shows the colours of the cars in a car park. How many cars are there altogether?', 12 + 9 + 6 + 15,
   [(R(42), None), (R(nc), 'counted the circles, not the cars'), (R(nc * 2), 'used 2 cars for each circle'), (R(nc * 4), 'used 4 cars for each circle'),
    (R(15), 'gave only the biggest row')],
   f'Each circle stands for 3 cars.\nThere are 4 + 3 + 2 + 5 = {nc} circles.\n{nc} × 3 = 42 cars.', 'Read the scale', fig=p5)
MC('Zara makes a picture graph. Each symbol stands for 4 children. How many symbols does she draw to show 26 children?', True,
   [('6 and a half symbols', True, None), ('26 symbols', False, 'drew one symbol for each child'), ('6 symbols', False, 'left out the half symbol'),
    ('7 symbols', False, 'rounded up to a whole symbol'), ('13 symbols', False, 'used 2 children for each symbol')],
   '26 ÷ 4 = 6 with 2 left over.\n2 is half of 4, so the last symbol is a half symbol.\nShe draws 6 and a half symbols.', 'Read the scale')
d2_ = DOT(0, 6, {0: 2, 1: 3, 2: 5, 3: 4, 4: 2, 6: 1}, 'Goals scored in a game')
gt = 4 + 2 + 1
MC('The dot plot shows the goals a team scored in each game. Each dot is one game. In how many games did the team score more than 2 goals?', gt,
   [(R(gt), None), (R(gt + 5), 'counted 2 goals too'), (R(3), 'counted the numbers with dots, not the dots'), (R(4), 'counted only the games with 3 goals'),
    (R(2 + 3 + 5), 'counted the games with 2 goals or fewer')],
   'More than 2 goals means 3, 4, 5 or 6 goals.\nDots: 4 above 3, 2 above 4, none above 5 and 1 above 6.\n4 + 2 + 1 = 7 games.', 'Read the scale', fig=d2_)
MC('Ben uses tally marks in groups of 5. Which tally shows 38?', True,
   [('7 groups of 5 and 3 more marks', True, None), ('3 groups of 5 and 8 more marks', False, 'used the digits 3 and 8 as they are'),
    ('6 groups of 5 and 8 more marks', False, 'stopped at 30 and added 8'), ('7 groups of 5 and 8 more marks', False, 'used the 8 of 38 as the extra marks'),
    ('3 groups of 10 and 8 more marks', False, 'counted in tens instead of fives')],
   '7 groups of 5 are 7 × 5 = 35.\n38 − 35 = 3 more marks.\nSo the tally is 7 groups of 5 and 3 more marks.', 'Count systematically')
c3_ = COL(['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], [12, 18, 6, 14, 10], 2, 'Day', 'Number of books')
MC('The column graph shows the books borrowed from a library each day. On which day were twice as many books borrowed as on Wednesday?', True,
   [('Monday', True, None), ('Tuesday', False, 'found 3 times as many'), ('Thursday', False, 'read the Wednesday bar as 7'),
    ('Friday', False, 'added 4 instead of doubling'), ('Wednesday', False, 'chose the day in the question')],
   'The scale goes up in 2s. Wednesday is 6.\nTwice 6 is 12.\nThe Monday bar reaches 12.', 'Read the scale', fig=c3_)

# ============================================================================ Unit 22 Reading tables, dot plots and column graphs (Years 3-4)
unit(22)
card('📑', 'Reading a table', 'Find the right row, then read across to the right column.',
     'The first column says what each row is about. The heading at the top says what the numbers count.',
     'A table has the row "Cat" and the number 7 under "Number of students".\nRead across the Cat row\n7 students have a cat',
     'reading the number from the row above or below by mistake.')
card('⚫', 'Dot plots', 'Each dot stands for one thing; count the dots above a number.',
     'The number under the dots is a value (like 2 pets). The number of dots says how many have that value.',
     f'There are 4 dots above "2" on a dot plot of pets.\n4 students have 2 pets each\nThat is 4 × 2 = {4 * 2} pets',
     'reading the number under the dots as the number of students.')
card('↕️', 'Comparing', 'How many more: take the smaller number away from the bigger one.',
     'Read both numbers from the table or graph first, then find the difference.',
     f'Soccer 12 and tennis 7.\n12 − 7 = {12 - 7}\n{12 - 7} more students chose soccer',
     'adding the two numbers when the question asks how many more.')
card('🔍', 'Finding a missing value', 'Take the parts you know away from the total.',
     'If a table gives a total, the numbers in it must add up to that total. Use it to find a number that is missing.',
     f'30 students: 12 and 9 are given, one number is missing.\n12 + 9 = 21\n30 − 21 = {30 - 21}',
     'forgetting one of the numbers you were given.')
t1 = TAB(['Pet', 'Number of students'], [['Dog', 9], ['Cat', 7], ['Fish', 3], ['Bird', 2]])
Q('L1', 'The table shows the pets of some students. How many students have a cat?', 7, strat='Read the scale', fig=t1, noun=('student', 'students'),
  h='Find the Cat row.\nRead across: 7.\nSo 7 students have a cat.')
d1_ = DOT(0, 4, {0: 3, 1: 5, 2: 4, 3: 2}, 'Number of pets')
Q('L1', 'The dot plot shows how many pets some students have. Each dot is one student. How many students have exactly 1 pet?', 5, strat='Read the scale', fig=d1_,
  noun=('student', 'students'), h='Find 1 on the line.\nThere are 5 dots above it.\nSo 5 students have 1 pet.')
c1_ = COL(['Walk', 'Bus', 'Car', 'Bike'], [8, 5, 9, 3], 1, 'Travel', 'Number of students')
Q('L1', 'The column graph shows how some students travel to school. How many students come by car?', 9, strat='Read the scale', fig=c1_, noun=('student', 'students'),
  h='Find the Car bar.\nIts top is on the grid line for 9.\nSo 9 students come by car.')
Q('L1', 'Look at the dot plot of pets again. Which number of pets has the most dots above it?', 1, strat='Read the scale', fig=d1_,
  h='Count the dots: 3 above 0, 5 above 1, 4 above 2 and 2 above 3.\n5 is the most.\nSo 1 pet has the most dots.')
Q('L1', 'The table shows the pets of some students. Which pet do the most students have?', 'dog', 'word', accept=['dog', 'dogs', 'a dog'], wrong=['cat', 'fish'],
  strat='Read the scale', fig=t1, h='Compare the numbers: 9, 7, 3 and 2.\n9 is the biggest, in the Dog row.\nSo the most students have a dog.')
Q('L1', 'The column graph shows how some students travel to school. Which way of travelling has the fewest students?', 'bike', 'word',
  accept=['bike', 'by bike', 'a bike', 'bikes', 'ride a bike', 'cycling'], wrong=['bus', 'walk'], strat='Read the scale', fig=c1_,
  h='The shortest bar is the fewest students.\nThe Bike bar reaches only 3.\nSo bike has the fewest.')
w1 = TW(['Boys', 'Girls', 'Total'], ['Yes', 'No', 'Total'], [[8, 5, 13], [9, 6, 15], [17, 11, 28]])
Q('L1', 'The table shows the answers of some students to the question "Do you have a pet?". How many girls said yes?', 9, strat='Read the scale', fig=w1,
  noun=('girl', 'girls'), h='Find the Girls row.\nRead across to the Yes column: 9.\nSo 9 girls said yes.')
Q('L1', 'Look at the dot plot of pets again. How many students have no pets?', 3, strat='Read the scale', fig=d1_, noun=('student', 'students'),
  h='No pets means 0 pets.\nThere are 3 dots above 0.\nSo 3 students have no pets.')
Q('L2', 'The table shows the pets of some students. How many more students have a dog than a bird?', 9 - 2, strat='Read the scale', fig=t1,
  noun=('student', 'students', 'more student', 'more students'), h='Dog: 9. Bird: 2.\n9 − 2 = 7 more students.')
Q('L2', 'The dot plot shows how many pets some students have. How many students have 2 or more pets?', 4 + 2, strat='Read the scale', fig=d1_, noun=('student', 'students'),
  h='2 or more pets means 2 pets or 3 pets.\nDots: 4 above 2 and 2 above 3.\n4 + 2 = 6 students.')
Q('L2', 'The column graph shows how some students travel to school. How many students are in the survey altogether?', 8 + 5 + 9 + 3, strat='Read the scale', fig=c1_,
  noun=('student', 'students'), h='Walk 8, Bus 5, Car 9, Bike 3.\n8 + 5 + 9 + 3 = 25 students.')
w2 = TW(['Boys', 'Girls', 'Total'], ['Yes', 'No', 'Total'], [[7, 6, 13], [10, '?', 16], [17, 12, 29]])
Q('L2', 'The table shows the answers of some students to the question "Can you swim?". How many girls said no?', 16 - 10, strat='Find the missing value', fig=w2,
  noun=('girl', 'girls'), h='The Girls row adds up to 16.\n10 girls said yes.\n16 − 10 = 6 girls said no.')
Q('L2', '28 students choose a fruit: 11 choose apples, 9 choose bananas and the rest choose grapes. How many students choose grapes?', 28 - 11 - 9, strat='Find the missing value',
  noun=('student', 'students'), h='11 + 9 = 20 students chose apples or bananas.\n28 − 20 = 8.\nSo 8 students choose grapes.')
c2_ = COL(['Red', 'Blue', 'Green', 'Yellow'], [14, 8, 10, 6], 2, 'Colour', 'Number of votes')
Q('L2', 'The column graph shows the votes for a new team colour. How many fewer votes did blue get than red?', 14 - 8, strat='Read the scale', fig=c2_,
  noun=('vote', 'votes', 'fewer vote', 'fewer votes'), h='The scale goes up in 2s.\nRed 14 and Blue 8.\n14 − 8 = 6 fewer votes.')
d2_ = DOT(0, 6, {1: 2, 2: 3, 3: 4, 4: 3, 5: 2, 6: 1}, 'Score out of 6')
Q('L2', 'The dot plot shows the scores of some students in a quiz. Each dot is one student. How many students scored more than 3?', 3 + 2 + 1, strat='Read the scale', fig=d2_,
  noun=('student', 'students'), h='More than 3 means 4, 5 or 6.\nDots: 3 above 4, 2 above 5 and 1 above 6.\n3 + 2 + 1 = 6 students.')
t2 = TAB(['Colour', 'Number of students'], [['Red', 6], ['Blue', '?'], ['Green', 8], ['Total', 25]])
Q('L2', 'The table shows the favourite colours of 25 students. How many students chose blue?', 25 - 6 - 8, strat='Find the missing value', fig=t2, noun=('student', 'students'),
  h='Red and green: 6 + 8 = 14.\n25 − 14 = 11.\nSo 11 students chose blue.')
t3 = TAB(['Sport', 'Number of students'], [['Soccer', 12], ['Swimming', '?'], ['Tennis', 7], ['Total', 30]])
sw = 30 - 12 - 7
MC('The table shows the favourite sport of 30 students. How many more students chose soccer than swimming?', 12 - sw,
   [(R(12 - sw), None), (R(sw), 'gave the number for swimming'), (R(12 - 7), 'took tennis away from soccer'), (R(12 + 7), 'added soccer and tennis'),
    (R(30 - 12), 'took soccer away from the total')],
   f'Swimming: 30 − 12 − 7 = {sw}.\nSoccer: 12.\n12 − {sw} = {12 - sw} more student.', 'Find the missing value', fig=t3)
pets = sum(k_ * v_ for k_, v_ in {0: 3, 1: 5, 2: 4, 3: 2}.items())
MC('The dot plot shows how many pets some students have. How many pets do the students have altogether?', pets,
   [(R(pets), None), (R(3 + 5 + 4 + 2), 'counted the students, not the pets'), (R(0 + 1 + 2 + 3), 'added the numbers under the dots'),
    (R(5 + 4 + 2), 'counted the students who have a pet'), (R(2 * pets), 'counted each pet twice')],
   f'5 students have 1 pet: 5. 4 students have 2 pets: 8. 2 students have 3 pets: 6.\nThe 3 students with 0 pets add nothing.\n5 + 8 + 6 = {pets} pets.', 'Work step by step', fig=d1_)
w3 = TW(['Boys', 'Girls', 'Total'], ['Walk', 'Bus', 'Total'], [[9, '?', 16], ['?', 6, '?'], [17, '?', 30]])
gw = 17 - 9
MC('The table shows how some students get to school. How many girls walk?', gw,
   [(R(gw), None), (R(16 - 9), 'took 9 away from 16 (the boys who take the bus)'), (R(17), 'gave the total who walk'), (R(30 - 16), 'gave the total number of girls'),
    (R(9 + 17), 'added 9 and 17')],
   f'The Walk column adds up to 17.\n9 boys walk.\n17 − 9 = {gw} girls walk.', 'Find the missing value', fig=w3)
c3_ = COL(['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], [14, 8, 12, 16, 10], 2, 'Day', 'Number of books')
bz = (16 + 14) - (8 + 10)
MC('The column graph shows the books borrowed each day. How many more books were borrowed on the two busiest days than on the two quietest days?', bz,
   [(R(bz), None), (R(16 - 8), 'compared only the busiest and the quietest day'), (R(16 + 14), 'gave the two busiest days'), (R(8 + 10), 'gave the two quietest days'),
    (R((16 + 14) - (8 + 12)), 'took Wednesday as a quiet day')],
   f'The busiest days are Thursday 16 and Monday 14: 16 + 14 = 30.\nThe quietest days are Tuesday 8 and Friday 10: 8 + 10 = 18.\n30 − 18 = {bz} more books.', 'Read the scale', fig=c3_)
ye = 24 - 7 - 5 - 4
MC('24 students chose a colour: 7 red, 5 blue, 4 green and the rest yellow. In a column graph with a scale that goes up in 2s, how many grid lines high is the yellow bar?', R(ye, 2),
   [(R(ye, 2), None), (R(ye), 'gave the number of students, not grid lines'), (R(ye * 2), 'multiplied by 2 instead of dividing'), (R(24 - 7 - 5, 2), 'forgot the green students'),
    (R(24 - 7 - 5), 'forgot the green students and the scale')],
   f'Yellow: 24 − 7 − 5 − 4 = {ye} students.\nEach grid line is 2 students.\n{ye} ÷ 2 = {ye // 2} grid lines.', 'Find the missing value')
t4 = TAB(['Fruit', 'Class 3A', 'Class 3B'], [['Apple', 8, 6], ['Banana', 5, 9], ['Pear', 4, 4], ['Grape', 7, 5]])
MC('The table shows the favourite fruit of two classes. For which fruit is the difference between the two classes the biggest?', True,
   [('Banana', True, None), ('Apple', False, 'chose the biggest number for Class 3A'), ('Pear', False, 'chose the smallest difference'),
    ('Apple and Banana', False, 'added the two classes and chose the biggest totals'), ('None: the two classes are the same', False, 'compared the class totals (24 each)')],
   'Differences: Apple 8 − 6 = 2, Banana 9 − 5 = 4, Pear 4 − 4 = 0, Grape 7 − 5 = 2.\n4 is the biggest.\nSo Banana has the biggest difference.', 'Read the scale', fig=t4)

# ============================================================================ Unit 23 Chance experiments (Years 3-4)
unit(23)
card('🎲', 'Outcomes', 'An outcome is one thing that can happen.',
     'List every outcome before you decide how likely something is. A normal dice has the outcomes 1, 2, 3, 4, 5 and 6.',
     f'A spinner has 3 equal parts: red, blue and yellow.\nOutcomes: red, blue, yellow\nThat is {3} outcomes',
     'forgetting one of the outcomes when you list them.')
card('🌦️', 'Chance words', 'impossible, unlikely, even chance, likely, certain.',
     'Impossible means it cannot happen. Certain means it must happen. Even chance (equally likely) means it is as likely to happen as not.',
     'A spinner has 4 equal parts and 3 are shaded.\nMore than half of it is shaded\nLanding on a shaded part is likely',
     'thinking unlikely means impossible: an unlikely thing can still happen.')
card('📝', 'Recording results', 'Record each result with a tally, then compare the totals.',
     'Results from a real experiment do not come out exactly as you expect, and each try does not depend on the one before.',
     f'A coin is tossed 20 times: 12 heads and 8 tails.\n12 − 8 = {12 - 8}\nHeads came up {12 - 8} more times',
     'thinking the next toss must be tails because there have been more heads.')
card('🔮', 'Predicting', 'Use the fraction of the spinner to predict the results.',
     'If half of a spinner is red, about half of the spins should land on red. The real result will be close, but maybe not exact.',
     f'Half of a spinner is red. It is spun 30 times.\nHalf of 30 is {30 // 2}\nExpect about {30 // 2} reds',
     'expecting the result to be exactly the prediction every time.')
Q('L1', 'You roll a normal dice. How many different outcomes are possible?', 6, strat='List systematically', noun=('outcome', 'outcomes'),
  h='A normal dice can land on 1, 2, 3, 4, 5 or 6.\nThat is 6 outcomes.')
Q('L1', 'This spinner has 5 equal parts and 2 of them are shaded. Is landing on a shaded part likely or unlikely?', 'unlikely', 'word', accept=chance('unlikely'),
  wrong=CHANCE_WRONG['unlikely'], strat='Use the fraction', fig=FR('circle', 5, 2, need='H'),
  h='2 parts out of 5 are shaded.\nThat is less than half of the spinner.\nSo landing on a shaded part is unlikely.')
Q('L1', 'You roll a normal dice. Is rolling a 7 certain, likely, unlikely or impossible?', 'impossible', 'word', accept=chance('impossible'), wrong=CHANCE_WRONG['impossible'],
  strat='Spot the structure', h='A normal dice has only 1 to 6 on it.\nThere is no 7, so rolling a 7 is impossible.')
Q('L1', 'A bag has only red marbles in it. You take one without looking. Is it certain, likely, unlikely or impossible that it is red?', 'certain', 'word',
  accept=chance('certain'), wrong=CHANCE_WRONG['certain'], strat='Spot the structure', h='Every marble in the bag is red.\nWhichever one you take, it must be red.\nSo it is certain.')
Q('L1', 'You toss a coin. Is getting heads more likely than, less likely than or equally likely as getting tails?', 'equally likely', 'word', accept=chance('equally likely'),
  wrong=['more likely', 'less likely'], strat='Spot the structure', h='A coin has 2 sides: heads and tails.\nEach side has the same chance.\nSo heads and tails are equally likely.')
Q('L1', 'A bag has 9 blue counters and 1 yellow counter. You take one without looking. Which colour are you more likely to get?', 'blue', 'word',
  accept=['blue', 'a blue counter', 'blue counter', 'blue one', 'the blue one', 'blue counters'], wrong=['yellow', 'a yellow counter'], strat='Spot the structure',
  h='There are 9 blue counters and only 1 yellow one.\nThere are more blue counters to pick from.\nSo you are more likely to get blue.')
Q('L1', 'A spinner has the numbers 1 to 8 on 8 equal parts. How many different outcomes are possible?', 8, strat='List systematically', noun=('outcome', 'outcomes'),
  h='The spinner can land on 1, 2, 3, 4, 5, 6, 7 or 8.\nThat is 8 outcomes.')
t1 = TAB(['Colour', 'Number of times'], [['Red', 7], ['Blue', 13]])
Q('L1', 'Kai spins a spinner 20 times and records the results in the table. Which colour did it land on more often?', 'blue', 'word', accept=['blue', 'on blue'],
  wrong=['red', 'on red'], strat='Read the scale', fig=t1, h='Red: 7 times. Blue: 13 times.\n13 is more than 7.\nSo it landed on blue more often.')
sp = R(1, 4) * 20
Q('L2', 'A spinner has 4 equal parts and 1 part is shaded. You spin it 20 times. About how many times should it land on the shaded part?', sp, strat='Use the fraction',
  fig=FR('circle', 4, 1, need='H'), noun=('time', 'times'), h='1 part out of 4 is shaded: one quarter of the spinner.\nA quarter of 20 is 20 ÷ 4 = 5.\nSo about 5 times.')
Q('L2', 'A coin is tossed 30 times. It lands on heads 17 times. How many times does it land on tails?', 30 - 17, strat='Find the missing value', noun=('time', 'times'),
  h='Every toss is heads or tails.\n30 − 17 = 13.\nSo it lands on tails 13 times.')
Q('L2', 'You roll a normal dice. How many of the possible outcomes are even numbers?', len([n_ for n_ in range(1, 7) if n_ % 2 == 0]), strat='List systematically',
  noun=('outcome', 'outcomes', 'number', 'numbers'), h='List the outcomes: 1, 2, 3, 4, 5, 6.\nThe even ones are 2, 4 and 6.\nThat is 3 outcomes.')
Q('L2', 'A bag has 5 red, 3 green and 2 yellow marbles. You take one without looking. Which colour are you least likely to get?', 'yellow', 'word',
  accept=['yellow', 'a yellow marble', 'yellow marble', 'the yellow one', 'yellow marbles'], wrong=['red', 'green'], strat='Spot the structure',
  h='There are 5 red, 3 green and only 2 yellow marbles.\nThe fewest marbles are yellow.\nSo yellow is the least likely.')
Q('L2', 'A spinner is spun 50 times. It lands on red 18 times and on blue 21 times. Every other spin lands on green. How many times does it land on green?', 50 - 18 - 21,
  strat='Find the missing value', noun=('time', 'times'), h='18 + 21 = 39 spins are red or blue.\n50 − 39 = 11.\nSo it lands on green 11 times.')
Q('L2', 'A spinner has 5 equal parts with the letters A, B, C, D and E. Is landing on a vowel (A or E) likely or unlikely?', 'unlikely', 'word', accept=chance('unlikely'),
  wrong=CHANCE_WRONG['unlikely'], strat='List systematically', h='The vowels are A and E: 2 parts out of 5.\nThat is less than half of the spinner.\nSo landing on a vowel is unlikely.')
t2 = TAB(['Number rolled', 'Number of times'], [['1', 4], ['2', 6], ['3', 5], ['4', 3], ['5', 7], ['6', 5]])
Q('L2', 'Mei rolls a dice 30 times and records the results in the table. How many times does she roll a number more than 4?', 7 + 5, strat='Read the scale', fig=t2,
  noun=('time', 'times'), h='More than 4 means 5 or 6.\n5: 7 times. 6: 5 times.\n7 + 5 = 12 times.')
Q('L2', 'A class has 12 students who walk to school and 12 who come by car. One student is chosen without looking. What is the chance that the student walks?', 'even chance', 'word',
  accept=chance('even chance'), wrong=CHANCE_WRONG['even chance'], strat='Use the fraction',
  h='12 walk and 12 come by car: the two groups are the same size.\nHalf of the class walks.\nSo there is an even chance (equally likely).')
bl = R(3, 10) * 60
MC('A spinner has 10 equal parts: 5 red, 3 blue and 2 green. It is spun 60 times. About how many times should it land on blue?', bl,
   [(bl, None), (R(3), 'gave the number of blue parts'), (R(60, 10), 'found one tenth of 60, not three tenths'), (R(60, 3), 'thought each of the 3 colours has the same chance'),
    (R(60, 2), 'used half')],
   '3 parts out of 10 are blue: three tenths.\nOne tenth of 60 is 6, so three tenths is 3 × 6 = 18.\nSo about 18 times.', 'Use the fraction')
MC('Which of these is impossible?', True,
   [('rolling a 0 on a normal dice', True, None), ('rolling a 6 on a normal dice', False, 'thought 6 is the hardest number to roll'),
    ('taking a blue marble from a bag of 9 red and 1 blue', False, 'thought unlikely means impossible'),
    ('tossing heads 3 times in a row', False, 'thought it cannot happen because it is unusual'),
    ('rolling an even number on a normal dice', False, 'thought only odd numbers can come up')],
   'A normal dice has 1 to 6 on it.\nThere is no 0, so rolling a 0 cannot happen.\nThe other things are unlikely or likely, but they can happen.', 'Spot the structure')
MC('Sam tosses a coin 20 times and gets 14 heads. He says the next toss is more likely to be tails. Which is true?', True,
   [('No: heads and tails are still equally likely.', True, None), ('Yes: tails is due after so many heads.', False, 'thought the coin remembers the last tosses'),
    ('Yes: tails came up less, so it must catch up.', False, 'thought results must even out on the next toss'),
    ('No: heads is more likely now.', False, 'thought heads is on a lucky streak'), ('No: tails is impossible now.', False, 'thought unlikely means impossible')],
   'A coin does not remember what happened before.\nEach toss has the same 2 outcomes, heads and tails, with the same chance.\nSo heads and tails are still equally likely.', 'Spot the structure')
MC('A bag has 4 red, 4 blue and 2 green counters. You take one without looking. Which is true?', True,
   [('Red and blue are equally likely.', True, None), ('Green is impossible.', False, 'thought unlikely means impossible'),
    ('Red is certain.', False, 'thought the most likely colour is certain'), ('Green is more likely than red.', False, 'thought fewer counters means a better chance'),
    ('All three colours are equally likely.', False, 'thought 3 colours means each has the same chance')],
   'There are 4 red and 4 blue counters: the same number.\nSo red and blue are equally likely.\nGreen has only 2, so it is less likely, but still possible.', 'Spot the structure')
fv = R(1, 6) * 60
MC('A normal dice is rolled 60 times. About how many times would you expect to roll a 5?', fv,
   [(fv, None), (R(5), 'gave the number on the dice'), (R(60, 5), 'divided by 5 instead of 6'), (R(60, 2), 'thought it is an even chance'), (R(6), 'thought 6 outcomes means 6 times')],
   'A dice has 6 equal outcomes, so a 5 comes up about one sixth of the time.\n60 ÷ 6 = 10.\nSo about 10 times.', 'Use the fraction')
rb = R(2, 4) * 40 - R(1, 4) * 40
MC("Ruby's spinner has 4 equal parts: 2 red, 1 blue and 1 yellow. She spins it 40 times. About how many more reds than blues should she expect?", rb,
   [(rb, None), (R(1), 'compared the parts, not the spins'), (R(2, 4) * 40, 'gave the number of reds'), (R(2, 4) * 40 + R(1, 4) * 40, 'added the reds and the blues'),
    (R(0), 'thought red and blue are equally likely')],
   'Red is 2 parts out of 4: half of 40 = 20.\nBlue is 1 part out of 4: a quarter of 40 = 10.\n20 − 10 = 10 more reds.', 'Use the fraction')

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
KEYS_1_8 = place_keys([e for e in ORDER if e['unit'] <= 8])
# Phase 3a-3: units 9-16 are placed as in 3a-2, with the retired questions in their old places (so no unit 1-16 key moves);
# then the replacements and units 17-23 are balanced on top of the counts without the retired questions.
KEYS_1_16 = place_keys([e for e in ORDER if 9 <= e['unit'] <= 16 and not e.get('replaces')], KEYS_1_8)
for e in RETIRED:
    if e['kind'] == 'mc': KEYS_1_16[e['a']] -= 1
KEYS_ALL = place_keys([e for e in ORDER if (e.get('replaces') and not e.get('retired')) or e['unit'] >= 17], KEYS_1_16)

# ============================================================================ checks
def parse_num(s):
    t = str(s).replace(TS, '').replace(' ', '').replace(',', '').replace('$', '').replace('−', '-')
    return R(t)

UNIT_RE = re.compile(r'\s*(cm³|cm3|millilit(?:re|er)s?|lit(?:re|er)s?|kilograms?|grams?|mL|kg|g|L|'
                     r'square centimet(?:re|er)s|square met(?:re|er)s|square units|squares|cm squared|m squared|square cm|square m|sq cm|sq m|'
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

MEAS_RE = {'mL': r'ml|millilit(?:re|er)s?', 'L': r'l|lit(?:re|er)s?', 'g': r'g|grams?', 'kg': r'kg|kilograms?'}
def parse_meas(s, u):
    """A typed capacity or mass in the small unit (mL or g): "1 kg 500 g", "1 1/2 kg", "1.5 kg", "1500 g", "1500" (in u)."""
    t = str(s).replace(TS, '').strip().lower(); su, k_ = TO_SMALL[u]; bu = BIG_OF[su]
    big, small = MEAS_RE[bu], MEAS_RE[su]
    m_ = re.fullmatch(rf'(\d+)\s*(?:{big})\s+(\d+)\s*(?:{small})', t)
    if m_: return R(m_.group(1)) * 1000 + R(m_.group(2))
    for uu, kk in ((bu, 1000), (su, 1)):
        m_ = re.fullmatch(rf'(\d+\s+\d+/\d+|\d+/\d+|\.\d+|\d+(?:\.\d+)?)\s*(?:{MEAS_RE[uu]})', t)
        if m_: return parse_any(m_.group(1)) * kk
    return parse_any(t) * k_
def parse_dur(s, u):
    """A typed duration in the unit u: "1 h 40 min", "1 hour and 40 minutes", "100 minutes", "100"."""
    t = str(s).strip().lower(); H, M_, S_ = r'h|hrs?|hours?', r'min|mins|minutes?', r's|secs?|seconds?'
    k_ = {'s': {'s': 1, 'min': 60, 'h': 3600}, 'min': {'min': 1, 'h': 60}, 'h': {'h': 1}}[u]
    m_ = re.fullmatch(rf'(\d+)\s*(?:{H})\s*(?:and\s+)?(\d+)\s*(?:{M_}|m)?', t)
    if m_: return R(int(m_.group(1)) * 60 + int(m_.group(2))) / (60 if u == 'h' else 1) * (60 if u == 's' else 1)
    for uu, rx in (('h', H), ('min', M_), ('s', S_)):
        m_ = re.fullmatch(rf'(\d+)\s*(?:{rx})', t)
        if m_: return R(m_.group(1)) * k_[uu]
    return parse_num(t)
def parse_time(s):
    """A typed clock time: (hour 1-12, minute, am/pm or None), from "8:35 pm", "3:00", "3 o'clock", "half past 7", "a quarter to 9"."""
    t = str(s).strip().lower().replace('’', "'")
    m_ = re.fullmatch(r'(\d{1,2})[:.](\d{2})\s*([ap]m)?', t)
    if m_: return (int(m_.group(1)), int(m_.group(2)), m_.group(3))
    wv = lambda w: int(w) if w.isdigit() else ONES.index(w)
    m_ = re.fullmatch(r"(\w+) o'?clock", t)
    if m_: return (wv(m_.group(1)), 0, None)
    if re.fullmatch(r'\d{1,2}', t): return (int(t), 0, None)   # the bare hour of a whole-hour time
    m_ = re.fullmatch(r'(?:a )?(half|quarter) past (\w+)', t)
    if m_: return (wv(m_.group(2)), 30 if m_.group(1) == 'half' else 15, None)
    m_ = re.fullmatch(r'(?:a )?quarter to (\w+)', t)
    if m_: h_ = wv(m_.group(1)); return ((h_ - 2) % 12 + 1, 45, None)
    raise ValueError(s)
def small_val(e): return R(e['val']) * TO_SMALL[e['u']][1]

def same_value(e, s):
    """Parse a typed answer or alt back and compare it with the computed value."""
    try:
        if e['kind'] == 'word': return s.strip().lower() in [z.lower() for z in [e['val']] + e['accept']]
        if e['kind'] == 'cell': return s.replace(' ', '').upper() == e['val']
        if e['kind'] in ('cap', 'mass'): return parse_meas(s, e['u']) == small_val(e)
        if e['kind'] == 'vol': return parse_num(re.sub(r'\s*(cm³|cm3|cubic cm|cubic centimet(?:re|er)s|cubes)$', '', s.replace(TS, ''))) == R(e['val'])
        if e['kind'] == 'dur': return parse_dur(s, e['u']) == R(e['val'])
        if e['kind'] == 'time': return parse_time(s) == tuple(e['val'])
        if s in e.get('also', ()):
            m_ = re.fullmatch(r'(\w+) and a half', s)   # "4 and a half", "four and a half"
            if m_: return (int(m_.group(1)) if m_.group(1).isdigit() else NUM_WORD.index(m_.group(1))) + R(1, 2) == R(e['val'])
            return parse_any(s) == R(e['val'])
        if e['kind'] == 'frac' and s in e['accept']: return True
        if e['kind'] in ('frac', 'mixed', 'len', 'area'):
            for nn in sorted(e.get('noun') or (), key=len, reverse=True):
                if s.endswith(' ' + nn): s = s[:-len(nn) - 1]; break
            return parse_any(s) == R(e['val'])
        for nn in sorted(e.get('noun') or (), key=len, reverse=True):   # "<answer> <noun>": the question's own noun, then the number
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
def old_qid(q, idq=None): return 's2-' + hash_id('s2|' + (idq or q))

def hint(e): return e.get('h_full') or e['h']
def item(e):
    o = {'s': e['s'], 'q': e['q']}
    if e['kind'] == 'mc': o['mc'] = e['mc']; o['a'] = e['a']
    else: o['a'] = e['a']; o['alts'] = e['alts']
    if e.get('mixed'): o['mixed'] = True
    if e.get('form'): o['form'] = e['form']
    o['h'] = hint(e).replace('\n', '<br>')
    if e['kind'] == 'word': o['kind'] = 'word'; o['accept'] = [e['a']] + e['alts']
    if e['kind'] == 'time': o['kind'] = 'time'
    o['strategy'] = e['strategy']
    if e['fig']: o['fig'] = e['fig']
    return o

# ---- s2-summary-cards: tests/s2-cards.jsonl is the approved text and figures of 74 Summary cards (72 improved, 2 new). A line replaces the
# card() with the same unit and title above; a line with "isNew" is added after the last card of its unit.
def put_cards(path=os.path.join(ROOT, 'tests', 's2-cards.jsonl')):
    lines = [json.loads(l_) for l_ in open(path, encoding='utf-8').read().strip().split('\n')]
    for d in lines:
        cs = UNITS[d['unit'] - 1]['concepts']; at = [i for i, c_ in enumerate(cs) if c_['title'] == d['title']]
        assert len(at) == (0 if d.get('isNew') else 1), ('one card for each line of s2-cards.jsonl', d['unit'], d['title'])
        new = {k_: d[k_] for k_ in ('icon', 'title', 'summary', 'detail', 'figs') if k_ in d}
        if at: cs[at[0]] = new
        else: cs.append(new)
    assert len(lines) == 74 and sum(len(u['concepts']) for u in UNITS) == 89, 's2-cards.jsonl: 74 lines, 89 cards in all'
put_cards()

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
    if f['t'] == 'polygon':
        s = f"regular polygon, {f['regular']} sides" + ('' if f.get('names') else ', no labels') if f.get('regular') else f"polygon {''.join(f.get('names') or [])}, {len(f['pts'])} sides".replace('polygon , ', 'polygon, ')
        if f.get('sym'): s += '; dashed lines ' + ', '.join(f'{a_}–{b_}' for a_, b_ in f['sym']) + ' (v: a vertex, m: the midpoint of a side)'
        return s + nd
    if f['t'] == 'ruler':
        return f"ruler 0 to {f['cm']} cm" + (' with mm marks' if f.get('mm') else '') + '; ' + ', '.join(f"{o_['l']} from {G(R(str(o_['from'])))} to {G(R(str(o_['to'])))} cm" for o_ in f['objs']) + nd
    if f['t'] == 'jug':
        L_ = f.get('unit') == 'L'; v_ = lambda z: (G(R(str(z)) / 1000) + ' L') if L_ else (G(R(str(z))) + ' mL')
        return f"measuring jug to {v_(f['max'])}, numbered every {v_(f['major'])}, marks every {v_(f['minor'])}, water at {v_(f['level'])}" + nd
    if f['t'] == 'dial':
        v_ = lambda z: f"{G(R(str(z)))} {f['unit']}"
        return f"scale dial to {v_(f['max'])}, numbered every {v_(f['major'])}, marks every {v_(f['minor'])}, pointer at {v_(f['val'])}" + nd
    if f['t'] == 'cubes': return 'unit cubes, stack heights (back row first) ' + ' / '.join(', '.join(map(str, r_)) for r_ in f['h']) + nd
    if f['t'] == 'net':
        if f['solid'] == 'pyramid': return 'net of a square pyramid' + nd
        return 'cube net, faces ' + ', '.join(c_[2] for c_ in f['cells'] if len(c_) > 2) + nd
    if f['t'] == 'column': return f"column graph ({f['y']} by {f['x']}, scale in {f['step']}s): " + ', '.join(f'{c_} {v_}' for c_, v_ in zip(f['cats'], f['vals'])) + nd
    if f['t'] == 'picture': return f"picture graph, each circle {f['per']} {f['unit']}: " + ', '.join(f'{c_} {v_}' for c_, v_ in zip(f['cats'], f['vals'])) + nd
    if f['t'] == 'dotplot': return f"dot plot of {f['title']}, {f['from']} to {f['to']}: " + ', '.join(f'{v_} above {k_}' for k_, v_ in f['counts'].items()) + nd
    if f['t'] == 'freqtable': return 'table ' + ' / '.join(f['head']) + ': ' + '; '.join(', '.join(str(c_) for c_ in r_) for r_ in f['rows']) + nd
    if f['t'] == 'twoway': return 'two-way table, rows ' + ', '.join(f['rows']) + '; columns ' + ', '.join(f['cols']) + ': ' + ' / '.join(', '.join(str(c_) for c_ in r_) for r_ in f['cells']) + nd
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
           'L3 keys: ' + ', '.join(f'{L_} {n_}' for L_, n_ in keys.items()) + f' (units 1–8: {kp(1, 8)}; units 9–16: {kp(9, 16)}; units 17–23: {kp(17, 23)}).', '']
    rp = [e for e in BANK if e.get('replaces')]
    if rp:
        md[md.index('## Questions'):md.index('## Questions')] = (['## 3a-3 changes', '',
            f'{len(rp)} questions of units 11 and 14 were replaced by figure questions of the same level (Phase 3a-3: a ruler in unit 11, dashed lines on a',
            'polygon in unit 14). They were on main, but s2 had never been shown to a student, so a new ID loses no progress. Each new question',
            'takes the old one\'s place in its unit; the old ID is gone and no other unit 1–16 question changed (checked against origin/main).', '',
            '| Old → new | Unit | Level | Old question | New question | Answer | Figure |', '|---|---|---|---|---|---|---|']
            + [f"| `{old_qid(e['replaces'])}` → `{qid(e)}` | {e['unit']} | {e['s']} | {esc_md(e['replaces'])} | {esc_md(e['q'])} | "
               + (f"{e['a']}: {esc_md(next(o['text'] for o in e['opts'] if o['why'] is None))}" if e['kind'] == 'mc' else esc_md(e['a'])) + f" | {esc_md(fig_summary(e['fig']))} |" for e in rp] + [''])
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
process.stdout.write(JSON.stringify(qs.map(q=>({typed:A.markAnswer(q.a,q),fig:q.fig?(()=>{try{const s=A.renderFig(q.fig);return{ok:/<svg|<table/.test(s),alt:A.figAlt(q.fig)||''};}catch(e){return{ok:false,alt:String(e)}}})():null}))));"""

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
    elif e['kind'] in ('cap', 'mass'):            # Phase 3a-3: 250 mL, 250ml, 250, 250 millilitres; 250 L is "Check the unit."; 0.25 L where allowed
        v = R(v); u = e['u']; g_ = G(v); ou, k_ = OTHER_UNIT[u]; w_ = MEAS_WORD[u][0 if v == 1 else 1]
        out += [(f'{g_} {u}', True), (f'{g_}{u.lower()}', True), (f'{g_} {u.lower()}', True), (g_, True), (f'{g_} {w_}', True), (f'{G(v + 1)} {u}', False), (f'{g_} {ou}', False)]
        if w_ in US_MEAS: out.append((f'{g_} {US_MEAS[w_]}', True))
        if exact_dec(v * k_): out.append((f'{G(v * k_)} {ou}', not e['only']))
        if v.q in (2, 4): out.append((f'{MX(v)} {u}', True))
        out += [(z, not e['only']) for z in meas_compound(v, u)[:1]]
        out += [(f'{g_} {"cm" if u in ("mL", "L") else "m"}', False)]
    elif e['kind'] == 'vol':                      # 12 cm³, 12 cm3, 12, 12 cubic centimetres, 12 cubes; 12 cm² and 12 cm are "Check the unit."
        v = R(v); g_ = G(v)
        out += [(f'{g_} cm³', True), (f'{g_} cm3', True), (f'{g_}cm3', True), (g_, True), (f'{g_} cubic centimetres', True), (f'{g_} cubic cm', True), (f'{g_} cubes', True),
                (f'{g_} cm²', False), (f'{g_} cm', False), (f'{g_} mL', False), (f'{G(v + 1)} cm³', False)]
    elif e['kind'] == 'dur':                      # 45 min, 45 mins, 45 minutes, 45; 1 h 40 min, 1 hour 40 minutes, 100 minutes; 45 hours and 45 m are wrong
        v = int(v); u = e['u']; ou = {'s': 'minutes', 'min': 'hours', 'h': 'minutes'}[u]
        out += [(f'{v} {DUR_WORD[u][1]}', True), (f'{v} {DUR_AB[u][0]}', True), (f'{v}{DUR_AB[u][0]}', True), (str(v), True), (f'{v} {ou}', False), (f'{v + 1} {DUR_WORD[u][1]}', False)]
        if u == 'min': out += [(f'{v} mins', True), (f'{v} m', False)]
        if u == 'min' and not e['only'] and v >= 60:
            h_, m_ = divmod(v, 60)
            if m_: out += [(f'{h_} h {m_} min', True), (f'{h_} hr {m_} min', True), (f'{h_} {"hour" if h_ == 1 else "hours"} {m_} minutes', True),
                           (f'{h_} h {m_ + 1} min', False), (f'{h_}.{m_}', False)]
        if u == 'min' and e['only'] and v >= 60: h_, m_ = divmod(v, 60); out += [(f'{h_} h {m_} min', False)]
    elif e['kind'] == 'time':                     # 8:35 pm, 8.35 pm, 8:35pm, 20:35; 3:00, 3.00, 3 o'clock, three o'clock, half past 7, a quarter to 9
        h_, m_, ap = v; t_ = time_text(h_, m_, ap); out += [(t_, True), (t_.replace(':', '.'), True), (t_.replace(' ', ''), True), (time_text(h_ % 12 + 1, m_, ap), False)]
        if ap: out += [(f'{h_ % 12 + 12}:{m_:02d}' if ap == 'pm' else f'{h_ % 12:02d}:{m_:02d}', True), (time_text(h_, m_, 'am' if ap == 'pm' else 'pm'), False), (time_text(h_, m_), False)]
        if e['words'] and not ap:
            out += [(z, True) for z in time_words(h_, m_)] + [(z.upper(), True) for z in time_words(h_, m_)[:1]]
            out += [(z.replace("'", '’'), True) for z in time_words(h_, m_) if "'" in z] + [(z.replace("o'clock", 'oclock'), True) for z in time_words(h_, m_) if "'" in z]
            out += [(z, False) for z in time_words(h_ % 12 + 1, m_)[:1]]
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
    typed = [e for e in bank if e['kind'] != 'mc']; mcs = [e for e in bank if e['kind'] == 'mc']; ids = [qid(e) for e in bank]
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
    chk(f'key spread: each of A–E is the key 20 to 36 times across the {len(mcs)} L3 questions of units 1–23 ({", ".join(f"{k_} {v_}" for k_, v_ in keys.items())})',
        len(mcs) == 6 * N_UNITS and all(20 <= v_ <= 36 for v_ in keys.values()), json.dumps(keys))
    old = unit_lines(BASE_S2) if BASE_S2 else {}
    new = unit_lines(content_js(units))
    repl = {old_qid(e['replaces']): qid(e) for e in bank if e.get('replaces')}
    gone = []
    for i_ in range(1, 17):
        if old.get(i_) == new.get(i_): continue
        a_, b_ = json.loads(old[i_]) if i_ in old else None, json.loads(new[i_]) if i_ in new else None
        if not a_ or not b_ or {k_: v_ for k_, v_ in a_.items() if k_ not in ('questionPool', 'concepts')} != {k_: v_ for k_, v_ in b_.items() if k_ not in ('questionPool', 'concepts')} \
                or len(a_['questionPool']) != len(b_['questionPool']):
            gone.append(f'unit {i_}'); continue
        gone += [f'unit {i_} {old_qid(x_["q"], x_.get("idq"))}' for x_, y_ in zip(a_['questionPool'], b_['questionPool'])
                 if x_ != y_ and repl.get(old_qid(x_['q'], x_.get('idq'))) != old_qid(y_['q'], y_.get('idq'))]
    chk(f'units 1–16 unchanged: every question (text, answer, alts, options, key, hint, figure) of units 1–16 is byte-identical to origin/main\'s content/s2.js, but the {len(repl)} replacements listed in "3a-3 changes" (old → new, in the old place)'
        + ('' if BASE_S2 else ' (origin/main has no content/s2.js: skipped)'), not BASE_S2 or (len(old) >= 16 and not gone), f'changed: {gone[:4]}')
    rbad = []
    for e in bank:
        if not e.get('replaces'): continue
        o_ = next((z for z in RETIRED if z['q'] == e['replaces']), None)
        if not o_ or o_['unit'] != e['unit'] or o_['s'] != e['s'] or (o_['kind'] == 'mc') != (e['kind'] == 'mc'): rbad.append(f"{qid(e)} not the same unit and level as the question it replaces")
        if not e['fig'] or e['unit'] not in (11, 14): rbad.append(f"{qid(e)} a replacement without a figure or outside units 11 and 14")
        if old_qid(e['replaces']) in ids or old_qid(e['replaces']) == qid(e): rbad.append(f"{qid(e)} the old ID {old_qid(e['replaces'])} is still here")
    n11, n14 = (sum(1 for e in bank if e.get('replaces') and e['unit'] == u_) for u_ in (11, 14))
    chk(f'replacements (3a-3): {n11} in unit 11 (ruler figures) and {n14} in unit 14 (lines of symmetry on a polygon), each at the level of the question it replaces (L3 still multiple choice), each with its figure; every old ID gone, every new ID new',
        n11 == 3 and n14 == 4 and len(RETIRED) == 7 and not rbad, '; '.join(rbad[:4]))
    chk('every question has a hint; every multiple-choice hint names the right option and says why', all(str(e['h']).strip() for e in bank)
        and all(f"answer is {e['a']}:" in hint(e) for e in mcs), '; '.join(e['q'][:40] for e in bank if not str(e['h']).strip()))
    chk(f'strategy tags: every question has one from the {len(STRATEGIES)} tags of the content map', all(e['strategy'] in STRATEGIES for e in bank),
        '; '.join(f"{qid(e)} {e['strategy']}" for e in bank if e['strategy'] not in STRATEGIES))
    chk('Summary cards: 3 to 5 per unit, each with the idea, a worked example and a common mistake',
        all(3 <= len(u['concepts']) <= 5 and all('<p>' in c_['detail'] and 'class="worked"' in c_['detail'] and re.search(r'class="tip">[^<]{10,}', c_['detail']) for c_ in u['concepts']) for u in units))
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
                if ans and ans.lower() in fig_readings(e['fig']): ans = ''   # a reading of the figure (Phase 3a-3)
                alt_ = re.sub(r'\b(vertex|side) \d+|with \d+ sides', '', g_['fig']['alt'].replace('\u202f', ''))   # Phase 3a-3: a polygon without names calls its corners "vertex 1", "vertex 2"; its number of sides is its shape
                if not g_['fig']['ok']: gbad.append(f"{qid(e)} figure not drawn")
                elif ans and re.search(r'(?<![\w.])' + re.escape(ans) + r'(?![\w/])', alt_, re.I): gbad.append(f"{qid(e)} alt text gives {ans}: {g_['fig']['alt']}")
    chk('figures: every figure is drawn by renderFig, and the answer is not in its alt text (unless it is a reading of the figure: a bar, a table cell, a jug level, a dial reading)', not gbad, '; '.join(gbad[:4]))
    chk('content/s2.js equals the --write output', content_text == content_js(units))
    mm = S2_RE.search(html_text)
    chk('index.html: the s2 version in COURSES = sha256(content/s2.js)[:10]', bool(mm) and mm.group(2) == version_of(content_text), mm.group(2) if mm else 'no s2 entry')
    chk('docs/s2-questions-review.md: the generated part is up to date', MARKER in doc_text and doc_text.split(MARKER, 1)[1] == review_part().split(MARKER, 1)[1])
    return res
FIG_TYPES = {'numberline', 'fraction', 'gridmap', 'angpoint', 'clock', 'polygon', 'squares', 'rectilinear', 'circle',
             'ruler', 'jug', 'dial', 'cubes', 'net', 'column', 'picture', 'dotplot', 'twoway', 'freqtable'}   # Phase 3a-3: the measuring, solid and data types
def fig_readings(f):
    """What a data or measuring figure shows as data: a bar's or a row's value and its name, a number on a dot plot's line
    and the dots above it, a table cell, a jug's level, a dial's reading, the end of an object that starts at 0. A question
    that asks for one of them reads it from the figure, so it is in the alt text (docs/figures-2b4.md 1: readings are data)."""
    t = f['t']; out = []
    if t in ('column', 'picture'): out += [G(v_) for v_ in f['vals']] + list(f['cats'])
    if t == 'dotplot': out += [str(k_) for k_ in f['counts']] + [str(v_) for v_ in f['counts'].values()]
    if t == 'freqtable': out += [str(c_) for r_ in f['rows'] for c_ in r_]
    if t == 'twoway': out += [str(c_) for r_ in f['cells'] for c_ in r_] + list(f['rows']) + list(f['cols'])
    if t == 'jug': lv = R(str(f['level'])); out.append(G(lv / 1000) if f.get('unit') == 'L' else G(lv))
    if t == 'dial': out.append(G(R(str(f['val']))))
    if t == 'ruler': out += [G(R(str(o_['to']))) for o_ in f['objs'] if o_['from'] == 0]
    return [z.lower() for z in out]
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
        return re.sub(r'\s*(cm²|m²|cm³|cm|mm|m|mL|L|kg|g)$', '', t_.lstrip('$'))
    v = e['val']
    if e['kind'] in ('word', 'cell'): return str(v)
    if e['kind'] == 'frac': return F(v)
    if e['kind'] == 'mixed': return MX(v)
    if e['kind'] == 'time': return time_text(v[0], v[1])
    return G(R(v))
def unit_lines(text):
    """content/s2.js: {unit id: its line}."""
    return {int(m_.group(1)): m_.group(0).rstrip(',') for m_ in re.finditer(r'^    \{"id":(\d+),.*$', text, re.M)}   # the last unit has no comma
try: BASE_S2 = subprocess.run(['git', 'show', 'origin/main:content/s2.js'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout or ''
except Exception: BASE_S2 = ''
COMMON_WORDS = {'Angles', 'Can', 'Could', 'Do', 'Does', 'Flips', 'Follow', 'Give', 'It', 'On', 'Only', 'Posts', 'Rectangle', 'Shapes', 'They', 'When',
                'You', 'Make', 'Start', 'For', 'He', 'She', 'Who', 'What', 'Write', 'Which', 'How', 'Use', 'Put', 'In', 'Is', 'Each', 'The', 'Ten', 'Four', 'Three', 'Two', 'One', 'Five', 'Six', 'Seven',
                'Eight', 'Nine', 'Then', 'Point', 'Saturday', 'Sunday', 'Monday', 'Tuesday', 'Together', 'Shape', 'Cinema', 'At', 'Pens', 'Eggs',
                'Muffins', 'Apples', 'Stickers', 'There', 'If', 'Every', 'All', 'My', 'Its', 'Mei', 'Jun', 'Max', 'Lucas', 'Leo', 'Count', 'Ten',
                # Phase 3a-3
                'About', 'An', 'Another', 'Football', 'Friday', 'Look', 'Lunch', 'Rhombus', 'Swimming', 'This', 'Wednesday'}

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
    def unit14_changed(B, U): e = next(z for z in B if z['unit'] == 14 and z['s'] == 'L1' and not z.get('replaces')); e['q'] = e['q'].replace('?', ' exactly?')
    def unlisted(B, U): e = next(z for z in B if z.get('replaces')); e['replaces'] = None
    def keys_crowded(B, U):
        for e in B:
            if e['kind'] == 'mc' and e['unit'] >= 17 and e['a'] != 'E':
                k_ = 'ABCDE'.index(e['a']); e['opts'][4], e['opts'][k_] = e['opts'][k_], e['opts'][4]; e['mc'] = [o['text'] for o in e['opts']]; e['a'] = 'E'
                e['h_full'] = e['h'] + f".\nSo the answer is E: {e['opts'][4]['text']}."

    def drawn_answer(B, U): e = next(z for z in B if z['fig'] and z['fig']['t'] == 'numberline' and z['fig'].get('ask') and z['unit'] > 8); e['fig'] = dict(e['fig'], every=1); e['fig'].pop('ask')   # every tick numbered, no '?': the answer is printed
    names = [r_[0] for r_ in results]
    pick = lambda pre_: next(n_ for n_ in names if n_.startswith(pre_))
    FAULTS = [('a wrong answer', wrong_answer, pick('sympy:')), ('a missing hint', missing_hint, pick('every question has a hint')),
              ('a wrong level count', level_count, pick('counts:')), ('a wrong multiple-choice key', wrong_key, pick('multiple choice:')),
              ('a stale version', stale_version, pick('index.html: the s2 version')), ('two equal options', equal_options, pick('multiple choice:')),
              ('every key moved to A', key_spread, pick('key spread')), ('a 4-digit number without its thin space', ungrouped, pick('numbers:')),
              ('a changed hint in unit 2', unit1_changed, pick('units 1–16 unchanged')), ('the answer printed on a number line', drawn_answer, pick('figures: existing types')),
              ('a changed unit 14 question not listed as a replacement', unit14_changed, pick('units 1–16 unchanged')),
              ('a replacement without its "replaces" entry', unlisted, pick('replacements (3a-3)')),
              ('every unit 17–23 key moved to E', keys_crowded, pick('key spread'))]
    fres = []
    for name, mut, expect in FAULTS:
        got = faulty(mut); stem = expect.split(' (')[0]
        okv = [v_ for k_, v_ in got.items() if k_.split(' (')[0] == stem] == [False]
        fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught ("{expect[:70]}" fails)')
    passed = sum(1 for r_ in results if r_[1]) + sum(fres); total = len(results) + len(fres)
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
