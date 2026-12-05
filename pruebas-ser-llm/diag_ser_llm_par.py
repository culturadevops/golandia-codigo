# -*- coding: utf-8 -*-
"""diag_ser_llm_par.py — golandia 1021. En la corrida 1, mistral.rs devolvió 500 a 3 de 4 peticiones a la vez y la que salió
traía basura («Una tablaQuestion…»). Además Ollama cuenta 16 tokens de prompt y mistral.rs 15 (¿el token BOS?), y Ollama
reusó la caché del prompt largo desde la vuelta 2 (primer token 39 ms). Aquí, con la configuración de la corrida (cpuset 0-3,
4 hilos):

  mistral.rs: 1, 2 y 4 a la vez (streaming), 4 a la vez sin streaming; mensaje de error y líneas de error del servidor.
  mistral.rs con "<|begin_of_text|>" delante del prompt: ¿16 tokens y el mismo texto que Ollama?
  Ollama: 4 a la vez de control; el prompt largo 3 veces igual y 3 veces con «[vuelta N] » delante (caché sí / no).
  mistral.rs: lo mismo con el prompt largo.

    python investigacion/ser_candado.py "llm par" -- python investigacion/diag_ser_llm_par.py → recursos/pruebas-ser-llm/SALIDA-diag-par.md
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_llm as S  # noqa: E402

K = S.K
S.CLI = "gl-ser-llm-cliente:2"
S.MAXTOK = 64


def cli(h, prompt, par=1, extra=None):
    s = S.SRV[h]
    op = {**s["opciones"], **(extra or {})}
    r = K.sh(["docker", "run", "--name", "gl-ser-llm-cli", "--network", S.RED, "--cpuset-cpus", "4-5", S.CLI, "python",
              "/cliente_llm.py", s["api"], f"http://{s['nombre']}:{s['puerto']}", s["modelo"], prompt, str(S.MAXTOK), str(par),
              json.dumps(op)], timeout=900)
    res = [json.loads(l[4:]) for l in r.stdout.splitlines() if l.startswith("RES ")]
    agg = [json.loads(l[4:]) for l in r.stdout.splitlines() if l.startswith("AGG ")]
    return res, (agg[0] if agg else None)


def fila(out, h, que, res, agg):
    oks = sum(1 for x in res if x.get("ok"))
    errs = sorted({x.get("error", "")[:160] for x in res if not x.get("ok")})
    pts = sorted({x.get("prompt_tokens") for x in res if x.get("ok")}, key=str)
    tt = [x.get("ttft_ms") for x in res if x.get("ok")]
    txt = next((x.get("texto") for x in res if x.get("ok")), "") or ""
    out.w(f"| {h} | {que} | {oks}/{len(res)} | {pts} | {tt} | {agg['tok_s'] if agg else '—'} | `{txt[:70]!r}` | "
          f"{' · '.join(errs) or '—'} |")
    return res


def main():
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h")
    out = K.Salida(S.BASE / "SALIDA-diag-par.md")
    out.w("# Peticiones a la vez, token BOS y caché del prompt (64 tokens)\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo: ninguno. Regenerable con "
          f"`python investigacion/diag_ser_llm_par.py`. cpuset 0-3, 4 hilos (Ollama num_thread 4, mistral.rs "
          f"RAYON_NUM_THREADS=4). Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.21.0/24", S.RED], timeout=60)
    sink = K.Salida(S.BASE / "_diag-par-arranque.md")
    try:
        out.w("| servidor | prueba | bien | tokens de prompt | primer token ms | tok/s total | texto (inicio) | error |")
        out.w("|---|---|---:|---|---|---:|---|---|")
        T = {}
        for h in ("mistralrs", "ollama"):
            S.arrancar(h, sink)
            n = S.SRV[h]["nombre"]
            T[(h, "corto")] = fila(out, h, "corto, 1", *cli(h, "corto"))
            if h == "mistralrs":
                T[(h, "bos")] = fila(out, h, "corto, 1, con <|begin_of_text|> delante", *cli(h, "corto", 1, {"_prefijo": "<|begin_of_text|>"}))
                fila(out, h, "corto, 2 a la vez", *cli(h, "corto", 2))
                fila(out, h, "corto, 4 a la vez", *cli(h, "corto", 4))
                fila(out, h, "corto, 4 a la vez sin streaming", *cli(h, "corto", 4, {"_stream": False}))
                fila(out, h, "corto, 1 (después)", *cli(h, "corto"))
            else:
                fila(out, h, "corto, 4 a la vez", *cli(h, "corto", 4))
            for i in range(1, 4):
                fila(out, h, f"largo igual, vez {i}", *cli(h, "largo"))
            for i in range(1, 4):
                fila(out, h, f"largo con «[vuelta {i}] » delante", *cli(h, "largo", 1, {"_prefijo": f"[vuelta {i}] "}))
            logs = K.sh(["docker", "logs", n])
            err = [l for l in (logs.stdout + logs.stderr).splitlines() if any(k in l for k in ("ERROR", "error", "panic", "WARN"))]
            out.w(f"\n<details><summary>{h}: {len(err)} líneas de log con ERROR/error/panic/WARN (últimas 12)</summary>\n\n```")
            for l in err[-12:]:
                out.w(l[:400])
            out.w("```\n</details>\n")
            K.rm(n)
        a = (T[("ollama", "corto")][0].get("texto") or "")
        for k in ("corto", "bos"):
            b = (T[("mistralrs", k)][0].get("texto") or "")
            j = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
            out.w(f"- texto Ollama vs mistral.rs ({k}): {'IDÉNTICO' if a == b else f'se separa en el carácter {j}'}")
    finally:
        for h in S.SRV:
            K.rm(S.SRV[h]["nombre"])
        K.rm("gl-ser-llm-cli")
        K.sh(["docker", "network", "rm", S.RED], timeout=60)
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}.")


if __name__ == "__main__":
    main()
