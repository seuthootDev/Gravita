# T142f: t142f_final.json → scenes/stages/stage116/Stage116.tscn
import json, os
l = json.load(open('t142f_final.json'))
SOL = (68, [265, 277]); STAR = (5, [264, 280]); ITEM = (31, [246, 259])  # 아이템 = TurretShell 능력 무효(t142f_sol.py)
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def ta(t): return "PackedInt32Array(" + ", ".join(str(x) for x in t) + ")"
rep, ln2, pm, frb = l['planets']; tu = l['turret'][0]
assert rep.get('strong') and ln2.get('ab') == 'ice' and pm['cls'] == 1 and frb.get('ab') == 'frb' and not frb.get('strong')
rail = ", ".join(f"{p[0]}, {p[1]}" for p in l['rail'][0]['pts'])
def planet(name, res, p, extra=''):
    return f'''
[node name="{name}" parent="." instance=ExtResource("{res}")]
size_class = {p['cls']}
{extra}position = {v(p['p'])}

[node name="GravityViz" type="Node2D" parent="{name}"]
script = ExtResource("4")
'''
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Turret_Shell.tscn" id="shell"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/MilkyWay.tscn" id="mw"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_FrbRep.tscn" id="frbrep"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Frb.tscn" id="frb"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Ln2.tscn" id="ln2"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="mid"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage116" type="Node2D"]
script = ExtResource("1")
stage_id = "stage116"
display_name = "S116_NAME"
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
"TurretShell": "ability_off"
}}
{planet("FrbRep", "frbrep", rep, f"burst_phase = {rep.get('phase', 0.0)}\n")}{planet("Ln2Planet", "ln2", ln2)}{planet("PlanetM", "mid", pm)}{planet("Frb", "frb", frb, f"burst_phase = {frb['phase']}\n")}
[node name="Rail" parent="." instance=ExtResource("mw")]
points = PackedVector2Array({rail})

[node name="TurretShell" parent="." instance=ExtResource("shell")]
position = {v(tu['p'])}
aim_deg = {tu['aim']}
reach = {tu['reach']}
period_frames = {tu['period']}
phase_seconds = {tu['phase']}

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
os.makedirs('../../scenes/stages/stage116', exist_ok=True); open('../../scenes/stages/stage116/Stage116.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('ok', SOL, STAR, ITEM)
