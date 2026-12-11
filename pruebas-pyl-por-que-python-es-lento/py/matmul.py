# matmul.py MODO N R — multiplicar dos matrices N×N de float64 (valores enteros pequeños: la suma de C es exacta).
#   MODO=puro  → tres bucles i-k-j en Python (listas de listas), el mismo orden que go/demos (matmul)
#   MODO=numpy → A @ B (BLAS; OPENBLAS_NUM_THREADS=1 para usar UN núcleo, como Go)
import json
import statistics
import sys
import time

MODO, N, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
A = [[float((i * j) % 7) for j in range(N)] for i in range(N)]
B = [[float((i + j) % 5) for j in range(N)] for i in range(N)]


def puro():
    C = [[0.0] * N for _ in range(N)]
    for i in range(N):
        Ai, Ci = A[i], C[i]
        for k in range(N):
            a, Bk = Ai[k], B[k]
            for j in range(N):
                Ci[j] += a * Bk[j]
    return sum(map(sum, C))


if MODO == "numpy":
    import numpy as np
    An, Bn = np.array(A), np.array(B)
    f = lambda: float((An @ Bn).sum())  # noqa: E731
    extra = {"numpy": np.__version__}
else:
    f, extra = puro, {}
f() if MODO == "numpy" else None  # calentamiento (el puro es demasiado largo para calentar)
ts, res = [], None
for _ in range(R):
    t = time.perf_counter()
    res = f()
    ts.append(time.perf_counter() - t)
print("RES " + json.dumps({"version": sys.version.split()[0], "modo": MODO, "n": N, "suma": res, "s": ts,
                           "mediana_s": statistics.median(ts), **extra}))
