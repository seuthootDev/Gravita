# T156d(넷째 바퀴, 펄서 없는 본 맵 1): 본 맵 1(블랙홀 코어) 표 — L 0..719 × A 0..150/2 × N 2..탱크 → 코어 칸 W, 코어 도착 frame C(절대), 남은 연료 F(f). python t152d_m1.py <in.json> → _t156d_m1.npz
import sys, json, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; TF = int(round(l['tf']*60)); AS = np.arange(0, 151, 2); NS = np.arange(2, TF + 1)
a, n = [x.ravel() for x in np.meshgrid(AS, NS, indexing='ij')]; R = []; C = []; F = []
for Ls in np.array_split(np.arange(g.PER), 12):
    q = g.go(l, g.fl_((Ls, a, n, a*0, a*0)), 1); R.append(q['res']); C.append(q['core_f']); F.append(q['fuel'])
sh = (g.PER, len(AS), len(NS)); W = np.concatenate(R).reshape(sh) == 17; C = np.concatenate(C).reshape(sh) + np.arange(g.PER)[:, None, None]; F = np.floor(np.concatenate(F).reshape(sh)*60 + 1e-6).astype(int)
print('core L %.3f cells %d' % (W.any((1, 2)).mean(), W.sum()), 'left fuel pct', np.percentile(F[W], [0, 10, 50, 90, 100]), 'N used', NS[W.any((0, 1))][[0, -1]], 'A', AS[W.any((0, 2))][[0, -1]])
print('core frame - L', np.percentile((C - np.arange(g.PER)[:, None, None])[W], [0, 50, 100])); np.savez('_t156d_m1.npz', W=W, C=C, F=F, AS=AS, NS=NS)
