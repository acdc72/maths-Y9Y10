"""Browser checks for the OC mock test (Phase 4a, docs/mock-test-4a.md), with Playwright's fake clock, signed out
(localStorage). At 320 and 390 px, light and dark:
  - s3 home: the OC mock test card (35 questions, A–E, no calculator; Timed (40 min) and Untimed, 44 px buttons); no card
    in Year 9, Years 3–4 or Years 7–8;
  - timed: the countdown runs; no hint, strategy, keypad, Tip line or right/wrong mark on screen (no question's hint or
    strategy text anywhere in the page text); choose, change, Flag, Next, Back and the 35-box grid; the screen fits;
  - reload: Resume test (the clock kept running), the answers, flags and place kept; course switching and the Parent view
    are blocked (message); the 5-minute warning; at 0 the paper is submitted and the result shown;
  - result: score / 35, mode, time used; the review lists only the wrong and unanswered questions, in paper order, with the
    choice or "Not answered", the correct letter and option, the hint and the strategy;
  - Today, Review mistakes, chapter scores and Mark Done unchanged;
  - untimed: time used; Submit with blanks asks "N questions not answered. Submit anyway?" (Keep going / Submit); reload
    resumes; discard asks first and stores nothing; the end time passing while away submits the paper on return;
  - the Parent view's "OC mock tests" list (newest first) fits the screen;
  - Phase 4b-1: a paper with OC bank questions (content/oc.js, loaded when the paper is built): each oc question shows its
    text, figure and 5 options, no hint, and fits; answered wrong and submitted, each oc question is in the review with the
    answer given, the key, the hint, the strategy and its figure, and fits;
  - no page errors.
Screenshots go to the given folder (tests/output/mock-4a); at 320 px, every OC bank figure (light and dark, drawn by the
test-only gallery course fxoc; every figure is drawn and checked, the batch-3 ones saved, Phase 4b-3) and one review of an oc question
also go to tests/output/oc-4b3. Usage: python mock_4a_ui.py [url] [shots]"""
import sys, os, re, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'output', 'mock-4a')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FITS = "document.documentElement.scrollWidth<=innerWidth"
# every hint and strategy of the paper's questions, as plain text, that shows in the page's visible text
LEAK = """(()=>{const t=document.body.innerText.replace(/\\s+/g,' '),r=mkRun;if(!r)return ['no run'];const out=[];
  for(const id of r.qids){const q=(typeof mkQ==='function'?mkQ:id=>QBYID.get(id))(id);if(!q)continue;for(const s of [q.h,q.strategy]){if(!s)continue;
    const p=plainText(String(s).replace(/<br>/g,' ')).replace(/\\s+/g,' ').trim();for(const part of p.split(/[.:]/).map(x=>x.trim()).filter(x=>x.length>=25))if(t.includes(part))out.push(part);}}return out;})()"""
STATE = "(()=>{const L=readLocal('s3');return JSON.stringify({m:mistakes,s:chapterScores,p:progress,h:history,g:goalByDay,d:disputes,lm:L.mistakes,ls:L.scores,lp:L.progress,lh:L.history,lg:L.goalByDay});})()"
FIG_INDEX = "mkRun.qids.findIndex(id=>{const q=(typeof mkQ==='function'?mkQ:id=>QBYID.get(id))(id);return q&&q.fig;})"

OC_SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'oc-4b3')
OC_N = "MOCK_BLUEPRINT.sources.find(s=>s.id==='oc').n"   # oc questions in a paper (Phase 4b-3: 20)
# the OC bank shown as a TEST-ONLY course (as in figure_labels_ui.py), for the figure screenshots only
FXOC = """()=>loadOcBank().then(()=>{COURSES.some(c=>c.id==='fxoc')||COURSES.push({id:'fxoc',title:'Fixture OC bank',navTitle:'Fixture',short:'Fixture',ready:true,loaded:true,file:'',
  version:'test',unitWord:'units',keypad:false,pick:{OC:50},levelNames:{OC:'OC-style'},units:[{id:1,num:'OC bank',title:'OC bank (test only)',strand:'Number and algebra',concepts:[],
  questionPool:OC_BANK.questions.map(q=>Object.assign({},q,{ch:1}))}]});return true;})"""
