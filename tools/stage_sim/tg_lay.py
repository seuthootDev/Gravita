# TG 구조 캡슐 자리: 칸 다섯의 배치(엔진 씬과 같은 값)와 지켜야 할 저장 해법. tg_cap.py가 읽는다.
import json, t128c_lay as Y88, t147h_lay as Y128
def J(f): return json.load(open(f))
def shape(l): l.pop('_rb', None); return l
def lay(s):
    if s == 88: return dict(Y88.main2(Y88.ANSWER), star=Y88.STAR)
    if s == 96:
        l = J('t132f_final3.json')[0][1]
        l.update(wb=(0, 0, 1440, 756), G=(1053.5, 663.5), star=(900.0, 630.0))
        l['planets'][1]['p'] = (1164.8, 521.6); l['planets'][2].update(p=(978.7, 557.9), phase=2.4748); return l
    if s == 103: return dict(J('t137c_final.json'), star=(627.0, 597.0))
    if s == 112: return dict(shape(J('t142b_final.json')), star=(950.0, 172.0))
    if s == 128: return dict(Y128.base(), star=Y128.STAR)
    if s == 121: return dict(J('t147a_final.json'), star=(1380.0, 220.0))
# 저장 해법: 이름 → (L, 밀기, 바꾼 아이템). 88 main1 = 본 맵 1(코어까지, 밀기 없음)
SOL = {
    88: dict(base=(150, [150, 183]), star=(150, [150, 188]), item=(20, [20, 53])),
    96: dict(base=(108, [280, 334]), star=(218, [416, 429])),
    103: dict(base=(0, [102, 127]), star=(0, [134, 157]), item=(16, [44, 64])),
    112: dict(base=(36, [84, 99, 111, 123]), star=(48, [112, 130, 166, 196]), item=(12, [60, 75, 87, 99])),
    128: dict(base=(150, [251, 286, 380, 386]), star=(132, [218, 231, 278, 314]), item=(264, [367, 371, 386, 423])),
    121: dict(base=(52, [98, 122, 279, 297]), star=(52, [164, 184, 280, 316]), item=(114, [160, 184, 341, 359])),
}
def itemlay(s):
    l = json.loads(json.dumps(lay(s)))
    if s == 112: l['pulsar'][0]['item'] = 'gravity_off'
    elif s == 128: l['planets'][3]['item'] = 'gravity_down'
    else: l['turret'][0]['item'] = 'ability_off'
    return l
