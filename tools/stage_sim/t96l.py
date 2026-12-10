# T96l Stage 25 피날레(자기장 행성 쌍 4줄). 퍼즐 = T47 배치 그대로(출발 L30), 옛 Goal (984,336) 자리 → 피날레 진입.
#  사용: python t96l.py ent | wide | check | harness <out.json>
import sys, numpy as np, sim26 as S
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LF = 30
def old_lay():
    return dict(ship=(125, 253), v0=(62, 56), fuel=0.8, G=(984, 336), star=(760, 380),
                planets=[dict(p=(488, 377), cls=1, ab='mag', spin=1)], clouds=[dict(p=(256, 371), r=110.0)], wb=(0, 0, 1152, 648))

def grid(amax=400, astep=1, nmax=49):
    AA, NN = np.meshgrid(np.arange(0, amax, astep), np.arange(0, nmax)); A = AA.ravel()+LF
    return A, A+NN.ravel()

_OLD = {}
def old_sets(maxf=LF+4000):
    if not _OLD:
        A, B = grid(); r0 = S.run(old_lay(), A, B, L=LF, maxf=maxf); _OLD.update(A=A, B=B, r0=r0)
    return _OLD

def entry_states(lay, A, B, maxf=LF+2400):
    r = S.run(lay, A, B, L=LF, maxf=maxf); w = np.where(r['res'] == 1)[0]
    o = S.run(lay, A[w], B[w], L=LF, maxf=maxf, trace=True); tr = np.array([np.stack(t) for t in o['tr']])
    st = np.array([tr[min(int(r['fr'][i]) - 1 - LF, tr.shape[0]-1), :, k] for k, i in enumerate(w)])
    return r, w, st

if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] == 'ent'):
    o = old_sets(); r0 = o['r0']; r, w, st = entry_states(old_lay(), o['A'], o['B'])
    print('n', len(o['A']), 'win', len(w), 'star', int(r['got'][w].sum()), 'res', {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(r0['res'], return_counts=True))})
    for nm, msk in (('all', np.ones(len(w), bool)), ('star', r['got'][w].astype(bool)), ('nostar', ~r['got'][w].astype(bool))):
        s = st[msk]
        if not len(s): continue
        sp = np.hypot(s[:, 2], s[:, 3]); ang = np.degrees(np.arctan2(s[:, 3], s[:, 2]))
        print(nm, len(s), 'pos x %.0f..%.0f y %.0f..%.0f' % (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()),
              'ang', np.round(np.percentile(ang, [0, 5, 50, 95, 100]), 1), 'sp', np.round(np.percentile(sp, [0, 5, 50, 95, 100])),
              'fuel %.2f..%.2f' % (s[:, 4].min(), s[:, 4].max()), 'A', (o['A'][w][msk]-LF).min(), (o['A'][w][msk]-LF).max())
    for nm, a, b in (('base', 90, 130), ('star', 130, 168), ('idle', 0, 0)):
        q = S.run(old_lay(), [a], [b], L=LF, maxf=3000); print(nm, NAMES[int(q['res'][0])], int(q['fr'][0]), bool(q['got'][0]))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'wide':
    # 옛 표 그대로 맵만 넓히고 Goal을 치우면 빗나간 길이 넓힌 쪽 어디로 가나(x > 1152 통과 y 분포)
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 1900
    o = old_sets(); lay = old_lay(); lay['wb'] = (0, 0, W, 648); lay['G'] = (-9999, -9999)
    r = S.run(lay, o['A'], o['B'], L=LF, maxf=LF+2400)
    print('wide res', {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))})
    idx = np.where(o['r0']['res'] != 1)[0]; rng = np.random.default_rng(0); sm = rng.choice(idx, min(3000, len(idx)), replace=False)
    q = S.run(lay, o['A'][sm], o['B'][sm], L=LF, maxf=LF+2400, trace=True); tr = np.array([np.stack(t) for t in q['tr']])  # T,5,n
    x = tr[:, 0, :]; y = tr[:, 1, :]
    inR = (x > 1100)
    reach = inR.any(0); print('sample', len(sm), 'reach x>1100', int(reach.sum()))
    H = np.zeros((7, 12), int)
    for k in np.where(reach)[0]:
        m = inR[:, k]; xs = x[m, k]; ys = y[m, k]
        for xx, yy in zip(xs[::5], ys[::5]):
            if 0 <= yy < 700 and 1100 <= xx < W+200: H[min(int(yy//100), 6), min(int((xx-1100)//100), 11)] += 1
    print('visits (rows y/100, cols (x-1100)/100):'); print(H)

# T96l 최종 배치(t96l_lane.py 무작위 탐색 → 반올림 → 이웃 훑기 _nb): 옛 Goal 웜홀(판정 26) → 출구 X (1290,510),
#  축 -25°(오른쪽 위), S 자기장 행성 4쌍(첫 쌍 축 거리 66, 간격 128, 축에서 ±110), 축 위쪽 spin +1 · 아래쪽 spin -1
#  (= 어느 한쪽 영역에만 들면 축 쪽으로 꺾임, 가운데는 두 영역이 겹쳐 상쇄), Goal = 마지막 쌍 뒤 150. 맵 1152 → 1920.
def fin_lay():
    import t96l_lane as Ln
    return Ln.lane(X=(1290, 510), phi=-25.0, n=4, sp=128.0, h=110.0, cls=0, sgn=-1, s0=66.0, gy=150.0, W=1920)

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'check':
    import t96l_lane as Ln
    lay = fin_lay(); o = old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    print('G', lay['G'], 'planets', [(p['p'], p['spin']) for p in lay['planets'][1:]])
    star = r0['got'][w].astype(bool)
    for nm, BB in (('noinput', Bc), ('with_input', o['B'][w])):
        q = S.run(lay, o['A'][w], BB, L=LF, maxf=LF+3000); win = q['res'] == 1
        print(nm, {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))}, 'nostar %d/%d star %d/%d' % (win[~star].sum(), (~star).sum(), (win & star).sum(), star.sum()))
        if nm == 'noinput':
            print('  finale frames', np.percentile(q['fr']-r0['fr'][w], [0, 50, 100]), 'mag_f', np.percentile(q['mag_f'], [0, 50, 100]))
    print('puzzle', Ln.puzzle_check(lay))
    for nm, a, b in (('base', 90, 130), ('star', 130, 168), ('idle', 0, 0), ('hold A0', 30, 78), ('short', 90, 120), ('long', 90, 136), ('late', 180, 220)):
        r = S.run(lay, [a], [b], L=LF, maxf=4000)
        print(nm, NAMES[int(r['res'][0])], int(r['fr'][0]), bool(r['got'][0]), 'warp', int(r['warped'][0]), 'fuel %.2f' % r['fuel'][0])
    for nm, kw in (('mag off', dict(ability_on=False)),):
        r = S.run(lay, [90], [130], L=LF, maxf=4000, **kw); print('base', nm, NAMES[int(r['res'][0])], int(r['fr'][0]))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'harness':
    import json
    lay = fin_lay(); o = old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    cn = S.run(lay, o['A'][w], Bc, L=LF, maxf=LF+3000)
    idx = np.arange(len(w)) if len(sys.argv) < 4 else np.random.default_rng(0).choice(len(w), int(sys.argv[3]), replace=False)
    out = [dict(a=int(o['A'][w][i]), b=int(Bc[i]), res=NAMES[int(cn['res'][i])], fr=int(cn['fr'][i]), star=bool(cn['got'][i])) for i in sorted(idx)]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})
