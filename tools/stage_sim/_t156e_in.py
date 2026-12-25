# T156e: 영향권 안 접선 출발(은하수 길 출구가 초대질량 곁) — r0·각 오프셋별 감는 각
import sys, math, numpy as np, sim42 as M
def run(v, r, tilt=0., T=1500):  # 블랙홀 (0,0), 우주선 (0,-r), 방향 +x에서 tilt도(+ = 바깥쪽)
    a = math.radians(-tilt)
    l = dict(ship=(0., -r), v0=(v*math.cos(a), v*math.sin(a)), wb=(-4000, -4000, 8000, 8000), fuel=.1, margin=0., vmax=v,
             smbh=[dict(p=(0., 0.), phase=0.)])
    q = M.run(l, [10**6], [10**6], maxf=T, trace=True)
    X = np.array([[z[i][0] for i in range(4)] for z in q['tr']])
    d = np.hypot(X[:, 0], X[:, 1]); th = np.unwrap(np.arctan2(X[:, 1], X[:, 0]))
    out = np.where(d >= 390)[0]; k = out[0] if len(out) else len(d)-1
    return int(q['res'][0]), int(q['fr'][0]), round(math.degrees(th[k]-th[0])), round(float(d[:k+1].min())), int(k), X
if __name__ == '__main__':
    for v in map(float, sys.argv[1].split(',')):
        print('v', v, 'r0', round(27e6/v/v), [(r,) + run(v, r)[:5] for r in np.arange(*map(float, sys.argv[2].split(',')))])
