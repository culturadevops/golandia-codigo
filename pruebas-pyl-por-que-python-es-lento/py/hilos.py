# hilos.py N R — reparte trabajo(0, N) entre 1, 2 y 4 hilos (threading). Mismo total de trabajo; mediana de R.
import json
import statistics
import sys
import threading
import time

from trabajo import trabajo

N, R = int(sys.argv[1]), int(sys.argv[2])


def correr(k):
    partes = [0] * k
    paso = N // k

    def hilo(j):
        partes[j] = trabajo(j * paso, N if j == k - 1 else (j + 1) * paso)

    hs = [threading.Thread(target=hilo, args=(j,)) for j in range(k)]
    t = time.perf_counter()
    for h in hs:
        h.start()
    for h in hs:
        h.join()
    return time.perf_counter() - t, sum(partes)


correr(1)
out = {"version": sys.version.split()[0], "gil": sys._is_gil_enabled(), "n": N}
for k in (1, 2, 4):
    ts, res = [], None
    for _ in range(R):
        s, res = correr(k)
        ts.append(s)
    out[str(k)] = {"mediana_s": statistics.median(ts), "s": ts, "resultado": res}
print("RES " + json.dumps(out))
