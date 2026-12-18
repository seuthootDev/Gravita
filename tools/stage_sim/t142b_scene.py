# T142b: t142b_final.json → scenes/stages/stage112/Stage112.tscn
import json, os
l = json.load(open('t142b_final.json'))
SOL = (36, [84, 99, 111, 123]); STAR = (48, [112, 130, 166, 196]); ITEM = (12, [60, 75, 87, 99])  # 아이템 = 펄서 제거
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def thr(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
pu = l['pulsar'][0]; sm = l['smbh'][0]; rf = l['refl'][0]; w1, w2 = l['worm']; pl = l['planets'][0]
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar.tscn" id="pulsar"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole.tscn" id="bh"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole_Sm.tscn" id="smbh"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector.tscn" id="refl"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WormholeEndpoint.tscn" id="4w"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/WormholeLink.gd" id="4l"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Ringed.tscn" id="big"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage112" type="Node2D"]
script = ExtResource("1")
stage_id = "stage112"
display_name = "S112_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1440, 756)
max_speed = {l['vmax']}
solution_thrust = {thr(SOL[1])}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR[1])}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM[1])}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"Pulsar": "gravity_off"
}}

[node name="Pulsar" parent="." instance=ExtResource("pulsar")]
position = {v(pu['p'])}
on_seconds = {pu['on']}
off_seconds = {pu['off']}
phase_seconds = {pu['phase']}

[node name="BlackHoleSm" parent="." instance=ExtResource("smbh")]
position = {v(sm['p'])}
disk_phase_deg = {sm['phase']}

[node name="WormIn" parent="." instance=ExtResource("4w")]
position = {v(w1['p'])}
partner_path = NodePath("../WormOut")
arrival_offset = Vector2(0, 0)

[node name="WormOut" parent="." instance=ExtResource("4w")]
position = {v(w2['p'])}
partner_path = NodePath("../WormIn")
arrival_offset = Vector2(0, 0)

[node name="WormLink" type="Node2D" parent="."]
script = ExtResource("4l")
a_path = NodePath("../WormIn")
b_path = NodePath("../WormOut")

[node name="Reflector" parent="." instance=ExtResource("refl")]
position = {v(rf['p'])}
rotation = {rf['ang']}
length = {rf['len']}

[node name="BigPlanet" parent="." instance=ExtResource("big")]
size_class = {pl['cls']}
position = {v(pl['p'])}

[node name="GravityViz" type="Node2D" parent="BigPlanet"]
script = ExtResource("4")

[node name="BlackHole" parent="." instance=ExtResource("bh")]
position = {v(l['bh'][0])}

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
os.makedirs('../../scenes/stages/stage112', exist_ok=True); open('../../scenes/stages/stage112/Stage112.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
