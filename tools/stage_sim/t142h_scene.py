# T142h: t142h_lay → scenes/stages/stage118/Stage118.tscn (테서랙트, 틀 = t142d_scene.py)
import math, os, t142h_lay as Y
def v(p): return f"Vector2({round(p[0], 2)}, {round(p[1], 2)})"
def gv(n): return f'\n[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n'
c = int(Y.TESS_CORE); TL = Y.TESS_L; a1 = TL + Y.TESS_A; b1 = a1 + Y.TESS_N; rs = c + Y.ROOM_A
h = Y.HURR['p']
las = ''.join(f'''
[node name="Storm{k + 1}" parent="." instance=ExtResource("storm")]
position = {v((h[0] + Y.STORM['R']*math.cos(Y.STORM['ph'] + 2*math.pi*k/Y.STORM['n']), h[1] + Y.STORM['R']*math.sin(Y.STORM['ph'] + 2*math.pi*k/Y.STORM['n'])))}
orbit_target = NodePath("../Hurricane")
use_orbit = true
orbit_radius = {round(Y.STORM['R'], 3)}
orbit_speed = {round(Y.STORM['w'], 7)}
phase_rad = {round((Y.STORM['ph'] + 2*math.pi*k/Y.STORM['n']) % (2*math.pi), 5)}
radius = 40.0
''' for k in range(Y.STORM['n']))
orb = ''.join(f'''
[node name="MoonOrbit{i + 1}" type="Node2D" parent="Room/RoomPlanet"]
z_index = -1
script = ExtResource("4")
radius = {m['R']}
dash_color = Color(0.85, 0.87, 0.91, 0.22)
dash_len = 4.0
gap_len = 9.0
width = 1.5
''' for i, m in enumerate(Y.ROOM['moons']))
moons = ''.join(f'''
[node name="RoomMoon{i + 1}" parent="Room" instance=ExtResource("moon")]
size_class = {m['cls']}
orbit_target = NodePath("../RoomPlanet")
orbit_radius = {m['R']}
orbit_speed = {round(m['w'], 7)}
phase_rad = {round(m['ph'] % (2*math.pi), 4)}
''' for i, m in enumerate(Y.ROOM['moons']))
P = Y.PTS_L
s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://scenes/stages/StageBase.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/objects/ship/Ship_Player.tscn" id="2"]
[ext_resource type="Script" path="res://scenes/stages/stage1/GravityViz.gd" id="4"]
[ext_resource type="Texture2D" path="res://assets/svg/ui/goal.svg" id="5"]
[ext_resource type="Material" path="res://materials/starfield_bg.tres" id="6"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/StarPickup.tscn" id="star"]
[ext_resource type="PackedScene" path="res://scenes/ui/HUD.tscn" id="hud"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/BlackHole_Orange.tscn" id="hole"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/PlasmaStorm.tscn" id="storm"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/PlasmaHurricane.tscn" id="hurr"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_FrbRep.tscn" id="frbrep"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector_Boost.tscn" id="boost"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Reflector.tscn" id="refl"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/WindBelt.tscn" id="wind"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Magnet.tscn" id="magnet"]
[ext_resource type="PackedScene" path="res://scenes/objects/space_objects/Obstacle_NaturalSatellite.tscn" id="moon"]
[ext_resource type="PackedScene" path="res://scenes/objects/planets/Planet_Rocky.tscn" id="rocky"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/TesseractRoom.gd" id="room"]
[ext_resource type="Script" path="res://scenes/objects/space_objects/TesseractPoint.gd" id="pt"]

[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage118" type="Node2D"]
script = ExtResource("1")
stage_id = "stage118"
display_name = "S118_NAME"
fuel_seconds = {Y.FUEL}
world_bounds = Rect2(0, 0, 1600, 756)
max_speed = {Y.VMAX}
solution_thrust = PackedInt32Array({Y.SOL[0]}, {Y.SOL[1]})
launch_frame = {Y.LAUNCH}
star_solution_thrust = PackedInt32Array({Y.STAR_SOL[0]}, {Y.STAR_SOL[1]})
star_launch_frame = {Y.STAR_LAUNCH}
tess_solution = {{"launch_frame": {TL}, "thrust": [{a1}, {b1}, {rs}, {rs + Y.ROOM_N}]}}
tess_fuel_seconds = {Y.TESS_FUEL}
tess_answer = {Y.ANSWER}

[node name="Hurricane" parent="." instance=ExtResource("hurr")]
position = {v(h)}
spin = {Y.HURR['spin']}

[node name="StormOrbit" type="Node2D" parent="Hurricane"]
z_index = -1
script = ExtResource("4")
radius = {round(Y.STORM['R'], 3)}
dash_len = 4.0
gap_len = 9.0
width = 1.5
{las}
[node name="FrbRep" parent="." instance=ExtResource("frbrep")]
size_class = {Y.FRB['cls']}
position = {v(Y.FRB['p'])}
burst_phase = {round(Y.FRB['phase'], 4)}
{gv('FrbRep')}
[node name="ReflectorBoost" parent="." instance=ExtResource("boost")]
position = {v(Y.REFL['p'])}
rotation = {round(Y.REFL['ang'], 6)}
length = {round(Y.REFL['len'], 2)}

[node name="OrangeHole" parent="." instance=ExtResource("hole")]
position = {v(Y.OH)}

[node name="OrangeMagnet" parent="." instance=ExtResource("magnet")]
size_class = {Y.MAGP['cls']}
position = {v(Y.MAGP['p'])}
spin = {Y.MAGP['spin']}
{gv('OrangeMagnet')}
[node name="OrangeWind" parent="." instance=ExtResource("wind")]
position = {v(Y.WBELT['p'])}
rotation = {round(math.radians(Y.WBELT['ang']), 6)}
size = {v(Y.WBELT['size'])}

[node name="OrangeRefl" parent="." instance=ExtResource("refl")]
position = {v(Y.OREF['p'])}
rotation = {Y.OREF['ang']}
length = {Y.OREF['len']}

[node name="Room" type="Node2D" parent="."]
position = {v(Y.ROOM_P)}
script = ExtResource("room")
entry_pos = {v(Y.ROOM['entry'])}
entry_vel = {v(Y.ROOM['vel'])}

[node name="RoomPlanet" parent="Room" instance=ExtResource("rocky")]
size_class = {Y.ROOM['pcls']}
position = {v(Y.ROOM['pc'])}

[node name="GravityViz" type="Node2D" parent="Room/RoomPlanet"]
script = ExtResource("4")
{orb}{moons}
[node name="P0" type="Node2D" parent="Room"]
position = {v(P[0])}
script = ExtResource("pt")
index = 0
element = NodePath("../../OrangeMagnet")
label = "TESS_LBL_MAGNET"

[node name="P1" type="Node2D" parent="Room"]
position = {v(P[1])}
script = ExtResource("pt")
index = 1
element = NodePath("../../OrangeRefl")
label = "TESS_LBL_REFLECTOR"

[node name="P2" type="Node2D" parent="Room"]
position = {v(P[2])}
script = ExtResource("pt")
index = 2
element = NodePath("../../OrangeWind")
label = "TESS_LBL_WIND"

[node name="Ship" parent="." instance=ExtResource("2")]
position = {v(Y.SHIP)}
initial_velocity = {v(Y.V0)}

[node name="Goal" type="Area2D" parent="."]
position = {v(Y.G)}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

[node name="StarPickup" parent="." instance=ExtResource("star")]
position = {v(Y.STAR)}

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
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage118', 'Stage118.tscn')
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out))
