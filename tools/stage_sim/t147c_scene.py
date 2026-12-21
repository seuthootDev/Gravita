# T147c: t147c_final.json → scenes/stages/stage123/Stage123.tscn
import json, os, math
l = json.load(open('t147c_final.json'))
def ab(L, c): A = L + c[0]; B = A + c[1]; A2 = B + c[2]; return (L, [A, B, A2, A2 + c[3]])
SOL = ab(199, [100, 13, 118, 12]); STAR = ab(207, [93, 6, 45, 7]); ITEM = ab(12, [118, 6, 24, 6])  # 아이템 = 설치탄 능력 무효
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
ps, st, tg = l['planets']; tu = l['turret'][0]; wd = l['wind'][0]; sm = l['smbh'][0]; rf = l['refl'][0]
assert ps['cls'] == 0 and not ps.get('ab') and st.get('strong') and st['ab'] == 'tgf' and tg['ab'] == 'tgf' and not tg.get('strong')
assert tu['kind'] == 'deploy' and tu['dep']['kind'] == 'storm' and wd.get('strong')
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def thr(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
pay = (math.cos(math.radians(tu['aim']))*tu['reach'], math.sin(math.radians(tu['aim']))*tu['reach'])
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rock"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_TgfStrong.tscn" id="stgf"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetTgf.tscn" id="tgf"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Deploy.tscn" id="tu"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/PlasmaStorm.tscn" id="pay"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt_Solar.tscn" id="solar"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole_Sm.tscn" id="smbh"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector.tscn" id="refl"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage123" type="Node2D"]
script = ExtResource("1")
stage_id = "stage123"
display_name = "S123_NAME"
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
"TurretDeploy": "ability_off"
}}

[node name="PlanetS" parent="." instance=ExtResource("rock")]
size_class = {ps['cls']}
position = {v(ps['p'])}
{gv('PlanetS')}
[node name="StrongTgf" parent="." instance=ExtResource("stgf")]
size_class = {st['cls']}
jet_phase = {st['phase']}
position = {v(st['p'])}
{gv('StrongTgf')}
[node name="Tgf" parent="." instance=ExtResource("tgf")]
size_class = {tg['cls']}
jet_phase = {tg['phase']}
position = {v(tg['p'])}
{gv('Tgf')}
[node name="TurretDeploy" parent="." instance=ExtResource("tu")]
position = {v(tu['p'])}
aim_deg = {tu['aim']}
reach = {tu['reach']}
period_frames = {tu['period']}
phase_seconds = {tu['phase']}

[node name="Payload" parent="TurretDeploy" instance=ExtResource("pay")]
position = {v(pay)}
radius = {tu['dep']['r']}

[node name="SolarWind" parent="." instance=ExtResource("solar")]
position = {v(wd['p'])}
rotation = {round(math.radians(wd['ang']), 6)}
size = Vector2({wd['size'][0]}, {wd['size'][1]})

[node name="BlackHoleSm" parent="." instance=ExtResource("smbh")]
position = {v(sm['p'])}
disk_phase_deg = {sm['phase']}

[node name="Reflector" parent="." instance=ExtResource("refl")]
position = {v(rf['p'])}
rotation = {rf['ang']}
length = {rf['len']}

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
os.makedirs('../../scenes/stages/stage123', exist_ok=True); open('../../scenes/stages/stage123/Stage123.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok')
