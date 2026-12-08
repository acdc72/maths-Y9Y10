"""Browser checks for the ability test and study plan (feature/ability-test), with Playwright's fake clock.
At 320 and 390 px (phone), iPad and laptop, light and dark:
  - home: the Ability test card with 4 part buttons (44 px tall), nothing wider than the screen;
  - intro, then a part: timer shown (role=timer) and counting down; no hint button, no right/wrong feedback after Next;
    the symbol toolbar types into the answer box; Enter moves on;
  - leaving: Home asks first; Keep going stays; Leave ends the part (not saved) and a restart shows a different question;
  - the timer ends a part by itself at 0 (fast-forward 15 minutes); the end screen says so;
  - after all 4 parts: 18 chapter ratings and no question or answer on the page;
  - home: "Your study plan" (5 items, the rest under "Show the whole plan"), items 44 px tall, tapping one opens its
    chapter, Mark Done ticks it; Today and Review mistakes unchanged;
  - a timed-out part: "Not finished (time ran out)" on the results and "Check this chapter" in the plan, no Year 8 pointer;
  - rating badges and timer: text contrast at least 4.5:1; the Parent view section fits the screen;
  - no page errors.
Screenshots go to the given folder. Usage: python ability_test_ui.py [url] [shots]"""
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'output', 'ability')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FITS = "document.documentElement.scrollWidth<=innerWidth"
BANK_SHOWN = "(()=>{const t=document.body.innerText.replace(/\\s+/g,' ');return ASSESSMENT.filter(q=>t.includes(q.q.replace(/<[^>]+>/g,'').replace(/\\s+/g,' ').trim().slice(0,50))).map(q=>q.id);})()"
CONTRAST = """(sel)=>{const lum=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(m[0])+0.7152*f(m[1])+0.0722*f(m[2]);};
  const bg=e=>{for(;e;e=e.parentElement){const c=getComputedStyle(e).backgroundColor;if(c&&!/rgba\\(.*, 0\\)|transparent/.test(c))return c;}return 'rgb(255,255,255)';};
  return [...document.querySelectorAll(sel)].filter(e=>e.offsetParent).map(e=>{const a=lum(getComputedStyle(e).color),b=lum(bg(e));return +((Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)).toFixed(2);});}"""
ANSWER_ALL = """(right)=>{let n=0;while(abRun&&n<20){const q=abRun.queue[abRun.i].q;document.getElementById('qi_t').value=right?q.a:'999999';abNext(false);n++;}return n;}"""

