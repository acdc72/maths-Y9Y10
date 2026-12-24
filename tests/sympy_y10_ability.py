"""Year 10 ability test bank: the only source of content/y10-ability.js (docs/ability-test.md "Year 10", PR 8a "y10-ability").

162 questions, 9 for each of the 18 main units (3 A, 3 B, 2 C, 1 D), used ONLY by the Year 10 ability test, never in Practice, Review
mistakes or the gallery. q, a, alts and h are the owner-approved text (BANK_JSONL below, owner approval 2026-12-25). "id", "ok" and "no" are
check values: they never go into content/y10-ability.js.
Every answer is computed here from the numbers in its question with sympy (COMPUTE); the stored answer is never copied into the computed
value. The answer, every alt and every "ok" form is then parsed back and compared with it; every "no" form must differ.
The parsers are those of tests/sympy_y10_bank.py (one source for the Year 10 answer forms).

Usage (from the repo root or tests/):
  python tests/sympy_y10_ability.py            check everything; content/y10-ability.js, the AB10_BANK version in index.html and
                                               docs/y10-ability-review.md must be up to date
  python tests/sympy_y10_ability.py --write    write content/y10-ability.js, the AB10_BANK version in index.html and the review doc
Deliberate faults (always run in check mode): a wrong sign, a wrong answer, a missing solution, a wrong level count, a figure label that
differs from the text, a Practice question copied into the bank, a stale version, a changed question text (its ID no longer matches), a
concept that is not a card title, a multiple-choice field, a check value in the file.
The near-duplicate rules (words, numbers and shape of the text, as in tests/y10-bank.test.js) are checked by tests/y10-ability.test.js.
"""
import copy, hashlib, itertools, json, math, os, re, sys
from collections import Counter

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sympy_y10_bank as Y   # the Year 10 answer parsers; importing runs no check
from sympy import (Rational as R, Symbol, sqrt, log, expand, simplify, solve, Eq, cancel, pi, sin, cos, tan, asin, acos, limit, oo,
                   Poly, discriminant, Interval, diff, N as Nf)
from sympy.solvers.inequalities import solve_univariate_inequality
from sympy.calculus.util import minimum, maximum

HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 'y10-ability.js')
Y10_JS = os.path.join(ROOT, 'content', 'y10.js')
DOC = os.path.join(ROOT, 'docs', 'y10-ability-review.md')
x, y, a, b, k, n, t, c = (Y.SYMS[s] for s in 'x y a b k n t c'.split())
h_, r_ = Symbol('h'), Symbol('r', positive=True)
r_any = Symbol('r')
UNITS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20]   # the 18 main units: never an Extension unit (108, 113, 117, 120)
LEVELS = {'A': 3, 'B': 3, 'C': 2, 'D': 1}
FIG_TYPES = ('solid', 'nested', 'tri', 'venn', 'box')
FIG_UNITS = {6: 2, 8: 1, 12: 1, 15: 1, 18: 1}   # 6 figures: units 6 (cylinder and cone), 8, 12, 15 and 18
SHA_CHECK = '9f3e5ac147'   # the version the approved data gives: a different value means a copy error

