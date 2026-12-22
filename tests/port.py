"""Tests the mod converter in port/, which is Horizon's rewritten in Vow.

  python tests/port.py            converts a set of odd jars and compares all it
                                  writes with tests/port.json
  python tests/port.py --bless    writes tests/port.json again
  python tests/port.py --horizon horizon-port-pack.exe [jars]
                                  compares with Horizon's own converter instead,
                                  file by file, on these jars too
"""
import hashlib, json, os, re, subprocess, sys, tempfile, zipfile
import find_vow
from concurrent.futures import ThreadPoolExecutor

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
top = tempfile.mkdtemp(prefix='vow-port-').replace('\\', '/')
os.mkdir(top + '/jars')

def mk(n, fs):
    with zipfile.ZipFile(f'{top}/jars/{n}.jar', 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in fs.items(): z.writestr(k, v if isinstance(v, (str, bytes)) else json.dumps(v))

R=lambda ns,i='stone':{"type":"minecraft:crafting_shapeless","ingredients":[{"item":"minecraft:"+i},{"tag":"c:x"}],"result":{"id":ns+":a","count":2}}
base=lambda ns:{f'data/{ns}/recipe/a.json':R(ns),f'assets/{ns}/models/item/a.json':{"parent":"item/generated","textures":{"layer0":ns+":item/a"}},f'assets/{ns}/textures/item/a.png':b'\x89PNG1234',f'data/{ns}/loot_table/blocks/a.json':{"type":"minecraft:block","pools":[{"rolls":1,"entries":[{"type":"minecraft:item","name":ns+":a"}]}]}}
mk('fabric',{'fabric.mod.json':{"schemaVersion":1,"id":"fab-mod","version":"2.0.0+1.21","name":"Fab \"q\" 'x'","license":["MIT","Apache-2.0"],"depends":{"minecraft":">=1.21","fabric-api":"*"}},**base('fab-mod')})
mk('fabnl',{'fabric.mod.json':'{"schemaVersion":1,"id":"nl","version":"1","name":"a\nb","license":{"name":"X"},"depends":{}}',**base('nl')})
mk('quilt',{'quilt.mod.json':{"schema_version":1,"quilt_loader":{"id":"q","version":"1"}},**base('q')})
mk('mcmod',{'mcmod.info':'[{"modid":"old","name":"Old","version":"${version}","mcversion":"1.12"}]',**base('old')})
mk('none',{'pack.mcmeta':'{}',**base('none')}); mk('Bad Name-1.0',base('x')); mk('empty',{'a.txt':'hi'})
T='modLoader="javafml"\nlicense=\'\'\'All\nrights\'\'\'\n[[mods]]\nmodId="%s"\nversion="%s"\ndescription=\'\'\'x\ny\'\'\'\n[[dependencies."%s"]]\nmodId = "neoforge" # c\nversionRange="[21,)"\n[[dependencies.%s]]\nmodId="lib"\ntype="optional"\n'
t=lambda i,v='1.0.0':{'META-INF/neoforge.mods.toml':T%(i,v,i,i)}
ex={**t('m'),**base('m')}
ex.update({'data/m/recipe/c.json':b'\xef\xbb\xbf// hi\n{"type":"minecraft:smelting","ingredient":"minecraft:dirt",/* x */"result":"m:a","experience":0.1,"cookingtime":200}','data/m/recipe/bad.json':'{"a":}','data/m/recipe/cond.json':{**R('m'),"neoforge:conditions":[{"type":"neoforge:mod_loaded","modid":"zz"}]},
'data/m/recipe/cond2.json':{**R('m'),"neoforge:conditions":[{"type":"neoforge:not","value":{"type":"neoforge:mod_loaded","modid":"zz"}}]},'data/m/recipe/missing.json':R('m:none'.split(':')[0]) | {"result":{"id":"m:gone"}},
'data/m/recipe/mill.json':{"type":"m:milling","ingredients":[{"item":"minecraft:wheat"}],"results":[{"id":"m:a","chance":0.3},{"item":"minecraft:dirt","count":3}],"processing_time":50},'data/m/recipe/mill2.json':{"type":"m:milling","input":{"tag":"c:y"},"output":"m:a","time":5,"energy":100},
'assets/m/Bad/Up.json':'{}','assets/m/textures/con.png':b'x','data/m/x.exe':b'MZ..','data/m/run.txt':b'#!/bin/sh','assets/m/a b.png':b'x','assets/m/lang/en_us.json':'{"a":"\\u00e9\\ud83d\\ude00\\u0001","b":1.10,"b":2}','data/m/structure/a.nbt':b'\x1f\x8b\x08',
'data/minecraft/tags/block/mineable/pickaxe.json':{"replace":False,"values":["m:st_slab","#m:more"]},'data/m/tags/block/more.json':{"replace":True,"values":[{"id":"m:st_stairs","required":False}]},'data/minecraft/tags/item/head_armor.json':{"values":["m:hat"]},'assets/m/models/item/hat.json':{"overrides":[{"predicate":{},"model":"m:item/hat_on"}]},'assets/m/models/item/hat_on.json':{},
'assets/m/blockstates/st_slab.json':{"variants":{"type=bottom":{"model":"m:block/a"},"type=top":{"model":"m:block/a"},"type=double":{"model":"m:block/a"}}},'assets/m/blockstates/st_stairs.json':{"variants":{f"facing={f},half={h},shape={s}":{"model":"m:block/b"} for f in ("north","south","east","west") for h in ("top","bottom") for s in ("straight","inner_left")}},
'data/mm/recipe/z.json':R('mm'),'assets/mm/textures/q.png':b'q','data/other/recipe/z.json':R('other'),'assets/minecraft/atlases/blocks.json':{"sources":[]},'assets/minecraft/textures/x.png':b'z','data/m/worldgen/biome/b.json':{"effects":{"sky_color":255,"mood_sound":{"sound":"a","tick_delay":1}},"carvers":{"air":["m:cv"]},"spawners":{"monster":[{"type":"minecraft:zombie","weight":1,"minCount":1,"maxCount":4}]},"temperature":0.8,"creature_spawn_probability":0.2},'data/m/worldgen/configured_carver/cv.json':{"type":"m:java","config":{}},
'assets/m/models/item/link.json':{"textures":{"a":"mm:q"}},'data/m/recipe/dup.json':'{"type":"minecraft:stonecutting","type":"minecraft:smithing_transform","n":1e5,"k":-0,"f":0.30000000000000004,"big":123456789012345678901234567890}'})
mk('extra',ex)
for i,v in enumerate(('1.2','01.2.3','1.21.1-NeoForge-3.0','a','1.0.0-beta.01','','é1')): mk(f'ver{i}',{**t(f'v{i}',v),**base(f'v{i}')})
mk('oldlay',{**t('o'),**{f'data/o/recipes/{i}.json':R('o') for i in range(3)}}); mk('badtoml',{'META-INF/mods.toml':'[[mods]\nx',**base('t')}); mk('badfab',{'fabric.mod.json':'{x',**base('t')})
mk('longid',{**t('a'*65),**base('a'*65)}); mk('UpId',{**t('UpId'),**base('UpId')})

def tree(d):
    out = {}
    for r, _, fs in os.walk(d):
        for f in fs:
            p = os.path.join(r, f)
            # What a JSON error says is Rust's own wording.
            out[os.path.relpath(p, d).replace('\\', '/')] = re.sub(rb'does not parse as JSON: (?:[^"\\]|\\.)*', b'does not parse as JSON', open(p, 'rb').read())
    return out

def convert(cmd, jar, to):
    os.makedirs(to)
    r = subprocess.run([*cmd, jar, to], capture_output=True, timeout=100)
    return {'exit': str(r.returncode != 0).encode(), 'says': r.stdout.replace(b'\r', b''), **tree(to)}

exe = top + '/port.exe'
r = subprocess.run([find_vow.find(), 'build', 'port/main.vow', '-o', exe], capture_output=True, text=True)
if r.returncode: sys.exit(r.stdout + r.stderr)
a = sys.argv[1:]
horizon = a[1] if a[:1] == ['--horizon'] else None
jars = [f'{top}/jars/{f}' for f in sorted(os.listdir(top + '/jars'))] + (a[2:] if horizon else [])

def one(j):
    i, jar = j
    name = os.path.basename(jar)
    mine = convert([exe], jar, f'{top}/v{i}')
    if horizon: return name, mine, convert([horizon, 'check'], jar, f'{top}/h{i}')
    return name, {k: hashlib.sha1(v).hexdigest() for k, v in mine.items()}, None

with ThreadPoolExecutor(4) as p: got = list(p.map(one, enumerate(jars)))
if '--bless' in a:
    json.dump({n: m for n, m, _ in got}, open('tests/port.json', 'w'), indent=1, sort_keys=True)
    sys.exit('wrote tests/port.json')
want = {n: h for n, _, h in got} if horizon else json.load(open('tests/port.json'))
bad = [f'{n}: {k}' for n, m, _ in got for k in sorted(m.keys() | want.get(n, {}).keys()) if m.get(k) != want.get(n, {}).get(k)]
print('\n'.join(bad[:40]))
print(f'{len(got)} jars, {sum(len(m) - 2 for _, m, _ in got)} files' + (f', {len(bad)} differ' if bad else ' ok'))
sys.exit(bool(bad))
