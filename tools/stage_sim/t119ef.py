# T119e Stage 75 피날레(sim30): 퍼즐(e2, 문 = 은하수 길 입구 (852,156), GR 38 = 탑승) + 피날레 무대(FIN) → 전체 배치.
#  피날레(퍼즐 아래 띠, 맵 1152×1250) = 은하수 길(오른쪽 가장자리를 내려가 왼쪽으로, 방향을 하나로) → 반사판(아래로) → 웜홀 1 → 웜홀 2 → Goal. 중력 있는 것이 없어 속력이 달라도 같은 줄(약속된 위치).
#  path : 기본 해법 한 줄의 궤적(문 뒤 점 몇 개)
#  chk  : 퍼즐 표 WIN 입력이 전체 배치에서 Goal에 닿는 비율 + 새 WIN + 끝없음
#  lay  : 전체 배치 json
import os, sys, json, numpy as np
import sim30 as S
D = json.load(open(os.path.join(os.path.dirname(__file__), 't119e_c.json'), encoding='utf-8'))
PUZ = dict(D[os.environ.get('KEY', 'e2')], star=None)
FIN = dict(rail=[(852, 156), (1000, 140), (1100, 230), (1100, 420), (1100, 600), (1090, 760), (1020, 840), (900, 860), (800, 860)],
           zone=(852, 156), zr=38.0, vmax=400.0,
           refl=dict(p=(150, 860), ang=-45.0, len=90.0), w1=(180, 1060), w1o=(560, 960), w2=(560, 1160), w2o=(880, 960),
           G=(880, 1140), W=1152, H=1250)
FIN.update(json.loads(os.environ.get('FIN', '{}')))


def full(f=FIN, puz=PUZ):
    lay = json.loads(json.dumps(puz))
    lay['wb'] = [0, 0, f['W'], f['H']]; lay['G'] = list(f['G']); lay['GR'] = 44.0
    lay['rail'] = [dict(pts=[list(p) for p in f['rail']])]
    lay['worm'] = [dict(p=tuple(f['w1']), partner=1, off=(0.0, 0.0)), dict(p=tuple(f['w1o']), partner=0, off=(0.0, 0.0)),
                   dict(p=tuple(f['w2']), partner=3, off=(0.0, 0.0)), dict(p=tuple(f['w2o']), partner=2, off=(0.0, 0.0))]
    r = f['refl']; lay['refl'] = [dict(p=list(r['p']), ang=float(np.radians(r['ang'])), len=float(r['len']))]
    lay['fin'] = dict(p=list(f['zone']), r=float(f['zr']), vmax=float(f['vmax']))
    return lay


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'chk'
    LAYF = full()
    if arg == 'lay': print(json.dumps(LAYF)); sys.exit()
    if arg == 'path':
        L, A, N = [int(x) for x in sys.argv[2:5]]
        o = S.run(LAYF, [L + A], [L + A + N], L=L, maxf=L + 2400, trace=True)
        P = np.array(o['tr'])[:, :2, 0]; print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'board', int(o['board_f'][0]), 'exit', int(o['exit_f'][0]),
                                               'fin', int(o['fin_f'][0]), 'warp', int(o['warped'][0]), 'bounce', int(o['bounces'][0]))
        for k in range(0, len(P), 20): print(k + L, P[k].round(1).tolist(), end='  ')
        print(); sys.exit()
    import t119ec as E
    Ls, AA, NN = E.Ls, E.AA, E.NN
    good = tot = neww = endless = 0; codes = {}; ages = []
    for L in Ls:
        o1 = S.run(PUZ, AA + L, AA + NN + L, L=int(L), maxf=int(L) + 1500)
        o2 = S.run(LAYF, AA + L, AA + NN + L, L=int(L), maxf=int(L) + int(os.environ.get('FMAXF', 2600)))
        w1 = o1['res'] == 1; w2 = o2['res'] == 1
        tot += w1.sum(); good += (w1 & w2).sum(); neww += (~w1 & w2).sum(); endless += (o2['res'] == 0).sum()
        for c in o2['res'][w1 & ~w2]: codes[int(c)] = codes.get(int(c), 0) + 1
        ages += list((o2['fr'] - o2['fin_f'])[w1 & w2])
    print('puzzle WIN', int(tot), 'Goal', int(good), round(good/max(tot, 1)*100, 1), '% new WIN', int(neww), 'endless', int(endless), 'fail codes', codes,
          'finale frames', int(np.min(ages)) if ages else -1, int(np.max(ages)) if ages else -1)
