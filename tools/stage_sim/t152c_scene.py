# T152c: t152c_d_o42.json[0] → scenes/stages/stage133/Stage133.tscn + 마감 확인. python t152c_scene.py [write] [find] [chk]
import os, sys, json, copy, numpy as np, sim42, t152c_g as g
_, l, _ = json.load(open('t152c_d_o42.json'))[0]
SOL = [116, 35, 7, 12, 7]; STAR = [116, 34, 7, 18, 10]; SP = (780.0, 300.0); ITEM = json.loads(os.environ.get('ITEM', '[224, 32, 4, 25, 10]'))
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def one(l, s, **kw): L, t = ab(s); q = sim42.run(dict(l, star=SP), [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1400, **kw); return int(q['res'][0]), int(q['fr'][0]), round(float(1 - q['used'][0]), 2), bool(q['got'][0])
def it_(m): return g.off(m, ('planets', 0))  # 강화 TGF 능력 무효
def v(p): return f"Vector2({round(float(p[0]), 2)}, {round(float(p[1]), 2)})"
def thr(s): return "PackedInt32Array(" + ", ".join(map(str, ab(s)[1])) + ")"
def nd(n, res, pos, **kw): return f'[node name="{n}" parent="." instance=ExtResource("{res}")]\nposition = {v(pos)}\n' + ''.join(f'{k} = {x}\n' for k, x in kw.items()) + '\n'
def pl_(n, res, p, **kw): return nd(n, res, p['p'], size_class=p['cls'], **kw) + f'[node name="GravityViz" type="Node2D" parent="{n}"]\nscript = ExtResource("4")\n\n'
P = l['planets']; TU = l['turret']; rf = l['refl'][0]
b = pl_('StrongTgf', 'stgf', P[0], jet_phase=P[0]['phase']) + pl_('GiantSprite', 'gsp', P[1], fan_dir_deg=P[1]['fan']) + pl_('PlanetS', 'rock', P[2]) + pl_('Lava', 'lava', P[3])
b += nd('Mirror', 'refl', rf['p'], rotation=rf['ang'], length=rf['len'])
for n, t, r in (('Cryo1', TU[0], 'cryo'), ('Cryo2', TU[1], 'cryo'), ('Freeze', TU[2], 'freeze')): b += nd(n, r, t['p'], aim_deg=round(t['aim'] % 360, 2), reach=t['reach'], period_frames=t['period'], phase_seconds=t['phase'])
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
so = 'res://scenes/objects/space_objects/'; pp = 'res://scenes/objects/planets/'; PS = 'PackedScene'
EXT = [('Script', 'res://scenes/stages/StageBase.gd', '1'), (PS, 'res://scenes/objects/ship/Ship_Player.tscn', '2'), (PS, pp+'Planet_Rocky.tscn', 'rock'), (PS, pp+'Planet_TgfStrong.tscn', 'stgf'),
       (PS, pp+'Planet_SpriteGiant.tscn', 'gsp'), (PS, pp+'Planet_Lava.tscn', 'lava'), (PS, so+'Reflector.tscn', 'refl'), (PS, so+'Turret_Cryo.tscn', 'cryo'), (PS, so+'Turret_Freeze.tscn', 'freeze'),
       ('Script', 'res://scenes/stages/stage1/GravityViz.gd', '4'), ('Texture2D', 'res://assets/svg/ui/goal.svg', '5'), ('Material', 'res://materials/starfield_bg.tres', '6'), (PS, so+'StarPickup.tscn', 'star'), (PS, 'res://scenes/ui/HUD.tscn', 'hud')]
s = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for t, p, i in EXT) + f'''
[sub_resource type="CircleShape2D" id="CircleShape2D_1"]
radius = 26.0

[node name="Stage133" type="Node2D"]
script = ExtResource("1")
stage_id = "stage133"
display_name = "S133_NAME"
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
"StrongTgf": "ability_off"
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
    os.makedirs('../../scenes/stages/stage133', exist_ok=True)
    open('../../scenes/stages/stage133/Stage133.tscn', 'w', encoding='utf-8', newline='\n').write(s); print('written')
for n, S_, q in (('base', SOL, l), ('star', STAR, l), ('item', ITEM, it_(l)), ('item without', ITEM, l)): print(n, ab(S_), one(q, S_))
if 'find' in sys.argv:  # 무효 아이템으로만 이기는 해법(기본 창 밖 L)
    r = np.random.default_rng(11); T = int(round(l['fuel']*60)); I = lambda a, b: r.integers(a, b, 2000); X = [np.arange(0, g.PER, 4), I(0, 180), I(3, T + 1), I(0, 340), I(3, T + 1)]
    w0 = g.res(l, X) == 1; lw = it_(l); w1 = g.res(lw, X) == 1; keep = w1 & ~w0.any(1)[:, None]; V = g.wins(X, keep); print('item-only wins', len(V), 'window', w0.any(1).mean(), '->', w1.any(1).mean())
    B = sorted(g.pick(lw, V, 30, 400), reverse=True)[:4]; [print('item', x[1], x[2]) for x in B]
if 'chk' in sys.argv: print('idle', g.idle(l), 'idle item', g.idle(it_(l)))
