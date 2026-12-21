# T147d: t147d_c.json(본 맵) + t147d_room.json(방·틀린 요소) → scenes/stages/stage124/Stage124.tscn (테서랙트, 틀 = t142d_scene.py)
import json, math, os
c = json.load(open('t147d_c.json')); R = json.load(open('t147d_room.json')); W = R['wrong']; cf = R['cfg']
FUEL = 0.8; TESS_FUEL = 1.2; ROOM_P = (4000.0, 0.0); SHIFT = 0   # 달 위상 (t147d_join)
SOL = (200, 110, 25); STAR = (1080.0, 418.0); STAR_SOL = (220, 116, 29)   # (L, A, N) — t147d_fin sol · star
TESS = (180, 8, 60); CORE = 448; ROOM_A, ROOM_N = 20, 10                 # 본 맵 1 (L, A, N) → 코어 frame → 방 밀기 (t147d_join)
NEB = dict(p=c['G'], r=62.0, travel=(-46.0, -26.0))
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
def ab(s): return s[0] + s[1], s[0] + s[1] + s[2]
def jet(name, ext, q): return f'''[node name="{name}" parent="." instance=ExtResource("{ext}")]
size_class = {q['cls']}
{f"jet_dir_deg = {round(q['dir'], 2)}" + chr(10) if 'dir' in q else ''}{f"jet_phase = {round(q['ph'], 4)}" + chr(10) if 'ph' in q else ''}position = {v(q['p'])}
{gv(name)}
'''
storms = ''.join(f'''[node name="Storm{i + 1}" parent="." instance=ExtResource("storm")]
position = {v(s['p'])}
radius = {round(s['r'], 1)}

''' for i, s in enumerate([c['st']] + c['st2']))
a, b = ab(SOL); sa, sb = ab(STAR_SOL); ta, tb = ab(TESS); rs = CORE + ROOM_A; pu = c['pu']; rf = c['rf']; ph = cf['ph'] + cf['w']*SHIFT/60
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole_Orange.tscn" id="hole"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetSuper.tscn" id="super"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_JetBlueStrong.tscn" id="sjet"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_TgfStrong.tscn" id="stgf"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Pulsar_Ms.tscn" id="ms"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/PlasmaStorm.tscn" id="storm"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/DarkNebula.tscn" id="neb"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector.tscn" id="refl"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt.tscn" id="wind"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WormholeEndpoint.tscn" id="4w"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/WormholeLink.gd" id="4l"]
[ext_resource type="Texture2D" path="res://assets/svg/space/wormhole_amber.svg" id="4a"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_NaturalSatellite.tscn" id="moon"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rocky"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/TesseractRoom.gd" id="room"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/TesseractPoint.gd" id="pt"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage124" type="Node2D"]
script = ExtResource("1")
stage_id = "stage124"
display_name = "S124_NAME"
fuel_seconds = {FUEL}
world_bounds = Rect2(0, 0, 1600, 756)
max_speed = 600.0
solution_thrust = PackedInt32Array({a}, {b})
launch_frame = {SOL[0]}
star_solution_thrust = PackedInt32Array({sa}, {sb})
star_launch_frame = {STAR_SOL[0]}
tess_solution = {{"launch_frame": {TESS[0]}, "thrust": [{ta}, {tb}, {rs}, {rs + ROOM_N}]}}
tess_fuel_seconds = {TESS_FUEL}
tess_answer = 2

{jet('SuperJet1', 'super', c['sj'])}{jet('SuperJet2', 'super', c['s2'])}{jet('StrongJet', 'sjet', c['bl'])}{jet('StrongTgf', 'stgf', c['tg'])}[node name="PulsarMs" parent="." instance=ExtResource("ms")]
position = {v(pu['p'])}
on_seconds = 1.0
off_seconds = 1.0
phase_seconds = {round(pu['ph'], 4)}

{storms}[node name="DarkNebula" parent="." instance=ExtResource("neb")]
position = {v(NEB['p'])}
radius = {NEB['r']}
travel = {v(NEB['travel'])}

[node name="OrangeHole" parent="." instance=ExtResource("hole")]
position = {v(c['oh'])}

[node name="OrangeRefl" parent="." instance=ExtResource("refl")]
position = {v(rf['p'])}
rotation = {round(rf['ang'], 6)}
length = {round(rf['len'], 2)}

[node name="OrangeWind" parent="." instance=ExtResource("wind")]
position = {v(W['wind']['p'])}
rotation = {round(math.radians(W['wind']['ang']), 6)}
size = {v(W['wind']['size'])}

[node name="OrangeWormIn" parent="." instance=ExtResource("4w")]
position = {v(W['worm'][0]['p'])}
partner_path = NodePath("../OrangeWormOut")
arrival_offset = Vector2(0, 0)

[node name="Sprite2D" parent="OrangeWormIn" index="0"]
texture = ExtResource("4a")

[node name="OrangeWormOut" parent="." instance=ExtResource("4w")]
position = {v(W['worm'][1]['p'])}
partner_path = NodePath("../OrangeWormIn")
arrival_offset = Vector2(0, 0)

[node name="Sprite2D" parent="OrangeWormOut" index="0"]
texture = ExtResource("4a")

[node name="OrangeLink" type="Node2D" parent="."]
script = ExtResource("4l")
a_path = NodePath("../OrangeWormIn")
b_path = NodePath("../OrangeWormOut")
pair_style = 1

[node name="Room" type="Node2D" parent="."]
position = {v(ROOM_P)}
script = ExtResource("room")
entry_pos = {v(cf['entry'])}
entry_vel = {v(cf['vel'])}

[node name="RoomPlanet" parent="Room" instance=ExtResource("rocky")]
size_class = {cf['pcls']}
position = {v(cf['pc'])}

[node name="GravityViz" type="Node2D" parent="Room/RoomPlanet"]
script = ExtResource("4")

[node name="MoonOrbit1" type="Node2D" parent="Room/RoomPlanet"]
z_index = -1
script = ExtResource("4")
radius = {cf['R']}
dash_color = Color(0.85, 0.87, 0.91, 0.22)
dash_len = 4.0
gap_len = 9.0
width = 1.5

[node name="RoomMoon1" parent="Room" instance=ExtResource("moon")]
size_class = {cf['mcls']}
orbit_target = NodePath("../RoomPlanet")
orbit_radius = {cf['R']}
orbit_speed = {round(cf['w'], 7)}
phase_rad = {round(ph % (2*math.pi), 4)}

[node name="P0" type="Node2D" parent="Room"]
position = {v(R['w1'])}
script = ExtResource("pt")
index = 0
element = NodePath("../../OrangeWind")
label = "TESS_LBL_WIND"

[node name="P1" type="Node2D" parent="Room"]
position = {v(R['w2'])}
script = ExtResource("pt")
index = 1
element = NodePath("../../OrangeWormIn")
elements = Array[NodePath]([NodePath("../../OrangeWormOut"), NodePath("../../OrangeLink")])
label = "TESS_LBL_WORMHOLE"

[node name="P2" type="Node2D" parent="Room"]
position = {v(R['ans'])}
script = ExtResource("pt")
index = 2
element = NodePath("../../OrangeRefl")
label = "TESS_LBL_REFLECTOR"

[node name="Ship" parent="." instance=ExtResource("2")]
position = {v(c['S'])}
initial_velocity = {v(c['v0'])}

[node name="Goal" type="Area2D" parent="."]
position = {v(c['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

[node name="StarPickup" parent="." instance=ExtResource("star")]
position = {v(STAR)}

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
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage124', 'Stage124.tscn')
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out))
