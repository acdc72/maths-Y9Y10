"""Browser checks for fix/hint-and-nav: the nav fits on one line (home, chapter and Me views, signed in and out) on
320-390px phones, iPad and laptop, light and dark; the hint feedback line and the updated note show correctly.
Usage: python hint_nav_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
NOTE = 'Only first-try correct answers without a hint count toward the daily goal.'
HINT_FB = "✅ Correct! (Answers after a hint don't count toward today's goal.)"
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

NAV = """()=>{const n=document.querySelector('.nav'),kids=[...n.children].filter(k=>getComputedStyle(k).display!=='none'&&k.getBoundingClientRect().width>0);
  // lines used by the most-wrapped piece of text in an element (a text node that wraps has rects on 2+ rows)
  const lh=el=>{let most=1;const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let t;while((t=w.nextNode())){if(!t.textContent.trim())continue;
    const r=document.createRange();r.selectNodeContents(t);const tops=new Set([...r.getClientRects()].filter(x=>x.width>0).map(x=>Math.round(x.top)));
    most=Math.max(most,tops.size);}return most;};
  return {h:n.getBoundingClientRect().height,maxKid:Math.max(...kids.map(k=>k.getBoundingClientRect().height)),
    right:Math.max(...kids.map(k=>k.getBoundingClientRect().right)),lines:Math.max(...kids.filter(k=>k.textContent.trim()).map(lh)),
    sameRow:Math.max(...kids.map(k=>{const r=k.getBoundingClientRect();return r.top+r.height/2}))-Math.min(...kids.map(k=>{const r=k.getBoundingClientRect();return r.top+r.height/2}))<6,
    scroll:document.documentElement.scrollWidth>window.innerWidth,logo:document.querySelector('.nav-logo').innerText.trim()}}"""

DEVICES = [('phone320', 320, 640), ('phone360', 360, 740), ('phone375', 375, 667), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(500)
            # ---- nav on one line in every view, signed out and signed in
            for who, setup in [('signed out', ''), ('signed in', "fbUser={displayName:'Parent Name'};renderAuth();")]:
                if setup: pg.evaluate(setup)
                for view, js in [('home', 'goHome()'), ('chapter', 'openChapter(CHAPTERS[0])'), ('Me', 'openMe()')]:
                    pg.evaluate(js); pg.wait_for_timeout(80)
                    n = pg.evaluate(NAV)
                    ok(n['lines'] == 1 and n['sameRow'] and n['maxKid'] <= 44, f'{tag} {who}, {view} view: nav on one line (height {round(n["h"])}px)')
                    ok(n['right'] <= w and not n['scroll'], f'{tag} {who}, {view} view: nav fits the screen, no sideways scroll')
                    if view == 'home':
                        ok(n['logo'] == '📐 Year 9 Review', f'{tag} {who}: home shows the full "Year 9 Review" logo')
                    if dev in ('phone320', 'iphone') and view == 'Me' and who == 'signed in':
                        pg.locator('.nav').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-nav-me.png'))
                if setup: pg.evaluate("fbUser=null;renderAuth();")
            # ---- hint rule on screen
            pg.evaluate('goHome()'); pg.wait_for_timeout(80)
            ok(pg.inner_text('#todayBox .today-note') == NOTE, f'{tag}: updated note under the Today bar')
            pg.locator('.chapter-card', has_text='Ch 5').first.click(); pg.click('text=✏️ Practice'); pg.wait_for_timeout(120)
            qs = pg.evaluate("currentQuestions.map((q,i)=>({i,a:q.a,proof:isProof(q)})).filter(q=>!q.proof).slice(0,2)")
            a, c = qs[0], qs[1]
            pg.click(f"#hb_{a['i']}"); pg.fill(f"#qi_{a['i']}", a['a']); pg.press(f"#qi_{a['i']}", 'Enter')
            fb = pg.locator(f"#qf_{a['i']}")
            ok(fb.is_visible() and fb.inner_text().strip() == HINT_FB, f'{tag}: hint then right shows the hint feedback line')
            ok(pg.evaluate(f"(()=>{{const r=document.getElementById('qf_{a['i']}').getBoundingClientRect(),k=document.getElementById('qc_{a['i']}').getBoundingClientRect();return r.right<=k.right+1&&r.left>=k.left-1}})()"),
               f'{tag}: the hint feedback fits inside its card')
            if dev == 'iphone': pg.locator(f"#qc_{a['i']}").screenshot(path=os.path.join(shots, f'{dev}-{scheme}-hint-feedback.png'))
            pg.fill(f"#qi_{c['i']}", c['a']); pg.press(f"#qi_{c['i']}", 'Enter')
            ok(pg.inner_text('#score-display') == '2', f'{tag}: set score counts both answers (2)')
            pg.click('text=← Home'); pg.wait_for_timeout(120)
            ok(pg.inner_text('#todayBox').split('Today:')[1].split('/')[0].strip() == '1', f'{tag}: Today counts only the answer without a hint (1)')
            pg.evaluate('openMe()'); pg.wait_for_timeout(100)
            ok(NOTE in pg.inner_text('#meView'), f'{tag}: updated note in the Me panel')
            ok(not errs, f'{tag}: no console errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
