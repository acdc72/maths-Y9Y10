"""Browser checks for the Stage 3 course, Phases 3b-1 to 3b-3 (docs/courses-design.md Part 4), on 320 px, iPhone, iPad and
laptop, light and dark, signed out:
  - Phase 3b-3: s3 is offered (ready: true): a saved courseCurrent of s3 opens it; the picker shows Year 9, Years 7–8,
    Years 3–4 and Years 5–6 (pressed), every chip inside the screen at 320 px (they may wrap), no sideways scroll; a right
    answer in s3 counts toward today's daily goal (the account-wide history). With --live before the merge, main's page
    still hides s3: then the hidden checks of 3b-1 and 3b-2 run instead (the picker without s3, switchCourse('s3')
    refused, Year 9 opens) and s3 is opened directly, as the tests open the fixture courses;
  - its title, 24 unit cards (16 before the merge) with no "Year" headings, each card showing its year ("Year 5",
    "Year 6" or "Years 5–6"), "0 / 24 units complete";
  - a practice set of 6 L1 + 5 L2 + 4 L3 labelled "Level 1/2/3"; every L3 card has 5 tap buttons A–E (at least 44 px
    tall) and no text box; the first tap answers and locks all five buttons; the keys A–E answer;
  - typed answers as a student types them: "4,060,012" for 4 060 012, "-3" (hyphen) for −3, ".007" for 0.007,
    "75 percent" for 75%, "30" for $30; "0.4%" is wrong for 0.4 (the s3 "%" rule); Phase 3b-3: "1740" and "17:40 hours"
    right and "5:40 pm" wrong for a 24-hour time, "8:25am" right and "08:25" wrong for a 12-hour time, "1 hour 45 minutes"
    right for 1 h 45 min, "6 hectares" right and "6 m²" "Check the unit." for 6 ha, "5 tonnes" right and "5 kg" "Check the
    unit." for 5 t, "37.5%" and "0.375" right and "37.5" wrong for 3/8;
  - no maths keypad and no "Tip: you can also type …" line (keypad: false);
  - the hint opens with its worked steps on separate lines; the Summary cards (worked example, common mistake);
  - every s3 figure (number lines, squares, fraction bars, coordinate grids, angles, rulers, rectilinear shapes, polygons,
    a grid map; 3b-3: parallelograms, triangles, solids, nets, a jug, a dial, a clock, tables, column and picture graphs,
    dot plots, line graphs, timelines) inside the screen with alt text; the gallery shows every s3 figure;
  - no sideways scroll, no page errors; switching back to Year 9 changes nothing.
Screenshots at 320 px, light and dark (tests/output, not committed): the picker, the s3 home, a practice set, a
multiple-choice card after a tap, a hint, a Summary card, a figure, and (3b-3) every figure of units 17–24.
Usage: python s3_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

STATE = """()=>({h1:document.getElementById('homeTitle')?.textContent,title:document.title,
  chips:[...document.querySelectorAll('#coursePick [data-course]')].map(b=>b.dataset.course),
  groups:[...document.querySelectorAll('#chapterGrid .unit-group')].map(g=>g.textContent),cards:document.querySelectorAll('#chapterGrid .chapter-card').length,
  years:[...document.querySelectorAll('#chapterGrid .chapter-card')].map(c=>(c.querySelector('.card-year')||{}).textContent||null),
  label:document.getElementById('progressLabel').textContent,scroll:document.documentElement.scrollWidth>window.innerWidth})"""
MC = """(i)=>{const c=document.getElementById('qc_'+i),bs=[...c.querySelectorAll('.mc-btn')];return{n:bs.length,ls:bs.map(b=>b.dataset.l).join(''),
  dis:bs.filter(b=>b.disabled).length,h:Math.min(...bs.map(b=>b.getBoundingClientRect().height)),input:!!c.querySelector('input'),cls:c.className,
  fb:(document.getElementById('qf_'+i)||{}).textContent||'',pressed:bs.filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.l).join('')}}"""
NOSCROLL = 'document.documentElement.scrollWidth<=window.innerWidth'
GROUPS = """()=>{const out=[];let cur=null;const W=window.innerWidth,cut=e=>{const r=e.getBoundingClientRect();return r.left<0||r.right>W+0.5||e.scrollWidth>e.clientWidth+1};
  for(const e of document.querySelectorAll('#chapterGrid > *')){if(e.classList.contains('unit-group')){cur={h:e.textContent,units:[],cut:cut(e)};out.push(cur);}
    else if(e.classList.contains('chapter-card')){if(!cur){cur={h:null,units:[],cut:false};out.push(cur);}cur.units.push(e.querySelector('.card-num').textContent);
      cur.cut=cur.cut||cut(e)||[...e.children].some(cut);}}return out;}"""
# The headings and the units under each, as the part field says (fix/picker-order-year-groups): part A, A/B, B in that
# order, a group with no units left out, unit-number order inside each group
def want_groups(pg, names):
    us = pg.evaluate("CHAPTERS.map(u=>[u.num,u.part])")
    return [{'h': n, 'units': [u for u, p in us if p == part]} for part, n in zip(['A', 'A/B', 'B'], names) if any(p == part for _, p in us)]
def check_groups(pg, tag, cid, names, w):
    g = pg.evaluate(GROUPS); want = want_groups(pg, names)
    got = [{'h': x['h'], 'units': x['units']} for x in g]
    nums = [[int(u.split()[1]) for u in x['units']] for x in g]
    ok(got == want and all(x['units'] for x in g) and all(n == sorted(n) for n in nums) and all(u.startswith('Unit ') for x in g for u in x['units']),
       f'{tag}: {cid} home page grouped by year: ' + '; '.join(f'"{x["h"]}" units {", ".join(str(n) for n in ns)}' for x, ns in zip(g, nums))
       + ' (from the part field, in this order, unit-number order inside each, "Unit N" labels kept, no empty heading)')
    ok(not pg.evaluate("!!document.querySelector('#chapterGrid .card-year')") and not any(x['cut'] for x in g) and pg.evaluate(NOSCROLL),
       f'{tag}: {cid}: no per-card year line (the heading replaces it); every heading and card inside the screen and not cut off at {w} px, no sideways scroll')
    return g
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]

with sync_playwright() as p:
    b = p.chromium.launch(); has = None
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme, timezone_id='Australia/Sydney'); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
            pg.goto(url); pg.evaluate("localStorage.clear();localStorage.setItem('courseCurrent','s3')"); pg.reload(); pg.wait_for_timeout(500)
            if has is None:
                has = pg.evaluate("typeof COURSES!=='undefined'&&!!COURSES.find(c=>c.id==='s3')")
                if not has:  # --live tests main before Phase 3b-1
                    ok(True, 'this page has no s3 course yet (main before Phase 3b-1): nothing to check'); ctx.close(); break
            visible = pg.evaluate("COURSES.find(c=>c.id==='s3').ready")
            if visible:
                # ---- visible (Phase 3b-3): the saved course opens; four chips, all on screen
                pg.wait_for_function("ACTIVE.id==='s3'", timeout=8000); pg.wait_for_timeout(200)
                s = pg.evaluate(STATE)
                chip = pg.evaluate("""[...document.querySelectorAll('#coursePick [data-course]')].map(b=>{const r=b.getBoundingClientRect();return{t:b.textContent,on:b.getAttribute('aria-pressed'),l:r.left,r:r.right,w:b.scrollWidth<=b.clientWidth+1}})""")
                # fix/picker-order-year-groups: youngest first
                y10r = pg.evaluate("!!(COURSES.find(c=>c.id==='y10')||{}).ready")   # y10-shell: Year 10 follows Year 9
                ok(s['chips'] == ['s2', 's3', 's4', 'y9'] + (['y10'] if y10r else []) and [c_['t'] for c_ in chip] == ['Years 3–4', 'Years 5–6', 'Years 7–8', 'Year 9'] + (['Year 10'] if y10r else []) and [c_['on'] for c_ in chip] == ['false', 'true', 'false', 'false'] + (['false'] if y10r else [])
                   and all(c_['l'] >= 0 and c_['r'] <= w and c_['w'] for c_ in chip) and not s['scroll'],
                   f'{tag}: a saved courseCurrent of s3 opens s3; the picker shows Years 3–4, Years 5–6 (pressed), Years 7–8 and Year 9 in that order, every chip on screen and not cut off, no sideways scroll')
                if dev == 'phone320': pg.locator('#homeView .home-header').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-picker.png'))
                nu = 24
            else:
                # ---- hidden (main before Phase 3b-3, with --live)
                s = pg.evaluate(STATE)
                ok(pg.evaluate("ACTIVE.id") == 'y9' and s['chips'] == ['y9', 's4', 's2'] and s['h1'] == 'Year 9 Maths Review' and not s['scroll'],
                   f'{tag}: s3 is hidden (main before Phase 3b-3): a saved courseCurrent of s3 opens Year 9, and the picker shows only Year 9, Years 7–8 and Years 3–4')
                ok(pg.evaluate("switchCourse('s3')") is False and pg.evaluate("ACTIVE.id") == 'y9', f"{tag}: switchCourse('s3') is refused and Year 9 stays open")
                pg.evaluate("COURSES.find(c=>c.id==='s3').ready=true;switchCourse('s3')"); pg.wait_for_function("ACTIVE.id==='s3'", timeout=8000); pg.wait_for_timeout(200)
                nu = 16
            s = pg.evaluate(STATE); parts = pg.evaluate("CHAPTERS.map(u=>u.year)")
            G3 = ['Year 5 topics', 'Years 5–6 topics', 'Year 6 topics']
            ok(s['h1'] == 'Years 5–6 Review' and s['title'] == 'Years 5–6 Review' and s['cards'] == nu and s['groups'] == G3 and s['label'] == f'0 / {nu} units complete' and not s['scroll'],
               f'{tag}: s3 open: its title, {nu} unit cards under "Year 5 topics", "Years 5–6 topics" and "Year 6 topics", "0 / {nu} units complete"')
            ok(parts == (['Year 5', 'Year 6'] * 4 + ['Year 6', 'Year 5', 'Year 6', 'Year 5', 'Year 6'] + ['Years 5–6'] * 3 + ['Year 5', 'Year 6'] + ['Years 5–6'] * 6)[:nu]
               and pg.evaluate("CHAPTERS.every(u=>({'Year 5':'A','Years 5–6':'A/B','Year 6':'B'})[u.year]===u.part)"),
               f'{tag}: the {nu} units keep their years and parts (Year 5 = A, Years 5–6 = A/B, Year 6 = B)')
            check_groups(pg, tag, 's3', G3, w)
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-home.png'), full_page=True)
            # ---- practice
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            lv = pg.evaluate("currentQuestions.map(q=>q.s).join()"); txt = pg.inner_text('#tabPractice')
            ok(lv == ','.join(['L1'] * 6 + ['L2'] * 5 + ['L3'] * 4) and 'Q1 · Level 1' in txt and 'Level 3' in txt and 'Section' not in txt and pg.evaluate(NOSCROLL),
               f'{tag}: the practice set is 6 L1 + 5 L2 + 4 L3, labelled "Level 1/2/3", no sideways scroll')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-practice.png'))
            cards = [pg.evaluate(MC, i) for i in range(11, 15)]
            ok(all(c_['n'] == 5 and c_['ls'] == 'ABCDE' and c_['dis'] == 0 and c_['h'] >= 44 and not c_['input'] for c_ in cards),
               f'{tag}: every L3 card has 5 tap buttons A–E, at least 44 px tall ({min(c_["h"] for c_ in cards):.0f}), no text box')
            keys = pg.evaluate("currentQuestions.slice(11).map(q=>q.a)")
            h0 = pg.evaluate("history[sydneyDate()]||0")
            pg.click(f'#mc_11_{keys[0]}'); pg.wait_for_timeout(80); c_ = pg.evaluate(MC, 11)
            ok('correct' in c_['cls'] and c_['dis'] == 5 and c_['pressed'] == keys[0] and 'Correct' in c_['fb'], f'{tag}: a right tap ({keys[0]}) is marked right and locks all five buttons')
            dg = pg.evaluate("""(()=>({h:history[sydneyDate()]||0,ls:JSON.parse(localStorage.getItem('y9history')||'{}')[sydneyDate()]||0}))()""")
            ok(dg['h'] == h0 + 1 and dg['ls'] == h0 + 1, f'{tag}: the right answer in s3 counts toward today\'s daily goal ({h0} → {dg["h"]}, saved in the account-wide history)')
            if dev == 'phone320': pg.locator('#qc_11').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-mc-right.png'))
            wl = next(L_ for L_ in 'ABCDE' if L_ != keys[1])
            pg.click(f'#mc_12_{wl}'); pg.wait_for_timeout(80); c1 = pg.evaluate(MC, 12)
            pg.click(f'#mc_12_{keys[1]}', force=True); pg.wait_for_timeout(80); c2 = pg.evaluate(MC, 12)
            ok('wrong' in c1['cls'] and c1['dis'] == 5 and c1['pressed'] == wl and c2['cls'] == c1['cls'] and c2['pressed'] == wl,
               f'{tag}: a wrong tap ({wl}) is marked wrong and locks all five buttons; a second tap changes nothing')
            pg.focus('#mc_13_A'); pg.keyboard.press(keys[2].lower()); pg.wait_for_timeout(80); c_ = pg.evaluate(MC, 13)
            ok('correct' in c_['cls'] and c_['dis'] == 5 and c_['pressed'] == keys[2], f'{tag}: pressing the key "{keys[2].lower()}" answers the card (right, all buttons locked)')
            # typed answers as a student types them, and the "%" rule
            TQ = """(()=>{const t=CHAPTERS.flatMap(u=>u.questionPool).filter(q=>!q.mc),f=re=>t.find(q=>re.test(q.a));
              const qs=[f(/^4\\u202f060\\u202f012$/),f(/^−3$/),f(/^0\\.007$/),f(/^75%$/),f(/^\\$30$/),f(/^0\\.4$/)];currentQuestions=qs;buildQuestions();return qs.map(q=>q.a)})()"""
            tq = pg.evaluate(TQ); pg.wait_for_timeout(120)
            forms = [('4,060,012', True), ('-3', True), ('.007', True), ('75 percent', True), ('30', True), ('0.4%', False)]
            got = []
            for i_, (f_, want) in enumerate(forms):
                pg.fill(f'#qi_{i_}', f_); pg.press(f'#qi_{i_}', 'Enter'); pg.wait_for_timeout(60)
                got.append(('correct' in pg.evaluate(f"document.getElementById('qc_{i_}').className")) == want)
            ok(all(got), f'{tag}: typed forms: "4,060,012", "-3", ".007", "75 percent" and "30" are right for {", ".join(tq[:5])}; "0.4%" is wrong for {tq[5]}')
            KP = "(()=>{const t=document.getElementById('tabPractice');return{bar:t.querySelectorAll('.sym-bar,.sym-btn').length,tipText:/you can also type/.test(t.textContent),inputs:t.querySelectorAll('.q-input').length}})()"
            kp = pg.evaluate(KP)
            ok(kp['bar'] == 0 and not kp['tipText'] and kp['inputs'] == 6, f'{tag}: no maths keypad and no "Tip: you can also type …" line; the answer boxes work')
            if dev == 'phone320': pg.locator('#qc_1').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-typed.png'))
            if nu == 24:
                # Phase 3b-3: times, durations, measures and probabilities as a student types them (docs/marking-3b3.md)
                TQ3 = r"""(()=>{const t=CHAPTERS.flatMap(u=>u.questionPool).filter(q=>!q.mc),f=(re,c)=>t.find(q=>re.test(q.a)&&(c==null||q.clock===c)&&(!q.a.includes('/')||(q.alts||[]).includes('37.5%')));
                  const qs=[f(/^17:40$/,24),f(/^17:40$/,24),f(/^17:40$/,24),f(/^8:25 am$/,12),f(/^8:25 am$/,12),f(/^1 h 45 min$/),f(/^6 ha$/),f(/^6 ha$/),f(/^5 t$/),f(/^5 t$/),f(/^3\/8$/),f(/^3\/8$/),f(/^3\/8$/)];
                  currentQuestions=qs;buildQuestions();return qs.map(q=>q&&q.a)})()"""
                tq = pg.evaluate(TQ3); pg.wait_for_timeout(120)
                f3 = [('1740', 'right'), ('17:40 hours', 'right'), ('5:40 pm', 'wrong'), ('8:25am', 'right'), ('08:25', 'wrong'), ('1 hour 45 minutes', 'right'),
                      ('6 hectares', 'right'), ('6 m²', 'unit'), ('5 tonnes', 'right'), ('5 kg', 'unit'), ('37.5%', 'right'), ('0.375', 'right'), ('37.5', 'wrong')]
                got = []
                for i_, (f_, want) in enumerate(f3):
                    pg.fill(f'#qi_{i_}', f_); pg.press(f'#qi_{i_}', 'Enter'); pg.wait_for_timeout(60)
                    cls = pg.evaluate(f"document.getElementById('qc_{i_}').className"); fb = pg.evaluate(f"(document.getElementById('qf_{i_}')||{{}}).textContent||''")
                    got.append(('correct' in cls) if want == 'right' else ('correct' not in cls and ('Check the unit' in fb) == (want == 'unit')))
                ok(all(tq) and all(got), f'{tag}: Phase 3b-3 typed forms: ' + ', '.join(f'"{f_}" {wt}' for f_, wt in f3) + f' ({", ".join(str(z) for z in dict.fromkeys(tq))})'
                   + ('' if all(got) else f' — failed: {[f3[i_][0] for i_, g_ in enumerate(got) if not g_]}'))
                if dev == 'phone320': pg.locator('#qc_7').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-unit.png'))
            # hint
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(150)
            pg.click('#hb_11'); pg.wait_for_timeout(100)
            hv = pg.evaluate("(()=>{const h=document.getElementById('qh_11');return{vis:h.getBoundingClientRect().height>0,br:h.querySelectorAll('br').length,t:h.textContent}})()")
            k11 = pg.evaluate('currentQuestions[11].a')
            ok(hv['vis'] and hv['br'] >= 1 and f'So the answer is {k11}:' in hv['t'], f'{tag}: the hint opens with its steps on separate lines and names the right option')
            if dev == 'phone320': pg.locator('#qc_11').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-hint.png'))
            # Summary
            pg.evaluate("switchTab('summary')"); pg.wait_for_timeout(150)
            nc = pg.evaluate("document.querySelectorAll('#tabSummary .concept-card').length"); pg.evaluate('toggleConcept(0)'); pg.wait_for_timeout(150)
            ok(3 <= nc <= 4 and pg.locator('#cc_0 .worked').is_visible() and pg.locator('#cc_0 .tip').is_visible() and pg.evaluate(NOSCROLL),
               f'{tag}: the Summary tab shows {nc} cards; an open card shows a worked example and a common mistake')
            if dev == 'phone320': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-summary.png'))
            # every figure and the gallery
            nf = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).length")
            pg.evaluate("openChapter(CHBYID.get(3));switchTab('practice');currentQuestions=CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig);buildQuestions()"); pg.wait_for_timeout(200)
            # an SVG figure has its alt text in aria-label; a table figure (3b-3: timetables) is read as a table, named by its caption
            fc = pg.evaluate("""[...document.querySelectorAll('#tabPractice .q-card')].map(c=>{const s=c.querySelector('figure svg')||c.querySelector('figure table');const r=s&&s.getBoundingClientRect();
              return s?{w:r.width,l:r.left,r:r.right,alt:s.tagName==='TABLE'?!!(s.querySelector('caption')||{}).textContent:!!s.getAttribute('aria-label')}:null})""")
            ok(nf >= 3 and len(fc) == nf and all(f_ and f_['w'] > 100 and f_['l'] >= -0.5 and f_['r'] <= w + 0.5 and f_['alt'] for f_ in fc) and pg.evaluate(NOSCROLL),
               f'{tag}: all {nf} s3 figures are drawn inside the screen with alt text')
            if dev == 'phone320': pg.locator('#qc_0').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-figure.png'))
            if dev == 'phone320' and nu == 24:   # Phase 3b-3: every figure of units 17-24, one screenshot each
                ids = pg.evaluate("currentQuestions.map((q,i)=>[i,q.id,CHAPTERS.find(u=>u.questionPool.includes(q)).id])")
                for i_, qid_, un in ids:
                    if un >= 17: pg.locator(f'#qc_{i_} figure').screenshot(path=os.path.join(shots, f'{dev}-{scheme}-s3-u{un}-{qid_}.png'))
            pg.evaluate('renderGallery()'); pg.wait_for_timeout(200)
            g = pg.evaluate("""()=>{const it=[...document.querySelectorAll('.gal-item[id^="g_s3-"]')];return{n:it.length,drawn:it.filter(e=>e.querySelector('svg[role="img"],table.fig-table')).length,
              lvl:it.every(e=>/· Level [123] ·/.test(e.querySelector('.dispute-meta').textContent))}}""")
            ok(g['n'] == nf and g['drawn'] == nf and g['lvl'] and pg.evaluate(NOSCROLL), f'{tag}: the gallery shows every s3 figure ({g["n"]}), drawn, labelled "Level n"')
            # back to Year 9
            pg.evaluate('goHome()'); pg.wait_for_timeout(100); pg.evaluate("switchCourse('y9')"); pg.wait_for_function("ACTIVE.id==='y9'", timeout=5000); pg.wait_for_timeout(150)
            s = pg.evaluate(STATE)
            ok(s['h1'] == 'Year 9 Maths Review' and all(y_ is None for y_ in s['years']) and s['label'].endswith('chapters complete') and pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('y9mistakes')||'{}')).every(k=>!k.startsWith('s3-'))"),
               f'{tag}: back to Year 9: as before (no year lines), and no s3 ID in Year 9\'s mistakes book')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
