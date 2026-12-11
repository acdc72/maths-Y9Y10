"""Browser checks for Phase 2b-2 (docs/figures-2b2.md): the ten geometry and number figure types (number line,
clock, fraction models, circle, polygon, parallel lines, angles at a point, rectilinear shape, cube stack, net) in the
TEST-ONLY fixture course tests/fixtures/fx-figures-2b2.js (added to COURSES by this test, never by index.html), in its
Practice cards on 320 px, iPhone, iPad and laptop, light and dark:
  - every fixture question shows its figure, an SVG with an alt text, inside its card;
  - no text smaller on screen than the smallest text in the Year 9 figures on the same screen width (320 px: the
    smallest screen, measured in the gallery);
  - shaded fraction parts differ from unshaded ones and from the card; the three cube faces (top, front, right) differ
    from each other and from the card; the clock's hands are thicker than its face; text keeps one colour;
  - "Show diagrams" off hides only the HELPFUL figures; every REQUIRED one is still shown;
  - no sideways scroll, no page errors.
Screenshots of every figure at 320 px, light and dark, go to tests/output/figures-2b2/ (not committed).
Usage: python figures_2b2_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'figures-2b2')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FXG = "{id:'fxg',title:'Fixture Figures 2',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b2.js',version:'test',unitWord:'units'}"
TYPES = ['angpoint', 'circle', 'clock', 'cubes', 'fraction', 'net', 'numberline', 'parallel', 'polygon', 'rectilinear']
# the smallest text on screen (px) in the figures under `where`
MIN_PX = r"""(where)=>{let m=1e9,s='';document.querySelectorAll(where+' figure.fig-svg svg text').forEach(t=>{if(!t.textContent.trim()||!t.getBoundingClientRect().width)return;
  const px=parseFloat(getComputedStyle(t).fontSize)*t.getScreenCTM().a;if(px<m){m=px;s=t.textContent;}});return [m,s];}"""
CARDS = r"""()=>[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const f=c.querySelector('figure.fig-data'),svg=f&&f.querySelector('svg'),r=c.getBoundingClientRect(),b=svg&&svg.getBoundingClientRect();
  return {id:c.id,t:f?f.dataset.fig:null,need:f?(f.dataset.need||'R'):null,alt:svg?(svg.getAttribute('aria-label')||'').length:0,title:svg?!!svg.querySelector('title'):false,
    inside:!!b&&b.width>0&&b.left>=r.left-0.5&&b.right<=r.right+0.5,shown:!!b&&b.height>0}})"""
FILLS = r"""()=>{const col=e=>getComputedStyle(e).fill,sw=e=>parseFloat(getComputedStyle(e).strokeWidth),card=getComputedStyle(document.querySelector('#tabPractice .q-card')).backgroundColor,q=s=>[...document.querySelectorAll('#tabPractice '+s)];
  return {on:[...new Set(q('.ffr.fon').map(col))],off:[...new Set(q('.ffr:not(.fon)').map(col))],cube:['.fq1','.fq2','.fq3'].map(s=>[...new Set(q(s).map(col))]),card,
    hand:q('line[data-hand]').map(sw),face:q('[data-face="1"]').map(sw),t:[...new Set(q('figure.fig-data svg text.fl').map(e=>getComputedStyle(e).fill))]};}"""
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
                has = pg.evaluate("typeof figNumline==='function'")
                if not has:  # --live tests main before Phase 2b-2
                    ok(True, 'this page has no Phase 2b-2 figures yet (main before Phase 2b-2): nothing to check'); ctx.close(); break
            if dev == 'phone320':  # the smallest Year 9 figure text on this screen (the gallery has every figure)
                pg.goto(url + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
                y9min[scheme] = pg.evaluate(MIN_PX, '.gallery'); pg.goto(url); pg.wait_for_timeout(300)
            pg.evaluate(f'COURSES.push({FXG});renderHome()')
            pg.evaluate("switchCourse('fxg')"); pg.wait_for_function("ACTIVE.id==='fxg'", timeout=5000)
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            n = pg.evaluate("CHAPTERS[0].questionPool.length"); cards = pg.evaluate(CARDS)
            figs = [c for c in cards if c['t']]
            types = sorted({c['t'] for c in figs})
            ok(len(cards) == n and len(figs) == n and types == TYPES, f'{tag}: all {n} fixture questions show their figure ({len(figs)} figures, {len(types)} types: {", ".join(types)})')
            bad = [c['id'] for c in figs if not (c['alt'] > 20 and c['title'] and c['shown'] and c['inside'])]
            ok(not bad, f'{tag}: every figure is an SVG with an alt text, shown inside its card' + (f' — not: {bad}' if bad else ''))
            if dev == 'phone320':
                m, s = pg.evaluate(MIN_PX, '#tabPractice'); ym, ys = y9min[scheme]
                ok(m >= ym - 0.05, f'{tag}: the smallest figure text is {m:.1f} px ("{s}"), not smaller than the smallest Year 9 figure text here ({ym:.1f} px, "{ys}")')
                for c in figs:
                    pg.locator(f'#{c["id"]} figure.fig-data').screenshot(path=os.path.join(shots, f'{scheme}-{c["t"]}-{c["id"]}.png'))
            fl = pg.evaluate(FILLS)
            ok(len(fl['on']) == 1 and fl['on'][0] not in fl['off'] + [fl['card'], 'none'],
               f'{tag}: shaded fraction parts differ from unshaded parts and from the card ({fl["on"]} vs {fl["off"]})')
            cube = [c[0] if len(c) == 1 else None for c in fl['cube']]
            ok(None not in cube and len(set(cube)) == 3 and fl['card'] not in cube, f'{tag}: the top, front and right cube faces differ from each other and from the card ({cube})')
            ok(fl['hand'] and fl['face'] and min(fl['hand']) > max(fl['face']), f'{tag}: the clock hands ({fl["hand"][:2]}) are thicker than the clock face ({fl["face"][:1]})')
            ok(len(fl['t']) == 1, f'{tag}: every figure label has the same text colour ({fl["t"]})')
            if dev == 'iphone':
                pg.evaluate('setShowDiagrams(false)'); pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
                c2 = [c for c in pg.evaluate(CARDS) if c['t']]
                ok(all(c['shown'] for c in c2 if c['need'] == 'R') and not any(c['shown'] for c in c2 if c['need'] == 'H') and any(c['need'] == 'H' for c in c2),
                   f'{tag}: "Show diagrams" off: every REQUIRED figure is still shown ({sum(c["need"] == "R" for c in c2)}), every HELPFUL one hidden ({sum(c["need"] == "H" for c in c2)})')
                pg.evaluate('setShowDiagrams(true)')
            ok(not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
