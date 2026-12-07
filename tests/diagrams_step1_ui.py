"""Browser checks for feature/diagrams-step1: every right-triangle figure on 320 and 390 wide phones, iPad and laptop,
light and dark. Each figure is visible, fits inside its card, every label is inside the drawing, label text is at least
14px with contrast at least 4.5:1. Also: the Check button fits at 320px, the Show diagrams setting (REQUIRED always
show), Summary card figures, and the ?gallery page, with screenshots saved to tests/output/screenshots (not committed).
Usage: python diagrams_step1_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

# All figure questions of one chapter into Practice (in pool order)
SET = """((chId)=>{const ch=CHAPTERS.find(c=>c.id===chId);openChapter(ch);switchTab('practice');
  currentQuestions=ch.questionPool.filter(q=>q.fig&&q.fig.t==='rtri');buildQuestions();return currentQuestions.map(q=>q.id);})"""
MEASURE = """((sel)=>{const lum=c=>{const k=c.startsWith('color(srgb')?255:1;const m=c.match(/[\\d.]+/g).map(x=>Number(x)*k);const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};
  return 0.2126*f(m[0])+0.7152*f(m[1])+0.0722*f(m[2]);};
  const bgOf=e=>{for(let n=e;n;n=n.parentElement){const b=getComputedStyle(n).backgroundColor;if(b&&!/, 0\\)$/.test(b)&&b!=='transparent')return b;}return 'rgb(255,255,255)'};
  return [...document.querySelectorAll(sel)].filter(f=>getComputedStyle(f).display!=='none').map(fig=>{const card=fig.closest('.q-card,.concept-body,.gal-item');const svg=fig.querySelector('svg');
    const sr=svg.getBoundingClientRect(),cr=card.getBoundingClientRect(),k=svg.getScreenCTM().a;
    const texts=[...svg.querySelectorAll('text')].filter(t=>t.textContent&&!t.classList.contains('fn'));
    const outside=texts.filter(t=>{const r=t.getBoundingClientRect();return r.left<sr.left-1||r.right>sr.right+1||r.top<sr.top-1||r.bottom>sr.bottom+1}).map(t=>t.textContent);
    const px=texts.map(t=>parseFloat(getComputedStyle(t).fontSize)*k);
    const ratio=texts.map(t=>{const a=lum(getComputedStyle(t).fill),b=lum(bgOf(fig));return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)});
    return {id:(fig.closest('.q-card')||{}).id||'card',visible:sr.width>80&&sr.height>40,inside:sr.left>=cr.left-0.5&&sr.right<=cr.right+0.5,outside,
      minPx:Math.min(...px),minRatio:Math.min(...ratio),aria:svg.getAttribute('aria-label')||''};});})"""

def check_figs(pg, tag, sel, where):
    figs = pg.evaluate(MEASURE, sel)
    bad_in = [f['id'] for f in figs if not (f['visible'] and f['inside'])]
    bad_lab = [(f['id'], f['outside']) for f in figs if f['outside']]
    ok(figs and not bad_in, f'{tag}: {where}: {len(figs)} figures visible and inside their cards' + (f' — {bad_in}' if bad_in else ''))
    ok(figs and not bad_lab, f'{tag}: {where}: every label inside its drawing' + (f' — {bad_lab[:3]}' if bad_lab else ''))
    mn = min(f['minPx'] for f in figs) if figs else 0
    ok(mn >= 14, f'{tag}: {where}: label text at least 14px (smallest {mn:.1f}px)')
    mr = min(f['minRatio'] for f in figs) if figs else 0
    ok(mr >= 4.5, f'{tag}: {where}: label contrast at least 4.5:1 (lowest {mr:.2f})')
    ok(all(len(f['aria']) > 20 for f in figs), f'{tag}: {where}: every figure has alt text')
    return figs

with sync_playwright() as p:
    OTHER = 'gallery-check.test'
    b = p.chromium.launch(args=[f'--host-resolver-rules=MAP {OTHER} 127.0.0.1'])
    ctx2 = b.new_context()
    for dev, vp in [('iphone-se', {'width': 320, 'height': 640}), ('iphone', {'width': 390, 'height': 844}),
                    ('ipad', {'width': 820, 'height': 1180}), ('laptop', {'width': 1366, 'height': 768})]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)

            # Practice: all Ch 2 and all Ch 13 figure questions
            n2 = len(pg.evaluate(SET, 2)); pg.wait_for_timeout(150)
            check_figs(pg, tag, '#tabPractice figure.fig-svg', f'Ch 2 Practice ({n2})')
            fits = pg.evaluate("[...document.querySelectorAll('#tabPractice .q-card')].every(c=>{const s=c.querySelector('.q-submit');return !s||s.getBoundingClientRect().right<=c.getBoundingClientRect().right-1})")
            ok(fits, f'{tag}: the Check button fits inside every card')
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll (Ch 2 Practice)')
            if dev in ('iphone-se', 'laptop'): pg.locator('#qc_0').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-step1-ch2.png'))
            n13 = len(pg.evaluate(SET, 13)); pg.wait_for_timeout(150)
            check_figs(pg, tag, '#tabPractice figure.fig-svg', f'Ch 13 Practice ({n13})')
            ok(n2 == 7 and n13 == 21, f'{tag}: 7 Ch 2 and 21 Ch 13 figure questions')
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll (Ch 13 Practice)')
            # answering still works on a figure card
            pg.fill('#qi_0', '5'); pg.click('#qc_0 .q-submit'); pg.wait_for_timeout(100)
            ok(pg.inner_text('#qf_0').startswith('✅'), f'{tag}: a figure question still marks a right answer')

            # Summary cards
            pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===2));switchTab('summary');toggleConcept(0)"); pg.wait_for_timeout(250)
            cf = check_figs(pg, tag, '#cc_0 figure.fig-svg', 'Ch 2 Summary card')
            ok(len(cf) == 3, f'{tag}: Ch 2 card shows 3 figures')
            if dev in ('iphone-se', 'laptop'): pg.locator('#tabSummary figure.fig-svg').first.scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-step1-card2.png'))
            pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===13));switchTab('summary');toggleConcept(0)"); pg.wait_for_timeout(250)
            cf = check_figs(pg, tag, '#cc_0 figure.fig-svg', 'Ch 13 Summary card')
            ok(len(cf) == 2, f'{tag}: Ch 13 card shows 2 figures')

            # Show diagrams setting: off hides HELPFUL only
            pg.evaluate('openMe()'); pg.wait_for_timeout(150); pg.click('#diagramChips button:has-text("Off")'); pg.wait_for_timeout(150)
            ok(pg.evaluate("document.body.classList.contains('no-helpful')&&localStorage.getItem('y9showDiagrams')==='0'"), f'{tag}: “Off” in the Me panel saves the setting')
            pg.evaluate(SET, 2); pg.wait_for_timeout(150)
            vis = pg.evaluate("[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const f=c.querySelector('figure');return [c.querySelector('.q-text').textContent.slice(0,20),f?getComputedStyle(f).display:'-',f?f.dataset.need||'R':'-']})")
            ok(all((v[1] == 'none') == (v[2] == 'H') for v in vis) and any(v[2] == 'R' and v[1] != 'none' for v in vis),
               f'{tag}: with diagrams off, HELPFUL figures are hidden and the REQUIRED one (2-172168c) still shows')
            pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===2));switchTab('summary');toggleConcept(0)"); pg.wait_for_timeout(200)
            ok(pg.evaluate("[...document.querySelectorAll('#tabSummary figure.fig-svg')].map(f=>getComputedStyle(f).display==='none').join()") == 'false,true,true',
               f'{tag}: with diagrams off, the Ch 2 card keeps its REQUIRED figure and hides the 2 worked ones')
            pg.reload(); pg.wait_for_timeout(300)
            ok(pg.evaluate("document.body.classList.contains('no-helpful')"), f'{tag}: the setting survives a reload')
            pg.evaluate('openMe()'); pg.wait_for_timeout(100); pg.click('#diagramChips button:has-text("Show diagrams: on")'); pg.wait_for_timeout(100)
            ok(not pg.evaluate("document.body.classList.contains('no-helpful')"), f'{tag}: “Show diagrams: on” brings them back')

            # Gallery (diagrams off: the gallery still shows everything)
            pg.evaluate("localStorage.setItem('y9showDiagrams','0')"); pg.goto(base + '?gallery'); pg.wait_for_timeout(700)
            n = pg.evaluate("document.querySelectorAll('.gal-item').length")
            hidden = pg.evaluate("[...document.querySelectorAll('.gal-item figure')].filter(f=>getComputedStyle(f).display==='none').length")
            NF = pg.evaluate("CHAPTERS.reduce((s,c)=>s+c.questionPool.filter(q=>q.fig).length+c.concepts.reduce((t,k)=>t+(k.figs?k.figs.length:0),0),0)")
            NQ = pg.evaluate("CHAPTERS.reduce((s,c)=>s+c.questionPool.filter(q=>q.fig).length,0)")
            ok(n == NF and n >= 36 and hidden == 0, f'{tag}: ?gallery shows all {NF} figures, even with diagrams off ({n}, hidden {hidden})')
            ok(pg.inner_text('#navTitle') == 'Diagram gallery', f'{tag}: gallery title in the nav')
            local = pg.evaluate("location.hostname") in ('localhost', '127.0.0.1')
            na = pg.evaluate("[...document.querySelectorAll('.gal-item .me-sub')].filter(e=>e.textContent.startsWith('Answer: ')).length")
            ok(na == NQ if local else na == 0, f'{tag}: gallery on {pg.evaluate("location.hostname")} shows {"every answer" if local else "no answers"} ({na})')
            if local:  # the same page under another host name must show no answers
                pg2 = ctx2.new_page(); pg2.goto(base.replace('localhost', OTHER).replace('127.0.0.1', OTHER) + '?gallery'); pg2.wait_for_timeout(700)
                n2 = pg2.evaluate("document.querySelectorAll('.gal-item').length")
                na2 = pg2.evaluate("[...document.querySelectorAll('.gal-item .me-sub')].filter(e=>e.textContent.startsWith('Answer: ')).length")
                ok(n2 == NF and na2 == 0, f'{tag}: gallery on host {OTHER}: {NF} figures, no answers ({n2}, {na2})')
                pg2.close()
            check_figs(pg, tag, '.gallery figure.fig-svg', 'gallery')
            pg.screenshot(path=os.path.join(shots, f'gallery-{dev}-{scheme}.png'), full_page=True)
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll (gallery)')
            ok(not errs, f'{tag}: no console errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
