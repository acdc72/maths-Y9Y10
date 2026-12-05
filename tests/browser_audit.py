"""Playwright display + behaviour audit on iPhone, iPad and laptop, light and dark.
Usage: python browser_audit.py [url] [screenshots_dir]   (default http://localhost:8000/, tests/output/screenshots)"""
import sys, json, os, re
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
DEVICES = {'iphone': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True),
           'ipad': dict(viewport={'width': 820, 'height': 1180}, device_scale_factor=2, is_mobile=True, has_touch=True),
           'laptop': dict(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)}
report = {'console': [], 'overflow': [], 'checks': []}

def hscroll(page):
    return page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for dev, opts in DEVICES.items():
        for scheme in ('light', 'dark'):
            ctx = br.new_context(color_scheme=scheme, **opts)
            page = ctx.new_page()
            page.on('console', lambda m, d=dev, s=scheme: m.type in ('error', 'warning') and report['console'].append(f'{d}/{s} {m.type}: {m.text[:200]}'))
            page.on('pageerror', lambda e, d=dev, s=scheme: report['console'].append(f'{d}/{s} PAGEERROR: {e}'))
            page.goto(url); page.wait_for_selector('.chapter-card'); page.wait_for_timeout(800)
            page.screenshot(path=f'{shots}/{dev}-{scheme}-home.png')
            o = hscroll(page)
            if o > 0: report['overflow'].append(f'{dev}/{scheme} home overflows by {o}px')
            # every chapter, both tabs (overflow + errors); screenshots for chapter 1
            n = page.evaluate('CHAPTERS.length')
            for i in range(n):
                page.evaluate(f'openChapter(CHAPTERS[{i}])'); page.wait_for_timeout(50)
                page.evaluate("document.querySelectorAll('.concept-card').forEach(c=>c.classList.add('open'))")
                o = hscroll(page)
                if o > 0: report['overflow'].append(f'{dev}/{scheme} ch idx{i} summary overflows by {o}px')
                if i == 0: page.screenshot(path=f'{shots}/{dev}-{scheme}-summary.png', full_page=False)
                page.evaluate("switchTab('practice')"); page.wait_for_timeout(50)
                o = hscroll(page)
                if o > 0: report['overflow'].append(f'{dev}/{scheme} ch idx{i} practice overflows by {o}px')
                if i == 0:
                    page.locator('#qi_0').scroll_into_view_if_needed()
                    page.evaluate("window.scrollBy(0,-120)")
                    page.screenshot(path=f'{shots}/{dev}-{scheme}-practice.png')
                    sizes = page.evaluate("[...document.querySelectorAll('#qc_0 .sym-btn')].map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),Math.round(r.top)]})")
                    rows = len(set(t for _, _, t in sizes))
                    small = [s for s in sizes if s[0] < 36 or s[1] < 36]
                    report['checks'].append(f'{dev}/{scheme} toolbar: {len(sizes)} buttons, {rows} row(s), undersized={small}')
                page.evaluate('goHome()')
            ctx.close()
    # behaviour checks on laptop
    ctx = br.new_context(viewport={'width': 1366, 'height': 768}); page = ctx.new_page()
    page.goto(url); page.wait_for_selector('.chapter-card')
    res = page.evaluate("""() => {
      const out = [];
      // regen composition, duplicates, small pools
      CHAPTERS.forEach(ch => { for (let r = 0; r < 30; r++) { const qs = pickQuestions(ch.questionPool);
        const c = {A:0,B:0,C:0,D:0}; qs.forEach(q => c[q.s]++);
        const pool = {A:0,B:0,C:0,D:0}; ch.questionPool.forEach(q => pool[q.s]++);
        const want = {A:Math.min(5,pool.A),B:Math.min(5,pool.B),C:Math.min(3,pool.C),D:Math.min(2,pool.D)};
        if (JSON.stringify(c) !== JSON.stringify(want)) { out.push('ch'+ch.id+' bad mix '+JSON.stringify(c)); break; }
        if (new Set(qs).size !== qs.length) { out.push('ch'+ch.id+' duplicate in set'); break; } } });
      CHAPTERS.forEach(ch => { const pool = {A:0,B:0,C:0,D:0}; ch.questionPool.forEach(q => pool[q.s]++);
        const short = Object.entries({A:5,B:5,C:3,D:2}).filter(([k,v]) => pool[k] < v).map(([k,v]) => k+':'+pool[k]+'/'+v);
        if (short.length) out.push('ch'+ch.id+' pool smaller than set size: '+short.join(' ')); });
      return out; }""")
    report['checks'] += res
    page.evaluate('openChapter(CHAPTERS[0])'); page.evaluate("switchTab('practice')")
    q0 = page.evaluate('currentQuestions[0].a')
    page.locator('#qc_0 .q-submit').click()
    report['checks'].append('empty input check shows feedback? ' + str(page.evaluate("document.getElementById('qf_0').className")))
    page.fill('#qi_0', 'zzz'); page.press('#qi_0', 'Enter')
    report['checks'].append('Enter with wrong answer -> ' + page.evaluate("document.getElementById('qf_0').className"))
    page.fill('#qi_0', q0); page.press('#qi_0', 'Enter')
    report['checks'].append('Enter with right answer -> ' + page.evaluate("document.getElementById('qf_0').className + ' disabled=' + document.getElementById('qi_0').disabled + ' score=' + document.getElementById('score-display').textContent"))
    page.locator('#qc_0 .q-submit').click()
    report['checks'].append('re-check after correct -> score=' + page.evaluate("document.getElementById('score-display').textContent"))
    page.locator('#hb_1').click()
    report['checks'].append('hint button -> ' + page.evaluate("document.getElementById('qh_1').className"))
    page.locator('.hint-all-btn').click()
    report['checks'].append('All Hints -> shown ' + str(page.evaluate("document.querySelectorAll('.q-hint.show').length")) + ' of ' + str(page.evaluate('currentQuestions.length')))
    # toolbar real taps: focus stays, inserts mid-text
    page.fill('#qi_2', 'x+3'); page.evaluate("document.getElementById('qi_2').setSelectionRange(1,1)")
    page.locator('#qc_2 .sym-btn').first.click()
    report['checks'].append('toolbar tap -> value=' + page.evaluate("document.getElementById('qi_2').value") + ' focused=' + str(page.evaluate("document.activeElement.id")) + ' caret=' + str(page.evaluate("document.getElementById('qi_2').selectionStart")))
    page.locator('.mark-done-btn').click()
    report['checks'].append('mark done -> localStorage ' + page.evaluate("localStorage.getItem('y9progress')+' '+localStorage.getItem('y9scores')"))
    page.reload(); page.wait_for_selector('.chapter-card'); page.wait_for_timeout(500)
    report['checks'].append('after reload -> ' + page.evaluate("document.getElementById('progressLabel').textContent + ' | ch1 card done=' + document.querySelector('.chapter-card').classList.contains('done')"))
    report['checks'].append('initial label in HTML: ' + page.evaluate("fetch(location.href).then(r=>r.text()).then(t=>(t.match(/id=\"progressLabel\">([^<]*)/)||[])[1])"))
    ctx.close(); br.close()
