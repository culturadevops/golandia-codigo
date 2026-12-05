# -*- coding: utf-8 -*-
"""diag_ser_llm_hilos.py — golandia 1021. En la prueba de humo, con --cpuset-cpus 0-3 los dos servidores generan absurdamente
lento (mistral.rs ~2,4 tokens/s; Ollama 0,09) y la carga de la máquina virtual de Docker sube a ~17-20 con 4 CPU. Sospecha: los
dos ven 24 CPU en /proc/cpuinfo, lanzan más hilos que CPU tienen, y los hilos de cálculo se esperan entre sí.

Cada configuración: arrancar, una petición de calentamiento, y 3 peticiones del prompt corto con 64 tokens (mediana); hilos del
sistema de todos los procesos del contenedor durante la generación. → recursos/pruebas-ser-llm/SALIDA-diag-hilos.md

    python investigacion/ser_candado.py "llm hilos" -- python investigacion/diag_ser_llm_hilos.py
"""
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_llm as S  # noqa: E402

K = S.K
S.MAXTOK = 64
CPUSET = ["--cpuset-cpus", "0-3", "--memory", "4g"]
CPUS4 = ["--cpus", "4", "--memory", "4g"]
# Sin «cpuset 0-3, hilos de fábrica»: ya medido en SALIDA-humo.md (0,09 y 2,35 tok/s) y en SALIDA-diag-hilos-2-cortado.md.
CONF = [
    ("ollama", "cpuset 0-3, num_thread 4", CPUSET, [], {"num_thread": 4}),
    ("ollama", "--cpus 4, hilos de fábrica", CPUS4, [], {}),
    ("mistralrs", "cpuset 0-3, RAYON_NUM_THREADS=4", CPUSET, ["-e", "RAYON_NUM_THREADS=4"], {}),
    ("mistralrs", "--cpus 4, hilos de fábrica", CPUS4, [], {}),
]


def hilos(nombre):
    r = K.sh(["docker", "exec", nombre, "sh", "-c",
              "for f in /proc/[0-9]*/status; do awk '/^Name:/{n=$2} /^Threads:/{print n, $2}' $f; done"])
    return " · ".join(sorted(set(r.stdout.split("\n")) - {""}))


def main():
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h")
    out = K.Salida(S.BASE / "SALIDA-diag-hilos.md")
    out.w("# ¿Cuántos hilos y a qué velocidad? (prompt corto, 64 tokens, mediana de 3)\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo: ninguno. Regenerable con "
          f"`python investigacion/diag_ser_llm_hilos.py`. Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.21.0/24", S.RED], timeout=60)
    base_args = {h: list(S.SRV[h]["args"]) for h in S.SRV}
    try:
        out.w("| servidor | configuración | tokens/s generando | primer token ms | tokens de prompt | hilos durante la generación |")
        out.w("|---|---|---:|---:|---:|---|")
        for h, nom, lim, env, opc in CONF:
            S.LIM = lim
            S.SRV[h]["args"] = base_args[h] + env
            S.SRV[h]["opciones"] = opc
            sink = K.Salida(S.BASE / "_diag-hilos-arranque.md")
            S.MAXTOK = 4
            try:
                S.arrancar(h, sink)
            except SystemExit:
                out.w(f"| {h} | {nom} | no respondió en 600 s (4 tokens) | — | — | {hilos(S.SRV[h]['nombre'])} |")
                K.rm(S.SRV[h]["nombre"])
                continue
            finally:
                S.MAXTOK = 64
            vistos = []
            th = threading.Thread(target=lambda: (time.sleep(2), vistos.append(hilos(S.SRV[h]["nombre"]))))
            th.start()
            R = [S.cliente(h, "corto")[0][0] for _ in range(3)]
            th.join()
            med = lambda k: K.mediana([x[k] for x in R])  # noqa: E731
            out.w(f"| {h} | {nom} | {med('gen_tok_s'):.2f} | {med('ttft_ms'):.0f} | {R[0]['prompt_tokens']} | {vistos[0] if vistos else '?'} |")
            K.rm(S.SRV[h]["nombre"])
    finally:
        for h in S.SRV:
            K.rm(S.SRV[h]["nombre"])
        K.rm("gl-ser-llm-cli")
        K.sh(["docker", "network", "rm", S.RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}.")


if __name__ == "__main__":
    main()
