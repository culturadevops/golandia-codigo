# numpy_demo.py N R — el mismo cálculo que trabajo(0, N), vectorizado con numpy (bucle en C). Mediana de R.
import json
import statistics
import sys
import time

import numpy as np

N, R = int(sys.argv[1]), int(sys.argv[2])


def con_numpy(n):
    a = np.arange(n, dtype=np.int64)
    return int((a * a % 7).sum())


con_numpy(N // 10)
ts, res = [], None
for _ in range(R):
    t = time.perf_counter()
    res = con_numpy(N)
    ts.append(time.perf_counter() - t)
print("RES " + json.dumps({"version": sys.version.split()[0], "numpy": np.__version__, "n": N, "resultado": res,
                           "s": ts, "mediana_s": statistics.median(ts)}))
