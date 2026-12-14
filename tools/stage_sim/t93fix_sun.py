# INBOX 93 바늘: 태양 자리 S마다 서북쪽 입구 후보(서쪽으로 가는 길)의 (n0,a)별 연속 n1 ≥ 6 수
import os, numpy as np, sim33, t132c_lay as T, time, sys
from scipy.ndimage import binary_dilation
CS = 10; R = 2
n0s = (22, 26, 30); As = np.arange(200, 300, 3); N1 = np.arange(4, 45)
P = np.array([(n0, a, n1) for n0 in n0s for a in As for n1 in N1]); nP = len(P)
st = np.zeros((1, 5, 5), bool); yy, xx = np.mgrid[-2:3, -2:3]; st[0] = xx**2+yy**2 <= 5
def caus(S, west=True):
    lb = T.lay(fuel=0.4, sun=dict(T.SUN, p=S, period=0), tanker=None, seal=None, worm=False, G=None, pm=False, vmax=float(os.environ.get('VMAX', 600)))
    r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); VX = np.array([t[2] for t in tr]); VY = np.array([t[3] for t in tr]); nf = len(tr)
    d = np.hypot(X-S[0], Y-S[1]); past = np.maximum.accumulate(d < 150, axis=0)
    alive = np.arange(nf)[:, None] < np.where(r['res'] != 0, r['fr'], nf)[None, :]
    ang = np.degrees(np.arctan2(VY, VX)); sp = np.hypot(VX, VY); okdir = (((ang < -163) | (ang > 173)) & (sp > 175) & (sp < 215)) if os.environ.get('VF') else (sp > 0)   # VF = 지금 출구 사슬이 받는 속도 다발만
    gx = np.clip((X/CS).astype(int), 0, 143); gy = np.clip((Y/CS).astype(int), 0, 75)
    post = np.zeros((nP, 76, 144), bool); pre = np.zeros_like(post); k = np.broadcast_to(np.arange(nP), X.shape)
    m = alive & past & okdir; post[k[m], gy[m], gx[m]] = True
    m = alive & ~past; pre[k[m], gy[m], gx[m]] = True
    hit = binary_dilation(post, st) & ~binary_dilation(pre, st)
    H = hit.reshape(len(n0s), len(As), len(N1), 76, 144)
    run = np.zeros(H.shape[:2]+H.shape[3:], int); cur = np.zeros_like(run)
    for j in range(len(N1)): cur = np.where(H[:, :, j], cur+1, 0); run = np.maximum(run, cur)
    g = ((run >= 6) & ~H[:, :, -1]).sum((0, 1))   # 상한 있는 띠만(끝 n1까지 이기면 꾹)
    yy, xx = np.mgrid[0:76, 0:144]; Xc = xx*CS+5; Yc = yy*CS+5
    m = (np.hypot(Xc-S[0], Yc-S[1]) > float(os.environ.get('MIND', 200))) & (Xc > 60) & (Yc > 50) & (Yc < 700) & (np.hypot(Xc-300, Yc-420) > 200)
    g = np.where(m, g, -1); idx = np.argsort(-g.ravel())[:int(os.environ.get('TOP', 3))]
    return [(int(Xc.ravel()[i]), int(Yc.ravel()[i]), int(g.ravel()[i])) for i in idx]
if __name__ == '__main__':
    t0 = time.time(); res = []
    xs = [float(v) for v in sys.argv[1].split(',')]; ys = [float(v) for v in sys.argv[2].split(',')]
    for sx in xs:
        for sy in ys:
            c = caus((sx, sy)); res.append((c[0][2], (sx, sy), c)); print((sx, sy), c, round(time.time()-t0), flush=True)
