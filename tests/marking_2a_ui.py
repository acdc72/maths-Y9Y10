"""Browser checks for Phase 2a (docs/marking-2a.md) on 320 px, iPhone, iPad and laptop, light and dark, with the TEST-ONLY
fixture course tests/fixtures/fx-marking.js (one question of each new answer type; added to COURSES by this test, never by
index.html): the multiple-choice buttons (5 buttons A-E, at least 44 px, the option text beside each letter, screen-reader
names, no text box, the hint before the tap, the first tap counts, no "I think my answer is right", keys A-E), the
simplest-form message (not a mistake), the am/pm nudge at 320 px, and a word, a time and a mixed-number answer typed in.
Usage: python marking_2a_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FXM = "{id:'fxm',title:'Fixture Marking',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-marking.js',version:'test',unitWord:'units'}"
IDX = "k=>currentQuestions.findIndex(q=>k==='mc'?!!q.mc:k==='simplest'?!!q.simplest:k==='mixed'?!!q.mixed:q.kind===k)"
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
with sync_playwright() as p:
    b = p.chromium.launch()
    has = None
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            if has is None:
                has = pg.evaluate("typeof markAnswer==='function'")
                if not has:  # --live tests main before Phase 2a
                    ok(True, 'this page has no Phase 2a marking yet (main before Phase 2a): nothing to check'); ctx.close(); break
            pg.evaluate(f'COURSES.push({FXM});renderHome()')
            pg.evaluate("switchCourse('fxm')"); pg.wait_for_function("ACTIVE.id==='fxm'", timeout=5000)
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
            i = pg.evaluate(f"({IDX})('mc')"); card = pg.locator(f'#qc_{i}')
            btns = card.locator('.mc-btn')
            boxes = [btns.nth(k).bounding_box() for k in range(btns.count())]
            ok(btns.count() == 5 and all(bx['height'] >= 44 and bx['width'] >= 44 for bx in boxes), f'{tag}: MC: 5 buttons, each at least 44 × 44 px ({min(bx["height"] for bx in boxes):.0f} px high)')
            lay = card.evaluate("""c=>[...c.querySelectorAll('.mc-btn')].map(b=>{const l=b.querySelector('.mc-l').getBoundingClientRect(),t=b.querySelector('.mc-t').getBoundingClientRect(),r=b.getBoundingClientRect();
              return{l:b.querySelector('.mc-l').textContent,t:b.querySelector('.mc-t').textContent,beside:t.left>=l.right-1&&t.top<l.bottom&&t.bottom>l.top,inside:r.right<=innerWidth}})""")
            ok([x['l'] for x in lay] == list('ABCDE') and [x['t'] for x in lay] == ['21', '27', '29', '33', '39'] and all(x['beside'] and x['inside'] for x in lay),
               f'{tag}: MC: labels A-E, the option text beside each letter, all on screen')
            names = [pg.get_by_role('button', name=f'{L}: {t}', exact=True).count() for L, t in zip('ABCDE', ['21', '27', '29', '33', '39'])]
            grp = card.get_by_role('group').count()
            ok(names == [1] * 5 and grp == 1, f'{tag}: MC: screen readers read "A: 21" … "E: 39", in a group named by the question')
            ok(card.locator('.q-input').count() == 0 and card.locator('.hint-btn').is_visible(), f'{tag}: MC: no text box; the hint button is there before the tap')
            if dev in ('phone320', 'iphone'): card.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-mc-card.png'))
            # a wrong first tap is the answer; a second tap does nothing
            card.locator('.mc-btn[data-l="A"]').click(); pg.wait_for_timeout(50)
            st = pg.evaluate(f"({{s:scores[{i}],m:!!mistakes[currentQuestions[{i}].id],dis:[...document.querySelectorAll('#qc_{i} .mc-btn')].every(b=>b.disabled),fb:document.getElementById('qf_{i}').textContent,disp:document.querySelectorAll('#qc_{i} .dispute-link').length,pr:document.getElementById('mc_{i}_A').getAttribute('aria-pressed')}})")
            ok(st['s'] is False and st['m'] and st['dis'] and st['fb'].startswith('❌') and st['disp'] == 0 and st['pr'] == 'true',
               f'{tag}: MC: a wrong first tap: wrong feedback, mistakes book, all buttons locked, no "I think my answer is right"')
            card.locator('.mc-btn[data-l="C"]').click(force=True); pg.evaluate(f"checkChoice({i},'C')"); pg.wait_for_timeout(50)
            ok(pg.evaluate(f"scores[{i}]===false&&!(history[sydneyDate()]>0)"), f'{tag}: MC: a second tap (even the right one) changes nothing')
            if dev in ('phone320', 'iphone'): card.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-mc-wrong.png'))
            # new set: keys A-E (the right one, first try, no hint, counts for today)
            pg.evaluate('buildQuestions()'); card = pg.locator(f'#qc_{i}')
            card.locator('.mc-btn[data-l="A"]').focus(); pg.keyboard.press('c'); pg.wait_for_timeout(50)
            st = pg.evaluate(f"({{s:scores[{i}],today:history[sydneyDate()]||0,fb:document.getElementById('qf_{i}').textContent}})")
            ok(st['s'] is True and st['today'] == 1 and st['fb'] == '✅ Correct!', f'{tag}: MC: key C picks C: right, first try, counts for today')
            # hint before the tap
            pg.evaluate('buildQuestions()'); card = pg.locator(f'#qc_{i}'); card.locator('.hint-btn').click(); card.locator('.mc-btn[data-l="C"]').click(); pg.wait_for_timeout(50)
            st = pg.evaluate(f"({{s:scores[{i}],today:history[sydneyDate()]||0,hint:document.getElementById('qh_{i}').classList.contains('show')}})")
            ok(st['s'] is True and st['today'] == 1 and st['hint'], f'{tag}: MC: the hint opens before the tap; a right tap after it does not count for today')
            # simplest form, then the typed answer types
            pg.evaluate('buildQuestions()')
            j = pg.evaluate(f"({IDX})('simplest')"); pg.fill(f'#qi_{j}', '6/8'); pg.press(f'#qi_{j}', 'Enter'); pg.wait_for_timeout(50)
            st = pg.evaluate(f"({{fb:document.getElementById('qf_{j}').textContent,vis:document.getElementById('qf_{j}').offsetHeight>0,m:!!mistakes[currentQuestions[{j}].id],s:scores[{j}],disp:document.querySelectorAll('#qc_{j} .dispute-link').length}})")
            ok(st['fb'] == 'Correct value, but give it in simplest form.' and st['vis'] and not st['m'] and st['s'] is None and st['disp'] == 0,
               f'{tag}: simplest: "6/8" shows "Correct value, but give it in simplest form." (not a mistake, no dispute link)')
            if dev in ('phone320', 'iphone'): pg.locator(f'#qc_{j}').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-simplest.png'))
            pg.fill(f'#qi_{j}', '3/4'); pg.press(f'#qi_{j}', 'Enter'); pg.wait_for_timeout(50)
            ok(pg.evaluate(f'scores[{j}]===true'), f'{tag}: simplest: then "3/4" is right')
            if dev == 'phone320':  # the am/pm nudge (320 px, light and dark)
                t = pg.evaluate(f"({IDX})('time')"); pg.fill(f'#qi_{t}', '8.35'); pg.press(f'#qi_{t}', 'Enter'); pg.wait_for_timeout(50)
                st = pg.evaluate(f"({{fb:document.getElementById('qf_{t}').textContent,vis:document.getElementById('qf_{t}').offsetHeight>0,m:!!mistakes[currentQuestions[{t}].id],s:scores[{t}],disp:document.querySelectorAll('#qc_{t} .dispute-link').length}})")
                ok(st['fb'] == 'Add am or pm.' and st['vis'] and not st['m'] and st['s'] is None and st['disp'] == 0,
                   f'{tag}: time: "8.35" for 8:35 pm shows "Add am or pm." (not a mistake, no dispute link)')
                pg.locator(f'#qc_{t}').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-ampm.png'))
            typed = {}
            for k, v in [('word', 'Category.'), ('time', '20:35'), ('mixed', '1 1/2')]:
                x = pg.evaluate(f"({IDX})('{k}')"); pg.fill(f'#qi_{x}', v); pg.press(f'#qi_{x}', 'Enter'); pg.wait_for_timeout(30); typed[k] = pg.evaluate(f'scores[{x}]')
            ok(typed == {'word': True, 'time': True, 'mixed': True}, f'{tag}: typed: "Category." (word), "20:35" for 8:35 pm (time), "1 1/2" (mixed) are right')
            ok(not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
