import os, sys, json, numpy as np
from t115x import LAY, showmap
L = int(sys.argv[1]) if len(sys.argv) > 1 else 0
kw = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
R = showmap(LAY, L=L, **kw); print('WIN', int((R == 1).sum()), 'of', R.size, {k: int(v) for k, v in enumerate(np.bincount(R.ravel())) if v})
