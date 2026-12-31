# T162d 셋째 바퀴: t162d_L3.json -> scenes/stages/stage150/Stage150.tscn (초강화 이중 테서랙트 + 붕괴 블랙홀 + 피날레).
# 틀 = t158d_scene.py(149). 세 층 같은 지도: 층 1 요소(행성 M·혜성 둘·문 A) + 층 3 요소(붕괴 웜홀 셋·조석 거성·검은 요정·붕괴 마그네타) + 피날레 요소 + 장식 둘은 모든 층.
# 방 A 포인트 = [0] ● 초가속 반사판(답) · [1] 강착류 띠 · [2] 붕괴 웜홀 / 방 B = [0] ▲ 강착류 띠(답) · [1] 초가속 반사판 · [2] 붕괴 웜홀(149처럼 거울).
# 별 = 층 3 정석 길 위(기본 해법 = 별 해법, STAR150 env로 바꿈). 아이템 해법 없음(150 = 엔딩 앞, 보상·지름길은 T162e).
# python t162d_scene.py [write] [star]
import json, os, sys, math
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't162d_L3.json')))
l1, l2, l3, FIN = J['l1'], J['l2'], J['l3'], J['fin']; L3 = l3['L3']
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def nd(n, res, pos, par='.', **kw): return f'[node name="{n}" parent="{par}" instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def viz(n): return f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
NP = lambda n: f'NodePath("../{n}")'
def refl(n, r): return nd(n, 'rh', r['p'], rotation=round(float(r['ang']), 6), length=float(r['len']))
def wind(n, w): return nd(n, 'acc', w['p'], rotation=round(math.radians(w['ang']), 6), size=v(w['size']), **({'bend_r': float(w['bend'])} if 'bend' in w else {}))
TINT = ['Color(0.36, 0.92, 0.95, 1)', 'Color(3.2, 0.5, 0.86, 1)', 'Color(2.8, 0.7, 0.3, 1)']
def worm(n, W):  # W = [입구, 출구 A, B, C]
    i = W[0]; s = nd(n, 'wc', i['p'], partner_path=NP(n + 'A'), arrival_offset=v(i.get('off', (48, 0))), partner_b_path=NP(n + 'B'), arrival_offset_b=v(i.get('off_b', (48, 0))),
                     partner_c_path=NP(n + 'C'), arrival_offset_c=v(i.get('off_c', (48, 0))), swap_phase=int(i.get('ph', 0)))
    for k, e in enumerate(W[1:]): s += nd(n + 'ABC'[k], 'wc', e['p'], portal_tint=TINT[k], exit_only='true', beat_source=NP(n), **({'beat_slot': k} if k else {}))
    return s
b = nd('CollapseHole', 'ch', l1['collapse']['p'], finale_u_seconds=FIN['FU'], grow_max=FIN['KM'], finale_rate=FIN['RATE'], whiteout_after_seconds=8.0, surge_after_seconds=10.0,
       layer_age_seconds=f"PackedFloat32Array(0, {l2['age2']}, {l3['A3']})")
b += nd('PlanetM', 'rock', l1['planets'][0]['p'], size_class=l1['planets'][0]['cls']) + viz('PlanetM')
for k, c in enumerate(l1['comet']):
    assert c['hyper']; b += nd(f'Comet{k + 1}', 'cc', c['p'], drift_period=float(c['period']), drift_phase=float(c['phase']), spin=float(c['spin']), hole_path=NP('CollapseHole'))
SU = L3['sun'][0]; b += nd('TidalGiant', 'tg', SU['p'], phase_seconds=SU['phase'])
SPR = next(p for p in L3['planets'] if p.get('ab') == 'sprite'); MAG = next(p for p in L3['planets'] if p.get('ab') == 'magnetar'); JET = next(p for p in L3['planets'] if p.get('ab') == 'giant')
b += nd('BlackSprite', 'spr', SPR['p'], size_class=SPR['cls'], spin=int(SPR['spin']), fan_dir_deg=float(SPR['fan'])) + viz('BlackSprite')
b += nd('CollapseMagnetar', 'mgc', MAG['p'], size_class=MAG['cls'], spin=int(MAG['spin']), sgr_phase=float(MAG['phase'])) + viz('CollapseMagnetar')
b += worm('CollapseWorm', L3['worm'])
b += nd('DecoHurricane', 'hu', L3['storm'][0]['p'], radius=float(L3['storm'][0]['r']))
b += nd('DecoJet', 'jet', JET['p'], size_class=JET['cls'], jet_dir_deg=float(JET['dir']), jet_phase=float(JET.get('phase', 0))) + viz('DecoJet')
b += nd('OrangeHole', 'hole', l1['HA']) + nd('OrangeHoleB', 'hole', l2['HB'], room_id=1)
EA, EB = J['elemsA'], J['elemsB']
b += refl('OrangeBoost', EA[0]['refl'][0]) + wind('OrangeAccA', EA[1]['wind'][0]) + worm('OrangeWormA', EA[2]['worm'])
b += wind('OrangeAcc', EB[0]['wind'][0]) + refl('OrangeBoostB', EB[1]['refl'][0]) + worm('OrangeWormB', EB[2]['worm'])
fp = []
for k, (t, e) in enumerate(FIN['els']):
    kk = e.get('_k', t); nm = f'Fin{k + 1}'; fp.append(nm); b += refl(nm, e) if kk == 'R' else wind(nm, e)
