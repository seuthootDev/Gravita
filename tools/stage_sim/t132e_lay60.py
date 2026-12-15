# T132e Stage 95 배치 = Stage 60 틀(t102_full.json) + FRB 둘레 공전 폭풍, 위아래 뒤집음(y -> 900 - y). 씬 값과 같게 유지.
import json, os, numpy as np
H = 900.0
_d = os.path.dirname(__file__) or '.'


def unflipped():
    d = json.load(open(os.path.join(_d, 't102_full.json'))); c = d['planets'][1]['p']
    d['storm'] = [dict(orbit=[c[0], c[1], 150.0, -2*np.pi*60/180, 0.0], r=40.0)]
    return d


def fy(p): return [p[0], H - p[1]]


def flipped():
    d = unflipped(); e = dict(d)
    e['ship'] = fy(d['ship']); e['v0'] = [d['v0'][0], -d['v0'][1]]; e['G'] = fy(d['G']); e['star'] = fy(d['star'])
    pl = []
    for p in d['planets']:
        q = dict(p, p=fy(p['p']))
        if 'spin' in q: q['spin'] = -q['spin']
        if 'dir' in q: q['dir'] = -q['dir']
        pl.append(q)
    e['planets'] = pl
    e['rail'] = [dict(r, pts=[fy(q) for q in r['pts']]) for r in d['rail']]
    e['worm'] = [dict(w, p=fy(w['p']), off=[w['off'][0], -w['off'][1]]) for w in d['worm']]
    e['refl'] = [dict(r, p=fy(r['p']), ang=-r['ang']) for r in d['refl']]
    e['fin'] = dict(d['fin'], p=fy(d['fin']['p']))
    s = d['storm'][0]['orbit']; e['storm'] = [dict(orbit=[s[0], H - s[1], s[2], -s[3], -s[4]], r=40.0)]
    return e


if __name__ == '__main__':
    import sys
    json.dump(flipped() if sys.argv[1] == 'f' else unflipped(), open(sys.argv[2], 'w'))
