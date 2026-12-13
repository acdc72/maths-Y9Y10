"""Browser checks for the Stage 2 course, Phases 3a-1 and 3a-2 (docs/courses-design.md section 3), on 320 px, iPhone,
iPad and laptop, light and dark, signed out:
  - s2 is hidden (ready: false): the picker shows only Year 9 and Years 7–8; switchCourse('s2') is refused; a saved
    courseCurrent of s2 does not open it; Year 9 unit cards show no year line;
  - opened directly, as the tests open the fixture courses (ready set true in this page only): its title, 16 unit cards
    with no "Year" headings, each card showing its year ("Year 3", "Year 4" or "Years 3–4"), "0 / 16 units complete";
  - a practice set of 6 L1 + 5 L2 + 4 L3 labelled "Level 1/2/3"; every L3 card has 5 tap buttons A–E (at least 44 px
    tall) and no text box; the first tap answers and locks all five buttons (a right tap, a wrong tap, a second tap that
    changes nothing); the keys A–E answer; a typed answer as a student types it (4,307 for 4 307; .7 for 0.7; Phase 3a-2:
    3 / 4, 1 and 3/4, 35cm, 12 cm2, c4), and 7/4 for a mixed number gets the "Give it as a mixed number" reply; PR #32
    review: "100 mm" for 100 cm is wrong with "Check the unit." (strictUnits);
  - no maths keypad and no "Tip: you can also type …" line (keypad: false) in Practice and in Review mistakes, where the
    answer box and Check still work (PR #31 review);
  - the hint opens with its worked steps on separate lines; the Summary cards (worked example, common mistake);
  - every s2 figure (number lines, fraction models, grid maps, angles, clocks, polygons, squares) inside the screen with
    alt text; the gallery shows every s2 figure;
  - no sideways scroll, no page errors; switching back to Year 9 changes nothing.
Screenshots at 320 px, light and dark (tests/output, not committed): the s2 home, a practice set, a multiple-choice card
after a tap, a hint, a Summary card, and every s2 figure in its card (s2-fig-<id>).
Usage: python s2_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

STATE = """()=>({h1:document.getElementById('homeTitle')?.textContent,title:document.title,
  chips:[...document.querySelectorAll('#coursePick [data-course]')].map(b=>b.dataset.course),
  groups:[...document.querySelectorAll('#chapterGrid .unit-group')].map(g=>g.textContent),cards:document.querySelectorAll('#chapterGrid .chapter-card').length,
  years:[...document.querySelectorAll('#chapterGrid .chapter-card')].map(c=>(c.querySelector('.card-year')||{}).textContent||null),
  label:document.getElementById('progressLabel').textContent,scroll:document.documentElement.scrollWidth>window.innerWidth})"""
MC = """(i)=>{const c=document.getElementById('qc_'+i),bs=[...c.querySelectorAll('.mc-btn')];return{n:bs.length,ls:bs.map(b=>b.dataset.l).join(''),
  dis:bs.filter(b=>b.disabled).length,h:Math.min(...bs.map(b=>b.getBoundingClientRect().height)),input:!!c.querySelector('input'),cls:c.className,
  fb:(document.getElementById('qf_'+i)||{}).textContent||'',pressed:bs.filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.l).join('')}}"""
NOSCROLL = 'document.documentElement.scrollWidth<=window.innerWidth'
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]

with sync_playwright() as p:
    b = p.chromium.launch(); has = None
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme, timezone_id='Australia/Sydney'); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
            pg.goto(url); pg.evaluate("localStorage.clear();localStorage.setItem('courseCurrent','s2')"); pg.reload(); pg.wait_for_timeout(500)
            if has is None:
                has = pg.evaluate("typeof COURSES!=='undefined'&&!!COURSES.find(c=>c.id==='s2')")
                if not has:  # --live tests main before Phase 3a-1
                    ok(True, 'this page has no s2 course yet (main before Phase 3a-1): nothing to check'); ctx.close(); break
            # ---- hidden
            s = pg.evaluate(STATE)
            ok(pg.evaluate("ACTIVE.id") == 'y9' and s['chips'] == ['y9', 's4'] and s['h1'] == 'Year 9 Maths Review',
               f'{tag}: s2 is hidden: a saved courseCurrent of s2 opens Year 9, and the picker shows only Year 9 and Years 7–8')
            ok(all(y_ is None for y_ in s['years']) and not s['scroll'], f'{tag}: Year 9 unit cards show no year line')
            ok(pg.evaluate("switchCourse('s2')") is False and pg.evaluate("ACTIVE.id") == 'y9', f"{tag}: switchCourse('s2') is refused and Year 9 stays open")
            # ---- opened directly (test only)
            pg.evaluate("COURSES.find(c=>c.id==='s2').ready=true;switchCourse('s2')"); pg.wait_for_function("ACTIVE.id==='s2'", timeout=8000); pg.wait_for_timeout(200)
            s = pg.evaluate(STATE); parts = pg.evaluate("CHAPTERS.map(u=>u.year)")
            ok(s['h1'] == 'Years 3–4 Review' and s['title'] == 'Years 3–4 Review' and s['cards'] == 16 and not s['groups'] and s['label'] == '0 / 16 units complete' and not s['scroll'],
               f'{tag}: s2 opened directly: its title, 16 unit cards, no "Year" headings, "0 / 16 units complete"')
            ok(s['years'] == parts and parts == ['Year 3', 'Year 4', 'Year 4', 'Year 3', 'Year 4', 'Year 3', 'Year 4', 'Year 4',
                                                 'Year 3', 'Year 4', 'Years 3–4', 'Year 4', 'Years 3–4', 'Year 3', 'Years 3–4', 'Years 3–4'],
               f'{tag}: each unit card shows its year ({", ".join(s["years"])})')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-home.png'))
            # ---- practice
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            lv = pg.evaluate("currentQuestions.map(q=>q.s).join()"); txt = pg.inner_text('#tabPractice')
            ok(lv == ','.join(['L1'] * 6 + ['L2'] * 5 + ['L3'] * 4) and 'Q1 · Level 1' in txt and 'Level 3' in txt and 'Section' not in txt and pg.evaluate(NOSCROLL),
               f'{tag}: the practice set is 6 L1 + 5 L2 + 4 L3, labelled "Level 1/2/3", no sideways scroll')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-practice.png'))
            cards = [pg.evaluate(MC, i) for i in range(11, 15)]
            ok(all(c_['n'] == 5 and c_['ls'] == 'ABCDE' and c_['dis'] == 0 and c_['h'] >= 44 and not c_['input'] for c_ in cards),
               f'{tag}: every L3 card has 5 tap buttons A–E, at least 44 px tall ({min(c_["h"] for c_ in cards):.0f}), no text box')
            keys = pg.evaluate("currentQuestions.slice(11).map(q=>q.a)")
            pg.click(f'#mc_11_{keys[0]}'); pg.wait_for_timeout(80); c_ = pg.evaluate(MC, 11)
            ok('correct' in c_['cls'] and c_['dis'] == 5 and c_['pressed'] == keys[0] and 'Correct' in c_['fb'], f'{tag}: a right tap ({keys[0]}) is marked right and locks all five buttons')
            if dev == 'phone320': pg.locator('#qc_11').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-mc-right.png'))
            wl = next(L_ for L_ in 'ABCDE' if L_ != keys[1])
            pg.click(f'#mc_12_{wl}'); pg.wait_for_timeout(80); c1 = pg.evaluate(MC, 12)
            pg.click(f'#mc_12_{keys[1]}', force=True); pg.wait_for_timeout(80); c2 = pg.evaluate(MC, 12)
            ok('wrong' in c1['cls'] and c1['dis'] == 5 and c1['pressed'] == wl and c2['cls'] == c1['cls'] and c2['pressed'] == wl and pg.evaluate("!!mistakes[currentQuestions[12].id]"),
               f'{tag}: a wrong tap ({wl}) is marked wrong, locks all five buttons and goes in the mistakes book; a second tap changes nothing')
            if dev == 'phone320': pg.locator('#qc_12').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-mc-wrong.png'))
            pg.focus('#mc_13_A'); pg.keyboard.press(keys[2].lower()); pg.wait_for_timeout(80); c_ = pg.evaluate(MC, 13)
            ok('correct' in c_['cls'] and c_['dis'] == 5 and c_['pressed'] == keys[2], f'{tag}: pressing the key "{keys[2].lower()}" answers the card (right, all buttons locked)')
            # typed answers as a student types them
            tq = pg.evaluate("""(()=>{const t=CHAPTERS.flatMap(u=>u.questionPool);const big=t.find(q=>/\\d\\u202f\\d{3}$/.test(q.a)&&!q.mc),dec=t.find(q=>/^0\\.\\d+$/.test(q.a)),mon=t.find(q=>/^\\$\\d+\\.\\d\\d$/.test(q.a));
              const fr=t.find(q=>/^\\d+\\/\\d+$/.test(q.a)&&!q.mc),mx=t.find(q=>q.form==='mixed'),ln=t.find(q=>/^\\d+ cm$/.test(q.a)),ar=t.find(q=>/ cm²$/.test(q.a)),ce=t.find(q=>/^[A-H]\\d$/.test(q.a)&&!q.mc);
              currentQuestions=[big,dec,mon,fr,mx,ln,ar,ce,mx,ln];buildQuestions();return [big.a,dec.a,mon.a,fr.a,mx.a,ln.a,ar.a,ce.a]})()"""); pg.wait_for_timeout(120)
            mw, mf = tq[4].split(' '); mn, md = map(int, mf.split('/'))
            forms = [tq[0].replace('\u202f', ','), tq[1][1:], tq[2][1:], tq[3].replace('/', ' / '), f'{mw} and {mf}', tq[5].replace(' ', ''),
                     tq[6].replace('²', '2'), tq[7].lower()]
            got = []
            for i_, f_ in enumerate(forms):
                pg.fill(f'#qi_{i_}', f_); pg.press(f'#qi_{i_}', 'Enter'); pg.wait_for_timeout(60); got.append('correct' in pg.evaluate(f"document.getElementById('qc_{i_}').className"))
            ok(all(got), f'{tag}: typed forms are right: ' + ', '.join(f'"{f_}" for {a_}' for f_, a_ in zip(forms, tq)))
            imp = f'{int(mw) * md + mn}/{md}'; pg.fill('#qi_8', imp); pg.press('#qi_8', 'Enter'); pg.wait_for_timeout(60)
            nd = pg.evaluate("(()=>({fb:document.getElementById('qf_8').textContent,cls:document.getElementById('qc_8').className,mis:Object.keys(mistakes).length}))()")
            ok('mixed number' in nd['fb'] and 'correct' not in nd['cls'] and 'wrong' not in nd['cls'], f'{tag}: "{imp}" for a mixed number gets the reply "{nd["fb"]}" (not right, not a mistake)')
            # PR #32 review: strictUnits: the right number with the wrong unit is wrong, with "Check the unit."
            wu = tq[5].replace(' cm', ' mm'); pg.fill('#qi_9', wu); pg.press('#qi_9', 'Enter'); pg.wait_for_timeout(60)
            nu = pg.evaluate("(()=>({fb:document.getElementById('qf_9').textContent,cls:document.getElementById('qc_9').className,mis:!!mistakes[currentQuestions[9].id]}))()")
            ok('Check the unit.' in nu['fb'] and 'wrong' in nu['cls'] and nu['mis'], f'{tag}: "{wu}" for {tq[5]} is wrong with the reply "{nu["fb"][:40]}" and goes in the mistakes book')
            if dev == 'phone320': pg.locator('#qc_9').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-check-unit.png'))
            # PR #31 review: no maths keypad and no "Tip: …" line in s2 (keypad: false); the answer box and Check still work,
            # in Practice and in Review mistakes
            KP = "(()=>{const t=document.getElementById('tabPractice');return{bar:t.querySelectorAll('.sym-bar,.sym-btn').length,tip:[...t.querySelectorAll('.sym-tip')].filter(e=>/you can also type/.test(e.textContent)).length,tipText:/you can also type/.test(t.textContent),inputs:t.querySelectorAll('.q-input').length,checks:t.querySelectorAll('.q-submit').length}})()"
            kp = pg.evaluate(KP)
            ok(kp['bar'] == 0 and kp['tip'] == 0 and not kp['tipText'] and kp['inputs'] == 10 and kp['checks'] == 10 and all(got),
               f'{tag}: Practice: no maths keypad and no "Tip: you can also type …" line; the 10 answer boxes and Check buttons work (typed answers marked right)')
            if dev == 'phone320': pg.locator('#qc_0').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-no-keypad.png'))
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(120)
            ti = pg.evaluate("currentQuestions.findIndex(q=>!q.mc)")
            pg.fill(f'#qi_{ti}', '99999'); pg.click(f'#qc_{ti} .q-submit'); pg.wait_for_timeout(80)
            pg.evaluate("goHome();openReview(null)"); pg.wait_for_timeout(200)
            kr = pg.evaluate(KP); ri = pg.evaluate("currentQuestions.findIndex(q=>!q.mc)"); ra = pg.evaluate(f"currentQuestions[{ri}].a") if ri >= 0 else ''
            if ri >= 0: pg.fill(f'#qi_{ri}', ra); pg.click(f'#qc_{ri} .q-submit'); pg.wait_for_timeout(80)
            rc = pg.evaluate(f"document.getElementById('qc_{ri}').className") if ri >= 0 else ''
            ok(pg.inner_text('#lessonTitle') == 'Review mistakes' and ri >= 0 and kr['bar'] == 0 and kr['tip'] == 0 and not kr['tipText'] and kr['inputs'] >= 1 and 'correct' in rc and pg.evaluate(NOSCROLL),
               f'{tag}: Review mistakes: no maths keypad and no tip line; the answer box and Check work (the right answer is marked right)')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-review-no-keypad.png'))
            pg.evaluate('goHome()'); pg.wait_for_timeout(80)
            # hint
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
            pg.click('#hb_11'); pg.wait_for_timeout(100)
            hv = pg.evaluate("(()=>{const h=document.getElementById('qh_11');return{vis:h.getBoundingClientRect().height>0,br:h.querySelectorAll('br').length,t:h.textContent}})()")
            k11 = pg.evaluate('currentQuestions[11].a')
            ok(hv['vis'] and hv['br'] >= 1 and f'So the answer is {k11}:' in hv['t'],
               f'{tag}: the hint opens with its steps on separate lines and names the right option')
            if dev == 'phone320': pg.locator('#qc_11').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-hint.png'))
            # Summary
            pg.evaluate("switchTab('summary')"); pg.wait_for_timeout(150)
            nc = pg.evaluate("document.querySelectorAll('#tabSummary .concept-card').length"); pg.evaluate('toggleConcept(0)'); pg.wait_for_timeout(150)
            ok(3 <= nc <= 4 and pg.locator('#cc_0 .worked').is_visible() and pg.locator('#cc_0 .tip').is_visible() and pg.evaluate(NOSCROLL),
               f'{tag}: the Summary tab shows {nc} cards; an open card shows a worked example and a common mistake')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-summary.png'))
            # every s2 figure (Phase 3a-2: all units) and the gallery
            pg.evaluate("openChapter(CHBYID.get(3));switchTab('practice');currentQuestions=CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig);buildQuestions()"); pg.wait_for_timeout(250)
            nf = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).length")
            fc = pg.evaluate("""[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const s=c.querySelector('figure svg');const r=s&&s.getBoundingClientRect();return s?{w:r.width,l:r.left,r:r.right,alt:!!s.getAttribute('aria-label')}:null})""")
            ok(nf >= 30 and len(fc) == nf and all(f_ and f_['w'] > 100 and f_['l'] >= -0.5 and f_['r'] <= w + 0.5 and f_['alt'] for f_ in fc) and pg.evaluate(NOSCROLL),
               f'{tag}: all {nf} s2 figures are drawn inside the screen with alt text')
            if dev == 'phone320':
                fids = pg.evaluate("currentQuestions.map(q=>q.id)")
                for i_, fid in enumerate(fids): pg.locator(f'#qc_{i_}').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s2-fig-{fid}.png'))
            pg.evaluate('renderGallery()'); pg.wait_for_timeout(200)
            g = pg.evaluate("""()=>{const it=[...document.querySelectorAll('.gal-item[id^="g_s2-"]')];return{n:it.length,drawn:it.filter(e=>e.querySelector('svg[role="img"]')).length,
              lvl:it.every(e=>/· Level [123] ·/.test(e.querySelector('.dispute-meta').textContent))}}""")
            ok(g['n'] == nf and g['drawn'] == nf and g['lvl'] and pg.evaluate(NOSCROLL), f'{tag}: the gallery shows every s2 figure ({g["n"]}), drawn, labelled "Level n"')
            # back to Year 9
            pg.evaluate('goHome()'); pg.wait_for_timeout(100); pg.evaluate("switchCourse('y9')"); pg.wait_for_function("ACTIVE.id==='y9'", timeout=5000); pg.wait_for_timeout(150)
            s = pg.evaluate(STATE)
            ok(s['h1'] == 'Year 9 Maths Review' and all(y_ is None for y_ in s['years']) and s['label'].endswith('chapters complete') and pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('y9mistakes')||'{}')).every(k=>!k.startsWith('s2-'))"),
               f'{tag}: back to Year 9: as before (no year lines), and no s2 ID in Year 9\'s mistakes book')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
