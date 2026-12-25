"""Browser checks for the Year 10 mock test (PR 8b "y10-mock"), with Playwright's fake clock.
At 320 and 390 px (phone), iPad and laptop, light and dark:
  - home: the Mock test card with 6 paper buttons (44 px tall) next to the Ability test card, the bank file not requested, page fits;
  - intro (units not Done, Timed and Untimed 44 px tall), Start (the bank file is requested once, with ?v=), a question, the figure question
    (A2 question 5), typing, flag, the 15-box grid, the submit question (Submit and Keep going at least 44 px tall);
  - the result (score, by unit, by level, the review with working), "Study unit" buttons at least 44 px tall, nothing sideways;
  - a paper resumed after a reload (answers and flag kept), a time-out by the clock (the result says the time ran out);
  - the Parent view section; every one of the 90 questions and workings fits its card (no sideways scroll, a figure inside its card);
  - no page errors.
A page from before this PR passes with "nothing to check". Screenshots go to the given folder.
Usage: python y10_mock_ui.py [url] [shots]"""
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'output', 'y10-mock')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FITS = "document.documentElement.scrollWidth<=innerWidth"
# every bank question and its working drawn the way the result shows them: the card, the text, the figure, the answer lines, the working
SHOW_ALL = """()=>{const bad=[];showView('testView');
  for(const q of YM_BANK.questions){
    document.getElementById('testView').innerHTML='<div class="me-wrap mk ym"><div class="q-card mk-q" id="ymCard"><div class="q-num">Question</div><div class="q-text">'+q.q+'</div>'+renderFig(q.fig)+
      '<p class="mk-line ym-your">Your answer: <b>'+'7'.repeat(40)+'</b></p><p class="mk-line ym-right">Correct answer: <b>'+esc(q.a)+'</b></p><div class="q-hint show mk-hint">'+q.h+'</div></div></div>';
    const c=document.getElementById('ymCard').getBoundingClientRect(),f=document.querySelector('#ymCard svg, #ymCard figure'),fr=f?f.getBoundingClientRect():null;
    if(document.documentElement.scrollWidth>innerWidth||c.right>innerWidth+0.5||(fr&&(fr.right>c.right+0.5||fr.left<c.left-0.5||fr.height<20)))bad.push(q.id);}
  return bad;}"""
BANK_SHOWN = "(()=>{const t=document.body.innerText.replace(/\\s+/g,' ');return YM_BANK.questions.filter(q=>t.includes(q.q.replace(/<[^>]+>/g,'').replace(/\\s+/g,' ').trim().slice(0,50))).map(q=>q.id);})()"

DEVICES = [('phone320', {'width': 320, 'height': 640}, True), ('iphone390', {'width': 390, 'height': 844}, True),
           ('ipad', {'width': 820, 'height': 1180}, True), ('laptop', {'width': 1366, 'height': 768}, False)]
