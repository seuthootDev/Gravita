# T152b: t152b_c.json → scenes/stages/stage132/Stage132.tscn + 마감 확인(해법 셋·행성 L 약화 지름길·아이템 방치). python t152b_scene.py [chk]
import os, sys, json, copy, numpy as np, sim42, t152b_g as g
_, l0, _ = json.load(open('t152b_c.json'))[0]; l = g.full(l0)
SOL = [272, 101, 22, 145, 6]; STAR = [260, 47, 19, 97, 24]; SP = (1290.0, 410.0); ITEM = json.loads(os.environ.get('ITEM', '[172, 58, 16, 46, 25]'))
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(l, s, **kw): L, t = ab(s); q = sim42.run(dict(l, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1300, **kw); return int(q['res'][0]), int(q['fr'][0]), round(float(1 - q['used'][0]), 2), bool(q['got'][0])
def wk(m): m = copy.deepcopy(m); m['planets'][0]['item'] = 'gravity_down'; return m
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): return "PackedInt32Array(" + ", ".join(map(str, ab(s)[1])) + ")"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
PL, PM = l['planets']; rv, gn = l['turret']; rf = l['refl'][0]; ge = l['geo'][0]
b = nd('PlanetL', 'rock', PL['p'], size_class=PL['cls']) + '[node name="GravityViz" type="Node2D" parent="PlanetL"]\nscript = ExtResource("4")\n\n'
b += nd('PlanetM', 'rock', PM['p'], size_class=PM['cls']) + '[node name="GravityViz" type="Node2D" parent="PlanetM"]\nscript = ExtResource("4")\n\n'
b += nd('BoostMirror', 'refl', rf['p'], rotation=rf['ang'], length=rf['len']) + nd('CarringtonStorm', 'car', ge['p'], radius=ge['r'], flip_seconds=ge['flip'], phase_seconds=ge['phase'])
b += nd('GunRev', 'gunrev', rv['p'], aim_deg=rv['aim'], reach=rv['reach'], period_frames=rv['period'], phase_seconds=rv['phase'], target='NodePath("../PlanetL")')
b += nd('Gun', 'gun', gn['p'], aim_deg=gn['aim'], reach=gn['reach'], period_frames=gn['period'], phase_seconds=gn['phase'], gun_up='false', target='NodePath("../PlanetM")')
for k, q in enumerate(l['ast']): b += nd(f'Asteroid{k+1}', 'ast', q['p'], drift_velocity=f"Vector2({q['v'][0]}, {q['v'][1]})", drift_period=q['period'], drift_phase=q['phase'])
b += nd('Ship', '2', l['ship'], initial_velocity=v(l['v0']))
b += f'''[node name="Goal" type="Area2D" parent="."]
position = {v(l['G'])}
collision_layer = 0

[node name="Sprite" type="Sprite2D" parent="Goal"]
scale = Vector2(0.59, 0.59)
texture = ExtResource("5")

[node name="GoalShape" type="CollisionShape2D" parent="Goal"]
shape = SubResource("CircleShape2D_1")

''' + nd('StarPickup', 'star', SP)
so = 'res://scenes/objects/space_objects/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, 'res://scenes/objects/planets/Planet_Rocky.tscn', 'rock'), (PS, so+'Reflector_Boost.tscn', 'refl'), (PS, so+'GeoStorm_Carrington.tscn', 'car'),
       (PS, so+'Turret_GunRev.tscn', 'gunrev'), (PS, so+'Turret_Gun.tscn', 'gun'), (PS, so+'Obstacle_Asteroid.tscn', 'ast'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage132" type="Node2D"]
script = ExtResource("1")
stage_id = "stage132"
display_name = "S132_NAME"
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
"PlanetL": "gravity_down"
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
if 'write' in sys.argv:
    os.makedirs('../../scenes/stages/stage132', exist_ok=True)
    open('../../scenes/stages/stage132/Stage132.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('written')
for n, S, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, wk(l)), ('item without', ITEM, l)): print(n, ab(S), one(q, S))
if 'find' in sys.argv:  # 약화 아이템으로만 이기는 해법(기본 창 밖 L)
    r = np.random.default_rng(11); T = int(round(l0['fuel']*60)); I = lambda a, b: r.integers(a, b, 2000); X = [np.arange(0, g.PER, 4), I(0, 180), I(3, T + 1), I(0, 340), I(3, T + 1)]
    w0 = g.res(l0, X) == 1; lw = wk(l0); w1 = g.res(lw, X) == 1; keep = w1 & ~w0.any(1)[:, None]; V = g.wins(X, keep); print('item-only wins', len(V), 'window', w0.any(1).mean(), '->', w1.any(1).mean())
    B = sorted(g.pick(lw, V, 30, 400), reverse=True)[:4]; [print('item', x[1], x[2]) for x in B]
if 'chk' in sys.argv:
    print('idle', g.idle(l0)); bad = {}
    for n, k in (('L', ('planets', 0)), ('M', ('planets', 1))):
        for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert', 'ability_off'):
            z = g.idle(g.off(l0, k, it))
            if z: bad[n + ':' + it] = z
    for n, k in g.VAR:
        z = g.idle(g.off(l0, k))
        if z: bad[n] = z
    print('idle with one item', bad)
