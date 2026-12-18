# T137j: t137j_final.json → scenes/stages/stage110/Stage110.tscn
import json, os, math
l = json.load(open('t137j_final.json'))
SOL = (127, 50, 15); STAR = (129, 57, 14); ITEM = (190, 58, 20)  # (L, A, N) → 밀기 [L+A, L+A+N). 아이템 = 레이저 능력 무효(지름길)
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return f"PackedInt32Array({t[0] + t[1]}, {t[0] + t[1] + t[2]})"
lava = l['planets'][0]; ms = l['pulsar'][0]; las = l['turret'][0]; rf = l['refl'][0]
giant = [s for s in l['sun'] if not s.get('fin')][0]; fg = [s for s in l['sun'] if s.get('fin')][0]
pw = [w for w in l['wind'] if not w.get('fin')][0]; fw = [w for w in l['wind'] if w.get('fin')]
wi, wo = l['worm']; fin = l['fin']
def wind(name, w): return f'''
[node name="{name}" parent="." instance=ExtResource("solar")]
position = {v(w['p'])}
rotation = {round(math.radians(w['ang']), 6)}
size = {v(w['size'])}
'''
def gnode(name, s): return f'''
[node name="{name}" parent="." instance=ExtResource("giant")]
position = {v(s['p'])}
flare_period_seconds = {s['period']}
flare_on_seconds = {s['on']}
phase_seconds = {s['phase']}
'''
finw = ''.join(wind(f'FinWind{i + 1}', w) for i, w in enumerate(fw))
fpath = ', '.join(['NodePath("../FinGiant")'] + [f'NodePath("../FinWind{i + 1}")' for i in range(len(fw))])
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlueGiant.tscn" id="giant"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Lava.tscn" id="lava"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar_Ms.tscn" id="ms"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Laser.tscn" id="laser"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector_Boost.tscn" id="refl"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt_Solar.tscn" id="solar"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WormholeEndpoint.tscn" id="4w"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/WormholeLink.gd" id="4l"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/FinaleZone.tscn" id="fz"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[sub_resource type="CircleShape2D" id="CircleShape2D_worm"]
radius = {wi.get('r', 22.0)}

[node name="Stage110" type="Node2D"]
script = ExtResource("1")
stage_id = "stage110"
display_name = "S110_NAME"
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

[node name="Laser" parent="." instance=ExtResource("laser")]
position = {v(las['p'])}
aim_deg = {las['aim']}
reach = {las['reach']}
period_frames = {las['period']}
phase_seconds = {las['phase']}

[node name="PulsarMs" parent="." instance=ExtResource("ms")]
position = {v(ms['p'])}
on_seconds = {ms['on']}
off_seconds = {ms['off']}
phase_seconds = {ms['phase']}

[node name="BoostRefl" parent="." instance=ExtResource("refl")]
position = {v(rf['p'])}
rotation = {rf['ang']}
length = {rf['len']}

[node name="LavaPlanet" parent="." instance=ExtResource("lava")]
size_class = {lava['cls']}
position = {v(lava['p'])}
{gv('LavaPlanet')}{gnode('BlueGiant', giant)}{wind('SolarWind', pw)}
[node name="WormIn" parent="." instance=ExtResource("4w")]
position = {v(wi['p'])}
partner_path = NodePath("../WormOut")
arrival_offset = {v(wi['off'])}

[node name="CollisionShape2D" parent="WormIn" index="1"]
shape = SubResource("CircleShape2D_worm")

[node name="WormOut" parent="." instance=ExtResource("4w")]
position = {v(wo['p'])}
partner_path = NodePath("../WormIn")
arrival_offset = {v(wo['off'])}

[node name="WormLink" type="Node2D" parent="."]
script = ExtResource("4l")
a_path = NodePath("../WormIn")
b_path = NodePath("../WormOut")

[node name="FinaleZone" parent="." instance=ExtResource("fz")]
position = {v(fin['p'])}
radius = {fin['r']}
ride = true
ride_max_speed = {round(fin['vmax'], 2)}
finale_path = Array[NodePath]([{fpath}])
{gnode('FinGiant', fg)}{finw}
[node name="Ship" parent="." instance=ExtResource("2")]
position = {v(l['ship'])}
initial_velocity = {v(l['v0'])}

[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

[node name="StarPickup" parent="." instance=ExtResource("star")]
position = {v(l['star'])}

[node name="BG" type="CanvasLayer" parent="."]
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
os.makedirs('../../scenes/stages/stage110', exist_ok=True); open('../../scenes/stages/stage110/Stage110.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
