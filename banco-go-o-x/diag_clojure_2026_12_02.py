# -*- coding: utf-8 -*-
"""diag_clojure_2026_12_02.py — golandia 1013: ¿por qué Clojure atiende ~44 pet/s en /trabajo a tope si UNA petición cuesta
~12,7 ms de cómputo (con 2 núcleos daría para ~150)? Dos pruebas, con la imagen que dejó extra_ser_2026_12_02.py:
  1) la misma carga con 1, 2, 4 y 16 clientes: si con pocos clientes rinde y con 16 se hunde, el problema es la concurrencia;
  2) /trabajo a tope 20 s con -Xlog:gc: cuántas pausas del recolector y cuánto suman.
Mismo banco y reglas (prefijo gl-ser-1013-, --rm, --ulimit core=1, tiempos máximos, candado de este agente).

    python investigacion/diag_clojure_2026_12_02.py <n>   → recursos/pruebas-go-vs-clojure/SALIDA-diag-<n>.md
"""
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_go_vs_x_2026_12_02 as S  # noqa: E402

B, N, L, R = S.B, S.N, S.L, S.R
URL = f"http://srv:8080/trabajo?n=20000"


def hey(c, seg):
    r = R.sh(["docker", "run", "--rm", "--network", R.RED, "--cpus", "4", "golandia-revancha-hey:1", "-z", f"{seg}s", "-c", str(c),
              URL], timeout=seg + 120)
    t = r.stdout
    rps = float(re.search(r"Requests/sec:\s+([\d.]+)", t).group(1))
    p50 = float(re.search(r"\s50% in ([\d.]+) secs", t).group(1)) * 1000
    cods = re.findall(r"\[(\d+)\]\s+(\d+) responses", t)
    assert cods and all(c_ == "200" for c_, _ in cods), cods
    return rps, p50


def main():
    n = sys.argv[1]
    B.ACTUAL = 1013
    cfg = L.X["clojure"]
    quien = L.CANDADO / "quien.txt"
    if not L.CANDADO.is_dir() or "gl-ser" not in quien.read_text(encoding="utf-8", errors="replace"):
        raise SystemExit("⛔ el candado no es de este agente: no se mide")
    for _ in range(240):
        if not B.renders_vivos():
            break
        print("[renders] render vivo: espero 30 s (con el candado tomado)", flush=True)
        time.sleep(30)
    B.preparar(cfg)
    R.OUT.clear()
    base = L.REC / cfg["carpeta"]
    try:
        R.sh(["docker", "network", "rm", R.RED])
        R.sh(["docker", "network", "create", "--subnet", cfg["subred"], R.RED])
        R.w(f"# SALIDA-diag — golandia 1013 (Clojure), diagnóstico {n}\n")
        R.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado. Regenerable con `python investigacion/diag_clojure_2026_12_02.py {n}`. "
            "Servidor con 2 CPU y 1 GiB; /trabajo?n=20000; cada medida 15 s tras 5 s de calentamiento.\n")
        N.esperar_reposo(cfg)
        R.w("## 1 · Misma carga con 1, 2, 4 y 16 clientes\n")
        R.w("| servidor | clientes | pet/s | p50 |")
        R.w("|---|---:|---:|---:|")
        for nombre, img, env in [("go", B.img(cfg, "go"), {}), ("clojure (por defecto)", B.img(cfg, "clojure"), {}),
                                 ("clojure, comparador a mano", B.img(cfg, "clojure"), {"ORDEN": "comparador"})]:
            for c in (1, 2, 4, 16):
                t0 = R.arrancar(nombre, img, env, puerto=9300)
                R.esperar_200(9300, t0)
                hey(c, 5)
                rps, p50 = hey(c, 15)
                R.sh(["docker", "rm", "-f", "srv"])
                R.w(f"| {nombre} | {c} | {rps:.0f} | {p50:.1f} ms |")
        R.w()
        R.w("## 2 · El recolector durante 20 s de /trabajo a tope (16 clientes), con -Xlog:gc\n")
        R.w("| variante | recolector | pausas | suma de pausas | pet/s |")
        R.w("|---|---|---:|---:|---:|")
        for nombre, env in [("clojure (por defecto)", {}), ("clojure, G1", {"G1": "1"}),
                            ("clojure, comparador a mano", {"ORDEN": "comparador"})]:
            opts = "-Xlog:gc:stderr" + (" -XX:+UseG1GC" if env.pop("G1", None) else "")
            e = dict(env, JAVA_TOOL_OPTIONS=opts)
            t0 = R.arrancar(nombre, B.img(cfg, "clojure"), e, puerto=9300)
            R.esperar_200(9300, t0)
            hey(16, 5)
            antes = R.sh(["docker", "logs", "srv"])
            n0 = len(re.findall(r"Pause", antes.stdout + antes.stderr))
            rps, _ = hey(16, 20)
            log = R.sh(["docker", "logs", "srv"])
            txt = log.stdout + log.stderr
            pausas = [float(x) for x in re.findall(r"Pause.*?([\d.]+)ms", txt)][n0:]
            gc = re.search(r"Using (\w+)", txt)
            R.sh(["docker", "rm", "-f", "srv"])
            R.w(f"| {nombre} | {gc.group(1) if gc else '?'} | {len(pausas)} | {sum(pausas) / 1000:.2f} s de 20 s | {rps:.0f} |")
            muestra = [l for l in txt.splitlines() if "Pause" in l][n0:n0 + 3]
            R.w("\n```\n" + "\n".join(muestra) + "\n```\n")
    finally:
        B.limpiar_mios()
        R.sh(["docker", "network", "rm", R.RED])
        (base / f"SALIDA-diag-{n}.md").write_text("\n".join(R.OUT) + "\n", encoding="utf-8")
    print(f"[ok] {base / f'SALIDA-diag-{n}.md'}")


if __name__ == "__main__":
    main()
