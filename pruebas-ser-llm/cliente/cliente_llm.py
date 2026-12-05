# -*- coding: utf-8 -*-
"""cliente_llm.py — el MISMO cliente para Ollama y mistral.rs (golandia, «Ollama contra mistral.rs»). Solo biblioteca estándar.

    python /cliente_llm.py <api: openai|ollama> <base_url> <modelo> <prompt: corto|largo> <max_tokens> [paralelas] [opciones_json]

Texto crudo, SIN plantilla de chat, para que los dos vean exactamente los mismos caracteres:
  openai → POST /v1/completions (mistral.rs), temperature 0, seed 1, streaming.
  ollama → POST /api/generate con "raw": true (Ollama aplica la plantilla de chat del GGUF en /v1/completions; con raw no),
           options {temperature 0, seed 1, num_predict} + opciones_json, streaming.
Mide en el cliente:
  ttft   = tiempo hasta el primer trozo con texto (incluye procesar el prompt)
  total  = tiempo hasta el final
  gen_tok_s = (tokens generados − 1) / (total − ttft)
Los tokens los cuenta cada servidor. mistral.rs 0.9.5 no manda «usage» en streaming: se repite la petición sin streaming (fuera
del reloj) y se comprueba que el texto sale igual. Imprime «RES {json}» (con paralelas > 1, una por petición + «AGG {json}»).
Claves especiales en opciones_json (no van al servidor): "_prefijo" se pone delante del prompt (p. ej. «[vuelta 3] » para que
ningún servidor reuse la caché del prompt de la vuelta anterior, o "<|begin_of_text|>"); "_stream": false pide sin streaming;
"_sin_usage": true NO repite la petición para pedir «usage» (esa repetición hace trabajar al servidor otra vez: en mistral.rs
duplicaba la CPU medida y alargaba el reloj de las peticiones a la vez): cuenta los tokens generados como trozos recibidos.
"""
import json
import sys
import threading
import time
import urllib.error
import urllib.request

PROMPTS = {
    "corto": "Explica paso a paso cómo funciona una tabla hash, con un ejemplo:\n\n",
    "largo": ("A continuación hay un registro de cambios de un servidor web ficticio. Léelo y resume los tres cambios más "
              "importantes en una lista.\n\n" + "".join(
                  f"Versión 1.{i}.0: se mejoró el manejo de conexiones lentas, se corrigió un error al leer cabeceras muy "
                  f"largas, se añadió la opción de limitar peticiones por cliente a {i * 10} por segundo, y se actualizó la "
                  f"documentación del archivo de configuración con ejemplos nuevos para proxys inversos.\n" for i in range(1, 13))
              + "\nResumen:\n"),
}


def post(url, body, timeout=900):
    return urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(),
                                                         headers={"Content-Type": "application/json"}), timeout=timeout)


def una(api, base, modelo, prompt, max_tokens, extra, res, idx):
    extra = dict(extra)
    texto_prompt = extra.pop("_prefijo", "") + PROMPTS[prompt]
    stream = extra.pop("_stream", True)
    sin_usage = extra.pop("_sin_usage", False)
    t0 = time.perf_counter()
    ttft, texto, trozos = None, [], 0
    pt = gen = None
    fuente = "stream"
    try:
        if api == "ollama":
            body = {"model": modelo, "prompt": texto_prompt, "raw": True, "stream": True,
                    "options": {"temperature": 0, "seed": 1, "num_predict": max_tokens, **extra}}
            with post(base + "/api/generate", body) as r:
                for linea in r:
                    linea = linea.strip()
                    if not linea:
                        continue
                    j = json.loads(linea)
                    t = j.get("response") or ""
                    if t:
                        trozos += 1
                        if ttft is None:
                            ttft = time.perf_counter() - t0
                        texto.append(t)
                    if j.get("done"):
                        pt, gen = j.get("prompt_eval_count"), j.get("eval_count")
            total = time.perf_counter() - t0
        else:
            body = {"model": modelo, "prompt": texto_prompt, "max_tokens": max_tokens, "temperature": 0, "seed": 1,
                    "stream": True, "stream_options": {"include_usage": True}, **extra}
            usage = None
            if not stream:
                b2 = {k: v for k, v in body.items() if k not in ("stream", "stream_options")}
                with post(base + "/v1/completions", b2) as r:
                    j2 = json.loads(r.read())
                total = time.perf_counter() - t0
                u = j2.get("usage") or {}
                res[idx] = {"ok": True, "ttft_ms": None, "total_s": round(total, 3), "prompt_tokens": u.get("prompt_tokens"),
                            "completion_tokens": u.get("completion_tokens"), "trozos": 0, "gen_tok_s": None,
                            "texto": (j2.get("choices") or [{}])[0].get("text"), "usage_de": "sin-stream"}
                return
            with post(base + "/v1/completions", body) as r:
                for linea in r:
                    linea = linea.decode("utf-8", "replace").strip()
                    if not linea.startswith("data:"):
                        continue
                    dato = linea[5:].strip()
                    if dato == "[DONE]":
                        break
                    j = json.loads(dato)
                    if j.get("usage"):
                        usage = j["usage"]
                    for c in j.get("choices") or []:
                        t = c.get("text") or ""
                        if t:
                            trozos += 1
                            if ttft is None:
                                ttft = time.perf_counter() - t0
                            texto.append(t)
            total = time.perf_counter() - t0
            if not usage and sin_usage:
                usage = {"prompt_tokens": None, "completion_tokens": trozos}
                fuente = "trozos"
            if not usage:
                b2 = {k: v for k, v in body.items() if k not in ("stream", "stream_options")}
                with post(base + "/v1/completions", b2) as r:
                    j2 = json.loads(r.read())
                usage = j2.get("usage")
                igual = (j2.get("choices") or [{}])[0].get("text") == "".join(texto)
                fuente = "sin-stream, texto " + ("igual" if igual else "DISTINTO")
            pt, gen = (usage or {}).get("prompt_tokens"), (usage or {}).get("completion_tokens")
        res[idx] = {"ok": True, "ttft_ms": round(ttft * 1000, 1) if ttft else None, "total_s": round(total, 3),
                    "prompt_tokens": pt, "completion_tokens": gen, "trozos": trozos,
                    "gen_tok_s": round((gen - 1) / (total - ttft), 2) if gen and ttft and total > ttft else None,
                    "texto": "".join(texto), "usage_de": fuente}
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "replace")[:400] if e.fp else ""
        res[idx] = {"ok": False, "error": f"HTTP {e.code}: {cuerpo}"}
    except Exception as e:  # noqa: BLE001
        res[idx] = {"ok": False, "error": repr(e)[:300]}


def main():
    api, base, modelo, prompt, max_tokens = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
    par = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    extra = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}
    res = [None] * par
    t0 = time.perf_counter()
    hs = [threading.Thread(target=una, args=(api, base, modelo, prompt, max_tokens, extra, res, i)) for i in range(par)]
    for h in hs:
        h.start()
    for h in hs:
        h.join()
    pared = time.perf_counter() - t0
    for r in res:
        print("RES " + json.dumps(r, ensure_ascii=False), flush=True)
    if par > 1:
        toks = sum((r or {}).get("completion_tokens") or 0 for r in res)
        print("AGG " + json.dumps({"paralelas": par, "s": round(pared, 3), "tokens": toks, "tok_s": round(toks / pared, 2)}), flush=True)


if __name__ == "__main__":
    main()
