"""Browser checks for step 3b (docs/diagram-audit.md 5.10): the 18 new graph questions (Ch 17 parabolas, Ch 11 lines) in
their real Practice cards, and the grid figures of the Ch 11 and Ch 17 Summary cards.
320 and 390 px phones, iPad and laptop, light and dark: every figure is shown and fits inside its card, no sideways scroll,
nothing drawn outside the viewBox, labels (point, curve and line labels) at least 14 px on screen, tick numbers at least
11 px, labels, curves and axes with contrast at least 4.5 against the card, sketches with no grid lines or tick numbers;
"Show diagrams" off hides the HELPFUL figures and keeps the REQUIRED ("Use the graph") ones. The gallery lists the new
figures, with answers only on localhost.
Usage: python diagrams_step3b_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

S3A = '["11-1plqjo0","11-0s1524v","11-0637rfn","11-0zb39gd","11-08d5v6g","11-077xaq3","11-182h7ud","11-0gbeiy6","11-1x9uihf","11-14m6b2r","11-11e0i8g","11-1i1s886","11-0of6ihr","11-0o5di72","11-0vclqsv","11-0mp6ob7"]'
NEW = "((ch)=>ch.questionPool.filter(q=>q.fig&&q.fig.t==='grid'&&!" + S3A + ".includes(q.id)))"
OPEN = "((id)=>{const ch=CHAPTERS.find(c=>c.id===id);openChapter(ch);switchTab('practice');currentQuestions=" + NEW + "(ch);buildQuestions();return currentQuestions.length;})"
CARDS = "((id)=>{const ch=CHAPTERS.find(c=>c.id===id);openChapter(ch);switchTab('summary');ch.concepts.forEach((c,i)=>{if(c.figs)toggleConcept(i);});})"
MEASURE = r"""((where)=>{const lum=c=>{const f=/^color\(srgb/.test(c)?1:255,m=c.replace(/^color\(srgb/,'').match(/[\d.]+/g).map(Number).slice(0,3).map(v=>{v/=f;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);});return 0.2126*m[0]+0.7152*m[1]+0.0722*m[2];};
  const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
  const bgOf=e=>{for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;if(c&&!/rgba\(0, 0, 0, 0\)|transparent/.test(c))return c;}return 'rgb(255, 255, 255)';};
  return [...document.querySelectorAll(where+' figure.fig-grid-xy')].map(fg=>{const svg=fg.querySelector('svg'),r=svg.getBoundingClientRect(),box=(fg.closest('.q-card')||fg.closest('.concept-card')),card=box.getBoundingClientRect(),vb=svg.viewBox.baseVal,k=r.width/vb.width;
    let out=0;svg.querySelectorAll('line,path,polygon,circle,text').forEach(e=>{const b=e.getBBox(),sw=parseFloat(getComputedStyle(e).strokeWidth)||0,h=e.tagName==='text'?0:sw/2;
      if(b.x-h<vb.x-0.5||b.y-h<vb.y-0.5||b.x+b.width+h>vb.x+vb.width+0.5||b.y+b.height+h>vb.y+vb.height+0.5)out++;});
    const labs=[...svg.querySelectorAll('text')].filter(t=>!t.classList.contains('ftk')),ticks=[...svg.querySelectorAll('text.ftk')],bg=bgOf(fg);
    const fs=a=>a.length?Math.min(...a.map(t=>parseFloat(getComputedStyle(t).fontSize)*k)):99;
    const con=[...labs.map(t=>ratio(getComputedStyle(t).fill,bg)),...[...svg.querySelectorAll('path[data-curve],line.fs,line.fax')].map(e=>ratio(getComputedStyle(e).stroke,bg))];
    return {id:box.id||'?',visible:r.width>0&&getComputedStyle(fg).display!=='none',need:fg.dataset.need||'R',sk:fg.dataset.style==='sketch',w:r.width,
      fit:r.left>=card.left-1&&r.right<=card.right+1&&r.top>=card.top-1&&r.bottom<=card.bottom+1,out,lab:fs(labs),tick:fs(ticks),con:Math.min(...con),
      gl:svg.querySelectorAll('line.fgl').length,nt:ticks.length,curve:svg.querySelectorAll('path[data-curve]').length,crv:svg.querySelectorAll('text[data-crv]').length};});})"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, mobile in [('phone320', {'width': 320, 'height': 700}, True), ('iphone', {'width': 390, 'height': 844}, True),
                            ('ipad', {'width': 820, 'height': 1180}, True), ('laptop', {'width': 1366, 'height': 768}, False)]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            F = []
            for ch in (17, 11):
                n = pg.evaluate(OPEN + f'({ch})'); pg.wait_for_timeout(150)
                f = pg.evaluate(MEASURE, '#tabPractice'); F += f
                ok(n == (12 if ch == 17 else 6) and len(f) == n and all(x['visible'] and x['w'] > 100 for x in f), f'{tag}: Ch {ch} Practice shows all {n} new graph figures ({len(f)})')
                ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: Ch {ch} Practice has no sideways scroll')
                if dev == 'phone320':
                    pg.locator('#tabPractice figure.fig-grid-xy').nth(0).screenshot(path=os.path.join(shots, f'3b-{dev}-{scheme}-ch{ch}.png'))
            C = []
            for ch in (11, 14, 17, 18):
                pg.evaluate(CARDS + f'({ch})'); pg.wait_for_timeout(150)
                C += pg.evaluate(MEASURE, '#tabSummary')
                ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: Ch {ch} Summary has no sideways scroll')
            ok(len(C) == 9 and all(x['visible'] for x in C), f'{tag}: the 9 Summary card grid figures are shown (5 in Ch 11, 1 in Ch 14, 2 in Ch 17, 1 in Ch 18) ({len(C)})')
            A = F + C
            bad = [x['id'] for x in A if not x['fit']]
            ok(not bad, f'{tag}: every figure fits inside its card' + (f' — {bad}' if bad else ''))
            bad = [x['id'] for x in A if x['out']]
            ok(not bad, f'{tag}: nothing drawn outside the viewBox' + (f' — {bad}' if bad else ''))
            lab, tick = min(x['lab'] for x in A), min(x['tick'] for x in A)
            ok(lab >= 13.95 and tick >= 11, f'{tag}: labels at least 14 px ({lab:.1f}), tick numbers at least 11 px ({tick:.1f})')
            con = min(x['con'] for x in A)
            ok(con >= 4.5, f'{tag}: labels, curves, lines and axes have contrast at least 4.5 against the card ({con:.1f})')
            ok(all(x['gl'] == 0 and x['nt'] == 0 for x in A if x['sk']) and sum(x['sk'] for x in F) == 12, f'{tag}: the 12 sketches (and the card sketches) show no grid lines or tick numbers')
            ok(sum(x['curve'] for x in F) == 12 and sum(x['crv'] for x in A) >= 14, f'{tag}: 12 parabolas drawn, curve and line labels shown ({sum(x["crv"] for x in A)})')
            # Show diagrams off: HELPFUL figures hidden, REQUIRED ("Use the graph") kept
            pg.evaluate("setShowDiagrams(false);goHome();"); pg.wait_for_timeout(100)
            vis = []
            for ch in (17, 11):
                pg.evaluate(OPEN + f'({ch})'); pg.wait_for_timeout(120); vis += pg.evaluate(MEASURE, '#tabPractice')
            h_shown = [x['id'] for x in vis if x['need'] == 'H' and x['visible']]; r_shown = [x for x in vis if x['need'] == 'R' and x['visible']]
            ok(not h_shown and len(r_shown) == 6, f'{tag}: "Show diagrams" off hides the 12 HELPFUL sketches and keeps the 6 REQUIRED graphs ({len(r_shown)})' + (f' — shown: {h_shown}' if h_shown else ''))
            pg.evaluate("setShowDiagrams(true)")
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    # gallery: the new figures, answers only on localhost
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(200)
    ids = pg.evaluate("[17,11].flatMap(c=>" + NEW + "(CHAPTERS.find(x=>x.id===c)).map(q=>q.id))")
    n = pg.evaluate("(ids=>ids.filter(i=>document.querySelector('#g_'+i+' figure.fig-grid-xy')).length)", ids)
    answers = pg.evaluate("(ids=>ids.filter(i=>[...document.querySelectorAll('#g_'+i+' .me-sub')].some(e=>/^Answer:/.test(e.textContent))).length)", ids)
    cards = pg.evaluate("[...document.querySelectorAll('.gal-item')].filter(s=>/Summary card/.test(s.textContent)&&s.querySelector('figure.fig-grid-xy')).length")
    local = any(h in base for h in ('localhost', '127.0.0.1'))
    ok(len(ids) == 18 and n == 18 and cards == 9, f'gallery shows the 18 new graph figures and the 9 card grids ({n}, {cards})')
    ok(answers == (18 if local else 0), f'gallery answers {"shown on localhost" if local else "hidden on the live site"} ({answers})')
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
