# T96h Stage 10 피날레(웜홀 연쇄). 퍼즐 = t18v 배치 그대로, 옛 Goal 자리 → 피날레.
import sys, numpy as np, sim24 as S, t18s as T
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE'}

def old_lay():
    base = dict(T.BASE, ship=(90, 130), planets=[dict(p=(450, 360), cls=1)], bh=[(150, 540)], fuel=1.5)
    return T.mk(base, (779, 290), (654, 70), (627, 423), (180, 440), (836, 179), (25, 15), (-6, 29), star=(745, 125))

def grid(amax=300, astep=1, F=90):
    AA, LL = np.meshgrid(np.arange(0, amax, astep), np.arange(1, F+1)); return AA.ravel(), (AA+LL).ravel()

def entry_states(lay, A, B, maxf=1100):
    r = S.run(lay, A, B, maxf=maxf)
    w = np.where(r['res'] == 1)[0]
    o = S.run(lay, A[w], B[w], maxf=maxf, trace=True)
    tr = np.array([np.stack(t) for t in o['tr']])  # (T,5,n)
    st = []
    for k, i in enumerate(w):
        f = int(r['fr'][i]) - 1
        f = min(f, tr.shape[0]-1)
        st.append(tr[f, :, k])
    return r, w, np.array(st)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'ent'
    if cmd == 'ent':
        lay = old_lay(); A, B = grid()
        r, w, st = entry_states(lay, A, B)
        print('n', len(A), 'win', len(w), 'star', int(r['got'][w].sum()))
        sp = np.hypot(st[:, 2], st[:, 3]); ang = np.degrees(np.arctan2(st[:, 3], st[:, 2]))
        print('pos x %.0f..%.0f y %.0f..%.0f' % (st[:, 0].min(), st[:, 0].max(), st[:, 1].min(), st[:, 1].max()))
        print('speed %.0f..%.0f ang %.1f..%.1f' % (sp.min(), sp.max(), ang.min(), ang.max()))
        print('fuel left %.2f..%.2f' % (st[:, 4].min(), st[:, 4].max()))
        for q in (5, 25, 50, 75, 95): print(q, '%.1f %.0f' % (np.percentile(ang, q), np.percentile(sp, q)))
        r1 = S.run(lay, A, B, maxf=1100, lag=1)
        print('lag1 win', int((r1['res'] == 1).sum()), 'both', int(((r1['res'] == 1) & (r['res'] == 1)).sum()))

