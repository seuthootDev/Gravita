# T128d Stage 89 본 맵 1 + 방(sim33): 출발 L × 늦은 밀기 시작 A × 길이 N1 × 방 밀기 Nr(코어 frame부터) → 포인트.
# 사용: python t128dx.py m1 [Lstep] | sol L A N1 Nr
import sys, numpy as np, sim33, t128d_lay as Y
AS = np.arange(193, 211, 3); N1S = np.arange(5, 25); NRS = np.arange(36, 64)


def run_m1(L, As=AS, N1s=N1S, Nrs=NRS):
    """L 하나: 표 [A, N1, Nr] 포인트(-1 = 실패, -2 = 본 맵 1에서 코어 못 감), cap[A, N1], cf[A, N1]."""
    AA, NN = [g.ravel() for g in np.meshgrid(As, N1s, indexing='ij')]
    o = sim33.run(Y.main1(room_on=False), L + AA, L + AA + NN, L=L, maxf=L+700)
    ok = o['res'] == 17; cf = o['core_f'].astype(int); cap = o['cap_n'] > 0
    T = np.full((len(AA), len(Nrs)), -2)
    idx = np.where(ok)[0]
    if len(idx):
        k = len(Nrs)
        o2 = sim33.run(Y.main1(), np.repeat(L + AA[idx], k), np.repeat(L + AA[idx] + NN[idx], k),
                       A2=np.repeat(cf[idx], k), B2=np.repeat(cf[idx], k) + np.tile(Nrs, len(idx)), L=L, maxf=int(cf[idx].max()) + 900)
        T[idx] = np.where(o2['res'] == 16, o2['pt'], -1).reshape(len(idx), k)
    sh = (len(As), len(N1s))
    return T.reshape(sh + (len(Nrs),)), cap.reshape(sh), cf.reshape(sh), ok.reshape(sh)


def m1(step=6):
    Ls = list(range(0, Y.PER, step)); win = []; nocap = 0; tot = 0
    for L in Ls:
        T, cap, cf, ok = run_m1(L)
        a = (T == 0).any(2)
        nocap += int((a & ~cap).sum()); tot += int(a.sum()); win.append(a.any())
        caps = ok & cap
        print('L%3d' % L, 'cap %2d/%2d' % (caps.sum(), ok.sum()), 'E%%300 %s' % (sorted(set((cf[caps] % 300 // 20 * 20).tolist())) if caps.any() else '-'),
              'win(A,N1) %d' % a.sum(), ('N1 %d-%d' % (N1S[a.any(0)].min(), N1S[a.any(0)].max())) if a.any() else '')
    print('answer L', ''.join('#' if w else '.' for w in win), sum(win), '/', len(Ls), 'combos', tot, 'without capsule', nocap)


def sol(L, A, N1, Nr):
    lay = Y.main1()
    o = sim33.run(Y.main1(room_on=False), [L+A], [L+A+N1], L=L, maxf=L+700); cf = int(o['core_f'][0])
    o2 = sim33.run(lay, [L+A], [L+A+N1], A2=[cf], B2=[cf+Nr], L=L, maxf=cf+900)
    print('core_f', cf, 'cap', int(o['cap_n'][0]), 'fuel@core %.1f' % (o['fuel'][0]*60), 'res', o2['res'][0], 'pt', o2['pt'][0], 'pt_f', o2['pt_f'][0])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm1': m1(int(a[1]) if len(a) > 1 else 6)
    if a[0] == 'sol': sol(*map(int, a[1:5]))
