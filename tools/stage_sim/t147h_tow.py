# T147h 구조 자리 찾기 1: "끌기 시작 프레임 TF"를 바로 주는 시뮬 사본(_sim40ht.py)으로, 끌면 이기고 저장 해법 길에서 떨어진 자리를 모음 → _t147h_tw.npz
# (tg_cap.py는 이기는 길 곁에서만 찾아서, 이기는 길이 한 다발인 칸은 못 찾음.) python t147h_tow.py
import os, itertools, time, numpy as np, t147h_fast as F, t147h_g as g, tg_lay as T
s = open('_sim40h.py', encoding='utf-8').read(); a = 'if ralive[j, f] and math.hypot(x-rcp[j, f, 0], y-rcp[j, f, 1]) < RESCUE_HIT:'; assert s.count(a) == 1; s = s.replace(a, 'if ralive[j, f] and f >= rcp[j, 0, 0]:')
if not os.path.exists('_sim40ht.py') or open('_sim40ht.py', encoding='utf-8').read() != s: open('_sim40ht.py', 'w', encoding='utf-8', newline='\n').write(s)
import _sim40ht as Q
l = T.lay(128); t = g.tk(l)
def refs():  # 저장 해법을 두 조작씩 ±8 흔든 길(L은 박자뿐이라 뺌)
    out = []; D = np.arange(-8, 9, 4)
    for nm, (L, th) in T.SOL[128].items():
        ly = T.itemlay(128) if nm == 'item' else l; c = np.array([L, th[0]-L, th[1]-th[0], th[2]-th[1], th[3]-th[2]]); C = []
        for i, j in itertools.combinations(range(5), 2):
            for a in D:
                for b in D: q = c.copy(); q[i] += a; q[j] += b; C.append(q)
        C = np.unique(np.array(C), axis=0); C = C[(C >= 0).all(1)]; q = F.run(ly, *C.T, maxf=700, trace=True); tr = np.stack([x[:2] for x in q['tr']]); fr = np.where(q['res'] > 0, q['fr'], len(tr))
        for e in range(len(C)): out.append(tr[:fr[e]:2, :, e])
    return np.vstack(out)
def controls(r, n): return r.integers(0, 300, n), r.integers(20, 210, n), r.integers(3, t+1, n), r.integers(1, 190, n), r.integers(3, t+10, n)
if __name__ == '__main__':
    t0 = time.time(); K = refs(); H = np.zeros((g.W+400, g.H+400), bool); I = (K + 200).astype(int); I = I[((I >= 0) & (I < H.shape)).all(1)]; H[I[:, 0], I[:, 1]] = True
    from scipy.ndimage import distance_transform_edt as edt; DT = edt(~H); print('refs', len(K), round(time.time()-t0), flush=True); r = np.random.default_rng(0); O = []
    for TF in range(60, 330, 10):
        for _ in range(3):
            C = controls(r, 200000); A = C[1]; B = A + C[2]; A2 = B + C[3]; B2 = A2 + C[4]; lt = dict(l, rescue=[dict(p=(float(TF), 0.), ang=0., speed=0., len=1.)])
            q = Q.run(lt, A, B, A2=A2, B2=B2, L=0, maxf=1000, shift=C[0]); k = np.flatnonzero(q['resc'])
            if not len(k): continue
            z = F.run(l, *[c[k] for c in C], maxf=TF + 1, trace=True); p = np.stack([x[:2] for x in z['tr']])[TF]; d = DT[np.clip((p[0]+200).astype(int), 0, H.shape[0]-1), np.clip((p[1]+200).astype(int), 0, H.shape[1]-1)]; O.append(np.c_[np.full(len(k), TF), p.T, d, np.stack([c[k] for c in C], 1), q['fr'][k], B2[k] > TF])
        if O: X = np.vstack(O); X = X[X[:, 0] == TF]; print(TF, 'tow wins', len(X), 'sep>24', int((X[:, 3] > 24).sum()), 'and still pushing', int(((X[:, 3] > 24) & (X[:, 10] > 0)).sum()), round(time.time()-t0), flush=True)
    np.savez('_t147h_tw.npz', X=np.vstack(O))
