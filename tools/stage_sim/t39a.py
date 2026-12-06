# T39 후보 분석: 창을 SHIFT프레임 앞당긴 배치의 출발 창, 길이 표, 창 밖 실패 이유, 달 각도, 필수성.
import json, numpy as np
from sim9m import run, DT
from t39 import table, good
C = {"ship": [80, 299], "v0": [71, -7], "fuel": 1.2, "planets": [{"p": [386, 444], "cls": 1}, {"p": [749, 339], "cls": 0}],
     "moons": [{"c": 0, "cls": 1, "R": 173, "w": -0.201, "ph": 2.5991}, {"c": 1, "cls": 2, "R": 140, "w": -0.283, "ph": 0.0833}], "G": [660, 560]}
def shifted(shift):
    lay = json.loads(json.dumps(C))
    for m in lay['moons']: m['ph'] = round((m['ph'] + m['w']*shift/60) % (2*np.pi), 4)
    return lay
if __name__ == '__main__':
    import sys
    SHIFT = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    lay = shifted(SHIFT); print(json.dumps(lay))
    Ls, lens, W, r = table(lay, 0, 600, 1, 1)
    gl, best, bs = good(Ls, lens, W, 1); print('window', best, bs, 'holdwin', int(W[:, -1].sum()))
    res = r['res'].reshape(len(Ls), len(lens)); used = r['used'].reshape(len(Ls), len(lens))
    for L in list(range(0, 600, 10)):
        i = L; row = W[i, :-1]; wl = [lens[j] for j in range(len(row)) if row[j]]
        print(L, 'win lens', (min(wl), max(wl), len(wl)) if wl else '-', 'hold', bool(W[i, -1]), 'res(hold)', res[i, -1], 'res(len30)', res[i, 29])
    for k, m in enumerate(lay['moons']):
        for L in (bs[0], bs[1]):
            a = (m['ph'] + m['w']*L*DT) % (2*np.pi); print('moon', k, 'L', L, 'deg(screen, 0=right,90=down)', round(np.degrees(a)))
    Lv = np.arange(0, 2000); ff = 72
    for name, mo in (('A off', [False, True]), ('B off', [True, False])):
        rr = run(lay, Lv, Lv, Lv+10**6, moon_on=mo, maxf=2600); print(name, 'hold wins', int((rr['res'] == 1).sum()))
    nog = dict(lay, planets=[], moons=[]); rr = run(nog, [0], [0], [10**6], maxf=2600); print('no gravity hold', rr['res'])
    rr = run(lay, [0], [0], [0], maxf=7000); print('idle', rr['res'], rr['fr'])
