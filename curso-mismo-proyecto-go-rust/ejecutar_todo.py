# -*- coding: utf-8 -*-
"""Corre todas las lecciones del curso «El mismo proyecto en Go y en Rust» y regenera SALIDA.md.

La regla de la casa: nada de lo que sale en el vídeo se escribe a mano. Sale de aquí.
Solo hace falta Docker y Python 3.10+. Rust 1.99.1 y Go 1.27.4 van juntos en la imagen gl-crg-constructor:1
(docker/Dockerfile, la misma de los tres cursos de Rust para gophers).

    python ejecutar_todo.py                    # todo, y reescribe SALIDA.md
    python ejecutar_todo.py parte3 parte2/02   # solo eso, por pantalla (no toca SALIDA.md)
    python ejecutar_todo.py parte3 --guardar   # solo eso, y reescribe en SALIDA.md solo sus secciones

Dos clases de lecciones:
  · demo.sh  → corre DENTRO del contenedor gl-crg-curso2 (partes 1 a 3: la CLI, la API y el worker), en la red
               gl-crg junto a Redis (gl-crg-redis, redis:8.8.4, con --rm);
  · demo.py  → corre en esta máquina y maneja Docker (partes 4 y 5: imágenes y mediciones).

Lo que crea (todo con el prefijo gl-crg-, y todo por su nombre; nada de prune):
  imagen gl-crg-constructor:1 · volumen gl-crg-cache · red gl-crg (10.90.33.0/24) · contenedores con --rm
  la parte 4 construye gl-crg-corto-go:1 y gl-crg-corto-rs:1 (y las ingenuas gl-crg-ingenua-go:1 y
  gl-crg-ingenua-rs:1, que borra al terminar). Para limpiar: ver README.md.
Mientras corre toma el candado de la máquina (`_logs/banco.lock` (en la raíz del repo)): la parte 5 mide.
"""
import os
import runpy
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
IMAGEN = "gl-crg-constructor:1"
CACHE = "gl-crg-cache"
RED, SUBRED = "gl-crg", "10.90.33.0/24"
REDIS = "redis:8.8.4"
LOGS = Path(__file__).resolve().parent.parent / "_logs"
TITULO = "El mismo proyecto en Go y en Rust"


def docker(*args, check=False, **kw):
    return subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                          check=check, **kw)


@contextmanager
def candado():
    lock = LOGS / "banco.lock"
    if not LOGS.is_dir() or os.environ.get("CRG_CANDADO_TOMADO"):
        yield
        return
    while True:
        try:
            lock.mkdir()
            break
        except FileExistsError:
            try:
                d = (lock / "dueño.txt").read_text(encoding="utf-8").strip()
            except Exception:
                d = "?"
            print(f"[candado] ocupado por «{d}» — espero 60 s ({datetime.now():%H:%M})", flush=True)
            time.sleep(60)
    (lock / "dueño.txt").write_text(f"curso {AQUI.name} pid {os.getpid()} desde {datetime.now():%Y-%m-%d %H:%M}\n",
                                    encoding="utf-8")
    os.environ["CRG_CANDADO_TOMADO"] = "1"
    try:
        yield
    finally:
        os.environ.pop("CRG_CANDADO_TOMADO", None)
        for f in lock.glob("*"):
            f.unlink(missing_ok=True)
        lock.rmdir()


def preparar():
    if docker("image", "inspect", IMAGEN).returncode != 0:
        print(f"  construyendo {IMAGEN} ...")
        subprocess.run(["docker", "build", "-t", IMAGEN, str(AQUI / "docker")], check=True)
    if docker("network", "inspect", RED).returncode != 0:
        docker("network", "create", "--subnet", SUBRED, RED, check=True)
    docker("rm", "-f", "gl-crg-redis", "gl-crg-curso2")
    docker("run", "-d", "--rm", "--name", "gl-crg-redis", "--network", RED, REDIS, check=True)
    for _ in range(50):
        if "PONG" in docker("exec", "gl-crg-redis", "redis-cli", "ping").stdout:
            return
        time.sleep(0.2)
    raise SystemExit("Redis no arrancó")


def recoger():
    docker("rm", "-f", "gl-crg-curso2")
    docker("stop", "gl-crg-redis")  # --rm: se lleva su volumen anónimo


