# T156d: t156d_m6.json(= m5에서 본 맵 2 박자·포대·행성·Goal을 다시 맞춤, 2026-12-31) ← t156d_m5.json(= m4에서 본 맵 1 블랙홀·링 자리만 바꿈, 2026-12-31) ← t156d_m4.json(본 맵 = 둘째 바퀴 p_r2[0] + 넷째 바퀴 펄서 없는 본 맵 1 블랙홀·링) + t156d_room.json[0](방) + t156d_wr.json(● 허리케인 4번 · ◆ 거대 요정 3번)
# → scenes/stages/stage144/Stage144.tscn (강화 테서랙트, 틀 = t152i_scene·t156b_scene). 답 ▲ = 캐링턴 + 밀리초 펄서(둘 다 본 맵 2에만, INBOX 12-26 00:00 ② (B) 변형).
# python t156d_scene.py [write] [chk]
import json, math, os, sys, copy, numpy as np, t156d_mv, t156d_g as g
o, l, S_ = json.load(open('t156d_m6.json'))[0]; R = json.load(open('t156d_room.json'))[0]; cf = R['cfg']; wr = json.load(open('t156d_wr.json')); HU = wr['0'][4][1]; SPR = wr['1'][3][1]
SOL = [174, 56, 27]; STAR = None; SP = (745.0, 591.0)      # 넷째 바퀴 _t156d_sol (L, A, N) · 다섯째 바퀴 별 = 기본 길 위(t156d_star8, INBOX 12-26 22:30 ②: 기본 해법 = 별 해법 → 별 해법 export 없음, ReplayRunner가 기본 해법의 별을 잼)
_, TL, TA, TN, CORE, _f, RN, _b = R['b']; RA = 12; TL, TA, TN, CORE = 107, 16, 30, 255  # 2026-12-31: 블랙홀을 위로 옮겨 돌지 않고 바로 듦(m5). 코어 % 240 = 15는 옛것과 같아 방 달 박자 그대로
#                   # 본 맵 1 (L, A, N) → 코어 frame → 방 밀기 코어 + 12부터 RN (t156d_join, 달 위상 S)
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): L, a, n = s; return f"PackedInt32Array({L+a}, {L+a+n})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
def rel(t): a = math.radians(t['aim']); return (math.cos(a)*t['reach'], math.sin(a)*t['reach'])
MP_, BL_, LV_, PS_ = l['planets']; DP_ = l['turret'][0]; d = DP_['dep']; PU = l['pulsar'][0]; GE = l['GE_']; RG = l['ring']
assert MP_['ab'] == 'mag' and MP_['strong'] and BL_['ab'] == 'blue' and BL_['strong'] and LV_['ab'] == 'fire' and LV_['strong'] and 'ab' not in PS_ and DP_['kind'] == 'deploy' and DP_['strong'] and d['kind'] == 'mag' and PU['strong'] and GE['strong']
assert SPR['ab'] == 'sprite' and SPR['strong'] and HU['strong']
b = nd('Magtail', 'tail', MP_['p'], size_class=MP_['cls'], spin=MP_['spin'], tail_dir_deg=MP_['tail']) + viz('Magtail')
b += nd('StrongJet', 'sjet', BL_['p'], size_class=BL_['cls'], jet_dir_deg=round(BL_['dir'] % 360, 1)) + viz('StrongJet')
b += nd('Lava', 'lava', LV_['p'], size_class=LV_['cls']) + viz('Lava') + nd('PlanetS', 'rock', PS_['p'], size_class=PS_['cls']) + viz('PlanetS')
b += nd('DeployStrong', 'deps', DP_['p'], aim_deg=round(DP_['aim'] % 360, 2), reach=DP_['reach'], period_frames=DP_['period'], phase_seconds=DP_['phase'])
b += nd('Payload', 'magz', rel(DP_), 'DeployStrong', radius=float(d['r']), steady_spin=d['spin'], tail_dir_deg=d['tail'])
b += nd('Ring', 'ring', RG['p'], radii=v((RG['r'], RG['r'])), shift='Vector2(0.0, -40.0)', turn_deg=30.0)
b += nd('OrangeHole', 'hole', l['O_']) + nd('OrangeHurricane', 'hurr', HU['p'], radius=float(HU['r']), spin=HU['spin'])
b += nd('OrangeCarrington', 'car', GE['p'], radius=GE['r'], flip_seconds=GE['flip'], phase_seconds=GE['phase'])
b += nd('OrangePulsarMs', 'ms', PU['p'], on_seconds=PU['on'], off_seconds=PU['off'], phase_seconds=PU['phase'])
b += nd('OrangeSprite', 'gsp', SPR['p'], size_class=SPR['cls'], fan_dir_deg=round(SPR['fan'] % 360, 1)) + viz('OrangeSprite')
b += f'[node name="Room" type="Node2D" parent="."]\nposition = Vector2(4000, 0)\nscript = ExtResource("room")\nstrong = true\nentry_pos = {v(cf["entry"])}\nentry_vel = {v(cf["vel"])}\n\n' + nd('RoomPlanet', 'rock', cf['pc'], 'Room', size_class=cf['pcls']) + viz('Room/RoomPlanet')
for i, m in enumerate(cf['moons']):
    b += f'[node name="MoonOrbit{i+1}" type="Node2D" parent="Room/RoomPlanet"]\nz_index = -1\nscript = ExtResource("4")\nradius = {round(m["R"], 2)}\ndash_color = Color(0.85, 0.87, 0.91, 0.22)\ndash_len = 4.0\ngap_len = 9.0\nwidth = 1.5\n\n'
    b += f'[node name="RoomMoon{i+1}" parent="Room" instance=ExtResource("moon")]\nsize_class = {m["cls"]}\norbit_target = NodePath("../RoomPlanet")\norbit_radius = {round(m["R"], 2)}\norbit_speed = {round(m["w"], 7)}\nphase_rad = {round((m["ph"] + m["w"]*R["S"]/60) % (2*math.pi), 4)}\n\n'
