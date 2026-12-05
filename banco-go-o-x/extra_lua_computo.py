# -*- coding: utf-8 -*-
"""extra_lua_computo.py — «¿Go o Lua?» (golandia 1012): el cómputo puro FUERA del servidor, en Lua 5.5.1 (PUC, el intérprete
oficial), en LuaJIT (el de OpenResty 1.31.9.1), en LuaJIT con el JIT apagado y en Go 1.27.2. Mismas funciones que los
servidores (recursos/pruebas-go-vs-lua/computo/). Cada uno en su contenedor con --cpus 2 --memory 1g, --rm, --ulimit core=1,
nombre gl-ser-… y tiempo máximo. Solo con el candado tomado (ser_candado.py).

    python investigacion/extra_lua_computo.py <n>   → recursos/pruebas-go-vs-lua/SALIDA-computo-<n>.md
"""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402

K.P = "gl-ser"
BASE = K.REC / "pruebas-go-vs-lua"
IMG = "gl-ser-1012-computo:1"


def main():
    n = sys.argv[1]
    q = (K.CANDADO / "quien.txt")
    if not K.CANDADO.is_dir() or "gl-ser" not in q.read_text(encoding="utf-8"):
        raise SystemExit("⛔ sin candado de este agente")
    out = K.Salida(BASE / f"SALIDA-computo-{n}.md")
    out.w(f"# ¿Go o Lua? (golandia 1012) · cómputo puro fuera del servidor · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado. Regenerable con `python investigacion/extra_lua_computo.py {n}`. "
          "50 de calentamiento y 300 medidas de cada función; mediana y p99 en ms. Lua: os.clock (CPU del proceso); Go: "
          "time.Now. Cada uno en un contenedor con 2 CPU y 1 GiB.\n")
    r = K.sh(["docker", "build", "-q", "-t", IMG, "-f", str(BASE / "computo" / "Dockerfile.computo"), str(BASE / "computo")],
             timeout=1800, check=True)
    filas, fases = [], []
    for nombre, cmd in [("Lua 5.5.1 (PUC)", ["lua5.5", "/computo.lua"]), ("LuaJIT", ["luajit", "/computo.lua"]),
                        ("LuaJIT -joff", ["luajit", "-joff", "/computo.lua"]), ("Go", ["computo-go"])]:
        r = K.sh(["docker", "run", "--name", f"gl-ser-1012-c-{len(filas)}", "--cpus", "2", "--memory", "1g", IMG] + cmd,
                 timeout=900, check=True)
        out.w("```")
        out.w(f"$ {' '.join(cmd)}")
        out.w(r.stdout.strip())
        out.w("```\n")
        for l in r.stdout.splitlines():
            if l.startswith("RESULTADO|"):
                filas.append(l.split("|")[1:])
            elif l.startswith("FASES|"):
                fases.append(l.split("|")[1:])
            elif "suma(200000)" in l and ("99863963591" not in l or "total = 9990000" not in l or "2.º id = 1000" not in l):
                out.w(f"⛔ {nombre} no devuelve lo mismo: se para.")
                raise SystemExit(1)
    out.w("| quién | /suma mediana | p99 | /trabajo mediana | p99 |")
    out.w("|---|---:|---:|---:|---:|")
    for f in filas:
        out.w(f"| {f[0]} | {f[1]} ms | {f[2]} ms | {f[3]} ms | {f[4]} ms |")
    out.w("\n/trabajo partido en fases (mediana de 300, ms):\n")
    out.w("| quién | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |")
    out.w("|---|---:|---:|---:|---:|")
    for f in fases:
        out.w(f"| {f[0]} | {f[1]} | {f[2]} | {f[3]} | {f[4]} |")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Contenedores ajenos: {K.ajenos() or 'ninguno'}.")


if __name__ == "__main__":
    main()
