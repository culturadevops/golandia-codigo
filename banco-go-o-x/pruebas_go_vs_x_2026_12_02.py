# -*- coding: utf-8 -*-
"""pruebas_go_vs_x_2026_12_02.py — la tanda «¿Go o X? Lo medí» del 2026-12-02 (golandia: Lua, Clojure, F# y V). MISMO banco que 983-985 y 1007 (se importa pruebas_go_vs_x_2026_11_28 tal cual): mismo servidor
de Go, mismo contrato (/suma y /trabajo), servidores con 2 CPU y 1 GiB, `hey -c 16` con 4 CPU desde otro contenedor, la
comprobación de que todos devuelven lo mismo ANTES de medir, espera a reposo, vigilancia de renders cada 15 s, --rm,
--ulimit core=1 y tiempos máximos en cada llamada a Docker.

Lo único que cambia es el prefijo: TODO lo de Docker se llama gl-ser-<id>- (contenedor, red, imágenes y auxiliares), y el
candado tiene que ser de este agente (quien.txt con «gl-ser»).

    python investigacion/pruebas_go_vs_x_2026_12_02.py lua|clojure|fsharp|v <corrida>
        → recursos/pruebas-go-vs-<x>/SALIDA-corrida-<corrida>.md  (o …-PARCIAL.md si no cuenta)
"""
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_go_vs_x_2026_11_28 as B  # noqa: E402

N, L, R = B.N, B.L, B.R
B.PRE = "gl-ser"

L.X["lua"] = dict(
    id=1012, nombre="Lua", carpeta="pruebas-go-vs-lua", subred="10.99.12.0/24",
    construir=[("lua (OpenResty)", "FROM openresty:1.31.9.1-alpine + COPY del servidor (nada que compilar)", "Dockerfile.lua", "lua",
                None)],
    # OpenResty = nginx + LuaJIT. worker_processes: 1 es lo que trae su nginx.conf; «auto» = uno por núcleo que VE.
    variantes=[("lua, 1 proceso (por defecto)", "lua", {}),
               ("lua, 2 procesos", "lua", {"WORKERS": "2"}),
               ("lua, worker_processes auto", "lua", {"WORKERS": "auto"}),
               ("lua, 2 procesos, JIT apagado", "lua", {"WORKERS": "2", "JIT": "off"})],
    bases={"lua": "openresty/openresty:1.31.9.1-alpine (nginx + LuaJIT) + servidor.lua"},
    binarios=[],
    version=["docker", "run", "--rm", "--entrypoint", "cat", "gl-ser-1012-lua:1", "/versiones.txt"])

L.X["clojure"] = dict(
    id=1013, nombre="Clojure", carpeta="pruebas-go-vs-clojure", subred="10.99.13.0/24",
    construir=[("clojure (uberjar AOT)", "clojure -P + tools.build: compile-clj + uber (Clojure 1.12.8, Ring + Jetty)",
                "Dockerfile.clojure", "clojure", "build"),
               ("clojure sin AOT", "clojure -P (solo bajar dependencias; compila al arrancar)", "Dockerfile.clojure-src",
                "clojure-src", None)],
    # Con 1 GiB la JVM no se considera «server-class» y elige SerialGC (lo enseña SALIDA-demos.md); la 2.ª variante fuerza G1.
    variantes=[("clojure (uberjar AOT, por defecto)", "clojure", {}),
               ("clojure, G1", "clojure", {"JAVA_TOOL_OPTIONS": "-XX:+UseG1GC"}),
               ("clojure sin AOT (clojure -M)", "clojure-src", {})],
    bases={"clojure": "eclipse-temurin:25-jre + servidor.jar (Clojure, Ring y Jetty dentro)",
           "clojure-src": "clojure:temurin-25-tools-deps (JDK + CLI de Clojure + dependencias) + código fuente"},
    binarios=[("clojure", "/servidor.jar")],
    version=["docker", "run", "--rm", "--entrypoint", "bash", "gl-ser-1013-clojure:1-etapa", "-c",
             "clojure --version; java -version 2>&1 | head -1; "
             "echo 'Clojure 1.12.8 · ring-jetty-adapter 1.15.6 · runtime eclipse-temurin:25-jre'"])

