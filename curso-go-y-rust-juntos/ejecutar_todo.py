# -*- coding: utf-8 -*-
"""Corre todas las lecciones del curso «Go y Rust juntos: cgo, FFI y WebAssembly» en Docker y regenera SALIDA.md.

La regla de la casa: nada de lo que sale en el vídeo se escribe a mano. Sale de aquí.
Solo hace falta Docker y Python 3.10+. Rust 1.99.1 y Go 1.27.4 van juntos dentro de la imagen
gl-crg-constructor:1 (docker/Dockerfile), así que cada programa se corre en los dos lenguajes, en la misma máquina.

    python ejecutar_todo.py                    # todo, y reescribe SALIDA.md
    python ejecutar_todo.py parte3 parte5/02   # solo eso, por pantalla (no toca SALIDA.md)
    python ejecutar_todo.py parte3 --guardar   # solo eso, y reescribe en SALIDA.md solo sus secciones

Lo que crea (todo con el prefijo gl-crg-, y nada más):
  imagen gl-crg-constructor:1 · volumen gl-crg-cache (crates, módulos de Go y compilaciones; se reutiliza).
El contenedor corre con --rm. No se usa ningún prune: para limpiar, `docker volume rm gl-crg-cache`.
Mientras corre toma el candado de la máquina (`_logs/banco.lock` (en la raíz del repo), si existe esa carpeta), porque
algunas lecciones miden memoria y tiempo y no deben correr a la vez que otro banco.
"""
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
IMAGEN = "gl-crg-constructor:1"
CACHE = "gl-crg-cache"
LOGS = Path(__file__).resolve().parent.parent / "_logs"
TITULO = "Go y Rust juntos: cgo, FFI y WebAssembly"


@contextmanager
def candado():
    lock = LOGS / "banco.lock"
    if not LOGS.is_dir():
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
    try:
        yield
    finally:
        for f in lock.glob("*"):
            f.unlink(missing_ok=True)
        lock.rmdir()


def leer_secciones():
    """Las lecciones que ya hay en SALIDA.md: {carpeta: [líneas de su sección]}."""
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
    if subprocess.run(["docker", "image", "inspect", IMAGEN], capture_output=True).returncode != 0:
        print(f"  construyendo {IMAGEN} ...")
        subprocess.run(["docker", "build", "-t", IMAGEN, str(AQUI / "docker")], check=True)
    with candado():
        r = subprocess.run(["docker", "run", "--rm", "--cpus", "4", "--memory", "6g",
                            "-v", f"{AQUI}:/src:ro", "-v", f"{CACHE}:/cache",
                            IMAGEN, "bash", "/src/correr.sh", *args],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=5400)
    salida = r.stdout + r.stderr
    if args and not guardar:
        print(salida)
        return 0
    bloques, versiones, actual, fallos = [], [], None, 0
    for linea in salida.splitlines():
        if linea.startswith("@@VERSIONES"):
            actual = versiones
        elif linea.startswith("@@INICIO "):
            actual = []
            bloques.append([linea.split(" ", 1)[1], actual, None])
        elif linea.startswith("@@FIN "):
            codigo = int(linea.split()[2])
            fallos += codigo != 0
            bloques[-1][2] = codigo
            print(f"  {bloques[-1][0]} ... " + ("ok" if codigo == 0 else f"FALLO ({codigo})"))
            actual = None
        elif actual is not None:
            actual.append(linea)
    sello = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    # Con argumentos y --guardar, solo se reescriben las secciones de esas lecciones: las demás se quedan como
    # estaban (y con su fecha), para que las cifras que ya citan los builders de otras partes no cambien.
    secciones = leer_secciones() if args else {}
    for d, lineas, codigo in bloques:
        secciones[d] = ["", f"`bash {d}/demo.sh` · código de salida `{codigo}` · {sello}", "",
                        "```", "\n".join(lineas).strip("\n"), "```", ""]
    partes = [f"# SALIDA — {TITULO}", "",
              "> Generado por `ejecutar_todo.py`. **No se escribe a mano.** Los errores de compilación son a propósito:",
              "> cada lección enseña qué dice el compilador. «codigo de salida 101» = cargo no compiló o el programa",
              "> de Rust entró en pánico; «codigo de salida 1» de go run = no compiló o el programa terminó con error.",
              "> Cada lección lleva la fecha en que se ejecutó por última vez.", "",
              f"- última ejecución: `{sello}`", *[f"- `{v}`" for v in versiones], ""]
    for d in sorted(secciones):
        partes += [f"## {d}", *secciones[d]]
    (AQUI / "SALIDA.md").write_text("\n".join(partes).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print(f"\n  -> SALIDA.md: {len(bloques)} lecciones ejecutadas, {fallos} fallos, {len(secciones)} en total")
    return 1 if fallos or r.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
