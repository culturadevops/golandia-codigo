# -*- coding: utf-8 -*-
"""diag_ser_kv.py — golandia 1019. En las corridas, etcd hace la fase mixta (mitad lecturas) igual de lento que la de solo
escrituras, mientras TiKV casi la duplica. Hipótesis: las lecturas de etcd son linealizables de fábrica (ReadIndex) y esperan a
que se apliquen las escrituras pendientes. Prueba: el mismo etcd, la misma carga, alternando lecturas linealizables (de
fábrica) y serializables (clientv3.WithSerializable, sin ReadIndex), 3 veces, en la misma sesión.

    python investigacion/ser_candado.py "kv diag" -- python investigacion/diag_ser_kv.py → recursos/pruebas-ser-kv/SALIDA-diag.md
"""
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_kv as S  # noqa: E402
from muestreo import Muestreo  # noqa: E402

K = S.K
S.CLI = "gl-ser-kv-cliente:2"  # el mismo cliente + la opción -serializable


def main():
    q = K.CANDADO / "quien.txt"
    if not K.CANDADO.is_dir() or "gl-ser" not in q.read_text(encoding="utf-8"):
        raise SystemExit("⛔ sin candado de este agente")
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h: no se mide")
    out = K.Salida(S.BASE / "SALIDA-diag.md")
    out.w("# etcd: ¿por qué la fase mixta no es más rápida que la de escrituras?\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo: ninguno. Regenerable con "
          f"`python investigacion/diag_ser_kv.py`. etcd v3.7.4, 2 CPU y {S.MEM}; cliente {S.CLI}, 4 CPU, 32 a la vez. "
          f"Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.19.0/24", S.RED], timeout=60)
    try:
        S.arrancar("etcd", out)
        r = S.cliente("etcd", "carga")
        out.w(f"- carga de {S.N} claves: {r['ops_s']:.0f} ops/s\n")
        out.w("| rep | fase | lecturas | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s etcd |")
        out.w("|---|---|---|---:|---:|---:|---:|---:|---:|---:|")
        res = {}
        for rep in (1, 2, 3):
            for fase in ("leer", "mixto"):
                for modo in ("linealizable", "serializable"):
                    extra = ["-semilla", str(7 + rep)] + (["-serializable"] if modo == "serializable" else [])
                    m = Muestreo("gl-ser-kv-etcd").iniciar()
                    try:
                        r = S.cliente("etcd", fase, extra)
                    finally:
                        m.parar()
                    cpu = (m.crudo[-1][1] - m.crudo[0][1]) / 1e6 if len(m.crudo) > 1 else 0
                    res.setdefault((fase, modo), []).append((r["ops_s"], r["p50_us"], r["p99_us"]))
                    out.w(f"| {rep} | {fase} | {modo} | {r['s']:.2f} | {r['ops_s']:.0f} | {r['p50_us']:.0f} | "
                          f"{r['p99_us']:.0f} | {r['errores']} | {r['malos']} | {cpu:.2f} |")
                    if r["errores"] or r["malos"]:
                        raise SystemExit(f"⛔ {r}")
        out.w("\n## Mediana de 3\n")
        out.w("| fase | lecturas | ops/s | p50 µs | p99 µs |")
        out.w("|---|---|---:|---:|---:|")
        for (fase, modo), v in res.items():
            out.w(f"| {fase} | {modo} | {K.mediana([x[0] for x in v]):.0f} | {K.mediana([x[1] for x in v]):.0f} | "
                  f"{K.mediana([x[2] for x in v]):.0f} |")
    finally:
        for c in ("gl-ser-kv-etcd", "gl-ser-kv-cli"):
            K.rm(c)
        K.sh(["docker", "network", "rm", S.RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
