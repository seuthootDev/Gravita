# T156a: t156a_c.json → scenes/stages/stage141/Stage141.tscn + 마감 확인(해법 셋 · 방치 · 아이템 하나 방치). python t156a_scene.py [chk]
import os, sys, json, math, numpy as np, sim42, t156a_g as g
_, l0, _ = json.load(open('t156a_c.json'))[0]; l = g.full(l0)
SOL = [96, 114, 11, 37, 22]; STAR = [94, 138, 25, 98, 23]; SP = (860.0, 320.0); ITEM = [90, 30, 23, 187, 4]; IT_NODE, IT = 'Ln2Planet', 'gravity_down'   # t156a_star.py
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(l, s, **kw): L, t = ab(s); q = sim42.run(dict(l, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1400, **kw); return int(q['res'][0]), int(q['fr'][0]), round(float(1 - q['used'][0]), 2), bool(q['got'][0])
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): return "PackedInt32Array(" + ", ".join(map(str, ab(s)[1])) + ")"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def gv(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = {p.get('ab', 'M'): p for p in l['planets']}; pu = l['pulsar'][0]; ge = l['geo'][0]; rf = l['refl'][0]
b = nd('Lava', 'lava', P['fire']['p'], size_class=P['fire']['cls']) + gv('Lava') + nd('Ln2Planet', 'ln2', P['ice']['p'], size_class=P['ice']['cls']) + gv('Ln2Planet')
b += nd('PlanetM', 'rock', P['M']['p'], size_class=P['M']['cls']) + gv('PlanetM')
b += nd('GiantSprite', 'gsp', P['sprite']['p'], size_class=P['sprite']['cls'], fan_dir_deg=P['sprite']['fan']) + gv('GiantSprite')
b += nd('PulsarMs', 'ms', pu['p'], on_seconds=pu['on'], off_seconds=pu['off'], phase_seconds=pu['phase'])
b += nd('CarringtonStorm', 'car', ge['p'], radius=ge['r'], flip_seconds=ge['flip'], phase_seconds=ge['phase'])
b += nd('BoostReflector', 'boost', rf['p'], rotation=rf['ang'], length=float(rf['len']))
for k, q in enumerate(l['comet']): b += nd(f'Comet{k+1}', 'comet', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Lava.tscn', 'lava'), (PS, pl+'Planet_Ln2.tscn', 'ln2'), (PS, pl+'Planet_Rocky.tscn', 'rock'),
       (PS, pl+'Planet_SpriteGiant.tscn', 'gsp'), (PS, so+'Pulsar_Ms.tscn', 'ms'), (PS, so+'GeoStorm_Carrington.tscn', 'car'), (PS, so+'Reflector_Boost.tscn', 'boost'), (PS, so+'Obstacle_Comet.tscn', 'comet'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage141" type="Node2D"]
script = ExtResource("1")
stage_id = "stage141"
display_name = "S141_NAME"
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
"{IT_NODE}": "{IT}"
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
os.makedirs('../../scenes/stages/stage141', exist_ok=True)
open('../../scenes/stages/stage141/Stage141.tscn', 'w', encoding='utf-8', newline='\n').write(s)
li = g.full(g.off(l0, ('planets', 1), IT))
for n, S_, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, li), ('item without', ITEM, l)): print(n, ab(S_), one(q, S_))
if 'chk' in sys.argv: print('idle', g.idle(l0), 'base fuel used', round(1 - one(l, SOL)[2], 2))
