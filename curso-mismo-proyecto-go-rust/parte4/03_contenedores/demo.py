# -*- coding: utf-8 -*-
"""Parte 4 · lección 3: las dos imágenes, corriendo: API y worker de cada lenguaje, con Redis, en la red gl-crg."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import CONSTRUCTOR, RED, Leccion  # noqa: E402

LADOS = {"go": ("gl-crg-corto-go:1", "redis://gl-crg-redis:6379/1"),
         "rs": ("gl-crg-corto-rs:1", "redis://gl-crg-redis:6379/2")}


def main(w):
    L = Leccion(w)
    for n in ("1", "2"):
        L.silencio(["docker", "exec", "gl-crg-redis", "redis-cli", "-n", n, "flushdb"])
    nombres = []
    try:
        for lado, (imagen, url) in LADOS.items():
            for papel in ("api", "worker"):
                nombre = f"gl-crg-{papel}-{lado}"
                nombres.append(nombre)
                cmd = ["docker", "run", "-d", "--rm", "--name", nombre, "--network", RED, "--cpus", "1", "--memory",
                       "256m", "-e", f"REDIS_URL={url}", imagen]
                if papel == "worker":
                    cmd.append("worker")
                L.sh(cmd, ver=False)
        time.sleep(2)
        L.sh(["docker", "ps", "--filter", "name=gl-crg-api", "--filter", "name=gl-crg-worker", "--format",
              "{{.Names}}\t{{.Image}}\t{{.Status}}"],
             mostrar='docker ps --format "{{.Names}}\t{{.Image}}\t{{.Status}}"')
        prueba = ("for h in gl-crg-api-go gl-crg-api-rs; do "
                  "curl -s $h:8080/enlaces -d '{\"url\":\"https://go.dev\"}'; "
                  "for i in $(seq 1 100); do curl -s -o /dev/null $h:8080/ZRA12Rz; done; done; sleep 2; "
                  "curl -s gl-crg-api-go:8080/enlaces/ZRA12Rz; curl -s gl-crg-api-rs:8080/enlaces/ZRA12Rz")
        L.sh(["docker", "run", "--rm", "--network", RED, CONSTRUCTOR, "bash", "-c", prueba],
             mostrar="docker run --rm --network gl-crg gl-crg-constructor:1 bash -c '(un POST y 100 visitas a cada API)'")
        L.sh(["docker", "stats", "--no-stream", "--format", "{{.Name}}\t{{.MemUsage}}", *nombres],
             mostrar='docker stats --no-stream --format "{{.Name}}\t{{.MemUsage}}" gl-crg-api-go ...')
        L.sh(["docker", "logs", "gl-crg-worker-rs"], mostrar="docker logs gl-crg-worker-rs")
        L.sh(["docker", "stop", *nombres], mostrar="docker stop gl-crg-api-go gl-crg-api-rs gl-crg-worker-go gl-crg-worker-rs",
             ver=False)
        time.sleep(1)
    finally:
        L.silencio(["docker", "rm", "-f", *nombres])
    return 0
