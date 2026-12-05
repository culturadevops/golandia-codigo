# -*- coding: utf-8 -*-
"""humo_ser_llm.py — golandia 1021. Prueba de humo antes de medir: ¿arrancan los dos servidores con el mismo GGUF, qué nombre de
modelo expone cada uno en /v1/models, y cuántos tokens de prompt cuenta cada uno para el mismo texto? Una petición corta de 16
tokens. No mide velocidad. → recursos/pruebas-ser-llm/SALIDA-humo.md

    python investigacion/ser_candado.py "llm humo" -- python investigacion/humo_ser_llm.py
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_ser_llm as S  # noqa: E402

K = S.K
S.MAXTOK = 16


def main():
    for _ in range(240):
        if not K.producir_vivo():
            break
        print("[renders] producir vivo: espero 30 s con el candado tomado", flush=True)
        time.sleep(30)
    else:
        raise SystemExit("⛔ un producir no terminó en 2 h")
    out = K.Salida(S.BASE / "SALIDA-humo.md")
    out.w(f"# Prueba de humo · {datetime.now():%Y-%m-%d %H:%M}\n")
    K.sh(["docker", "network", "create", "--subnet", "10.90.21.0/24", S.RED], timeout=60)
    try:
        for h in ("mistralrs", "ollama"):
            out.w(f"\n## {h}\n")
            s = S.SRV[h]
            if h == "mistralrs":
                K.rm(s["nombre"])
                t0 = time.perf_counter()
                K.sh(["docker", "run", "-d", "--name", s["nombre"], "--network", S.RED, *S.LIM, *S.MONTA, *s["args"], s["img"],
                      *s["cmd"]], check=True, timeout=120)
                for _ in range(300):
                    r = K.sh(["docker", "run", "--name", "gl-ser-llm-cli", "--network", S.RED, S.CLI, "python", "-c",
                              f"import urllib.request;print(urllib.request.urlopen('http://{s['nombre']}:{s['puerto']}/v1/models',"
                              f"timeout=5).read().decode())"], timeout=60)
                    if r.returncode == 0:
                        break
                    time.sleep(1)
                out.w(f"- /v1/models a los {time.perf_counter() - t0:.1f} s:\n```\n{r.stdout.strip()[:800]}\n```")
                if r.returncode != 0:
                    logs = K.sh(["docker", "logs", "--tail", "40", s["nombre"]])
                    out.w(f"```\n{(logs.stdout + logs.stderr)[-3000:]}\n```")
                    continue
                ids = [m["id"] for m in json.loads(r.stdout)["data"]]
                out.w(f"- modelos: {ids}")
                s["modelo"] = ids[0]
                t = S.arrancar(h, out)
            else:
                t = S.arrancar(h, out)
            for prompt in ("corto", "largo"):
                (res,), _ = S.cliente(h, prompt)
                out.w(f"- {prompt}: tokens de prompt {res['prompt_tokens']}, generados {res['completion_tokens']}, "
                      f"primer token {res['ttft_ms']} ms · tok/s {res['gen_tok_s']} · usage: {res.get('usage_de')} · "
                      f"texto: `{res['texto'][:120]!r}`")
            logs = K.sh(["docker", "logs", "--tail", "25", s["nombre"]])
            out.w(f"- últimas líneas del log:\n```\n{(logs.stdout + logs.stderr)[-2500:]}\n```")
            K.rm(s["nombre"])
    finally:
        for h in S.SRV:
            K.rm(S.SRV[h]["nombre"])
        K.rm("gl-ser-llm-cli")
        K.sh(["docker", "network", "rm", S.RED], timeout=60)


if __name__ == "__main__":
    main()
