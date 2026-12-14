# INBOX 93 바늘: 태양 렌즈 뒤 길이 모이는 곳(카우스틱) 찾기 — 웜홀 입구 후보마다 (n0,a)별 이기는 연속 n1 길이
import numpy as np, sim33, t132c_lay as T, time, sys
from scipy.ndimage import binary_dilation
t0 = time.time(); CS = 10; R = int(sys.argv[1]) if len(sys.argv) > 1 else 2
n0s = (22, 26, 30); As = np.arange(200, 300, 3); N1 = np.arange(4, 70)
P = np.array([(n0, a, n1) for n0 in n0s for a in As for n1 in N1])
lb = T.lay(fuel=5.0, sun=dict(T.SUN, period=0), tanker=None, seal=None, worm=False, G=None, pm=False)
r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); nf = len(tr)
S = T.SUN['p']; d = np.hypot(X-S[0], Y-S[1])
past = np.maximum.accumulate(d < 150, axis=0)                       # 플레어 영역을 지난 뒤
alive = np.arange(nf)[:, None] < np.where(r['res'] != 0, r['fr'], nf)[None, :]
gx = np.clip((X/CS).astype(int), 0, 143); gy = np.clip((Y/CS).astype(int), 0, 75)
nP = len(P); post = np.zeros((nP, 76, 144), bool); pre = np.zeros_like(post)
k = np.broadcast_to(np.arange(nP), X.shape)
m = alive & past; post[k[m], gy[m], gx[m]] = True
m = alive & ~past; pre[k[m], gy[m], gx[m]] = True
st = np.zeros((1, 2*R+1, 2*R+1), bool); yy, xx = np.mgrid[-R:R+1, -R:R+1]; st[0] = xx**2+yy**2 <= R*R+1
post = binary_dilation(post, st); pre = binary_dilation(pre, st)
hit = post & ~pre                                                     # (traj, gy, gx)
H = hit.reshape(len(n0s), len(As), len(N1), 76, 144)
# 연속 n1 최장
run = np.zeros(H.shape[:2]+H.shape[3:], int); cur = np.zeros_like(run)
for j in range(len(N1)):
    cur = np.where(H[:, :, j], cur+1, 0); run = np.maximum(run, cur)
good = (run >= 8).sum((0, 1)); best = run.max((0, 1))
idx = np.argsort(-good.ravel())[:25]
print('time', round(time.time()-t0), 'cur entrance cell', good[9, 70], best[9, 70])
for q in idx:
    yy_, xx_ = divmod(q, 144); print((xx_*CS+5, yy_*CS+5), 'n(a) run>=8', int(good[yy_, xx_]), 'max run', int(best[yy_, xx_]))
np.save("../../_tmp/t93_run.npy", run)
