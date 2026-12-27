"""Year 9 looks exactly as on main (Phase 2a, docs/marking-2a.md): the home page, a practice set (chapter 1, the same
questions on both pages: Math.random is seeded) and Me are screenshot on this page and on origin/main's index.html (served
at the same address by Playwright, so both load the same files) on 320 px, iPhone, iPad and laptop, light and dark; every
pair must be pixel-identical. Each screenshot is taken in a ready state, not after a fixed wait: the fonts are loaded
(document.fonts.ready) and the sign-in area is final (Firebase has reported the signed-out state and the "Sign in" button is
drawn, or Firebase failed to load), then two frames are drawn. The old fixed waits are kept only as upper limits. Chromium very rarely anti-aliases a rounded corner 1 colour level
differently between two loads (PR #25's live run and this fix's first live run: 40 pixels, all at button corners in the
top bar, each off by 1). So when every differing pixel is off by at most 1 level, both pages are screenshot again in fresh
tabs, up to RETAKES more times, and the pair passes only on an exact match; any larger difference fails at once.
Phase 3a-3: when this page offers a course that main's page does not yet offer (s2 made ready, before the merge), the
picker has one more chip here; that course is switched off on this page before the screenshots (so Year 9 itself is
compared pixel for pixel), and a separate check shows the picker is main's chips plus that course's.
fix/picker-order-year-groups: the picker shows the courses youngest first (PICK_ORDER: Years 3–4, Years 5–6, Years 7–8,
Year 9). When main's page shows them in another order, this page's PICK_ORDER is set to main's order before the
screenshots (so the rest of Year 9 is compared pixel for pixel), and a separate check shows the only change: the same
chips with the same text, width and height, in the order Years 3–4, Years 5–6, Years 7–8, Year 9.
feature/y9-additions (PR #47): the Ch 1 practice set is drawn from a pool that has 7 more questions here than on main, so
its draw would differ. Before the screenshots, this page's Year 9 pools are cut to the questions main's page has (the IDs
are read from main's page), so the old content is still compared pixel for pixel on the same questions; a separate check
shows that the questions left out are exactly the new ones (59, or none once the PR is merged).
help-page (PR #64): the home page has one more link, "Help for parents". While main's page has no such link, it is taken off this
page before the screenshots (so the rest is compared pixel for pixel), and a separate check shows that it is there once.
Usage: python y9_pixels_ui.py [url] [screenshots_dir]"""
import io, os, subprocess, sys
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

main_html = b''
for ref in ('origin/main', 'main'):
    r = subprocess.run(['git', 'show', f'{ref}:index.html'], cwd=ROOT, capture_output=True)
    if r.returncode == 0 and r.stdout: main_html = r.stdout; break
if not main_html:
    ok(False, "main's index.html could not be read with git"); print('RESULT 0/1'); sys.exit(1)
