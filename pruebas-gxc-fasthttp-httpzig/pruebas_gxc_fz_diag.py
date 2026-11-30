# -*- coding: utf-8 -*-
"""pruebas_gxc_fz_diag.py — diagnóstico del 1006 (fasthttp contra http.zig), con el candado.

1. ¿La cola larga de http.zig (p99 de 22-60 ms con p50 de 0,1 ms) es la cuota de CPU? Las mismas variantes con
   --cpus 2 (cuota CFS, como el banco) y con --cpuset-cpus 2,3 (dos núcleos fijos, sin cuota), c=64, 10 s, y las
   «frenadas» (nr_throttled del cgroup) de cada carga. Igual que la revancha 847.
2. ¿Qué responde cada servidor a una petición con Connection: close? (cabeceras crudas con curl -v).

    python investigacion/pruebas_gxc_fz_diag.py → recursos/pruebas-gxc-fasthttp-httpzig/DIAG.md
"""
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gxc_comun as K  # noqa: E402
import pruebas_gxc_http as H  # noqa: E402
import pruebas_gxc_fasthttp_httpzig as F  # noqa: E402
import muestreo as MU  # noqa: E402

VARS = ["fasthttp", "httpz", "httpz-1w2h", "nethttp"]


def main():
    out = K.Salida(F.BASE / "DIAG.md")
    with K.candado("fasthttp-httpzig diagnóstico"):
        out.w("# Diagnóstico del 1006: cuota de CPU y Connection: close\n")
        out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, con el candado. GET /usuarios/42, c=64, 10 s, wrk -t6 (6 CPU). "
              f"«frenadas» = nr_throttled del cgroup del servidor durante la carga (periodos de 100 ms en que la cuota lo paró).\n")
        H.red()
        out.w("## 1 · --cpus 2 (cuota) contra --cpuset-cpus 2,3 (dos núcleos, sin cuota)\n")
        out.w("| variante | límite | pet/s | p50 ms | p99 ms | CPU media % | frenadas | hilos |")
        out.w("|---|---|---:|---:|---:|---:|---:|---:|")
        for v in VARS:
            img, env, _ = F.VARIANTES[v]
            for nombre, extra in (("--cpus 2", []), ("--cpuset-cpus 2,3", ["--cpuset-cpus", "2,3"])):
                if extra:
                    # sin --cpus: se arranca a mano con cpuset en vez de cuota
                    K.rm(H.SRV)
                    a = ["docker", "run", "-d", "--name", H.SRV, "--network", H.RED, "--ip", H.IP_S, "--cpuset-cpus", "2,3",
                         "--memory", "1g", "--memory-swap", "1g"]
                    for k2, x in env.items():
                        a += ["-e", f"{k2}={x}"]
                    K.sh(a + [img], timeout=120, check=True)
                    time.sleep(1.5)
                else:
                    H.arrancar(img, env)
                H.wrk("/usuarios/42", 64, 3)
                w, r, cuadra, _ = F.medir(v, "c64", 64, False, 10)
                out.w(f"| {v} | {nombre} | {w['rps']:.0f} | {w['p50']:.2f} | {w['p99']:.2f} | {r['cpu_media']} | {r['frenadas']} | "
                      f"{r['hilos_max']} |{'' if cuadra else ' ⛔ no cuadra'}")
                K.rm(H.SRV)
        out.w("\n## 2 · Cabeceras de la respuesta a una petición con Connection: close (curl -v)\n")
        for v in VARS:
            img, env, _ = F.VARIANTES[v]
            H.arrancar(img, env)
            r = subprocess.run(["docker", "run", "--rm", "--ulimit", "core=1", "--name", f"{K.P}-curl", "--network", H.RED,
                                H.CURL_IMG, "-sv", "-o", "/dev/null", "-H", "Connection: close", f"http://{H.IP_S}:8080/usuarios/42"],
                               capture_output=True, text=True, timeout=60, env=MU._sin_conversion_de_rutas())
            lineas = [l for l in r.stderr.splitlines() if l.startswith(("<", "* Closing", "* shutting", "* Connection"))]
            out.w(f"### {v}\n```\n" + "\n".join(lineas) + "\n```")
            K.rm(H.SRV)
        H.quitar_red()
        out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}.")


if __name__ == "__main__":
    main()
