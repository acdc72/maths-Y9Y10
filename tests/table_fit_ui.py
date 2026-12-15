"""Every table figure fits its figure box on a 320 px phone (PR #39 review, Phase 3b-3 fix round).

For every course (Year 9, s4, s2, s3), the OC bank (Phase 4b-1, as the test-only course fxoc) and every fixture course
(tests/fixtures: fx, fxf, fxg, fxh, fxi, fxj, fxm), every
question whose figure is drawn as an HTML table (a frequency table, a timetable, a stem-and-leaf plot, a two-way table…)
is shown in a Practice card at 320 × 640 px, light and dark, with "Show diagrams" on. Its <figure> element must not
scroll sideways (scrollWidth ≤ clientWidth: a table wider than its box would need a sideways swipe inside the card),
with at least 4 px to spare: with the figure box made 4 px narrower, it still does not scroll sideways (scrollWidth ≤
clientWidth there). A table whose head words wrap (Number of / students) fills its box and passes, as long as it could
still fit 4 px narrower; the run reports both widths.
Wide fonts (chore/table-fit-fonts): the app's text is in system fonts, so a phone may draw it wider than this PC. Every
check runs twice: in the page's own font, and with every table's text in "DejaVu Sans", "Liberation Sans", Arial,
sans-serif (DejaVu Sans from the system or from tests/output/fonts/, as in figure_labels_ui.py; stem-and-leaf leaves
too, which is wider than their monospace font). The run checks that the font loaded and made the tables wider.
The fixture courses are added to COURSES by this test only, as the figure suites do; index.html never refers to them.
A course this page does not have (main before it, with --live) is skipped with a note.
Usage: python table_fit_ui.py [url]"""
import os, sys, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FIXTURES = [('fx', 'fx-course.js'), ('fxf', 'fx-figures-2b.js'), ('fxg', 'fx-figures-2b2.js'), ('fxh', 'fx-figures-2b3.js'),
            ('fxi', 'fx-figures-2b4.js'), ('fxj', 'fx-figures-2b5.js'), ('fxm', 'fx-marking.js')]
COURSES = ['y9', 's4', 's2', 's3', 'fxoc'] + [c for c, _ in FIXTURES]
# Phase 4b-1: the OC bank (content/oc.js) is not a course; its figures are checked through a TEST-ONLY course 'fxoc' that
# this test makes from the loaded bank (the same route as the fixture courses; index.html never shows the bank outside the
# OC mock test). False on a page without the bank (main before Phase 4b-1).
FXOC = """()=>typeof loadOcBank!=='function'?false:loadOcBank().then(()=>{COURSES.some(c=>c.id==='fxoc')||COURSES.push({id:'fxoc',title:'Fixture OC bank',
  navTitle:'Fixture',short:'Fixture',ready:true,loaded:true,file:'',version:'test',unitWord:'units',keypad:false,pick:{OC:50},levelNames:{OC:'OC-style'},
  units:[{id:1,num:'OC bank',title:'OC bank (test only)',strand:'Number and algebra',concepts:[],questionPool:OC_BANK.questions.map(q=>Object.assign({},q,{ch:1}))}]});return true;})"""
SPARE = 4  # px a table must leave free in its figure box
WIDE_STACK = '"DejaVu Sans", "Liberation Sans", Arial, sans-serif'
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'fonts')
FILES = [n for n in ('DejaVuSans.ttf', 'DejaVuSans-Bold.ttf') if os.path.exists(os.path.join(FONT_DIR, n))]
WIDE_CSS = ("@font-face{font-family:'DejaVu Sans';src:local('DejaVu Sans'),url(/__test-fonts/DejaVuSans.ttf);font-weight:400}"
            "@font-face{font-family:'DejaVu Sans';src:local('DejaVu Sans Bold'),url(/__test-fonts/DejaVuSans-Bold.ttf);font-weight:700}"
            f".fig-table,.fig-table *{{font-family:{WIDE_STACK} !important}}")
# the width of a probe text in a table cell, in the page's font or another family
PROBE = r"""((fam)=>{const f=document.createElement('figure'),t=document.createElement('table'),d=document.createElement('td');f.className='fig';
  t.className='fig-table';d.textContent='Station 08:45 12:30 Apples HHH';d.style.whiteSpace='nowrap';if(fam)d.style.setProperty('font-family',fam,'important');
  t.appendChild(d);f.appendChild(t);document.body.appendChild(f);const w=d.getBoundingClientRect().width;f.remove();return w;})"""
# every question of the open course whose figure is a table, shown as Practice cards; then each figure box measured
SHOW = """()=>{const qs=CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&/<table/.test(renderFig(q.fig)));if(!qs.length)return 0;
  openChapter(CHAPTERS[0]);switchTab('practice');currentQuestions=qs;buildQuestions();return qs.length}"""
