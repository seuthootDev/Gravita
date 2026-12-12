# T122 고른 인공위성을 스테이지 씬에 넣는다(텍스트 편집, 넣은 뒤 에디터에서 scene_open으로 동기화).
#   python tools/sat/put.py <stage_id> <kind> <body> <R> <w> <phase> [node_name]
# kind: relay station telescope sail → scenes/objects/space_objects/Obstacle_Sat<Kind>.tscn
# 같은 이름 노드가 있으면 값만 바꾼다(다시 고를 때).
import re, sys

PREFAB = {'relay': 'SatRelay', 'station': 'SatStation', 'telescope': 'SatTelescope', 'sail': 'SatSail'}


def stage_path(sid):
    gs = open('scenes/core/GameState.gd', encoding='utf-8').read()
    m = re.search(r'"id":\s*"%s",\s*"path":\s*"res://([^"]+)"' % re.escape(sid), gs) or \
        re.search(r'"path":\s*"res://([^"]+)",\s*"id":\s*"%s"' % re.escape(sid), gs)
    if m:
        return m.group(1)
    n = sid.replace('stage', '')
    return f'scenes/stages/stage{n}/Stage{n}.tscn'


def main():
    sid, kind, body, R, w, ph = sys.argv[1:7]
    name = sys.argv[7] if len(sys.argv) > 7 else 'Sat' + PREFAB[kind][3:]
    p = stage_path(sid)
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    res = f'res://scenes/objects/space_objects/Obstacle_{PREFAB[kind]}.tscn'
    rid = 'sat_' + kind
    if res not in s:
        ext = f'[ext_resource type="PackedScene" path="{res}" id="{rid}"]\n'
        last = [m.end() for m in re.finditer(r'^\[ext_resource[^\n]*\n', s, re.M)][-1]
        s = s[:last] + ext + s[last:]
        s = re.sub(r'load_steps=(\d+)', lambda m: f'load_steps={int(m.group(1)) + 1}', s, count=1)
    else:
        rid = re.search(r'path="%s" id="([^"]+)"' % re.escape(res), s).group(1)
    block = (f'[node name="{name}" parent="." instance=ExtResource("{rid}")]\n'
             f'orbit_target = NodePath("../{body}")\norbit_radius = {float(R)}\norbit_speed = {float(w)}\nphase_rad = {float(ph)}\n')
    m = re.search(r'^\[node name="%s" parent="\."[^\n]*\n(?:[^\[\n][^\n]*\n)*' % re.escape(name), s, re.M)
    if m:
        s = s[:m.start()] + block + s[m.end():]
    else:
        g = re.search(r'^\[node name="Goal"', s, re.M)
        s = s[:g.start()] + block + '\n' + s[g.start():]
    if crlf:
        s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
    print('put', sid, p, name, kind, body, R, w, ph)


if __name__ == '__main__':
    main()
