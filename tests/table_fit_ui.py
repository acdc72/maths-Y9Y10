"""Every table figure fits its figure box on a 320 px phone (PR #39 review, Phase 3b-3 fix round).

For every course (Year 9, s4, s2, s3) and every fixture course (tests/fixtures: fx, fxf, fxg, fxh, fxi, fxj, fxm), every
question whose figure is drawn as an HTML table (a frequency table, a timetable, a stem-and-leaf plot, a two-way table…)
is shown in a Practice card at 320 × 640 px, light and dark, with "Show diagrams" on. Its <figure> element must not
scroll sideways: scrollWidth ≤ clientWidth (a table wider than its box would need a sideways swipe inside the card).
The fixture courses are added to COURSES by this test only, as the figure suites do; index.html never refers to them.
A course this page does not have (main before it, with --live) is skipped with a note.
Usage: python table_fit_ui.py [url]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

FIXTURES = [('fx', 'fx-course.js'), ('fxf', 'fx-figures-2b.js'), ('fxg', 'fx-figures-2b2.js'), ('fxh', 'fx-figures-2b3.js'),
            ('fxi', 'fx-figures-2b4.js'), ('fxj', 'fx-figures-2b5.js'), ('fxm', 'fx-marking.js')]
COURSES = ['y9', 's4', 's2', 's3'] + [c for c, _ in FIXTURES]
# every question of the open course whose figure is a table, shown as Practice cards; then each figure box measured
SHOW = """()=>{const qs=CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&/<table/.test(renderFig(q.fig)));if(!qs.length)return 0;
  openChapter(CHAPTERS[0]);switchTab('practice');currentQuestions=qs;buildQuestions();return qs.length}"""
MEASURE = """()=>currentQuestions.map((q,i)=>{const f=document.querySelector('#qc_'+i+' figure');const t=f&&f.querySelector('table');
  return {id:q.id,q:q.q.slice(0,60),shown:!!(f&&t&&f.getBoundingClientRect().width>0),sw:f?f.scrollWidth:0,cw:f?f.clientWidth:0,tw:t?Math.round(t.getBoundingClientRect().width):0}})"""

with sync_playwright() as p:
    b = p.chromium.launch(); seen = {}
    for scheme in ['light', 'dark']:
        ctx = b.new_context(viewport={'width': 320, 'height': 640}, color_scheme=scheme, timezone_id='Australia/Sydney'); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
        for cid, file_ in FIXTURES:
            pg.evaluate(f"COURSES.some(c=>c.id==='{cid}')||COURSES.push({{id:'{cid}',title:'Fixture {cid}',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/{file_}',version:'test',unitWord:'units'}})")
        pg.evaluate("typeof setShowDiagrams==='function'&&setShowDiagrams(true)")
        for cid in COURSES:
            if not pg.evaluate(f"!!COURSES.find(c=>c.id==='{cid}')"):
                ok(True, f'{scheme}: {cid}: this page has no such course (main before it): nothing to check'); continue
            pg.evaluate(f"(()=>{{const c=COURSES.find(c=>c.id==='{cid}');c.ready=true;if(ACTIVE.id!=='{cid}')switchCourse('{cid}')}})()")
            pg.wait_for_function(f"ACTIVE.id==='{cid}'", timeout=10000); pg.wait_for_timeout(150)
            n = pg.evaluate(SHOW)
            if not n:
                ok(True, f'{scheme}: {cid}: no table figures'); seen[cid] = 0; continue
            pg.wait_for_timeout(150); m = pg.evaluate(MEASURE); seen[cid] = n
            bad = [f"{x['id']} ({x['q']}…): table {x['tw']} px, box {x['cw']} px" for x in m if not (x['shown'] and x['sw'] <= x['cw'])]
            ok(not bad, f'{scheme}: {cid}: all {n} table figures fit their figure box at 320 px (widest table {max(x["tw"] for x in m)} px, box {min(x["cw"] for x in m)} px)'
               + (' — ' + '; '.join(bad) if bad else ''))
        ok(not errs, f'{scheme}: no page errors' + (f' ({errs[:2]})' if errs else ''))
        ctx.close()
    b.close()
print('tables per course: ' + ', '.join(f'{k} {v}' for k, v in seen.items()))
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
