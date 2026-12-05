# -*- coding: utf-8 -*-
"""pruebas_ser_llm.py — golandia, «Ollama (Go) contra mistral.rs (Rust)». Serie «Go contra Rust: herramientas populares, lo medí».

Ollama 0.40.19 (imagen oficial ollama/ollama) contra mistral.rs v0.9.5 (binario oficial de CPU de su release, en debian:trixie-slim).
El MISMO archivo de modelo, Llama-3.2-1B-Instruct-Q4_K_M.gguf (bartowski, sha256 6f85a640…), montado de solo lectura. Solo CPU:
cada servidor con --cpuset-cpus 0-3 y --memory 4g, y 4 hilos de cálculo puestos a mano en los dos (Ollama: num_thread 4;
mistral.rs: RAYON_NUM_THREADS=4). Sin eso, los dos lanzan hilos para las 24 CPU de la máquina y van de 10 a 500 veces más
lentos (SALIDA-diag-hilos.md).
El mismo cliente (cliente_llm.py, biblioteca estándar) por la API compatible con OpenAI, texto crudo sin plantilla de chat (Ollama por /api/generate con raw;
mistral.rs por /v1/completions), temperature 0: prompt corto y prompt largo, 128 tokens, 5 veces cada uno (mediana), y 4 peticiones a la vez.
Mide: primer token (ttft), tokens/s generando, memoria (anon del cgroup), arranque hasta la primera respuesta, imagen.
Antes de comparar: el mismo archivo (sha256) y el mismo número de tokens de prompt en los dos; se informa si el texto generado
coincide y dónde se separa.

    python investigacion/ser_candado.py "llm 1" -- python investigacion/pruebas_ser_llm.py 1 → recursos/pruebas-ser-llm/SALIDA-corrida-1.md
"""
import hashlib
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gra_comun as K  # noqa: E402
from muestreo import Muestreo  # noqa: E402

K.P = "gl-ser"
BASE = K.REC / "pruebas-ser-llm"
RED = "gl-ser-llm"
GGUF = "Llama-3.2-1B-Instruct-Q4_K_M.gguf"
SHA = "6f85a640a97cf2bf5b8e764087b1e83da0fdb51d7c9fab7d0fece9385611df83"
CLI = "gl-ser-llm-cliente:3"
MAXTOK, REPS = 128, 5
LIM = ["--cpuset-cpus", "0-3", "--memory", "4g"]
MONTA = ["-v", str(BASE / "_descargas") + ":/m:ro"]
SRV = {
    "ollama": {"nombre": "gl-ser-llm-ollama", "img": "ollama/ollama:0.40.19", "puerto": 11434, "modelo": "banco", "api": "ollama",
               "opciones": {"num_thread": 4},
               "args": ["-e", "OLLAMA_KEEP_ALIVE=-1", "-e", "OLLAMA_NUM_PARALLEL=4", "-v", "/root/.ollama"], "cmd": []},
    "mistralrs": {"nombre": "gl-ser-llm-mistralrs", "img": "gl-ser-llm-mistralrs:1", "puerto": 1234, "modelo": "default",
                  "api": "openai", "opciones": {"_prefijo": "<|begin_of_text|>"},
                  "args": ["-e", "RAYON_NUM_THREADS=4"], "cmd": ["serve", "-p", "1234", "-m", "/m", "-f", GGUF]},
}


def mem_stat(nombre):
    cid = K.sh(["docker", "inspect", "-f", "{{.Id}}", nombre]).stdout.strip()
    r = K.sh(["docker", "run", "--name", "gl-ser-llm-mem", "--cgroupns=host", "-v", "/sys/fs/cgroup:/cg:ro", "busybox:1.37", "sh",
              "-c", f"cat /cg/docker/{cid}/memory.stat /cg/system.slice/docker-{cid}.scope/memory.stat 2>/dev/null"], timeout=60)
    v = dict(l.split() for l in r.stdout.splitlines() if len(l.split()) == 2)
    return int(v.get("anon", 0)) / 1048576, int(v.get("file", 0)) / 1048576


