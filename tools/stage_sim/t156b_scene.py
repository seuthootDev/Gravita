# T156b: t156b_c3.json(본 맵, c2 포대를 빔 줄 뒤로 민 것) + t156b_room.json[0](방, 달 위상 S) + t156b_wr.json(● 가속 반사판 4번 · ▲ 자기꼬리 행성 4번) → scenes/stages/stage142/Stage142.tscn
# (강화 테서랙트, 틀 = t152i_scene.py). python t156b_scene.py [write] [chk]
import json, math, os, sys, numpy as np, t156b_g as g
o, l, S_ = json.load(open(os.environ.get('C142', 't156b_c3.json')))[0]; R = json.load(open('t156b_room.json'))[0]; cf = R['cfg']; wr = json.load(open('t156b_wr.json')); RF = wr['0'][4][1]; MT = wr['1'][4][1]
SOL = [152, 33, 21]; STAR = [166, 0, 24]; SP = (1035., 435.)          # 첫 바퀴(t156b_star · 넓은 기본 탐색) (L, A, N), 본 맵 2 밀기 하나, 둘 다 L ≤ 300
_, TL, TA, TN, CORE, _f, RN, _b = R['b']; RA = 12                   # 본 맵 1 (L, A, N) → 코어 frame → 방 밀기 코어 + 12부터 RN (t156b_join, 달 위상 S 120)
NEB = l['neb']; WI = l['W_']                                         # 암흑 성운(보기만, 이긴 밀기 시작 79%가 안) · 답 태양풍 띠
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n = s; return f"PackedInt32Array({L+a}, {L+a+n})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
FR, PL = l['planets']; LA_, CR_ = l['turret']; SU = l['sun'][0]
assert LA_['kind'] == 'laser' and CR_['kind'] == 'freeze' and all(t.get('strong') for t in l['turret']) and FR['ab'] == 'frb' and FR['strong'] and PL['cls'] == 2 and SU['strong'] and WI['strong']
tu = lambda n, r, t: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=t['reach'], period_frames=t['period'], phase_seconds=t['phase'])
b = nd('FrbRep', 'frbrep', FR['p'], size_class=FR['cls'], burst_phase=FR['phase']) + viz('FrbRep') + nd('PlanetL', 'rock', PL['p'], size_class=2) + viz('PlanetL')
b += tu('RapidLaser', 'rapid', LA_) + tu('Cryo', 'cryo', CR_) + nd('BlueGiant', 'giant', SU['p'], phase_seconds=SU['phase'])
for k, q in enumerate(g.comets(l['cs'])): b += nd(f'Comet{k+1}', 'comet', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
b += nd('DarkNebula', 'neb', NEB['p'], radius=float(NEB['r']), travel=v(NEB['travel']), drift_phase=NEB['phase'])
b += nd('OrangeHole', 'hole', l['O_']) + nd('OrangeBoost', 'boost', RF['p'], rotation=RF['ang'], length=float(RF['len']))
b += nd('OrangeMagtail', 'tail', MT['p'], size_class=MT['cls'], spin=MT['spin'], tail_dir_deg=MT['tail']) + viz('OrangeMagtail')
b += nd('OrangeSolar', 'solar', WI['p'], rotation=round(math.radians(WI['ang']), 6), size=v(WI['size']))
b += f'[node name="Room" type="Node2D" parent="."]\nposition = Vector2(4000, 0)\nscript = ExtResource("room")\nstrong = true\nentry_pos = {v(cf["entry"])}\nentry_vel = {v(cf["vel"])}\n\n' + nd('RoomPlanet', 'rocky', cf['pc'], 'Room', size_class=cf['pcls']) + viz('Room/RoomPlanet')
for i, m in enumerate(cf['moons']):
    b += f'[node name="MoonOrbit{i+1}" type="Node2D" parent="Room/RoomPlanet"]\nz_index = -1\nscript = ExtResource("4")\nradius = {round(m["R"], 2)}\ndash_color = Color(0.85, 0.87, 0.91, 0.22)\ndash_len = 4.0\ngap_len = 9.0\nwidth = 1.5\n\n'
    b += f'[node name="RoomMoon{i+1}" parent="Room" instance=ExtResource("moon")]\nsize_class = {m["cls"]}\norbit_target = NodePath("../RoomPlanet")\norbit_radius = {round(m["R"], 2)}\norbit_speed = {round(m["w"], 7)}\nphase_rad = {round((m["ph"] + m["w"]*R["S"]/60) % (2*math.pi), 4)}\n\n'
for i, (p, el, lb) in enumerate(((R['w1'], 'OrangeBoost', 'TESS_LBL_REFLECTOR_BOOST'), (R['w2'], 'OrangeMagtail', 'TESS_LBL_MAGTAIL'), (R['ans'], 'OrangeSolar', 'TESS_LBL_SOLAR_WIND'))):
    b += f'[node name="P{i}" type="Node2D" parent="Room"]\nposition = {v(p)}\nscript = ExtResource("pt")\nindex = {i}\nelement = NodePath("../../{el}")\nlabel = "{lb}"\n\n'
b += nd('Ship', '2', l['ship'], initial_velocity=v(l['v0'])) + f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_FrbRep.tscn', 'frbrep'), (PS, pl+'Planet_Rocky.tscn', 'rock'),
       (PS, so+'Turret_Rapid.tscn', 'rapid'), (PS, so+'Turret_Cryo.tscn', 'cryo'), (PS, so+'BlueGiant.tscn', 'giant'), (PS, so+'Obstacle_Comet.tscn', 'comet'), (PS, so+'DarkNebula.tscn', 'neb'),
       (PS, so+'BlackHole_Orange.tscn', 'hole'), (PS, so+'Reflector_Boost.tscn', 'boost'), (PS, pl+'Planet_Magtail.tscn', 'tail'), (PS, so+'WindBelt_Solar.tscn', 'solar'),
       (PS, so+'Obstacle_NaturalSatellite.tscn', 'moon'), ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
b = b.replace('ExtResource("rocky")', 'ExtResource("rock")')
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage142" type="Node2D"]
script = ExtResource("1")
stage_id = "stage142"
display_name = "S142_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}
tess_solution = {{"launch_frame": {TL}, "thrust": [{TL+TA}, {TL+TA+TN}, {CORE+RA}, {CORE+RA+RN}]}}
tess_fuel_seconds = {l['tf']}
tess_answer = 2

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
if 'chk' in sys.argv:  # 시뮬(sim42 묶음 사본)로 기본·별·방치 확인
    for nm, s_ in (('base', SOL), ('star', STAR)):
        q = g.go(dict(l, star=SP), [[s_[0]], [s_[1]], [s_[2]], [0], [0]], 2, 1400); print(nm, int(q['res'][0]), int(q['fr'][0]), 'fuel used %.3f' % q['used'][0], 'star', bool(q['got'][0]))
    q = g.go(l, [[TL], [TA], [TN], [0], [0]], 1, 1400); print('tess map1', int(q['res'][0]), 'core_f', int(q['core_f'][0]) + TL, 'expected', CORE, 'fuel left f', round(float(q['fuel'][0])*60, 1))
    print('idle2', g.idle(l, 2, 1), 'idle1', g.idle(l, 1, 1))
if 'write' in sys.argv:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage142', 'Stage142.tscn')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out), 'tess', TL, TA, TN, CORE, RN)
