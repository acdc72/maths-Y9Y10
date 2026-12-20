"""Browser checks for the Stage 4 course, Phases 1a and 1b (docs/courses-design.md 2.12), on 320 px, iPhone, iPad and
laptop, light and dark. Signed out: the picker shows Year 9 and Years 7–8; switching loads s4 (the "Year 7" and "Year 8"
headings, 18 unit cards); a practice set of 6 L1 + 5 L2 + 4 L3 labelled "Level 1/2/3", in a Year 7 and a Year 8 unit; a
Year 8 figure; the Summary cards; every s4 figure in the gallery; the maths keypad and its tip under every typed card (s2 hides them: PR #31 review); a right and a wrong answer; switching back to Year 9
changes nothing. The study plan (decision 7): a made-up ability test result with Weak and Developing chapters shows one
"Practise in Years 7–8: Unit N Title" button per mapped unit (and keeps the Year 8 pointer); tapping one switches to s4
and opens that unit; switching back shows Year 9 and the same study plan; a content file that fails to load shows the
error and Year 9 stays open. Phase 2c: every question with a Phase 2b figure in one practice set (inside the screen,
alt text); the new answer types typed (mixed number, simplest form, word answers); made-up saved s4 progress holding two
removed IDs opens, lists, reviews and saves without an error (fault: the mistakes book without its guard). Signed in
(fake Firebase, made-up student): s4 progress goes to users/{uid}/courses/s4
only, and the daily goal counts first-try answers from both courses.
Screenshots (tests/output, not committed): the picker, an s4 practice set, a Year 8 practice set and figure, an s4
Summary card and the study plan buttons at 320 px, light and dark.
Usage: python s4_ui.py [url] [screenshots_dir]"""
import ast, json, os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

# the fake Firebase and sample data of parent_view_ui.py (made-up student "Test Student B", uid s2)
src = open(os.path.join(HERE, 'parent_view_ui.py'), encoding='utf-8').read()
V = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('FAKE', 'INIT')}
FAKE = V['FAKE'] + ';' + open(os.path.join(HERE, 'fs-compat.js'), encoding='utf-8').read() + ';window.firebase.firestore=fsCompat(window.firebase.firestore);'
INIT = V['INIT'] % "{uid:'s2',displayName:'Test Student B',email:'student.b@example.com'}"

STATE = """()=>({h1:document.getElementById('homeTitle')?.textContent,title:document.title,greet:document.querySelector('#homeView .home-header p:not(.progress-label)')?.textContent,
  chips:[...document.querySelectorAll('#coursePick [data-course]')].map(b=>({id:b.dataset.course,on:b.getAttribute('aria-pressed'),t:b.textContent.trim(),r:b.getBoundingClientRect().right})),
  groups:[...document.querySelectorAll('#chapterGrid .unit-group')].map(g=>g.textContent),cards:document.querySelectorAll('#chapterGrid .chapter-card').length,
  ability:document.getElementById('abilitySlot').innerHTML.trim().length,label:document.getElementById('progressLabel').textContent,
  scroll:document.documentElement.scrollWidth>window.innerWidth})"""
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]

def answer(pg, i, text):
    pg.fill(f'#qi_{i}', text); pg.press(f'#qi_{i}', 'Enter'); pg.wait_for_timeout(60)
    return pg.evaluate(f"document.getElementById('qc_{i}').className")

# a made-up complete ability test: Ch 2 Weak, Ch 16 Developing, Ch 7 Not finished, every other chapter Strong
MADE_UP = """(()=>{const pick=(c,s)=>ASSESSMENT.find(q=>q.ch===c&&q.s===s).id,at=new Date(Date.now()-86400000).toISOString(),parts={};
  for(const[p,chs]of Object.entries(AB_PARTS)){const res={};chs.forEach(c=>{const r=c===2?'Weak':c===16?'Developing':c===7?'Not finished':'Strong',[bOk,nOk]=AB_RATINGS[r];
    res[c]={b:pick(c,'B'),bOk,nOk,r};if(r!=='Not finished')res[c].n=pick(c,'A');});parts[p]={at,un:0,res};}
  abilityTests=[{id:at,parts,seen:[]}];saveProgress();goHome();return studyPlan(abLatest()).map(p=>[p.ch,p.rating,p.year8]);})()"""