def cliente(h, prompt, par=1, timeout=900, extra=None, tolerante=False):
    s = SRV[h]
    op = dict(s["opciones"])
    for k, v in (extra or {}).items():
        op[k] = op.get(k, "") + v if k == "_prefijo" else v
    r = K.sh(["docker", "run", "--name", "gl-ser-llm-cli", "--network", RED, "--cpuset-cpus", "4-5", CLI, "python",
              "/cliente_llm.py", s["api"], f"http://{s['nombre']}:{s['puerto']}", s["modelo"], prompt, str(MAXTOK), str(par),
              json.dumps(op)], timeout=timeout)
    res = [json.loads(m) for m in re.findall(r"^RES (.*)$", r.stdout, re.M)]
    agg = re.search(r"^AGG (.*)$", r.stdout, re.M)
    if not res or (not tolerante and not all(x.get("ok") for x in res)):
        raise SystemExit(f"⛔ cliente {h} {prompt}:\n{r.stdout[-1500:]}\n{r.stderr[-800:]}")
    return res, (json.loads(agg.group(1)) if agg else None)


def arrancar(h, out):
    s = SRV[h]
    K.rm(s["nombre"])
    t0 = time.perf_counter()
    K.sh(["docker", "run", "-d", "--name", s["nombre"], "--network", RED, *LIM, *MONTA, *s["args"], s["img"], *s["cmd"]],
         check=True, timeout=120)
    if h == "ollama":
        for _ in range(240):
            if K.sh(["docker", "exec", s["nombre"], "ollama", "list"]).returncode == 0:
                break
            time.sleep(0.25)
        # el texto crudo se consigue con "raw": true en /api/generate (cliente_llm.py), no con la plantilla del Modelfile
        K.sh(["docker", "exec", s["nombre"], "sh", "-c", f"printf 'FROM /m/{GGUF}\\n' > /tmp/Modelfile"], check=True)
        r = K.sh(["docker", "exec", s["nombre"], "ollama", "create", "banco", "-f", "/tmp/Modelfile"], timeout=600)
        out.w(f"- ollama create: rc={r.returncode} · `{(r.stdout + r.stderr).strip().splitlines()[-1]}` "
              f"({time.perf_counter() - t0:.1f} s desde docker run)")
    while True:  # primera respuesta completa = modelo cargado y sirviendo
        try:
            res, _ = cliente(h, "corto", timeout=300)
            break
        except (SystemExit, K.Colgado):
            if time.perf_counter() - t0 > 600:
                logs = K.sh(["docker", "logs", "--tail", "30", s["nombre"]])
                raise SystemExit(f"⛔ {h} no respondió en 600 s:\n{logs.stdout[-2000:]}{logs.stderr[-2000:]}")
            time.sleep(1)
    t = time.perf_counter() - t0
    out.w(f"- {h}: primera respuesta completa a los **{t:.1f} s** de `docker run` (incluye cargar el modelo)")
    return t


def cuatro(h, out, como):
    with Muestreo(SRV[h]["nombre"]) as mu:
        res, agg = cliente(h, "corto", par=4, tolerante=True, extra={"_sin_usage": True})
    bien = [x for x in res if x.get("ok") and x.get("texto")]
    errs = sorted({x.get("error", "")[:200] for x in res if not x.get("ok")})
    vacias = sum(1 for x in res if x.get("ok") and not x.get("texto"))
    agg["bien"] = len(bien)
    out.w(f"\n- **4 peticiones a la vez** (corto, {como}): bien {len(bien)}/4 · vacías {vacias} · {agg['tokens']} tokens en "
          f"{agg['s']} s = **{agg['tok_s']} tok/s** en total · primer token: {sorted(x['ttft_ms'] or 0 for x in bien)} ms · "
          f"memoria máx. {mu.resumen().get('mem_max_mib'):.1f} MiB" + (f" · errores: {' · '.join(errs)}" if errs else ""))
    for x in bien:
        out.w(f"  - texto: `{x['texto'][:90]!r}`")
    return agg


