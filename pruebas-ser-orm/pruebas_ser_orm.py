# -*- coding: utf-8 -*-
"""pruebas_ser_orm.py — golandia, «GORM (Go) contra SeaORM (Rust)». Serie «Go contra Rust: herramientas populares, lo medí».

El MISMO Postgres (postgres:18, --cpus 2 --memory 1g) y el mismo esquema (recursos/pruebas-ser-orm/esquema.sql, sin AutoMigrate).
Dos programas que hacen lo mismo fase por fase (go/main.go con GORM v1.31.2; rust/src/main.rs con SeaORM 2.0.4), cada uno en su
contenedor con --cpus 2 --memory 512m. Fases: insertar 10.000 usuarios uno a uno; 50.000 posts en lotes de 1.000; 200.000
búsquedas por id (16 a la vez); 5.000 páginas de 20 usuarios con sus posts (16 a la vez); 10.000 UPDATE (16 a la vez).
Tres vueltas con el esquema recreado; en cada fase: tiempo, CPU y memoria máxima del programa (getrusage), CPU de Postgres
(cgroup) y transacciones confirmadas (pg_stat_database.xact_commit). Al final de cada vuelta, huella de las tablas (md5): debe
salir igual con los dos ORM o se para. También: GORM con SkipDefaultTransaction (variante), compilación en limpio e incremental,
tamaño del binario y líneas de código.

    python investigacion/ser_candado.py "orm 1" -- python investigacion/pruebas_ser_orm.py 1 → recursos/pruebas-ser-orm/SALIDA-corrida-1.md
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
BASE = K.REC / "pruebas-ser-orm"
RED = "gl-ser-orm"
PG_IMG = "postgres:18"
PG = "gl-ser-orm-pg"
DSN = "postgres://banco:banco@gl-ser-orm-pg:5432/banco?sslmode=disable"
FASES = ["insertar", "lote", "por_id", "con_posts", "actualizar"]
REPS = 3
ORMS = {"gorm": ("gl-ser-orm-gorm:1", []), "seaorm": ("gl-ser-orm-seaorm:1", []),
        "gorm-sin-tx": ("gl-ser-orm-gorm:1", ["-e", "GORM_SIN_TX=1"])}


def psql(sql):
    r = K.sh(["docker", "exec", "-i", PG, "psql", "-U", "banco", "-d", "banco", "-v", "ON_ERROR_STOP=1", "-At", "-c", sql],
             timeout=120)
    if r.returncode != 0:
        raise SystemExit(f"⛔ psql: {r.stderr[-800:]}")
    return r.stdout.strip()


def esquema():
    r = K.sh(["docker", "exec", "-i", PG, "psql", "-U", "banco", "-d", "banco", "-v", "ON_ERROR_STOP=1", "-q"],
             input=(BASE / "esquema.sql").read_text(encoding="utf-8"), timeout=120)
    if r.returncode != 0:
        raise SystemExit(f"⛔ esquema: {r.stderr[-800:]}")


def huella():
    return psql("SELECT (SELECT count(*) FROM usuarios) || ' usuarios · ' || (SELECT sum(edad) FROM usuarios) || ' suma de edades · ' "
                "|| (SELECT count(*) FROM posts) || ' posts · md5 ' || "
                "left(md5((SELECT string_agg(id || '|' || nombre || '|' || email || '|' || edad, ',' ORDER BY id) FROM usuarios) || "
                "(SELECT string_agg(id || '|' || usuario_id || '|' || titulo || '|' || cuerpo, ',' ORDER BY id) FROM posts)), 16)")


def xact():
    return int(psql("SELECT xact_commit FROM pg_stat_database WHERE datname = 'banco'"))


def fase(orm, f):
    img, env = ORMS[orm]
    r = K.sh(["docker", "run", "--name", "gl-ser-orm-cli", "--network", RED, "--cpus", "2", "--memory", "512m", *env, img, f, DSN],
             timeout=900)
    m = re.search(r"^RES (.*)$", r.stdout, re.M)
    if not m:
        raise SystemExit(f"⛔ {orm} {f} sin resultado:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return json.loads(m.group(1))


def compilar(out):
    out.w("\n## 1 · Compilar (contenedor con 2 CPU y 4 GiB; dependencias ya descargadas)\n")
    out.w("| ORM | en limpio, s | tras cambiar una línea de main, s | binario, bytes |")
    out.w("|---|---:|---:|---:|")
    cmds = {"gorm": ("gl-ser-orm-gorm-b:1", "go clean -cache && s=$(date +%s%N) && go build -trimpath -o /tmp/b . && e=$(date +%s%N) "
                     "&& echo '// cambio' $s >> main.go && go build -trimpath -o /tmp/b . && f=$(date +%s%N) && echo T $(( (e-s)/1000000 )) $(( (f-e)/1000000 )) "
                     "$(stat -c %s /tmp/b)"),
            "seaorm": ("gl-ser-orm-seaorm-b:1", "cargo clean -q && s=$(date +%s%N) && cargo build -q --release --offline && e=$(date +%s%N) "
                       "&& echo '// cambio' $s >> src/main.rs && cargo build -q --release --offline && f=$(date +%s%N) && echo T $(( (e-s)/1000000 )) "
                       "$(( (f-e)/1000000 )) $(stat -c %s target/release/banco-seaorm)")}
    for orm, (img, c) in cmds.items():
        r = K.sh(["docker", "run", "--name", f"gl-ser-orm-comp-{orm}", "--cpus", "2", "--memory", "4g", img, "bash", "-c", c],
                 timeout=1800)
        m = re.search(r"^T (\d+) (\d+) (\d+)$", r.stdout, re.M)
        if not m:
            raise SystemExit(f"⛔ compilar {orm}:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
        out.w(f"| {orm} | {int(m.group(1)) / 1000:.1f} | {int(m.group(2)) / 1000:.1f} | {m.group(3)} |")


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
    out.w(f"# GORM (Go) contra SeaORM (Rust) · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo al empezar: ninguno. Regenerable con "
          f"`python investigacion/pruebas_ser_orm.py {n}`. Postgres 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. "
          f"Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    for orm, d in (("gorm", "go"), ("seaorm", "rust")):
        K.sh(["docker", "build", "-q", "--target", "b", "-t", f"gl-ser-orm-{orm}-b:1", str(BASE / d)], timeout=3600, check=True)
        K.sh(["docker", "build", "-q", "-t", f"gl-ser-orm-{orm}:1", str(BASE / d)], timeout=3600, check=True)
    out.w("## 0 · Versiones\n")
    gm = K.sh(["docker", "run", "--name", "gl-ser-orm-v", "--entrypoint", "cat", "gl-ser-orm-gorm:1", "/go.mod"]).stdout
    out.w("- GORM: " + " · ".join(l.strip() for l in gm.splitlines() if re.search(r"gorm.io/(gorm|driver/postgres) |jackc/pgx/v5 |^go ", l.strip())))
    lock = K.sh(["docker", "run", "--name", "gl-ser-orm-v", "--entrypoint", "cat", "gl-ser-orm-seaorm:1", "/Cargo.lock"]).stdout
    vers = re.findall(r'name = "(sea-orm|sqlx-postgres|sqlx-core|sea-query|tokio)"\nversion = "([^"]+)"', lock)
    out.w("- SeaORM: " + " · ".join(f"{a} {b}" for a, b in vers))
    for orm in ("gorm", "seaorm"):
        c = K.sh(["docker", "run", "--name", "gl-ser-orm-v", "--entrypoint", "cat", f"gl-ser-orm-{orm}:1", "/compilar.txt"]).stdout
        out.w(f"- {orm}: `{' · '.join(c.split())}` (al construir la imagen)")
    for orm, f in (("gorm", BASE / "go" / "main.go"), ("seaorm", BASE / "rust" / "src" / "main.rs")):
        ls = [l for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("//")]
        out.w(f"- líneas de código de {f.name} (sin vacías ni comentarios de línea): **{len(ls)}**")
    compilar(out)

    K.sh(["docker", "network", "create", "--subnet", "10.90.20.0/24", RED], timeout=60)
    K.rm(PG)
    K.sh(["docker", "run", "-d", "--name", PG, "--network", RED, "--cpus", "2", "--memory", "1g", "--shm-size", "256m",
          "-e", "POSTGRES_USER=banco", "-e", "POSTGRES_PASSWORD=banco", "-e", "POSTGRES_DB=banco", "-v", "/var/lib/postgresql",
          PG_IMG], check=True, timeout=120)
    for _ in range(120):
        if K.sh(["docker", "exec", PG, "pg_isready", "-U", "banco", "-d", "banco"]).returncode == 0:
            break
        time.sleep(0.5)
    time.sleep(3)
    out.w(f"\n- Postgres: `{psql('SELECT version()')[:60]}`")
    orden = ["gorm", "seaorm"] if n % 2 else ["seaorm", "gorm"]
    orden.append("gorm-sin-tx")
    out.w(f"- orden: {' → '.join(orden)}, {REPS} vueltas cada uno (la variante sin transacción, al final)\n")
    R, H = {}, {}
    try:
        for orm in orden:
            out.w(f"\n## {orm}\n")
            out.w("| vuelta | fase | s | ops/s | CPU-s programa | memoria máx. programa MiB | CPU-s Postgres | transacciones | comprobación | errores | hilos SO |")
            out.w("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for rep in range(1, REPS + 1):
                esquema()
                psql("CHECKPOINT")
                for f in FASES:
                    x0 = xact()
                    with Muestreo(PG) as mu:
                        r = fase(orm, f)
                    r["xact"] = xact() - x0 - 1  # −1: la consulta de xact() misma
                    c = mu.crudo
                    r["pg_cpu"] = (c[-1][1] - c[0][1]) / 1e6 if len(c) > 1 else 0
                    R[(orm, rep, f)] = r
                    out.w(f"| {rep} | {f} | {r['s']:.3f} | {r['ops_s']:.0f} | {r['cpu_s']:.2f} | {r['rss_kb'] / 1024:.1f} | "
                          f"{r['pg_cpu']:.2f} | {r['xact']} | {r['comprobacion']} | {r['errores']} | {r.get('hilos_so')} |")
                    if r["errores"]:
                        out.w(f"\n⛔ {orm} {f}: {r.get('primer_error')}")
                        raise SystemExit(1)
                H[(orm, rep)] = huella()
                out.w(f"| {rep} | **huella** | {H[(orm, rep)]} |||||||| ")
    finally:
        K.rm(PG, "gl-ser-orm-cli")
    out.w("\n## Resumen (mediana de 3 vueltas)\n")
    hs = set(H.values())
    if len(hs) != 1:
        out.w(f"⛔ las tablas NO quedan iguales: {hs}")
        raise SystemExit(1)
    comp = {f: {R[(o, r, f)]["comprobacion"] for o in ORMS for r in range(1, REPS + 1)} for f in ("por_id", "con_posts")}
    if any(len(v) != 1 for v in comp.values()):
        out.w(f"⛔ las lecturas no devuelven lo mismo: {comp}")
        raise SystemExit(1)
    out.w(f"✅ Mismo estado: tras cada vuelta, con los tres, `{hs.pop()}`; por_id suma {comp['por_id'].pop()} edades y con_posts "
          f"cuenta {comp['con_posts'].pop()} posts en los tres.\n")
    out.w("| fase | medida | GORM | SeaORM | GORM sin transacción |")
    out.w("|---|---|---:|---:|---:|")
    for f in FASES:
        for campo, nom, fmt in (("ops_s", "ops/s", "{:.0f}"), ("cpu_s", "CPU-s programa", "{:.2f}"),
                                ("rss_kb", "memoria máx. programa MiB", "{:.1f}"), ("pg_cpu", "CPU-s Postgres", "{:.2f}"),
                                ("xact", "transacciones", "{:.0f}")):
            v = [K.mediana([R[(o, r, f)][campo] / (1024 if campo == "rss_kb" else 1) for r in range(1, REPS + 1)]) for o in ORMS]
            out.w(f"| {f} | {nom} | " + " | ".join(fmt.format(x) for x in v) + " |")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
