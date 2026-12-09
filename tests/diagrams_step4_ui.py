"""Browser checks for step 4 (docs/diagram-audit.md 5.12): the 21 solid and composite-shape questions (Ch 16, 1-05c3a3n in
Ch 1, 2-17akyuh in Ch 2) in their real Practice cards, and the figures of the two Ch 16 Summary cards.
320 and 390 px phones, iPad and laptop, light and dark: every figure is shown and fits inside its card, no sideways
scroll, nothing drawn outside the viewBox, labels at least 14 px on screen, labels, outlines and dashed hidden edges with
contrast at least 4.5 against the card; "Show diagrams" off hides the HELPFUL figures and keeps the 2 REQUIRED questions
(2-17akyuh, 16-08vbeb3) and the 2 REQUIRED C1 card figures. The gallery lists all 21 and the 8 card figures, with
answers only on localhost.
Usage: python diagrams_step4_ui.py [url] [screenshots_dir]"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
base = url.split('?')[0]
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

IDS = ["16-1vmcgvw", "16-00x3vgj", "16-1s07agw", "16-0vszacr", "16-1d6d8m6", "16-04f3ume", "16-1i6e1h4", "16-1raevxf", "16-118ssbc", "16-1tu0954",
       "16-0lpipgk", "16-07go9cr", "16-0fzydhh", "16-14kfffc", "16-14o3ouw", "16-1y0lpol", "1-05c3a3n", "2-17akyuh", "16-08vbeb3", "16-1f9k7jj", "16-17jp8x4"]
REQ = ["2-17akyuh", "16-08vbeb3"]
JS_IDS = '[' + ','.join(f'"{i}"' for i in IDS) + ']'
OPEN = "((ch)=>{const C=CHAPTERS.find(c=>c.id===ch);openChapter(C);switchTab('practice');currentQuestions=C.questionPool.filter(q=>" + JS_IDS + ".includes(q.id));buildQuestions();return currentQuestions.map(q=>q.id);})"
CARDS = "(()=>{const ch=CHAPTERS.find(c=>c.id===16);openChapter(ch);switchTab('summary');ch.concepts.forEach((c,i)=>{if(c.figs)toggleConcept(i);});})"
MEASURE = r"""((where)=>{const lum=c=>{const f=/^color\(srgb/.test(c)?1:255,m=c.replace(/^color\(srgb/,'').match(/[\d.]+/g).map(Number).slice(0,3).map(v=>{v/=f;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);});return 0.2126*m[0]+0.7152*m[1]+0.0722*m[2];};
  const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
  const bgOf=e=>{for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;if(c&&!/rgba\(0, 0, 0, 0\)|transparent/.test(c))return c;}return 'rgb(255, 255, 255)';};
  return [...document.querySelectorAll(where+' figure[data-solid],'+where+' figure[data-comp]')].map(fg=>{const svg=fg.querySelector('svg'),r=svg.getBoundingClientRect(),box=(fg.closest('.q-card')||fg.closest('.concept-card')),card=box.getBoundingClientRect(),vb=svg.viewBox.baseVal,k=r.width/vb.width;
    let out=0;svg.querySelectorAll('line,path,polygon,circle,text').forEach(e=>{const b=e.getBBox(),sw=parseFloat(getComputedStyle(e).strokeWidth)||0,h=e.tagName==='text'?0:sw/2;
      if(b.x-h<vb.x-0.5||b.y-h<vb.y-0.5||b.x+b.width+h>vb.x+vb.width+0.5||b.y+b.height+h>vb.y+vb.height+0.5)out++;});
    const labs=[...svg.querySelectorAll('text')].filter(t=>!t.classList.contains('fn')),bg=bgOf(fg);
    const fs=labs.length?Math.min(...labs.map(t=>parseFloat(getComputedStyle(t).fontSize)*k)):99;
    const con=[...labs.map(t=>ratio(getComputedStyle(t).fill,bg)),...[...svg.querySelectorAll('line.fs,line.fd,path.fs,path.fd,polygon.fs')].map(e=>ratio(getComputedStyle(e).stroke,bg))];
    const qc=fg.closest('.q-card'),qid=qc?(currentQuestions[+qc.id.slice(3)]||{}).id:box.id;
    const dash=[...svg.querySelectorAll('[data-hid]')].every(e=>getComputedStyle(e).strokeDasharray!=='none'&&getComputedStyle(e).fill==='none');
    return {id:qid||'?',visible:r.width>0&&getComputedStyle(fg).display!=='none',need:fg.dataset.need||'R',w:r.width,
      fit:r.left>=card.left-1&&r.right<=card.right+1&&r.top>=card.top-1&&r.bottom<=card.bottom+1,out,lab:fs,con:Math.min(...con),dash,
      under:qc?!!(qc.querySelector('.q-text').compareDocumentPosition(fg)&Node.DOCUMENT_POSITION_FOLLOWING):true};});})"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, mobile in [('phone320', {'width': 320, 'height': 700}, True), ('iphone', {'width': 390, 'height': 844}, True),
                            ('ipad', {'width': 820, 'height': 1180}, True), ('laptop', {'width': 1366, 'height': 768}, False)]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(base); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
            F, seen = [], []
            for ch in (16, 1, 2):
                got = pg.evaluate(OPEN + f'({ch})'); pg.wait_for_timeout(150); seen += got
                f = pg.evaluate(MEASURE, '#tabPractice'); F += f
                ok(len(f) == len(got) and all(x['visible'] and x['w'] > 90 for x in f), f'{tag}: Ch {ch} Practice shows the figure of each of its {len(got)} step-4 questions ({len(f)})')
                ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: Ch {ch} Practice has no sideways scroll')
            ok(sorted(seen) == sorted(IDS), f'{tag}: all 21 questions drawn ({len(seen)})')
            pg.evaluate(CARDS); pg.wait_for_timeout(150)
            C = pg.evaluate(MEASURE, '#tabSummary')
            ok(len(C) == 8 and all(x['visible'] for x in C), f'{tag}: the 8 Ch 16 Summary card figures are shown (3 on C1, 5 on C2) ({len(C)})')
            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: Ch 16 Summary has no sideways scroll')
            A = F + C
            bad = [x['id'] for x in A if not x['fit']]
            ok(not bad, f'{tag}: every figure fits inside its card' + (f' — {bad}' if bad else ''))
            ok(all(x['under'] for x in F), f'{tag}: every figure sits under its question text')
            bad = [x['id'] for x in A if x['out']]
            ok(not bad, f'{tag}: nothing drawn outside the viewBox' + (f' — {bad}' if bad else ''))
            lab = min(x['lab'] for x in A); small = [f"{x['id']} {x['lab']:.1f}" for x in A if x['lab'] < 13.95]
            ok(not small, f'{tag}: labels at least 14 px on screen (smallest {lab:.1f})' + (f' — {small}' if small else ''))
            con = min(x['con'] for x in A)
            ok(con >= 4.5, f'{tag}: labels, outlines and dashed edges have contrast at least 4.5 against the card ({con:.1f})')
            ok(all(x['dash'] for x in A), f'{tag}: every hidden edge and back arc is drawn dashed, with no fill')
            if dev == 'phone320':
                for i, qid in enumerate(seen[:1]):
                    pg.evaluate(OPEN + '(16)'); pg.wait_for_timeout(100)
                    pg.locator('#tabPractice figure[data-solid]').nth(0).screenshot(path=os.path.join(shots, f'step4-{dev}-{scheme}.png'))
            # Show diagrams off: HELPFUL hidden; the 2 REQUIRED questions and the 2 REQUIRED C1 card figures kept
            pg.evaluate("setShowDiagrams(false);goHome();"); pg.wait_for_timeout(100)
            vis = []
            for ch in (16, 1, 2):
                pg.evaluate(OPEN + f'({ch})'); pg.wait_for_timeout(120); vis += pg.evaluate(MEASURE, '#tabPractice')
            h_shown = [x['id'] for x in vis if x['need'] == 'H' and x['visible']]; r_shown = sorted(x['id'] for x in vis if x['need'] == 'R' and x['visible'])
            ok(not h_shown and r_shown == sorted(REQ), f'{tag}: "Show diagrams" off hides the 19 HELPFUL figures and keeps the 2 REQUIRED ({", ".join(r_shown)})' + (f' — shown: {h_shown}' if h_shown else ''))
            pg.evaluate(CARDS); pg.wait_for_timeout(120); cv = pg.evaluate(MEASURE, '#tabSummary')
            ok(sum(1 for x in cv if x['visible']) == 2 and all(x['need'] == 'R' for x in cv if x['visible']), f'{tag}: on the cards, only the 2 REQUIRED C1 figures stay ({sum(1 for x in cv if x["visible"])})')
            pg.evaluate("setShowDiagrams(true)")
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    # gallery: the 21 figures and the 8 card figures, answers only on localhost
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.goto(base + '?gallery'); pg.wait_for_selector('.gal-item'); pg.wait_for_timeout(200)
    n = pg.evaluate("(ids=>ids.filter(i=>document.querySelector('#g_'+i+' figure[data-solid],#g_'+i+' figure[data-comp]')).length)", IDS)
    answers = pg.evaluate("(ids=>ids.filter(i=>[...document.querySelectorAll('#g_'+i+' .me-sub')].some(e=>/^Answer:/.test(e.textContent))).length)", IDS)
    cards = pg.evaluate("[...document.querySelectorAll('.gal-item')].filter(s=>/Summary card/.test(s.textContent)&&s.querySelector('figure[data-solid],figure[data-comp]')).length")
    local = any(h in base for h in ('localhost', '127.0.0.1'))
    ok(n == 21 and cards == 8, f'gallery shows the 21 step-4 figures and the 8 Ch 16 card figures ({n}, {cards})')
    ok(answers == (21 if local else 0), f'gallery answers {"shown on localhost" if local else "hidden on the live site"} ({answers})')
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
