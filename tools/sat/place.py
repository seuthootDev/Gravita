# T122 인공위성 자리 고르기. 입력 = scenes/tests/SatDump.tscn이 쓴 JSON.
#   python tools/sat/place.py _tmp/s1.json [kind ...]       kind: relay station telescope sail (기본 전부)
#   python tools/sat/place.py _tmp/s1.json --check BODY R W PH KIND   한 후보만 수치
#   minr:BODY=R (여럿 가능): 그 몸체 둘레 궤도 안쪽 끝(R - r_hit) 하한 — 능력 영역 그림 밖(T122c)
#   top:N : 종류마다 후보 N줄(기본 6)
#   skip:BODY : 그 몸체 둘레는 후보에서 뺀다(스프라이트 원뿔·블루 빔처럼 한쪽으로 뻗는 영역)
# 판정(넉넉하게): 위성 중심 ~ 우주선 중심 < r_hit + 19(선체 캡슐 반지름 5 + 반길이 14)면 닿음.
# 조건: 저장 해법(base/star/item) 여유 >= 8px, 주변 이긴 판 손실 <= MAXLOSS, 궤도가 다른 몸체·Goal·별·움직이는 것과 안 겹침, 맵 안.
# 고르기: 손실 1% 이하 → 기본 해법이 25~90px로 스침(보이지만 덫은 아님) → 손실 → 가까움.
import json, sys, math
import numpy as np

DT = 1.0 / 60.0
HULL = 19.0
KINDS = {  # r_hit, 반경 범위(몸체 밖), 속도 후보(절댓값)
    'relay': (7.0, (25, 100), (0.55, 0.7, 0.85)),
    'telescope': (9.0, (40, 150), (0.4, 0.5, 0.6)),
    'station': (14.0, (60, 220), (0.22, 0.3, 0.38)),
    'sail': (11.0, (50, 200), (0.28, 0.35, 0.45)),
}
MAXLOSS = 0.03
SAVED_MARGIN = 8.0


def load(p):
    d = json.load(open(p, encoding='utf-8'))
    runs = d['runs']
    for r in runs:
        a = np.array(r['path'], float).reshape(-1, 3)
        r['F'], r['X'], r['Y'] = a[:, 0], a[:, 1], a[:, 2]
    return d


def sat_xy(cx, cy, R, w, ph, F):
    a = ph + w * F * DT
    return cx + np.cos(a) * R, cy + np.sin(a) * R


def eval_cand(d, b, R, w, ph, rh):
    """(ok_geom, saved_min_clear, loss, base_min_clear, nwin)"""
    hit = rh + HULL
    saved = [r for r in d['runs'] if r['kind'] in ('base', 'star', 'item')]
    near = [r for r in d['runs'] if r['kind'].startswith('near') and r['win']]
    smin = 1e9; bmin = 1e9
    for r in saved:
        sx, sy = sat_xy(b['x'], b['y'], R, w, ph, r['F'])
        m = float(np.min(np.hypot(sx - r['X'], sy - r['Y']))) - hit
        smin = min(smin, m)
        if r['kind'] == 'base':
            bmin = m
    lost = 0
    for r in near:
        sx, sy = sat_xy(b['x'], b['y'], R, w, ph, r['F'])
        if np.min(np.hypot(sx - r['X'], sy - r['Y'])) < hit:
            lost += 1
    return smin, (lost / len(near) if near else 0.0), bmin, len(near)


def geom_ok(d, b, R, rh):
    cx, cy = b['x'], b['y']
    for o in d['bodies']:
        if o is b: continue
        dd = math.hypot(o['x'] - cx, o['y'] - cy)
        if abs(dd - R) < o['r'] + rh + 12: return False
    pts = [d['goal']] + d['stars']
    for p in pts:
        if abs(math.hypot(p[0] - cx, p[1] - cy) - R) < rh + 40: return False
    x0, y0, W, H = d['wb']
    if cx - R - rh < x0 + 8 or cy - R - rh < y0 + 8 or cx + R + rh > x0 + W - 8 or cy + R + rh > y0 + H - 8: return False
    return True


def movers_ok(d, b, R, w, ph, rh):
    for row in d.get('movers', []):
        f = row[0] - 1
        sx, sy = sat_xy(b['x'], b['y'], R, w, ph, np.array([f], float))
        for name, mx, my in row[1:]:
            if math.hypot(mx - sx[0], my - sy[0]) < rh + 34: return False
    return True


