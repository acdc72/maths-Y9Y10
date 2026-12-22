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
from sympy import (Rational, Integer, Symbol, symbols, sqrt, log, expand, simplify, solve, Eq, cancel, together, floor, Poly,
                   factor, expand_log, N as Nf, nsimplify, S, FiniteSet, Union, Intersection, Lt, Le, Gt, Ge,
                   pi, sin, cos, tan, asin, acos, atan, ceiling)
from sympy.solvers.inequalities import solve_univariate_inequality
from sympy import Interval, oo
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 'y10.js')
DOC = os.path.join(ROOT, 'docs', 'y10-questions-review.md')
R = Rational
x, y, a, b, k, n, t, u, v, w, p, c = symbols('x y a b k n t u v w p c')
SYMS = {s.name: s for s in [x, y, a, b, k, n, t, u, v, w, p, c]}
MINUS = '\u2212'
SUPS = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
UNITS_TITLES = {1: 'Consumer arithmetic', 2: 'Review of surds', 3: 'Algebra review', 4: 'Lines and linear equations',
                5: 'Quadratic equations', 6: 'Surface area and volume', 7: 'The parabola', 8: 'Review of congruence and similarity',
                9: 'Indices, exponentials and logarithms 1', 12: 'Further trigonometry', 14: 'Indices, exponentials and logarithms 2',
                108: 'Extension: Congruence and similarity proofs'}   # unit id = ICE-EM Year 10 chapter number (108: owner decision)
