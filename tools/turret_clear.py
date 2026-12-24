"""T156b 바람 띠 ↔ 포대 몸체 틈 검사(loop/checks.sh C23). 스테이지 씬 루트 직속 WindBelt*(회전 사각: position·rotation·size) 윤곽과
루트 직속 Turret_*(몸체 반지름 TURRET_BODY 18) 사이 틈이 GAP 30px 미만이면 실패.
왜: 139(허리케인 고리 ↔ 강화 설치탄)·142(태양풍 띠 ↔ 극저온·연사) 두 번, 띠가 켜지면 포대가 띠 윤곽 안에 묻혀 '그래픽이 깨끗하다' 미달.
걸리는 범위: 모든 스테이지(2026-12-25 만들 때 1~142 위반 0). 고치는 법: 포대를 빔 줄 뒤로 밀기(tools/stage_sim/t156b_slide.py — 결과가 같음).
출력: 문제 줄들(없으면 빈 출력). 종료 코드 0/1."""
import glob, math, re, sys
BODY, GAP, FROM = 18.0, 30.0, 1
def rect_gap(p, c, rot, sz):
    rx, ry = p[0] - c[0], p[1] - c[1]; x = abs(rx*math.cos(rot) + ry*math.sin(rot)) - sz[0]/2; y = abs(-rx*math.sin(rot) + ry*math.cos(rot)) - sz[1]/2
    return math.hypot(max(x, 0), max(y, 0)) + min(max(x, y), 0)
def scan(path):
    txt = open(path, encoding='utf-8').read(); ids = {}
    for m in re.finditer(r'\[ext_resource [^\]]*path="res://scenes/objects/space_objects/((?:WindBelt|Turret)\w*)\.tscn" id="([^"]+)"', txt): ids[m.group(2)] = m.group(1)
    W, T = [], []
    for blk in re.split(r'\n(?=\[)', txt):
        m = re.match(r'\[node name="([^"]+)" parent="\." instance=ExtResource\("([^"]+)"\)\]', blk)
        if not m or m.group(2) not in ids: continue
        p = re.search(r'^position = Vector2\(([-\d.e]+), ([-\d.e]+)\)', blk, re.M); p = (float(p.group(1)), float(p.group(2))) if p else (0.0, 0.0)
        if ids[m.group(2)].startswith('WindBelt'):
            r = re.search(r'^rotation = ([-\d.e]+)', blk, re.M); s = re.search(r'^size = Vector2\(([-\d.e]+), ([-\d.e]+)\)', blk, re.M)
            W.append((m.group(1), p, float(r.group(1)) if r else 0.0, (float(s.group(1)), float(s.group(2))) if s else (320.0, 120.0)))
        else: T.append((m.group(1), p))
    return [(w[0], t[0], rect_gap(t[1], w[1], w[2], w[3]) - BODY) for w in W for t in T]
out = []
for f in sorted(glob.glob('scenes/stages/stage*/Stage*.tscn')):
    n = int(re.search(r'Stage(\d+)\.tscn', f).group(1))
    if n < FROM and '--all' not in sys.argv: continue
    out += [f'stage{n} {w} ~ {t} gap {g:.1f} < {GAP:.0f}' for w, t, g in scan(f) if g < GAP]
print('\n'.join(out)); sys.exit(1 if out else 0)
