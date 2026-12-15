"""Label check for EVERY SVG figure in the app (step 1 right triangles, step 2 shapes, step 3a and 3b coordinate grids with curves, all card figures).
Part 1 opens index.html?gallery, which draws every question and Summary card figure, and for each figure measures the
ink box of every text label (the glyphs, from the browser's font metrics, not the font's line box). It fails when:
  1. two labels come closer than 2 units (each label has a 2-unit halo that would cut into the other);
  2. a drawn line, arc, arrow, tick or outline comes closer to a label than its halo plus half the line's width.
     The one exception (5.10): on a "Use the graph" grid a curve or line may run behind a tick number, which has a wide
     halo and is drawn after it (so the number stays readable and sits on its tick).
Every failing figure is listed with the labels involved. The assessment bank's figures (not shown in the app yet) are
added to the test's copy of the gallery page and checked the same way. The SVG is drawn in its own units (viewBox), so this part does
not depend on the screen size; it runs once, in light mode at 390 px. It also checks that "13 cm" in 7-078n7h1 sits
beside a side's midpoint, far from the dimension lines. Every Stage 4 figure (the s4 gallery) is checked the same way, and every figure of the Phase 2b-1 fixture course
(tests/fixtures/fx-figures-2b.js: dot plots, column, picture, sector and line graphs, trees, two-way tables, Venn diagrams),
with dots, symbols and bars counted as strokes, and of the Phase 2b-2 fixture course (tests/fixtures/fx-figures-2b2.js: number
lines, clocks, fraction models, circles, polygons, parallel lines, angles at a point, rectilinear shapes, cube stacks, nets),
whose ticks and angle arcs are also measured at 320 and 390 px in their Practice cards. In its polygons and rectilinear
shapes (owner's review of PR #27), with browser font metrics: any two side labels at least 8 units apart, each nearer its
own side than any other side, and two labels on sides that face each other across a gap (a notch) at least 8 units apart
along the sides (never side by side on one line); a copy of the U-shape with its notch labels moved back to the old
placement (both at the middle height) must fail.
Part 2, at 320 and 390 px in the real Summary and Practice cards: ticks and arcs big enough to read (see MARKS).
Step 4 (5.12), solids and composite shapes: every dimension label (or its pointer's start) is nearer its own edge, radius line
or dimension line than any other stroke of the figure, measured along the real strokes (ellipse arcs, rims, dashed hidden
edges and the dashed height included); the radius label is nearer its radius line than the rim or the height.
Wide fonts (PR #28 review): every s4 figure and every figure of both fixture courses: every text element inside the
viewBox, tree end labels at least 4 units from the right edge, column category names at least 8 units apart, angle
labels' clearance from a transversal (reported). The s4 and fixture checks run twice: in the page's own font, and with
every figure label in "DejaVu Sans", "Liberation Sans", Arial, sans-serif (DejaVu Sans from the system or from
tests/output/fonts/; the run checks that the font loaded and made the labels wider). Faults: s4-1xaaxtl's column names
at the old spacing, the three-coin tree s4-1uo8xtq with the old viewBox.
Font check (report only): python figure_labels_ui.py [url] --font Arial draws every figure label in Arial and lists the
figures with problems; it always exits 0 (docs/diagram-audit.md 5.12).
Usage: python figure_labels_ui.py [url] [--font NAME]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
FONT = sys.argv[sys.argv.index('--font') + 1] if '--font' in sys.argv else None
argv = [a for i, a in enumerate(sys.argv) if a != '--font' and (i == 0 or sys.argv[i - 1] != '--font')]
url = argv[1] if len(argv) > 1 else 'http://localhost:8000/'
base = url.split('?')[0]
res = []
# Phase 4b-1: the OC bank (content/oc.js) is not a course; its figures are checked through a TEST-ONLY course 'fxoc' that
# this test makes from the loaded bank (the same route as the fixture courses; index.html never shows the bank outside the
# OC mock test). False on a page without the bank (main before Phase 4b-1).
FXOC = """()=>typeof loadOcBank!=='function'?false:loadOcBank().then(()=>{COURSES.some(c=>c.id==='fxoc')||COURSES.push({id:'fxoc',title:'Fixture OC bank',
  navTitle:'Fixture',short:'Fixture',ready:true,loaded:true,file:'',version:'test',unitWord:'units',keypad:false,pick:{OC:50},levelNames:{OC:'OC-style'},
  units:[{id:1,num:'OC bank',title:'OC bank (test only)',strand:'Number and algebra',concepts:[],questionPool:OC_BANK.questions.map(q=>Object.assign({},q,{ch:1}))}]});return true;})"""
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
    const texts=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim());
    labs.forEach((l,li)=>{const hit=new Set(),te=texts[li],fth=te.classList.contains('fth');shapes.forEach(({e,w})=>{
      if(fth&&(e.matches('path[data-curve],line[data-eq],line[data-line]'))){if(e.compareDocumentPosition(te)&Node.DOCUMENT_POSITION_FOLLOWING)return;bad.push(`tick number "${l.s}" is drawn under a curve or line (its halo must cover it)`);return;}
      const lim=l.halo+w;const n=e.getTotalLength();for(let d=0;d<=n;d+=0.5){const p=e.getPointAtLength(d);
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
    // a point label (5.11): its ink at most 14 units from its own point; for every crossing (a line or curve meeting an axis,
    // two lines meeting, O) other than at its own point, the label's centre is nearer its own point, and its ink is at least
    // one character width (the ink width of "0") further from the crossing than from its own point
    const sk=[...svg.querySelectorAll('line.fs,line.fd,line.fax,polygon.fs,path.fs')].map(e=>{const n=e.getTotalLength(),ps=[];for(let d=0;d<=n;d+=1)ps.push(e.getPointAtLength(d));ps.push(e.getPointAtLength(n));return{e,ps};});
    const crs=[[0,0]];for(let i=0;i<sk.length;i++)for(let j=i+1;j<sk.length;j++){const A=sk[i].ps,B=sk[j].ps;
      for(let a=0;a+1<A.length;a++)for(let b=0;b+1<B.length;b++){const p=A[a],r=[A[a+1].x-p.x,A[a+1].y-p.y],q=B[b],s=[B[b+1].x-q.x,B[b+1].y-q.y],den=r[0]*s[1]-r[1]*s[0];if(Math.abs(den)<1e-9)continue;
        const w=[q.x-p.x,q.y-p.y],t=(w[0]*s[1]-w[1]*s[0])/den,v=(w[0]*r[1]-w[1]*r[0])/den;if(t>=0&&t<=1&&v>=0&&v<=1){const c=[p.x+r[0]*t,p.y+r[1]*t];if(!crs.some(z=>Math.hypot(z[0]-c[0],z[1]-c[1])<1))crs.push(c);}}}
    let pto14=0;svg.querySelectorAll('text[data-pto]').forEach(t=>{const v=nums(t.dataset.pto),q=ink(t),bd=(x,y)=>Math.hypot(Math.max(q[0]-x,0,x-q[2]),Math.max(q[1]-y,0,y-q[3])),dO=bd(v[0],v[1]);pto14++;
      if(dO>14)bad.push(`point label "${t.textContent}" is ${dO.toFixed(1)} from its own point (more than 14)`);
      const m=[(q[0]+q[2])/2,(q[1]+q[3])/2],dm=Math.hypot(m[0]-v[0],m[1]-v[1]);cv.font=`${getComputedStyle(t).fontSize} ${getComputedStyle(t).fontFamily}`;const z=cv.measureText('0'),cw=z.actualBoundingBoxRight+z.actualBoundingBoxLeft;
      const c=crs.filter(c=>Math.hypot(c[0]-v[0],c[1]-v[1])>=2&&(Math.hypot(m[0]-c[0],m[1]-c[1])<=dm||bd(c[0],c[1])<dO+cw));
      if(c.length)bad.push(`point label "${t.textContent}": ink ${dO.toFixed(1)} and centre ${dm.toFixed(1)} from its own point, but ink ${bd(c[0][0],c[0][1]).toFixed(1)} and centre ${Math.hypot(m[0]-c[0][0],m[1]-c[0][1]).toFixed(1)} from the crossing at (${c[0].map(z=>z.toFixed(0)).join(', ')}) (needs a character, ${cw.toFixed(1)}, more)`);});
    // a curve or line label (step 3b): its ink box at most 20 units from its own curve or line, and nearer it than any other
    // line of the figure (axes, other lines, segments, outlines, other curves)
    let crv=0;svg.querySelectorAll('text[data-crv]').forEach(t=>{const own=svg.querySelector(`path[data-crv="${t.dataset.crv}"],line[data-crv="${t.dataset.crv}"]`),q=ink(t);crv++;
      if(!own){bad.push(`label "${t.textContent}" has no curve or line of its own`);return;}
      const bd=p=>Math.hypot(Math.max(q[0]-p.x,0,p.x-q[2]),Math.max(q[1]-p.y,0,p.y-q[3])),dEl=e=>{const n=e.getTotalLength();let m=1e9;for(let d=0;d<=n;d+=0.5)m=Math.min(m,bd(e.getPointAtLength(d)));return m;};
      const dOwn=dEl(own),oth=[...svg.querySelectorAll('line.fs,line.fd,line.fax,polygon.fs,path.fs')].filter(e=>e!==own).map(dEl).filter(d=>d<=dOwn);
      if(dOwn>20)bad.push(`curve label "${t.textContent}" is ${dOwn.toFixed(1)} from its own curve or line (more than 20)`);
      // the normal label gap (5.10): at least 5 units of ink gap from its own curve or line, as a point label from its point
      if(dOwn<5)bad.push(`curve label "${t.textContent}" is only ${dOwn.toFixed(1)} from its own curve or line (less than the normal gap, 5)`);
      if(oth.length)bad.push(`curve label "${t.textContent}" is ${dOwn.toFixed(1)} from its own curve or line but ${Math.min(...oth).toFixed(1)} from another line`);});
    // a tick number on a coordinate grid keeps at least one character width (the ink width of "0" in its own font) from every point label
    let gaps=0;svg.querySelectorAll('text.ftk').forEach(t=>{const q=ink(t),cs=getComputedStyle(t);cv.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;const m=cv.measureText('0'),cw=m.actualBoundingBoxRight+m.actualBoundingBoxLeft;
      svg.querySelectorAll('text[data-pto]').forEach(l=>{const p=ink(l),g=Math.hypot(Math.max(p[0]-q[2],0,q[0]-p[2]),Math.max(p[1]-q[3],0,q[1]-p[3]));gaps++;
        if(g<cw)bad.push(`tick number "${t.textContent}" is ${g.toFixed(1)} from point label "${l.textContent}" (less than one character, ${cw.toFixed(1)})`);});});
    // a "Use the graph" grid (data-read): every whole number in the window has its number, centred on its tick (within 1
    // unit, from its text box, which the anchor centres; the ink of a digit such as 4 is not symmetric) on the normal side:
    // below the x-axis, left of the y-axis
    let rdn=0;const fg=svg.closest('figure');if(fg&&fg.dataset.read){const g=fg.dataset.grid.split(' ').map(Number),[x0,x1,y0,y1,u]=g,tk=[...svg.querySelectorAll('text.ftk')].map(t=>{const b=t.getBBox();return {s:t.textContent.replace('−','-'),q:[b.x,b.y,b.x+b.width,b.y+b.height]};});
      for(let k=x0;k<=x1;k++)if(k){const m=tk.find(t=>+t.s===k&&t.q[1]>0&&Math.abs((t.q[0]+t.q[2])/2-k*u)<=1);rdn++;if(!m)bad.push(`read grid: x-axis number ${k} missing or not centred below its tick`);}
      for(let k=y0;k<=y1;k++)if(k){const m=tk.find(t=>+t.s===k&&t.q[2]<0&&Math.abs((t.q[1]+t.q[3])/2+k*u)<=1.5);rdn++;if(!m)bad.push(`read grid: y-axis number ${k} missing or not centred left of its tick`);}}
    // step 4 (5.12): solids and composite shapes. A dimension label's centre (or its pointer's start) is nearer its own line
    // than any other stroke (outline, rim and other ellipse arcs, dashed hidden edges, the dashed height, dimension lines,
    // the arrow; not ticks, pointer lines, right-angle marks or arrowheads). Points of another stroke that lie on the
    // label's own line do not count. A radius label is checked the same way against the rim and the height.
    let sol=0,rad=0,sbad=0,npt=0,pbad=0;if(svg.closest('figure[data-solid],figure[data-comp]')){
      const st=[...svg.querySelectorAll('line,path,polygon')].filter(e=>getComputedStyle(e).stroke!=='none'&&!e.matches('[data-ptrline],[data-tick]')&&!(e.tagName==='line'&&e.getTotalLength()<=12))
        .map(e=>{const n=e.getTotalLength(),ps=[];for(let d=0;d<=n;d+=1){const p=e.getPointAtLength(d);ps.push([p.x,p.y]);}if(e.tagName==='polygon'){const v=nums(e.getAttribute('points'));for(let i=0;i<v.length;i+=2)ps.push([v[i],v[i+1]]);}return{e,ps};});
      svg.querySelectorAll('text[data-own]').forEach(t=>{const o=nums(t.dataset.own),A=[o[0],o[1]],B=[o[2],o[3]],q=ink(t),c=t.dataset.ptr?nums(t.dataset.ptr):[(q[0]+q[2])/2,(q[1]+q[3])/2],dO=dPS(c,A,B);sol++;if(t.dataset.role==='r')rad++;
        let worst=null;st.forEach(({e,ps})=>{const m=Math.min(1e9,...ps.filter(p=>dPS(p,A,B)>=0.8).map(p=>Math.hypot(p[0]-c[0],p[1]-c[1])));if(m<=dO&&(!worst||m<worst[0]))worst=[m,e.tagName+'.'+(e.getAttribute('class')||'')];});
        if(worst){sbad++;}if(worst)bad.push(`${t.dataset.role==='r'?'radius ':''}label "${t.textContent}" is ${dO.toFixed(1)} from its own line but ${worst[0].toFixed(1)} from a ${worst[1]}`);});
      // a pointer crosses no other stroke (PR #19 review): every point of it at least 1 unit from every stroke but its own
      // line. The one exception: a radius label's pointer may cross curves (path: rim, equator, circle), never a straight edge
      svg.querySelectorAll('line[data-ptrline]').forEach(pl=>{const a=[+pl.getAttribute('x1'),+pl.getAttribute('y1')],b=[+pl.getAttribute('x2'),+pl.getAttribute('y2')];npt++;
        const t=[...svg.querySelectorAll('text[data-ptr]')].find(x=>{const q=nums(x.dataset.ptr);return Math.hypot(q[0]-a[0],q[1]-a[1])<0.3;});if(!t)return;const o=nums(t.dataset.own||'1e9 1e9 1e9 1e9'),A=[o[0],o[1]],B=[o[2],o[3]];
        const hit=st.find(({e,ps})=>!(t.dataset.role==='r'&&e.tagName==='path')&&ps.some(p=>dPS(p,A,B)>=0.8&&dPS(p,a,b)<1));
        if(hit){pbad++;bad.push(`the pointer of "${t.textContent}" crosses a ${hit.e.tagName}.${hit.e.getAttribute('class')||''}`);}});}
    out.push({id:name(sec),bad,gaps,crv,rdn,pto14,sol,rad,sbad,npt,pbad,card:!sec.id,own:svg.querySelectorAll('text[data-own]').length,vtx:svg.querySelectorAll('text[data-vtx]').length,tri:L.length+R.length,pto:svg.querySelectorAll('text[data-pto]').length});});
  return out;})()"""

