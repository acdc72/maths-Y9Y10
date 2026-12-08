"""Label check for EVERY SVG figure in the app (step 1 right triangles, step 2 shapes, step 3a and 3b coordinate grids with curves, all card figures).
Part 1 opens index.html?gallery, which draws every question and Summary card figure, and for each figure measures the
ink box of every text label (the glyphs, from the browser's font metrics, not the font's line box). It fails when:
  1. two labels come closer than 2 units (each label has a 2-unit halo that would cut into the other);
  2. a drawn line, arc, arrow, tick or outline comes closer to a label than its halo plus half the line's width.
Every failing figure is listed with the labels involved. The assessment bank's figures (not shown in the app yet) are
added to the test's copy of the gallery page and checked the same way. The SVG is drawn in its own units (viewBox), so this part does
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
BANK_FIGS = r"""(()=>{const box=document.querySelector('.gal-item').parentElement;const F=ASSESSMENT.filter(q=>q.fig);
  F.forEach(q=>{const s=document.createElement('section');s.className='me-box gal-item';s.id='g_'+q.id;s.innerHTML=renderFig(q.fig);box.appendChild(s);});return F.length;})()"""
OPEN_CARDS = """((chId)=>{const ch=CHAPTERS.find(c=>c.id===chId);openChapter(ch);switchTab('summary');ch.concepts.forEach((c,i)=>{if(c.figs)toggleConcept(i);});})"""
OPEN_PRACTICE = """((chId)=>{const ch=CHAPTERS.find(c=>c.id===chId);openChapter(ch);switchTab('practice');currentQuestions=ch.questionPool.filter(q=>q.fig);buildQuestions();})"""

# Part 1b: every label belongs to the right thing. The engine tags each label with what it labels: data-own (its own
# segment), data-vtx (its own vertex), data-ptr (start of its pointer line), data-tri (L or R triangle of a pair).
#   - a side label's centre (or, with a pointer, the pointer's start) is nearer to its own segment than to any other segment of the drawing (outline, line, dimension
#     line; marks such as ticks, arrows and arcs are not segments; segments on the same straight line, and points of
#     another segment that lie on the label's own segment, do not count);
#   - an angle label (or, with a pointer, the pointer's start) is nearer to its own vertex than to any other vertex;
#   - the point names of the two triangles of a pair are at least one character width apart;
#   - on a coordinate grid, every tick number is at least one character width (the ink width of "0") from every point label.
OWN = r"""(()=>{const cv=document.createElement('canvas').getContext('2d');
  const ink=t=>{const bb=t.getBBox(),cs=getComputedStyle(t);cv.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const m=cv.measureText(t.textContent),fa=m.fontBoundingBoxAscent,fd=m.fontBoundingBoxDescent,base=bb.y+fa*bb.height/(fa+fd);
    return [bb.x-m.actualBoundingBoxLeft,base-m.actualBoundingBoxAscent,bb.x+m.actualBoundingBoxRight,base+m.actualBoundingBoxDescent];};
  const nums=s=>s.trim().split(/[\s,]+/).map(Number);
  const dPS=(p,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=dx*dx+dy*dy||1,t=Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L));return Math.hypot(a[0]+t*dx-p[0],a[1]+t*dy-p[1]);};
  const cross=(a,b,c,d)=>{const o=(p,q,r)=>(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]);return o(a,b,c)*o(a,b,d)<0&&o(c,d,a)*o(c,d,b)<0;};
  const dBS=(q,a,b)=>{const C=[[q[0],q[1]],[q[2],q[1]],[q[2],q[3]],[q[0],q[3]]];const inside=p=>p[0]>=q[0]&&p[0]<=q[2]&&p[1]>=q[1]&&p[1]<=q[3];
    if(inside(a)||inside(b)||C.some((c,i)=>cross(a,b,c,C[(i+1)%4])))return 0;return Math.min(...C.map(c=>dPS(c,a,b)),...[a,b].map(p=>Math.hypot(Math.max(q[0]-p[0],0,p[0]-q[2]),Math.max(q[1]-p[1],0,p[1]-q[3]))));};
  const onLine=(p,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1;return Math.abs((p[0]-a[0])*dy-(p[1]-a[1])*dx)/L<0.8;};
  const name=sec=>{const m=sec.querySelector('.dispute-meta');return sec.id?sec.id.slice(2):m.textContent.replace(/ · (HELPFUL|REQUIRED)$/,'');};
  const out=[];
  document.querySelectorAll('.gal-item').forEach(sec=>{const svg=sec.querySelector('figure.fig-svg svg');if(!svg)return;const bad=[];
    const segs=[],vtx=[];
    svg.querySelectorAll('polygon.fs').forEach(pg=>{const ps=nums(pg.getAttribute('points'));const P=[];for(let i=0;i<ps.length;i+=2)P.push([ps[i],ps[i+1]]);P.forEach((p,i)=>{segs.push([p,P[(i+1)%P.length]]);vtx.push(p);});});
    svg.querySelectorAll('line.fs,line.fd,line.fdim,line.fg').forEach(l=>{const a=[+l.getAttribute('x1'),+l.getAttribute('y1')],b=[+l.getAttribute('x2'),+l.getAttribute('y2')];
      if(Math.hypot(b[0]-a[0],b[1]-a[1])<=12)return;segs.push([a,b]);if(/f[sd]$/.test(l.getAttribute('class'))){vtx.push(a);vtx.push(b);}});
    svg.querySelectorAll('text[data-own]').forEach(t=>{const o=nums(t.dataset.own),A=[o[0],o[1]],B=[o[2],o[3]],pt=t.dataset.ptr?nums(t.dataset.ptr):null,bx=ink(t),q=pt?[pt[0],pt[1],pt[0],pt[1]]:[(bx[0]+bx[2])/2,(bx[1]+bx[3])/2,(bx[0]+bx[2])/2,(bx[1]+bx[3])/2],dOwn=dBS(q,A,B);
      const pb=p=>Math.hypot(Math.max(q[0]-p[0],0,p[0]-q[2]),Math.max(q[1]-p[1],0,p[1]-q[3])),onOwn=p=>dPS(p,A,B)<0.8;
      const dOther=([a,b])=>{const n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/0.5));let m=1e9;for(let i=0;i<=n;i++){const p=[a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n];if(!onOwn(p))m=Math.min(m,pb(p));}return m;};
      const near=segs.filter(([a,b])=>!(onLine(A,a,b)&&onLine(B,a,b))).map(dOther).filter(d=>d<=dOwn);
      if(near.length)bad.push(`side label "${t.textContent}" is ${dOwn.toFixed(1)} from its own segment but ${Math.min(...near).toFixed(1)} from another`);});
    svg.querySelectorAll('text[data-vtx]').forEach(t=>{const v=nums(t.dataset.vtx),q=ink(t),c=t.dataset.ptr?nums(t.dataset.ptr):[(q[0]+q[2])/2,(q[1]+q[3])/2],dOwn=Math.hypot(c[0]-v[0],c[1]-v[1]);
      const near=vtx.filter(w=>Math.hypot(w[0]-v[0],w[1]-v[1])>1).map(w=>Math.hypot(c[0]-w[0],c[1]-w[1])).filter(d=>d<=dOwn);
      if(near.length)bad.push(`angle label "${t.textContent}" is ${dOwn.toFixed(1)} from its own vertex but ${Math.min(...near).toFixed(1)} from another`);});
    const L=[...svg.querySelectorAll('text[data-tri="L"]')].map(t=>[t.textContent,ink(t)]),R=[...svg.querySelectorAll('text[data-tri="R"]')].map(t=>[t.textContent,ink(t)]);
    L.forEach(([a,p])=>R.forEach(([b,q])=>{const g=Math.hypot(Math.max(q[0]-p[2],0,p[0]-q[2]),Math.max(q[1]-p[3],0,p[1]-q[3])),w=Math.max(p[2]-p[0],q[2]-q[0]);
      if(g<w)bad.push(`names "${a}" and "${b}" of the two triangles are ${g.toFixed(1)} apart (less than one character, ${w.toFixed(1)})`);}));
    // a point label on a coordinate grid: its centre nearer its own point than any other plotted point
    const dots=[...svg.querySelectorAll('circle.fpt,circle.fmid')].map(c=>[c.cx.baseVal.value,c.cy.baseVal.value]);
    svg.querySelectorAll('text[data-pto]').forEach(t=>{const v=nums(t.dataset.pto),q=ink(t),c=[(q[0]+q[2])/2,(q[1]+q[3])/2],dOwn=Math.hypot(c[0]-v[0],c[1]-v[1]);
      const near=dots.filter(w=>Math.hypot(w[0]-v[0],w[1]-v[1])>1).map(w=>Math.hypot(c[0]-w[0],c[1]-w[1])).filter(d=>d<=dOwn);
      if(near.length)bad.push(`point label "${t.textContent}" is ${dOwn.toFixed(1)} from its own point but ${Math.min(...near).toFixed(1)} from another`);});
    // a curve or line label (step 3b): its ink box at most 20 units from its own curve or line, and nearer it than any other
    // line of the figure (axes, other lines, segments, outlines, other curves)
    let crv=0;svg.querySelectorAll('text[data-crv]').forEach(t=>{const own=svg.querySelector(`path[data-crv="${t.dataset.crv}"],line[data-crv="${t.dataset.crv}"]`),q=ink(t);crv++;
      if(!own){bad.push(`label "${t.textContent}" has no curve or line of its own`);return;}
      const bd=p=>Math.hypot(Math.max(q[0]-p.x,0,p.x-q[2]),Math.max(q[1]-p.y,0,p.y-q[3])),dEl=e=>{const n=e.getTotalLength();let m=1e9;for(let d=0;d<=n;d+=0.5)m=Math.min(m,bd(e.getPointAtLength(d)));return m;};
      const dOwn=dEl(own),oth=[...svg.querySelectorAll('line.fs,line.fd,line.fax,polygon.fs,path.fs')].filter(e=>e!==own).map(dEl).filter(d=>d<=dOwn);
      if(dOwn>20)bad.push(`curve label "${t.textContent}" is ${dOwn.toFixed(1)} from its own curve or line (more than 20)`);
      if(oth.length)bad.push(`curve label "${t.textContent}" is ${dOwn.toFixed(1)} from its own curve or line but ${Math.min(...oth).toFixed(1)} from another line`);});
    // a tick number on a coordinate grid keeps at least one character width (the ink width of "0" in its own font) from every point label
    let gaps=0;svg.querySelectorAll('text.ftk').forEach(t=>{const q=ink(t),cs=getComputedStyle(t);cv.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;const m=cv.measureText('0'),cw=m.actualBoundingBoxRight+m.actualBoundingBoxLeft;
      svg.querySelectorAll('text[data-pto]').forEach(l=>{const p=ink(l),g=Math.hypot(Math.max(p[0]-q[2],0,q[0]-p[2]),Math.max(p[1]-q[3],0,q[1]-p[3]));gaps++;
        if(g<cw)bad.push(`tick number "${t.textContent}" is ${g.toFixed(1)} from point label "${l.textContent}" (less than one character, ${cw.toFixed(1)})`);});});
    out.push({id:name(sec),bad,gaps,crv,own:svg.querySelectorAll('text[data-own]').length,vtx:svg.querySelectorAll('text[data-vtx]').length,tri:L.length+R.length,pto:svg.querySelectorAll('text[data-pto]').length});});
  return out;})()"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, color_scheme='light'); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
    # the assessment bank's figures are not in the gallery (the bank is not shown anywhere yet): this test adds them to
    # its own copy of the page, after the gallery, so the same label rules cover them
    n_bank = pg.evaluate(BANK_FIGS)
    figs = pg.evaluate(MEASURE)
    ok(len(figs) >= 99, f'gallery draws every SVG figure ({len(figs)} figures, {sum(f["n"] for f in figs)} labels)')
    nb = [f for f in figs if f['id'].startswith('T')]
    ok(n_bank >= 9 and len(nb) == pg.evaluate("ASSESSMENT.filter(q=>q.fig&&!['stemleaf','freqtable'].includes(q.fig.t)).length"),
       f'the assessment bank SVG figures are measured too ({len(nb)} SVG of {n_bank} bank figures)')
    bad = [f for f in figs if f['bad']]
    for f in bad:
        for m in f['bad']: print(f'  {f["id"]}: {m}')
    ok(not bad, f'no label overlaps another label or sits on a line ({len(bad)} figures with problems)')
    ok(not errs, 'no page errors' + (f' — {errs[:2]}' if errs else ''))
    own = pg.evaluate(OWN)
    n_own, n_vtx, n_tri, n_pto = sum(f['own'] for f in own), sum(f['vtx'] for f in own), sum(f['tri'] for f in own), sum(f['pto'] for f in own)
    ok(n_own > 100 and n_vtx > 40 and n_tri > 40 and n_pto >= 37, f'labels tagged with what they label ({n_own} side labels, {n_vtx} angle labels, {n_tri} pair names, {n_pto} grid point labels)')
    wrong = [f for f in own if f['bad']]
    for f in wrong:
        for m in f['bad']: print(f'  {f["id"]}: {m}')
    ok(not wrong, f'every side label nearest its own segment, every angle label nearest its own vertex, every grid point label nearest its own point, pair names a character apart, tick numbers a character from every point label ({len(wrong)} figures with problems)')
    n_crv = sum(f['crv'] for f in own)
    ok(n_crv >= 14, f'curve and line labels checked for ownership: each nearest its own curve or line, at most 20 units away ({n_crv})')
    n_gap = sum(f['gaps'] for f in own)
    ok(n_gap >= 30, f'tick number to point label gaps measured on the numbered grids ({n_gap} pairs)')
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
