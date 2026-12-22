# T147i: t147i_c.json(본 맵) + t147i_room.json[5](방) + t147i_wr.json(틀린 요소) → scenes/stages/stage129/Stage129.tscn (강화 테서랙트, 틀 = t147d_scene.py)
import json, math, os, t147i_g as g
c = json.load(open('t147i_c.json')); l = c['l']; R = json.load(open('t147i_room.json'))[5]; wr = json.load(open('t147i_wr.json')); cf = R['cfg']; RF, GE = wr['0'][0], wr['1'][1]
SOL = [22, 24, 26, 249, 7]; STAR = [735, 11, 25, 325, 14]; SP = (1008., 348.); _, TL, TA, TN, CORE, *_x = R['b']; RA, RN = 12, 19   # 방 밀기 = 코어 + 12f부터 19f(답 15~24f)  # 기본 = INBOX 2026-12-22 11:00(출발 ≤ 300f, _inb_t129rank2.py 별 안 먹는 칸, 옛 490,16,25,213,8)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n, gp, m = s; A = L + a; return f"PackedInt32Array({A}, {A+n}, {A+n+gp}, {A+n+gp+m})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n, par='.'): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; W = l['W']
b = nd('SuperJet', 'super', P[0]['p'], size_class=P[0]['cls'], jet_dir_deg=P[0]['dir'], jet_phase=P[0]['phase']) + viz('SuperJet') + nd('GiantSprite', 'gsp', P[1]['p'], size_class=P[1]['cls'], fan_dir_deg=P[1]['fan']) + viz('GiantSprite')
b += nd('FlareMagnetar', 'mgf', P[2]['p'], size_class=P[2]['cls'], spin=P[2]['spin'], SGRPH=P[2]['phase']) + viz('FlareMagnetar') + nd('Magtail', 'tail', P[3]['p'], size_class=P[3]['cls'], spin=P[3]['spin'], tail_dir_deg=P[3]['tail']) + viz('Magtail')
for k, q in enumerate(g.full(l, 0)['comet']): b += nd(f'Comet{k+1}', 'comet', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
b += nd('OrangeHole', 'hole', l['O']) + nd('OrangeSolar', 'solar', W['p'], rotation=round(math.radians(W['ang']), 6), size=v(W['size'])) + nd('OrangeBoost', 'boost', RF['p'], rotation=RF['ang'], length=float(RF['len']))
b += nd('OrangeCarrington', 'car', GE['p'], radius=float(GE['r']), flip_seconds=GE['flip'], phase_seconds=GE['phase'])
b += f'[node name="Room" type="Node2D" parent="."]\nposition = Vector2(4000, 0)\nscript = ExtResource("room")\nstrong = true\nentry_pos = {v(cf["entry"])}\nentry_vel = {v(cf["vel"])}\n\n' + nd('RoomPlanet', 'rocky', cf['pc'], 'Room', size_class=cf['pcls']) + viz('Room/RoomPlanet')
for i, m in enumerate(cf['moons']):
    b += f'[node name="MoonOrbit{i+1}" type="Node2D" parent="Room/RoomPlanet"]\nz_index = -1\nscript = ExtResource("4")\nradius = {round(m["R"], 2)}\ndash_color = Color(0.85, 0.87, 0.91, 0.22)\ndash_len = 4.0\ngap_len = 9.0\nwidth = 1.5\n\n'
for i, m in enumerate(cf['moons']):
    b += f'[node name="RoomMoon{i+1}" parent="Room" instance=ExtResource("moon")]\nsize_class = {m["cls"]}\norbit_target = NodePath("../RoomPlanet")\norbit_radius = {round(m["R"], 2)}\norbit_speed = {round(m["w"], 7)}\nphase_rad = {round((m["ph"] + m["w"]*R["S"]/60) % (2*math.pi), 4)}\n\n'
for i, (p, el, lb) in enumerate(((R['w1'], 'OrangeBoost', 'TESS_LBL_REFLECTOR_BOOST'), (R['w2'], 'OrangeCarrington', 'TESS_LBL_CARRINGTON'), (R['ans'], 'OrangeSolar', 'TESS_LBL_SOLAR_WIND'))):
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
b = b.replace('SGRPH', os.environ.get('SGRPH', 'sgr_phase'))
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_JetSuper.tscn', 'super'), (PS, pl+'Planet_SpriteGiant.tscn', 'gsp'), (PS, pl+'Planet_MagnetarFlare.tscn', 'mgf'), (PS, pl+'Planet_Magtail.tscn', 'tail'),
       (PS, so+'Obstacle_Comet.tscn', 'comet'), (PS, so+'BlackHole_Orange.tscn', 'hole'), (PS, so+'WindBelt_Solar.tscn', 'solar'), (PS, so+'Reflector_Boost.tscn', 'boost'), (PS, so+'GeoStorm_Carrington.tscn', 'car'),
       (PS, so+'Obstacle_NaturalSatellite.tscn', 'moon'), (PS, pl+'Planet_Rocky.tscn', 'rocky'), ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage129" type="Node2D"]
script = ExtResource("1")
stage_id = "stage129"
display_name = "S129_NAME"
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
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage129', 'Stage129.tscn')
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out), 'tess', TL, TA, TN, CORE)