E = FIN['E']; b += nd('FinaleZone', 'fz', E[0], radius=30.0, ride='true', ride_max_speed=float(FIN['VF']), finale_path='Array[NodePath]([' + ', '.join(NP(n) for n in fp) + '])')
def room(name, rid, R, pc, pts, els):
    o_ = R['p']; s = f'[node name="{name}" type="Node2D" parent="."]\nposition = {v(o_)}\nscript = ExtResource("room")\nhyper = true\n' + (f'pull_seconds = {float(l2["pull2"])}\n' if rid else '') + f'entry_pos = {v(R["entry"])}\nentry_vel = {v(R["vel"])}\n' + (f'room_id = {rid}\n' if rid else '') + '\n'
    s += nd('RoomPlanet', 'rock', (pc['p'][0] - o_[0], pc['p'][1] - o_[1]), name, size_class=pc['cls']) + viz(f'{name}/RoomPlanet')
    for i, (p, (el, lb)) in enumerate(zip(pts, els)):
        s += f'[node name="P{i}" type="Node2D" parent="{name}"]\nposition = {v((p[0] - o_[0], p[1] - o_[1]))}\nscript = ExtResource("pt")\nindex = {i}\nelement = NodePath("../../{el}")\nlabel = "{lb}"\n\n'
    return s
b += room('Room', 0, J['roomA'], J['roomA_planet'], J['pointsA'], [('OrangeBoost', 'TESS_LBL_REFLECTOR_HYPER'), ('OrangeAccA', 'TESS_LBL_ACCRETION'), ('OrangeWormA', 'TESS_LBL_WORMHOLE_COLLAPSE')])
b += room('RoomB', 1, J['roomB'], J['roomB_planet'], J['pointsB'], [('OrangeAcc', 'TESS_LBL_ACCRETION'), ('OrangeBoostB', 'TESS_LBL_REFLECTOR_HYPER'), ('OrangeWormB', 'TESS_LBL_WORMHOLE_COLLAPSE')])
SP = tuple(json.loads(os.environ['STAR150'])) if os.environ.get('STAR150') else tuple(J.get('star150', (1300.0, 600.0)))
b += nd('Ship', '2', l1['ship'], initial_velocity=v(l1['v0'])) + f'''[node name="Goal" type="Area2D" parent="."]
position = {v(FIN['_g']['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; pl = 'res://scenes/objects/planets/'; PSn = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PSn, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PSn, pl+'Planet_Collapse.tscn', 'rock'),
       (PSn, so+'CollapseHole.tscn', 'ch'), (PSn, so+'Obstacle_CometCollapse.tscn', 'cc'), (PSn, so+'TidalGiant.tscn', 'tg'), (PSn, pl+'Planet_SpriteBlack.tscn', 'spr'),
       (PSn, pl+'Planet_MagnetarCollapse.tscn', 'mgc'), (PSn, so+'WormholeEndpoint_Collapse.tscn', 'wc'), (PSn, so+'PlasmaHurricane_Collapse.tscn', 'hu'), (PSn, pl+'Planet_JetCollapse.tscn', 'jet'),
       (PSn, so+'Reflector_Hyper.tscn', 'rh'), (PSn, so+'WindBelt_Accretion.tscn', 'acc'), (PSn, so+'BlackHole_Orange.tscn', 'hole'), (PSn, so+'FinaleZone.tscn', 'fz'),
       ('Script', so+'TesseractRoom.gd', 'room'), ('Script', so+'TesseractPoint.gd', 'pt'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PSn, so+'StarPickup.tscn', 'star'), (PSn, 'res://scenes/ui/HUD.tscn', 'hud')]
def tsol(s, rc, cf):  # 본 맵 밀기 + 방 밀기(방 들어간 프레임 cf + 방 답 가운데 A·N) — t158d_scene과 같은 절대 프레임
    L, a, n = s
    if n == 0: return '{"launch_frame": %d, "thrust": [%d, %d]}' % (L, cf+rc[0], cf+rc[0]+rc[1])
    return '{"launch_frame": %d, "thrust": [%d, %d, %d, %d]}' % (L, L+a, L+a+n, cf+rc[0], cf+rc[0]+rc[1])
s1, s2, s3 = J['sol1'], J['sol2'], J['sol3']
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage150" type="Node2D"]
script = ExtResource("1")
stage_id = "stage150"
display_name = "S150_NAME"
fuel_seconds = {l3['fu3']}
world_bounds = Rect2(0, 0, {l1['wb'][2]}, {l1['wb'][3]})
max_speed = {l1['vmax']}
collapse_theme = true
solution_thrust = PackedInt32Array({s3[0] + s3[1]}, {s3[0] + s3[1] + s3[2]})
launch_frame = {s3[0]}
tess_solution = {tsol((s1[0], 0, 0), s1[1:3], J['core_f'])}
tess_fuel_seconds = {J['fuel1']}
tess_answer = 0
tess_solution_b = {tsol(tuple(s2[:3]), s2[3:5], J['core_f2'])}
tess_answer_b = 0
tess_fuel_seconds_b = {J['fuel2']}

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
if 'write' in sys.argv:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scenes', 'stages', 'stage150', 'Stage150.tscn')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8', newline='\n').write(s); print('wrote', os.path.normpath(out))
else: print(s[:3000])
