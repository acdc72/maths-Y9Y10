"""Browser checks for disputes, Me panel, reset, Review mistakes, daily goal and streak.
Usage: python feature_ui.py [url] [screenshots_dir]"""
import sys, json
from playwright.sync_api import sync_playwright
import os
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m): res.append(('PASS ' if c else 'FAIL ') + m)
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp in [('iphone', {'width': 390, 'height': 844}), ('ipad', {'width': 820, 'height': 1180}), ('laptop', {'width': 1366, 'height': 768})]:
        for scheme in ['light', 'dark']:
            ctx = b.new_context(viewport=vp, color_scheme=scheme)
            ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=url.rstrip('/'))
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            dialogs = []; pg.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
            # seed an old (pre-v2) score
            pg.goto(url); pg.evaluate("localStorage.clear();localStorage.setItem('y9scores',JSON.stringify({1:14}));localStorage.setItem('y9progress',JSON.stringify({1:true}))"); pg.reload(); pg.wait_for_timeout(600)
            tag = f'{dev}/{scheme}'
            card1 = pg.locator('.chapter-card').first.inner_text()
            ok('Old score 14' in card1 and 'retake to update' in card1, f'{tag}: old score shown with "retake to update"')
            ok(pg.evaluate("getComputedStyle(document.querySelector('.card-score.old')).opacity") == '0.75', f'{tag}: old score greyed')
            ok('Review mistakes (0)' in pg.inner_text('#reviewCardSlot'), f'{tag}: home shows Review mistakes (0)')
            # chapter 5: answer wrong, dispute
            pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===5))"); pg.click('text=✏️ Practice'); pg.wait_for_timeout(200)
            idx = pg.evaluate("currentQuestions.findIndex(q=>!isProof(q))")
            pg.fill(f'#qi_{idx}', '12345'); pg.press(f'#qi_{idx}', 'Enter')
            link = pg.locator(f'#qf_{idx} .dispute-link'); ok(link.is_visible() and link.inner_text() == 'I think my answer is right', f'{tag}: dispute link after wrong answer')
            link.click(); ok(pg.inner_text(f'#qd_{idx}') == 'Saved — a parent will check it.', f'{tag}: dispute saved message')
            link.click(); ok('Already saved today' in pg.inner_text(f'#qd_{idx}'), f'{tag}: second dispute same day blocked')
            if dev == 'iphone' and scheme == 'light': pg.locator(f'#qc_{idx}').scroll_into_view_if_needed(); pg.screenshot(path=f'{shots}/{dev}-{scheme}-dispute.png')
            # correct answer on another question to get a v2 score, then Mark Done
            idx2 = pg.evaluate("currentQuestions.findIndex((q,i)=>i>%d&&!isProof(q))" % idx)
            ans = pg.evaluate(f"currentQuestions[{idx2}].a"); pg.fill(f'#qi_{idx2}', ans); pg.press(f'#qi_{idx2}', 'Enter')
            ok('Correct' in pg.inner_text(f'#qf_{idx2}'), f'{tag}: stored answer still marked correct')
            pg.click('.mark-done-btn'); pg.wait_for_timeout(200)
            ok('Review mistakes (1)' in pg.inner_text('#reviewCardSlot'), f'{tag}: wrong answer appears in Review mistakes (1)')
            tb = pg.inner_text('#todayBox'); ok('Today: 1 / 10' in tb and '🔥 0 days' in tb and 'Best: 0' in tb, f'{tag}: home shows Today: 1 / 10, streak and best ({tb!r})')
            c5 = pg.locator('.chapter-card').nth(4).inner_text(); ok('Best 1 / 15' in c5, f'{tag}: v2 score shown "Best 1 / 15" ({c5.splitlines()[-1]})')
            if scheme == 'light': pg.screenshot(path=f'{shots}/{dev}-{scheme}-home-review.png')
            # review view
            pg.click('#reviewCardSlot .review-card'); pg.wait_for_timeout(200)
            ok(pg.locator('.q-card').count() == 1 and pg.evaluate("[...document.querySelectorAll('.rv-chip')].filter(c=>!c.closest('#coursePick')).length") == 2, f'{tag}: review view shows the question + chapter chips (not counting the course picker)')
            ok(pg.locator('.q-card .sym-btn').count() == 11 and pg.locator('.q-card .hint-btn').count() == 1, f'{tag}: review card has toolbar + hint')
            ok(not pg.evaluate("document.querySelector('.tab-bar').offsetParent"), f'{tag}: tabs hidden in review')
            if scheme == 'light': pg.screenshot(path=f'{shots}/{dev}-{scheme}-review.png')
            ok(pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), f'{tag}: no horizontal scroll (review)')
            ok(pg.is_visible('#navBack'), f'{tag}: Home button visible in review')
            ok(pg.evaluate('document.querySelector(".nav").scrollWidth<=document.querySelector(".nav").clientWidth'), f'{tag}: nav fits on one line')
            # Me panel
            pg.click('#navMe'); pg.wait_for_timeout(200)
            ok(pg.locator('.dispute-item').count() == 1 and '12345' in pg.inner_text('.dispute-item'), f'{tag}: Me lists the disputed answer')
            pg.click('text=📋 Copy all'); pg.wait_for_timeout(200)
            clip = pg.evaluate("navigator.clipboard.readText()")
            ok('Answer given: 12345' in clip and 'Stored answer:' in clip, f'{tag}: Copy all puts the list on the clipboard')
            if scheme == 'light': pg.screenshot(path=f'{shots}/{dev}-{scheme}-me.png', full_page=True)
            ok(pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), f'{tag}: no horizontal scroll (Me)')
            pg.click('text=5 a day'); ok("New goal 5 starts tomorrow (today's goal stays 10)." in pg.inner_text('#meView'), f'{tag}: goal choice saved message (starts tomorrow)')
            ok(pg.get_attribute('.goal-chips [aria-pressed="true"]', 'onclick') == 'setDailyGoal(5)', f'{tag}: chosen goal highlighted')
            # reset
            pg.click('#resetOpen'); ok(pg.is_disabled('#resetGo'), f'{tag}: Reset disabled until RESET typed')
            pg.fill('#resetInput', 'reset'); ok(pg.is_disabled('#resetGo'), f'{tag}: lowercase "reset" not accepted')
            pg.fill('#resetInput', 'RESET'); pg.click('#resetGo'); pg.wait_for_timeout(200)
            ok('have been reset' in pg.inner_text('#meView'), f'{tag}: reset confirmation message')
            st = pg.evaluate("[localStorage.getItem('y9scores'),localStorage.getItem('y9progress'),JSON.parse(localStorage.getItem('y9disputes')).length,Object.keys(JSON.parse(localStorage.getItem('y9mistakes'))).length]")
            ok(st[0] == '{}' and st[1] == '{}' and st[2] == 1 and st[3] == 1, f'{tag}: reset cleared scores/progress, kept disputes + mistakes {st}')
            pg.locator('.dispute-item button').click(); ok(pg.locator('.dispute-item').count() == 0, f'{tag}: Remove deletes the dispute')
            pg.click('#navBack'); ok(pg.is_visible('#homeView') and not pg.is_visible('#meView'), f'{tag}: Home button returns home from Me')
            # reload persistence
            pg.reload(); pg.wait_for_timeout(500)
            ok('Review mistakes (1)' in pg.inner_text('#reviewCardSlot') and '0 / 18' in pg.inner_text('#progressLabel'), f'{tag}: after reload: book kept, progress reset')
            ok('Today: 1 / 10' in pg.inner_text('#todayBox') and pg.evaluate('dailyGoal') == 5, f'{tag}: after reset + reload: today count, goal 10 for today and the new goal 5 kept')
            if scheme == 'light' or dev == 'iphone': pg.screenshot(path=f'{shots}/{dev}-{scheme}-home-today.png')
            ok(not dialogs, f'{tag}: no browser dialogs'); ok(not errs, f'{tag}: no console errors {errs}')
            ctx.close()
    b.close()
print('\n'.join(res)); print('feature UI:', sum(r.startswith('PASS') for r in res), 'passed,', sum(r.startswith('FAIL') for r in res), 'failed')
n_pass = sum(r.startswith('PASS') for r in res)
print(f'RESULT {n_pass}/{len(res)}')
sys.exit(0 if n_pass == len(res) else 1)