def coverage(lay, A, B, maxf=1100, cell=40, X0=-160, Y0=-160, W=2000, H=1000, chunk=1500):
    nx, ny = W//cell, H//cell; cnt = np.zeros((ny, nx), np.int64)
    for s in range(0, len(A), chunk):
        o = S.run(lay, A[s:s+chunk], B[s:s+chunk], maxf=maxf, trace=True)
        for t in o['tr']:
            ix = ((t[0]-X0)//cell).astype(int); iy = ((t[1]-Y0)//cell).astype(int)
            ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
            np.add.at(cnt, (iy[ok], ix[ok]), 1)
    return cnt

def show(cnt, cell=40, X0=-160, Y0=-160, marks=()):
    ny, nx = cnt.shape
    print('     ' + ''.join(str(((X0+i*cell)//100) % 10) if (X0+i*cell) % 200 == 0 else ' ' for i in range(nx)))
    for j in range(ny):
        row = ''
        for i in range(nx):
            c = '.' if cnt[j, i] == 0 else ('+' if cnt[j, i] < 20 else '#')
            for (mx, my, ch) in marks:
                if (mx-X0)//cell == i and (my-Y0)//cell == j: c = ch
            row += c
        print('%5d' % (Y0+j*cell) + row)

U = np.array([np.cos(np.radians(31)), np.sin(np.radians(31))])

def build(A1=(836, 179), J=(40, -90), D=110.0, n=5, off=(25, 15), H=648, ang=31.0, extra=150):
    """A1 = 첫 입구. 짝 i: 입구 A_i → 출구 B_i = A_i + J, 다음 입구 = B_i + off + D·u. 마지막 출구 + off + D·u = Goal."""
    u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
    lay = old_lay(); W = list(lay['worm']); pairs = []
    a = np.array(A1, float)
    for i in range(n):
        b = a + np.array(J, float)
        k = len(W); W += [dict(p=(float(a[0]), float(a[1])), partner=k+1, off=off), dict(p=(float(b[0]), float(b[1])), partner=k, off=off)]
        pairs.append((tuple(a), tuple(b)))
        a = b + np.array(off, float) + D*u
    lay['worm'] = W; lay['G'] = (float(a[0]), float(a[1]))
    xs = [p[0] for pr in pairs for p in pr] + [a[0]]
    lay['wb'] = (0, 0, int(np.ceil((max(xs)+extra)/8)*8), H)
    return lay, pairs

_OLD = {}
def old_sets(maxf=1500):
    if not _OLD:
        lay = old_lay(); A, B = grid()
        r0 = S.run(lay, A, B, maxf=maxf); r1 = S.run(lay, A, B, maxf=maxf, lag=1)
        _OLD.update(A=A, B=B, r0=r0, r1=r1)
    return _OLD

def evaluate(lay, maxf=2400):
    o = old_sets(); A, B = o['A'], o['B']
    w0 = o['r0']['res'] == 1; w1 = o['r1']['res'] == 1
    n0 = S.run(lay, A, B, maxf=maxf); n1 = S.run(lay, A, B, maxf=maxf, lag=1)
    new0 = (n0['res'] == 1) & ~w0; new1 = (n1['res'] == 1) & ~w1
    # 입력 없이: 옛 WIN 원소의 추진을 옛 Goal 프레임(= 피날레 진입)에서 자른다
    out = {}
    for tag, w, r, lg in (('l0', w0, o['r0'], 0), ('l1', w1, o['r1'], 1)):
        i = np.where(w)[0]; Bc = np.minimum(B[i], r['fr'][i])
        c = S.run(lay, A[i], Bc, maxf=maxf, lag=lg)
        out[tag] = (float((c['res'] == 1).mean()), {int(k): int(v) for k, v in zip(*np.unique(c['res'], return_counts=True))})
        out[tag+'_with_input'] = float(((n0 if lg == 0 else n1)['res'][i] == 1).mean())
    out['new_win'] = (int(new0.sum()), int(new1.sum()))
    out['star_kept'] = int(((n0['res'] == 1) & n0['got']).sum())
    return out

def build2(A1, Js, Ds, off=(25, 15), ang=31.0, H=648, extra=150):
    """짝마다 점프 J_i·구간 D_i가 다른 연쇄."""
    u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
    lay = old_lay(); W = list(lay['worm']); pairs = []
    a = np.array(A1, float)
    for J, D in zip(Js, Ds):
        a = np.round(a); b = a + np.array(J, float); k = len(W)
        W += [dict(p=(float(a[0]), float(a[1])), partner=k+1, off=off), dict(p=(float(b[0]), float(b[1])), partner=k, off=off)]
        pairs.append((tuple(map(float, a)), tuple(map(float, b))))
        a = b + np.array(off, float) + D*u
    a = np.round(a); lay['worm'] = W; lay['G'] = (float(a[0]), float(a[1]))
    xs = [p[0] for pr in pairs for p in pr] + [a[0]]
    lay['wb'] = (0, 0, int(np.ceil((max(xs)+extra)/8)*8), H)
    return lay, pairs

def candidates(xmin=780, maxf=2400):
    """옛 배치(맵 넓힘, 피날레 없음)에서 WIN 아닌데 x > xmin까지 가는 입력."""
    o = old_sets(); A, B = o['A'], o['B']
    lay = old_lay(); lay['wb'] = (0, 0, 2400, 648); lay['G'] = (-9999, -9999)
    mx = np.full(len(A), -1e9)
    for s in range(0, len(A), 3000):
        tr = S.run(lay, A[s:s+3000], B[s:s+3000], maxf=maxf, trace=True)['tr']
        for t in tr: mx[s:s+3000] = np.maximum(mx[s:s+3000], t[0])
    w = (o['r0']['res'] == 1) | (o['r1']['res'] == 1)
    return np.where(~w & (mx > xmin))[0]

# T96h 최종 배치(t96h_search seed 3 — 끝없는 고리 0. seed 2의 첫 후보는 수평에 가까운 짝 둘이 느리고 얕은 길을 출구↔입구 오프셋 고리에 가뒀다)
FIN_DA = (-1, -1)
FIN_JS = [(59, 82), (65, -51), (92, -140), (103, -55), (-59, -131)]
FIN_DS = [115, 115, 115, 100, 100]
def fin_lay():
    return H_build()
def H_build():
    return build2((836+FIN_DA[0], 179+FIN_DA[1]), FIN_JS, FIN_DS)

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'check':
    lay, pairs = fin_lay()
    print('wb', lay['wb'], 'G', tuple(round(v) for v in lay['G']))
    for a, b in pairs: print(' pair', tuple(round(v) for v in a), '->', tuple(round(v) for v in b))
    print(evaluate(lay))
    o = old_sets(); n = S.run(lay, o['A'], o['B'], maxf=4000)
    print('endless (res 0 at 4000)', int((n['res'] == 0).sum()))
    for nm, a, b in (('sol', 0, 76), ('idle', 0, 0)):
        for lg in (0, 1):
            r = S.run(lay, [a], [b], maxf=2400, lag=lg); print(nm, 'lag', lg, int(r['res'][0]), int(r['fr'][0]), bool(r['got'][0]))
