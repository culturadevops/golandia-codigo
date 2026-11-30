# -*- coding: utf-8 -*-
"""pruebas_gxc_fz_cpustat.py — 1006: la salida REAL de cpu.stat del contenedor (para la escena «¿Me frena la cuota?»).
http.zig con 2 hilos (WORKERS=1 HILOS=2) y --cpus 2, cpu.stat leído antes y después de 5 s de wrk (c=64). La imagen es
FROM scratch (sin cat): cpu.stat se lee desde un busybox con el cgroup del host montado, como muestreo.py.
Con el candado. Añade la sección 3 a recursos/pruebas-gxc-fasthttp-httpzig/DIAG.md.
"""
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gxc_comun as K  # noqa: E402
import pruebas_gxc_http as H  # noqa: E402
import pruebas_gxc_fasthttp_httpzig as F  # noqa: E402
import muestreo as MU  # noqa: E402


def cpu_stat():
    cid = subprocess.run(["docker", "inspect", "-f", "{{.Id}}", H.SRV], capture_output=True, text=True).stdout.strip()
    sh = (f'for d in /cg/docker/{cid} /cg/system.slice/docker-{cid}.scope; do [ -d "$d" ] && cat "$d/cpu.stat"; done')
    r = subprocess.run(["docker", "run", "--rm", "--ulimit", "core=1", "--name", f"{K.P}-cpustat", "--cgroupns=host",
                        "-v", "/sys/fs/cgroup:/cg:ro", MU.IMAGEN, "sh", "-c", sh],
                       capture_output=True, text=True, timeout=60, env=MU._sin_conversion_de_rutas())
    return r.stdout.strip()


def main():
    img, env, _ = F.VARIANTES["httpz-1w2h"]
    with K.candado("1006 cpu.stat"):
        H.red()
        H.arrancar(img, env)
        antes = cpu_stat()
        w = H.wrk("/usuarios/42", 64, 5)
        despues = cpu_stat()
        K.rm(H.SRV)
        H.quitar_red()
    txt = ["", "## 3 · cpu.stat del contenedor, antes y después de 5 s de carga (httpz-1w2h, --cpus 2, c=64)", "",
           f"> {datetime.now():%Y-%m-%d %H:%M}, con el candado. `cat /sys/fs/cgroup/cpu.stat` del cgroup del servidor (leído desde "
           f"un busybox, la imagen es FROM scratch). wrk: {w['rps']:.0f} pet/s, p99 {w['p99']:.2f} ms.", "",
           "### antes", "```", antes, "```", "### después", "```", despues, "```"]
    with open(F.BASE / "DIAG.md", "a", encoding="utf-8") as f:
        f.write("\n".join(txt) + "\n")
    print("\n".join(txt))


if __name__ == "__main__":
    main()
