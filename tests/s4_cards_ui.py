"""Browser checks for the improved Stage 4 Summary cards (PR "s4-summary-cards") on 320, 390, 820 and 1366 px, light and dark, with the s4 course chosen: all 75 cards of
the 18 units open; no card and no page wider than the screen, no number split over two lines, every figure, label, step box and video link inside its card. With
"Show diagrams" off no SVG figure with need "H" and no caption is visible, the 12 figures with need "R" are (and one known need "H" table, below), and the step boxes and video links still are. A video link is
at least 44 px high. A page from before this PR (no figFtree) passes with "nothing to check".
Usage: python s4_cards_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

# a number, a dollar amount or a surd split over two lines (the text of the open Summary cards, found with a Range per match)
SPLIT = """()=>{const out=[];const re=/√\\s*\\d+|\\$?\\d[\\d.,]*\\d%?|\\d/g;
  for(const root of document.querySelectorAll('#tabSummary .concept-body, #tabSummary .concept-header')){
    if(!root.offsetParent)continue;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
    while(n=w.nextNode()){let m;re.lastIndex=0;while(m=re.exec(n.nodeValue)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);
      const tops=new Set([...r.getClientRects()].map(x=>Math.round(x.top)));if(tops.size>1)out.push(m[0]);}}}
  return out;}"""
WIDE = """()=>[...document.querySelectorAll('#tabSummary .concept-card')].filter(c=>c.offsetParent&&(c.scrollWidth>c.clientWidth+1||c.getBoundingClientRect().right>window.innerWidth+1)).length"""
STATE = """()=>{const bad=[],out={cards:document.querySelectorAll('#tabSummary .concept-card').length,figs:0,steps:0,vids:0,vidMin:1e9,figVis:0,hiddenNotR:0,visNotR:0,capVis:0,stepVis:0,vidVis:0};
  document.querySelectorAll('#tabSummary .concept-card').forEach(c=>{const cb=c.getBoundingClientRect(),inside=(e,w)=>{const r=e.getBoundingClientRect();if(r.width===0&&r.height===0)return;if(r.left<cb.left-1||r.right>cb.right+1)bad.push(w+' '+Math.round(r.left)+'-'+Math.round(r.right)+' in '+Math.round(cb.left)+'-'+Math.round(cb.right));};
    const body=c.querySelector('.concept-body');if(!body)return;
    body.querySelectorAll('figure').forEach(f=>{out.figs++;if(f.offsetParent){out.figVis++;if(f.dataset.need==='H')out.visNotR++;inside(f,'figure');f.querySelectorAll('svg text,svg circle,svg line,svg path,svg polygon').forEach(e=>inside(e,'figure mark'));}});
    body.querySelectorAll('.figcap').forEach(f=>{if(f.offsetParent){out.capVis++;inside(f,'caption');}});
    body.querySelectorAll('.stepbox').forEach(f=>{out.steps++;if(f.offsetParent){out.stepVis++;inside(f,'step box');f.querySelectorAll('li,.sm').forEach(e=>inside(e,'step line'));}});
    body.querySelectorAll('a.vid').forEach(f=>{out.vids++;if(f.offsetParent){out.vidVis++;out.vidMin=Math.min(out.vidMin,f.getBoundingClientRect().height);inside(f,'video link');}});});
  out.bad=bad.slice(0,4);out.scroll=document.documentElement.scrollWidth>window.innerWidth;return out;}"""
# the cards with a figure still visible with "Show diagrams" off: the 12 need "R" figures, and one more, KNOWN: the app draws a table without data-need, so a
# table is never hidden (the same for the Year 9 grouped-data table on main). "Tables of values" has a need "H" table: it stays; its graph and caption hide.
NEED_R = ['Composite shapes', 'Composite shapes', 'Parallel lines: corresponding and alternate angles', 'Dot plots and stem-and-leaf plots', 'Column graphs', 'Sector graphs',
          'Sectors and semicircles', 'Volume of a prism', 'Distance–time graphs', 'Mean from a frequency table', 'Rules from patterns', 'Listing outcomes']
KNOWN_TABLE = ['Tables of values']
SHOWN = """()=>[...document.querySelectorAll('#tabSummary .concept-card')].flatMap(c=>[...c.querySelectorAll('.concept-body figure')].filter(f=>f.offsetParent).map(f=>c.querySelector('.concept-title').textContent+(f.querySelector('svg')?'':'|table')))"""
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]

with sync_playwright() as p:
    b = p.chromium.launch()
    has = None
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'; shot = dev == 'phone320'
            ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
            if has is None:
                has = pg.evaluate("typeof figFtree==='function'")
                if not has:  # --live before the merge, or a page from before this PR
                    ok(True, 'this page has no factor-tree figure yet (main before s4-summary-cards): nothing to check'); ctx.close(); break
            pg.click('#coursePick [data-course="s4"]'); pg.wait_for_function("ACTIVE.id==='s4'", timeout=8000); pg.wait_for_timeout(200)
            n_ch = pg.evaluate('CHAPTERS.length')
            tot = {'cards': 0, 'steps': 0, 'vids': 0, 'figs': 0}; off = []; problems = []
            for mode in (True, False):
                pg.evaluate(f'setShowDiagrams({str(mode).lower()})')
                for u in range(n_ch):
                    pg.evaluate(f'openChapter(CHAPTERS[{u}]);switchTab("summary")'); pg.wait_for_timeout(60)
                    pg.evaluate('document.querySelectorAll("#tabSummary .concept-card").forEach((c,i)=>{if(!c.classList.contains("open"))toggleConcept(i)})'); pg.wait_for_timeout(60)
                    s = pg.evaluate(STATE); split = pg.evaluate(SPLIT); un = 'Unit %d' % (u + 1)
                    if s['bad'] or s['scroll'] or split or pg.evaluate(WIDE): problems.append(f'{un} (diagrams {"on" if mode else "off"}): {s["bad"]} {"sideways scroll" if s["scroll"] else ""} {split[:2]}')
                    if mode:
                        for k_ in tot: tot[k_] += s[k_]
                        if s['figVis'] != s['figs'] or s['stepVis'] != s['steps'] or s['vidVis'] != s['vids']: problems.append(f'{un}: something is hidden with diagrams on')
                    else:
                        off += pg.evaluate(SHOWN)
                        if s['visNotR'] or s['capVis']: problems.append(f'{un}: {s["visNotR"]} figures with need H and {s["capVis"]} captions are visible with diagrams off')
                        if s['stepVis'] != s['steps'] or s['vidVis'] != s['vids']: problems.append(f'{un}: a step box or video link is hidden with diagrams off')
                    if s['vids'] and s['vidMin'] < 44: problems.append(f'{un}: a video link is {s["vidMin"]} px high')
                    if shot and mode: pg.screenshot(path=os.path.join(shots, f's4cards-{dev}-{scheme}-unit{u + 1:02d}.png'), full_page=True)
            pg.evaluate('setShowDiagrams(true)')
            ok(n_ch == 18 and tot['cards'] == 75 and tot['steps'] == 26 and tot['vids'] == 18 and tot['figs'] == 45 and sorted(x.split('|')[0] for x in off) == sorted(NEED_R + KNOWN_TABLE) and all(x.endswith('|table') for x in off if x.split('|')[0] in KNOWN_TABLE) and not problems,
               f'{tag}: all {tot["cards"]} Summary cards of {n_ch} units open, diagrams on and off: no card or page wider than the screen, no split number, every figure, label, step box and video link inside its card, no hidden-type figure or caption visible with diagrams off ({len(off)} figures stay: the 12 need R ones and the known Tables of values table), step boxes and video links (at least 44 px high) still there; {tot["steps"]} step boxes, {tot["vids"]} video links, {tot["figs"]} figures{" " + str(problems[:3]) if problems else ""}')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
