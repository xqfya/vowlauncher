"""Tests the launcher against made-up Microsoft, Mojang, Fabric and Modrinth
servers on this computer. Nothing real is contacted and no account is needed.

  python tests/launcher.py                 the checks (output in launcher/flow.out)
  python tests/launcher.py --bless         rewrites the expected output
  python tests/launcher.py --serve FOLDER  only the servers, for tests/launcher/window.vow"""
import hashlib, http.server, io, json, os, pathlib, shutil, struct, subprocess, sys, tempfile, threading, urllib.parse, zipfile, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
import find_vow
VOW = find_vow.find()
sys.stdout.reconfigure(encoding='utf-8')
mode, asked, renewed, files = 'ok', 0, 0, {}

def jar(entries, method=zipfile.ZIP_DEFLATED):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', method) as z:
        for n, d in entries.items(): z.writestr(zipfile.ZipInfo(n), d, method)
    return b.getvalue()

def add(path, data):
    data = data if isinstance(data, bytes) else json.dumps(data).encode()
    files[path] = data
    return {'url': base + path, 'sha1': hashlib.sha1(data).hexdigest(), 'size': len(data)}

def mod(id, name, version='1.0.0', jars={}, **more):
    j = {'schemaVersion': 1, 'id': id, 'name': name, 'version': version, 'jars': [{'file': n} for n in jars], **more}
    return jar({'fabric.mod.json': json.dumps(j), 'pad.txt': 'abc' * 5000, **jars})

