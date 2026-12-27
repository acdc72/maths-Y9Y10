"""Browser checks for the Help page (help-page): the link on the home page of every course and on no other screen; English
and Chinese; no sideways scroll at 320, 390, 820 and 1366 px, light and dark; the #help and #help-zh addresses (with and
without a remembered course), Back and reload; the ability test asks before it is left; an OC mock test in progress is
kept; opening the page saves nothing.
Usage: python help_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)
SHOWN = "id=>{const e=document.getElementById(id);return !!e&&e.getClientRects().length>0;}"
OVER = 'document.documentElement.scrollWidth-document.documentElement.clientWidth'
STORE = 'JSON.stringify(Object.entries(localStorage).sort())'

with sync_playwright() as p:
    b = p.chromium.launch()
    def page(w=390, h=844, scheme='light', path=''):
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme); pg = ctx.new_page(); pg.errs = []
        pg.on('pageerror', lambda e: pg.errs.append(str(e))); pg.goto(url + path, wait_until='domcontentloaded'); pg.wait_for_selector('.chapter-card', state='attached'); return ctx, pg
    shown = lambda pg, i: pg.evaluate(SHOWN, i)
    def switch(pg, c):
        if pg.evaluate('ACTIVE.id') != c: pg.click(f'#coursePick [data-course="{c}"]'); pg.wait_for_function(f"ACTIVE.id==='{c}'&&!courseBusy")

    for w, h in [(320, 640), (390, 844), (820, 1180), (1366, 768)]:
        for scheme in ['light', 'dark']:
            ctx, pg = page(w, h, scheme); bad = []; before = pg.evaluate(STORE)
            box = pg.locator('#helpLink').bounding_box()
            if not box or box['height'] < 44 or box['x'] < 0 or box['x'] + box['width'] > w: bad.append(f'link {box}')
            if pg.evaluate(OVER) > 0: bad.append('home scrolls sideways')
            pg.click('#helpLink')
            if not shown(pg, 'helpView') or shown(pg, 'homeView'): bad.append('the page did not open')
            for lang, tag, title in [('English', 'en', 'Help for parents'), ('中文', 'zh-Hant', '家長指南')]:
                pg.locator('#helpView .rv-chip', has_text=lang).click()
                if pg.inner_text('#helpView h2') != title or pg.locator(f'#helpView div[lang="{tag}"]').count() != 1: bad.append(f'{lang}: title or lang')
                if pg.locator('#helpView .rv-chip[aria-pressed="true"]').inner_text() != lang: bad.append(f'{lang}: button not pressed')
                if pg.locator('#helpView .me-box').count() != 6: bad.append(f'{lang}: 6 sections')
                if pg.evaluate(OVER) > 0: bad.append(f'{lang}: scrolls sideways')
                pg.screenshot(path=os.path.join(shots, f'help-{w}-{scheme}-{tag}.png'), full_page=True)
            pg.click('#navBack')
            if shown(pg, 'helpView') or not shown(pg, 'homeView'): bad.append('Home does not go back')
            if pg.evaluate(STORE) != before: bad.append('something was saved')
            ok(not bad and not pg.errs, f'{w}px {scheme}: link (44 px), English, Chinese, no sideways scroll, back to home, nothing saved' + ('' if not bad and not pg.errs else f' — {bad} {pg.errs}')); ctx.close()

    ctx, pg = page(); bad = []
    for c in ['s2', 's3', 's4', 'y9', 'y10']:
        switch(pg, c)
        if not shown(pg, 'helpLink'): bad.append(f'{c}: no link on home')
        pg.locator('.chapter-card').first.click()
        if shown(pg, 'helpLink'): bad.append(f'{c}: link on a unit page')
        pg.click('text=✏️ Practice')
        if shown(pg, 'helpLink'): bad.append(f'{c}: link in Practice')
        pg.click('#navBack')
    pg.click('#navMe')
    if shown(pg, 'helpLink'): bad.append('link on Me')
    ok(not bad, 'the link is on the home page of all 5 courses, not on unit pages, Practice or Me' + (f' — {bad}' if bad else '')); ctx.close()

    for path, title in [('#help', 'Help for parents'), ('#help-zh', '家長指南')]:
        ctx, pg = page(path=path); pg.wait_for_function("getComputedStyle(document.getElementById('helpView')).display==='block'")
        a = pg.inner_text('#helpView h2') == title and '#' not in pg.url
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(400); r = shown(pg, 'homeView') and not shown(pg, 'helpView')
        switch(pg, 's2'); pg.goto('about:blank'); pg.goto(url + path, wait_until='domcontentloaded')
        pg.wait_for_function("ACTIVE.id==='s2'&&!courseBusy"); pg.wait_for_timeout(300); c = shown(pg, 'helpView') and not shown(pg, 'homeView')
        pg.click('#navBack'); d = shown(pg, 'homeView') and pg.inner_text('#homeTitle') == 'Years 3–4 Review'
        pg.evaluate(f"location.hash='{path}'"); pg.wait_for_timeout(200); e = shown(pg, 'helpView')
        ok(a and r and c and d and e and not pg.errs, f'{path}: opens the page and cleans the address; a reload shows home; with a remembered course (Years 3–4) it opens too, and Home is that course; typed in an open page it opens ({a}, {r}, {c}, {d}, {e})'); ctx.close()

    ctx, pg = page(); pg.locator('#abilityCard .ab-part').nth(0).click(); pg.click('#abStart'); pg.wait_for_selector('#abCard')
    pg.evaluate("location.hash='#help'"); pg.wait_for_selector('#abLeaveYes'); a = not shown(pg, 'helpView') and pg.evaluate('!!abRun')
    pg.click('#abStay'); s = pg.evaluate('!!abRun') and shown(pg, 'testView')
    pg.evaluate("location.hash='#help-zh'"); pg.wait_for_selector('#abLeaveYes'); pg.click('#abLeaveYes'); z = shown(pg, 'helpView') and pg.inner_text('#helpView h2') == '家長指南' and not pg.evaluate('!!abRun')
    ok(a and s and z, f'an ability test in progress: a #help address asks first; Stay keeps the test, Leave opens the page ({a}, {s}, {z})'); ctx.close()

    ctx, pg = page(); switch(pg, 's3'); pg.click('#mkUntimed')
    pg.wait_for_function('!!mkRun'); pg.evaluate("location.hash='#help'"); pg.wait_for_timeout(200); a = shown(pg, 'helpView') and pg.evaluate('!!mkRun')
    pg.click('#navBack'); r = pg.locator('#mkResume').is_visible(); ok(a and r, f'an OC mock test in progress is kept: Home offers Resume ({a}, {r})'); ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
