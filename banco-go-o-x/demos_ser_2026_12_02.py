# -*- coding: utf-8 -*-
"""demos_ser_2026_12_02.py — demos cortas (no son medidas de rendimiento) de la tanda «¿Go o X?» del 2026-12-02, sobre las
imágenes que dejó pruebas_go_vs_x_2026_12_02.py. Cada `docker run` con --rm, --ulimit core=1, nombre gl-ser-… y tiempo máximo.

    python investigacion/demos_ser_2026_12_02.py clojure|fsharp|v   → recursos/pruebas-go-vs-<x>/SALIDA-demos.md
"""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402

K.P = "gl-ser"

DEMOS = {
    "clojure": ("pruebas-go-vs-clojure", [
        ("Qué recolector elige la JVM con 2 CPU y 1 GiB (sin opciones)",
         ["--cpus", "2", "--memory", "1g", "--entrypoint", "bash", "gl-ser-1013-clojure:1", "-c",
          "java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E ' Use(Serial|G1|Parallel|Z)GC |MaxHeapSize|ActiveProcessorCount'"]),
        ("Lo mismo con JAVA_TOOL_OPTIONS=-XX:+UseG1GC",
         ["--cpus", "2", "--memory", "1g", "-e", "JAVA_TOOL_OPTIONS=-XX:+UseG1GC", "--entrypoint", "bash", "gl-ser-1013-clojure:1",
          "-c", "java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E ' Use(Serial|G1|Parallel|Z)GC |MaxHeapSize'"]),
        ("Lo mismo con 2 GiB de memoria (para comparar)",
         ["--cpus", "2", "--memory", "2g", "--entrypoint", "bash", "gl-ser-1013-clojure:1", "-c",
          "java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E ' Use(Serial|G1|Parallel|Z)GC |MaxHeapSize'"]),
        ("Cuánto pesa el uberjar y qué lleva dentro",
         ["--entrypoint", "bash", "gl-ser-1013-clojure:1-etapa", "-c",
          "ls -l /servidor.jar | awk '{print $5, $9}'; cd /tmp && jar tf /servidor.jar | awk -F/ '{print $1\"/\"$2}' | "
          "sort | uniq -c | sort -rn | head -6"]),
    ]),
}


def main():
    x = sys.argv[1]
    carpeta, demos = DEMOS[x]
    out = K.Salida(K.REC / carpeta / "SALIDA-demos.md")
    out.w(f"# Demos de «¿Go o {x}?» ({datetime.now():%Y-%m-%d %H:%M})\n")
    out.w(f"> Regenerable con `python investigacion/demos_ser_2026_12_02.py {x}`. No son medidas de rendimiento.\n")
    for i, (titulo, args) in enumerate(demos):
        r = K.sh(["docker", "run", "--name", f"gl-ser-demo-{x}-{i}"] + args, timeout=300)
        out.w(f"## {titulo}\n")
        out.w("```")
        out.w("$ docker run " + " ".join(args))
        out.w((r.stdout + r.stderr).strip())
        out.w("```\n")


if __name__ == "__main__":
    main()
