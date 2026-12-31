# T158b: t158b_lead3.json[0](본 맵) + t158b_D.json(방 A·B·층 1·2 해법, t158b_dbl.py) + t158b_star.json + t158b_item.json -> scenes/stages/stage147/Stage147.tscn
# (이중 테서랙트 일반 2 병렬, 틀 = t156b_scene.py + T157_Tess2 + Stage114 오렌지 요소). python t158b_scene.py [write] [chk]
import json, math, os, sys, t158b_g as g
DD = json.load(open('t158b_D2.json')); D = DD['D']   # 2026-12-31 쉽게 고침(출발 여유·대기·비행 시간): 본 맵도 D2에서 읽음
l = dict(D['base'], planets=D['base']['planets'][:-2], HA=D['holeA'], HB=D['holeB'])
SP = tuple(DD['star']); SOL = STAR = tuple(DD['sol3']); ITEM = (32, 90, 19)   # 별 = 기본 길 위, 반복 FRB 무력화(ability_off)
s1, s2 = DD['s1'], DD['s2']
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n = s; return f"PackedInt32Array({L+a}, {L+a+n})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
NP = lambda n: f'NodePath("../{n}")'; Z = 'Vector2(0, 0)'
FR, PL, MT, PS = l['planets']; GU = l['turret'][0]; GE = l['geo'][0]
assert FR['ab'] == 'frb' and FR['strong'] and PL['cls'] == 2 and MT['ab'] == 'mag' and MT['strong'] and PS['cls'] == 0 and GU['kind'] == 'gun' and GU['strong'] and GE['strong'] and GU['target'] == 1
b = nd('FrbRep', 'frbrep', FR['p'], size_class=FR['cls'], burst_phase=FR['phase']) + viz('FrbRep') + nd('PlanetL', 'rock', PL['p'], size_class=2) + viz('PlanetL')
b += nd('Magtail', 'tail', MT['p'], size_class=MT['cls'], spin=MT['spin'], tail_dir_deg=MT['tail']) + viz('Magtail') + nd('PlanetS', 'rock', PS['p'], size_class=0) + viz('PlanetS')
b += nd('GunRev', 'gunrev', GU['p'], aim_deg=round(GU['aim'] % 360, 2), reach=GU['reach'], period_frames=GU['period'], phase_seconds=GU['phase'], target=NP('PlanetL'))
b += nd('CarringtonStorm', 'car', GE['p'], radius=float(GE['r']), flip_seconds=GE['flip'], phase_seconds=GE['phase'])
for k, q in enumerate(l['comet']): b += nd(f'Comet{k+1}', 'comet', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
b += nd('OrangeHole', 'hole', l['HA']) + nd('OrangeHoleB', 'hole', l['HB'], room_id=1)
EA, EB = D['elemsA'], D['elemsB']; mg = EA[0]['planets'][0]; ra = EA[1]['refl'][0]; wa = EA[2]['wind'][0]; wi, wo = EB[0]['worm']; rb = EB[1]['refl'][0]; wb = EB[2]['wind'][0]
b += nd('OrangeMagnet', 'magnet', mg['p'], size_class=mg['cls'], spin=mg['spin']) + viz('OrangeMagnet')
b += nd('OrangeRefl', 'refl', ra['p'], rotation=ra['ang'], length=float(ra['len'])) + nd('OrangeWind', 'wind', wa['p'], rotation=round(math.radians(wa['ang']), 6), size=v(wa['size']))
b += nd('OrangeWormIn', '4w', wi['p'], partner_path=NP('OrangeWormOut'), arrival_offset=Z) + '[node name="Sprite2D" parent="OrangeWormIn" index="0"]\ntexture = ExtResource("4a")\n\n'
b += nd('OrangeWormOut', '4w', wo['p'], exit_only='true', arrival_offset=Z) + '[node name="Sprite2D" parent="OrangeWormOut" index="0"]\ntexture = ExtResource("4a")\n\n'
b += '[node name="OrangeLink" type="Node2D" parent="."]\nscript = ExtResource("4l")\na_path = NodePath("../OrangeWormIn")\nb_path = NodePath("../OrangeWormOut")\npair_style = 1\n\n'
b += nd('OrangeReflB', 'refl', rb['p'], rotation=rb['ang'], length=float(rb['len'])) + nd('OrangeWindB', 'wind', wb['p'], rotation=round(math.radians(wb['ang']), 6), size=v(wb['size']))
def room(name, rid, R, pc, pts, els):
    o_ = R['p']; s = f'[node name="{name}" type="Node2D" parent="."]\nposition = {v(o_)}\nscript = ExtResource("room")\nentry_pos = {v(R["entry"])}\nentry_vel = {v(R["vel"])}\n' + (f'room_id = {rid}\n' if rid else '') + '\n'
    s += nd('RoomPlanet', 'rock', (pc['p'][0] - o_[0], pc['p'][1] - o_[1]), name, size_class=pc['cls']) + viz(f'{name}/RoomPlanet')
    for i, (p, (el, lb, extra)) in enumerate(zip(pts, els)):
        s += f'[node name="P{i}" type="Node2D" parent="{name}"]\nposition = {v((p[0] - o_[0], p[1] - o_[1]))}\nscript = ExtResource("pt")\nindex = {i}\nelement = NodePath("../../{el}")\n' + (f'elements = Array[NodePath]([{extra}])\n' if extra else '') + f'label = "{lb}"\n\n'
    return s
RPa, RPb = D['base']['planets'][-2], D['base']['planets'][-1]
b += room('Room', 0, D['roomA'], RPa, D['pointsA'], [('OrangeMagnet', 'TESS_LBL_MAGNET', ''), ('OrangeRefl', 'TESS_LBL_REFLECTOR', ''), ('OrangeWind', 'TESS_LBL_WIND', '')])
b += room('RoomB', 1, D['roomB'], RPb, D['pointsB'], [('OrangeWormIn', 'TESS_LBL_WORMHOLE', 'NodePath("../../OrangeWormOut"), NodePath("../../OrangeLink")'), ('OrangeReflB', 'TESS_LBL_REFLECTOR', ''), ('OrangeWindB', 'TESS_LBL_WIND', '')])
b += nd('Ship', '2', l['ship'], initial_velocity=v(l['v0'])) + f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PSn = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PSn, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PSn, pl+'Planet_FrbRep.tscn', 'frbrep'), (PSn, pl+'Planet_Rocky.tscn', 'rock'),
       (PSn, pl+'Planet_Magtail.tscn', 'tail'), (PSn, pl+'Planet_Magnet.tscn', 'magnet'), (PSn, so+'Turret_GunRev.tscn', 'gunrev'), (PSn, so+'GeoStorm_Carrington.tscn', 'car'), (PSn, so+'Obstacle_Comet.tscn', 'comet'),
       (PSn, so+'BlackHole_Orange.tscn', 'hole'), (PSn, so+'Reflector.tscn', 'refl'), (PSn, so+'WindBelt.tscn', 'wind'), (PSn, so+'WormholeEndpoint.tscn', '4w'), ('Script', so+'WormholeLink.gd', '4l'),
       ('Texture2D', 'res://assets/svg/space/wormhole_amber.svg', '4a'), ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PSn, so+'StarPickup.tscn', 'star'), (PSn, 'res://scenes/ui/HUD.tscn', 'hud')]
def tsol(s): return '{"launch_frame": %d, "thrust": [%d, %d]}' % (s[0], s[1][0], s[2][0])
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage147" type="Node2D"]
script = ExtResource("1")
stage_id = "stage147"
display_name = "S147_NAME"
fuel_seconds = {D['fuel3']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"FrbRep": "ability_off"
}}
tess_solution = {tsol(s1)}
tess_fuel_seconds = {round(D['fuel1'], 4)}
tess_answer = 0
tess_solution_b = {tsol(s2)}
tess_answer_b = 0
tess_fuel_seconds_b = {round(D['fuel2'], 4)}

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
    import sim42, sim43; m3 = dict(sim43.main3(D, 0, 0), star=SP); li = dict(m3, planets=[dict(FR, item='ability_off')] + m3['planets'][1:])
    for nm, s_, q_ in (('base', SOL, m3), ('item', ITEM, li), ('item without', ITEM, m3)):
        L, a, n = s_; q = sim42.run(q_, [L+a], [L+a+n], L=L, maxf=3000); print(nm, int(q['res'][0]), 'fuel left %.3f' % q['fuel'][0], 'star', bool(q['got'][0]))
if 'write' in sys.argv:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage147', 'Stage147.tscn')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out))
