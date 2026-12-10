"""Firestore emulator tests: starts the Firebase emulator and runs tests/rules/rules.test.js (the security rules), or
the script named first, with any further arguments: python rules_emulator.py migration.test.js ../index.html
(the course layer migration, docs/courses-design.md 2.2).

Needs: Node.js and Java 21 or later. The packages in tests/rules (the Firebase CLI firebase-tools,
@firebase/rules-unit-testing) are installed there on the first run (npm install); no global install is needed. The emulator uses a demo- project ID,
so it never touches the real Firebase project. Prints "RESULT <passed>/<total>" like the other suites.
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES_DIR = os.path.join(HERE, 'rules')
WORK = os.path.join(HERE, 'output', 'emulator')
PORT = 8085
os.makedirs(WORK, exist_ok=True)

def tool(name):
    p = shutil.which(name) or shutil.which(name + '.cmd')
    if not p:
        print(f'FAIL {name} not found (see tests/README.md, "Rules tests")\nRESULT 0/1'); sys.exit(1)
    return p

npm = tool('npm')

# the emulator needs Java 21+: if the default java is older, use a newer JDK from JAVA_HOME or a usual install folder
def java_major(exe):
    try:
        v = subprocess.run([exe, '-version'], capture_output=True, text=True).stderr.split('"')[1]
        return int(v.split('.')[0])
    except Exception:
        return 0
env = dict(os.environ)
if java_major(shutil.which('java') or 'java') < 21:
    import glob
    homes = [os.environ.get('JAVA_HOME', '')] + sorted(glob.glob(r'C:\Program Files\Eclipse Adoptium\jdk-*') + glob.glob(r'C:\Program Files\Java\jdk-*') + glob.glob('/usr/lib/jvm/*'), reverse=True)
    for h in homes:
        exe = os.path.join(h, 'bin', 'java.exe' if os.name == 'nt' else 'java')
        if h and os.path.exists(exe) and java_major(exe) >= 21:
            env['JAVA_HOME'] = h; env['PATH'] = os.path.join(h, 'bin') + os.pathsep + env['PATH']; break
    else:
        print('FAIL Java 21 or later is needed for the Firestore emulator\nRESULT 0/1'); sys.exit(1)
BIN = os.path.join(RULES_DIR, 'node_modules', '.bin', 'firebase.cmd' if os.name == 'nt' else 'firebase')
if not (os.path.exists(BIN) and os.path.isdir(os.path.join(RULES_DIR, 'node_modules', '@firebase', 'rules-unit-testing'))):
    subprocess.run([npm, 'install', '--no-audit', '--no-fund'], cwd=RULES_DIR, check=True, capture_output=True)
firebase = BIN

# a throw-away firebase.json for the emulator only (the real one stays out of the repo)
cfg = os.path.join(WORK, 'firebase.json')
json.dump({'firestore': {'rules': os.path.join(os.path.dirname(HERE), 'firestore.rules').replace('\\', '/')},
           'emulators': {'firestore': {'host': '127.0.0.1', 'port': PORT}, 'ui': {'enabled': False}, 'singleProjectMode': True}},
          open(cfg, 'w'))
script = sys.argv[1] if len(sys.argv) > 1 else 'rules.test.js'
test = os.path.join(RULES_DIR, script).replace('\\', '/')
extra = ''.join(' "' + os.path.abspath(a).replace('\\', '/') + '"' for a in sys.argv[2:])
p = subprocess.run([firebase, 'emulators:exec', '--only', 'firestore', '--project', 'demo-maths-rules', '--config', cfg,
                    f'node "{test}"{extra}'], cwd=WORK, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
out = p.stdout + p.stderr
lines = [l for l in out.splitlines() if l.startswith(('PASS ', 'FAIL ', 'RESULT '))]
if not any(l.startswith('RESULT ') for l in lines):
    print(out[-3000:]); print('FAIL the emulator did not run the tests\nRESULT 0/1'); sys.exit(1)
print('\n'.join(lines))
sys.exit(p.returncode)
