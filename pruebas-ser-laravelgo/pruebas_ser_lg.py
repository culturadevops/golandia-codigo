# -*- coding: utf-8 -*-
"""pruebas_ser_lg.py — golandia, «Laravel Go». El MISMO endpoint en cuatro servidores, contra el mismo Postgres 18.6:

  laravelgo  Laravel Go v0.1.x (la app de crear.sh: `laravel new --go` + migración, modelo y cola), binario `./app`
  goravel    Goravel v1.18.1 (esqueleto oficial + modelo y controlador), binario
  php        Laravel 13 + Octane 2.26 sobre FrankenPHP 1.14.1 (PHP 8.5), config:cache y route:cache
  nethttp    net/http + pgx v5 a pelo

Endpoints: GET /api/hola (JSON fijo: lo que cuesta el framework) y GET /api/tareas/{id} (una fila por clave primaria de una
tabla de 10.000, el id rota en cada petición). Cada servidor con --cpuset-cpus 0-1 (ven 2 CPU, así Go y FrankenPHP eligen
2 hilos/procesos de trabajo solos) y --memory 1g; pool de 16 conexiones en los tres de Go (Octane: una por worker).
Postgres en las CPU 8-11, el cliente de carga (Go) en las 4-7, 32 peticiones a la vez con keep-alive.

Mide: arranque (docker start → primer 200 en /up, desde Windows por el puerto publicado), memoria en reposo y máxima bajo
carga (cgroup, como `docker stats`), peticiones/s y p50/p99 (3 vueltas de 50.000 por endpoint, mediana), tamaño de imagen y
del binario. El orden de los servidores rota en cada corrida.

    python investigacion/ser_candado.py "lg 1" -- python investigacion/pruebas_ser_lg.py 1 → recursos/pruebas-ser-laravelgo/SALIDA-corrida-1.md
"""
import json
import re
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402
from muestreo import Muestreo  # noqa: E402

K.P = "gl-ser"
BASE = K.REC / "pruebas-ser-laravelgo"
RED = "gl-ser-lg"
PG = "gl-ser-lg-pg"
CARGA = "gl-ser-lg-carga:1"
REPS, N, C, IDS = 3, 50000, 32, 10000
LIM = ["--cpuset-cpus", "0-1", "--memory", "1g"]
SRV = {
    "laravelgo": {"img": "gl-ser-lg-laravelgo:1", "bin": "/srv/app", "puerto": 18101},
    "goravel": {"img": "gl-ser-lg-goravel:1", "bin": "/srv/app", "puerto": 18102},
    "php": {"img": "gl-ser-lg-php:1", "bin": None, "puerto": 18103},
    "nethttp": {"img": "gl-ser-lg-nethttp:1", "bin": "/app", "puerto": 18104},
}
NOMBRE = {"laravelgo": "Laravel Go", "goravel": "Goravel", "php": "Laravel PHP + Octane", "nethttp": "net/http + pgx"}
ORDEN = list(SRV)
EP = {"hola": "/api/hola", "tarea": "/api/tareas/{id}"}


def construir():
    b = [("gl-ser-lg-laravelgo:1", ["-f", str(BASE / "laravelgo.Dockerfile"), str(BASE / "app-laravelgo")]),
         ("gl-ser-lg-goravel:1", [str(BASE / "app-goravel")]),
         ("gl-ser-lg-php:1", [str(BASE / "laravel-php")]),
         ("gl-ser-lg-nethttp:1", [str(BASE / "nethttp")]),
         (CARGA, [str(BASE / "carga")])]
    for img, args in b:
        print(f"[build] {img}", flush=True)
        K.sh(["docker", "build", "-q", "-t", img, *args], timeout=3600, check=True)


COMPILA = {"laravelgo": "app-laravelgo", "goravel": "app-goravel", "nethttp": "nethttp"}
GUION_COMPILAR = (
    "cp -r /src /w && cd /w && go mod download >/dev/null 2>&1 && go clean -cache && "
    "s=$(date +%s.%N); go build -o /tmp/a . || exit 1; e=$(date +%s.%N); echo LIMPIO $(echo $e $s | awk '{print $1-$2}'); "
    "echo \"// cambio\" >> main.go; s=$(date +%s.%N); go build -o /tmp/a . || exit 1; e=$(date +%s.%N); "
    "echo CAMBIO $(echo $e $s | awk '{print $1-$2}'); echo MODULOS $(go list -m all | wc -l); "
    "echo ARCHIVOS $(find . -name '*.go' -not -path './node_modules/*' | wc -l)")


