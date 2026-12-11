// TEST-ONLY fixture course "fxf" (Phase 2b-1, docs/figures-2b.md): two or more questions for each new figure type, a simple
// one and the busiest allowed case. Never referenced by index.html; the tests add a COURSES entry for it. Every answer
// is worked out again from the figure's data by tests/figures-2b.test.js (FIXTURE_ANSWERS there).
registerCourseContent({
  id: 'fxf',
  pick: { L1: 30 },
  levelNames: { L1: 'Level 1 — Fixture figures' },
  units: [
    { id: 1, num: 'Unit 1', title: 'Fixture data and graph figures', strand: 'Test only', questionPool: [
      // a. dot plots
      { s: 'L1', q: 'Fixture: the dot plot shows how many pets each student in a group has. How many students have 2 or more pets?', a: '7',
        h: 'Count the dots above 2, 3, 4 and 5: 4 + 2 + 0 + 1.',
        fig: { t: 'dotplot', need: 'R', from: 0, to: 5, step: 1, counts: { 0: 1, 1: 3, 2: 4, 3: 2, 5: 1 }, title: 'Number of pets' } },
      { s: 'L1', q: 'Fixture: the dot plot shows waiting times at a clinic. How many people waited more than 15 minutes?', a: '7',
        h: 'Count the dots above 16, 20, 22 and 24.',
        fig: { t: 'dotplot', need: 'R', from: 0, to: 24, step: 2, counts: { 4: 1, 6: 2, 8: 5, 10: 8, 12: 6, 14: 4, 16: 3, 20: 2, 22: 1, 24: 1 }, title: 'Waiting time (minutes)' } },
      // b. column graphs
      { s: 'L1', q: 'Fixture: the column graph shows how many students used the library each day. How many students used it over the four days?', a: '40',
        h: 'Read each bar and add: 12 + 8 + 14 + 6.',
        fig: { t: 'column', need: 'R', cats: ['Mon', 'Tue', 'Wed', 'Thu'], vals: [12, 8, 14, 6], step: 2, x: 'Day', y: 'Number of students' } },
      { s: 'L1', q: 'Fixture: the column graph shows the favourite colours of a class. How many students were surveyed?', a: '44',
        h: 'Add the six bars.',
        fig: { t: 'column', need: 'R', cats: ['Red', 'Blue', 'Green', 'White', 'Black', 'Pink'], vals: [6, 9, 4, 10, 7, 8], step: 1, max: 10, x: 'Colour', y: 'Number of students', show: true } },
      // c. picture graphs
      { s: 'L1', q: 'Fixture: the picture graph shows the colours of cars in a car park. How many cars are blue?', a: '14',
        h: 'Each circle stands for 4 cars, so 3 and a half circles stand for 14.',
        fig: { t: 'picture', need: 'R', cats: ['Red', 'Blue', 'Green'], vals: [8, 14, 6], per: 4, unit: 'cars' } },
      { s: 'L1', q: 'Fixture: the picture graph shows how many books a library lent each day. How many more books were lent on Tuesday than on Thursday?', a: '65',
        h: 'Tuesday: 9 circles = 90. Thursday: 2 and a half circles = 25.',
        fig: { t: 'picture', need: 'R', cats: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'], vals: [45, 90, 60, 25, 80, 35], per: 10, unit: 'books' } },
      // d. sector graphs
      { s: 'L1', q: 'Fixture: 36 students were asked how they travel to school: 9 walk, 12 take the bus, 10 come by car and 5 ride a bike. What angle does the Car sector make at the centre, in degrees?', a: '100',
        h: 'The Car sector is 10/36 of 360°.',
        fig: { t: 'sector', need: 'R', cats: ['Walk', 'Bus', 'Car', 'Bike'], vals: [9, 12, 10, 5] } },
      { s: 'L1', q: 'Fixture: the sector graph shows the favourite kinds of music of 400 people. How many people chose Pop?', a: '100',
        h: 'Pop is 25% of 400.',
        fig: { t: 'sector', need: 'R', cats: ['Rock', 'Pop', 'Jazz', 'Rap', 'Folk', 'Other'], vals: [30, 25, 15, 12, 10, 8], pct: true } },
      // e. line graphs
      { s: 'L1', q: 'Fixture: the distance–time graph shows a car trip. What was the average speed for the whole trip, in km/h?', a: '60',
        h: '300 km in 5 hours.',
        fig: { t: 'line', need: 'R', x: { from: 0, to: 6, step: 1, title: 'Time (h)' }, y: { from: 0, to: 300, step: 50, title: 'Distance (km)' },
               series: [{ pts: [[0, 0], [2, 150], [3, 150], [5, 300]], l: 'Car' }] } },
      { s: 'L1', q: 'Fixture: the graph shows how far Ali and Ben walked over 12 hours. What is the total distance they walked together, in km?', a: '190',
        h: 'Read the end of each line: Ali 100 km, Ben 90 km.',
        fig: { t: 'line', need: 'R', x: { from: 0, to: 12, step: 1, title: 'Time (h)' }, y: { from: 0, to: 100, step: 10, title: 'Distance (km)' },
               series: [{ pts: [[0, 0], [2, 20], [4, 40], [5, 40], [8, 70], [10, 90], [12, 100]], l: 'Ali' },
                        { pts: [[0, 0], [3, 30], [6, 60], [9, 60], [12, 90]], l: 'Ben' }] } },
      // f. tree diagrams
      { s: 'L1', q: 'Fixture: a fair coin is tossed twice. Use the tree diagram to find the probability of two heads.', a: '1/4',
        h: 'Multiply along the H, H path: 1/2 × 1/2.',
        fig: { t: 'tree', need: 'R', ends: true, br: [
          { o: 'H', l: '1/2', br: [{ o: 'H', l: '1/2' }, { o: 'T', l: '1/2' }] },
          { o: 'T', l: '1/2', br: [{ o: 'H', l: '1/2' }, { o: 'T', l: '?' }] }] } },
      { s: 'L1', q: 'Fixture: a counter is taken from a bag and put back, three times. Use the tree diagram to find the probability of exactly one red (R).', a: '36/125',
        h: 'Three paths have one R: each is 3/5 × 2/5 × 2/5.',
        fig: { t: 'tree', need: 'R', ends: true, br: ['R', 'B'].map(a => ({ o: a, l: a === 'R' ? '3/5' : '2/5', br: ['R', 'B'].map(b => ({ o: b, l: b === 'R' ? '3/5' : '2/5',
          br: ['R', 'B'].map(c => ({ o: c, l: c === 'R' ? '3/5' : '2/5' })) })) })) } },
      { s: 'L1', q: 'Fixture: a spinner is spun twice. Use the tree diagram to find the probability of the same colour both times.', a: '7/18',
        h: 'The first "?" is 1 − 1/2 − 1/3 = 1/6. Add R, R and G, G and B, B: 1/4 + 1/9 + 1/36.',
        fig: { t: 'tree', need: 'R', ends: true, br: [['R', '1/2'], ['G', '1/3'], ['B', '?']].map(([a, p]) => ({ o: a, l: p,
          br: [['R', '1/2'], ['G', '1/3'], ['B', '1/6']].map(([b, p2]) => ({ o: b, l: p2 })) })) } },
      // g. two-way tables
      { s: 'L1', q: 'Fixture: the two-way table shows how students answered a survey. How many girls answered No?', a: '16',
        h: 'The Girls row adds to 25: 25 − 9.',
        fig: { t: 'twoway', need: 'R', rows: ['Boys', 'Girls', 'Total'], cols: ['Yes', 'No', 'Total'], cells: [[12, 8, 20], [9, '?', 25], [21, '?', 45]] } },
      { s: 'L1', q: 'Fixture: the two-way table shows how students travel to school. What fraction of the Year 8 students take the bus? Give it in simplest form.', a: '7/16', simplest: true,
        h: 'The Year 8 row adds to 80, so the bus cell is 80 − 25 − 20 = 35; 35/80 = 7/16.',
        fig: { t: 'twoway', need: 'R', rows: ['Year 7', 'Year 8', 'Year 9', 'Total'], cols: ['Walk', 'Bus', 'Car', 'Total'],
               cells: [[20, 35, 15, 70], [25, '?', 20, 80], ['?', 30, 25, 85], [75, 100, 60, 235]] } },
      // h. Venn diagrams
      { s: 'L1', q: 'Fixture: 20 students were asked which sports they play. How many play exactly one of the two sports?', a: '13',
        h: 'Soccer only plus Tennis only: 8 + 5.',
        fig: { t: 'venn', need: 'R', sets: ['Soccer', 'Tennis'], n: { a: 8, b: 5, ab: 4, out: 3 }, total: 20 } },
      { s: 'L1', q: 'Fixture: 30 students were asked which groups they are in. How many are in none of the three groups?', a: '6',
        h: 'The circles hold 5 + 4 + 7 + 2 + 3 + 1 + 2 = 24 students; 30 − 24.',
        fig: { t: 'venn', need: 'R', sets: ['Art', 'Band', 'Choir'], n: { a: 5, b: 4, c: 7, ab: 2, ac: 3, bc: 1, abc: 2, out: '?' }, total: 30 } },
      { s: 'L1', q: 'Fixture: the Venn diagram shows probabilities. Find P(A ∪ B), the shaded region.', a: '0.6',
        h: 'Add the three regions inside the circles: 0.3 + 0.2 + 0.1.',
        fig: { t: 'venn', need: 'R', sets: ['A', 'B'], n: { a: '0.3', b: '0.1', ab: '0.2', out: '?' }, total: 1, shade: 'A∪B' } },
      { s: 'L1', q: 'Fixture: which set does the shaded region show?', mc: ['A', 'B', 'A ∩ B', 'A ∪ B', 'A′'], a: 'E',
        h: 'Everything outside circle A is shaded.',
        fig: { t: 'venn', need: 'R', sets: ['A', 'B'], shade: 'A′' } }] }
  ]
});