# Phase 2b-1: the same measure, with filled dots and picture symbols (no outline) counted as strokes too
MEASURE_2B = MEASURE.replace("""const shapes=[...svg.querySelectorAll('line,polyline,polygon,path')].filter(e=>getComputedStyle(e).stroke!=='none')""", """const shapes=[...svg.querySelectorAll('line,polyline,polygon,path,circle')].filter(e=>getComputedStyle(e).stroke!=='none'||e.matches('.fpt,.fsym'))""")
assert MEASURE_2B != MEASURE
# Phase 3b-2 (s3 only: its "Use the grid" coordinate grids, docs/diagram-audit.md 5.13): on a read grid every tick number
# has a 3.5-unit halo and is drawn after the light grid lines, which are cut round it; in a wider font (DejaVu Sans) a
# two-character number such as "−3" reaches a little past the cut. A light grid line drawn BEFORE a tick number must stay
# at least 1 unit clear of its ink (the halo, drawn over it, covers the rest); every other line still keeps the full halo.
MEASURE_S3 = MEASURE_2B.replace("const lim=l.halo+w;", "const lim=(fth&&e.matches('line.fgl')&&(e.compareDocumentPosition(te)&Node.DOCUMENT_POSITION_FOLLOWING))?w+1:l.halo+w;")
assert MEASURE_S3 != MEASURE_2B
# owner's review of PR #27: side labels of 2b-2 polygons and rectilinear shapes, with browser font metrics. For one SVG:
# any two side labels' ink boxes at least 8 units apart; each label's centre nearer its own side than any other side of
# the outline; two labels whose sides are parallel, overlap along their length and have both labels between them (facing
# each other across a gap) at least 8 units apart along the sides, unless one is on a pointer.
SIDES_JS = r"""(svg)=>{const cv=document.createElement('canvas').getContext('2d'),nums=s=>(s.match(/-?\d+(\.\d+)?/g)||[]).map(Number),bad=[];
  const ink=t=>{const bb=t.getBBox(),cs=getComputedStyle(t);cv.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;const m=cv.measureText(t.textContent),fa=m.fontBoundingBoxAscent,fd=m.fontBoundingBoxDescent,base=bb.y+fa*bb.height/(fa+fd);
    return [bb.x-m.actualBoundingBoxLeft,base-m.actualBoundingBoxAscent,bb.x+m.actualBoundingBoxRight,base+m.actualBoundingBoxDescent];};
  const pg=svg.querySelector('polygon[data-poly],polygon[data-rl]'),pts=nums(pg.getAttribute('points')),ps=[];for(let i=0;i+1<pts.length;i+=2)ps.push([pts[i],pts[i+1]]);const n=ps.length;
  const D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),sd=(c,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=dx*dx+dy*dy,t=L?Math.max(0,Math.min(1,((c[0]-a[0])*dx+(c[1]-a[1])*dy)/L)):0;return D(c,[a[0]+t*dx,a[1]+t*dy]);};
  const gap=(p,q)=>Math.hypot(Math.max(0,p[0]-q[2],q[0]-p[2]),Math.max(0,p[1]-q[3],q[1]-p[3]));
  const L=[...svg.querySelectorAll('text[data-own]')].map(t=>{const o=nums(t.dataset.own);return{s:t.textContent,a:[o[0],o[1]],b:[o[2],o[3]],bx:ink(t),ptr:!!t.dataset.ptr};});
  for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const g=gap(L[i].bx,L[j].bx);if(g<8)bad.push(`side labels "${L[i].s}" and "${L[j].s}" are ${g.toFixed(1)} apart (at least 8)`);}
  L.forEach(l=>{if(l.ptr)return;const k=ps.findIndex((p,i)=>(D(p,l.a)<0.2&&D(ps[(i+1)%n],l.b)<0.2)||(D(p,l.b)<0.2&&D(ps[(i+1)%n],l.a)<0.2));if(k<0)return;const c=[(l.bx[0]+l.bx[2])/2,(l.bx[1]+l.bx[3])/2],dO=sd(c,l.a,l.b);
    const o=ps.map((p,i)=>i).filter(i=>i!==k).map(i=>sd(c,ps[i],ps[(i+1)%n])).filter(d=>d<=dO);if(o.length)bad.push(`side label "${l.s}" is ${dO.toFixed(1)} from its own side but ${Math.min(...o).toFixed(1)} from another side`);});
  for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const A=L[i],B=L[j];if(A.ptr||B.ptr)continue;const len=D(A.a,A.b),d=[(A.b[0]-A.a[0])/len,(A.b[1]-A.a[1])/len],nn=[-d[1],d[0]],pr=(p,v)=>p[0]*v[0]+p[1]*v[1];
    const lb=D(B.a,B.b),e=[(B.b[0]-B.a[0])/lb,(B.b[1]-B.a[1])/lb];if(Math.abs(Math.abs(pr(d,e))-1)>1e-4)continue;const sa=pr(A.a,nn),sb=pr(B.a,nn);if(Math.abs(sa-sb)<1)continue;
    const ua=[pr(A.a,d),pr(A.b,d)].sort((x,y)=>x-y),ub=[pr(B.a,d),pr(B.b,d)].sort((x,y)=>x-y);if(Math.min(ua[1],ub[1])-Math.max(ua[0],ub[0])<=1)continue;
    const lo=Math.min(sa,sb),hi=Math.max(sa,sb),mid=bx=>pr([(bx[0]+bx[2])/2,(bx[1]+bx[3])/2],nn);if(![A,B].every(l=>mid(l.bx)>lo&&mid(l.bx)<hi))continue;
    const cs=bx=>[[bx[0],bx[1]],[bx[2],bx[1]],[bx[0],bx[3]],[bx[2],bx[3]]].map(c=>pr(c,d)),x=cs(A.bx),y=cs(B.bx),g=Math.max(0,Math.min(...y)-Math.max(...x),Math.min(...x)-Math.max(...y));
    if(g<8)bad.push(`side labels "${A.s}" and "${B.s}" face each other across a gap on one line (${g.toFixed(1)} apart along the sides, at least 8)`);}
  return{n:L.length,bad};}"""
