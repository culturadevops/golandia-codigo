# -*- coding: utf-8 -*-
"""pruebas_ser_prompt.py — golandia 1016, «oh-my-posh (Go) contra Starship (Rust)». Serie «Go contra Rust: herramientas populares,
lo medí» (formato 959-964).

Binarios OFICIALES de GitHub (oh-my-posh v33.4.2, Starship v1.27.0) en la MISMA imagen gl-ser-1016-prompt:1 (debian:trixie-slim +
git + hyperfine + GNU time + strace), con --cpus 2 y --memory 1g. medir.sh crea tres sitios (carpeta vacía, repo de 200 archivos con
1 cambio y 1 nuevo, repo de 50.000 archivos con 20 cambios y 10 nuevos), comprueba qué dibuja cada uno (sin colores) y mide con
hyperfine (-N, sin shell intermedio) el tiempo de dibujar el prompt con una configuración equivalente (carpeta + rama + estado de
git + carácter) y con la de fábrica; la memoria máxima (GNU time, mediana de 9); los procesos que lanza (strace execve) y el tiempo de
generar el init de bash. Si los dos no muestran la misma rama y los mismos cambios en la configuración equivalente, se para.

    python investigacion/ser_candado.py "prompt 1" -- python investigacion/pruebas_ser_prompt.py 1
        → recursos/pruebas-ser-prompt/SALIDA-corrida-1.md
"""
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402

K.P = "gl-ser"
BASE = K.REC / "pruebas-ser-prompt"
IMG = "gl-ser-1016-prompt:1"


def main():
    n = sys.argv[1]
    q = K.CANDADO / "quien.txt"
    if not K.CANDADO.is_dir() or "gl-ser" not in q.read_text(encoding="utf-8"):
        raise SystemExit("⛔ sin candado de este agente")
    import time
    for _ in range(240):  # con el candado tomado, se espera DENTRO a que termine cualquier fab.py producir (hasta 2 h)
        vivos = K.producir_vivo()
        if not vivos:
            break
        print(f"[renders] producir vivo {vivos}: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h: no se mide")
    out = K.Salida(BASE / f"SALIDA-corrida-{n}.md")
    out.w(f"# oh-my-posh (Go) contra Starship (Rust) · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo al empezar: {vivos or 'ninguno'}. Regenerable con "
          f"`python investigacion/pruebas_ser_prompt.py {n}`. Contenedor con 2 CPU y 1 GiB; ajenos: {K.ajenos() or 'ninguno'}; "
          f"CPU de Windows: {K.cpu_windows()}.\n")
    (BASE / "medir.sh").write_bytes((BASE / "medir.sh").read_bytes().replace(b"\r\n", b"\n"))
    K.sh(["docker", "build", "-q", "-t", IMG, str(BASE)], timeout=1800, check=True)
    r = K.sh(["docker", "run", "--name", f"gl-ser-1016-medir-{n}", "--cpus", "2", "--memory", "1g", IMG, "bash", "/medir.sh"],
             timeout=3000)
    txt = r.stdout + r.stderr
    (BASE / f"_crudo-{n}.txt").write_text(txt, encoding="utf-8")
    if "FIN" not in txt or "ERROR" in txt:
        out.w("⛔ medir.sh no terminó bien:\n\n```\n" + txt[-3000:] + "\n```")
        raise SystemExit(1)
    lin = txt.splitlines()
    out.w("## 0 · Versiones y binarios\n")
    for l in lin:
        if l.startswith(("VERSION", "BINARIO", "REPO")):
            out.w(f"- `{l}`")
    out.w("\n## 1 · ¿Qué dibuja cada uno? (texto sin colores)\n")
    out.w("| configuración | sitio | herramienta | prompt |")
    out.w("|---|---|---|---|")
    prom = {}
    for l in lin:
        m = re.match(r"PROMPT (\w+) (\w+) (\w+) \|(.*)\|$", l)
        if m:
            prom[m.group(1, 2, 3)] = m.group(4)
            out.w(f"| {m.group(1)} | {m.group(2)} | {m.group(3)} | `{m.group(4).strip()}` |")
    for s in ("chico", "grande"):
        a, b = prom[("equivalente", s, "starship")], prom[("equivalente", s, "omp")]
        if "main" not in a or "main" not in b or "!" not in a or "~" not in b or "?" not in a or "?" not in b:
            out.w(f"\n⛔ en {s} no muestran los dos la rama y los cambios: se para.")
            raise SystemExit(1)
    out.w("\n✅ En la configuración equivalente los dos muestran la carpeta, la rama `main`, que hay cambios y archivos nuevos, y el "
          "carácter del prompt.\n")
    out.w("## 2 · Tiempo de dibujar el prompt (hyperfine -N, 5 de calentamiento)\n")
    out.w("| configuración | sitio | herramienta | mediana ms | media ms | mín ms | máx ms |")
    out.w("|---|---|---|---:|---:|---:|---:|")
    for l in lin:
        m = re.match(r"TIEMPO (\w+) (\w+) (\w+) media_ms=([\d.]+) mediana_ms=([\d.]+) min_ms=([\d.]+) max_ms=([\d.]+)", l)
        if m:
            c, s, h, me, md, mi, ma = m.groups()
            out.w(f"| {c} | {s} | {h} | {float(md):.1f} | {float(me):.1f} | {float(mi):.1f} | {float(ma):.1f} |")
    out.w("\n## 3 · Memoria máxima y procesos que lanza (repo grande)\n")
    out.w("| configuración | herramienta | memoria máx. (mediana de 9) | procesos (execve) |")
    out.w("|---|---|---:|---|")
    mem = {}
    for l in lin:
        m = re.match(r"MEMORIA (\w+) (\w+) kb=(\d+)", l)
        if m:
            mem[m.group(1, 2)] = int(m.group(3)) / 1024
    for l in lin:
        m = re.match(r"PROCESOS (\w+) (\w+) total=(\d+) \[(.*)\]", l)
        if m:
            out.w(f"| {m.group(1)} | {m.group(2)} | {mem[m.group(1, 2)]:.1f} MiB | {m.group(3)}: `{m.group(4).strip()}` |")
    out.w("\n## 4 · Generar el init de bash (hyperfine -N)\n")
    for l in lin:
        if l.startswith("INIT"):
            m = re.match(r"INIT (\w+) media_ms=([\d.]+) mediana_ms=([\d.]+)", l)
            out.w(f"- {m.group(1)}: mediana {float(m.group(3)):.1f} ms (media {float(m.group(2)):.1f} ms)")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
