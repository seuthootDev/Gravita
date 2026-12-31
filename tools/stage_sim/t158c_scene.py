# T158c: t158c_D.json(t158c_dbl.py save: 본 맵 D · 층별 해법 sol · 방 답 가운데 cA·cB · 방 들어간 프레임 cf) -> scenes/stages/stage148/Stage148.tscn
# (이중 테서랙트 강화 1 + 일반 1 직렬, 틀 = t158a_scene + t156b(연사·성운)·t156c(거대 플레어·확산 봉인탄·강화 TGF)·t156d(링·허리케인)).
# 별 = 층 3 기본 해법 길 위(t158c_star8, INBOX 12-26 22:30 ②·22:45 → 별 해법 export 없음). 아이템 = 강화 TGF 능력 무효 (88,126,23), _t158c_item.py.
# 링 = 기본 해법 밀기 시작 자리(판단 ⑤), 성운 = 출구 뒤 길 일부(보기만). python t158c_scene.py [write] [chk]
import json, os, sys, copy, math, sim42, sim43
J = json.load(open('t158c_D2.json')); D = J['D']; SOLS = J['sol']; cA, cB = J['cA'], J['cB']; CF = J['cf']
SP = tuple(json.loads(os.environ.get('SP148', '[1092.1, 695.4]'))); STAR = None
SOL = tuple(SOLS[2]); ITEM = (0, 120, 39)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n = s; return f"PackedInt32Array({L+a}, {L+a+n})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
tu = lambda n, r, t: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=round(float(t['reach']), 2), period_frames=t['period'], phase_seconds=round(t['phase'], 4))
NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
B = D['base']; PM, MG, TG = B['planets'][:3]; LA, SH = B['turret']
assert 'ab' not in PM and PM['cls'] == 1 and MG['ab'] == 'magnetar' and MG['strong'] and TG['ab'] == 'tgf' and TG['strong'] and LA['kind'] == 'laser' and LA['strong'] and SH['kind'] == 'shell' and SH['strong']
m3 = sim43.main3(D, 0, 0); L, a, n = SOL; q = sim42.run(m3, [L+a], [L+a+n], L=L, maxf=3000, trace=True); tr = q['tr']
pos = lambda f: (float(tr[f][0][0]), float(tr[f][1][0]))
RINGP = pos(a);  # trace는 출발 기준 프레임
ex = D['elemsB'][0]['worm'][1]['p']
kex = next(f for f in range(len(tr)) if math.hypot(tr[f][0][0] - ex[0], tr[f][1][0] - ex[1]) < 24); CLR = [TG['p'], ex, SP, B['G']] + [p['p'] for p in B['planets'][:2]]  # 성운이 몸체·별·출구를 가리지 않게(셋째 바퀴 스크린샷: TGF 위에 겹침)
RC = (RINGP[0], RINGP[1] - 40)  # 링 그림 가운데(shift)
NEBP = max((pos(f) for f in range(kex, len(tr))), key=lambda p: min(math.dist(p, q) for q in CLR + [RC, D['holeB'], D['holeA']]))  # 링 뒤·Goal 앞 길 일부(셋째 바퀴 스크린샷: TGF·링과 겹치지 않게)
b = nd('PlanetM', 'rock', PM['p'], size_class=1) + viz('PlanetM')
b += nd('FlareMagnetar', 'mgf', MG['p'], size_class=MG['cls'], spin=MG['spin'], sgr_phase=round(MG['phase'], 4)) + viz('FlareMagnetar')
b += nd('StrongTgf', 'stgf', TG['p'], size_class=TG['cls'], jet_phase=round(TG['phase'], 4)) + viz('StrongTgf')
b += tu('RapidLaser', 'rapid', LA) + tu('TurretBurst', 'burst', SH)
b += nd('DarkNebula', 'neb', NEBP, radius=52.0, travel='Vector2(-39.4, 7.1)', drift_phase=0.0)
b += nd('Ring', 'ring', RINGP, radii='Vector2(110.0, 110.0)', shift='Vector2(0.0, -40.0)', turn_deg=30.0)
b += nd('RedHole', 'hole', D['holeA']) + nd('OrangeHoleB', 'hole', D['holeB'], room_id=1)
EA, EB = D['elemsA'], D['elemsB']; HU = EA[0]['storm'][0]; o = HU['orbit']
b += nd('RedHurricane', 'hurr', (o[0] + o[2]*math.cos(o[4]), o[1] + o[2]*math.sin(o[4])), orbit_target=NP('PlanetM'), use_orbit='true', orbit_radius=round(o[2], 3),
        orbit_speed=round(o[3], 7), phase_rad=round(o[4], 6), radius=float(HU['r']), spin=HU['spin'])
