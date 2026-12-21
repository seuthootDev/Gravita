"""T91 자기장 영역 겹침 검사(loop/checks.sh C13). 스테이지 씬의 자기장 행성(Planet_Magnet, 영역 = 몸체 + MAG_MARGIN 90)과
마그네타(Planet_Magnetar, 영역 = 몸체 + MGR_MARGIN 60) 영역 원이 마그네타와 겹치면 실패(자기장 행성끼리는 검사 안 함), 마그네타가 한 씬에 셋 이상이면 실패.
왜: 센 자기장이 겹치면 들어가는 자리가 조금만 달라도 꺾이는 각이 크게 달라져 바늘 창이 된다(26~30 교훈, PLAN 7차 공통 기준).
루트 직속 인스턴스만 본다(위치 = 씬 좌표). 등급은 인스턴스 → 프리팹 → Medium.
피날레 길 기믹(FinaleZone `boosters` 또는 T96c 뒤 `finale_path` 목록)은 겹침도 개수도 세지 않는다 — 퍼즐 기믹끼리만 본다
(2026-12-10 INBOX 사람 결정: 피날레는 입력·실패 무시라 바늘 창 걱정이 없다). 퍼즐 길에 닿는 자기장은 그 목록에 넣지 않는다(퍼즐 기믹).
'둘까지'는 Stage 51~60에만 건다(CAP_STAGES). 61~는 개수 제한 없음 — 루프 안전장치였고 51~55에서 문제 없어서 풂(2026-12-10 INBOX, 사람 결정). 겹침 검사는 모든 스테이지.
T136a 강화판: 용암(Planet_Lava, 열 영역 (몸체 + 80) × 1.3)이 다른 열 영역(화염 Planet_Blaze·용암)과, 액체질소(Planet_Ln2, 서리 영역
(몸체 + 60) × 1.3)가 다른 서리 영역(얼음 Planet_Frost·액체질소)과 겹치면 실패. 왜: 같은 종류가 겹치면 어느 수치가 걸리는지 안 보인다
(강화판은 원본과의 차이를 읽는 기믹). 용암 × 액체질소(김)는 허용. 피날레 길 기믹은 같은 예외.
T145b 강화판 F: 거대 플레어(Planet_MagnetarFlare)는 마그네타와 같음. 자기꼬리(Planet_Magtail)는 원(몸체 + 90) + 물방울 꼬리
(tail_dir_deg, 끝 = 중심에서 R + 260, 끝 반폭 30)를 축 위 원 21개로 근사해 다른 자기장 영역(자기장 행성 포함)과 겹치면 실패(2026-12-17 사람:
C13이 물방울을 다룬다).
T151b 강화판 I: 강화 설치탄이 설치하는 자기꼬리 영역(포대 자식 MagtailZone, 자리 = 포대 + 방향 × reach, 원 radius + 같은 꼬리)도 자기꼬리로 센다
(켜진 240f 동안 겹치면 바늘 창은 같다 — 켜지는 때는 안 봄).
출력: 문제 줄들(없으면 빈 출력). 종료 코드 0/1."""
import glob, math, re, sys

BODY = {0: 40.0, 1: 50.0, 2: 62.0}
CAP_STAGES = range(51, 61)  # 마그네타 '둘까지'를 거는 스테이지 번호
KIND = {'Planet_Magnet.tscn': ('mag', 90.0), 'Planet_Magnetar.tscn': ('magnetar', 60.0), 'Planet_MagnetarFlare.tscn': ('magnetar', 60.0),
        'Planet_Magtail.tscn': ('magtail', 90.0)}
TAIL_LEN, TAIL_END = 260.0, 30.0  # BodyClass MAGTAIL_LEN·MAGTAIL_END
# T136a: (종류, 여유, 배율). 같은 무리(heat/frost) 안에서 강화판이 낀 쌍만 검사.
TEMP = {'Planet_Blaze.tscn': ('fire', 80.0, 1.0), 'Planet_Lava.tscn': ('lava', 80.0, 1.3),
        'Planet_Frost.tscn': ('ice', 60.0, 1.0), 'Planet_Ln2.tscn': ('ln2', 60.0, 1.3)}
GROUP = {'fire': 'heat', 'lava': 'heat', 'ice': 'frost', 'ln2': 'frost'}


def prefab_class(name):
    m = re.search(r'^size_class = (\d)', open('scenes/objects/planets/' + name, encoding='utf-8').read(), re.M)
    return int(m.group(1)) if m else 1