SIDES_2B2 = r"""()=>{const chk=""" + SIDES_JS + r""";return [...document.querySelectorAll('.gal-item figure[data-fig="polygon"] svg,.gal-item figure[data-fig="rectilinear"] svg')].map((svg,i)=>Object.assign({i,kind:svg.closest('figure').dataset.fig},chk(svg)));}"""
# the fault: a copy of the U-shape (the rectilinear figure with 8 corners) with its notch labels moved back to the old
# placement: the "?" and the facing "4 cm" (the labels of the two inner vertical sides) both at the middle height
SIDES_2B2_FAULT = r"""()=>{const chk=""" + SIDES_JS + r""";const svg=[...document.querySelectorAll('.gal-item figure[data-fig="rectilinear"] svg')].find(s=>(s.querySelector('polygon[data-rl]').getAttribute('points').match(/,/g)||[]).length===8);
  if(!svg)return{found:false,bad:[]};const c=svg.cloneNode(true);svg.parentNode.appendChild(c);const N=s=>s.match(/-?\d+(\.\d+)?/g).map(Number),xs=N(c.querySelector('polygon[data-rl]').getAttribute('points')).filter((v,i)=>i%2===0),x0=Math.min(...xs),x1=Math.max(...xs);
  [...c.querySelectorAll('text[data-own]')].forEach(t=>{const o=N(t.dataset.own);if(Math.abs(o[0]-o[2])<0.1&&o[0]>x0+0.1&&o[0]<x1-0.1)t.setAttribute('y',String((o[1]+o[3])/2));});const r=chk(c);c.remove();return{found:true,bad:r.bad};}"""
