"""Browser checks for fix/streak-rules: first-try feedback, the first-try note under the Today bar and in the Me panel,
and the "New goal ... starts tomorrow" message. iPhone, iPad and laptop, light and dark.
Usage: python first_try_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
NOTE = 'Only first-try correct answers without a hint count toward the daily goal.'
FB = "✅ Correct! (Only first-try answers count toward today's goal.)"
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
            today = lambda: pg.inner_text('#todayBox').split('Today:')[1].split('/')[0].strip()
            note = pg.locator('#todayBox .today-note')
            ok(note.is_visible() and note.inner_text() == NOTE, f'{tag}: first-try note under the Today bar')
            ok(pg.evaluate("(()=>{const n=document.querySelector('#todayBox .today-note'),bar=document.querySelector('#todayBox .today-bar');return n.getBoundingClientRect().top>=bar.getBoundingClientRect().bottom})()"),
               f'{tag}: the note sits below the bar')
            if dev == 'iphone': pg.locator('#todayBox').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-today-note.png'))

            pg.locator('.chapter-card', has_text='Ch 5').first.click(); pg.click('text=✏️ Practice'); pg.wait_for_timeout(150)
            qs = pg.evaluate("currentQuestions.map((q,i)=>({i,a:q.a,proof:isProof(q)})).filter(q=>!q.proof).slice(0,2)")
            a, c = qs[0], qs[1]
            pg.fill(f"#qi_{a['i']}", a['a']); pg.press(f"#qi_{a['i']}", 'Enter')
            ok(pg.inner_text(f"#qf_{a['i']}").strip() == '✅ Correct!', f'{tag}: right first time shows ✅ Correct!')
            pg.fill(f"#qi_{c['i']}", '999'); pg.press(f"#qi_{c['i']}", 'Enter')
            pg.fill(f"#qi_{c['i']}", c['a']); pg.press(f"#qi_{c['i']}", 'Enter')
            fb = pg.locator(f"#qf_{c['i']}")
            ok(fb.is_visible() and fb.inner_text().strip() == FB, f'{tag}: wrong then right shows the first-try feedback line')
            box = pg.evaluate(f"(()=>{{const r=document.getElementById('qf_{c['i']}').getBoundingClientRect(),k=document.getElementById('qc_{c['i']}').getBoundingClientRect();return r.right<=k.right+1&&r.left>=k.left-1}})()")
            ok(box, f'{tag}: the feedback line fits inside its card')
            ok(pg.inner_text('#score-display') == '2', f'{tag}: set score counts both (2)')
            if dev == 'iphone': pg.locator(f"#qc_{c['i']}").screenshot(path=os.path.join(shots, f'{dev}-{scheme}-first-try-feedback.png'))
            pg.click('text=← Home'); pg.wait_for_timeout(150)
            ok(today() == '1', f'{tag}: Today counts only the first-try answer (1)')

            # Me panel: note, then change the goal
            pg.evaluate('openMe()'); pg.wait_for_timeout(150)
            ok(NOTE in pg.inner_text('#meView'), f'{tag}: Me panel shows the first-try note')
            pg.click('text=5 a day'); pg.wait_for_timeout(150)
            pend = pg.locator('#goalPending')
            ok(pend.is_visible() and pend.inner_text() == "New goal 5 starts tomorrow (today's goal stays 10).", f'{tag}: Me panel: New goal 5 starts tomorrow (today\'s goal stays 10).')
            ok(pg.get_attribute('button:has-text("5 a day")', 'aria-pressed') == 'true', f'{tag}: the 5 a day chip shows as chosen')
            if dev == 'iphone': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-me-goal-pending.png'), full_page=True)
            pg.click('text=← Home'); pg.wait_for_timeout(150)
            ok('/ 10' in pg.inner_text('#todayBox'), f'{tag}: Today bar still shows the goal of 10')
            pg.reload(); pg.wait_for_timeout(400)
            ok(today() == '1' and '/ 10' in pg.inner_text('#todayBox'), f'{tag}: after reload: Today 1 / 10')
            pg.evaluate('openMe()'); pg.wait_for_timeout(150)
            ok(pg.locator('#goalPending').is_visible(), f'{tag}: pending goal message still shown after reload')

            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs, f'{tag}: no console errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
