"""Browser checks for fix/wording-and-step0: the stem-and-leaf plot and frequency table drawn as HTML tables in Ch 19
Practice and in the Ch 19 "Data displays" Summary card, and a reworded proof card. 320 and 390 wide phones, iPad and
laptop, light and dark: the table is visible, fits inside its card, text is at least 14px with enough contrast.
Usage: python step0_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

SET = """((ids)=>{const ch=CHAPTERS.find(c=>c.id===QBYID.get(ids[0]).ch);openChapter(ch);switchTab('practice');
  currentQuestions=ids.map(i=>QBYID.get(i));buildQuestions();})"""
# For every table cell in scope: inside its card, font size, and contrast of text on its own background.
MEASURE = """((sel)=>{const lum=c=>{const k=c.startsWith('color(srgb')?255:1;const m=c.match(/[\\d.]+/g).map(x=>Number(x)*k);const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};
  return 0.2126*f(m[0])+0.7152*f(m[1])+0.0722*f(m[2]);};
  const bgOf=e=>{for(let n=e;n;n=n.parentElement){const b=getComputedStyle(n).backgroundColor;if(b&&!/rgba\\(.*, 0\\)$/.test(b)&&b!=='transparent')return b;}return 'rgb(255,255,255)'};
  return [...document.querySelectorAll(sel)].map(fig=>{const card=fig.closest('.q-card,.concept-body');const t=fig.querySelector('table');
    const cells=[...fig.querySelectorAll('th,td,caption,figcaption')];
    const fr=fig.getBoundingClientRect(),cr=card.getBoundingClientRect();
    const sizes=cells.map(c=>parseFloat(getComputedStyle(c).fontSize));
    const ratios=cells.map(c=>{const a=lum(getComputedStyle(c).color),b=lum(bgOf(c));return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)});
    return {visible:t.getBoundingClientRect().height>20&&t.getBoundingClientRect().width>40, inside:fr.left>=cr.left-0.5&&fr.right<=cr.right+0.5&&t.scrollWidth<=fig.clientWidth+1,
      minFont:Math.min(...sizes), minRatio:Math.min(...ratios), rows:t.querySelectorAll('tbody tr').length,
      text:t.innerText.replace(/\\s+/g,' ').trim()};});})"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp in [('iphone-se', {'width': 320, 'height': 640}), ('iphone', {'width': 390, 'height': 844}),
                    ('ipad', {'width': 820, 'height': 1180}), ('laptop', {'width': 1366, 'height': 768})]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)

            # Practice: both step-0 questions plus one without a figure
            pg.evaluate(SET, ['19-0kbir1d', '19-1g6lstg', '19-05c119p']); pg.wait_for_timeout(150)
            figs = pg.evaluate(MEASURE, '#tabPractice figure.fig')
            ok(len(figs) == 2, f'{tag}: two tables in Practice, none on the card without a fig')
            if len(figs) == 2:
                sl, ft = figs
                ok(sl['visible'] and ft['visible'], f'{tag}: both tables visible')
                ok(sl['inside'] and ft['inside'], f'{tag}: both tables fit inside their cards (no overflow)')
                ok(min(sl['minFont'], ft['minFont']) >= 12 and sl['minFont'] >= 12, f'{tag}: table text at least 12px (headers/captions), min {min(sl["minFont"], ft["minFont"]):.1f}px')
                ok(min(sl['minRatio'], ft['minRatio']) >= 4.5, f'{tag}: text contrast at least 4.5:1 (min {min(sl["minRatio"], ft["minRatio"]):.2f})')
                ok(sl['rows'] == 2 and '2 3 5' in sl['text'] and '0 4 8' in sl['text'], f'{tag}: stem-and-leaf shows stems 1 and 2 with their leaves')
                ok(ft['rows'] == 3 and 'Value' in ft['text'] and 'Frequency' in ft['text'], f'{tag}: frequency table shows 3 rows')
            leaf = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.fig-stemleaf td')).fontSize)")
            val = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.fig-freq td')).fontSize)")
            ok(leaf >= 14 and val >= 14, f'{tag}: data cells at least 14px (leaves {leaf:.1f}px, values {val:.1f}px)')
            pg.fill('#qi_0', '17.5'); pg.click('#qc_0 .q-submit'); pg.fill('#qi_1', '2'); pg.click('#qc_1 .q-submit'); pg.wait_for_timeout(150)
            ok(pg.inner_text('#qf_0').startswith('✅') and not pg.inner_text('#qf_1').startswith('✅'), f'{tag}: 17.5 right, 2 wrong')
            if dev in ('iphone-se', 'laptop'): pg.locator('#qc_0').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-step0-practice.png'))
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll (Practice)')

            # Summary: Ch 19 "Data displays" card
            pg.evaluate("switchTab('summary');toggleConcept(1)"); pg.wait_for_timeout(300)
            cf = pg.evaluate(MEASURE, '#cc_1 figure.fig:has(table)')
            ok(len(cf) == 1 and cf[0]['visible'] and cf[0]['inside'] and cf[0]['rows'] == 3, f'{tag}: Summary card shows a 3-row stem-and-leaf table inside the card')
            ok(len(cf) == 1 and cf[0]['minRatio'] >= 4.5, f'{tag}: Summary table contrast at least 4.5:1')
            ok('Stem | Leaf' not in pg.inner_text('#tabSummary') and '9 values, so the median is the 5th value.\nMedian = 32' in pg.inner_text('#tabSummary'), f'{tag}: plain-text plot gone, median line kept')
            if dev in ('iphone-se', 'laptop'): pg.locator('#cc_1 figure.fig:has(table)').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-step0-card.png'))
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll (Summary)')

            # A reworded proof card
            pg.evaluate(SET, ['7-1nvn0aq']); pg.wait_for_timeout(150)
            ok(pg.inner_text('#qc_0 .q-text').startswith('The diagonals of rhombus ABCD meet at M.'), f'{tag}: reworded proof card shows the new text')
            ok(not errs, f'{tag}: no console errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
