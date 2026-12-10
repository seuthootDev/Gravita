# T96m 릴레이 최종 후보: Goal 비율·결과·퍼즐 그대로 + 이웃 훑기. 사용: python t96m_nb2.py [nb]
import sys, numpy as np, t96m as K, t96m_lane as L, t96m_relay as Rl
FIN = dict(X=(2133, 426), D=(-250, -255), phi=140.0, rows=2, n=2, sp=122.0, h=109.0, cls=0, sgn=-1, s0=77.0, gy=60.0, W=2280, wr=34.0)
R, r0, w, C = L.entries(); star = r0['got'][w].astype(bool)
def show(kw, nm=''):
    e = Rl.evalk(kw, C)
    if e is None: return '%s geom-' % nm
    q = e[1]; win = q['res'] == 1
    return '%s %.3f star %d/%d %s' % (nm, e[0], (win & star).sum(), star.sum(), {K.NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))})
if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1] == "nb"):
    lay = Rl.relay(**FIN); print('G', lay['G'], 'worm', [(w_['p'], w_.get('r')) for w_ in lay['worm'][2:]]); print('planets', [(p['p'], p['spin']) for p in lay['planets'][2:]])
    print(show(FIN, 'final'))
    e = Rl.evalk(FIN, C); q = e[1]; win = q['res'] == 1; print('finale frames', np.percentile(q['fr'][win]-r0['fr'][w][win], [0, 50, 100]))
    print('puzzle', L.puzzle_check(lay))
    if len(sys.argv) > 1 and sys.argv[1] == "nb":
        for nm, d in (('x-30', dict(X=(FIN['X'][0]-30, FIN['X'][1]))), ('x+30', dict(X=(FIN['X'][0]+30, FIN['X'][1]))), ('y-30', dict(X=(FIN['X'][0], FIN['X'][1]-30))),
                      ('y+30', dict(X=(FIN['X'][0], FIN['X'][1]+30))), ('Dx-30', dict(D=(FIN['D'][0]-30, FIN['D'][1]))), ('Dy+30', dict(D=(FIN['D'][0], FIN['D'][1]+30))),
                      ('phi-5', dict(phi=FIN['phi']-5)), ('phi+5', dict(phi=FIN['phi']+5)), ('sp-10', dict(sp=FIN['sp']-10)), ('sp+10', dict(sp=FIN['sp']+10)),
                      ('h-10', dict(h=FIN['h']-10)), ('h+10', dict(h=FIN['h']+10)), ('wr26', dict(wr=26.0)), ('wr30', dict(wr=30.0))):
            print(show(dict(FIN, **d), nm))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'sol':
    lay = Rl.relay(**FIN)
    for nm, T in (('base', (90, 160, 485, 505)), ('star', (60, 130, 523, 671)), ('idle', (0, 0, 0, 0))):
        q = K.run(lay, np.array([T]), maxf=4000); print(nm, K.NAMES[int(q['res'][0])], int(q['fr'][0]), bool(q['got'][0]), 'fuel %.2f' % q['fuel'][0])
    q = K.run(lay, C, maxf=K.LF+3000); win = q['res'] == 1
    print('mag_f', np.percentile(q['mag_f'][win], [0, 50, 100]))
    # 탈출: 진입 뒤 0·20·40·60프레임에 남은 연료를 다 쓰면
    fr0 = r0['fr'][w]
    for d in (0, 20, 40, 60, 90):
        q = K.run(lay, C, maxf=K.LF+3000, A3=fr0 + d, B3=fr0 + d + 200); print('burn at +%d' % d, {K.NAMES[int(k)]: int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))})

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'harness':
    import json
    lay = Rl.relay(**FIN); q = K.run(lay, C, maxf=K.LF+3000)
    idx = np.random.default_rng(0).choice(len(C), int(sys.argv[3]), replace=False)
    out = [dict(thrust=[int(v) for v in (C[i] if C[i][3] > 0 else C[i][:2])], res=K.NAMES[int(q['res'][i])], fr=int(q['fr'][i]), star=bool(q['got'][i])) for i in sorted(idx)]
    json.dump(out, open(sys.argv[2], 'w')); print(len(out), {k: sum(1 for x in out if x['res'] == k) for k in ('WIN', 'PLANET', 'MAP_OUT')})
