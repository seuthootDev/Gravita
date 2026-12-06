# T39 후보 검증: t39_out.jsonl에서 창 상위 후보를 골라 1프레임 격자로 출발 창·별 없이 다시 잰다.
import sys, json, numpy as np
from t39 import table, good
rows = [json.loads(l) for l in open('t39_out.jsonl')]
rows.sort(key=lambda r: -r['top'][0][0])
for r in rows[:int(sys.argv[1]) if len(sys.argv) > 1 else 3]:
    lay = r['lay']; w, L0, G, n = r['top'][0]; lay['G'] = G
    Ls, lens, W, _ = table(lay, max(0, L0-60), L0+w+60, 1, 1)
    gl, best, bs = good(Ls, lens, W, 1)
    hold = W[:, -1]
    print(json.dumps(lay), 'coarse', w, 'fine', best, bs, 'holdwin', int(hold.sum()), flush=True)