PLAN = """(()=>{const sp=document.getElementById('studyPlan');return sp?{html:sp.innerHTML,btns:[...sp.querySelectorAll('.ab-s4-btn')].map(b=>[+b.closest('li').querySelector('.ab-item').dataset.ch,b.textContent,b.getBoundingClientRect().height]),
  y8:[...sp.querySelectorAll('.ab-y8')].map(e=>e.textContent),items:sp.querySelectorAll('.ab-item').length}:null})()"""

def s4_figs(pg):
    return pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).map(q=>q.id)")

# Phase 2c: the questions with a Phase 2b figure, shown together as one practice set
P2B = "['dotplot','column','picture','sector','line','tree','twoway','venn','numberline','clock','fraction','circle','polygon','parallel','angpoint','rectilinear','cubes','net']"
FIGSET = """(()=>{const T=%s;currentQuestions=CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&T.includes(q.fig.t));buildQuestions();
  return currentQuestions.map(q=>q.fig.t)})()""" % P2B
FIGCARDS = """[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const s=c.querySelector('figure svg,figure table');const r=s&&s.getBoundingClientRect();
  return s?{w:r.width,left:r.left,right:r.right,alt:s.tagName==='TABLE'||!!s.getAttribute('aria-label')}:null})"""
# Phase 2c: the new answer types typed in the browser: (question start, typed, expected card class or reply: simplest,
# fraction = "Give it as a fraction.", mixed = "Give it as a mixed number."; PR #28 review: the form field)
TYPED = [('Work out 2/3 ÷ 4/9.', '1 1/2', 'correct'), ('Work out 2/3 ÷ 4/9.', '3/2', 'mixed'), ('Work out 3/4 × 8/9.', '24/36', 'simplest'),
         ('Write 0.45 as a fraction', '0.45', 'fraction'), ('Work out 2/3 ÷ 4/9.', '1.5', 'mixed'),
         ('A triangle has angles of 50°', 'Isosceles', 'correct'), ('A triangle has angles of 50°', 'isoceles', 'wrong'),
         ('The number of cars in a car park', 'discrete numerical', 'correct')]
TYPESET = """(starts=>{currentQuestions=starts.map(s=>CHAPTERS.flatMap(u=>u.questionPool).find(q=>q.q.startsWith(s)));buildQuestions();return currentQuestions.map(q=>!!q)})(%s)"""
# Phase 2c: made-up saved s4 progress that still holds two IDs the bank no longer has (s4-08ygok8 and s4-1erkvie were
# replaced) beside one live question: the app must open, list, review and save without an error
REMOVED = ['s4-08ygok8', 's4-1erkvie']
SEED_REMOVED = """(([gone,live])=>{const now=new Date(Date.now()-86400000).toISOString(),d=now.slice(0,10),m=(ch,w)=>({ch,wrong:w,added:now,at:now,lastWrong:d,correctDays:[]});
  const mist={};gone.forEach(id=>mist[id]=m(18,2));mist[live.id]=m(live.ch,1);
  localStorage.setItem('s4mistakes',JSON.stringify(mist));localStorage.setItem('s4mastered',JSON.stringify({[gone[0]]:now}));
  localStorage.setItem('s4disputes',JSON.stringify([{qid:gone[1],ch:18,q:'A fair die is rolled. Find the probability of not rolling a 6.',given:'0.83',stored:'5/6',alts:[],at:now,day:d}]));
  localStorage.setItem('s4progress',JSON.stringify({18:true}));return live.id;})"""


