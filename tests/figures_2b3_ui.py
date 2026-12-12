"""Browser checks for Phase 2b-3 (docs/figures-2b3.md): the grid map, shapes on a unit-square grid and the side-by-side
column graph in the TEST-ONLY fixture course tests/fixtures/fx-figures-2b3.js (fxh, added to COURSES by this test, never
by index.html), in its Practice cards on 320 px, iPhone, iPad and laptop, light and dark:
  - every fixture question shows its figure, an SVG with an alt text, inside its card;
  - grid map cells at least 30 px and squares cells at least 18 px on the screen (320 px: the smallest screen);
  - no text smaller on screen than the smallest text in the Year 9 figures on the same screen width;
  - the two bar tints of a side-by-side column graph differ clearly (contrast ratio at least 1.5) from each other and
    from the card; every shape tint at least 1.5 against the card and the three at least 1.1 apart (PR #30 review); the
    shaded mark cells of a grid map at least 1.3 against the card; the route and the arrowhead are in the accent colour;
  - "Show diagrams" off hides only the HELPFUL figures; every REQUIRED one is still shown;
  - no sideways scroll, no console errors, no page errors.
Screenshots of every figure at 320 px, light and dark, go to tests/output/figures-2b3/ (not committed).
Usage: python figures_2b3_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'figures-2b3')
os.makedirs(shots, exist_ok=True)
for _f in os.listdir(shots):  # the practice set's order changes from run to run: start with no old screenshots
    if _f.endswith('.png'): os.remove(os.path.join(shots, _f))
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FXH = "{id:'fxh',title:'Fixture Figures 3',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b3.js',version:'test',unitWord:'units'}"
TYPES = ['column', 'gridmap', 'squares']
MIN_PX = r"""(where)=>{let m=1e9,s='';document.querySelectorAll(where+' figure.fig-svg svg text').forEach(t=>{if(!t.textContent.trim()||!t.getBoundingClientRect().width)return;
  const px=parseFloat(getComputedStyle(t).fontSize)*t.getScreenCTM().a;if(px<m){m=px;s=t.textContent;}});return [m,s];}"""
CARDS = r"""()=>[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const f=c.querySelector('figure.fig-data'),svg=f&&f.querySelector('svg'),r=c.getBoundingClientRect(),b=svg&&svg.getBoundingClientRect();
  return {id:c.id,t:f?f.dataset.fig:null,need:f?(f.dataset.need||'R'):null,alt:svg?(svg.getAttribute('aria-label')||'').length:0,title:svg?!!svg.querySelector('title'):false,
    inside:!!b&&b.width>0&&b.left>=r.left-0.5&&b.right<=r.right+0.5,shown:!!b&&b.height>0}})"""
# the on-screen size of a grid map cell (border width / columns) and a squares cell (grid line 0 to 1), in CSS px
CELLS = r"""()=>[...document.querySelectorAll('#tabPractice figure[data-fig="gridmap"] svg, #tabPractice figure[data-fig="squares"] svg')].map(svg=>{const k=svg.getScreenCTM().a,f=svg.closest('figure').dataset.fig;
  if(f==='gridmap'){const p=svg.querySelector('polygon[data-gm]').getBBox(),n=svg.querySelectorAll('text[data-role="col"]').length;return {f,id:svg.closest('.q-card').id,px:p.width/n*k};}
  const a=svg.querySelector('line[data-gx="0"]'),b=svg.querySelector('line[data-gx="1"]');return {f,id:svg.closest('.q-card').id,px:(+b.getAttribute('x1')-+a.getAttribute('x1'))*k};})"""
# fills, as sRGB, and their contrast ratios (WCAG relative luminance)
FILLS = r"""()=>{const cv=document.createElement('canvas');cv.width=cv.height=1;const g=cv.getContext('2d',{willReadFrequently:true});
  const rgb=c=>{g.clearRect(0,0,1,1);g.fillStyle=getComputedStyle(document.querySelector('#tabPractice .q-card')).backgroundColor;g.fillRect(0,0,1,1);g.fillStyle=c;g.fillRect(0,0,1,1);return [...g.getImageData(0,0,1,1).data].slice(0,3);};
  const L=c=>{const v=rgb(c).map(x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4);});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2];},cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
  const q=s=>[...document.querySelectorAll('#tabPractice '+s)],col=e=>getComputedStyle(e).fill,card=getComputedStyle(document.querySelector('#tabPractice .q-card')).backgroundColor,acc=getComputedStyle(document.documentElement).getPropertyValue('--accent').trim();
  const b1=[...new Set(q('polygon[data-bar]').map(col))],b2=[...new Set(q('polygon[data-bar2]').map(col))],sh=['.fsq1','.fsq2','.fsq3'].map(s=>[...new Set(q('figure[data-fig="squares"] '+s).map(col))]),mc=[...new Set(q('polygon[data-mcell]').map(col))];
  const route=[...new Set(q('line[data-route]').map(e=>getComputedStyle(e).stroke))],arrow=[...new Set(q('polygon[data-arrow]').map(col))];
  return {b1,b2,bars:b1.length===1&&b2.length===1?cr(b1[0],b2[0]):0,b1card:b1.length===1?cr(b1[0],card):0,b2card:b2.length===1?cr(b2[0],card):0,
    sh:sh.map(x=>x[0]),shc:sh.every(x=>x.length===1)?[cr(sh[0][0],sh[1][0]),cr(sh[1][0],sh[2][0]),cr(sh[0][0],sh[2][0])]:[],shcard:sh.every(x=>x.length===1)?sh.map(x=>cr(x[0],card)):[],
    mc,mccard:mc.length===1?cr(mc[0],card):0,
    route,arrow,acc:rgb(acc).join(),routeRgb:route.map(c=>rgb(c).join()),arrowRgb:arrow.map(c=>rgb(c).join())};}"""
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
with sync_playwright() as p:
    b = p.chromium.launch()
    has = None; y9min = {}
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); pg = ctx.new_page(); errs = []; cons = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' else None)
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            if has is None:
                has = pg.evaluate("typeof figGridmap==='function'")
                if not has:  # --live tests main before Phase 2b-3
                    ok(True, 'this page has no Phase 2b-3 figures yet (main before Phase 2b-3): nothing to check'); ctx.close(); break
            if dev == 'phone320':  # the smallest Year 9 figure text on this screen (the gallery has every figure)
                pg.goto(url + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
                y9min[scheme] = pg.evaluate(MIN_PX, '.gallery'); pg.goto(url); pg.wait_for_timeout(300)
            pg.evaluate(f'COURSES.push({FXH});renderHome()')
            pg.evaluate("switchCourse('fxh')"); pg.wait_for_function("ACTIVE.id==='fxh'", timeout=5000)
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            n = pg.evaluate("CHAPTERS[0].questionPool.length"); cards = pg.evaluate(CARDS)
            figs = [c for c in cards if c['t']]
            types = sorted({c['t'] for c in figs})
            ok(len(cards) == n and len(figs) == n and types == TYPES, f'{tag}: all {n} fixture questions show their figure ({len(figs)} figures, {len(types)} types: {", ".join(types)})')
            bad = [c['id'] for c in figs if not (c['alt'] > 20 and c['title'] and c['shown'] and c['inside'])]
            ok(not bad, f'{tag}: every figure is an SVG with an alt text, shown inside its card' + (f' — not: {bad}' if bad else ''))
            cl = pg.evaluate(CELLS); gm = [c['px'] for c in cl if c['f'] == 'gridmap']; sq = [c['px'] for c in cl if c['f'] == 'squares']
            ok(gm and sq and min(gm) >= 30 - 0.05 and min(sq) >= 18 - 0.05, f'{tag}: grid map cells at least 30 px (smallest {min(gm):.1f}) and squares cells at least 18 px (smallest {min(sq):.1f}) on the screen')
            if dev == 'phone320':
                m, s = pg.evaluate(MIN_PX, '#tabPractice'); ym, ys = y9min[scheme]
                ok(m >= ym - 0.05, f'{tag}: the smallest figure text is {m:.1f} px ("{s}"), not smaller than the smallest Year 9 figure text here ({ym:.1f} px, "{ys}")')
                for c in figs:
                    pg.locator(f'#{c["id"]} figure.fig-data').screenshot(path=os.path.join(shots, f'{scheme}-{c["t"]}-{c["id"]}.png'))
            fl = pg.evaluate(FILLS)
            ok(fl['bars'] >= 1.5 and fl['b1card'] >= 1.1 and fl['b2card'] >= 1.5, f'{tag}: the two bar tints differ clearly (contrast {fl["bars"]:.2f} between them; {fl["b1card"]:.2f} and {fl["b2card"]:.2f} against the card)')
            ok(len(fl['shc']) == 3 and min(fl['shc']) >= 1.1 and len(set(fl['sh'])) == 3, f'{tag}: the three shape tints differ from each other (contrast at least 1.1: ' + ', '.join(f'{v:.2f}' for v in fl['shc']) + ')')
            ok(len(fl['shcard']) == 3 and min(fl['shcard']) >= 1.5, f'{tag}: every shape tint has contrast at least 1.5 against the card (light, medium, dark: ' + ', '.join(f'{v:.2f}' for v in fl['shcard']) + ')')
            ok(len(fl['mc']) == 1 and fl['mccard'] >= 1.3, f'{tag}: the shaded mark cells of the grid maps have contrast at least 1.3 against the card ({fl["mccard"]:.2f})')
            ok(fl['routeRgb'] == [fl['acc']] and fl['arrowRgb'] == [fl['acc']], f'{tag}: the route and its arrowhead are in the accent colour ({fl["routeRgb"]}, {fl["arrowRgb"]} vs {fl["acc"]})')
            if dev == 'iphone':
                pg.evaluate('setShowDiagrams(false)'); pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
                c2 = [c for c in pg.evaluate(CARDS) if c['t']]
                ok(all(c['shown'] for c in c2 if c['need'] == 'R') and not any(c['shown'] for c in c2 if c['need'] == 'H') and any(c['need'] == 'H' for c in c2),
                   f'{tag}: "Show diagrams" off: every REQUIRED figure is still shown ({sum(c["need"] == "R" for c in c2)}), every HELPFUL one hidden ({sum(c["need"] == "H" for c in c2)})')
                pg.evaluate('setShowDiagrams(true)')
            ok(not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs and not cons, f'{tag}: no page errors or console errors' + (f' ({(errs + cons)[:2]})' if errs or cons else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
