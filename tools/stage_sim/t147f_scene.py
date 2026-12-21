# T147f: t147f_lay.py → scenes/stages/stage126/Stage126.tscn . 값은 배치에서 그대로.
import os, t147f_lay as LY, t147f_g as g
l = g.full(LY.base()); SOL = LY.SOL; STAR = [104, 55, 16, 22, 22]; ITEM = [44, 29, 24, 41, 22]; SP = (1070.0, 493.0)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n, gp, m = s; A = L + a; return f"PackedInt32Array({A}, {A+n}, {A+n+gp}, {A+n+gp+m})"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; pu = l['pulsar'][0]; tu = l['turret'][0]
b = nd('GiantSprite', 'gsp', P[0]['p'], size_class=P[0]['cls'], fan_dir_deg=P[0]['fan']) + viz('GiantSprite') + nd('Lava', 'lava', P[1]['p'], size_class=P[1]['cls']) + viz('Lava')
b += nd('Sprite', 'spr', P[2]['p'], size_class=P[2]['cls'], fan_dir_deg=P[2]['fan']) + viz('Sprite') + nd('PlanetM', 'rock', P[3]['p'], size_class=P[3]['cls']) + viz('PlanetM')
b += nd('PulsarMs', 'ms', pu['p'], on_seconds=pu['on'], off_seconds=pu['off'], phase_seconds=pu['phase'])
b += nd('Laser', 'laser', tu['p'], aim_deg=tu['aim'], reach=tu['reach'], period_frames=tu['period'], phase_seconds=tu['phase'])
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
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_SpriteGiant.tscn', 'gsp'), (PS, pl+'Planet_Lava.tscn', 'lava'), (PS, pl+'Planet_Sprite.tscn', 'spr'),
       (PS, pl+'Planet_Rocky.tscn', 'rock'), (PS, so+'Pulsar_Ms.tscn', 'ms'), (PS, so+'Turret_Laser.tscn', 'laser'), (PS, so+'Obstacle_Comet.tscn', 'comet'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage126" type="Node2D"]
script = ExtResource("1")
stage_id = "stage126"
display_name = "S126_NAME"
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
"Laser": "ability_off"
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
os.makedirs('../../scenes/stages/stage126', exist_ok=True)
open('../../scenes/stages/stage126/Stage126.tscn', 'w', encoding='utf-8', newline='\n').write(s)
for n, S, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, g.off(l, 'turret', 0)), ('item without', ITEM, l), ('idle', [0]*5, l)):
    o = g.F.run(dict(q, star=SP), *[[x] for x in S], maxf=1500); print(n, S, 'res', o['res'], 'frame', o['fr'] + S[0], 'left', (1-o['used']).round(2), 'star', o['got'])
