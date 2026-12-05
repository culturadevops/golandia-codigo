# -*- coding: utf-8 -*-
"""pruebas_ser_s3.py — golandia 1018, «MinIO (Go) contra Garage (Rust)». Serie «Go contra Rust: herramientas populares, lo medí».

MinIO: la edición comunitaria ya no publica binarios ni imágenes; se compila su última release (RELEASE.2025-10-15T17-29-55Z)
desde el código (recursos/pruebas-ser-s3/minio/Dockerfile, FROM scratch). Garage v2.6.0: la imagen oficial dxflrs/garage (FROM
scratch), con la configuración del quick-start (un nodo, LMDB). Cada servidor con --cpus 2 --memory 1g; el MISMO cliente boto3
(gl-ser-1018-cliente:1, --cpus 4 --memory 2g, 4 procesos × 8 hilos) hace, 3 veces: 4.000 objetos de 4 KiB (subir, bajar y
comprobar byte a byte, listar, borrar), 200 de 1 MiB (subir y bajar) y uno de 256 MiB en partes de 16 MiB. Muestreo del
servidor en cada fase (memoria máxima y segundos de CPU). Al final, los dos deben tener el mismo listado (claves y tamaños): si
no, se para. Corrida impar: MinIO primero; par: Garage primero.

    python investigacion/ser_candado.py "s3 1" -- python investigacion/pruebas_ser_s3.py 1
        → recursos/pruebas-ser-s3/SALIDA-corrida-1.md
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402
from muestreo import Muestreo  # noqa: E402

K.P = "gl-ser"
BASE = K.REC / "pruebas-ser-s3"
RED = "gl-ser-s3"
CLI = "gl-ser-1018-cliente:1"
FASES = ["chicos-put", "chicos-get", "chicos-list", "medianos-put", "medianos-get", "grande-put", "grande-get", "chicos-del"]
REPS = 3

SRV = {
    "minio": {"img": "gl-ser-1018-minio:1", "nombre": "gl-ser-s3-minio", "puerto": 9000, "pub": 9311, "datos": "/data",
              "args": ["-e", "MINIO_ROOT_USER=banco", "-e", "MINIO_ROOT_PASSWORD=banco-gl-ser-1018"],
              "cmd": ["server", "/data", "--address", ":9000"], "region": "us-east-1"},
    "garage": {"img": "dxflrs/garage:v2.6.0", "nombre": "gl-ser-s3-garage", "puerto": 3900, "pub": 9312, "datos": "/var/lib/garage",
               "args": ["-v", str(BASE / "garage" / "garage.toml") + ":/etc/garage.toml:ro"], "cmd": [], "region": "garage"},
}


def arrancar(h, out):
    s = SRV[h]
    K.rm(s["nombre"])
    t0 = time.perf_counter()
    K.sh(["docker", "run", "-d", "--name", s["nombre"], "--network", RED, "--cpus", "2", "--memory", "1g",
          "-p", f"127.0.0.1:{s['pub']}:{s['puerto']}", "-v", s["datos"], *s["args"], s["img"], *s["cmd"]], check=True, timeout=120)
    t_run = time.perf_counter() - t0
    while True:  # «responde» = cualquier respuesta HTTP en el puerto S3 (403 incluido)
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{s['pub']}/", timeout=1)
            break
        except urllib.error.HTTPError:
            break
        except Exception:  # noqa: BLE001
            if time.perf_counter() - t0 > 120:
                raise SystemExit(f"⛔ {h} no respondió en 120 s")
            time.sleep(0.02)
    t_resp = time.perf_counter() - t0
    out.w(f"- {h}: `docker run` volvió en {t_run:.2f} s; el puerto S3 respondió a los **{t_resp:.2f} s**")
    return t_resp


def preparar_garage(out):
    g = SRV["garage"]["nombre"]

    def gx(*a):
        r = K.sh(["docker", "exec", g, "/garage", *a], timeout=60)
        txt = r.stdout.strip()  # los logs (INFO …) van por stderr
        out.w(f"```\n$ garage {' '.join(a)}\n{txt}\n```")
        if r.returncode != 0:
            raise SystemExit(f"⛔ garage {a} rc={r.returncode}\n{r.stderr[-1500:]}")
        return txt
    for _ in range(100):
        r = K.sh(["docker", "exec", g, "/garage", "status"], timeout=60)
        m = re.search(r"^([0-9a-f]{16})\s", r.stdout, re.M)
        if m:
            break
        time.sleep(0.2)
    else:
        raise SystemExit("⛔ garage status sin nodo:\n" + r.stdout + r.stderr)
    t0 = time.perf_counter()
    gx("status")
    gx("layout", "assign", "-z", "dc1", "-c", "10G", m.group(1))
    gx("layout", "apply", "--version", "1")
    txt = gx("key", "create", "banco")
    ak = re.search(r"Key ID:\s*(\S+)", txt).group(1)
    sk = re.search(r"Secret key:\s*(\S+)", txt).group(1)
    gx("bucket", "create", "banco")
    gx("bucket", "allow", "--read", "--write", "--owner", "banco", "--key", "banco")
    out.w(f"\n- Garage: 6 órdenes de preparación (nodo en el layout, llave y bucket) en {time.perf_counter() - t0:.2f} s")
    return ak, sk


def cliente(h, ak, sk, fase, rep):
    s = SRV[h]
    r = K.sh(["docker", "run", "--name", "gl-ser-s3-cli", "--network", RED, "--cpus", "4", "--memory", "2g", CLI,
              "python", "/cliente.py", f"http://{s['nombre']}:{s['puerto']}", ak, sk, s["region"], "banco", fase, str(rep)],
             timeout=900)
    m = re.search(r"^RES (.*)$", r.stdout, re.M)
    if not m:
        raise SystemExit(f"⛔ cliente {h} {fase} {rep} sin resultado:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return json.loads(m.group(1))


def mem_stat(nombre):
    """anon (memoria del proceso) y file (caché de archivos, incluye mmap de LMDB) del cgroup, en MiB. Añadido tras la corrida 1:
    la «memoria» de Muestreo (memory.current − inactive_file) crecía con los datos guardados en los DOS servidores."""
    cid = K.sh(["docker", "inspect", "-f", "{{.Id}}", nombre]).stdout.strip()
    r = K.sh(["docker", "run", "--name", "gl-ser-s3-mem", "--cgroupns=host", "-v", "/sys/fs/cgroup:/cg:ro", "busybox:1.37", "sh",
              "-c", f"cat /cg/docker/{cid}/memory.stat /cg/system.slice/docker-{cid}.scope/memory.stat 2>/dev/null"], timeout=60)
    v = dict(l.split() for l in r.stdout.splitlines() if len(l.split()) == 2)
    return int(v.get("anon", 0)) / 1048576, int(v.get("file", 0)) / 1048576


def cpu_s(mu):
    c = mu.crudo
    return (c[-1][1] - c[0][1]) / 1e6 if len(c) > 1 else 0.0


def medir(h, out):
    out.w(f"\n## {h}\n")
    t_resp = arrancar(h, out)
    if h == "garage":
        ak, sk = preparar_garage(out)
    else:
        ak, sk = "banco", "banco-gl-ser-1018"
        out.w(f"- MinIO: bucket por S3: `{cliente(h, ak, sk, 'bucket', 0)}`")
    time.sleep(5)
    with Muestreo(SRV[h]["nombre"]) as mu:
        time.sleep(3)
    reposo = mu.resumen()["mem_max_mib"]
    out.w(f"- memoria en reposo (tras 5 s, máx. de 3 s): **{reposo:.1f} MiB**\n")
    out.w("| rep | fase | s | obj/s | MiB/s | errores | malos | CPU-s servidor | mem. máx. MiB | anon MiB | caché archivos MiB |")
    out.w("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    res = {}
    for rep in range(1, REPS + 1):
        for f in FASES:
            with Muestreo(SRV[h]["nombre"]) as mu:
                r = cliente(h, ak, sk, f, rep)
            rs = mu.resumen()
            r["cpu_s"], r["mem_max"] = round(cpu_s(mu), 2), rs.get("mem_max_mib")
            r["anon"], r["file"] = mem_stat(SRV[h]["nombre"])
            res[(rep, f)] = r
            if r.get("errores") or r.get("malos") or r.get("igual") is False:
                out.w(f"\n⛔ {h} {f} rep {rep}: {r}")
                raise SystemExit(1)
            out.w(f"| {rep} | {f} | {r['s']:.3f} | {r.get('ops_s', '')} | {r.get('mib_s', '')} | {r.get('errores', 0)} | "
                  f"{r.get('malos', 0)} | {r['cpu_s']:.2f} | {r['mem_max']:.1f} | {r['anon']:.1f} | {r['file']:.1f} |")
    final = cliente(h, ak, sk, "todo-list", 0)
    out.w(f"\n- listado final: {final['objetos']} objetos, {final['bytes']} bytes, huella `{final['huella']}`")
    r = K.sh(["docker", "run", "--name", "gl-ser-s3-du", "--volumes-from", SRV[h]["nombre"], "busybox:1.37", "du", "-sk",
              SRV[h]["datos"]], timeout=120)
    du = int(r.stdout.split()[0])
    out.w(f"- disco usado en {SRV[h]['datos']}: **{du / 1024:.1f} MiB** (los datos suman {final['bytes'] / 1048576:.1f} MiB)")
    t0 = time.perf_counter()
    K.sh(["docker", "stop", SRV[h]["nombre"]], timeout=120)
    out.w(f"- `docker stop`: {time.perf_counter() - t0:.2f} s")
    return {"t_resp": t_resp, "reposo": reposo, "res": res, "final": final, "du": du}


def main():
    n = int(sys.argv[1])
    q = K.CANDADO / "quien.txt"
    if not K.CANDADO.is_dir() or "gl-ser" not in q.read_text(encoding="utf-8"):
        raise SystemExit("⛔ sin candado de este agente")
    for _ in range(240):
        vivos = K.producir_vivo()
        if not vivos:
            break
        print(f"[renders] producir vivo {vivos}: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h: no se mide")
    out = K.Salida(BASE / f"SALIDA-corrida-{n}.md")
    out.w(f"# MinIO (Go) contra Garage (Rust) · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo al empezar: ninguno. Regenerable con "
          f"`python investigacion/pruebas_ser_s3.py {n}`. Servidor: 2 CPU y 1 GiB; cliente boto3: 4 CPU y 2 GiB, 32 peticiones a la "
          f"vez. Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.18.0/24", RED], timeout=60)  # los pools por defecto están agotados
    out.w("## 0 · Versiones e imágenes\n")
    for h in SRV:
        img = SRV[h]["img"]
        tam = int(K.sh(["docker", "image", "inspect", "--format", "{{.Size}}", img]).stdout.strip())
        ver = K.sh(["docker", "run", "--name", f"gl-ser-s3-ver-{h}", "--entrypoint", "/" + h, img, "--version"]).stdout.strip()
        out.w(f"- {h}: imagen `{img}` **{tam} bytes** ({tam / 1048576:.1f} MiB) · `{ver.splitlines()[0]}`")
    orden = ["minio", "garage"] if n % 2 else ["garage", "minio"]
    out.w(f"\nOrden de esta corrida: {' → '.join(orden)}")
    R = {}
    try:
        for h in orden:
            R[h] = medir(h, out)
    finally:
        for h in SRV:
            K.rm(SRV[h]["nombre"])
        K.rm("gl-ser-s3-cli")
    out.w("\n## Resumen (mediana de 3)\n")
    if R["minio"]["final"]["huella"] != R["garage"]["final"]["huella"]:
        out.w("⛔ los dos NO tienen el mismo listado final: se para.")
        raise SystemExit(1)
    out.w(f"✅ Mismo estado: los dos terminan con {R['minio']['final']['objetos']} objetos y {R['minio']['final']['bytes']} bytes, "
          f"huella `{R['minio']['final']['huella']}`; todos los GET comprobados byte a byte (sha256), 0 errores.\n")
    out.w("| fase | MinIO | Garage | unidad |")
    out.w("|---|---:|---:|---|")
    for f in FASES:
        clave = "mib_s" if f.startswith(("grande", "medianos")) else ("ops_s" if f in ("chicos-put", "chicos-get") else "s")
        v = {h: K.mediana([R[h]["res"][(r, f)][clave] for r in range(1, REPS + 1)]) for h in SRV}
        out.w(f"| {f} | {v['minio']} | {v['garage']} | {clave.replace('_', '/')} |")
    for f in FASES:
        v = {h: K.mediana([R[h]["res"][(r, f)]["cpu_s"] for r in range(1, REPS + 1)]) for h in SRV}
        out.w(f"| {f} · CPU-s servidor | {v['minio']:.2f} | {v['garage']:.2f} | s |")
    mm = {h: max(R[h]["res"][k]["mem_max"] for k in R[h]["res"]) for h in SRV}
    out.w(f"| memoria máx. en toda la corrida | {mm['minio']:.1f} | {mm['garage']:.1f} | MiB |")
    ma = {h: max(R[h]["res"][k]["anon"] for k in R[h]["res"]) for h in SRV}
    out.w(f"| anon máx. (memoria propia, tras cada fase) | {ma['minio']:.1f} | {ma['garage']:.1f} | MiB |")
    out.w(f"| memoria en reposo | {R['minio']['reposo']:.1f} | {R['garage']['reposo']:.1f} | MiB |")
    out.w(f"| arranque hasta responder | {R['minio']['t_resp']:.2f} | {R['garage']['t_resp']:.2f} | s |")
    out.w(f"| disco usado | {R['minio']['du'] / 1024:.1f} | {R['garage']['du'] / 1024:.1f} | MiB |")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
