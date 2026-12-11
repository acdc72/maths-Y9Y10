"""Year 9 looks exactly as on main (Phase 2a, docs/marking-2a.md): the home page, a practice set (chapter 1, the same
questions on both pages: Math.random is seeded) and Me are screenshot on this page and on origin/main's index.html (served
at the same address by Playwright, so both load the same files) on 320 px, iPhone, iPad and laptop, light and dark; every
pair must be pixel-identical.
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
SEED = "(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648;};window.__reseed=n=>{s=n;};})()"
SCREENS = [('home', "goHome()"), ('practice', "__reseed(99);openChapter(Y9_CHAPTERS?Y9_CHAPTERS[0]:CHAPTERS[0]);switchTab('practice')"), ('me', "openMe()")]
DEVICES = [('phone320', 320, 640), ('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
def grab(b, page_url, w, hgt, scheme):
    ctx = b.new_context(viewport={'width': w, 'height': hgt}, color_scheme=scheme); ctx.add_init_script(SEED)
    ctx.route(MAIN_URL, lambda r: r.fulfill(status=200, body=main_html, content_type='text/html; charset=utf-8'))
    pg = ctx.new_page(); pg.goto(page_url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(700)
    out = {}
    for name, js in SCREENS:
        pg.evaluate(js.replace('Y9_CHAPTERS?', "typeof Y9_CHAPTERS!=='undefined'?")); pg.wait_for_timeout(300); pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(100)
        out[name] = pg.screenshot(full_page=True, animations='disabled')
    ctx.close(); return out
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, w, hgt in DEVICES:
        for scheme in ['light', 'dark']:
            here, main = grab(b, url, w, hgt, scheme), grab(b, MAIN_URL, w, hgt, scheme)
            for name, _ in SCREENS:
                A, B = Image.open(io.BytesIO(here[name])).convert('RGB'), Image.open(io.BytesIO(main[name])).convert('RGB')
                same = A.size == B.size and ImageChops.difference(A, B).getbbox() is None
                if not same:
                    A.save(os.path.join(shots, f'y9px-{dev}-{scheme}-{name}-here.png')); B.save(os.path.join(shots, f'y9px-{dev}-{scheme}-{name}-main.png'))
                ok(same, f'{dev}/{scheme}: Year 9 {name} is pixel-identical to main ({A.size[0]}×{A.size[1]})' + ('' if same else f' — differs: {A.size} vs {B.size}, box {ImageChops.difference(A, B).getbbox() if A.size == B.size else "-"}'))
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
