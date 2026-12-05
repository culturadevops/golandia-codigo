# -*- coding: utf-8 -*-
"""Parte 5 · lección 4: ¿por qué perdió Rust en lo que toca Redis? Dos hipótesis, cada una con su experimento.

  1. La API: el crate redis usa UNA conexión multiplexada para todas las peticiones; go-redis, un pool de conexiones.
     Experimento: la misma API de Rust con $CORTO_REDIS_CONEXIONES = 1, 4 y 16.
  2. El worker: con el runtime de Tokio de varios hilos, cada ida y vuelta a Redis salta entre hilos.
     Experimento: el mismo worker con $CORTO_TOKIO_UN_HILO=1 (el runtime de un solo hilo).
Mismo método que las lecciones 2 y 3: --cpus 2 --memory 1g, hey -c 16 desde otro contenedor, dos corridas.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import SRV, Leccion, arrancar_srv, asegurar_hey, cliente, imagenes_parte5, medir_ruta, medir_worker  # noqa
from comun import redis_cli  # noqa: E402

RS = "gl-crg-corto-rs:5"
N = 200_000


def main(w):
    L = Leccion(w)
    asegurar_hey(L)
    imagenes_parte5(L)
    redis_cli(L, 2, "flushdb")
    arrancar_srv(L, RS, 2)
    cliente(L, f"curl -s {SRV}:8080/enlaces -d '{{\"url\":\"https://go.dev\"}}' > /dev/null")
    L.silencio(["docker", "rm", "-f", SRV])
    w("# 1 · la API de Rust con 1, 4 y 16 conexiones a Redis (GET /enlaces/ZRA12Rz)")
    for corrida in (1, 2):
        w(f"# corrida {corrida}")
        for n in (1, 4, 16):
            arrancar_srv(L, RS, 2, env=[f"CORTO_REDIS_CONEXIONES={n}"])
            rps, p50, p99, total, mem = medir_ruta(L, "/enlaces/ZRA12Rz")
            w(f"CORTO_REDIS_CONEXIONES={n:<3} {rps:>9,.0f} pet/s · p50 {p50:.2f} ms · p99 {p99:.2f} ms · "
              f"memoria {mem}".replace(",", "."))
            L.silencio(["docker", "rm", "-f", SRV])
            time.sleep(3)
    w("")
    w(f"# 2 · el worker de Rust con el runtime de varios hilos y con el de uno ({N:,} trabajos)".replace(",", "."))
    for corrida in (1, 2):
        w(f"# corrida {corrida}")
        for env, nombre in (([], "varios hilos (por defecto)"), (["CORTO_TOKIO_UN_HILO=1"], "un hilo")):
            t, mem = medir_worker(L, RS, 2, N, env=env)
            w(f"{nombre:27} {t:6.2f} s · {N / t:>8,.0f} trabajos/s · memoria {mem}".replace(",", "."))
            time.sleep(3)
    return 0
