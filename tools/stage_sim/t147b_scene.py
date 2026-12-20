# T147b: t147b_final.json → scenes/stages/stage122/Stage122.tscn
import json, os
l = json.load(open('t147b_final.json'))
def ab(L, c): A = L + c[0]; B = A + c[1]; A2 = B + c[2]; return (L, [A, B, A2, A2 + c[3]])
SOL = ab(228, [4, 21, 7, 20]); STAR = ab(226, [4, 22, 4, 9]); ITEM = ab(212, [8, 24, 48, 15])  # 아이템 = 초거대 제트 능력 무효
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
gj, sj, pl = l['planets']; gun = l['turret'][0]; ms = l['pulsar'][0]; car = l['geo'][0]
assert gj['ab'] == 'giant' and not gj.get('strong') and sj.get('strong') and pl['cls'] == 2 and gun['target'] == 2 and gun['up']
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
comets = ''.join(f'''[node name="Comet{i + 1}" parent="." instance=ExtResource("cm")]
position = {v(cm['p'])}
drift_velocity = {v(cm['v'])}
drift_period = {cm['period']}
drift_phase = {cm['phase']}

''' for i, cm in enumerate(l['comet']))
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetGiant.tscn" id="giant"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetSuper.tscn" id="super"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Gas.tscn" id="gas"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Gun.tscn" id="gun"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar_Ms.tscn" id="ms"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/GeoStorm_Carrington.tscn" id="car"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_Comet.tscn" id="cm"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage122" type="Node2D"]
script = ExtResource("1")
stage_id = "stage122"
display_name = "S122_NAME"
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
"SuperJet": "ability_off"
}}

[node name="GiantJet" parent="." instance=ExtResource("giant")]
size_class = {gj['cls']}
jet_dir_deg = {gj['dir']}
jet_phase = {gj['phase']}
position = {v(gj['p'])}
{gv('GiantJet')}
[node name="SuperJet" parent="." instance=ExtResource("super")]
size_class = {sj['cls']}
jet_dir_deg = {sj['dir']}
jet_phase = {sj['phase']}
position = {v(sj['p'])}
{gv('SuperJet')}
[node name="PlanetL" parent="." instance=ExtResource("gas")]
size_class = {pl['cls']}
position = {v(pl['p'])}
{gv('PlanetL')}
[node name="TurretGun" parent="." instance=ExtResource("gun")]
position = {v(gun['p'])}
aim_deg = {gun['aim']}
reach = {gun['reach']}
period_frames = {gun['period']}
phase_seconds = {gun['phase']}
target = NodePath("../PlanetL")

[node name="PulsarMs" parent="." instance=ExtResource("ms")]
position = {v(ms['p'])}
on_seconds = {ms['on']}
off_seconds = {ms['off']}
phase_seconds = {ms['phase']}

[node name="CarringtonStorm" parent="." instance=ExtResource("car")]
position = {v(car['p'])}
radius = {car['r']}
flip_seconds = {car['flip']}
phase_seconds = {car['phase']}

{comets}[node name="Ship" parent="." instance=ExtResource("2")]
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
os.makedirs('../../scenes/stages/stage122', exist_ok=True); open('../../scenes/stages/stage122/Stage122.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
