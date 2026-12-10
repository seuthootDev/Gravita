# T96k Stage 20 피날레(화염·얼음 겹친 길 = T96j 상쇄 길). 퍼즐 = T35 배치 그대로(출발 L30), 옛 Goal (84,300) 자리 → 피날레 진입.
#  사용: python t96k.py ent | check | harness <out.json>
import sys, numpy as np, sim26 as S
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LF = 30
def old_lay():
    return dict(ship=(649, 308), v0=(0, -160), fuel=0.9, G=(84, 300), star=(344, 328),
                planets=[dict(p=(503, 308), cls=1, ab='fire'), dict(p=(189, 334), cls=0, ab='ice')], wb=(0, 0, 1152, 648))

def grid(amax=400, astep=1, nmax=55):
    AA, NN = np.meshgrid(np.arange(0, amax, astep), np.arange(0, nmax)); A = AA.ravel()+LF
    return A, A+NN.ravel()

_OLD = {}
def old_sets(maxf=LF+2400):
    if not _OLD:
        lay = old_lay(); A, B = grid(); r0 = S.run(lay, A, B, L=LF, maxf=maxf); _OLD.update(A=A, B=B, r0=r0)
    return _OLD

def entry_states(lay, A, B, maxf=LF+2400):
    r = S.run(lay, A, B, L=LF, maxf=maxf); w = np.where(r['res'] == 1)[0]
    o = S.run(lay, A[w], B[w], L=LF, maxf=maxf, trace=True); tr = np.array([np.stack(t) for t in o['tr']])
    st = np.array([tr[min(int(r['fr'][i]) - 1 - LF, tr.shape[0]-1), :, k] for k, i in enumerate(w)])
    return r, w, st

if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] == 'ent'):
    o = old_sets(); r, w, st = entry_states(old_lay(), o['A'], o['B'])
    print('n', len(o['A']), 'win', len(w), 'star', int(r['got'][w].sum()), 'res', {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))})
    for nm, msk in (('all', np.ones(len(w), bool)), ('base(A<20)', (o['A'][w]-LF) < 20), ('late', (o['A'][w]-LF) >= 20), ('star', r['got'][w])):
        s = st[msk]
        if not len(s): continue
        sp = np.hypot(s[:, 2], s[:, 3]); ang = np.degrees(np.arctan2(s[:, 3], s[:, 2]))
        print(nm, len(s), 'pos x %.0f..%.0f y %.0f..%.0f' % (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()),
              'ang', np.round(np.percentile(ang, [0, 5, 50, 95, 100]), 1), 'sp', np.round(np.percentile(sp, [0, 50, 100])),
              'heat %.2f..%.2f' % (r['heat'][w][msk].min(), r['heat'][w][msk].max()), 'fuel %.2f..%.2f' % (s[:, 4].min(), s[:, 4].max()))
    for nm, a, b in (('base', 39, 87), ('star', 41, 88), ('idle', 0, 0)):
        q = S.run(old_lay(), [a], [b], L=LF, maxf=3000); print(nm, NAMES[int(q['res'][0])], int(q['fr'][0]), bool(q['got'][0]))

# T96k 최종 배치(t96k_chute.py 탐색 → grid → 자리 훑기): 홈통 축 위(-90°), 폭 56, 길이 510(바닥 판 y 560 ~ 뚜껑 판 y 50), 출구 X (1480,520),
#  S 화염·S 얼음 4쌍(간격 120, 벽에서 8 띄움, 좌우 번갈아), Goal (1480,88). 판 rotation은 씬 값(소수 4자리)과 같다.
FIN_X = (1480, 520)
def fin_lay():
    lay = old_lay(); lay['wb'] = (0, 0, 1760, 648); lay['G'] = (1480, 88)
    lay['worm'] = [dict(p=(84, 300), partner=1, off=(0.0, 0.0), r=26.0), dict(p=FIN_X, partner=0, off=(0.0, 0.0))]
    lay['refl'] = [dict(p=(1508, 305), ang=-1.5708, len=510.0), dict(p=(1452, 305), ang=-1.5708, len=510.0),
                   dict(p=(1480, 560), ang=0.0, len=64.0), dict(p=(1480, 50), ang=0.0, len=64.0)]
    P = []
    for i, y in enumerate((490, 370, 250, 130)):
        fx, ix = (1556, 1404) if i % 2 == 0 else (1404, 1556)
        P += [dict(p=(fx, y), cls=0, ab='fire'), dict(p=(ix, y), cls=0, ab='ice')]
    lay['planets'] = lay['planets'] + P
    return lay

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'check':
    import t96k_chute as C
    lay = fin_lay(); o = old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    for nm, BB in (('noinput', Bc), ('with_input', o['B'][w])):
        q = S.run(lay, o['A'][w], BB, L=LF, maxf=LF+3000); win = q['res'] == 1; base = (o['A'][w]-LF) < 20; star = r0['got'][w]
        print(nm, {NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))}, 'base %d/%d late %d/%d star %d/%d' % (win[base].sum(), base.sum(), win[~base].sum(), (~base).sum(), (win & star & q['got']).sum(), star.sum()))
        if nm == 'noinput':
            print('  finale frames', np.percentile(q['fr']-r0['fr'][w], [0, 50, 100]), 'steam', np.percentile(q['steam_f'], [0, 50, 100]), 'frost max', int(q['frost_f'].max()),
                  'peak heat max %.2f' % q['peak_heat'].max(), 'bounces', np.percentile(q['bounces'], [0, 50, 100]))
    print('puzzle', C.puzzle_check(lay))
    for nm, a, b in (('base', 39, 87), ('star', 41, 88), ('idle', 0, 0), ('early hold', 30, 84), ('short', 40, 70), ('late', 50, 104), ('hold', 40, 94)):
        r = S.run(lay, [a], [b], L=LF, maxf=4000)
        print(nm, NAMES[int(r['res'][0])], int(r['fr'][0]), bool(r['got'][0]), 'steam', int(r['steam_f'][0]), 'bounces', int(r['bounces'][0]), 'warp', int(r['warped'][0]), 'fuel %.2f' % r['fuel'][0])

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'harness':
    # 엔진 하네스 목록: 퍼즐 WIN 110개 모두(진입 프레임에서 추진 자름) → JSON [{a,b,res,fr,star}]
    import json
    lay = fin_lay(); o = old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    cn = S.run(lay, o['A'][w], Bc, L=LF, maxf=LF+3000)
    out = [dict(a=int(o['A'][w][i]), b=int(Bc[i]), res=NAMES[int(cn['res'][i])], fr=int(cn['fr'][i]), star=bool(cn['got'][i])) for i in range(len(w))]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT', 'HEAT')})