# 방 점 번호 = 게임 ●(0)·▲(1)·◆(2). 시뮬 방 표는 [w1, w2, ans] 순(t137h_join.pt_lay) → 답 자리 ans를 ▲(1)에
for i, (p, el, lb) in enumerate(((R['w1'], ['OrangeHurricane'], 'TESS_LBL_HURRICANE'), (R['ans'], ['OrangeCarrington', 'OrangePulsarMs'], 'TESS_LBL_CARRINGTON'), (R['w2'], ['OrangeSprite'], 'TESS_LBL_SPRITE_GIANT'))):
    ex = '' if len(el) == 1 else 'elements = Array[NodePath]([' + ', '.join(f'NodePath("../../{e}")' for e in el[1:]) + '])\n'
    b += f'[node name="P{i}" type="Node2D" parent="Room"]\nposition = {v(p)}\nscript = ExtResource("pt")\nindex = {i}\nelement = NodePath("../../{el[0]}")\n{ex}label = "{lb}"\n{'label2 = "TESS_LBL_PULSAR_MS"' + chr(10) if len(el) > 1 else ""}\n'
b += nd('Ship', '2', l['ship'], initial_velocity=v(l['v0'])) + f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pl+'Planet_Magtail.tscn', 'tail'), (PS, pl+'Planet_JetBlueStrong.tscn', 'sjet'),
       (PS, pl+'Planet_Lava.tscn', 'lava'), (PS, pl+'Planet_Rocky.tscn', 'rock'), (PS, so+'Turret_DeployStrong.tscn', 'deps'), (PS, so+'MagtailZone.tscn', 'magz'), (PS, so+'EinsteinRing.tscn', 'ring'),
       (PS, so+'BlackHole_Orange.tscn', 'hole'), (PS, so+'PlasmaHurricane.tscn', 'hurr'), (PS, so+'GeoStorm_Carrington.tscn', 'car'), (PS, so+'Pulsar_Ms.tscn', 'ms'), (PS, pl+'Planet_SpriteGiant.tscn', 'gsp'),
       (PS, so+'Obstacle_NaturalSatellite.tscn', 'moon'), ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage144" type="Node2D"]
script = ExtResource("1")
stage_id = "stage144"
display_name = "S144_NAME"
fuel_seconds = {l['fuel']}
world_bounds = Rect2(0, 0, {l['wb'][2]}, {l['wb'][3]})
max_speed = {l['vmax']}
solution_thrust = {thr(SOL)}
launch_frame = {SOL[0]}
{'' if STAR is None else f'star_solution_thrust = {thr(STAR)}' + chr(10) + f'star_launch_frame = {STAR[0]}' + chr(10)}tess_solution = {{"launch_frame": {TL}, "thrust": [{TL+TA}, {TL+TA+TN}, {CORE+RA}, {CORE+RA+RN}]}}
tess_fuel_seconds = {l['tf']}
tess_answer = 1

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
if 'chk' in sys.argv:  # 시뮬로 기본·별·방치·틀린 포인트 확인
    for nm, s_ in (('base', SOL),) + ((('star', STAR),) if STAR else ()):
        q = g.go(dict(l, star=SP), [[s_[0]], [s_[1]], [s_[2]], [0], [0]], 2, 1400); print(nm, int(q['res'][0]), int(q['fr'][0]), 'fuel used %.3f' % q['used'][0], 'star', bool(q['got'][0]))
    q = g.go(l, [[TL], [TA], [TN], [0], [0]], 1, 1400); print('tess map1', int(q['res'][0]), 'core_f', int(q['core_f'][0]) + TL, 'expected', CORE, 'fuel left f', round(float(q['fuel'][0])*60, 1))
    print('idle2', g.idle(l, 2, 1), 'idle1', g.idle(l, 1, 1))
    T = g.tk(l); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 2), np.arange(1, T + 1, 1))]; X1 = g.fl_((np.arange(0, g.PER, 2), a, n, a*0, a*0))
    l0 = copy.deepcopy(l); l0['storm'] = [HU]; l1 = copy.deepcopy(l); l1['planets'].append(SPR)
    print('wrong ● WIN', int((g.go(l0, X1, 0)['res'] == 1).sum()), '◆ WIN', int((g.go(l1, X1, 0)['res'] == 1).sum()), 'map1 goal', int((g.go(l, X1, 1)['res'] == 1).sum()))
if 'write' in sys.argv:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage144', 'Stage144.tscn')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out), 'tess', TL, TA, TN, CORE, RN)
