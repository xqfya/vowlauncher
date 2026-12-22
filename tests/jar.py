"""Tests the jar-to-Vow converter.

  python tests/jar.py               converts tests/jar/Main.java's classes and
                                    checks that Java and Vow print the same
  python tests/jar.py a.jar mods    also converts these jars and folders of jars,
                                    and checks that what comes out is valid Vow"""
import concurrent.futures, glob, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
import find_vow
VOW = find_vow.find()
sys.stdout.reconfigure(encoding='utf-8')
def run(*a, **k): return subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=100, **k)

def jdk():
    for d in sorted(glob.glob('C:/Program Files/Eclipse Adoptium/jdk-2*'), reverse=True) + sorted(glob.glob('C:/Program Files/Java/jdk-2*'), reverse=True):
        if d and os.path.exists(d + '/bin/javac.exe'): return d + '/bin/'
    sys.exit('needs a JDK, 17 or later')

folder = tempfile.mkdtemp(prefix='vow-jar-').replace('\\', '/')
try:
    tool = f'{folder}/jar2vow.exe'
    r = run(VOW, '--track-memory', 'build', ROOT / 'jar/main.vow', '-o', tool)
    if r.returncode: sys.exit(r.stdout + r.stderr)
    java = jdk()
    r = run(java + 'javac', '-encoding', 'UTF-8', '-d', f'{folder}/classes', ROOT / 'tests/jar/Main.java')
    if r.returncode: sys.exit(r.stderr)
    with zipfile.ZipFile(f'{folder}/main.jar', 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(f'{folder}/classes')): z.write(f'{folder}/classes/{f}', f)
    want = run(java + 'java', '-Dstdout.encoding=UTF-8', '-Dsun.stdout.encoding=UTF-8', '-cp', f'{folder}/main.jar', 'Main').stdout.replace('\r\n', '\n')
    r = run(tool, f'{folder}/main.jar', f'{folder}/out')
    print(r.stdout.strip(), r.stderr)
    if r.returncode: sys.exit(1)
    r = run(VOW, '--track-memory', 'run', f'{folder}/out/mod.vow')
    # The last line uses a lambda: Vow has to stop there and say so.
    lines = want.split('\n')[:-2]
    if r.stdout.split('\n')[:-1] != lines or 'a lambda' not in r.stderr:
        got = r.stdout.split('\n')
        for i, l in enumerate(lines):
            if i >= len(got) or got[i] != l: print(f'line {i + 1}\n  Java {l}\n  Vow  {got[i] if i < len(got) else "(none)"}')
        shutil.copytree(f'{folder}/out', ROOT / 'target/jar-failed', dirs_exist_ok=True)
        sys.exit(r.stderr[:3000])
    print(f'jar: Java and Vow print the same {len(lines)} lines')

    def one(p):
        out = f'{folder}/{re.sub("[^A-Za-z0-9]", "_", os.path.basename(p))}'
        a = run(tool, p, out)
        b = run(VOW, 'check', f'{out}/mod.vow') if a.returncode == 0 else a
        return os.path.basename(p), a.stdout.strip() or a.stderr.strip(), a.returncode == 0 and b.stdout.strip() == 'ok', (b.stdout + b.stderr)[:700]
    bad = 0
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for name, text, ok, why in pool.map(one, [f for a in sys.argv[1:] for f in (sorted(glob.glob(a + '/*.jar')) if os.path.isdir(a) else [a])]):
            print('ok ' if ok else 'BAD', name, text, '' if ok else why); bad += not ok
    sys.exit(bad > 0)
finally:
    shutil.rmtree(folder, ignore_errors=True)