def compilar(out):
    """Compilar en el constructor (golang:1.27), --cpus 2, módulos ya bajados: en limpio y tras cambiar una línea de main.go."""
    out.w("\n## 1b · Compilar (golang:1.27, --cpus 2, módulos ya descargados)\n")
    out.w("| servidor | en limpio s | tras cambiar main.go s | módulos en el árbol | archivos .go |")
    out.w("|---|---:|---:|---:|---:|")
    C = {}
    for s_, carpeta in COMPILA.items():
        r = K.sh(["docker", "run", "--name", "gl-ser-lg-compila", "--cpus", "2", "-v", f"{BASE / carpeta}:/src:ro",
                  "gl-ser-lg-constructor:1", "bash", "-c", GUION_COMPILAR], timeout=1800)
        v = dict(re.findall(r"^(LIMPIO|CAMBIO|MODULOS|ARCHIVOS) (\S+)$", r.stdout, re.M))
        if "CAMBIO" not in v:
            raise SystemExit(f"⛔ compilar {s_}:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
        C[s_] = v
        out.w(f"| {NOMBRE[s_]} | {float(v['LIMPIO']):.1f} | {float(v['CAMBIO']):.2f} | {v['MODULOS']} | {v['ARCHIVOS']} |")
    return C


def psql(sql):
    return K.sh(["docker", "exec", PG, "psql", "-U", "app", "-d", "tareas", "-tAc", sql], check=True).stdout.strip()


def carga(nombre, url, n, c=C):
    r = K.sh(["docker", "run", "--name", "gl-ser-lg-cli", "--network", RED, "--cpuset-cpus", "4-7", CARGA, "-url",
              f"http://gl-ser-lg-{nombre}:8000{url}", "-ids", str(IDS), "-n", str(n), "-c", str(c)], timeout=900)
    m = re.search(r"^RES (.*)$", r.stdout, re.M)
    if not m:
        raise SystemExit(f"⛔ carga {nombre} {url}:\n{r.stdout[-1000:]}\n{r.stderr[-1000:]}")
    return json.loads(m.group(1))


def esperar_up(puerto, limite=120):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < limite:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{puerto}/up", timeout=1) as r:
                if r.status == 200:
                    return time.perf_counter()
        except Exception:
            pass
        time.sleep(0.01)
    raise SystemExit(f"⛔ /up no respondió en {limite} s (puerto {puerto})")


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
    construir()
    out = K.Salida(BASE / f"SALIDA-corrida-{n}.md")
    out.w(f"# Laravel Go contra Laravel PHP, Goravel y net/http · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo al empezar: ninguno. Regenerable con "
          f"`python investigacion/pruebas_ser_lg.py {n}`. Cada servidor: --cpuset-cpus 0-1 --memory 1g. Postgres 18.6 en "
          f"CPU 8-11; cliente en CPU 4-7, {C} a la vez. Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.rm(PG, "gl-ser-lg-cli", *[f"gl-ser-lg-{s}" for s in SRV])
    K.sh(["docker", "network", "create", "--subnet", "10.90.23.0/24", RED], timeout=60)
    try:
        K.sh(["docker", "run", "-d", "--name", PG, "--network", RED, "--cpuset-cpus", "8-11", "--memory", "2g",
              "-e", "POSTGRES_USER=app", "-e", "POSTGRES_PASSWORD=app", "-e", "POSTGRES_DB=tareas", "postgres:18.6"],
             check=True, timeout=120)
        for _ in range(240):
            if K.sh(["docker", "exec", PG, "pg_isready", "-U", "app", "-d", "tareas"]).returncode == 0:
                break
            time.sleep(0.5)
        time.sleep(3)
        mig = K.sh(["docker", "run", "--name", "gl-ser-lg-migrar", "--network", RED, "gl-ser-lg-laravelgo:1",
                    "/srv/app", "migrate", "--force"], timeout=300, check=True)
        psql("insert into tareas (titulo, estado, created_at, updated_at) "
             "select 'tarea ' || g, 'pendiente', now(), now() from generate_series(1, 10000) g")
        out.w("## 0 · Base de datos\n")
        tablas = psql("select string_agg(tablename, ', ' order by tablename) from pg_tables where schemaname = 'public'")
        out.w(f"- tablas creadas por `./app migrate --force` de Laravel Go: {tablas}")
        out.w(f"- filas en tareas: {psql('select count(*) from tareas')}")
        out.w("<!-- migrate: " + " ".join(mig.stdout.split())[:400] + " -->")

        out.w("\n## 1 · Imagen, binario y versiones\n")
        out.w("| servidor | imagen MB | binario MB | CPU que ve (nproc) |")
        out.w("|---|---:|---:|---:|")
        TAM = {}
        for s, d in SRV.items():
            img = int(K.sh(["docker", "image", "inspect", "-f", "{{.Size}}", d["img"]], check=True).stdout.strip())
            binmb = "—"
            if d["bin"]:
                st = K.sh(["docker", "run", "--name", "gl-ser-lg-ls", "--entrypoint", "stat", d["img"], "-c", "%s", d["bin"]],
                          check=True).stdout.strip()
                binmb = f"{int(st) / 1e6:.1f}"
            npr = K.sh(["docker", "run", "--name", "gl-ser-lg-ls", *LIM, "--entrypoint", "nproc", d["img"]]).stdout.strip()
            TAM[s] = (img, binmb)
            out.w(f"| {NOMBRE[s]} | {img / 1e6:.0f} | {binmb} | {npr} |")
        ver = K.sh(["docker", "run", "--name", "gl-ser-lg-ls", "--entrypoint", "php", "gl-ser-lg-php:1", "artisan",
                    "--version"]).stdout.strip()
        out.w(f"\n- PHP: {ver} · " + K.sh(["docker", "run", "--name", "gl-ser-lg-ls", "--entrypoint", "sh", "gl-ser-lg-php:1",
                                            "-c", "php -v | head -1; du -sh /lara/vendor | cut -f1"]).stdout.replace("\n", " · "))

        compilar(out)
        orden = ORDEN[n % 4:] + ORDEN[:n % 4]
        out.w(f"\nOrden de esta corrida: {' → '.join(orden)}\n")
        out.w("## 2 · Arranque, memoria y carga\n")
        out.w("| servidor | vuelta | endpoint | peticiones/s | p50 µs | p99 µs | bytes por respuesta | errores | "
              "memoria máx MiB | CPU media % |")
        out.w("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|")
        R, ARR, REPOSO, MUESTRA = {}, {}, {}, {}
        for s in orden:
            d = SRV[s]
            nom = f"gl-ser-lg-{s}"
            K.rm(nom)
            K.sh(["docker", "create", "--name", nom, "--network", RED, *LIM, "-p", f"127.0.0.1:{d['puerto']}:8000", d["img"]],
                 check=True, timeout=120)
            t0 = time.perf_counter()
            K.sh(["docker", "start", nom], check=True, timeout=120)
            ARR[s] = (esperar_up(d["puerto"]) - t0) * 1000
            time.sleep(3)
            with Muestreo(nom) as mu:
                time.sleep(3)
            REPOSO[s] = mu.resumen().get("mem_max_mib")
            for ep, url in EP.items():
                x = carga(s, url, 2000)
                if x["errores"]:
                    raise SystemExit(f"⛔ {s} {ep}: {x['errores']} errores en el calentamiento")
                MUESTRA[(s, ep)] = K.sh(["docker", "run", "--name", "gl-ser-lg-ls", "--network", RED, "curlimages/curl:8.17.0",
                                         "-s", f"http://{nom}:8000{url.replace('{id}', '42')}"]).stdout[:300]
            for rep in range(1, REPS + 1):
                for ep, url in EP.items():
                    with Muestreo(nom) as mu:
                        x = carga(s, url, N)
                    r = mu.resumen()
                    x["mem"] = r.get("mem_max_mib")
                    x["cpu"] = r.get("cpu_media")
                    R[(s, rep, ep)] = x
                    out.w(f"| {NOMBRE[s]} | {rep} | {ep} | {x['ops_s']:.0f} | {x['p50_us']} | {x['p99_us']} | "
                          f"{x['bytes_resp']:.0f} | {x['errores']} | {x['mem']} | {x['cpu']} |")
            logs = K.sh(["docker", "logs", "--tail", "5", nom]).stdout + K.sh(["docker", "logs", "--tail", "5", nom]).stderr
            out.w(f"<!-- {s} últimas líneas del log: {' / '.join(l.strip() for l in logs.splitlines() if l.strip())[:600]} -->")
            K.rm(nom)

        out.w("\n## 3 · Lo que responde cada uno (GET /api/tareas/42 y /api/hola)\n")
        for s in SRV:
            out.w(f"- {NOMBRE[s]}: `{MUESTRA[(s, 'tarea')].strip()}` · `{MUESTRA[(s, 'hola')].strip()}`")

        out.w("\n## Resumen (mediana de 3 vueltas)\n")
        out.w("| servidor | arranque ms | memoria en reposo MiB | hola req/s | tarea req/s | tarea p99 µs | memoria máx bajo carga MiB | "
              "imagen MB | binario MB |")
        out.w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for s in SRV:
            med = lambda ep, k: K.mediana([R[(s, r, ep)][k] for r in range(1, REPS + 1)])  # noqa: E731
            mm = max(R[(s, r, ep)]["mem"] or 0 for r in range(1, REPS + 1) for ep in EP)
            out.w(f"| {NOMBRE[s]} | {ARR[s]:.0f} | {REPOSO[s]} | {med('hola', 'ops_s'):.0f} | {med('tarea', 'ops_s'):.0f} | "
                  f"{med('tarea', 'p99_us'):.0f} | {mm} | {TAM[s][0] / 1e6:.0f} | {TAM[s][1]} |")
    finally:
        K.rm(PG, "gl-ser-lg-cli", "gl-ser-lg-ls", "gl-ser-lg-migrar", "gl-ser-lg-compila", *[f"gl-ser-lg-{s}" for s in SRV])
        K.sh(["docker", "network", "rm", RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
