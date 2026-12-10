# T96d Stage 55 피날레 다시(새 기준, sim22): 피날레 기믹(FinMag1~4 + 바람 띠)을 처음부터 평소 기믹으로 두고 맵 전체 폭(2832)에서
#  t96y 퍼즐 표·t96fin 진입 상태를 다시 돈다. t96y·t96fin은 sim21을 import하므로 sim21 이름을 sim22로 바꿔 끼운다.
#  사용: python t96d.py [sum|items|sol L N1 D2 N2|map L|check]   (env T96 = stage55.md 배치 json)
import os, sys, json
import sim22
sys.modules['sim21'] = sim22
FIN_MAGS = [dict(cls=0, p=[1965, 463], ab='magnetar', spin=-1, phase=0.0), dict(cls=0, p=[2144, 244], ab='magnetar', spin=1, phase=0.0),
            dict(cls=0, p=[2367, 463], ab='magnetar', spin=-1, phase=0.0), dict(cls=0, p=[2532, 246], ab='magnetar', spin=1, phase=0.0)]
WIND = [dict(p=[2450, 332], size=[200, 140], ang=-8.8, acc=120)]
FIN = dict(p=[1500, 372], r=72, G=[2611, 361], rail=[[1488, 398], [1580, 402], [1680, 392], [1770, 372]], boosters=FIN_MAGS, wind=WIND,
           wb=[0, 0, 2832, 900])
base = json.loads(os.environ['T96'])
# 퍼즐 표용: 문(G·GR) = WIN 그대로, 피날레 기믹을 planets에(첫 마그네타 = 0번 그대로), 맵 전체 폭
full = dict(base, planets=list(base['planets']) + FIN_MAGS, wind=WIND, wb=[0, 0, 2832, 900])
os.environ['T96'] = json.dumps(full)
import t96y, t96fin

if __name__ == '__main__':
    if sys.argv[1] == 'check':
        t96fin.LAY = base; lay = t96fin.finlay(FIN); S = t96fin.samples(lay); O = t96fin.runs(lay, S)
        for s, o in zip(S, O):
            print(s, 'res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'fin_f', int(o['fin_f'][0]), 'age', int(o['fin_age'][0]))
    else:
        sys.argv = ['t96y.py'] + sys.argv[1:]
        exec(compile(open('t96y.py', encoding='utf-8').read().split("if __name__ == '__main__':", 1)[1].replace('\n    ', '\n'),
                     't96y_main', 'exec'), vars(t96y))