BANK_JSONL = r'''
{"id":"y10T1-0z641th","ch":1,"s":"A","concept":"GST","q":"A bike costs $480 before GST. GST is 10%. Find the price including GST.","a":"528","alts":["$528"],"h":"480 × 1.1 = 528","ok":[],"no":["48","432"]}
{"id":"y10T1-05ch56g","ch":1,"s":"A","concept":"Depreciation and working backwards","q":"A jacket costs $95. It is discounted by 20%. Find the sale price.","a":"76","alts":["$76"],"h":"95 × 0.8 = 76","ok":[],"no":["19","75","114"]}
{"id":"y10T1-13775g7","ch":1,"s":"A","concept":"Compound interest, any period","q":"$3000 is invested at 5% p.a., compounded yearly. Find its value after 2 years.","a":"3307.50","alts":["$3307.50","3307.5"],"h":"3000 × 1.05² = 3307.50","ok":[],"no":["3300","307.50"]}
{"id":"y10T1-06a83kg","ch":1,"s":"B","concept":"GST","q":"A price of $374 includes 10% GST. Find the price before GST.","a":"340","alts":["$340"],"h":"374 ÷ 1.1 = 340","ok":[],"no":["336.60","34"]}
{"id":"y10T1-0jf8mvj","ch":1,"s":"B","concept":"Compound interest, any period","q":"A savings account pays 4.8% p.a., and the interest is added every month. $6000 is left in the account for 3 years. How much is in the account at the end, to the nearest cent?","a":"6927.31","alts":["$6927.31"],"h":"Monthly rate = 0.048 ÷ 12 = 0.004. 6000 × 1.004³⁶ = 6927.31","ok":[],"no":["6864","6906.13"]}
{"id":"y10T1-1u5n6vi","ch":1,"s":"B","concept":"Depreciation and working backwards","q":"After a 12% discount, a TV costs $748. Find the price before the discount.","a":"850","alts":["$850"],"h":"748 ÷ 0.88 = 850","ok":[],"no":["837.76","658.24"]}
{"id":"y10T1-0ukfnj9","ch":1,"s":"C","concept":"Depreciation and working backwards","q":"A van bought for $45 000 loses 18% of its value each year. How much value does it lose in total in the first 3 years? Answer to the nearest dollar.","a":"20188","alts":["$20188","20 188"],"h":"Value after 3 years = 45 000 × 0.82³ = 24 811.56. Loss = 45 000 − 24 811.56 ≈ 20 188","ok":[],"no":["24812","24300"]}
{"id":"y10T1-1tqnmn8","ch":1,"s":"C","concept":"Depreciation and working backwards","q":"A worker's pay rises by 5% one year and by 4% the next year. Find the total percentage increase over the two years.","a":"9.2","alts":["9.2%"],"h":"1.05 × 1.04 = 1.092, so the increase is 9.2%","ok":[],"no":["9","20"]}
{"id":"y10T1-0oyviam","ch":1,"s":"D","concept":"Compound interest, any period","q":"$5000 is invested at r% p.a., compounded yearly. After 2 years it is worth $5618. Find r.","a":"6","alts":["6%"],"h":"(1 + r/100)² = 5618 ÷ 5000 = 1.1236, so 1 + r/100 = 1.06 and r = 6","ok":[],"no":["6.18","12.36"]}
{"id":"y10T2-0i9z85v","ch":2,"s":"A","concept":"Simplify and add surds","q":"Simplify √98.","a":"7√2","alts":[],"h":"98 = 49 × 2, so √98 = 7√2","ok":[],"no":["2√7","49√2"]}
{"id":"y10T2-0lt4f9v","ch":2,"s":"A","concept":"Multiply and expand surds","q":"Simplify 3√2 × 4√10.","a":"24√5","alts":[],"h":"12√20 = 12 × 2√5 = 24√5","ok":[],"no":["12√20","7√12","48√5"]}
{"id":"y10T2-0zkwtqw","ch":2,"s":"A","concept":"Rationalise the denominator","q":"Rationalise the denominator: 14/√7.","a":"2√7","alts":[],"h":"14√7 ÷ 7 = 2√7","ok":[],"no":["14√7","√2"]}
{"id":"y10T2-1psemag","ch":2,"s":"B","concept":"Simplify and add surds","q":"Simplify √48 + √75 − √3.","a":"8√3","alts":[],"h":"4√3 + 5√3 − √3 = 8√3","ok":[],"no":["√120","9√3"]}
{"id":"y10T2-1k0qxi7","ch":2,"s":"B","concept":"Multiply and expand surds","q":"Expand and simplify (3√2 − 1)(√2 + 5).","a":"1+14√2","alts":["14√2+1"],"h":"6 + 15√2 − √2 − 5 = 1 + 14√2","ok":[],"no":["1+16√2","11+14√2"]}
{"id":"y10T2-0tsbsji","ch":2,"s":"B","concept":"Multiply and expand surds","q":"Expand and simplify (√6 + √3)².","a":"9+6√2","alts":["6√2+9"],"h":"6 + 2√18 + 3 = 9 + 6√2","ok":[],"no":["9","9+2√18+1"]}
{"id":"y10T2-0v8ethr","ch":2,"s":"C","concept":"Rationalise the denominator","q":"A rectangle has an area of 12 cm² and a length of 2√6 cm. Find its width in simplest surd form.","a":"√6","alts":["√6 cm"],"h":"12/(2√6) = 6/√6 = √6","ok":[],"no":["6","6√6"]}
{"id":"y10T2-175c3y2","ch":2,"s":"C","concept":"Simplify and add surds","q":"A triangle has a base of (√18 + √2) cm and a height of √8 cm. Find its area.","a":"8","alts":["8 cm²"],"h":"Base = 3√2 + √2 = 4√2 and height = 2√2. Area = 1/2 × 4√2 × 2√2 = 8","ok":[],"no":["16","4√2"]}
{"id":"y10T2-0nk9bau","ch":2,"s":"D","concept":"Rationalise the denominator","q":"If x = 3 + √5, find the value of x + 4/x.","a":"6","alts":[],"h":"4/(3 + √5) = 4(3 − √5)/4 = 3 − √5, so x + 4/x = 6","ok":[],"no":["2√5","6+2√5"]}
{"id":"y10T3-1xc6tsa","ch":3,"s":"A","concept":"Equations and inequalities","q":"Solve 7x + 4 = 2x − 11.","a":"−3","alts":["x=−3"],"h":"5x = −15, so x = −3","ok":[],"no":["3","x=3"]}
{"id":"y10T3-12vo3pi","ch":3,"s":"A","concept":"Factorising ax² + bx + c","q":"Factorise x² − 5x − 36.","a":"(x−9)(x+4)","alts":[],"h":"−9 × 4 = −36 and −9 + 4 = −5","ok":["(x+4)(x-9)"],"no":["(x+9)(x-4)","(x-6)(x+6)"]}
{"id":"y10T3-1ajuygc","ch":3,"s":"A","concept":"Algebraic fractions","q":"Write x/3 + x/4 as a single fraction.","a":"7x/12","alts":[],"h":"4x/12 + 3x/12 = 7x/12","ok":[],"no":["2x/7","x/7"]}
{"id":"y10T3-1i5bviu","ch":3,"s":"B","concept":"Factorising ax² + bx + c","q":"Factorise 5x² − 17x + 6.","a":"(5x−2)(x−3)","alts":[],"h":"5x² − 15x − 2x + 6 = 5x(x − 3) − 2(x − 3)","ok":["(x-3)(5x-2)"],"no":["(5x-3)(x-2)","(5x+2)(x+3)"]}
{"id":"y10T3-16b5stu","ch":3,"s":"B","concept":"Equations and inequalities","q":"Solve 4 − 3x < 19.","a":"x>−5","alts":[],"h":"−3x < 15. Divide by −3 and turn the sign: x > −5","ok":[],"no":["x<-5","x>5"]}
{"id":"y10T3-0d3yw74","ch":3,"s":"B","concept":"Algebraic fractions","q":"Simplify (x² − 25)/(x² + 2x − 15).","a":"(x−5)/(x−3)","alts":[],"h":"(x − 5)(x + 5)/((x + 5)(x − 3)) = (x − 5)/(x − 3)","ok":[],"no":["(x+5)/(x-3)","5/3"]}
{"id":"y10T3-1nehwm9","ch":3,"s":"C","concept":"Equations and inequalities","q":"A parent is 4 times as old as their child. In 6 years, the parent will be 3 times as old as the child. How old is the child now?","a":"12","alts":["12 years"],"h":"4c + 6 = 3(c + 6), so c = 12","ok":[],"no":["6","18","48"]}
{"id":"y10T3-12sl5yx","ch":3,"s":"C","concept":"Factorising ax² + bx + c","q":"A rectangle has an area of (2x² + 9x − 5) cm² and a length of (x + 5) cm. Find an expression for its perimeter, in simplest form.","a":"6x+8","alts":["2(3x+4)","6x+8 cm"],"h":"Width = (2x − 1) cm. Perimeter = 2(x + 5 + 2x − 1) = 6x + 8","ok":["8+6x"],"no":["2x-1","3x+4"]}
{"id":"y10T3-1gklyvz","ch":3,"s":"D","concept":"Algebraic fractions","q":"Write 4/(x² − 4) + 1/(x + 2) as a single fraction in simplest form.","a":"1/(x−2)","alts":[],"h":"(4 + x − 2)/((x − 2)(x + 2)) = (x + 2)/((x − 2)(x + 2)) = 1/(x − 2)","ok":[],"no":["5/(x^2-4)","1/(x+2)"]}
{"id":"y10T4-1rpz6re","ch":4,"s":"A","concept":"Equation of a line","q":"Find the gradient of the line 4x − 3y + 12 = 0.","a":"4/3","alts":[],"h":"3y = 4x + 12, so y = 4x/3 + 4","ok":[],"no":["-4/3","3/4","4"]}
{"id":"y10T4-09p0zdr","ch":4,"s":"A","concept":"Equation of a line","q":"Find the gradient of the line through (−2, 7) and (4, −5).","a":"−2","alts":[],"h":"(−5 − 7)/(4 + 2) = −12/6 = −2","ok":[],"no":["2","-1/2"]}
{"id":"y10T4-0de88wg","ch":4,"s":"A","concept":"Parallel and perpendicular lines","q":"Find the gradient of a line perpendicular to y = −3x + 2.","a":"1/3","alts":[],"h":"−3 × 1/3 = −1","ok":[],"no":["-1/3","3","-3"]}
{"id":"y10T4-0ary6yj","ch":4,"s":"B","concept":"Equation of a line","q":"A line passes through (−1, 8) and (2, 2). Find its y-intercept.","a":"6","alts":["y=6","(0,6)"],"h":"m = (2 − 8)/(2 + 1) = −2. 2 = −2 × 2 + c, so c = 6","ok":[],"no":["10","-2","3"]}
{"id":"y10T4-1co189s","ch":4,"s":"B","concept":"Parallel and perpendicular lines","q":"Line L is parallel to 2x + y = 5 and passes through (4, −1). Write the equation of L in the form y = mx + c.","a":"y=−2x+7","alts":[],"h":"m = −2. −1 = −8 + c, so c = 7","ok":["y=7-2x"],"no":["y=-2x+5","y=2x-9","y=x/2-3"]}
{"id":"y10T4-0rj25ej","ch":4,"s":"B","concept":"Simultaneous equations by elimination","q":"Solve by elimination: 2x + 5y = 4 and 3x − 2y = 25.","a":"x=7, y=−2","alts":[],"h":"6x + 15y = 12 and 6x − 4y = 50, so 19y = −38, y = −2 and x = 7","ok":["x=7 and y=-2"],"no":["x=-2, y=7","x=7, y=2"]}
{"id":"y10T4-1d6hfs7","ch":4,"s":"C","concept":"Simultaneous equations by elimination","q":"2 adult tickets and 3 child tickets cost $74. 3 adult tickets and 1 child ticket cost $76. Find the cost of one child ticket.","a":"10","alts":["$10"],"h":"From the second, c = 76 − 3a. 2a + 228 − 9a = 74, so a = 22 and c = 10","ok":[],"no":["22","$22"]}
{"id":"y10T4-1vy8hp1","ch":4,"s":"C","concept":"Equation of a line","q":"A pool is emptied at a steady rate. It holds 46 kL after 2 hours and 25 kL after 5 hours. How many kilolitres did it hold at the start?","a":"60","alts":["60 kL"],"h":"Rate = 21 ÷ 3 = 7 kL per hour. Start = 46 + 14 = 60","ok":[],"no":["7","53","67"]}
{"id":"y10T4-1quf7z9","ch":4,"s":"D","concept":"Parallel and perpendicular lines","q":"The points are A(1, 2), B(7, 4) and C(k, 10). ∠ABC = 90°. Find k.","a":"5","alts":["k=5"],"h":"Gradient of AB = 1/3, so gradient of BC = −3. 6/(k − 7) = −3, so k = 5","ok":[],"no":["9","25","-5"]}
{"id":"y10T5-00yjdky","ch":5,"s":"A","concept":"Solve by factorising","q":"Solve (3x + 4)(x − 6) = 0.","a":"x=−4/3 or x=6","alts":[],"h":"3x + 4 = 0 gives x = −4/3; x − 6 = 0 gives x = 6","ok":["6, -4/3"],"no":["x=4/3 or x=-6","x=6"]}
{"id":"y10T5-0y2p40q","ch":5,"s":"A","concept":"Solve by factorising","q":"Solve x² − 3x − 54 = 0.","a":"x=9 or x=−6","alts":[],"h":"(x − 9)(x + 6) = 0","ok":["-6, 9"],"no":["x=-9 or x=6","9"]}
{"id":"y10T5-1m4p2t1","ch":5,"s":"A","concept":"The discriminant","q":"Find the value of the discriminant of 3x² − 4x − 2 = 0.","a":"40","alts":[],"h":"(−4)² − 4 × 3 × (−2) = 16 + 24 = 40","ok":[],"no":["-8","16"]}
{"id":"y10T5-0cyeotb","ch":5,"s":"B","concept":"Solve by factorising","q":"Solve 2x² − 7x − 15 = 0.","a":"x=5 or x=−3/2","alts":[],"h":"(2x + 3)(x − 5) = 0","ok":["-1.5, 5"],"no":["x=-5 or x=3/2","5"]}
{"id":"y10T5-12dttk9","ch":5,"s":"B","concept":"Completing the square","q":"Solve x² − 8x + 5 = 0. Give exact answers.","a":"x=4±√11","alts":[],"h":"(x − 4)² = 16 − 5 = 11, so x = 4 ± √11","ok":["4+√11, 4-√11"],"no":["x=-4±√11","x=4±√21"]}
{"id":"y10T5-0ibya6m","ch":5,"s":"B","concept":"The quadratic formula","q":"Solve 3x² + 5x − 1 = 0 using the quadratic formula. Give exact answers.","a":"x=(−5±√37)/6","alts":[],"h":"Δ = 25 + 12 = 37, so x = (−5 ± √37)/6","ok":[],"no":["x=(5±√37)/6","x=(-5±√13)/6"]}
{"id":"y10T5-17gazav","ch":5,"s":"C","concept":"Solve by factorising","q":"The base of a triangle is 5 cm longer than its height. The area is 42 cm². Find the height.","a":"7","alts":["7 cm"],"h":"h(h + 5)/2 = 42, so h² + 5h − 84 = 0, (h − 7)(h + 12) = 0, h = 7","ok":[],"no":["12","-12"]}
{"id":"y10T5-1gguq1v","ch":5,"s":"C","concept":"Solve by factorising","q":"Some friends share a $240 bill equally. With 4 more people, each person would pay $5 less. How many friends are there?","a":"12","alts":[],"h":"240/n − 240/(n + 4) = 5, so n² + 4n − 192 = 0, (n − 12)(n + 16) = 0, n = 12","ok":[],"no":["16","20"]}
{"id":"y10T5-0ad6cnd","ch":5,"s":"D","concept":"The discriminant","q":"For what values of k does x² + kx + 25 = 0 have exactly one solution?","a":"k=±10","alts":["k=10 or k=−10"],"h":"k² − 100 = 0, so k = ±10","ok":["10, -10"],"no":["k=10","k=±5"]}
{"id":"y10T6-0e3gfbw","ch":6,"s":"A","concept":"Prisms and cylinders","q":"A cylinder is 10 cm high and its radius is 6 cm. Find its volume, in terms of π.","a":"360π","alts":["360π cm³"],"h":"π × 6² × 10 = 360π","fig":{"t":"solid","kind":"cyl","need":"H","r":{"l":"6 cm","v":6},"h":{"l":"10 cm","v":10}},"ok":[],"no":["120π","60π","360"]}
{"id":"y10T6-1jhjjmw","ch":6,"s":"A","concept":"Pyramids and cones","q":"A cone is 8 cm high and the radius of its base is 3 cm. Find its volume, in terms of π.","a":"24π","alts":["24π cm³"],"h":"1/3 × π × 3² × 8 = 24π","fig":{"t":"solid","kind":"cone","need":"H","r":{"l":"3 cm","v":3},"h":{"l":"8 cm","v":8}},"ok":[],"no":["72π","8π"]}
{"id":"y10T6-078hso4","ch":6,"s":"A","concept":"Spheres","q":"Find the volume of a sphere with radius 3 cm, in terms of π.","a":"36π","alts":["36π cm³"],"h":"4/3 × π × 3³ = 36π","ok":[],"no":["27π","12π","108π"]}
{"id":"y10T6-0zu1lcj","ch":6,"s":"B","concept":"Pyramids and cones","q":"Find the total surface area of a solid cone with base radius 6 cm and perpendicular height 8 cm, in terms of π.","a":"96π","alts":["96π cm²"],"h":"Slant height = √(36 + 64) = 10. π × 6² + π × 6 × 10 = 96π","ok":[],"no":["60π","84π","36π"]}
{"id":"y10T6-0it38lr","ch":6,"s":"B","concept":"Pyramids and cones","q":"The base of a pyramid is a square with sides of 10 cm. The pyramid is 12 cm high. Find the total area of its five faces.","a":"360","alts":["360 cm²"],"h":"Height of each triangle = √(12² + 5²) = 13. 100 + 4 × 1/2 × 10 × 13 = 360","ok":[],"no":["260","340","400"]}
{"id":"y10T6-08d01ku","ch":6,"s":"B","concept":"Enlargement: k² and k³","q":"Two similar solids have heights 4 cm and 10 cm. The smaller solid has a volume of 16 cm³. Find the volume of the larger solid.","a":"250","alts":["250 cm³"],"h":"k = 2.5, so the volume is 16 × 2.5³ = 250","ok":[],"no":["40","100"]}
{"id":"y10T6-1jhf6j0","ch":6,"s":"C","concept":"Spheres","q":"A cylinder with radius 6 cm is half full of water. A metal ball with radius 3 cm is dropped in and sinks. The ball is fully under the water and no water spills. How far does the water level rise?","a":"1","alts":["1 cm"],"h":"Volume of the ball = 36π. π × 6² × h = 36π, so h = 1","ok":[],"no":["3","4","2"]}
{"id":"y10T6-1ib2yto","ch":6,"s":"C","concept":"Prisms and cylinders","q":"A label covers the whole curved surface of a can. The can has diameter 7 cm and height 11 cm. Find the area of the label, correct to 1 decimal place.","a":"241.9","alts":["241.9 cm²"],"h":"2πrh = π × 7 × 11 = 241.9","ok":[],"no":["483.8","120.95","318.9"]}
{"id":"y10T6-19npb3j","ch":6,"s":"D","concept":"Spheres","q":"A cone and a hemisphere have the same radius and the same volume. The cone is 10 cm high. Find the radius.","a":"5","alts":["5 cm"],"h":"1/3 × πr² × 10 = 2/3 × πr³, so 10 = 2r and r = 5","ok":[],"no":["10","20","2.5"]}
{"id":"y10T7-18oqt2m","ch":7,"s":"A","concept":"Vertex form","q":"Write down the vertex of y = (x − 3)² + 8.","a":"(3,8)","alts":[],"h":"y = (x − h)² + k has vertex (h, k)","ok":["(3, 8)"],"no":["(-3,8)","(8,3)"]}
{"id":"y10T7-0o9nqs6","ch":7,"s":"A","concept":"Moving y = x²","q":"The graph of y = x² is translated 4 units to the left and 5 units up. Write the equation of the new graph.","a":"y=(x+4)²+5","alts":[],"h":"Left 4: replace x with x + 4. Up 5: add 5","ok":["y=(x+4)^2+5"],"no":["y=(x-4)^2+5","y=(x+5)^2+4"]}
{"id":"y10T7-0hfjwm0","ch":7,"s":"A","concept":"Sketching y = ax² + bx + c","q":"Find the x-intercepts of y = x² + 5x − 14.","a":"x=2 or x=−7","alts":[],"h":"(x − 2)(x + 7) = 0","ok":["2, -7"],"no":["x=-2 or x=7"]}
{"id":"y10T7-1mul0r8","ch":7,"s":"B","concept":"Vertex form","q":"Write y = x² − 14x + 40 in the form y = (x − h)² + k.","a":"y=(x−7)²−9","alts":[],"h":"(x² − 14x + 49) − 49 + 40 = (x − 7)² − 9","ok":["y=(x-7)^2-9"],"no":["y=(x-7)^2+40","y=(x-14)^2-9"]}
{"id":"y10T7-1cl57w9","ch":7,"s":"B","concept":"Sketching y = ax² + bx + c","q":"Find the equation of the axis of symmetry of y = 3x² + 12x − 1.","a":"x=−2","alts":[],"h":"x = −12/(2 × 3) = −2","ok":["x=-2"],"no":["x=2","x=-4","y=-2"]}
{"id":"y10T7-113m0y7","ch":7,"s":"B","concept":"Quadratic inequalities","q":"Solve x² − 2x − 24 > 0.","a":"x<−4 or x>6","alts":[],"h":"(x − 6)(x + 4) > 0. The parabola is above the x-axis outside −4 and 6","ok":["x>6 or x<-4"],"no":["-4<x<6","x>6"]}
{"id":"y10T7-0b1b4l3","ch":7,"s":"C","concept":"Sketching y = ax² + bx + c","q":"A hose sprays water from ground level. At x metres from the hose, the water is h = 2x − 0.1x² metres high. How far from the hose does the water land?","a":"20","alts":["20 m"],"h":"2x − 0.1x² = 0, so x(2 − 0.1x) = 0 and x = 20","ok":[],"no":["10","0"]}
{"id":"y10T7-0jejh29","ch":7,"s":"C","concept":"Vertex form","q":"A piece of wire 36 cm long is bent to make a rectangle. Find the largest possible area of the rectangle.","a":"81","alts":["81 cm²"],"h":"A = x(18 − x). The vertex is at x = 9, so A = 9 × 9 = 81","ok":[],"no":["324","36","18"]}
{"id":"y10T7-150nxoh","ch":7,"s":"D","concept":"Vertex form","q":"The parabola y = a(x − 2)² + k passes through (0, 7) and (3, 1). Find a and k.","a":"a=2, k=−1","alts":[],"h":"4a + k = 7 and a + k = 1, so 3a = 6, a = 2 and k = −1","ok":["a=2 and k=-1"],"no":["a=-1, k=2","a=2, k=1"]}
{"id":"y10T8-0swzimi","ch":8,"s":"A","concept":"Angle facts","q":"Find the size of each exterior angle of a regular polygon with 12 sides.","a":"30°","alts":["30"],"h":"360° ÷ 12 = 30°","ok":[],"no":["150","150°"]}
{"id":"y10T8-1bcp851","ch":8,"s":"A","concept":"Congruence tests","q":"Two right-angled triangles each have a hypotenuse of 13 cm and one shorter side of 5 cm. Which congruence test shows that they are congruent?","a":"RHS","alts":[],"h":"Right angle, hypotenuse and one side: RHS","ok":["rhs"],"no":["SSS","SAS","AAS"]}
{"id":"y10T8-0ey0evi","ch":8,"s":"A","concept":"Similar triangles","q":"△ABC is similar to △DEF (in that order). AB = 6 cm, BC = 8 cm and DE = 15 cm. Find EF.","a":"20","alts":["20 cm"],"h":"k = 15/6 = 2.5, so EF = 8 × 2.5 = 20","ok":[],"no":["17","11.25"]}
{"id":"y10T8-1uo9isf","ch":8,"s":"B","concept":"Angle facts","q":"In △ABC, AB = AC, ∠B = (2x + 10)° and ∠C = (3x − 20)°. Find the size of ∠A.","a":"40°","alts":["40"],"h":"2x + 10 = 3x − 20, so x = 30. ∠B = ∠C = 70° and ∠A = 40°","ok":[],"no":["30","70","70°"]}
{"id":"y10T8-0ksgke4","ch":8,"s":"B","concept":"Angle facts","q":"The angle sum of a polygon is 1980°. Find the number of sides.","a":"13","alts":[],"h":"180(n − 2) = 1980, so n − 2 = 11 and n = 13","ok":[],"no":["11","15"]}
{"id":"y10T8-174mwqi","ch":8,"s":"B","concept":"Similar triangles","q":"PQ is parallel to the side BC of △ABC, with P on AB and Q on AC. AP = 8 cm, PB = 12 cm and BC = 30 cm. Find PQ.","a":"12","alts":["12 cm"],"h":"AP/AB = 8/20 = 2/5, so PQ = 30 × 2/5 = 12","fig":{"t":"nested","need":"H","pts":["A","B","C","P","Q"],"sides":{"AP":{"l":"8 cm","v":8},"PB":{"l":"12 cm","v":12},"BC":{"l":"30 cm","v":30}}},"ok":[],"no":["20","15","18"]}
{"id":"y10T8-1at77n0","ch":8,"s":"C","concept":"Similar triangles","q":"A person 1.6 m tall has a shadow 2.4 m long. At the same time, a building has a shadow 27 m long. How tall is the building?","a":"18","alts":["18 m"],"h":"1.6/2.4 = 2/3, so the height is 27 × 2/3 = 18","ok":[],"no":["40.5","26.2"]}
{"id":"y10T8-0ubleyy","ch":8,"s":"C","concept":"Similar triangles","q":"Two photos are similar rectangles. Their areas are 96 cm² and 216 cm². The smaller photo is 8 cm wide. How wide is the larger photo?","a":"12","alts":["12 cm"],"h":"k² = 216/96 = 2.25, so k = 1.5 and the width is 12","ok":[],"no":["18","27"]}
{"id":"y10T8-1m6f26k","ch":8,"s":"D","concept":"Similar triangles","q":"ABCD is a trapezium with AB ∥ DC, AB = 6 cm and DC = 15 cm. The diagonals AC and BD meet at E. AC = 28 cm. Find AE.","a":"8","alts":["8 cm"],"h":"△ABE is similar to △CDE, so AE : EC = 6 : 15 = 2 : 5. AE = 28 × 2/7 = 8","ok":[],"no":["20","11.2","14"]}
{"id":"y10T9-1wi332p","ch":9,"s":"A","concept":"Fractional and negative indices","q":"Evaluate 16<sup>3/4</sup>.","a":"8","alts":[],"h":"(⁴√16)³ = 2³ = 8","ok":[],"no":["12","4","64"]}
{"id":"y10T9-1q1t59b","ch":9,"s":"A","concept":"Exponential equations","q":"Solve 3ˣ = 81.","a":"4","alts":["x=4"],"h":"81 = 3⁴","ok":[],"no":["27","x=27"]}
{"id":"y10T9-1ibi8ek","ch":9,"s":"A","concept":"What a logarithm is","q":"Evaluate log₅ 125.","a":"3","alts":[],"h":"5³ = 125","ok":[],"no":["25","5"]}
{"id":"y10T9-1hm34fn","ch":9,"s":"B","concept":"Fractional and negative indices","q":"Simplify (3x²y)³ ÷ 9x⁴.","a":"3x²y³","alts":["3x^2y^3"],"h":"27x⁶y³ ÷ 9x⁴ = 3x²y³","ok":[],"no":["x^2y^3","3x^2y"]}
{"id":"y10T9-0txkoi6","ch":9,"s":"B","concept":"Exponential equations","q":"Solve 2<sup>3x − 1</sup> = 32.","a":"2","alts":["x=2"],"h":"32 = 2⁵, so 3x − 1 = 5 and x = 2","ok":[],"no":["4/3","5"]}
{"id":"y10T9-05qxkph","ch":9,"s":"B","concept":"Fractional and negative indices","q":"Evaluate 8<sup>−2/3</sup> as a fraction.","a":"1/4","alts":[],"h":"1/(∛8)² = 1/4","ok":[],"no":["-4","4","-16/3"]}
{"id":"y10T9-1du5uvi","ch":9,"s":"C","concept":"Exponential graphs and growth","q":"The value of a car after t years is V = 32 000 × 0.85ᵗ dollars. Find its value after 4 years, to the nearest dollar.","a":"16704","alts":["$16704","16 704"],"h":"32 000 × 0.85⁴ = 16 704.2","ok":[],"no":["108800","12800"]}
{"id":"y10T9-04kfghr","ch":9,"s":"C","concept":"Exponential graphs and growth","q":"A dish has 50 cells. The number of cells triples every 2 hours. How many cells are there after 10 hours?","a":"12150","alts":["12 150"],"h":"10 ÷ 2 = 5, so the number is 50 × 3⁵ = 12 150","ok":[],"no":["750","1500","2952450"]}
{"id":"y10T9-1ymxxt5","ch":9,"s":"D","concept":"Exponential equations","q":"Solve 2<sup>x + 3</sup> − 2ˣ = 56.","a":"3","alts":["x=3"],"h":"8 × 2ˣ − 2ˣ = 7 × 2ˣ = 56, so 2ˣ = 8 and x = 3","ok":[],"no":["x=8","8"]}
{"id":"y10T11-01f2eft","ch":11,"s":"A","concept":"Equation of a circle","q":"Find the centre of the circle (x + 5)² + (y − 3)² = 16.","a":"(−5,3)","alts":[],"h":"(x − h)² + (y − k)² = r² has centre (h, k)","ok":["(-5, 3)"],"no":["(5,-3)","(-5,-3)"]}
{"id":"y10T11-0830576","ch":11,"s":"A","concept":"The hyperbola","q":"Write the equation of the horizontal asymptote of the graph of y = 3/x − 2.","a":"y=−2","alts":[],"h":"3/x gets close to 0, so y gets close to −2","ok":["y=-2"],"no":["y=2","x=-2","y=3"]}
{"id":"y10T11-1czcxdt","ch":11,"s":"A","concept":"Equation of a circle","q":"Is the point (2, 5) inside, on or outside the circle x² + y² = 25?","a":"outside","alts":["outside the circle"],"h":"2² + 5² = 29, which is more than 25","ok":["Outside"],"no":["inside","on"]}
{"id":"y10T11-0lgl6ys","ch":11,"s":"B","concept":"Equation of a circle","q":"Find the radius of the circle x² + y² − 4x + 10y + 4 = 0.","a":"5","alts":[],"h":"(x − 2)² + (y + 5)² = −4 + 4 + 25 = 25, so r = 5","ok":[],"no":["25","2"]}
{"id":"y10T11-1m7jmlz","ch":11,"s":"B","concept":"Where a line meets a curve","q":"The line y = 2x + 3 cuts the parabola y = x² at two points. Find the two points.","a":"(3, 9) and (−1, 1)","alts":["(−1, 1) and (3, 9)"],"h":"x² − 2x − 3 = 0, so x = 3 or x = −1. Then y = 9 or y = 1","ok":["(-1,1) and (3,9)"],"no":["(3, 9)","(-3, 9) and (1, 1)"]}
{"id":"y10T11-15e056k","ch":11,"s":"B","concept":"Equation of a circle","q":"A circle has centre (2, −4) and passes through (5, 0). Write its equation.","a":"(x − 2)² + (y + 4)² = 25","alts":[],"h":"r² = 3² + 4² = 25","ok":["(x-2)^2+(y+4)^2=25"],"no":["(x+2)^2+(y-4)^2=25","(x-2)^2+(y+4)^2=5"]}
{"id":"y10T11-1ywvnq5","ch":11,"s":"C","concept":"Where a line meets a curve","q":"On a map, 1 unit is 1 km. The light of a lighthouse at (2, 1) can be seen up to 13 km away. A boat sails along the line x = 7. For how many kilometres can the boat see the light?","a":"24","alts":["24 km"],"h":"The line is 5 km from the lighthouse. Half of the length is √(13² − 5²) = 12, so the length is 24","ok":[],"no":["12","26"]}
{"id":"y10T11-1j4fnqg","ch":11,"s":"C","concept":"Regions of the plane","q":"On a plan, 1 unit is 1 metre. A circular path is the region 16 ≤ x² + y² ≤ 25. Find its area, in terms of π.","a":"9π","alts":["9π m²"],"h":"25π − 16π = 9π","ok":[],"no":["π","41π","9"]}
{"id":"y10T11-0sj9tg8","ch":11,"s":"D","concept":"Where a line meets a curve","q":"The line y = 2x + k meets the parabola y = x² at exactly one point. Find k.","a":"−1","alts":["k=−1"],"h":"x² − 2x − k = 0 has Δ = 4 + 4k = 0, so k = −1","ok":[],"no":["1","-4"]}
{"id":"y10T12-0796dse","ch":12,"s":"A","concept":"Exact values and obtuse angles","q":"Find the exact value of tan 60°.","a":"√3","alts":[],"h":"In the 30°–60° triangle, tan 60° = √3/1","ok":[],"no":["1/√3","√3/2"]}
{"id":"y10T12-1kc2hsq","ch":12,"s":"A","concept":"Area and 3D problems","q":"Two sides of a triangular sail are 10 m and 12 m long. The angle between them is 30°. Find the area of the sail.","a":"30","alts":["30 m²"],"h":"1/2 × 10 × 12 × sin 30° = 30","ok":[],"no":["60","120"]}
{"id":"y10T12-0d9kp3n","ch":12,"s":"A","concept":"The cosine rule","q":"In △ABC, b = 7 cm, c = 15 cm and A = 60°. Use the cosine rule to find a.","a":"13","alts":["13 cm"],"h":"a² = 49 + 225 − 2 × 7 × 15 × 1/2 = 169, so a = 13","ok":[],"no":["169","19.5"]}
{"id":"y10T12-0b07y6e","ch":12,"s":"B","concept":"The cosine rule","q":"In △PQR, PQ = 5 cm, QR = 6 cm and PR = 8 cm. Find ∠PQR, correct to 1 decimal place.","a":"92.9°","alts":["92.9"],"h":"cos Q = (25 + 36 − 64)/60 = −0.05, so ∠PQR = 92.9°","ok":[],"no":["87.1","87.1°"]}
{"id":"y10T12-1b72gbs","ch":12,"s":"B","concept":"The sine rule","q":"In △ABC, A = 50°, B = 64° and a = 15 cm. Find b, correct to 1 decimal place.","a":"17.6","alts":["17.6 cm"],"h":"b = 15 sin 64° ÷ sin 50° = 17.6","fig":{"t":"tri","need":"H","sides":{"BC":{"l":"a = 15 cm","v":15},"AC":{"l":"b"}},"angs":{"BAC":{"l":"50°","v":50},"ABC":{"l":"64°","v":64}}},"ok":[],"no":["12.8","19.2"]}
{"id":"y10T12-0ager70","ch":12,"s":"B","concept":"Exact values and obtuse angles","q":"sin θ = 0.7 and θ is obtuse. Find θ, correct to 1 decimal place.","a":"135.6°","alts":["135.6"],"h":"The related acute angle is 44.4°, so θ = 180° − 44.4° = 135.6°","ok":[],"no":["44.4","44.4°"]}
{"id":"y10T12-0kmllnt","ch":12,"s":"C","concept":"The sine rule","q":"From a point A on level ground, the angle of elevation of the top of a building is 25°. From a point B, 40 m closer to the building, the angle of elevation is 48°. Find the height of the building, correct to 1 decimal place.","a":"32.2","alts":["32.2 m"],"h":"The angle at the top between the two lines is 23°. The line from B to the top is 40 sin 25° ÷ sin 23° = 43.26 m. Height = 43.26 × sin 48° = 32.2 (1 d.p.)","ok":[],"no":["18.7","43.3"]}
{"id":"y10T12-0i38tr1","ch":12,"s":"C","concept":"The cosine rule","q":"Two hikers leave a camp. One walks 5 km on a bearing of 030°T. The other walks 7 km on a bearing of 150°T. How far apart are they, correct to 1 decimal place?","a":"10.4","alts":["10.4 km"],"h":"The angle between them is 120°. d² = 25 + 49 − 70 cos 120° = 109, so d = 10.4","ok":[],"no":["6.2","8.6","12"]}
{"id":"y10T12-0gw7x0f","ch":12,"s":"D","concept":"Area and 3D problems","q":"A triangle has sides 5 cm, 7 cm and 8 cm. Find its exact area.","a":"10√3","alts":["10√3 cm²"],"h":"cos θ = (25 + 64 − 49)/80 = 1/2, so θ = 60°. Area = 1/2 × 5 × 8 × √3/2 = 10√3","ok":[],"no":["20","20√3","17.5"]}
{"id":"y10T14-10s61rr","ch":14,"s":"A","concept":"Log laws","q":"log₂ 5 + log₂ 9 = log₂ k. Find k.","a":"45","alts":["k=45"],"h":"5 × 9 = 45","ok":[],"no":["14"]}
{"id":"y10T14-1xx0ipo","ch":14,"s":"A","concept":"Log laws","q":"Evaluate log₆ 12 + log₆ 3.","a":"2","alts":[],"h":"log₆ 36 = 2","ok":[],"no":["36","15"]}
{"id":"y10T14-1bewwdp","ch":14,"s":"A","concept":"Log equations and time problems","q":"Solve log₃ x = 4.","a":"81","alts":["x=81"],"h":"x = 3⁴ = 81","ok":[],"no":["12","64"]}
{"id":"y10T14-08f4e0p","ch":14,"s":"B","concept":"Log laws","q":"Evaluate 2 log₆ 3 + log₆ 4.","a":"2","alts":[],"h":"log₆ 9 + log₆ 4 = log₆ 36 = 2","ok":[],"no":["24","log₆ 24"]}
{"id":"y10T14-0gqbcpo","ch":14,"s":"B","concept":"Change of base","q":"Find log₃ 40, correct to 4 decimal places.","a":"3.3578","alts":[],"h":"log₁₀ 40 ÷ log₁₀ 3 = 3.3578","ok":[],"no":["1.6021","13.3333","0.2978"]}
{"id":"y10T14-13zbfyw","ch":14,"s":"B","concept":"Log equations and time problems","q":"Solve 5ˣ = 60, correct to 2 decimal places.","a":"2.54","alts":["x=2.54"],"h":"x = log₁₀ 60 ÷ log₁₀ 5 = 2.54","ok":[],"no":["12","1.78"]}
{"id":"y10T14-1oniob3","ch":14,"s":"C","concept":"Log equations and time problems","q":"An investment of $8000 earns 5% p.a. compound interest, added once a year. How many whole years does it take to grow to more than $12 000?","a":"9","alts":["9 years"],"h":"1.05ⁿ > 1.5. log 1.5 ÷ log 1.05 = 8.3, so 9 years","ok":[],"no":["8","10"]}
{"id":"y10T14-13trrl3","ch":14,"s":"C","concept":"Change of base","q":"The pH of a liquid is −log₁₀ H, where H is the amount of hydrogen ions in it. Find the pH when H = 0.0004, correct to 1 decimal place.","a":"3.4","alts":[],"h":"−log₁₀ 0.0004 = 3.4","ok":[],"no":["-3.4","4.6"]}
{"id":"y10T14-0cbckhy","ch":14,"s":"D","concept":"Log equations and time problems","q":"Solve log₂ (x + 4) + log₂ (x − 3) = 3.","a":"4","alts":["x=4"],"h":"(x + 4)(x − 3) = 8, so x² + x − 20 = 0 and x = 4 or −5. x must be more than 3, so x = 4","ok":[],"no":["x=4 or x=-5","-5"]}
{"id":"y10T15-1tdvapd","ch":15,"s":"A","concept":"Union, intersection and complement","q":"P(A) = 0.5, P(B) = 0.3 and P(A ∩ B) = 0.1. Find P(A ∪ B).","a":"0.7","alts":["7/10","70%"],"h":"0.5 + 0.3 − 0.1 = 0.7","ok":[],"no":["0.8","0.9"]}
{"id":"y10T15-0xz7wyx","ch":15,"s":"A","concept":"Independent events","q":"Events A and B are independent, P(A) = 0.4 and P(B) = 0.7. Find the probability that both events happen.","a":"0.28","alts":["7/25","28%"],"h":"0.4 × 0.7 = 0.28","ok":[],"no":["1.1","0.82"]}
{"id":"y10T15-0r32bhk","ch":15,"s":"A","concept":"With and without replacement","q":"A box has 8 good light bulbs and 2 broken ones. One good bulb is taken out and not put back. Find the probability that the next bulb is broken.","a":"2/9","alts":[],"h":"9 bulbs are left and 2 are broken","ok":[],"no":["2/10","1/5","1/9"]}
{"id":"y10T15-08akz54","ch":15,"s":"B","concept":"Conditional probability","q":"P(A) = 0.6, P(B) = 0.5 and P(A ∪ B) = 0.9. Find P(B | A) as a fraction.","a":"1/3","alts":[],"h":"P(A ∩ B) = 0.6 + 0.5 − 0.9 = 0.2. P(B | A) = 0.2/0.6 = 1/3","ok":[],"no":["2/5","0.2"]}
{"id":"y10T15-15fs6ft","ch":15,"s":"B","concept":"Conditional probability","q":"The Venn diagram shows how many of 40 students play tennis and how many play golf. One student is chosen at random. Given that the student plays tennis, find the probability that the student plays golf.","a":"3/10","alts":["0.3","30%"],"h":"20 students play tennis and 6 of them play golf: 6/20 = 3/10","fig":{"t":"venn","need":"R","sets":["Tennis","Golf"],"n":{"a":14,"b":9,"ab":6,"out":11},"total":40},"ok":["6/20"],"no":["3/20","2/5"]}
{"id":"y10T15-1o8udu9","ch":15,"s":"B","concept":"With and without replacement","q":"A bag has 4 red and 5 blue balls. Two balls are taken out at random without replacement. Find the probability that they are the same colour.","a":"4/9","alts":[],"h":"4/9 × 3/8 + 5/9 × 4/8 = 32/72 = 4/9","ok":["32/72"],"no":["41/81","1/6","5/9"]}
{"id":"y10T15-065u4w3","ch":15,"s":"C","concept":"Conditional probability","q":"10% of the phones made in a factory have a fault. A test machine beeps for 90% of the phones with a fault and for 20% of the phones with no fault. One phone is tested. Find the probability that the machine beeps.","a":"0.27","alts":["27/100","27%"],"h":"0.1 × 0.9 + 0.9 × 0.2 = 0.09 + 0.18 = 0.27","ok":[],"no":["0.09","0.18","1.1"]}
{"id":"y10T15-1g42epn","ch":15,"s":"C","concept":"Independent events","q":"An archer hits the target with probability 0.8 on each shot. The shots are independent. Find the probability that the archer hits the target exactly once in 2 shots.","a":"0.32","alts":["8/25","32%"],"h":"0.8 × 0.2 + 0.2 × 0.8 = 0.32","ok":[],"no":["0.16","0.64","0.96"]}
{"id":"y10T15-10fds39","ch":15,"s":"D","concept":"Conditional probability","q":"Five cards are numbered 1 to 5. Two cards are taken at random without replacement. Given that the sum of the two numbers is even, find the probability that both numbers are odd.","a":"3/4","alts":["0.75","75%"],"h":"There are 4 pairs with an even sum: 1 and 3, 1 and 5, 3 and 5, 2 and 4. In 3 of them both numbers are odd","ok":[],"no":["3/10","2/5"]}
{"id":"y10T16-1bilhqs","ch":16,"s":"A","concept":"Direct proportion","q":"y is directly proportional to x, and y = 27 when x = 6. Find y when x = 10.","a":"45","alts":["y=45"],"h":"k = 27/6 = 4.5, so y = 4.5 × 10 = 45","ok":[],"no":["31","16.2"]}
{"id":"y10T16-1sc3ef5","ch":16,"s":"A","concept":"Inverse proportion","q":"y is inversely proportional to x, and y = 8 when x = 5. Find y when x = 10.","a":"4","alts":["y=4"],"h":"k = 40, so y = 40/10 = 4","ok":[],"no":["16","40"]}
{"id":"y10T16-18wpzbf","ch":16,"s":"A","concept":"Direct proportion","q":"y ∝ x², and y = 12 when x = 2. Find the constant of proportionality.","a":"3","alts":["k=3"],"h":"12 = k × 4, so k = 3","ok":[],"no":["6","48"]}
{"id":"y10T16-1b7hs7k","ch":16,"s":"B","concept":"Direct proportion","q":"y ∝ x³, and y = 16 when x = 2. Find y when x = 5.","a":"250","alts":["y=250"],"h":"16 = 8k, so k = 2 and y = 2 × 125 = 250","ok":[],"no":["40","100"]}
{"id":"y10T16-1me7cf0","ch":16,"s":"B","concept":"Inverse proportion","q":"y is inversely proportional to √x, and y = 6 when x = 4. Find y when x = 9.","a":"4","alts":["y=4"],"h":"6 = k/2, so k = 12 and y = 12/3 = 4","ok":[],"no":["9","8/3"]}
{"id":"y10T16-0j3f6j7","ch":16,"s":"B","concept":"Percentage change in proportion","q":"y ∝ x². The value of x increases by 30%. Find the percentage increase in y.","a":"69","alts":["69%"],"h":"1.3² = 1.69, so y increases by 69%","ok":[],"no":["60","30","169"]}
{"id":"y10T16-19i3z6x","ch":16,"s":"C","concept":"Direct proportion","q":"The cost of painting a square wall is directly proportional to the square of its side length. A wall with side 3 m costs $54. Find the side length of a square wall that costs $150.","a":"5","alts":["5 m"],"h":"54 = 9k, so k = 6. 6s² = 150, so s² = 25 and s = 5","ok":[],"no":["8.33","25"]}
{"id":"y10T16-0uh6cfc","ch":16,"s":"C","concept":"Inverse proportion","q":"The number of days to build a wall is inversely proportional to the number of workers. 12 workers take 15 days. How many workers are needed to build it in 9 days?","a":"20","alts":["20 workers"],"h":"12 × 15 = 180 and 180 ÷ 9 = 20","ok":[],"no":["7.2","18"]}
{"id":"y10T16-19og56n","ch":16,"s":"D","concept":"Percentage change in proportion","q":"P is directly proportional to V² and inversely proportional to R. V increases by 20% and R decreases by 10%. Find the percentage increase in P.","a":"60","alts":["60%"],"h":"1.2² ÷ 0.9 = 1.44 ÷ 0.9 = 1.6, so P increases by 60%","ok":[],"no":["30","29.6","50"]}
{"id":"y10T17-1kkmhzc","ch":17,"s":"A","concept":"The language of polynomials","q":"Find the degree of the polynomial 5x² − x⁴ + 8x³.","a":"4","alts":[],"h":"The highest power of x is x⁴","ok":[],"no":["2","3","-1"]}
{"id":"y10T17-17e88em","ch":17,"s":"A","concept":"The language of polynomials","q":"P(x) = 2x³ − 5x + 1. Find P(−1).","a":"4","alts":[],"h":"−2 + 5 + 1 = 4","ok":[],"no":["-6","-2"]}
{"id":"y10T17-1jgxehl","ch":17,"s":"A","concept":"Solving with factors","q":"Solve x(x − 7)(x + 2) = 0.","a":"x=0, x=7 or x=−2","alts":[],"h":"x = 0, x − 7 = 0 or x + 2 = 0","ok":["0, 7, -2"],"no":["x=7 or x=-2","x=0, x=-7 or x=2"]}
{"id":"y10T17-0k78r4a","ch":17,"s":"B","concept":"Add, subtract and multiply","q":"Expand and simplify (x − 3)(x² + 2x − 5).","a":"x³−x²−11x+15","alts":[],"h":"x³ + 2x² − 5x − 3x² − 6x + 15 = x³ − x² − 11x + 15","ok":["x^3-x^2-11x+15"],"no":["x^3+5x^2+x-15","x^3-x^2-11x-15"]}
{"id":"y10T17-1259p8p","ch":17,"s":"B","concept":"Solving with factors","q":"Factorise x³ − 4x² − 12x completely.","a":"x(x−6)(x+2)","alts":[],"h":"x(x² − 4x − 12) = x(x − 6)(x + 2)","ok":["x(x+2)(x-6)"],"no":["x(x^2-4x-12)","x(x+6)(x-2)"]}
{"id":"y10T17-1m11am7","ch":17,"s":"B","concept":"The language of polynomials","q":"P(x) = x³ + ax² − 4x + 3 and P(−1) = 10. Find a.","a":"4","alts":["a=4"],"h":"−1 + a + 4 + 3 = 10, so a = 4","ok":[],"no":["-4","10"]}
{"id":"y10T17-03l8z08","ch":17,"s":"C","concept":"Solving with factors","q":"A box is x cm high, (x + 4) cm long and (x + 1) cm wide. Its volume is 28x cm³. Find x.","a":"3","alts":["x=3","3 cm"],"h":"x is not 0, so (x + 4)(x + 1) = 28. x² + 5x − 24 = 0, so (x − 3)(x + 8) = 0 and x = 3","ok":[],"no":["-8","x=3 or x=-8"]}
{"id":"y10T17-1rzzoe0","ch":17,"s":"C","concept":"Sketching polynomials","q":"The graph of y = a(x + 1)(x − 2)(x − 4) has y-intercept 16. Find a.","a":"2","alts":["a=2"],"h":"a × 1 × (−2) × (−4) = 8a = 16, so a = 2","ok":[],"no":["-2","16","1/2"]}
{"id":"y10T17-0n317dc","ch":17,"s":"D","concept":"Sketching polynomials","q":"Solve x(x − 2)(x + 5) < 0.","a":"x<−5 or 0<x<2","alts":[],"h":"The graph is below the x-axis to the left of −5, and between 0 and 2","ok":["0<x<2 or x<-5"],"no":["-5<x<0 or x>2","0<x<2"]}
{"id":"y10T18-1pi0evc","ch":18,"s":"A","concept":"Quartiles and the interquartile range","q":"Find the interquartile range of 4, 6, 9, 11, 13, 16, 21.","a":"10","alts":[],"h":"Lower quartile = 6 and upper quartile = 16. 16 − 6 = 10","ok":[],"no":["17","11","7"]}
{"id":"y10T18-0gyx9as","ch":18,"s":"A","concept":"Box plots and outliers","q":"The box plot shows the waiting times of patients at a clinic. Find the interquartile range.","a":"25","alts":["25 minutes","25 min"],"h":"40 − 15 = 25","fig":{"t":"box","need":"R","from":0,"to":70,"step":5,"every":2,"title":"Waiting time (minutes)","plots":[{"v":[5,15,25,40,60]}]},"ok":[],"no":["55","15"]}
{"id":"y10T18-0ftixwk","ch":18,"s":"A","concept":"Scatter plots and lines of best fit","q":"A scatter plot has the line of best fit y = 50 − 2x. What value of y does the line give for x = 12?","a":"26","alts":["y=26"],"h":"50 − 24 = 26","ok":[],"no":["74","576","19"]}
{"id":"y10T18-12dui5w","ch":18,"s":"B","concept":"Standard deviation","q":"Six values are 4, 8, 9, 10, 14 and 15. Use σ on your calculator to find their standard deviation, correct to 1 decimal place.","a":"3.7","alts":[],"h":"Mean = 10. σ = √(82/6) = 3.7","ok":[],"no":["4.0","4","13.7"]}
{"id":"y10T18-1ki8p35","ch":18,"s":"B","concept":"Box plots and outliers","q":"The lower quartile of a data set is 34 and the upper quartile is 42. Use the 1.5 × IQR rule. A value is an outlier if it is less than what number?","a":"22","alts":[],"h":"IQR = 8. 34 − 1.5 × 8 = 22","ok":[],"no":["54","26","12"]}
{"id":"y10T18-0qvxeod","ch":18,"s":"B","concept":"Standard deviation","q":"A data set has a mean of 50 and a standard deviation of 6. How many standard deviations below the mean is the value 38?","a":"2","alts":[],"h":"(50 − 38) ÷ 6 = 2","ok":[],"no":["12","-12"]}
{"id":"y10T18-0nnji21","ch":18,"s":"C","concept":"Scatter plots and lines of best fit","q":"A line of best fit passes through (2, 20) and (8, 44). Write its equation.","a":"y=4x+12","alts":[],"h":"Gradient = 24/6 = 4. 20 = 8 + c, so c = 12","ok":["y=12+4x"],"no":["y=4x+20","y=3x+20"]}
{"id":"y10T18-147dyx3","ch":18,"s":"C","concept":"Standard deviation","q":"The weekly pays in a company have a standard deviation of $80. Every pay goes up by 10%. Find the new standard deviation.","a":"88","alts":["$88"],"h":"Every distance from the mean is multiplied by 1.1. 80 × 1.1 = 88","ok":[],"no":["80","90"]}
{"id":"y10T18-1x0a6pb","ch":18,"s":"D","concept":"Quartiles and the interquartile range","q":"The values 4, 7, x, 12, 15, y, 24 are in order. The interquartile range is 12 and the mean is 13. Find x and y.","a":"x=10, y=19","alts":[],"h":"Lower quartile = 7, so y = 7 + 12 = 19. The sum is 7 × 13 = 91, so x = 91 − 81 = 10","ok":["x=10 and y=19"],"no":["x=19, y=10","x=9, y=20"]}
{"id":"y10T19-10cgpaz","ch":19,"s":"A","concept":"The four quadrants","q":"Find the exact value of cos 240°.","a":"−1/2","alts":["−0.5"],"h":"240° is in the third quadrant, where cosine is negative. The related angle is 60°","ok":[],"no":["1/2","-√3/2"]}
{"id":"y10T19-0k2h2am","ch":19,"s":"A","concept":"The four quadrants","q":"Which quadrant is the angle 110° in: first, second, third or fourth?","a":"second","alts":["2nd","second quadrant"],"h":"110° is between 90° and 180°","ok":["second quadrant"],"no":["first","third"]}
{"id":"y10T19-0xcxbkt","ch":19,"s":"A","concept":"Graphs of sin, cos and tan","q":"Find the least value of y = 4 cos x.","a":"−4","alts":["y=−4"],"h":"The least value of cos x is −1, and 4 × (−1) = −4","ok":[],"no":["4","-1","0"]}
{"id":"y10T19-085xz3l","ch":19,"s":"B","concept":"Solving trigonometric equations","q":"Find all the angles x from 0° to 360° for which sin x = 1/2.","a":"x=30° or x=150°","alts":["30,150"],"h":"The related angle is 30°. Sine is positive in the first and second quadrants","ok":["30° and 150°"],"no":["x=30°","x=30° or x=330°"]}
{"id":"y10T19-0cwknte","ch":19,"s":"B","concept":"Degrees and radians","q":"Write 240° in radians, in terms of π.","a":"4π/3","alts":[],"h":"240 × π/180 = 4π/3","ok":[],"no":["3π/4","4/3","2π/3"]}
{"id":"y10T19-0phwdxv","ch":19,"s":"B","concept":"The four quadrants","q":"Find the exact value of sin 315°.","a":"−√2/2","alts":["−1/√2"],"h":"315° is in the fourth quadrant, where sine is negative. The related angle is 45°","ok":[],"no":["√2/2","-1/2"]}
{"id":"y10T19-0n4n8j4","ch":19,"s":"C","concept":"Graphs of sin, cos and tan","q":"A big wheel turns through x degrees from its lowest point. The height of a seat is h = 15 − 12 cos x metres. Find the greatest height of the seat.","a":"27","alts":["27 m"],"h":"The least value of cos x is −1, so h = 15 + 12 = 27","ok":[],"no":["3","15","12"]}
{"id":"y10T19-0nifk6v","ch":19,"s":"C","concept":"Solving trigonometric equations","q":"The temperature in a room is T = 20 + 6 sin(15t)° degrees Celsius, where t is the number of hours after 9 am. Find the first time t when the temperature is 23 degrees.","a":"2","alts":["t=2","2 hours"],"h":"sin(15t)° = 0.5, so 15t = 30 and t = 2","ok":[],"no":["30","10","11"]}
{"id":"y10T19-0m3x2k9","ch":19,"s":"D","concept":"Solving trigonometric equations","q":"Solve 2 cos² x − cos x = 0 for 0° ≤ x ≤ 360°.","a":"x=60°, x=90°, x=270° or x=300°","alts":["60,90,270,300"],"h":"cos x (2 cos x − 1) = 0, so cos x = 0 or cos x = 1/2","ok":[],"no":["x=60° or x=300°","x=90° or x=270°"]}
{"id":"y10T20-02q1fps","ch":20,"s":"A","concept":"Function notation","q":"f(x) = x² + 5x. Find f(−3).","a":"−6","alts":[],"h":"9 − 15 = −6","ok":[],"no":["24","6"]}
{"id":"y10T20-0qjyruw","ch":20,"s":"A","concept":"Domain","q":"Find the domain of y = √(x + 4).","a":"x≥−4","alts":[],"h":"x + 4 ≥ 0, so x ≥ −4","ok":["x>=-4"],"no":["x>-4","x≥4"]}
{"id":"y10T20-0gu4kog","ch":20,"s":"A","concept":"Range","q":"Find the range of y = x² − 7.","a":"y≥−7","alts":[],"h":"x² ≥ 0, so y ≥ −7","ok":["y>=-7"],"no":["y>-7","y≤-7","y≥7"]}
{"id":"y10T20-1nklnrz","ch":20,"s":"B","concept":"Function notation","q":"f(x) = x² − x. Find the values of x for which f(x) = 12.","a":"x=4 or x=−3","alts":[],"h":"x² − x − 12 = 0, so (x − 4)(x + 3) = 0","ok":["4, -3"],"no":["x=-4 or x=3","132"]}
{"id":"y10T20-1vbvt1x","ch":20,"s":"B","concept":"Range","q":"Find the range of y = 8 − (x + 2)².","a":"y≤8","alts":[],"h":"(x + 2)² ≥ 0, so y ≤ 8","ok":["y<=8"],"no":["y≥8","y<8"]}
{"id":"y10T20-1v6xwx8","ch":20,"s":"B","concept":"Moving and reflecting graphs","q":"Start with the parabola y = x². Move it 3 units to the right. Then reflect it in the x-axis. What is its equation now?","a":"y=−(x−3)²","alts":[],"h":"Right 3: y = (x − 3)². Reflect in the x-axis: y = −(x − 3)²","ok":["y=-(x-3)^2"],"no":["y=(x-3)^2","y=-(x+3)^2","y=-x^2-3"]}
{"id":"y10T20-1dt2piv","ch":20,"s":"C","concept":"Domain","q":"A tank holds 60 litres of water. After t minutes it holds W(t) = 60 − 4t litres. Find the domain of W(t), from the start until the tank is empty.","a":"0≤t≤15","alts":[],"h":"60 − 4t = 0 when t = 15","ok":["0<=t<=15"],"no":["t≤15","0≤t≤60"]}
{"id":"y10T20-195084n","ch":20,"s":"C","concept":"Function notation","q":"f(x) = ax² + b, f(1) = 7 and f(3) = 23. Find a and b.","a":"a=2, b=5","alts":[],"h":"a + b = 7 and 9a + b = 23, so 8a = 16, a = 2 and b = 5","ok":["a=2 and b=5"],"no":["a=5, b=2","a=8, b=-1"]}
{"id":"y10T20-1au1dx6","ch":20,"s":"D","concept":"Domain","q":"Find the domain of y = 1/√(10 − 2x).","a":"x<5","alts":[],"h":"10 − 2x must be more than 0, so x < 5","ok":[],"no":["x≤5","x>5"]}
'''

