# Phase 2a — marking fixes and new answer types

Branch `feature/marking-2a`. The marking code is shared by every course (`markAnswer` and `isCorrect` in `index.html`).
This file is the plan, the decisions and the review list of every Year 9 marking change.

## 1. Marking fixes (every question, no field needed)

| Rule | Accepted now | Still wrong |
|---|---|---|
| Letters of a monomial in any order | `15yx` = `15xy`; `6ba(2a+3b)` = `6ab(2a+3b)`; `yx²` = `x²y`; `2rπ` = `2πr`; `A/(1+tr)` = `A/(1+rt)` | `15xy²` for `15x²y` (powers stay with their letter); `3 ro 4`, `13 yb 9`, `√15 mc` (the words "or", "by" and the units cm, mm, km, kg, mL, ha are never reordered); three letters in a row (`pqr`, `sas`: names and words) |
| Prime powers in any order | `3²×2³`, `3^2*2^3`, `2³·3²`, `2³3²`, `2^3 3^2` = `2³×3²` | `2×2×2×3×3`, `72`, `2^33^2` (no space: 2 to the power 33), `10²×5` for `5×10²` (10 is not prime: order kept) |
| π products and quotients | `10×π`, `10*π`, `π×10`, `π10`, `10 pi` = `10π`; `9π/2` = `4.5π`; `60+9π/2` = `60+4.5π`; `π/2` = `0.5π`; `20π/6` = `10π/3` | `3.33π` for `10π/3` (no rounding asked), `9π/3` for `4.5π`, `31.4` for `10π` |
| Units | `°C`, `ha`, `degree(s)` added to the units the marker strips after a number ("7 degrees", "7°C", "−3 °C", "5 ha"); `km/h`, `m/s`, `mL`, `m³`, `units`, `units²` were already stripped and are now tested | "8 degrees" for 7 |
| `·` and `⋅` | read as × (like `*`) | |

Nothing is expanded, factorised or worked out, so the wording still sets the rules: "Factorise" rejects the expanded
form, "Expand" rejects the factored form, a stated rounding rejects extra decimal places, and an answer written
"x = …" is not met by "y = …". These are checked in `tests/marking-2a.test.js`.

## 2. New answer types (a field on the question)

A question without one of these fields is marked exactly as before.

