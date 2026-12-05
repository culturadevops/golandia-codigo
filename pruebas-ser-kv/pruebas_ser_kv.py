# -*- coding: utf-8 -*-
"""pruebas_ser_kv.py — golandia, «etcd (Go) contra TiKV (Rust)». Serie «Go contra Rust: herramientas populares, lo medí».

etcd v3.7.4 (imagen oficial gcr.io/etcd-development/etcd) contra TiKV v8.5.8 (pingcap/tikv), que necesita su PD (pingcap/pd v8.5.8,
escrito en Go). Un nodo de cada uno. etcd y TiKV con --cpus 2 --memory 2g (con 1g TiKV muere por OOM); el PD aparte con --cpus 1 --memory 512m (se informa
también). El MISMO cliente Go (recursos/pruebas-ser-kv/cliente, gl-ser-kv-cliente:1, --cpus 4 --memory 2g, 32 peticiones a la vez)
con los clientes oficiales de cada uno (etcd clientv3, TiKV rawkv): carga de 100.000 claves de 1.000 bytes; luego, 3 veces,
100.000 lecturas al azar (comprobadas byte a byte), 100.000 escrituras al azar y 100.000 mixtas 50/50. Al final «contar» (número de
claves + huella sha256 de claves y valores): debe salir igual en los dos o se para. Corrida impar: etcd primero; par: TiKV primero.

    python investigacion/ser_candado.py "kv 1" -- python investigacion/pruebas_ser_kv.py 1 → recursos/pruebas-ser-kv/SALIDA-corrida-1.md
"""
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402
from muestreo import Muestreo  # noqa: E402

K.P = "gl-ser"
BASE = K.REC / "pruebas-ser-kv"
RED = "gl-ser-kv"
CLI = "gl-ser-kv-cliente:1"
ETCD_IMG = "gcr.io/etcd-development/etcd:v3.7.4"
PD_IMG, TIKV_IMG = "pingcap/pd:v8.5.8", "pingcap/tikv:v8.5.8"
N, OPS, REPS = 100000, 100000, 3
FASES = ["leer", "escribir", "mixto"]
MEM = "2g"  # con 1g TiKV de fábrica muere por OOM (SALIDA-corrida-1-OOM-1g.md y _crudo-diag-tikv-1g.txt): 2g para los dos
NOFILE = ["--ulimit", "nofile=1048576:1048576"]  # TiKV no arranca con menos de 82.920; se da igual a todos


def mem_stat(nombre):
    cid = K.sh(["docker", "inspect", "-f", "{{.Id}}", nombre]).stdout.strip()
    r = K.sh(["docker", "run", "--name", "gl-ser-kv-mem", "--cgroupns=host", "-v", "/sys/fs/cgroup:/cg:ro", "busybox:1.37", "sh",
              "-c", f"cat /cg/docker/{cid}/memory.stat /cg/system.slice/docker-{cid}.scope/memory.stat 2>/dev/null"], timeout=60)
    v = dict(l.split() for l in r.stdout.splitlines() if len(l.split()) == 2)
    return int(v.get("anon", 0)) / 1048576, int(v.get("file", 0)) / 1048576


