# 별 자리별 별 띠 두께(L=10, A×N 1프레임): python _t132i_starband.py
import json, numpy as np, sim33, t132i_s3 as S3
l = json.load(open('t132i_final.json')); L = 10
AS = np.arange(150, 300); NS = np.arange(20, 66); a, n = np.meshgrid(AS, NS, indexing='ij')
def runs(M, axis):
    R = np.zeros(M.shape, int); M2 = np.moveaxis(M, axis, 0); R2 = np.moveaxis(R, axis, 0)
    for j in range(M2.shape[1]):
        k = 0
        while k < M2.shape[0]:
            if M2[k, j]:
                e = k
                while e < M2.shape[0] and M2[e, j]: e += 1
                R2[k:e, j] = e - k; k = e
            else: k += 1
    return R
cands = [(1370, 530), (1430, 410), (1410, 470), (1350, 670), (1330, 690), (1450, 570), (1410, 630), (1250, 650), (1190, 690), (1490, 510), (1390, 490), (1310, 590), (1290, 610), (1510, 450), (630, 690)]
for st in cands:
    l['star'] = list(map(float, st)); q = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500)
    S = ((q['res'] == 1) & q['got']).reshape(a.shape)
    if not S.any(): print(st, 'none'); continue
    m = np.minimum(runs(S, 0), runs(S, 1)); j = np.unravel_index(np.argmax(m), m.shape)
    print(st, 'best min(Aband,Nband)', int(m[j]), 'at A N', int(AS[j[0]]), int(NS[j[1]]), 'star cells', int(S.sum()), flush=True)