def scan(path, table=None):
    table = table or {k: (v[0], v[1], 1.0) for k, v in KIND.items()}
    txt = open(path, encoding='utf-8').read()
    ids = {}
    for m in re.finditer(r'\[ext_resource [^\]]*path="res://scenes/objects/planets/(Planet_\w+\.tscn)" id="([^"]+)"', txt):
        if m.group(1) in table:
            ids[m.group(2)] = m.group(1)
    zones = []
    finale = set()
    for fb in re.finditer(r'^(?:boosters|finale_path) = .*$', txt, re.M):
        finale |= set(re.findall(r'NodePath\("\.\./([^"]+)"\)', fb.group(0)))
    for blk in re.split(r'\n(?=\[)', txt):
        m = re.match(r'\[node name="([^"]+)" parent="\." instance=ExtResource\("([^"]+)"\)\]', blk)
        if not m or m.group(2) not in ids:
            continue
        prefab = ids[m.group(2)]; kind, margin, mul = table[prefab]
        p = re.search(r'^position = Vector2\(([-\d.]+), ([-\d.]+)\)', blk, re.M)
        c = re.search(r'^size_class = (\d)', blk, re.M)
        cls = int(c.group(1)) if c else prefab_class(prefab)
        td = re.search(r'^tail_dir_deg = ([-\d.e]+)', blk, re.M)
        zones.append((m.group(1), 'finale' if m.group(1) in finale else kind, float(p.group(1)) if p else 0.0, float(p.group(2)) if p else 0.0, (BODY[cls] + margin) * mul,
                      float(td.group(1)) if td else 0.0))
    return zones


def deployed(path):
    """포대 자식 MagtailZone(강화 설치탄)을 자기꼬리 영역으로. 값이 씬에 없으면 노드 기본값(reach 400, radius 100, 각 0)."""
    txt = open(path, encoding='utf-8').read()
    m = re.search(r'\[ext_resource [^\]]*space_objects/MagtailZone\.tscn" id="([^"]+)"', txt)
    if not m:
        return []
    blks = re.split(r'\n(?=\[)', txt)

    def num(b, key, d):
        q = re.search(r'^%s = ([-\d.e]+)' % key, b, re.M)
        return float(q.group(1)) if q else d
    out = []
    for b in blks:
        h = re.match(r'\[node name="([^"]+)" (?:[^\]]* )?parent="([^"]+)" instance=ExtResource\("%s"\)' % re.escape(m.group(1)), b)
        if not h:
            continue
        x = y = 0.0
        if h.group(2) != '.':
            par, _, nm = h.group(2).rpartition('/')
            t = next(q for q in blks if re.match(r'\[node name="%s" [^\]]*parent="%s"' % (re.escape(nm), re.escape(par or '.')), q))
            p = re.search(r'^position = Vector2\(([-\d.]+), ([-\d.]+)\)', t, re.M); a = math.radians(num(t, 'aim_deg', 0.0)); r = num(t, 'reach', 400.0)
            x = (float(p.group(1)) if p else 0.0) + math.cos(a) * r; y = (float(p.group(2)) if p else 0.0) + math.sin(a) * r
        else:
            p = re.search(r'^position = Vector2\(([-\d.]+), ([-\d.]+)\)', b, re.M)
            if p: x, y = float(p.group(1)), float(p.group(2))
        out.append((h.group(2) + '/' + h.group(1), 'magtail', x, y, num(b, 'radius', 100.0), num(b, 'tail_dir_deg', 0.0)))
    return out


def circles(z):
    """영역을 원 목록으로: 보통 = 원 하나, 자기꼬리 = 축 위 원 21개(가늘어지는 캡슐 근사)."""
    if z[1] != 'magtail':
        return [(z[2], z[3], z[4])]
    R = z[4]; Ls = R + TAIL_LEN - TAIL_END; a = math.radians(z[5])
    return [(z[2] + math.cos(a) * Ls * t, z[3] + math.sin(a) * Ls * t, R + (TAIL_END - R) * t) for t in (i / 20 for i in range(21))]


def overlap(a, b):
    return any(math.hypot(p[0] - q[0], p[1] - q[1]) < p[2] + q[2] for p in circles(a) for q in circles(b))


def main():
    bad = []
    for path in sorted(glob.glob('scenes/stages/stage*/*.tscn')):
        z = scan(path) + deployed(path)
        n = re.search(r'stage(\d+)[/\\]', path)
        if n and int(n.group(1)) in CAP_STAGES and sum(1 for q in z if q[1] == 'magnetar') > 2:
            bad.append('%s: magnetar > 2' % path)
        for i in range(len(z)):
            for j in range(i + 1, len(z)):
                a, b = z[i], z[j]
                if 'finale' in (a[1], b[1]):
                    continue  # 피날레 길 기믹은 겹쳐도 된다(2026-12-10 INBOX) — 퍼즐 기믹끼리만
                if 'magnetar' not in (a[1], b[1]) and 'magtail' not in (a[1], b[1]):
                    continue  # 자기장 행성끼리는 예전 스테이지(22)가 일부러 겹친다 — 규칙은 마그네타·자기꼬리에만
                if overlap(a, b):
                    bad.append('%s: %s/%s zones overlap' % (path, a[0], b[0]))
        t = scan(path, TEMP)  # T136a 강화판 겹침
        for i in range(len(t)):
            for j in range(i + 1, len(t)):
                a, b = t[i], t[j]
                if 'finale' in (a[1], b[1]) or GROUP[a[1]] != GROUP[b[1]] or not ({'lava', 'ln2'} & {a[1], b[1]}):
                    continue
                if math.hypot(a[2] - b[2], a[3] - b[3]) < a[4] + b[4]:
                    bad.append('%s: %s/%s strong %s zones overlap' % (path, a[0], b[0], GROUP[a[1]]))
    print('\n'.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
