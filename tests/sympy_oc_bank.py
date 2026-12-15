"""OC-style question bank, batch 1 (Phase 4b-1): the only source of content/oc.js (docs/oc-questions-review.md).

The bank is used ONLY by the OC mock test of the Years 5-6 course (s3, docs/mock-test-4a.md): it is not a course (no
picker entry, no home page, no Practice, no Review mistakes, no daily goal, no gallery). index.html loads content/oc.js
only when an OC mock paper is built or reviewed. Every question is our own (level: OC Mathematical Reasoning, Stage 2-3
content, no calculator, no Stage 4 content); every question is multiple choice with 5 options, each wrong option from a
real mistake (its "why" note, shown only in docs/oc-questions-review.md).

Batch 1: 50 questions. Strands: Number and algebra 25, Measurement and space 17, Statistics and probability 8. Types
(word, pattern, spatial, data) at least 8 each; at least 8 topics, at most 8 questions in one; each key letter 8-12
times. The mock test uses the topic as the "unit" (unit cap, no two neighbours of one topic).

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
a name not on the made-up list, an option that is a bare letter, a stale version and a stale content file.
"""
import copy, itertools, json, os, re, subprocess, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sympy import Rational, ilcm
from sympy_s4_bank import hash_id, version_of                                 # shared s4 helpers (unchanged)
import sympy_s2_bank as S2                                                    # shared s2 helpers (unchanged)
import sympy_s3_bank as S3                                                    # strategy tags, figure summaries (unchanged)
from sympy_s2_bank import G, M, TS, SQ, COL, PIC, DOT, TAB, TW, CUBES, place_keys, esc_md, parse_num
R = Rational

ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 'oc.js')
DOC = os.path.join(ROOT, 'docs', 'oc-questions-review.md')

STRANDS = {'Number and algebra': 25, 'Measurement and space': 17, 'Statistics and probability': 8}
TYPES = ('word', 'pattern', 'spatial', 'data'); TYPE_MIN = 8
TOPIC_MIN, TOPIC_MAX = 8, 8           # at least 8 topics; at most 8 questions in one
KEY_RANGE = (8, 12)                   # each letter the key 8-12 times over the 50
N_Q = 50
# Strategy tags: the s3 list; a new tag only where none fits (listed in docs/oc-questions-review.md)
NEW_TAGS = ['Think of the worst case']
STRATEGIES = S3.STRATEGIES + NEW_TAGS
# Existing figure types only (no new figure engine)
FIG_TYPES = {'squares', 'cubes', 'net', 'column', 'picture', 'dotplot', 'freqtable', 'twoway', 'venn', 'polygon', 'numberline',
             'gridmap', 'clock', 'fraction', 'angpoint', 'rectilinear', 'ruler', 'jug', 'dial', 'timeline', 'line', 'grid'}
NAMES = S3.NAMES
COMMON = {'After', 'April', 'At', 'Do', 'Each', 'Every', 'Four', 'Give', 'He', 'Her', 'How', 'In', 'Its', 'Juice', 'Lights', 'Machine', 'March', 'May', 'No', 'On',
          'She', 'Some', 'Squares', 'The', 'Then', 'They', 'This', 'Three', 'Tickets', 'To', 'Tuesday', 'Wharf', 'What', 'Which', 'Working', 'Yes'}   # capitalised words that are not names

BANK = []
def OC(strand, topic, typ, q, val, options, h, strat, fmt='num', fig=None):
    """One OC question. options: [(value, why)] with why None for the right one (numeric: listed smallest or largest
    first); text options (text, value, why) keep their order, with the right one moved to the letter place_keys gives."""
    opts = []
    for o in options:
        if len(o) == 3: opts.append(dict(text=o[0], v=o[1], why=o[2]))
        else: opts.append(dict(text=S3.opt_text(o[0], fmt), v=o[0], why=o[1]))
    e = dict(unit=0, s='L3', strand=strand, topic=topic, type=typ, q=q, val=val, kind='mc', h=h, strategy=strat, fig=fig, accept=[], wrong=[],
             opts=opts, fmt=fmt, numeric=all(len(o) == 2 and not isinstance(o[0], (str, bool, tuple)) for o in options))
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

