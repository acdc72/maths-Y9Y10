"""Year 10 mock test bank: the only source of content/y10-mock.js (docs/mock-test-y10.md, PR 8b "y10-mock").

90 questions: 3 mock tests (A, B, C) x 2 papers x 15 questions (3 A, 5 B, 4 C, 3 D, in that order), used ONLY by the Year 10 mock test, never in
Practice, Review mistakes or the gallery. p, u, s, q, a, alts, h and fig are the owner-approved text (BANK_JSONL below, owner approval 2026-12-25).
"id", "ok" and "no" are check values: they never go into content/y10-mock.js.
Every answer is computed here from the numbers in its question with sympy (COMPUTE); the stored answer is never copied into the computed value.
The answer, every alt and every "ok" form is then parsed back and compared with it; every "no" form must differ. The last step of every working
(h) must agree with the answer. The parsers are those of tests/sympy_y10_bank.py (one source for the Year 10 answer forms).

Usage (from the repo root or tests/):
  python tests/sympy_y10_mock.py            check everything; content/y10-mock.js, the YM_BANK version in index.html and
                                            docs/y10-mock-review.md must be up to date
  python tests/sympy_y10_mock.py --write    write content/y10-mock.js, the YM_BANK version in index.html and the review doc
Deliberate faults (always run in check mode): a wrong sign, a missing solution, two questions in the wrong order of level, a unit three times in a
paper, a working that ends in another answer, a Practice question copied into the bank, a changed question text (its ID no longer matches), a figure
label that differs from the text, a multiple-choice field, an Extension unit, a check value in the file, a stale version, a stale file.
The near-duplicate rules (words, numbers and shape of the text, as in tests/y10-bank.test.js) are checked by tests/y10-mock.test.js.
"""
import copy, hashlib, itertools, json, math, os, re, sys
from collections import Counter

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sympy_y10_bank as Y   # the Year 10 answer parsers; importing runs no check
from sympy import (Rational as R, Symbol, sqrt, log, expand, simplify, solve, Eq, cancel, pi, sin, cos, tan, asin, acos, oo,
                   Interval, diff, Poly, N as Nf)
from sympy.solvers.inequalities import solve_univariate_inequality
from sympy.calculus.util import minimum

HTML = os.path.join(ROOT, 'index.html')
CONTENT = os.path.join(ROOT, 'content', 'y10-mock.js')
Y10_JS = os.path.join(ROOT, 'content', 'y10.js')
DOC = os.path.join(ROOT, 'docs', 'y10-mock-review.md')
x, y, a, b, k, n, t, c = (Y.SYMS[s] for s in 'x y a b k n t c'.split())
r_any = Symbol('r')
PAPERS = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
PAPER_UNITS = {'1': {2, 3, 4, 5, 7, 9, 11, 14, 17, 20}, '2': {1, 6, 8, 12, 15, 16, 18, 19}}   # 18 main units, never an Extension unit (108, 113, 117, 120)
LEVEL_ORDER = 'A' * 3 + 'B' * 5 + 'C' * 4 + 'D' * 3
FIG_TYPES = ('solid', 'nested', 'tri', 'venn', 'box')
FIG_QUESTIONS = {'A2': [5]}   # the only figure: question 5 of paper A2 (type nested)
SHA_CHECK = '5430ce5cec'   # the version the approved data gives: a different value means a copy error

