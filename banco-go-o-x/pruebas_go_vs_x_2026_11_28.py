# -*- coding: utf-8 -*-
"""pruebas_go_vs_x_2026_11_28.py — la tanda «¿Go o X? Lo medí» del 2026-11-28 (golandia 983 Haskell, 984 D, 985 Nim y 1007
Julia), con el MISMO banco que 902-905 (pruebas_go_vs_x_2026_11_23.py → 879 → 865 → la revancha): mismo servidor de Go, mismo
contrato (/suma y /trabajo), servidores con 2 CPU y 1 GiB, `hey -c 16` con 4 CPU desde otro contenedor, la comprobación de que
todos devuelven lo mismo ANTES de medir (si no, se para), espera a que la máquina esté en reposo, latencia de una petición sola
y cómputo puro con el reloj de cada proceso.

No se copia nada del banco: se importa pruebas_go_vs_nativo_2026_11 y se le añaden las cuatro configuraciones. Lo que cambia:
  · TODOS los nombres de Docker llevan el prefijo gl-gxa-<id>- (contenedor, red, imágenes, y también los contenedores sueltos
    de hey, alpine y las versiones, que antes no tenían nombre): así se pueden borrar SIEMPRE por nombre;
  · TODO `docker run` lleva `--rm` y `--ulimit core=1`;
  · cada llamada a Docker tiene un tiempo máximo (una corrida de otro banco se colgó 4 h): si se pasa, se borran por nombre
    los contenedores gl-gxa-<id>- y la corrida se para (y se marca PARCIAL, no cuenta);
  · antes de medir se comprueba que no hay ningún `fab.py producir` ni render de Remotion vivo, y se vigila cada 15 s
    durante toda la corrida; si aparece uno, la corrida se marca PARCIAL.

⛔ Solo se ejecuta con el candado de medición tomado por este agente (`_logs/banco.lock`, con quien.txt).

    python investigacion/pruebas_go_vs_x_2026_11_28.py haskell|d|nim|julia <corrida>
        → recursos/pruebas-go-vs-<x>/SALIDA-corrida-<corrida>.md
"""
import itertools
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_go_vs_nativo_2026_11 as N  # noqa: E402

L, R = N.L, N.R
PRE = "gl-gxa"

L.X["haskell"] = dict(
    id=983, nombre="Haskell", carpeta="pruebas-go-vs-haskell", subred="10.98.3.0/24",
    construir=[("haskell", "cabal update + cabal build, optimization: 2 (GHC 9.14.1, warp + wai)", "Dockerfile.haskell", "haskell", "build")],
    # Compilado con -threaded -rtsopts: los núcleos los decide el RTS. Sin nada, UNA capacidad.
    variantes=[("haskell (1 capacidad, por defecto)", "haskell", {}),
               ("haskell, +RTS -N2", "haskell", {"GHCRTS": "-N2"}),
               ("haskell, +RTS -N (los que ve)", "haskell", {"GHCRTS": "-N"}),
               ("haskell, +RTS -N2 -A64m", "haskell", {"GHCRTS": "-N2 -A64m"})],
    bases={"haskell": "debian:bookworm-slim + libgmp + binario de GHC 9.14.1 (-O2 -threaded)"},
    binarios=[("haskell", "/servidor")],
    version=["docker", "run", "--rm", "--entrypoint", "bash", "gl-gxa-983-haskell:1-etapa", "-c",
             "ghc --version; tr '\\n' ' ' < /versiones.txt"])

L.X["d"] = dict(
    id=984, nombre="D", carpeta="pruebas-go-vs-d", subred="10.98.4.0/24",
    construir=[("d con ldc2", "dub build -b release --compiler=ldc2 (LDC 1.43.0, vibe-http)", "Dockerfile.d-ldc", "d-ldc", "build"),
               ("d con dmd", "dub build -b release --compiler=dmd (DMD 2.114.0, vibe-http)", "Dockerfile.d-dmd", "d-dmd", "build")],
    variantes=[("d ldc2 (1 hilo, por defecto)", "d-ldc", {}), ("d ldc2, HILOS=2", "d-ldc", {"HILOS": "2"}),
               ("d dmd (1 hilo)", "d-dmd", {})],
    bases={"d-ldc": "debian:trixie-slim + binario de ldc2 -O (vibe-http)",
           "d-dmd": "debian:trixie-slim + binario de dmd -O (vibe-http)"},
    binarios=[("d-ldc", "/servidor"), ("d-dmd", "/servidor")],
    version=[["docker", "run", "--rm", "--entrypoint", "bash", "gl-gxa-984-d-ldc:1-etapa", "-c",
              "ldc2 --version | head -2; cat /versiones.txt"],
             ["docker", "run", "--rm", "--entrypoint", "bash", "gl-gxa-984-d-dmd:1-etapa", "-c", "dmd --version | head -1"]])