# ============================================================================ computed values (kind, f): one per question, by ID
ROW = {}   # id -> the data line (set by load_bank)
def figv(i, key): return R(ROW[i]['fig'][key]['v'])
def exactint(v):
    n_ = Nf(v, 30); r2 = round(n_); assert abs(n_ - r2) < 1e-20, v
    return R(int(r2))
def quart(vs):   # the median of the lower and of the upper half (the middle value left out when there is an odd number of values)
    vs = sorted(vs); m = len(vs) // 2; med = lambda w: (w[(len(w) - 1) // 2] + w[len(w) // 2]) / R(2)
    return med(vs[:m]), med(vs[m + (len(vs) % 2):])
def sd(vs):
    m = sum(vs) / R(len(vs)); return sqrt(sum((v - m) ** 2 for v in vs) / R(len(vs)))
def deg_roots(f):   # every whole degree 0 to 360 where f(d) = 0, found numerically
    return [d for d in range(0, 361) if abs(Nf(f(d), 20)) < 1e-12]
def congruence_test(right_angle, hyp, side, sides_given=0, angles_given=0):   # the test that the given facts allow
    if right_angle and hyp and side: return 'RHS'
    if sides_given == 3: return 'SSS'
    return '?'
def xs(rel): return solve_univariate_inequality(rel, x, relational=False)
def lin_at(p1, p2, xv): m_ = R(p2[1] - p1[1], p2[0] - p1[0]); return p1[1] + m_ * (xv - p1[0])