BANK_JSONL = r'''
{"id":"y10MA1-1xagmp6","p":"A1","u":2,"s":"A","q":"Simplify √75 − √12.","a":"3√3","alts":[],"h":"√75 = 5√3 and √12 = 2√3<br>5√3 − 2√3 = 3√3","ok":[],"no":["√63","7√3"]}
{"id":"y10MA1-05ww88s","p":"A1","u":9,"s":"A","q":"Find the value of 27<sup>2/3</sup>.","a":"9","alts":[],"h":"27<sup>2/3</sup> = (∛27)²<br>= 3² = 9","ok":[],"no":["18","6"]}
{"id":"y10MA1-06ps203","p":"A1","u":20,"s":"A","q":"f(x) = 2x² − 3x. Find f(−4).","a":"44","alts":[],"h":"f(−4) = 2 × (−4)² − 3 × (−4)<br>= 32 + 12 = 44","ok":[],"no":["20","-20"]}
{"id":"y10MA1-0cc04ej","p":"A1","u":3,"s":"B","q":"Factorise 6x² − 11x − 10.","a":"(3x+2)(2x−5)","alts":[],"h":"6 × (−10) = −60. Two numbers with product −60 and sum −11 are −15 and 4<br>6x² − 15x + 4x − 10<br>= 3x(2x − 5) + 2(2x − 5)<br>= (3x + 2)(2x − 5)","ok":["(2x-5)(3x+2)"],"no":["(3x-2)(2x+5)","(6x+2)(x-5)"]}
{"id":"y10MA1-13ytukk","p":"A1","u":4,"s":"B","q":"A line is perpendicular to y = 2x + 7 and passes through (6, 1). Find its equation.","a":"y=−x/2+4","alts":["y=−1/2x+4","x+2y=8","x+2y−8=0","y=−0.5x+4"],"h":"The gradient of the given line is 2, so the perpendicular gradient is −1/2<br>y − 1 = −1/2(x − 6)<br>y = −x/2 + 4","ok":["y=4-x/2","y=-0.5x+4"],"no":["y=2x-11","y=x/2-2"]}
{"id":"y10MA1-1ffszlk","p":"A1","u":5,"s":"B","q":"Solve 3x² − 6x − 2 = 0. Give exact answers.","a":"x=(3±√15)/3","alts":["x=1±√15/3","x=(6±√60)/6","x=(6±2√15)/6"],"h":"a = 3, b = −6, c = −2<br>Δ = (−6)² − 4 × 3 × (−2) = 60<br>x = (6 ± √60)/6 = (6 ± 2√15)/6<br>x = (3 ± √15)/3","ok":["x=(6±√60)/6"],"no":["x=(-3±√15)/3","x=(3±√3)/3"]}
{"id":"y10MA1-1s112fs","p":"A1","u":7,"s":"B","q":"Find the coordinates of the vertex of y = 2x² − 12x + 11.","a":"(3, −7)","alts":[],"h":"x = −b/(2a) = 12/4 = 3<br>y = 2 × 3² − 12 × 3 + 11 = −7<br>The vertex is (3, −7)","ok":["(3,-7)"],"no":["(-3, 65)","(3, 7)"]}
{"id":"y10MA1-157r38h","p":"A1","u":14,"s":"B","q":"Find the value of log<sub>2</sub> 48 − log<sub>2</sub> 3.","a":"4","alts":[],"h":"log<sub>2</sub> 48 − log<sub>2</sub> 3 = log<sub>2</sub> (48 ÷ 3)<br>= log<sub>2</sub> 16 = 4","ok":[],"no":["16","45"]}
{"id":"y10MA1-0cmopy8","p":"A1","u":9,"s":"C","q":"A town has 18 000 people. The population grows by 4% each year. After how many whole years is it first more than 25 000?","a":"9","alts":["9 years"],"h":"After n years there are 18 000 × 1.04<sup>n</sup> people<br>n = 8: about 24 634, which is less than 25 000<br>n = 9: about 25 620, which is more than 25 000<br>So 9 years","ok":[],"no":["8","10"]}
{"id":"y10MA1-0momdqi","p":"A1","u":11,"s":"C","q":"The line y = x + 5 meets the parabola y = x² − 3x at A and B. Find the midpoint of AB.","a":"(2, 7)","alts":[],"h":"At A and B, x² − 3x = x + 5<br>x² − 4x − 5 = 0, so (x − 5)(x + 1) = 0<br>A is (5, 10) and B is (−1, 4)<br>The midpoint is ((5 + (−1))/2, (10 + 4)/2) = (2, 7)","ok":["(2,7)"],"no":["(2, -2)","(3, 7)"]}
{"id":"y10MA1-1wqp5er","p":"A1","u":17,"s":"C","q":"A box is x cm wide, (x + 3) cm long and (x − 2) cm high. Write its volume as a polynomial without brackets.","a":"x³+x²−6x","alts":[],"h":"Volume = x(x + 3)(x − 2)<br>= x(x² + x − 6)<br>= x³ + x² − 6x","ok":["x^3+x^2-6x"],"no":["x^3-6x","x^3+5x^2-6x"]}
{"id":"y10MA1-0ktoa7t","p":"A1","u":7,"s":"C","q":"At $20 a ticket, a show sells 100 tickets. For each $1 added to the price, it sells 4 fewer tickets. What ticket price gives the highest income?","a":"$22.50","alts":["22.5","$22.5"],"h":"Let $p be the amount added. Income = (20 + p)(100 − 4p)<br>The zeros are p = −20 and p = 25<br>The highest income is halfway between them: p = 2.5<br>Ticket price = 20 + 2.5 = $22.50","ok":["22.50"],"no":["$2.50","$25"]}
{"id":"y10MA1-1gbwr04","p":"A1","u":5,"s":"D","q":"For what values of k does 2x² + kx + 8 = 0 have no solutions?","a":"−8<k<8","alts":[],"h":"No solutions means Δ < 0<br>k² − 4 × 2 × 8 < 0, so k² < 64<br>−8 < k < 8","ok":["-8 < k < 8","k>-8 and k<8"],"no":["k<8","k<-8 or k>8"]}
{"id":"y10MA1-13qqduy","p":"A1","u":11,"s":"D","q":"Find the shortest distance from the point (9, 11) to the circle (x + 3)² + (y − 2)² = 36.","a":"9","alts":[],"h":"The centre is (−3, 2) and the radius is 6<br>Distance from (9, 11) to the centre = √(12² + 9²) = 15<br>Shortest distance to the circle = 15 − 6 = 9","ok":[],"no":["15","21","6"]}
{"id":"y10MA1-1xi3csq","p":"A1","u":14,"s":"D","q":"Solve log<sub>2</sub> x + log<sub>2</sub> (x − 6) = 4.","a":"x=8","alts":["8"],"h":"log<sub>2</sub> x(x − 6) = 4, so x(x − 6) = 2⁴ = 16<br>x² − 6x − 16 = 0, so (x − 8)(x + 2) = 0<br>x = 8 or x = −2<br>x − 6 must be positive, so x = 8","ok":[],"no":["x=8 or x=-2","x=-2"]}
{"id":"y10MA2-1i8uw8q","p":"A2","u":15,"s":"A","q":"A bag has 4 green, 6 yellow and 5 white balls. One ball is taken at random. Find the probability that it is not yellow.","a":"3/5","alts":["9/15","0.6","60%"],"h":"There are 15 balls, and 4 + 5 = 9 of them are not yellow<br>9/15 = 3/5","ok":[],"no":["2/5","9/6"]}
{"id":"y10MA2-19it0si","p":"A2","u":19,"s":"A","q":"Find the exact value of sin 240°.","a":"−√3/2","alts":[],"h":"240° is in the third quadrant, where sine is negative<br>The related angle is 240° − 180° = 60°<br>sin 240° = −sin 60° = −√3/2","ok":["-√3/2"],"no":["√3/2","-1/2"]}
{"id":"y10MA2-1wiwmzn","p":"A2","u":6,"s":"A","q":"A sphere has a diameter of 14 cm. Find its surface area, in terms of π.","a":"196π","alts":["196π cm²"],"h":"The radius is 7 cm<br>Surface area = 4πr² = 4 × π × 7²<br>= 196π cm²","ok":[],"no":["784π","49π","196"]}
{"id":"y10MA2-1cpmpsx","p":"A2","u":1,"s":"B","q":"$15 000 is invested at 5.2% p.a. The interest is added every 6 months. Find the value after 4 years, to the nearest cent.","a":"$18419.17","alts":[],"h":"The rate for 6 months is 5.2% ÷ 2 = 2.6%<br>There are 4 × 2 = 8 periods<br>Value = 15 000 × 1.026⁸<br>= $18 419.17","ok":["18419.17"],"no":["18371.91","16621.90"]}
{"id":"y10MA2-096hb5j","p":"A2","u":8,"s":"B","q":"In △ABC, P lies on AB and Q lies on AC, with PQ ∥ BC. AP = 9 cm, PB = 6 cm and AQ = 12 cm. Find QC.","a":"8","alts":["8 cm","QC=8"],"h":"PQ is parallel to BC, so AP/PB = AQ/QC<br>9/6 = 12/QC<br>QC = 12 × 6 ÷ 9 = 8 cm","fig":{"t":"nested","need":"H","pts":["A","B","C","P","Q"],"sides":{"AP":{"l":"9 cm","v":9},"PB":{"l":"6 cm","v":6},"AQ":{"l":"12 cm","v":12}}},"ok":[],"no":["20","4.5"]}
{"id":"y10MA2-02nrr36","p":"A2","u":12,"s":"B","q":"In △ABC, AB = 10 cm, ∠A = 62° and ∠C = 47°. Find BC, correct to 1 decimal place.","a":"12.1","alts":["12.1 cm"],"h":"BC is opposite ∠A and AB is opposite ∠C<br>BC/sin 62° = 10/sin 47°<br>BC = 10 × sin 62° ÷ sin 47°<br>= 12.1 cm","ok":[],"no":["8.3","12"]}
{"id":"y10MA2-0agei6v","p":"A2","u":16,"s":"B","q":"y is inversely proportional to x³, and y = 24 when x = 2. Find y when x = 4.","a":"3","alts":["y=3"],"h":"y = k/x³, so k = 24 × 2³ = 192<br>When x = 4, y = 192 ÷ 64 = 3","ok":[],"no":["12","192"]}
{"id":"y10MA2-1yovns5","p":"A2","u":18,"s":"B","q":"Find the interquartile range of 12, 15, 15, 18, 21, 24, 26, 31.","a":"10","alts":[],"h":"Lower half: 12, 15, 15, 18. Lower quartile = (15 + 15)/2 = 15<br>Upper half: 21, 24, 26, 31. Upper quartile = (24 + 26)/2 = 25<br>Interquartile range = 25 − 15 = 10","ok":[],"no":["19","9"]}
{"id":"y10MA2-1alh3qx","p":"A2","u":1,"s":"C","q":"A laptop costs $2500. It loses 20% of its value in the first year, and then 15% of its value each year after that. Find its value after 3 years.","a":"$1445","alts":["1445"],"h":"After the first year: 2500 × 0.8 = $2000<br>There are 2 more years at 15%: 2000 × 0.85²<br>= $1445","ok":["$1 445"],"no":["1250","1535.31"]}
{"id":"y10MA2-0ar0i5y","p":"A2","u":6,"s":"C","q":"A box-shaped tank is 60 cm long, 40 cm wide and 30 cm high. It is full of water. All the water is poured into an empty cylinder with radius 25 cm, and no water spills. How deep is the water in the cylinder, correct to 1 decimal place?","a":"36.7","alts":["36.7 cm"],"h":"Volume of water = 60 × 40 × 30 = 72 000 cm³<br>π × 25² × h = 72 000<br>h = 72 000 ÷ (625π) = 36.7 cm","ok":[],"no":["115.2","917.3"]}
{"id":"y10MA2-1mvx2wi","p":"A2","u":12,"s":"C","q":"A regular hexagon has sides of 6 cm. Find its area, as an exact value.","a":"54√3","alts":["54√3 cm²"],"h":"The hexagon is made of 6 equilateral triangles with sides of 6 cm<br>Area of one triangle = 1/2 × 6 × 6 × sin 60° = 9√3<br>6 × 9√3 = 54√3 cm²","ok":[],"no":["9√3","54"]}
{"id":"y10MA2-1fk71dh","p":"A2","u":15,"s":"C","q":"In a group of 110 students, 65 play a sport, 43 play a musical instrument and 25 do both. One student is chosen at random. Given that the student does not play a sport, find the probability that the student plays an instrument.","a":"2/5","alts":["18/45","0.4","40%"],"h":"110 − 65 = 45 students do not play a sport<br>43 − 25 = 18 of them play an instrument<br>18/45 = 2/5","ok":[],"no":["9/55","43/110","43/45"]}
{"id":"y10MA2-1f1q0pr","p":"A2","u":19,"s":"D","q":"Solve tan² x = 3 for 0° ≤ x ≤ 360°.","a":"x=60°, x=120°, x=240° or x=300°","alts":["60,120,240,300"],"h":"tan x = √3 or tan x = −√3<br>tan x = √3: x = 60° or 240°<br>tan x = −√3: x = 120° or 300°","ok":["60°, 120°, 240°, 300°"],"no":["x=60° or x=240°","60,120"]}
{"id":"y10MA2-1ntm3la","p":"A2","u":18,"s":"D","q":"Two classes have the same number of students and the same mean mark. The standard deviation is 6 in one class and 8 in the other. The marks of the two classes are put together. Find the standard deviation of all the marks, correct to 1 decimal place.","a":"7.1","alts":[],"h":"The mean of all the marks is the same as before<br>The mean of the squared distances from the mean is 6² = 36 in one class and 8² = 64 in the other<br>The classes are the same size, so for all the marks it is (36 + 64)/2 = 50<br>√50 = 7.1","ok":[],"no":["7","7.0","14"]}
{"id":"y10MA2-12ifj13","p":"A2","u":16,"s":"D","q":"The power P of a wind turbine is directly proportional to the square of its diameter d and to the cube of the wind speed v. d decreases by 10% and v increases by 10%. Find the percentage increase in P, correct to 1 decimal place.","a":"7.8","alts":["7.8%"],"h":"P = kd²v³<br>P is multiplied by 0.9² × 1.1³ = 0.81 × 1.331 = 1.078…<br>The increase is 7.8%","ok":[],"no":["10","-2","107.8"]}
{"id":"y10MB1-0fj7847","p":"B1","u":4,"s":"A","q":"Find the x-intercept of the line 3x − 5y = 18.","a":"6","alts":["x=6","(6, 0)"],"h":"On the x-axis, y = 0<br>3x = 18, so x = 6","ok":[],"no":["-18/5","18"]}
{"id":"y10MB1-112bcjy","p":"B1","u":14,"s":"A","q":"Find the value of log<sub>5</sub> √5.","a":"1/2","alts":["0.5"],"h":"√5 = 5<sup>1/2</sup><br>So log<sub>5</sub> √5 = 1/2","ok":[],"no":["2","√5"]}
{"id":"y10MB1-0l9pk88","p":"B1","u":17,"s":"A","q":"Solve (x + 3)(x − 5)(2x − 1) = 0.","a":"x=−3, x=5 or x=1/2","alts":[],"h":"One of the factors must be 0<br>x + 3 = 0, x − 5 = 0 or 2x − 1 = 0<br>x = −3, x = 5 or x = 1/2","ok":["-3, 5, 0.5","1/2, 5, -3"],"no":["x=3, x=-5 or x=-1/2","x=-3 or x=5"]}
{"id":"y10MB1-07bn0q0","p":"B1","u":2,"s":"B","q":"Rationalise the denominator and simplify: 6/(√7 − 2).","a":"2√7+4","alts":["2(√7+2)"],"h":"Multiply the top and the bottom by √7 + 2<br>= 6(√7 + 2)/(7 − 4)<br>= 2(√7 + 2) = 2√7 + 4","ok":["4+2√7"],"no":["2√7-4","6√7+12"]}
{"id":"y10MB1-0907rsd","p":"B1","u":5,"s":"B","q":"Solve 2x² + x − 21 = 0.","a":"x=3 or x=−7/2","alts":[],"h":"2 × (−21) = −42. Two numbers with product −42 and sum 1 are 7 and −6<br>(2x + 7)(x − 3) = 0<br>x = −7/2 or x = 3","ok":["3, -3.5"],"no":["x=-3 or x=7/2","3"]}
{"id":"y10MB1-1y63qzl","p":"B1","u":7,"s":"B","q":"Solve x² + 2x − 35 ≤ 0.","a":"−7≤x≤5","alts":[],"h":"(x + 7)(x − 5) ≤ 0, so the zeros are −7 and 5<br>The parabola opens up, so it is on or below the x-axis between the zeros<br>−7 ≤ x ≤ 5","ok":["-7<=x<=5","x≥-7 and x≤5"],"no":["x≤-7 or x≥5","-5≤x≤7","-7<x<5"]}
{"id":"y10MB1-0vl29kt","p":"B1","u":9,"s":"B","q":"Solve 4<sup>x</sup> = 1/32.","a":"x=−5/2","alts":["−5/2","−2.5"],"h":"4<sup>x</sup> = 2<sup>2x</sup> and 1/32 = 2<sup>−5</sup><br>2x = −5<br>x = −5/2","ok":["-2.5"],"no":["5/2","-8","-2/5"]}
{"id":"y10MB1-1lbtsvf","p":"B1","u":20,"s":"B","q":"Find the domain of y = √(12 − 3x).","a":"x≤4","alts":[],"h":"The number under the root cannot be negative: 12 − 3x ≥ 0<br>−3x ≥ −12<br>x ≤ 4 (the sign turns around)","ok":["x<=4"],"no":["x≥4","x<4","x≤-4"]}
{"id":"y10MB1-191id7w","p":"B1","u":3,"s":"C","q":"Mia walks up a hill path at 3 km/h. She comes back down the same path at 5 km/h. The whole walk takes 4 hours. How long is the path, one way?","a":"7.5","alts":["7.5 km","15/2"],"h":"Let the path be x km. Time up = x/3 hours and time down = x/5 hours<br>x/3 + x/5 = 4<br>5x + 3x = 60, so 8x = 60<br>x = 7.5 km","ok":[],"no":["15","16"]}
{"id":"y10MB1-1c9uios","p":"B1","u":11,"s":"C","q":"A circle has a radius of 4. It touches the x-axis and the y-axis, and its centre is in the second quadrant. Write the equation of the circle.","a":"(x + 4)² + (y − 4)² = 16","alts":["(y−4)²+(x+4)²=16"],"h":"The centre is 4 units from each axis<br>In the second quadrant x is negative and y is positive, so the centre is (−4, 4)<br>(x + 4)² + (y − 4)² = 16","ok":[],"no":["(x-4)²+(y-4)²=16","(x+4)²+(y-4)²=4"]}
{"id":"y10MB1-0wzpo7e","p":"B1","u":4,"s":"C","q":"A boat travels 36 km down a river in 2 hours. It takes 3 hours to come back. The speed of the boat in still water and the speed of the river do not change. Find the speed of the river, in km/h.","a":"3","alts":["3 km/h"],"h":"Down the river: 36 ÷ 2 = 18 km/h. Coming back: 36 ÷ 3 = 12 km/h<br>Boat + river = 18 and boat − river = 12<br>Subtract: 2 × river = 6<br>River = 3 km/h","ok":[],"no":["15","6"]}
{"id":"y10MB1-1ijxq1v","p":"B1","u":17,"s":"C","q":"A cube has edges x cm long. Every edge is made 2 cm longer. Find how much the volume increases, as a polynomial in x.","a":"6x²+12x+8","alts":[],"h":"New volume = (x + 2)³ = x³ + 6x² + 12x + 8<br>Increase = (x + 2)³ − x³<br>= 6x² + 12x + 8","ok":["6x^2+12x+8","8+12x+6x²"],"no":["8","x³+6x²+12x+8","6x²+8"]}
{"id":"y10MB1-14hcyov","p":"B1","u":5,"s":"D","q":"One solution of x² − 12x + k = 0 is three times the other solution. Find k.","a":"27","alts":["k=27"],"h":"Let the solutions be p and 3p<br>(x − p)(x − 3p) = x² − 4px + 3p²<br>4p = 12, so p = 3<br>k = 3p² = 27","ok":[],"no":["36","9"]}
{"id":"y10MB1-1p03ctn","p":"B1","u":9,"s":"D","q":"Solve 2<sup>x</sup> × 4<sup>x + 1</sup> = 16<sup>x − 1</sup>.","a":"x=6","alts":["6"],"h":"Write everything as a power of 2<br>2<sup>x</sup> × 2<sup>2x + 2</sup> = 2<sup>4x − 4</sup><br>3x + 2 = 4x − 4<br>x = 6","ok":[],"no":["3","-6"]}
{"id":"y10MB1-0ir1v93","p":"B1","u":20,"s":"D","q":"The graph of y = x² is moved, but not stretched or reflected. The new graph passes through (1, 7) and (5, 7). Write the equation of the new graph.","a":"y=(x−3)²+3","alts":["y=x²−6x+12"],"h":"The two points have the same height, so the axis of symmetry is halfway: x = 3<br>y = (x − 3)² + k<br>At (1, 7): 7 = 4 + k, so k = 3<br>y = (x − 3)² + 3","ok":["y=(x-3)^2+3"],"no":["y=(x-3)²+7","y=(x+3)²+3"]}
{"id":"y10MB2-1bm414h","p":"B2","u":16,"s":"A","q":"y ∝ √x, and y = 15 when x = 9. Find y when x = 16.","a":"20","alts":["y=20"],"h":"y = k√x, so 15 = 3k and k = 5<br>When x = 16, y = 5 × 4 = 20","ok":[],"no":["80/3","5"]}
{"id":"y10MB2-1gv6n19","p":"B2","u":1,"s":"A","q":"Increase $360 by 15%.","a":"$414","alts":["414"],"h":"360 × 1.15 = $414","ok":[],"no":["54","375","306"]}
{"id":"y10MB2-0aw2oxz","p":"B2","u":18,"s":"A","q":"A data set has a mean of 40 and a standard deviation of 5. What value is 3 standard deviations above the mean?","a":"55","alts":[],"h":"40 + 3 × 5 = 55","ok":[],"no":["43","25","120"]}
{"id":"y10MB2-0f6j5hf","p":"B2","u":6,"s":"B","q":"A cone has a radius of 8 cm and a perpendicular height of 15 cm. Find its curved surface area, in terms of π.","a":"136π","alts":["136π cm²"],"h":"Slant height = √(8² + 15²) = 17 cm<br>Curved surface area = πrl = π × 8 × 17<br>= 136π cm²","ok":[],"no":["120π","200π","320π"]}
{"id":"y10MB2-11hh11y","p":"B2","u":12,"s":"B","q":"Two sides of a triangle are 9 cm and 20 cm, and its area is 45 cm². The angle between these two sides is acute. Find this angle.","a":"30°","alts":["30"],"h":"45 = 1/2 × 9 × 20 × sin θ = 90 sin θ<br>sin θ = 1/2<br>θ is acute, so θ = 30°","ok":[],"no":["60°","150°"]}
{"id":"y10MB2-05moax7","p":"B2","u":15,"s":"B","q":"P(A) = 0.4, P(B) = 0.6 and P(A | B) = 0.25. Find P(A ∪ B).","a":"0.85","alts":["17/20","85%"],"h":"P(A ∩ B) = P(A | B) × P(B) = 0.25 × 0.6 = 0.15<br>P(A ∪ B) = 0.4 + 0.6 − 0.15 = 0.85","ok":[],"no":["0.15","1","0.75"]}
{"id":"y10MB2-1apaq80","p":"B2","u":19,"s":"B","q":"Solve 2 sin x = √2 for 0° ≤ x ≤ 360°.","a":"x=45° or x=135°","alts":["45,135"],"h":"sin x = √2/2, so the related angle is 45°<br>Sine is positive in the first and second quadrants<br>x = 45° or x = 180° − 45° = 135°","ok":["45°, 135°"],"no":["x=45°","x=45° or x=315°"]}
{"id":"y10MB2-1hofsci","p":"B2","u":8,"s":"B","q":"Each interior angle of a regular polygon is 156°. How many sides does the polygon have?","a":"15","alts":["15 sides"],"h":"Each exterior angle is 180° − 156° = 24°<br>360 ÷ 24 = 15 sides","ok":[],"no":["24","13"]}
{"id":"y10MB2-079w8lr","p":"B2","u":18,"s":"C","q":"In Test 1 the class mean is 60 and the standard deviation is 12. Leo scores 78. In Test 2 the mean is 58 and the standard deviation is 8. Which mark in Test 2 is just as good as 78 in Test 1, compared with the class?","a":"70","alts":[],"h":"Leo is 78 − 60 = 18 marks above the mean<br>18 ÷ 12 = 1.5 standard deviations<br>In Test 2: 58 + 1.5 × 8 = 70","ok":[],"no":["76","66"]}
{"id":"y10MB2-1swak9s","p":"B2","u":6,"s":"C","q":"A bowl is a hemisphere with a radius of 9 cm. It is full of water. All the water is poured into an empty cylinder with a radius of 6 cm, and no water spills. How deep is the water in the cylinder?","a":"13.5","alts":["13.5 cm","27/2"],"h":"Volume of the bowl = 2/3 × π × 9³ = 486π cm³<br>π × 6² × h = 486π<br>h = 486 ÷ 36 = 13.5 cm","ok":[],"no":["27","6.75"]}
{"id":"y10MB2-150j5w4","p":"B2","u":1,"s":"C","q":"Sam wants to have $20 000 in 5 years. The bank pays 6% p.a., compounded yearly. How much must Sam invest now? Answer to the nearest dollar.","a":"$14945","alts":["14945"],"h":"Let the amount be $P<br>P × 1.06⁵ = 20 000<br>P = 20 000 ÷ 1.06⁵ = $14 945","ok":["$14 945"],"no":["14000","26765","15385"]}
{"id":"y10MB2-0h1lgz2","p":"B2","u":16,"s":"C","q":"The mass of a metal ball is directly proportional to the cube of its radius. A ball with a radius of 4 cm has a mass of 320 g. Find the radius of a ball of the same metal with a mass of 1080 g.","a":"6","alts":["6 cm"],"h":"m = kr³, so 320 = 64k and k = 5<br>1080 = 5r³, so r³ = 216<br>r = 6 cm","ok":[],"no":["13.5","216"]}
{"id":"y10MB2-1eirjl8","p":"B2","u":12,"s":"D","q":"One angle of a triangle is 60°. The side opposite this angle is 19 cm long. Another side is 5 cm long. Find the length of the third side.","a":"21","alts":["21 cm"],"h":"Let the third side be x cm and use the cosine rule<br>19² = 5² + x² − 2 × 5 × x × cos 60°<br>x² − 5x − 336 = 0, so (x − 21)(x + 16) = 0<br>x is positive, so x = 21 cm","ok":["x=21"],"no":["16","18.3","-16"]}
{"id":"y10MB2-07lfa55","p":"B2","u":15,"s":"D","q":"A sensor works with probability 0.8. The sensors work independently. A machine is safe if at least one sensor works. What is the smallest number of sensors that makes the probability of a safe machine more than 0.999?","a":"5","alts":["5 sensors"],"h":"With n sensors, P(all fail) = 0.2<sup>n</sup><br>We need 0.2<sup>n</sup> < 0.001<br>0.2⁴ = 0.0016 is too big and 0.2⁵ = 0.00032 is small enough<br>So 5 sensors","ok":[],"no":["4","6"]}
{"id":"y10MB2-16fwx1l","p":"B2","u":8,"s":"D","q":"△ABC is right-angled at B, with AB = 6 cm and BC = 12 cm. A square BDEF is drawn inside the triangle, with D on AB, E on AC and F on BC. Find the side length of the square.","a":"4","alts":["4 cm"],"h":"Let the side be s cm. DE ∥ BC, so △ADE is similar to △ABC<br>AD/AB = DE/BC, so (6 − s)/6 = s/12<br>12(6 − s) = 6s, so 72 = 18s<br>s = 4 cm","ok":[],"no":["6","3","4.5"]}
{"id":"y10MC1-00y2kvc","p":"C1","u":5,"s":"A","q":"Solve x² + 3x − 40 = 0.","a":"x=5 or x=−8","alts":[],"h":"Two numbers with product −40 and sum 3 are 8 and −5<br>(x + 8)(x − 5) = 0<br>x = −8 or x = 5","ok":["5, -8"],"no":["x=-5 or x=8","5"]}
{"id":"y10MC1-15f2y7g","p":"C1","u":11,"s":"A","q":"Write the equation of the circle with centre (2, −6) and radius 3.","a":"(x − 2)² + (y + 6)² = 9","alts":[],"h":"The circle with centre (h, k) and radius r is (x − h)² + (y − k)² = r²<br>(x − 2)² + (y + 6)² = 9","ok":["(x-2)^2+(y+6)^2=9"],"no":["(x+2)²+(y-6)²=9","(x-2)²+(y+6)²=3"]}
{"id":"y10MC1-17p9g3c","p":"C1","u":3,"s":"A","q":"Solve 4(x − 3) = x + 9.","a":"x=7","alts":["7"],"h":"4x − 12 = x + 9<br>3x = 21<br>x = 7","ok":[],"no":["4","-1"]}
{"id":"y10MC1-0lmjopa","p":"C1","u":17,"s":"B","q":"Factorise 2x³ + 2x² − 24x completely.","a":"2x(x+4)(x−3)","alts":[],"h":"Take out the common factor 2x: 2x(x² + x − 12)<br>Two numbers with product −12 and sum 1 are 4 and −3<br>= 2x(x + 4)(x − 3)","ok":["2x(x-3)(x+4)"],"no":["2x(x²+x-12)","2x(x-4)(x+3)","x(x+4)(x-3)"]}
{"id":"y10MC1-0zhhjkp","p":"C1","u":20,"s":"B","q":"Find the range of y = √(x − 2) + 5.","a":"y≥5","alts":[],"h":"A square root is never negative: √(x − 2) ≥ 0<br>Add 5: y ≥ 5","ok":["y>=5"],"no":["y≥2","x≥2","y>5"]}
{"id":"y10MC1-0kzeisr","p":"C1","u":9,"s":"B","q":"Find the value of (4/9)<sup>−3/2</sup>, as a fraction.","a":"27/8","alts":["3.375"],"h":"A negative index turns the fraction upside down: (9/4)<sup>3/2</sup><br>= (√(9/4))³ = (3/2)³<br>= 27/8","ok":[],"no":["8/27","-8/27","2/3"]}
{"id":"y10MC1-02m3puj","p":"C1","u":2,"s":"B","q":"Expand and simplify (2√5 − 3)(2√5 + 3).","a":"11","alts":[],"h":"This is a difference of two squares<br>= (2√5)² − 3²<br>= 20 − 9 = 11","ok":[],"no":["29","20","11√5"]}
{"id":"y10MC1-0cbicob","p":"C1","u":14,"s":"B","q":"Solve log<sub>2</sub> x = 3 + log<sub>2</sub> 5.","a":"x=40","alts":["40"],"h":"3 = log<sub>2</sub> 8<br>log<sub>2</sub> x = log<sub>2</sub> 8 + log<sub>2</sub> 5 = log<sub>2</sub> 40<br>x = 40","ok":[],"no":["15","13","8"]}
{"id":"y10MC1-0lmxjuk","p":"C1","u":7,"s":"C","q":"An arch has the shape of a parabola. It is 8 m wide at ground level and 6 m high in the middle. Find the height of the arch at a point on the ground 1 m from one end.","a":"2.625","alts":["2.625 m","21/8"],"h":"Put one end at x = 0 and the other at x = 8: h = ax(8 − x)<br>In the middle, x = 4 and h = 6: 6 = 16a, so a = 3/8<br>At x = 1: h = 3/8 × 1 × 7 = 2.625 m","ok":[],"no":["1.5","0.75"]}
{"id":"y10MC1-0xcq3k6","p":"C1","u":4,"s":"C","q":"The line 2x + 3y = 12, the x-axis and the y-axis make a triangle. Find the area of the triangle.","a":"12","alts":["12 square units"],"h":"When y = 0, x = 6. When x = 0, y = 4<br>The triangle has a right angle at (0, 0) with sides 6 and 4<br>Area = 1/2 × 6 × 4 = 12 square units","ok":[],"no":["24","6"]}
{"id":"y10MC1-08hk73u","p":"C1","u":11,"s":"C","q":"A bus for a school trip costs $600, shared equally by n students. Each student also pays $15 for a ticket. What is the smallest number of students that makes the total cost per student $35 or less?","a":"30","alts":["30 students"],"h":"Cost per student: y = 600/n + 15<br>600/n + 15 = 35, so 600/n = 20 and n = 30<br>The cost gets smaller when n gets bigger, so the smallest number is 30","ok":["n=30"],"no":["18","20","40"]}
{"id":"y10MC1-07k4nd2","p":"C1","u":14,"s":"C","q":"The amount of a medicine in the blood after t hours is M = 80 × 0.7<sup>t</sup> mg. After how many hours is 10 mg left? Answer correct to 2 decimal places.","a":"5.83","alts":["5.83 hours","t=5.83"],"h":"80 × 0.7<sup>t</sup> = 10, so 0.7<sup>t</sup> = 0.125<br>t = log 0.125 ÷ log 0.7<br>= 5.83 hours","ok":[],"no":["2.92","0.13"]}
{"id":"y10MC1-1jgcwxq","p":"C1","u":2,"s":"D","q":"x = √3 + √2. Find the value of x² + 1/x².","a":"10","alts":[],"h":"x² = 3 + 2√6 + 2 = 5 + 2√6<br>1/x = √3 − √2 (rationalise the denominator)<br>1/x² = 5 − 2√6<br>x² + 1/x² = 10","ok":[],"no":["5","10+4√6"]}
{"id":"y10MC1-1dqfk17","p":"C1","u":7,"s":"D","q":"For what values of x is the parabola y = x² − 4 below the line y = 3x?","a":"−1<x<4","alts":[],"h":"x² − 4 < 3x, so x² − 3x − 4 < 0<br>(x − 4)(x + 1) < 0, so the zeros are −1 and 4<br>−1 < x < 4","ok":["-1<x<4","x>-1 and x<4"],"no":["x<-1 or x>4","-4<x<1","-2<x<2"]}
{"id":"y10MC1-0d1bnla","p":"C1","u":17,"s":"D","q":"Solve (x² − 9)(x² − 2x) < 0.","a":"−3<x<0 or 2<x<3","alts":[],"h":"Factorise: x(x − 2)(x − 3)(x + 3) < 0. The zeros are −3, 0, 2 and 3<br>For x > 3 every factor is positive. The sign changes at each zero<br>The product is negative between 2 and 3, and between −3 and 0<br>−3 < x < 0 or 2 < x < 3","ok":["2<x<3 or -3<x<0"],"no":["x<-3 or 0<x<2 or x>3","-3<x<3","0<x<2"]}
{"id":"y10MC2-1hr9xsp","p":"C2","u":12,"s":"A","q":"Find the exact value of sin 135°.","a":"√2/2","alts":["1/√2"],"h":"sin 135° = sin (180° − 135°) = sin 45°<br>= √2/2","ok":[],"no":["-√2/2","1/2"]}
{"id":"y10MC2-1c90fz4","p":"C2","u":8,"s":"A","q":"Find the sum of the interior angles of a polygon with 8 sides.","a":"1080°","alts":["1080"],"h":"Angle sum = (8 − 2) × 180°<br>= 1080°","ok":[],"no":["1440°","135°"]}
{"id":"y10MC2-1tpi024","p":"C2","u":15,"s":"A","q":"Two dice are rolled. Find the probability that both dice show a number greater than 4.","a":"1/9","alts":["4/36"],"h":"On one die, 5 and 6 are greater than 4: the probability is 2/6 = 1/3<br>1/3 × 1/3 = 1/9","ok":[],"no":["1/3","1/4","2/9"]}
{"id":"y10MC2-0rkuk6f","p":"C2","u":18,"s":"B","q":"Use σ on your calculator to find the standard deviation of 12, 15, 15, 16, 20, 24, correct to 1 decimal place.","a":"3.9","alts":[],"h":"The mean is 102 ÷ 6 = 17<br>The squared distances from the mean are 25, 4, 4, 1, 9 and 49, and their sum is 92<br>σ = √(92 ÷ 6) = 3.9","ok":[],"no":["4.3","15.3","17"]}
{"id":"y10MC2-0mygwpy","p":"C2","u":19,"s":"B","q":"Solve √3 tan x = 1 for 0° ≤ x ≤ 360°.","a":"x=30° or x=210°","alts":["30,210"],"h":"tan x = 1/√3, so the related angle is 30°<br>Tangent is positive in the first and third quadrants<br>x = 30° or x = 180° + 30° = 210°","ok":["30°, 210°"],"no":["x=30° or x=150°","x=30°"]}
{"id":"y10MC2-1juoo0d","p":"C2","u":6,"s":"B","q":"Two bottles are similar in shape. Their heights are 15 cm and 20 cm. The smaller bottle holds 540 mL. How much does the larger bottle hold, in mL?","a":"1280","alts":["1280 mL"],"h":"Length scale factor = 20/15 = 4/3<br>Volume scale factor = (4/3)³ = 64/27<br>540 × 64/27 = 1280 mL","ok":["1 280"],"no":["720","960"]}
{"id":"y10MC2-15m16ki","p":"C2","u":1,"s":"B","q":"The price of a train pass goes up by 8%. The new price is $702. Find the old price.","a":"$650","alts":["650"],"h":"New price = 108% of the old price<br>Old price = 702 ÷ 1.08 = $650","ok":[],"no":["645.84","758.16"]}
{"id":"y10MC2-0ox4wx6","p":"C2","u":16,"s":"B","q":"y is inversely proportional to the square of x. The value of x is doubled. Find the percentage decrease in y.","a":"75","alts":["75%"],"h":"y = k/x²<br>When x is doubled, y is multiplied by 1/2² = 1/4<br>1/4 is 25%, so the decrease is 75%","ok":[],"no":["25","50","400"]}
{"id":"y10MC2-0fwfsf8","p":"C2","u":12,"s":"C","q":"The hour hand of a clock is 6 cm long and the minute hand is 9 cm long. Find the distance between the tips of the hands at 4 o'clock, correct to 1 decimal place.","a":"13.1","alts":["13.1 cm"],"h":"At 4 o'clock the angle between the hands is 4 × 30° = 120°<br>d² = 6² + 9² − 2 × 6 × 9 × cos 120°<br>= 117 + 54 = 171<br>d = 13.1 cm","ok":[],"no":["7.9","10.8","15"]}
{"id":"y10MC2-0sdn4nx","p":"C2","u":8,"s":"C","q":"A street light is 5.4 m above the ground. Ella is 1.8 m tall and stands 6 m from the base of the light pole. How long is her shadow on the ground?","a":"3","alts":["3 m"],"h":"Let the shadow be s m. The two right-angled triangles are similar<br>s/(s + 6) = 1.8/5.4 = 1/3<br>3s = s + 6<br>s = 3 m","ok":[],"no":["2","9"]}
{"id":"y10MC2-1o9ohc1","p":"C2","u":15,"s":"C","q":"A team wins each match with probability 0.7. The matches are independent. Find the probability that the team wins exactly 2 of its next 3 matches.","a":"0.441","alts":["441/1000","44.1%"],"h":"One order is win, win, lose: 0.7 × 0.7 × 0.3 = 0.147<br>The loss can be in match 1, 2 or 3, so there are 3 orders<br>3 × 0.147 = 0.441","ok":[],"no":["0.147","0.49","0.784"]}
{"id":"y10MC2-178eq2c","p":"C2","u":1,"s":"C","q":"Loan A charges simple interest of 12% p.a. Loan B charges 1% per month, compounded monthly. Kai borrows $8000 for one year and pays it all back at the end. How much more does Loan B cost than Loan A? Answer to the nearest cent.","a":"$54.60","alts":["54.60"],"h":"Loan A: 8000 × 1.12 = $8960<br>Loan B: 8000 × 1.01¹² = $9014.60<br>9014.60 − 8960 = $54.60","ok":[],"no":["0","9014.60","1014.60"]}
{"id":"y10MC2-0lsqsq9","p":"C2","u":6,"s":"D","q":"The height of a closed cylinder is equal to its diameter. Its total surface area is 150π cm². Find its volume, in terms of π.","a":"250π","alts":["250π cm³"],"h":"The height is h = 2r<br>Surface area = 2πr² + 2πr × 2r = 6πr²<br>6r² = 150, so r = 5 and h = 10<br>Volume = π × 5² × 10 = 250π cm³","ok":[],"no":["125π","500π","150π"]}
{"id":"y10MC2-0qzmtr1","p":"C2","u":18,"s":"D","q":"The lower quartile of a data set is 18 and the upper quartile is q. An outlier is a value more than 1.5 × IQR above the upper quartile. The value 43 is exactly on this limit. Find q.","a":"28","alts":["q=28"],"h":"IQR = q − 18<br>q + 1.5(q − 18) = 43<br>2.5q − 27 = 43, so 2.5q = 70<br>q = 28","ok":[],"no":["25","34"]}
{"id":"y10MC2-0g7idfe","p":"C2","u":19,"s":"D","q":"The depth of water at a jetty is d = 6 + 3 cos (30t)° metres, where t is the number of hours after midnight. For how many hours from midnight to noon is the water deeper than 7.5 m?","a":"4","alts":["4 hours"],"h":"6 + 3 cos (30t)° > 7.5, so cos (30t)° > 1/2<br>From midnight to noon, 30t goes from 0 to 360<br>cos (30t)° = 1/2 when 30t = 60 or 300, so t = 2 or t = 10<br>The water is deeper from t = 0 to 2 and from t = 10 to 12: 4 hours","ok":[],"no":["2","8","10"]}
'''

