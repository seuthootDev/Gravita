# T158d: t158d_D.json(t158d_dbl.py save) -> scenes/stages/stage149/Stage149.tscn (이중 테서랙트 강화 2, 두 방 모두 붉은 방).
# 틀 = t158c_scene(방·tsol) + t156b(극저온·청색 거성·태양풍 띠) + t156c(초대질량·불안정 웜홀) + t152g(강화 설치탄 바람 띠 payload).
# 강화 TGF 뺌(INBOX 12-26 22:45 (C)). 별 = 층 3 기본 해법 길 위(t158d_star8 → 기본 = 별 해법, 별 해법 export 없음). 아이템 = 청색 거성 약화(_t158d_item.py sun 0, ITEM=gravity_down).
# python t158d_scene.py [write] [chk]
import json, os, sys, copy, math, sim42, sim43
J = json.load(open('t158d_D2.json')); D = J['D']; SOLS = J['sol']; cA, cB = J['cA'], J['cB']; CF = J['cf']
SP = tuple(json.loads(os.environ.get('SP149', '[471.9, 670.8]'))); SOL = tuple(SOLS[2]); ITEM = tuple(json.loads(os.environ.get('IT149', '[16, 110, 7]')))
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n = s; return f"PackedInt32Array({L+a}, {L+a+n})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
def rel(t): a = math.radians(t['aim']); return (math.cos(a)*t['reach'], math.sin(a)*t['reach'])
tu = lambda n, r, t: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=round(float(t['reach']), 2), period_frames=t['period'], phase_seconds=round(t['phase'], 4))
NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
B = D['base']; PM = B['planets'][0]; CR, DP = B['turret']; SU = B['sun'][0]; SM = B['smbh'][0]; W = B['worm']
assert 'ab' not in PM and PM['cls'] == 1 and CR['kind'] == 'freeze' and CR['strong'] and DP['kind'] == 'deploy' and DP['strong'] and DP['dep']['kind'] == 'wind' and SU['strong'] and len(B['planets']) == 3
assert W[0]['alt'] == 2 and W[0]['partner'] == 1
b = nd('PlanetM', 'rock', PM['p'], size_class=1) + viz('PlanetM')
b += tu('Cryo', 'cryo', CR) + nd('DeployStrong', 'deps', DP['p'], aim_deg=round(DP['aim'] % 360, 2), reach=round(float(DP['reach']), 2), period_frames=DP['period'], phase_seconds=round(DP['phase'], 4))
b += nd('Payload', 'solar', rel(DP), par='DeployStrong', rotation=round(math.radians(DP['dep']['ang']), 6), size=v(DP['dep']['size']))
b += nd('BlueGiant', 'giant', SU['p'], phase_seconds=SU['phase'])
b += nd('BlackHoleSm', 'smbh', SM['p'], disk_phase_deg=SM['phase'])
b += nd('Unstable', '4w', W[0]['p'], partner_path=NP('UnstableExitA'), arrival_offset=v(W[0]['off']), unstable='true', partner_b_path=NP('UnstableExitB'), arrival_offset_b=v(W[0]['off_b']), swap_phase=W[0]['ph']) \
    + nd('UnstableExitA', '4w', W[1]['p'], portal_tint='Color(0.36, 0.92, 0.95, 1)', exit_only='true', beat_source=NP('Unstable')) \
    + nd('UnstableExitB', '4w', W[2]['p'], portal_tint='Color(3.2, 0.5, 0.86, 1)', exit_only='true', beat_source=NP('Unstable'), beat_slot=1)