def build(port, java):
    global base
    base = f'http://127.0.0.1:{port}'
    lib = add('/lib/a.jar', jar({'a.txt': 'a' * 100000}))
    old = add('/lib/asm.jar', b'old asm')
    nat = add('/lib/n.jar', jar({'win/x64/glfw.dll': os.urandom(5000) + b'z' * 70000, 'META-INF/x': 'no', 'plain.dll': 'stored'}))
    client = add('/client.jar', jar({'big.bin': b'game' * 700000}, zipfile.ZIP_STORED))
    objs = {}
    for i in range(300):
        d = b'asset %d' % (i % 290) * 300
        h = hashlib.sha1(d).hexdigest()
        files[f'/objects/{h[:2]}/{h}'] = d
        objs[f'minecraft/{i}'] = {'hash': h, 'size': len(d)}
    index = add('/index.json', {'objects': objs})
    log = add('/log.xml', b'<x/>')
    def version(id, path):
        return {'id': id, 'type': 'release', 'mainClass': 'net.minecraft.client.main.Main', 'assetIndex': {'id': '36', **index},
            'javaVersion': {'component': 'java-test'}, 'downloads': {'client': client},
            'logging': {'client': {'argument': '-Dlog=${path}', 'file': {'id': 'log.xml', **log}}},
            'arguments': {'game': ['--username', '${auth_player_name}', '--uuid', '${auth_uuid}', '--accessToken', '${auth_access_token}', '--gameDir', '${game_directory}', '--xuid', '${auth_xuid}', {'rules': [{'action': 'allow', 'features': {'is_demo_user': True}}], 'value': '--demo'}],
                'jvm': [{'rules': [{'action': 'allow', 'os': {'name': 'osx'}}], 'value': ['-XstartOnFirstThread']}, '-Dnatives=${natives_directory}', '-cp', '${classpath}']},
            'libraries': [{'name': 'x:a:1', 'downloads': {'artifact': {'path': path, **lib}}}, {'name': 'org.ow2.asm:asm:1', 'downloads': {'artifact': {'path': 'asm/old.jar', **old}}},
                {'name': 'x:mac:1', 'rules': [{'action': 'allow', 'os': {'name': 'osx'}}], 'downloads': {'artifact': {'path': 'x/mac.jar', **lib}}},
                {'name': 'x:n:1', 'natives': {'windows': 'natives-windows'}, 'downloads': {'classifiers': {'natives-windows': {'path': 'x/n.jar', **nat}}}}]}
    v = add('/26.4.1.json', version('26.4.1', 'x/a/1/a-1.jar'))
    e = add('/evil.json', version('evil', '../../../evil.jar'))
    when = '2026-12-17T14:36:40+00:00'
    add('/list.json', {'versions': [{'id': '26.4.1', 'type': 'release', 'releaseTime': when, **v}, {'id': 'evil', 'type': 'release', 'releaseTime': when, **e}, {'id': 'snap', 'type': 'snapshot', 'releaseTime': when, **v}]
        + [{'id': f'1.{n}', 'type': 'release', 'releaseTime': when, **v} for n in range(21, 13, -1)] + [{'id': '1.8', 'type': 'release', 'releaseTime': '2014-09-02', **v}]})
    javaw = add('/javaw.exe', java)
    m = add('/javafiles.json', {'files': {'bin': {'type': 'directory'}, 'bin/javaw.exe': {'type': 'file', 'downloads': {'raw': javaw}}}})
    add('/java.json', {'windows-x64': {'java-test': [{'manifest': m}]}})
    add('/fabric/v2/versions/loader/26.4.1', [{'loader': {'version': '0.21.0-beta', 'stable': False}}, {'loader': {'version': '0.20.1', 'stable': True}}])
    asm = add('/maven/org/ow2/asm/asm/9/asm-9.jar', b'new asm')
    add('/maven/net/fabricmc/fabric-loader/0.20.1/fabric-loader-0.20.1.jar', b'loader')
    add('/fabric/v2/versions/loader/26.4.1/0.20.1/profile/json', {'mainClass': 'net.fabricmc.loader.impl.launch.knot.KnotClient', 'arguments': {'jvm': ['-DFabricMcEmu= net.minecraft.client.main.Main '], 'game': []},
        'libraries': [{'name': 'org.ow2.asm:asm:9', 'url': base + '/maven/', 'sha1': asm['sha1'], 'size': asm['size']}, {'name': 'net.fabricmc:fabric-loader:0.20.1', 'url': base + '/maven/'}]})
    # A skin: brown hair over a tan face with blue eyes.
    rows = b''.join(b'\0' + b''.join(bytes([90, 60, 40, 255] if y < 10 else [60, 90, 200, 255] if y == 12 and x in (10, 13) else [220, 170, 130, 255]) if x < 32 else bytes(4) for x in range(64)) for y in range(64))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    add('/skin.png', b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 64, 64, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))
    inner = mod('inner', 'Inner', '3.1')
    a = add('/m/a.jar', mod('sodium', 'Sodium\nTwo', '0.9.0+mc26.4.1', {'META-INF/jars/inner.jar': inner}, depends={'minecraft': ['26.4', '26.4.x'], 'fabricloader': '>=0.16', 'java': '>=21', 'lib': '>=1.0', 'inner': '^3.0'}))
    l = add('/m/lib.jar', mod('lib', 'Library', '1.2.0', breaks={'sodium': '<0.5'}, provides=['oldlib']))
    def ver(f, name, deps=[]): return [{'version_type': 'beta', 'files': []}, {'version_type': 'release', 'dependencies': deps, 'files': [{'primary': True, 'filename': name, 'url': f['url'], 'size': f['size'], 'hashes': {'sha1': f['sha1']}}]}]
    add('/modrinth/v2/project/AAA/version', ver(a, 'sodium-0.9.jar', [{'dependency_type': 'required', 'project_id': 'LLL'}, {'dependency_type': 'optional', 'project_id': 'OPT'}]))
    add('/modrinth/v2/project/LLL/version', ver(l, 'lib-1.jar'))
    add('/modrinth/v2/project/EVIL/version', ver(a, '../../evil.jar'))
    add('/modrinth/v2/project/NONE/version', [])
    hits = [{'project_id': p, 'title': t, 'description': d, 'author': 'someone', 'downloads': 1234567, 'color': c} for p, t, d, c in [
        ('AAA', 'Sodium', 'The fastest and most compatible rendering optimization mod for Minecraft.', 0x3fa36b), ('LLL', 'Library', 'Common hooks that other mods use.', 0xb08a4f), ('CCC', 'Énergie', 'A longer description that keeps going well past the end of the row so that it has to be cut off somewhere sensible, and then some more.', 0x7a4fb0)]
        + [(f'X{i}', f'Mod number {i}', 'Another mod.', 0x335577 + i * 4000) for i in range(12)]]
    add('/modrinth/v2/search', {'hits': hits})

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def reply(self, status, data=b''):
        if not isinstance(data, bytes): data = json.dumps(data).encode()
        self.send_response(status); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        global mode, asked
        p = urllib.parse.urlsplit(self.path); path = urllib.parse.unquote(p.path)
        if path == '/set': mode, asked = p.query, 0; return self.reply(200)
        if path.startswith('/mc/') and self.headers['Authorization'] != 'Bearer mc-token': return self.reply(401)
        if path == '/mc/entitlements/mcstore':
            return self.reply(500 if mode == 'servererror' else 200, {'items': [] if mode == 'notowner' else [{'name': 'product_minecraft'}, {'name': 'game_minecraft'}]})
        if path == '/mc/minecraft/profile':
            if mode == 'noprofile': return self.reply(404, {})
            return self.reply(200, {'id': '0123456789abcdef0123456789abcdef', 'name': 'TestPlayer', 'skins': [{'state': 'INACTIVE', 'url': 'no'}, {'state': 'ACTIVE', 'url': base + '/skin.png'}]})
        d = files.get(path)
        if d is None: return self.reply(404)
        if mode == 'corrupt' and path == '/client.jar': d = d[:-1] + b'?'
        self.reply(200, d)
    def do_POST(self):
        global asked, renewed
        body = self.rfile.read(int(self.headers['Content-Length'])).decode()
        q = dict(urllib.parse.parse_qsl(body)) if self.path.startswith('/ms') else json.loads(body)
        if self.path == '/ms/devicecode':
            if mode == 'badclient': return self.reply(400, {'error': 'unauthorized_client'})
            assert q['scope'] == 'XboxLive.signin offline_access'
            return self.reply(200, {'device_code': 'dev&code', 'user_code': 'ABCD-1234', 'verification_uri': 'https://www.microsoft.com/link', 'interval': 1, 'expires_in': 900})
        if self.path == '/ms/token':
            asked += 1
            if q['grant_type'] == 'refresh_token':
                if mode == 'ended' or not q['refresh_token'].startswith('refresh-'): return self.reply(400, {'error': 'invalid_grant'})
            else:
                assert q['device_code'] == 'dev&code'
                if mode == 'declined': return self.reply(400, {'error': 'authorization_declined'})
                if asked < 2 or mode == 'waiting': return self.reply(400, {'error': 'authorization_pending'})
            renewed += 1
            return self.reply(200, {'access_token': 'ms-token', 'refresh_token': f'refresh-{renewed}'})
        if self.path == '/xbox':
            assert q['Properties']['RpsTicket'] == 'd=ms-token' and q['RelyingParty'] == 'http://auth.xboxlive.com'
            return self.reply(200, {'Token': 'xbl-token', 'DisplayClaims': {'xui': [{'uhs': 'hash'}]}})
        if self.path == '/xsts':
            assert q['Properties'] == {'SandboxId': 'RETAIL', 'UserTokens': ['xbl-token']} and q['RelyingParty'] == 'rp://api.minecraftservices.com/'
            err = {'noxbox': 2148916233, 'child': 2148916238}.get(mode)
            if err: return self.reply(401, {'XErr': err})
            return self.reply(200, {'Token': 'xsts-token', 'DisplayClaims': {'xui': [{'uhs': 'hash'}]}})
        if self.path == '/mc/authentication/login_with_xbox':
            assert q['identityToken'] == 'XBL3.0 x=hash;xsts-token'
            if mode == 'unapproved': return self.reply(403, {'errorMessage': 'Invalid app registration'})
            return self.reply(200, {'access_token': 'mc-token', 'expires_in': 86400})
        self.reply(404)

