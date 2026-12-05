# Writes <out_json>: {jar: {client, server, slug}} from Modrinth, matched by sha1. Usage: python -I server_sides.py <mods_dir> <out_json>
import hashlib, json, os, sys, urllib.parse, urllib.request
mods, out = sys.argv[1], sys.argv[2]
jars = sorted(f for f in os.listdir(mods) if f.endswith('.jar'))
h = {hashlib.sha1(open(os.path.join(mods, j), 'rb').read()).hexdigest(): j for j in jars}
def req(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                               headers={'User-Agent': 'modpack-server-builder/1.0', 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=60))
vers = req('https://api.modrinth.com/v2/version_files', {'hashes': list(h), 'algorithm': 'sha1'})
pids = sorted({v['project_id'] for v in vers.values()})
projs = {}
for i in range(0, len(pids), 100):
    for p in req('https://api.modrinth.com/v2/projects?ids=' + urllib.parse.quote(json.dumps(pids[i:i + 100]))): projs[p['id']] = p
res = {}
for sha, j in h.items():
    v = vers.get(sha); p = projs.get(v['project_id']) if v else None
    res[j] = {'client': p['client_side'], 'server': p['server_side'], 'slug': p['slug']} if p else None
json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
