"""Browser checks for "no cloud write before a successful sync" (docs/courses-design.md 2.12) on iPhone, iPad and laptop,
light and dark, with a fake Firebase whose reads fail while it is "offline" (made-up student, test data only):
signed in but not synced, the Me panel shows the one status line (on screen, no sideways scroll), a save writes nothing
to the cloud and goes to localStorage; the window "online" event syncs (cloud + local, the status line gone).
Usage: python sync_status_ui.py [url] [screenshots_dir]"""
import ast, os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

# the fake Firebase and sample data of parent_view_ui.py; reads reject while window.__FB.offline is true
src = open(os.path.join(HERE, 'parent_view_ui.py'), encoding='utf-8').read()
V = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('FAKE', 'INIT')}
FAKE = V['FAKE'].replace("const ref=id=>({get:async()=>({", "const ref=id=>({get:async()=>{if(F.offline)throw new Error('Failed to get document because the client is offline.');return{", 1) \
                .replace("data:()=>clone(docs()[id])}),", "data:()=>clone(docs()[id])};},", 1)
assert 'F.offline' in FAKE and FAKE.count('};},') >= 1
FAKE += ';' + open(os.path.join(HERE, 'fs-compat.js'), encoding='utf-8').read() + ';window.firebase.firestore=fsCompat(window.firebase.firestore);'
STUDENT = "{uid:'s2',displayName:'Test Student B',email:'student.b@example.com'}"
INIT = (V['INIT'] % STUDENT) + ';window.__FB.offline=true;'
WAIT = 'Not synced yet. Your answers are saved on this device and will be synced when you are back online.'
STATE = """()=>{const s=document.getElementById('syncStatus'),r=s&&s.getBoundingClientRect();return{text:s?s.textContent:null,
  inside:!!r&&r.left>=0&&r.right<=window.innerWidth&&r.height>0,role:s&&s.getAttribute('role'),scroll:document.documentElement.scrollWidth>window.innerWidth,
  writes:window.__WRITES.length,cloudY9:((window.__FB.docs||{})['s2/courses/y9']||{}).progress||null,legacy:((window.__FB.docs||{}).s2||{}).progress||null,
  local:JSON.parse(localStorage.getItem('y9progress')||'{}')}}"""
DEVICES = [('iphone', 390, 844), ('ipad', 820, 1180), ('laptop', 1366, 768)]
with sync_playwright() as p:
    b = p.chromium.launch()
    has = None
    for dev, w, h in DEVICES:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme, timezone_id='Australia/Sydney')
            ctx.add_init_script(INIT)
            ctx.route('**/firebase-app-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=FAKE))
            ctx.route('**/firebase-*-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body='') if 'app-compat' not in r.request.url else r.fallback())
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'Could not load progress' not in m.text and errs.append(m.text))
            pg.goto(url); pg.wait_for_timeout(700)
            if has is None:
                has = pg.evaluate("typeof COURSES!=='undefined'")
                if not has:  # --live tests main, which has no course layer (and no sync guard) yet
                    ok(True, 'this page has no course layer yet (main before Phase 0b): nothing to check'); ctx.close(); break
            pg.evaluate('openMe()'); pg.wait_for_timeout(200); s = pg.evaluate(STATE)
            ok(s['text'] == WAIT and s['inside'] and s['role'] == 'status' and not s['scroll'], f'{tag}: not synced: the Me panel shows the status line, on screen, no sideways scroll')
            if dev == 'iphone': pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-not-synced.png'))
            pg.evaluate('progress[9]=true;saveProgress()'); pg.wait_for_timeout(150); s = pg.evaluate(STATE)
            ok(s['writes'] == 0 and s['local'].get('9') is True and s['cloudY9'] is None and '9' not in (s['legacy'] or {}), f'{tag}: not synced: a save writes nothing to the cloud, it goes to localStorage')
            pg.evaluate("window.__FB.offline=false;window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(500); s = pg.evaluate(STATE)
            union = lambda d: bool(d) and all(d.get(k) for k in ['1', '2', '5', '9'])
            ok(s['text'] is None and union(s['cloudY9']) and union(s['legacy']), f'{tag}: "online": synced, cloud + local in courses/y9 and the legacy fields, the status line gone')
            ok(not errs, f'{tag}: no page errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
        if has is False: break
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