with sync_playwright() as p:
    b = p.chromium.launch()
    probe = b.new_page(); probe.goto(base)
    if not probe.evaluate("typeof YM_BANK!=='undefined'"):
        probe.close(); b.close(); ok(True, 'this index.html has no Year 10 mock test yet (main before PR 8b): nothing to check')
        print(f'RESULT {sum(res)}/{len(res)}'); sys.exit(0)
    probe.close()
    for dev, vp, mobile in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []; reqs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('request', lambda r: reqs.append(r.url) if 'y10-mock' in r.url else None)
            pg.clock.install(time='2026-12-26T09:00:00+11:00')
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_selector('#coursePick')
            pg.click('#coursePick [data-course="y10"]'); pg.wait_for_function("ACTIVE.id==='y10'", timeout=8000); pg.wait_for_selector('#ymCard0')
            shot = lambda name: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-{name}.png'), full_page=True)
            height = lambda sel: pg.locator(sel).bounding_box()['height']
            inside = lambda sel: (lambda bb: bb['x'] >= -0.5 and bb['x'] + bb['width'] <= vp['width'] + 0.5)(pg.locator(sel).bounding_box())
            # ---- home card
            parts = pg.locator('#ymCard0 .ab-part'); hs = [parts.nth(i).bounding_box()['height'] for i in range(parts.count())]
            ok(parts.count() == 6 and min(hs) >= 44 and pg.evaluate(FITS) and pg.locator('#abilityCard').count() == 1 and not reqs and pg.evaluate('!YM_BANK.loaded')
               and all(inside(f'#ymCard0 .ab-part[data-paper="{x}"]') for x in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']),
               f'{tag}: Year 10 home shows the Mock test card with 6 paper buttons (min height {min(hs):.0f} px) inside the screen, the Ability test card too, the bank file is not loaded')
            shot('home')
            today0 = pg.locator('#todayBox .today-label').inner_text()
            # ---- intro
            pg.click('#ymCard0 [data-paper="A1"]'); pg.wait_for_selector('#ymIntro'); t = pg.locator('#ymIntro').inner_text()
            ok('Mock A, Paper 1' in t and '15 questions, 30 minutes' in t and 'calculator is allowed' in t and 'There are no hints' in t and pg.locator('#ymNotDone li').count() == 10 and pg.evaluate(FITS) and not reqs and pg.evaluate('ymRun===null'),
               f'{tag}: the intro shows the paper, the rules, the 10 units not marked Done; nothing is loaded and no timer has started')
            hb = [height('#ymTimed'), height('#ymUntimed')]
            ok(min(hb) >= 44 and inside('#ymTimed') and inside('#ymUntimed'), f'{tag}: Start timed and Start untimed are at least 44 px tall ({min(hb):.0f}) and inside the screen')
            shot('intro')
            pg.click('#ymTimed'); pg.wait_for_selector('#ymCard')
            ok(len(reqs) == 1 and re.search(r'content/y10-mock\.js\?v=[0-9a-f]{10}$', reqs[0]) and pg.evaluate('YM_BANK.loaded'), f'{tag}: Start loads content/y10-mock.js once, with ?v=')
            ok('Question 1 of 15' in pg.locator('#ymPos').inner_text() and '30:00' in pg.locator('#ymTimer').inner_text() and pg.locator('#ymCard .q-hint, #ymCard .hint-btn').count() == 0 and pg.get_attribute('#ymTimer', 'role') == 'timer' and pg.evaluate(FITS),
               f'{tag}: the first question: "Question 1 of 15", the clock at 30:00, no hint, page fits')
            shot('question')
            # ---- typing, flag, the grid
            pg.fill('#qi_m', '3√3'); pg.click('#ymFlag'); pg.wait_for_selector('#ymFlag[aria-pressed="true"]')
            cells = pg.locator('#ymGrid .mk-cell'); hc = [cells.nth(i).bounding_box() for i in range(cells.count())]
            ok(cells.count() == 15 and pg.locator('#ymGrid .mk-cell.ans').count() == 1 and pg.locator('#ymGrid .mk-cell.flag').count() == 1 and '1 of 15 answered' in pg.locator('#ymCount').inner_text() and min(c['height'] for c in hc) >= 36 and pg.evaluate(FITS)
               and all(c['x'] >= 0 and c['x'] + c['width'] <= vp['width'] for c in hc), f'{tag}: the grid has 15 boxes (min {min(c["height"] for c in hc):.0f} px), 1 answered, 1 flagged, inside the screen')
            pg.click('#ymNext'); pg.wait_for_selector('#ymNum:has-text("Question 2")'); pg.fill('#qi_m', '9'); pg.click('#ymBack'); pg.wait_for_selector('#ymNum:has-text("Question 1")')
            ok(pg.input_value('#qi_m') == '3√3' and 'Flagged' in pg.locator('#ymNum').inner_text(), f'{tag}: Back shows the answer and the flag of question 1')
            ok(pg.evaluate("JSON.parse(localStorage.getItem('mockRun:y10:local')).answers.slice(0,2).join('|')") == '3√3|9', f'{tag}: the answers are saved on the device after every key')
            # ---- the submit question
            pg.click('#ymSubmit'); pg.wait_for_selector('#ymAskText'); t = pg.locator('#ymAskText').inner_text()
            hs2 = [height('#ymSubmitYes'), height('#ymKeep'), height('#ymSubmit')]
            ok('13 questions are not answered' in t and min(hs2) >= 44 and inside('#ymSubmitYes') and inside('#ymKeep') and pg.evaluate(FITS) and pg.evaluate('mockTests.length===0'), f'{tag}: the submit question says 13 are not answered; Submit, Keep going and the button are at least 44 px tall ({min(hs2):.0f}); nothing saved yet')
            shot('submit')
            pg.click('#ymKeep'); pg.wait_for_function("document.getElementById('ymAsk').innerHTML===''")
            # ---- resume after a reload
            pg.reload(); pg.wait_for_selector('#ymCard0'); h = pg.locator('#ymCard0').inner_text()
            ok('is in progress: 2 of 15 answered' in h and pg.locator('#ymResume').count() == 1 and pg.locator('#ymCard0 .ab-part').count() == 0 and pg.evaluate(FITS), f'{tag}: after a reload the home card says the paper is in progress (2 of 15 answered), with Resume')
            shot('resumed-home')
            pg.click('#ymResume'); pg.wait_for_selector('#ymCard')
            ok(pg.input_value('#qi_m') == '3√3' and 'Flagged' in pg.locator('#ymNum').inner_text() and pg.locator('#ymGrid .mk-cell.ans').count() == 2, f'{tag}: Resume shows the same paper, the answers and the flag')
            # ---- the result: answer 8 right, the rest wrong or blank
            pg.evaluate("""()=>{const r=ymRun;r.qids.forEach((id,i)=>{const q=YM_BANK.byId.get(id);r.answers[i]=i<8?q.a:(i%2?'0':'');});r.flags[4]=true;ymSave();}""")
            pg.evaluate("ymGo(0)"); pg.click('#ymSubmit'); pg.wait_for_selector('#ymSubmitYes'); pg.click('#ymSubmitYes'); pg.wait_for_selector('#ymResult')
            ok('8 / 15' in pg.locator('#ymScore').inner_text() and pg.locator('#ymByUnit .ph-ch').count() == 10 and pg.locator('#ymByLevel .ph-ch').count() == 4 and pg.locator('#ymReview .mk-rev').count() == 7 and pg.evaluate(FITS),
               f'{tag}: the result: 8 / 15, 10 units, 4 levels, 7 questions to look at again, page fits')
            sb = pg.locator('#ymByUnit .ym-study'); hsb = [sb.nth(i).bounding_box()['height'] for i in range(sb.count())]
            ok(sb.count() >= 1 and min(hsb) >= 44 and all(inside(f'#ymByUnit .ph-ch[data-ch="{c}"] .ym-study') for c in pg.evaluate("[...document.querySelectorAll('#ymByUnit .ph-ch')].filter(e=>e.querySelector('.ym-study')).map(e=>e.dataset.ch)")),
               f'{tag}: {sb.count()} "Study unit" buttons, each at least 44 px tall ({min(hsb):.0f}) and inside the screen')
            ok(pg.locator('#ymReview .ym-your').count() == 7 and pg.locator('#ymReview .ym-right').count() == 7 and pg.locator('#ymReview .mk-hint').count() == 7 and pg.evaluate('mockTests.length===1&&!localStorage.getItem("mockRun:y10:local")'),
               f'{tag}: the review shows the answer typed, the right answer and the working of the 7; the paper in progress is gone')
            shot('result')
            pg.evaluate("document.querySelector('#ymByUnit .ym-study').click()"); pg.wait_for_selector('#lessonView', state='visible')
            ok(pg.evaluate("currentChapter&&currentChapter.id>0&&ACTIVE.id==='y10'"), f'{tag}: a "Study unit" button opens the unit')
            pg.evaluate("goHome()"); pg.wait_for_selector('#ymCard0')
            ok(pg.locator('#todayBox .today-label').inner_text() == today0 and 'Review mistakes (0)' in pg.locator('#reviewCardSlot').inner_text() and not pg.evaluate(BANK_SHOWN), f'{tag}: Today ({today0}) and Review mistakes (0) unchanged; no bank question on the home page')
            ok(pg.locator('#ymCard0 .ab-part.done').count() == 1 and '8 / 15' in pg.locator('#ymCard0 .ab-part.done').inner_text() and pg.locator('#ymLastReview').count() == 1, f'{tag}: the paper done is ticked with its score, and "See the review" shows')
            # ---- the figure question (A2 question 5)
            pg.click('#ymCard0 [data-paper="A2"]'); pg.click('#ymUntimed'); pg.wait_for_selector('#ymCard'); pg.evaluate('ymGo(4)'); pg.wait_for_selector('#ymNum:has-text("Question 5")')
            r = pg.evaluate("(()=>{const c=document.getElementById('ymCard').getBoundingClientRect(),f=document.querySelector('#ymCard svg'),fr=f&&f.getBoundingClientRect();return{fig:!!f,inside:fr&&fr.left>=c.left-0.5&&fr.right<=c.right+0.5&&fr.height>20,scroll:document.documentElement.scrollWidth<=innerWidth,time:document.getElementById('ymTimer').textContent};})()")
            ok(r['fig'] and r['inside'] and r['scroll'] and r['time'] == '0:00', f'{tag}: the figure question (A2 question 5) shows its figure inside the card, no sideways scroll, untimed clock')
            shot('figure')
            # ---- a time-out by the clock
            pg.evaluate("ymDrop();goHome()"); pg.wait_for_selector('#ymCard0'); pg.click('#ymCard0 [data-paper="B1"]'); pg.click('#ymTimed'); pg.wait_for_selector('#ymCard')
            pg.fill('#qi_m', '7'); pg.clock.run_for(25 * 60000 + 5000); pg.wait_for_timeout(50)
            ok('low' in (pg.get_attribute('#ymTimer', 'class') or '') and '5 minutes left' in pg.locator('#ymNote').inner_text(), f'{tag}: with 5 minutes left the clock turns red and says "5 minutes left."')
            shot('warning')
            pg.clock.run_for(5 * 60000 + 2000); pg.wait_for_selector('#ymAuto')
            ok('0 / 15' in pg.locator('#ymScore').inner_text() and 'The time ran out' in pg.locator('#ymAuto').inner_text() and pg.evaluate("mockTests.length===2&&mockTests[1].autoSubmitted&&mockTests[1].secondsUsed===1800") and pg.evaluate(FITS),
               f'{tag}: at 0 the paper is submitted by itself (30:00 used), the result says the time ran out')
            shot('timeout')
            # ---- the Parent view section
            pg.evaluate("showView('parentView');document.getElementById('parentView').innerHTML='<div class=\"me-wrap\">'+ymParentHtml(mockTests)+'</div>'")
            ok(pg.locator('#phY10MockTable tbody tr').count() == 2 and pg.evaluate(FITS) and 'time ran out' in pg.locator('#phY10MockTable').inner_text(), f'{tag}: the Parent view section: 2 rows, the time-out noted, fits the screen')
            shot('parent')
            # ---- all 90 questions and workings
            bad = pg.evaluate(SHOW_ALL)
            ok(not bad, f'{tag}: all 90 questions with their answer lines and workings fit their card, no sideways scroll' + (f' — {bad[:4]}' if bad else ''))
            pg.evaluate("goHome()")
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
