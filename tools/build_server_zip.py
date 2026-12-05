# Builds PaleoGonkz6-server.zip from this profile. Usage: python -I build_server_zip.py <profile_dir> <sides_json from server_sides.py>
# Mods go in unless their Modrinth page says server "unsupported" - except ones a server mod lists as a required dependency.
import io, json, os, re, sys, tomllib, zipfile
prof, sides_path = sys.argv[1], sys.argv[2]
mods_dir = os.path.join(prof, 'mods'); sides = json.load(open(sides_path))
jars = sorted(f for f in os.listdir(mods_dir) if f.endswith('.jar'))
assert set(jars) == set(sides), 'sides json is stale, rerun server_sides.py'

def toml_of(z):
    try: raw = z.read('META-INF/mods.toml').decode('utf-8', 'replace')
    except KeyError: return {}
    try: return tomllib.loads(raw)
    except tomllib.TOMLDecodeError: return {'mods': [{'modId': m} for m in re.findall(r'modId\s*=\s*"([^"]+)"', raw)][:1], 'dependencies': {}}
def scan(z):  # (provided mod ids incl. jar-in-jar, required server-side deps)
    t = toml_of(z); ids = {m['modId'] for m in t.get('mods', [])}; deps = set()
    for lst in (t.get('dependencies') or {}).values():
        for d in lst if isinstance(lst, list) else []:
            req = d.get('mandatory', d.get('type', '').lower() == 'required')
            if req and d.get('side', 'BOTH').upper() != 'CLIENT': deps.add(d['modId'])
    for n in z.namelist():
        if n.startswith('META-INF/') and n.endswith('.jar'):  # jar-in-jar: META-INF/jarjar/ or META-INF/jars/
            ids |= scan(zipfile.ZipFile(io.BytesIO(z.read(n))))[0]
    return ids, deps
info = {j: scan(zipfile.ZipFile(os.path.join(mods_dir, j))) for j in jars}
provider = {i: j for j, (ids, _) in info.items() for i in ids}
BUILTIN = {'minecraft', 'forge', 'java', 'javafml', 'lowcodefml'}

# Modrinth says server "unsupported", but the client crashes when the server lacks them: they register sounds/particles
# and read them back through RegistryObject.get(), which throws once joining a server drops the entries. Their server-side
# startup only registers those entries (checked 2026-12-01; their mixins are client-only).
SERVER_ANYWAY = ('wavify-', 'ImmersiveThunder-')
keep = {j for j in jars if not (sides[j] and sides[j]['server'] == 'unsupported') or j.startswith(SERVER_ANYWAY)}
added = {}
while True:
    need = {(d, j) for j in keep for d in info[j][1] if d not in BUILTIN and provider.get(d) not in keep}
    new = {(provider[d], j) for d, j in need if d in provider}
    missing = {(d, j) for d, j in need if d not in provider}
    assert not missing, f'required mods not in profile: {missing}'
    if not new: break
    for p, j in new: keep.add(p); added.setdefault(p, []).append(j)

out = os.path.join(prof, 'PaleoGonkz6-server.zip'); tmp = out + '.tmp'
README = '''PaleoGonkz 6 server
1. Install Forge 1.20.1 - 47.4.29 server (forge installer -> "Install server") into this folder.
2. Run it once, set eula=true in eula.txt, start again.
3. world/ is your single-player save "New World4". Delete it for a fresh world.
Client-only mods (server side "unsupported" on their Modrinth page) were left out of mods/ (they stay in the client pack).
'''
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('README.txt', README)
    for src, dst in [('config', 'config'), ('defaultconfigs', 'defaultconfigs'),
                     ('moonlight-global-datapacks', 'moonlight-global-datapacks'), (os.path.join('saves', 'New World4'), 'world')]:
        root = os.path.join(prof, src); assert os.path.isdir(root), root
        for d, _, files in os.walk(root):
            for f in files:
                if f == 'session.lock': continue  # held open while the game runs
                p = os.path.join(d, f); z.write(p, dst + '/' + os.path.relpath(p, root).replace(os.sep, '/'))
    for j in sorted(keep):
        if j.startswith('tanystropheus_serverfix'): continue  # a copy in the client mods/; the fresh build below is used
        z.write(os.path.join(mods_dir, j), 'mods/' + j, zipfile.ZIP_STORED)
    # Server-only coremod that lets tanystropheus.jar load on a dedicated server without changing that jar.
    fix = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tanystropheus_serverfix')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as fj:
        for d, _, files in os.walk(fix):
            for f in files: p = os.path.join(d, f); fj.write(p, os.path.relpath(p, fix).replace(os.sep, '/'))
    z.writestr('mods/tanystropheus_serverfix-1.0.0.jar', buf.getvalue())
with zipfile.ZipFile(tmp) as z: assert z.testzip() is None
os.replace(tmp, out)

print(f'mods: {len(keep)} in, {len(jars) - len(keep)} left out')
for p, js in sorted(added.items()): print(f'  kept for dependency: {p} <- {", ".join(sorted(js))}')
print('  left out:', ', '.join(sorted(set(jars) - keep)))
