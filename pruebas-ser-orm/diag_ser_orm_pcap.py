# -*- coding: utf-8 -*-
"""diag_ser_orm_pcap.py — golandia 1020. SALIDA-diag-red-2.md: GORM usa 2 paquetes por búsqueda (una ida y vuelta) y SeaORM 6;
sin el ping de sqlx, 4. ¿Qué es la otra ida y vuelta? Se capturan con tcpdump (contenedor gl-ser-orm-tcpdump:1 en la red de
Postgres) los paquetes de «por_id» y se decodifican los mensajes del protocolo de Postgres (un byte de tipo + int32 de largo):
P Parse, B Bind, D Describe/DataRow, E Execute, S Sync, H Flush, Q Query; respuestas 1 ParseComplete, 2 BindComplete,
T RowDescription, C CommandComplete, Z ReadyForQuery, n NoData, t ParameterDescription. Se muestran las primeras búsquedas de
una conexión, ya pasada la conexión inicial.

    python investigacion/ser_candado.py "orm pcap" -- python investigacion/diag_ser_orm_pcap.py → recursos/pruebas-ser-orm/SALIDA-diag-pcap.md
"""
import struct
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_orm as S  # noqa: E402

K = S.K
S.ORMS["seaorm-sin-ping"] = ("gl-ser-orm-seaorm:1", ["-e", "SEAORM_PING=no"])
CAP = S.BASE / "_pcap"
NOMBRES = {"P": "Parse", "B": "Bind", "D": "Describe", "E": "Execute", "S": "Sync", "H": "Flush", "Q": "Query", "X": "Terminate"}
RESP = {"1": "ParseComplete", "2": "BindComplete", "T": "RowDescription", "D": "DataRow", "C": "CommandComplete",
        "Z": "ReadyForQuery", "n": "NoData", "t": "ParameterDescription", "E": "ErrorResponse", "I": "EmptyQueryResponse"}


def paquetes(pcap):
    b = pcap.read_bytes()
    pos, out = 24, []
    while pos + 16 <= len(b):
        _, _, incl, _ = struct.unpack("<IIII", b[pos:pos + 16])
        d = b[pos + 16:pos + 16 + incl]
        pos += 16 + incl
        # captura en «any» (Linux cooked v1, 16 bytes) o en eth0 (Ethernet, 14 bytes)
        off = 16 if d[:2] in (b"\x00\x00", b"\x00\x04") else 14
        ip = d[off:]
        if len(ip) < 20 or ip[0] >> 4 != 4 or ip[9] != 6:
            continue
        ihl = (ip[0] & 15) * 4
        tcp = ip[ihl:]
        sp, dp = struct.unpack(">HH", tcp[:4])
        thl = (tcp[12] >> 4) * 4
        carga = tcp[thl:struct.unpack(">H", ip[2:4])[0] - ihl]
        if carga:
            out.append(("→ PG" if dp == 5432 else "← PG", sp if dp == 5432 else dp, carga))
    return out


def mensajes(carga, hacia_pg):
    tipos, i = [], 0
    while i + 5 <= len(carga):
        t = chr(carga[i])
        n = struct.unpack(">I", carga[i + 1:i + 5])[0]
        tipos.append((NOMBRES if hacia_pg else RESP).get(t, t))
        i += 1 + n
    return tipos


def main():
    q = K.CANDADO / "quien.txt"
    if not K.CANDADO.is_dir() or "gl-ser" not in q.read_text(encoding="utf-8"):
        raise SystemExit("⛔ sin candado de este agente")
    out = K.Salida(S.BASE / "SALIDA-diag-pcap.md")
    out.w("# ¿Qué mensajes manda cada ORM por búsqueda por id?\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado. Regenerable con `python investigacion/diag_ser_orm_pcap.py`. "
          f"tcpdump en la red de Postgres; se decodifican los mensajes del protocolo de Postgres.\n")
    CAP.mkdir(exist_ok=True)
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
        for orm in ("gorm", "seaorm", "seaorm-sin-ping"):
            nom = "gl-ser-orm-tcpdump"
            K.rm(nom)
            p = subprocess.Popen(["docker", "run", "--rm", "--name", nom, f"--net=container:{S.PG}", "--cap-add", "NET_RAW",
                                  "--cap-add", "NET_ADMIN", "-v", f"{CAP}:/cap", "gl-ser-orm-tcpdump:1", "tcpdump", "-i", "eth0",
                                  "-s", "400", "-c", "6000", "-w", f"/cap/{orm}.pcap", "tcp", "port", "5432"],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            time.sleep(3)
            S.fase(orm, "por_id")
            try:
                p.wait(timeout=60)
            except subprocess.TimeoutExpired:
                subprocess.run(["docker", "kill", "-s", "INT", nom], capture_output=True)
                p.wait(timeout=60)
            pk = paquetes(CAP / f"{orm}.pcap")
            # la conexión (puerto del cliente) con más paquetes; se saltan sus primeros 60 (arranque y preparación)
            puerto = Counter(x[1] for x in pk).most_common(1)[0][0]
            serie = [x for x in pk if x[1] == puerto][60:84]
            out.w(f"\n## {orm}\n\n{len(pk)} paquetes con datos capturados; conexión del puerto {puerto}, paquetes 61 a 84:\n")
            out.w("```")
            for d, _, c in serie:
                out.w(f"{d}  {len(c):4d} bytes  {' + '.join(mensajes(c, d == '→ PG'))}")
            out.w("```")
    finally:
        K.rm(S.PG, "gl-ser-orm-cli", "gl-ser-orm-tcpdump")
        K.sh(["docker", "network", "rm", S.RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}.")


if __name__ == "__main__":
    main()
