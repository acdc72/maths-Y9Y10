# OC-style question bank — Phases 4b-1 and 4b-2 (100 questions in two batches)

Our own OC-style questions for the **OC mock test** of the Years 5–6 course (s3, `docs/mock-test-4a.md` section 9).
Nothing here is shown anywhere else in the app. Batch 1 (50 questions) came with Phase 4b-1 (PR #43); batch 2 (50 more)
with Phase 4b-2, branch `feature/oc-bank-4b2`. Batch 1 is unchanged: its 50 questions are byte-identical to main.

## 1. Purpose and place in the app

- The bank is **not a course**: no picker entry, no home page, no Practice, no Review mistakes, no daily goal, and it
  is not in the diagram gallery. `index.html` loads `content/oc.js` only when an OC mock paper is built or a paper with
  oc questions is reviewed (`OC_BANK`, version = the first 10 hex of the file's sha256). `tests/oc-bank.test.js` proves
  that no oc question, hint or figure can appear anywhere except the mock test screen and its review.
- The mock paper after Phase 4b-2: oc 14 (Number and algebra 7, Measurement and space 5, Statistics and probability 2)
  + s3 Level 3 21 (10 / 9 / 2). The topic is the oc "unit" for the unit cap and the no-neighbours rule.
- `content/oc.js` is generated: edit only `tests/sympy_oc_bank.py` and run `python tests/sympy_oc_bank.py --write`
  (it rewrites `content/oc.js`, the oc version in `index.html` and the generated part of this file). The file holds
  batch 1 first, in its Phase 4b-1 order, then batch 2.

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
app. A batch-2 question in a topic batch 1 also has carries a **"differs from batch 1 because …"** note, also only
here. The batch is not a field in `content/oc.js` (adding one would change batch 1's bytes); it is the position in the
file (the first 50, the next 50) and is shown on each question below.

New strategy tag (none of the s3 tags fitted): **Think of the worst case** (the counters question, batch 1). Batch 2
adds no new tag.

## 4. Rules the generator checks (`python tests/sympy_oc_bank.py`)

- Every key computed (sympy `Rational`, exact integer code for counting and puzzles, a cube-folding routine for the
  nets, a model check for the "must be true" question); the key option equals the computed answer and no wrong option
  does; no two options equal in value (so never "0.5" and "1/2"); no option is a bare letter A–E.
- Mix of each batch: Number and algebra 25, Measurement and space 17, Statistics and probability 8; each type at least
  8; at most 8 questions of one topic; each key letter 8–12 times (each batch's keys are placed on their own, so a later
  batch never moves an earlier key). Batch 1: at least 8 topics. Batch 2: at least 4 topics batch 1 does not have.
- The whole bank: at most 14 questions of one topic; each topic in one strand.
- Batch 1 byte-identical to the base ref (`OC_BASE_REF`, default origin/main): its 50 questions are the first 50 of
  `content/oc.js`, with the same text, options, keys, hints and figures, so the same IDs.
- No near-duplicates: no batch-2 question shares 60% or more of its words with a batch-1 question once numbers are made
  "#" and names "N" (a word-overlap check; the "differs" notes and this review are the real test).
- Every wrong option has its why note; every hint ends with the key and its option; every strategy tag is known; every
  batch-2 question in a topic batch 1 has carries its "differs" note.
- Figures: existing types only; every cube net folds into a cube; the figure suites check every oc figure with the
  courses' rules (drawn to scale, the answer never in the figure or its alt text except data values to read, labels
  8 units apart, fits at 320 px, nets folded, both fonts).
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

**The whole bank** (100 questions)

| Strand | word | pattern | spatial | data | Total |
|---|---|---|---|---|---|
| Number and algebra | 24 | 25 | 1 | 0 | 50 |
| Measurement and space | 12 | 0 | 22 | 0 | 34 |
| Statistics and probability | 0 | 0 | 0 | 16 | 16 |
| Total | 36 | 25 | 23 | 16 | 100 |

| Topic | Strand | Batch 1 | Batch 2 | Bank |
|---|---|---|---|---|
| Money and shopping | Number and algebra | 6 | 2 | 8 |
| Rates and sharing | Number and algebra | 6 | 2 | 8 |
| Number patterns | Number and algebra | 7 | 3 | 10 |
| Number puzzles | Number and algebra | 6 | 5 | 11 |
| Fractions and decimals | Number and algebra | 0 | 7 | 7 |
| Place value and estimation | Number and algebra | 0 | 6 | 6 |
| Time problems | Measurement and space | 4 | 3 | 7 |
| Nets and cubes | Measurement and space | 7 | 0 | 7 |
| Shapes and symmetry | Measurement and space | 6 | 0 | 6 |
| Area and volume | Measurement and space | 0 | 6 | 6 |
| Angles | Measurement and space | 0 | 4 | 4 |
| Length, mass and capacity | Measurement and space | 0 | 4 | 4 |
| Data displays | Statistics and probability | 5 | 4 | 9 |
| Logic and chance | Statistics and probability | 3 | 0 | 3 |
| Chance and likelihood | Statistics and probability | 0 | 4 | 4 |

Keys, batch 1: A 10, B 10, C 10, D 10, E 10.

Keys, batch 2: A 9, B 10, C 12, D 10, E 9.

## Questions

100 questions, grouped by strand and topic. Every answer and option below was computed in tests/sympy_oc_bank.py. The key is in bold;
each wrong option shows the mistake it models (its "why" note, not shown in the app). A batch-2 question in a topic batch 1 also has says
how it differs from batch 1.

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

