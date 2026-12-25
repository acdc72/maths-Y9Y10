"""Browser checks for the Year 10 course (PR "y10-shell", PR "y10-quadratics", PR "y10-measure-trig") on 320 px, iPhone, iPad and laptop, light and dark: the picker
shows Year 10 after Year 9; its home page (9 units while Extension is off: 1-8 and 12, no unit 108; no ability test or mock test card); a question answered right and
one wrong in Unit 1; each practice page and every Summary card (expanded) fits the screen (no sideways scroll, no number or surd split
over two lines); Unit 5 and Unit 7 open, a surd answer typed as "-3+2√3 or -3-2√3" is right, an inequality typed as "x<4 and x>-7" is right
and "x>-7 or x<4" is wrong, and question 43 shows its graph (the Year 9 grid figure) inside its card; Units 6, 8 and 12 open ("112π", "92.1°" and "121° or 59°" are right), questions 1, 87 and 97 show their solid figures inside the card;
the Me page has the Extension section (Off by default; the Extension unit 108 is hidden); turned On, unit 108 ("Unit 8 Ext · Extension") is the last
card, its multiple-choice questions work (a right letter right, a wrong one wrong, no answer box) and fit the screen; turned Off while it is open, back
to Home. Since PR 7b ("y10-extensions") there are 4 Extension units (108, 113, 117 and 120): turned On the page has NU + 4 cards (a page before PR 7b has NU + 1 and still passes), unit 108 at index NU and
then 113, 117 and 120; the Summary cards of the 3 new units fit, the 14 circle figures are inside their cards, typed answers (56 right and 34 wrong, a fully factorised cubic, exact solutions, a pair a and b,
an inverse function, a domain) and multiple-choice letters are marked, the longest questions fit, and turned Off again all 4 units are hidden. A page from before PR 3 (6 units, no Extension unit) still gets the older checks, with the TEST-ONLY fixture unit
(tests/fixtures/y10-ext-unit.js, added by this test, never by index.html).
Usage: python y10_ui.py [url] [screenshots_dir]"""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
FIXTURE = open(os.path.join(HERE, 'fixtures', 'y10-ext-unit.js'), encoding='utf-8').read()
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

STATE = """()=>({h1:document.getElementById('homeTitle')?.textContent,title:document.title,logo:document.querySelector('.nav-logo').innerText.trim(),
  chips:[...document.querySelectorAll('#coursePick [data-course]')].map(b=>({id:b.dataset.course,on:b.getAttribute('aria-pressed'),r:b.getBoundingClientRect().right})),
  cards:[...document.querySelectorAll('#chapterGrid .chapter-card')].map(c=>c.innerText.replace(/\\s+/g,' ').trim()),
  ability:document.getElementById('abilitySlot').innerHTML.trim().length,abparts:document.querySelectorAll('#abilitySlot .ab-part').length,mock:(document.getElementById('mockSlot')||{innerHTML:''}).innerHTML.trim().length,mockparts:document.querySelectorAll('#mockSlot .ab-part').length,
  label:document.getElementById('progressLabel').textContent,scroll:document.documentElement.scrollWidth>window.innerWidth})"""
# a number, a dollar amount or a surd split over two lines (the text of #tabPractice and #tabSummary, found with a Range per match)
SPLIT = """()=>{const out=[];const re=/√\\s*\\d+|\\$?\\d[\\d.,]*\\d%?|\\d/g;
  for(const root of document.querySelectorAll('#tabPractice .q-text, #tabPractice .q-hint, #tabSummary .concept-body, #tabSummary .concept-header')){
    if(!root.offsetParent)continue;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
    while(n=w.nextNode()){let m;re.lastIndex=0;while(m=re.exec(n.nodeValue)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);
      const tops=new Set([...r.getClientRects()].map(x=>Math.round(x.top)));if(tops.size>1)out.push(m[0]);}}}
  return out;}"""
WIDE = """()=>[...document.querySelectorAll('#tabPractice .q-card, #tabSummary .concept-card')].filter(c=>c.offsetParent&&(c.scrollWidth>c.clientWidth+1||c.getBoundingClientRect().right>window.innerWidth+1)).length"""
# y10-summary-cards: every figure, label, step box and video link of the open cards is inside its card; with "Show diagrams" off no figure and no caption is visible but the step boxes and video links are
SC_STATE = """()=>{const bad=[],out={figs:0,steps:0,vids:0,vidMin:1e9,figVis:0,capVis:0,stepVis:0,vidVis:0};
  document.querySelectorAll('#tabSummary .concept-card').forEach(c=>{const cb=c.getBoundingClientRect(),inside=(e,w)=>{const r=e.getBoundingClientRect();if(r.width===0&&r.height===0)return;if(r.left<cb.left-1||r.right>cb.right+1)bad.push(w+' '+Math.round(r.left)+'-'+Math.round(r.right)+' in '+Math.round(cb.left)+'-'+Math.round(cb.right));};
    const body=c.querySelector('.concept-body');if(!body)return;
    body.querySelectorAll('figure').forEach(f=>{out.figs++;if(f.offsetParent)out.figVis++;if(f.offsetParent){inside(f,'figure');f.querySelectorAll('svg text,svg circle,svg line,svg path,svg polygon').forEach(e=>inside(e,'figure mark'));}});
    body.querySelectorAll('.figcap').forEach(f=>{if(f.offsetParent){out.capVis++;inside(f,'caption');}});
    body.querySelectorAll('.stepbox').forEach(f=>{out.steps++;if(f.offsetParent){out.stepVis++;inside(f,'step box');f.querySelectorAll('li,.sm').forEach(e=>inside(e,'step line'));}});
    body.querySelectorAll('a.vid').forEach(f=>{out.vids++;if(f.offsetParent){out.vidVis++;out.vidMin=Math.min(out.vidMin,f.getBoundingClientRect().height);inside(f,'video link');}});});
  out.bad=bad.slice(0,4);out.scroll=document.documentElement.scrollWidth>window.innerWidth;return out;}"""
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
EXT = "(text)=>{let u=null;new Function('registerExtensionFixture',text)(x=>{u=x;});const c=courseById('y10');u.questionPool.forEach(q=>{q.ch=u.id;q.id='y10-'+hashId('y10|'+q.q);});c.units.push(u);delete c.qbyid;useCourse(c);renderHome();}"

def answer(pg, i, text):
    pg.fill(f'#qi_{i}', text); pg.press(f'#qi_{i}', 'Enter'); pg.wait_for_timeout(60)
    return pg.evaluate(f"document.getElementById('qc_{i}').className")

