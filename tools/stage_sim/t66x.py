# T66 길이 N별 레일 위 y=Y 통과 프레임(출발 기준, 소행성 없음) + 내린 프레임. python t66x.py "<lay>" Y Fs
import sys, numpy as np, sim16 as S
lay = eval(sys.argv[1]); Yc = float(sys.argv[2]); Fs = float(sys.argv[3]); F = int(round(Fs*60)); Ns = np.arange(0, F+1, 10)
o = S.run(dict(lay, ast=[], G=None, fuel=Fs), np.zeros(len(Ns), int), Ns, L=0, maxf=900, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
for j, N in enumerate(Ns):
    s = np.sign(Y[:, j]-Yc); c = np.nonzero(s[1:] != s[:-1])[0]
    print(N, 'cross', [(int(k), int(X[k, j])) for k in c[:3]], 'board', int(o['board_f'][j]), 'exit', int(o['exit_f'][j]), 'res', int(o['res'][j]), int(o['fr'][j]))