ra = EA[1]['refl'][0]; b += nd('RedBoost', 'boost', ra['p'], rotation=ra['ang'], length=float(ra['len']))
ma = EA[2]['planets'][0]; b += nd('RedMagnet', 'magnet', ma['p'], size_class=ma['cls'], spin=ma['spin']) + viz('RedMagnet')
def worm(nm, wi, wo, link):
    s = nd(nm + 'In', '4w', wi['p'], partner_path=NP(nm + 'Out'), arrival_offset=Z) + f'[node name="Sprite2D" parent="{nm}In" index="0"]\ntexture = ExtResource("4a")\n\n'
    s += nd(nm + 'Out', '4w', wo['p'], exit_only='true', arrival_offset=Z) + f'[node name="Sprite2D" parent="{nm}Out" index="0"]\ntexture = ExtResource("4a")\n\n'
    return s + f'[node name="{link}" type="Node2D" parent="."]\nscript = ExtResource("4l")\na_path = NodePath("../{nm}In")\nb_path = NodePath("../{nm}Out")\npair_style = 1\n\n'
b += worm('OrangeWorm', *EB[0]['worm'], 'OrangeLink')
rb = EB[1]['refl'][0]; b += nd('OrangeRefl', 'refl', rb['p'], rotation=rb['ang'], length=float(rb['len']))
mb = EB[2]['planets'][0]; b += nd('OrangeMagnet', 'magnet', mb['p'], size_class=mb['cls'], spin=mb['spin']) + viz('OrangeMagnet')
def room(name, rid, R, pc, pts, els, strong=False):
    o_ = R['p']; s = f'[node name="{name}" type="Node2D" parent="."]\nposition = {v(o_)}\nscript = ExtResource("room")\n' + ('strong = true\n' if strong else '') + f'entry_pos = {v(R["entry"])}\nentry_vel = {v(R["vel"])}\n' + (f'room_id = {rid}\n' if rid else '') + '\n'
    s += nd('RoomPlanet', 'rock', (pc['p'][0] - o_[0], pc['p'][1] - o_[1]), name, size_class=pc['cls']) + viz(f'{name}/RoomPlanet')
    for i, (p, (el, lb, extra)) in enumerate(zip(pts, els)):
        s += f'[node name="P{i}" type="Node2D" parent="{name}"]\nposition = {v((p[0] - o_[0], p[1] - o_[1]))}\nscript = ExtResource("pt")\nindex = {i}\nelement = NodePath("../../{el}")\n' + (f'elements = Array[NodePath]([{extra}])\n' if extra else '') + f'label = "{lb}"\n\n'
    return s
