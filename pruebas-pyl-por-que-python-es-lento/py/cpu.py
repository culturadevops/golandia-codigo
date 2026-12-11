# cpu.py N R — trabajo(0, N) en un hilo: calentamiento + R repeticiones; imprime RES {json}.
import json
import os
import statistics
import sys
import time

from trabajo import trabajo

N, R = int(sys.argv[1]), int(sys.argv[2])
trabajo(0, N // 10)
ts, res = [], None
for _ in range(R):
    t = time.perf_counter()
    res = trabajo(0, N)
    ts.append(time.perf_counter() - t)
jit = getattr(sys, "_jit", None)
print("RES " + json.dumps({"version": sys.version.split()[0], "gil": sys._is_gil_enabled(),
                           "jit_disponible": bool(jit and jit.is_available()), "jit_activo": bool(jit and jit.is_enabled()),
                           "PYTHON_JIT": os.environ.get("PYTHON_JIT"), "n": N, "resultado": res,
                           "s": ts, "mediana_s": statistics.median(ts), "ns_por_vuelta": statistics.median(ts) / N * 1e9}))
