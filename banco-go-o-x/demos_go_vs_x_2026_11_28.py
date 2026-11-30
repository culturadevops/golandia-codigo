# -*- coding: utf-8 -*-
"""demos_go_vs_x_2026_11_28.py — lo que se enseña en pantalla SIN cronómetro (núcleos que ve cada servidor, hilos, enlazado y
tamaño del binario) para golandia 983 Haskell, 984 D, 985 Nim y 1007 Julia. Usa las imágenes que deja el banco
(pruebas_go_vs_x_2026_11_28.py): gl-gxa-<id>-<k>:1. Todo `docker run` con --rm, --ulimit core=1 y nombre gl-gxa-<id>-demo.

    python investigacion/demos_go_vs_x_2026_11_28.py haskell|d|nim|julia   → recursos/pruebas-go-vs-<x>/SALIDA-demos.md
"""
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

REC = Path(__file__).resolve().parent.parent / "recursos"
DEMOS = {
    "haskell": (983, "pruebas-go-vs-haskell", [("haskell", {}), ("haskell", {"GHCRTS": "-N2"}), ("haskell", {"GHCRTS": "-N"})],
                ["haskell"], "/servidor"),
    "d": (984, "pruebas-go-vs-d", [("d-ldc", {}), ("d-ldc", {"HILOS": "2"}), ("d-dmd", {})], ["d-ldc", "d-dmd"], "/servidor"),
    "nim": (985, "pruebas-go-vs-nim", [("nim", {}), ("nim-defecto", {}), ("nim-mummy", {"HILOS": "2"})],
            ["nim", "nim-defecto", "nim-mummy"], "/servidor"),
    "julia": (1007, "pruebas-go-vs-julia", [("julia", {}), ("julia", {"JULIA_NUM_THREADS": "2"})], [], None),
}


def sh(a, t=120):
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t)
    return (r.stdout + r.stderr).strip()


def main():
    x = sys.argv[1]
    vid, carpeta, arranques, binarios, ruta = DEMOS[x]
    nombre = f"gl-gxa-{vid}-demo"
    out = [f"# SALIDA-demos — golandia {vid} ({x}), sin cronómetro\n",
           f"> {datetime.now():%Y-%m-%d %H:%M}. Regenerable con `python investigacion/demos_go_vs_x_2026_11_28.py {x}`. "
           "Imágenes del banco (gl-gxa-<id>-<k>:1).\n", "## Lo que dice cada servidor al arrancar (contenedor con --cpus 2)\n"]
    for k, env in arranques:
        sh(["docker", "rm", "-f", nombre])
        e = [y for kv in env.items() for y in ("-e", f"{kv[0]}={kv[1]}")]
        sh(["docker", "run", "-d", "--rm", "--ulimit", "core=1", "--name", nombre, "--cpus", "2", "--memory", "1g"] + e
           + [f"gl-gxa-{vid}-{k}:1"])
        time.sleep(6)
        log = [l for l in sh(["docker", "logs", nombre]).splitlines() if "LISTO_EN_MS" in l]
        sh(["docker", "rm", "-f", nombre])
        envs = " ".join(f"-e {a}={b}" for a, b in env.items())
        out += ["```", f"$ docker run --cpus 2 {envs} gl-gxa-{vid}-{k}".replace("  ", " "), *(log or ["(sin línea LISTO)"]), "```", ""]
    if binarios:
        out.append("## El binario: con qué se enlaza y cuánto pesa\n")
        for k in binarios:
            img = f"gl-gxa-{vid}-{k}:1"
            out += ["```", f"$ ldd {ruta}   # {k}",
                    sh(["docker", "run", "--rm", "--ulimit", "core=1", "--name", nombre, "--entrypoint", "ldd", img, ruta]),
                    f"$ stat -c %s {ruta}",
                    sh(["docker", "run", "--rm", "--ulimit", "core=1", "--name", nombre, "--entrypoint", "stat", img, "-c", "%s",
                        ruta]), "```", ""]
    if x == "julia":
        img = f"gl-gxa-{vid}-julia:1"
        out += ["## Julia: hilos de cada grupo (default / interactive) y núcleos que ve\n",
                "HTTP.jl atiende cada conexión con `Threads.@spawn :interactive` (src/HTTP.jl, macro `_spawn_interactive`).\n"]
        expr = ('println(Threads.nthreads(:default), " default · ", Threads.nthreads(:interactive), " interactive · ", '
                'Sys.CPU_THREADS, " núcleos")')
        for hilos in ["", "2", "1,2"]:
            e = ["-e", f"JULIA_NUM_THREADS={hilos}"] if hilos else []
            pre = f"-e JULIA_NUM_THREADS={hilos} " if hilos else ""
            out += ["```", f"$ docker run --cpus 2 {pre}julia -e '{expr}'",
                    sh(["docker", "run", "--rm", "--ulimit", "core=1", "--name", nombre, "--cpus", "2"] + e
                       + ["--entrypoint", "julia", img, "-e", expr]), "```", ""]
    (REC / carpeta / "SALIDA-demos.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
