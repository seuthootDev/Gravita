# INBOX 2026-12-14 17:50 Stage 45 피날레: 수평 바람 띠(180°)가 맵 폭을 거의 다 씀, 길 끝 정서쪽 → 정거장 → Goal.
#  출구를 x ≥ 1110에 두면 약화(아이템) 퍼즐 실패 줄이 길 입구에 실려 새 WIN(2~178) → 출구 = 깨끗한 가장 오른쪽 (1080,800), 길이 동쪽 끝까지 가 U턴(mk4).
#  t96y45(sim31) 위에 배치만 바꿈. 사용: python t45w.py try '{json}' [puz] | fin | harness out.json n
import sys, json, time, numpy as np
import t96y45 as Y
K = Y.K
def mk(q):
    """q = dict(ox,oy(출구), ry(길 끝 y), rx(길 끝 x), xw(띠 서쪽 끝), xe(띠 동쪽 끝), Y(띠 가운데), h, acc, gx, gy, nch)"""
    ox, oy, rx, ry = q['ox'], q['oy'], q['rx'], q['ry']
    rail = [[ox, oy], [ox + 8, oy + 55], [rx + 25, ry], [rx, ry]]
    L = q['xe'] - q['xw']; belts = [((q['xw'] + q['xe'])/2, q['Y'], L, q['h'], 180.0, q['acc'])]
    n = q['nch']; xs = np.linspace(rx - 60, q['gx'] + 90, n) if n else []
    return dict(H=q.get('H', 1040), X1=(ox, oy), rail=rail, belts=belts, ch=[(float(round(x)), float(q['Y'])) for x in xs], G=(q['gx'], q['gy']), vmax=900.0)
Q = dict(ox=1300, oy=780, rx=1265, ry=875, xw=70, xe=1275, Y=875, h=110, acc=120, gx=60, gy=875, nch=5)
def f(c, e=None): return round(float((Y.run(c, e)['res'] == 1).mean()), 4)
if __name__ == '__main__' and sys.argv[1] == 'try':
    q = dict(Q, **json.loads(sys.argv[2])) if len(sys.argv) > 2 else Q; c = mk(q); t = time.time()
    print(Y.ev(c, puz='puz' in sys.argv))
    print('drop belt', f(dict(c, belts=[])), 'rail', f(dict(c, rail=None)), 'stations', f(dict(c, ch=[])))
    print('stations pass', Y.stations(c))
    print('%.0fs' % (time.time() - t))
def with_st(c, e=None, n=5):
    """정거장 n개 = 길 끝 서쪽 60px부터 Goal 동쪽 120px까지 고르게, y = 그 x에서 궤적 가운데"""
    o, P = Y.paths(c, e); xs = np.linspace(c['rail'][-1][0] - 80, c['G'][0] + 140, n); ch = []
    for x in xs:
        P2 = [p[p[:, 1] > c['rail'][-1][1] - 60] for p in P]   # 띠 구간만(동쪽 길 y 815 제외)
        v = [p[np.argmin(abs(p[:, 0] - x)), 1] for p in P2 if len(p) and abs(p[:, 0] - x).min() < 8]
        ch.append((int(round(x)), int(round(np.median(v))) if v else c['G'][1]))
    return dict(c, ch=ch)
def mk4(ox, oy, ty, ry, Yc, gy, acc=300, h=110, xw=70, xe=1330):
    rail = [[ox, oy], [ox + 10, ty - 10], [ox + 50, ty], [1300, ty], [1335, ty + 12], [1348, (ty + ry)/2], [1335, ry - 10], [1305, ry], [1275, ry]]
    return dict(H=1040, X1=(ox, oy), rail=rail, belts=[((xw + xe)/2, Yc, xe - xw, h, 180.0, acc)], ch=[], G=(60, gy), vmax=900.0)
P_FIN = (1080, 800, 815, 890, 885, 880)   # 출구 (1080,800) · 동쪽 길 y 815 · 길 끝 (1275,890) 정서쪽 · 띠 가운데 y 885 두께 110 x 70~1330 · Goal (60,880)
if __name__ == '__main__' and sys.argv[1] in ('fin', 'harness'):
    FIN = with_st(mk4(*P_FIN)); Y.FIN = FIN
if __name__ == '__main__' and sys.argv[1] == 'fin':
    t = time.time(); c = FIN; print(json.dumps(c)); print(Y.ev(c, puz=True))
    print('drop: belt', f(dict(c, belts=[])), 'rail', f(dict(c, rail=None)), 'stations', f(dict(c, ch=[])))
    print('stations pass', Y.stations(c))
    nb = lambda k, d: dict(c, belts=[tuple(b[i] + (d if i == k else 0) for i in range(6)) for b in c['belts']])
    for nm, cc in (('belt y-8', nb(1, -8)), ('belt y+8', nb(1, 8)), ('acc-20', nb(5, -20)), ('acc+20', nb(5, 20)), ('ang-3', nb(4, -3)), ('ang+3', nb(4, 3)),
                   ('G y-10', dict(c, G=(c['G'][0], c['G'][1] - 10))), ('G y+10', dict(c, G=(c['G'][0], c['G'][1] + 10)))):
        print('neighbour', nm, f(cc))
    print('push (d,n) all / of-nopush-wins', Y.push(c))
    e = Y.E(); o0 = Y.run(c, e); w = o0['res'] == 1; ff = (o0['fr'] - e[:, 6])[w]; print('finale frames', np.percentile(ff, [0, 50, 100]))
    for nm, L, (a, b, a2, b2) in K.SOL:
        o = K.S.run(Y.lay(c, L, nm == 'item'), [a], [b], A2=[a2], B2=[b2], maxf=4000)
        print('sol', nm, K.NAMES.get(int(o['res'][0])), 'engine fr', int(o['fr'][0]) + L + 1, 'star', bool(o['got'][0]), 'fin_f', int(o['fin_f'][0]) + L, 'fuel %.2f' % o['fuel'][0])
    print('%.0fs' % (time.time() - t))
if __name__ == '__main__' and sys.argv[1] == 'harness':
    sys.argv = [sys.argv[0], 'harness'] + sys.argv[2:]
    exec(compile(open(Y.__file__, encoding='utf-8').read().split("if __name__ == '__main__' and sys.argv[1] == 'harness':")[1].split('\ndef ')[0].replace('\n    ', '\n'), 'h', 'exec'), dict(Y.__dict__, FIN=FIN, sys=sys))
