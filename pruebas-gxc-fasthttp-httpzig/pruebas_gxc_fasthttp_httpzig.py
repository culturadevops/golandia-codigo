# -*- coding: utf-8 -*-
"""pruebas_gxc_fasthttp_httpzig.py — golandia, «fasthttp contra http.zig» (pedido en comentarios;
2026-11-28). No repite el 487 ni la revancha 847: allí Zig iba con SU biblioteca estándar; aquí van las dos bibliotecas
de terceros que existen para correr más que la estándar: fasthttp v1.80.0 (Go) y http.zig/httpz (commit 78059fc,
2026-11-28, Zig 0.17.1). net/http (Go 1.27.4) va de referencia.

El MISMO endpoint (GET /usuarios/{id} → el usuario en JSON, de una tabla de 1.000 en memoria; 400 y 404 con el mismo
JSON) y GET /contador. Servidor 2 CPU y 1 GiB; wrk 6 hilos y 6 CPU en otro contenedor; contenedor nuevo por variante,
5 s de calentamiento, 15 s por carga. Antes de medir, los mismos bytes de respuesta en todas; después de cada carga, el
contador del servidor tiene que cuadrar con lo que contó wrk. Si no, se para.

    python investigacion/pruebas_gxc_fasthttp_httpzig.py imagenes
    python investigacion/pruebas_gxc_fasthttp_httpzig.py perillas            → SALIDA-perillas.md (hilos y workers de httpz)
    python investigacion/pruebas_gxc_fasthttp_httpzig.py <corrida> [--humo]  → SALIDA-corrida-<N>.md
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gxc_comun as K  # noqa: E402
import pruebas_gxc_http as H  # noqa: E402

BASE = K.REC / "pruebas-gxc-fasthttp-httpzig"
BW = str(BASE)
HUMO = "--humo" in sys.argv
SEG = 4 if HUMO else 15
IMG = {"fasthttp": f"{K.P}-fz-fasthttp:1", "nethttp": f"{K.P}-fz-nethttp:1", "httpz": f"{K.P}-fz-httpz:1"}
GO_BUILD, ZIG_BUILD = f"{K.P}-fz-gobuild:1", f"{K.P}-fz-zigbuild:1"
# variante → (imagen, entorno, lenguaje)
VARIANTES = {
    "fasthttp": (IMG["fasthttp"], {}, "Go"),
    "httpz": (IMG["httpz"], {}, "Zig"),                                   # de fábrica: 1 worker, 32 hilos
    "httpz-1w2h": (IMG["httpz"], {"WORKERS": "1", "HILOS": "2"}, "Zig"),  # el pool del tamaño de las 2 CPU
    "nethttp": (IMG["nethttp"], {}, "Go"),
}
CARGAS = [("c16", 16, False), ("c64", 64, False), ("c256", 256, False), ("c1024", 1024, False), ("c64-close", 64, True)]
COMPROBAR = [("GET", "/usuarios/42", None), ("GET", "/usuarios/1000", None), ("GET", "/usuarios/0", None),
             ("GET", "/usuarios/abc", None), ("GET", "/contador", None)]


def imagenes():
    with K.candado("fasthttp-httpzig: compilar imágenes"):
        K.sh(["docker", "build", "--target", "build", "-t", GO_BUILD, BW + "\\go"], timeout=1800, check=True)
        for s in ("fasthttp", "nethttp"):
            K.sh(["docker", "build", "--build-arg", f"SRV={s}", "-t", IMG[s], BW + "\\go"], timeout=900, check=True)
        r = K.sh(["docker", "build", "--target", "build", "-t", ZIG_BUILD, BW + "\\zig"], timeout=1800)
        if r.returncode:
            raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:])
        K.sh(["docker", "build", "-t", IMG["httpz"], BW + "\\zig"], timeout=900, check=True)
    print("imágenes listas")


def comprobar(out, orden):
    ref = None
    for v in orden:
        img, env, _ = VARIANTES[v]
        t = H.arrancar(img, env)
        res = H.curl_lote(COMPROBAR)
        cuerpos = [(c, b) for c, _, b, _ in res[:-1]]
        cont = res[-1][2]
        if ref is None:
            ref = cuerpos
        # el contador cuenta también las consultas a /contador de arrancar() (espera el primer 200): ≥, no ==
        ok = cuerpos == ref and json.loads(cont)["peticiones"] >= len(COMPROBAR)
        out.w(f"- {v}: códigos {[c for c, _ in cuerpos]} · GET /usuarios/42 → `{cuerpos[0][1]}` ({len(cuerpos[0][1].encode())} bytes)"
              f" · 400 → `{cuerpos[3][1]}` · contador → `{cont}` · {'✅ mismos bytes' if ok else '⛔ DISTINTO'} "
              f"(respondió a los {t:.1f} s)")
        out.w(f"  - cabeceras: {' | '.join(l for l in res[0][3].splitlines()[1:] if l.strip())}")
        if not ok:
            for a, b in zip(cuerpos, ref):
                if a != b:
                    out.w(f"  - {a} contra la referencia {b}")
            raise SystemExit(1)
    K.rm(H.SRV)


def medir(v, clave, c, cerrar, seg):
    a0 = H.contador()
    with H.Muestreo(H.SRV) as m:
        w = H.wrk("/usuarios/42", c, seg, cerrar=cerrar)
    r = m.resumen()
    r["cpu_media"] = m.resumen(desde=1.5, hasta=seg + 0.5).get("cpu_media")
    llegaron = H.contador() - a0 - 1
    cuadra = w["no2xx"] == 0 and w["ok"] > 0 and w["total"] <= llegaron <= w["total"] + c + 2
    linea = (f"- {clave} (c={c}{', Connection: close' if cerrar else ''}): **{w['rps']:.0f} pet/s** · p50 {w['p50']:.2f} ms · "
             f"p99 {w['p99']:.2f} ms · CPU media {r['cpu_media']} % (sin el arranque) · memoria máx {r['mem_max_mib']:.1f} MiB · "
             f"hilos máx {r['hilos_max']} · wrk {w['total']} respuestas ({w['no2xx']} no-2xx) · el servidor contó {llegaron} "
             f"({'✅' if cuadra else '⛔ NO cuadra'}){' · errores de socket: ' + w['errores'] if w['errores'] else ''}")
    return w, r, cuadra, linea


def perillas():
    out = K.Salida(BASE / "SALIDA-perillas.md")
    combos = [(1, 32), (1, 2), (1, 4), (2, 2), (2, 4), (2, 32)]
    with K.candado("fasthttp-httpzig perillas"):
        H.red()
        out.w("# http.zig: workers × hilos del pool (GET /usuarios/42, c=256, 10 s, 2 CPU)\n")
        out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, con el candado. De fábrica: 1 worker y 32 hilos. Una corrida por combinación "
              f"(es para elegir la variante «ajustada» del banco, no para el vídeo).\n")
        for wk, hi in combos:
            H.arrancar(IMG["httpz"], {"WORKERS": str(wk), "HILOS": str(hi)})
            H.wrk("/usuarios/42", 64, 3)
            w, r, cuadra, linea = medir(f"{wk} worker(s), {hi} hilos", "c256", 256, False, 10)
            out.w(linea.replace("- c256", f"- {wk} worker(s) · {hi} hilos ·"))
            K.rm(H.SRV)
        H.quitar_red()


def main():
    n = int(sys.argv[1])
    out = K.Salida(BASE / (f"SALIDA-corrida-{n}.md" if not HUMO else "_humo.md"))
    nombres = list(VARIANTES)
    orden = nombres[n % len(nombres):] + nombres[:n % len(nombres)]
    crudo = {}
    with K.candado(f"fasthttp-httpzig corrida {n}{' humo' if HUMO else ''}"):
        out.w(f"# fasthttp contra http.zig (+ net/http) · el mismo endpoint · corrida {n}{' (HUMO)' if HUMO else ''}\n")
        out.w(f"> Corrida del {datetime.now():%Y-%m-%d %H:%M}, con el candado `_logs/banco.lock` tomado y sin `fab producir` vivo. "
              f"Regenerable con `python investigacion/pruebas_gxc_fasthttp_httpzig.py {n}`. Orden: {' → '.join(orden)}. Cada carga: "
              f"wrk -t6 -d{SEG}s (6 CPU) contra GET /usuarios/42; servidor 2 CPU, 1 GiB; contenedor nuevo por variante y 5 s de "
              f"calentamiento.\n")
        H.red()
        out.w("## 0 · Versiones, binario y líneas de código\n")
        gv = K.sh(["docker", "run", "--name", f"{K.P}-ver", "--entrypoint", "go", GO_BUILD, "version"], timeout=60).stdout.strip()
        gls = K.sh(["docker", "run", "--name", f"{K.P}-ver", "--entrypoint", "sh", GO_BUILD, "-c",
                    "cd /out && for f in *; do echo \"$f $(stat -c %s $f)\"; done; go version -m /out/fasthttp | grep fasthttp"],
                   timeout=60, check=True).stdout
        zv = K.sh(["docker", "run", "--name", f"{K.P}-ver", "--entrypoint", "sh", ZIG_BUILD, "-c",
                   "zig version; echo FAST $(stat -c %s /out/fast/bin/servidor); echo SMALL $(stat -c %s /out/small/bin/servidor); "
                   "file /out/fast/bin/servidor 2>/dev/null || true"], timeout=60, check=True).stdout
        tam = {l.split()[0]: int(l.split()[1]) for l in gls.splitlines() if len(l.split()) == 2 and l.split()[1].isdigit()}
        zl = zv.split()
        zfast, zsmall = int(zl[zl.index("FAST") + 1]), int(zl[zl.index("SMALL") + 1])
        out.w(f"- `{gv}` · {' '.join(gls.split()[-3:])} · Zig `{zl[0]}` · http.zig commit 78059fc (2026-11-28, «Thread pool: one "
              f"shared queue for all workers»)")
        out.w("")
        out.w("| servidor | binario | binario pequeño | imagen | líneas |")
        out.w("|---|---:|---:|---:|---:|")
        loc = {"fasthttp": H.lineas_codigo(BASE / "go/cmd/fasthttp/main.go"), "nethttp": H.lineas_codigo(BASE / "go/cmd/nethttp/main.go"),
               "httpz": H.lineas_codigo(BASE / "zig/src/main.zig")}
        out.w(f"| fasthttp | {tam['fasthttp'] / 2**20:.2f} MiB | {tam['fasthttp-sw'] / 2**20:.2f} MiB (-s -w) | "
              f"{H.imagen_mib(IMG['fasthttp']):.2f} MiB | {loc['fasthttp']} |")
        out.w(f"| httpz | {zfast / 2**20:.2f} MiB (ReleaseFast) | {zsmall / 2**20:.2f} MiB (ReleaseSmall) | "
              f"{H.imagen_mib(IMG['httpz']):.2f} MiB | {loc['httpz']} |")
        out.w(f"| nethttp | {tam['nethttp'] / 2**20:.2f} MiB | {tam['nethttp-sw'] / 2**20:.2f} MiB (-s -w) | "
              f"{H.imagen_mib(IMG['nethttp']):.2f} MiB | {loc['nethttp']} |")
        out.w(f"\n- ajenos vivos: {K.ajenos()} · CPU de Windows: {K.cpu_windows()}\n")

        out.w("## 1 · ¿Responden lo mismo? (códigos y bytes del cuerpo)\n")
        comprobar(out, orden)
        out.w("")

        out.w("## 2 · Las cargas (GET /usuarios/42)\n")
        tabla = {}
        for v in orden:
            img, env, leng = VARIANTES[v]
            H.arrancar(img, env)
            time.sleep(1)
            with H.Muestreo(H.SRV) as m:
                time.sleep(2)
            reposo = m.resumen()
            H.wrk("/usuarios/42", 64, 5)
            out.w(f"### {v} ({leng}{', ' + ' '.join(f'{k}={x}' for k, x in env.items()) if env else ''}) · en reposo "
                  f"{reposo['mem_max_mib']:.1f} MiB y {reposo['hilos_max']} hilos\n")
            for clave, c, cerrar in CARGAS:
                w, r, cuadra, linea = medir(v, clave, c, cerrar, SEG)
                out.w(linea)
                if not cuadra:
                    out.w("```\n" + w["crudo"].strip() + "\n```")
                    raise SystemExit(1)
                tabla[(v, clave)] = (w, r)
                crudo[f"{v}|{clave}"] = dict(rps=w["rps"], p50=w["p50"], p99=w["p99"], total=w["total"], cpu=r["cpu_media"],
                                             mem=r["mem_max_mib"], hilos=r["hilos_max"], errores=w["errores"],
                                             reposo=reposo["mem_max_mib"])
            K.rm(H.SRV)
            out.w("")
        out.w("## 3 · La tabla (pet/s · p99 ms · memoria máx MiB)\n")
        out.w("| carga | " + " | ".join(VARIANTES) + " |")
        out.w("|---|" + "---:|" * len(VARIANTES))
        for clave, *_ in CARGAS:
            out.w(f"| {clave} | " + " | ".join(f"{tabla[(v, clave)][0]['rps']:.0f} · {tabla[(v, clave)][0]['p99']:.2f} · "
                                              f"{tabla[(v, clave)][1]['mem_max_mib']:.1f}" for v in VARIANTES) + " |")
        (BASE / f"_crudo-corrida-{n}{'-humo' if HUMO else ''}.json").write_text(json.dumps(crudo, indent=1, ensure_ascii=False),
                                                                               encoding="utf-8")
        H.quitar_red()
        out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. CPU de Windows al final: {K.cpu_windows()}.")


if __name__ == "__main__":
    {"imagenes": imagenes, "perillas": perillas}.get(sys.argv[1], main)()
