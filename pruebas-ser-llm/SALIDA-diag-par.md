# Peticiones a la vez, token BOS y caché del prompt (64 tokens)

> 2026-12-03 15:29, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_llm_par.py`. cpuset 0-3, 4 hilos (Ollama num_thread 4, mistral.rs RAYON_NUM_THREADS=4). Ajenos: ninguno; CPU de Windows: 0 %.

| servidor | prueba | bien | tokens de prompt | primer token ms | tok/s total | texto (inicio) | error |
|---|---|---:|---|---|---:|---|---|
| mistralrs | corto, 1 | 1/1 | [15] | [86.4] | — | `'Una tabla hash es una estructura de datos que utiliza un algoritmo de '` | — |
| mistralrs | corto, 1, con <|begin_of_text|> delante | 1/1 | [16] | [83.2] | — | `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un has'` | — |
| mistralrs | corto, 2 a la vez | 2/2 | [15] | [None, None] | 49.97 | `''` | — |
| mistralrs | corto, 4 a la vez | 1/4 | [15] | [305.3] | 18.63 | `'Una tabla hash es una estructura de datos que utiliza un algoritmo de '` | HTTP 500: {"error":{"message":"The model failed to process the request.","type":"server_error","param":null,"code":"model_error"}} |
| mistralrs | corto, 4 a la vez sin streaming | 1/4 | [15] | [None] | 38.5 | `'Una tabla hash es una estructura de datos que utiliza un algoritmo de '` | HTTP 500: {"error":{"message":"The model failed to process the request.","type":"server_error","param":null,"code":"model_error"}} |
| mistralrs | corto, 1 (después) | 1/1 | [15] | [89.0] | — | `'Una tabla hash es una estructura de datos que utiliza un algoritmo de '` | — |
| mistralrs | largo igual, vez 1 | 1/1 | [992] | [4384.7] | — | `'La versión 1.1.0 introdujo cambios importantes en el manejo de conexio'` | — |
| mistralrs | largo igual, vez 2 | 1/1 | [992] | [3661.9] | — | `'La versión 1.1.0 introdujo cambios importantes en el manejo de conexio'` | — |
| mistralrs | largo igual, vez 3 | 1/1 | [992] | [3513.1] | — | `'La versión 1.1.0 introdujo cambios importantes en el manejo de conexio'` | — |
| mistralrs | largo con «[vuelta 1] » delante | 1/1 | [998] | [3600.6] | — | `'La versión 1.1.0 se actualizó con mejoras en el manejo de conexiones l'` | — |
| mistralrs | largo con «[vuelta 2] » delante | 1/1 | [998] | [3659.2] | — | `'La versión 1.1.0 se actualizó con mejoras en el manejo de conexiones l'` | — |
| mistralrs | largo con «[vuelta 3] » delante | 1/1 | [998] | [3709.4] | — | `'La versión 1.1.0 se actualizó para mejorar el manejo de conexiones len'` | — |

<details><summary>mistralrs: 15 líneas de log con ERROR/error/panic/WARN (últimas 12)</summary>

