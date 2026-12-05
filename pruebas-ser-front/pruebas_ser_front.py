# -*- coding: utf-8 -*-
"""pruebas_ser_front.py — golandia 1024, «Alpine.js, htmx 4 o Datastar con un backend en Go». Lo medí.

El MISMO servidor Go (recursos/pruebas-ser-front/servidor, net/http + datastar-go v1.2.2) con tres páginas que hacen lo mismo:
buscador en vivo sobre 1.000 paquetes y lista de tareas. Alpine.js 3.17.6 (JSON, pinta el navegador), htmx 4.0.2 (fragmentos de
HTML), Datastar 1.0.5 (eventos SSE). Servidor en Docker con --cpus 1 --memory 256m, publicado en 127.0.0.1:18090.
  1. Navegador (navegador.js, Chromium sin ventana de Playwright, en Windows): 10 cargas en frío por página; 3 vueltas de
     escribir «http-cl» letra a letra y agregar 20 tareas, con el tiempo de cada interacción hasta que el DOM cambia, y las
     peticiones y bytes. El texto final de cada página debe ser igual en las tres o se para.
  2. Servidor (carga, cliente Go en otro contenedor, 16 a la vez): 20.000 búsquedas «http» contra el endpoint de cada página,
     3 veces; peticiones/s, bytes por respuesta y CPU del servidor (cgroup).
  3. Tamaños: cada librería tal cual y con gzip; líneas de cada página y de los handlers de Go de cada una.

    python investigacion/ser_candado.py "front 1" -- python investigacion/pruebas_ser_front.py 1 → recursos/pruebas-ser-front/SALIDA-corrida-1.md
"""
import gzip
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402
from muestreo import Muestreo  # noqa: E402

K.P = "gl-ser"
BASE = K.REC / "pruebas-ser-front"
RED = "gl-ser-front"
SRV = "gl-ser-front-srv"
PAGS = ["alpine", "htmx", "datastar"]
LIBS = {"alpine": "alpine-3.17.6.min.js", "htmx": "htmx-4.0.2.min.js", "datastar": "datastar-1.0.5.js"}
URLS = {"alpine": "/api/buscar?q=http", "htmx": "/htmx/buscar?q=http",
        "datastar": "/datastar/buscar?datastar=%7B%22q%22%3A%22http%22%7D"}
REPS, N, C = 3, 20000, 16


