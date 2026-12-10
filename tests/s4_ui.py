"""Browser checks for the Stage 4 course, Phase 1a (docs/courses-design.md 2.12), on 320 px, iPhone, iPad and laptop, light
and dark. Signed out: the picker shows Year 9 and Years 7–8; switching loads s4 (the Year 7 group, 10 unit cards); a
practice set of 6 L1 + 5 L2 + 4 L3 labelled "Level 1/2/3"; the Summary cards; every s4 figure in the gallery; a right
and a wrong answer; switching back to Year 9 changes nothing. Signed in (fake Firebase, made-up student): s4 progress
goes to users/{uid}/courses/s4 only, and the daily goal counts first-try answers from both courses.
Screenshots (tests/output, not committed): the picker, an s4 practice set and an s4 Summary card at 320 px, light and dark.
Usage: python s4_ui.py [url] [screenshots_dir]"""
import ast, os, sys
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

def s4_figs(pg):
    return pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).map(q=>q.id)")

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
            ok([(c['id'], c['t'], c['on']) for c in s['chips']] == [('y9', 'Year 9', 'true'), ('s4', 'Years 7–8', 'false')] and all(c['r'] <= w for c in s['chips']) and not s['scroll'],
               f'{tag}: the picker shows Year 9 (pressed) and Years 7–8, on screen, no sideways scroll')
            ok(s['h1'] == 'Year 9 Maths Review' and not s['groups'] and s['ability'] > 0 and s['greet'] == 'Hi there! Tap a chapter to review and practise.', f'{tag}: Year 9 home as before (no year heading, ability test card, "Tap a chapter …")')
            y9cards = s['cards']
            if dev == 'phone320': pg.locator('#homeView .home-header').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s4-picker.png'))
            pg.click('#coursePick [data-course="s4"]'); pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_timeout(200); s = pg.evaluate(STATE)
            ok(s['h1'] == 'Years 7–8 Review' and s['title'] == 'Years 7–8 Review' and s['groups'] == ['Year 7'] and s['cards'] == 10 and s['ability'] == 0
               and s['label'] == '0 / 10 units complete' and [c['on'] for c in s['chips']] == ['false', 'true'] and not s['scroll'],
               f'{tag}: switched to s4: its title, the Year 7 group, 10 unit cards, no ability test card')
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
            qa = pg.evaluate("currentQuestions.map(q=>q.a)")
            ok('correct' in answer(pg, 0, qa[0]), f'{tag}: a right answer is marked right ({qa[0]})')
            wrong = '12345'
            ok('wrong' in answer(pg, 1, wrong), f'{tag}: a wrong answer is marked wrong')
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
            # back to Year 9
            pg.evaluate('goHome()'); pg.wait_for_timeout(100); pg.click('#coursePick [data-course="y9"]'); pg.wait_for_function("ACTIVE.id==='y9'", timeout=5000); pg.wait_for_timeout(150); s = pg.evaluate(STATE)
            ok(s['h1'] == 'Year 9 Maths Review' and s['cards'] == y9cards and not s['groups'] and s['ability'] > 0 and s['label'].endswith('chapters complete') and s['greet'] == 'Hi there! Tap a chapter to review and practise.',
               f'{tag}: switched back: Year 9 as before')
            ok(pg.evaluate("localStorage.getItem('s4mistakes')!==null") and pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('y9mistakes')||'{}')).every(k=>!k.startsWith('s4-'))"),
               f'{tag}: the s4 wrong answer is in s4\'s own mistakes book, not Year 9\'s')
            ok(not errs, f'{tag}: no page errors (signed out)' + (f' ({errs[:2]})' if errs else ''))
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