COMPUTE = {
 # unit 1
 'y10T1-0z641th': ('num', lambda: R(480) * (1 + R(10, 100))),
 'y10T1-05ch56g': ('num', lambda: R(95) * (1 - R(20, 100))),
 'y10T1-13775g7': ('num', lambda: R(3000) * (1 + R(5, 100)) ** 2),
 'y10T1-06a83kg': ('num', lambda: R(374) / (1 + R(10, 100))),
 'y10T1-0jf8mvj': ('dp:2', lambda: R(6000) * (1 + R(48, 1000) / 12) ** (3 * 12)),
 'y10T1-1u5n6vi': ('num', lambda: R(748) / (1 - R(12, 100))),
 'y10T1-0ukfnj9': ('dp:0', lambda: R(45000) - R(45000) * (1 - R(18, 100)) ** 3),
 'y10T1-1tqnmn8': ('num', lambda: ((1 + R(5, 100)) * (1 + R(4, 100)) - 1) * 100),
 'y10T1-0oyviam': ('num', lambda: max(solve(Eq(5000 * (1 + r_any / 100) ** 2, 5618), r_any))),
 # unit 2
 'y10T2-0i9z85v': ('expr', lambda: sqrt(98)),
 'y10T2-0lt4f9v': ('expr', lambda: 3 * sqrt(2) * 4 * sqrt(10)),
 'y10T2-0zkwtqw': ('expr', lambda: 14 / sqrt(7)),
 'y10T2-1psemag': ('expr', lambda: sqrt(48) + sqrt(75) - sqrt(3)),
 'y10T2-1k0qxi7': ('expr', lambda: expand((3 * sqrt(2) - 1) * (sqrt(2) + 5))),
 'y10T2-0tsbsji': ('expr', lambda: expand((sqrt(6) + sqrt(3)) ** 2)),
 'y10T2-0v8ethr': ('expr', lambda: R(12) / (2 * sqrt(6))),
 'y10T2-175c3y2': ('expr', lambda: R(1, 2) * (sqrt(18) + sqrt(2)) * sqrt(8)),
 'y10T2-0nk9bau': ('expr', lambda: (lambda X: X + 4 / X)(3 + sqrt(5))),
 # unit 3
 'y10T3-1xc6tsa': ('var:x', lambda: solve(Eq(7 * x + 4, 2 * x - 11), x)[0]),
 'y10T3-12vo3pi': ('factfull', lambda: x ** 2 - 5 * x - 36),
 'y10T3-1ajuygc': ('expr', lambda: x / 3 + x / 4),
 'y10T3-1i5bviu': ('factfull', lambda: 5 * x ** 2 - 17 * x + 6),
 'y10T3-16b5stu': ('ineqn', lambda: (xs(4 - 3 * x < 19), x)),
 'y10T3-0d3yw74': ('expr', lambda: cancel((x ** 2 - 25) / (x ** 2 + 2 * x - 15))),
 'y10T3-1nehwm9': ('num', lambda: solve(Eq(4 * c + 6, 3 * (c + 6)), c)[0]),
 'y10T3-12sl5yx': ('expr', lambda: 2 * ((x + 5) + cancel((2 * x ** 2 + 9 * x - 5) / (x + 5)))),
 'y10T3-1gklyvz': ('expr', lambda: cancel(4 / (x ** 2 - 4) + 1 / (x + 2))),
 # unit 4
 'y10T4-1rpz6re': ('num', lambda: solve(Eq(4 * x - 3 * y + 12, 0), y)[0].coeff(x, 1)),
 'y10T4-09p0zdr': ('num', lambda: R(-5 - 7, 4 - (-2))),
 'y10T4-0de88wg': ('num', lambda: -1 / R(-3)),
 'y10T4-0ary6yj': ('yint', lambda: lin_at((-1, 8), (2, 2), 0)),
 'y10T4-1co189s': ('rhs:y', lambda: (lambda m_: m_ * x + (-1 - m_ * 4))(solve(Eq(2 * x + y, 5), y)[0].coeff(x, 1))),
 'y10T4-0rj25ej': ('kv:xy', lambda: (lambda s_: [s_[x], s_[y]])(solve([2 * x + 5 * y - 4, 3 * x - 2 * y - 25], [x, y]))),
 'y10T4-1d6hfs7': ('num', lambda: solve([2 * a + 3 * c - 74, 3 * a + c - 76], [a, c])[c]),
 'y10T4-1vy8hp1': ('num', lambda: lin_at((2, 46), (5, 25), 0)),
 'y10T4-1quf7z9': ('num', lambda: solve((1 - 7) * (k - 7) + (2 - 4) * (10 - 4), k)[0]),
 # unit 5
 'y10T5-00yjdky': ('set', lambda: solve((3 * x + 4) * (x - 6), x)),
 'y10T5-0y2p40q': ('set', lambda: solve(x ** 2 - 3 * x - 54, x)),
 'y10T5-1m4p2t1': ('num', lambda: discriminant(3 * x ** 2 - 4 * x - 2, x)),
 'y10T5-0cyeotb': ('set', lambda: solve(2 * x ** 2 - 7 * x - 15, x)),
 'y10T5-12dttk9': ('set', lambda: solve(x ** 2 - 8 * x + 5, x)),
 'y10T5-0ibya6m': ('set', lambda: solve(3 * x ** 2 + 5 * x - 1, x)),
 'y10T5-17gazav': ('num', lambda: [s_ for s_ in solve(n * (n + 5) / 2 - 42, n) if s_ > 0][0]),
 'y10T5-1gguq1v': ('num', lambda: [s_ for s_ in solve(R(240) / n - R(240) / (n + 4) - 5, n) if s_ > 0][0]),
 'y10T5-0ad6cnd': ('set', lambda: solve(discriminant(x ** 2 + k * x + 25, x), k)),
 # unit 6
 'y10T6-0e3gfbw': ('pi', lambda: pi * figv('y10T6-0e3gfbw', 'r') ** 2 * figv('y10T6-0e3gfbw', 'h')),
 'y10T6-1jhjjmw': ('pi', lambda: R(1, 3) * pi * figv('y10T6-1jhjjmw', 'r') ** 2 * figv('y10T6-1jhjjmw', 'h')),
 'y10T6-078hso4': ('pi', lambda: R(4, 3) * pi * 3 ** 3),
 'y10T6-0zu1lcj': ('pi', lambda: pi * 6 ** 2 + pi * 6 * sqrt(6 ** 2 + 8 ** 2)),
 'y10T6-0it38lr': ('num', lambda: 10 ** 2 + 4 * R(1, 2) * 10 * sqrt(12 ** 2 + 5 ** 2)),
 'y10T6-08d01ku': ('num', lambda: 16 * R(10, 4) ** 3),
 'y10T6-1jhf6j0': ('num', lambda: solve(pi * 6 ** 2 * h_ - R(4, 3) * pi * 3 ** 3, h_)[0]),
 'y10T6-1ib2yto': ('dp:1', lambda: 2 * pi * R(7, 2) * 11),
 'y10T6-19npb3j': ('num', lambda: solve(R(1, 3) * pi * r_ ** 2 * 10 - R(2, 3) * pi * r_ ** 3, r_)[0]),
 # unit 7
 'y10T7-18oqt2m': ('pt', lambda: (lambda e_, x0: (x0, e_.subs(x, x0)))((x - 3) ** 2 + 8, solve(diff((x - 3) ** 2 + 8, x), x)[0])),
 'y10T7-0o9nqs6': ('rhs:y', lambda: (x ** 2).subs(x, x + 4) + 5),
 'y10T7-0hfjwm0': ('set', lambda: solve(x ** 2 + 5 * x - 14, x)),
 'y10T7-1mul0r8': ('vform', lambda: (lambda x0: ((x - x0) ** 2 + (x ** 2 - 14 * x + 40).subs(x, x0)))(solve(diff(x ** 2 - 14 * x + 40, x), x)[0])),
 'y10T7-1cl57w9': ('var:x', lambda: solve(diff(3 * x ** 2 + 12 * x - 1, x), x)[0]),
 'y10T7-113m0y7': ('ineqn', lambda: (xs(x ** 2 - 2 * x - 24 > 0), x)),
 'y10T7-0b1b4l3': ('num', lambda: [s_ for s_ in solve(2 * x - R(1, 10) * x ** 2, x) if s_ > 0][0]),
 'y10T7-0jejh29': ('num', lambda: (lambda A_: A_.subs(x, solve(diff(A_, x), x)[0]))(x * (36 // 2 - x))),
 'y10T7-150nxoh': ('kv:ak', lambda: (lambda s_: [s_[a], s_[k]])(solve([a * (0 - 2) ** 2 + k - 7, a * (3 - 2) ** 2 + k - 1], [a, k]))),
 # unit 8
 'y10T8-0swzimi': ('deg:0', lambda: R(360, 12)),
 'y10T8-1bcp851': ('text', lambda: congruence_test(True, True, True)),
 'y10T8-0ey0evi': ('num', lambda: 8 * R(15, 6)),
 'y10T8-1uo9isf': ('deg:0', lambda: 180 - 2 * (2 * solve(Eq(2 * x + 10, 3 * x - 20), x)[0] + 10)),
 'y10T8-0ksgke4': ('num', lambda: solve(Eq(180 * (n - 2), 1980), n)[0]),
 'y10T8-174mwqi': ('num', lambda: R(ROW['y10T8-174mwqi']['fig']['sides']['BC']['v']) * R(8, 8 + 12)),
 'y10T8-1at77n0': ('num', lambda: 27 * R(16, 10) / R(24, 10)),
 'y10T8-0ubleyy': ('num', lambda: 8 * sqrt(R(216, 96))),
 'y10T8-1m6f26k': ('num', lambda: 28 * R(6, 6 + 15)),
 # unit 9
 'y10T9-1wi332p': ('num', lambda: R(16) ** R(3, 4)),
 'y10T9-1q1t59b': ('num', lambda: solve(Eq(3 ** x, 81), x)[0]),
 'y10T9-1ibi8ek': ('num', lambda: exactint(log(125) / log(5))),
 'y10T9-1hm34fn': ('expr', lambda: (3 * x ** 2 * y) ** 3 / (9 * x ** 4)),
 'y10T9-0txkoi6': ('num', lambda: solve(Eq(2 ** (3 * x - 1), 32), x)[0]),
 'y10T9-05qxkph': ('num', lambda: R(8) ** R(-2, 3)),
 'y10T9-1du5uvi': ('dp:0', lambda: R(32000) * R(85, 100) ** 4),
 'y10T9-04kfghr': ('num', lambda: 50 * 3 ** (10 // 2)),
 'y10T9-1ymxxt5': ('num', lambda: solve(Eq(2 ** (x + 3) - 2 ** x, 56), x)[0]),
 # unit 11
 'y10T11-01f2eft': ('pt', lambda: (lambda f_: (lambda s_: (s_[x], s_[y]))(solve([diff(f_, x), diff(f_, y)], [x, y])))((x + 5) ** 2 + (y - 3) ** 2)),
 'y10T11-0830576': ('asym', lambda: ('y', limit(3 / x - 2, x, oo))),
 'y10T11-1czcxdt': ('pos', lambda: (lambda d2: 'outside' if d2 > 25 else 'on' if d2 == 25 else 'inside')(2 ** 2 + 5 ** 2)),
 'y10T11-0lgl6ys': ('num', lambda: (lambda f_: (lambda c_: sqrt(-f_.subs({x: c_[x], y: c_[y]})))(solve([diff(f_, x), diff(f_, y)], [x, y])))(x ** 2 + y ** 2 - 4 * x + 10 * y + 4)),
 'y10T11-1m7jmlz': ('pts2', lambda: [(s_, 2 * s_ + 3) for s_ in solve(x ** 2 - (2 * x + 3), x)]),
 'y10T11-15e056k': ('circle', lambda: (2, -4, (5 - 2) ** 2 + (0 + 4) ** 2)),
 'y10T11-1ywvnq5': ('num', lambda: 2 * sqrt(13 ** 2 - (7 - 2) ** 2)),
 'y10T11-1j4fnqg': ('pi', lambda: pi * (25 - 16)),
 'y10T11-0sj9tg8': ('num', lambda: solve(discriminant(x ** 2 - (2 * x + k), x), k)[0]),
 # unit 12
 'y10T12-0796dse': ('expr', lambda: simplify(tan(pi / 3))),
 'y10T12-1kc2hsq': ('num', lambda: R(1, 2) * 10 * 12 * sin(pi / 6)),
 'y10T12-0d9kp3n': ('num', lambda: sqrt(7 ** 2 + 15 ** 2 - 2 * 7 * 15 * cos(pi / 3))),
 'y10T12-0b07y6e': ('deg:1', lambda: acos(R(5 ** 2 + 6 ** 2 - 8 ** 2, 2 * 5 * 6)) * 180 / pi),
 'y10T12-1b72gbs': ('dp:1', lambda: 15 * sin(64 * pi / 180) / sin(50 * pi / 180)),
 'y10T12-0ager70': ('deg:1', lambda: 180 - asin(R(7, 10)) * 180 / pi),
 'y10T12-0kmllnt': ('dp:1', lambda: 40 / (1 / tan(25 * pi / 180) - 1 / tan(48 * pi / 180))),
 'y10T12-0i38tr1': ('dp:1', lambda: sqrt(5 ** 2 + 7 ** 2 - 2 * 5 * 7 * cos(2 * pi / 3))),
 'y10T12-0gw7x0f': ('expr', lambda: sqrt((lambda s_: s_ * (s_ - 5) * (s_ - 7) * (s_ - 8))(R(5 + 7 + 8, 2)))),
 # unit 14
 'y10T14-10s61rr': ('num', lambda: 5 * 9),
 'y10T14-1xx0ipo': ('num', lambda: exactint((log(12) + log(3)) / log(6))),
 'y10T14-1bewwdp': ('num', lambda: 3 ** 4),
 'y10T14-08f4e0p': ('num', lambda: exactint((2 * log(3) + log(4)) / log(6))),
 'y10T14-0gqbcpo': ('dp:4', lambda: log(40) / log(3)),
 'y10T14-13zbfyw': ('dp:2', lambda: log(60) / log(5)),
 'y10T14-1oniob3': ('num', lambda: R(next(m_ for m_ in range(1, 100) if 8000 * R(105, 100) ** m_ > 12000))),
 'y10T14-13trrl3': ('dp:1', lambda: -log(R(4, 10000)) / log(10)),
 'y10T14-0cbckhy': ('num', lambda: [s_ for s_ in solve((x + 4) * (x - 3) - 2 ** 3, x) if s_ > 3][0]),
 # unit 15
 'y10T15-1tdvapd': ('prob', lambda: R(5, 10) + R(3, 10) - R(1, 10)),
 'y10T15-0xz7wyx': ('prob', lambda: R(4, 10) * R(7, 10)),
 'y10T15-0r32bhk': ('prob', lambda: R(2, 8 + 2 - 1)),
 'y10T15-08akz54': ('prob', lambda: (R(6, 10) + R(5, 10) - R(9, 10)) / R(6, 10)),
 'y10T15-15fs6ft': ('prob', lambda: (lambda n_: R(n_['ab'], n_['a'] + n_['ab']))(ROW['y10T15-15fs6ft']['fig']['n'])),
 'y10T15-1o8udu9': ('prob', lambda: R(4, 9) * R(3, 8) + R(5, 9) * R(4, 8)),
 'y10T15-065u4w3': ('prob', lambda: R(1, 10) * R(9, 10) + R(9, 10) * R(2, 10)),
 'y10T15-1g42epn': ('prob', lambda: 2 * R(8, 10) * R(2, 10)),
 'y10T15-10fds39': ('prob', lambda: (lambda ev: R(sum(1 for p_ in ev if p_[0] % 2 and p_[1] % 2), len(ev)))([p_ for p_ in itertools.combinations(range(1, 6), 2) if sum(p_) % 2 == 0])),
 # unit 16
 'y10T16-1bilhqs': ('num', lambda: R(27, 6) * 10),
 'y10T16-1sc3ef5': ('num', lambda: R(8 * 5, 10)),
 'y10T16-18wpzbf': ('num', lambda: R(12, 2 ** 2)),
 'y10T16-1b7hs7k': ('num', lambda: R(16, 2 ** 3) * 5 ** 3),
 'y10T16-1me7cf0': ('num', lambda: R(6) * sqrt(4) / sqrt(9)),
 'y10T16-0j3f6j7': ('num', lambda: (R(13, 10) ** 2 - 1) * 100),
 'y10T16-19i3z6x': ('num', lambda: sqrt(R(150) / (R(54) / 3 ** 2))),
 'y10T16-0uh6cfc': ('num', lambda: R(12 * 15, 9)),
 'y10T16-19og56n': ('num', lambda: (R(12, 10) ** 2 / R(9, 10) - 1) * 100),
 # unit 17
 'y10T17-1kkmhzc': ('num', lambda: Poly(5 * x ** 2 - x ** 4 + 8 * x ** 3, x).degree()),
 'y10T17-17e88em': ('num', lambda: (2 * x ** 3 - 5 * x + 1).subs(x, -1)),
 'y10T17-1jgxehl': ('set', lambda: solve(x * (x - 7) * (x + 2), x)),
 'y10T17-0k78r4a': ('expr', lambda: expand((x - 3) * (x ** 2 + 2 * x - 5))),
 'y10T17-1259p8p': ('factfull', lambda: x ** 3 - 4 * x ** 2 - 12 * x),
 'y10T17-1m11am7': ('num', lambda: solve((x ** 3 + a * x ** 2 - 4 * x + 3).subs(x, -1) - 10, a)[0]),
 'y10T17-03l8z08': ('num', lambda: [s_ for s_ in solve(x * (x + 4) * (x + 1) - 28 * x, x) if s_ > 0][0]),
 'y10T17-1rzzoe0': ('num', lambda: solve((a * (x + 1) * (x - 2) * (x - 4)).subs(x, 0) - 16, a)[0]),
 'y10T17-0n317dc': ('ineqn', lambda: (xs(x * (x - 2) * (x + 5) < 0), x)),
 # unit 18
 'y10T18-1pi0evc': ('num', lambda: (lambda q_: q_[1] - q_[0])(quart([R(v_) for v_ in (4, 6, 9, 11, 13, 16, 21)]))),
 'y10T18-0gyx9as': ('num', lambda: (lambda v_: R(v_[3] - v_[1]))(ROW['y10T18-0gyx9as']['fig']['plots'][0]['v'])),
 'y10T18-0ftixwk': ('num', lambda: (50 - 2 * x).subs(x, 12)),
 'y10T18-12dui5w': ('dp:1', lambda: sd([R(v_) for v_ in (4, 8, 9, 10, 14, 15)])),
 'y10T18-1ki8p35': ('num', lambda: 34 - R(3, 2) * (42 - 34)),
 'y10T18-0qvxeod': ('num', lambda: R(50 - 38, 6)),
 'y10T18-0nnji21': ('rhs:y', lambda: (lambda m_: m_ * x + lin_at((2, 20), (8, 44), 0))(R(44 - 20, 8 - 2))),
 'y10T18-147dyx3': ('num', lambda: 80 * R(11, 10)),
 'y10T18-1x0a6pb': ('kv:xy', lambda: (lambda d_: (lambda s_: [s_[x], s_[y]])(solve([d_[5] - d_[1] - 12, sum(d_) - 7 * 13], [x, y])))([4, 7, x, 12, 15, y, 24])),
 # unit 19
 'y10T19-10cgpaz': ('expr', lambda: cos(240 * pi / 180)),
 'y10T19-0k2h2am': ('quad', lambda: ['first', 'second', 'third', 'fourth'][110 // 90]),
 'y10T19-0xcxbkt': ('num', lambda: minimum(4 * cos(x), x)),
 'y10T19-085xz3l': ('degset', lambda: deg_roots(lambda d: sin(d * pi / 180) - R(1, 2))),
 'y10T19-0cwknte': ('pirad', lambda: 240 * pi / 180),
 'y10T19-0phwdxv': ('expr', lambda: sin(315 * pi / 180)),
 'y10T19-0n4n8j4': ('num', lambda: maximum(15 - 12 * cos(x), x)),
 'y10T19-0nifk6v': ('num', lambda: asin(R(23 - 20, 6)) * 180 / pi / 15),
 'y10T19-0m3x2k9': ('degset', lambda: deg_roots(lambda d: 2 * cos(d * pi / 180) ** 2 - cos(d * pi / 180))),
 # unit 20
 'y10T20-02q1fps': ('num', lambda: (x ** 2 + 5 * x).subs(x, -3)),
 'y10T20-0qjyruw': ('ineqn', lambda: (xs(x + 4 >= 0), x)),
 'y10T20-0gu4kog': ('ineqn', lambda: (Interval(minimum(x ** 2 - 7, x), oo), y)),
 'y10T20-1nklnrz': ('set', lambda: solve(x ** 2 - x - 12, x)),
 'y10T20-1vbvt1x': ('ineqn', lambda: (Interval(-oo, maximum(8 - (x + 2) ** 2, x)), y)),
 'y10T20-1v6xwx8': ('rhs:y', lambda: -(x ** 2).subs(x, x - 3)),
 'y10T20-1dt2piv': ('ineqn', lambda: (Interval(0, solve(60 - 4 * t, t)[0]), t)),
 'y10T20-195084n': ('kv:ab', lambda: (lambda s_: [s_[a], s_[b]])(solve([a * 1 ** 2 + b - 7, a * 3 ** 2 + b - 23], [a, b]))),
 'y10T20-1au1dx6': ('ineqn', lambda: (xs(10 - 2 * x > 0), x)),
}

# ============================================================================ checks
def hash_id(s): return Y.hash_id(s)
def qid(e): return 'y10T%d-' % e['ch'] + hash_id('y10T|%d|' % e['ch'] + (e.get('idq') or e['q']))
version_of = lambda text: hashlib.sha256(text.encode('utf-8')).hexdigest()[:10]

def same_value(kind, val, s):
    """Parse the answer text back and compare it with the computed value (new kinds here, the rest in tests/sympy_y10_bank.py)."""
    try:
        if kind == 'prob':   # a probability: a decimal, a fraction or a percentage
            tx = Y.clean(s).replace(' ', '')
            return (R(tx[:-1]) / 100 if tx.endswith('%') else R(tx)) == R(val)
        if kind == 'vform':   # y = (x - h)^2 + k: the right value, in vertex form
            parts = Y.split_eq(Y.sup_norm(Y.clean(s))); body = Y.sup_norm(Y.clean(s)) if len(parts) == 1 else parts[1]
            return (len(parts) == 1 or parts[0] == 'y') and simplify(Y.expr7(body) - val) == 0 and re.fullmatch(r'\(x[-+]\d+\)\^\(?2\)?[-+]\d+', body.replace(' ', '').replace('\u00b2', '^2')) is not None
    except Exception:
        return False
    return Y.same_value(kind, val, s)

def parse_rows():
    rows = [json.loads(l) for l in BANK_JSONL.strip().split('\n')]
    ROW.clear(); ROW.update({e['id']: e for e in rows})
    return rows

def item(e):
    d = {'ch': e['ch'], 's': e['s'], 'concept': e['concept'], 'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'h': e['h']}
    if 'fig' in e: d['fig'] = e['fig']
    return d

HEADER = ('// Year 10 ability test bank (PR 8a, docs/ability-test.md "Year 10"): used ONLY by the Year 10 ability test, never in Practice, Review mistakes\n'
          '// or the gallery. Loaded by index.html only when a part starts (AB10_BANK, with this file\'s content hash as its version).\n'
          '// GENERATED by tests/sympy_y10_ability.py --write: do not edit by hand.\n')

def content_js(rows):
    lines = ['    ' + json.dumps(item(e), ensure_ascii=False, separators=(',', ':')) for e in rows]
    return HEADER + "registerAbilityBank({\n  id: 'y10',\n  questions: [\n" + ',\n'.join(lines) + '\n  ]\n});\n'

VER_RE = re.compile(r"(const AB10_BANK=\{file:'content/y10-ability\.js',version:')([^']*)(')")
NUM_RE = re.compile(r'\d+(?:\.\d+)?')
def card_titles():
    out = {}
    for line in open(Y10_JS, encoding='utf-8').read().split('\n'):
        m = re.match(r'\s+(\{"id":\d+,.*?\}),?$', line)
        if m:
            u = json.loads(m.group(1)); out[u['id']] = {c['title'] for c in u['concepts']}
    return out

def fig_problems(e):
    """A figure of the bank: an existing type, and every number in its labels is a number of the question (or, 'need' R, read from the figure and consistent)."""
    f = e.get('fig'); pr = []
    if not f: return pr
    if f['t'] not in FIG_TYPES: pr.append('%s: figure type %s' % (e['id'], f['t']))
    qn = set(NUM_RE.findall(e['q'].replace(' ', '')))
    labels = []
    def walk(o):
        if isinstance(o, dict):
            for kk, vv in o.items():
                if kk == 'l' and isinstance(vv, str): labels.append(vv)
                else: walk(vv)
        elif isinstance(o, list): [walk(z) for z in o]
    walk(f)
    if f.get('need') == 'H':
        for l in labels:
            for num in NUM_RE.findall(l):
                if num not in qn: pr.append('%s: figure label "%s" has %s, which is not in the question' % (e['id'], l, num))
        for kk in ('r', 'h'):
            if kk in f and R(f[kk]['v']) != R(NUM_RE.findall(f[kk]['l'])[0]): pr.append('%s: figure value of %s differs from its label' % (e['id'], kk))
        for side in f.get('sides', {}).values():
            if 'v' in side and R(side['v']) != R(NUM_RE.findall(side['l'].split('=')[-1])[0]): pr.append('%s: side value differs from its label' % e['id'])
        for ang in f.get('angs', {}).values():
            if R(ang['v']) != R(NUM_RE.findall(ang['l'])[0]): pr.append('%s: angle value differs from its label' % e['id'])
    else:   # read from the figure: the figure must be consistent and the text must not give its numbers away
        if f['t'] == 'venn':
            n_ = f['n']
            if n_['a'] + n_['b'] + n_['ab'] + n_['out'] != f['total'] or str(f['total']) not in qn: pr.append('%s: venn total' % e['id'])
        if f['t'] == 'box' and sorted(f['plots'][0]['v']) != f['plots'][0]['v']: pr.append('%s: box plot values not in order' % e['id'])
    return pr

def check_rows(rows, vals=None, content=None, html=None, doc=None, cards=None, y10_q=None):
    """Every problem found, as a list of text (empty = all good)."""
    pr = []
    seen = set()
    for e in rows:
        i = e['id']
        for fld in ('mc', 'idq'):
            if fld in e and fld == 'mc': pr.append('%s: multiple choice (mc) is not allowed' % i)
        if e['ch'] not in UNITS: pr.append('%s: unit %s is not one of the 18 main units' % (i, e['ch']))
        if qid(e) != i: pr.append('%s: the ID of this text is %s' % (i, qid(e)))
        if i in seen: pr.append('%s: twice' % i)
        seen.add(i)
        if not e['h'].strip() or not e['concept'].strip(): pr.append('%s: missing hint or concept' % i)
        if cards is not None and e['concept'] not in cards.get(e['ch'], set()): pr.append('%s: concept "%s" is not a card title of unit %s' % (i, e['concept'], e['ch']))
        if y10_q is not None and e['q'] in y10_q: pr.append('%s: the same text as a Year 10 Practice question' % i)
        if not e['no']: pr.append('%s: no wrong answer' % i)
        if not isinstance(e['alts'], list) or not isinstance(e['ok'], list) or not isinstance(e['no'], list): pr.append('%s: alts, ok and no must be lists' % i)
        if i not in COMPUTE: pr.append('%s: no computed value' % i); continue
        pr += fig_problems(e)
        kind, f = COMPUTE[i] if vals is None else vals[i]
        val = f() if callable(f) else f
        if not same_value(kind, val, e['a']): pr.append('%s: the answer "%s" differs from the computed value %s' % (i, e['a'], val))
        for s in e['alts'] + e['ok']:
            if not same_value(kind, val, s): pr.append('%s: the form "%s" differs from the computed value %s' % (i, s, val))
        for s in e['no']:
            if same_value(kind, val, s) and not (kind in ('expr', 'set') and '√' in s and not Y.surd_simplest(s)): pr.append('%s: the wrong form "%s" is the computed value %s' % (i, s, val))
        if kind in ('expr', 'set') and '√' in e['a'] and not Y.surd_simplest(e['a']): pr.append('%s: the answer is not in simplest surd form' % i)
    # counts
    by = Counter((e['ch'], e['s']) for e in rows)
    for u in UNITS:
        for lv, cnt in LEVELS.items():
            if by[(u, lv)] != cnt: pr.append('unit %d level %s has %d questions, not %d' % (u, lv, by[(u, lv)], cnt))
    if len(rows) != 162: pr.append('%d questions, not 162' % len(rows))
    figs = Counter(e['ch'] for e in rows if 'fig' in e)
    if dict(figs) != FIG_UNITS: pr.append('figures per unit %s, not %s' % (dict(figs), FIG_UNITS))
    # files
    if content is not None:
        want = content_js(rows)
        if content != want: pr.append('content/y10-ability.js is not up to date')
        for e in content.split('\n'):
            if '"id":"y10T' in e or '"ok":' in e or '"no":' in e: pr.append('a check value ("id", "ok" or "no") is in content/y10-ability.js'); break
        if html is not None:
            m = VER_RE.search(html)
            if not m or m.group(2) != version_of(content): pr.append('the AB10_BANK version in index.html is %s, not %s' % (m.group(2) if m else None, version_of(content)))
    if doc is not None and doc != review_md(rows): pr.append('docs/y10-ability-review.md is not up to date')
    return pr

def review_md(rows):
    L = ['# Year 10 ability test bank — review list', '',
         'Generated by `tests/sympy_y10_ability.py --write`. Do not edit by hand: change the generator and rerun it.', '',
         '162 questions: 9 per unit (3 A one-step, 3 B multi-step, 2 C word problems, 1 D challenge) for the 18 main units (never an Extension unit).',
         'Stored in `content/y10-ability.js` (`registerAbilityBank`); shown only in the Year 10 ability test, never in Practice, Review mistakes or the gallery.',
         'Every answer was recomputed with sympy from the numbers in its question and agreed; every alternative form was parsed back and compared.',
         '“Must be rejected” lists typical wrong answers that the app’s marking is tested to reject.', '']
    for u in UNITS:
        L += ['## Unit %d' % u, '']
        for j, e in enumerate([e for e in rows if e['ch'] == u], 1):
            kind = COMPUTE[e['id']][0]
            also = ' · also accepts: ' + ', '.join(e['alts'] + e['ok']) if (e['alts'] or e['ok']) else ' · also accepts: none'
            L += ['- **%d. [%s]** %s%s  ' % (j, e['s'], e['concept'], ' · figure: %s' % e['fig']['t'] if 'fig' in e else ''), '  %s  ' % e['q'],
                  '  **Answer:** %s%s · must be rejected: %s  ' % (e['a'], also, ', '.join(e['no'])), '  *Working:* %s  ' % e['h'], '  *Checked by:* sympy, kind `%s`' % kind, '']
    return '\n'.join(L).rstrip('\n') + '\n'

# ============================================================================ deliberate faults (always run in check mode)
def faults(rows, content, html, doc, cards, y10_q):
    out = []; names = []
    def mut(name, fn, content=None, html=None):   # a row fault is checked without the files, so only the row checks can find it
        r2 = copy.deepcopy(rows); fn(r2); names.append(name)
        if not check_rows(r2, content=content, html=html, cards=cards, y10_q=y10_q): out.append('deliberate fault NOT found: ' + name)
    def row(r2, i): return next(e for e in r2 if e['id'] == i)
    mut('a wrong sign in an answer', lambda r2: row(r2, 'y10T3-1xc6tsa').update(a='3'))
    mut('a wrong answer', lambda r2: row(r2, 'y10T1-0z641th').update(a='527'))
    mut('a missing solution', lambda r2: row(r2, 'y10T5-0y2p40q').update(a='x=9'))
    mut('a wrong level count', lambda r2: row(r2, 'y10T2-1psemag').update(s='A'))
    mut('a figure label that differs from the text', lambda r2: row(r2, 'y10T6-0e3gfbw')['fig']['r'].update(l='7 cm'))
    mut('a Practice question copied into the bank', lambda r2: row(r2, 'y10T1-0z641th').update(q='Find 35% of $260.'))
    mut('a changed question text (the ID no longer matches)', lambda r2: row(r2, 'y10T3-1ajuygc').update(q='Write x/3 + x/5 as a single fraction.'))
    mut('a concept that is not a card title', lambda r2: row(r2, 'y10T8-0swzimi').update(concept='Nothing'))
    mut('a multiple-choice field', lambda r2: row(r2, 'y10T9-1ibi8ek').update(mc=['a']))
    mut('a wrong form accepted (a "no" form that is right)', lambda r2: row(r2, 'y10T16-1bilhqs')['no'].append('45'))
    mut('an alt with another value', lambda r2: row(r2, 'y10T4-1d6hfs7')['alts'].append('$22'))
    mut('a figure type that does not exist', lambda r2: row(r2, 'y10T15-15fs6ft')['fig'].update(t='pie'))
    mut('an Extension unit', lambda r2: row(r2, 'y10T20-1au1dx6').update(ch=120))
    mut('a stale version in index.html', lambda r2: None, content=content, html=VER_RE.sub(lambda m_: m_.group(1) + '0000000000' + m_.group(3), html))
    mut('a stale content file', lambda r2: None, content=content + ' ')
    return names, out

def main():
    write = '--write' in sys.argv
    page = next((a_ for a_ in sys.argv[1:] if a_.endswith('.html')), HTML)   # run-all passes the page under test
    html = open(HTML if write else page, encoding='utf-8', newline='').read()
    if not write and 'const AB10_BANK=' not in html:
        print('this index.html has no Year 10 ability test yet (main before PR 8a): nothing to check'); print('RESULT 1/1'); return
    rows = parse_rows()
    cards = card_titles()
    y10_q = {json.loads('"' + s_ + '"') for s_ in re.findall(r'"q":"((?:[^"\\]|\\.)*)"', open(Y10_JS, encoding='utf-8').read())}
    text = content_js(rows)
    if write:
        open(CONTENT, 'w', encoding='utf-8', newline='\n').write(text)
        ver = version_of(text)
        html = VER_RE.sub(lambda m_: m_.group(1) + ver + m_.group(3), html)
        open(HTML, 'w', encoding='utf-8', newline='').write(html)
        open(DOC, 'w', encoding='utf-8', newline='\n').write(review_md(rows))
        print('written: content/y10-ability.js, the version %s in index.html, docs/y10-ability-review.md' % ver)
    content = open(CONTENT, encoding='utf-8', newline='').read() if os.path.exists(CONTENT) else ''
    doc = open(DOC, encoding='utf-8', newline='').read() if os.path.exists(DOC) else ''
    problems = check_rows(rows, content=content, html=html, doc=doc, cards=cards, y10_q=y10_q)
    if version_of(text) != SHA_CHECK: problems.append('the version of the data is %s, not the check value %s (a copy error)' % (version_of(text), SHA_CHECK))
    names, missed = faults(rows, content, html, doc, cards, y10_q)
    problems += missed
    total = 1 + len(names)
    for p_ in problems[:60]: print('FAIL -', p_)
    print('162 questions, 18 units (3 A, 3 B, 2 C, 1 D each), 6 figures, version %s; %d deliberate faults, %d not found' % (version_of(text), len(names), len(missed)))
    print('RESULT %d/%d' % (total - (1 if [q for q in problems if q not in missed] else 0) - len(missed), total))
    sys.exit(1 if problems else 0)

if __name__ == '__main__':
    main()
