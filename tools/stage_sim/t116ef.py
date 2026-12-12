# T116e Stage 70 피날레(sim29): 퍼즐(h1b, 문 = 은하수 길 입구 (948,84), GR 38 = 탑승) + 피날레 무대(FIN) → 전체 배치.
#  probe : 길 끝 상태(속력 SP0~SP1)에서 블랙홀 자리 훑기 → 꺾임 뒤 모든 속력이 함께 지나는 웜홀 입구 후보
#  chk   : 퍼즐 표 WIN 입력이 전체 배치에서 Goal에 닿는 비율 + 새 WIN + 끝없음
import os, sys, json, numpy as np
import sim29 as S
import t116ec as E
PUZ = dict(E.CANDS['h1b'], G=[948, 84], star=None, GR=38.0)
FIN = dict(rail=[(948, 84), (1040, 62), (1160, 56), (1280, 70)], zone=(948, 84), zr=72.0, vmax=400.0,
           wind=[dict(p=[1479, 93], size=[320, 90], ang=6.65, acc=400.0)],
           bh=[(1625, 320)], win=(1851, 446), wout=(2120, 150), G=(2118, 262), W=2300, H=648)
FIN.update(json.loads(os.environ.get('FIN', '{}')))


def full(f=FIN, puz=PUZ):
    lay = json.loads(json.dumps(puz))
    lay['wb'] = [0, 0, f['W'], f['H']]; lay['G'] = list(f['G']); lay['GR'] = 44.0
    lay['rail'] = [dict(pts=[list(p) for p in f['rail']])]
    lay['bh'] = [list(b) for b in f['bh']]; lay['wind'] = [dict(w) for w in f.get('wind', [])]
    n = len(lay['worm']); lay['worm'] = list(lay['worm']) + [dict(p=tuple(f['win']), partner=n + 1, off=(0.0, 0.0)), dict(p=tuple(f['wout']), partner=n, off=(0.0, 0.0))]
    lay['fin'] = dict(p=list(f['zone']), r=float(f['zr']), vmax=float(f['vmax']))
    return lay


def probe_one(start, d, bh, speeds, W=2300, H=648, maxf=900):
    out = []
    for s in speeds:
        lay = dict(fuel=0.01, ship=list(start), v0=[d[0]*s, d[1]*s], planets=[], bh=[list(bh)], G=None, star=None, wb=(0, 0, W, H))
        o = S.run(lay, [0], [0], L=0, maxf=maxf, trace=True)
        P = np.array([(t[0][0], t[1][0]) for t in o['tr']]); fr = int(o['fr'][0])
        out.append((P[:fr - 1] if fr > 0 else P, int(o['res'][0])))
    return out


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'chk'
    if arg == 'probe':
        R = np.array(FIN['rail'], float); st = R[-1]; d = (R[-1] - R[-2])/np.hypot(*(R[-1] - R[-2])); V = float(FIN['vmax'])
        T = float(os.environ.get('TURN', 200)); res = []
        for bx in range(1350, 2000, 20):
            for by in range(100, 600, 20):
                lay = dict(fuel=0.01, ship=list(st), v0=list(d*V), vmax=V, planets=[], bh=[[bx, by]], G=None, star=None, wb=(0, 0, FIN['W'], FIN['H']))
                o = S.run(lay, [0], [0], L=0, maxf=900, trace=True)
                P = np.array([(t[0][0], t[1][0]) for t in o['tr']]); fr = int(o['fr'][0]); P = P[:fr - 1] if fr > 0 else P
                if len(P) < 20: continue
                v = np.diff(P, axis=0); h = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); tc = np.degrees(np.abs(h - h[0]))
                dist = np.hypot(P[1:, 0] - bx, P[1:, 1] - by)
                k = np.where((tc >= T) & (dist >= 90))[0]
                if not len(k): continue
                i = k[0]; q = P[i + 1]
                if not (1180 < q[0] < 2250 and 60 < q[1] < 590): continue
                res.append((round(float(dist[:i].min())), bx, by, i, q.round().tolist(), round(float(tc.max())), int(o['res'][0]), fr))
        res.sort(key=lambda r: -r[0])
        for r in res[:30]: print(r)
        sys.exit()
    LAYF = full()
    if arg == 'lay': print(json.dumps(LAYF)); sys.exit()
    LST = int(os.environ.get('CLST', 5))
    Ls = np.arange(0, 300, LST); As = np.arange(0, 21, 1)
    E.MAXF = 1500; Wp1, Wp2 = E.table(PUZ, Ls, As)
    E.MAXF = int(os.environ.get('FMAXF', 2600)); Wf1, Wf2 = E.table(LAYF, Ls, As)
    inn = (np.arange(1, E.nf + 1)[None, None, :, None] + np.arange(1, E.N2MAX + 1)[None, None, None, :]) <= E.nf
    pw = Wp2 & ~inn; fw = Wf2
    print('퍼즐 WIN', int(pw.sum()), '→ Goal', int((pw & fw).sum()), f'{(pw & fw).sum()/max(1, pw.sum()):.3f}', '| 새 WIN(두 번)', int((fw & ~pw).sum()),
          '| 한 번 밀기 WIN 퍼즐/전체', int(Wp1.sum()), int(Wf1.sum()))
    bad = np.argwhere(pw & ~fw)[:6]; print('Goal 못 간 예 (L,A1,N1,N2)', [(int(Ls[a]), int(As[b]), c + 1, d + 1) for a, b, c, d in bad])
    nw = np.argwhere(fw & ~pw)[:6]; print('새 WIN 예', [(int(Ls[a]), int(As[b]), c + 1, d + 1) for a, b, c, d in nw])