def lecciones(args):
    todas = sorted(p.parent for p in AQUI.glob("parte*/[0-9][0-9]_*/demo.*"))
    todas = sorted(set(todas))
    if not args:
        return todas
    return [d for d in todas if any(str(d.relative_to(AQUI)).replace("\\", "/").startswith(a) for a in args)]


def correr_sh(dirs):
    """Las lecciones demo.sh, en un solo contenedor (en orden). Devuelve [(carpeta, líneas, código)]."""
    if not dirs:
        return [], []
    rel = [str(d.relative_to(AQUI)).replace("\\", "/") for d in dirs]
    r = subprocess.run(["docker", "run", "--rm", "--name", "gl-crg-curso2", "--network", RED, "--cpus", "4",
                        "--memory", "6g", "-v", f"{AQUI}:/src:ro", "-v", f"{CACHE}:/cache", IMAGEN,
                        "bash", "/src/correr.sh", *rel],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=5400)
    bloques, versiones, actual = [], [], None
    for linea in (r.stdout + r.stderr).splitlines():
        if linea.startswith("@@VERSIONES"):
            actual = versiones
        elif linea.startswith("@@INICIO "):
            actual = []
            bloques.append([linea.split(" ", 1)[1], actual, None])
        elif linea.startswith("@@FIN "):
            bloques[-1][2] = int(linea.split()[2])
            actual = None
        elif actual is not None:
            actual.append(linea)
    return bloques, versiones


def correr_py(d):
    """Una lección demo.py, en esta máquina. Su función main(w) escribe con w(linea) y devuelve el código."""
    lineas = []
    mod = runpy.run_path(str(d / "demo.py"), run_name="leccion")
    try:
        codigo = mod["main"](lambda s="": (lineas.append(s), print(s, flush=True)))
    except SystemExit as e:
        lineas.append(f"[parado: {e}]")
        codigo = 1
    return [str(d.relative_to(AQUI)).replace("\\", "/"), lineas, codigo or 0]


def leer_secciones():
    ruta = AQUI / "SALIDA.md"
    secciones, actual = {}, None
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            if linea.startswith("## parte"):
                actual = linea[3:].strip()
                secciones[actual] = []
            elif actual is not None:
                secciones[actual].append(linea)
    return secciones


def main():
    args = sys.argv[1:]
    guardar = "--guardar" in args
    args = [a for a in args if a != "--guardar"]
    elegidas = lecciones(args)
    with candado():
        preparar()
        try:
            bloques, versiones = correr_sh([d for d in elegidas if (d / "demo.sh").exists()])
            for d in elegidas:
                if (d / "demo.py").exists():
                    bloques.append(correr_py(d))
        finally:
            recoger()
    fallos = 0
    for d, lineas, codigo in bloques:
        fallos += codigo != 0
        if args and not guardar:
            print(f"@@ {d}\n" + "\n".join(lineas))
        print(f"  {d} ... " + ("ok" if codigo == 0 else f"FALLO ({codigo})"))
    if args and not guardar:
        return 0
    sello = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    secciones = leer_secciones() if args else {}
    for d, lineas, codigo in bloques:
        secciones[d] = ["", f"`{d}/demo.{'py' if (AQUI / d / 'demo.py').exists() else 'sh'}` · código de salida "
                        f"`{codigo}` · {sello}", "", "```", "\n".join(lineas).strip("\n"), "```", ""]
    partes = [f"# SALIDA — {TITULO}", "",
              "> Generado por `ejecutar_todo.py`. **No se escribe a mano.** Cada lección lleva la fecha en que se",
              "> ejecutó por última vez. Las partes 1-3 corren dentro de gl-crg-constructor:1; la 4 y la 5, en la",
              "> máquina, manejando Docker.", "",
              f"- última ejecución: `{sello}`", *[f"- `{v}`" for v in versiones], ""]
    for d in sorted(secciones):
        partes += [f"## {d}", *secciones[d]]
    (AQUI / "SALIDA.md").write_text("\n".join(partes).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print(f"\n  -> SALIDA.md: {len(bloques)} lecciones ejecutadas, {fallos} fallos, {len(secciones)} en total")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
