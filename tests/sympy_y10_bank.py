"""Year 10 course bank: the only source of content/y10.js (docs/courses-design.md part 6, PR 1 "y10-shell").

PR 1 has 4 review units (ICE-EM Year 10 Ch 1-4, used for topics only): 68 Practice questions (17 per unit: A5 B5 C4 D3)
and 12 Summary cards. q, a, alts and h are the owner-approved text (BANK below). "id", "tag", "ok" and "no" are check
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
import copy, hashlib, json, os, re, sys
from sympy import (Rational, Integer, Symbol, symbols, sqrt, expand, simplify, solve, Eq, cancel, together, floor, Poly,
                   factor, N as Nf, nsimplify, S)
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
UNITS_TITLES = {1: 'Consumer arithmetic', 2: 'Review of surds', 3: 'Algebra review', 4: 'Lines and linear equations'}
LEVEL_COUNTS = {'A': 5, 'B': 5, 'C': 4, 'D': 3}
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

# (kind, val) in the order of BANK_JSONL. kinds: num, expr, fact, rhs:<var>, gen, pair:<names>, ineq, letter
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
]


# ============================================================================ parsing an answer back
TR = standard_transformations + (implicit_multiplication_application, convert_xor)

def clean(s):
    return s.replace(MINUS, '-')

def num_back(s):
    t = clean(s).replace(' ', '').replace('$', '')
    t = re.sub(r'^[a-z]=', '', t)
    t = re.sub(r'[a-zA-Z²³]+$', '', t).rstrip('%')
    return R(t)

def expr_back(s, evaluate=True):
    t = clean(s).replace('×', '*').replace('÷', '/')
    t = re.sub(r'\s*(cm²|cm|units)$', '', t)
    t = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '**' + m.group(0).translate(SUPS), t)
    t = re.sub(r'√(\d+)', r'sqrt(\1)', t)
    t = re.sub(r'(\d)(?=[a-z(])', r'\1*', t)
    return parse_expr(t, local_dict=dict(SYMS), transformations=TR, evaluate=evaluate)

def split_eq(s):
    t = clean(s)
    return [z.strip() for z in t.split('=')]

def same_value(kind, val, s):
    """Parse the answer text `s` back and compare it with the computed value."""
    try:
        if kind == 'num':
            return num_back(s) == R(val)
        if kind == 'expr':
            return simplify(expr_back(s) - val) == 0
        if kind == 'fact':
            g = expr_back(s, evaluate=False); return expand(g - val) == 0 and g.is_Mul
        if kind.startswith('rhs:'):
            parts = split_eq(s)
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
    return kind == 'expr' and '√' in s and not surd_simplest(s)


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
    s = solve([Eq(2 * x + 3 * y, 12), Eq(4 * x - 3 * y, 6)], [x, y])
    chk('card elimination: 6x = 18, x = 3, y = 2', s[x] == 3 and s[y] == 2 and (2 * x + 4 * x).subs(x, 3) == 18)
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

def item(e): return {'s': e['s'], 'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'h': e['h']}

HEADER = ('// Year 10 course content: docs/courses-design.md part 6 (PR 1, y10-shell). Loaded by index.html only when the\n'
          '// course is chosen (COURSES entry \'y10\', with this file\'s content hash as its version). GENERATED by\n'
          '// tests/sympy_y10_bank.py --write: do not edit by hand. Every answer and alt is computed with sympy there.\n')

def build_units(rows, cards):
    units = []
    for uid in sorted(UNITS_TITLES):
        units.append({'id': uid, 'num': 'Unit %d' % uid, 'title': UNITS_TITLES[uid],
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

DOC_HEAD = """# Year 10 questions review (Chapters 1-4, PR 1 "y10-shell")

