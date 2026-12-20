// TEST-ONLY fixture Extension unit (PR "y10-shell"): never referenced by index.html. tests/y10-extension.test.js adds this unit
// (ext: true) to the Year 10 course to test the Extension switch, because Year 10 has no Extension unit yet.
// Answers checked with sympy: 2+3=5, 7*6=42, 15-9=6.
registerExtensionFixture({
  id: 99, num: 'Unit 99', title: 'Extension: Fixture stretch', ext: true,
  concepts: [{ icon: '🧪', title: 'Fixture card', summary: 'Test only.', detail: '<p>Test only.</p><div class="worked">2 + 3:\n= 5</div><div class="tip">Nothing to avoid.</div>' }],
  questionPool: [
    { s: 'A', q: 'Fixture extension: work out 2 + 3.', a: '5', alts: [], h: '2 + 3 = 5' },
    { s: 'A', q: 'Fixture extension: work out 7 × 6.', a: '42', alts: [], h: '7 × 6 = 42' },
    { s: 'B', q: 'Fixture extension: work out 15 − 9.', a: '6', alts: [], h: '15 − 9 = 6' }]
});
