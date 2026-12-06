"""Browser checks for fix/tab-switch-and-rounding: switching Summary / Practice keeps typed answers, ticks, the set
score and Today; New Questions resets the set only; the Ch 10 note on the home page; the Ch 19 tip; a too-precise
reply is marked wrong. iPhone, iPad and laptop, light and dark.
Usage: python tab_switch_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp in [('iphone', {'width': 390, 'height': 844}), ('ipad', {'width': 820, 'height': 1180}), ('laptop', {'width': 1366, 'height': 768})]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(500)
            today = lambda: pg.inner_text('#todayBox').split('Today:')[1].split('/')[0].strip() if 'Today:' in pg.inner_text('#todayBox') else '?'

            # home: Ch 10 note between Ch 9 and Ch 11
            note = pg.evaluate("""(()=>{const n=document.querySelector('#chapterGrid .ch-note');if(!n)return null;
              return {text:n.textContent,prev:n.previousElementSibling.querySelector('.card-num').textContent,next:n.nextElementSibling.querySelector('.card-num').textContent,
              full:Math.abs(n.getBoundingClientRect().width-document.getElementById('chapterGrid').getBoundingClientRect().width)<2}})()""")
            ok(note and note['text'] == 'Ch 10 (Review and problem-solving) has no page of its own. Its questions are mixed into Ch 1–9, marked “Ch 10 review”.' and note['prev'] == 'Ch 9' and note['next'] == 'Ch 11',
               f'{tag}: home note after Ch 9, before Ch 11')
            ok(note and note['full'], f'{tag}: the note spans the full grid width')
            if dev == 'iphone': pg.locator('#chapterGrid .ch-note').first.scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-ch10-note.png'))

            # chapter 5: answer 3 right and 1 wrong in Practice
            pg.locator('.chapter-card', has_text='Ch 5').first.click(); pg.wait_for_timeout(200)
            pg.click('text=✏️ Practice'); pg.wait_for_timeout(200)
            qs = pg.evaluate("currentQuestions.map((q,i)=>({i,a:q.a,proof:isProof(q)})).filter(q=>!q.proof).slice(0,4)")
            for q in qs[:3]: pg.fill(f"#qi_{q['i']}", q['a']); pg.press(f"#qi_{q['i']}", 'Enter')
            pg.fill(f"#qi_{qs[3]['i']}", '999'); pg.press(f"#qi_{qs[3]['i']}", 'Enter')
            def state():
                return pg.evaluate("""(ids)=>({vals:ids.map(i=>document.getElementById('qi_'+i).value),
                  ticks:ids.map(i=>document.getElementById('qc_'+i).className),
                  fb:ids.map(i=>document.getElementById('qf_'+i).className),
                  score:document.getElementById('score-display').textContent,
                  qs:currentQuestions.map(q=>q.q).join('|')})""", [q['i'] for q in qs])
            s1, t1 = state(), today()
            ok(s1['score'] == '3' and t1 == '3', f'{tag}: 3 right: score 3, Today 3')
            pg.click('text=📖 Summary'); pg.wait_for_timeout(150)
            ok(pg.is_visible('#tabSummary .concept-card'), f'{tag}: Summary shows after switching')
            pg.click('text=✏️ Practice'); pg.wait_for_timeout(150)
            s2 = state()
            ok(s2['vals'] == s1['vals'], f'{tag}: typed answers kept after Summary -> Practice')
            ok(s2['ticks'] == s1['ticks'] and s2['fb'] == s1['fb'], f'{tag}: ticks and wrong marks kept')
            ok(s2['score'] == '3' and s2['qs'] == s1['qs'], f'{tag}: same questions, score still 3')
            ok(today() == '3', f'{tag}: Today unchanged by switching tabs')
            for q in qs[:3]: pg.click(f"#qc_{q['i']} .q-submit")
            pg.press(f"#qi_{qs[0]['i']}", 'Enter')
            ok(today() == '3' and pg.inner_text('#score-display') == '3', f'{tag}: re-checking correct answers adds nothing to Today or the score')
            # New Questions: fresh set, set score reset, Today kept
            pg.click('text=🔄 New Questions'); pg.wait_for_timeout(150)
            vals = pg.evaluate("[...document.querySelectorAll('.q-input')].map(x=>x.value).join('')")
            ok(pg.inner_text('#score-display') == '0' and vals == '' and pg.locator('.q-card.correct').count() == 0, f'{tag}: New Questions resets the set (score 0, empty inputs)')
            ok(today() == '3', f'{tag}: New Questions keeps Today')

            # rounding: chapter 13 "nearest degree"
            pg.click('text=← Home'); pg.wait_for_timeout(150)
            pg.evaluate("""(()=>{const ch=CHAPTERS.find(c=>c.id===13);openChapter(ch);
              currentQuestions=[ch.questionPool.find(q=>/nearest degree if tan/.test(q.q))];buildQuestions();switchTab('practice');})()""")
            pg.fill('#qi_0', '56.3'); pg.press('#qi_0', 'Enter')
            ok('bad' in pg.get_attribute('#qf_0', 'class'), f'{tag}: "56.3" marked wrong for the nearest degree')
            pg.fill('#qi_0', '56'); pg.press('#qi_0', 'Enter')
            ok('ok' in pg.get_attribute('#qf_0', 'class'), f'{tag}: "56" marked correct')

            # Ch 19 tip
            pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===19))"); pg.wait_for_timeout(150)
            pg.evaluate("document.querySelectorAll('#tabSummary .concept-card').forEach(c=>c.classList.add('open'))")
            ok('The median of an even number of data points is the average of the two middle values' in pg.inner_text('#tabSummary'), f'{tag}: Ch 19 median tip')

            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs, f'{tag}: no console errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