# ============================================================================ computed values (kind, f): one per question, by ID
ROW = {}   # id -> the data line (set by parse_rows)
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
def xs(rel, v=None): return solve_univariate_inequality(rel, v if v is not None else x, relational=False)
def first_n(f):   # the smallest whole n >= 1 where f(n) is true
    return next(i for i in range(1, 1000) if f(i))

COMPUTE = {
 # paper A1
 'y10MA1-1xagmp6': ('expr', lambda: sqrt(75) - sqrt(12)),
 'y10MA1-05ww88s': ('num', lambda: R(27) ** R(2, 3)),
 'y10MA1-06ps203': ('num', lambda: (lambda f_: f_(-4))(lambda v_: 2 * v_ ** 2 - 3 * v_)),
 'y10MA1-0cc04ej': ('factfull', lambda: 6 * x ** 2 - 11 * x - 10),
 'y10MA1-13ytukk': ('formula:y', lambda: 1 + (-1 / solve(Eq(y, 2 * x + 7), y)[0].coeff(x, 1)) * (x - 6)),
 'y10MA1-1ffszlk': ('set', lambda: solve(3 * x ** 2 - 6 * x - 2, x)),
 'y10MA1-1s112fs': ('pt', lambda: (lambda e_, x0: (x0, e_.subs(x, x0)))(2 * x ** 2 - 12 * x + 11, solve(diff(2 * x ** 2 - 12 * x + 11, x), x)[0])),
 'y10MA1-157r38h': ('num', lambda: exactint(log(48) / log(2) - log(3) / log(2))),
 'y10MA1-0cmopy8': ('num', lambda: first_n(lambda i: R(18000) * R(104, 100) ** i > 25000)),
 'y10MA1-0momdqi': ('pt', lambda: (lambda s_: (sum(s_) / 2, sum(v_ + 5 for v_ in s_) / 2))(solve(x ** 2 - 3 * x - (x + 5), x))),
 'y10MA1-1wqp5er': ('expr', lambda: expand(x * (x + 3) * (x - 2))),
 'y10MA1-0ktoa7t': ('num', lambda: 20 + solve(diff((20 + t) * (100 - 4 * t), t), t)[0]),
 'y10MA1-1gbwr04': ('ineqn', lambda: (xs(k ** 2 - 4 * 2 * 8 < 0, k), k)),
 'y10MA1-13qqduy': ('num', lambda: sqrt((9 + 3) ** 2 + (11 - 2) ** 2) - 6),
 'y10MA1-1xi3csq': ('var:x', lambda: [r_ for r_ in solve(x * (x - 6) - 2 ** 4, x) if r_ > 6][0]),
 # paper A2
 'y10MA2-1i8uw8q': ('prob', lambda: R(4 + 5, 4 + 6 + 5)),
 'y10MA2-19it0si': ('expr', lambda: simplify(sin(240 * pi / 180))),
 'y10MA2-1wiwmzn': ('pi', lambda: 4 * pi * R(14, 2) ** 2),
 'y10MA2-1cpmpsx': ('dp:2', lambda: R(15000) * (1 + R(52, 1000) / 2) ** (4 * 2)),
 'y10MA2-096hb5j': ('num', lambda: R(12) * 6 / 9),
 'y10MA2-02nrr36': ('dp:1', lambda: 10 * sin(62 * pi / 180) / sin(47 * pi / 180)),
 'y10MA2-0agei6v': ('num', lambda: (lambda k_: k_ / 4 ** 3)(24 * 2 ** 3)),
 'y10MA2-1yovns5': ('num', lambda: (lambda q_: q_[1] - q_[0])(quart([R(v_) for v_ in (12, 15, 15, 18, 21, 24, 26, 31)]))),
 'y10MA2-1alh3qx': ('num', lambda: R(2500) * R(80, 100) * R(85, 100) ** 2),
 'y10MA2-0ar0i5y': ('dp:1', lambda: R(60 * 40 * 30) / (pi * 25 ** 2)),
 'y10MA2-1mvx2wi': ('expr', lambda: simplify(6 * R(1, 2) * 6 * 6 * sin(pi / 3))),
 'y10MA2-1fk71dh': ('prob', lambda: R(43 - 25, 110 - 65)),
 'y10MA2-1f1q0pr': ('degset', lambda: deg_roots(lambda d: sin(d * pi / 180) ** 2 - 3 * cos(d * pi / 180) ** 2)),
 'y10MA2-1ntm3la': ('dp:1', lambda: sqrt((R(6) ** 2 + R(8) ** 2) / 2)),
 'y10MA2-12ifj13': ('pct:dp:1', lambda: (R(9, 10) ** 2 * R(11, 10) ** 3 - 1) * 100),
 # paper B1
 'y10MB1-0fj7847': ('xint', lambda: solve(Eq(3 * x - 5 * 0, 18), x)[0]),
 'y10MB1-112bcjy': ('num', lambda: R(1, 2) * exactint(log(5) / log(5))),
 'y10MB1-0l9pk88': ('set', lambda: solve((x + 3) * (x - 5) * (2 * x - 1), x)),
 'y10MB1-07bn0q0': ('expr', lambda: 6 / (sqrt(7) - 2)),
 'y10MB1-0907rsd': ('set', lambda: solve(2 * x ** 2 + x - 21, x)),
 'y10MB1-1y63qzl': ('ineqn', lambda: (xs(x ** 2 + 2 * x - 35 <= 0), x)),
 'y10MB1-0vl29kt': ('var:x', lambda: solve(Eq(2 * x, -5), x)[0]),
 'y10MB1-1lbtsvf': ('ineqn', lambda: (xs(12 - 3 * x >= 0), x)),
 'y10MB1-191id7w': ('num', lambda: solve(Eq(x / 3 + x / 5, 4), x)[0]),
 'y10MB1-1c9uios': ('circle', lambda: (-4, 4, 4 ** 2)),
 'y10MB1-0wzpo7e': ('num', lambda: (R(36, 2) - R(36, 3)) / 2),
 'y10MB1-1ijxq1v': ('expr', lambda: expand((x + 2) ** 3 - x ** 3)),
 'y10MB1-14hcyov': ('num', lambda: (lambda p_: 3 * p_ ** 2)(solve(Eq(4 * Symbol('p'), 12), Symbol('p'))[0])),
 'y10MB1-1p03ctn': ('var:x', lambda: solve(Eq(x + 2 * (x + 1), 4 * (x - 1)), x)[0]),
 'y10MB1-0ir1v93': ('rhs:y', lambda: (x - R(1 + 5, 2)) ** 2 + (7 - (1 - R(1 + 5, 2)) ** 2)),
 # paper B2
 'y10MB2-1bm414h': ('num', lambda: (lambda k_: k_ * sqrt(16))(R(15) / sqrt(9))),
 'y10MB2-1gv6n19': ('num', lambda: R(360) * (1 + R(15, 100))),
 'y10MB2-0aw2oxz': ('num', lambda: R(40) + 3 * 5),
 'y10MB2-0f6j5hf': ('pi', lambda: pi * 8 * sqrt(8 ** 2 + 15 ** 2)),
 'y10MB2-11hh11y': ('deg:0', lambda: asin(R(2 * 45, 9 * 20)) * 180 / pi),
 'y10MB2-05moax7': ('prob', lambda: R(4, 10) + R(6, 10) - R(25, 100) * R(6, 10)),
 'y10MB2-1apaq80': ('degset', lambda: deg_roots(lambda d: 2 * sin(d * pi / 180) - sqrt(2))),
 'y10MB2-1hofsci': ('num', lambda: R(360) / (180 - 156)),
 'y10MB2-079w8lr': ('num', lambda: 58 + R(78 - 60, 12) * 8),
 'y10MB2-1swak9s': ('num', lambda: (R(2, 3) * pi * 9 ** 3) / (pi * 6 ** 2)),
 'y10MB2-150j5w4': ('dp:0', lambda: R(20000) / R(106, 100) ** 5),
 'y10MB2-0h1lgz2': ('num', lambda: (R(1080) / (R(320) / 4 ** 3)) ** R(1, 3)),
 'y10MB2-1eirjl8': ('num', lambda: [r_ for r_ in solve(19 ** 2 - (5 ** 2 + x ** 2 - 2 * 5 * x * cos(pi / 3)), x) if r_ > 0][0]),
 'y10MB2-07lfa55': ('num', lambda: first_n(lambda i: 1 - R(2, 10) ** i > R(999, 1000))),
 'y10MB2-16fwx1l': ('num', lambda: solve(Eq((6 - x) / 6, x / 12), x)[0]),
 # paper C1
 'y10MC1-00y2kvc': ('set', lambda: solve(x ** 2 + 3 * x - 40, x)),
 'y10MC1-15f2y7g': ('circle', lambda: (2, -6, 3 ** 2)),
 'y10MC1-17p9g3c': ('var:x', lambda: solve(Eq(4 * (x - 3), x + 9), x)[0]),
 'y10MC1-0lmjopa': ('factfullc', lambda: 2 * x ** 3 + 2 * x ** 2 - 24 * x),
 'y10MC1-0zhhjkp': ('ineqn', lambda: (Interval(5, oo), y)),
 'y10MC1-0kzeisr': ('num', lambda: R(4, 9) ** R(-3, 2)),
 'y10MC1-02m3puj': ('expr', lambda: expand((2 * sqrt(5) - 3) * (2 * sqrt(5) + 3))),
 'y10MC1-0cbicob': ('var:x', lambda: R(2) ** 3 * 5),
 'y10MC1-0lmxjuk': ('num', lambda: (lambda a_: a_ * 1 * (8 - 1))(solve(Eq(a * 4 * (8 - 4), 6), a)[0])),
 'y10MC1-0xcq3k6': ('num', lambda: R(1, 2) * solve(Eq(2 * x, 12), x)[0] * solve(Eq(3 * y, 12), y)[0]),
 'y10MC1-08hk73u': ('num', lambda: first_n(lambda i: R(600, i) + 15 <= 35)),
 'y10MC1-07k4nd2': ('dp:2', lambda: log(R(10, 80)) / log(R(7, 10))),
 'y10MC1-1jgcwxq': ('num', lambda: exactint((sqrt(3) + sqrt(2)) ** 2 + 1 / (sqrt(3) + sqrt(2)) ** 2)),
 'y10MC1-1dqfk17': ('ineqn', lambda: (xs(x ** 2 - 4 < 3 * x), x)),
 'y10MC1-0d1bnla': ('ineqn', lambda: (xs((x ** 2 - 9) * (x ** 2 - 2 * x) < 0), x)),
 # paper C2
 'y10MC2-1hr9xsp': ('expr', lambda: simplify(sin(135 * pi / 180))),
 'y10MC2-1c90fz4': ('deg:0', lambda: R((8 - 2) * 180)),
 'y10MC2-1tpi024': ('prob', lambda: R(2, 6) ** 2),
 'y10MC2-0rkuk6f': ('dp:1', lambda: sd([R(v_) for v_ in (12, 15, 15, 16, 20, 24)])),
 'y10MC2-0mygwpy': ('degset', lambda: deg_roots(lambda d: sqrt(3) * sin(d * pi / 180) - cos(d * pi / 180))),
 'y10MC2-1juoo0d': ('num', lambda: R(540) * (R(20, 15)) ** 3),
 'y10MC2-15m16ki': ('num', lambda: R(702) / (1 + R(8, 100))),
 'y10MC2-0ox4wx6': ('pct', lambda: (1 - R(1, 2 ** 2)) * 100),
 'y10MC2-0fwfsf8': ('dp:1', lambda: sqrt(6 ** 2 + 9 ** 2 - 2 * 6 * 9 * cos(4 * 30 * pi / 180))),
 'y10MC2-0sdn4nx': ('num', lambda: solve(Eq(x / (x + 6), R(18, 10) / R(54, 10)), x)[0]),
 'y10MC2-1o9ohc1': ('prob', lambda: 3 * R(7, 10) ** 2 * R(3, 10)),
 'y10MC2-178eq2c': ('dp:2', lambda: R(8000) * R(101, 100) ** 12 - R(8000) * (1 + R(12, 100))),
 'y10MC2-0lsqsq9': ('pi', lambda: (lambda r_: pi * r_ ** 2 * 2 * r_)([v_ for v_ in solve(6 * pi * r_any ** 2 - 150 * pi, r_any) if v_ > 0][0])),
 'y10MC2-0qzmtr1': ('num', lambda: solve(Eq(Symbol('q') + R(3, 2) * (Symbol('q') - 18), 43), Symbol('q'))[0]),
 'y10MC2-0g7idfe': ('num', lambda: (lambda rs_: (rs_[0] - 0 + 360 - rs_[1]) / R(30))(deg_roots(lambda d: cos(d * pi / 180) - R(1, 2)))),
}

