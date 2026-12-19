"""New question bank. Each answer is checked against an independent sympy computation from the question's givens.
Usage (regenerate): python sympy_new_bank.py <out.js> <review.md>
       (figures): python sympy_new_bank.py --write [index.html]
         Writes the figure (fig=) and the old text (idq=, for a reworded question) of every question that has one into
         EXTRA_QUESTIONS in index.html, in place, and leaves every other question exactly as it is. Step 4 (solids and
         composite shapes, docs/diagram-audit.md 5.12) uses this; the step 2 figures in EXTRA_QUESTIONS were added by hand
         before this option existed and are not listed here. A reworded question's line in docs/new-questions-review.md is
         updated too.
Imported by sympy_check.py, which only uses NEW and verify() (and checks every fig= and idq= here is in index.html)."""
import sys, json, math
from sympy import *
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
import re

x, y, a, b, c, k, m, n, p, q, t, w, l, h, r = symbols('x y a b c k m n p q t w l h r')
P, V, C, F, I, A = symbols('P V C F I A')
SYM = {s.name: s for s in [x, y, a, b, c, k, m, n, p, q, t, w, l, h, r, P, V, C, F, I, A]}
D = lambda d: d * pi / 180
NEW = []
def Q(ch, s, q_, a_, alts, h_, kind, val=None, **kw):
    NEW.append(dict(ch=ch, s=s, q=q_, a=a_, alts=alts, h=h_, kind=kind, val=val, **kw))

# ---------------- CH1 Algebra (A+1 B+2 C+2 D+1)
Q(1,'A',"Evaluate 4p − 3q when p = 2, q = −5.","23",["23"],"4(2) − 3(−5) = 8 + 15 = 23",'num',4*2-3*(-5))
Q(1,'B',"Expand and simplify (x − 4)(x − 9).","x²−13x+36",["x^2-13x+36"],"x² − 9x − 4x + 36 = x² − 13x + 36",'expr',expand((x-4)*(x-9)))
Q(1,'B',"Simplify 2x(x + 3) − x(x − 5).","x²+11x",["x^2+11x"],"2x² + 6x − x² + 5x = x² + 11x",'expr',expand(2*x*(x+3)-x*(x-5)))
Q(1,'C',"A rectangle has length (x + 7) m and width (x − 2) m. Write an expanded expression for its area.","x²+5x−14",["x^2+5x-14"],"(x+7)(x−2) = x² − 2x + 7x − 14 = x² + 5x − 14",'expr',expand((x+7)*(x-2)))
Q(1,'C',"A box has a square base of side x cm and height (x + 4) cm. Write an expanded expression for its volume.","x³+4x²",["x^3+4x^2"],"V = x × x × (x + 4) = x³ + 4x²",'expr',expand(x*x*(x+4)),fig={"t":"solid","kind":"box","need":"H","w":{"l":"x cm"},"d":{"l":"x cm"},"h":{"l":"(x + 4) cm"}})
Q(1,'D',"If a − b = 4 and ab = 6, find a² + b².","28",["28"],"a² + b² = (a − b)² + 2ab = 16 + 12 = 28",'num',4**2+2*6)

# ---------------- CH2 Pythagoras & surds (A+1 B+3 C+2 D+2)
Q(2,'A',"Simplify √98.","7√2",["7√2"],"√(49×2) = 7√2",'expr',sqrt(98))
Q(2,'B',"Simplify 4√5 − √20.","2√5",["2√5"],"√20 = 2√5, so 4√5 − 2√5 = 2√5",'expr',4*sqrt(5)-sqrt(20))
Q(2,'B',"A rectangle is 4 cm by 8 cm. Find the length of its diagonal in simplest surd form.","4√5",["4√5 cm"],"d² = 16 + 64 = 80; d = √80 = 4√5 cm",'expr',sqrt(4**2+8**2))
Q(2,'B',"Expand and simplify √2(√6 + 3).","2√3+3√2",["3√2+2√3"],"√2 × √6 = √12 = 2√3; √2 × 3 = 3√2",'expr',expand(sqrt(2)*(sqrt(6)+3)))
Q(2,'C',"A ship sails 9 km east and then 12 km north. How far is it from its starting point?","15",["15 km"],"d² = 81 + 144 = 225; d = 15 km",'num',sqrt(9**2+12**2))
Q(2,'C',"An isosceles triangle has equal sides 10 cm and base 12 cm. Find its height.","8",["8 cm"],"Half the base is 6; h² = 100 − 36 = 64; h = 8 cm",'num',sqrt(10**2-6**2))
Q(2,'D',"Rationalise the denominator: 6/√3.","2√3",["2√3"],"6/√3 × √3/√3 = 6√3/3 = 2√3",'expr',6/sqrt(3))
Q(2,'D',"A right-angled triangle has legs x cm and (x + 7) cm and hypotenuse 13 cm. Find x.","5",["x=5","5 cm"],"x² + (x+7)² = 169; 2x² + 14x − 120 = 0; x² + 7x − 60 = 0; (x+12)(x−5) = 0; x = 5",'num',[s_ for s_ in solve(x**2+(x+7)**2-169) if s_>0][0])

# ---------------- CH3 Consumer arithmetic (A+3 B+4 C+2 D+2)
Q(3,'A',"Find 35% of $80.","28",["$28"],"0.35 × 80 = 28",'num',Rational(35,100)*80)
Q(3,'A',"A $60 item is discounted by 25%. What is the sale price?","45",["$45"],"60 × 0.75 = $45",'num',60*Rational(75,100))
Q(3,'A',"Find the simple interest on $2400 at 3% p.a. for 4 years.","288",["$288"],"I = 2400 × 0.03 × 4 = $288",'num',2400*Rational(3,100)*4)
Q(3,'B',"A price rises from $40 to $50. What is the percentage increase?","25",["25%"],"Increase $10; (10/40) × 100 = 25%",'num',Rational(10,40)*100)
Q(3,'B',"After 10% GST is added, an item costs $132. What was the price before GST?","120",["$120"],"132 ÷ 1.1 = $120",'num',132/Rational(11,10))
Q(3,'B',"How much must be invested at 5% p.a. simple interest to earn $600 interest in 4 years?","3000",["$3000","$3,000"],"P = I/(rt) = 600/(0.05 × 4) = $3000",'num',600/(Rational(5,100)*4))
Q(3,'B',"A salesperson earns $500 per week plus 4% commission on sales. Find the weekly pay when sales are $12 000.","980",["$980"],"500 + 0.04 × 12000 = 500 + 480 = $980",'num',500+Rational(4,100)*12000)
Q(3,'C',"A phone costs $900. It is reduced by 20%, then the sale price is reduced by a further 10%. Find the final price.","648",["$648"],"900 × 0.8 × 0.9 = $648",'num',900*Rational(8,10)*Rational(9,10))
Q(3,'C',"A car bought for $25 000 is sold for $21 000. What is the percentage loss?","16",["16%"],"Loss $4000; (4000/25000) × 100 = 16%",'num',Rational(4000,25000)*100)
Q(3,'D',"At what simple interest rate (% p.a.) will $4000 earn $1200 interest in 5 years?","6",["6%"],"r = I/(Pt) = 1200/(4000 × 5) = 0.06 = 6%",'num',Rational(1200,4000*5)*100)
Q(3,'D',"A price is increased by 25%. By what percentage must the new price be decreased to get back to the original price?","20",["20%"],"New price = 1.25P. Decrease 0.25P out of 1.25P = 0.2 = 20%",'num',Rational(25,125)*100)

# ---------------- CH4 Factorisation (A+2 B+4 C+2 D+2)
Q(4,'A',"Factorise 5x² + 15x.","5x(x+3)",["5x(x + 3)"],"HCF = 5x",'factor',5*x**2+15*x)
Q(4,'A',"Factorise x² − 9x + 20.","(x−4)(x−5)",["(x-5)(x-4)"],"p+q = −9, pq = 20 → −4 and −5",'factor',x**2-9*x+20)
Q(4,'B',"Factorise x² + 2x − 35.","(x+7)(x−5)",["(x-5)(x+7)"],"p+q = 2, pq = −35 → 7 and −5",'factor',x**2+2*x-35)
Q(4,'B',"Factorise 25 − x².","(5+x)(5−x)",["(5-x)(5+x)"],"Difference of two squares: 5² − x²",'factor',25-x**2)
Q(4,'B',"Factorise ab + 3a + 2b + 6.","(a+2)(b+3)",["(b+3)(a+2)"],"a(b+3) + 2(b+3) = (a+2)(b+3)",'factor',a*b+3*a+2*b+6)
Q(4,'B',"Factorise fully: 4x² − 36.","4(x+3)(x−3)",["4(x-3)(x+3)"],"4(x² − 9) = 4(x+3)(x−3)",'factor',4*x**2-36)
Q(4,'C',"A rectangle has area x² − x − 30. Write its length and width as binomials.","(x−6)(x+5)",["(x+5)(x-6)"],"p+q = −1, pq = −30 → −6 and 5",'factor',x**2-x-30)
Q(4,'C',"Factorise x² − 10x + 25, and hence find the value of x that makes it zero.","5",["x=5"],"(x−5)² = 0 when x = 5",'num',solve(x**2-10*x+25)[0])
Q(4,'D',"Factorise fully: 2x³ − 18x.","2x(x+3)(x−3)",["2x(x-3)(x+3)"],"2x(x² − 9) = 2x(x+3)(x−3)",'factor',2*x**3-18*x)
Q(4,'D',"Factorise (x + 1)² − 16.","(x+5)(x−3)",["(x-3)(x+5)"],"Difference of squares: (x+1+4)(x+1−4) = (x+5)(x−3)",'factor',(x+1)**2-16)

# ---------------- CH5 Linear equations & inequalities (A+2 B+4 C+2 D+2)
Q(5,'A',"Solve 5x + 4 = 29.","5",["x=5"],"5x = 25; x = 5",'num',solve(5*x+4-29)[0])
Q(5,'A',"Solve 7 − 2x = 15.","−4",["x=−4","x = -4"],"−2x = 8; x = −4",'num',solve(7-2*x-15)[0])
Q(5,'B',"Solve 4(x + 3) = 2x + 18.","3",["x=3"],"4x + 12 = 2x + 18; 2x = 6; x = 3",'num',solve(4*(x+3)-2*x-18)[0])
Q(5,'B',"Solve (3x − 1)/4 = 5.","7",["x=7"],"3x − 1 = 20; 3x = 21; x = 7",'num',solve((3*x-1)/4-5)[0])
Q(5,'B',"Solve 5 − 3x ≥ 11.","x≤−2",["x ≤ -2","x<=-2"],"−3x ≥ 6; divide by −3 and flip: x ≤ −2",'ineq',solve_univariate_inequality(5-3*x>=11,x,relational=False))
Q(5,'B',"Solve 2(x − 5) − 3(x + 1) = 0.","−13",["x=−13","x = -13"],"2x − 10 − 3x − 3 = 0; −x − 13 = 0; x = −13",'num',solve(2*(x-5)-3*(x+1))[0])
Q(5,'C',"Jo is 3 times as old as her brother. In 5 years their ages will add to 42. How old is Jo now?","24",["24 years"],"Brother b, Jo 3b: (3b+5) + (b+5) = 42; 4b = 32; b = 8; Jo is 24",'num',3*solve((3*b+5)+(b+5)-42)[0])
Q(5,'C',"A taxi charges $4 flagfall plus $2.50 per km. A trip cost $39. How many km was the trip?","14",["14 km"],"4 + 2.5k = 39; 2.5k = 35; k = 14",'num',solve(4+Rational(5,2)*k-39)[0])
Q(5,'D',"Solve (x + 2)/5 − (x − 4)/3 = 2.","−2",["x=−2","x = -2"],"LCD 15: 3(x+2) − 5(x−4) = 30; 3x + 6 − 5x + 20 = 30; −2x = 4; x = −2",'num',solve((x+2)/5-(x-4)/3-2)[0])
Q(5,'D',"Find the largest integer x that satisfies 3(x − 2) < x + 7.","6",["x=6"],"3x − 6 < x + 7; 2x < 13; x < 6.5, so the largest integer is 6",'num',max(i for i in range(-50,50) if 3*(i-2) < i+7))

# ---------------- CH6 Formulas (A+4 B+3 C+2 D+2)
Q(6,'A',"Using P = 2(l + w), find P when l = 12 and w = 7.","38",["38 cm"],"P = 2(12 + 7) = 2 × 19 = 38",'num',2*(12+7))
Q(6,'A',"Using A = πr², find A when r = 10. (Use π ≈ 3.14.)","314",["314 cm²"],"A = 3.14 × 100 = 314",'num',Rational(314,100)*100)
Q(6,'A',"Make b the subject of P = a + b + c.","b=P−a−c",["P-a-c"],"Subtract a and c from both sides: b = P − a − c",'expr',solve(P-a-b-c,b)[0])
Q(6,'A',"Using F = 9C/5 + 32, find F when C = 25.","77",["77°"],"F = 9 × 25/5 + 32 = 45 + 32 = 77",'num',Rational(9,5)*25+32)
Q(6,'B',"Make h the subject of V = lwh.","h=V/(lw)",["V/(lw)","V/lw"],"Divide both sides by lw: h = V/(lw)",'expr',solve(V-l*w*h,h)[0])
Q(6,'B',"Using V = ⅓πr²h, find V when r = 3 and h = 7 (in terms of π).","21π",["21π cm³"],"V = ⅓ × π × 9 × 7 = 21π",'expr',Rational(1,3)*pi*9*7)
Q(6,'B',"Make C the subject of F = 9C/5 + 32.","C=5(F−32)/9",["5(F-32)/9","(5F-160)/9"],"F − 32 = 9C/5; 5(F − 32) = 9C; C = 5(F − 32)/9",'expr',solve(F-Rational(9,5)*C-32,C)[0])
Q(6,'C',"Hiring a hall costs C = 200 + 15n dollars for n guests. How many guests were there if the cost was $725?","35",["n=35","35 guests"],"200 + 15n = 725; 15n = 525; n = 35",'num',solve(200+15*n-725)[0])
Q(6,'C',"Make r the subject of I = Prt.","r=I/(Pt)",["I/(Pt)","I/Pt"],"Divide both sides by Pt: r = I/(Pt)",'expr',solve(I-P*r*t,r)[0])
Q(6,'D',"Make x the subject of y = (x + 3)/(x − 2).","x=(2y+3)/(y−1)",["(2y+3)/(y-1)"],"y(x − 2) = x + 3; xy − 2y = x + 3; xy − x = 2y + 3; x(y − 1) = 2y + 3; x = (2y + 3)/(y − 1)",'expr',solve(y-(x+3)/(x-2),x)[0])
Q(6,'D',"Using A = P(1 + r)ⁿ, find A when P = 1000, r = 0.1 and n = 2.","1210",["$1210","$1,210"],"A = 1000 × 1.1² = 1000 × 1.21 = 1210",'num',1000*Rational(11,10)**2)