with sync_playwright() as p:
    b = p.chromium.launch()
    has = None
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            # ---------------- signed out
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme, timezone_id='Australia/Sydney'); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
            if has is None:
                has = pg.evaluate("typeof COURSES!=='undefined'&&!!(COURSES.find(c=>c.id==='s4')||{}).ready")
                if not has:  # --live tests main before Phase 1a
                    ok(True, 'this page does not offer the s4 course yet (main before Phase 1a): nothing to check'); ctx.close(); break
            s = pg.evaluate(STATE)
            # Phase 3a-3 and 3b-3: Years 3–4 (s2) and Years 5–6 (s3) are offered once ready; fix/picker-order-year-groups: the
            # picker shows the courses youngest first (Years 3–4, Years 5–6, Years 7–8, Year 9), Year 9 still opens first
            s2r = pg.evaluate("!!(COURSES.find(c=>c.id==='s2')||{}).ready"); s3r = pg.evaluate("!!(COURSES.find(c=>c.id==='s3')||{}).ready")
            young = ([('s2', 'Years 3–4', 'false')] if s2r else []) + ([('s3', 'Years 5–6', 'false')] if s3r else [])
            new_order = pg.evaluate("typeof PICK_ORDER!=='undefined'")   # --live before the merge: main's order (Year 9, Years 7–8, …)
            y10r = pg.evaluate("!!(COURSES.find(c=>c.id==='y10')||{}).ready")   # y10-shell: Year 10 follows Year 9
            want = chips_want = young + [('s4', 'Years 7–8', 'false'), ('y9', 'Year 9', 'true')] + ([('y10', 'Year 10', 'false')] if y10r else []) if new_order else [('y9', 'Year 9', 'true'), ('s4', 'Years 7–8', 'false')] + young
            ok([(c['id'], c['t'], c['on']) for c in s['chips']] == want and all(c['r'] <= w for c in s['chips']) and not s['scroll'],
               f'{tag}: the picker shows ' + ', '.join(t + (' (pressed)' if on == 'true' else '') for _, t, on in want) + ', on screen, no sideways scroll')
            ok(s['h1'] == 'Year 9 Maths Review' and not s['groups'] and s['ability'] > 0 and s['greet'] == 'Hi there! Tap a chapter to review and practise.', f'{tag}: Year 9 home as before (no year heading, ability test card, "Tap a chapter …")')
            y9cards = s['cards']
            if dev == 'phone320': pg.locator('#homeView .home-header').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-picker.png'))
            pg.click('#coursePick [data-course="s4"]'); pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_timeout(200); s = pg.evaluate(STATE)
            ok(s['h1'] == 'Years 7–8 Review' and s['title'] == 'Years 7–8 Review' and s['groups'] == ['Year 7', 'Year 8'] and s['cards'] == 18 and s['ability'] == 0
               and s['label'] == '0 / 18 units complete' and [(c['id'], c['on']) for c in s['chips']] == [(i, 'true' if i == 's4' else 'false') for i, _, _ in want] and not s['scroll'],
               f'{tag}: switched to s4: its title, the "Year 7" and "Year 8" headings, 18 unit cards, no ability test card')
            seq = pg.evaluate("[...document.querySelectorAll('#chapterGrid > *')].map(e=>e.className==='unit-group'?e.textContent:'card')")
            ok(seq == ['Year 7'] + ['card'] * 10 + ['Year 8'] + ['card'] * 8, f'{tag}: "Year 7" before units 1–10 and "Year 8" before units 11–18')
            ok(s['greet'] == 'Hi there! Tap a unit to review and practise.', f'{tag}: s4 greeting: "Tap a unit to review and practise."')
            first = pg.evaluate("[...document.querySelectorAll('#chapterGrid > *')].slice(0,2).map(e=>e.className)")
            ok(first[0] == 'unit-group' and first[1].startswith('chapter-card'), f'{tag}: the "Year 7" heading comes before the unit cards')
            # practice
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            lv = pg.evaluate("currentQuestions.map(q=>q.s).join()"); txt = pg.inner_text('#tabPractice') if pg.locator('#tabPractice').count() else pg.inner_text('body')
            ok(lv == ','.join(['L1'] * 6 + ['L2'] * 5 + ['L3'] * 4), f'{tag}: the practice set is 6 L1 + 5 L2 + 4 L3')
            ok('Q1 · Level 1' in txt and 'Level 2' in txt and 'Level 3' in txt and 'Section' not in txt and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
               f'{tag}: the questions are labelled "Level 1/2/3" (no "Section"), no sideways scroll')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-practice.png'))
            # PR #31 review (s2 hides the keypad with keypad: false): s4 keeps the maths keypad and the tip under every typed card
            kp = pg.evaluate("(()=>{const cs=[...document.querySelectorAll('#tabPractice .q-card')].filter(c=>c.querySelector('.q-input'));return{n:cs.length,bar:cs.filter(c=>c.querySelectorAll('.sym-bar .sym-btn').length>=10).length,tip:cs.filter(c=>/Tip: you can also type x\\^2, sqrt\\(5\\), pi/.test(c.textContent)).length}})()")
            ok(kp['n'] > 0 and kp['bar'] == kp['n'] and kp['tip'] == kp['n'], f'{tag}: s4 keeps the maths keypad and the "Tip: you can also type …" line under every typed card ({kp["bar"]}/{kp["n"]})')
            qa = pg.evaluate("currentQuestions.map(q=>q.a)")
            ok('correct' in answer(pg, 0, qa[0]), f'{tag}: a right answer is marked right ({qa[0]})')
            wrong = '12345'
            ok('wrong' in answer(pg, 1, wrong), f'{tag}: a wrong answer is marked wrong')
            # a Year 8 unit: its practice set, and a Year 8 figure (a right triangle, a solid, a composite shape, a grid)
            pg.evaluate("openChapter(CHBYID.get(12));switchTab('practice')"); pg.wait_for_timeout(200)
            lv8 = pg.evaluate("currentQuestions.map(q=>q.s).join()"); t8 = pg.inner_text('#tabPractice')
            ok(lv8 == ','.join(['L1'] * 6 + ['L2'] * 5 + ['L3'] * 4) and pg.inner_text('#lessonTitle') == 'Circles' and 'Q1 · Level 1' in t8 and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
               f'{tag}: a Year 8 practice set (Unit 12 Circles): 6 L1 + 5 L2 + 4 L3, "Level n", no sideways scroll')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-y8-practice.png'))
            fq = pg.evaluate("(()=>{const ts=['rtri','solid','comp','grid'];currentQuestions=ts.map(t=>CHAPTERS.filter(u=>u.year===8).flatMap(u=>u.questionPool).find(q=>q.fig&&q.fig.t===t));buildQuestions();return currentQuestions.map(q=>q.fig.t)})()")
            pg.wait_for_timeout(150)
            fg = pg.evaluate("""[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const s=c.querySelector('figure svg');const r=s&&s.getBoundingClientRect();return s?{w:r.width,right:r.right,alt:s.getAttribute('aria-label')||''}:null})""")
            ok(fq == ['rtri', 'solid', 'comp', 'grid'] and all(f_ and f_['w'] > 100 and f_['right'] <= w + 0.5 and f_['alt'] for f_ in fg) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
               f'{tag}: Year 8 figures (right triangle, solid, composite shape, grid) drawn on screen with alt text, inside the screen')
            if dev == 'phone320': pg.locator('#qc_0').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-y8-figure.png')); pg.locator('#qc_3').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-y8-grid.png'))
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(100)
            # Summary
            pg.evaluate("switchTab('summary')"); pg.wait_for_timeout(150)
            nc = pg.evaluate("document.querySelectorAll('#tabSummary .concept-card').length"); want = pg.evaluate('CHAPTERS[0].concepts.length')
            pg.evaluate('toggleConcept(0)'); pg.wait_for_timeout(150)
            tip = pg.evaluate("(()=>{const t=document.querySelector('#cc_0 .tip');return t&&getComputedStyle(t,'::before').content+t.textContent})()") or ''
            ok(nc == want and 3 <= nc <= 4 and pg.locator('#cc_0 .worked').is_visible() and tip.count('Common mistake') == 1 and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
               f'{tag}: the Summary tab shows the unit\'s {want} cards; an open card shows a worked example and a common mistake')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-summary.png'))
            # gallery: every s4 figure
            figs = s4_figs(pg)
            pg.evaluate('renderGallery()'); pg.wait_for_timeout(200)
            g = pg.evaluate("""()=>{const it=[...document.querySelectorAll('.gal-item[id^="g_s4-"]')];return{n:it.length,ids:it.map(e=>e.id.slice(2)),
              drawn:it.filter(e=>e.querySelector('svg[role="img"],table')).length,lvl:it.every(e=>/· Level [123] ·/.test(e.querySelector('.dispute-meta').textContent)),
              scroll:document.documentElement.scrollWidth>window.innerWidth}}""")
            ok(g['n'] == len(figs) and sorted(g['ids']) == sorted(figs) and g['drawn'] == len(figs) and g['lvl'] and not g['scroll'],
               f'{tag}: the gallery shows every s4 figure ({g["n"]}/{len(figs)}), each drawn, labelled "Level n"')
            # Phase 2c: every question with a Phase 2b figure, in one practice set, drawn inside the screen with alt text
            ft = pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice');" + FIGSET); pg.wait_for_timeout(250)
            fc = pg.evaluate(FIGCARDS); n2b = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&%s.includes(q.fig.t)).length" % P2B)
            ok(len(ft) == n2b and n2b >= 40 and all(f_ and f_['w'] > 100 and f_['left'] >= -0.5 and f_['right'] <= w + 0.5 and f_['alt'] for f_ in fc) and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'),
               f'{tag}: the {n2b} Phase 2c figures (dot plot, column, sector, line, tree, two-way, Venn, circle, polygon, parallel, angpoint, rectilinear) drawn in a practice set, inside the screen, with alt text')
            if dev == 'phone320': pg.locator('#qc_0').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-2c-figure.png'))
            # Phase 2c: the new answer types as the student types them
            found = pg.evaluate(TYPESET % json.dumps([t_[0] for t_ in TYPED])); pg.wait_for_timeout(150); got = []
            REPLY = {'Give it as a fraction.': 'fraction', 'Give it as a mixed number.': 'mixed'}; nudges = []
            for i_, (_, typed, _) in enumerate(TYPED):
                cls = answer(pg, i_, typed); fb = pg.inner_text(f'#qf_{i_}').strip()
                near = 'correct' not in cls and 'wrong' not in cls
                got.append('simplest' if 'simplest form' in fb and near else REPLY[fb] if fb in REPLY and near else 'correct' if 'correct' in cls else 'wrong' if 'wrong' in cls else cls)
                if fb in REPLY:  # the reply on screen: inside the card at this width, no dispute link, not in the mistakes book
                    r_ = pg.evaluate(f"""(()=>{{const f=document.getElementById('qf_{i_}'),b=f.getBoundingClientRect();return{{vis:b.width>0&&b.left>=-0.5&&b.right<=innerWidth+0.5,disp:!!f.querySelector('.dispute-link'),near:f.classList.contains('near'),mis:!!mistakes[currentQuestions[{i_}].id]}}}})()""")
                    nudges.append(r_['vis'] and not r_['disp'] and r_['near'] and not r_['mis'])
                    if dev == 'phone320': pg.locator(f'#qc_{i_}').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-2c-reply-{REPLY[fb]}-{typed.replace("/", "_")}.png'))
            ok(all(found) and got == [t_[2] for t_ in TYPED], f'{tag}: Phase 2c answer types: "1 1/2" right and "3/2" and "1.5" get "Give it as a mixed number.", "0.45" gets "Give it as a fraction.", "24/36" gets the simplest-form reply, "Isosceles" right, "isoceles" wrong, "discrete numerical" right ({got})')
            ok(len(nudges) == 3 and all(nudges), f'{tag}: the fraction and mixed-number replies show inside the card, with no dispute link, and add nothing to the mistakes book ({nudges})')
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(100)
            # back to Year 9
            pg.evaluate('goHome()'); pg.wait_for_timeout(100); pg.click('#coursePick [data-course="y9"]'); pg.wait_for_function("ACTIVE.id==='y9'", timeout=5000); pg.wait_for_timeout(150); s = pg.evaluate(STATE)
            ok(s['h1'] == 'Year 9 Maths Review' and s['cards'] == y9cards and not s['groups'] and s['ability'] > 0 and s['label'].endswith('chapters complete') and s['greet'] == 'Hi there! Tap a chapter to review and practise.',
               f'{tag}: switched back: Year 9 as before')
            ok(pg.evaluate("localStorage.getItem('s4mistakes')!==null") and pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('y9mistakes')||'{}')).every(k=>!k.startsWith('s4-'))"),
               f'{tag}: the s4 wrong answer is in s4\'s own mistakes book, not Year 9\'s')
            # ---- the study plan's "Practise in Years 7–8" buttons (decision 7)
            plan = pg.evaluate(MADE_UP); pg.wait_for_timeout(150); st = pg.evaluate(PLAN)
            link = pg.evaluate('S4_LINK'); titles = link['titles']
            want = [(c_, f'Practise in Years 7–8: Unit {u_} {titles[str(u_)]}') for c_, r_, _ in plan if r_ in ('Weak', 'Developing') for u_ in link['map'].get(str(c_), [])]
            ok(st and [(b_[0], b_[1]) for b_ in st['btns']] == want and len(want) == 6 and all(b_[2] >= 44 for b_ in st['btns']),
               f'{tag}: Weak Ch 2 and Developing Ch 16 show {len(want)} "Practise in Years 7–8" buttons (Units 11, 6; 8, 12, 13, 7), each at least 44 px tall; no other chapter has one')
            ok(st['y8'] == [y_ for _, _, y_ in plan if y_] and st['items'] == 18, f'{tag}: the Year 8 pointer text is kept ({len(st["y8"])}) and the plan still lists 18 chapters')
            if dev == 'phone320': pg.locator('#studyPlan').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-plan-buttons.png'))
            html0 = st['html']; y9state = pg.evaluate(STATE)
            # a content file that fails to load: the error message, Year 9 stays open
            pg.route('**/content/s4.js*', lambda r: r.abort())
            pg.evaluate("delete courseLoads.s4;COURSES.find(c=>c.id==='s4').loaded=false")  # loaded earlier in this page: make it load again
            pg.locator('#studyPlan .ab-s4-btn').first.click(); pg.wait_for_timeout(600)
            ok(pg.evaluate("ACTIVE.id") == 'y9' and pg.inner_text('#courseMsg') == 'Could not load Years 7–8. Check the connection and try again.' and pg.locator('#homeView').is_visible(),
               f'{tag}: a failed load shows "Could not load Years 7–8 …" and Year 9 stays open')
            pg.unroute('**/content/s4.js*')
            btn = pg.locator('#studyPlan .ab-s4-btn').first; first_unit = int(btn.get_attribute('data-unit')); btn.click()
            pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_selector('#lessonView', state='visible'); pg.wait_for_timeout(150)
            ok(pg.inner_text('#lessonTitle') == titles[str(first_unit)] and pg.evaluate('currentChapter.id') == first_unit and pg.evaluate("document.querySelectorAll('#coursePick [data-course]').length") == len(chips_want),
               f'{tag}: tapping "Unit {first_unit}" switches to Years 7–8 and opens Unit {first_unit} {titles[str(first_unit)]}')
            pg.evaluate('goHome()'); pg.wait_for_timeout(100); pg.click('#coursePick [data-course="y9"]'); pg.wait_for_function("ACTIVE.id==='y9'", timeout=5000); pg.wait_for_timeout(150)
            s = pg.evaluate(STATE); st2 = pg.evaluate(PLAN)
            ok(s['h1'] == 'Year 9 Maths Review' and s['cards'] == y9state['cards'] and s['label'] == y9state['label'] and st2 and st2['html'] == html0 and pg.evaluate('abilityTests.length') == 1,
               f'{tag}: switching back shows Year 9 and the same study plan (unchanged HTML), the ability test result unchanged')
            ok(not errs, f'{tag}: no page errors (signed out)' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
            # ---------------- Phase 2c: saved s4 progress holding removed IDs (made up, signed out)
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme, timezone_id='Australia/Sydney'); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            pg.click('#coursePick [data-course="s4"]'); pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_timeout(150)
            gone_now = pg.evaluate("ids=>ids.filter(id=>QBYID.has(id))", REMOVED)
            live = pg.evaluate(SEED_REMOVED + "([%s,(q=>({id:q.id,ch:q.ch}))(CHBYID.get(18).questionPool[0])])" % json.dumps(REMOVED))
            pg.reload(); pg.wait_for_timeout(400)
            if pg.evaluate('ACTIVE.id') != 's4': pg.click('#coursePick [data-course="s4"]'); pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_timeout(150)
            rv = pg.evaluate("""(()=>{const r={book:bookEntries().map(([id])=>id),unit:bookEntries(18).map(([id])=>id)};renderHome();renderToday();
              openReview(null);r.review=currentQuestions.map(q=>q.id);goHome();openReview(18);r.review18=currentQuestions.map(q=>q.id);goHome();
              openChapter(CHBYID.get(18));switchTab('practice');r.practice=currentQuestions.length;goHome();openMe();r.me=document.body.innerText.length>0;goHome();
              saveProgress();r.saved=Object.keys(JSON.parse(localStorage.getItem('s4mistakes')||'{}'));return r;})()""")
            ok(not gone_now and rv['book'] == [live] and rv['unit'] == [live] and rv['review'] == [live] and rv['review18'] == [live] and rv['practice'] == 15 and rv['me'],
               f'{tag}: saved s4 progress with the removed IDs {", ".join(REMOVED)}: the mistakes book, Review mistakes and Unit 18 list only the live question; Today, practice and the stats page open')
            ok(not errs, f'{tag}: no page errors with removed IDs in saved progress' + (f' ({errs[:2]})' if errs else ''))
            if dev == 'phone320' and scheme == 'light':  # deliberate fault: the mistakes book without its live-question guard
                guard = "Object.entries(mistakes).filter(([id,m])=>QBYID.has(id)&&"
                guard2 = "Object.entries(mistakes).filter(([id,m])=>qShown(id)&&"   # y10-shell: the guard also hides Extension units
                ctx.route('**/index.html', lambda r: r.fulfill(response=r.fetch(), body=r.fetch().text().replace(guard, "Object.entries(mistakes).filter(([id,m])=>(1||QBYID.has(id))&&").replace(guard2, "Object.entries(mistakes).filter(([id,m])=>(1||qShown(id))&&")))
                pg.goto(url.rstrip('/') + '/index.html'); pg.wait_for_timeout(400)
                if pg.evaluate('ACTIVE.id') != 's4': pg.click('#coursePick [data-course="s4"]'); pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_timeout(150)
                bad = pg.evaluate("(()=>{try{return bookEntries().map(([id])=>id)}catch(e){return ['error']}})()")
                ok(bad != [live], f'deliberate fault (the mistakes book without its live-question guard): caught (it lists {bad})')
            ctx.close()
            # ---------------- signed in (fake Firebase)
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme, timezone_id='Australia/Sydney')
            ctx.add_init_script(INIT)
            ctx.route('**/firebase-app-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=FAKE))
            ctx.route('**/firebase-*-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body='') if 'app-compat' not in r.request.url else r.fallback())
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(url); pg.wait_for_timeout(700)
            today = pg.evaluate('sydneyDate()'); h0 = pg.evaluate('history[sydneyDate()]||0')
            legacy0 = pg.evaluate("JSON.stringify((window.__FB.docs.s2||{}).progress||{})")
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
            answer(pg, 0, pg.evaluate('currentQuestions[0].a'))
            pg.evaluate('goHome()'); pg.wait_for_timeout(100)
            n0 = pg.evaluate('window.__WRITES.length')
            pg.click('#coursePick [data-course="s4"]'); pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_timeout(300)
            pg.evaluate("openChapter(CHAPTERS[1]);switchTab('practice')"); pg.wait_for_timeout(150)
            answer(pg, 0, pg.evaluate('currentQuestions[0].a'))
            pg.evaluate("progress[3]=true;saveProgress()"); pg.wait_for_timeout(300)
            st = pg.evaluate("""()=>{const W=window.__WRITES,D=window.__FB.docs;return{after:W.slice(%d).map(x=>({id:x.id,keys:x.keys})),
              s4:D['s2/courses/s4']||null,y9:D['s2/courses/y9']||null,legacy:D.s2||{},h:history[sydneyDate()]||0,cloudH:((D.s2||{}).history||{})[sydneyDate()]||0}}""" % n0)
            s4w = [x for x in st['after'] if x['id'] == 's2/courses/s4']
            course_keys = {'progress', 'scores', 'disputes', 'mistakes', 'mastered', 'disputesRemoved', 'resetAt', 'abilityTests'}
            other = [x for x in st['after'] if x['id'] not in ('s2/courses/s4', 's2')]
            legacy_course = [k for x in st['after'] if x['id'] == 's2' for k in x['keys'] if k in course_keys]
            ok(s4w and st['s4'] and st['s4'].get('progress', {}).get('3') is True and not other and not legacy_course,
               f'{tag}: signed in, s4 progress goes to users/{{uid}}/courses/s4 only (no Year 9 course document, no legacy course field)')
            ok(json_eq := (pg.evaluate("JSON.stringify((window.__FB.docs.s2||{}).progress||{})") == legacy0) and '3' not in (st['y9'] or {}).get('progress', {}),
               f'{tag}: Year 9 progress (legacy fields and courses/y9) unchanged by s4')
            ok(st['h'] == h0 + 2 and st['cloudH'] == h0 + 2, f'{tag}: the daily goal counts first-try answers from both courses ({h0} → {st["h"]}, cloud {st["cloudH"]})')
            ok(not errs, f'{tag}: no page errors (signed in)' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
