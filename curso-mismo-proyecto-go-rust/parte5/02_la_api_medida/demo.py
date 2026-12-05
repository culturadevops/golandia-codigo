# -*- coding: utf-8 -*-
"""Parte 5 · lección 2: la API de corto bajo carga, con el método de los bancos del canal.

  · cada servidor, solo, en su contenedor con --cpus 2 --memory 1g (la imagen desde scratch de la parte 4);
  · la carga sale de OTRO contenedor: hey -c 16 durante 10 s, con --cpus 4, en la red gl-crg;
  · antes de medir, ¿LLEGARON LOS DOS AL MISMO ESTADO?: mismas respuestas a las mismas peticiones; si no, se para;
  · 3 s de calentamiento sin medir, y la memoria se lee con docker stats A MITAD de la carga;
  · todo bajo el candado _logs/banco.lock (lo toma ejecutar_todo.py), y dos corridas que tienen que coincidir.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import SRV, Leccion, arrancar_srv, asegurar_hey, cliente, imagenes_parte5, medir_ruta, redis_cli  # noqa

LADOS = {"Go": ("gl-crg-corto-go:5", 1), "Rust": ("gl-crg-corto-rs:5", 2)}
RUTAS = ("/salud", "/enlaces/ZRA12Rz")
URLS = ["https://go.dev", "https://www.rust-lang.org", "https://docs.rs", "https://pkg.go.dev"]


def main(w):
    L = Leccion(w)
    asegurar_hey(L)
    imagenes_parte5(L)
    w("# ¿LLEGARON LOS DOS AL MISMO ESTADO? Los mismos 4 enlaces en cada base, y las mismas respuestas")
    respuestas = {}
    for lado, (imagen, base) in LADOS.items():
        redis_cli(L, base, "flushdb")
        arrancar_srv(L, imagen, base)
        cliente(L, "; ".join(f"curl -s {SRV}:8080/enlaces -d '{{\"url\":\"{u}\"}}' > /dev/null" for u in URLS))
        respuestas[lado] = cliente(L, f"curl -s {SRV}:8080/salud; curl -s {SRV}:8080/enlaces/ZRA12Rz; "
                                      f"curl -s {SRV}:8080/enlaces | sha256sum")
        L.silencio(["docker", "rm", "-f", SRV])
    for lado, texto in respuestas.items():
        w(f"{lado:5} " + " | ".join(texto.strip().splitlines()))
    if respuestas["Go"] != respuestas["Rust"]:
        raise SystemExit("los dos servidores NO responden lo mismo: no se mide")
    w("mismas respuestas: se puede medir")
    w("")
    w("# hey -c 16 -z 10s desde otro contenedor (--cpus 4); cada servidor solo, con --cpus 2 --memory 1g")
    res = {}
    for corrida in (1, 2):
        w(f"# corrida {corrida}")
        for lado, (imagen, base) in LADOS.items():
            arrancar_srv(L, imagen, base)
            for ruta in RUTAS:
                rps, p50, p99, n, mem = medir_ruta(L, ruta)
                res[(corrida, lado, ruta)] = rps
                w(f"{lado:5} {ruta:18} {rps:>9,.0f} pet/s · p50 {p50:.2f} ms · p99 {p99:.2f} ms · "
                  f"{n:,} respuestas 200 · memoria {mem}".replace(",", "."))
            L.silencio(["docker", "rm", "-f", SRV])
            time.sleep(3)
    w("")
    w("# ¿coinciden las dos corridas? (diferencia de pet/s entre la 1 y la 2)")
    for lado in LADOS:
        for ruta in RUTAS:
            a, b = res[(1, lado, ruta)], res[(2, lado, ruta)]
            dif = abs(a - b) / max(a, b) * 100
            w(f"{lado:5} {ruta:18} {dif:4.1f} %  " + ("coinciden" if dif <= 10 else "NO COINCIDEN: repetir"))
    return 0
