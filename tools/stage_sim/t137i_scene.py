# T137i: t137i_final.json → scenes/stages/stage109/Stage109.tscn
import json, os, math
l = json.load(open('t137i_final.json'))
SOL = (212, 96, 20); STAR = (215, 79, 15)  # (L, A, N) → 밀기 [L+A, L+A+N). 지름길 없음(문서)
LENS = dict(p=(762, 232), rot=1.05, radii=(78, 52), shift=(-26, 14))  # 보기만(물리 없음): 거성 → 액체질소 사이 길 위
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
spr, ln2, pl, mgr = l['planets']; sun = l['sun'][0]
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return f"PackedInt32Array({t[0] + t[1]}, {t[0] + t[1] + t[2]})"
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlueGiant.tscn" id="giant"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Sprite.tscn" id="sprite"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Ln2.tscn" id="ln2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Gas.tscn" id="gas"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Magnetar.tscn" id="mgr"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/GravLens.tscn" id="lens"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage109" type="Node2D"]
script = ExtResource("1")
stage_id = "stage109"
display_name = "S109_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1600, 756)
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}

[node name="BlueGiant" parent="." instance=ExtResource("giant")]
position = {v(sun['p'])}
flare_period_seconds = {sun['period']}
flare_on_seconds = {sun['on']}
phase_seconds = {sun['phase']}

[node name="SpritePlanet" parent="." instance=ExtResource("sprite")]
size_class = {spr['cls']}
fan_dir_deg = {spr['fan']}
position = {v(spr['p'])}
{gv('SpritePlanet')}
[node name="Ln2Planet" parent="." instance=ExtResource("ln2")]
size_class = {ln2['cls']}
position = {v(ln2['p'])}
{gv('Ln2Planet')}
[node name="PlanetL" parent="." instance=ExtResource("gas")]
size_class = {pl['cls']}
position = {v(pl['p'])}
{gv('PlanetL')}
[node name="Magnetar" parent="." instance=ExtResource("mgr")]
size_class = {mgr['cls']}
position = {v(mgr['p'])}
spin = {mgr['spin']}
sgr_phase = {mgr['phase']}
{gv('Magnetar')}
[node name="Lens" parent="." instance=ExtResource("lens")]
position = {v(LENS['p'])}
rotation = {LENS['rot']}
radii = {v(LENS['radii'])}
shift = {v(LENS['shift'])}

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
os.makedirs('../../scenes/stages/stage109', exist_ok=True); open('../../scenes/stages/stage109/Stage109.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