# PR #28 review (wide fonts): the app draws labels in system fonts ('Segoe UI', system-ui), so a phone or tablet may use a
# wider font than this PC. For every figure of one course's gallery (ink boxes from the browser's own font metrics):
#   (a) every text element inside the viewBox (margin from its ink to the nearest viewBox edge; a tree's end labels too);
#   (b) in every column graph, the labels of different categories at least 8 units apart;
#   (c) in every parallel-lines figure, the clearance of each angle label's ink from the transversal (reported; a line
#       through a label is failed by the line rule).
INK_JS = r"""const cv=document.createElement('canvas').getContext('2d');const ink=t=>{const bb=t.getBBox(),cs=getComputedStyle(t);cv.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const m=cv.measureText(t.textContent),fa=m.fontBoundingBoxAscent,fd=m.fontBoundingBoxDescent,base=bb.y+fa*bb.height/(fa+fd);
    return [bb.x-m.actualBoundingBoxLeft,base-m.actualBoundingBoxAscent,bb.x+m.actualBoundingBoxRight,base+m.actualBoundingBoxDescent];};
  const gap=(a,b)=>Math.hypot(Math.max(0,a[0]-b[2],b[0]-a[2]),Math.max(0,a[1]-b[3],b[1]-a[3]));
  const inbox=svg=>{const v=svg.viewBox.baseVal;let m=1e9,w='',me=1e9;svg.querySelectorAll('text').forEach(t=>{if(!t.textContent.trim())return;const q=ink(t),d=Math.min(q[0]-v.x,q[1]-v.y,v.x+v.width-q[2],v.y+v.height-q[3]);
      if(d<m){m=d;w=t.textContent;}if(t.dataset.role==='end')me=Math.min(me,v.x+v.width-q[2]);});return{m,w,me};};
  const colgap=svg=>{const L=[...svg.querySelectorAll('text[data-role^="cat"]')].map(t=>({c:t.dataset.role,s:t.textContent,q:ink(t)}));let g=1e9,pr='';
    for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++)if(L[i].c!==L[j].c){const d=gap(L[i].q,L[j].q);if(d<g){g=d;pr=L[i].s+' / '+L[j].s;}}return{g,pr};};
  const trclear=svg=>{const tr=svg.querySelector('line[data-tr]');if(!tr)return null;const n=tr.getTotalLength();let c=1e9,w='';
    svg.querySelectorAll('text[data-role^="ang-"]').forEach(t=>{const q=ink(t);for(let d=0;d<=n;d+=0.5){const p=tr.getPointAtLength(d),e=Math.hypot(Math.max(q[0]-p.x,0,p.x-q[2]),Math.max(q[1]-p.y,0,p.y-q[3]));if(e<c){c=e;w=t.textContent;}}});return{c,w};};"""
GEO = r"""((pre)=>{""" + INK_JS + r"""
  return [...document.querySelectorAll('.gal-item')].filter(s=>s.id.startsWith('g_'+pre)).map(sec=>{const svg=sec.querySelector('figure.fig-svg svg');if(!svg)return null;const k=svg.closest('figure').dataset.fig||'';
    return Object.assign({id:sec.id.slice(2),kind:k},inbox(svg),k==='column'?{col:colgap(svg)}:{},k==='parallel'?{tr:trclear(svg)}:{});}).filter(Boolean);})"""
# deliberate faults, on copies of the fixed figures: the column graph's category labels at the old spacing (slots of
# min(56, ...) units, one row), and the three-coin tree with the old viewBox (end labels counted 0.56 of the font size per
# character, plus the 6-unit pad)
FAULT_COL = r"""((id)=>{""" + INK_JS + r"""const svg=document.querySelector('#g_'+id+' figure[data-fig="column"] svg');if(!svg)return null;const c=svg.cloneNode(true);svg.parentNode.appendChild(c);
  const q=CHAPTERS.flatMap(u=>u.questionPool).find(x=>x.id===id).fig,n=q.cats.length,st=+q.step||1,mx=+q.max||Math.ceil(Math.max(st,...q.vals)/st)*st,ns=Math.round(mx/st),
    tw=Math.max(...Array.from({length:ns+1},(_,k)=>figTW(f2n(k*st),F2T))),sl=Math.min(n*56,GRID_W-tw-20)/n;
  c.querySelectorAll('text[data-role^="cat"]').forEach(t=>{const i=+t.dataset.role.slice(3);t.setAttribute('x',String((i+0.5)*sl));t.setAttribute('y','8');});const r=colgap(c);c.remove();return r;})"""
FAULT_TREE = r"""((id)=>{""" + INK_JS + r"""const svg=document.querySelector('#g_'+id+' figure[data-fig="tree"] svg');if(!svg)return null;const c=svg.cloneNode(true);svg.parentNode.appendChild(c);
  const v=c.viewBox.baseVal,r=Math.max(...[...c.querySelectorAll('text[data-role="end"]')].map(t=>+t.getAttribute('x')+t.textContent.length*16*0.56))+6;
  c.setAttribute('viewBox',`${v.x} ${v.y} ${r-v.x} ${v.height}`);const o=inbox(c);c.remove();return o;})"""
FXG = "{id:'fxg',title:'Fixture Figures 2',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b2.js',version:'test',unitWord:'units'}"
FXH = "{id:'fxh',title:'Fixture Figures 3',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b3.js',version:'test',unitWord:'units'}"
FXI = "{id:'fxi',title:'Fixture Figures 4',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b4.js',version:'test',unitWord:'units'}"
FXJ = "{id:'fxj',title:'Fixture Figures 5',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b5.js',version:'test',unitWord:'units'}"
# Phase 2b-3 grid maps (docs/figures-2b3.md), with browser font metrics: for every mark label, its gap to every other text
# (at least 8), its distance from the route (at least 8), and whether it is in its own cell or on a pointer from its dot
GRIDMAP = r"""(()=>{""" + INK_JS + r"""
  return [...document.querySelectorAll('.gal-item')].filter(s=>s.id.startsWith('g_fxh-')).map(sec=>{const svg=sec.querySelector('figure[data-fig="gridmap"] svg');if(!svg)return null;
    const T=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()),R=[...svg.querySelectorAll('line[data-route]')],bd=svg.querySelector('polygon[data-gm]').getBBox(),nc=svg.querySelectorAll('text[data-role="col"]').length,s=bd.width/nc;
    let gt=1e9,gr=1e9,n=0;const bad=[];
    T.filter(t=>/^mark-/.test(t.dataset.role||'')).forEach(t=>{n++;const q=ink(t),at=t.dataset.role.slice(5);
      T.forEach(u=>{if(u!==t){const g=gap(q,ink(u));if(g<gt)gt=g;if(g<8)bad.push(`"${t.textContent}" is ${g.toFixed(1)} from "${u.textContent}"`);}});
      R.forEach(l=>{const L=l.getTotalLength();for(let d=0;d<=L;d+=0.5){const p=l.getPointAtLength(d),e=Math.hypot(Math.max(q[0]-p.x,0,p.x-q[2]),Math.max(q[1]-p.y,0,p.y-q[3]));if(e<gr)gr=e;}});
      const c=at.charCodeAt(0)-65,r=+at.slice(1),x0=bd.x+c*s,y0=bd.y+bd.height-r*s,dot=svg.querySelector(`circle[data-at="${at}"]`),inCell=q[0]>=x0&&q[2]<=x0+s&&q[1]>=y0&&q[3]<=y0+s,pl=svg.querySelector(`line[data-mptr="${at}"]`);
      const onPtr=!!pl&&!!dot&&Math.hypot(+pl.getAttribute('x1')-+dot.getAttribute('cx'),+pl.getAttribute('y1')-+dot.getAttribute('cy'))<=8&&gap(q,[+pl.getAttribute('x2'),+pl.getAttribute('y2'),+pl.getAttribute('x2'),+pl.getAttribute('y2')])<=8;
      if(!inCell&&!onPtr)bad.push(`"${t.textContent}" is neither in ${at} nor on a pointer from its dot`);});
    if(gr<8)bad.push(`a mark label is ${gr.toFixed(1)} from the route`);
    return {id:sec.id.slice(2),n,gt,gr,bad};}).filter(Boolean);})()"""
