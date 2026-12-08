"""Assessment bank (feature/assessment-bank; docs/requirements-assessment.md, docs/assessment-bank-review.md).

162 questions: for each of the 18 chapters, 3 A (one step), 3 B (multi-step) and 3 hard (C word problem or D
challenge). Every question is tagged with its chapter, level, concept (one of the chapter's Summary card titles) and,
for A questions, the basic skill it tests (the Year 8 skills in docs/requirements-assessment.md). Each answer is
recomputed here from the question's givens with sympy (or, for congruence tests and data sets, a short script), and
each alternative form is checked against it. `w` lists typical wrong answers that the app's marking must reject.

Usage (from the repo root or tests/):
  python tests/sympy_assessment_bank.py            check: every answer and alt agrees, and index.html holds this bank
  python tests/sympy_assessment_bank.py --write    rewrite the ASSESSMENT line in index.html and the review file
"""
import itertools, json, os, re, statistics as st, sys
from sympy import *
import re  # after sympy, which has its own re()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sympy_new_bank import parse as _parse, SYM  # same parser as the Practice bank check
parse = lambda s: _parse(s.replace('½', '(1/2)'))

x, y, a, b, c, k, m, n, p, q, t, w, l, h, r = [SYM[s] for s in 'x y a b c k m n p q t w l h r'.split()]
P, V, C, F, I, A = [SYM[s] for s in 'P V C F I A'.split()]
D = lambda d: d * pi / 180

CONCEPTS = {
    1: ["Substitution & order of operations", "Expanding brackets", "Collecting like terms", "Special expansions"],
    2: ["Pythagoras' theorem", "Simplifying surds", "Operations with surds"],
    3: ["Percentages & discounts", "Simple interest", "Percentage change & unitary method"],
    4: ["Highest common factor (HCF)", "Factorising trinomials (monic)", "Difference of two squares"],
    5: ["Solving linear equations", "Linear inequalities", "Equations with brackets & fractions"],
    6: ["Substitution into formulas", "Rearranging formulas"],
    7: ["Congruence tests for triangles", "Properties of special quadrilaterals"],
    8: ["Multiply & divide (same base)", "Power rules & zero/negative indices"],
    9: ["Scale factor & similar figures", "Similar triangles — the tests"],
    11: ["Gradient, distance & midpoint", "Equation of a line"],
    12: ["Basic probability", "Tree diagrams & compound events"],
    13: ["SOHCAHTOA — finding sides", "Finding angles"],
    14: ["Substitution method", "Elimination method"],
    15: ["Non-monic trinomials (splitting the middle)", "Grouping & perfect square trinomials"],
    16: ["Area of composite shapes", "Surface area & volume of solids"],
    17: ["Solving by factorising", "Quadratic formula"],
    18: ["Rates", "Direct & inverse proportion"],
    19: ["Measures of centre & spread", "Data displays"],
}
# basic skill -> Year 8 textbook chapter (docs/requirements-assessment.md)
SKILLS = {"fractions/decimals": "Ch 2", "negative numbers": "Ch 4", "factors/indices": "Ch 3", "basic algebra": "Ch 6 and Ch 11",
          "linear equations": "Ch 17 and Ch 18", "geometry": "Ch 5", "area/volume": "Ch 15", "ratios/percentages": "Ch 7 and Ch 10",
          "Pythagoras": "Ch 8"}

BANK = []
def T(ch, s, ci, skill, q_, a_, alts, h_, kind, val, w_, fig=None, **kw):
    BANK.append(dict(ch=ch, s=s, concept=CONCEPTS[ch][ci], skill=skill, q=q_, a=a_, alts=alts, h=h_, kind=kind, val=val, w=w_, fig=fig, **kw))

def congruence(g):
    """The congruence test from what is given: 'sides' equal pairs, 'angles' equal pairs, 'included' (the equal angle
    lies between the two equal sides), 'right' and 'hyp' (right angles and equal hypotenuses)."""
    if g.get('right') and g.get('hyp') and g.get('sides', 0) >= 2: return 'RHS'
    if g.get('sides', 0) >= 3: return 'SSS'
    if g.get('sides', 0) >= 2 and g.get('angles', 0) >= 1 and g.get('included'): return 'SAS'
    if g.get('angles', 0) >= 2 and g.get('sides', 0) >= 1: return 'AAS'
    return None