# ---------------- CH7 Congruence & special quadrilaterals (A+3 B+5 C+3 D+2)
Q(7,'A',"Which congruence test shows these two triangles are congruent: all three pairs of matching sides are equal?","SSS",["sss"],"Side-Side-Side",'text',"SSS")
Q(7,'A',"In a parallelogram, one angle is 125°. Find an adjacent angle.","55°",["55"],"Adjacent angles in a parallelogram are supplementary: 180° − 125° = 55°",'num',180-125)
Q(7,'A',"How many lines of symmetry does a rhombus that is not a square have?","2",["two"],"The two diagonals are its lines of symmetry",'num',2)
Q(7,'B',"In parallelogram PQRS, ∠P = 3x° and ∠Q = (x + 20)°. Find x.","40",["x=40"],"Adjacent angles are supplementary: 3x + x + 20 = 180; 4x = 160; x = 40",'num',solve(3*x+x+20-180)[0])
Q(7,'B',"A rhombus has side 13 cm and one diagonal 24 cm. Find the other diagonal.","10",["10 cm"],"Diagonals bisect at right angles: half-diagonals 12 and √(169 − 144) = 5, so the other diagonal is 10 cm",'num',2*sqrt(13**2-12**2))
Q(7,'B',"The diagonals of rectangle ABCD meet at M. If AC = 18 cm, find BM.","9",["9 cm"],"Diagonals of a rectangle are equal and bisect each other: BM = 18 ÷ 2 = 9 cm",'num',Rational(18,2))
Q(7,'B',"In △ABC and △DEF: ∠A = ∠D, ∠B = ∠E and BC = EF. State the congruence test.","AAS",["aas"],"Two angles and a matching side: AAS",'text',"AAS")
Q(7,'B',"The diagonals of a parallelogram are 14 cm and 20 cm long. How far is the intersection point from each end of the longer diagonal?","10",["10 cm"],"The diagonals of a parallelogram bisect each other: 20 ÷ 2 = 10 cm",'num',Rational(20,2))
Q(7,'C',"ABCD is a rectangle with AB = 15 cm and BC = 8 cm. Find the length of diagonal AC.","17",["17 cm"],"∠B = 90°: AC² = 225 + 64 = 289; AC = 17 cm",'num',sqrt(15**2+8**2))
Q(7,'C',"ABCD is a parallelogram. Prove that its opposite angles are equal, that is ∠B = ∠D and ∠A = ∠C (outline the proof).","proved",[],"Draw diagonal AC. AB ∥ DC, so ∠BAC = ∠DCA (alternate angles). AD ∥ BC, so ∠DAC = ∠BCA (alternate angles). AC is common, so △ABC ≅ △CDA (AAS). Hence ∠B = ∠D. Using diagonal BD in the same way gives ∠A = ∠C.",'proof',proof=True)
Q(7,'C',"A rhombus has diagonals 10 cm and 24 cm. Find its side length.","13",["13 cm"],"Half-diagonals 5 and 12 meet at right angles: side = √(25 + 144) = 13 cm",'num',sqrt(5**2+12**2))
Q(7,'D',"The diagonals of rhombus ABCD meet at M. Prove that the diagonals are perpendicular (outline the proof).","proved",[],"Let the diagonals of rhombus ABCD meet at M. AB = AD (all sides of a rhombus are equal), BM = DM (the diagonals of a parallelogram bisect each other) and AM is common, so △ABM ≅ △ADM (SSS). Hence ∠AMB = ∠AMD. These angles add to 180°, so each is 90°.",'proof',proof=True)
Q(7,'D',"In parallelogram ABCD, ∠DAB is twice ∠ABC. Find ∠ABC.","60°",["60"],"∠DAB + ∠ABC = 180° (co-interior): 2θ + θ = 180°; θ = 60°",'num',solve(2*x+x-180)[0])

# ---------------- CH8 Index laws (A+2 B+4 C+2 D+2)
Q(8,'A',"Evaluate 5⁻² as a fraction.","1/25",["0.04"],"5⁻² = 1/5² = 1/25",'num',Integer(5)**-2)
Q(8,'A',"Simplify (a²)⁵ × a.","a¹¹",["a^11"],"a¹⁰ × a¹ = a¹¹",'expr',(a**2)**5*a)
Q(8,'B',"Simplify (4x³y)².","16x⁶y²",["16x^6y^2"],"4² × x⁶ × y² = 16x⁶y²",'expr',(4*x**3*y)**2)
Q(8,'B',"Simplify 12a⁷b³ ÷ 4a²b³.","3a⁵",["3a^5"],"12 ÷ 4 = 3; a⁷⁻² = a⁵; b³⁻³ = b⁰ = 1",'expr',12*a**7*b**3/(4*a**2*b**3))
Q(8,'B',"Evaluate 3⁴ ÷ 3⁶ as a fraction.","1/9",["3^-2"],"3⁴⁻⁶ = 3⁻² = 1/9",'num',Integer(3)**4/Integer(3)**6)
Q(8,'B',"Simplify (5x⁰)².","25",["25"],"x⁰ = 1, so (5)² = 25",'num',(5*x**0)**2)
Q(8,'C',"Write (2/3)⁻² as a fraction.","9/4",["2.25"],"(2/3)⁻² = (3/2)² = 9/4",'num',Rational(2,3)**-2)
Q(8,'C',"Find n if 3ⁿ = 81 × 3.","5",["n=5"],"81 × 3 = 3⁴ × 3¹ = 3⁵, so n = 5",'num',solve(3**n-81*3,n)[0])
Q(8,'D',"Simplify (x²y⁻¹)³ ÷ (xy²)⁻¹, with positive indices.","x⁷/y",["x^7/y"],"x⁶y⁻³ × xy² = x⁷y⁻¹ = x⁷/y",'expr',(x**2/y)**3/(x*y**2)**-1)
Q(8,'D',"Solve 4ˣ = 32.","5/2",["2.5","x=5/2","x=2.5"],"2²ˣ = 2⁵, so 2x = 5 and x = 5/2",'num',solve(4**x-32,x)[0])

# ---------------- CH9 Similarity (A+3 B+6 C+3 D+2)
Q(9,'A',"A 6 cm line is enlarged by scale factor 2.5. How long is the image?","15",["15 cm"],"6 × 2.5 = 15 cm",'num',6*Rational(5,2))
Q(9,'A',"A map has scale 1 : 50 000. A road is 6 cm long on the map. How long is it in km?","3",["3 km"],"6 × 50 000 = 300 000 cm = 3 km",'num',Rational(6*50000,100000))
Q(9,'A',"Two similar solids have side scale factor 2. What is the ratio of their volumes (large : small)?","8:1",["8","8 : 1"],"Volume ratio = k³ = 2³ = 8",'text',"8:1")
Q(9,'B',"△ABC ~ △DEF with AB = 6, DE = 9 and BC = 8. Find EF.","12",["EF=12"],"k = 9/6 = 1.5; EF = 8 × 1.5 = 12",'num',8*Rational(9,6))
Q(9,'B',"△PQR ~ △XYZ with PQ = 10, XY = 4 and QR = 15. Find YZ.","6",["YZ=6"],"k = 4/10 = 0.4; YZ = 15 × 0.4 = 6",'num',15*Rational(4,10))
Q(9,'B',"Two similar rectangles have areas 9 cm² and 36 cm². What is the scale factor of their sides (small to large)?","2",["k=2","1:2"],"Area ratio 36/9 = 4 = k², so k = 2",'num',sqrt(Rational(36,9)))
Q(9,'B',"Two similar figures have scale factor 3/2. The smaller has perimeter 20 cm. Find the perimeter of the larger.","30",["30 cm"],"Perimeters scale by k: 20 × 3/2 = 30 cm",'num',20*Rational(3,2))
Q(9,'B',"In the diagram, D is on AB and E is on AC of △ABC, with DE ∥ BC. AD = 3, DB = 6 and DE = 5. Find BC.","15",["BC=15"],"△ADE ~ △ABC with k = AB/AD = 9/3 = 3; BC = 5 × 3 = 15",'num',5*Rational(3+6,3))
Q(9,'B',"Two similar triangles have areas 20 cm² and 45 cm². A side of the smaller is 4 cm. Find the matching side of the larger.","6",["6 cm"],"k² = 45/20 = 9/4, so k = 3/2; side = 4 × 3/2 = 6 cm",'num',4*sqrt(Rational(45,20)))
Q(9,'C',"A 10 cm × 15 cm photo is enlarged so that the shorter side becomes 25 cm. Find the new longer side.","37.5",["37.5 cm"],"k = 25/10 = 2.5; 15 × 2.5 = 37.5 cm",'num',15*Rational(25,10))
Q(9,'C',"A ramp rises 1.2 m over a horizontal run of 4 m. A similar smaller ramp has a run of 2.5 m. How high does it rise?","0.75",["0.75 m"],"k = 2.5/4; rise = 1.2 × 2.5/4 = 0.75 m",'num',Rational(12,10)*Rational(25,10)/4)
Q(9,'C',"A pool is drawn at scale 1 : 250. On the plan it is 10 cm long. How long is the real pool in metres?","25",["25 m"],"10 × 250 = 2500 cm = 25 m",'num',Rational(10*250,100))
Q(9,'D',"Two similar jugs have heights 8 cm and 12 cm. The smaller holds 1.6 L. How much does the larger hold?","5.4",["5.4 L"],"k = 12/8 = 1.5; volume × k³ = 1.6 × 3.375 = 5.4 L",'num',Rational(16,10)*Rational(12,8)**3)
Q(9,'D',"In the diagram, D is on AB and E is on AC of △ABC, with DE ∥ BC. AD = 4 and AB = 10. The area of the shaded △ADE is 8 cm². Find the area of △ABC.","50",["50 cm²"],"k = 10/4 = 2.5; area × k² = 8 × 6.25 = 50 cm²",'num',8*Rational(10,4)**2)

# ---------------- CH11 Coordinate geometry (A+3 B+5 C+3 D+2)
Q(11,'A',"Find the gradient of the line through (1,2) and (4,11).","3",["m=3"],"m = (11 − 2)/(4 − 1) = 9/3 = 3",'num',Rational(11-2,4-1))
Q(11,'A',"Find the midpoint of (−2,5) and (6,−1).","(2,2)",["2,2"],"M = ((−2+6)/2, (5−1)/2) = (2,2)",'text',f"({Rational(-2+6,2)},{Rational(5-1,2)})")
Q(11,'A',"Find the distance between (1,1) and (7,9).","10",["10 units"],"d = √(6² + 8²) = √100 = 10",'num',sqrt(6**2+8**2))
Q(11,'B',"Find the equation of the line with gradient 4 and y-intercept −3.","y=4x−3",["y = 4x - 3"],"y = mx + b with m = 4, b = −3",'expr',4*x-3)
Q(11,'B',"Find the gradient of the line 3x + 2y = 12.","−3/2",["-1.5","m=-3/2"],"2y = −3x + 12; y = −3x/2 + 6, so m = −3/2",'num',solve(3*x+2*y-12,y)[0].coeff(x))
Q(11,'B',"Find the x-intercept of y = 2x − 8.","4",["x=4","(4,0)"],"Set y = 0: 2x = 8; x = 4",'num',solve(2*x-8)[0])
Q(11,'B',"Are the lines y = 3x + 1 and y = 3x − 5 parallel? (yes/no)","yes",["parallel"],"Both have gradient 3, so yes",'text',"yes")
Q(11,'B',"Find the distance between (−3,2) and (2,−10).","13",["13 units"],"d = √(5² + 12²) = √169 = 13",'num',sqrt((2+3)**2+(-10-2)**2))
Q(11,'C',"The line through (2,k) and (5,11) has gradient 3. Find k.","2",["k=2"],"(11 − k)/(5 − 2) = 3; 11 − k = 9; k = 2",'num',solve((11-k)/3-3,k)[0])
Q(11,'C',"Find the equation of the line through (0,4) that is parallel to y = −2x + 7.","y=−2x+4",["y = -2x + 4"],"Parallel, so m = −2; it passes through (0,4), so b = 4",'expr',-2*x+4)
Q(11,'C',"A(−1,3) and B(5,7) are the ends of a diameter of a circle. Find the centre.","(2,5)",["2,5"],"Centre = midpoint = ((−1+5)/2, (3+7)/2) = (2,5)",'text',f"({Rational(-1+5,2)},{Rational(3+7,2)})")
Q(11,'D',"Find the point where the lines y = 3x − 2 and y = −x + 6 meet.","(2,4)",["2,4","x=2, y=4"],"3x − 2 = −x + 6; 4x = 8; x = 2; y = 4",'text',"({x},{y})".format(**{str(kk):vv for kk,vv in solve([y-3*x+2,y+x-6]).items()}))
Q(11,'D',"Find the perimeter of the triangle with vertices A(0,0), B(8,0) and C(0,6).","24",["24 units"],"AB = 8, AC = 6, BC = √(64 + 36) = 10; perimeter = 24",'num',8+6+sqrt(8**2+6**2))

