# INBOX 93: 배치 JSON 끔 표 — (run>=6 칸, 최장, 이긴 칸) 기본·급유선 끔·봉인 끔·플레어 끔·요정 능력 끔·행성 M 끔 + 방치/한 번 밀기
import sys, json, time, numpy as np, t132c_lay as T, t132c_loc as Lc, t93fix_loc as Q, t93fix_full as F
s = json.loads(sys.argv[1]); Q.setl(s); t0 = time.time()
base = dict(G=T.G, pm=T.PM); tk, sl = T.TANKER, T.SEAL
def ev(**kw):
    sv = (T.TANKER, T.SEAL, T.SUN, T.SPR)
    if 'tanker' in kw: T.TANKER = kw.pop('tanker')
    if 'seal' in kw: T.SEAL = kw.pop('seal')
    if 'sun' in kw: T.SUN = kw.pop('sun')
    if 'spr' in kw: T.SPR = kw.pop('spr')
    n6, mx, b = F.ev(T.E, lay_kw=dict(base, **kw)); T.TANKER, T.SEAL, T.SUN, T.SPR = sv; return n6, mx, len(b)
print('base', ev(), 'shortcut', Q.shortcut(s), flush=True)
print('tanker off', ev(tanker=None), flush=True)
print('seal off', ev(seal=None), flush=True)
print('flare off', ev(sun=dict(T.SUN, period=0)), flush=True)
print('sprite ability off', ev(spr=dict(T.SPR, item='ability_off')), flush=True)
print('planet M off', ev(pm=False), round(time.time()-t0), flush=True)