# ============================================================================ checks
def hash_id(s): return Y.hash_id(s)
def qid(e): return 'y10M%s-' % e['p'] + hash_id('y10M|%s|' % e['p'] + (e.get('idq') or e['q']))
version_of = lambda text: hashlib.sha256(text.encode('utf-8')).hexdigest()[:10]

def same_value(kind, val, s):
    """Parse the answer text back and compare it with the computed value (new kinds here, the rest in tests/sympy_y10_bank.py)."""
    try:
        if kind.startswith('pct'):   # a percentage: the number, with or without a % sign
            return same_value(kind[4:] if kind.startswith('pct:') else 'num', val, re.sub(r'\s*%\s*$', '', s.strip()))
        if kind == 'factfullc':   # fully factorised, a number may stand in front: 2x(x + 4)(x - 3)
            g_ = Y.expr_back(Y.sup_norm(Y.clean(s).strip()), evaluate=False)
            return expand(g_ - val) == 0 and all(f_.is_number or Poly(f_.doit(), x).degree() == 1 for f_ in Y.ff_factors(g_))
        if kind == 'prob':   # a probability: a decimal, a fraction or a percentage
            tx = Y.clean(s).replace(' ', '')
            return (R(tx[:-1]) / 100 if tx.endswith('%') else R(tx)) == R(val)
    except Exception:
        return False
    return Y.same_value(kind, val, s)

