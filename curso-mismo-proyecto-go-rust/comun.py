# -*- coding: utf-8 -*-
"""Lo comparten las lecciones demo.py (partes 4 y 5), que corren en la máquina y manejan Docker.
Cada orden se enseña con «$ » delante, como en las lecciones demo.sh, y su salida va debajo."""
import os
import subprocess
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
RED = "gl-crg"
CONSTRUCTOR = "gl-crg-constructor:1"


class Leccion:
    def __init__(self, w):
        self.w = w

    def sh(self, args, mostrar=None, ver=True, env=None, check=True, timeout=1800):
        """Corre una orden (lista), enseña «$ mostrar» y, si ver, su salida. Devuelve (código, salida)."""
        self.w("$ " + (mostrar or " ".join(args)))
        e = dict(os.environ, **(env or {}))
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", env=e,
                           timeout=timeout)
        salida = (r.stdout + r.stderr).rstrip("\n")
        if ver and salida:
            for linea in salida.splitlines():
                self.w(linea)
        if check and r.returncode != 0:
            if not ver:
                self.w(salida[-3000:])
            raise SystemExit(f"falló: {' '.join(args)} (código {r.returncode})")
        return r.returncode, salida

    def silencio(self, args, check=False):
        return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", check=check)

    def construir(self, etiqueta, carpeta, dockerfile="Dockerfile"):
        """docker build con el constructor clásico (sus capas son de la imagen y se van con ella: no deja caché de
        BuildKit que solo se borraría con un prune). Enseña cuánto tardó."""
        t = time.perf_counter()
        self.sh(["docker", "build", "-q", "-f", str(carpeta / dockerfile), "-t", etiqueta, str(carpeta)],
                mostrar=f"docker build -f {carpeta.name}/{dockerfile} -t {etiqueta} {carpeta.name}",
                ver=False, env={"DOCKER_BUILDKIT": "0"})
        self.w(f"(construida en {time.perf_counter() - t:.0f} s)")
        # las etapas intermedias del constructor clásico quedan como imágenes sin nombre: se borran por su etiqueta
        ids = self.silencio(["docker", "images", "-q", "-f", "label=gl-crg.etapa=construccion", "-f",
                             "dangling=true"]).stdout.split()
        if ids:
            self.silencio(["docker", "rmi", *ids])

    def tamano(self, imagen):
        return int(self.silencio(["docker", "image", "inspect", "-f", "{{.Size}}", imagen]).stdout.strip())


# ── para los bancos de la parte 5 ─────────────────────────────────────────────────────────────────────────────────
HEY = "/cache/bin/hey"


def asegurar_hey(L):
    """hey (github.com/rakyll/hey v0.1.4) se compila una vez en el volumen gl-crg-cache: no es una imagen más."""
    r = L.silencio(["docker", "run", "--rm", "-v", "gl-crg-cache:/cache", CONSTRUCTOR, "test", "-x", HEY])
    if r.returncode != 0:
        L.silencio(["docker", "run", "--rm", "-v", "gl-crg-cache:/cache", "-e", "GOBIN=/cache/bin", "-e",
                    "GOMODCACHE=/cache/gomod", "-e", "GOCACHE=/cache/gocache", CONSTRUCTOR, "go", "install",
                    "github.com/rakyll/hey@v0.1.4"], check=True)