MQ = "(typeof mkQ==='function'?mkQ:id=>QBYID.get(id))"
DEVICES = [('phone320', {'width': 320, 'height': 640}), ('iphone390', {'width': 390, 'height': 844})]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg0 = b.new_page(); pg0.goto(base); has = pg0.evaluate("typeof MOCK_BLUEPRINT!=='undefined'"); pg0.close()
    if not has:  # main before Phase 4a (with --live before the merge)
        ok(True, 'this page has no OC mock test yet (main before Phase 4a): nothing to check'); DEVICES = []
    for dev, vp in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=True, has_touch=True); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.clock.install(time='2026-12-15T09:00:00+11:00')
            shot = lambda name, full=True: pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-{name}.png'), full_page=full)
            def el_shot(sel, name):
                pg.locator(sel).first.scroll_into_view_if_needed(); pg.locator(sel).first.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-{name}.png'))
            def home_s3():
                pg.wait_for_function("ACTIVE.id==='s3'&&ACTIVE.loaded", timeout=10000); pg.wait_for_selector('#mockCard', timeout=10000)
            pg.goto(base); pg.evaluate("localStorage.clear();localStorage.setItem('courseCurrent','s3')"); pg.reload(); home_s3()
            # ---- start card
            card = pg.locator('#mockCard'); txt = card.inner_text()
            hs = [pg.locator(s).bounding_box()['height'] for s in ['#mkTimed', '#mkUntimed']]
            ok('OC mock test' in txt and '35 questions, multiple choice A–E, no calculator.' in txt and pg.locator('#mkTimed').inner_text() == 'Timed (40 min)'
               and pg.locator('#mkUntimed').inner_text() == 'Untimed' and min(hs) >= 44 and pg.evaluate(FITS), f'{tag}: s3 home: the OC mock test card, Timed (40 min) and Untimed (buttons {min(hs):.0f} px tall), page fits')
            el_shot('#mockCard', 'start-card')
            # ---- the card only in s3
            seen = {}
            for cid in ['s4', 's2', 'y9']:
                pg.click(f'#coursePick [data-course="{cid}"]'); pg.wait_for_function(f"ACTIVE.id==='{cid}'", timeout=10000); pg.wait_for_timeout(100)
                seen[cid] = pg.locator('#mockCard').count()
            pg.click('#coursePick [data-course="s3"]'); home_s3()
            ok(seen == {'s4': 0, 's2': 0, 'y9': 0}, f'{tag}: no OC mock test card in Years 7–8, Years 3–4 or Year 9 ({seen})')
            state0 = pg.evaluate(STATE); today0 = pg.locator('#todayBox .today-label').inner_text()
            # ---- timed test
            pg.click('#mkTimed'); pg.wait_for_selector('#mkCard')
            t0 = pg.locator('#mkTimer').inner_text(); pg.clock.run_for(3000); t1 = pg.locator('#mkTimer').inner_text()
            ok(t0 == '40:00' and re.match(r'39:5\d', t1) and 'Question 1 of 35' in pg.locator('#mkPos').inner_text(), f'{tag}: Timed: question 1 of 35, the countdown runs ({t0} → {t1})')
            ok(pg.locator('#testView .q-hint, #testView .hint-btn, #testView .sym-bar, #testView .sym-tip, #testView .q-feedback').count() == 0 and pg.evaluate(LEAK) == [],
               f'{tag}: no hint, strategy, keypad, Tip line or right/wrong mark during the test (no hint or strategy text in the page)')
            ok(pg.locator('#mkCard .mk-opt').count() == 5 and pg.locator('#mkGrid .mk-cell').count() == 35 and pg.evaluate(FITS), f'{tag}: 5 options, the 35-box grid, the screen fits')
            pg.click('#mk_C'); pg.click('#mk_B')
            ok(pg.get_attribute('#mk_B', 'aria-pressed') == 'true' and pg.get_attribute('#mk_C', 'aria-pressed') == 'false' and 'ans' in pg.get_attribute('#mkGrid .mk-cell[data-i="0"]', 'class'),
               f'{tag}: an answer is chosen and changed (C then B); the grid box shows answered')
            pg.click('#mkFlag'); ok(pg.get_attribute('#mkFlag', 'aria-pressed') == 'true' and 'flag' in pg.get_attribute('#mkGrid .mk-cell[data-i="0"]', 'class'), f'{tag}: Flag marks the question and its grid box')
            pg.click('#mkNext'); ok('Question 2 of 35' in pg.locator('#mkPos').inner_text(), f'{tag}: Next → question 2')
            pg.click('#mkBack'); ok('Question 1 of 35' in pg.locator('#mkPos').inner_text() and pg.get_attribute('#mk_B', 'aria-pressed') == 'true', f'{tag}: Back → question 1, the answer kept')
            fi = pg.evaluate(FIG_INDEX)
            if fi >= 0:
                pg.click(f'#mkGrid .mk-cell[data-i="{fi}"]'); ok(f'Question {fi + 1} of 35' in pg.locator('#mkPos').inner_text() and pg.locator('#mkCard svg, #mkCard table').count() >= 1 and pg.evaluate(FITS),
                                                               f'{tag}: the grid jumps to question {fi + 1}, shown with its figure; fits')
                shot('question-figure', False)
            else:
                ok(True, f'{tag}: (no question with a figure in this paper)')
            pg.click('#mkGrid .mk-cell[data-i="4"]'); ok('Question 5 of 35' in pg.locator('#mkPos').inner_text() and pg.get_attribute('#mkGrid .mk-cell[data-i="4"]', 'aria-current') == 'true', f'{tag}: the grid jumps to question 5')
            el_shot('#mkGrid', 'grid')
            # ---- reload: resume, the clock kept running
            pg.clock.run_for(10 * 60000 - 3000); pg.reload(); home_s3()
            rtxt = pg.locator('#mockCard').inner_text()
            m = re.search(r'1 of 35 answered, (\d+):(\d\d) left', rtxt); secs = int(m.group(1)) * 60 + int(m.group(2)) if m else -1
            ok(pg.locator('#mkResume').count() == 1 and pg.locator('#mkDiscard').count() == 1 and pg.locator('#mkTimed').count() == 0 and 1790 <= secs <= 1809,
               f'{tag}: reload: Resume test and Discard; about 30:00 left, within 10 s (the clock kept running: {m.group(1) + ":" + m.group(2) if m else "?"})')
            el_shot('#mockCard', 'resume-card')
            # ---- blocked: course switch and Parent view
            pg.click('#coursePick [data-course="s4"]'); pg.wait_for_timeout(200)
            ok(pg.evaluate("ACTIVE.id") == 's3' and 'Finish or discard the OC mock test first.' in pg.locator('#courseMsg').inner_text(), f'{tag}: a course switch is blocked during the test (message)')
            # study pages wait too: tap a unit card, and the Review mistakes card
            pg.evaluate("document.getElementById('toast')&&(document.getElementById('toast').textContent='')")
            pg.locator('#chapterGrid .chapter-card').first.click(); pg.wait_for_timeout(200)
            ok(not pg.locator('#lessonView').is_visible() and pg.locator('#homeView').is_visible() and pg.locator('#toast').inner_text() == 'Finish or discard the OC mock test first.',
               f'{tag}: tapping a unit card during the test: the message, no unit page')
            pg.evaluate("document.getElementById('toast').textContent=''"); pg.locator('#reviewCardSlot .review-card').click(); pg.wait_for_timeout(200)
            ok(not pg.locator('#lessonView').is_visible() and pg.locator('#toast').inner_text() == 'Finish or discard the OC mock test first.', f'{tag}: Review mistakes during the test: the message, no question page')
            pg.click('#navMe'); pg.wait_for_timeout(150); ok(pg.locator('#meView').is_visible(), f'{tag}: Me opens during the test'); pg.click('#navBack'); pg.wait_for_selector('#mkResume')
            pg.evaluate("parentStudents=[{uid:'u1',name:'Test Student A',data:{}}];renderParentNav()"); pg.click('#navParent'); pg.wait_for_timeout(200)
            ok(not pg.locator('#parentView').is_visible() and 'Finish or discard' in pg.locator('#toast').inner_text(), f'{tag}: the Parent view is blocked during the test (message)')
            pg.evaluate("parentStudents=[];renderParentNav()")
            pg.click('#mkResume'); pg.wait_for_selector('#mkCard')
            ok('Question 5 of 35' in pg.locator('#mkPos').inner_text() and re.match(r'30:0\d|29:5\d', pg.locator('#mkTimer').inner_text()), f'{tag}: Resume: back at question 5 with the time left')
            pg.click('#mkGrid .mk-cell[data-i="0"]'); ok(pg.get_attribute('#mk_B', 'aria-pressed') == 'true' and pg.get_attribute('#mkFlag', 'aria-pressed') == 'true', f'{tag}: after reload the answer and the flag are kept')
            # answer question 2 right, for the score
            pg.click('#mkGrid .mk-cell[data-i="1"]'); key2 = pg.evaluate("(typeof mkQ==='function'?mkQ:id=>QBYID.get(id))(mkRun.qids[1]).a"); pg.click(f'#mk_{key2}')
            # ---- 5-minute warning
            left = pg.evaluate("Date.parse(mkRun.endsAt)-Date.now()"); pg.clock.run_for(int(left) - 5 * 60000 + 1500)
            ok('5 minutes left' in pg.locator('#mkNote').inner_text() and '5 minutes left' in pg.locator('#toast').inner_text() and 'low' in pg.get_attribute('#mkTimer', 'class'), f'{tag}: the 5-minute warning')
            shot('five-minute-warning', False)
            # ---- at 0: submitted
            pg.clock.run_for(5 * 60000 + 1500); pg.wait_for_selector('#mkResult')
            t = pg.evaluate("mockTests[mockTests.length-1]"); key1 = pg.evaluate(f"(typeof mkQ==='function'?mkQ:id=>QBYID.get(id))({json.dumps(t['qids'][0])}).a")
            ok(t['autoSubmitted'] and t['secondsUsed'] == 2400 and t['answers'][0] == 'B' and t['answers'][1] == key2 and t['score'] == 1 + (key1 == 'B') and 'The time ran out' in pg.locator('#mkResult').inner_text(),
               f'{tag}: at 0 the paper is submitted with the saved answers; the result says the time ran out')
            ok(pg.locator('#mkScore').inner_text() == f"{t['score']} / 35" and 'Timed' in pg.locator('#mkMeta').inner_text() and 'time used 40:00' in pg.locator('#mkMeta').inner_text(), f'{tag}: result: score / 35, mode, time used')
            shot('result', False)
            revs = pg.evaluate("[...document.querySelectorAll('#mkReview .mk-rev')].map(e=>+e.dataset.i)")
            want = pg.evaluate("(()=>{const t=mockTests[mockTests.length-1];return t.qids.map((id,i)=>i).filter(i=>t.answers[i]!==(typeof mkQ==='function'?mkQ:id=>QBYID.get(id))(t.qids[i]).a);})()")
            ok(revs == want and len(revs) == 35 - t['score'], f'{tag}: the review lists only the wrong and unanswered questions, in paper order ({len(revs)})')
            r0 = pg.locator('#mkReview .mk-rev').first.inner_text(); nh = pg.evaluate("[...document.querySelectorAll('#mkReview .mk-rev')].filter(e=>e.querySelector('.mk-hint')&&e.querySelector('.mk-strat')).length")
            ok(('Your answer:' in r0) and ('Correct answer:' in r0) and nh == len(revs) and 'Not answered' in pg.locator('#mkReview').inner_text() and pg.evaluate(FITS),
               f'{tag}: each review item: the choice or "Not answered", the correct letter and option, the hint and the strategy; fits')
            el_shot('#mkReview .mk-rev', 'review')
            pg.click('#mkResult .q-submit'); pg.wait_for_selector('#mockCard')
            ok(pg.evaluate(STATE) == state0 and pg.locator('#todayBox .today-label').inner_text() == today0, f'{tag}: Today, Review mistakes, chapter scores and Mark Done unchanged')
            pg.locator('#chapterGrid .chapter-card').first.click(); pg.wait_for_timeout(200)
            ok(pg.locator('#lessonView').is_visible(), f'{tag}: after submit a unit opens again'); pg.click('#navBack'); pg.wait_for_selector('#mockCard')
            ok(re.search(r'Last: \d+ / 35, timed, 15 Dec', pg.locator('#mkLast').inner_text()), f'{tag}: home: the last result')
            # ---- untimed: time used, blank warning, reload resumes, submit
            pg.click('#mkUntimed'); pg.wait_for_selector('#mkCard')
            u0 = pg.locator('#mkTimer').inner_text(); pg.clock.run_for(65000); u1 = pg.locator('#mkTimer').inner_text()
            ok(u0 == '0:00' and u1 == '1:05' and 'Time used' in pg.locator('.mk-clock').inner_text(), f'{tag}: Untimed: time used ({u0} → {u1})')
            ka = pg.evaluate("(typeof mkQ==='function'?mkQ:id=>QBYID.get(id))(mkRun.qids[0]).a"); pg.click(f'#mk_{ka}'); pg.click('#mkSubmit')
            ok(pg.locator('#mkAskText').inner_text() == '34 questions are not answered. Submit anyway?' and pg.locator('#mkSubmitYes').is_visible() and pg.locator('#mkKeep').is_visible(), f'{tag}: Submit with blanks: "34 questions are not answered. Submit anyway?"')
            el_shot('#mkAsk', 'blank-warning')
            pg.click('#mkKeep'); ok(pg.locator('#mkAskText').count() == 0 and pg.evaluate("!!mkRun"), f'{tag}: Keep going: back to the test')
            pg.reload(); home_s3(); ok(pg.locator('#mkResume').count() == 1 and 'untimed' in pg.locator('#mkInProgress').inner_text(), f'{tag}: untimed: reload shows Resume test')
            pg.click('#mkResume'); pg.wait_for_selector('#mkCard')
            ok(pg.get_attribute(f'#mk_{ka}', 'aria-pressed') == 'true', f'{tag}: untimed: the answer is kept after reload')
            pg.click('#mkSubmit'); pg.click('#mkSubmitYes'); pg.wait_for_selector('#mkResult')
            ok(pg.locator('#mkScore').inner_text() == '1 / 35' and 'Untimed' in pg.locator('#mkMeta').inner_text(), f'{tag}: untimed submitted: 1 / 35')
            # ---- discard
            pg.click('#mkResult .q-submit'); pg.click('#mkUntimed'); pg.wait_for_selector('#mkCard'); pg.click('#mkLeave'); pg.wait_for_selector('#mkDiscard')
            n0 = pg.evaluate("mockTests.length"); pg.click('#mkDiscard'); ok(pg.locator('#mkDiscardYes').is_visible(), f'{tag}: Discard asks first')
            pg.click('#mkDiscardYes'); pg.wait_for_selector('#mkTimed')
            ok(pg.evaluate("mockTests.length") == n0 and pg.evaluate("localStorage.getItem('mockRun:s3:local')") is None, f'{tag}: discarded: nothing stored in results, the paper is gone')
            # ---- the end time passes while away: submitted on return
            pg.click('#mkTimed'); pg.wait_for_selector('#mkCard'); pg.click('#mk_A')
            pg.goto('about:blank'); pg.clock.fast_forward('41:00'); pg.goto(base); pg.wait_for_selector('#mkResult', timeout=15000)
            t3 = pg.evaluate("mockTests[mockTests.length-1]")
            ok(t3['autoSubmitted'] and t3['answers'][0] == 'A' and pg.locator('#mkAuto').is_visible() and pg.evaluate("localStorage.getItem('mockRun:s3:local')") is None, f'{tag}: the end time passed while away: on return the paper is submitted and the result shown')
            # ---- Parent view list (a made-up student with this device's results)
            pg.click('#mkResult .q-submit'); pg.wait_for_selector('#mockCard')
            pg.evaluate("parentStudents=[{uid:'u1',name:'Test Student A',data:withCourse(COURSES[0],()=>cleanStudent({displayName:'Test Student A'},{})),courses:{s3:withCourse(courseById('s3'),()=>pickF(cleanStudent({},{mockTests}),COURSE_FIELDS))}}];parentCourse='s3';renderParentNav()")
            pg.click('#navParent'); pg.wait_for_selector('#phMock')
            rows = pg.evaluate("[...document.querySelectorAll('#phMockTable tbody tr')].map(r=>r.dataset.id)")
            ok(rows == pg.evaluate("mockTests.map(t=>t.id).reverse()") and len(rows) == 3 and pg.evaluate(FITS), f'{tag}: Parent view: OC mock tests, newest first ({len(rows)} rows), fits')
            el_shot('#phMock', 'parent-list')
            # ---- Phase 4b-1: a paper with OC bank questions runs and reviews on this screen
            if pg.evaluate("typeof OC_BANK!=='undefined'"):
                pg.evaluate('goHome()'); pg.wait_for_selector('#mockCard'); pg.click('#mkUntimed'); pg.wait_for_selector('#mkCard')
                ocs = pg.evaluate("mkRun.qids.map((id,i)=>[id,i]).filter(x=>/^oc-/.test(x[0])).map(x=>x[1])")
                n_oc = pg.evaluate(OC_N)
                ok(len(ocs) == n_oc == 20 and pg.evaluate("OC_BANK.loaded"), f'{tag}: a paper with OC bank questions: {len(ocs)} of 35 (the bank loaded when the paper was built)')
                bad = []; first_fig = None
                for k, i in enumerate(ocs):
                    pg.click(f'#mkGrid .mk-cell[data-i="{i}"]'); pg.wait_for_function(f"document.getElementById('mkCard').dataset.i==='{i}'")
                    q = pg.evaluate(f"{MQ}(mkRun.qids[{i}])")
                    c = pg.evaluate("(()=>{const c=document.getElementById('mkCard');return {html:c.innerHTML,opts:c.querySelectorAll('.mk-opt').length,fig:!!c.querySelector('figure'),hint:!!c.querySelector('.q-hint')}})()")
                    if not (q['q'] in c['html'] and c['opts'] == 5 and c['fig'] == bool(q.get('fig')) and not c['hint'] and pg.evaluate(FITS)): bad.append(q['id'])
                    if q.get('fig') and first_fig is None: first_fig = i; el_shot('#mkCard', 'oc-question')
                    wrong = 'ABCDE'[('ABCDE'.index(q['a']) + 1) % 5]; pg.click(f'#mk_{wrong}')
                ok(not bad, f'{tag}: each oc question on the test screen: its text, its figure (when it has one), 5 options, no hint; the page fits' + (f' — {bad}' if bad else ''))
                pg.click('#mkSubmit'); pg.click('#mkSubmitYes'); pg.wait_for_selector('#mkResult')
                rv = pg.evaluate("""[...document.querySelectorAll('#mkReview .mk-rev')].filter(e=>/^oc-/.test(e.dataset.q)).map(e=>{const q=mkQ(e.dataset.q);
                  return {id:e.dataset.q,ok:e.innerHTML.includes(q.q)&&e.querySelectorAll('.mk-ro').length===5&&!!e.querySelector('.mk-ro.ok')&&!!e.querySelector('.mk-ro.bad')&&/Your answer:/.test(e.innerText)
                    &&e.innerText.includes('Correct answer: '+q.a)&&!!e.querySelector('.mk-hint')&&!!e.querySelector('.mk-strat')&&!!e.querySelector('figure')===!!q.fig}})""")
                ok(len(rv) == n_oc and all(x['ok'] for x in rv) and pg.evaluate(FITS), f'{tag}: the review: every oc question answered wrong is listed ({len(rv)}) with the answer given, the key and its option, the hint, the strategy and its figure; fits')
                if dev == 'phone320':
                    os.makedirs(OC_SHOTS, exist_ok=True)
                    sel = pg.evaluate("(()=>{const e=[...document.querySelectorAll('#mkReview .mk-rev')].find(e=>/^oc-/.test(e.dataset.q)&&e.querySelector('figure'))||[...document.querySelectorAll('#mkReview .mk-rev')].find(e=>/^oc-/.test(e.dataset.q));return e?e.dataset.q:''})()")
                    pg.locator(f'#mkReview .mk-rev[data-q="{sel}"]').scroll_into_view_if_needed(); pg.locator(f'#mkReview .mk-rev[data-q="{sel}"]').screenshot(path=os.path.join(OC_SHOTS, f'{scheme}-review-{sel}.png'))
                    # every OC bank figure at 320 px, through the test-only gallery course
                    pg.evaluate('goHome()'); pg.wait_for_selector('#mockCard'); pg.evaluate(FXOC); pg.evaluate("switchCourse('fxoc')"); pg.wait_for_function("ACTIVE.id==='fxoc'", timeout=10000)
                    pg.evaluate('renderGallery()'); pg.wait_for_selector('.gal-item'); ids = pg.evaluate("[...document.querySelectorAll('.gal-item[id^=\"g_oc-\"]')].map(e=>e.id)")
                    new = set(pg.evaluate("OC_BANK.questions.slice(100).filter(q=>q.fig).map(q=>'g_'+q.id)"))   # batch 3: the questions after the first 100
                    for gid in ids:
                        if gid in new: pg.locator('#' + gid).scroll_into_view_if_needed(); pg.locator('#' + gid).screenshot(path=os.path.join(OC_SHOTS, f'{scheme}-{gid[2:]}.png'))
                    n_fig = pg.evaluate("OC_BANK.questions.filter(q=>q.fig).length")
                    ok(len(ids) == n_fig and new <= set(ids) and len(new) >= 7 and pg.evaluate(FITS), f'{tag}: every OC bank figure drawn at 320 px ({len(ids)} of {n_fig}); the {len(new)} batch-3 figures saved to tests/output/oc-4b3')
                    pg.evaluate("switchCourse('s3')"); pg.wait_for_function("ACTIVE.id==='s3'", timeout=10000)
            ok(not errs, f'{tag}: no page errors {errs[:2]}')
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
