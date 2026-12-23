# T152h: t152h_b7s.json[0](t152h_shift.py = b7 박자 1756f 당김, C22 출발 ≤ 300f) → scenes/stages/stage138/Stage138.tscn + 해법 다섯을 sim42(절대 L)로 확인. python t152h_scene.py
# 별 (D) INBOX 2026-12-24 00:00: 별 = 튼튼한 해법 길 위, 기본 = a1을 7f 늦춘 변형(별을 8.9px 비킴). 별 찾기 = _t152h_d12.py → _t152h_d13.py.
# 구조 캡슐 12 = _t152h_cap6.py(구조 입력 길 k 316, 표류 끝 = 마그네타 표면), 구조 입력 = 넓은 표본 중 띠가 가장 넓은 이른 L(L ≤ 360 창은 기본 무리와 같은 길·같은 frame이라 캡슐을 못 비킴).
import os, json, sim42
_, l, _ = json.load(open('t152h_b7s.json'))[0]
SOL = [200, 13, 18, 52, 40]; STAR = [200, 6, 18, 66, 40]; ITEM = [872, 107, 21, 216, 28]; RESC = [1692, 41, 23, 45, 25]; SP = (1036.0, 252.0)
CAP = dict(p=(817.3, 734.6), ang=-133.0, speed=12.0, len=547.8); RING = dict(p=(250.0, 140.0), r=140.0, shift=(0.0, -56.0)); LENS = dict(p=(1160.0, 480.0), rot=0.76, radii=(64, 44), shift=(-16, -18))
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def ab(s): L, a, n, gp, m = s; return [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def thr(s): return f"PackedInt32Array({', '.join(map(str, ab(s)))})"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
mg, pm, fl = l['planets']; t = l['turret'][0]; W = l['worm']; NP = lambda n: f'NodePath("../{n}")'
assert mg['ab'] == 'magnetar' and not mg.get('strong') and fl['ab'] == 'magnetar' and fl.get('strong') and 'ab' not in pm and t['kind'] == 'tanker'
b = nd('Magnetar', 'mgt', mg['p'], size_class=mg['cls'], spin=mg['spin'], sgr_phase=mg['phase']) + viz('Magnetar')
b += nd('PlanetM', 'rock', pm['p'], size_class=pm['cls']) + viz('PlanetM')
b += nd('FlareMagnetar', 'mgf', fl['p'], size_class=fl['cls'], spin=fl['spin'], sgr_phase=fl['phase']) + viz('FlareMagnetar')
b += nd('Tanker', 'tanker', t['p'], aim_deg=t['aim'], reach=float(t['reach']), period_frames=t['period'], phase_seconds=t['phase'])
b += nd('Unstable', '4w', W[0]['p'], partner_path=NP('UnstableExitA'), arrival_offset=v(W[0]['off']), unstable='true', partner_b_path=NP('UnstableExitB'), arrival_offset_b=v(W[0]['off_b']), swap_phase=W[0]['ph']) \
    + nd('UnstableExitA', '4w', W[1]['p'], portal_tint='Color(0.36, 0.92, 0.95, 1)', exit_only='true', beat_source=NP('Unstable')) \
    + nd('UnstableExitB', '4w', W[2]['p'], portal_tint='Color(3.2, 0.5, 0.86, 1)', exit_only='true', beat_source=NP('Unstable'), beat_slot=1)
b += nd('Ring', 'ring', RING['p'], radii=v((RING['r'], RING['r'])), shift=v(RING['shift']))
b += nd('Lens', 'lens', LENS['p'], rotation=LENS['rot'], radii=v(LENS['radii']), shift=v(LENS['shift'])) + nd('Ship', '2', l['ship'], initial_velocity=v(l['v0']))
b += f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP) + nd('Capsule', 'cap', CAP['p'], drift_deg=CAP['ang'], drift_len=CAP['len'])
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Magnetar.tscn', 'mgt'), (PS, pl+'Planet_Rocky.tscn', 'rock'),
       (PS, pl+'Planet_MagnetarFlare.tscn', 'mgf'), (PS, so+'Ally_Tanker.tscn', 'tanker'), (PS, so+'WormholeEndpoint.tscn', '4w'), (PS, so+'EinsteinRing.tscn', 'ring'), (PS, so+'GravLens.tscn', 'lens'),
       (PS, so+'Rescue_Capsule.tscn', 'cap'), ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'),
       (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t_}" path="{p}" id="{i}"]\n' for t_, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage138" type="Node2D"]
script = ExtResource("1")
stage_id = "stage138"
display_name = "S138_NAME"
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
"PlanetM": "gravity_down"
}}

''' + b + '''[node name="BG" type="CanvasLayer" parent="."]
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
os.makedirs('../../scenes/stages/stage138', exist_ok=True)
open('../../scenes/stages/stage138/Stage138.tscn', 'w', encoding='utf-8', newline='\n').write(s)
IT = json.loads(json.dumps(l)); IT['planets'][1]['item'] = 'gravity_down'
for n, S, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, IT), ('item without', ITEM, l), ('idle', [150, 0, 0, 0, 0], l), ('rescue', RESC, l)):
    a, b_, c, d = ab(S); o = sim42.run(dict(q, star=SP, rescue=[CAP]), [a], [b_], A2=[c], B2=[d], L=S[0], maxf=S[0]+1500)
    print(n, ab(S), 'res', o['res'], 'frame', o['fr'], 'left', (1-o['used']).round(2), 'star', o['got'], 'resc', o['resc'], 'caps', o['cap_n'])
