# T96j 서리·열 상쇄(sim25).  사용: python t96j.py eq [seed 수] | obj | scan
#  eq:   얼음·화염 영역이 겹치지 않는 배치(t106 표 + 무작위 kitchen)에서 sim25 == sim24(비트까지, steam_f 키 빼고)
#  obj:  테스트 씬 T96j_Steam 기대값(= ReplayRunner OBJ 줄). 얼음 M (520,200)·화염 M (520,400), 우주선이 가운데 선 y 300을 지난다
#        (두 M 중력의 세로 성분이 상쇄 → 곧게 지나며 서리 영역 안 = 열 영역 안). 규칙이 없으면(sim24) HEAT.
#  scan: 스테이지 씬에서 얼음·화염 영역 겹침 찾기(영역 = 몸체 + FROST_MARGIN 60 / HEAT_MARGIN 80, 등급 몸체 S40 M50 L62).
#  프레임 규약(t30): 엔진 frames = Goal WIN fr · MAP_OUT/HEAT fr − 1 · 몸 충돌 fr + 1.
import sys, re, glob, os, numpy as np
import sim24, sim25
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 8: 'HEAT'}
BODY = {0: 40.0, 1: 50.0, 2: 62.0}
ZM = {'ice': 60.0, 'fire': 80.0}


def overlap(lay):
    P = [p for p in lay.get('planets', []) if p.get('ab') in ('ice', 'fire') and p.get('item') != 'ability_off']
    return any(np.hypot(a['p'][0]-b['p'][0], a['p'][1]-b['p'][1]) < BODY[a['cls']] + ZM['ice'] + BODY[b['cls']] + ZM['fire']
               for a in P if a['ab'] == 'ice' for b in P if b['ab'] == 'fire')


def eq(seed=0, cnt=60):
    import t106
    rng = np.random.default_rng(seed); fails = tot = skip = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    for nm, lay, L0, kw0 in todo:
        if overlap(lay): skip += 1; continue
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            o5 = sim25.run(lay, A, B, **kw); st = o5.pop('steam_f')
            bad = t106.same(sim24.run(lay, A, B, **kw), o5) + (['steam_f'] if st.any() else []); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    print('cases', len(todo) - skip, '(겹침이라 뺌', skip, ') runs', tot, 'fails', fails)


ICE = dict(cls=1, p=(520, 200), ab='ice'); FIRE = dict(cls=1, p=(520, 400), ab='fire')
STEAM = dict(ship=(110, 300), v0=(200, 0), fuel=2.0, wb=(0, 0, 1152, 648), planets=[ICE, FIRE], G=(1000, 300))
OBJ = [('steam_cancel', STEAM), ('steam_ice_off', dict(STEAM, planets=[dict(ICE, item='ability_off'), FIRE])),
       ('steam_fire_off', dict(STEAM, planets=[ICE, dict(FIRE, item='ability_off')]))]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 8) else f + 1))


def obj():
    for nm, lay in OBJ:
        for sim in (sim25, sim24):
            o = sim.run(lay, [0], [0], L=0, maxf=7300)
            c = int(o['res'][0]); f = int(o['fr'][0])
            print(sim.__name__, nm, CODE[c], 'engine', eng(c, f), 'steamf', int(o.get('steam_f', [0])[0]), 'frost', int(o['frost_f'][0]),
                  'peak_heat', round(float(o['peak_heat'][0]), 3))


def scan():
    root = os.path.join(os.path.dirname(__file__), '..', '..', 'scenes')
    for path in sorted(glob.glob(os.path.join(root, '**', '*.tscn'), recursive=True)):
        t = open(path, encoding='utf-8').read()
        ids = {m.group(2): m.group(1) for m in re.finditer(r'path="res://scenes/objects/planets/Planet_(Frost|Blaze)\.tscn" id="([^"]+)"', t)}
        if not ids: continue
        P = []
        for m in re.finditer(r'\[node name="([^"]+)"[^\]]*instance=ExtResource\("([^"]+)"\)\]\n((?:[^\[\n].*\n)*)', t):
            if m.group(2) in ids:
                body = m.group(3); sc = re.search(r'size_class = (\d)', body); ps = re.search(r'position = Vector2\(([-\d.]+), ([-\d.]+)\)', body)
                ab = 'ice' if ids[m.group(2)] == 'Frost' else 'fire'
                P.append(dict(name=m.group(1), ab=ab, cls=int(sc.group(1)) if sc else 1, p=(float(ps.group(1)), float(ps.group(2))) if ps else (0, 0)))
        for a in P:
            for b in P:
                if a['ab'] == 'ice' and b['ab'] == 'fire':
                    d = np.hypot(a['p'][0]-b['p'][0], a['p'][1]-b['p'][1]); s = BODY[a['cls']] + ZM['ice'] + BODY[b['cls']] + ZM['fire']
                    print(os.path.relpath(path, root), a['name'], b['name'], 'dist %.0f' % d, 'zones %.0f' % s, 'OVERLAP' if d < s else 'ok')
        print(os.path.relpath(path, root), 'ice', sum(p['ab'] == 'ice' for p in P), 'fire', sum(p['ab'] == 'fire' for p in P))


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': obj()
    elif a[0] == 'scan': scan()
