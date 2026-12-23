# T152d: t152d_r3.json(본 맵) + t152d_room.json[0](방, 달 위상 S) + t152d_wr.json(● 0번 · ◆ 4번) → scenes/stages/stage134/Stage134.tscn (테서랙트 일반, 틀 = t147d_scene.py)
import json, math, os
o, l, S_ = json.load(open('t152d_r3.json'))[0]; R = json.load(open('t152d_room.json'))[0]; cf = R['cfg']; wr = json.load(open('t152d_wr.json')); WI = wr['0'][0][1]; WO = wr['1'][4][1]
SOL = [354, 54, 41]; STAR = [2, 9, 43]; SP = (455., 630.)      # t152d_star2·star3 (L, A, N), 본 맵 2 밀기 하나
_, TL, TA, TN, CORE, _f, RN, _b = R['b']; RA = 12                # 본 맵 1 (L, A, N) → 코어 frame → 방 밀기 코어 + 12부터 RN (t152d_join)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n = s; return f"PackedInt32Array({L+a}, {L+a+n})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; TU = l['turret']; NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
tu = lambda n, r, t, **kw: nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=t['reach'], period_frames=t['period'], phase_seconds=t['phase'], **kw)
b = nd('PlanetL', 'rock', P[0]['p'], size_class=P[0]['cls']) + viz('PlanetL') + nd('FrbRep', 'frbrep', P[1]['p'], size_class=P[1]['cls'], burst_phase=P[1]['phase']) + viz('FrbRep')
b += tu('RapidLaser', 'rapid', TU[0]) + tu('GunRev', 'gunrev', TU[1], target=NP('PlanetL')) + tu('Cryo', 'cryo', TU[2])
b += nd('OrangeHole', 'hole', l['O_']) + nd('OrangeMagnet', 'magnet', P[2]['p'], size_class=P[2]['cls'], spin=P[2]['spin']) + viz('OrangeMagnet')
b += nd('OrangeWind', 'wind', WI['p'], rotation=round(math.radians(WI['ang']), 6), size=v(WI['size']))
b += nd('OrangeWormIn', '4w', WO[0]['p'], partner_path=NP('OrangeWormOut'), arrival_offset=Z) + '[node name="Sprite2D" parent="OrangeWormIn" index="0"]\ntexture = ExtResource("4a")\n\n'
b += nd('OrangeWormOut', '4w', WO[1]['p'], partner_path=NP('OrangeWormIn'), arrival_offset=Z) + '[node name="Sprite2D" parent="OrangeWormOut" index="0"]\ntexture = ExtResource("4a")\n\n'
b += '[node name="OrangeLink" type="Node2D" parent="."]\nscript = ExtResource("4l")\na_path = NodePath("../OrangeWormIn")\nb_path = NodePath("../OrangeWormOut")\npair_style = 1\n\n'
b += f'[node name="Room" type="Node2D" parent="."]\nposition = Vector2(4000, 0)\nscript = ExtResource("room")\nentry_pos = {v(cf["entry"])}\nentry_vel = {v(cf["vel"])}\n\n' + nd('RoomPlanet', 'rock', cf['pc'], 'Room', size_class=cf['pcls']) + viz('Room/RoomPlanet')
for i, m in enumerate(cf['moons']):
    b += f'[node name="MoonOrbit{i+1}" type="Node2D" parent="Room/RoomPlanet"]\nz_index = -1\nscript = ExtResource("4")\nradius = {round(m["R"], 2)}\ndash_color = Color(0.85, 0.87, 0.91, 0.22)\ndash_len = 4.0\ngap_len = 9.0\nwidth = 1.5\n\n'
    b += f'[node name="RoomMoon{i+1}" parent="Room" instance=ExtResource("moon")]\nsize_class = {m["cls"]}\norbit_target = NodePath("../RoomPlanet")\norbit_radius = {round(m["R"], 2)}\norbit_speed = {round(m["w"], 7)}\nphase_rad = {round((m["ph"] + m["w"]*R["S"]/60) % (2*math.pi), 4)}\n\n'
b += f'[node name="P0" type="Node2D" parent="Room"]\nposition = {v(R["w1"])}\nscript = ExtResource("pt")\nindex = 0\nelement = NodePath("../../OrangeWind")\nlabel = "TESS_LBL_WIND"\n\n'
b += f'[node name="P1" type="Node2D" parent="Room"]\nposition = {v(R["w2"])}\nscript = ExtResource("pt")\nindex = 1\nelement = NodePath("../../OrangeWormIn")\nelements = Array[NodePath]([NodePath("../../OrangeWormOut"), NodePath("../../OrangeLink")])\nlabel = "TESS_LBL_WORMHOLE"\n\n'
b += f'[node name="P2" type="Node2D" parent="Room"]\nposition = {v(R["ans"])}\nscript = ExtResource("pt")\nindex = 2\nelement = NodePath("../../OrangeMagnet")\nlabel = "TESS_LBL_MAGNET"\n\n'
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Rocky.tscn', 'rock'), (PS, pl+'Planet_FrbRep.tscn', 'frbrep'), (PS, pl+'Planet_Magnet.tscn', 'magnet'),
       (PS, so+'Turret_Rapid.tscn', 'rapid'), (PS, so+'Turret_GunRev.tscn', 'gunrev'), (PS, so+'Turret_Cryo.tscn', 'cryo'), (PS, so+'BlackHole_Orange.tscn', 'hole'), (PS, so+'WindBelt.tscn', 'wind'),
       (PS, so+'WormholeEndpoint.tscn', '4w'), ('Script', so+'WormholeLink.gd', '4l'), ('Texture2D', 'res://assets/svg/space/wormhole_amber.svg', '4a'),
       (PS, so+'Obstacle_NaturalSatellite.tscn', 'moon'), ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage134" type="Node2D"]
script = ExtResource("1")
stage_id = "stage134"
display_name = "S134_NAME"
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
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage134', 'Stage134.tscn')
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out), 'tess', TL, TA, TN, CORE, RN)
