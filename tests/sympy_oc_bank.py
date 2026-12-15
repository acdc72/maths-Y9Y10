"""OC-style question bank, batches 1, 2 and 3 (Phases 4b-1, 4b-2, 4b-3): the only source of content/oc.js (docs/oc-questions-review.md).

The bank is used ONLY by the OC mock test of the Years 5-6 course (s3, docs/mock-test-4a.md): it is not a course (no
picker entry, no home page, no Practice, no Review mistakes, no daily goal, no gallery). index.html loads content/oc.js
only when an OC mock paper is built or reviewed. Every question is our own (level: OC Mathematical Reasoning, Stage 2-3
content, no calculator, no Stage 4 content); every question is multiple choice with 5 options, each wrong option from a
real mistake (its "why" note, shown only in docs/oc-questions-review.md).

Each batch: 50 questions. Strands: Number and algebra 25, Measurement and space 17, Statistics and probability 8. Types
(word, pattern, spatial, data) at least 8 each; at most 8 questions of one topic in a batch, at most 20 in the bank; each
key letter 8-12 times in each batch (the keys of a batch are placed on their own, so a later batch never moves an
earlier key). Batch 1: at least 8 topics. Batch 2: at least 4 topics batch 1 does not have; batch 3: at least 3 topics
batches 1-2 do not have. A question of a later batch in a topic an earlier batch has carries a "differs from batch 1
(batches 1 and 2) because ..." note (review doc only), and no later question is an earlier one with only the numbers or
names changed (a word-overlap check, and the review). Chance is one-step only (Stage 3). The base ref's batches
(OC_BASE_REF, default origin/main) stay byte-identical: they are the first lines of content/oc.js. The mock test
uses the topic as the "unit" (unit cap, no two neighbours of one topic).

Every answer is computed here (sympy Rational, exact integer code for counting and puzzles, a cube-folding routine for
nets, a model check for the "must be true" question); every option is a value, and the right option is the one whose
value equals the computed answer. The helpers come from tests/sympy_s2_bank.py, tests/sympy_s3_bank.py (strategy tags,
figure summaries, place_keys) and tests/sympy_s4_bank.py (hash_id, version_of); those scripts and content/s2.js,
content/s3.js, content/s4.js are unchanged.

Usage (from the repo root or tests/):
  python tests/sympy_oc_bank.py            check everything; content/oc.js, the oc version in index.html and the
                                           generated part of docs/oc-questions-review.md must be up to date
  python tests/sympy_oc_bank.py --write    write content/oc.js, the oc version in index.html and the review doc
Deliberate faults (always run in check mode): a wrong key, two options of equal value ("0.5" and "1/2"), a wrong option
equal to the answer, a missing why note, a bad key spread, a wrong strand count, a topic with 9 questions, too few of a
type, an unknown figure type, a Stage 4 sign (a negative number), a hint without "So the answer is", an unknown strategy,
a name not on the made-up list, an option that is a bare letter, a stale version, a stale content file, a changed batch-1
question, a topic over the bank's topic cap, a missing "differs" note and a near-duplicate of a batch-1 question.
"""
import copy, itertools, json, os, re, subprocess, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sympy import Rational, ilcm
from sympy_s4_bank import hash_id, version_of                                 # shared s4 helpers (unchanged)
import sympy_s2_bank as S2                                                    # shared s2 helpers (unchanged)
import sympy_s3_bank as S3                                                    # strategy tags, figure summaries (unchanged)
from sympy_s2_bank import G, M, F, TS, SQ, COL, PIC, DOT, TAB, TW, CUBES, place_keys, esc_md, parse_num
R = Rational

ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 'oc.js')
DOC = os.path.join(ROOT, 'docs', 'oc-questions-review.md')

STRANDS = {'Number and algebra': 25, 'Measurement and space': 17, 'Statistics and probability': 8}
TYPES = ('word', 'pattern', 'spatial', 'data'); TYPE_MIN = 8
TOPIC_MIN, TOPIC_MAX = 8, 8           # batch 1: at least 8 topics; at most 8 questions of one topic in a batch
BANK_TOPIC_MAX = 20                   # at most 20 questions of one topic in the whole bank (14 until Phase 4b-3)
NEW_TOPIC_MIN = {2: 4, 3: 3}          # batch 2: at least 4 topics batch 1 does not have; batch 3: at least 3 new topics
BATCHES = (1, 2, 3)
KEY_RANGE = (8, 12)                   # each letter the key 8-12 times over the 50 of a batch
N_Q = 50                              # questions in a batch
# Strategy tags: the s3 list; a new tag only where none fits (listed in docs/oc-questions-review.md)
NEW_TAGS = ['Think of the worst case']
STRATEGIES = S3.STRATEGIES + NEW_TAGS
# Existing figure types only (no new figure engine)
FIG_TYPES = {'squares', 'cubes', 'net', 'column', 'picture', 'dotplot', 'freqtable', 'twoway', 'venn', 'sector', 'polygon', 'numberline',
             'gridmap', 'clock', 'fraction', 'angpoint', 'rectilinear', 'ruler', 'jug', 'dial', 'timeline', 'line', 'grid'}
NAMES = S3.NAMES
COMMON = {'After', 'April', 'At', 'Do', 'Each', 'Every', 'Four', 'Give', 'He', 'Her', 'How', 'In', 'Its', 'Juice', 'Lights', 'Machine', 'March', 'May', 'No', 'On',
          'She', 'Some', 'Squares', 'The', 'Then', 'They', 'This', 'Three', 'Tickets', 'To', 'Tuesday', 'Wharf', 'What', 'Which', 'Working', 'Yes',
          'About', 'All', 'Angle', 'Apples', 'Flour', 'For', 'Friday', 'It', 'Monday', 'Netball', 'Now', 'Of', 'One', 'Park', 'Road', 'School', 'Soccer', 'Step',
          'Swimming', 'Tennis', 'There', 'Thursday', 'Tins', 'When', 'An', 'And', 'Fiction', 'Five', 'From', 'Fuel', 'Home', 'Odd', 'Row', 'Two', 'Using', 'Who', 'Without'}   # batch 2   # capitalised words that are not names

BANK = []
BATCH = 1
def OC(strand, topic, typ, q, val, options, h, strat, fmt='num', fig=None, note=None, replaces=None):
    """One OC question. options: [(value, why)] with why None for the right one (numeric: listed smallest or largest
    first); text options (text, value, why) keep their order, with the right one moved to the letter place_keys gives."""
    opts = []
    for o in options:
        if len(o) == 3: opts.append(dict(text=o[0], v=o[1], why=o[2]))
        else: opts.append(dict(text=S3.opt_text(o[0], fmt), v=o[0], why=o[1]))
    e = dict(unit=0, s='L3', strand=strand, topic=topic, type=typ, q=q, val=val, kind='mc', h=h, strategy=strat, fig=fig, accept=[], wrong=[],
             opts=opts, fmt=fmt, numeric=all(len(o) == 2 and not isinstance(o[0], (str, bool, tuple)) for o in options), batch=BATCH, note=note, replaces=replaces)
    BANK.append(e)

# ---------------------------------------------------------------- helpers: clock times, cube nets, squares, counting
def hm(h_, m_=0): return h_ * 60 + m_
def t12(mins):
    mins = int(mins)
    h_, m_ = divmod(mins % 1440, 60); return f"{(h_ - 1) % 12 + 1}:{m_:02d} {'am' if h_ < 12 else 'pm'}"
def t24(mins):
    mins = int(mins)
    h_, m_ = divmod(mins % 1440, 60); return f'{h_:02d}:{m_:02d}'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

def fold(cells):
    """Fold a cube net. cells: [(row, col, label)]. Returns {label: outward normal} (6 different normals) or None.
    Each face carries a frame (n, u, v): its normal and the 3D directions of the net's +col and +row; crossing an edge
    to the right turns n into u (and u into -n), down turns n into v (and v into -n), left and up the other way."""
    at = {(r_, c_): l_ for r_, c_, l_ in cells}; start = (cells[0][0], cells[0][1])
    neg = lambda a: tuple(-x for x in a)
    frame = {start: ((0, 0, -1), (1, 0, 0), (0, 1, 0))}; todo = [start]
    while todo:
        p = todo.pop(); n, u, v = frame[p]
        for (dr, dc), nf in (((0, 1), lambda n, u, v: (u, neg(n), v)), ((0, -1), lambda n, u, v: (neg(u), n, v)),
                             ((1, 0), lambda n, u, v: (v, u, neg(n))), ((-1, 0), lambda n, u, v: (neg(v), u, n))):
            q = (p[0] + dr, p[1] + dc)
            if q in at and q not in frame: frame[q] = nf(n, u, v); todo.append(q)
    if len(frame) != 6: return None
    normals = {at[p]: f[0] for p, f in frame.items()}
    return normals if len(set(normals.values())) == 6 else None
def opposite(cells, l_):
    nm = fold(cells); return next(k for k, v in nm.items() if v == tuple(-x for x in nm[l_]))
# the folding routine on known nets: the cross (a row of 4, one square above and one below) and a 2 by 3 block (not a net)
_CROSS = [(0, 1, 'a'), (1, 0, 'b'), (1, 1, 'c'), (1, 2, 'd'), (1, 3, 'e'), (2, 1, 'f')]
assert opposite(_CROSS, 'b') == 'd' and opposite(_CROSS, 'c') == 'e' and opposite(_CROSS, 'a') == 'f'
assert fold([(r_, c_, str(r_ * 3 + c_)) for r_ in range(2) for c_ in range(3)]) is None
def NET(cells): return {'t': 'net', 'need': 'R', 'solid': 'cube', 'cols': [1, 1, 1, 1], 'rows': [1, 1, 1], 'cells': [[r_, c_, l_] for r_, c_, l_ in cells]}

def sq_cells(rows): return {(r_, c_) for r_, row in enumerate(rows) for c_, ch in enumerate(row) if ch == '#'}
def perimeter_edges(cells): return sum(1 for (r_, c_) in cells for d in ((0, 1), (0, -1), (1, 0), (-1, 0)) if (r_ + d[0], c_ + d[1]) not in cells)
def rectangles(w, h_, cells):
    """Every rectangle (any size, squares included) made of whole cells, all of them in cells."""
    out = []
    for r0, r1 in itertools.combinations_with_replacement(range(h_), 2):
        for c0, c1 in itertools.combinations_with_replacement(range(w), 2):
            if all((r_, c_) in cells for r_ in range(r0, r1 + 1) for c_ in range(c0, c1 + 1)): out.append((r0, r1, c0, c1))
    return out
def cube_count(h_): return sum(sum(r_) for r_ in h_)