for i, a_ in enumerate(B.get('ast', [])): b += nd(f'Asteroid{i+1}', 'ast', a_['p'], drift_velocity=v(a_['v']))  # 2026-12-31 사람: 맵 1에서 곧장 Goal로 가는 길을 막는 멈춘 소행성
b += nd('RedHole', 'hole', D['holeA']) + nd('RedHoleB', 'hole', D['holeB'], room_id=1)
EA, EB = D['elemsA'], D['elemsB']
ra = EA[0]['refl'][0]; b += nd('RedBoost', 'boost', ra['p'], rotation=ra['ang'], length=float(ra['len']))
wa = EA[1]['wind'][0]; b += nd('RedSolarA', 'solar', wa['p'], rotation=round(math.radians(wa['ang']), 6), size=v(wa['size']))
ma = EA[2]['planets'][0]; b += nd('RedMagnet', 'magnet', ma['p'], size_class=ma['cls'], spin=ma['spin']) + viz('RedMagnet')
wb = EB[0]['wind'][0]; b += nd('RedSolar', 'solar', wb['p'], rotation=round(math.radians(wb['ang']), 6), size=v(wb['size']))
rb = EB[1]['refl'][0]; b += nd('RedBoostB', 'boost', rb['p'], rotation=rb['ang'], length=float(rb['len']))
mb = EB[2]['planets'][0]; b += nd('RedMagnetB', 'magnet', mb['p'], size_class=mb['cls'], spin=mb['spin']) + viz('RedMagnetB')
def room(name, rid, R, pc, pts, els, strong=False):
    o_ = R['p']; s = f'[node name="{name}" type="Node2D" parent="."]\nposition = {v(o_)}\nscript = ExtResource("room")\n' + ('strong = true\n' if strong else '') + f'entry_pos = {v(R["entry"])}\nentry_vel = {v(R["vel"])}\n' + (f'room_id = {rid}\n' if rid else '') + '\n'
    s += nd('RoomPlanet', 'rock', (pc['p'][0] - o_[0], pc['p'][1] - o_[1]), name, size_class=pc['cls']) + viz(f'{name}/RoomPlanet')
    for i, (p, (el, lb)) in enumerate(zip(pts, els)):
        s += f'[node name="P{i}" type="Node2D" parent="{name}"]\nposition = {v((p[0] - o_[0], p[1] - o_[1]))}\nscript = ExtResource("pt")\nindex = {i}\nelement = NodePath("../../{el}")\nlabel = "{lb}"\n\n'
    return s
RPa, RPb = B['planets'][1], B['planets'][2]
b += room('Room', 0, D['roomA'], RPa, D['pointsA'], [('RedBoost', 'TESS_LBL_REFLECTOR_BOOST'), ('RedSolarA', 'TESS_LBL_SOLAR_WIND'), ('RedMagnet', 'TESS_LBL_MAGNET')], strong=True)
b += room('RoomB', 1, D['roomB'], RPb, D['pointsB'], [('RedSolar', 'TESS_LBL_SOLAR_WIND'), ('RedBoostB', 'TESS_LBL_REFLECTOR_BOOST'), ('RedMagnetB', 'TESS_LBL_MAGNET')], strong=True)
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
       (PSn, so+'Turret_Cryo.tscn', 'cryo'), (PSn, so+'Turret_DeployStrong.tscn', 'deps'), (PSn, so+'WindBelt_Solar.tscn', 'solar'), (PSn, so+'BlueGiant.tscn', 'giant'),
       (PSn, so+'BlackHole_Sm.tscn', 'smbh'), (PSn, so+'Reflector_Boost.tscn', 'boost'), (PSn, so+'BlackHole_Orange.tscn', 'hole'), (PSn, so+'WormholeEndpoint.tscn', '4w'),
       ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PSn, so+'Obstacle_Asteroid.tscn', 'ast'), (PSn, so+'StarPickup.tscn', 'star'), (PSn, 'res://scenes/ui/HUD.tscn', 'hud')]
def tsol(s, rc, cf):  # 본 맵 밀기 + 방 밀기(방 들어간 프레임 cf + 방 답 가운데 A·N) — t158d_dbl.layer와 같은 절대 프레임
    L, a, n = s
    if n == 0: return '{"launch_frame": %d, "thrust": [%d, %d]}' % (L, cf+rc[1], cf+rc[1]+rc[2])
    return '{"launch_frame": %d, "thrust": [%d, %d, %d, %d]}' % (L, L+a, L+a+n, cf+rc[1], cf+rc[1]+rc[2])
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage149" type="Node2D"]
script = ExtResource("1")
stage_id = "stage149"
display_name = "S149_NAME"
fuel_seconds = {D['fuel3']}
world_bounds = Rect2(0, 0, {B['wb'][2]}, {B['wb'][3]})
max_speed = {B['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"BlueGiant": "gravity_down"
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
    m3 = sim43.main3(D, 0, 0); m3s = dict(m3, star=SP); li = copy.deepcopy(m3s); li['sun'][0]['item'] = 'gravity_down'
    for nm, s_, q_ in (('base', SOL, m3s), ('item', ITEM, li), ('item without', ITEM, m3), ('idle', (0, 0, 0), m3)):
        L, a, n = s_; r = sim42.run(q_, [L+a], [L+a+n] if n else [L+a], L=L, maxf=3000); print(nm, int(r['res'][0]), 'fuel left %.3f' % r['fuel'][0], 'star', bool(r['got'][0]) if 'got' in r else '-')
if 'write' in sys.argv:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage149', 'Stage149.tscn')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out))
