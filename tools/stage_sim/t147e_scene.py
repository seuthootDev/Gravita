# T147e: t147e_lay.py → scenes/stages/stage125/Stage125.tscn (퍼즐 → 웜홀 → 은하수 길 문 → 번개 사다리 → Goal). 값은 배치에서 그대로.
import os, t147e_lay as LY, t147e_g as g
l = LY.base(); SOL = [250, 58, 16, 144, 25]; STAR = [490, 54, 20, 116, 20]; ITEM = [130, 84, 7, 111, 12]; SP = (951.1, 401.5)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n, gp, m = s; A = L + a; return f"PackedInt32Array({A}, {A+n}, {A+n+gp}, {A+n+gp+m})"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; frb, jet, blue, tgf = P[:4]; R = l['refl']; wi, wo = l['worm']; car = l['geo'][0]; hu, s1, s2 = l['storm']
b = nd('FrbRep', 'frbrep', frb['p'], size_class=frb['cls'], burst_phase=frb['phase']) + viz('FrbRep')
b += nd('SuperJet', 'super', jet['p'], size_class=jet['cls'], jet_dir_deg=jet['dir'], jet_phase=jet['phase']) + viz('SuperJet')
b += nd('StrongJet', 'sjet', blue['p'], size_class=blue['cls'], jet_dir_deg=blue['dir']) + viz('StrongJet')
b += nd('StrongTgf', 'stgf', tgf['p'], size_class=tgf['cls'], jet_phase=tgf['phase']) + viz('StrongTgf')
b += nd('ReflectorBoost', 'boost', R[0]['p'], rotation=R[0]['ang'], length=R[0]['len'])
b += nd('CarringtonStorm', 'car', car['p'], radius=car['r'], flip_seconds=car['flip'], phase_seconds=car['phase'])
b += nd('Hurricane', 'hurr', hu['p'], spin=hu['spin']) + nd('StormTop', 'storm', s1['p']) + nd('StormExit', 'storm', s2['p'])
b += nd('WormIn', '4w', wi['p'], partner_path='NodePath("../WormOut")', arrival_offset='Vector2(0, 0)') + nd('WormOut', '4w', wo['p'], partner_path='NodePath("../WormIn")', arrival_offset='Vector2(0, 0)')
b += '[node name="WormLink" type="Node2D" parent="."]\nscript = ExtResource("4l")\na_path = NodePath("../WormIn")\nb_path = NodePath("../WormOut")\n\n'
b += '[node name="FinRail" parent="." instance=ExtResource("mw")]\npoints = PackedVector2Array(' + ', '.join(f"{round(float(p[0]), 2)}, {round(float(p[1]), 2)}" for p in l['rail'][0]['pts']) + ')\n\n'
path = ['FinRail'] + [x for i in range(1, 5) for x in (f'FinReflector{i}', f'FinJet{i}')]
b += nd('FinaleZone', 'fz', l['fin']['p'], radius=l['fin']['r'], ride='true', ride_max_speed=l['fin']['vmax'], finale_path='Array[NodePath]([' + ', '.join(f'NodePath("../{x}")' for x in path) + '])')
for i in range(1, 5):
    j, r = P[3+i], R[i]
    b += nd(f'FinJet{i}', 'sjet', j['p'], size_class=j['cls'], jet_dir_deg=j['dir']) + viz(f'FinJet{i}') + nd(f'FinReflector{i}', 'refl', r['p'], rotation=r['ang'], length=r['len'])
b += nd('Ship', '2', l['ship'], initial_velocity=v(l['v0']))
b += f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_FrbRep.tscn', 'frbrep'), (PS, pl+'Planet_JetSuper.tscn', 'super'),
       (PS, pl+'Planet_JetBlueStrong.tscn', 'sjet'), (PS, pl+'Planet_TgfStrong.tscn', 'stgf'), (PS, so+'Reflector_Boost.tscn', 'boost'), (PS, so+'Reflector.tscn', 'refl'), (PS, so+'GeoStorm_Carrington.tscn', 'car'),
       (PS, so+'PlasmaHurricane.tscn', 'hurr'), (PS, so+'PlasmaStorm.tscn', 'storm'), (PS, so+'WormholeEndpoint.tscn', '4w'), ('Script', so+'WormholeLink.gd', '4l'), (PS, so+'MilkyWay.tscn', 'mw'), (PS, so+'FinaleZone.tscn', 'fz'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage125" type="Node2D"]
script = ExtResource("1")
stage_id = "stage125"
display_name = "S125_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"SuperJet": "ability_off"
}}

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
os.makedirs('../../scenes/stages/stage125', exist_ok=True)
open('../../scenes/stages/stage125/Stage125.tscn', 'w', encoding='utf-8', newline='\n').write(s)
for n, S, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, g.off(l, 'planets', 1)), ('item without', ITEM, l), ('idle', [0]*5, l)):
    o = g.F.run(dict(q, star=SP), *[[x] for x in S], maxf=1800)
    print(n, S, 'res', o['res'], 'frame', o['fr'] + S[0], 'left', (1-o['used']).round(2), 'star', o['got'], 'bands', g.bands(q, S, tank=48, maxf=1700) if n in ('base', 'star', 'item') else '')
