# T132f 2단계: 배치 하나에 레이저 자리(x)·위상을 훑어 "안 맞은 WIN"을 지우고 맞은 WIN을 남기는 것 고르기
# python t132f_lz.py <json> <idx>
import sys, json, time, numpy as np, sim33, t132f_rs as R
def lz(lay, xs=(240, 320, 400, 480), phs=np.arange(0, 240, 6)):
    base = dict(lay, turret=[t for t in lay['turret'] if t['kind'] != 'laser'])
    res, fz, used = R.ev(base); W = res == 1
    print('no laser W', W.sum(), 'nofrz', (W & (fz == 0)).sum(), flush=True)
    out = []
    y0 = lay['ship'][1]
    for x in xs:
        for s in (-1, 1):
            for ph in phs:
                l = dict(base, turret=base['turret'] + [dict(kind='laser', p=(float(x), y0 + s*220), aim=90.0 if s < 0 else -90.0, reach=340.0, period=240, phase=round(ph/60, 4))])
                r2, f2, _ = R.ev(l); W2 = r2 == 1
                nf = (W2 & (f2 == 0)).sum(); out.append((float(W2.sum()*(1-nf/max(W2.sum(), 1))**3), int(W2.sum()), int(nf), x, s, int(ph)))
    out.sort(key=lambda o: -o[0]); return out
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); lay = d[int(sys.argv[2])][1]; t0 = time.time()
    o = lz(lay)
    for x in o[:8]: print(x)
    print('sec', round(time.time()-t0))
