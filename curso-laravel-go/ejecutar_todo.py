# -*- coding: utf-8 -*-
"""Corre todas las lecciones del Curso de Laravel Go en Docker y regenera SALIDA.md.

La regla de la casa: nada de lo que sale en el vídeo se escribe a mano. Sale de aquí.
Solo hace falta Docker y Python 3.10+. Go, Node, Git y el CLI de Laravel van dentro de la imagen
gl-clg-constructor (docker/Dockerfile); PostgreSQL 18.6 va en otro contenedor, gl-clg-pg.

    python ejecutar_todo.py                    # todo, y reescribe SALIDA.md
    python ejecutar_todo.py parte3 parte5/02   # solo eso, por pantalla (no toca SALIDA.md)

Lo que crea y lo que borra (todo con el prefijo gl-clg-, y todo por su nombre):
  imagen gl-clg-constructor:1 · red gl-clg · contenedores gl-clg-pg y gl-clg-curso (con --rm)
  la parte 6 además construye la imagen gl-clg-inventario:1 y levanta gl-clg-app (y la para).
Postgres corre con --rm: al pararlo, Docker borra su volumen anónimo. No se usa ningún prune.
"""
import io
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
IMAGEN = "gl-clg-constructor:1"
POSTGRES = "postgres:18.6"
RED = "gl-clg"
OCULTAR = [  # lo que nunca debe llegar a SALIDA.md tal cual
    (re.compile(r"base64:[A-Za-z0-9+/=]{20,}"), "base64:(oculta)"),
]


def docker(*args, check=True, **kw):
    return subprocess.run(["docker", *args], check=check, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kw)


def preparar():
    if docker("image", "inspect", IMAGEN, check=False).returncode != 0:
        print(f"  construyendo {IMAGEN} ...")
        subprocess.run(["docker", "build", "-t", IMAGEN, str(AQUI / "docker")], check=True)
    if docker("network", "inspect", RED, check=False).returncode != 0:
        docker("network", "create", "--subnet", "10.90.31.0/24", RED)  # las subredes por defecto ya están agotadas en esta máquina
    docker("rm", "-f", "gl-clg-pg", "gl-clg-curso", "gl-clg-app", check=False)
    docker("run", "-d", "--rm", "--name", "gl-clg-pg", "--network", RED,
           "-e", "POSTGRES_PASSWORD=postgres", "-e", "POSTGRES_DB=inventario", POSTGRES)
    for _ in range(120):
        if docker("exec", "gl-clg-pg", "pg_isready", "-U", "postgres", "-d", "inventario", check=False).returncode == 0:
            time.sleep(2)
            return
        time.sleep(0.5)
    raise SystemExit("Postgres no arrancó")


def recoger():
    docker("rm", "-f", "gl-clg-app", check=False)
    docker("stop", "gl-clg-pg", check=False)  # --rm: se lleva su volumen anónimo


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    preparar()
    try:
        r = subprocess.run(["docker", "run", "--rm", "--name", "gl-clg-curso", "--network", RED,
                            "-v", f"{AQUI}:/src:ro", "-v", "//var/run/docker.sock:/var/run/docker.sock",
                            IMAGEN, "bash", "/src/correr.sh", *args],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3600)
    finally:
        recoger()
    salida = r.stdout + r.stderr
    for patron, cambio in OCULTAR:
        salida = patron.sub(cambio, salida)
    if args:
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
    partes = ["# SALIDA — Curso de Laravel Go (go.laravel.com v0.2.0)", "",
              "> Generado por `ejecutar_todo.py`. **No se escribe a mano.** Cada lección corre sobre la app que dejó",
              "> la anterior. Las claves (`APP_KEY`) salen como `base64:(oculta)`.", "",
              f"- fecha: `{sello}`", *[f"- `{v}`" for v in versiones], ""]
    for d, lineas, codigo in bloques:
        partes += [f"## {d}", "", f"`bash {d}/demo.sh` · código de salida `{codigo}`", "",
                   "```", "\n".join(lineas).strip("\n"), "```", ""]
    (AQUI / "SALIDA.md").write_text("\n".join(partes), encoding="utf-8", newline="\n")
    print(f"\n  -> SALIDA.md regenerado ({len(bloques)} lecciones, {fallos} fallos)")
    return 1 if fallos or r.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
