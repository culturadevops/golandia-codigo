# -*- coding: utf-8 -*-
"""pruebas_gxc_frameworks.py — golandia, «¿Gin, Echo, Fiber o Chi? El mismo API en los cuatro, medido» (+ net/http de
referencia).

El MISMO API en los cinco (recursos/pruebas-gxc-frameworks/cmd/<x>/main.go): GET /salud, GET /usuarios/{id},
GET /usuarios?limite=N, POST /usuarios (JSON + validación con go-playground/validator, la misma función en los cinco,
comun/comun.go), GET /contador; y UN middleware propio (cuenta la petición y pone la cabecera X-Banco). Sin Logger ni
Recovery de fábrica en ninguno. Go 1.27.4, CGO_ENABLED=0, -trimpath, imagen FROM scratch. Servidor 2 CPU y 1 GiB; wrk con
6 hilos y 6 CPU en otro contenedor. Contenedor nuevo por servidor, 5 s de calentamiento, y cada carga 15 s.

Antes de medir: ¿responden lo mismo? (códigos y JSON de 9 peticiones, incluidos 400 y 404) — si no, se para. Después de
cada carga: ¿el contador del middleware cuadra con lo que contó wrk? — si no, se para.

    python investigacion/pruebas_gxc_frameworks.py imagenes          → compila (con el candado)
    python investigacion/pruebas_gxc_frameworks.py <corrida> [--humo] → recursos/pruebas-gxc-frameworks/SALIDA-corrida-<N>.md
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gxc_comun as K  # noqa: E402
import pruebas_gxc_http as H  # noqa: E402

BASE = K.REC / "pruebas-gxc-frameworks"
BW = str(BASE)
HUMO = "--humo" in sys.argv
SEG = 4 if HUMO else 15
SERVIDORES = ["nethttp", "gin", "echo", "fiber", "chi"]
IMG = {s: f"{K.P}-fw-{s}:1" for s in SERVIDORES}
BUILD_IMG = f"{K.P}-fw-build:1"
CARGAS = [  # (clave, ruta, conexiones, script, Connection: close)
    ("uno-c16", "/usuarios/42", 16, None, False),
    ("uno-c64", "/usuarios/42", 64, None, False),
    ("uno-c256", "/usuarios/42", 256, None, False),
    ("lista50-c64", "/usuarios?limite=50", 64, None, False),
    ("post-c64", "/usuarios", 64, "/post.lua", False),
    ("uno-c64-close", "/usuarios/42", 64, None, True),
]
COMPROBAR = [
    ("GET", "/salud", None),
    ("GET", "/usuarios/42", None),
    ("GET", "/usuarios/0", None),
    ("GET", "/usuarios/abc", None),
    ("GET", "/usuarios?limite=3", None),
    ("POST", "/usuarios", '{"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}'),
    ("POST", "/usuarios", '{"nombre":"A","email":"no-es-email","edad":10}'),
    ("POST", "/usuarios", '{"nombre":'),
    ("GET", "/contador", None),
]


def imagenes():
    with K.candado("frameworks: compilar imágenes"):
        K.sh(["docker", "build", "-t", H.WRK_IMG, BW + "\\wrk"], timeout=600, check=True)
        K.sh(["docker", "build", "--target", "build", "-t", BUILD_IMG, BW], timeout=1800, check=True)
        for s in SERVIDORES:
            K.sh(["docker", "build", "--build-arg", f"SRV={s}", "-t", IMG[s], BW], timeout=900, check=True)
    print("imágenes listas")


def main():
    n = int(sys.argv[1])
    out = K.Salida(BASE / (f"SALIDA-corrida-{n}.md" if not HUMO else "_humo.md"))
    orden = SERVIDORES[n % len(SERVIDORES):] + SERVIDORES[:n % len(SERVIDORES)]
    crudo = {}
    with K.candado(f"frameworks corrida {n}{' humo' if HUMO else ''}"):
        out.w(f"# ¿Gin, Echo, Fiber o Chi? (+ net/http) · el mismo API, medido · corrida {n}{' (HUMO)' if HUMO else ''}\n")
        out.w(f"> Corrida del {datetime.now():%Y-%m-%d %H:%M}, con el candado `_logs/banco.lock` tomado y sin `fab producir` "
              f"vivo. Regenerable con `python investigacion/pruebas_gxc_frameworks.py {n}`. Orden: {' → '.join(orden)}. "
              f"Cada carga: wrk -t6 -d{SEG}s (6 CPU); servidor 2 CPU, 1 GiB; contenedor nuevo por servidor y 5 s de calentamiento.\n")
        H.red()

        out.w("## 0 · Versiones, binario, dependencias y líneas de código\n")
        gv = K.sh(["docker", "run", "--name", f"{K.P}-ver", "--entrypoint", "go", BUILD_IMG, "version"], timeout=60).stdout.strip()
        ls = K.sh(["docker", "run", "--name", f"{K.P}-ver", "--entrypoint", "sh", BUILD_IMG, "-c",
                   "cd /out && for f in *; do echo \"$f $(stat -c %s $f)\"; done; "
                   "for s in nethttp gin echo fiber chi; do echo \"DEPS $s $(go version -m /out/$s | grep -c '^\\s*dep')\"; "
                   "go version -m /out/$s | grep -E 'gin-gonic/gin|labstack/echo|gofiber/fiber|go-chi/chi|valyala/fasthttp"
                   "|go-playground/validator' | awk -v s=$s '{print \"MOD\", s, $2, $3}'; done"], timeout=60, check=True).stdout
        tam = {}
        deps = {}
        mods = {}
        for l in ls.splitlines():
            p = l.split()
            if p[0] == "DEPS":
                deps[p[1]] = int(p[2])
            elif p[0] == "MOD":
                mods.setdefault(p[1], []).append(f"{p[2]} {p[3]}")
            elif len(p) == 2:
                tam[p[0]] = int(p[1])
        out.w(f"- `{gv}` · CGO_ENABLED=0 · -trimpath · imagen FROM scratch")
        out.w("")
        out.w("| servidor | módulos (go version -m) | binario | binario -s -w | imagen | dependencias | líneas de main.go |")
        out.w("|---|---|---:|---:|---:|---:|---:|")
        info = {}
        for s in SERVIDORES:
            loc = H.lineas_codigo(BASE / "cmd" / s / "main.go")
            info[s] = dict(bin=tam[s], bin_sw=tam[f"{s}-sw"], img=H.imagen_mib(IMG[s]), deps=deps[s], loc=loc)
            out.w(f"| {s} | {', '.join(mods.get(s, [])) or '(solo validator)'} | {tam[s] / 2**20:.2f} MiB | "
                  f"{tam[s + '-sw'] / 2**20:.2f} MiB | {info[s]['img']:.2f} MiB | {deps[s]} | {loc} |")
        out.w(f"\n- lo común (comun/comun.go, igual para todos): {H.lineas_codigo(BASE / 'comun' / 'comun.go')} líneas")
        out.w(f"- ajenos vivos: {K.ajenos()} · CPU de Windows: {K.cpu_windows()}\n")

        out.w("## 1 · ¿Responden lo mismo? (9 peticiones; se compara código y JSON, ignorando el id del POST y el contador)\n")
        ref = None
        for s in orden:
            t = H.arrancar(IMG[s])
            res = H.curl_lote(COMPROBAR)
            norm = []
            for (m, ruta, _), (code, xb, body, _) in zip(COMPROBAR, res):
                try:
                    j = json.loads(body)
                except ValueError:
                    j = ("NO-JSON", body[:80])
                if isinstance(j, dict) and ruta == "/usuarios" and m == "POST" and "id" in j:
                    j = dict(j, id="(nuevo)")
                if ruta == "/contador":
                    j = "(contador)"
                norm.append((code, json.dumps(j, sort_keys=True, ensure_ascii=False), xb == s))
            codigos = [x[0] for x in norm]
            cab = all(x[2] for x in norm)
            post = res[5][2]
            cont = res[8][2]
            if ref is None:
                ref = [x[:2] for x in norm]
                ok = cab
            else:
                ok = cab and [x[:2] for x in norm] == ref
            out.w(f"- {s}: códigos {codigos} · X-Banco en todas: {'sí' if cab else 'NO'} · POST → `{post}` · contador → `{cont}`"
                  f" · {'✅ igual' if ok else '⛔ DISTINTO'} (respondió a los {t:.1f} s)")
            if not ok:
                for (m, ruta, _), a, b in zip(COMPROBAR, norm, ref):
                    if a[:2] != b:
                        out.w(f"  - {m} {ruta}: {a[:2]} contra la referencia {b}")
                raise SystemExit(1)
            # los bytes de cada respuesta (el JSON es el mismo; los bytes no tienen por qué: \n final, cabeceras)
            out.w(f"  - bytes del cuerpo de GET /usuarios/42: {len(res[1][2].encode())} · cabeceras: "
                  f"{' | '.join(l for l in res[1][3].splitlines()[1:] if l.strip())}")
        for code, j in ref:
            pass
        out.w(f"\n- la referencia (códigos y JSON): {[(c, j[:70]) for c, j in ref]}\n")

        out.w("## 2 · Las cargas\n")
        tabla = {}
        for s in orden:
            H.arrancar(IMG[s])
            time.sleep(1)
            with H.Muestreo(H.SRV) as m:
                time.sleep(2)
            reposo = m.resumen()["mem_max_mib"]
            H.wrk("/usuarios/42", 64, 5)   # calentamiento, no cuenta
            out.w(f"### {s} · memoria en reposo {reposo:.1f} MiB\n")
            for clave, ruta, c, script, cerrar in CARGAS:
                a0 = H.contador()
                with H.Muestreo(H.SRV) as m:
                    w = H.wrk(ruta, c, SEG, script=script, cerrar=cerrar)
                r = m.resumen()
                # la CPU media sin el primer 1,5 s (arranque del contenedor de wrk) ni lo que sigue al final de la carga
                r["cpu_media"] = m.resumen(desde=1.5, hasta=SEG + 0.5).get("cpu_media")
                llegaron = H.contador() - a0 - 1
                cuadra = w["no2xx"] == 0 and w["ok"] > 0 and w["total"] <= llegaron <= w["total"] + c + 2
                out.w(f"- {clave} ({'POST ' if script else 'GET '}{ruta}, c={c}{', Connection: close' if cerrar else ''}): "
                      f"**{w['rps']:.0f} pet/s** · p50 {w['p50']:.2f} ms · p99 {w['p99']:.2f} ms · CPU media {r['cpu_media']} % (sin el arranque) · "
                      f"memoria máx {r['mem_max_mib']:.1f} MiB · hilos máx {r['hilos_max']} · wrk {w['total']} respuestas "
                      f"({w['no2xx']} no-2xx) · el middleware contó {llegaron} ({'✅' if cuadra else '⛔ NO cuadra'})"
                      f"{' · errores de socket: ' + w['errores'] if w['errores'] else ''}")
                if not cuadra:
                    out.w("```\n" + w["crudo"].strip() + "\n```")
                    raise SystemExit(1)
                tabla[(s, clave)] = (w, r)
                crudo[f"{s}|{clave}"] = dict(rps=w["rps"], p50=w["p50"], p99=w["p99"], total=w["total"], cpu=r["cpu_media"],
                                             mem=r["mem_max_mib"], hilos=r["hilos_max"], errores=w["errores"], reposo=reposo)
            K.rm(H.SRV)
            out.w("")

        out.w("## 3 · La tabla (pet/s · p99 ms · memoria máx MiB)\n")
        out.w("| carga | " + " | ".join(SERVIDORES) + " |")
        out.w("|---|" + "---:|" * len(SERVIDORES))
        for clave, *_ in CARGAS:
            celdas = []
            for s in SERVIDORES:
                w, r = tabla[(s, clave)]
                celdas.append(f"{w['rps']:.0f} · {w['p99']:.2f} · {r['mem_max_mib']:.1f}")
            out.w(f"| {clave} | " + " | ".join(celdas) + " |")
        (BASE / f"_crudo-corrida-{n}{'-humo' if HUMO else ''}.json").write_text(
            json.dumps(dict(info=info, cargas=crudo), indent=1, ensure_ascii=False), encoding="utf-8")
        H.quitar_red()
        out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. CPU de Windows al final: {K.cpu_windows()}.")


if __name__ == "__main__":
    if sys.argv[1] == "imagenes":
        imagenes()
    else:
        main()
