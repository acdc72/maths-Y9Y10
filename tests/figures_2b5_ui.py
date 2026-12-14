"""Browser checks for Phase 2b-5 (docs/figures-2b5.md): the timeline in the TEST-ONLY fixture course
tests/fixtures/fx-figures-2b5.js (fxj, added to COURSES by this test, never by index.html), in its Practice cards on
320 px, iPhone, iPad and laptop, light and dark:
  - every fixture question shows its figure, an SVG with an alt text, inside its card;
  - the ticks at least 3 px apart on the screen, and every event's dot at least 6 px across (320 px: the smallest screen);
  - no text smaller on screen than the smallest text in the Year 9 figures on the same screen width;
  - with the browser's own font: every label's ink at least 4 units from every other text and clear of the line, the
    ticks, the dots and the leaders (2 units), and every text inside the viewBox;
  - the "?" in the colour of every unknown in a figure (--fig-u, bold); the dots stand out from the card (contrast at least 3);
  - "Show diagrams" off: every REQUIRED figure is still shown;
  - no sideways scroll, no console errors, no page errors.
Screenshots of every figure at 320 px, light and dark, go to tests/output/figures-2b5/ (not committed).
Usage: python figures_2b5_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'figures-2b5')
os.makedirs(shots, exist_ok=True)
for _f in os.listdir(shots):  # the practice set's order changes from run to run: start with no old screenshots
    if _f.endswith('.png'): os.remove(os.path.join(shots, _f))
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FXJ = "{id:'fxj',title:'Fixture Figures 5',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b5.js',version:'test',unitWord:'units'}"
MIN_PX = r"""(where)=>{let m=1e9,s='';document.querySelectorAll(where+' figure.fig-svg svg text').forEach(t=>{if(!t.textContent.trim()||!t.getBoundingClientRect().width)return;
  const px=parseFloat(getComputedStyle(t).fontSize)*t.getScreenCTM().a;if(px<m){m=px;s=t.textContent;}});return [m,s];}"""
CARDS = r"""()=>[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const f=c.querySelector('figure.fig-data'),svg=f&&f.querySelector('svg'),r=c.getBoundingClientRect(),b=svg&&svg.getBoundingClientRect();
  return {id:c.id,t:f?f.dataset.fig:null,need:f?(f.dataset.need||'R'):null,alt:svg?(svg.getAttribute('aria-label')||'').length:0,title:svg?!!svg.querySelector('title'):false,
    inside:!!b&&b.width>0&&b.left>=r.left-0.5&&b.right<=r.right+0.5,shown:!!b&&b.height>0}})"""
# on-screen sizes, in CSS px: the smallest gap between two ticks and the smallest dot
SIZES = r"""()=>{let tick=1e9,dot=1e9;document.querySelectorAll('#tabPractice figure[data-fig="timeline"] svg').forEach(svg=>{const k=svg.getScreenCTM().a,
  x=[...svg.querySelectorAll('line[data-tv]')].map(l=>+l.getAttribute('x1')).sort((a,b)=>a-b);tick=Math.min(tick,Math.min(...x.slice(1).map((v,i)=>v-x[i]))*k);
  svg.querySelectorAll('circle[data-ev]').forEach(c=>{dot=Math.min(dot,2*c.r.baseVal.value*k);});});return {tick,dot};}"""
# with the browser's own font metrics (glyph ink from getBBox, in SVG units): texts 4 apart; labels 2 clear of strokes
INK = r"""()=>{const out=[];document.querySelectorAll('#tabPractice figure[data-fig="timeline"] svg').forEach(svg=>{const id=svg.closest('.q-card').id,vb=svg.viewBox.baseVal;
  const T=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()).map(t=>{const b=t.getBBox();return {s:t.textContent,role:t.dataset.role||'',b:[b.x,b.y+b.height*0.12,b.x+b.width,b.y+b.height*0.88]};});
  const gap=(p,q)=>Math.hypot(Math.max(0,p[0]-q[2],q[0]-p[2]),Math.max(0,p[1]-q[3],q[1]-p[3]));
  const segs=[...svg.querySelectorAll('line')].map(l=>[+l.getAttribute('x1'),+l.getAttribute('y1'),+l.getAttribute('x2'),+l.getAttribute('y2'),l.dataset.lead]);
  const sd=(s,q)=>{let d=1e9;for(let i=0;i<=40;i++){const x=s[0]+(s[2]-s[0])*i/40,y=s[1]+(s[3]-s[1])*i/40;d=Math.min(d,Math.hypot(Math.max(0,q[0]-x,x-q[2]),Math.max(0,q[1]-y,y-q[3])));}return d;};
  const dots=[...svg.querySelectorAll('circle[data-ev]')].map(c=>[+c.getAttribute('cx')-4.5,-4.5,+c.getAttribute('cx')+4.5,4.5]);
  T.forEach((t,i)=>{if(t.b[0]<vb.x||t.b[2]>vb.x+vb.width||t.b[1]<vb.y||t.b[3]>vb.y+vb.height)out.push(`${id}: "${t.s}" outside the viewBox`);
    T.forEach((u,j)=>{if(j>i&&gap(t.b,u.b)<4)out.push(`${id}: "${t.s}" and "${u.s}" ${gap(t.b,u.b).toFixed(1)} apart`);});
    if(/^ev/.test(t.role)){const own=t.role.slice(2);segs.forEach(s=>{if(s[4]===own)return;if(sd(s,t.b)<2)out.push(`${id}: "${t.s}" touches a line`);});
      dots.forEach(d=>{if(gap(d,t.b)<2)out.push(`${id}: "${t.s}" touches a dot`);});}});});return out;}"""
COLOURS = r"""()=>{const cv=document.createElement('canvas');cv.width=cv.height=1;const g=cv.getContext('2d',{willReadFrequently:true});
  const card=getComputedStyle(document.querySelector('#tabPractice .q-card')).backgroundColor;
  const rgb=c=>{g.clearRect(0,0,1,1);g.fillStyle=card;g.fillRect(0,0,1,1);g.fillStyle=c;g.fillRect(0,0,1,1);return [...g.getImageData(0,0,1,1).data].slice(0,3);};
  const L=c=>{const v=rgb(c).map(x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4);});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2];},cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
  const acc=rgb(getComputedStyle(document.documentElement).getPropertyValue('--fig-u').trim()).join();
  const q=[...document.querySelectorAll('#tabPractice figure[data-fig="timeline"] text')].filter(t=>t.textContent==='?').map(t=>rgb(getComputedStyle(t).fill).join());
  const d=[...new Set([...document.querySelectorAll('#tabPractice circle[data-ev]')].map(c=>getComputedStyle(c).fill))];
  return {acc,q:[...new Set(q)],dot:Math.min(...d.map(c=>cr(c,card)))};}"""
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
                has = pg.evaluate("typeof figTimeline==='function'")
                if not has:  # --live tests main before Phase 2b-5
                    ok(True, 'this page has no Phase 2b-5 timeline yet (main before Phase 2b-5): nothing to check'); ctx.close(); break
            if dev == 'phone320':  # the smallest Year 9 figure text on this screen (the gallery has every figure)
                pg.goto(url + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
                y9min[scheme] = pg.evaluate(MIN_PX, '.gallery'); pg.goto(url); pg.wait_for_timeout(300)
            pg.evaluate(f'COURSES.push({FXJ});renderHome()')
            pg.evaluate("switchCourse('fxj')"); pg.wait_for_function("ACTIVE.id==='fxj'", timeout=5000)
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            n = pg.evaluate("CHAPTERS[0].questionPool.length"); cards = pg.evaluate(CARDS)
            figs = [c for c in cards if c['t']]
            ok(len(cards) == n and len(figs) == n and all(c['t'] == 'timeline' for c in figs), f'{tag}: all {n} fixture questions show their timeline ({len(figs)} figures)')
            bad = [c['id'] for c in figs if not (c['alt'] > 20 and c['title'] and c['shown'] and c['inside'])]
            ok(not bad, f'{tag}: every figure is an SVG with an alt text, shown inside its card' + (f' — not: {bad}' if bad else ''))
            sz = pg.evaluate(SIZES)
            ok(sz['tick'] >= 3 and sz['dot'] >= 6, f'{tag}: on the screen the ticks are at least 3 px apart (smallest {sz["tick"]:.1f}) and every dot at least 6 px across ({sz["dot"]:.1f})')
            ink = pg.evaluate(INK)
            ok(not ink, f'{tag}: with the browser\'s font every text is inside its figure, 4 units from every other text, and no event label touches a line, a tick, a dot or another leader' + (f' — {ink[:3]}' if ink else ''))
            if dev == 'phone320':
                m, s = pg.evaluate(MIN_PX, '#tabPractice'); ym, ys = y9min[scheme]
                ok(m >= ym - 0.05, f'{tag}: the smallest figure text is {m:.1f} px ("{s}"), not smaller than the smallest Year 9 figure text here ({ym:.1f} px, "{ys}")')
                for c in figs:
                    pg.locator(f'#{c["id"]} figure.fig-data').screenshot(path=os.path.join(shots, f'{scheme}-{c["id"]}.png'))
            co = pg.evaluate(COLOURS)
            ok(co['q'] == [co['acc']] and co['dot'] >= 3, f'{tag}: the "?" is in the figures\' unknown colour, --fig-u, as every unknown in a figure ({co["q"]} vs {co["acc"]}) and the dots stand out from the card (contrast {co["dot"]:.1f})')
            if dev == 'iphone':
                pg.evaluate('setShowDiagrams(false)'); pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
                c2 = [c for c in pg.evaluate(CARDS) if c['t']]
                ok(c2 and all(c['shown'] for c in c2 if c['need'] == 'R') and not any(c['shown'] for c in c2 if c['need'] == 'H'),
                   f'{tag}: "Show diagrams" off: every REQUIRED figure is still shown ({sum(c["need"] == "R" for c in c2)})')
                pg.evaluate('setShowDiagrams(true)')
            ok(not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs and not cons, f'{tag}: no page errors or console errors' + (f' ({(errs + cons)[:2]})' if errs or cons else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
