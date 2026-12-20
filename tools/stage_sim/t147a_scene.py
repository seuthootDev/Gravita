# T147a: t147a_final.json → scenes/stages/stage121/Stage121.tscn
import json, os
l = json.load(open('t147a_final.json'))
SOL = (52, [98, 122, 279, 297]); STAR = (52, [164, 184, 280, 316]); ITEM = (114, [160, 184, 341, 359])  # 아이템 = 빙결탄 포대 능력 무효
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
sj, pm, bj, ln = l['planets']; ch = l['charger'][0]; tu = l['turret'][0]
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
asts = ''.join(f'''[node name="Asteroid{'' if i == 0 else i + 1}" parent="." instance=ExtResource("ast")]
position = {v(a['p'])}
drift_velocity = {v(a['v'])}
drift_period = {a['period']}
drift_phase = {a['phase']}

''' for i, a in enumerate(l['ast']))
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_Asteroid.tscn" id="ast"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Freeze.tscn" id="freeze"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetBlueStrong.tscn" id="sjet"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetBlue.tscn" id="jet"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Ln2.tscn" id="ln2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/ChargeStation.tscn" id="ch"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rocky"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage121" type="Node2D"]
script = ExtResource("1")
stage_id = "stage121"
display_name = "S121_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1600, 756)
max_speed = {l['vmax']}
solution_thrust = {thr(SOL[1])}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR[1])}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM[1])}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"TurretFreeze": "ability_off"
}}

{asts}[node name="TurretFreeze" parent="." instance=ExtResource("freeze")]
position = {v(tu['p'])}
aim_deg = {tu['aim']}
reach = {tu['reach']}
period_frames = {tu['period']}
phase_seconds = {tu['phase']}

[node name="StrongJet" parent="." instance=ExtResource("sjet")]
size_class = {sj['cls']}
jet_dir_deg = {sj['dir']}
position = {v(sj['p'])}
{gv('StrongJet')}
[node name="PlanetM" parent="." instance=ExtResource("rocky")]
size_class = {pm['cls']}
position = {v(pm['p'])}
{gv('PlanetM')}
[node name="ChargeStation" parent="." instance=ExtResource("ch")]
position = {v(ch)}

[node name="BlueJet" parent="." instance=ExtResource("jet")]
size_class = {bj['cls']}
jet_dir_deg = {bj['dir']}
position = {v(bj['p'])}
{gv('BlueJet')}
[node name="Ln2Planet" parent="." instance=ExtResource("ln2")]
size_class = {ln['cls']}
position = {v(ln['p'])}
{gv('Ln2Planet')}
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
os.makedirs('../../scenes/stages/stage121', exist_ok=True); open('../../scenes/stages/stage121/Stage121.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