```
[2m2026-12-03T20:29:58.107927Z[0m [31mERROR[0m [2mmistralrs_core::engine[0m[2m:[0m prompt step - Model failed with error: input tensor is not contiguous Layout { shape: [3, 1, 2048], stride: [30720, 2048, 1], start_offset: 28672 }
[2m2026-12-03T20:29:58.108054Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_0027ea556b8640a3b577df1d334c1178 method=POST route=/v1/completions model=/m status=200 outcome=error duration_ms=227.405 error="input tensor is not contiguous Layout { shape: [3, 1, 2048], stride: [30720, 2048, 1], start_offset: 28672 }"
[2m2026-12-03T20:29:58.108243Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_41ed856dc49844ffbc0ce6929bcd8bcd method=POST route=/v1/completions model=/m status=200 outcome=error duration_ms=227.571 error="input tensor is not contiguous Layout { shape: [3, 1, 2048], stride: [30720, 2048, 1], start_offset: 28672 }"
[2m2026-12-03T20:29:58.108706Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_0b9fba47eec74874952e281ded5506b3 method=POST route=/v1/completions model=/m status=200 outcome=error duration_ms=228.162 error="input tensor is not contiguous Layout { shape: [3, 1, 2048], stride: [30720, 2048, 1], start_offset: 28672 }"
[2m2026-12-03T20:29:58.358022Z[0m [31mERROR[0m [2mmistralrs_core::engine[0m[2m:[0m prompt step - Model failed with error: input tensor is not contiguous Layout { shape: [3, 1, 2048], stride: [30720, 2048, 1], start_offset: 28672 }
[2m2026-12-03T20:29:58.358538Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_78cb5d412cfc452380f8dc9e55dca496 method=POST route=/v1/completions model=/m status=500 duration_ms=248.659 error="The model failed to process the request."
[2m2026-12-03T20:29:58.358538Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_a06809809e7d47a09c742661bbd83f0c method=POST route=/v1/completions model=/m status=500 duration_ms=248.697 error="The model failed to process the request."
[2m2026-12-03T20:29:58.358576Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_3a7123124ec74b48bb7520201a051266 method=POST route=/v1/completions model=/m status=500 duration_ms=248.627 error="The model failed to process the request."
[2m2026-12-03T20:30:02.000244Z[0m [31mERROR[0m [2mmistralrs_core::engine[0m[2m:[0m prompt step - Model failed with error: input tensor is not contiguous Layout { shape: [3, 1, 2048], stride: [30720, 2048, 1], start_offset: 28672 }
[2m2026-12-03T20:30:02.000762Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_e6aac4b002704ac2b83af19fa5771875 method=POST route=/v1/completions model=/m status=500 duration_ms=180.239 error="The model failed to process the request."
[2m2026-12-03T20:30:02.000775Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_7c64c013ad8a4ae88d515bd36883ee9f method=POST route=/v1/completions model=/m status=500 duration_ms=180.238 error="The model failed to process the request."
[2m2026-12-03T20:30:02.000818Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_4b125d2e32a648d89ff292eb70f1fd99 method=POST route=/v1/completions model=/m status=500 duration_ms=180.269 error="The model failed to process the request."
```
</details>

| ollama | corto, 1 | 1/1 | [16] | [111.8] | — | `'Una tabla hash es un algoritmo de búsqueda eficiente que utiliza un co'` | — |
| ollama | corto, 4 a la vez | 4/4 | [16] | [164.4, 266.1, 154.6, 154.1] | 109.02 | `'Una tabla hash es un algoritmo de hash que utiliza un algoritmo de has'` | — |
| ollama | largo igual, vez 1 | 1/1 | [993] | [3385.0] | — | `'Los tres cambios más importantes son:\n1. Mejora del manejo de conexion'` | — |
| ollama | largo igual, vez 2 | 1/1 | [993] | [43.2] | — | `'Los tres cambios más importantes son:\n1. Mejora del manejo de conexion'` | — |
| ollama | largo igual, vez 3 | 1/1 | [993] | [88.7] | — | `'Los tres cambios más importantes son:\n1. Mejora del manejo de conexion'` | — |
| ollama | largo con «[vuelta 1] » delante | 1/1 | [999] | [3387.6] | — | `'- Versión 1.1.0: mejoró el manejo de conexiones lentas, corrigió un er'` | — |
| ollama | largo con «[vuelta 2] » delante | 1/1 | [999] | [3407.9] | — | `'- Versión 1.1.0: mejoró el manejo de conexiones lentas, corrigió un er'` | — |
| ollama | largo con «[vuelta 3] » delante | 1/1 | [999] | [3381.9] | — | `'- Versión 1.1.0: mejoró el manejo de conexiones lentas, corrigió un er'` | — |

<details><summary>ollama: 0 líneas de log con ERROR/error/panic/WARN (últimas 12)</summary>

```
```
</details>

- texto Ollama vs mistral.rs (corto): se separa en el carácter 20
- texto Ollama vs mistral.rs (bos): se separa en el carácter 43

> Terminó 2026-12-03 15:31. Producir vivo al terminar: ninguno.
