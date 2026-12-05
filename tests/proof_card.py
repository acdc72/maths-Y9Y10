"""Proof cards: model proof, then I got it / Not yet self-marking. Usage: python proof_card.py [url] [screenshots_dir]"""
import sys
from playwright.sync_api import sync_playwright
import os
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
shots = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'screenshots')
os.makedirs(shots, exist_ok=True); shot = os.path.join(shots, 'iphone-light-proof.png')
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844}, color_scheme='light')
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(url); pg.wait_for_timeout(800)
    pg.evaluate("openChapter(CHAPTERS.find(c=>c.id===7))")
    # force a set that contains every proof question, then render it
    found = pg.evaluate("""()=>{const ch=CHAPTERS.find(c=>c.id===7);currentChapter=ch;const proofs=ch.questionPool.filter(isProof);
      currentQuestions=[...proofs,...ch.questionPool.filter(q=>!isProof(q)).slice(0,3)];scores={};buildQuestions();
      if(typeof switchTab==='function')try{switchTab('practice')}catch(e){};return proofs.length}""")
    pg.wait_for_timeout(300)
    r = {}
    r['proofs'] = found
    r['no_input_on_proof'] = pg.evaluate("!document.querySelector('#qc_0 input')")
    r['selfcheck_hidden'] = pg.evaluate("getComputedStyle(document.getElementById('qa_0')).display==='none'")
    pg.click('#hb_0'); pg.wait_for_timeout(150)
    r['model_shown'] = pg.evaluate("document.getElementById('qh_0').classList.contains('show')")
    r['selfcheck_shown'] = pg.evaluate("getComputedStyle(document.getElementById('qa_0')).display!=='none'")
    pg.click('#qa_0 .self-yes'); r['yes_counts'] = pg.evaluate("scores[0]===true && document.getElementById('qc_0').classList.contains('correct')")
    pg.click('#hb_1'); pg.click('#qa_1 .self-no'); r['no_counts'] = pg.evaluate("scores[1]===false && document.getElementById('qc_1').classList.contains('wrong')")
    pg.click('#qa_0 .self-no'); r['can_change'] = pg.evaluate("scores[0]===false")
    r['btn_heights'] = pg.evaluate("[...document.querySelectorAll('.proof-btn,.self-yes,.self-no')].map(e=>Math.round(e.getBoundingClientRect().height)).filter(h=>h>0)")
    r['hscroll'] = pg.evaluate("document.documentElement.scrollWidth>window.innerWidth")
    pg.click('#qa_0 .self-yes')
    pg.locator('#qc_0').scroll_into_view_if_needed(); pg.screenshot(path=shot, full_page=False)
    pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(200); pg.screenshot(path=shot.replace('light', 'dark'))
    r['errors'] = errs
    for k, v in r.items(): print(k, v)
    tests = [r['proofs'] >= 4, r['no_input_on_proof'], r['selfcheck_hidden'], r['model_shown'], r['selfcheck_shown'], r['yes_counts'], r['no_counts'], r['can_change'],
             bool(r['btn_heights']) and min(r['btn_heights']) >= 36, not r['hscroll'], not r['errors']]
    print(f'RESULT {sum(map(bool, tests))}/{len(tests)}')
    passed = all(tests)
    b.close()
sys.exit(0 if passed else 1)