DEVICES = [('phone320', {'width': 320, 'height': 640}, True), ('iphone390', {'width': 390, 'height': 844}, True),
           ('ipad', {'width': 820, 'height': 1180}, True), ('laptop', {'width': 1366, 'height': 768}, False)]
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, mobile in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.clock.install(time='2026-12-08T09:00:00+11:00')
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_selector('#abilityCard')
            shot = lambda name: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-{name}.png'), full_page=True)
            # ---- home card
            parts = pg.locator('#abilityCard .ab-part')
            hs = [parts.nth(i).bounding_box()['height'] for i in range(parts.count())]
            ok(parts.count() == 4 and min(hs) >= 44 and pg.evaluate(FITS), f'{tag}: home shows the Ability test card with 4 part buttons (min height {min(hs):.0f} px), page fits')
            today0 = pg.locator('#todayBox .today-label').inner_text()
            # ---- intro and a part
            parts.nth(0).click(); pg.wait_for_selector('#abIntro')
            ok(pg.locator('#abIntro').is_visible() and '15 minutes' in pg.locator('#abIntro').inner_text() and pg.evaluate('abRun===null'), f'{tag}: the intro shows the rules; the timer has not started')
            pg.click('#abStart'); pg.wait_for_selector('#abCard')
            first = pg.get_attribute('#abCard', 'data-q')
            t0 = pg.locator('#abTimer').inner_text()
            pg.clock.run_for(3000); t1 = pg.locator('#abTimer').inner_text()
            ok(pg.get_attribute('#abTimer', 'role') == 'timer' and t0 == '15:00' and re.match(r'14:5\d', t1), f'{tag}: the timer is shown and counts down ({t0} → {t1})')
            ok(pg.locator('#abCard .hint-btn, #abCard .q-hint').count() == 0, f'{tag}: no hint button on a test question')
            ok(pg.evaluate(FITS) and pg.locator('#abCard').bounding_box()['width'] <= vp['width'], f'{tag}: the test question fits the screen')
            shot('question')
            pg.click('#abCard .sym-btn >> nth=3')
            ok(pg.input_value('#qi_t') == '√', f'{tag}: the symbol toolbar types into the answer box')
            # ---- leave: ask first, keep going, then leave
            pg.click('#navBack'); pg.wait_for_selector('#abLeaveYes')
            ok(pg.locator('#abLeaveYes').is_visible() and pg.locator('#abCard').is_visible(), f'{tag}: Home during a part asks first and the question stays')
            pg.click('#abStay'); ok(pg.locator('#abLeaveYes').count() == 0 and pg.evaluate('!!abRun'), f'{tag}: Keep going: the part goes on')
            pg.click('#navBack'); pg.click('#abLeaveYes'); pg.wait_for_selector('#abilityCard')
            ok(pg.evaluate('!abRun && !abilityTests[abilityTests.length-1].parts[1]') and pg.locator('#homeView').is_visible(), f'{tag}: Leave: back home, the part is not saved')
            pg.locator('#abilityCard .ab-part').nth(0).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard')
            ok(pg.get_attribute('#abCard', 'data-q') != first, f'{tag}: the restarted part starts with a different question')
            # answer: first one by typing + Enter, the rest by script; no feedback in between
            a = pg.evaluate('abRun.queue[abRun.i].q.a'); pg.fill('#qi_t', a); pg.press('#qi_t', 'Enter'); pg.wait_for_timeout(50)
            html = pg.inner_html('#testView')
            ok(pg.evaluate('abRun.i') == 1 and not re.search('✅|❌|Correct|Not quite', html) and pg.locator('#testView .q-feedback').count() == 0,
               f'{tag}: Enter moves to the next question with no right/wrong feedback')
            pg.evaluate(ANSWER_ALL, True)
            done = pg.locator('#abDone').inner_text()
            ok('Part 1 of 4 done' in done and not re.search('Strong|Secure|Developing|Weak', done) and pg.evaluate(FITS), f'{tag}: "Part 1 of 4 done", no ratings yet')
            shot('part-done')
            # ---- the timer ends part 2 by itself
            pg.click('#abDone .q-submit'); pg.locator('#abilityCard .ab-part').nth(1).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard')
            a = pg.evaluate('abRun.queue[abRun.i].q.a'); pg.fill('#qi_t', a); pg.press('#qi_t', 'Enter')
            pg.clock.run_for(14 * 60000 + 5000); pg.wait_for_timeout(50)
            ok('low' in (pg.get_attribute('#abTimer', 'class') or '') and '1 minute left' in pg.locator('#abNote').inner_text(), f'{tag}: in the last minute the timer turns red and says "1 minute left."')
            pg.clock.run_for(60000); pg.wait_for_selector('#abDone')
            done = pg.locator('#abDone').inner_text()
            ok('Part 2 of 4 done' in done and 'The time ran out' in done and '9 questions were not answered' in done and pg.evaluate('abilityTests[0].parts[2].un') == 9,
               f'{tag}: at 0 the part ends by itself; 9 unanswered count as wrong')
            # ---- parts 3 and 4, then all ratings
            for k, right in [(2, False), (3, True)]:
                pg.click('#abDone .q-submit'); pg.locator('#abilityCard .ab-part').nth(k).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard'); pg.evaluate(ANSWER_ALL, right)
            done = pg.locator('#abDone').inner_text()
            ok('All 4 parts are done' in done and pg.locator('#abDone .ph-ch').count() == 18 and pg.locator('#abDone .ab-rate').count() == 18, f'{tag}: after all 4 parts: 18 chapter ratings')
            ok(not pg.evaluate(BANK_SHOWN) and pg.evaluate(FITS), f'{tag}: the result screen shows no question or answer and fits')
            nf = pg.evaluate("[...document.querySelectorAll('#abDone .ab-rate.r-Not-finished')].map(e=>[+e.closest('.ph-ch').dataset.ch,e.textContent])")
            ok([c for c, _ in nf] == [7, 8, 9, 11] and all(t == 'Not finished (time ran out)' for _, t in nf) and pg.locator('#abDone .ph-ch[data-ch="6"] .r-Secure').count() == 1,
               f'{tag}: Part 2 timed out after one answer: Ch 7, 8, 9, 11 "Not finished (time ran out)", Ch 6 (B right) Secure')
            cs = pg.evaluate(CONTRAST, '#abDone .ab-rate')
            ok(cs and min(cs) >= 4.5, f'{tag}: rating badges contrast at least 4.5 (min {min(cs) if cs else "?"})')
            shot('results')
            # ---- the study plan on home
            pg.click('#abDone .q-submit'); pg.wait_for_selector('#studyPlan')
            items = pg.locator('#studyPlan > .ab-plan .ab-item')
            ok(items.count() == 5 and pg.locator('#studyPlan details .ab-item').count() == 13 and not pg.locator('#studyPlan details .ab-item').first.is_visible(), f'{tag}: "Your study plan" shows 5 chapters, 13 more under "Show the whole plan"')
            pg.click('#studyPlan details summary'); hs = [pg.locator('#studyPlan .ab-item').nth(i).bounding_box()['height'] for i in range(18)]
            ok(min(hs) >= 44 and pg.evaluate(FITS), f'{tag}: all 18 plan items show, each at least 44 px tall, page fits')
            order = pg.evaluate("[...document.querySelectorAll('#studyPlan .ab-item')].map(e=>+e.dataset.ch)")
            ok(order == pg.evaluate('studyPlan(abLatest()).map(p=>p.ch)'), f'{tag}: the plan on screen is in study-plan order')
            ok(pg.locator('#studyPlan .ab-y8').count() == pg.evaluate("studyPlan(abLatest()).filter(p=>p.year8).length") > 0, f'{tag}: Weak chapters show their Year 8 pointer')
            ok(all('Check this chapter' in pg.locator(f'#studyPlan .ab-item[data-ch="{c}"]').inner_text() and pg.locator(f'#studyPlan .ab-item[data-ch="{c}"] .ab-y8').count() == 0 for c in [7, 8, 9, 11]),
               f'{tag}: Not finished chapters say "Check this chapter" and have no Year 8 pointer')
            cs = pg.evaluate(CONTRAST, '#studyPlan .ab-rate')
            ok(cs and min(cs) >= 4.5, f'{tag}: plan rating badges contrast at least 4.5 (min {min(cs) if cs else "?"})')
            ok(pg.locator('#todayBox .today-label').inner_text() == today0 and 'Review mistakes (0)' in pg.locator('#reviewCardSlot').inner_text(), f'{tag}: Today ({today0}) and Review mistakes (0) unchanged after the whole test')
            shot('plan')
            ch = order[0]; pg.locator(f'#studyPlan .ab-item[data-ch="{ch}"]').click(); pg.wait_for_selector('#lessonView', state='visible')
            title = pg.evaluate(f'CHBYID.get({ch}).title')
            ok(pg.locator('#lessonTitle').inner_text() == title, f'{tag}: tapping the first plan item opens Ch {ch} ({title})')
            pg.click('#tabPractice .mark-done-btn', force=True) if pg.locator('#tabPractice .mark-done-btn').is_visible() else pg.evaluate('markChapterDone()')
            pg.wait_for_selector('#studyPlan')
            ok(pg.locator(f'#studyPlan .ab-item[data-ch="{ch}"] .ab-tick').inner_text() == '✅' and 'done' in pg.get_attribute(f'#studyPlan .ab-item[data-ch="{ch}"]', 'class'), f'{tag}: after Mark Done the chapter is ticked in the plan')
            ok('Suggested from 5 Jan 2027' in pg.locator('#studyPlan').inner_text(), f'{tag}: re-test suggested 4 weeks later (5 Jan 2027)')
            # ---- the Parent view section at this size (rendered from this device's data)
            pg.evaluate("showView('parentView');document.getElementById('parentView').innerHTML='<div class=\"me-wrap\">'+abParentHtml(abilityTests,progress)+'</div>'")
            ok(pg.locator('#phAbility tbody tr').count() == 18 and pg.locator('#phPlan li').count() == 18 and pg.evaluate(FITS), f'{tag}: the Parent view section (18 ratings, plan) fits the screen')
            shot('parent')
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
