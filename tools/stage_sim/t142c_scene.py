# T142c: t142c_final.json → scenes/stages/stage113/Stage113.tscn
import json, os, math
l = json.load(open('t142c_final.json'))
def thr(L, c): A = L + c[0]; B = A + c[1]; A2 = B + c[2]; return (L, [A, B, A2, A2 + c[3]])
SOL = thr(80, (108, 14, 168, 8)); STAR = thr(80, (0, 12, 324, 14)); ITEM = thr(40, (84, 16, 180, 6))  # 아이템 = Laser2 능력 무효
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def ta(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
pu = l['pulsar'][0]; wd = l['wind'][0]; pm = l['planets'][0]; so = l['storm'][0]['orbit']; nb = l['clouds'][0]
lasers = ''.join(f'''
[node name="Laser{i + 1}" parent="." instance=ExtResource("laser")]
position = {v(t['p'])}
aim_deg = {t['aim']}
reach = {t['reach']}
period_frames = {t['period']}
phase_seconds = {t['phase']}
''' for i, t in enumerate(l['turret']))
sp = (so[0] + so[2]*math.cos(so[4]), so[1] + so[2]*math.sin(so[4]))
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Laser.tscn" id="laser"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar_Ms.tscn" id="ms"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt_Solar.tscn" id="solar"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/PlasmaStorm.tscn" id="storm"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/DarkNebula.tscn" id="neb"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="mid"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage113" type="Node2D"]
script = ExtResource("1")
stage_id = "stage113"
display_name = "S113_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1440, 756)
max_speed = {l['vmax']}
solution_thrust = {ta(SOL[1])}
launch_frame = {SOL[0]}
star_solution_thrust = {ta(STAR[1])}
star_launch_frame = {STAR[0]}
item_solution_thrust = {ta(ITEM[1])}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"Laser2": "ability_off"
}}
{lasers}
[node name="PlanetM" parent="." instance=ExtResource("mid")]
size_class = {pm['cls']}
position = {v(pm['p'])}

[node name="GravityViz" type="Node2D" parent="PlanetM"]
script = ExtResource("4")

[node name="StormOrbit" type="Node2D" parent="PlanetM"]
z_index = -1
script = ExtResource("4")
radius = {so[2]}
dash_len = 4.0
gap_len = 9.0
width = 1.5

[node name="Storm" parent="." instance=ExtResource("storm")]
position = {v(sp)}
orbit_target = NodePath("../PlanetM")
use_orbit = true
orbit_radius = {so[2]}
orbit_speed = {so[3]}
phase_rad = {so[4]}
radius = 40.0

[node name="SolarWind" parent="." instance=ExtResource("solar")]
position = {v(wd['p'])}
rotation = {round(math.radians(wd['ang']), 6)}
size = {v(wd['size'])}

[node name="PulsarMs" parent="." instance=ExtResource("ms")]
position = {v(pu['p'])}
on_seconds = {pu['on']}
off_seconds = {pu['off']}
phase_seconds = {pu['phase']}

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

[node name="DarkNebula" parent="." instance=ExtResource("neb")]
position = {v(nb['p'])}
radius = {nb['r']}
travel = {v(nb['travel'])}
drift_phase = {nb['phase']}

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
os.makedirs('../../scenes/stages/stage113', exist_ok=True); open('../../scenes/stages/stage113/Stage113.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok', SOL, STAR, ITEM)
