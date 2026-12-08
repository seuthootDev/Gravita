# T62 정밀 표: 배치 하나(+ Goal, 별)에서 B1 x A2 x 둘째 길이 격자를 엔진식 Goal 판정(res == 1)으로 돈다.
# lay() = 현재 후보 배치. python t62c.py [item_target item] [B1 목록]
import sys, numpy as np
import sim14 as S

import json, os
CAND = os.environ.get('T62', 't62_cands.jsonl:0:840:216:0').split(':')
_L = json.loads(open(CAND[0]).readlines()[int(CAND[1])])['lay']
DY = int(CAND[4]); GOAL = (int(CAND[2]), int(CAND[3]) + DY)


def lay(item=None, target=None, star=None):
    l = json.loads(json.dumps(_L)); sh = lambda p: (p[0], p[1] + DY)
    l['ship'] = sh(l['ship']); l['planets'][0]['p'] = sh(l['planets'][0]['p']); l['sun'][0]['p'] = sh(l['sun'][0]['p'])
    l['G'] = GOAL; l['star'] = star
    if item and target == 'sun': l['sun'][0]['item'] = item
    if item and target == 'sprite': l['planets'][0]['item'] = item
    return l


LENS = list(range(1, int(round(_L['fuel'] * 60)) + 1)) + [999]


def table(l, b1, a2s=range(10, 600, 2), maxf=1500, **kw):
    A2 = np.array([a for a in a2s for _ in LENS]); Ln = np.array([n for _ in a2s for n in LENS])
    n = len(A2)
    o = S.run(l, np.zeros(n, int), np.full(n, b1), L=0, A2=A2, B2=A2 + Ln, maxf=maxf, **kw)
    return A2, Ln, o


def runs(v):
    out = []; s = None
    for i, x in enumerate(v):
        if x and s is None: s = i
        if not x and s is not None: out.append((s, i - 1)); s = None
    if s is not None: out.append((s, len(v) - 1))
    return out


if __name__ == '__main__':
    item = sys.argv[2] if len(sys.argv) > 2 else None; tgt = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None
    b1s = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [6, 9, 12, 15]
    l = lay(item, tgt)
    for b1 in b1s:
        A2, Ln, o = table(l, b1)
        W = o['res'] == 1; a2u = np.unique(A2)
        anyw = np.array([W[A2 == a].any() for a in a2u])
        print(f'B1 {b1}: WIN {W.sum()} hold {int((W & (Ln == 999)).sum())} A2 runs',
              [(int(a2u[s]), int(a2u[e])) for s, e in runs(anyw)])
        codes, cnt = np.unique(o['res'], return_counts=True); print('  codes', dict(zip(codes.tolist(), cnt.tolist())))
        for a in a2u[anyw][::6]:
            m = A2 == a; print('   A2', int(a), 'lens', [int(x) for x in Ln[m & W]], 'fail', sorted(set(o['res'][m & ~W].tolist())))