Source: our own questions and Summary cards. ICE-EM Year 10 Chapters 1-4 are used for topics only (no textbook text is
copied). The owner approved the content on 2026-12-20. The tags Core and Advanced are for documents only: they are never
shown on screen. Every answer is computed by `tests/sympy_y10_bank.py` with sympy (the only source of
`content/y10.js`); IDs are `y10-` + hashId("y10|" + question text). This part is written by hand; the part below the marker is
generated by `python tests/sympy_y10_bank.py --write` and must not be edited.

"""
def review_part(rows, cards):
    L = [MARKER, '']
    for uid in sorted(UNITS_TITLES):
        L += ['## Unit %d — %s' % (uid, UNITS_TITLES[uid]), '', '| No. | ID | Level | Tag | Question | Answer | Alts | Hint |', '|---|---|---|---|---|---|---|---|']
        for i, e in enumerate([r for r in rows if r['unit'] == uid], 1):
            L.append('| %d | %s | %s | %s | %s | %s | %s | %s |' % (i, qid(e), e['s'], e['tag'], esc_md(e['q']), esc_md(e['a']), esc_md('; '.join(e['alts'])), esc_md(e['h'])))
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
    chk('68 questions in 4 units, 12 cards (3 per unit)', len(rows) == 68 and len(cards) == 12 and all(sum(1 for c in cards if c['unit'] == u) == 3 for u in UNITS_TITLES))
    bad = [u for u in UNITS_TITLES if {s: sum(1 for e in rows if e['unit'] == u and e['s'] == s) for s in 'ABCD'} != LEVEL_COUNTS]
    chk('each unit has A5 B5 C4 D3', not bad, 'units %s' % bad)
    chk('one computation per question', len(vals) == len(rows), '%d vs %d' % (len(vals), len(rows)))
    chk('IDs: computed y10-hashId equals the approved id (the text was copied exactly)', all(qid(e) == e['id'] for e in rows), [e['id'] for e in rows if qid(e) != e['id']])
    chk('IDs are unique', len({qid(e) for e in rows}) == len(rows))
    chk('every question has q, a, alts and a hint', all(e.get('q') and e.get('a') and isinstance(e.get('alts'), list) and e.get('h') for e in rows), [e['id'] for e in rows if not e.get('h')])
    chk('questions are in unit order', [e['unit'] for e in rows] == sorted(e['unit'] for e in rows))
    chk('no question text has the tag', all('Core' not in e['q'] and 'Advanced' not in e['q'] for e in rows))
    pairs = list(zip(rows, vals))
    bad = [e['id'] for e, (k_, v_) in pairs if not same_value(k_, v_, e['a'])]
    chk('sympy: every answer parses back to the computed value', not bad, bad)
    bad = [(e['id'], z) for e, (k_, v_) in pairs for z in e['alts'] if not same_value(k_, v_, z)]
    chk('sympy: every alt parses back to the computed value', not bad, bad)
    bad = [(e['id'], z) for e, (k_, v_) in pairs for z in e['ok'] if not same_value(k_, v_, z)]
    chk('sympy: every "ok" form parses back to the computed value', not bad, bad)
    bad = [(e['id'], z) for e, (k_, v_) in pairs for z in e['no'] if not no_form_ok(k_, v_, z)]
    chk('sympy: every "no" form has a different value, or the right value in a form that is not simplest', not bad, bad)
    for name, ok in card_checks(): chk(name, ok)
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
    def stale(rs, cs, vs, ct, ht):
        return rs, cs, vs, ct, Y10_RE.sub(lambda m: m.group(1) + '0123456789' + m.group(3), ht)
    def retext(rs, cs, vs, ct, ht):
        rs = copy.deepcopy(rs); rs[0]['q'] = rs[0]['q'].replace('35%', '36%'); return rs, cs, vs, ct, ht
    for name, mut, expect in [('a wrong answer', wrong, 'sympy: every answer parses back to the computed value'),
                              ('a missing hint', nohint, 'every question has q, a, alts and a hint'),
                              ('a wrong level count', levels, 'each unit has A5 B5 C4 D3'),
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
