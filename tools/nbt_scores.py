# Minimal NBT reader: prints {objective: {player: score}} for objectives matching a prefix. Usage: nbt_scores.py scoreboard.dat [prefix]
import gzip, struct, sys, json
def read(b, i, t):
    if t == 1: return struct.unpack_from('>b', b, i)[0], i + 1
    if t == 2: return struct.unpack_from('>h', b, i)[0], i + 2
    if t == 3: return struct.unpack_from('>i', b, i)[0], i + 4
    if t == 4: return struct.unpack_from('>q', b, i)[0], i + 8
    if t == 5: return struct.unpack_from('>f', b, i)[0], i + 4
    if t == 6: return struct.unpack_from('>d', b, i)[0], i + 8
    if t == 7: n, i = read(b, i, 3); return b[i:i+n], i + n
    if t == 8: n = struct.unpack_from('>H', b, i)[0]; return b[i+2:i+2+n].decode('utf-8', 'replace'), i + 2 + n
    if t == 9:
        et = b[i]; n, i = read(b, i + 1, 3); out = []
        for _ in range(n): v, i = read(b, i, et); out.append(v)
        return out, i
    if t == 10:
        out = {}
        while True:
            tt = b[i]; i += 1
            if tt == 0: return out, i
            k, i = read(b, i, 8); out[k], i = read(b, i, tt)
    if t == 11: n, i = read(b, i, 3); return list(struct.unpack_from(f'>{n}i', b, i)), i + 4 * n
    if t == 12: n, i = read(b, i, 3); return list(struct.unpack_from(f'>{n}q', b, i)), i + 8 * n
    raise ValueError(t)
b = gzip.open(sys.argv[1]).read()
assert b[0] == 10
_, i = read(b, 1, 8); root, _ = read(b, i, 10)
pre = sys.argv[2] if len(sys.argv) > 2 else ''
res = {}
for s in root['data']['PlayerScores']:
    if s['Objective'].startswith(pre): res.setdefault(s['Objective'], {})[s['Name']] = s['Score']
print(json.dumps(res, indent=1, sort_keys=True))
