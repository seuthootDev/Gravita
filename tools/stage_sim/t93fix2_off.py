# INBOX 93: 기준 해법에서 기믹 끔 — 급유선·봉인 포대 끔 시 같은 n2 띠, 플레어 끔 L 띠
import sys, json, t93fix2_win as Wn, t132c_lay as T
Wn.setup(); b = json.loads(sys.argv[1])
tk, sl = T.TANKER, T.SEAL
T.TANKER = None; print('tanker off: n2', Wn.band(b, 'n2', R=60), 'base res', Wn.play(**b)['res'][0]); T.TANKER = tk
T.SEAL = None; print('seal off: n2', Wn.band(b, 'n2', R=60), 'c', Wn.band(b, 'c')); T.SEAL = sl
