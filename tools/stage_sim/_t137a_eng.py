import sys, json, collections
sys.path.insert(0, 'tools/robust'); import trylib
L = int(sys.argv[1]) if len(sys.argv) > 1 else 142
props = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
AS = list(range(130, 200, 4)); NS = list(range(6, 34, 2)); c = []
for a in AS:
    for n in NS:
        d = {"L": L, "thrust": [L + a, L + a + n]}
        if props: d["props"] = props
        c.append(d)
out = trylib.run("res://scenes/stages/stage101/Stage101.tscn", c, tag="t137a")
print('N   ' + ' '.join(f'{n:2d}' for n in NS))
for i, a in enumerate(AS):
    row = out[i*len(NS):(i+1)*len(NS)]
    print(f'A{a:3d} ' + ' '.join(('S ' if s else 'W ') if w else r[:2] for (w, s, r, f) in row))
print(collections.Counter(r for w, s, r, f in out))
