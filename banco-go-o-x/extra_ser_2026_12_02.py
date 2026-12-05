# -*- coding: utf-8 -*-
"""extra_ser_2026_12_02.py — mediciones extra de la tanda del 2026-12-02 (Lua, Clojure, F#, V), para AISLAR la causa de un
resultado del banco antes de contarlo. Mismo banco y reglas que pruebas_go_vs_x_2026_12_02.py (prefijo gl-ser-<id>-, --rm,
--ulimit core=1, tiempos máximos, candado de este agente, espera dentro si hay un render). Reconstruye la imagen de X (el
código fuente ganó opciones que NO cambian el comportamiento por defecto) y mide solo lo que hace falta.

    python investigacion/extra_ser_2026_12_02.py clojure <n>   → recursos/pruebas-go-vs-clojure/SALIDA-extra-<n>.md
"""
import json
import statistics
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_go_vs_x_2026_12_02 as S  # noqa: E402

B, N, L, R = S.B, S.N, S.L, S.R
GX = L.GX

EXTRA = {
    # Clojure: /trabajo a tope 45 pet/s con 12,7 ms de cómputo. ¿El montón de 256 MiB (1/4 de 1 GiB)? ¿El orden con juxt?
    "clojure": [("clojure (por defecto)", "clojure", {}),
                ("clojure, MaxRAMPercentage=75", "clojure", {"JAVA_TOOL_OPTIONS": "-XX:MaxRAMPercentage=75"}),
                ("clojure, comparador a mano", "clojure", {"ORDEN": "comparador"}),
                ("clojure, comparador + MaxRAMPercentage=75", "clojure",
                 {"ORDEN": "comparador", "JAVA_TOOL_OPTIONS": "-XX:MaxRAMPercentage=75"})],
}
EXTRA["fsharp"] = [  # F#: ¿y si se escribe con lo funcional de F# (Map inmutable + List.sortWith) en vez de Dictionary?
    ("f# JIT, Dictionary (por defecto)", "fsharp", {}), ("f# JIT, Map de F#", "fsharp", {"MAPA": "fsharp"}),
    ("f# Native AOT, Dictionary", "fsharp-aot", {}), ("f# Native AOT, Map de F#", "fsharp-aot", {"MAPA": "fsharp"})]
RECONSTRUIR = {"clojure": [("Dockerfile.clojure", "clojure")],
               "fsharp": [("Dockerfile.fsharp", "fsharp"), ("Dockerfile.fsharp-aot", "fsharp-aot")]}
FASES = {"clojure": [("clojure, sort-by + juxt (por defecto)", "clojure", {}),
                     ("clojure, comparador a mano", "clojure", {"ORDEN": "comparador"})]}


def fases(x):
    cal, n = 50, 300
    R.w("## C · /trabajo partido en fases (ruta /fases, de una en una; mediana de 300 en ms)\n")
    R.w("| variante | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |")
    R.w("|---|---:|---:|---:|---:|")
    for nombre, k, env in FASES.get(x, []):
        t0 = R.arrancar(nombre, B.img(L.X[x], k), env, puerto=9300)
        R.esperar_200(9300, t0)
        cols = {c: [] for c in ("mapa", "recorrer", "ordenar", "json")}
        for i in range(cal + n):
            j = json.loads(urllib.request.urlopen(f"http://127.0.0.1:9300/fases?n={R.N_TRABAJO}", timeout=60).read())
            assert j["total"] == 9990000, j
            if i >= cal:
                for c in cols:
                    cols[c].append(j[c])
        R.sh(["docker", "rm", "-f", "srv"])
        R.w(f"| {nombre} | " + " | ".join(f"{statistics.median(cols[c]):.3f}" for c in cols) + " |")
    R.w()


def main():
    x, n = sys.argv[1], sys.argv[2]
    B.ACTUAL = B.ID[x]
    cfg = L.X[x]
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
    N.ajenos = B.ajenos
    B.preparar(cfg)
    R.OUT.clear()
    base = L.REC / cfg["carpeta"]
    try:
        R.sh(["docker", "network", "rm", R.RED])
        R.sh(["docker", "network", "create", "--subnet", cfg["subred"], R.RED])
        L.GO_DF.write_text(GX.GO_DF, encoding="utf-8")
        R.sh(["docker", "build", "-q", "-f", str(L.HEY_CTX / "Dockerfile.hey"), "-t", L.MAPA["golandia-revancha-hey:1"],
              str(L.HEY_CTX)])
        R.sh(["docker", "build", "-q", "-f", str(L.GO_DF), "-t", B.img(cfg, "go"), str(GX.GO_SRC)])
        for df, k in RECONSTRUIR.get(x, []):
            r = R.sh(["docker", "build", "-q", "-f", str(base / df), "-t", B.img(cfg, k), str(base)])
            assert r.returncode == 0, r.stderr[-2000:]
        R.w(f"# SALIDA-extra — golandia {cfg['id']} ({cfg['nombre']}), medición {n}\n")
        R.w(f"> {datetime.now():%Y-%m-%d %H:%M}, con el candado tomado. Regenerable con "
            f"`python investigacion/extra_ser_2026_12_02.py {x} {n}`. Mismo banco (2 CPU, 1 GiB, hey -c 16). La imagen de {x} se "
            "reconstruye: el código ganó opciones (variables de entorno) que no cambian lo que hace por defecto.\n")
        N.esperar_reposo(cfg)
        R.VARIANTES[:] = [("go", B.img(cfg, "go"), {})] + [(a, B.img(cfg, k), e) for a, k, e in EXTRA[x]]
        R.mismo_resultado()
        GX.carga_max("trabajo", R.N_TRABAJO, "A · /trabajo a tope con cada opción")
        L.computo()
        fases(x)
    finally:
        B.limpiar_mios()
        R.sh(["docker", "network", "rm", R.RED])
        (base / f"SALIDA-extra-{n}.md").write_text("\n".join(R.OUT) + "\n", encoding="utf-8")
    print(f"[ok] {base / f'SALIDA-extra-{n}.md'}")


if __name__ == "__main__":
    main()