def redis_cli(L, base, *args, entrada=None):
    r = subprocess.run(["docker", "exec", "-i", "gl-crg-redis", "redis-cli", "-n", str(base), *args], input=entrada,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip()


SRV, WRK = "gl-crg-srv", "gl-crg-wrk"


def cliente(L, script):
    """Un bash en otro contenedor de la red gl-crg (para curl)."""
    return L.silencio(["docker", "run", "--rm", "--network", RED, CONSTRUCTOR, "bash", "-c", script]).stdout


def arrancar_srv(L, imagen, base, env=()):
    """El servidor, solo, con --cpus 2 --memory 1g, contra su base de Redis. Espera a que /salud conteste."""
    L.silencio(["docker", "rm", "-f", SRV])
    extra = [a for k in env for a in ("-e", k)]
    L.silencio(["docker", "run", "-d", "--rm", "--name", SRV, "--network", RED, "--cpus", "2", "--memory", "1g",
                "-e", f"REDIS_URL=redis://gl-crg-redis:6379/{base}", *extra, imagen], check=True)
    for _ in range(50):
        if "ok" in cliente(L, f"curl -s {SRV}:8080/salud"):
            return
        time.sleep(0.2)
    raise SystemExit(f"{imagen} no arrancó")


def hey(L, ruta, seg):
    """hey -c 16 durante seg segundos desde otro contenedor con --cpus 4. Devuelve (pet/s, p50 ms, p99 ms, códigos)."""
    import re
    r = L.silencio(["docker", "run", "--rm", "--network", RED, "--cpus", "4", "-v", "gl-crg-cache:/cache", CONSTRUCTOR,
                    HEY, "-c", "16", "-z", f"{seg}s", f"http://{SRV}:8080{ruta}"])
    t = r.stdout
    rps = float(re.search(r"Requests/sec:\s+([\d.]+)", t).group(1))
    p50 = float(re.search(r"50%+ in ([\d.]+) secs", t).group(1)) * 1000
    p99 = float(re.search(r"99%+ in ([\d.]+) secs", t).group(1)) * 1000
    codigos = dict((int(c), int(n)) for c, n in re.findall(r"\[(\d+)\]\s+(\d+) responses", t))
    return rps, p50, p99, codigos


def medir_ruta(L, ruta, seg=10):
    """3 s de calentamiento, y seg segundos medidos; la memoria se lee con docker stats a mitad de la carga."""
    import threading
    hey(L, ruta, 3)
    mem = {}

    def muestra():
        time.sleep(seg / 2)
        mem["v"] = L.silencio(["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", SRV]).stdout \
            .split("/")[0].strip()
    hilo = threading.Thread(target=muestra)
    hilo.start()
    rps, p50, p99, codigos = hey(L, ruta, seg)
    hilo.join()
    if set(codigos) != {200}:
        raise SystemExit(f"{ruta}: respuestas que no son 200: {codigos}")
    return rps, p50, p99, sum(codigos.values()), mem.get("v")


def medir_worker(L, imagen, base, n, env=()):
    """Carga n trabajos, arranca el worker solo (--cpus 2 --memory 1g) y mide hasta que la cola queda vacía.
    Comprueba que contó exactamente n: si no, el número no vale. Devuelve (segundos, memoria)."""
    lote = "".join('LPUSH corto:visitas \'{"codigo":"ZRA12Rz"}\'\n' for _ in range(n))
    redis_cli(L, base, "flushdb")
    redis_cli(L, base, entrada=lote)
    if redis_cli(L, base, "llen", "corto:visitas") != str(n):
        raise SystemExit("la cola no se cargó entera")
    L.silencio(["docker", "rm", "-f", WRK])
    extra = [a for k in env for a in ("-e", k)]
    t0 = time.perf_counter()
    L.silencio(["docker", "run", "-d", "--rm", "--name", WRK, "--network", RED, "--cpus", "2", "--memory", "1g",
                "-e", f"REDIS_URL=redis://gl-crg-redis:6379/{base}", *extra, imagen, "worker"], check=True)
    mem = "?"
    while redis_cli(L, base, "llen", "corto:visitas") != "0":
        if time.perf_counter() - t0 > 2 and mem == "?":
            mem = L.silencio(["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", WRK]).stdout \
                .split("/")[0].strip()
        if time.perf_counter() - t0 > 300:
            raise SystemExit("el worker no vació la cola en 5 minutos")
        time.sleep(0.1)
    t = time.perf_counter() - t0
    time.sleep(0.5)
    contado = redis_cli(L, base, "hget", "corto:conteo", "ZRA12Rz")
    L.silencio(["docker", "stop", WRK])
    if contado != str(n):
        raise SystemExit(f"contó {contado}, no {n}: el número no vale")
    return t, mem


def imagenes_parte5(L):
    """Las imágenes de la parte 5 salen del proyecto de la parte 5 (el de la 4 con dos opciones que por defecto
    no cambian nada: $CORTO_REDIS_CONEXIONES y $CORTO_TOKIO_UN_HILO)."""
    proy = RAIZ / "parte5" / "proyecto"
    for etiqueta, carpeta in (("gl-crg-corto-go:5", "go"), ("gl-crg-corto-rs:5", "rust")):
        if L.silencio(["docker", "image", "inspect", etiqueta]).returncode != 0:
            L.construir(etiqueta, proy / carpeta)
