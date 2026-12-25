# T156e 탐침: 초대질량 곁을 v·옆 거리별로 지나갈 때 감는 각(도)·가장 가까운 거리·결과
import sys, math, numpy as np, sim42 as M
def run(v, lat, a=300., T=1500):
    l = dict(ship=(0., 0.), v0=(v, 0.), wb=(-4000, -4000, 8000, 8000), fuel=.1, margin=0., vmax=v,
             smbh=[dict(p=(a, lat), phase=0.)])
    q = M.run(l, [10**6], [10**6], maxf=T, trace=True)
    X = np.array([[z[i][0] for i in range(4)] for z in q['tr']])
    d = np.hypot(X[:, 0]-a, X[:, 1]-lat); th = np.unwrap(np.arctan2(X[:, 1]-lat, X[:, 0]-a))
    ins = np.where(d < 390)[0]
    w = math.degrees(th[ins[-1]] - th[ins[0]]) if len(ins) else 0
    return int(q['res'][0]), int(q['fr'][0]), round(w), round(float(d.min())), len(ins)
if __name__ == "__main__":
 for v in map(float, sys.argv[1].split(',')):
    out = []
    for lat in range(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])):
        out.append((lat,) + run(v, float(lat)))
    print('v', v); [print('  ', o) for o in out]
