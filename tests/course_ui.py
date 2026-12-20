"""Browser checks for the course layer (docs/courses-design.md 2.6, Phase 0b) on 320 px, iPhone, iPad and laptop, light
and dark: with one ready course (Year 9; s4 is switched off on the test page) there is no picker and the title is unchanged; with the TEST-ONLY fixture course
(tests/fixtures/fx-course.js, added to COURSES by this test, never by index.html) the picker shows both courses,
switching loads the course (its title, units, level names, no ability test card), switching back restores Year 9,
and a missing course file shows an error and keeps the current course.
Usage: python course_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FX = "{id:'fx',title:'Fixture Course',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-course.js',version:'test',unitWord:'units'}"
STATE = """()=>({h1:document.getElementById('homeTitle')?.textContent,title:document.title,logo:document.querySelector('.nav-logo').innerText.trim(),
  chips:[...document.querySelectorAll('#coursePick [data-course]')].map(b=>({id:b.dataset.course,on:b.getAttribute('aria-pressed'),r:b.getBoundingClientRect().right,w:b.getBoundingClientRect().width})),
  cards:document.querySelectorAll('#chapterGrid .chapter-card').length,ability:document.getElementById('abilitySlot').innerHTML.trim().length,
  label:document.getElementById('progressLabel').textContent,msg:(document.getElementById('courseMsg')||{}).textContent||'',
  scroll:document.documentElement.scrollWidth>window.innerWidth})"""
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
with sync_playwright() as p:
    b = p.chromium.launch()
    has = None
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'missing.js' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
            if has is None:
                has = pg.evaluate("typeof COURSES!=='undefined'")
                if not has:  # --live tests main, which has no course layer yet
                    ok(True, 'this page has no course layer yet (main before Phase 0b): nothing to check'); break
            # Phase 0b checks on a Year 9 only app: s4 is switched off on this page only (tests/s4_ui.py tests it)
            pg.evaluate("(COURSES.find(c=>c.id==='s4')||{}).ready=false;(COURSES.find(c=>c.id==='s2')||{}).ready=false;(COURSES.find(c=>c.id==='s3')||{}).ready=false;(COURSES.find(c=>c.id==='y10')||{}).ready=false;renderHome()")   # Phase 3a-3: s2 too (tests/s2_ui.py tests it); Phase 3b-3: s3 (tests/s3_ui.py)
            s = pg.evaluate(STATE)
            ok(not s['chips'] and s['h1'] == 'Year 9 Maths Review' and s['title'] == 'Year 9 Maths Review' and s['logo'] == '📐 Year 9 Review',
               f'{tag}: one ready course: no picker, same title, heading and logo')
            ok(s['ability'] > 0 and s['label'].endswith('chapters complete'), f'{tag}: Year 9 home as before (ability test card, "chapters complete")')
            # the fixture course
            pg.evaluate(f'COURSES.push({FX});renderHome()'); s = pg.evaluate(STATE)
            ok([c['id'] for c in s['chips']] == ['y9', 'fx'] and s['chips'][0]['on'] == 'true' and all(c['r'] <= w for c in s['chips']) and not s['scroll'],
               f'{tag}: two ready courses: the picker shows both (Year 9 pressed), on screen, no sideways scroll')
            if dev in ('phone320', 'iphone'): pg.locator('#homeView .home-header').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-course-picker.png'))
            pg.click('#coursePick [data-course="fx"]'); pg.wait_for_function("ACTIVE.id==='fx'", timeout=5000); pg.wait_for_timeout(150); s = pg.evaluate(STATE)
            ok(s['h1'] == 'Fixture Course' and s['title'] == 'Fixture Course' and s['logo'] == '📐 Fixture' and s['cards'] == 2 and s['ability'] == 0 and s['label'] == '0 / 2 units complete',
               f'{tag}: switched: the fixture course\'s title, 2 units, no ability test card')
            ok([c['on'] for c in s['chips']] == ['false', 'true'], f'{tag}: switched: the Fixture chip is pressed')
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
            txt = pg.inner_text('body')
            ok('level 1 — fixture basics' in txt.lower() and 'level 2 — fixture steps' in txt.lower() and 'Q1 · Level 1' in txt and 'Section' not in txt,
               f'{tag}: the practice set uses the course\'s level names and labels (Q1 · Level 1)')
            if dev in ('phone320', 'iphone'): pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-course-practice.png'))
            pg.evaluate('goHome()'); pg.click('#coursePick [data-course="y9"]'); pg.wait_for_function("ACTIVE.id==='y9'", timeout=5000); pg.wait_for_timeout(150); s = pg.evaluate(STATE)
            ok(s['h1'] == 'Year 9 Maths Review' and s['cards'] == pg.evaluate('Y9_CHAPTERS.length') and s['ability'] > 0 and s['logo'] == '📐 Year 9 Review', f'{tag}: switched back: Year 9 as before')
            # a missing course file
            pg.evaluate("COURSES.push({id:'zz',title:'Missing Course',navTitle:'Missing',short:'Missing',ready:true,file:'tests/fixtures/missing.js',version:'x',unitWord:'units'});renderHome()")
            pg.click('#coursePick [data-course="zz"]'); pg.wait_for_function("/Could not load/.test((document.getElementById('courseMsg')||{}).textContent||'')", timeout=5000); s = pg.evaluate(STATE)
            ok('Could not load Missing' in s['msg'] and s['h1'] == 'Year 9 Maths Review', f'{tag}: a missing course file: an error message, Year 9 stays open')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
