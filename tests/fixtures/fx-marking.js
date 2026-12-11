// TEST-ONLY fixture course "fxm" (Phase 2a, docs/marking-2a.md): one question of each new answer type. Never referenced
// by index.html; tests/marking_2a_ui.py adds a COURSES entry for it. Answers checked: 29 is the only prime of 21, 27,
// 29, 33, 39; 6:50 pm + 1 h 45 min = 8:35 pm; 18/24 = 3/4; 3/4 + 3/4 = 3/2 = 1 1/2.
registerCourseContent({
  id: 'fxm',
  pick: { L1: 5 },
  levelNames: { L1: 'Level 1 — Fixture answer types' },
  units: [
    { id: 1, num: 'Unit 1', title: 'Fixture answer types', strand: 'Test only', questionPool: [
      { s: 'L1', q: 'Fixture: which of these numbers is prime?', mc: ['21', '27', '29', '33', '39'], a: 'C', h: 'A prime number has exactly two factors: 1 and itself.' },
      { s: 'L1', q: 'Fixture: is "favourite colour" categorical or numerical data?', kind: 'word', a: 'categorical', accept: ['categorical', 'category'], h: 'Colours are categories, not numbers.' },
      { s: 'L1', q: 'Fixture: a film starts at 6:50 pm and runs for 1 h 45 min. When does it end?', kind: 'time', a: '8:35 pm', h: '6:50 pm + 1 h = 7:50 pm; + 45 min = 8:35 pm.' },
      { s: 'L1', q: 'Fixture: simplify 18/24.', simplest: true, a: '3/4', h: 'Divide the top and bottom by 6.' },
      { s: 'L1', q: 'Fixture: work out 3/4 + 3/4. Give the answer as a mixed number.', mixed: true, a: '1 1/2', h: '3/4 + 3/4 = 6/4 = 3/2.' }] }
  ]
});