# ---------------- CH12 Probability (A+3 B+5 C+3 D+2)
Q(12,'A',"A spinner has 8 equal sectors numbered 1 to 8. Find P(a multiple of 3).","1/4",["2/8","0.25"],"Multiples of 3: {3, 6}; P = 2/8 = 1/4",'num',Rational(len([i for i in range(1,9) if i%3==0]),8))
Q(12,'A',"A letter is chosen at random from the word MATHS. Find P(a vowel).","1/5",["0.2"],"One vowel (A) out of 5 letters",'num',Rational(sum(ch in 'AEIOU' for ch in 'MATHS'),5))
Q(12,'A',"P(win) = 3/7. Find P(not win).","4/7",["4/7"],"1 − 3/7 = 4/7",'num',1-Rational(3,7))
Q(12,'B',"Two coins are tossed. Find P(exactly one head).","1/2",["2/4","0.5"],"HT and TH: 2 out of 4",'num',Rational(sum(1 for i in 'HT' for j in 'HT' if (i+j).count('H')==1),4))
Q(12,'B',"A die is rolled twice. Find P(the total is 9).","1/9",["4/36"],"(3,6), (4,5), (5,4), (6,3): 4 out of 36",'num',Rational(sum(1 for i in range(1,7) for j in range(1,7) if i+j==9),36))
Q(12,'B',"A bag has 3 red and 7 white balls. Two are drawn with replacement. Find P(both red).","9/100",["0.09"],"3/10 × 3/10 = 9/100",'num',Rational(3,10)**2)
Q(12,'B',"A card is drawn from a standard deck of 52. Find P(a red king).","1/26",["2/52"],"There are 2 red kings: 2/52 = 1/26",'num',Rational(2,52))
Q(12,'B',"A and B are mutually exclusive, with P(A) = 0.15 and P(B) = 0.73. Find P(A or B).","0.88",["22/25"],"Mutually exclusive, so add: 0.15 + 0.73 = 0.88",'num',Rational(15,100)+Rational(73,100))
Q(12,'C',"In a class of 30, 16 play soccer, 10 play tennis and 4 play both. A student is chosen at random. Find P(plays neither).","4/15",["8/30"],"Soccer or tennis: 16 + 10 − 4 = 22; neither: 8; P = 8/30 = 4/15",'num',Rational(30-(16+10-4),30))
Q(12,'C',"A box has 5 good and 2 faulty bulbs. Two are taken without replacement. Find P(both good).","10/21",["20/42"],"5/7 × 4/6 = 20/42 = 10/21",'num',Rational(5,7)*Rational(4,6))
Q(12,'C',"A die is rolled and a coin is tossed. Find P(a 6 and a head).","1/12",["1/12"],"1/6 × 1/2 = 1/12",'num',Rational(1,6)*Rational(1,2))
Q(12,'D',"A bag has 4 red and 3 blue marbles. Three are drawn without replacement. Find P(all three are red).","4/35",["24/210"],"4/7 × 3/6 × 2/5 = 24/210 = 4/35",'num',Rational(4,7)*Rational(3,6)*Rational(2,5))
Q(12,'D',"P(A) = 0.5, P(B) = 0.48 and P(A∪B) = 0.7. Find P(A∩B).","0.28",["7/25"],"P(A∩B) = P(A) + P(B) − P(A∪B) = 0.5 + 0.48 − 0.7 = 0.28",'num',Rational(5,10)+Rational(48,100)-Rational(7,10))

# ---------------- CH13 Trigonometry (A+4 B+4 C+3 D+2)
Q(13,'A',"Find cos 60° as an exact value.","1/2",["0.5"],"cos 60° = 1/2",'num',cos(D(60)))
Q(13,'A',"In a right-angled triangle, an angle is 40° and the hypotenuse is 12 cm. Find the side adjacent to the 40° angle (2 d.p.).","9.19",["9.19 cm"],"Adj = 12 cos 40° ≈ 9.19 cm",'round',12*cos(D(40)))
Q(13,'A',"In a right-angled triangle, an angle is 35° and the adjacent side is 8 cm. Find the opposite side (2 d.p.).","5.60",["5.6","5.60 cm"],"Opp = 8 tan 35° ≈ 5.60 cm",'round',8*tan(D(35)))
Q(13,'A',"Find sin 45° as an exact value.","√2/2",["1/√2","0.707"],"sin 45° = 1/√2 = √2/2",'expr',sin(D(45)))
Q(13,'B',"Find θ to the nearest degree if tan θ = 1.5.","56°",["56"],"θ = tan⁻¹(1.5) ≈ 56.3° ≈ 56°",'round',atan(Rational(3,2))*180/pi,dp=0)
Q(13,'B',"A kite string 40 m long makes an angle of 52° with the ground. How high is the kite (1 d.p.)?","31.5",["31.5 m"],"h = 40 sin 52° ≈ 31.5 m",'round',40*sin(D(52)))
Q(13,'B',"From 30 m away on level ground, the angle of elevation to the top of a tree is 38°. How tall is the tree (1 d.p.)?","23.4",["23.4 m"],"h = 30 tan 38° ≈ 23.4 m",'round',30*tan(D(38)))
Q(13,'B',"A right-angled triangle has adjacent side 7 and hypotenuse 10. Find the angle θ (1 d.p.).","45.6°",["45.6"],"cos θ = 0.7; θ = cos⁻¹(0.7) ≈ 45.6°",'round',acos(Rational(7,10))*180/pi)
Q(13,'C',"A boat is 200 m from the foot of a 60 m cliff. Find the angle of depression from the top of the cliff to the boat (1 d.p.).","16.7°",["16.7"],"tan θ = 60/200 = 0.3; θ ≈ 16.7°",'round',atan(Rational(60,200))*180/pi)
Q(13,'C',"A road rises at 8° to the horizontal. How far do you climb vertically after travelling 500 m along the road (1 d.p.)?","69.6",["69.6 m"],"Rise = 500 sin 8° ≈ 69.6 m",'round',500*sin(D(8)))
Q(13,'C',"A plane takes off at 15° to the ground and flies 3 km in a straight line. How far has it travelled horizontally, in km (2 d.p.)?","2.90",["2.9","2.90 km"],"Horizontal = 3 cos 15° ≈ 2.90 km",'round',3*cos(D(15)))
Q(13,'D',"Use the sine rule a/sin A = b/sin B: in △ABC, A = 40°, B = 65° and a = 10. Find b (1 d.p.).","14.1",["14.1"],"b = 10 sin 65°/sin 40° ≈ 14.1",'round',10*sin(D(65))/sin(D(40)))
Q(13,'D',"From point P on level ground, the angle of elevation to the top of a tower is 28°. From a point 50 m closer it is 42°. Find the height of the tower (1 d.p.).","64.9",["64.9 m"],"If d is the closer distance: h = d tan 42° = (d + 50) tan 28°. So h = 50/(1/tan 28° − 1/tan 42°) ≈ 64.9 m",'round',50/(1/tan(D(28))-1/tan(D(42))))

# ---------------- CH14 Simultaneous equations (A+4 B+6 C+2 D+2)
def pairs(eqs, vs): return solve(eqs, vs, dict=True)[0]
Q(14,'A',"Solve: x + y = 10 and y = x + 4.","x=3, y=7",["(3,7)"],"x + (x + 4) = 10; 2x = 6; x = 3; y = 7",'pairs',pairs([x+y-10,y-x-4],[x,y]))
Q(14,'A',"Solve: y = 2x and 3x + y = 15.","x=3, y=6",["(3,6)"],"3x + 2x = 15; x = 3; y = 6",'pairs',pairs([y-2*x,3*x+y-15],[x,y]))
Q(14,'A',"Solve: x − y = 1 and x + y = 9.","x=5, y=4",["(5,4)"],"Add: 2x = 10; x = 5; y = 4",'pairs',pairs([x-y-1,x+y-9],[x,y]))
Q(14,'A',"Solve: y = 4 and 2x + 3y = 20.","x=4, y=4",["(4,4)"],"2x + 12 = 20; x = 4",'pairs',pairs([y-4,2*x+3*y-20],[x,y]))
Q(14,'B',"Solve: 2x + y = 9 and x − y = 3.","x=4, y=1",["(4,1)"],"Add: 3x = 12; x = 4; y = 1",'pairs',pairs([2*x+y-9,x-y-3],[x,y]))
Q(14,'B',"Solve: 3x + 4y = 24 and x = 2y − 2.","x=4, y=3",["(4,3)"],"3(2y − 2) + 4y = 24; 10y = 30; y = 3; x = 4",'pairs',pairs([3*x+4*y-24,x-2*y+2],[x,y]))
Q(14,'B',"Solve: 5x − 2y = 4 and 3x + 2y = 12.","x=2, y=3",["(2,3)"],"Add: 8x = 16; x = 2; 3(2) + 2y = 12; y = 3",'pairs',pairs([5*x-2*y-4,3*x+2*y-12],[x,y]))
Q(14,'B',"Solve: 4x + 3y = 26 and 2x − y = 8.","x=5, y=2",["(5,2)"],"y = 2x − 8; 4x + 3(2x − 8) = 26; 10x = 50; x = 5; y = 2",'pairs',pairs([4*x+3*y-26,2*x-y-8],[x,y]))
Q(14,'B',"Solve: y = 3x − 1 and y = x + 5.","x=3, y=8",["(3,8)"],"3x − 1 = x + 5; 2x = 6; x = 3; y = 8",'pairs',pairs([y-3*x+1,y-x-5],[x,y]))
Q(14,'B',"Solve: 2x + 5y = 1 and 3x − 2y = 11.","x=3, y=−1",["(3,-1)","x=3, y=-1"],"×2 and ×5: 4x + 10y = 2 and 15x − 10y = 55; add: 19x = 57; x = 3; y = −1",'pairs',pairs([2*x+5*y-1,3*x-2*y-11],[x,y]))
Q(14,'C',"A café sells coffees for $4 and muffins for $3. 30 items were sold for $105. How many coffees were sold?","15",["15 coffees"],"c + m = 30 and 4c + 3m = 105; 4c + 3(30 − c) = 105; c = 15",'num',solve([c+m-30,4*c+3*m-105],[c,m])[c])
Q(14,'C',"Twice a first number plus a second number is 23. The first number minus the second is 4. Find the first and second numbers.","9 and 5",["9,5","9, 5"],"2a + b = 23 and a − b = 4; add: 3a = 27; a = 9; b = 5",'list',[solve([2*a+b-23,a-b-4],[a,b])[a],solve([2*a+b-23,a-b-4],[a,b])[b]])
Q(14,'D',"The line y = mx + c passes through (1,5) and (3,11). Find m and c.","m=3, c=2",["m = 3, c = 2"],"5 = m + c and 11 = 3m + c; subtract: 2m = 6; m = 3; c = 2",'pairs',pairs([m+c-5,3*m+c-11],[m,c]))
Q(14,'D',"Solve: x/2 + y/3 = 4 and x − y = 3.","x=6, y=3",["(6,3)"],"×6: 3x + 2y = 24; x = y + 3; 3(y + 3) + 2y = 24; y = 3; x = 6",'pairs',pairs([x/2+y/3-4,x-y-3],[x,y]))

# ---------------- CH15 Further factorisation (A+3 B+5 C+3 D+2)
Q(15,'A',"Factorise 3x² + 7x + 2.","(3x+1)(x+2)",["(x+2)(3x+1)"],"ac = 6; p = 1, q = 6: 3x² + x + 6x + 2 = x(3x+1) + 2(3x+1)",'factor',3*x**2+7*x+2)
Q(15,'A',"Factorise 9x² − 25.","(3x+5)(3x−5)",["(3x-5)(3x+5)"],"(3x)² − 5² = (3x+5)(3x−5)",'factor',9*x**2-25)
Q(15,'A',"Factorise x² − 12x + 36.","(x−6)²",["(x-6)^2"],"Perfect square: (x − 6)²",'factor',x**2-12*x+36)
Q(15,'B',"Factorise 2x² − 7x + 3.","(2x−1)(x−3)",["(x-3)(2x-1)"],"ac = 6; p = −1, q = −6: 2x² − x − 6x + 3 = x(2x−1) − 3(2x−1)",'factor',2*x**2-7*x+3)
Q(15,'B',"Factorise 4x² + 4x − 3.","(2x+3)(2x−1)",["(2x-1)(2x+3)"],"ac = −12; p = 6, q = −2: 4x² + 6x − 2x − 3 = 2x(2x+3) − (2x+3)",'factor',4*x**2+4*x-3)
Q(15,'B',"Factorise 10x² − x − 3.","(5x−3)(2x+1)",["(2x+1)(5x-3)"],"ac = −30; p = 5, q = −6: 10x² + 5x − 6x − 3 = 5x(2x+1) − 3(2x+1)",'factor',10*x**2-x-3)
Q(15,'B',"Factorise xy + 2y + 3x + 6.","(x+2)(y+3)",["(y+3)(x+2)"],"y(x+2) + 3(x+2) = (x+2)(y+3)",'factor',x*y+2*y+3*x+6)
Q(15,'B',"Factorise 9x² + 30x + 25.","(3x+5)²",["(3x+5)^2"],"(3x)² + 2(3x)(5) + 5² = (3x+5)²",'factor',9*x**2+30*x+25)
Q(15,'C',"Factorise fully: 12x² − 27.","3(2x+3)(2x−3)",["3(2x-3)(2x+3)"],"3(4x² − 9) = 3(2x+3)(2x−3)",'factor',12*x**2-27)
Q(15,'C',"Factorise fully: 6x² + 15x − 9.","3(2x−1)(x+3)",["3(x+3)(2x-1)"],"3(2x² + 5x − 3) = 3(2x−1)(x+3)",'factor',6*x**2+15*x-9)
Q(15,'C',"Factorise x² − 2xy − 15y².","(x−5y)(x+3y)",["(x+3y)(x-5y)"],"Numbers multiplying to −15 and adding to −2: −5 and 3",'factor',x**2-2*x*y-15*y**2)
Q(15,'D',"Factorise 4x⁴ − 1 as far as possible over the integers.","(2x²+1)(2x²−1)",["(2x^2+1)(2x^2-1)"],"(2x²)² − 1² = (2x² + 1)(2x² − 1); neither factor splits further over the integers",'factor',4*x**4-1)
Q(15,'D',"Factorise 3x² + 2xy − 8y².","(3x−4y)(x+2y)",["(x+2y)(3x-4y)"],"ac = −24; p = 6, q = −4: 3x² + 6xy − 4xy − 8y² = 3x(x+2y) − 4y(x+2y)",'factor',3*x**2+2*x*y-8*y**2)