def lineas_handlers():
    """Líneas de main.go dentro de cada bloque «// ── Alpine», «// ── htmx», «// ── Datastar» (sin vacías ni comentarios)."""
    txt = (BASE / "servidor" / "main.go").read_text(encoding="utf-8").splitlines()
    marcas = {"alpine": "// ── Alpine", "htmx": "// ── htmx", "datastar": "// ── Datastar"}
    pos = {k: next(i for i, l in enumerate(txt) if l.strip().startswith(v)) for k, v in marcas.items()}
    fin = next(i for i, l in enumerate(txt) if l.strip().startswith('addr := ":8080"'))
    orden = sorted(pos, key=pos.get)
    out = {}
    for j, k in enumerate(orden):
        hasta = pos[orden[j + 1]] if j + 1 < len(orden) else fin
        out[k] = sum(1 for l in txt[pos[k] + 1:hasta] if l.strip() and not l.strip().startswith("//"))
    return out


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
    K.sh(["docker", "build", "-q", "-f", str(BASE / "servidor" / "Dockerfile"), "-t", "gl-ser-front-srv:1", str(BASE)],
         timeout=1800, check=True)
    K.sh(["docker", "build", "-q", "-t", "gl-ser-front-carga:1", str(BASE / "carga")], timeout=1800, check=True)
    out = K.Salida(BASE / f"SALIDA-corrida-{n}.md")
    out.w(f"# Alpine.js, htmx 4 o Datastar con Go · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo al empezar: ninguno. Regenerable con "
          f"`python investigacion/pruebas_ser_front.py {n}`. Servidor Go: 1 CPU y 256 MiB. Navegador: Chromium sin ventana en "
          f"Windows. Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    gm = K.sh(["docker", "run", "--name", "gl-ser-front-v", "--entrypoint", "cat", "gl-ser-front-srv:1", "/go.mod"]).stdout
    out.w("## 0 · Versiones y tamaños\n")
    out.w("- servidor: " + " · ".join(l.strip() for l in gm.splitlines() if re.search(r"datastar-go |^go ", l.strip())))
    out.w("\n| página | librería | bytes | con gzip (nivel 9) | líneas de la página HTML | líneas de Go de sus handlers |")
    out.w("|---|---|---:|---:|---:|---:|")
    lh = lineas_handlers()
    for p in PAGS:
        b = (BASE / "estatico" / "js" / LIBS[p]).read_bytes()
        html = (BASE / "estatico" / f"{p}.html").read_text(encoding="utf-8").splitlines()
        out.w(f"| {p} | `{LIBS[p]}` | {len(b)} | {len(gzip.compress(b, 9))} | {sum(1 for l in html if l.strip())} | {lh[p]} |")

    K.sh(["docker", "network", "create", "--subnet", "10.90.22.0/24", RED], timeout=60)
    K.rm(SRV)
    K.sh(["docker", "run", "-d", "--name", SRV, "--network", RED, "--cpus", "1", "--memory", "256m", "-p",
          "127.0.0.1:18090:8080", "gl-ser-front-srv:1"], check=True, timeout=120)
    try:
        for _ in range(100):
            if K.sh(["docker", "run", "--name", "gl-ser-front-carga", "--network", RED, "gl-ser-front-carga:1", "-url",
                     f"http://{SRV}:8080/api/buscar?q=x", "-n", "1", "-c", "1"]).returncode == 0:
                break
            time.sleep(0.3)
        orden = PAGS[n % 3:] + PAGS[:n % 3]
        out.w(f"\nOrden de esta corrida: {' → '.join(orden)}\n")

        # 1 · navegador
        js = BASE / f"_nav-corrida-{n}.json"
        r = subprocess.run(["node", str(BASE / "navegador.js"), "http://127.0.0.1:18090", str(js), ",".join(orden)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
        if r.returncode != 0:
            raise SystemExit(f"⛔ navegador:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        NV = json.loads(js.read_text(encoding="utf-8"))
        out.w(f"## 1 · En el navegador (Chromium {NV['version']}, sin ventana)\n")
        out.w("| página | peticiones al cargar | bytes transferidos | bytes de JS | DOMContentLoaded ms | load ms | "
              "ms por letra (mediana) | ms por letra (p90) | bytes por letra | ms por tarea (mediana) | bytes por tarea |")
        out.w("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        fines = {}
        for p in PAGS:
            P = NV["paginas"][p]
            cg = P["cargas"]
            letras = sorted(x for v in P["vueltas"] for x in v["letras"])
            tareas = sorted(x for v in P["vueltas"] for x in v["tareas"])
            bl = K.mediana([v["red_busqueda"]["bytes"] / len(v["letras"]) for v in P["vueltas"]])
            bt = K.mediana([v["red_tareas"]["bytes"] / len(v["tareas"]) for v in P["vueltas"]])
            pl = K.mediana([v["red_busqueda"]["peticiones"] for v in P["vueltas"]])
            out.w(f"| {p} | {K.mediana([c['peticiones'] for c in cg]):.0f} | {K.mediana([c['bytes'] for c in cg]):.0f} | "
                  f"{K.mediana([c['js'] for c in cg]):.0f} | {K.mediana([c['dcl'] for c in cg]):.1f} | "
                  f"{K.mediana([c['load'] for c in cg]):.1f} | {K.mediana(letras):.2f} | {letras[int(len(letras) * 0.9)]:.2f} | "
                  f"{bl:.0f} | {K.mediana(tareas):.2f} | {bt:.0f} |")
            out.w(f"<!-- {p}: peticiones durante las {len(P['vueltas'][0]['letras'])} letras (mediana de vueltas): {pl:.0f} -->")
            fines[p] = P["vueltas"][-1]["fin"]
        out.w("\n- texto final de #resultados y #tareas (última vuelta):")
        for p in PAGS:
            out.w(f"  - {p}: `{fines[p]['resultados'][:160]}…` · {len(fines[p]['tareas'])} tareas, la última "
                  f"`{fines[p]['tareas'][-1] if fines[p]['tareas'] else ''}` · campo de texto tras agregar: `{fines[p]['texto']}`")
        sin_esp = lambda t: re.sub(r"\s+", "", t)  # Alpine deja saltos de línea de la plantilla: se comparan sin espacios
        if len({sin_esp(f["resultados"]) for f in fines.values()}) != 1 or len({tuple(f["tareas"]) for f in fines.values()}) != 1:
            out.w("\n⛔ las tres páginas NO muestran lo mismo: se para.")
            raise SystemExit(1)
        out.w("\n✅ Las tres páginas muestran el mismo texto en resultados y tareas (comparado sin espacios en blanco).\n")

        # 2 · servidor
        out.w("## 2 · En el servidor (20.000 búsquedas «http», 16 a la vez, cliente Go en otro contenedor)\n")
        out.w("| vuelta | página | peticiones/s | p50 µs | p99 µs | bytes por respuesta | Content-Type | CPU-s servidor | "
              "µs de CPU por petición | errores |")
        out.w("|---|---|---:|---:|---:|---:|---|---:|---:|---:|")
        S = {}
        for rep in range(1, REPS + 1):
            for p in orden:
                with Muestreo(SRV) as mu:
                    r = K.sh(["docker", "run", "--name", "gl-ser-front-carga", "--network", RED, "--cpus", "2",
                              "gl-ser-front-carga:1", "-url", f"http://{SRV}:8080{URLS[p]}", "-n", str(N), "-c", str(C)],
                             timeout=600)
                m = re.search(r"^RES (.*)$", r.stdout, re.M)
                if not m:
                    raise SystemExit(f"⛔ carga {p}:\n{r.stdout[-1000:]}\n{r.stderr[-1000:]}")
                x = json.loads(m.group(1))
                c = mu.crudo
                x["cpu_s"] = (c[-1][1] - c[0][1]) / 1e6 if len(c) > 1 else 0
                S[(rep, p)] = x
                out.w(f"| {rep} | {p} | {x['ops_s']:.0f} | {x['p50_us']} | {x['p99_us']} | {x['bytes_resp']:.0f} | "
                      f"{x['tipo']} | {x['cpu_s']:.2f} | {x['cpu_s'] / max(x['ops'], 1) * 1e6:.1f} | {x['errores']} |")
                if x["errores"]:
                    raise SystemExit(1)
        an = K.sh(["docker", "exec", SRV, "cat", "/proc/1/status"]).stdout
        rss = re.search(r"VmHWM:\s+(\d+)", an)
        out.w(f"\n- memoria máxima del proceso servidor (VmHWM, las tres páginas juntas): {int(rss.group(1)) / 1024:.1f} MiB"
              if rss else "")
        out.w("\n## Resumen (servidor: mediana de 3)\n")
        out.w("| página | peticiones/s | bytes por respuesta | µs de CPU por petición |")
        out.w("|---|---:|---:|---:|")
        for p in PAGS:
            v = [S[(r, p)] for r in range(1, REPS + 1)]
            out.w(f"| {p} | {K.mediana([x['ops_s'] for x in v]):.0f} | {K.mediana([x['bytes_resp'] for x in v]):.0f} | "
                  f"{K.mediana([x['cpu_s'] / x['ops'] * 1e6 for x in v]):.1f} |")
    finally:
        K.rm(SRV, "gl-ser-front-carga")
        K.sh(["docker", "network", "rm", RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