# ============================================================================ key placement
KEYS = place_keys(BANK)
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
HEADER = ('// OC-style question bank (Phase 4b-1): docs/oc-questions-review.md. Used ONLY by the OC mock test of the Years 5-6\n'
          '// course (docs/mock-test-4a.md); not a course. Loaded by index.html only when a mock paper is built or reviewed (OC_BANK,\n'
          "// with this file's content hash as its version). GENERATED by tests/sympy_oc_bank.py --write: do not edit by hand.\n")
def content_js(bank=None):
    bank = ordered(bank or BANK)
    return (HEADER + "registerMockBank({\n  id: 'oc',\n  level: 'OC',\n  questions: [\n"
            + ',\n'.join('    ' + json.dumps(item(e), ensure_ascii=False, separators=(',', ':')) for e in bank) + '\n  ]\n});\n')
OC_RE = re.compile(r"(const OC_BANK=\{id:'oc',file:'content/oc\.js',version:')([0-9a-f]{10}|<generated>)(')")

MARKER = '<!-- generated by tests/sympy_oc_bank.py --write: everything below this line -->'
def fig_summary(f): return S3.fig_summary(f)
def review_part(bank=None):
    bank = ordered(bank or BANK)
    keys = {L_: sum(1 for e in bank if e['a'] == L_) for L_ in 'ABCDE'}
    md = [MARKER, '', '## The mix', '', '| Strand | ' + ' | '.join(TYPES) + ' | Total |', '|---|' + '---|' * (len(TYPES) + 1)]
    for s_ in STRANDS:
        md.append(f'| {s_} | ' + ' | '.join(str(sum(1 for e in bank if e['strand'] == s_ and e['type'] == t_)) for t_ in TYPES) + f" | {sum(1 for e in bank if e['strand'] == s_)} |")
    md.append('| Total | ' + ' | '.join(str(sum(1 for e in bank if e['type'] == t_)) for t_ in TYPES) + f' | {len(bank)} |')
    md += ['', '| Topic | Strand | Questions |', '|---|---|---|']
    seen_t = []
    for e in bank:
        if e['topic'] not in seen_t: seen_t.append(e['topic']); md.append(f"| {e['topic']} | {e['strand']} | {sum(1 for z in bank if z['topic'] == e['topic'])} |")
    md += ['', 'Keys: ' + ', '.join(f'{L_} {n_}' for L_, n_ in keys.items()) + '.', '', '## Questions', '',
           f'{len(bank)} questions. Every answer and option below was computed in tests/sympy_oc_bank.py. The key is in bold; each wrong option',
           'shows the mistake it models (its "why" note, not shown in the app).', '']
    cur = None
    for e in bank:
        if (e['strand'], e['topic']) != cur:
            if cur is None or cur[0] != e['strand']: md += [f"### {e['strand']}", '']
            cur = (e['strand'], e['topic']); md += [f"#### {e['topic']}", '']
        md.append(f"##### `{qid(e)}` · {e['type']} · {e['strategy']}")
        md.append('')
        md.append(f"- **Question:** {esc_md(e['q'])}")
        md.append('- **Options:** ' + ' · '.join((f"**{L_} {esc_md(o['text'])}** (right)" if o['why'] is None else f"{L_} {esc_md(o['text'])} ({esc_md(o['why'])})") for L_, o in zip('ABCDE', e['opts'])))
        md.append(f"- **Answer:** {e['a']}")
        md.append(f"- **Figure:** {fig_summary(e['fig'])}" if e['fig'] else '- **Figure:** none')
        md.append(f"- **Hint:** {esc_md(hint(e)).replace(chr(10), ' ')}")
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
        t = re.sub(r'\s*(°|cm²|cm|min|h)$', '', o['text'])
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
def run_checks(bank, content_text, html_text, doc_text):
    res = []
    def chk(name, okv, detail=''): res.append((name, bool(okv), detail))
    ids = [qid(e) for e in bank]
    chk(f'count: {N_Q} questions', len(bank) == N_Q, str(len(bank)))
    sc = {s_: sum(1 for e in bank if e['strand'] == s_) for s_ in STRANDS}
    chk('strands: ' + ', '.join(f'{s_} {n_}' for s_, n_ in STRANDS.items()), sc == STRANDS and all(e['strand'] in STRANDS for e in bank), json.dumps(sc))
    tc = {t_: sum(1 for e in bank if e['type'] == t_) for t_ in TYPES}
    chk(f'types: word, pattern, spatial and data at least {TYPE_MIN} each, no other type', all(v >= TYPE_MIN for v in tc.values()) and all(e['type'] in TYPES for e in bank), json.dumps(tc))
    tops = {}
    for e in bank: tops.setdefault(e['topic'], set()).add(e['strand']); tops[e['topic']] = tops[e['topic']]
    topn = {t_: sum(1 for e in bank if e['topic'] == t_) for t_ in tops}
    chk(f'topics: at least {TOPIC_MIN} topics, at most {TOPIC_MAX} questions in one, each topic in one strand, every topic a short name',
        len(topn) >= TOPIC_MIN and max(topn.values()) <= TOPIC_MAX and all(len(v) == 1 for v in tops.values()) and all(0 < len(t_) <= 30 for t_ in topn), json.dumps(topn))
    keys = {L_: sum(1 for e in bank if e['a'] == L_) for L_ in 'ABCDE'}
    chk(f'keys: each letter A–E the key {KEY_RANGE[0]}–{KEY_RANGE[1]} times', all(KEY_RANGE[0] <= v <= KEY_RANGE[1] for v in keys.values()), json.dumps(keys))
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
    big = [f'{i_}: {m_}' for e, i_ in zip(bank, ids) for t_ in [e['q']] + e['mc'] for m_ in re.findall(r'\d{4,}', t_)]
    chk('no calculator: numbers of 4+ digits are grouped with U+202F (none needed in batch 1)', not big, '; '.join(big[:4]))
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
    if 'const OC_BANK=' not in html_text:
        print('PASS this index.html has no OC bank yet (main before Phase 4b-1): nothing to check'); print('RESULT 1/1'); sys.exit(0)
    content_text, doc_text = read(CONTENT), read(DOC)
    results = run_checks(BANK, content_text, html_text, doc_text)
    for name, okv, detail in results: print(('PASS ' if okv else 'FAIL ') + name + ('' if okv or not detail else f'  ({detail})'))
    # deliberate faults: each must make at least one named check fail
    def faulty(mut, expect, html=None, content=None):
        B = copy.deepcopy(BANK); mut(B)
        r_ = run_checks(B, content if content is not None else content_js(B), html if html is not None else OC_RE.sub(lambda m: m.group(1) + version_of(content_js(B)) + m.group(3), html_text),
                        doc_text.split(MARKER)[0] + review_part(B))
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
    FAULTS = [('a wrong key', wrong_key, 'options'), ('two options of equal value: "N" and "N "', equal_opts, 'options'), ('a wrong option equal to the answer ("N/1")', half_dup, 'options'),
              ('a missing why note', no_why, 'options'), ('a bad key spread', bad_spread, 'keys'), ('a wrong strand count', strand_moved, 'strands'),
              ('a topic with 9 questions', big_topic, 'topics'), ('too few data questions', few_type, 'types'), ('an unknown figure type', new_fig, 'figures: existing'),
              ('a negative number', negative, 'level'), ('a hint without "So the answer is"', no_answer_line, 'hints'), ('an unknown strategy', bad_strategy, 'strategies'), ('a name not on the made-up list', real_name, 'names'), ('an option that is the letter "B"', letter_opt, 'options')]
    fres = []
    for name, mut, expect in FAULTS:
        okv = faulty(mut, expect); fres.append(okv); print(('PASS ' if okv else 'FAIL ') + f'deliberate fault ({name}): caught by "{expect}…"')
    okv = faulty(lambda B: None, 'index.html', html=OC_RE.sub(lambda m: m.group(1) + '0123456789' + m.group(3), html_text)); fres.append(okv)
    print(('PASS ' if okv else 'FAIL ') + 'deliberate fault (a stale version in index.html): caught')
    okv = faulty(lambda B: None, 'content/oc.js', content=content_js(BANK).replace('Ella', 'Elle', 1)); fres.append(okv)
    print(('PASS ' if okv else 'FAIL ') + 'deliberate fault (content/oc.js edited by hand): caught')
    passed = sum(1 for r_ in results if r_[1]) + sum(fres); total = len(results) + len(fres)
    print(f'RESULT {passed}/{total}')
    sys.exit(0 if passed == total else 1)