def compile(name, folder):
    r = subprocess.run([VOW, '--track-memory', 'build', str(ROOT / f'tests/launcher/{name}.vow'), '-o', f'{folder}/{name}.exe'], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: sys.exit(r.stdout + r.stderr)
    return f'{folder}/{name}.exe'

class Server(http.server.ThreadingHTTPServer):
    def handle_error(self, *a):
        # Connections that the program drops when it ends are expected.
        if not isinstance(sys.exc_info()[1], ConnectionError): super().handle_error(*a)

def serve(folder):
    server = Server(('127.0.0.1', 0), Handler)
    build(server.server_port, open(compile('java', folder), 'rb').read())
    return server

if __name__ == '__main__':
    if '--serve' in sys.argv:
        folder = sys.argv[-1]
        s = serve(folder)
        open(f'{folder}/port', 'w').write(str(s.server_port))
        s.serve_forever()
    folder = tempfile.mkdtemp(prefix='vow-launcher-').replace('\\', '/')
    try:
        s = serve(folder)
        # An ordinary Minecraft folder: old mods, a new one, one with a picture, and one that is no mod.
        os.makedirs(f'{folder}/minecraft/mods')
        old = {'depends': {'minecraft': '~1.21.11'}}
        for name, data in {'a.jar': mod('a', 'A', **old), 'b.jar': mod('b', 'B', **old, icon={'16': 'small.png', '64': './big.png'}, jars={'small.png': 'SMALL', 'big.png': 'BIG'}),
                           'new.jar': mod('new', 'New', depends={'minecraft': '>=26'}), 'any.jar': mod('any', 'Any', icon='missing.png'), 'forge.jar': jar({'mcmod.info': '[]'})}.items():
            open(f'{folder}/minecraft/mods/{name}', 'wb').write(data)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        r = subprocess.run([compile('flow', folder)], capture_output=True, text=True, encoding='utf-8', timeout=100, env={**os.environ, 'VOW_TEST_PORT': str(s.server_port), 'VOW_TEST_ROOT': folder})
        got = r.stdout.replace(folder, 'TEMP').replace(str(s.server_port), 'PORT')
        gold = ROOT / 'tests/launcher/flow.out'
        if '--bless' in sys.argv: gold.write_text(got, encoding='utf-8', newline='\n')
        if r.returncode: sys.exit(got[-3000:] + r.stderr)
        want = gold.read_text(encoding='utf-8')
        if got != want:
            import difflib
            sys.exit('\n'.join(difflib.unified_diff(want.split('\n'), got.split('\n'), 'expected', 'got', lineterm='')))
        print('launcher: all checks pass, no leaks')
    finally:
        shutil.rmtree(folder, ignore_errors=True)
