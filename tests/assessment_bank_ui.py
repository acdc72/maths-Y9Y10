"""Browser checks for the assessment bank (feature/assessment-bank): outside the ability test the bank is never shown.
On a phone (390 px) and a laptop, light and dark:
  - Practice: every chapter, with ALL its pool questions drawn, shows no bank question;
  - Review mistakes: a mistakes book holding bank IDs (and one real Practice mistake) shows only the Practice question;
  - the gallery (?gallery) shows no bank question, figure or answer;
  - the home page and the Me page show no bank question;
  - no page errors.
The bank's figures are checked by figure_labels_ui.py (label rules) and assessment-bank.test.js (content rules).
Usage: python assessment_bank_ui.py [url]"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

# bank question texts as they would appear on the page (HTML tags taken out), and the visible page text
BANK_TEXTS = "ASSESSMENT.map(q=>q.q.replace(/<[^>]+>/g,'').replace(/\\s+/g,' ').trim())"
FOUND = "(()=>{const t=document.body.innerText.replace(/\\s+/g,' ');return " + BANK_TEXTS + ".filter(s=>t.includes(s));})()"

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, mobile in [('iphone', {'width': 390, 'height': 844}, True), ('laptop', {'width': 1366, 'height': 768}, False)]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            n = pg.evaluate('ASSESSMENT.length')
            ok(n == 162, f'{tag}: the page holds the bank ({n} questions)')
            ok(not pg.evaluate(FOUND), f'{tag}: the home page shows no bank question')
            # Practice: every chapter with its whole pool on the page
            seen, shown = [], 0
            for ch in pg.evaluate('CHAPTERS.map(c=>c.id)'):
                pg.evaluate("(id)=>{const ch=CHAPTERS.find(c=>c.id===id);openChapter(ch);switchTab('practice');currentQuestions=ch.questionPool.slice();buildQuestions();}", ch)
                shown += pg.evaluate("document.querySelectorAll('#tabPractice .q-card').length")
                seen += pg.evaluate(FOUND)
                pg.evaluate('goHome()')
            ok(shown == 537 and not seen, f'{tag}: Practice in all 18 chapters ({shown} questions drawn) shows no bank question' + (f' — {seen[:2]}' if seen else ''))
            # the normal Practice opening (its own question choice) for each chapter
            seen = []
            for ch in pg.evaluate('CHAPTERS.map(c=>c.id)'):
                pg.evaluate("(id)=>{openChapter(CHAPTERS.find(c=>c.id===id));switchTab('practice');}", ch); seen += pg.evaluate(FOUND); pg.evaluate('goHome()')
            ok(not seen, f'{tag}: the normal Practice tab of every chapter shows no bank question')
            # Review mistakes: bank IDs in the mistakes book are ignored
            r = pg.evaluate("""(()=>{const now=new Date().toISOString(),p=CHAPTERS[0].questionPool[0];
              ASSESSMENT.slice(0,20).forEach(q=>{mistakes[q.id]={wrong:2,at:now,added:now};});mistakes[p.id]={wrong:1,at:now,added:now};
              openReview(null);const cards=[...document.querySelectorAll('.q-card')].map(c=>c.innerText.replace(/\\s+/g,' '));
              return {n:currentQuestions.length,ids:currentQuestions.map(q=>q&&q.id),p:p.id,cards:cards.length};})()""")
            ok(r['n'] == 1 and r['ids'] == [r['p']] and r['cards'] == 1, f'{tag}: Review mistakes with 20 bank IDs in the book shows only the 1 Practice mistake ({r["n"]} shown)')
            ok(not pg.evaluate(FOUND), f'{tag}: Review mistakes shows no bank question')
            pg.evaluate('goHome()')
            # Me page
            pg.evaluate("typeof openMe==='function'&&openMe()"); pg.wait_for_timeout(100)
            ok(not pg.evaluate(FOUND), f'{tag}: the Me page shows no bank question')
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    # gallery: no bank question, figure or answer
    pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(200)
    ok(not pg.evaluate(FOUND), 'gallery shows no bank question')
    g = pg.evaluate("[...document.querySelectorAll('.gal-item')].filter(s=>/^g_T/.test(s.id)).length")
    n_items = pg.evaluate("document.querySelectorAll('.gal-item').length")
    want = pg.evaluate("CHAPTERS.reduce((s,c)=>s+c.questionPool.filter(q=>q.fig).length+c.concepts.reduce((t,k)=>t+(k.figs||[]).length,0),0)")
    ok(g == 0 and n_items == want, f'gallery lists only Practice and card figures ({n_items} of {want}; {g} bank figures)')
    ok(not errs, 'gallery: no page errors' + (f' — {errs[:2]}' if errs else ''))
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