def medir(h, out):
    out.w(f"\n## {h}\n")
    t_listo = arrancar(h, out)
    an, fi = mem_stat(SRV[h]["nombre"])
    out.w(f"- tras cargar: anon **{an:.1f} MiB** · caché de archivos {fi:.1f} MiB\n")
    out.w("| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |")
    out.w("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    R = {}
    for prompt in ("corto", "largo"):
        for rep in range(1, REPS + 1):
            with Muestreo(SRV[h]["nombre"]) as mu:
                # los dos prompts llevan «[vuelta N] » delante: así ningún servidor reusa la caché del prompt de la vuelta
                # anterior (Ollama sí la reusa; SALIDA-diag-par.md, y en las corridas 3-4 el primer token corto de Ollama
                # saltaba de 36 a 330 ms por eso) y se mide siempre el prompt entero
                (r,), _ = cliente(h, prompt, extra={"_prefijo": f"[vuelta {rep}] ", "_sin_usage": True})
            c = mu.crudo
            r["cpu_s"] = (c[-1][1] - c[0][1]) / 1e6 if len(c) > 1 else 0
            r["mem"] = mu.resumen().get("mem_max_mib")
            if SRV[h]["api"] == "openai":
                # mistral.rs no manda «usage» en streaming: se pide aparte, sin streaming y FUERA del muestreo
                (u,), _ = cliente(h, prompt, extra={"_prefijo": f"[vuelta {rep}] ", "_stream": False})
                if u["completion_tokens"] != r["completion_tokens"] or u["texto"] != r["texto"]:
                    out.w(f"⚠️ {h} {prompt} vuelta {rep}: sin streaming salen {u['completion_tokens']} tokens "
                          f"({'mismo' if u['texto'] == r['texto'] else 'OTRO'} texto) contra {r['completion_tokens']} trozos")
                r["prompt_tokens"], r["completion_tokens"] = u["prompt_tokens"], u["completion_tokens"]
            R[(prompt, rep)] = r
            out.w(f"| {prompt} | {rep} | {r['ttft_ms']} | {r['total_s']} | {r['prompt_tokens']} | {r['completion_tokens']} | "
                  f"{r['gen_tok_s']} | {r['cpu_s']:.2f} | {r['mem']:.1f} |")
    for prompt in ("corto", "largo"):
        out.w(f"\n- texto generado ({prompt}, vuelta 1):\n\n```\n{R[(prompt, 1)]['texto'][:700]}\n```")
        iguales = len({R[(prompt, rep)]["texto"] for rep in range(1, REPS + 1)})
        out.w(f"- textos distintos entre las {REPS} vueltas ({prompt}): {iguales}")
    agg = cuatro(h, out, "de fábrica")
    an2, _ = mem_stat(SRV[h]["nombre"])
    out.w(f"- anon al final: {an2:.1f} MiB")
    agg1 = None
    if h == "mistralrs":
        K.rm(SRV[h]["nombre"])
        cmd0 = SRV[h]["cmd"]
        SRV[h]["cmd"] = cmd0 + ["--max-seqs", "1"]
        try:
            arrancar(h, out)
            agg1 = cuatro(h, out, "con --max-seqs 1 (de una en una)")
        finally:
            SRV[h]["cmd"] = cmd0
    K.rm(SRV[h]["nombre"])
    return {"agg1": agg1, "t": t_listo, "anon": an, "anon_fin": an2, "R": R, "agg": agg}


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
    out = K.Salida(BASE / f"SALIDA-corrida-{n}.md")
    out.w(f"# Ollama (Go) contra mistral.rs (Rust) · corrida {n}\n")
    out.w(f"> {datetime.now():%Y-%m-%d %H:%M}, candado tomado; producir vivo al empezar: ninguno. Regenerable con "
          f"`python investigacion/pruebas_ser_llm.py {n}`. Solo CPU: cada servidor con --cpuset-cpus 0-3 y 4 GiB; cliente en las CPU "
          f"4-5. Ajenos: {K.ajenos() or 'ninguno'}; CPU de Windows: {K.cpu_windows()}.\n")
    sha = hashlib.sha256((BASE / "_descargas" / GGUF).read_bytes()).hexdigest()
    if sha != SHA:
        raise SystemExit(f"⛔ el modelo no es el esperado: {sha}")
    out.w(f"- modelo: `{GGUF}`, {(BASE / '_descargas' / GGUF).stat().st_size} bytes, sha256 `{sha[:16]}…` (el mismo archivo para los dos)")
    K.sh(["docker", "network", "create", "--subnet", "10.90.21.0/24", RED], timeout=60)
    for h in SRV:
        img = SRV[h]["img"]
        tam = int(K.sh(["docker", "image", "inspect", "--format", "{{.Size}}", img]).stdout.strip())
        out.w(f"- imagen `{img}`: **{tam} bytes** ({tam / 1048576:.0f} MiB)")
    v = K.sh(["docker", "run", "--name", "gl-ser-llm-v", "--entrypoint", "sh", "ollama/ollama:0.40.19", "-c",
              "ollama --version 2>&1 | tail -1; ls -la /usr/bin/ollama; du -sh /usr/lib/ollama; ls /usr/lib/ollama | head -30"])
    out.w(f"```\n$ ollama --version; ls -la /usr/bin/ollama; du -sh /usr/lib/ollama; ls /usr/lib/ollama\n{v.stdout.strip()}\n```")
    v = K.sh(["docker", "run", "--name", "gl-ser-llm-v", "--entrypoint", "sh", "gl-ser-llm-mistralrs:1", "-c",
              "mistralrs --version; ls -la /usr/local/bin/mistralrs"])
    out.w(f"```\n$ mistralrs --version; ls -la /usr/local/bin/mistralrs\n{v.stdout.strip()}\n```")
    orden = ["ollama", "mistralrs"] if n % 2 else ["mistralrs", "ollama"]
    out.w(f"\nOrden de esta corrida: {' → '.join(orden)}")
    T = {}
    try:
        for h in orden:
            T[h] = medir(h, out)
    finally:
        for h in SRV:
            K.rm(SRV[h]["nombre"])
        K.rm("gl-ser-llm-cli")
    out.w("\n## Resumen (mediana de 5)\n")
    for prompt in ("corto", "largo"):
        pt = {h: {T[h]["R"][(prompt, r)]["prompt_tokens"] for r in range(1, REPS + 1)} for h in T}
        out.w(f"- tokens de prompt ({prompt}): ollama {pt['ollama']} · mistral.rs {pt['mistralrs']}")
        if pt["ollama"] != pt["mistralrs"]:
            out.w(f"⛔ los dos NO ven el mismo prompt ({prompt}): se para.")
            raise SystemExit(1)
        a, b = T["ollama"]["R"][(prompt, 1)]["texto"], T["mistralrs"]["R"][(prompt, 1)]["texto"]
        k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        out.w(f"- texto ({prompt}): {'IDÉNTICO' if a == b else f'se separa en el carácter {k} de {len(a)} / {len(b)}'}")
    out.w("\n✅ Mismo modelo (sha256) y mismo número de tokens de prompt en los dos.\n")
    out.w("| medida | Ollama | mistral.rs | unidad |")
    out.w("|---|---:|---:|---|")
    for prompt in ("corto", "largo"):
        for campo, u in (("ttft_ms", "ms primer token"), ("gen_tok_s", "tok/s generando"), ("completion_tokens", "tokens generados"),
                         ("cpu_s", "CPU-s por petición"), ("mem", "MiB memoria máx.")):
            v = {h: K.mediana([T[h]["R"][(prompt, r)][campo] for r in range(1, REPS + 1)]) for h in T}
            out.w(f"| {prompt} · {u} | {v['ollama']:.1f} | {v['mistralrs']:.1f} | |")
    out.w(f"| 4 a la vez · respuestas bien | {T['ollama']['agg']['bien']}/4 | {T['mistralrs']['agg']['bien']}/4 | |")
    out.w(f"| 4 a la vez · tok/s en total | {T['ollama']['agg']['tok_s']} | {T['mistralrs']['agg']['tok_s']} | |")
    a1 = T["mistralrs"]["agg1"]
    out.w(f"| 4 a la vez · mistral.rs --max-seqs 1 | | {a1['bien']}/4 bien · {a1['tok_s']} tok/s | |")
    out.w(f"| anon tras cargar | {T['ollama']['anon']:.1f} | {T['mistralrs']['anon']:.1f} | MiB |")
    out.w(f"| primera respuesta tras docker run | {T['ollama']['t']:.1f} | {T['mistralrs']['t']:.1f} | s |")
    out.w(f"\n> Terminó {datetime.now():%Y-%m-%d %H:%M}. Producir vivo al terminar: {K.producir_vivo() or 'ninguno'}. "
          f"CPU de Windows: {K.cpu_windows()}.")


if __name__ == "__main__":
    main()
