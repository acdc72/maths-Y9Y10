"""Browser checks for Phase 2b-4 (docs/figures-2b4.md): the centimetre ruler, the measuring jug, the kitchen scale dial
and dashed lines on a polygon in the TEST-ONLY fixture course tests/fixtures/fx-figures-2b4.js (fxi, added to COURSES by
this test, never by index.html), in its Practice cards on 320 px, iPhone, iPad and laptop, light and dark:
  - every fixture question shows its figure, an SVG with an alt text, inside its card;
  - a centimetre on a ruler at least 12 px, a millimetre at least 1.5 px, and the jug's and dial's small marks at least
    3 px apart on the screen (320 px: the smallest screen);
  - no text smaller on screen than the smallest text in the Year 9 figures on the same screen width;
  - the water and both object bar tints have contrast at least 1.1 against the card, and the two bars different colours
    (the palette's tints all have about the same lightness: the bars differ in hue, and each has its own label);
    the water's top line, the dial's pointer and the dashed lines are in the accent colour;
  - "Show diagrams" off hides only the HELPFUL figures; every REQUIRED one is still shown;
  - no sideways scroll, no console errors, no page errors.
Screenshots of every figure at 320 px, light and dark, go to tests/output/figures-2b4/ (not committed).
Usage: python figures_2b4_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'figures-2b4')
os.makedirs(shots, exist_ok=True)
for _f in os.listdir(shots):  # the practice set's order changes from run to run: start with no old screenshots
    if _f.endswith('.png'): os.remove(os.path.join(shots, _f))
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FXI = "{id:'fxi',title:'Fixture Figures 4',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b4.js',version:'test',unitWord:'units'}"
TYPES = ['dial', 'jug', 'polygon', 'ruler']
MIN_PX = r"""(where)=>{let m=1e9,s='';document.querySelectorAll(where+' figure.fig-svg svg text').forEach(t=>{if(!t.textContent.trim()||!t.getBoundingClientRect().width)return;
  const px=parseFloat(getComputedStyle(t).fontSize)*t.getScreenCTM().a;if(px<m){m=px;s=t.textContent;}});return [m,s];}"""
CARDS = r"""()=>[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const f=c.querySelector('figure.fig-data'),svg=f&&f.querySelector('svg'),r=c.getBoundingClientRect(),b=svg&&svg.getBoundingClientRect();
  return {id:c.id,t:f?f.dataset.fig:null,need:f?(f.dataset.need||'R'):null,alt:svg?(svg.getAttribute('aria-label')||'').length:0,title:svg?!!svg.querySelector('title'):false,
    inside:!!b&&b.width>0&&b.left>=r.left-0.5&&b.right<=r.right+0.5,shown:!!b&&b.height>0}})"""
# on-screen spacing, in CSS px: a ruler's cm and mm, the jug's small marks (by height), the dial's small marks (arc at the tick's outer end)
GAPS = r"""()=>{const out={cm:1e9,mm:1e9,jug:1e9,dial:1e9};
  document.querySelectorAll('#tabPractice figure[data-fig="ruler"] svg').forEach(svg=>{const k=svg.getScreenCTM().a,x=s=>[...svg.querySelectorAll(s)].map(l=>+l.getAttribute('x1')).sort((a,b)=>a-b);
    const g=a=>Math.min(...a.slice(1).map((v,i)=>v-a[i]));const c=x('line[data-cm]');out.cm=Math.min(out.cm,g(c)*k);const m=x('line[data-mm]').concat(c).sort((a,b)=>a-b);if(svg.querySelector('line[data-mm]'))out.mm=Math.min(out.mm,g(m)*k);});
  document.querySelectorAll('#tabPractice figure[data-fig="jug"] svg').forEach(svg=>{const k=svg.getScreenCTM().a,y=[...svg.querySelectorAll('line[data-tv]')].map(l=>+l.getAttribute('y1')).sort((a,b)=>a-b);
    out.jug=Math.min(out.jug,Math.min(...y.slice(1).map((v,i)=>v-y[i]))*k);});
  document.querySelectorAll('#tabPractice figure[data-fig="dial"] svg').forEach(svg=>{const k=svg.getScreenCTM().a,p=[...svg.querySelectorAll('line[data-tv]')].map(l=>[+l.getAttribute('x2'),+l.getAttribute('y2')]);
    out.dial=Math.min(out.dial,Math.min(...p.slice(1).map((v,i)=>Math.hypot(v[0]-p[i][0],v[1]-p[i][1])))*k);});
  return out;}"""
# fills, as sRGB, and their contrast ratios (WCAG relative luminance)
FILLS = r"""()=>{const cv=document.createElement('canvas');cv.width=cv.height=1;const g=cv.getContext('2d',{willReadFrequently:true});
  const card=getComputedStyle(document.querySelector('#tabPractice .q-card')).backgroundColor;
  const rgb=c=>{g.clearRect(0,0,1,1);g.fillStyle=card;g.fillRect(0,0,1,1);g.fillStyle=c;g.fillRect(0,0,1,1);return [...g.getImageData(0,0,1,1).data].slice(0,3);};
  const L=c=>{const v=rgb(c).map(x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4);});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2];},cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
  const q=s=>[...document.querySelectorAll('#tabPractice '+s)],u=(s,p)=>[...new Set(q(s).map(e=>getComputedStyle(e)[p]))],acc=rgb(getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()).join();
  const water=u('polygon[data-water]','fill'),b0=u('path[data-obj="0"]','fill'),b1=u('path[data-obj="1"]','fill');
  const st=s=>u(s,'stroke').map(c=>rgb(c).join());
  return {water:water.length===1?cr(water[0],card):0,b0:b0.length===1?cr(b0[0],card):0,b1:b1.length===1?cr(b1[0],card):0,bars:b0.length===1&&b1.length===1&&rgb(b0[0]).join()!==rgb(b1[0]).join(),
    acc,level:st('line[data-level]'),needle:st('line[data-needle]'),sym:st('line[data-sym]'),symDash:u('line[data-sym]','strokeDasharray')};}"""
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
                has = pg.evaluate("typeof figRuler==='function'")
                if not has:  # --live tests main before Phase 2b-4
                    ok(True, 'this page has no Phase 2b-4 figures yet (main before Phase 2b-4): nothing to check'); ctx.close(); break
            if dev == 'phone320':  # the smallest Year 9 figure text on this screen (the gallery has every figure)
                pg.goto(url + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
                y9min[scheme] = pg.evaluate(MIN_PX, '.gallery'); pg.goto(url); pg.wait_for_timeout(300)
            pg.evaluate(f'COURSES.push({FXI});renderHome()')
            pg.evaluate("switchCourse('fxi')"); pg.wait_for_function("ACTIVE.id==='fxi'", timeout=5000)
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            n = pg.evaluate("CHAPTERS[0].questionPool.length"); cards = pg.evaluate(CARDS)
            figs = [c for c in cards if c['t']]
            types = sorted({c['t'] for c in figs})
            ok(len(cards) == n and len(figs) == n and types == TYPES, f'{tag}: all {n} fixture questions show their figure ({len(figs)} figures, {len(types)} types: {", ".join(types)})')
            bad = [c['id'] for c in figs if not (c['alt'] > 20 and c['title'] and c['shown'] and c['inside'])]
            ok(not bad, f'{tag}: every figure is an SVG with an alt text, shown inside its card' + (f' — not: {bad}' if bad else ''))
            gp_ = pg.evaluate(GAPS)
            ok(gp_['cm'] >= 12 and gp_['mm'] >= 1.5 and gp_['jug'] >= 3 and gp_['dial'] >= 3,
               f'{tag}: on the screen a centimetre is at least 12 px (smallest {gp_["cm"]:.1f}), a millimetre at least 1.5 px ({gp_["mm"]:.2f}), the jug\'s small marks ({gp_["jug"]:.1f}) and the dial\'s ({gp_["dial"]:.1f}) at least 3 px apart')
            if dev == 'phone320':
                m, s = pg.evaluate(MIN_PX, '#tabPractice'); ym, ys = y9min[scheme]
                ok(m >= ym - 0.05, f'{tag}: the smallest figure text is {m:.1f} px ("{s}"), not smaller than the smallest Year 9 figure text here ({ym:.1f} px, "{ys}")')
                for c in figs:
                    pg.locator(f'#{c["id"]} figure.fig-data').screenshot(path=os.path.join(shots, f'{scheme}-{c["t"]}-{c["id"]}.png'))
            fl = pg.evaluate(FILLS)
            ok(fl['water'] >= 1.1 and fl['b0'] >= 1.1 and fl['b1'] >= 1.1 and fl['bars'],
               f'{tag}: the water ({fl["water"]:.2f}) and the two object bars ({fl["b0"]:.2f}, {fl["b1"]:.2f}) stand out from the card, and the two bars have different colours ({fl["bars"]})')
            ok(fl['level'] == [fl['acc']] and fl['needle'] == [fl['acc']] and fl['sym'] == [fl['acc']] and len(fl['symDash']) == 1 and fl['symDash'][0] not in ('none', ''),
               f'{tag}: the water\'s top line, the dial\'s pointer and the dashed lines are in the accent colour, the lines dashed ({fl["level"]}, {fl["needle"]}, {fl["sym"]} vs {fl["acc"]}; {fl["symDash"]})')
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
