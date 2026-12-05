# Prueba de humo · 2026-12-03 14:52


## mistralrs

- /v1/models a los 16.2 s:
```
{"object":"list","data":[{"id":"default","object":"model","created":1796327592,"owned_by":"local","root":"default"},{"id":"/m","object":"model","created":1796327592,"owned_by":"local","root":"/m","status":"loaded"}]}
```
- modelos: ['default', '/m']
- mistralrs: primera respuesta completa a los **24.4 s** de `docker run` (incluye cargar el modelo)
- corto: tokens de prompt 15, generados 16, primer token 927.8 ms · tok/s 2.35 · usage: sin-stream, texto igual · texto: `'Una tabla hash es una estructura de datos que utiliza un algoritmo de'`
- largo: tokens de prompt 992, generados 16, primer token 4933.0 ms · tok/s 2.49 · usage: sin-stream, texto igual · texto: `'La versión 1.1.0 introdujo la opción de limitar p'`
- últimas líneas del log:
```
ompletions path=/v1/completions model=/m content_length=155
[2m2026-12-03T19:53:49.159488Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 5.20 (prefill 3.20, decode 2.00), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:53:53.276807Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_7836a30001dc4d61b51b36846566073d method=POST route=/v1/completions model=/m status=200 duration_ms=7113.496
[2m2026-12-03T19:53:53.808580Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request started: request_id=req_e5bf2c954f074b46b880cbff31e0a4a7 method=POST route=/v1/completions path=/v1/completions model=/m content_length=4257
[2m2026-12-03T19:53:54.170839Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 2.00 (prefill 0.00, decode 2.00), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:53:59.170949Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 198.80 (prefill 198.60, decode 0.20), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:54:04.171090Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 2.40 (prefill 0.00, decode 2.40), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:54:04.740193Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_e5bf2c954f074b46b880cbff31e0a4a7 method=POST route=/v1/completions model=/m status=200 outcome=completed duration_ms=10931.637
[2m2026-12-03T19:54:04.741692Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request started: request_id=req_eb0edc1a558d4700ad9f8e9ecbcfa0c4 method=POST route=/v1/completions path=/v1/completions model=/m content_length=4198
[2m2026-12-03T19:54:09.171634Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 199.00 (prefill 198.60, decode 0.40), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:54:14.175463Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 2.60 (prefill 0.00, decode 2.60), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:54:14.688290Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_eb0edc1a558d4700ad9f8e9ecbcfa0c4 method=POST route=/v1/completions model=/m status=200 duration_ms=9946.611

```

## ollama

- ollama create: rc=0 · `success [K[?25h[?2026l` (9.0 s desde docker run)
- ollama: primera respuesta completa a los **170.4 s** de `docker run` (incluye cargar el modelo)
- corto: tokens de prompt 50, generados 16, primer token 11466.1 ms · tok/s 0.09 · usage: stream · texto: `'¡Claro! Aquí te explico paso a paso cómo funciona una tabla'`
- largo: tokens de prompt 1027, generados 16, primer token 29473.8 ms · tok/s 0.08 · usage: stream · texto: `'Los tres cambios más importantes en el servidor web ficticio son:\n\n1. **'`
- últimas líneas del log:
```
[GIN] 2026/12/03 - 20:04:01 | 200 |    3m40s |      10.90.21.3 | POST     "/v1/completions"
	repeat_last_n = 64, repeat_penalty = 1.000, frequency_penalty = 0.000, presence_penalty = 0.000
	dry_multiplier = 0.000, dry_base = 1.750, dry_allowed_length = 2, dry_penalty_last_n = 64
	top_k = 40, top_p = 0.900, min_p = 0.000, xtc_probability = 0.000, xtc_threshold = 0.100, typical_p = 1.000, top_n_sigma = -1.000, temp = 0.000
	mirostat = 0, mirostat_lr = 0.100, mirostat_ent = 5.000, adaptive_target = -1.000, adaptive_decay = 0.900
slot launch_slot_: id  1 | task 34 | processing task, is_child = 0
slot cache_idle_s: id  0 | task -1 | saving idle slot to prompt cache
srv   prompt_save:  - saving prompt with length 65, total state size = 2.032 MiB (draft: 0.000 MiB)
slot  prompt_save: id  0 | task -1 | prompt cache save took 8.89 ms
srv        update:  - cache state: 1 prompts, 2.032 MiB (limits: 8192.000 MiB, 16384 tokens, 261995 est)
srv        update:    - prompt 0x115c12e0:      65 tokens, checkpoints:  0,     2.032 MiB
slot cache_idle_s: id  2 | task -1 | saving idle slot to prompt cache
slot cache_idle_s: id  3 | task -1 | saving idle slot to prompt cache
slot   operator(): id  1 | task 34 | new prompt, n_ctx_slot = 4096, n_keep = 4, task.n_tokens = 1027
slot   operator(): id  1 | task 34 | cached n_tokens = 0, memory_seq_rm [0, end)
slot print_timing: id  1 | task 34 | prompt processing, n_tokens =   1024, progress = 1.00, t =  16.36 s / 62.59 tokens per second
slot   operator(): id  1 | task 34 | cached n_tokens = 1024, memory_seq_rm [1024, end)
slot init_sampler: id  1 | task 34 | init sampler, took 0.07 ms, tokens: text = 1027, total = 1027
slot print_timing: id  1 | task 34 | prompt eval time =   29403.34 ms /  1027 tokens (   28.63 ms per token,    34.93 tokens per second)
slot print_timing: id  1 | task 34 |        eval time =  198262.25 ms /    16 tokens (13217.48 ms per token,     0.08 tokens per second)
slot print_timing: id  1 | task 34 |       total time =  227665.59 ms /  1043 tokens
slot print_timing: id  1 | task 34 |    graphs reused =         45
slot print_timing: id  1 | task 34 |   graph reallocs =          0    /     0        (same size) / (changed size)
slot      release: id  1 | task 34 | stop processing: n_tokens = 1042, truncated = 0
srv  update_slots: all slots are idle

```
