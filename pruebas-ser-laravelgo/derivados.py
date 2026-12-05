# derivados.py — golandia 1022. CPU por cada 10.000 peticiones = (CPU media % / 100) / (peticiones/s) × 10.000,
# mediana de las 3 vueltas, a partir de las filas de SALIDA-corrida-N.md. Uso: python derivados.py 2 3
import re, statistics, sys
for n in sys.argv[1:]:
    print(f"\n## corrida {n} · CPU (s) por cada 10.000 peticiones, mediana de 3 vueltas\n")
    print("| servidor | hola | tarea |\n|---|---:|---:|")
    filas = {}
    for l in open(f"SALIDA-corrida-{n}.md", encoding="utf-8"):
        m = re.match(r"\| (.+?) \| ([123]) \| (hola|tarea) \| (\d+) \|.*\| ([\d.]+) \|$", l.strip())
        if m:
            filas.setdefault(m[1], {}).setdefault(m[3], []).append(float(m[5]) / 100 / int(m[4]) * 10000)
    for s, d in filas.items():
        print(f"| {s} | {statistics.median(d['hola']):.3f} | {statistics.median(d['tarea']):.3f} |")
