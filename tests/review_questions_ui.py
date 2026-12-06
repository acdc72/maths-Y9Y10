"""Browser checks for feature/review-chapter-questions: the home notes for Ch 10 and Ch 20, the "Ch 10 review" /
"Ch 20 review" label on question cards, answering one, and the review proof card. iPhone (320 and 390 wide), iPad and
laptop, light and dark.
Usage: python review_questions_ui.py [url] [screenshots_dir]"""
import os, sys
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True)
NOTE10 = 'Ch 10 (Review and problem-solving) has no page of its own. Its questions are mixed into Ch 1–9, marked “Ch 10 review”.'
NOTE20 = 'Ch 20 (Review and problem-solving) has no page of its own. Its questions are mixed into Ch 11–19, marked “Ch 20 review”.'
res = []
def ok(c, m):
    res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + m)

# Put one review question and one normal question of a chapter into the Practice tab.
SET = """(([id,proof])=>{const ch=CHAPTERS.find(c=>c.id===id);openChapter(ch);switchTab('practice');
  const r=ch.questionPool.find(q=>q.rv&&!!isProof(q)===proof),o=ch.questionPool.find(q=>!q.rv&&!isProof(q));
  currentQuestions=[r,o];buildQuestions();return r.a;})"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp in [('iphone-se', {'width': 320, 'height': 640}), ('iphone', {'width': 390, 'height': 844}),
                    ('ipad', {'width': 820, 'height': 1180}), ('laptop', {'width': 1366, 'height': 768})]:
        for scheme in ['light', 'dark']:
            tag = f'{dev}/{scheme}'
            ctx = b.new_context(viewport=vp, color_scheme=scheme); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(500)

            notes = pg.evaluate("""[...document.querySelectorAll('#chapterGrid .ch-note')].map(n=>({text:n.textContent,
              prev:n.previousElementSibling&&n.previousElementSibling.querySelector('.card-num').textContent,
              next:n.nextElementSibling&&n.nextElementSibling.querySelector('.card-num').textContent,
              full:Math.abs(n.getBoundingClientRect().width-document.getElementById('chapterGrid').getBoundingClientRect().width)<2,
              visible:n.getBoundingClientRect().height>0}))""")
            ok(len(notes) == 2, f'{tag}: two notes on the home page')
            n10 = next((n for n in notes if n['text'] == NOTE10), None); n20 = next((n for n in notes if n['text'] == NOTE20), None)
            ok(n10 and n10['prev'] == 'Ch 9' and n10['next'] == 'Ch 11' and n10['full'] and n10['visible'], f'{tag}: Ch 10 note between Ch 9 and Ch 11, full width')
            ok(n20 and n20['prev'] == 'Ch 19' and n20['next'] is None and n20['full'] and n20['visible'], f'{tag}: Ch 20 note after Ch 19, full width')
            if dev in ('iphone-se', 'laptop'):
                pg.locator('#chapterGrid .ch-note').last.scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-review-notes.png'))

            # A Ch 10 question card: label, answer it right
            ans = pg.evaluate(SET, [3, False]); pg.wait_for_timeout(150)
            labels = pg.eval_on_selector_all('#tabPractice .q-num', 'els=>els.map(e=>e.textContent)')
            ok(labels[0].endswith('· Ch 10 review') and 'review' not in labels[1], f'{tag}: Ch 3 review card labelled “Ch 10 review”, the other card not')
            fits = pg.evaluate("(()=>{const e=document.querySelector('#tabPractice .q-num'),c=document.getElementById('qc_0');return e.scrollWidth<=c.clientWidth})()")
            ok(fits, f'{tag}: the label fits inside the card')
            pg.fill('#qi_0', ans); pg.click('#qc_0 .q-submit'); pg.wait_for_timeout(150)
            ok(pg.inner_text('#qf_0').strip() == '✅ Correct!', f'{tag}: the review question marks a right answer correct')
            pg.fill('#qi_1', '999'); pg.click('#qc_1 .q-submit'); pg.wait_for_timeout(150)
            ok('Not quite' in pg.inner_text('#qf_1'), f'{tag}: a wrong answer is still wrong')
            if dev in ('iphone-se', 'laptop'): pg.screenshot(path=os.path.join(shots, f'{dev}-{scheme}-review-card.png'))

            # A Ch 20 card and the review proof card
            pg.evaluate(SET, [16, False]); pg.wait_for_timeout(150)
            ok(pg.eval_on_selector_all('#tabPractice .q-num', 'els=>els[0].textContent').endswith('· Ch 20 review'), f'{tag}: Ch 16 review card labelled “Ch 20 review”')
            pg.evaluate(SET, [7, True]); pg.wait_for_timeout(150)
            ok('· Ch 10 review · Proof' in pg.eval_on_selector_all('#tabPractice .q-num', 'els=>els[0].textContent'), f'{tag}: Ch 7 review proof card labelled')

            ok(pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), f'{tag}: no sideways scroll')
            ok(not errs, f'{tag}: no console errors' + (f' ({errs[:2]})' if errs else ''))
            ctx.close()
    b.close()
print(f'RESULT {sum(res)}/{len(res)}')
sys.exit(0 if all(res) else 1)
