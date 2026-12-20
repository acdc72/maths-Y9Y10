"""Browser checks for the Year 10 course (PR "y10-shell") on 320 px, iPhone, iPad and laptop, light and dark: the picker shows
Year 10 after Year 9; its home page (4 units, no ability test or mock test card); a question answered right and one wrong in
Unit 1; each of the 4 practice pages and the 12 Summary cards (expanded) fit the screen (no sideways scroll, no number or surd split
over two lines); the Me page has no Extension section for Year 10; with the TEST-ONLY fixture unit (tests/fixtures/y10-ext-unit.js,
added to the course by this test, never by index.html) the Me section shows and works (Off: the unit is hidden; On: it is the last unit, marked
"Extension").
Usage: python y10_ui.py [url] [screenshots_dir]"""
import os, sys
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
  ability:document.getElementById('abilitySlot').innerHTML.trim().length,mock:(document.getElementById('mockSlot')||{innerHTML:''}).innerHTML.trim().length,
  label:document.getElementById('progressLabel').textContent,scroll:document.documentElement.scrollWidth>window.innerWidth})"""
# a number, a dollar amount or a surd split over two lines (the text of #tabPractice and #tabSummary, found with a Range per match)
SPLIT = """()=>{const out=[];const re=/√\\s*\\d+|\\$?\\d[\\d.,]*\\d%?|\\d/g;
  for(const root of document.querySelectorAll('#tabPractice .q-text, #tabPractice .q-hint, #tabSummary .concept-body, #tabSummary .concept-header')){
    if(!root.offsetParent)continue;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
    while(n=w.nextNode()){let m;re.lastIndex=0;while(m=re.exec(n.nodeValue)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);
      const tops=new Set([...r.getClientRects()].map(x=>Math.round(x.top)));if(tops.size>1)out.push(m[0]);}}}
  return out;}"""
WIDE = """()=>[...document.querySelectorAll('#tabPractice .q-card, #tabSummary .concept-card')].filter(c=>c.offsetParent&&(c.scrollWidth>c.clientWidth+1||c.getBoundingClientRect().right>window.innerWidth+1)).length"""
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
            ok(s['h1'] == 'Year 10 Maths' and s['title'] == 'Year 10 Maths' and s['logo'] == '📐 Year 10' and len(s['cards']) == 4 and s['label'] == '0 / 4 units complete' and s['ability'] == 0 and s['mock'] == 0
               and [c['on'] for c in s['chips']] == ['false', 'false', 'false', 'false', 'true'] and not s['scroll'],
               f'{tag}: Year 10 home: title, 4 units, "0 / 4 units complete", no ability test or mock test card, no sideways scroll')
            ok(all('undefined' not in c and 'extension' not in c.lower() for c in s['cards']) and s['cards'][0].lower().startswith('unit 1 consumer arithmetic') and s['cards'][3].lower().startswith('unit 4 lines and linear equations'),
               f'{tag}: the 4 unit cards ({"; ".join(s["cards"])})')
            if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-home.png'), full_page=True)
            # Unit 1: one question right, one wrong
            pg.evaluate('openChapter(CHAPTERS[0]);switchTab("practice")'); pg.wait_for_timeout(200)
            n = pg.evaluate("document.querySelectorAll('#tabPractice .q-card').length"); txt = pg.inner_text('#tabPractice')
            ok(n == 15 and 'Q1 · Section A' in txt and 'Section D' in txt and 'Level' not in txt.split('Section')[0], f'{tag}: Unit 1 practice: 15 questions, Section A to D labels')
            right = pg.evaluate("currentQuestions[0].a"); c1 = answer(pg, 0, right); c2 = answer(pg, 1, 'zzz')
            ok('correct' in c1 and 'wrong' in c2, f'{tag}: Unit 1: "{right}" is marked right, "zzz" is marked wrong ({c1} / {c2})')
            # every unit: practice page and cards fit, nothing split
            for u in range(4):
                pg.evaluate(f'openChapter(CHAPTERS[{u}]);switchTab("summary")'); pg.wait_for_timeout(120)
                pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").forEach((c,i)=>{if(!c.classList.contains("open"))toggleConcept(i)})'); pg.wait_for_timeout(120)
                wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                k = pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").length')
                ok(k == 3 and not wide and not split and not sc, f'{tag}: Unit {u+1} Summary: 3 cards expanded, nothing wider than the screen, no number or surd split{" " + str(split[:3]) if split else ""}')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-unit{u+1}-cards.png'), full_page=True)
                pg.evaluate('switchTab("practice")'); pg.wait_for_timeout(120)
                if u == 0: answer(pg, 0, pg.evaluate("currentQuestions[0].a"))
                wide = pg.evaluate(WIDE); split = pg.evaluate(SPLIT); sc = pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
                ok(not wide and not split and not sc, f'{tag}: Unit {u+1} practice: nothing wider than the screen, no number or surd split, no sideways scroll{" " + str(split[:3]) if split else ""}')
                if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-unit{u+1}-practice.png'), full_page=True)
            # a wrong fraction answer is shown in full (Unit 4, Q1 gradient: -2/5)
            pg.evaluate('openChapter(CHAPTERS[3]);switchTab("practice")'); pg.wait_for_timeout(150)
            idx = pg.evaluate("currentQuestions.findIndex(q=>q.a==='−2/5')")
            if idx >= 0:
                answer(pg, idx, '5'); pg.evaluate(f'showHint({idx})'); pg.wait_for_timeout(80); wide = pg.evaluate(WIDE)
                ok(not wide and '−2/5' in pg.inner_text(f'#qh_{idx}') and not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: after a wrong answer the hint shows the fraction −2/5 in full, inside the card')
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
            ok(len(s['cards']) == 4 and s['label'] == '0 / 4 units complete', f'{tag}: switch Off: the Extension unit is hidden (4 units)')
            pg.evaluate('openMe()'); pg.click('#extChips button:nth-child(1)'); pg.wait_for_timeout(120)
            ok(pg.get_attribute('#extChips button:nth-child(1)', 'aria-pressed') == 'true' and pg.evaluate('extOn') is True, f'{tag}: tapping On turns it on')
            if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-me-on.png'), full_page=True)
            pg.evaluate('goHome()'); s = pg.evaluate(STATE)
            ok(len(s['cards']) == 5 and s['cards'][4].lower().startswith('unit 99 · extension') and 'extension: fixture stretch' in s['cards'][4].lower() and s['label'] == '0 / 5 units complete' and not s['scroll'],
               f'{tag}: switch On: the Extension unit is the last card, marked "Extension"')
            if shot: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-home-ext.png'), full_page=True)
            # an open Extension unit page goes back to Home when the switch is turned off (here from the page's own state)
            pg.evaluate('openChapter(CHAPTERS[4])'); pg.wait_for_timeout(100); opened = pg.evaluate("document.getElementById('lessonView').style.display")
            pg.evaluate('setExtOn(false)'); pg.wait_for_timeout(100)
            ok(opened == 'block' and pg.evaluate("document.getElementById('lessonView').style.display") == 'none' and pg.evaluate("document.getElementById('homeView').style.display") != 'none',
               f'{tag}: turned off while the Extension unit is open: back to Home')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
