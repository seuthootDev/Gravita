# INBOX 93 (다)+(라): 시도 1 배치 + 웜홀 입구 반경 R_IN(30) + 우회 막는 요소 EXTRA(JSON: storm/refl/planets 덧붙임)
import os, json, t132c_lay as T, t132c_loc as Lc, t93fix_loc as Q
S = {"S": [888, 312], "E": [1038, 175], "X": [1217, 587], "PM": [1165, 625], "G": [931, 542], "SHIP": [420, 205], "SPR": [420, 420], "th": -114, "R": 251}
R_IN = 30.0; EXTRA = {}; SEAL_PH = 2.2   # 봉인 포대 위상(초) — 0이면 봉인탄이 길에 거의 안 닿음
_base = T.lay
def lay(**kw):
    l = _base(**kw)
    if 'worm' in l: l['worm'][0] = dict(l['worm'][0], r=R_IN)
    for k, v in EXTRA.items():
        if k == 'planets': l['planets'] = l['planets'] + [dict(p) for p in v]
        else: l[k] = list(l.get(k, [])) + [dict(x) for x in v]
    return l
def setup(s=None, extra=None, r_in=None):
    global EXTRA, R_IN
    if r_in is not None: R_IN = r_in
    EXTRA = extra if extra is not None else json.loads(os.environ.get('EXTRA', '{}'))
    T.lay = lay; Q.setl(s or S); Lc.F = 0.4
    if T.SEAL: T.SEAL = dict(T.SEAL, phase=SEAL_PH)
