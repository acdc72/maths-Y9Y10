"""Browser checks for the Year 10 ability test and study plan (PR 8a "y10-ability"), with Playwright's fake clock.
At 320 and 390 px (phone), iPad and laptop, light and dark:
  - home: the Ability test card with 5 part buttons (44 px tall), the bank file not requested yet, page fits;
  - intro, Start (the bank file is requested once, with ?v=), a part with "Not learnt yet" (Question 1 of 8, 2 of 7, 3 of 6),
    leave and restart (a different first question), the timer ends a part by itself (time-out);
  - all 5 parts, the results (18 units, "Not learnt yet", "Not finished (time ran out)"), no question or answer on the page;
  - the study plan: 5 items and 13 under "Show the whole plan", items and link buttons at least 44 px tall, "Learn from the start",
    the Year 9 buttons (Weak and Developing units only), the Extension switch off and on ("Ready for Extension"), a tap opens
    the Year 9 chapter or the Extension unit, Today and Review mistakes unchanged;
  - badge contrast at least 4.5 (every rating, "Not learnt yet" included); the Parent view section fits the screen;
  - the 6 figures of the bank and the longest question fit their card; no sideways scroll; no page errors.
A page from before this PR passes with "nothing to check". Screenshots go to the given folder.
Usage: python y10_ability_ui.py [url] [shots]"""
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'output', 'y10-ability')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FITS = "document.documentElement.scrollWidth<=innerWidth"
BANK_SHOWN = "(()=>{const t=document.body.innerText.replace(/\\s+/g,' ');return AB10_BANK.questions.filter(q=>t.includes(q.q.replace(/<[^>]+>/g,'').replace(/\\s+/g,' ').trim().slice(0,50))).map(q=>q.id);})()"
CONTRAST = """(sel)=>{const lum=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(m[0])+0.7152*f(m[1])+0.0722*f(m[2]);};
  const bg=e=>{for(;e;e=e.parentElement){const c=getComputedStyle(e).backgroundColor;if(c&&!/rgba\\(.*, 0\\)|transparent/.test(c))return c;}return 'rgb(255,255,255)';};
  return [...document.querySelectorAll(sel)].filter(e=>e.offsetParent).map(e=>{const a=lum(getComputedStyle(e).color),b=lum(bg(e));return +((Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)).toFixed(2);});}"""
ANSWER_ALL = """(right)=>{let n=0;while(abRun&&n<20){const q=abRun.queue[abRun.i].q;document.getElementById('qi_t').value=right?q.a:'999999';abNext(false);n++;}return n;}"""
# a bank question shown the way the test shows it (the card, the text, the figure)
SHOW_Q = """(id)=>{const q=AB10_BANK.questions.find(z=>z.id===id);showView('testView');
  document.getElementById('testView').innerHTML='<div class="me-wrap"><div class="q-card ab-q" id="abCard"><div class="q-num">Unit '+q.ch+'</div><div class="q-text">'+q.q+'</div>'+renderFig(q.fig)+'</div></div>';
  const card=document.getElementById('abCard').getBoundingClientRect(),f=document.querySelector('#abCard svg, #abCard figure'),fr=f?f.getBoundingClientRect():null;
  return {card:[card.left,card.right],fig:fr?[fr.left,fr.right,fr.height]:null,inner:innerWidth,scroll:document.documentElement.scrollWidth};}"""

DEVICES = [('phone320', {'width': 320, 'height': 640}, True), ('iphone390', {'width': 390, 'height': 844}, True),
           ('ipad', {'width': 820, 'height': 1180}, True), ('laptop', {'width': 1366, 'height': 768}, False)]