with sync_playwright() as p:
    b = p.chromium.launch()
    has = None
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'; shot = dev == 'phone320'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
            if has is None:
                has = pg.evaluate("typeof COURSES!=='undefined'&&!!(COURSES.find(c=>c.id==='y10')||{}).ready")
                if not has:  # --live before the merge: main has no Year 10
                    ok(True, 'this page does not offer the y10 course yet (main before y10-shell): nothing to check'); ctx.close(); break
            # the picker: Year 10 after Year 9
            s = pg.evaluate(STATE); ids = [c['id'] for c in s['chips']]
            ok(ids == ['s2', 's3', 's4', 'y9', 'y10'] and s['chips'][3]['on'] == 'true' and all(c['r'] <= w for c in s['chips']) and not s['scroll'],
               f'{tag}: the picker shows Year 10 after Year 9 ({",".join(ids)}), on screen, no sideways scroll')
            if shot: pg.locator('#homeView .home-header').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-picker.png'))
            pg.click('#coursePick [data-course="y10"]'); pg.wait_for_function("ACTIVE.id==='y10'", timeout=8000); pg.wait_for_timeout(250); s = pg.evaluate(STATE)
            NU = len(s['cards']); six = NU >= 6; nine = NU >= 9; eleven = NU in (11, 14, 15, 18); fourteen = NU in (14, 15, 18); fifteen = NU in (15, 18); eighteen = NU == 18   # a page from before PR 2 has 4 units, before PR 3 six, before PR 4 nine (the PR 1-3 checks run on those); PR 4 has 11, PR 5 has 14, PR 6 has 15 and PR 7a has 18 (unit 108 hidden)
            I12 = 10 if fourteen else 9 if eleven else 8   # the index of Unit 12 (Further trigonometry)
            I14 = 11 if fourteen else 10   # the index of Unit 14 (PR 4 pages)
            ok(s['h1'] == 'Year 10 Maths' and s['title'] == 'Year 10 Maths' and s['logo'] == '📐 Year 10' and NU in (4, 6, 9, 11, 14, 15, 18) and s['label'] == f'0 / {NU} units complete' and ((s['ability'] == 0 and s['abparts'] == 0) or s['abparts'] == 5) and ((s['mock'] == 0 and s['mockparts'] == 0) or s['mockparts'] == 6)
               and [c['on'] for c in s['chips']] == ['false', 'false', 'false', 'false', 'true'] and not s['scroll'],
               f'{tag}: Year 10 home: title, {NU} units, "0 / {NU} units complete", the ability test card with 5 part buttons (none on a page before PR 8a), the mock test card with 6 paper buttons (none on a page before PR 8b), no sideways scroll')
            ok(all('undefined' not in c and 'extension' not in c.lower() for c in s['cards']) and s['cards'][0].lower().startswith('unit 1 consumer arithmetic') and s['cards'][3].lower().startswith('unit 4 lines and linear equations')
               and (not six or nine or (s['cards'][4].lower().startswith('unit 5 quadratic equations') and s['cards'][5].lower().startswith('unit 7 the parabola') and not any(c.lower().startswith('unit 6') for c in s['cards'])))
               and (not nine or ([c.lower().split(' ')[1] for c in s['cards']] == (['1', '2', '3', '4', '5', '6', '7', '8', '9', '11', '12', '14', '15', '16', '17', '18', '19', '20'] if eighteen else ['1', '2', '3', '4', '5', '6', '7', '8', '9', '11', '12', '14', '15', '16', '18'] if fifteen else ['1', '2', '3', '4', '5', '6', '7', '8', '9', '11', '12', '14', '15', '16'] if fourteen else ['1', '2', '3', '4', '5', '6', '7', '8', '9', '12', '14'] if eleven else ['1', '2', '3', '4', '5', '6', '7', '8', '12']) and s['cards'][5].lower().startswith('unit 6 surface area and volume') and s['cards'][7].lower().startswith('unit 8 review of congruence and similarity')
                                 and s['cards'][I12].lower().startswith('unit 12 further trigonometry')
                                 and (not eleven or (s['cards'][8].lower().startswith('unit 9 indices, exponentials and logarithms 1') and s['cards'][I14].lower().startswith('unit 14 indices, exponentials and logarithms 2')
                                                    and (not fourteen or (s['cards'][9].lower().startswith('unit 11 circles, hyperbolas and simultaneous equations') and s['cards'][12].lower().startswith('unit 15 probability') and s['cards'][13].lower().startswith('unit 16 direct and inverse proportion'))))))),
               f'{tag}: the {NU} unit cards ({"; ".join(s["cards"])})')
            if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-home.png'), full_page=True)
            # Unit 1: one question right, one wrong
            pg.evaluate('openChapter(CHAPTERS[0]);switchTab("practice")'); pg.wait_for_timeout(200)
            n = pg.evaluate("document.querySelectorAll('#tabPractice .q-card').length"); txt = pg.inner_text('#tabPractice')
            ok(n == 15 and 'Q1 · Section A' in txt and 'Section D' in txt and 'Level' not in txt.split('Section')[0], f'{tag}: Unit 1 practice: 15 questions, Section A to D labels')
            right = pg.evaluate("currentQuestions[0].a"); c1 = answer(pg, 0, right); c2 = answer(pg, 1, 'zzz')
            ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 1: "{right}" is marked right, "zzz" is marked wrong ({c1} / {c2})')
            # every unit: practice page and cards fit, nothing split
            for u in range(NU):
                nc = 4 if pg.evaluate('CHAPTERS[%d].id' % u) in (5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20) else 3   # cards: 3 in units 1-4, 8 and 108, 4 in units 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19 and 20
                pg.evaluate(f'openChapter(CHAPTERS[{u}]);switchTab("summary")'); pg.wait_for_timeout(120)
                pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").forEach((c,i)=>{if(!c.classList.contains("open"))toggleConcept(i)})'); pg.wait_for_timeout(120)
                wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                k = pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").length')
                uname = pg.evaluate('CHAPTERS[%d].num' % u)
                ok(k == nc and not wide and not split and not sc, f'{tag}: {uname} Summary: {nc} cards expanded, nothing wider than the screen, no number or surd split{" " + str(split[:3]) if split else ""}')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-unit{uname[5:]}-cards.png'), full_page=True)
                pg.evaluate('switchTab("practice")'); pg.wait_for_timeout(120)
                if u == 0: answer(pg, 0, pg.evaluate("currentQuestions[0].a"))
                wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                nq = pg.evaluate("document.querySelectorAll('#tabPractice .q-card').length")
                ok(nq == 15 and not wide and not split and not sc, f'{tag}: {uname} practice: 15 questions, nothing wider than the screen, no number or surd split, no sideways scroll{" " + str(split[:3]) if split else ""}')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-unit{uname[5:]}-practice.png'), full_page=True)
            if six:
                # Unit 5 and Unit 7 open; chosen questions are put on the page the way the page builds them (currentQuestions + buildQuestions)
                I7 = 6 if nine else 5   # the index of Unit 7 (The parabola)
                SHOW = "([ci,texts])=>{openChapter(CHAPTERS[ci]);switchTab('practice');currentQuestions=texts.map(t=>CHAPTERS[ci].questionPool.find(x=>x.q===t));buildQuestions();}"
                pg.evaluate(SHOW, [4, ['Solve x² + 6x − 3 = 0 by completing the square. Give exact answers.'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '-3+2√3 or -3-2√3'); c2 = answer(pg, 1, '-3+2√3')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 5, x² + 6x − 3 = 0: "-3+2√3 or -3-2√3" is right, "-3+2√3" alone is wrong ({c1} / {c2})')
                pg.evaluate(SHOW, [I7, ['Solve x² + 3x − 28 < 0.'] * 3]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, 'x<4 and x>-7'); c2 = answer(pg, 1, 'x>-7 or x<4'); c3 = answer(pg, 2, '4>x>-7')
                ok('correct' in c1 and 'wrong' in c2 and 'correct' in c3, f'{tag}: Unit 7, x² + 3x − 28 < 0: "x<4 and x>-7" and "4>x>-7" are right, "x>-7 or x<4" is wrong ({c1} / {c2} / {c3})')
                # question 43: the graph (the Year 9 grid figure) is inside its card, readable
                pg.evaluate(SHOW, [I7, ['Use the graph of y = x² − 2x − 3 to solve x² − 2x − 3 < 0.']]); pg.wait_for_timeout(200)
                g = pg.evaluate("""()=>{const c=document.querySelector('#tabPractice .q-card'),sv=c&&c.querySelector('svg');if(!sv)return null;const a=sv.getBoundingClientRect(),b=c.getBoundingClientRect();
                  const t=[...sv.querySelectorAll('text')].map(x=>x.textContent.trim());return{inside:a.left>=b.left-1&&a.right<=b.right+1&&a.width>150&&a.height>100,texts:t,w:Math.round(a.width),curves:sv.querySelectorAll('path').length}}""")
                ok(g and g['inside'] and g['curves'] >= 1 and len(g['texts']) >= 8 and any(re.fullmatch(r'[−-]1', t) for t in g['texts']) and '3' in g['texts'] and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: question 43 shows its graph inside the card ({g and g["w"]} px wide, {g and g["curves"]} paths, numbers {g and " ".join(g["texts"][:8])}), no sideways scroll')
                c1 = answer(pg, 0, 'x>-1 and x<3'); ok('correct' in c1, f'{tag}: question 43: "x>-1 and x<3" is right ({c1})')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-q43-graph.png'), full_page=True)
                # the longest questions (24, 55, 57) fit, nothing split
                LONG = [(4, 'A swimming pool is 10 m long and 6 m wide. A path of the same width x m goes all the way around it. The path has an area of 80 m². Find x.'),
                        (I7, 'A farmer has 48 m of fencing to make a rectangular pen against a long wall. The wall is one side, so only three sides need fencing. Find the largest possible area of the pen.'),
                        (I7, 'A bridge cable hangs in the shape y = 0.05x² − 2x + 30, where y is its height in metres above the road and x is the distance in metres along the bridge. Find the lowest height of the cable.')]
                for k, (ci, t) in enumerate(LONG):
                    pg.evaluate(SHOW, [ci, [t]]); pg.wait_for_timeout(120); answer(pg, 0, 'zzz'); pg.evaluate('showHint(0)'); pg.wait_for_timeout(80)
                    wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                    ok(not wide and not split and not sc, f'{tag}: long question {[24, 55, 57][k]} with its hint: inside the card, no number or surd split, no sideways scroll{" " + str(split[:3]) if split else ""}')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-long{[24, 55, 57][k]}.png'), full_page=True)
            if nine:
                # Units 6, 8 and 12: chosen questions are put on the page (found by their first words); typed answers right and wrong
                SHP = "([ci,starts])=>{openChapter(CHAPTERS[ci]);switchTab('practice');currentQuestions=starts.map(t=>CHAPTERS[ci].questionPool.find(x=>x.q.startsWith(t)));buildQuestions();}"
                pg.evaluate(SHP, [5, ['Find the volume of a cylinder with radius 4 cm and height 7 cm, in terms of π.'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '112π'); c2 = answer(pg, 1, '112')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 6, cylinder volume: "112π" is right, "112" alone is wrong ({c1} / {c2})')
                pg.evaluate(SHP, [I12, ['A triangle has sides 6 cm, 9 cm and 11 cm. Find its largest angle'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '92.1°'); c2 = answer(pg, 1, '90°')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 12, cosine rule angle: "92.1°" is right, "90°" is wrong ({c1} / {c2})')
                pg.evaluate(SHP, [I12, ['In △ABC, AB = 12 cm, AC = 9 cm and ∠B = 40°.'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '121° or 59°'); c2 = answer(pg, 1, '59°')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 12, ambiguous case: "121° or 59°" is right, "59°" alone is wrong ({c1} / {c2})')
                pg.evaluate(SHP, [7, ['The diagonals of rectangle ABCD meet at O']]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '58°'); ok('correct' in c1 and pg.locator('#tabPractice .q-card svg').count() >= 1, f'{tag}: Unit 8, question 43: "58°" is right and the rectangle figure is on the page ({c1})')
                for (ci, start, ans, nm) in [(5, 'Find the volume of a square pyramid with base side 6 cm and height 10 cm.', '120', 'question 1 (a pyramid)'),
                                             (I12, 'A closed box is 6 cm long, 8 cm wide and 24 cm tall.', '26', 'question 87 (a box and its diagonal)'),
                                             (I12, 'A cube has edges 4 cm long. Find the angle between a space diagonal', '35.3°', 'question 97 (a cube, diagonal and angle)')]:
                    pg.evaluate(SHP, [ci, [start]]); pg.wait_for_timeout(200)
                    g = pg.evaluate("""()=>{const c=document.querySelector('#tabPractice .q-card'),sv=c&&c.querySelector('svg');if(!sv)return null;const a=sv.getBoundingClientRect(),b=c.getBoundingClientRect();
                      return{inside:a.left>=b.left-1&&a.right<=b.right+1&&a.width>150&&a.height>100,texts:[...sv.querySelectorAll('text')].map(x=>x.textContent.trim()),dashed:sv.querySelectorAll('.fd').length,w:Math.round(a.width)}}""")
                    ok(g and g['inside'] and g['dashed'] >= 1 and len(g['texts']) >= 2 and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                       f'{tag}: {nm} shows its figure inside the card ({g and g["w"]} px wide, labels {g and " ".join(g["texts"])}), no sideways scroll')
                    if ans: c1 = answer(pg, 0, ans); ok('correct' in c1, f'{tag}: {nm}: "{ans}" is right ({c1})')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-fig-{nm.split()[1]}.png'), full_page=True)
            if eleven:
                # Units 9 and 14 (PR 4): typed answers right and wrong, a multiple-choice question, and the four graphs (exponential and log curves)
                SHP4 = "([ci,starts])=>{openChapter(CHAPTERS[ci]);switchTab('practice');currentQuestions=starts.map(t=>CHAPTERS[ci].questionPool.find(x=>x.q.startsWith(t)));buildQuestions();}"
                I9 = 8
                pg.evaluate(SHP4, [I9, ['Write 0.000 308 in scientific notation.'] * 3]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '3.08 × 10⁻⁴'); c2 = answer(pg, 1, '3.08x10^-4'); c3 = answer(pg, 2, '3.08 × 10⁴')
                ok('correct' in c1 and 'correct' in c2 and 'wrong' in c3, f'{tag}: Unit 9, scientific notation: "3.08 × 10⁻⁴" and "3.08x10^-4" are right, "3.08 × 10⁴" is wrong ({c1} / {c2} / {c3})')
                pg.evaluate(SHP4, [I9, ['3ˣ = 200. Between which two'] * 3]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '4 and 5'); c2 = answer(pg, 1, '3 and 4'); c3 = answer(pg, 2, '5 and 4')
                ok('correct' in c1 and 'wrong' in c2 and 'correct' in c3, f'{tag}: Unit 9, consecutive whole numbers: "4 and 5" and "5 and 4" are right, "3 and 4" is wrong ({c1} / {c2} / {c3})')
                # the indices are real superscripts: x<sup>3/4</sup> × x<sup>1/6</sup> shows 2 <sup> elements, and no question or card of Units 9 and 14 shows "^("
                nsup = pg.evaluate("()=>{const q=CHAPTERS[%d].questionPool.find(x=>x.q.startsWith('x<sup>3/4</sup>'));currentQuestions=[q];buildQuestions();return document.querySelectorAll('#qc_0 sup').length}" % I9)
                ok(nsup == 2, f'{tag}: the question "x<sup>3/4</sup> × x<sup>1/6</sup> = xᵏ" shows 2 <sup> elements ({nsup})')
                caret = []
                for ci in (I9, I14):
                    pg.evaluate("([ci])=>{openChapter(CHAPTERS[ci]);switchTab('practice');currentQuestions=CHAPTERS[ci].questionPool.slice();buildQuestions();}", [ci]); pg.wait_for_timeout(200)
                    caret.append(pg.evaluate("[document.getElementById('tabPractice').textContent,document.getElementById('tabSummary').textContent,document.getElementById('tabSummary').querySelectorAll('sup,sub').length,document.querySelectorAll('#tabPractice sup,#tabPractice sub').length]"))
                ok(all(len(c[0]) > 2000 and len(c[1]) > 100 and '^(' not in c[0] and '^(' not in c[1] for c in caret) and caret[0][2] >= 1 and caret[1][2] >= 1 and caret[0][3] >= 10,
                   f'{tag}: Units 9 and 14: no question or card text on screen contains "^(" (sup/sub on the cards: {caret[0][2]} / {caret[1][2]}, in the questions of Unit 9: {caret[0][3]})')
                pg.evaluate(SHP4, [I14, ['Which statement means the same as 4³ = 64?', 'The graph of y = log₂ x is the reflection']]); pg.wait_for_timeout(200)
                k0 = pg.evaluate('currentQuestions[0].a'); k1 = pg.evaluate('currentQuestions[1].a'); w1 = [x for x in 'ABCD' if x != k1][0]
                opts = pg.evaluate("[...document.querySelectorAll('#qc_0 [id^=mc_0_]')].map(b=>({t:b.innerText.trim(),r:b.getBoundingClientRect().right,w:b.scrollWidth>b.clientWidth+1}))")
                pg.click(f'#mc_0_{k0}'); pg.click(f'#mc_1_{w1}'); pg.wait_for_timeout(80)
                c1 = pg.evaluate("document.getElementById('qc_0').className"); c2 = pg.evaluate("document.getElementById('qc_1').className")
                ok(k0 == 'C' and k1 == 'D' and len(opts) == 4 and all(o['r'] <= w and not o['w'] for o in opts) and 'correct' in c1 and 'wrong' in c2 and pg.locator('#qi_0').count() == 0 and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: Unit 14, multiple choice: keys C and D, 4 options each inside the screen, C is right and {w1} is wrong ({c1} / {c2}), no answer box, no sideways scroll')
                for (ci, start, ans, nm, curve) in [(I9, 'The graph shows y = aˣ.', '3', 'question 17 (y = aˣ)', 'exp 3 1 0'), (I9, 'The graph shows y = k × 2ˣ.', '3', 'question 26 (y = k × 2ˣ)', 'exp 2 3 0'),
                                                   (I14, 'The graph shows y = logₐ x.', '2', 'question 51 (y = logₐ x)', 'log 2 1 0'), (I14, 'The graph shows y = log₂ (x − h).', '3', 'question 59 (y = log₂ (x − h))', 'log 2 1 3')]:
                    pg.evaluate(SHP4, [ci, [start]]); pg.wait_for_timeout(200)
                    g = pg.evaluate("""()=>{const c=document.querySelector('#tabPractice .q-card'),sv=c&&c.querySelector('svg');if(!sv)return null;const a=sv.getBoundingClientRect(),b=c.getBoundingClientRect(),cv=sv.querySelector('path[data-curve]');
                      return{inside:a.left>=b.left-1&&a.right<=b.right+1&&a.width>150&&a.height>100,curve:cv&&cv.getAttribute('data-curve'),len:cv?cv.getTotalLength():0,nums:[...sv.querySelectorAll('text')].map(x=>x.textContent.trim()).filter(t=>/^[\\u2212-]?\\d+$/.test(t)).length,w:Math.round(a.width),alt:(sv.getAttribute('aria-label')||'')+(sv.querySelector('title')?sv.querySelector('title').textContent:'')}}""")
                    ok(g and g['inside'] and g['curve'] == curve and g['len'] > 100 and g['nums'] >= 8 and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                       f'{tag}: {nm} shows its curve ({g and g["curve"]}, {g and round(g["len"])} px long) inside the card ({g and g["w"]} px wide, {g and g["nums"]} axis numbers), no sideways scroll')
                    ok(bool(g) and ('exponential' in g['alt'] or 'logarithmic' in g['alt']), f'{tag}: {nm}: the alt text names the curve ({g and g["alt"][:110]})')
                    c1 = answer(pg, 0, ans); ok('correct' in c1, f'{tag}: {nm}: "{ans}" is right ({c1})')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-graph-{nm.split()[1]}.png'), full_page=True)
            if fourteen:
                # Units 11, 15 and 16 (PR 5): a typed answer right and one wrong in each unit, a multiple-choice question right (20) and one wrong (27), and the 11 figures inside their cards
                SHP5 = "([ci,starts])=>{openChapter(CHAPTERS[ci]);switchTab('practice');currentQuestions=starts.map(t=>CHAPTERS[ci].questionPool.find(x=>x.q.startsWith(t)));buildQuestions();}"
                I11, I15, I16 = 9, 12, 13
                pg.evaluate(SHP5, [I11, ['The graph shows a circle.'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '(y-2)^2+(x-1)^2=9'); c2 = answer(pg, 1, '(x+1)^2+(y+2)^2=9')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 11, circle (question 12): "(y-2)^2+(x-1)^2=9" is right, "(x+1)^2+(y+2)^2=9" is wrong ({c1} / {c2})')
                pg.evaluate(SHP5, [I11, ['Find both points where the line y = x + 3 meets'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '(-4,-1) and (1,4)'); c2 = answer(pg, 1, '(1,4)')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 11, two points (question 19): "(-4,-1) and (1,4)" is right, "(1,4)" alone is wrong ({c1} / {c2})')
                pg.evaluate(SHP5, [I15, ['P(A) = 0.4, P(B) = 0.25 and P(A ∩ B) = 0.1.'] * 2 + ['P(A) = 0.35, P(B) = 0.4 and P(A ∩ B) = 0.15.'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, 'Yes'); c2 = answer(pg, 1, 'No'); c3 = answer(pg, 2, '3/5'); c4 = answer(pg, 3, '0.75')
                ok('correct' in c1 and 'wrong' in c2 and 'correct' in c3 and 'wrong' in c4, f'{tag}: Unit 15, "Yes" is right and "No" wrong (question 47), "3/5" is right and "0.75" wrong (question 35) ({c1} / {c2} / {c3} / {c4})')
                pg.evaluate(SHP5, [I16, ['y is the sum of two parts.'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '3x+4/x'); c2 = answer(pg, 1, '4x+3/x')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 16, formula (question 96): "3x+4/x" is right, "4x+3/x" is wrong ({c1} / {c2})')
                pg.evaluate(SHP5, [I11, ['The line in the graph is y = x + 1.', 'The lines in the graph are y = x and x + y = 4.']]); pg.wait_for_timeout(200)
                k0 = pg.evaluate('currentQuestions[0].a'); k1 = pg.evaluate('currentQuestions[1].a'); w1 = [x for x in 'ABCD' if x != k1][0]
                opts = pg.evaluate("[...document.querySelectorAll('#qc_0 [id^=mc_0_]')].map(b=>({r:b.getBoundingClientRect().right,w:b.scrollWidth>b.clientWidth+1}))")
                pg.click(f'#mc_0_{k0}'); pg.click(f'#mc_1_{w1}'); pg.wait_for_timeout(80)
                c1 = pg.evaluate("document.getElementById('qc_0').className"); c2 = pg.evaluate("document.getElementById('qc_1').className")
                ok(k0 == 'A' and k1 == 'B' and len(opts) == 4 and all(not o['w'] for o in opts) and 'correct' in c1 and 'wrong' in c2 and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: Unit 11, multiple choice with shaded regions: question 20 key A is right, question 27 letter {w1} is wrong ({c1} / {c2}), options inside the card, no sideways scroll')
                for (ci, start, nm, what) in [(I11, 'The graph shows y = a/x. Use', 'question 9', 'path[data-curve]'), (I11, 'The graph shows a circle.', 'question 12', 'path[data-circle]'), (I11, 'The line in the graph is y = x + 1.', 'question 20', 'path[data-region]'),
                                              (I11, 'The lines in the graph are y = x and x + y = 4.', 'question 27', 'path[data-region]'), (I11, 'The graph shows y = a/x + k.', 'question 32', 'path[data-curve]'),
                                              (I15, 'The two-way table shows', 'question 38', 'table, svg'), (I15, 'The tree diagram shows two spins', 'question 42', 'svg'), (I15, 'A bag has 5 red and 3 green balls. Two balls are taken without replacement. Find the missing', 'question 50', 'svg'),
                                              (I15, 'The Venn diagram shows how many of 50', 'question 44', 'svg'), (I15, 'The Venn diagram shows the sports of 60', 'question 59', 'svg'), (I16, 'The graph shows y against x', 'question 80', 'svg')]:
                    pg.evaluate(SHP5, [ci, [start]]); pg.wait_for_timeout(200)
                    g = pg.evaluate("""(sel)=>{const c=document.querySelector('#tabPractice .q-card'),sv=c&&c.querySelector('figure svg, figure table, figure')||null,el=c&&c.querySelector(sel);if(!sv||!el)return null;const a=sv.getBoundingClientRect(),b=c.getBoundingClientRect();
                      const nums=[...c.querySelectorAll('figure svg text')].map(x=>x.textContent.trim());
                      return{inside:a.left>=b.left-1&&a.right<=b.right+1&&a.width>150&&a.height>100,w:Math.round(a.width),nums:nums.length}}""", what)
                    ok(g and g['inside'] and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: Unit {pg.evaluate("currentChapter.id")} {nm} shows its figure inside the card ({g and g["w"]} px wide, {g and g["nums"]} labels), no sideways scroll')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-pr5-fig-{nm.split()[1]}.png'), full_page=True)
                for ci, start, nm in [(I15, 'In a group of 90 students', 'question 55'), (I15, 'Machine A makes 70%', 'question 61'), (I16, 'The time to paint houses', 'question 91'), (I16, 'The resistance of a wire is directly proportional', 'question 93'), (I16, 'The gravity on a planet', 'question 95')]:
                    pg.evaluate(SHP5, [ci, [start]]); pg.wait_for_timeout(120); answer(pg, 0, 'zzz'); pg.evaluate('showHint(0)'); pg.wait_for_timeout(80)
                    wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                    ok(not wide and not split and not sc, f'{tag}: long {nm} with its hint: inside the card, no number or surd split, no sideways scroll{" " + str(split[:3]) if split else ""}')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-pr5-long{nm.split()[1]}.png'), full_page=True)
            if fifteen:
                # Unit 18 (PR 6): typed answers right and wrong (8, 22, 23, 28), multiple choice right (7) and wrong (16), the 11 figures inside their cards, the long questions
                SHP6 = "([ci,starts])=>{openChapter(CHAPTERS[ci]);switchTab('practice');currentQuestions=starts.map(t=>CHAPTERS[ci].questionPool.find(x=>x.q.startsWith(t)));buildQuestions();}"
                I18 = 15 if eighteen else 14   # the index of Unit 18 (14 before PR 7a, because Unit 17 comes first now)
                ok(pg.evaluate(f'CHAPTERS[{I18}].id') == 18 and pg.evaluate(f'CHAPTERS[{I18}].num') == 'Unit 18' and pg.evaluate(f'CHAPTERS[{I18}].concepts.length') == 4, f'{tag}: Unit 18 Statistics is unit number {I18 + 1} with 4 cards')
                pg.evaluate(SHP6, [I18, ['Find the standard deviation of 5, 7, 7, 9, 12'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '2.4'); c2 = answer(pg, 1, '2.6')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 18, standard deviation (question 8): "2.4" is right, "2.6" (the sample value) is wrong ({c1} / {c2})')
                pg.evaluate(SHP6, [I18, ['A student scored 71 in Maths'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, 'maths'); c2 = answer(pg, 1, 'English')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 18, word answer (question 22): "maths" is right, "English" is wrong ({c1} / {c2})')
                pg.evaluate(SHP6, [I18, ['The scatter plot shows the hours of study'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, 'y = 5x + 40'); c2 = answer(pg, 1, 'y = 10x + 40')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 18, line of best fit (question 23): "y = 5x + 40" is right, "y = 10x + 40" is wrong ({c1} / {c2})')
                pg.evaluate(SHP6, [I18, ['The values 3, 8, x, 14, 18, 21, y, 30'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, 'y=25, x=11'); c2 = answer(pg, 1, 'x=25, y=11')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 18, two values (question 28): "y=25, x=11" is right, "x=25, y=11" is wrong ({c1} / {c2})')
                pg.evaluate(SHP6, [I18, ['All four data sets have a mean of 6.', 'The dot plot shows the marks']]); pg.wait_for_timeout(200)
                k0 = pg.evaluate('currentQuestions[0].a'); k1 = pg.evaluate('currentQuestions[1].a'); w1 = [x for x in 'ABCD' if x != k1][0]
                opts = pg.evaluate("[...document.querySelectorAll('#qc_0 [id^=mc_0_], #qc_1 [id^=mc_1_]')].map(b=>({r:b.getBoundingClientRect().right,w:b.scrollWidth>b.clientWidth+1}))")
                pg.click(f'#mc_0_{k0}'); pg.click(f'#mc_1_{w1}'); pg.wait_for_timeout(80)
                c1 = pg.evaluate("document.getElementById('qc_0').className"); c2 = pg.evaluate("document.getElementById('qc_1').className")
                ok(k0 == 'D' and k1 == 'C' and len(opts) == 8 and all(not o['w'] for o in opts) and 'correct' in c1 and 'wrong' in c2 and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: Unit 18, multiple choice: question 7 key D is right, question 16 letter {w1} is wrong ({c1} / {c2}), options inside the card, no sideways scroll')
                for start, nm in [('The box plot shows the ages', 'question 4'), ('The box plot shows the marks', 'question 5'), ('The box plots show', 'question 13'), ('The box plot shows the masses', 'question 26'),
                                  ('The scatter plot shows the temperature', 'question 9'), ('The scatter plot shows the hours of study', 'question 23'), ('The stem-and-leaf plot', 'question 11'),
                                  ('The table shows the number of goals', 'question 12'), ('The table shows the ratings', 'question 17'), ('The dot plot shows', 'question 16'), ('The graph shows the sales', 'question 21')]:
                    pg.evaluate(SHP6, [I18, [start]]); pg.wait_for_timeout(200)
                    g = pg.evaluate("""()=>{const c=document.querySelector('#tabPractice .q-card'),sv=c&&c.querySelector('figure svg, figure table, figure')||null;if(!sv)return null;const a=sv.getBoundingClientRect(),b=c.getBoundingClientRect();
                      const t=[...sv.querySelectorAll('text')].map(x=>x.getBoundingClientRect()),inb=t.every(r=>r.left>=a.left-1&&r.right<=a.right+1);
                      return{inside:a.left>=b.left-1&&a.right<=b.right+1&&a.width>150&&a.height>60,w:Math.round(a.width),nums:t.length,txt:inb}}""")
                    ok(g and g['inside'] and g['txt'] and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: Unit 18 {nm} shows its figure inside the card ({g and g["w"]} px wide, {g and g["nums"]} labels), every label inside the figure, no sideways scroll')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-pr6-fig-{nm.split()[1]}.png'), full_page=True)
                for start, nm in [('The table shows the ratings', 'question 17'), ('The graph shows the sales', 'question 21'), ('A student scored 71 in Maths', 'question 22'), ('A teacher changes every mark', 'question 30'), ('A scatter plot shows hours of screen time', 'question 33')]:
                    pg.evaluate(SHP6, [I18, [start]]); pg.wait_for_timeout(120); answer(pg, 0, 'zzz'); pg.evaluate('showHint(0)'); pg.wait_for_timeout(80)
                    wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                    ok(not wide and not split and not sc, f'{tag}: long {nm} of Unit 18 with its hint: inside the card, no number or surd split, no sideways scroll{" " + str(split[:3]) if split else ""}')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-pr6-long{nm.split()[1]}.png'), full_page=True)
            if eighteen:
                # Units 17, 19 and 20 (PR 7a): typed answers right and wrong, multiple choice by letter, the 7 figures inside their cards, the longest questions
                SHP7 = "([ci,starts])=>{openChapter(CHAPTERS[ci]);switchTab('practice');currentQuestions=starts.map(t=>CHAPTERS[ci].questionPool.find(x=>x.q.startsWith(t)));buildQuestions();}"
                I17, I19, I20 = 14, 16, 17
                ok(all(pg.evaluate(f'[CHAPTERS[{i}].id, CHAPTERS[{i}].num, CHAPTERS[{i}].concepts.length]') == [uid, f'Unit {uid}', 4] for i, uid in ((I17, 17), (I18, 18), (I19, 19), (I20, 20))), f'{tag}: Units 17, 18, 19 and 20 are units number 15 to 18, with 4 cards each')
                pg.evaluate(SHP7, [I17, ['Use the graph of y = x³ − 4x'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, 'x>2 or -2<x<0'); c2 = answer(pg, 1, 'x>2')
                ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 17, inequality (question 17): "x>2 or -2<x<0" is right, "x>2" is wrong ({c1} / {c2})')
                pg.evaluate(SHP7, [I19, ['Solve cos x = 1/2 for'] * 2 + ['A full turn is 2π radians'] * 2 + ['Which quadrant is the angle'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, '300, 60'); c2 = answer(pg, 1, 'x=60°'); c3 = answer(pg, 2, '5pi/6'); c4 = answer(pg, 3, '6pi/5'); c5 = answer(pg, 4, '3rd'); c6 = answer(pg, 5, 'second')
                ok('correct' in c1 and 'wrong' in c2 and 'correct' in c3 and 'wrong' in c4 and 'correct' in c5 and 'wrong' in c6,
                   f'{tag}: Unit 19, "300, 60" is right and "x=60°" wrong (question 47), "5pi/6" is right (question 51), "3rd" is right (question 34) ({c1} / {c2} / {c3} / {c4} / {c5} / {c6})')
                pg.evaluate(SHP7, [I20, ['Move the graph of y = 2'] * 2 + ['f(x) = x² − 4x + 1 has the domain'] * 2]); pg.wait_for_timeout(150)
                c1 = answer(pg, 0, 'y=-2^x-5'); c2 = answer(pg, 1, 'y=5-2^x'); c3 = answer(pg, 2, 'y≥-3 and y≤6'); c4 = answer(pg, 3, 'y≥-3')
                ok('correct' in c1 and 'wrong' in c2 and 'correct' in c3 and 'wrong' in c4, f'{tag}: Unit 20, "y=-2^x-5" is right and "y=5-2^x" wrong (question 85), "y≥-3 and y≤6" is right (question 99) ({c1} / {c2} / {c3} / {c4})')
                for ci, starts, keys, nm in [(I17, ['Which expression is a polynomial?', 'What does the graph of y = (x − 3)²'], 'CB', 'questions 7 and 18'), (I19, ['Which value is negative?'], 'D', 'question 35'), (I20, ['Which equation is not a function?'], 'C', 'question 73')]:
                    pg.evaluate(SHP7, [ci, starts]); pg.wait_for_timeout(200)
                    ks = [pg.evaluate(f'currentQuestions[{i}].a') for i in range(len(starts))]; ws = [[x for x in 'ABCD' if x != k][0] for k in ks]
                    opts = pg.evaluate("[...document.querySelectorAll('#tabPractice [id^=mc_]')].map(b=>({r:b.getBoundingClientRect().right,w:b.scrollWidth>b.clientWidth+1}))")
                    pg.click(f'#mc_0_{ks[0]}'); cl = [pg.evaluate("document.getElementById('qc_0').className")]
                    if len(starts) == 2: pg.click(f'#mc_1_{ws[1]}'); cl.append(pg.evaluate("document.getElementById('qc_1').className"))
                    ok(''.join(ks) == keys and len(opts) == 4 * len(starts) and all(not o['w'] for o in opts) and 'correct' in cl[0] and (len(cl) == 1 or 'wrong' in cl[1]) and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                       f'{tag}: Unit {pg.evaluate("currentChapter.id")} multiple choice, {nm}: keys {"".join(ks)}, the key is right and a wrong letter is wrong ({cl}), options inside the card, no sideways scroll')
                for ci, start, nm, what in [(I17, 'Use the graph of y = x³ − 4x', 'question 17', 'path[data-curve]'), (I17, 'The sketch shows the graph of y = a(x + 2)', 'question 22', 'path[data-curve]'), (I17, 'The sketch shows a cubic graph.', 'question 33', 'path[data-curve]'),
                                            (I19, 'P is the point on the unit circle', 'question 42', 'line[data-axis]'), (I19, 'Use the graph of y = cos x', 'question 50', 'path[data-curve]'), (I19, 'The graph shows y = a sin x + c.', 'question 57', 'path[data-curve]'),
                                            (I20, 'Use the graph of y = f(x) to find the range', 'question 86', 'path[data-curve]')]:
                    pg.evaluate(SHP7, [ci, [start]]); pg.wait_for_timeout(200)
                    g = pg.evaluate("""(sel)=>{const c=document.querySelector('#tabPractice .q-card'),sv=c&&c.querySelector('figure svg')||null,el=c&&c.querySelector(sel);if(!sv||!el)return null;const a=sv.getBoundingClientRect(),b=c.getBoundingClientRect();
                      const t=[...sv.querySelectorAll('text')].map(x=>x.getBoundingClientRect()),inb=t.every(r=>r.left>=a.left-1&&r.right<=a.right+1);
                      return{inside:a.left>=b.left-1&&a.right<=b.right+1&&a.width>150&&a.height>100,w:Math.round(a.width),nums:t.length,txt:inb}}""", what)
                    ok(g and g['inside'] and g['txt'] and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: Unit {pg.evaluate("currentChapter.id")} {nm} shows its figure inside the card ({g and g["w"]} px wide, {g and g["nums"]} labels), every label inside the figure, no sideways scroll')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-pr7a-fig-{nm.split()[1]}.png'), full_page=True)
                for ci, start, nm in [(I17, 'A rectangular sheet of card', 'question 21'), (I17, 'The height of a roller-coaster track', 'question 24'), (I19, 'The depth of water in a harbour', 'question 55'), (I20, 'A rectangle has a perimeter of 40 cm', 'question 89'), (I20, 'The mass of a substance after t days', 'question 92'), (I20, 'A ball is thrown upwards', 'question 88')]:
                    pg.evaluate(SHP7, [ci, [start]]); pg.wait_for_timeout(120); answer(pg, 0, 'zzz'); pg.evaluate('showHint(0)'); pg.wait_for_timeout(80)
                    wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                    ok(not wide and not split and not sc, f'{tag}: long {nm} of Unit {pg.evaluate("currentChapter.id")} with its hint: inside the card, no number or surd split, no sideways scroll{" " + str(split[:3]) if split else ""}')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-pr7a-long{nm.split()[1]}.png'), full_page=True)
            # a wrong fraction answer is shown in full (Unit 4, Q1 gradient: -2/5)
            pg.evaluate('openChapter(CHAPTERS[3]);switchTab("practice")'); pg.wait_for_timeout(150)
            if six: pg.evaluate("currentQuestions[0]=CHAPTERS[3].questionPool.find(q=>q.a==='−2/5');buildQuestions()"); pg.wait_for_timeout(100)
            idx = pg.evaluate("currentQuestions.findIndex(q=>q.a==='−2/5')")
            if idx >= 0:
                answer(pg, idx, '5'); pg.evaluate(f'showHint({idx})'); pg.wait_for_timeout(80); wide = pg.evaluate(WIDE)
                ok(not wide and '−2/5' in pg.inner_text(f'#qh_{idx}') and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: after a wrong answer the hint shows the fraction −2/5 in full, inside the card')
            if nine:
                # the Me page: the Extension section shows (Year 10 has the Extension unit 108), Off by default
                pg.evaluate('openMe()'); pg.wait_for_timeout(120)
                off_txt = pg.inner_text('#extSection')
                ok(pg.locator('#extSection').count() == 1 and 'Show Extension units (harder, for Extension 1)' in off_txt and pg.locator('#extChips button').count() == 2
                   and pg.get_attribute('#extChips button:nth-child(2)', 'aria-pressed') == 'true' and pg.evaluate('extOn') is False and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: Me page, Year 10: the Extension section shows, Off is pressed, no sideways scroll')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-me-off.png'), full_page=True)
                pg.evaluate('goHome()'); s = pg.evaluate(STATE)
                ok(len(s['cards']) == NU and s['label'] == f'0 / {NU} units complete' and not any('ext' in c.lower() for c in s['cards']), f'{tag}: switch Off: the Extension unit 108 is hidden ({NU} units)')
                pg.evaluate('openMe()'); pg.click('#extChips button:nth-child(1)'); pg.wait_for_timeout(120)
                ok(pg.get_attribute('#extChips button:nth-child(1)', 'aria-pressed') == 'true' and pg.evaluate('extOn') is True, f'{tag}: tapping On turns it on')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-me-on.png'), full_page=True)
                pg.evaluate('goHome()'); s = pg.evaluate(STATE)
                NX = pg.evaluate('CHAPTERS.filter(u=>u.ext).length')   # the Extension units of the page: 1 (unit 108, a page before PR 7b) or 4 (108, 113, 117 and 120)
                ok(NX in (1, 4) and len(s['cards']) == NU + NX and s['cards'][NU].lower().startswith('unit 8 ext · extension') and 'extension: congruence and similarity proofs' in s['cards'][NU].lower()
                   and s['label'] == f'0 / {NU + NX} units complete' and not s['scroll'] and not any('extension' in c.lower() for c in s['cards'][:NU]),
                   f'{tag}: switch On: unit 108 is the first Extension card, marked "Extension" ({s["cards"][NU]}); {NX} Extension unit(s)')
                if NX == 4:
                    ok([c.lower().split(' · ')[0] for c in s['cards'][NU:]] == ['unit 8 ext', 'unit 13 ext', 'unit 17 ext', 'unit 20 ext'] and all('· extension' in c.lower() for c in s['cards'][NU:]) and 'extension: circle geometry' in s['cards'][NU + 1].lower()
                       and 'extension: polynomial division and theorems' in s['cards'][NU + 2].lower() and 'extension: inverse and composite functions' in s['cards'][NU + 3].lower(),
                       f'{tag}: switch On: the last 4 cards are units 108, 113, 117 and 120 in that order ({"; ".join(s["cards"][NU:])})')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-home-ext.png'), full_page=True)
                # unit 108: the cards fit; multiple choice (a right letter right, a wrong one wrong, no answer box), nothing wider than the screen
                pg.evaluate(f'openChapter(CHAPTERS[{NU}]);switchTab("summary")'); pg.wait_for_timeout(120)
                pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").forEach((c,i)=>{if(!c.classList.contains("open"))toggleConcept(i)})'); pg.wait_for_timeout(120)
                ok(pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").length') == 3 and not pg.evaluate(WIDE) and not pg.evaluate(SPLIT) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: Unit 8 Ext Summary: 3 cards expanded, nothing wider than the screen, no number split')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-unit8ext-cards.png'), full_page=True)
                pg.evaluate('switchTab("practice")'); pg.wait_for_timeout(150)
                nq = pg.evaluate("document.querySelectorAll('#tabPractice .q-card').length"); key0 = pg.evaluate('currentQuestions[0].a'); key1 = pg.evaluate('currentQuestions[1].a'); wrong1 = [x for x in 'ABCD' if x != key1][0]
                opts = pg.evaluate("[...document.querySelectorAll('#qc_0 [id^=mc_0_]')].map(b=>({t:b.innerText.trim(),r:b.getBoundingClientRect().right,w:b.scrollWidth>b.clientWidth+1}))")
                pg.click(f'#mc_0_{key0}'); pg.click(f'#mc_1_{wrong1}'); pg.wait_for_timeout(80)
                c1 = pg.evaluate("document.getElementById('qc_0').className"); c2 = pg.evaluate("document.getElementById('qc_1').className")
                ok(nq == 15 and len(opts) == 4 and all(o['r'] <= w and not o['w'] for o in opts) and 'correct' in c1 and 'wrong' in c2 and pg.locator('#qi_0').count() == 0 and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: Unit 8 Ext practice: 15 questions, 4 options each inside the screen, letter {key0} is right and {wrong1} is wrong ({c1} / {c2}), no answer box, no sideways scroll')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-unit8ext-practice.png'), full_page=True)
                if NX == 4:
                    # PR 7b: units 113, 117 and 120 (cards NU + 1 to NU + 3): the Summary cards fit, the 14 figures are inside their card, typed answers right and wrong, multiple choice by letter, the longest questions
                    for k, nm in enumerate(['Unit 13 Ext', 'Unit 17 Ext', 'Unit 20 Ext'], 1):
                        pg.evaluate(f'openChapter(CHAPTERS[{NU + k}]);switchTab("summary")'); pg.wait_for_timeout(120)
                        pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").forEach((c,i)=>{if(!c.classList.contains("open"))toggleConcept(i)})'); pg.wait_for_timeout(120)
                        ok(pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").length') == 3 and not pg.evaluate(WIDE) and not pg.evaluate(SPLIT) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                           f'{tag}: {nm} Summary: 3 cards expanded, nothing wider than the screen, no number split')
                        if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-unit{nm.split()[1]}ext-cards.png'), full_page=True)
                    pg.evaluate(f'openChapter(CHAPTERS[{NU + 1}]);switchTab("practice");currentQuestions=CHAPTERS[{NU + 1}].questionPool.filter(q=>q.fig);buildQuestions()'); pg.wait_for_timeout(250)
                    g = pg.evaluate("""()=>[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const sv=c.querySelector('figure svg');if(!sv)return null;const a=sv.getBoundingClientRect(),b=c.getBoundingClientRect();
                      const t=[...sv.querySelectorAll('text')].map(x=>x.getBoundingClientRect());return{inside:a.left>=b.left-1&&a.right<=b.right+1&&a.width>150&&a.height>100,texts:t.length,tin:t.every(r=>r.left>=a.left-1&&r.right<=a.right+1&&r.top>=a.top-1&&r.bottom<=a.bottom+1)}})""")
                    ok(len(g) == 14 and all(x and x['inside'] and x['tin'] and x['texts'] >= 2 for x in g) and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                       f'{tag}: unit 113: the 14 circle figures are inside their cards with every letter and label inside the figure, no sideways scroll ({len(g)} figures)')
                    if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-cgeo-figures.png'), full_page=True)
                    SHX = "([ci,start])=>{openChapter(CHAPTERS[ci]);switchTab('practice');const q=CHAPTERS[ci].questionPool.find(x=>x.q.startsWith(start));currentQuestions=[q,q];buildQuestions();}"
                    def pair(ci, start, right, wrong):
                        pg.evaluate(SHX, [NU + ci, start]); pg.wait_for_timeout(150)
                        return answer(pg, 0, right), answer(pg, 1, wrong)
                    for nm, ci, start, right, wrong in [('1', 1, 'AB is a diameter of the circle and', '56', '34'), ('26', 2, 'Factorise x³ − 7x + 6 completely.', '(x+3)(x-2)(x-1)', '(x−1)(x²+x−6)'),
                                                        ('29', 2, 'Solve x³ − x² − 4x − 2 = 0.', '1+√3, 1−√3, −1', 'x=−1'), ('31', 2, 'x³ + ax² + bx − 10 is divisible', 'b=3, a=6', 'a=3, b=6'),
                                                        ('40', 3, 'f(x) = 3x − 4. Find the inverse', '(x+4)/3', 'y=x/3+4'), ('44', 3, 'f(x) = √x and g(x) = x − 4.', 'x>=4', 'x>4')]:
                        c1, c2 = pair(ci, start, right, wrong)
                        ok('correct' in c1 and 'wrong' in c2, f'{tag}: question {nm}: "{right}" is right, "{wrong}" is wrong ({c1} / {c2})')
                    for nm, ci, start in [('11', 1, 'ABCD is a cyclic quadrilateral, and AB is extended'), ('12', 1, 'PS and PT are tangents to a circle with centre O'), ('13', 1, 'A, B and P are three points'),
                                          ('20', 2, 'P(x) = x³ − 4x² + x + 6.'), ('39', 3, 'Which function has an inverse function'), ('47', 3, 'Which function is the inverse of y = 3')]:
                        pg.evaluate(SHX, [NU + ci, start]); pg.wait_for_timeout(150)
                        key = pg.evaluate('currentQuestions[0].a'); wrongL = [x for x in 'ABCD' if x != key][0]
                        pg.click(f'#mc_0_{key}'); pg.click(f'#mc_1_{wrongL}'); pg.wait_for_timeout(80)
                        c1 = pg.evaluate("document.getElementById('qc_0').className"); c2 = pg.evaluate("document.getElementById('qc_1').className")
                        ok('correct' in c1 and 'wrong' in c2 and not pg.evaluate(WIDE) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: question {nm}: letter {key} is right and {wrongL} is wrong ({c1} / {c2}), inside the screen')
                    for nm, ci, start in [('11', 1, 'ABCD is a cyclic quadrilateral, and AB is extended'), ('15', 1, 'Two lines from a point M cut a circle'), ('32', 2, 'P(x) has remainder 4 when it is divided'), ('46', 3, 'A shop takes 20% off a price')]:
                        pg.evaluate(SHX, [NU + ci, start]); pg.wait_for_timeout(120)
                        if pg.locator('#qi_0').count(): answer(pg, 0, 'zzz')
                        pg.evaluate('showHint(0)'); pg.wait_for_timeout(80)
                        wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                        ok(not wide and not split and not sc, f'{tag}: long question {nm} with its hint: inside the card, no number or surd split, no sideways scroll{" " + str(split[:3]) if split else ""}')
                        if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-pr7b-long{nm}.png'), full_page=True)
                # y10-summary-cards: all 22 units (Extension on), every card open, with diagrams on and off (a page before this PR has no area model and skips this)
                if NX == 4 and pg.evaluate("typeof figArea==='function'"):
                    tot = {'figs': 0, 'steps': 0, 'vids': 0}; problems = []
                    for mode in (True, False):
                        pg.evaluate(f'setShowDiagrams({str(mode).lower()})')
                        for u in range(NU + NX):
                            pg.evaluate(f'openChapter(CHAPTERS[{u}]);switchTab("summary")'); pg.wait_for_timeout(60)
                            pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").forEach((c,i)=>{if(!c.classList.contains("open"))toggleConcept(i)})'); pg.wait_for_timeout(60)
                            s = pg.evaluate(SC_STATE); split = pg.evaluate(SPLIT); un = pg.evaluate('CHAPTERS[%d].num' % u)
                            if s['bad'] or s['scroll'] or split or pg.evaluate(WIDE): problems.append(f'{un} (diagrams {"on" if mode else "off"}): {s["bad"]} {"sideways scroll" if s["scroll"] else ""} {split[:2]}')
                            if mode:
                                for k_ in tot: tot[k_] += s[k_]
                                if s['figVis'] != s['figs'] or s['stepVis'] != s['steps'] or s['vidVis'] != s['vids']: problems.append(f'{un}: something is hidden with diagrams on')
                            else:
                                if s['figVis'] or s['capVis']: problems.append(f'{un}: {s["figVis"]} figures and {s["capVis"]} captions are visible with diagrams off')
                                if s['stepVis'] != s['steps'] or s['vidVis'] != s['vids']: problems.append(f'{un}: a step box or video link is hidden with diagrams off')
                            if s['vids'] and s['vidMin'] < 44: problems.append(f'{un}: a video link is {s["vidMin"]} px high')
                            if shot and mode and u in (4, 11, 18): pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-summary-{un[5:].replace(" ", "")}.png'), full_page=True)
                    pg.evaluate('setShowDiagrams(true)')
                    ok(tot['figs'] >= 57 and tot['steps'] == 23 and tot['vids'] == 22 and not problems,
                       f'{tag}: Summary cards of all {NU + NX} units, every card open, diagrams on and off: no card or page wider than the screen, no split number, every figure, label, step box and video link inside its card, no figure or caption visible with diagrams off, step boxes and video links (at least 44 px high) still there; {tot["steps"]} step boxes, {tot["vids"]} video links{" " + str(problems[:3]) if problems else ""}')
                pg.evaluate(f'openChapter(CHAPTERS[{NU + NX - 1}])'); pg.wait_for_timeout(100)
                opened = pg.evaluate("document.getElementById('lessonView').style.display")
                pg.evaluate('setExtOn(false)'); pg.wait_for_timeout(100)
                ok(opened == 'block' and pg.evaluate("document.getElementById('lessonView').style.display") == 'none' and pg.evaluate("document.getElementById('homeView').style.display") != 'none',
                   f'{tag}: turned off while the last Extension unit is open: back to Home')
                s = pg.evaluate(STATE)
                ok(len(s['cards']) == NU and s['label'] == f'0 / {NU} units complete' and not any('ext' in c.lower() for c in s['cards']), f'{tag}: switch Off again: all {NX} Extension unit(s) are hidden ({NU} units)')
            else:
                # the Me page: no Extension section for Year 10 as shipped
                pg.evaluate('openMe()'); pg.wait_for_timeout(100)
                ok(pg.locator('#extSection').count() == 0 and 'Extension' not in pg.inner_text('#meView') and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: Me page, Year 10 as shipped: no Extension section')
                # with the fixture unit: the section shows and works
                pg.evaluate('goHome()'); pg.evaluate(EXT, FIXTURE); pg.evaluate('openMe()'); pg.wait_for_timeout(120)
                off_txt = pg.inner_text('#extSection')
                ok(pg.locator('#extSection').count() == 1 and 'Show Extension units (harder, for Extension 1)' in off_txt and pg.locator('#extChips button').count() == 2
                   and pg.get_attribute('#extChips button:nth-child(2)', 'aria-pressed') == 'true' and pg.evaluate('extOn') is False and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
                   f'{tag}: Me page with the fixture unit: the section shows, Off is pressed, no sideways scroll')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-me-off.png'), full_page=True)
                pg.evaluate('goHome()'); s = pg.evaluate(STATE)
                ok(len(s['cards']) == NU and s['label'] == f'0 / {NU} units complete', f'{tag}: switch Off: the Extension unit is hidden ({NU} units)')
                pg.evaluate('openMe()'); pg.click('#extChips button:nth-child(1)'); pg.wait_for_timeout(120)
                ok(pg.get_attribute('#extChips button:nth-child(1)', 'aria-pressed') == 'true' and pg.evaluate('extOn') is True, f'{tag}: tapping On turns it on')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-me-on.png'), full_page=True)
                pg.evaluate('goHome()'); s = pg.evaluate(STATE)
                ok(len(s['cards']) == NU + 1 and s['cards'][NU].lower().startswith('unit 99 · extension') and 'extension: fixture stretch' in s['cards'][NU].lower() and s['label'] == f'0 / {NU + 1} units complete' and not s['scroll'],
                   f'{tag}: switch On: the Extension unit is the last card, marked "Extension"')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-home-ext.png'), full_page=True)
                # an open Extension unit page goes back to Home when the switch is turned off (here from the page's own state)
                pg.evaluate(f'openChapter(CHAPTERS[{NU}])'); pg.wait_for_timeout(100); opened = pg.evaluate("document.getElementById('lessonView').style.display")
                pg.evaluate('setExtOn(false)'); pg.wait_for_timeout(100)
                ok(opened == 'block' and pg.evaluate("document.getElementById('lessonView').style.display") == 'none' and pg.evaluate("document.getElementById('homeView').style.display") != 'none',
                   f'{tag}: turned off while the Extension unit is open: back to Home')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
