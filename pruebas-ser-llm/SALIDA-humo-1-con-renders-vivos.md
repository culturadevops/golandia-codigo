# Prueba de humo · 2026-12-03 14:43


## mistralrs

- /v1/models a los 7.0 s:
```
{"object":"list","data":[{"id":"default","object":"model","created":1796327036,"owned_by":"local","root":"default"},{"id":"/m","object":"model","created":1796327036,"owned_by":"local","root":"/m","status":"loaded"}]}
```
- modelos: ['default', '/m']
- mistralrs: primera respuesta completa a los **12.8 s** de `docker run` (incluye cargar el modelo)
- corto: tokens de prompt None, generados None, primer token 837.3 ms · texto: `'Una tabla hash es una estructura de datos que utiliza un algoritmo de'`
- largo: tokens de prompt None, generados None, primer token 4460.8 ms · texto: `'La versión 1.1.0 introdujo la opción de limitar p'`
- últimas líneas del log:
```
4:02.201394Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request started: request_id=req_7f5c447b722a4c26ae85b4ad834c0bfb method=POST route=/v1/completions path=/v1/completions model=/m content_length=214
[2m2026-12-03T19:44:05.692127Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 4.20 (prefill 3.20, decode 1.00), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:44:09.876851Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_7f5c447b722a4c26ae85b4ad834c0bfb method=POST route=/v1/completions model=/m status=200 outcome=completed duration_ms=7675.477
[2m2026-12-03T19:44:10.390827Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request started: request_id=req_2a9305422ed3464b93d5ceb05a2fc99f method=POST route=/v1/completions path=/v1/completions model=/m content_length=214
[2m2026-12-03T19:44:10.692246Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 2.00 (prefill 0.00, decode 2.00), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:44:15.691602Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 5.40 (prefill 3.20, decode 2.20), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:44:17.285377Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_2a9305422ed3464b93d5ceb05a2fc99f method=POST route=/v1/completions model=/m status=200 outcome=completed duration_ms=6895.323
[2m2026-12-03T19:44:17.774132Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request started: request_id=req_58e7769b34534e3296f5f903c8eecbe9 method=POST route=/v1/completions path=/v1/completions model=/m content_length=4257
[2m2026-12-03T19:44:20.691725Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 0.80 (prefill 0.00, decode 0.80), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:44:25.691847Z[0m [32m INFO[0m [2mmistralrs_core::engine::logger[0m[2m:[0m Throughput (T/s) 200.20 (prefill 198.60, decode 1.60), Prefix cache hitrate 0.00%, 1 running, 0 waiting
[2m2026-12-03T19:44:28.165087Z[0m [32m INFO[0m [2mmistralrs_server_core::metrics[0m[2m:[0m request completed: request_id=req_58e7769b34534e3296f5f903c8eecbe9 method=POST route=/v1/completions model=/m status=200 outcome=completed duration_ms=10390.982

```

## ollama

- ollama create: rc=0 · `success [K[?25h[?2026l` (7.1 s desde docker run)
- ollama: primera respuesta completa a los **238.1 s** de `docker run` (incluye cargar el modelo)
