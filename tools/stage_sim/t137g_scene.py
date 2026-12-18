# T137g: t137g_final.json → scenes/stages/stage107/Stage107.tscn
import json, os, math
l = json.load(open('t137g_final.json'))
SOL = (229, 145, 2); STAR = (228, 102, 16)  # (L, A, N) → 밀기 [L+A, L+A+N). 지름길 없음(문서)
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
tgf, lava = l['planets']; dep = l['turret'][0]; wd = l['wind'][0]; bh = l['bh'][0]; cl = l['clouds'][0]
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return f"PackedInt32Array({t[0] + t[1]}, {t[0] + t[1] + t[2]})"
pa = math.radians(dep['aim']); pay = (math.cos(pa)*dep['reach'], math.sin(pa)*dep['reach'])
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetTgf.tscn" id="tgf"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Lava.tscn" id="lava"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole.tscn" id="bh"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/GasCloud.tscn" id="cl"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Deploy.tscn" id="tu"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt.tscn" id="pay"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt_Solar.tscn" id="solar"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage107" type="Node2D"]
script = ExtResource("1")
stage_id = "stage107"
display_name = "S107_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, 1600, 756)
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}

[node name="Cloud" parent="." instance=ExtResource("cl")]
position = {v(cl['p'])}
radius = {float(cl['r'])}

[node name="BlackHole" parent="." instance=ExtResource("bh")]
position = {v(bh)}

[node name="Tgf" parent="." instance=ExtResource("tgf")]
size_class = {tgf['cls']}
jet_phase = {tgf['phase']}
position = {v(tgf['p'])}
{gv('Tgf')}
[node name="LavaPlanet" parent="." instance=ExtResource("lava")]
size_class = {lava['cls']}
position = {v(lava['p'])}
{gv('LavaPlanet')}
[node name="TurretDeploy" parent="." instance=ExtResource("tu")]
position = {v(dep['p'])}
aim_deg = {dep['aim']}
reach = {dep['reach']}
period_frames = {dep['period']}
phase_seconds = {dep['phase']}

[node name="Payload" parent="TurretDeploy" instance=ExtResource("pay")]
position = {v(pay)}
rotation = {round(math.radians(dep['dep']['ang']), 6)}
size = Vector2({dep['dep']['size'][0]}, {dep['dep']['size'][1]})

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
os.makedirs('../../scenes/stages/stage107', exist_ok=True); open('../../scenes/stages/stage107/Stage107.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