def halves_iqr(v):
    v = sorted(v); n_ = len(v); lo, hi = v[:n_ // 2], v[(n_ + 1) // 2:]
    return Rational(str(st.median(hi))) - Rational(str(st.median(lo)))

# ======================================================================== Ch 1 Algebra
T(1,'A',0,'negative numbers',"Find the value of 3a² − 2b when a = −2 and b = 5.","2",[],
  "3 × (−2)² − 2 × 5 = 12 − 10 = 2",'num',3*(-2)**2-2*5,["22","-46"])
T(1,'A',2,'basic algebra',"Simplify 7m − 3n − 2m + 8n.","5m+5n",["5n+5m","5(m+n)"],
  "7m − 2m = 5m and −3n + 8n = 5n",'expr',7*m-3*n-2*m+8*n,["5m-5n","9m+5n"])
T(1,'A',1,'negative numbers',"Expand −4(3k − 5).","−12k+20",["20−12k"],
  "−4 × 3k = −12k and −4 × (−5) = +20",'expr',expand(-4*(3*k-5)),["-12k-20","-12k-5"])
T(1,'B',1,None,"Expand and simplify (2y + 5)(y − 3).","2y²−y−15",["2y^2-y-15"],
  "2y² − 6y + 5y − 15 = 2y² − y − 15",'expr',expand((2*y+5)*(y-3)),["2y^2-15","2y^2+y-15"])
T(1,'B',3,None,"Expand and simplify (3p − 4)².","9p²−24p+16",["9p^2-24p+16"],
  "(3p)² − 2 × 3p × 4 + 4² = 9p² − 24p + 16",'expr',expand((3*p-4)**2),["9p^2+16","9p^2-16"])
T(1,'B',1,None,"Expand and simplify 5(2w − 1) − 3(w − 4).","7w+7",["7(w+1)"],
  "10w − 5 − 3w + 12 = 7w + 7",'expr',expand(5*(2*w-1)-3*(w-4)),["7w-17","7w-9"])
T(1,'C',1,None,"A tiled floor has (n + 6) rows with (2n − 1) tiles in each row. Write an expanded expression for the number of tiles.","2n²+11n−6",["2n^2+11n-6"],
  "(n + 6)(2n − 1) = 2n² − n + 12n − 6 = 2n² + 11n − 6",'expr',expand((n+6)*(2*n-1)),["2n^2-6","2n^2+13n-6"])
T(1,'C',3,None,"A square photo has side (x + 5) cm. A square of side x cm is cut out of it. Write an expanded expression for the area left, in cm².","10x+25",["5(2x+5)","25+10x"],
  "(x + 5)² − x² = x² + 10x + 25 − x² = 10x + 25",'expr',expand((x+5)**2-x**2),["25","x^2+10x+25"])
T(1,'D',3,None,"If x + 1/x = 5, find the value of x² + 1/x².","23",[],
  "(x + 1/x)² = x² + 2 + 1/x², so x² + 1/x² = 25 − 2 = 23",'num',5**2-2,["25","27"])

# ======================================================================== Ch 2 Pythagoras & surds
T(2,'A',1,'factors/indices',"Simplify √72.","6√2",[],
  "72 = 36 × 2, so √72 = 6√2",'expr',sqrt(72),["2√6","3√2","8√3"])
T(2,'A',0,'Pythagoras',"A right-angled triangle has shorter sides 20 cm and 21 cm. Find the length of its hypotenuse.","29",["29 cm"],
  "c² = 20² + 21² = 400 + 441 = 841, so c = 29 cm",'num',sqrt(20**2+21**2),["41","841"],
  fig={"t":"rtri","need":"H","b":{"l":"21 cm","v":21},"h":{"l":"20 cm","v":20},"c":{"l":"?"}})
T(2,'A',2,'basic algebra',"Simplify 3√5 + 4√5 − √5.","6√5",[],
  "Like surds: (3 + 4 − 1)√5 = 6√5",'expr',3*sqrt(5)+4*sqrt(5)-sqrt(5),["7√5","6√15"])
T(2,'B',0,None,"A triangular frame has a right angle. Its longest side is 41 cm and another side is 9 cm. How long is its third side?","40",["40 cm"],
  "a² = 41² − 9² = 1681 − 81 = 1600, so a = 40 cm",'num',sqrt(41**2-9**2),["32","50"])
T(2,'B',2,None,"Expand and simplify (√7 + 2)(√7 − 2).","3",[],
  "Difference of squares: (√7)² − 2² = 7 − 4 = 3",'num',expand((sqrt(7)+2)*(sqrt(7)-2)),["11","5"])
T(2,'B',2,None,"Simplify √50 + √18.","8√2",[],
  "√50 = 5√2 and √18 = 3√2, so the sum is 8√2",'expr',sqrt(50)+sqrt(18),["√68","2√17"])
T(2,'C',0,None,"A kite's string is 26 m long and pulled tight. The kite is directly above a point on the ground 10 m from the person's hand (measured level with the hand). How high is the kite above the hand?","24",["24 m"],
  "h² = 26² − 10² = 676 − 100 = 576, so h = 24 m",'num',sqrt(26**2-10**2),["16","28"])
T(2,'C',0,None,"A TV screen is 80 cm wide and 45 cm high. Find the length of its diagonal, correct to 1 decimal place.","91.8",["91.8 cm"],
  "d² = 80² + 45² = 6400 + 2025 = 8425, so d = √8425 ≈ 91.8 cm",'round',sqrt(80**2+45**2),["125","66.1"])
T(2,'D',2,None,"Rationalise the denominator of 1/(√3 − 1).","(√3+1)/2",["(1+√3)/2"],
  "Multiply by (√3 + 1)/(√3 + 1): (√3 + 1)/(3 − 1) = (√3 + 1)/2",'expr',1/(sqrt(3)-1),["√3+1","(√3-1)/2"])

# ======================================================================== Ch 3 Consumer arithmetic
T(3,'A',0,'ratios/percentages',"Find 15% of $240.","36",["$36"],
  "0.15 × 240 = 36",'num',Rational(15,100)*240,["3.6","16"])
T(3,'A',1,'ratios/percentages',"Sam invests $1500 for 3 years at 4% p.a. simple interest. How much interest does Sam earn?","180",["$180"],
  "I = 1500 × 0.04 × 3 = $180",'num',1500*Rational(4,100)*3,["1680","60"])
T(3,'A',0,'ratios/percentages',"A jacket marked at $120 is sold at a 35% discount. What is the sale price?","78",["$78"],
  "120 × 0.65 = $78",'num',120*Rational(65,100),["42","85"])
T(3,'B',2,None,"A town's population grew from 12 500 to 13 750. Find the percentage increase.","10",["10%"],
  "Increase 1250; 1250 ÷ 12 500 × 100 = 10%",'num',Rational(13750-12500,12500)*100,["1250","9.09"])
T(3,'B',2,None,"8 kg of rice costs $26. At the same rate, find the cost of 5 kg.","16.25",["$16.25"],
  "26 ÷ 8 = $3.25 per kg; 3.25 × 5 = $16.25",'num',Rational(26,8)*5,["41.6","16.2"])
T(3,'B',2,None,"A shop adds 40% to its cost price to get a selling price of $91. What was the cost price?","65",["$65"],
  "Selling price = 1.4 × cost, so cost = 91 ÷ 1.4 = $65",'num',91/Rational(14,10),["54.6","51"])
T(3,'C',0,None,"A $1800 laptop can be bought on terms: a 15% deposit and then 12 monthly payments of $140. How much more than the cash price is paid on terms?","150",["$150"],
  "Deposit 0.15 × 1800 = $270; payments 12 × 140 = $1680; total $1950; 1950 − 1800 = $150",'num',Rational(15,100)*1800+12*140-1800,["1950","120"])
T(3,'C',1,None,"Leo borrows $6000 at 7.5% p.a. simple interest for 2 years and repays it in 24 equal monthly payments. Find each monthly payment.","287.50",["$287.50","287.5"],
  "I = 6000 × 0.075 × 2 = $900; total $6900; 6900 ÷ 24 = $287.50",'num',(6000+6000*Rational(75,1000)*2)/24,["250","37.5"])
T(3,'D',2,None,"A price is increased by 20%, and then the new price is decreased by 20%. The final price is $384. What was the original price?","400",["$400"],
  "Final = P × 1.2 × 0.8 = 0.96P = 384, so P = $400",'num',solve(Rational(12,10)*Rational(8,10)*P-384,P)[0],["384","368.64"])

# ======================================================================== Ch 4 Factorisation
T(4,'A',0,'factors/indices',"Factorise 8p²q − 12pq.","4pq(2p−3)",[],
  "HCF = 4pq: 8p²q ÷ 4pq = 2p and 12pq ÷ 4pq = 3",'factor',8*p**2*q-12*p*q,["4pq(2p-12)","4p(2pq-3q)","2pq(4p-6)"])
T(4,'A',1,'basic algebra',"Factorise x² + 11x + 28.","(x+4)(x+7)",[],
  "Two numbers with sum 11 and product 28: 4 and 7",'factor',x**2+11*x+28,["(x+2)(x+14)","(x-4)(x-7)"])
T(4,'A',2,'basic algebra',"Factorise 81 − y².","(9+y)(9−y)",["(9−y)(9+y)"],
  "Difference of two squares: 9² − y²",'factor',81-y**2,["(9-y)^2","(y-9)(y+9)"])
T(4,'B',1,None,"Factorise x² − 3x − 28.","(x−7)(x+4)",[],
  "Sum −3 and product −28: −7 and 4",'factor',x**2-3*x-28,["(x+7)(x-4)","(x-4)(x-7)"])
T(4,'B',2,None,"Factorise fully: 3x² − 75.","3(x+5)(x−5)",[],
  "3(x² − 25) = 3(x + 5)(x − 5)",'factor',3*x**2-75,["3(x-5)^2","(3x+5)(x-5)"])
T(4,'B',1,None,"Factorise fully: 2x² + 10x − 48.","2(x+8)(x−3)",[],
  "2(x² + 5x − 24); sum 5 and product −24: 8 and −3",'factor',2*x**2+10*x-48,["2(x-8)(x+3)","(x+8)(x-3)"])
T(4,'C',2,None,"Use factorising to work out 87² − 13² without a calculator.","7400",[],
  "Difference of squares: (87 + 13)(87 − 13) = 100 × 74 = 7400",'num',87**2-13**2,["5476","74"])
T(4,'C',1,None,"A square has area (x² + 14x + 49) cm². Write an expression for its perimeter, in cm.","4x+28",["4(x+7)","28+4x"],
  "x² + 14x + 49 = (x + 7)², so each side is (x + 7) cm and the perimeter is 4(x + 7) = 4x + 28",'expr',4*powdenest(sqrt(factor(x**2+14*x+49)),force=True),["x+7","4x+7"])
T(4,'D',1,None,"Factorise fully: 5x³ − 20x² − 60x.","5x(x−6)(x+2)",[],
  "5x(x² − 4x − 12); sum −4 and product −12: −6 and 2",'factor',5*x**3-20*x**2-60*x,["5x(x+6)(x-2)","5x(x^2-4x-12)"])

# ======================================================================== Ch 5 Linear equations & inequalities
T(5,'A',0,'linear equations',"Solve 7x − 9 = 26.","5",["x=5"],
  "7x = 35, so x = 5",'num',solve(7*x-9-26,x)[0],["17/7","-5"])
T(5,'A',0,'negative numbers',"Solve 4 − x = 11.","−7",["x=−7"],
  "−x = 7, so x = −7",'num',solve(4-x-11,x)[0],["7","15"])
T(5,'A',2,'fractions/decimals',"Solve x/4 + 3 = 8.","20",["x=20"],
  "x/4 = 5, so x = 20",'num',solve(x/4+3-8,x)[0],["1.25","44"])
T(5,'B',2,None,"Solve 3(2x − 5) = 4x + 7.","11",["x=11"],
  "6x − 15 = 4x + 7; 2x = 22; x = 11",'num',solve(3*(2*x-5)-(4*x+7),x)[0],["-4","6"])
T(5,'B',1,None,"Solve the inequality 5 − 2x > 13.","x<−4",["−4>x"],
  "−2x > 8; dividing by −2 reverses the sign: x < −4",'ineq',solve_univariate_inequality(5-2*x>13,x,relational=False),["x>-4","x<4"])
T(5,'B',2,None,"Solve (x + 4)/3 = (x − 2)/2.","14",["x=14"],
  "Multiply by 6: 2(x + 4) = 3(x − 2); 2x + 8 = 3x − 6; x = 14",'num',solve((x+4)/3-(x-2)/2,x)[0],["2","-14"])
T(5,'C',0,None,"A gym charges a $45 joining fee plus $12.50 for each visit. Mia has paid $232.50 in total. How many visits has she made?","15",["15 visits"],
  "45 + 12.50v = 232.50; 12.50v = 187.50; v = 15",'num',solve(45+Rational(25,2)*x-Rational(465,2),x)[0],["18.6","22.2"])
T(5,'C',0,None,"Three consecutive odd numbers add to 141. What is the largest of them?","49",[],
  "n + (n + 2) + (n + 4) = 141; 3n = 135; n = 45, so the numbers are 45, 47, 49",'num',solve(3*n+6-141,n)[0]+4,["45","47"])
T(5,'D',1,None,"Find the largest whole number n for which 3(n − 2) − 2(n + 5) < 4.","19",["n=19"],
  "3n − 6 − 2n − 10 < 4; n − 16 < 4; n < 20, so the largest whole number is 19",'num',
  max(v for v in range(-100,100) if 3*(v-2)-2*(v+5)<4),["20","21"])

# ======================================================================== Ch 6 Formulas
T(6,'A',0,'negative numbers',"Use v = u + at to find v when u = 4, a = −2 and t = 6.","−8",["v=−8"],
  "v = 4 + (−2)(6) = 4 − 12 = −8",'num',4+(-2)*6,["16","-36"])
T(6,'A',0,'fractions/decimals',"Use s = d/t to find s when d = 7.5 and t = 0.6.","12.5",["s=12.5"],
  "s = 7.5 ÷ 0.6 = 12.5",'num',Rational(75,10)/Rational(6,10),["4.5","1.25"])
T(6,'A',1,'basic algebra',"Make h the subject of A = ½bh.","h=2A/b",["2A/b","h=(2A)/b"],
  "Multiply both sides by 2: 2A = bh; divide by b: h = 2A/b",'numeq',solve(A-b*h/2,h)[0],["h=A/(2b)","h=2Ab"])
T(6,'B',0,None,"The formula F = 9C/5 + 32 converts degrees Celsius to degrees Fahrenheit. Find C when F = 104.","40",["C=40"],
  "9C/5 = 72; 9C = 360; C = 40",'num',solve(9*C/5+32-104,C)[0],["219.2","72"])
T(6,'B',1,None,"Make r the subject of V = πr²h, where r > 0.","r=√(V/(πh))",["√(V/(πh))","r=sqrt(V/(pi*h))"],
  "r² = V/(πh), so r = √(V/(πh))",'numeq',sqrt(V/(pi*h)),["r=V/(πh)","r=√(Vπh)"])
T(6,'B',0,None,"Use E = ½mv² to find v when E = 400 and m = 8, where v > 0.","10",["v=10"],
  "400 = ½ × 8 × v² = 4v²; v² = 100; v = 10",'num',[s_ for s_ in solve(Rational(1,2)*8*x**2-400,x) if s_>0][0],["100","50"])
T(6,'C',0,None,"A plumber charges a $90 call-out fee plus $75 per hour, so the cost is C = 90 + 75t dollars for t hours. A job cost $352.50. How many hours did it take?","3.5",["3.5 hours","3½"],
  "90 + 75t = 352.50; 75t = 262.50; t = 3.5 hours",'num',solve(90+75*t-Rational(35250,100),t)[0],["4.7","4.5"])
T(6,'C',0,None,"The perimeter of a rectangle is P = 2(l + w). A rectangle has perimeter 46 cm and length 14.5 cm. Find its width.","8.5",["8.5 cm"],
  "46 = 2(14.5 + w); 23 = 14.5 + w; w = 8.5 cm",'num',solve(2*(Rational(145,10)+w)-46,w)[0],["17","31.5"])
T(6,'D',1,None,"Make x the subject of y = (2x + 3)/(x − 1).","x=(y+3)/(y−2)",["(y+3)/(y−2)"],
  "y(x − 1) = 2x + 3; xy − 2x = y + 3; x(y − 2) = y + 3; x = (y + 3)/(y − 2)",'numeq',solve(y-(2*x+3)/(x-1),x)[0],["x=(y-3)/(y-2)","x=(y+3)/(y+2)"])

# ======================================================================== Ch 7 Congruence & special quadrilaterals
T(7,'A',1,'geometry',"In a parallelogram, one angle is 64°. Find the size of an angle next to it.","116",["116°"],
  "Co-interior angles in a parallelogram add to 180°: 180 − 64 = 116°",'num',180-64,["64","26"])
T(7,'A',1,'geometry',"A rhombus has a perimeter of 60 cm. Find the length of one side.","15",["15 cm"],
  "A rhombus has four equal sides: 60 ÷ 4 = 15 cm",'num',Rational(60,4),["30","240"])
T(7,'A',0,'geometry',"In △ABC and △PQR, AB = PQ, BC = QR and CA = RP. Which congruence test shows the triangles are congruent?","SSS",[],
  "Three pairs of matching sides are equal: SSS",'text',congruence({'sides':3}),["SAS","AAS"])
T(7,'B',1,None,"The diagonals of a rectangle are (2x + 3) cm and (5x − 9) cm long. Find x.","4",["x=4"],
  "The diagonals of a rectangle are equal: 2x + 3 = 5x − 9; 3x = 12; x = 4",'num',solve(2*x+3-(5*x-9),x)[0],["12","6/7"])
T(7,'B',1,None,"A kite has one pair of equal angles of 110° each. One of its other angles is 80°. Find its fourth angle.","60",["60°"],
  "The angles of a quadrilateral add to 360°: 360 − 110 − 110 − 80 = 60°",'num',360-110-110-80,["80","70"])
T(7,'B',0,None,"In △LMN and △XYZ, ∠L = ∠X = 90°, MN = YZ and LM = XY. Which congruence test shows the triangles are congruent?","RHS",[],
  "Right angles, equal hypotenuses (MN, YZ) and one other pair of equal sides: RHS",'text',congruence({'right':True,'hyp':True,'sides':2}),["SAS","SSS"])
T(7,'C',1,None,"In parallelogram ABCD, ∠A = (4x − 5)° and ∠C = (2x + 35)°. Find x.","20",["x=20"],
  "Opposite angles of a parallelogram are equal: 4x − 5 = 2x + 35; 2x = 40; x = 20",'num',solve(4*x-5-(2*x+35),x)[0],["25","15"])
T(7,'C',1,None,"A garden bed is a rhombus whose diagonals are 16 m and 30 m long. How much edging is needed to go all the way around it?","68",["68 m"],
  "The diagonals bisect each other at right angles: each side is √(8² + 15²) = 17 m, so the edging is 4 × 17 = 68 m",'num',4*sqrt(8**2+15**2),["92","46"])
T(7,'D',1,None,"ABCD is an isosceles trapezium with AB ∥ DC and AD = BC. ∠DAB = 2x° and ∠ADC = (x + 30)°. Find the size of ∠ABC.","100",["100°"],
  "Co-interior angles: 2x + x + 30 = 180, so x = 50 and ∠DAB = 100°. In an isosceles trapezium ∠ABC = ∠DAB = 100°",'num',2*solve(2*x+x+30-180,x)[0],["50","80"])

# ======================================================================== Ch 8 Index laws
T(8,'A',0,'factors/indices',"Simplify 3m⁴ × 5m⁶.","15m¹⁰",["15m^10"],
  "3 × 5 = 15 and m⁴ × m⁶ = m¹⁰",'expr',3*m**4*5*m**6,["15m^24","8m^10"])
T(8,'A',0,'factors/indices',"Simplify 24k⁹ ÷ 6k³.","4k⁶",["4k^6"],
  "24 ÷ 6 = 4 and k⁹ ÷ k³ = k⁶",'expr',24*k**9/(6*k**3),["4k^3","18k^6"])
T(8,'A',1,'fractions/decimals',"Evaluate 2⁻³.","1/8",["0.125"],
  "2⁻³ = 1/2³ = 1/8",'num',Integer(2)**-3,["-8","-6"])
T(8,'B',1,None,"Simplify (5y²)³.","125y⁶",["125y^6"],
  "5³ = 125 and (y²)³ = y⁶",'expr',(5*y**2)**3,["15y^6","125y^5"])
T(8,'B',1,None,"Simplify (a⁵b²)³ ÷ (a¹⁰b⁴).","a⁵b²",["a^5b^2"],
  "(a⁵b²)³ = a¹⁵b⁶; a¹⁵b⁶ ÷ a¹⁰b⁴ = a⁵b²",'expr',(a**5*b**2)**3/(a**10*b**4),["a^5b^4","a^-2b"])
T(8,'B',1,None,"Evaluate 5⁰ + 4⁻¹ × 8.","3",[],
  "5⁰ = 1 and 4⁻¹ × 8 = 8/4 = 2, so 1 + 2 = 3",'num',Integer(5)**0+Rational(1,4)*8,["10","-27"])
T(8,'C',1,None,"A cube has edges 2⁴ cm long. Find its volume, written as a power of 2, in cm³.","2¹²",["2^12","4096"],
  "V = (2⁴)³ = 2¹² cm³",'num',(Integer(2)**4)**3,["2^7","2^64"])
T(8,'C',0,None,"Find n if 3ⁿ × 3⁴ = 3¹¹ ÷ 3².","5",["n=5"],
  "3ⁿ⁺⁴ = 3⁹, so n + 4 = 9 and n = 5",'num',solve(n+4-(11-2),n)[0],["13","9"])
T(8,'D',1,None,"Solve 25<sup>x</sup> = 125<sup>x − 1</sup>.","3",["x=3"],
  "Write both as powers of 5: 5²ˣ = 5³⁽ˣ⁻¹⁾, so 2x = 3x − 3 and x = 3",'num',solve(2*x-3*(x-1),x)[0],["1","-3"])

# ======================================================================== Ch 9 Similarity & enlargements
T(9,'A',0,'ratios/percentages',"On a map with a scale of 1 : 25 000, two towns are 8 cm apart. How far apart are they in real life, in km?","2",["2 km"],
  "8 × 25 000 = 200 000 cm = 2000 m = 2 km",'num',Rational(8*25000,100*1000),["200","200000"])
T(9,'A',0,'ratios/percentages',"A photo 6 cm by 9 cm is enlarged so that the 6 cm side becomes 15 cm. Find the scale factor.","2.5",["5/2"],
  "15 ÷ 6 = 2.5",'num',Rational(15,6),["9","0.4"])
T(9,'A',0,'ratios/percentages',"Triangle P is an enlargement of triangle Q with scale factor 2.5. One side of Q is 6 cm. How long is the matching side of P?","15",["15 cm"],
  "6 × 2.5 = 15 cm",'num',6*Rational(25,10),["8.5","2.4"])
T(9,'B',1,None,"Points D and E lie on sides AB and AC of a triangle ABC, and DE is parallel to BC. If AD = 5, AB = 15 and BC = 12, how long is DE?","4",["DE=4"],
  "△ADE is similar to △ABC with scale factor 5/15 = 1/3, so DE = 12 ÷ 3 = 4",'num',12*Rational(5,15),["36","6"],
  fig={"t":"nested","need":"H","sides":{"AD":{"l":"5","v":5},"AB":{"l":"15","v":15,"dim":True,"off":40},"BC":{"l":"12","v":12},"DE":{"l":"?","in":True}},"par":{"DE":1,"BC":1}})
T(9,'B',0,None,"Two similar rectangles have widths 3 cm and 7.5 cm. The smaller rectangle has an area of 12 cm². Find the area of the larger rectangle.","75",["75 cm²","75 cm^2"],
  "Scale factor 2.5; areas scale by 2.5² = 6.25; 12 × 6.25 = 75 cm²",'num',12*Rational(75,30)**2,["30","187.5"])
T(9,'B',1,None,"A person 1.6 m tall casts a shadow 2 m long. At the same moment a flagpole casts a shadow 15 m long. How tall is the flagpole?","12",["12 m"],
  "The triangles are similar: height = 15 × 1.6/2 = 12 m",'num',15*Rational(16,20),["18.75","14.6"])
T(9,'C',0,None,"Two similar cylindrical cans have radii 4 cm and 6 cm. The smaller can holds 400 mL. How much does the larger can hold, in mL?","1350",["1350 mL"],
  "Scale factor 1.5; volumes scale by 1.5³ = 3.375; 400 × 3.375 = 1350 mL",'num',400*Rational(6,4)**3,["600","900"])
T(9,'C',1,None,"Kim's eyes are 1.6 m above level ground. A 3.6 m pole stands 4 m in front of her and a building stands 9 m in front of her, in a straight line. The top of the pole lines up exactly with the top of the building. How tall is the building?","6.1",["6.1 m"],
  "From eye level, the pole rises 2 m over 4 m, so over 9 m the building rises 2 × 9/4 = 4.5 m above eye level: 1.6 + 4.5 = 6.1 m",'num',Rational(16,10)+(Rational(36,10)-Rational(16,10))*Rational(9,4),["8.1","4.5"])
T(9,'D',0,None,"Two similar cones have volumes 54 cm³ and 250 cm³. The smaller cone is 6 cm high. Find the height of the larger cone.","10",["10 cm"],
  "Volume ratio 250/54 = 125/27, so the length ratio is ∛(125/27) = 5/3; 6 × 5/3 = 10 cm",'num',6*cbrt(Rational(250,54)),["27.78","15"])

# ======================================================================== Ch 11 Coordinate geometry
T(11,'A',0,'Pythagoras',"Find the distance between (−1, 2) and (5, 10).","10",["10 units"],
  "d = √(6² + 8²) = √100 = 10",'num',sqrt((5+1)**2+(10-2)**2),["14","√52"],
  fig={"t":"grid","need":"H","pts":[{"at":[-1,2],"l":"(−1, 2)","n":"#0"},{"at":[5,10],"l":"(5, 10)","n":"#1"}],"segs":[["#0","#1"]]})
T(11,'A',0,'negative numbers',"Find the gradient of the line through (3, −4) and (7, 4).","2",["m=2"],
  "m = (4 − (−4))/(7 − 3) = 8/4 = 2",'num',Rational(4-(-4),7-3),["1/2","0"])
T(11,'A',0,'negative numbers',"Find the midpoint of (−4, 7) and (8, −1).","(2,3)",["2,3","(2, 3)"],
  "((−4 + 8)/2, (7 + (−1))/2) = (2, 3)",'pt',(Rational(-4+8,2),Rational(7-1,2)),["(6,4)","(2,4)"],
  fig={"t":"grid","need":"H","style":"sketch","pts":[{"at":[-4,7],"l":"(−4, 7)","n":"#0"},{"at":[8,-1],"l":"(8, −1)","n":"#1"}],"segs":[["#0","#1"]]})
T(11,'B',1,None,"A line has gradient −4 and passes through (3, 2). Find its equation.","y=−4x+14",["y=14−4x","4x+y=14"],
  "y − 2 = −4(x − 3), so y = −4x + 14",'expr',-4*x+(2+4*3),["y=-4x+2","y=-4x-10"])
T(11,'B',1,None,"Find the y-intercept of the line 6x − 3y = 12.","−4",["c=−4","(0,−4)"],
  "−3y = −6x + 12, so y = 2x − 4: the y-intercept is −4",'num',solve(6*0-3*y-12,y)[0],["12","4"])
T(11,'B',1,None,"Find the equation of the line through (−2, 9) and (4, −3).","y=−2x+5",["y=5−2x","2x+y=5"],
  "m = (−3 − 9)/(4 − (−2)) = −12/6 = −2; 9 = −2(−2) + c, so c = 5",'expr',Rational(-3-9,4+2)*x+(9-Rational(-3-9,4+2)*(-2)),["y=2x+13","y=-2x+9"])
T(11,'C',0,None,"A triangle has vertices A(1, 2), B(7, 2) and C(4, 6). Find its perimeter.","16",["16 units"],
  "AB = 6, AC = √(3² + 4²) = 5, BC = √(3² + 4²) = 5; perimeter = 16",'num',(7-1)+sqrt((4-1)**2+(6-2)**2)+sqrt((7-4)**2+(6-2)**2),["11","12"],
  fig={"t":"grid","need":"H","pts":[{"at":[1,2],"l":"A(1, 2)","n":"A"},{"at":[7,2],"l":"B(7, 2)","n":"B"},{"at":[4,6],"l":"C(4, 6)","n":"C"}],"polys":[["A","B","C"]]})
T(11,'C',1,None,"The point (k, 7) lies on the line y = 3x − 5. Find k.","4",["k=4"],
  "7 = 3k − 5; 3k = 12; k = 4",'num',solve(3*k-5-7,k)[0],["16","2/3"])
T(11,'D',1,None,"Line L passes through (4, 1) and is perpendicular to the line y = 2x − 3. At what value of y does L cross the y-axis?","3",["y=3","(0,3)","c=3"],
  "L has gradient −1/2 (the negative reciprocal of 2). 1 = −½(4) + c, so c = 3",'num',1+Rational(1,2)*4,["-7","-3"])

# ======================================================================== Ch 12 Probability
T(12,'A',0,'fractions/decimals',"A bag holds 4 red, 5 blue and 3 green marbles. One marble is taken at random. Find P(blue).","5/12",[],
  "5 blue out of 12 marbles: 5/12",'num',Rational(5,4+5+3),["5/7","1/3"])
T(12,'A',0,'fractions/decimals',"A fair six-sided die is rolled. Find the probability of rolling a number greater than 4.","1/3",["2/6"],
  "5 and 6: 2 out of 6 = 1/3",'num',Rational(len([v for v in range(1,7) if v>4]),6),["1/2","2/3"])
T(12,'A',0,'fractions/decimals',"The probability that it rains tomorrow is 0.35. What is the probability that it does not rain?","0.65",["13/20","65%"],
  "1 − 0.35 = 0.65",'num',1-Rational(35,100),["0.35","0.75"],pct=True)
T(12,'B',1,None,"Three fair coins are tossed. Find the probability of getting exactly two heads.","3/8",["0.375"],
  "HHT, HTH, THH: 3 of the 8 equally likely outcomes",'num',Rational(sum(1 for o in itertools.product('HT',repeat=3) if o.count('H')==2),8),["2/3","1/4"])
T(12,'B',1,None,"Two fair six-sided dice are rolled. Find the probability that the total is 9.","1/9",["4/36"],
  "(3,6), (4,5), (5,4), (6,3): 4 of 36 outcomes = 1/9",'num',Rational(sum(1 for i in range(1,7) for j in range(1,7) if i+j==9),36),["1/12","1/6"])
T(12,'B',0,None,"One card is taken at random from a standard deck of 52 cards. Find the probability that it is a heart or a king.","4/13",["16/52"],
  "13 hearts + 4 kings − 1 king of hearts = 16 cards; 16/52 = 4/13",'num',Rational(13+4-1,52),["17/52","1/52"])
T(12,'C',1,None,"A spinner lands on red with probability 0.2. It is spun twice. Find the probability that it lands on red exactly once.","0.32",["8/25"],
  "P(red, not red) + P(not red, red) = 0.2 × 0.8 + 0.8 × 0.2 = 0.32",'num',2*Rational(2,10)*Rational(8,10),["0.16","0.04"])
T(12,'C',1,None,"A drawer has 7 black socks and 3 white socks. Two socks are taken out at random, without replacement. Find the probability that both are black.","7/15",["42/90","14/30"],
  "7/10 × 6/9 = 42/90 = 7/15",'num',Rational(7,10)*Rational(6,9),["49/100","7/10"])
T(12,'D',1,None,"A bag holds 3 red counters and some blue counters. Two counters are taken at random without replacement. The probability that both are red is 1/15. How many blue counters are in the bag?","7",[],
  "With N counters in all: (3/N) × (2/(N − 1)) = 1/15, so N(N − 1) = 90 and N = 10. There are 10 − 3 = 7 blue counters",'num',
  [s_ for s_ in solve(Rational(3)/x*2/(x-1)-Rational(1,15),x) if s_>0][0]-3,["10","12"])

# ======================================================================== Ch 13 Trigonometry
T(13,'A',0,'fractions/decimals',"A rope runs from the top of a vertical pole to a peg 9 m from its foot. The rope makes 60° with the level ground. How long is the rope?","18",["18 m"],
  "cos 60° = 9/rope, so rope = 9 ÷ 0.5 = 18 m",'num',9/cos(D(60)),["4.5","10.39"],
  fig={"t":"rtri","need":"H","ground":True,"A":{"l":"60°","v":60},"b":{"l":"9 m","v":9},"c":{"l":"?"}})
T(13,'A',0,'fractions/decimals',"A right-angled triangle has an angle of 28°. The side adjacent to it is 15 cm and the side opposite it is x cm. Find x, correct to 1 decimal place.","8.0",["x=8.0","8.0 cm"],
  "tan 28° = x/15, so x = 15 tan 28° ≈ 8.0 cm",'round',15*tan(D(28)),["28.2","7.0"],
  fig={"t":"rtri","need":"H","A":{"l":"28°","v":28},"b":{"l":"15 cm","v":15},"h":{"l":"x"}})
T(13,'A',1,'geometry',"Find the acute angle θ, to the nearest degree, if tan θ = 0.75.","37",["37°","θ=37"],
  "θ = tan⁻¹(0.75) ≈ 36.87° ≈ 37°",'round',atan(Rational(3,4))*180/pi,["53","1"])
T(13,'B',0,None,"A straight ramp 5 m long makes an angle of 12° with the level ground. How high does it rise? Give the answer correct to 2 decimal places.","1.04",["1.04 m"],
  "height = 5 sin 12° ≈ 1.04 m",'round',5*sin(D(12)),["4.89","1.06"])
T(13,'B',1,None,"A straight road climbs 7 m for every 10 m measured horizontally. Find the angle the road makes with the horizontal, to the nearest degree.","35",["35°"],
  "tan θ = 7/10, so θ = tan⁻¹(0.7) ≈ 34.99° ≈ 35°",'round',atan(Rational(7,10))*180/pi,["44","55"])
T(13,'B',0,None,"From a point 40 m from the base of a building, the angle of elevation of the top is 52°. Find the height of the building, to the nearest metre.","51",["51 m"],
  "height = 40 tan 52° ≈ 51.2 m ≈ 51 m",'round',40*tan(D(52)),["32","31"])
T(13,'C',0,None,"A plane climbs at a constant angle of 15° to the ground. How far has it flown along its path when it is 500 m above the ground? Give the answer to the nearest metre.","1932",["1932 m"],
  "sin 15° = 500/d, so d = 500 ÷ sin 15° ≈ 1932 m",'round',500/sin(D(15)),["1866","129"])
T(13,'C',0,None,"A lighthouse keeper looks down at a yacht at an angle of depression of 14°. The keeper's eyes are 45 m above the sea. How far is the yacht from the base of the lighthouse, to the nearest metre?","180",["180 m"],
  "The angle of elevation from the yacht is 14°: tan 14° = 45/d, so d = 45 ÷ tan 14° ≈ 180 m",'round',45/tan(D(14)),["11","186"])
T(13,'D',0,None,"From point A, the angle of elevation of the top of a tower is 30°. From point B, 20 m closer to the tower in a straight line, the angle of elevation is 45°. Find the height of the tower, correct to 1 decimal place.","27.3",["27.3 m"],
  "Let the height be h. From B the distance is h (tan 45° = 1); from A it is h + 20, so tan 30° = h/(h + 20). Then h√3 = h + 20 and h = 20/(√3 − 1) ≈ 27.3 m",'round',
  [s_ for s_ in solve(tan(D(30))*(x+20)-x*tan(D(45)),x) if s_>0][0],["20","11.5"])

# ======================================================================== Ch 14 Simultaneous linear equations
def pair(eqs, vs): return solve(eqs, vs, dict=True)[0]
T(14,'A',0,'linear equations',"Solve y = 3x and x + y = 20.","x=5, y=15",["(5,15)"],
  "Substitute: x + 3x = 20, so x = 5 and y = 15",'pairs',pair([y-3*x,x+y-20],[x,y]),["x=15, y=5","x=5, y=20/3"])
T(14,'A',1,'linear equations',"Solve x + y = 12 and x − y = 4.","x=8, y=4",["(8,4)"],
  "Add: 2x = 16, so x = 8 and y = 4",'pairs',pair([x+y-12,x-y-4],[x,y]),["x=4, y=8","x=6, y=6"])
T(14,'A',1,'negative numbers',"Solve x + y = −2 and x − y = 6.","x=2, y=−4",["(2,−4)"],
  "Add: 2x = 4, so x = 2 and y = −2 − 2 = −4",'pairs',pair([x+y+2,x-y-6],[x,y]),["x=-4, y=2","x=2, y=4"])
T(14,'B',1,None,"Solve 4x + 3y = 25 and 2x − 3y = −1.","x=4, y=3",["(4,3)"],
  "Add: 6x = 24, so x = 4; then 16 + 3y = 25 gives y = 3",'pairs',pair([4*x+3*y-25,2*x-3*y+1],[x,y]),["x=3, y=4","x=4, y=-3"])
T(14,'B',0,None,"Solve y = 2x − 5 and 3x + y = 15.","x=4, y=3",["(4,3)"],
  "Substitute: 3x + 2x − 5 = 15; 5x = 20; x = 4 and y = 3",'pairs',pair([y-2*x+5,3*x+y-15],[x,y]),["x=3, y=4","x=2, y=-1"])
T(14,'B',1,None,"Solve 2x + 3y = 7 and 5x − 2y = 8.","x=2, y=1",["(2,1)"],
  "× 2 and × 3: 4x + 6y = 14 and 15x − 6y = 24. Add: 19x = 38, so x = 2 and y = 1",'pairs',pair([2*x+3*y-7,5*x-2*y-8],[x,y]),["x=1, y=2","x=2, y=-1"])
T(14,'C',0,None,"At a café, 2 coffees and 3 muffins cost $21.50, and 4 coffees and 1 muffin cost $22.50. Find the cost of one muffin.","4.10",["$4.10","4.1"],
  "From the second: m = 22.50 − 4c. Then 2c + 3(22.50 − 4c) = 21.50; −10c = −46; c = 4.60 and m = 4.10",'num',pair([2*x+3*y-Rational(43,2),4*x+y-Rational(45,2)],[x,y])[y],["4.6","4.60"])
T(14,'C',1,None,"A quiz has 30 questions. Each right answer scores 4 marks and each wrong answer loses 1 mark. Every question is answered. Ali scores 85. How many questions did Ali get right?","23",[],
  "r + w = 30 and 4r − w = 85. Add: 5r = 115, so r = 23",'num',pair([x+y-30,4*x-y-85],[x,y])[x],["7","21"])
T(14,'D',0,None,"The line y = mx + c passes through (2, 7) and (−1, −2). Find m and c.","m=3, c=1",[],
  "7 = 2m + c and −2 = −m + c. Subtract: 9 = 3m, so m = 3 and c = 1",'pairs',pair([2*m+c-7,-m+c+2],[m,c]),["m=1, c=3","m=3, c=-1"])

# ======================================================================== Ch 15 Further factorisation
T(15,'A',0,'basic algebra',"Factorise 2x² + 9x + 4.","(2x+1)(x+4)",[],
  "ac = 8: 8 and 1. 2x² + 8x + x + 4 = 2x(x + 4) + (x + 4) = (2x + 1)(x + 4)",'factor',2*x**2+9*x+4,["(2x+4)(x+1)","(2x-1)(x-4)"])
T(15,'A',1,'basic algebra',"Factorise x² + 16x + 64.","(x+8)²",["(x+8)^2","(x+8)(x+8)"],
  "A perfect square: (x + 8)²",'factor',x**2+16*x+64,["(x+8)(x-8)","(x+16)(x+4)"])
T(15,'A',1,'basic algebra',"Factorise xy + 4x + 3y + 12.","(x+3)(y+4)",[],
  "x(y + 4) + 3(y + 4) = (x + 3)(y + 4)",'factor',x*y+4*x+3*y+12,["(x+4)(y+3)","(x+12)(y+1)"])
T(15,'B',0,None,"Factorise 3x² − 10x − 8.","(3x+2)(x−4)",[],
  "ac = −24: −12 and 2. 3x² − 12x + 2x − 8 = 3x(x − 4) + 2(x − 4) = (3x + 2)(x − 4)",'factor',3*x**2-10*x-8,["(3x-2)(x+4)","(3x-4)(x+2)"])
T(15,'B',1,None,"Factorise 4a² − 28a + 49.","(2a−7)²",["(2a-7)^2","(2a−7)(2a−7)"],
  "A perfect square: (2a)² − 2 × 2a × 7 + 7² = (2a − 7)²",'factor',4*a**2-28*a+49,["(2a+7)^2","(4a-7)(a-7)"])
T(15,'B',1,None,"Factorise by grouping: x³ − 2x² + 5x − 10.","(x−2)(x²+5)",["(x-2)(x^2+5)"],
  "x²(x − 2) + 5(x − 2) = (x − 2)(x² + 5)",'factor',x**3-2*x**2+5*x-10,["(x+2)(x^2-5)","(x-2)(x^2-5)"])
T(15,'C',0,None,"A rectangular rug has an area of (6x² + 7x − 20) m². Its width is (2x + 5) m. Find an expression for its length, in m.","3x−4",[],
  "6x² + 7x − 20 = (2x + 5)(3x − 4), so the length is (3x − 4) m",'expr',cancel((6*x**2+7*x-20)/(2*x+5)),["3x+4","3x-5"])
T(15,'C',1,None,"Find the value of k that makes x² − 18x + k a perfect square.","81",["k=81"],
  "(x − 9)² = x² − 18x + 81",'num',(Rational(-18,2))**2,["9","-81"])
T(15,'D',0,None,"Factorise fully: 4x³ + 2x² − 30x.","2x(2x−5)(x+3)",[],
  "2x(2x² + x − 15); ac = −30: 6 and −5. 2x² + 6x − 5x − 15 = (2x − 5)(x + 3)",'factor',4*x**3+2*x**2-30*x,["2x(2x+5)(x-3)","2x(2x^2+x-15)"])

# ======================================================================== Ch 16 Measurement
T(16,'A',0,'area/volume',"A garden bed is a trapezium. Its parallel sides are 9 m and 13 m long, and they are 6 m apart. Find its area.","66",["66 m²","66 m^2"],
  "A = ½(9 + 13) × 6 = 66 m²",'num',Rational(1,2)*(9+13)*6,["132","702"])
T(16,'A',1,'area/volume',"Find the volume of a rectangular prism 4 cm by 5 cm by 7.5 cm.","150",["150 cm³","150 cm^3"],
  "V = 4 × 5 × 7.5 = 150 cm³",'num',4*5*Rational(75,10),["16.5","20"])
T(16,'A',0,'area/volume',"Find the area of a circle of radius 6 cm, correct to 1 decimal place.","113.1",["113.1 cm²","113.1 cm^2"],
  "A = π × 6² = 36π ≈ 113.1 cm²",'round',pi*6**2,["37.7","18.8"])
T(16,'B',0,None,"A sports field is a rectangle 80 m by 40 m with a semicircle on each 40 m end. Find the area of the field, correct to the nearest square metre.","4457",["4457 m²","4457 m^2"],
  "Rectangle 80 × 40 = 3200 m²; the two semicircles make a circle of radius 20 m: π × 20² ≈ 1256.6 m². Total ≈ 4457 m²",'round',80*40+pi*20**2,["5713","3828"])
T(16,'B',1,None,"Find the total surface area of a closed cylinder with radius 3 cm and height 10 cm, correct to 1 decimal place.","245.0",["245.0 cm²","245.0 cm^2"],
  "2πr² + 2πrh = 18π + 60π = 78π ≈ 245.0 cm²",'round',2*pi*3**2+2*pi*3*10,["188.5","216.8"])
T(16,'B',1,None,"A prism has a right-angled triangle as its cross-section, with shorter sides 6 cm and 8 cm. The prism is 15 cm long. Find its volume.","360",["360 cm³","360 cm^3"],
  "Cross-section ½ × 6 × 8 = 24 cm²; V = 24 × 15 = 360 cm³",'num',Rational(1,2)*6*8*15,["720","29"])
T(16,'C',1,None,"A concrete path is 1.2 m wide, 15 m long and 8 cm thick. How many cubic metres of concrete are needed?","1.44",["1.44 m³","1.44 m^3"],
  "8 cm = 0.08 m; V = 1.2 × 15 × 0.08 = 1.44 m³",'num',Rational(12,10)*15*Rational(8,100),["144","14.4"])
T(16,'C',0,None,"The four walls of a room are each 2.7 m high, and the floor is 5 m by 4 m. One litre of paint covers 12 m². How many litres of paint are needed for one coat on the walls?","4.05",["4.05 L"],
  "Wall area = 2(5 + 4) × 2.7 = 48.6 m²; 48.6 ÷ 12 = 4.05 L",'num',2*(5+4)*Rational(27,10)/12,["1.8","2.025"])
T(16,'D',1,None,"A solid metal cube with edges 6 cm long is melted down and made into a cylinder of radius 3 cm. Find the height of the cylinder, correct to 2 decimal places.","7.64",["7.64 cm"],
  "Cube: 6³ = 216 cm³. Cylinder: π × 3² × h = 9πh. So h = 216 ÷ (9π) = 24/π ≈ 7.64 cm",'round',solve(pi*3**2*h-6**3,h)[0],["24","2.55"])

# ======================================================================== Ch 17 Quadratic equations
T(17,'A',0,'linear equations',"Solve (x − 4)(x + 9) = 0.","x = 4 or x = −9",["4,−9","x=−9 or x=4"],
  "One of the factors is zero: x − 4 = 0 or x + 9 = 0",'set',solve((x-4)*(x+9),x),["x=-4 or x=9","x=4"],unordered=True)
T(17,'A',0,'factors/indices',"Solve 5x² = 80.","x = 4 or x = −4",["x=±4","4,−4"],
  "x² = 16, so x = 4 or x = −4",'set',solve(5*x**2-80,x),["x=4","x=16 or x=-16"],unordered=True)
T(17,'A',0,'basic algebra',"Solve x² + 6x = 0.","x = 0 or x = −6",["0,−6","x=−6 or x=0"],
  "x(x + 6) = 0, so x = 0 or x = −6",'set',solve(x**2+6*x,x),["x=-6","x=0 or x=6"],unordered=True)
T(17,'B',0,None,"Solve x² − 2x − 24 = 0.","x = 6 or x = −4",["6,−4","x=−4 or x=6"],
  "(x − 6)(x + 4) = 0",'set',solve(x**2-2*x-24,x),["x=-6 or x=4","x=6"],unordered=True)
T(17,'B',0,None,"Solve 2x² + 5x − 12 = 0.","x = 3/2 or x = −4",["x=1.5 or x=−4","3/2,−4"],
  "(2x − 3)(x + 4) = 0, so x = 3/2 or x = −4",'set',solve(2*x**2+5*x-12,x),["x=-3/2 or x=4","x=3 or x=-4"],unordered=True)
T(17,'B',1,None,"Use the quadratic formula to solve x² + 4x − 7 = 0. Give exact answers.","x=−2±√11",["−2+√11,−2−√11","x=−2+√11 or x=−2−√11"],
  "x = (−4 ± √(16 + 28))/2 = (−4 ± √44)/2 = −2 ± √11",'set',solve(x**2+4*x-7,x),["x=2±√11","x=-2±√44"],unordered=True)
T(17,'C',0,None,"A rectangle is 5 cm longer than it is wide, and its area is 84 cm². Find its width.","7",["7 cm"],
  "w(w + 5) = 84; w² + 5w − 84 = 0; (w + 12)(w − 7) = 0; w = 7 cm",'num',[s_ for s_ in solve(x*(x+5)-84,x) if s_>0][0],["12","-12"])
T(17,'C',0,None,"A stone is thrown upwards from ground level. Its height after t seconds is h = 25t − 5t² metres. After how many seconds does it hit the ground again (t > 0)?","5",["t=5","5 s"],
  "25t − 5t² = 0; 5t(5 − t) = 0; t = 0 or t = 5. It lands after 5 s",'num',[s_ for s_ in solve(25*t-5*t**2,t) if s_>0][0],["2.5","25"])
T(17,'D',1,None,"Solve 3x² − 5x − 1 = 0, giving the answers correct to 2 decimal places.","x = 1.85 or x = −0.18",["1.85,−0.18","x=−0.18 or x=1.85"],
  "x = (5 ± √(25 + 12))/6 = (5 ± √37)/6 ≈ 1.85 or −0.18",'rset',solve(3*x**2-5*x-1,x),["x=1.85 or x=0.18","x=1.85"],unordered=True,dp=2)

# ======================================================================== Ch 18 Rates & direct proportion
T(18,'A',0,'ratios/percentages',"A cyclist covers 54 km in 2.5 hours. Find the cyclist's average speed in km/h.","21.6",["21.6 km/h"],
  "54 ÷ 2.5 = 21.6 km/h",'num',Rational(54)/Rational(5,2),["135","0.046"])
T(18,'A',0,'fractions/decimals',"Convert 15 m/s to km/h.","54",["54 km/h"],
  "15 × 3600 ÷ 1000 = 54 km/h",'num',Rational(15*3600,1000),["4.17","900"])
T(18,'A',0,'ratios/percentages',"A tap fills a 45 L bucket in 3 minutes. Find the rate of flow in litres per minute.","15",["15 L/min"],
  "45 ÷ 3 = 15 L/min",'num',Rational(45,3),["135","1/15"])
T(18,'B',1,None,"y is directly proportional to x, and y = 21 when x = 6. Find y when x = 10.","35",["y=35"],
  "k = 21 ÷ 6 = 3.5; y = 3.5 × 10 = 35",'num',Rational(21,6)*10,["25","12.6"])
T(18,'B',1,None,"4 workers take 9 days to build a fence. At the same rate, how many days would 6 workers take?","6",["6 days"],
  "4 × 9 = 36 worker-days; 36 ÷ 6 = 6 days",'num',Rational(4*9,6),["13.5","11"])
T(18,'B',0,None,"A train travels at 96 km/h for 45 minutes. How far does it travel, in km?","72",["72 km"],
  "45 minutes = 0.75 h; 96 × 0.75 = 72 km",'num',96*Rational(45,60),["4320","128"])
T(18,'C',0,None,"Petrol costs $1.95 per litre, and a car uses 7.2 L per 100 km. Find the cost of the petrol for a 650 km trip, to the nearest cent.","91.26",["$91.26"],
  "650 × 7.2/100 = 46.8 L; 46.8 × 1.95 = $91.26",'num',650*Rational(72,1000)*Rational(195,100),["46.80","9126"])
T(18,'C',0,None,"A tap drips 3 mL of water every 5 seconds. How many litres drip in one day?","51.84",["51.84 L"],
  "3 ÷ 5 = 0.6 mL/s; 0.6 × 86 400 = 51 840 mL = 51.84 L",'num',Rational(3,5)*24*3600/1000,["51840","864"])
T(18,'D',1,None,"y varies inversely as the square of x. When x = 2, y = 45. Find x when y = 5, where x > 0.","6",["x=6"],
  "y = k/x²: k = 45 × 4 = 180. 5 = 180/x², so x² = 36 and x = 6",'num',[s_ for s_ in solve(45*4/x**2-5,x) if s_>0][0],["18","36"])

# ======================================================================== Ch 19 Statistics
T(19,'A',0,'fractions/decimals',"Find the mean of 8, 15, 9, 22 and 16.","14",[],
  "(8 + 15 + 9 + 22 + 16) ÷ 5 = 70 ÷ 5 = 14",'num',Rational(sum([8,15,9,22,16]),5),["15","70"])
T(19,'A',0,'negative numbers',"The temperatures on seven days were 4, −2, 7, −5, 0, 3 and 6 °C. Find the range.","12",["12 °C","12°C"],
  "Range = 7 − (−5) = 12",'num',max([4,-2,7,-5,0,3,6])-min([4,-2,7,-5,0,3,6]),["2","9"])
T(19,'A',0,'fractions/decimals',"Find the median of 3.4, 2.9, 4.1 and 3.8.","3.6",[],
  "Ordered: 2.9, 3.4, 3.8, 4.1. The median is (3.4 + 3.8) ÷ 2 = 3.6",'num',st.median([Rational(v) for v in ['3.4','2.9','4.1','3.8']]),["3.55","4.1"])
T(19,'B',0,None,"The frequency table shows how many pets each of 20 students owns. Find the mean number of pets per student.","2.55",[],
  "Total = 1×3 + 2×6 + 3×8 + 4×3 = 51 pets; 51 ÷ 20 = 2.55",'num',Rational(1*3+2*6+3*8+4*3,20),["2.5","5"],
  fig={"t":"freqtable","head":["Number of pets","Frequency"],"rows":[[1,3],[2,6],[3,8],[4,3]]})
T(19,'B',0,None,"Find the interquartile range of 3, 5, 6, 8, 9, 11, 12, 15.","6",["IQR=6"],
  "Lower half 3, 5, 6, 8: Q1 = 5.5. Upper half 9, 11, 12, 15: Q3 = 11.5. IQR = 11.5 − 5.5 = 6",'num',halves_iqr([3,5,6,8,9,11,12,15]),["12","5"])
T(19,'B',1,None,"The stem-and-leaf plot shows the ages of 9 hikers. What is their median age?","32",[],
  "The ages in order are 21, 24, 27, 30, 32, 35, 38, 43, 46. The 5th is 32",'num',Rational(st.median([21,24,27,30,32,35,38,43,46])),["30","35"],
  fig={"t":"stemleaf","rows":[["2","1 4 7"],["3","0 2 5 8"],["4","3 6"]],"key":"2 | 1 = 21"})
T(19,'C',0,None,"Jo's mean mark over five tests is 72. Four of the marks were 65, 80, 70 and 78. What did Jo get on the other test?","67",[],
  "Total = 5 × 72 = 360; 360 − (65 + 80 + 70 + 78) = 360 − 293 = 67",'num',5*72-(65+80+70+78),["72","73.25"])
T(19,'C',0,None,"In a class, the mean height of the 10 boys is 165 cm and the mean height of the 14 girls is 159 cm. Find the mean height of the whole class.","161.5",["161.5 cm"],
  "(10 × 165 + 14 × 159) ÷ 24 = (1650 + 2226) ÷ 24 = 3876 ÷ 24 = 161.5 cm",'num',Rational(10*165+14*159,24),["162","162.5"])
T(19,'D',0,None,"Five positive whole numbers have a mode of 4, a median of 5 and a mean of 6. What is the largest possible value of the biggest number?","11",[],
  "The total is 30. The mode 4 must appear at least twice and below the median: 4, 4, 5, a, b with a + b = 17. a = 5 would make 5 a second mode, so a ≥ 6 and b ≤ 11",'num',
  max(max(s_) for s_ in itertools.combinations_with_replacement(range(1,31),5) if sum(s_)==30 and sorted(s_)[2]==5
      and (lambda cnt: cnt.get(4,0)>max(v for kk,v in cnt.items() if kk!=4))({v:s_.count(v) for v in s_})),["12","13"])

# ======================================================================== checks
UNITS = r'(?:\s*(?:cm²|cm\^2|m²|m\^2|cm³|cm\^3|m³|m\^3|cm|mm|km/h|km|m/s|m|mL|L/min|L|hours|s|days|visits|units|°C|°|%))$'
def strip_units(s): return re.sub(UNITS, '', s.replace('$', '').strip()).strip()
def num_of(s):
    s0 = strip_units(s); s0 = re.sub(r'^[A-Za-zθ]+\s*=\s*', '', s0)
    s0 = s0.replace('½', '1/2')
    if s0 == '3 1/2' or s0 == '31/2': return Rational(7, 2)
    return parse(s0.replace('3½', '7/2'))
def eq_rhs(s):
    """An equation of a line written any way ("y=7−3x", "3x+y=7", "x+2y=6") as y in terms of x."""
    s0 = s.replace('−', '-').replace('½', '(1/2)')
    lhs, rhs = s0.split('=')
    return solve(parse(lhs) - parse(rhs), y)[0]
def numeric_same(e1, e2):
    syms = sorted((e1 - e2).free_symbols, key=str)
    for vals in [(2, 3, 5, 7), (1.5, 4.25, 3.5, 6.75), (11, 0.4, 9, 2.5)]:
        sub = {s_: v for s_, v in zip(syms, vals)}
        if abs(complex(N((e1 - e2).subs(sub)))) > 1e-9: return False
    return True
def set_vals(s):
    s0 = s.replace('−', '-'); out = []
    for pt in re.split(r'\s*(?:,|\bor\b)\s*', s0):
        pt = re.sub(r'^x\s*=\s*', '', pt.strip())
        if '±' in pt: bs, rs = pt.split('±'); bv = parse(bs) if bs else 0; out += [bv + parse(rs), bv - parse(rs)]
        else: out.append(parse(pt))
    return out

def check(e):
    """(answer ok, [problems with alts])"""
    kd, val, ans = e['kind'], e['val'], e['a']; bad = []
    def same_num(s):
        s = s.replace('−', '-')
        pt_ = re.match(r'^\(\s*0\s*,\s*(.+)\)$', s)          # "(0,-4)" for a y-intercept
        if pt_: s = pt_.group(1)
        if e.get('pct') and s.endswith('%'): return simplify(parse(s[:-1]) / 100 - val) == 0   # "65%" for a probability
        try: return simplify(num_of(s) - val) == 0
        except Exception: return False
    if kd == 'num': ok = same_num(ans); bad = [z for z in e['alts'] if not same_num(z)]
    elif kd == 'round':
        dp = len(ans.split('.')[1]) if '.' in ans else 0
        ok = f"{float(val):.{dp}f}" == ans
        bad = [z for z in e['alts'] if strip_units(re.sub(r'^[A-Za-zθ]+\s*=\s*', '', z)) != ans]
    elif kd in ('expr', 'factor'):
        def same_expr(s):
            try: g = eq_rhs(s) if ('=' in s and not re.match(r'^\s*y\s*=', s.replace('−', '-'))) else parse(s)
            except Exception: return False
            return simplify(g - val) == 0
        ok = same_expr(ans) and (kd != 'factor' or isinstance(parse(ans), (Mul, Pow)))
        bad = [z for z in e['alts'] if not same_expr(z)]
    elif kd == 'numeq':
        g = lambda s: parse(s.replace('sqrt', '√').replace('π', '(pi)'))
        ok = numeric_same(g(ans), val); bad = [z for z in e['alts'] if not numeric_same(g(z), val)]
    elif kd in ('set', 'rset'):
        want = sorted(N(v) for v in val)
        def same_set(s):
            try: got = sorted(N(v) for v in set_vals(s))
            except Exception: return False
            if len(got) != len(want): return False
            if kd == 'set': return all(abs(g_ - w_) < 1e-9 for g_, w_ in zip(got, want))
            return all(f"{float(g_):.{e['dp']}f}" == f"{float(w_):.{e['dp']}f}" and abs(float(g_) - round(float(g_), e['dp'])) < 1e-12 for g_, w_ in zip(got, want))
        ok = same_set(ans); bad = [z for z in e['alts'] if not same_set(z)]
    elif kd == 'pairs':
        def same_pairs(s):
            s0 = s.replace('−', '-').strip()
            if s0.startswith('('):
                vs = [parse(v) for v in s0.strip('()').split(',')]; keys = list(val)
                return len(vs) == len(keys) and all(simplify(vs[i] - val[keys[i]]) == 0 for i in range(len(keys)))
            got = {}
            for pt in s0.split(','): kk, vv = pt.split('='); got[SYM[kk.strip()]] = parse(vv)
            return len(got) == len(val) and all(simplify(got[kk] - vv) == 0 for kk, vv in val.items())
        ok = same_pairs(ans); bad = [z for z in e['alts'] if not same_pairs(z)]
    elif kd == 'pt':
        def same_pt(s):
            vs = [parse(v) for v in s.replace('−', '-').strip('() ').split(',')]
            return len(vs) == 2 and all(simplify(vs[i] - val[i]) == 0 for i in range(2))
        ok = same_pt(ans); bad = [z for z in e['alts'] if not same_pt(z)]
    elif kd == 'ineq':
        rel = lambda s: parse_rel(s)
        ok = solve_univariate_inequality(rel(ans), x, relational=False) == val
        bad = [z for z in e['alts'] if solve_univariate_inequality(rel(z), x, relational=False) != val]
    elif kd == 'text': ok = ans == val; bad = [z for z in e['alts'] if z != val]
    else: ok = False
    return ok, bad

def parse_rel(s):
    s0 = s.replace('−', '-'); mm = re.match(r'^(.*?)(<=|>=|<|>)(.*)$', s0)
    L, op, R = parse(mm.group(1)), mm.group(2), parse(mm.group(3))
    return {'<': L < R, '>': L > R, '<=': L <= R, '>=': L >= R}[op]

HOW = {'num': 'sympy exact value', 'expr': 'sympy simplify(answer − expected) = 0', 'factor': 'sympy: expands to the question, and is a product',
       'round': 'sympy value rounded to the stated places', 'set': 'sympy solve() solution set', 'rset': 'sympy solve(), each root rounded',
       'pairs': 'sympy solve() of the system', 'pt': 'sympy exact coordinates', 'ineq': 'sympy solve_univariate_inequality',
       'numeq': 'sympy solve(), compared at three sets of values', 'text': 'script: congruence test from the givens'}

def js_item(e):
    o = {'ch': e['ch'], 's': e['s'], 'concept': e['concept']}
    if e['skill']: o['skill'] = e['skill']
    o.update({'q': e['q'], 'a': e['a'], 'alts': e['alts'], 'h': e['h'], 'w': e['w']})
    if e.get('unordered'): o['unordered'] = True
    if e.get('fig'): o['fig'] = e['fig']
    return o

def js_line():
    return 'const ASSESSMENT=' + json.dumps([js_item(e) for e in BANK], ensure_ascii=False, separators=(',', ':')) + ';'

def review_md():
    md = ['# Assessment bank — review list', '',
          'Generated by `tests/sympy_assessment_bank.py --write`. Do not edit by hand: change the generator and rerun it.', '',
          f'{len(BANK)} questions: 9 per chapter (3 A one-step, 3 B multi-step, 3 hard: C word problem or D challenge) for the 18',
          'chapters. Stored in `ASSESSMENT` in `index.html`; shown only in the ability test, never in Practice, Review mistakes or the gallery.',
          'Every answer was recomputed from the question’s givens (method in brackets) and agreed; every alternative form was',
          'checked against it. “Must be rejected” lists typical wrong answers that the app’s marking is tested to reject.', '',
          '**Basic skills** (A questions only) and the Year 8 textbook chapter each points to:', '',
          '| Skill | Year 8 | A questions |', '|---|---|---|']
    for sk, y8 in SKILLS.items(): md.append(f'| {sk} | {y8} | {sum(1 for e in BANK if e["skill"] == sk)} |')
    md.append('')
    for ch in sorted(CONCEPTS):
        md.append(f'## Chapter {ch}'); md.append('')
        for i, e in enumerate([e for e in BANK if e['ch'] == ch], 1):
            tag = f"**{i}. [{e['s']}]** {e['concept']}" + (f" · skill: *{e['skill']}*" if e['skill'] else '')
            figs = f" · figure: `{e['fig']['t']}`" + (' (sketch)' if e['fig'].get('style') == 'sketch' else '') if e.get('fig') else ''
            q_ = re.sub(r'<sup>(.*?)</sup>', r'^(\1)', e['q'])
            md.append(f"- {tag}{figs}  \n  {q_}  \n  **Answer:** {e['a']}" + (' *(any order)*' if e.get('unordered') else '') +
                      f" · also accepts: {', '.join(e['alts']) or 'none'} · must be rejected: {', '.join(e['w'])}  \n  *Working:* {e['h']}  \n  *Checked by:* {HOW[e['kind']]}")
        md.append('')
    return '\n'.join(md) + '\n'

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    root = os.path.join(HERE, '..'); html = os.path.join(root, 'index.html'); doc = os.path.join(root, 'docs', 'assessment-bank-review.md')
    passed = 0; problems = []
    for e in BANK:
        ok, bad = check(e)
        if ok and not bad: passed += 1
        else: problems.append(f"ch{e['ch']} {e['s']} {e['q'][:70]} | answer {e['a']} ok={ok} | alts not equal: {bad} | computed {e['val']}")
    counts = {}
    for e in BANK: counts.setdefault(e['ch'], {'A': 0, 'B': 0, 'C': 0, 'D': 0})[e['s']] += 1
    for pr in problems: print('FAIL', pr)
    print(f'assessment bank: {len(BANK)} questions; sympy agrees with {passed} (answer and every alt)')
    print('per chapter:', json.dumps(counts))
    if '--write' in sys.argv:
        if problems: sys.exit('not written: fix the problems first')
        s = open(html, encoding='utf-8', newline='').read()
        new, nsub = re.subn(r'^const ASSESSMENT=.*;$', lambda _: js_line(), s, count=1, flags=re.M)
        if nsub != 1: sys.exit('index.html has no "const ASSESSMENT=" line')
        open(html, 'w', encoding='utf-8', newline='').write(new)
        open(doc, 'w', encoding='utf-8', newline='\n').write(review_md())
        print('wrote index.html (ASSESSMENT) and docs/assessment-bank-review.md')
    else:
        src = sys.argv[1] if len(sys.argv) > 1 else html
        s = open(src, encoding='utf-8').read(); mm = re.search(r'^const ASSESSMENT=.*;$', s, flags=re.M)
        same = bool(mm) and mm.group(0) == js_line()
        if not same: problems.append('index.html does not hold this bank (run with --write)')
        print(('PASS' if same else 'FAIL') + ' index.html holds exactly this bank')
        doc_same = os.path.exists(doc) and open(doc, encoding='utf-8').read() == review_md()
        if not doc_same: problems.append('docs/assessment-bank-review.md is out of date (run with --write)')
        print(('PASS' if doc_same else 'FAIL') + ' docs/assessment-bank-review.md is up to date')
        total = len(BANK) + 2
        print(f'RESULT {passed + same + doc_same}/{total}')
        sys.exit(0 if not problems else 1)
