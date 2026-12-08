"""Browser checks for the coordinate grid figures (step 3a) in the real Ch 11 Practice cards and in ?gallery.
320 and 390 px phones, iPad and laptop, light and dark: all 16 figures shown, each fits its card with no sideways
scroll, nothing drawn outside the viewBox, point labels and tick numbers big enough to read, axes clearly visible and
grid lines lighter than the axes, equal units on screen, "Show diagrams" off hides them. The 5 sketch figures (answer is a
coordinate or an equation) show no grid lines, tick marks or tick numbers on screen, and keep equal units (read from
their points). The gallery lists the 16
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

# the 16 grid questions of step 3a (step 3b adds more grids to Ch 11; diagrams_step3b_ui.py checks those)
IDS = '["11-1plqjo0","11-0s1524v","11-0637rfn","11-0zb39gd","11-08d5v6g","11-077xaq3","11-182h7ud","11-0gbeiy6","11-1x9uihf","11-14m6b2r","11-11e0i8g","11-1i1s886","11-0of6ihr","11-0o5di72","11-0vclqsv","11-0mp6ob7"]'
OPEN = """(()=>{const ch=CHAPTERS.find(c=>c.id===11);openChapter(ch);switchTab('practice');currentQuestions=ch.questionPool.filter(q=>q.fig&&q.fig.t==='grid'&&""" + IDS + """.includes(q.id));buildQuestions();})()"""
# per figure: on-screen size, the drawing's extent against the viewBox, label sizes, colours
MEASURE = r"""(()=>{const lum=c=>{const m=c.match(/[\d.]+/g).map(Number).slice(0,3).map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);});return 0.2126*m[0]+0.7152*m[1]+0.0722*m[2];};
  const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
  const bgOf=e=>{for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;if(c&&!/rgba\(0, 0, 0, 0\)|transparent/.test(c))return c;}return 'rgb(255, 255, 255)';};
  return [...document.querySelectorAll('#tabPractice figure.fig-grid-xy')].map(fg=>{const svg=fg.querySelector('svg'),r=svg.getBoundingClientRect(),card=fg.closest('.q-card').getBoundingClientRect(),vb=svg.viewBox.baseVal,k=r.width/vb.width;
    let out=0;svg.querySelectorAll('line,path,polygon,circle,text').forEach(e=>{const b=e.getBBox(),sw=parseFloat(getComputedStyle(e).strokeWidth)||0,h=e.tagName==='text'?0:sw/2;
      if(b.x-h<vb.x-0.5||b.y-h<vb.y-0.5||b.x+b.width+h>vb.x+vb.width+0.5||b.y+b.height+h>vb.y+vb.height+0.5)out++;});
    const fs=sel=>Math.min(...[...svg.querySelectorAll(sel)].map(t=>parseFloat(getComputedStyle(t).fontSize)*k)),sk=fg.dataset.style==='sketch';
    const dots=[...svg.querySelectorAll('circle.fpt')].map(c=>{const b=c.getBoundingClientRect(),a=c.dataset.at.split(' ').map(Number);return {x:b.x+b.width/2,y:b.y+b.height/2,a};});
    const tickMarks=[...svg.querySelectorAll('line.fa')].filter(l=>{const x1=l.x1.baseVal.value,x2=l.x2.baseVal.value,y1=l.y1.baseVal.value,y2=l.y2.baseVal.value;return Math.hypot(x2-x1,y2-y1)<=6.1&&(x1===x2&&Math.abs(y1+y2)<0.2||y1===y2&&Math.abs(x1+x2)<0.2);}).length;
    const bg=bgOf(fg),ax=getComputedStyle(svg.querySelector('line.fax')).stroke,gl=svg.querySelector('line.fgl'),glc=gl?getComputedStyle(gl).stroke:bg;
    const glAlpha=gl?(parseFloat((glc.match(/\/\s*([\d.]+)\)|rgba\([^)]*,\s*([\d.]+)\)/)||[])[1]||(glc.match(/rgba\([^)]*,\s*([\d.]+)\)/)||[])[1]||1)):0;
    const g=fg.dataset.grid.split(' ').map(Number),vx=[...new Set([...svg.querySelectorAll('line.fgl')].filter(l=>l.x1.baseVal.value===l.x2.baseVal.value).map(l=>l.x1.baseVal.value))].sort((a,b)=>a-b),hy=[...new Set([...svg.querySelectorAll('line.fgl')].filter(l=>l.y1.baseVal.value===l.y2.baseVal.value).map(l=>l.y1.baseVal.value))].sort((a,b)=>a-b);
    const du=dots.length>=2?[Math.abs((dots[1].x-dots[0].x)/(dots[1].a[0]-dots[0].a[0])),Math.abs((dots[1].y-dots[0].y)/(dots[1].a[1]-dots[0].a[1]))]:[0,0];
    return {id:fg.closest('.q-card').id,sk,gl:svg.querySelectorAll('line.fgl').length,ftk:svg.querySelectorAll('text.ftk').length,tickMarks,du,w:r.width,fit:r.left>=card.left-12&&r.right<=card.right+12,out,lab:fs('text[data-pto]'),tick:fs('text.ftk'),axRatio:ratio(ax,bg),glAlpha,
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
            N = [f for f in F if not f['sk']]; S = [f for f in F if f['sk']]
            ok(len(S) == 5 and len(N) == 11, f'{tag}: 5 sketch figures and 11 numbered grids ({len(S)}, {len(N)})')
            ok(all(f['gl'] == 0 and f['ftk'] == 0 and f['tickMarks'] == 0 for f in S), f'{tag}: sketches show no grid lines, tick marks or tick numbers')
            ok(all(abs(f['du'][0] - f['du'][1]) < 0.3 and f['du'][0] >= 10 for f in S), f'{tag}: sketches keep equal x and y units on screen (smallest {min(f["du"][0] for f in S):.1f} px per unit)')
            lab, tick = min(f['lab'] for f in F), min(f['tick'] for f in N)
            ok(lab >= 14 and tick >= 11, f'{tag}: point labels at least 14 px ({lab:.1f}), tick numbers at least 11 px ({tick:.1f})')
            ax = min(f['axRatio'] for f in F)
            ok(ax >= 4.5, f'{tag}: axes stand out from the card (contrast {ax:.1f})')
            ok(all(0 < f['glAlpha'] < 1 for f in N), f'{tag}: grid lines are drawn lighter than the axes')
            ok(all(abs(f['unitX'] - f['unitY']) < 0.2 and f['unitX'] >= 10 for f in N), f'{tag}: equal x and y units on screen (smallest {min(f["unitX"] for f in N):.1f} px)')
            if dev in ('phone320', 'laptop'):
                pg.locator('#tabPractice figure.fig-grid-xy').nth(11).screenshot(path=os.path.join(shots, f'{dev}-{scheme}-grid.png'))
            # Show diagrams off: HELPFUL grids hidden
            pg.evaluate("setShowDiagrams(false);goHome();(()=>{const ch=CHAPTERS.find(c=>c.id===11);openChapter(ch);switchTab('practice');currentQuestions=ch.questionPool.filter(q=>q.fig&&q.fig.t==='grid'&&" + IDS + ".includes(q.id));buildQuestions();})()")
            pg.wait_for_timeout(150)
            ok(pg.locator('#tabPractice figure.fig-grid-xy:visible').count() == 0, f'{tag}: "Show diagrams" off hides the grids')
            pg.evaluate("setShowDiagrams(true)")
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    # gallery: the 16 grids, answers only on localhost
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(200)
    n = pg.evaluate("(ids=>ids.filter(i=>document.querySelector('#g_'+i+' figure.fig-grid-xy')).length)(" + IDS + ")")
    local = any(h in base for h in ('localhost', '127.0.0.1'))
    answers = pg.evaluate("(ids=>ids.filter(i=>[...document.querySelectorAll('#g_'+i+' .me-sub')].some(e=>/^Answer:/.test(e.textContent))).length)(" + IDS + ")")
    ok(n == 16, f'gallery shows the 16 grid figures ({n})')
    ok(answers == (16 if local else 0), f'gallery answers {"shown on localhost" if local else "hidden on the live site"} ({answers})')
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
