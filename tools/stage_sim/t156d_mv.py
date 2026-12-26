# T156d 넷째 바퀴(INBOX 12-26 00:00 ②, (B) 변형): 밀리초 펄서를 답 ▲ 포인트 요소(캐링턴 + 펄서)로 — 본 맵 1·답 없음·틀린 포인트엔 펄서 없음, 본 맵 2(답)는 p_r2[0] 그대로.
# import t156d_mv as g  (t156d_g를 감싸 full만 바꿈)
import copy, t156d_g as g
_full = g.full
def full(l, mode=2):
    if mode != 2: l = dict(l); l['pulsar'] = []
    return _full(l, mode)
g.full = full