UNIT_ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 14, 108]   # the order of units in content/y10.js
BANK_ORDER = [1, 2, 3, 4, 5, 7, 6, 8, 108, 12, 9, 14]   # the order of the questions in BANK_JSONL (PR 1-2 data, then PR 3 data, then PR 4 data)
OLD_UNITS = (1, 2, 3, 4, 5, 7)
EXT_UNITS = (108,)
UNIT_NUMS = {u: 'Unit %d' % u for u in UNIT_ORDER}; UNIT_NUMS[108] = 'Unit 8 Ext'
CARD_COUNTS = {1: 3, 2: 3, 3: 3, 4: 3, 5: 4, 6: 4, 7: 4, 8: 3, 9: 4, 12: 4, 14: 4, 108: 3}
LEVEL_COUNTS = {'A': 5, 'B': 5, 'C': 4, 'D': 3}   # units 1-4, 8 and 108
LEVEL_COUNTS_BIG = {'A': 10, 'B': 10, 'C': 7, 'D': 6}   # units 5, 6, 7, 9, 12 and 14
def level_counts(u): return LEVEL_COUNTS_BIG if u in (5, 6, 7, 9, 12, 14) else LEVEL_COUNTS
MC_KEYS = {'A': 4, 'B': 4, 'C': 5, 'D': 4}   # the key counts of the 17 multiple-choice questions of unit 108
PR4_UNITS = (9, 14)   # PR 4 (y10-exp-log): 66 questions (33 + 33), 8 cards; unit 14 has 2 multiple-choice questions (keys C and D), and 4 graph figures are in these units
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
'''


# ============================================================================ the independent computation (val)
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
]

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
    t = re.sub(r'^[A-Za-zΔθ]{1,2}=', '', t)
    t = re.sub(r'(km/h|m/s)$', '', t).replace('\u00b0', '')
    t = re.sub(r'[a-zA-Z²³]+$', '', t).rstrip('%')
    return R(t)

def expr_back(s, evaluate=True):
    t = clean(s).replace('×', '*').replace('÷', '/')
    t = re.sub(r'\s*(cm²|cm|units)$', '', t)
    t = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '**' + m.group(0).translate(SUPS), t)
    t = re.sub(r'√(\d+)', r'sqrt(\1)', t)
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
    t = re.sub(r'(cm²|cm³|cm|m²|m³|m)$', '', t).replace('π', 'pi')
    t = re.sub(r'(\d)(?=pi)', r'\1*', t)
    return parse_expr(t, transformations=TR)

def dp_text(s, deg):
    """(value, decimal places written) of a rounded number or angle: units and 'x =' stripped; None if it is not a plain number."""
    t = clean(s).replace(' ', '').replace('$', ''); t = re.sub(r'^[A-Za-zθ]{1,2}=', '', t)
    t = t.rstrip('°') if deg else re.sub(r'[a-zA-Z²³]+$', '', t)
    m = re.fullmatch(r'(-?\d+)(?:\.(\d+))?', t)
    return (R(t), len(m.group(2) or '')) if m else None

def word_forms(w):
    return {w, w[:3], 'a ' + w, w + ' turning point', 'a ' + w + ' turning point'}


def same_value(kind, val, s):
    """Parse the answer text `s` back and compare it with the computed value."""
    try:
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
        if kind == 'ineq':
            t = clean(s).replace('≤', '<=').replace('≥', '>=').replace(' ', '')
            return parse_expr(t, local_dict=dict(SYMS)).as_set() == val
        if kind == 'letter':
            return re.sub(r'^(at|angle)\s*', '', s.strip(), flags=re.I).upper() == val
    except Exception:
        return False
    return False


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
def card_checks():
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
    chk('card cone: r = 12, h = 5: s = 13, S = 144 pi + 156 pi = 300 pi', sqrt(12 ** 2 + 5 ** 2) == 13 and pi * 12 ** 2 == 144 * pi and pi * 12 * 13 == 156 * pi and 144 * pi + 156 * pi == 300 * pi)
    chk('card sphere: r = 2: V = 32 pi / 3 and S = 16 pi', R(4, 3) * pi * 2 ** 3 == R(32, 3) * pi and 4 * pi * 2 ** 2 == 16 * pi)
    chk('card enlargement: k = 2 gives area x 4 and volume x 8', 2 ** 2 == 4 and 2 ** 3 == 8)
    chk('card polygon: regular hexagon: angle sum 720, each angle 120, each exterior angle 60', (6 - 2) * 180 == 720 and R(720, 6) == 120 and R(360, 6) == 60)
    chk('card similar: AP = 3, AB = 9, PQ = 4: k = 3 and BC = 12', R(9, 3) == 3 and 3 * 4 == 12)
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
    return out


# ============================================================================ build
def load_bank():
    rows = [json.loads(l) for l in BANK_JSONL.strip().split('\n')]
    cards = [json.loads(l) for l in CARDS_JSONL.strip().split('\n')]
    return rows, cards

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

HEADER = ('// Year 10 course content: docs/courses-design.md part 6 (PR 1 y10-shell, PR 2 y10-quadratics, PR 3 y10-measure-trig, PR 4 y10-exp-log). Loaded by index.html only when the\n'
          '// course is chosen (COURSES entry \'y10\', with this file\'s content hash as its version). GENERATED by\n'
          '// tests/sympy_y10_bank.py --write: do not edit by hand. Every answer and alt is computed with sympy there.\n')

def build_units(rows, cards):
    units = []
    for uid in UNIT_ORDER:
        u_ = {'id': uid, 'num': UNIT_NUMS[uid], 'title': UNITS_TITLES[uid]}
        if uid in EXT_UNITS: u_['ext'] = True
        units.append({**u_,
                      'concepts': [{'icon': c['icon'], 'title': c['title'], 'summary': c['summary'], 'detail': c['detail']} for c in cards if c['unit'] == uid],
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

DOC_HEAD = """# Year 10 questions review (Chapters 1-9, 12 and 14, PRs 1-4 "y10-shell", "y10-quadratics", "y10-measure-trig", "y10-exp-log")

Source: our own questions and Summary cards. ICE-EM Year 10 Chapters 1-9, 12 and 14 are used for topics only (no textbook text is
copied). The owner approved the content on 2026-12-20. The tags Core and Advanced are for documents only: they are never
shown on screen. Every answer is computed by `tests/sympy_y10_bank.py` with sympy (the only source of
`content/y10.js`); IDs are `y10-` + hashId("y10|" + question text). This part is written by hand; the part below the marker is
generated by `python tests/sympy_y10_bank.py --write` and must not be edited.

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


def run_checks(rows, cards, vals, content_text, html_text, doc_text):
    res = []
    def chk(name, ok, detail=''): res.append((name, bool(ok), detail))
    chk('300 questions in 12 units (ids 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 14, 108), 42 cards (3, 3, 3, 3, 4, 4, 4, 3, 4, 4, 4, 3)', len(rows) == 300 and len(cards) == 42 and UNIT_ORDER == [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 14, 108]
        and [CARD_COUNTS[u] for u in UNIT_ORDER] == [3, 3, 3, 3, 4, 4, 4, 3, 4, 4, 4, 3] and all(sum(1 for c in cards if c['unit'] == u) == CARD_COUNTS[u] for u in UNIT_ORDER))
    bad = [u for u in UNIT_ORDER if {s: sum(1 for e in rows if e['unit'] == u and e['s'] == s) for s in 'ABCD'} != level_counts(u)]
    chk('each unit has A5 B5 C4 D3 (units 1-4, 8 and 108) or A10 B10 C7 D6 (units 5, 6, 7, 9, 12 and 14)', not bad, 'units %s' % bad)
    chk('one computation per question', len(vals) == len(rows), '%d vs %d' % (len(vals), len(rows)))
    chk('IDs: computed y10-hashId equals the approved id (the text was copied exactly)', all(qid(e) == e['id'] for e in rows), [e['id'] for e in rows if qid(e) != e['id']])
    chk('IDs are unique', len({qid(e) for e in rows}) == len(rows))
    chk('every question has q, a, alts and a hint', all(e.get('q') and e.get('a') and isinstance(e.get('alts'), list) and e.get('h') for e in rows), [e['id'] for e in rows if not e.get('h')])
    chk('questions are in unit order (the PR 1-2 units, then 6, 8, 108, 12, then 9 and 14)', [e['unit'] for e in rows] == sorted((e['unit'] for e in rows), key=BANK_ORDER.index))
    chk('only unit 108 is an Extension unit, and its num is Unit 8 Ext', EXT_UNITS == (108,) and [u for u in UNIT_ORDER if UNIT_NUMS[u] != 'Unit %d' % u] == [108] and UNIT_NUMS[108] == 'Unit 8 Ext')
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
    chk('yes/no question (unit 8): kind "word", accept ["y"], the answer is the computed word', len(yq) == 1 and all(e.get('kind') == 'word' and e['accept'] == ['y'] and e['a'] == v_ == 'yes' for e, v_ in yq))
    chk('only the two word questions have kind or accept', all(('kind' in e) == (k_ in ('word', 'yesno')) and ('accept' in e) == (k_ in ('word', 'yesno')) for e, (k_, v_) in pairs))
    mq = [(e, v_) for e, (k_, v_) in pairs if k_ == 'mc']
    chk('multiple choice: exactly the 17 questions of unit 108 and the 2 of unit 14 have mc, and no other question does', len(mq) == 19 and all(e['unit'] in (108, 14) for e, _ in mq) and sum(1 for e, _ in mq if e['unit'] == 108) == 17 and all(('mc' in e) == (k_ == 'mc') for e, (k_, v_) in pairs))
    chk('multiple choice: 4 different options, a is a letter A-D, empty alts, ok and no, and the keyed option is the computed answer',
        all(isinstance(e['mc'], list) and len(e['mc']) == 4 and len(set(e['mc'])) == 4 and e['a'] in 'ABCD' and len(e['a']) == 1 and e['alts'] == [] and e['ok'] == [] and e['no'] == [] and e['mc']['ABCD'.index(e['a'])] == v_ for e, v_ in mq),
        [e['id'] for e, v_ in mq if e['mc']['ABCD'.index(e['a'])] != v_])
    chk('multiple choice: every hint ends "So the answer is X: <the keyed option>."', all(e['h'].endswith('So the answer is %s: %s.' % (e['a'], e['mc']['ABCD'.index(e['a'])])) for e, _ in mq), [e['id'] for e, _ in mq if not e['h'].endswith('So the answer is %s: %s.' % (e['a'], e['mc']['ABCD'.index(e['a'])]))])
    chk('multiple choice: key counts A4 B4 C5 D4', dict(Counter(e['a'] for e, _ in mq if e['unit'] == 108)) == MC_KEYS, dict(Counter(e['a'] for e, _ in mq if e['unit'] == 108)))
    chk('multiple choice: the 2 questions of unit 14 (40 and 42 of the draft) have keys C and D', sorted(e['a'] for e, _ in mq if e['unit'] == 14) == ['C', 'D'])
    fq = [e for e in rows if 'fig' in e and e['unit'] in OLD_UNITS]
    def fig_ok(e):
        f = e['fig']; fx = expr_back(f['curves'][0]['eq'].split('=')[1])
        qe = expr_back(re.search(r'graph of y = ([^t]+?) to solve', e['q']).group(1).replace(' ', ''))   # the curve named in the question text
        r_ = [z for z in solve(fx, x) if z.is_real]; vy = vertex(fx)[1]
        return (f['t'] == 'grid' and f.get('read') is True and f['need'] == 'R' and len(f['curves']) == 1 and simplify(fx - qe) == 0
                and f['x'][0] < min(r_) and f['x'][1] > max(r_) and f['y'][0] < vy < f['y'][1] and 'l' not in f['curves'][0])
    chk('figure: exactly one PR 1-2 question has a fig, the Year 9 grid of the curve in its own text (roots and vertex inside the range)', len(fq) == 1 and fig_ok(fq[0]), [e['id'] for e in fq])
    nf = [e for e in rows if 'fig' in e and e['unit'] not in OLD_UNITS + PR4_UNITS]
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
    sol = [e['fig']['kind'] for e in rows if 'fig' in e and e['fig'].get('t') == 'solid' and e['unit'] not in OLD_UNITS + PR4_UNITS]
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
    for name, ok in card_checks(): chk(name, ok)
    cq = [(c['unit'], c['title']) for c in cards]
    chk('card titles are unique in a unit', len(set(cq)) == len(cq))
    chk('card checks: the worked examples of units 5 and 7 recomputed', all(ok for nm, ok in card_checks() if nm.startswith('card quad')))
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
    def stale(rs, cs, vs, ct, ht):
        return rs, cs, vs, ct, Y10_RE.sub(lambda m: m.group(1) + '0123456789' + m.group(3), ht)
    def retext(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); rs[0]['q'] = rs[0]['q'].replace('35%', '36%'); return rs, cs, vs, ct, ht
    for name, mut, expect in [('a wrong answer', wrong, 'sympy: every answer parses back to the computed value'),
                              ('a missing hint', nohint, 'every question has q, a, alts and a hint'),
                              ('a wrong level count', levels, 'each unit has A5 B5 C4 D3 (units 1-4, 8 and 108) or A10 B10 C7 D6 (units 5, 6, 7, 9, 12 and 14)'),
                              ('a wrong level count in unit 7', levels7, 'each unit has A5 B5 C4 D3 (units 1-4, 8 and 108) or A10 B10 C7 D6 (units 5, 6, 7, 9, 12 and 14)'),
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
