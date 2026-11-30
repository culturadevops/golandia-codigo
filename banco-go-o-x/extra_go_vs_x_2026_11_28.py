# -*- coding: utf-8 -*-
"""extra_go_vs_x_2026_11_28.py — mediciones extra de la tanda 983/984/985/1007, para AISLAR la causa de un resultado del banco
antes de contarlo (memoria: «el banco también falla»). Mismo banco y mismas reglas que pruebas_go_vs_x_2026_11_28.py (se importa:
prefijo gl-gxa-<id>-, --rm, --ulimit core=1, tiempos máximos, candado obligatorio), pero solo /trabajo a tope y el cómputo puro,
con las variantes de abajo. Usa las imágenes que dejó el banco (no reconstruye nada salvo hey y Go).

    python investigacion/extra_go_vs_x_2026_11_28.py d|haskell|nim|julia <n>   → recursos/pruebas-go-vs-<x>/SALIDA-extra-<n>.md
"""
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_go_vs_x_2026_11_28 as B  # noqa: E402

N, L, R, GX = B.N, B.L, B.R, B.L.GX

EXTRA = {
    # D: con 16 clientes /trabajo se hunde a ~40 pet/s aunque una sola tarde ~5 ms. Sospecha: el recolector. DRT_GCOPT cambia sus
    # opciones sin recompilar (el servidor lleva rt_envvars_enabled). parallel:N = hilos de marcado (por defecto, núcleos - 1).
    "d": [("d ldc2 (por defecto)", "d-ldc", {}),
          ("d ldc2, gcopt parallel:0", "d-ldc", {"DRT_GCOPT": "parallel:0"}),
          ("d ldc2, gcopt parallel:1", "d-ldc", {"DRT_GCOPT": "parallel:1"}),
          ("d ldc2, gcopt minPoolSize:64", "d-ldc", {"DRT_GCOPT": "minPoolSize:64"}),
          ("d ldc2, HILOS=2 + parallel:0", "d-ldc", {"HILOS": "2", "DRT_GCOPT": "parallel:0"})],
    # Haskell: /suma tarda ~3 veces lo de Go en el cómputo puro. ¿Es `mod`? SUMA=rem usa `rem` (mismo resultado sin signo).
    "haskell": [("haskell, +RTS -N2", "haskell", {"GHCRTS": "-N2"}),
                ("haskell, +RTS -N2, SUMA=rem", "haskell", {"GHCRTS": "-N2", "SUMA": "rem"})],
    # Julia: -t 2 no cambia nada. HTTP.jl atiende cada conexión en el grupo de hilos INTERACTIVO (Threads.@spawn :interactive,
    # src/HTTP.jl), y -t 2 solo agranda el grupo default. "1,2" = 1 default + 2 interactivos.
    "julia": [("julia, -t 2", "julia", {"JULIA_NUM_THREADS": "2"}),
              ("julia, -t 1,2 (2 interactivos)", "julia", {"JULIA_NUM_THREADS": "1,2"})],
}
RUTAS = {"d": ["trabajo"], "haskell": ["suma"], "julia": ["trabajo", "suma"]}
PERFIL = {  # una corrida corta con el perfil del recolector: se para el contenedor y se lee lo que imprime al salir
    "d": [("d ldc2 (por defecto)", "d-ldc", {"DRT_GCOPT": "profile:1"}),
          ("d ldc2, parallel:0", "d-ldc", {"DRT_GCOPT": "profile:1 parallel:0"})],
}