print(json.dumps(report, indent=1, ensure_ascii=False))
# ---- pass/fail
C = report['checks']; res = []
def t(cond, msg): res.append((bool(cond), msg)); print(('PASS ' if cond else 'FAIL ') + msg)
t(not report['console'], 'no console errors or warnings (3 devices x 2 schemes, every chapter)')
t(not report['overflow'], 'no horizontal scroll on any page (3 devices x 2 schemes)')
for dev in DEVICES:
    for scheme in ('light', 'dark'):
        line = next((c for c in C if c.startswith(f'{dev}/{scheme} toolbar')), '')
        t('11 buttons' in line and 'undersized=[]' in line, f'{dev}/{scheme}: 11 toolbar buttons, none under 36px')
t(not any(c.startswith('ch') for c in C), 'New Questions: 5A+5B+3C+2D, no duplicates, pools big enough (30 draws per chapter)')
has = lambda pre, *subs: any(c.startswith(pre) and all(x in c for x in subs) for c in C)
t(any(c.startswith('empty input') and 'show' not in c.split('? ')[1] for c in C), 'empty input: no feedback')
t(has('Enter with wrong', 'bad'), 'Enter with a wrong answer marks it wrong')
t(has('Enter with right', 'ok', 'disabled=true', 'score=1'), 'Enter with the right answer: correct, locked, score 1')
t(has('re-check after correct', 'score=1'), 're-checking a correct answer does not add to the score')
t(has('hint button', 'show'), 'hint button shows the hint')
t(any(c.startswith('All Hints') and len(set(re.findall(r'\d+', c))) == 1 for c in C), 'All Hints shows every hint')
t(has('toolbar tap', 'value=x²+3', 'focused=qi_2', 'caret=2'), 'toolbar tap inserts mid-text and keeps focus')
t(has('mark done', '"1":true'), 'Mark Done saves progress')
t(has('after reload', '1 / 18', 'done=true'), 'progress survives a reload')
print(f'RESULT {sum(c for c, _ in res)}/{len(res)}')
sys.exit(0 if all(c for c, _ in res) else 1)
