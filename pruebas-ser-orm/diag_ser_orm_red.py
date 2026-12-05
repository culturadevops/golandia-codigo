# -*- coding: utf-8 -*-
"""diag_ser_orm_red.py — golandia 1020. SALIDA-diag.md mostró que GORM y SeaORM mandan la misma consulta preparada, una vez por
búsqueda, y que Postgres tarda parecido en ejecutarla; pero en la corrida 5 Postgres gasta el doble de CPU con SeaORM. ¿Hay más
idas y vueltas por la red? Sin log: paquetes y bytes de la interfaz de Postgres (/proc/net/dev dentro de su contenedor) durante
«por_id», 3 veces alternando GORM y SeaORM; SeaORM también sin el ping de sqlx
(test_before_acquire(false)) y con ping solo si la conexión estuvo inactiva 30 s (test_before_acquire_if_idle_for).

    python investigacion/ser_candado.py "orm red" -- python investigacion/diag_ser_orm_red.py → recursos/pruebas-ser-orm/SALIDA-diag-red-2.md (la 1, sin las variantes)
"""
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_orm as S  # noqa: E402

K = S.K
S.ORMS["seaorm-sin-ping"] = ("gl-ser-orm-seaorm:1", ["-e", "SEAORM_PING=no"])
S.ORMS["seaorm-ping-si-inactiva"] = ("gl-ser-orm-seaorm:1", ["-e", "SEAORM_PING=inactiva"])


def red():
    t = K.sh(["docker", "exec", S.PG, "cat", "/proc/net/dev"]).stdout
    for l in t.splitlines():
        if l.strip().startswith("eth0:"):
            v = l.split(":", 1)[1].split()
            return int(v[0]), int(v[1]), int(v[8]), int(v[9])  # rx bytes, rx paquetes, tx bytes, tx paquetes
    raise SystemExit(f"⛔ sin eth0:\n{t}")


def main():
    q = K.CANDADO / "quien.txt"
    if not K.CANDADO.is_dir() or "gl-ser" not in q.read_text(encoding="utf-8"):
        raise SystemExit("⛔ sin candado de este agente")
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    out = K.Salida(S.BASE / "SALIDA-diag-red-2.md")
    out.w("# ¿Cuántos paquetes cuesta cada búsqueda por id?\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo: ninguno. Regenerable con "
          f"`python investigacion/diag_ser_orm_red.py`. Postgres 18 de fábrica, 2 CPU y 1 GiB; cada programa 2 CPU y 512 MiB. "
          f"Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.20.0/24", S.RED], timeout=60)
    K.rm(S.PG)
    K.sh(["docker", "run", "-d", "--name", S.PG, "--network", S.RED, "--cpus", "2", "--memory", "1g", "--shm-size", "256m",
          "-e", "POSTGRES_USER=banco", "-e", "POSTGRES_PASSWORD=banco", "-e", "POSTGRES_DB=banco", "-v", "/var/lib/postgresql",
          S.PG_IMG], check=True, timeout=120)
    try:
        for _ in range(120):
            if K.sh(["docker", "exec", S.PG, "pg_isready", "-U", "banco", "-d", "banco"]).returncode == 0:
                break
            time.sleep(0.5)
        time.sleep(3)
        S.esquema()
        S.fase("gorm", "insertar")
        out.w("| vuelta | ORM | consultas/s | CPU-s programa | CPU-s Postgres | paquetes a Postgres | paquetes de Postgres | "
              "paquetes por consulta (ida + vuelta) | bytes por consulta (ida + vuelta) |")
        out.w("|---|---|---:|---:|---:|---:|---:|---:|---:|")
        for rep in (1, 2, 3):
            for orm in ("gorm", "seaorm", "seaorm-sin-ping", "seaorm-ping-si-inactiva"):
                a = red()
                with S.Muestreo(S.PG) as mu:
                    r = S.fase(orm, "por_id")
                b = red()
                c = mu.crudo
                pg = (c[-1][1] - c[0][1]) / 1e6 if len(c) > 1 else 0
                rxb, rxp, txb, txp = (b[i] - a[i] for i in range(4))
                n = r["ops"]
                out.w(f"| {rep} | {orm} | {r['ops_s']:.0f} | {r['cpu_s']:.2f} | {pg:.2f} | {rxp} | {txp} | {(rxp + txp) / n:.2f} | "
                      f"{(rxb + txb) / n:.0f} |")
    finally:
        K.rm(S.PG, "gl-ser-orm-cli")
        K.sh(["docker", "network", "rm", S.RED], timeout=60)
    out.w("\n(Los paquetes incluyen la conexión inicial de cada programa: 16 conexiones, despreciable frente a 200.000 consultas.)")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
