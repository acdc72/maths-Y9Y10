"""Browser checks for Phase 2b-1 (docs/figures-2b.md): the eight data and graph figure types (dot plot, column, picture,
sector, line, tree, two-way table, Venn) in the TEST-ONLY fixture course tests/fixtures/fx-figures-2b.js (added to COURSES
by this test, never by index.html), in its Practice cards on 320 px, iPhone, iPad and laptop, light and dark:
  - every fixture question shows its figure, an SVG with an alt text, inside its card;
  - no text smaller on screen than the smallest text in the Year 9 figures on the same screen width
    (measured in the gallery, 320 px only: the smallest screen);
  - sector and Venn fills differ from each other and from the card in light and in dark; text keeps its colour;
  - "Show diagrams" off does not hide them (every fixture figure is REQUIRED);
  - no sideways scroll, no page errors.
Screenshots of every figure at 320 px, light and dark, go to tests/output/figures-2b/ (not committed).
Usage: python figures_2b_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'figures-2b')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FXF = "{id:'fxf',title:'Fixture Figures',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b.js',version:'test',unitWord:'units'}"
# the smallest text on screen (px) in the figures under `where`
MIN_PX = r"""(where)=>{let m=1e9,s='';document.querySelectorAll(where+' figure.fig-svg svg text').forEach(t=>{if(!t.textContent.trim()||!t.getBoundingClientRect().width)return;
  const px=parseFloat(getComputedStyle(t).fontSize)*t.getScreenCTM().a;if(px<m){m=px;s=t.textContent;}});return [m,s];}"""
CARDS = r"""()=>[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const f=c.querySelector('figure.fig-data'),svg=f&&f.querySelector('svg'),r=c.getBoundingClientRect(),b=svg&&svg.getBoundingClientRect();
  return {id:c.id,t:f?f.dataset.fig:null,alt:svg?(svg.getAttribute('aria-label')||'').length:0,title:svg?!!svg.querySelector('title'):false,
    inside:!!b&&b.width>0&&b.left>=r.left-0.5&&b.right<=r.right+0.5,shown:!!b&&b.height>0}})"""
FILLS = r"""()=>{const col=e=>getComputedStyle(e).fill,card=getComputedStyle(document.querySelector('#tabPractice .q-card')).backgroundColor;
  const sec=[...document.querySelectorAll('#tabPractice figure[data-fig="sector"]')].map(f=>[...f.querySelectorAll('path[data-sec]')].map(col)),sh=[...document.querySelectorAll('#tabPractice figure[data-fig="venn"] path[data-shade]')].map(col);
  const t=[...document.querySelectorAll('#tabPractice figure.fig-data svg text.fl')].map(e=>getComputedStyle(e).fill);
  return {sec,sh,card,t:[...new Set(t)]};}"""
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
with sync_playwright() as p:
    b = p.chromium.launch()
    has = None; y9min = {}
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            if has is None:
                has = pg.evaluate("typeof FIG2B!=='undefined'")
                if not has:  # --live tests main before Phase 2b-1
                    ok(True, 'this page has no Phase 2b-1 figures yet (main before Phase 2b-1): nothing to check'); ctx.close(); break
            if dev == 'phone320':  # the smallest Year 9 figure text on this screen (the gallery has every figure)
                pg.goto(url + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
                y9min[scheme] = pg.evaluate(MIN_PX, '.gallery'); pg.goto(url); pg.wait_for_timeout(300)
            pg.evaluate(f'COURSES.push({FXF});renderHome()')
            pg.evaluate("switchCourse('fxf')"); pg.wait_for_function("ACTIVE.id==='fxf'", timeout=5000)
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            n = pg.evaluate("CHAPTERS[0].questionPool.length"); cards = pg.evaluate(CARDS)
            figs = [c for c in cards if c['t']]
            types = sorted({c['t'] for c in figs})
            ok(len(cards) == n and len(figs) == n and len(types) == 8, f'{tag}: all {n} fixture questions show their figure ({len(figs)} figures, {len(types)} types: {", ".join(types)})')
            bad = [c['id'] for c in figs if not (c['alt'] > 20 and c['title'] and c['shown'] and c['inside'])]
            ok(not bad, f'{tag}: every figure is an SVG with an alt text, shown inside its card' + (f' — not: {bad}' if bad else ''))
            if dev == 'phone320':
                m, s = pg.evaluate(MIN_PX, '#tabPractice'); ym, ys = y9min[scheme]
                ok(m >= ym - 0.05, f'{tag}: the smallest figure text is {m:.1f} px ("{s}"), not smaller than the smallest Year 9 figure text here ({ym:.1f} px, "{ys}")')
                for c in figs:
                    pg.locator(f'#{c["id"]} figure.fig-data').screenshot(path=os.path.join(shots, f'{scheme}-{c["t"]}-{c["id"]}.png'))
            fl = pg.evaluate(FILLS)
            ok(len(fl['sec']) >= 2 and all(len(set(x)) == len(x) and fl['card'] not in x for x in fl['sec']) and fl['sh'] and all(x not in ('none', fl['card']) for x in fl['sh']),
               f'{tag}: sector fills differ from each other and from the card; Venn shading is drawn ({sum(len(x) for x in fl["sec"])} sectors, {len(fl["sh"])} shaded regions)')
            ok(len(fl['t']) == 1, f'{tag}: every figure label has the same text colour ({fl["t"]})')
            if dev == 'iphone':
                pg.evaluate('setShowDiagrams(false)'); pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
                ok(all(c['shown'] for c in pg.evaluate(CARDS) if c['t']), f'{tag}: "Show diagrams" off: every fixture figure (REQUIRED) is still shown')
                pg.evaluate('setShowDiagrams(true)')
            ok(not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