MEASURE = """()=>currentQuestions.map((q,i)=>{const f=document.querySelector('#qc_'+i+' figure');const t=f&&f.querySelector('table');
  return {id:q.id,q:q.q.slice(0,60),shown:!!(f&&t&&f.getBoundingClientRect().width>0),sw:f?f.scrollWidth:0,cw:f?f.clientWidth:0,tw:t?t.getBoundingClientRect().width:0,
  narrow:f?(()=>{const w=f.clientWidth;f.style.width=(w-SPARE)+'px';const r=[f.scrollWidth,f.clientWidth,t?t.getBoundingClientRect().width:0];f.style.width='';return r})():[0,0,0]}})""".replace('SPARE', str(SPARE))

def load_wide(pg):
    """Draw every table in the wide font stack; returns the font used."""
    w0 = pg.evaluate(PROBE, None)
    pg.add_style_tag(content=WIDE_CSS)
    pg.evaluate("""Promise.all(['16px','bold 16px'].map(w=>document.fonts.load(w+' "DejaVu Sans"').catch(()=>null))).then(()=>document.fonts.ready).then(()=>1)""")
    pg.wait_for_timeout(200)
    w1, wd, wl, wa = (pg.evaluate(PROBE, f) for f in (None, '"DejaVu Sans"', '"Liberation Sans"', 'Arial'))
    dv = abs(wd - wa) > 0.5 and pg.evaluate("""document.fonts.check('16px "DejaVu Sans"')""")
    used = 'DejaVu Sans' if dv and abs(w1 - wd) < 0.01 else 'Liberation Sans' if abs(wl - wa) > 0.5 and abs(w1 - wl) < 0.01 else 'Arial' if abs(w1 - wa) < 0.01 else 'another font'
    ok(w1 > w0 * 1.05 and (used == 'DejaVu Sans' or not FILES),
       f'wide-font run: tables drawn in {used} (font files {"in tests/output/fonts" if FILES else "not found, system fonts only"}); the probe text is {w1:.1f} px wide, {100 * (w1 / w0 - 1):.0f}% wider than in the page\'s own font ({w0:.1f})')
    return used

with sync_playwright() as p:
    b = p.chromium.launch(); seen = {}
    for wide, scheme in [(False, 'light'), (False, 'dark'), (True, 'light'), (True, 'dark')]:
        ctx = b.new_context(viewport={'width': 320, 'height': 640}, color_scheme=scheme, timezone_id='Australia/Sydney'); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/__test-fonts/*', lambda r: r.fulfill(path=os.path.join(FONT_DIR, r.request.url.split('/')[-1]), content_type='font/ttf') if r.request.url.split('/')[-1] in FILES else r.abort())
        pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
        if wide: scheme = f'{scheme} [{load_wide(pg)}]'
        else: scheme = f'{scheme} [page font]'
        for cid, file_ in FIXTURES:
            pg.evaluate(f"COURSES.some(c=>c.id==='{cid}')||COURSES.push({{id:'{cid}',title:'Fixture {cid}',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/{file_}',version:'test',unitWord:'units'}})")
        pg.evaluate("typeof setShowDiagrams==='function'&&setShowDiagrams(true)")
        pg.evaluate(FXOC)
        for cid in COURSES:
            if not pg.evaluate(f"!!COURSES.find(c=>c.id==='{cid}')"):
                ok(True, f'{scheme}: {cid}: this page has no such course (main before it): nothing to check'); continue
            pg.evaluate(f"(()=>{{const c=COURSES.find(c=>c.id==='{cid}');c.ready=true;if(ACTIVE.id!=='{cid}')switchCourse('{cid}')}})()")
            pg.wait_for_function(f"ACTIVE.id==='{cid}'", timeout=10000); pg.wait_for_timeout(150)
            n = pg.evaluate(SHOW)
            if not n:
                ok(True, f'{scheme}: {cid}: no table figures'); seen[cid] = 0; continue
            pg.wait_for_timeout(150); m = pg.evaluate(MEASURE); seen[cid] = n
            bad = [f"{x['id']} ({x['q']}…): table {x['tw']:.1f} px in a {x['cw']} px box, {x['narrow'][2]:.1f} px (scrolls to {x['narrow'][0]}) in a {x['narrow'][1]} px box" for x in m if not (x['shown'] and x['sw'] <= x['cw'] and x['narrow'][0] <= x['narrow'][1])]
            ok(not bad, f'{scheme}: {cid}: all {n} table figures fit their figure box at 320 px with {SPARE} px to spare (widest table {max(x["tw"] for x in m):.1f} px in a {min(x["cw"] for x in m)} px box; {max(x["narrow"][2] for x in m):.1f} px in a box {SPARE} px narrower)'
               + (' — ' + '; '.join(bad) if bad else ''))
        ok(not errs, f'{scheme}: no page errors' + (f' ({errs[:2]})' if errs else ''))
        ctx.close()
    b.close()
print('tables per course: ' + ', '.join(f'{k} {v}' for k, v in seen.items()))
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
