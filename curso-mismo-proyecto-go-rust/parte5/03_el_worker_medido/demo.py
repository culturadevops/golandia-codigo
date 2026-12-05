# -*- coding: utf-8 -*-
"""Parte 5 · lección 3: el worker de corto vaciando una cola de 200.000 trabajos, dos corridas.

Cada worker, solo, en su contenedor con --cpus 2 --memory 1g. Se cargan 200.000 trabajos en su base de Redis, se
arranca el worker y se mide cuánto tarda la cola en quedar vacía (mirando LLEN cada 0,1 s). Antes de dar el número se
comprueba que el conteo final es exactamente 200.000: si no, el número no vale.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import Leccion, imagenes_parte5, medir_worker  # noqa: E402

LADOS = {"Go": ("gl-crg-corto-go:5", 1), "Rust": ("gl-crg-corto-rs:5", 2)}
N = 200_000


def main(w):
    L = Leccion(w)
    imagenes_parte5(L)
    w(f"# {N:,} trabajos en la cola; el worker solo, con --cpus 2 --memory 1g".replace(",", "."))
    for corrida in (1, 2):
        w(f"# corrida {corrida}")
        for lado, (imagen, base) in LADOS.items():
            t, mem = medir_worker(L, imagen, base, N)
            w(f"{lado:5} {t:6.2f} s · {N / t:>8,.0f} trabajos/s · contados {N:,} · memoria {mem}".replace(",", "."))
            time.sleep(3)
    return 0
