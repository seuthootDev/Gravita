# T28 Goal 후보 정밀 평가(n2 포함). WIN(연료 70~95%) / 정거장 끔(n1+n2 ≤ 지급량, 급유 자리) / 정거장 끔 두 구간(둘째 시작 자유) / 끄기들.
# 사용: python t28e.py "<lay>" "[(gx,gy),...]" [Lstep]
import sys, numpy as np, sim11 as S
import os
MAXF = 1300; TWO = bool(os.environ.get('TWO'))


def seg(lay, L, n1, n2, **kw):
    A = np.full(len(n1), L); o1 = S.run(lay, A, L+n1, L=L, maxf=L+MAXF)
    A2 = np.where(o1['charge_f'] >= 0, o1['charge_f']+1, 10**7)
    return S.run(lay, A, L+n1, L=L, A2=A2, B2=A2+n2, maxf=L+MAXF, **kw)


def evaluate(lay, Lstep=3):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; PER = int(round((pu['on']+pu['off'])*60))
    N1, N2 = np.meshgrid(np.arange(0, F+1), np.arange(0, F+31, 2), indexing='ij'); n1 = N1.ravel(); n2 = N2.ravel()
    lim = n1 + n2 <= F; big = np.full(len(n1), 10**6)
    r = dict(win=0, win_band=0, Lrows=0, chg_off=0, two=0, pulsar_off=0, always_on=0, refl_off=0, grav_off=0)
    on = dict(lay, pulsar=[dict(pu, on=9.0, off=0.0)])
    for L in range(0, PER, Lstep):
        o = seg(lay, L, n1, n2); w = o['res'] == 1
        r['win'] += int(w.sum()); r['win_band'] += int((w & (o['used'] >= 0.7) & (o['used'] <= 0.95)).sum()); r['Lrows'] += int(w.any())
        r['chg_off'] += int((seg(lay, L, n1[lim], n2[lim], charger_on=False)['res'] == 1).sum())
        if L % (Lstep*2) == 0:
            for k, ly, kw in (('pulsar_off', lay, dict(pulsar_on_flag=False)), ('always_on', on, {}), ('refl_off', lay, dict(refl_on=False)), ('grav_off', lay, dict(grav=False))):
                r[k] += int((seg(ly, L, n1, n2, **kw)['res'] == 1).sum())
        if TWO and L % (Lstep*2) == 0:
            A1 = []; B1 = []; A2 = []; B2 = []
            for a in range(0, F+1, 3):
                for b in range(0, F-a+1, 4):
                    for a2 in range(L+a+1, L+a+900, 6): A1.append(L); B1.append(L+a); A2.append(a2); B2.append(a2+b)
            r['two'] += int((S.run(lay, np.array(A1), np.array(B1), L=L, A2=np.array(A2), B2=np.array(B2), maxf=L+MAXF, charger_on=False)['res'] == 1).sum())
    return r


if __name__ == '__main__':
    lay = eval(sys.argv[1]); Ls = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    for g in eval(sys.argv[2]): print(g, evaluate(dict(lay, G=g), Ls), flush=True)