L.X["fsharp"] = dict(
    id=1014, nombre="F#", carpeta="pruebas-go-vs-fsharp", subred="10.99.14.0/24",
    construir=[("f# (JIT)", "dotnet restore + dotnet publish -c Release (.NET 11, ASP.NET Core)", "Dockerfile.fsharp", "fsharp",
                "build"),
               ("f# Native AOT", "apt install clang + dotnet publish -p:PublishAot=true", "Dockerfile.fsharp-aot", "fsharp-aot",
                "build")],
    # ASP.NET Core usa Server GC por defecto; DOTNET_gcServer=0 lo cambia por el de estación de trabajo.
    variantes=[("f# (JIT, por defecto)", "fsharp", {}),
               ("f# (JIT), GC de estación", "fsharp", {"DOTNET_gcServer": "0"}),
               ("f# Native AOT", "fsharp-aot", {})],
    bases={"fsharp": "mcr.microsoft.com/dotnet/aspnet:11.0 + servidor.dll",
           "fsharp-aot": "mcr.microsoft.com/dotnet/runtime-deps:11.0 + binario nativo"},
    binarios=[("fsharp", "/app/servidor.dll"), ("fsharp-aot", "/servidor")],
    version=["docker", "run", "--rm", "--entrypoint", "bash", "gl-ser-1014-fsharp:1-etapa", "-c",
             "dotnet --version; dotnet --list-runtimes | grep AspNetCore; "
             "grep -h -o 'FSharp.Core/[0-9.]*' /src/obj/project.assets.json | head -1"])

L.X["v"] = dict(
    id=1015, nombre="V", carpeta="pruebas-go-vs-v", subred="10.99.15.0/24",
    construir=[("v -prod", "apt install gcc + v_linux.zip 0.5.2 + v -prod (gcc -O3)", "Dockerfile.v", "v", "build"),
               ("v (sin -prod)", "apt install gcc + v_linux.zip 0.5.2 + v (modo por defecto)", "Dockerfile.v-defecto", "v-defecto",
                "build")],
    # veb: nr_workers = HILOS (por defecto 1).
    variantes=[("v -prod, 1 hilo (por defecto)", "v", {}), ("v -prod, HILOS=2", "v", {"HILOS": "2"}),
               ("v sin -prod, HILOS=2", "v-defecto", {"HILOS": "2"})],
    bases={"v": "debian:trixie-slim + binario de v -prod", "v-defecto": "debian:trixie-slim + binario de v (sin -prod)"},
    binarios=[("v", "/servidor"), ("v-defecto", "/servidor")],
    version=["docker", "run", "--rm", "--entrypoint", "bash", "gl-ser-1015-v:1-etapa", "-c", "v version; gcc --version | head -1"])

B.ID.update({"lua": 1012, "clojure": 1013, "fsharp": 1014, "v": 1015})


def main():
    x, corrida = sys.argv[1], sys.argv[2]
    B.ACTUAL = B.ID[x]
    quien = L.CANDADO / "quien.txt"
    if not L.CANDADO.is_dir() or "gl-ser" not in quien.read_text(encoding="utf-8", errors="replace"):
        raise SystemExit("⛔ el candado no es de este agente: no se mide")
    for _ in range(240):
        if not B.renders_vivos():
            break
        print("[renders] hay un producir/render vivo: espero 30 s (con el candado tomado)", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un render no terminó en 120 min: no se mide")
    R.w = B.w
    N.preparar, L.preparar, N.img, L.img, N.ajenos = B.preparar, B.preparar, B.img, B.img, B.ajenos
    base = L.REC / L.X[x]["carpeta"]
    th = threading.Thread(target=B.vigilar, daemon=True)
    th.start()
    ok = False
    try:
        N.main()
        ok = True
    finally:
        B.FIN_VIGILA.set()
        B.limpiar_mios()
        R.sh(["docker", "network", "rm", R.RED])
        if B.VISTOS:
            B.PARCIAL.append("renders vivos durante la corrida: " + "; ".join(B.VISTOS[:10]))
        if not ok and not B.PARCIAL:
            B.PARCIAL.append("la corrida falló a medias (ver el error en el registro)")
        nota = (f"\nVigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: "
                f"{'ninguno vivo' if not B.VISTOS else 'VISTOS ' + '; '.join(B.VISTOS[:10])} "
                f"(pruebas_go_vs_x_2026_12_02.py, prefijo gl-ser, {datetime.now():%Y-%m-%d %H:%M}).\n")
        if B.PARCIAL:
            texto = ("# ⚠️ PARCIAL — esta corrida NO cuenta\n\n" + "\n".join(f"- {p}" for p in B.PARCIAL) + "\n\n"
                     + "\n".join(R.OUT) + "\n")
            salida = base / f"SALIDA-corrida-{corrida}-PARCIAL.md"
            salida.write_text(texto + nota, encoding="utf-8")
            if (base / f"SALIDA-corrida-{corrida}.md").exists() and ok:
                (base / f"SALIDA-corrida-{corrida}.md").unlink()
            print(f"[PARCIAL] {salida}")
        else:
            with open(base / f"SALIDA-corrida-{corrida}.md", "a", encoding="utf-8") as f:
                f.write(nota)


def _w(s=""):
    B._w_viejo(s.replace("pruebas_go_vs_nativo_2026_11.py", "pruebas_go_vs_x_2026_12_02.py")
               .replace("(mismo banco que 865)", "(mismo banco que 983-985, 1007, 902-905 y 865)"))


B.w = _w

if __name__ == "__main__":
    main()