def parse_rows():
    rows = [json.loads(l) for l in BANK_JSONL.strip().split('\n')]
    ROW.clear(); ROW.update({e['id']: e for e in rows})
    return rows

def item(e):
    d = {'p': e['p'], 'u': e['u'], 's': e['s'], 'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'h': e['h']}
    if 'fig' in e: d['fig'] = e['fig']
    return d

HEADER = ('// Year 10 mock test bank (PR 8b, docs/mock-test-y10.md): 3 mock tests x 2 papers x 15 questions. Used ONLY by the Year 10 mock test, never in\n'
          '// Practice, Review mistakes or the gallery. Loaded by index.html only when a paper is started, resumed or reviewed (YM_BANK, with this file\'s\n'
          '// content hash as its version). GENERATED by tests/sympy_y10_mock.py --write: do not edit by hand.\n')

def content_js(rows):
    lines = ['    ' + json.dumps(item(e), ensure_ascii=False, separators=(',', ':')) for e in rows]
    return HEADER + "registerY10Mock({\n  id: 'y10',\n  questions: [\n" + ',\n'.join(lines) + '\n  ]\n});\n'

VER_RE = re.compile(r"(const YM_BANK=\{id:'y10',file:'content/y10-mock\.js',version:')([^']*)(')")
NUM_RE = re.compile(r'\d+(?:\.\d+)?')

def plain(s):   # a text with the tags and the spaces removed, and the minus signs and the superscripts as plain characters
    s = re.sub(r'<sup>(.*?)</sup>', r'^\1', s); s = re.sub(r'<sub>(.*?)</sub>', r'_\1', s); s = re.sub(r'<[^>]+>', '', s)
    return s.replace('\u2212', '-').replace(' ', '').replace('\u2009', '')

def last_step_ok(e, kind, val):
    """The last step of the working (after the last <br>) must agree with the answer: it ends in the answer (or an alt), or one of its parts parses to the computed value."""
    seg = e['h'].split('<br>')[-1]
    if kind == 'degset':   # several solutions: the working ends on one of them, and every solution is in the working
        nums = [int(z_) for z_ in re.findall(r'(\d+)\u00b0', seg)]; allh = {int(z_) for z_ in re.findall(r'(\d+)\u00b0', e['h'])}
        return bool(nums) and nums[-1] in {int(v_) for v_ in val} and {int(v_) for v_ in val} <= allh
    cands = {seg}
    for sep in ('=', ':', ' so ', ' is ', 'So '):
        if sep in seg: cands.add(seg.split(sep)[-1])
    cands |= {re.sub(r'\s*(cm|km/h|km|mL|m|hours|sensors|sides|years|square units|g)\b.*$', '', c_.strip()) for c_ in list(cands)}
    cands |= {re.sub(r'\s*[(].*$', '', c_).strip() for c_ in list(cands)}
    if any(same_value(kind, val, c_.strip()) for c_ in cands if c_.strip()): return True
    ps = plain(seg)
    return any(plain(f).replace('x=', '') and plain(f).replace('x=', '') in ps.replace('x=', '') for f in [e['a']] + e['alts'])

def fig_problems(e):
    """A figure of the bank: an existing type, and every number in its labels is a number of the question; values equal their labels."""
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
    for l in labels:
        for num in NUM_RE.findall(l):
            if num not in qn: pr.append('%s: figure label "%s" has %s, which is not in the question' % (e['id'], l, num))
    for side in f.get('sides', {}).values():
        if 'v' in side and R(side['v']) != R(NUM_RE.findall(side['l'].split('=')[-1])[0]): pr.append('%s: side value differs from its label' % e['id'])
    return pr

def check_rows(rows, vals=None, content=None, html=None, doc=None, y10_q=None):
    """Every problem found, as a list of text (empty = all good)."""
    pr = []
    seen = set()
    for e in rows:
        i = e['id']
        if 'mc' in e: pr.append('%s: multiple choice (mc) is not allowed' % i)
        if e['p'] not in PAPERS: pr.append('%s: paper %s' % (i, e['p']))
        elif e['u'] not in PAPER_UNITS[e['p'][1]]: pr.append('%s: unit %s is not a unit of paper %s (never an Extension unit)' % (i, e['u'], e['p']))
        if qid(e) != i: pr.append('%s: the ID of this text is %s' % (i, qid(e)))
        if i in seen: pr.append('%s: twice' % i)
        seen.add(i)
        if not e['h'].strip(): pr.append('%s: missing working' % i)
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
            if same_value(kind, val, s) and not (kind in ('expr', 'set') and '\u221a' in s and not Y.surd_simplest(s)): pr.append('%s: the wrong form "%s" is the computed value %s' % (i, s, val))
        if kind in ('expr', 'set') and '\u221a' in e['a'] and not Y.surd_simplest(e['a']): pr.append('%s: the answer is not in simplest surd form' % i)
        if not last_step_ok(e, kind, val): pr.append('%s: the last step of the working "%s" does not agree with the answer "%s"' % (i, e['h'].split('<br>')[-1], e['a']))
    # papers: 15 questions each, the levels in order, the units
    for p in PAPERS:
        L = [e for e in rows if e['p'] == p]
        if len(L) != 15: pr.append('paper %s has %d questions, not 15' % (p, len(L)))
        if ''.join(e['s'] for e in L) != LEVEL_ORDER: pr.append('paper %s: the levels are %s, not %s' % (p, ''.join(e['s'] for e in L), LEVEL_ORDER))
        cnt = Counter(e['u'] for e in L)
        if set(cnt) != PAPER_UNITS[p[1]]: pr.append('paper %s: the units are %s, not %s' % (p, sorted(cnt), sorted(PAPER_UNITS[p[1]])))
        if any(v_ > 2 for v_ in cnt.values()): pr.append('paper %s: a unit is used more than twice: %s' % (p, {u: v_ for u, v_ in cnt.items() if v_ > 2}))
    if len(rows) != 90: pr.append('%d questions, not 90' % len(rows))
    # the order of the lines: paper by paper
    if [e['p'] for e in rows] != sorted((e['p'] for e in rows), key=PAPERS.index): pr.append('the lines are not in the order A1, A2, B1, B2, C1, C2')
    figs = [(e['p'], i_ + 1) for p in PAPERS for i_, e in enumerate([r_ for r_ in rows if r_['p'] == p]) if 'fig' in e]
    if figs != [('A2', 5)]: pr.append('figures %s, not [A2 question 5]' % figs)
    # files
    if content is not None:
        want = content_js(rows)
        if content != want: pr.append('content/y10-mock.js is not up to date')
        for ln in content.split('\n'):
            if '"id":"y10M' in ln or '"ok":' in ln or '"no":' in ln: pr.append('a check value ("id", "ok" or "no") is in content/y10-mock.js'); break
        if html is not None:
            m = VER_RE.search(html)
            if not m or m.group(2) != version_of(content): pr.append('the YM_BANK version in index.html is %s, not %s' % (m.group(2) if m else None, version_of(content)))
    if doc is not None and doc != review_md(rows): pr.append('docs/y10-mock-review.md is not up to date')
    return pr

def review_md(rows):
    L = ['# Year 10 mock test bank — review list', '',
         'Generated by `tests/sympy_y10_mock.py --write`. Do not edit by hand: change the generator and rerun it.', '',
         '90 questions: 3 mock tests (A, B, C) × 2 papers × 15 questions (3 A, 5 B, 4 C, 3 D, in that order). Paper 1 (algebra and functions) uses units 2, 3, 4, 5, 7, 9, 11, 14, 17, 20;',
         'Paper 2 (geometry, trigonometry, chance and data) uses units 1, 6, 8, 12, 15, 16, 18, 19. Never an Extension unit, never multiple choice. One figure (A2 question 5).',
         'Stored in `content/y10-mock.js` (`registerY10Mock`); shown only in the Year 10 mock test, never in Practice, Review mistakes or the gallery.',
         'Every answer was recomputed with sympy from the numbers in its question and agreed; every alternative form was parsed back and compared; the last step of every working agrees with the answer.',
         '“Must be rejected” lists typical wrong answers that the app’s marking is tested to reject.', '']
    for p in PAPERS:
        L += ['## Mock %s, Paper %s' % (p[0], p[1]), '']
        for j, e in enumerate([e for e in rows if e['p'] == p], 1):
            kind = COMPUTE[e['id']][0]
            also = ' · also accepts: ' + ', '.join(e['alts'] + e['ok']) if (e['alts'] or e['ok']) else ' · also accepts: none'
            L += ['- **%d. [%s, unit %d]**%s  ' % (j, e['s'], e['u'], ' figure: %s' % e['fig']['t'] if 'fig' in e else ''), '  %s  ' % e['q'],
                  '  **Answer:** %s%s · must be rejected: %s  ' % (e['a'], also, ', '.join(e['no'])), '  *Working:* %s  ' % e['h'], '  *Checked by:* sympy, kind `%s`' % kind, '']
    return '\n'.join(L).rstrip('\n') + '\n'

# ============================================================================ deliberate faults (always run in check mode)
def faults(rows, content, html, doc, y10_q):
    out = []; names = []
    def mut(name, fn, content=None, html=None):   # a row fault is checked without the files, so only the row checks can find it
        r2 = copy.deepcopy(rows); fn(r2); names.append(name)
        if not check_rows(r2, content=content, html=html, y10_q=y10_q): out.append('deliberate fault NOT found: ' + name)
    def row(r2, i): return next(e for e in r2 if e['id'] == i)
    mut('a wrong sign in an answer', lambda r2: row(r2, 'y10MC1-17p9g3c').update(a='x=-7', alts=['-7']))
    mut('a wrong answer', lambda r2: row(r2, 'y10MC2-15m16ki').update(a='$649'))
    mut('a missing solution', lambda r2: row(r2, 'y10MC1-00y2kvc').update(a='x=5'))
    mut('two questions in the wrong order of level', lambda r2: r2.__setitem__(slice(0, 4), [r2[3], r2[0], r2[1], r2[2]]))
    mut('a unit three times in a paper', lambda r2: row(r2, 'y10MA1-1xagmp6').update(u=9))
    mut('a working that ends in another answer', lambda r2: row(r2, 'y10MB2-1hofsci').update(h='Each exterior angle is 180° − 156° = 24°<br>360 ÷ 24 = 14 sides'))
    mut('a Practice question copied into the bank', lambda r2: row(r2, 'y10MA1-06ps203').update(q='Find 35% of $260.'))
    mut('a changed question text (the ID no longer matches)', lambda r2: row(r2, 'y10MC2-1tpi024').update(q='Two dice are rolled. Find the probability that both dice show a number greater than 3.'))
    mut('a figure label that differs from the text', lambda r2: row(r2, 'y10MA2-096hb5j')['fig']['sides']['AP'].update(l='7 cm'))
    mut('a multiple-choice field', lambda r2: row(r2, 'y10MB2-1gv6n19').update(mc=['a']))
    mut('a wrong form accepted (a "no" form that is right)', lambda r2: row(r2, 'y10MC2-1c90fz4')['no'].append('1080'))
    mut('an alt with another value', lambda r2: row(r2, 'y10MB1-191id7w')['alts'].append('8'))
    mut('an Extension unit', lambda r2: row(r2, 'y10MC1-0kzeisr').update(u=108))
    mut('a figure on another question', lambda r2: row(r2, 'y10MA2-02nrr36').update(fig=copy.deepcopy(row(r2, 'y10MA2-096hb5j')['fig'])))
    mut('a stale version in index.html', lambda r2: None, content=content, html=VER_RE.sub(lambda m_: m_.group(1) + '0000000000' + m_.group(3), html))
    mut('a stale content file', lambda r2: None, content=content + ' ')
    return names, out

def main():
    write = '--write' in sys.argv
    page = next((a_ for a_ in sys.argv[1:] if a_.endswith('.html')), HTML)   # run-all passes the page under test
    html = open(HTML if write else page, encoding='utf-8', newline='').read()
    if not write and 'const YM_BANK=' not in html:
        print('this index.html has no Year 10 mock test yet (main before PR 8b): nothing to check'); print('RESULT 1/1'); return
    rows = parse_rows()
    y10_q = {json.loads('"' + s_ + '"') for s_ in re.findall(r'"q":"((?:[^"\\]|\\.)*)"', open(Y10_JS, encoding='utf-8').read())}
    text = content_js(rows)
    if write:
        open(CONTENT, 'w', encoding='utf-8', newline='\n').write(text)
        ver = version_of(text)
        html = VER_RE.sub(lambda m_: m_.group(1) + ver + m_.group(3), html)
        open(HTML, 'w', encoding='utf-8', newline='').write(html)
        open(DOC, 'w', encoding='utf-8', newline='\n').write(review_md(rows))
        print('written: content/y10-mock.js, the version %s in index.html, docs/y10-mock-review.md' % ver)
    content = open(CONTENT, encoding='utf-8', newline='').read() if os.path.exists(CONTENT) else ''
    doc = open(DOC, encoding='utf-8', newline='').read() if os.path.exists(DOC) else ''
    problems = check_rows(rows, content=content, html=html, doc=doc, y10_q=y10_q)
    if version_of(text) != SHA_CHECK: problems.append('the version of the data is %s, not the check value %s (a copy error)' % (version_of(text), SHA_CHECK))
    names, missed = faults(rows, content, html, doc, y10_q)
    problems += missed
    total = 1 + len(names)
    for p_ in problems[:60]: print('FAIL -', p_)
    print('%d questions, 6 papers (3 A, 5 B, 4 C, 3 D each), 1 figure, version %s; %d deliberate faults, %d not found' % (len(rows), version_of(text), len(names), len(missed)))
    print('RESULT %d/%d' % (total - (1 if [q for q in problems if q not in missed] else 0) - len(missed), total))
    sys.exit(1 if problems else 0)

if __name__ == '__main__':
    main()