# ---------------- CH16 Measurement (A+3 B+5 C+3 D+2)
Q(16,'A',"Find the area of a circle with radius 5 cm (in terms of π).","25π",["25π cm²"],"A = π × 5² = 25π cm²",'expr',pi*5**2)
Q(16,'A',"Find the area of a parallelogram with base 9 cm and height 4 cm.","36",["36 cm²"],"A = bh = 9 × 4 = 36 cm²",'num',9*4)
Q(16,'A',"Convert 2.5 hours to minutes.","150",["150 min","150 minutes"],"2.5 × 60 = 150 minutes",'num',Rational(5,2)*60)
Q(16,'B',"A triangular prism has a triangular face with base 6 cm and height 4 cm, and the prism is 10 cm long. Find its volume.","120",["120 cm³"],"V = Ah = (½ × 6 × 4) × 10 = 120 cm³",'num',Rational(1,2)*6*4*10,fig={"t":"solid","kind":"triprism","need":"H","b":{"l":"6 cm","v":6},"h":{"l":"4 cm","v":4},"len":{"l":"10 cm","v":10}})
Q(16,'B',"Find the total surface area of a rectangular prism 6 cm × 4 cm × 3 cm.","108",["108 cm²"],"SA = 2(6×4 + 6×3 + 4×3) = 2(24 + 18 + 12) = 108 cm²",'num',2*(6*4+6*3+4*3),fig={"t":"solid","kind":"box","need":"H","w":{"l":"6 cm","v":6},"d":{"l":"4 cm","v":4},"h":{"l":"3 cm","v":3}})
Q(16,'B',"Find the volume of a sphere with radius 6 cm (in terms of π).","288π",["288π cm³"],"V = 4/3 × π × 6³ = 288π cm³",'expr',Rational(4,3)*pi*6**3)
Q(16,'B',"Find the curved surface area of a cylinder with radius 4 cm and height 10 cm (in terms of π).","80π",["80π cm²"],"Curved SA = 2πrh = 2π × 4 × 10 = 80π cm²",'expr',2*pi*4*10,fig={"t":"solid","kind":"cyl","need":"H","r":{"l":"4 cm","v":4},"h":{"l":"10 cm","v":10},"shade":"curved"})
Q(16,'B',"A trip starts at 9:45 am and ends at 2:20 pm. How long is it in minutes?","275",["275 min","4 h 35 min"],"9:45 am to 2:20 pm is 4 h 35 min = 275 minutes",'num',(14*60+20)-(9*60+45))
Q(16,'C',"A cylindrical tank has radius 1 m and height 2 m. How many litres does it hold? (1 m³ = 1000 L; use π ≈ 3.14.)","6280",["6280 L","6,280"],"V = 3.14 × 1² × 2 = 6.28 m³ = 6280 L",'num',Rational(314,100)*1*2*1000,fig={"t":"solid","kind":"cyl","need":"H","r":{"l":"1 m","v":1},"h":{"l":"2 m","v":2}})
Q(16,'C',"A 20 m × 12 m lawn has a circular garden bed of radius 3 m cut out of it. Find the remaining lawn area (1 d.p.; use π ≈ 3.14).","211.7",["211.7 m²"],"240 − 3.14 × 9 = 240 − 28.26 = 211.74 ≈ 211.7 m²",'round',20*12-Rational(314,100)*9,fig={"t":"comp","kind":"hole","need":"H","w":{"l":"20 m","v":20},"h":{"l":"12 m","v":12},"r":{"l":"3 m","v":3}})
Q(16,'C',"A cone has radius 5 cm and perpendicular height 12 cm. Find its slant height.","13",["13 cm"],"l² = 5² + 12² = 169; l = 13 cm",'num',sqrt(5**2+12**2),fig={"t":"solid","kind":"cone","need":"H","r":{"l":"5 cm","v":5},"h":{"l":"12 cm","v":12},"s":{"l":"s"}})
Q(16,'D',"A cylinder has volume 72π cm³ and height 8 cm. Find its radius.","3",["3 cm","r=3"],"πr² × 8 = 72π; r² = 9; r = 3 cm",'num',[s_ for s_ in solve(pi*r**2*8-72*pi,r) if s_>0][0],fig={"t":"solid","kind":"cyl","need":"H","r":{"l":"r"},"h":{"l":"8 cm","v":8},"note":"V = 72π cm³"})
Q(16,'D',"A hemisphere of radius 6 cm sits on top of a cylinder of radius 6 cm and height 10 cm. Find the total volume (in terms of π).","504π",["504π cm³"],"Hemisphere ⅔π(6³) = 144π; cylinder π(6²)(10) = 360π; total 504π cm³",'expr',Rational(2,3)*pi*6**3+pi*6**2*10,fig={"t":"solid","kind":"hemicyl","need":"H","r":{"l":"6 cm","v":6},"h":{"l":"10 cm","v":10}})

# ---------------- CH17 Quadratic equations (A+3 B+5 C+2 D+2)
Q(17,'A',"Solve x² − 36 = 0.","x=6 or x=−6",["±6","x=±6"],"(x + 6)(x − 6) = 0",'set',set(solve(x**2-36)))
Q(17,'A',"Solve x² − 8x + 15 = 0.","x=3 or x=5",["3 or 5"],"(x − 3)(x − 5) = 0",'set',set(solve(x**2-8*x+15)))
Q(17,'A',"Solve (x − 2)(x + 7) = 0.","x=2 or x=−7",["2 or -7"],"Null factor law: x − 2 = 0 or x + 7 = 0",'set',set(solve((x-2)*(x+7))))
Q(17,'B',"Solve x² + x − 12 = 0.","x=3 or x=−4",["3 or -4"],"(x + 4)(x − 3) = 0",'set',set(solve(x**2+x-12)))
Q(17,'B',"Solve 3x² + 12x = 0.","x=0 or x=−4",["0 or -4"],"3x(x + 4) = 0",'set',set(solve(3*x**2+12*x)))
Q(17,'B',"Solve 2x² + 5x − 3 = 0.","x=1/2 or x=−3",["0.5 or -3","x=0.5 or x=-3"],"(2x − 1)(x + 3) = 0",'set',set(solve(2*x**2+5*x-3)))
Q(17,'B',"Solve x² = 4x + 21.","x=7 or x=−3",["7 or -3"],"x² − 4x − 21 = 0; (x − 7)(x + 3) = 0",'set',set(solve(x**2-4*x-21)))
Q(17,'B',"Solve x² + 2x − 4 = 0, giving exact answers.","x=−1±√5",["-1+√5 or -1-√5"],"x = (−2 ± √(4 + 16))/2 = (−2 ± 2√5)/2 = −1 ± √5",'set',set(solve(x**2+2*x-4)))
Q(17,'C',"The product of two consecutive positive integers is 132. Find them.","11 and 12",["11,12"],"n(n + 1) = 132; n² + n − 132 = 0; (n + 12)(n − 11) = 0; n = 11",'list',[11,12],unordered=True,check=[nn for s_ in solve(n*(n+1)-132) if s_>0 for nn in (s_, s_+1)])
Q(17,'C',"A ball's height is h = 20t − 5t² metres after t seconds. When does it hit the ground again (t > 0)?","4",["t=4","4 s"],"20t − 5t² = 0; 5t(4 − t) = 0; t = 4 s",'num',[s_ for s_ in solve(20*t-5*t**2) if s_>0][0])
Q(17,'D',"For what value of k does x² − 6x + k = 0 have exactly one solution?","9",["k=9"],"Δ = 36 − 4k = 0; k = 9",'num',solve(36-4*k,k)[0])
Q(17,'D',"A rectangle's length is 3 m more than its width, and its diagonal is 15 m. Find the width.","9",["9 m","w=9"],"w² + (w + 3)² = 225; 2w² + 6w − 216 = 0; w² + 3w − 108 = 0; (w + 12)(w − 9) = 0; w = 9 m",'num',[s_ for s_ in solve(w**2+(w+3)**2-225) if s_>0][0])

# ---------------- CH18 Rates & direct proportion (A+4 B+5 C+2 D+2)
Q(18,'A',"A cyclist rides 45 km in 1.5 hours. Find the average speed in km/h.","30",["30 km/h"],"45 ÷ 1.5 = 30 km/h",'num',45/Rational(3,2))
Q(18,'A',"Convert 20 m/s to km/h.","72",["72 km/h"],"20 × 3600 ÷ 1000 = 72 km/h",'num',Rational(20*3600,1000))
Q(18,'A',"Apples cost $3.60 per kg. How much do 2.5 kg cost?","9",["$9","$9.00"],"3.60 × 2.5 = $9.00",'num',Rational(36,10)*Rational(5,2))
Q(18,'A',"A heart beats 72 times per minute. How many beats is that in 5 minutes?","360",["360 beats"],"72 × 5 = 360",'num',72*5)
Q(18,'B',"y ∝ x; y = 12 when x = 3. Find y when x = 7.","28",["y=28"],"k = 12/3 = 4; y = 4 × 7 = 28",'num',Rational(12,3)*7)
Q(18,'B',"y ∝ 1/x; y = 9 when x = 2. Find y when x = 6.","3",["y=3"],"k = 9 × 2 = 18; y = 18/6 = 3",'num',Rational(9*2,6))
Q(18,'B',"A car uses 7.5 L of fuel per 100 km. How much fuel does it use for 360 km?","27",["27 L"],"7.5 × 3.6 = 27 L",'num',Rational(75,10)*Rational(360,100))
Q(18,'B',"A printer prints 45 pages in 3 minutes. How many minutes does it take to print 120 pages?","8",["8 min","8 minutes"],"Rate 15 pages/min; 120 ÷ 15 = 8 minutes",'num',Rational(120,Rational(45,3)))
Q(18,'B',"Which is better value: 500 g for $4.20 or 750 g for $6.00? (Answer 500 g or 750 g.)","750 g",["750g","750"],"500 g: $0.84 per 100 g. 750 g: $0.80 per 100 g. So 750 g is better value",'text',"750 g" if Rational(600,750) < Rational(420,500) else "500 g")
Q(18,'C',"A tap fills a 120 L bath at 8 L/min. How many minutes does it take to fill?","15",["15 min","15 minutes"],"120 ÷ 8 = 15 minutes",'num',Rational(120,8))
Q(18,'C',"One pipe fills a tank in 6 hours and another fills it in 3 hours. How many hours do they take together?","2",["2 hours","2 h"],"Rates 1/6 + 1/3 = 1/2 tank per hour, so 2 hours",'num',1/(Rational(1,6)+Rational(1,3)))
Q(18,'D',"d is directly proportional to t². When t = 2, d = 20. Find d when t = 5.","125",["d=125"],"k = 20/4 = 5; d = 5 × 25 = 125",'num',Rational(20,4)*25)
Q(18,'D',"The time T for a job is inversely proportional to the number of workers n. 5 workers take 12 days. How many workers are needed to finish in 4 days?","15",["15 workers","n=15"],"k = 5 × 12 = 60; n = 60 ÷ 4 = 15",'num',Rational(5*12,4))

# ---------------- CH19 Statistics (A+3 B+5 C+3 D+3)
import statistics as st
Q(19,'A',"Find the mean of 12, 15, 9, 18, 6.","12",["mean=12"],"Sum = 60; 60 ÷ 5 = 12",'num',Rational(sum([12,15,9,18,6]),5))
Q(19,'A',"Find the median of 9, 4, 7, 12, 3, 10.","8",["median=8"],"Ordered: 3, 4, 7, 9, 10, 12; median = (7 + 9)/2 = 8",'num',Rational(str(st.median([9,4,7,12,3,10]))))
Q(19,'A',"Find the range of 23, 41, 17, 35, 29.","24",["range=24"],"41 − 17 = 24",'num',max([23,41,17,35,29])-min([23,41,17,35,29]))
Q(19,'B',"Find the mode of 3, 5, 5, 6, 8, 8, 8, 9.","8",["mode=8"],"8 appears 3 times",'num',st.mode([3,5,5,6,8,8,8,9]))
Q(19,'B',"The mean of six numbers is 14. Five of them are 10, 12, 15, 16 and 18. Find the sixth.","13",["13"],"Total = 6 × 14 = 84; 84 − 71 = 13",'num',6*14-sum([10,12,15,16,18]))
Q(19,'B',"Find the median of 3, 5, 5, 6, 11, 12, 12, 13, 14.","11",["median=11"],"9 values: the median is the 5th value, 11",'num',st.median([3,5,5,6,11,12,12,13,14]))
Q(19,'B',"Find the mean of the 10 values in the frequency table.","1.9",["19/10"],"(1×3 + 2×5 + 3×2) ÷ 10 = 19 ÷ 10 = 1.9",'num',Rational(1*3+2*5+3*2,10))
Q(19,'B',"Find the interquartile range of 2, 3, 6, 8, 10, 12, 15, 17.","9",["IQR=9"],"Lower half 2, 3, 6, 8: Q1 = 4.5. Upper half 10, 12, 15, 17: Q3 = 13.5. IQR = 13.5 − 4.5 = 9",'num',Rational(str(st.median([10,12,15,17])))-Rational(str(st.median([2,3,6,8]))))
Q(19,'C',"A student's marks on 4 tests average 72. What mark is needed on the 5th test for an average of 75?","87",["87"],"Needed total 5 × 75 = 375; current total 4 × 72 = 288; 375 − 288 = 87",'num',5*75-4*72)
Q(19,'C',"The data 3, 7, x, 12, 15 are in order and the median is 9. Find x.","9",["x=9"],"With 5 values in order, the median is the 3rd value, so x = 9",'num',9)
Q(19,'C',"Ten students have a mean height of 152 cm. A new student of height 163 cm joins. Find the new mean height.","153",["153 cm"],"(10 × 152 + 163) ÷ 11 = 1683 ÷ 11 = 153 cm",'num',Rational(10*152+163,11))
Q(19,'D',"Five whole numbers have mean 10, median 9 and mode 7. The largest is 15. List all five numbers from smallest to largest.","7, 7, 9, 12, 15",["7,7,9,12,15"],"Sum = 50. The mode 7 must appear twice below the median: 7, 7, 9, a, 15; a = 50 − 38 = 12",'list',[7,7,9,12,15],check=[7,7,9,50-(7+7+9+15),15])
Q(19,'D',"The mean of a, b and c is 8, and the mean of a, b, c, d and e is 10. Find the mean of d and e.","13",["13"],"a + b + c = 24; all five total 50; d + e = 26; mean 13",'num',Rational(5*10-3*8,2))
Q(19,'D',"Every value in a data set is doubled and then 3 is added. The original mean was 11. What is the new mean?","25",["25"],"New mean = 2 × 11 + 3 = 25",'num',2*11+3)

