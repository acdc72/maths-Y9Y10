# OC-style question bank — Phases 4b-1, 4b-2 and 4b-3 (150 questions in three batches)

Our own OC-style questions for the **OC mock test** of the Years 5–6 course (s3, `docs/mock-test-4a.md` section 9).
Nothing here is shown anywhere else in the app. Batch 1 (50 questions) came with Phase 4b-1 (PR #43), batch 2 (50 more)
with Phase 4b-2 (PR #44), and batch 3 (the last 50) with Phase 4b-3, branch `feature/oc-bank-4b3`. Batches 1 and 2 are
unchanged: their 100 questions are byte-identical to main.

## 1. Purpose and place in the app

- The bank is **not a course**: no picker entry, no home page, no Practice, no Review mistakes, no daily goal, and it
  is not in the diagram gallery. `index.html` loads `content/oc.js` only when an OC mock paper is built or a paper with
  oc questions is reviewed (`OC_BANK`, version = the first 10 hex of the file's sha256). `tests/oc-bank.test.js` proves
  that no oc question, hint or figure can appear anywhere except the mock test screen and its review.
- The mock paper after Phase 4b-3 (the last planned mix): oc 20 (Number and algebra 10, Measurement and space 7,
  Statistics and probability 3) + s3 Level 3 15 (7 / 7 / 1). The topic is the oc "unit" for the unit cap and the no-neighbours rule.
- `content/oc.js` is generated: edit only `tests/sympy_oc_bank.py` and run `python tests/sympy_oc_bank.py --write`
  (it rewrites `content/oc.js`, the oc version in `index.html` and the generated part of this file). The file holds
  batch 1 first, in its Phase 4b-1 order, then batch 2, then batch 3.

## 2. Level and wording

- **Level:** OC Mathematical Reasoning (Year 4 students, Stage 2–3 content, reasoning harder than routine), at least
  as demanding as s3 Level 3. Never Stage 4 content: no algebra symbols to solve, no negative-number arithmetic, no π.
- **No calculator:** whole numbers and simple fractions or decimals; mental or short written working.
- **Our own questions only.** No NESA, Cambridge or commercial OC-prep wording or questions, not even reworded. The
  classic puzzle *types* (a painted cube, page numbers, the worst case of drawing counters, the sum 1 + 2 + … + 8,
  two balances of fruit) are general mathematics; the numbers, contexts and wording here are new.
- Names are the made-up first names of the s2 and s3 banks.

## 3. Fields

`q`; `mc`, exactly 5 different options; `a`, the key letter; `h`, the full working, ending "So the answer is X:
<option>."; `strategy`, a tag from the s3 list (one new tag, below); `fig` (optional, existing figure types only);
`strand`; `topic`; `type` (word, pattern, spatial or data). The **why note** of each wrong option (the mistake it
models, for example "added instead of multiplied") is kept in the generator and shown only in this file, never in the
app. A question of a later batch in a topic an earlier batch has carries a **"differs from batch 1 because …"** (batch
2) or **"differs from batches 1 and 2 because …"** (batch 3) note, also only here. The batch is not a field in
`content/oc.js` (adding one would change the earlier batches' bytes); it is the position in the file (the first 50, the
next 50, the last 50) and is shown on each question below.

New strategy tag (none of the s3 tags fitted): **Think of the worst case** (the counters question, batch 1). Batches 2
and 3 add no new tag.

## 4. Rules the generator checks (`python tests/sympy_oc_bank.py`)

- Every key computed (sympy `Rational`, exact integer code for counting and puzzles, a cube-folding routine for the
  nets, a model check for the "must be true" question); the key option equals the computed answer and no wrong option
  does; no two options equal in value (so never "0.5" and "1/2"); no option is a bare letter A–E.
- Mix of each batch: Number and algebra 25, Measurement and space 17, Statistics and probability 8; each type at least
  8; at most 8 questions of one topic; each key letter 8–12 times (each batch's keys are placed on their own, so a later
  batch never moves an earlier key). Batch 1: at least 8 topics. Batch 2: at least 4 topics batch 1 does not have.
  Batch 3: at least 3 topics batches 1–2 do not have.
- The whole bank: at most 20 questions of one topic (14 until Phase 4b-3); each topic in one strand; a topic name at most
  30 characters.
- The base ref's batches byte-identical (`OC_BASE_REF`, default origin/main: batches 1–2 before the 4b-3 merge, all three
  after it): its questions are the first lines of `content/oc.js`, with the same text, options, keys, hints and figures,
  so the same IDs.
- No near-duplicates: no question shares 60% or more of its words with a question of an earlier batch once numbers are
  made "#" and names "N" (a word-overlap check; the "differs" notes and this review are the real test).
- Every wrong option has its why note; every hint ends with the key and its option; every strategy tag is known; every
  question of a later batch in a topic an earlier batch has carries its "differs" note.
- Figures: existing types only; every cube net folds into a cube; the figure suites check every oc figure with the
  courses' rules (drawn to scale, the answer never in the figure or its alt text except data values to read, labels
  8 units apart, fits at 320 px, nets folded, both fonts); `tests/oc-bank.test.js` checks that the engine draws every
  oc figure (it draws nothing for a figure it refuses, such as a ruler with millimetre marks over 14 cm).
- **Stage 3 only: one-step chance.** No question asks for the chance of a two-step experiment (two spins, two rolls,
  two draws, a coin and a die, …: Stage 4). An expected count over many one-step trials ("rolled 60 times, about how
  many …") is one-step chance. The generator checks every chance question's wording, with two deliberate faults.
- No negative number, π, square root or letter equation; a number of 4 or more digits only grouped with U+202F; names
  from the made-up list.
- `content/oc.js`, the version in `index.html` and the generated part below are up to date.

## 5. Decisions for the owner to check (batch 1, Phase 4b-1)

1. **Topics** (9): Money and shopping, Rates and sharing, Number patterns, Number puzzles (Number and algebra); Time
   problems, Nets and cubes, Shapes and symmetry (Measurement and space); Data displays, Logic and chance (Statistics
   and probability). Time questions are Measurement and space, as in the syllabus.
2. **Types:** word 16, pattern 13, spatial 13, data 8. The Statistics and probability questions are all "data"
   (tables, graphs, a Venn-type count, a "must be true" question and a worst-case question).
3. **Net letters:** the first net's faces are G, H, J, K, M, N, not A–F, so an option is never read as an option
   letter ("A: B").
4. **One new strategy tag**, "Think of the worst case".
5. **Two-way and data questions** keep their "?" cells solvable and never print the answer.

## 6. Decisions for the owner to check (batch 2, Phase 4b-2)

1. **Six new topics:** Fractions and decimals (7), Place value and estimation (6) (Number and algebra); Area and volume
   (6), Angles (4), Length, mass and capacity (4) (Measurement and space); Chance and likelihood (4) (Statistics and
   probability). The other 19 batch-2 questions are in batch-1 topics, each with its "differs" note: Number patterns 3,
   Number puzzles 5, Money and shopping 2, Rates and sharing 2, Time problems 3, Data displays 4.
2. **Types:** word 20, pattern 12, spatial 10, data 8.
3. **Stage 3 content only:** a 25% discount, fractions of amounts and of the rest, decimals in metres and litres,
   chance as a fraction, expected counts ("about how many times"), a sector graph read with halves and quarters, a line
   graph. No mean, median, mode or range (Stage 4) and no ratio notation ("for every 3 … 5" instead).
   PR #44 review: the two-spin question ("Jun spins it twice and adds the two numbers", `oc-0szvnfg`) was two-step
   chance, which is Stage 4. It is replaced in its place (question 94, key D, same topic, type and strand) by a one-step
   spinner question, `oc-0bhx090` (strategy "Use the fraction"). The bank was not live, so no saved attempt has the old ID.
   The options are listed smallest first like every numeric question (A 1/8, B 1/4), so A and B are the other way
   round from the review's list; the key is D either way.
4. **Figures** (12, existing types only): an L-shape (rectilinear), half squares (squares), a fraction bar, a jug and a
   kitchen scale dial, two angle figures (angpoint, to scale), a column graph, a line graph, a sector graph and two
   tables. The bus timetable is a table with the caption "Bus timetable" and `compact: true` (it fits a 320 px card).
   The sector graph's sectors are in the order Tennis, Netball, Swimming, Soccer, so the names of the two small sectors
   are apart (in another order a pointer ran through "Swimming"). Its alt text gives each sector's value (data), so the
   question asks for Soccer or Tennis together (15), which is not a value shown.
5. **Key spread:** numeric options are always listed smallest or largest first, so a key is fixed by where the answer
   falls among its options. In 15 questions one distractor was chosen so the spread is 8–12 per letter (A 9, B 10,
   C 12, D 10, E 9); each is still a named mistake.
6. **Two batch-2 questions were reworded** after the word-overlap check matched them to batch 1 (the structures were
   already different): the fractions-of-the-rest question is about pages of a book (not money, like Kai's working
   backwards), and the half-squares area question says the squares are cut along a diagonal (not like the perimeter
   question's wording).

## 7. Decisions for the owner to check (batch 3, Phase 4b-3)

1. **Three new topics** (the brief asked for at least 3): Multiplication and division (7: splitting, halving and
   doubling, compensation, remainders, factor pairs), Position, maps and directions (5: grid routes, turns with a
   compass, a map scale, a first-quadrant coordinate, a walk) and 3D objects and views (4: prism edges, a front view
   of cubes, faces, edges and vertices, shortest routes on a cube). "Multiplication and division" is the topic name
   (the suggested "… strategies" is longer than the 30-character topic name the mock test shows). The other 34 batch-3
   questions are in earlier topics, each with its "differs from batches 1 and 2 because …" note.
2. **Logic puzzles** (ordering in a line, ordering by height) are in the existing topic Logic and chance (Statistics and
   probability), like batch 1's "must be true" question, so the strand counts stay 25 / 17 / 8.
3. **Types:** word 17, pattern 14, spatial 11, data 8. **Keys:** A 10, B 10, C 12, D 9, E 9 (in one question, 16 × 35 =
   8 × ?, the option 17.5 "halved both numbers" became 140 "multiplied 35 by 4" so the key spread fits).
4. **Topic sizes:** at most 7 of a topic in batch 3; the largest bank topic is Number puzzles with 15 (the cap is now 20).
5. **The coordinate question** has no figure (a coordinate answer would need a sketch, and the corners are in the text).
   The grid routes and turns questions use the grid map (cells, as in s2 and s3), not coordinates.
6. **Figures** (7, existing types only): two grid maps, cubes, a ruler, a column graph with boys and girls side by side
   (`vals2`), a dot plot and a picture graph. Fixes made after the figure checks:
   - The ruler was 15 cm with millimetre marks, which the engine does not draw (at most 14 cm with mm marks). At 14 cm
     its last number touched the end of the ruler in DejaVu Sans, so it is now 11 cm with the pencil from 1 cm to
     10.5 cm. `tests/oc-bank.test.js` now checks that every oc figure is drawn.
   - In the picture graph question the key ("= 4 books") printed the answer, and then the History row's 3 symbols put
     the next answer (3) in the alt text; the new key is 8 books a symbol and History has 8 books (2 symbols).
   - The cubes question says which row is the front row, as the picture is drawn from the front right.
7. **One-step chance only**: the three chance questions are one draw or one spin (the 200-spin question works from
   results back to the spinner, one-step chance).

<!-- generated by tests/sympy_oc_bank.py --write: everything below this line -->

## The mix

**Batch 1** (50 questions)

| Strand | word | pattern | spatial | data | Total |
|---|---|---|---|---|---|
| Number and algebra | 12 | 13 | 0 | 0 | 25 |
| Measurement and space | 4 | 0 | 13 | 0 | 17 |
| Statistics and probability | 0 | 0 | 0 | 8 | 8 |
| Total | 16 | 13 | 13 | 8 | 50 |

**Batch 2** (50 questions)

| Strand | word | pattern | spatial | data | Total |
|---|---|---|---|---|---|
| Number and algebra | 12 | 12 | 1 | 0 | 25 |
| Measurement and space | 8 | 0 | 9 | 0 | 17 |
| Statistics and probability | 0 | 0 | 0 | 8 | 8 |
| Total | 20 | 12 | 10 | 8 | 50 |

**Batch 3** (50 questions)

| Strand | word | pattern | spatial | data | Total |
|---|---|---|---|---|---|
| Number and algebra | 11 | 14 | 0 | 0 | 25 |
| Measurement and space | 6 | 0 | 11 | 0 | 17 |
| Statistics and probability | 0 | 0 | 0 | 8 | 8 |
| Total | 17 | 14 | 11 | 8 | 50 |

**The whole bank** (150 questions)

| Strand | word | pattern | spatial | data | Total |
|---|---|---|---|---|---|
| Number and algebra | 35 | 39 | 1 | 0 | 75 |
| Measurement and space | 18 | 0 | 33 | 0 | 51 |
| Statistics and probability | 0 | 0 | 0 | 24 | 24 |
| Total | 53 | 39 | 34 | 24 | 150 |

| Topic | Strand | Batch 1 | Batch 2 | Batch 3 | Bank |
|---|---|---|---|---|---|
| Money and shopping | Number and algebra | 6 | 2 | 3 | 11 |
| Rates and sharing | Number and algebra | 6 | 2 | 2 | 10 |
| Number patterns | Number and algebra | 7 | 3 | 3 | 13 |
| Number puzzles | Number and algebra | 6 | 5 | 4 | 15 |
| Fractions and decimals | Number and algebra | 0 | 7 | 4 | 11 |
| Place value and estimation | Number and algebra | 0 | 6 | 2 | 8 |
| Multiplication and division | Number and algebra | 0 | 0 | 7 | 7 |
| Time problems | Measurement and space | 4 | 3 | 2 | 9 |
| Nets and cubes | Measurement and space | 7 | 0 | 0 | 7 |
| Shapes and symmetry | Measurement and space | 6 | 0 | 2 | 8 |
| Area and volume | Measurement and space | 0 | 6 | 2 | 8 |
| Angles | Measurement and space | 0 | 4 | 0 | 4 |
| Length, mass and capacity | Measurement and space | 0 | 4 | 2 | 6 |
| Position, maps and directions | Measurement and space | 0 | 0 | 5 | 5 |
| 3D objects and views | Measurement and space | 0 | 0 | 4 | 4 |
| Data displays | Statistics and probability | 5 | 4 | 3 | 12 |
| Logic and chance | Statistics and probability | 3 | 0 | 2 | 5 |
| Chance and likelihood | Statistics and probability | 0 | 4 | 3 | 7 |

Keys, batch 1: A 10, B 10, C 10, D 10, E 10.

Keys, batch 2: A 9, B 10, C 12, D 10, E 9.

Keys, batch 3: A 10, B 10, C 12, D 9, E 9.

## Questions

150 questions, grouped by strand and topic. Every answer and option below was computed in tests/sympy_oc_bank.py. The key is in bold;
each wrong option shows the mistake it models (its "why" note, not shown in the app). A question of a later batch in a topic an earlier
batch has says how it differs from the earlier batches.

### Number and algebra

#### Money and shopping

##### `oc-1vj5mgs` · batch 1 · word · List systematically

- **Question:** A café sells muffins for $3 each, or in packs of 4 for $10. Ella needs at least 11 muffins. What is the least amount she can pay?
- **Options:** A $26 (bought only 10 muffins (2 packs and 2 single muffins)) · B $27.50 (used the pack price for every muffin ($2.50 each), but muffins are sold only one at a time or in packs of 4) · **C $29** (right) · D $30 (bought 3 packs (12 muffins) without checking a mix of packs and single muffins) · E $33 (bought every muffin on its own)
- **Answer:** C
- **Figure:** none
- **Hint:** Try each number of packs. 0 packs: 11 × $3 = $33. 1 pack: $10 + 7 × $3 = $31. 2 packs: $20 + 3 × $3 = $29. 3 packs: $30 (12 muffins). The least is $29. So the answer is C: $29.

##### `oc-0zyg064` · batch 1 · word · Working backwards

- **Question:** Kai spent half of his money on a book. Then he spent $6 on lunch. He had $9 left. How much money did Kai have at the start?
- **Options:** A $15 (added the $6 back but forgot to double) · B $18 (doubled the $9 and forgot the $6 lunch) · C $24 (undid the steps in the wrong order: doubled $9 first, then added $6) · **D $30** (right) · E $60 (doubled twice, once for each step)
- **Answer:** D
- **Figure:** none
- **Hint:** Work backwards from the end. Before lunch he had $9 + $6 = $15. That was half of his money, so at the start he had 2 × $15 = $30. So the answer is D: $30.

##### `oc-1f4oijw` · batch 1 · word · Work step by step

- **Question:** Mia buys a sandwich for $7.35 and pays with a $10 note. Her change is given with the fewest possible coins (5c, 10c, 20c, 50c, $1 and $2 coins). How many coins does she get?
- **Options:** A 2 (counted the dollars as one coin and the cents as one coin) · B 3 (forgot the 5c coin) · **C 4** (right) · D 5 (worked out the change as $3.65 (took 7 from 10 as 3 but did not take the cents from the dollar)) · E 7 (counted the coins that make $7.35, the price, not the change)
- **Answer:** C
- **Figure:** none
- **Hint:** Change: $10 − $7.35 = $2.65. $2.65 = $2 + 50c + 10c + 5c. That is 4 coins. So the answer is C: 4.

##### `oc-00kl54z` · batch 1 · word · Unit rate

- **Question:** Juice is sold in 2 L bottles for $3.60 each, or in 500 mL cartons for $1.20 each. Leo needs 4 L of juice. How much does he save if he buys only bottles instead of only cartons?
- **Options:** **A $2.40** (right) · B $4.80 (used 4 cartons (as if a carton held 1 L) and gave their cost) · C $7.20 (gave the cost of the bottles) · D $9.60 (gave the cost of the cartons) · E $16.80 (added the two costs instead of finding the difference)
- **Answer:** A
- **Figure:** none
- **Hint:** Bottles: 4 L ÷ 2 L = 2 bottles, 2 × $3.60 = $7.20. Cartons: 4 L = 4000 mL, 4000 ÷ 500 = 8 cartons, 8 × $1.20 = $9.60. Saving: $9.60 − $7.20 = $2.40. So the answer is A: $2.40.

##### `oc-1dmi73k` · batch 1 · word · Bar model

- **Question:** Ruby and Sam share $45. Ruby gets $9 more than Sam. How much does Sam get?
- **Options:** A $36 (took $9 from $45 and stopped) · B $31.50 (added $9 to half of $45 (Ruby's share if she got $9 more than half)) · C $27 (gave Ruby's share) · D $22.50 (halved $45 and ignored the $9) · **E $18** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Take away the extra $9 that only Ruby gets: $45 − $9 = $36. The rest is shared equally: $36 ÷ 2 = $18 each. Sam gets $18 (Ruby gets $27). So the answer is E: $18.

##### `oc-0mtsn6r` · batch 1 · word · Guess and check

- **Question:** Tickets to a show cost $12 for an adult and $7 for a child. A group of 9 people paid $83 altogether. How many children were in the group?
- **Options:** A 3 (divided $83 by $12 (about 6 adults) and took that from 9) · B 4 (gave the number of adults) · **C 5** (right) · D 7 (shared the extra $20 out in $12 lots (about 2 adults) instead of $5 lots) · E 11 (divided $83 by $7 and dropped the remainder)
- **Answer:** C
- **Figure:** none
- **Hint:** If all 9 were children: 9 × $7 = $63. The group paid $20 more. Each adult costs $5 more than a child: $20 ÷ $5 = 4 adults. Children: 9 − 4 = 5. Check: 4 × $12 + 5 × $7 = $48 + $35 = $83. So the answer is C: 5.

##### `oc-1w2i7ef` · batch 2 · word · Work step by step

- **Question:** A jacket costs $40. In a sale the price is cut by 25%. Kofi also has a voucher for $5 off the sale price. How much does he pay?
- **Options:** A $15 (gave the total amount taken off) · **B $25** (right) · C $30 (took off only the 25%) · D $35 (took off only the $5) · E $40 (gave the price before the sale)
- **Answer:** B
- **Figure:** none
- **Hint:** 25% of $40 is a quarter: $40 ÷ 4 = $10. Sale price: $40 − $10 = $30. With the voucher: $30 − $5 = $25. So the answer is B: $25.
- **Differs from batch 1 because** batch 1 has no percentage discount; here a percentage and then an amount are taken off.

##### `oc-1caarpp` · batch 2 · word · Unit rate

- **Question:** Apples cost $4.80 a kilogram. Zara buys 750 g of apples. How much does she pay?
- **Options:** **A $3.60** (right) · B $4.05 (took 75 cents off the price) · C $4.80 (gave the price of a whole kilogram) · D $6.40 (divided by 3/4 instead of multiplying) · E $36 (used 750 g as 7.5 kg)
- **Answer:** A
- **Figure:** none
- **Hint:** 750 g is 3/4 of a kilogram. $4.80 ÷ 4 = $1.20 for 250 g. 3 × $1.20 = $3.60 for 750 g. So the answer is A: $3.60.
- **Differs from batch 1 because** batch 1 compares deals and finds change; here a price per kilogram is used for part of a kilogram.

##### `oc-1j1s1gr` · batch 3 · word · Working backwards

- **Question:** A phone plan costs $15 a month plus 10c for each text. In March, Lily's bill was $23.40. How many texts did she send?
- **Options:** A 8.4 (gave the dollars left for texts as the number of texts) · **B 84** (right) · C 150 (divided the $15 by 10c) · D 234 (divided the whole bill by 10c) · E 840 (used 1c for each text)
- **Answer:** B
- **Figure:** none
- **Hint:** Take off the monthly cost: $23.40 − $15 = $8.40. $8.40 is 840 cents. 840 ÷ 10 = 84 texts. So the answer is B: 84.
- **Differs from batches 1 and 2 because** a fixed charge is taken off before dividing by the price of one text, where batch 1 mixes two prices in one group.

##### `oc-1fjasaa` · batch 3 · word · Lowest common multiple

- **Question:** A shop buys pens at 6 for $4 and sells them at 4 for $3. How many pens must it sell to make a profit of $10?
- **Options:** A 12 (found that 12 pens make $1 profit but did not multiply by 10) · B 40 (took $1 profit for each pack of 4 sold) · C 60 (took $1 profit for each pack of 6 bought) · D 100 (thought each 10 pens (6 + 4) make $1) · **E 120** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** 12 pens cost 2 × $4 = $8 (two packs of 6) and sell for 3 × $3 = $9 (three packs of 4). So 12 pens make $1 profit. For $10: 10 × 12 = 120 pens. So the answer is E: 120.
- **Differs from batches 1 and 2 because** it finds the profit on a number of pens that fits both pack sizes, where batch 1 compares the cost of two pack sizes for one buyer.

##### `oc-12vka05` · batch 3 · word · Guess and check

- **Question:** A bookshop gives 1 free book for every 3 books you buy. Each book costs $8. Leo wants to go home with 10 books. What is the least he can pay?
- **Options:** A $56 (bought 7 books, which with 2 free make only 9) · B $60 (took a quarter off the price of 10 books) · **C $64** (right) · D $72 (bought 9 books) · E $80 (paid for all 10 books)
- **Answer:** C
- **Figure:** none
- **Hint:** Buying 7 books gives 2 free: 9 books, not enough. Buying 8 books gives 2 free (for 6 of them): 10 books. 8 × $8 = $64. So the answer is C: $64.
- **Differs from batches 1 and 2 because** the offer gives free books and he must reach a number of books, where batch 1 buys packs at a cheaper pack price.

#### Rates and sharing

##### `oc-1qpvdie` · batch 1 · word · Find the rate

- **Question:** 3 taps, all running at the same speed, fill a tank in 12 minutes. How long would 4 of these taps take to fill the same tank?
- **Options:** **A 9 min** (right) · B 11 min (took off 1 minute for the extra tap) · C 13 min (added 1 minute for the extra tap) · D 16 min (thought more taps take longer (12 ÷ 3 × 4)) · E 36 min (gave the time one tap would take)
- **Answer:** A
- **Figure:** none
- **Hint:** One tap alone would take 3 × 12 = 36 minutes. 4 taps share the work: 36 ÷ 4 = 9 minutes. So the answer is A: 9 min.

##### `oc-13v3s0e` · batch 1 · word · Unit rate

- **Question:** Machine A fills 45 bottles in 5 minutes. Machine B fills 60 bottles in 4 minutes. Working together, how many bottles do they fill in 8 minutes?
- **Options:** A 840 (added 45 and 60, then multiplied by 8) · **B 192** (right) · C 120 (gave only machine B's bottles) · D 105 (added 45 and 60 and stopped) · E 72 (gave only machine A's bottles)
- **Answer:** B
- **Figure:** none
- **Hint:** Machine A: 45 ÷ 5 = 9 bottles a minute. Machine B: 60 ÷ 4 = 15 bottles a minute. Together: 9 + 15 = 24 bottles a minute. 8 minutes: 8 × 24 = 192. So the answer is B: 192.

##### `oc-08oux95` · batch 1 · word · Bar model

- **Question:** A pancake recipe uses 2 cups of flour for every 3 cups of milk. Zara uses 15 cups of flour and milk altogether. How many cups of milk does she use?
- **Options:** A 5 (divided 15 by 3) · B 6 (gave the cups of flour) · C 7.5 (shared 15 equally between flour and milk) · **D 9** (right) · E 10 (found 2 out of every 3 cups (15 ÷ 3 × 2))
- **Answer:** D
- **Figure:** none
- **Hint:** Each batch is 2 + 3 = 5 cups. 15 ÷ 5 = 3 batches. Milk: 3 × 3 = 9 cups. So the answer is D: 9.

##### `oc-0fyhri0` · batch 1 · word · Find the rate

- **Question:** Omar can paint a fence on his own in 6 hours. Lily can paint the same fence on her own in 3 hours. How long will it take them to paint the fence together?
- **Options:** A 9 h (added the two times) · B 6 h (gave Omar's time on his own) · C 4.5 h (took the middle of 6 and 3 hours) · D 3 h (gave Lily's time on her own) · **E 2 h** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** In 6 hours Omar paints 1 fence and Lily paints 2 fences: 3 fences in 6 hours. So 1 fence takes 6 ÷ 3 = 2 hours. So the answer is E: 2 h.

##### `oc-0ueu7mr` · batch 1 · word · Spot the structure

- **Question:** Each week Leo gets $5 and spends $2. Each week Priya gets $8 and spends $6. They both start with no money. After how many weeks will Leo have saved $12 more than Priya?
- **Options:** A 36 (multiplied 12 by Leo's $3 a week) · **B 12** (right) · C 6 (used only Priya's saving of $2 a week) · D 4 (used only Leo's saving of $3 a week) · E 3 (used the difference in spending ($6 − $2 = $4))
- **Answer:** B
- **Figure:** none
- **Hint:** Leo saves $5 − $2 = $3 a week. Priya saves $8 − $6 = $2 a week. Leo gets $1 further ahead every week. $12 ÷ $1 = 12 weeks. So the answer is B: 12.

##### `oc-02qa0jg` · batch 1 · word · Work step by step

- **Question:** Four friends share the cost of a $54 present equally. Then a fifth friend joins, and the five share the cost equally. How much less does each of the first four friends pay now?
- **Options:** **A $2.70** (right) · B $3.30 (took the smaller digit from the larger in 13.50 − 10.80 (8 − 5 instead of borrowing)) · C $6 (shared $54 among 9 friends (4 + 5)) · D $10.80 (gave the new share) · E $13.50 (gave the old share)
- **Answer:** A
- **Figure:** none
- **Hint:** Four friends: $54 ÷ 4 = $13.50 each. Five friends: $54 ÷ 5 = $10.80 each. $13.50 − $10.80 = $2.70. So the answer is A: $2.70.

##### `oc-085rms5` · batch 2 · word · Bar model

- **Question:** Lily and Omar share some marbles. For every 3 marbles Lily gets, Omar gets 5. Omar gets 14 more marbles than Lily. How many marbles are there altogether?
- **Options:** A 7 (gave one share of the pattern (14 ÷ 2)) · B 21 (gave Lily's marbles) · C 28 (doubled the 14) · D 35 (gave Omar's marbles) · **E 56** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Each time Lily gets 3 and Omar gets 5, Omar gets 2 more. 14 ÷ 2 = 7, so this happens 7 times. Each time 3 + 5 = 8 marbles are shared: 7 × 8 = 56. So the answer is E: 56.
- **Differs from batch 1 because** batch 1 shares by a total (the recipe) or a fixed difference (Ruby and Sam); here a pattern of shares is fixed by the difference.

##### `oc-1cdlcme` · batch 2 · word · Work step by step

- **Question:** 6 workers can build a wall in 4 days. They all work for 1 day, then 3 workers leave. The others finish the wall. How many days does the wall take altogether?
- **Options:** A 6 (gave only the days after the workers left) · **B 7** (right) · C 8 (worked out how long 3 workers take for the whole wall) · D 9 (used the whole wall for the 3 workers and added the first day) · E 10 (added the 4 days to the 6 days the 3 workers need for the rest)
- **Answer:** B
- **Figure:** none
- **Hint:** The wall is 6 × 4 = 24 worker-days of work. The first day: 6 worker-days, so 18 are left. 3 workers take 18 ÷ 3 = 6 days. Altogether 1 + 6 = 7 days. So the answer is B: 7.
- **Differs from batch 1 because** batch 1 has a fixed number of taps or painters; here the number of workers changes part of the way.

##### `oc-16u274q` · batch 3 · word · Unit rate

- **Question:** A car uses 6 L of fuel for every 100 km. Fuel costs $2 a litre. How much does the fuel cost for a 450 km trip?
- **Options:** A $12 (gave the cost for 100 km) · B $27 (gave the litres of fuel, not the cost) · C $48 (used 400 km (4 lots of 100 km)) · **D $54** (right) · E $150 (divided 450 by 6 instead of using 6 L for each 100 km)
- **Answer:** D
- **Figure:** none
- **Hint:** 450 km is 4.5 lots of 100 km. Fuel: 4.5 × 6 L = 27 L. Cost: 27 × $2 = $54. So the answer is D: $54.
- **Differs from batches 1 and 2 because** it chains two rates (litres per 100 km, then dollars per litre), where batch 2 shares work between workers.

##### `oc-1drx83g` · batch 3 · word · Find the rate

- **Question:** Ravi walks to school at 4 km an hour, and it takes him 45 minutes. How long does the same trip take on his bike at 12 km an hour?
- **Options:** **A 15 min** (right) · B 3 min (gave the distance (3 km) as the time) · C 22.5 min (thought 3 times as fast takes half the time) · D 45 min (thought the time stays the same) · E 135 min (multiplied by 3 instead of dividing)
- **Answer:** A
- **Figure:** none
- **Hint:** In 45 minutes (3/4 of an hour) he walks 3/4 × 4 = 3 km. On the bike he goes 12 km in 60 minutes, so 1 km takes 5 minutes. 3 km takes 3 × 5 = 15 minutes. So the answer is A: 15 min.
- **Differs from batches 1 and 2 because** it uses a speed to find a distance and then a new time, where batch 2 shares work between workers.

#### Number patterns

##### `oc-0mud5mb` · batch 1 · pattern · Spot the structure

- **Question:** The pattern 4, 7, 10, 13, … goes on in the same way. What is the 20th number?
- **Options:** A 58 (added 3 only 18 times) · B 60 (multiplied 20 by 3 and forgot the start) · **C 61** (right) · D 64 (added 3 twenty times (one step too many)) · E 67 (added 3 twenty-one times)
- **Answer:** C
- **Figure:** none
- **Hint:** From the 1st number to the 20th there are 19 steps of 3. 4 + 19 × 3 = 4 + 57 = 61. So the answer is C: 61.

##### `oc-1faoufq` · batch 1 · pattern · Work step by step

- **Question:** In this pattern each number is double the one before, take away 1: 3, 5, 9, 17, … What is the 7th number?
- **Options:** A 41 (kept adding 8, the last gap shown) · B 65 (gave the 6th number) · C 128 (doubled 64 instead of 65 at the last step) · **D 129** (right) · E 257 (gave the 8th number)
- **Answer:** D
- **Figure:** none
- **Hint:** Keep going: 3, 5, 9, 17, 33, 65, 129. The 7th number is 129. So the answer is D: 129.

##### `oc-0hy5w98` · batch 1 · pattern · Draw a diagram

- **Question:** Squares are made in a row from matchsticks. 1 square uses 4 sticks, 2 squares use 7 sticks and 3 squares use 10 sticks. How many squares are in a row made from 76 sticks?
- **Options:** A 19 (used 4 sticks for every square, as if the squares were apart) · B 24 (took the first square's 4 sticks away, divided by 3 and forgot to count the first square) · **C 25** (right) · D 26 (counted the first square twice) · E 38 (divided 76 by 2)
- **Answer:** C
- **Figure:** none
- **Hint:** The first square uses 4 sticks; each new square adds 3. 76 − 4 = 72 sticks, 72 ÷ 3 = 24 more squares. 1 + 24 = 25 squares. So the answer is C: 25.

##### `oc-1nu1767` · batch 1 · pattern · Spot the structure

- **Question:** A pattern starts 1, 1, 2, 3, 5, 8, … Each number is the sum of the two before it. How many of the first 15 numbers are even?
- **Options:** A 3 (counted only the even numbers up to 34 (2, 8 and 34)) · B 4 (stopped at the 12th number) · **C 5** (right) · D 7 (thought every second number is even) · E 10 (thought 2 of every 3 numbers are even)
- **Answer:** C
- **Figure:** none
- **Hint:** Odd + odd = even, odd + even = odd, even + odd = odd: the pattern goes odd, odd, even, odd, odd, even, … Every 3rd number is even: the 3rd, 6th, 9th, 12th and 15th. (They are 2, 8, 34, 144, 610.) That is 5 numbers. So the answer is C: 5.

##### `oc-1seapx2` · batch 1 · pattern · Working backwards

- **Question:** Mei thinks of a number. She multiplies it by 4, takes away 6, then halves the result. She gets 15. What number did Mei think of?
- **Options:** A 36 (stopped before dividing by 4) · B 30 (doubled 15 and stopped) · C 27 (did the steps forwards on 15 instead of undoing them) · D 21 (added the 6 back to 15 and forgot the other two steps) · **E 9** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Undo each step, last step first. Undo the halving: 15 × 2 = 30. Undo taking away 6: 30 + 6 = 36. Undo multiplying by 4: 36 ÷ 4 = 9. So the answer is E: 9.

##### `oc-1of7vja` · batch 1 · pattern · Guess and check

- **Question:** In a number pyramid, each block holds the sum of the two blocks under it. The bottom row is 3, ?, 5. The middle row has two blocks and the top block is 20. What number is in the place of the "?"?
- **Options:** A 4 (took 3 and 5 from 20 and divided by 3) · **B 6** (right) · C 8 (added the two bottom numbers) · D 10 (halved the top number) · E 12 (took 3 and 5 from 20, forgetting the middle number is used twice)
- **Answer:** B
- **Figure:** none
- **Hint:** The middle row is 3 + ? and ? + 5. The top is (3 + ?) + (? + 5) = 8 + two lots of ?. So two lots of ? = 20 − 8 = 12, and ? = 6. Check: 9 + 11 = 20. So the answer is B: 6.

##### `oc-06bsd2e` · batch 1 · pattern · Think about the remainder

- **Question:** Lights flash in this order, over and over: red, green, blue, blue, yellow, white, red, green, … What colour is the 83rd light?
- **Options:** **A yellow** (right) · B white (counted one light too many) · C blue (counted one light too few (or used a pattern of 5, one for each colour)) · D red (thought the 83rd light starts the pattern again) · E green (worked out 80 ÷ 6 (remainder 2) and dropped the 3 of 83)
- **Answer:** A
- **Figure:** none
- **Hint:** The pattern is 6 lights long. 83 = 13 × 6 + 5, so after 13 full patterns the 83rd light is light number 5 of the pattern. Light 5 is yellow. So the answer is A: yellow.

##### `oc-1nvg31a` · batch 2 · pattern · Spot the structure

- **Question:** Tins are stacked in rows: 1 tin in the top row, 2 tins in the next row, 3 in the next, and so on. The stack has 8 rows. How many tins are in the stack?
- **Options:** A 28 (stopped at 7 rows) · **B 36** (right) · C 45 (went on to 9 rows) · D 64 (used 8 × 8, as if every row had 8 tins) · E 72 (paired the rows (1 + 8, 2 + 7, …) but used 8 pairs instead of 4)
- **Answer:** B
- **Figure:** none
- **Hint:** Add the rows: 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8. Pair them: 1 + 8, 2 + 7, 3 + 6, 4 + 5: 4 pairs of 9. 4 × 9 = 36. So the answer is B: 36.
- **Differs from batch 1 because** batch 1 finds one term of a pattern; this question adds up a whole pattern (1 + 2 + … + 8).

##### `oc-10x9br1` · batch 2 · pattern · Spot the structure

- **Question:** A pattern of square tiles: step 1 is 1 white tile with 8 grey tiles round it. Step 2 is a 2 by 2 square of white tiles with 12 grey tiles round it. Step 3 is a 3 by 3 square of white tiles with 16 grey tiles round it. In one step there are 40 grey tiles. How many white tiles are in that step?
- **Options:** A 9 (gave the step number, not the white tiles) · B 64 (took the 4 corners away twice (40 − 8 = 32, 32 ÷ 4 = 8)) · **C 81** (right) · D 100 (divided 40 by 4 and squared the 10, forgetting the 4 corner tiles) · E 121 (gave the whole square, grey tiles included (11 × 11))
- **Answer:** C
- **Figure:** none
- **Hint:** The grey tiles go up by 4 each step: 8 = 4 × 1 + 4, 12 = 4 × 2 + 4, 16 = 4 × 3 + 4. 40 − 4 = 36, 36 ÷ 4 = 9: it is step 9. Step 9 has 9 × 9 = 81 white tiles. So the answer is C: 81.
- **Differs from batch 1 because** batch 1 counts sticks in a row of squares; here the grey border grows round a square, and the answer is a second quantity (the white tiles) found from the step.

##### `oc-0aejnvw` · batch 2 · pattern · Spot the structure

- **Question:** In the pattern 2, 3, 5, 8, 12, 17, … the gaps between the numbers are 1, 2, 3, 4, 5, … What is the 10th number?
- **Options:** A 37 (kept adding 5, the last gap shown) · B 38 (gave the 9th number) · C 46 (added the gaps 1 to 9 to 1 instead of to 2, the first number) · **D 47** (right) · E 57 (gave the 11th number)
- **Answer:** D
- **Figure:** none
- **Hint:** Keep adding the next gap: 17 + 6 = 23, 23 + 7 = 30, 30 + 8 = 38, 38 + 9 = 47. The numbers are 2, 3, 5, 8, 12, 17, 23, 30, 38, 47: the 10th is 47. So the answer is D: 47.
- **Differs from batch 1 because** batch 1 has patterns with a fixed gap or doubling; here the gap itself grows by 1 each time.

##### `oc-01npw4y` · batch 3 · pattern · Spot the structure

- **Question:** Step 1 of a dot pattern has 1 dot, step 2 has 4 dots in a 2 by 2 square, step 3 has 9 dots in a 3 by 3 square, and so on. How many more dots does step 10 have than step 9?
- **Options:** A 10 (added only one row of 10) · B 18 (added 9 dots to two sides but forgot the corner dot) · **C 19** (right) · D 81 (gave the dots in step 9) · E 100 (gave the dots in step 10)
- **Answer:** C
- **Figure:** none
- **Hint:** Step 10 has 10 × 10 = 100 dots and step 9 has 9 × 9 = 81 dots. 100 − 81 = 19. Check: a 9 by 9 square grows to 10 by 10 with a new row of 9, a new column of 9 and 1 corner dot: 9 + 9 + 1 = 19. So the answer is C: 19.
- **Differs from batches 1 and 2 because** it compares two square numbers next to each other, where batch 2 counts the border of a tile square.

##### `oc-1qfpn28` · batch 3 · pattern · Work step by step

- **Question:** In the pattern 1, 1, 2, 4, 7, 13, … each number is the sum of the three numbers before it. What is the 9th number?
- **Options:** A 44 (gave the 8th number) · B 68 (added only the two numbers before it (24 + 44)) · **C 81** (right) · D 88 (added the four numbers before it) · E 149 (gave the 10th number)
- **Answer:** C
- **Figure:** none
- **Hint:** Keep adding the last three numbers: 4 + 7 + 13 = 24, 7 + 13 + 24 = 44, 13 + 24 + 44 = 81. The pattern is 1, 1, 2, 4, 7, 13, 24, 44, 81. The 9th number is 81. So the answer is C: 81.
- **Differs from batches 1 and 2 because** each number is the sum of the three before it and a term is asked, where batch 1 adds two numbers and counts the even ones.

##### `oc-0ypgiw7` · batch 3 · pattern · Spot the structure

- **Question:** Odd numbers are written in rows. Row 1: 1. Row 2: 3, 5. Row 3: 7, 9, 11. Row 4: 13, 15, 17, 19. And so on. What is the first number in row 7?
- **Options:** A 21 (gave how many numbers come before row 7) · B 41 (gave the last number in row 6) · **C 43** (right) · D 45 (gave the second number in row 7) · E 49 (used 7 × 7)
- **Answer:** C
- **Figure:** none
- **Hint:** Rows 1 to 6 hold 1 + 2 + 3 + 4 + 5 + 6 = 21 odd numbers. The first number in row 7 is the 22nd odd number. The 22nd odd number is 2 × 22 − 1 = 43. So the answer is C: 43.
- **Differs from batches 1 and 2 because** it places odd numbers in growing rows and finds the start of a row, where batch 2 stacks tins and counts all of them.

#### Number puzzles

##### `oc-03i2igm` · batch 1 · pattern · Count systematically

- **Question:** Ruby writes all the whole numbers from 1 to 60. How many times does she write the digit 4?
- **Options:** A 6 (counted only the 4s in the ones place) · B 10 (counted only the forties) · C 11 (counted the ten forties and the number 4 only) · D 15 (counted 44 as one 4) · **E 16** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Ones place: 4, 14, 24, 34, 44, 54: 6 fours. Tens place: 40 to 49: 10 fours. 6 + 10 = 16 (44 has two 4s and is counted in both). So the answer is E: 16.

##### `oc-11n9mzw` · batch 1 · pattern · Guess and check

- **Question:** A 3-digit number has digits that add up to 15. Its hundreds digit is double its ones digit. Its tens digit is 3 more than its ones digit. What is the number?
- **Options:** A 241 (used the hundreds and tens rules with ones digit 1 and did not check that the digits add up to 15) · B 366 (wrote the digits in the wrong order) · C 636 (swapped the tens and ones digits) · **D 663** (right) · E 852 (made the hundreds digit 4 times the ones digit)
- **Answer:** D
- **Figure:** none
- **Hint:** Try ones digits: the hundreds digit is double it and the tens digit is 3 more. Ones 1: 2, 4, 1, sum 7. Ones 2: 4, 5, 2, sum 11. Ones 3: 6, 6, 3, sum 15. The number is 663. So the answer is D: 663.

##### `oc-0x369ma` · batch 1 · pattern · List systematically

- **Question:** Ella writes a 2-digit number. She writes its digits the other way round and adds the two numbers. She gets 121. Her first number is the larger of the two. What is the largest her first number could be?
- **Options:** A 29 (gave the smaller number of the pair) · B 60 (halved 121 and dropped the half) · C 65 (found the pair with the closest digits (65 + 56), not the largest) · D 83 (found a pair that works (83 + 38) but not the largest) · **E 92** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** A 2-digit number and its reverse add up to 11 × (the sum of the two digits). 121 ÷ 11 = 11, so the digits add up to 11. The largest first digit is 9: 9 + 2 = 11. 92 + 29 = 121. So the answer is E: 92.

##### `oc-0s811kb` · batch 1 · pattern · List systematically

- **Question:** How many different 3-digit numbers can be made from the digits 2, 5, 7 and 0, if each digit is used at most once in a number?
- **Options:** A 6 (used only the digits 2, 5 and 7) · **B 18** (right) · C 24 (counted numbers that start with 0) · D 48 (let the digits repeat) · E 64 (let the digits repeat and start with 0)
- **Answer:** B
- **Figure:** none
- **Hint:** Hundreds digit: 3 choices (not 0). Tens digit: 3 choices (any of the 3 digits left, 0 included). Ones digit: 2 choices. 3 × 3 × 2 = 18. So the answer is B: 18.

##### `oc-0hk9d0g` · batch 1 · pattern · Lowest common multiple

- **Question:** What is the smallest whole number greater than 1 that leaves a remainder of 1 when it is divided by 2, by 3, by 4 and by 5?
- **Options:** A 21 (forgot the 3 (20 + 1)) · B 31 (forgot the 4 (30 + 1)) · C 59 (took 1 away from 60 instead of adding 1) · **D 61** (right) · E 121 (multiplied 2 × 3 × 4 × 5 instead of finding the lowest common multiple)
- **Answer:** D
- **Figure:** none
- **Hint:** The number is 1 more than a number that 2, 3, 4 and 5 all divide into. The lowest common multiple of 2, 3, 4 and 5 is 60. 60 + 1 = 61. So the answer is D: 61.

##### `oc-1j0xi48` · batch 1 · pattern · Count systematically

- **Question:** The pages of a book are numbered 1, 2, 3, … To number all the pages, 51 digits are printed. How many pages does the book have?
- **Options:** A 42 (took the 9 one-digit pages from 51 and stopped) · **B 30** (right) · C 25 (halved 51 as if every page number had 2 digits) · D 21 (counted only the 2-digit pages) · E 17 (divided 51 by 3)
- **Answer:** B
- **Figure:** none
- **Hint:** Pages 1 to 9 use 9 digits. 51 − 9 = 42 digits for 2-digit pages: 42 ÷ 2 = 21 pages (10 to 30). The book has 30 pages. So the answer is B: 30.

##### `oc-19p3p6r` · batch 2 · pattern · Count systematically

- **Question:** How many of the whole numbers from 1 to 60 are multiples of 3 or multiples of 4 (or both)?
- **Options:** A 5 (counted only the numbers that are multiples of both) · B 15 (counted only the multiples of 4) · C 20 (counted only the multiples of 3) · D 25 (took the 5 multiples of 12 away twice) · **E 30** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Multiples of 3: 60 ÷ 3 = 20. Multiples of 4: 60 ÷ 4 = 15. The multiples of 12 (12, 24, 36, 48, 60) are in both lists: 5 numbers. 20 + 15 − 5 = 30. So the answer is E: 30.
- **Differs from batch 1 because** batch 1 counts digits and finds a remainder; here two lists of multiples overlap and the overlap is counted once.

##### `oc-02958k7` · batch 2 · pattern · List systematically

- **Question:** Three different whole numbers add up to 12. When they are multiplied together, the answer is 48. What is the largest of the three numbers?
- **Options:** A 5 (used 3, 4 and 5, which add up to 12 but multiply to 60) · **B 6** (right) · C 7 (used 2, 3 and 7, which add up to 12 but multiply to 42) · D 8 (used 1, 3 and 8, which add up to 12 but multiply to 24) · E 12 (gave the total, 12)
- **Answer:** B
- **Figure:** none
- **Hint:** List three different numbers that add up to 12 and multiply them: 1, 3, 8: 24. 1, 4, 7: 28. 1, 5, 6: 30. 2, 3, 7: 42. 2, 4, 6: 48. 3, 4, 5: 60. Only 2, 4 and 6 multiply to 48. The largest is 6. So the answer is B: 6.
- **Differs from batch 1 because** batch 1 builds a number from digit clues; here three numbers are found from their sum and product.

##### `oc-198pp6k` · batch 2 · word · Guess and check

- **Question:** Ana is 3 times as old as her brother. In 4 years, Ana will be twice as old as her brother. How old is Ana now?
- **Options:** A 4 (gave her brother's age) · B 8 (gave her brother's age in 4 years) · **C 12** (right) · D 16 (gave Ana's age in 4 years) · E 24 (multiplied the brother's age in 4 years by 3)
- **Answer:** C
- **Figure:** none
- **Hint:** Guess and check the brother's age. Brother 2: Ana 6. In 4 years 10 and 6: not twice. Brother 3: Ana 9. In 4 years 13 and 7: not twice. Brother 4: Ana 12. In 4 years 16 and 8: twice. Ana is 12. So the answer is C: 12.
- **Differs from batch 1 because** no batch 1 puzzle compares two ages now and later.

##### `oc-1ykyk8o` · batch 2 · pattern · List systematically

- **Question:** How many 2-digit numbers have digits that add up to 9?
- **Options:** A 4 (counted each pair of digits once and left out 90) · B 5 (counted 18 and 81 as one number (and the same for each pair)) · C 8 (forgot 90) · **D 9** (right) · E 10 (counted 09 as a 2-digit number)
- **Answer:** D
- **Figure:** none
- **Hint:** List them by the tens digit: 18, 27, 36, 45, 54, 63, 72, 81, 90. That is 9 numbers. So the answer is D: 9.
- **Differs from batch 1 because** batch 1 counts how often one digit is written and how many numbers some digits make; here the digit sum is fixed.

##### `oc-1bwrv9z` · batch 2 · word · Balance reasoning

- **Question:** 2 apples and 1 pear weigh 500 g. 1 apple and 2 pears weigh 550 g. All the apples weigh the same, and so do the pears. How much does one pear weigh?
- **Options:** A 150 g (gave the mass of an apple) · B 175 g (halved the mass of an apple and a pear together) · **C 200 g** (right) · D 250 g (halved 500 g) · E 350 g (gave the mass of an apple and a pear together)
- **Answer:** C
- **Figure:** none
- **Hint:** Together, 3 apples and 3 pears weigh 500 g + 550 g = 1 050 g, so 1 apple and 1 pear weigh 1 050 ÷ 3 = 350 g. 2 apples and 1 pear (500 g) is one apple more than 1 apple and 1 pear: an apple weighs 500 − 350 = 150 g. A pear weighs 350 − 150 = 200 g. So the answer is C: 200 g.
- **Differs from batch 1 because** no batch 1 puzzle compares two mixed groups.

##### `oc-099hq0r` · batch 3 · pattern · List systematically

- **Question:** Sam thinks of a whole number between 20 and 50. It is a multiple of 7. When it is divided by 5, the remainder is 3. What is Sam's number?
- **Options:** A 21 (took the first multiple of 7 and did not check the remainder) · **B 28** (right) · C 33 (took 30 + 3, which is not a multiple of 7) · D 35 (chose a multiple of 5 (remainder 0)) · E 42 (stopped at remainder 2)
- **Answer:** B
- **Figure:** none
- **Hint:** Multiples of 7 between 20 and 50: 21, 28, 35, 42, 49. Remainders when divided by 5: 1, 3, 0, 2, 4. Only 28 leaves 3. So the answer is B: 28.
- **Differs from batches 1 and 2 because** it joins two conditions on one number (a multiple of 7 and a remainder with 5) in a range, where batch 1 asks for the smallest number with the same remainder for four divisors.

##### `oc-1oiv7q4` · batch 3 · pattern · Guess and check

- **Question:** Ella uses each of the digits 3, 4, 5 and 6 once to make two 2-digit numbers. She multiplies the two numbers. What is the largest answer she can get?
- **Options:** A 117 (added the two numbers instead of multiplying) · B 2 795 (put the two largest digits together (65 × 43)) · C 3 392 (put 6 and 5 in the tens places but paired 6 with 4 (64 × 53)) · **D 3 402** (right) · E 6 543 (made the largest 4-digit number instead of multiplying)
- **Answer:** D
- **Figure:** none
- **Hint:** The largest digits, 6 and 5, go in the tens places. Try both ways: 63 × 54 = 3 402 and 64 × 53 = 3 392. The largest answer is 3 402 (63 × 54). So the answer is D: 3 402.
- **Differs from batches 1 and 2 because** it finds the best arrangement of digits for a product, where batch 1 counts how many numbers the digits make.

##### `oc-1uduaen` · batch 3 · pattern · Spot the structure

- **Question:** Four whole numbers in a row (like 7, 8, 9, 10) add up to 90. What is the largest of the four numbers?
- **Options:** A 30 (divided 90 by 3) · **B 24** (right) · C 23 (gave the third number) · D 22.5 (gave 90 ÷ 4, the middle of the four numbers) · E 21 (gave the smallest number)
- **Answer:** B
- **Figure:** none
- **Hint:** 90 ÷ 4 = 22.5, so the numbers sit on either side of 22.5: 21, 22, 23, 24. Check: 21 + 22 + 23 + 24 = 90. The largest is 24. So the answer is B: 24.
- **Differs from batches 1 and 2 because** it uses numbers in a row and their middle value, where batch 2 finds three different numbers from both a sum and a product.

##### `oc-1u24cbe` · batch 3 · pattern · List systematically

- **Question:** A 3-digit number has three different digits, and its digits multiply to 24. What is the smallest such number?
- **Options:** **A 138** (right) · B 146 (found 1, 4 and 6 but not 1, 3 and 8) · C 183 (found 1, 3 and 8 but did not put them smallest first) · D 234 (used 2, 3 and 4, the first set that came to mind) · E 831 (gave the largest number made from 1, 3 and 8)
- **Answer:** A
- **Figure:** none
- **Hint:** Digits that multiply to 24, all different: 1, 3, 8 or 1, 4, 6 or 2, 3, 4. The smallest numbers they make: 138, 146, 234. The smallest is 138. So the answer is A: 138.
- **Differs from batches 1 and 2 because** it multiplies the digits and asks for the smallest number, where batch 1 adds the digits and gives clues about each place.

#### Fractions and decimals

##### `oc-16wjr7f` · batch 2 · word · Working backwards

- **Question:** On Monday Leila read 1/3 of the pages of her book. On Tuesday she read 1/4 of the pages that were still unread. Now 30 pages are unread. How many pages does the book have?
- **Options:** A 45 (undid only the 1/3) · **B 60** (right) · C 72 (took 1/3 and 1/4 both of the whole book (5/12 of it unread)) · D 90 (undid "read 1/3" by multiplying by 3 instead of by 3/2) · E 120 (undid both steps by doubling, as if each day she read half)
- **Answer:** B
- **Figure:** none
- **Hint:** Work backwards. On Tuesday she read 1/4 of the unread pages, so 30 is the 3/4 left: 30 ÷ 3 × 4 = 40 pages were unread after Monday. On Monday she read 1/3 of the book, so 40 is the 2/3 left: 40 ÷ 2 × 3 = 60 pages. So the answer is B: 60.

##### `oc-0akuxmi` · batch 2 · word · Convert units first

- **Question:** A ribbon 3.6 m long is cut into pieces that are each 0.45 m long. How many pieces are there?
- **Options:** A 0.8 (divided 36 by 45, ignoring the decimal points) · B 7 (stopped at 7 × 0.45 = 3.15) · **C 8** (right) · D 9 (used 0.4 m for each piece (9 × 0.4 = 3.6)) · E 80 (multiplied 3.6 by 100 but 0.45 only by 10)
- **Answer:** C
- **Figure:** none
- **Hint:** Change to centimetres: 3.6 m = 360 cm and 0.45 m = 45 cm. 360 ÷ 45 = 8, because 45 × 8 = 360. There are 8 pieces. So the answer is C: 8.

##### `oc-1h9qpuz` · batch 2 · word · Use the fraction

- **Question:** In a class of 30 students, 3/5 walk to school. Of the students who walk, 1/3 walk with a parent. How many students walk to school without a parent?
- **Options:** A 6 (gave the students who walk with a parent) · B 10 (took 1/3 of the whole class) · **C 12** (right) · D 18 (gave all the students who walk) · E 20 (took 2/3 of the whole class)
- **Answer:** C
- **Figure:** none
- **Hint:** Students who walk: 3/5 of 30 = 30 ÷ 5 × 3 = 18. With a parent: 1/3 of 18 = 6. Without a parent: 18 − 6 = 12. So the answer is C: 12.

##### `oc-1vtmkfl` · batch 2 · pattern · Number line

- **Question:** Which number is exactly halfway between 2.4 and 3.1?
- **Options:** A 0.35 (found half of the gap but did not add it to 2.4) · B 0.7 (gave the gap between the numbers) · C 2.55 (took the gap as 0.3 (4 from 1 as 3) and added half of it) · D 2.7 (counted 3 tenths up from 2.4 and dropped the half tenth) · **E 2.75** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** The gap is 3.1 − 2.4 = 0.7. Half of the gap is 0.35. 2.4 + 0.35 = 2.75. So the answer is E: 2.75.

##### `oc-1jamrw2` · batch 2 · spatial · Use the fraction

- **Question:** The bar is split into 12 equal parts and 5 parts are shaded. How many more parts must be shaded so that exactly 3/4 of the bar is shaded?
- **Options:** A 1 (took 3/4 of 12 as 6) · B 3 (thought 3/4 means 3 more parts) · **C 4** (right) · D 7 (gave the parts that are not shaded) · E 9 (gave 3/4 of 12, not the parts still to shade)
- **Answer:** C
- **Figure:** fraction bar, 12 equal parts, 5 shaded (REQUIRED)
- **Hint:** 3/4 of 12 parts = 12 ÷ 4 × 3 = 9 parts. 5 parts are shaded already. 9 − 5 = 4. So the answer is C: 4.

##### `oc-0i9ja8u` · batch 2 · word · Work step by step

- **Question:** A jug holds 2 L of juice. Sam pours 3 glasses of 0.35 L each from the jug. How much juice is left in the jug?
- **Options:** A 1.65 L (took away only one glass) · B 1.3 L (took away only two glasses) · C 1.05 L (gave the juice poured out) · **D 0.95 L** (right) · E 0.65 L (worked out 3 × 0.35 as 1.35)
- **Answer:** D
- **Figure:** none
- **Hint:** Juice poured out: 3 × 0.35 L = 1.05 L. Left: 2 L − 1.05 L = 0.95 L. So the answer is D: 0.95 L.

##### `oc-11dld49` · batch 2 · word · Use the same-size whole

- **Question:** In a box of pens, 1/2 are blue, 1/3 are red and the other 4 are green. How many pens are in the box?
- **Options:** **A 24** (right) · B 20 (added the bottom numbers (2 + 3 = 5) and thought green is 1/5) · C 12 (thought the 4 green pens are a third of the box) · D 8 (thought the 4 green pens are half of the box) · E 6 (found that green is 1/6 and gave the 6)
- **Answer:** A
- **Figure:** none
- **Hint:** Blue and red: 1/2 + 1/3 = 3/6 + 2/6 = 5/6. So the 4 green pens are the other 1/6. The box holds 6 × 4 = 24 pens. So the answer is A: 24.

##### `oc-0ns8nbi` · batch 3 · pattern · Benchmark fractions

- **Question:** Which of these fractions is closest to 1/2?
- **Options:** A 2/5 (thought 2/5 is closest because 2.5 is half of 5 (it is 1/10 away)) · B 3/7 (found 3/7 is 1/14 from a half but did not check the others) · **C 9/20** (right) · D 7/12 (found 7/12 is 1/12 from a half, but 1/20 is closer) · E 5/8 (thought 5/8 is closest because 4 is half of 8 (it is 1/8 away))
- **Answer:** C
- **Figure:** none
- **Hint:** Compare each fraction with a half: 2/5 is 1/10 less, 5/8 is 1/8 more, 3/7 is 1/14 less, 7/12 is 1/12 more, 9/20 is 1/20 less. The smallest gap is 1/20. 9/20 is the closest to 1/2. So the answer is C: 9/20.
- **Differs from batches 1 and 2 because** it compares five fractions with 1/2, where batch 2 works with fractions of amounts and of a bar.

##### `oc-11i0gum` · batch 3 · word · Use the same-size whole

- **Question:** Mei has two and a half pizzas. She cuts all of them into slices that are each 1/8 of a pizza. How many slices does she get?
- **Options:** A 10 (cut each pizza into quarters) · B 16 (cut only the 2 whole pizzas) · C 18 (counted the half pizza as 2 slices) · **D 20** (right) · E 24 (took two and a half as 3 pizzas)
- **Answer:** D
- **Figure:** none
- **Hint:** Each whole pizza makes 8 slices: 2 × 8 = 16. Half a pizza makes 4 slices. 16 + 4 = 20 slices. So the answer is D: 20.
- **Differs from batches 1 and 2 because** it divides by a unit fraction (how many eighths in two and a half), where batch 2 divides decimals in metres.

##### `oc-1cjnsx6` · batch 3 · word · Bar model

- **Question:** Ben's water bottle is 3/4 full. He drinks 300 mL. Now the bottle is 1/2 full. How much water does the bottle hold when it is full?
- **Options:** A 300 mL (gave the amount for 1/4 of the bottle) · B 400 mL (took 300 mL as 3/4 of the bottle) · C 600 mL (took 300 mL as half of the bottle) · D 900 mL (gave the amount when the bottle is 3/4 full) · **E 1 200 mL** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** He drank 3/4 − 1/2 = 1/4 of the bottle. So 1/4 of the bottle is 300 mL. The full bottle holds 4 × 300 = 1 200 mL. So the answer is E: 1 200 mL.
- **Differs from batches 1 and 2 because** the known amount is the gap between two fractions of the same bottle, where in batch 2 a known number of pens is the part left over.

##### `oc-04bvahn` · batch 3 · pattern · Spot the structure

- **Question:** Which fraction is equal to 0.375?
- **Options:** **A 3/8** (right) · B 375/100 (used hundredths for three decimal places) · C 3/75 (wrote the digits 3 and 75 as the top and bottom numbers) · D 37/100 (dropped the last digit) · E 3/5 (used the first and last digits)
- **Answer:** A
- **Figure:** none
- **Hint:** 0.375 = 375 thousandths = 375/1 000. Divide the top and bottom by 125: 375 ÷ 125 = 3 and 1 000 ÷ 125 = 8. So 0.375 = 3/8 (check: 3 ÷ 8 = 0.375). So the answer is A: 3/8.
- **Differs from batches 1 and 2 because** it changes a decimal into a fraction, where batch 2 adds and compares decimals.

#### Place value and estimation

##### `oc-03wq9gd` · batch 2 · pattern · Spot the structure

- **Question:** Ella's number is made of 4 ones, 13 tenths and 25 hundredths. What is her number?
- **Options:** A 4.38 (wrote 13 tenths as 0.13) · B 4.55 (took 13 tenths as 3 tenths and lost the whole one) · C 5.3 (forgot the hundredths) · **D 5.55** (right) · E 7.8 (took 25 hundredths as 2.5)
- **Answer:** D
- **Figure:** none
- **Hint:** 13 tenths = 1.3 and 25 hundredths = 0.25. 4 + 1.3 + 0.25 = 5.55. So the answer is D: 5.55.

##### `oc-05kw4uj` · batch 2 · pattern · List systematically

- **Question:** A whole number rounded to the nearest ten is 350. The same number rounded to the nearest hundred is 300. How many different whole numbers could it be?
- **Options:** **A 5** (right) · B 6 (thought 350 rounds down to 300) · C 10 (counted every number that rounds to 350) · D 50 (counted every number from 300 to 349) · E 100 (counted every number from 250 to 349 (they round to 300))
- **Answer:** A
- **Figure:** none
- **Hint:** Rounded to the nearest ten it is 350: the number is from 345 to 354. Rounded to the nearest hundred it is 300: the number is less than 350. So it is one of 345, 346, 347, 348, 349: 5 numbers. So the answer is A: 5.

##### `oc-0zbf1hc` · batch 2 · pattern · List systematically

- **Question:** A 3-digit number rounded to the nearest ten is 380. Its digits add up to 12. What is the number?
- **Options:** A 390 (found digits that add up to 12, but 390 rounds to itself) · **B 381** (right) · C 380 (gave the rounded number (its digits add up to 11)) · D 375 (gave the smallest number that rounds to 380) · E 372 (found digits that add up to 12, but 372 rounds to 370)
- **Answer:** B
- **Figure:** none
- **Hint:** The numbers that round to 380 are 375 to 384. Their digits: 3 + 7 + 5 = 15, 3 + 7 + 6 = 16, … 3 + 8 + 0 = 11, 3 + 8 + 1 = 12. Only 381 has digits that add up to 12. So the answer is B: 381.

##### `oc-1g2e3gi` · batch 2 · word · Convert units first

- **Question:** A stack of 100 sheets of paper is 1 cm thick. How thick is one sheet?
- **Options:** A 0.001 mm (worked out 1 ÷ 100 = 0.01 in centimetres, then divided by 10 to change to millimetres instead of multiplying) · B 0.01 mm (worked out 1 ÷ 100 = 0.01 in centimetres and then called it millimetres) · **C 0.1 mm** (right) · D 1 mm (divided by 10 instead of 100) · E 10 mm (gave the whole stack in millimetres)
- **Answer:** C
- **Figure:** none
- **Hint:** 1 cm = 10 mm. One sheet: 10 mm ÷ 100 = 0.1 mm. So the answer is C: 0.1 mm.

##### `oc-03xgy0h` · batch 2 · pattern · Spot the structure

- **Question:** In the number 4 747, the value of the first 7 is how many times the value of the second 7?
- **Options:** A 1 (thought the same digit always has the same value) · B 2 (counted the places from one 7 to the other) · C 10 (thought the next place is always 10 times, and used it once) · **D 100** (right) · E 693 (found the difference, 700 − 7)
- **Answer:** D
- **Figure:** none
- **Hint:** In 4 747 the first 7 is in the hundreds place: it is worth 700. The second 7 is in the ones place: it is worth 7. 700 ÷ 7 = 100. So the answer is D: 100.

##### `oc-1xmoybk` · batch 2 · pattern · Spot the structure

- **Question:** How many hundredths are there in 3.4?
- **Options:** A 0.34 (divided 3.4 by 10) · B 4 (gave the tenths digit) · C 34 (counted the tenths, not the hundredths) · D 304 (wrote 3 hundreds and then 4) · **E 340** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** 1 whole is 100 hundredths, so 3 wholes are 300 hundredths. 4 tenths are 40 hundredths. 300 + 40 = 340. So the answer is E: 340.

##### `oc-1eec0u1` · batch 3 · pattern · Spot the structure

- **Question:** Without working it out exactly, which of these is closest to 398 × 52?
- **Options:** A 2 000 (lost a zero (400 × 5)) · B 15 000 (rounded both numbers down a long way (300 × 50)) · **C 20 000** (right) · D 24 000 (rounded 52 up to 60) · E 200 000 (added a zero)
- **Answer:** C
- **Figure:** none
- **Hint:** 398 is close to 400 and 52 is close to 50. 400 × 50 = 20 000. So 398 × 52 is close to 20 000 (it is 20 696). So the answer is C: 20 000.
- **Differs from batches 1 and 2 because** it estimates a product by rounding, where batch 2 rounds a single number.

##### `oc-0s13x5n` · batch 3 · pattern · Number line

- **Question:** A number is rounded to one decimal place, and the answer is 4.3. Which of these could NOT be the number?
- **Options:** A 4.25 (thought 4.25 rounds down to 4.2 (it rounds up to 4.3)) · B 4.349 (thought the 9 at the end makes 4.349 round up to 4.4) · C 4.28 (looked at the 8 and thought 4.28 rounds past 4.3) · D 4.34 (thought 4.34 is too far from 4.3) · **E 4.35** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Numbers that round to 4.3 are from 4.25 up to (but not including) 4.35. 4.25, 4.28, 4.34 and 4.349 are in that range. 4.35 rounds up to 4.4. So the answer is E: 4.35.
- **Differs from batches 1 and 2 because** it asks which number cannot round to a given decimal, where batch 2 rounds whole numbers to tens and hundreds.

#### Multiplication and division

##### `oc-0hz8xaw` · batch 3 · word · Split and rearrange

- **Question:** A school hall has 23 rows of 18 chairs. 9 of the chairs are broken and are taken away. How many chairs are left?
- **Options:** A 375 (worked out 23 × 18 as 20 × 18 + 3 × 8 (384)) · B 396 (took away a whole row of 18 chairs instead of 9) · **C 405** (right) · D 414 (forgot to take away the broken chairs) · E 423 (added the 9 chairs instead of taking them away)
- **Answer:** C
- **Figure:** none
- **Hint:** Split 23 into 20 and 3: 20 × 18 = 360 and 3 × 18 = 54. 360 + 54 = 414 chairs. 414 − 9 = 405 chairs. So the answer is C: 405.

##### `oc-111hy9z` · batch 3 · word · Working backwards

- **Question:** Mia should have divided a number by 6, but she multiplied it by 6 instead. Her answer was 216. What should her answer have been?
- **Options:** **A 6** (right) · B 30 (took 6 away from 36 instead of dividing by 6) · C 36 (gave the number she started with) · D 216 (gave her wrong answer) · E 1 296 (multiplied 216 by 6)
- **Answer:** A
- **Figure:** none
- **Hint:** Undo the multiplying: 216 ÷ 6 = 36, the number she started with. Now do what she should have done: 36 ÷ 6 = 6. Check: 6 × 6 = 36. So the answer is A: 6.

##### `oc-1ia2fqt` · batch 3 · pattern · Spot the structure

- **Question:** 16 × 35 is the same as 8 × ? What is the missing number?
- **Options:** A 35 (halved 16 but did not change 35) · **B 70** (right) · C 140 (multiplied 35 by 4 instead of by 2) · D 280 (worked out 8 × 35) · E 560 (gave the value of 16 × 35)
- **Answer:** B
- **Figure:** none
- **Hint:** 8 is half of 16. To keep the answer the same, double the other number: 35 × 2 = 70. Check: 16 × 35 = 560 and 8 × 70 = 560. So the answer is B: 70.

##### `oc-0ousd19` · batch 3 · word · Think about the remainder

- **Question:** Each bus holds 40 students. 230 students go on a trip. Each bus costs $120. What is the cost of the buses?
- **Options:** A $120 (gave the cost of one bus) · B $600 (used 5 buses (230 ÷ 40 rounded down)) · C $690 (paid for 5.75 buses) · **D $720** (right) · E $840 (used one bus too many (7))
- **Answer:** D
- **Figure:** none
- **Hint:** 230 ÷ 40 = 5 remainder 30: 5 buses hold 200 students, and 30 more need a bus. They need 6 buses. 6 × $120 = $720. So the answer is D: $720.

##### `oc-1uuzool` · batch 3 · pattern · List systematically

- **Question:** How many whole numbers from 1 to 100 divide exactly into 100?
- **Options:** A 5 (stopped at 10 (1, 2, 4, 5, 10)) · B 7 (left out 1 and 100) · C 8 (left out 100 itself) · **D 9** (right) · E 10 (counted 10 twice (10 × 10))
- **Answer:** D
- **Figure:** none
- **Hint:** Find them in pairs that multiply to 100: 1 × 100, 2 × 50, 4 × 25, 5 × 20, 10 × 10. The numbers are 1, 2, 4, 5, 10, 20, 25, 50, 100 (10 is counted once). That is 9 numbers. So the answer is D: 9.

##### `oc-02kg7lf` · batch 3 · word · Think about the remainder

- **Question:** A baker puts 6 muffins in each box and 8 boxes in each crate. She makes 400 muffins. How many crates can she fill completely?
- **Options:** A 66 (gave the number of full boxes) · B 50 (divided 400 by 8 only) · C 28 (used 6 + 8 = 14 muffins in a crate) · D 9 (rounded 8.33 crates up) · **E 8** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** One crate holds 6 × 8 = 48 muffins. 400 ÷ 48 = 8 remainder 16. The last 16 muffins do not fill a crate, so 8 crates are full. So the answer is E: 8.

##### `oc-18j5325` · batch 3 · pattern · Spot the structure

- **Question:** Kofi works out 99 × 7 as 100 × 7 − 7. Using the same idea, what is 999 × 8?
- **Options:** A 7 200 (took away 800 instead of 8) · B 7 920 (took away 80 instead of 8) · **C 7 992** (right) · D 7 999 (took away 1 instead of 8) · E 8 008 (added 8 instead of taking it away)
- **Answer:** C
- **Figure:** none
- **Hint:** 999 is 1 less than 1 000, so 999 × 8 is 8 less than 1 000 × 8. 1 000 × 8 = 8 000. 8 000 − 8 = 7 992. So the answer is C: 7 992.

### Measurement and space

#### Time problems

##### `oc-1s95dsj` · batch 1 · word · Find the rate

- **Question:** Ben reads 12 pages every 20 minutes. He starts reading at 4:15 pm and reads 54 pages without stopping. At what time does he finish?
- **Options:** **A 5:45 pm** (right) · B 5:35 pm (counted only 4 lots of 12 pages and forgot the last 6 pages) · C 5:05 pm (added 90 minutes as if an hour had 100 minutes) · D 5:41 pm (turned the 6 pages left over into 6 minutes) · E 2:45 pm (went back 90 minutes instead of forward)
- **Answer:** A
- **Figure:** none
- **Hint:** 54 ÷ 12 = 4.5 lots of 20 minutes. 4.5 × 20 = 90 minutes = 1 hour 30 minutes. 4:15 pm + 1 hour 30 minutes = 5:45 pm. So the answer is A: 5:45 pm.

##### `oc-0k9vphe` · batch 1 · word · List systematically

- **Question:** A ferry leaves Wharf A every 25 minutes, starting at 7:10 am. The trip to Wharf B takes 40 minutes. Noah must be at Wharf B by 9:00 am. What is the latest ferry he can catch from Wharf A?
- **Options:** **A 8:00 am** (right) · B 8:20 am (worked out 9:00 am − 40 minutes, but no ferry leaves then) · C 8:25 am (took the next ferry, which arrives at 9:05 am) · D 8:50 am (forgot the 40-minute trip) · E 7:35 am (took one ferry too early)
- **Answer:** A
- **Figure:** none
- **Hint:** Ferries leave at 7:10 am, 7:35 am, 8:00 am, 8:25 am, 8:50 am. He must leave by 9:00 am − 40 minutes = 8:20 am. The last ferry at or before 8:20 am is the 8:00 am ferry (it arrives at 8:40 am). So the answer is A: 8:00 am.

##### `oc-0ar29x0` · batch 1 · word · Work step by step

- **Question:** A movie starts at 10:45 am and runs for 2 hours 35 minutes. After the movie, Zara has lunch for 50 minutes. At what time does her lunch finish? Give the time in 24-hour time.
- **Options:** **A 14:10** (right) · B 13:20 (forgot the lunch) · C 02:10 (wrote 2:10 pm as 02:10 instead of adding 12 hours) · D 13:30 (added the minutes as if an hour had 100 minutes) · E 12:30 (took the lunch time away instead of adding it)
- **Answer:** A
- **Figure:** none
- **Hint:** 10:45 am + 2 hours = 12:45 pm; + 35 minutes = 1:20 pm. 1:20 pm + 50 minutes = 2:10 pm. In 24-hour time 2:10 pm is 14:10. So the answer is A: 14:10.

##### `oc-0nxhsyj` · batch 1 · word · Think about the remainder

- **Question:** In one year, 1 March is a Tuesday. What day of the week is 1 May in the same year? (March has 31 days and April has 30 days.)
- **Options:** A Saturday (used 30 days for March) · B Monday (used 31 days for April) · C Tuesday (thought the 1st of every month is the same day) · D Thursday (counted the days back instead of forward) · **E Sunday** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** From 1 March to 1 May is 31 + 30 = 61 days. 61 = 8 weeks and 5 days. Tuesday + 5 days = Sunday. So the answer is E: Sunday.

##### `oc-01mcdrh` · batch 2 · word · Number line

- **Question:** A plane takes off at 22:50 and lands at 06:15 the next morning. How long is the flight?
- **Options:** **A 7 h 25 min** (right) · B 16 h 35 min (took 06:15 away from 22:50) · C 6 h 25 min (forgot the hour from 23:00 to midnight) · D 8 h 25 min (counted 8 hours from 22:00 to 06:00 and added 25 minutes) · E 1 h 10 min (found only the time up to midnight)
- **Answer:** A
- **Figure:** none
- **Hint:** 22:50 to midnight: 1 h 10 min. Midnight to 06:15: 6 h 15 min. 1 h 10 min + 6 h 15 min = 7 h 25 min. So the answer is A: 7 h 25 min.
- **Differs from batch 1 because** batch 1 finds an end time on one day; here the length of time runs past midnight.

##### `oc-12zkn56` · batch 2 · word · Read the scale

- **Question:** The table shows a morning bus timetable. Noah gets to the Park Road stop at 8:20 am. He takes the next bus. How long after he gets to the stop does he arrive at School?
- **Options:** A 1 min (read Bus A, which left Park Road at 8:02) · B 7 min (gave only the wait at the stop) · C 19 min (gave only the bus trip from Park Road to School) · **D 26 min** (right) · E 51 min (took Bus C, the bus after the next one)
- **Answer:** D
- **Figure:** bus timetable: table Stop / Bus A / Bus B / Bus C: Station, 7:50, 8:15, 8:40; Park Road, 8:02, 8:27, 8:52; School, 8:21, 8:46, 9:11 (REQUIRED)
- **Hint:** Bus A left Park Road at 8:02, so the next bus is Bus B at 8:27. Bus B gets to School at 8:46. 8:20 to 8:46 is 26 minutes. So the answer is D: 26 min.
- **Differs from batch 1 because** batch 1 finds the latest ferry from a rule; here the times are read from a timetable and a wait is added to a trip.

##### `oc-1jx8dg6` · batch 2 · word · Find the rate

- **Question:** A clock gains 3 minutes every hour. It is set to the right time at 9:00 am. What time does it show when the right time is 5:00 pm?
- **Options:** A 4:36 pm (took the minutes away, as if the clock lost time) · B 5:27 pm (counted 9 hours from 9:00 am to 5:00 pm) · C 5:03 pm (added 3 minutes only once) · D 5:12 pm (counted 4 hours (9 − 5) instead of 8) · **E 5:24 pm** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** From 9:00 am to 5:00 pm is 8 hours. The clock gains 8 × 3 = 24 minutes. It shows 5:00 pm + 24 minutes = 5:24 pm. So the answer is E: 5:24 pm.
- **Differs from batch 1 because** no batch 1 time question has a clock that runs fast.

##### `oc-0brrnyz` · batch 3 · word · Convert units first

- **Question:** A swimming class lasts 45 minutes. There is one class a week for 10 weeks. How long are the classes altogether?
- **Options:** A 4 h 50 min (wrote 450 minutes as 4 h 50 min) · B 7 h 5 min (read 7.5 hours as 7 h 5 min) · C 7 h 50 min (read 7.5 hours as 7 h 50 min) · **D 7 h 30 min** (right) · E 10 h 45 min (added the 10 weeks and the 45 minutes)
- **Answer:** D
- **Figure:** none
- **Hint:** 10 × 45 minutes = 450 minutes. 450 ÷ 60 = 7 remainder 30. 450 minutes = 7 h 30 min. So the answer is D: 7 h 30 min.
- **Differs from batches 1 and 2 because** it multiplies a length of time and changes minutes into hours and minutes, where batch 2 works across midnight and reads a timetable.

##### `oc-16kszi3` · batch 3 · word · Work step by step

- **Question:** Noah's train leaves at 11:48 am and arrives at 2:15 pm. Ella's train leaves 25 minutes after Noah's and arrives at 2:55 pm. How much longer is Ella's trip than Noah's?
- **Options:** A 25 min (compared only the times the trains leave) · B 40 min (compared only the times the trains arrive) · C 65 min (added the 25 minutes and the 40 minutes) · D 162 min (gave the length of Ella's trip) · **E 15 min** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Noah: 11:48 am to 2:15 pm is 2 h 27 min. Ella leaves at 12:13 pm and arrives at 2:55 pm: 2 h 42 min. 2 h 42 min − 2 h 27 min = 15 min. So the answer is E: 15 min.
- **Differs from batches 1 and 2 because** it compares two trips that start and end at different times, where batch 2 finds one trip, a wait or a fast clock.

#### Nets and cubes

##### `oc-0nizbdk` · batch 1 · spatial · Visualise

- **Question:** This net is folded to make a cube. Which letter is on the face opposite G?
- **Options:** A H (touches G in the net, so it is next to G on the cube) · B J (folds round to meet G along an edge, so it is next to G, not opposite) · C M (folds round to meet G along an edge, so it is next to G, not opposite) · D N (folds round to meet G along an edge, so it is next to G, not opposite) · **E K** (right)
- **Answer:** E
- **Figure:** cube net, faces G, H, J, K, M, N (REQUIRED)
- **Hint:** Put G at the bottom. H folds up as the right wall, and J folds round from H as the front wall. K folds over from J as the lid, on top. M and N fold down from K as the left and back walls. The lid is opposite the bottom, so K is opposite G. So the answer is E: K.

##### `oc-1ikkvm2` · batch 1 · spatial · Visualise

- **Question:** This net is folded to make a cube. Which two letters end up on opposite faces?
- **Options:** **A P and T** (right) · B P and U (these faces are apart in the net, but they fold round to share an edge) · C Q and U (these faces are apart in the net, but they fold round to share an edge) · D P and S (these faces are apart in the net, but they fold round to share an edge) · E Q and T (these faces are apart in the net, but they fold round to share an edge)
- **Answer:** A
- **Figure:** cube net, faces P, Q, R, S, T, U (REQUIRED)
- **Hint:** Put R at the bottom. Q and S fold up as the left and right walls (in a row of three squares, the first and the third are opposite). P folds round from Q as the back wall, and T folds round from S as the front wall, so P and T are opposite. U folds over from T as the lid, opposite R. The opposite pairs are P and T, Q and S, R and U. Of the pairs given, only P and T are opposite. So the answer is A: P and T.

##### `oc-0rb0co2` · batch 1 · spatial · Count in layers / Visualise

- **Question:** Every cube in this model rests on the table or on another cube. How many more cubes are needed to make it into a large cube 3 cubes long, 3 cubes wide and 3 cubes high?
- **Options:** A 6 (made a block only 2 cubes high) · B 12 (gave the number of cubes in the model) · **C 15** (right) · D 16 (missed a hidden cube in the model) · E 27 (gave the number of cubes in the large cube)
- **Answer:** C
- **Figure:** unit cubes, stack heights (back row first) 3, 2, 1 / 2, 1, 1 / 1, 1, 0 (REQUIRED)
- **Hint:** The large cube has 3 × 3 × 3 = 27 cubes. The model, stack by stack from the back: 3 + 2 + 1 + 2 + 1 + 1 + 1 + 1 = 12 cubes. 27 − 12 = 15. So the answer is C: 15.

##### `oc-1orenit` · batch 1 · spatial · Visualise

- **Question:** A large cube is made from 27 small cubes (3 by 3 by 3). The outside of the large cube is painted red. How many of the small cubes have red paint on exactly 2 of their faces?
- **Options:** A 1 (counted the cube in the very middle, which has no paint) · B 6 (counted the cubes in the middle of each face, which have 1 red face) · C 8 (counted the corner cubes, which have 3 red faces) · **D 12** (right) · E 24 (counted 2 cubes on every edge)
- **Answer:** D
- **Figure:** none
- **Hint:** A small cube with exactly 2 red faces sits on an edge of the large cube but not at a corner. Each of the 12 edges has 3 cubes: 2 corners and 1 in the middle. 12 × 1 = 12. So the answer is D: 12.

##### `oc-1wexfwa` · batch 1 · spatial · Count in layers / Visualise

- **Question:** Every cube in this model rests on the table or on another cube. Liam takes away every cube he can see when he looks straight down from above. How many cubes are left?
- **Options:** A 4 (missed a hidden cube in the model) · **B 5** (right) · C 6 (gave the number of cubes seen from above) · D 10 (took away only the top cube of the tallest stack) · E 11 (gave the number of cubes in the model)
- **Answer:** B
- **Figure:** unit cubes, stack heights (back row first) 3, 2, 2 / 2, 1, 0 / 1, 0, 0 (REQUIRED)
- **Hint:** The model has 3 + 2 + 2 + 2 + 1 + 1 = 11 cubes. From above you see the top cube of each stack: 6 stacks, so 6 cubes. 11 − 6 = 5. So the answer is B: 5.

##### `oc-1hhi4bs` · batch 1 · spatial · Spot the structure

- **Question:** 5 cubes are glued face to face in a straight row. How many square faces are on the outside of the row, the bottom included?
- **Options:** A 17 (left out the bottom faces) · B 20 (counted 4 faces for every cube and forgot the two end faces) · **C 22** (right) · D 26 (took off only 1 face for each join (2 faces touch at each join)) · E 30 (counted all 6 faces of every cube)
- **Answer:** C
- **Figure:** none
- **Hint:** 5 cubes have 5 × 6 = 30 faces. There are 4 joins, and 2 faces are hidden at each: 8 hidden faces. 30 − 8 = 22. So the answer is C: 22.

##### `oc-1l1eqgi` · batch 1 · spatial · Spot the structure

- **Question:** Three dice are stacked in a tower on a table. On every die, opposite faces add up to 7. The top of the tower shows 2. What is the total of the faces that cannot be seen because they touch another die or the table?
- **Options:** A 12 (forgot the bottom die) · B 14 (forgot the bottom face of the top die) · C 16 (used 2 for the bottom of the top die instead of the face opposite 2) · **D 19** (right) · E 21 (counted 7 for every die, as if the top face 2 were hidden too)
- **Answer:** D
- **Figure:** none
- **Hint:** Top die: only its bottom face is hidden, opposite the 2: 7 − 2 = 5. Middle die: its top and bottom are hidden, opposite faces: 7. Bottom die: its top and bottom are hidden: 7. 5 + 7 + 7 = 19. So the answer is D: 19.

#### Shapes and symmetry

##### `oc-0u8hlf3` · batch 1 · spatial · Count systematically

- **Question:** How many rectangles of any size can you find in this grid of 6 squares? (Squares count as rectangles.)
- **Options:** A 6 (counted only the small squares) · B 10 (did not count the squares) · C 12 (counted only the rectangles 1 square high) · D 17 (forgot the whole grid) · **E 18** (right)
- **Answer:** E
- **Figure:** squares grid 3 × 2, a shape of 6 squares (REQUIRED)
- **Hint:** Count by size. 1 by 1: 6. 1 by 2 (across): 4. 1 by 3: 2. 2 by 1 (up): 3. 2 by 2: 2. 2 by 3: 1. 6 + 4 + 2 + 3 + 2 + 1 = 18. So the answer is E: 18.

##### `oc-03eogii` · batch 1 · spatial · Draw a diagram

- **Question:** The shaded shape is reflected in the dashed line. How many squares are covered by the shape and its reflection together?
- **Options:** A 14 (doubled the 7 squares and forgot that some squares overlap) · **B 10** (right) · C 7 (counted only the shape) · D 6 (took the overlapping squares away twice) · E 3 (counted only the new squares the reflection adds)
- **Answer:** B
- **Figure:** squares grid 8 × 5, a shape of 7 squares, a dashed line x = 4 (REQUIRED)
- **Hint:** The shape has 7 squares. Reflect each square across the line: the same distance on the other side. 4 squares of the reflection land on the shape. Together: 7 + 7 − 4 = 10. So the answer is B: 10.

##### `oc-0h1k3fq` · batch 1 · spatial · Visualise

- **Question:** What is the smallest number of extra squares that must be shaded so that the dashed line is a line of symmetry of the whole pattern?
- **Options:** A 2 (looked only at the top row) · B 3 (missed the square needed in the bottom row) · **C 4** (right) · D 6 (shaded a new square for every shaded square, even where the mirror square is already shaded) · E 12 (doubled the 6 shaded squares)
- **Answer:** C
- **Figure:** squares grid 6 × 5, a shape of 6 squares, a dashed line x = 3 (REQUIRED)
- **Hint:** Look at each shaded square and its mirror square, the same distance on the other side of the line. Top row: 2 squares need a mirror square. Middle row: the square next to the line on the left is needed (the other two already match). Bottom row: 1. 2 + 1 + 1 = 4. So the answer is C: 4.

##### `oc-09cve96` · batch 1 · spatial · Count systematically

- **Question:** Each small square in this shape has sides of 2 cm. What is the perimeter of the shaded shape?
- **Options:** A 14 cm (used 1 cm for each side) · B 24 cm (missed 2 sides in the steps of the shape) · **C 28 cm** (right) · D 32 cm (worked out the area (8 squares × 4 cm²)) · E 64 cm (counted all 4 sides of every square)
- **Answer:** C
- **Figure:** squares grid 6 × 4, a shape of 8 squares (REQUIRED)
- **Hint:** Count the sides of small squares around the outside: 14. Each is 2 cm: 14 × 2 = 28 cm. So the answer is C: 28 cm.

##### `oc-1j59bur` · batch 1 · spatial · Draw a diagram

- **Question:** A square is cut into 4 identical rectangles that are side by side. Each rectangle has a perimeter of 20 cm. What is the area of the square?
- **Options:** A 16 cm² (gave the area of one rectangle) · B 25 cm² (used 20 cm as the perimeter of the square) · C 32 cm² (gave the perimeter of the square) · **D 64 cm²** (right) · E 100 cm² (used 20 ÷ 2 = 10 cm as the side of the square)
- **Answer:** D
- **Figure:** none
- **Hint:** Each rectangle is as long as the square's side and a quarter of it wide. Perimeter of a rectangle = 2 sides + 2 quarter-sides = 2 and a half sides = 20 cm. One side = 20 ÷ 2.5 = 8 cm. Area of the square = 8 × 8 = 64 cm². So the answer is D: 64 cm².

##### `oc-0xmfjf5` · batch 1 · spatial · Draw a diagram

- **Question:** What is the smaller angle between the hands of a clock at 2:30?
- **Options:** A 75° (gave the angle of the hour hand from the 12) · **B 105°** (right) · C 120° (left the hour hand on the 2) · D 135° (moved the hour hand back towards the 1 instead of on towards the 3) · E 255° (gave the larger angle)
- **Answer:** B
- **Figure:** none
- **Hint:** Each hour mark is 360° ÷ 12 = 30°. The minute hand points at the 6: 180° from the 12. The hour hand is half way between the 2 and the 3: 2 × 30° + 15° = 75°. 180° − 75° = 105°. So the answer is B: 105°.

##### `oc-1ugwhc1` · batch 3 · spatial · Count systematically

- **Question:** A diagonal joins two corners of a shape that are not next to each other. How many diagonals does a shape with 6 sides have?
- **Options:** A 3 (counted only the diagonals through the middle) · B 6 (counted the sides) · **C 9** (right) · D 15 (counted every line between two corners, the sides too) · E 18 (counted each diagonal twice, once from each end)
- **Answer:** C
- **Figure:** none
- **Hint:** From each corner, a diagonal goes to every corner except itself and its 2 neighbours: 6 − 3 = 3 diagonals. 6 corners × 3 = 18, but that counts each diagonal from both ends. 18 ÷ 2 = 9 diagonals. So the answer is C: 9.
- **Differs from batches 1 and 2 because** it counts diagonals of a shape, where batch 1 counts rectangles in a grid of squares.

##### `oc-0w6rk23` · batch 3 · spatial · Bar model

- **Question:** A rectangle is 3 times as long as it is wide. Its perimeter is 48 cm. What is its area?
- **Options:** A 18 cm² (gave the length) · B 36 cm² (squared the width) · **C 108 cm²** (right) · D 144 cm² (used a square with sides 48 ÷ 4) · E 432 cm² (used 4 parts for the whole perimeter (width 12, length 36))
- **Answer:** C
- **Figure:** none
- **Hint:** Half the perimeter is a length and a width: 48 ÷ 2 = 24 cm, which is 3 + 1 = 4 equal parts. Width: 24 ÷ 4 = 6 cm. Length: 3 × 6 = 18 cm. Area: 6 × 18 = 108 cm². So the answer is C: 108 cm².
- **Differs from batches 1 and 2 because** the length is a multiple of the width and the perimeter is split into parts, where batch 1 joins 4 rectangles into a square.

#### Area and volume

##### `oc-05rpbvu` · batch 2 · spatial · Split and rearrange

- **Question:** What is the area of this shape? All the corners are right angles.
- **Options:** A 63 cm² (found the area of the whole 9 by 7 rectangle round the shape) · B 55 cm² (used the full height for the left part as well as the bottom strip (counted a strip twice)) · C 47 cm² (used the 5 cm gap as the width of the top part (27 + 4 × 5)) · **D 43 cm²** (right) · E 32 cm² (found the perimeter)
- **Answer:** D
- **Figure:** rectilinear (REQUIRED)
- **Hint:** Split the shape into a bottom strip and a tall part on the left. Bottom strip: 9 cm × 3 cm = 27 cm². The left part above it: 4 cm wide and 7 − 3 = 4 cm tall: 4 × 4 = 16 cm². 27 + 16 = 43 cm². So the answer is D: 43 cm².

##### `oc-1ke2agq` · batch 2 · spatial · Count in layers / Visualise

- **Question:** A box with no lid is 5 cm long, 4 cm wide and 3 cm high. It is filled with 1 cm cubes. How many of the cubes do not touch the box at all (not a side and not the bottom)?
- **Options:** **A 12** (right) · B 18 (left out only the cubes on the sides, not the bottom) · C 24 (took off only one side of each pair) · D 40 (took away only the bottom layer) · E 60 (gave all the cubes in the box)
- **Answer:** A
- **Figure:** none
- **Hint:** The cubes that touch nothing are away from all 4 sides and the bottom. Length: 5 − 2 = 3. Width: 4 − 2 = 2. Height: 3 − 1 = 2 (no lid). 3 × 2 × 2 = 12. So the answer is A: 12.

##### `oc-0o45tso` · batch 2 · spatial · Count systematically

- **Question:** The shape is drawn on 1 cm squares, and some of its squares are cut in half along a diagonal. What is the area of the shape?
- **Options:** A 16 cm² (left out the half squares) · B 17 cm² (counted the 4 half squares as 1 square) · **C 18 cm²** (right) · D 20 cm² (counted each half square as a whole square) · E 24 cm² (counted every square in the 6 by 4 box round the shape)
- **Answer:** C
- **Figure:** squares grid 8 × 6, a shape of 18 squares (REQUIRED)
- **Hint:** Whole squares: 2 + 6 + 6 + 2 = 16. Half squares: 4, and 2 halves make 1 square: 4 ÷ 2 = 2. 16 + 2 = 18 cm². So the answer is C: 18 cm².

##### `oc-0dmddii` · batch 2 · word · Convert units first

- **Question:** A fish tank is 50 cm long, 20 cm wide and 30 cm high. It is filled with water to 5 cm below the top. How many litres of water are in the tank? (1 L = 1 000 cm³)
- **Options:** A 2.5 L (used 1 L = 10 000 cm³) · B 5 L (worked out the empty part at the top) · **C 25 L** (right) · D 30 L (filled the tank to the top) · E 250 L (used 1 L = 100 cm³)
- **Answer:** C
- **Figure:** none
- **Hint:** The water is 30 − 5 = 25 cm deep. Volume: 50 × 20 × 25 = 25 000 cm³. 25 000 ÷ 1 000 = 25 L. So the answer is C: 25 L.

##### `oc-0jo20ea` · batch 2 · spatial · List systematically

- **Question:** A rectangle has a perimeter of 24 cm. Its sides are whole numbers of centimetres. What is the largest area it can have? (A square counts as a rectangle.)
- **Options:** A 11 cm² (found the smallest area (11 cm by 1 cm)) · B 20 cm² (stopped at the first pair tried (10 cm by 2 cm)) · C 24 cm² (thought the area equals the perimeter) · D 35 cm² (thought a square does not count as a rectangle) · **E 36 cm²** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Two sides (a length and a width) add up to 24 ÷ 2 = 12 cm. 1 by 11: 11. 2 by 10: 20. 3 by 9: 27. 4 by 8: 32. 5 by 7: 35. 6 by 6: 36. The largest area is 36 cm². So the answer is E: 36 cm².

##### `oc-1e71x0w` · batch 2 · spatial · Count in layers / Visualise

- **Question:** A block 6 cm long, 4 cm wide and 2 cm high is made of 1 cm cubes. All the cubes are used to build a tower 2 cm long and 2 cm wide. How tall is the tower?
- **Options:** A 4 cm (divided 48 by 6 + 4 + 2) · B 6 cm (kept the 6 cm length as the height) · **C 12 cm** (right) · D 24 cm (divided 48 by 2 instead of by 2 × 2) · E 48 cm (gave the number of cubes)
- **Answer:** C
- **Figure:** none
- **Hint:** The block has 6 × 4 × 2 = 48 cubes. Each layer of the tower has 2 × 2 = 4 cubes. 48 ÷ 4 = 12 layers: 12 cm. So the answer is C: 12 cm.

##### `oc-0igufpr` · batch 3 · spatial · Subtract areas

- **Question:** A rectangular garden is 12 m long and 8 m wide. A path 1 m wide runs all the way round the inside edge of the garden. What is the area of the path?
- **Options:** **A 36 m²** (right) · B 40 m² (used the perimeter (40 m) and counted each corner twice) · C 44 m² (put the path round the outside of the garden) · D 60 m² (gave the area inside the path) · E 96 m² (gave the area of the whole garden)
- **Answer:** A
- **Figure:** none
- **Hint:** The whole garden: 12 × 8 = 96 m². Inside the path: (12 − 2) × (8 − 2) = 10 × 6 = 60 m². The path: 96 − 60 = 36 m². So the answer is A: 36 m².
- **Differs from batches 1 and 2 because** the path is a frame found by taking one rectangle from another, where batch 2 splits an L-shape into rectangles.

##### `oc-1mqy69k` · batch 3 · word · Count in layers / Visualise

- **Question:** A block of cheese is 10 cm long, 6 cm wide and 4 cm high. It is cut into cubes with edges of 2 cm. How many cubes are there?
- **Options:** A 10 (added 5, 3 and 2 instead of multiplying) · **B 30** (right) · C 60 (divided the volume by 4 (the area of one face of a cube)) · D 120 (divided the volume by 2 instead of by 8) · E 240 (gave the volume of the block)
- **Answer:** B
- **Figure:** none
- **Hint:** Along the length: 10 ÷ 2 = 5. Along the width: 6 ÷ 2 = 3. Up the height: 4 ÷ 2 = 2. 5 × 3 × 2 = 30 cubes. Check: 240 cm³ ÷ 8 cm³ = 30. So the answer is B: 30.
- **Differs from batches 1 and 2 because** the block is cut into 2 cm cubes (each edge divided by 2), where batch 2 rebuilds 1 cm cubes into a tower.

#### Angles

##### `oc-0t0hrcb` · batch 2 · spatial · Find the missing value

- **Question:** Three angles meet at a point. One of them is 140°. The other two, marked a, are equal. What size is each angle a?
- **Options:** A 20° (used 180° instead of 360°) · B 40° (used 180° and did not halve) · C 70° (halved 140°) · **D 110°** (right) · E 220° (did not halve)
- **Answer:** D
- **Figure:** angles at a point, rays at 0°, 140°, 250°; labels 140°, a, a (REQUIRED)
- **Hint:** Angles at a point add up to 360°. 360° − 140° = 220°. The two equal angles share it: 220° ÷ 2 = 110°. So the answer is D: 110°.

##### `oc-1hdag3k` · batch 2 · spatial · Bar model

- **Question:** The two angles p and q make a straight line. Angle q is 4 times as big as angle p. What size is angle q?
- **Options:** A 288° (used 360° instead of 180°) · **B 144°** (right) · C 135° (divided 180° by 4 and took it from 180°) · D 45° (divided 180° by 4) · E 36° (gave angle p)
- **Answer:** B
- **Figure:** angles at a point, rays at 0°, 144°, 180°; labels q, p, a straight line (REQUIRED)
- **Hint:** p and q together are 180°: that is 1 + 4 = 5 equal parts. One part: 180° ÷ 5 = 36°, which is p. q = 4 × 36° = 144°. So the answer is B: 144°.

##### `oc-12prk2o` · batch 2 · spatial · Visualise

- **Question:** Kai faces north. He turns 135° clockwise. Then he turns 270° anticlockwise. Which way does he face now?
- **Options:** **A south-west** (right) · B north-east (made both turns clockwise) · C south-east (made only the first turn) · D north-west (turned back 180° instead of 270°) · E east (made only the second turn)
- **Answer:** A
- **Figure:** none
- **Hint:** 135° clockwise from north is south-east (90° is east, and 45° more). Then 270° anticlockwise is the same as 90° clockwise. 90° clockwise from south-east is south-west. So the answer is A: south-west.

##### `oc-0wiwb14` · batch 2 · spatial · Find the missing value

- **Question:** A triangle has two equal sides. The angle between the two equal sides is 40°. What size is each of the other two angles?
- **Options:** A 20° (halved 40°) · **B 70°** (right) · C 100° (thought 40° is one of the two equal angles) · D 140° (did not halve) · E 160° (used 360° instead of 180°)
- **Answer:** B
- **Figure:** none
- **Hint:** The angles of a triangle add up to 180°. The other two angles are equal: 180° − 40° = 140°, and 140° ÷ 2 = 70°. So the answer is B: 70°.

#### Length, mass and capacity

##### `oc-1dnyfso` · batch 2 · word · Convert units first

- **Question:** A recipe needs 1.2 kg of flour. Ivy has 400 g of flour. Flour is sold in 250 g bags. What is the smallest number of bags she must buy?
- **Options:** A 47 (changed 1.2 kg to 12 000 g) · B 7 (added the 400 g she has instead of taking it away) · C 5 (forgot the 400 g she has) · **D 4** (right) · E 3 (rounded 3.2 bags down)
- **Answer:** D
- **Figure:** none
- **Hint:** 1.2 kg = 1 200 g. She needs 1 200 − 400 = 800 g more. 800 ÷ 250 = 3.2, so 3 bags are not enough. She must buy 4 bags. So the answer is D: 4.

##### `oc-11f0mz3` · batch 2 · word · Convert units first

- **Question:** Omar walks 13 m in 20 equal steps. Each of Ella's steps is 15 cm shorter than Omar's. How many steps does Ella take to walk 13 m?
- **Options:** A 2.6 (changed 13 m to 130 cm) · B 20 (gave Omar's steps) · **C 26** (right) · D 35 (added 15 to the number of steps) · E 260 (changed 13 m to 13 000 cm)
- **Answer:** C
- **Figure:** none
- **Hint:** 13 m = 1 300 cm. Omar's step: 1 300 ÷ 20 = 65 cm. Ella's step: 65 − 15 = 50 cm. 1 300 ÷ 50 = 26 steps. So the answer is C: 26.

##### `oc-1aw0xwa` · batch 2 · word · Read the scale

- **Question:** The jug shows how much water it holds. Leo pours in 3 cups of water, each 150 mL. How much water is in the jug now?
- **Options:** A 450 mL (gave only the water he poured in) · B 500 mL (added only one cup) · C 650 mL (read the level as 200 mL, the last number below it) · D 700 mL (worked out 3 × 150 as 350) · **E 800 mL** (right)
- **Answer:** E
- **Figure:** measuring jug to 1 000 mL, numbered every 200 mL, marks every 50 mL, water at 350 mL (REQUIRED)
- **Hint:** Each small mark is 50 mL. The water is 3 small marks above 200 mL: 350 mL. 3 × 150 mL = 450 mL. 350 + 450 = 800 mL. So the answer is E: 800 mL.

##### `oc-10upp9p` · batch 2 · word · Read the scale

- **Question:** The scale shows the mass of a bowl with 5 oranges in it. The bowl alone has a mass of 200 g. All the oranges have the same mass. What is the mass of one orange?
- **Options:** **A 200 g** (right) · B 240 g (forgot to take off the bowl) · C 1 kg (gave the mass of all 5 oranges) · D 180 g (read the pointer one small mark too low (1.1 kg)) · E 220 g (read the pointer one small mark too high (1.3 kg))
- **Answer:** A
- **Figure:** scale dial to 2 kg, numbered every 0.5 kg, marks every 0.1 kg, pointer at 1.2 kg (REQUIRED)
- **Hint:** The scale shows 1.2 kg = 1 200 g. The oranges: 1 200 − 200 = 1 000 g. One orange: 1 000 ÷ 5 = 200 g. So the answer is A: 200 g.

##### `oc-1m3vp1x` · batch 3 · word · Balance reasoning

- **Question:** A box with 3 books in it has a mass of 2.1 kg. The same box with 5 books in it has a mass of 3.3 kg. All the books have the same mass. What is the mass of the empty box?
- **Options:** A 600 g (gave the mass of one book) · B 700 g (divided 2.1 kg by 3, forgetting the box) · C 900 g (took away only 2 books from the first box) · D 1.2 kg (gave the mass of the 2 extra books) · **E 300 g** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** The second box has 2 more books and is 3.3 − 2.1 = 1.2 kg heavier. One book: 1.2 ÷ 2 = 0.6 kg. Three books: 1.8 kg. The box: 2.1 − 1.8 = 0.3 kg = 300 g. So the answer is E: 300 g.
- **Differs from batches 1 and 2 because** two weighings are compared to find one book and then the box, where batch 2 reads one scale and takes off a known bowl.

##### `oc-1fn75j3` · batch 3 · word · Read the scale

- **Question:** The ruler shows a pencil. A second pencil is 3.5 cm shorter. Five pencils like the second one are laid end to end. How long is the row, in metres?
- **Options:** **A 0.3 m** (right) · B 3 m (changed 30 cm to 3 m) · C 0.475 m (used the first pencil) · D 0.35 m (read the end of the pencil (10.5 cm) as its length) · E 0.65 m (added 3.5 cm instead of taking it away)
- **Answer:** A
- **Figure:** ruler 0 to 11 cm with mm marks; pencil from 1 to 10.5 cm (REQUIRED)
- **Hint:** The pencil goes from 1 cm to 10.5 cm: 10.5 − 1 = 9.5 cm. The second pencil: 9.5 − 3.5 = 6 cm. Five of them: 5 × 6 = 30 cm. 30 cm = 0.3 m. So the answer is A: 0.3 m.
- **Differs from batches 1 and 2 because** a length is read from a ruler (not from its zero) and used to build a row, where batch 2 counts steps over a distance.

#### Position, maps and directions

##### `oc-0wazqc7` · batch 3 · spatial · Count systematically

- **Question:** A robot moves from Home to Park, one square at a time, only to the right or up. How many different shortest routes can it take?
- **Options:** A 2 (counted only "all right, then all up" and "all up, then all right") · B 6 (counted the squares moved (3 + 3)) · C 8 (doubled three times (2 × 2 × 2)) · D 9 (multiplied 3 by 3) · **E 20** (right)
- **Answer:** E
- **Figure:** grid map, columns A–F, rows 1–5; Home in B1, Park in E4 (REQUIRED)
- **Hint:** Write in each square how many shortest routes reach it. Every square in Home's row or column (to the right or above) gets 1. Every other square gets the number below it plus the number to its left; row by row up from Home: 1, 1, 1, 1 / 1, 2, 3, 4 / 1, 3, 6, 10 / 1, 4, 10, 20. Park gets 20 routes. So the answer is E: 20.

##### `oc-02ytnns` · batch 3 · spatial · Draw a diagram

- **Question:** Leo starts in the square marked S, facing east. He moves 3 squares forward, turns 90° anticlockwise and moves 2 squares, then turns 90° anticlockwise again and moves 1 square. Which square is he in now?
- **Options:** **A C5** (right) · B C1 (turned clockwise both times) · C E5 (turned clockwise the second time) · D C4 (counted the square he started in as a move each time) · E B6 (swapped the 3 squares and the 2 squares)
- **Answer:** A
- **Figure:** grid map, columns A–F, rows 1–6; S in A3; compass (REQUIRED)
- **Hint:** Facing east, 3 squares: A3 → D3. 90° anticlockwise from east is north; 2 squares: D3 → D5. 90° anticlockwise from north is west; 1 square: D5 → C5. So the answer is A: C5.

##### `oc-1una9u9` · batch 3 · word · Convert units first

- **Question:** On a map, 1 cm stands for 250 m. Two towns are 7.4 cm apart on the map. How far apart are they really?
- **Options:** A 18.5 km (used 2 500 m for each centimetre) · **B 1.85 km** (right) · C 1 750 m (used 7 cm and dropped the 0.4) · D 185 m (multiplied 7.4 by 25) · E 257.4 m (added 7.4 to 250)
- **Answer:** B
- **Figure:** none
- **Hint:** 7 cm stands for 7 × 250 = 1 750 m, and 0.4 cm stands for 0.4 × 250 = 100 m. 1 750 + 100 = 1 850 m. 1 850 m = 1.85 km. So the answer is B: 1.85 km.

##### `oc-0ea0rjl` · batch 3 · spatial · Draw a diagram

- **Question:** Three corners of a square are at (2, 1), (5, 1) and (5, 4). What are the coordinates of the fourth corner?
- **Options:** **A (2, 4)** (right) · B (4, 2) (wrote the two numbers the other way round) · C (2, 5) (went up 4 from y = 1 instead of 3) · D (1, 4) (went one too far to the left) · E (2, 3) (counted the squares above y = 1 as 2 instead of 3)
- **Answer:** A
- **Figure:** none
- **Hint:** The side from (2, 1) to (5, 1) goes 3 across, so the square's sides are 3 long. From (5, 1) to (5, 4) goes 3 up. The fourth corner is 3 up from (2, 1): (2, 4). So the answer is A: (2, 4).

##### `oc-0znhf88` · batch 3 · spatial · Draw a diagram

- **Question:** From her house, Mia walks 300 m north, then 400 m east, then 300 m south. How far is she from her house now?
- **Options:** A 1 000 m (added every part of the walk) · **B 400 m** (right) · C 700 m (added 300 m and 400 m) · D 100 m (took 300 m away from 400 m) · E 600 m (added the two 300 m parts)
- **Answer:** B
- **Figure:** none
- **Hint:** The 300 m north and the 300 m south cancel out: she is back level with her house. Only the 400 m east is left. She is 400 m east of her house. So the answer is B: 400 m.

#### 3D objects and views

##### `oc-1uqkn0y` · batch 3 · spatial · Visualise

- **Question:** A prism has 12 vertices (corners). How many edges does it have?
- **Options:** A 6 (gave the sides of one end) · B 8 (gave the number of faces) · C 12 (gave the number of vertices) · **D 18** (right) · E 24 (doubled the vertices)
- **Answer:** D
- **Figure:** none
- **Hint:** A prism has two equal ends. 12 vertices means each end has 6 corners: a hexagonal prism. Each end has 6 edges, and 6 edges join the two ends. 6 + 6 + 6 = 18 edges. So the answer is D: 18.

##### `oc-0g37cgp` · batch 3 · spatial · Count in layers / Visualise

- **Question:** This model is made of cubes. Its front row is the row nearer to you in the picture. Leo looks at the model from straight in front. How many squares does he see?
- **Options:** A 4 (counted only the front row) · B 5 (counted the squares seen from the side) · C 6 (counted only the back row) · **D 7** (right) · E 10 (counted every cube)
- **Answer:** D
- **Figure:** unit cubes, stack heights (back row first) 2, 3, 1 / 1, 1, 2 (REQUIRED)
- **Hint:** From the front, each column shows its tallest stack. Left: the taller of 2 and 1 is 2. Middle: the taller of 3 and 1 is 3. Right: the taller of 1 and 2 is 2. 2 + 3 + 2 = 7 squares. So the answer is D: 7.

##### `oc-0l90ggu` · batch 3 · spatial · Visualise

- **Question:** Which solid has exactly 5 faces, 9 edges and 6 vertices?
- **Options:** A square pyramid (matched only the 5 faces (it has 8 edges and 5 vertices)) · B pentagonal pyramid (matched only the 6 vertices (it has 6 faces and 10 edges)) · C triangular pyramid (saw "triangular" and chose the pyramid (4 faces, 6 edges)) · D rectangular prism (thought of a box with no lid (a closed box has 6 faces and 12 edges)) · **E triangular prism** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** A triangular prism has 2 triangle ends and 3 rectangles: 5 faces. Edges: 3 on each end and 3 joining them: 9. Vertices: 3 on each end: 6. A square pyramid has 8 edges, so it does not match. So the answer is E: triangular prism.

##### `oc-0vf85uy` · batch 3 · spatial · Count systematically

- **Question:** An ant walks along the edges of a cube from one corner to the corner furthest away from it. It walks along as few edges as possible. How many different routes can it take?
- **Options:** A 3 (counted the edges on one route) · **B 6** (right) · C 8 (counted the corners of the cube) · D 9 (multiplied 3 by 3) · E 12 (counted all the edges of the cube)
- **Answer:** B
- **Figure:** none
- **Hint:** The furthest corner is 1 edge across, 1 edge back and 1 edge up: every shortest route uses 3 edges, one in each direction. The first edge can go 3 ways, then 2 ways, then 1 way. 3 × 2 × 1 = 6 routes. So the answer is B: 6.

### Statistics and probability

#### Data displays

##### `oc-0xv6o2h` · batch 1 · data · Read the scale

- **Question:** The column graph shows how many books a class read each month. How many more books were read in the two busiest months than in the two quietest months?
- **Options:** A 25 (compared only the busiest and the quietest month) · **B 30** (right) · C 50 (gave the total of the two quietest months) · D 80 (gave the total of the two busiest months) · E 130 (added all four months)
- **Answer:** B
- **Figure:** column graph (Books read by Month, scale in 5s): March 35, April 20, May 45, June 30 (REQUIRED)
- **Hint:** Busiest: May 45 and March 35: 80. Quietest: April 20 and June 30: 50. 80 − 50 = 30. So the answer is B: 30.

##### `oc-1va6679` · batch 1 · data · Read the scale

- **Question:** The picture graph shows how students travel to school. How many more students come by bus or car than walk or ride a bike?
- **Options:** A 32 (gave the number who come by bus or car) · B 20 (gave the number who walk or ride a bike) · C 18 (took away only the students who walk) · **D 12** (right) · E 3 (counted the symbols, not the students)
- **Answer:** D
- **Figure:** picture graph, each circle 4 students: Walk 14, Bus 22, Car 10, Bike 6 (REQUIRED)
- **Hint:** Each symbol is 4 students, so a half symbol is 2. Bus: 5 and a half symbols = 22. Car: 2 and a half = 10. Walk: 3 and a half = 14. Bike: 1 and a half = 6. Bus or car: 22 + 10 = 32. Walk or bike: 14 + 6 = 20. 32 − 20 = 12. So the answer is D: 12.

##### `oc-0ouphgs` · batch 1 · data · Work step by step

- **Question:** The dot plot shows how many goals a team scored in each game of a season. How many goals did the team score altogether in the games where it scored 3 or more goals?
- **Options:** A 5 (counted the games, not the goals) · B 9 (counted only the games with exactly 3 goals) · C 12 (added 3 + 4 + 5 without using the number of dots) · **D 18** (right) · E 32 (added the goals of every game)
- **Answer:** D
- **Figure:** dot plot of Goals scored in a game, 0 to 5: 2 above 0, 4 above 1, 5 above 2, 3 above 3, 1 above 4, 1 above 5 (REQUIRED)
- **Hint:** 3 goals: 3 games, 9 goals. 4 goals: 1 game, 4 goals. 5 goals: 1 game, 5 goals. 9 + 4 + 5 = 18. So the answer is D: 18.

##### `oc-1vzczas` · batch 1 · data · Find the missing value

- **Question:** Some students were asked, "Do you have a pet?" The table shows some of the answers. How many girls answered No?
- **Options:** A 6 (gave the boys who answered No) · **B 9** (right) · C 13 (gave the girls who answered Yes) · D 15 (gave the total who answered No) · E 22 (gave the total number of girls)
- **Answer:** B
- **Figure:** two-way table, rows Boys, Girls, Total; columns Yes, No, Total: 12, ?, 18 / ?, ?, ? / 25, ?, 40 (REQUIRED)
- **Hint:** Girls altogether: 40 − 18 = 22. Girls who answered Yes: 25 − 12 = 13. Girls who answered No: 22 − 13 = 9. So the answer is B: 9.

##### `oc-036en7w` · batch 1 · data · Work step by step

- **Question:** The table shows the favourite fruit of each student in a class. Which statement is true?
- **Options:** **A More than half of the students chose apple or banana.** (right) · B Exactly half of the students chose grape or mango. (added grape and mango as 7 + 6) · C Twice as many students chose apple as chose mango. (took 2 × 4 = 8 as close enough to 9) · D Banana was the least popular fruit. (picked the second smallest number) · E 26 students chose a fruit other than apple. (gave the total and forgot to take away apple)
- **Answer:** A
- **Figure:** table Fruit / Number of students: Apple, 9; Banana, 6; Grape, 7; Mango, 4 (REQUIRED)
- **Hint:** There are 9 + 6 + 7 + 4 = 26 students; half of 26 is 13. Apple or banana: 9 + 6 = 15, more than 13. (Grape or mango is 11; twice mango is 8, not 9; mango, not banana, is the least popular; 17 chose another fruit). So the answer is A: More than half of the students chose apple or banana.

##### `oc-1sg7q4y` · batch 2 · data · Find the missing value

- **Question:** The column graph shows the visitors to a museum from Monday to Thursday. There were 125 visitors from Monday to Friday. How many visitors came on Friday?
- **Options:** A 215 (added 125 and the four days) · B 125 (gave the total for the five days) · C 90 (gave the visitors from Monday to Thursday) · D 40 (read the Tuesday column one line too low) · **E 35** (right)
- **Answer:** E
- **Figure:** column graph (Visitors by Day, scale in 5s): Mon 25, Tue 30, Wed 15, Thu 20 (REQUIRED)
- **Hint:** Monday to Thursday: 25 + 30 + 15 + 20 = 90. Friday: 125 − 90 = 35. So the answer is E: 35.
- **Differs from batch 1 because** batch 1 compares columns that are shown; here a missing day is found from the total.

##### `oc-0ue1k6t` · batch 2 · data · Read the scale

- **Question:** The line graph shows the water in a tank over 6 hours. In which hour did the amount of water go down the fastest?
- **Options:** **A Between 3 h and 4 h** (right) · B Between 5 h and 6 h (picked the hour that ends with the least water) · C Between 0 h and 1 h (picked the steepest rise, not the steepest fall) · D Between 2 h and 3 h (picked the flat part, where the tank was fullest) · E Between 4 h and 5 h (picked the hour after the steep line)
- **Answer:** A
- **Figure:** line graph (Water (L) by Time (h), scales in 1s and 10s): (0, 20), (1, 40), (2, 50), (3, 50), (4, 20), (5, 10), (6, 0) (REQUIRED)
- **Hint:** Find the change in each hour: 0 to 1 h up 20 L, 1 to 2 h up 10 L, 2 to 3 h no change, 3 to 4 h down 30 L, 4 to 5 h down 10 L, 5 to 6 h down 10 L. The biggest fall is 30 L, between 3 h and 4 h. So the answer is A: Between 3 h and 4 h.
- **Differs from batch 1 because** batch 1 has no line graph; here the steepest part of a line is found.

##### `oc-0y2389m` · batch 2 · data · Use the fraction

- **Question:** The sector graph shows the favourite sports of 40 students. The Netball sector is half of the circle, the Soccer sector is a quarter, and the Tennis and Swimming sectors are equal. How many students chose Soccer or Tennis?
- **Options:** A 10 (gave only the students who chose Soccer) · **B 15** (right) · C 20 (gave the number for Netball) · D 30 (gave the number for Netball and Soccer together) · E 35 (took away only the Swimming students from 40)
- **Answer:** B
- **Figure:** sector (REQUIRED)
- **Hint:** Netball: half of 40 = 20. Soccer: a quarter of 40 = 10. Tennis and Swimming together: 40 − 20 − 10 = 10. They are equal: 10 ÷ 2 = 5 each. Soccer or Tennis: 10 + 5 = 15. So the answer is B: 15.
- **Differs from batch 1 because** batch 1 has no sector graph; here fractions of a circle give the numbers.

##### `oc-1prglbk` · batch 2 · data · Find the missing value

- **Question:** The table shows the favourite colours of a class, with one number missing. What fraction of the class chose green?
- **Options:** A 10 (gave the number of students, not the fraction) · B 1/2 (forgot yellow when finding green) · C 5/11 (compared green with the other students (10 out of 22)) · D 1/3 (used 30 students instead of 32 (10 out of 30)) · **E 5/16** (right)
- **Answer:** E
- **Figure:** table Colour / Number of students: Red, 7; Blue, 9; Green, ?; Yellow, 6; Total, 32 (REQUIRED)
- **Hint:** Green: 32 − 7 − 9 − 6 = 10. The fraction is 10 out of 32: 10/32 = 5/16. So the answer is E: 5/16.
- **Differs from batch 1 because** batch 1 checks statements about a complete table; here a missing number is found first and then given as a fraction.

##### `oc-1877zq6` · batch 3 · data · Read the scale

- **Question:** The column graph shows how many boys and how many girls borrowed library books each day. On the day when the most students borrowed books altogether, how many students borrowed books?
- **Options:** A 8 (read only one column on Thursday) · B 10 (read the tallest single column (girls on Wednesday)) · C 13 (chose Tuesday, the day with the most boys) · D 14 (added the columns of the day with the tallest column (Wednesday)) · **E 16** (right)
- **Answer:** E
- **Figure:** column graph (Students by Day, scale in 1s): Mon 6, Tue 9, Wed 4, Thu 8 (REQUIRED); Boys: Mon 6, Tue 9, Wed 4, Thu 8; Girls: Mon 7, Tue 4, Wed 10, Thu 8
- **Hint:** Add the two columns for each day: Mon 6 + 7 = 13, Tue 9 + 4 = 13, Wed 4 + 10 = 14, Thu 8 + 8 = 16. The most is on Thursday. 16 students. So the answer is E: 16.
- **Differs from batches 1 and 2 because** it adds two columns for each day and compares the totals, where batch 2 finds a missing day from a total.

##### `oc-0kpt2z2` · batch 3 · data · Use the fraction

- **Question:** The dot plot shows the quiz scores of a class. What fraction of the class scored 8 or more?
- **Options:** A 2/21 (counted only the scores of 9) · B 5/21 (counted only the scores of 8) · **C 1/3** (right) · D 1/2 (compared with the students below 8 (7 out of 14)) · E 13/21 (counted the scores of 7 as well)
- **Answer:** C
- **Figure:** dot plot of Quiz score, 4 to 9: 1 above 4, 3 above 5, 4 above 6, 6 above 7, 5 above 8, 2 above 9 (REQUIRED)
- **Hint:** Count every dot: 1 + 3 + 4 + 6 + 5 + 2 = 21 students. 8 or more: 5 + 2 = 7 students. The fraction is 7/21 = 1/3. So the answer is C: 1/3.
- **Differs from batches 1 and 2 because** it turns a count from a dot plot into a fraction of the class, where batch 1 totals goals and batch 2 finds a missing count in a table.

##### `oc-0p5u42f` · batch 3 · data · Work step by step

- **Question:** In the picture graph each symbol stands for 4 books. The graph is drawn again with each symbol standing for 8 books. How many symbols will the Fiction row have?
- **Options:** **A 3** (right) · B 6 (kept the same number of symbols) · C 12 (multiplied the 6 symbols by 8 and divided by 4) · D 24 (gave the number of books) · E 48 (multiplied 6 symbols by 8)
- **Answer:** A
- **Figure:** picture graph, each circle 4 books: Fiction 24, Science 16, History 8, Sport 20 (REQUIRED)
- **Hint:** The Fiction row has 6 symbols of 4 books: 6 × 4 = 24 books. With 8 books for each symbol: 24 ÷ 8 = 3. The row will have 3 symbols. So the answer is A: 3.
- **Differs from batches 1 and 2 because** it changes the key of a picture graph, where batch 1 reads and compares rows with the same key.

#### Logic and chance

##### `oc-0hz3bau` · batch 1 · data · Draw a diagram

- **Question:** In a class of 28 students, 15 play netball, 12 play tennis and 6 play neither sport. How many students play both sports?
- **Options:** A 33 (added 15, 12 and 6) · B 27 (added 15 and 12) · C 22 (gave the number who play at least one sport) · D 11 (added the 6 who play neither to the answer) · **E 5** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Students who play at least one sport: 28 − 6 = 22. Netball + tennis = 15 + 12 = 27, which counts the students who play both twice. 27 − 22 = 5. So the answer is E: 5.

##### `oc-0wemi8q` · batch 1 · data · Draw a diagram

- **Question:** At a school, every student in the chess club is also in the band. Some students in the band play soccer. Which statement must be true?
- **Options:** **A Any student who is not in the band is not in the chess club.** (right) · B Every student in the band is in the chess club. (turned the first fact round) · C Some students in the chess club play soccer. (thought the band students who play soccer must include chess club students) · D No student in the chess club plays soccer. (thought the soccer players must be band students who are not in the chess club) · E Every student who plays soccer is in the band. (turned the second fact round)
- **Answer:** A
- **Figure:** none
- **Hint:** Draw the chess club as a circle inside the band circle. The soccer circle overlaps the band circle, but it may or may not reach the chess club, and it may go outside the band. A student outside the band circle is outside the chess club circle too, so that statement must be true. Each other statement is false in at least one drawing that fits the facts. So the answer is A: Any student who is not in the band is not in the chess club.

##### `oc-057tfne` · batch 1 · data · Think of the worst case

- **Question:** A bag holds 5 red, 3 blue and 4 green counters. Leo takes counters out without looking. What is the smallest number he must take out to be sure of having 2 red counters?
- **Options:** A 2 (thought 2 counters could be enough) · B 4 (found how many to be sure of 2 counters of the same colour) · C 7 (took all the blue and green counters but no red ones) · D 8 (stopped after the first red counter) · **E 9** (right)
- **Answer:** E
- **Figure:** none
- **Hint:** Think of the worst luck: he takes all 3 blue and all 4 green counters first (7 counters, no red). The next 2 must both be red. 7 + 2 = 9. So the answer is E: 9.

##### `oc-1joges7` · batch 3 · data · Draw a diagram

- **Question:** Ana, Ben, Kai, Mia and Sam stand in a line. Kai is first. Sam is last. Mia is directly behind Ana. Ben is not next to Kai. Who is directly in front of Sam?
- **Options:** **A Ben** (right) · B Mia (left out the clue "Ben is not next to Kai" (Ben second, Mia fourth)) · C Ana (gave who is directly behind Kai, not who is in front of Sam) · D Kai (gave the person at the front of the line) · E It cannot be worked out (thought the clues are not enough)
- **Answer:** A
- **Figure:** none
- **Hint:** Kai is 1st and Sam is 5th, so Ana, Mia and Ben fill places 2 to 4, with Mia just after Ana. Ben is not next to Kai, so Ben is not 2nd: Ana is 2nd, Mia 3rd, Ben 4th. Ben is directly in front of Sam. So the answer is A: Ben.
- **Differs from batches 1 and 2 because** it orders people from clues about places in a line, where batch 1 reasons about clubs, a Venn count and the worst case.

##### `oc-15o9qj2` · batch 3 · data · Draw a diagram

- **Question:** Ella is taller than Ruby. Max is shorter than Ruby. Jun is taller than Ella. Priya is shorter than Max. Who is the second tallest?
- **Options:** A Jun (gave the tallest) · **B Ella** (right) · C Ruby (gave the one in the middle) · D Max (gave the second shortest) · E Priya (gave the shortest)
- **Answer:** B
- **Figure:** none
- **Hint:** Put them in order from the clues: Jun is above Ella, Ella above Ruby, Ruby above Max, Max above Priya. Tallest to shortest: Jun, Ella, Ruby, Max, Priya. The second tallest is Ella. So the answer is B: Ella.
- **Differs from batches 1 and 2 because** it orders five people from four comparisons, where batch 1 asks which statement about clubs must be true.

#### Chance and likelihood

##### `oc-1i709ab` · batch 2 · data · Use the complement

- **Question:** A bag holds 4 red, 5 blue and 3 green marbles. Mei takes one marble without looking. What is the chance that it is not blue?
- **Options:** A 2/3 (thought 2 of the 3 colours are not blue, so 2/3) · **B 7/12** (right) · C 5/12 (gave the chance that it is blue) · D 1/3 (thought each colour is equally likely (1 of 3 colours)) · E 1/4 (gave the chance that it is green)
- **Answer:** B
- **Figure:** none
- **Hint:** There are 4 + 5 + 3 = 12 marbles. Not blue: 4 red + 3 green = 7 marbles. The chance is 7 out of 12: 7/12. So the answer is B: 7/12.

##### `oc-0bhx090` · batch 2 · data · Use the fraction

- **Question:** A spinner has 8 equal parts: 3 red, 2 blue, 2 green and 1 yellow. Ana spins it once. What is the chance that it lands on blue or green?
- **Options:** A 1/8 (counted only one part) · B 1/4 (counted only blue) · C 3/8 (gave the chance of red) · **D 1/2** (right) · E 5/8 (gave the chance of not red)
- **Answer:** D
- **Figure:** none
- **Hint:** Blue or green: 2 + 2 = 4 of the 8 equal parts. 4/8 = 1/2. So the answer is D: 1/2.
- **Replaces** `oc-0szvnfg` ("A spinner has 4 equal parts numbered 1, 2, 3 and 4. Jun spins it twice and adds the two numbers. What is the chance that the total is 5?") in its place: two spins are a two-step chance experiment (Stage 4); Stage 3 has one-step chance only.

##### `oc-1wrz5ns` · batch 2 · data · Expected = probability × trials

- **Question:** A normal die is rolled 60 times. About how many times would you expect a number greater than 4?
- **Options:** A 10 (counted only the 6, not the 5) · B 15 (divided 60 by 4) · **C 20** (right) · D 30 (counted 4 as greater than 4) · E 40 (counted the numbers 4 or less)
- **Answer:** C
- **Figure:** none
- **Hint:** Greater than 4: 5 or 6, which is 2 of the 6 numbers. 2/6 = 1/3 of the rolls. 60 ÷ 3 = 20. So the answer is C: 20.

##### `oc-1bpjs76` · batch 2 · data · Use the fraction

- **Question:** A bag holds only red and blue counters. The chance of taking a red counter is 3/8. There are 15 blue counters. How many red counters are there?
- **Options:** **A 9** (right) · B 15 (thought there are as many red counters as blue) · C 24 (gave the number of counters in the bag) · D 25 (thought the 15 blue counters are 3/8 of the bag, then took them away) · E 40 (thought the 15 blue counters are 3/8 of the bag)
- **Answer:** A
- **Figure:** none
- **Hint:** Red is 3/8 of the counters, so blue is 5/8. 15 blue counters are 5 eighths: one eighth is 15 ÷ 5 = 3. Red is 3 eighths: 3 × 3 = 9. So the answer is A: 9.

##### `oc-0ye6o4t` · batch 3 · data · Use the fraction

- **Question:** A bag has 12 counters. Some are red and the rest are blue. The chance of taking a red counter is 1/4. Sam puts 4 more red counters into the bag. What is the chance of taking a red counter now?
- **Options:** A 3/16 (added 4 to the total but not to the red counters) · B 1/4 (thought the chance stays the same) · **C 7/16** (right) · D 7/12 (added the 4 red counters but did not add them to the total) · E 5/8 (added 4 to the top and the bottom of 1/4)
- **Answer:** C
- **Figure:** none
- **Hint:** Red at the start: 1/4 of 12 = 3. Now there are 3 + 4 = 7 red counters out of 12 + 4 = 16. The chance is 7 out of 16: 7/16. So the answer is C: 7/16.
- **Differs from batches 1 and 2 because** the bag changes and the chance is worked out again, where batch 2 uses a chance to find a count.

##### `oc-1kjg2fr` · batch 3 · data · List systematically

- **Question:** A normal die is rolled once. Which of these is more likely than rolling an even number?
- **Options:** A a number greater than 3 (thought 4, 5 and 6 beat 2, 4 and 6 (both are 3 of the 6 numbers)) · **B a number less than 5** (right) · C an odd number (thought odd numbers are more likely (3 of the 6, the same as even)) · D a number less than 3 (counted 1, 2 and 3 (only 1 and 2 are less than 3)) · E a 6 (thought 6 is the most likely number)
- **Answer:** B
- **Figure:** none
- **Hint:** An even number is 2, 4 or 6: 3 of the 6 numbers. Less than 5 is 1, 2, 3 or 4: 4 of the 6 numbers. Greater than 3 and odd are 3 of 6 each; less than 3 is 2 of 6; a 6 is 1 of 6. Only "a number less than 5" is more likely. So the answer is B: a number less than 5.
- **Differs from batches 1 and 2 because** it compares the chances of several events, where batch 2 works out one chance as a fraction.

##### `oc-0ah0zug` · batch 3 · data · Expected = probability × trials

- **Question:** A spinner has 10 equal parts, and some of them are red. Kai spins it 200 times and it lands on red 58 times. About how many of the 10 parts are red?
- **Options:** A 58 (gave the number of red results) · B 29 (gave 58 out of 200 as 29 out of 100) · C 5.8 (divided 58 by 10) · **D 3** (right) · E 2 (took 58 out of 200 as about 2 out of 10)
- **Answer:** D
- **Figure:** none
- **Hint:** 58 out of 200 is about 60 out of 200, which is 3 out of 10. Each part should come up about 1/10 of the time: 200 ÷ 10 = 20 times. 58 ÷ 20 is about 3, so about 3 parts are red. So the answer is D: 3.
- **Differs from batches 1 and 2 because** it works back from results to the spinner, where batch 2 works from a die to an expected count.

