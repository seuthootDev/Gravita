# T120e Stage 80 피날레(sim31): 퍼즐(t120e_c.json[KEY], 문 = G, GR 38 = 은하수 길 탑승) + 피날레 무대 = Stage 65 무대(길 + 바람 띠 + 블루 제트 4)를
#  길 입구가 문에 오도록 평행 이동(t115_full.json 기준점 (1212,660)). 계속 가속.
#  chk : 퍼즐 표(t120ec 격자) WIN 입력이 전체 배치에서 Goal에 닿는 비율 + 새 WIN + 끝없음
#  lay : 전체 배치 json      path L A N : 한 입력 궤적
#  env KEY, FIN(json 덮어씀: W H), FMAXF
import os, sys, json, numpy as np
import sim31 as S
D = json.load(open(os.path.join(os.path.dirname(__file__), 't120e_c.json'), encoding='utf-8'))
PUZ = dict(D[os.environ.get('KEY', 'e27n')], star=None)
F65 = json.load(open(os.path.join(os.path.dirname(__file__), 't115_full.json'), encoding='utf-8'))
FIN = dict(W=1152, H=1100, X0=1080, Y0=880, PRE=[[1125, 660], [1120, 800], [1075, 900]], SKIP=2)
FIN.update(json.loads(os.environ.get('FIN', '{}')))
#  피날레 띠 = 퍼즐 아래. 65 무대를 좌우 뒤집어(오른쪽 → 왼쪽) 기준점 (1212,660) → (X0,Y0). 문 → PRE 점들 → 뒤집힌 65 길(앞 SKIP 점 뺌).
def sh(p, f=FIN): return [round(float(f['X0'] - (p[0] - 1212.0)), 1), round(float(p[1] - 660.0 + f['Y0']), 1)]


def full(puz=PUZ, f=FIN):
    lay = json.loads(json.dumps(puz))
    lay['wb'] = [0, 0, f['W'], f['H']]; lay['G'] = sh(F65['G'], f); lay['GR'] = 44.0
    pts = [list(puz['G'])] + [list(p) for p in f['PRE']] + [sh(p, f) for p in F65['rail'][1]['pts'][f['SKIP']:]]
    lay['rail'] = list(lay.get('rail', [])) + [dict(pts=pts)]
    lay['planets'] = list(lay['planets']) + [dict(p, p=sh(p['p'], f), dir=round(180.0 - p['dir'], 2)) for p in F65['planets'] if p.get('ab') == 'blue']
    lay['wind'] = list(lay.get('wind', [])) + [dict(w, p=sh(w['p'], f), ang=180.0 - w['ang']) for w in F65['wind']]
    lay['fin'] = dict(p=list(puz['G']), r=38.0, vmax=900.0)
    return lay


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'chk'
    LAYF = full()
    if arg == 'lay': print(json.dumps(LAYF)); sys.exit()
    if arg == 'path':
        L, A, N = [int(x) for x in sys.argv[2:5]]
        o = S.run(LAYF, [L + A], [L + A + N], L=L, maxf=L + 2400, trace=True)
        P = np.array(o['tr'])[:, :2, 0]; print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'fin', int(o['fin_f'][0]), 'fuel', round(float(o['fuel'][0]), 3))
        for k in range(0, len(P), 20): print(k + L, P[k].round(1).tolist(), end='  ')
        print(); sys.exit()
    import t120ec as E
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
