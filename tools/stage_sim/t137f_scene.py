# T137f: t137f_final.json → scenes/stages/stage106/Stage106.tscn
import json, os, math
l = json.load(open('t137f_final.json'))
SOL = (177, 42, 8); STAR = (173, 41, 5); ITEM = (6, 175, 15)  # (L, A, N) → 밀기 [L+A, L+A+N)
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
jet, pm = l['planets']; ms, po = l['pulsar']; gun = l['turret'][0]; wd = l['wind'][0]
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return f"PackedInt32Array({t[0] + t[1]}, {t[0] + t[1] + t[2]})"
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetGiant.tscn" id="giant"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar_Ms.tscn" id="ms"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar.tscn" id="pulsar"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Toxic.tscn" id="planet"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Gun.tscn" id="gun"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt_Solar.tscn" id="solar"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage106" type="Node2D"]
script = ExtResource("1")
stage_id = "stage106"
display_name = "S106_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1600, 756)
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"GiantJet": "ability_off"
}}

[node name="GiantJet" parent="." instance=ExtResource("giant")]
size_class = {jet['cls']}
jet_dir_deg = {jet['dir']}
jet_phase = {jet['phase']}
position = {v(jet['p'])}
{gv('GiantJet')}
[node name="PulsarMs" parent="." instance=ExtResource("ms")]
position = {v(ms['p'])}
on_seconds = {ms['on']}
off_seconds = {ms['off']}
phase_seconds = {ms['phase']}

[node name="Pulsar" parent="." instance=ExtResource("pulsar")]
position = {v(po['p'])}
on_seconds = {po['on']}
off_seconds = {po['off']}
phase_seconds = {po['phase']}

[node name="Planet" parent="." instance=ExtResource("planet")]
size_class = {pm['cls']}
position = {v(pm['p'])}
{gv('Planet')}
[node name="TurretGun" parent="." instance=ExtResource("gun")]
position = {v(gun['p'])}
aim_deg = {gun['aim']}
reach = {gun['reach']}
period_frames = {gun['period']}
phase_seconds = {gun['phase']}
target = NodePath("../Planet")

[node name="SolarWind" parent="." instance=ExtResource("solar")]
position = {v(wd['p'])}
rotation = {round(math.radians(wd['ang']), 6)}
size = Vector2({wd['size'][0]}, {wd['size'][1]})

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
os.makedirs('../../scenes/stages/stage106', exist_ok=True); open('../../scenes/stages/stage106/Stage106.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