# PR #30 review: in every squares figure, each shape label's ink at least 4 units from every shape outline (the cells'
# polygon edges), with browser font metrics
SQLAB = r"""(()=>{""" + INK_JS + r"""
  return [...document.querySelectorAll('.gal-item')].filter(s=>s.id.startsWith('g_fxh-')).map(sec=>{const svg=sec.querySelector('figure[data-fig="squares"] svg');if(!svg)return null;
    const E=[...svg.querySelectorAll('polygon[data-sq]')].flatMap(p=>{const n=(p.getAttribute('points').match(/-?\d+(\.\d+)?/g)||[]).map(Number),ps=[];for(let i=0;i+1<n.length;i+=2)ps.push([n[i],n[i+1]]);return ps.map((q,i)=>[q,ps[(i+1)%ps.length]]);});
    return [...svg.querySelectorAll('text[data-role^="shape"]')].map(t=>{const q=ink(t);let g=1e9;E.forEach(([a,b])=>{const L=Math.hypot(b[0]-a[0],b[1]-a[1]);for(let d=0;d<=L;d+=0.25){const x=a[0]+(b[0]-a[0])*d/L,y=a[1]+(b[1]-a[1])*d/L;g=Math.min(g,Math.hypot(Math.max(q[0]-x,0,x-q[2]),Math.max(q[1]-y,0,y-q[3])));}});
      return {id:sec.id.slice(2),s:t.textContent,g};});}).filter(Boolean).flat();})()"""
FXF = "{id:'fxf',title:'Fixture Figures',navTitle:'Fixture',short:'Fixture',ready:true,file:'tests/fixtures/fx-figures-2b.js',version:'test',unitWord:'units'}"

MEAS = {}
SQGAP = {}
def geo_checks(pg, pre, okt, what):
    """(a) to (c) above for the gallery figures whose IDs start with pre; returns the measures for the report."""
    g = pg.evaluate(GEO, pre)
    out = [f for f in g if f['m'] < 1]
    for f in out: print(f'  {f["id"]}: "{f["w"]}" is {f["m"]:.1f} from the viewBox edge (at least 1 inside)')
    okt(g and not out, f'{what}: every text element of {len(g)} figures inside the viewBox (closest {min(f["m"] for f in g):.1f} units from an edge)' + (f' — {len(out)} figures with text outside' if out else ''))
    ends = [f['me'] for f in g if f['me'] < 1e8]
    if ends: okt(min(ends) >= 4, f'{what}: tree end labels at least 4 units from the right edge of the viewBox (closest {min(ends):.1f}; {len(ends)} trees with end labels)')
    cols = [f for f in g if 'col' in f]
    for f in cols:
        if f['col']['g'] < 8: print(f'  {f["id"]}: category labels {f["col"]["pr"]} are {f["col"]["g"]:.1f} apart (at least 8)')
    if cols: okt(min(f['col']['g'] for f in cols) >= 8, f'{what}: column graph category labels at least 8 units apart ({len(cols)} graphs, closest {min(f["col"]["g"] for f in cols):.1f}: ' + ', '.join(f'{f["id"]} {f["col"]["g"]:.1f}' for f in cols) + ')')
    pars = [f for f in g if f.get('tr')]
    if pars: print(f'  {what}: angle label clearance from the transversal: ' + ', '.join(f'{f["id"]} {f["tr"]["c"]:.1f} ("{f["tr"]["w"]}")' for f in pars))
    return g

