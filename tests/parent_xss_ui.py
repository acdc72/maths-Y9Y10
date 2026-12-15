"""Browser check: a (made-up) student puts an HTML payload in EVERY field of their own document (and of the OC mock
tests in their Years 5–6 course document, Phase 4a) and links a parent's email. The parent's prompt, Parent view (with its table), Refresh and Me panel must add 0 elements and run no script.
A fake Firebase is served in place of the Google scripts; nothing reaches the real project.
Usage: python parent_xss_ui.py [url]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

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

# The payload: breaks out of attributes, <title>, <text> and <svg>, and adds elements that would run script.
INIT = r"""window.__xss=0;window.__FB={user:{uid:'p1',displayName:'Test Parent',email:'parent.one@example.com',emailVerified:true},docs:null,build(){
  const X=`X"'></title></text></svg><img src=x onerror="window.__xss++"><x-pwn></x-pwn><svg onload="window.__xss++"></svg><script>window.__xss++</script>`;
  const T=sydneyDate(),d=n=>dayShift(T,n),qid=[...QBYID.keys()][0];
  const abRes=c=>c===19?{b:'T19-aaaaaaa',bOk:false,nOk:false,r:'Not finished',sk:X,[X]:X}:({b:'T'+c+'-aaaaaaa',bOk:c%2===0,n:'T'+c+'-bbbbbbb',nOk:false,r:c%2===0?'Secure':'Weak',sk:c%4===1?'geometry':X,[X]:X}),abParts={};
    for(const[p,chs]of Object.entries({1:[1,2,3,4,5],2:[6,7,8,9,11],3:[12,13,14,15],4:[16,17,18,19]}))abParts[p]={at:'2026-12-0'+p+'T01:00:00.000Z',un:X,res:Object.fromEntries(chs.map(c=>[c,abRes(c)])),[X]:X};
    const abilityTests=[X,{id:X,parts:X,seen:[X]},{id:'2026-11-01T00:00:00.000Z',parts:{1:{...abParts[1],res:{...abParts[1].res,1:{...abParts[1].res[1],r:X}}},3:{...abParts[3],res:{...abParts[3].res,12:{...abParts[3].res[12],r:'Strong'}}}},seen:[]},{id:'2026-12-01T00:00:00.000Z',parts:{...abParts,[X]:X,5:abParts[1]},seen:[X,'T1-aaaaaaa'],[X]:X},
      {id:'2026-12-05T00:00:00.000Z',parts:{1:{...abParts[1],at:'2026-12-06T00:00:00.000Z'},2:{at:'2026-12-06T00:00:00.000Z',un:3,res:{6:{b:X,n:X,sk:X}}}},seen:[]},{id:X+'2026-12-01T00:00:00.000Z',parts:abParts}];
  return{evil:{displayName:X,parentEmails:['parent.one@example.com',X],progress:{1:X,[X]:true},dailyGoal:X,goalFrom:X,goalSetAt:X,resetAt:X,
    history:{[T]:X,[d(-1)]:X,[d(-2)]:7,[X]:X},goalByDay:{[T]:X,[d(-2)]:X,[X]:X},
    scores:{1:{v:2,best:X,of:X,at:X},2:X,3:{v:2,legacy:X},[X]:{v:2,best:X,of:X}},
    mistakes:{[qid]:{ch:X,wrong:X,at:X,added:X,lastWrong:X,correctDays:[X]},[X]:{wrong:X}},mastered:{[qid]:X,[X]:X},disputesRemoved:{[X]:X},
    disputes:[{qid:X,ch:X,q:X,given:X,stored:X,alts:[X],at:X,day:X},X,{ch:1,q:X,given:X,stored:X,at:X}],abilityTests,courseIds:['s3',X]},
    'evil/courses/s3':{mockTests:[X,{id:X,startedAt:X,finishedAt:X,mode:X,secondsUsed:X,autoSubmitted:X,qids:X,answers:X,flagsCount:X,score:X,relaxed:X,[X]:X},
      {id:'mk-abcdef-123456',startedAt:'2026-12-14T00:00:00.000Z',finishedAt:'2026-12-14T00:40:00.000Z',mode:'timed',secondsUsed:2400,autoSubmitted:true,qids:Array(35).fill('s3-aaaaaaa'),answers:Array(35).fill('A'),flagsCount:3,score:20,relaxed:[]},
      {id:'mk-abcdef-777777',startedAt:X,finishedAt:'2026-12-15T00:30:00.000Z',mode:'untimed',secondsUsed:X,autoSubmitted:X,qids:Array(35).fill(X),answers:Array(35).fill(X),flagsCount:X,score:X,relaxed:[X],[X]:X}],progress:{[X]:X}}};}};"""

# Elements the payload would add, and script it would run.
# (a course content file the app loads itself, content/<course>.js, is not counted: the Years 5-6 course is read for the OC mock tests)
COUNT = "(()=>({added:document.querySelectorAll('img,x-pwn,svg[onload],[onerror]').length,scripts:[...document.scripts].filter(s=>!/\\/content\\/[a-z0-9]+\\.js(\\?|$)/.test(s.src)).length,xss:window.__xss}))()"

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, mobile in [('phone320', {'width': 320, 'height': 640}, True), ('laptop', {'width': 1366, 'height': 768}, False)]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme, is_mobile=mobile, has_touch=mobile)
            ctx.route('**/firebase-app-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=FAKE + COMPAT))
            ctx.route('**/firebase-auth-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=''))
            ctx.route('**/firebase-firestore-compat.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=''))
            ctx.add_init_script(INIT)
            pg = ctx.new_page(); errs = []; dialogs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(500)
            base = pg.evaluate(COUNT)
            def clean(step):
                c = pg.evaluate(COUNT)
                ok(c['added'] == base['added'] and c['scripts'] == base['scripts'] and c['xss'] == 0 and not dialogs,
                   f'{tag}: {step}: 0 injected elements, no script run (added {c["added"] - base["added"]}, scripts {c["scripts"] - base["scripts"]}, ran {c["xss"]})')
            inv = pg.locator('#parentInvite')
            if inv.count() and inv.is_visible():
                ok('A student named X"\'></title></text></svg><img' in inv.inner_text(), f'{tag}: the prompt shows the name as plain text')
                clean('the prompt')
                inv.get_by_role('button', name='Yes').click(); pg.wait_for_timeout(300)
            pg.click('#navParent'); pg.wait_for_timeout(400)
            ok(pg.locator('#phSummary').is_visible(), f'{tag}: the Parent view opened')
            clean('Parent view')
            ab = pg.locator('#phAbility')
            ok(ab.is_visible() and pg.locator('#phAbility tbody tr').count() == 18 and pg.locator('#phPlan li').count() == 18 and 'X"' not in ab.inner_text(),
               f'{tag}: Ability tests section shows the valid test (18 ratings, 18-chapter plan) and no payload text')
            sw = pg.evaluate("(()=>{const s=document.querySelector('#phAbility .ab-scroll');return s?[s.scrollWidth,s.clientWidth,document.documentElement.scrollWidth,innerWidth]:null})()")
            ok(sw and sw[2] <= sw[3], f'{tag}: the Ability tests table never widens the page (page {sw[2] if sw else "?"} / {sw[3] if sw else "?"} px)')
            # OC mock tests (Phase 4a): the Years 5–6 chip, then the list (cleaned, escaped)
            if pg.evaluate("typeof mkParentHtml==='function'"):
                pg.evaluate("pickParentCourse('s3')"); pg.wait_for_timeout(300)
                if pg.locator('#phMock').count() == 0: pg.evaluate('refreshStudent()'); pg.wait_for_timeout(800); pg.evaluate("pickParentCourse('s3')"); pg.wait_for_timeout(300)
                clean('Years 5–6 Parent view (OC mock tests)')
                rows = pg.evaluate("[...document.querySelectorAll('#phMockTable tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
                ok(len(rows) == 1 and pg.locator('#phMock').is_visible() and 'X"' not in pg.locator('#phMock').inner_text() and '20 / 35' in rows[0] and pg.evaluate("document.documentElement.scrollWidth<=innerWidth"),
                   f'{tag}: OC mock tests: only the valid attempt (20 / 35), no payload text, fits ({rows})')
                pg.evaluate("pickParentCourse('y9')"); pg.wait_for_timeout(200)
            # injected elements can cover the buttons: click from script so the steps still run and report
            for step, js in [('history table open', "document.querySelector('#phHistory details').open=true"),
                             ('after Refresh', 'refreshStudent()'), ("parent's Me panel", 'openMe()'), ('back on Home', 'goHome()')]:
                try: pg.evaluate(js); pg.wait_for_timeout(250); clean(step)
                except Exception as e: ok(False, f'{tag}: {step}: {str(e)[:120]}')
            w = pg.evaluate("__WRITES.filter(x=>x.id!=='p1'&&!x.id.startsWith('p1/')).map(x=>x.id)")
            ok(not w, f'{tag}: no write to the student document ({w})')
            ok(not errs, f'{tag}: no page errors' + (f' — {errs[:2]}' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
