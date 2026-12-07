"""Label check for EVERY SVG figure in the app (step 1 right triangles, step 2 shapes, all card figures).
Part 1 opens index.html?gallery, which draws every question and Summary card figure, and for each figure measures the
ink box of every text label (the glyphs, from the browser's font metrics, not the font's line box). It fails when:
  1. two labels come closer than 2 units (each label has a 2-unit halo that would cut into the other);
  2. a drawn line, arc, arrow, tick or outline comes closer to a label than its halo plus half the line's width.
Every failing figure is listed with the labels involved. The SVG is drawn in its own units (viewBox), so this part does
not depend on the screen size; it runs once, in light mode at 390 px. It also checks that "13 cm" in 7-078n7h1 sits
beside a side's midpoint, far from the dimension lines.
Part 2, at 320 and 390 px in the real Summary and Practice cards: ticks and arcs big enough to read (see MARKS).
Usage: python figure_labels_ui.py [url]"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

MEASURE = r"""(()=>{const cv=document.createElement('canvas').getContext('2d');
  const ink=t=>{const bb=t.getBBox(),cs=getComputedStyle(t);cv.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const m=cv.measureText(t.textContent),fa=m.fontBoundingBoxAscent,fd=m.fontBoundingBoxDescent,base=bb.y+fa*bb.height/(fa+fd);
    return {s:t.textContent,halo:cs.stroke==='none'?0:parseFloat(cs.strokeWidth)/2,x0:bb.x-m.actualBoundingBoxLeft,x1:bb.x+m.actualBoundingBoxRight,y0:base-m.actualBoundingBoxAscent,y1:base+m.actualBoundingBoxDescent};};
  const name=sec=>{const m=sec.querySelector('.dispute-meta');return sec.id?sec.id.slice(2):m.textContent.replace(/ · (HELPFUL|REQUIRED)$/,'');};
  const out=[];
  document.querySelectorAll('.gal-item').forEach(sec=>{const svg=sec.querySelector('figure.fig-svg svg');if(!svg)return;
    const labs=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()).map(ink),bad=[];
    for(let i=0;i<labs.length;i++)for(let j=i+1;j<labs.length;j++){const a=labs[i],b=labs[j],g=2;
      if(a.x0<b.x1+g&&b.x0<a.x1+g&&a.y0<b.y1+g&&b.y0<a.y1+g)bad.push(`labels "${a.s}" and "${b.s}" overlap`);}
    const shapes=[...svg.querySelectorAll('line,polyline,polygon,path')].filter(e=>getComputedStyle(e).stroke!=='none').map(e=>({e,w:parseFloat(getComputedStyle(e).strokeWidth)/2}));
    labs.forEach(l=>{const hit=new Set();shapes.forEach(({e,w})=>{const lim=l.halo+w;const n=e.getTotalLength();for(let d=0;d<=n;d+=0.5){const p=e.getPointAtLength(d);
        if(Math.hypot(Math.max(l.x0-p.x,0,p.x-l.x1),Math.max(l.y0-p.y,0,p.y-l.y1))<lim){hit.add(e.tagName+(e.getAttribute('class')?'.'+e.getAttribute('class'):''));break;}}});
      if(hit.size)bad.push(`a line (${[...hit].join(', ')}) runs through "${l.s}"`);});
    out.push({id:name(sec),n:labs.length,bad});});
  return out;})()"""

# Part 2: tick marks and angle arcs readable on 320 and 390 px phones, in the real Summary cards and Practice cards.
# On screen: each tick at least 10 px long, ticks of one mark at least 4 px apart, arcs at least 13 px in radius and
# at least 4 px apart, and every side or angle that carries a mark at least 50 px long (so the marks are not crowded).
MARKS = r"""((where)=>{const out=[];document.querySelectorAll(where+' figure.fig-svg svg').forEach(svg=>{if(!svg.getBoundingClientRect().width)return;
  const k=svg.getScreenCTM().a,id=(svg.closest('.q-card')||{}).id||(svg.closest('.concept-card')||{}).id||'?',cap=(svg.parentElement.querySelector('figcaption')||{}).textContent||'';const bad=[];
  const pts=s=>s.trim().split(/\s+/).map(p=>p.split(',').map(Number));const P={};svg.querySelectorAll('[data-pt]').forEach(t=>P[t.dataset.pt]=1);
  const groups={};svg.querySelectorAll('[data-tick]').forEach(l=>{(groups[l.dataset.tick]=groups[l.dataset.tick]||[]).push(l);});
  for(const g in groups){const ls=groups[g],len=ls.map(l=>Math.hypot(l.x2.baseVal.value-l.x1.baseVal.value,l.y2.baseVal.value-l.y1.baseVal.value)*k);
    if(Math.min(...len)<10)bad.push(`tick on ${g} ${Math.min(...len).toFixed(1)} px long`);
    const c=ls.map(l=>[(l.x1.baseVal.value+l.x2.baseVal.value)/2,(l.y1.baseVal.value+l.y2.baseVal.value)/2]);
    for(let i=1;i<c.length;i++){const d=Math.hypot(c[i][0]-c[i-1][0],c[i][1]-c[i-1][1])*k;if(d<4)bad.push(`ticks on ${g} ${d.toFixed(1)} px apart`);}}
  const arcs={};svg.querySelectorAll('[data-arc]').forEach(a=>{(arcs[a.dataset.arc]=arcs[a.dataset.arc]||[]).push(+a.getAttribute('d').match(/A([\d.]+)/)[1]);});
  for(const g in arcs){const r=arcs[g].sort((a,b)=>a-b);if(r[0]*k<13)bad.push(`arc at ${g} radius ${(r[0]*k).toFixed(1)} px`);
    for(let i=1;i<r.length;i++)if((r[i]-r[i-1])*k<4)bad.push(`arcs at ${g} ${((r[i]-r[i-1])*k).toFixed(1)} px apart`);}
  const polys=[...svg.querySelectorAll('polygon.fs')].map(p=>pts(p.getAttribute('points')));
  if(Object.keys(groups).length||Object.keys(arcs).length)polys.forEach(ps=>ps.forEach((p,i)=>{const q=ps[(i+1)%ps.length],d=Math.hypot(q[0]-p[0],q[1]-p[1])*k;if(d<50)bad.push(`a marked shape has a side ${d.toFixed(0)} px long`);}));
  if(Object.keys(groups).length||Object.keys(arcs).length)out.push({id:id+(cap?' '+cap:''),k,bad});});return out;})"""
OPEN_CARDS = """((chId)=>{const ch=CHAPTERS.find(c=>c.id===chId);openChapter(ch);switchTab('summary');ch.concepts.forEach((c,i)=>{if(c.figs)toggleConcept(i);});})"""
OPEN_PRACTICE = """((chId)=>{const ch=CHAPTERS.find(c=>c.id===chId);openChapter(ch);switchTab('practice');currentQuestions=ch.questionPool.filter(q=>q.fig);buildQuestions();})"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, color_scheme='light'); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
    figs = pg.evaluate(MEASURE)
    ok(len(figs) >= 99, f'gallery draws every SVG figure ({len(figs)} figures, {sum(f["n"] for f in figs)} labels)')
    bad = [f for f in figs if f['bad']]
    for f in bad:
        for m in f['bad']: print(f'  {f["id"]}: {m}')
    ok(not bad, f'no label overlaps another label or sits on a line ({len(bad)} figures with problems)')
    ok(not errs, 'no page errors' + (f' — {errs[:2]}' if errs else ''))
    # 7-078n7h1: "13 cm" sits beside the midpoint of one side of the rhombus, well away from the 24 cm dimension line
    r = pg.evaluate("""(()=>{const svg=document.querySelector('#g_7-078n7h1 svg');if(!svg||!svg.querySelector('line.fdim'))return [999,0];const t=[...svg.querySelectorAll('text')].find(e=>e.textContent==='13 cm').getBBox(),c=[t.x+t.width/2,t.y+t.height/2];
      const ps=svg.querySelector('polygon.fs').getAttribute('points').trim().split(/\\s+/).map(p=>p.split(',').map(Number));
      const mids=ps.map((p,i)=>{const q=ps[(i+1)%4];return[(p[0]+q[0])/2,(p[1]+q[1])/2];}),dm=Math.min(...mids.map(m=>Math.hypot(m[0]-c[0],m[1]-c[1])));
      const dl=Math.min(...[...svg.querySelectorAll('line.fdim')].map(l=>{const n=l.getTotalLength();let d=1e9;for(let s=0;s<=n;s+=1){const p=l.getPointAtLength(s);d=Math.min(d,Math.hypot(p.x-c[0],p.y-c[1]));}return d;}));
      return [dm,dl];})()""")
    ok(r[0] < 26 and r[1] > 2 * r[0], f'7-078n7h1: "13 cm" is beside a side\'s midpoint ({r[0]:.0f} units) and far from the dimension lines ({r[1]:.0f} units)')

    for W in (320, 390):
        pg = b.new_page(viewport={'width': W, 'height': 700}, color_scheme='light')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
        chs = pg.evaluate("CHAPTERS.filter(c=>c.concepts.some(k=>k.figs)||c.questionPool.some(q=>q.fig)).map(c=>c.id)")
        marked = []
        for ch in chs:
            pg.evaluate(OPEN_CARDS, ch); pg.wait_for_timeout(100); marked += [dict(f, id=f'Ch {ch} card {f["id"]}') for f in pg.evaluate(MARKS, '#tabSummary')]
            pg.evaluate(OPEN_PRACTICE, ch); pg.wait_for_timeout(100); marked += [dict(f, id=f'Ch {ch} {f["id"]}') for f in pg.evaluate(MARKS, '#tabPractice')]
        c7 = [f for f in marked if f['id'].startswith('Ch 7 card cc_0') and f['id'].split()[-1] in ('SSS', 'SAS', 'AAS', 'RHS')]
        ok(len(c7) == 4, f'{W} px: the 4 congruence figures (SSS, SAS, AAS, RHS) are measured ({len(c7)})')
        for f in marked:
            for m in f['bad']: print(f'  {W} px {f["id"]}: {m}')
        bad = [f for f in marked if f['bad']]
        ok(marked and not bad, f'{W} px: ticks and arcs readable in {len(marked)} figures with marks (cards and Practice)'
           + (f' — {len(bad)} with problems' if bad else ''))
        ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{W} px: no sideways scroll')
        ok(not errs, f'{W} px: no page errors' + (f' — {errs[:2]}' if errs else ''))
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
