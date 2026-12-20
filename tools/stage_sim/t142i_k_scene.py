# T142i: t142i_k_lay.py → scenes/stages/stage119/Stage119.tscn
#  출발(상한 680) → 초대질량 원반 틈(L) → 밀기 1(a1·N1) → 캐링턴 가장자리 현 → 허리케인 고리 꺾임 → 블루 제트 → 밀기 2 → 암흑 성운 속 Goal
import os, t142i_k_lay as LY
l = LY.base()
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(s):
    L, a, n, A2, n2 = s; A = L + a
    return f"PackedInt32Array({A2}, {A2 + n2})" if n == 0 else f"PackedInt32Array({A}, {A + n}, {A2}, {A2 + n2})"
SOL = LY.REF; STAR_P = (1760.7, 263.1); STAR = (87, 98, 20, 219, 12); ITEM = (87, 80, 26, 273, 12)  # 별 = 짧은 밀기 1(고리가 더 꺾음) + 밀기 2 · 아이템 = 블루 제트 능력 무효
jet = l['planets'][0]; car = l['geo'][0]; sm = l['smbh'][0]; hu = l['storm'][0]; nb = l['clouds'][0]
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetBlue.tscn" id="jet"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/GeoStorm_Carrington.tscn" id="car"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole_Sm.tscn" id="smbh"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/PlasmaHurricane.tscn" id="hurr"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/DarkNebula.tscn" id="neb"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage119" type="Node2D"]
script = ExtResource("1")
stage_id = "stage119"
display_name = "S119_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
star_solution_thrust = {thr(STAR)}
star_launch_frame = {STAR[0]}
item_solution_thrust = {thr(ITEM)}
item_launch_frame = {ITEM[0]}
item_solution_items = {{
"BlueJet": "ability_off"
}}

[node name="BlackHoleSm" parent="." instance=ExtResource("smbh")]
position = {v(sm['p'])}
disk_phase_deg = {sm['phase']}

[node name="CarringtonStorm" parent="." instance=ExtResource("car")]
position = {v(car['p'])}
radius = {car['r']}
flip_seconds = {car['flip']}
phase_seconds = {car['phase']}

[node name="Hurricane" parent="." instance=ExtResource("hurr")]
position = {v(hu['p'])}
spin = {hu['spin']}

[node name="BlueJet" parent="." instance=ExtResource("jet")]
size_class = {jet['cls']}
jet_dir_deg = {jet['dir']}
position = {v(jet['p'])}
{gv('BlueJet')}
[node name="DarkNebula" parent="." instance=ExtResource("neb")]
position = {v(nb['p'])}
radius = {nb['r']}
travel = {v(nb['travel'])}
drift_phase = {nb['phase']}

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
position = {v(STAR_P)}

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
os.makedirs('../../scenes/stages/stage119', exist_ok=True)
open('../../scenes/stages/stage119/Stage119.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
