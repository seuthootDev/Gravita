# T137e 최종 배치 = 퍼즐(t137e_c1) + 깔때기 피날레(t137e_horn_b). python t137e_lay.py → t137e_final.json + 표
import json, copy, numpy as np, sim34, t137e_g as S, t137e_horn as Hn
FUEL = 0.6
def full():
    P = json.load(open('t137e_horn_b.json')); l = Hn.build(P); l['fuel'] = FUEL; return l
if __name__ == '__main__':
    l = full(); json.dump(l, open('t137e_final.json', 'w'), default=float); st = (3, 4, 2)
    ax, o = S.lattice(l, st); W = o['res'] == 1; G = W & ~W[..., :1] & ~W[..., -1:]; good = S.goodmask(o, G)
    print('W', int(W.sum()), 'good', int(good.sum()), 'Lw', round(float(good.any(axis=(1, 2)).mean()), 3), 'depth', S.depth(good, st), 'hold', int(W[..., -1].sum()), 'byp', int((W & ~good).sum()))
    print('idle any', S.idle_any(l, 1))
    for v in ('strong_off', 'lava_off', 'ln2_off', 'no_lava', 'no_ln2', 'mag_off', 'no_mag', 'refl_plain', 'sun_calm', 'sun_down'):
        q = S.variant(l, v)
        if v in ('ln2_off', 'no_ln2'): q['planets'] = [p for p in q['planets'] if p.get('fin')] + [p for p in q['planets'] if not p.get('fin') and p.get('ab') != 'ice'] + ([] if v == 'no_ln2' else [dict(p, item='ability_off') for p in l['planets'] if not p.get('fin') and p.get('ab') == 'ice'])
        Wv = S.lattice(q, st)[1]['res'] == 1; print(v, 'W', int(Wv.sum()), 'keep good', int((Wv & good).sum()), 'new', int((Wv & ~W).sum()), 'idle', S.idle_any(q, 3))