def course_checks(pg, tag=''):
    """The Stage 4 and fixture-course checks; tag names the font run (empty for the page's own font)."""
    okt = lambda c, m: ok(c, m + tag)
    # Stage 4 (Phases 1a and 1b): every s4 SVG figure, Year 7 and Year 8 units, under the same label rules (overlaps,
    # lines through labels, labels nearest their own part, grid point labels by their own point, solids and composite
    # shapes 5.12). The s4 gallery is the gallery with s4 as the current course.
    if pg.evaluate("!!(courseById('s4')||{}).ready"):
        pg.evaluate("switchCourse('s4')"); pg.wait_for_function("ACTIVE.id==='s4'", timeout=15000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_s4 = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&!['stemleaf','freqtable'].includes(q.fig.t)).length")
        s4m = [f for f in pg.evaluate(MEASURE) if f['id'].startswith('s4-')]; s4o = [f for f in pg.evaluate(OWN) if f['id'].startswith('s4-')]
        s4bad = [(f['id'], m) for f in s4m + s4o for m in f['bad']]
        for i, m in s4bad: print(f'  {i}: {m}')
        okt(n_s4 >= 22 and len(s4m) == n_s4 and len(s4o) == n_s4 and not s4bad,
           f'Stage 4: every s4 SVG figure ({len(s4m)} of {n_s4}, {sum(f["n"] for f in s4m)} labels) passes the overlap, line, ownership, grid point-label and solid rules' + (f' — {len(s4bad)} problems' if s4bad else ''))
        n4p = sum(f['pto14'] for f in s4o); n4s = sum(f['sol'] for f in s4o)
        okt(n4p >= 10 and n4s >= 12 or n_s4 < 40, f'Stage 4: grid point labels ({n4p}) and solid or composite dimension labels ({n4s}) are among them')
        MEAS['s4' + tag] = geo_checks(pg, 's4-', okt, 'Stage 4')
        fc = pg.evaluate(FAULT_COL, 's4-1xaaxtl')
        # the old spacing passes in Segoe UI (this PC's font), so the fault is expected to be caught in the wide-font run only
        if tag: okt(fc is not None and fc['g'] < 8, 'deliberate fault (s4-1xaaxtl category labels at the old column spacing): caught' + (f' ({fc["pr"]} {fc["g"]:.1f} apart)' if fc else ' — figure not found'))
        else: print(f'  (the old column spacing in this font: {fc["pr"]} {fc["g"]:.1f} apart; the fault is checked in the wide-font run)' if fc else '  s4-1xaaxtl not found')
        ft = pg.evaluate(FAULT_TREE, 's4-1uo8xtq')
        okt(ft is not None and ft['me'] < 1, 'deliberate fault (s4-1uo8xtq, the three-coin tree, with the old viewBox): caught' + (f' (an end label {ft["me"]:.1f} from the edge)' if ft else ' — figure not found'))
        back_to_y9(pg)
    # Phase 2b-1 (docs/figures-2b.md): every figure of the TEST-ONLY fixture course tests/fixtures/fx-figures-2b.js (the eight data
    # and graph types) under the same overlap and line rules, with dots, picture symbols, bars and sector outlines counted
    # as strokes (a label may sit inside a sector or a shaded region, never on its outline), and tree branch labels under
    # the ownership rule (each nearer its own branch). On --live before Phase 2b-1 there is nothing to check.
    if pg.evaluate("typeof FIG2B!=='undefined'"):
        pg.evaluate(f"COURSES.push({FXF});switchCourse('fxf')"); pg.wait_for_function("ACTIVE.id==='fxf'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_2b = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).length")
        m2b = [f for f in pg.evaluate(MEASURE_2B) if f['id'].startswith('fxf-')]; o2b = [f for f in pg.evaluate(OWN) if f['id'].startswith('fxf-')]
        bad2b = [(f['id'], m) for f in m2b + o2b for m in f['bad']]
        for i, m in bad2b: print(f'  {i}: {m}')
        okt(n_2b >= 16 and len(m2b) == n_2b and len(o2b) == n_2b and not bad2b,
           f'Phase 2b-1: every fixture data and graph figure ({len(m2b)} of {n_2b}, {sum(f["n"] for f in m2b)} labels) has no label on another label, a line, a bar, a dot or a symbol, and every branch label nearer its own branch' + (f' — {len(bad2b)} problems' if bad2b else ''))
        okt(sum(f['own'] for f in o2b) >= 30, f'Phase 2b-1: tree branch labels checked for ownership ({sum(f["own"] for f in o2b)})')
        # owner's review of PR #25: in every tree, the ink boxes of any two branch labels at least 8 units apart (browser font metrics)
        tg = pg.evaluate(r"""()=>{const cv=document.createElement('canvas').getContext('2d');return [...document.querySelectorAll('.gal-item figure[data-fig="tree"] svg')].map(svg=>{
          const bx=[...svg.querySelectorAll('text[data-own]')].map(t=>{const bb=t.getBBox(),cs=getComputedStyle(t);cv.font=`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;const m=cv.measureText(t.textContent),fa=m.fontBoundingBoxAscent,fd=m.fontBoundingBoxDescent,base=bb.y+fa*bb.height/(fa+fd);
            return [bb.x-m.actualBoundingBoxLeft,base-m.actualBoundingBoxAscent,bb.x+m.actualBoundingBoxRight,base+m.actualBoundingBoxDescent];});let g=1e9;
          for(let i=0;i<bx.length;i++)for(let j=i+1;j<bx.length;j++){const a=bx[i],b=bx[j];g=Math.min(g,Math.hypot(Math.max(0,a[0]-b[2],b[0]-a[2]),Math.max(0,a[1]-b[3],b[1]-a[3])));}return g;});}""")
        okt(len(tg) >= 3 and min(tg) >= 8, f'Phase 2b-1: in every tree, any two branch labels are at least 8 units apart (closest {min(tg):.1f}; per tree ' + ', '.join(f'{g:.1f}' for g in tg) + ')')
        MEAS['fxf' + tag] = geo_checks(pg, 'fxf-', okt, 'Phase 2b-1 fixture')
        back_to_y9(pg)
    else:
        okt(True, 'Phase 2b-1: this page has no data and graph figures yet (main before Phase 2b-1): nothing to check')
    # Phase 2b-2 (docs/figures-2b2.md): every figure of the TEST-ONLY fixture course tests/fixtures/fx-figures-2b2.js under
    # the same rules: no label on another label, a line, an arc, a tick mark, an arrow, a dot, a clock mark or a cube edge; every
    # side label nearer its own side, every angle and vertex label nearer its own vertex. On --live before Phase 2b-2 there is
    # nothing to check.
    if pg.evaluate("typeof figNumline==='function'"):
        pg.evaluate(f"COURSES.push({FXG});switchCourse('fxg')"); pg.wait_for_function("ACTIVE.id==='fxg'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_2b2 = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).length")
        m2 = [f for f in pg.evaluate(MEASURE_2B) if f['id'].startswith('fxg-')]; o2 = [f for f in pg.evaluate(OWN) if f['id'].startswith('fxg-')]
        bad2 = [(f['id'], m) for f in m2 + o2 for m in f['bad']]
        for i, m in bad2: print(f'  {i}: {m}')
        okt(n_2b2 >= 20 and len(m2) == n_2b2 and len(o2) == n_2b2 and not bad2,
           f'Phase 2b-2: every fixture geometry and number figure ({len(m2)} of {n_2b2}, {sum(f["n"] for f in m2)} labels) has no label on another label, a line, an arc, a mark or a dot, and every side, angle and vertex label nearer its own part' + (f' — {len(bad2)} problems' if bad2 else ''))
        okt(sum(f['own'] for f in o2) >= 20 and sum(f['vtx'] for f in o2) >= 25, f'Phase 2b-2: labels tagged with what they label ({sum(f["own"] for f in o2)} side labels, {sum(f["vtx"] for f in o2)} angle and vertex labels)')
        # owner's review of PR #27: side labels of polygons and rectilinear shapes (browser font metrics)
        sl = pg.evaluate(SIDES_2B2)
        for f in sl:
            for m in f['bad']: print(f'  {f["kind"]} {f["i"]}: {m}')
        okt(len(sl) >= 7 and sum(f['n'] for f in sl) >= 20 and not any(f['bad'] for f in sl),
           f'Phase 2b-2: in every polygon and rectilinear shape ({len(sl)}, {sum(f["n"] for f in sl)} side labels) any two side labels are at least 8 units apart, each nearer its own side, and labels facing each other across a notch are at different heights' + (f' — {sum(len(f["bad"]) for f in sl)} problems' if any(f['bad'] for f in sl) else ''))
        flt = pg.evaluate(SIDES_2B2_FAULT)
        okt(flt['found'] and any('on one line' in m for m in flt['bad']), 'deliberate fault (the U-shape notch labels "?" and "4 cm" at the old placement, both at the middle height): caught' + (f' ({flt["bad"][0]})' if flt['bad'] else ' — not caught'))
        MEAS['fxg' + tag] = geo_checks(pg, 'fxg-', okt, 'Phase 2b-2 fixture')
        back_to_y9(pg)
    else:
        okt(True, 'Phase 2b-2: this page has no geometry and number figures yet (main before Phase 2b-2): nothing to check')
    # Phase 2b-3 (docs/figures-2b3.md): every figure of the TEST-ONLY fixture course tests/fixtures/fx-figures-2b3.js (grid
    # maps, squares, side-by-side column graphs) under the same rules: no label on another label, a line, a dot, a bar, the
    # route or its arrowhead; every text inside the viewBox; column category names at least 8 units apart; and the grid
    # map rules above (GRIDMAP). On --live before Phase 2b-3 there is nothing to check.
    if pg.evaluate("typeof figGridmap==='function'"):
        pg.evaluate(f"COURSES.push({FXH});switchCourse('fxh')"); pg.wait_for_function("ACTIVE.id==='fxh'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_2b3 = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).length")
        m3 = [f for f in pg.evaluate(MEASURE_2B) if f['id'].startswith('fxh-')]; o3 = [f for f in pg.evaluate(OWN) if f['id'].startswith('fxh-')]
        bad3 = [(f['id'], m) for f in m3 + o3 for m in f['bad']]
        for i, m in bad3: print(f'  {i}: {m}')
        okt(n_2b3 >= 14 and len(m3) == n_2b3 and len(o3) == n_2b3 and not bad3,
           f'Phase 2b-3: every fixture grid map, squares and side-by-side column figure ({len(m3)} of {n_2b3}, {sum(f["n"] for f in m3)} labels) has no label on another label, a line, a dot, a bar or the route' + (f' — {len(bad3)} problems' if bad3 else ''))
        gm = pg.evaluate(GRIDMAP)
        for f in gm:
            for m in f['bad']: print(f'  {f["id"]}: {m}')
        okt(len(gm) >= 4 and sum(f['n'] for f in gm) >= 8 and not any(f['bad'] for f in gm),
           f'Phase 2b-3: in every grid map ({len(gm)}, {sum(f["n"] for f in gm)} mark labels) each mark label is at least 8 units from every other text (closest {min(f["gt"] for f in gm):.1f}) and from the route (closest {min(f["gr"] for f in gm):.1f}), in its own cell or on a pointer from its dot' + (f' — {sum(len(f["bad"]) for f in gm)} problems' if any(f['bad'] for f in gm) else ''))
        sq = pg.evaluate(SQLAB)
        for f in sq:
            if f['g'] < 4: print(f'  {f["id"]}: shape label "{f["s"]}" is {f["g"]:.1f} from a shape outline (at least 4)')
        if sq: SQGAP[tag] = min(sq, key=lambda f: f['g'])
        okt(len(sq) >= 5 and min(f['g'] for f in sq) >= 4, f'Phase 2b-3: every shape label at least 4 units from every shape outline ({len(sq)} labels, closest {min(f["g"] for f in sq):.1f}: "{min(sq, key=lambda f: f["g"])["s"]}" in {min(sq, key=lambda f: f["g"])["id"]})')
        MEAS['fxh' + tag] = geo_checks(pg, 'fxh-', okt, 'Phase 2b-3 fixture')
        back_to_y9(pg)
    else:
        okt(True, 'Phase 2b-3: this page has no grid map or squares figures yet (main before Phase 2b-3): nothing to check')
    # Phase 2b-4 (docs/figures-2b4.md): every figure of the TEST-ONLY fixture course tests/fixtures/fx-figures-2b4.js
    # (rulers, measuring jugs, kitchen scale dials, polygons with dashed lines) under the same rules: no label on another
    # label, a line, a tick, a bar, the water's top line, the pointer or a dashed line; every text inside the viewBox. On
    # --live before Phase 2b-4 there is nothing to check.
    if pg.evaluate("typeof figRuler==='function'"):
        pg.evaluate(f"COURSES.push({FXI});switchCourse('fxi')"); pg.wait_for_function("ACTIVE.id==='fxi'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_2b4 = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).length")
        m4 = [f for f in pg.evaluate(MEASURE_2B) if f['id'].startswith('fxi-')]; o4 = [f for f in pg.evaluate(OWN) if f['id'].startswith('fxi-')]
        bad4 = [(f['id'], m) for f in m4 + o4 for m in f['bad']]
        for i, m in bad4: print(f'  {i}: {m}')
        okt(n_2b4 >= 14 and len(m4) == n_2b4 and len(o4) == n_2b4 and not bad4,
           f'Phase 2b-4: every fixture ruler, jug, dial and dashed-line figure ({len(m4)} of {n_2b4}, {sum(f["n"] for f in m4)} labels) has no label on another label, a line, a tick, a bar, the pointer or a dashed line' + (f' — {len(bad4)} problems' if bad4 else ''))
        MEAS['fxi' + tag] = geo_checks(pg, 'fxi-', okt, 'Phase 2b-4 fixture')
        back_to_y9(pg)
    else:
        okt(True, 'Phase 2b-4: this page has no ruler, jug or dial figures yet (main before Phase 2b-4): nothing to check')
    # Phase 2b-5 (docs/figures-2b5.md): every timeline of the TEST-ONLY fixture course tests/fixtures/fx-figures-2b5.js
    # under the same rules: no label on another label, the line, a tick, a dot or a leader; every text inside the viewBox.
    # On --live before Phase 2b-5 there is nothing to check.
    if pg.evaluate("typeof figTimeline==='function'"):
        pg.evaluate(f"COURSES.push({FXJ});switchCourse('fxj')"); pg.wait_for_function("ACTIVE.id==='fxj'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_2b5 = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig).length")
        m5 = [f for f in pg.evaluate(MEASURE_2B) if f['id'].startswith('fxj-')]; o5 = [f for f in pg.evaluate(OWN) if f['id'].startswith('fxj-')]
        bad5 = [(f['id'], m) for f in m5 + o5 for m in f['bad']]
        for i, m in bad5: print(f'  {i}: {m}')
        okt(n_2b5 >= 10 and len(m5) == n_2b5 and len(o5) == n_2b5 and not bad5,
           f'Phase 2b-5: every fixture timeline ({len(m5)} of {n_2b5}, {sum(f["n"] for f in m5)} labels) has no label on another label, the line, a tick, a dot or a leader' + (f' — {len(bad5)} problems' if bad5 else ''))
        MEAS['fxj' + tag] = geo_checks(pg, 'fxj-', okt, 'Phase 2b-5 fixture')
        back_to_y9(pg)
    else:
        okt(True, 'Phase 2b-5: this page has no timeline yet (main before Phase 2b-5): nothing to check')
    # Phase 3a-1 and 3a-2 (docs/courses-design.md 3): every figure of the Stage 2 course (s2, not ready: opened here as the
    # tests open the fixture courses; number lines, fraction models, grid maps, angles, clocks, polygons and squares) under
    # the Phase 2b rules: no label on another label, a line, a tick, a dot or the axis; every text inside the viewBox. On
    # --live before Phase 3a-1 there is nothing to check.
    if pg.evaluate("!!courseById('s2')"):
        s2was = pg.evaluate("courseById('s2').ready")   # Phase 3a-3: s2 is ready; before it, ready is set in this page only
        pg.evaluate("courseById('s2').ready=true;switchCourse('s2')"); pg.wait_for_function("ACTIVE.id==='s2'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_s2 = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&q.fig.t!=='freqtable').length")   # a table is HTML text, not an SVG figure
        ms2 = [f for f in pg.evaluate(MEASURE_2B) if f['id'].startswith('s2-')]; os2 = [f for f in pg.evaluate(OWN) if f['id'].startswith('s2-')]
        bads2 = [(f['id'], m) for f in ms2 + os2 for m in f['bad']]
        for i, m in bads2: print(f'  {i}: {m}')
        okt(n_s2 >= 3 and len(ms2) == n_s2 and len(os2) == n_s2 and not bads2,
           f'Stage 2: every s2 figure ({len(ms2)} of {n_s2}, {sum(f["n"] for f in ms2)} labels) has no label on another label, a line, a tick, a dot or the axis' + (f' — {len(bads2)} problems' if bads2 else ''))
        MEAS['s2' + tag] = geo_checks(pg, 's2-', okt, 'Stage 2')
        pg.evaluate(f"courseById('s2').ready={'true' if s2was else 'false'}"); back_to_y9(pg)
    else:
        okt(True, 'Stage 2: this page has no s2 course yet (main before Phase 3a-1): nothing to check')
    # Phase 3b-1 (docs/courses-design.md Part 4): every figure of the Stage 3 course (s3, not ready until Phase 3b-3: opened
    # here as the tests open the fixture courses; number lines and squares; from 3b-2 also coordinate grids, angles,
    # rulers, rectilinear shapes, polygons and a grid map; from 3b-3, when s3 is ready, also parallelograms, triangles,
    # solids, nets, a jug, a dial, a clock, column and picture graphs, dot plots, line graphs and timelines; tables are
    # HTML, not drawn) under the same rules (MEASURE_S3: a light grid line may end under a tick number's halo, 1 unit clear
    # of its ink). On --live before Phase 3b-1 there is nothing to check.
    if pg.evaluate("!!courseById('s3')"):
        s3was = pg.evaluate("courseById('s3').ready")
        pg.evaluate("courseById('s3').ready=true;switchCourse('s3')"); pg.wait_for_function("ACTIVE.id==='s3'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_s3 = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&q.fig.t!=='freqtable').length")
        ms3 = [f for f in pg.evaluate(MEASURE_S3) if f['id'].startswith('s3-')]; os3 = [f for f in pg.evaluate(OWN) if f['id'].startswith('s3-')]
        bads3 = [(f['id'], m) for f in ms3 + os3 for m in f['bad']]
        for i, m in bads3: print(f'  {i}: {m}')
        okt(n_s3 >= 3 and len(ms3) == n_s3 and len(os3) == n_s3 and not bads3,
           f'Stage 3: every s3 figure ({len(ms3)} of {n_s3}, {sum(f["n"] for f in ms3)} labels) has no label on another label, a line, a tick, a dot or the axis' + (f' — {len(bads3)} problems' if bads3 else ''))
        MEAS['s3' + tag] = geo_checks(pg, 's3-', okt, 'Stage 3')
        pg.evaluate(f"courseById('s3').ready={'true' if s3was else 'false'}"); back_to_y9(pg)
    else:
        okt(True, 'Stage 3: this page has no s3 course yet (main before Phase 3b-1): nothing to check')

    # Phase 4b-1: every figure of the OC bank (content/oc.js, used only by the OC mock test), as the test-only course fxoc,
    # under the Stage 3 label rules (overlaps, lines through labels, ownership) and the wide-font checks.
    if pg.evaluate(FXOC):
        pg.evaluate("switchCourse('fxoc')"); pg.wait_for_function("ACTIVE.id==='fxoc'", timeout=10000); pg.evaluate('renderGallery()'); pg.wait_for_timeout(400)
        n_oc = pg.evaluate("CHAPTERS.flatMap(u=>u.questionPool).filter(q=>q.fig&&!/<table/.test(renderFig(q.fig))).length")
        moc = [f for f in pg.evaluate(MEASURE_S3) if f['id'].startswith('oc-')]; ooc = [f for f in pg.evaluate(OWN) if f['id'].startswith('oc-')]
        badoc = [(f['id'], m) for f in moc + ooc for m in f['bad']]
        for i, m in badoc: print(f'  {i}: {m}')
        okt(n_oc >= 10 and len(moc) == n_oc and len(ooc) == n_oc and not badoc,
           f'OC bank: every SVG figure ({len(moc)} of {n_oc}, {sum(f["n"] for f in moc)} labels) has no label on another label, a line, a tick, a dot or the axis' + (f' — {len(badoc)} problems' if badoc else ''))
        MEAS['oc' + tag] = geo_checks(pg, 'oc-', okt, 'OC bank')
        back_to_y9(pg)
    else:
        okt(True, 'OC bank: this page has no OC bank yet (main before Phase 4b-1): nothing to check')