def perfil(x):
    R.w("## Perfil del recolector: 10 s de /trabajo a tope y se para el servidor (lo imprime el runtime al salir)\n")
    for nombre, k, env in PERFIL.get(x, []):
        t0 = R.arrancar(nombre, B.img(L.X[x], k), env, puerto=9300)
        R.esperar_200(9300, t0)
        R.hey(f"http://srv:8080/trabajo?n={R.N_TRABAJO}", 10)
        R.sh(["docker", "stop", "-t", "20", "srv"])
        time.sleep(1)
        R.w(f"**{nombre}** (`DRT_GCOPT={env['DRT_GCOPT']}`): lo leyó `docker logs` antes de que --rm borrara el contenedor:\n")
        R.w("```")
        R.w("\n".join(LOGS.get("srv", ["(sin salida)"])))
        R.w("```\n")


LOGS = {}


def main():
    x, n = sys.argv[1], sys.argv[2]
    B.ACTUAL = B.ID[x]
    cfg = L.X[x]
    quien = L.CANDADO / "quien.txt"
    if not L.CANDADO.is_dir() or "gl-gxa" not in quien.read_text(encoding="utf-8", errors="replace"):
        raise SystemExit("⛔ el candado no es de este agente: no se mide")
    for _ in range(120):  # con el candado tomado, se espera dentro a que termine el render (hasta 60 min)
        if not B.renders_vivos():
            break
        print("[renders] hay un producir/render vivo: espero 30 s", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un render no terminó en 60 min: no se mide")
    N.ajenos = B.ajenos
    B.preparar(cfg)
    R.OUT.clear()
    base = L.REC / cfg["carpeta"]
    R.sh(["docker", "network", "rm", R.RED])
    R.sh(["docker", "network", "create", "--subnet", cfg["subred"], R.RED])
    L.GO_DF.write_text(GX.GO_DF, encoding="utf-8")
    R.sh(["docker", "build", "-q", "-f", str(L.HEY_CTX / "Dockerfile.hey"), "-t", L.MAPA["golandia-revancha-hey:1"], str(L.HEY_CTX)])
    R.sh(["docker", "build", "-q", "-f", str(L.GO_DF), "-t", B.img(cfg, "go"), str(GX.GO_SRC)])
    R.w(f"# SALIDA-extra — golandia {cfg['id']} ({cfg['nombre']}), medición {n}\n")
    R.w(f"> {datetime.now():%Y-%m-%d %H:%M}, con el candado tomado. Regenerable con "
        f"`python investigacion/extra_go_vs_x_2026_11_28.py {x} {n}`. Mismo banco (2 CPU, 1 GiB, hey -c 16).\n")
    N.esperar_reposo(cfg)
    R.VARIANTES[:] = [("go", B.img(cfg, "go"), {})] + [(a, B.img(cfg, k), e) for a, k, e in EXTRA[x]]
    R.mismo_resultado()
    for ruta in RUTAS[x]:
        GX.carga_max(ruta, R.N_TRABAJO if ruta == "trabajo" else R.N_SUMA, f"A · /{ruta} a tope con cada opción")
    L.computo()
    if x in PERFIL:
        viejo = R.sh

        def sh_logs(args, **kw):  # antes de parar el servidor, guarda sus logs (el --rm lo borra al salir)
            if args[:2] == ["docker", "stop"]:
                import subprocess
                p = subprocess.Popen(["docker", "logs", "-f", L.MAPA["srv"]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, encoding="utf-8", errors="replace")
                r = viejo(args, **kw)
                try:
                    salida = p.communicate(timeout=30)[0]
                except Exception:  # noqa: BLE001
                    p.kill()
                    salida = p.communicate()[0]
                LOGS["srv"] = [l for l in salida.splitlines() if l.strip() and "LISTO" not in l and "Listening" not in l
                               and "WRN" not in l][-25:]
                return r
            return viejo(args, **kw)

        R.sh = sh_logs
        perfil(x)
        R.sh = viejo
    B.limpiar_mios()
    R.sh(["docker", "network", "rm", R.RED])
    (base / f"SALIDA-extra-{n}.md").write_text("\n".join(R.OUT) + "\n", encoding="utf-8")
    print(f"[ok] {base / f'SALIDA-extra-{n}.md'}")


if __name__ == "__main__":
    main()
