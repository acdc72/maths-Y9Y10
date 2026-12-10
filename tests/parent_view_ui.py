"""Browser checks for the parent link (Me panel) and the Parent view, with a fake Firebase served in place of the
Google scripts (made-up users and data; nothing reaches the real project). 320 and 390 px phones, iPad and laptop,
light and dark. Also checks the student's own home page is unchanged and the parent view never writes to a student.
Usage: python parent_view_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

# The fake Firebase (compat API subset the app uses). window.__FB is set by an init script before the page loads.
# the course layer reads users/{uid}/courses/{id} and writes with batch(): tests/fs-compat.js adds both to the fake
COMPAT = ';' + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fs-compat.js'), encoding='utf-8').read() + ';window.firebase.firestore=fsCompat(window.firebase.firestore);'
FAKE = r"""(function(){const F=window.__FB,clone=x=>x==null?x:JSON.parse(JSON.stringify(x));window.__WRITES=[];let cb=null;
  const docs=()=>F.docs||(F.docs=F.build());
  const ref=id=>({get:async()=>({exists:!!docs()[id],data:()=>clone(docs()[id])}),
    set:async(d,o)=>{window.__WRITES.push({id,keys:Object.keys(d),o:o||null});const D=docs();
      D[id]=o&&o.mergeFields?Object.assign({...(D[id]||{})},...o.mergeFields.map(f=>({[f]:clone(d[f])}))):o&&o.merge?{...(D[id]||{}),...clone(d)}:clone(d);}});
  window.firebase={initializeApp(){},
    auth:Object.assign(()=>({onAuthStateChanged(f){cb=f;setTimeout(()=>f(F.user),0);},signOut(){F.user=null;cb&&cb(null);},signInWithPopup:async()=>{}}),{GoogleAuthProvider:function(){}}),
    firestore:()=>({collection:c=>({doc:ref,where:(f,op,v)=>({get:async()=>({docs:Object.entries(docs()).filter(([,d])=>op==='array-contains'&&Array.isArray(d[f])&&d[f].includes(v)).map(([id,d])=>({id,data:()=>clone(d)}))})})})})};})();"""

# Made-up sample data, built inside the page (it needs the app's question IDs and Sydney date) the first time it is read.
INIT = r"""window.__FB={user:%s,docs:null,build(){const T=sydneyDate(),d=n=>dayShift(T,n),qs=[...QBYID.values()],pick=[];
  for(const ch of CHAPTERS)if(ch.id<=3)pick.push(...qs.filter(q=>q.ch===ch.id).slice(0,4));
  const mist={};pick.slice(0,12).forEach((q,i)=>{mist[q.id]={ch:q.ch,wrong:i+1,added:'2026-11-01T00:00:00Z',at:d(-i)+'T01:00:00Z',lastWrong:d(-i),correctDays:[]};});
  const hist={},gbd={};[[0,6,15],[-1,12,10],[-2,10,10],[-3,11,10],[-4,4,10],[-5,10,10],[-6,10,10],[-7,10,10],[-8,10,10],[-9,10,10]].forEach(([k,n,g])=>{hist[d(k)]=n;gbd[d(k)]=g;});
  return{s1:{displayName:'Test Student A',progress:{},history:{},parentEmails:[]},
    s2:{displayName:'Test Student B',parentEmails:['parent.two@example.com'],progress:{1:true,2:true,5:true},dailyGoal:15,
      scores:{1:{v:2,best:13,of:15,at:d(-2)+'T03:00:00Z'},2:11,5:{v:2,best:9,of:15,at:d(-40)+'T03:00:00Z',legacy:7}},history:hist,goalByDay:gbd,mistakes:mist,mastered:{},
      disputes:[{qid:pick[0].id,ch:pick[0].ch,q:'Made-up disputed question one',given:'x = 2',stored:'x = 3',alts:[],at:d(-3)+'T05:00:00Z',day:d(-3)},
                {qid:pick[1].id,ch:pick[1].ch,q:'Made-up disputed question two',given:'7',stored:'8',alts:['8.0'],at:d(-1)+'T05:00:00Z',day:d(-1)}]},
    s3:{displayName:'Test Student C',parentEmails:['parent.two@example.com'],progress:{4:true},history:{}}};}};"""
STUDENT = "{uid:'s1',displayName:'Test Student A',email:'student.a@example.com',emailVerified:true}"
PARENT = "{uid:'p2',displayName:'Test Parent',email:'Parent.Two@Example.com',emailVerified:true}"

NOSCROLL = "document.documentElement.scrollWidth<=document.documentElement.clientWidth+1"
NAV_ONE_LINE = "(()=>{const n=document.querySelector('.nav'),k=[...n.children].filter(e=>e.offsetParent);const t=k.map(e=>e.getBoundingClientRect());return n.scrollWidth<=n.clientWidth+1&&Math.max(...t.map(r=>r.bottom))-Math.min(...t.map(r=>r.top))<60})()"

def page(b, vp, scheme, user, mobile):
    ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=url.split('/maths')[0] if 'github.io' in url else url.rstrip('/'))
    ctx.route('**/firebase-app-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=FAKE + COMPAT))
    ctx.route('**/firebase-auth-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=''))
    ctx.route('**/firebase-firestore-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=''))
    ctx.add_init_script(INIT % user)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
    return ctx, pg, errs

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, mobile in [('phone320', {'width': 320, 'height': 640}, True), ('iphone', {'width': 390, 'height': 844}, True),
                            ('ipad', {'width': 820, 'height': 1180}, True), ('laptop', {'width': 1366, 'height': 768}, False)]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            # ---------- the student: home unchanged, link and unlink parents
            ctx, pg, errs = page(b, vp, scheme, STUDENT, mobile)
            ok(pg.locator('.chapter-card').count() == 18 and pg.locator('#todayBox .today-label').is_visible(), f'{tag}: student home page as before (18 chapters, Today box)')
            ok(pg.locator('#navParent').is_hidden(), f'{tag}: student sees no Parent view button')
            pg.click('#navMe'); pg.wait_for_timeout(150)
            box = pg.locator('#parentLinkBox')
            ok(box.is_visible() and 'Link a parent' in box.inner_text() and 'No parent linked yet.' in box.inner_text(), f'{tag}: Me panel has "Link a parent"')
            pg.fill('#parentEmailInput', 'Parent.One@Example.COM'); pg.click('#parentLinkBox button[type=submit]'); pg.wait_for_timeout(150)
            pg.fill('#parentEmailInput', 'parent.two@example.com'); pg.press('#parentEmailInput', 'Enter'); pg.wait_for_timeout(150)
            ok(pg.evaluate("JSON.stringify(__FB.docs.s1.parentEmails)") == '["parent.one@example.com","parent.two@example.com"]', f'{tag}: two parents linked, stored lower-case')
            ok(pg.locator('#parentEmailInput').count() == 0 and pg.locator('#parentLinkBox .parent-row').count() == 2, f'{tag}: at 2 parents the email box is hidden')
            ok(pg.evaluate(NOSCROLL), f'{tag}: Me panel has no sideways scroll')
            if scheme == 'light' or dev in ('phone320', 'laptop'): box.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-parent-link.png'))
            pg.click('#parentLinkBox .parent-row >> nth=0 >> button'); pg.wait_for_timeout(150)
            ok(pg.evaluate("JSON.stringify(__FB.docs.s1.parentEmails)") == '["parent.two@example.com"]' and pg.locator('#parentEmailInput').is_visible(), f'{tag}: Remove unlinks a parent and shows the email box again')
            pg.fill('#parentEmailInput', 'student.a@example.com'); pg.press('#parentEmailInput', 'Enter'); pg.wait_for_timeout(100)
            ok('own email' in pg.inner_text('#parentMsg'), f'{tag}: own email refused with a message')
            ok(pg.evaluate("__FB.docs.s1.displayName") == 'Test Student A', f'{tag}: display name stored at sign-in')
            ok(not errs, f'{tag}: no page errors (student)' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()

            # ---------- the parent
            ctx, pg, errs = page(b, vp, scheme, PARENT, mobile)
            pg.wait_for_timeout(200)
            inv = pg.locator('#parentInvite')
            ok(inv.is_visible() and 'A student named Test Student B linked your account. Show their progress?' in inv.inner_text() and pg.locator('#navParent').is_hidden(),
               f'{tag}: prompt for the first new student, no Parent view before accepting')
            ok(pg.evaluate(NOSCROLL), f'{tag}: the prompt has no sideways scroll')
            if scheme == 'light' or dev in ('phone320', 'laptop'): inv.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-parent-invite.png'))
            inv.get_by_role('button', name='Yes').click(); pg.wait_for_timeout(200)
            ok('Test Student C' in inv.inner_text() and pg.locator('#navParent').is_visible(), f'{tag}: Yes shows the Parent view button; the next prompt is for the second student')
            inv.get_by_role('button', name='No').click(); pg.wait_for_timeout(200)
            ok(inv.is_hidden() and pg.evaluate("JSON.stringify([__FB.docs.p2.parentAccepted,__FB.docs.p2.parentDeclined])") == '[["s2"],["s3"]]', f'{tag}: No hides that student; choices saved in the parent\'s own document')
            pg.click('#navParent'); pg.wait_for_timeout(250)
            ok(pg.locator('#parentView .ph-pick').count() == 0 and pg.locator('#parentView h3').first.inner_text().startswith('Parent view: Test Student B'), f'{tag}: only the accepted student is shown')
            pg.click('#navMe'); pg.wait_for_timeout(150)
            cb = pg.locator('#parentChoiceBox')
            ok(cb.is_visible() and 'Test Student C hidden' in cb.inner_text() and 'Test Student B shown' in cb.inner_text(), f'{tag}: parent\'s Me panel lists shown and hidden students')
            cb.get_by_role('button', name='Show').click(); pg.wait_for_timeout(200)
            ok('Test Student C shown' in cb.inner_text() and pg.evaluate("JSON.stringify(__FB.docs.p2.parentDeclined)") == '[]', f'{tag}: undo: Show brings the declined student back')
            ok(pg.evaluate(NOSCROLL), f'{tag}: parent\'s Me panel has no sideways scroll')
            ok(pg.locator('#navParent').is_visible(), f'{tag}: linked parent sees the Parent view button')
            ok(pg.evaluate(NAV_ONE_LINE), f'{tag}: nav stays on one line with the Parent view button')
            pg.click('#navParent'); pg.wait_for_timeout(250)
            ok(pg.locator('#parentView').is_visible() and pg.locator('#parentView h3').first.inner_text().startswith('Parent view: Test Student B'), f'{tag}: Parent view opens (students sorted by name)')
            chips = pg.locator('#parentView .ph-pick button')
            ok(chips.count() == 2, f'{tag}: a chooser for the 2 linked students')
            S = lambda i: pg.inner_text(f'#{i}')
            last = pg.evaluate("fmtDay(sydneyDate())")
            ok((S('phDone'), S('phToday'), S('phCur'), S('phBest'), S('phLast')) == ('3 / 18', '6 / 15', '3 days', '5 days', last),
               f"{tag}: summary 3 / 18, 6 / 15, 3 days, 5 days, {last} — got {(S('phDone'), S('phToday'), S('phCur'), S('phBest'), S('phLast'))}")
            bars = pg.evaluate("[...document.querySelectorAll('#phHistory rect.ph-bar')].map(r=>[r.dataset.n,r.classList.contains('met')])")
            ok(len(bars) == 10 and pg.locator('#phHistory line.ph-goal').count() == 30 and sum(1 for n, m in bars if m) == 8, f'{tag}: chart has 10 bars (8 met) and 30 goal marks — got {len(bars)} bars')
            ok(pg.evaluate("(()=>{const s=document.querySelector('#phHistory svg').getBoundingClientRect(),c=document.querySelector('#phHistory').getBoundingClientRect();return s.width>=Math.min(280,c.width-40)&&s.right<=c.right+1})()"), f'{tag}: chart fills its box and fits')
            ok(pg.evaluate("(()=>{const f=getComputedStyle(document.querySelector('#phHistory rect.ph-bar.met')).fill,n=getComputedStyle(document.querySelector('#phHistory rect.ph-bar:not(.met)')).fill;return f!==n})()"), f'{tag}: met and not-met bars have different colours')
            lbl = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#phHistory .ph-lbl')).fontSize)*document.querySelector('#phHistory svg').getBoundingClientRect().width/320")
            ok(lbl >= 9.5, f'{tag}: chart labels readable ({lbl:.1f} px)')
            pg.click('#phHistory summary'); ok(pg.locator('#phHistory table tbody tr').count() == 30, f'{tag}: the same 30 days as a table')
            ok(pg.locator('#phChapters .ph-ch').count() == 18 and 'Best 13 / 15' in S('phChapters') and pg.locator('#phChapters .ph-ch-score.old').inner_text() == 'Old score 11', f'{tag}: chapters: 18 rows, best score, old score greyed')
            ok(pg.evaluate("(()=>{const o=getComputedStyle(document.querySelector('.ph-ch-score.old')),n=getComputedStyle(document.querySelector('.ph-ch-score:not(.old):not(.none)'));return o.color!==n.color||o.opacity!==n.opacity})()"), f'{tag}: old score looks different (greyed)')
            ok('Review mistakes (12)' in S('phMistakes') and pg.locator('#phMistakes .ph-top li').count() == 10, f'{tag}: mistakes: 12, top 10 listed')
            ok('Disputed answers (2)' in S('phDisputes') and 'Made-up disputed question one' in S('phDisputes'), f'{tag}: disputes listed')
            pg.click('#phDisputes button'); pg.wait_for_timeout(150)
            ok('2 items' in pg.inner_text('#pCopyMsg') or pg.locator('#pCopyText').is_visible(), f'{tag}: Copy all copies (or shows) the disputes')
            ok(pg.locator('#phAbility').is_visible() and pg.locator('#phExams').is_visible(), f'{tag}: Ability tests and Exams placeholders')
            ok(pg.evaluate(NOSCROLL), f'{tag}: Parent view has no sideways scroll')
            pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-parent-view.png'), full_page=True)
            chips.nth(1).click(); pg.wait_for_timeout(200)
            ok(pg.locator('#parentView h3').first.inner_text().startswith('Parent view: Test Student C') and S('phDone') == '1 / 18', f'{tag}: choosing the other student shows their data')
            w = pg.evaluate("__WRITES.filter(x=>x.id!=='p2'&&!x.id.startsWith('p2/')).map(x=>x.id)")
            ok(not w, f'{tag}: no write to any student document (writes to: {w})')
            pg.click('#navBack'); pg.wait_for_timeout(100)
            ok(pg.locator('#homeView').is_visible() and pg.locator('.chapter-card').count() == 18, f'{tag}: Home works again after the parent view')
            ok(not errs, f'{tag}: no page errors (parent)' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
