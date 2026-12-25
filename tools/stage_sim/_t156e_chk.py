# T156e 피날레 후보 검사: 출구 앞뒤 0~7px(0.25 걸음) Goal 비율 · 하나씩 빼기 · 속력 덜(−s) · 비행 프레임
import sys, json, numpy as np
import t156e_fin as F
B = json.load(open(sys.argv[1]))
for i in map(int, sys.argv[2].split(',')):
    b = B[i]; G = tuple(b['G']); n = b['n']
    al = [F.path(F.lay(b, dx, G=G), n + 120) for dx in np.arange(0., 7.01, .25)]
    ok = np.mean([a[0] == 1 for a in al]); frs = [a[1] for a in al if a[0] == 1]
    offs = [F.path(F.lay(b, refl=rf, mag=mg, G=G), n + 900)[:2] for rf, mg in (((1,), True), ((0,), True), ((0, 1), False))]
    dv = [int(F.path(F.lay(b, 0., dvs=s, G=G), n + 400)[0] == 1) for s in (-39, -35, -30, -20, 0, 20, 40, 60, 100, 160)]
    print(i, 'ok', round(ok, 3), 'fr', min(frs) if frs else None, max(frs) if frs else None, 'offs(no r1, no r2, no mag)', offs, 'vin v+1,5,10,20,40,60,80,100,140,200', dv,
          'v', b['v'], 'box', b['box'], 'turn', b['turn'], 'refl', b['refl'], 'mag', b['mag'])
