"""Year 10 course bank: the only source of content/y10.js (docs/courses-design.md part 6, PR 1 "y10-shell").

PR 1 has 4 review units (ICE-EM Year 10 Ch 1-4, used for topics only): 68 Practice questions (17 per unit: A5 B5 C4 D3)
and 12 Summary cards. PR 3 ("y10-measure-trig") adds units 6, 8, 12 and the first Extension unit 108 (multiple choice): 100 questions, 14 cards. q, a, alts and h are the owner-approved text (BANK below). "id", "tag", "ok" and "no" are check
values: they never go into content/y10.js ("tag" only into the review doc).
Every answer is computed here from the numbers in its question with sympy (`val`, in COMPUTE); the stored answer is never
copied into val. The answer and every alt (and every "ok" form) is then parsed back and compared with val; every "no"
form must differ.

Usage (from the repo root or tests/):
  python tests/sympy_y10_bank.py            check everything; content/y10.js, the y10 version in index.html and the
                                            generated part of docs/y10-questions-review.md must be up to date
  python tests/sympy_y10_bank.py --write    write content/y10.js, the y10 version in index.html and the review doc
Deliberate faults (always run in check mode): a wrong answer, a missing hint, a wrong level count, a stale version,
a changed question text (its ID no longer matches).
"""
import copy, hashlib, json, math, os, re, sys
from collections import Counter
from itertools import product
from sympy import (Rational, Integer, Symbol, symbols, sqrt, log, expand, simplify, solve, Eq, cancel, together, floor, Poly,
                   factor, expand_log, N as Nf, nsimplify, S, FiniteSet, Union, Intersection, Lt, Le, Gt, Ge,
                   pi, sin, cos, tan, asin, acos, atan, ceiling, fraction, limit, discriminant)
from sympy.solvers.inequalities import solve_univariate_inequality
from sympy import Interval, oo
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 'y10.js')
DOC = os.path.join(ROOT, 'docs', 'y10-questions-review.md')
R = Rational
x, y, a, b, k, n, t, u, v, w, p, c, z = symbols('x y a b k n t u v w p c z')
SYMS = {s.name: s for s in [x, y, a, b, k, n, t, u, v, w, p, c, z]}
MINUS = '\u2212'
SUPS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
UNITS_TITLES = {1: 'Consumer arithmetic', 2: 'Review of surds', 3: 'Algebra review', 4: 'Lines and linear equations',
                5: 'Quadratic equations', 6: 'Surface area and volume', 7: 'The parabola', 8: 'Review of congruence and similarity',
                9: 'Indices, exponentials and logarithms 1', 11: 'Circles, hyperbolas and simultaneous equations', 12: 'Further trigonometry',
                14: 'Indices, exponentials and logarithms 2', 15: 'Probability', 16: 'Direct and inverse proportion', 17: 'Polynomials', 18: 'Statistics', 19: 'Trigonometric functions', 20: 'Functions',
                108: 'Extension: Congruence and similarity proofs', 113: 'Extension: Circle geometry', 117: 'Extension: Polynomial division and theorems', 120: 'Extension: Inverse and composite functions'}   # unit id = ICE-EM Year 10 chapter number (108: owner decision)
UNIT_ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 108, 113, 117, 120]   # the order of units in content/y10.js
BANK_ORDER = [1, 2, 3, 4, 5, 7, 6, 8, 108, 12, 9, 14, 11, 15, 16, 18, 17, 19, 20, 113, 117, 120]   # the order of the questions in BANK_JSONL (PR 1-2 data, then PR 3 data, then PR 4 data, then PR 5 data, then PR 6 data, then PR 7a data, then PR 7b data)
OLD_UNITS = (1, 2, 3, 4, 5, 7)
EXT_UNITS = (108, 113, 117, 120)
UNIT_NUMS = {u: 'Unit %d' % u for u in UNIT_ORDER}; UNIT_NUMS[108] = 'Unit 8 Ext'; UNIT_NUMS[113] = 'Unit 13 Ext'; UNIT_NUMS[117] = 'Unit 17 Ext'; UNIT_NUMS[120] = 'Unit 20 Ext'
CARD_COUNTS = {1: 3, 2: 3, 3: 3, 4: 3, 5: 4, 6: 4, 7: 4, 8: 3, 9: 4, 11: 4, 12: 4, 14: 4, 15: 4, 16: 4, 17: 4, 18: 4, 19: 4, 20: 4, 108: 3, 113: 3, 117: 3, 120: 3}
LEVEL_COUNTS = {'A': 5, 'B': 5, 'C': 4, 'D': 3}   # units 1-4, 8 and the 4 Extension units (108, 113, 117, 120)
LEVEL_COUNTS_BIG = {'A': 10, 'B': 10, 'C': 7, 'D': 6}   # units 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19 and 20
def level_counts(u): return LEVEL_COUNTS_BIG if u in (5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20) else LEVEL_COUNTS
MC_KEYS = {'A': 4, 'B': 4, 'C': 5, 'D': 4}   # the key counts of the 17 multiple-choice questions of unit 108
PR4_UNITS = (9, 14)   # PR 4 (y10-exp-log): 66 questions (33 + 33), 8 cards; unit 14 has 2 multiple-choice questions (keys C and D), and 4 graph figures are in these units
PR5_UNITS = (11, 15, 16)   # PR 5 (y10-curves-chance): 99 questions (33 + 33 + 33), 12 cards; 5 multiple-choice questions (10 C, 20 A, 27 B in unit 11, 43 D in unit 15, 71 B in unit 16), 11 figures, 2 word questions (8 and 47)
PR6_UNITS = (18,)   # PR 6 (y10-statistics): 33 questions, 4 cards; 3 multiple-choice questions (7 D, 9 B, 16 C), 11 figures (4 box plots, 2 scatter plots), 2 word questions (22 and 25)
LEVEL_NAMES = {'A': 'Section A — Direct Practice', 'B': 'Section B — Multi-step', 'C': 'Section C — Word Problems',
               'D': 'Section D — Challenge (HSC)'}  # = COURSES[0].levelNames (checked against index.html below)

BANK_JSONL = r'''
{"id": "y10-0g1hpnu", "unit": 1, "s": "A", "tag": "Core", "q": "Find 35% of $260.", "a": "91", "alts": ["$91"], "h": "35% = 0.35, and 0.35 × 260 = 91", "ok": ["91", "$91"], "no": ["9.1", "169"]}
{"id": "y10-0dnl5e2", "unit": 1, "s": "A", "tag": "Core", "q": "Write 0.375 as a percentage.", "a": "37.5", "alts": ["37.5%"], "h": "Multiply by 100: 0.375 × 100 = 37.5%", "ok": ["37.5", "37.5%"], "no": ["0.375", "3.75"]}
{"id": "y10-1w6okps", "unit": 1, "s": "A", "tag": "Core", "q": "A shirt costs $80. It is discounted by 25%. Find the sale price.", "a": "60", "alts": ["$60"], "h": "Pay 75% of the price: 0.75 × 80 = 60", "ok": ["60", "$60"], "no": ["20", "55"]}
{"id": "y10-06qwaje", "unit": 1, "s": "A", "tag": "Core", "q": "An item costs $150 before GST. GST is 10%. Find the price including GST.", "a": "165", "alts": ["$165"], "h": "Price with GST = 1.1 × 150 = 165", "ok": ["165", "$165"], "no": ["150", "160"]}
{"id": "y10-0nmsimr", "unit": 1, "s": "A", "tag": "Core", "q": "Write $18 as a percentage of $240.", "a": "7.5", "alts": ["7.5%"], "h": "18/240 × 100 = 7.5%", "ok": ["7.5", "7.5%"], "no": ["0.075", "13.3"]}
{"id": "y10-09snrx2", "unit": 1, "s": "B", "tag": "Core", "q": "A price of $220 includes 10% GST. How much of the price is GST?", "a": "20", "alts": ["$20"], "h": "The price is 110% of the pre-GST price: 220 ÷ 1.1 = 200. GST = 220 − 200 = 20. (Not 10% of 220 = 22.)", "ok": ["20", "$20"], "no": ["22", "200"]}
{"id": "y10-1m0un7w", "unit": 1, "s": "B", "tag": "Core", "q": "A salary rises from $64 000 to $67 200. Find the percentage increase.", "a": "5", "alts": ["5%"], "h": "Increase = 3200. 3200/64 000 × 100 = 5%. Divide by the OLD salary.", "ok": ["5", "5%"], "no": ["4.76", "3200"]}
{"id": "y10-0lplusk", "unit": 1, "s": "B", "tag": "Core", "q": "A council rate rises by 3.5% to $1863. What was the rate before the rise?", "a": "1800", "alts": ["$1800"], "h": "New = 1.035 × old, so old = 1863 ÷ 1.035 = 1800", "ok": ["1800", "$1800", "$1 800"], "no": ["1797.80", "1798.21"]}
{"id": "y10-0lvvb2m", "unit": 1, "s": "B", "tag": "Core", "q": "$8000 is invested at 4.5% p.a., compounded yearly, for 3 years. Find the final value, to the nearest cent.", "a": "9129.33", "alts": ["$9129.33"], "h": "A = 8000 × 1.045³ = 9129.329… ≈ 9129.33", "ok": ["9129.33", "$9129.33"], "no": ["9080", "9129.3"]}
{"id": "y10-06tskr8", "unit": 1, "s": "B", "tag": "Core", "q": "$12 000 is invested at 6% p.a., compounded monthly, for 2 years. Find the final value, to the nearest cent.", "a": "13525.92", "alts": ["$13525.92"], "h": "Monthly rate = 6% ÷ 12 = 0.5%. Number of months = 24. A = 12 000 × 1.005²⁴ = 13 525.917… ≈ 13 525.92", "ok": ["13525.92", "$13 525.92"], "no": ["13440", "13525.9"]}
{"id": "y10-1pqppd7", "unit": 1, "s": "C", "tag": "Core", "q": "A phone bought for $1200 loses 30% of its value each year (declining balance). Find its value after 2 years.", "a": "588", "alts": ["$588"], "h": "Each year keep 70%: 1200 × 0.7² = 1200 × 0.49 = 588", "ok": ["588", "$588"], "no": ["480", "720"]}
{"id": "y10-0j6we6l", "unit": 1, "s": "C", "tag": "Core", "q": "A house worth $650 000 grows in value by 4% p.a., compounded yearly. Find its value after 5 years, to the nearest dollar.", "a": "790824", "alts": ["$790824", "790 824"], "h": "650 000 × 1.04⁵ = 790 824.38… ≈ 790 824", "ok": ["790824", "$790 824"], "no": ["780000", "790824.38"]}
{"id": "y10-1b3acte", "unit": 1, "s": "C", "tag": "Core", "q": "In a made-up tax system, there is no tax on the first $20 000 of income. Income from $20 001 to $50 000 is taxed at 20%. Income over $50 000 is taxed at 35%. Find the tax on an income of $72 000.", "a": "13700", "alts": ["$13700", "13 700"], "h": "20% of (50 000 − 20 000) = 6000. 35% of (72 000 − 50 000) = 35% of 22 000 = 7700. Tax = 6000 + 7700 = 13 700. Each rate applies only to its own part.", "ok": ["13700", "$13 700"], "no": ["25200", "14400"]}
{"id": "y10-1wfs92j", "unit": 1, "s": "C", "tag": "Core", "q": "$5000 is invested at 8% p.a., compounded quarterly, for 3 years. How much interest is earned? Answer to the nearest cent.", "a": "1341.21", "alts": ["$1341.21"], "h": "Quarterly rate = 2%, 12 quarters. A = 5000 × 1.02¹² = 6341.208… Interest = 6341.21 − 5000 = 1341.21", "ok": ["1341.21", "$1341.21"], "no": ["1200", "6341.21"]}
{"id": "y10-13qi9ne", "unit": 1, "s": "D", "tag": "Core", "q": "$10 000 is invested at 7% p.a., compounded yearly. After how many whole years is it first worth at least $20 000?", "a": "11", "alts": ["11 years"], "h": "1.07¹⁰ ≈ 1.967 (not yet double) and 1.07¹¹ ≈ 2.105, so 11 years", "ok": ["11", "11 years"], "no": ["10", "14"]}
{"id": "y10-13fhrsd", "unit": 1, "s": "D", "tag": "Core", "q": "A car loses 15% of its value each year. After 3 years it is worth $24 565. Find its value when new.", "a": "40000", "alts": ["$40000", "40 000"], "h": "V × 0.85³ = 24 565. 0.85³ = 0.614125, so V = 24 565 ÷ 0.614125 = 40 000", "ok": ["40000", "$40 000"], "no": ["24565", "35823.91"]}
{"id": "y10-1318peh", "unit": 1, "s": "D", "tag": "Core", "q": "$10 000 is invested for 1 year. Bank A pays 6% p.a., compounded yearly. Bank B pays 5.9% p.a., compounded monthly. How much more does Bank B pay? Answer to the nearest cent.", "a": "6.22", "alts": ["$6.22"], "h": "A: 10 000 × 1.06 = 10 600. B: 10 000 × (1 + 0.059/12)¹² = 10 606.22… Difference = 6.22. More compounding periods can beat a higher rate.", "ok": ["6.22", "$6.22"], "no": ["0", "6.2"]}
{"id": "y10-1ratfsf", "unit": 2, "s": "A", "tag": "Advanced", "q": "Simplify √72.", "a": "6√2", "alts": ["6sqrt(2)"], "h": "72 = 36 × 2, so √72 = 6√2. Use the largest square factor.", "ok": ["6√2"], "no": ["√72", "3√8"]}
{"id": "y10-1jy6t2v", "unit": 2, "s": "A", "tag": "Advanced", "q": "Simplify 2√3 × 5√6.", "a": "30√2", "alts": ["30sqrt(2)"], "h": "2 × 5 = 10 and √3 × √6 = √18 = 3√2. So 10 × 3√2 = 30√2", "ok": ["30√2"], "no": ["10√18", "30√3"]}
{"id": "y10-1rwlqdl", "unit": 2, "s": "A", "tag": "Advanced", "q": "Simplify 5√7 − 2√7 + √7.", "a": "4√7", "alts": ["4sqrt(7)"], "h": "Like surds: 5 − 2 + 1 = 4, so 4√7", "ok": ["4√7"], "no": ["2√7", "4√21"]}
{"id": "y10-1adcrkx", "unit": 2, "s": "A", "tag": "Advanced", "q": "Rationalise the denominator: 5/√2.", "a": "5√2/2", "alts": ["(5√2)/2", "5sqrt(2)/2"], "h": "Multiply top and bottom by √2: 5√2/2", "ok": ["5√2/2", "(5√2)/2"], "no": ["5/√2", "5√2"]}
{"id": "y10-17fpzap", "unit": 2, "s": "A", "tag": "Advanced", "q": "Simplify √12 + √27.", "a": "5√3", "alts": ["5sqrt(3)"], "h": "√12 = 2√3 and √27 = 3√3, so 2√3 + 3√3 = 5√3", "ok": ["5√3"], "no": ["√39", "5√6"]}
{"id": "y10-1or68f9", "unit": 2, "s": "B", "tag": "Advanced", "q": "Simplify √20 × √15.", "a": "10√3", "alts": ["10sqrt(3)"], "h": "√20 × √15 = √300 = √(100 × 3) = 10√3", "ok": ["10√3"], "no": ["√300", "5√12"]}
{"id": "y10-107x8hf", "unit": 2, "s": "B", "tag": "Advanced", "q": "Expand and simplify (2√3 + 1)(√3 − 4).", "a": "2−7√3", "alts": ["2-7sqrt(3)", "−7√3+2"], "h": "2√3 × √3 = 6, 2√3 × (−4) = −8√3, 1 × √3 = √3, 1 × (−4) = −4. Total: 6 − 4 − 8√3 + √3 = 2 − 7√3", "ok": ["2−7√3", "-7√3+2"], "no": ["2+7√3", "−2−7√3"]}
{"id": "y10-17ghq4v", "unit": 2, "s": "B", "tag": "Advanced", "q": "Rationalise the denominator: 3/(2√5).", "a": "3√5/10", "alts": ["(3√5)/10", "3sqrt(5)/10"], "h": "Multiply top and bottom by √5: 3√5/(2 × 5) = 3√5/10", "ok": ["3√5/10"], "no": ["3/(2√5)", "3√5/5"]}
{"id": "y10-08kc0t3", "unit": 2, "s": "B", "tag": "Advanced", "q": "Expand and simplify (√7 − √2)².", "a": "9−2√14", "alts": ["9-2sqrt(14)", "−2√14+9"], "h": "(a − b)² = a² − 2ab + b²: 7 − 2√14 + 2 = 9 − 2√14. Do not forget the middle term.", "ok": ["9−2√14", "-2√14+9"], "no": ["5", "9+2√14"]}
{"id": "y10-1o2gf1f", "unit": 2, "s": "B", "tag": "Advanced", "q": "Simplify √50 − √18 + √8.", "a": "4√2", "alts": ["4sqrt(2)"], "h": "5√2 − 3√2 + 2√2 = 4√2", "ok": ["4√2"], "no": ["√40", "2√2"]}
{"id": "y10-0l13b7c", "unit": 2, "s": "C", "tag": "Advanced", "q": "A rectangle is (3 + √2) cm long and (3 − √2) cm wide. Find its area.", "a": "7", "alts": ["7 cm²"], "h": "Difference of squares: 3² − (√2)² = 9 − 2 = 7 cm²", "ok": ["7", "7 cm²"], "no": ["9", "11"]}
{"id": "y10-0u7ef98", "unit": 2, "s": "C", "tag": "Advanced", "q": "A square has a diagonal of 6 cm. Find its side length in simplest surd form.", "a": "3√2", "alts": ["3√2 cm", "3sqrt(2)"], "h": "Pythagoras: s² + s² = 36, so s² = 18 and s = √18 = 3√2 cm", "ok": ["3√2", "3√2 cm"], "no": ["√18", "6√2"]}
{"id": "y10-0amd8q7", "unit": 2, "s": "C", "tag": "Advanced", "q": "A right-angled triangle has shorter sides 2√3 cm and √6 cm. Find the hypotenuse in simplest surd form.", "a": "3√2", "alts": ["3√2 cm", "3sqrt(2)"], "h": "c² = (2√3)² + (√6)² = 12 + 6 = 18, so c = 3√2 cm", "ok": ["3√2"], "no": ["√18", "18"]}
{"id": "y10-1rlxmxl", "unit": 2, "s": "C", "tag": "Advanced", "q": "Rationalise the denominator and simplify: 4/(√5 − 1).", "a": "√5+1", "alts": ["1+√5", "sqrt(5)+1"], "h": "Multiply by (√5 + 1)/(√5 + 1): 4(√5 + 1)/(5 − 1) = 4(√5 + 1)/4 = √5 + 1", "ok": ["√5+1", "1+√5"], "no": ["4√5+4", "√5−1"]}
{"id": "y10-1dp0jol", "unit": 2, "s": "D", "tag": "Advanced", "q": "Rationalise the denominator and simplify: (√3 + 1)/(√3 − 1).", "a": "2+√3", "alts": ["√3+2", "2+sqrt(3)"], "h": "Multiply by (√3 + 1)/(√3 + 1): (√3 + 1)²/(3 − 1) = (4 + 2√3)/2 = 2 + √3", "ok": ["2+√3", "√3+2"], "no": ["1+√3", "4+2√3"]}
{"id": "y10-09r7jdp", "unit": 2, "s": "D", "tag": "Advanced", "q": "(2 + √3)² = a + b√3, where a and b are integers. Find a and b.", "a": "a=7, b=4", "alts": ["a=7,b=4", "7, 4"], "h": "(2 + √3)² = 4 + 4√3 + 3 = 7 + 4√3, so a = 7 and b = 4", "ok": ["a=7, b=4", "b=4, a=7"], "no": ["a=4, b=7", "a=5, b=4"]}
{"id": "y10-0ytna0e", "unit": 2, "s": "D", "tag": "Advanced", "q": "Simplify 1/(√2 + 1) + 1/(√2 − 1).", "a": "2√2", "alts": ["2sqrt(2)"], "h": "1/(√2 + 1) = √2 − 1 and 1/(√2 − 1) = √2 + 1. Sum = 2√2", "ok": ["2√2"], "no": ["0", "√2"]}
{"id": "y10-15ksb5n", "unit": 3, "s": "A", "tag": "Core", "q": "Expand and simplify 3(2x − 5) − 2(x − 4).", "a": "4x−7", "alts": ["4x-7"], "h": "6x − 15 − 2x + 8 = 4x − 7. Note −2 × −4 = +8.", "ok": ["4x−7", "4x-7"], "no": ["4x−23", "4x−1"]}
{"id": "y10-1ta54u2", "unit": 3, "s": "A", "tag": "Core", "q": "Solve 5x − 7 = 3x + 9.", "a": "8", "alts": ["x=8"], "h": "5x − 3x = 9 + 7, so 2x = 16 and x = 8", "ok": ["8", "x=8"], "no": ["1", "2"]}
{"id": "y10-0ux46gy", "unit": 3, "s": "A", "tag": "Advanced", "q": "Factorise 3x² + 11x + 6.", "a": "(3x+2)(x+3)", "alts": ["(x+3)(3x+2)"], "h": "Find two numbers that multiply to 3 × 6 = 18 and add to 11: 9 and 2. 3x² + 9x + 2x + 6 = 3x(x + 3) + 2(x + 3) = (3x + 2)(x + 3)", "ok": ["(3x+2)(x+3)", "(x+3)(3x+2)"], "no": ["(3x+1)(x+6)", "(3x+3)(x+2)"]}
{"id": "y10-0w26vfc", "unit": 3, "s": "A", "tag": "Core", "q": "Solve 3x + 4 < 19.", "a": "x<5", "alts": ["x < 5"], "h": "3x < 15, so x < 5", "ok": ["x<5", "x < 5"], "no": ["x>5", "5"]}
{"id": "y10-1povxz0", "unit": 3, "s": "A", "tag": "Core", "q": "Expand and simplify (3x − 2)(x + 5).", "a": "3x²+13x−10", "alts": ["3x^2+13x-10"], "h": "3x² + 15x − 2x − 10 = 3x² + 13x − 10", "ok": ["3x²+13x−10", "3x^2 + 13x - 10"], "no": ["3x²−10", "3x²+17x−10"]}
{"id": "y10-1ymtpbv", "unit": 3, "s": "B", "tag": "Advanced", "q": "Factorise 6x² + x − 12.", "a": "(3x−4)(2x+3)", "alts": ["(2x+3)(3x−4)", "(2x+3)(3x-4)"], "h": "Numbers that multiply to 6 × (−12) = −72 and add to 1: 9 and −8. 6x² + 9x − 8x − 12 = 3x(2x + 3) − 4(2x + 3) = (3x − 4)(2x + 3)", "ok": ["(3x−4)(2x+3)", "(2x+3)(3x-4)"], "no": ["(3x+4)(2x−3)", "(6x−4)(x+3)"]}
{"id": "y10-1586iqn", "unit": 3, "s": "B", "tag": "Core", "q": "Solve (x + 4)/2 + (x − 1)/5 = 6.", "a": "6", "alts": ["x=6"], "h": "Multiply every term by 10: 5(x + 4) + 2(x − 1) = 60. 5x + 20 + 2x − 2 = 60, so 7x = 42 and x = 6", "ok": ["6", "x=6"], "no": ["5", "42"]}
{"id": "y10-0bmw037", "unit": 3, "s": "B", "tag": "Core", "q": "Solve −2x + 5 ≥ 11.", "a": "x≤−3", "alts": ["x<=-3", "x ≤ −3"], "h": "−2x ≥ 6. Dividing by a negative number reverses the sign: x ≤ −3", "ok": ["x≤−3", "x<=-3"], "no": ["x≥−3", "−3"]}
{"id": "y10-0b8r3m9", "unit": 3, "s": "B", "tag": "Core", "q": "Make t the subject of v = u + at.", "a": "t=(v−u)/a", "alts": ["t=(v-u)/a"], "h": "v − u = at, so t = (v − u)/a", "ok": ["t=(v−u)/a", "t = (v - u)/a"], "no": ["t=v−u/a", "t=(u−v)/a"]}
{"id": "y10-0ci9wzp", "unit": 3, "s": "B", "tag": "Advanced", "q": "Simplify (x² − 16)/(x² − x − 12).", "a": "(x+4)/(x+3)", "alts": ["(x + 4)/(x + 3)"], "h": "Factorise: (x − 4)(x + 4) / ((x − 4)(x + 3)). Cancel (x − 4): (x + 4)/(x + 3). Only cancel whole factors.", "ok": ["(x+4)/(x+3)"], "no": ["(x−4)/(x+3)", "x+4/x+3"]}
{"id": "y10-0hwgi8b", "unit": 3, "s": "C", "tag": "Core", "q": "A rectangle's length is 3 cm more than twice its width. Its perimeter is 54 cm. Find its width.", "a": "8", "alts": ["8 cm"], "h": "Width w, length 2w + 3. 2(w + 2w + 3) = 54, so 6w + 6 = 54 and w = 8 cm", "ok": ["8", "8 cm"], "no": ["17", "9"]}
{"id": "y10-11oo6lu", "unit": 3, "s": "C", "tag": "Core", "q": "A taxi charges $4.50 plus $2.20 per kilometre. What is the greatest whole number of kilometres you can travel for $40?", "a": "16", "alts": ["16 km"], "h": "4.50 + 2.20k ≤ 40, so 2.20k ≤ 35.50 and k ≤ 16.1… The greatest whole number is 16", "ok": ["16", "16 km"], "no": ["17", "16.1"]}
{"id": "y10-191sgur", "unit": 3, "s": "C", "tag": "Advanced", "q": "A rectangle has area (3x² + 10x + 8) cm² and width (x + 2) cm. Find an expression for its length.", "a": "3x+4", "alts": ["(3x+4)", "3x + 4 cm"], "h": "3x² + 10x + 8 = (3x + 4)(x + 2), so the length is (3x + 4) cm", "ok": ["3x+4", "(3x+4)"], "no": ["3x+2", "x+4"]}
{"id": "y10-1gk5l57", "unit": 3, "s": "C", "tag": "Core", "q": "The angle sum of a polygon with n sides is S = 180(n − 2) degrees. Find n when S = 1260.", "a": "9", "alts": ["n=9"], "h": "1260 = 180(n − 2), so n − 2 = 7 and n = 9", "ok": ["9", "n=9"], "no": ["7", "5"]}
{"id": "y10-1iqn4bq", "unit": 3, "s": "D", "tag": "Advanced", "q": "Write as a single fraction: 2/(x − 1) − 3/(x + 2).", "a": "(7−x)/((x−1)(x+2))", "alts": ["(-x+7)/((x-1)(x+2))", "(7-x)/(x^2+x-2)", "-(x-7)/((x-1)(x+2))"], "h": "Common denominator (x − 1)(x + 2): [2(x + 2) − 3(x − 1)] / ((x − 1)(x + 2)) = (2x + 4 − 3x + 3)/… = (7 − x)/((x − 1)(x + 2)). Keep brackets: −3(x − 1) = −3x + 3.", "ok": ["(7−x)/((x−1)(x+2))", "(-x+7)/((x-1)(x+2))", "(7-x)/(x²+x-2)"], "no": ["(x−7)/((x−1)(x+2))", "−1/(2x+1)"]}
{"id": "y10-0z98wvt", "unit": 3, "s": "D", "tag": "Advanced", "q": "Simplify (2x² + 5x − 3)/(4x² − 1).", "a": "(x+3)/(2x+1)", "alts": ["(x + 3)/(2x + 1)"], "h": "Top: (2x − 1)(x + 3). Bottom: (2x − 1)(2x + 1). Cancel (2x − 1): (x + 3)/(2x + 1)", "ok": ["(x+3)/(2x+1)"], "no": ["(x−3)/(2x−1)", "5x−3"]}
{"id": "y10-1rfqnpl", "unit": 3, "s": "D", "tag": "Advanced", "q": "Solve 3/(x + 1) = 2/(x − 3).", "a": "11", "alts": ["x=11"], "h": "Cross-multiply: 3(x − 3) = 2(x + 1). 3x − 9 = 2x + 2, so x = 11. Check: x = 11 does not make a denominator 0.", "ok": ["11", "x=11"], "no": ["−11", "7"]}
{"id": "y10-1r328ko", "unit": 4, "s": "A", "tag": "Core", "q": "Find the gradient of the line 2x + 5y − 10 = 0.", "a": "−2/5", "alts": ["-2/5", "-0.4", "m=-2/5"], "h": "Make y the subject: 5y = −2x + 10, so y = −2x/5 + 2. The gradient is −2/5", "ok": ["−2/5", "-0.4"], "no": ["2/5", "−5/2"]}
{"id": "y10-0m5elm6", "unit": 4, "s": "A", "tag": "Core", "q": "Find the equation of the line with gradient 3 that passes through (2, −1). Give it in the form y = mx + c.", "a": "y=3x−7", "alts": ["y=3x-7"], "h": "y − (−1) = 3(x − 2), so y + 1 = 3x − 6 and y = 3x − 7", "ok": ["y=3x−7", "y = 3x - 7"], "no": ["y=3x+7", "y=3x−5"]}
{"id": "y10-0zocase", "unit": 4, "s": "A", "tag": "Advanced", "q": "Find the gradient of a line perpendicular to 3x − 4y + 8 = 0.", "a": "−4/3", "alts": ["-4/3", "m=-4/3"], "h": "Make y the subject: 4y = 3x + 8, so the line's gradient is 3/4. The perpendicular gradient is −1 ÷ (3/4) = −4/3", "ok": ["−4/3", "-4/3", "m = -4/3"], "no": ["4/3", "3/4", "−3/4"]}
{"id": "y10-1vnz77v", "unit": 4, "s": "A", "tag": "Core", "q": "Find the midpoint of (−4, 3) and (6, −5).", "a": "(1,−1)", "alts": ["(1,-1)", "1,-1"], "h": "((−4 + 6)/2, (3 + (−5))/2) = (1, −1)", "ok": ["(1,−1)", "(1, -1)"], "no": ["(5,−4)", "(1,1)"]}
{"id": "y10-0nbn8aw", "unit": 4, "s": "A", "tag": "Core", "q": "Write y = 2x − 3 in the general form ax + by + c = 0, with a > 0.", "a": "2x−y−3=0", "alts": ["2x-y-3=0"], "h": "Move every term to one side: 0 = 2x − y − 3, so 2x − y − 3 = 0", "ok": ["2x−y−3=0", "2x - y - 3 = 0"], "no": ["−2x+y+3=0", "2x−y=3"]}
{"id": "y10-1j72lb2", "unit": 4, "s": "B", "tag": "Core", "q": "Find the equation of the line through (1, 4) and (3, −2). Give it in the form y = mx + c.", "a": "y=−3x+7", "alts": ["y=-3x+7", "y=7-3x"], "h": "m = (−2 − 4)/(3 − 1) = −3. y − 4 = −3(x − 1), so y = −3x + 7", "ok": ["y=−3x+7", "y=7-3x"], "no": ["y=3x+1", "y=−3x+1"]}
{"id": "y10-1mq5jei", "unit": 4, "s": "B", "tag": "Advanced", "q": "Find the equation of the line through (−2, 5) that is perpendicular to y = x/2 + 1. Give it in the form y = mx + c.", "a": "y=−2x+1", "alts": ["y=-2x+1", "y=1-2x"], "h": "The given gradient is 1/2, so the perpendicular gradient is −2. y − 5 = −2(x + 2), so y = −2x + 1", "ok": ["y=−2x+1", "y=1-2x"], "no": ["y=2x+9", "y=−2x+9"]}
{"id": "y10-08n92g1", "unit": 4, "s": "B", "tag": "Core", "q": "Find the equation of the line through (3, 1) that is parallel to 3x − y + 4 = 0. Give it in the form y = mx + c.", "a": "y=3x−8", "alts": ["y=3x-8"], "h": "3x − y + 4 = 0 gives y = 3x + 4, so m = 3. y − 1 = 3(x − 3), so y = 3x − 8", "ok": ["y=3x−8"], "no": ["y=3x+8", "y=−3x+10"]}
{"id": "y10-0x5ekd6", "unit": 4, "s": "B", "tag": "Advanced", "q": "Solve by elimination: 3x + 2y = 7 and 5x − 3y = 37.", "a": "x=5, y=−4", "alts": ["x=5,y=-4", "(5,-4)"], "h": "Multiply the first by 3 and the second by 2: 9x + 6y = 21 and 10x − 6y = 74. Add: 19x = 95, so x = 5. Then 15 + 2y = 7, so y = −4", "ok": ["x=5, y=−4", "(5,-4)", "y=-4, x=5"], "no": ["x=−4, y=5", "(4,−5)"]}
{"id": "y10-1qg0nil", "unit": 4, "s": "B", "tag": "Advanced", "q": "Find the distance between (−1, 2) and (3, −4). Give your answer in simplest surd form.", "a": "2√13", "alts": ["2sqrt(13)", "2√13 units"], "h": "d = √(4² + 6²) = √52 = √(4 × 13) = 2√13", "ok": ["2√13"], "no": ["√52", "2√5"]}
{"id": "y10-0iz1leh", "unit": 4, "s": "C", "tag": "Core", "q": "Gym A charges a $60 joining fee plus $15 per week. Gym B has no joining fee and charges $20 per week. After how many weeks is the total cost the same?", "a": "12", "alts": ["12 weeks"], "h": "60 + 15w = 20w, so 5w = 60 and w = 12", "ok": ["12", "12 weeks"], "no": ["60", "3"]}
{"id": "y10-0efnqea", "unit": 4, "s": "C", "tag": "Advanced", "q": "The points A(1, 1), B(4, 3) and C(2, 6) form a triangle. At which vertex is the right angle?", "a": "B", "alts": ["b", "at B", "angle B"], "h": "Gradient AB = 2/3. Gradient BC = (6 − 3)/(2 − 4) = −3/2. (2/3) × (−3/2) = −1, so AB ⟂ BC and the right angle is at B", "ok": ["B", "b"], "no": ["A", "C"]}
{"id": "y10-0rr1tkm", "unit": 4, "s": "C", "tag": "Core", "q": "The cost of hiring a hall is a linear function of the number of hours. 3 hours cost $270 and 7 hours cost $510. Find the cost of 10 hours.", "a": "690", "alts": ["$690"], "h": "Rate = (510 − 270)/(7 − 3) = 60 per hour. Fixed fee = 270 − 3 × 60 = 90. Cost of 10 hours = 90 + 600 = 690", "ok": ["690", "$690"], "no": ["600", "780"]}
{"id": "y10-1890fxk", "unit": 4, "s": "C", "tag": "Core", "q": "3 pens and 2 notebooks cost $13. 5 pens and 4 notebooks cost $24. Find the cost of one notebook.", "a": "3.50", "alts": ["$3.50", "3.5"], "h": "Let p and n be the prices. Double the first: 6p + 4n = 26. Subtract 5p + 4n = 24: p = 2. Then 6 + 2n = 13, so n = 3.50", "ok": ["3.50", "3.5", "$3.50"], "no": ["2", "3"]}
{"id": "y10-1bjjte6", "unit": 4, "s": "D", "tag": "Advanced", "q": "Find the equation of the perpendicular bisector of the interval from A(−2, 1) to B(4, 5). Give it in the form ax + by + c = 0, with a > 0.", "a": "3x+2y−9=0", "alts": ["3x+2y-9=0"], "h": "Midpoint (1, 3). Gradient AB = 4/6 = 2/3, so the bisector's gradient is −3/2. y − 3 = −3/2(x − 1). Times 2: 2y − 6 = −3x + 3, so 3x + 2y − 9 = 0", "ok": ["3x+2y−9=0", "3x + 2y - 9 = 0"], "no": ["3x+2y+9=0", "−3x−2y+9=0"]}
{"id": "y10-02n5san", "unit": 4, "s": "D", "tag": "Advanced", "q": "The lines 2x + ky = 5 and 4x − 6y = 1 are parallel. Find k.", "a": "−3", "alts": ["-3", "k=-3"], "h": "Gradient of 4x − 6y = 1 is 4/6 = 2/3. Gradient of 2x + ky = 5 is −2/k. −2/k = 2/3, so k = −3", "ok": ["−3", "k=-3"], "no": ["3", "k=−12"]}
{"id": "y10-0j1dn7i", "unit": 4, "s": "D", "tag": "Advanced", "q": "The line through (0, 6) is perpendicular to y = 2x − 3. Find the point where the two lines meet.", "a": "(3.6,4.2)", "alts": ["(18/5,21/5)", "(3.6, 4.2)", "x=3.6, y=4.2"], "h": "Perpendicular gradient −1/2, so y = −x/2 + 6. Solve 2x − 3 = −x/2 + 6: 2.5x = 9, x = 3.6, y = 4.2", "ok": ["(3.6,4.2)", "(18/5,21/5)", "(3.6, 4.2)"], "no": ["(3.6,4.2,0)", "(4.2,3.6)"]}
{"id":"y10-0dyij9d","unit":5,"s":"A","tag":"Advanced","q":"Solve x(x − 9) = 0.","a":"x=0 or x=9","alts":["0 or 9","x=9 or x=0"],"h":"If a product is 0, one factor is 0: x = 0 or x − 9 = 0, so x = 0 or x = 9.","ok":["x=0 or x=9","0, 9","x = 0 or x = 9"],"no":["x=9","x=0 or x=−9"]}
{"id":"y10-1cfyi67","unit":5,"s":"A","tag":"Advanced","q":"Solve (2x − 5)(x + 4) = 0.","a":"x=5/2 or x=−4","alts":["5/2 or −4","2.5 or −4","x=2.5 or x=−4"],"h":"2x − 5 = 0 gives x = 5/2. x + 4 = 0 gives x = −4.","ok":["x=5/2 or x=−4","x=-4 or x=2.5","5/2, -4"],"no":["x=5 or x=−4","x=−5/2 or x=4"]}
{"id":"y10-12f0wj0","unit":5,"s":"A","tag":"Advanced","q":"Solve x² − 11x + 24 = 0.","a":"x=3 or x=8","alts":["3 or 8","x=8 or x=3"],"h":"Two numbers with product 24 and sum −11: −3 and −8. (x − 3)(x − 8) = 0, so x = 3 or x = 8.","ok":["x=3 or x=8","3, 8"],"no":["x=−3 or x=−8"]}
{"id":"y10-1m3em70","unit":5,"s":"A","tag":"Advanced","q":"Solve x² + 2x − 48 = 0.","a":"x=6 or x=−8","alts":["6 or −8","x=−8 or x=6"],"h":"Product −48, sum 2: 8 and −6. (x + 8)(x − 6) = 0, so x = −8 or x = 6.","ok":["x=6 or x=−8","-8, 6","x=-8 or x=6"],"no":["x=−6 or x=8"]}
{"id":"y10-0e06n3r","unit":5,"s":"A","tag":"Advanced","q":"Solve x² = 13x.","a":"x=0 or x=13","alts":["0 or 13","x=13 or x=0"],"h":"Move all terms to the left: x² − 13x = 0, so x(x − 13) = 0. Do not divide by x: you would lose x = 0.","ok":["x=0 or x=13","0, 13"],"no":["x=13","13"]}
{"id":"y10-0kskpzb","unit":5,"s":"A","tag":"Advanced","q":"Solve x² = 14. Give exact answers.","a":"x=±√14","alts":["±√14","x=√14 or x=−√14","√14 or −√14"],"h":"Take the square root of both sides. There are two answers: x = √14 or x = −√14.","ok":["x=±√14","x=±sqrt(14)","-√14, √14"],"no":["x=√14","x=±7","x=3.74"]}
{"id":"y10-0wl4wmm","unit":5,"s":"A","tag":"Advanced","q":"What number must be added to x² + 14x to make a perfect square?","a":"49","alts":[],"h":"Halve the coefficient of x and square it: (14 ÷ 2)² = 7² = 49. Then x² + 14x + 49 = (x + 7)².","ok":["49"],"no":["7","196"]}
{"id":"y10-00c6pmn","unit":5,"s":"A","tag":"Advanced","q":"Write x² − 10x + 4 in the form (x − h)² + k.","a":"(x−5)²−21","alts":["(x-5)^2-21","(x − 5)² − 21"],"h":"Half of −10 is −5, and (−5)² = 25. x² − 10x + 25 − 25 + 4 = (x − 5)² − 21.","ok":["(x−5)²−21","(x-5)²-21"],"no":["(x−5)²+4","(x−5)²−29","(x+5)²−21"]}
{"id":"y10-1omp5at","unit":5,"s":"A","tag":"Advanced","q":"Find the value of the discriminant, Δ = b² − 4ac, for 2x² + 3x − 5 = 0.","a":"49","alts":["Δ=49"],"h":"a = 2, b = 3, c = −5. Δ = 3² − 4 × 2 × (−5) = 9 + 40 = 49.","ok":["49"],"no":["−31","−49"]}
{"id":"y10-19k8qjf","unit":5,"s":"A","tag":"Advanced","q":"Solve (x − 4)² = 9.","a":"x=7 or x=1","alts":["7 or 1","x=1 or x=7"],"h":"x − 4 = 3 or x − 4 = −3, so x = 7 or x = 1. Keep both signs of the square root.","ok":["x=7 or x=1","1, 7"],"no":["x=7","x=13 or x=−5"]}
{"id":"y10-1rqaxno","unit":5,"s":"B","tag":"Advanced","q":"Solve 3x² + 10x − 8 = 0.","a":"x=2/3 or x=−4","alts":["2/3 or −4","x=−4 or x=2/3"],"h":"a × c = 3 × (−8) = −24. Two numbers with product −24 and sum 10: 12 and −2. 3x² + 12x − 2x − 8 = 3x(x + 4) − 2(x + 4) = (3x − 2)(x + 4). So x = 2/3 or x = −4.","ok":["x=2/3 or x=−4","-4, 2/3"],"no":["x=−2/3 or x=4","x=2 or x=−4"]}
{"id":"y10-19w11f5","unit":5,"s":"B","tag":"Advanced","q":"Solve 4x² − 4x − 15 = 0.","a":"x=5/2 or x=−3/2","alts":["5/2 or −3/2","2.5 or −1.5","x=2.5 or x=−1.5"],"h":"a × c = −60. Product −60, sum −4: −10 and 6. 4x² − 10x + 6x − 15 = 2x(2x − 5) + 3(2x − 5) = (2x + 3)(2x − 5). So x = 5/2 or x = −3/2.","ok":["x=5/2 or x=−3/2","x=-1.5 or x=2.5"],"no":["x=5 or x=−3","x=−5/2 or x=3/2"]}
{"id":"y10-1yqhpz2","unit":5,"s":"B","tag":"Advanced","q":"Solve 5x² − 30x + 40 = 0.","a":"x=2 or x=4","alts":["2 or 4","x=4 or x=2"],"h":"Divide both sides by the common factor 5: x² − 6x + 8 = 0. (x − 2)(x − 4) = 0, so x = 2 or x = 4.","ok":["x=2 or x=4","2, 4"],"no":["x=10 or x=20","x=−2 or x=−4"]}
{"id":"y10-02pfw9j","unit":5,"s":"B","tag":"Advanced","q":"Solve x² + 6x − 3 = 0 by completing the square. Give exact answers.","a":"x=−3±2√3","alts":["−3±2√3","x=−3+2√3 or x=−3−2√3","−3+2√3 or −3−2√3"],"h":"x² + 6x = 3. Add (6 ÷ 2)² = 9 to both sides: (x + 3)² = 12. x + 3 = ±√12 = ±2√3, so x = −3 ± 2√3.","ok":["x=−3±2√3","x=-3±2sqrt(3)","-3+2√3, -3-2√3"],"no":["x=3±2√3","x=−3±√3","x=−3±√12"]}
{"id":"y10-1xovbwj","unit":5,"s":"B","tag":"Advanced","q":"Solve x² − 5x + 2 = 0 using the quadratic formula. Give exact answers.","a":"x=(5±√17)/2","alts":["(5±√17)/2","x=(5+√17)/2 or x=(5−√17)/2","(5+√17)/2 or (5−√17)/2","5/2±√17/2"],"h":"a = 1, b = −5, c = 2. Δ = 25 − 8 = 17. x = (5 ± √17)/2. The whole of −b ± √Δ is divided by 2a.","ok":["x=(5±√17)/2","(5-√17)/2 or (5+√17)/2","5/2±√17/2"],"no":["x=5±√17/2","x=(−5±√17)/2","x=(5±√33)/2"]}
{"id":"y10-0kjm47v","unit":5,"s":"B","tag":"Advanced","q":"Solve 2x² + 3x − 4 = 0 using the quadratic formula. Give exact answers.","a":"x=(−3±√41)/4","alts":["(−3±√41)/4","x=(−3+√41)/4 or x=(−3−√41)/4","(−3+√41)/4 or (−3−√41)/4","−3/4±√41/4"],"h":"a = 2, b = 3, c = −4. Δ = 9 − 4 × 2 × (−4) = 9 + 32 = 41. x = (−3 ± √41)/4. The denominator is 2a = 4, not 2.","ok":["x=(−3±√41)/4","(-3±sqrt(41))/4","−3/4±√41/4"],"no":["x=(−3±√41)/2","x=(3±√41)/4","x=(−3±√23)/4"]}
{"id":"y10-1q0wdcf","unit":5,"s":"B","tag":"Advanced","q":"Solve x² − 6x + 4 = 0. Give the answers correct to 2 decimal places.","a":"x=5.24 or x=0.76","alts":["5.24 or 0.76","x=0.76 or x=5.24"],"h":"Δ = 36 − 16 = 20. x = (6 ± √20)/2 = 3 ± √5. 3 + 2.236… = 5.236… ≈ 5.24 and 3 − 2.236… = 0.763… ≈ 0.76.","ok":["x=5.24 or x=0.76","0.76, 5.24"],"no":["x=5.2 or x=0.8","x=5.236 or x=0.764","x=5.24"]}
{"id":"y10-1aq09pa","unit":5,"s":"B","tag":"Advanced","q":"How many solutions does 3x² − 2x + 5 = 0 have?","a":"0","alts":["none","no solutions","0 solutions","no solution","no real solutions"],"h":"Δ = (−2)² − 4 × 3 × 5 = 4 − 60 = −56. Δ < 0, so there is no solution.","ok":["0","None"],"no":["2","1"]}
{"id":"y10-0hbwz74","unit":5,"s":"B","tag":"Advanced","q":"Solve x + 18/x = 11.","a":"x=2 or x=9","alts":["2 or 9","x=9 or x=2"],"h":"Multiply both sides by x: x² + 18 = 11x, so x² − 11x + 18 = 0. (x − 2)(x − 9) = 0, so x = 2 or x = 9. Neither makes x = 0.","ok":["x=2 or x=9","2, 9"],"no":["x=−2 or x=−9","x=2"]}
{"id":"y10-03slkua","unit":5,"s":"B","tag":"Advanced","q":"Solve x(x + 3) = 2(x + 15).","a":"x=5 or x=−6","alts":["5 or −6","x=−6 or x=5"],"h":"Expand: x² + 3x = 2x + 30. Move all terms to the left: x² + x − 30 = 0. (x + 6)(x − 5) = 0, so x = 5 or x = −6.","ok":["x=5 or x=−6","-6, 5"],"no":["x=−5 or x=6","x=0 or x=−3"]}
{"id":"y10-0a1koj6","unit":5,"s":"C","tag":"Advanced","q":"A rectangle is w cm wide and (2w + 3) cm long. Its area is 65 cm². Find w.","a":"5","alts":["5 cm","w=5"],"h":"Width w, length 2w + 3. w(2w + 3) = 65, so 2w² + 3w − 65 = 0. a × c = −130: use 13 and −10. (2w + 13)(w − 5) = 0. A width cannot be negative, so w = 5 cm (length 13 cm).","ok":["5"],"no":["13","−6.5","6.5"]}
{"id":"y10-0lukss0","unit":5,"s":"C","tag":"Advanced","q":"A ball is thrown upwards. Its height after t seconds is h = 35t − 5t² metres. At what two times is it 50 m high?","a":"t=2 or t=5","alts":["2 or 5","t=5 or t=2","2, 5","2 and 5"],"h":"35t − 5t² = 50, so 5t² − 35t + 50 = 0. Divide by 5: t² − 7t + 10 = 0, so (t − 2)(t − 5) = 0. It passes 50 m going up (t = 2) and coming down (t = 5).","ok":["t=2 or t=5","t = 2 or t = 5"],"no":["t=2","t=−2 or t=−5"]}
{"id":"y10-0hk8owy","unit":5,"s":"C","tag":"Advanced","q":"Two consecutive odd numbers are both positive. Their product is 255. Find the smaller number.","a":"15","alts":[],"h":"Let the numbers be n and n + 2. n(n + 2) = 255, so n² + 2n − 255 = 0 and (n + 17)(n − 15) = 0. n is positive, so n = 15 (and 15 × 17 = 255).","ok":["15"],"no":["17","−17"]}
{"id":"y10-0weaay5","unit":5,"s":"C","tag":"Advanced","q":"A swimming pool is 10 m long and 6 m wide. A path of the same width x m goes all the way around it. The path has an area of 80 m². Find x.","a":"2","alts":["2 m","x=2"],"h":"Pool and path: (10 + 2x)(6 + 2x). Path = (10 + 2x)(6 + 2x) − 60 = 4x² + 32x. 4x² + 32x = 80, so x² + 8x − 20 = 0 and (x + 10)(x − 2) = 0. x = 2 m.","ok":["2"],"no":["10","4"]}
{"id":"y10-02lxgl1","unit":5,"s":"C","tag":"Advanced","q":"The two shorter sides of a right-angled triangle differ by 7 cm. The hypotenuse is 17 cm. Find the length of the shortest side.","a":"8","alts":["8 cm"],"h":"Sides x and x + 7. Pythagoras: x² + (x + 7)² = 17². 2x² + 14x + 49 = 289, so x² + 7x − 120 = 0 and (x + 15)(x − 8) = 0. x = 8 cm (the sides are 8, 15, 17).","ok":["8"],"no":["15","−15"]}
{"id":"y10-1oow3lk","unit":5,"s":"C","tag":"Advanced","q":"A rectangle is 4 cm longer than it is wide. Its area is 20 cm². Find its width in exact (surd) form.","a":"2√6−2","alts":["−2+2√6","2√6-2","-2+2√6","2√6 − 2","2√6−2 cm"],"h":"w(w + 4) = 20, so w² + 4w = 20. Complete the square: (w + 2)² = 24, so w + 2 = ±2√6. The width is positive: w = −2 + 2√6 cm (about 2.90 cm).","ok":["2√6−2"],"no":["−2−2√6","2√6","2.9"]}
{"id":"y10-0ww5b81","unit":5,"s":"C","tag":"Advanced","q":"A cyclist rides 60 km. Riding 5 km/h faster would take 1 hour less. Find the usual speed.","a":"15","alts":["15 km/h"],"h":"Usual speed v. Time = distance ÷ speed: 60/v − 60/(v + 5) = 1. Multiply by v(v + 5): 60(v + 5) − 60v = v(v + 5), so v² + 5v − 300 = 0 and (v + 20)(v − 15) = 0. v = 15 km/h.","ok":["15"],"no":["20","−20","12"]}
{"id":"y10-1pf75or","unit":5,"s":"D","tag":"Advanced","q":"For what value of k does kx² + 6x + 3 = 0 have exactly one solution?","a":"3","alts":["k=3"],"h":"One solution when Δ = 0: 6² − 4 × k × 3 = 0, so 36 − 12k = 0 and k = 3. (Check: 3x² + 6x + 3 = 3(x + 1)², so x = −1.)","ok":["3"],"no":["k=−3","12","9"]}
{"id":"y10-0xqhix2","unit":5,"s":"D","tag":"Advanced","q":"The two solutions of x² − 10x + k = 0 differ by 6. Find k.","a":"16","alts":["k=16"],"h":"The solutions are the same distance from their average. Their sum is 10, so the average is 5 and the solutions are 5 − 3 = 2 and 5 + 3 = 8. k = 2 × 8 = 16. Check: x² − 10x + 16 = (x − 2)(x − 8).","ok":["16"],"no":["24","9"]}
{"id":"y10-11xsqos","unit":5,"s":"D","tag":"Advanced","q":"Solve x⁴ − 10x² + 9 = 0.","a":"x=±1 or x=±3","alts":["±1 or ±3","x=±3 or x=±1","x=1 or x=−1 or x=3 or x=−3","1, −1, 3, −3"],"h":"Treat it as a quadratic in x²: (x² − 1)(x² − 9) = 0. So x² = 1 or x² = 9, which gives four solutions: x = ±1 or x = ±3.","ok":["x=±1 or x=±3","-3, -1, 1, 3"],"no":["x=1 or x=9","x=±1","x=1 or x=3"]}
{"id":"y10-0m3ng52","unit":5,"s":"D","tag":"Advanced","q":"Solve (2x − 1)/(x + 1) = x − 1.","a":"x=0 or x=2","alts":["0 or 2","x=2 or x=0"],"h":"Multiply both sides by (x + 1): 2x − 1 = (x − 1)(x + 1) = x² − 1. So x² − 2x = 0, x(x − 2) = 0, and x = 0 or x = 2. Neither makes x + 1 = 0.","ok":["x=0 or x=2","0, 2"],"no":["x=2","x=1 or x=−1"]}
{"id":"y10-0cegcm8","unit":5,"s":"D","tag":"Advanced","q":"The solutions of x² + bx + c = 0 are x = 3 + √2 and x = 3 − √2. Find b and c.","a":"b=−6, c=7","alts":["b=-6, c=7","c=7, b=−6","b = −6, c = 7"],"h":"x² + bx + c = (x − 3 − √2)(x − 3 + √2) = (x − 3)² − 2 = x² − 6x + 7. So b = −6 and c = 7.","ok":["b=−6, c=7"],"no":["b=6, c=7","b=−6, c=11"]}
{"id":"y10-0vykett","unit":5,"s":"D","tag":"Advanced","q":"A positive number is 3 less than its square. Find the number in exact form.","a":"(1+√13)/2","alts":["(1 + √13)/2","1/2+√13/2"],"h":"x² − 3 = x, so x² − x − 3 = 0. Δ = 1 + 12 = 13 and x = (1 ± √13)/2. Only (1 + √13)/2 is positive (about 2.30).","ok":["(1+√13)/2","(1+sqrt(13))/2"],"no":["(1−√13)/2","(1±√13)/2","2.30"]}
{"id":"y10-12sk3ff","unit":7,"s":"A","tag":"Core","q":"Write down the vertex of y = (x + 4)² − 7.","a":"(−4,−7)","alts":["(−4, −7)","−4, −7","(-4,-7)"],"h":"y = (x − h)² + k has vertex (h, k). Here (x + 4) = (x − (−4)), so h = −4 and k = −7.","ok":["(−4,−7)","(-4, -7)"],"no":["(4,−7)","(−4,7)","(4,7)"]}
{"id":"y10-1p9nvvt","unit":7,"s":"A","tag":"Core","q":"Write down the equation of the axis of symmetry of y = 3(x − 5)² + 1.","a":"x=5","alts":["x = 5"],"h":"The axis of symmetry passes through the vertex (5, 1). It is the vertical line x = 5.","ok":["x=5","5"],"no":["x=−5","x=1","y=5"]}
{"id":"y10-12sqa78","unit":7,"s":"A","tag":"Core","q":"Find the y-intercept of y = 2(x − 3)² − 11.","a":"7","alts":["y=7","(0,7)","(0, 7)"],"h":"Put x = 0: y = 2 × (−3)² − 11 = 2 × 9 − 11 = 7.","ok":["7"],"no":["−11","−5","25"]}
{"id":"y10-1mb33nd","unit":7,"s":"A","tag":"Core","q":"Does the parabola y = 4 − 3x² have a maximum or a minimum turning point?","a":"maximum","alts":[],"h":"The coefficient of x² is −3, which is negative, so the parabola is upside down. Its turning point is a maximum, at (0, 4).","kind":"word","accept":["max","a maximum","maximum turning point","a maximum turning point"],"ok":["maximum","Maximum","max"],"no":["minimum","min"]}
{"id":"y10-1rqqidq","unit":7,"s":"A","tag":"Core","q":"The graph of y = x² is translated 6 units to the right and 2 units down. Write the equation of the new graph.","a":"y=(x−6)²−2","alts":["y=(x-6)^2-2","y = (x − 6)² − 2"],"h":"Right 6: replace x with (x − 6). Down 2: subtract 2. y = (x − 6)² − 2.","ok":["y=(x−6)²−2","y=(x-6)²-2"],"no":["y=(x+6)²−2","y=(x−2)²+6","y=(x−6)²+2"]}
{"id":"y10-12hlmoy","unit":7,"s":"A","tag":"Core","q":"The graph of y = x² is reflected in the x-axis and then translated 3 units up. Write the equation of the new graph.","a":"y=−x²+3","alts":["y=3−x²","y=-x^2+3","y=3-x^2","y = 3 − x²"],"h":"Reflecting in the x-axis gives y = −x². Then up 3 gives y = −x² + 3.","ok":["y=−x²+3","y=-x²+3"],"no":["y=x²+3","y=−x²−3","y=−(x+3)²"]}
{"id":"y10-0qxl0m1","unit":7,"s":"A","tag":"Core","q":"Find the x-intercepts of y = (x − 2)(x + 6).","a":"x=2 or x=−6","alts":["2 or −6","x=−6 or x=2","2, −6","2 and −6"],"h":"The x-intercepts are where y = 0: x − 2 = 0 or x + 6 = 0, so x = 2 or x = −6.","ok":["x=2 or x=−6","-6, 2"],"no":["x=−2 or x=6","−12"]}
{"id":"y10-18m2j2c","unit":7,"s":"A","tag":"Advanced","q":"Use x = −b/(2a) to find the axis of symmetry of y = x² − 8x + 3.","a":"x=4","alts":["x = 4"],"h":"a = 1 and b = −8. x = −(−8)/(2 × 1) = 8/2 = 4. The axis of symmetry is x = 4.","ok":["x=4","4"],"no":["x=−4","x=8"]}
{"id":"y10-0rsqulo","unit":7,"s":"A","tag":"Advanced","q":"How many x-intercepts does the parabola y = x² + 4x + 7 have?","a":"0","alts":["none","no x-intercepts","0 x-intercepts","zero"],"h":"Δ = 4² − 4 × 1 × 7 = 16 − 28 = −12. Δ < 0, so the parabola does not meet the x-axis.","ok":["0","None"],"no":["2","1"]}
{"id":"y10-0l25jwo","unit":7,"s":"A","tag":"Advanced","q":"Use the graph of y = x² − 2x − 3 to solve x² − 2x − 3 < 0.","a":"−1<x<3","alts":["-1<x<3","3>x>−1","x>−1 and x<3","−1 < x < 3"],"h":"The curve crosses the x-axis at x = −1 and x = 3. It is below the x-axis (y < 0) between them, so −1 < x < 3.","fig":{"t":"grid","need":"R","read":true,"curves":[{"eq":"y=x^2-2x-3"}],"x":[-2,4],"y":[-5,5]},"ok":["−1<x<3","x > -1 and x < 3"],"no":["x<−1 or x>3","−1≤x≤3","x<3"]}
{"id":"y10-0uybdbw","unit":7,"s":"B","tag":"Advanced","q":"Write y = x² + 6x + 1 in the form y = (x − h)² + k.","a":"y=(x+3)²−8","alts":["y=(x+3)^2-8","y = (x + 3)² − 8"],"h":"Half of 6 is 3, and 3² = 9. y = x² + 6x + 9 − 9 + 1 = (x + 3)² − 8.","ok":["y=(x+3)²−8","(x+3)²-8"],"no":["y=(x+3)²+1","y=(x−3)²−8","y=(x+3)²−10"]}
{"id":"y10-1q1c52y","unit":7,"s":"B","tag":"Advanced","q":"Find the vertex of y = x² − 5x + 4.","a":"(5/2,−9/4)","alts":["(5/2, −9/4)","(2.5,−2.25)","(2.5, −2.25)","5/2, −9/4","2.5, −2.25"],"h":"x = −b/(2a) = 5/2. y = (5/2)² − 5 × 5/2 + 4 = 25/4 − 50/4 + 16/4 = −9/4. The vertex is (5/2, −9/4).","ok":["(5/2,−9/4)","(2.5, -2.25)","(5/2,-9/4)"],"no":["(−5/2,−9/4)","(5/2,9/4)","(1,4)"]}
{"id":"y10-0wb6oz1","unit":7,"s":"B","tag":"Advanced","q":"Find the vertex of y = −x² + 4x + 5.","a":"(2,9)","alts":["(2, 9)","2, 9"],"h":"x = −b/(2a) = −4/(2 × (−1)) = 2. y = −4 + 8 + 5 = 9. The vertex is (2, 9), a maximum.","ok":["(2,9)"],"no":["(−2,9)","(2,−9)","(2,1)"]}
{"id":"y10-1q72s4t","unit":7,"s":"B","tag":"Advanced","q":"Write y = 2x² − 12x + 7 in the form y = a(x − h)² + k.","a":"y=2(x−3)²−11","alts":["y=2(x-3)^2-11","y = 2(x − 3)² − 11"],"h":"Take out 2 from the x terms: y = 2(x² − 6x) + 7 = 2[(x − 3)² − 9] + 7 = 2(x − 3)² − 18 + 7 = 2(x − 3)² − 11.","ok":["y=2(x−3)²−11","y=2(x-3)²-11"],"no":["y=2(x−3)²−2","y=2(x−6)²+7","y=(x−3)²−11"]}
{"id":"y10-0xxkv3w","unit":7,"s":"B","tag":"Core","q":"Find the vertex of y = (x − 1)(x − 7).","a":"(4,−9)","alts":["(4, −9)","4, −9"],"h":"The x-intercepts are 1 and 7. The axis of symmetry is halfway: x = (1 + 7)/2 = 4. y = (4 − 1)(4 − 7) = 3 × (−3) = −9.","ok":["(4,−9)","(4, -9)"],"no":["(4,9)","(−4,−9)","(1,7)"]}
{"id":"y10-1oho8ln","unit":7,"s":"B","tag":"Advanced","q":"Find the exact x-intercepts of y = (x + 1)² − 5.","a":"x=−1±√5","alts":["−1±√5","x=−1+√5 or x=−1−√5","−1+√5 or −1−√5"],"h":"Put y = 0: (x + 1)² = 5, so x + 1 = ±√5 and x = −1 ± √5.","ok":["x=−1±√5","x=-1±sqrt(5)"],"no":["x=1±√5","x=−1±5","x=±√5−1+2"]}
{"id":"y10-1swpac1","unit":7,"s":"B","tag":"Advanced","q":"Solve x² − x − 20 ≥ 0.","a":"x≤−4 or x≥5","alts":["x≥5 or x≤−4","x<=-4 or x>=5","x>=5 or x<=-4"],"h":"x² − x − 20 = (x − 5)(x + 4), which is 0 at x = −4 and x = 5. The parabola is above the x-axis outside these values: x ≤ −4 or x ≥ 5.","ok":["x≤−4 or x≥5","x ≤ −4 or x ≥ 5"],"no":["−4≤x≤5","x<−4 or x>5","x≤−5 or x≥4"]}
{"id":"y10-04dz07m","unit":7,"s":"B","tag":"Advanced","q":"Solve x² + 3x − 28 < 0.","a":"−7<x<4","alts":["-7<x<4","4>x>−7","x>−7 and x<4"],"h":"x² + 3x − 28 = (x + 7)(x − 4), which is 0 at x = −7 and x = 4. The parabola is below the x-axis between them: −7 < x < 4.","ok":["−7<x<4","−7 < x < 4"],"no":["x<−7 or x>4","−4<x<7","−7≤x≤4"]}
{"id":"y10-0m2obte","unit":7,"s":"B","tag":"Advanced","q":"A parabola has vertex (2, −3) and passes through (4, 5). Find its equation in the form y = a(x − h)² + k.","a":"y=2(x−2)²−3","alts":["y=2(x-2)^2-3","y = 2(x − 2)² − 3"],"h":"y = a(x − 2)² − 3. Put in (4, 5): 5 = a × 2² − 3, so 4a = 8 and a = 2. y = 2(x − 2)² − 3.","ok":["y=2(x−2)²−3","y=2(x-2)²-3"],"no":["y=(x−2)²−3","y=2(x+2)²−3","y=4(x−2)²−3"]}
{"id":"y10-031bo9x","unit":7,"s":"B","tag":"Advanced","q":"A parabola has x-intercepts −1 and 5, and passes through (2, −18). Find its equation in the form y = a(x − p)(x − q).","a":"y=2(x+1)(x−5)","alts":["y=2(x−5)(x+1)","y=2(x+1)(x-5)","y=2(x-5)(x+1)"],"h":"y = a(x + 1)(x − 5). Put in (2, −18): −18 = a × 3 × (−3) = −9a, so a = 2. y = 2(x + 1)(x − 5).","ok":["y=2(x+1)(x−5)","y = 2(x + 1)(x − 5)"],"no":["y=(x+1)(x−5)","y=−2(x+1)(x−5)","y=2(x−1)(x+5)"]}
{"id":"y10-002o4dx","unit":7,"s":"C","tag":"Advanced","q":"A model rocket's height after t seconds is h = 48t − 8t² metres. Find its greatest height.","a":"72","alts":["72 m"],"h":"The vertex is at t = −b/(2a) = −48/(2 × (−8)) = 3. h = 48 × 3 − 8 × 9 = 144 − 72 = 72 m.","ok":["72"],"no":["3","144"]}
{"id":"y10-0a3ae45","unit":7,"s":"C","tag":"Advanced","q":"A farmer has 48 m of fencing to make a rectangular pen against a long wall. The wall is one side, so only three sides need fencing. Find the largest possible area of the pen.","a":"288","alts":["288 m²"],"h":"The two sides at right angles to the wall are x m, so the side parallel to the wall is 48 − 2x m. A = x(48 − 2x) = 48x − 2x². The vertex is at x = 12, so A = 12 × 24 = 288 m².","ok":["288"],"no":["144","576","12"]}
{"id":"y10-1r8jfje","unit":7,"s":"C","tag":"Advanced","q":"Two numbers differ by 10. Find the smallest possible value of their product.","a":"−25","alts":["-25"],"h":"Call the numbers x and x + 10. P = x(x + 10) = x² + 10x. The vertex is at x = −5, so P = −5 × 5 = −25 (the numbers are −5 and 5).","ok":["−25"],"no":["0","25","−5"]}
{"id":"y10-0o4ot6s","unit":7,"s":"C","tag":"Advanced","q":"A bridge cable hangs in the shape y = 0.05x² − 2x + 30, where y is its height in metres above the road and x is the distance in metres along the bridge. Find the lowest height of the cable.","a":"10","alts":["10 m"],"h":"x = −b/(2a) = 2/(2 × 0.05) = 20. y = 0.05 × 400 − 2 × 20 + 30 = 20 − 40 + 30 = 10 m.","ok":["10"],"no":["20","30"]}
{"id":"y10-0f65x6p","unit":7,"s":"C","tag":"Advanced","q":"A shop's daily profit is P = −2x² + 120x − 1000 dollars when it sells x caps. Find the greatest daily profit.","a":"800","alts":["$800"],"h":"x = −b/(2a) = −120/(2 × (−2)) = 30. P = −2 × 900 + 120 × 30 − 1000 = −1800 + 3600 − 1000 = 800 dollars.","ok":["800"],"no":["30","1800"]}
{"id":"y10-1n5xwec","unit":7,"s":"C","tag":"Advanced","q":"A ball's height after t seconds is h = 30t − 5t² metres. For how many seconds is the ball at least 25 m high?","a":"4","alts":["4 s","4 seconds"],"h":"30t − 5t² ≥ 25, so 5t² − 30t + 25 ≤ 0 and t² − 6t + 5 ≤ 0. (t − 1)(t − 5) ≤ 0 gives 1 ≤ t ≤ 5. That is 5 − 1 = 4 seconds.","ok":["4"],"no":["5","1","6"]}
{"id":"y10-1swk3a5","unit":7,"s":"C","tag":"Advanced","q":"A garden bed is a rectangle (x + 6) m long and (10 − x) m wide. Find its largest possible area.","a":"64","alts":["64 m²"],"h":"A = (x + 6)(10 − x) = −x² + 4x + 60. The x-intercepts are −6 and 10, so the vertex is at x = 2. A = 8 × 8 = 64 m².","ok":["64"],"no":["60","2","16"]}
{"id":"y10-0pcfz74","unit":7,"s":"D","tag":"Advanced","q":"For what values of c does y = x² + 6x + c have no x-intercepts?","a":"c>9","alts":["9<c"],"h":"No x-intercepts when Δ < 0: 6² − 4c < 0, so 36 < 4c and c > 9.","ok":["c>9","c > 9"],"no":["c<9","c≥9","c>36"]}
{"id":"y10-1v4x8ct","unit":7,"s":"D","tag":"Advanced","q":"Solve 2x² ≤ x + 6.","a":"−3/2≤x≤2","alts":["-3/2≤x≤2","−1.5≤x≤2","-1.5<=x<=2","-3/2<=x<=2","2≥x≥−3/2","x≥−3/2 and x≤2"],"h":"2x² − x − 6 ≤ 0. (2x + 3)(x − 2) ≤ 0, which is 0 at x = −3/2 and x = 2. The parabola is below or on the x-axis between them: −3/2 ≤ x ≤ 2.","ok":["−3/2≤x≤2","−3/2 ≤ x ≤ 2"],"no":["x≤−3/2 or x≥2","−3/2<x<2","−2≤x≤3/2"]}
{"id":"y10-10ke171","unit":7,"s":"D","tag":"Advanced","q":"The parabola y = ax² + bx + c has vertex (1, 4) and y-intercept 2. Find a, b and c.","a":"a=−2, b=4, c=2","alts":["a=-2, b=4, c=2","a = −2, b = 4, c = 2"],"h":"y = a(x − 1)² + 4. At x = 0: a + 4 = 2, so a = −2. y = −2(x − 1)² + 4 = −2x² + 4x + 2. So a = −2, b = 4, c = 2.","ok":["a=−2, b=4, c=2"],"no":["a=2, b=−4, c=2","a=−2, b=−4, c=2"]}
{"id":"y10-0xp3dn7","unit":7,"s":"D","tag":"Advanced","q":"The parabola y = x² + bx + 5 has its axis of symmetry at x = 3. Find the minimum value of y.","a":"−4","alts":["-4","y=−4"],"h":"−b/2 = 3, so b = −6. y = x² − 6x + 5 = (x − 3)² − 4. The minimum value is −4, at x = 3.","ok":["−4"],"no":["3","5","−6"]}
{"id":"y10-1dp4ng0","unit":7,"s":"D","tag":"Advanced","q":"For what values of k is the graph of y = x² + kx + 4 above the x-axis for every value of x?","a":"−4<k<4","alts":["-4<k<4","4>k>−4","k>−4 and k<4"],"h":"The graph is always above the x-axis when it has no x-intercepts, so Δ < 0: k² − 16 < 0, which gives −4 < k < 4.","ok":["−4<k<4","−4 < k < 4","-4 < k < 4"],"no":["k<−4 or k>4","−4≤k≤4","k<4"]}
{"id":"y10-1g43993","unit":7,"s":"D","tag":"Advanced","q":"Solve x² − 4x − 1 < 0. Give the end points in exact form.","a":"2−√5<x<2+√5","alts":["2-√5<x<2+√5","2+√5>x>2−√5","2-sqrt(5)<x<2+sqrt(5)"],"h":"x² − 4x − 1 = 0 when (x − 2)² = 5, so x = 2 ± √5. The parabola is below the x-axis between these: 2 − √5 < x < 2 + √5.","ok":["2−√5<x<2+√5","2 − √5 < x < 2 + √5"],"no":["x<2−√5 or x>2+√5","−2−√5<x<−2+√5","2−√5≤x≤2+√5"]}
{"id":"y10-11drkdb","unit":6,"s":"A","tag":"Advanced","q":"Find the volume of a square pyramid with base side 6 cm and height 10 cm.","a":"120","alts":["120 cm³"],"h":"V = ⅓ × base area × height = ⅓ × 36 × 10 = 120 cm³.","fig":{"t":"solid","kind":"pyramid","need":"H","w":{"l":"6 cm","v":6},"d":{"l":"6 cm","v":6},"h":{"l":"10 cm","v":10}},"ok":[],"no":["360","60"]}
{"id":"y10-1lps249","unit":6,"s":"A","tag":"Core","q":"Find the volume of a cylinder with radius 4 cm and height 7 cm, in terms of π.","a":"112π","alts":["112π cm³"],"h":"V = πr²h = π × 16 × 7 = 112π cm³.","fig":{"t":"solid","kind":"cyl","need":"H","r":{"l":"4 cm","v":4},"h":{"l":"7 cm","v":7}},"ok":[],"no":["56π","28π"]}
{"id":"y10-1yjszzy","unit":6,"s":"A","tag":"Core","q":"Find the volume of a cone with radius 6 cm and height 5 cm, in terms of π.","a":"60π","alts":["60π cm³"],"h":"V = ⅓πr²h = ⅓ × π × 36 × 5 = 60π cm³.","fig":{"t":"solid","kind":"cone","need":"H","r":{"l":"6 cm","v":6},"h":{"l":"5 cm","v":5}},"ok":[],"no":["180π","20π"]}
{"id":"y10-00s4jcc","unit":6,"s":"A","tag":"Core","q":"Find the surface area of a sphere with radius 5 cm, in terms of π.","a":"100π","alts":["100π cm²"],"h":"S = 4πr² = 4 × π × 25 = 100π cm².","fig":{"t":"solid","kind":"sphere","need":"H","r":{"l":"5 cm","v":5}},"ok":[],"no":["25π","500π/3"]}
{"id":"y10-1rra75d","unit":6,"s":"A","tag":"Core","q":"Find the curved surface area of a cone with radius 4 cm and slant height 9 cm, in terms of π.","a":"36π","alts":["36π cm²"],"h":"Curved surface area = πrs = π × 4 × 9 = 36π cm². s is the slant height, not the height.","fig":{"t":"solid","kind":"cone","need":"H","r":{"l":"4 cm","v":4},"s":{"l":"9 cm","v":9},"shade":"curved"},"ok":[],"no":["52π","16π"]}
{"id":"y10-0hm0jo3","unit":6,"s":"A","tag":"Core","q":"A prism has a trapezium as its cross-section. The parallel sides are 4 cm and 10 cm, and the distance between them is 5 cm. The prism is 12 cm long. Find its volume.","a":"420","alts":["420 cm³"],"h":"Area of the trapezium = ½ × (4 + 10) × 5 = 35 cm². V = 35 × 12 = 420 cm³.","ok":[],"no":["840","2400"]}
{"id":"y10-02sqv4x","unit":6,"s":"A","tag":"Core","q":"A prism has a cross-section of area 18 cm² and a length of 15 cm. Find its volume.","a":"270","alts":["270 cm³"],"h":"V = area of cross-section × length = 18 × 15 = 270 cm³.","ok":[],"no":["33","90"]}
{"id":"y10-0cdjp0k","unit":6,"s":"A","tag":"Core","q":"Find the volume of a solid hemisphere with radius 3 cm, in terms of π.","a":"18π","alts":["18π cm³"],"h":"A hemisphere is half a sphere: V = ½ × 4/3 × π × 3³ = ⅔ × π × 27 = 18π cm³.","ok":[],"no":["36π","27π"]}
{"id":"y10-12ntmqg","unit":6,"s":"A","tag":"Advanced","q":"Every length of a solid is multiplied by 5. By what factor is its volume multiplied?","a":"125","alts":["125 times"],"h":"Volume is multiplied by k³ = 5³ = 125.","ok":[],"no":["25","5","15"]}
{"id":"y10-1hjbxlg","unit":6,"s":"A","tag":"Core","q":"A closed metal can is a cylinder with radius 3 cm and height 5 cm. Find the area of metal needed to make it (base, top and side), in terms of π.","a":"48π","alts":["48π cm²"],"h":"S = 2πr² + 2πrh = 2π × 9 + 2π × 3 × 5 = 18π + 30π = 48π cm².","fig":{"t":"solid","kind":"cyl","need":"H","r":{"l":"3 cm","v":3},"h":{"l":"5 cm","v":5}},"ok":[],"no":["30π","39π"]}
{"id":"y10-0xf0mbq","unit":6,"s":"B","tag":"Advanced","q":"A square pyramid has base side 16 cm and height 6 cm. Find its total surface area, including the base.","a":"576","alts":["576 cm²"],"h":"Height of each triangular face: √(8² + 6²) = √100 = 10 cm. Four faces: 4 × ½ × 16 × 10 = 320. Base: 16² = 256. Total = 576 cm².","fig":{"t":"solid","kind":"pyramid","need":"H","w":{"l":"16 cm","v":16},"d":{"l":"16 cm","v":16},"h":{"l":"6 cm","v":6}},"ok":[],"no":["448","320","512"]}
{"id":"y10-0mid62o","unit":6,"s":"B","tag":"Core","q":"Find the total surface area of a solid cone with base radius 7 cm and perpendicular height 24 cm. Give the answer in terms of π.","a":"224π","alts":["224π cm²"],"h":"Slant height s = √(7² + 24²) = √625 = 25 cm. S = πr² + πrs = 49π + 175π = 224π cm². Use s, not the height, in πrs.","fig":{"t":"solid","kind":"cone","need":"H","r":{"l":"7 cm","v":7},"h":{"l":"24 cm","v":24}},"ok":[],"no":["217π","168π","175π"]}
{"id":"y10-0z6fqee","unit":6,"s":"B","tag":"Core","q":"A cone has radius 9 cm and slant height 15 cm. Find its volume, in terms of π.","a":"324π","alts":["324π cm³"],"h":"Height h = √(15² − 9²) = √144 = 12 cm. V = ⅓ × π × 81 × 12 = 324π cm³.","fig":{"t":"solid","kind":"cone","need":"H","r":{"l":"9 cm","v":9},"s":{"l":"15 cm","v":15}},"ok":[],"no":["405π","135π"]}
{"id":"y10-1v09meq","unit":6,"s":"B","tag":"Core","q":"A sphere has surface area 144π cm². Find its volume, in terms of π.","a":"288π","alts":["288π cm³"],"h":"4πr² = 144π, so r² = 36 and r = 6. V = 4/3 × π × 6³ = 288π cm³.","ok":[],"no":["144π","36π"]}
{"id":"y10-0whu5mj","unit":6,"s":"B","tag":"Core","q":"A cylindrical can has radius 4 cm and height 10 cm. How many millilitres does it hold, to the nearest mL? (1 cm³ = 1 mL)","a":"503","alts":["503 mL"],"h":"V = π × 4² × 10 = 160π ≈ 502.65 cm³. That is 503 mL to the nearest mL.","fig":{"t":"solid","kind":"cyl","need":"H","r":{"l":"4 cm","v":4},"h":{"l":"10 cm","v":10}},"ok":[],"no":["502","251"]}
{"id":"y10-1uwxgdx","unit":6,"s":"B","tag":"Core","q":"A solid hemisphere has radius 6 cm. Find its total surface area (the curved part and the flat face), in terms of π.","a":"108π","alts":["108π cm²"],"h":"Curved part = ½ × 4πr² = 72π. Flat face = πr² = 36π. Total = 108π cm².","ok":[],"no":["72π","144π"]}
{"id":"y10-12vcr4p","unit":6,"s":"B","tag":"Advanced","q":"A pyramid has a rectangular base 8 cm by 6 cm and a height of 9 cm. Find its volume.","a":"144","alts":["144 cm³"],"h":"V = ⅓ × (8 × 6) × 9 = ⅓ × 48 × 9 = 144 cm³.","fig":{"t":"solid","kind":"pyramid","need":"H","w":{"l":"8 cm","v":8},"d":{"l":"6 cm","v":6},"h":{"l":"9 cm","v":9}},"ok":[],"no":["432","72"]}
{"id":"y10-1i3ceps","unit":6,"s":"B","tag":"Core","q":"A solid is a cylinder with radius 3 cm and height 10 cm, with a cone of radius 3 cm and height 4 cm on top. Find its volume, in terms of π.","a":"102π","alts":["102π cm³"],"h":"Cylinder: π × 9 × 10 = 90π. Cone: ⅓ × π × 9 × 4 = 12π. Total = 102π cm³.","ok":[],"no":["126π","90π"]}
{"id":"y10-0noo3rq","unit":6,"s":"B","tag":"Advanced","q":"Two similar cones have heights 6 cm and 9 cm. The smaller cone has surface area 80 cm². Find the surface area of the larger cone.","a":"180","alts":["180 cm²"],"h":"Scale factor k = 9/6 = 1.5. Areas are multiplied by k² = 2.25. 80 × 2.25 = 180 cm².","ok":[],"no":["120","270"]}
{"id":"y10-0huak6z","unit":6,"s":"B","tag":"Advanced","q":"A square pyramid has base side 9 cm and volume 216 cm³. Find its height.","a":"8","alts":["8 cm","h=8"],"h":"⅓ × 81 × h = 216, so 27h = 216 and h = 8 cm.","fig":{"t":"solid","kind":"pyramid","need":"H","w":{"l":"9 cm","v":9},"d":{"l":"9 cm","v":9},"h":{"l":"h"}},"ok":[],"no":["24","2.67"]}
{"id":"y10-0l4783g","unit":6,"s":"C","tag":"Core","q":"A water tank is a cylinder with diameter 2.4 m and height 1.8 m. How many litres does it hold, to the nearest litre? (1 m³ = 1000 L)","a":"8143","alts":["8143 L","8 143"],"h":"r = 1.2 m. V = π × 1.2² × 1.8 ≈ 8.1430 m³ = 8143 L.","ok":[],"no":["32572","8144"]}
{"id":"y10-0yyssxo","unit":6,"s":"C","tag":"Core","q":"An ice-cream cone is a cone with radius 3 cm and height 10 cm, filled with ice cream and topped with a hemisphere of ice cream of radius 3 cm. Find the total volume of ice cream, correct to 1 decimal place.","a":"150.8","alts":["150.8 cm³"],"h":"Cone: ⅓ × π × 9 × 10 = 30π. Hemisphere: ⅔ × π × 27 = 18π. Total = 48π ≈ 150.8 cm³.","ok":[],"no":["207.3","150.7"]}
{"id":"y10-1xgb1hl","unit":6,"s":"C","tag":"Advanced","q":"A tent is a square pyramid with base side 3 m and height 2 m. Find the area of canvas needed for the four sloping faces (there is no floor).","a":"15","alts":["15 m²"],"h":"Height of each face: √(1.5² + 2²) = √6.25 = 2.5 m. Area = 4 × ½ × 3 × 2.5 = 15 m².","fig":{"t":"solid","kind":"pyramid","need":"H","w":{"l":"3 m","v":3},"d":{"l":"3 m","v":3},"h":{"l":"2 m","v":2}},"ok":[],"no":["12","24"]}
{"id":"y10-0aucccp","unit":6,"s":"C","tag":"Core","q":"A metal sphere of radius 6 cm is melted down and made into small cones, each with radius 3 cm and height 4 cm. How many cones can be made?","a":"24","alts":["24 cones"],"h":"Sphere: 4/3 × π × 216 = 288π. Each cone: ⅓ × π × 9 × 4 = 12π. 288π ÷ 12π = 24.","ok":[],"no":["8","72"]}
{"id":"y10-0ncld7i","unit":6,"s":"C","tag":"Advanced","q":"A model of a building is made to a scale of 1 : 50. The model has a volume of 1200 cm³. Find the volume of the real building in m³.","a":"150","alts":["150 m³"],"h":"Volume is multiplied by 50³ = 125 000. 1200 × 125 000 = 150 000 000 cm³ = 150 m³ (1 m³ = 1 000 000 cm³).","ok":[],"no":["60000","3"]}
{"id":"y10-1dxshoo","unit":6,"s":"C","tag":"Core","q":"A closed cylindrical tank has radius 2 m and height 3 m. The curved side and the top are painted, but not the base. One litre of paint covers 8 m². How many 1-litre tins of paint must be bought?","a":"7","alts":["7 tins"],"h":"Area = 2πrh + πr² = 12π + 4π = 16π ≈ 50.3 m². 50.3 ÷ 8 ≈ 6.3 litres, so 7 tins must be bought.","ok":[],"no":["6","6.3"]}
{"id":"y10-0z65x65","unit":6,"s":"C","tag":"Core","q":"A grain silo is a cylinder with radius 3 m and height 8 m, with a cone-shaped roof of radius 3 m and height 2 m. Find the volume of the silo, to the nearest m³.","a":"245","alts":["245 m³"],"h":"Cylinder: π × 9 × 8 = 72π. Cone: ⅓ × π × 9 × 2 = 6π. Total = 78π ≈ 245.04 m³, so 245 m³.","ok":[],"no":["283","244"]}
{"id":"y10-0vos722","unit":6,"s":"D","tag":"Advanced","q":"A cone has radius 6 cm and height 12 cm. The top is cut off by a cut parallel to the base, halfway up. Find the volume of the part that is left (a frustum), in terms of π.","a":"126π","alts":["126π cm³"],"h":"Whole cone: ⅓ × π × 36 × 12 = 144π. The small top cone has half the lengths, so ⅛ of the volume: 18π. Left: 144π − 18π = 126π cm³.","ok":[],"no":["72π","108π"]}
{"id":"y10-0il4xy6","unit":6,"s":"D","tag":"Advanced","q":"A sphere fits exactly inside a cylinder: it touches the top, the base and the curved side. Find the ratio of the volume of the sphere to the volume of the cylinder, in simplest form.","a":"2:3","alts":["2 : 3","2/3"],"h":"If the radius is r, the cylinder's height is 2r. Sphere: 4/3 πr³. Cylinder: πr² × 2r = 2πr³. Ratio = (4/3) : 2 = 2 : 3.","ok":[],"no":["3:2","4:3","1:2"]}
{"id":"y10-0wp9uja","unit":6,"s":"D","tag":"Advanced","q":"A square pyramid has all 8 edges 10 cm long. Find its height, as an exact value.","a":"5√2","alts":["5√2 cm","√50"],"h":"Half a diagonal of the base = ½ × 10√2 = 5√2. h² = 10² − (5√2)² = 100 − 50 = 50, so h = √50 = 5√2 cm.","fig":{"t":"solid","kind":"pyramid","need":"H","w":{"l":"10 cm","v":10},"d":{"l":"10 cm","v":10},"h":{"l":"h"},"edge":{"l":"10 cm","v":10}},"ok":[],"no":["5√3","10√2","5"]}
{"id":"y10-16evc6p","unit":6,"s":"D","tag":"Advanced","q":"Two similar solids have surface areas 50 cm² and 200 cm². The smaller solid has volume 30 cm³. Find the volume of the larger solid.","a":"240","alts":["240 cm³"],"h":"Area factor k² = 200 ÷ 50 = 4, so k = 2. Volume factor k³ = 8. 30 × 8 = 240 cm³.","ok":[],"no":["120","480"]}
{"id":"y10-02mnmmi","unit":6,"s":"D","tag":"Advanced","q":"The radius of a cone is doubled and its height is halved. By what factor is its volume multiplied?","a":"2","alts":["2 times"],"h":"V = ⅓πr²h. New volume = ⅓π(2r)²(h/2) = ⅓π × 4r² × h/2 = 2 × ⅓πr²h. The factor is 2.","ok":[],"no":["1","4"]}
{"id":"y10-1n7bqun","unit":6,"s":"D","tag":"Core","q":"A cylinder and a cone have the same radius and the same volume. The cylinder is 5 cm tall. How tall is the cone?","a":"15","alts":["15 cm"],"h":"πr² × 5 = ⅓πr² × h, so 5 = h/3 and h = 15 cm.","ok":[],"no":["5/3","1.67","10"]}
{"id":"y10-01t7yhb","unit":8,"s":"A","tag":"Core","q":"Each exterior angle of a regular polygon is 40°. How many sides does the polygon have?","a":"9","alts":["9 sides"],"h":"The exterior angles add to 360°. 360 ÷ 40 = 9 sides.","ok":[],"no":["8","140"]}
{"id":"y10-1bclso8","unit":8,"s":"A","tag":"Core","q":"In △ABC, ∠A = 52° and the exterior angle at C is 118°. Find ∠B.","a":"66°","alts":["66"],"h":"An exterior angle equals the sum of the two opposite interior angles: ∠B = 118° − 52° = 66°.","ok":[],"no":["62","10"]}
{"id":"y10-01wjpye","unit":8,"s":"A","tag":"Core","q":"An isosceles triangle has an apex angle of 38°. Find each base angle.","a":"71°","alts":["71"],"h":"The base angles are equal: (180° − 38°) ÷ 2 = 71°.","ok":[],"no":["142","38"]}
{"id":"y10-0bfd3o6","unit":8,"s":"A","tag":"Core","q":"Find the size of each interior angle of a regular decagon (10 sides).","a":"144°","alts":["144"],"h":"Angle sum = (10 − 2) × 180° = 1440°. Each angle = 1440° ÷ 10 = 144°.","ok":[],"no":["1440","36"]}
{"id":"y10-1gqu9bu","unit":8,"s":"A","tag":"Core","q":"One triangle has sides 4 cm, 6 cm and 7 cm. Another has sides 12 cm, 18 cm and 21 cm. Which similarity test shows they are similar?","a":"SSS","alts":["sss"],"h":"12/4 = 18/6 = 21/7 = 3. All three ratios of matching sides are equal, so the test is SSS.","ok":[],"no":["SAS","AAA"]}
{"id":"y10-1ee6yww","unit":8,"s":"B","tag":"Core","q":"△ABC is similar to △PQR (in that order). AB = 8 cm, AC = 14 cm and PQ = 12 cm. Find PR.","a":"21","alts":["21 cm","PR=21"],"h":"Scale factor = PQ/AB = 12/8 = 1.5. PR = 1.5 × 14 = 21 cm.","ok":[],"no":["18","9.33"]}
{"id":"y10-16kyvdj","unit":8,"s":"B","tag":"Core","q":"A 2 m pole stands upright on level ground, 3 m from a point P. From P, the top of the pole lines up with the top of a tree that is 24 m from P. How tall is the tree?","a":"16","alts":["16 m"],"h":"The two triangles are similar (AAA). h/24 = 2/3, so h = 16 m.","ok":[],"no":["36","12"]}
{"id":"y10-1v99ink","unit":8,"s":"B","tag":"Core","q":"In △ABC, P lies on AB and Q lies on AC, with PQ ∥ BC. AP = 6 cm, PB = 4 cm and PQ = 12 cm. Find BC.","a":"20","alts":["20 cm","BC=20"],"h":"△APQ is similar to △ABC (AAA). AB = 6 + 4 = 10. BC/12 = 10/6, so BC = 20 cm. Use AB, not PB.","fig":{"t":"nested","need":"H","pts":["A","B","C","P","Q"],"sides":{"AP":{"l":"6 cm","v":6},"PB":{"l":"4 cm","v":4},"PQ":{"l":"12 cm","v":12}}},"ok":[],"no":["8","7.2","18"]}
{"id":"y10-0onunu5","unit":8,"s":"B","tag":"Core","q":"In △ABC, P lies on AB and Q lies on AC. AP = 5, PB = 10, AQ = 4 and QC = 8. Is PQ parallel to BC? (Answer yes or no.)","a":"yes","alts":["Yes","yes, PQ ∥ BC"],"h":"AP/AB = 5/15 = 1/3 and AQ/AC = 4/12 = 1/3. The ratios are equal and ∠A is common, so △APQ is similar to △ABC (SAS). Matching angles are equal, so PQ ∥ BC.","kind":"word","accept":["y"],"ok":[],"no":["no"]}
{"id":"y10-0z23r14","unit":8,"s":"B","tag":"Core","q":"The diagonals of rectangle ABCD meet at O, and ∠BOC = 64°. Find ∠OBC.","a":"58°","alts":["58"],"h":"The diagonals of a rectangle are equal and bisect each other, so OB = OC. △OBC is isosceles: ∠OBC = (180° − 64°) ÷ 2 = 58°.","fig":{"t":"quad","kind":"rect","need":"H","segs":["AC","BD"],"meet":"O","angs":{"BOC":{"l":"64°","v":64}}},"ok":[],"no":["64","116","32"]}
{"id":"y10-0xwqjo1","unit":8,"s":"C","tag":"Core","q":"To find the width AB of a river, Sam stands at B, opposite a tree at A. He walks 60 m along the bank to C, then 20 m further to D. He turns 90° away from the river and walks 15 m to E, so that E, C and A are in a straight line. Find the width of the river.","a":"45","alts":["45 m"],"h":"△ABC is similar to △EDC (AAA: right angles, vertically opposite angles at C). AB/60 = 15/20, so AB = 45 m.","ok":[],"no":["5","80"]}
{"id":"y10-1st8nlt","unit":8,"s":"C","tag":"Advanced","q":"△ABC is right-angled at B. D is the point on AC with BD ⊥ AC. AD = 4 cm and DC = 9 cm. Find BD.","a":"6","alts":["6 cm","BD=6"],"h":"△ABD is similar to △BCD (AAA), so AD/BD = BD/DC. BD² = 4 × 9 = 36, so BD = 6 cm.","ok":[],"no":["6.5","36","13"]}
{"id":"y10-1svtjbp","unit":8,"s":"C","tag":"Core","q":"A straight line from the top of a tower to the ground just passes over the top of a 2.5 m pole. It meets the ground 4 m from the base of the pole and 36 m from the base of the tower. How tall is the tower?","a":"22.5","alts":["22.5 m"],"h":"Similar triangles (AAA): h/36 = 2.5/4, so h = 22.5 m.","ok":[],"no":["20","25"]}
{"id":"y10-0a40lyo","unit":8,"s":"C","tag":"Core","q":"A triangle has sides 6 cm, 8 cm and 12 cm. A similar triangle has longest side 18 cm. Find the perimeter of the larger triangle.","a":"39","alts":["39 cm"],"h":"Scale factor = 18/12 = 1.5. Perimeter = 1.5 × (6 + 8 + 12) = 1.5 × 26 = 39 cm.","ok":[],"no":["26","32"]}
{"id":"y10-15zv8id","unit":8,"s":"D","tag":"Advanced","q":"In △ABC, AB = 6 cm, AC = 9 cm and BC = 8 cm. AB is extended past B to D so that BD = 3 cm. AC is extended past C to E so that CE = 4.5 cm. Find DE.","a":"12","alts":["12 cm","DE=12"],"h":"AD = 9 and AE = 13.5. AD/AB = 9/6 = 1.5 and AE/AC = 13.5/9 = 1.5, with ∠A common, so △ADE is similar to △ABC (SAS). DE = 1.5 × 8 = 12 cm.","ok":[],"no":["4","16"]}
{"id":"y10-08sc62h","unit":8,"s":"D","tag":"Advanced","q":"ABCD is a parallelogram and E is the midpoint of AD. The intervals BE and AC meet at P. AC = 18 cm. Find AP.","a":"6","alts":["6 cm","AP=6"],"h":"△APE is similar to △CPB (AAA: alternate angles, AD ∥ BC). AE = ½BC, so AP = ½CP. Then AC = 3AP, so AP = 18 ÷ 3 = 6 cm.","ok":[],"no":["9","12"]}
{"id":"y10-0vddd45","unit":8,"s":"D","tag":"Advanced","q":"In △ABC, P lies on AB and Q lies on AC with PQ ∥ BC. AP : PB = 3 : 1 and the area of △APQ is 18 cm². Find the area of the trapezium PBCQ.","a":"14","alts":["14 cm²"],"h":"AP : AB = 3 : 4. Areas are in the ratio 9 : 16, so area of △ABC = 18 × 16/9 = 32 cm². Trapezium = 32 − 18 = 14 cm².","ok":[],"no":["32","6","24"]}
{"id":"y10-1rvezg4","unit":108,"s":"A","tag":"Extension","q":"ABCD is a kite with DA = DC and BA = BC. The diagonal DB is drawn. Which test proves △ABD ≡ △CBD?","a":"B","alts":[],"h":"BA = BC (given), DA = DC (given) and DB is common. That is three pairs of sides. So the answer is B: SSS.","mc":["SAS","SSS","AAS","RHS"],"ok":[],"no":[]}
{"id":"y10-1vtkxlq","unit":108,"s":"A","tag":"Extension","q":"ABCD is a square and E is the midpoint of DC. Which test proves △ADE ≡ △BCE?","a":"A","alts":[],"h":"AD = BC (sides of a square), ∠ADE = ∠BCE = 90° and DE = CE (E is the midpoint). The angle is between the two sides. So the answer is A: SAS.","mc":["SAS","RHS","SSS","AAS"],"ok":[],"no":[]}
{"id":"y10-0y8vudt","unit":108,"s":"A","tag":"Extension","q":"In a proof, △ABD ≡ △CBD has just been shown. The next line is ∠BAD = ∠BCD. Which reason goes with it?","a":"C","alts":[],"h":"The two angles are in matching places in the congruent triangles. So the answer is C: Matching angles of congruent triangles.","mc":["Base angles of an isosceles triangle","Alternate angles, AB ∥ DC","Matching angles of congruent triangles","Vertically opposite angles"],"ok":[],"no":[]}
{"id":"y10-0r3j8r4","unit":108,"s":"A","tag":"Extension","q":"AB and CD are two intervals that bisect each other at O. Which congruence test shows that △AOC and △BOD are congruent?","a":"D","alts":[],"h":"AO = BO, CO = DO, and ∠AOC = ∠BOD (vertically opposite). The angle is between the two sides. So the answer is D: SAS.","mc":["SSS","AAS","RHS","SAS"],"ok":[],"no":[]}
{"id":"y10-1guqqzt","unit":108,"s":"A","tag":"Extension","q":"In △PQR and △XYZ, PQ = 2XY, QR = 2YZ and PR = 2XZ. Which test proves the triangles are similar?","a":"C","alts":[],"h":"All three pairs of matching sides are in the same ratio, 2 : 1. So the answer is C: SSS.","mc":["AAA","SAS","SSS","RHS"],"ok":[],"no":[]}
{"id":"y10-0h70rtb","unit":108,"s":"B","tag":"Extension","q":"ABCD is a parallelogram and its diagonals meet at O. To prove △AOB ≡ △COD by AAS, which two angle facts are used with AB = CD?","a":"A","alts":[],"h":"Alternate angles on the parallel lines AB and DC are equal, and vertically opposite angles at O are equal. So the answer is A: ∠OAB = ∠OCD (alternate angles, AB ∥ DC) and ∠AOB = ∠COD (vertically opposite).","mc":["∠OAB = ∠OCD (alternate angles, AB ∥ DC) and ∠AOB = ∠COD (vertically opposite)","∠OAB = ∠OBA (base angles) and ∠AOB = 90°","∠OAB = ∠OCB (corresponding angles) and ∠ABO = ∠ADO","∠AOB = ∠BOC (adjacent angles) and ∠OAB = ∠ODC"],"ok":[],"no":[]}
{"id":"y10-1q966bd","unit":108,"s":"B","tag":"Extension","q":"In a parallelogram ABCD, a step says ∠ABD = ∠CDB. Which reason goes with it?","a":"B","alts":[],"h":"BD is a transversal of the parallel lines AB and DC. ∠ABD and ∠CDB are on opposite sides of it, between the lines. So the answer is B: Alternate angles, AB ∥ DC.","mc":["Corresponding angles, AD ∥ BC","Alternate angles, AB ∥ DC","Co-interior angles, AB ∥ DC","Opposite angles of a parallelogram"],"ok":[],"no":[]}
{"id":"y10-09ehep4","unit":108,"s":"B","tag":"Extension","q":"The diagonals of rhombus ABCD meet at M. △AMB ≡ △AMD (SSS), so ∠AMB = ∠AMD. These two angles add to 180°. What does this prove?","a":"C","alts":[],"h":"Two equal angles that add to 180° are each 90°, so AC ⊥ BD. So the answer is C: The diagonals are perpendicular.","mc":["The diagonals are equal","The diagonals bisect the vertex angles","The diagonals are perpendicular","ABCD is a square"],"ok":[],"no":[]}
{"id":"y10-1c2898b","unit":108,"s":"B","tag":"Extension","q":"△ABC is right-angled at B, and D is the point on AC with BD ⊥ AC. Which test proves △ABD is similar to △ACB?","a":"A","alts":[],"h":"Two pairs of equal angles are enough for the AAA test. So the answer is A: AAA: ∠A is common and ∠ADB = ∠ABC = 90°.","mc":["AAA: ∠A is common and ∠ADB = ∠ABC = 90°","SAS: AB is common","RHS: AB is a hypotenuse in both","SSS: all sides are in the same ratio"],"ok":[],"no":[]}
{"id":"y10-0myf20v","unit":108,"s":"B","tag":"Extension","q":"P, Q, R, S and T are points with T on PQ and S on PR (so ∠P is in both triangles), and ∠PTS = ∠PRQ. It is proved that △PTS is similar to △PRQ (AAA). Which statement follows?","a":"D","alts":[],"h":"Matching sides: PT goes with PR, and PS goes with PQ (they are opposite the equal angles). So PT/PR = PS/PQ, which gives PT × PQ = PS × PR. So the answer is D: PT/PR = PS/PQ.","mc":["PT/PQ = PS/PR","PT × PR = PS × PQ","TS = RQ","PT/PR = PS/PQ"],"ok":[],"no":[]}
{"id":"y10-13dpxzd","unit":108,"s":"C","tag":"Extension","q":"In △ABC, P lies on AB and Q lies on AC. AP = 10, PB = 5, AQ = 8 and QC = 4. Which test proves △APQ is similar to △ABC?","a":"D","alts":[],"h":"AP/AB = 10/15 = 2/3 and AQ/AC = 8/12 = 2/3, and ∠A is the included angle in both triangles. So the answer is D: SAS.","mc":["AAA","SSS","RHS","SAS"],"ok":[],"no":[]}
{"id":"y10-0fae0jr","unit":108,"s":"C","tag":"Extension","q":"It has been proved that △APQ is similar to △ABC, where P is on AB and Q is on AC. So ∠APQ = ∠ABC. Which reason then proves PQ ∥ BC?","a":"B","alts":[],"h":"∠APQ and ∠ABC are in corresponding positions on the transversal AB. So the answer is B: Corresponding angles are equal.","mc":["Alternate angles are equal","Corresponding angles are equal","Co-interior angles are supplementary","Vertically opposite angles are equal"],"ok":[],"no":[]}
{"id":"y10-0hhrada","unit":108,"s":"C","tag":"Extension","q":"M and N are the midpoints of AB and AC in △ABC. △AMN is similar to △ABC (SAS, ratio 1 : 2). What does this prove about MN?","a":"C","alts":[],"h":"Matching angles are equal, so MN ∥ BC (corresponding angles). Matching sides are in the ratio 1 : 2, so MN = ½BC. So the answer is C: MN ∥ BC and MN = ½BC.","mc":["MN = BC","MN ⊥ BC","MN ∥ BC and MN = ½BC","MN bisects ∠A"],"ok":[],"no":[]}
{"id":"y10-03bcr36","unit":108,"s":"C","tag":"Extension","q":"The diagonals of a quadrilateral are equal and they bisect each other. What must the quadrilateral be?","a":"D","alts":[],"h":"Diagonals that bisect each other give a parallelogram. Equal diagonals then make it a rectangle. So the answer is D: A rectangle.","mc":["A rhombus","A kite","A trapezium","A rectangle"],"ok":[],"no":[]}
{"id":"y10-1wuy6dw","unit":108,"s":"D","tag":"Extension","q":"ABCD is a parallelogram and P is the midpoint of BC. DP is extended to meet AB extended at Q. Which test proves △PBQ ≡ △PCD?","a":"A","alts":[],"h":"BP = CP (P is the midpoint), ∠BPQ = ∠CPD (vertically opposite) and ∠PBQ = ∠PCD (alternate angles, AB ∥ DC). Two angles and a matching side: AAS. So BQ = CD = AB, and AQ = 2AB. So the answer is A: AAS.","mc":["AAS","SSS","RHS","SAS"],"ok":[],"no":[]}
{"id":"y10-1kdkrm3","unit":108,"s":"D","tag":"Extension","q":"The diagonals of square ABCD meet at O. The point K lies on AB so that AK = AO. Find ∠BOK.","a":"B","alts":[],"h":"∠OAK = 45°. △AOK is isosceles, so ∠AOK = (180° − 45°) ÷ 2 = 67.5°. ∠AOB = 90°, so ∠BOK = 90° − 67.5° = 22.5°. So the answer is B: 22.5°.","mc":["45°","22.5°","67.5°","30°"],"ok":[],"no":[]}
{"id":"y10-1jw02a7","unit":108,"s":"D","tag":"Extension","q":"In right-angled △ABC (right angle at B), the altitude BD is drawn to the hypotenuse AC. Using △ABC ~ △ADB, which result follows?","a":"C","alts":[],"h":"Matching sides: AB/AC = AD/AB, so AB² = AD × AC. In the same way BC² = DC × AC, and adding gives Pythagoras' theorem. So the answer is C: AB² = AD × AC.","mc":["AB² = AD × DC","AB² = AC × DC","AB² = AD × AC","AB = AD + DC"],"ok":[],"no":[]}
{"id":"y10-0m62dk6","unit":12,"s":"A","tag":"Core","q":"Find the exact value of cos 30°.","a":"√3/2","alts":["sqrt(3)/2"],"h":"Use the triangle with angles 30°, 60°, 90° and sides 1, √3, 2. cos 30° = adjacent/hypotenuse = √3/2.","ok":[],"no":["1/2","0.866","√3"]}
{"id":"y10-1eqeix8","unit":12,"s":"A","tag":"Advanced","q":"Find the exact value of sin 150°.","a":"1/2","alts":["0.5"],"h":"150° = 180° − 30°, and sin(180° − θ) = sin θ. So sin 150° = sin 30° = 1/2.","ok":[],"no":["−1/2","√3/2"]}
{"id":"y10-1g03nq0","unit":12,"s":"A","tag":"Advanced","q":"Find the exact value of cos 135°.","a":"−√2/2","alts":["-√2/2","−1/√2","-1/sqrt(2)","-sqrt(2)/2"],"h":"135° = 180° − 45°, and cos(180° − θ) = −cos θ. So cos 135° = −cos 45° = −√2/2 (or −1/√2).","ok":[],"no":["√2/2","1/√2","-0.707"]}
{"id":"y10-1og64fe","unit":12,"s":"A","tag":"Advanced","q":"Find the exact value of cos 120°.","a":"−1/2","alts":["-1/2","-0.5"],"h":"cos 120° = −cos 60° = −1/2. Cosine is negative for an obtuse angle.","ok":[],"no":["1/2","−√3/2"]}
{"id":"y10-0e6xvbd","unit":12,"s":"A","tag":"Core","q":"Find θ if sin 25° = cos θ, where θ is an acute angle.","a":"65°","alts":["65","θ=65"],"h":"sin θ = cos (90° − θ). So cos θ = sin 25° = cos 65°, and θ = 65°.","ok":[],"no":["25","155"]}
{"id":"y10-0t6komt","unit":12,"s":"A","tag":"Advanced","q":"sin 140° = sin θ, where θ is an acute angle. Find θ.","a":"40°","alts":["40","θ=40"],"h":"sin(180° − θ) = sin θ. 180° − 140° = 40°.","ok":[],"no":["50","140"]}
{"id":"y10-18wn2g8","unit":12,"s":"A","tag":"Advanced","q":"Find the area of a triangle with sides 8 cm and 11 cm and an included angle of 30°.","a":"22","alts":["22 cm²"],"h":"Area = ½ab sin C = ½ × 8 × 11 × sin 30° = ½ × 88 × ½ = 22 cm².","fig":{"t":"tri","need":"H","names":false,"sides":{"BC":{"l":"11 cm","v":11},"AB":{"l":"8 cm","v":8}},"angs":{"ABC":{"l":"30°","v":30}}},"ok":[],"no":["44","38.1"]}
{"id":"y10-1xr0qoe","unit":12,"s":"A","tag":"Advanced","q":"Find the area of a triangle with sides 9 cm and 14 cm and an included angle of 50°. Answer correct to 1 decimal place.","a":"48.3","alts":["48.3 cm²"],"h":"Area = ½ × 9 × 14 × sin 50° = 63 × sin 50° ≈ 48.3 cm².","fig":{"t":"tri","need":"H","names":false,"sides":{"BC":{"l":"14 cm","v":14},"AB":{"l":"9 cm","v":9}},"angs":{"ABC":{"l":"50°","v":50}}},"ok":[],"no":["96.5","63.0","40.5"]}
{"id":"y10-0308pq0","unit":12,"s":"A","tag":"Advanced","q":"In △ABC, b = 5 cm, c = 8 cm and A = 60°. Use the cosine rule to find a.","a":"7","alts":["7 cm","a=7"],"h":"a² = b² + c² − 2bc cos A = 25 + 64 − 2 × 5 × 8 × ½ = 89 − 40 = 49, so a = 7 cm.","fig":{"t":"tri","need":"H","pts":["B","A","C"],"sides":{"AC":{"l":"b = 5 cm","v":5},"AB":{"l":"c = 8 cm","v":8},"BC":{"l":"a"}},"angs":{"BAC":{"l":"60°","v":60}}},"ok":[],"no":["√89","9.43","49"]}
{"id":"y10-0zpgbqv","unit":12,"s":"A","tag":"Advanced","q":"In △ABC, A = 30°, B = 45° and a = 6 cm. Use the sine rule to find b, as an exact value.","a":"6√2","alts":["6√2 cm","b=6√2"],"h":"b/sin B = a/sin A, so b = 6 × sin 45° ÷ sin 30° = 6 × (√2/2) ÷ ½ = 6√2 cm.","fig":{"t":"tri","need":"H","angs":{"BAC":{"l":"30°","v":30},"ABC":{"l":"45°","v":45}},"sides":{"BC":{"l":"a = 6 cm","v":6},"AC":{"l":"b"}}},"ok":[],"no":["3√2","8.49","12"]}
{"id":"y10-1hlchwn","unit":12,"s":"B","tag":"Advanced","q":"Two sides of a triangle are 7 cm and 10 cm, and the angle between them is 48°. Find the third side, correct to 2 decimal places.","a":"7.44","alts":["7.44 cm"],"h":"c² = 7² + 10² − 2 × 7 × 10 × cos 48° = 149 − 140 cos 48° ≈ 55.32, so c ≈ 7.44 cm.","fig":{"t":"tri","need":"H","names":false,"sides":{"BC":{"l":"10 cm","v":10},"AB":{"l":"7 cm","v":7},"AC":{"l":"?"}},"angs":{"ABC":{"l":"48°","v":48}}},"ok":[],"no":["12.21","7.4","55.32"]}
{"id":"y10-0shrvbs","unit":12,"s":"B","tag":"Advanced","q":"A triangle has sides 6 cm, 9 cm and 11 cm. Find its largest angle, correct to 1 decimal place.","a":"92.1°","alts":["92.1"],"h":"The largest angle is opposite the longest side. cos θ = (6² + 9² − 11²)/(2 × 6 × 9) = −4/108. θ ≈ 92.1°. A negative cosine means an obtuse angle.","fig":{"t":"tri","need":"H","names":false,"sides":{"AB":{"l":"6 cm","v":6},"AC":{"l":"9 cm","v":9},"BC":{"l":"11 cm","v":11}},"angs":{"BAC":{"l":"θ"}}},"ok":[],"no":["87.9","92.0","56.9"]}
{"id":"y10-17rga8h","unit":12,"s":"B","tag":"Advanced","q":"In △ABC, a = 12 cm, A = 70° and b = 9 cm. Find B, correct to 1 decimal place.","a":"44.8°","alts":["44.8","B=44.8"],"h":"sin B / 9 = sin 70° / 12, so sin B = 9 sin 70° ÷ 12 ≈ 0.7048 and B ≈ 44.8°. B is opposite the shorter side, so it is smaller than A and must be acute.","fig":{"t":"tri","need":"H","angs":{"BAC":{"l":"70°","v":70},"ABC":{"l":"?"}},"sides":{"BC":{"l":"a = 12 cm","v":12},"AC":{"l":"b = 9 cm","v":9}}},"ok":[],"no":["135.2","44.9","51.3"]}
{"id":"y10-14f4h8g","unit":12,"s":"B","tag":"Advanced","q":"A triangle has sides 12 cm and 7 cm with an included angle of 120°. Find its exact area.","a":"21√3","alts":["21√3 cm²"],"h":"sin 120° = sin 60° = √3/2. Area = ½ × 12 × 7 × √3/2 = 21√3 cm².","fig":{"t":"tri","need":"H","names":false,"sides":{"BC":{"l":"12 cm","v":12},"AB":{"l":"7 cm","v":7}},"angs":{"ABC":{"l":"120°","v":120}}},"ok":[],"no":["42√3","21","−21√3"]}
{"id":"y10-114sgon","unit":12,"s":"B","tag":"Core","q":"An equilateral triangle has side 8 cm. Find its height, as an exact value.","a":"4√3","alts":["4√3 cm","√48"],"h":"The height cuts the base in half: h² = 8² − 4² = 48, so h = √48 = 4√3 cm. Or h = 8 sin 60° = 8 × √3/2 = 4√3.","ok":[],"no":["4√2","4","8√3"]}
{"id":"y10-05hxyqr","unit":12,"s":"B","tag":"Advanced","q":"Find the obtuse angle θ for which sin θ = 0.4. Answer correct to 1 decimal place.","a":"156.4°","alts":["156.4","θ=156.4"],"h":"The calculator gives the acute angle: sin⁻¹ 0.4 ≈ 23.6°. The obtuse angle is 180° − 23.6° = 156.4°.","ok":[],"no":["23.6","113.6","66.4"]}
{"id":"y10-1wayfdl","unit":12,"s":"B","tag":"Advanced","q":"Find θ, where 0° < θ < 180° and cos θ = −0.6. Answer correct to 1 decimal place.","a":"126.9°","alts":["126.9","θ=126.9"],"h":"cos⁻¹(−0.6) ≈ 126.9°. A negative cosine gives an obtuse angle, and there is only one angle between 0° and 180°.","ok":[],"no":["53.1","233.1"]}
{"id":"y10-1bfkiu8","unit":12,"s":"B","tag":"Advanced","q":"A triangle has area 30 cm². Two of its sides are 8 cm and x cm, and the angle between them is 40°. Find x, correct to 2 decimal places.","a":"11.67","alts":["11.67 cm","x=11.67"],"h":"30 = ½ × 8 × x × sin 40°, so x = 60 ÷ (8 sin 40°) ≈ 11.67 cm.","fig":{"t":"tri","need":"H","names":false,"sides":{"BC":{"l":"8 cm","v":8},"AB":{"l":"x cm"}},"angs":{"ABC":{"l":"40°","v":40}}},"ok":[],"no":["5.83","9.79","11.66"]}
{"id":"y10-0e6ujdl","unit":12,"s":"B","tag":"Advanced","q":"In △ABC, A = 115°, B = 35° and a = 20 cm. Find b, correct to 2 decimal places.","a":"12.66","alts":["12.66 cm","b=12.66"],"h":"b = a sin B ÷ sin A = 20 × sin 35° ÷ sin 115° ≈ 12.66 cm. sin 115° = sin 65°, which is positive.","fig":{"t":"tri","need":"H","angs":{"BAC":{"l":"115°","v":115},"ABC":{"l":"35°","v":35}},"sides":{"BC":{"l":"a = 20 cm","v":20},"AC":{"l":"b"}}},"ok":[],"no":["31.60","12.65","−12.66"]}
{"id":"y10-1vrai15","unit":12,"s":"B","tag":"Core","q":"A closed box is 6 cm long, 8 cm wide and 24 cm tall. Find the length of the longest straight rod that fits inside it.","a":"26","alts":["26 cm"],"h":"Base diagonal: √(6² + 8²) = 10. Space diagonal: √(10² + 24²) = √676 = 26 cm.","fig":{"t":"solid","kind":"box","need":"H","w":{"l":"6 cm","v":6},"d":{"l":"8 cm","v":8},"h":{"l":"24 cm","v":24},"diag":{"l":"?"}},"ok":[],"no":["10","25.3","38"]}
{"id":"y10-18u3tz7","unit":12,"s":"C","tag":"Advanced","q":"Two ships leave a port at the same time. One sails 12 km on a bearing of 040°T. The other sails 15 km on a bearing of 100°T. How far apart are they? Answer correct to 1 decimal place.","a":"13.7","alts":["13.7 km"],"h":"The angle between the two paths is 100° − 40° = 60°. d² = 12² + 15² − 2 × 12 × 15 × cos 60° = 369 − 180 = 189, so d = √189 ≈ 13.7 km.","ok":[],"no":["19.2","13.8","3"]}
{"id":"y10-0gicyoc","unit":12,"s":"C","tag":"Advanced","q":"Points A and B are 600 m apart on a straight north–south road, with A north of B. From A, the bearing of a house is 130°T. From B, the bearing of the house is 050°T. How far is the house from A? Answer to the nearest metre.","a":"467","alts":["467 m"],"h":"In the triangle, the angle at A is 180° − 130° = 50° and the angle at B is 50°, so the angle at the house is 80°. AH = 600 × sin 50° ÷ sin 80° ≈ 466.7 m, so 467 m.","ok":[],"no":["466","771","300"]}
{"id":"y10-1w9h99j","unit":12,"s":"C","tag":"Advanced","q":"A tower is 50 m tall. From a point A due south of the tower, the angle of elevation of the top is 30°. From a point B due east of the tower, on the same level ground, the angle of elevation is 20°. Find the distance AB, to the nearest metre.","a":"162","alts":["162 m"],"h":"Distance of A from the base: 50 ÷ tan 30° ≈ 86.60 m. Distance of B: 50 ÷ tan 20° ≈ 137.37 m. The base, A and B make a right angle at the base: AB = √(86.60² + 137.37²) ≈ 162 m.","ok":[],"no":["51","224","163"]}
{"id":"y10-1w3natn","unit":12,"s":"C","tag":"Advanced","q":"A parallelogram has sides 9 cm and 14 cm, and one of its angles is 110°. Find the length of its longer diagonal, correct to 2 decimal places.","a":"19.06","alts":["19.06 cm"],"h":"The longer diagonal is opposite the 110° angle. d² = 9² + 14² − 2 × 9 × 14 × cos 110° ≈ 277 + 86.19 = 363.19, so d ≈ 19.06 cm.","ok":[],"no":["13.88","19.05","16.64"]}
{"id":"y10-19hl2fx","unit":12,"s":"C","tag":"Advanced","q":"A triangular garden has sides 15 m, 20 m and 28 m. Find its area, to the nearest m².","a":"145","alts":["145 m²"],"h":"Find the angle opposite 28: cos C = (15² + 20² − 28²)/(2 × 15 × 20) = −159/600, so C ≈ 105.4°. Area = ½ × 15 × 20 × sin C ≈ 145 m².","ok":[],"no":["150","210","144"]}
{"id":"y10-1vitty8","unit":12,"s":"C","tag":"Advanced","q":"A plane flies 200 km on a bearing of 070°T, then turns and flies 150 km on a bearing of 130°T. How far is it from its starting point, to the nearest km?","a":"304","alts":["304 km"],"h":"The plane turns through 60°, so the angle inside the triangle at the turning point is 180° − 60° = 120°. d² = 200² + 150² − 2 × 200 × 150 × cos 120° = 62 500 + 30 000 = 92 500, so d ≈ 304 km.","ok":[],"no":["180","250","350"]}
{"id":"y10-1p5mqtz","unit":12,"s":"C","tag":"Advanced","q":"A surveyor at P sees two posts, A and B. PA = 85 m, PB = 120 m and ∠APB = 35°. Find the distance between the posts, to the nearest metre.","a":"70","alts":["70 m"],"h":"AB² = 85² + 120² − 2 × 85 × 120 × cos 35° ≈ 21 625 − 16 710.6 = 4914.4, so AB ≈ 70 m.","fig":{"t":"tri","need":"H","pts":["A","P","B"],"sides":{"PA":{"l":"85 m","v":85},"PB":{"l":"120 m","v":120},"AB":{"l":"?"}},"angs":{"APB":{"l":"35°","v":35}}},"ok":[],"no":["147","69","35"]}
{"id":"y10-0jvv0bx","unit":12,"s":"D","tag":"Advanced","q":"In △ABC, AB = 12 cm, AC = 9 cm and ∠B = 40°. Find the two possible sizes of ∠C, to the nearest degree.","a":"59° or 121°","alts":["59, 121","C=59° or C=121°","121° or 59°","59 or 121"],"h":"sin C / 12 = sin 40° / 9, so sin C = 12 sin 40° ÷ 9 ≈ 0.857. C ≈ 59° or C ≈ 180° − 59° = 121°. Both work, because 121° + 40° < 180° (the ambiguous case).","ok":[],"no":["59°","121°","59° or 149°"]}
{"id":"y10-0xyvoxs","unit":12,"s":"D","tag":"Advanced","q":"In △ABC, ∠A = 45°, ∠B = 60° and BC = 6√2 cm. Find AC, as an exact value.","a":"6√3","alts":["6√3 cm","AC=6√3"],"h":"AC is opposite ∠B, and BC is opposite ∠A. AC = 6√2 × sin 60° ÷ sin 45° = 6√2 × (√3/2) ÷ (√2/2) = 6√3 cm.","fig":{"t":"tri","need":"H","angs":{"BAC":{"l":"45°","v":45},"ABC":{"l":"60°","v":60}},"sides":{"BC":{"l":"6√2 cm","v":8.485},"AC":{"l":"?"}}},"ok":[],"no":["6√2","12","4√6"]}
{"id":"y10-1icw8x9","unit":12,"s":"D","tag":"Advanced","q":"A cube has edges 4 cm long. Find the angle between a space diagonal and the base, correct to 1 decimal place.","a":"35.3°","alts":["35.3"],"h":"The base diagonal is 4√2. The space diagonal rises 4 above it, so tan θ = 4 ÷ 4√2 = 1/√2 and θ ≈ 35.3°.","fig":{"t":"solid","kind":"cube","need":"H","a":{"l":"4 cm","v":4},"diag":true,"base":true,"ang":{"l":"?"}},"ok":[],"no":["45.0","54.7","35.2"]}
{"id":"y10-0262cpw","unit":12,"s":"D","tag":"Advanced","q":"The sides of a triangle are in the ratio 4 : 5 : 6. Find the smallest angle of the triangle, correct to 1 decimal place.","a":"41.4°","alts":["41.4"],"h":"Take sides 4, 5 and 6. The smallest angle is opposite 4: cos θ = (5² + 6² − 4²)/(2 × 5 × 6) = 45/60 = 0.75, so θ ≈ 41.4°.","ok":[],"no":["82.8","55.8","41.5"]}
{"id":"y10-1gullmj","unit":12,"s":"D","tag":"Advanced","q":"A square pyramid has base side 10 m and height 12 m. Find the angle between a sloping face and the base, correct to 1 decimal place.","a":"67.4°","alts":["67.4"],"h":"From the centre of the base to the middle of one base edge is 5 m. tan θ = 12 ÷ 5, so θ ≈ 67.4°.","fig":{"t":"solid","kind":"pyramid","need":"H","w":{"l":"10 m","v":10},"d":{"l":"10 m","v":10},"h":{"l":"12 m","v":12},"faceang":{"l":"?"}},"ok":[],"no":["59.5","22.6","67.3"]}
{"id":"y10-1nxg839","unit":12,"s":"D","tag":"Advanced","q":"A triangle has sides 8 cm and 12 cm, and an area of 24√3 cm². The angle between these two sides is acute. Find the third side, as an exact value.","a":"4√7","alts":["4√7 cm","√112"],"h":"24√3 = ½ × 8 × 12 × sin θ = 48 sin θ, so sin θ = √3/2 and θ = 60°. c² = 64 + 144 − 2 × 8 × 12 × ½ = 112, so c = √112 = 4√7 cm.","ok":[],"no":["4√19","4√13","10"]}
{"id":"y10-1oxtw3f","unit":9,"s":"A","tag":"Core","q":"Evaluate 2³ × 2⁻⁵ as a fraction.","a":"1/4","alts":[],"h":"Add the indices: 3 + (−5) = −2. 2⁻² = 1/2² = 1/4.","ok":["0.25"],"no":["1/16","4"]}
{"id":"y10-0t23gxc","unit":9,"s":"A","tag":"Core","q":"Write 128 as a power of 2: 128 = 2ⁿ. Find n.","a":"7","alts":[],"h":"2 × 2 × 2 × 2 × 2 × 2 × 2 = 128, so n = 7.","ok":["n=7"],"no":["6","14"]}
{"id":"y10-171qvep","unit":9,"s":"A","tag":"Core","q":"Write 0.000 308 in scientific notation.","a":"3.08 × 10⁻⁴","alts":["3.08x10^-4","3.08x10^(-4)"],"h":"Move the decimal point 4 places to the right to get 3.08, so the index is −4.","ok":[],"no":["3.08 × 10⁴","3.08 × 10⁻³"]}
{"id":"y10-1n9ouww","unit":9,"s":"A","tag":"Advanced","q":"Evaluate 125<sup>1/3</sup>.","a":"5","alts":[],"h":"The index 1/3 means the cube root. 5³ = 125, so the answer is 5.","ok":[],"no":["15","25"]}
{"id":"y10-01on3e4","unit":9,"s":"A","tag":"Advanced","q":"Evaluate 32<sup>2/5</sup>.","a":"4","alts":[],"h":"The fifth root of 32 is 2. Then 2² = 4.","ok":[],"no":["8","16"]}
{"id":"y10-08nch4e","unit":9,"s":"A","tag":"Advanced","q":"The fifth root of 7 can be written as 7ⁿ. Find n.","a":"1/5","alts":[],"h":"A root is a fractional index: the fifth root is the index 1/5.","ok":["n=1/5","0.2"],"no":["5","−1/5"]}
{"id":"y10-1g9560w","unit":9,"s":"A","tag":"Advanced","q":"Solve 5ˣ = 625.","a":"4","alts":[],"h":"625 = 5 × 5 × 5 × 5 = 5⁴, so x = 4.","ok":["x=4"],"no":["5","125"]}
{"id":"y10-0qe7sh1","unit":9,"s":"A","tag":"Advanced","q":"Solve 2ˣ = 1/16.","a":"−4","alts":[],"h":"16 = 2⁴, so 1/16 = 2⁻⁴ and x = −4.","ok":["x=−4","-4"],"no":["4","−16"]}
{"id":"y10-0ajp5hm","unit":9,"s":"A","tag":"Advanced","q":"Evaluate log₄ 64.","a":"3","alts":[],"h":"log₄ 64 asks: 4 to what power is 64? 4³ = 64, so the answer is 3.","ok":[],"no":["16","4"]}
{"id":"y10-08qabyy","unit":9,"s":"A","tag":"Advanced","q":"Find the y-intercept of the graph of y = 5 × 3ˣ.","a":"5","alts":["(0, 5)"],"h":"At the y-axis x = 0. 3⁰ = 1, so y = 5 × 1 = 5.","ok":["y=5"],"no":["15","0"]}
{"id":"y10-05q1y06","unit":9,"s":"B","tag":"Core","q":"Simplify (2a³b)² × 3a⁻⁴b, writing the answer with positive indices.","a":"12a²b³","alts":[],"h":"(2a³b)² = 4a⁶b². Multiply: 4 × 3 = 12, a⁶⁻⁴ = a², b²⁺¹ = b³.","ok":["12a^2b^3"],"no":["12a⁶b³","7a²b³"]}
{"id":"y10-0j0kr2f","unit":9,"s":"B","tag":"Core","q":"Find (6 × 10⁵) × (4 × 10⁻²). Give your answer in scientific notation.","a":"2.4 × 10⁴","alts":["2.4x10^4"],"h":"6 × 4 = 24 and 10⁵ × 10⁻² = 10³. 24 × 10³ = 2.4 × 10⁴.","ok":[],"no":["24 × 10³","2.4 × 10³"]}
{"id":"y10-1rq4uuz","unit":9,"s":"B","tag":"Advanced","q":"Evaluate 81<sup>−3/4</sup> as a fraction.","a":"1/27","alts":[],"h":"The fourth root of 81 is 3, and 3³ = 27. The negative index means the reciprocal: 1/27.","ok":[],"no":["27","−1/27"]}
{"id":"y10-08zm6ce","unit":9,"s":"B","tag":"Advanced","q":"x<sup>3/4</sup> × x<sup>1/6</sup> = xᵏ. Find k.","a":"11/12","alts":[],"h":"Add the indices: 3/4 + 1/6 = 9/12 + 2/12 = 11/12.","ok":["k=11/12"],"no":["1/8","5/6"]}
{"id":"y10-1u2ms6l","unit":9,"s":"B","tag":"Advanced","q":"Solve 8ˣ = 128.","a":"7/3","alts":[],"h":"Use base 2: 2³ˣ = 2⁷, so 3x = 7 and x = 7/3.","ok":["x=7/3"],"no":["3/7","16"]}
{"id":"y10-0hsz2mz","unit":9,"s":"B","tag":"Advanced","q":"Solve 3<sup>2x − 1</sup> = 243.","a":"3","alts":[],"h":"243 = 3⁵, so 2x − 1 = 5. Then 2x = 6 and x = 3.","ok":["x=3"],"no":["2","4"]}
{"id":"y10-0l3mf89","unit":9,"s":"B","tag":"Advanced","q":"The graph shows y = aˣ. Use the graph to find a.","a":"3","alts":[],"h":"At x = 1, y = a¹ = a. The graph passes through (1, 3), so a = 3. Check: 3² = 9, and (2, 9) is on the graph.","fig":{"t":"grid","need":"R","read":true,"curves":[{"fn":"exp","a":3}],"x":[-2,2],"y":[0,9]},"ok":["a=3"],"no":["9","2"]}
{"id":"y10-0w9qbb4","unit":9,"s":"B","tag":"Advanced","q":"A culture starts with 500 bacteria. The number doubles every hour. How many bacteria are there after 6 hours?","a":"32000","alts":["32 000 bacteria"],"h":"N = 500 × 2ᵗ. When t = 6, N = 500 × 64 = 32 000.","ok":["32 000"],"no":["6000","16000"]}
{"id":"y10-0wbiulm","unit":9,"s":"B","tag":"Advanced","q":"Evaluate log₂ (1/32).","a":"−5","alts":[],"h":"32 = 2⁵, so 1/32 = 2⁻⁵. The logarithm is the index, −5.","ok":["-5"],"no":["5","−32"]}
{"id":"y10-1ayyms2","unit":9,"s":"B","tag":"Advanced","q":"Solve log₂ x = 7.","a":"128","alts":[],"h":"Write it as a power: x = 2⁷ = 128.","ok":["x=128"],"no":["14","49"]}
{"id":"y10-022q9fw","unit":9,"s":"C","tag":"Core","q":"One grain of coarse sand has a mass of about 4 × 10⁻⁶ kg. About how many grains are in 2 tonnes of this sand? (1 tonne = 1000 kg.) Give your answer in scientific notation.","a":"5 × 10⁸","alts":["5x10^8"],"h":"2 tonnes = 2 × 10³ kg. (2 × 10³) ÷ (4 × 10⁻⁶) = 0.5 × 10⁹ = 5 × 10⁸.","ok":[],"no":["5 × 10⁻⁸","2 × 10⁹"]}
{"id":"y10-07bdzwb","unit":9,"s":"C","tag":"Advanced","q":"A town has 15 000 people. The population grows by 3% each year. Find the population after 6 years, to the nearest whole number.","a":"17911","alts":["17 911 people"],"h":"Multiply by 1.03 each year: 15 000 × 1.03⁶ ≈ 17 910.8, so 17 911.","ok":["17 911"],"no":["17910","17700"]}
{"id":"y10-1yzobua","unit":9,"s":"C","tag":"Advanced","q":"A radioactive sample has a mass of 160 g. Its mass halves every 3 days. Find the mass left after 12 days.","a":"10","alts":[],"h":"12 ÷ 3 = 4 halvings. 160 × (1/2)⁴ = 160 ÷ 16 = 10 g.","ok":["10 g"],"no":["20","40"]}
{"id":"y10-1bz0x4w","unit":9,"s":"C","tag":"Advanced","q":"A hot drink cools so that its temperature after t minutes is T °C, where T = 90 × 0.95ᵗ. Find its temperature after 10 minutes, to the nearest degree.","a":"54","alts":[],"h":"T = 90 × 0.95¹⁰ ≈ 90 × 0.5987 ≈ 53.9, so 54 °C.","ok":["54°C","54°"],"no":["53","90"]}
{"id":"y10-0t6abxa","unit":9,"s":"C","tag":"Advanced","q":"3ˣ = 200. Between which two consecutive whole numbers does x lie?","a":"4 and 5","alts":["4, 5","4<x<5"],"h":"3⁴ = 81 and 3⁵ = 243. 200 is between them, so x is between 4 and 5.","unordered":true,"ok":["5 and 4"],"no":["3 and 4","5 and 6"]}
{"id":"y10-1ycxosw","unit":9,"s":"C","tag":"Advanced","q":"The graph shows y = k × 2ˣ. Use the graph to find k.","a":"3","alts":[],"h":"At x = 0, y = k × 2⁰ = k. The graph cuts the y-axis at 3, so k = 3.","fig":{"t":"grid","need":"R","read":true,"curves":[{"fn":"exp","a":2,"k":3}],"x":[-3,2],"y":[0,8]},"ok":["k=3"],"no":["6","2"]}
{"id":"y10-0z1ppab","unit":9,"s":"C","tag":"Advanced","q":"The number of fish in a lake t years after 2020 is N = 2400 × 0.88ᵗ. By what percentage does the number of fish fall each year?","a":"12","alts":[],"h":"Each year the number is multiplied by 0.88, which is 88%. 100% − 88% = 12%.","ok":["12%"],"no":["88","0.12"]}
{"id":"y10-153xto2","unit":9,"s":"D","tag":"Advanced","q":"Solve 9<sup>x + 1</sup> = 27<sup>x − 1</sup>.","a":"5","alts":[],"h":"Use base 3: 2(x + 1) = 3(x − 1). Then 2x + 2 = 3x − 3, so x = 5.","ok":["x=5"],"no":["−5","1"]}
{"id":"y10-1p1dvi2","unit":9,"s":"D","tag":"Advanced","q":"If 2ˣ = 5, find the value of 2<sup>2x + 3</sup>.","a":"200","alts":[],"h":"2<sup>2x + 3</sup> = (2ˣ)² × 2³ = 25 × 8 = 200.","ok":[],"no":["40","25"]}
{"id":"y10-01oszzx","unit":9,"s":"D","tag":"Advanced","q":"Solve 4ˣ − 10 × 2ˣ + 16 = 0.","a":"x=1 or x=3","alts":[],"h":"Let u = 2ˣ, so 4ˣ = u². u² − 10u + 16 = 0 gives (u − 2)(u − 8) = 0. 2ˣ = 2 gives x = 1. 2ˣ = 8 gives x = 3.","ok":["1 or 3","x=3 or x=1"],"no":["x=1","x=2 or x=8"]}
{"id":"y10-0d79qwx","unit":9,"s":"D","tag":"Advanced","q":"Evaluate log₉ 27 as an exact value.","a":"3/2","alts":[],"h":"Let 9ˣ = 27. In base 3: 3²ˣ = 3³, so 2x = 3 and x = 3/2.","ok":["1.5"],"no":["2/3","3"]}
{"id":"y10-0hp2xt5","unit":9,"s":"D","tag":"Advanced","q":"The graph of y = a × bˣ passes through (1, 6) and (3, 54), and b is positive. Find a and b.","a":"a=2, b=3","alts":[],"h":"Divide the two equations: ab³ ÷ ab = b² = 54 ÷ 6 = 9, so b = 3. Then a × 3 = 6, so a = 2.","ok":["b=3, a=2"],"no":["a=3, b=2","a=2, b=−3"]}
{"id":"y10-1i0ptf5","unit":9,"s":"D","tag":"Advanced","q":"Simplify (3<sup>n + 2</sup> − 3ⁿ) ÷ (4 × 3ⁿ).","a":"2","alts":[],"h":"3<sup>n + 2</sup> = 9 × 3ⁿ. The top is 9 × 3ⁿ − 3ⁿ = 8 × 3ⁿ. 8 × 3ⁿ ÷ (4 × 3ⁿ) = 2.","ok":[],"no":["8","9/4"]}
{"id":"y10-1jg31lu","unit":14,"s":"A","tag":"Advanced","q":"log₂ 3 + log₂ 7 = log₂ k. Find k.","a":"21","alts":[],"h":"Adding logs with the same base multiplies the numbers: k = 3 × 7 = 21.","ok":["k=21"],"no":["10","4"]}
{"id":"y10-04aw6l8","unit":14,"s":"A","tag":"Advanced","q":"log₅ 42 − log₅ 6 = log₅ k. Find k.","a":"7","alts":[],"h":"Subtracting logs with the same base divides the numbers: k = 42 ÷ 6 = 7.","ok":["k=7"],"no":["36","252"]}
{"id":"y10-00eavly","unit":14,"s":"A","tag":"Advanced","q":"3 log₁₀ 2 = log₁₀ k. Find k.","a":"8","alts":[],"h":"A number in front of a log becomes an index: k = 2³ = 8.","ok":["k=8"],"no":["6","5"]}
{"id":"y10-1vvfn4q","unit":14,"s":"A","tag":"Advanced","q":"Evaluate log₇ 1.","a":"0","alts":[],"h":"7⁰ = 1, so log₇ 1 = 0. The log of 1 is 0 in every base.","ok":[],"no":["1","7"]}
{"id":"y10-1uklp4u","unit":14,"s":"A","tag":"Advanced","q":"Evaluate log₆ (6⁵).","a":"5","alts":[],"h":"The log is the index: log₆ (6⁵) = 5.","ok":[],"no":["6","7776"]}
{"id":"y10-1c0xjtd","unit":14,"s":"A","tag":"Advanced","q":"Use a calculator to find log₁₀ 70, correct to 4 decimal places.","a":"1.8451","alts":[],"h":"Type log 70. The log button uses base 10. log₁₀ 70 ≈ 1.8451.","ok":[],"no":["1.845","1.9"]}
{"id":"y10-1hs19un","unit":14,"s":"A","tag":"Advanced","q":"Which statement means the same as 4³ = 64?","a":"C","alts":[],"h":"The base stays the base (4), and the log equals the index (3). So the answer is C: log₄ 64 = 3.","mc":["log₃ 64 = 4","log₆₄ 4 = 3","log₄ 64 = 3","log₄ 3 = 64"],"ok":[],"no":[]}
{"id":"y10-1b28m2s","unit":14,"s":"A","tag":"Advanced","q":"At what value of x does the graph of y = log₃ x cross the x-axis?","a":"1","alts":["(1, 0)"],"h":"On the x-axis y = 0. log₃ x = 0 gives x = 3⁰ = 1.","ok":["x=1"],"no":["0","3"]}
{"id":"y10-1m8ker6","unit":14,"s":"A","tag":"Advanced","q":"The graph of y = log₂ x is the reflection of the graph of y = 2ˣ in which line?","a":"D","alts":[],"h":"Each point (a, b) on y = 2ˣ gives the point (b, a) on y = log₂ x. Swapping x and y is a reflection in y = x. So the answer is D: y = x.","mc":["the x-axis","the y-axis","y = −x","y = x"],"ok":[],"no":[]}
{"id":"y10-06wn5ec","unit":14,"s":"A","tag":"Advanced","q":"Evaluate log₁₀ 4 + log₁₀ 25.","a":"2","alts":[],"h":"log₁₀ 4 + log₁₀ 25 = log₁₀ (4 × 25) = log₁₀ 100 = 2.","ok":[],"no":["100","29"]}
{"id":"y10-0xzavn7","unit":14,"s":"B","tag":"Advanced","q":"Evaluate log₃ 54 − log₃ 2.","a":"3","alts":[],"h":"log₃ 54 − log₃ 2 = log₃ (54 ÷ 2) = log₃ 27 = 3.","ok":[],"no":["52","27"]}
{"id":"y10-12w44h6","unit":14,"s":"B","tag":"Advanced","q":"Evaluate 2 log₁₀ 5 + log₁₀ 40.","a":"3","alts":[],"h":"2 log₁₀ 5 = log₁₀ 25. Then log₁₀ 25 + log₁₀ 40 = log₁₀ 1000 = 3.","ok":[],"no":["1000","2"]}
{"id":"y10-1kj919x","unit":14,"s":"B","tag":"Advanced","q":"Evaluate log₈ 32 as an exact value. (Change to base 2.)","a":"5/3","alts":[],"h":"log₈ 32 = log₂ 32 ÷ log₂ 8 = 5 ÷ 3 = 5/3.","ok":[],"no":["3/5","4"]}
{"id":"y10-0zwf4vk","unit":14,"s":"B","tag":"Advanced","q":"Use the change of base formula to find log₅ 20, correct to 4 decimal places.","a":"1.8614","alts":[],"h":"log₅ 20 = log₁₀ 20 ÷ log₁₀ 5 ≈ 1.30103 ÷ 0.69897 ≈ 1.8614.","ok":[],"no":["1.8613","2.3219"]}
{"id":"y10-05rjt17","unit":14,"s":"B","tag":"Advanced","q":"Solve 3ˣ = 20, correct to 2 decimal places.","a":"2.73","alts":[],"h":"x = log₃ 20 = log₁₀ 20 ÷ log₁₀ 3 ≈ 2.7268, so x ≈ 2.73.","ok":["x=2.73"],"no":["2.72","6.67"]}
{"id":"y10-04vulz4","unit":14,"s":"B","tag":"Advanced","q":"Solve log₂ (x + 3) = 4.","a":"13","alts":[],"h":"Write it as a power: x + 3 = 2⁴ = 16, so x = 13.","ok":["x=13"],"no":["16","5"]}
{"id":"y10-1nmys1x","unit":14,"s":"B","tag":"Advanced","q":"Solve logₓ 49 = 2.","a":"7","alts":[],"h":"Write it as a power: x² = 49. The base of a log is positive, so x = 7.","ok":["x=7"],"no":["−7","24.5"]}
{"id":"y10-1v5irbr","unit":14,"s":"B","tag":"Advanced","q":"The graph shows y = logₐ x. Use the graph to find a.","a":"2","alts":[],"h":"logₐ a = 1, so a is the value of x where y = 1. The graph passes through (2, 1), so a = 2. Check: log₂ 4 = 2, and (4, 2) is on the graph.","fig":{"t":"grid","need":"R","read":true,"curves":[{"fn":"log","a":2,"h":0}],"x":[0,7],"y":[-3,3]},"ok":["a=2"],"no":["4","1"]}
{"id":"y10-187xo62","unit":14,"s":"B","tag":"Advanced","q":"log₁₀ 2 = p and log₁₀ 3 = q. Write log₁₀ 18 in terms of p and q.","a":"p+2q","alts":[],"h":"18 = 2 × 3², so log₁₀ 18 = log₁₀ 2 + 2 log₁₀ 3 = p + 2q.","ok":["2q+p"],"no":["2p+q","p+q"]}
{"id":"y10-0dgafgp","unit":14,"s":"B","tag":"Advanced","q":"Evaluate log₂ 48 − 2 log₂ 6 + log₂ 24.","a":"5","alts":[],"h":"2 log₂ 6 = log₂ 36. 48 ÷ 36 × 24 = 32, and log₂ 32 = 5.","ok":[],"no":["32","10"]}
{"id":"y10-03wosog","unit":14,"s":"C","tag":"Advanced","q":"The number of bacteria in a dish after t hours is N = 200 × 2ᵗ. After how many hours are there 5000 bacteria? Answer correct to 2 decimal places.","a":"4.64","alts":[],"h":"2ᵗ = 5000 ÷ 200 = 25. t = log₁₀ 25 ÷ log₁₀ 2 ≈ 4.64 hours.","ok":["4.64 hours","t=4.64"],"no":["4.6","25"]}
{"id":"y10-1sb7d25","unit":14,"s":"C","tag":"Advanced","q":"$20 000 is invested at 6% p.a., compounded yearly. After how many whole years is it first worth more than $30 000?","a":"7","alts":[],"h":"1.06ⁿ > 1.5, so n > log₁₀ 1.5 ÷ log₁₀ 1.06 ≈ 6.96. The first whole number is 7 years.","ok":["7 years"],"no":["6","8"]}
{"id":"y10-0eiimbi","unit":14,"s":"C","tag":"Advanced","q":"A machine costs $40 000. Each year it loses 15% of its value. After how many whole years is it first worth less than $10 000?","a":"9","alts":[],"h":"0.85ⁿ < 0.25. n > log₁₀ 0.25 ÷ log₁₀ 0.85 ≈ 8.53, so 9 years.","ok":["9 years"],"no":["8","10"]}
{"id":"y10-1yrsaly","unit":14,"s":"C","tag":"Advanced","q":"The mass of a radioactive sample after t years is M = 50 × 10<sup>−0.02t</sup> grams. Find its half-life (the time for the mass to halve), correct to 1 decimal place.","a":"15.1","alts":[],"h":"10<sup>−0.02t</sup> = 1/2, so −0.02t = log₁₀ 0.5 ≈ −0.3010. t ≈ 0.3010 ÷ 0.02 ≈ 15.1 years.","ok":["15.1 years","t=15.1"],"no":["15","30.1"]}
{"id":"y10-03dsyme","unit":14,"s":"C","tag":"Advanced","q":"In a simple model, the magnitude of an earthquake is M = log₁₀ R, where R compares its size with a very small earthquake. Find M when R = 5000, correct to 1 decimal place.","a":"3.7","alts":[],"h":"M = log₁₀ 5000 ≈ 3.699, so M ≈ 3.7.","ok":["M=3.7"],"no":["3.699","4"]}
{"id":"y10-06rva3d","unit":14,"s":"C","tag":"Advanced","q":"The graph shows y = log₂ (x − h). Use the graph to find h.","a":"3","alts":[],"h":"y = 0 when x − h = 1. The graph crosses the x-axis at x = 4, so h = 3. The graph of y = log₂ x moves 3 units to the right.","fig":{"t":"grid","need":"R","read":true,"curves":[{"fn":"log","a":2,"h":3}],"x":[0,7],"y":[-3,3]},"ok":["h=3"],"no":["4","−3"]}
{"id":"y10-1slxkpd","unit":14,"s":"C","tag":"Advanced","q":"Write the equation of the vertical asymptote of the graph of y = log₅ (x + 2).","a":"x=−2","alts":[],"h":"The graph of y = log₅ x has the asymptote x = 0. Adding 2 to x moves it 2 units to the left, so the asymptote is x = −2.","ok":["x=-2"],"no":["x=2","y=−2"]}
{"id":"y10-1e1k5wi","unit":14,"s":"D","tag":"Advanced","q":"Solve log₂ x + log₂ (x − 2) = 3.","a":"4","alts":[],"h":"log₂ (x(x − 2)) = 3, so x² − 2x = 8. (x − 4)(x + 2) = 0. x must be more than 2, so x = 4 only.","ok":["x=4"],"no":["−2","4 or −2"]}
{"id":"y10-09jy0vk","unit":14,"s":"D","tag":"Advanced","q":"Solve log₃ (x + 6) − log₃ (x − 2) = 2.","a":"3","alts":[],"h":"(x + 6)/(x − 2) = 3² = 9. x + 6 = 9x − 18, so 8x = 24 and x = 3.","ok":["x=3"],"no":["9","−3"]}
{"id":"y10-0a4fzu6","unit":14,"s":"D","tag":"Advanced","q":"Solve (log₂ x)² − 5 log₂ x + 6 = 0.","a":"x=4 or x=8","alts":[],"h":"Let u = log₂ x. u² − 5u + 6 = 0 gives u = 2 or u = 3. So x = 2² = 4 or x = 2³ = 8.","ok":["4 or 8","x=8 or x=4"],"no":["x=2 or x=3","x=4"]}
{"id":"y10-0hvti51","unit":14,"s":"D","tag":"Advanced","q":"Evaluate log₂ 3 × log₃ 5 × log₅ 16.","a":"4","alts":[],"h":"Change every log to base 2: log₂ 3 × (log₂ 5 ÷ log₂ 3) × (log₂ 16 ÷ log₂ 5) = log₂ 16 = 4.","ok":[],"no":["30","16"]}
{"id":"y10-0xmhpmp","unit":14,"s":"D","tag":"Advanced","q":"log₁₀ y = 2 + 3 log₁₀ x. Write y in terms of x, without logs.","a":"y=100x³","alts":[],"h":"2 = log₁₀ 100 and 3 log₁₀ x = log₁₀ x³. So log₁₀ y = log₁₀ (100x³) and y = 100x³.","ok":["100x³","y=100x^3"],"no":["y=1000x","y=100+3x"]}
{"id":"y10-1dmz0as","unit":14,"s":"D","tag":"Advanced","q":"Solve 5ˣ = 2 × 3ˣ, correct to 2 decimal places.","a":"1.36","alts":[],"h":"Divide by 3ˣ: (5/3)ˣ = 2. x = log₁₀ 2 ÷ log₁₀ (5/3) ≈ 1.3569, so x ≈ 1.36.","ok":["x=1.36"],"no":["1.37","0.69"]}
{"id":"y10-1ouep33","unit":11,"s":"A","tag":"Advanced","q":"Find the radius of the circle x² + y² = 81.","a":"9","alts":["r=9"],"h":"The equation is x² + y² = r². r² = 81, so r = 9.","ok":[],"no":["81","40.5","18"]}
{"id":"y10-0gre0yt","unit":11,"s":"A","tag":"Advanced","q":"Write the equation of the circle with centre (0, 0) and radius 7.","a":"x² + y² = 49","alts":["y² + x² = 49","x² + y² = 7²"],"h":"A circle with centre (0, 0) has the equation x² + y² = r². Here r² = 7² = 49.","ok":["x^2+y^2=49"],"no":["x² + y² = 7","x + y = 7","x² + y² = 14"]}
{"id":"y10-115g960","unit":11,"s":"A","tag":"Advanced","q":"Find the centre of the circle (x − 4)² + (y + 1)² = 36.","a":"(4, −1)","alts":["(4, -1)"],"h":"Compare with (x − h)² + (y − k)² = r². h = 4. y + 1 = y − (−1), so k = −1.","ok":["(4,-1)"],"no":["(−4, 1)","(4, 1)","(−1, 4)"]}
{"id":"y10-02euf01","unit":11,"s":"A","tag":"Advanced","q":"Find the radius of the circle (x + 2)² + (y − 5)² = 20. Give your answer as a surd in simplest form.","a":"2√5","alts":["r=2√5"],"h":"r² = 20, so r = √20 = √(4 × 5) = 2√5.","ok":[],"no":["10","20","4√5"]}
{"id":"y10-0a9iw4n","unit":11,"s":"A","tag":"Advanced","q":"For the hyperbola y = 12/x, find y when x = −3.","a":"−4","alts":["y=−4"],"h":"y = 12 ÷ (−3) = −4.","ok":["-4","y=-4"],"no":["4","−36","−1/4"]}
{"id":"y10-03zy8al","unit":11,"s":"A","tag":"Advanced","q":"Write the equation of the vertical asymptote of the graph of y = 1/(x − 6).","a":"x=6","alts":[],"h":"You cannot divide by 0, so x − 6 cannot be 0. The graph never meets the line x = 6.","ok":["x = 6"],"no":["x=−6","y=6","x=0"]}
{"id":"y10-0j6nu5h","unit":11,"s":"A","tag":"Advanced","q":"Write the equation of the horizontal asymptote of the graph of y = 1/x + 4.","a":"y=4","alts":[],"h":"When x is very large, 1/x is close to 0, so y is close to 4. The asymptote is y = 4.","ok":["y = 4"],"no":["y=−4","x=4","y=0"]}
{"id":"y10-10pylat","unit":11,"s":"A","tag":"Advanced","q":"Is the point (3, −4) inside, on or outside the circle x² + y² = 36?","a":"inside","alts":[],"h":"3² + (−4)² = 9 + 16 = 25. 25 is less than 36, so the point is inside the circle.","kind":"word","accept":["inside the circle","in"],"ok":["Inside"],"no":["on","outside"]}
{"id":"y10-0is1t0d","unit":11,"s":"A","tag":"Advanced","q":"The graph shows y = a/x. Use the graph to find a.","a":"3","alts":["a=3"],"h":"The graph passes through (1, 3), so a = 1 × 3 = 3. Check: it also passes through (3, 1).","fig":{"t":"grid","need":"R","read":true,"curves":[{"fn":"hyp","a":3,"h":0,"k":0}],"x":[-4,4],"y":[-4,4]},"ok":[],"no":["1","−3","9"]}
{"id":"y10-1jw59hq","unit":11,"s":"A","tag":"Advanced","q":"Which point is in the region y > 2x + 1?","a":"C","alts":[],"h":"Test each point. For (−1, 0): 2 × (−1) + 1 = −1, and 0 > −1 is true. (0, 1) and (1, 3) are on the line and (2, 4) is below it, so they are not in the region. So the answer is C: (−1, 0).","mc":["(0, 1)","(1, 3)","(−1, 0)","(2, 4)"],"ok":[],"no":[]}
{"id":"y10-0jyzf7a","unit":11,"s":"B","tag":"Advanced","q":"Write the equation of the circle with centre (−3, 2) and radius 5.","a":"(x + 3)² + (y − 2)² = 25","alts":["(y − 2)² + (x + 3)² = 25","(x + 3)² + (y − 2)² = 5²"],"h":"(x − h)² + (y − k)² = r² with h = −3, k = 2 and r = 5. x − (−3) = x + 3, and 5² = 25.","ok":["(x+3)^2+(y-2)^2=25"],"no":["(x − 3)² + (y + 2)² = 25","(x + 3)² + (y − 2)² = 5","(x + 3)² + (y + 2)² = 25"]}
{"id":"y10-1ijg89j","unit":11,"s":"B","tag":"Advanced","q":"The graph shows a circle. Use the graph to write its equation.","a":"(x − 1)² + (y − 2)² = 9","alts":["(y − 2)² + (x − 1)² = 9","(x − 1)² + (y − 2)² = 3²"],"h":"The circle goes from x = −2 to x = 4, and from y = −1 to y = 5. The centre is halfway, at (1, 2), and the radius is 3.","fig":{"t":"grid","need":"R","read":true,"pts":[{"n":"P","at":[-2,2],"dot":false},{"n":"Q","at":[4,2],"dot":false}],"circle":{"diam":["P","Q"]},"x":[-3,5],"y":[-2,6]},"ok":["(x-1)^2+(y-2)^2=9"],"no":["(x + 1)² + (y + 2)² = 9","(x − 1)² + (y − 2)² = 3","(x − 2)² + (y − 1)² = 9"]}
{"id":"y10-0hzfdte","unit":11,"s":"B","tag":"Advanced","q":"Find the centre of the circle x² + y² − 6x + 4y − 12 = 0.","a":"(3, −2)","alts":["(3, -2)"],"h":"Complete the squares: (x² − 6x + 9) + (y² + 4y + 4) = 12 + 9 + 4. So (x − 3)² + (y + 2)² = 25, and the centre is (3, −2).","ok":["(3,-2)"],"no":["(−3, 2)","(6, −4)","(3, 2)"]}
{"id":"y10-147281j","unit":11,"s":"B","tag":"Advanced","q":"Find the radius of the circle x² + y² + 8x − 2y + 8 = 0.","a":"3","alts":["r=3"],"h":"Complete the squares: (x² + 8x + 16) + (y² − 2y + 1) = −8 + 16 + 1. So (x + 4)² + (y − 1)² = 9, and r = 3.","ok":[],"no":["9","5","2√2"]}
{"id":"y10-1l3fxb8","unit":11,"s":"B","tag":"Advanced","q":"Find the x-intercept of the graph of y = 6/x − 2.","a":"3","alts":["x=3","(3, 0)"],"h":"Put y = 0: 6/x = 2, so x = 6 ÷ 2 = 3.","ok":["(3,0)"],"no":["−3","1/3","12"]}
{"id":"y10-0652qe4","unit":11,"s":"B","tag":"Advanced","q":"The graph of y = 1/x is moved 5 units to the right. Write the equation of the new graph.","a":"y=1/(x−5)","alts":["1/(x−5)"],"h":"To move a graph 5 units to the right, replace x with x − 5. The new vertical asymptote is x = 5.","ok":["y = 1/(x - 5)"],"no":["y=1/(x+5)","y=1/x−5","y=1/x+5"]}
{"id":"y10-1qqdzh4","unit":11,"s":"B","tag":"Advanced","q":"Find the x-coordinates of the points where the line y = x + 6 meets the parabola y = x².","a":"x=3 or x=−2","alts":["x=−2 or x=3","3 or −2"],"h":"At these points x² = x + 6. x² − x − 6 = 0 gives (x − 3)(x + 2) = 0. So x = 3 or x = −2.","ok":["-2, 3"],"no":["x=−3 or x=2","x=3","x=9 or x=4"]}
{"id":"y10-1w9pu2k","unit":11,"s":"B","tag":"Advanced","q":"The line y = x + 1 meets the circle x² + y² = 13 at two points. Find the point in the first quadrant.","a":"(2, 3)","alts":[],"h":"Put y = x + 1 into the circle: x² + (x + 1)² = 13, so x² + x − 6 = 0. x = 2 or x = −3. In the first quadrant x = 2 and y = 3.","ok":["(2,3)"],"no":["(−3, −2)","(3, 2)","(2, 1)"]}
{"id":"y10-1t8gwe4","unit":11,"s":"B","tag":"Advanced","q":"Find both points where the line y = x + 3 meets the hyperbola y = 4/x.","a":"(1, 4) and (−4, −1)","alts":["(−4, −1) and (1, 4)","(1, 4), (−4, −1)","(−4, −1), (1, 4)"],"h":"At these points x + 3 = 4/x, so x² + 3x − 4 = 0. (x − 1)(x + 4) = 0 gives x = 1 or x = −4. Use y = x + 3: the points are (1, 4) and (−4, −1).","ok":["(1,4) and (-4,-1)","(-4,-1),(1,4)"],"no":["(−1, 2) and (4, 7)","(1, 4)","(4, 1) and (−1, −4)"]}
{"id":"y10-0m2ndol","unit":11,"s":"B","tag":"Advanced","q":"The line in the graph is y = x + 1. Which inequality describes the shaded region?","a":"A","alts":[],"h":"The region is below the line, so y is less than x + 1. The line is dashed, so points on it are not in the region. Check (0, 0): 0 < 1 is true. So the answer is A: y < x + 1.","mc":["y < x + 1","y ≤ x + 1","y > x + 1","y ≥ x + 1"],"fig":{"t":"grid","need":"R","read":true,"shade":[{"eq":"y=x+1","side":"below"}],"lines":[{"eq":"y=x+1","dash":true}],"x":[-4,4],"y":[-4,4]},"ok":[],"no":[]}
{"id":"y10-0sbwu1q","unit":11,"s":"C","tag":"Advanced","q":"On a map, 1 unit is 1 metre. A sprinkler at the point (3, −2) waters every point up to 4 metres away. Write the equation of the circle at the edge of the watered area.","a":"(x − 3)² + (y + 2)² = 16","alts":["(y + 2)² + (x − 3)² = 16","(x − 3)² + (y + 2)² = 4²"],"h":"The centre is (3, −2) and the radius is 4. y − (−2) = y + 2, and 4² = 16.","ok":["(x-3)^2+(y+2)^2=16"],"no":["(x + 3)² + (y − 2)² = 16","(x − 3)² + (y + 2)² = 4","(x − 3)² + (y − 2)² = 16"]}
{"id":"y10-13numww","unit":11,"s":"C","tag":"Advanced","q":"On a plan, 1 unit is 1 metre. A garden bed covers the region x ≥ 0, y ≥ 0 and x + 2y ≤ 8. Find the area of the garden bed.","a":"16","alts":["16 m²"],"h":"The region is a triangle with corners (0, 0), (8, 0) and (0, 4). Area = 1/2 × 8 × 4 = 16 m².","ok":["16 m^2"],"no":["32","64","8"]}
{"id":"y10-0rxyinm","unit":11,"s":"C","tag":"Advanced","q":"On a map, 1 unit is 1 km. A phone tower at (0, 0) covers every point up to 10 km away. A straight road follows the line y = 6. Find the length of the road that is covered.","a":"16","alts":["16 km"],"h":"Put y = 6 into x² + y² = 100: x² = 64, so x = 8 or x = −8. The length is 8 − (−8) = 16 km.","ok":["16km"],"no":["8","64","20"]}
{"id":"y10-1pltuas","unit":11,"s":"C","tag":"Advanced","q":"On a map, 1 unit is 1 km. A radar at (−1, 2) can see every point up to 8 km away. A ship is at (5, 10). How far is the ship outside the edge of the radar circle?","a":"2","alts":["2 km"],"h":"Distance from the radar: √(6² + 8²) = √100 = 10 km. The radius is 8 km, so the ship is 10 − 8 = 2 km outside.","ok":["2km"],"no":["10","18","6"]}
{"id":"y10-0lmtqm8","unit":11,"s":"C","tag":"Advanced","q":"The points A(−1, 2) and B(5, 10) are the ends of a diameter of a circle. Write the equation of the circle.","a":"(x − 2)² + (y − 6)² = 25","alts":["(y − 6)² + (x − 2)² = 25","(x − 2)² + (y − 6)² = 5²"],"h":"The centre is the midpoint of AB: (2, 6). AB = √(6² + 8²) = 10, so the radius is 5.","ok":["(x-2)^2+(y-6)^2=25"],"no":["(x − 2)² + (y − 6)² = 100","(x + 2)² + (y + 6)² = 25","(x − 3)² + (y − 4)² = 25"]}
{"id":"y10-09br48x","unit":11,"s":"C","tag":"Advanced","q":"A ball is kicked from (0, 0) up a hill. The path of the ball is y = 6x − x² and the hill is the line y = 2x. Find the point where the ball lands on the hill.","a":"(4, 8)","alts":[],"h":"6x − x² = 2x gives 4x − x² = 0, so x(4 − x) = 0. x = 0 is the start, so x = 4 and y = 2 × 4 = 8.","ok":["(4,8)"],"no":["(0, 0)","(6, 0)","(8, 4)"]}
{"id":"y10-1kspeax","unit":11,"s":"C","tag":"Advanced","q":"The lines in the graph are y = x and x + y = 4. Which pair of inequalities describes the shaded region?","a":"B","alts":[],"h":"Test a point in the region, such as (0, 2). 2 ≥ 0, so y ≥ x. 0 + 2 ≤ 4, so x + y ≤ 4. So the answer is B: y ≥ x and x + y ≤ 4.","mc":["y ≤ x and x + y ≤ 4","y ≥ x and x + y ≤ 4","y ≥ x and x + y ≥ 4","y ≤ x and x + y ≥ 4"],"fig":{"t":"grid","need":"R","read":true,"shade":[{"eq":"y=x","side":"above"},{"eq":"y=-x+4","side":"below"}],"lines":[{"eq":"y=x"},{"eq":"y=-x+4"}],"x":[-3,5],"y":[-2,6]},"ok":[],"no":[]}
{"id":"y10-1w1mg19","unit":11,"s":"D","tag":"Advanced","q":"The line y = 3x + k touches the circle x² + y² = 10 at exactly one point. Find the two possible values of k.","a":"k=10 or k=−10","alts":["k=±10","±10"],"h":"Substitute: x² + (3x + k)² = 10, so 10x² + 6kx + k² − 10 = 0. One point means b² − 4ac = 0: 36k² − 40(k² − 10) = 0. So k² = 100 and k = ±10.","ok":["10, -10","k=-10 or k=10"],"no":["k=10","k=±√10","k=±100"]}
{"id":"y10-0rc7on9","unit":11,"s":"D","tag":"Advanced","q":"A circle passes through the points (0, 0), (6, 0) and (0, 8). Write its equation.","a":"(x − 3)² + (y − 4)² = 25","alts":["(y − 4)² + (x − 3)² = 25","(x − 3)² + (y − 4)² = 5²","x² + y² − 6x − 8y = 0"],"h":"The centre is the same distance from (0, 0) and (6, 0), so x = 3. In the same way y = 4. Radius² = 3² + 4² = 25.","ok":["(x-3)^2+(y-4)^2=25"],"no":["(x − 6)² + (y − 8)² = 100","(x + 3)² + (y + 4)² = 25","(x − 3)² + (y − 4)² = 5"]}
{"id":"y10-0ydmarf","unit":11,"s":"D","tag":"Advanced","q":"The line y = x − 1 cuts the circle x² + y² = 25 at A and B. Find the exact length of AB.","a":"7√2","alts":["AB=7√2"],"h":"x² + (x − 1)² = 25 gives x² − x − 12 = 0, so x = 4 or x = −3. The points are (4, 3) and (−3, −4). AB = √(7² + 7²) = 7√2.","ok":[],"no":["7","14","5√2"]}
{"id":"y10-0l82c2a","unit":11,"s":"D","tag":"Advanced","q":"The circle x² + y² − 10x + 6y + c = 0 has radius 4. Find c.","a":"18","alts":["c=18"],"h":"Complete the squares: (x − 5)² + (y + 3)² = 25 + 9 − c. This equals 4² = 16, so c = 34 − 16 = 18.","ok":[],"no":["−18","30","50"]}
{"id":"y10-006wc76","unit":11,"s":"D","tag":"Advanced","q":"The graph shows y = a/x + k. The dashed line is an asymptote. Use the graph to find a and k.","a":"a=2, k=1","alts":["k=1, a=2"],"h":"The horizontal asymptote is y = 1, so k = 1. The graph passes through (1, 3): 3 = a/1 + 1, so a = 2. Check (2, 2): 2/2 + 1 = 2.","fig":{"t":"grid","need":"R","read":true,"curves":[{"fn":"hyp","a":2,"h":0,"k":1}],"lines":[{"eq":"y=1","dash":true}],"x":[-4,4],"y":[-3,5]},"ok":["a=2 and k=1"],"no":["a=1, k=2","a=3, k=1","a=2, k=−1"]}
{"id":"y10-13xd649","unit":11,"s":"D","tag":"Advanced","q":"Find the exact area of the region given by x² + y² ≤ 16 and y ≥ x.","a":"8π","alts":["8π square units"],"h":"x² + y² ≤ 16 is a disc with radius 4 and area 16π. The line y = x passes through the centre, so it cuts the disc in half: 8π.","ok":[],"no":["16π","4π","8"]}
{"id":"y10-14upi68","unit":15,"s":"A","tag":"Core","q":"A letter is chosen at random from the word STATISTICS. Find the probability that it is not an S.","a":"7/10","alts":["0.7"],"h":"There are 10 letters and 3 of them are S. P(not S) = 1 − 3/10 = 7/10.","ok":[],"no":["3/10","7","4/5"]}
{"id":"y10-19xegfa","unit":15,"s":"A","tag":"Core","q":"P(A) = 0.35, P(B) = 0.4 and P(A ∩ B) = 0.15. Find P(A ∪ B).","a":"0.6","alts":["3/5"],"h":"P(A ∪ B) = P(A) + P(B) − P(A ∩ B) = 0.35 + 0.4 − 0.15 = 0.6.","ok":["0.60"],"no":["0.75","0.9","0.14"]}
{"id":"y10-0vjxltt","unit":15,"s":"A","tag":"Core","q":"Two dice are rolled and the numbers are added. Find the probability that the sum is at least 10.","a":"1/6","alts":["6/36"],"h":"Sum 10 has 3 outcomes, sum 11 has 2 and sum 12 has 1. That is 6 of 36 outcomes: 6/36 = 1/6.","ok":[],"no":["1/12","3/11","5/36"]}
{"id":"y10-1i5uwrt","unit":15,"s":"A","tag":"Advanced","q":"A die is rolled. Given that the number is odd, find the probability that it is greater than 2.","a":"2/3","alts":[],"h":"The odd numbers are 1, 3 and 5. Two of them, 3 and 5, are greater than 2. So the probability is 2/3.","ok":[],"no":["1/3","1/2","1/6"]}
{"id":"y10-0q02z68","unit":15,"s":"A","tag":"Advanced","q":"The two-way table shows the drinks chosen by 80 people. One person is chosen at random. Given that the person is a child, find the probability that the drink is hot.","a":"9/35","alts":[],"h":"Look only at the Child row. 9 of the 35 children chose a hot drink, so the probability is 9/35.","fig":{"t":"twoway","need":"R","corner":"","rows":["Adult","Child","Total"],"cols":["Hot","Cold","Total"],"cells":[[27,18,45],[9,26,35],[36,44,80]]},"ok":[],"no":["1/4","9/80","26/35"]}
{"id":"y10-01cjr3i","unit":15,"s":"A","tag":"Advanced","q":"A and B are independent events with P(A) = 0.3 and P(B) = 0.6. Find P(A | B).","a":"0.3","alts":["3/10"],"h":"A and B are independent, so B does not change the probability of A. P(A | B) = P(A) = 0.3.","ok":[],"no":["0.18","0.5","0.9"]}
{"id":"y10-1acsj7i","unit":15,"s":"A","tag":"Advanced","q":"P(A ∩ B) = 0.12 and P(B) = 0.4. Find P(A | B).","a":"0.3","alts":["3/10"],"h":"P(A | B) = P(A ∩ B) ÷ P(B) = 0.12 ÷ 0.4 = 0.3.","ok":[],"no":["0.048","0.52","0.28"]}
{"id":"y10-1hr06gb","unit":15,"s":"A","tag":"Core","q":"A bag has 7 red and 5 blue balls. One red ball is taken out and not put back. Find the probability that the next ball is red.","a":"6/11","alts":[],"h":"There are now 6 red balls and 11 balls in total, so the probability is 6/11.","ok":[],"no":["7/12","6/12","7/11"]}
{"id":"y10-0gfe6qi","unit":15,"s":"A","tag":"Core","q":"The tree diagram shows two spins of a wheel. Find the probability of winning both times.","a":"1/16","alts":["0.0625"],"h":"Multiply along the branches: 1/4 × 1/4 = 1/16.","fig":{"t":"tree","need":"R","br":[{"o":"Win","l":"1/4","br":[{"o":"Win","l":"1/4"},{"o":"Lose","l":"3/4"}]},{"o":"Lose","l":"3/4","br":[{"o":"Win","l":"1/4"},{"o":"Lose","l":"3/4"}]}]},"ok":[],"no":["1/2","1/8","3/16"]}
{"id":"y10-1ogj0w9","unit":15,"s":"A","tag":"Advanced","q":"One die is rolled. Which two events are mutually exclusive?","a":"D","alts":[],"h":"Mutually exclusive events cannot happen together. Greater than 4 is {5, 6} and less than 3 is {1, 2}, with no number in both. So the answer is D: Greater than 4; less than 3.","mc":["Even; prime","Less than 3; odd","Multiple of 3; even","Greater than 4; less than 3"],"ok":[],"no":[]}
{"id":"y10-0gcdu0z","unit":15,"s":"B","tag":"Advanced","q":"The Venn diagram shows how many of 50 people have a bike and how many have a car. One person is chosen at random. Given that the person has a car, find the probability that the person has a bike.","a":"2/5","alts":["12/30","0.4"],"h":"12 + 18 = 30 people have a car. 12 of them also have a bike. 12/30 = 2/5.","fig":{"t":"venn","need":"R","sets":["Bike","Car"],"n":{"a":11,"b":18,"ab":12,"out":9},"total":50},"ok":[],"no":["12/50","12/23","2/3"]}
{"id":"y10-1shnw8b","unit":15,"s":"B","tag":"Advanced","q":"P(A) = 0.45, P(B) = 0.5 and P(A ∪ B) = 0.75. Find P(A | B).","a":"0.4","alts":["2/5"],"h":"P(A ∩ B) = 0.45 + 0.5 − 0.75 = 0.2. P(A | B) = 0.2 ÷ 0.5 = 0.4.","ok":[],"no":["0.2","0.45","4/9"]}
{"id":"y10-0z97gjy","unit":15,"s":"B","tag":"Core","q":"A box has 6 milk chocolates and 4 dark chocolates. Two are eaten, one after the other. Find the probability that one of each type is eaten.","a":"8/15","alts":[],"h":"Milk then dark: 6/10 × 4/9 = 24/90. Dark then milk: 4/10 × 6/9 = 24/90. Add: 48/90 = 8/15.","ok":[],"no":["4/15","12/25","24/90"]}
{"id":"y10-0ct43kl","unit":15,"s":"B","tag":"Advanced","q":"P(A) = 0.4, P(B) = 0.25 and P(A ∩ B) = 0.1. Are A and B independent? Answer yes or no.","a":"yes","alts":[],"h":"P(A) × P(B) = 0.4 × 0.25 = 0.1. This equals P(A ∩ B), so A and B are independent.","kind":"word","accept":["y"],"ok":["Yes"],"no":["no"]}
{"id":"y10-0clb06l","unit":15,"s":"B","tag":"Core","q":"Two cards are drawn from a standard pack of 52 without replacement. Find the probability that both are hearts.","a":"1/17","alts":[],"h":"P(first heart) = 13/52 = 1/4. P(second heart) = 12/51 = 4/17. 1/4 × 4/17 = 1/17.","ok":[],"no":["1/16","1/2","4/17"]}
{"id":"y10-1rx7cui","unit":15,"s":"B","tag":"Advanced","q":"A coin is tossed 3 times. Given that there is at least one head, find the probability that all three are heads.","a":"1/7","alts":[],"h":"There are 8 outcomes, and 7 of them have at least one head. Only HHH has three heads, so the probability is 1/7.","ok":[],"no":["1/8","1/3","3/7"]}
{"id":"y10-0ptyjr0","unit":15,"s":"B","tag":"Core","q":"A bag has 5 red and 3 green balls. Two balls are taken without replacement. Find the missing probability on the tree diagram.","a":"3/7","alts":[],"h":"After a red ball is taken, there are 4 red and 3 green balls left. P(green) = 3/7.","fig":{"t":"tree","need":"R","br":[{"o":"Red","l":"5/8","br":[{"o":"Red","l":"4/7"},{"o":"Green","l":"?"}]},{"o":"Green","l":"3/8","br":[{"o":"Red","l":"5/7"},{"o":"Green","l":"2/7"}]}]},"ok":[],"no":["3/8","4/7","2/7"]}
{"id":"y10-08qv234","unit":15,"s":"B","tag":"Core","q":"A number from 1 to 25 is chosen at random. Find the probability that it is a multiple of 4 or a multiple of 6.","a":"8/25","alts":["0.32"],"h":"There are 6 multiples of 4 and 4 multiples of 6. 12 and 24 are in both lists. 6 + 4 − 2 = 8, so the probability is 8/25.","ok":[],"no":["2/5","2/25","6/25"]}
{"id":"y10-0haaqqd","unit":15,"s":"B","tag":"Core","q":"Two dice are rolled and the numbers are added. Find the probability that the sum is even or greater than 9.","a":"5/9","alts":["20/36"],"h":"18 outcomes have an even sum. 6 outcomes have a sum greater than 9, and 4 of these (sums 10 and 12) are even. 18 + 6 − 4 = 20, and 20/36 = 5/9.","ok":[],"no":["2/3","1/9","1/2"]}
{"id":"y10-1e5ktll","unit":15,"s":"B","tag":"Core","q":"A box has 2 gold and 3 silver coins. A coin is taken and put back, then a second coin is taken. Find the probability of at least one gold coin.","a":"16/25","alts":["0.64"],"h":"P(no gold) = 3/5 × 3/5 = 9/25. P(at least one gold) = 1 − 9/25 = 16/25.","ok":[],"no":["9/25","4/25","7/10"]}
{"id":"y10-0ta8bwf","unit":15,"s":"C","tag":"Advanced","q":"The probability of rain tomorrow is 0.3. The bus is late with probability 0.5 if it rains and 0.2 if it does not rain. Find the probability that the bus is late tomorrow.","a":"0.29","alts":["29/100"],"h":"Rain and late: 0.3 × 0.5 = 0.15. No rain and late: 0.7 × 0.2 = 0.14. Add: 0.15 + 0.14 = 0.29.","ok":[],"no":["0.7","0.15","0.35"]}
{"id":"y10-0c9b59e","unit":15,"s":"C","tag":"Advanced","q":"In a group of 90 students, 48 study French, 35 study German and 18 study neither. One student is chosen at random. Given that the student studies German, find the probability that the student also studies French.","a":"11/35","alts":[],"h":"90 − 18 = 72 students study at least one. Both: 48 + 35 − 72 = 11. So 11 of the 35 German students study French: 11/35.","ok":[],"no":["11/90","11/48","24/35"]}
{"id":"y10-1nvgy2j","unit":15,"s":"C","tag":"Advanced","q":"A netball player scores a goal with probability 0.6 on each shot. The shots are independent. Find the probability of at least one goal in 3 shots.","a":"0.936","alts":["117/125"],"h":"P(no goals) = 0.4 × 0.4 × 0.4 = 0.064. P(at least one goal) = 1 − 0.064 = 0.936.","ok":[],"no":["0.216","0.064","1.8"]}
{"id":"y10-0wz9fmx","unit":15,"s":"C","tag":"Advanced","q":"In a survey of 200 people, 120 have a pet and 90 live in a house. Having a pet and living in a house are independent. How many of the 200 people have a pet and live in a house?","a":"54","alts":["54 people"],"h":"P(pet and house) = 120/200 × 90/200 = 0.6 × 0.45 = 0.27. 0.27 × 200 = 54 people.","ok":[],"no":["0.27","10","105"]}
{"id":"y10-10b6l9o","unit":15,"s":"C","tag":"Advanced","q":"A team has 4 girls and 5 boys. Three different players are chosen at random. Find the probability that all three are girls.","a":"1/21","alts":[],"h":"4/9 × 3/8 × 2/7 = 24/504 = 1/21.","ok":[],"no":["64/729","4/9","1/3"]}
{"id":"y10-0fs1be5","unit":15,"s":"C","tag":"Advanced","q":"The Venn diagram shows the sports of 60 students. One student is chosen at random. Given that the student swims, find the probability that the student does exactly two sports.","a":"10/21","alts":[],"h":"8 + 4 + 6 + 3 = 21 students swim. 4 + 6 = 10 of them do exactly one other sport. So the probability is 10/21.","fig":{"t":"venn","need":"R","sets":["Tennis","Cricket","Swim"],"n":{"a":9,"b":11,"c":8,"ab":5,"ac":4,"bc":6,"abc":3,"out":14},"total":60},"ok":[],"no":["15/21","1/6","13/21"]}
{"id":"y10-0kjfcji","unit":15,"s":"C","tag":"Advanced","q":"100 cars were counted. 48 cars had 1 person, 30 had 2 people, 16 had 3 people and 6 had 4 people. Given that a car had more than 1 person, find the probability that it had 3 people.","a":"4/13","alts":["16/52"],"h":"100 − 48 = 52 cars had more than 1 person. 16 of these had 3 people. 16/52 = 4/13.","ok":[],"no":["4/25","16/48","11/26"]}
{"id":"y10-1lyp2sz","unit":15,"s":"D","tag":"Advanced","q":"Machine A makes 70% of the parts in a factory and machine B makes 30%. 2% of the parts from A and 6% of the parts from B are faulty. A part chosen at random is faulty. Find the probability that it came from machine B.","a":"9/16","alts":["0.5625"],"h":"A and faulty: 0.7 × 0.02 = 0.014. B and faulty: 0.3 × 0.06 = 0.018. P(B | faulty) = 0.018 ÷ (0.014 + 0.018) = 18/32 = 9/16.","ok":[],"no":["0.018","3/4","7/16"]}
{"id":"y10-05a1zgs","unit":15,"s":"D","tag":"Advanced","q":"A and B are independent events. P(A) = 0.4 and P(A ∪ B) = 0.7. Find P(B).","a":"0.5","alts":["1/2"],"h":"Let P(B) = b. Independent means P(A ∩ B) = 0.4b. So 0.4 + b − 0.4b = 0.7. Then 0.6b = 0.3 and b = 0.5.","ok":[],"no":["0.3","0.28","0.75"]}
{"id":"y10-1qxgefi","unit":15,"s":"D","tag":"Advanced","q":"A bag has n red balls and 4 blue balls. Two balls are taken at random without replacement. The probability that both are red is 1/3. Find n.","a":"6","alts":["n=6"],"h":"n/(n + 4) × (n − 1)/(n + 3) = 1/3, so 3n(n − 1) = (n + 4)(n + 3). This gives n² − 5n − 6 = 0, so (n − 6)(n + 1) = 0. n is positive, so n = 6.","ok":[],"no":["2","−1","10"]}
{"id":"y10-1r4jonu","unit":15,"s":"D","tag":"Advanced","q":"Two dice are rolled. Given that the sum is at least 9, find the probability that at least one die shows a 6.","a":"7/10","alts":["0.7"],"h":"There are 4 + 3 + 2 + 1 = 10 outcomes with a sum of 9, 10, 11 or 12. (4, 5), (5, 4) and (5, 5) have no 6. So 7 of the 10 outcomes have a 6.","ok":[],"no":["11/36","7/36","3/10"]}
{"id":"y10-11w4qtm","unit":15,"s":"D","tag":"Advanced","q":"P(A ∩ B) = 0.1, P(A | B) = 0.25 and P(B | A) = 0.5. Find P(A ∪ B).","a":"0.5","alts":["1/2"],"h":"P(B) = 0.1 ÷ 0.25 = 0.4 and P(A) = 0.1 ÷ 0.5 = 0.2. P(A ∪ B) = 0.2 + 0.4 − 0.1 = 0.5.","ok":[],"no":["0.6","0.75","0.65"]}
{"id":"y10-0gbx77u","unit":15,"s":"D","tag":"Advanced","q":"Nine cards are numbered 1 to 9. Three cards are taken at random without replacement and the numbers are multiplied. Find the probability that the product is even.","a":"37/42","alts":[],"h":"The product is odd only if all three numbers are odd. There are 5 odd cards: 5/9 × 4/8 × 3/7 = 5/42. So P(even) = 1 − 5/42 = 37/42.","ok":[],"no":["5/42","4/9","604/729"]}
{"id":"y10-1k9jgtn","unit":16,"s":"A","tag":"Advanced","q":"y is directly proportional to x, and y = 36 when x = 8. Find the constant of proportionality.","a":"4.5","alts":["9/2","k=4.5"],"h":"y = kx, so 36 = 8k and k = 36 ÷ 8 = 4.5.","ok":[],"no":["288","2/9","28"]}
{"id":"y10-0tdqk2i","unit":16,"s":"A","tag":"Advanced","q":"y is inversely proportional to x, and y = 15 when x = 4. Write the formula for y in terms of x.","a":"y=60/x","alts":["60/x","xy=60"],"h":"y = k/x, so k = xy = 4 × 15 = 60. The formula is y = 60/x.","ok":["y = 60/x"],"no":["y=60x","y=15x/4","y=x/60"]}
{"id":"y10-1dcyco6","unit":16,"s":"A","tag":"Advanced","q":"y ∝ x³, and y = 40 when x = 2. Find the constant of proportionality.","a":"5","alts":["k=5"],"h":"y = kx³, so 40 = k × 8 and k = 5.","ok":[],"no":["20","320","10"]}
{"id":"y10-0iww046","unit":16,"s":"A","tag":"Advanced","q":"y ∝ √x, and y = 12 when x = 16. Write the formula for y in terms of x.","a":"y=3√x","alts":["3√x"],"h":"y = k√x, so 12 = k × 4 and k = 3. The formula is y = 3√x.","ok":["y = 3√x"],"no":["y=3x","y=(3/4)x","y=48√x"]}
{"id":"y10-0mjhggc","unit":16,"s":"A","tag":"Advanced","q":"In which equation is y inversely proportional to x?","a":"B","alts":[],"h":"Inverse proportion means y = k/x, so the product xy is always the same number. xy = 8 is the same as y = 8/x. So the answer is B: xy = 8.","mc":["y = x/8","xy = 8","y = 8 − x","y = 8x"],"ok":[],"no":[]}
{"id":"y10-10ie9vu","unit":16,"s":"A","tag":"Advanced","q":"y ∝ x². The value of x is doubled. What number is y multiplied by?","a":"4","alts":[],"h":"y = kx². Replace x with 2x: k(2x)² = 4kx². So y is multiplied by 4.","ok":[],"no":["2","8","1/4"]}
{"id":"y10-0iqcsl5","unit":16,"s":"A","tag":"Advanced","q":"y ∝ 1/x. The value of x is multiplied by 3. What fraction is y multiplied by?","a":"1/3","alts":[],"h":"y = k/x. Replace x with 3x: k/(3x) = 1/3 × k/x. So y is multiplied by 1/3.","ok":[],"no":["3","1/9","9"]}
{"id":"y10-1sch23w","unit":16,"s":"A","tag":"Advanced","q":"p is directly proportional to q and to r. p = 60 when q = 4 and r = 5. Find the constant of proportionality.","a":"3","alts":["k=3"],"h":"p = kqr, so 60 = k × 4 × 5 = 20k and k = 3.","ok":[],"no":["1200","48","20/3"]}
{"id":"y10-1dhkswq","unit":16,"s":"A","tag":"Advanced","q":"When x = 2, 4 and 8, the values of y are 12, 6 and 3. Write a formula for y in terms of x.","a":"y=24/x","alts":["24/x","xy=24"],"h":"The product xy is 24 each time, so y is inversely proportional to x. y = 24/x.","ok":["y = 24/x"],"no":["y=6x","y=24x","y=14−x"]}
{"id":"y10-19log57","unit":16,"s":"A","tag":"Advanced","q":"a is inversely proportional to the square of b, and a = 5 when b = 2. Find the constant of proportionality.","a":"20","alts":["k=20"],"h":"a = k/b², so k = ab² = 5 × 4 = 20.","ok":[],"no":["10","5/4","100"]}
{"id":"y10-0tdw7f6","unit":16,"s":"B","tag":"Advanced","q":"y ∝ x², and y = 45 when x = 3. Find the positive value of x when y = 80.","a":"4","alts":["x=4"],"h":"45 = k × 9, so k = 5 and y = 5x². 80 = 5x² gives x² = 16, so x = 4.","ok":[],"no":["16","16/3","20"]}
{"id":"y10-0qa3bjm","unit":16,"s":"B","tag":"Advanced","q":"y is inversely proportional to the square of x, and y = 9 when x = 2. Find y when x = 6.","a":"1","alts":["y=1"],"h":"k = yx² = 9 × 4 = 36, so y = 36/x². When x = 6, y = 36/36 = 1.","ok":[],"no":["3","81","27"]}
{"id":"y10-0xe43vj","unit":16,"s":"B","tag":"Advanced","q":"y ∝ √x, and y = 20 when x = 25. Find x when y = 28.","a":"49","alts":["x=49"],"h":"20 = k × 5, so k = 4 and y = 4√x. 28 = 4√x gives √x = 7, so x = 49.","ok":[],"no":["7","35","112"]}
{"id":"y10-0fzf1nk","unit":16,"s":"B","tag":"Advanced","q":"The graph shows y against x². Use the graph to write a formula for y in terms of x.","a":"y=3x²","alts":["3x²"],"h":"The graph is a straight line through the origin, so y = kx². The gradient is k = 12 ÷ 4 = 3. The formula is y = 3x².","fig":{"t":"line","need":"R","x":{"from":0,"to":5,"step":1,"title":"x²"},"y":{"from":0,"to":15,"step":3,"title":"y"},"series":[{"pts":[[0,0],[5,15]]}]},"ok":["y=3x^2"],"no":["y=3x","y=12x²","y=x²/3"]}
{"id":"y10-0h4d520","unit":16,"s":"B","tag":"Advanced","q":"y is directly proportional to x and inversely proportional to z. y = 10 when x = 4 and z = 6. Find y when x = 8 and z = 5.","a":"24","alts":["y=24"],"h":"y = kx/z, so 10 = k × 4/6 and k = 15. When x = 8 and z = 5, y = 15 × 8/5 = 24.","ok":[],"no":["15","50/3","20"]}
{"id":"y10-06r315w","unit":16,"s":"B","tag":"Advanced","q":"a is directly proportional to b and to the square of c. a = 90 when b = 5 and c = 3. Write the formula for a in terms of b and c.","a":"a=2bc²","alts":["2bc²"],"h":"a = kbc², so 90 = k × 5 × 9 = 45k and k = 2. The formula is a = 2bc².","ok":["a=2bc^2","a=2c²b"],"no":["a=6bc","a=2bc","a=2b²c"]}
{"id":"y10-1ptthbx","unit":16,"s":"B","tag":"Advanced","q":"y ∝ √x. The value of x increases by 44%. Find the percentage increase in y.","a":"20","alts":["20%"],"h":"x is multiplied by 1.44, so y is multiplied by √1.44 = 1.2. This is an increase of 20%.","ok":[],"no":["44","22","1.2"]}
{"id":"y10-00rffg7","unit":16,"s":"B","tag":"Advanced","q":"y ∝ 1/x. The value of x decreases by 20%. Find the percentage increase in y.","a":"25","alts":["25%"],"h":"x is multiplied by 0.8, so y is multiplied by 1 ÷ 0.8 = 1.25. This is an increase of 25%.","ok":[],"no":["20","80","1.25"]}
{"id":"y10-1te7sei","unit":16,"s":"B","tag":"Advanced","q":"m ∝ n⁴, where m and n are positive. The value of m is multiplied by 81. What number is n multiplied by?","a":"3","alts":[],"h":"If n is multiplied by t, then m is multiplied by t⁴. t⁴ = 81 = 3⁴, so t = 3.","ok":[],"no":["81","9","20.25"]}
{"id":"y10-1cay0eu","unit":16,"s":"B","tag":"Advanced","q":"w is directly proportional to the square of x and inversely proportional to z. The value of x is tripled and the value of z is doubled. What number is w multiplied by?","a":"4.5","alts":["9/2"],"h":"w = kx²/z. The top is multiplied by 3² = 9 and the bottom by 2. So w is multiplied by 9 ÷ 2 = 4.5.","ok":[],"no":["1.5","18","9"]}
{"id":"y10-0y1oe1o","unit":16,"s":"C","tag":"Advanced","q":"The braking distance of a car is directly proportional to the square of its speed. The braking distance is 20 m at 50 km/h. Find the braking distance at 80 km/h.","a":"51.2","alts":["51.2 m"],"h":"d = kv². The speed is multiplied by 80/50 = 1.6, so the distance is multiplied by 1.6² = 2.56. 20 × 2.56 = 51.2 m.","ok":["51.2m"],"no":["32","50","128"]}
{"id":"y10-16ylfos","unit":16,"s":"C","tag":"Advanced","q":"The volume of a gas at a constant temperature is inversely proportional to its pressure. The volume is 600 cm³ when the pressure is 100 kPa. Find the volume when the pressure is 240 kPa.","a":"250","alts":["250 cm³"],"h":"V = k/P, so k = 600 × 100 = 60 000. V = 60 000 ÷ 240 = 250 cm³.","ok":["250 cm^3"],"no":["1440","460","25"]}
{"id":"y10-1xjcou4","unit":16,"s":"C","tag":"Advanced","q":"The brightness of a lamp is inversely proportional to the square of the distance from the lamp. The brightness is 48 units at a distance of 3 m. At what distance is the brightness 12 units?","a":"6","alts":["6 m"],"h":"The brightness is multiplied by 12/48 = 1/4, so the square of the distance is multiplied by 4. The distance is doubled: 2 × 3 = 6 m.","ok":["6m"],"no":["12","36","1.5"]}
{"id":"y10-1t9hv5e","unit":16,"s":"C","tag":"Advanced","q":"The time for one swing of a pendulum is directly proportional to the square root of its length. A pendulum 1 m long takes 2 seconds. Find the time for a pendulum 2.25 m long.","a":"3","alts":["3 seconds","3 s"],"h":"T = k√L and k = 2. T = 2 × √2.25 = 2 × 1.5 = 3 seconds.","ok":[],"no":["4.5","2.25","1.5"]}
{"id":"y10-0eroysa","unit":16,"s":"C","tag":"Advanced","q":"The time to paint houses is directly proportional to the number of houses and inversely proportional to the number of painters. 4 painters paint 2 houses in 6 days. How many days do 9 painters need to paint 6 houses?","a":"8","alts":["8 days"],"h":"T = kh/n, so 6 = k × 2/4 and k = 12. T = 12 × 6/9 = 8 days.","ok":[],"no":["18","4.5","40.5"]}
{"id":"y10-0dv9hby","unit":16,"s":"C","tag":"Advanced","q":"The price of a pizza is directly proportional to the square of its diameter. A pizza with a diameter of 20 cm costs $8. Find the price of a pizza with a diameter of 30 cm.","a":"18","alts":["$18"],"h":"The diameter is multiplied by 1.5, so the price is multiplied by 1.5² = 2.25. 8 × 2.25 = $18.","ok":["$18.00"],"no":["12","27","$12"]}
{"id":"y10-1esyk2r","unit":16,"s":"C","tag":"Advanced","q":"The resistance of a wire is directly proportional to its length and inversely proportional to the square of its diameter. A wire 100 m long with a diameter of 2 mm has a resistance of 3 ohms. Find the resistance of a wire 150 m long with a diameter of 3 mm.","a":"2","alts":["2 ohms"],"h":"The length is multiplied by 1.5 and the diameter by 1.5. The resistance is multiplied by 1.5 ÷ 1.5² = 2/3. 3 × 2/3 = 2 ohms.","ok":[],"no":["3","4.5","6.75"]}
{"id":"y10-0fz2x53","unit":16,"s":"D","tag":"Advanced","q":"y ∝ 1/x². The value of x decreases by 20%. Find the percentage increase in y.","a":"56.25","alts":["56.25%"],"h":"x is multiplied by 0.8, so y is multiplied by 1 ÷ 0.8² = 1 ÷ 0.64 = 1.5625. This is an increase of 56.25%.","ok":[],"no":["40","36","25"]}
{"id":"y10-0ay9lvl","unit":16,"s":"D","tag":"Advanced","q":"The gravity on a planet is directly proportional to its mass and inversely proportional to the square of its radius. Gravity on Earth is 9.8 m/s². A planet has 8 times the mass of Earth and 2 times its radius. Find the gravity on this planet, in m/s².","a":"19.6","alts":["19.6 m/s²"],"h":"The mass makes gravity 8 times as big. The radius divides it by 2² = 4. So gravity is 9.8 × 8 ÷ 4 = 19.6 m/s².","ok":[],"no":["39.2","78.4","4.9"]}
{"id":"y10-0p2g76o","unit":16,"s":"D","tag":"Advanced","q":"y is the sum of two parts. One part is directly proportional to x and the other part is inversely proportional to x. y = 7 when x = 1, and y = 8 when x = 2. Write the formula for y in terms of x.","a":"y=3x+4/x","alts":["3x+4/x","y=4/x+3x"],"h":"y = ax + b/x. The two facts give a + b = 7 and 2a + b/2 = 8. Double the second: 4a + b = 16. Subtract: 3a = 9, so a = 3 and b = 4.","ok":["y = 3x + 4/x"],"no":["y=4x+3/x","y=7x","y=3x+4x"]}
{"id":"y10-1nq1x26","unit":16,"s":"D","tag":"Advanced","q":"y is directly proportional to the square of x, and x is inversely proportional to z. y = 8 when z = 3. Find y when z = 2.","a":"18","alts":["y=18"],"h":"x ∝ 1/z, so x² ∝ 1/z² and y = k/z². k = 8 × 9 = 72. When z = 2, y = 72/4 = 18.","ok":[],"no":["12","32/9","16/3"]}
{"id":"y10-1iz7baq","unit":16,"s":"D","tag":"Advanced","q":"The height of a cylinder with a fixed volume is inversely proportional to the square of its radius. The radius increases by 25%. Find the percentage decrease in the height.","a":"36","alts":["36%"],"h":"The radius is multiplied by 1.25, so the height is multiplied by 1 ÷ 1.25² = 0.64. This is a decrease of 36%.","ok":[],"no":["64","25","50"]}
{"id":"y10-0qenymk","unit":16,"s":"D","tag":"Advanced","q":"The value of a diamond is directly proportional to the square of its mass. A diamond worth $6400 is cut into two pieces with masses in the ratio 3 : 5. Find the total loss in value.","a":"3000","alts":["$3000","$3 000"],"h":"The pieces have 3/8 and 5/8 of the mass, so they are worth 9/64 and 25/64 of $6400. That is $900 + $2500 = $3400. The loss is 6400 − 3400 = $3000.","ok":["$3,000"],"no":["3400","0","1600"]}
{"id":"y10-0h4neyv","unit":18,"s":"A","tag":"Core","q":"Find the lower quartile of 3, 5, 8, 9, 12, 14, 20.","a":"5","alts":["Q1=5"],"h":"The median is 9. Leave it out. The lower half is 3, 5, 8, and its middle value is 5.","ok":[],"no":["4","8","9","6.5"]}
{"id":"y10-0zopb2c","unit":18,"s":"A","tag":"Core","q":"Find the upper quartile of 4, 7, 9, 10, 13, 15, 19, 24.","a":"17","alts":["Q3=17"],"h":"There are 8 values, so the upper half is 13, 15, 19, 24. Its median is (15 + 19) ÷ 2 = 17.","ok":[],"no":["15","19","11.5","8"]}
{"id":"y10-1vigkgk","unit":18,"s":"A","tag":"Core","q":"The lower quartile of a data set is 17.5 and the upper quartile is 31. Find the interquartile range.","a":"13.5","alts":["IQR=13.5","27/2"],"h":"IQR = upper quartile − lower quartile = 31 − 17.5 = 13.5.","ok":[],"no":["48.5","24.25","−13.5","14.5"]}
{"id":"y10-11g7v3r","unit":18,"s":"A","tag":"Core","q":"The box plot shows the ages of the members of a club. Find the median age.","a":"35","alts":["35 years"],"h":"The line inside the box shows the median. It is at 35.","fig":{"t":"box","need":"R","from":0,"to":80,"step":5,"every":2,"title":"Age (years)","plots":[{"v":[10,20,35,50,75]}]},"ok":[],"no":["40","20","50","42.5"]}
{"id":"y10-0jcxx6b","unit":18,"s":"A","tag":"Core","q":"The box plot shows the marks of a class in a test. The dot is an outlier. Find the range of the marks.","a":"65","alts":["65 marks"],"h":"The range uses every mark, so the outlier counts. The lowest mark is 25 and the highest is 90. Range = 90 − 25 = 65.","fig":{"t":"box","need":"R","from":20,"to":100,"step":5,"every":2,"title":"Mark","plots":[{"v":[45,60,70,80,90],"out":[25]}]},"ok":[],"no":["45","20","90","35"]}
{"id":"y10-0w1ltjt","unit":18,"s":"A","tag":"Core","q":"About what percentage of the values in a large data set are inside the box of its box plot?","a":"50","alts":["50%"],"h":"The box goes from the lower quartile to the upper quartile. It holds the middle half of the data, which is 50%.","ok":[],"no":["25","75","100"]}
{"id":"y10-1buuk61","unit":18,"s":"A","tag":"Core","q":"All four data sets have a mean of 6. Which data set has the largest standard deviation?","a":"D","alts":[],"h":"The standard deviation is large when the values are far from the mean. The values 1, 2, 10 and 11 are the furthest from 6. So the answer is D: 1, 2, 10, 11.","mc":["6, 6, 6, 6","5, 6, 6, 7","4, 5, 7, 8","1, 2, 10, 11"],"ok":[],"no":[]}
{"id":"y10-0wumau6","unit":18,"s":"A","tag":"Core","q":"Find the standard deviation of 5, 7, 7, 9, 12. Use σ on your calculator and give your answer correct to 1 decimal place.","a":"2.4","alts":["σ=2.4"],"h":"The mean is 8. The squares of the differences from the mean are 9, 1, 1, 1 and 16. Their mean is 28 ÷ 5 = 5.6. σ = √5.6 = 2.4 to 1 decimal place.","ok":[],"no":["2.6","2.37","5.6","2"]}
{"id":"y10-139fzna","unit":18,"s":"A","tag":"Core","q":"The scatter plot shows the temperature and the number of hot drinks sold on 10 days. Which words describe the relationship between them?","a":"B","alts":[],"h":"The points go down from left to right, so the relationship is negative: on warmer days, fewer hot drinks are sold. The points are close to a straight line, so it is strong. So the answer is B: strong and negative.","mc":["strong and positive","strong and negative","weak and positive","no relationship"],"fig":{"t":"scatter","need":"R","x":{"from":10,"to":30,"step":2,"title":"Temperature (°C)"},"y":{"from":0,"to":80,"step":10,"title":"Hot drinks sold"},"pts":[[10,70],[12,70],[14,60],[16,60],[18,50],[20,40],[22,40],[24,30],[26,20],[28,20]]},"ok":[],"no":[]}
{"id":"y10-0jhc1pe","unit":18,"s":"A","tag":"Core","q":"The line of best fit for a scatter plot is y = 3x + 12. Use it to predict y when x = 8.","a":"36","alts":["y=36"],"h":"Replace x with 8: y = 3 × 8 + 12 = 24 + 12 = 36.","ok":[],"no":["23","60","50"]}
{"id":"y10-0ixdgtl","unit":18,"s":"B","tag":"Core","q":"The stem-and-leaf plot shows 13 values. Find the interquartile range.","a":"15.5","alts":["IQR=15.5"],"h":"The median is the 7th value, 35. Leave it out. The lower half has 6 values, so Q1 = (26 + 29) ÷ 2 = 27.5. The upper half gives Q3 = (42 + 44) ÷ 2 = 43. IQR = 43 − 27.5 = 15.5.","fig":{"t":"stemleaf","need":"R","rows":[["2","1 4 6 9"],["3","0 3 5 5 8"],["4","2 4 7"],["5","1"]],"key":"2 | 1 = 21"},"ok":[],"no":["30","13","35","16"]}
{"id":"y10-0uwhxql","unit":18,"s":"B","tag":"Core","q":"The table shows the number of goals a team scored in each of 20 games. Find the interquartile range.","a":"2","alts":["2 goals","IQR=2"],"h":"There are 20 values in order. Q1 is halfway between the 5th and 6th values: both are 1. Q3 is halfway between the 15th and 16th values: both are 3. IQR = 3 − 1 = 2.","fig":{"t":"freqtable","need":"R","head":["Goals","Number of games"],"rows":[[0,3],[1,5],[2,6],[3,4],[4,2]]},"ok":[],"no":["4","3","1","2.5"]}
{"id":"y10-1ewq146","unit":18,"s":"B","tag":"Core","q":"The box plots show the test marks of two classes. How much greater is the interquartile range of Class B than the interquartile range of Class A?","a":"15","alts":["15 marks"],"h":"The length of the box is the IQR. Class A: 70 − 50 = 20. Class B: 80 − 45 = 35. The difference is 35 − 20 = 15.","fig":{"t":"box","need":"R","from":20,"to":100,"step":5,"every":2,"title":"Mark","plots":[{"l":"Class A","v":[40,50,60,70,85]},{"l":"Class B","v":[30,45,65,80,95]}]},"ok":[],"no":["5","20","35","10"]}
{"id":"y10-0rehrq4","unit":18,"s":"B","tag":"Advanced","q":"An outlier is a value more than 1.5 × IQR above the upper quartile or below the lower quartile. The lower quartile is 20 and the upper quartile is 32. A value is an outlier if it is greater than what number?","a":"50","alts":[],"h":"IQR = 32 − 20 = 12, and 1.5 × 12 = 18. The upper limit is 32 + 18 = 50.","ok":[],"no":["44","18","38","2"]}
{"id":"y10-1d0lraz","unit":18,"s":"B","tag":"Advanced","q":"Use the 1.5 × IQR rule. How many outliers are in the data set 2, 14, 15, 17, 18, 20, 21, 30?","a":"2","alts":[],"h":"Q1 = (14 + 15) ÷ 2 = 14.5 and Q3 = (20 + 21) ÷ 2 = 20.5, so IQR = 6 and 1.5 × 6 = 9. The limits are 14.5 − 9 = 5.5 and 20.5 + 9 = 29.5. The outliers are 2 and 30.","ok":[],"no":["1","0","3"]}
{"id":"y10-0ap4oom","unit":18,"s":"B","tag":"Core","q":"The dot plot shows the marks of a group of students in a quiz. Which words describe the shape of the data?","a":"C","alts":[],"h":"Most marks are high, and the long tail is on the left. A tail on the left means that the data is negatively skewed. So the answer is C: negatively skewed.","mc":["symmetric","positively skewed","negatively skewed","evenly spread"],"fig":{"t":"dotplot","need":"R","from":1,"to":8,"step":1,"counts":{"2":1,"4":1,"5":2,"6":3,"7":6,"8":5},"title":"Quiz mark"},"ok":[],"no":[]}
{"id":"y10-13fwc0h","unit":18,"s":"B","tag":"Core","q":"The table shows the ratings that 10 people gave a film. Find the standard deviation of the ratings. Use σ on your calculator and give your answer correct to 1 decimal place.","a":"1.6","alts":["σ=1.6"],"h":"The mean is 30 ÷ 10 = 3. The sum of frequency × (rating − 3)² is 12 + 1 + 0 + 1 + 12 = 26. σ = √(26 ÷ 10) = √2.6 = 1.6 to 1 decimal place.","fig":{"t":"freqtable","need":"R","head":["Rating","Number of people"],"rows":[[1,3],[2,1],[3,2],[4,1],[5,3]]},"ok":[],"no":["1.7","2.6","3","1.61","1.4"]}
{"id":"y10-0kx6483","unit":18,"s":"B","tag":"Core","q":"A data set has a mean of 20 and a standard deviation of 4. The number 6 is added to every value. Find the new standard deviation.","a":"4","alts":["σ=4"],"h":"Every value moves up by 6, and so does the mean. The distances from the mean do not change, so the standard deviation is still 4.","ok":[],"no":["10","26","24"]}
{"id":"y10-035kfkm","unit":18,"s":"B","tag":"Core","q":"The mean of a data set is 64 and the standard deviation is 7.5. What is the largest value that is within two standard deviations of the mean?","a":"79","alts":[],"h":"Go up two standard deviations from the mean: 64 + 2 × 7.5 = 64 + 15 = 79.","ok":[],"no":["71.5","49","66","86.5"]}
{"id":"y10-068oo3l","unit":18,"s":"B","tag":"Core","q":"A test has a mean of 62 and a standard deviation of 8. A student scored 74. How many standard deviations above the mean is this score?","a":"1.5","alts":["3/2"],"h":"The score is 74 − 62 = 12 above the mean. 12 ÷ 8 = 1.5.","ok":[],"no":["12","9.25","0.67","4"]}
{"id":"y10-0m113gb","unit":18,"s":"C","tag":"Core","q":"The graph shows the sales of a shop for 8 quarters. Quarters 1 to 4 are in Year 1, and quarters 5 to 8 are in Year 2. Find the percentage increase from the first quarter of Year 1 to the first quarter of Year 2.","a":"25","alts":["25%"],"h":"Compare quarter 1 with quarter 5. Sales go from $40 000 to $50 000. The increase is 10 ÷ 40 = 0.25, which is 25%.","fig":{"t":"line","need":"R","x":{"from":0,"to":8,"step":1,"title":"Quarter"},"y":{"from":0,"to":100,"step":10,"title":"Sales ($ thousands)"},"series":[{"pts":[[1,40],[2,60],[3,70],[4,50],[5,50],[6,70],[7,90],[8,60]]}]},"ok":[],"no":["10","20","50","125"]}
{"id":"y10-1atwchk","unit":18,"s":"C","tag":"Core","q":"A student scored 71 in Maths and 80 in English. In Maths, the class mean was 62 and the standard deviation was 6. In English, the class mean was 72 and the standard deviation was 8. In which subject did the student do better, compared with the class?","a":"Maths","alts":[],"h":"Maths: (71 − 62) ÷ 6 = 1.5 standard deviations above the mean. English: (80 − 72) ÷ 8 = 1 standard deviation above the mean. The Maths result is better.","kind":"word","accept":["Mathematics","in Maths","Math"],"ok":["maths"],"no":["English"]}
{"id":"y10-1gmbqfm","unit":18,"s":"C","tag":"Core","q":"The scatter plot shows the hours of study (x) and the test mark (y) of 9 students, with a line of best fit. Use two points on the line to write its equation.","a":"y=5x+40","alts":["5x+40"],"h":"The line passes through (0, 40) and (4, 60). The gradient is (60 − 40) ÷ (4 − 0) = 5. The y-intercept is 40. So y = 5x + 40.","fig":{"t":"scatter","need":"R","x":{"from":0,"to":10,"step":1,"title":"Hours of study (x)"},"y":{"from":0,"to":100,"step":10,"title":"Test mark (y)"},"pts":[[1,50],[2,40],[3,60],[4,60],[5,60],[6,80],[7,70],[8,80],[9,90]],"fit":[[0,40],[10,90]]},"ok":["y = 5x + 40","y=40+5x"],"no":["y=10x+40","y=40x+5","y=5x","y=5x+50"]}
{"id":"y10-100qgrx","unit":18,"s":"C","tag":"Core","q":"A line of best fit passes through the points (4, 31) and (10, 49). Use the line to predict y when x = 8.","a":"43","alts":["y=43"],"h":"The gradient is (49 − 31) ÷ (10 − 4) = 3. y − 31 = 3(x − 4), so y = 3x + 19. When x = 8, y = 24 + 19 = 43.","ok":[],"no":["40","24","55","46"]}
{"id":"y10-1mpbkw2","unit":18,"s":"C","tag":"Core","q":"A scatter plot shows the ages and heights of children from 5 to 12 years old. The line of best fit is used to predict the height of a person who is 16 years old. Is this interpolation or extrapolation?","a":"extrapolation","alts":[],"h":"16 is outside the ages in the data (5 to 12). A prediction outside the data is extrapolation. It is less reliable, because the trend may change.","kind":"word","accept":["extrapolating"],"ok":["Extrapolation"],"no":["interpolation"]}
{"id":"y10-085b7ue","unit":18,"s":"C","tag":"Core","q":"The box plot shows the masses of 80 apples. About how many of the apples have a mass of more than 130 g?","a":"60","alts":["60 apples"],"h":"130 g is the lower quartile. About 75% of the apples are above it. 75% of 80 = 60.","fig":{"t":"box","need":"R","from":100,"to":200,"step":10,"every":2,"title":"Mass (g)","plots":[{"v":[110,130,150,160,190]}]},"ok":[],"no":["20","40","75","50"]}
{"id":"y10-1cebu5k","unit":18,"s":"C","tag":"Core","q":"A data set is 3, 6, 7, 7, 8, 8, 9, 9, 10, 13. How many of these values are within one standard deviation of the mean?","a":"8","alts":["8 values"],"h":"The mean is 80 ÷ 10 = 8, and σ is about 2.5. One standard deviation from the mean goes from 5.5 to 10.5. All the values except 3 and 13 are in this interval, so there are 8.","ok":[],"no":["6","7","10","2.5"]}
{"id":"y10-1u9org2","unit":18,"s":"D","tag":"Advanced","q":"The values 3, 8, x, 14, 18, 21, y, 30 are in order. The lower quartile is 9.5 and the interquartile range is 13.5. Find x and y.","a":"x=11, y=25","alts":["x=11 and y=25","y=25, x=11"],"h":"The lower half is 3, 8, x, 14, so (8 + x) ÷ 2 = 9.5 and x = 11. The upper quartile is 9.5 + 13.5 = 23. The upper half is 18, 21, y, 30, so (21 + y) ÷ 2 = 23 and y = 25.","ok":["x = 11, y = 25"],"no":["x=25, y=11","x=11, y=23","x=9.5, y=23"]}
{"id":"y10-1cbh07a","unit":18,"s":"D","tag":"Advanced","q":"The values 4, 4, x, x have a standard deviation of 3, and x is greater than 4. Find x.","a":"10","alts":["x=10"],"h":"The mean is halfway between 4 and x. Every value is (x − 4) ÷ 2 from the mean, so σ = (x − 4) ÷ 2. This is 3, so x − 4 = 6 and x = 10.","ok":[],"no":["7","13","16"]}
{"id":"y10-1o2uam2","unit":18,"s":"D","tag":"Advanced","q":"A teacher changes every mark in a test: each mark is multiplied by a, and then b is added. The mean changes from 56 to 65, and the standard deviation changes from 10 to 12. A student had 71 marks before the change. Find the new mark.","a":"83","alts":["83 marks"],"h":"71 is (71 − 56) ÷ 10 = 1.5 standard deviations above the old mean. The new mark is also 1.5 standard deviations above the new mean: 65 + 1.5 × 12 = 83.","ok":[],"no":["80","85.2","82","86"]}
{"id":"y10-0pgvj7y","unit":18,"s":"D","tag":"Advanced","q":"The values 11, 14, 15, 17, 18, 20, 23, x are in order, and x is a whole number. Use the 1.5 × IQR rule. Find the smallest value of x that is an outlier.","a":"33","alts":["x=33"],"h":"Q1 = (14 + 15) ÷ 2 = 14.5 and Q3 = (20 + 23) ÷ 2 = 21.5. They do not depend on x. IQR = 7, and 21.5 + 1.5 × 7 = 32. An outlier must be greater than 32, so the smallest value is 33.","ok":[],"no":["32","24","34","31"]}
{"id":"y10-1i1m5zp","unit":18,"s":"D","tag":"Advanced","q":"A data set has 8 values. The mean is 20 and the standard deviation is 3. The value 20 is added to the data set. Find the new standard deviation, correct to 1 decimal place.","a":"2.8","alts":["σ=2.8"],"h":"The sum of the squares of the differences is 8 × 3² = 72. The new value is equal to the mean, so the mean stays 20 and the sum stays 72. Now there are 9 values: σ = √(72 ÷ 9) = √8 = 2.8 to 1 decimal place.","ok":[],"no":["3","2.7","2.83","8"]}
{"id":"y10-1x0mtgk","unit":18,"s":"D","tag":"Advanced","q":"A scatter plot shows hours of screen time each day (x) and test marks (y). The line of best fit passes through (2, 64) and (8, 46). A student with 5 hours of screen time scored 60. How many marks above the predicted mark is this?","a":"5","alts":["5 marks"],"h":"The gradient is (46 − 64) ÷ (8 − 2) = −3, so y = −3x + 70. When x = 5, the predicted mark is −15 + 70 = 55. The student is 60 − 55 = 5 marks above it.","ok":[],"no":["55","−5","25","3"]}
{"id":"y10-0vcuu59","unit":17,"s":"A","tag":"Advanced","q":"Find the degree of the polynomial 7 − 2x³ + 5x.","a":"3","alts":[],"h":"The degree is the highest power of x. The highest power is x³, so the degree is 3.","ok":[],"no":["−2","7","2"]}
{"id":"y10-07lc522","unit":17,"s":"A","tag":"Advanced","q":"Find the leading coefficient of 4x² − 9x⁵ + x.","a":"−9","alts":[],"h":"The leading term is the term with the highest power, −9x⁵. Its coefficient is −9.","ok":[],"no":["4","9","5"]}
{"id":"y10-1xhgao4","unit":17,"s":"A","tag":"Advanced","q":"Find the constant term of (x − 3)(x² + 4) when it is expanded.","a":"−12","alts":[],"h":"The constant term comes from the two numbers: −3 × 4 = −12.","ok":[],"no":["12","1","4"]}
{"id":"y10-1cds7tm","unit":17,"s":"A","tag":"Advanced","q":"P(x) = x³ − 4x + 7. Find P(−2).","a":"7","alts":["P(−2)=7"],"h":"Replace x with −2: (−2)³ − 4 × (−2) + 7 = −8 + 8 + 7 = 7.","ok":[],"no":["−9","23","−1"]}
{"id":"y10-0mxldgp","unit":17,"s":"A","tag":"Advanced","q":"P(x) = 2x³ − x² + 4 and Q(x) = x³ + 5x² − x. Find P(x) + Q(x).","a":"3x³+4x²−x+4","alts":[],"h":"Collect like terms: 2x³ + x³ = 3x³ and −x² + 5x² = 4x². So P(x) + Q(x) = 3x³ + 4x² − x + 4.","ok":["3x^3+4x^2-x+4","4−x+4x²+3x³"],"no":["3x³+6x²−x+4","x³−6x²+x+4"]}
{"id":"y10-0jjew0z","unit":17,"s":"A","tag":"Advanced","q":"P(x) = x⁴ + 3x² − 5 and Q(x) = x⁴ − 2x² + x. Find P(x) − Q(x).","a":"5x²−x−5","alts":[],"h":"Change every sign in Q(x): x⁴ + 3x² − 5 − x⁴ + 2x² − x = 5x² − x − 5.","ok":["5x^2-x-5"],"no":["x²+x−5","5x²+x−5","2x⁴+x²+x−5"]}
{"id":"y10-1rk5zkm","unit":17,"s":"A","tag":"Advanced","q":"Which expression is a polynomial?","a":"C","alts":[],"h":"Every power of x must be a whole number. In 5x³ − √2 x the powers are 3 and 1. A coefficient can be a surd. So the answer is C: 5x³ − √2 x.","mc":["3/x + 2","√x − 1","5x³ − √2 x","2<sup>x</sup> + x"],"ok":[],"no":[]}
{"id":"y10-1mvgbl9","unit":17,"s":"A","tag":"Advanced","q":"Solve (x − 4)(x + 1)(x + 6) = 0.","a":"x=4, x=−1 or x=−6","alts":[],"h":"One of the factors must be 0. x − 4 = 0, x + 1 = 0 or x + 6 = 0, so x = 4, −1 or −6.","ok":["−6, −1, 4","x=-1 or x=4 or x=-6"],"no":["x=−4, x=1 or x=6","x=4 or x=−1"]}
{"id":"y10-09zeyj9","unit":17,"s":"A","tag":"Advanced","q":"P(x) has degree 3 and Q(x) has degree 4. Find the degree of P(x) × Q(x).","a":"7","alts":[],"h":"Multiply the leading terms: x³ × x⁴ = x⁷. Add the degrees: 3 + 4 = 7.","ok":[],"no":["12","4","1"]}
{"id":"y10-006d0bn","unit":17,"s":"A","tag":"Advanced","q":"Find the y-intercept of the graph of y = (x − 2)(x + 3)(x + 5).","a":"−30","alts":["y=−30","(0, −30)"],"h":"Put x = 0: y = (−2) × 3 × 5 = −30.","ok":[],"no":["30","6","0"]}
{"id":"y10-0nj8hvy","unit":17,"s":"B","tag":"Advanced","q":"Expand and simplify (x + 2)(x² − 3x + 4).","a":"x³−x²−2x+8","alts":[],"h":"x(x² − 3x + 4) = x³ − 3x² + 4x and 2(x² − 3x + 4) = 2x² − 6x + 8. Add them: x³ − x² − 2x + 8.","ok":["x^3-x^2-2x+8"],"no":["x³+8","x³−x²+10x+8","x³−5x²−2x+8"]}
{"id":"y10-06yebb7","unit":17,"s":"B","tag":"Advanced","q":"P(x) = x³ − 2x² + ax + 6 and P(3) = 0. Find a.","a":"−5","alts":["a=−5"],"h":"P(3) = 27 − 18 + 3a + 6 = 15 + 3a. This is 0, so 3a = −15 and a = −5.","ok":[],"no":["5","−15","−3"]}
{"id":"y10-0zlh8j9","unit":17,"s":"B","tag":"Advanced","q":"P(x) = x³ + 4x − 1 and Q(x) = x² − 2x + 5. Find 2P(x) − 3Q(x).","a":"2x³−3x²+14x−17","alts":[],"h":"2P(x) = 2x³ + 8x − 2 and 3Q(x) = 3x² − 6x + 15. Subtract every term: 2x³ − 3x² + 8x + 6x − 2 − 15 = 2x³ − 3x² + 14x − 17.","ok":["2x^3-3x^2+14x-17"],"no":["2x³−3x²+2x−17","2x³−3x²+2x+13","2x³−3x²+14x+13"]}
{"id":"y10-1cxp3vt","unit":17,"s":"B","tag":"Advanced","q":"Factorise x³ − 9x completely.","a":"x(x−3)(x+3)","alts":["(x−3)(x+3)x","(x+3)(x−3)x","(x−3)x(x+3)","(x+3)x(x−3)"],"h":"Take out x: x(x² − 9). Then use the difference of two squares: x(x − 3)(x + 3).","ok":["x(x+3)(x-3)"],"no":["x(x²−9)","(x−3)(x+3)","x(x−9)"]}
{"id":"y10-1t455an","unit":17,"s":"B","tag":"Advanced","q":"Factorise x³ + 2x² − 15x completely.","a":"x(x+5)(x−3)","alts":["(x+5)(x−3)x","(x−3)(x+5)x","(x+5)x(x−3)","(x−3)x(x+5)"],"h":"Take out x: x(x² + 2x − 15). Two numbers with product −15 and sum 2 are 5 and −3. So x(x + 5)(x − 3).","ok":["x(x-3)(x+5)"],"no":["x(x−5)(x+3)","x(x²+2x−15)"]}
{"id":"y10-0td5k77","unit":17,"s":"B","tag":"Advanced","q":"Solve x³ − 6x² + 8x = 0.","a":"x=0, x=2 or x=4","alts":[],"h":"Take out x: x(x² − 6x + 8) = x(x − 2)(x − 4) = 0. So x = 0, 2 or 4. Do not divide by x, because you lose x = 0.","ok":["0, 2, 4","x=4 or x=2 or x=0"],"no":["x=2 or x=4","x=0, x=−2 or x=−4"]}
{"id":"y10-1otw1n2","unit":17,"s":"B","tag":"Advanced","q":"Use the graph of y = x³ − 4x to solve x³ − 4x > 0.","a":"−2<x<0 or x>2","alts":[],"h":"Find where the graph is above the x-axis. It is above the axis between x = −2 and x = 0, and again to the right of x = 2.","fig":{"t":"grid","need":"R","read":true,"x":[-3,3],"y":[-4,4],"curves":[{"fn":"poly","a":1,"z":[-2,0,2]}]},"ok":["x>2 or -2<x<0","0>x>−2 or x>2"],"no":["x>2","x<−2 or 0<x<2","−2<x<2","−2≤x≤0 or x≥2"]}
{"id":"y10-0k7o87o","unit":17,"s":"B","tag":"Advanced","q":"What does the graph of y = (x − 3)²(x + 1) do at x = 3?","a":"B","alts":[],"h":"The factor (x − 3) is squared, so y has the same sign on both sides of x = 3. The graph touches the axis and turns back. So the answer is B: It touches the x-axis but does not cross it.","mc":["It crosses the x-axis","It touches the x-axis but does not cross it","It does not meet the x-axis","It crosses the y-axis"],"ok":[],"no":[]}
{"id":"y10-1aicrwb","unit":17,"s":"B","tag":"Advanced","q":"Find the coefficient of x² in the expansion of (x² + 3x − 2)(2x² − x + 5).","a":"−2","alts":[],"h":"Find the pairs that give x²: x² × 5 = 5x², 3x × (−x) = −3x² and −2 × 2x² = −4x². The total is 5 − 3 − 4 = −2.","ok":[],"no":["2","6","12"]}
{"id":"y10-17md4ed","unit":17,"s":"B","tag":"Advanced","q":"Expand and simplify (x³ − 2)(x³ + 5).","a":"x⁶+3x³−10","alts":[],"h":"x³ × x³ = x⁶. The middle terms are 5x³ − 2x³ = 3x³. The last term is −2 × 5 = −10.","ok":["x^6+3x^3-10"],"no":["x⁹+3x³−10","x⁶−3x³−10","x⁶−10"]}
{"id":"y10-16x01fd","unit":17,"s":"C","tag":"Advanced","q":"A rectangular sheet of card is 20 cm by 12 cm. A square of side x cm is cut from each corner, and the sides are folded up to make an open box. Find the volume of the box in expanded form.","a":"4x³−64x²+240x","alts":["V=4x³−64x²+240x"],"h":"The box is (20 − 2x) by (12 − 2x) by x. V = x(20 − 2x)(12 − 2x) = x(240 − 64x + 4x²) = 4x³ − 64x² + 240x.","ok":["4x^3-64x^2+240x","240x−64x²+4x³"],"no":["x³−32x²+240x","4x²−64x+240","4x³+64x²+240x"]}
{"id":"y10-0kdt1tm","unit":17,"s":"C","tag":"Advanced","q":"The sketch shows the graph of y = a(x + 2)(x − 1)(x − 3). It passes through (0, 3). Find a.","a":"1/2","alts":["0.5","a=1/2"],"h":"Put x = 0 and y = 3: 3 = a × 2 × (−1) × (−3) = 6a. So a = 3 ÷ 6 = 1/2.","fig":{"t":"grid","need":"H","style":"sketch","x":[-3,4],"y":[-4,5],"pts":[{"l":"(0, 3)","at":[0,3]}],"curves":[{"fn":"poly","a":0.5,"z":[-2,1,3]}]},"ok":[],"no":["2","18","−1/2"]}
{"id":"y10-17rw61s","unit":17,"s":"C","tag":"Advanced","q":"The product of three consecutive whole numbers is 24 times the middle number. The middle number is greater than 0. Find the middle number.","a":"5","alts":[],"h":"Call the middle number n. (n − 1)n(n + 1) = 24n, so n³ − 25n = 0 and n(n − 5)(n + 5) = 0. n is greater than 0, so n = 5.","ok":[],"no":["4","25","−5"]}
{"id":"y10-10qej30","unit":17,"s":"C","tag":"Advanced","q":"The height of a roller-coaster track is y = 0.1x(x − 4)(x − 9) metres, for 0 ≤ x ≤ 9. For which values of x is the track below ground level (y < 0)?","a":"4<x<9","alts":[],"h":"The zeros are 0, 4 and 9. Test a value in each part: x = 1 gives y > 0, and x = 5 gives y = 0.1 × 5 × 1 × (−4) < 0. So the track is below ground level for 4 < x < 9.","ok":["x>4 and x<9","9>x>4"],"no":["0<x<4","4≤x≤9","x<4 or x>9"]}
{"id":"y10-1348dtx","unit":17,"s":"C","tag":"Advanced","q":"The graph of a monic cubic polynomial touches the x-axis at x = 2 and crosses it at x = −5. Write its equation in factorised form.","a":"y=(x−2)²(x+5)","alts":["y=(x−2)(x−2)(x+5)"],"h":"The graph touches at x = 2, so (x − 2) is a squared factor. It crosses at x = −5, so (x + 5) is a factor. Monic means that the leading coefficient is 1.","ok":["y=(x+5)(x-2)^2","(x+5)(x−2)²"],"no":["y=(x−2)(x+5)","y=(x+2)²(x−5)","y=(x−2)(x+5)²"]}
{"id":"y10-0w1wjn7","unit":17,"s":"C","tag":"Advanced","q":"The graph of y = x³ + ax² + b passes through (1, 2) and (2, 18). Find a and b.","a":"a=3, b=−2","alts":["a=3 and b=−2"],"h":"(1, 2) gives 1 + a + b = 2, so a + b = 1. (2, 18) gives 8 + 4a + b = 18, so 4a + b = 10. Subtract: 3a = 9, so a = 3 and b = −2.","ok":["b=-2, a=3"],"no":["a=−2, b=3","a=3, b=2"]}
{"id":"y10-09gpkt0","unit":17,"s":"C","tag":"Advanced","q":"The volume of a box is (x³ + 3x² − 10x) cm³. The height is x cm and the width is (x − 2) cm. Find an expression for the length.","a":"x+5","alts":["(x+5) cm"],"h":"Divide by x: x² + 3x − 10. This factorises as (x − 2)(x + 5). So the length is (x + 5) cm.","ok":["5+x"],"no":["x−5","x+2","x²+3x−10"]}
{"id":"y10-09hec5c","unit":17,"s":"D","tag":"Advanced","q":"Solve x³ − 2x² − 5x + 10 = 0. Give exact answers.","a":"x=2 or x=±√5","alts":["x=2, x=√5 or x=−√5"],"h":"Group in pairs: x²(x − 2) − 5(x − 2) = (x − 2)(x² − 5) = 0. So x = 2, or x² = 5 and x = ±√5.","ok":["√5, −√5, 2","x=±√5 or x=2"],"no":["x=2 or x=√5","x=2 or x=±5","x=2"]}
{"id":"y10-1f5b4id","unit":17,"s":"D","tag":"Advanced","q":"P(x) = x³ + ax² + bx + 8, P(−1) = 0 and P(2) = 0. Find a and b.","a":"a=−5, b=2","alts":["a=−5 and b=2"],"h":"P(−1) = −1 + a − b + 8 = 0, so a − b = −7. P(2) = 8 + 4a + 2b + 8 = 0, so 2a + b = −8. Add: 3a = −15, so a = −5 and b = 2.","ok":["b=2, a=-5"],"no":["a=5, b=−2","a=2, b=−5"]}
{"id":"y10-0cgamhl","unit":17,"s":"D","tag":"Advanced","q":"Solve (x − 1)²(x + 3) > 0.","a":"−3<x<1 or x>1","alts":["x>−3, x≠1","x>−3 and x≠1","x>−3 except x=1"],"h":"(x − 1)² is positive except at x = 1, where it is 0. So we need x + 3 > 0 and x ≠ 1. The solution is −3 < x < 1 or x > 1.","ok":["x>1 or -3<x<1"],"no":["x>−3","x>1","−3<x<1","x<−3"]}
{"id":"y10-173dkpe","unit":17,"s":"D","tag":"Advanced","q":"How many different real solutions does x³(x − 2)²(x² + 4) = 0 have?","a":"2","alts":[],"h":"x³ = 0 gives x = 0. (x − 2)² = 0 gives x = 2. x² + 4 = 0 has no real solution. So there are 2 different solutions.","ok":[],"no":["3","4","7","5"]}
{"id":"y10-18b4qd3","unit":17,"s":"D","tag":"Advanced","q":"The graph of y = x³ is translated 2 units to the left and 3 units down. Write the equation of the new graph in expanded form.","a":"y=x³+6x²+12x+5","alts":[],"h":"The new equation is y = (x + 2)³ − 3. (x + 2)³ = x³ + 6x² + 12x + 8. Subtract 3: y = x³ + 6x² + 12x + 5.","ok":["x^3+6x^2+12x+5"],"no":["y=x³−6x²+12x−11","y=x³+5","y=x³+6x²+12x+11"]}
{"id":"y10-1yv00pr","unit":17,"s":"D","tag":"Advanced","q":"The sketch shows a cubic graph. It touches the x-axis at (−1, 0), crosses it at (2, 0), and has y-intercept −1. Find y when x = 4.","a":"25","alts":["y=25"],"h":"The equation is y = a(x + 1)²(x − 2). Put x = 0: −1 = a × 1 × (−2), so a = 1/2. When x = 4, y = 1/2 × 25 × 2 = 25.","fig":{"t":"grid","need":"H","style":"sketch","x":[-3,3],"y":[-3,4],"pts":[{"l":"(−1, 0)","at":[-1,0]},{"l":"(2, 0)","at":[2,0]}],"curves":[{"fn":"poly","a":0.5,"z":[-1,-1,2]}]},"ok":[],"no":["50","−25","10"]}
{"id":"y10-0tnedf7","unit":19,"s":"A","tag":"Advanced","q":"Which quadrant is the angle 250° in: first, second, third or fourth?","a":"third","alts":[],"h":"The third quadrant is from 180° to 270°. 250° is between them.","kind":"word","accept":["3","3rd","third quadrant","Q3","quadrant 3","III"],"ok":[],"no":["second","fourth","2"]}
{"id":"y10-1smc477","unit":19,"s":"A","tag":"Advanced","q":"Which value is negative?","a":"D","alts":[],"h":"130° is in the second quadrant. Only sine is positive there, so cos 130° is negative. So the answer is D: cos 130°.","mc":["sin 160°","cos 310°","tan 200°","cos 130°"],"ok":[],"no":[]}
{"id":"y10-02mel2q","unit":19,"s":"A","tag":"Advanced","q":"Find the related acute angle for 325°.","a":"35°","alts":["35"],"h":"325° is in the fourth quadrant. The related angle is 360° − 325° = 35°.","ok":[],"no":["55°","145°","−35°"]}
{"id":"y10-0d1myam","unit":19,"s":"A","tag":"Advanced","q":"Find the value of sin 270°.","a":"−1","alts":[],"h":"At 270° the point on the unit circle is (0, −1). Sine is the y-coordinate, so sin 270° = −1.","ok":[],"no":["1","0"]}
{"id":"y10-0v00i2c","unit":19,"s":"A","tag":"Advanced","q":"Find the exact value of tan 225°.","a":"1","alts":[],"h":"225° is in the third quadrant, where tan is positive. The related angle is 225° − 180° = 45°. tan 45° = 1.","ok":[],"no":["−1","√2/2"]}
{"id":"y10-0twvfjl","unit":19,"s":"A","tag":"Advanced","q":"Find the exact value of sin 210°.","a":"−1/2","alts":["−0.5"],"h":"210° is in the third quadrant, where sine is negative. The related angle is 30°. So sin 210° = −sin 30° = −1/2.","ok":[],"no":["1/2","−√3/2"]}
{"id":"y10-1k6nfa9","unit":19,"s":"A","tag":"Advanced","q":"Find the exact value of cos 330°.","a":"√3/2","alts":[],"h":"330° is in the fourth quadrant, where cosine is positive. The related angle is 30°. So cos 330° = cos 30° = √3/2.","ok":["sqrt(3)/2"],"no":["−√3/2","1/2"]}
{"id":"y10-0mb2sm5","unit":19,"s":"A","tag":"Advanced","q":"Write sin 200° as the sine of an acute angle, with the correct sign.","a":"−sin 20°","alts":["−sin 20","−sin(20°)","−sin(20)"],"h":"200° is in the third quadrant, where sine is negative. The related angle is 200° − 180° = 20°. So sin 200° = −sin 20°.","ok":["-sin20°"],"no":["sin 20°","−sin 70°"]}
{"id":"y10-1xuiabf","unit":19,"s":"A","tag":"Advanced","q":"P is the point on the unit circle at an angle of 120°, as shown. Find the exact coordinates of P.","a":"(−1/2, √3/2)","alts":["(−0.5, √3/2)","−1/2, √3/2"],"h":"P is (cos 120°, sin 120°). The related angle is 60°. In the second quadrant cosine is negative and sine is positive, so P is (−1/2, √3/2).","fig":{"t":"circle","need":"H","centre":"O","axes":1,"pts":{"P":120},"sector":{"from":0,"to":120,"l":"120°"}},"ok":["(-1/2,√3/2)"],"no":["(1/2, √3/2)","(−√3/2, 1/2)","(√3/2, −1/2)"]}
{"id":"y10-08af011","unit":19,"s":"A","tag":"Advanced","q":"Find the greatest value of y = 5 sin x.","a":"5","alts":["y=5"],"h":"The greatest value of sin x is 1. So the greatest value of 5 sin x is 5 × 1 = 5.","ok":[],"no":["1","90","−5"]}
{"id":"y10-1gcej1a","unit":19,"s":"B","tag":"Advanced","q":"Find the exact value of tan 300°.","a":"−√3","alts":[],"h":"300° is in the fourth quadrant, where tan is negative. The related angle is 60°. So tan 300° = −tan 60° = −√3.","ok":["-sqrt(3)"],"no":["√3","−√3/3","−1/√3"]}
{"id":"y10-1yrlmqb","unit":19,"s":"B","tag":"Advanced","q":"Find the exact value of cos(−45°).","a":"√2/2","alts":["1/√2"],"h":"−45° is in the fourth quadrant, where cosine is positive. The related angle is 45°. So cos(−45°) = cos 45° = √2/2.","ok":["sqrt(2)/2"],"no":["−√2/2","−1/√2"]}
{"id":"y10-1aan4r8","unit":19,"s":"B","tag":"Advanced","q":"Find the exact value of sin 420°.","a":"√3/2","alts":[],"h":"Take away one full turn: 420° − 360° = 60°. So sin 420° = sin 60° = √3/2.","ok":["sqrt(3)/2"],"no":["−√3/2","1/2"]}
{"id":"y10-0e83hgw","unit":19,"s":"B","tag":"Advanced","q":"Solve cos x = 1/2 for 0° ≤ x ≤ 360°.","a":"x=60° or x=300°","alts":["60,300"],"h":"The related angle is 60°. Cosine is positive in the first and fourth quadrants. So x = 60° or x = 360° − 60° = 300°.","ok":["300°, 60°","x=60 or x=300","x=60,300"],"no":["x=60°","x=60° or x=120°","x=30° or x=330°"]}
{"id":"y10-09qv9cl","unit":19,"s":"B","tag":"Advanced","q":"Solve tan x = −1 for 0° ≤ x ≤ 360°.","a":"x=135° or x=315°","alts":["135,315"],"h":"The related angle is 45°. Tan is negative in the second and fourth quadrants. So x = 180° − 45° = 135° or x = 360° − 45° = 315°.","ok":["315°, 135°","x=135 or x=315","x=135,315"],"no":["x=45° or x=225°","x=−45°","x=135°"]}
{"id":"y10-0d96mp5","unit":19,"s":"B","tag":"Advanced","q":"Solve sin x = −√3/2 for 0° ≤ x ≤ 360°.","a":"x=240° or x=300°","alts":["240,300"],"h":"The related angle is 60°. Sine is negative in the third and fourth quadrants. So x = 180° + 60° = 240° or x = 360° − 60° = 300°.","ok":["300°, 240°","x=240 or x=300","x=240,300"],"no":["x=60° or x=120°","x=210° or x=330°","x=240°"]}
{"id":"y10-1skagk0","unit":19,"s":"B","tag":"Advanced","q":"Use the graph of y = cos x to solve cos x = −0.5 for 0° ≤ x ≤ 360°.","a":"x=120° or x=240°","alts":["120,240"],"h":"Find −0.5 on the y-axis and go across to the curve. The curve is at −0.5 when x = 120° and when x = 240°.","fig":{"t":"trig","need":"R","y":[-1,1,0.5],"curves":[{"fn":"cos"}]},"ok":["240°, 120°","x=120 or x=240","x=120,240"],"no":["x=60° or x=300°","x=120°","x=150° or x=210°"]}
{"id":"y10-0eylbiz","unit":19,"s":"B","tag":"Advanced","q":"A full turn is 2π radians, so 180° = π radians. Write 150° in radians, in terms of π.","a":"5π/6","alts":["5π/6 radians"],"h":"Multiply by π/180: 150 × π/180 = 150π/180 = 5π/6.","ok":["5pi/6"],"no":["6π/5","150π","5/6"]}
{"id":"y10-0meng3w","unit":19,"s":"B","tag":"Advanced","q":"π radians = 180°. Write 7π/4 radians in degrees.","a":"315°","alts":["315"],"h":"Replace π with 180°: 7 × 180° ÷ 4 = 315°.","ok":[],"no":["630","45","102.9"]}
{"id":"y10-0pwhx38","unit":19,"s":"B","tag":"Advanced","q":"Solve cos x = 0.35 for 0° ≤ x ≤ 360°. Give answers to the nearest degree.","a":"x=70° or x=290°","alts":["70,290"],"h":"The calculator gives cos⁻¹ 0.35 ≈ 70°. Cosine is also positive in the fourth quadrant, so the other answer is 360° − 70° = 290°.","ok":["290°, 70°","70 and 290"],"no":["x=70°","x=70° or x=110°","x=69.5° or x=290.5°"]}
{"id":"y10-01jfad7","unit":19,"s":"C","tag":"Advanced","q":"A Ferris wheel turns through x degrees from its lowest point. The height of a seat is h = 12 − 10 cos x metres. Find the height of the seat when x = 120.","a":"17","alts":["17 m","h=17"],"h":"cos 120° = −1/2. So h = 12 − 10 × (−1/2) = 12 + 5 = 17 m.","ok":[],"no":["7","20.66","1"]}
{"id":"y10-0vcpld5","unit":19,"s":"C","tag":"Advanced","q":"The depth of water in a harbour is d = 5 + 2 sin(30t)° metres, where t is the number of hours after midnight. Find the first time t when the depth is 4 metres.","a":"7","alts":["t=7","7 hours"],"h":"5 + 2 sin(30t)° = 4, so sin(30t)° = −1/2. The first angle after 0° with this sine is 210°. 30t = 210, so t = 7.","ok":[],"no":["1","11","−1","210"]}
{"id":"y10-1iyn8xj","unit":19,"s":"C","tag":"Advanced","q":"A seat on a wheel turns through x degrees from its lowest point. Its height is h = 12 − 10 cos x metres. Find the two values of x, from 0° to 360°, when the height is 7 metres.","a":"x=60° or x=300°","alts":["60,300"],"h":"12 − 10 cos x = 7, so 10 cos x = 5 and cos x = 1/2. The related angle is 60°. So x = 60° or x = 300°.","ok":["300°, 60°","x=60 or x=300","x=60,300"],"no":["x=60°","x=120° or x=240°"]}
{"id":"y10-1jovdv6","unit":19,"s":"C","tag":"Advanced","q":"The graph shows y = a sin x + c. Find a and c. (a is greater than 0.)","a":"a=3, c=1","alts":["a=3 and c=1"],"h":"The greatest value is 4 and the least value is −2. The middle is (4 + (−2)) ÷ 2 = 1, so c = 1. The graph goes 3 above and 3 below the middle, so a = 3.","fig":{"t":"trig","need":"R","y":[-3,5,1],"curves":[{"fn":"sin","a":3,"c":1}]},"ok":["c=1, a=3"],"no":["a=4, c=−2","a=1, c=3","a=6, c=1"]}
{"id":"y10-13t0bi0","unit":19,"s":"C","tag":"Advanced","q":"sin 35° = 0.574, correct to 3 decimal places. Use this value to find sin 325°, correct to 3 decimal places.","a":"−0.574","alts":[],"h":"325° is in the fourth quadrant, where sine is negative. The related angle is 360° − 325° = 35°. So sin 325° = −sin 35° = −0.574.","ok":[],"no":["0.574","0.426","−0.819"]}
{"id":"y10-0yxbz2w","unit":19,"s":"C","tag":"Advanced","q":"A full circle has an angle of 2π radians at the centre. A sector has radius 6 cm and an angle of π/3 radians. Find the length of its arc, in terms of π.","a":"2π","alts":["2π cm"],"h":"The sector is π/3 ÷ 2π = 1/6 of the circle. The circumference is 2 × π × 6 = 12π cm. The arc is 12π ÷ 6 = 2π cm.","ok":["2pi"],"no":["6π","12π","2","π/3"]}
{"id":"y10-01ushyk","unit":19,"s":"C","tag":"Advanced","q":"P is a point on the unit circle in the second quadrant. The y-coordinate of P is 0.6. Find the x-coordinate of P.","a":"−0.8","alts":["−4/5","x=−0.8"],"h":"x² + 0.6² = 1, so x² = 0.64 and x = 0.8 or −0.8. In the second quadrant x is negative, so x = −0.8.","ok":[],"no":["0.8","0.4","−0.4","0.64"]}
{"id":"y10-1n9xpgh","unit":19,"s":"D","tag":"Advanced","q":"Solve 4 cos² x = 3 for 0° ≤ x ≤ 360°.","a":"x=30°, x=150°, x=210° or x=330°","alts":["30,150,210,330"],"h":"cos² x = 3/4, so cos x = √3/2 or cos x = −√3/2. The related angle is 30°, and there is an answer in every quadrant: 30°, 150°, 210° and 330°.","ok":["330°, 210°, 150°, 30°","x=30 or x=150 or x=210 or x=330","x=30,150,210,330"],"no":["x=30° or x=330°","x=60°, x=120°, x=240° or x=300°","x=30°"]}
{"id":"y10-0rnyoem","unit":19,"s":"D","tag":"Advanced","q":"Solve 2 sin² x − sin x − 1 = 0 for 0° ≤ x ≤ 360°.","a":"x=90°, x=210° or x=330°","alts":["90,210,330"],"h":"Factorise: (2 sin x + 1)(sin x − 1) = 0. sin x = −1/2 gives x = 210° or 330°. sin x = 1 gives x = 90°.","ok":["330°, 210°, 90°","x=90 or x=210 or x=330","x=90,210,330"],"no":["x=210° or x=330°","x=90°","x=30°, x=150° or x=270°"]}
{"id":"y10-0dgo4sf","unit":19,"s":"D","tag":"Advanced","q":"Solve sin x = √3 cos x for 0° ≤ x ≤ 360°.","a":"x=60° or x=240°","alts":["60,240"],"h":"Divide both sides by cos x: tan x = √3. The related angle is 60°, and tan is positive in the first and third quadrants. So x = 60° or x = 240°.","ok":["240°, 60°","x=60 or x=240","x=60,240"],"no":["x=60°","x=30° or x=210°","x=60° or x=120°"]}
{"id":"y10-0sdiium","unit":19,"s":"D","tag":"Advanced","q":"sin θ = 5/13 and θ is between 90° and 180°. Find the exact value of tan θ.","a":"−5/12","alts":["tan θ=−5/12"],"h":"cos² θ = 1 − 25/169 = 144/169. In the second quadrant cosine is negative, so cos θ = −12/13. tan θ = sin θ ÷ cos θ = −5/12.","ok":[],"no":["5/12","−12/5","12/13"]}
{"id":"y10-1ii81m1","unit":19,"s":"D","tag":"Advanced","q":"How many solutions does sin 2x = 1/2 have for 0° ≤ x ≤ 360°?","a":"4","alts":[],"h":"When x goes from 0° to 360°, 2x goes from 0° to 720°, which is two full turns. sin 2x = 1/2 has 2 solutions in each turn, so there are 4: x = 15°, 75°, 195° and 255°.","ok":[],"no":["2","1","8"]}
{"id":"y10-12iohab","unit":19,"s":"D","tag":"Advanced","q":"Solve 2 cos x + 1 = 0 for 0 ≤ x ≤ 2π. Give answers in radians, in terms of π.","a":"x=2π/3 or x=4π/3","alts":[],"h":"cos x = −1/2. The related angle is 60° = π/3. Cosine is negative in the second and third quadrants. So x = π − π/3 = 2π/3 or x = π + π/3 = 4π/3.","ok":["4π/3, 2π/3","x=2pi/3 or x=4pi/3"],"no":["x=120° or x=240°","x=2π/3","x=π/3 or x=5π/3"]}
{"id":"y10-1ev2tdm","unit":20,"s":"A","tag":"Advanced","q":"f(x) = 3x² − 4. Find f(−2).","a":"8","alts":["f(−2)=8"],"h":"Replace x with −2: 3 × (−2)² − 4 = 3 × 4 − 4 = 8.","ok":[],"no":["−16","32","−10"]}
{"id":"y10-1i58bvv","unit":20,"s":"A","tag":"Advanced","q":"f(x) = 5 − 2x. Find x if f(x) = −7.","a":"6","alts":["x=6"],"h":"5 − 2x = −7, so −2x = −12 and x = 6.","ok":[],"no":["19","1","−6"]}
{"id":"y10-09yd3mz","unit":20,"s":"A","tag":"Advanced","q":"Find the domain of y = √(x − 6).","a":"x≥6","alts":[],"h":"You cannot take the square root of a negative number. So x − 6 ≥ 0, which gives x ≥ 6.","ok":["x>=6","6≤x"],"no":["x>6","x≥−6","x≤6","y≥6"]}
{"id":"y10-0znsml4","unit":20,"s":"A","tag":"Advanced","q":"For which value of x is y = 4/(x + 5) not defined?","a":"−5","alts":["x=−5"],"h":"The denominator cannot be 0. x + 5 = 0 when x = −5.","ok":[],"no":["5","0","4"]}
{"id":"y10-1dednzf","unit":20,"s":"A","tag":"Advanced","q":"Find the range of y = x² + 3.","a":"y≥3","alts":["f(x)≥3"],"h":"x² is never negative. Its least value is 0, so the least value of y is 3. The range is y ≥ 3.","ok":["y>=3","3≤y"],"no":["y>3","x≥3","y≤3"]}
{"id":"y10-04faa3o","unit":20,"s":"A","tag":"Advanced","q":"Find the domain of y = log₅(x − 2).","a":"x>2","alts":[],"h":"You can only take the logarithm of a positive number. So x − 2 > 0, which gives x > 2.","ok":["2<x"],"no":["x≥2","x>0","x>−2"]}
{"id":"y10-0f7x67x","unit":20,"s":"A","tag":"Advanced","q":"Which equation is not a function?","a":"C","alts":[],"h":"The graph of x² + y² = 16 is a circle. A vertical line can cut it twice, so one x-value can have two y-values. So the answer is C: x² + y² = 16.","mc":["y = x³ − 1","y = 1/x","x² + y² = 16","y = √x"],"ok":[],"no":[]}
{"id":"y10-1vneyqh","unit":20,"s":"A","tag":"Advanced","q":"g(x) = 2<sup>x</sup>. Find g(−3).","a":"1/8","alts":["0.125","g(−3)=1/8"],"h":"2<sup>−3</sup> = 1/2³ = 1/8.","ok":[],"no":["−8","−6","8"]}
{"id":"y10-0mglt1a","unit":20,"s":"A","tag":"Advanced","q":"The point (3, 5) is on the graph of y = f(x). Which point must be on the graph of y = f(x) + 2?","a":"(3, 7)","alts":["3, 7"],"h":"Adding 2 moves every point up 2 units. (3, 5) moves to (3, 7).","ok":["(3,7)"],"no":["(5, 5)","(1, 5)","(3, 3)"]}
{"id":"y10-1fn3sci","unit":20,"s":"A","tag":"Advanced","q":"The graph of y = g(x) passes through (−2, 6). Find the matching point on the graph of y = −g(x).","a":"(−2, −6)","alts":["−2, −6"],"h":"y = −g(x) is a reflection in the x-axis. The y-value changes sign, so (−2, 6) goes to (−2, −6).","ok":["(-2,-6)"],"no":["(2, 6)","(2, −6)","(6, −2)"]}
{"id":"y10-0cvt722","unit":20,"s":"B","tag":"Advanced","q":"f(x) = x² − 4x. Find f(a + 1) in expanded form.","a":"a²−2a−3","alts":[],"h":"Replace x with a + 1: (a + 1)² − 4(a + 1) = a² + 2a + 1 − 4a − 4 = a² − 2a − 3.","ok":["a^2-2a-3"],"no":["a²−4a+1","a²−2a+5","a²−3"]}
{"id":"y10-0zy691b","unit":20,"s":"B","tag":"Advanced","q":"k(x) = x² − 6x. Find the values of x for which k(x) = 16.","a":"x=8 or x=−2","alts":[],"h":"x² − 6x − 16 = 0, so (x − 8)(x + 2) = 0. So x = 8 or x = −2.","ok":["-2, 8"],"no":["x=8","x=−8 or x=2","160"]}
{"id":"y10-1dusl14","unit":20,"s":"B","tag":"Advanced","q":"Find the domain of y = √(25 − x²).","a":"−5≤x≤5","alts":[],"h":"25 − x² ≥ 0, so x² ≤ 25. This is true from −5 to 5. The graph is the top half of a circle with radius 5.","ok":["-5<=x<=5","x≥−5 and x≤5"],"no":["x≤5","−5<x<5","0≤x≤5","x≥5"]}
{"id":"y10-0yc0s0p","unit":20,"s":"B","tag":"Advanced","q":"Find the range of y = √(36 − x²).","a":"0≤y≤6","alts":["0≤f(x)≤6"],"h":"The graph is the top half of a circle with centre (0, 0) and radius 6. The lowest y-value is 0 and the highest is 6.","ok":["0<=y<=6","y≥0 and y≤6"],"no":["−6≤y≤6","y≤6","0≤x≤6","0≤y≤36"]}
{"id":"y10-0g4qyio","unit":20,"s":"B","tag":"Advanced","q":"Find the range of y = 5 − 2(x − 1)².","a":"y≤5","alts":["f(x)≤5"],"h":"(x − 1)² is never negative, so we always take away 0 or more from 5. The greatest value is 5, so y ≤ 5.","ok":["y<=5","5≥y"],"no":["y≥5","y<5","y≤1","y≤3"]}
{"id":"y10-1lp2vj9","unit":20,"s":"B","tag":"Advanced","q":"Find the range of y = 3<sup>x</sup> − 4.","a":"y>−4","alts":["f(x)>−4"],"h":"3<sup>x</sup> is always greater than 0, but it is never equal to 0. Take away 4: y > −4.","ok":["y>-4","−4<y"],"no":["y≥−4","y>0","x>−4","y>−1"]}
{"id":"y10-1ix6h56","unit":20,"s":"B","tag":"Advanced","q":"The lowest point of the graph of y = f(x) is (4, −1). Find the lowest point of the graph of y = f(x + 3).","a":"(1, −1)","alts":["1, −1"],"h":"y = f(x + 3) is y = f(x) moved 3 units to the left. (4, −1) moves to (1, −1). Check: f(1 + 3) = f(4) = −1.","ok":["(1,-1)"],"no":["(7, −1)","(4, 2)","(4, −4)"]}
{"id":"y10-00qhg5w","unit":20,"s":"B","tag":"Advanced","q":"The graph of y = √x is reflected in the y-axis. Write the equation of the new graph.","a":"y=√(−x)","alts":["y=√−x"],"h":"To reflect in the y-axis, replace x with −x. The new equation is y = √(−x). Its domain is x ≤ 0.","ok":["√(-x)"],"no":["y=−√x","y=√x"]}
{"id":"y10-1sk9yvv","unit":20,"s":"B","tag":"Advanced","q":"Move the graph of y = 2<sup>x</sup> up 5 units, then reflect it in the x-axis. What is the new equation?","a":"y=−2<sup>x</sup>−5","alts":["y=−(2<sup>x</sup>+5)","y=−2^x−5","y=−(2^x+5)","y=−5−2^x"],"h":"Moving up 5 units gives y = 2<sup>x</sup> + 5. A reflection in the x-axis changes the sign of every y-value: y = −(2<sup>x</sup> + 5) = −2<sup>x</sup> − 5.","ok":["y = -2^x - 5"],"no":["y=5−2^x","y=−2^x+5","y=2^x−5"]}
{"id":"y10-1ig94p4","unit":20,"s":"B","tag":"Advanced","q":"Use the graph of y = f(x) to find the range of f(x). The graph continues upwards on both sides.","a":"y≥−3","alts":["f(x)≥−3"],"h":"The lowest point of the graph has y = −3. The graph goes up from there on both sides, so the range is y ≥ −3.","fig":{"t":"grid","need":"R","read":true,"x":[-3,4],"y":[-4,5],"curves":[{"eq":"y=x^2-2x-2"}]},"ok":["y>=-3"],"no":["y>−3","x≥−3","y≥1","y≤−3"]}
{"id":"y10-0nxavvb","unit":20,"s":"C","tag":"Advanced","q":"The cost of a taxi trip of d km is C(d) = 4 + 2.5d dollars. Find d if C(d) = 29.","a":"10","alts":["10 km","d=10"],"h":"4 + 2.5d = 29, so 2.5d = 25 and d = 10.","ok":[],"no":["76.5","13.2","11.6"]}
{"id":"y10-1le1iqp","unit":20,"s":"C","tag":"Advanced","q":"A ball is thrown upwards from the ground. Its height after t seconds is h(t) = 20t − 5t² metres. Find the domain of h(t), from when the ball is thrown until it lands.","a":"0≤t≤4","alts":[],"h":"h(t) = 5t(4 − t). The height is 0 when t = 0 and when t = 4. So the domain is 0 ≤ t ≤ 4.","ok":["0<=t<=4","t≥0 and t≤4"],"no":["0≤t≤20","t≥0","t≤4","0≤t≤2"]}
{"id":"y10-1cl9iie","unit":20,"s":"C","tag":"Advanced","q":"A rectangle has a perimeter of 40 cm and a width of x cm. Its area is A = x(20 − x) cm². Find the range of A.","a":"0<A≤100","alts":[],"h":"The area is greatest when x = 10: A = 10 × 10 = 100. The width must be between 0 and 20, so the area is always more than 0. The range is 0 < A ≤ 100.","ok":["0<A<=100","A>0 and A≤100"],"no":["A≤100","0≤A≤100","0<A<20","0<x≤100"]}
{"id":"y10-0gwjvcw","unit":20,"s":"C","tag":"Advanced","q":"The function F(c) = 1.8c + 32 changes a temperature of c °C to °F. At which temperature is F(c) = c?","a":"−40","alts":["−40°","c=−40","−40 °C"],"h":"1.8c + 32 = c, so 0.8c = −32 and c = −40.","ok":[],"no":["40","−32","11.4"]}
{"id":"y10-0w71tdf","unit":20,"s":"C","tag":"Advanced","q":"g(x) = ax + b, g(1) = 5 and g(4) = 14. Find a and b.","a":"a=3, b=2","alts":["a=3 and b=2"],"h":"a + b = 5 and 4a + b = 14. Subtract: 3a = 9, so a = 3 and b = 2.","ok":["b=2, a=3"],"no":["a=2, b=3","a=3, b=5"]}
{"id":"y10-1e04vwp","unit":20,"s":"C","tag":"Advanced","q":"The mass of a substance after t days is m(t) = 80 × 0.5<sup>t</sup> grams. Find t if m(t) = 5.","a":"4","alts":["t=4","4 days"],"h":"0.5<sup>t</sup> = 5 ÷ 80 = 1/16. (1/2)⁴ = 1/16, so t = 4.","ok":[],"no":["16","8","5"]}
{"id":"y10-186jq2h","unit":20,"s":"C","tag":"Advanced","q":"f(x) = x². Simplify f(x + 3) − f(x − 3).","a":"12x","alts":[],"h":"(x + 3)² − (x − 3)² = (x² + 6x + 9) − (x² − 6x + 9) = 12x.","ok":[],"no":["18","36","6x","0"]}
{"id":"y10-08g7bhs","unit":20,"s":"D","tag":"Advanced","q":"Find the domain of y = √(x² − 9).","a":"x≤−3 or x≥3","alts":[],"h":"x² − 9 ≥ 0, so (x − 3)(x + 3) ≥ 0. This is true when x ≤ −3 or x ≥ 3.","ok":["x>=3 or x<=-3","x≤−3, x≥3"],"no":["x≥3","−3≤x≤3","x<−3 or x>3"]}
{"id":"y10-1304rgd","unit":20,"s":"D","tag":"Advanced","q":"Find the domain of y = √(6 − x) + √(x + 1).","a":"−1≤x≤6","alts":[],"h":"Both square roots must be defined. 6 − x ≥ 0 gives x ≤ 6. x + 1 ≥ 0 gives x ≥ −1. Both are true when −1 ≤ x ≤ 6.","ok":["-1<=x<=6","x≤6 and x≥−1"],"no":["x≤6","x≥−1","−6≤x≤1","x≤−1 or x≥6"]}
{"id":"y10-10bn30x","unit":20,"s":"D","tag":"Advanced","q":"Find the range of y = 1/(x² + 2).","a":"0<y≤1/2","alts":["0<y≤0.5","0<f(x)≤1/2"],"h":"x² + 2 is at least 2, so y is at most 1/2. When x is very large, y is close to 0, but it is always positive. The range is 0 < y ≤ 1/2.","ok":["0<y<=1/2","y>0 and y≤1/2"],"no":["y≤1/2","0≤y≤1/2","y>0","0<y≤2"]}
{"id":"y10-1h1hv8u","unit":20,"s":"D","tag":"Advanced","q":"f(x + 1) = x² + 3x for every value of x. Find f(5).","a":"28","alts":["f(5)=28"],"h":"x + 1 = 5 when x = 4. So f(5) = 4² + 3 × 4 = 16 + 12 = 28.","ok":[],"no":["40","54","18"]}
{"id":"y10-147pvsj","unit":20,"s":"D","tag":"Advanced","q":"f(x) = x² − 2x. Write the equation of the graph y = f(x − 1) + 3 in expanded form.","a":"y=x²−4x+6","alts":[],"h":"Replace x with x − 1: (x − 1)² − 2(x − 1) + 3 = x² − 2x + 1 − 2x + 2 + 3 = x² − 4x + 6.","ok":["x^2-4x+6"],"no":["y=x²−2x+2","y=x²−4x+2","y=x²+2"]}
{"id":"y10-1g3cb08","unit":20,"s":"D","tag":"Advanced","q":"f(x) = x² − 4x + 1 has the domain 0 ≤ x ≤ 5. Find the range of f(x).","a":"−3≤y≤6","alts":["−3≤f(x)≤6"],"h":"The vertex is at x = 2, and f(2) = −3 is the least value. At the ends, f(0) = 1 and f(5) = 6, so the greatest value is 6. The range is −3 ≤ y ≤ 6.","ok":["-3<=y<=6","y≥−3 and y≤6"],"no":["1≤y≤6","y≥−3","−3≤x≤6","0≤y≤5"]}
{"id":"y10-18w4skd","unit":113,"s":"A","tag":"Extension","q":"AB is a diameter of the circle and ∠PAB = 34°. Find θ, the size of ∠PBA.","a":"56°","alts":["56","θ=56°"],"h":"The angle in a semicircle is 90°, so ∠APB = 90°. θ = 180° − 90° − 34° = 56°.","fig":{"t":"cgeo","need":"H","on":{"A":180,"B":0,"P":68},"segs":["AB","AP","PB"],"angs":{"PAB":"34°","PBA":"θ"}},"ok":[],"no":["34","146","90"]}
{"id":"y10-1gbd6s8","unit":113,"s":"A","tag":"Extension","q":"O is the centre of the circle and ∠AOB = 124°. Find θ, the size of ∠APB.","a":"62°","alts":["62","θ=62°"],"h":"The angle at the centre is twice the angle at the circumference on the same arc. θ = 124° ÷ 2 = 62°.","fig":{"t":"cgeo","need":"H","on":{"A":208,"B":332,"P":100},"segs":["AO","OB","AP","PB"],"angs":{"AOB":"124°","APB":"θ"}},"ok":[],"no":["124","248","56"]}
{"id":"y10-1rmhnys","unit":113,"s":"A","tag":"Extension","q":"A, B, Q and P are points on a circle, and ∠APB = 48°. Find θ, the size of ∠AQB.","a":"48°","alts":["48","θ=48°"],"h":"Both angles stand on the same arc AB. Angles at the circumference on the same arc are equal, so θ = 48°.","fig":{"t":"cgeo","need":"H","on":{"A":222,"B":318,"P":125,"Q":60},"segs":["AP","PB","AQ","QB"],"angs":{"APB":"48°","AQB":"θ"}},"ok":[],"no":["96","132","24"]}
{"id":"y10-09wc70c","unit":113,"s":"A","tag":"Extension","q":"ABCD is a cyclic quadrilateral and ∠DAB = 73°. Find θ, the size of ∠BCD.","a":"107°","alts":["107","θ=107°"],"h":"Opposite angles of a cyclic quadrilateral add to 180°. θ = 180° − 73° = 107°.","fig":{"t":"cgeo","need":"H","on":{"A":200,"B":285,"C":15,"D":71},"segs":["AB","BC","CD","DA"],"angs":{"DAB":"73°","BCD":"θ"}},"ok":[],"no":["73","17","146"]}
{"id":"y10-0q4ybhh","unit":113,"s":"A","tag":"Extension","q":"PT is a tangent to the circle with centre O, and ∠TPO = 28°. Find θ, the size of ∠TOP.","a":"62°","alts":["62","θ=62°"],"h":"A tangent is perpendicular to the radius at the point of contact, so ∠OTP = 90°. θ = 180° − 90° − 28° = 62°.","fig":{"t":"cgeo","need":"H","on":{"T":90},"pts":{"P":["tl","T",-1.880726465346332]},"segs":["OT","TP","PO"],"angs":{"TPO":"28°","TOP":"θ"}},"ok":[],"no":["28","152","56"]}
{"id":"y10-1yen9c1","unit":113,"s":"B","tag":"Extension","q":"A circle has centre O and radius 13 cm. The chord AB is 24 cm long, and M is the midpoint of AB. Find OM.","a":"5","alts":["5 cm","OM=5"],"h":"OM is perpendicular to the chord, and AM = 24 ÷ 2 = 12 cm. OM² = 13² − 12² = 25, so OM = 5 cm.","fig":{"t":"cgeo","need":"H","on":{"A":202.6198649480404,"B":337.3801350519596},"pts":{"M":["on","A","B",0.5]},"segs":["AB","OA","OM"],"lens":{"OA":"13 cm"},"right":["OMB"]},"ok":[],"no":["11","25","12","17.7"]}
{"id":"y10-1g0fyus","unit":113,"s":"B","tag":"Extension","q":"PS and PT are tangents to a circle, and ∠SPT = 50°. Find θ, the size of ∠PST.","a":"65°","alts":["65","θ=65°"],"h":"Tangents from a point outside the circle are equal, so PS = PT and △PST is isosceles. θ = (180° − 50°) ÷ 2 = 65°.","fig":{"t":"cgeo","need":"H","on":{"S":245,"T":115},"pts":{"P":["tan","S","T"]},"segs":["PS","PT","ST"],"angs":{"SPT":"50°","PST":"θ"}},"ok":[],"no":["50","130","40"]}
{"id":"y10-0n8wg7p","unit":113,"s":"B","tag":"Extension","q":"XA is a tangent to the circle at A. ∠XAB = 64° and ∠PAB = 50°. Find θ, the size of ∠ABP.","a":"66°","alts":["66","θ=66°"],"h":"The angle between a tangent and a chord equals the angle in the alternate segment, so ∠APB = 64°. In △ABP, θ = 180° − 64° − 50° = 66°.","fig":{"t":"cgeo","need":"H","on":{"A":270,"B":142,"P":42},"pts":{"X":["tl","A",-1.3],"Y":["tl","A",1.1]},"hide":["Y"],"segs":["XY","AB","BP","PA"],"angs":{"XAB":"64°","PAB":"50°","ABP":"θ"}},"ok":[],"no":["64","50","116"]}
{"id":"y10-1rts93l","unit":113,"s":"B","tag":"Extension","q":"Two chords, AB and CD, meet at M inside a circle. AM = 3 cm, MB = 8 cm and CM = 4 cm. Find MD.","a":"6","alts":["6 cm","MD=6"],"h":"Intersecting chords: AM × MB = CM × MD. 3 × 8 = 4 × MD, so MD = 24 ÷ 4 = 6 cm.","fig":{"t":"cgeo","need":"H","on":{"A":183.801,"B":356.199,"C":230.1064,"D":99.8936},"pts":{"M":["meet","A","B","C","D"]},"segs":["AB","CD"],"lens":{"AM":"3 cm","MB":"8 cm","CM":"4 cm"}},"ok":[],"no":["24","7","1.5"]}
{"id":"y10-0p0zcnt","unit":113,"s":"B","tag":"Extension","q":"MT is a tangent to the circle at T. The line MAB cuts the circle at A and B. MT = 6 cm and MA = 4 cm. Find AB.","a":"5","alts":["5 cm","AB=5"],"h":"Tangent and secant: MA × MB = MT². 4 × MB = 36, so MB = 9 cm. AB = MB − MA = 9 − 4 = 5 cm.","fig":{"t":"cgeo","need":"H","on":{"T":123.6901,"A":205.6589,"B":283.0233},"pts":{"X":["tl","T",0.3],"M":["meet","T","X","A","B"]},"hide":["X"],"segs":["MT","MB"],"lens":{"MT":"6 cm","MA":"4 cm"}},"ok":[],"no":["9","2","36","2.5"]}
{"id":"y10-026mqr5","unit":113,"s":"C","tag":"Extension","q":"ABCD is a cyclic quadrilateral, and AB is extended to E. A proof says: ∠ABC + ∠ADC = 180° (reason 1) and ∠ABC + ∠CBE = 180° (reason 2), so ∠CBE = ∠ADC. What is reason 1?","a":"A","alts":[],"h":"∠ABC and ∠ADC are opposite angles of the cyclic quadrilateral. Reason 2 is the straight line ABE. So the answer is A: Opposite angles of a cyclic quadrilateral add to 180°.","mc":["Opposite angles of a cyclic quadrilateral add to 180°","Angles on a straight line add to 180°","Co-interior angles on parallel lines","The angle in a semicircle is 90°"],"ok":[],"no":[]}
{"id":"y10-07xcx0i","unit":113,"s":"C","tag":"Extension","q":"PS and PT are tangents to a circle with centre O, at S and T. To prove PS = PT, we first prove △OSP ≡ △OTP. Which congruence test do we use?","a":"D","alts":[],"h":"∠OSP = ∠OTP = 90° (radius and tangent), OP is the hypotenuse of both triangles, and OS = OT (radii). So the answer is D: RHS.","mc":["SSS","SAS","AAS","RHS"],"fig":{"t":"cgeo","need":"H","on":{"S":118,"T":242},"pts":{"P":["tan","S","T"]},"segs":["OS","OT","PS","PT","OP"]},"ok":[],"no":[]}
{"id":"y10-0gkhvgf","unit":113,"s":"C","tag":"Extension","q":"A, B and P are three points, and ∠APB = 90°. What must be true?","a":"B","alts":[],"h":"This is the converse of the angle in a semicircle theorem. The hypotenuse AB is a diameter of the circle through A, B and P. So the answer is B: P is on the circle with diameter AB.","mc":["AB is a tangent to the circle through A, B and P","P is on the circle with diameter AB","P is the centre of a circle through A and B","AP = BP"],"ok":[],"no":[]}
{"id":"y10-0iql9gq","unit":113,"s":"C","tag":"Extension","q":"O is the centre of the circle and ∠AOB = 140°. P is on the minor arc AB. Find θ, the size of ∠APB.","a":"110°","alts":["110","θ=110°"],"h":"∠APB stands on the major arc AB. The reflex angle at O is 360° − 140° = 220°. θ = 220° ÷ 2 = 110°.","fig":{"t":"cgeo","need":"H","on":{"A":160,"B":20,"P":80},"segs":["AO","OB","AP","PB"],"angs":{"AOB":"140°","APB":"θ"}},"ok":[],"no":["70","140","40","220"]}
{"id":"y10-1doi9l2","unit":113,"s":"D","tag":"Extension","q":"Two lines from a point M cut a circle. One line meets it at A and then B. The other line meets it at P and then Q. MA = 5 cm, AB = 7 cm and MP = 4 cm. Find PQ.","a":"11","alts":["11 cm","PQ=11"],"h":"MA × MB = MP × MQ, and lengths are measured from M. MB = 5 + 7 = 12, so 5 × 12 = 4 × MQ and MQ = 15 cm. PQ = 15 − 4 = 11 cm.","fig":{"t":"cgeo","need":"H","on":{"A":156.3684,"B":105.8354,"P":195.2489,"Q":279.496},"pts":{"M":["meet","A","B","P","Q"]},"segs":["MB","MQ"],"lens":{"MA":"5 cm","AB":"7 cm","MP":"4 cm"}},"ok":[],"no":["15","8.75","60","12"]}
{"id":"y10-1w3orjq","unit":113,"s":"D","tag":"Extension","q":"A circle inside △ABC touches all three sides. AB = 13 cm, BC = 14 cm and CA = 15 cm. Find the distance from A to the point where the circle touches AB.","a":"7","alts":["7 cm"],"h":"Tangents from a point are equal. Let the lengths from A, B and C be x, y and z. x + y = 13, y + z = 14 and z + x = 15. Add them: x + y + z = 21. So x = 21 − 14 = 7 cm.","ok":[],"no":["6","8","6.5","21"]}
{"id":"y10-0t2uzoh","unit":113,"s":"D","tag":"Extension","q":"AB is a diameter of a circle. The chord CD is perpendicular to AB and meets it at M. AM = 4 cm and MB = 9 cm. Find CD.","a":"12","alts":["12 cm","CD=12"],"h":"The diameter is perpendicular to the chord, so it bisects the chord: CM = MD. CM × MD = AM × MB = 36, so CM = 6 cm. CD = 2 × 6 = 12 cm.","fig":{"t":"cgeo","need":"H","on":{"A":180,"B":0,"C":112.61986494804043,"D":247.38013505195957},"pts":{"M":["meet","A","B","C","D"]},"segs":["AB","CD"],"lens":{"AM":"4 cm","MB":"9 cm"},"right":["CMB"]},"ok":[],"no":["6","36","13","18"]}
{"id":"y10-04m9zzj","unit":117,"s":"A","tag":"Extension","q":"Use the remainder theorem to find the remainder when x³ − 2x + 5 is divided by x − 2.","a":"9","alts":[],"h":"The remainder is P(2) = 2³ − 2 × 2 + 5 = 8 − 4 + 5 = 9.","ok":[],"no":["1","5","−9"]}
{"id":"y10-1dbd9y6","unit":117,"s":"A","tag":"Extension","q":"Find the remainder when 2x³ + x² − 4 is divided by x + 1.","a":"−5","alts":[],"h":"x + 1 = x − (−1), so the remainder is P(−1) = −2 + 1 − 4 = −5.","ok":[],"no":["−1","5","−4"]}
{"id":"y10-1b1zpg8","unit":117,"s":"A","tag":"Extension","q":"P(x) = x³ − 4x² + x + 6. Which of these is a factor of P(x)?","a":"D","alts":[],"h":"P(2) = 8 − 16 + 2 + 6 = 0, so x − 2 is a factor. P(1) = 4, P(−2) = −20 and P(−3) = −60 are not 0. So the answer is D: x − 2.","mc":["x − 1","x + 2","x + 3","x − 2"],"ok":[],"no":[]}
{"id":"y10-0ktgcn2","unit":117,"s":"A","tag":"Extension","q":"A polynomial of degree 7 is divided by a polynomial of degree 3. Find the degree of the quotient.","a":"4","alts":[],"h":"Divide the leading terms: x⁷ ÷ x³ = x⁴. The degree is 7 − 3 = 4.","ok":[],"no":["10","3","2.33"]}
{"id":"y10-0mxtys0","unit":117,"s":"A","tag":"Extension","q":"Find the quotient when x² + 7x + 15 is divided by x + 4.","a":"x+3","alts":[],"h":"x² ÷ x = x, and x(x + 4) = x² + 4x. This leaves 3x + 15. 3x ÷ x = 3, and 3(x + 4) = 3x + 12. The quotient is x + 3 and the remainder is 3.","ok":["3+x"],"no":["3","x+11","x−3"]}
{"id":"y10-0ajql6d","unit":117,"s":"B","tag":"Extension","q":"Find the quotient when x³ + 2x² − 5x + 1 is divided by x − 2.","a":"x²+4x+3","alts":[],"h":"Use long division. x³ ÷ x = x², then 4x² ÷ x = 4x, then 3x ÷ x = 3. The quotient is x² + 4x + 3 and the remainder is 7.","ok":["x^2+4x+3"],"no":["7","x²+3","x²−5"]}
{"id":"y10-0yfpdsu","unit":117,"s":"B","tag":"Extension","q":"x − 3 is a factor of x³ − kx² + 2x + 3. Find k.","a":"4","alts":["k=4"],"h":"P(3) = 0, so 27 − 9k + 6 + 3 = 0. 9k = 36, so k = 4.","ok":[],"no":["−4","36","3"]}
{"id":"y10-1c0or2b","unit":117,"s":"B","tag":"Extension","q":"When x³ + ax − 2 is divided by x − 2, the remainder is 12. Find a.","a":"3","alts":["a=3"],"h":"P(2) = 12, so 8 + 2a − 2 = 12. 2a = 6, so a = 3.","ok":[],"no":["−3","9","6"]}
{"id":"y10-1i4zlpw","unit":117,"s":"B","tag":"Extension","q":"Factorise x³ − 7x + 6 completely.","a":"(x−1)(x−2)(x+3)","alts":[],"h":"P(1) = 1 − 7 + 6 = 0, so x − 1 is a factor. Divide: x³ − 7x + 6 = (x − 1)(x² + x − 6) = (x − 1)(x − 2)(x + 3).","ok":["(x+3)(x-2)(x-1)"],"no":["(x−1)(x²+x−6)","(x+1)(x+2)(x−3)"]}
{"id":"y10-1oir5rg","unit":117,"s":"B","tag":"Extension","q":"Factorise x³ + 4x² + x − 6 completely.","a":"(x−1)(x+2)(x+3)","alts":[],"h":"P(1) = 1 + 4 + 1 − 6 = 0, so x − 1 is a factor. Divide: (x − 1)(x² + 5x + 6) = (x − 1)(x + 2)(x + 3).","ok":["(x+3)(x+2)(x-1)"],"no":["(x+1)(x−2)(x−3)","(x−1)(x²+5x+6)"]}
{"id":"y10-0xr0fk2","unit":117,"s":"C","tag":"Extension","q":"Solve x³ − 3x² − 6x + 8 = 0.","a":"x=1, x=4 or x=−2","alts":[],"h":"P(1) = 0, so x − 1 is a factor. Divide: (x − 1)(x² − 2x − 8) = (x − 1)(x − 4)(x + 2) = 0. So x = 1, 4 or −2.","ok":["-2, 1, 4"],"no":["x=−1, x=−4 or x=2","x=1"]}
{"id":"y10-12wg7v5","unit":117,"s":"C","tag":"Extension","q":"Solve x³ − x² − 4x − 2 = 0. Give exact answers.","a":"x=−1 or x=1±√3","alts":["x=−1, x=1+√3 or x=1−√3"],"h":"P(−1) = −1 − 1 + 4 − 2 = 0, so x + 1 is a factor. Divide: (x + 1)(x² − 2x − 2) = 0. The quadratic formula gives x = 1 ± √3.","ok":["1+√3, 1−√3, −1"],"no":["x=−1","x=−1 or x=1+√3","x=1 or x=1±√3"]}
{"id":"y10-15lqroy","unit":117,"s":"C","tag":"Extension","q":"The volume of a box is (x³ + 6x² + 11x + 6) cm³. Its base is (x + 1) cm by (x + 2) cm. Find an expression for its height.","a":"x+3","alts":["(x+3) cm"],"h":"The base area is (x + 1)(x + 2) = x² + 3x + 2. Divide: (x³ + 6x² + 11x + 6) ÷ (x² + 3x + 2) = x + 3.","ok":["3+x"],"no":["x+6","x−3","3"]}
{"id":"y10-1egb8tl","unit":117,"s":"C","tag":"Extension","q":"x³ + ax² + bx − 10 is divisible by x − 1 and by x + 2. Find a and b.","a":"a=6, b=3","alts":["a=6 and b=3"],"h":"P(1) = 0 gives a + b = 9. P(−2) = 0 gives −8 + 4a − 2b − 10 = 0, so 2a − b = 9. Add: 3a = 18, so a = 6 and b = 3.","ok":["b=3, a=6"],"no":["a=3, b=6","a=−6, b=15"]}
{"id":"y10-164aype","unit":117,"s":"D","tag":"Extension","q":"P(x) has remainder 4 when it is divided by x − 1, and remainder 7 when it is divided by x − 2. Find the remainder when P(x) is divided by (x − 1)(x − 2).","a":"3x+1","alts":[],"h":"The divisor has degree 2, so the remainder has the form ax + b. P(1) = a + b = 4 and P(2) = 2a + b = 7. So a = 3 and b = 1. The remainder is 3x + 1.","ok":["1+3x"],"no":["28","11","x+3","3"]}
{"id":"y10-1ydjto0","unit":117,"s":"D","tag":"Extension","q":"Factorise 2x³ − 3x² − 11x + 6 completely.","a":"(x−3)(2x−1)(x+2)","alts":[],"h":"P(3) = 54 − 27 − 33 + 6 = 0, so x − 3 is a factor. Divide: (x − 3)(2x² + 3x − 2) = (x − 3)(2x − 1)(x + 2).","ok":["(x+2)(x-3)(2x-1)"],"no":["(x−3)(2x²+3x−2)","(x+3)(2x+1)(x−2)"]}
{"id":"y10-02sht9l","unit":117,"s":"D","tag":"Extension","q":"Solve x⁴ − x³ − 7x² + x + 6 = 0.","a":"x=1, x=−1, x=3 or x=−2","alts":["x=±1, x=3 or x=−2"],"h":"P(1) = 0 and P(−1) = 0, so (x − 1)(x + 1) = x² − 1 is a factor. Divide: (x² − 1)(x² − x − 6) = (x² − 1)(x − 3)(x + 2) = 0. So x = 1, −1, 3 or −2.","ok":["-2, -1, 1, 3"],"no":["x=1, x=3 or x=−2","x=1, x=−1, x=−3 or x=2"]}
{"id":"y10-0hb5nt2","unit":120,"s":"A","tag":"Extension","q":"Find the inverse function of y = x + 9.","a":"y=x−9","alts":[],"h":"Swap x and y: x = y + 9. Then make y the subject: y = x − 9.","ok":["x-9"],"no":["y=x+9","y=9−x","y=x/9"]}
{"id":"y10-1u5p77f","unit":120,"s":"A","tag":"Extension","q":"f(x) = 2x and g(x) = x + 3. Find g(f(4)).","a":"11","alts":["g(f(4))=11"],"h":"Work from the inside. f(4) = 2 × 4 = 8. Then g(8) = 8 + 3 = 11.","ok":[],"no":["14","8","56"]}
{"id":"y10-1cwngqt","unit":120,"s":"A","tag":"Extension","q":"The point (2, 7) is on the graph of y = f(x). Which point must be on the graph of its inverse function?","a":"(7, 2)","alts":["7, 2"],"h":"The inverse swaps the x-values and the y-values. So (2, 7) goes to (7, 2).","ok":["(7,2)"],"no":["(2, 7)","(−2, −7)","(−7, −2)"]}
{"id":"y10-0phxazr","unit":120,"s":"A","tag":"Extension","q":"Find the inverse function of y = 5x.","a":"y=x/5","alts":["y=0.2x","y=(1/5)x"],"h":"Swap x and y: x = 5y. Then divide by 5: y = x/5.","ok":["x/5"],"no":["y=5/x","y=−5x","y=x−5"]}
{"id":"y10-0ujcue3","unit":120,"s":"A","tag":"Extension","q":"Which function has an inverse function, when its domain is all real numbers?","a":"C","alts":[],"h":"Use the horizontal line test. The graph of y = x³ + 1 always goes up, so a horizontal line cuts it once only. The other graphs are cut more than once. So the answer is C: y = x³ + 1.","mc":["y = x²","y = cos x","y = x³ + 1","y = x⁴ − 2"],"ok":[],"no":[]}
{"id":"y10-1e2903o","unit":120,"s":"B","tag":"Extension","q":"f(x) = 3x − 4. Find the inverse function of f(x).","a":"y=(x+4)/3","alts":["y=x/3+4/3","f<sup>−1</sup>(x)=(x+4)/3","f^−1(x)=(x+4)/3","f⁻¹(x)=(x+4)/3","g(x)=(x+4)/3"],"h":"Write y = 3x − 4 and swap x and y: x = 3y − 4. Then 3y = x + 4, so y = (x + 4)/3.","ok":["(x+4)/3","(4+x)/3"],"no":["y=x/3+4","y=(x−4)/3","y=x+4/3"]}
{"id":"y10-10njafr","unit":120,"s":"B","tag":"Extension","q":"f(x) = x³ + 5, and g(x) is the inverse function of f(x). Find g(13).","a":"2","alts":["g(13)=2"],"h":"g(13) is the value of x for which f(x) = 13. x³ + 5 = 13, so x³ = 8 and x = 2.","ok":[],"no":["2202","8","18"]}
{"id":"y10-0o24siq","unit":120,"s":"B","tag":"Extension","q":"f(x) = x² + 1 and g(x) = x − 3. Find f(g(x)) in expanded form.","a":"x²−6x+10","alts":[],"h":"Put g(x) into f: f(x − 3) = (x − 3)² + 1 = x² − 6x + 9 + 1 = x² − 6x + 10.","ok":["x^2-6x+10"],"no":["x²−2","x²+10","x²−8"]}
{"id":"y10-0c062gd","unit":120,"s":"B","tag":"Extension","q":"Find the inverse function of y = 7 − 2x.","a":"y=(7−x)/2","alts":["y=7/2−x/2","y=3.5−0.5x","y=(x−7)/(−2)"],"h":"Swap x and y: x = 7 − 2y. Then 2y = 7 − x, so y = (7 − x)/2.","ok":["(7-x)/2","(−x+7)/2"],"no":["y=(x−7)/2","y=7−x/2","y=(7+x)/2"]}
{"id":"y10-0csflbj","unit":120,"s":"B","tag":"Extension","q":"f(x) = √x and g(x) = x − 4. Find the domain of f(g(x)).","a":"x≥4","alts":[],"h":"f(g(x)) = √(x − 4). The square root is defined when x − 4 ≥ 0, so x ≥ 4.","ok":["x>=4"],"no":["x≥0","x>4","x≥−4"]}
{"id":"y10-12trmkh","unit":120,"s":"C","tag":"Extension","q":"Find the inverse function of y = 1/(x − 2).","a":"y=1/x+2","alts":["y=2+1/x","y=(1+2x)/x","y=(2x+1)/x"],"h":"Swap x and y: x = 1/(y − 2). Then y − 2 = 1/x, so y = 1/x + 2.","ok":["1/x+2"],"no":["y=1/(x+2)","y=x−2","y=1/x−2"]}
{"id":"y10-0ra9x7j","unit":120,"s":"C","tag":"Extension","q":"A shop takes 20% off a price and then adds $15 for delivery. For a price of p dollars, f(p) = 0.8p and g(p) = p + 15. Mia pays g(f(p)) = 95 dollars. Find p.","a":"100","alts":["$100","p=100"],"h":"g(f(p)) = 0.8p + 15 = 95. Go backwards: 95 − 15 = 80, and 80 ÷ 0.8 = 100.","ok":[],"no":["103.75","91","80"]}
{"id":"y10-0toilbx","unit":120,"s":"C","tag":"Extension","q":"Which function is the inverse of y = 3<sup>x</sup>?","a":"B","alts":[],"h":"Swap x and y: x = 3<sup>y</sup>. The power y is the logarithm of x, base 3, so y = log₃ x. So the answer is B: y = log₃ x.","mc":["y = 3<sup>−x</sup>","y = log₃ x","y = x/3","y = x³"],"ok":[],"no":[]}
{"id":"y10-1ovbc9o","unit":120,"s":"C","tag":"Extension","q":"f(x) = (x − 2)² + 3 has the domain x ≥ 2, so it has an inverse function. Find the domain of the inverse function.","a":"x≥3","alts":[],"h":"The domain of the inverse is the range of f. (x − 2)² is 0 or more, so the range of f is y ≥ 3. The domain of the inverse is x ≥ 3.","ok":["x>=3"],"no":["x≥2","x>3","y≥2"]}
{"id":"y10-1yj41f3","unit":120,"s":"D","tag":"Extension","q":"f(x) = ax + b, where a is greater than 0, and f(f(x)) = 9x + 8. Find a and b.","a":"a=3, b=2","alts":["a=3 and b=2"],"h":"f(f(x)) = a(ax + b) + b = a²x + ab + b. a² = 9 and a is greater than 0, so a = 3. Then 3b + b = 8, so b = 2.","ok":["b=2, a=3"],"no":["a=3, b=8","a=9, b=8","a=−3, b=−4"]}
{"id":"y10-1mpzhlm","unit":120,"s":"D","tag":"Extension","q":"Find the inverse function of y = (2x + 1)/(x − 3).","a":"y=(3x+1)/(x−2)","alts":["y=(−3x−1)/(2−x)"],"h":"Swap x and y: x(y − 3) = 2y + 1. Then xy − 2y = 3x + 1, so y(x − 2) = 3x + 1 and y = (3x + 1)/(x − 2).","ok":["(3x+1)/(x-2)","(1+3x)/(x−2)"],"no":["y=(x−3)/(2x+1)","y=(3x−1)/(x−2)","y=(3x+1)/(x+2)"]}
{"id":"y10-1a5ign2","unit":120,"s":"D","tag":"Extension","q":"f(x) = x² − 4x + 7 has the domain x ≥ 2, and g(x) is its inverse function. Find g(12).","a":"5","alts":["g(12)=5"],"h":"Solve f(x) = 12 with x ≥ 2: x² − 4x − 5 = 0, so (x − 5)(x + 1) = 0. x is at least 2, so x = 5 and g(12) = 5.","ok":[],"no":["−1","103","5 or −1"]}
'''

CARDS_JSONL = r'''
{"unit": 1, "icon": "🧾", "title": "GST", "summary": "Price with GST = 1.1 × price before GST.", "detail": "<p>GST is 10% of the price <strong>before</strong> GST. To remove GST, divide by 1.1.</p><div class=\"worked\">A $330 price includes GST:\n= 330 ÷ 1.1 = $300 before GST\nGST = 330 − 300 = $30</div><div class=\"tip\">Taking 10% of a price that already includes GST. The GST inside it is 1/11 of it.</div>"}
{"unit": 1, "icon": "📆", "title": "Compound interest, any period", "summary": "A = P(1 + R)ⁿ, where R is the rate per period and n is the number of periods.", "detail": "<p>For monthly compounding, divide the yearly rate by 12 and multiply the number of years by 12. Quarterly: 4.</p><div class=\"worked\">$1000 at 6% p.a. compounded monthly for 2 years:\nR = 0.06 ÷ 12 = 0.005\nn = 2 × 12 = 24\n= 1000 × 1.005²⁴ = $1127.16</div><div class=\"tip\">Using the yearly rate with the number of months. Change both, or neither.</div>"}
{"unit": 1, "icon": "⏪", "title": "Depreciation and working backwards", "summary": "A = P(1 − R)ⁿ for a yearly loss in value. To find P, divide by the multiplier.", "detail": "<p>To undo a percentage change, divide by the multiplier that made it.</p><div class=\"worked\">After 3 years at 10% depreciation a bike is worth $729:\nP × 0.9³ = 729\nP = 729 ÷ 0.729 = $1000</div><div class=\"tip\">Adding the percentage back on. Adding 10% to $90 gives $99, not the $100 you started with.</div>"}
{"unit": 2, "icon": "√", "title": "Simplify and add surds", "summary": "Take out the largest square factor. Add or subtract only like surds.", "detail": "<p>Like surds have the same number under the root sign, so they add like like terms.</p><div class=\"worked\">√8 + √18:\n= 2√2 + 3√2 = 5√2</div><div class=\"tip\">Adding the numbers under the roots: √2 + √3 is not √5.</div>"}
{"unit": 2, "icon": "✖️", "title": "Multiply and expand surds", "summary": "√a × √b = √(ab). Expand brackets with surds as in algebra.", "detail": "<p>(√a)² = a. The product (a + b)(a − b) = a² − b² has no surd left.</p><div class=\"worked\">(√5 + √3)²:\n= 5 + 2√15 + 3 = 8 + 2√15\n\n(√6 + 1)(√6 − 1):\n= 6 − 1 = 5</div><div class=\"tip\">Leaving out the middle term: (√5 + √3)² is not 5 + 3.</div>"}
{"unit": 2, "icon": "🪄", "title": "Rationalise the denominator", "summary": "Multiply top and bottom by a surd, or by the conjugate, so the denominator has no surd.", "detail": "<p>The <strong>conjugate</strong> of √a + b is √a − b. Their product has no surd.</p><div class=\"worked\">10/√5:\n= 10√5/5 = 2√5\n\n2/(√3 + 1):\n= 2(√3 − 1)/(3 − 1)\n= √3 − 1</div><div class=\"tip\">Multiplying only the bottom. Multiply the top by the same number.</div>"}
{"unit": 3, "icon": "⚖️", "title": "Equations and inequalities", "summary": "Do the same to both sides. Reverse an inequality sign when you multiply or divide by a negative number.", "detail": "<p>Clear fractions first: multiply every term by the lowest common denominator.</p><div class=\"worked\">5 − 3x > 14:\n−3x > 9\nx < −3</div><div class=\"tip\">Keeping the same sign after dividing by −3.</div>"}
{"unit": 3, "icon": "🧩", "title": "Factorising ax² + bx + c", "summary": "Find two numbers that multiply to a × c and add to b. Split the middle term and group.", "detail": "<p>Take out any common factor first. Then split the middle term and factorise in pairs.</p><div class=\"worked\">2x² + 7x + 3:\n2 × 3 = 6, and 6 + 1 = 7\n= 2x² + 6x + x + 3 = 2x(x + 3) + (x + 3) = (2x + 1)(x + 3)</div><div class=\"tip\">Not checking the answer. Expand it: the result must be the question.</div>"}
{"unit": 3, "icon": "🍰", "title": "Algebraic fractions", "summary": "Factorise first, then cancel whole factors. To add or subtract, use a common denominator.", "detail": "<p>Keep a numerator with two terms in brackets when you subtract.</p><div class=\"worked\">1/x − 1/(x + 1):\n= (x + 1 − x)/(x(x + 1)) = 1/(x(x + 1))</div><div class=\"tip\">Cancelling single terms, such as the x² on the top and the bottom. Only whole factors cancel.</div>"}
{"unit": 4, "icon": "📐", "title": "Equation of a line", "summary": "Point–gradient form: y − y₁ = m(x − x₁). General form: ax + by + c = 0.", "detail": "<p>Use the gradient and one point on the line. To read the gradient from general form, make y the subject.</p><div class=\"worked\">Gradient −2 through (1, 5):\ny − 5 = −2(x − 1)\ny = −2x + 7, or 2x + y − 7 = 0</div><div class=\"tip\">Reading the gradient of 2x + y − 7 = 0 as 2. Make y the subject first: the gradient is −2.</div>"}
{"unit": 4, "icon": "⟂", "title": "Parallel and perpendicular lines", "summary": "Parallel lines have equal gradients. Perpendicular gradients multiply to −1.", "detail": "<p>For a perpendicular line, flip the gradient and change its sign.</p><div class=\"worked\">Perpendicular to gradient 4:\n= −1/4\nPerpendicular to gradient −3/5:\n= 5/3</div><div class=\"tip\">Changing only the sign, or only flipping. Do both.</div>"}
{"unit": 4, "icon": "➕", "title": "Simultaneous equations by elimination", "summary": "Make one pronumeral's coefficients the same size, then add or subtract the equations.", "detail": "<p>Add when the signs are different. Subtract when they are the same.</p><div class=\"worked\">2x + 3y = 12 and 4x − 3y = 6:\nadd: 6x = 18, so x = 3\nthen 6 + 3y = 12, so y = 2</div><div class=\"tip\">Stopping after x. Find y, then check both values in the other equation.</div>"}
{"unit":5,"icon":"🧩","title":"Solve by factorising","summary":"Move every term to one side, factorise, then set each factor to 0.","detail":"<p>If mn = 0, then m = 0 or n = 0. For ax² + bx + c, find two numbers with product ac and sum b, then split the middle term.</p><div class=\"worked\">x² + 4x − 21 = 0:\n(x + 7)(x − 3) = 0\nx = −7 or x = 3</div><div class=\"tip\">Dividing both sides by x. In x² = 5x this loses x = 0. Factorise instead: x(x − 5) = 0.</div>"}
{"unit":5,"icon":"⬛","title":"Completing the square","summary":"For x² + bx, add (b/2)² to both sides to make a perfect square.","detail":"<p>Move the constant to the right. Add the square of half the coefficient of x to both sides. Take the square root, with ±.</p><div class=\"worked\">x² + 12x − 4 = 0:\nx² + 12x = 4\nx² + 12x + 36 = 40\n(x + 6)² = 40\nx = −6 ± 2√10</div><div class=\"tip\">Adding (b/2)² to one side only. Add it to both sides, and keep both signs of the square root.</div>"}
{"unit":5,"icon":"🧮","title":"The quadratic formula","summary":"x = (−b ± √(b² − 4ac)) / (2a) solves any ax² + bx + c = 0.","detail":"<p>Write the equation as ax² + bx + c = 0 first. Work out b² − 4ac, then put the numbers in. Simplify the surd.</p><div class=\"worked\">3x² + x − 1 = 0:\na = 3, b = 1, c = −1\nΔ = 1 + 12 = 13\nx = (−1 ± √13)/6</div><div class=\"tip\">Dividing only the surd by 2a. The whole of −b ± √(b² − 4ac) goes over 2a.</div>"}
{"unit":5,"icon":"🔍","title":"The discriminant","summary":"Δ = b² − 4ac tells you how many solutions there are.","detail":"<p>Δ &gt; 0: two solutions. Δ = 0: one solution. Δ &lt; 0: no solution. If Δ is a perfect square, the solutions are rational and the quadratic factorises.</p><div class=\"worked\">2x² − 4x + 5 = 0:\nΔ = 16 − 40 = −24\nΔ &lt; 0, so no solution</div><div class=\"tip\">Losing the sign of c. With c = −5, −4ac is +20a, not −20a. Use brackets for negative numbers.</div>"}
{"unit":7,"icon":"📍","title":"Vertex form","summary":"y = a(x − h)² + k has vertex (h, k) and axis of symmetry x = h.","detail":"<p>a &gt; 0: the parabola opens up and the vertex is a minimum. a &lt; 0: it opens down and the vertex is a maximum. Complete the square to get this form.</p><div class=\"worked\">y = −2(x + 1)² + 5:\nh = −1, k = 5\nvertex (−1, 5), a maximum\naxis x = −1</div><div class=\"tip\">Taking the sign in the bracket as it is. (x + 1) means h = −1.</div>"}
{"unit":7,"icon":"↔️","title":"Moving y = x²","summary":"Right p: (x − p)². Up q: + q. Reflect in the x-axis: −x².","detail":"<p>A translation or reflection gives a congruent parabola. Only the vertex and the direction change.</p><div class=\"worked\">y = x² moved 1 left and 4 down:\ny = (x + 1)² − 4\nvertex (−1, −4)</div><div class=\"tip\">Writing (x − 1) for a move to the left. Left is plus inside the bracket.</div>"}
{"unit":7,"icon":"✏️","title":"Sketching y = ax² + bx + c","summary":"Mark the y-intercept c, the x-intercepts, the axis x = −b/(2a) and the vertex.","detail":"<p>Find x-intercepts by factorising or the formula. Δ tells you how many there are. The axis of symmetry is halfway between the x-intercepts.</p><div class=\"worked\">y = x² − 6x + 8 = (x − 2)(x − 4):\nx-intercepts 2 and 4\naxis x = 3\nvertex (3, −1)\ny-intercept 8</div><div class=\"tip\">Forgetting the y-intercept. Put x = 0: it is always c.</div>"}
{"unit":7,"icon":"📈","title":"Quadratic inequalities","summary":"Sketch the parabola, then read where it is above or below the x-axis.","detail":"<p>For a &gt; 0: \"&lt; 0\" is between the x-intercepts. \"&gt; 0\" is outside them, in two parts. Use ≤ or ≥ to include the intercepts.</p><div class=\"worked\">(x − 1)(x − 6) ≤ 0:\n1 ≤ x ≤ 6\n(x − 1)(x − 6) &gt; 0:\nx &lt; 1 or x &gt; 6</div><div class=\"tip\">Writing 6 &lt; x &lt; 1 for the outside parts. That has no values; write two parts with \"or\".</div>"}
{"unit":6,"icon":"📦","title":"Prisms and cylinders","summary":"V = area of cross-section × length. Surface area = the sum of the areas of all faces.","detail":"<p>For a cylinder, V = πr²h. Its surface is two circles and a rectangle that wraps round: S = 2πr² + 2πrh.</p><div class=\"worked\">Cylinder, r = 2 cm, h = 9 cm:\nV = π × 4 × 9 = 36π cm³\nS = 8π + 36π = 44π cm²</div><div class=\"tip\">Leaving out a face. An open tank has no top, so count only the faces that are there.</div>"}
{"unit":6,"icon":"🔺","title":"Pyramids and cones","summary":"V = ⅓ × base area × height. A cone's curved surface is πrs, where s is the slant height.","detail":"<p>The height is the perpendicular height. Use Pythagoras to get the slant height (cone) or the height of a triangular face (pyramid).</p><div class=\"worked\">Cone, r = 12 cm, h = 5 cm:\ns = √(144 + 25) = 13 cm\nS = 144π + 156π = 300π cm²</div><div class=\"tip\">Using the slant height in V = ⅓πr²h. The volume needs the perpendicular height.</div>"}
{"unit":6,"icon":"🌐","title":"Spheres","summary":"V = 4/3 πr³ and S = 4πr². A hemisphere is half a sphere.","detail":"<p>A solid hemisphere also has a flat circle face of area πr².</p><div class=\"worked\">Sphere, r = 2 cm:\nV = 4/3 × π × 8 = 32π/3 cm³\nS = 4 × π × 4 = 16π cm²</div><div class=\"tip\">Squaring instead of cubing. Volume uses r³; area uses r².</div>"}
{"unit":6,"icon":"🔍","title":"Enlargement: k² and k³","summary":"If lengths are multiplied by k, areas are multiplied by k² and volumes by k³.","detail":"<p>Find k from two matching lengths. If you know two areas, k² is their ratio, so k = √(area ratio).</p><div class=\"worked\">Lengths × 2 (k = 2):\nsurface area × 4\nvolume × 8</div><div class=\"tip\">Multiplying a volume by k. Volume changes by k³.</div>"}
{"unit":8,"icon":"📐","title":"Angle facts","summary":"Triangle angles add to 180°. An exterior angle equals the two opposite interior angles.","detail":"<p>Base angles of an isosceles triangle are equal. A convex polygon with n sides has angle sum (n − 2) × 180°. Its exterior angles add to 360°.</p><div class=\"worked\">Regular hexagon:\nangle sum = 4 × 180° = 720°\neach angle = 120°\neach exterior angle = 60°</div><div class=\"tip\">Using 360° for every polygon. Only the exterior angles always add to 360°.</div>"}
{"unit":8,"icon":"🟰","title":"Congruence tests","summary":"SSS, SAS, AAS and RHS prove two triangles congruent.","detail":"<p>In SAS the angle must be between the two sides. In AAS the side must match in both triangles. RHS needs a right angle, the hypotenuse and one other side. Write the vertices in matching order: △ABC ≡ △PQR.</p><div class=\"worked\">AB = PQ, ∠B = ∠Q, BC = QR:\n△ABC ≡ △PQR (SAS)</div><div class=\"tip\">Using AAA or SSA for congruence. Neither is a congruence test.</div>"}
{"unit":8,"icon":"🔁","title":"Similar triangles","summary":"AAA, SSS, SAS and RHS prove two triangles similar. Matching sides are in the same ratio.","detail":"<p>A line parallel to one side of a triangle cuts off a smaller similar triangle. Use the whole side, not the part, in the ratio.</p><div class=\"worked\">PQ ∥ BC, AP = 3, AB = 9, PQ = 4:\nk = 9 ÷ 3 = 3\nBC = 3 × 4 = 12</div><div class=\"tip\">Using PB instead of AB. The small triangle matches the whole triangle.</div>"}
{"unit":108,"icon":"🧾","title":"Writing a congruence proof","summary":"Name the two triangles, give three facts with reasons, then state the test.","detail":"<p>Each line has a reason: given, common side, vertically opposite, alternate angles, and so on. After the test, matching sides and angles are equal.</p><div class=\"worked\">In △PQS and △RQS:\nPQ = RQ (given)\nPS = RS (given)\nQS is common\n△PQS ≡ △RQS (SSS)</div><div class=\"tip\">Writing the test before the three facts. The facts come first; the test is the conclusion.</div>"}
{"unit":108,"icon":"🔗","title":"Proving triangles similar","summary":"Two pairs of equal angles (AAA), or sides in equal ratios with SSS or SAS.","detail":"<p>A common angle and a pair of parallel lines often give the two angles. Then matching sides give equal ratios, which you can cross-multiply.</p><div class=\"worked\">∠X common, ∠XYZ = ∠XWV:\n△XYZ ~ △XWV (AAA)\nXY/XW = XZ/XV</div><div class=\"tip\">Matching the wrong sides. Match sides opposite equal angles.</div>"}
{"unit":108,"icon":"✂️","title":"Midpoints and parallel lines","summary":"The interval joining the midpoints of two sides is parallel to the third side and half as long.","detail":"<p>Conversely, if AP/AB = AQ/AC, then PQ ∥ BC (SAS similarity, then corresponding angles).</p><div class=\"worked\">M, N midpoints of XY, XZ, YZ = 14:\nMN ∥ YZ\nMN = 7</div><div class=\"tip\">Saying PQ ∥ BC because the parts are equal. Compare ratios, not lengths.</div>"}
{"unit":12,"icon":"🎯","title":"Exact values and obtuse angles","summary":"sin(180° − θ) = sin θ and cos(180° − θ) = −cos θ.","detail":"<p>Learn sin, cos and tan of 30°, 45° and 60° from the two special triangles. Cosine is negative for obtuse angles; sine is positive.</p><div class=\"worked\">sin 135° = sin 45° = √2/2\ncos 150° = −cos 30° = −√3/2</div><div class=\"tip\">Taking sin⁻¹ and forgetting the obtuse answer. If sin θ = k, θ can also be 180° minus the calculator angle.</div>"}
{"unit":12,"icon":"📏","title":"The sine rule","summary":"a/sin A = b/sin B = c/sin C. Use it with two angles and a side, or two sides and a non-included angle.","detail":"<p>Each side is matched with the angle opposite it. When you find an angle, check whether 180° minus it also fits (the ambiguous case).</p><div class=\"worked\">A = 50°, B = 60°, a = 10:\nb = 10 sin 60° ÷ sin 50°\nb ≈ 11.3</div><div class=\"tip\">Pairing a side with an angle next to it. The angle must be opposite the side.</div>"}
{"unit":12,"icon":"📐","title":"The cosine rule","summary":"c² = a² + b² − 2ab cos C. Use it with two sides and the included angle, or three sides.","detail":"<p>For an angle, rearrange: cos C = (a² + b² − c²)/(2ab). A negative cosine means an obtuse angle.</p><div class=\"worked\">a = 4, b = 6, C = 60°:\nc² = 16 + 36 − 24\nc² = 28\nc = 2√7</div><div class=\"tip\">Working out (a² + b² − 2ab) first and then multiplying by cos C. Multiply 2ab cos C first, then subtract.</div>"}
{"unit":12,"icon":"🔺","title":"Area and 3D problems","summary":"Area = ½ab sin C, where C is the angle between sides a and b.","detail":"<p>In 3D, find a right-angled triangle inside the solid and draw it flat. For bearings, measure clockwise from north.</p><div class=\"worked\">a = 10, b = 7, C = 30°:\nArea = ½ × 10 × 7 × ½\nArea = 17.5</div><div class=\"tip\">Using an angle that is not between the two sides. Find the included angle first.</div>"}
{"unit":9,"icon":"🔢","title":"Fractional and negative indices","summary":"a<sup>1/n</sup> is the nth root of a. a<sup>−n</sup> is 1/aⁿ.","detail":"<p>For a<sup>m/n</sup>, take the nth root first, then the power m. The index laws work for fractional indices too: add to multiply, subtract to divide.</p><div class=\"worked\">16<sup>−3/2</sup>:\n16<sup>1/2</sup> = 4\n4³ = 64\n16<sup>−3/2</sup> = 1/64</div><div class=\"tip\">Making the answer negative. A negative index means the reciprocal.</div>"}
{"unit":9,"icon":"📈","title":"Exponential graphs and growth","summary":"y = k × aˣ cuts the y-axis at k. If a is more than 1 it grows; if a is between 0 and 1 it decays.","detail":"<p>The x-axis is an asymptote: the graph gets close to it but never touches it. For growth of r% each period, multiply by 1 + r/100. For a fall of r%, multiply by 1 − r/100.</p><div class=\"worked\">800 falls by 5% each year:\nN = 800 × 0.95ᵗ\nt = 2: N = 800 × 0.9025\nN = 722</div><div class=\"tip\">Multiplying k and a first. In k × aˣ, work out the power before you multiply by k.</div>"}
{"unit":9,"icon":"⚖️","title":"Exponential equations","summary":"Write both sides as powers of the same base. Then the indices are equal.","detail":"<p>Look for a common base such as 2, 3, 5 or 10. If there is a term like 4ˣ and a term like 2ˣ, let u = 2ˣ, because 4ˣ = (2ˣ)².</p><div class=\"worked\">4ˣ = 8:\n2²ˣ = 2³\n2x = 3\nx = 3/2</div><div class=\"tip\">Dividing by the base. If 4ˣ = 8, x is not 8 ÷ 4.</div>"}
{"unit":9,"icon":"🔑","title":"What a logarithm is","summary":"logₐ y = x means aˣ = y. The log is the index.","detail":"<p>Read log₂ 8 as “2 to what power is 8?”. To solve a log equation, write it as a power first.</p><div class=\"worked\">log₅ x = 2:\nx = 5²\nx = 25</div><div class=\"tip\">Mixing up the base and the answer. The small number is the base of the power.</div>"}
{"unit":14,"icon":"🧮","title":"Log laws","summary":"logₐ x + logₐ y = logₐ (xy). logₐ x − logₐ y = logₐ (x/y). logₐ (xⁿ) = n logₐ x.","detail":"<p>Also logₐ 1 = 0 and logₐ a = 1. The laws work only when the bases are the same.</p><div class=\"worked\">log₂ 20 − log₂ 5:\n= log₂ (20 ÷ 5)\n= log₂ 4\n= 2</div><div class=\"tip\">Writing log (x + y) as log x + log y. Adding logs multiplies the numbers: log x + log y = log (xy).</div>"}
{"unit":14,"icon":"🔁","title":"Change of base","summary":"log<sub>b</sub> c = log₁₀ c ÷ log₁₀ b.","detail":"<p>Use it when the calculator has only log₁₀, or change to a base that makes both logs whole numbers. It also solves aˣ = c: x = log₁₀ c ÷ log₁₀ a.</p><div class=\"worked\">2ˣ = 10:\nx = log₁₀ 10 ÷ log₁₀ 2\nx ≈ 1 ÷ 0.3010\nx ≈ 3.32</div><div class=\"tip\">Dividing the wrong way round. The log of the base goes on the bottom.</div>"}
{"unit":14,"icon":"📉","title":"Log graphs","summary":"y = logₐ x (a above 1) crosses the x-axis at (1, 0) and passes through (a, 1).","detail":"<p>It is the reflection of y = aˣ in the line y = x. The y-axis (x = 0) is an asymptote, and x must be positive. y = logₐ (x − h) is the same graph moved h units to the right.</p><div class=\"worked\">y = log₂ (x − 5):\nasymptote x = 5\ncrosses the x-axis at x = 6</div><div class=\"tip\">Moving the graph the wrong way. (x − 5) moves it right; (x + 5) moves it left.</div>"}
{"unit":14,"icon":"⏱️","title":"Log equations and time problems","summary":"Combine the logs into one, write it as a power, solve, then check that every log is of a positive number.","detail":"<p>For “how long” questions, get the power alone, take log₁₀ of both sides, and divide. For whole years, round up to the first year that works.</p><div class=\"worked\">100 × 3ᵗ = 700:\n3ᵗ = 7\nt = log₁₀ 7 ÷ log₁₀ 3\nt ≈ 1.77</div><div class=\"tip\">Keeping a value that makes a log negative or zero inside. Reject it.</div>"}
{"unit":11,"icon":"⭕","title":"Equation of a circle","summary":"(x − h)² + (y − k)² = r² has centre (h, k) and radius r.","detail":"<p>With centre (0, 0) it is x² + y² = r². If the brackets are expanded, complete the square for x and for y to find the centre and radius.</p><div class=\"worked\">x² + y² − 4x + 10y + 13 = 0:\n(x − 2)² + (y + 5)² = −13 + 4 + 25\n(x − 2)² + (y + 5)² = 16\ncentre (2, −5), radius 4</div><div class=\"tip\">Using the wrong signs. (y + 5)² means k = −5. Also, the number on the right is r², not r.</div>"}
{"unit":11,"icon":"↗️","title":"The hyperbola","summary":"y = a/x has two branches. The x-axis and the y-axis are asymptotes.","detail":"<p>An asymptote is a line that the graph gets close to but never meets. y = a/(x − h) moves the graph h units to the right. y = a/x + k moves it k units up.</p><div class=\"worked\">y = 5/(x − 2) + 3:\nvertical asymptote x = 2\nhorizontal asymptote y = 3</div><div class=\"tip\">Moving the graph the wrong way. (x − 2) moves it right; (x + 2) moves it left.</div>"}
{"unit":11,"icon":"✖️","title":"Where a line meets a curve","summary":"Solve the two equations together. There can be 0, 1 or 2 points.","detail":"<p>Substitute the line into the curve to get a quadratic equation. Solve for x, then use the line to find y. One solution means the line is a tangent. No solution means they do not meet.</p><div class=\"worked\">y = x − 2 and y = 8/x:\nx² − 2x = 8\n(x − 4)(x + 2) = 0\npoints (4, 2) and (−2, −4)</div><div class=\"tip\">Stopping at x. A point needs both coordinates.</div>"}
{"unit":11,"icon":"🗺️","title":"Regions of the plane","summary":"y &gt; mx + c is above the line. y &lt; mx + c is below it.","detail":"<p>Use a solid line for ≤ or ≥ and a dashed line for &lt; or &gt;. Test one point that is not on the line. x² + y² ≤ r² is the inside of a circle and the circle itself.</p><div class=\"worked\">Is (0, 0) in y ≥ 3x − 2?\n0 ≥ −2 is true\nSo shade the side with (0, 0)</div><div class=\"tip\">Using a dashed line for ≤ or ≥. The points on the line are in the region, so the line is solid.</div>"}
{"unit":15,"icon":"🔗","title":"Union, intersection and complement","summary":"P(A ∪ B) = P(A) + P(B) − P(A ∩ B). P(not A) = 1 − P(A).","detail":"<p>A ∪ B means A or B or both. A ∩ B means both. If A and B are mutually exclusive, they cannot happen together, so P(A ∩ B) = 0.</p><div class=\"worked\">P(A) = 0.6, P(B) = 0.3, P(A ∩ B) = 0.2:\n0.6 + 0.3 − 0.2 = 0.7\nso P(A ∪ B) = 0.7</div><div class=\"tip\">Counting the overlap twice. Subtract P(A ∩ B) once.</div>"}
{"unit":15,"icon":"🎯","title":"Conditional probability","summary":"P(A | B) is the probability of A given that B has happened.","detail":"<p>P(A | B) = P(A ∩ B) ÷ P(B). In a table or Venn diagram, look only at B: count the part of B that is also in A, then divide by the total of B.</p><div class=\"worked\">20 people like tea. 7 of them also like coffee:\nP(coffee | tea) = 7/20</div><div class=\"tip\">Dividing by the total of everybody. After “given that”, use only that group.</div>"}
{"unit":15,"icon":"🎲","title":"Independent events","summary":"A and B are independent if P(A ∩ B) = P(A) × P(B).","detail":"<p>Independent means that one event does not change the probability of the other, so P(A | B) = P(A). This is not the same as mutually exclusive.</p><div class=\"worked\">P(A) = 0.5, P(B) = 0.8, P(A ∩ B) = 0.3:\n0.5 × 0.8 = 0.4\n0.4 is not 0.3, so not independent</div><div class=\"tip\">Multiplying P(A) and P(B) when the events are not independent. Use P(A) × P(B | A) instead.</div>"}
{"unit":15,"icon":"🌳","title":"With and without replacement","summary":"Multiply along the branches. Add the results of different paths.","detail":"<p>With replacement, the probabilities stay the same. Without replacement, the total goes down by 1, and so does the number of the type you took. For “at least one”, use 1 − P(none).</p><div class=\"worked\">3 red and 6 blue, no replacement:\nP(both red) = 3/9 × 2/8\n= 6/72 = 1/12</div><div class=\"tip\">Forgetting the second order. “One of each” can be red then blue, or blue then red.</div>"}
{"unit":16,"icon":"📐","title":"Direct proportion","summary":"y ∝ x means y = kx. y ∝ x² means y = kx².","detail":"<p>k is the constant of proportionality. Write the formula with k, use the given pair to find k, then use the formula. The graph of y against x (or x²) is a straight line through the origin, and its gradient is k.</p><div class=\"worked\">y ∝ x², y = 24 when x = 2:\n24 = k × 4, so k = 6\ny = 6x²</div><div class=\"tip\">Forgetting the square or the root when you find k.</div>"}
{"unit":16,"icon":"⚖️","title":"Inverse proportion","summary":"y ∝ 1/x means y = k/x, so xy is always k.","detail":"<p>When one goes up, the other goes down. If x is doubled, y is halved. y ∝ 1/x² means y = k/x², so x²y is always k.</p><div class=\"worked\">y ∝ 1/x, y = 14 when x = 3:\nk = 3 × 14 = 42\ny = 42/x</div><div class=\"tip\">Thinking that y goes down by the same amount each time. The product stays the same, not the difference.</div>"}
{"unit":16,"icon":"🧩","title":"Several variables","summary":"If a ∝ b and a ∝ 1/c, then a = kb/c.","detail":"<p>Put every directly proportional part on the top and every inversely proportional part on the bottom. Use only one constant k.</p><div class=\"worked\">a = kb/c, a = 10 when b = 6, c = 3:\n10 = k × 6/3\nk = 5, so a = 5b/c</div><div class=\"tip\">Using a different k for each variable. One formula has one k.</div>"}
{"unit":16,"icon":"📊","title":"Percentage change in proportion","summary":"Change the percentage to a multiplier, then use the power in the formula.","detail":"<p>An increase of 10% is × 1.1. A decrease of 10% is × 0.9. If y ∝ x², y is multiplied by the square. If y ∝ 1/x, divide by the multiplier.</p><div class=\"worked\">y ∝ x², x increases by 30%:\n1.3² = 1.69\ny increases by 69%</div><div class=\"tip\">Squaring the percentage. 30% does not become 900% or 60%.</div>"}
{"unit":18,"icon":"📏","title":"Quartiles and the interquartile range","summary":"IQR = Q3 − Q1. It measures the spread of the middle 50% of the data.","detail":"<p>Put the values in order and find the median. If the number of values is odd, leave the median out. Q1 (the lower quartile) is the median of the lower half. Q3 (the upper quartile) is the median of the upper half.</p><div class=\"worked\">2, 4, 5, 9, 10, 11, 15, 18, 20:\nmiddle value: 10\nQ1 = (4 + 5) ÷ 2 = 4.5\nQ3 = (15 + 18) ÷ 2 = 16.5\nIQR = 16.5 − 4.5 = 12</div><div class=\"tip\">Forgetting to put the values in order first.</div>"}
{"unit":18,"icon":"📦","title":"Box plots and outliers","summary":"A box plot shows the minimum, Q1, the median, Q3 and the maximum.","detail":"<p>Each of the 4 parts holds about 25% of the data. A value is an outlier if it is more than 1.5 × IQR below Q1 or above Q3. An outlier is drawn as a dot. A long tail on the right means positively skewed. A long tail on the left means negatively skewed.</p><div class=\"worked\">Q1 = 12, Q3 = 22:\nIQR = 10\n1.5 × 10 = 15\nupper limit = 22 + 15 = 37\nlower limit = 12 − 15 = −3</div><div class=\"tip\">Measuring 1.5 × IQR from the median. Measure it from Q1 and Q3, the ends of the box.</div>"}
{"unit":18,"icon":"🎯","title":"Standard deviation","summary":"The standard deviation (σ) shows how far the values are from the mean.","detail":"<p>A small σ means that the values are close to the mean. On your calculator, use σ (divide by n), not s (divide by n − 1). To compare two results, find how many standard deviations each one is from its mean: (value − mean) ÷ σ.</p><div class=\"worked\">1, 3, 8:\nmean = 4\nsquares: 9, 1, 16\nσ = √(26 ÷ 3)\nσ = 2.9 (1 decimal place)</div><div class=\"tip\">Reading s instead of σ on the calculator. The answer is then too big.</div>"}
{"unit":18,"icon":"📈","title":"Scatter plots and lines of best fit","summary":"A scatter plot shows if two quantities are related. A line of best fit shows the trend.","detail":"<p>If the points go up from left to right, the relationship is positive. If they go down, it is negative. It is strong if the points are close to a line. Use two points on the line to find its equation, then use the equation to predict. Interpolation is a prediction inside the range of the data. Extrapolation is outside the range, so it is less reliable.</p><div class=\"worked\">y = 4x + 7, data from x = 2 to x = 10:\nx = 6: y = 31 (interpolation)\nx = 15: y = 67 (extrapolation)</div><div class=\"tip\">Using two data points that are not on the line. Choose two points on the line itself.</div>"}
{"unit":17,"icon":"🔤","title":"The language of polynomials","summary":"A polynomial is a sum of terms. Every power of x is a whole number.","detail":"<p>The degree is the highest power of x. The leading term is the term with the highest power, and its number is the leading coefficient. A monic polynomial has leading coefficient 1. The constant term has no x. P(a) means: replace x with a.</p><div class=\"worked\">P(x) = 6x⁴ − x³ + 8:\ndegree: 4\nleading coefficient: 6\nconstant term: 8\nP(1) = 6 − 1 + 8 = 13</div><div class=\"tip\">Using the first term as the leading term. Look for the highest power, because the terms can be in any order.</div>"}
{"unit":17,"icon":"➕","title":"Add, subtract and multiply","summary":"Collect like terms. To multiply, multiply every term by every term.","detail":"<p>To subtract, change every sign in the second polynomial, then collect like terms. When you multiply two polynomials, the degrees add.</p><div class=\"worked\">(x − 3)(x² + 2x + 5):\nx(x² + 2x + 5) = x³ + 2x² + 5x\n−3(x² + 2x + 5) = −3x² − 6x − 15\nanswer: x³ − x² − x − 15</div><div class=\"tip\">Changing only the first sign when you subtract. Every sign in the second polynomial changes.</div>"}
{"unit":17,"icon":"🧩","title":"Solving with factors","summary":"If a product is 0, then one of its factors is 0.","detail":"<p>Take out the common factor first. Then factorise the part that is left. Make each factor equal to 0. A cubic equation can have 1, 2 or 3 different real solutions.</p><div class=\"worked\">x³ − x² − 12x = 0:\nx(x² − x − 12) = 0\nx(x − 4)(x + 3) = 0\nx = 0, x = 4 or x = −3</div><div class=\"tip\">Dividing both sides by x. You then lose the solution x = 0.</div>"}
{"unit":17,"icon":"📈","title":"Sketching polynomials","summary":"Use the zeros, the y-intercept and the sign of y between the zeros.","detail":"<p>At a zero from a single factor, the graph crosses the x-axis. At a zero from a squared factor, the graph touches the x-axis and turns back. If the leading coefficient of a cubic is positive, the graph goes up on the right side.</p><div class=\"worked\">y = (x + 4)(x − 1)²:\ncrosses at x = −4\ntouches at x = 1\ny-intercept: 4 × 1 = 4</div><div class=\"tip\">Using the wrong sign for a zero. The factor (x + 4) gives x = −4.</div>"}
{"unit":19,"icon":"🧭","title":"The four quadrants","summary":"cos is the x-coordinate and sin is the y-coordinate of a point on the unit circle.","detail":"<p>Angles start from the positive x-axis and turn anticlockwise. In the first quadrant all are positive. In the second only sin is positive, in the third only tan, and in the fourth only cos. The related angle is the acute angle to the x-axis.</p><div class=\"worked\">tan 150°:\nsecond quadrant, so tan is negative\nrelated angle: 180° − 150° = 30°\ntan 150° = −tan 30° = −√3/3</div><div class=\"tip\">Measuring the related angle from the y-axis. Always measure it to the x-axis.</div>"}
{"unit":19,"icon":"🔍","title":"Solving trigonometric equations","summary":"Most equations have two solutions from 0° to 360°.","detail":"<p>1. Find the related angle r. 2. Use the sign to choose two quadrants. 3. Write the angles: r, 180° − r, 180° + r or 360° − r. If sin x or cos x is squared, take both the positive and the negative square root.</p><div class=\"worked\">2 sin x = −√2:\nsin x = −√2/2\nrelated angle: 45°\nsine is negative in the third and fourth quadrants\nx = 225° or x = 315°</div><div class=\"tip\">Giving only the calculator's answer. There is usually a second solution in another quadrant.</div>"}
{"unit":19,"icon":"🌊","title":"Graphs of sin, cos and tan","summary":"The graphs of sin x and cos x are waves between −1 and 1. They repeat every 360°.","detail":"<p>In y = a sin x + c, a is the amplitude (the height above the middle line) and y = c is the middle line. The period is the length of one full wave. The period of y = sin nx is 360° ÷ n. The graph of y = tan x repeats every 180°.</p><div class=\"worked\">y = 2 sin 3x + 5:\namplitude: 2\ngreatest value: 5 + 2 = 7\nleast value: 5 − 2 = 3\nperiod: 360° ÷ 3 = 120°</div><div class=\"tip\">Using the greatest value as the amplitude. Measure from the middle line, not from the x-axis.</div>"}
{"unit":19,"icon":"🥧","title":"Degrees and radians","summary":"π radians = 180°. A full turn is 2π radians.","detail":"<p>To change degrees to radians, multiply by π/180. To change radians to degrees, replace π with 180°. If a question gives the domain in terms of π, give the answers in radians.</p><div class=\"worked\">40° in radians:\n40 × π/180 = 2π/9\n5π/9 radians in degrees:\n5 × 180° ÷ 9 = 100°</div><div class=\"tip\">Leaving the calculator in the wrong mode. Check if it shows D (degrees) or R (radians).</div>"}
{"unit":20,"icon":"⚙️","title":"Function notation","summary":"f(x) is the output of the function f for the input x.","detail":"<p>A relation is a function if each x-value has only one y-value. The vertical line test: a vertical line never cuts the graph of a function more than once. To find f(a), replace every x with a, in brackets.</p><div class=\"worked\">f(x) = x² + 5x, f(−4):\n(−4)² + 5 × (−4)\n= 16 − 20\n= −4</div><div class=\"tip\">Leaving out the brackets for a negative number. (−4)² is 16, not −16.</div>"}
{"unit":20,"icon":"↔️","title":"Domain","summary":"The domain is the set of x-values that you can use.","detail":"<p>There are three common limits. A denominator cannot be 0. The number under a square root must be 0 or more. The number in a logarithm must be more than 0.</p><div class=\"worked\">y = √(2x + 10):\n2x + 10 ≥ 0\n2x ≥ −10\nx ≥ −5</div><div class=\"tip\">Writing x > −5 for a square root. √0 = 0, so the end point is included.</div>"}
{"unit":20,"icon":"↕️","title":"Range","summary":"The range is the set of y-values that you can get.","detail":"<p>Find the least and greatest values of y. For a parabola, use the vertex. If the domain is limited, also check the y-values at both ends.</p><div class=\"worked\">y = (x − 3)² − 8:\n(x − 3)² ≥ 0\nleast value of y: −8\nrange: y ≥ −8</div><div class=\"tip\">Using only the two end points of the domain. The vertex can be lower or higher than both.</div>"}
{"unit":20,"icon":"🪞","title":"Moving and reflecting graphs","summary":"Changes outside f move the graph up or down. Changes inside f move it left or right.","detail":"<p>y = f(x) + k moves the graph up k units. y = f(x − h) moves it right h units. y = −f(x) is a reflection in the x-axis. y = f(−x) is a reflection in the y-axis.</p><div class=\"worked\">y = x³, 4 units right and 1 unit down:\nreplace x with x − 4: y = (x − 4)³\nsubtract 1: y = (x − 4)³ − 1</div><div class=\"tip\">Moving f(x + 3) to the right. It moves to the left, because x must be 3 smaller to give the same value.</div>"}
{"unit":113,"icon":"⭕","title":"Angles in a circle","summary":"The angle at the centre is twice the angle at the circumference on the same arc.","detail":"<p>Angles at the circumference on the same arc are equal. The angle in a semicircle is 90°. Opposite angles of a cyclic quadrilateral add to 180°.</p><div class=\"worked\">angle at the centre: 96°\nangle at the circumference: 96° ÷ 2 = 48°\nopposite angle in a cyclic quadrilateral: 180° − 48° = 132°</div><div class=\"tip\">Using two angles that stand on different arcs. Check that both angles start from the same two points.</div>"}
{"unit":113,"icon":"📐","title":"Chords and tangents","summary":"A tangent is perpendicular to the radius at the point where it touches the circle.","detail":"<p>The line from the centre to the midpoint of a chord is perpendicular to the chord, so you can use Pythagoras. Two tangents from the same point are equal. The angle between a tangent and a chord equals the angle in the alternate segment (the segment on the other side of the chord).</p><div class=\"worked\">radius 10 cm, chord 16 cm:\nhalf of the chord: 8 cm\ndistance from the centre: √(10² − 8²) = 6 cm</div><div class=\"tip\">Using the whole chord in Pythagoras. Use half of the chord.</div>"}
{"unit":113,"icon":"✖️","title":"Intersecting chords and secants","summary":"If two lines through M cut a circle, the products of the lengths from M are equal.","detail":"<p>For lines that cut the circle at A, B and at C, D: MA × MB = MC × MD. This is true when M is inside or outside the circle. If MT is a tangent, then MA × MB = MT².</p><div class=\"worked\">MA = 2, MB = 18, MT is a tangent:\nMT² = 2 × 18 = 36\nMT = 6</div><div class=\"tip\">Using AB instead of MB when M is outside the circle. Measure every length from M.</div>"}
{"unit":117,"icon":"➗","title":"Dividing polynomials","summary":"P(x) = divisor × quotient + remainder.","detail":"<p>Divide the leading terms, multiply back, subtract, and repeat. Stop when the degree of the remainder is less than the degree of the divisor. Write 0x² or 0x for a missing term.</p><div class=\"worked\">(x² + 5x + 9) ÷ (x + 2):\nx² ÷ x = x, leaves 3x + 9\n3x ÷ x = 3, leaves 3\nx² + 5x + 9 = (x + 2)(x + 3) + 3</div><div class=\"tip\">Forgetting a missing term. Write x³ − 2x as x³ + 0x² − 2x.</div>"}
{"unit":117,"icon":"🎯","title":"Remainder and factor theorems","summary":"When P(x) is divided by x − a, the remainder is P(a).","detail":"<p>If P(a) = 0, then x − a is a factor of P(x). If x − a is a factor, then P(a) = 0. You do not need long division to find the remainder.</p><div class=\"worked\">P(x) = x³ + x − 10:\nP(2) = 8 + 2 − 10 = 0, so x − 2 is a factor\nP(−1) = −1 − 1 − 10 = −12\nremainder for x + 1: −12</div><div class=\"tip\">Using the wrong sign. For the divisor x + 1, find P(−1).</div>"}
{"unit":117,"icon":"🔓","title":"Factorising a cubic","summary":"Find one zero, divide, then factorise the quadratic.","detail":"<p>Test numbers that divide the constant term: ±1, ±2 and so on. When P(a) = 0, divide P(x) by x − a. Then factorise the quadratic, or use the quadratic formula.</p><div class=\"worked\">x³ − 2x² − 5x + 6:\nP(1) = 0, so x − 1 is a factor\ndivide: (x − 1)(x² − x − 6)\n= (x − 1)(x − 3)(x + 2)</div><div class=\"tip\">Stopping at the quadratic. Check if it factorises again.</div>"}
{"unit":120,"icon":"🔁","title":"Finding an inverse function","summary":"The inverse function does the opposite of f. It takes each output back to its input.","detail":"<p>Swap x and y, then make y the subject. The domain of the inverse is the range of f. The range of the inverse is the domain of f. The graphs are reflections of each other in the line y = x.</p><div class=\"worked\">y = 4x + 1:\nswap: x = 4y + 1\nx − 1 = 4y\ny = (x − 1)/4</div><div class=\"tip\">Reading the inverse as 1/f(x). The −1 in f<sup>−1</sup>(x) is not a power.</div>"}
{"unit":120,"icon":"📏","title":"When does an inverse function exist?","summary":"Use the horizontal line test.","detail":"<p>If a horizontal line cuts the graph more than once, two inputs have the same output, so f has no inverse function. You can limit the domain so that the graph only goes up or only goes down.</p><div class=\"worked\">f(x) = x², x ≥ 0:\nthe graph only goes up\ninverse function: y = √x</div><div class=\"tip\">Writing y = ±√x. A function gives only one output, so use the domain to choose the sign.</div>"}
{"unit":120,"icon":"🔗","title":"Composite functions","summary":"f(g(x)) means: do g first, then do f.","detail":"<p>Work from the inside to the outside. Put the whole of g(x), in brackets, in the place of x in f. The order matters: f(g(x)) and g(f(x)) are usually different.</p><div class=\"worked\">f(x) = x², g(x) = x + 5:\nf(g(x)) = (x + 5)²\ng(f(x)) = x² + 5</div><div class=\"tip\">Working from left to right. The function next to x comes first.</div>"}
'''


# ============================================================================ the independent computation (val)
SUMMARY_JSONL = r'''
{"unit":1,"title":"Compound interest, any period","steps":{"t":"$3000 at 8% p.a., compounded quarterly for 2 years. Find the interest.","l":[["Find the rate for one quarter.","R = 0.08 ÷ 4 = 0.02"],["Count the quarters.","n = 2 × 4 = 8"],["Put the numbers in the formula.","A = 3000 × 1.02⁸<br>A = $3514.98"],["Subtract the amount invested.","3514.98 − 3000<br>= $514.98"]]},"video":{"id":"FZBxvzAaGy4","title":"The difference between Simple and Compound Interest","channel":"Eddie Woo","len":"8:54"}}
{"unit":2,"title":"Multiply and expand surds","figs":[{"need":"H","t":"area","a":"√5","b":"√3","r":0.775,"cells":["5","√15","√15","3"],"alt":"A square with side √5 + √3, cut into four parts: a square with area 5, two rectangles with area √15 each, and a square with area 3."}],"cap":"(√5 + √3)² is the whole square. The two middle parts make 2√15."}
{"unit":2,"title":"Rationalise the denominator","steps":{"t":"6/(√7 − 2)","l":[["Find the conjugate of the bottom. Change the sign in the middle.","√7 + 2"],["Multiply the top and the bottom by it.","6(√7 + 2)/<br>((√7 − 2)(√7 + 2))"],["Expand the bottom: a² − b².","7 − 4 = 3"],["Divide 6 by 3.","2(√7 + 2)<br>= 2√7 + 4"]]},"video":{"id":"altB_OEHu08","title":"Rationalising Binomial Denominators","channel":"Eddie Woo","len":"8:15"}}
{"unit":3,"title":"Equations and inequalities","figs":[{"need":"H","t":"numberline","from":-6,"to":1,"step":1,"pts":[{"v":-3,"open":1}],"ray":"left","alt":"Number line from −6 to 1. An open circle at −3, and an arrow from it to the left."}],"cap":"x < −3: the open circle means that −3 is not included."}
{"unit":3,"title":"Factorising ax² + bx + c","worked":"2x² + 7x + 3:\n2 × 3 = 6, and 6 + 1 = 7\n= 2x² + 6x + x + 3\n= 2x(x + 3) + (x + 3)\n= (2x + 1)(x + 3)","steps":{"t":"6x² − 5x − 4","l":[["Multiply a by c.","6 × (−4) = −24"],["Find two numbers that multiply to −24 and add to −5.","−8 and 3"],["Split the middle term.","6x² − 8x + 3x − 4"],["Factorise in pairs.","2x(3x − 4) + (3x − 4)"],["Take out the common bracket.","(3x − 4)(2x + 1)"],["Expand to check.","6x² + 3x − 8x − 4 ✓"]]},"video":{"id":"vt491JmFgP0","title":"Factorising Non-Monic Quadratics: 4 Methods","channel":"Eddie Woo","len":"7:08"}}
{"unit":3,"title":"Algebraic fractions","worked":"1/x − 1/(x + 1):\n= (x + 1 − x)/(x(x + 1))\n= 1/(x(x + 1))","steps":{"t":"3/(x + 2) − 1/(x − 4)","l":[["The common denominator is the product of the two bottoms.","(x + 2)(x − 4)"],["Change each numerator. Keep the brackets.","3(x − 4) − (x + 2)"],["Expand. The minus changes both signs.","3x − 12 − x − 2"],["Collect like terms and factorise.","2x − 14 = 2(x − 7)"],["Write the answer. No factor cancels.","2(x − 7)/<br>((x + 2)(x − 4))"]]}}
{"unit":4,"title":"Equation of a line","figs":[{"need":"H","t":"grid","x":[-1,5],"y":[-1,8],"lines":[{"eq":"y=-2x+7"}],"pts":[{"l":"(1, 5)","at":[1,5]}]}],"cap":"y = −2x + 7: for each 1 to the right, the line goes down 2."}
{"unit":4,"title":"Parallel and perpendicular lines","figs":[{"need":"H","t":"grid","x":[-4,4],"y":[-4,4],"lines":[{"m":4,"c":0,"l":"m = 4"},{"m":-0.25,"c":0,"l":"m = −1/4"}]}],"cap":"The two lines meet at a right angle: 4 × (−1/4) = −1.","video":{"id":"Ut4bl3m95xU","title":"Perpendicular Lines (1 of 2: Using congruent triangles)","channel":"Eddie Woo","len":"6:54"}}
{"unit":4,"title":"Simultaneous equations by elimination","figs":[{"need":"H","t":"grid","x":[-1,7],"y":[-3,5],"lines":[{"m":-0.6666666666666666,"c":4},{"m":1.3333333333333333,"c":-2}],"pts":[{"l":"(3, 2)","at":[3,2]}]}],"cap":"The solution x = 3, y = 2 is the point where the two lines meet.","steps":{"t":"3x + 4y = 10 and 2x − 3y = 1","l":[["Name the equations.","3x + 4y = 10 (1)<br>2x − 3y = 1 (2)"],["Make the y terms the same size.","(1) × 3: 9x + 12y = 30<br>(2) × 4: 8x − 12y = 4"],["The signs are different, so add.","17x = 34<br>x = 2"],["Put x = 2 into (1).","6 + 4y = 10<br>y = 1"],["Check in (2).","4 − 3 = 1 ✓"]]}}
{"unit":5,"title":"Completing the square","worked":"x² + 12x − 4 = 0:\nx² + 12x = 4\nx² + 12x + 36 = 4 + 36\n(x + 6)² = 40\nx = −6 ± 2√10","figs":[{"t":"area","need":"H","a":"x","b":"6","cells":["x²","6x","6x","36"],"open":1,"alt":"A square with side x. A strip x by 6 is joined to its right side and another to its bottom side. The missing corner, 6 by 6 with area 36, is dashed. Together they make a square with side x + 6."}],"cap":"x² + 12x is the square and two strips. The missing corner is 6 × 6 = 36.","steps":{"t":"3x² − 12x − 6 = 0","l":[["Divide every term by 3, so that x² stands alone.","x² − 4x − 2 = 0"],["Move the constant to the right.","x² − 4x = 2"],["Halve the coefficient of x and square it: (−2)² = 4. Add 4 to both sides.","x² − 4x + 4 = 2 + 4"],["Write the left side as a perfect square.","(x − 2)² = 6"],["Take the square root of both sides, with ±.","x − 2 = ±√6"],["Make x the subject.","x = 2 ± √6"]]},"video":{"id":"McDdEw_Fb5E","title":"Beautiful Visual Explanation of Completing the Square","channel":"Eddie Woo","len":"3:34"}}
{"unit":5,"title":"The quadratic formula","steps":{"t":"2x² − 6x + 1 = 0","l":[["Write a, b and c with their signs.","a = 2, b = −6, c = 1"],["Work out b² − 4ac.","36 − 8 = 28"],["Put the numbers in the formula.","x = (6 ± √28)/4"],["Simplify the surd.","√28 = 2√7<br>x = (6 ± 2√7)/4"],["Divide every term by 2.","x = (3 ± √7)/2"]]}}
{"unit":5,"title":"The discriminant","figs":[{"need":"H","t":"grid","x":[-6,6],"y":[-2,5],"style":"sketch","curves":[{"eq":"y=x^2+8x+15"},{"eq":"y=x^2"},{"eq":"y=x^2-8x+17"}],"alt":"Three parabolas that open up. The left one cuts the x-axis twice, the middle one touches it once, and the right one is above it."}],"cap":"Left: Δ > 0, two x-intercepts. Middle: Δ = 0, one. Right: Δ < 0, none."}
{"unit":6,"title":"Prisms and cylinders","figs":[{"need":"H","t":"solid","kind":"cyl","r":{"l":"2","v":2},"h":{"l":"9","v":9}}],"cap":"Two circles and one curved surface. Lengths are in cm."}
{"unit":6,"title":"Pyramids and cones","worked":"Cone, r = 5 cm, h = 12 cm:\ns = √(25 + 144) = 13 cm\nV = ⅓ × 25π × 12\n= 100π cm³\nS = 25π + 65π = 90π cm²","figs":[{"t":"solid","kind":"cone","need":"H","r":{"l":"5","v":5},"h":{"l":"12","v":12},"s":{"l":"13","v":13}}],"cap":"The height, the radius and the slant height make a right-angled triangle. Lengths are in cm.","video":{"id":"hC6zx9WAiC4","title":"Volume of a cone","channel":"Khan Academy","len":"5:44"}}
{"unit":6,"title":"Spheres","figs":[{"need":"H","t":"solid","kind":"sphere","r":{"l":"2","v":2}}],"cap":"The radius goes from the centre to the surface. The length is in cm."}
{"unit":6,"title":"Enlargement: k² and k³","figs":[{"need":"H","t":"solid","kind":"pair","items":[{"kind":"cube","a":{"l":"1","v":1}},{"kind":"cube","a":{"l":"2","v":2}}]}],"cap":"k = 2: one face has 4 times the area, and 8 small cubes fill the large cube."}
{"unit":7,"title":"Vertex form","figs":[{"need":"H","t":"grid","x":[-4,2],"y":[-4,6],"curves":[{"eq":"y=-2x^2-4x+3"}],"lines":[{"x":-1,"dash":true}],"pts":[{"l":"(−1, 5)","at":[-1,5]}]}],"cap":"y = −2(x + 1)² + 5. The dashed line is the axis, x = −1."}
{"unit":7,"title":"Moving y = x²","figs":[{"need":"H","t":"grid","x":[-4,3],"y":[-5,5],"curves":[{"eq":"y=x^2"},{"eq":"y=x^2+2x-3"}],"pts":[{"l":"(−1, −4)","at":[-1,-4]}]}],"cap":"The upper graph is y = x². The lower graph is y = (x + 1)² − 4."}
{"unit":7,"title":"Sketching y = ax² + bx + c","worked":"y = x² − 6x + 8\n= (x − 2)(x − 4):\nx-intercepts 2 and 4\naxis x = 3\nvertex (3, −1)\ny-intercept 8","figs":[{"t":"grid","need":"H","style":"sketch","x":[-1,7],"y":[-2,9],"curves":[{"eq":"y=x^2-6x+8"}],"lines":[{"x":3,"dash":true}],"pts":[{"l":"(0, 8)","at":[0,8]},{"l":"2","at":[2,0]},{"l":"4","at":[4,0]},{"l":"(3, −1)","at":[3,-1]}]}],"cap":"y = x² − 6x + 8. The dashed line is the axis of symmetry, x = 3.","steps":{"t":"y = −x² + 2x + 8","l":[["Look at the sign of a.","a = −1: opens down"],["Put x = 0 to find the y-intercept.","y = 8"],["Put y = 0 to find the x-intercepts. Multiply by −1, then factorise.","x² − 2x − 8 = 0<br>(x − 4)(x + 2) = 0<br>x = 4 or x = −2"],["Find the axis. It is halfway between the x-intercepts.","x = (4 + (−2)) ÷ 2 = 1"],["Put x = 1 into the equation to find the vertex.","y = −1 + 2 + 8 = 9<br>vertex (1, 9)<br>a maximum"],["Mark these points and join them with a smooth curve.","(−2, 0) and (4, 0)<br>(0, 8) and (1, 9)"]]},"video":{"id":"AQ7XCf_b9Qc","title":"Finding Vertex & Graphing a Quadratic Function","channel":"Eddie Woo","len":"7:06"}}
{"unit":7,"title":"Quadratic inequalities","figs":[{"need":"H","t":"grid","x":[-1,8],"y":[-7,5],"style":"sketch","curves":[{"eq":"y=x^2-7x+6"}],"pts":[{"l":"1","at":[1,0]},{"l":"6","at":[6,0]}]}],"cap":"y = (x − 1)(x − 6) is below the x-axis between 1 and 6, and above it outside."}
{"unit":8,"title":"Angle facts","worked":"Triangle ABC, exterior angle at C:\n70° + 50° = 120°\n\nRegular hexagon:\nangle sum = 4 × 180° = 720°\neach angle = 120°\neach exterior angle = 60°","figs":[{"need":"H","t":"tri","sides":{"BC":{"v":6}},"angs":{"BAC":{"l":"70°","v":70},"ABC":{"l":"50°","v":50},"ACD":{"l":"120°","v":120}},"on":{"D":["B","C",1.45]},"segs":["CD"]}],"cap":"The exterior angle at C equals the two opposite interior angles added."}
{"unit":8,"title":"Congruence tests","figs":[{"need":"H","t":"tripair","L":{"pts":["A","B","C"]},"R":{"pts":["P","Q","R"]},"ticks":{"AB":1,"PQ":1,"BC":2,"QR":2},"arcs":{"ABC":1,"PQR":1}}],"cap":"SAS: the equal angle is between the two pairs of equal sides."}
{"unit":8,"title":"Similar triangles","worked":"PQ ∥ BC, AP = 3, PB = 6, PQ = 4:\nAB = 3 + 6 = 9\nk = 9 ÷ 3 = 3\nBC = 3 × 4 = 12","figs":[{"need":"H","t":"nested","pts":["A","B","C","P","Q"],"sides":{"AP":{"l":"3","v":3},"PB":{"l":"6","v":6},"PQ":{"l":"4","v":4},"BC":{"l":"12","v":12}}}],"cap":"△APQ matches the whole triangle ABC, so use AB = 3 + 6 = 9.","video":{"id":"9ThXDY9Y3oU","title":"Similar triangle basics","channel":"Khan Academy","len":"9:17"}}
{"unit":9,"title":"Exponential graphs and growth","worked":"y = 2ˣ cuts the y-axis at 1:\n2⁰ = 1\n\n800 falls by 5% each year:\nN = 800 × 0.95ᵗ\nt = 2: N = 800 × 0.9025\nN = 722","figs":[{"need":"H","t":"grid","x":[-4,3],"y":[-1,8],"curves":[{"fn":"exp","a":2,"k":1}],"pts":[{"l":"(0, 1)","at":[0,1]}]}],"cap":"y = 2ˣ cuts the y-axis at 1. On the left it gets close to the x-axis but never touches it."}
{"unit":9,"title":"Exponential equations","steps":{"t":"4ˣ − 6 × 2ˣ + 8 = 0","l":[["Let u = 2ˣ. Then 4ˣ = u².","u² − 6u + 8 = 0"],["Factorise.","(u − 2)(u − 4) = 0"],["Solve for u.","u = 2 or u = 4"],["Go back to x: 2ˣ = 2 or 2ˣ = 4.","x = 1 or x = 2"]]}}
{"unit":9,"title":"What a logarithm is","video":{"id":"ntBWrcbAhaY","title":"Introduction to Logarithms (1 of 2: Definition)","channel":"Eddie Woo","len":"7:53"}}
{"unit":11,"title":"Equation of a circle","worked":"(x − 2)² + (y + 5)² = 16:\ncentre (2, −5)\nradius √16 = 4","figs":[{"need":"H","t":"grid","x":[-3,7],"y":[-10,1],"circle":{"diam":["L","R"]},"pts":[{"n":"L","at":[-2,-5],"dot":false},{"n":"R","at":[6,-5],"dot":false},{"n":"C","l":"(2, −5)","at":[2,-5]}],"segs":[["C","R","s","4"]],"alt":"Coordinate grid with a circle. Its centre is (2, −5). A line from the centre to the circle is labelled 4."}],"cap":"(x − 2)² + (y + 5)² = 16 has centre (2, −5) and radius 4.","steps":{"t":"x² + y² − 2x + 8y − 8 = 0","l":[["Group the x terms and the y terms. Move the constant.","x² − 2x + y² + 8y = 8"],["Complete both squares. Add 1 and 16 to both sides.","x² − 2x + 1<br>+ y² + 8y + 16<br>= 8 + 1 + 16"],["Write the perfect squares.","(x − 1)² + (y + 4)² = 25"],["Read the centre and the radius.","centre (1, −4)<br>radius 5"]]},"video":{"id":"wWPC8EeH6vw","title":"Applications of Completing the Square (2 of 2: Finding a circle's centre)","channel":"Eddie Woo","len":"6:13"}}
{"unit":11,"title":"The hyperbola","figs":[{"need":"H","t":"grid","x":[-4,8],"y":[-3,9],"curves":[{"fn":"hyp","a":5,"h":2,"k":3}],"lines":[{"x":2,"dash":true},{"m":0,"c":3,"dash":true}]}],"cap":"y = 5/(x − 2) + 3. The dashed lines are the asymptotes, x = 2 and y = 3."}
{"unit":11,"title":"Where a line meets a curve","figs":[{"need":"H","t":"grid","x":[-7,7],"y":[-7,7],"curves":[{"fn":"hyp","a":8,"h":0,"k":0}],"lines":[{"eq":"y=x-2"}],"pts":[{"l":"(4, 2)","at":[4,2]},{"l":"(−2, −4)","at":[-2,-4]}]}],"cap":"The line y = x − 2 cuts the hyperbola y = 8/x at two points.","steps":{"t":"y = 2x − 5 and x² + y² = 10","l":[["Put the line into the circle.","x² + (2x − 5)² = 10"],["Expand.","x² + 4x² − 20x + 25 = 10"],["Move everything to one side and divide by 5.","5x² − 20x + 15 = 0<br>x² − 4x + 3 = 0"],["Factorise and solve.","(x − 1)(x − 3) = 0<br>x = 1 or x = 3"],["Use the line to find y.","x = 1: y = −3<br>x = 3: y = 1"],["Write both points.","(1, −3) and (3, 1)"]]}}
{"unit":11,"title":"Regions of the plane","figs":[{"need":"H","t":"grid","x":[-4,4],"y":[-4,4],"shade":[{"eq":"y=3x-2","side":"above"}],"lines":[{"eq":"y=3x-2"}]}],"cap":"y ≥ 3x − 2. The shaded side has (0, 0) in it. The line is solid because of ≥."}
{"unit":12,"title":"Exact values and obtuse angles","figs":[{"need":"H","t":"rtri","b":{"l":"1","v":1},"h":{"l":"1","v":1},"c":{"l":"√2"},"A":{"l":"45°","v":45}},{"need":"H","t":"rtri","tall":225,"b":{"l":"1","v":1},"h":{"l":"√3","v":1.7320508},"c":{"l":"2"},"A":{"l":"60°","v":60},"T":{"l":"30°","v":30}}],"cap":"The two special triangles. For example, sin 45° = √2/2 and cos 30° = √3/2.","row":1}
{"unit":12,"title":"The sine rule","figs":[{"need":"H","t":"tri","sides":{"BC":{"l":"10","v":10},"AC":{"l":"b"}},"angs":{"BAC":{"l":"50°","v":50},"ABC":{"l":"60°","v":60}}}],"cap":"10 is opposite 50°, and b is opposite 60°.","steps":{"t":"A = 35°, a = 7, b = 10. Find B.","l":[["Put the angles on the top.","sin B/10 = sin 35°/7"],["Make sin B the subject.","sin B = 10 sin 35° ÷ 7<br>sin B ≈ 0.8194"],["Find the acute angle.","B ≈ 55.0°"],["Find the obtuse angle.","180° − 55.0° = 125.0°"],["Check that each one fits with A.","35° + 55° = 90° ✓<br>35° + 125° = 160° ✓"],["Both are less than 180°, so there are two answers.","B ≈ 55.0° or 125.0°"]]}}
{"unit":12,"title":"The cosine rule","figs":[{"t":"tri","need":"H","names":true,"sides":{"BC":{"l":"4","v":4},"AC":{"l":"6","v":6},"AB":{"l":"c"}},"angs":{"ACB":{"l":"60°","v":60}}}],"cap":"C is between the sides 4 and 6. The side c is opposite C.","steps":{"t":"find the largest angle of a triangle with sides 7, 8 and 13","l":[["The largest angle is opposite the longest side. Call it C, so c = 13.","a = 7, b = 8, c = 13"],["Write the rule for an angle.","cos C =<br>(a² + b² − c²)/(2ab)"],["Work out the top and the bottom.","49 + 64 − 169 = −56<br>2 × 7 × 8 = 112"],["Divide.","cos C = −56/112<br>cos C = −1/2"],["The cosine is negative, so C is obtuse.","C = 120°"]]},"video":{"id":"YjgEPxvxlZs","title":"Cosine Rule: An Upgrade to Pythagoras' Theorem","channel":"Eddie Woo","len":"7:00"}}
{"unit":12,"title":"Area and 3D problems","figs":[{"need":"H","t":"solid","kind":"box","w":{"l":"8","v":8},"d":{"l":"6","v":6},"h":{"l":"5","v":5},"diag":true,"base":true,"ang":{"l":"θ"}}],"cap":"The base diagonal, the height and the long diagonal make a right-angled triangle. Lengths are in cm.","late":1,"steps":{"t":"a box is 8 cm long, 6 cm wide and 5 cm high. Find θ, the angle between its long diagonal and its base.","l":[["Find the base diagonal with Pythagoras.","√(8² + 6²) = 10"],["Draw the right-angled triangle flat.","base 10, height 5"],["Choose the ratio: opposite and adjacent.","tan θ = 5/10 = 0.5"],["Find the angle.","θ ≈ 26.6°"]]}}
{"unit":14,"title":"Log laws","video":{"id":"2ydcfYwlZ6U","title":"The Essential Log Laws","channel":"Eddie Woo","len":"4:33"}}
{"unit":14,"title":"Log graphs","figs":[{"need":"H","t":"grid","x":[-1,13],"y":[-3,4],"curves":[{"fn":"log","a":2,"h":5}],"lines":[{"x":5,"dash":true}],"pts":[{"l":"(6, 0)","at":[6,0]}]}],"cap":"y = log₂ (x − 5). The dashed line is the asymptote, x = 5."}
{"unit":14,"title":"Log equations and time problems","steps":{"t":"log₂ x + log₂ (x + 6) = 4","l":[["Combine the logs.","log₂ (x(x + 6)) = 4"],["Write it as a power.","x(x + 6) = 2⁴ = 16"],["Make one side 0 and factorise.","x² + 6x − 16 = 0<br>(x + 8)(x − 2) = 0"],["Solve.","x = −8 or x = 2"],["Check each value. log₂ (−8) does not exist, so reject −8.","x = 2"]]}}
{"unit":15,"title":"Union, intersection and complement","worked":"P(A) = 0.6, P(B) = 0.3\nboth: P(A ∩ B) = 0.2\n0.6 + 0.3 − 0.2 = 0.7\nso P(A ∪ B) = 0.7","figs":[{"need":"H","t":"venn","sets":["A","B"],"n":{"a":"0.4","ab":"0.2","b":"0.1","out":"0.3"},"shade":"A∪B"}],"cap":"The shaded part is A ∪ B: 0.4 + 0.2 + 0.1 = 0.7."}
{"unit":15,"title":"Conditional probability","worked":"35 people. 20 like tea. 7 of them also like coffee:\nP(coffee | tea) = 7/20","figs":[{"t":"venn","need":"H","sets":["Tea","Coffee"],"n":{"a":13,"b":9,"ab":7,"out":6},"shade":"A","alt":"Venn diagram: two overlapping circles, Tea and Coffee, inside a rectangle labelled ξ. Tea only: 13; Coffee only: 9; both Tea and Coffee: 7; outside both circles: 6. The whole Tea circle is shaded."}],"cap":"“Given tea” means: look only at the shaded circle. It has 13 + 7 = 20 people.","video":{"id":"8pMsDGNle1g","title":"Conditional Probability (6 of 7: Analysis with a Venn diagram)","channel":"Eddie Woo","len":"9:40"}}
{"unit":15,"title":"With and without replacement","figs":[{"need":"H","t":"tree","br":[{"o":"Red","l":"3/9","br":[{"o":"Red","l":"2/8"},{"o":"Blue","l":"6/8"}]},{"o":"Blue","l":"6/9","br":[{"o":"Red","l":"3/8"},{"o":"Blue","l":"5/8"}]}]}],"cap":"After the first ball, only 8 balls are left."}
{"unit":16,"title":"Direct proportion","figs":[{"need":"H","t":"line","x":{"from":0,"to":5,"step":1,"title":"x²"},"y":{"from":0,"to":30,"step":6,"title":"y"},"series":[{"pts":[[0,0],[4,24],[5,30]]}]}],"cap":"y = 6x²: y against x² is a straight line with gradient 6. When x = 2, x² = 4 and y = 24.","video":{"id":"tEvRN7Dxajk","title":"Direct Variation (1 of 3: Introduction)","channel":"Eddie Woo","len":"6:06"}}
{"unit":16,"title":"Inverse proportion","figs":[{"need":"H","t":"grid","x":[0,14],"y":[0,14],"curves":[{"fn":"hyp","a":42,"h":0,"k":0}],"pts":[{"l":"(3, 14)","at":[3,14]},{"l":"(6, 7)","at":[6,7]}],"alt":"Coordinate grid, x and y from 0 to 14. A curve goes down from left to right through the points (3, 14) and (6, 7)."}],"cap":"y = 42/x: when x doubles from 3 to 6, y halves from 14 to 7."}
{"unit":16,"title":"Several variables","worked":"a = kb/c\na = 10 when b = 6 and c = 3:\n10 = k × 6/3\nk = 5, so a = 5b/c","steps":{"t":"y ∝ x and y ∝ 1/z². y = 6 when x = 4 and z = 2. Find y when x = 6 and z = 3.","l":[["Write one formula with one k.","y = kx/z²"],["Put in the first set of values.","6 = k × 4/2²<br>k = 6"],["Write the formula.","y = 6x/z²"],["Put in the second set of values.","y = 6 × 6/3²<br>y = 4"]]}}
{"unit":17,"title":"Sketching polynomials","worked":"y = (x + 2)(x − 1)²:\ncrosses at x = −2\ntouches at x = 1\ny-intercept: 2 × 1 = 2","tip":["The factor (x + 4) gives x = −4.","The factor (x + 2) gives x = −2."],"figs":[{"need":"H","t":"grid","x":[-4,4],"y":[-4,6],"style":"sketch","curves":[{"fn":"poly","a":1,"z":[-2,1,1]}],"pts":[{"l":"−2","at":[-2,0]},{"l":"1","at":[1,0]},{"l":"2","at":[0,2]}]}],"cap":"y = (x + 2)(x − 1)² crosses the x-axis at −2 and touches it at 1.","steps":{"t":"y = x³ − 4x² + 4x","l":[["Take out the common factor, then factorise.","y = x(x² − 4x + 4)<br>y = x(x − 2)²"],["Find the zeros.","x = 0 (single)<br>x = 2 (squared)"],["Say what the graph does at each zero.","crosses at 0<br>touches at 2"],["Put x = 0 to find the y-intercept.","y = 0"],["Check the sign between the zeros.","x = 1: y = 1<br>above the x-axis"],["The leading coefficient is positive.","it goes up on the right"]]},"video":{"id":"p2FRcEZezGM","title":"Graphing Polynomials (1 of 4: Fundamental graphs)","channel":"Eddie Woo","len":"8:49"}}
{"unit":18,"title":"Quartiles and the interquartile range","figs":[{"need":"H","t":"quart","v":[2,4,5,9,10,11,15,18,20],"q":["4.5","10","16.5"],"alt":"The nine values in order. The middle value, 10, is in a box. A line under 2, 4, 5, 9 is labelled Q1 = 4.5. A line under 11, 15, 18, 20 is labelled Q3 = 16.5."}],"cap":"The median 10 is left out. Each half has 4 values."}
{"unit":18,"title":"Box plots and outliers","worked":"Q1 = 12, Q3 = 22:\nIQR = 10\n1.5 × 10 = 15\nupper limit = 22 + 15 = 37\nlower limit = 12 − 15 = −3\n40 > 37, so 40 is an outlier","figs":[{"need":"H","t":"box","from":0,"to":42,"step":2,"every":5,"plots":[{"v":[6,12,16,22,30],"out":[40]}]}],"cap":"The box goes from Q1 = 12 to Q3 = 22. The dot is an outlier, because 40 is more than 37."}
{"unit":18,"title":"Standard deviation","figs":[{"need":"H","t":"dotplot","from":1,"to":8,"step":1,"counts":{"1":1,"3":1,"8":1}},{"need":"H","t":"dotplot","from":1,"to":8,"step":1,"counts":{"3":1,"4":1,"5":1}}],"cap":"Both sets have mean 4. The values 1, 3, 8 are far from 4, so σ = 2.9. The values 3, 4, 5 are close to 4, so σ = 0.8.","row":1,"steps":{"t":"Test A: 72 (mean 60, σ = 8). Test B: 75 (mean 65, σ = 10). Which result is better?","l":[["Test A: subtract the mean, then divide by σ.","(72 − 60) ÷ 8 = 1.5"],["Do the same for test B.","(75 − 65) ÷ 10 = 1"],["Compare. The larger number is better for its group.","1.5 > 1<br>Test A is better"]]},"video":{"id":"SysJhssN4_o","title":"Standard Deviation (1 of 2: Introduction to Standard Deviation and what it measures)","channel":"Eddie Woo","len":"9:51"}}
{"unit":18,"title":"Scatter plots and lines of best fit","worked":"y = 5x + 5\ndata from x = 2 to x = 10:\nx = 6: y = 35 (interpolation)\nx = 15: y = 80 (extrapolation)","figs":[{"need":"H","t":"scatter","x":{"from":0,"to":11,"step":1,"title":"x"},"y":{"from":0,"to":60,"step":5,"title":"y"},"pts":[[2,20],[3,15],[4,25],[5,30],[6,40],[7,35],[8,45],[9,55],[10,50]],"fit":[[2,15],[10,55]]}],"cap":"The line of best fit is y = 5x + 5. It is drawn from x = 2 to x = 10.","steps":{"t":"a line of best fit passes through (3, 28) and (8, 18). Predict y when x = 5.","l":[["Find the gradient.","m = (18 − 28)/(8 − 3)<br>m = −2"],["Use one point to find c.","28 = −2 × 3 + c<br>c = 34"],["Write the equation.","y = −2x + 34"],["Put x = 5 into it.","y = −10 + 34 = 24"]]}}
{"unit":19,"title":"The four quadrants","worked":"tan 150°:\nsecond quadrant: tan is negative\nrelated angle: 180° − 150° = 30°\ntan 150° = −tan 30° = −√3/3","figs":[{"need":"H","t":"circle","centre":"O","axes":1,"pts":{"P":150},"sector":{"from":0,"to":150,"l":"150°"}}],"cap":"P is in the second quadrant. From P to the negative x-axis is 30°, the related angle."}
{"unit":19,"title":"Solving trigonometric equations","figs":[{"need":"H","t":"trig","y":[-1,1,0.5],"curves":[{"fn":"sin"}],"hl":-0.70710678,"at":[225,315],"alt":"Graph of a sine wave from 0° to 360°, y from −1 to 1. A dashed horizontal line below the x-axis meets the wave at 225° and 315°."}],"cap":"The dashed line is y = −√2/2. It cuts y = sin x at 225° and at 315°.","steps":{"t":"2 cos² x = 1, for 0° ≤ x ≤ 360°","l":[["Make cos² x the subject.","cos² x = 1/2"],["Take both square roots.","cos x = ±√2/2"],["Find the related angle.","45°"],["Both signs, so use all four quadrants.","45°<br>180° − 45° = 135°<br>180° + 45° = 225°<br>360° − 45° = 315°"]]},"video":{"id":"0e5okPcD1O4","title":"Solving Trigonometric Equations by Quadrants (1 of 3: Introduction)","channel":"Eddie Woo","len":"4:42"}}
{"unit":19,"title":"Graphs of sin, cos and tan","figs":[{"need":"H","t":"trig","y":[0,8,1],"curves":[{"fn":"sin","a":2,"b":3,"c":5}],"hl":5,"alt":"Graph with x from 0° to 360° and y from 0 to 8. A wave goes up to 7 and down to 3, three times. A dashed horizontal line is at y = 5."}],"cap":"y = 2 sin 3x + 5. The dashed middle line is y = 5. One full wave takes 120°."}
{"unit":19,"title":"Degrees and radians","figs":[{"need":"H","t":"circle","centre":"O","pts":{"0":0,"π/2":90,"π":180,"3π/2":270},"radius":[{"at":0},{"at":90},{"at":180},{"at":270}]}],"cap":"π/2 = 90°, π = 180°, 3π/2 = 270° and a full turn is 2π = 360°."}
{"unit":20,"title":"Function notation","figs":[{"need":"H","t":"grid","x":[-7,3],"y":[-7,4],"curves":[{"eq":"y=x^2+5x"}],"lines":[{"x":-4,"dash":true}],"pts":[{"l":"(−4, −4)","at":[-4,-4]}]}],"cap":"y = x² + 5x. A vertical line cuts it only once, so it is a function. f(−4) = −4."}
{"unit":20,"title":"Domain","video":{"id":"IKCxZVKxaH0","title":"Domain & Range (1 of 2: Definitions)","channel":"Eddie Woo","len":"8:47"}}
{"unit":20,"title":"Range","figs":[{"need":"H","t":"grid","x":[-1,7],"y":[-9,3],"curves":[{"eq":"y=x^2-6x+1"}],"pts":[{"l":"(3, −8)","at":[3,-8]}]}],"cap":"y = (x − 3)² − 8. The lowest point is (3, −8), so y ≥ −8."}
{"unit":20,"title":"Moving and reflecting graphs","worked":"y = x³, 4 right and 1 down:\nreplace x with x − 4:\ny = (x − 4)³\nsubtract 1:\ny = (x − 4)³ − 1","figs":[{"need":"H","t":"grid","x":[-3,7],"y":[-5,5],"curves":[{"fn":"poly","a":1,"z":[0,0,0]},{"fn":"poly","a":1,"z":[4,4,4],"k":-1}],"pts":[{"l":"(4, −1)","at":[4,-1]}],"alt":"Coordinate grid with two cubic curves of the same shape. The left one is flat at O. The right one is flat at (4, −1)."}],"cap":"The left graph is y = x³. The right graph is y = (x − 4)³ − 1."}
{"unit":108,"title":"Writing a congruence proof","figs":[{"need":"H","t":"tripair","L":{"pts":["P","Q","S"]},"R":{"pts":["R","Q","S"]},"share":["Q","S"],"ticks":{"PQ":1,"RQ":1,"PS":2,"RS":2}}],"cap":"QS is a side of both triangles.","video":{"id":"IZ93Ah1dTnw","title":"Formal Geometry Proofs (1 of 3: What does it mean to \"prove\" something?)","channel":"Eddie Woo","len":"5:20"}}
{"unit":108,"title":"Proving triangles similar","figs":[{"need":"H","t":"nested","pts":["X","Y","Z","W","V"],"sides":{"XW":{"v":6},"XY":{"v":15}},"arcs":{"XYZ":1,"XWV":1}}],"cap":"∠X is in both triangles.","steps":{"t":"W is on XY, V is on XZ and WV ∥ YZ. XW = 6, XY = 15 and WV = 4. Find YZ.","l":[["Name the triangles.","△XYZ and △XWV"],["First pair of angles.","∠X is common"],["Second pair of angles.","∠XYZ = ∠XWV<br>(corresponding angles, WV ∥ YZ)"],["State the test.","△XYZ ~ △XWV (AAA)"],["Write equal ratios.","YZ/WV = XY/XW<br>YZ/4 = 15/6"],["Solve.","YZ = 10"]]}}
{"unit":108,"title":"Midpoints and parallel lines","figs":[{"need":"H","t":"nested","pts":["X","Y","Z","M","N"],"sides":{"XM":{"v":6},"XY":{"v":12},"MN":{"l":"7","v":7},"YZ":{"l":"14","v":14}},"ticks":{"XM":1,"MY":1,"XN":2,"NZ":2}}],"cap":"M and N are midpoints, so MN is parallel to YZ and half as long."}
{"unit":113,"title":"Angles in a circle","worked":"∠AOB = 96°:\n∠APB = 96° ÷ 2 = 48°\n∠AQB = 180° − 48° = 132°","figs":[{"t":"cgeo","need":"H","on":{"A":222,"B":318,"P":100,"Q":270},"segs":["AO","OB","AP","PB","AQ","QB"],"angs":{"AOB":"96°","APB":"48°","AQB":"132°"}}],"cap":"P and Q are on opposite sides of the chord AB, so APBQ is a cyclic quadrilateral.","video":{"id":"S0ajCv9yRIc","title":"Angle Properties - Circle Geometry (Angle at the centre/circumference)","channel":"Eddie Woo","len":"7:19"}}
{"unit":113,"title":"Chords and tangents","worked":"radius 10 cm, chord 16 cm:\nhalf of the chord: 8 cm\ndistance from the centre:\n√(10² − 8²) = 6 cm","figs":[{"need":"H","t":"cgeo","on":{"A":216.8699,"B":323.1301},"pts":{"M":["on","A","B",0.5]},"segs":["AB","OA","OM"],"lens":{"OA":"10","AM":"8","OM":"6"},"right":["OMA"]}],"cap":"M is the midpoint of the chord. OM is perpendicular to AB. Lengths are in cm.","sfig":{"need":"H","t":"cgeo","on":{"A":70,"B":290,"C":160},"pts":{"P":["tan","A","B"]},"segs":["PA","PB","AB","CA","CB"],"angs":{"APB":"40°"}},"scap":"PA and PB touch the circle at A and B.","steps":{"t":"PA and PB are tangents and ∠APB = 40°. C is on the major arc AB. Find ∠ACB.","l":[["Tangents from the same point are equal.","PA = PB"],["So triangle PAB is isosceles.","∠PAB = (180° − 40°) ÷ 2<br>= 70°"],["Use the angle in the alternate segment.","∠ACB = ∠PAB"],["Write the answer.","∠ACB = 70°"]]}}
{"unit":113,"title":"Intersecting chords and secants","worked":"MA = 3, MB = 12, MT is a tangent:\nMT² = 3 × 12 = 36\nMT = 6","figs":[{"need":"H","t":"cgeo","on":{"A":334.1581,"B":205.8419,"T":33.9909},"pts":{"M":["on","B","A",1.3333333]},"segs":["MB","MT"],"lens":{"MA":"3","AB":"9","MT":"6"}}],"cap":"MB is the whole length: 3 + 9 = 12. MT is a tangent."}
{"unit":117,"title":"Dividing polynomials","steps":{"t":"(x³ − 2x² + 5) ÷ (x − 3)","l":[["Write 0x for the missing term.","x³ − 2x² + 0x + 5"],["x³ ÷ x = x². Multiply and subtract.","x²(x − 3) = x³ − 3x²<br>leaves x² + 0x + 5"],["x² ÷ x = x. Multiply and subtract.","x(x − 3) = x² − 3x<br>leaves 3x + 5"],["3x ÷ x = 3. Multiply and subtract.","3(x − 3) = 3x − 9<br>leaves 14"],["Write the result.","(x − 3)(x² + x + 3) + 14"]]}}
{"unit":117,"title":"Remainder and factor theorems","worked":"P(x) = x³ + x − 10:\nP(2) = 8 + 2 − 10 = 0\nso x − 2 is a factor\nP(−1) = −1 − 1 − 10 = −12\nremainder for x + 1: −12","video":{"id":"xBD2sbfmtB8","title":"Remainder & Factor Theorem (1 of 2: How do we calculate remainders without dividing?)","channel":"Eddie Woo","len":"8:39"}}
{"unit":117,"title":"Factorising a cubic","figs":[{"need":"H","t":"grid","x":[-4,5],"y":[-5,9],"style":"sketch","curves":[{"fn":"poly","a":1,"z":[1,3,-2]}],"pts":[{"l":"−2","at":[-2,0]},{"l":"1","at":[1,0]},{"l":"3","at":[3,0]}]}],"cap":"y = (x − 1)(x − 3)(x + 2). Each factor gives one zero."}
{"unit":120,"title":"Finding an inverse function","figs":[{"need":"H","t":"grid","x":[-5,5],"y":[-5,5],"lines":[{"m":4,"c":1},{"m":0.25,"c":-0.25},{"m":1,"c":0,"dash":true}]}],"cap":"The steep line is y = 4x + 1. The other solid line is its inverse. The dashed line is y = x.","video":{"id":"i7yA-Tqt6Zs","title":"Intro to Inverse Functions (1 of 4: Overview & basic examples)","channel":"Eddie Woo","len":"9:58"}}
{"unit":120,"title":"When does an inverse function exist?","figs":[{"need":"H","t":"grid","x":[-4,4],"y":[-1,7],"curves":[{"eq":"y=x^2"}],"lines":[{"m":0,"c":4,"dash":true}],"pts":[{"l":"(−2, 4)","at":[-2,4]},{"l":"(2, 4)","at":[2,4]}]}],"cap":"y = x²: the dashed line cuts the graph twice, so there is no inverse function. With x ≥ 0 it cuts it only once."}
'''

def half_up(v, places):
    """Exact round half up to `places` decimals (v is a Rational)."""
    m = 10 ** places
    return floor(R(v) * m + R(1, 2)) / m

def general_form(e):
    """a*x + b*y + c with integer coefficients, gcd 1 and a > 0."""
    e = expand(e); pa = Poly(e, x, y)
    ca, cb, cc = pa.coeff_monomial(x), pa.coeff_monomial(y), pa.coeff_monomial(1)
    from sympy import ilcm, igcd
    den = ilcm(*[R(z).q for z in (ca, cb, cc)]); ca, cb, cc = ca * den, cb * den, cc * den
    g = igcd(int(ca), int(cb), int(cc)); sgn = 1 if ca > 0 else -1
    return sgn * (ca * x + cb * y + cc) / g

def slope_line(m, px, py):
    return expand(m * (x - px) + py)

def right_angle_vertex(P):
    out = []
    for name, (px, py) in P.items():
        others = [(qx - px, qy - py) for nm, (qx, qy) in P.items() if nm != name]
        if others[0][0] * others[1][0] + others[0][1] * others[1][1] == 0: out.append(name)
    return out[0] if len(out) == 1 else None

def _first_n(f):
    return next(i for i in range(1, 200) if f(i))

def _c33():
    e = expand((2 + sqrt(3)) ** 2); b_ = e.coeff(sqrt(3)); a_ = simplify(e - b_ * sqrt(3)); return (a_, b_)

def _c60():
    s = solve([Eq(3 * x + 2 * y, 7), Eq(5 * x - 3 * y, 37)], [x, y]); return (s[x], s[y])

def _c68():
    m = -1 / R(2); s = solve(Eq(2 * x - 3, m * x + 6), x)[0]; return (s, 2 * s - 3)


def vertex(e, v=x):
    """(h, k) of a quadratic in v: h = -b/(2a), k = value there."""
    e = expand(e); pa = Poly(e, v); a_, b_ = pa.coeff_monomial(v ** 2), pa.coeff_monomial(v)
    h = -b_ / (2 * a_); return (h, e.subs(v, h))

def real_roots(e, v=x):
    return FiniteSet(*[r for r in solve(e, v) if r.is_real])

def r2(v):
    return half_up(R(str(Nf(v, 40))), 2)

def pos_root(e, v):
    return [r for r in solve(e, v) if r.is_real and r > 0][0]

def ineq_set(rel, v):
    return (solve_univariate_inequality(rel, v, relational=False), v)

def _c29():
    s_ = solve([Eq(p + u, 10), Eq(u - p, 6)], [p, u]); return s_[p] * s_[u]

def _c32():
    e = expand((x - (3 + sqrt(2))) * (x - (3 - sqrt(2)))); return (e.coeff(x, 1), e.coeff(x, 0))

def _c47():
    h_, k_ = vertex(2 * x ** 2 - 12 * x + 7); return 2 * (x - h_) ** 2 + k_

def _c52():
    a_ = solve(Eq(a * (4 - 2) ** 2 - 3, 5), a)[0]; return a_ * (x - 2) ** 2 - 3

def _c53():
    a_ = solve(Eq(a * (2 + 1) * (2 - 5), -18), a)[0]; return a_ * (x + 1) * (x - 5)

def _c59():
    S_ = solve_univariate_inequality(30 * t - 5 * t ** 2 >= 25, t, relational=False); return S_.sup - S_.inf

def _c63():
    a_ = solve(Eq(a * (0 - 1) ** 2 + 4, 2), a)[0]; e = expand(a_ * (x - 1) ** 2 + 4); return (e.coeff(x, 2), e.coeff(x, 1), e.coeff(x, 0))

def _c64():
    b_ = solve(Eq(-b / 2, 3), b)[0]; return vertex(x ** 2 + b_ * x + 5)[1]

def rnd(v, places):
    """Exact round half up of any sympy value (40 digits) to `places` decimals, as a Rational."""
    return half_up(R(str(Nf(v, 40))), places)

def _c14():
    r_ = pos_root(4 * pi * x ** 2 - 144 * pi, x); return R(4, 3) * pi * r_ ** 3

def _c29r():
    r_ = Symbol('r', positive=True); return simplify((R(4, 3) * pi * r_ ** 3) / (pi * r_ ** 2 * (2 * r_)))

def _c32r():
    r_, h_ = Symbol('r', positive=True), Symbol('h', positive=True)
    return simplify((R(1, 3) * pi * (2 * r_) ** 2 * (h_ / 2)) / (R(1, 3) * pi * r_ ** 2 * h_))

def _c33r():
    r_, h_ = Symbol('r', positive=True), Symbol('h', positive=True)
    return solve(Eq(pi * r_ ** 2 * 5, R(1, 3) * pi * r_ ** 2 * h_), h_)[0]

def _c20r():
    h_ = Symbol('h', positive=True); return solve(Eq(R(1, 3) * 9 ** 2 * h_, 216), h_)[0]

def _c48():
    return R(9, 6) * 8 if R(9, 6) == R(27, 2) / 9 else None   # AD/AB = AE/AC, so DE = k x BC

def _c49():
    ap, cp = symbols('ap cp', positive=True); s_ = solve([Eq(ap + cp, 18), Eq(ap, cp / 2)], [ap, cp]); return s_[ap]

def _c92():
    c_ = R(15 ** 2 + 20 ** 2 - 28 ** 2, 2 * 15 * 20); return R(1, 2) * 15 * 20 * sqrt(1 - c_ ** 2)

def _c95():
    a1 = asin(12 * sin(40 * pi / 180) / 9) * 180 / pi; return (rnd(a1, 0), rnd(180 - a1, 0))

def _c100():
    th = asin(24 * sqrt(3) / (R(1, 2) * 8 * 12)); return sqrt(8 ** 2 + 12 ** 2 - 2 * 8 * 12 * cos(th))

def _mc66():
    # square ABCD, O the centre, K on AB with AK = AO: the angle BOK from coordinates
    A_, B_, O_ = (0, 0), (2, 0), (1, 1); K_ = (sqrt(2), 0)
    u_, w_ = (B_[0] - O_[0], B_[1] - O_[1]), (K_[0] - O_[0], K_[1] - O_[1])
    d_ = acos((u_[0] * w_[0] + u_[1] * w_[1]) / (sqrt(u_[0] ** 2 + u_[1] ** 2) * sqrt(w_[0] ** 2 + w_[1] ** 2))) * 180 / pi
    return '%g\u00b0' % float(rnd(d_, 1))

# (kind, val) in the order of BANK_JSONL. kinds: num, expr, fact, rhs:<var>, gen, pair:<names>, ineq, letter, and (PR 2)
# set (a set of solutions, ± allowed), cnt (how many solutions), yint, var:<letter> (axis x = ...), word, ineq2 (a set of intervals + its letter)
COMPUTE = [
    # ---- unit 1
    ('num', lambda: R(35, 100) * 260),
    ('num', lambda: R(375, 1000) * 100),
    ('num', lambda: 80 * (1 - R(25, 100))),
    ('num', lambda: 150 * (1 + R(10, 100))),
    ('num', lambda: R(18, 240) * 100),
    ('num', lambda: 220 - 220 / (1 + R(10, 100))),
    ('num', lambda: (R(67200) - 64000) / 64000 * 100),
    ('num', lambda: R(1863) / (1 + R(35, 1000))),
    ('num', lambda: half_up(8000 * (1 + R(45, 1000)) ** 3, 2)),
    ('num', lambda: half_up(12000 * (1 + R(6, 100) / 12) ** 24, 2)),
    ('num', lambda: 1200 * (1 - R(30, 100)) ** 2),
    ('num', lambda: half_up(650000 * (1 + R(4, 100)) ** 5, 0)),
    ('num', lambda: R(20, 100) * (50000 - 20000) + R(35, 100) * (72000 - 50000)),
    ('num', lambda: half_up(half_up(5000 * (1 + R(8, 100) / 4) ** 12, 2) - 5000, 2)),
    ('num', lambda: _first_n(lambda i: 10000 * (1 + R(7, 100)) ** i >= 20000)),
    ('num', lambda: R(24565) / (1 - R(15, 100)) ** 3),
    ('num', lambda: half_up(10000 * (1 + R(59, 1000) / 12) ** 12 - 10000 * (1 + R(6, 100)), 2)),
    # ---- unit 2
    ('expr', lambda: sqrt(72)),
    ('expr', lambda: 2 * sqrt(3) * 5 * sqrt(6)),
    ('expr', lambda: 5 * sqrt(7) - 2 * sqrt(7) + sqrt(7)),
    ('expr', lambda: 5 / sqrt(2)),
    ('expr', lambda: sqrt(12) + sqrt(27)),
    ('expr', lambda: sqrt(20) * sqrt(15)),
    ('expr', lambda: expand((2 * sqrt(3) + 1) * (sqrt(3) - 4))),
    ('expr', lambda: 3 / (2 * sqrt(5))),
    ('expr', lambda: expand((sqrt(7) - sqrt(2)) ** 2)),
    ('expr', lambda: sqrt(50) - sqrt(18) + sqrt(8)),
    ('num', lambda: simplify((3 + sqrt(2)) * (3 - sqrt(2)))),
    ('expr', lambda: sqrt(R(6 ** 2, 2))),  # s^2 + s^2 = 6^2
    ('expr', lambda: sqrt((2 * sqrt(3)) ** 2 + sqrt(6) ** 2)),
    ('expr', lambda: 4 / (sqrt(5) - 1)),
    ('expr', lambda: (sqrt(3) + 1) / (sqrt(3) - 1)),
    ('pair:ab', _c33),
    ('expr', lambda: 1 / (sqrt(2) + 1) + 1 / (sqrt(2) - 1)),
    # ---- unit 3
    ('expr', lambda: expand(3 * (2 * x - 5) - 2 * (x - 4))),
    ('num', lambda: solve(Eq(5 * x - 7, 3 * x + 9), x)[0]),
    ('fact', lambda: 3 * x ** 2 + 11 * x + 6),
    ('ineq', lambda: solve_univariate_inequality(3 * x + 4 < 19, x, relational=False)),
    ('expr', lambda: expand((3 * x - 2) * (x + 5))),
    ('fact', lambda: 6 * x ** 2 + x - 12),
    ('num', lambda: solve(Eq((x + 4) / 2 + (x - 1) / 5, 6), x)[0]),
    ('ineq', lambda: solve_univariate_inequality(-2 * x + 5 >= 11, x, relational=False)),
    ('rhs:t', lambda: solve(Eq(v, u + a * t), t)[0]),
    ('expr', lambda: cancel((x ** 2 - 16) / (x ** 2 - x - 12))),
    ('num', lambda: solve(Eq(2 * (w + (2 * w + 3)), 54), w)[0]),
    ('num', lambda: floor((R(40) - R(450, 100)) / R(220, 100))),
    ('expr', lambda: cancel((3 * x ** 2 + 10 * x + 8) / (x + 2))),
    ('num', lambda: solve(Eq(180 * (n - 2), 1260), n)[0]),
    ('expr', lambda: together(2 / (x - 1) - 3 / (x + 2))),
    ('expr', lambda: cancel((2 * x ** 2 + 5 * x - 3) / (4 * x ** 2 - 1))),
    ('num', lambda: solve(Eq(3 / (x + 1), 2 / (x - 3)), x)[0]),
    # ---- unit 4
    ('num', lambda: solve(Eq(2 * x + 5 * y - 10, 0), y)[0].coeff(x)),
    ('rhs:y', lambda: slope_line(3, 2, -1)),
    ('num', lambda: -1 / solve(Eq(3 * x - 4 * y + 8, 0), y)[0].coeff(x)),
    ('pair:', lambda: (R(-4 + 6, 2), R(3 - 5, 2))),
    ('gen', lambda: general_form(y - (2 * x - 3))),
    ('rhs:y', lambda: slope_line(R(-2 - 4, 3 - 1), 1, 4)),
    ('rhs:y', lambda: slope_line(-1 / R(1, 2), -2, 5)),
    ('rhs:y', lambda: slope_line(solve(Eq(3 * x - y + 4, 0), y)[0].coeff(x), 3, 1)),
    ('pair:xy', _c60),
    ('expr', lambda: sqrt((3 + 1) ** 2 + (-4 - 2) ** 2)),
    ('num', lambda: solve(Eq(60 + 15 * w, 20 * w), w)[0]),
    ('letter', lambda: right_angle_vertex({'A': (1, 1), 'B': (4, 3), 'C': (2, 6)})),
    ('num', lambda: (lambda m_: m_ * 10 + (270 - 3 * m_))(R(510 - 270, 7 - 3))),
    ('num', lambda: solve([Eq(3 * p + 2 * n, 13), Eq(5 * p + 4 * n, 24)], [p, n])[n]),
    ('gen', lambda: general_form(y - 3 + R(1) / (R(5 - 1, 4 + 2)) * (x - 1))),
    ('num', lambda: solve(Eq(-2 / k, R(4, 6)), k)[0]),
    ('pair:xy', _c68),
    # ---- unit 5 (PR 2)
    ('set', lambda: real_roots(x * (x - 9))),
    ('set', lambda: real_roots((2 * x - 5) * (x + 4))),
    ('set', lambda: real_roots(x ** 2 - 11 * x + 24)),
    ('set', lambda: real_roots(x ** 2 + 2 * x - 48)),
    ('set', lambda: real_roots(x ** 2 - 13 * x)),
    ('set', lambda: real_roots(x ** 2 - 14)),
    ('num', lambda: (R(14) / 2) ** 2),
    ('expr', lambda: (x - R(10) / 2) ** 2 + 4 - (R(10) / 2) ** 2),
    ('num', lambda: 3 ** 2 - 4 * 2 * (-5)),
    ('set', lambda: real_roots((x - 4) ** 2 - 9)),
    ('set', lambda: real_roots(3 * x ** 2 + 10 * x - 8)),
    ('set', lambda: real_roots(4 * x ** 2 - 4 * x - 15)),
    ('set', lambda: real_roots(5 * x ** 2 - 30 * x + 40)),
    ('set', lambda: real_roots(x ** 2 + 6 * x - 3)),
    ('set', lambda: real_roots(x ** 2 - 5 * x + 2)),
    ('set', lambda: real_roots(2 * x ** 2 + 3 * x - 4)),
    ('set', lambda: FiniteSet(*[r2(r) for r in solve(x ** 2 - 6 * x + 4, x)])),
    ('cnt', lambda: len(real_roots(3 * x ** 2 - 2 * x + 5))),
    ('set', lambda: real_roots(x + 18 / x - 11)),
    ('set', lambda: real_roots(x * (x + 3) - 2 * (x + 15))),
    ('num', lambda: pos_root(w * (2 * w + 3) - 65, w)),
    ('set', lambda: real_roots(35 * t - 5 * t ** 2 - 50, t)),
    ('num', lambda: [r for r in solve(n * (n + 2) - 255, n) if r > 0 and r % 2 == 1][0]),
    ('num', lambda: pos_root((10 + 2 * x) * (6 + 2 * x) - 10 * 6 - 80, x)),
    ('num', lambda: pos_root(x ** 2 + (x + 7) ** 2 - 17 ** 2, x)),
    ('expr', lambda: pos_root(w * (w + 4) - 20, w)),
    ('num', lambda: pos_root(60 / v - 60 / (v + 5) - 1, v)),
    ('num', lambda: solve(6 ** 2 - 4 * k * 3, k)[0]),
    ('num', _c29),
    ('set', lambda: real_roots(x ** 4 - 10 * x ** 2 + 9)),
    ('set', lambda: real_roots((2 * x - 1) / (x + 1) - (x - 1))),
    ('pair:bc', _c32),
    ('expr', lambda: pos_root(x ** 2 - 3 - x, x)),
    # ---- unit 7 (PR 2)
    ('pair:', lambda: vertex((x + 4) ** 2 - 7)),
    ('var:x', lambda: vertex(3 * (x - 5) ** 2 + 1)[0]),
    ('yint', lambda: (2 * (x - 3) ** 2 - 11).subs(x, 0)),
    ('word', lambda: 'maximum' if Poly(4 - 3 * x ** 2, x).coeff_monomial(x ** 2) < 0 else 'minimum'),
    ('rhs:y', lambda: (x ** 2).subs(x, x - 6) - 2),
    ('rhs:y', lambda: -(x ** 2) + 3),
    ('set', lambda: real_roots((x - 2) * (x + 6))),
    ('var:x', lambda: vertex(x ** 2 - 8 * x + 3)[0]),
    ('cnt', lambda: len(real_roots(x ** 2 + 4 * x + 7))),
    ('ineq2', lambda: ineq_set(x ** 2 - 2 * x - 3 < 0, x)),
    ('rhs:y', lambda: (x + R(6) / 2) ** 2 + 1 - (R(6) / 2) ** 2),
    ('pair:', lambda: vertex(x ** 2 - 5 * x + 4)),
    ('pair:', lambda: vertex(-x ** 2 + 4 * x + 5)),
    ('rhs:y', _c47),
    ('pair:', lambda: vertex((x - 1) * (x - 7))),
    ('set', lambda: real_roots((x + 1) ** 2 - 5)),
    ('ineq2', lambda: ineq_set(x ** 2 - x - 20 >= 0, x)),
    ('ineq2', lambda: ineq_set(x ** 2 + 3 * x - 28 < 0, x)),
    ('rhs:y', _c52),
    ('rhs:y', _c53),
    ('num', lambda: vertex(48 * t - 8 * t ** 2, t)[1]),
    ('num', lambda: vertex(x * (48 - 2 * x))[1]),
    ('num', lambda: vertex(x * (x + 10))[1]),
    ('num', lambda: vertex(R(5, 100) * x ** 2 - 2 * x + 30)[1]),
    ('num', lambda: vertex(-2 * x ** 2 + 120 * x - 1000)[1]),
    ('num', _c59),
    ('num', lambda: vertex((x + 6) * (10 - x))[1]),
    ('ineq2', lambda: ineq_set(6 ** 2 - 4 * 1 * c < 0, c)),
    ('ineq2', lambda: ineq_set(2 * x ** 2 <= x + 6, x)),
    ('pair:abc', _c63),
    ('num', _c64),
    ('ineq2', lambda: ineq_set(k ** 2 - 16 < 0, k)),
    ('ineq2', lambda: ineq_set(x ** 2 - 4 * x - 1 < 0, x)),
    # ---- PR 3 (y10-measure-trig). New kinds: pi (a multiple of π), dp:N (a number rounded to N decimals, written with exactly N),
    # deg:N (an angle in degrees, with or without °, N decimals), ratio, pairdeg (two angles), sexpr (an exact value, "x = ..." allowed),
    # text (a test name), yesno, mc (the text of the keyed option)
    # ---- unit 6 (questions 1-33)
    ('num', lambda: R(1, 3) * 6 ** 2 * 10),
    ('pi', lambda: pi * 4 ** 2 * 7),
    ('pi', lambda: R(1, 3) * pi * 6 ** 2 * 5),
    ('pi', lambda: 4 * pi * 5 ** 2),
    ('pi', lambda: pi * 4 * 9),
    ('num', lambda: R(1, 2) * (4 + 10) * 5 * 12),
    ('num', lambda: 18 * 15),
    ('pi', lambda: R(1, 2) * R(4, 3) * pi * 3 ** 3),
    ('num', lambda: 5 ** 3),
    ('pi', lambda: 2 * pi * 3 ** 2 + 2 * pi * 3 * 5),
    ('num', lambda: 4 * R(1, 2) * 16 * sqrt(8 ** 2 + 6 ** 2) + 16 ** 2),
    ('pi', lambda: pi * 7 ** 2 + pi * 7 * sqrt(7 ** 2 + 24 ** 2)),
    ('pi', lambda: R(1, 3) * pi * 9 ** 2 * sqrt(15 ** 2 - 9 ** 2)),
    ('pi', _c14),
    ('dp:0', lambda: pi * 4 ** 2 * 10),
    ('pi', lambda: R(1, 2) * 4 * pi * 6 ** 2 + pi * 6 ** 2),
    ('num', lambda: R(1, 3) * (8 * 6) * 9),
    ('pi', lambda: pi * 3 ** 2 * 10 + R(1, 3) * pi * 3 ** 2 * 4),
    ('num', lambda: 80 * R(9, 6) ** 2),
    ('num', _c20r),
    ('dp:0', lambda: pi * R(12, 10) ** 2 * R(18, 10) * 1000),
    ('dp:1', lambda: R(1, 3) * pi * 3 ** 2 * 10 + R(1, 2) * R(4, 3) * pi * 3 ** 3),
    ('num', lambda: 4 * R(1, 2) * 3 * sqrt(R(3, 2) ** 2 + 2 ** 2)),
    ('num', lambda: (R(4, 3) * pi * 6 ** 3) / (R(1, 3) * pi * 3 ** 2 * 4)),
    ('num', lambda: R(1200 * 50 ** 3, 10 ** 6)),
    ('num', lambda: ceiling((2 * pi * 2 * 3 + pi * 2 ** 2) / 8)),
    ('dp:0', lambda: pi * 3 ** 2 * 8 + R(1, 3) * pi * 3 ** 2 * 2),
    ('pi', lambda: R(1, 3) * pi * 6 ** 2 * 12 - R(1, 3) * pi * 3 ** 2 * 6),
    ('ratio', _c29r),
    ('expr', lambda: sqrt(10 ** 2 - (sqrt(10 ** 2 + 10 ** 2) / 2) ** 2)),
    ('num', lambda: 30 * sqrt(R(200, 50)) ** 3),
    ('num', _c32r),
    ('num', _c33r),
    # ---- unit 8 (questions 34-50)
    ('num', lambda: R(360, 40)),
    ('deg:0', lambda: 118 - 52),
    ('deg:0', lambda: R(180 - 38, 2)),
    ('deg:0', lambda: R((10 - 2) * 180, 10)),
    ('text', lambda: 'SSS' if len({R(12, 4), R(18, 6), R(21, 7)}) == 1 else None),
    ('num', lambda: R(12, 8) * 14),
    ('num', lambda: 24 * R(2, 3)),
    ('num', lambda: 12 * R(6 + 4, 6)),
    ('yesno', lambda: 'yes' if R(5, 5 + 10) == R(4, 4 + 8) else 'no'),
    ('deg:0', lambda: R(180 - 64, 2)),
    ('num', lambda: 60 * R(15, 20)),
    ('num', lambda: sqrt(4 * 9)),
    ('num', lambda: 36 * R(5, 2) / 4),
    ('num', lambda: R(18, 12) * (6 + 8 + 12)),
    ('num', _c48),
    ('num', _c49),
    ('num', lambda: 18 * R(16, 9) - 18),
    # ---- unit 108 (questions 51-67): the keyed option's text
    ('mc', lambda: 'SSS'),
    ('mc', lambda: 'SAS'),
    ('mc', lambda: 'Matching angles of congruent triangles'),
    ('mc', lambda: 'SAS'),
    ('mc', lambda: 'SSS'),
    ('mc', lambda: '\u2220OAB = \u2220OCD (alternate angles, AB \u2225 DC) and \u2220AOB = \u2220COD (vertically opposite)'),
    ('mc', lambda: 'Alternate angles, AB \u2225 DC'),
    ('mc', lambda: 'The diagonals are perpendicular'),
    ('mc', lambda: 'AAA: \u2220A is common and \u2220ADB = \u2220ABC = 90\u00b0'),
    ('mc', lambda: 'PT/PR = PS/PQ'),
    ('mc', lambda: 'SAS' if R(10, 10 + 5) == R(8, 8 + 4) == R(2, 3) else None),
    ('mc', lambda: 'Corresponding angles are equal'),
    ('mc', lambda: 'MN \u2225 BC and MN = \u00bdBC'),
    ('mc', lambda: 'A rectangle'),
    ('mc', lambda: 'AAS'),
    ('mc', _mc66),
    ('mc', lambda: 'AB\u00b2 = AD \u00d7 AC'),
    # ---- unit 12 (questions 68-100)
    ('expr', lambda: cos(pi / 6)),
    ('expr', lambda: sin(5 * pi / 6)),
    ('expr', lambda: cos(3 * pi / 4)),
    ('expr', lambda: cos(2 * pi / 3)),
    ('deg:0', lambda: acos(sin(25 * pi / 180)) * 180 / pi),
    ('deg:0', lambda: asin(sin(140 * pi / 180)) * 180 / pi),
    ('num', lambda: R(1, 2) * 8 * 11 * sin(pi / 6)),
    ('dp:1', lambda: R(1, 2) * 9 * 14 * sin(50 * pi / 180)),
    ('num', lambda: sqrt(5 ** 2 + 8 ** 2 - 2 * 5 * 8 * cos(pi / 3))),
    ('sexpr', lambda: 6 * sin(pi / 4) / sin(pi / 6)),
    ('dp:2', lambda: sqrt(7 ** 2 + 10 ** 2 - 2 * 7 * 10 * cos(48 * pi / 180))),
    ('deg:1', lambda: acos(R(6 ** 2 + 9 ** 2 - 11 ** 2, 2 * 6 * 9)) * 180 / pi),
    ('deg:1', lambda: asin(9 * sin(70 * pi / 180) / 12) * 180 / pi),
    ('sexpr', lambda: R(1, 2) * 12 * 7 * sin(2 * pi / 3)),
    ('sexpr', lambda: sqrt(8 ** 2 - 4 ** 2)),
    ('deg:1', lambda: 180 - asin(R(2, 5)) * 180 / pi),
    ('deg:1', lambda: acos(R(-3, 5)) * 180 / pi),
    ('dp:2', lambda: 60 / (8 * sin(40 * pi / 180))),
    ('dp:2', lambda: 20 * sin(35 * pi / 180) / sin(115 * pi / 180)),
    ('num', lambda: sqrt(6 ** 2 + 8 ** 2 + 24 ** 2)),
    ('dp:1', lambda: sqrt(12 ** 2 + 15 ** 2 - 2 * 12 * 15 * cos(pi / 3))),
    ('dp:0', lambda: 600 * sin(50 * pi / 180) / sin(80 * pi / 180)),
    ('dp:0', lambda: sqrt((50 / tan(30 * pi / 180)) ** 2 + (50 / tan(20 * pi / 180)) ** 2)),
    ('dp:2', lambda: sqrt(9 ** 2 + 14 ** 2 - 2 * 9 * 14 * cos(110 * pi / 180))),
    ('dp:0', _c92),
    ('dp:0', lambda: sqrt(200 ** 2 + 150 ** 2 - 2 * 200 * 150 * cos(2 * pi / 3))),
    ('dp:0', lambda: sqrt(85 ** 2 + 120 ** 2 - 2 * 85 * 120 * cos(35 * pi / 180))),
    ('pairdeg', _c95),
    ('sexpr', lambda: 6 * sqrt(2) * sin(pi / 3) / sin(pi / 4)),
    ('deg:1', lambda: atan(R(4) / (4 * sqrt(2))) * 180 / pi),
    ('deg:1', lambda: acos(R(5 ** 2 + 6 ** 2 - 4 ** 2, 2 * 5 * 6)) * 180 / pi),
    ('deg:1', lambda: atan(R(12, 5)) * 180 / pi),
    ('sexpr', _c100),
    # ---- PR 4: unit 9 (questions 1-33 of the draft)
    ('num', lambda: R(2) ** 3 * R(2) ** -5),
    ('num', lambda: solve(Eq(2 ** n, 128), n)[0]),
    ('sci', lambda: R('0.000308')),
    ('num', lambda: R(125) ** R(1, 3)),
    ('num', lambda: R(32) ** R(2, 5)),
    ('num', lambda: nsimplify(simplify(log(R(7) ** R(1, 5)) / log(7)))),
    ('num', lambda: solve(Eq(5 ** x, 625), x)[0]),
    ('num', lambda: solve(Eq(2 ** x, R(1, 16)), x)[0]),
    ('num', lambda: simplify(log(64) / log(4))),
    ('yint', lambda: (5 * 3 ** x).subs(x, 0)),
    ('expr', lambda: expand((2 * a ** 3 * b) ** 2 * 3 * a ** -4 * b)),
    ('sci', lambda: R(6) * 10 ** 5 * R(4) * R(10) ** -2),
    ('num', lambda: R(81) ** R(-3, 4)),
    ('num', lambda: R(3, 4) + R(1, 6)),
    ('num', lambda: simplify(log(128) / log(8))),
    ('num', lambda: solve(Eq(3 ** (2 * x - 1), 243), x)[0]),
    ('num', lambda: [s_ for s_ in solve(Eq(a ** 2, 9), a) if s_ > 1][0]),   # the graph passes through (2, 9) with a > 1
    ('num', lambda: 500 * R(2) ** 6),
    ('num', lambda: simplify(log(R(1, 32)) / log(2))),
    ('num', lambda: solve(Eq(log(x) / log(2), 7), x)[0]),
    ('sci', lambda: R(2) * 1000 / (R(4) * R(10) ** -6)),
    ('num', lambda: half_up(15000 * R(103, 100) ** 6, 0)),
    ('num', lambda: 160 * R(1, 2) ** (12 // 3)),
    ('num', lambda: half_up(90 * R(95, 100) ** 10, 0)),
    ('between', lambda: (int(floor(log(200) / log(3))), int(floor(log(200) / log(3))) + 1)),
    ('num', lambda: solve(Eq(k * 2 ** 2, 12), k)[0]),   # the graph passes through (2, 12)
    ('num', lambda: (1 - R(88, 100)) * 100),
    ('num', lambda: _c28()),
    ('num', lambda: R(5) ** 2 * 2 ** 3),
    ('set', lambda: [simplify(log(r_) / log(2)) for r_ in solve(Eq(u ** 2 - 10 * u + 16, 0), u)]),   # u = 2^x
    ('num', lambda: simplify(log(27) / log(9))),
    ('pair:ab', lambda: _c32p()),
    ('num', lambda: simplify((3 ** (n + 2) - 3 ** n) / (4 * 3 ** n))),
    # ---- PR 4: unit 14 (questions 34-66)
    ('num', lambda: solve(Eq(log(3) / log(2) + log(7) / log(2), log(k) / log(2)), k)[0]),
    ('num', lambda: solve(Eq(log(42) / log(5) - log(6) / log(5), log(k) / log(5)), k)[0]),
    ('num', lambda: solve(Eq(3 * log(2) / log(10), log(k) / log(10)), k)[0]),
    ('num', lambda: simplify(log(1) / log(7))),
    ('num', lambda: simplify(log(6 ** 5) / log(6))),
    ('dp:4', lambda: log(70) / log(10)),
    ('mc', lambda: _c40()),
    ('xint', lambda: solve(Eq(log(x) / log(3), 0), x)[0]),
    ('mc', lambda: _c42()),
    ('num', lambda: simplify(log(4) / log(10) + log(25) / log(10))),
    ('num', lambda: simplify(log(54) / log(3) - log(2) / log(3))),
    ('num', lambda: simplify(2 * log(5) / log(10) + log(40) / log(10))),
    ('num', lambda: simplify(log(32) / log(8))),
    ('dp:4', lambda: log(20) / log(5)),
    ('dp:2', lambda: log(20) / log(3)),
    ('num', lambda: solve(Eq(x + 3, 2 ** 4), x)[0]),
    ('num', lambda: [s_ for s_ in solve(Eq(x ** 2, 49), x) if s_ > 0][0]),
    ('num', lambda: [s_ for s_ in solve(Eq(log(4) / log(a), 2), a) if s_ > 1][0]),   # the graph passes through (4, 2)
    ('sexpr', lambda: _c52()),
    ('num', lambda: simplify(log(48) / log(2) - 2 * log(6) / log(2) + log(24) / log(2))),
    ('dp:2', lambda: log(25) / log(2)),
    ('num', lambda: _first_n(lambda i: 20000 * R(106, 100) ** i > 30000)),
    ('num', lambda: _first_n(lambda i: 40000 * R(85, 100) ** i < 10000)),
    ('dp:1', lambda: log(R(1, 2)) / (-R(2, 100) * log(10))),
    ('dp:1', lambda: log(5000) / log(10)),
    ('num', lambda: solve(Eq(log(4 - k) / log(2), 0), k)[0]),   # the graph crosses the x-axis at x = 4
    ('var:x', lambda: -2),
    ('num', lambda: _c61()),
    ('num', lambda: _c62()),
    ('set', lambda: [2 ** r_ for r_ in solve(Eq(u ** 2 - 5 * u + 6, 0), u)]),   # u = log2 x
    ('num', lambda: simplify(log(3) / log(2) * (log(5) / log(3)) * (log(16) / log(5)))),
    ('rhs:y', lambda: 10 ** 2 * x ** 3),
    ('dp:2', lambda: log(2) / log(R(5, 3))),
    # ---- PR 5: unit 11 (questions 1-33)
    ('num', lambda: sqrt(circ(x ** 2 + y ** 2 - 81)[2])),
    ('circle', lambda: (0, 0, R(7) ** 2)),
    ('pt', lambda: circ((x - 4) ** 2 + (y + 1) ** 2 - 36)[:2]),
    ('sexpr', lambda: sqrt(circ((x + 2) ** 2 + (y - 5) ** 2 - 20)[2])),
    ('num', lambda: R(12) / (-3)),
    ('asym', lambda: ('x', solve(fraction(cancel(1 / (x - 6)))[1], x)[0])),
    ('asym', lambda: ('y', limit(1 / x + 4, x, oo))),
    ('pos', lambda: _c8()),
    ('num', lambda: solve(Eq(a / 1, 3), a)[0]),   # the graph passes through (1, 3)
    ('mc', lambda: _c10()),
    ('circle', lambda: (-3, 2, R(5) ** 2)),
    ('circle', lambda: _c12()),
    ('pt', lambda: circ(x ** 2 + y ** 2 - 6 * x + 4 * y - 12)[:2]),
    ('num', lambda: sqrt(circ(x ** 2 + y ** 2 + 8 * x - 2 * y + 8)[2])),
    ('xint', lambda: solve(Eq(6 / x - 2, 0), x)[0]),
    ('rhs:y', lambda: (1 / x).subs(x, x - 5)),
    ('set', lambda: solve(Eq(x ** 2, x + 6), x)),
    ('pt', lambda: _c18()),
    ('pts2', lambda: [(s_[x], s_[y]) for s_ in solve([Eq(y, x + 3), Eq(x * y, 4)], [x, y], dict=True)]),
    ('mc', lambda: _c20()),
    ('circle', lambda: (3, -2, R(4) ** 2)),
    ('num', lambda: _c22()),
    ('num', lambda: _c23()),
    ('num', lambda: sqrt((5 + 1) ** 2 + (10 - 2) ** 2) - 8),
    ('circle', lambda: _c25()),
    ('pt', lambda: _c26()),
    ('mc', lambda: _c27()),
    ('set', lambda: solve(discriminant(expand(x ** 2 + (3 * x + k) ** 2 - 10), x), k)),
    ('circle', lambda: _c29()),
    ('sexpr', lambda: _c30()),
    ('num', lambda: solve(Eq(circ(x ** 2 + y ** 2 - 10 * x + 6 * y + c)[2], 16), c)[0]),
    ('kv:ak', lambda: _c32()),
    ('pi', lambda: pi * 4 ** 2 / 2),   # the line y = x passes through the centre, so it cuts the disc in half
    # ---- PR 5: unit 15 (questions 34-66)
    ('num', lambda: R(sum(1 for ch_ in 'STATISTICS' if ch_ != 'S'), len('STATISTICS'))),
    ('num', lambda: R('0.35') + R('0.4') - R('0.15')),
    ('num', lambda: R(sum(1 for i_, j_ in product(range(1, 7), repeat=2) if i_ + j_ >= 10), 36)),
    ('num', lambda: R(len([n_ for n_ in range(1, 7) if n_ % 2 and n_ > 2]), len([n_ for n_ in range(1, 7) if n_ % 2]))),
    ('num', lambda: _c38()),
    ('num', lambda: R('0.3') * R('0.6') / R('0.6')),   # independent: P(A and B) = P(A) P(B), then divide by P(B)
    ('num', lambda: R('0.12') / R('0.4')),
    ('num', lambda: R(7 - 1, 7 + 5 - 1)),
    ('num', lambda: R(1, 4) * R(1, 4)),
    ('mc', lambda: _c43()),
    ('num', lambda: R(12, 12 + 18)),
    ('num', lambda: (R('0.45') + R('0.5') - R('0.75')) / R('0.5')),
    ('num', lambda: R(6 * 4, math.comb(10, 2))),
    ('yesno', lambda: 'yes' if R('0.4') * R('0.25') == R('0.1') else 'no'),
    ('num', lambda: R(13, 52) * R(12, 51)),
    ('num', lambda: _c49()),
    ('num', lambda: R(3, (5 - 1) + 3)),
    ('num', lambda: R(len([n_ for n_ in range(1, 26) if n_ % 4 == 0 or n_ % 6 == 0]), 25)),
    ('num', lambda: R(sum(1 for i_, j_ in product(range(1, 7), repeat=2) if (i_ + j_) % 2 == 0 or i_ + j_ > 9), 36)),
    ('num', lambda: 1 - R(3, 5) ** 2),
    ('num', lambda: R('0.3') * R('0.5') + R('0.7') * R('0.2')),
    ('num', lambda: R(48 + 35 - (90 - 18), 35)),
    ('num', lambda: 1 - R('0.4') ** 3),
    ('num', lambda: R(120, 200) * R(90, 200) * 200),
    ('num', lambda: R(4, 9) * R(3, 8) * R(2, 7)),
    ('num', lambda: R(4 + 6, 8 + 4 + 6 + 3)),
    ('num', lambda: R(16, 100 - 48)),
    ('num', lambda: R('0.3') * R('0.06') / (R('0.7') * R('0.02') + R('0.3') * R('0.06'))),
    ('num', lambda: solve(Eq(R('0.4') + b - R('0.4') * b, R('0.7')), b)[0]),
    ('num', lambda: [s_ for s_ in solve(Eq(n / (n + 4) * (n - 1) / (n + 3), R(1, 3)), n) if s_ > 0][0]),
    ('num', lambda: _c64()),
    ('num', lambda: _c65()),
    ('num', lambda: 1 - R(5, 9) * R(4, 8) * R(3, 7)),
    # ---- PR 5: unit 16 (questions 67-99)
    ('num', lambda: solve(Eq(k * 8, 36), k)[0]),
    ('formula:y', lambda: solve(Eq(k / 4, 15), k)[0] / x),
    ('num', lambda: solve(Eq(k * 2 ** 3, 40), k)[0]),
    ('formula:y', lambda: solve(Eq(k * sqrt(16), 12), k)[0] * sqrt(x)),
    ('mc', lambda: _c71()),
    ('num', lambda: simplify((2 * x) ** 2 / x ** 2)),
    ('num', lambda: simplify((1 / (3 * x)) / (1 / x))),
    ('num', lambda: solve(Eq(k * 4 * 5, 60), k)[0]),
    ('formula:y', lambda: _c75()),
    ('num', lambda: solve(Eq(k / 2 ** 2, 5), k)[0]),
    ('num', lambda: [s_ for s_ in solve(Eq(solve(Eq(k * 3 ** 2, 45), k)[0] * x ** 2, 80), x) if s_ > 0][0]),
    ('num', lambda: solve(Eq(k / 2 ** 2, 9), k)[0] / 6 ** 2),
    ('num', lambda: solve(Eq(solve(Eq(k * sqrt(25), 20), k)[0] * sqrt(x), 28), x)[0]),
    ('formula:y', lambda: (R(15) - 0) / (5 - 0) * x ** 2),   # the graph of y against x^2 is a line through (0, 0) and (5, 15)
    ('num', lambda: solve(Eq(k * 4 / 6, 10), k)[0] * 8 / 5),
    ('formula:a', lambda: solve(Eq(k * 5 * 3 ** 2, 90), k)[0] * b * c ** 2),
    ('num', lambda: (sqrt(R('1.44')) - 1) * 100),
    ('num', lambda: (1 / R('0.8') - 1) * 100),
    ('num', lambda: [s_ for s_ in solve(Eq(t ** 4, 81), t) if s_.is_real and s_ > 0][0]),
    ('num', lambda: R(3) ** 2 / 2),
    ('num', lambda: 20 * R(80, 50) ** 2),
    ('num', lambda: R(600 * 100) / 240),
    ('num', lambda: [s_ for s_ in solve(Eq(R(48 * 3 ** 2) / x ** 2, 12), x) if s_ > 0][0]),
    ('num', lambda: 2 * sqrt(R('2.25'))),
    ('num', lambda: solve(Eq(k * 2 / 4, 6), k)[0] * 6 / 9),
    ('num', lambda: 8 * R(30, 20) ** 2),
    ('num', lambda: solve(Eq(k * 100 / 2 ** 2, 3), k)[0] * 150 / 3 ** 2),
    ('num', lambda: (1 / R('0.8') ** 2 - 1) * 100),
    ('num', lambda: R('9.8') * 8 / 2 ** 2),
    ('formula:y', lambda: _c96()),
    ('num', lambda: solve(Eq(k / 3 ** 2, 8), k)[0] / 2 ** 2),
    ('num', lambda: (1 - 1 / R('1.25') ** 2) * 100),
    ('num', lambda: R(6400) - R(6400) * (R(3, 8) ** 2 + R(5, 8) ** 2)),
    # ---- unit 18 (PR 6 y10-statistics), every value computed from the data in the question (or in its figure)
    ('num', lambda: st_quart([3, 5, 8, 9, 12, 14, 20])[0]),
    ('num', lambda: st_quart([4, 7, 9, 10, 13, 15, 19, 24])[1]),
    ('num', lambda: R('31') - R('17.5')),
    ('num', lambda: st_med(st_fig('The box plot shows the ages')['plots'][0]['v'])),
    ('num', lambda: _c18_5()),
    ('num', lambda: R(2, 4) * 100),   # the box holds the 2 middle quarters of the 4 equal parts
    ('mc', lambda: _c18_7()),
    ('dp:1', lambda: st_sigma([5, 7, 7, 9, 12])),
    ('mc', lambda: _c18_9()),
    ('num', lambda: 3 * 8 + 12),
    ('num', lambda: _c18_11()),
    ('num', lambda: _c18_12()),
    ('num', lambda: _c18_13()),
    ('num', lambda: (lambda q_: q_[1] + R(3, 2) * (q_[1] - q_[0]))((R(20), R(32)))),
    ('num', lambda: _c18_15()),
    ('mc', lambda: _c18_16()),
    ('dp:1', lambda: _c18_17()),
    ('num', lambda: _c18_18()),
    ('num', lambda: R(64) + 2 * R('7.5')),
    ('num', lambda: R(74 - 62, 8)),
    ('num', lambda: _c18_21()),
    ('stw', lambda: 'Maths' if R(71 - 62, 6) > R(80 - 72, 8) else 'English'),
    ('formula:y', lambda: _c18_23()),
    ('num', lambda: R(31) + R(49 - 31, 10 - 4) * (8 - 4)),
    ('stw', lambda: 'interpolation' if 5 <= 16 <= 12 else 'extrapolation'),
    ('num', lambda: _c18_26()),
    ('num', lambda: _c18_27()),
    ('kv:xy', lambda: _c18_28()),
    ('num', lambda: _c18_29()),
    ('num', lambda: R(65) + R(71 - 56, 10) * 12),
    ('num', lambda: _c18_31()),
    ('dp:1', lambda: sqrt(R(8 * 3 ** 2, 8 + 1))),   # 8 values with a sum of squares 8 x 3^2; the new value is the mean, so the sum stays and n = 9
    ('num', lambda: R(60) - (R(64) + R(46 - 64, 8 - 2) * (5 - 2))),
]

# ---- PR 5 (y10-curves-chance): helpers of the independent computation
# ---- PR 6 (y10-statistics): helpers of the independent computation (quartiles by the ICE-EM method, population standard deviation)
def st_med(v):
    v = sorted(R(str(z)) for z in v); n_ = len(v)
    return v[n_ // 2] if n_ % 2 else (v[n_ // 2 - 1] + v[n_ // 2]) / 2

def st_quart(v):
    """(Q1, Q3): the values in order; for an odd number of values the median is left out of both halves; the medians of the halves."""
    v = sorted(R(str(z)) for z in v); n_ = len(v)
    return st_med(v[:n_ // 2]), st_med(v[(n_ + 1) // 2:])

def st_sigma(v):
    """The population standard deviation (divide by n), exact."""
    v = [R(str(z)) for z in v]; n_ = len(v); m_ = sum(v) / n_
    return sqrt(sum((z - m_) ** 2 for z in v) / n_)

def st_fig(prefix):
    """The figure of the unit 18 question that starts with `prefix`, read from BANK_JSONL (the data is read from the figure, not from the hint)."""
    for l_ in BANK_JSONL.strip().split('\n'):
        e_ = json.loads(l_)
        if e_['unit'] == 18 and e_['q'].startswith(prefix): return e_['fig']
    raise KeyError(prefix)

def st_expand(rows_):
    """A frequency table (value, frequency) as the list of values."""
    return [z for v_, f_ in rows_ for z in [v_] * f_]

def st_pearson(pts):
    n_ = len(pts); mx_ = R(sum(p_[0] for p_ in pts), n_); my_ = R(sum(p_[1] for p_ in pts), n_)
    sxy = sum((p_[0] - mx_) * (p_[1] - my_) for p_ in pts); sxx = sum((p_[0] - mx_) ** 2 for p_ in pts); syy = sum((p_[1] - my_) ** 2 for p_ in pts)
    return sxy / sqrt(sxx * syy)

def _c18_5():
    p_ = st_fig('The box plot shows the marks')['plots'][0]; allv = list(p_['v']) + list(p_.get('out', [])); return R(max(allv) - min(allv))

def _c18_7():
    opts = [l_['mc'] for l_ in (json.loads(z) for z in BANK_JSONL.strip().split('\n')) if l_['unit'] == 18 and l_['q'].startswith('All four data sets')][0]
    sets = [[int(z) for z in o_.split(',')] for o_ in opts]
    assert all(R(sum(s_), len(s_)) == 6 for s_ in sets)   # every data set has a mean of 6
    return opts[max(range(4), key=lambda i: st_sigma(sets[i]))]

def _c18_9():
    r_ = st_pearson([tuple(p_) for p_ in st_fig('The scatter plot shows the temperature')['pts']]); a_ = abs(Nf(r_, 30))
    return ('strong' if a_ >= R(4, 5) else 'weak' if a_ >= R(3, 10) else 'none') + (' and ' + ('positive' if r_ > 0 else 'negative'))

def _c18_11():
    f_ = st_fig('The stem-and-leaf plot'); vals_ = [int(s_) * 10 + int(l_) for s_, ls_ in f_['rows'] for l_ in ls_.split()]
    assert len(vals_) == 13
    q_ = st_quart(vals_); return q_[1] - q_[0]

def _c18_12():
    q_ = st_quart(st_expand(st_fig('The table shows the number of goals')['rows'])); return q_[1] - q_[0]

def _c18_13():
    P_ = {p_['l']: p_['v'] for p_ in st_fig('The box plots show')['plots']}
    return (P_['Class B'][3] - P_['Class B'][1]) - (P_['Class A'][3] - P_['Class A'][1])

def _c18_15():
    d_ = [2, 14, 15, 17, 18, 20, 21, 30]; q1, q3 = st_quart(d_); i_ = q3 - q1
    return sum(1 for z in d_ if z < q1 - R(3, 2) * i_ or z > q3 + R(3, 2) * i_)

def _c18_16():
    c_ = {int(k_): v_ for k_, v_ in st_fig('The dot plot shows')['counts'].items()}; d_ = st_expand(sorted(c_.items()))
    m_ = R(sum(d_), len(d_)); md_ = st_med(d_)
    return 'negatively skewed' if m_ < md_ else 'positively skewed' if m_ > md_ else 'symmetric'   # the mean is pulled towards the long tail

def _c18_17():
    return st_sigma(st_expand(st_fig('The table shows the ratings')['rows']))

def _c18_18():
    base = [16, 24]; assert R(sum(base), 2) == 20 and st_sigma(base) == 4   # a data set with mean 20 and standard deviation 4
    return st_sigma([z + 6 for z in base])

def _c18_21():
    P_ = {p_[0]: p_[1] for p_ in st_fig('The graph shows the sales')['series'][0]['pts']}; return R(P_[5] - P_[1], P_[1]) * 100

def _c18_23():
    f_ = st_fig('The scatter plot shows the hours of study')['fit']; m_ = R(f_[1][1] - f_[0][1], f_[1][0] - f_[0][0]); return m_ * x + (f_[0][1] - m_ * f_[0][0])

def _c18_26():
    v_ = st_fig('The box plot shows the masses')['plots'][0]['v']; return R(4 - v_.index(130), 4) * 80   # 130 g is a quartile value of the plot; the share above it, of 80 apples

def _c18_27():
    d_ = [3, 6, 7, 7, 8, 8, 9, 9, 10, 13]; m_ = R(sum(d_), len(d_)); s_ = st_sigma(d_)
    return sum(1 for z in d_ if abs(z - m_) <= s_)

def _c18_28():
    x_, y_ = symbols('x_ y_'); q1_ = R('9.5'); iqr_ = R('13.5')
    ax = solve(Eq((8 + x_) / 2, q1_), x_)[0]; ay = solve(Eq((21 + y_) / 2, q1_ + iqr_), y_)[0]
    assert sorted([3, 8, ax, 14, 18, 21, ay, 30]) == [3, 8, ax, 14, 18, 21, ay, 30]   # the values are in order
    return (ax, ay)

def _c18_29():
    x_ = Symbol('x_', positive=True); d_ = [4, 4, x_, x_]; m_ = sum(d_) / 4
    return [s_ for s_ in solve(Eq(sum((z - m_) ** 2 for z in d_) / 4, 9), x_) if s_ > 4][0]

def _c18_31():
    d_ = [11, 14, 15, 17, 18, 20, 23]; x_ = 23   # x is the greatest value, so it is not in either half: Q1 and Q3 do not depend on it
    q1, q3 = st_quart(d_ + [x_]); assert (q1, q3) == st_quart(d_ + [x_ + 40])
    while not x_ > q3 + R(3, 2) * (q3 - q1): x_ += 1
    return R(x_)

def stw_forms(w):
    """The words accepted for a word answer (unit 18): the word, and its other forms."""
    return {'maths': {'maths', 'mathematics', 'in maths', 'math'}, 'extrapolation': {'extrapolation', 'extrapolating'}, 'interpolation': {'interpolation', 'interpolating'}, 'english': {'english', 'in english'}}[w.lower()]

def circ(e):
    """(h, k, r^2) of the circle e = 0 (x^2 + y^2 + Dx + Ey + F = 0): the centre (-D/2, -E/2) and r^2 = h^2 + k^2 - F."""
    e = expand(e); assert e.coeff(x, 2) == 1 and e.coeff(y, 2) == 1
    h_, k_ = -e.coeff(x, 1) / 2, -e.coeff(y, 1) / 2
    return (h_, k_, h_ ** 2 + k_ ** 2 - e.subs({x: 0, y: 0}))

def _mcpt(p_): return '(%s, %s)' % tuple(str(v_).replace('-', MINUS) for v_ in p_)

def _c8():
    d_ = 3 ** 2 + (-4) ** 2; r2_ = 36   # the point (3, -4) and the circle x^2 + y^2 = 36
    return 'inside' if d_ < r2_ else ('on' if d_ == r2_ else 'outside')

def _c10():
    opts = [(0, 1), (1, 3), (-1, 0), (2, 4)]   # which point is in y > 2x + 1
    good = [p_ for p_ in opts if p_[1] > 2 * p_[0] + 1]; assert len(good) == 1
    return _mcpt(good[0])

def _c12():
    P_, Q_ = (-2, 2), (4, 2)   # the figure: the ends of a diameter
    h_, k_ = R(P_[0] + Q_[0], 2), R(P_[1] + Q_[1], 2); r_ = sqrt((Q_[0] - P_[0]) ** 2 + (Q_[1] - P_[1]) ** 2) / 2
    return (h_, k_, r_ ** 2)

def _c18():
    s_ = [r_ for r_ in solve([Eq(y, x + 1), Eq(x ** 2 + y ** 2, 13)], [x, y], dict=True) if r_[x] > 0 and r_[y] > 0]
    assert len(s_) == 1; return (s_[0][x], s_[0][y])

def _c20():
    # the figure: the half-plane below the dashed line y = x + 1; which of the 4 inequalities is that region (checked on every whole-number point of the window)
    opts = [('y < x + 1', lambda X, Y: Y < X + 1), ('y \u2264 x + 1', lambda X, Y: Y <= X + 1), ('y > x + 1', lambda X, Y: Y > X + 1), ('y \u2265 x + 1', lambda X, Y: Y >= X + 1)]
    reg = lambda X, Y: Y < X + 1   # side "below", dashed (the line itself is not in the region)
    good = [nm for nm, f in opts if all(f(X, Y) == reg(X, Y) for X in range(-4, 5) for Y in range(-4, 5))]
    assert len(good) == 1; return good[0]

def _c22():
    # x >= 0, y >= 0, x + 2y <= 8: a triangle with corners (0, 0), (8, 0), (0, 4)
    X_ = solve(Eq(x + 2 * 0, 8), x)[0]; Y_ = solve(Eq(0 + 2 * y, 8), y)[0]
    return R(1, 2) * X_ * Y_

def _c23():
    xs_ = solve(Eq(x ** 2 + 6 ** 2, 100), x); return max(xs_) - min(xs_)

def _c25():
    A_, B_ = (-1, 2), (5, 10)
    h_, k_ = R(A_[0] + B_[0], 2), R(A_[1] + B_[1], 2); d_ = sqrt((B_[0] - A_[0]) ** 2 + (B_[1] - A_[1]) ** 2)
    return (h_, k_, (d_ / 2) ** 2)

def _c26():
    xs_ = [s_ for s_ in solve(Eq(6 * x - x ** 2, 2 * x), x) if s_ != 0]; assert len(xs_) == 1
    return (xs_[0], 2 * xs_[0])

def _c27():
    # the figure: above y = x and below y = -x + 4 (both lines solid); which pair of inequalities is that region
    P_ = lambda X, Y: (Y >= X, X + Y <= 4, Y <= X, X + Y >= 4)
    opts = [('y \u2264 x and x + y \u2264 4', lambda X, Y: P_(X, Y)[2] and P_(X, Y)[1]), ('y \u2265 x and x + y \u2264 4', lambda X, Y: P_(X, Y)[0] and P_(X, Y)[1]),
            ('y \u2265 x and x + y \u2265 4', lambda X, Y: P_(X, Y)[0] and P_(X, Y)[3]), ('y \u2264 x and x + y \u2265 4', lambda X, Y: P_(X, Y)[2] and P_(X, Y)[3])]
    reg = lambda X, Y: Y >= X and Y <= -X + 4
    good = [nm for nm, f in opts if all(f(X, Y) == reg(X, Y) for X in range(-3, 6) for Y in range(-2, 7))]
    assert len(good) == 1; return good[0]

def _c29():
    h_, k_, r2_ = symbols('h_ k_ r2_')
    s_ = solve([Eq((0 - h_) ** 2 + (0 - k_) ** 2, r2_), Eq((6 - h_) ** 2 + (0 - k_) ** 2, r2_), Eq((0 - h_) ** 2 + (8 - k_) ** 2, r2_)], [h_, k_, r2_], dict=True)
    assert len(s_) == 1; return (s_[0][h_], s_[0][k_], s_[0][r2_])

def _c30():
    P_ = [(s_[x], s_[y]) for s_ in solve([Eq(y, x - 1), Eq(x ** 2 + y ** 2, 25)], [x, y], dict=True)]; assert len(P_) == 2
    return sqrt((P_[0][0] - P_[1][0]) ** 2 + (P_[0][1] - P_[1][1]) ** 2)

def _c32():
    # y = a/x + k: the dashed asymptote is y = k = 1; the graph passes through (1, 3)
    k_ = 1
    a_ = solve(Eq(a / 1 + k_, 3), a)[0]; assert a_ / 2 + k_ == 2   # and through (2, 2)
    return (a_, k_)

def _c38():
    T_ = [[27, 18, 45], [9, 26, 35], [36, 44, 80]]   # the two-way table of the figure; rows Adult, Child, Total; columns Hot, Cold, Total
    assert all(T_[i_][0] + T_[i_][1] == T_[i_][2] for i_ in range(3)) and all(T_[0][j_] + T_[1][j_] == T_[2][j_] for j_ in range(3))
    return R(T_[1][0], T_[1][2])

def _c43():
    die_ = range(1, 7); even_ = {n_ for n_ in die_ if n_ % 2 == 0}; prime_ = {n_ for n_ in die_ if n_ > 1 and all(n_ % d_ for d_ in range(2, n_))}
    odd_ = set(die_) - even_
    opts = [('Even; prime', even_, prime_), ('Less than 3; odd', {n_ for n_ in die_ if n_ < 3}, odd_), ('Multiple of 3; even', {n_ for n_ in die_ if n_ % 3 == 0}, even_), ('Greater than 4; less than 3', {n_ for n_ in die_ if n_ > 4}, {n_ for n_ in die_ if n_ < 3})]
    good = [nm for nm, A_, B_ in opts if not (A_ & B_)]; assert len(good) == 1; return good[0]

def _c49():
    outs_ = [''.join(o_) for o_ in product('HT', repeat=3)]; cond_ = [o_ for o_ in outs_ if 'H' in o_]
    return R(sum(1 for o_ in cond_ if o_.count('H') == 3), len(cond_))

def _c64():
    outs_ = [(i_, j_) for i_, j_ in product(range(1, 7), repeat=2) if i_ + j_ >= 9]
    return R(sum(1 for i_, j_ in outs_ if 6 in (i_, j_)), len(outs_))

def _c65():
    pb_, pa_ = R('0.1') / R('0.25'), R('0.1') / R('0.5')   # P(B) from P(A | B) and P(A) from P(B | A)
    return pa_ + pb_ - R('0.1')

def _c71():
    opts = [('y = x/8', x / 8), ('xy = 8', 8 / x), ('y = 8 ' + MINUS + ' x', 8 - x), ('y = 8x', 8 * x)]   # inverse proportion: x times y is constant
    good = [nm for nm, f_ in opts if simplify((x * f_).diff(x)) == 0]; assert len(good) == 1; return good[0]

def _c75():
    P_ = [(2, 12), (4, 6), (8, 3)]; assert len({a_ * b_ for a_, b_ in P_}) == 1
    return P_[0][0] * P_[0][1] / x

def _c96():
    s_ = solve([Eq(a + b, 7), Eq(2 * a + b / 2, 8)], [a, b], dict=True); assert len(s_) == 1
    return s_[0][a] * x + s_[0][b] / x


def _c32p():
    # y = a * b^x through (1, 6) and (3, 54), b > 0: a*b = 6 and a*b^3 = 54
    s_ = [r_ for r_ in solve([Eq(a * b, 6), Eq(a * b ** 3, 54)], [a, b], dict=True) if r_[b] > 0]
    assert len(s_) == 1; return (s_[0][a], s_[0][b])

def _c52():
    # log10 2 = p and log10 3 = q: log10 18 = log10 2 + 2 log10 3 = p + 2q (checked as numbers)
    q_ = Symbol('q'); e_ = p + 2 * q_
    assert abs(Nf((log(2) / log(10)) + 2 * (log(3) / log(10)) - log(18) / log(10), 30)) < 1e-25
    return e_

def sci_back(s):
    """(mantissa, exponent) of a number in scientific notation typed as 3.08 × 10⁻⁴, 3.08x10^-4 or 3.08x10^(-4)."""
    t = clean(s).replace(' ', '').replace('\u00d7', 'x').replace('*', 'x')
    t = re.sub(r'[\u207b\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+', lambda m: '^' + m.group(0).translate(SUPS2), t)
    t = t.replace('x10-', 'x10^-')
    m = re.fullmatch(r'(\d+(?:\.\d+)?)x10\^\(?(-?\d+)\)?', t)
    return (R(m.group(1)), int(m.group(2))) if m else None
SUPS2 = str.maketrans('\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079', '-0123456789')

SUBD = str.maketrans('0123456789', '\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089')
def _c40():
    # which of "log_b N = r" means the same as 4^3 = 64: the one with b^r = N
    opts = [(3, 64, 4), (64, 4, 3), (4, 64, 3), (4, 3, 64)]
    good = [(b_, n_, r_) for b_, n_, r_ in opts if R(b_) ** r_ == n_ and 4 ** 3 == 64]
    assert len(good) == 1; b_, n_, r_ = good[0]
    return 'log%s %d = %d' % (str(b_).translate(SUBD), n_, r_)

def _c42():
    # points (a, b) of y = 2^x become (b, a) on y = log2 x; which reflection sends (a, b) to (b, a)?
    pts = [(1, 2), (2, 4), (3, 8)]
    lines = {'the x-axis': lambda p_: (p_[0], -p_[1]), 'the y-axis': lambda p_: (-p_[0], p_[1]), 'y = -x': lambda p_: (-p_[1], -p_[0]), 'y = x': lambda p_: (p_[1], p_[0])}
    assert all(R(2) ** a_ == b_ and simplify(log(b_) / log(2) - a_) == 0 for a_, b_ in pts)
    good = [nm for nm, f in lines.items() if all(f(p_) == (p_[1], p_[0]) for p_ in pts)]
    assert good == ['y = x']; return good[0]

def _c28():
    s_ = solve(Eq(9 ** (x + 1), 27 ** (x - 1)), x); assert len(s_) == 1; return s_[0]

def _c61():
    s_ = [r_ for r_ in solve(Eq(x * (x - 2), 8), x) if r_ > 2]; assert len(s_) == 1
    assert simplify(log(s_[0]) / log(2) + log(s_[0] - 2) / log(2) - 3) == 0; return s_[0]

def _c62():
    s_ = solve(Eq(x + 6, 9 * (x - 2)), x); assert len(s_) == 1 and s_[0] > 2
    assert simplify(log(s_[0] + 6) / log(3) - log(s_[0] - 2) / log(3) - 2) == 0; return s_[0]


# ============================================================================ parsing an answer back
TR = standard_transformations + (implicit_multiplication_application, convert_xor)

def clean(s):
    return s.replace(MINUS, '-')

def num_back(s):
    t = clean(s).replace(' ', '').replace('$', '')
    t = re.sub(r'(?<=\d),(?=\d{3}(\D|$))', '', t)   # 3,000 (PR 5)
    t = re.sub(r'^(?:IQR|Q[13]|[A-Za-zΔθσ]{1,2})=', '', t)   # Q1=, Q3=, IQR=, σ= (PR 6)
    t = re.sub(r'(km/h|m/s²|m/s)$', '', t).replace('\u00b0', '')
    t = re.sub(r'\^[23]$', '', t)   # 16 m^2 (PR 5)
    t = re.sub(r'[a-zA-Z²³]+$', '', t).rstrip('%')
    return R(t)

def expr_back(s, evaluate=True):
    t = clean(s).replace('×', '*').replace('÷', '/')
    t = re.sub(r'\s*(cm²|cm|units)$', '', t)
    t = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '**' + m.group(0).translate(SUPS), t)
    t = re.sub(r'√(\d+)', r'sqrt(\1)', t)
    t = re.sub(r'√([a-z])', r'sqrt(\1)', t)   # 3√x (PR 5)
    t = re.sub(r'(\d)(?=[a-z(])', r'\1*', t)
    t = re.sub(r'(\d+)\.(\d+)', lambda m: '(%d/%d)' % (int(m.group(1) + m.group(2)), 10 ** len(m.group(2))), t)
    return parse_expr(t, local_dict=dict(SYMS), transformations=TR, evaluate=evaluate)

def split_eq(s):
    t = clean(s)
    return [z.strip() for z in t.split('=')]

def set_back(s):
    """A set of solutions typed as 'x=0 or x=9', '0, 9', 'x=-3±2√3', '(5±√17)/2 or ...': the list of values."""
    t = clean(s).strip(); out = []
    for z in [z for z in re.split(r'\s+or\s+|\s+and\s+|\s*,\s*', t) if z.strip()]:
        z = re.sub(r'^[a-zA-Z]\s*=\s*', '', z.strip())
        if '±' in z: out += [expr_back(z.replace('±', '+', 1)), expr_back(z.replace('±', '-', 1))]
        else: out.append(expr_back(z))
    return out

OPS = {'<': Lt, '<=': Le, '>': Gt, '>=': Ge}
def ineq_back(s):
    """An inequality answer as (a set of intervals, the set of letters used): 'or' joins (union), 'and' overlaps, a chain a<x<b is two parts."""
    t = clean(s).replace('≤', '<=').replace('≥', '>='); total = None; letters = set()
    for part in [z for z in re.split(r'\s+or\s+|\s*,\s*', t) if z.strip()]:
        cur = None
        for atom in re.split(r'\s+and\s+', part):
            tok = re.split(r'(<=|>=|<|>)', atom.replace(' ', ''))
            assert len(tok) in (3, 5), atom
            for i in range(0, len(tok) - 2, 2):
                rel = OPS[tok[i + 1]](expr_back(tok[i]), expr_back(tok[i + 2]))
                fs = rel.free_symbols; assert len(fs) == 1, atom
                letters |= fs; st = rel.as_set(); cur = st if cur is None else Intersection(cur, st)
        total = cur if total is None else Union(total, cur)
    return total, {l.name for l in letters}

def pi_back(s):
    t = clean(s).replace(' ', '').replace('×', '*')
    t = re.sub(r'(squareunits|cm²|cm³|cm|m²|m³|m)$', '', t).replace('π', 'pi')
    t = re.sub(r'(\d)(?=pi)', r'\1*', t)
    return parse_expr(t, transformations=TR)

def dp_text(s, deg):
    """(value, decimal places written) of a rounded number or angle: units and 'x =' stripped; None if it is not a plain number."""
    t = clean(s).replace(' ', '').replace('$', ''); t = re.sub(r'^[A-Za-zθσ]{1,2}=', '', t)
    t = t.rstrip('°') if deg else re.sub(r'[a-zA-Z²³]+$', '', t)
    m = re.fullmatch(r'(-?\d+)(?:\.(\d+))?', t)
    return (R(t), len(m.group(2) or '')) if m else None

def pos_forms(w):
    return {w, w + ' the circle', w[:2]}

def word_forms(w):
    return {w, w[:3], 'a ' + w, w + ' turning point', 'a ' + w + ' turning point'}


def same_value(kind, val, s):
    """Parse the answer text `s` back and compare it with the computed value."""
    try:
        if kind in K7 or kind.startswith('r2:'):
            return same_value7(kind, val, s)
        if kind == 'num':
            return num_back(s) == R(val)
        if kind == 'sci':   # scientific notation: mantissa from 1 up to 10, any of 3.08 x 10^-4 typed forms
            r_ = sci_back(s); return r_ is not None and 1 <= r_[0] < 10 and r_[0] * R(10) ** r_[1] == R(val)
        if kind == 'between':   # two consecutive whole numbers: '4 and 5', '4, 5' or '4<x<5'
            t = clean(s).replace(' ', ''); m = re.fullmatch(r'(\d+)(?:and|,)(\d+)|(\d+)<[a-z]<(\d+)', t)
            if not m: return False
            got = tuple(int(z) for z in m.groups() if z is not None)
            return got == tuple(val) or (m.group(1) is not None and got == tuple(reversed(val)))   # '5 and 4' and '5, 4' are right too; '5<x<4' is not
        if kind == 'xint':   # the x-intercept of a graph: 1, x=1 or (1, 0)
            t = clean(s).replace(' ', ''); m = re.fullmatch(r'\((.+),0\)', t)
            if m: return num_back(m.group(1)) == R(val)
            if re.match(r'^[a-zA-Z]=', t):
                if not t.startswith('x='): return False
                t = t[2:]
            return num_back(t) == R(val)
        if kind == 'pi':
            return simplify(pi_back(s) - val) == 0
        if kind.startswith('dp:') or kind.startswith('deg:'):
            r_ = dp_text(s, kind.startswith('deg:')); n_ = int(kind.split(':')[1])
            return r_ is not None and r_[1] == n_ and r_[0] == rnd(val, n_)
        if kind == 'ratio':
            m = re.fullmatch(r'(\d+)[:/](\d+)', clean(s).replace(' ', ''))
            return bool(m) and R(int(m.group(1)), int(m.group(2))) == R(val) and math.gcd(int(m.group(1)), int(m.group(2))) == 1
        if kind == 'sexpr':
            return simplify(expr_back(re.sub(r'^[A-Za-z]{1,2}\s*=\s*', '', s.strip())) - val) == 0
        if kind == 'pairdeg':
            t = clean(s).replace('°', ''); t = re.sub(r'[A-Za-z]=', '', t).strip()
            return bool(re.fullmatch(r'\d+\s*(or|,)\s*\d+', t)) and sorted(int(z) for z in re.findall(r'\d+', t)) == sorted(int(z) for z in val)
        if kind == 'text':
            return s.strip().upper() == val.upper()
        if kind == 'yesno':
            return s.strip().lower().split(',')[0].strip() in (val, val[0])
        if kind == 'expr':
            return simplify(expr_back(s) - val) == 0
        if kind == 'fact':
            g = expr_back(s, evaluate=False); return expand(g - val) == 0 and g.is_Mul
        if kind.startswith('rhs:'):
            parts = split_eq(s)
            if len(parts) == 1: return simplify(expr_back(parts[0]) - val) == 0   # the right-hand side typed without "y =" (PR 2)
            return len(parts) == 2 and parts[0] == kind[4:] and simplify(expr_back(parts[1]) - val) == 0
        if kind == 'gen':
            parts = split_eq(s)
            return len(parts) == 2 and parts[1] == '0' and expand(expr_back(parts[0]) - val) == 0
        if kind.startswith('pair:'):
            names = kind[5:]; t = clean(s).strip()
            if t.startswith('('): t = t[1:-1] if t.endswith(')') else t
            parts = [z.strip() for z in t.split(',')]
            if len(parts) != len(val): return False
            named = [re.match(r'^([a-z])\s*=\s*(.+)$', z) for z in parts]
            if all(named):
                got = {m.group(1): R(m.group(2).replace(' ', '')) for m in named}
                return got == dict(zip(names, val)) if names else False
            if any(named): return False
            return [R(z.replace(' ', '')) for z in parts] == [R(z) for z in val]
        if kind == 'set':
            got = set_back(s); want = list(val)
            return bool(got) and all(any(simplify(g - w_) == 0 for w_ in want) for g in got) and all(any(simplify(g - w_) == 0 for g in got) for w_ in want)
        if kind == 'ineq2':
            st, letters = ineq_back(s); return st == val[0] and letters == {val[1].name}
        if kind == 'cnt':
            t = clean(s).strip().lower()
            if re.fullmatch(r'(none|zero|no (real )?(solutions?|x-intercepts?))', t): return val == 0
            m = re.fullmatch(r'(\d+)( (real )?(solutions?|x-intercepts?))?', t); return bool(m) and int(m.group(1)) == val
        if kind == 'yint':
            t = clean(s).replace(' ', ''); m = re.fullmatch(r'\(0,(.+)\)', t)
            if m: return num_back(m.group(1)) == R(val)
            if re.match(r'^[a-zA-Z]=', t):
                if not t.startswith('y='): return False
                t = t[2:]
            return num_back(t) == R(val)
        if kind.startswith('var:'):
            t = clean(s).replace(' ', ''); m = re.match(r'^([a-zA-Z])=(.+)$', t)
            if m:
                if m.group(1) != kind[4:]: return False
                t = m.group(2)
            return simplify(expr_back(t) - val) == 0
        if kind == 'word':
            return s.strip().lower() in word_forms(val)
        if kind == 'stw':   # a word answer of unit 18 (Maths, extrapolation): the word or one of its forms
            return s.strip().lower() in stw_forms(val)
        if kind == 'ineq':
            t = clean(s).replace('≤', '<=').replace('≥', '>=').replace(' ', '')
            return parse_expr(t, local_dict=dict(SYMS)).as_set() == val
        if kind == 'letter':
            return re.sub(r'^(at|angle)\s*', '', s.strip(), flags=re.I).upper() == val
        if kind == 'circle':   # (h, k, r^2): the two brackets in either order, the right side as a number or as 7^2, or the expanded form: the two sides differ from the computed circle only by zero
            h_, k_, r2_ = val; parts = split_eq(s)
            if len(parts) != 2: return False
            return expand((expr_back(parts[0]) - expr_back(parts[1])) - ((x - h_) ** 2 + (y - k_) ** 2 - r2_)) == 0
        if kind == 'pt':   # a point (a, b)
            m = re.fullmatch(r'\((.+),(.+)\)', clean(s).replace(' ', ''))
            return bool(m) and num_back(m.group(1)) == R(val[0]) and num_back(m.group(2)) == R(val[1])
        if kind == 'pts2':   # two points in either order, joined by "and" or a comma
            t_ = clean(s).replace(' ', ''); pts_ = re.findall(r'\(([^(),]+),([^(),]+)\)', t_); rest_ = re.sub(r'\([^()]*\)', '', t_)
            return len(pts_) == 2 and rest_ in ('and', ',') and {(num_back(p1), num_back(p2)) for p1, p2 in pts_} == {(R(q1), R(q2)) for q1, q2 in val}
        if kind == 'asym':   # the equation of an asymptote: x=6 or y=4
            m = re.fullmatch(r'([xy])=(.+)', clean(s).replace(' ', ''))
            return bool(m) and m.group(1) == val[0] and num_back(m.group(2)) == R(val[1])
        if kind.startswith('kv:'):   # a = 2, k = 1 (or joined by "and"), in either order, every value named
            names_ = kind[3:]; got_ = {}
            for z_ in re.split(r'and|,', clean(s).replace(' ', '')):
                m = re.fullmatch(r'([a-z])=(.+)', z_)
                if not m: return False
                got_[m.group(1)] = R(m.group(2))
            return got_ == dict(zip(names_, [R(v_) for v_ in val]))
        if kind == 'pos':   # inside, on or outside a circle
            return s.strip().lower() in pos_forms(val)
        if kind.startswith('formula:'):   # a formula for the variable: with or without the left side, or any equation that gives it (xy = 60)
            parts = split_eq(s)
            if len(parts) == 1: return simplify(expr_back(parts[0]) - val) == 0
            if len(parts) != 2: return False
            sol_ = solve(Eq(expr_back(parts[0]), expr_back(parts[1])), SYMS[kind[8:]])
            return len(sol_) == 1 and simplify(sol_[0] - val) == 0
    except Exception:
        return False
    return False


_SV_CACHE = {}
_same_value_uncached = same_value
def same_value(kind, val, s):   # the same (kind, computed value, text) is parsed once, not once per deliberate fault
    key = (kind, repr(val), s)
    if key not in _SV_CACHE: _SV_CACHE[key] = _same_value_uncached(kind, val, s)
    return _SV_CACHE[key]

def surd_simplest(s):
    """True if every surd in the text has a square-free radicand and no surd is in a denominator (simplest surd form)."""
    from sympy import factorint
    for m in re.finditer(r'√(\d+)', s):
        if any(e >= 2 for e in factorint(int(m.group(1))).values()): return False
    return not re.search(r'/\(?[^/]*√', s)

def no_form_ok(kind, val, s):
    """A "no" form must differ in value, or (a surd answer) have the right value in a form that is not simplest."""
    if not same_value(kind, val, s): return True
    return kind in ('expr', 'set') and '√' in s and not surd_simplest(s)


def hash_id(s):
    h = 0x811c9dc5
    for ch in s: h ^= ord(ch); h = (h * 0x01000193) & 0xffffffff
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; out = ''
    while h: out = d[h % 36] + out; h //= 36
    return (out or '0').rjust(7, '0')
def qid(e): return 'y10-' + hash_id('y10|' + (e.get('idq') or e['q']))
version_of = lambda text: hashlib.sha256(text.encode('utf-8')).hexdigest()[:10]


# ============================================================================ card examples (computed, not typed)
_CARD_CACHE = []
def card_checks():   # the worked examples are pure sympy checks: computed once, not once per deliberate fault
    if not _CARD_CACHE: _CARD_CACHE.append(_card_checks())
    return _CARD_CACHE[0]
def _card_checks():
    """(name, ok): every number in a Summary card's worked example, recomputed with sympy."""
    r = R; out = []
    def chk(name, cond): out.append((name, bool(cond)))
    chk('card GST: 330 / 1.1 = 300 and GST = 30', r(330) / r(11, 10) == 300 and 330 - 300 == 30)
    chk('card compound: 1000 x 1.005^24 = 1127.16', half_up(1000 * r(1005, 1000) ** 24, 2) == r(112716, 100) and r(6, 100) / 12 == r(5, 1000))
    chk('card depreciation: 729 / 0.729 = 1000', r(729) / r(9, 10) ** 3 == 1000 and r(9, 10) ** 3 == r(729, 1000))
    chk('card tip: 10% on 90 gives 99', 90 * r(11, 10) == 99)
    chk('card surds: sqrt8 + sqrt18 = 5 sqrt2', simplify(sqrt(8) + sqrt(18) - 5 * sqrt(2)) == 0)
    chk('card surds: (sqrt5 + sqrt3)^2 = 8 + 2 sqrt15', expand((sqrt(5) + sqrt(3)) ** 2 - (8 + 2 * sqrt(15))) == 0)
    chk('card surds: (sqrt6 + 1)(sqrt6 - 1) = 5', expand((sqrt(6) + 1) * (sqrt(6) - 1)) == 5)
    chk('card rationalise: 10/sqrt5 = 2 sqrt5', simplify(10 / sqrt(5) - 2 * sqrt(5)) == 0)
    chk('card rationalise: 2/(sqrt3 + 1) = sqrt3 - 1', simplify(2 / (sqrt(3) + 1) - (sqrt(3) - 1)) == 0)
    chk('card inequality: 5 - 3x > 14 gives x < -3', solve_univariate_inequality(5 - 3 * x > 14, x, relational=False) == Interval.open(-oo, -3))
    chk('card factorise: 2x^2 + 7x + 3 = (2x + 1)(x + 3)', expand((2 * x + 1) * (x + 3)) == 2 * x ** 2 + 7 * x + 3 and 2 * 3 == 6 and 6 + 1 == 7)
    chk('card fractions: 1/x - 1/(x + 1) = 1/(x(x + 1))', simplify(1 / x - 1 / (x + 1) - 1 / (x * (x + 1))) == 0)
    chk('card line: gradient -2 through (1, 5): y = -2x + 7 and 2x + y - 7 = 0', expand(slope_line(-2, 1, 5) - (-2 * x + 7)) == 0 and general_form(y - (-2 * x + 7)) == 2 * x + y - 7)
    chk('card tip: gradient of 2x + y - 7 = 0 is -2', solve(Eq(2 * x + y - 7, 0), y)[0].coeff(x) == -2)
    chk('card perpendicular: -1/4 and 5/3', -1 / r(4) == r(-1, 4) and -1 / r(-3, 5) == r(5, 3))
    chk('card quad factorise: x^2 + 4x - 21 = (x + 7)(x - 3), roots -7 and 3', expand((x + 7) * (x - 3) - (x ** 2 + 4 * x - 21)) == 0 and set(solve(x ** 2 + 4 * x - 21, x)) == {-7, 3})
    chk('card quad factorise tip: x^2 = 5x has roots 0 and 5', set(solve(x ** 2 - 5 * x, x)) == {0, 5})
    chk('card quad square: x^2 + 12x - 4 = 0 gives (x + 6)^2 = 40 and x = -6 +- 2 sqrt10', expand((x + 6) ** 2 - 40 - (x ** 2 + 12 * x - 4)) == 0 and set(solve(x ** 2 + 12 * x - 4, x)) == {-6 + 2 * sqrt(10), -6 - 2 * sqrt(10)} and 36 == (12 // 2) ** 2 and 4 + 36 == 40)
    chk('card quad formula: 3x^2 + x - 1 = 0, disc 13, x = (-1 +- sqrt13)/6', 1 ** 2 - 4 * 3 * (-1) == 13 and set(solve(3 * x ** 2 + x - 1, x)) == {(-1 + sqrt(13)) / 6, (-1 - sqrt(13)) / 6})
    chk('card quad disc: 2x^2 - 4x + 5: disc = 16 - 40 = -24 and no real roots', (-4) ** 2 - 4 * 2 * 5 == -24 and not [r for r in solve(2 * x ** 2 - 4 * x + 5, x) if r.is_real])
    chk('card quad disc tip: c = -5 makes -4ac = +20a', -4 * 1 * (-5) == 20)
    h_, k_ = vertex(-2 * (x + 1) ** 2 + 5)
    chk('card quad vertex form: y = -2(x + 1)^2 + 5 has vertex (-1, 5), a maximum, axis x = -1', (h_, k_) == (-1, 5) and Poly(-2 * (x + 1) ** 2 + 5, x).coeff_monomial(x ** 2) < 0)
    chk('card quad moving: y = x^2 moved 1 left and 4 down is (x + 1)^2 - 4 with vertex (-1, -4)', vertex((x ** 2).subs(x, x + 1) - 4) == (-1, -4))
    chk('card quad sketch: x^2 - 6x + 8 = (x - 2)(x - 4), roots 2 and 4, axis x = 3, vertex (3, -1), y-intercept 8', expand((x - 2) * (x - 4) - (x ** 2 - 6 * x + 8)) == 0 and set(solve(x ** 2 - 6 * x + 8, x)) == {2, 4} and vertex(x ** 2 - 6 * x + 8) == (3, -1) and (x ** 2 - 6 * x + 8).subs(x, 0) == 8)
    ia = solve_univariate_inequality((x - 1) * (x - 6) <= 0, x, relational=False); ib = solve_univariate_inequality((x - 1) * (x - 6) > 0, x, relational=False)
    chk('card quad inequalities: (x - 1)(x - 6) <= 0 is 1 <= x <= 6; > 0 is x < 1 or x > 6', ia == Interval(1, 6) and ib == Union(Interval.open(-oo, 1), Interval.open(6, oo)))
    s = solve([Eq(2 * x + 3 * y, 12), Eq(4 * x - 3 * y, 6)], [x, y])
    chk('card elimination: 6x = 18, x = 3, y = 2', s[x] == 3 and s[y] == 2 and (2 * x + 4 * x).subs(x, 3) == 18)
    # PR 3 cards (units 6, 8, 108 and 12)
    chk('card cylinder: r = 2, h = 9: V = 36 pi, S = 8 pi + 36 pi = 44 pi', pi * 2 ** 2 * 9 == 36 * pi and 2 * pi * 2 ** 2 == 8 * pi and 2 * pi * 2 * 9 == 36 * pi and 8 * pi + 36 * pi == 44 * pi)
    chk('card cone: r = 5, h = 12: s = 13, V = 100 pi, S = 25 pi + 65 pi = 90 pi', sqrt(5 ** 2 + 12 ** 2) == 13 and R(1, 3) * 25 * 12 == 100 and pi * 5 ** 2 == 25 * pi and pi * 5 * 13 == 65 * pi and 25 * pi + 65 * pi == 90 * pi)
    chk('card sphere: r = 2: V = 32 pi / 3 and S = 16 pi', R(4, 3) * pi * 2 ** 3 == R(32, 3) * pi and 4 * pi * 2 ** 2 == 16 * pi)
    chk('card enlargement: k = 2 gives area x 4 and volume x 8', 2 ** 2 == 4 and 2 ** 3 == 8)
    chk('card polygon: regular hexagon: angle sum 720, each angle 120, each exterior angle 60', (6 - 2) * 180 == 720 and R(720, 6) == 120 and R(360, 6) == 60)
    chk('card similar: AP = 3, PB = 6, AB = 9, PQ = 4: k = 3 and BC = 12', 3 + 6 == 9 and R(9, 3) == 3 and 3 * 4 == 12)
    chk('card midpoints: YZ = 14 gives MN = 7', R(14, 2) == 7)
    chk('card exact values: sin 135 = sqrt2/2 and cos 150 = -sqrt3/2', simplify(sin(3 * pi / 4) - sqrt(2) / 2) == 0 and simplify(cos(5 * pi / 6) + sqrt(3) / 2) == 0)
    chk('card sine rule: A = 50, B = 60, a = 10: b = 11.3', rnd(10 * sin(pi / 3) / sin(5 * pi / 18), 1) == R(113, 10))
    chk('card cosine rule: a = 4, b = 6, C = 60: c^2 = 28 and c = 2 sqrt7', 16 + 36 - 2 * 4 * 6 * cos(pi / 3) == 28 and simplify(sqrt(28) - 2 * sqrt(7)) == 0)
    chk('card area: a = 10, b = 7, C = 30: area = 17.5', R(1, 2) * 10 * 7 * sin(pi / 6) == R(35, 2))
    # PR 4 cards (units 9 and 14)
    chk('card indices: 16^(-3/2): 16^(1/2) = 4, 4^3 = 64, so 1/64', R(16) ** R(1, 2) == 4 and 4 ** 3 == 64 and R(16) ** R(-3, 2) == R(1, 64))
    chk('card exponential growth: 800 falls 5% a year: t = 2 gives 800 x 0.9025 = 722', R(95, 100) ** 2 == R(9025, 10000) and R(800) * R(95, 100) ** 2 == 722 and 1 - R(5, 100) == R(95, 100))
    chk('card exponential equations: 4^x = 8 gives x = 3/2 (and 8 / 4 = 2 is not it)', simplify(expand_log(solve(Eq(4 ** x, 8), x)[0], force=True)) == R(3, 2) and R(8, 4) != R(3, 2))
    chk('card logarithm: log5 x = 2 gives x = 25', solve(Eq(log(x) / log(5), 2), x) == [25] and 5 ** 2 == 25)
    chk('card log laws: log2 20 - log2 5 = log2 4 = 2', simplify(log(20) / log(2) - log(5) / log(2) - 2) == 0 and R(20, 5) == 4)
    chk('card change of base: 2^x = 10: x = 1 / 0.3010 = 3.32', rnd(log(2) / log(10), 4) == R(3010, 10 ** 4) and rnd(log(10) / log(2), 2) == R(332, 100))
    chk('card log graphs: y = log2 (x - 5) has asymptote x = 5 and crosses the x-axis at x = 6', solve(Eq(log(x - 5) / log(2), 0), x) == [6])
    chk('card log time: 100 x 3^t = 700 gives t = log 7 / log 3 = 1.77', solve(Eq(100 * 3 ** t, 700), t)[0].equals(log(7) / log(3)) and rnd(log(7) / log(3), 2) == R(177, 100))
    # ---- PR 5 cards (units 11, 15 and 16)
    c_ = circ(x ** 2 + y ** 2 - 4 * x + 10 * y + 13)
    chk('card pr5 circle: (x - 2)^2 + (y + 5)^2 = 16 has centre (2, -5) and radius 4, and expands to x^2 + y^2 - 4x + 10y + 13 = 0', c_ == (2, -5, 16) and sqrt(c_[2]) == 4)
    chk('card pr5 hyperbola: y = 5/(x - 2) + 3 has vertical asymptote x = 2 and horizontal asymptote y = 3', solve(fraction(cancel(5 / (x - 2) + 3 - 3))[1], x) == [2] and limit(5 / (x - 2) + 3, x, oo) == 3)
    ps_ = [(s_[x], s_[y]) for s_ in solve([Eq(y, x - 2), Eq(y, 8 / x)], [x, y], dict=True)]
    chk('card pr5 line and curve: y = x - 2 and y = 8/x give x^2 - 2x = 8, (x - 4)(x + 2) = 0, points (4, 2) and (-2, -4)', expand(x ** 2 - 2 * x - 8 - (x - 4) * (x + 2)) == 0 and sorted(ps_) == [(-2, -4), (4, 2)])
    chk('card pr5 regions: (0, 0) is in y >= 3x - 2 because 0 >= -2', 0 >= 3 * 0 - 2 and 3 * 0 - 2 == -2)
    chk('card pr5 union: 0.6 + 0.3 - 0.2 = 0.7', R('0.6') + R('0.3') - R('0.2') == R('0.7'))
    chk('card pr5 conditional: 35 people, 20 like tea, 7 of them also like coffee: 7/20, 13 + 7 = 20 and 13 + 9 + 7 + 6 = 35', R(7, 20) == R('0.35') and 13 + 7 == 20 and 13 + 9 + 7 + 6 == 35)
    chk('card pr5 independent: 0.5 x 0.8 = 0.4, which is not 0.3', R('0.5') * R('0.8') == R('0.4') and R('0.4') != R('0.3'))
    chk('card pr5 replacement: 3 red and 6 blue without replacement, P(both red) = 3/9 x 2/8 = 6/72 = 1/12', R(3, 9) * R(2, 8) == R(6, 72) == R(1, 12))
    chk('card pr5 direct proportion: y = kx^2, 24 = 4k gives k = 6, y = 6x^2', solve(Eq(k * 2 ** 2, 24), k) == [6])
    chk('card pr5 inverse proportion: y = k/x with y = 14 when x = 3 gives k = 42, y = 42/x', solve(Eq(k / 3, 14), k) == [42])
    chk('card pr5 several variables: 10 = k x 6/3 gives k = 5, a = 5b/c', solve(Eq(k * 6 / 3, 10), k) == [5])
    chk('card pr5 percentage: x increases by 30%, y = kx^2: 1.3^2 = 1.69, an increase of 69%', R('1.3') ** 2 == R('1.69') and (R('1.69') - 1) * 100 == 69)
    # ---- PR 6 cards (unit 18)
    q_ = st_quart([2, 4, 5, 9, 10, 11, 15, 18, 20])
    chk('card pr6 quartiles: 2, 4, 5, 9, 10, 11, 15, 18, 20 has middle value 10, Q1 = 4.5, Q3 = 16.5 and IQR = 12', st_med([2, 4, 5, 9, 10, 11, 15, 18, 20]) == 10 and q_ == (R('4.5'), R('16.5')) and q_[1] - q_[0] == 12)
    chk('card pr6 outliers: Q1 = 12 and Q3 = 22 give IQR = 10, 1.5 x 10 = 15, an upper limit of 37 and a lower limit of -3', (lambda i_: (i_, R(3, 2) * i_, 22 + R(3, 2) * i_, 12 - R(3, 2) * i_))(R(22 - 12)) == (10, 15, 37, -3))
    chk('card pr6 standard deviation: 1, 3, 8 has mean 4, squares 9, 1, 16 and sigma = sqrt(26/3) = 2.9 to 1 decimal place', R(1 + 3 + 8, 3) == 4 and [(z - 4) ** 2 for z in (1, 3, 8)] == [9, 1, 16] and st_sigma([1, 3, 8]) == sqrt(R(26, 3)) and rnd(st_sigma([1, 3, 8]), 1) == R('2.9'))
    chk('card pr6 line of best fit: y = 5x + 5 gives y = 35 at x = 6 (inside 2 to 10) and y = 80 at x = 15 (outside 2 to 10)', 5 * 6 + 5 == 35 and 2 <= 6 <= 10 and 5 * 15 + 5 == 80 and not 2 <= 15 <= 10)
    out += pr7a_card_checks()
    out += pr7b_card_checks()
    return out


# ============================================================================ PR 5 figure checks
def pr5_figure_checks(rows, pairs):
    """The 11 figures of units 11, 15 and 16, each checked against the numbers of its own question or answer."""
    out = []
    fq = [(e, kv) for e, kv in pairs if e['unit'] in PR5_UNITS and 'fig' in e]
    types = Counter(e['fig']['t'] for e, _ in fq)
    out.append(('PR 5 figures: exactly 11 questions of units 11, 15 and 16 have a figure (5 grids, a two-way table, 2 trees, 2 Venn diagrams, a line graph), and every one has need "R"', len(fq) == 11 and types == Counter({'grid': 5, 'twoway': 1, 'tree': 2, 'venn': 2, 'line': 1}) and all(e['fig']['need'] == 'R' for e, _ in fq)))
    q_ = lambda s_: next(((e, kv) for e, kv in fq if e['q'].startswith(s_)), None)
    def grid_ok(s_, test):
        r_ = q_(s_)
        try: return bool(r_) and r_[0]['fig']['t'] == 'grid' and r_[0]['fig'].get('read') is True and test(r_[0]['fig'], r_[1][1], r_[0])
        except Exception: return False
    # question 9: y = a/x, a is the answer (the curve through (1, 3) and (3, 1))
    out.append(('PR 5 figure 9: one unlabelled hyperbola y = a/x with a = the answer, "Use the graph" in the text, through (1, 3) and (3, 1)',
                grid_ok('The graph shows y = a/x. Use', lambda f, v_, e: f['curves'] == [{'fn': 'hyp', 'a': v_, 'h': 0, 'k': 0}] and 'Use the graph' in e['q'] and v_ / 1 == 3 and v_ / 3 == 1 and f['x'][0] < -3 and f['x'][1] > 3)))
    # question 32: y = a/x + k with the dashed asymptote y = k
    out.append(('PR 5 figure 32: one unlabelled hyperbola y = a/x + k, (a, k) = the answer, the dashed line y = k, through (1, 3), (2, 2) and (-2, 0)',
                grid_ok('The graph shows y = a/x + k.', lambda f, v_, e: 'Use the graph' in e['q'] and f['curves'] == [{'fn': 'hyp', 'a': v_[0], 'h': 0, 'k': v_[1]}] and f['lines'] == [{'eq': 'y=%d' % v_[1], 'dash': True}] and v_[0] / 1 + v_[1] == 3 and v_[0] / 2 + v_[1] == 2 and v_[0] / -2 + v_[1] == 0)))
    # question 12: the circle drawn on a diameter PQ, no dots on P and Q, the centre and radius of the answer
    def circ12(f, v_, e):
        P_ = {d['n']: d for d in f['pts']}; A_, B_ = P_['P']['at'], P_['Q']['at']
        return (f['circle'] == {'diam': ['P', 'Q']} and all(d['dot'] is False for d in f['pts']) and (R(A_[0] + B_[0], 2), R(A_[1] + B_[1], 2), R((A_[0] - B_[0]) ** 2 + (A_[1] - B_[1]) ** 2, 4)) == tuple(v_)
                and f['x'][0] < v_[0] - 3 < v_[0] + 3 < f['x'][1] and f['y'][0] < v_[1] - 3 < v_[1] + 3 < f['y'][1])
    out.append(('PR 5 figure 12: the circle on the diameter PQ has the centre and radius of the answer, no dots, inside the window', grid_ok('The graph shows a circle.', circ12)))
    # question 20: below the dashed line y = x + 1 (strict)
    out.append(('PR 5 figure 20: shaded below the dashed line y = x + 1 (the line of the question), the line dashed',
                grid_ok('The line in the graph is y = x + 1.', lambda f, v_, e: f['shade'] == [{'eq': 'y=x+1', 'side': 'below'}] and f['lines'] == [{'eq': 'y=x+1', 'dash': True}] and 'y = x + 1' in e['q'])))
    # question 27: above y = x and below x + y = 4, both lines solid
    out.append(('PR 5 figure 27: shaded above y = x and below x + y = 4 (the lines of the question), both lines solid',
                grid_ok('The lines in the graph are y = x and x + y = 4.', lambda f, v_, e: f['shade'] == [{'eq': 'y=x', 'side': 'above'}, {'eq': 'y=-x+4', 'side': 'below'}] and f['lines'] == [{'eq': 'y=x'}, {'eq': 'y=-x+4'}]
                          and 'y = x and x + y = 4' in e['q'] and simplify(expr_back('-x+4') - (4 - x)) == 0)))
    # question 38: the two-way table adds up and the answer is read from it
    r_ = q_('The two-way table')
    out.append(('PR 5 figure 38: the two-way table adds up (rows and columns) and is the table of the answer 9/35',
                bool(r_) and (lambda c_: all(c_[i][0] + c_[i][1] == c_[i][2] for i in range(3)) and all(c_[0][j] + c_[1][j] == c_[2][j] for j in range(3)) and R(c_[1][0], c_[1][2]) == r_[1][1] and c_[2][2] == 80)(r_[0]['fig']['cells'])))
    # questions 42 and 50: the tree branches add up to 1 (a "?" is solvable)
    def tree_ok(br):
        L = [Rational(b['l']) if b['l'] != '?' else None for b in br]
        if None in L: L = [1 - sum(l_ for l_ in L if l_ is not None) if l_ is None else l_ for l_ in L]
        return sum(L) == 1 and all(not b.get('br') or tree_ok(b['br']) for b in br)
    out.append(('PR 5 figures 42 and 50: every pair of branches adds up to 1 (the "?" of question 50 is solvable and equals the answer 3/7)',
                all(bool(q_(s_)) and tree_ok(q_(s_)[0]['fig']['br']) for s_ in ('The tree diagram shows two spins', 'A bag has 5 red and 3 green')) and Rational(1) - Rational(q_('A bag has 5 red and 3 green')[0]['fig']['br'][0]['br'][0]['l']) == q_('A bag has 5 red and 3 green')[1][1]
                and Rational(q_('The tree diagram shows two spins')[0]['fig']['br'][0]['l']) * Rational(q_('The tree diagram shows two spins')[0]['fig']['br'][0]['br'][0]['l']) == q_('The tree diagram shows two spins')[1][1]))
    # questions 44 and 59: the Venn regions add up to the total
    def venn_ok(s_, tot):
        r2 = q_(s_)
        return bool(r2) and sum(r2[0]['fig']['n'].values()) == r2[0]['fig']['total'] == tot
    out.append(('PR 5 figures 44 and 59: the Venn regions add up to the total (50 and 60) and the answer is read from them (12/30 and 10/21)',
                venn_ok('The Venn diagram shows how many of 50', 50) and venn_ok('The Venn diagram shows the sports of 60', 60)
                and R(q_('The Venn diagram shows how many of 50')[0]['fig']['n']['ab'], q_('The Venn diagram shows how many of 50')[0]['fig']['n']['ab'] + q_('The Venn diagram shows how many of 50')[0]['fig']['n']['b']) == q_('The Venn diagram shows how many of 50')[1][1]
                and (lambda n_: R(n_['ac'] + n_['bc'], n_['c'] + n_['ac'] + n_['bc'] + n_['abc']))(q_('The Venn diagram shows the sports of 60')[0]['fig']['n']) == q_('The Venn diagram shows the sports of 60')[1][1]))
    # question 80: the line of y against x^2 through (0, 0) and (5, 15), gradient = k of the answer
    r_ = q_('The graph shows y against x')
    out.append(('PR 5 figure 80: the line graph of y against x² goes through (0, 0) and (5, 15), its gradient is the k of the answer y = kx²',
                bool(r_) and (lambda f: f['series'] == [{'pts': [[0, 0], [5, 15]]}] and f['x']['title'] == 'x²' and f['y']['title'] == 'y' and R(15, 5) * x ** 2 == r_[1][1])(r_[0]['fig'])))
    return out


# ============================================================================ PR 6 figure checks
PR6_BOX = 'PR 6 figures 4, 5, 13 and 26: every box plot has its five values in order on grid lines, whiskers inside the 1.5 x IQR limits, and each is the plot of its question and answer'
PR6_SCAT = 'PR 6 figures 9 and 23: every scatter point and both ends of the line of best fit are on grid crossings; the points are the 10 days and 9 students of the question; the line of figure 23 is the answer'
def pr6_figure_checks(rows, pairs):
    """The 11 figures of unit 18 (4 box plots, 2 scatter plots, a stem-and-leaf plot, 2 frequency tables, a dot plot, a line graph), each checked against its own question and answer."""
    out = []
    fq = [(e, kv) for e, kv in pairs if e['unit'] in PR6_UNITS and 'fig' in e]
    types = Counter(e['fig']['t'] for e, _ in fq)
    out.append(('PR 6 figures: exactly 11 questions of unit 18 have a figure (4 box plots, 2 scatter plots, a stem-and-leaf plot, 2 frequency tables, a dot plot, a line graph), and every one has need "R"',
                len(fq) == 11 and types == Counter({'box': 4, 'scatter': 2, 'stemleaf': 1, 'freqtable': 2, 'dotplot': 1, 'line': 1}) and all(e['fig']['need'] == 'R' for e, _ in fq)))
    q_ = lambda s_: next(((e, kv) for e, kv in fq if e['q'].startswith(s_)), None)
    def on_grid(v_, lo_, st_): return R(str(v_)) - R(str(lo_)) >= 0 and (R(str(v_)) - R(str(lo_))) % R(str(st_)) == 0
    def box_ok(f):
        if not (f['to'] > f['from'] and f['step'] > 0 and (R(str(f['to'])) - R(str(f['from']))) % R(str(f['step'])) == 0 and isinstance(f['every'], int) and f['every'] >= 1 and f['title']): return False
        for p_ in f['plots']:
            v_ = p_['v']; o_ = p_.get('out', [])
            if len(v_) != 5 or v_ != sorted(v_) or len(set(v_)) != 5: return False
            i_ = R(str(v_[3])) - R(str(v_[1])); lo_, hi_ = R(str(v_[1])) - R(3, 2) * i_, R(str(v_[3])) + R(3, 2) * i_
            if not (v_[0] >= lo_ and v_[4] <= hi_ and all(z < lo_ or z > hi_ for z in o_)): return False   # the whiskers reach inside the limits, a dot is outside them
            if not all(on_grid(z, f['from'], f['step']) and f['from'] <= z <= f['to'] for z in list(v_) + list(o_)): return False
        return True
    def box_sel(s_, test):
        r_ = q_(s_)
        try: return bool(r_) and r_[0]['fig']['t'] == 'box' and box_ok(r_[0]['fig']) and test(r_[0]['fig'], r_[1][1], r_[0])
        except Exception: return False
    ok4 = box_sel('The box plot shows the ages', lambda f, v_, e: len(f['plots']) == 1 and f['plots'][0]['v'][2] == v_ and not f['plots'][0].get('out') and 'ages' in e['q'] and 'age' in f['title'].lower())
    ok5 = box_sel('The box plot shows the marks', lambda f, v_, e: len(f['plots']) == 1 and f['plots'][0]['out'] == [25] and max(f['plots'][0]['v']) - min(f['plots'][0]['v'] + f['plots'][0]['out']) == v_ and f['plots'][0]['v'][4] - f['plots'][0]['v'][0] != v_ and 'outlier' in e['q'])
    ok13 = box_sel('The box plots show', lambda f, v_, e: [p_.get('l') for p_ in f['plots']] == ['Class A', 'Class B'] and 'Class A' in e['q'] and 'Class B' in e['q'] and not any(p_.get('out') for p_ in f['plots']) and (f['plots'][1]['v'][3] - f['plots'][1]['v'][1]) - (f['plots'][0]['v'][3] - f['plots'][0]['v'][1]) == v_)
    ok26 = box_sel('The box plot shows the masses', lambda f, v_, e: len(f['plots']) == 1 and f['plots'][0]['v'][1] == 130 and '130 g' in e['q'] and '80 apples' in e['q'] and R(3, 4) * 80 == v_)
    out.append((PR6_BOX, ok4 and ok5 and ok13 and ok26))
    def scat_ok(f, n_):
        xa, ya = f['x'], f['y']
        if not (xa['step'] > 0 and ya['step'] > 0 and len(f['pts']) == n_ and len(set(map(tuple, f['pts']))) == n_): return False
        cross = lambda p_: on_grid(p_[0], xa['from'], xa['step']) and on_grid(p_[1], ya['from'], ya['step']) and xa['from'] <= p_[0] <= xa['to'] and ya['from'] <= p_[1] <= ya['to']
        return all(cross(p_) for p_ in f['pts']) and all(cross(p_) for p_ in f.get('fit', []))
    r9 = q_('The scatter plot shows the temperature'); r23 = q_('The scatter plot shows the hours of study')
    def ok9_():
        f = r9[0]['fig']; return f['t'] == 'scatter' and 'fit' not in f and scat_ok(f, 10) and '10 days' in r9[0]['q'] and 'temperature' in f['x']['title'].lower()
    def ok23_():
        f = r23[0]['fig']; fit = f['fit']; v_ = r23[1][1]
        return (f['t'] == 'scatter' and scat_ok(f, 9) and '9 students' in r23[0]['q'] and len(fit) == 2 and fit[0][0] != fit[1][0] and all(simplify(v_.subs(x, p_[0]) - p_[1]) == 0 for p_ in fit) and v_.subs(x, 4) == 60 and v_.subs(x, 0) == 40
                and all(abs(v_.subs(x, p_[0]) - p_[1]) <= 10 for p_ in f['pts']))   # the line is the answer, and it fits the data (every point within 10 marks)
    out.append((PR6_SCAT, bool(r9) and bool(r23) and ok9_() and ok23_()))
    r_ = q_('The stem-and-leaf plot'); f_ = r_[0]['fig'] if r_ else {}
    out.append(('PR 6 figure 11: the stem-and-leaf plot has the 13 values of the question, stems and leaves in order, a key "2 | 1 = 21", and it is the data of the answer 15.5',
                bool(r_) and f_['key'] == '2 | 1 = 21' and [s_ for s_, _ in f_['rows']] == ['2', '3', '4', '5'] and all(l_.split() == sorted(l_.split()) and all(z.isdigit() and len(z) == 1 for z in l_.split()) for _, l_ in f_['rows'])
                and sum(len(l_.split()) for _, l_ in f_['rows']) == 13 and '13 values' in r_[0]['q'] and (lambda v_: st_quart(v_)[1] - st_quart(v_)[0])([int(s_) * 10 + int(z) for s_, l_ in f_['rows'] for z in l_.split()]) == r_[1][1]))
    r_ = q_('The table shows the number of goals'); r2_ = q_('The table shows the ratings')
    out.append(('PR 6 figures 12 and 17: the frequency tables add up to the 20 games and 10 people of the questions, with the values in order',
                bool(r_) and bool(r2_) and sum(f_ for _, f_ in r_[0]['fig']['rows']) == 20 and '20 games' in r_[0]['q'] and sum(f_ for _, f_ in r2_[0]['fig']['rows']) == 10 and '10 people' in r2_[0]['q']
                and all([v_ for v_, _ in z[0]['fig']['rows']] == sorted(v_ for v_, _ in z[0]['fig']['rows']) and len(z[0]['fig']['head']) == 2 for z in (r_, r2_))))
    r_ = q_('The dot plot shows')
    out.append(('PR 6 figure 16: the dot plot has whole-number marks on its ticks (inside the axis) and the shape of the answer (mean below median, the tail on the left)',
                bool(r_) and (lambda f: f['t'] == 'dotplot' and f['step'] == 1 and all(on_grid(int(k_), f['from'], f['step']) and f['from'] <= int(k_) <= f['to'] and v_ >= 1 for k_, v_ in f['counts'].items()) and 'marks' in r_[0]['q'] and 'mark' in f['title'].lower())(r_[0]['fig'])
                and r_[1][1] == 'negatively skewed'))
    r_ = q_('The graph shows the sales')
    out.append(('PR 6 figure 21: the line graph has the 8 quarters of the question (x = 1 to 8), every value on a grid line, and the first-quarter values 40 and 50 the answer 25 is read from',
                bool(r_) and (lambda f, p_: f['t'] == 'line' and len(f['series']) == 1 and [z[0] for z in p_] == list(range(1, 9)) and all(on_grid(z[1], f['y']['from'], f['y']['step']) and f['y']['from'] <= z[1] <= f['y']['to'] for z in p_)
                              and f['x']['from'] == 0 and f['x']['to'] == 8 and '8 quarters' in r_[0]['q'] and (p_[4][1] - p_[0][1]) * R(100, p_[0][1]) == r_[1][1])(r_[0]['fig'], r_[0]['fig']['series'][0]['pts'])))
    return out

# ============================================================================ build
# ============================================================================ PR 7a (y10-functions): units 17, 19 and 20
# 99 questions and 12 cards. Every answer below is computed from the numbers in the question (or in its figure); the stored answer is never copied.
from sympy import Complement, Reals as _Reals
from sympy.calculus.util import function_range
PR7A_UNITS = (17, 19, 20)   # PR 7a (y10-functions): 99 questions (33 + 33 + 33), 12 cards; 4 multiple-choice questions (7 C, 18 B in unit 17, 35 D in unit 19, 73 C in unit 20), 7 figures, one word question (34)
_R7 = None
def _row7(prefix):
    global _R7
    if _R7 is None: _R7 = [json.loads(l) for l in BANK_JSONL.strip().split('\n')]
    r_ = [e for e in _R7 if e['unit'] in PR7A_UNITS and e['q'].startswith(prefix)]
    assert len(r_) == 1, prefix
    return r_[0]

def _poly_fig(prefix):   # the polynomial a(x - z1)(x - z2)... drawn in the figure of a question
    f_ = _row7(prefix)['fig']['curves'][0]
    out_ = R(str(f_['a']))
    for z_ in f_['z']: out_ = out_ * (x - z_)
    return expand(out_)

def _ineq_set(e_, rel):   # the solution set of e_ rel 0 as a set of numbers
    return solve_univariate_inequality(rel(e_, 0), x, relational=False)

def deg_sols(e_):   # every whole degree from 0 to 360 where the expression e_(x) (x in radians) is 0, found numerically and confirmed exactly
    out_ = set()
    for d_ in range(0, 361):
        v_ = e_.subs(x, d_ * pi / 180)
        try: f_ = complex(v_.evalf())
        except Exception: continue
        if abs(f_) < 1e-9:
            assert simplify(v_) == 0, d_
            out_.add(R(d_))
    return out_

def _c7a_mc7():
    ops_ = _row7('Which expression is a polynomial?')['mc']
    def poly_ok(o_): return expr7(o_).is_polynomial(x)
    ok_ = [o_ for o_ in ops_ if poly_ok(o_)]; assert len(ok_) == 1
    return ok_[0]

def _c7a_mc18():
    ops_ = _row7('What does the graph of y = (x \u2212 3)\u00b2(x + 1) do at x = 3?')['mc']
    f_ = (x - 3) ** 2 * (x + 1); e_ = R(1, 1000)
    touch_ = f_.subs(x, 3) == 0 and (f_.subs(x, 3 - e_) > 0) == (f_.subs(x, 3 + e_) > 0)   # y has the same sign on both sides of x = 3
    cross_ = f_.subs(x, 3) == 0 and not touch_
    want_ = 'touches' if touch_ else 'crosses'
    ok_ = [o_ for o_ in ops_ if want_ in o_ and 'x-axis' in o_ and ('not' in o_) == touch_]; assert len(ok_) == 1
    return ok_[0]

def _c7a_mc35():
    ops_ = _row7('Which value is negative?')['mc']; neg_ = []
    for o_ in ops_:
        m_ = re.fullmatch(r'(sin|cos|tan) (\d+)\u00b0', o_); fn_ = {'sin': sin, 'cos': cos, 'tan': tan}[m_.group(1)]
        if fn_(int(m_.group(2)) * pi / 180).evalf() < 0: neg_.append(o_)
    assert len(neg_) == 1
    return neg_[0]

def _c7a_mc73():
    ops_ = _row7('Which equation is not a function?')['mc']; bad_ = []
    for o_ in ops_:
        l_, r_ = [expr7(z_) for z_ in re.split(r'\s=\s', o_)]
        ys_ = [v_ for v_ in solve(Eq(l_, r_).subs(x, 2), y) if v_.is_real]   # the real y-values for one x-value
        if len(ys_) != 1: bad_.append(o_)
    assert len(bad_) == 1
    return bad_[0]

def _c7a_57():
    c_ = _row7('The graph shows y = a sin x + c.')['fig']['curves'][0]
    vs_ = [R(str(c_['a'])) * sin(d_ * pi / 180) + R(str(c_.get('c', 0))) for d_ in range(0, 361)]
    mx_, mn_ = max(vs_), min(vs_)
    return [(mx_ - mn_) / 2, (mx_ + mn_) / 2]   # a, then c

def _c7a_55():
    ds_ = sorted(deg_sols(5 + 2 * sin(x) - 4))   # 5 + 2 sin(30t) = 4: the angles 30t from 0 to 360
    return ds_[0] / 30

def _c7a_53():
    r_ = rnd(acos(R(35, 100)) * 180 / pi, 0)   # cos x = 0.35 to the nearest degree: the calculator angle, and 360 - it in the fourth quadrant
    return {r_, rnd(360 - acos(R(35, 100)) * 180 / pi, 0)}

def _c7a_64():
    s_ = R(5, 13); c_ = -sqrt(1 - s_ ** 2)   # second quadrant: cosine is negative
    return s_ / c_

def _c7a_89():
    return function_range(x * (20 - x), x, Interval.open(0, 20))   # width x between 0 and 20 (perimeter 40)

def _c7a_80():
    dom_ = solve_univariate_inequality(36 - x ** 2 >= 0, x, relational=False)
    return function_range(sqrt(36 - x ** 2), x, dom_)

def _c7a_95():
    return Intersection(solve_univariate_inequality(6 - x >= 0, x, relational=False), solve_univariate_inequality(x + 1 >= 0, x, relational=False))

def _c7a_92():
    t_ = solve(Eq(80 * R(1, 2) ** t, 5), t)[0]
    return simplify(expand_log(t_, force=True))

def _c7a_28():
    return [r_ for r_ in solve(x ** 3 - 2 * x ** 2 - 5 * x + 10, x)]

def _c7a_24():
    return Intersection(_ineq_set(R(1, 10) * x * (x - 4) * (x - 9), Lt), Interval(0, 9))

def _c7a_86():
    fx_ = expr_back(_row7('Use the graph of y = f(x) to find the range')['fig']['curves'][0]['eq'].split('=')[1])
    return function_range(fx_, x, _Reals)

def _c7a_23():
    n_ = Symbol('n')
    return [r_ for r_ in solve((n_ - 1) * n_ * (n_ + 1) - 24 * n_, n_) if r_ > 0][0]

def _c7a_97():
    xv_ = solve(x + 1 - 5, x)[0]   # f(x + 1) = x^2 + 3x, so f(5) comes from x = 4
    return (x ** 2 + 3 * x).subs(x, xv_)

def _c7a_66():
    return list(solveset(2 * cos(x) + 1, x, Interval(0, 2 * pi)))

from sympy import solveset
COMPUTE_7A = [
    # ---- unit 17 (Polynomials)
    ('num', lambda: Poly(7 - 2 * x ** 3 + 5 * x, x).degree()),
    ('num', lambda: Poly(4 * x ** 2 - 9 * x ** 5 + x, x).LC()),
    ('num', lambda: expand((x - 3) * (x ** 2 + 4)).subs(x, 0)),
    ('numx', lambda: (x ** 3 - 4 * x + 7).subs(x, -2)),
    ('expr', lambda: (2 * x ** 3 - x ** 2 + 4) + (x ** 3 + 5 * x ** 2 - x)),
    ('expr', lambda: (x ** 4 + 3 * x ** 2 - 5) - (x ** 4 - 2 * x ** 2 + x)),
    ('mc', _c7a_mc7),
    ('set', lambda: solve((x - 4) * (x + 1) * (x + 6), x)),
    ('num', lambda: Poly(x ** 3, x).degree() + Poly(x ** 4, x).degree()),
    ('yint', lambda: ((x - 2) * (x + 3) * (x + 5)).subs(x, 0)),
    ('expr', lambda: expand((x + 2) * (x ** 2 - 3 * x + 4))),
    ('numx', lambda: solve((x ** 3 - 2 * x ** 2 + a * x + 6).subs(x, 3), a)[0]),
    ('expr', lambda: expand(2 * (x ** 3 + 4 * x - 1) - 3 * (x ** 2 - 2 * x + 5))),
    ('factfull', lambda: x * (x - 3) * (x + 3)),
    ('factfull', lambda: x * (x + 5) * (x - 3)),
    ('set', lambda: solve(x ** 3 - 6 * x ** 2 + 8 * x, x)),
    ('ineqn', lambda: (_ineq_set(_poly_fig('Use the graph of y = x\u00b3 \u2212 4x'), Gt), x)),
    ('mc', _c7a_mc18),
    ('num', lambda: Poly(expand((x ** 2 + 3 * x - 2) * (2 * x ** 2 - x + 5)), x).coeff_monomial(x ** 2)),
    ('expr', lambda: expand((x ** 3 - 2) * (x ** 3 + 5))),
    ('rhs:V', lambda: expand((20 - 2 * x) * (12 - 2 * x) * x)),
    ('numx', lambda: solve(Eq(a * (0 + 2) * (0 - 1) * (0 - 3), 3), a)[0]),
    ('num', _c7a_23),
    ('ineqn', lambda: (_c7a_24(), x)),
    ('factfull:y', lambda: (x - 2) ** 2 * (x + 5)),
    ('kv:ab', lambda: [solve([1 + a + b - 2, 8 + 4 * a + b - 18], [a, b])[a], solve([1 + a + b - 2, 8 + 4 * a + b - 18], [a, b])[b]]),
    ('expr', lambda: cancel((x ** 3 + 3 * x ** 2 - 10 * x) / (x * (x - 2)))),
    ('set', _c7a_28),
    ('kv:ab', lambda: [solve([(x ** 3 + a * x ** 2 + b * x + 8).subs(x, -1), (x ** 3 + a * x ** 2 + b * x + 8).subs(x, 2)], [a, b])[a], solve([(x ** 3 + a * x ** 2 + b * x + 8).subs(x, -1), (x ** 3 + a * x ** 2 + b * x + 8).subs(x, 2)], [a, b])[b]]),
    ('ineqn', lambda: (_ineq_set((x - 1) ** 2 * (x + 3), Gt), x)),
    ('cnt', lambda: len({r_ for r_ in solve(x ** 3 * (x - 2) ** 2 * (x ** 2 + 4), x) if r_.is_real})),
    ('rhs:y', lambda: expand((x + 2) ** 3 - 3)),
    ('numx', lambda: (lambda a_: a_ * (4 + 1) ** 2 * (4 - 2))(solve(Eq(a * (0 + 1) ** 2 * (0 - 2), -1), a)[0])),
    # ---- unit 19 (Trigonometric functions)
    ('quad', lambda: ['first', 'second', 'third', 'fourth'][250 // 90]),
    ('mc', _c7a_mc35),
    ('deg:0', lambda: R(360 - 325)),
    ('num', lambda: sin(270 * pi / 180)),
    ('num', lambda: tan(225 * pi / 180)),
    ('num', lambda: sin(210 * pi / 180)),
    ('expr', lambda: cos(330 * pi / 180)),
    ('sgnsin', lambda: (-1 if sin(200 * pi / 180).evalf() < 0 else 1, 200 - 180)),
    ('ptx', lambda: (cos(120 * pi / 180), sin(120 * pi / 180))),
    ('numx', lambda: max(5 * sin(d_ * pi / 180) for d_ in range(0, 361))),
    ('expr', lambda: tan(300 * pi / 180)),
    ('expr', lambda: cos(-45 * pi / 180)),
    ('expr', lambda: sin(420 * pi / 180)),
    ('degset', lambda: deg_sols(cos(x) - R(1, 2))),
    ('degset', lambda: deg_sols(tan(x) + 1)),
    ('degset', lambda: deg_sols(sin(x) + sqrt(3) / 2)),
    ('degset', lambda: deg_sols(cos(x) - R(-5, 10))),
    ('pirad', lambda: 150 * pi / 180),
    ('deg:0', lambda: R(7) * 180 / 4),
    ('degset', _c7a_53),
    ('numx', lambda: 12 - 10 * cos(120 * pi / 180)),
    ('numx', _c7a_55),
    ('degset', lambda: deg_sols(12 - 10 * cos(x) - 7)),
    ('kv:ac', _c7a_57),
    ('num', lambda: -R('0.574')),
    ('pi', lambda: (pi / 3) / (2 * pi) * 2 * pi * 6),
    ('numx', lambda: -sqrt(1 - R(6, 10) ** 2)),
    ('degset', lambda: deg_sols(4 * cos(x) ** 2 - 3)),
    ('degset', lambda: deg_sols(2 * sin(x) ** 2 - sin(x) - 1)),
    ('degset', lambda: deg_sols(sin(x) - sqrt(3) * cos(x))),
    ('numx', _c7a_64),
    ('cnt', lambda: len(deg_sols(sin(2 * x) - R(1, 2)))),
    ('radset', _c7a_66),
    # ---- unit 20 (Functions)
    ('numx', lambda: (3 * x ** 2 - 4).subs(x, -2)),
    ('numx', lambda: solve(5 - 2 * x + 7, x)[0]),
    ('ineqn', lambda: (solve_univariate_inequality(x - 6 >= 0, x, relational=False), x)),
    ('numx', lambda: solve(x + 5, x)[0]),
    ('ineqn', lambda: (function_range(x ** 2 + 3, x, _Reals), y)),
    ('ineqn', lambda: (solve_univariate_inequality(x - 2 > 0, x, relational=False), x)),
    ('mc', _c7a_mc73),
    ('numx', lambda: R(2) ** (-3)),
    ('ptx', lambda: (3, 5 + 2)),
    ('ptx', lambda: (-2, -6)),
    ('expr', lambda: expand((x ** 2 - 4 * x).subs(x, a + 1))),
    ('set', lambda: solve(x ** 2 - 6 * x - 16, x)),
    ('ineqn', lambda: (solve_univariate_inequality(25 - x ** 2 >= 0, x, relational=False), x)),
    ('ineqn', lambda: (_c7a_80(), y)),
    ('ineqn', lambda: (function_range(5 - 2 * (x - 1) ** 2, x, _Reals), y)),
    ('ineqn', lambda: (function_range(3 ** x - 4, x, _Reals), y)),
    ('ptx', lambda: (4 - 3, -1)),
    ('r2:y', lambda: sqrt(-x)),
    ('r2:y', lambda: -(2 ** x + 5)),
    ('ineqn', lambda: (_c7a_86(), y)),
    ('numx', lambda: solve(4 + R(5, 2) * Symbol('d') - 29, Symbol('d'))[0]),
    ('ineqn', lambda: (solve_univariate_inequality(20 * t - 5 * t ** 2 >= 0, t, relational=False), t)),
    ('ineqn', lambda: (_c7a_89(), Symbol('A'))),
    ('numx', lambda: solve(R(18, 10) * c + 32 - c, c)[0]),
    ('kv:ab', lambda: [solve([a + b - 5, 4 * a + b - 14], [a, b])[a], solve([a + b - 5, 4 * a + b - 14], [a, b])[b]]),
    ('numx', _c7a_92),
    ('expr', lambda: expand((x + 3) ** 2 - (x - 3) ** 2)),
    ('ineqn', lambda: (solve_univariate_inequality(x ** 2 - 9 >= 0, x, relational=False), x)),
    ('ineqn', lambda: (_c7a_95(), x)),
    ('ineqn', lambda: (function_range(1 / (x ** 2 + 2), x, _Reals), y)),
    ('numx', _c7a_97),
    ('rhs:y', lambda: expand((x ** 2 - 2 * x).subs(x, x - 1) + 3)),
    ('ineqn', lambda: (function_range(x ** 2 - 4 * x + 1, x, Interval(0, 5)), y)),
]
COMPUTE.extend(COMPUTE_7A)

# ---- the parsers of the PR 7a answer kinds
def sup_norm(s): return s.replace('<sup>', '^(').replace('</sup>', ')')

def expr7(s):
    """An expression typed in a PR 7a answer: <sup>x</sup> and ^ powers, √(…) and √-x."""
    t = sup_norm(clean(s)).replace('\u00d7', '*').replace('\u00f7', '/').replace('\u221a(', 'sqrt(')
    t = re.sub(r'\u221a(-?\w+)', r'sqrt(\1)', t)
    return expr_back(t)

def numx_back(s):
    t = clean(s).replace(' ', '')
    t = re.sub(r'^(?:tan\u03b8|[A-Za-z]+(?:\([^)]*\))?)=', '', t)   # y=, h=, t=, V=, f(-2)=, P(-2)=, g(-3)=, tan θ=
    return num_back(t)

def ff_factors(e_):
    if e_.is_Mul:
        for a_ in e_.args: yield from ff_factors(a_)
    elif e_.is_Pow and e_.exp.is_Integer and e_.exp > 0:
        for _ in range(int(e_.exp)): yield from ff_factors(e_.base)
    else: yield e_

def ineqn_back(s):
    """An answer with inequalities as (a set of numbers, the set of letters used). 'or' joins; with x≠1 (or "except x=1"), a comma and 'and' overlap, otherwise only 'and' does. f(x) is y."""
    t = clean(s).replace('\u2264', '<=').replace('\u2265', '>=').replace('f(x)', 'y')
    t = re.sub(r'\s+except\s+x=', ' and x\u2260', t)
    ne_ = '\u2260' in t; total = None; letters = set()
    for part in re.split(r'\s+or\s+' if ne_ else r'\s+or\s+|\s*,\s*', t):
        if not part.strip(): continue
        cur = None
        for atom in re.split(r'\s+and\s+|\s*,\s*' if ne_ else r'\s+and\s+', part):
            atom = atom.replace(' ', '')
            if '\u2260' in atom:
                l_, v_ = atom.split('\u2260'); letters.add(expr_back(l_)); st = Complement(_Reals, FiniteSet(expr_back(v_)))
            else:
                tok = re.split(r'(<=|>=|<|>)', atom); assert len(tok) in (3, 5), atom
                st = None
                for i in range(0, len(tok) - 2, 2):
                    rel = OPS[tok[i + 1]](expr_back(tok[i]), expr_back(tok[i + 2]))
                    fs = rel.free_symbols; assert len(fs) == 1, atom
                    letters |= fs; one = rel.as_set(); st = one if st is None else Intersection(st, one)
            cur = st if cur is None else Intersection(cur, st)
        total = cur if total is None else Union(total, cur)
    return total, {l_.name for l_ in letters}

def same_sets(a_, b_):
    return simplify(a_ ^ b_) == S.EmptySet or (a_ == b_)

def deg_back(s):
    out_ = set()
    for z_ in [z_ for z_ in re.split(r'\s+or\s+|\s+and\s+|\s*,\s*', clean(s).strip()) if z_.strip()]:
        out_.add(R(re.sub(r'^[a-zA-Z]\s*=\s*', '', z_.strip()).replace('\u00b0', '').replace(' ', '')))
    return out_

def quad_forms(w):
    n_ = ['first', 'second', 'third', 'fourth'].index(w) + 1
    return {w, str(n_), {1: '1st', 2: '2nd', 3: '3rd', 4: '4th'}[n_], w + ' quadrant', 'q%d' % n_, 'quadrant %d' % n_, 'i' * n_ if n_ < 4 else 'iv'}

def same_value7(kind, val, s):
    if kind in K7B: return same_value7b(kind, val, s)   # PR 7b
    if kind == 'numx': return numx_back(s) == R(val)
    if kind.startswith('factfull'):
        t_ = clean(s).strip()
        if kind == 'factfull:y': t_ = re.sub(r'^y\s*=\s*', '', t_)
        t_ = sup_norm(t_)
        g_ = expr_back(t_, evaluate=False)
        fs_ = list(ff_factors(g_))
        return expand(g_ - val) == 0 and all(Poly(f_.doit(), x).degree() == 1 for f_ in fs_)   # every factor is linear: fully factorised
    if kind == 'ineqn':
        st_, letters_ = ineqn_back(s); return same_sets(st_, val[0]) and letters_ == {val[1].name}
    if kind == 'degset': return deg_back(s) == {R(v_) for v_ in val}
    if kind == 'radset':
        got_ = [pi_back(re.sub(r'^[a-zA-Z]\s*=\s*', '', z_.strip())) for z_ in re.split(r'\s+or\s+|\s+and\s+|\s*,\s*', clean(s).strip()) if z_.strip()]
        return bool(got_) and all(any(simplify(g_ - w_) == 0 for w_ in val) for g_ in got_) and all(any(simplify(g_ - w_) == 0 for g_ in got_) for w_ in val)
    if kind == 'pirad': return simplify(pi_back(re.sub(r'\s*radians?$', '', clean(s).strip())) - val) == 0
    if kind == 'ptx':
        t_ = clean(s).replace(' ', '')
        if t_.startswith('(') and t_.endswith(')'): t_ = t_[1:-1]
        parts_ = t_.split(',')
        return len(parts_) == 2 and all(simplify(expr7(p_) - v_) == 0 for p_, v_ in zip(parts_, val))
    if kind == 'sgnsin':
        m_ = re.fullmatch(r'(-?)sin\(?(\d+)\u00b0?\)?', clean(s).replace(' ', ''))
        return bool(m_) and (-1 if m_.group(1) else 1, int(m_.group(2))) == tuple(val)
    if kind == 'quad': return s.strip().lower() in quad_forms(val)
    if kind.startswith('r2:'):
        parts_ = split_eq(sup_norm(clean(s)).replace('=', '=', 1))
        if len(parts_) == 1: return simplify(expr7(parts_[0]) - val) == 0
        return len(parts_) == 2 and parts_[0] == kind[3:] and simplify(expr7(parts_[1]) - val) == 0
    raise KeyError(kind)
K7 = ('numx', 'factfull', 'factfull:y', 'ineqn', 'degset', 'radset', 'pirad', 'ptx', 'sgnsin', 'quad')

# ---- figure checks of PR 7a
def pr7a_figure_checks(rows, pairs):
    """The 7 figures of units 17, 19 and 20, each checked against the numbers of its own question and answer."""
    out = []
    fq = [(e, kv) for e, kv in pairs if e['unit'] in PR7A_UNITS and 'fig' in e]
    types = Counter(e['fig']['t'] for e, _ in fq)
    out.append(('PR 7a figures: exactly 7 questions of units 17, 19 and 20 have a figure (4 grids, 2 trigonometric graphs, 1 circle)',
                len(fq) == 7 and types == Counter({'grid': 4, 'trig': 2, 'circle': 1})))
    q_ = lambda s_: next(((e, kv) for e, kv in fq if e['q'].startswith(s_)), None)
    def poly_of(f):
        c_ = f['curves'][0]; p_ = R(str(c_['a']))
        for z_ in c_['z']: p_ = p_ * (x - z_)
        return expand(p_)
    def sel(s_, test):
        r_ = q_(s_)
        try: return bool(r_) and bool(test(r_[0]['fig'], r_[1][1], r_[0]))
        except Exception: return False
    def one_poly(f): return len(f['curves']) == 1 and f['curves'][0].get('fn') == 'poly' and 'l' not in f['curves'][0] and f['curves'][0]['z'] and all(isinstance(z_, int) for z_ in f['curves'][0]['z'])
    # 17: read grid of y = x^3 - 4x; zeros -2, 0, 2
    out.append(('PR 7a figure 17: a numbered grid ("Use the graph") of the polynomial in the question, y = x^3 - 4x, an unlabelled curve with zeros -2, 0 and 2 inside the window',
                sel('Use the graph of y = x\u00b3 \u2212 4x', lambda f, v, e: f['t'] == 'grid' and f.get('read') is True and f['need'] == 'R' and one_poly(f) and expand(poly_of(f) - (x ** 3 - 4 * x)) == 0
                    and sorted(f['curves'][0]['z']) == [-2, 0, 2] and f['x'][0] < -2 and f['x'][1] > 2 and 'style' not in f)))
    # 22: sketch of y = a(x + 2)(x - 1)(x - 3) through (0, 3); a is the answer
    out.append(('PR 7a figure 22: a sketch (no numbers) of y = a(x + 2)(x - 1)(x - 3) with zeros -2, 1 and 3, through the point (0, 3) labelled as in the text, and a = the answer',
                sel('The sketch shows the graph of y = a(x + 2)', lambda f, v, e: f['t'] == 'grid' and f['need'] == 'H' and f.get('style') == 'sketch' and not f.get('read') and one_poly(f) and sorted(f['curves'][0]['z']) == [-2, 1, 3]
                    and R(str(f['curves'][0]['a'])) == R(v) and poly_of(f).subs(x, 0) == 3 and f['pts'] == [{'l': '(0, 3)', 'at': [0, 3]}] and '(0, 3)' in e['q'])))
    # 33: sketch, touches at -1, crosses at 2, y-intercept -1
    out.append(('PR 7a figure 33: a sketch of the cubic that touches the x-axis at (-1, 0) (a repeated zero) and crosses at (2, 0), y-intercept -1, with both points labelled as in the text',
                sel('The sketch shows a cubic graph.', lambda f, v, e: f['t'] == 'grid' and f['need'] == 'H' and f.get('style') == 'sketch' and not f.get('read') and one_poly(f) and sorted(f['curves'][0]['z']) == [-1, -1, 2]
                    and poly_of(f).subs(x, 0) == -1 and [p_['at'] for p_ in f['pts']] == [[-1, 0], [2, 0]] and all(p_['l'] in e['q'] for p_ in f['pts']) and poly_of(f).subs(x, 4) == R(v))))
    # 42: the unit circle with axes; P at 120 degrees
    out.append(('PR 7a figure 42: the circle has axes through its centre, the point P at 120 degrees (the angle of the question) and the sector from 0 to 120 with the label from the question',
                sel('P is the point on the unit circle', lambda f, v, e: f['t'] == 'circle' and f['need'] == 'H' and f.get('axes') == 1 and f.get('centre') == 'O' and f['pts'] == {'P': 120}
                    and f['sector'] == {'from': 0, 'to': 120, 'l': '120\u00b0'} and '120\u00b0' in e['q'] and (cos(120 * pi / 180), sin(120 * pi / 180)) == tuple(v))))
    def trig_ok(f):
        lo_, hi_, st_ = f['y']; return f['t'] == 'trig' and f['need'] == 'R' and st_ > 0 and lo_ <= 0 < hi_ and (R(str(hi_)) - R(str(lo_))) % R(str(st_)) == 0 and 2 <= (R(str(hi_)) - R(str(lo_))) / R(str(st_)) <= 12
    def vals_of(c_):
        a_, b_, cc_ = R(str(c_.get('a', 1))), R(str(c_.get('b', 1))), R(str(c_.get('c', 0))); fn_ = {'sin': sin, 'cos': cos}[c_['fn']]
        return [a_ * fn_(b_ * d_ * pi / 180) + cc_ for d_ in range(0, 361)]
    # 50: the graph of y = cos x
    out.append(('PR 7a figure 50: the trigonometric graph is y = cos x (a = 1, c = 0) from -1 to 1 in steps of 0.5, so -0.5 is on a grid line; the two answers 120 and 240 are on 30-degree lines',
                sel('Use the graph of y = cos x', lambda f, v, e: trig_ok(f) and len(f['curves']) == 1 and f['curves'][0] == {'fn': 'cos'} and f['y'] == [-1, 1, 0.5]
                    and [d_ for d_, v_ in enumerate(vals_of(f['curves'][0])) if v_ == R(-1, 2)] == [120, 240] and all(d_ % 30 == 0 for d_ in v) and all(R(-1, 2) == (R(str(f['y'][0])) + k_ * R(str(f['y'][2]))) for k_ in [1]))))
    # 57: y = a sin x + c from a graph with greatest value 4 and least value -2
    def f57(f, v, e):
        c_ = f['curves'][0]; vs_ = vals_of(c_)
        return (trig_ok(f) and len(f['curves']) == 1 and c_['fn'] == 'sin' and R(str(c_['a'])) == v[0] and R(str(c_['c'])) == v[1] and 'b' not in c_
                and max(vs_) == 4 and min(vs_) == -2 and f['y'][0] <= -2 and f['y'][1] >= 4 and f['y'] == [-3, 5, 1] and 'a sin x + c' in e['q'])
    out.append(('PR 7a figure 57: the trigonometric graph is y = a sin x + c with a and c the answer; greatest value 4 at 90 degrees and least value -2 at 270 degrees, both inside the numbered range, each on a grid line', sel('The graph shows y = a sin x + c.', f57)))
    # 86: the parabola of the range question
    out.append(('PR 7a figure 86: a numbered grid ("Use the graph") of one unlabelled parabola y = x^2 - 2x - 2 whose lowest point (1, -3) is inside the window and whose arms leave it',
                sel('Use the graph of y = f(x) to find the range', lambda f, v, e: f['t'] == 'grid' and f.get('read') is True and f['need'] == 'R' and len(f['curves']) == 1 and 'l' not in f['curves'][0]
                    and f['curves'][0]['eq'] == 'y=x^2-2x-2' and f['x'][0] < 1 < f['x'][1] and f['y'][0] < -3 < f['y'][1] and (x ** 2 - 2 * x - 2).subs(x, f['x'][0]) > f['y'][1] and (x ** 2 - 2 * x - 2).subs(x, f['x'][1]) > f['y'][1])))
    return out

# ---- card checks of PR 7a
def pr7a_card_checks():
    out = []
    def chk(name, cond): out.append((name, bool(cond)))
    P_ = 6 * x ** 4 - x ** 3 + 8
    chk('card pr7a polynomials: P(x) = 6x^4 - x^3 + 8 has degree 4, leading coefficient 6, constant term 8 and P(1) = 13', Poly(P_, x).degree() == 4 and Poly(P_, x).LC() == 6 and P_.subs(x, 0) == 8 and P_.subs(x, 1) == 13)
    chk('card pr7a multiply: (x - 3)(x^2 + 2x + 5) = x^3 + 2x^2 + 5x - 3x^2 - 6x - 15 = x^3 - x^2 - x - 15', expand(x * (x ** 2 + 2 * x + 5)) == x ** 3 + 2 * x ** 2 + 5 * x and expand(-3 * (x ** 2 + 2 * x + 5)) == -3 * x ** 2 - 6 * x - 15 and expand((x - 3) * (x ** 2 + 2 * x + 5)) == x ** 3 - x ** 2 - x - 15)
    chk('card pr7a factors: x^3 - x^2 - 12x = x(x^2 - x - 12) = x(x - 4)(x + 3) with solutions 0, 4 and -3', expand(x * (x - 4) * (x + 3)) == x ** 3 - x ** 2 - 12 * x and expand(x * (x ** 2 - x - 12)) == x ** 3 - x ** 2 - 12 * x and set(solve(x ** 3 - x ** 2 - 12 * x, x)) == {0, 4, -3})
    chk('card pr7a sketch: y = (x + 2)(x - 1)^2 crosses at x = -2 (a single factor), touches at x = 1 (a squared factor) and has y-intercept 2', set(solve((x + 2) * (x - 1) ** 2, x)) == {-2, 1} and ((x + 2) * (x - 1) ** 2).subs(x, 0) == 2 and sorted(roots_mult((x + 2) * (x - 1) ** 2).items()) == [(-2, 1), (1, 2)] and Poly((x + 2) * (x - 1) ** 2, x).LC() > 0 and set(solve((x + 4) * (x - 1) ** 2, x)) == {-4, 1})
    chk('card pr7a quadrants: tan 150 = -tan 30 = -sqrt3/3 (second quadrant, related angle 180 - 150 = 30)', 180 - 150 == 30 and simplify(tan(150 * pi / 180) + tan(pi / 6)) == 0 and simplify(tan(150 * pi / 180) + sqrt(3) / 3) == 0)
    chk('card pr7a equations: 2 sin x = -sqrt2 gives sin x = -sqrt2/2, related angle 45, and x = 225 or 315 from 0 to 360', deg_sols(2 * sin(x) + sqrt(2)) == {225, 315} and simplify(sin(pi / 4) - sqrt(2) / 2) == 0)
    chk('card pr7a graphs: y = 2 sin 3x + 5 has greatest value 7, least value 3 and period 120', max(2 * sin(3 * d_ * pi / 180) + 5 for d_ in range(0, 361)) == 7 and min(2 * sin(3 * d_ * pi / 180) + 5 for d_ in range(0, 361)) == 3 and R(360, 3) == 120 and 5 + 2 == 7 and 5 - 2 == 3
        and all(simplify(sin(3 * (d_ + 120) * pi / 180) - sin(3 * d_ * pi / 180)) == 0 for d_ in (0, 10, 20, 45)))
    chk('card pr7a radians: 40 degrees = 2 pi/9 radians and 5 pi/9 radians = 100 degrees', R(40) * pi / 180 == 2 * pi / 9 and R(5) * 180 / 9 == 100)
    chk('card pr7a functions: f(x) = x^2 + 5x gives f(-4) = 16 - 20 = -4, and (-4)^2 = 16 not -16', (x ** 2 + 5 * x).subs(x, -4) == -4 and (-4) ** 2 == 16 and -4 ** 2 == -16)
    chk('card pr7a domain: sqrt(2x + 10) needs 2x + 10 >= 0, so x >= -5, and sqrt0 = 0 so the end point is included', solve_univariate_inequality(2 * x + 10 >= 0, x, relational=False) == Interval(-5, oo) and sqrt(0) == 0)
    chk('card pr7a range: y = (x - 3)^2 - 8 has least value -8, so y >= -8', function_range((x - 3) ** 2 - 8, x, _Reals) == Interval(-8, oo))
    chk('card pr7a moving: y = x^3 moved 4 right and 1 down is y = (x - 4)^3 - 1', expand(x ** 3).subs(x, x - 4) - 1 == (x - 4) ** 3 - 1 and ((x - 4) ** 3 - 1).subs(x, 4) == -1 and solve(x + 3, x)[0] == -3)
    return out

def roots_mult(e_):
    from sympy import roots
    return roots(Poly(e_, x))


# ============================================================================ PR 7b (y10-extensions): units 113, 117 and 120
# 51 questions and 9 cards: three Extension units (Chapters 13, 17 and 20). Every answer below is computed from the numbers in the question (or in its figure).
from sympy import diff, div as _pdiv, rem as _prem, quo as _pquo, factor_list as _factor_list
PR7B_UNITS = (113, 117, 120)   # PR 7b (y10-extensions): 51 questions (17 + 17 + 17), 9 cards; 6 multiple-choice questions (11 A, 12 D, 13 B in unit 113, 20 D in unit 117, 39 C and 47 B in unit 120), 14 circle-geometry figures (unit 113)
_R7B = None
def _row7b(prefix):
    global _R7B
    if _R7B is None: _R7B = [json.loads(l) for l in BANK_JSONL.strip().split('\n')]
    r_ = [e for e in _R7B if e['unit'] in PR7B_UNITS and e['q'].startswith(prefix)]
    assert len(r_) == 1, prefix
    return r_[0]

# ---- circle geometry: the points of a "cgeo" figure, built from its data like the page does (radius 1, centre O, y down)
def cg_points(f):
    P = {'O': 0j}
    for k, a in f['on'].items(): P[k] = complex(math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for k, r in f.get('pts', {}).items():
        if r[0] == 'tan': s_ = P[r[1]] + P[r[2]]; P[k] = s_ * 2 / (s_.real ** 2 + s_.imag ** 2)
        elif r[0] == 'tl': A_ = P[r[1]]; P[k] = A_ + complex(A_.imag, -A_.real) * r[2]
        elif r[0] == 'on': P[k] = P[r[1]] + (P[r[2]] - P[r[1]]) * r[3]
        elif r[0] == 'meet':
            a_, b_, c_, d_ = [P[z] for z in r[1:5]]; u_, v_, w_ = b_ - a_, d_ - c_, c_ - a_
            t_ = (w_.real * v_.imag - w_.imag * v_.real) / (u_.real * v_.imag - u_.imag * v_.real); P[k] = a_ + u_ * t_
        else: raise KeyError(r[0])
    return P

def cg_angle(P, s):   # the angle at the middle letter, in degrees from 0 to 180
    v_ = P[s[1]]; a_, b_ = P[s[0]] - v_, P[s[2]] - v_
    return math.degrees(math.acos(max(-1, min(1, (a_.conjugate() * b_).real / abs(a_) / abs(b_)))))

def cg_len(P, s): return abs(P[s[0]] - P[s[1]])

def cg_theta(prefix):   # the angle marked theta, measured on the coordinates of the figure
    e_ = _row7b(prefix); f_ = e_['fig']; th_ = [k for k, v in f_['angs'].items() if v == '\u03b8']; assert len(th_) == 1, prefix
    return cg_angle(cg_points(f_), th_[0])

def cg_deg(prefix, val):   # the theorem value, checked against the angle measured on the figure
    m_ = cg_theta(prefix); assert abs(m_ - float(val)) < 0.05, (prefix, m_, val)
    return R(val)

def cg_lens(f):   # the lengths written in a figure: {segment: number}
    return {s: R(re.match(r'(\d+(?:\.\d+)?) cm$', v_).group(1)) for s, v_ in f.get('lens', {}).items()}

def cg_length(prefix, ask, val):   # the theorem value, checked against the length measured on the figure at the scale of its labels
    f_ = _row7b(prefix)['fig']; P = cg_points(f_); kn_ = cg_lens(f_)
    sc_ = [float(v_) / cg_len(P, s_) for s_, v_ in kn_.items()]; assert max(sc_) / min(sc_) < 1.02, (prefix, sc_)
    m_ = cg_len(P, ask) * sum(sc_) / len(sc_); assert abs(m_ - float(val)) / float(val) < 0.02, (prefix, m_, val)
    return val

def _cg6():   # a chord of 24 cm in a circle of radius 13 cm: the distance to the centre
    return cg_length('A circle has centre O and radius 13', 'OM', sqrt(13 ** 2 - (R(24, 2)) ** 2))

def _cg10():   # tangent and secant: MA x MB = MT^2
    mb_ = R(6) ** 2 / 4
    return cg_length('MT is a tangent to the circle at T.', 'AB', mb_ - 4)

def _cg15():
    mq_ = 5 * (5 + 7) / R(4)
    return cg_length('Two lines from a point M cut a circle', 'PQ', mq_ - 4)

def _cg17():   # the diameter is perpendicular to the chord, CM x MD = AM x MB and CM = MD
    cm_ = sqrt(4 * 9)
    return cg_length('AB is a diameter of a circle. The chord CD', 'CD', 2 * cm_)

def _cg9():
    return cg_length('Two chords, AB and CD', 'MD', R(3 * 8, 4))

def _cg16():   # the triangle with sides 13, 14 and 15 and its incircle: the distance from A to the touching point on AB
    from sympy import Point, Segment, Line
    B_, C_ = Point(0, 0), Point(14, 0)
    xa_ = R(13 ** 2 - 15 ** 2 + 14 ** 2, 2 * 14); A_ = Point(xa_, sqrt(13 ** 2 - xa_ ** 2))
    assert A_.distance(B_) == 13 and A_.distance(C_) == 15
    a_, b_, c_ = 14, 15, 13   # the sides opposite A, B and C
    I_ = Point((a_ * A_.x + b_ * B_.x + c_ * C_.x) / (a_ + b_ + c_), (a_ * A_.y + b_ * B_.y + c_ * C_.y) / (a_ + b_ + c_))
    r_ = simplify(Line(B_, C_).distance(I_)); assert simplify(Line(A_, B_).distance(I_) - r_) == 0 and simplify(Line(A_, C_).distance(I_) - r_) == 0
    T_ = Line(A_, B_).projection(I_)
    return simplify(A_.distance(T_))

def _cg_mc11():   # B and D are opposite vertices of ABCD, so the angles ABC and ADC are opposite angles
    ops_ = _row7b('ABCD is a cyclic quadrilateral, and AB is extended')['mc']
    assert 'ABCD'.index('D') - 'ABCD'.index('B') == 2   # opposite vertices
    ok_ = [o_ for o_ in ops_ if o_.startswith('Opposite angles of a cyclic quadrilateral')]; assert len(ok_) == 1
    return ok_[0]

def _cg_mc12():   # on the coordinates: right angles at S and T, OS = OT, OP common: right angle, hypotenuse, side
    e_ = _row7b('PS and PT are tangents to a circle with centre O, at S and T.'); P = cg_points(e_['fig'])
    assert abs(cg_angle(P, 'OSP') - 90) < 1e-6 and abs(cg_angle(P, 'OTP') - 90) < 1e-6 and abs(cg_len(P, 'OS') - cg_len(P, 'OT')) < 1e-9
    assert cg_len(P, 'OP') > cg_len(P, 'OS')   # OP is the longest side: the hypotenuse
    return 'RHS'

def _cg_mc13():   # (A - P).(B - P) = 0 is the same as P on the circle with centre the midpoint of AB and radius AB/2
    ax_, ay_, bx_, by_, px_, py_ = symbols('ax ay bx by px py')
    d_ = (ax_ - px_) * (bx_ - px_) + (ay_ - py_) * (by_ - py_) - ((px_ - (ax_ + bx_) / 2) ** 2 + (py_ - (ay_ + by_) / 2) ** 2 - ((ax_ - bx_) ** 2 + (ay_ - by_) ** 2) / 4)
    assert expand(d_) == 0
    ops_ = _row7b('A, B and P are three points')['mc']; ok_ = [o_ for o_ in ops_ if o_ == 'P is on the circle with diameter AB']; assert len(ok_) == 1
    return ok_[0]

# ---- polynomials
def _b7_c20():   # which option is a factor: P(root) = 0
    ops_ = _row7b('P(x) = x\u00b3 \u2212 4x\u00b2 + x + 6.')['mc']; P_ = x ** 3 - 4 * x ** 2 + x + 6
    ok_ = [o_ for o_ in ops_ if P_.subs(x, solve(expr7(o_), x)[0]) == 0]; assert len(ok_) == 1
    return ok_[0]

def _b7_c32():   # the remainder on division by (x - 1)(x - 2): the same for every polynomial with remainders 4 and 7
    rs_ = []
    for extra_ in (1, x + 5, x ** 2 - 3 * x + 2):
        P_ = (x - 1) * (x - 2) * extra_ * x + 3 * x + 1
        assert P_.subs(x, 1) == 4 and P_.subs(x, 2) == 7
        rs_.append(expand(_prem(P_, (x - 1) * (x - 2), x)))
    a_, b_ = symbols('a b'); s_ = solve([a_ + b_ - 4, 2 * a_ + b_ - 7], [a_, b_])
    assert all(r_ == rs_[0] for r_ in rs_) and rs_[0] == s_[a_] * x + s_[b_]
    return rs_[0]

def _full(P_):   # a cubic or quartic that factorises into linear factors: check it, return it
    fl_ = _factor_list(P_)[1]; assert all(Poly(f_, x).degree() == 1 for f_, _ in fl_), P_
    return P_

def _b7_c34(): return solve(x ** 4 - x ** 3 - 7 * x ** 2 + x + 6, x)

# ---- functions
def inv_fn(fx):   # the inverse of the function fx(x), as an expression in x, with both compositions checked
    yy_ = Symbol('yy'); sols_ = solve(Eq(fx.subs(x, yy_), x), yy_); assert len(sols_) == 1
    g_ = sols_[0]; assert simplify(fx.subs(x, g_) - x) == 0 and simplify(g_.subs(x, fx) - x) == 0
    return g_

def _b7_c37():   # a point (2, 7) of y = f(x): two different functions, whose inverse passes through (7, 2)
    for f_ in (x + 5, 3 * x + 1):
        assert f_.subs(x, 2) == 7 and inv_fn(f_).subs(x, 7) == 2
    return (7, 2)

def _mono(g_):   # strictly increasing or strictly decreasing at 601 points of -3 to 3 (the horizontal line test, numerically)
    vs_ = [float(g_.subs(x, R(i, 100)).evalf()) for i in range(-300, 301)]
    return all(b_ > a_ for a_, b_ in zip(vs_, vs_[1:])) or all(b_ < a_ for a_, b_ in zip(vs_, vs_[1:]))

def _b7_c39():
    ops_ = _row7b('Which function has an inverse function')['mc']
    ok_ = [o_ for o_ in ops_ if _mono(expr7(o_.split(' = ')[1]))]; assert len(ok_) == 1
    assert diff(expr7(ok_[0].split(' = ')[1]), x) == 3 * x ** 2   # x^3 + 1 never goes down
    return ok_[0]

def _b7_c47():   # the option g with g(3^t) = t for every t
    ops_ = _row7b('Which function is the inverse of y = 3<sup>x</sup>?')['mc']
    def fn_(o_): return expr7(o_.split(' = ')[1].replace('log\u2083 x', 'log(x)/log(3)'))
    ok_ = [o_ for o_ in ops_ if all(abs(float(fn_(o_).subs(x, 3 ** R(t_, 2)).evalf()) - t_ / 2) < 1e-9 for t_ in (-3, 1, 3, 4))]; assert len(ok_) == 1
    return ok_[0]

def _b7_c46():   # g(f(p)) = 95 with f(p) = 0.8p and g(p) = p + 15
    p_ = Symbol('p'); f_ = R(8, 10) * p_; g_ = lambda v_: v_ + 15
    s_ = solve(Eq(g_(f_), 95), p_); assert len(s_) == 1
    return s_[0]

def _b7_c48():   # the domain of the inverse is the range of f: f is increasing for x >= 2
    f_ = (x - 2) ** 2 + 3; assert diff(f_, x).subs(x, 2) == 0 and solve_univariate_inequality(diff(f_, x) >= 0, x, relational=False).intersect(Interval(2, oo)) == Interval(2, oo)
    return (function_range(f_, x, Interval(2, oo)), x)

def _b7_c49():   # f(f(x)) = 9x + 8 with f(x) = ax + b and a > 0
    a_, b_ = symbols('a b'); ff_ = expand((a_ * (a_ * x + b_) + b_) - (9 * x + 8))
    s_ = [t_ for t_ in solve([ff_.coeff(x, 1), ff_.coeff(x, 0)], [a_, b_], dict=True) if t_[a_] > 0]; assert len(s_) == 1
    return (s_[0][a_], s_[0][b_])

def _b7_c51():   # solve f(x) = 12 with x >= 2
    s_ = [r_ for r_ in solve(Eq(x ** 2 - 4 * x + 7, 12), x) if r_ >= 2]; assert len(s_) == 1
    return s_[0]

def _b7_c41():
    s_ = [r_ for r_ in solve(Eq(x ** 3 + 5, 13), x) if r_.is_real]; assert len(s_) == 1
    return s_[0]

COMPUTE_7B = [
    # ---- unit 113 (Extension: Circle geometry), questions 1-17
    ('deg:0', lambda: cg_deg('AB is a diameter of the circle and', 180 - 90 - 34)),
    ('deg:0', lambda: cg_deg('O is the centre of the circle and \u2220AOB = 124', R(124, 2))),
    ('deg:0', lambda: cg_deg('A, B, Q and P are points on a circle', 48)),
    ('deg:0', lambda: cg_deg('ABCD is a cyclic quadrilateral and', 180 - 73)),
    ('deg:0', lambda: cg_deg('PT is a tangent to the circle with centre O', 180 - 90 - 28)),
    ('num', _cg6),
    ('deg:0', lambda: cg_deg('PS and PT are tangents to a circle, and', R(180 - 50, 2))),
    ('deg:0', lambda: cg_deg('XA is a tangent to the circle at A.', 180 - 64 - 50)),
    ('num', _cg9),
    ('num', _cg10),
    ('mc', _cg_mc11),
    ('mc', _cg_mc12),
    ('mc', _cg_mc13),
    ('deg:0', lambda: cg_deg('O is the centre of the circle and \u2220AOB = 140', R(360 - 140, 2))),
    ('num', _cg15),
    ('num', _cg16),
    ('num', _cg17),
    # ---- unit 117 (Extension: Polynomial division and theorems), questions 18-34
    ('num', lambda: _prem(x ** 3 - 2 * x + 5, x - 2, x)),
    ('num', lambda: _prem(2 * x ** 3 + x ** 2 - 4, x + 1, x)),
    ('mc', _b7_c20),
    ('num', lambda: Poly(_pquo(x ** 7 + 1, x ** 3 + 1, x), x).degree()),
    ('expr', lambda: _pquo(x ** 2 + 7 * x + 15, x + 4, x)),
    ('expr', lambda: _pquo(x ** 3 + 2 * x ** 2 - 5 * x + 1, x - 2, x)),
    ('num', lambda: solve(Eq((x ** 3 - k * x ** 2 + 2 * x + 3).subs(x, 3), 0), k)[0]),
    ('num', lambda: solve(Eq((x ** 3 + a * x - 2).subs(x, 2), 12), a)[0]),
    ('factfull', lambda: _full(x ** 3 - 7 * x + 6)),
    ('factfull', lambda: _full(x ** 3 + 4 * x ** 2 + x - 6)),
    ('set', lambda: solve(x ** 3 - 3 * x ** 2 - 6 * x + 8, x)),
    ('set', lambda: solve(x ** 3 - x ** 2 - 4 * x - 2, x)),
    ('expr', lambda: cancel((x ** 3 + 6 * x ** 2 + 11 * x + 6) / ((x + 1) * (x + 2)))),
    ('kv:ab', lambda: (lambda s_: (s_[a], s_[b]))(solve([(x ** 3 + a * x ** 2 + b * x - 10).subs(x, 1), (x ** 3 + a * x ** 2 + b * x - 10).subs(x, -2)], [a, b]))),
    ('expr', _b7_c32),
    ('factfull', lambda: _full(2 * x ** 3 - 3 * x ** 2 - 11 * x + 6)),
    ('set', _b7_c34),
    # ---- unit 120 (Extension: Inverse and composite functions), questions 35-51
    ('invf', lambda: inv_fn(x + 9)),
    ('valn', lambda: (lambda f_, g_: g_.subs(x, f_.subs(x, 4)))(2 * x, x + 3)),
    ('ptx', _b7_c37),
    ('invf', lambda: inv_fn(5 * x)),
    ('mc', _b7_c39),
    ('invf', lambda: inv_fn(3 * x - 4)),
    ('valn', _b7_c41),
    ('expr', lambda: expand(((x ** 2 + 1)).subs(x, x - 3))),
    ('invf', lambda: inv_fn(7 - 2 * x)),
    ('ineqn', lambda: (solve_univariate_inequality(x - 4 >= 0, x, relational=False), x)),
    ('invf', lambda: inv_fn(1 / (x - 2))),
    ('num', _b7_c46),
    ('mc', _b7_c47),
    ('ineqn', _b7_c48),
    ('kv:ab', _b7_c49),
    ('invf', lambda: inv_fn((2 * x + 1) / (x - 3))),
    ('valn', _b7_c51),
]
COMPUTE.extend(COMPUTE_7B)

# ---- the parsers of the PR 7b answer kinds
def valn_back(s):   # g(13)=2, g(f(4))=11: the name and its brackets, then a number
    t = clean(s).replace(' ', '').replace('$', '')
    return num_back(re.sub(r'^[A-Za-z\u03b8]+(?:\(.*\))?=', '', t))

def invf_back(s):   # y=, f<sup>-1</sup>(x)=, f^-1(x)=, f⁻¹(x)= or g(x)= before the right side, or nothing
    t = clean(s).strip()
    t = re.sub(r'^(?:y|g\(x\)|f<sup>-1</sup>\(x\)|f\^-1\(x\)|f\u207b\u00b9\(x\))\s*=\s*', '', t)
    return None if '=' in t else expr7(t)

def same_value7b(kind, val, s):
    if kind == 'valn': return valn_back(s) == R(val)
    if kind == 'invf':
        g_ = invf_back(s); return g_ is not None and simplify(g_ - val) == 0
    raise KeyError(kind)
K7B = ('valn', 'invf')
K7 = K7 + K7B

# ---- figure checks of PR 7b
def pr7b_figure_checks(rows, pairs):
    """The 14 circle-geometry figures of unit 113, each measured on the coordinates built from its own data."""
    out = []
    fq = [(e, kv) for e, kv in pairs if e['unit'] in PR7B_UNITS and 'fig' in e]
    idx = [i for i, e in enumerate([r for r in rows if r['unit'] == 113], 1) if 'fig' in e]
    out.append(('PR 7b figures: exactly 14 questions (1-10, 12, 14, 15 and 17 of unit 113) have a figure, all of type "cgeo", need "H"',
                len(fq) == 14 and idx == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 17] and all(e['unit'] == 113 and e['fig']['t'] == 'cgeo' and e['fig']['need'] == 'H' for e, _ in fq)))
    ASK = {'A circle has centre O and radius 13': 'OM', 'Two chords, AB and CD': 'MD', 'MT is a tangent to the circle at T.': 'AB', 'Two lines from a point M': 'PQ', 'AB is a diameter of a circle. The chord CD': 'CD'}
    def one(n, e, kv):
        f = e['fig']; q = e['q']
        try:
            P = cg_points(f); k_, v_ = kv
            ok = set(f) <= {'t', 'need', 'on', 'pts', 'segs', 'angs', 'lens', 'right', 'hide'} and all(abs(abs(P[k]) - 1) < 1e-9 for k in f['on'])
            ok = ok and all(len(s) == 2 and s[0] in P and s[1] in P for s in f['segs']) and all(h in f.get('pts', {}) for h in f.get('hide', []))
            # every angle label is a number written next to its angle in the text, measured on the figure; the theta is the answer
            for s, lab in f.get('angs', {}).items():
                m_ = cg_angle(P, s)
                if lab == '\u03b8': ok = ok and k_ == 'deg:0' and abs(m_ - float(v_)) < 0.05 and '\u2220' + s in q and '\u03b8' in q
                else: ok = ok and lab.endswith('\u00b0') and abs(m_ - float(lab[:-1])) < 0.05 and ('\u2220%s = %s' % (s, lab)) in q
            # every length label is in the text and in proportion to the drawn length; the length asked for is the answer at that scale
            kn_ = cg_lens(f)
            for s, v in kn_.items(): ok = ok and ((('%s = %s cm' % (s, v)) in q) or (('radius %s cm' % v) in q))
            if kn_:
                sc_ = [float(v) / cg_len(P, s) for s, v in kn_.items()]; ask_ = next(a for p, a in ASK.items() if q.startswith(p))
                ok = ok and max(sc_) / min(sc_) < 1.02 and k_ == 'num' and abs(cg_len(P, ask_) * sum(sc_) / len(sc_) - float(v_)) / float(v_) < 0.02
            for s in f.get('right', []): ok = ok and abs(cg_angle(P, s) - 90) < 0.05
            for k, r in f.get('pts', {}).items():
                if r[0] == 'tan': ok = ok and abs((P[k] - P[r[1]]).real * P[r[1]].real + (P[k] - P[r[1]]).imag * P[r[1]].imag) < 1e-9 and abs((P[k] - P[r[2]]).real * P[r[2]].real + (P[k] - P[r[2]]).imag * P[r[2]].imag) < 1e-9
                if r[0] == 'tl': ok = ok and abs(abs(P[k] - P[r[1]]) - abs(r[2])) < 1e-9 and abs(((P[k] - P[r[1]]) * P[r[1]].conjugate()).real) < 1e-9
            return ok
        except Exception:
            return False
    for n, (e, kv) in enumerate(fq, 1):
        out.append(('PR 7b figure %d: %s' % (idx[n - 1], 'points on the circle, labels equal the text and the measured angles and lengths, the angle marked \u03b8 or the length asked for equals the answer, right angles measure 90\u00b0, tangents are perpendicular to their radius'),
                    one(n, e, kv)))
    return out

# ---- card checks of PR 7b
def pr7b_card_checks():
    out = []
    def chk(name, cond): out.append((name, bool(cond)))
    chk('card pr7b angles: centre 96 gives 48 at the circumference and 180 - 48 = 132 for the opposite angle', R(96, 2) == 48 and 180 - 48 == 132)
    chk('card pr7b chords: radius 10, chord 16: half 8, sqrt(100 - 64) = 6', sqrt(10 ** 2 - 8 ** 2) == 6 and R(16, 2) == 8)
    chk('card pr7b secants: MA = 3, MB = 12 gives MT^2 = 36 and MT = 6', 3 * 12 == 36 and sqrt(36) == 6)
    chk('card pr7b division: (x^2 + 5x + 9) / (x + 2) = x + 3 remainder 3', _pdiv(x ** 2 + 5 * x + 9, x + 2, x) == (x + 3, 3) and expand((x + 2) * (x + 3) + 3 - (x ** 2 + 5 * x + 9)) == 0)
    P_ = x ** 3 + x - 10
    chk('card pr7b remainder: P = x^3 + x - 10 has P(2) = 0 and P(-1) = -12', P_.subs(x, 2) == 0 and P_.subs(x, -1) == -12 and _prem(P_, x + 1, x) == -12)
    chk('card pr7b cubic: x^3 - 2x^2 - 5x + 6 = (x - 1)(x - 3)(x + 2) and (x - 1)(x^2 - x - 6)', (x ** 3 - 2 * x ** 2 - 5 * x + 6).subs(x, 1) == 0 and expand((x - 1) * (x ** 2 - x - 6) - (x ** 3 - 2 * x ** 2 - 5 * x + 6)) == 0 and expand((x - 1) * (x - 3) * (x + 2) - (x ** 3 - 2 * x ** 2 - 5 * x + 6)) == 0)
    chk('card pr7b inverse: y = 4x + 1 has inverse y = (x - 1)/4', simplify(inv_fn(4 * x + 1) - (x - 1) / 4) == 0)
    chk('card pr7b horizontal line: f(x) = x^2 with x >= 0 has inverse sqrt(x), and f(sqrt x) = x', simplify((sqrt(x)) ** 2 - x) == 0 and solve(Eq(x ** 2, 4), x) == [-2, 2])
    chk('card pr7b composite: f = x^2, g = x + 5: f(g(x)) = (x + 5)^2 and g(f(x)) = x^2 + 5, and they differ', (x ** 2).subs(x, x + 5) == (x + 5) ** 2 and (x + 5).subs(x, x ** 2) == x ** 2 + 5 and expand((x + 5) ** 2) != x ** 2 + 5)
    return out

# ---- Summary cards: diagrams, step-by-step examples and videos (y10-summary-cards). One line per changed card, found by unit and title. CARDS_JSONL keeps the text of the first version.
def nb_(s):   # keep "x = 3" and "(x - 4)" on one line
    s = re.sub(r'(\S) ([=≥≤]|&lt;) (?=\S)', r'\1&nbsp;\2&nbsp;', s.replace('<', '&lt;'))
    return re.sub(r'\((\S+) ([+−]) (\S+)\)', r'(\1&nbsp;\2&nbsp;\3)', s)

def summary_card(c, t):   # the card c with the changes t
    d, figs = c['detail'], list(t.get('figs', []))
    if 'worked' in t: d = re.sub(r'<div class="worked">[\s\S]*?</div>', lambda m: '<div class="worked">' + t['worked'] + '</div>', d, count=1)
    if 'tip' in t:
        assert d.count(t['tip'][0]) == 1, 'tip of ' + c['title']
        d = d.replace(t['tip'][0], t['tip'][1])
    i, j = d.index('<div class="worked">'), d.index('<div class="tip">')
    fg = ''.join('<!--fig%d-->' % k_ for k_ in range(len(figs)))
    if t.get('row'): fg = '<div class="figrow">' + fg + '</div>'
    if figs: fg += '<div class="figcap">' + nb_(t['cap']) + '</div>'
    st_ = ''
    if 'sfig' in t: st_ += '<!--fig%d--><div class="figcap">%s</div>' % (len(figs), nb_(t['scap'])); figs.append(t['sfig'])
    if 'steps' in t:
        st_ += '<div class="stepbox"><div class="steph">Step by step: ' + nb_(t['steps']['t']) + '</div><ol class="steps">'
        st_ += ''.join('<li>%s<div class="sm">%s</div></li>' % (w_, m_) for w_, m_ in t['steps']['l']) + '</ol></div>'
    d = d[:i] + ('' if t.get('late') else fg) + d[i:j] + (fg if t.get('late') else '') + st_ + d[j:]
    if 'video' in t:
        v_ = t['video']
        d += ('<a class="vid" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener"><span aria-hidden="true">▶</span><span><b>%s</b>'
              '<small>%s · %s · optional, opens YouTube</small></span></a>') % (v_['id'], v_['title'].replace('&', '&amp;'), v_['channel'], v_['len'])
    return {**c, 'detail': d, **({'figs': figs} if figs else {})}

def load_bank():
    rows = [json.loads(l) for l in BANK_JSONL.strip().split('\n')]
    cards = [json.loads(l) for l in CARDS_JSONL.strip().split('\n')]
    new = {(t['unit'], t['title']): t for t in (json.loads(l) for l in SUMMARY_JSONL.strip().split('\n'))}
    assert len(new) == 67 and set(new) <= {(c['unit'], c['title']) for c in cards}, 'every line of SUMMARY_JSONL is for one card'
    return rows, [summary_card(c, new[(c['unit'], c['title'])]) if (c['unit'], c['title']) in new else c for c in cards]

def compute_vals(rows):
    vals = []
    for (kind, f) in COMPUTE:
        vals.append((kind, f()))
    return vals

def item(e):
    d = {'s': e['s'], 'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'h': e['h']}
    for k_ in ('mc', 'kind', 'accept', 'unordered', 'fig'):   # key order as in content/s2.js and s4.js: ..., h, mc, kind, accept, unordered, fig
        if k_ in e: d[k_] = e[k_]
    return d

HEADER = ('// Year 10 course content: docs/courses-design.md part 6 (PR 1 y10-shell, PR 2 y10-quadratics, PR 3 y10-measure-trig, PR 4 y10-exp-log, PR 5 y10-curves-chance, PR 6 y10-statistics, PR 7a y10-functions, PR 7b y10-extensions, Summary cards y10-summary-cards). Loaded by index.html only when the\n'
          '// course is chosen (COURSES entry \'y10\', with this file\'s content hash as its version). GENERATED by\n'
          '// tests/sympy_y10_bank.py --write: do not edit by hand. Every answer and alt is computed with sympy there.\n')

def build_units(rows, cards):
    units = []
    for uid in UNIT_ORDER:
        u_ = {'id': uid, 'num': UNIT_NUMS[uid], 'title': UNITS_TITLES[uid]}
        if uid in EXT_UNITS: u_['ext'] = True
        units.append({**u_,
                      'concepts': [{'icon': c['icon'], 'title': c['title'], 'summary': c['summary'], 'detail': c['detail'], **({'figs': c['figs']} if 'figs' in c else {})} for c in cards if c['unit'] == uid],
                      'questionPool': [item(e) for e in rows if e['unit'] == uid]})
    return units

def content_js(units):
    lines = ['    ' + json.dumps(u, ensure_ascii=False, separators=(',', ':')) for u in units]
    return (HEADER + "registerCourseContent({\n  id: 'y10',\n  pick: { A: 5, B: 5, C: 3, D: 2 },\n"
            "  levelNames: { A: 'Section A — Direct Practice', B: 'Section B — Multi-step', C: 'Section C — Word Problems', D: 'Section D — Challenge (HSC)' },\n"
            '  units: [\n' + ',\n'.join(lines) + '\n  ]\n});\n')

Y10_RE = re.compile(r"(\{id:'y10',[^\n]*?version:')([0-9a-f]{10})(')")
MARKER = '<!-- generated by tests/sympy_y10_bank.py --write: everything below this line -->'
def esc_md(s): return str(s).replace('|', '\\|').replace('\n', ' ')

DOC_HEAD = """# Year 10 questions review (Chapters 1-9 and 11-20, PRs 1-6, 7a and 7b "y10-shell", "y10-quadratics", "y10-measure-trig", "y10-exp-log", "y10-curves-chance", "y10-statistics", "y10-functions", "y10-extensions")

Source: our own questions and Summary cards. ICE-EM Year 10 Chapters 1-9 and 11-20 are used for topics only (no textbook text is
copied). The owner approved the content on 2026-12-20 (PRs 1-2), 2026-12-22 (PR 3) and 2026-12-24 (PR 7b, with a circle geometry figure added to the figure engine); the draft of units 9 and 14 (PR 4) was approved on 2026-12-22, with the graph curves added to the figure engine and no typed logarithms. The draft of units 11, 15 and 16 (PR 5) was approved on 2026-12-23, with hyperbolas and shaded regions added to the figure engine. Units 108, 113, 117 and 120 are the four Extension units ("Unit 8 Ext", "Unit 13 Ext", "Unit 17 Ext" and "Unit 20 Ext"; 113, 117 and 120 are PR 7b, one for each of Chapters 13, 17 and 20). The tags Core, Advanced and Extension are for documents only: they are never
shown on screen. Every answer is computed by `tests/sympy_y10_bank.py` with sympy (the only source of
`content/y10.js`); IDs are `y10-` + hashId("y10|" + question text). This part is written by hand; the part below the marker is
generated by `python tests/sympy_y10_bank.py --write` and must not be edited. The Summary cards were improved in y10-summary-cards (67 of the 79 cards get a diagram, a step-by-step example or one optional video link), approved 2026-12-24.

"""
def review_part(rows, cards):
    L = [MARKER, '']
    for uid in UNIT_ORDER:
        L += ['## %s — %s' % (UNIT_NUMS[uid], UNITS_TITLES[uid]), '', '| No. | ID | Level | Tag | Question | Answer | Alts | Hint |', '|---|---|---|---|---|---|---|---|']
        for i, e in enumerate([r for r in rows if r['unit'] == uid], 1):
            qt, an = e['q'], e['a']
            if 'mc' in e: qt += ' Options: ' + ' '.join('%s. %s' % (c_, o_) for c_, o_ in zip('ABCD', e['mc'])); an = 'Key %s: %s' % (e['a'], e['mc']['ABCD'.index(e['a'])])
            L.append('| %d | %s | %s | %s | %s | %s | %s | %s |' % (i, qid(e), e['s'], e['tag'], esc_md(qt), esc_md(an), esc_md('; '.join(e['alts'])), esc_md(e['h'])))
        L += ['', '### Summary cards', '']
        for c in [c for c in cards if c['unit'] == uid]:
            L.append('- %s **%s** — %s' % (c['icon'], esc_md(c['title']), esc_md(c['summary'])))
        L.append('')
    return '\n'.join(L)

def read(p):
    try:
        with open(p, encoding='utf-8') as f: return f.read()
    except FileNotFoundError:
        return ''


def sc_card_checks(cards):
    """(name, ok): the Summary cards of y10-summary-cards. Every number is recomputed with sympy and the card's own text (and figure data) must show it; run on the cards given, so a deliberate fault in a card is caught."""
    from sympy import sin as _sin, cos as _cos, tan as _tan, asin as _asin, acos as _acos, atan as _atan, N as _N
    out = []; C = {(c['unit'], c['title']): c for c in cards}
    u_ = symbols('u_')
    def chk(name, cond): out.append((name, bool(cond)))
    def D(u, t):   # the card's text without tags, spaces and line breaks
        c = C.get((u, t))
        if c is None: return None
        s = re.sub(r'<[^>]+>', '', c['detail'].replace('<br>', '')).replace('&nbsp;', ' ').replace('&lt;', '<').replace('&amp;', '&')
        return re.sub(r'\s+', '', s)
    def has(u, t, *ss):
        d = D(u, t); return d is not None and all(re.sub(r'\s+', '', s) in d for s in ss)
    def fg(u, t, i=0):
        c = C.get((u, t)); return c['figs'][i] if c and len(c.get('figs', [])) > i else {}
    def st(name, u, t, cond, *ss): chk('card sc step: ' + name, cond and has(u, t, *ss))
    f2 = lambda v: '%.2f' % float(v)
    deg = lambda e: float(_N(e * 180 / pi))
    # the 23 step-by-step examples
    A_ = half_up(3000 * R(102, 100) ** 8, 2)
    st('compound interest: R = 0.02, n = 8, A = 3514.98, interest 514.98', 1, 'Compound interest, any period', R(8, 100) / 4 == R(2, 100) and 2 * 4 == 8 and f2(A_) == '3514.98' and f2(A_ - 3000) == '514.98', 'R = 0.08 ÷ 4 = 0.02', 'n = 2 × 4 = 8', 'A = 3000 × 1.02⁸', 'A = $' + f2(A_), f2(A_) + ' − 3000', '= $' + f2(A_ - 3000))
    st('rationalise: 6/(sqrt7 - 2) = 2 sqrt7 + 4', 2, 'Rationalise the denominator', simplify(6 / (sqrt(7) - 2) - (2 * sqrt(7) + 4)) == 0 and expand((sqrt(7) - 2) * (sqrt(7) + 2)) == 3 and 7 - 4 == 3, '√7 + 2', '7 − 4 = 3', '2(√7 + 2)', '= 2√7 + 4')
    st('factorise: 6x^2 - 5x - 4 = (3x - 4)(2x + 1)', 3, 'Factorising ax² + bx + c', 6 * -4 == -24 and -8 * 3 == -24 and -8 + 3 == -5 and expand((3 * x - 4) * (2 * x + 1)) == 6 * x ** 2 - 5 * x - 4 and expand(2 * x * (3 * x - 4) + (3 * x - 4) - (6 * x ** 2 - 5 * x - 4)) == 0, '6 × (−4) = −24', '−8 and 3', '6x² − 8x + 3x − 4', '2x(3x − 4) + (3x − 4)', '(3x − 4)(2x + 1)')
    st('algebraic fractions: 3/(x + 2) - 1/(x - 4) = 2(x - 7)/((x + 2)(x - 4))', 3, 'Algebraic fractions', simplify(3 / (x + 2) - 1 / (x - 4) - 2 * (x - 7) / ((x + 2) * (x - 4))) == 0 and expand(3 * (x - 4) - (x + 2)) == 2 * x - 14 and expand(3 * x - 12 - x - 2) == 2 * x - 14, '3(x − 4) − (x + 2)', '3x − 12 − x − 2', '2x − 14 = 2(x − 7)', '2(x − 7)/((x + 2)(x − 4))')
    sol_ = solve([3 * x + 4 * y - 10, 2 * x - 3 * y - 1], [x, y])
    st('elimination: 3x + 4y = 10 and 2x - 3y = 1 give x = 2 and y = 1', 4, 'Simultaneous equations by elimination', sol_ == {x: 2, y: 1} and 3 * 3 == 9 and 3 * 4 == 12 and 3 * 10 == 30 and 4 * 2 == 8 and 4 * 3 == 12 and 4 * 1 == 4 and 9 + 8 == 17 and 17 * 2 == 34 and 6 + 4 * 1 == 10 and 4 - 3 == 1, '9x + 12y = 30', '8x − 12y = 4', '17x = 34', 'x = 2', '6 + 4y = 10', 'y = 1', '4 − 3 = 1')
    chk('card sc figure: elimination: the two lines meet at (3, 2), the solution drawn for x = 3, y = 2', all(abs(l['m'] * 3 + l['c'] - 2) < 1e-9 for l in fg(4, 'Simultaneous equations by elimination').get('lines', [{'m': 0, 'c': 0}])) and has(4, 'Simultaneous equations by elimination', 'x = 3, y = 2'))
    rr_ = solve(3 * x ** 2 - 12 * x - 6, x)
    st('completing the square: 3x^2 - 12x - 6 = 0 gives x = 2 +- sqrt6', 5, 'Completing the square', set(rr_) == {2 + sqrt(6), 2 - sqrt(6)} and expand((x - 2) ** 2 - 6 - (x ** 2 - 4 * x - 2)) == 0 and (-2) ** 2 == 4 and 2 + 4 == 6, 'x² − 4x − 2 = 0', 'x² − 4x = 2', 'x² − 4x + 4 = 2 + 4', '(x − 2)² = 6', 'x − 2 = ±√6', 'x = 2 ± √6')
    chk('card sc: completing the square example: x^2 + 12x + 36 = 4 + 36, (x + 6)^2 = 40, x = -6 +- 2 sqrt10; the area model has x^2, 6x, 6x and the open corner 36', set(solve(x ** 2 + 12 * x - 4, x)) == {-6 + 2 * sqrt(10), -6 - 2 * sqrt(10)} and 4 + 36 == 40 and (12 // 2) ** 2 == 36 and fg(5, 'Completing the square').get('cells') == ['x²', '6x', '6x', '36'] and fg(5, 'Completing the square').get('open') and has(5, 'Completing the square', 'x² + 12x + 36 = 4 + 36', '(x + 6)² = 40'))
    st('quadratic formula: 2x^2 - 6x + 1 = 0 gives x = (3 +- sqrt7)/2', 5, 'The quadratic formula', (-6) ** 2 - 4 * 2 * 1 == 28 and sqrt(28) == 2 * sqrt(7) and set(solve(2 * x ** 2 - 6 * x + 1, x)) == {(3 + sqrt(7)) / 2, (3 - sqrt(7)) / 2}, 'a = 2, b = −6, c = 1', '36 − 8 = 28', 'x = (6 ± √28)/4', '√28 = 2√7', 'x = (6 ± 2√7)/4', 'x = (3 ± √7)/2')
    st('sketching a quadratic: y = -x^2 + 2x + 8: y-intercept 8, roots -2 and 4, axis 1, vertex (1, 9)', 7, 'Sketching y = ax² + bx + c', set(solve(-x ** 2 + 2 * x + 8, x)) == {-2, 4} and vertex(-x ** 2 + 2 * x + 8) == (1, 9) and R(4 + -2, 2) == 1 and (-x ** 2 + 2 * x + 8).subs(x, 0) == 8 and -1 + 2 + 8 == 9, 'a = −1', 'y = 8', '(x − 4)(x + 2) = 0', 'x = 4 or x = −2', 'x = (4 + (−2)) ÷ 2 = 1', 'y = −1 + 2 + 8 = 9', 'vertex (1, 9)')
    chk('card sc: sketching example y = x^2 - 6x + 8: roots 2 and 4, axis 3, vertex (3, -1), y-intercept 8, and the figure shows these', set(solve(x ** 2 - 6 * x + 8, x)) == {2, 4} and vertex(x ** 2 - 6 * x + 8) == (3, -1) and sorted(p_['at'] for p_ in fg(7, 'Sketching y = ax² + bx + c').get('pts', [])) == [[0, 8], [2, 0], [3, -1], [4, 0]] and has(7, 'Sketching y = ax² + bx + c', 'x-intercepts 2 and 4', 'axis x = 3', 'vertex (3, −1)', 'y-intercept 8'))
    st('exponential equation: 4^x - 6 2^x + 8 = 0 gives x = 1 or x = 2', 9, 'Exponential equations', set(solve(u_ ** 2 - 6 * u_ + 8, u_)) == {2, 4} and expand((u_ - 2) * (u_ - 4) - (u_ ** 2 - 6 * u_ + 8)) == 0 and 4 ** 1 - 6 * 2 ** 1 + 8 == 0 and 4 ** 2 - 6 * 2 ** 2 + 8 == 0, 'u² − 6u + 8 = 0', '(u − 2)(u − 4) = 0', 'u = 2 or u = 4', 'x = 1 or x = 2')
    st('circle: x^2 + y^2 - 2x + 8y - 8 = 0 has centre (1, -4) and radius 5', 11, 'Equation of a circle', expand((x - 1) ** 2 + (y + 4) ** 2 - 25 - (x ** 2 + y ** 2 - 2 * x + 8 * y - 8)) == 0 and 8 + 1 + 16 == 25 and sqrt(25) == 5 and (2 // 2) ** 2 == 1 and (8 // 2) ** 2 == 16, 'x² − 2x + y² + 8y = 8', '= 8 + 1 + 16', '(x − 1)² + (y + 4)² = 25', 'centre (1, −4)', 'radius 5')
    chk('card sc: circle example (x - 2)^2 + (y + 5)^2 = 16: centre (2, -5), radius 4, and the figure shows them', sqrt(16) == 4 and fg(11, 'Equation of a circle').get('pts', [{}, {}, {}])[2].get('at') == [2, -5] and fg(11, 'Equation of a circle').get('segs') == [['C', 'R', 's', '4']] and has(11, 'Equation of a circle', 'centre (2, −5)', 'radius √16 = 4'))
    sl_ = solve([y - (2 * x - 5), x ** 2 + y ** 2 - 10], [x, y])
    st('line and circle: y = 2x - 5 and x^2 + y^2 = 10 meet at (1, -3) and (3, 1)', 11, 'Where a line meets a curve', sorted(sl_) == [(1, -3), (3, 1)] and expand(x ** 2 + (2 * x - 5) ** 2 - 10 - (5 * x ** 2 - 20 * x + 15)) == 0 and expand(5 * (x - 1) * (x - 3) - (5 * x ** 2 - 20 * x + 15)) == 0, 'x² + (2x − 5)² = 10', 'x² + 4x² − 20x + 25 = 10', '5x² − 20x + 15 = 0', 'x² − 4x + 3 = 0', 'x = 1: y = −3', 'x = 3: y = 1', '(1, −3) and (3, 1)')
    sB_ = 10 * _sin(35 * pi / 180) / 7; B1_ = deg(_asin(sB_))
    st('sine rule: A = 35, a = 7, b = 10 gives sin B = 0.8194 and B = 55.0 or 125.0', 12, 'The sine rule', '%.4f' % float(_N(sB_)) == '0.8194' and '%.1f' % B1_ == '55.0' and '%.1f' % (180 - B1_) == '125.0' and 35 + 55 == 90 and 35 + 125 == 160 and 125 < 180, 'sin B/10 = sin 35°/7', 'sin B ≈ 0.8194', 'B ≈ 55.0°', '180° − 55.0° = 125.0°', '35° + 55° = 90°', '35° + 125° = 160°', 'B ≈ 55.0° or 125.0°')
    cC_ = R(7 ** 2 + 8 ** 2 - 13 ** 2, 2 * 7 * 8)
    st('cosine rule: sides 7, 8, 13: cos C = -1/2, C = 120', 12, 'The cosine rule', 49 + 64 - 169 == -56 and 2 * 7 * 8 == 112 and cC_ == R(-1, 2) and round(deg(_acos(cC_)), 6) == 120 and 7 + 8 > 13, '49 + 64 − 169 = −56', '2 × 7 × 8 = 112', 'cos C = −56/112', 'cos C = −1/2', 'C = 120°')
    st('3D problem: box 8, 6, 5: base diagonal 10, tan theta = 1/2, theta = 26.6', 12, 'Area and 3D problems', sqrt(8 ** 2 + 6 ** 2) == 10 and R(5, 10) == R(1, 2) and '%.1f' % deg(_atan(R(1, 2))) == '26.6', '√(8² + 6²) = 10', 'base 10, height 5', 'tan θ = 5/10 = 0.5', 'θ ≈ 26.6°')
    chk('card sc: 3D problem figure: the box has w 8, d 6, h 5, as in the example', [fg(12, 'Area and 3D problems').get(k_, {}).get('v') for k_ in 'wdh'] == [8, 6, 5])
    st('log equation: log2 x + log2 (x + 6) = 4 has the one solution x = 2', 14, 'Log equations and time problems', set(solve(u_ * (u_ + 6) - 16, u_)) == {-8, 2} and 2 ** 4 == 16 and expand((u_ + 8) * (u_ - 2) - (u_ ** 2 + 6 * u_ - 16)) == 0 and [r for r in (-8, 2) if r > 0] == [2], 'x(x + 6) = 2⁴ = 16', 'x² + 6x − 16 = 0', '(x + 8)(x − 2) = 0', 'x = −8 or x = 2', 'x = 2')
    kk_ = symbols('kk_')
    st('several variables: y = kx/z^2, y = 6 at x = 4, z = 2: k = 6, y = 4 at x = 6, z = 3', 16, 'Several variables', solve(Eq(kk_ * 4 / 2 ** 2, 6), kk_) == [6] and 6 * 6 / 3 ** 2 == 4, 'y = kx/z²', '6 = k × 4/2²', 'k = 6', 'y = 6x/z²', 'y = 6 × 6/3²', 'y = 4')
    P3_ = x ** 3 - 4 * x ** 2 + 4 * x
    st('sketching a polynomial: y = x^3 - 4x^2 + 4x = x(x - 2)^2, zeros 0 (single) and 2 (squared), y(1) = 1', 17, 'Sketching polynomials', expand(x * (x - 2) ** 2 - P3_) == 0 and sorted(roots_mult(P3_).items()) == [(0, 1), (2, 2)] and P3_.subs(x, 0) == 0 and P3_.subs(x, 1) == 1 and Poly(P3_, x).LC() > 0, 'y = x(x² − 4x + 4)', 'y = x(x − 2)²', 'x = 0 (single)', 'x = 2 (squared)', 'crosses at 0', 'touches at 2', 'y = 0', 'x = 1: y = 1')
    chk('card sc: polynomial example y = (x + 2)(x - 1)^2: y-intercept 2, and the figure has the zeros -2, 1, 1 and the point (0, 2)', ((x + 2) * (x - 1) ** 2).subs(x, 0) == 2 and fg(17, 'Sketching polynomials').get('curves', [{}])[0].get('z') == [-2, 1, 1] and [0, 2] in [p_['at'] for p_ in fg(17, 'Sketching polynomials').get('pts', [])] and has(17, 'Sketching polynomials', 'y-intercept: 2 × 1 = 2'))
    zs_ = [R(72 - 60, 8), R(75 - 65, 10)]
    sd_ = lambda vs: sqrt(R(sum((q_ - R(sum(vs), len(vs))) ** 2 for q_ in vs), len(vs)))
    st('standard deviation: z = 1.5 and 1, test A is better; the dot plots have mean 4 and sigma 2.9 and 0.8', 18, 'Standard deviation', zs_ == [R(3, 2), 1] and zs_[0] > zs_[1] and '%.1f' % float(sd_([1, 3, 8])) == '2.9' and '%.1f' % float(sd_([3, 4, 5])) == '0.8' and R(1 + 3 + 8, 3) == 4 == R(3 + 4 + 5, 3), '(72 − 60) ÷ 8 = 1.5', '(75 − 65) ÷ 10 = 1', '1.5 > 1', 'Test A is better', 'mean 4', 'σ = 2.9', 'σ = 0.8')
    chk('card sc: standard deviation figures: the dot plots have the values 1, 3, 8 and 3, 4, 5', [sorted(int(k_) for k_ in fg(18, 'Standard deviation', i).get('counts', {})) for i in (0, 1)] == [[1, 3, 8], [3, 4, 5]])
    mm_ = R(18 - 28, 8 - 3)
    st('line of best fit: through (3, 28) and (8, 18): y = -2x + 34 and y = 24 at x = 5', 18, 'Scatter plots and lines of best fit', mm_ == -2 and 28 == -2 * 3 + 34 and 18 == -2 * 8 + 34 and -2 * 5 + 34 == 24, 'm = (18 − 28)/(8 − 3)', 'm = −2', '28 = −2 × 3 + c', 'c = 34', 'y = −2x + 34', 'y = −10 + 34 = 24')
    chk('card sc: scatter example y = 5x + 5: both ends of the line are on it, y = 35 at x = 6 and 80 at x = 15', all(5 * p_[0] + 5 == p_[1] for p_ in fg(18, 'Scatter plots and lines of best fit').get('fit', [[0, 1]])) and 5 * 6 + 5 == 35 and 5 * 15 + 5 == 80 and has(18, 'Scatter plots and lines of best fit', 'x = 6: y = 35', 'x = 15: y = 80'))
    sols_ = [a_ for a_ in (45, 135, 225, 315) if abs(float(_N(2 * _cos(a_ * pi / 180) ** 2 - 1))) < 1e-9]
    st('trigonometric equation: 2 cos^2 x = 1 gives 45, 135, 225, 315', 19, 'Solving trigonometric equations', sols_ == [45, 135, 225, 315] and 180 - 45 == 135 and 180 + 45 == 225 and 360 - 45 == 315 and simplify(sqrt(R(1, 2)) - sqrt(2) / 2) == 0, 'cos² x = 1/2', 'cos x = ±√2/2', '45°', '180° − 45° = 135°', '180° + 45° = 225°', '360° − 45° = 315°')
    chk('card sc: the sine graph figure: the line y = -sqrt2/2 meets y = sin x at 225 and 315', abs(float(_N(_sin(225 * pi / 180) + sqrt(2) / 2))) < 1e-12 and abs(float(_N(_sin(315 * pi / 180) + sqrt(2) / 2))) < 1e-12 and fg(19, 'Solving trigonometric equations').get('at') == [225, 315] and abs(fg(19, 'Solving trigonometric equations').get('hl', 0) + float(sqrt(2) / 2)) < 1e-6)
    st('similar triangles proof: XW = 6, XY = 15, WV = 4: YZ/4 = 15/6, YZ = 10', 108, 'Proving triangles similar', solve(Eq(u_ / 4, R(15, 6)), u_) == [10], 'YZ/WV = XY/XW', 'YZ/4 = 15/6', 'YZ = 10', '△XYZ ~ △XWV (AAA)')
    st('tangents: angle APB = 40: PAB = (180 - 40)/2 = 70, so ACB = 70', 113, 'Chords and tangents', R(180 - 40, 2) == 70, 'PA = PB', '(180° − 40°) ÷ 2', '= 70°', '∠ACB = ∠PAB', '∠ACB = 70°')
    st('division: (x^3 - 2x^2 + 5) / (x - 3) = x^2 + x + 3 remainder 14', 117, 'Dividing polynomials', _pdiv(x ** 3 - 2 * x ** 2 + 5, x - 3, x) == (x ** 2 + x + 3, 14) and expand((x - 3) * (x ** 2 + x + 3) + 14 - (x ** 3 - 2 * x ** 2 + 5)) == 0 and expand(x ** 2 * (x - 3)) == x ** 3 - 3 * x ** 2 and 3 * (x - 3) == 3 * x - 9, 'x³ − 2x² + 0x + 5', 'x²(x − 3) = x³ − 3x²', 'x(x − 3) = x² − 3x', '3(x − 3) = 3x − 9', 'leaves 14', '(x − 3)(x² + x + 3) + 14')
    # figures against the examples on the same card
    cn_ = fg(6, 'Pyramids and cones')
    chk('card sc figure: the cone figure has r = 5, h = 12 and s = 13, as in the example (V = 100 pi, S = 90 pi)', [cn_.get(k_, {}).get('v') for k_ in 'rhs'] == [5, 12, 13] and sqrt(5 ** 2 + 12 ** 2) == 13 and has(6, 'Pyramids and cones', 's = √(25 + 144) = 13 cm', '= 100π cm³', 'S = 25π + 65π = 90π cm²'))
    sm_ = fg(8, 'Similar triangles').get('sides', {})
    chk('card sc figure: the nested triangles have AP = 3, PB = 6, PQ = 4 and BC = 12, as in the example', [sm_.get(k_, {}).get('v') for k_ in ('AP', 'PB', 'PQ', 'BC')] == [3, 6, 4, 12] and has(8, 'Similar triangles', 'AP = 3, PB = 6, PQ = 4', 'AB = 3 + 6 = 9', 'BC = 3 × 4 = 12'))
    vn_ = fg(15, 'Conditional probability').get('n', {'a': 0, 'b': 0, 'ab': 0, 'out': 0})
    chk('card sc figure: the tea and coffee diagram adds to 35 people and the tea circle has 20 (13 + 7)', vn_['a'] + vn_['b'] + vn_['ab'] + vn_['out'] == 35 and vn_['a'] + vn_['ab'] == 20 and vn_['ab'] == 7 and fg(15, 'Conditional probability').get('shade') == 'A' and has(15, 'Conditional probability', '35 people', '20 like tea', '7 of them also like coffee', '7/20'))
    un_ = {k_: R(str(v_)) for k_, v_ in fg(15, 'Union, intersection and complement').get('n', {'a': 0, 'b': 0, 'ab': 0, 'out': 0}).items()}
    chk('card sc figure: the union diagram has P(A) = 0.6, P(B) = 0.3, P(A and B) = 0.2, union 0.7 and outside 0.3', un_['a'] + un_['ab'] == R('0.6') and un_['b'] + un_['ab'] == R('0.3') and un_['ab'] == R('0.2') and un_['a'] + un_['ab'] + un_['b'] == R('0.7') and sum(un_.values()) == 1 and has(15, 'Union, intersection and complement', '0.6 + 0.3 − 0.2 = 0.7'))
    qf_ = fg(18, 'Quartiles and the interquartile range'); qv_ = qf_.get('v', [])
    chk('card sc figure: the nine values have median 10, Q1 = 4.5 and Q3 = 16.5', len(qv_) == 9 and qv_ == sorted(qv_) and qv_[4] == 10 and R(qv_[1] + qv_[2], 2) == R(9, 2) and R(qv_[6] + qv_[7], 2) == R(33, 2) and qf_.get('q') == ['4.5', '10', '16.5'])
    bx_ = (fg(18, 'Box plots and outliers').get('plots') or [{}])[0]
    chk('card sc figure: the box plot has Q1 = 12, Q3 = 22, one outlier 40, and whiskers 6 and 30 inside the limits -3 and 37', bx_.get('v') == [6, 12, 16, 22, 30] and bx_.get('out') == [40] and 22 - 12 == 10 and 22 + R(3, 2) * 10 == 37 and 12 - R(3, 2) * 10 == -3 and -3 <= 6 and 30 <= 37 and 40 > 37 and has(18, 'Box plots and outliers', 'IQR = 10', 'upper limit = 22 + 15 = 37', 'lower limit = 12 − 15 = −3', '40 > 37'))
    chk('card sc: the other new example lines: hexagon 4 x 180 = 720, 120 and 60; 800 x 0.95^2 = 722; tan 150 = -sqrt3/3; 96 gives 48 and 132; P(2) = 0 and P(-1) = -12; the distance 6 from the centre', 4 * 180 == 720 and R(720, 6) == 120 and R(360, 6) == 60 and 70 + 50 == 120 and R(800) * R(95, 100) ** 2 == 722 and simplify(_tan(150 * pi / 180) + sqrt(3) / 3) == 0 and 180 - 150 == 30 and R(96, 2) == 48 and 180 - 48 == 132 and (x ** 3 + x - 10).subs(x, 2) == 0 and (x ** 3 + x - 10).subs(x, -1) == -12 and sqrt(10 ** 2 - 8 ** 2) == 6 and has(8, 'Angle facts', 'angle sum = 4 × 180° = 720°', 'each angle = 120°', 'each exterior angle = 60°') and has(9, 'Exponential graphs and growth', 'N = 800 × 0.95ᵗ', 'N = 722') and has(19, 'The four quadrants', '= −tan 30° = −√3/3') and has(113, 'Angles in a circle', '∠APB = 96° ÷ 2 = 48°', '= 132°') and has(117, 'Remainder and factor theorems', 'P(2) = 8 + 2 − 10 = 0', '−12') and has(113, 'Chords and tangents', '√(10² − 8²) = 6 cm'))
    ic_ = fg(113, 'Intersecting chords and secants')
    chk('card sc figure: the secant figure has MA = 3, AB = 9 and MT = 6, as in the example (MB = 3 + 9 = 12, MT^2 = 36)', ic_.get('lens') == {'MA': '3', 'AB': '9', 'MT': '6'} and 3 + 9 == 12 and 3 * 12 == 36 and sqrt(36) == 6 and has(113, 'Intersecting chords and secants', 'MT² = 3 × 12 = 36', 'MT = 6'))
    # videos
    vs_ = []
    for c in cards:
        for m in re.finditer(r'<a class="vid" href="([^"]*)" target="_blank" rel="noopener"><span aria-hidden="true">▶</span><span><b>(.*?)</b><small>(.*?) · (\d+):(\d\d) · optional, opens YouTube</small></span></a>$', c['detail']): vs_.append((c['unit'], m.group(1), m.group(3), int(m.group(4)) * 60 + int(m.group(5))))
    ids_ = [re.fullmatch(r'https://www\.youtube\.com/watch\?v=([A-Za-z0-9_-]{11})', v[1]) for v in vs_]
    chk('card sc videos: 22 links, one in each of 22 units, each address https://www.youtube.com/watch?v= and 11 characters, no ID twice, no iframe', len(vs_) == 22 and all(ids_) and len({m_.group(1) for m_ in ids_ if m_}) == 22 and len({v[0] for v in vs_}) == 22 and sum(1 for c in cards if c['detail'].count('class="vid"') == 1) == 22 and not any('iframe' in c['detail'] for c in cards))
    chk('card sc videos: the channel is Eddie Woo or Khan Academy and the length is at most 10:00', len(vs_) == 22 and all(v[2] in ('Eddie Woo', 'Khan Academy') and 0 < v[3] <= 600 for v in vs_))
    chk('card sc: 23 cards have a step box of 3 to 6 steps, 54 cards have 57 figures', sum(1 for c in cards if 'class="stepbox"' in c['detail']) == 23 and all(3 <= c['detail'].count('<li>') <= 6 for c in cards if 'class="stepbox"' in c['detail']) and sum(1 for c in cards if 'figs' in c) == 54 and sum(len(c['figs']) for c in cards if 'figs' in c) == 57)
    return out

def run_checks(rows, cards, vals, content_text, html_text, doc_text):
    res = []
    def chk(name, ok, detail=''): res.append((name, bool(ok), detail))
    chk('582 questions in 22 units (ids 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 108, 113, 117, 120), 79 cards (3, 3, 3, 3, 4, 4, 4, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3)', len(rows) == 582 and len(cards) == 79 and UNIT_ORDER == [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 108, 113, 117, 120]
        and [CARD_COUNTS[u] for u in UNIT_ORDER] == [3, 3, 3, 3, 4, 4, 4, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3] and all(sum(1 for c in cards if c['unit'] == u) == CARD_COUNTS[u] for u in UNIT_ORDER))
    bad = [u for u in UNIT_ORDER if {s: sum(1 for e in rows if e['unit'] == u and e['s'] == s) for s in 'ABCD'} != level_counts(u)]
    chk('each unit has A5 B5 C4 D3 (units 1-4, 8 and the 4 Extension units (108, 113, 117, 120)) or A10 B10 C7 D6 (units 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19 and 20)', not bad, 'units %s' % bad)
    chk('one computation per question', len(vals) == len(rows), '%d vs %d' % (len(vals), len(rows)))
    chk('IDs: computed y10-hashId equals the approved id (the text was copied exactly)', all(qid(e) == e['id'] for e in rows), [e['id'] for e in rows if qid(e) != e['id']])
    chk('IDs are unique', len({qid(e) for e in rows}) == len(rows))
    chk('every question has q, a, alts and a hint', all(e.get('q') and e.get('a') and isinstance(e.get('alts'), list) and e.get('h') for e in rows), [e['id'] for e in rows if not e.get('h')])
    chk('questions are in unit order (the PR 1-2 units, then 6, 8, 108, 12, then 9 and 14, then 11, 15 and 16, then 18, then 17, 19 and 20, then 113, 117 and 120)', [e['unit'] for e in rows] == sorted((e['unit'] for e in rows), key=BANK_ORDER.index))
    chk('4 Extension units (108, 113, 117, 120), the last four units in that order, with num Unit 8 Ext, Unit 13 Ext, Unit 17 Ext and Unit 20 Ext; 22 units, 582 questions, 79 cards', EXT_UNITS == (108, 113, 117, 120) and UNIT_ORDER[-4:] == [108, 113, 117, 120] and [u for u in UNIT_ORDER if UNIT_NUMS[u] != 'Unit %d' % u] == [108, 113, 117, 120] and [UNIT_NUMS[u] for u in EXT_UNITS] == ['Unit 8 Ext', 'Unit 13 Ext', 'Unit 17 Ext', 'Unit 20 Ext'] and len(UNIT_ORDER) == 22 and len(rows) == 582 and len(cards) == 79)
    chk('no question text has the tag', all('Core' not in e['q'] and 'Advanced' not in e['q'] for e in rows))
    pairs = list(zip(rows, vals)); typed = [(e, kv) for e, kv in pairs if kv[0] != 'mc']
    bad = [e['id'] for e, (k_, v_) in typed if not same_value(k_, v_, e['a'])]
    chk('sympy: every answer parses back to the computed value', not bad, bad)
    bad = [(e['id'], z) for e, (k_, v_) in typed for z in e['alts'] if not same_value(k_, v_, z)]
    chk('sympy: every alt parses back to the computed value', not bad, bad)
    bad = [(e['id'], z) for e, (k_, v_) in typed for z in e['ok'] if not same_value(k_, v_, z)]
    chk('sympy: every "ok" form parses back to the computed value', not bad, bad)
    bad = [(e['id'], z) for e, (k_, v_) in typed for z in e['no'] if not no_form_ok(k_, v_, z)]
    chk('sympy: every "no" form has a different value, or the right value in a form that is not simplest', not bad, bad)
    wq = [(e, v_) for e, (k_, v_) in pairs if k_ == 'word']
    chk('word question: kind "word", and accept = the computed forms of the word (max, a maximum, ...) without the answer itself', len(wq) == 1 and all(e.get('kind') == 'word' and set(e['accept']) | {e['a']} == word_forms(v_) and e['a'] == v_ for e, v_ in wq))
    yq = [(e, v_) for e, (k_, v_) in pairs if k_ == 'yesno']
    chk('yes/no questions (unit 8 and question 47 of unit 15): kind "word", accept ["y"], the answer is the computed word', len(yq) == 2 and sorted(e['unit'] for e, _ in yq) == [8, 15] and all(e.get('kind') == 'word' and e['accept'] == ['y'] and e['a'] == v_ == 'yes' for e, v_ in yq))
    pq = [(e, v_) for e, (k_, v_) in pairs if k_ == 'pos']
    chk('inside/on/outside question (question 8 of unit 11): kind "word", accept = the computed forms of the word (inside the circle, in) without the answer itself, the answer is the computed word', len(pq) == 1 and pq[0][0]['unit'] == 11 and all(e.get('kind') == 'word' and set(e['accept']) | {e['a']} == pos_forms(v_) and e['a'] == v_ == 'inside' for e, v_ in pq))
    chk('only the seven word questions (maximum, unit 8, question 8 and question 47, questions 22 and 25 of unit 18, and question 34 of unit 19) have kind or accept', all(('kind' in e) == (k_ in ('word', 'yesno', 'pos', 'stw', 'quad')) and ('accept' in e) == (k_ in ('word', 'yesno', 'pos', 'stw', 'quad')) for e, (k_, v_) in pairs) and sum(1 for e in rows if 'kind' in e) == 7)
    qq = [(e, v_) for e, (k_, v_) in pairs if k_ == 'quad']
    chk('word question 34 of unit 19 (the quadrant of 250 degrees): kind "word", the answer is the computed quadrant, and accept + the answer = its computed forms (3, 3rd, third quadrant, Q3, quadrant 3, III)', len(qq) == 1 and all(e['unit'] == 19 and e.get('kind') == 'word' and e['a'] == v_ == 'third' and {z.lower() for z in e['accept']} | {e['a'].lower()} == quad_forms(v_) for e, v_ in qq))
    sq = [(e, v_) for e, (k_, v_) in pairs if k_ == 'stw']
    chk('word questions of unit 18 (22 Maths, 25 extrapolation): kind "word", the answer is the computed word, and accept + the answer = the computed forms of the word', len(sq) == 2 and all(e['unit'] == 18 and e.get('kind') == 'word' and e['a'].lower() == v_.lower() and {z.lower() for z in e['accept']} | {e['a'].lower()} == stw_forms(v_) for e, v_ in sq) and [e['a'] for e, _ in sq] == ['Maths', 'extrapolation'])
    mq = [(e, v_) for e, (k_, v_) in pairs if k_ == 'mc']
    chk('multiple choice: exactly the 17 questions of unit 108, the 2 of unit 14, the 5 of PR 5 (units 11, 15 and 16), the 3 of PR 6 (unit 18), the 4 of PR 7a (units 17, 19 and 20) and the 6 of PR 7b (units 113, 117 and 120) have mc, and no other question does', len(mq) == 37 and all(e['unit'] in (108, 14, 11, 15, 16, 18, 17, 19, 20, 113, 117, 120) for e, _ in mq) and sum(1 for e, _ in mq if e['unit'] == 108) == 17
        and sum(1 for e, _ in mq if e['unit'] in PR5_UNITS) == 5 and sum(1 for e, _ in mq if e['unit'] in PR6_UNITS) == 3 and sum(1 for e, _ in mq if e['unit'] in PR7A_UNITS) == 4 and sum(1 for e, _ in mq if e['unit'] in PR7B_UNITS) == 6 and all(('mc' in e) == (k_ == 'mc') for e, (k_, v_) in pairs))
    chk('multiple choice: 4 different options, a is a letter A-D, empty alts, ok and no, and the keyed option is the computed answer',
        all(isinstance(e['mc'], list) and len(e['mc']) == 4 and len(set(e['mc'])) == 4 and e['a'] in 'ABCD' and len(e['a']) == 1 and e['alts'] == [] and e['ok'] == [] and e['no'] == [] and e['mc']['ABCD'.index(e['a'])] == v_ for e, v_ in mq),
        [e['id'] for e, v_ in mq if e['mc']['ABCD'.index(e['a'])] != v_])
    chk('multiple choice: every hint ends "So the answer is X: <the keyed option>."', all(e['h'].endswith('So the answer is %s: %s.' % (e['a'], e['mc']['ABCD'.index(e['a'])])) for e, _ in mq), [e['id'] for e, _ in mq if not e['h'].endswith('So the answer is %s: %s.' % (e['a'], e['mc']['ABCD'.index(e['a'])]))])
    chk('multiple choice: key counts A4 B4 C5 D4', dict(Counter(e['a'] for e, _ in mq if e['unit'] == 108)) == MC_KEYS, dict(Counter(e['a'] for e, _ in mq if e['unit'] == 108)))
    chk('multiple choice: the 2 questions of unit 14 (40 and 42 of the draft) have keys C and D', sorted(e['a'] for e, _ in mq if e['unit'] == 14) == ['C', 'D'])
    chk('multiple choice (PR 5): questions 10, 20 and 27 of unit 11 have keys C, A and B, question 43 of unit 15 has key D and question 71 of unit 16 has key B (each computed by testing the points, the region or the product xy)',
        [e['a'] for e, _ in mq if e['unit'] == 11] == ['C', 'A', 'B'] and [e['a'] for e, _ in mq if e['unit'] == 15] == ['D'] and [e['a'] for e, _ in mq if e['unit'] == 16] == ['B'])
    chk('multiple choice (PR 6): questions 7, 9 and 16 of unit 18 have keys D, B and C (each computed: the largest sigma, the sign and size of the correlation, the mean below the median)', [e['a'] for e, _ in mq if e['unit'] == 18] == ['D', 'B', 'C'] and [e['q'][:12] for e, _ in mq if e['unit'] == 18] == ['All four dat', 'The scatter ', 'The dot plot'])
    chk('multiple choice (PR 7a): questions 7 and 18 of unit 17, question 35 of unit 19 and question 73 of unit 20 have keys C, B, D and C (each computed: the only polynomial, the touching behaviour of a squared factor, the only negative value, the only equation with two y-values for one x)',
        [e['a'] for e, _ in mq if e['unit'] == 17] == ['C', 'B'] and [e['a'] for e, _ in mq if e['unit'] == 19] == ['D'] and [e['a'] for e, _ in mq if e['unit'] == 20] == ['C'] and [e["q"][:12] for e, _ in mq if e["unit"] in PR7A_UNITS] == ['Which expres', 'What does th', 'Which value ', 'Which equati'])
    chk('multiple choice (PR 7b): questions 11, 12 and 13 of unit 113 have keys A, D and B, question 20 of unit 117 has key D, questions 39 and 47 of unit 120 have keys C and B (each computed: the reason, the congruence test on coordinates, the converse, the zero of the factor, the only option that takes every value once, the only inverse)',
        [e['a'] for e, _ in mq if e['unit'] == 113] == ['A', 'D', 'B'] and [e['a'] for e, _ in mq if e['unit'] == 117] == ['D'] and [e['a'] for e, _ in mq if e['unit'] == 120] == ['C', 'B'] and [e['q'][:12] for e, _ in mq if e['unit'] in PR7B_UNITS] == ['ABCD is a cy', 'PS and PT ar', 'A, B and P a', 'P(x) = x\u00b3 \u2212 ', 'Which functi', 'Which functi'])
    fq = [e for e in rows if 'fig' in e and e['unit'] in OLD_UNITS]
    def fig_ok(e):
        f = e['fig']; fx = expr_back(f['curves'][0]['eq'].split('=')[1])
        qe = expr_back(re.search(r'graph of y = ([^t]+?) to solve', e['q']).group(1).replace(' ', ''))   # the curve named in the question text
        r_ = [z for z in solve(fx, x) if z.is_real]; vy = vertex(fx)[1]
        return (f['t'] == 'grid' and f.get('read') is True and f['need'] == 'R' and len(f['curves']) == 1 and simplify(fx - qe) == 0
                and f['x'][0] < min(r_) and f['x'][1] > max(r_) and f['y'][0] < vy < f['y'][1] and 'l' not in f['curves'][0])
    chk('figure: exactly one PR 1-2 question has a fig, the Year 9 grid of the curve in its own text (roots and vertex inside the range)', len(fq) == 1 and fig_ok(fq[0]), [e['id'] for e in fq])
    nf = [e for e in rows if 'fig' in e and e['unit'] not in OLD_UNITS + PR4_UNITS + PR5_UNITS + PR6_UNITS + PR7A_UNITS + PR7B_UNITS]
    def labels(o):
        if isinstance(o, dict):
            if 'l' in o and isinstance(o['l'], str): yield o
            for v2 in o.values(): yield from labels(v2)
        elif isinstance(o, list):
            for v2 in o: yield from labels(v2)
    def label_ok(e, lb):
        l_ = lb['l']
        if 'v' in lb: return l_ in e['q'] or re.sub(r'^[a-z] = ', '', l_) in e['q']   # a given value is written in the question
        return l_ == '?' or bool(re.fullmatch(r'[A-Za-z\u03b8]', l_)) or l_ in e['q']   # the unknown: "?", its letter, or "x cm" as in the text
    bad = [(e['id'], lb['l']) for e in nf for lb in labels(e['fig']) if not label_ok(e, lb)]
    chk('PR 3 figures: 31 figures with the allowed types, every label copied from the question text (the unknown is "?" or its letter)', len(nf) == 31 and all(e['fig']['t'] in ('solid', 'tri', 'nested', 'quad') for e in nf) and all(e['fig']['need'] == 'H' for e in nf) and not bad, bad)
    sol = [e['fig']['kind'] for e in rows if 'fig' in e and e['fig'].get('t') == 'solid' and e['unit'] not in OLD_UNITS + PR4_UNITS + PR5_UNITS + PR6_UNITS + PR7A_UNITS + PR7B_UNITS]
    chk('PR 3 solids: 7 pyramids, 1 box with diag, 1 cube with diag and base, and the older kinds', Counter(sol) == Counter({'pyramid': 7, 'cyl': 3, 'cone': 4, 'sphere': 1, 'box': 1, 'cube': 1}) and
        sum(1 for e in nf if e['fig'].get('diag')) == 2 and sum(1 for e in nf if e['fig'].get('base')) == 1, Counter(sol))
    # PR 4 figures: the 4 graph questions (17, 26, 51 and 59 of the draft), the curve drawn is the one the answer is read from
    gq = [(e, v_) for e, (k_, v_) in pairs if e['unit'] in PR4_UNITS and 'fig' in e]
    def curve_ok(e, v_):
        f = e['fig']; c_ = f['curves'][0]; q_ = e['q']; r_ = R(v_)
        if f['t'] != 'grid' or f.get('read') is not True or f['need'] != 'R' or len(f['curves']) != 1 or 'l' in c_ or 'Use the graph' not in q_: return False
        if c_['fn'] == 'exp':   # y = k a^x: k at x = 0 and a at x = 1 (k = 1) are the answers read from the graph
            ans_a = 'y = aˣ' in q_; ans_k = 'y = k × 2ˣ' in q_
            return (ans_a and c_['a'] == r_ and 'k' not in c_) or (ans_k and c_['a'] == 2 and c_['k'] == r_)
        if c_['fn'] == 'log':   # y = log_a x (a read from the point (a, 1)) or y = log2 (x - h) (h read from the x-intercept h + 1)
            return ('logₐ x' in q_ and c_['a'] == r_ and c_['h'] == 0) or ('log₂ (x − h)' in q_ and c_['a'] == 2 and c_['h'] == r_)
        return False
    chk('PR 4 figures: exactly 4 graph questions have a grid figure (an exponential or a log curve, read: true, one unlabelled curve, "Use the graph" in the text, the curve is the one of the answer)',
        len(gq) == 4 and all(curve_ok(e, v_) for e, v_ in gq), [e['id'] for e, v_ in gq if not curve_ok(e, v_)])
    for nm_, ok_ in pr5_figure_checks(rows, pairs): chk(nm_, ok_)
    for nm_, ok_ in pr6_figure_checks(rows, pairs): chk(nm_, ok_)
    for nm_, ok_ in pr7a_figure_checks(rows, pairs): chk(nm_, ok_)
    for nm_, ok_ in pr7b_figure_checks(rows, pairs): chk(nm_, ok_)
    for name, ok in card_checks(): chk(name, ok)
    for name, ok in sc_card_checks(cards): chk(name, ok)
    chk('card checks: the 23 step-by-step examples of the Summary cards, each recomputed', sum(1 for nm, ok in sc_card_checks(cards) if ok and nm.startswith('card sc step')) == 23)
    cq = [(c['unit'], c['title']) for c in cards]
    chk('card titles are unique in a unit', len(set(cq)) == len(cq))
    chk('card checks: the worked examples of units 5 and 7 recomputed', all(ok for nm, ok in card_checks() if nm.startswith('card quad')))
    chk('card checks: the worked examples of the 12 PR 5 cards (units 11, 15 and 16) recomputed', sum(1 for nm, ok in card_checks() if ok and nm.startswith('card pr5')) == 12)
    chk('card checks: the worked examples of the 4 PR 6 cards (unit 18) recomputed', sum(1 for nm, ok in card_checks() if ok and nm.startswith('card pr6')) == 4)
    chk('card checks: the worked examples of the 12 PR 7a cards (units 17, 19 and 20) recomputed', sum(1 for nm, ok in card_checks() if ok and nm.startswith('card pr7a')) == 12)
    chk('card checks: the worked examples of the 9 PR 7b cards (units 113, 117 and 120) recomputed', sum(1 for nm, ok in card_checks() if ok and nm.startswith('card pr7b')) == 9)
    chk('card checks: the worked examples of the 11 PR 3 cards that have numbers recomputed (the other 3 have none)', sum(1 for nm, ok in card_checks() if ok and nm.split(':')[0] in ('card cylinder', 'card cone', 'card sphere', 'card enlargement', 'card polygon', 'card similar', 'card midpoints', 'card exact values', 'card sine rule', 'card cosine rule', 'card area')) == 11)
    chk('level names equal Year 9 (index.html COURSES[0])', all(("%s:'%s'" % (k_, v_)) in html_text for k_, v_ in LEVEL_NAMES.items()))
    units = build_units(rows, cards)
    chk('content/y10.js equals the --write output', content_text == content_js(units))
    m = Y10_RE.search(html_text)
    chk('index.html: the y10 version in COURSES = sha256(content/y10.js)[:10]', bool(m) and m.group(2) == version_of(content_text), m.group(2) if m else 'no y10 entry')
    chk('docs/y10-questions-review.md: generated part equals the --write output', MARKER in doc_text and doc_text.split(MARKER, 1)[1].strip() == review_part(rows, cards).split(MARKER, 1)[1].strip())
    return res


def faults(rows, cards, vals, content_text, html_text, doc_text):
    """Deliberate faults, always run in check mode: each must make its named check fail."""
    out = []
    def wrong(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); rs[8]['a'] = '9129.34'; return rs, cs, vs, ct, ht
    def nohint(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); rs[3]['h'] = ''; return rs, cs, vs, ct, ht
    def levels(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); rs[0]['s'] = 'B'; return rs, cs, vs, ct, ht
    def levels7(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i7 = next(i for i, e in enumerate(rs) if e['unit'] == 7); rs[i7]['s'] = 'B'; return rs, cs, vs, ct, ht
    def wrongset(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i5 = next(i for i, e in enumerate(rs) if e['unit'] == 5); rs[i5]['a'] = 'x=0 or x=−9'; return rs, cs, vs, ct, ht
    def wrongineq(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'] == 'Solve x² + 3x − 28 < 0.'); rs[i]['a'] = '−7≤x≤4'; return rs, cs, vs, ct, ht
    def wrongpi(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['unit'] == 6); rs[i + 1]['a'] = '56\u03c0'; return rs, cs, vs, ct, ht
    def wrongdp(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['id'] == 'y10-1hlchwn'); rs[i]['a'] = '7.4'; return rs, cs, vs, ct, ht
    def wrongangle(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['id'] == 'y10-0shrvbs'); rs[i]['a'] = '87.9\u00b0'; return rs, cs, vs, ct, ht
    def wrongkeys(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['unit'] == 108); rs[i]['a'] = 'A'; return rs, cs, vs, ct, ht
    def wrongmc(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['unit'] == 108); rs[i]['mc'][1] = 'SAS'; return rs, cs, vs, ct, ht
    def figlabel(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['id'] == 'y10-11drkdb'); rs[i]['fig']['w']['l'] = '7 cm'; return rs, cs, vs, ct, ht
    def wrongsci(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['id'] == qid({'q': 'Write 0.000 308 in scientific notation.'})); rs[i]['a'] = '3.08 \u00d7 10\u207b\u00b3'; return rs, cs, vs, ct, ht
    def wrongbetween(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('3ˣ = 200.')); rs[i]['a'] = '3 and 4'; return rs, cs, vs, ct, ht
    def wrongcurve(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('The graph shows y = aˣ')); rs[i]['fig']['curves'][0]['a'] = 2; return rs, cs, vs, ct, ht
    def wrongmc14(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('Which statement means the same as 4³ = 64')); rs[i]['a'] = 'A'; return rs, cs, vs, ct, ht
    def wrongcircle(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('Write the equation of the circle with centre (\u22123, 2)')); rs[i]['a'] = '(x \u2212 3)\u00b2 + (y \u2212 2)\u00b2 = 25'; return rs, cs, vs, ct, ht
    def wrongprob(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('A letter is chosen at random from the word STATISTICS')); rs[i]['a'] = '3/10'; return rs, cs, vs, ct, ht
    def wrongformula(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('y is inversely proportional to x, and y = 15 when x = 4')); rs[i]['a'] = 'y=60x'; return rs, cs, vs, ct, ht
    def wrongmc11(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('Which point is in the region y > 2x + 1?')); rs[i]['a'] = 'A'; return rs, cs, vs, ct, ht
    def wrongregion(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('The line in the graph is y = x + 1.')); rs[i]['fig']['shade'][0]['side'] = 'above'; return rs, cs, vs, ct, ht
    def wronghyp(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['q'].startswith('The graph shows y = a/x. Use')); rs[i]['fig']['curves'][0]['a'] = 2; return rs, cs, vs, ct, ht
    def f18(prefix, edit):
        def mut(rs, cs, vs, ct, ht):
            rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['unit'] == 18 and e['q'].startswith(prefix)); edit(rs[i]); return rs, cs, vs, ct, ht
        return mut
    def f7(prefix, edit):
        def mut(rs, cs, vs, ct, ht):
            rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['unit'] in PR7A_UNITS and e['q'].startswith(prefix)); edit(rs[i]); return rs, cs, vs, ct, ht
        return mut
    def f7b(prefix, edit):
        def mut(rs, cs, vs, ct, ht):
            rs = copy.deepcopy(rs); i = next(i for i, e in enumerate(rs) if e['unit'] in PR7B_UNITS and e['q'].startswith(prefix)); edit(rs[i]); return rs, cs, vs, ct, ht
        return mut
    ANS = 'sympy: every answer parses back to the computed value'
    MCK = 'multiple choice: 4 different options, a is a letter A-D, empty alts, ok and no, and the keyed option is the computed answer'
    P7B = lambda pre: next(n for n, _ in pr7b_figure_checks(rows, list(zip(rows, vals))) if n.startswith(pre))
    P7 = lambda pre: next(n for n, _ in pr7a_figure_checks(rows, list(zip(rows, vals))) if n.startswith(pre))
    def fsc(u, ti, edit):   # a deliberate fault in one Summary card (y10-summary-cards)
        def mut(rs, cs, vs, ct, ht):
            cs = copy.deepcopy(cs); c = next(c for c in cs if c['unit'] == u and c['title'] == ti); edit(c); return rs, cs, vs, ct, ht
        return mut
    def dsub(a, b):
        def edit(c): assert a in c['detail'], a; c['detail'] = c['detail'].replace(a, b)
        return edit
    SCN = lambda pre: next(n for n, _ in sc_card_checks(cards) if n.startswith(pre))
    def stale(rs, cs, vs, ct, ht):
        return rs, cs, vs, ct, Y10_RE.sub(lambda m: m.group(1) + '0123456789' + m.group(3), ht)
    def retext(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); rs[0]['q'] = rs[0]['q'].replace('35%', '36%'); return rs, cs, vs, ct, ht
    for name, mut, expect in [('a wrong answer', wrong, 'sympy: every answer parses back to the computed value'),
                              ('a missing hint', nohint, 'every question has q, a, alts and a hint'),
                              ('a wrong level count', levels, 'each unit has A5 B5 C4 D3 (units 1-4, 8 and the 4 Extension units (108, 113, 117, 120)) or A10 B10 C7 D6 (units 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19 and 20)'),
                              ('a wrong level count in unit 7', levels7, 'each unit has A5 B5 C4 D3 (units 1-4, 8 and the 4 Extension units (108, 113, 117, 120)) or A10 B10 C7 D6 (units 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19 and 20)'),
                              ('a wrong multiple of pi (unit 6)', wrongpi, 'sympy: every answer parses back to the computed value'),
                              ('an answer with the wrong number of decimal places (unit 12)', wrongdp, 'sympy: every answer parses back to the computed value'),
                              ('a wrong angle (unit 12)', wrongangle, 'sympy: every answer parses back to the computed value'),
                              ('a wrong key count in unit 108', wrongkeys, 'multiple choice: key counts A4 B4 C5 D4'),
                              ('a keyed option that is not the computed answer (unit 108)', wrongmc, 'multiple choice: 4 different options, a is a letter A-D, empty alts, ok and no, and the keyed option is the computed answer'),
                              ('a figure label not in the question text (unit 6)', figlabel, 'PR 3 figures: 31 figures with the allowed types, every label copied from the question text (the unknown is "?" or its letter)'),
                              ('a wrong solution set (unit 5)', wrongset, 'sympy: every answer parses back to the computed value'),
                              ('a wrong inequality (unit 7)', wrongineq, 'sympy: every answer parses back to the computed value'),
                              ('a wrong power of 10 in scientific notation (unit 9)', wrongsci, 'sympy: every answer parses back to the computed value'),
                              ('a wrong pair of consecutive numbers (unit 9)', wrongbetween, 'sympy: every answer parses back to the computed value'),
                              ('an exponential curve that is not the one of the answer (unit 9)', wrongcurve, 'PR 4 figures: exactly 4 graph questions have a grid figure (an exponential or a log curve, read: true, one unlabelled curve, "Use the graph" in the text, the curve is the one of the answer)'),
                              ('a wrong multiple-choice key in unit 14', wrongmc14, 'multiple choice: the 2 questions of unit 14 (40 and 42 of the draft) have keys C and D'),
                              ('a circle with a wrong sign (unit 11)', wrongcircle, 'sympy: every answer parses back to the computed value'),
                              ('a wrong probability (unit 15)', wrongprob, 'sympy: every answer parses back to the computed value'),
                              ('a wrong formula for an inverse proportion (unit 16)', wrongformula, 'sympy: every answer parses back to the computed value'),
                              ('a wrong multiple-choice key in unit 11', wrongmc11, 'multiple choice: 4 different options, a is a letter A-D, empty alts, ok and no, and the keyed option is the computed answer'),
                              ('a shaded region on the wrong side of the line (unit 11)', wrongregion, 'PR 5 figure 20: shaded below the dashed line y = x + 1 (the line of the question), the line dashed'),
                              ('a hyperbola that is not the one of the answer (unit 11)', wronghyp, 'PR 5 figure 9: one unlabelled hyperbola y = a/x with a = the answer, "Use the graph" in the text, through (1, 3) and (3, 1)'),
                              ('a sample standard deviation instead of sigma (unit 18)', f18('Find the standard deviation of 5, 7, 7, 9, 12', lambda e: e.update(a='2.6')), 'sympy: every answer parses back to the computed value'),
                              ('a lower quartile that includes the median (unit 18)', f18('Find the lower quartile of 3, 5, 8, 9', lambda e: e.update(a='6.5')), 'sympy: every answer parses back to the computed value'),
                              ('a wrong outlier limit (unit 18)', f18('An outlier is a value more than 1.5', lambda e: e.update(a='44')), 'sympy: every answer parses back to the computed value'),
                              ('a wrong multiple-choice key in unit 18', f18('All four data sets', lambda e: e.update(a='C')), 'multiple choice: 4 different options, a is a letter A-D, empty alts, ok and no, and the keyed option is the computed answer'),
                              ('a wrong word answer (unit 18)', f18('A student scored 71 in Maths', lambda e: e.update(a='English')), 'sympy: every answer parses back to the computed value'),
                              ('a box plot with its median moved (unit 18)', f18('The box plot shows the ages', lambda e: e['fig']['plots'][0]['v'].__setitem__(2, 40)), PR6_BOX),
                              ('a box plot whose whisker is outside the outlier limit (unit 18)', f18('The box plot shows the marks', lambda e: e['fig']['plots'][0]['v'].__setitem__(0, 25)), PR6_BOX),
                              ('a line of best fit that is not the answer (unit 18)', f18('The scatter plot shows the hours of study', lambda e: e['fig'].update(fit=[[0, 40], [10, 80]])), PR6_SCAT),
                              ('a scatter point off its grid crossing (unit 18)', f18('The scatter plot shows the temperature', lambda e: e['fig']['pts'].__setitem__(0, [11, 70])), PR6_SCAT),
                              ('a trigonometric equation with a solution missing (unit 19)', f7('Solve cos x = 1/2 for', lambda e: e.update(a='x=60\u00b0')), ANS),
                              ('a wrong sign in a quadrant (unit 19)', f7('Write sin 200\u00b0 as', lambda e: e.update(a='sin 20\u00b0')), ANS),
                              ('a degree answer where radians are asked (unit 19)', f7('Solve 2 cos x + 1 = 0', lambda e: e.update(a='x=120\u00b0 or x=240\u00b0')), ANS),
                              ('a wrong word answer, the quadrant of 250 degrees (unit 19)', f7('Which quadrant is the angle', lambda e: e.update(a='second')), ANS),
                              ('a range without its end point (unit 20)', f7('Find the range of y = x\u00b2 + 3.', lambda e: e.update(a='y>3')), ANS),
                              ('a domain with the wrong letter (unit 20)', f7('Find the domain of y = \u221a(x \u2212 6).', lambda e: e.update(a='y\u22656')), ANS),
                              ('a wrong expansion (unit 17)', f7('Expand and simplify (x + 2)', lambda e: e.update(a='x\u00b3\u2212x\u00b2+2x+8')), ANS),
                              ('a factorised answer that is not fully factorised (unit 17)', f7('Factorise x\u00b3 \u2212 9x completely.', lambda e: e.update(a='x(x\u00b2\u22129)')), ANS),
                              ('an inequality that loses x not equal to 1 (unit 17)', f7('Solve (x \u2212 1)\u00b2(x + 3) > 0.', lambda e: e.update(a='x>\u22123')), ANS),
                              ('a wrong multiple-choice key in unit 17', f7('Which expression is a polynomial?', lambda e: e.update(a='A')), MCK),
                              ('a wrong multiple-choice key in unit 20', f7('Which equation is not a function?', lambda e: e.update(a='B')), MCK),
                              ('a polynomial curve with a zero moved (unit 17)', f7('Use the graph of y = x\u00b3 \u2212 4x', lambda e: e['fig']['curves'][0]['z'].__setitem__(2, 3)), P7('PR 7a figure 17:')),
                              ('a sketch whose curve does not pass through the given point (unit 17)', f7('The sketch shows the graph of y = a(x + 2)', lambda e: e['fig']['curves'][0].update(a=1)), P7('PR 7a figure 22:')),
                              ('a trigonometric graph that is not the one of the answer (unit 19)', f7('The graph shows y = a sin x + c.', lambda e: e['fig']['curves'][0].update(a=2)), P7('PR 7a figure 57:')),
                              ('the point P of the unit circle at the wrong angle (unit 19)', f7('P is the point on the unit circle', lambda e: e['fig']['pts'].update(P=100)), P7('PR 7a figure 42:')),
                              ('a parabola that is not the one of the range question (unit 20)', f7('Use the graph of y = f(x) to find the range', lambda e: e['fig']['curves'][0].update(eq='y=x^2-2x-1')), P7('PR 7a figure 86:')),
                              ('the angle at the centre not halved (unit 113)', f7b('O is the centre of the circle and \u2220AOB = 124', lambda e: e.update(a='124\u00b0')), ANS),
                              ('a wrong length from intersecting chords, the product not divided (unit 113)', f7b('Two chords, AB and CD', lambda e: e.update(a='24')), ANS),
                              ('a wrong multiple-choice key in unit 113 (the congruence test)', f7b('PS and PT are tangents to a circle with centre O', lambda e: e.update(a='C')), MCK),
                              ('a figure label that does not match its point (unit 113)', f7b('AB is a diameter of the circle and', lambda e: e['fig']['on'].update(P=70)), P7B('PR 7b figure 1:')),
                              ('a tangent that does not touch the circle at the right angle (unit 113)', f7b('PS and PT are tangents to a circle, and', lambda e: e['fig']['pts'].update(P=['tl', 'S', 1.5])), P7B('PR 7b figure 7:')),
                              ('a right angle that is not 90 degrees (unit 113)', f7b('A circle has centre O and radius 13', lambda e: e['fig']['on'].update(B=330)), P7B('PR 7b figure 6:')),
                              ('a remainder with the wrong sign (unit 117)', f7b('Find the remainder when 2x\u00b3 + x\u00b2 \u2212 4', lambda e: e.update(a='5')), ANS),
                              ('a factorised answer that is not fully factorised (unit 117)', f7b('Factorise x\u00b3 \u2212 7x + 6 completely.', lambda e: e.update(a='(x\u22121)(x\u00b2+x\u22126)')), ANS),
                              ('a solution missing (unit 117)', f7b('Solve x\u2074 \u2212 x\u00b3', lambda e: e.update(a='x=1, x=\u22121 or x=3')), ANS),
                              ('a wrong multiple-choice key in unit 117 (the factor)', f7b('P(x) = x\u00b3 \u2212 4x\u00b2 + x + 6.', lambda e: e.update(a='A')), MCK),
                              ('an inverse that is not an inverse (unit 120)', f7b('f(x) = 3x \u2212 4. Find the inverse', lambda e: e.update(a='y=x/3+4')), ANS),
                              ('a domain that loses its end point (unit 120)', f7b('f(x) = \u221ax and g(x) = x \u2212 4.', lambda e: e.update(a='x>4')), ANS),
                              ('the root that the domain rules out (unit 120)', f7b('f(x) = x\u00b2 \u2212 4x + 7 has the domain', lambda e: e.update(a='\u22121')), ANS),
                              ('a wrong multiple-choice key in unit 120 (the inverse of 3 to the power x)', f7b('Which function is the inverse of y = 3', lambda e: e.update(a='A')), MCK),
                              ('a wrong final answer in a step-by-step example (compound interest)', fsc(1, 'Compound interest, any period', dsub('A = $3514.98', 'A = $3515.98')), SCN('card sc step: compound interest')),
                              ('a wrong line in the middle of a step-by-step example (elimination)', fsc(4, 'Simultaneous equations by elimination', dsub('17x = 34', '17x = 36')), SCN('card sc step: elimination: 3x')),
                              ('a figure number that does not match the example (cone slant height)', fsc(6, 'Pyramids and cones', lambda c: c['figs'][0]['s'].update(v=14, l='14')), SCN('card sc figure: the cone')),
                              ('a figure number that does not match the example (tea and coffee Venn)', fsc(15, 'Conditional probability', lambda c: c['figs'][0]['n'].update(a=14)), SCN('card sc figure: the tea')),
                              ('a quartile that is not the median of its half (unit 18)', fsc(18, 'Quartiles and the interquartile range', lambda c: c['figs'][0].update(q=['5', '10', '16.5'])), SCN('card sc figure: the nine')),
                              ('a line of best fit end that is off the line (unit 18)', fsc(18, 'Scatter plots and lines of best fit', lambda c: c['figs'][0].update(fit=[[2, 15], [10, 56]])), SCN('card sc: scatter example')),
                              ('a video address with 10 characters instead of 11', fsc(1, 'Compound interest, any period', dsub('v=FZBxvzAaGy4', 'v=FZBxvzAaGy')), SCN('card sc videos: 22 links')),
                              ('a video ID used twice', fsc(2, 'Rationalise the denominator', dsub('v=altB_OEHu08', 'v=FZBxvzAaGy4')), SCN('card sc videos: 22 links')),
                              ('a video that is a long one (more than 10 minutes)', fsc(1, 'Compound interest, any period', dsub('8:54', '12:54')), SCN('card sc videos: the channel')),
                              ('an embedded video (iframe)', fsc(1, 'Compound interest, any period', lambda c: c.update(detail=c['detail'] + '<iframe src="https://www.youtube.com/embed/FZBxvzAaGy4"></iframe>')), SCN('card sc videos: 22 links')),
                              ('a stale version', stale, 'index.html: the y10 version in COURSES = sha256(content/y10.js)[:10]'),
                              ('a changed question text', retext, 'IDs: computed y10-hashId equals the approved id (the text was copied exactly)')]:
        rs, cs, vs, ct, ht = mut(rows, cards, vals, content_text, html_text)
        failed = [n for n, ok, _ in run_checks(rs, cs, vs, ct, ht, doc_text) if not ok]
        out.append((name, expect in failed))
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    rows, cards = load_bank()
    vals = compute_vals(rows)
    units = build_units(rows, cards)
    if '--write' in sys.argv:
        text = content_js(units)
        os.makedirs(os.path.dirname(CONTENT), exist_ok=True)
        with open(CONTENT, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
        html = read(HTML); html2, nsub = Y10_RE.subn(lambda m: m.group(1) + version_of(text) + m.group(3), html)
        assert nsub == 1, 'no y10 entry in COURSES'
        with open(HTML, 'w', encoding='utf-8', newline='\n') as f: f.write(html2)
        old = read(DOC); head = old.split(MARKER, 1)[0] if MARKER in old else DOC_HEAD
        with open(DOC, 'w', encoding='utf-8', newline='\n') as f: f.write(head + review_part(rows, cards) + '\n')
        print('wrote content/y10.js (version %s), index.html and docs/y10-questions-review.md' % version_of(text))
    src_html = open(sys.argv[1], encoding='utf-8').read() if len(sys.argv) > 1 and sys.argv[1].endswith('.html') else read(HTML)   # run-all passes the page under test
    res = run_checks(rows, cards, vals, read(CONTENT), src_html, read(DOC))
    bad = 0
    for name, ok, detail in res:
        if not ok: bad += 1; print('FAIL', name, '-', detail)
    print('%d checks, %d failed' % (len(res), bad))
    fl = faults(rows, cards, vals, read(CONTENT), src_html, read(DOC))
    for name, caught in fl:
        if not caught: bad += 1; print('FAULT NOT CAUGHT:', name)
    print('deliberate faults caught: %d of %d' % (sum(1 for _, c in fl if c), len(fl)))
    total = len(res) + len(fl)
    print('RESULT %d/%d' % (total - bad, total))
    sys.exit(1 if bad else 0)
