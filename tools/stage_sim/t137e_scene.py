# T137e: t137e_final.json → scenes/stages/stage105/Stage105.tscn
import json, os
l = json.load(open('t137e_final.json')); SOL = (136, 111, 22); STAR = (108, 104, 12); ITEM = (180, 110, 21)
def v(p): return f"Vector2({p[0]}, {p[1]})"
pl = l['planets']; lava, ln2, mag, fln2 = pl[0], pl[1], pl[2], pl[3]; rf = l['refl']; sun = l['sun'][0]
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def refl(name, r): return f'\n[node name="{name}" parent="." instance=ExtResource("refl")]\nposition = {v(r["p"])}\nrotation = {r["ang"]}\nlength = {r["len"]}\n'
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Sun.tscn" id="sun"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Lava.tscn" id="lava"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Ln2.tscn" id="ln2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector_Boost.tscn" id="refl"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Magnetar.tscn" id="mgr"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/FinaleZone.tscn" id="fz"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage105" type="Node2D"]
script = ExtResource("1")
stage_id = "stage105"
display_name = "S105_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1728, 756)
max_speed = 600.0
solution_thrust = PackedInt32Array({SOL[0] + SOL[1]}, {SOL[0] + SOL[1] + SOL[2]})
launch_frame = {SOL[0]}
star_solution_thrust = PackedInt32Array({STAR[0] + STAR[1]}, {STAR[0] + STAR[1] + STAR[2]})
star_launch_frame = {STAR[0]}
item_solution_thrust = PackedInt32Array({ITEM[0] + ITEM[1]}, {ITEM[0] + ITEM[1] + ITEM[2]})
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"Magnetar": "ability_off"
}}

[node name="Sun" parent="." instance=ExtResource("sun")]
position = {v(sun['p'])}
flare_period_seconds = {sun['period']}
flare_on_seconds = {sun['on']}
phase_seconds = {sun['phase']}

[node name="LavaPlanet" parent="." instance=ExtResource("lava")]
size_class = {lava['cls']}
position = {v(lava['p'])}
{gv('LavaPlanet')}
[node name="Ln2Planet" parent="." instance=ExtResource("ln2")]
size_class = {ln2['cls']}
position = {v(ln2['p'])}
{gv('Ln2Planet')}{refl('Boost', rf[0])}
[node name="Magnetar" parent="." instance=ExtResource("mgr")]
size_class = {mag['cls']}
spin = {mag['spin']}
sgr_phase = {mag['phase']}
position = {v(mag['p'])}
{gv('Magnetar')}
[node name="FinaleZone" parent="." instance=ExtResource("fz")]
position = {v(l['fin']['p'])}
radius = {l['fin']['r']}
ride = true
finale_path = Array[NodePath]([NodePath("../FinFunnel"), NodePath("../FinWallL"), NodePath("../FinWallR"), NodePath("../FinLn2")])
{refl('FinFunnel', rf[1])}{refl('FinWallL', rf[2])}{refl('FinWallR', rf[3])}
[node name="FinLn2" parent="." instance=ExtResource("ln2")]
size_class = {fln2['cls']}
position = {v(fln2['p'])}
{gv('FinLn2')}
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
os.makedirs('../../scenes/stages/stage105', exist_ok=True); open('../../scenes/stages/stage105/Stage105.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
