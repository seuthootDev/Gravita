# T96i Stage 15 피날레(반사판 통로). 퍼즐 = T28 배치 그대로(출발 L30), 옛 Goal (1008,168) 자리 → 피날레 진입.
import sys, numpy as np, sim24 as S
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT'}
LF = 30
def old_lay():
    return dict(ship=(362, 448), v0=(-95, -17), fuel=1.5, planets=[dict(p=(802, 184), cls=2)],
                refl=[dict(p=(212, 427), ang=1.3, len=220.0)], charger=[(354, 310)], G=(1008, 168), star=(912, 134),
                wb=(0, 0, 1152, 648))

def grid(amax=400, astep=2, nmax=186):
    AA, NN = np.meshgrid(np.arange(0, amax, astep), np.arange(0, nmax)); A = AA.ravel()+LF
    return A, A+NN.ravel()

_OLD = {}
def old_sets(maxf=LF+1800):
    if not _OLD:
        lay = old_lay(); A, B = grid(); r0 = S.run(lay, A, B, L=LF, maxf=maxf); _OLD.update(A=A, B=B, r0=r0)
    return _OLD

def entry_states(lay, A, B, maxf=LF+1800):
    r = S.run(lay, A, B, L=LF, maxf=maxf); w = np.where(r['res'] == 1)[0]
    st = []
    for s in range(0, len(w), 2000):
        ww = w[s:s+2000]; o = S.run(lay, A[ww], B[ww], L=LF, maxf=maxf, trace=True)
        tr = np.array([np.stack(t) for t in o['tr']])
        for k, i in enumerate(ww): st.append(tr[min(int(r['fr'][i]) - 1 - LF, tr.shape[0]-1), :, k])
    return r, w, np.array(st)

if __name__ == '__main__' and (len(sys.argv) < 2 or sys.argv[1] == 'ent'):
    o = old_sets(); r, w, st = entry_states(old_lay(), o['A'], o['B'])
    print('n', len(o['A']), 'win', len(w), 'star', int(r['got'][w].sum()), 'res', {int(k): int(v) for k, v in zip(*np.unique(r['res'], return_counts=True))})
    sp = np.hypot(st[:, 2], st[:, 3]); ang = np.degrees(np.arctan2(st[:, 3], st[:, 2]))
    print('pos x %.0f..%.0f y %.0f..%.0f' % (st[:, 0].min(), st[:, 0].max(), st[:, 1].min(), st[:, 1].max()))
    for q in (0, 5, 25, 50, 75, 95, 100): print(q, 'ang %.1f sp %.0f' % (np.percentile(ang, q), np.percentile(sp, q)))
    print('fuel left %.2f..%.2f' % (st[:, 4].min(), st[:, 4].max()))

def candidates(xmin=940, maxf=LF+1800):
    """옛 배치(맵 넓힘, Goal 없음)에서 WIN 아닌데 x > xmin까지 가는 입력."""
    o = old_sets(); A, B = o['A'], o['B']
    lay = old_lay(); lay['wb'] = (0, 0, 2400, 648); lay['G'] = None; lay['star'] = None
    mx = np.full(len(A), -1e9)
    for s in range(0, len(A), 4000):
        tr = S.run(lay, A[s:s+4000], B[s:s+4000], L=LF, maxf=maxf, trace=True)['tr']
        for t in tr: mx[s:s+4000] = np.maximum(mx[s:s+4000], t[0])
    return np.where((o['r0']['res'] != 1) & (mx > xmin))[0]

def build(M=(1000, 190), phi=10.0, h=84.0, Lc=640.0, nt=3, nb=4, st=40.0, tilt=(), W=None, gx=-24.0, sb=0.0, lip=None):
    """반사판 통로: 축 방향 phi(도, 아래로 +), 입구 가운데 M, 폭 h, 길이 Lc. 위 벽 nt장(입구에서 st 늦게 시작), 아래 벽 nb장(sb에서 시작, 음수 = 입구보다 앞).
    tilt = 판마다 기울기(도) 목록(위 벽 먼저). Goal = 축 위 끝에서 gx."""
    u = np.array([np.cos(np.radians(phi)), np.sin(np.radians(phi))]); nrm = np.array([-u[1], u[0]])  # nrm = 아래쪽
    M = np.array(M, float); lay = old_lay(); RF = list(lay['refl']); boards = []
    k = 0
    for side, n, s0 in ((-1, nt, st), (1, nb, sb)):
        seg = (Lc - s0) / n
        for i in range(n):
            c = M + side*nrm*h/2 + u*(s0 + seg*(i+0.5))
            a = phi + (tilt[k] if k < len(tilt) else 0.0); k += 1
            boards.append(dict(p=(round(float(c[0]), 1), round(float(c[1]), 1)), ang=round(float(np.radians(a)), 4), len=round(float(seg), 1)))
    if lip: boards.append(dict(p=(float(lip[0]), float(lip[1])), ang=float(np.radians(lip[2])), len=float(lip[3])))  # 입구 턱: 가파른(별) 진입을 통로로
    lay['refl'] = RF + boards
    g = M + u*(Lc + gx); lay['G'] = (round(float(g[0])), round(float(g[1])))
    lay['wb'] = (0, 0, W or int(np.ceil((g[0]+150)/8)*8), 648)
    return lay