with sync_playwright() as p:
    b = p.chromium.launch()
    probe = b.new_page(); probe.goto(base)
    if not probe.evaluate("typeof AB_SET!=='undefined'"):
        probe.close(); b.close(); ok(True, 'this index.html has no Year 10 ability test yet (main before PR 8a): nothing to check')
        print(f'RESULT {sum(res)}/{len(res)}'); sys.exit(0)
    probe.close()
    for dev, vp, mobile in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []; reqs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('request', lambda r: reqs.append(r.url) if 'y10-ability' in r.url else None)
            pg.clock.install(time='2026-12-26T09:00:00+11:00')
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_selector('#coursePick')
            pg.click('#coursePick [data-course="y10"]'); pg.wait_for_function("ACTIVE.id==='y10'", timeout=8000); pg.wait_for_selector('#abilityCard')
            shot = lambda name: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-{name}.png'), full_page=True)
            # ---- home card
            parts = pg.locator('#abilityCard .ab-part')
            hs = [parts.nth(i).bounding_box()['height'] for i in range(parts.count())]
            ok(parts.count() == 5 and min(hs) >= 44 and pg.evaluate(FITS) and 'Five parts' in pg.locator('#abilityCard').inner_text() and not reqs and pg.evaluate('!AB10_BANK.loaded'),
               f'{tag}: Year 10 home shows the Ability test card with 5 part buttons (min height {min(hs):.0f} px), page fits, the bank file is not loaded')
            ok((pg.locator('#mockSlot').inner_html().strip() == '' or pg.locator('#mockSlot .ab-part').count() == 6) if pg.locator('#mockSlot').count() else True, f'{tag}: no mock test card before PR 8b; since PR 8b the mock test card with 6 paper buttons')
            shot('home')
            today0 = pg.locator('#todayBox .today-label').inner_text()
            # ---- intro
            parts.nth(0).click(); pg.wait_for_selector('#abIntro'); t = pg.locator('#abIntro').inner_text()
            ok('Part 1 of 5' in t and '15 minutes' in t and 'Not learnt yet' in t and 'Unit 1' in t and pg.evaluate('abRun===null') and not reqs and pg.evaluate(FITS),
               f'{tag}: the intro shows Part 1 of 5, the units, the rules and "Not learnt yet"; nothing is loaded and the timer has not started')
            shot('intro')
            pg.click('#abStart'); pg.wait_for_selector('#abCard')
            ok(len(reqs) == 1 and re.search(r'content/y10-ability\.js\?v=[0-9a-f]{10}$', reqs[0]) and pg.evaluate('AB10_BANK.loaded'), f'{tag}: Start loads content/y10-ability.js once, with ?v=')
            first = pg.get_attribute('#abCard', 'data-q')
            nl = pg.locator('#abNotLearnt'); bb = nl.bounding_box()
            ok(nl.is_visible() and bb['x'] >= 0 and bb['x'] + bb['width'] <= vp['width'] and bb['height'] >= 30 and 'Question 1 of 8' in pg.locator('.ab-pos').inner_text() and pg.evaluate(FITS),
               f'{tag}: a first question shows the "Not learnt yet" button ({bb["height"]:.0f} px tall) inside the screen, "Question 1 of 8"')
            ok(pg.locator('#abCard .hint-btn, #abCard .q-hint').count() == 0 and pg.get_attribute('#abTimer', 'role') == 'timer', f'{tag}: no hint button, a timer')
            shot('question')
            nl.click(); pg.wait_for_function("document.querySelector('.ab-pos').textContent.includes('Question 2 of 7')")
            pg.click('#abNotLearnt'); pg.wait_for_function("document.querySelector('.ab-pos').textContent.includes('Question 3 of 6')")
            ok(pg.evaluate("abRun.queue.length===4") and pg.locator('#abNotLearnt').is_visible(), f'{tag}: "Not learnt yet" twice: Question 2 of 7, then Question 3 of 6, and no second question is added')
            # leave and restart
            pg.click('#navBack'); pg.wait_for_selector('#abLeaveYes'); pg.click('#abLeaveYes'); pg.wait_for_selector('#abilityCard')
            ok(pg.evaluate('!abRun && !abilityTests[abilityTests.length-1].parts[1]'), f'{tag}: Leave: back home, the part is not saved')
            pg.locator('#abilityCard .ab-part').nth(0).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard')
            ok(pg.get_attribute('#abCard', 'data-q') != first and len(reqs) == 1, f'{tag}: the restarted part starts with a different question, and the bank is not loaded again')
            pg.evaluate(ANSWER_ALL, True)
            done = pg.locator('#abDone').inner_text()
            ok('Part 1 of 5 done' in done and 'Still to do: Part 2, Part 3, Part 4, Part 5' in done and not re.search('Strong|Secure|Developing|Weak', done) and pg.evaluate(FITS), f'{tag}: "Part 1 of 5 done", the parts still to do, no ratings yet')
            # ---- part 2: "Not learnt yet" on unit 5, the rest right
            pg.click('#abDone .q-submit'); pg.locator('#abilityCard .ab-part').nth(1).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard')
            pg.click('#abNotLearnt'); pg.evaluate(ANSWER_ALL, True)
            ok(pg.evaluate("abilityTests[0].parts[2].res[5].r==='Not learnt yet' && abilityTests[0].parts[2].un===0 && abilityTests[0].parts[2].res[17].r==='Strong'"), f'{tag}: part 2 saved: unit 5 "Not learnt yet" (nothing unanswered), the other units rated')
            # ---- part 3 all wrong, part 4 all right
            for k, right in [(2, False), (3, True)]:
                pg.click('#abDone .q-submit'); pg.locator('#abilityCard .ab-part').nth(k).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard'); pg.evaluate(ANSWER_ALL, right)
            # ---- part 5: the timer ends it after one answer
            pg.click('#abDone .q-submit'); pg.locator('#abilityCard .ab-part').nth(4).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard')
            a = pg.evaluate('abRun.queue[abRun.i].q.a'); pg.fill('#qi_t', a); pg.press('#qi_t', 'Enter')
            pg.clock.run_for(14 * 60000 + 5000); pg.wait_for_timeout(50)
            ok('low' in (pg.get_attribute('#abTimer', 'class') or '') and '1 minute left' in pg.locator('#abNote').inner_text(), f'{tag}: in the last minute the timer turns red and says "1 minute left."')
            pg.clock.run_for(60000); pg.wait_for_selector('#abDone')
            done = pg.locator('#abDone').inner_text()
            ok('Part 5 of 5 done' in done and 'The time ran out' in done and '5 questions were not answered' in done and pg.evaluate('abilityTests[0].parts[5].un') == 5 and 'A unit that could not be rated' in done,
               f'{tag}: at 0 the part ends by itself; 5 unanswered count as wrong; the end screen says "unit"')
            ok('All 5 parts are done' in done and pg.locator('#abDone .ph-ch').count() == 18 and pg.locator('#abDone .ab-rate').count() == 18, f'{tag}: after all 5 parts: 18 unit ratings')
            ok(not pg.evaluate(BANK_SHOWN) and pg.evaluate(FITS) and pg.locator('#abDone .ph-ch[data-ch="108"]').count() == 0, f'{tag}: the result screen shows no question or answer, no Extension unit, and fits')
            rt = pg.evaluate("Object.fromEntries([...document.querySelectorAll('#abDone .ph-ch')].map(e=>[+e.dataset.ch,e.querySelector('.ab-rate').textContent]))")
            rt = {int(k): v for k, v in rt.items()}
            ok(rt[5] == 'Not learnt yet' and rt[16] == 'Not finished (time ran out)' and rt[18] == 'Not finished (time ran out)' and rt[15] == 'Secure' and rt[6] == 'Weak' and rt[17] == 'Strong' and rt[1] == 'Strong',
               f'{tag}: ratings: unit 5 Not learnt yet, units 16 and 18 Not finished (time ran out), unit 15 Secure, unit 6 Weak, unit 17 Strong')
            cs = pg.evaluate(CONTRAST, '#abDone .ab-rate')
            ok(cs and min(cs) >= 4.5, f'{tag}: rating badges contrast at least 4.5 (min {min(cs) if cs else "?"})')
            shot('results')
            # ---- the study plan
            pg.click('#abDone .q-submit'); pg.wait_for_selector('#studyPlan')
            items = pg.locator('#studyPlan > .ab-plan .ab-item')
            ok(items.count() == 5 and pg.locator('#studyPlan details .ab-item').count() == 13 and 'Show the whole plan (18 units)' in pg.locator('#studyPlan details summary').inner_text(), f'{tag}: "Your study plan" shows 5 units, 13 more under "Show the whole plan (18 units)"')
            pg.click('#studyPlan details summary')
            hs = [pg.locator('#studyPlan .ab-item').nth(i).bounding_box()['height'] for i in range(18)]
            ok(min(hs) >= 44 and pg.evaluate(FITS), f'{tag}: all 18 plan items show, each at least 44 px tall, page fits')
            order = pg.evaluate("[...document.querySelectorAll('#studyPlan .ab-item')].map(e=>+e.dataset.ch)")
            ok(order == pg.evaluate('studyPlan(abLatest()).map(p=>p.ch)') and sorted(order) == pg.evaluate('CHAPTERS.filter(c=>!c.ext).map(c=>c.id).sort((a,b)=>a-b)'), f'{tag}: the plan on screen is in study-plan order and has the 18 main units')
            txt = lambda c: pg.locator(f'#studyPlan .ab-item[data-ch="{c}"]').inner_text()
            ok('Learn from the start' in txt(5) and 'Check this unit' in txt(16) and 'Check this unit' in txt(18) and 'Study fully' in txt(6) and 'Quick check' in txt(17) and pg.locator('#studyPlan .ab-y8').count() == 0,
               f'{tag}: actions: Learn from the start (unit 5), Check this unit (16, 18), Study fully (6), Quick check (17); no Year 8 pointer')
            b9 = pg.locator('#studyPlan .ab-s4-btn'); hb = [b9.nth(i).bounding_box()['height'] for i in range(b9.count())]
            ok(b9.count() == 5 and min(hb) >= 44 and all(t.startswith('Practise in Year 9: Ch ') for t in b9.all_inner_texts()) and pg.evaluate(FITS), f'{tag}: 5 Year 9 buttons (units 6, 8, 12, 19: 1, 2, 1, 1), each at least 44 px tall ({min(hb):.0f})')
            ok('Ready for Extension' not in pg.locator('#studyPlan').inner_text(), f'{tag}: with the Extension switch off there is no "Ready for Extension" button')
            cs = pg.evaluate(CONTRAST, '#studyPlan .ab-rate')
            ok(cs and min(cs) >= 4.5, f'{tag}: plan rating badges contrast at least 4.5 (min {min(cs) if cs else "?"})')
            ok(pg.locator('#todayBox .today-label').inner_text() == today0 and 'Review mistakes (0)' in pg.locator('#reviewCardSlot').inner_text() and not pg.evaluate(BANK_SHOWN), f'{tag}: Today ({today0}) and Review mistakes (0) unchanged; no question on the home page')
            shot('plan')
            # ---- the Extension switch on: "Ready for Extension" for Strong units 17 and 20 (unit 8 is Weak)
            pg.evaluate("setExtOn(true);goHome()"); pg.wait_for_selector('#studyPlan')
            if not pg.locator('#studyPlan details').evaluate('e=>e.open'): pg.click('#studyPlan details summary')
            ee = pg.locator('#studyPlan .ab-s4-btn', has_text='Ready for Extension'); he = [ee.nth(i).bounding_box()['height'] for i in range(ee.count())]
            ok(ee.count() == 2 and min(he) >= 44 and pg.evaluate(FITS) and 'Ready for Extension: Polynomial division and theorems' in ee.first.inner_text() + ee.nth(1).inner_text(),
               f'{tag}: with the switch on, Strong units 17 and 20 show "Ready for Extension" (2 buttons, at least 44 px tall)')
            shot('plan-ext')
            ee.first.click(); pg.wait_for_selector('#lessonView', state='visible')
            ok(pg.evaluate("currentChapter&&currentChapter.ext===true&&ACTIVE.id==='y10'"), f'{tag}: tapping "Ready for Extension" opens the Extension unit')
            pg.evaluate("goHome()"); pg.wait_for_selector('#studyPlan')
            # ---- the Parent view section (rendered from this device's data)
            pg.evaluate("showView('parentView');document.getElementById('parentView').innerHTML='<div class=\"me-wrap\">'+abParentHtml(abilityTests,progress)+'</div>'")
            ok(pg.locator('#phAbility tbody tr').count() == 18 and pg.locator('#phPlan li').count() == 18 and pg.evaluate(FITS) and pg.locator('#phAbility tr[data-ch="108"]').count() == 0, f'{tag}: the Parent view section (18 unit ratings, plan) fits the screen, no Extension unit')
            cs = pg.evaluate(CONTRAST, '#phAbility .ab-rate')
            ok(cs and min(cs) >= 4.5, f'{tag}: Parent view badges contrast at least 4.5 (min {min(cs) if cs else "?"})')
            shot('parent')
            # ---- the 6 figures and the longest question
            ids = pg.evaluate("AB10_BANK.questions.filter(q=>q.fig).map(q=>q.id)"); longest = pg.evaluate("AB10_BANK.questions.slice().sort((a,b)=>b.q.length-a.q.length)[0].id")
            bad = []
            for i, qid in enumerate(ids + [longest]):
                r = pg.evaluate(SHOW_Q, qid)
                if r['scroll'] > r['inner'] or r['card'][1] > r['inner'] + 0.5 or (r['fig'] and (r['fig'][1] > r['card'][1] + 0.5 or r['fig'][0] < r['card'][0] - 0.5 or r['fig'][2] < 20)): bad.append((qid, r))
                if i in (0, 2, len(ids)): pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-fig{i}.png'), full_page=True)
            ok(len(ids) == 6 and not bad, f'{tag}: the 6 figures (units 6, 6, 8, 12, 15, 18) and the longest question fit their card, no sideways scroll' + (f' — {bad[:2]}' if bad else ''))
            # ---- a tap on a Year 9 button opens the Year 9 chapter
            pg.evaluate("showView('homeView');goHome()"); pg.wait_for_selector('#studyPlan')
            if not pg.locator('#studyPlan details').evaluate('e=>e.open'): pg.click('#studyPlan details summary')
            btn = pg.locator('#studyPlan .ab-s4-btn', has_text='Practise in Year 9').first; ch9 = int(btn.get_attribute('data-unit'))
            btn.click(); pg.wait_for_function("ACTIVE.id==='y9'", timeout=8000); pg.wait_for_selector('#lessonView', state='visible')
            ok(pg.evaluate(f"currentChapter&&currentChapter.id=={ch9}") and pg.locator('#lessonTitle').inner_text() == pg.evaluate(f'Y9_CHBYID.get({ch9}).title'), f'{tag}: tapping "Practise in Year 9" switches to Year 9 and opens Ch {ch9}')
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