# ============================================================================ Number and algebra (25)
NA = 'Number and algebra'
# ---- Money and shopping (word, 6)
T = 'Money and shopping'
single, pack, pack_n, need = 3, 10, 4, 11
plans = {(p_, need - p_ * pack_n if need > p_ * pack_n else 0): p_ * pack + max(need - p_ * pack_n, 0) * single for p_ in range((need + pack_n - 1) // pack_n + 1)}
best = min(plans.values())
OC(NA, T, 'word', f'A café sells muffins for ${single} each, or in packs of {pack_n} for ${pack}. Ella needs at least {need} muffins. What is the least amount she can pay?',
   best, [(best, None), (3 * pack, 'bought 3 packs (12 muffins) without checking a mix of packs and single muffins'), (need * single, 'bought every muffin on its own'),
          (R(need * pack, pack_n), 'used the pack price for every muffin ($2.50 each), but muffins are sold only one at a time or in packs of 4'),
          (2 * pack + 2 * single, 'bought only 10 muffins (2 packs and 2 single muffins)')],
   f'Try each number of packs.\n0 packs: 11 × $3 = $33.\n1 pack: $10 + 7 × $3 = $31.\n2 packs: $20 + 3 × $3 = $29.\n3 packs: $30 (12 muffins).\nThe least is ${best}', 'List systematically', fmt='money')

left, lunch = 9, 6; start_ = (left + lunch) * 2
OC(NA, T, 'word', f'Kai spent half of his money on a book. Then he spent ${lunch} on lunch. He had ${left} left. How much money did Kai have at the start?',
   start_, [(start_, None), (left * 2 + lunch, 'undid the steps in the wrong order: doubled $9 first, then added $6'), (left + lunch, 'added the $6 back but forgot to double'),
            (left * 2, 'doubled the $9 and forgot the $6 lunch'), ((left + lunch) * 4, 'doubled twice, once for each step')],
   f'Work backwards from the end.\nBefore lunch he had ${left} + ${lunch} = ${left + lunch}.\nThat was half of his money, so at the start he had 2 × ${left + lunch} = ${start_}', 'Working backwards', fmt='money')

price, paid = R(735, 100), 10; change = paid - price
COINS = [200, 100, 50, 20, 10, 5]
def fewest(cents):
    n = 0
    for c_ in COINS: n += cents // c_; cents %= c_
    return n
nc = fewest(int(change * 100))
OC(NA, T, 'word', f'Mia buys a sandwich for {M(price)} and pays with a $10 note. Her change is given with the fewest possible coins (5c, 10c, 20c, 50c, $1 and $2 coins). How many coins does she get?',
   nc, [(nc, None), (nc - 1, 'forgot the 5c coin'), (fewest(365), 'worked out the change as $3.65 (took 7 from 10 as 3 but did not take the cents from the dollar)'),
        (fewest(735), 'counted the coins that make $7.35, the price, not the change'), (2, 'counted the dollars as one coin and the cents as one coin')],
   f'Change: $10 − {M(price)} = {M(change)}.\n{M(change)} = $2 + 50c + 10c + 5c.\nThat is {nc} coins', 'Work step by step')

b_l, b_p, c_ml, c_p, need_l = 2, R(360, 100), 500, R(120, 100), 4
bottles = need_l // b_l * b_p; cartons = need_l * 1000 // c_ml * c_p; save = cartons - bottles
OC(NA, T, 'word', f'Juice is sold in {b_l} L bottles for {M(b_p)} each, or in {c_ml} mL cartons for {M(c_p)} each. Leo needs {need_l} L of juice. How much does he save if he buys only bottles instead of only cartons?',
   save, [(save, None), (need_l * c_p, 'used 4 cartons (as if a carton held 1 L) and gave their cost'), (bottles, 'gave the cost of the bottles'), (cartons, 'gave the cost of the cartons'),
          (bottles + cartons, 'added the two costs instead of finding the difference')],
   f'Bottles: {need_l} L ÷ {b_l} L = {need_l // b_l} bottles, {need_l // b_l} × {M(b_p)} = {M(bottles)}.\nCartons: {need_l} L = {need_l * 1000} mL, {need_l * 1000} ÷ {c_ml} = {need_l * 1000 // c_ml} cartons, '
   f'{need_l * 1000 // c_ml} × {M(c_p)} = {M(cartons)}.\nSaving: {M(cartons)} − {M(bottles)} = {M(save)}', 'Unit rate', fmt='money')

tot, more = 45, 9; ben = R(tot - more, 2)
OC(NA, T, 'word', f'Ruby and Sam share ${tot}. Ruby gets ${more} more than Sam. How much does Sam get?',
   ben, [(ben, None), (ben + more, "gave Ruby's share"), (R(tot, 2), 'halved $45 and ignored the $9'), (tot - more, 'took $9 from $45 and stopped'),
         (R(tot, 2) + more, "added $9 to half of $45 (Ruby's share if she got $9 more than half)")],
   f'Take away the extra ${more} that only Ruby gets: ${tot} − ${more} = ${tot - more}.\nThe rest is shared equally: ${tot - more} ÷ 2 = {M(ben)} each.\nSam gets {M(ben)} (Ruby gets {M(ben + more)})', 'Bar model', fmt='money')

ad, ch_, people, paid_ = 12, 7, 9, 83
sol = [(a_, people - a_) for a_ in range(people + 1) if a_ * ad + (people - a_) * ch_ == paid_]; assert len(sol) == 1
adults, kids = sol[0]
OC(NA, T, 'word', f'Tickets to a show cost ${ad} for an adult and ${ch_} for a child. A group of {people} people paid ${paid_} altogether. How many children were in the group?',
   kids, [(kids, None), (adults, 'gave the number of adults'), (paid_ // ch_, 'divided $83 by $7 and dropped the remainder'),
          (people - round(R(paid_ - people * ch_, ad)), 'shared the extra $20 out in $12 lots (about 2 adults) instead of $5 lots'),
          (people - paid_ // ad, 'divided $83 by $12 (about 6 adults) and took that from 9')],
   f'If all {people} were children: {people} × ${ch_} = ${people * ch_}.\nThe group paid ${paid_ - people * ch_} more.\nEach adult costs ${ad - ch_} more than a child: ${paid_ - people * ch_} ÷ ${ad - ch_} = {adults} adults.\n'
   f'Children: {people} − {adults} = {kids}.\nCheck: {adults} × ${ad} + {kids} × ${ch_} = ${adults * ad} + ${kids * ch_} = ${paid_}', 'Guess and check')

# ---- Rates and sharing (word, 6)
T = 'Rates and sharing'
taps, mins, taps2 = 3, 12, 4; t2 = R(taps * mins, taps2)
OC(NA, T, 'word', f'{taps} taps, all running at the same speed, fill a tank in {mins} minutes. How long would {taps2} of these taps take to fill the same tank?',
   t2, [(t2, None), (R(mins, taps) * taps2, 'thought more taps take longer (12 ÷ 3 × 4)'), (mins + 1, 'added 1 minute for the extra tap'),
        (mins - 1, 'took off 1 minute for the extra tap'), (taps * mins, 'gave the time one tap would take')],
   f'One tap alone would take {taps} × {mins} = {taps * mins} minutes.\n{taps2} taps share the work: {taps * mins} ÷ {taps2} = {G(t2)} minutes', 'Find the rate', fmt='min')

m1, s1, m2, s2, run = 45, 5, 60, 4, 8; r1, r2 = R(m1, s1), R(m2, s2); both = (r1 + r2) * run
OC(NA, T, 'word', f'Machine A fills {m1} bottles in {s1} minutes. Machine B fills {m2} bottles in {s2} minutes. Working together, how many bottles do they fill in {run} minutes?',
   both, [(both, None), (m1 + m2, 'added 45 and 60 and stopped'), ((m1 + m2) * run, 'added 45 and 60, then multiplied by 8'),
          (r2 * run, 'gave only machine B\'s bottles'), (r1 * run, 'gave only machine A\'s bottles')],
   f'Machine A: {m1} ÷ {s1} = {G(r1)} bottles a minute.\nMachine B: {m2} ÷ {s2} = {G(r2)} bottles a minute.\nTogether: {G(r1)} + {G(r2)} = {G(r1 + r2)} bottles a minute.\n{run} minutes: {run} × {G(r1 + r2)} = {G(both)}', 'Unit rate')

fl, mi, cups = 2, 3, 15; milk = R(cups * mi, fl + mi)
OC(NA, T, 'word', f'A pancake recipe uses {fl} cups of flour for every {mi} cups of milk. Zara uses {cups} cups of flour and milk altogether. How many cups of milk does she use?',
   milk, [(milk, None), (cups - milk, 'gave the cups of flour'), (R(cups, mi) * fl, 'found 2 out of every 3 cups (15 ÷ 3 × 2)'), (R(cups, mi), 'divided 15 by 3'),
          (R(cups, 2), 'shared 15 equally between flour and milk')],
   f'Each batch is {fl} + {mi} = {fl + mi} cups.\n{cups} ÷ {fl + mi} = {cups // (fl + mi)} batches.\nMilk: {cups // (fl + mi)} × {mi} = {G(milk)} cups', 'Bar model')

ta, tb = 6, 3; tog = R(1) / (R(1, ta) + R(1, tb))
OC(NA, T, 'word', f'Omar can paint a fence on his own in {ta} hours. Lily can paint the same fence on her own in {tb} hours. How long will it take them to paint the fence together?',
   tog, [(tog, None), (R(ta + tb, 2), 'took the middle of 6 and 3 hours'), (ta + tb, 'added the two times'), (tb, 'gave Lily\'s time on her own'),
         (ta, "gave Omar's time on his own")],
   f'In {ta} hours Omar paints 1 fence and Lily paints {ta // tb} fences: {1 + ta // tb} fences in {ta} hours.\nSo 1 fence takes {ta} ÷ {1 + ta // tb} = {G(tog)} hours', 'Find the rate', fmt='h')

lp, ls, pp, ps, gap = 5, 2, 8, 6, 12; weeks = R(gap, (lp - ls) - (pp - ps))
OC(NA, T, 'word', f'Each week Leo gets ${lp} and spends ${ls}. Each week Priya gets ${pp} and spends ${ps}. They both start with no money. After how many weeks will Leo have saved ${gap} more than Priya?',
   weeks, [(weeks, None), (R(gap, lp - ls), "used only Leo's saving of $3 a week"), (R(gap, pp - ps), "used only Priya's saving of $2 a week"),
           (R(gap, ps - ls), 'used the difference in spending ($6 − $2 = $4)'), (gap * (lp - ls), "multiplied 12 by Leo's $3 a week")],
   f'Leo saves ${lp} − ${ls} = ${lp - ls} a week. Priya saves ${pp} − ${ps} = ${pp - ps} a week.\nLeo gets ${(lp - ls) - (pp - ps)} further ahead every week.\n${gap} ÷ ${(lp - ls) - (pp - ps)} = {G(weeks)} weeks', 'Spot the structure')

gift = 54; s4_, s5_ = R(gift, 4), R(gift, 5); less = s4_ - s5_
OC(NA, T, 'word', f'Four friends share the cost of a ${gift} present equally. Then a fifth friend joins, and the five share the cost equally. How much less does each of the first four friends pay now?',
   less, [(less, None), (s5_, 'gave the new share'), (s4_, 'gave the old share'), (R(33, 10), 'took the smaller digit from the larger in 13.50 − 10.80 (8 − 5 instead of borrowing)'),
          (R(gift, 9), 'shared $54 among 9 friends (4 + 5)')],
   f'Four friends: ${gift} ÷ 4 = {M(s4_)} each.\nFive friends: ${gift} ÷ 5 = {M(s5_)} each.\n{M(s4_)} − {M(s5_)} = {M(less)}', 'Work step by step', fmt='money')

# ---- Number patterns (pattern, 7)
T = 'Number patterns'
a0, d, n = 4, 3, 20; tn = a0 + (n - 1) * d
OC(NA, T, 'pattern', f'The pattern {a0}, {a0 + d}, {a0 + 2 * d}, {a0 + 3 * d}, … goes on in the same way. What is the {n}th number?',
   tn, [(tn, None), (a0 + n * d, 'added 3 twenty times (one step too many)'), (n * d, 'multiplied 20 by 3 and forgot the start'), (a0 + (n - 2) * d, 'added 3 only 18 times'),
        (a0 + (n + 1) * d, 'added 3 twenty-one times')],
   f'From the 1st number to the {n}th there are {n - 1} steps of {d}.\n{a0} + {n - 1} × {d} = {a0} + {(n - 1) * d} = {tn}', 'Spot the structure')

seq = [3]
while len(seq) < 8: seq.append(seq[-1] * 2 - 1)
OC(NA, T, 'pattern', f'In this pattern each number is double the one before, take away 1: {seq[0]}, {seq[1]}, {seq[2]}, {seq[3]}, … What is the 7th number?',
   seq[6], [(seq[6], None), (seq[5], 'gave the 6th number'), (seq[7], 'gave the 8th number'), (seq[5] * 2 - 2, 'doubled 64 instead of 65 at the last step'),
            (seq[3] + 3 * 8, 'kept adding 8, the last gap shown')],
   'Keep going: ' + ', '.join(str(x) for x in seq[:7]) + f'.\nThe 7th number is {seq[6]}', 'Work step by step')

sticks = 76; sq_n = R(sticks - 1, 3)
OC(NA, T, 'pattern', f'Squares are made in a row from matchsticks. 1 square uses 4 sticks, 2 squares use 7 sticks and 3 squares use 10 sticks. How many squares are in a row made from {sticks} sticks?',
   sq_n, [(sq_n, None), (sticks // 4, 'used 4 sticks for every square, as if the squares were apart'), (R(sticks - 4, 3), 'took the first square\'s 4 sticks away, divided by 3 and forgot to count the first square'),
          (sticks // 2, 'divided 76 by 2'), (sq_n + 1, 'counted the first square twice')],
   f'The first square uses 4 sticks; each new square adds 3.\n{sticks} − 4 = {sticks - 4} sticks, {sticks - 4} ÷ 3 = {(sticks - 4) // 3} more squares.\n1 + {(sticks - 4) // 3} = {G(sq_n)} squares', 'Draw a diagram')

fib = [1, 1]
while len(fib) < 15: fib.append(fib[-1] + fib[-2])
ev = sum(1 for x in fib if x % 2 == 0)
OC(NA, T, 'pattern', 'A pattern starts 1, 1, 2, 3, 5, 8, … Each number is the sum of the two before it. How many of the first 15 numbers are even?',
   ev, [(ev, None), (7, 'thought every second number is even'), (ev - 1, 'stopped at the 12th number'), (10, 'thought 2 of every 3 numbers are even'),
        (3, 'counted only the even numbers up to 34 (2, 8 and 34)')],
   'Odd + odd = even, odd + even = odd, even + odd = odd: the pattern goes odd, odd, even, odd, odd, even, …\nEvery 3rd number is even: the 3rd, 6th, 9th, 12th and 15th.\n'
   f'(They are {", ".join(str(x) for x in fib if x % 2 == 0)}.) That is {ev} numbers', 'Spot the structure')

res_, k_m, k_s = 15, 4, 6; mei = R(res_ * 2 + k_s, k_m)
OC(NA, T, 'pattern', f'Mei thinks of a number. She multiplies it by {k_m}, takes away {k_s}, then halves the result. She gets {res_}. What number did Mei think of?',
   mei, [(mei, None), (R(res_ * k_m - k_s, 2), 'did the steps forwards on 15 instead of undoing them'), (res_ * 2 + k_s, 'stopped before dividing by 4'),
         (res_ + k_s, 'added the 6 back to 15 and forgot the other two steps'), (res_ * 2, 'doubled 15 and stopped')],
   f'Undo each step, last step first.\nUndo the halving: {res_} × 2 = {res_ * 2}.\nUndo taking away {k_s}: {res_ * 2} + {k_s} = {res_ * 2 + k_s}.\nUndo multiplying by {k_m}: {res_ * 2 + k_s} ÷ {k_m} = {G(mei)}', 'Working backwards')

lo_, hi_, top = 3, 5, 20; mid = R(top - lo_ - hi_, 2)
assert (lo_ + mid) + (mid + hi_) == top
OC(NA, T, 'pattern', f'In a number pyramid, each block holds the sum of the two blocks under it. The bottom row is {lo_}, ?, {hi_}. The middle row has two blocks and the top block is {top}. What number is in the place of the "?"?',
   mid, [(mid, None), (top - lo_ - hi_, 'took 3 and 5 from 20, forgetting the middle number is used twice'), (R(top, 2), 'halved the top number'),
         (R(top - lo_ - hi_, 3), 'took 3 and 5 from 20 and divided by 3'), (lo_ + hi_, 'added the two bottom numbers')],
   f'The middle row is {lo_} + ? and ? + {hi_}.\nThe top is ({lo_} + ?) + (? + {hi_}) = {lo_ + hi_} + two lots of ?.\nSo two lots of ? = {top} − {lo_ + hi_} = {top - lo_ - hi_}, and ? = {G(mid)}.\n'
   f'Check: {lo_ + mid} + {mid + hi_} = {top}', 'Guess and check')

cyc = ['red', 'green', 'blue', 'blue', 'yellow', 'white']; nth = 83
col = cyc[(nth - 1) % len(cyc)]; r_ = nth % len(cyc)
OC(NA, T, 'pattern', f'Lights flash in this order, over and over: {", ".join(cyc)}, {cyc[0]}, {cyc[1]}, … What colour is the {nth}rd light?',
   col, [(col, col, None), ('white', 'white', 'counted one light too many'), ('blue', 'blue', 'counted one light too few (or used a pattern of 5, one for each colour)'),
         ('red', 'red', 'thought the 83rd light starts the pattern again'), ('green', 'green', 'worked out 80 ÷ 6 (remainder 2) and dropped the 3 of 83')],
   f'The pattern is {len(cyc)} lights long.\n{nth} = {nth // len(cyc)} × {len(cyc)} + {r_}, so after {nth // len(cyc)} full patterns the {nth}rd light is light number {r_} of the pattern.\nLight {r_} is {col}', 'Think about the remainder')

# ---- Number puzzles (pattern, 6)
T = 'Number puzzles'
upto, dig = 60, '4'; n4 = sum(str(x).count(dig) for x in range(1, upto + 1))
OC(NA, T, 'pattern', f'Ruby writes all the whole numbers from 1 to {upto}. How many times does she write the digit {dig}?',
   n4, [(n4, None), (n4 - 1, 'counted 44 as one 4'), (6, 'counted only the 4s in the ones place'), (10, 'counted only the forties'),
        (11, 'counted the ten forties and the number 4 only')],
   f'Ones place: 4, 14, 24, 34, 44, 54: 6 fours.\nTens place: 40 to 49: 10 fours.\n6 + 10 = {n4} (44 has two 4s and is counted in both)', 'Count systematically')

digs = [h * 100 + t * 10 + o for h in range(1, 10) for t in range(10) for o in range(10) if h == 2 * o and t == o + 3 and h + t + o == 15]; assert len(digs) == 1
num = digs[0]
OC(NA, T, 'pattern', 'A 3-digit number has digits that add up to 15. Its hundreds digit is double its ones digit. Its tens digit is 3 more than its ones digit. What is the number?',
   num, [(num, None), (int(str(num)[::-1]), 'wrote the digits in the wrong order'), (636, 'swapped the tens and ones digits'),
         (852, 'made the hundreds digit 4 times the ones digit'), (241, 'used the hundreds and tens rules with ones digit 1 and did not check that the digits add up to 15')],
   'Try ones digits: the hundreds digit is double it and the tens digit is 3 more.\nOnes 1: 2, 4, 1, sum 7. Ones 2: 4, 5, 2, sum 11. Ones 3: 6, 6, 3, sum 15.\n'
   f'The number is {num}', 'Guess and check')

pairs = [10 * a + b for a in range(1, 10) for b in range(1, 10) if 10 * a + b + 10 * b + a == 121 and a > b]
big = max(pairs)
OC(NA, T, 'pattern', 'Ella writes a 2-digit number. She writes its digits the other way round and adds the two numbers. She gets 121. Her first number is the larger of the two. What is the largest her first number could be?',
   big, [(big, None), (int(str(big)[::-1]), 'gave the smaller number of the pair'), (83, 'found a pair that works (83 + 38) but not the largest'),
         (65, 'found the pair with the closest digits (65 + 56), not the largest'), (60, 'halved 121 and dropped the half')],
   'A 2-digit number and its reverse add up to 11 × (the sum of the two digits).\n121 ÷ 11 = 11, so the digits add up to 11.\n'
   f'The largest first digit is 9: 9 + 2 = 11.\n{big} + {int(str(big)[::-1])} = 121', 'List systematically')

ds = ['2', '5', '7', '0']
n3 = len({p for p in itertools.permutations(ds, 3) if p[0] != '0'})
OC(NA, T, 'pattern', 'How many different 3-digit numbers can be made from the digits 2, 5, 7 and 0, if each digit is used at most once in a number?',
   n3, [(n3, None), (len(list(itertools.permutations(ds, 3))), 'counted numbers that start with 0'), (6, 'used only the digits 2, 5 and 7'),
        (3 * 4 * 4, 'let the digits repeat'), (4 ** 3, 'let the digits repeat and start with 0')],
   'Hundreds digit: 3 choices (not 0).\nTens digit: 3 choices (any of the 3 digits left, 0 included).\nOnes digit: 2 choices.\n'
   f'3 × 3 × 2 = {n3}', 'List systematically')

lcm_ = ilcm(2, 3, 4, 5); smallest = next(x for x in range(2, 1000) if all(x % k == 1 for k in (2, 3, 4, 5)))
assert smallest == lcm_ + 1
OC(NA, T, 'pattern', 'What is the smallest whole number greater than 1 that leaves a remainder of 1 when it is divided by 2, by 3, by 4 and by 5?',
   smallest, [(smallest, None), (2 * 3 * 4 * 5 + 1, 'multiplied 2 × 3 × 4 × 5 instead of finding the lowest common multiple'), (ilcm(2, 3, 5) + 1, 'forgot the 4 (30 + 1)'),
              (ilcm(4, 5) + 1, 'forgot the 3 (20 + 1)'), (lcm_ - 1, 'took 1 away from 60 instead of adding 1')],
   f'The number is 1 more than a number that 2, 3, 4 and 5 all divide into.\nThe lowest common multiple of 2, 3, 4 and 5 is {lcm_}.\n{lcm_} + 1 = {smallest}', 'Lowest common multiple')

total_d = 51; pages = next(p for p in range(1, 100) if sum(len(str(x)) for x in range(1, p + 1)) == total_d)
OC(NA, T, 'pattern', f'The pages of a book are numbered 1, 2, 3, … To number all the pages, {total_d} digits are printed. How many pages does the book have?',
   pages, [(pages, None), (total_d // 2, 'halved 51 as if every page number had 2 digits'), ((total_d - 9) // 2, 'counted only the 2-digit pages'),
           (total_d // 3, 'divided 51 by 3'), (total_d - 9, 'took the 9 one-digit pages from 51 and stopped')],
   f'Pages 1 to 9 use 9 digits.\n{total_d} − 9 = {total_d - 9} digits for 2-digit pages: {total_d - 9} ÷ 2 = {(total_d - 9) // 2} pages (10 to {9 + (total_d - 9) // 2}).\n'
   f'The book has {pages} pages', 'Count systematically')

# ============================================================================ Measurement and space (17)
MS = 'Measurement and space'
# ---- Time problems (word, 4)
T = 'Time problems'
pg_, per, rate_min, st, rd = 12, 20, None, hm(16, 15), 54; dur = R(rd, pg_) * per; fin = st + dur
OC(MS, T, 'word', f'Ben reads {pg_} pages every {per} minutes. He starts reading at {t12(st)} and reads {rd} pages without stopping. At what time does he finish?',
   fin, [(t12(fin), fin, None), (t12(st + 4 * per), st + 4 * per, 'counted only 4 lots of 12 pages and forgot the last 6 pages'),
         ('5:05 pm', hm(17, 5), 'added 90 minutes as if an hour had 100 minutes'), (t12(st + 4 * per + 6), st + 4 * per + 6, 'turned the 6 pages left over into 6 minutes'),
         (t12(st - dur), st - dur, 'went back 90 minutes instead of forward')],
   f'{rd} ÷ {pg_} = {G(R(rd, pg_))} lots of {per} minutes.\n{G(R(rd, pg_))} × {per} = {G(dur)} minutes = 1 hour 30 minutes.\n{t12(st)} + 1 hour 30 minutes = {t12(fin)}', 'Find the rate')

first, every, trip, by_ = hm(7, 10), 25, 40, hm(9)
deps = [first + every * i for i in range(10) if first + every * i < hm(10)]
ok_ = [d_ for d_ in deps if d_ + trip <= by_]; latest = max(ok_)
nxt = min(d_ for d_ in deps if d_ > latest); last_dep = max(d_ for d_ in deps if d_ <= by_)
OC(MS, T, 'word', f'A ferry leaves Wharf A every {every} minutes, starting at {t12(first)}. The trip to Wharf B takes {trip} minutes. Noah must be at Wharf B by {t12(by_)}. What is the latest ferry he can catch from Wharf A?',
   latest, [(t12(latest), latest, None), (t12(by_ - trip), by_ - trip, 'worked out 9:00 am − 40 minutes, but no ferry leaves then'),
            (t12(nxt), nxt, 'took the next ferry, which arrives at 9:05 am'), (t12(last_dep), last_dep, 'forgot the 40-minute trip'),
            (t12(latest - every), latest - every, 'took one ferry too early')],
   'Ferries leave at ' + ', '.join(t12(d_) for d_ in deps if d_ <= by_) + '.\n' + f'He must leave by {t12(by_)} − {trip} minutes = {t12(by_ - trip)}.\nThe last ferry at or before {t12(by_ - trip)} is the {t12(latest)} ferry (it arrives at {t12(latest + trip)})',
   'List systematically')

mv, mlen, lun = hm(10, 45), hm(2, 35), 50; end_ = mv + mlen + lun
OC(MS, T, 'word', f'A movie starts at 10:45 am and runs for 2 hours 35 minutes. After the movie, Zara has lunch for {lun} minutes. At what time does her lunch finish? Give the time in 24-hour time.',
   end_, [(t24(end_), end_, None), (t24(mv + mlen), mv + mlen, 'forgot the lunch'), ('02:10', hm(2, 10), 'wrote 2:10 pm as 02:10 instead of adding 12 hours'),
          ('13:30', hm(13, 30), 'added the minutes as if an hour had 100 minutes'), (t24(mv + mlen - lun), mv + mlen - lun, 'took the lunch time away instead of adding it')],
   f'10:45 am + 2 hours = 12:45 pm; + 35 minutes = 1:20 pm.\n1:20 pm + {lun} minutes = 2:10 pm.\nIn 24-hour time 2:10 pm is {t24(end_)}', 'Work step by step')

d1, march, april = 1, 31, 30; gap_d = march + april; may1 = DAYS[(d1 + gap_d) % 7]
OC(MS, T, 'word', 'In one year, 1 March is a Tuesday. What day of the week is 1 May in the same year? (March has 31 days and April has 30 days.)',
   may1, [(may1, may1, None), (DAYS[(d1 + 30 + april) % 7], DAYS[(d1 + 30 + april) % 7], 'used 30 days for March'), (DAYS[(d1 + march + 31) % 7], DAYS[(d1 + march + 31) % 7], 'used 31 days for April'),
          ('Tuesday', 'Tuesday', 'thought the 1st of every month is the same day'), (DAYS[(d1 - gap_d) % 7], DAYS[(d1 - gap_d) % 7], 'counted the days back instead of forward')],
   f'From 1 March to 1 May is {march} + {april} = {gap_d} days.\n{gap_d} = 8 weeks and {gap_d - 56} days.\nTuesday + {gap_d - 56} days = {may1}', 'Think about the remainder')

# ---- Nets and cubes (spatial, 7)
T = 'Nets and cubes'
STAIR = [(0, 0, 'G'), (0, 1, 'H'), (1, 1, 'J'), (1, 2, 'K'), (2, 2, 'M'), (2, 3, 'N')]   # not A-E: those are the option letters
assert fold(STAIR); opA = opposite(STAIR, 'G')
net_adj = lambda cells, a_, b_: any(abs(r1 - r2) + abs(c1 - c2) == 1 for r1, c1, l1 in cells for r2, c2, l2 in cells if l1 == a_ and l2 == b_)
OC(MS, T, 'spatial', 'This net is folded to make a cube. Which letter is on the face opposite G?',
   opA, [(opA, opA, None)] + [(l_, l_, ('touches G in the net, so it is next to G on the cube' if net_adj(STAIR, 'G', l_) else 'folds round to meet G along an edge, so it is next to G, not opposite'))
                              for l_ in 'HJKMN' if l_ != opA],
   'Put G at the bottom. H folds up as the right wall, and J folds round from H as the front wall.\nK folds over from J as the lid, on top. M and N fold down from K as the left and back walls.\n'
   f'The lid is opposite the bottom, so {opA} is opposite G', 'Visualise', fig=NET(STAIR))
assert opA == 'K'

NET2 = [(0, 0, 'P'), (1, 0, 'Q'), (1, 1, 'R'), (1, 2, 'S'), (2, 2, 'T'), (2, 3, 'U')]
nm2 = fold(NET2); assert nm2
opp_pairs = sorted({tuple(sorted((a_, b_))) for a_ in nm2 for b_ in nm2 if nm2[a_] == tuple(-x for x in nm2[b_])})
key_pair = ('P', 'T'); assert key_pair in opp_pairs                          # the pair that is not in a row of three
pick_adj = [('P', 'U'), ('Q', 'U'), ('P', 'S'), ('Q', 'T')]                   # far apart in the net, but they share an edge on the cube
assert all(p not in opp_pairs and not net_adj(NET2, *p) for p in pick_adj)
OC(MS, T, 'spatial', 'This net is folded to make a cube. Which two letters end up on opposite faces?',
   ' and '.join(key_pair), [(' and '.join(key_pair), ' and '.join(key_pair), None)] + [(' and '.join(p), ' and '.join(p), 'these faces are apart in the net, but they fold round to share an edge') for p in pick_adj],
   'Put R at the bottom. Q and S fold up as the left and right walls (in a row of three squares, the first and the third are opposite).\n'
   'P folds round from Q as the back wall, and T folds round from S as the front wall, so P and T are opposite.\nU folds over from T as the lid, opposite R.\n'
   f'The opposite pairs are {", ".join(" and ".join(p) for p in opp_pairs)}. Of the pairs given, only {" and ".join(key_pair)} are opposite', 'Visualise', fig=NET(NET2))

HB = [[3, 2, 1], [2, 1, 1], [1, 1, 0]]; nb = cube_count(HB); need_c = 27 - nb
OC(MS, T, 'spatial', 'Every cube in this model rests on the table or on another cube. How many more cubes are needed to make it into a large cube 3 cubes long, 3 cubes wide and 3 cubes high?',
   need_c, [(need_c, None), (nb, 'gave the number of cubes in the model'), (27, 'gave the number of cubes in the large cube'), (27 - (nb - 1), 'missed a hidden cube in the model'),
            (18 - nb, 'made a block only 2 cubes high')],
   f'The large cube has 3 × 3 × 3 = 27 cubes.\nThe model, stack by stack from the back: ' + ' + '.join(str(x) for r_ in HB for x in r_ if x) + f' = {nb} cubes.\n27 − {nb} = {need_c}', 'Count in layers / Visualise', fig=CUBES(HB))

edge2 = 12 * (3 - 2)
OC(MS, T, 'spatial', 'A large cube is made from 27 small cubes (3 by 3 by 3). The outside of the large cube is painted red. How many of the small cubes have red paint on exactly 2 of their faces?',
   edge2, [(edge2, None), (8, 'counted the corner cubes, which have 3 red faces'), (6, 'counted the cubes in the middle of each face, which have 1 red face'),
           (24, 'counted 2 cubes on every edge'), (1, 'counted the cube in the very middle, which has no paint')],
   'A small cube with exactly 2 red faces sits on an edge of the large cube but not at a corner.\nEach of the 12 edges has 3 cubes: 2 corners and 1 in the middle.\n12 × 1 = 12', 'Visualise')

HT = [[3, 2, 2], [2, 1, 0], [1, 0, 0]]; tot_t = cube_count(HT); seen = sum(1 for r_ in HT for x in r_ if x); left_t = tot_t - seen
OC(MS, T, 'spatial', 'Every cube in this model rests on the table or on another cube. Liam takes away every cube he can see when he looks straight down from above. How many cubes are left?',
   left_t, [(left_t, None), (seen, 'gave the number of cubes seen from above'), (tot_t, 'gave the number of cubes in the model'), (tot_t - 1, 'took away only the top cube of the tallest stack'),
            (left_t - 1, 'missed a hidden cube in the model')],
   f'The model has ' + ' + '.join(str(x) for r_ in HT for x in r_ if x) + f' = {tot_t} cubes.\nFrom above you see the top cube of each stack: {seen} stacks, so {seen} cubes.\n{tot_t} − {seen} = {left_t}', 'Count in layers / Visualise', fig=CUBES(HT))

row_n = 5; faces = row_n * 6 - 2 * (row_n - 1)
OC(MS, T, 'spatial', f'{row_n} cubes are glued face to face in a straight row. How many square faces are on the outside of the row, the bottom included?',
   faces, [(faces, None), (row_n * 6, 'counted all 6 faces of every cube'), (row_n * 6 - (row_n - 1), 'took off only 1 face for each join (2 faces touch at each join)'),
           (row_n * 4, 'counted 4 faces for every cube and forgot the two end faces'), (faces - row_n, 'left out the bottom faces')],
   f'{row_n} cubes have {row_n} × 6 = {row_n * 6} faces.\nThere are {row_n - 1} joins, and 2 faces are hidden at each: {2 * (row_n - 1)} hidden faces.\n{row_n * 6} − {2 * (row_n - 1)} = {faces}', 'Spot the structure')

topf = 2; hid = (7 - topf) + 7 + 7
OC(MS, T, 'spatial', f'Three dice are stacked in a tower on a table. On every die, opposite faces add up to 7. The top of the tower shows {topf}. What is the total of the faces that cannot be seen because they touch another die or the table?',
   hid, [(hid, None), (21, 'counted 7 for every die, as if the top face 2 were hidden too'), (14, 'forgot the bottom face of the top die'),
         (topf + 7 + 7, 'used 2 for the bottom of the top die instead of the face opposite 2'), ((7 - topf) + 7, 'forgot the bottom die')],
   f'Top die: only its bottom face is hidden, opposite the {topf}: 7 − {topf} = {7 - topf}.\nMiddle die: its top and bottom are hidden, opposite faces: 7.\nBottom die: its top and bottom are hidden: 7.\n'
   f'{7 - topf} + 7 + 7 = {hid}', 'Spot the structure')

# ---- Shapes and symmetry (spatial, 6)
T = 'Shapes and symmetry'
RW = ['###', '###']; nrect = len(rectangles(3, 2, sq_cells(RW)))
one_row = sum(1 for r in rectangles(3, 2, sq_cells(RW)) if r[0] == r[1])
OC(MS, T, 'spatial', 'How many rectangles of any size can you find in this grid of 6 squares? (Squares count as rectangles.)',
   nrect, [(nrect, None), (6, 'counted only the small squares'), (nrect - 1, 'forgot the whole grid'), (nrect - 8, 'did not count the squares'),
           (one_row, 'counted only the rectangles 1 square high')],
   'Count by size.\n1 by 1: 6. 1 by 2 (across): 4. 1 by 3: 2.\n2 by 1 (up): 3. 2 by 2: 2. 2 by 3: 1.\n' + f'6 + 4 + 2 + 3 + 2 + 1 = {nrect}', 'Count systematically', fig=SQ(3, 2, [RW]))

MR = ['........', '..###...', '...###..', '..#.....', '........']; W8 = 8
shp = sq_cells(MR); refl = {(r_, W8 - 1 - c_) for r_, c_ in shp}; union = len(shp | refl); over = len(shp & refl)
OC(MS, T, 'spatial', 'The shaded shape is reflected in the dashed line. How many squares are covered by the shape and its reflection together?',
   union, [(union, None), (2 * len(shp), 'doubled the 7 squares and forgot that some squares overlap'), (len(shp), 'counted only the shape'),
           (2 * len(shp) - 2 * over, 'took the overlapping squares away twice'), (union - len(shp), 'counted only the new squares the reflection adds')],
   f'The shape has {len(shp)} squares. Reflect each square across the line: the same distance on the other side.\n{over} squares of the reflection land on the shape.\n'
   f'Together: {len(shp)} + {len(shp)} − {over} = {union}', 'Draw a diagram', fig=SQ(8, 5, [MR], line={'x': 4}))

SY = ['......', '.##...', '.#.##.', '..#...', '......']; W6 = 6
s2c = sq_cells(SY); missing = {(r_, W6 - 1 - c_) for r_, c_ in s2c} - s2c
OC(MS, T, 'spatial', 'What is the smallest number of extra squares that must be shaded so that the dashed line is a line of symmetry of the whole pattern?',
   len(missing), [(len(missing), None), (len(s2c), 'shaded a new square for every shaded square, even where the mirror square is already shaded'),
                  (2 * len(s2c), 'doubled the 6 shaded squares'), (2, 'looked only at the top row'), (len(missing) - 1, 'missed the square needed in the bottom row')],
   'Look at each shaded square and its mirror square, the same distance on the other side of the line.\nTop row: 2 squares need a mirror square. Middle row: the square next to the line on the left is needed '
   f'(the other two already match). Bottom row: 1.\n2 + 1 + 1 = {len(missing)}', 'Visualise', fig=SQ(6, 5, [SY], line={'x': 3}))

PR = ['......', '.##...', '.####.', '..##..']; pc = sq_cells(PR); pe = perimeter_edges(pc); side = 2; per_cm = pe * side
OC(MS, T, 'spatial', f'Each small square in this shape has sides of {side} cm. What is the perimeter of the shaded shape?',
   per_cm, [(per_cm, None), (pe, 'used 1 cm for each side'), (len(pc) * side * side, 'worked out the area (8 squares × 4 cm²)'), (len(pc) * 4 * side, 'counted all 4 sides of every square'),
            (per_cm - 2 * side, 'missed 2 sides in the steps of the shape')],
   f'Count the sides of small squares around the outside: {pe}.\nEach is {side} cm: {pe} × {side} = {per_cm} cm', 'Count systematically', fmt='cm', fig=SQ(6, 4, [PR]))

rp = 20; s_ = R(rp, R(5, 2)); area = s_ * s_
assert 2 * (s_ + s_ / 4) == rp
OC(MS, T, 'spatial', f'A square is cut into 4 identical rectangles that are side by side. Each rectangle has a perimeter of {rp} cm. What is the area of the square?',
   area, [(area, None), (R(rp, 2) ** 2, 'used 20 ÷ 2 = 10 cm as the side of the square'), (R(rp, 4) ** 2, 'used 20 cm as the perimeter of the square'),
          (s_ * s_ / 4, 'gave the area of one rectangle'), (4 * s_, 'gave the perimeter of the square')],
   f'Each rectangle is as long as the square\'s side and a quarter of it wide.\nPerimeter of a rectangle = 2 sides + 2 quarter-sides = 2 and a half sides = {rp} cm.\n'
   f'One side = {rp} ÷ 2.5 = {G(s_)} cm.\nArea of the square = {G(s_)} × {G(s_)} = {G(area)} cm²', 'Draw a diagram', fmt='cm²')

hh, mm_ = 2, 30; hour = R(hh * 30) + R(mm_, 2); minute = R(mm_ * 6); ang = abs(minute - hour); ang = min(ang, 360 - ang)
OC(MS, T, 'spatial', f'What is the smaller angle between the hands of a clock at {hh}:{mm_:02d}?',
   ang, [(ang, None), (R(4 * 30), 'left the hour hand on the 2'), (360 - ang, 'gave the larger angle'), (hour, 'gave the angle of the hour hand from the 12'),
         (R(135), 'moved the hour hand back towards the 1 instead of on towards the 3')],
   f'Each hour mark is 360° ÷ 12 = 30°.\nThe minute hand points at the 6: {G(minute)}° from the 12.\nThe hour hand is half way between the 2 and the 3: 2 × 30° + 15° = {G(hour)}°.\n'
   f'{G(minute)}° − {G(hour)}° = {G(ang)}°', 'Draw a diagram', fmt='°')

# ============================================================================ Statistics and probability (8)
SP = 'Statistics and probability'
# ---- Data displays (data, 5)
T = 'Data displays'
BK = COL(['March', 'April', 'May', 'June'], [35, 20, 45, 30], 5, 'Month', 'Books read')
v_ = sorted(BK['vals']); busy, quiet = v_[-1] + v_[-2], v_[0] + v_[1]
OC(SP, T, 'data', 'The column graph shows how many books a class read each month. How many more books were read in the two busiest months than in the two quietest months?',
   busy - quiet, [(busy - quiet, None), (v_[-1] - v_[0], 'compared only the busiest and the quietest month'), (busy, 'gave the total of the two busiest months'),
                  (quiet, 'gave the total of the two quietest months'), (sum(v_), 'added all four months')],
   f'Busiest: May {v_[-1]} and March {v_[-2]}: {busy}.\nQuietest: April {v_[0]} and June {v_[1]}: {quiet}.\n{busy} − {quiet} = {busy - quiet}', 'Read the scale', fig=BK)

TR = PIC(['Walk', 'Bus', 'Car', 'Bike'], [14, 22, 10, 6], 4, 'students')
wk, bs, ca, bk = TR['vals']; dif = (bs + ca) - (wk + bk)
OC(SP, T, 'data', 'The picture graph shows how students travel to school. How many more students come by bus or car than walk or ride a bike?',
   dif, [(dif, None), (R(bs + ca, 4) - R(wk + bk, 4), 'counted the symbols, not the students'), (bs + ca, 'gave the number who come by bus or car'),
         (wk + bk, 'gave the number who walk or ride a bike'), (bs + ca - wk, 'took away only the students who walk')],
   f'Each symbol is 4 students, so a half symbol is 2.\nBus: 5 and a half symbols = {bs}. Car: 2 and a half = {ca}. Walk: 3 and a half = {wk}. Bike: 1 and a half = {bk}.\n'
   f'Bus or car: {bs} + {ca} = {bs + ca}. Walk or bike: {wk} + {bk} = {wk + bk}.\n{bs + ca} − {wk + bk} = {dif}', 'Read the scale', fig=TR)

GL = {0: 2, 1: 4, 2: 5, 3: 3, 4: 1, 5: 1}; g3 = sum(k * v for k, v in GL.items() if k >= 3)
OC(SP, T, 'data', 'The dot plot shows how many goals a team scored in each game of a season. How many goals did the team score altogether in the games where it scored 3 or more goals?',
   g3, [(g3, None), (sum(v for k, v in GL.items() if k >= 3), 'counted the games, not the goals'), (3 + 4 + 5, 'added 3 + 4 + 5 without using the number of dots'),
        (sum(k * v for k, v in GL.items()), 'added the goals of every game'), (3 * GL[3], 'counted only the games with exactly 3 goals')],
   f'3 goals: {GL[3]} games, {3 * GL[3]} goals. 4 goals: {GL[4]} game, {4 * GL[4]} goals. 5 goals: {GL[5]} game, {5 * GL[5]} goals.\n{3 * GL[3]} + {4 * GL[4]} + {5 * GL[5]} = {g3}', 'Work step by step',
   fig=DOT(0, 5, GL, 'Goals scored in a game'))

by_, bt, ty, tt = 12, 18, 25, 40; gy = ty - by_; gt = tt - bt; gn = gt - gy
PETS = TW(['Boys', 'Girls', 'Total'], ['Yes', 'No', 'Total'], [[by_, '?', bt], ['?', '?', '?'], [ty, '?', tt]])
OC(SP, T, 'data', 'Some students were asked, "Do you have a pet?" The table shows some of the answers. How many girls answered No?',
   gn, [(gn, None), (tt - ty, 'gave the total who answered No'), (gy, 'gave the girls who answered Yes'), (bt - by_, 'gave the boys who answered No'),
        (gt, 'gave the total number of girls')],
   f'Girls altogether: {tt} − {bt} = {gt}.\nGirls who answered Yes: {ty} − {by_} = {gy}.\nGirls who answered No: {gt} − {gy} = {gn}', 'Find the missing value', fig=PETS)

FR_ = [('Apple', 9), ('Banana', 6), ('Grape', 7), ('Mango', 4)]; tot_f = sum(v for _, v in FR_); fv = dict(FR_)
STAT = [('More than half of the students chose apple or banana.', fv['Apple'] + fv['Banana'] > R(tot_f, 2), None),
        ('Exactly half of the students chose grape or mango.', fv['Grape'] + fv['Mango'] == R(tot_f, 2), 'added grape and mango as 7 + 6'),
        ('Twice as many students chose apple as chose mango.', fv['Apple'] == 2 * fv['Mango'], 'took 2 × 4 = 8 as close enough to 9'),
        ('Banana was the least popular fruit.', min(fv, key=fv.get) == 'Banana', 'picked the second smallest number'),
        (f'{tot_f} students chose a fruit other than apple.', tot_f - fv['Apple'] == tot_f, 'gave the total and forgot to take away apple')]
truth = [s_ for s_, t_, _ in STAT if t_]; assert len(truth) == 1 and STAT[0][1]
OC(SP, T, 'data', 'The table shows the favourite fruit of each student in a class. Which statement is true?',
   truth[0], [(s_, s_, w_) for s_, t_, w_ in STAT],
   f'There are {" + ".join(str(v) for _, v in FR_)} = {tot_f} students; half of {tot_f} is {tot_f // 2}.\nApple or banana: {fv["Apple"]} + {fv["Banana"]} = {fv["Apple"] + fv["Banana"]}, more than {tot_f // 2}.\n'
   f'(Grape or mango is {fv["Grape"] + fv["Mango"]}; twice mango is 8, not 9; mango, not banana, is the least popular; {tot_f - fv["Apple"]} chose another fruit)', 'Work step by step',
   fig=TAB(['Fruit', 'Number of students'], FR_))

# ---- Logic and chance (data, 3)
T = 'Logic and chance'
cls, net_, ten_, none_ = 28, 15, 12, 6; both_ = net_ + ten_ - (cls - none_)
OC(SP, T, 'data', f'In a class of {cls} students, {net_} play netball, {ten_} play tennis and {none_} play neither sport. How many students play both sports?',
   both_, [(both_, None), (net_ + ten_ + none_, 'added 15, 12 and 6'), (cls - none_, 'gave the number who play at least one sport'),
           (net_ + ten_, 'added 15 and 12'), (both_ + none_, 'added the 6 who play neither to the answer')],
   f'Students who play at least one sport: {cls} − {none_} = {cls - none_}.\nNetball + tennis = {net_} + {ten_} = {net_ + ten_}, which counts the students who play both twice.\n'
   f'{net_ + ten_} − {cls - none_} = {both_}', 'Draw a diagram')

# "must be true": every set of kinds of students that fits the two facts (a model check)
KINDS = [(c_, b_, s_) for c_ in (0, 1) for b_ in (0, 1) for s_ in (0, 1)]     # chess club, band, soccer
def models():
    for mask in range(1, 1 << len(KINDS)):
        ks = [k for i, k in enumerate(KINDS) if mask >> i & 1]
        if any(c_ and not b_ for c_, b_, _ in ks): continue                  # every chess club student is in the band
        if not any(b_ and s_ for _, b_, s_ in ks): continue                  # some band students play soccer
        yield ks
LOGIC = [('Any student who is not in the band is not in the chess club.', lambda ks: all(not c_ for c_, b_, _ in ks if not b_), None),
         ('Every student in the band is in the chess club.', lambda ks: all(c_ for c_, b_, _ in ks if b_), 'turned the first fact round'),
         ('Some students in the chess club play soccer.', lambda ks: any(c_ and s_ for c_, _, s_ in ks), 'thought the band students who play soccer must include chess club students'),
         ('No student in the chess club plays soccer.', lambda ks: not any(c_ and s_ for c_, _, s_ in ks), 'thought the soccer players must be band students who are not in the chess club'),
         ('Every student who plays soccer is in the band.', lambda ks: all(b_ for _, b_, s_ in ks if s_), 'turned the second fact round')]
must = [s_ for s_, f_, _ in LOGIC if all(f_(ks) for ks in models())]; assert must == [LOGIC[0][0]]
OC(SP, T, 'data', 'At a school, every student in the chess club is also in the band. Some students in the band play soccer. Which statement must be true?',
   must[0], [(s_, s_, w_) for s_, _, w_ in LOGIC],
   'Draw the chess club as a circle inside the band circle. The soccer circle overlaps the band circle, but it may or may not reach the chess club, and it may go outside the band.\n'
   'A student outside the band circle is outside the chess club circle too, so that statement must be true. Each other statement is false in at least one drawing that fits the facts', 'Draw a diagram')

red, blue, green = 5, 3, 4; sure = blue + green + 2
OC(SP, T, 'data', f'A bag holds {red} red, {blue} blue and {green} green counters. Leo takes counters out without looking. What is the smallest number he must take out to be sure of having 2 red counters?',
   sure, [(sure, None), (2, 'thought 2 counters could be enough'), (4, 'found how many to be sure of 2 counters of the same colour'), (blue + green, 'took all the blue and green counters but no red ones'),
          (blue + green + 1, 'stopped after the first red counter')],
   f'Think of the worst luck: he takes all {blue} blue and all {green} green counters first ({blue + green} counters, no red).\nThe next 2 must both be red.\n{blue + green} + 2 = {sure}', 'Think of the worst case')

# ############################################################################ BATCH 2 (Phase 4b-2): 50 more questions
# Same mix as batch 1 (25 / 17 / 8). Six topics batch 1 does not have (Fractions and decimals, Place value and estimation,
# Area and volume, Angles, Length, mass and capacity, Chance and likelihood); a question in a topic batch 1 also has carries
# a "differs from batch 1 because ..." note (review doc only).
BATCH = 2

# ============================================================================ Number and algebra (25)
# ---- Fractions and decimals (7)
T = 'Fractions and decimals'
left2 = 30; st2 = left2 / (R(2, 3) * R(3, 4))
OC(NA, T, 'word', f'On Monday Leila read 1/3 of the pages of her book. On Tuesday she read 1/4 of the pages that were still unread. Now {left2} pages are unread. How many pages does the book have?',
   st2, [(st2, None), (left2 / (1 - R(1, 3) - R(1, 4)), 'took 1/3 and 1/4 both of the whole book (5/12 of it unread)'),
         (left2 / R(2, 3), 'undid only the 1/3'), (4 * left2, 'undid both steps by doubling, as if each day she read half'), (3 * left2, 'undid "read 1/3" by multiplying by 3 instead of by 3/2')],
   f'Work backwards.\nOn Tuesday she read 1/4 of the unread pages, so {left2} is the 3/4 left: {left2} ÷ 3 × 4 = {G(left2 / R(3, 4))} pages were unread after Monday.\n'
   f'On Monday she read 1/3 of the book, so {G(left2 / R(3, 4))} is the 2/3 left: {G(left2 / R(3, 4))} ÷ 2 × 3 = {G(st2)} pages', 'Working backwards')

rib, piece = R(36, 10), R(45, 100); npc = rib / piece; assert npc == 8
OC(NA, T, 'word', f'A ribbon {G(rib)} m long is cut into pieces that are each {G(piece)} m long. How many pieces are there?',
   npc, [(npc, None), (R(36, 45), 'divided 36 by 45, ignoring the decimal points'), (R(360, R(45, 10)), 'multiplied 3.6 by 100 but 0.45 only by 10'),
         (7, 'stopped at 7 × 0.45 = 3.15'), (9, 'used 0.4 m for each piece (9 × 0.4 = 3.6)')],
   f'Change to centimetres: {G(rib)} m = {G(rib * 100)} cm and {G(piece)} m = {G(piece * 100)} cm.\n{G(rib * 100)} ÷ {G(piece * 100)} = {G(npc)}, because {G(piece * 100)} × {G(npc)} = {G(rib * 100)}.\n'
   f'There are {G(npc)} pieces', 'Convert units first')

cl, wf, pf = 30, R(3, 5), R(1, 3); walk = cl * wf; alone = walk * (1 - pf)
OC(NA, T, 'word', f'In a class of {cl} students, 3/5 walk to school. Of the students who walk, 1/3 walk with a parent. How many students walk to school without a parent?',
   alone, [(alone, None), (walk * pf, 'gave the students who walk with a parent'), (walk, 'gave all the students who walk'), (cl * (1 - pf), 'took 2/3 of the whole class'),
           (cl * pf, 'took 1/3 of the whole class')],
   f'Students who walk: 3/5 of {cl} = {cl} ÷ 5 × 3 = {G(walk)}.\nWith a parent: 1/3 of {G(walk)} = {G(walk * pf)}.\nWithout a parent: {G(walk)} − {G(walk * pf)} = {G(alone)}', 'Use the fraction')

lo2, hi2 = R(24, 10), R(31, 10); mid = (lo2 + hi2) / 2
OC(NA, T, 'pattern', f'Which number is exactly halfway between {G(lo2)} and {G(hi2)}?',
   mid, [(mid, None), ((hi2 - lo2) / 2, 'found half of the gap but did not add it to 2.4'), (lo2 + R(3, 10), 'counted 3 tenths up from 2.4 and dropped the half tenth'),
         (hi2 - lo2, 'gave the gap between the numbers'), (lo2 + R(15, 100), 'took the gap as 0.3 (4 from 1 as 3) and added half of it')],
   f'The gap is {G(hi2)} − {G(lo2)} = {G(hi2 - lo2)}.\nHalf of the gap is {G((hi2 - lo2) / 2)}.\n{G(lo2)} + {G((hi2 - lo2) / 2)} = {G(mid)}', 'Number line')

bar_n, bar_s = 12, 5; need34 = bar_n * R(3, 4) - bar_s
OC(NA, T, 'spatial', f'The bar is split into {bar_n} equal parts and {bar_s} parts are shaded. How many more parts must be shaded so that exactly 3/4 of the bar is shaded?',
   need34, [(need34, None), (bar_n * R(3, 4), 'gave 3/4 of 12, not the parts still to shade'), (bar_n - bar_s, 'gave the parts that are not shaded'),
            (3, 'thought 3/4 means 3 more parts'), (1, 'took 3/4 of 12 as 6')],
   f'3/4 of {bar_n} parts = {bar_n} ÷ 4 × 3 = {G(bar_n * R(3, 4))} parts.\n{bar_s} parts are shaded already.\n{G(bar_n * R(3, 4))} − {bar_s} = {G(need34)}', 'Use the fraction',
   fig=S2.FR('bar', bar_n, bar_s))

jg, gl, ng = 2, R(35, 100), 3; jleft = jg - ng * gl
OC(NA, T, 'word', f'A jug holds {jg} L of juice. Sam pours {ng} glasses of {G(gl)} L each from the jug. How much juice is left in the jug?',
   jleft, [(jleft, None), (ng * gl, 'gave the juice poured out'), (jg - gl, 'took away only one glass'), (jg - R(135, 100), 'worked out 3 × 0.35 as 1.35'),
           (jg - 2 * gl, 'took away only two glasses')],
   f'Juice poured out: {ng} × {G(gl)} L = {G(ng * gl)} L.\nLeft: {jg} L − {G(ng * gl)} L = {G(jleft)} L', 'Work step by step', fmt='L')

green_p = 4; tot_p = green_p / (1 - R(1, 2) - R(1, 3)); assert tot_p == 24
OC(NA, T, 'word', f'In a box of pens, 1/2 are blue, 1/3 are red and the other {green_p} are green. How many pens are in the box?',
   tot_p, [(tot_p, None), (2 * green_p, 'thought the 4 green pens are half of the box'), (3 * green_p, 'thought the 4 green pens are a third of the box'),
           (5 * green_p, 'added the bottom numbers (2 + 3 = 5) and thought green is 1/5'), (6, 'found that green is 1/6 and gave the 6')],
   f'Blue and red: 1/2 + 1/3 = 3/6 + 2/6 = 5/6.\nSo the {green_p} green pens are the other 1/6.\nThe box holds 6 × {green_p} = {G(tot_p)} pens', 'Use the same-size whole')

# ---- Place value and estimation (6)
T = 'Place value and estimation'
pv = 4 + R(13, 10) + R(25, 100)
OC(NA, T, 'pattern', 'Ella\'s number is made of 4 ones, 13 tenths and 25 hundredths. What is her number?',
   pv, [(pv, None), (4 + R(13, 100) + R(25, 100), 'wrote 13 tenths as 0.13'), (4 + R(13, 10), 'forgot the hundredths'),
        (4 + R(3, 10) + R(25, 100), 'took 13 tenths as 3 tenths and lost the whole one'), (4 + R(13, 10) + R(25, 10), 'took 25 hundredths as 2.5')],
   f'13 tenths = 1.3 and 25 hundredths = 0.25.\n4 + 1.3 + 0.25 = {G(pv)}', 'Spot the structure')

both_r = [n_ for n_ in range(340, 360) if (n_ + 5) // 10 * 10 == 350 and (n_ + 50) // 100 * 100 == 300]
OC(NA, T, 'pattern', 'A whole number rounded to the nearest ten is 350. The same number rounded to the nearest hundred is 300. How many different whole numbers could it be?',
   len(both_r), [(len(both_r), None), (10, 'counted every number that rounds to 350'), (100, 'counted every number from 250 to 349 (they round to 300)'), (len(both_r) + 1, 'thought 350 rounds down to 300'),
                 (50, 'counted every number from 300 to 349')],
   f'Rounded to the nearest ten it is 350: the number is from 345 to 354.\nRounded to the nearest hundred it is 300: the number is less than 350.\n'
   f'So it is one of 345, 346, 347, 348, 349: {len(both_r)} numbers', 'List systematically')
assert both_r == [345, 346, 347, 348, 349]

c380 = [n_ for n_ in range(100, 1000) if (n_ + 5) // 10 * 10 == 380 and sum(map(int, str(n_))) == 12]; assert len(c380) == 1; n380 = c380[0]
OC(NA, T, 'pattern', 'A 3-digit number rounded to the nearest ten is 380. Its digits add up to 12. What is the number?',
   n380, [(n380, None), (372, 'found digits that add up to 12, but 372 rounds to 370'), (390, 'found digits that add up to 12, but 390 rounds to itself'),
          (380, 'gave the rounded number (its digits add up to 11)'), (375, 'gave the smallest number that rounds to 380')],
   'The numbers that round to 380 are 375 to 384.\nTheir digits: 3 + 7 + 5 = 15, 3 + 7 + 6 = 16, … 3 + 8 + 0 = 11, 3 + 8 + 1 = 12.\n'
   f'Only {n380} has digits that add up to 12', 'List systematically')

stk, sh = 1, 100; th = R(stk * 10, sh)
OC(NA, T, 'word', f'A stack of {sh} sheets of paper is {stk} cm thick. How thick is one sheet?',
   th, [(th, None), (R(1, 100), 'worked out 1 ÷ 100 = 0.01 in centimetres and then called it millimetres'), (1, 'divided by 10 instead of 100'),
        (10, 'gave the whole stack in millimetres'), (R(1, 1000), 'worked out 1 ÷ 100 = 0.01 in centimetres, then divided by 10 to change to millimetres instead of multiplying')],
   f'{stk} cm = 10 mm.\nOne sheet: 10 mm ÷ {sh} = {G(th)} mm', 'Convert units first', fmt='mm')

n7 = 4747; v7 = 700 // 7
OC(NA, T, 'pattern', f'In the number {G(n7)}, the value of the first 7 is how many times the value of the second 7?',
   v7, [(v7, None), (10, 'thought the next place is always 10 times, and used it once'), (2, 'counted the places from one 7 to the other'),
        (1, 'thought the same digit always has the same value'), (700 - 7, 'found the difference, 700 − 7')],
   f'In {G(n7)} the first 7 is in the hundreds place: it is worth 700.\nThe second 7 is in the ones place: it is worth 7.\n700 ÷ 7 = {v7}', 'Spot the structure')

hund = R(34, 10) * 100
OC(NA, T, 'pattern', 'How many hundredths are there in 3.4?',
   hund, [(hund, None), (34, 'counted the tenths, not the hundredths'), (4, 'gave the tenths digit'), (R(34, 100), 'divided 3.4 by 10'), (304, 'wrote 3 hundreds and then 4')],
   f'1 whole is 100 hundredths, so 3 wholes are 300 hundredths.\n4 tenths are 40 hundredths.\n300 + 40 = {G(hund)}', 'Spot the structure')

# ---- Number patterns (3)
T = 'Number patterns'
rows8 = 8; tins = rows8 * (rows8 + 1) // 2
OC(NA, T, 'pattern', f'Tins are stacked in rows: 1 tin in the top row, 2 tins in the next row, 3 in the next, and so on. The stack has {rows8} rows. How many tins are in the stack?',
   tins, [(tins, None), (rows8 * rows8, 'used 8 × 8, as if every row had 8 tins'), (tins - rows8, 'stopped at 7 rows'), (tins + rows8 + 1, 'went on to 9 rows'),
          (rows8 * (rows8 + 1), 'paired the rows (1 + 8, 2 + 7, …) but used 8 pairs instead of 4')],
   f'Add the rows: 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8.\nPair them: 1 + 8, 2 + 7, 3 + 6, 4 + 5: 4 pairs of 9.\n4 × 9 = {tins}', 'Spot the structure',
   note='batch 1 finds one term of a pattern; this question adds up a whole pattern (1 + 2 + … + 8)')

grey = 40; stp = (grey - 4) // 4; white = stp * stp; assert 4 * stp + 4 == grey
OC(NA, T, 'pattern', 'A pattern of square tiles: step 1 is 1 white tile with 8 grey tiles round it. Step 2 is a 2 by 2 square of white tiles with 12 grey tiles round it. '
   f'Step 3 is a 3 by 3 square of white tiles with 16 grey tiles round it. In one step there are {grey} grey tiles. How many white tiles are in that step?',
   white, [(white, None), (stp, 'gave the step number, not the white tiles'), (100, 'divided 40 by 4 and squared the 10, forgetting the 4 corner tiles'),
           ((stp - 1) ** 2, 'took the 4 corners away twice (40 − 8 = 32, 32 ÷ 4 = 8)'), ((stp + 2) ** 2, 'gave the whole square, grey tiles included (11 × 11)')],
   f'The grey tiles go up by 4 each step: 8 = 4 × 1 + 4, 12 = 4 × 2 + 4, 16 = 4 × 3 + 4.\n{grey} − 4 = {grey - 4}, {grey - 4} ÷ 4 = {stp}: it is step {stp}.\n'
   f'Step {stp} has {stp} × {stp} = {white} white tiles', 'Spot the structure',
   note='batch 1 counts sticks in a row of squares; here the grey border grows round a square, and the answer is a second quantity (the white tiles) found from the step')

seq = [2]
for k_ in range(1, 10): seq.append(seq[-1] + k_)
OC(NA, T, 'pattern', 'In the pattern 2, 3, 5, 8, 12, 17, … the gaps between the numbers are 1, 2, 3, 4, 5, … What is the 10th number?',
   seq[9], [(seq[9], None), (seq[8], 'gave the 9th number'), (seq[9] + 10, 'gave the 11th number'), (17 + 4 * 5, 'kept adding 5, the last gap shown'),
            (1 + sum(range(1, 10)), 'added the gaps 1 to 9 to 1 instead of to 2, the first number')],
   'Keep adding the next gap: 17 + 6 = 23, 23 + 7 = 30, 30 + 8 = 38, 38 + 9 = 47.\n'
   f'The numbers are {", ".join(map(str, seq))}: the 10th is {seq[9]}', 'Spot the structure',
   note='batch 1 has patterns with a fixed gap or doubling; here the gap itself grows by 1 each time')

# ---- Number puzzles (5)
T = 'Number puzzles'
m34 = sum(1 for n_ in range(1, 61) if n_ % 3 == 0 or n_ % 4 == 0)
OC(NA, T, 'pattern', 'How many of the whole numbers from 1 to 60 are multiples of 3 or multiples of 4 (or both)?',
   m34, [(m34, None), (15, 'counted only the multiples of 4'), (20 + 15 - 10, 'took the 5 multiples of 12 away twice'),
         (20, 'counted only the multiples of 3'), (5, 'counted only the numbers that are multiples of both')],
   'Multiples of 3: 60 ÷ 3 = 20. Multiples of 4: 60 ÷ 4 = 15.\nThe multiples of 12 (12, 24, 36, 48, 60) are in both lists: 5 numbers.\n'
   f'20 + 15 − 5 = {m34}', 'Count systematically',
   note='batch 1 counts digits and finds a remainder; here two lists of multiples overlap and the overlap is counted once')

trip = [t_ for t_ in itertools.combinations(range(1, 13), 3) if sum(t_) == 12 and t_[0] * t_[1] * t_[2] == 48]; assert trip == [(2, 4, 6)]
OC(NA, T, 'pattern', 'Three different whole numbers add up to 12. When they are multiplied together, the answer is 48. What is the largest of the three numbers?',
   6, [(6, None), (8, 'used 1, 3 and 8, which add up to 12 but multiply to 24'), (7, 'used 2, 3 and 7, which add up to 12 but multiply to 42'),
       (5, 'used 3, 4 and 5, which add up to 12 but multiply to 60'), (12, 'gave the total, 12')],
   'List three different numbers that add up to 12 and multiply them:\n1, 3, 8: 24. 1, 4, 7: 28. 1, 5, 6: 30. 2, 3, 7: 42. 2, 4, 6: 48. 3, 4, 5: 60.\n'
   'Only 2, 4 and 6 multiply to 48. The largest is 6', 'List systematically',
   note='batch 1 builds a number from digit clues; here three numbers are found from their sum and product')

ages = [(3 * b_, b_) for b_ in range(1, 30) if 3 * b_ + 4 == 2 * (b_ + 4)]; assert len(ages) == 1; ana, bro = ages[0]
OC(NA, T, 'word', 'Ana is 3 times as old as her brother. In 4 years, Ana will be twice as old as her brother. How old is Ana now?',
   ana, [(ana, None), (bro, "gave her brother's age"), (ana + 4, "gave Ana's age in 4 years"), (bro + 4, "gave her brother's age in 4 years"),
         (3 * (bro + 4), 'multiplied the brother\'s age in 4 years by 3')],
   'Guess and check the brother\'s age.\nBrother 2: Ana 6. In 4 years 10 and 6: not twice.\nBrother 3: Ana 9. In 4 years 13 and 7: not twice.\n'
   f'Brother {bro}: Ana {ana}. In 4 years {ana + 4} and {bro + 4}: twice. Ana is {ana}', 'Guess and check',
   note='no batch 1 puzzle compares two ages now and later')

ds9 = [n_ for n_ in range(10, 100) if n_ // 10 + n_ % 10 == 9]
OC(NA, T, 'pattern', 'How many 2-digit numbers have digits that add up to 9?',
   len(ds9), [(len(ds9), None), (len(ds9) - 1, 'forgot 90'), (len(ds9) + 1, 'counted 09 as a 2-digit number'), (5, 'counted 18 and 81 as one number (and the same for each pair)'),
              (4, 'counted each pair of digits once and left out 90')],
   f'List them by the tens digit: {", ".join(map(str, ds9))}.\nThat is {len(ds9)} numbers', 'List systematically',
   note='batch 1 counts how often one digit is written and how many numbers some digits make; here the digit sum is fixed')

sol = [(a_, p_) for a_ in range(1, 500) for p_ in range(1, 500) if 2 * a_ + p_ == 500 and a_ + 2 * p_ == 550]; assert sol == [(150, 200)]; apple, pear = sol[0]
OC(NA, T, 'word', '2 apples and 1 pear weigh 500 g. 1 apple and 2 pears weigh 550 g. All the apples weigh the same, and so do the pears. How much does one pear weigh?',
   pear, [(pear, None), (apple, 'gave the mass of an apple'), (apple + pear, 'gave the mass of an apple and a pear together'), (250, 'halved 500 g'),
          (R(apple + pear, 2), 'halved the mass of an apple and a pear together')],
   f'Together, 3 apples and 3 pears weigh 500 g + 550 g = {G(1050)} g, so 1 apple and 1 pear weigh {G(1050)} ÷ 3 = {apple + pear} g.\n'
   f'2 apples and 1 pear (500 g) is one apple more than 1 apple and 1 pear: an apple weighs 500 − {apple + pear} = {apple} g.\nA pear weighs {apple + pear} − {apple} = {pear} g',
   'Balance reasoning', fmt='g', note='no batch 1 puzzle compares two mixed groups')

# ---- Money and shopping (2)
T = 'Money and shopping'
jk = 40; sale = jk * R(3, 4) - 5
OC(NA, T, 'word', f'A jacket costs ${jk}. In a sale the price is cut by 25%. Kofi also has a voucher for $5 off the sale price. How much does he pay?',
   sale, [(sale, None), (jk * R(1, 4) + 5, 'gave the total amount taken off'), (jk * R(3, 4), 'took off only the 25%'),
          (jk - 5, 'took off only the $5'), (jk, 'gave the price before the sale')],
   f'25% of ${jk} is a quarter: ${jk} ÷ 4 = ${G(jk * R(1, 4))}.\nSale price: ${jk} − ${G(jk * R(1, 4))} = ${G(jk * R(3, 4))}.\nWith the voucher: ${G(jk * R(3, 4))} − $5 = ${G(sale)}',
   'Work step by step', fmt='money', note='batch 1 has no percentage discount; here a percentage and then an amount are taken off')

kgp, gr = R(48, 10), 750; cost = kgp * R(gr, 1000)
OC(NA, T, 'word', f'Apples cost {M(kgp)} a kilogram. Zara buys {gr} g of apples. How much does she pay?',
   cost, [(cost, None), (kgp * R(75, 10), 'used 750 g as 7.5 kg'), (kgp - R(75, 100), 'took 75 cents off the price'), (kgp / R(3, 4), 'divided by 3/4 instead of multiplying'),
          (kgp, 'gave the price of a whole kilogram')],
   f'{gr} g is 3/4 of a kilogram.\n{M(kgp)} ÷ 4 = {M(kgp / 4)} for 250 g.\n3 × {M(kgp / 4)} = {M(cost)} for {gr} g', 'Unit rate', fmt='money',
   note='batch 1 compares deals and finds change; here a price per kilogram is used for part of a kilogram')

# ---- Rates and sharing (2)
T = 'Rates and sharing'
lr, orr, more_m = 3, 5, 14; part = R(more_m, orr - lr); tot_m = part * (lr + orr)
OC(NA, T, 'word', f'Lily and Omar share some marbles. For every {lr} marbles Lily gets, Omar gets {orr}. Omar gets {more_m} more marbles than Lily. How many marbles are there altogether?',
   tot_m, [(tot_m, None), (part, 'gave one share of the pattern (14 ÷ 2)'), (part * lr, "gave Lily's marbles"), (part * orr, "gave Omar's marbles"),
           (2 * more_m, 'doubled the 14')],
   f'Each time Lily gets {lr} and Omar gets {orr}, Omar gets {orr - lr} more.\n{more_m} ÷ {orr - lr} = {G(part)}, so this happens {G(part)} times.\nEach time {lr} + {orr} = {lr + orr} marbles are shared: {G(part)} × {lr + orr} = {G(tot_m)}',
   'Bar model', note='batch 1 shares by a total (the recipe) or a fixed difference (Ruby and Sam); here a pattern of shares is fixed by the difference')

wk_, dy, gone = 6, 4, 3; jobs = wk_ * dy; days = 1 + R(jobs - wk_, wk_ - gone)
OC(NA, T, 'word', f'{wk_} workers can build a wall in {dy} days. They all work for 1 day, then {gone} workers leave. The others finish the wall. How many days does the wall take altogether?',
   days, [(days, None), (R(jobs, wk_ - gone), 'worked out how long 3 workers take for the whole wall'), (days - 1, 'gave only the days after the workers left'),
          (dy + R(jobs - wk_, wk_ - gone), 'added the 4 days to the 6 days the 3 workers need for the rest'), (R(jobs, wk_ - gone) + 1, 'used the whole wall for the 3 workers and added the first day')],
   f'The wall is {wk_} × {dy} = {jobs} worker-days of work.\nThe first day: {wk_} worker-days, so {jobs - wk_} are left.\n{wk_ - gone} workers take {jobs - wk_} ÷ {wk_ - gone} = {G(days - 1)} days.\n'
   f'Altogether 1 + {G(days - 1)} = {G(days)} days', 'Work step by step', note='batch 1 has a fixed number of taps or painters; here the number of workers changes part of the way')

# ============================================================================ Measurement and space (17)
# ---- Area and volume (6)
T = 'Area and volume'
LS2 = {'t': 'rectilinear', 'need': 'R', 'pts': [[0, 0], [9, 0], [9, 3], [4, 3], [4, 7], [0, 7]], 'sides': ['9 cm', '3 cm', None, '4 cm', '4 cm', '7 cm']}
ar1 = 9 * 3 + 4 * 4; pr1 = 9 + 3 + 5 + 4 + 4 + 7
OC(MS, T, 'spatial', 'What is the area of this shape? All the corners are right angles.',
   ar1, [(ar1, None), (9 * 7, 'found the area of the whole 9 by 7 rectangle round the shape'), (pr1, 'found the perimeter'),
         (9 * 3 + 4 * 7, 'used the full height for the left part as well as the bottom strip (counted a strip twice)'), (9 * 3 + 4 * 5, 'used the 5 cm gap as the width of the top part (27 + 4 × 5)')],
   'Split the shape into a bottom strip and a tall part on the left.\nBottom strip: 9 cm × 3 cm = 27 cm².\nThe left part above it: 4 cm wide and 7 − 3 = 4 cm tall: 4 × 4 = 16 cm².\n'
   f'27 + 16 = {ar1} cm²', 'Split and rearrange', fmt='cm²', fig=LS2)

bx = (5, 4, 3); inner = (bx[0] - 2) * (bx[1] - 2) * (bx[2] - 1)
OC(MS, T, 'spatial', f'A box with no lid is {bx[0]} cm long, {bx[1]} cm wide and {bx[2]} cm high. It is filled with 1 cm cubes. How many of the cubes do not touch the box at all (not a side and not the bottom)?',
   inner, [(inner, None), (bx[0] * bx[1] * bx[2], 'gave all the cubes in the box'), ((bx[0] - 2) * (bx[1] - 2) * bx[2], 'left out only the cubes on the sides, not the bottom'),
           (bx[0] * bx[1] * (bx[2] - 1), 'took away only the bottom layer'), ((bx[0] - 1) * (bx[1] - 1) * (bx[2] - 1), 'took off only one side of each pair')],
   f'The cubes that touch nothing are away from all 4 sides and the bottom.\nLength: {bx[0]} − 2 = {bx[0] - 2}. Width: {bx[1]} − 2 = {bx[1] - 2}. Height: {bx[2]} − 1 = {bx[2] - 1} (no lid).\n'
   f'{bx[0] - 2} × {bx[1] - 2} × {bx[2] - 1} = {inner}', 'Count in layers / Visualise')

OCT = ['........', '..b##a..', '.######.', '.######.', '..c##d..', '........']
full_c = sum(r_.count('#') for r_ in OCT); half_c = sum(sum(r_.count(ch) for ch in 'abcd') for r_ in OCT); ar3 = full_c + R(half_c, 2)
OC(MS, T, 'spatial', 'The shape is drawn on 1 cm squares, and some of its squares are cut in half along a diagonal. What is the area of the shape?',
   ar3, [(ar3, None), (full_c, 'left out the half squares'), (full_c + half_c, 'counted each half square as a whole square'), (full_c + 1, 'counted the 4 half squares as 1 square'),
         (6 * 4, 'counted every square in the 6 by 4 box round the shape')],
   f'Whole squares: 2 + 6 + 6 + 2 = {full_c}.\nHalf squares: {half_c}, and 2 halves make 1 square: {half_c} ÷ 2 = {half_c // 2}.\n{full_c} + {half_c // 2} = {G(ar3)} cm²', 'Count systematically',
   fmt='cm²', fig=SQ(8, 6, [OCT]))

tk = (50, 20, 30); gapc = 5; vol = tk[0] * tk[1] * (tk[2] - gapc); lit = R(vol, 1000)
OC(MS, T, 'word', f'A fish tank is {tk[0]} cm long, {tk[1]} cm wide and {tk[2]} cm high. It is filled with water to {gapc} cm below the top. How many litres of water are in the tank? (1 L = 1000 cm³)'
   .replace('1000', G(1000)),
   lit, [(lit, None), (R(tk[0] * tk[1] * tk[2], 1000), 'filled the tank to the top'), (R(vol, 10000), 'used 1 L = 10 000 cm³'), (R(vol, 100), 'used 1 L = 100 cm³'),
         (R(tk[0] * tk[1] * gapc, 1000), 'worked out the empty part at the top')],
   f'The water is {tk[2]} − {gapc} = {tk[2] - gapc} cm deep.\nVolume: {tk[0]} × {tk[1]} × {tk[2] - gapc} = {G(vol)} cm³.\n{G(vol)} ÷ {G(1000)} = {G(lit)} L', 'Convert units first', fmt='L')

rp2 = 24; dims = [(a_, rp2 // 2 - a_) for a_ in range(1, rp2 // 2) if a_ <= rp2 // 2 - a_]; best_a = max(a_ * b_ for a_, b_ in dims)
OC(MS, T, 'spatial', f'A rectangle has a perimeter of {rp2} cm. Its sides are whole numbers of centimetres. What is the largest area it can have? (A square counts as a rectangle.)',
   best_a, [(best_a, None), (7 * 5, 'thought a square does not count as a rectangle'), (11 * 1, 'found the smallest area (11 cm by 1 cm)'), (10 * 2, 'stopped at the first pair tried (10 cm by 2 cm)'),
            (rp2, 'thought the area equals the perimeter')],
   f'Two sides (a length and a width) add up to {rp2} ÷ 2 = {rp2 // 2} cm.\n' + ' '.join(f'{a_} by {b_}: {a_ * b_}.' for a_, b_ in dims) + f'\nThe largest area is {best_a} cm²', 'List systematically', fmt='cm²')

cu = (6, 4, 2); ncu = cu[0] * cu[1] * cu[2]; tall = R(ncu, 4)
OC(MS, T, 'spatial', f'A block {cu[0]} cm long, {cu[1]} cm wide and {cu[2]} cm high is made of 1 cm cubes. All the cubes are used to build a tower 2 cm long and 2 cm wide. How tall is the tower?',
   tall, [(tall, None), (ncu, 'gave the number of cubes'), (R(ncu, 2), 'divided 48 by 2 instead of by 2 × 2'), (cu[0], 'kept the 6 cm length as the height'),
          (R(ncu, 12), 'divided 48 by 6 + 4 + 2')],
   f'The block has {cu[0]} × {cu[1]} × {cu[2]} = {ncu} cubes.\nEach layer of the tower has 2 × 2 = 4 cubes.\n{ncu} ÷ 4 = {G(tall)} layers: {G(tall)} cm', 'Count in layers / Visualise', fmt='cm')

# ---- Angles (4)
T = 'Angles'
g1 = 140; eq1 = R(360 - g1, 2)
OC(MS, T, 'spatial', f'Three angles meet at a point. One of them is {g1}°. The other two, marked a, are equal. What size is each angle a?',
   eq1, [(eq1, None), (R(180 - g1, 2), 'used 180° instead of 360°'), (180 - g1, 'used 180° and did not halve'), (360 - g1, 'did not halve'), (R(g1, 2), 'halved 140°')],
   f'Angles at a point add up to 360°.\n360° − {g1}° = {360 - g1}°.\nThe two equal angles share it: {360 - g1}° ÷ 2 = {G(eq1)}°', 'Find the missing value', fmt='°',
   fig=S3.ANG([0, g1, g1 + int(eq1)], [f'{g1}°', 'a', 'a']))

big4 = R(180 * 4, 5)
OC(MS, T, 'spatial', 'The two angles p and q make a straight line. Angle q is 4 times as big as angle p. What size is angle q?',
   big4, [(big4, None), (R(180, 5), 'gave angle p'), (R(180, 4), 'divided 180° by 4'), (180 - R(180, 4), 'divided 180° by 4 and took it from 180°'),
          (R(360 * 4, 5), 'used 360° instead of 180°')],
   f'p and q together are 180°: that is 1 + 4 = 5 equal parts.\nOne part: 180° ÷ 5 = 36°, which is p.\nq = 4 × 36° = {G(big4)}°', 'Bar model', fmt='°',
   fig=S3.ANG([0, int(big4), 180], ['q', 'p', None], lines=[[0, 2]]))

DIRS = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west']
dname = lambda deg: DIRS[(deg % 360) // 45]
face = dname(135 - 270)
OC(MS, T, 'spatial', 'Kai faces north. He turns 135° clockwise. Then he turns 270° anticlockwise. Which way does he face now?',
   face, [(face, face, None), (dname(135 + 270), dname(135 + 270), 'made both turns clockwise'), (dname(135), dname(135), 'made only the first turn'),
          (dname(135 - 180), dname(135 - 180), 'turned back 180° instead of 270°'), (dname(-270), dname(-270), 'made only the second turn')],
   '135° clockwise from north is south-east (90° is east, and 45° more).\nThen 270° anticlockwise is the same as 90° clockwise.\n'
   f'90° clockwise from south-east is {face}', 'Visualise')
assert face == 'south-west'

top_a = 40; base_a = R(180 - top_a, 2)
OC(MS, T, 'spatial', f'A triangle has two equal sides. The angle between the two equal sides is {top_a}°. What size is each of the other two angles?',
   base_a, [(base_a, None), (180 - top_a, 'did not halve'), (180 - 2 * top_a, 'thought 40° is one of the two equal angles'), (R(360 - top_a, 2), 'used 360° instead of 180°'),
            (R(top_a, 2), 'halved 40°')],
   f'The angles of a triangle add up to 180°.\nThe other two angles are equal: 180° − {top_a}° = {180 - top_a}°, and {180 - top_a}° ÷ 2 = {G(base_a)}°', 'Find the missing value', fmt='°')

# ---- Length, mass and capacity (4)
T = 'Length, mass and capacity'
need_g, has_g, bag = 1200, 400, 250; short = need_g - has_g; bags = -(-short // bag)
OC(MS, T, 'word', f'A recipe needs 1.2 kg of flour. Ivy has {has_g} g of flour. Flour is sold in {bag} g bags. What is the smallest number of bags she must buy?',
   bags, [(bags, None), (short // bag, 'rounded 3.2 bags down'), (-(-need_g // bag), 'forgot the 400 g she has'), (-(-(need_g + has_g) // bag), 'added the 400 g she has instead of taking it away'),
          (-(-(12000 - has_g) // bag), 'changed 1.2 kg to 12 000 g')],
   f'1.2 kg = {G(need_g)} g. She needs {G(need_g)} − {has_g} = {short} g more.\n{short} ÷ {bag} = 3.2, so 3 bags are not enough.\nShe must buy {bags} bags', 'Convert units first')

om_s, om_n, sh_c = 1300, 20, 15; om_step = om_s // om_n; el_step = om_step - sh_c; el_n = R(om_s, el_step)
OC(MS, T, 'word', f'Omar walks 13 m in {om_n} equal steps. Each of Ella\'s steps is {sh_c} cm shorter than Omar\'s. How many steps does Ella take to walk 13 m?',
   el_n, [(el_n, None), (om_n, "gave Omar's steps"), (om_n + sh_c, 'added 15 to the number of steps'), (R(13000, el_step), 'changed 13 m to 13 000 cm'),
          (R(130, el_step), 'changed 13 m to 130 cm')],
   f'13 m = {G(om_s)} cm.\nOmar\'s step: {G(om_s)} ÷ {om_n} = {om_step} cm. Ella\'s step: {om_step} − {sh_c} = {el_step} cm.\n{G(om_s)} ÷ {el_step} = {G(el_n)} steps', 'Convert units first')

jl, cup, nc = 350, 150, 3; now_ = jl + nc * cup
OC(MS, T, 'word', f'The jug shows how much water it holds. Leo pours in {nc} cups of water, each {cup} mL. How much water is in the jug now?',
   now_, [(now_, None), (nc * cup, 'gave only the water he poured in'), (jl + cup, 'added only one cup'), (200 + nc * cup, 'read the level as 200 mL, the last number below it'),
          (jl + 350, 'worked out 3 × 150 as 350')],
   f'Each small mark is 50 mL. The water is 3 small marks above 200 mL: {jl} mL.\n{nc} × {cup} mL = {nc * cup} mL.\n{jl} + {nc * cup} = {now_} mL', 'Read the scale',
   fmt='mL', fig=S2.JUG(1000, 200, 50, jl))

sc_kg, bowl, nor = R(12, 10), 200, 5; one_o = R(sc_kg * 1000 - bowl, nor)
OC(MS, T, 'word', f'The scale shows the mass of a bowl with {nor} oranges in it. The bowl alone has a mass of {bowl} g. All the oranges have the same mass. What is the mass of one orange?',
   one_o, [('200 g', one_o, None), ('240 g', R(sc_kg * 1000, nor), 'forgot to take off the bowl'), ('1 kg', 1000, 'gave the mass of all 5 oranges'),
           ('180 g', R(1100 - bowl, nor), 'read the pointer one small mark too low (1.1 kg)'), ('220 g', R(1300 - bowl, nor), 'read the pointer one small mark too high (1.3 kg)')],
   f'The scale shows {G(sc_kg)} kg = {G(sc_kg * 1000)} g.\nThe oranges: {G(sc_kg * 1000)} − {bowl} = {G(sc_kg * 1000 - bowl)} g.\nOne orange: {G(sc_kg * 1000 - bowl)} ÷ {nor} = {G(one_o)} g', 'Read the scale',
   fig=S2.DIAL(2, R(1, 2), R(1, 10), sc_kg, 'kg'))

# ---- Time problems (3)
T = 'Time problems'
dep, arr = hm(22, 50), hm(6, 15) + 1440; fl = arr - dep
def hmin(m_): return f'{m_ // 60} h {m_ % 60} min'
OC(MS, T, 'word', 'A plane takes off at 22:50 and lands at 06:15 the next morning. How long is the flight?',
   fl, [(hmin(fl), fl, None), (hmin(hm(22, 50) - hm(6, 15)), hm(22, 50) - hm(6, 15), 'took 06:15 away from 22:50'),
        (hmin(fl - 60), fl - 60, 'forgot the hour from 23:00 to midnight'), (hmin(hm(8, 25)), hm(8, 25), 'counted 8 hours from 22:00 to 06:00 and added 25 minutes'),
        (hmin(70), 70, 'found only the time up to midnight')],
   '22:50 to midnight: 1 h 10 min.\nMidnight to 06:15: 6 h 15 min.\n1 h 10 min + 6 h 15 min = 7 h 25 min', 'Number line',
   note='batch 1 finds an end time on one day; here the length of time runs past midnight')

BUS = TAB(['Stop', 'Bus A', 'Bus B', 'Bus C'], [('Station', '7:50', '8:15', '8:40'), ('Park Road', '8:02', '8:27', '8:52'), ('School', '8:21', '8:46', '9:11')]); BUS['caption'] = 'Bus timetable'; BUS['compact'] = True
gets = hm(8, 20); busB = (hm(8, 27), hm(8, 46)); tot_w = busB[1] - gets
OC(MS, T, 'word', 'The table shows a morning bus timetable. Noah gets to the Park Road stop at 8:20 am. He takes the next bus. How long after he gets to the stop does he arrive at School?',
   tot_w, [(tot_w, None), (busB[1] - busB[0], 'gave only the bus trip from Park Road to School'), (busB[0] - gets, 'gave only the wait at the stop'),
           (hm(9, 11) - gets, 'took Bus C, the bus after the next one'), (hm(8, 21) - gets, 'read Bus A, which left Park Road at 8:02')],
   f'Bus A left Park Road at 8:02, so the next bus is Bus B at 8:27.\nBus B gets to School at 8:46.\n8:20 to 8:46 is {tot_w} minutes', 'Read the scale', fmt='min', fig=BUS,
   note='batch 1 finds the latest ferry from a rule; here the times are read from a timetable and a wait is added to a trip')

gain, st_c, real = 3, hm(9), hm(17); shows = real + gain * (real - st_c) // 60
OC(MS, T, 'word', 'A clock gains 3 minutes every hour. It is set to the right time at 9:00 am. What time does it show when the right time is 5:00 pm?',
   shows, [(t12(shows), shows, None), (t12(real - gain * 8), real - gain * 8, 'took the minutes away, as if the clock lost time'),
           (t12(real + gain * 9), real + gain * 9, 'counted 9 hours from 9:00 am to 5:00 pm'), (t12(real + gain), real + gain, 'added 3 minutes only once'),
           (t12(real + gain * 4), real + gain * 4, 'counted 4 hours (9 − 5) instead of 8')],
   f'From 9:00 am to 5:00 pm is 8 hours.\nThe clock gains 8 × 3 = 24 minutes.\nIt shows 5:00 pm + 24 minutes = {t12(shows)}', 'Find the rate',
   note='no batch 1 time question has a clock that runs fast')

# ============================================================================ Statistics and probability (8)
# ---- Chance and likelihood (4)
T = 'Chance and likelihood'
rd2, bl2, gn2 = 4, 5, 3; nb2 = R(rd2 + gn2, rd2 + bl2 + gn2)
OC(SP, T, 'data', f'A bag holds {rd2} red, {bl2} blue and {gn2} green marbles. Mei takes one marble without looking. What is the chance that it is not blue?',
   nb2, [(nb2, None), (R(bl2, 12), 'gave the chance that it is blue'), (R(1, 3), 'thought each colour is equally likely (1 of 3 colours)'),
         (R(2, 3), 'thought 2 of the 3 colours are not blue, so 2/3'), (R(gn2, 12), 'gave the chance that it is green')],
   f'There are {rd2} + {bl2} + {gn2} = 12 marbles.\nNot blue: {rd2} red + {gn2} green = {rd2 + gn2} marbles.\nThe chance is {rd2 + gn2} out of 12: {F(nb2)}', 'Use the complement', fmt='frac')

# Phase 4b-2 fix round (PR #44 review): a one-step chance question in place of the two-spin total (Stage 3 only: one-step chance)
p_bg = R(2 + 2, 8)
OC(SP, T, 'data', 'A spinner has 8 equal parts: 3 red, 2 blue, 2 green and 1 yellow. Ana spins it once. What is the chance that it lands on blue or green?',
   p_bg, [(p_bg, None), (R(2, 8), 'counted only blue'), (R(1, 8), 'counted only one part'), (R(3, 8), 'gave the chance of red'), (R(5, 8), 'gave the chance of not red')],
   f'Blue or green: 2 + 2 = 4 of the 8 equal parts.\n4/8 = {F(p_bg)}', 'Use the fraction', fmt='frac',
   replaces=('oc-0szvnfg', 'A spinner has 4 equal parts numbered 1, 2, 3 and 4. Jun spins it twice and adds the two numbers. What is the chance that the total is 5?',
             'two spins are a two-step chance experiment (Stage 4); Stage 3 has one-step chance only'))

rolls = 60; exp_ = rolls * R(2, 6)
OC(SP, T, 'data', f'A normal die is rolled {rolls} times. About how many times would you expect a number greater than 4?',
   exp_, [(exp_, None), (rolls * R(1, 6), 'counted only the 6, not the 5'), (rolls * R(3, 6), 'counted 4 as greater than 4'), (rolls * R(4, 6), 'counted the numbers 4 or less'),
          (R(rolls, 4), 'divided 60 by 4')],
   f'Greater than 4: 5 or 6, which is 2 of the 6 numbers.\n2/6 = 1/3 of the rolls.\n{rolls} ÷ 3 = {G(exp_)}', 'Expected = probability × trials')

bl3 = 15; red3 = bl3 / R(5, 8) * R(3, 8)
OC(SP, T, 'data', f'A bag holds only red and blue counters. The chance of taking a red counter is 3/8. There are {bl3} blue counters. How many red counters are there?',
   red3, [(red3, None), (bl3 / R(5, 8), 'gave the number of counters in the bag'), (bl3 / R(3, 8), 'thought the 15 blue counters are 3/8 of the bag'),
          (bl3 / R(3, 8) - bl3, 'thought the 15 blue counters are 3/8 of the bag, then took them away'), (bl3, 'thought there are as many red counters as blue')],
   f'Red is 3/8 of the counters, so blue is 5/8.\n{bl3} blue counters are 5 eighths: one eighth is {bl3} ÷ 5 = 3.\nRed is 3 eighths: 3 × 3 = {G(red3)}', 'Use the fraction')

# ---- Data displays (4)
T = 'Data displays'
VIS = COL(['Mon', 'Tue', 'Wed', 'Thu'], [25, 30, 15, 20], 5, 'Day', 'Visitors'); tot5 = 125; fri = tot5 - sum(VIS['vals'])
OC(SP, T, 'data', f'The column graph shows the visitors to a museum from Monday to Thursday. There were {tot5} visitors from Monday to Friday. How many visitors came on Friday?',
   fri, [(fri, None), (sum(VIS['vals']), 'gave the visitors from Monday to Thursday'), (tot5 + sum(VIS['vals']), 'added 125 and the four days'), (tot5, 'gave the total for the five days'),
         (tot5 - sum(VIS['vals']) + 5, 'read the Tuesday column one line too low')],
   f'Monday to Thursday: {" + ".join(map(str, VIS["vals"]))} = {sum(VIS["vals"])}.\nFriday: {tot5} − {sum(VIS["vals"])} = {fri}', 'Find the missing value', fig=VIS,
   note='batch 1 compares columns that are shown; here a missing day is found from the total')

LV = {'t': 'line', 'need': 'R', 'x': {'from': 0, 'to': 6, 'step': 1, 'title': 'Time (h)'}, 'y': {'from': 0, 'to': 60, 'step': 10, 'title': 'Water (L)'},
      'series': [{'pts': [[0, 20], [1, 40], [2, 50], [3, 50], [4, 20], [5, 10], [6, 0]], 'l': 'Tank'}]}
pts_ = LV['series'][0]['pts']; falls = {i_: pts_[i_][1] - pts_[i_ + 1][1] for i_ in range(6)}; fast = max(falls, key=falls.get)
hr = lambda i_: f'Between {i_} h and {i_ + 1} h'
OC(SP, T, 'data', 'The line graph shows the water in a tank over 6 hours. In which hour did the amount of water go down the fastest?',
   hr(fast), [(hr(fast), hr(fast), None), (hr(5), hr(5), 'picked the hour that ends with the least water'), (hr(0), hr(0), 'picked the steepest rise, not the steepest fall'),
              (hr(2), hr(2), 'picked the flat part, where the tank was fullest'), (hr(4), hr(4), 'picked the hour after the steep line')],
   'Find the change in each hour: 0 to 1 h up 20 L, 1 to 2 h up 10 L, 2 to 3 h no change, 3 to 4 h down 30 L, 4 to 5 h down 10 L, 5 to 6 h down 10 L.\n'
   f'The biggest fall is 30 L, {hr(fast).lower()}', 'Read the scale', fig=LV,
   note='batch 1 has no line graph; here the steepest part of a line is found')
assert fast == 3

SEC = {'t': 'sector', 'need': 'R', 'cats': ['Tennis', 'Netball', 'Swimming', 'Soccer'], 'vals': [5, 20, 5, 10], 'pct': False}   # the two small sectors apart (their names outside)
n_sec = 40; ten_s = 5; soc_ten = 10 + ten_s
OC(SP, T, 'data', f'The sector graph shows the favourite sports of {n_sec} students. The Netball sector is half of the circle, the Soccer sector is a quarter, and the Tennis and Swimming sectors are equal. How many students chose Soccer or Tennis?',
   soc_ten, [(soc_ten, None), (10, 'gave only the students who chose Soccer'), (20, 'gave the number for Netball'), (30, 'gave the number for Netball and Soccer together'),
             (n_sec - ten_s, 'took away only the Swimming students from 40')],
   f'Netball: half of {n_sec} = 20. Soccer: a quarter of {n_sec} = 10.\nTennis and Swimming together: {n_sec} − 20 − 10 = 10. They are equal: 10 ÷ 2 = {ten_s} each.\nSoccer or Tennis: 10 + {ten_s} = {soc_ten}', 'Use the fraction', fig=SEC,
   note='batch 1 has no sector graph; here fractions of a circle give the numbers')

COLS = TAB(['Colour', 'Number of students'], [('Red', 7), ('Blue', 9), ('Green', '?'), ('Yellow', 6), ('Total', 32)])
grn = 32 - 7 - 9 - 6; fg = R(grn, 32)
OC(SP, T, 'data', 'The table shows the favourite colours of a class, with one number missing. What fraction of the class chose green?',
   fg, [(fg, None), (grn, 'gave the number of students, not the fraction'), (R(grn, 30), 'used 30 students instead of 32 (10 out of 30)'),
        (R(grn, 32 - grn), 'compared green with the other students (10 out of 22)'), (R(32 - 7 - 9, 32), 'forgot yellow when finding green')],
   f'Green: 32 − 7 − 9 − 6 = {grn}.\nThe fraction is {grn} out of 32: {grn}/32 = {F(fg)}', 'Find the missing value', fmt='frac', fig=COLS,
   note='batch 1 checks statements about a complete table; here a missing number is found first and then given as a fraction')

# ============================================================================ key placement (each batch on its own: batch 1 exactly as in Phase 4b-1)
BATCH = 3
# Phase 4b-3, batch 3 (50 questions): Number and algebra 25, Measurement and space 17, Statistics and probability 8. New topics
# (not in batches 1-2): Multiplication and division, Position, maps and directions, 3D objects and views. A question in
# a topic an earlier batch has carries a note: how it differs from batches 1 and 2 (review doc only).

# ============================================================================ Number and algebra (25)
# ---- Multiplication and division (7)
T = 'Multiplication and division'
rw, ch, brk = 23, 18, 9; chairs = rw * ch - brk
OC(NA, T, 'word', f'A school hall has {rw} rows of {ch} chairs. {brk} of the chairs are broken and are taken away. How many chairs are left?',
   chairs, [(chairs, None), (rw * ch, 'forgot to take away the broken chairs'), (20 * ch + 3 * 8 - brk, 'worked out 23 × 18 as 20 × 18 + 3 × 8 (384)'),
            (rw * ch - ch, 'took away a whole row of 18 chairs instead of 9'), (rw * ch + brk, 'added the 9 chairs instead of taking them away')],
   f'Split 23 into 20 and 3: 20 × {ch} = {20 * ch} and 3 × {ch} = {3 * ch}.\n{20 * ch} + {3 * ch} = {rw * ch} chairs.\n{rw * ch} − {brk} = {chairs} chairs', 'Split and rearrange')

wrong_ans = 216; start_n = R(wrong_ans, 6); right_ans = start_n / 6
OC(NA, T, 'word', f'Mia should have divided a number by 6, but she multiplied it by 6 instead. Her answer was {wrong_ans}. What should her answer have been?',
   right_ans, [(right_ans, None), (start_n, 'gave the number she started with'), (wrong_ans, 'gave her wrong answer'), (wrong_ans * 6, 'multiplied 216 by 6'),
               (start_n - 6, 'took 6 away from 36 instead of dividing by 6')],
   f'Undo the multiplying: {wrong_ans} ÷ 6 = {G(start_n)}, the number she started with.\nNow do what she should have done: {G(start_n)} ÷ 6 = {G(right_ans)}.\nCheck: {G(right_ans)} × 6 = {G(start_n)}', 'Working backwards')

hd = R(16 * 35, 8); assert hd == 70
OC(NA, T, 'pattern', '16 × 35 is the same as 8 × ? What is the missing number?',
   hd, [(hd, None), (35, 'halved 16 but did not change 35'), (35 * 4, 'multiplied 35 by 4 instead of by 2'), (8 * 35, 'worked out 8 × 35'), (16 * 35, 'gave the value of 16 × 35')],
   '8 is half of 16.\nTo keep the answer the same, double the other number: 35 × 2 = 70.\nCheck: 16 × 35 = 560 and 8 × 70 = 560', 'Spot the structure')

stu, seats, cost_b = 230, 40, 120; buses = -(-stu // seats); bus_cost = buses * cost_b
OC(NA, T, 'word', f'Each bus holds {seats} students. {stu} students go on a trip. Each bus costs ${cost_b}. What is the cost of the buses?',
   bus_cost, [(bus_cost, None), ((stu // seats) * cost_b, 'used 5 buses (230 ÷ 40 rounded down)'), (R(stu, seats) * cost_b, 'paid for 5.75 buses'),
              ((buses + 1) * cost_b, 'used one bus too many (7)'), (cost_b, 'gave the cost of one bus')],
   f'{stu} ÷ {seats} = 5 remainder {stu % seats}: 5 buses hold {5 * seats} students, and {stu % seats} more need a bus.\nThey need {buses} buses.\n{buses} × ${cost_b} = ${G(bus_cost)}',
   'Think about the remainder', fmt='money')

divs = [d for d in range(1, 101) if 100 % d == 0]
OC(NA, T, 'pattern', 'How many whole numbers from 1 to 100 divide exactly into 100?',
   len(divs), [(len(divs), None), (len(divs) - 1, 'left out 100 itself'), (len(divs) - 2, 'left out 1 and 100'), (len(divs) + 1, 'counted 10 twice (10 × 10)'),
               (5, 'stopped at 10 (1, 2, 4, 5, 10)')],
   'Find them in pairs that multiply to 100: 1 × 100, 2 × 50, 4 × 25, 5 × 20, 10 × 10.\nThe numbers are 1, 2, 4, 5, 10, 20, 25, 50, 100 (10 is counted once).\n'
   f'That is {len(divs)} numbers', 'List systematically')

muf, per_box, per_crate = 400, 6, 8; per_c = per_box * per_crate; crates = muf // per_c
OC(NA, T, 'word', f'A baker puts {per_box} muffins in each box and {per_crate} boxes in each crate. She makes {muf} muffins. How many crates can she fill completely?',
   crates, [(crates, None), (crates + 1, 'rounded 8.33 crates up'), (muf // per_box, 'gave the number of full boxes'), (muf // per_crate, 'divided 400 by 8 only'),
            (muf // (per_box + per_crate), 'used 6 + 8 = 14 muffins in a crate')],
   f'One crate holds {per_box} × {per_crate} = {per_c} muffins.\n{muf} ÷ {per_c} = {crates} remainder {muf % per_c}.\nThe last {muf % per_c} muffins do not fill a crate, so {crates} crates are full',
   'Think about the remainder')

nn = 999 * 8
OC(NA, T, 'pattern', 'Kofi works out 99 × 7 as 100 × 7 − 7. Using the same idea, what is 999 × 8?',
   nn, [(nn, None), (8000 - 1, 'took away 1 instead of 8'), (8000 - 80, 'took away 80 instead of 8'), (8000 + 8, 'added 8 instead of taking it away'),
        (8000 - 800, 'took away 800 instead of 8')],
   '999 is 1 less than 1 000, so 999 × 8 is 8 less than 1 000 × 8.\n1 000 × 8 = 8 000.\n8 000 − 8 = 7 992', 'Spot the structure')

# ---- Number puzzles (4)
T = 'Number puzzles'
sam = [n_ for n_ in range(21, 50) if n_ % 7 == 0 and n_ % 5 == 3]; assert len(sam) == 1; sam = sam[0]
OC(NA, T, 'pattern', 'Sam thinks of a whole number between 20 and 50. It is a multiple of 7. When it is divided by 5, the remainder is 3. What is Sam\'s number?',
   sam, [(sam, None), (21, 'took the first multiple of 7 and did not check the remainder'), (35, 'chose a multiple of 5 (remainder 0)'), (42, 'stopped at remainder 2'),
         (33, 'took 30 + 3, which is not a multiple of 7')],
   'Multiples of 7 between 20 and 50: 21, 28, 35, 42, 49.\nRemainders when divided by 5: 1, 3, 0, 2, 4.\nOnly 28 leaves 3', 'List systematically',
   note='it joins two conditions on one number (a multiple of 7 and a remainder with 5) in a range, where batch 1 asks for the smallest number with the same remainder for four divisors')

best = max((10 * a + b) * (10 * c + d) for a, b, c, d in itertools.permutations([3, 4, 5, 6]))
OC(NA, T, 'pattern', 'Ella uses each of the digits 3, 4, 5 and 6 once to make two 2-digit numbers. She multiplies the two numbers. What is the largest answer she can get?',
   best, [(best, None), (64 * 53, 'put 6 and 5 in the tens places but paired 6 with 4 (64 × 53)'), (65 * 43, 'put the two largest digits together (65 × 43)'),
          (6543, 'made the largest 4-digit number instead of multiplying'), (63 + 54, 'added the two numbers instead of multiplying')],
   'The largest digits, 6 and 5, go in the tens places.\nTry both ways: 63 × 54 = 3 402 and 64 × 53 = 3 392.\nThe largest answer is 3 402 (63 × 54)', 'Guess and check',
   note='it finds the best arrangement of digits for a product, where batch 1 counts how many numbers the digits make')

cons = [n_ for n_ in range(1, 90) if 4 * n_ + 6 == 90]; assert cons == [21]; c_top = cons[0] + 3
OC(NA, T, 'pattern', 'Four whole numbers in a row (like 7, 8, 9, 10) add up to 90. What is the largest of the four numbers?',
   c_top, [(c_top, None), (cons[0], 'gave the smallest number'), (R(90, 4), 'gave 90 ÷ 4, the middle of the four numbers'), (cons[0] + 2, 'gave the third number'),
           (30, 'divided 90 by 3')],
   '90 ÷ 4 = 22.5, so the numbers sit on either side of 22.5: 21, 22, 23, 24.\nCheck: 21 + 22 + 23 + 24 = 90.\nThe largest is 24', 'Spot the structure',
   note='it uses numbers in a row and their middle value, where batch 2 finds three different numbers from both a sum and a product')

d3 = sorted(100 * a + 10 * b + c for a, b, c in itertools.permutations(range(1, 10), 3) if a * b * c == 24)[0]
OC(NA, T, 'pattern', 'A 3-digit number has three different digits, and its digits multiply to 24. What is the smallest such number?',
   d3, [(d3, None), (146, 'found 1, 4 and 6 but not 1, 3 and 8'), (183, 'found 1, 3 and 8 but did not put them smallest first'), (234, 'used 2, 3 and 4, the first set that came to mind'),
        (831, 'gave the largest number made from 1, 3 and 8')],
   'Digits that multiply to 24, all different: 1, 3, 8 or 1, 4, 6 or 2, 3, 4.\nThe smallest numbers they make: 138, 146, 234.\nThe smallest is 138', 'List systematically',
   note='it multiplies the digits and asks for the smallest number, where batch 1 adds the digits and gives clues about each place')

# ---- Fractions and decimals (4)
T = 'Fractions and decimals'
FRC = [R(2, 5), R(5, 8), R(3, 7), R(7, 12), R(9, 20)]; close = min(FRC, key=lambda x: abs(x - R(1, 2)))
OC(NA, T, 'pattern', 'Which of these fractions is closest to 1/2?',
   close, [(close, None), (R(2, 5), 'thought 2/5 is closest because 2.5 is half of 5 (it is 1/10 away)'), (R(5, 8), 'thought 5/8 is closest because 4 is half of 8 (it is 1/8 away)'),
           (R(3, 7), 'found 3/7 is 1/14 from a half but did not check the others'), (R(7, 12), 'found 7/12 is 1/12 from a half, but 1/20 is closer')],
   'Compare each fraction with a half: 2/5 is 1/10 less, 5/8 is 1/8 more, 3/7 is 1/14 less, 7/12 is 1/12 more, 9/20 is 1/20 less.\n'
   'The smallest gap is 1/20.\n9/20 is the closest to 1/2', 'Benchmark fractions', fmt='frac',
   note='it compares five fractions with 1/2, where batch 2 works with fractions of amounts and of a bar')

piz, sl = R(5, 2), R(1, 8); slices = piz / sl
OC(NA, T, 'word', 'Mei has two and a half pizzas. She cuts all of them into slices that are each 1/8 of a pizza. How many slices does she get?',
   slices, [(slices, None), (2 * 8, 'cut only the 2 whole pizzas'), (piz * 4, 'cut each pizza into quarters'), (3 * 8, 'took two and a half as 3 pizzas'),
            (2 * 8 + 2, 'counted the half pizza as 2 slices')],
   'Each whole pizza makes 8 slices: 2 × 8 = 16.\nHalf a pizza makes 4 slices.\n16 + 4 = 20 slices', 'Use the same-size whole',
   note='it divides by a unit fraction (how many eighths in two and a half), where batch 2 divides decimals in metres')

drank = 300; full_b = drank / (R(3, 4) - R(1, 2))
OC(NA, T, 'word', f'Ben\'s water bottle is 3/4 full. He drinks {drank} mL. Now the bottle is 1/2 full. How much water does the bottle hold when it is full?',
   full_b, [(full_b, None), (drank, 'gave the amount for 1/4 of the bottle'), (R(drank * 4, 3), 'took 300 mL as 3/4 of the bottle'), (2 * drank, 'took 300 mL as half of the bottle'),
            (3 * drank, 'gave the amount when the bottle is 3/4 full')],
   f'He drank 3/4 − 1/2 = 1/4 of the bottle.\nSo 1/4 of the bottle is {drank} mL.\nThe full bottle holds 4 × {drank} = {G(full_b)} mL', 'Bar model', fmt='mL',
   note='the known amount is the gap between two fractions of the same bottle, where in batch 2 a known number of pens is the part left over')

OC(NA, T, 'pattern', 'Which fraction is equal to 0.375?',
   R(3, 8), [('3/8', R(3, 8), None), ('375/100', R(375, 100), 'used hundredths for three decimal places'), ('3/75', R(3, 75), 'wrote the digits 3 and 75 as the top and bottom numbers'),
             ('37/100', R(37, 100), 'dropped the last digit'), ('3/5', R(3, 5), 'used the first and last digits')],
   '0.375 = 375 thousandths = 375/1 000.\nDivide the top and bottom by 125: 375 ÷ 125 = 3 and 1 000 ÷ 125 = 8.\nSo 0.375 = 3/8 (check: 3 ÷ 8 = 0.375)', 'Spot the structure',
   note='it changes a decimal into a fraction, where batch 2 adds and compares decimals')

# ---- Number patterns (3)
T = 'Number patterns'
sq_d = 10 ** 2 - 9 ** 2
OC(NA, T, 'pattern', 'Step 1 of a dot pattern has 1 dot, step 2 has 4 dots in a 2 by 2 square, step 3 has 9 dots in a 3 by 3 square, and so on. How many more dots does step 10 have than step 9?',
   sq_d, [(sq_d, None), (100, 'gave the dots in step 10'), (81, 'gave the dots in step 9'), (2 * 9, 'added 9 dots to two sides but forgot the corner dot'), (10, 'added only one row of 10')],
   'Step 10 has 10 × 10 = 100 dots and step 9 has 9 × 9 = 81 dots.\n100 − 81 = 19.\nCheck: a 9 by 9 square grows to 10 by 10 with a new row of 9, a new column of 9 and 1 corner dot: 9 + 9 + 1 = 19', 'Spot the structure',
   note='it compares two square numbers next to each other, where batch 2 counts the border of a tile square')

tri = [1, 1, 2]
while len(tri) < 10: tri.append(sum(tri[-3:]))
OC(NA, T, 'pattern', 'In the pattern 1, 1, 2, 4, 7, 13, … each number is the sum of the three numbers before it. What is the 9th number?',
   tri[8], [(tri[8], None), (tri[7], 'gave the 8th number'), (tri[9], 'gave the 10th number'), (tri[6] + tri[7], 'added only the two numbers before it (24 + 44)'),
            (sum(tri[4:8]), 'added the four numbers before it')],
   'Keep adding the last three numbers: 4 + 7 + 13 = 24, 7 + 13 + 24 = 44, 13 + 24 + 44 = 81.\nThe pattern is 1, 1, 2, 4, 7, 13, 24, 44, 81.\nThe 9th number is 81', 'Work step by step',
   note='each number is the sum of the three before it and a term is asked, where batch 1 adds two numbers and counts the even ones')

before7 = sum(range(1, 7)); first7 = 2 * (before7 + 1) - 1
OC(NA, T, 'pattern', 'Odd numbers are written in rows. Row 1: 1. Row 2: 3, 5. Row 3: 7, 9, 11. Row 4: 13, 15, 17, 19. And so on. What is the first number in row 7?',
   first7, [(first7, None), (first7 - 2, 'gave the last number in row 6'), (first7 + 2, 'gave the second number in row 7'), (49, 'used 7 × 7'),
            (before7, 'gave how many numbers come before row 7')],
   f'Rows 1 to 6 hold 1 + 2 + 3 + 4 + 5 + 6 = {before7} odd numbers.\nThe first number in row 7 is the {before7 + 1}nd odd number.\nThe {before7 + 1}nd odd number is 2 × {before7 + 1} − 1 = {first7}',
   'Spot the structure', note='it places odd numbers in growing rows and finds the start of a row, where batch 2 stacks tins and counts all of them')

# ---- Money and shopping (3)
T = 'Money and shopping'
fee, per_t, bill = 15, R(1, 10), R(2340, 100); texts = (bill - fee) / per_t
OC(NA, T, 'word', f'A phone plan costs ${fee} a month plus 10c for each text. In March, Lily\'s bill was ${M(bill)[1:]}. How many texts did she send?',
   texts, [(texts, None), (bill / per_t, 'divided the whole bill by 10c'), ((bill - fee) * 100, 'used 1c for each text'), (fee / per_t, 'divided the $15 by 10c'),
           (bill - fee, 'gave the dollars left for texts as the number of texts')],
   f'Take off the monthly cost: ${M(bill)[1:]} − ${fee} = ${M(bill - fee)[1:]}.\n${M(bill - fee)[1:]} is {G((bill - fee) * 100)} cents.\n{G((bill - fee) * 100)} ÷ 10 = {G(texts)} texts',
   'Working backwards', fmt='num', note='a fixed charge is taken off before dividing by the price of one text, where batch 1 mixes two prices in one group')

cost_p, sell_p = R(4, 6), R(3, 4); profit1 = sell_p - cost_p; npens = 10 / profit1
OC(NA, T, 'word', 'A shop buys pens at 6 for $4 and sells them at 4 for $3. How many pens must it sell to make a profit of $10?',
   npens, [(npens, None), (12, 'found that 12 pens make $1 profit but did not multiply by 10'), (40, 'took $1 profit for each pack of 4 sold'), (60, 'took $1 profit for each pack of 6 bought'),
           (100, 'thought each 10 pens (6 + 4) make $1')],
   '12 pens cost 2 × $4 = $8 (two packs of 6) and sell for 3 × $3 = $9 (three packs of 4).\nSo 12 pens make $1 profit.\nFor $10: 10 × 12 = 120 pens', 'Lowest common multiple',
   note='it finds the profit on a number of pens that fits both pack sizes, where batch 1 compares the cost of two pack sizes for one buyer')

price_b = 8; want_b = 10
buy_b = min(b_ for b_ in range(1, 20) if b_ + b_ // 3 >= want_b)
OC(NA, T, 'word', f'A bookshop gives 1 free book for every 3 books you buy. Each book costs ${price_b}. Leo wants to go home with {want_b} books. What is the least he can pay?',
   buy_b * price_b, [(buy_b * price_b, None), (want_b * price_b, 'paid for all 10 books'), ((buy_b - 1) * price_b, 'bought 7 books, which with 2 free make only 9'),
                     (R(want_b * price_b * 3, 4), 'took a quarter off the price of 10 books'), ((buy_b + 1) * price_b, 'bought 9 books')],
   f'Buying 7 books gives 2 free: 9 books, not enough.\nBuying 8 books gives 2 free (for 6 of them): 10 books.\n8 × ${price_b} = ${buy_b * price_b}', 'Guess and check', fmt='money',
   note='the offer gives free books and he must reach a number of books, where batch 1 buys packs at a cheaper pack price')

# ---- Rates and sharing (2)
T = 'Rates and sharing'
lpk, km_t, fuel = 6, 450, 2; litres = R(lpk * km_t, 100); fcost = litres * fuel
OC(NA, T, 'word', f'A car uses {lpk} L of fuel for every 100 km. Fuel costs ${fuel} a litre. How much does the fuel cost for a {km_t} km trip?',
   fcost, [(fcost, None), (litres, 'gave the litres of fuel, not the cost'), (lpk * fuel, 'gave the cost for 100 km'), (R(km_t, lpk) * fuel, 'divided 450 by 6 instead of using 6 L for each 100 km'),
           (4 * lpk * fuel, 'used 400 km (4 lots of 100 km)')],
   f'{km_t} km is 4.5 lots of 100 km.\nFuel: 4.5 × {lpk} L = {G(litres)} L.\nCost: {G(litres)} × ${fuel} = ${G(fcost)}', 'Unit rate', fmt='money',
   note='it chains two rates (litres per 100 km, then dollars per litre), where batch 2 shares work between workers')

wsp, wmin, bsp = 4, 45, 12; dist = R(wsp * wmin, 60); bmin = dist / bsp * 60
OC(NA, T, 'word', f'Ravi walks to school at {wsp} km an hour, and it takes him {wmin} minutes. How long does the same trip take on his bike at {bsp} km an hour?',
   bmin, [(f'{G(bmin)} min', bmin, None), (f'{G(dist)} min', dist, 'gave the distance (3 km) as the time'), (f'{G(R(wmin, 2))} min', R(wmin, 2), 'thought 3 times as fast takes half the time'),
          (f'{wmin} min', wmin, 'thought the time stays the same'), (f'{wmin * 3} min', wmin * 3, 'multiplied by 3 instead of dividing')],
   f'In 45 minutes (3/4 of an hour) he walks 3/4 × {wsp} = {G(dist)} km.\nOn the bike he goes {bsp} km in 60 minutes, so 1 km takes 5 minutes.\n{G(dist)} km takes {G(dist)} × 5 = {G(bmin)} minutes',
   'Find the rate', note='it uses a speed to find a distance and then a new time, where batch 2 shares work between workers')

# ---- Place value and estimation (2)
T = 'Place value and estimation'
ex = 398 * 52; ests = [2000, 15000, 20000, 24000, 200000]; close_e = min(ests, key=lambda x: abs(x - ex))
OC(NA, T, 'pattern', 'Without working it out exactly, which of these is closest to 398 × 52?',
   close_e, [(close_e, None), (2000, 'lost a zero (400 × 5)'), (200000, 'added a zero'), (15000, 'rounded both numbers down a long way (300 × 50)'), (24000, 'rounded 52 up to 60')],
   '398 is close to 400 and 52 is close to 50.\n400 × 50 = 20 000.\nSo 398 × 52 is close to 20 000 (it is 20 696)', 'Spot the structure',
   note='it estimates a product by rounding, where batch 2 rounds a single number')

cands = [R(425, 100), R(428, 100), R(434, 100), R(4349, 1000), R(435, 100)]
def r1(x): return (x * 10 + R(1, 2)) // 1 / 10
notr = [c_ for c_ in cands if r1(c_) != R(43, 10)]; assert len(notr) == 1
OC(NA, T, 'pattern', 'A number is rounded to one decimal place, and the answer is 4.3. Which of these could NOT be the number?',
   notr[0], [('4.35', R(435, 100), None), ('4.25', R(425, 100), 'thought 4.25 rounds down to 4.2 (it rounds up to 4.3)'),
             ('4.349', R(4349, 1000), 'thought the 9 at the end makes 4.349 round up to 4.4'), ('4.28', R(428, 100), 'looked at the 8 and thought 4.28 rounds past 4.3'),
             ('4.34', R(434, 100), 'thought 4.34 is too far from 4.3')],
   'Numbers that round to 4.3 are from 4.25 up to (but not including) 4.35.\n4.25, 4.28, 4.34 and 4.349 are in that range.\n4.35 rounds up to 4.4', 'Number line',
   note='it asks which number cannot round to a given decimal, where batch 2 rounds whole numbers to tens and hundreds')

# ============================================================================ Measurement and space (17)
# ---- Position, maps and directions (5)
T = 'Position, maps and directions'
nroutes = len(set(itertools.permutations('RRRUUU')))
OC(MS, T, 'spatial', 'A robot moves from Home to Park, one square at a time, only to the right or up. How many different shortest routes can it take?',
   nroutes, [(nroutes, None), (6, 'counted the squares moved (3 + 3)'), (9, 'multiplied 3 by 3'), (2, 'counted only "all right, then all up" and "all up, then all right"'),
             (8, 'doubled three times (2 × 2 × 2)')],
   'Write in each square how many shortest routes reach it. Every square in Home\'s row or column (to the right or above) gets 1.\n'
   'Every other square gets the number below it plus the number to its left; row by row up from Home: 1, 1, 1, 1 / 1, 2, 3, 4 / 1, 3, 6, 10 / 1, 4, 10, 20.\n'
   'Park gets 20 routes', 'Count systematically', fig=S2.GM(6, 5, marks=[('B1', 'Home'), ('E4', 'Park')]))

def walk(start, legs):
    c_, r_ = ord(start[0]) - 65, int(start[1:])
    for dx, dy, n_ in legs: c_ += dx * n_; r_ += dy * n_
    return f'{chr(65 + c_)}{r_}'
end_rt = walk('A3', [(1, 0, 3), (0, 1, 2), (-1, 0, 1)])
OC(MS, T, 'spatial', 'Leo starts in the square marked S, facing east. He moves 3 squares forward, turns 90° anticlockwise and moves 2 squares, then turns 90° anticlockwise again and moves 1 square. Which square is he in now?',
   end_rt, [(end_rt, end_rt, None), (walk('A3', [(1, 0, 3), (0, -1, 2), (-1, 0, 1)]), walk('A3', [(1, 0, 3), (0, -1, 2), (-1, 0, 1)]), 'turned clockwise both times'),
            (walk('A3', [(1, 0, 3), (0, 1, 2), (1, 0, 1)]), walk('A3', [(1, 0, 3), (0, 1, 2), (1, 0, 1)]), 'turned clockwise the second time'),
            (walk('A3', [(1, 0, 2), (0, 1, 1)]), walk('A3', [(1, 0, 2), (0, 1, 1)]), 'counted the square he started in as a move each time'),
            (walk('A3', [(1, 0, 2), (0, 1, 3), (-1, 0, 1)]), walk('A3', [(1, 0, 2), (0, 1, 3), (-1, 0, 1)]), 'swapped the 3 squares and the 2 squares')],
   'Facing east, 3 squares: A3 → D3.\n90° anticlockwise from east is north; 2 squares: D3 → D5.\n90° anticlockwise from north is west; 1 square: D5 → C5', 'Draw a diagram',
   fig=S2.GM(6, 6, marks=[('A3', 'S')], compass=True))
assert end_rt == 'C5'

sc_m, map_cm = 250, R(74, 10); real = sc_m * map_cm
OC(MS, T, 'word', f'On a map, 1 cm stands for {sc_m} m. Two towns are {G(map_cm)} cm apart on the map. How far apart are they really?',
   real, [('1.85 km', real, None), ('18.5 km', real * 10, 'used 2 500 m for each centimetre'), (f'{G(sc_m * 7)} m', sc_m * 7, 'used 7 cm and dropped the 0.4'),
          ('185 m', R(real, 10), 'multiplied 7.4 by 25'), ('257.4 m', sc_m + map_cm, 'added 7.4 to 250')],
   f'7 cm stands for 7 × {sc_m} = {G(7 * sc_m)} m, and 0.4 cm stands for 0.4 × {sc_m} = {G(R(4, 10) * sc_m)} m.\n{G(7 * sc_m)} + {G(R(4, 10) * sc_m)} = {G(real)} m.\n{G(real)} m = 1.85 km',
   'Convert units first')

OC(MS, T, 'spatial', 'Three corners of a square are at (2, 1), (5, 1) and (5, 4). What are the coordinates of the fourth corner?',
   '(2, 4)', [('(2, 4)', '(2, 4)', None), ('(4, 2)', '(4, 2)', 'wrote the two numbers the other way round'), ('(2, 5)', '(2, 5)', 'went up 4 from y = 1 instead of 3'),
              ('(1, 4)', '(1, 4)', 'went one too far to the left'), ('(2, 3)', '(2, 3)', 'counted the squares above y = 1 as 2 instead of 3')],
   'The side from (2, 1) to (5, 1) goes 3 across, so the square\'s sides are 3 long.\nFrom (5, 1) to (5, 4) goes 3 up.\nThe fourth corner is 3 up from (2, 1): (2, 4)', 'Draw a diagram')

legs = [('north', 300), ('east', 400), ('south', 300)]; away = 400
OC(MS, T, 'spatial', 'From her house, Mia walks 300 m north, then 400 m east, then 300 m south. How far is she from her house now?',
   away, [('400 m', away, None), (f'{G(1000)} m', 1000, 'added every part of the walk'), ('700 m', 700, 'added 300 m and 400 m'), ('100 m', 100, 'took 300 m away from 400 m'),
          ('600 m', 600, 'added the two 300 m parts')],
   'The 300 m north and the 300 m south cancel out: she is back level with her house.\nOnly the 400 m east is left.\nShe is 400 m east of her house', 'Draw a diagram')

# ---- 3D objects and views (4)
T = '3D objects and views'
pv_ = 12; pend = pv_ // 2; pedges = 3 * pend
OC(MS, T, 'spatial', 'A prism has 12 vertices (corners). How many edges does it have?',
   pedges, [(pedges, None), (pv_, 'gave the number of vertices'), (pend + 2, 'gave the number of faces'), (2 * pv_, 'doubled the vertices'), (pend, 'gave the sides of one end')],
   'A prism has two equal ends. 12 vertices means each end has 6 corners: a hexagonal prism.\nEach end has 6 edges, and 6 edges join the two ends.\n6 + 6 + 6 = 18 edges', 'Visualise')

VH = [[2, 3, 1], [1, 1, 2]]; front = sum(max(col) for col in zip(*VH)); side = sum(max(r_) for r_ in VH)
OC(MS, T, 'spatial', 'This model is made of cubes. Its front row is the row nearer to you in the picture. Leo looks at the model from straight in front. How many squares does he see?',
   front, [(front, None), (cube_count(VH), 'counted every cube'), (sum(VH[-1]), 'counted only the front row'), (side, 'counted the squares seen from the side'),
           (sum(VH[0]), 'counted only the back row')],
   'From the front, each column shows its tallest stack.\nLeft: the taller of 2 and 1 is 2. Middle: the taller of 3 and 1 is 3. Right: the taller of 1 and 2 is 2.\n2 + 3 + 2 = 7 squares',
   'Count in layers / Visualise', fig=CUBES(VH))

SOL = {'triangular prism': (5, 9, 6), 'square pyramid': (5, 8, 5), 'triangular pyramid': (4, 6, 4), 'pentagonal pyramid': (6, 10, 6), 'rectangular prism': (6, 12, 8)}
for f_, e_, v_ in SOL.values(): assert f_ + v_ - e_ == 2
sol = [k_ for k_, v_ in SOL.items() if v_ == (5, 9, 6)][0]
OC(MS, T, 'spatial', 'Which solid has exactly 5 faces, 9 edges and 6 vertices?',
   sol, [(sol, sol, None), ('square pyramid', 'square pyramid', 'matched only the 5 faces (it has 8 edges and 5 vertices)'),
         ('pentagonal pyramid', 'pentagonal pyramid', 'matched only the 6 vertices (it has 6 faces and 10 edges)'),
         ('triangular pyramid', 'triangular pyramid', 'saw "triangular" and chose the pyramid (4 faces, 6 edges)'),
         ('rectangular prism', 'rectangular prism', 'thought of a box with no lid (a closed box has 6 faces and 12 edges)')],
   'A triangular prism has 2 triangle ends and 3 rectangles: 5 faces.\nEdges: 3 on each end and 3 joining them: 9. Vertices: 3 on each end: 6.\nA square pyramid has 8 edges, so it does not match', 'Visualise')

cube_routes = len(set(itertools.permutations('xyz')))
OC(MS, T, 'spatial', 'An ant walks along the edges of a cube from one corner to the corner furthest away from it. It walks along as few edges as possible. How many different routes can it take?',
   cube_routes, [(cube_routes, None), (3, 'counted the edges on one route'), (12, 'counted all the edges of the cube'), (8, 'counted the corners of the cube'), (9, 'multiplied 3 by 3')],
   'The furthest corner is 1 edge across, 1 edge back and 1 edge up: every shortest route uses 3 edges, one in each direction.\n'
   'The first edge can go 3 ways, then 2 ways, then 1 way.\n3 × 2 × 1 = 6 routes', 'Count systematically')

# ---- Area and volume (2)
T = 'Area and volume'
gl_, gw_ = 12, 8; path_a = gl_ * gw_ - (gl_ - 2) * (gw_ - 2)
OC(MS, T, 'spatial', f'A rectangular garden is {gl_} m long and {gw_} m wide. A path 1 m wide runs all the way round the inside edge of the garden. What is the area of the path?',
   path_a, [(f'{path_a} m²', path_a, None), (f'{2 * (gl_ + gw_)} m²', 2 * (gl_ + gw_), 'used the perimeter (40 m) and counted each corner twice'),
            (f'{(gl_ + 2) * (gw_ + 2) - gl_ * gw_} m²', (gl_ + 2) * (gw_ + 2) - gl_ * gw_, 'put the path round the outside of the garden'),
            (f'{(gl_ - 2) * (gw_ - 2)} m²', (gl_ - 2) * (gw_ - 2), 'gave the area inside the path'), (f'{gl_ * gw_} m²', gl_ * gw_, 'gave the area of the whole garden')],
   f'The whole garden: {gl_} × {gw_} = {gl_ * gw_} m².\nInside the path: ({gl_} − 2) × ({gw_} − 2) = {gl_ - 2} × {gw_ - 2} = {(gl_ - 2) * (gw_ - 2)} m².\n'
   f'The path: {gl_ * gw_} − {(gl_ - 2) * (gw_ - 2)} = {path_a} m²', 'Subtract areas',
   note='the path is a frame found by taking one rectangle from another, where batch 2 splits an L-shape into rectangles')

bl, bw, bh, ce = 10, 6, 4, 2; ncb = (bl // ce) * (bw // ce) * (bh // ce)
OC(MS, T, 'word', f'A block of cheese is {bl} cm long, {bw} cm wide and {bh} cm high. It is cut into cubes with edges of {ce} cm. How many cubes are there?',
   ncb, [(ncb, None), (bl * bw * bh, 'gave the volume of the block'), (R(bl * bw * bh, ce), 'divided the volume by 2 instead of by 8'),
         (R(bl * bw * bh, ce * ce), 'divided the volume by 4 (the area of one face of a cube)'), (bl // ce + bw // ce + bh // ce, 'added 5, 3 and 2 instead of multiplying')],
   f'Along the length: {bl} ÷ {ce} = {bl // ce}. Along the width: {bw} ÷ {ce} = {bw // ce}. Up the height: {bh} ÷ {ce} = {bh // ce}.\n{bl // ce} × {bw // ce} × {bh // ce} = {ncb} cubes.\n'
   f'Check: {bl * bw * bh} cm³ ÷ 8 cm³ = {ncb}', 'Count in layers / Visualise',
   note='the block is cut into 2 cm cubes (each edge divided by 2), where batch 2 rebuilds 1 cm cubes into a tower')

# ---- Length, mass and capacity (2)
T = 'Length, mass and capacity'
p3, p5 = R(21, 10), R(33, 10); book = (p5 - p3) / 2; box_kg = p3 - 3 * book
OC(MS, T, 'word', 'A box with 3 books in it has a mass of 2.1 kg. The same box with 5 books in it has a mass of 3.3 kg. All the books have the same mass. What is the mass of the empty box?',
   box_kg * 1000, [('300 g', box_kg * 1000, None), ('600 g', book * 1000, 'gave the mass of one book'), ('700 g', R(p3 * 1000, 3), 'divided 2.1 kg by 3, forgetting the box'),
                   ('900 g', (p3 - 2 * book) * 1000, 'took away only 2 books from the first box'), ('1.2 kg', 2 * book * 1000, 'gave the mass of the 2 extra books')],
   f'The second box has 2 more books and is {G(p5)} − {G(p3)} = {G(p5 - p3)} kg heavier.\nOne book: {G(p5 - p3)} ÷ 2 = {G(book)} kg. Three books: {G(3 * book)} kg.\n'
   f'The box: {G(p3)} − {G(3 * book)} = {G(box_kg)} kg = {G(box_kg * 1000)} g', 'Balance reasoning',
   note='two weighings are compared to find one book and then the box, where batch 2 reads one scale and takes off a known bowl')

pa, pb, shp = 1, R(105, 10), R(35, 10); pen1 = pb - pa; pen2 = pen1 - shp; row5 = 5 * pen2      # in cm
def mtr(cm_): return f'{G(R(cm_, 100))} m'
OC(MS, T, 'word', f'The ruler shows a pencil. A second pencil is {G(shp)} cm shorter. Five pencils like the second one are laid end to end. How long is the row, in metres?',
   row5, [(mtr(row5), row5, None), (mtr(row5 * 10), row5 * 10, f'changed {G(row5)} cm to {G(R(row5, 10))} m'), (mtr(5 * pen1), 5 * pen1, 'used the first pencil'),
          (mtr(5 * (pb - shp)), 5 * (pb - shp), f'read the end of the pencil ({G(pb)} cm) as its length'), (mtr(5 * (pen1 + shp)), 5 * (pen1 + shp), f'added {G(shp)} cm instead of taking it away')],
   f'The pencil goes from {pa} cm to {G(pb)} cm: {G(pb)} − {pa} = {G(pen1)} cm.\nThe second pencil: {G(pen1)} − {G(shp)} = {G(pen2)} cm. Five of them: 5 × {G(pen2)} = {G(row5)} cm.\n{G(row5)} cm = {mtr(row5)}',
   'Read the scale', fig=S2.RU(11, [(pa, pb, 'pencil')], mm=True),
   note='a length is read from a ruler (not from its zero) and used to build a row, where batch 2 counts steps over a distance')

# ---- Time problems (2)
T = 'Time problems'
cls_, nweeks = 45, 10; tot_min = cls_ * nweeks
def hmn(m_): return f'{m_ // 60} h {m_ % 60} min'
OC(MS, T, 'word', f'A swimming class lasts {cls_} minutes. There is one class a week for {nweeks} weeks. How long are the classes altogether?',
   tot_min, [(hmn(tot_min), tot_min, None), ('4 h 50 min', 290, 'wrote 450 minutes as 4 h 50 min'), ('7 h 5 min', 425, 'read 7.5 hours as 7 h 5 min'),
             ('7 h 50 min', 470, 'read 7.5 hours as 7 h 50 min'), ('10 h 45 min', 645, 'added the 10 weeks and the 45 minutes')],
   f'{nweeks} × {cls_} minutes = {tot_min} minutes.\n{tot_min} ÷ 60 = 7 remainder 30.\n{tot_min} minutes = 7 h 30 min', 'Convert units first',
   note='it multiplies a length of time and changes minutes into hours and minutes, where batch 2 works across midnight and reads a timetable')

nd, na_ = hm(11, 48), hm(14, 15); ed = nd + 25; ea = hm(14, 55); diff_t = (ea - ed) - (na_ - nd)
OC(MS, T, 'word', 'Noah\'s train leaves at 11:48 am and arrives at 2:15 pm. Ella\'s train leaves 25 minutes after Noah\'s and arrives at 2:55 pm. How much longer is Ella\'s trip than Noah\'s?',
   diff_t, [(f'{diff_t} min', diff_t, None), ('25 min', 25, 'compared only the times the trains leave'), ('40 min', 40, 'compared only the times the trains arrive'),
            ('65 min', 65, 'added the 25 minutes and the 40 minutes'), ('162 min', ea - ed, "gave the length of Ella's trip")],
   f'Noah: 11:48 am to 2:15 pm is {hmn(na_ - nd)}.\nElla leaves at {t12(ed)} and arrives at 2:55 pm: {hmn(ea - ed)}.\n{hmn(ea - ed)} − {hmn(na_ - nd)} = {diff_t} min', 'Work step by step',
   note='it compares two trips that start and end at different times, where batch 2 finds one trip, a wait or a fast clock')
assert diff_t == 15

# ---- Shapes and symmetry (2)
T = 'Shapes and symmetry'
hx = 6; diag = hx * (hx - 3) // 2
OC(MS, T, 'spatial', 'A diagonal joins two corners of a shape that are not next to each other. How many diagonals does a shape with 6 sides have?',
   diag, [(diag, None), (hx, 'counted the sides'), (2 * diag, 'counted each diagonal twice, once from each end'), (3, 'counted only the diagonals through the middle'),
          (hx * (hx - 1) // 2, 'counted every line between two corners, the sides too')],
   'From each corner, a diagonal goes to every corner except itself and its 2 neighbours: 6 − 3 = 3 diagonals.\n6 corners × 3 = 18, but that counts each diagonal from both ends.\n18 ÷ 2 = 9 diagonals',
   'Count systematically', note='it counts diagonals of a shape, where batch 1 counts rectangles in a grid of squares')

per_r = 48; wid = R(per_r, 2 * 4); ln = 3 * wid; ar = wid * ln
OC(MS, T, 'spatial', f'A rectangle is 3 times as long as it is wide. Its perimeter is {per_r} cm. What is its area?',
   ar, [(ar, None), (R(per_r, 4) ** 2, 'used a square with sides 48 ÷ 4'), (ln, 'gave the length'), (wid * wid, 'squared the width'), (R(per_r, 4) * 3 * R(per_r, 4), 'used 4 parts for the whole perimeter (width 12, length 36)')],
   f'Half the perimeter is a length and a width: {per_r} ÷ 2 = {per_r // 2} cm, which is 3 + 1 = 4 equal parts.\nWidth: {per_r // 2} ÷ 4 = {G(wid)} cm. Length: 3 × {G(wid)} = {G(ln)} cm.\n'
   f'Area: {G(wid)} × {G(ln)} = {G(ar)} cm²', 'Bar model', fmt='cm²',
   note='the length is a multiple of the width and the perimeter is split into parts, where batch 1 joins 4 rectangles into a square')

# ============================================================================ Statistics and probability (8)
# ---- Data displays (3)
T = 'Data displays'
BB = {'t': 'column', 'need': 'R', 'cats': ['Mon', 'Tue', 'Wed', 'Thu'], 'vals': [6, 9, 4, 8], 'vals2': [7, 4, 10, 8], 'names': ['Boys', 'Girls'], 'step': 1, 'x': 'Day', 'y': 'Students'}
tots = [a_ + b_ for a_, b_ in zip(BB['vals'], BB['vals2'])]; most = max(tots)
OC(SP, T, 'data', 'The column graph shows how many boys and how many girls borrowed library books each day. On the day when the most students borrowed books altogether, how many students borrowed books?',
   most, [(most, None), (10, 'read the tallest single column (girls on Wednesday)'), (tots[2], 'added the columns of the day with the tallest column (Wednesday)'),
          (8, 'read only one column on Thursday'), (tots[1], 'chose Tuesday, the day with the most boys')],
   f'Add the two columns for each day: Mon 6 + 7 = {tots[0]}, Tue 9 + 4 = {tots[1]}, Wed 4 + 10 = {tots[2]}, Thu 8 + 8 = {tots[3]}.\nThe most is on Thursday.\n{most} students', 'Read the scale',
   fig=BB, note='it adds two columns for each day and compares the totals, where batch 2 finds a missing day from a total')

QZ = {4: 1, 5: 3, 6: 4, 7: 6, 8: 5, 9: 2}; nq = sum(QZ.values()); hi_ = QZ[8] + QZ[9]; fq = R(hi_, nq)
OC(SP, T, 'data', 'The dot plot shows the quiz scores of a class. What fraction of the class scored 8 or more?',
   fq, [(fq, None), (R(hi_, nq - hi_), 'compared with the students below 8 (7 out of 14)'), (R(QZ[9], nq), 'counted only the scores of 9'), (R(QZ[8], nq), 'counted only the scores of 8'),
        (R(QZ[7] + hi_, nq), 'counted the scores of 7 as well')],
   f'Count every dot: 1 + 3 + 4 + 6 + 5 + 2 = {nq} students.\n8 or more: {QZ[8]} + {QZ[9]} = {hi_} students.\nThe fraction is {hi_}/{nq} = {F(fq)}', 'Use the fraction', fmt='frac',
   fig=DOT(4, 9, QZ, 'Quiz score'), note='it turns a count from a dot plot into a fraction of the class, where batch 1 totals goals and batch 2 finds a missing count in a table')

PG = PIC(['Fiction', 'Science', 'History', 'Sport'], [24, 16, 8, 20], 4, 'books'); new_per = 8
OC(SP, T, 'data', f'In the picture graph each symbol stands for 4 books. The graph is drawn again with each symbol standing for {new_per} books. How many symbols will the Fiction row have?',
   R(24, new_per), [(R(24, new_per), None), (6, 'kept the same number of symbols'), (R(6 * new_per, 4), 'multiplied the 6 symbols by 8 and divided by 4'), (24, 'gave the number of books'),
                    (6 * new_per, 'multiplied 6 symbols by 8')],
   f'The Fiction row has 6 symbols of 4 books: 6 × 4 = 24 books.\nWith {new_per} books for each symbol: 24 ÷ {new_per} = {G(R(24, new_per))}.\nThe row will have {G(R(24, new_per))} symbols', 'Work step by step',
   fig=PG, note='it changes the key of a picture graph, where batch 1 reads and compares rows with the same key')

# ---- Chance and likelihood (3)
T = 'Chance and likelihood'
n_b, p_r, add_r = 12, R(1, 4), 4; red0 = n_b * p_r; p_new = (red0 + add_r) / (n_b + add_r)
OC(SP, T, 'data', f'A bag has {n_b} counters. Some are red and the rest are blue. The chance of taking a red counter is 1/4. Sam puts {add_r} more red counters into the bag. What is the chance of taking a red counter now?',
   p_new, [(p_new, None), ((red0 + add_r) / n_b, 'added the 4 red counters but did not add them to the total'), (R(1 + add_r, 4 + add_r), 'added 4 to the top and the bottom of 1/4'),
           (red0 / (n_b + add_r), 'added 4 to the total but not to the red counters'), (p_r, 'thought the chance stays the same')],
   f'Red at the start: 1/4 of {n_b} = {G(red0)}.\nNow there are {G(red0)} + {add_r} = {G(red0 + add_r)} red counters out of {n_b} + {add_r} = {n_b + add_r}.\nThe chance is {G(red0 + add_r)} out of {n_b + add_r}: {F(p_new)}',
   'Use the fraction', fmt='frac', note='the bag changes and the chance is worked out again, where batch 2 uses a chance to find a count')

DIE = {'a number less than 5': 4, 'a number greater than 3': 3, 'an odd number': 3, 'a number less than 3': 2, 'a 6': 1}
more = [k_ for k_, v_ in DIE.items() if v_ > 3]; assert len(more) == 1
OC(SP, T, 'data', 'A normal die is rolled once. Which of these is more likely than rolling an even number?',
   more[0], [(more[0], more[0], None), ('a number greater than 3', 'a number greater than 3', 'thought 4, 5 and 6 beat 2, 4 and 6 (both are 3 of the 6 numbers)'),
             ('an odd number', 'an odd number', 'thought odd numbers are more likely (3 of the 6, the same as even)'),
             ('a number less than 3', 'a number less than 3', 'counted 1, 2 and 3 (only 1 and 2 are less than 3)'), ('a 6', 'a 6', 'thought 6 is the most likely number')],
   'An even number is 2, 4 or 6: 3 of the 6 numbers.\nLess than 5 is 1, 2, 3 or 4: 4 of the 6 numbers. Greater than 3 and odd are 3 of 6 each; less than 3 is 2 of 6; a 6 is 1 of 6.\n'
   'Only "a number less than 5" is more likely', 'List systematically', note='it compares the chances of several events, where batch 2 works out one chance as a fraction')

spins, reds = 200, 58; parts = round(R(reds, spins) * 10)
OC(SP, T, 'data', f'A spinner has 10 equal parts, and some of them are red. Kai spins it {spins} times and it lands on red {reds} times. About how many of the 10 parts are red?',
   parts, [(parts, None), (reds, 'gave the number of red results'), (R(reds, 10), 'divided 58 by 10'), (2, 'took 58 out of 200 as about 2 out of 10'), (29, 'gave 58 out of 200 as 29 out of 100')],
   f'{reds} out of {spins} is about 60 out of 200, which is 3 out of 10.\nEach part should come up about 1/10 of the time: 200 ÷ 10 = 20 times.\n{reds} ÷ 20 is about 3, so about 3 parts are red', 'Expected = probability × trials',
   note='it works back from results to the spinner, where batch 2 works from a die to an expected count')
assert parts == 3

# ---- Logic and chance (2)
T = 'Logic and chance'
KIDS = ['Ana', 'Ben', 'Kai', 'Mia', 'Sam']
def lines(skip=()):
    out = []
    for p_ in itertools.permutations(KIDS):
        pos = {k_: i_ for i_, k_ in enumerate(p_)}
        rules = {'kai': pos['Kai'] == 0, 'mia': pos['Mia'] == pos['Ana'] + 1, 'sam': pos['Sam'] == 4, 'ben': abs(pos['Ben'] - pos['Kai']) != 1}
        if all(v_ for k_, v_ in rules.items() if k_ not in skip): out.append(p_)
    return out
L0 = lines(); assert len(L0) == 1; ahead = L0[0][3]
OC(SP, T, 'data', 'Ana, Ben, Kai, Mia and Sam stand in a line. Kai is first. Sam is last. Mia is directly behind Ana. Ben is not next to Kai. Who is directly in front of Sam?',
   ahead, [(ahead, ahead, None), ('Mia', 'Mia', 'left out the clue "Ben is not next to Kai" (Ben second, Mia fourth)'), ('Ana', 'Ana', 'gave who is directly behind Kai, not who is in front of Sam'),
           ('Kai', 'Kai', 'gave the person at the front of the line'), ('It cannot be worked out', 'unknown', 'thought the clues are not enough')],
   'Kai is 1st and Sam is 5th, so Ana, Mia and Ben fill places 2 to 4, with Mia just after Ana.\nBen is not next to Kai, so Ben is not 2nd: Ana is 2nd, Mia 3rd, Ben 4th.\nBen is directly in front of Sam',
   'Draw a diagram', note='it orders people from clues about places in a line, where batch 1 reasons about clubs, a Venn count and the worst case')
assert [L_[3] for L_ in lines(skip=('ben',))].count('Mia') == 1

TALL = [('Jun', 'Ella'), ('Ella', 'Ruby'), ('Ruby', 'Max'), ('Max', 'Priya')]   # (taller, shorter)
order = [p_ for p_ in itertools.permutations(['Ella', 'Ruby', 'Max', 'Jun', 'Priya']) if all(p_.index(a_) < p_.index(b_) for a_, b_ in TALL)]; assert len(order) == 1
OC(SP, T, 'data', 'Ella is taller than Ruby. Max is shorter than Ruby. Jun is taller than Ella. Priya is shorter than Max. Who is the second tallest?',
   order[0][1], [(order[0][1], order[0][1], None), ('Jun', 'Jun', 'gave the tallest'), ('Ruby', 'Ruby', 'gave the one in the middle'), ('Max', 'Max', 'gave the second shortest'),
                 ('Priya', 'Priya', 'gave the shortest')],
   'Put them in order from the clues: Jun is above Ella, Ella above Ruby, Ruby above Max, Max above Priya.\nTallest to shortest: Jun, Ella, Ruby, Max, Priya.\nThe second tallest is Ella', 'Draw a diagram',
   note='it orders five people from four comparisons, where batch 1 asks which statement about clubs must be true')

KEYS = {b_: place_keys([e for e in BANK if e['batch'] == b_]) for b_ in BATCHES}
for e in BANK:  # an option that is a sentence ends with its own full stop: no "..". at the end of the hint
    if e.get('h_full', '').endswith('..'): e['h_full'] = e['h_full'][:-1]
def answer_line(e):
    o = e['mc']['ABCDE'.index(e['a'])]; return f"So the answer is {e['a']}: {o}" + ('' if o.endswith('.') else '.')

# ============================================================================ output
def qid(e): return 'oc-' + hash_id('oc|' + (e.get('idq') or e['q']))
def hint(e): return e.get('h_full') or e['h']
def item(e):
    o = {'s': 'OC', 'q': e['q'], 'mc': e['mc'], 'a': e['a'], 'h': hint(e).replace('\n', '<br>'), 'strategy': e['strategy']}
    if e['fig']: o['fig'] = e['fig']
    o.update(strand=e['strand'], topic=e['topic'], type=e['type'])
    return o
STRAND_ORDER = list(STRANDS)
def ordered(bank):
    """Grouped by strand, then topic (in the order written), questions in the order written."""
    tops = []
    for e in bank:
        if (e['strand'], e['topic']) not in tops: tops.append((e['strand'], e['topic']))
    tops.sort(key=lambda st: STRAND_ORDER.index(st[0]))
    return [e for st in tops for e in bank if (e['strand'], e['topic']) == st]
HEADER = ('// OC-style question bank (Phases 4b-1, 4b-2 and 4b-3): docs/oc-questions-review.md. Used ONLY by the OC mock test of the Years 5-6\n'
          '// course (docs/mock-test-4a.md); not a course. Loaded by index.html only when a mock paper is built or reviewed (OC_BANK,\n'
          "// with this file's content hash as its version). GENERATED by tests/sympy_oc_bank.py --write: do not edit by hand.\n")
def content_order(bank):
    """content/oc.js: batch 1 first, in its Phase 4b-1 order (so its 50 lines stay byte-identical), then batch 2."""
    return [e for b_ in BATCHES for e in ordered([z for z in bank if z['batch'] == b_])]
def content_js(bank=None):
    bank = content_order(bank or BANK)
    return (HEADER + "registerMockBank({\n  id: 'oc',\n  level: 'OC',\n  questions: [\n"
            + ',\n'.join('    ' + json.dumps(item(e), ensure_ascii=False, separators=(',', ':')) for e in bank) + '\n  ]\n});\n')
OC_RE = re.compile(r"(const OC_BANK=\{id:'oc',file:'content/oc\.js',version:')([0-9a-f]{10}|<generated>)(')")

MARKER = '<!-- generated by tests/sympy_oc_bank.py --write: everything below this line -->'
def fig_summary(f):
    s_ = S3.fig_summary(f)
    if f.get('t') == 'column' and f.get('vals2'):        # two columns a category (Phase 4b-3): name both sets
        s_ += f"; {f['names'][0]}: " + ', '.join(f'{c_} {v_}' for c_, v_ in zip(f['cats'], f['vals'])) + f"; {f['names'][1]}: " + ', '.join(f'{c_} {v_}' for c_, v_ in zip(f['cats'], f['vals2']))
    return s_
def review_part(bank=None):
    bank = ordered(bank or BANK)
    md = [MARKER, '', '## The mix', '']
    for b_ in BATCHES + (None,):
        part = [e for e in bank if b_ is None or e['batch'] == b_]
        md += [f'**{"Batch " + str(b_) if b_ else "The whole bank"}** ({len(part)} questions)', '', '| Strand | ' + ' | '.join(TYPES) + ' | Total |', '|---|' + '---|' * (len(TYPES) + 1)]
        for s_ in STRANDS:
            md.append(f'| {s_} | ' + ' | '.join(str(sum(1 for e in part if e['strand'] == s_ and e['type'] == t_)) for t_ in TYPES) + f" | {sum(1 for e in part if e['strand'] == s_)} |")
        md += ['| Total | ' + ' | '.join(str(sum(1 for e in part if e['type'] == t_)) for t_ in TYPES) + f' | {len(part)} |', '']
    md += ['| Topic | Strand | ' + ' | '.join(f'Batch {b_}' for b_ in BATCHES) + ' | Bank |', '|---|---|' + '---|' * (len(BATCHES) + 1)]
    seen_t = []
    for e in bank:
        if e['topic'] not in seen_t:
            seen_t.append(e['topic']); n_ = [sum(1 for z in bank if z['topic'] == e['topic'] and z['batch'] == b_) for b_ in BATCHES]
            md.append(f"| {e['topic']} | {e['strand']} | " + ' | '.join(map(str, n_)) + f" | {sum(n_)} |")
    for b_ in BATCHES:
        md += ['', f'Keys, batch {b_}: ' + ', '.join(f"{L_} {sum(1 for e in bank if e['batch'] == b_ and e['a'] == L_)}" for L_ in 'ABCDE') + '.']
    md += ['', '## Questions', '',
           f'{len(bank)} questions, grouped by strand and topic. Every answer and option below was computed in tests/sympy_oc_bank.py. The key is in bold;',
           'each wrong option shows the mistake it models (its "why" note, not shown in the app). A question of a later batch in a topic an earlier',
           'batch has says how it differs from the earlier batches.', '']
    cur = None
    for e in bank:
        if (e['strand'], e['topic']) != cur:
            if cur is None or cur[0] != e['strand']: md += [f"### {e['strand']}", '']
            cur = (e['strand'], e['topic']); md += [f"#### {e['topic']}", '']
        md.append(f"##### `{qid(e)}` · batch {e['batch']} · {e['type']} · {e['strategy']}")
        md.append('')
        md.append(f"- **Question:** {esc_md(e['q'])}")
        md.append('- **Options:** ' + ' · '.join((f"**{L_} {esc_md(o['text'])}** (right)" if o['why'] is None else f"{L_} {esc_md(o['text'])} ({esc_md(o['why'])})") for L_, o in zip('ABCDE', e['opts'])))
        md.append(f"- **Answer:** {e['a']}")
        md.append(f"- **Figure:** {fig_summary(e['fig'])}" if e['fig'] else '- **Figure:** none')
        md.append(f"- **Hint:** {esc_md(hint(e)).replace(chr(10), ' ')}")
        if e.get('note'): md.append(f"- **Differs from {'batch 1' if e['batch'] == 2 else 'batches 1 and 2'} because** {esc_md(e['note'])}.")
        if e.get('replaces'): md.append(f"- **Replaces** `{e['replaces'][0]}` (\"{esc_md(e['replaces'][1])}\") in its place: {esc_md(e['replaces'][2])}.")
        md.append('')
    return '\n'.join(md) + '\n'

# ============================================================================ checks
def same(a_, b_):
    """Two option values are the same amount (numbers compared exactly, so "0.5" and "1/2" are equal)."""
    try: return R(a_) == R(b_)
    except Exception: return str(a_).strip().lower() == str(b_).strip().lower()
def text_value_ok(e, o):
    if not e['numeric']: return True
    try:
        t = re.sub(r'\s*(°|cm²|cm|mm|min|h|mL|L|kg|g)$', '', o['text'])
        return parse_num(t) == R(o['v'])
    except Exception: return False
def stage4_hits(e):
    out = []
    for t_ in [e['q']] + e['mc']:
        t2 = re.sub(r'\d+ (cm²|cm|mL|L|m|h|kg|g|km)\b', '', t_)                 # units are not algebra
        t2 = re.sub(r'\b\d{1,2}:\d{2}( am| pm)?', '', t2)                        # clock times
        t2 = re.sub(r'(\d)\s*[−-]\s*(\d)', r'\1\2', t2)                          # a subtraction between numbers, or a range
        if re.search(r'(^|[\s(])[−-]\s*\d', t2) or 'π' in t2 or '√' in t2 or re.search(r'\b[a-z]\s*=', t2): out.append(t_)
    return out
WORD_RE = re.compile(r"[a-z]+|\d+(?:\.\d+)?")
def skeleton(e):
    """The words of a question with every number made "#" and every name "N": two questions with the same skeleton words
    differ only in numbers or names."""
    return {('#' if w_[0].isdigit() else w_) for w_ in WORD_RE.findall(re.sub(r'\b(' + '|'.join(sorted(NAMES)) + r')\b', 'N', e['q']).lower())}
def overlap(a_, b_):
    x, y = skeleton(a_), skeleton(b_); return len(x & y) / len(x | y)
NEAR_DUP = 0.6                        # word overlap (Jaccard) at or above this is a near-duplicate
def base_lines(ref=None):
    """The question lines of content/oc.js at the base ref (OC_BASE_REF, default origin/main); None if it has no file."""
    for r_ in ([ref] if ref else [os.environ.get('OC_BASE_REF') or 'origin/main', 'main']):
        try:
            t_ = subprocess.run(['git', 'show', f'{r_}:content/oc.js'], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8')
            return [l_.rstrip(',') for l_ in t_.split('\n') if l_.startswith('    {')]   # each question's JSON, without the list comma
        except Exception: continue
    return None
BASE_LINES = base_lines()
CHANCE_Q = re.compile(r'\b(chance|probability|likely|likelihood)\b', re.I)
TWO_STEP = re.compile(r'\b(twice|both|again|another|then|second|two (dice|coins|spinners|spins|rolls|draws|tosses|marbles|counters|cards|balls)|'
                      r'(adds|total of|sum of) the (two|numbers)|(\w+) times and)\b|\b(coin|die|dice|spinner)\b.*\band (a|one|the) (coin|die|spinner)\b', re.I)
def two_step(q):
    """A chance question about two or more trials together (Stage 4). Repeated trials for an expected count (\"rolled 60
    times. About how many times would you expect …\") are one-step chance and are not asked as a chance."""
    return bool(CHANCE_Q.search(q) and TWO_STEP.search(q))

def run_checks(bank, content_text, html_text, doc_text, base=None):
    res = []
    def chk(name, okv, detail=''): res.append((name, bool(okv), detail))
    ids = [qid(e) for e in bank]
    tops = {}
    for e in bank: tops.setdefault(e['topic'], set()).add(e['strand'])
    for b_ in BATCHES:
        bb = [e for e in bank if e['batch'] == b_]; pre = f'batch {b_}: '
        chk(pre + f'count: {N_Q} questions', len(bb) == N_Q, str(len(bb)))
        sc = {s_: sum(1 for e in bb if e['strand'] == s_) for s_ in STRANDS}
        chk(pre + 'strands: ' + ', '.join(f'{s_} {n_}' for s_, n_ in STRANDS.items()), sc == STRANDS and all(e['strand'] in STRANDS for e in bb), json.dumps(sc))
        tc = {t_: sum(1 for e in bb if e['type'] == t_) for t_ in TYPES}
        chk(pre + f'types: word, pattern, spatial and data at least {TYPE_MIN} each, no other type', all(v >= TYPE_MIN for v in tc.values()) and all(e['type'] in TYPES for e in bb), json.dumps(tc))
        topn = {t_: sum(1 for e in bb if e['topic'] == t_) for t_ in tops if any(e['topic'] == t_ for e in bb)}
        if b_ == 1: rule, okt = f'at least {TOPIC_MIN} topics', len(topn) >= TOPIC_MIN
        else:
            new_t = [t_ for t_ in topn if not any(e['topic'] == t_ and e['batch'] < b_ for e in bank)]; rule, okt = f'at least {NEW_TOPIC_MIN[b_]} topics no earlier batch has ({len(new_t)})', len(new_t) >= NEW_TOPIC_MIN[b_]
        chk(pre + f'topics: {rule}, at most {TOPIC_MAX} questions in one', okt and max(topn.values()) <= TOPIC_MAX, json.dumps(topn))
        keys = {L_: sum(1 for e in bb if e['a'] == L_) for L_ in 'ABCDE'}
        chk(pre + f'keys: each letter A–E the key {KEY_RANGE[0]}–{KEY_RANGE[1]} times', all(KEY_RANGE[0] <= v <= KEY_RANGE[1] for v in keys.values()), json.dumps(keys))
    bankn = {t_: sum(1 for e in bank if e['topic'] == t_) for t_ in tops}
    chk(f'bank: topics: at most {BANK_TOPIC_MAX} questions in one topic, each topic in one strand, every topic a short name',
        max(bankn.values()) <= BANK_TOPIC_MAX and all(len(v) == 1 for v in tops.values()) and all(0 < len(t_) <= 30 for t_ in bankn), json.dumps(bankn))
    nb_ = [qid(e) for e in bank if e['batch'] > 1 and any(z['topic'] == e['topic'] and z['batch'] < e['batch'] for z in bank) and not (e.get('note') or '').strip()]
    nb_ += [qid(e) + ' (batch 1)' for e in bank if e['batch'] == 1 and e.get('note')]
    chk('notes: every question of a later batch in a topic an earlier batch has says how it differs (and only those have a note)', not nb_, '; '.join(nb_[:5]))
    nd = [f'{qid(e)} ~ {qid(z)} ({overlap(e, z):.2f})' for e in bank if e['batch'] > 1 for z in bank if z['batch'] < e['batch'] and overlap(e, z) >= NEAR_DUP]
    chk(f'near-duplicates: no question shares {NEAR_DUP:.0%} or more of its words (numbers and names aside) with a question of an earlier batch', not nd, '; '.join(nd[:4]))
    base = BASE_LINES if base is None else base
    cur = [l_.rstrip(',') for l_ in content_text.split('\n') if l_.startswith('    {')]
    # the base ref holds whole batches: batch 1 on main before the 4b-2 merge, batches 1 and 2 after it (the as-if-merged run)
    if base: chk(f'earlier batches byte-identical to the base ref: its {len(base)} lines ({len(base) // N_Q} whole batch{'es' if len(base) // N_Q != 1 else ''}) are the first lines of content/oc.js (same text, options, keys, hints, figures, IDs)',
                 cur[:len(base)] == base and len(base) % N_Q == 0 and len(base) <= len(cur),
                 f'{sum(1 for a_, b_ in zip(cur, base) if a_ != b_)} lines differ')
    else: chk('earlier batches byte-identical to the base ref: the base ref has no content/oc.js (nothing to compare)', True)
    mbad = []
    for e, i_ in zip(bank, ids):
        if len(e['mc']) != 5 or len(set(e['mc'])) != 5: mbad.append(f'{i_} not 5 different option texts')
        if any(same(a_['v'], b_['v']) for a_, b_ in itertools.combinations(e['opts'], 2)): mbad.append(f'{i_} two options of equal value')
        hits = [L_ for L_, o in zip('ABCDE', e['opts']) if same(o['v'], e['val'])]
        if hits != [e['a']]: mbad.append(f"{i_} the computed answer is option(s) {hits}, key {e['a']}")
        if [L_ for L_, o in zip('ABCDE', e['opts']) if o['why'] is None] != [e['a']]: mbad.append(f'{i_} the right option is not the key')
        if any(not (o['why'] or '').strip() for o in e['opts'] if not same(o['v'], e['val'])): mbad.append(f'{i_} a wrong option without its why note')
        if not all(text_value_ok(e, o) for o in e['opts']): mbad.append(f'{i_} an option text is not its value')
        if e['mc'] != [o['text'] for o in e['opts']]: mbad.append(f'{i_} options out of step')
        if any(re.fullmatch(r'[A-E]', t_) for t_ in e['mc']): mbad.append(f'{i_} an option is one of the letters A-E (read as an option letter)')
    chk('options: 5 different options, no two of equal value; the key option equals the computed answer and no wrong option does; every wrong option has its why note', not mbad, '; '.join(mbad[:5]))
    hb = [i_ for e, i_ in zip(bank, ids) if not re.search(r'\nSo the answer is ([A-E]): (.+)\.$', hint(e)) or re.search(r'\nSo the answer is ([A-E]): ', hint(e)).group(1) != e['a']
          or not hint(e).endswith('\n' + answer_line(e)) or hint(e).endswith('..') or hint(e).count('\n') < 2]
    chk('hints: full working (at least 2 lines) ending "So the answer is X: <option>." with the key and its option', not hb, '; '.join(hb[:5]))
    sb = [f"{i_} {e['strategy']}" for e, i_ in zip(bank, ids) if e['strategy'] not in STRATEGIES]
    chk(f'strategies: every tag from the s3 list (or the new tags {NEW_TAGS}, listed in the doc)', not sb, '; '.join(sb[:5]))
    fb = [f"{i_} {e['fig']['t']}" for e, i_ in zip(bank, ids) if e['fig'] and (e['fig'].get('t') not in FIG_TYPES or e['fig'].get('need') not in ('R', 'H'))]
    chk('figures: existing figure types only, each REQUIRED or HELPFUL', not fb, '; '.join(fb[:5]))
    nb = [i_ for e, i_ in zip(bank, ids) if e['fig'] and e['fig']['t'] == 'net' and not fold([tuple(c_) for c_ in e['fig']['cells']])]
    chk('nets: every cube net folds into a cube (6 different faces)', not nb, '; '.join(nb))
    s4 = [f'{i_}: {h_[:40]}' for e, i_ in zip(bank, ids) for h_ in stage4_hits(e)]
    chk('level: no Stage 4 content (no negative numbers, no π, no square roots, no letter equations) in a question or option', not s4, '; '.join(s4[:4]))
    ts = [f'{i_}: {e["q"][:50]}' for e, i_ in zip(bank, ids) if two_step(e['q'])]
    chk('level: one-step chance only (no two spins, two rolls, two draws, coin and die, …: Stage 4)', not ts, '; '.join(ts[:4]))
    big = [f'{i_}: {m_}' for e, i_ in zip(bank, ids) for t_ in [e['q']] + e['mc'] for m_ in re.findall(r'\d{4,}', t_)]
    chk('no calculator: numbers of 4+ digits are grouped with U+202F', not big, '; '.join(big[:4]))
    caps = sorted({w_ for e in bank for w_ in re.findall(r"\b[A-Z][a-z]+", e['q'])} - NAMES - COMMON)
    chk('names: only the made-up first names of the s2/s3 lists (no real people)', not caps, ', '.join(caps))
    chk(f'IDs: {len(ids)} unique oc- IDs', len(set(ids)) == len(ids) and all(re.fullmatch(r'oc-[0-9a-z]{7}', i_) for i_ in ids))
    chk('content/oc.js equals the --write output', content_text == content_js(bank))
    m_ = OC_RE.search(html_text)
    chk('index.html: OC_BANK version = the first 10 hex of the sha256 of content/oc.js', bool(m_) and m_.group(2) == version_of(content_text), m_.group(2) if m_ else 'no OC_BANK')
    chk('docs/oc-questions-review.md: the generated part is up to date', MARKER in doc_text and doc_text.split(MARKER)[1] == review_part(bank).split(MARKER)[1])
    return res

def read(p):
    try:
        with open(p, encoding='utf-8', newline='') as f: return f.read()
    except FileNotFoundError: return ''
def write_all():
    text = content_js()
    with open(CONTENT, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
    html = read(HTML); assert OC_RE.search(html), 'index.html has no OC_BANK entry'
    html = OC_RE.sub(lambda m: m.group(1) + version_of(text) + m.group(3), html)
    with open(HTML, 'w', encoding='utf-8', newline='\n') as f: f.write(html)
    doc = read(DOC); head = doc.split(MARKER)[0] if MARKER in doc else '# OC-style question bank (Phase 4b-1)\n\n'
    with open(DOC, 'w', encoding='utf-8', newline='\n') as f: f.write(head + review_part())
    return text

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if '--write' in sys.argv:
        text = write_all()
        bad = [r_ for r_ in run_checks(BANK, text, read(HTML), read(DOC)) if not r_[1]]
        for r_ in bad: print('FAIL', r_[0], r_[2])
        print(f'wrote content/oc.js ({len(BANK)} questions, version {version_of(text)}), the oc version in index.html and {os.path.relpath(DOC, ROOT)}')
        sys.exit(1 if bad else 0)
    html_path = sys.argv[1] if len(sys.argv) > 1 else HTML
    html_text = read(html_path)
    if BASE_LINES is None: print('NOTE the base ref has no content/oc.js: the batch-1 identity check and its fault are skipped')
    if 'const OC_BANK=' not in html_text:
        print('PASS this index.html has no OC bank yet (main before Phase 4b-1): nothing to check'); print('RESULT 1/1'); sys.exit(0)
    content_text, doc_text = read(CONTENT), read(DOC)
    results = run_checks(BANK, content_text, html_text, doc_text)
    for name, okv, detail in results: print(('PASS ' if okv else 'FAIL ') + name + ('' if okv or not detail else f'  ({detail})'))
    # deliberate faults: each must make at least one named check fail
    def faulty(mut, expect, html=None, content=None, base=None):
        B = copy.deepcopy(BANK); mut(B)
        r_ = run_checks(B, content if content is not None else content_js(B), html if html is not None else OC_RE.sub(lambda m: m.group(1) + version_of(content_js(B)) + m.group(3), html_text),
                        doc_text.split(MARKER)[0] + review_part(B), base)
        return any(not okv and name.startswith(expect) for name, okv, _ in r_)
    def wrong_key(B): e = B[0]; e['a'] = 'B' if e['a'] != 'B' else 'C'; e['h_full'] = e['h'] + f".\nSo the answer is {e['a']}: {e['mc']['ABCDE'.index(e['a'])]}."
    def equal_opts(B):
        e = next(z for z in B if z['numeric'] and z['fmt'] == 'num'); o = next(o for o in e['opts'] if o['why']); w_ = next(x for x in e['opts'] if x is not o and x['why'])
        o['v'] = w_['v']; o['text'] = S3.opt_text(w_['v'], 'num') + ' '; e['mc'] = [x['text'] for x in e['opts']]
    def half_dup(B):
        e = next(z for z in B if z['numeric'] and z['fmt'] == 'num'); o = next(o for o in e['opts'] if o['why']); o['v'] = e['val']; o['text'] = f"{e['val']}/1"; e['mc'] = [x['text'] for x in e['opts']]
    def no_why(B): next(o for o in B[3]['opts'] if o['why'])['why'] = ''
    def bad_spread(B):
        for e in B[:14]:
            k_ = 'ABCDE'.index(e['a']); e['opts'][0], e['opts'][k_] = e['opts'][k_], e['opts'][0]; e['mc'] = [o['text'] for o in e['opts']]; e['a'] = 'A'
            e['h_full'] = e['h'] + f".\nSo the answer is A: {e['opts'][0]['text']}."
    def strand_moved(B): next(e for e in B if e['strand'] == 'Statistics and probability')['strand'] = 'Number and algebra'
    def big_topic(B):
        t_ = 'Money and shopping'
        for e in [z for z in B if z['strand'] == 'Number and algebra' and z['topic'] != t_][:3]: e['topic'] = t_
    def few_type(B):
        for e in [z for z in B if z['type'] == 'data'][:1]: e['type'] = 'word'
    def new_fig(B): next(e for e in B if e['fig'])['fig']['t'] = 'spinner'
    def negative(B): e = B[5]; e['q'] = e['q'].replace('How many', 'The temperature is −3 °C. How many')
    def no_answer_line(B): B[7]['h_full'] = B[7]['h']
    def bad_strategy(B): B[9]['strategy'] = 'Use algebra'
    def letter_opt(B):
        e = next(z for z in B if z['fig'] and z['fig']['t'] == 'net'); o = next(o for o in e['opts'] if o['why']); o['text'] = o['v'] = 'B'; e['mc'] = [x['text'] for x in e['opts']]
    def real_name(B): B[2]['q'] = B[2]['q'].replace('Mia', 'Zyx')
    def b1_changed(B): B[4]['h_full'] = B[4]['h_full'].replace('equally', 'evenly')
    def big_bank_topic(B):
        n_np = sum(1 for z in B if z['topic'] == 'Number patterns')
        for e in [z for z in B if z['batch'] > 1 and z['strand'] == 'Number and algebra' and z['topic'] != 'Number patterns'][:BANK_TOPIC_MAX + 1 - n_np]: e['topic'] = 'Number patterns'
    def no_note(B): next(e for e in B if e['batch'] == 2 and e.get('note'))['note'] = None
    def near_dup(B):
        e = copy.deepcopy(next(z for z in B if z['batch'] == 1 and z['topic'] == 'Money and shopping')); e['q'] = re.sub(r'\d+', lambda m: str(int(m.group()) + 1), e['q']).replace('Ella', 'Ivy')
        e['batch'] = 2; e['note'] = 'x'; B.append(e)
    def two_spins(B): next(e for e in B if e['batch'] == 2 and 'Ana spins it once' in e['q'])['q'] = 'A spinner has 4 equal parts numbered 1 to 4. Ana spins it twice. What is the chance that both spins are 4?'
    def coin_die(B): next(e for e in B if e['batch'] == 2 and 'not blue' in e['q'])['q'] = 'A coin is tossed and a die is rolled. What is the chance of heads and a 6?'
    FAULTS = [('a wrong key', wrong_key, 'options'), ('two options of equal value: "N" and "N "', equal_opts, 'options'), ('a wrong option equal to the answer ("N/1")', half_dup, 'options'),
              ('a missing why note', no_why, 'options'), ('a bad key spread', bad_spread, 'batch 1: keys'), ('a wrong strand count', strand_moved, 'batch 1: strands'),
              ('a topic with 9 questions', big_topic, 'batch 1: topics'), ('too few data questions', few_type, 'batch 1: types'), ('an unknown figure type', new_fig, 'figures: existing'),
              ('a negative number', negative, 'level'), ('a hint without "So the answer is"', no_answer_line, 'hints'), ('an unknown strategy', bad_strategy, 'strategies'), ('a name not on the made-up list', real_name, 'names'), ('an option that is the letter "B"', letter_opt, 'options'),
              ('a changed batch-1 hint', b1_changed, 'earlier batches byte-identical'), (f'a topic with {BANK_TOPIC_MAX + 1} questions in the bank', big_bank_topic, 'bank: topics'),
              ('a batch-2 question without its "differs" note', no_note, 'notes'), ('a batch-1 question with only the numbers and a name changed, added to batch 2', near_dup, 'near-duplicates'),
              ('a two-spin chance question', two_spins, 'level: one-step'), ('a coin-and-die chance question', coin_die, 'level: one-step')]
    fres = []
    if BASE_LINES is None: FAULTS = [f_ for f_ in FAULTS if f_[2] != 'earlier batches byte-identical']
    for name, mut, expect in FAULTS:
        okv = faulty(mut, expect); fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught by "{expect}…"')
    okv = faulty(lambda B: None, 'index.html', html=OC_RE.sub(lambda m: m.group(1) + '0123456789' + m.group(3), html_text)); fres.append(okv)
    print(('PASS ' if okv else 'FAIL ') + 'deliberate fault (a stale version in index.html): caught')
    okv = faulty(lambda B: None, 'content/oc.js', content=content_js(BANK).replace('Ella', 'Elle', 1)); fres.append(okv)
    print(('PASS ' if okv else 'FAIL ') + 'deliberate fault (content/oc.js edited by hand): caught')
    passed = sum(1 for r_ in results if r_[1]) + sum(fres); total = len(results) + len(fres)
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
