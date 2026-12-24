"""Dead-link check for the YouTube links on the Summary cards. Needs the internet, so it is not in run-all.py: run it when a video is added or changed, and from time to time.

For every link in content/*.js and index.html it asks YouTube (oEmbed, no key, no personal data) if the video still exists, and compares its title (the part before ' | ') and channel with the card.
Usage: python tests/check_videos.py
"""
import glob, html, json, os, re, sys, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r'href="https://www\.youtube\.com/watch\?v=([\w-]{11})"[^>]*>.*?<b>(.*?)</b><small>(.*?) · [\d:]+ · optional', re.S)
good = total = links = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'content', '*.js'))) + [os.path.join(ROOT, 'index.html')]:
    text = open(f, encoding='utf-8').read().replace('\\"', '"')
    links += text.count('href="https://www.youtube.com/watch')
    for vid, title, channel in LINK.findall(text):
        total += 1; title = html.unescape(title)
        try:
            u = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://www.youtube.com/watch?v=' + vid, safe='')
            d = json.load(urllib.request.urlopen(u, timeout=20)); ok = d['title'].split(' | ')[0].strip() == title and d['author_name'] == channel
            why = '' if ok else ' | now: %s (%s)' % (d['title'], d['author_name'])
        except urllib.error.HTTPError as e: ok, why = False, ' | not available (HTTP %d)' % e.code
        except Exception as e: ok, why = False, ' | could not check: %s' % e
        good += ok; print(('PASS ' if ok else 'FAIL ') + os.path.basename(f), vid, title, '(%s)' % channel + why)
if links != total: print('FAIL %d link(s) do not have the usual form' % (links - total))
print('RESULT %d/%d' % (good, max(links, total)))
sys.exit(0 if total and good == total == links else 1)
