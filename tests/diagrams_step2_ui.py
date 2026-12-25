"""Browser checks for feature/diagrams-step2: every quadrilateral, triangle-pair, nested-triangle, general-triangle and
angle figure in Practice (Ch 2, 7, 9, 13, 16, 17), the Ch 7 C1/C2, Ch 9 C1/C2 and Ch 13 C2 Summary cards and the gallery, on 320 and
390 wide phones, iPad and laptop, light and dark: visible, inside the card, every label inside the drawing, label text
at least 14px, contrast at least 4.5:1, alt text, no sideways scroll, the Check button fits; Show diagrams off hides
HELPFUL figures and keeps REQUIRED ones (proofs, nested triangles). Screenshots go to tests/output/screenshots.
Usage: python diagrams_step2_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

GEO = "['quad','tri','tripair','nested','angles']"
SET = """((chId)=>{const ch=CHAPTERS.find(c=>c.id===chId);openChapter(ch);switchTab('practice');
  currentQuestions=ch.questionPool.filter(q=>q.fig&&%s.includes(q.fig.t));buildQuestions();return currentQuestions.map(q=>q.id);})""" % GEO
MEASURE = """((sel)=>{const lum=c=>{const k=c.startsWith('color(srgb')?255:1;const m=c.match(/[\\d.]+/g).map(x=>Number(x)*k);const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};
  return 0.2126*f(m[0])+0.7152*f(m[1])+0.0722*f(m[2]);};
  const bgOf=e=>{for(let n=e;n;n=n.parentElement){const b=getComputedStyle(n).backgroundColor;if(b&&!/, 0\\)$/.test(b)&&b!=='transparent')return b;}return 'rgb(255,255,255)'};
  return [...document.querySelectorAll(sel)].filter(f=>getComputedStyle(f).display!=='none').map(fig=>{const card=fig.closest('.q-card,.concept-body,.gal-item');const svg=fig.querySelector('svg');
    const sr=svg.getBoundingClientRect(),cr=card.getBoundingClientRect(),k=svg.getScreenCTM().a;
    const texts=[...svg.querySelectorAll('text')].filter(t=>t.textContent&&!t.classList.contains('fn'));
    const outside=texts.filter(t=>{const r=t.getBoundingClientRect();return r.left<sr.left-1||r.right>sr.right+1||r.top<sr.top-1||r.bottom>sr.bottom+1}).map(t=>t.textContent);
    const px=texts.map(t=>parseFloat(getComputedStyle(t).fontSize)*k);
    const ratio=texts.map(t=>{const a=lum(getComputedStyle(t).fill),b=lum(bgOf(fig));return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)});
    return {id:(fig.closest('.q-card')||{}).id||'card',visible:sr.width>60&&sr.height>30,inside:sr.left>=cr.left-0.5&&sr.right<=cr.right+0.5,outside,
      minPx:px.length?Math.min(...px):99,minRatio:ratio.length?Math.min(...ratio):99,aria:svg.getAttribute('aria-label')||''};});})"""

def check_figs(pg, tag, sel, where, expect=None):
    figs = pg.evaluate(MEASURE, sel)
    if expect is not None: ok(len(figs) == expect, f'{tag}: {where}: {expect} figures shown ({len(figs)})')
    bad_in = [f['id'] for f in figs if not (f['visible'] and f['inside'])]
    bad_lab = [(f['id'], f['outside']) for f in figs if f['outside']]
    ok(figs and not bad_in, f'{tag}: {where}: figures visible and inside their cards' + (f' — {bad_in}' if bad_in else ''))
    ok(figs and not bad_lab, f'{tag}: {where}: every label inside its drawing' + (f' — {bad_lab[:3]}' if bad_lab else ''))
    mn = min(f['minPx'] for f in figs) if figs else 0
    ok(mn >= 14, f'{tag}: {where}: label text at least 14px (smallest {mn:.1f}px)')
    mr = min(f['minRatio'] for f in figs) if figs else 0
    ok(mr >= 4.5, f'{tag}: {where}: label contrast at least 4.5:1 (lowest {mr:.2f})')
    ok(all(len(f['aria']) > 20 for f in figs), f'{tag}: {where}: every figure has alt text')
    return figs

EXPECT = {2: 3, 7: 28, 9: 14, 13: 2, 16: 3, 17: 1}
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp in [('iphone-se', {'width': 320, 'height': 640}), ('iphone', {'width': 390, 'height': 844}),
                    ('ipad', {'width': 820, 'height': 1180}), ('laptop', {'width': 1366, 'height': 768})]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
            total = 0
            for ch, n in EXPECT.items():
                ids = pg.evaluate(SET, ch); pg.wait_for_timeout(120); total += len(ids)
                check_figs(pg, tag, '#tabPractice figure.fig-svg', f'Ch {ch} Practice', n)
                ok(pg.evaluate("[...document.querySelectorAll('#tabPractice .q-card')].every(c=>{const s=c.querySelector('.q-submit');return !s||s.getBoundingClientRect().right<=c.getBoundingClientRect().right-1})")
                   and pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: Ch {ch} Practice: Check buttons fit, no sideways scroll')
                if dev in ('iphone-se', 'laptop') and ch in (7, 9):
                    pg.locator('#qc_0').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-step2-ch{ch}.png'))
            ok(total == 51, f'{tag}: 51 step-2 questions shown with figures ({total})')
            # a proof card with its figure still works
            pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===7));switchTab('practice');currentQuestions=[QBYID.get('7-1nvn0aq'),QBYID.get('7-0w6f6d9')];buildQuestions()"); pg.wait_for_timeout(150)
            ok(pg.locator('#qc_0 figure.fig-svg').count() == 1 and pg.locator('#qc_0 .proof-note, #qc_0 button:has-text("Show")').count() >= 1,
               f'{tag}: the rhombus proof card shows its figure and its proof controls')
            pg.fill('#qi_1', '110, 70, 110'); pg.click('#qc_1 .q-submit'); pg.wait_for_timeout(100)
            ok(pg.inner_text('#qf_1').startswith('✅'), f'{tag}: a figure question still marks a right answer')
            # Summary cards
            for ch, k, n, where in [(7, 0, 6, 'Ch 7 C1 card'), (7, 1, 4, 'Ch 7 C2 card'), (9, 0, 2, 'Ch 9 C1 card'), (9, 1, 3, 'Ch 9 C2 card'), (13, 1, 2, 'Ch 13 C2 card')]:
                pg.evaluate(f"openChapter(CHAPTERS.find(c=>c.id==={ch}));switchTab('summary');toggleConcept({k})"); pg.wait_for_timeout(200)
                check_figs(pg, tag, f'#cc_{k} figure.fig-svg', where, n)
                ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: {where}: no sideways scroll')
                if dev in ('iphone-se', 'laptop'):
                    pg.locator(f'#cc_{k} figure.fig-svg').first.scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-step2-card{ch}-{k + 1}.png'))
            # Ch 7 C1 congruence pairs: one pair per row on phones, two per row on iPad and laptop
            rows = pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===7));switchTab('summary');toggleConcept(0);new Set([...document.querySelectorAll('#cc_0 .fig-grid figure')].map(f=>Math.round(f.getBoundingClientRect().top))).size")
            want = 4 if dev.startswith('iphone') else 2
            ok(rows == want, f'{tag}: Ch 7 C1: SSS, SAS, AAS, RHS pairs in {want} rows ({rows})')
            caps = pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===7));switchTab('summary');toggleConcept(1);[...document.querySelectorAll('#cc_1 figcaption')].map(e=>e.textContent).join()")
            ok(caps == 'Parallelogram,Rectangle,Rhombus,Square', f'{tag}: Ch 7 C2 captions ({caps})')
            # Show diagrams off: HELPFUL hidden, REQUIRED kept
            pg.evaluate("setShowDiagrams(false)"); pg.evaluate(SET, 7); pg.wait_for_timeout(120)
            vis = pg.evaluate("[...document.querySelectorAll('#tabPractice figure.fig-svg')].map(f=>[getComputedStyle(f).display!=='none',f.dataset.need||'R'])")
            ok(all(v[0] == (v[1] == 'R') for v in vis) and sum(1 for v in vis if v[0]) == 3, f'{tag}: diagrams off: Ch 7 shows only its 3 REQUIRED proof figures')
            pg.evaluate(SET, 9); pg.wait_for_timeout(120)
            vis = pg.evaluate("[...document.querySelectorAll('#tabPractice figure.fig-svg')].map(f=>[getComputedStyle(f).display!=='none',f.dataset.need||'R'])")
            ok(all(v[0] == (v[1] == 'R') for v in vis) and sum(1 for v in vis if v[0]) == 4, f'{tag}: diagrams off: Ch 9 shows only its 4 REQUIRED nested-triangle figures')
            pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===7));switchTab('summary');toggleConcept(0)"); pg.wait_for_timeout(150)
            ok(pg.evaluate("[...document.querySelectorAll('#cc_0 figure.fig-svg')].map(f=>getComputedStyle(f).display==='none').join()") == 'false,false,false,false,true,true',
               f'{tag}: diagrams off: the Ch 7 C1 card keeps its 4 REQUIRED pairs and hides the 2 worked ones')
            pg.evaluate("setShowDiagrams(true)")
            # Gallery
            pg.goto(base + '?gallery'); pg.wait_for_timeout(700)
            check_figs(pg, tag, '.gallery figure.fig-svg', 'gallery')
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll (gallery)')
            pg.screenshot(path=os.path.join(shots, f'gallery-step2-{dev}-{scheme}.png'), full_page=True)
            ok(not errs, f'{tag}: no console errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
