# T147h: t147h_lay.py → scenes/stages/stage128/Stage128.tscn (값은 배치에서 그대로) + 해법 넷을 원본 sim40으로 확인.
import os, math, sim40, t147h_lay as LY, t147h_g as g
l = LY.base(); IT = g.off(l, 'planets', g.PM, 'gravity_down'); LENS = dict(p=(540.0, 372.0), rot=-0.75, radii=(78, 52), shift=(-20, -22))
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def ab(s): L, a, n, gp, m = s; return [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def thr(s): return f"PackedInt32Array({', '.join(map(str, ab(s)))})"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
bj, mt, mg, pm = l['planets']; s_ = l['sun'][0]; t = l['turret'][0]; cp, ca, cl = (653.0, 311.5), -106.0, 57.0; RUN = [112, 104, 34, 14, 35]
b = nd('JetBlue', 'jet', bj['p'], size_class=bj['cls'], jet_dir_deg=bj['dir']) + viz('JetBlue') + nd('Magtail', 'tail', mt['p'], size_class=mt['cls'], spin=mt['spin'], tail_dir_deg=mt['tail']) + viz('Magtail')
b += nd('MagnetPlanet', 'mag', mg['p'], size_class=mg['cls'], spin=mg['spin']) + viz('MagnetPlanet') + nd('PlanetM', 'gas', pm['p'], size_class=pm['cls']) + viz('PlanetM')
b += nd('BlueGiant', 'giant', s_['p'], flare_period_seconds=s_['period'], flare_on_seconds=s_['on'], phase_seconds=s_['phase'])
b += nd('Tanker', 'tanker', t['p'], aim_deg=t['aim'], reach=float(t['reach']), period_frames=t['period'], phase_seconds=t['phase'])
b += nd('Lens', 'lens', LENS['p'], rotation=LENS['rot'], radii=v(LENS['radii']), shift=v(LENS['shift'])) + nd('Ship', '2', l['ship'], initial_velocity=v(l['v0']))
b += f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', LY.STAR) + nd('Capsule', 'cap', cp, drift_deg=ca, drift_len=cl)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_JetBlue.tscn', 'jet'), (PS, pl+'Planet_Magtail.tscn', 'tail'), (PS, pl+'Planet_Magnet.tscn', 'mag'),
       (PS, pl+'Planet_Gas.tscn', 'gas'), (PS, so+'BlueGiant.tscn', 'giant'), (PS, so+'Ally_Tanker.tscn', 'tanker'), (PS, so+'GravLens.tscn', 'lens'), (PS, so+'Rescue_Capsule.tscn', 'cap'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t_}" path="{p}" id="{i}"]\n' for t_, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage128" type="Node2D"]
script = ExtResource("1")
stage_id = "stage128"
display_name = "S128_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(LY.SOL)}
launch_frame = {LY.SOL[0]}
star_solution_thrust = {thr(LY.STAR_SOL)}
star_launch_frame = {LY.STAR_SOL[0]}
item_solution_thrust = {thr(LY.ITEM_SOL)}
item_launch_frame = {LY.ITEM_SOL[0]}
item_solution_items = {{
"PlanetM": "gravity_down"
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
os.makedirs('../../scenes/stages/stage128', exist_ok=True)
open('../../scenes/stages/stage128/Stage128.tscn', 'w', encoding='utf-8', newline='\n').write(s)
cap = [dict(p=cp, ang=ca, speed=12.0, len=cl)]
for n, S, q in (('base', LY.SOL, l), ('star', LY.STAR_SOL, l), ('item', LY.ITEM_SOL, IT), ('item without', LY.ITEM_SOL, l), ('idle', [150, 0, 0, 0, 0], l), ('rescue', RUN, l)):
    a, b_, c, d = ab(S); o = sim40.run(dict(q, star=LY.STAR, rescue=cap), [a], [b_], A2=[c], B2=[d], L=S[0], maxf=S[0]+1500); print(n, ab(S), 'res', o['res'], 'frame', o['fr'], 'left', (1-o['used']).round(2), 'star', o['got'], 'resc', o['resc'], 'caps', o['cap_n'], 'end v', o['peak'].round())
