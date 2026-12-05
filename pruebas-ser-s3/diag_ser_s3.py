# -*- coding: utf-8 -*-
"""diag_ser_s3.py — golandia 1018. En la corrida 1 MinIO escribió más lento que Garage y leyó más rápido. ¿Es por sincronizar a
disco? (Garage documenta metadata_fsync = false y data_fsync = false por defecto.)

A · strace -c (contenedor auxiliar con --pid=container:<servidor>) mientras el cliente sube 200 objetos de 1 MiB: cuántas
    llamadas fsync / fdatasync / sync_file_range hace cada servidor. strace frena al servidor: aquí solo cuentan las llamadas.
B · Sin strace, en la misma sesión: subir chicos, medianos y grande, 3 veces, con MinIO, Garage por defecto y Garage con
    metadata_fsync = true y data_fsync = true (garage/garage-fsync.toml).

    python investigacion/ser_candado.py "s3 diag" -- python investigacion/diag_ser_s3.py → recursos/pruebas-ser-s3/SALIDA-diag.md
"""
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_s3 as S  # noqa: E402

K = S.K
TOML = S.SRV["garage"]["args"][1]


def preparar(h, out):
    S.arrancar("garage" if h.startswith("garage") else "minio", out)
    if h.startswith("garage"):
        return S.preparar_garage(out)
    S.cliente("minio", "banco", "banco-gl-ser-1018", "bucket", 0)
    return "banco", "banco-gl-ser-1018"


def strace(h, ak, sk, out):
    srv = "garage" if h.startswith("garage") else "minio"
    nom = "gl-ser-s3-strace"
    K.rm(nom)
    p = subprocess.Popen(["docker", "run", "--rm", "--name", nom, f"--pid=container:{S.SRV[srv]['nombre']}", "--cap-add",
                          "SYS_PTRACE", "gl-ser-1016-prompt:1", "strace", "-f", "-c", "-p", "1"],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    time.sleep(3)
    r = S.cliente(srv, ak, sk, "medianos-put", 91)
    subprocess.run(["docker", "kill", "-s", "INT", nom], capture_output=True)
    txt = p.communicate(timeout=120)[0]
    out.w(f"\n### A · {h}: strace -c durante 200 PUT de 1 MiB (resultado del cliente: {r['s']:.2f} s, {r['errores']} errores)\n")
    out.w("```")
    for l in txt.splitlines():
        if any(x in l for x in ("% time", "------", "fsync", "fdatasync", "sync_file_range", "msync", "pwrite", "write",
                                "openat", "total")):
            out.w(l)
    out.w("```")


QUE = sys.argv[1:] or ["minio", "garage", "garage-fsync"]
SALIDA = "SALIDA-diag.md" if not sys.argv[1:] else "SALIDA-diag-" + "-".join(sys.argv[1:]) + ".md"


def main():
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h")
    out = K.Salida(S.BASE / SALIDA)
    out.w("# MinIO contra Garage · diagnóstico de escritura (fsync)\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado, producir vivo: {K.producir_vivo() or 'ninguno'}. Mismas imágenes, "
          f"mismos límites y mismo cliente que la corrida.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.18.0/24", S.RED], timeout=60)
    B = {}
    try:
        for h in QUE:
            out.w(f"\n## {h}\n")
            if h == "garage-fsync":
                S.SRV["garage"]["args"][1] = TOML.replace("garage.toml", "garage-fsync.toml", 1)  # solo el del host: el destino sigue siendo /etc/garage.toml
            ak, sk = preparar(h, out)
            srv = "garage" if h.startswith("garage") else "minio"
            if h != "garage-fsync":
                strace(h, ak, sk, out)
            out.w(f"\n### B · {h}: subir, 3 veces\n")
            out.w("| rep | fase | s | obj/s | MiB/s | errores |")
            out.w("|---|---|---:|---:|---:|---:|")
            for rep in range(1, 4):
                for f in ("chicos-put", "medianos-put", "grande-put"):
                    r = S.cliente(srv, ak, sk, f, 100 + rep)
                    B[(h, f, rep)] = r
                    out.w(f"| {rep} | {f} | {r['s']:.3f} | {r.get('ops_s', '')} | {r.get('mib_s', '')} | {r.get('errores', 0)} |")
            K.rm(S.SRV[srv]["nombre"])
    finally:
        S.SRV["garage"]["args"][1] = TOML
        for x in ("gl-ser-s3-minio", "gl-ser-s3-garage", "gl-ser-s3-cli", "gl-ser-s3-strace"):
            K.rm(x)
    out.w("\n## B · resumen (mediana de 3)\n")
    out.w("| fase | MinIO | Garage por defecto | Garage con fsync | unidad |")
    out.w("|---|---:|---:|---:|---|")
    for f in ("chicos-put", "medianos-put", "grande-put"):
        c = "ops_s" if f == "chicos-put" else "mib_s"
        v = [K.mediana([B[(h, f, r)][c] for r in range(1, 4)]) if (h, f, 1) in B else "—" for h in ("minio", "garage", "garage-fsync")]
        out.w(f"| {f} | {v[0]} | {v[1]} | {v[2]} | {c.replace('_', '/')} |")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo: {K.producir_vivo() or 'ninguno'}.")


if __name__ == "__main__":
    main()
