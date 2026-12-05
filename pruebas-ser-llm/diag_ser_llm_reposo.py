# -*- coding: utf-8 -*-
"""diag_ser_llm_reposo.py — golandia 1021. En las corridas, la «CPU por respuesta» de mistral.rs (23,8 s) pasa del techo posible
de la petición (4 núcleos × 3,3 s ≈ 13 s): la ventana del muestreo incluye arrancar el contenedor del cliente. ¿Gasta CPU sin
hacer nada? Con la configuración de las corridas (cpuset 0-3, 4 hilos), para cada servidor:

  1. cargado y calentado, 10 s en reposo: CPU media y máxima del contenedor (muestreo cada 0,5 s);
  2. una pregunta corta (128 tokens) con la serie de CPU guardada: CPU media en las muestras con CPU > 5 %;
  3. otros 10 s en reposo después.

    python investigacion/ser_candado.py "llm reposo" -- python investigacion/diag_ser_llm_reposo.py → recursos/pruebas-ser-llm/SALIDA-diag-reposo.md
"""
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_llm as S  # noqa: E402
from muestreo import Muestreo  # noqa: E402

K = S.K


def main():
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h")
    out = K.Salida(S.BASE / "SALIDA-diag-reposo.md")
    out.w("# ¿Cuánta CPU gasta cada servidor sin hacer nada?\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo: ninguno. Regenerable con "
          f"`python investigacion/diag_ser_llm_reposo.py`. cpuset 0-3 (techo 400 %), 4 hilos. Ajenos: {K.ajenos() or 'ninguno'}; "
          f"CPU de Windows: {K.cpu_windows()}.\n")
    out.w("| servidor | reposo antes: CPU media % | máx % | petición corta: s | CPU media % con carga | CPU-s en la ventana | "
          "reposo después: CPU media % | hilos |")
    out.w("|---|---:|---:|---:|---:|---:|---:|---:|")
    K.sh(["docker", "network", "create", "--subnet", "10.90.21.0/24", S.RED], timeout=60)
    sink = K.Salida(S.BASE / "_diag-reposo-arranque.md")
    try:
        for h in ("ollama", "mistralrs"):
            S.arrancar(h, sink)
            n = S.SRV[h]["nombre"]
            S.cliente(h, "corto")
            time.sleep(3)
            with Muestreo(n) as m1:
                time.sleep(10)
            with Muestreo(n) as m2:
                (r,), _ = S.cliente(h, "corto")
            with Muestreo(n) as m3:
                time.sleep(10)
            a, c = m1.resumen(), m3.resumen()
            ser = [x["cpu_pct"] for x in m2.serie() if x["cpu_pct"] is not None and x["cpu_pct"] > 5]
            cw = (m2.crudo[-1][1] - m2.crudo[0][1]) / 1e6
            out.w(f"| {h} | {a['cpu_media']} | {a['cpu_max']} | {r['total_s']} | "
                  f"{round(sum(ser) / len(ser), 1) if ser else '—'} | {cw:.2f} | {c['cpu_media']} | {a['hilos_max']} |")
            m2.guardar(S.BASE / f"_serie-reposo-{h}.json")
            K.rm(n)
    finally:
        for h in S.SRV:
            K.rm(S.SRV[h]["nombre"])
        K.rm("gl-ser-llm-cli")
        K.sh(["docker", "network", "rm", S.RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}.")


if __name__ == "__main__":
    main()