L.X["nim"] = dict(
    id=985, nombre="Nim", carpeta="pruebas-go-vs-nim", subred="10.98.5.0/24",
    construir=[("nim -d:release", "nim c -d:release (Nim 2.4.2, std/asynchttpserver)", "Dockerfile.nim", "nim", "build"),
               ("nim (modo por defecto)", "nim c (sin -d:release)", "Dockerfile.nim-defecto", "nim-defecto", "build"),
               ("nim mummy -d:release", "nimble install mummy + nim c -d:release --threads:on", "Dockerfile.nim-mummy",
                "nim-mummy", "build")],
    variantes=[("nim asynchttpserver (1 hilo)", "nim", {}), ("nim sin -d:release", "nim-defecto", {}),
               ("nim mummy, HILOS=2", "nim-mummy", {"HILOS": "2"})],
    bases={"nim": "debian:trixie-slim + binario de nim c -d:release",
           "nim-defecto": "debian:trixie-slim + binario de nim c (sin -d:release)",
           "nim-mummy": "debian:trixie-slim + binario de nim c -d:release (mummy)"},
    binarios=[("nim", "/servidor"), ("nim-defecto", "/servidor"), ("nim-mummy", "/servidor")],
    version=["docker", "run", "--rm", "--entrypoint", "bash", "gl-gxa-985-nim-mummy:1-etapa", "-c",
             "nim --version | head -1; cat /versiones.txt"])

L.X["julia"] = dict(
    id=1007, nombre="Julia", carpeta="pruebas-go-vs-julia", subred="10.98.6.0/24",
    construir=[("julia", "Pkg.add(HTTP) + precompilar (Julia 1.13.4)", "Dockerfile.julia", "julia", None)],
    variantes=[("julia (1 hilo, por defecto)", "julia", {}), ("julia, -t 2", "julia", {"JULIA_NUM_THREADS": "2"})],
    bases={"julia": "julia:1.13.4 (runtime completo) + HTTP.jl precompilado"},
    binarios=[],
    version=["docker", "run", "--rm", "--entrypoint", "bash", "gl-gxa-1007-julia:1", "-c",
             "julia --version; cat /versiones.txt"])

ID = {"haskell": 983, "d": 984, "nim": 985, "julia": 1007}
ACTUAL = 0
PARCIAL = []          # motivos por los que la corrida no cuenta
_sh_viejo = None
_n = itertools.count(1)
T_BUILD, T_RUN, T_OTRO = 3600, 300, 180


def nombres_mios():
    r = subprocess.run(["docker", "ps", "-a", "--filter", f"name={PRE}-{ACTUAL}-", "--format", "{{.Names}}"],
                       capture_output=True, text=True, timeout=60)
    return [x for x in r.stdout.split() if x.startswith(f"{PRE}-{ACTUAL}-")]


def limpiar_mios():
    for nombre in nombres_mios():
        subprocess.run(["docker", "rm", "-f", nombre], capture_output=True, timeout=60)


def sh_rm(args, **kw):
    """`docker run` siempre con --rm, --ulimit core=1 y nombre gl-gxa-<id>-; cada llamada con tiempo máximo."""
    a = [str(x) for x in args]
    if a[:2] == ["docker", "run"]:
        extra = []
        if "--rm" not in a:
            extra.append("--rm")
        if "--ulimit" not in a:
            extra += ["--ulimit", "core=1"]
        if "--name" not in a:
            extra += ["--name", f"{PRE}-{ACTUAL}-aux-{next(_n)}"]
        a = a[:2] + extra + a[2:]
        kw.setdefault("timeout", T_RUN if "-d" not in a else T_OTRO)
    elif a[:2] == ["docker", "build"]:
        kw.setdefault("timeout", T_BUILD)
    else:
        kw.setdefault("timeout", T_OTRO)
    try:
        return _sh_viejo(a, **kw)
    except subprocess.TimeoutExpired:
        PARCIAL.append(f"tiempo agotado ({kw['timeout']} s) en: {' '.join(a)[:200]}")
        limpiar_mios()
        raise