def cliente(db, fase, extra=(), timeout=900, tolerar=False):
    ep = "gl-ser-kv-etcd:2379" if db == "etcd" else "gl-ser-kv-pd:2379"
    r = K.sh(["docker", "run", "--name", "gl-ser-kv-cli", "--network", RED, "--cpus", "4", "--memory", "2g", CLI, "-db", db,
              "-ep", ep, "-fase", fase, "-n", str(N), "-ops", str(OPS), *extra], timeout=timeout)
    m = re.search(r"^RES (.*)$", r.stdout, re.M)
    if not m:
        if tolerar:
            return None
        raise SystemExit(f"⛔ cliente {db} {fase} sin resultado:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return json.loads(m.group(1))


def arrancar(db, out):
    t0 = time.perf_counter()
    if db == "etcd":
        K.sh(["docker", "run", "-d", "--name", "gl-ser-kv-etcd", "--network", RED, "--cpus", "2", "--memory", MEM, *NOFILE,
              "-v", "/etcd-data", ETCD_IMG, "/usr/local/bin/etcd", "--name", "s1", "--data-dir", "/etcd-data",
              "--listen-client-urls", "http://0.0.0.0:2379", "--advertise-client-urls", "http://gl-ser-kv-etcd:2379",
              "--listen-peer-urls", "http://0.0.0.0:2380", "--initial-advertise-peer-urls", "http://gl-ser-kv-etcd:2380",
              "--initial-cluster", "s1=http://gl-ser-kv-etcd:2380"], check=True, timeout=120)
        cont = ["gl-ser-kv-etcd"]
    else:
        K.sh(["docker", "run", "-d", "--name", "gl-ser-kv-pd", "--network", RED, "--cpus", "1", "--memory", "512m", *NOFILE,
              "-v", "/data", PD_IMG, "--name=pd1", "--data-dir=/data", "--client-urls=http://0.0.0.0:2379",
              "--advertise-client-urls=http://gl-ser-kv-pd:2379", "--peer-urls=http://0.0.0.0:2380",
              "--advertise-peer-urls=http://gl-ser-kv-pd:2380", "--initial-cluster=pd1=http://gl-ser-kv-pd:2380"],
             check=True, timeout=120)
        K.sh(["docker", "run", "-d", "--name", "gl-ser-kv-tikv", "--network", RED, "--cpus", "2", "--memory", MEM, *NOFILE,
              "-v", "/data", TIKV_IMG, "--addr=0.0.0.0:20160", "--advertise-addr=gl-ser-kv-tikv:20160", "--data-dir=/data",
              "--pd=gl-ser-kv-pd:2379"], check=True, timeout=120)
        cont = ["gl-ser-kv-tikv", "gl-ser-kv-pd"]
    intentos = 0
    while True:  # «listo» = el cliente puede recorrer las claves (contar) sin error
        intentos += 1
        r = cliente(db, "contar", timeout=60, tolerar=True)
        if r is not None:
            break
        if time.perf_counter() - t0 > 180:
            logs = K.sh(["docker", "logs", "--tail", "30", cont[0]]).stdout
            raise SystemExit(f"⛔ {db} no quedó listo en 180 s:\n{logs}")
        time.sleep(0.5)
    t = time.perf_counter() - t0
    out.w(f"- {db}: listo para leer y escribir a los **{t:.1f} s** de `docker run` ({intentos} intentos; cada intento "
          f"arranca el contenedor del cliente)")
    return cont, t


def medir(db, out):
    out.w(f"\n## {db}\n")
    cont, t_listo = arrancar(db, out)
    time.sleep(5)
    reposo = {}
    for c in cont:
        reposo[c] = mem_stat(c)
        out.w(f"- en reposo, {c}: anon {reposo[c][0]:.1f} MiB · caché de archivos {reposo[c][1]:.1f} MiB")
    out.w("")
    out.w("| rep | fase | s | ops/s | p50 µs | p99 µs | errores | malos | CPU-s | anon MiB | caché MiB | CPU-s PD | anon PD |")
    out.w("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    res = {}
    plan = [(0, "carga")] + [(rep, f) for rep in range(1, REPS + 1) for f in FASES]
    for rep, f in plan:
        mus = [Muestreo(c).iniciar() for c in cont]
        try:
            r = cliente(db, f, ["-semilla", str(7 + rep)])
        finally:
            for m in mus:
                m.parar()
        cs = [(m.crudo[-1][1] - m.crudo[0][1]) / 1e6 if len(m.crudo) > 1 else 0 for m in mus]
        ms = [mem_stat(c) for c in cont]
        r["cpu_s"], r["anon"], r["file"] = cs[0], ms[0][0], ms[0][1]
        r["cpu_pd"], r["anon_pd"] = (cs[1], ms[1][0]) if len(cont) > 1 else (None, None)
        res[(rep, f)] = r
        vivos = K.sh(["docker", "ps", "--format", "{{.Names}}"]).stdout.split()
        if any(c not in vivos for c in cont):
            out.w(f"\n⛔ {db} {f} rep {rep}: un contenedor del servidor ya no existe (¿OOM?): {cont} · vivos {vivos}")
            raise SystemExit(1)
        if r["errores"] or r["malos"]:
            out.w(f"\n⛔ {db} {f} rep {rep}: {r}")
            raise SystemExit(1)
        pd = f"{r['cpu_pd']:.2f} | {r['anon_pd']:.1f}" if r["cpu_pd"] is not None else "— | —"
        out.w(f"| {rep} | {f} | {r['s']:.2f} | {r['ops_s']:.0f} | {r['p50_us']:.0f} | {r['p99_us']:.0f} | {r['errores']} | "
              f"{r['malos']} | {r['cpu_s']:.2f} | {r['anon']:.1f} | {r['file']:.1f} | {pd} |")
    final = cliente(db, "contar")
    out.w(f"\n- contar: {final['claves']} claves, {final['bytes']} bytes de valores, huella `{final['huella']}` ({final['s']:.2f} s)")
    du = {}
    for c in cont:
        ruta = "/etcd-data" if c.endswith("etcd") else "/data"
        r = K.sh(["docker", "run", "--name", "gl-ser-kv-du", "--volumes-from", c, "busybox:1.37", "sh", "-c",
                  f"du -sk {ruta}; ls -la {ruta}"], timeout=120)
        du[c] = int(r.stdout.split()[0])
        out.w(f"- disco en {c}:{ruta}: **{du[c] / 1024:.1f} MiB**\n```\n{r.stdout.strip()}\n```")
    for c in cont:
        K.rm(c)
    return {"t": t_listo, "reposo": reposo, "res": res, "final": final, "du": du, "cont": cont}


def main():
    n = int(sys.argv[1])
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
    out = K.Salida(BASE / f"SALIDA-corrida-{n}.md")
    out.w(f"# etcd (Go) contra TiKV (Rust) · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo al empezar: ninguno. Regenerable con "
          f"`python investigacion/pruebas_ser_kv.py {n}`. etcd y TiKV: 2 CPU y {MEM}; PD: 1 CPU y 512 MiB; cliente: 4 CPU, 32 a la "
          f"vez. Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.19.0/24", RED], timeout=60)
    out.w("## 0 · Versiones e imágenes\n")
    for img in (ETCD_IMG, PD_IMG, TIKV_IMG, CLI):
        tam = int(K.sh(["docker", "image", "inspect", "--format", "{{.Size}}", img]).stdout.strip())
        out.w(f"- `{img}`: **{tam} bytes** ({tam / 1048576:.1f} MiB)")
    for img, binario in ((ETCD_IMG, "/usr/local/bin/etcd"), (PD_IMG, "/pd-server"), (TIKV_IMG, "/tikv-server")):
        r = K.sh(["docker", "run", "--name", "gl-ser-kv-ver", "--entrypoint", binario, img, "--version"])
        out.w(f"```\n$ {binario} --version\n{(r.stdout + r.stderr).strip()}\n```")
    go_mod = K.sh(["docker", "run", "--name", "gl-ser-kv-ver", "--entrypoint", "cat", CLI, "/go.mod"]).stdout
    out.w("- cliente: " + " · ".join(l.strip() for l in go_mod.splitlines() if "etcd/client/v3 " in l or "tikv/client-go/v2 " in l))
    orden = ["etcd", "tikv"] if n % 2 else ["tikv", "etcd"]
    out.w(f"\nOrden de esta corrida: {' → '.join(orden)}")
    R = {}
    try:
        for db in orden:
            R[db] = medir(db, out)
    finally:
        for c in ("gl-ser-kv-etcd", "gl-ser-kv-tikv", "gl-ser-kv-pd", "gl-ser-kv-cli"):
            K.rm(c)
    out.w("\n## Resumen (mediana de 3)\n")
    if R["etcd"]["final"]["huella"] != R["tikv"]["final"]["huella"]:
        out.w("⛔ los dos NO terminan con las mismas claves y valores: se para.")
        raise SystemExit(1)
    out.w(f"✅ Mismo estado: los dos terminan con {R['etcd']['final']['claves']} claves y la misma huella "
          f"`{R['etcd']['final']['huella']}`; todas las lecturas comprobadas byte a byte, 0 errores.\n")
    out.w("| medida | etcd | TiKV | unidad |")
    out.w("|---|---:|---:|---|")
    c0 = {db: R[db]["res"][(0, "carga")] for db in R}
    out.w(f"| carga 100.000 claves | {c0['etcd']['ops_s']:.0f} | {c0['tikv']['ops_s']:.0f} | ops/s |")
    for f in FASES:
        for campo, u in (("ops_s", "ops/s"), ("p50_us", "µs p50"), ("p99_us", "µs p99"), ("cpu_s", "CPU-s servidor")):
            v = {db: K.mediana([R[db]["res"][(r, f)][campo] for r in range(1, REPS + 1)]) for db in R}
            out.w(f"| {f} | {v['etcd']:.0f} | {v['tikv']:.0f} | {u} |" if campo != "cpu_s" else
                  f"| {f} | {v['etcd']:.2f} | {v['tikv']:.2f} | {u} |")
    pdcpu = K.mediana([R["tikv"]["res"][(r, f)]["cpu_pd"] for r in range(1, REPS + 1) for f in FASES])
    out.w(f"| CPU-s del PD por fase (mediana) | — | {pdcpu:.2f} | s |")
    am = {db: max(x["anon"] for x in R[db]["res"].values()) for db in R}
    out.w(f"| anon máx. (memoria propia) | {am['etcd']:.1f} | {am['tikv']:.1f} | MiB |")
    out.w(f"| anon máx. del PD | — | {max(x['anon_pd'] for x in R['tikv']['res'].values()):.1f} | MiB |")
    out.w(f"| listo tras docker run | {R['etcd']['t']:.1f} | {R['tikv']['t']:.1f} | s |")
    out.w(f"| disco | {R['etcd']['du']['gl-ser-kv-etcd'] / 1024:.1f} | {R['tikv']['du']['gl-ser-kv-tikv'] / 1024:.1f} "
          f"(+ PD {R['tikv']['du']['gl-ser-kv-pd'] / 1024:.1f}) | MiB |")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