# ================= Review and problem-solving chapters (textbook Ch 10 covers Ch 1–9, Ch 20 covers Ch 11–19).
# New questions written in the style of those chapters (new numbers and contexts); rv = the review chapter they come from.
d = symbols('d'); SYM['d'] = d
# CH1
Q(1,'B',"Expand and simplify (x + 6)² − (x − 2)².","16x+32",["32+16x"],"(x² + 12x + 36) − (x² − 4x + 4) = 16x + 32",'expr',expand((x+6)**2-(x-2)**2),rv=10)
Q(1,'B',"(x + 5)(x + k) = x² + 2x − 15. Find k.","−3",["k=−3"],"5k = −15, so k = −3 (check: 5 + k = 2)",'num',solve([5*k+15],k)[k],rv=10)
Q(1,'C',"Rectangle A is x m wide and (x + 6) m long. Rectangle B is made by increasing A's width by 50% and its length by 25%. Write the difference between their perimeters (B − A) in simplest form.","1.5x+3",["3x/2+3","3+1.5x"],"Perimeter A = 2(2x + 6) = 4x + 12. B is 1.5x by 1.25(x + 6), so its perimeter is 2(2.75x + 7.5) = 5.5x + 15. Difference = 1.5x + 3",'expr',expand(2*(Rational(3,2)*x+Rational(5,4)*(x+6))-2*(x+x+6)),rv=10)
# CH2
Q(2,'A',"The two shorter sides of a right-angled triangle are 9 cm and 40 cm. Find the hypotenuse.","41",["41 cm"],"c² = 81 + 1600 = 1681; c = 41 cm",'num',sqrt(9**2+40**2),rv=10)
Q(2,'B',"Expand and simplify (3√2 − 1)².","19−6√2",["19-6sqrt(2)"],"(3√2)² − 2(3√2)(1) + 1 = 18 − 6√2 + 1 = 19 − 6√2",'expr',expand((3*sqrt(2)-1)**2),rv=10)
Q(2,'C',"A cylindrical jar has base radius 3 cm and height 9 cm. Find the length of the longest straight stick (dashed) that fits inside, correct to 1 decimal place.","10.8",["10.8 cm"],"The longest stick goes from one edge of the base to the opposite edge of the top: d² = 6² + 9² = 117; d = √117 ≈ 10.8 cm",'round',sqrt(6**2+9**2),rv=10,fig={"t":"solid","kind":"cyl","need":"R","r":{"l":"3 cm","v":3},"h":{"l":"9 cm","v":9},"rdir":"left","stick":{"l":"?"}},idq="A cylindrical jar has base radius 3 cm and height 9 cm. Find the length of the longest straight stick that fits inside, correct to 1 decimal place.")
Q(2,'D',"Express 4/(√7 − √3) with a rational denominator, in simplest form.","√7+√3",["sqrt(7)+sqrt(3)","√3+√7"],"Multiply by (√7 + √3)/(√7 + √3): 4(√7 + √3)/(7 − 3) = √7 + √3",'expr',radsimp(4/(sqrt(7)-sqrt(3))),rv=10)
# CH3
Q(3,'B',"What single percentage change is the same as a 20% increase followed by a 15% decrease?","2",["2%","2% increase","+2%"],"1.20 × 0.85 = 1.02, so a 2% increase",'num',(Rational(120,100)*Rational(85,100)-1)*100,rv=10)
Q(3,'B',"After a 12% discount, a lamp costs $79.20. What was the price before the discount?","90",["$90","$90.00"],"79.20 ÷ 0.88 = $90",'num',Rational(7920,100)/Rational(88,100),rv=10)
Q(3,'C',"A $30 000 car loan is charged 6% p.a. simple interest for 4 years and repaid in equal monthly instalments. Find the monthly instalment.","775",["$775","$775.00"],"Interest = 30 000 × 0.06 × 4 = $7200. Total = $37 200. 37 200 ÷ 48 = $775",'num',(30000+30000*Rational(6,100)*4)/48,rv=10)
Q(3,'D',"A worker earns $50 000 a year. Offer A: a 3% rise now and another 3% rise a year later. Offer B: a 5% rise now and no rise a year later. Which offer pays more in total over the next two years? (Answer A or B.)","B",["b","offer B"],"A: 51 500 + 53 045 = $104 545. B: 52 500 + 52 500 = $105 000. B pays more",'text',"B" if 2*50000*Rational(105,100) > 50000*Rational(103,100)*(1+Rational(103,100)) else "A",rv=10)
# CH4
Q(4,'A',"Factorise 8m²n + 12mn².","4mn(2m+3n)",["4mn(3n+2m)"],"HCF is 4mn: 4mn(2m + 3n)",'factor',8*m**2*n+12*m*n**2,rv=10)
Q(4,'B',"Factorise x² − 4x − 45.","(x−9)(x+5)",["(x+5)(x-9)"],"Two numbers with product −45 and sum −4: −9 and 5",'factor',x**2-4*x-45,rv=10)
Q(4,'B',"Factorise 25a² − 36b².","(5a−6b)(5a+6b)",["(5a+6b)(5a-6b)"],"Difference of two squares: (5a)² − (6b)²",'factor',25*a**2-36*b**2,rv=10)
Q(4,'C',"A rectangle has area (x² + 9x + 20) cm² and width (x + 4) cm. Write an expression for its perimeter.","4x+18",["18+4x"],"x² + 9x + 20 = (x + 4)(x + 5), so the length is x + 5. P = 2(x + 4) + 2(x + 5) = 4x + 18",'expr',expand(2*(x+4)+2*cancel((x**2+9*x+20)/(x+4))),rv=10)
# CH5
Q(5,'B',"Solve 3(2x − 5) = 2(x + 7) + 1.","7.5",["x=7.5","15/2","x=15/2"],"6x − 15 = 2x + 15; 4x = 30; x = 7.5",'num',solve(3*(2*x-5)-2*(x+7)-1,x)[0],rv=10)
Q(5,'B',"Solve 1 − 4x ≥ 17.","x≤−4",["x ≤ -4","x<=-4"],"−4x ≥ 16; divide by −4 and flip: x ≤ −4",'ineq',solve_univariate_inequality(1-4*x>=17,x,relational=False),rv=10)
Q(5,'C',"A father is four times as old as his son. In 6 years he will be three times as old as his son. How old is the father now?","48",["48 years"],"Son s, father 4s: 4s + 6 = 3(s + 6); s = 12; father = 48",'num',4*solve(4*x+6-3*(x+6),x)[0],rv=10)
Q(5,'D',"Two cars leave a town 30 minutes apart on the same road. The first averages 75 km/h and the second 90 km/h. How far from the town (in km) does the second car catch the first?","225",["225 km"],"After t hours for the first car: 75t = 90(t − 0.5); 15t = 45; t = 3; distance = 225 km",'num',75*solve(75*t-90*(t-Rational(1,2)),t)[0],rv=10)
# CH6
Q(6,'A',"Use s = ut + ½at² to find s when u = 3, a = 10 and t = 4.","92",["s=92"],"s = 3(4) + ½(10)(16) = 12 + 80 = 92",'num',3*4+Rational(1,2)*10*16,rv=10)
Q(6,'B',"Make n the subject of l = a + (n − 1)d.","n=(l−a)/d+1",["(l-a)/d+1","n=(l-a+d)/d"],"l − a = (n − 1)d; n − 1 = (l − a)/d; n = (l − a)/d + 1",'expr',solve(l-a-(n-1)*d,n)[0],rv=10)
Q(6,'C',"Petrol costs R dollars per litre. The cost of V litres is C = RV dollars. Find C when V = 45 and R = 1.96.","88.2",["$88.20","88.20","C=88.2"],"C = 1.96 × 45 = $88.20",'num',Rational(196,100)*45,rv=10)
Q(6,'D',"Given 1/f = 1/u + 1/v, find v when f = 6 and u = 10.","15",["v=15"],"1/v = 1/6 − 1/10 = 5/30 − 3/30 = 2/30 = 1/15, so v = 15",'num',1/(Rational(1,6)-Rational(1,10)),rv=10)
# CH7
Q(7,'A',"Two angles are supplementary and one is 38° larger than the other: call them x° and (x + 38)°. Find the smaller angle.","71",["71°"],"x + (x + 38) = 180; 2x = 142; x = 71°",'num',solve(2*x+38-180,x)[0],rv=10)
Q(7,'B',"In a parallelogram, two adjacent angles are (3x + 10)° and (2x − 5)°. Find x.","35",["x=35"],"Adjacent angles of a parallelogram are co-interior, so they add to 180°: 5x + 5 = 180; x = 35",'num',solve(3*x+10+2*x-5-180,x)[0],rv=10)
Q(7,'D',"In parallelogram ABCD, E is the midpoint of AB and F is the midpoint of CD. Prove that AECF is a parallelogram (outline the proof).","proved",[],"AB ∥ DC, so AE ∥ FC. AB = DC (opposite sides of a parallelogram), so AE = ½AB = ½DC = FC. A quadrilateral with one pair of opposite sides equal and parallel is a parallelogram, so AECF is a parallelogram.",'proof',proof=True,rv=10)
# CH8
Q(8,'A',"Evaluate 27^(2/3) without a calculator.","9",["9"],"27^(1/3) = 3; 3² = 9",'num',Integer(27)**Rational(2,3),rv=10)
Q(8,'B',"Simplify (2a³b)⁴ ÷ (4a⁵b²).","4a⁷b²",["4a^7b^2"],"(2a³b)⁴ = 16a¹²b⁴; 16a¹²b⁴ ÷ 4a⁵b² = 4a⁷b²",'expr',(2*a**3*b)**4/(4*a**5*b**2),rv=10)
Q(8,'B',"Simplify (3x⁻²y)⁻³, writing the answer with positive indices.","x⁶/(27y³)",["x^6/(27y^3)","x^6/27y^3"],"(3x⁻²y)⁻³ = 3⁻³x⁶y⁻³ = x⁶/(27y³)",'expr',(3*x**-2*y)**-3,rv=10)
Q(8,'C',"Light travels at about 3 × 10⁸ m/s. The Sun is about 1.5 × 10¹¹ m from Earth. How many seconds does sunlight take to reach Earth?","500",["500 s","5×10²","5x10^2"],"t = d ÷ v = (1.5 × 10¹¹) ÷ (3 × 10⁸) = 0.5 × 10³ = 500 s",'num',Rational(15*10**10)/(3*10**8),rv=10)
# CH9
Q(9,'A',"A 1.5 m post casts a 2 m shadow at the same time as a tree casts a 14 m shadow. How tall is the tree?","10.5",["10.5 m"],"Scale factor 14 ÷ 2 = 7; 1.5 × 7 = 10.5 m",'num',Rational(3,2)*Rational(14,2),rv=10)
Q(9,'B',"△ABC is similar to △PQR, with AB = 6 cm, BC = 9 cm and PQ = 10 cm. Find QR.","15",["15 cm"],"Scale factor 10/6; QR = 9 × 10/6 = 15 cm",'num',9*Rational(10,6),rv=10)
Q(9,'C',"A girl 1.6 m tall stands 4 m from a lamp post. The ray of light from the top of the lamp post passes over her head to the tip of her 1 m shadow. How tall is the lamp post?","8",["8 m"],"The lamp post's shadow is 4 + 1 = 5 m. Similar triangles: h/5 = 1.6/1, so h = 8 m",'num',Rational(16,10)*(4+1)/1,rv=10)
Q(9,'D',"A straight ramp rises 1.5 m over a horizontal distance of 6 m. A vertical support stands under the ramp, 2 m (horizontally) from the bottom end of the ramp. How tall is the support?","0.5",["0.5 m","1/2"],"Similar triangles: h/2 = 1.5/6, so h = 0.5 m",'num',2*Rational(3,2)/6,rv=10)
# CH11
Q(11,'A',"Find the distance between (−3, 4) and (5, −2).","10",["10 units"],"d² = 8² + 6² = 100; d = 10",'num',sqrt((5+3)**2+(-2-4)**2),rv=20)
Q(11,'B',"Find the equation of the line through (2, −1) that is perpendicular to y = 4x + 3.","y=−x/4−1/2",["y=-0.25x-0.5","y=-(1/4)x-1/2"],"Perpendicular gradient −1/4. y + 1 = −¼(x − 2), so y = −x/4 − 1/2",'expr',-Rational(1,4)*(x-2)-1,rv=20)
Q(11,'C',"A is (−2, 0), B is (0, 4) and C is (8, 0). Find the gradient of BC.","−1/2",["-0.5"],"m = (0 − 4)/(8 − 0) = −1/2",'num',Rational(0-4,8-0),rv=20)
Q(11,'D',"A is (−2, 0), B is (0, 4) and C is (8, 0). Find the area of triangle ABC.","20",["20 square units","20 units²"],"Base AC = 10 on the x-axis, height 4 (B's y-value). Area = ½ × 10 × 4 = 20",'num',Rational(1,2)*(8+2)*4,rv=20)
# CH12
Q(12,'A',"A letter is chosen at random from the word PROBLEM. Find the probability that it is a vowel.","2/7",["2/7"],"7 letters; vowels O and E: 2/7",'num',Rational(sum(ch_ in 'AEIOU' for ch_ in 'PROBLEM'),len('PROBLEM')),rv=20)
Q(12,'B',"Cards numbered 1 to 30 are shuffled and one is chosen. Find the probability that it is odd and a multiple of 3.","1/6",["5/30"],"3, 9, 15, 21, 27: 5 cards out of 30 = 1/6",'num',Rational(sum(1 for i in range(1,31) if i%2 and i%3==0),30),rv=20)
Q(12,'C',"A card is drawn from a standard pack of 52, returned, and a second card is drawn. Find the probability that both cards are the same suit.","1/4",["0.25"],"Whatever the first suit, the second card matches it with probability 13/52 = 1/4",'num',Rational(sum(1 for s1 in range(4) for s2 in range(4) if s1==s2),16),rv=20)
Q(12,'D',"In a group of 120 students, 45 play tennis, 50 play cricket and 40 play neither. One student is chosen at random. Find the probability that the student plays both.","1/8",["15/120","0.125"],"120 − 40 = 80 play at least one. 45 + 50 − both = 80, so both = 15. P = 15/120 = 1/8",'num',Rational(45+50-(120-40),120),rv=20)
# CH13
Q(13,'A',"A straight road rises at 5° to the horizontal. How much does it rise over 600 m along the road? Answer to the nearest metre.","52",["52 m"],"rise = 600 sin 5° ≈ 52.3 m ≈ 52 m",'round',600*sin(D(5)),dp=0,rv=20)
Q(13,'B',"A plane flies 300 km on a bearing of 130°T. How far east of its starting point is it? Answer correct to 1 decimal place.","229.8",["229.8 km"],"A bearing of 130°T is 40° south of due east. East distance = 300 sin 130° = 300 cos 40° ≈ 229.8 km",'round',300*sin(D(130)),rv=20)
Q(13,'C',"From the top of a cliff 80 m high, the angle of depression to a boat is 25°. How far is the boat from the foot of the cliff? Answer to the nearest metre.","172",["172 m"],"tan 25° = 80/d, so d = 80 ÷ tan 25° ≈ 171.6 m ≈ 172 m",'round',80/tan(D(25)),dp=0,rv=20)
Q(13,'D',"A hiker walks 10 km on a bearing of 300°T, then 24 km on a bearing of 030°T. How far is the hiker from the starting point?","26",["26 km"],"The two directions differ by 90°, so the path makes a right angle: d² = 10² + 24² = 676; d = 26 km",'num',sqrt((10*sin(D(300))+24*sin(D(30)))**2+(10*cos(D(300))+24*cos(D(30)))**2),rv=20)
# CH14
Q(14,'A',"Solve: y = 3x − 2 and x + y = 14.","x=4, y=10",["(4,10)"],"x + 3x − 2 = 14; 4x = 16; x = 4; y = 10",'pairs',pairs([y-3*x+2,x+y-14],[x,y]),rv=20)
Q(14,'B',"The lines y = 2x − k and y = mx + 1 meet at (3, 4). Find m and k.","m=1, k=2",["k=2, m=1"],"4 = 6 − k, so k = 2. 4 = 3m + 1, so m = 1",'pairs',pairs([4-(2*3-k),4-(m*3+1)],[m,k]),rv=20)
Q(14,'C',"A farm has ducks and goats. Together they have 50 heads and 160 legs. How many goats are there?","30",["30 goats"],"d + g = 50 and 2d + 4g = 160. Subtract 2 × the first: 2g = 60; g = 30",'num',pairs([x+y-50,2*x+4*y-160],[x,y])[y],rv=20)
Q(14,'D',"The lines y = x + 1, y = 7 − x and y = 3x + c all pass through the same point. Find c.","−5",["c=−5"],"x + 1 = 7 − x gives x = 3, y = 4. Then 4 = 9 + c, so c = −5",'num',solve(4-(3*3+k),k)[0] if pairs([y-x-1,y-7+x],[x,y])=={x:3,y:4} else None,rv=20)
# CH15
Q(15,'A',"Factorise 3x² − 48.","3(x−4)(x+4)",["3(x+4)(x-4)"],"3(x² − 16) = 3(x − 4)(x + 4)",'factor',3*x**2-48,rv=20)
Q(15,'B',"Factorise 6x² + 11x − 10.","(3x−2)(2x+5)",["(2x+5)(3x-2)"],"ac = −60: 15 and −4. 6x² + 15x − 4x − 10 = 3x(2x + 5) − 2(2x + 5) = (3x − 2)(2x + 5)",'factor',6*x**2+11*x-10,rv=20)
Q(15,'B',"Factorise by grouping: 6ab + 9b − 4a − 6.","(2a+3)(3b−2)",["(3b-2)(2a+3)"],"3b(2a + 3) − 2(2a + 3) = (2a + 3)(3b − 2)",'factor',6*a*b+9*b-4*a-6,rv=20)
Q(15,'C',"Write x² + 8x + 3 in the form (x + h)² + k.","(x+4)²−13",["(x+4)^2-13"],"Half of 8 is 4: x² + 8x + 16 − 16 + 3 = (x + 4)² − 13",'expr',x**2+8*x+3,rv=20)
# CH16
Q(16,'A',"Find the surface area of a cube with side length 1.5 m.","13.5",["13.5 m²","13.5 m^2"],"6 × 1.5² = 6 × 2.25 = 13.5 m²",'num',6*Rational(3,2)**2,rv=20,fig={"t":"solid","kind":"cube","need":"H","a":{"l":"1.5 m","v":1.5}})
Q(16,'B',"A child's pool is a cylinder of radius 1.5 m and depth 30 cm. Find how many litres it holds, to the nearest litre.","2121",["2121 L"],"V = π × 1.5² × 0.3 ≈ 2.1206 m³ = 2120.6 L ≈ 2121 L",'round',pi*Rational(3,2)**2*Rational(3,10)*1000,dp=0,rv=20,fig={"t":"solid","kind":"cyl","need":"H","r":{"l":"1.5 m","v":1.5},"h":{"l":"30 cm","v":0.3}})
Q(16,'C',"A cone of height 20 cm and radius 9 cm is filled with water. The water is poured into a rectangular tank whose base is 15 cm by 20 cm. How deep is the water in the tank? Answer correct to 2 decimal places.","5.65",["5.65 cm"],"Cone: V = ⅓π × 9² × 20 = 540π ≈ 1696.5 cm³. Depth = 1696.5 ÷ (15 × 20) ≈ 5.65 cm",'round',Rational(1,3)*pi*81*20/(15*20),rv=20,fig={"t":"solid","kind":"pair","need":"H","items":[{"kind":"cone","zoom":2,"hon":0.45,"r":{"l":"9 cm","v":9},"h":{"l":"20 cm","v":20}},{"kind":"box","zoom":0.6,"w":{"l":"20 cm","v":20},"d":{"l":"15 cm","v":15},"water":{"l":"d"}}]})
Q(16,'D',"A garden bed is a regular hexagon with side length 2 m. Find its area, correct to 2 decimal places.","10.39",["10.39 m²","10.39 m^2"],"A regular hexagon is 6 equilateral triangles: 6 × (√3/4) × 2² = 6√3 ≈ 10.39 m²",'round',6*sqrt(3)/4*2**2,rv=20,fig={"t":"comp","kind":"hex","need":"H","s":{"l":"2 m","v":2}})
# CH17
Q(17,'A',"Solve x² − 3x − 40 = 0.","x = 8 or x = −5",["8,-5","x=-5 or x=8"],"(x − 8)(x + 5) = 0",'set',solve(x**2-3*x-40,x),unordered=True,rv=20)
Q(17,'B',"Solve 6x² − x − 2 = 0.","x = 2/3 or x = −1/2",["2/3,-1/2","x=-1/2 or x=2/3"],"(3x − 2)(2x + 1) = 0, so x = 2/3 or x = −1/2",'set',solve(6*x**2-x-2,x),unordered=True,rv=20)
Q(17,'C',"Jan rides 120 km at x km/h. Len rides the same 120 km at (x + 4) km/h and takes 1.5 hours less. Find x.","16",["x=16","16 km/h"],"120/x − 120/(x + 4) = 1.5; 480 = 1.5x(x + 4); x² + 4x − 320 = 0; (x + 20)(x − 16) = 0; x = 16",'num',[s_ for s_ in solve(Rational(120)/x-Rational(120)/(x+4)-Rational(3,2),x) if s_>0][0],rv=20)
Q(17,'D',"A rectangular lawn's length is 3 m shorter than twice its width. Its area is 90 m². Find the width.","7.5",["7.5 m","15/2"],"x(2x − 3) = 90; 2x² − 3x − 90 = 0; (2x − 15)(x + 6) = 0; x = 7.5 m",'num',[s_ for s_ in solve(x*(2*x-3)-90,x) if s_>0][0],rv=20)
# CH18
Q(18,'A',"Convert 108 km/h to m/s.","30",["30 m/s"],"108 × 1000 ÷ 3600 = 30 m/s",'num',Rational(108*1000,3600),rv=20)
Q(18,'B',"y ∝ x³, and y = 54 when x = 3. Find y when x = 5.","250",["y=250"],"k = 54 ÷ 27 = 2; y = 2 × 125 = 250",'num',Rational(54,27)*5**3,rv=20)
Q(18,'C',"A car uses 11 L per 100 km at 50 km/h and 15 L per 100 km at 90 km/h. It travels 40 km at 50 km/h and then 120 km at 90 km/h. How many litres of fuel does it use?","22.4",["22.4 L"],"40 × 11/100 = 4.4 L; 120 × 15/100 = 18 L; total 22.4 L",'num',40*Rational(11,100)+120*Rational(15,100),rv=20)
Q(18,'D',"A jet flies from A to B at 700 km/h and returns at 560 km/h. The total flying time is 9 hours. Find the distance from A to B.","2800",["2800 km"],"d/700 + d/560 = 9; (4d + 5d)/2800 = 9; d = 2800 km",'num',solve(d/700+d/560-9,d)[0],rv=20)
# CH19
Q(19,'A',"Find the median of 14.2, 12.6, 13.1, 15.0, 12.9, 13.7, 14.8.","13.7",["median=13.7"],"Ordered: 12.6, 12.9, 13.1, 13.7, 14.2, 14.8, 15.0. The 4th value is 13.7",'num',Rational(str(st.median([14.2,12.6,13.1,15.0,12.9,13.7,14.8]))),rv=20)
Q(19,'B',"The mean of 9 numbers is 15. A 10th number is added and the mean becomes 16. What number was added?","25",["25"],"New total 160 − old total 135 = 25",'num',10*16-9*15,rv=20)
Q(19,'C',"The mean of 8 numbers is 20. The numbers 26 and 34 are added. Find the new mean.","22",["22"],"(8 × 20 + 26 + 34) ÷ 10 = 220 ÷ 10 = 22",'num',Rational(8*20+26+34,10),rv=20)

