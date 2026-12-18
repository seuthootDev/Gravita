# T142a: t142a_final.json → scenes/stages/stage111/Stage111.tscn
import json, os
l = json.load(open('t142a_final.json'))
SOL = (152, [160, 188, 364, 385]); STAR = (152, [152, 182, 320, 326]); ITEM = (90, [98, 126, 302, 323])  # 아이템 = 혜성 능력 무효
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
jet, lava, pm = l['planets']; cm = l['comet'][0]; ast = l['ast'][0]; ch = l['charger'][0]
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_Comet.tscn" id="cm"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_Asteroid.tscn" id="ast"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetBlue.tscn" id="jet"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Lava.tscn" id="lava"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/ChargeStation.tscn" id="ch"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rocky"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage111" type="Node2D"]
script = ExtResource("1")
stage_id = "stage111"
display_name = "S111_NAME"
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
"Comet": "ability_off"
}}

[node name="Comet" parent="." instance=ExtResource("cm")]
position = {v(cm['p'])}
drift_velocity = {v(cm['v'])}
drift_period = {cm['period']}
drift_phase = {cm['phase']}

[node name="Asteroid" parent="." instance=ExtResource("ast")]
position = {v(ast['p'])}
drift_velocity = {v(ast['v'])}
drift_period = {ast['period']}
drift_phase = {ast['phase']}

[node name="BlueJet" parent="." instance=ExtResource("jet")]
size_class = {jet['cls']}
jet_dir_deg = {jet['dir']}
position = {v(jet['p'])}
{gv('BlueJet')}
[node name="LavaPlanet" parent="." instance=ExtResource("lava")]
size_class = {lava['cls']}
position = {v(lava['p'])}
{gv('LavaPlanet')}
[node name="ChargeStation" parent="." instance=ExtResource("ch")]
position = {v(ch)}

[node name="PlanetM" parent="." instance=ExtResource("rocky")]
size_class = {pm['cls']}
position = {v(pm['p'])}
{gv('PlanetM')}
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
os.makedirs('../../scenes/stages/stage111', exist_ok=True); open('../../scenes/stages/stage111/Stage111.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