def back_to_y9(pg):
    pg.evaluate("switchCourse('y9')"); pg.wait_for_function("ACTIVE.id==='y9'", timeout=10000)

# The wide-font run: the same Stage 4 and fixture checks with every figure label in a wider fallback font. DejaVu Sans
# (the usual Linux system font, about as wide as any system UI font; up to 1.29 times the engine's width estimate) is
# used when it is installed, or when its files are in tests/output/fonts/ (DejaVuSans.ttf, DejaVuSans-Bold.ttf; not
# committed, see tests/README.md); otherwise the next font of the stack. The run checks that the font really loaded and
# made the labels wider.
WIDE_STACK = '"DejaVu Sans", "Liberation Sans", Arial, sans-serif'
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'fonts')
PROBE = r"""((fam)=>{const NS='http://www.w3.org/2000/svg',f=document.createElement('figure'),s=document.createElementNS(NS,'svg'),t=document.createElementNS(NS,'text');
  f.className='fig fig-svg';f.appendChild(s);document.body.appendChild(f);t.textContent='Apples Bananas HHH (3x + 20)°';t.setAttribute('class','fl');t.style.fontSize='16px';
  if(fam)t.style.setProperty('font-family',fam,'important');s.appendChild(t);const w=t.getBBox().width;f.remove();return w;})"""