MAIN_URL = url.rstrip('/') + '/__main_copy_2a.html'
import re
READY_IDS = lambda html: re.findall(r"\{id:'([a-z0-9]+)',[^}]*?ready:true", html)
main_ready = READY_IDS(main_html.decode('utf-8'))
SEED = "(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648;};window.__reseed=n=>{s=n;};})()"
SCREENS = [('home', "goHome()"), ('practice', "__reseed(99);openChapter(Y9_CHAPTERS?Y9_CHAPTERS[0]:CHAPTERS[0]);switchTab('practice')"), ('me', "openMe()")]
# Resolves 'ready' once the page is in its final state, or 'timeout' after cap ms (the upper limit).
READY = """async cap => {
  const ready = (async () => {
    await document.fonts.ready;
    const auth = typeof fbAuth !== 'undefined' ? fbAuth : null;
    if (auth) {
      await new Promise(r => { const off = auth.onAuthStateChanged(() => { off(); r(); }); });
      const el = document.getElementById('navAuth');
      while (!(el && el.querySelector('.auth-btn,.auth-avatar'))) await new Promise(r => setTimeout(r, 20));
    }
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    return 'ready';
  })();
  return Promise.race([ready, new Promise(r => setTimeout(() => r('timeout'), cap))]);
}"""
LOAD_CAP, SCREEN_CAP = 10000, 3000  # ms
RETAKES = 2
TIMEOUTS = []
def settle(pg, cap, what):
    if pg.evaluate(READY, cap) != 'ready': TIMEOUTS.append(what)
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
CHIPS = "[...document.querySelectorAll('#coursePick [data-course]')].map(b=>{const r=b.getBoundingClientRect();return b.dataset.course+':'+b.textContent+':'+r.width.toFixed(2)+'x'+r.height.toFixed(2)})"
YOUNGEST_FIRST = ['s2', 's3', 's4', 'y9']
def grab(b, page_url, w, hgt, scheme, order=None, ids=None):
    ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); ctx.add_init_script(SEED)
    ctx.route(MAIN_URL, lambda r: r.fulfill(status=200, body=main_html, content_type='text/html; charset=utf-8'))
    pg = ctx.new_page(); pg.goto(page_url); pg.evaluate('localStorage.clear()'); pg.reload(); settle(pg, LOAD_CAP, f'{page_url} {w}px {scheme} load')
    out = {}
    if page_url != MAIN_URL:   # Phase 3a-3: a course that main does not offer yet is switched off here (the picker is checked on its own)
        extra = pg.evaluate("ids=>COURSES.filter(c=>c.ready&&!ids.includes(c.id)).map(c=>c.id)", main_ready)
        out['picker'] = pg.evaluate("[...document.querySelectorAll('#coursePick [data-course]')].map(b=>b.dataset.course+':'+b.textContent)")
        out['extra'] = extra
        if extra: pg.evaluate("ids=>{COURSES.forEach(c=>{if(ids.includes(c.id))c.ready=false;});renderHome();}", extra); settle(pg, SCREEN_CAP, f'{page_url} {w}px {scheme} extra off')
        out['chips'] = pg.evaluate(CHIPS)
        if order and pg.evaluate("typeof PICK_ORDER!=='undefined'") and [c.split(':')[0] for c in out['chips']] != order:   # main shows another order
            out['reordered'] = True
            pg.evaluate("o=>{PICK_ORDER.splice(0,PICK_ORDER.length,...o);renderHome();}", order); settle(pg, SCREEN_CAP, f'{page_url} {w}px {scheme} main order')
    else: out['picker'] = pg.evaluate("[...document.querySelectorAll('#coursePick [data-course]')].map(b=>b.dataset.course+':'+b.textContent)"); out['chips'] = pg.evaluate(CHIPS)
    if page_url == MAIN_URL: out['ids'] = pg.evaluate("(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS).flatMap(c=>c.questionPool.map(q=>q.id))")
    elif ids is not None:   # only the questions main's page has (see the top)
        out['removed'] = pg.evaluate("ids=>{let n=0;(typeof Y9_CHAPTERS!=='undefined'?Y9_CHAPTERS:CHAPTERS).forEach(c=>{const k=c.questionPool.length;c.questionPool=c.questionPool.filter(q=>ids.includes(q.id));n+=k-c.questionPool.length;});return n;}", ids)
    if page_url != MAIN_URL and b'id="helpLink"' not in main_html:
        out['help'] = pg.evaluate("(()=>{const l=document.querySelectorAll('.home-header #helpLink');l.forEach(e=>e.remove());return l.length;})()")
    for name, js in SCREENS:
        pg.evaluate(js.replace('Y9_CHAPTERS?', "typeof Y9_CHAPTERS!=='undefined'?")); settle(pg, SCREEN_CAP, f'{page_url} {w}px {scheme} {name}'); pg.evaluate('window.scrollTo(0,0)'); settle(pg, SCREEN_CAP, f'{page_url} {w}px {scheme} {name} scroll')
        out[name] = pg.screenshot(full_page=True, animations='disabled')
    ctx.close(); return out
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            main = grab(b, MAIN_URL, w, hgt, scheme); mo = [c.split(':')[0] for c in main['chips']]; here = grab(b, url, w, hgt, scheme, mo, main['ids'])
            ok(here['removed'] in (0, 59), f'{dev}/{scheme}: the questions left out of this page\'s Year 9 pools for the pixel comparison are the new ones: {here["removed"]} (59 in the Year 9 additions, 0 once merged)')
            if 'help' in here: ok(here['help'] == 1, f'{dev}/{scheme}: the home page has one Help link more than main (taken off for the pixel comparison)')
            if here.get('reordered'):
                ids = [c.split(':')[0] for c in here['chips']]
                ok(sorted(here['chips']) == sorted(main['chips']) and ids == [c for c in YOUNGEST_FIRST if c in mo],
                   f'{dev}/{scheme}: the only picker change: main\'s chips ({", ".join(c.rsplit(":", 1)[0] for c in main["chips"])}), each with the same text, width and height, now in the order {", ".join(c.rsplit(":", 1)[0] for c in here["chips"])} (main\'s order set for the pixel comparison)')
            if here['extra']:
                ok(here['picker'][:len(main['picker'])] == main['picker'] and [x.split(':')[0] for x in here['picker'][len(main['picker']):]] == here['extra'],
                   f'{dev}/{scheme}: the picker is main\'s ({", ".join(main["picker"])}) plus {", ".join(here["picker"][len(main["picker"]):])} (switched off for the pixel comparison)')
            for name, _ in SCREENS:
                tries = 0
                while True:
                    A, B = Image.open(io.BytesIO(here[name])).convert('RGB'), Image.open(io.BytesIO(main[name])).convert('RGB')
                    d = ImageChops.difference(A, B) if A.size == B.size else None
                    same = d is not None and d.getbbox() is None
                    noise = d is not None and not same and max(hi for _, hi in d.getextrema()) <= 1
                    if same or not noise or tries >= RETAKES: break
                    tries += 1; main = grab(b, MAIN_URL, w, hgt, scheme); here = grab(b, url, w, hgt, scheme, mo, main['ids'])
                if not same:
                    A.save(os.path.join(shots, f'y9px-{dev}-{scheme}-{name}-here.png')); B.save(os.path.join(shots, f'y9px-{dev}-{scheme}-{name}-main.png'))
                ok(same, f'{dev}/{scheme}: Year 9 {name} is pixel-identical to main ({A.size[0]}×{A.size[1]})'
                   + (f' after {tries} retake(s): the first differed by 1 colour level only' if same and tries else '')
                   + ('' if same else f' — differs: {A.size} vs {B.size}, box {d.getbbox() if d is not None else "-"}'
                      + (f', by at most 1 level in all {tries + 1} tries' if noise else '')))
    b.close()
ok(not TIMEOUTS, 'every screenshot was taken in its ready state (fonts loaded, sign-in area final)' + ('' if not TIMEOUTS else ' — upper limit reached: ' + '; '.join(TIMEOUTS)))
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
