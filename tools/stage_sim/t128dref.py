# T128d 본 맵 2 다듬기: 후보 하나 근처(행성 M 자리·반사판 각·Goal·연료)를 흔들어 답 WIN·약화 배율·방치·요소 없음을 잼.
# 사용: python t128dref.py <HIT 파일> <seed> <초>
import sys, time, json, numpy as np
import t128d


def evq(lay, el, G):
    lg = dict(lay, G=G); F = int(round(lay['fuel']*60))
    t, idle, Ns = t128d.tab(t128d.with_el(lg, el), As=range(0, 151, 3))
    w = int(t.sum())
    if w < 150 or idle == 1: return None
    dn = int(t128d.tab(t128d.pl(t128d.with_el(lg, el), 'gravity_down'), As=range(0, 151, 3))[0].sum())
    if dn < 2*w: return dict(win=w, down=dn)
    nb = int(t128d.tab(lg, Nmax=int(F*1.5), ship_items=('fuel_boost',))[0].sum())
    bf, _ = t128d.bounce_f(t128d.with_el(lg, el))
    As = np.arange(0, 151, 3); pre = int(t[As < bf].sum())
    return dict(win=w, down=dn, noel=nb, bounce=bf, pre=pre, hold=int(t[:, -1].sum()))


if __name__ == '__main__':
    d = json.loads([l for l in open(sys.argv[1], encoding='utf-8') if l.startswith('HIT')][0].split(' ', 4)[4])
    rng = np.random.default_rng(int(sys.argv[2])); t0 = time.time()
    while time.time() - t0 < float(sys.argv[3]):
        lay = json.loads(json.dumps(d['lay'])); el = dict(d['el']); G = list(d['G'])
        pm = lay['planets'][0]['p']; lay['planets'][0]['p'] = [round(pm[0] + rng.uniform(-50, 50), 1), round(pm[1] + rng.uniform(-50, 50), 1)]
        el['ang'] = round(el['ang'] + rng.uniform(-0.15, 0.15), 2); el['p'] = [round(el['p'][0], 1), round(el['p'][1], 1)]
        G = [round(G[0] + rng.uniform(-50, 50)), round(G[1] + rng.uniform(-40, 40))]
        lay['fuel'] = float(rng.choice([0.45, 0.5, 0.55, 0.6]))
        r = evq(lay, el, G)
        if r and 'noel' in r and r['noel'] == 0:
            print('OK', json.dumps(r), json.dumps(dict(lay=lay, el=el, G=G)), flush=True)
