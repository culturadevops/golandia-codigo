# -*- coding: utf-8 -*-
"""diag_ser_orm.py — golandia 1020. En la corrida 5, «por_id» (200.000 búsquedas por clave) sale con SeaORM a la mitad que con
GORM, y Postgres gasta el doble de CPU (9,89 contra 4,79 s) para el mismo número de consultas. ¿Qué le manda cada uno a Postgres?

El mismo Postgres 18 con pg_stat_statements y log_min_duration_statement = 0 SOLO durante la fase (archivo de log aparte por
prueba): se cuentan los mensajes del protocolo extendido que registra Postgres (parse / bind / execute) y las consultas más
llamadas. Pruebas: GORM, SeaORM, y SeaORM con TOKIO_WORKER_THREADS=2 (el contenedor tiene 2 CPU; ¿influyen los hilos?).

    python investigacion/ser_candado.py "orm diag" -- python investigacion/diag_ser_orm.py → recursos/pruebas-ser-orm/SALIDA-diag.md
"""
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_orm as S  # noqa: E402

K = S.K
S.ORMS["seaorm-2-hilos"] = ("gl-ser-orm-seaorm:1", ["-e", "TOKIO_WORKER_THREADS=2"])
PRUEBAS = ["gorm", "seaorm", "seaorm-2-hilos"]


def main():
    q = K.CANDADO / "quien.txt"
    if not K.CANDADO.is_dir() or "gl-ser" not in q.read_text(encoding="utf-8"):
        raise SystemExit("⛔ sin candado de este agente")
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    out = K.Salida(S.BASE / "SALIDA-diag.md")
    out.w("# ¿Qué le manda cada ORM a Postgres en «por_id»?\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo: ninguno. Regenerable con "
          f"`python investigacion/diag_ser_orm.py`. Postgres 18, 2 CPU y 1 GiB, con pg_stat_statements; cada programa 2 CPU y "
          f"512 MiB. Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.20.0/24", S.RED], timeout=60)
    K.rm(S.PG)
    K.sh(["docker", "run", "-d", "--name", S.PG, "--network", S.RED, "--cpus", "2", "--memory", "1g", "--shm-size", "256m",
          "-e", "POSTGRES_USER=banco", "-e", "POSTGRES_PASSWORD=banco", "-e", "POSTGRES_DB=banco", "-v", "/var/lib/postgresql",
          S.PG_IMG, "postgres", "-c", "shared_preload_libraries=pg_stat_statements", "-c", "logging_collector=on",
          "-c", "log_directory=/tmp/pglog", "-c", "log_filename=pg-%H%M%S.log"], check=True, timeout=120)
    try:
        for _ in range(120):
            if K.sh(["docker", "exec", S.PG, "pg_isready", "-U", "banco", "-d", "banco"]).returncode == 0:
                break
            time.sleep(0.5)
        time.sleep(3)
        S.psql("CREATE EXTENSION IF NOT EXISTS pg_stat_statements")
        S.esquema()
        r = S.fase("gorm", "insertar")
        out.w(f"- datos: 10.000 usuarios insertados con GORM ({r['s']:.1f} s)\n")
        for p in PRUEBAS:
            S.psql("SELECT pg_stat_statements_reset()")
            time.sleep(1.1)
            S.psql("SELECT pg_rotate_logfile()")
            time.sleep(0.5)
            S.psql("ALTER SYSTEM SET log_min_duration_statement = 0")
            S.psql("SELECT pg_reload_conf()")
            time.sleep(0.5)
            log = S.psql("SELECT pg_current_logfile()")
            with S.Muestreo(S.PG) as mu:
                r = S.fase(p, "por_id")
            S.psql("ALTER SYSTEM RESET log_min_duration_statement")
            S.psql("SELECT pg_reload_conf()")
            c = mu.crudo
            pg = (c[-1][1] - c[0][1]) / 1e6 if len(c) > 1 else 0
            out.w(f"\n## {p}\n")
            out.w(f"- por_id: **{r['ops_s']:.0f} consultas/s** · {r['s']:.2f} s · CPU programa {r['cpu_s']:.2f} s · CPU Postgres "
                  f"{pg:.2f} s · hilos del programa {r.get('hilos_so')} · comprobación {r['comprobacion']} · errores {r['errores']}")
            cnt = K.sh(["docker", "exec", S.PG, "sh", "-c",
                        f"f={log}; echo total $(grep -c 'duration:' $f); "
                        f"for m in 'parse ' 'bind ' 'execute ' 'statement: '; do echo \"$m\" $(grep -c \"duration: [0-9.]* ms  $m\" $f); done; "
                        f"echo '--- 3 líneas de ejemplo:'; grep 'duration:' $f | sed -n '1000,1002p' | cut -c1-260"], timeout=300).stdout
            out.w(f"- mensajes que registra Postgres durante la fase (`log_min_duration_statement = 0`, {log}):\n```\n{cnt.strip()}\n```")
            top = S.psql("SELECT calls || ' · ' || round(total_exec_time::numeric, 1) || ' ms · ' || left(regexp_replace(query, '\\s+', ' ', 'g'), 150) "
                         "FROM pg_stat_statements WHERE dbid = (SELECT oid FROM pg_database WHERE datname = 'banco') "
                         "ORDER BY calls DESC LIMIT 4")
            out.w(f"- pg_stat_statements (llamadas · tiempo de ejecución · consulta):\n```\n{top}\n```")
            K.sh(["docker", "exec", S.PG, "sh", "-c", f"rm -f {log}"])
    finally:
        K.rm(S.PG, "gl-ser-orm-cli")
        K.sh(["docker", "network", "rm", S.RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