RPa, RPb = B['planets'][3], B['planets'][4]
WX = lambda nm, lk: f'NodePath("../../{nm}Out"), NodePath("../../{lk}")'
b += room('Room', 0, D['roomA'], RPa, D['pointsA'], [('RedHurricane', 'TESS_LBL_HURRICANE', ''), ('RedBoost', 'TESS_LBL_REFLECTOR_BOOST', ''), ('RedMagnet', 'TESS_LBL_MAGNET', '')], strong=True)
b += room('RoomB', 1, D['roomB'], RPb, D['pointsB'], [('OrangeWormIn', 'TESS_LBL_WORMHOLE', WX('OrangeWorm', 'OrangeLink')), ('OrangeRefl', 'TESS_LBL_REFLECTOR', ''), ('OrangeMagnet', 'TESS_LBL_MAGNET', '')])
b += nd('Ship', '2', B['ship'], initial_velocity=v(B['v0'])) + f'''[node name="Goal" type="Area2D" parent="."]
position = {v(B['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PSn = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PSn, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PSn, pl+'Planet_Rocky.tscn', 'rock'), (PSn, pl+'Planet_Magnet.tscn', 'magnet'),
       (PSn, pl+'Planet_MagnetarFlare.tscn', 'mgf'), (PSn, pl+'Planet_TgfStrong.tscn', 'stgf'), (PSn, so+'Turret_Rapid.tscn', 'rapid'), (PSn, so+'Turret_Burst.tscn', 'burst'),
       (PSn, so+'DarkNebula.tscn', 'neb'), (PSn, so+'EinsteinRing.tscn', 'ring'), (PSn, so+'PlasmaHurricane.tscn', 'hurr'), (PSn, so+'Reflector_Boost.tscn', 'boost'),
       (PSn, so+'BlackHole_Orange.tscn', 'hole'), (PSn, so+'Reflector.tscn', 'refl'), (PSn, so+'WormholeEndpoint.tscn', '4w'),
       ('Script', so+'WormholeLink.gd', '4l'), ('Texture2D', 'res://assets/svg/space/wormhole_amber.svg', '4a'), ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PSn, so+'StarPickup.tscn', 'star'), (PSn, 'res://scenes/ui/HUD.tscn', 'hud')]
def tsol(s, rc, cf):  # 본 맵 밀기 + 방 밀기(방 들어간 프레임 cf + 방 답 가운데 A·N) — t158c_dbl.layer와 같은 절대 프레임
    L, a, n = s; return '{"launch_frame": %d, "thrust": [%d, %d, %d, %d]}' % (L, L+a, L+a+n, cf+rc[1], cf+rc[1]+rc[2])
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage148" type="Node2D"]
script = ExtResource("1")
stage_id = "stage148"
display_name = "S148_NAME"
fuel_seconds = {D['fuel3']}
world_bounds = Rect2(0, 0, {B['wb'][2]}, {B['wb'][3]})
max_speed = {B['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"StrongTgf": "ability_off"
}}
tess_solution = {tsol(SOLS[0], cA, CF[0])}
tess_fuel_seconds = {D['fuel1']}
tess_answer = 0
tess_solution_b = {tsol(SOLS[1], cB, CF[1])}
tess_answer_b = 0
tess_fuel_seconds_b = {D['fuel2']}

''' + b + '''[node name="BG" type="CanvasLayer" parent="."]
layer = -1000

[node name="Background" type="ColorRect" parent="BG"]
material = ExtResource("6")
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2

[node name="HUD" parent="." instance=ExtResource("hud")]
'''
if 'chk' in sys.argv:
    print('ring', RINGP, 'nebula', NEBP, 'exit frame', kex)
    m3s = dict(m3, star=SP); li = copy.deepcopy(m3s); li['planets'][2]['item'] = 'ability_off'
    for nm, s_, q_ in (('base', SOL, m3s), ('item', ITEM, li), ('item without', ITEM, m3), ('idle', (0, 0, 0), m3)):
        L, a, n = s_; r = sim42.run(q_, [L+a], [L+a+n] if n else [L+a], L=L, maxf=3000); print(nm, int(r['res'][0]), 'fuel left %.3f' % r['fuel'][0], 'star', bool(r['got'][0]) if 'got' in r else '-')
if 'write' in sys.argv:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage148', 'Stage148.tscn')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out))