# ---------------- Year 9 additions (feature/y9-additions): 59 questions, appended at the end of their chapter by --write
# add=True: --write appends it to EXTRA_QUESTIONS (the others already in index.html are only given their fig/idq). id= is the check value
# the question's ID must equal (hashId of chapter|text). The value is recomputed here from the numbers in the question text.
PTS = [[0,0],[1,60],[3,60],[5,200]]  # the car's travel graph (Ch 18), as drawn in the figure
def _median(v): v = sorted(v); return Rational(v[len(v)//2]) if len(v) % 2 else Rational(v[len(v)//2-1]+v[len(v)//2], 2)
# back-to-back stem-and-leaf (Ch 19): leaves of each row, the one nearest the stem first on the left side
_STEM = [(5,'8 2','5'),(6,'7 4 1','3 6'),(7,'5 3','0 4 8'),(8,'','1')]
_A = [10*s_+int(d) for s_,la,lb in _STEM for d in la.split()]; _B = [10*s_+int(d) for s_,la,lb in _STEM for d in lb.split()]
SL = (_median(_B), _median(_A))  # (Class B median, Class A median); the question asks B - A

Q(1,'A','Write as a single fraction: x/5 + 2x/5.','3x/5',['(3x)/5', '3/5x', '0.6x'],'Same denominator, so add the numerators: x + 2x = 3x, giving 3x/5','expr',x/5+2*x/5,id='1-1qo80gb',add=True)
Q(1,'A','Write as a single fraction in simplest form: x/2 + x/3.','5x/6',['(5x)/6', '5/6x'],'Lowest common denominator 6: 3x/6 + 2x/6 = 5x/6','expr',x/2+x/3,id='1-00kpvq4',add=True)
Q(1,'B','Write as a single fraction in simplest form: 3a/4 − a/6.','7a/12',['(7a)/12', '7/12a'],'Lowest common denominator 12: 9a/12 − 2a/12 = 7a/12','expr',3*a/4-a/6,id='1-03jcdsn',add=True)
Q(1,'B','Simplify 2x/3 × 9/4.','3x/2',['(3x)/2', '3/2x', '1.5x'],'18x/12 = 3x/2','expr',2*x/3*Rational(9,4),id='1-18yub62',add=True)
Q(1,'B','Simplify a/6 ÷ 3/4.','2a/9',['(2a)/9', '2/9a'],'Multiply by the reciprocal: a/6 × 4/3 = 4a/18 = 2a/9','expr',a/6/Rational(3,4),id='1-0o5i240',add=True)
Q(1,'C','A rectangular garden is x/2 m long and x/5 m wide. Write its perimeter as a single fraction in simplest form.','7x/5',['(7x)/5', '7/5x', '1.4x', '7x/5 m'],'Length + width = 5x/10 + 2x/10 = 7x/10. Perimeter = 2 × 7x/10 = 14x/10 = 7x/5 m','expr',2*(x/2+x/5),id='1-0isliug',add=True)
Q(1,'D','Write as a single fraction: (x + 1)/2 + (x − 3)/5.','(7x−1)/10',['(7x-1)/10', '0.7x-0.1', '7x/10-1/10'],'Lowest common denominator 10: (5(x + 1) + 2(x − 3))/10 = (5x + 5 + 2x − 6)/10 = (7x − 1)/10','expr',(x+1)/2+(x-3)/5,id='1-0obtkt1',add=True)
Q(3,'A','A $200 price rises by 10%, and then the new price rises by 10%. Find the final price.','242',['$242'],'200 × 1.1 × 1.1 = 242. It is not a 20% rise, because the second 10% is worked out on $220','num',200*Rational(11,10)**2,id='3-1me77et',add=True)
Q(3,'A','$2000 is invested at 5% p.a., compounded yearly. Find the total value after 2 years.','2205',['$2205'],'2000 × 1.05² = 2000 × 1.1025 = 2205','num',2000*Rational(21,20)**2,id='3-1p7rbcb',add=True)
Q(3,'B','$4000 is invested at 5% p.a., compounded yearly, for 3 years. How much interest is earned?','630.50',['$630.50'],'4000 × 1.05³ = 4630.50, so the interest is 4630.50 − 4000 = 630.50','dec',4000*Rational(21,20)**3-4000,id='3-0e5xiql',add=True)
Q(3,'B','A car costs $30 000. Each year it loses 20% of its value at the start of that year. Find its value after 3 years.','15360',['$15360', '15 360', '$15 360'],'30 000 × 0.8³ = 30 000 × 0.512 = 15 360','num',30000*Rational(4,5)**3,id='3-1ac3n7e',add=True)
Q(3,'B','Ria earns $24 per hour for the first 38 hours of a week. Extra hours are paid at time-and-a-half. Find her pay for a 42-hour week.','1056',['$1056'],'38 × 24 = 912. Extra: 4 × (1.5 × 24) = 4 × 36 = 144. Total = 1056','num',38*24+(42-38)*Rational(3,2)*24,id='3-1sdf4bi',add=True)
Q(3,'C','$5000 is invested for 4 years. Plan A pays 6% p.a. simple interest. Plan B pays 5.5% p.a., compounded yearly. How much more interest does Plan A pay? Answer to the nearest cent.','5.88',['$5.88'],'Plan A: 5000 × 0.06 × 4 = 1200. Plan B: 5000 × 1.055⁴ − 5000 ≈ 1194.12. Difference = 1200 − 1194.12 = 5.88','round',5000*Rational(6,100)*4-(5000*Rational(1055,1000)**4-5000),id='3-1ko6dod',add=True)
Q(3,'C','The table shows Australian income tax rates for 2026–27. Each rate applies only to the income in its own row. Find the income tax on a taxable income of $64 000. Do not include the Medicare levy.','9720',['$9720', '9 720', '$9 720'],'First $18 200: no tax. Next: 15% of (45 000 − 18 200) = 15% of 26 800 = 4020. Last: 30% of (64 000 − 45 000) = 30% of 19 000 = 5700. Tax = 4020 + 5700 = 9720','num',Rational(15,100)*(45000-18200)+Rational(30,100)*(64000-45000),id='3-1rir0i4',add=True,fig={'t': 'freqtable', 'need': 'R', 'compact': True, 'caption': 'Resident tax rates (first three rows)', 'head': ['Taxable income', 'Tax rate'], 'rows': [['$0 – $18\xa0200', 'Nil'], ['$18\xa0201 – $45\xa0000', '15%'], ['$45\xa0001 – $135\xa0000', '30%']]})
Q(3,'D','The table shows Australian income tax rates for 2026–27. Each rate applies only to the income in its own row. The Medicare levy is an extra 2% of the whole taxable income. How much of a taxable income of $64 000 is left after income tax and the Medicare levy?','53000',['$53000', '53 000', '$53 000'],'Income tax: 15% of 26 800 + 30% of 19 000 = 4020 + 5700 = 9720. Medicare levy: 2% of 64 000 = 1280. Left: 64 000 − 9720 − 1280 = 53 000','num',64000-(Rational(15,100)*(45000-18200)+Rational(30,100)*(64000-45000))-Rational(2,100)*64000,id='3-1ovizuy',add=True,fig={'t': 'freqtable', 'need': 'R', 'compact': True, 'caption': 'Resident tax rates (first three rows)', 'head': ['Taxable income', 'Tax rate'], 'rows': [['$0 – $18\xa0200', 'Nil'], ['$18\xa0201 – $45\xa0000', '15%'], ['$45\xa0001 – $135\xa0000', '30%']]})
Q(3,'D','An investment grows at 5% p.a., compounded yearly. After 2 years it is worth $6615. How much was invested?','6000',['$6000'],'P × 1.05² = 6615, so P = 6615 ÷ 1.1025 = 6000','num',solve(P*Rational(21,20)**2-6615,P)[0],id='3-0ck467i',add=True)
Q(3,'D','The population of a town falls by 5% each year. After how many whole years is it first below 80% of its starting size?','5',['5 years'],'0.95⁴ ≈ 0.815 (still above 0.8) and 0.95⁵ ≈ 0.774, so 5 years','num',min(i for i in range(1,100) if Rational(95,100)**i < Rational(80,100)),id='3-0m9pzg1',add=True)
Q(6,'C','A plumber charges $80 to visit and $65 for each hour of work. Write a formula for the cost, C dollars, of n hours of work.','C=80+65n',['C=65n+80', '80+65n'],'Fixed cost 80 plus 65 for each of the n hours: C = 80 + 65n','expr',80+65*n,id='6-0dxqzrh',add=True)
Q(8,'A','Write 45 000 in scientific notation.','4.5 × 10⁴',['4.5x10^4'],'Move the decimal point 4 places: 45 000 = 4.5 × 10⁴','sci',Integer(45000),id='8-1pd1jzb',add=True)
Q(8,'A','Write 0.000 71 in scientific notation.','7.1 × 10⁻⁴',['7.1x10^-4', '7.1x10^(-4)'],'Move the decimal point 4 places to the right: 0.00071 = 7.1 × 10⁻⁴','sci',Rational(71,100000),id='8-0mo08yy',add=True)
Q(8,'A','Write 3.2 × 10⁻³ as a decimal.','0.0032',['.0032'],'Divide 3.2 by 1000: 0.0032','dec',Rational(32,10)*Rational(1,1000),id='8-10y26qh',add=True)
Q(8,'A','Round 47 382 to 2 significant figures.','47000',['47 000'],'The first two significant figures are 4 and 7. The next digit is 3, so round down: 47 000','num',Integer(int(float('%.1e' % 47382))),id='8-0x81c4a',add=True)
Q(8,'B','Round 0.060 48 to 3 significant figures.','0.0605',[],'Zeros at the front are not significant. The first three are 6, 0 and 4; the next digit is 8, so round up: 0.0605','dec',Rational(str(float('%.2e' % 0.06048))),id='8-0ngsrll',add=True,appkind='word',accept=['.0605'])
Q(8,'B','Find (3 × 10⁴) × (5 × 10³). Give your answer in scientific notation.','1.5 × 10⁸',['1.5x10^8'],'3 × 5 = 15 and 10⁴ × 10³ = 10⁷. 15 × 10⁷ = 1.5 × 10⁸','sci',(3*Integer(10)**4)*(5*Integer(10)**3),id='8-15og14a',add=True)
Q(8,'B','Find (8 × 10⁵) ÷ (2 × 10⁻²). Give your answer in scientific notation.','4 × 10⁷',['4x10^7'],'8 ÷ 2 = 4 and 10⁵ ÷ 10⁻² = 10⁵⁺² = 10⁷, so 4 × 10⁷','sci',(8*Integer(10)**5)/(2*Rational(1,100)),id='8-09wf7fl',add=True)
Q(8,'B','Evaluate 16^(3/4) without a calculator.','8',[],'16^(1/4) = 2 and 2³ = 8','num',Integer(16)**Rational(3,4),id='8-0nwze9v',add=True)
Q(8,'B','Write 25^(−1/2) as a fraction.','1/5',['0.2'],'25^(1/2) = 5, and the negative index means the reciprocal: 1/5','num',Integer(25)**Rational(-1,2),id='8-0ro9q3p',add=True)
Q(8,'C','One sheet of paper is about 1 × 10⁻⁴ m thick. How many sheets are in a stack 5 cm high?','500',['500 sheets', '5x10^2', '5×10²'],'5 cm = 5 × 10⁻² m. (5 × 10⁻²) ÷ (1 × 10⁻⁴) = 5 × 10² = 500','num',Rational(5,100)/Rational(1,10000),id='8-0jfeg5d',add=True)
Q(8,'C','The mass of Earth is about 6 × 10²⁴ kg. The mass of the Moon is about 7.5 × 10²² kg. About how many times the mass of the Moon is the mass of Earth?','80',['80 times'],'(6 × 10²⁴) ÷ (7.5 × 10²²) = 0.8 × 10² = 80','num',(6*Integer(10)**24)/(Rational(75,10)*Integer(10)**22),id='8-0apr33q',add=True)
Q(8,'C','A rod is measured as 25 cm. The greatest possible error in this measurement is 0.5 cm. Write this error as a percentage of the measured length.','2',['2%'],'0.5 ÷ 25 × 100 = 2, so 2%','num',Rational(1,2)/25*100,id='8-1y7ji97',add=True)
Q(8,'D','If a = 2 × 10⁵ and b = 4 × 10³, find a² ÷ b. Give your answer in scientific notation.','1 × 10⁷',['1x10^7', '10^7'],'a² = 4 × 10¹⁰. (4 × 10¹⁰) ÷ (4 × 10³) = 1 × 10⁷','sci',(2*Integer(10)**5)**2/(4*Integer(10)**3),id='8-0diu5pz',add=True)
Q(11,'A','Write down the equation of the vertical line through (4, −1).','x=4',[],'Every point on a vertical line has the same x-coordinate, so x = 4','text','x=%d' % (4,),id='11-1l93b80',add=True)
Q(11,'A','Write down the equation of the horizontal line through (−2, 6).','y=6',[],'Every point on a horizontal line has the same y-coordinate, so y = 6','text','y=%d' % (6,),id='11-0vrlu9p',add=True)
Q(12,'A','The Venn diagram shows how many of 30 students do music and how many do sport. One student is chosen at random. Find the probability that the student does both.','1/6',['5/30'],'5 students are in both circles: 5/30 = 1/6','num',Rational(5,12+9+5+4),id='12-0kq0fwk',add=True,fig={'t': 'venn', 'need': 'R', 'sets': ['Music', 'Sport'], 'n': {'a': 12, 'b': 9, 'ab': 5, 'out': 4}, 'total': 30})
Q(12,'A','The two-way table shows how 50 students travel to school. One student is chosen at random. Find the probability that the student walks.','9/25',['18/50'],'18 of the 50 students walk: 18/50 = 9/25','num',Rational(12+6,50),id='12-09h4ysa',add=True,fig={'t': 'twoway', 'need': 'R', 'corner': '', 'rows': ['Year 9', 'Year 10', 'Total'], 'cols': ['Bus', 'Walk', 'Total'], 'cells': [[18, 12, 30], [14, 6, 20], [32, 18, 50]]})
Q(12,'B','The Venn diagram shows how many of 30 students do music and how many do sport. One student is chosen at random. Find the probability that the student does music or sport (or both).','13/15',['26/30'],'12 + 5 + 9 = 26 students: 26/30 = 13/15','num',Rational(12+5+9,30),id='12-1xxpfgu',add=True,fig={'t': 'venn', 'need': 'R', 'sets': ['Music', 'Sport'], 'n': {'a': 12, 'b': 9, 'ab': 5, 'out': 4}, 'total': 30})
Q(12,'B','The two-way table shows how 50 students travel to school. One student is chosen at random. Find the probability that the student is in Year 10 or catches the bus (or both).','19/25',['38/50'],'Bus: 32. Year 10 and not by bus: 6. 32 + 6 = 38, so 38/50 = 19/25. Do not count the 14 students who are both twice','num',Rational(14+6+18,50),id='12-0xgb089',add=True,fig={'t': 'twoway', 'need': 'R', 'corner': '', 'rows': ['Year 9', 'Year 10', 'Total'], 'cols': ['Bus', 'Walk', 'Total'], 'cells': [[18, 12, 30], [14, 6, 20], [32, 18, 50]]})
Q(12,'C','A spinner is spun 200 times and lands on red 74 times. Use this result to estimate how many times it lands on red in 500 spins.','185',['185 times'],'Relative frequency = 74/200 = 0.37. 0.37 × 500 = 185','num',Rational(74,200)*500,id='12-06i5jdy',add=True)
Q(12,'C','The Venn diagram shows 40 students. Find the probability that a student chosen at random plays tennis.','19/40',[],'Both: 40 − 14 − 11 − 7 = 8. Tennis: 11 + 8 = 19, so 19/40','num',Rational(11+(40-14-11-7),40),id='12-1ia2dtx',add=True,fig={'t': 'venn', 'need': 'R', 'sets': ['Soccer', 'Tennis'], 'n': {'a': 14, 'b': 11, 'ab': '?', 'out': 7}, 'total': 40})
Q(12,'D','In a group of 40 people, 22 have a dog, 15 have a cat and 8 have neither. One person is chosen at random. Find the probability that the person has exactly one of these pets.','27/40',[],'40 − 8 = 32 have a pet. 22 + 15 − 32 = 5 have both. Exactly one: 32 − 5 = 27, so 27/40','num',Rational(22+15-2*(22+15-(40-8)),40),id='12-1hnm5ha',add=True)
Q(14,'A','How many solutions do the simultaneous equations y = 2x + 3 and y = 2x − 1 have?','0',['none', 'no solutions', 'no solution', 'zero'],'Both lines have gradient 2, so they are parallel and never meet: no solutions','num',len(solve([y-(2*x+3),y-(2*x-1)],[x,y],dict=True)),id='14-0no0chs',add=True)
Q(14,'B','Use the graph of the lines y = x + 1 and y = −x + 5. What is the value of x where the lines meet?','2',['x=2'],'The lines cross at (2, 3), so x = 2. Check: 2 + 1 = 3 and −2 + 5 = 3','num',solve([y-(x+1),y-(-x+5)],[x,y],dict=True)[0][x],id='14-0lar56i',add=True,fig={'t': 'grid', 'need': 'R', 'read': True, 'lines': [{'eq': 'y=x+1'}, {'eq': 'y=-x+5'}], 'x': [0, 6], 'y': [0, 6]})
Q(15,'A','Simplify 6x²/(9x).','2x/3',['(2x)/3', '2/3x'],'6/9 = 2/3 and x²/x = x, so 2x/3','expr',cancel(6*x**2/(9*x)),id='15-1ovrsyv',add=True)
Q(15,'B','Simplify (x² − 9)/(x + 3).','x−3',['x-3', '(x-3)'],'x² − 9 = (x + 3)(x − 3). Cancel (x + 3) to get x − 3','expr',cancel((x**2-9)/(x+3)),id='15-1np0une',add=True)
Q(15,'B','Simplify (x² + 5x + 6)/(x² − 4).','(x+3)/(x−2)',['(x+3)/(x-2)'],'(x + 2)(x + 3) ÷ ((x + 2)(x − 2)) = (x + 3)/(x − 2)','expr',cancel((x**2+5*x+6)/(x**2-4)),id='15-08ehxfk',add=True)
Q(15,'B','Write as a single fraction: 2/x + 3/x².','(2x+3)/x²',['(2x+3)/x^2', '(2x+3)/(x^2)'],'Lowest common denominator x²: 2x/x² + 3/x² = (2x + 3)/x²','expr',together(2/x+3/x**2),id='15-1a9kff7',add=True)
Q(15,'C','Mia drives x km to the coast at 60 km/h and returns by the same road at 40 km/h. Write her total driving time, in hours, as a single fraction in simplest form.','x/24',['1/24x', 'x/24 hours', 'x/24 h'],'x/60 + x/40 = 2x/120 + 3x/120 = 5x/120 = x/24','expr',x/60+x/40,id='15-0np4h02',add=True)
Q(15,'D','Write as a single fraction: 1/(x + 1) + 1/(x + 2).','(2x+3)/((x+1)(x+2))',['(2x+3)/(x+1)(x+2)', '(2x+3)/((x+2)(x+1))', '(2x+3)/(x+2)(x+1)', '(2x+3)/(x²+3x+2)'],'Common denominator (x + 1)(x + 2): ((x + 2) + (x + 1))/((x + 1)(x + 2)) = (2x + 3)/((x + 1)(x + 2))','expr',together(1/(x+1)+1/(x+2)),id='15-0ozqy6z',add=True)
Q(16,'B','A triangular prism has right-angled triangle ends with sides 3 cm, 4 cm and 5 cm. The prism is 10 cm long. Find its total surface area.','132',['132 cm²', '132 cm^2'],'Two triangles: 2 × (½ × 3 × 4) = 12. Three rectangles: (3 + 4 + 5) × 10 = 120. Total = 132 cm²','num',2*Rational(1,2)*3*4+(3+4+5)*10,id='16-12thr6a',add=True,fig={'t': 'solid', 'kind': 'triprism', 'need': 'H', 'b': {'l': '4 cm', 'v': 4}, 'h': {'l': '3 cm', 'v': 3}, 'len': {'l': '10 cm', 'v': 10}})
Q(16,'B','Find the total surface area of a closed cylinder with radius 4 cm and height 6 cm (in terms of π).','80π',['80π cm²'],'Two circles: 2 × π × 4² = 32π. Curved surface: 2π × 4 × 6 = 48π. Total = 80π cm²','expr',2*pi*4**2+2*pi*4*6,id='16-1jugmbq',add=True,fig={'t': 'solid', 'kind': 'cyl', 'need': 'H', 'r': {'l': '4 cm', 'v': 4}, 'h': {'l': '6 cm', 'v': 6}})
Q(16,'C','A cylindrical tin with no lid has radius 5 cm and height 12 cm. The outside, including the base, is painted. Find the painted area, to the nearest square centimetre.','456',['456 cm²'],'One circle: 25π. Curved surface: 2π × 5 × 12 = 120π. Total = 145π ≈ 456 cm²','round',pi*5**2+2*pi*5*12,id='16-1qo10ez',add=True,fig={'t': 'solid', 'kind': 'cyl', 'need': 'H', 'r': {'l': '5 cm', 'v': 5}, 'h': {'l': '12 cm', 'v': 12}})
Q(18,'A','The graph shows a car’s distance from home during a trip. For how many hours did the car stop?','2',['2 hours'],'The graph is flat from 1 h to 3 h, so the car stopped for 2 hours','num',[pb[0]-pa[0] for pa,pb in zip(PTS,PTS[1:]) if pa[1]==pb[1]][0],id='18-1fvycz1',add=True,fig={'t': 'line', 'need': 'R', 'x': {'from': 0, 'to': 5, 'step': 1, 'title': 'Time (h)'}, 'y': {'from': 0, 'to': 200, 'step': 20, 'title': 'Distance from home (km)'}, 'series': [{'pts': [[0, 0], [1, 60], [3, 60], [5, 200]]}]})
Q(18,'B','The graph shows a car’s distance from home during a trip. Find its average speed, in km/h, after the stop.','70',['70 km/h'],'From 3 h to 5 h the car goes from 60 km to 200 km: 140 km in 2 h = 70 km/h','num',Rational(PTS[3][1]-PTS[2][1],PTS[3][0]-PTS[2][0]),id='18-1ni3v7n',add=True,fig={'t': 'line', 'need': 'R', 'x': {'from': 0, 'to': 5, 'step': 1, 'title': 'Time (h)'}, 'y': {'from': 0, 'to': 200, 'step': 20, 'title': 'Distance from home (km)'}, 'series': [{'pts': [[0, 0], [1, 60], [3, 60], [5, 200]]}]})
Q(18,'C','A tank holds 60 L of water. Water flows out at a steady 4 L per minute. Write a formula for the volume, V litres, left after t minutes.','V=60−4t',['V=60-4t', '60-4t'],'Start with 60 and take away 4 for each minute: V = 60 − 4t','expr',60-4*t,id='18-051c66p',add=True)
Q(19,'A','The table shows how long 20 students took to solve a puzzle. How many students took less than 20 minutes?','10',['10 students'],'Add the first two groups: 4 + 6 = 10','num',4+6,id='19-06yvb5g',add=True,fig={'t': 'freqtable', 'need': 'R', 'head': ['Time (minutes)', 'Number of students'], 'rows': [['0 to < 10', 4], ['10 to < 20', 6], ['20 to < 30', 8], ['30 to < 40', 2]]})
Q(19,'B','The table shows how long 20 students took to solve a puzzle. Use the middle of each group (5, 15, 25 and 35 minutes) to estimate the mean time, in minutes.','19',['19 minutes'],'(5×4 + 15×6 + 25×8 + 35×2) ÷ 20 = 380 ÷ 20 = 19','num',Rational(sum(c*f for c,f in zip([5,15,25,35],[4,6,8,2])),sum([4,6,8,2])),id='19-14adq4h',add=True,fig={'t': 'freqtable', 'need': 'R', 'head': ['Time (minutes)', 'Number of students'], 'rows': [['0 to < 10', 4], ['10 to < 20', 6], ['20 to < 30', 8], ['30 to < 40', 2]]})
Q(19,'B','The back-to-back stem-and-leaf plot shows the test marks of two classes. Find the difference between the two medians.','6',['6 marks'],'Each class has 7 marks, so the median is the 4th. Class A: 52, 58, 61, 64, … gives 64. Class B: 55, 63, 66, 70, … gives 70. 70 − 64 = 6','num',SL[0]-SL[1],id='19-0a3m8yr',add=True,fig={'t': 'freqtable', 'need': 'R', 'compact': True, 'caption': 'Key: 2 | 5 | 5 means 52 in Class A and 55 in Class B', 'head': ['Class A', 'Stem', 'Class B'], 'rows': [['8 2', '5', '5'], ['7 4 1', '6', '3 6'], ['5 3', '7', '0 4 8'], ['', '8', '1']]})
Q(19,'C','The table shows how long 20 students took to solve a puzzle. What percentage of the students took 20 minutes or more?','50',['50%'],'8 + 2 = 10 students. 10 ÷ 20 × 100 = 50%','num',Rational(8+2,4+6+8+2)*100,id='19-0f9nzgf',add=True,fig={'t': 'freqtable', 'need': 'R', 'head': ['Time (minutes)', 'Number of students'], 'rows': [['0 to < 10', 4], ['10 to < 20', 6], ['20 to < 30', 8], ['30 to < 40', 2]]})
Q(19,'D','A grouped table has group centres 5, 15 and 25. Their frequencies are 3, x and 5. The estimated mean is 17. Find x.','2',['x=2'],'(15 + 15x + 125) ÷ (8 + x) = 17, so 140 + 15x = 136 + 17x and x = 2','num',solve((5*3+15*x+25*5)/(3+x+5)-17,x)[0],id='19-1ez5a06',add=True)

# ================= verification
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
def parse(s):
    s = s.replace('−','-').replace('×','*').replace('÷','/').replace('π','pi')
    sup = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻','0123456789-')  # ⁻ (superscript minus) for 10⁻⁴: 10**-4
    s = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+', lambda mm: '**' + mm.group(0).translate(sup) if '⁻' not in mm.group(0) else '**(' + mm.group(0).translate(sup) + ')', s)
    s = re.sub(r'√\(', 'sqrt(', s); s = re.sub(r'√(\d+)', r'sqrt(\1)', s)
    s = re.sub(r'^[A-Za-z]\s*=\s*', '', s.strip()).replace('°','').replace('$','')
    return parse_expr(s, local_dict={**SYM, 'pi': pi}, transformations=TR)

def hash_id(t):
    """hashId() of index.html (FNV-1a over code points, base 36, 7 characters)."""
    h = 0x811c9dc5
    for ch in t: h = ((h ^ ord(ch)) * 0x01000193) & 0xffffffff
    return (np_base36(h)).rjust(7, '0')
def np_base36(v):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while v: o = d[v % 36] + o; v //= 36
    return o or '0'
def qid(e): return f"{e['ch']}-{hash_id(str(e['ch']) + '|' + (e.get('idq') or e['q']))}"

def verify(e):
    kd, val, ans = e['kind'], e['val'], e['a']
    if e.get('id') and e['id'] != qid(e): return False  # id= is a check value: it proves the text was copied exactly
    if kd == 'num':  return simplify(parse(ans) - val) == 0
    if kd == 'expr': return simplify(parse(ans) - val) == 0
    if kd == 'factor':
        g = parse(ans); return expand(g - val) == 0 and not isinstance(g, Add)
    if kd == 'round':
        a0 = ans.rstrip('°'); dp = e.get('dp', len(a0.split('.')[1]) if '.' in a0 else 0)
        return f"{float(val):.{dp}f}" == ans.rstrip('°')
    if kd == 'set':
        parts = re.split(r'\s*or\s*', ans)
        got = set()
        for pt in parts:
            pt = re.sub(r'^x\s*=\s*', '', pt.replace('−','-'))
            if '±' in pt:
                base, rest = pt.split('±'); bv = parse(base) if base else 0; rv = parse(rest); got |= {simplify(bv+rv), simplify(bv-rv)}
            else: got.add(simplify(parse(pt)))
        return {simplify(v) for v in val} == got
    if kd == 'pairs':
        got = {}
        for pt in ans.split(','):
            kk, vv = pt.split('='); got[SYM[kk.strip()]] = parse(vv)
        return all(simplify(got[kk] - vv) == 0 for kk, vv in val.items()) and len(got) == len(val)
    if kd == 'list':
        got = [parse(v) for v in re.split(r'\s*(?:,|and)\s*', ans)]
        chk = e.get('check', val)
        return [simplify(v) for v in got] == [simplify(v) for v in val] and sorted(map(simplify, chk)) == sorted(map(simplify, val))
    if kd == 'ineq':
        rel = parse_expr(ans.replace('−','-').replace('≤','<=').replace('≥','>='), local_dict=SYM, transformations=TR)
        return solve_univariate_inequality(rel, x, relational=False) == val
    if kd == 'dec':  # a decimal written out, compared exactly (no float rounding)
        return Rational(ans.replace(' ', '')) == val
    if kd == 'sci':  # scientific notation "m × 10ⁿ": 1 <= m < 10 and the exact value
        mm = re.fullmatch(r'(\d(?:\.\d+)?) × 10([⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)', ans)
        if not mm: return False
        ex = int(mm.group(2).translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')))
        mant = Rational(mm.group(1))
        return 1 <= mant < 10 and mant * Integer(10)**ex == val
    if kd == 'text':  return ans == val
    if kd == 'proof': return True
    return False

def as_app(e, old):
    """The question as it appears in EXTRA_QUESTIONS, with its fig and idq; keys in the order of the app's reworded questions."""
    o = {'s': e['s']}
    if e.get('idq'): o['idq'] = e['idq']
    o['q'] = e['q']
    if e.get('fig'): o['fig'] = e['fig']
    o.update(a=e['a'], alts=e['alts'])
    if e.get('appkind'): o['kind'] = e['appkind']; o['accept'] = e['accept']  # the app's own marking fields (not the check type 'kind')
    o['h'] = e['h']
    for kk in ('unordered', 'proof', 'rv'):
        if kk in old: o[kk] = old[kk]
    return o

how_ = {'num':'sympy exact value','expr':'sympy simplify(answer − expected) = 0','factor':'sympy expand(answer) = question, and answer is a product',
        'round':'sympy value rounded to the stated d.p.','set':'sympy solve() solution set','pairs':'sympy solve() of the system','list':'script',
        'ineq':'sympy solve_univariate_inequality','dec':'sympy exact decimal (no float rounding)','sci':'sympy exact value and the form m × 10ⁿ with 1 ≤ m < 10','text':'script comparison','proof':'model proof (self-marked, not auto-checked)'}

if __name__ == '__main__' and '--write' in sys.argv:
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    args = [a_ for a_ in sys.argv[1:] if a_ != '--write']
    html = args[0] if args else os.path.join(here, '..', 'index.html')
    bad = [e for e in NEW if not verify(e)]
    assert not bad, 'fix the sympy mismatches before writing'
    src = open(html, encoding='utf-8', newline='').read()
    i_ = src.index('const EXTRA_QUESTIONS='); j_ = src.index('\n', i_)
    EX = json.loads(src[i_ + len('const EXTRA_QUESTIONS='):j_].rstrip(';'))
    done = 0
    # Year 9 additions (add=True): append at the end of the chapter's pool, in the order given; safe to run twice (a question
    # already there is checked to be identical, not added again). Every other question stays byte-identical, in its place.
    added = 0
    for e in [e for e in NEW if e.get('add')]:
        pool = EX[str(e['ch'])]; o = as_app(e, {})
        hit = [k_ for k_, ob in enumerate(pool) if ob['q'] == e['q']]
        assert len(hit) <= 1, f"in EXTRA_QUESTIONS more than once: {e['q']}"
        if hit: assert pool[hit[0]] == o, f"already in EXTRA_QUESTIONS but different: {e['q']}"
        else: pool.append(o); added += 1
    for e in [e for e in NEW if (e.get('fig') or e.get('idq')) and not e.get('add')]:
        pool = EX[str(e['ch'])]
        hit = [k_ for k_, o in enumerate(pool) if o['q'] in (e['q'], e.get('idq'))]
        assert len(hit) == 1, f"not found once in EXTRA_QUESTIONS: {e['q']}"
        old = pool[hit[0]]
        assert (old['a'], old['alts'], old['h'], old['s']) == (e['a'], e['alts'], e['h'], e['s']), f"answer, alts, hint or level differ: {e['q']}"
        pool[hit[0]] = as_app(e, old); done += 1
    src = src[:i_] + 'const EXTRA_QUESTIONS=' + json.dumps(EX, ensure_ascii=False, separators=(',', ':')) + ';' + src[j_:]
    open(html, 'w', encoding='utf-8', newline='').write(src)
    md_p = os.path.join(here, '..', 'docs', 'new-questions-review.md'); md = open(md_p, encoding='utf-8', newline='').read()
    for e in [e for e in NEW if e.get('idq')]: md = md.replace(f"** {e['idq']}  ", f"** {e['q']}  ")
    # the Year 9 additions: one section at the end of the review file, rewritten each time (the older entries stay as they are)
    adds = [e for e in NEW if e.get('add')]
    if adds:
        BEGIN, END = '<!-- y9-additions:begin -->', '<!-- y9-additions:end -->'
        if BEGIN in md: md = md[:md.index(BEGIN)].rstrip('\n') + '\n' + (md[md.index(END) + len(END):].lstrip('\n') if END in md else '')
        sec = [BEGIN, '', f'## Year 9 additions (feature/y9-additions): {len(adds)} new Practice questions', '',
               'Every answer was recomputed from the numbers in the question text (sympy, tests/sympy_new_bank.py) and agreed. '
               'The two tax questions (Ch 3) use the ATO resident tax rates for 2026–27, checked on 2026-12-16; **review the tax year each July**. '
               'The ability test does not cover these topics yet.', '']
        for ch in sorted({e['ch'] for e in adds}):
            sec.append(f'### Chapter {ch}')
            for e in [e for e in adds if e['ch'] == ch]:
                fg = f"  \n  *Figure:* {e['fig']['t']}" + (f" ({e['fig'].get('kind')})" if e['fig'].get('kind') else '') + f", {'always shown' if e['fig'].get('need') == 'R' else 'helpful'}" if e.get('fig') else ''
                sec.append(f"- **[{e['s']}]** `{e['id']}` {e['q']}  \n  **Answer:** {e['a']} — also accepts: {', '.join(e['alts']) or '—'}  \n  *Hint/model:* {e['h']}{fg}  \n  *Checked by:* {how_[e['kind']]}")
            sec.append('')
        sec.append(END)
        md = md.rstrip('\n') + '\n\n' + '\n'.join(sec) + '\n'
    open(md_p, 'w', encoding='utf-8', newline='').write(md)
    print(f'wrote the fig and idq of {done} questions and appended {added} new questions to {html}')
    sys.exit(0)

if __name__ == '__main__':
    bad = [e for e in NEW if not verify(e)]
    for e in bad: print('MISMATCH', e['ch'], e['s'], e['q'], '| stored', e['a'], '| computed', e['val'])
    counts = {}
    for e in NEW: counts.setdefault(e['ch'], {'A':0,'B':0,'C':0,'D':0})[e['s']] += 1
    print('new questions:', len(NEW), 'verified:', len(NEW) - len(bad), '| manual (proof):', sum(e['kind']=='proof' for e in NEW))
    print('per chapter:', json.dumps(counts))
    if bad: sys.exit(1)

    # ================= outputs
    by = {}
    for e in NEW:
        o = as_app(e, {})
        if e.get('unordered'): o['unordered'] = True
        if e.get('proof'): o['proof'] = True
        if e.get('rv'): o['rv'] = e['rv']
        by.setdefault(e['ch'], []).append(o)
    js = 'const EXTRA_QUESTIONS=' + json.dumps({str(kk): vv for kk, vv in by.items()}, ensure_ascii=False, separators=(',', ':')) + ';'
    open(sys.argv[1], 'w', encoding='utf-8').write(js)
    how = how_
    md = ['# New questions for review', '', f'{len(NEW)} new questions. Every answer was recomputed from the question’s givens and agreed (method in brackets).', '']
    for ch in sorted(by):
        md.append(f'## Chapter {ch}')
        for e in [e for e in NEW if e['ch'] == ch]:
            extra = ' *(unordered)*' if e.get('unordered') else ''
            if e.get('rv'): extra += f" *(Ch {e['rv']} review and problem-solving style)*"
            md.append(f"- **[{e['s']}]** {e['q']}  \n  **Answer:** {e['a']}{extra} — also accepts: {', '.join(e['alts']) or '—'}  \n  *Hint/model:* {e['h']}  \n  *Checked by:* {how[e['kind']]}")
        md.append('')
    open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(md))
    print('wrote', sys.argv[1], 'and', sys.argv[2])
