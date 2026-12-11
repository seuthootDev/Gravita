# T115 Stage 65 피날레(sim28): 퍼즐(env T115, G = 피날레 길 입구, GR 38 = 탑승) + 피날레 무대(FIN) → 전체 배치.
#  chk: 퍼즐 표 WIN 입력이 전체 배치에서 Goal에 닿는 비율(입력 그대로 — 둘째 밀기가 길 위까지 이어질 수 있음) + 새 WIN.
#  기본 무대 = Stage 50 피날레(길 + 블루 제트 4)를 입구가 퍼즐 G에 오도록 평행 이동 + 바람 띠(선택).
import os, sys, json, numpy as np
import sim28 as S
import t115t as T
from t115x import LAY as PUZ, tab
G0 = np.array(PUZ['G'], float); D = G0 - np.array([1230, 206])
def sh(p): return [round(float(p[0] + D[0]), 1), round(float(p[1] + D[1]), 1)]
FIN = dict(rail=[sh(p) for p in [(1230, 206), (1215, 245), (1280, 274), (1515, 245), (1580, 274), (1660, 260)]],
           zone=sh((1200, 216)), jets=[dict(cls=0, p=sh((1719, 166)), dir=24.9), dict(cls=1, p=sh((1892, 315)), dir=-58.9),
                                       dict(cls=1, p=sh((2023, 284)), dir=-56.7), dict(cls=1, p=sh((2153, 67)), dir=24.9)],
           G=sh((2170, 290)), W=2500, vmax=900.0, wind=[])
FIN.update(json.loads(os.environ.get('FIN', '{}')))


def full(f=FIN):
    lay = json.loads(json.dumps(PUZ))
    lay['wb'] = [0, 0, f['W'], 900]; lay['G'] = f['G']; lay['GR'] = 44.0
    lay['rail'] = list(lay.get('rail', [])) + [dict(pts=f['rail'])]
    for j in f['jets']: lay['planets'].append(dict(cls=j['cls'], p=j['p'], ab='blue', dir=j['dir']))
    lay['wind'] = list(lay.get('wind', [])) + list(f.get('wind', []))
    lay['fin'] = dict(p=f['zone'], r=72.0, vmax=float(f['vmax']))
    return lay


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'chk'
    LAYF = full()
    if arg == 'lay': print(json.dumps(LAYF)); sys.exit()
    if arg == 'plot':
        from t115x import plot
        plot(LAYF, [tuple(map(int, a.split(','))) for a in sys.argv[3:]], sys.argv[2]); sys.exit()
    Rp, *_ = tab(PUZ, T.Ls, T.N1s, T.D2s, T.N2s, maxf=1500)
    Rf, Ff, Gf, Uf, _ = tab(LAYF, T.Ls, T.N1s, T.D2s, T.N2s, maxf=2400)
    pw = Rp == 1; fw = Rf == 1
    print('퍼즐 WIN', int(pw.sum()), '→ Goal', int((pw & fw).sum()), f'{(pw & fw).sum()/max(1, pw.sum()):.3f}', '| 새 WIN', int((fw & ~pw).sum()))
    print('퍼즐 WIN의 피날레 결과', {k: int(v) for k, v in enumerate(np.bincount(Rf[pw], minlength=16)) if v}, '피날레 길이(프레임) 범위', int(Ff[pw & fw].min()) if (pw & fw).any() else -1, int(Ff[pw & fw].max()) if (pw & fw).any() else -1)
    bad = np.argwhere(pw & ~fw)[:6]; print('Goal 못 간 예 (L,N1,D2,N2)', [(int(T.Ls[a]), int(T.N1s[b]), int(T.D2s[c]), int(T.N2s[d])) for a, b, c, d in bad])
    nw = np.argwhere(fw & ~pw)[:6]; print('새 WIN 예', [(int(T.Ls[a]), int(T.N1s[b]), int(T.D2s[c]), int(T.N2s[d])) for a, b, c, d in nw])