def main():
    d = load(sys.argv[1])
    near = [r for r in d['runs'] if r['kind'].startswith('near')]
    print('stage', d['stage'], 'runs', len(d['runs']), 'near wins', sum(r['win'] for r in near), '/', len(near),
          'saved', [(r['kind'], r['win']) for r in d['runs'] if not r['kind'].startswith('near')])
    print('bodies', [(b['name'], round(b['x']), round(b['y']), round(b['r'])) for b in d['bodies']])
    if '--check' in sys.argv:
        i = sys.argv.index('--check'); bn, R, w, ph, k = sys.argv[i + 1:i + 6]
        b = next(b for b in d['bodies'] if b['name'] == bn); rh = KINDS[k][0]
        print('geom', geom_ok(d, b, float(R), rh), 'movers', movers_ok(d, b, float(R), float(w), float(ph), rh),
              eval_cand(d, b, float(R), float(w), float(ph), rh))
        return
    kinds = [a for a in sys.argv[2:] if a in KINDS] or list(KINDS)
    minr = {a[5:].split('=')[0]: float(a.split('=')[1]) for a in sys.argv[2:] if a.startswith('minr:')}
    skip = {a[5:] for a in sys.argv[2:] if a.startswith('skip:')}
    top = next((int(a[4:]) for a in sys.argv[2:] if a.startswith('top:')), 6)
    sv = [r for r in d['runs'] if r['kind'] in ('base', 'star', 'item')]
    nw = [r for r in d['runs'] if r['kind'].startswith('near') and r['win']]
    cat = lambda rs, k: np.concatenate([r[k] for r in rs]) if rs else np.zeros(0)
    NF, NX, NY = cat(nw, 'F'), cat(nw, 'X'), cat(nw, 'Y')
    NID = np.concatenate([np.full(len(r['F']), i) for i, r in enumerate(nw)]) if nw else np.zeros(0, int)
    SF, SX, SY = cat(sv, 'F'), cat(sv, 'X'), cat(sv, 'Y')
    base = next(r for r in sv if r['kind'] == 'base')
    PH = np.linspace(0, 2 * math.pi, 16, endpoint=False)[:, None]
    for k in kinds:
        rh, (r0, r1), ws = KINDS[k]
        hit = rh + HULL
        best = []
        for b in d['bodies']:
            if b['name'] in skip: continue
            for R in np.arange(b['r'] + r0, b['r'] + r1 + 1, 8.0):
                if R - rh < minr.get(b['name'], 0.0): continue
                if not geom_ok(d, b, R, rh): continue
                for wa in ws:
                    for w in (wa, -wa):
                        dS = np.hypot(b['x'] + np.cos(PH + w * SF * DT) * R - SX, b['y'] + np.sin(PH + w * SF * DT) * R - SY)
                        smin = dS.min(axis=1) - hit
                        dB = np.hypot(b['x'] + np.cos(PH + w * base['F'] * DT) * R - base['X'], b['y'] + np.sin(PH + w * base['F'] * DT) * R - base['Y'])
                        bmin = dB.min(axis=1) - hit
                        if len(nw):
                            dN = np.hypot(b['x'] + np.cos(PH + w * NF * DT) * R - NX, b['y'] + np.sin(PH + w * NF * DT) * R - NY) < hit
                            loss = np.array([len(np.unique(NID[row])) for row in dN]) / len(nw)
                        else:
                            loss = np.zeros(len(PH))
                        for j in range(len(PH)):
                            if smin[j] < SAVED_MARGIN or loss[j] > MAXLOSS: continue
                            ph = float(PH[j, 0])
                            if not movers_ok(d, b, R, w, ph, rh): continue
                            best.append((round(float(loss[j]), 3), round(float(bmin[j]), 1), b['name'], float(R), w, round(ph, 3), round(float(smin[j]), 1)))
        best.sort(key=lambda t: (t[0] > 0.01, not (25 <= t[1] <= 90), t[0], t[1]))
        print(f'== {k} (r_hit {rh}) candidates {len(best)}')
        for t in best[:top]:
            print('  loss %.3f base_clear %.1f body %s R %.0f w %.2f ph %.3f saved_clear %.1f' % t)


if __name__ == '__main__':
    main()