def preparar(cfg):
    global _sh_viejo
    p = f"{PRE}-{cfg['id']}"
    L.PUERTO = 9000 + cfg["id"]
    L.MAPA.update({"srv": f"{p}-srv", "golandia-revancha-hey:1": f"{p}-hey:1", "9300:8080": f"{L.PUERTO}:8080"})
    R.RED = f"{p}-red"
    R.sh = L.sh
    L.urllib.request.urlopen = L.urlopen
    _sh_viejo = R.sh
    R.sh = sh_rm


def img(cfg, k):
    return f"{PRE}-{cfg['id']}-{k}:1"


def ajenos():
    yo = f"{PRE}-{ACTUAL}-"
    r = R.sh(["docker", "stats", "--no-stream", "--format", "{{.Name}}\t{{.CPUPerc}}"])
    return [tuple(l.split("\t")) for l in r.stdout.splitlines() if "\t" in l and not l.startswith(yo)]


def renders_vivos():
    # solo procesos python/node: un bash cuya línea de órdenes MENCIONA «producir» no es un render
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe' OR Name='node.exe'\" | Where-Object { $_.CommandLine "
          "-match 'fab\\.py.+producir|remotion.+render' } | ForEach-Object { $_.ProcessId }")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60)
        return [x for x in r.stdout.split() if x.isdigit()]
    except Exception as e:  # noqa: BLE001
        return [f"(no se pudo mirar: {e})"]


FIN_VIGILA = threading.Event()
VISTOS = []


def vigilar():
    while not FIN_VIGILA.wait(15):
        v = renders_vivos()
        if v:
            VISTOS.append(f"{datetime.now():%H:%M:%S} pid {','.join(v)}")


_w_viejo = R.w


def w(s=""):
    _w_viejo(s.replace("pruebas_go_vs_nativo_2026_11.py", "pruebas_go_vs_x_2026_11_28.py")
             .replace("(mismo banco que 865)", "(mismo banco que 902-905, 879 y 865)"))


def main():
    global ACTUAL
    x, corrida = sys.argv[1], sys.argv[2]
    ACTUAL = ID[x]
    quien = L.CANDADO / "quien.txt"
    if not L.CANDADO.is_dir() or "gl-gxa" not in quien.read_text(encoding="utf-8", errors="replace"):
        raise SystemExit("⛔ el candado no es de este agente: no se mide")
    for _ in range(120):
        if not renders_vivos():
            break
        print("[renders] hay un producir/render vivo: espero 30 s", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un render no terminó en 60 min: no se mide")
    R.w = w
    N.preparar, L.preparar, N.img, L.img, N.ajenos = preparar, preparar, img, img, ajenos
    base = L.REC / L.X[x]["carpeta"]
    salida = base / f"SALIDA-corrida-{corrida}.md"
    th = threading.Thread(target=vigilar, daemon=True)
    th.start()
    ok = False
    try:
        N.main()
        ok = True
    finally:
        FIN_VIGILA.set()
        limpiar_mios()
        R.sh(["docker", "network", "rm", R.RED])
        if VISTOS:
            PARCIAL.append("renders vivos durante la corrida: " + "; ".join(VISTOS[:10]))
        if not ok and not PARCIAL:
            PARCIAL.append("la corrida falló a medias (ver el error en el registro)")
        nota = (f"\nVigilancia de renders (fab.py producir / remotion render) cada 15 s durante toda la corrida: "
                f"{'ninguno vivo' if not VISTOS else 'VISTOS ' + '; '.join(VISTOS[:10])} "
                f"(pruebas_go_vs_x_2026_11_28.py, {datetime.now():%Y-%m-%d %H:%M}).\n")
        if PARCIAL:
            texto = ("# ⚠️ PARCIAL — esta corrida NO cuenta\n\n" + "\n".join(f"- {p}" for p in PARCIAL) + "\n\n"
                     + "\n".join(R.OUT) + "\n")
            salida = base / f"SALIDA-corrida-{corrida}-PARCIAL.md"
            salida.write_text(texto + nota, encoding="utf-8")
            if (base / f"SALIDA-corrida-{corrida}.md").exists() and ok:
                (base / f"SALIDA-corrida-{corrida}.md").unlink()
            print(f"[PARCIAL] {salida}")
        else:
            with open(salida, "a", encoding="utf-8") as f:
                f.write(nota)


if __name__ == "__main__":
    main()
