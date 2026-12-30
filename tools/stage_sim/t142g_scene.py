# T142g: t142g_final.json → scenes/stages/stage117/Stage117.tscn
import json, os
l = json.load(open('t142g_final.json'))
SOL = (57, [121, 134, 230, 257]); STAR = (56, [152, 175, 246, 256]); ITEM = (232, [305, 315, 396, 435])  # 아이템 = 마그네타 능력 무효. 2026-12-30 쉽게 다시 맞춘 배치
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def ta(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
spr, ps, mgr = l['planets']; geo, car = l['geo']; pu = l['pulsar'][0]
assert spr['ab'] == 'sprite' and not ps.get('ab') and mgr['ab'] == 'magnetar' and car.get('strong') and not geo.get('strong') and pu.get('strong')
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/GeoStorm.tscn" id="geo"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/GeoStorm_Carrington.tscn" id="car"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar_Ms.tscn" id="ms"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Sprite.tscn" id="sprite"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rocky"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Magnetar.tscn" id="mgr"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage117" type="Node2D"]
script = ExtResource("1")
stage_id = "stage117"
display_name = "S117_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1600, 756)
max_speed = {l['vmax']}
solution_thrust = {ta(SOL[1])}
launch_frame = {SOL[0]}
star_solution_thrust = {ta(STAR[1])}
star_launch_frame = {STAR[0]}
item_solution_thrust = {ta(ITEM[1])}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"Magnetar": "ability_off"
}}

[node name="GeoStorm" parent="." instance=ExtResource("geo")]
position = {v(geo['p'])}
radius = {geo['r']}
flip_seconds = {geo['flip']}
phase_seconds = {geo['phase']}

[node name="CarringtonStorm" parent="." instance=ExtResource("car")]
position = {v(car['p'])}
radius = {car['r']}
flip_seconds = {car['flip']}
phase_seconds = {car['phase']}

[node name="SpritePlanet" parent="." instance=ExtResource("sprite")]
size_class = {spr['cls']}
fan_dir_deg = {spr['fan']}
position = {v(spr['p'])}
{gv("SpritePlanet")}
[node name="PulsarMs" parent="." instance=ExtResource("ms")]
position = {v(pu['p'])}
on_seconds = {pu['on']}
off_seconds = {pu['off']}
phase_seconds = {pu['phase']}

[node name="PlanetS" parent="." instance=ExtResource("rocky")]
size_class = {ps['cls']}
position = {v(ps['p'])}
{gv("PlanetS")}
[node name="Magnetar" parent="." instance=ExtResource("mgr")]
size_class = {mgr['cls']}
position = {v(mgr['p'])}
spin = {mgr['spin']}
sgr_phase = {mgr['phase']}
{gv("Magnetar")}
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
os.makedirs('../../scenes/stages/stage117', exist_ok=True); open('../../scenes/stages/stage117/Stage117.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok', SOL, STAR, ITEM)
