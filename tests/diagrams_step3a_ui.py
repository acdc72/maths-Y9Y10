"""Browser checks for the coordinate grid figures (step 3a) in the real Ch 11 Practice cards and in ?gallery.
320 and 390 px phones, iPad and laptop, light and dark: all 16 figures shown, each fits its card with no sideways
scroll, nothing drawn outside the viewBox, point labels and tick numbers big enough to read, axes clearly visible and
grid lines lighter than the axes, equal units on screen, "Show diagrams" off hides them. The gallery lists the 16
figures, with answers only on localhost.
Usage: python diagrams_step3a_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

OPEN = """(()=>{const ch=CHAPTERS.find(c=>c.id===11);openChapter(ch);switchTab('practice');currentQuestions=ch.questionPool.filter(q=>q.fig&&q.fig.t==='grid');buildQuestions();})()"""
# per figure: on-screen size, the drawing's extent against the viewBox, label sizes, colours
MEASURE = r"""(()=>{const lum=c=>{const m=c.match(/[\d.]+/g).map(Number).slice(0,3).map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);});return 0.2126*m[0]+0.7152*m[1]+0.0722*m[2];};
  const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
  const bgOf=e=>{for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;if(c&&!/rgba\(0, 0, 0, 0\)|transparent/.test(c))return c;}return 'rgb(255, 255, 255)';};
  return [...document.querySelectorAll('#tabPractice figure.fig-grid-xy')].map(fg=>{const svg=fg.querySelector('svg'),r=svg.getBoundingClientRect(),card=fg.closest('.q-card').getBoundingClientRect(),vb=svg.viewBox.baseVal,k=r.width/vb.width;
    let out=0;svg.querySelectorAll('line,path,polygon,circle,text').forEach(e=>{const b=e.getBBox(),sw=parseFloat(getComputedStyle(e).strokeWidth)||0,h=e.tagName==='text'?0:sw/2;
      if(b.x-h<vb.x-0.5||b.y-h<vb.y-0.5||b.x+b.width+h>vb.x+vb.width+0.5||b.y+b.height+h>vb.y+vb.height+0.5)out++;});
    const fs=sel=>Math.min(...[...svg.querySelectorAll(sel)].map(t=>parseFloat(getComputedStyle(t).fontSize)*k));
    const bg=bgOf(fg),ax=getComputedStyle(svg.querySelector('line.fax')).stroke,gl=svg.querySelector('line.fgl'),glc=gl?getComputedStyle(gl).stroke:bg;
    const glAlpha=gl?(parseFloat((glc.match(/\/\s*([\d.]+)\)|rgba\([^)]*,\s*([\d.]+)\)/)||[])[1]||(glc.match(/rgba\([^)]*,\s*([\d.]+)\)/)||[])[1]||1)):0;
    const g=fg.dataset.grid.split(' ').map(Number),vx=[...new Set([...svg.querySelectorAll('line.fgl')].filter(l=>l.x1.baseVal.value===l.x2.baseVal.value).map(l=>l.x1.baseVal.value))].sort((a,b)=>a-b),hy=[...new Set([...svg.querySelectorAll('line.fgl')].filter(l=>l.y1.baseVal.value===l.y2.baseVal.value).map(l=>l.y1.baseVal.value))].sort((a,b)=>a-b);
    return {id:fg.closest('.q-card').id,w:r.width,fit:r.left>=card.left-12&&r.right<=card.right+12,out,lab:fs('text[data-pto]'),tick:fs('text.ftk'),axRatio:ratio(ax,bg),glAlpha,
      unitX:Math.min(...vx.slice(1).map((v,i)=>v-vx[i]))*k,unitY:Math.min(...hy.slice(1).map((v,i)=>v-hy[i]))*k};});})()"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, mobile in [('phone320', {'width': 320, 'height': 700}, True), ('iphone', {'width': 390, 'height': 844}, True),
                            ('ipad', {'width': 820, 'height': 1180}, True), ('laptop', {'width': 1366, 'height': 768}, False)]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            pg.evaluate(OPEN); pg.wait_for_timeout(200)
            F = pg.evaluate(MEASURE)
            ok(len(F) == 16 and all(f['w'] > 100 for f in F), f'{tag}: all 16 grid figures shown in Ch 11 Practice ({len(F)})')
            if not F:
                ctx.close(); continue
            ok(all(f['fit'] for f in F) and pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: every figure fits its card, no sideways scroll')
            bad = [f['id'] for f in F if f['out']]
            ok(not bad, f'{tag}: nothing drawn outside the viewBox' + (f' — {bad}' if bad else ''))
            lab, tick = min(f['lab'] for f in F), min(f['tick'] for f in F)
            ok(lab >= 14 and tick >= 11, f'{tag}: point labels at least 14 px ({lab:.1f}), tick numbers at least 11 px ({tick:.1f})')
            ax = min(f['axRatio'] for f in F)
            ok(ax >= 4.5, f'{tag}: axes stand out from the card (contrast {ax:.1f})')
            ok(all(0 < f['glAlpha'] < 1 for f in F), f'{tag}: grid lines are drawn lighter than the axes')
            ok(all(abs(f['unitX'] - f['unitY']) < 0.2 and f['unitX'] >= 10 for f in F), f'{tag}: equal x and y units on screen (smallest {min(f["unitX"] for f in F):.1f} px)')
            if dev in ('phone320', 'laptop'):
                pg.locator('#tabPractice figure.fig-grid-xy').nth(11).screenshot(path=os.path.join(shots, f'{dev}-{scheme}-grid.png'))
            # Show diagrams off: HELPFUL grids hidden
            pg.evaluate("setShowDiagrams(false);goHome();(()=>{const ch=CHAPTERS.find(c=>c.id===11);openChapter(ch);switchTab('practice');currentQuestions=ch.questionPool.filter(q=>q.fig&&q.fig.t==='grid');buildQuestions();})()")
            pg.wait_for_timeout(150)
            ok(pg.locator('#tabPractice figure.fig-grid-xy:visible').count() == 0, f'{tag}: "Show diagrams" off hides the grids')
            pg.evaluate("setShowDiagrams(true)")
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    # gallery: the 16 grids, answers only on localhost
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(200)
    n = pg.locator('.gal-item:has(figure.fig-grid-xy)').count()
    local = any(h in base for h in ('localhost', '127.0.0.1'))
    answers = pg.locator('.gal-item:has(figure.fig-grid-xy) >> text=/^Answer:/').count()
    ok(n == 16, f'gallery shows the 16 grid figures ({n})')
    ok(answers == (16 if local else 0), f'gallery answers {"shown on localhost" if local else "hidden on the live site"} ({answers})')
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