_C = {}
def evaluate(lay, maxf=LF+3000, quick=False):
    o = old_sets(); A, B, r0 = o['A'], o['B'], o['r0']
    if 'c' not in _C: _C['c'] = candidates()
    c = _C['c']; out = {}
    rc = S.run(lay, A[c], B[c], L=LF, maxf=maxf)
    out['new_win'] = int((rc['res'] == 1).sum()); out['new_endless'] = int(((rc['res'] == 0) & (r0['res'][c] != 0)).sum())
    w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(B[w], r0['fr'][w])
    cn = S.run(lay, A[w], Bc, L=LF, maxf=maxf)
    out['noinput'] = float((cn['res'] == 1).mean()); out['noinput_res'] = {int(k): int(v) for k, v in zip(*np.unique(cn['res'], return_counts=True))}
    if not quick:
        ci = S.run(lay, A[w], B[w], L=LF, maxf=maxf)
        out['with_input'] = float((ci['res'] == 1).mean()); out['wi_res'] = {int(k): int(v) for k, v in zip(*np.unique(ci['res'], return_counts=True))}
        out['bounces'] = (int(cn['bounces'][cn['res'] == 1].min()), int(np.median(cn['bounces'][cn['res'] == 1])), int(cn['bounces'][cn['res'] == 1].max())) if (cn['res'] == 1).any() else None
    return out

# T96i 최종 배치(t96i_search2 seed 12 → t96i_refine2 seed 3, 판 좌표·각도는 씬과 같게 반올림)
FIN_KW = dict(M=(1016, 199), phi=28.8, h=91.93, Lc=601.57, nt=4, nb=3, st=54.25, gx=-23.0, sb=3.61)
def fin_lay():
    lay = build(**FIN_KW)
    lay['refl'] = [lay['refl'][0]] + [dict(p=(round(b['p'][0]), round(b['p'][1])), ang=round(b['ang'], 3), len=round(b['len'])) for b in lay['refl'][1:]]
    return lay

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'check':
    lay = fin_lay(); print('wb', lay['wb'], 'G', lay['G']); [print(' refl', b) for b in lay['refl'][1:]]
    e = evaluate(lay); print(e)
    o = old_sets(); n = S.run(lay, o['A'], o['B'], L=LF, maxf=LF+4000)
    print('res0 at 4000: new', int((n['res'] == 0).sum()), 'old', int((o['r0']['res'] == 0).sum()), 'both', int(((n['res'] == 0) & (o['r0']['res'] == 0)).sum()))
    print('new WIN on whole table', int(((n['res'] == 1) & (o['r0']['res'] != 1)).sum()), 'star kept', int(((n['res'] == 1) & n['got']).sum()), '/', int(((o['r0']['res'] == 1) & o['r0']['got']).sum()))
    for nm, a, b in (('sol', 30, 138), ('star', 30, 133), ('idle', 0, 0), ('hold', 30, 2000), ('late', 150, 260), ('wait-hold', 198, 2000), ('l0', 0, 108)):
        r = S.run(lay, [a], [b], L=LF, maxf=3000); print(nm, NAMES[int(r['res'][0])], int(r['fr'][0]), bool(r['got'][0]), 'bounces', int(r['bounces'][0]), 'fuel', round(float(r['fuel'][0]), 2))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'harness':
    # 엔진 하네스 목록: 입력 없이(진입에서 추진 자름) 무작위 180 + 실패(끝없음 제외) 20 → JSON [{a,b,res,fr}]
    import json
    lay = fin_lay(); o = old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    cn = S.run(lay, o['A'][w], Bc, L=LF, maxf=LF+3000); rng = np.random.default_rng(0)
    pick = list(rng.choice(np.where(cn['res'] != 0)[0], 180, replace=False)) + list(rng.choice(np.where((cn['res'] != 0) & (cn['res'] != 1))[0], 20, replace=False))
    out = [dict(a=int(o['A'][w][i]), b=int(Bc[i]), res=NAMES[int(cn['res'][i])], fr=int(cn['fr'][i]), star=bool(r0['got'][w][i])) for i in pick]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})