| Field | Example | Marking |
|---|---|---|
| `mixed: true` | `a: "3/2"` or `a: "1 1/2"` | "1 1/2", "1½", "1 ½", "1 and 1/2", "3/2", "1.5" are right; "21/2" typed with no space is 21/2. Without the field, "1 1/2" is read as 11/2, as before. |
| `simplest: true` | `a: "3/4"`, `a: "2:3"` | A fraction or ratio of the right value that is not in simplest form ("6/8", "4 : 6", "1:1.5") gets **"Correct value, but give it in simplest form."**: not right, not a mistake (no mistakes book, no dispute link). A decimal of the right value ("0.75") is still right, as before. |
| `form: "fraction"` (PR #28 review) | `a: "9/20"`, on "Write 0.45 as a fraction in simplest form." | A decimal of the right value ("0.45", "0.450") gets **"Give it as a fraction."** (`'fraction'`): not right, not a mistake (no mistakes book, no dispute link), the first try is used, as for simplest form. A decimal the normal marking would accept for the answer ("0.33" for 1/3) gets the same reply; any other decimal ("0.46", "0.3" for 1/3) is wrong. A fraction is marked as before, simplest rules included ("9/20" right; "18/40" right, or the simplest-form reply with `simplest: true`). Without the field a decimal of the right value is right, as before. |
| `form: "mixed"` (with `mixed: true`) | `a: "1 1/2"`, on "Work out 2/3 ÷ 4/9. Give your answer as a mixed number." | An improper fraction or a decimal of the right value ("3/2", "6/4", "3 / 2", "1.5") gets **"Give it as a mixed number."** (`'mixed'`, handled as above). "1 1/2", "1½", "1 and 1/2" are right; "1 2/4" is right too (the question does not ask for simplest form). "11/2" (no space), "2/3", "1.6" are wrong. Without `form`, `mixed: true` alone marks "3/2" and "1.5" right, as before. |
| `kind: "word"`, `accept: [...]` | `a: "categorical"`, `accept: ["categorical", "category"]` | The answer or a listed word or phrase; case, spaces and a full stop at the end are ignored. A plural is accepted only when listed with "(s)": `"triangle(s)"` accepts "triangle" and "triangles". No maths marking. |
| `kind: "time"` | `a: "8:35 pm"` | "h.mm" is read as "h:mm" (1–2 digit hour, exactly 2 digit minutes 00–59): "8:35 pm" = "8:35pm" = "8.35 pm" = "8:35 p.m." = "20:35" = "20.35"; "10.30" = "10:30". When the answer has am/pm, a 12-hour time without am/pm that is right with the suffix ("8:35", "8.35") gets **"Add am or pm."** (`'ampm'`: not right, not a mistake, the first try is used, as for simplest form); a wrong suffix ("8:35 am") is wrong. When the answer has no am/pm, "8:35" is right only when the question has no am/pm (a digit followed by am or pm). "08:35" is morning. Outside `kind: "time"`, "8.35" is still a decimal. |
| `mc: [5 options]`, `a: "A"`–`"E"` | `mc: ["21", "27", "29", "33", "39"], a: "C"` | Five tap buttons (A–E in a circle, the option text beside it, at least 44 px high), no text box. The first tap is the answer: right or wrong feedback, all buttons locked. The goal and the mistakes book follow the typed-answer rules (first try, no hint). The hint can be opened before the tap. No "I think my answer is right". Keys A–E (when a choice has focus) pick a choice. Screen readers read each button as "A: 21" in a group named by the question. Typed text never marks an mc question. |

## 3. Decisions to confirm (differences from the prompt)

1. **The simplest-form reply (and the am/pm nudge) uses up the first try.** After "6/8" then "3/4", the answer is right but does not count
   for today's goal ("Only first-try answers count"). It is not a mistake. Say if it should leave the first try open.
2. **A wrong multiple-choice tap does not show the right letter**, as a wrong typed answer does not show the answer:
   "❌ Not quite — A is not right. Tap the hint to see why."
3. **Mixed numbers are a field (`mixed: true`), not a rule for every question**: for every question it would turn a
   right answer wrong ("1 1/2" is a stored answer 11/2 today), which the Year 9 test forbids. So Year 9 has no mixed
   number change.
4. **Letter orders cover two letters next to each other** (`xy`, `ab`, with powers: `x²y`). Three letters in a row are
   kept as typed, because they are often names (`pqr`, `△PQR`) or words (`sas`, `yes`). No Year 9 or Stage 4 answer
   has a three-letter monomial.
5. **Two-letter words and units are never reordered** (or, by, cm, mm, km, kg, mL, ha): found by the Year 9 diff,
   where "3 ro 4" and "√15 mc" had become right.
6. **Small rules.** The plural is written "(s)" in the `accept` list. Times (owner fix on PR #24): in `kind: "time"`
   questions "h.mm" is read as "h:mm", as Australian schools write "10.30"; a time right but for its am/pm gets "Add am
   or pm." (`'ampm'`, the same kind of nudge as simplest form: not a mistake, the first try is used). Outside
   `kind: "time"`, "8.35" is a decimal as before.

## 4. Year 9 safety (`tests/marking-diff.test.js`)

Every Year 9 Practice and assessment question (699) is marked by `origin/main`'s page and by this one on: its stored
answer, its alts, the other answers of the same chapter and level (the cross-check), three changed forms, and the
student forms of this phase made from each stored answer and alt (letter orders, factor orders, π forms, mixed numbers,
and the new units the question uses). Every input whose result differs is listed in `tests/marking-changes-2a.json`
and below. The test fails if a change is right → wrong, if a change is not in the file, or (when the page differs
from main) if an entry no longer gets its approved result on this page (Phase 2b-1: the entries are on main now, so
"no longer a difference from main" would flag them all). `node tests/marking-diff.test.js --write` rewrites the file and the list
below; review the diff before committing it.

Summary: 111 changes, all wrong → right: 48 a number with "degrees", 38 π forms (10×π, π10, …), 23 letter orders
(4nm(2m+3n), 3yx³, A/(1+tr), V/(wl), …) and 2 with the dot sign (13·9). No mixed-number change (the field is
opt-in) and no prime-power change (Year 9 has no product of prime powers as an answer).

The Year 9 ID snapshot is unchanged, and Year 9's home, a practice set and Me are pixel-identical to main
(`tests/y9_pixels_ui.py`).

## 5. Stage 4

`tests/sympy_s4_bank.py` no longer adds the letter-order and prime-factor-order alts (345 alts → 301); the bracket forms
("100 − (2x + 3y)") stay, since the marking does not expand. The student-form checks still pass, with 8 more (2^3 3^2,
3²2³, 10×π, π10, 60+9π/2, 9π/2+60 accepted; 2^33^2, 60+9π rejected). Questions and IDs are unchanged; `content/s4.js` and its
version in `COURSES` change with the alts.

**`form` (PR #28 review, Stage 4 only).** `form: "fraction"` is on every s4 question that says "as a fraction" (9),
and `form: "mixed"` on the mixed-number question (2/3 ÷ 4/9). Their decimal alts (0.45, 0.5, 0.75, 0.1) and the alts
"3/2" and "1.5" are gone, so that the reply, not the alt, decides. `tests/sympy_s4_bank.py` checks that `form:
"fraction"` is exactly on the questions that say "as a fraction" and that none of them has a decimal alt; its student
forms type "0.45" (for 0.45 and for 45%), "0.75" (for 1/2 + 2/3 × 3/8), "3/2" and "1.5" (for 2/3 ÷ 4/9). Year 9 has
no question with the field: its marking and IDs are unchanged (the marking diff and the ID snapshot pass as before).

## 6. Tests

- `tests/marking-2a.test.js`: every rule above with right and wrong forms, the multiple-choice flow on a stub page, and
  deliberate faults: mixed numbers off, simplest not enforced, word synonyms ignored, time am/pm ignored, a second
  multiple-choice tap counted, a multiple-choice answer accepted from the text box; PR #28 review: `form` ignored, and
  `form: "mixed"` ignored (improper fractions right again). The fraction and mixed-number replies in the practice flow:
  not right, not a mistake, no dispute link, first try used.
- `tests/marking_2a_ui.py`: the TEST-ONLY fixture course `tests/fixtures/fx-marking.js` (one question of each new
  type) at 320 px, iPhone, iPad and laptop, light and dark.
- `tests/y9_pixels_ui.py`: Year 9 home, practice set and Me against main.
- `tests/marking-diff.test.js`: the approved list (section 4).

<!-- generated by tests/marking-diff.test.js --write: do not edit below -->

111 Year 9 inputs are marked differently from main (all of them wrong → right). Each row: the question, its stored answer, the input, and what main and this branch say.

| # | Question ID | Question (start) | Stored answer | Input | Main | 2a |
|---|---|---|---|---|---|---|
| 1 | 13-0559a0l | From top of a 50 m cliff, angle of depression to a boat is 30°. Distan | 86.60 | `86.60 degrees` | wrong | right |
| 2 | 13-06n063h | From the top of a cliff 80 m high, the angle of depression to a boat i | 172 | `172 degrees` | wrong | right |
| 3 | 13-07n6s7u | Find tan 60° as an exact value. | √3 | `1.73 degrees` | wrong | right |
| 4 | 13-07n6s7u | Find tan 60° as an exact value. | √3 | `1.732 degrees` | wrong | right |
| 5 | 13-08t90n5 | Points A and B are 100 m apart on level ground, in line with the base  | 136.6 | `136.6 degrees` | wrong | right |
| 6 | 13-0biqb8d | A plane takes off at 15° to the ground and flies 3 km in a straight li | 2.90 | `2.9 degrees` | wrong | right |
| 7 | 13-0biqb8d | A plane takes off at 15° to the ground and flies 3 km in a straight li | 2.90 | `2.90 degrees` | wrong | right |
| 8 | 13-0f0qwee | From 30 m away on level ground, the angle of elevation to the top of a | 23.4 | `23.4 degrees` | wrong | right |
| 9 | 13-0hiy6ox | From point P on level ground, the angle of elevation to the top of a t | 64.9 | `64.9 degrees` | wrong | right |
| 10 | 13-0k58ts0 | A hiker walks 10 km on a bearing of 300°T, then 24 km on a bearing of  | 26 | `26 degrees` | wrong | right |
| 11 | 13-0nv2i5d | Find θ to the nearest degree if tan θ = 1.5. | 56° | `56 degrees` | wrong | right |
| 12 | 13-0p4mvn3 | A road rises at 8° to the horizontal. How far do you climb vertically  | 69.6 | `69.6 degrees` | wrong | right |
| 13 | 13-0q93kok | A helicopter flies at 800 m. Angle of elevation from observer is 25°.  | 1716 | `1716 degrees` | wrong | right |
| 14 | 13-0sdlwg0 | A ladder makes 65° with the ground and reaches 4.5 m up a wall. How lo | 4.97 | `4.97 degrees` | wrong | right |
| 15 | 13-0tjvb0v | A kite string 40 m long makes an angle of 52° with the ground. How hig | 31.5 | `31.5 degrees` | wrong | right |
| 16 | 13-0x6el94 | Find sin 45° as an exact value. | √2/2 | `0.707 degrees` | wrong | right |
| 17 | 13-0zkt1tl | In a right-angled triangle, an angle is 40° and the hypotenuse is 12 c | 9.19 | `9.19 degrees` | wrong | right |
| 18 | 13-13ie7ga | A plane flies 300 km on a bearing of 130°T. How far east of its starti | 229.8 | `229.8 degrees` | wrong | right |
| 19 | 13-15g989g | In a right triangle, angle 30°, hypotenuse 10 cm. Find the opposite si | 5 | `5 degrees` | wrong | right |
| 20 | 13-188z2tm | Use the sine rule a/sin A = b/sin B: in △ABC, A = 40°, B = 65° and a = | 14.1 | `14.1 degrees` | wrong | right |
| 21 | 13-1b2r2cl | In a right-angled triangle, an angle is 35° and the adjacent side is 8 | 5.60 | `5.6 degrees` | wrong | right |
| 22 | 13-1b2r2cl | In a right-angled triangle, an angle is 35° and the adjacent side is 8 | 5.60 | `5.60 degrees` | wrong | right |
| 23 | 13-1b7ec7x | In a right triangle, angle 45°, adjacent=7 cm. Find the hypotenuse (co | 9.90 | `9.9 degrees` | wrong | right |
| 24 | 13-1b7ec7x | In a right triangle, angle 45°, adjacent=7 cm. Find the hypotenuse (co | 9.90 | `9.90 degrees` | wrong | right |
| 25 | 13-1bf09zn | A straight road rises at 5° to the horizontal. How much does it rise o | 52 | `52 degrees` | wrong | right |
| 26 | 13-1dos736 | Find cos 60° as an exact value. | 1/2 | `0.5 degrees` | wrong | right |
| 27 | 14-0f2fx8s | A rectangle has perimeter 44 cm. Length is 4 cm more than width. Find  | length 13 cm, width 9 cm | `13·9` | wrong | right |
| 28 | 14-0f2fx8s | A rectangle has perimeter 44 cm. Length is 4 cm more than width. Find  | length 13 cm, width 9 cm | `9·13` | wrong | right |
| 29 | 16-04f3ume | Find the curved surface area of a cylinder with radius 4 cm and height | 80π | `80*π` | wrong | right |
| 30 | 16-04f3ume | Find the curved surface area of a cylinder with radius 4 cm and height | 80π | `80×π` | wrong | right |
| 31 | 16-04f3ume | Find the curved surface area of a cylinder with radius 4 cm and height | 80π | `π80` | wrong | right |
| 32 | 16-04f3ume | Find the curved surface area of a cylinder with radius 4 cm and height | 80π | `π×80` | wrong | right |
| 33 | 16-07go9cr | A cone has radius 6 cm and slant height 10 cm. Find its total surface  | 96π | `96*π` | wrong | right |
| 34 | 16-07go9cr | A cone has radius 6 cm and slant height 10 cm. Find its total surface  | 96π | `96×π` | wrong | right |
| 35 | 16-07go9cr | A cone has radius 6 cm and slant height 10 cm. Find its total surface  | 96π | `π96` | wrong | right |
| 36 | 16-07go9cr | A cone has radius 6 cm and slant height 10 cm. Find its total surface  | 96π | `π×96` | wrong | right |
| 37 | 16-0fzydhh | Volume of a cone radius 3, height 4 cm (in terms of π). | 12π | `12*π` | wrong | right |
| 38 | 16-0fzydhh | Volume of a cone radius 3, height 4 cm (in terms of π). | 12π | `12×π` | wrong | right |
| 39 | 16-0fzydhh | Volume of a cone radius 3, height 4 cm (in terms of π). | 12π | `π12` | wrong | right |
| 40 | 16-0fzydhh | Volume of a cone radius 3, height 4 cm (in terms of π). | 12π | `π×12` | wrong | right |
| 41 | 16-0rqgrjg | A sphere has volume 36π cm³. Find its surface area in terms of π. | 36π | `36*π` | wrong | right |
| 42 | 16-0rqgrjg | A sphere has volume 36π cm³. Find its surface area in terms of π. | 36π | `36×π` | wrong | right |
| 43 | 16-0rqgrjg | A sphere has volume 36π cm³. Find its surface area in terms of π. | 36π | `π36` | wrong | right |
| 44 | 16-0rqgrjg | A sphere has volume 36π cm³. Find its surface area in terms of π. | 36π | `π×36` | wrong | right |
| 45 | 16-0tl66w6 | Find the area of a circle with radius 5 cm (in terms of π). | 25π | `25*π` | wrong | right |
| 46 | 16-0tl66w6 | Find the area of a circle with radius 5 cm (in terms of π). | 25π | `25×π` | wrong | right |
| 47 | 16-0tl66w6 | Find the area of a circle with radius 5 cm (in terms of π). | 25π | `π25` | wrong | right |
| 48 | 16-0tl66w6 | Find the area of a circle with radius 5 cm (in terms of π). | 25π | `π×25` | wrong | right |
| 49 | 16-10q75v1 | Find the volume of a sphere with radius 6 cm (in terms of π). | 288π | `288*π` | wrong | right |
| 50 | 16-10q75v1 | Find the volume of a sphere with radius 6 cm (in terms of π). | 288π | `288×π` | wrong | right |
| 51 | 16-10q75v1 | Find the volume of a sphere with radius 6 cm (in terms of π). | 288π | `π288` | wrong | right |
| 52 | 16-10q75v1 | Find the volume of a sphere with radius 6 cm (in terms of π). | 288π | `π×288` | wrong | right |
| 53 | 16-1i6e1h4 | Volume of a cylinder radius 5, height 8 cm (in terms of π). | 200π | `200*π` | wrong | right |
| 54 | 16-1i6e1h4 | Volume of a cylinder radius 5, height 8 cm (in terms of π). | 200π | `200×π` | wrong | right |
| 55 | 16-1i6e1h4 | Volume of a cylinder radius 5, height 8 cm (in terms of π). | 200π | `π200` | wrong | right |
| 56 | 16-1i6e1h4 | Volume of a cylinder radius 5, height 8 cm (in terms of π). | 200π | `π×200` | wrong | right |
| 57 | 16-1y0lpol | A hemisphere of radius 6 cm sits on top of a cylinder of radius 6 cm a | 504π | `504*π` | wrong | right |
| 58 | 16-1y0lpol | A hemisphere of radius 6 cm sits on top of a cylinder of radius 6 cm a | 504π | `504×π` | wrong | right |
| 59 | 16-1y0lpol | A hemisphere of radius 6 cm sits on top of a cylinder of radius 6 cm a | 504π | `π504` | wrong | right |
| 60 | 16-1y0lpol | A hemisphere of radius 6 cm sits on top of a cylinder of radius 6 cm a | 504π | `π×504` | wrong | right |
| 61 | 4-18miukz | Factorise 8m²n + 12mn². | 4mn(2m+3n) | `4nm(2m+3n)` | wrong | right |
| 62 | 4-18miukz | Factorise 8m²n + 12mn². | 4mn(2m+3n) | `4nm(3n+2m)` | wrong | right |
| 63 | 6-04e50q0 | Make v the subject of KE = ½mv². | v=√(2KE/m) | `v=√(2EK/m)` | wrong | right |
| 64 | 6-04e50q0 | Make v the subject of KE = ½mv². | v=√(2KE/m) | `√(2EK/m)` | wrong | right |
| 65 | 6-0r31b47 | Using V = ⅓πr²h, find V when r = 3 and h = 7 (in terms of π). | 21π | `21*π` | wrong | right |
| 66 | 6-0r31b47 | Using V = ⅓πr²h, find V when r = 3 and h = 7 (in terms of π). | 21π | `21×π` | wrong | right |
| 67 | 6-0r31b47 | Using V = ⅓πr²h, find V when r = 3 and h = 7 (in terms of π). | 21π | `π21` | wrong | right |
| 68 | 6-0r31b47 | Using V = ⅓πr²h, find V when r = 3 and h = 7 (in terms of π). | 21π | `π×21` | wrong | right |
| 69 | 6-0uc5d99 | Make h the subject of V = lwh. | h=V/(lw) | `V/(wl)` | wrong | right |
| 70 | 6-0uc5d99 | Make h the subject of V = lwh. | h=V/(lw) | `V/wl` | wrong | right |
| 71 | 6-0uc5d99 | Make h the subject of V = lwh. | h=V/(lw) | `h=V/(wl)` | wrong | right |
| 72 | 6-0x3ibhn | Make r the subject of I = Prt. | r=I/(Pt) | `I/(tP)` | wrong | right |
| 73 | 6-0x3ibhn | Make r the subject of I = Prt. | r=I/(Pt) | `I/tP` | wrong | right |
| 74 | 6-0x3ibhn | Make r the subject of I = Prt. | r=I/(Pt) | `r=I/(tP)` | wrong | right |
| 75 | 6-0xjrcta | Make P the subject of A = P(1 + rt). | P=A/(1+rt) | `A/(1+tr)` | wrong | right |
| 76 | 6-0xjrcta | Make P the subject of A = P(1 + rt). | P=A/(1+rt) | `P=A/(1+tr)` | wrong | right |
| 77 | 6-1oollw5 | Make L the subject of T = 2π√(L/g). | L=gT²/(4π²) | `L=T²g/(4π²)` | wrong | right |
| 78 | 6-1oollw5 | Make L the subject of T = 2π√(L/g). | L=gT²/(4π²) | `T²g/4π²` | wrong | right |
| 79 | 7-09ovyyz | In a parallelogram, two adjacent angles are (3x + 10)° and (2x − 5)°.  | 35 | `35 degrees` | wrong | right |
| 80 | 7-0fqi2b7 | In a parallelogram, one angle is 125°. Find an adjacent angle. | 55° | `55 degrees` | wrong | right |
| 81 | 7-0w6f6d9 | A parallelogram has one angle of 70°. What are the other three angles? | 110°, 70°, 110° | `110,70,110 degrees` | wrong | right |
| 82 | 7-1b9o0j4 | In parallelogram PQRS, ∠P = 3x° and ∠Q = (x + 20)°. Find x. | 40 | `40 degrees` | wrong | right |
| 83 | 7-1cp8zy3 | Two angles are supplementary and one is 38° larger than the other: cal | 71 | `71 degrees` | wrong | right |
| 84 | 7-1wxlu89 | ABCD is a rhombus with ∠DAB = 60°. Find all four angles. | 60°, 120°, 60°, 120° | `60,120,60,120 degrees` | wrong | right |
| 85 | 8-0evdha1 | Simplify (4x³y)². | 16x⁶y² | `16y^2x^6` | wrong | right |
| 86 | 8-0evdha1 | Simplify (4x³y)². | 16x⁶y² | `16y²x⁶` | wrong | right |
| 87 | 8-1786tzf | Simplify (2a³b)⁴ ÷ (4a⁵b²). | 4a⁷b² | `4b^2a^7` | wrong | right |
| 88 | 8-1786tzf | Simplify (2a³b)⁴ ÷ (4a⁵b²). | 4a⁷b² | `4b²a⁷` | wrong | right |
| 89 | 8-1dkva16 | Simplify 6x⁵y² ÷ 2x²y. | 3x³y | `3yx^3` | wrong | right |
| 90 | 8-1dkva16 | Simplify 6x⁵y² ÷ 2x²y. | 3x³y | `3yx³` | wrong | right |
| 91 | 8-1xmwqxe | Simplify (3a²b³)². | 9a⁴b⁶ | `9b^6a^4` | wrong | right |
| 92 | 8-1xmwqxe | Simplify (3a²b³)². | 9a⁴b⁶ | `9b⁶a⁴` | wrong | right |
| 93 | 9-1rnrxed | △ABC ~ △PQR, ∠A=50°, ∠B=70°. Find ∠R. | 60° | `60 degrees` | wrong | right |
| 94 | T13-0011z0o | A rope runs from the top of a vertical pole to a peg 9 m from its foot | 18 | `18 degrees` | wrong | right |
| 95 | T13-01lvov3 | A right-angled triangle has an angle of 28°. The side adjacent to it i | 8.0 | `8.0 degrees` | wrong | right |
| 96 | T13-01yuwm1 | From a point 40 m from the base of a building, the angle of elevation  | 51 | `51 degrees` | wrong | right |
| 97 | T13-06xm69z | A plane climbs at a constant angle of 15° to the ground. How far has i | 1932 | `1932 degrees` | wrong | right |
| 98 | T13-0833j37 | Find the acute angle θ, to the nearest degree, if tan θ = 0.75. | 37 | `37 degrees` | wrong | right |
| 99 | T13-0bx23sx | A straight road climbs 7 m for every 10 m measured horizontally. Find  | 35 | `35 degrees` | wrong | right |
| 100 | T13-0wypzci | From point A, the angle of elevation of the top of a tower is 30°. Fro | 27.3 | `27.3 degrees` | wrong | right |
| 101 | T13-1h3rgja | A lighthouse keeper looks down at a yacht at an angle of depression of | 180 | `180 degrees` | wrong | right |
| 102 | T13-1tjmugr | A straight ramp 5 m long makes an angle of 12° with the level ground.  | 1.04 | `1.04 degrees` | wrong | right |
| 103 | T19-0a4rlxx | The temperatures on seven days were 4, −2, 7, −5, 0, 3 and 6 °C. Find  | 12 | `12 degrees` | wrong | right |
| 104 | T4-1idh76m | Factorise 8p²q − 12pq. | 4pq(2p−3) | `4qp(2p−3)` | wrong | right |
| 105 | T6-15l8o66 | The formula F = 9C/5 + 32 converts degrees Celsius to degrees Fahrenhe | 40 | `40 degrees` | wrong | right |
| 106 | T7-0gv4mek | ABCD is an isosceles trapezium with AB ∥ DC and AD = BC. ∠DAB = 2x° an | 100 | `100 degrees` | wrong | right |
| 107 | T7-0xs50ct | In a parallelogram, one angle is 64°. Find the size of an angle next t | 116 | `116 degrees` | wrong | right |
| 108 | T7-10j2iye | In parallelogram ABCD, ∠A = (4x − 5)° and ∠C = (2x + 35)°. Find x. | 20 | `20 degrees` | wrong | right |
| 109 | T7-18xaa3g | A kite has one pair of equal angles of 110° each. One of its other ang | 60 | `60 degrees` | wrong | right |
| 110 | T8-1x6cp44 | Simplify (a⁵b²)³ ÷ (a¹⁰b⁴). | a⁵b² | `b^2a^5` | wrong | right |
| 111 | T8-1x6cp44 | Simplify (a⁵b²)³ ÷ (a¹⁰b⁴). | a⁵b² | `b²a⁵` | wrong | right |
