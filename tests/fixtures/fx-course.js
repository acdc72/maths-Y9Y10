// TEST-ONLY fixture course "fx" (docs/courses-design.md 2.9): never referenced by index.html. The tests add a COURSES
// entry for it (file: tests/fixtures/fx-course.js) to check the picker, switching, per-course saves and the Parent view.
// Answers checked with sympy: 2+3=5, 7*6=42, 15-9=6, (4+5)*2=18, 3**3=27, 81/9=9.
registerCourseContent({
  id: 'fx',
  pick: { L1: 2, L2: 1 },
  levelNames: { L1: 'Level 1 — Fixture basics', L2: 'Level 2 — Fixture steps' },
  units: [
    { id: 1, num: 'Unit 1', title: 'Fixture sums', strand: 'Test only', questionPool: [
      { s: 'L1', q: 'Fixture: work out 2 + 3.', a: '5' },
      { s: 'L1', q: 'Fixture: work out 7 × 6.', a: '42' },
      { s: 'L2', q: 'Fixture: work out 15 − 9.', a: '6' }] },
    { id: 2, num: 'Unit 2', title: 'Fixture brackets', strand: 'Test only', questionPool: [
      { s: 'L1', q: 'Fixture: work out (4 + 5) × 2.', a: '18' },
      { s: 'L1', q: 'Fixture: work out 3³.', a: '27' },
      { s: 'L2', q: 'Fixture: work out 81 ÷ 9.', a: '9' }] }
  ]
});