def wide_run(b):
    errs2 = []
    pg = b.new_page(viewport={'width': 390, 'height': 844}, color_scheme='light')
    pg.on('pageerror', lambda e: errs2.append(str(e)))
    files = [n for n in ('DejaVuSans.ttf', 'DejaVuSans-Bold.ttf') if os.path.exists(os.path.join(FONT_DIR, n))]
    pg.route('**/__test-fonts/*', lambda r: r.fulfill(path=os.path.join(FONT_DIR, r.request.url.split('/')[-1]), content_type='font/ttf') if r.request.url.split('/')[-1] in files else r.abort())
    pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
    w0 = pg.evaluate(PROBE, None)
    pg.add_style_tag(content="@font-face{font-family:'DejaVu Sans';src:local('DejaVu Sans'),url(/__test-fonts/DejaVuSans.ttf);font-weight:400}"
                     "@font-face{font-family:'DejaVu Sans';src:local('DejaVu Sans Bold'),url(/__test-fonts/DejaVuSans-Bold.ttf);font-weight:700}"
                     f".fig-svg text{{font-family:{WIDE_STACK} !important}}")
    pg.evaluate("""Promise.all(['16px','bold 16px'].map(w=>document.fonts.load(w+' "DejaVu Sans"').catch(()=>null))).then(()=>document.fonts.ready).then(()=>1)""")
    pg.wait_for_timeout(200)
    w1, wd, wl, wa = (pg.evaluate(PROBE, f) for f in (None, '"DejaVu Sans"', '"Liberation Sans"', 'Arial'))
    dv = abs(wd - wa) > 0.5 and pg.evaluate("""document.fonts.check('16px "DejaVu Sans"')""")
    used = 'DejaVu Sans' if dv and abs(w1 - wd) < 0.01 else 'Liberation Sans' if abs(wl - wa) > 0.5 and abs(w1 - wl) < 0.01 else 'Arial' if abs(w1 - wa) < 0.01 else 'another font'
    WIDE['font'] = used; WIDE['w'] = (w0, w1)
    ok(w1 > w0 * 1.05 and (used == 'DejaVu Sans' or not files),
       f'wide-font run: labels drawn in {used} (font files {"in tests/output/fonts" if files else "not found, system fonts only"}); the probe text is {w1:.1f} units wide, {100 * (w1 / w0 - 1):.0f}% wider than in the page\'s own font ({w0:.1f})')
    course_checks(pg, f' [{used}]')
    ok(not errs2, f'wide-font run: no page errors' + (f' — {errs2[:2]}' if errs2 else ''))
    pg.close()
WIDE = {}

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, color_scheme='light'); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(300)
    if FONT:  # report only: every figure label in another font
        pg.add_style_tag(content=f".fig-svg text{{font-family:'{FONT}' !important}}"); pg.wait_for_timeout(300)
        pg.evaluate(BANK_FIGS)
        probs = [(f['id'], m) for f in pg.evaluate(MEASURE) + pg.evaluate(OWN) for m in f['bad']]
        figs_bad = sorted({i for i, _ in probs})
        for i, m in probs: print(f'  {i}: {m}')
        print(f'FONT CHECK (report only) with labels in {FONT}: {len(probs)} problems in {len(figs_bad)} figures' + (': ' + ', '.join(figs_bad) if figs_bad else ''))
        b.close(); sys.exit(0)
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
    n_sol, n_rad = sum(f['sol'] for f in own), sum(f['rad'] for f in own)
    n_sbad = sum(f['sbad'] for f in own)
    n_pt, n_pbad = sum(f['npt'] for f in own), sum(f['pbad'] for f in own)
    ok(n_sol >= 60 and n_rad >= 19 and not n_sbad, f'solids and composite shapes (5.12): every dimension label nearer its own line than any other stroke, rims and dashed lines included ({n_sol} labels, {n_rad} radius labels' + (f', {n_sbad} too near another stroke)' if n_sbad else ')'))
    ok(n_pt >= 7 and not n_pbad, f'solids and composite shapes (PR #19 review): no pointer crosses another stroke; a radius pointer may cross only the curves round it ({n_pt} pointers' + (f', {n_pbad} crossing)' if n_pbad else ')'))
    n_crv = sum(f['crv'] for f in own)
    n_p14, n_rd = sum(f['pto14'] for f in own), sum(f['rdn'] for f in own)
    ok(n_p14 >= 40, f'grid point labels checked: ink at most 14 units from their own point, no crossing nearer ({n_p14})')
    ok(n_rd >= 90, f'"Use the graph" grids: every whole number checked for its tick number, centred, on the normal side ({n_rd})')
    n_card = pg.evaluate("[...document.querySelectorAll('.gal-item')].filter(s=>/Summary card/.test(s.textContent)&&s.querySelector('figure.fig-grid-xy')).length")
    ok(n_card == 5 and sum(1 for f in own if f['card'] and f['pto14'] + f['crv'] > 0) >= 4, f'the Summary card grids are covered by these checks ({n_card} card grids)')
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
    course_checks(pg)
    wide_run(b)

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
        # Phase 2b-2: the fixture course's ticks and angle arcs readable in its Practice cards on this phone
        if pg.evaluate("typeof figNumline==='function'"):
            pg.evaluate(f"COURSES.push({FXG});switchCourse('fxg')"); pg.wait_for_function("ACTIVE.id==='fxg'", timeout=10000)
            pg.evaluate("openChapter(CHAPTERS[0]);switchTab('practice')"); pg.wait_for_timeout(200)
            mk = pg.evaluate(MARKS, '#tabPractice')
            for f in mk:
                for m in f['bad']: print(f'  {W} px fixture {f["id"]}: {m}')
            ok(len(mk) >= 9 and not any(f['bad'] for f in mk), f'{W} px: Phase 2b-2 fixture: ticks and arcs readable in {len(mk)} figures with marks' + (f' — {sum(1 for f in mk if f["bad"])} with problems' if any(f['bad'] for f in mk) else ''))
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{W} px: Phase 2b-2 fixture: no sideways scroll')
        ok(not errs, f'{W} px: no page errors' + (f' — {errs[:2]}' if errs else ''))
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
