# New questions for review

280 new questions (and 59 more, the Year 9 additions of PR #47, in the last section). Every answer was recomputed from the question’s givens and agreed (method in brackets).

Some of the 12 Year 9 cards of PR #47 were improved in y9-summary-cards; the current text of every Year 9 Summary card that changed is in `tests/y9-cards.jsonl`.

## Chapter 1
- **[A]** Evaluate 4p − 3q when p = 2, q = −5.  
  **Answer:** 23 — also accepts: 23  
  *Hint/model:* 4(2) − 3(−5) = 8 + 15 = 23  
  *Checked by:* sympy exact value
- **[B]** Expand and simplify (x − 4)(x − 9).  
  **Answer:** x²−13x+36 — also accepts: x^2-13x+36  
  *Hint/model:* x² − 9x − 4x + 36 = x² − 13x + 36  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Simplify 2x(x + 3) − x(x − 5).  
  **Answer:** x²+11x — also accepts: x^2+11x  
  *Hint/model:* 2x² + 6x − x² + 5x = x² + 11x  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** A rectangle has length (x + 7) m and width (x − 2) m. Write an expanded expression for its area.  
  **Answer:** x²+5x−14 — also accepts: x^2+5x-14  
  *Hint/model:* (x+7)(x−2) = x² − 2x + 7x − 14 = x² + 5x − 14  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** A box has a square base of side x cm and height (x + 4) cm. Write an expanded expression for its volume.  
  **Answer:** x³+4x² — also accepts: x^3+4x^2  
  *Hint/model:* V = x × x × (x + 4) = x³ + 4x²  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[D]** If a − b = 4 and ab = 6, find a² + b².  
  **Answer:** 28 — also accepts: 28  
  *Hint/model:* a² + b² = (a − b)² + 2ab = 16 + 12 = 28  
  *Checked by:* sympy exact value
- **[B]** Expand and simplify (x + 6)² − (x − 2)².  
  **Answer:** 16x+32 *(Ch 10 review and problem-solving style)* — also accepts: 32+16x  
  *Hint/model:* (x² + 12x + 36) − (x² − 4x + 4) = 16x + 32  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** (x + 5)(x + k) = x² + 2x − 15. Find k.  
  **Answer:** −3 *(Ch 10 review and problem-solving style)* — also accepts: k=−3  
  *Hint/model:* 5k = −15, so k = −3 (check: 5 + k = 2)  
  *Checked by:* sympy exact value
- **[C]** Rectangle A is x m wide and (x + 6) m long. Rectangle B is made by increasing A's width by 50% and its length by 25%. Write the difference between their perimeters (B − A) in simplest form.  
  **Answer:** 1.5x+3 *(Ch 10 review and problem-solving style)* — also accepts: 3x/2+3, 3+1.5x  
  *Hint/model:* Perimeter A = 2(2x + 6) = 4x + 12. B is 1.5x by 1.25(x + 6), so its perimeter is 2(2.75x + 7.5) = 5.5x + 15. Difference = 1.5x + 3  
  *Checked by:* sympy simplify(answer − expected) = 0

## Chapter 2
- **[A]** Simplify √98.  
  **Answer:** 7√2 — also accepts: 7√2  
  *Hint/model:* √(49×2) = 7√2  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Simplify 4√5 − √20.  
  **Answer:** 2√5 — also accepts: 2√5  
  *Hint/model:* √20 = 2√5, so 4√5 − 2√5 = 2√5  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** A rectangle is 4 cm by 8 cm. Find the length of its diagonal in simplest surd form.  
  **Answer:** 4√5 — also accepts: 4√5 cm  
  *Hint/model:* d² = 16 + 64 = 80; d = √80 = 4√5 cm  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Expand and simplify √2(√6 + 3).  
  **Answer:** 2√3+3√2 — also accepts: 3√2+2√3  
  *Hint/model:* √2 × √6 = √12 = 2√3; √2 × 3 = 3√2  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** A ship sails 9 km east and then 12 km north. How far is it from its starting point?  
  **Answer:** 15 — also accepts: 15 km  
  *Hint/model:* d² = 81 + 144 = 225; d = 15 km  
  *Checked by:* sympy exact value
- **[C]** An isosceles triangle has equal sides 10 cm and base 12 cm. Find its height.  
  **Answer:** 8 — also accepts: 8 cm  
  *Hint/model:* Half the base is 6; h² = 100 − 36 = 64; h = 8 cm  
  *Checked by:* sympy exact value
- **[D]** Rationalise the denominator: 6/√3.  
  **Answer:** 2√3 — also accepts: 2√3  
  *Hint/model:* 6/√3 × √3/√3 = 6√3/3 = 2√3  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[D]** A right-angled triangle has legs x cm and (x + 7) cm and hypotenuse 13 cm. Find x.  
  **Answer:** 5 — also accepts: x=5, 5 cm  
  *Hint/model:* x² + (x+7)² = 169; 2x² + 14x − 120 = 0; x² + 7x − 60 = 0; (x+12)(x−5) = 0; x = 5  
  *Checked by:* sympy exact value
- **[A]** The two shorter sides of a right-angled triangle are 9 cm and 40 cm. Find the hypotenuse.  
  **Answer:** 41 *(Ch 10 review and problem-solving style)* — also accepts: 41 cm  
  *Hint/model:* c² = 81 + 1600 = 1681; c = 41 cm  
  *Checked by:* sympy exact value
- **[B]** Expand and simplify (3√2 − 1)².  
  **Answer:** 19−6√2 *(Ch 10 review and problem-solving style)* — also accepts: 19-6sqrt(2)  
  *Hint/model:* (3√2)² − 2(3√2)(1) + 1 = 18 − 6√2 + 1 = 19 − 6√2  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** A cylindrical jar has base radius 3 cm and height 9 cm. Find the length of the longest straight stick (dashed) that fits inside, correct to 1 decimal place.  
  **Answer:** 10.8 *(Ch 10 review and problem-solving style)* — also accepts: 10.8 cm  
  *Hint/model:* The longest stick goes from one edge of the base to the opposite edge of the top: d² = 6² + 9² = 117; d = √117 ≈ 10.8 cm  
  *Checked by:* sympy value rounded to the stated d.p.
- **[D]** Express 4/(√7 − √3) with a rational denominator, in simplest form.  
  **Answer:** √7+√3 *(Ch 10 review and problem-solving style)* — also accepts: sqrt(7)+sqrt(3), √3+√7  
  *Hint/model:* Multiply by (√7 + √3)/(√7 + √3): 4(√7 + √3)/(7 − 3) = √7 + √3  
  *Checked by:* sympy simplify(answer − expected) = 0

## Chapter 3
- **[A]** Find 35% of $80.  
  **Answer:** 28 — also accepts: $28  
  *Hint/model:* 0.35 × 80 = 28  
  *Checked by:* sympy exact value
- **[A]** A $60 item is discounted by 25%. What is the sale price?  
  **Answer:** 45 — also accepts: $45  
  *Hint/model:* 60 × 0.75 = $45  
  *Checked by:* sympy exact value
- **[A]** Find the simple interest on $2400 at 3% p.a. for 4 years.  
  **Answer:** 288 — also accepts: $288  
  *Hint/model:* I = 2400 × 0.03 × 4 = $288  
  *Checked by:* sympy exact value
- **[B]** A price rises from $40 to $50. What is the percentage increase?  
  **Answer:** 25 — also accepts: 25%  
  *Hint/model:* Increase $10; (10/40) × 100 = 25%  
  *Checked by:* sympy exact value
- **[B]** After 10% GST is added, an item costs $132. What was the price before GST?  
  **Answer:** 120 — also accepts: $120  
  *Hint/model:* 132 ÷ 1.1 = $120  
  *Checked by:* sympy exact value
- **[B]** How much must be invested at 5% p.a. simple interest to earn $600 interest in 4 years?  
  **Answer:** 3000 — also accepts: $3000, $3,000  
  *Hint/model:* P = I/(rt) = 600/(0.05 × 4) = $3000  
  *Checked by:* sympy exact value
- **[B]** A salesperson earns $500 per week plus 4% commission on sales. Find the weekly pay when sales are $12 000.  
  **Answer:** 980 — also accepts: $980  
  *Hint/model:* 500 + 0.04 × 12000 = 500 + 480 = $980  
  *Checked by:* sympy exact value
- **[C]** A phone costs $900. It is reduced by 20%, then the sale price is reduced by a further 10%. Find the final price.  
  **Answer:** 648 — also accepts: $648  
  *Hint/model:* 900 × 0.8 × 0.9 = $648  
  *Checked by:* sympy exact value
- **[C]** A car bought for $25 000 is sold for $21 000. What is the percentage loss?  
  **Answer:** 16 — also accepts: 16%  
  *Hint/model:* Loss $4000; (4000/25000) × 100 = 16%  
  *Checked by:* sympy exact value
- **[D]** At what simple interest rate (% p.a.) will $4000 earn $1200 interest in 5 years?  
  **Answer:** 6 — also accepts: 6%  
  *Hint/model:* r = I/(Pt) = 1200/(4000 × 5) = 0.06 = 6%  
  *Checked by:* sympy exact value
- **[D]** A price is increased by 25%. By what percentage must the new price be decreased to get back to the original price?  
  **Answer:** 20 — also accepts: 20%  
  *Hint/model:* New price = 1.25P. Decrease 0.25P out of 1.25P = 0.2 = 20%  
  *Checked by:* sympy exact value
- **[B]** What single percentage change is the same as a 20% increase followed by a 15% decrease?  
  **Answer:** 2 *(Ch 10 review and problem-solving style)* — also accepts: 2%, 2% increase, +2%  
  *Hint/model:* 1.20 × 0.85 = 1.02, so a 2% increase  
  *Checked by:* sympy exact value
- **[B]** After a 12% discount, a lamp costs $79.20. What was the price before the discount?  
  **Answer:** 90 *(Ch 10 review and problem-solving style)* — also accepts: $90, $90.00  
  *Hint/model:* 79.20 ÷ 0.88 = $90  
  *Checked by:* sympy exact value
- **[C]** A $30 000 car loan is charged 6% p.a. simple interest for 4 years and repaid in equal monthly instalments. Find the monthly instalment.  
  **Answer:** 775 *(Ch 10 review and problem-solving style)* — also accepts: $775, $775.00  
  *Hint/model:* Interest = 30 000 × 0.06 × 4 = $7200. Total = $37 200. 37 200 ÷ 48 = $775  
  *Checked by:* sympy exact value
- **[D]** A worker earns $50 000 a year. Offer A: a 3% rise now and another 3% rise a year later. Offer B: a 5% rise now and no rise a year later. Which offer pays more in total over the next two years? (Answer A or B.)  
  **Answer:** B *(Ch 10 review and problem-solving style)* — also accepts: b, offer B  
  *Hint/model:* A: 51 500 + 53 045 = $104 545. B: 52 500 + 52 500 = $105 000. B pays more  
  *Checked by:* script comparison

## Chapter 4
- **[A]** Factorise 5x² + 15x.  
  **Answer:** 5x(x+3) — also accepts: 5x(x + 3)  
  *Hint/model:* HCF = 5x  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[A]** Factorise x² − 9x + 20.  
  **Answer:** (x−4)(x−5) — also accepts: (x-5)(x-4)  
  *Hint/model:* p+q = −9, pq = 20 → −4 and −5  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise x² + 2x − 35.  
  **Answer:** (x+7)(x−5) — also accepts: (x-5)(x+7)  
  *Hint/model:* p+q = 2, pq = −35 → 7 and −5  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise 25 − x².  
  **Answer:** (5+x)(5−x) — also accepts: (5-x)(5+x)  
  *Hint/model:* Difference of two squares: 5² − x²  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise ab + 3a + 2b + 6.  
  **Answer:** (a+2)(b+3) — also accepts: (b+3)(a+2)  
  *Hint/model:* a(b+3) + 2(b+3) = (a+2)(b+3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise fully: 4x² − 36.  
  **Answer:** 4(x+3)(x−3) — also accepts: 4(x-3)(x+3)  
  *Hint/model:* 4(x² − 9) = 4(x+3)(x−3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[C]** A rectangle has area x² − x − 30. Write its length and width as binomials.  
  **Answer:** (x−6)(x+5) — also accepts: (x+5)(x-6)  
  *Hint/model:* p+q = −1, pq = −30 → −6 and 5  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[C]** Factorise x² − 10x + 25, and hence find the value of x that makes it zero.  
  **Answer:** 5 — also accepts: x=5  
  *Hint/model:* (x−5)² = 0 when x = 5  
  *Checked by:* sympy exact value
- **[D]** Factorise fully: 2x³ − 18x.  
  **Answer:** 2x(x+3)(x−3) — also accepts: 2x(x-3)(x+3)  
  *Hint/model:* 2x(x² − 9) = 2x(x+3)(x−3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[D]** Factorise (x + 1)² − 16.  
  **Answer:** (x+5)(x−3) — also accepts: (x-3)(x+5)  
  *Hint/model:* Difference of squares: (x+1+4)(x+1−4) = (x+5)(x−3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[A]** Factorise 8m²n + 12mn².  
  **Answer:** 4mn(2m+3n) *(Ch 10 review and problem-solving style)* — also accepts: 4mn(3n+2m)  
  *Hint/model:* HCF is 4mn: 4mn(2m + 3n)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise x² − 4x − 45.  
  **Answer:** (x−9)(x+5) *(Ch 10 review and problem-solving style)* — also accepts: (x+5)(x-9)  
  *Hint/model:* Two numbers with product −45 and sum −4: −9 and 5  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise 25a² − 36b².  
  **Answer:** (5a−6b)(5a+6b) *(Ch 10 review and problem-solving style)* — also accepts: (5a+6b)(5a-6b)  
  *Hint/model:* Difference of two squares: (5a)² − (6b)²  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[C]** A rectangle has area (x² + 9x + 20) cm² and width (x + 4) cm. Write an expression for its perimeter.  
  **Answer:** 4x+18 *(Ch 10 review and problem-solving style)* — also accepts: 18+4x  
  *Hint/model:* x² + 9x + 20 = (x + 4)(x + 5), so the length is x + 5. P = 2(x + 4) + 2(x + 5) = 4x + 18  
  *Checked by:* sympy simplify(answer − expected) = 0

## Chapter 5
- **[A]** Solve 5x + 4 = 29.  
  **Answer:** 5 — also accepts: x=5  
  *Hint/model:* 5x = 25; x = 5  
  *Checked by:* sympy exact value
- **[A]** Solve 7 − 2x = 15.  
  **Answer:** −4 — also accepts: x=−4, x = -4  
  *Hint/model:* −2x = 8; x = −4  
  *Checked by:* sympy exact value
- **[B]** Solve 4(x + 3) = 2x + 18.  
  **Answer:** 3 — also accepts: x=3  
  *Hint/model:* 4x + 12 = 2x + 18; 2x = 6; x = 3  
  *Checked by:* sympy exact value
- **[B]** Solve (3x − 1)/4 = 5.  
  **Answer:** 7 — also accepts: x=7  
  *Hint/model:* 3x − 1 = 20; 3x = 21; x = 7  
  *Checked by:* sympy exact value
- **[B]** Solve 5 − 3x ≥ 11.  
  **Answer:** x≤−2 — also accepts: x ≤ -2, x<=-2  
  *Hint/model:* −3x ≥ 6; divide by −3 and flip: x ≤ −2  
  *Checked by:* sympy solve_univariate_inequality
- **[B]** Solve 2(x − 5) − 3(x + 1) = 0.  
  **Answer:** −13 — also accepts: x=−13, x = -13  
  *Hint/model:* 2x − 10 − 3x − 3 = 0; −x − 13 = 0; x = −13  
  *Checked by:* sympy exact value
- **[C]** Jo is 3 times as old as her brother. In 5 years their ages will add to 42. How old is Jo now?  
  **Answer:** 24 — also accepts: 24 years  
  *Hint/model:* Brother b, Jo 3b: (3b+5) + (b+5) = 42; 4b = 32; b = 8; Jo is 24  
  *Checked by:* sympy exact value
- **[C]** A taxi charges $4 flagfall plus $2.50 per km. A trip cost $39. How many km was the trip?  
  **Answer:** 14 — also accepts: 14 km  
  *Hint/model:* 4 + 2.5k = 39; 2.5k = 35; k = 14  
  *Checked by:* sympy exact value
- **[D]** Solve (x + 2)/5 − (x − 4)/3 = 2.  
  **Answer:** −2 — also accepts: x=−2, x = -2  
  *Hint/model:* LCD 15: 3(x+2) − 5(x−4) = 30; 3x + 6 − 5x + 20 = 30; −2x = 4; x = −2  
  *Checked by:* sympy exact value
- **[D]** Find the largest integer x that satisfies 3(x − 2) < x + 7.  
  **Answer:** 6 — also accepts: x=6  
  *Hint/model:* 3x − 6 < x + 7; 2x < 13; x < 6.5, so the largest integer is 6  
  *Checked by:* sympy exact value
- **[B]** Solve 3(2x − 5) = 2(x + 7) + 1.  
  **Answer:** 7.5 *(Ch 10 review and problem-solving style)* — also accepts: x=7.5, 15/2, x=15/2  
  *Hint/model:* 6x − 15 = 2x + 15; 4x = 30; x = 7.5  
  *Checked by:* sympy exact value
- **[B]** Solve 1 − 4x ≥ 17.  
  **Answer:** x≤−4 *(Ch 10 review and problem-solving style)* — also accepts: x ≤ -4, x<=-4  
  *Hint/model:* −4x ≥ 16; divide by −4 and flip: x ≤ −4  
  *Checked by:* sympy solve_univariate_inequality
- **[C]** A father is four times as old as his son. In 6 years he will be three times as old as his son. How old is the father now?  
  **Answer:** 48 *(Ch 10 review and problem-solving style)* — also accepts: 48 years  
  *Hint/model:* Son s, father 4s: 4s + 6 = 3(s + 6); s = 12; father = 48  
  *Checked by:* sympy exact value
- **[D]** Two cars leave a town 30 minutes apart on the same road. The first averages 75 km/h and the second 90 km/h. How far from the town (in km) does the second car catch the first?  
  **Answer:** 225 *(Ch 10 review and problem-solving style)* — also accepts: 225 km  
  *Hint/model:* After t hours for the first car: 75t = 90(t − 0.5); 15t = 45; t = 3; distance = 225 km  
  *Checked by:* sympy exact value

## Chapter 6
- **[A]** Using P = 2(l + w), find P when l = 12 and w = 7.  
  **Answer:** 38 — also accepts: 38 cm  
  *Hint/model:* P = 2(12 + 7) = 2 × 19 = 38  
  *Checked by:* sympy exact value
- **[A]** Using A = πr², find A when r = 10. (Use π ≈ 3.14.)  
  **Answer:** 314 — also accepts: 314 cm²  
  *Hint/model:* A = 3.14 × 100 = 314  
  *Checked by:* sympy exact value
- **[A]** Make b the subject of P = a + b + c.  
  **Answer:** b=P−a−c — also accepts: P-a-c  
  *Hint/model:* Subtract a and c from both sides: b = P − a − c  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[A]** Using F = 9C/5 + 32, find F when C = 25.  
  **Answer:** 77 — also accepts: 77°  
  *Hint/model:* F = 9 × 25/5 + 32 = 45 + 32 = 77  
  *Checked by:* sympy exact value
- **[B]** Make h the subject of V = lwh.  
  **Answer:** h=V/(lw) — also accepts: V/(lw), V/lw  
  *Hint/model:* Divide both sides by lw: h = V/(lw)  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Using V = ⅓πr²h, find V when r = 3 and h = 7 (in terms of π).  
  **Answer:** 21π — also accepts: 21π cm³  
  *Hint/model:* V = ⅓ × π × 9 × 7 = 21π  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Make C the subject of F = 9C/5 + 32.  
  **Answer:** C=5(F−32)/9 — also accepts: 5(F-32)/9, (5F-160)/9  
  *Hint/model:* F − 32 = 9C/5; 5(F − 32) = 9C; C = 5(F − 32)/9  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** Hiring a hall costs C = 200 + 15n dollars for n guests. How many guests were there if the cost was $725?  
  **Answer:** 35 — also accepts: n=35, 35 guests  
  *Hint/model:* 200 + 15n = 725; 15n = 525; n = 35  
  *Checked by:* sympy exact value
- **[C]** Make r the subject of I = Prt.  
  **Answer:** r=I/(Pt) — also accepts: I/(Pt), I/Pt  
  *Hint/model:* Divide both sides by Pt: r = I/(Pt)  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[D]** Make x the subject of y = (x + 3)/(x − 2).  
  **Answer:** x=(2y+3)/(y−1) — also accepts: (2y+3)/(y-1)  
  *Hint/model:* y(x − 2) = x + 3; xy − 2y = x + 3; xy − x = 2y + 3; x(y − 1) = 2y + 3; x = (2y + 3)/(y − 1)  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[D]** Using A = P(1 + r)ⁿ, find A when P = 1000, r = 0.1 and n = 2.  
  **Answer:** 1210 — also accepts: $1210, $1,210  
  *Hint/model:* A = 1000 × 1.1² = 1000 × 1.21 = 1210  
  *Checked by:* sympy exact value
- **[A]** Use s = ut + ½at² to find s when u = 3, a = 10 and t = 4.  
  **Answer:** 92 *(Ch 10 review and problem-solving style)* — also accepts: s=92  
  *Hint/model:* s = 3(4) + ½(10)(16) = 12 + 80 = 92  
  *Checked by:* sympy exact value
- **[B]** Make n the subject of l = a + (n − 1)d.  
  **Answer:** n=(l−a)/d+1 *(Ch 10 review and problem-solving style)* — also accepts: (l-a)/d+1, n=(l-a+d)/d  
  *Hint/model:* l − a = (n − 1)d; n − 1 = (l − a)/d; n = (l − a)/d + 1  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** Petrol costs R dollars per litre. The cost of V litres is C = RV dollars. Find C when V = 45 and R = 1.96.  
  **Answer:** 88.2 *(Ch 10 review and problem-solving style)* — also accepts: $88.20, 88.20, C=88.2  
  *Hint/model:* C = 1.96 × 45 = $88.20  
  *Checked by:* sympy exact value
- **[D]** Given 1/f = 1/u + 1/v, find v when f = 6 and u = 10.  
  **Answer:** 15 *(Ch 10 review and problem-solving style)* — also accepts: v=15  
  *Hint/model:* 1/v = 1/6 − 1/10 = 5/30 − 3/30 = 2/30 = 1/15, so v = 15  
  *Checked by:* sympy exact value

## Chapter 7
- **[A]** Which congruence test shows these two triangles are congruent: all three pairs of matching sides are equal? *(reworded 2026-12-07 with its figure; was “Which congruence test: all three pairs of matching sides are equal?”)*  
  **Answer:** SSS — also accepts: sss  
  *Hint/model:* Side-Side-Side  
  *Checked by:* script comparison
- **[A]** In a parallelogram, one angle is 125°. Find an adjacent angle.  
  **Answer:** 55° — also accepts: 55  
  *Hint/model:* Adjacent angles in a parallelogram are supplementary: 180° − 125° = 55°  
  *Checked by:* sympy exact value
- **[A]** How many lines of symmetry does a rhombus that is not a square have?  
  **Answer:** 2 — also accepts: two  
  *Hint/model:* The two diagonals are its lines of symmetry  
  *Checked by:* sympy exact value
- **[B]** In parallelogram PQRS, ∠P = 3x° and ∠Q = (x + 20)°. Find x.  
  **Answer:** 40 — also accepts: x=40  
  *Hint/model:* Adjacent angles are supplementary: 3x + x + 20 = 180; 4x = 160; x = 40  
  *Checked by:* sympy exact value
- **[B]** A rhombus has side 13 cm and one diagonal 24 cm. Find the other diagonal.  
  **Answer:** 10 — also accepts: 10 cm  
  *Hint/model:* Diagonals bisect at right angles: half-diagonals 12 and √(169 − 144) = 5, so the other diagonal is 10 cm  
  *Checked by:* sympy exact value
- **[B]** The diagonals of rectangle ABCD meet at M. If AC = 18 cm, find BM.  
  **Answer:** 9 — also accepts: 9 cm  
  *Hint/model:* Diagonals of a rectangle are equal and bisect each other: BM = 18 ÷ 2 = 9 cm  
  *Checked by:* sympy exact value
- **[B]** In △ABC and △DEF: ∠A = ∠D, ∠B = ∠E and BC = EF. State the congruence test.  
  **Answer:** AAS — also accepts: aas  
  *Hint/model:* Two angles and a matching side: AAS  
  *Checked by:* script comparison
- **[B]** The diagonals of a parallelogram are 14 cm and 20 cm long. How far is the intersection point from each end of the longer diagonal?  
  **Answer:** 10 — also accepts: 10 cm  
  *Hint/model:* The diagonals of a parallelogram bisect each other: 20 ÷ 2 = 10 cm  
  *Checked by:* sympy exact value
- **[C]** ABCD is a rectangle with AB = 15 cm and BC = 8 cm. Find the length of diagonal AC.  
  **Answer:** 17 — also accepts: 17 cm  
  *Hint/model:* ∠B = 90°: AC² = 225 + 64 = 289; AC = 17 cm  
  *Checked by:* sympy exact value
- **[C]** ABCD is a parallelogram. Prove that its opposite angles are equal, that is ∠B = ∠D and ∠A = ∠C (outline the proof). *(reworded 2026-12-06; was “Prove that the opposite angles of a parallelogram are equal”)*  
  **Answer:** proved — also accepts: —  
  *Hint/model:* Draw diagonal AC. AB ∥ DC, so ∠BAC = ∠DCA (alternate angles). AD ∥ BC, so ∠DAC = ∠BCA (alternate angles). AC is common, so △ABC ≅ △CDA (AAS). Hence ∠B = ∠D. Using diagonal BD in the same way gives ∠A = ∠C.  
  *Checked by:* model proof (self-marked, not auto-checked)
- **[C]** A rhombus has diagonals 10 cm and 24 cm. Find its side length.  
  **Answer:** 13 — also accepts: 13 cm  
  *Hint/model:* Half-diagonals 5 and 12 meet at right angles: side = √(25 + 144) = 13 cm  
  *Checked by:* sympy exact value
- **[D]** The diagonals of rhombus ABCD meet at M. Prove that the diagonals are perpendicular (outline the proof). *(reworded 2026-12-06; was “Prove that the diagonals of a rhombus are perpendicular”)*  
  **Answer:** proved — also accepts: —  
  *Hint/model:* Let the diagonals of rhombus ABCD meet at M. AB = AD (all sides of a rhombus are equal), BM = DM (the diagonals of a parallelogram bisect each other) and AM is common, so △ABM ≅ △ADM (SSS). Hence ∠AMB = ∠AMD. These angles add to 180°, so each is 90°.  
  *Checked by:* model proof (self-marked, not auto-checked)
- **[D]** In parallelogram ABCD, ∠DAB is twice ∠ABC. Find ∠ABC.  
  **Answer:** 60° — also accepts: 60  
  *Hint/model:* ∠DAB + ∠ABC = 180° (co-interior): 2θ + θ = 180°; θ = 60°  
  *Checked by:* sympy exact value
- **[A]** Two angles are supplementary and one is 38° larger than the other: call them x° and (x + 38)°. Find the smaller angle. *(reworded 2026-12-07 so the figure's labels come from the text)*  
  **Answer:** 71 *(Ch 10 review and problem-solving style)* — also accepts: 71°  
  *Hint/model:* x + (x + 38) = 180; 2x = 142; x = 71°  
  *Checked by:* sympy exact value
- **[B]** In a parallelogram, two adjacent angles are (3x + 10)° and (2x − 5)°. Find x.  
  **Answer:** 35 *(Ch 10 review and problem-solving style)* — also accepts: x=35  
  *Hint/model:* Adjacent angles of a parallelogram are co-interior, so they add to 180°: 5x + 5 = 180; x = 35  
  *Checked by:* sympy exact value
- **[D]** In parallelogram ABCD, E is the midpoint of AB and F is the midpoint of CD. Prove that AECF is a parallelogram (outline the proof).  
  **Answer:** proved *(Ch 10 review and problem-solving style)* — also accepts: —  
  *Hint/model:* AB ∥ DC, so AE ∥ FC. AB = DC (opposite sides of a parallelogram), so AE = ½AB = ½DC = FC. A quadrilateral with one pair of opposite sides equal and parallel is a parallelogram, so AECF is a parallelogram.  
  *Checked by:* model proof (self-marked, not auto-checked)

## Chapter 8
- **[A]** Evaluate 5⁻² as a fraction.  
  **Answer:** 1/25 — also accepts: 0.04  
  *Hint/model:* 5⁻² = 1/5² = 1/25  
  *Checked by:* sympy exact value
- **[A]** Simplify (a²)⁵ × a.  
  **Answer:** a¹¹ — also accepts: a^11  
  *Hint/model:* a¹⁰ × a¹ = a¹¹  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Simplify (4x³y)².  
  **Answer:** 16x⁶y² — also accepts: 16x^6y^2  
  *Hint/model:* 4² × x⁶ × y² = 16x⁶y²  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Simplify 12a⁷b³ ÷ 4a²b³.  
  **Answer:** 3a⁵ — also accepts: 3a^5  
  *Hint/model:* 12 ÷ 4 = 3; a⁷⁻² = a⁵; b³⁻³ = b⁰ = 1  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Evaluate 3⁴ ÷ 3⁶ as a fraction.  
  **Answer:** 1/9 — also accepts: 3^-2  
  *Hint/model:* 3⁴⁻⁶ = 3⁻² = 1/9  
  *Checked by:* sympy exact value
- **[B]** Simplify (5x⁰)².  
  **Answer:** 25 — also accepts: 25  
  *Hint/model:* x⁰ = 1, so (5)² = 25  
  *Checked by:* sympy exact value
- **[C]** Write (2/3)⁻² as a fraction.  
  **Answer:** 9/4 — also accepts: 2.25  
  *Hint/model:* (2/3)⁻² = (3/2)² = 9/4  
  *Checked by:* sympy exact value
- **[C]** Find n if 3ⁿ = 81 × 3.  
  **Answer:** 5 — also accepts: n=5  
  *Hint/model:* 81 × 3 = 3⁴ × 3¹ = 3⁵, so n = 5  
  *Checked by:* sympy exact value
- **[D]** Simplify (x²y⁻¹)³ ÷ (xy²)⁻¹, with positive indices.  
  **Answer:** x⁷/y — also accepts: x^7/y  
  *Hint/model:* x⁶y⁻³ × xy² = x⁷y⁻¹ = x⁷/y  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[D]** Solve 4ˣ = 32.  
  **Answer:** 5/2 — also accepts: 2.5, x=5/2, x=2.5  
  *Hint/model:* 2²ˣ = 2⁵, so 2x = 5 and x = 5/2  
  *Checked by:* sympy exact value
- **[A]** Evaluate 27^(2/3) without a calculator.  
  **Answer:** 9 *(Ch 10 review and problem-solving style)* — also accepts: 9  
  *Hint/model:* 27^(1/3) = 3; 3² = 9  
  *Checked by:* sympy exact value
- **[B]** Simplify (2a³b)⁴ ÷ (4a⁵b²).  
  **Answer:** 4a⁷b² *(Ch 10 review and problem-solving style)* — also accepts: 4a^7b^2  
  *Hint/model:* (2a³b)⁴ = 16a¹²b⁴; 16a¹²b⁴ ÷ 4a⁵b² = 4a⁷b²  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Simplify (3x⁻²y)⁻³, writing the answer with positive indices.  
  **Answer:** x⁶/(27y³) *(Ch 10 review and problem-solving style)* — also accepts: x^6/(27y^3), x^6/27y^3  
  *Hint/model:* (3x⁻²y)⁻³ = 3⁻³x⁶y⁻³ = x⁶/(27y³)  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** Light travels at about 3 × 10⁸ m/s. The Sun is about 1.5 × 10¹¹ m from Earth. How many seconds does sunlight take to reach Earth?  
  **Answer:** 500 *(Ch 10 review and problem-solving style)* — also accepts: 500 s, 5×10², 5x10^2  
  *Hint/model:* t = d ÷ v = (1.5 × 10¹¹) ÷ (3 × 10⁸) = 0.5 × 10³ = 500 s  
  *Checked by:* sympy exact value

## Chapter 9
- **[A]** A 6 cm line is enlarged by scale factor 2.5. How long is the image?  
  **Answer:** 15 — also accepts: 15 cm  
  *Hint/model:* 6 × 2.5 = 15 cm  
  *Checked by:* sympy exact value
- **[A]** A map has scale 1 : 50 000. A road is 6 cm long on the map. How long is it in km?  
  **Answer:** 3 — also accepts: 3 km  
  *Hint/model:* 6 × 50 000 = 300 000 cm = 3 km  
  *Checked by:* sympy exact value
- **[A]** Two similar solids have side scale factor 2. What is the ratio of their volumes (large : small)?  
  **Answer:** 8:1 — also accepts: 8, 8 : 1  
  *Hint/model:* Volume ratio = k³ = 2³ = 8  
  *Checked by:* script comparison
- **[B]** △ABC ~ △DEF with AB = 6, DE = 9 and BC = 8. Find EF.  
  **Answer:** 12 — also accepts: EF=12  
  *Hint/model:* k = 9/6 = 1.5; EF = 8 × 1.5 = 12  
  *Checked by:* sympy exact value
- **[B]** △PQR ~ △XYZ with PQ = 10, XY = 4 and QR = 15. Find YZ.  
  **Answer:** 6 — also accepts: YZ=6  
  *Hint/model:* k = 4/10 = 0.4; YZ = 15 × 0.4 = 6  
  *Checked by:* sympy exact value
- **[B]** Two similar rectangles have areas 9 cm² and 36 cm². What is the scale factor of their sides (small to large)?  
  **Answer:** 2 — also accepts: k=2, 1:2  
  *Hint/model:* Area ratio 36/9 = 4 = k², so k = 2  
  *Checked by:* sympy exact value
- **[B]** Two similar figures have scale factor 3/2. The smaller has perimeter 20 cm. Find the perimeter of the larger.  
  **Answer:** 30 — also accepts: 30 cm  
  *Hint/model:* Perimeters scale by k: 20 × 3/2 = 30 cm  
  *Checked by:* sympy exact value
- **[B]** In the diagram, D is on AB and E is on AC of △ABC, with DE ∥ BC. AD = 3, DB = 6 and DE = 5. Find BC. *(reworded 2026-12-07; the question now shows a figure)*  
  **Answer:** 15 — also accepts: BC=15  
  *Hint/model:* △ADE ~ △ABC with k = AB/AD = 9/3 = 3; BC = 5 × 3 = 15  
  *Checked by:* sympy exact value
- **[B]** Two similar triangles have areas 20 cm² and 45 cm². A side of the smaller is 4 cm. Find the matching side of the larger.  
  **Answer:** 6 — also accepts: 6 cm  
  *Hint/model:* k² = 45/20 = 9/4, so k = 3/2; side = 4 × 3/2 = 6 cm  
  *Checked by:* sympy exact value
- **[C]** A 10 cm × 15 cm photo is enlarged so that the shorter side becomes 25 cm. Find the new longer side.  
  **Answer:** 37.5 — also accepts: 37.5 cm  
  *Hint/model:* k = 25/10 = 2.5; 15 × 2.5 = 37.5 cm  
  *Checked by:* sympy exact value
- **[C]** A ramp rises 1.2 m over a horizontal run of 4 m. A similar smaller ramp has a run of 2.5 m. How high does it rise?  
  **Answer:** 0.75 — also accepts: 0.75 m  
  *Hint/model:* k = 2.5/4; rise = 1.2 × 2.5/4 = 0.75 m  
  *Checked by:* sympy exact value
- **[C]** A pool is drawn at scale 1 : 250. On the plan it is 10 cm long. How long is the real pool in metres?  
  **Answer:** 25 — also accepts: 25 m  
  *Hint/model:* 10 × 250 = 2500 cm = 25 m  
  *Checked by:* sympy exact value
- **[D]** Two similar jugs have heights 8 cm and 12 cm. The smaller holds 1.6 L. How much does the larger hold?  
  **Answer:** 5.4 — also accepts: 5.4 L  
  *Hint/model:* k = 12/8 = 1.5; volume × k³ = 1.6 × 3.375 = 5.4 L  
  *Checked by:* sympy exact value
- **[D]** In the diagram, D is on AB and E is on AC of △ABC, with DE ∥ BC. AD = 4 and AB = 10. The area of the shaded △ADE is 8 cm². Find the area of △ABC. *(reworded 2026-12-07; the question now shows a figure)*  
  **Answer:** 50 — also accepts: 50 cm²  
  *Hint/model:* k = 10/4 = 2.5; area × k² = 8 × 6.25 = 50 cm²  
  *Checked by:* sympy exact value
- **[A]** A 1.5 m post casts a 2 m shadow at the same time as a tree casts a 14 m shadow. How tall is the tree?  
  **Answer:** 10.5 *(Ch 10 review and problem-solving style)* — also accepts: 10.5 m  
  *Hint/model:* Scale factor 14 ÷ 2 = 7; 1.5 × 7 = 10.5 m  
  *Checked by:* sympy exact value
- **[B]** △ABC is similar to △PQR, with AB = 6 cm, BC = 9 cm and PQ = 10 cm. Find QR.  
  **Answer:** 15 *(Ch 10 review and problem-solving style)* — also accepts: 15 cm  
  *Hint/model:* Scale factor 10/6; QR = 9 × 10/6 = 15 cm  
  *Checked by:* sympy exact value
- **[C]** A girl 1.6 m tall stands 4 m from a lamp post. The ray of light from the top of the lamp post passes over her head to the tip of her 1 m shadow. How tall is the lamp post? *(reworded 2026-12-07 with its figure; was “The tip of her 1 m shadow is exactly at the tip of the lamp post's shadow.”)*  
  **Answer:** 8 *(Ch 10 review and problem-solving style)* — also accepts: 8 m  
  *Hint/model:* The lamp post's shadow is 4 + 1 = 5 m. Similar triangles: h/5 = 1.6/1, so h = 8 m  
  *Checked by:* sympy exact value
- **[D]** A straight ramp rises 1.5 m over a horizontal distance of 6 m. A vertical support stands under the ramp, 2 m (horizontally) from the bottom end of the ramp. How tall is the support? *(reworded 2026-12-06: “bottom end”)*  
  **Answer:** 0.5 *(Ch 10 review and problem-solving style)* — also accepts: 0.5 m, 1/2  
  *Hint/model:* Similar triangles: h/2 = 1.5/6, so h = 0.5 m  
  *Checked by:* sympy exact value

## Chapter 11
- **[A]** Find the gradient of the line through (1,2) and (4,11).  
  **Answer:** 3 — also accepts: m=3  
  *Hint/model:* m = (11 − 2)/(4 − 1) = 9/3 = 3  
  *Checked by:* sympy exact value
- **[A]** Find the midpoint of (−2,5) and (6,−1).  
  **Answer:** (2,2) — also accepts: 2,2  
  *Hint/model:* M = ((−2+6)/2, (5−1)/2) = (2,2)  
  *Checked by:* script comparison
- **[A]** Find the distance between (1,1) and (7,9).  
  **Answer:** 10 — also accepts: 10 units  
  *Hint/model:* d = √(6² + 8²) = √100 = 10  
  *Checked by:* sympy exact value
- **[B]** Find the equation of the line with gradient 4 and y-intercept −3.  
  **Answer:** y=4x−3 — also accepts: y = 4x - 3  
  *Hint/model:* y = mx + b with m = 4, b = −3  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Find the gradient of the line 3x + 2y = 12.  
  **Answer:** −3/2 — also accepts: -1.5, m=-3/2  
  *Hint/model:* 2y = −3x + 12; y = −3x/2 + 6, so m = −3/2  
  *Checked by:* sympy exact value
- **[B]** Find the x-intercept of y = 2x − 8.  
  **Answer:** 4 — also accepts: x=4, (4,0)  
  *Hint/model:* Set y = 0: 2x = 8; x = 4  
  *Checked by:* sympy exact value
- **[B]** Are the lines y = 3x + 1 and y = 3x − 5 parallel? (yes/no)  
  **Answer:** yes — also accepts: parallel  
  *Hint/model:* Both have gradient 3, so yes  
  *Checked by:* script comparison
- **[B]** Find the distance between (−3,2) and (2,−10).  
  **Answer:** 13 — also accepts: 13 units  
  *Hint/model:* d = √(5² + 12²) = √169 = 13  
  *Checked by:* sympy exact value
- **[C]** The line through (2,k) and (5,11) has gradient 3. Find k.  
  **Answer:** 2 — also accepts: k=2  
  *Hint/model:* (11 − k)/(5 − 2) = 3; 11 − k = 9; k = 2  
  *Checked by:* sympy exact value
- **[C]** Find the equation of the line through (0,4) that is parallel to y = −2x + 7.  
  **Answer:** y=−2x+4 — also accepts: y = -2x + 4  
  *Hint/model:* Parallel, so m = −2; it passes through (0,4), so b = 4  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** A(−1,3) and B(5,7) are the ends of a diameter of a circle. Find the centre.  
  **Answer:** (2,5) — also accepts: 2,5  
  *Hint/model:* Centre = midpoint = ((−1+5)/2, (3+7)/2) = (2,5)  
  *Checked by:* script comparison
- **[D]** Find the point where the lines y = 3x − 2 and y = −x + 6 meet.  
  **Answer:** (2,4) — also accepts: 2,4, x=2, y=4  
  *Hint/model:* 3x − 2 = −x + 6; 4x = 8; x = 2; y = 4  
  *Checked by:* script comparison
- **[D]** Find the perimeter of the triangle with vertices A(0,0), B(8,0) and C(0,6).  
  **Answer:** 24 — also accepts: 24 units  
  *Hint/model:* AB = 8, AC = 6, BC = √(64 + 36) = 10; perimeter = 24  
  *Checked by:* sympy exact value
- **[A]** Find the distance between (−3, 4) and (5, −2).  
  **Answer:** 10 *(Ch 20 review and problem-solving style)* — also accepts: 10 units  
  *Hint/model:* d² = 8² + 6² = 100; d = 10  
  *Checked by:* sympy exact value
- **[B]** Find the equation of the line through (2, −1) that is perpendicular to y = 4x + 3.  
  **Answer:** y=−x/4−1/2 *(Ch 20 review and problem-solving style)* — also accepts: y=-0.25x-0.5, y=-(1/4)x-1/2  
  *Hint/model:* Perpendicular gradient −1/4. y + 1 = −¼(x − 2), so y = −x/4 − 1/2  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** A is (−2, 0), B is (0, 4) and C is (8, 0). Find the gradient of BC.  
  **Answer:** −1/2 *(Ch 20 review and problem-solving style)* — also accepts: -0.5  
  *Hint/model:* m = (0 − 4)/(8 − 0) = −1/2  
  *Checked by:* sympy exact value
- **[D]** A is (−2, 0), B is (0, 4) and C is (8, 0). Find the area of triangle ABC.  
  **Answer:** 20 *(Ch 20 review and problem-solving style)* — also accepts: 20 square units, 20 units²  
  *Hint/model:* Base AC = 10 on the x-axis, height 4 (B's y-value). Area = ½ × 10 × 4 = 20  
  *Checked by:* sympy exact value

## Chapter 12
- **[A]** A spinner has 8 equal sectors numbered 1 to 8. Find P(a multiple of 3).  
  **Answer:** 1/4 — also accepts: 2/8, 0.25  
  *Hint/model:* Multiples of 3: {3, 6}; P = 2/8 = 1/4  
  *Checked by:* sympy exact value
- **[A]** A letter is chosen at random from the word MATHS. Find P(a vowel).  
  **Answer:** 1/5 — also accepts: 0.2  
  *Hint/model:* One vowel (A) out of 5 letters  
  *Checked by:* sympy exact value
- **[A]** P(win) = 3/7. Find P(not win).  
  **Answer:** 4/7 — also accepts: 4/7  
  *Hint/model:* 1 − 3/7 = 4/7  
  *Checked by:* sympy exact value
- **[B]** Two coins are tossed. Find P(exactly one head).  
  **Answer:** 1/2 — also accepts: 2/4, 0.5  
  *Hint/model:* HT and TH: 2 out of 4  
  *Checked by:* sympy exact value
- **[B]** A die is rolled twice. Find P(the total is 9).  
  **Answer:** 1/9 — also accepts: 4/36  
  *Hint/model:* (3,6), (4,5), (5,4), (6,3): 4 out of 36  
  *Checked by:* sympy exact value
- **[B]** A bag has 3 red and 7 white balls. Two are drawn with replacement. Find P(both red).  
  **Answer:** 9/100 — also accepts: 0.09  
  *Hint/model:* 3/10 × 3/10 = 9/100  
  *Checked by:* sympy exact value
- **[B]** A card is drawn from a standard deck of 52. Find P(a red king).  
  **Answer:** 1/26 — also accepts: 2/52  
  *Hint/model:* There are 2 red kings: 2/52 = 1/26  
  *Checked by:* sympy exact value
- **[B]** A and B are mutually exclusive, with P(A) = 0.15 and P(B) = 0.73. Find P(A or B).  
  **Answer:** 0.88 — also accepts: 22/25  
  *Hint/model:* Mutually exclusive, so add: 0.15 + 0.73 = 0.88  
  *Checked by:* sympy exact value
- **[C]** In a class of 30, 16 play soccer, 10 play tennis and 4 play both. A student is chosen at random. Find P(plays neither).  
  **Answer:** 4/15 — also accepts: 8/30  
  *Hint/model:* Soccer or tennis: 16 + 10 − 4 = 22; neither: 8; P = 8/30 = 4/15  
  *Checked by:* sympy exact value
- **[C]** A box has 5 good and 2 faulty bulbs. Two are taken without replacement. Find P(both good).  
  **Answer:** 10/21 — also accepts: 20/42  
  *Hint/model:* 5/7 × 4/6 = 20/42 = 10/21  
  *Checked by:* sympy exact value
- **[C]** A die is rolled and a coin is tossed. Find P(a 6 and a head).  
  **Answer:** 1/12 — also accepts: 1/12  
  *Hint/model:* 1/6 × 1/2 = 1/12  
  *Checked by:* sympy exact value
- **[D]** A bag has 4 red and 3 blue marbles. Three are drawn without replacement. Find P(all three are red).  
  **Answer:** 4/35 — also accepts: 24/210  
  *Hint/model:* 4/7 × 3/6 × 2/5 = 24/210 = 4/35  
  *Checked by:* sympy exact value
- **[D]** P(A) = 0.5, P(B) = 0.48 and P(A∪B) = 0.7. Find P(A∩B).  
  **Answer:** 0.28 — also accepts: 7/25  
  *Hint/model:* P(A∩B) = P(A) + P(B) − P(A∪B) = 0.5 + 0.48 − 0.7 = 0.28  
  *Checked by:* sympy exact value
- **[A]** A letter is chosen at random from the word PROBLEM. Find the probability that it is a vowel.  
  **Answer:** 2/7 *(Ch 20 review and problem-solving style)* — also accepts: 2/7  
  *Hint/model:* 7 letters; vowels O and E: 2/7  
  *Checked by:* sympy exact value
- **[B]** Cards numbered 1 to 30 are shuffled and one is chosen. Find the probability that it is odd and a multiple of 3.  
  **Answer:** 1/6 *(Ch 20 review and problem-solving style)* — also accepts: 5/30  
  *Hint/model:* 3, 9, 15, 21, 27: 5 cards out of 30 = 1/6  
  *Checked by:* sympy exact value
- **[C]** A card is drawn from a standard pack of 52, returned, and a second card is drawn. Find the probability that both cards are the same suit.  
  **Answer:** 1/4 *(Ch 20 review and problem-solving style)* — also accepts: 0.25  
  *Hint/model:* Whatever the first suit, the second card matches it with probability 13/52 = 1/4  
  *Checked by:* sympy exact value
- **[D]** In a group of 120 students, 45 play tennis, 50 play cricket and 40 play neither. One student is chosen at random. Find the probability that the student plays both.  
  **Answer:** 1/8 *(Ch 20 review and problem-solving style)* — also accepts: 15/120, 0.125  
  *Hint/model:* 120 − 40 = 80 play at least one. 45 + 50 − both = 80, so both = 15. P = 15/120 = 1/8  
  *Checked by:* sympy exact value

## Chapter 13
- **[A]** Find cos 60° as an exact value.  
  **Answer:** 1/2 — also accepts: 0.5  
  *Hint/model:* cos 60° = 1/2  
  *Checked by:* sympy exact value
- **[A]** In a right-angled triangle, an angle is 40° and the hypotenuse is 12 cm. Find the side adjacent to the 40° angle (2 d.p.).  
  **Answer:** 9.19 — also accepts: 9.19 cm  
  *Hint/model:* Adj = 12 cos 40° ≈ 9.19 cm  
  *Checked by:* sympy value rounded to the stated d.p.
- **[A]** In a right-angled triangle, an angle is 35° and the adjacent side is 8 cm. Find the opposite side (2 d.p.).  
  **Answer:** 5.60 — also accepts: 5.6, 5.60 cm  
  *Hint/model:* Opp = 8 tan 35° ≈ 5.60 cm  
  *Checked by:* sympy value rounded to the stated d.p.
- **[A]** Find sin 45° as an exact value.  
  **Answer:** √2/2 — also accepts: 1/√2, 0.707  
  *Hint/model:* sin 45° = 1/√2 = √2/2  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Find θ to the nearest degree if tan θ = 1.5.  
  **Answer:** 56° — also accepts: 56  
  *Hint/model:* θ = tan⁻¹(1.5) ≈ 56.3° ≈ 56°  
  *Checked by:* sympy value rounded to the stated d.p.
- **[B]** A kite string 40 m long makes an angle of 52° with the ground. How high is the kite (1 d.p.)?  
  **Answer:** 31.5 — also accepts: 31.5 m  
  *Hint/model:* h = 40 sin 52° ≈ 31.5 m  
  *Checked by:* sympy value rounded to the stated d.p.
- **[B]** From 30 m away on level ground, the angle of elevation to the top of a tree is 38°. How tall is the tree (1 d.p.)?  
  **Answer:** 23.4 — also accepts: 23.4 m  
  *Hint/model:* h = 30 tan 38° ≈ 23.4 m  
  *Checked by:* sympy value rounded to the stated d.p.
- **[B]** A right-angled triangle has adjacent side 7 and hypotenuse 10. Find the angle θ (1 d.p.).  
  **Answer:** 45.6° — also accepts: 45.6  
  *Hint/model:* cos θ = 0.7; θ = cos⁻¹(0.7) ≈ 45.6°  
  *Checked by:* sympy value rounded to the stated d.p.
- **[C]** A boat is 200 m from the foot of a 60 m cliff. Find the angle of depression from the top of the cliff to the boat (1 d.p.).  
  **Answer:** 16.7° — also accepts: 16.7  
  *Hint/model:* tan θ = 60/200 = 0.3; θ ≈ 16.7°  
  *Checked by:* sympy value rounded to the stated d.p.
- **[C]** A road rises at 8° to the horizontal. How far do you climb vertically after travelling 500 m along the road (1 d.p.)?  
  **Answer:** 69.6 — also accepts: 69.6 m  
  *Hint/model:* Rise = 500 sin 8° ≈ 69.6 m  
  *Checked by:* sympy value rounded to the stated d.p.
- **[C]** A plane takes off at 15° to the ground and flies 3 km in a straight line. How far has it travelled horizontally, in km (2 d.p.)?  
  **Answer:** 2.90 — also accepts: 2.9, 2.90 km  
  *Hint/model:* Horizontal = 3 cos 15° ≈ 2.90 km  
  *Checked by:* sympy value rounded to the stated d.p.
- **[D]** Use the sine rule a/sin A = b/sin B: in △ABC, A = 40°, B = 65° and a = 10. Find b (1 d.p.).  
  **Answer:** 14.1 — also accepts: 14.1  
  *Hint/model:* b = 10 sin 65°/sin 40° ≈ 14.1  
  *Checked by:* sympy value rounded to the stated d.p.
- **[D]** From point P on level ground, the angle of elevation to the top of a tower is 28°. From a point 50 m closer it is 42°. Find the height of the tower (1 d.p.).  
  **Answer:** 64.9 — also accepts: 64.9 m  
  *Hint/model:* If d is the closer distance: h = d tan 42° = (d + 50) tan 28°. So h = 50/(1/tan 28° − 1/tan 42°) ≈ 64.9 m  
  *Checked by:* sympy value rounded to the stated d.p.
- **[A]** A straight road rises at 5° to the horizontal. How much does it rise over 600 m along the road? Answer to the nearest metre.  
  **Answer:** 52 *(Ch 20 review and problem-solving style)* — also accepts: 52 m  
  *Hint/model:* rise = 600 sin 5° ≈ 52.3 m ≈ 52 m  
  *Checked by:* sympy value rounded to the stated d.p.
- **[B]** A plane flies 300 km on a bearing of 130°T. How far east of its starting point is it? Answer correct to 1 decimal place.  
  **Answer:** 229.8 *(Ch 20 review and problem-solving style)* — also accepts: 229.8 km  
  *Hint/model:* A bearing of 130°T is 40° south of due east. East distance = 300 sin 130° = 300 cos 40° ≈ 229.8 km  
  *Checked by:* sympy value rounded to the stated d.p.
- **[C]** From the top of a cliff 80 m high, the angle of depression to a boat is 25°. How far is the boat from the foot of the cliff? Answer to the nearest metre.  
  **Answer:** 172 *(Ch 20 review and problem-solving style)* — also accepts: 172 m  
  *Hint/model:* tan 25° = 80/d, so d = 80 ÷ tan 25° ≈ 171.6 m ≈ 172 m  
  *Checked by:* sympy value rounded to the stated d.p.
- **[D]** A hiker walks 10 km on a bearing of 300°T, then 24 km on a bearing of 030°T. How far is the hiker from the starting point?  
  **Answer:** 26 *(Ch 20 review and problem-solving style)* — also accepts: 26 km  
  *Hint/model:* The two directions differ by 90°, so the path makes a right angle: d² = 10² + 24² = 676; d = 26 km  
  *Checked by:* sympy exact value

## Chapter 14
- **[A]** Solve: x + y = 10 and y = x + 4.  
  **Answer:** x=3, y=7 — also accepts: (3,7)  
  *Hint/model:* x + (x + 4) = 10; 2x = 6; x = 3; y = 7  
  *Checked by:* sympy solve() of the system
- **[A]** Solve: y = 2x and 3x + y = 15.  
  **Answer:** x=3, y=6 — also accepts: (3,6)  
  *Hint/model:* 3x + 2x = 15; x = 3; y = 6  
  *Checked by:* sympy solve() of the system
- **[A]** Solve: x − y = 1 and x + y = 9.  
  **Answer:** x=5, y=4 — also accepts: (5,4)  
  *Hint/model:* Add: 2x = 10; x = 5; y = 4  
  *Checked by:* sympy solve() of the system
- **[A]** Solve: y = 4 and 2x + 3y = 20.  
  **Answer:** x=4, y=4 — also accepts: (4,4)  
  *Hint/model:* 2x + 12 = 20; x = 4  
  *Checked by:* sympy solve() of the system
- **[B]** Solve: 2x + y = 9 and x − y = 3.  
  **Answer:** x=4, y=1 — also accepts: (4,1)  
  *Hint/model:* Add: 3x = 12; x = 4; y = 1  
  *Checked by:* sympy solve() of the system
- **[B]** Solve: 3x + 4y = 24 and x = 2y − 2.  
  **Answer:** x=4, y=3 — also accepts: (4,3)  
  *Hint/model:* 3(2y − 2) + 4y = 24; 10y = 30; y = 3; x = 4  
  *Checked by:* sympy solve() of the system
- **[B]** Solve: 5x − 2y = 4 and 3x + 2y = 12.  
  **Answer:** x=2, y=3 — also accepts: (2,3)  
  *Hint/model:* Add: 8x = 16; x = 2; 3(2) + 2y = 12; y = 3  
  *Checked by:* sympy solve() of the system
- **[B]** Solve: 4x + 3y = 26 and 2x − y = 8.  
  **Answer:** x=5, y=2 — also accepts: (5,2)  
  *Hint/model:* y = 2x − 8; 4x + 3(2x − 8) = 26; 10x = 50; x = 5; y = 2  
  *Checked by:* sympy solve() of the system
- **[B]** Solve: y = 3x − 1 and y = x + 5.  
  **Answer:** x=3, y=8 — also accepts: (3,8)  
  *Hint/model:* 3x − 1 = x + 5; 2x = 6; x = 3; y = 8  
  *Checked by:* sympy solve() of the system
- **[B]** Solve: 2x + 5y = 1 and 3x − 2y = 11.  
  **Answer:** x=3, y=−1 — also accepts: (3,-1), x=3, y=-1  
  *Hint/model:* ×2 and ×5: 4x + 10y = 2 and 15x − 10y = 55; add: 19x = 57; x = 3; y = −1  
  *Checked by:* sympy solve() of the system
- **[C]** A café sells coffees for $4 and muffins for $3. 30 items were sold for $105. How many coffees were sold?  
  **Answer:** 15 — also accepts: 15 coffees  
  *Hint/model:* c + m = 30 and 4c + 3m = 105; 4c + 3(30 − c) = 105; c = 15  
  *Checked by:* sympy exact value
- **[C]** Twice a first number plus a second number is 23. The first number minus the second is 4. Find the first and second numbers.  
  **Answer:** 9 and 5 — also accepts: 9,5, 9, 5  
  *Hint/model:* 2a + b = 23 and a − b = 4; add: 3a = 27; a = 9; b = 5  
  *Checked by:* script
- **[D]** The line y = mx + c passes through (1,5) and (3,11). Find m and c.  
  **Answer:** m=3, c=2 — also accepts: m = 3, c = 2  
  *Hint/model:* 5 = m + c and 11 = 3m + c; subtract: 2m = 6; m = 3; c = 2  
  *Checked by:* sympy solve() of the system
- **[D]** Solve: x/2 + y/3 = 4 and x − y = 3.  
  **Answer:** x=6, y=3 — also accepts: (6,3)  
  *Hint/model:* ×6: 3x + 2y = 24; x = y + 3; 3(y + 3) + 2y = 24; y = 3; x = 6  
  *Checked by:* sympy solve() of the system
- **[A]** Solve: y = 3x − 2 and x + y = 14.  
  **Answer:** x=4, y=10 *(Ch 20 review and problem-solving style)* — also accepts: (4,10)  
  *Hint/model:* x + 3x − 2 = 14; 4x = 16; x = 4; y = 10  
  *Checked by:* sympy solve() of the system
- **[B]** The lines y = 2x − k and y = mx + 1 meet at (3, 4). Find m and k.  
  **Answer:** m=1, k=2 *(Ch 20 review and problem-solving style)* — also accepts: k=2, m=1  
  *Hint/model:* 4 = 6 − k, so k = 2. 4 = 3m + 1, so m = 1  
  *Checked by:* sympy solve() of the system
- **[C]** A farm has ducks and goats. Together they have 50 heads and 160 legs. How many goats are there?  
  **Answer:** 30 *(Ch 20 review and problem-solving style)* — also accepts: 30 goats  
  *Hint/model:* d + g = 50 and 2d + 4g = 160. Subtract 2 × the first: 2g = 60; g = 30  
  *Checked by:* sympy exact value
- **[D]** The lines y = x + 1, y = 7 − x and y = 3x + c all pass through the same point. Find c.  
  **Answer:** −5 *(Ch 20 review and problem-solving style)* — also accepts: c=−5  
  *Hint/model:* x + 1 = 7 − x gives x = 3, y = 4. Then 4 = 9 + c, so c = −5  
  *Checked by:* sympy exact value

## Chapter 15
- **[A]** Factorise 3x² + 7x + 2.  
  **Answer:** (3x+1)(x+2) — also accepts: (x+2)(3x+1)  
  *Hint/model:* ac = 6; p = 1, q = 6: 3x² + x + 6x + 2 = x(3x+1) + 2(3x+1)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[A]** Factorise 9x² − 25.  
  **Answer:** (3x+5)(3x−5) — also accepts: (3x-5)(3x+5)  
  *Hint/model:* (3x)² − 5² = (3x+5)(3x−5)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[A]** Factorise x² − 12x + 36.  
  **Answer:** (x−6)² — also accepts: (x-6)^2  
  *Hint/model:* Perfect square: (x − 6)²  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise 2x² − 7x + 3.  
  **Answer:** (2x−1)(x−3) — also accepts: (x-3)(2x-1)  
  *Hint/model:* ac = 6; p = −1, q = −6: 2x² − x − 6x + 3 = x(2x−1) − 3(2x−1)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise 4x² + 4x − 3.  
  **Answer:** (2x+3)(2x−1) — also accepts: (2x-1)(2x+3)  
  *Hint/model:* ac = −12; p = 6, q = −2: 4x² + 6x − 2x − 3 = 2x(2x+3) − (2x+3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise 10x² − x − 3.  
  **Answer:** (5x−3)(2x+1) — also accepts: (2x+1)(5x-3)  
  *Hint/model:* ac = −30; p = 5, q = −6: 10x² + 5x − 6x − 3 = 5x(2x+1) − 3(2x+1)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise xy + 2y + 3x + 6.  
  **Answer:** (x+2)(y+3) — also accepts: (y+3)(x+2)  
  *Hint/model:* y(x+2) + 3(x+2) = (x+2)(y+3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise 9x² + 30x + 25.  
  **Answer:** (3x+5)² — also accepts: (3x+5)^2  
  *Hint/model:* (3x)² + 2(3x)(5) + 5² = (3x+5)²  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[C]** Factorise fully: 12x² − 27.  
  **Answer:** 3(2x+3)(2x−3) — also accepts: 3(2x-3)(2x+3)  
  *Hint/model:* 3(4x² − 9) = 3(2x+3)(2x−3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[C]** Factorise fully: 6x² + 15x − 9.  
  **Answer:** 3(2x−1)(x+3) — also accepts: 3(x+3)(2x-1)  
  *Hint/model:* 3(2x² + 5x − 3) = 3(2x−1)(x+3)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[C]** Factorise x² − 2xy − 15y².  
  **Answer:** (x−5y)(x+3y) — also accepts: (x+3y)(x-5y)  
  *Hint/model:* Numbers multiplying to −15 and adding to −2: −5 and 3  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[D]** Factorise 4x⁴ − 1 as far as possible over the integers.  
  **Answer:** (2x²+1)(2x²−1) — also accepts: (2x^2+1)(2x^2-1)  
  *Hint/model:* (2x²)² − 1² = (2x² + 1)(2x² − 1); neither factor splits further over the integers  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[D]** Factorise 3x² + 2xy − 8y².  
  **Answer:** (3x−4y)(x+2y) — also accepts: (x+2y)(3x-4y)  
  *Hint/model:* ac = −24; p = 6, q = −4: 3x² + 6xy − 4xy − 8y² = 3x(x+2y) − 4y(x+2y)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[A]** Factorise 3x² − 48.  
  **Answer:** 3(x−4)(x+4) *(Ch 20 review and problem-solving style)* — also accepts: 3(x+4)(x-4)  
  *Hint/model:* 3(x² − 16) = 3(x − 4)(x + 4)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise 6x² + 11x − 10.  
  **Answer:** (3x−2)(2x+5) *(Ch 20 review and problem-solving style)* — also accepts: (2x+5)(3x-2)  
  *Hint/model:* ac = −60: 15 and −4. 6x² + 15x − 4x − 10 = 3x(2x + 5) − 2(2x + 5) = (3x − 2)(2x + 5)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[B]** Factorise by grouping: 6ab + 9b − 4a − 6.  
  **Answer:** (2a+3)(3b−2) *(Ch 20 review and problem-solving style)* — also accepts: (3b-2)(2a+3)  
  *Hint/model:* 3b(2a + 3) − 2(2a + 3) = (2a + 3)(3b − 2)  
  *Checked by:* sympy expand(answer) = question, and answer is a product
- **[C]** Write x² + 8x + 3 in the form (x + h)² + k.  
  **Answer:** (x+4)²−13 *(Ch 20 review and problem-solving style)* — also accepts: (x+4)^2-13  
  *Hint/model:* Half of 8 is 4: x² + 8x + 16 − 16 + 3 = (x + 4)² − 13  
  *Checked by:* sympy simplify(answer − expected) = 0

## Chapter 16
- **[A]** Find the area of a circle with radius 5 cm (in terms of π).  
  **Answer:** 25π — also accepts: 25π cm²  
  *Hint/model:* A = π × 5² = 25π cm²  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[A]** Find the area of a parallelogram with base 9 cm and height 4 cm.  
  **Answer:** 36 — also accepts: 36 cm²  
  *Hint/model:* A = bh = 9 × 4 = 36 cm²  
  *Checked by:* sympy exact value
- **[A]** Convert 2.5 hours to minutes.  
  **Answer:** 150 — also accepts: 150 min, 150 minutes  
  *Hint/model:* 2.5 × 60 = 150 minutes  
  *Checked by:* sympy exact value
- **[B]** A triangular prism has a triangular face with base 6 cm and height 4 cm, and the prism is 10 cm long. Find its volume.  
  **Answer:** 120 — also accepts: 120 cm³  
  *Hint/model:* V = Ah = (½ × 6 × 4) × 10 = 120 cm³  
  *Checked by:* sympy exact value
- **[B]** Find the total surface area of a rectangular prism 6 cm × 4 cm × 3 cm.  
  **Answer:** 108 — also accepts: 108 cm²  
  *Hint/model:* SA = 2(6×4 + 6×3 + 4×3) = 2(24 + 18 + 12) = 108 cm²  
  *Checked by:* sympy exact value
- **[B]** Find the volume of a sphere with radius 6 cm (in terms of π).  
  **Answer:** 288π — also accepts: 288π cm³  
  *Hint/model:* V = 4/3 × π × 6³ = 288π cm³  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** Find the curved surface area of a cylinder with radius 4 cm and height 10 cm (in terms of π).  
  **Answer:** 80π — also accepts: 80π cm²  
  *Hint/model:* Curved SA = 2πrh = 2π × 4 × 10 = 80π cm²  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** A trip starts at 9:45 am and ends at 2:20 pm. How long is it in minutes?  
  **Answer:** 275 — also accepts: 275 min, 4 h 35 min  
  *Hint/model:* 9:45 am to 2:20 pm is 4 h 35 min = 275 minutes  
  *Checked by:* sympy exact value
- **[C]** A cylindrical tank has radius 1 m and height 2 m. How many litres does it hold? (1 m³ = 1000 L; use π ≈ 3.14.)  
  **Answer:** 6280 — also accepts: 6280 L, 6,280  
  *Hint/model:* V = 3.14 × 1² × 2 = 6.28 m³ = 6280 L  
  *Checked by:* sympy exact value
- **[C]** A 20 m × 12 m lawn has a circular garden bed of radius 3 m cut out of it. Find the remaining lawn area (1 d.p.; use π ≈ 3.14).  
  **Answer:** 211.7 — also accepts: 211.7 m²  
  *Hint/model:* 240 − 3.14 × 9 = 240 − 28.26 = 211.74 ≈ 211.7 m²  
  *Checked by:* sympy value rounded to the stated d.p.
- **[C]** A cone has radius 5 cm and perpendicular height 12 cm. Find its slant height.  
  **Answer:** 13 — also accepts: 13 cm  
  *Hint/model:* l² = 5² + 12² = 169; l = 13 cm  
  *Checked by:* sympy exact value
- **[D]** A cylinder has volume 72π cm³ and height 8 cm. Find its radius.  
  **Answer:** 3 — also accepts: 3 cm, r=3  
  *Hint/model:* πr² × 8 = 72π; r² = 9; r = 3 cm  
  *Checked by:* sympy exact value
- **[D]** A hemisphere of radius 6 cm sits on top of a cylinder of radius 6 cm and height 10 cm. Find the total volume (in terms of π).  
  **Answer:** 504π — also accepts: 504π cm³  
  *Hint/model:* Hemisphere ⅔π(6³) = 144π; cylinder π(6²)(10) = 360π; total 504π cm³  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[A]** Find the surface area of a cube with side length 1.5 m.  
  **Answer:** 13.5 *(Ch 20 review and problem-solving style)* — also accepts: 13.5 m², 13.5 m^2  
  *Hint/model:* 6 × 1.5² = 6 × 2.25 = 13.5 m²  
  *Checked by:* sympy exact value
- **[B]** A child's pool is a cylinder of radius 1.5 m and depth 30 cm. Find how many litres it holds, to the nearest litre.  
  **Answer:** 2121 *(Ch 20 review and problem-solving style)* — also accepts: 2121 L  
  *Hint/model:* V = π × 1.5² × 0.3 ≈ 2.1206 m³ = 2120.6 L ≈ 2121 L  
  *Checked by:* sympy value rounded to the stated d.p.
- **[C]** A cone of height 20 cm and radius 9 cm is filled with water. The water is poured into a rectangular tank whose base is 15 cm by 20 cm. How deep is the water in the tank? Answer correct to 2 decimal places.  
  **Answer:** 5.65 *(Ch 20 review and problem-solving style)* — also accepts: 5.65 cm  
  *Hint/model:* Cone: V = ⅓π × 9² × 20 = 540π ≈ 1696.5 cm³. Depth = 1696.5 ÷ (15 × 20) ≈ 5.65 cm  
  *Checked by:* sympy value rounded to the stated d.p.
- **[D]** A garden bed is a regular hexagon with side length 2 m. Find its area, correct to 2 decimal places.  
  **Answer:** 10.39 *(Ch 20 review and problem-solving style)* — also accepts: 10.39 m², 10.39 m^2  
  *Hint/model:* A regular hexagon is 6 equilateral triangles: 6 × (√3/4) × 2² = 6√3 ≈ 10.39 m²  
  *Checked by:* sympy value rounded to the stated d.p.

## Chapter 17
- **[A]** Solve x² − 36 = 0.  
  **Answer:** x=6 or x=−6 — also accepts: ±6, x=±6  
  *Hint/model:* (x + 6)(x − 6) = 0  
  *Checked by:* sympy solve() solution set
- **[A]** Solve x² − 8x + 15 = 0.  
  **Answer:** x=3 or x=5 — also accepts: 3 or 5  
  *Hint/model:* (x − 3)(x − 5) = 0  
  *Checked by:* sympy solve() solution set
- **[A]** Solve (x − 2)(x + 7) = 0.  
  **Answer:** x=2 or x=−7 — also accepts: 2 or -7  
  *Hint/model:* Null factor law: x − 2 = 0 or x + 7 = 0  
  *Checked by:* sympy solve() solution set
- **[B]** Solve x² + x − 12 = 0.  
  **Answer:** x=3 or x=−4 — also accepts: 3 or -4  
  *Hint/model:* (x + 4)(x − 3) = 0  
  *Checked by:* sympy solve() solution set
- **[B]** Solve 3x² + 12x = 0.  
  **Answer:** x=0 or x=−4 — also accepts: 0 or -4  
  *Hint/model:* 3x(x + 4) = 0  
  *Checked by:* sympy solve() solution set
- **[B]** Solve 2x² + 5x − 3 = 0.  
  **Answer:** x=1/2 or x=−3 — also accepts: 0.5 or -3, x=0.5 or x=-3  
  *Hint/model:* (2x − 1)(x + 3) = 0  
  *Checked by:* sympy solve() solution set
- **[B]** Solve x² = 4x + 21.  
  **Answer:** x=7 or x=−3 — also accepts: 7 or -3  
  *Hint/model:* x² − 4x − 21 = 0; (x − 7)(x + 3) = 0  
  *Checked by:* sympy solve() solution set
- **[B]** Solve x² + 2x − 4 = 0, giving exact answers.  
  **Answer:** x=−1±√5 — also accepts: -1+√5 or -1-√5  
  *Hint/model:* x = (−2 ± √(4 + 16))/2 = (−2 ± 2√5)/2 = −1 ± √5  
  *Checked by:* sympy solve() solution set
- **[C]** The product of two consecutive positive integers is 132. Find them.  
  **Answer:** 11 and 12 *(unordered)* — also accepts: 11,12  
  *Hint/model:* n(n + 1) = 132; n² + n − 132 = 0; (n + 12)(n − 11) = 0; n = 11  
  *Checked by:* script
- **[C]** A ball's height is h = 20t − 5t² metres after t seconds. When does it hit the ground again (t > 0)?  
  **Answer:** 4 — also accepts: t=4, 4 s  
  *Hint/model:* 20t − 5t² = 0; 5t(4 − t) = 0; t = 4 s  
  *Checked by:* sympy exact value
- **[D]** For what value of k does x² − 6x + k = 0 have exactly one solution?  
  **Answer:** 9 — also accepts: k=9  
  *Hint/model:* Δ = 36 − 4k = 0; k = 9  
  *Checked by:* sympy exact value
- **[D]** A rectangle's length is 3 m more than its width, and its diagonal is 15 m. Find the width.  
  **Answer:** 9 — also accepts: 9 m, w=9  
  *Hint/model:* w² + (w + 3)² = 225; 2w² + 6w − 216 = 0; w² + 3w − 108 = 0; (w + 12)(w − 9) = 0; w = 9 m  
  *Checked by:* sympy exact value
- **[A]** Solve x² − 3x − 40 = 0.  
  **Answer:** x = 8 or x = −5 *(unordered)* *(Ch 20 review and problem-solving style)* — also accepts: 8,-5, x=-5 or x=8  
  *Hint/model:* (x − 8)(x + 5) = 0  
  *Checked by:* sympy solve() solution set
- **[B]** Solve 6x² − x − 2 = 0.  
  **Answer:** x = 2/3 or x = −1/2 *(unordered)* *(Ch 20 review and problem-solving style)* — also accepts: 2/3,-1/2, x=-1/2 or x=2/3  
  *Hint/model:* (3x − 2)(2x + 1) = 0, so x = 2/3 or x = −1/2  
  *Checked by:* sympy solve() solution set
- **[C]** Jan rides 120 km at x km/h. Len rides the same 120 km at (x + 4) km/h and takes 1.5 hours less. Find x.  
  **Answer:** 16 *(Ch 20 review and problem-solving style)* — also accepts: x=16, 16 km/h  
  *Hint/model:* 120/x − 120/(x + 4) = 1.5; 480 = 1.5x(x + 4); x² + 4x − 320 = 0; (x + 20)(x − 16) = 0; x = 16  
  *Checked by:* sympy exact value
- **[D]** A rectangular lawn's length is 3 m shorter than twice its width. Its area is 90 m². Find the width.  
  **Answer:** 7.5 *(Ch 20 review and problem-solving style)* — also accepts: 7.5 m, 15/2  
  *Hint/model:* x(2x − 3) = 90; 2x² − 3x − 90 = 0; (2x − 15)(x + 6) = 0; x = 7.5 m  
  *Checked by:* sympy exact value

## Chapter 18
- **[A]** A cyclist rides 45 km in 1.5 hours. Find the average speed in km/h.  
  **Answer:** 30 — also accepts: 30 km/h  
  *Hint/model:* 45 ÷ 1.5 = 30 km/h  
  *Checked by:* sympy exact value
- **[A]** Convert 20 m/s to km/h.  
  **Answer:** 72 — also accepts: 72 km/h  
  *Hint/model:* 20 × 3600 ÷ 1000 = 72 km/h  
  *Checked by:* sympy exact value
- **[A]** Apples cost $3.60 per kg. How much do 2.5 kg cost?  
  **Answer:** 9 — also accepts: $9, $9.00  
  *Hint/model:* 3.60 × 2.5 = $9.00  
  *Checked by:* sympy exact value
- **[A]** A heart beats 72 times per minute. How many beats is that in 5 minutes?  
  **Answer:** 360 — also accepts: 360 beats  
  *Hint/model:* 72 × 5 = 360  
  *Checked by:* sympy exact value
- **[B]** y ∝ x; y = 12 when x = 3. Find y when x = 7.  
  **Answer:** 28 — also accepts: y=28  
  *Hint/model:* k = 12/3 = 4; y = 4 × 7 = 28  
  *Checked by:* sympy exact value
- **[B]** y ∝ 1/x; y = 9 when x = 2. Find y when x = 6.  
  **Answer:** 3 — also accepts: y=3  
  *Hint/model:* k = 9 × 2 = 18; y = 18/6 = 3  
  *Checked by:* sympy exact value
- **[B]** A car uses 7.5 L of fuel per 100 km. How much fuel does it use for 360 km?  
  **Answer:** 27 — also accepts: 27 L  
  *Hint/model:* 7.5 × 3.6 = 27 L  
  *Checked by:* sympy exact value
- **[B]** A printer prints 45 pages in 3 minutes. How many minutes does it take to print 120 pages?  
  **Answer:** 8 — also accepts: 8 min, 8 minutes  
  *Hint/model:* Rate 15 pages/min; 120 ÷ 15 = 8 minutes  
  *Checked by:* sympy exact value
- **[B]** Which is better value: 500 g for $4.20 or 750 g for $6.00? (Answer 500 g or 750 g.)  
  **Answer:** 750 g — also accepts: 750g, 750  
  *Hint/model:* 500 g: $0.84 per 100 g. 750 g: $0.80 per 100 g. So 750 g is better value  
  *Checked by:* script comparison
- **[C]** A tap fills a 120 L bath at 8 L/min. How many minutes does it take to fill?  
  **Answer:** 15 — also accepts: 15 min, 15 minutes  
  *Hint/model:* 120 ÷ 8 = 15 minutes  
  *Checked by:* sympy exact value
- **[C]** One pipe fills a tank in 6 hours and another fills it in 3 hours. How many hours do they take together?  
  **Answer:** 2 — also accepts: 2 hours, 2 h  
  *Hint/model:* Rates 1/6 + 1/3 = 1/2 tank per hour, so 2 hours  
  *Checked by:* sympy exact value
- **[D]** d is directly proportional to t². When t = 2, d = 20. Find d when t = 5.  
  **Answer:** 125 — also accepts: d=125  
  *Hint/model:* k = 20/4 = 5; d = 5 × 25 = 125  
  *Checked by:* sympy exact value
- **[D]** The time T for a job is inversely proportional to the number of workers n. 5 workers take 12 days. How many workers are needed to finish in 4 days?  
  **Answer:** 15 — also accepts: 15 workers, n=15  
  *Hint/model:* k = 5 × 12 = 60; n = 60 ÷ 4 = 15  
  *Checked by:* sympy exact value
- **[A]** Convert 108 km/h to m/s.  
  **Answer:** 30 *(Ch 20 review and problem-solving style)* — also accepts: 30 m/s  
  *Hint/model:* 108 × 1000 ÷ 3600 = 30 m/s  
  *Checked by:* sympy exact value
- **[B]** y ∝ x³, and y = 54 when x = 3. Find y when x = 5.  
  **Answer:** 250 *(Ch 20 review and problem-solving style)* — also accepts: y=250  
  *Hint/model:* k = 54 ÷ 27 = 2; y = 2 × 125 = 250  
  *Checked by:* sympy exact value
- **[C]** A car uses 11 L per 100 km at 50 km/h and 15 L per 100 km at 90 km/h. It travels 40 km at 50 km/h and then 120 km at 90 km/h. How many litres of fuel does it use?  
  **Answer:** 22.4 *(Ch 20 review and problem-solving style)* — also accepts: 22.4 L  
  *Hint/model:* 40 × 11/100 = 4.4 L; 120 × 15/100 = 18 L; total 22.4 L  
  *Checked by:* sympy exact value
- **[D]** A jet flies from A to B at 700 km/h and returns at 560 km/h. The total flying time is 9 hours. Find the distance from A to B.  
  **Answer:** 2800 *(Ch 20 review and problem-solving style)* — also accepts: 2800 km  
  *Hint/model:* d/700 + d/560 = 9; (4d + 5d)/2800 = 9; d = 2800 km  
  *Checked by:* sympy exact value

## Chapter 19
- **[A]** Find the mean of 12, 15, 9, 18, 6.  
  **Answer:** 12 — also accepts: mean=12  
  *Hint/model:* Sum = 60; 60 ÷ 5 = 12  
  *Checked by:* sympy exact value
- **[A]** Find the median of 9, 4, 7, 12, 3, 10.  
  **Answer:** 8 — also accepts: median=8  
  *Hint/model:* Ordered: 3, 4, 7, 9, 10, 12; median = (7 + 9)/2 = 8  
  *Checked by:* sympy exact value
- **[A]** Find the range of 23, 41, 17, 35, 29.  
  **Answer:** 24 — also accepts: range=24  
  *Hint/model:* 41 − 17 = 24  
  *Checked by:* sympy exact value
- **[B]** Find the mode of 3, 5, 5, 6, 8, 8, 8, 9.  
  **Answer:** 8 — also accepts: mode=8  
  *Hint/model:* 8 appears 3 times  
  *Checked by:* sympy exact value
- **[B]** The mean of six numbers is 14. Five of them are 10, 12, 15, 16 and 18. Find the sixth.  
  **Answer:** 13 — also accepts: 13  
  *Hint/model:* Total = 6 × 14 = 84; 84 − 71 = 13  
  *Checked by:* sympy exact value
- **[B]** Find the median of 3, 5, 5, 6, 11, 12, 12, 13, 14.  
  **Answer:** 11 — also accepts: median=11  
  *Hint/model:* 9 values: the median is the 5th value, 11  
  *Checked by:* sympy exact value
- **[B]** Find the mean of the 10 values in the frequency table. *(reworded 2026-12-06; the question now shows a table: value 1, 2, 3 with frequency 3, 5, 2)*  
  **Answer:** 1.9 — also accepts: 19/10  
  *Hint/model:* (1×3 + 2×5 + 3×2) ÷ 10 = 19 ÷ 10 = 1.9  
  *Checked by:* sympy exact value
- **[B]** Find the interquartile range of 2, 3, 6, 8, 10, 12, 15, 17.  
  **Answer:** 9 — also accepts: IQR=9  
  *Hint/model:* Lower half 2, 3, 6, 8: Q1 = 4.5. Upper half 10, 12, 15, 17: Q3 = 13.5. IQR = 13.5 − 4.5 = 9  
  *Checked by:* sympy exact value
- **[C]** A student's marks on 4 tests average 72. What mark is needed on the 5th test for an average of 75?  
  **Answer:** 87 — also accepts: 87  
  *Hint/model:* Needed total 5 × 75 = 375; current total 4 × 72 = 288; 375 − 288 = 87  
  *Checked by:* sympy exact value
- **[C]** The data 3, 7, x, 12, 15 are in order and the median is 9. Find x.  
  **Answer:** 9 — also accepts: x=9  
  *Hint/model:* With 5 values in order, the median is the 3rd value, so x = 9  
  *Checked by:* sympy exact value
- **[C]** Ten students have a mean height of 152 cm. A new student of height 163 cm joins. Find the new mean height.  
  **Answer:** 153 — also accepts: 153 cm  
  *Hint/model:* (10 × 152 + 163) ÷ 11 = 1683 ÷ 11 = 153 cm  
  *Checked by:* sympy exact value
- **[D]** Five whole numbers have mean 10, median 9 and mode 7. The largest is 15. List all five numbers from smallest to largest.  
  **Answer:** 7, 7, 9, 12, 15 — also accepts: 7,7,9,12,15  
  *Hint/model:* Sum = 50. The mode 7 must appear twice below the median: 7, 7, 9, a, 15; a = 50 − 38 = 12  
  *Checked by:* script
- **[D]** The mean of a, b and c is 8, and the mean of a, b, c, d and e is 10. Find the mean of d and e.  
  **Answer:** 13 — also accepts: 13  
  *Hint/model:* a + b + c = 24; all five total 50; d + e = 26; mean 13  
  *Checked by:* sympy exact value
- **[D]** Every value in a data set is doubled and then 3 is added. The original mean was 11. What is the new mean?  
  **Answer:** 25 — also accepts: 25  
  *Hint/model:* New mean = 2 × 11 + 3 = 25  
  *Checked by:* sympy exact value
- **[A]** Find the median of 14.2, 12.6, 13.1, 15.0, 12.9, 13.7, 14.8.  
  **Answer:** 13.7 *(Ch 20 review and problem-solving style)* — also accepts: median=13.7  
  *Hint/model:* Ordered: 12.6, 12.9, 13.1, 13.7, 14.2, 14.8, 15.0. The 4th value is 13.7  
  *Checked by:* sympy exact value
- **[B]** The mean of 9 numbers is 15. A 10th number is added and the mean becomes 16. What number was added?  
  **Answer:** 25 *(Ch 20 review and problem-solving style)* — also accepts: 25  
  *Hint/model:* New total 160 − old total 135 = 25  
  *Checked by:* sympy exact value
- **[C]** The mean of 8 numbers is 20. The numbers 26 and 34 are added. Find the new mean.  
  **Answer:** 22 *(Ch 20 review and problem-solving style)* — also accepts: 22  
  *Hint/model:* (8 × 20 + 26 + 34) ÷ 10 = 220 ÷ 10 = 22  
  *Checked by:* sympy exact value

<!-- step3b:start -->
## Step 3b: graph questions (Ch 17 parabolas, Ch 11 lines)

18 new questions (branch `feature/diagrams-step3b`, docs/diagram-audit.md 5.10). Written from the skills of ICE-EM Year 9 sections 17E, 17G, 11D and 11E; no textbook question, number or text is used. Every answer and every alternative is recomputed with sympy from the question's own equation or points (`tests/sympy_step3b.py`). **Figure:** *numbered grid* (reading the graph is the skill; the question says "Use the graph"; the figure is REQUIRED) or *sketch* (axes, the curve or line and the given points only; no grid, no numbers; HELPFUL). The figure never marks the answer: no turning point, axis of symmetry or intercept unless the question gives it.

### Chapter 17
- **[A]** `17-018i56q` Use the graph of y = x² − 6x + 5. What are the x-intercepts?  
  **Answer:** x=1 or x=5 — also accepts: 1 or 5, 1, 5, 1 and 5, x = 1 or x = 5  
  *Hint/model:* Read where the curve crosses the x-axis: x = 1 and x = 5. Check: 1 − 6 + 5 = 0 and 25 − 30 + 5 = 0.  
  *Figure:* numbered grid, REQUIRED, x -1 to 7, y -5 to 5: parabola y=x^2-6x+5 labelled “y = x² − 6x + 5”  
  *Checked by:* sympy, answer and all 4 alternatives
- **[A]** `17-1n7fbcu` Find the y-intercept of y = x² − 2x − 8.  
  **Answer:** −8 — also accepts: (0, −8), y = −8  
  *Hint/model:* Put x = 0: y = 0 − 0 − 8 = −8. The curve crosses the y-axis at (0, −8).  
  *Figure:* sketch, HELPFUL, x -3 to 6, y -10 to 2: parabola y=x^2-2x-8 labelled “y = x² − 2x − 8”  
  *Checked by:* sympy, answer and all 2 alternatives
- **[A]** `17-1ht6yd8` Write down the turning point of y = (x − 2)² + 3.  
  **Answer:** (2,3) — also accepts: (2, 3), 2, 3  
  *Hint/model:* y = (x − h)² + k has its turning point at (h, k). Here h = 2 and k = 3, so the turning point is (2, 3).  
  *Figure:* sketch, HELPFUL, x -1 to 7, y -1 to 9: parabola y=(x-2)^2+3 labelled “y = (x − 2)² + 3”  
  *Checked by:* sympy, answer and all 2 alternatives
- **[A]** `17-0zg0fgj` Write down the equation of the axis of symmetry of y = (x + 1)² − 4.  
  **Answer:** x=−1 — also accepts: x = −1  
  *Hint/model:* The turning point of y = (x + 1)² − 4 is (−1, −4). The axis of symmetry is the vertical line through it: x = −1.  
  *Figure:* sketch, HELPFUL, x -4 to 5, y -5 to 4: parabola y=(x+1)^2-4 labelled “y = (x + 1)² − 4”  
  *Checked by:* sympy, answer and all 1 alternatives
- **[B]** `17-0y2vbt8` Find the x-intercepts of y = x² + 4x − 5.  
  **Answer:** x=1 or x=−5 — also accepts: 1 or −5, 1, −5, 1 and −5, x = 1 or x = −5  
  *Hint/model:* Put y = 0: x² + 4x − 5 = 0, so (x + 5)(x − 1) = 0 and x = −5 or x = 1. The intercepts are (−5, 0) and (1, 0).  
  *Figure:* sketch, HELPFUL, x -6 to 4, y -10 to 2: parabola y=x^2+4x-5 labelled “y = x² + 4x − 5”  
  *Checked by:* sympy, answer and all 4 alternatives
- **[B]** `17-1ie0s30` By completing the square, find the turning point of y = x² − 6x + 7.  
  **Answer:** (3,−2) — also accepts: (3, −2), 3, −2  
  *Hint/model:* x² − 6x + 7 = (x² − 6x + 9) − 9 + 7 = (x − 3)² − 2, so the turning point is (3, −2).  
  *Figure:* sketch, HELPFUL, x -1 to 6, y -3 to 6: parabola y=x^2-6x+7 labelled “y = x² − 6x + 7”  
  *Checked by:* sympy, answer and all 2 alternatives
- **[B]** `17-19nysdo` Use the graph of y = x² − 4x + 6. How many solutions does x² − 4x + 6 = 0 have?  
  **Answer:** 0 — also accepts: none, no solutions, 0 solutions  
  *Hint/model:* The lowest point of the curve is above the x-axis, so the curve never meets it: 0 solutions. Check: Δ = 16 − 24 = −8 < 0.  
  *Figure:* numbered grid, REQUIRED, x -1 to 6, y -1 to 8: parabola y=x^2-4x+6 labelled “y = x² − 4x + 6”  
  *Checked by:* sympy, answer and all 3 alternatives
- **[B]** `17-0q1ok37` Use the graph of y = −x² + 2x + 3. What are the x-intercepts?  
  **Answer:** x=−1 or x=3 — also accepts: −1 or 3, −1, 3, −1 and 3, x = −1 or x = 3  
  *Hint/model:* Read where the curve crosses the x-axis: x = −1 and x = 3. Check: −1 − 2 + 3 = 0 and −9 + 6 + 3 = 0.  
  *Figure:* numbered grid, REQUIRED, x -2 to 6, y -5 to 5: parabola y=-x^2+2x+3 labelled “y = −x² + 2x + 3”  
  *Checked by:* sympy, answer and all 4 alternatives
- **[C]** `17-0bdg2v5` A parabola crosses the x-axis at (−1, 0) and (4, 0), and the y-axis at (0, −4). Find its equation in the form y = x² + bx + c.  
  **Answer:** y=x²−3x−4 — also accepts: y = x² − 3x − 4, y=x^2-3x-4  
  *Hint/model:* The x-intercepts give y = (x + 1)(x − 4) = x² − 3x − 4. Check the y-intercept: x = 0 gives y = −4.  
  *Figure:* sketch, HELPFUL, x -2 to 5, y -7 to 4: parabola y=x^2-3x-4 (no label: the equation is the answer); points (−1, 0), (4, 0), (0, −4)  
  *Checked by:* sympy, answer and all 2 alternatives
- **[C]** `17-0pih24o` The parabola y = x² + bx + c has its turning point at (−2, 1). Find b and c.  
  **Answer:** b=4, c=5 — also accepts: b = 4, c = 5, c = 5, b = 4  
  *Hint/model:* With turning point (−2, 1): y = (x + 2)² + 1 = x² + 4x + 4 + 1 = x² + 4x + 5. So b = 4 and c = 5.  
  *Figure:* sketch, HELPFUL, x -5 to 1, y -1 to 9: parabola y=x^2+4x+5 labelled “y = x² + bx + c”; points (−2, 1)  
  *Checked by:* sympy, answer and all 2 alternatives
- **[D]** `17-0okyrrc` For what value of k does the horizontal line y = k touch the parabola y = x² − 4x + 1 at exactly one point?  
  **Answer:** −3 — also accepts: k = −3  
  *Hint/model:* x² − 4x + 1 = (x − 2)² − 3, so the turning point is (2, −3). A horizontal line meets the curve at exactly one point only through the turning point: k = −3.  
  *Figure:* sketch, HELPFUL, x -1 to 5, y -4 to 6: parabola y=x^2-4x+1 labelled “y = x² − 4x + 1”  
  *Checked by:* sympy, answer and all 1 alternatives
- **[D]** `17-1003jkp` The parabola y = x² − x − 6 meets the x-axis at A and B, and the y-axis at C. Find the area of triangle ABC.  
  **Answer:** 15 — also accepts: 15 units², 15 square units  
  *Hint/model:* x² − x − 6 = (x − 3)(x + 2) = 0, so A and B are (−2, 0) and (3, 0): AB = 5. C is (0, −6), so the height is 6. Area = ½ × 5 × 6 = 15.  
  *Figure:* sketch, HELPFUL, x -3 to 5, y -7 to 3: parabola y=x^2-x-6 labelled “y = x² − x − 6”; points A, B, C; triangle ABC  
  *Checked by:* sympy, answer and all 2 alternatives

### Chapter 11
- **[A]** `11-0lyct16` Use the graph: what is the y-intercept of the straight line shown?  
  **Answer:** 1 — also accepts: (0, 1)  
  *Hint/model:* The line crosses the y-axis at (0, 1), so the y-intercept is 1.  
  *Figure:* numbered grid, REQUIRED, x -3 to 3, y -4 to 6: line y=2x+1 (no label)  
  *Checked by:* sympy, answer and all 1 alternatives
- **[A]** `11-0hqurv7` Use the graph: what is the gradient?  
  **Answer:** 3 — also accepts: m = 3  
  *Hint/model:* From (0, −2) to (1, 1) the line rises 3 for a run of 1, so the gradient is 3 ÷ 1 = 3.  
  *Figure:* numbered grid, REQUIRED, x -2 to 3, y -4 to 5: line y=3x-2 (no label)  
  *Checked by:* sympy, answer and all 1 alternatives
- **[B]** `11-1f3rd77` Use the graph: find the gradient of this line, which slopes down.  
  **Answer:** −1/2 — also accepts: −0.5, m = −1/2  
  *Hint/model:* From (0, 3) to (2, 2) the line falls 1 for a run of 2, so the gradient is −1 ÷ 2 = −1/2.  
  *Figure:* numbered grid, REQUIRED, x -1 to 7, y -2 to 5: line y=-0.5x+3 (no label)  
  *Checked by:* sympy, answer and all 2 alternatives
- **[B]** `11-1pc6wcb` A straight line passes through the points (1, 1) and (3, −5) shown. Find its equation.  
  **Answer:** y=−3x+4 — also accepts: y = −3x + 4, y = 4 − 3x  
  *Hint/model:* m = (−5 − 1) ÷ (3 − 1) = −6 ÷ 2 = −3. Then y − 1 = −3(x − 1), so y = −3x + 4.  
  *Figure:* sketch, HELPFUL, x -1 to 4, y -6 to 2: line through the given points, a little past each; points (1, 1), (3, −5)  
  *Checked by:* sympy, answer and all 2 alternatives
- **[C]** `11-0in9zsm` A line passes through A(−1, −4) and B(2, 2). Find the point where it crosses the x-axis.  
  **Answer:** (1,0) — also accepts: (1, 0), 1, 0  
  *Hint/model:* m = (2 − (−4)) ÷ (2 − (−1)) = 6 ÷ 3 = 2, so y = 2x + c, and −4 = −2 + c gives c = −2: y = 2x − 2. On the x-axis y = 0, so 2x − 2 = 0 and x = 1. The point is (1, 0).  
  *Figure:* sketch, HELPFUL, x -2 to 3, y -5 to 3: line through the given points, a little past each; points A(−1, −4), B(2, 2)  
  *Checked by:* sympy, answer and all 2 alternatives
- **[D]** `11-1g8sts5` The line through (−2, 7) and (4, −5) meets the x-axis at P and the y-axis at Q. O is the origin. Find the area of triangle OPQ.  
  **Answer:** 2.25 — also accepts: 9/4, 2¼, 2.25 units²  
  *Hint/model:* m = (−5 − 7) ÷ (4 − (−2)) = −12 ÷ 6 = −2, so y = −2x + c with 7 = 4 + c, c = 3: y = −2x + 3. So Q = (0, 3), and y = 0 gives x = 1.5, so P = (1.5, 0). Area = ½ × 1.5 × 3 = 2.25.  
  *Figure:* sketch, HELPFUL, x -3 to 5, y -6 to 8: line through the given points, a little past each; points (−2, 7), (4, −5), P, Q  
  *Checked by:* sympy, answer and all 3 alternatives

<!-- step3b:end -->

<!-- y9-additions:begin -->

## Year 9 additions (feature/y9-additions): 59 new Practice questions

Every answer was recomputed from the numbers in the question text (sympy, tests/sympy_new_bank.py) and agreed. The two tax questions (Ch 3) use the ATO resident tax rates for 2026–27, checked on 2026-12-16; **review the tax year each July**. The ability test does not cover these topics yet.

### Chapter 1
- **[A]** `1-1qo80gb` Write as a single fraction: x/5 + 2x/5.  
  **Answer:** 3x/5 — also accepts: (3x)/5, 3/5x, 0.6x  
  *Hint/model:* Same denominator, so add the numerators: x + 2x = 3x, giving 3x/5  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[A]** `1-00kpvq4` Write as a single fraction in simplest form: x/2 + x/3.  
  **Answer:** 5x/6 — also accepts: (5x)/6, 5/6x  
  *Hint/model:* Lowest common denominator 6: 3x/6 + 2x/6 = 5x/6  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** `1-03jcdsn` Write as a single fraction in simplest form: 3a/4 − a/6.  
  **Answer:** 7a/12 — also accepts: (7a)/12, 7/12a  
  *Hint/model:* Lowest common denominator 12: 9a/12 − 2a/12 = 7a/12  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** `1-18yub62` Simplify 2x/3 × 9/4.  
  **Answer:** 3x/2 — also accepts: (3x)/2, 3/2x, 1.5x  
  *Hint/model:* 18x/12 = 3x/2  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** `1-0o5i240` Simplify a/6 ÷ 3/4.  
  **Answer:** 2a/9 — also accepts: (2a)/9, 2/9a  
  *Hint/model:* Multiply by the reciprocal: a/6 × 4/3 = 4a/18 = 2a/9  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** `1-0isliug` A rectangular garden is x/2 m long and x/5 m wide. Write its perimeter as a single fraction in simplest form.  
  **Answer:** 7x/5 — also accepts: (7x)/5, 7/5x, 1.4x, 7x/5 m  
  *Hint/model:* Length + width = 5x/10 + 2x/10 = 7x/10. Perimeter = 2 × 7x/10 = 14x/10 = 7x/5 m  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[D]** `1-0obtkt1` Write as a single fraction: (x + 1)/2 + (x − 3)/5.  
  **Answer:** (7x−1)/10 — also accepts: (7x-1)/10, 0.7x-0.1, 7x/10-1/10  
  *Hint/model:* Lowest common denominator 10: (5(x + 1) + 2(x − 3))/10 = (5x + 5 + 2x − 6)/10 = (7x − 1)/10  
  *Checked by:* sympy simplify(answer − expected) = 0

### Chapter 3
- **[A]** `3-1me77et` A $200 price rises by 10%, and then the new price rises by 10%. Find the final price.  
  **Answer:** 242 — also accepts: $242  
  *Hint/model:* 200 × 1.1 × 1.1 = 242. It is not a 20% rise, because the second 10% is worked out on $220  
  *Checked by:* sympy exact value
- **[A]** `3-1p7rbcb` $2000 is invested at 5% p.a., compounded yearly. Find the total value after 2 years.  
  **Answer:** 2205 — also accepts: $2205  
  *Hint/model:* 2000 × 1.05² = 2000 × 1.1025 = 2205  
  *Checked by:* sympy exact value
- **[B]** `3-0e5xiql` $4000 is invested at 5% p.a., compounded yearly, for 3 years. How much interest is earned?  
  **Answer:** 630.50 — also accepts: $630.50  
  *Hint/model:* 4000 × 1.05³ = 4630.50, so the interest is 4630.50 − 4000 = 630.50  
  *Checked by:* sympy exact decimal (no float rounding)
- **[B]** `3-1ac3n7e` A car costs $30 000. Each year it loses 20% of its value at the start of that year. Find its value after 3 years.  
  **Answer:** 15360 — also accepts: $15360, 15 360, $15 360  
  *Hint/model:* 30 000 × 0.8³ = 30 000 × 0.512 = 15 360  
  *Checked by:* sympy exact value
- **[B]** `3-1sdf4bi` Ria earns $24 per hour for the first 38 hours of a week. Extra hours are paid at time-and-a-half. Find her pay for a 42-hour week.  
  **Answer:** 1056 — also accepts: $1056  
  *Hint/model:* 38 × 24 = 912. Extra: 4 × (1.5 × 24) = 4 × 36 = 144. Total = 1056  
  *Checked by:* sympy exact value
- **[C]** `3-1ko6dod` $5000 is invested for 4 years. Plan A pays 6% p.a. simple interest. Plan B pays 5.5% p.a., compounded yearly. How much more interest does Plan A pay? Answer to the nearest cent.  
  **Answer:** 5.88 — also accepts: $5.88  
  *Hint/model:* Plan A: 5000 × 0.06 × 4 = 1200. Plan B: 5000 × 1.055⁴ − 5000 ≈ 1194.12. Difference = 1200 − 1194.12 = 5.88  
  *Checked by:* sympy value rounded to the stated d.p.
- **[C]** `3-1rir0i4` The table shows Australian income tax rates for 2026–27. Each rate applies only to the income in its own row. Find the income tax on a taxable income of $64 000. Do not include the Medicare levy.  
  **Answer:** 9720 — also accepts: $9720, 9 720, $9 720  
  *Hint/model:* First $18 200: no tax. Next: 15% of (45 000 − 18 200) = 15% of 26 800 = 4020. Last: 30% of (64 000 − 45 000) = 30% of 19 000 = 5700. Tax = 4020 + 5700 = 9720  
  *Figure:* freqtable, always shown  
  *Checked by:* sympy exact value
- **[D]** `3-1ovizuy` The table shows Australian income tax rates for 2026–27. Each rate applies only to the income in its own row. The Medicare levy is an extra 2% of the whole taxable income. How much of a taxable income of $64 000 is left after income tax and the Medicare levy?  
  **Answer:** 53000 — also accepts: $53000, 53 000, $53 000  
  *Hint/model:* Income tax: 15% of 26 800 + 30% of 19 000 = 4020 + 5700 = 9720. Medicare levy: 2% of 64 000 = 1280. Left: 64 000 − 9720 − 1280 = 53 000  
  *Figure:* freqtable, always shown  
  *Checked by:* sympy exact value
- **[D]** `3-0ck467i` An investment grows at 5% p.a., compounded yearly. After 2 years it is worth $6615. How much was invested?  
  **Answer:** 6000 — also accepts: $6000  
  *Hint/model:* P × 1.05² = 6615, so P = 6615 ÷ 1.1025 = 6000  
  *Checked by:* sympy exact value
- **[D]** `3-0m9pzg1` The population of a town falls by 5% each year. After how many whole years is it first below 80% of its starting size?  
  **Answer:** 5 — also accepts: 5 years  
  *Hint/model:* 0.95⁴ ≈ 0.815 (still above 0.8) and 0.95⁵ ≈ 0.774, so 5 years  
  *Checked by:* sympy exact value

### Chapter 6
- **[C]** `6-0dxqzrh` A plumber charges $80 to visit and $65 for each hour of work. Write a formula for the cost, C dollars, of n hours of work.  
  **Answer:** C=80+65n — also accepts: C=65n+80, 80+65n  
  *Hint/model:* Fixed cost 80 plus 65 for each of the n hours: C = 80 + 65n  
  *Checked by:* sympy simplify(answer − expected) = 0

### Chapter 8
- **[A]** `8-1pd1jzb` Write 45 000 in scientific notation.  
  **Answer:** 4.5 × 10⁴ — also accepts: 4.5x10^4  
  *Hint/model:* Move the decimal point 4 places: 45 000 = 4.5 × 10⁴  
  *Checked by:* sympy exact value and the form m × 10ⁿ with 1 ≤ m < 10
- **[A]** `8-0mo08yy` Write 0.000 71 in scientific notation.  
  **Answer:** 7.1 × 10⁻⁴ — also accepts: 7.1x10^-4, 7.1x10^(-4)  
  *Hint/model:* Move the decimal point 4 places to the right: 0.00071 = 7.1 × 10⁻⁴  
  *Checked by:* sympy exact value and the form m × 10ⁿ with 1 ≤ m < 10
- **[A]** `8-10y26qh` Write 3.2 × 10⁻³ as a decimal.  
  **Answer:** 0.0032 — also accepts: .0032  
  *Hint/model:* Divide 3.2 by 1000: 0.0032  
  *Checked by:* sympy exact decimal (no float rounding)
- **[A]** `8-0x81c4a` Round 47 382 to 2 significant figures.  
  **Answer:** 47000 — also accepts: 47 000  
  *Hint/model:* The first two significant figures are 4 and 7. The next digit is 3, so round down: 47 000  
  *Checked by:* sympy exact value
- **[B]** `8-0ngsrll` Round 0.060 48 to 3 significant figures.  
  **Answer:** 0.0605 — also accepts: —  
  *Hint/model:* Zeros at the front are not significant. The first three are 6, 0 and 4; the next digit is 8, so round up: 0.0605  
  *Checked by:* sympy exact decimal (no float rounding)
- **[B]** `8-15og14a` Find (3 × 10⁴) × (5 × 10³). Give your answer in scientific notation.  
  **Answer:** 1.5 × 10⁸ — also accepts: 1.5x10^8  
  *Hint/model:* 3 × 5 = 15 and 10⁴ × 10³ = 10⁷. 15 × 10⁷ = 1.5 × 10⁸  
  *Checked by:* sympy exact value and the form m × 10ⁿ with 1 ≤ m < 10
- **[B]** `8-09wf7fl` Find (8 × 10⁵) ÷ (2 × 10⁻²). Give your answer in scientific notation.  
  **Answer:** 4 × 10⁷ — also accepts: 4x10^7  
  *Hint/model:* 8 ÷ 2 = 4 and 10⁵ ÷ 10⁻² = 10⁵⁺² = 10⁷, so 4 × 10⁷  
  *Checked by:* sympy exact value and the form m × 10ⁿ with 1 ≤ m < 10
- **[B]** `8-0nwze9v` Evaluate 16^(3/4) without a calculator.  
  **Answer:** 8 — also accepts: —  
  *Hint/model:* 16^(1/4) = 2 and 2³ = 8  
  *Checked by:* sympy exact value
- **[B]** `8-0ro9q3p` Write 25^(−1/2) as a fraction.  
  **Answer:** 1/5 — also accepts: 0.2  
  *Hint/model:* 25^(1/2) = 5, and the negative index means the reciprocal: 1/5  
  *Checked by:* sympy exact value
- **[C]** `8-0jfeg5d` One sheet of paper is about 1 × 10⁻⁴ m thick. How many sheets are in a stack 5 cm high?  
  **Answer:** 500 — also accepts: 500 sheets, 5x10^2, 5×10²  
  *Hint/model:* 5 cm = 5 × 10⁻² m. (5 × 10⁻²) ÷ (1 × 10⁻⁴) = 5 × 10² = 500  
  *Checked by:* sympy exact value
- **[C]** `8-0apr33q` The mass of Earth is about 6 × 10²⁴ kg. The mass of the Moon is about 7.5 × 10²² kg. About how many times the mass of the Moon is the mass of Earth?  
  **Answer:** 80 — also accepts: 80 times  
  *Hint/model:* (6 × 10²⁴) ÷ (7.5 × 10²²) = 0.8 × 10² = 80  
  *Checked by:* sympy exact value
- **[C]** `8-1y7ji97` A rod is measured as 25 cm. The greatest possible error in this measurement is 0.5 cm. Write this error as a percentage of the measured length.  
  **Answer:** 2 — also accepts: 2%  
  *Hint/model:* 0.5 ÷ 25 × 100 = 2, so 2%  
  *Checked by:* sympy exact value
- **[D]** `8-0diu5pz` If a = 2 × 10⁵ and b = 4 × 10³, find a² ÷ b. Give your answer in scientific notation.  
  **Answer:** 1 × 10⁷ — also accepts: 1x10^7, 10^7  
  *Hint/model:* a² = 4 × 10¹⁰. (4 × 10¹⁰) ÷ (4 × 10³) = 1 × 10⁷  
  *Checked by:* sympy exact value and the form m × 10ⁿ with 1 ≤ m < 10

### Chapter 11
- **[A]** `11-1l93b80` Write down the equation of the vertical line through (4, −1).  
  **Answer:** x=4 — also accepts: —  
  *Hint/model:* Every point on a vertical line has the same x-coordinate, so x = 4  
  *Checked by:* script comparison
- **[A]** `11-0vrlu9p` Write down the equation of the horizontal line through (−2, 6).  
  **Answer:** y=6 — also accepts: —  
  *Hint/model:* Every point on a horizontal line has the same y-coordinate, so y = 6  
  *Checked by:* script comparison

### Chapter 12
- **[A]** `12-0kq0fwk` The Venn diagram shows how many of 30 students do music and how many do sport. One student is chosen at random. Find the probability that the student does both.  
  **Answer:** 1/6 — also accepts: 5/30  
  *Hint/model:* 5 students are in both circles: 5/30 = 1/6  
  *Figure:* venn, always shown  
  *Checked by:* sympy exact value
- **[A]** `12-09h4ysa` The two-way table shows how 50 students travel to school. One student is chosen at random. Find the probability that the student walks.  
  **Answer:** 9/25 — also accepts: 18/50  
  *Hint/model:* 18 of the 50 students walk: 18/50 = 9/25  
  *Figure:* twoway, always shown  
  *Checked by:* sympy exact value
- **[B]** `12-1xxpfgu` The Venn diagram shows how many of 30 students do music and how many do sport. One student is chosen at random. Find the probability that the student does music or sport (or both).  
  **Answer:** 13/15 — also accepts: 26/30  
  *Hint/model:* 12 + 5 + 9 = 26 students: 26/30 = 13/15  
  *Figure:* venn, always shown  
  *Checked by:* sympy exact value
- **[B]** `12-0xgb089` The two-way table shows how 50 students travel to school. One student is chosen at random. Find the probability that the student is in Year 10 or catches the bus (or both).  
  **Answer:** 19/25 — also accepts: 38/50  
  *Hint/model:* Bus: 32. Year 10 and not by bus: 6. 32 + 6 = 38, so 38/50 = 19/25. Do not count the 14 students who are both twice  
  *Figure:* twoway, always shown  
  *Checked by:* sympy exact value
- **[C]** `12-06i5jdy` A spinner is spun 200 times and lands on red 74 times. Use this result to estimate how many times it lands on red in 500 spins.  
  **Answer:** 185 — also accepts: 185 times  
  *Hint/model:* Relative frequency = 74/200 = 0.37. 0.37 × 500 = 185  
  *Checked by:* sympy exact value
- **[C]** `12-1ia2dtx` The Venn diagram shows 40 students. Find the probability that a student chosen at random plays tennis.  
  **Answer:** 19/40 — also accepts: —  
  *Hint/model:* Both: 40 − 14 − 11 − 7 = 8. Tennis: 11 + 8 = 19, so 19/40  
  *Figure:* venn, always shown  
  *Checked by:* sympy exact value
- **[D]** `12-1hnm5ha` In a group of 40 people, 22 have a dog, 15 have a cat and 8 have neither. One person is chosen at random. Find the probability that the person has exactly one of these pets.  
  **Answer:** 27/40 — also accepts: —  
  *Hint/model:* 40 − 8 = 32 have a pet. 22 + 15 − 32 = 5 have both. Exactly one: 32 − 5 = 27, so 27/40  
  *Checked by:* sympy exact value

### Chapter 14
- **[A]** `14-0no0chs` How many solutions do the simultaneous equations y = 2x + 3 and y = 2x − 1 have?  
  **Answer:** 0 — also accepts: none, no solutions, no solution, zero  
  *Hint/model:* Both lines have gradient 2, so they are parallel and never meet: no solutions  
  *Checked by:* sympy exact value
- **[B]** `14-0lar56i` Use the graph of the lines y = x + 1 and y = −x + 5. What is the value of x where the lines meet?  
  **Answer:** 2 — also accepts: x=2  
  *Hint/model:* The lines cross at (2, 3), so x = 2. Check: 2 + 1 = 3 and −2 + 5 = 3  
  *Figure:* grid, always shown  
  *Checked by:* sympy exact value

### Chapter 15
- **[A]** `15-1ovrsyv` Simplify 6x²/(9x).  
  **Answer:** 2x/3 — also accepts: (2x)/3, 2/3x  
  *Hint/model:* 6/9 = 2/3 and x²/x = x, so 2x/3  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** `15-1np0une` Simplify (x² − 9)/(x + 3).  
  **Answer:** x−3 — also accepts: x-3, (x-3)  
  *Hint/model:* x² − 9 = (x + 3)(x − 3). Cancel (x + 3) to get x − 3  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** `15-08ehxfk` Simplify (x² + 5x + 6)/(x² − 4).  
  **Answer:** (x+3)/(x−2) — also accepts: (x+3)/(x-2)  
  *Hint/model:* (x + 2)(x + 3) ÷ ((x + 2)(x − 2)) = (x + 3)/(x − 2)  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[B]** `15-1a9kff7` Write as a single fraction: 2/x + 3/x².  
  **Answer:** (2x+3)/x² — also accepts: (2x+3)/x^2, (2x+3)/(x^2)  
  *Hint/model:* Lowest common denominator x²: 2x/x² + 3/x² = (2x + 3)/x²  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** `15-0np4h02` Mia drives x km to the coast at 60 km/h and returns by the same road at 40 km/h. Write her total driving time, in hours, as a single fraction in simplest form.  
  **Answer:** x/24 — also accepts: 1/24x, x/24 hours, x/24 h  
  *Hint/model:* x/60 + x/40 = 2x/120 + 3x/120 = 5x/120 = x/24  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[D]** `15-0ozqy6z` Write as a single fraction: 1/(x + 1) + 1/(x + 2).  
  **Answer:** (2x+3)/((x+1)(x+2)) — also accepts: (2x+3)/(x+1)(x+2), (2x+3)/((x+2)(x+1)), (2x+3)/(x+2)(x+1), (2x+3)/(x²+3x+2)  
  *Hint/model:* Common denominator (x + 1)(x + 2): ((x + 2) + (x + 1))/((x + 1)(x + 2)) = (2x + 3)/((x + 1)(x + 2))  
  *Checked by:* sympy simplify(answer − expected) = 0

### Chapter 16
- **[B]** `16-12thr6a` A triangular prism has right-angled triangle ends with sides 3 cm, 4 cm and 5 cm. The prism is 10 cm long. Find its total surface area.  
  **Answer:** 132 — also accepts: 132 cm², 132 cm^2  
  *Hint/model:* Two triangles: 2 × (½ × 3 × 4) = 12. Three rectangles: (3 + 4 + 5) × 10 = 120. Total = 132 cm²  
  *Figure:* solid (triprism), helpful  
  *Checked by:* sympy exact value
- **[B]** `16-1jugmbq` Find the total surface area of a closed cylinder with radius 4 cm and height 6 cm (in terms of π).  
  **Answer:** 80π — also accepts: 80π cm²  
  *Hint/model:* Two circles: 2 × π × 4² = 32π. Curved surface: 2π × 4 × 6 = 48π. Total = 80π cm²  
  *Figure:* solid (cyl), helpful  
  *Checked by:* sympy simplify(answer − expected) = 0
- **[C]** `16-1qo10ez` A cylindrical tin with no lid has radius 5 cm and height 12 cm. The outside, including the base, is painted. Find the painted area, to the nearest square centimetre.  
  **Answer:** 456 — also accepts: 456 cm²  
  *Hint/model:* One circle: 25π. Curved surface: 2π × 5 × 12 = 120π. Total = 145π ≈ 456 cm²  
  *Figure:* solid (cyl), helpful  
  *Checked by:* sympy value rounded to the stated d.p.

### Chapter 18
- **[A]** `18-1fvycz1` The graph shows a car’s distance from home during a trip. For how many hours did the car stop?  
  **Answer:** 2 — also accepts: 2 hours  
  *Hint/model:* The graph is flat from 1 h to 3 h, so the car stopped for 2 hours  
  *Figure:* line, always shown  
  *Checked by:* sympy exact value
- **[B]** `18-1ni3v7n` The graph shows a car’s distance from home during a trip. Find its average speed, in km/h, after the stop.  
  **Answer:** 70 — also accepts: 70 km/h  
  *Hint/model:* From 3 h to 5 h the car goes from 60 km to 200 km: 140 km in 2 h = 70 km/h  
  *Figure:* line, always shown  
  *Checked by:* sympy exact value
- **[C]** `18-051c66p` A tank holds 60 L of water. Water flows out at a steady 4 L per minute. Write a formula for the volume, V litres, left after t minutes.  
  **Answer:** V=60−4t — also accepts: V=60-4t, 60-4t  
  *Hint/model:* Start with 60 and take away 4 for each minute: V = 60 − 4t  
  *Checked by:* sympy simplify(answer − expected) = 0

### Chapter 19
- **[A]** `19-06yvb5g` The table shows how long 20 students took to solve a puzzle. How many students took less than 20 minutes?  
  **Answer:** 10 — also accepts: 10 students  
  *Hint/model:* Add the first two groups: 4 + 6 = 10  
  *Figure:* freqtable, always shown  
  *Checked by:* sympy exact value
- **[B]** `19-14adq4h` The table shows how long 20 students took to solve a puzzle. Use the middle of each group (5, 15, 25 and 35 minutes) to estimate the mean time, in minutes.  
  **Answer:** 19 — also accepts: 19 minutes  
  *Hint/model:* (5×4 + 15×6 + 25×8 + 35×2) ÷ 20 = 380 ÷ 20 = 19  
  *Figure:* freqtable, always shown  
  *Checked by:* sympy exact value
- **[B]** `19-0a3m8yr` The back-to-back stem-and-leaf plot shows the test marks of two classes. Find the difference between the two medians.  
  **Answer:** 6 — also accepts: 6 marks  
  *Hint/model:* Each class has 7 marks, so the median is the 4th. Class A: 52, 58, 61, 64, … gives 64. Class B: 55, 63, 66, 70, … gives 70. 70 − 64 = 6  
  *Figure:* freqtable, always shown  
  *Checked by:* sympy exact value
- **[C]** `19-0f9nzgf` The table shows how long 20 students took to solve a puzzle. What percentage of the students took 20 minutes or more?  
  **Answer:** 50 — also accepts: 50%  
  *Hint/model:* 8 + 2 = 10 students. 10 ÷ 20 × 100 = 50%  
  *Figure:* freqtable, always shown  
  *Checked by:* sympy exact value
- **[D]** `19-1ez5a06` A grouped table has group centres 5, 15 and 25. Their frequencies are 3, x and 5. The estimated mean is 17. Find x.  
  **Answer:** 2 — also accepts: x=2  
  *Hint/model:* (15 + 15x + 125) ÷ (8 + x) = 17, so 140 + 15x = 136 + 17x and x = 2  
  *Checked by:* sympy exact value

<!-- y9-additions:end -->
