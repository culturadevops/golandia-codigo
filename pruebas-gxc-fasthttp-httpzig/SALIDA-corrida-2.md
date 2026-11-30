# fasthttp contra http.zig (+ net/http) · el mismo endpoint · corrida 2

> Corrida del 2026-11-29 19:40, con el candado `_logs/banco.lock` tomado y sin `fab producir` vivo. Regenerable con `python investigacion/pruebas_gxc_fasthttp_httpzig.py 2`. Orden: httpz-1w2h → nethttp → fasthttp → httpz. Cada carga: wrk -t6 -d15s (6 CPU) contra GET /usuarios/42; servidor 2 CPU, 1 GiB; contenedor nuevo por variante y 5 s de calentamiento.

## 0 · Versiones, binario y líneas de código

- `go version go1.27.4 linux/amd64` · github.com/valyala/fasthttp v1.80.0 h1:10pVr/QLFGbSX8ikDS0i+wOi2AGY2Sy0TACVpoiG+7U= · Zig `0.17.1` · http.zig commit 78059fc (2026-11-28, «Thread pool: one shared queue for all workers»)

| servidor | binario | binario pequeño | imagen | líneas |
|---|---:|---:|---:|---:|
| fasthttp | 9.28 MiB | 6.32 MiB (-s -w) | 5.26 MiB | 55 |
| httpz | 5.11 MiB (ReleaseFast) | 0.30 MiB (ReleaseSmall) | 1.42 MiB | 50 |
| nethttp | 9.25 MiB | 6.28 MiB (-s -w) | 5.27 MiB | 50 |

- ajenos vivos: [] · CPU de Windows: 36 %

## 1 · ¿Responden lo mismo? (códigos y bytes del cuerpo)

- httpz-1w2h: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Content-Type: application/json; charset=UTF-8 | Content-Length: 73
- nethttp: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Content-Type: application/json | Date: Mon, 30 Nov 2026 00:40:53 GMT | Content-Length: 73
- fasthttp: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Server: fasthttp | Date: Mon, 30 Nov 2026 00:40:53 GMT | Content-Type: application/json | Content-Length: 73
- httpz: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Content-Type: application/json; charset=UTF-8 | Content-Length: 73

## 2 · Las cargas (GET /usuarios/42)

### httpz-1w2h (Zig, WORKERS=1 HILOS=2) · en reposo 1.4 MiB y 4 hilos

- c16 (c=16): **167155 pet/s** · p50 0.06 ms · p99 0.27 ms · CPU media 139.4 % (sin el arranque) · memoria máx 4.0 MiB · hilos máx 4 · wrk 2524008 respuestas (0 no-2xx) · el servidor contó 2524008 (✅)
- c64 (c=64): **420578 pet/s** · p50 0.09 ms · p99 22.00 ms · CPU media 198.7 % (sin el arranque) · memoria máx 4.0 MiB · hilos máx 4 · wrk 6324759 respuestas (0 no-2xx) · el servidor contó 6324793 (✅) · errores de socket: connect 0, read 0, write 0, timeout 57
- c256 (c=256): **414592 pet/s** · p50 0.41 ms · p99 24.11 ms · CPU media 199.6 % (sin el arranque) · memoria máx 7.1 MiB · hilos máx 4 · wrk 6253598 respuestas (0 no-2xx) · el servidor contó 6253831 (✅) · errores de socket: connect 0, read 0, write 0, timeout 249
- c1024 (c=1024): **329881 pet/s** · p50 2.26 ms · p99 25.09 ms · CPU media 199.2 % (sin el arranque) · memoria máx 21.2 MiB · hilos máx 4 · wrk 4979489 respuestas (0 no-2xx) · el servidor contó 4980486 (✅)
- c64-close (c=64, Connection: close): **124816 pet/s** · p50 0.21 ms · p99 1.41 ms · CPU media 199.0 % (sin el arranque) · memoria máx 20.0 MiB · hilos máx 4 · wrk 1877307 respuestas (0 no-2xx) · el servidor contó 1877334 (✅) · errores de socket: connect 0, read 1877293, write 0, timeout 40

### nethttp (Go) · en reposo 2.4 MiB y 4 hilos

- c16 (c=16): **198015 pet/s** · p50 0.05 ms · p99 0.52 ms · CPU media 194.0 % (sin el arranque) · memoria máx 9.9 MiB · hilos máx 6 · wrk 2970253 respuestas (0 no-2xx) · el servidor contó 2970258 (✅) · errores de socket: connect 0, read 0, write 0, timeout 11
- c64 (c=64): **212881 pet/s** · p50 0.25 ms · p99 1.38 ms · CPU media 196.3 % (sin el arranque) · memoria máx 9.8 MiB · hilos máx 6 · wrk 3214452 respuestas (0 no-2xx) · el servidor contó 3214506 (✅)
- c256 (c=256): **197941 pet/s** · p50 1.22 ms · p99 3.93 ms · CPU media 197.0 % (sin el arranque) · memoria máx 15.9 MiB · hilos máx 7 · wrk 2984354 respuestas (0 no-2xx) · el servidor contó 2984596 (✅) · errores de socket: connect 0, read 0, write 0, timeout 1
- c1024 (c=1024): **145746 pet/s** · p50 6.87 ms · p99 10.94 ms · CPU media 199.3 % (sin el arranque) · memoria máx 45.3 MiB · hilos máx 7 · wrk 2200385 respuestas (0 no-2xx) · el servidor contó 2201399 (✅)
- c64-close (c=64, Connection: close): **19770 pet/s** · p50 0.69 ms · p99 10.71 ms · CPU media 59.0 % (sin el arranque) · memoria máx 34.8 MiB · hilos máx 7 · wrk 298440 respuestas (0 no-2xx) · el servidor contó 298448 (✅)

### fasthttp (Go) · en reposo 2.4 MiB y 4 hilos

- c16 (c=16): **245284 pet/s** · p50 0.04 ms · p99 0.42 ms · CPU media 181.7 % (sin el arranque) · memoria máx 10.7 MiB · hilos máx 7 · wrk 3679259 respuestas (0 no-2xx) · el servidor contó 3679266 (✅) · errores de socket: connect 0, read 0, write 0, timeout 12
- c64 (c=64): **376244 pet/s** · p50 0.14 ms · p99 0.74 ms · CPU media 199.4 % (sin el arranque) · memoria máx 9.6 MiB · hilos máx 7 · wrk 5681269 respuestas (0 no-2xx) · el servidor contó 5681314 (✅)
- c256 (c=256): **358620 pet/s** · p50 0.68 ms · p99 2.04 ms · CPU media 199.6 % (sin el arranque) · memoria máx 15.2 MiB · hilos máx 7 · wrk 5410015 respuestas (0 no-2xx) · el servidor contó 5410241 (✅) · errores de socket: connect 0, read 0, write 0, timeout 123
- c1024 (c=1024): **248945 pet/s** · p50 3.81 ms · p99 7.42 ms · CPU media 199.9 % (sin el arranque) · memoria máx 42.7 MiB · hilos máx 7 · wrk 3754541 respuestas (0 no-2xx) · el servidor contó 3755556 (✅)
- c64-close (c=64, Connection: close): **28154 pet/s** · p50 0.41 ms · p99 11.02 ms · CPU media 55.1 % (sin el arranque) · memoria máx 38.3 MiB · hilos máx 7 · wrk 425090 respuestas (0 no-2xx) · el servidor contó 425114 (✅) · errores de socket: connect 0, read 0, write 0, timeout 2

### httpz (Zig) · en reposo 2.5 MiB y 34 hilos

- c16 (c=16): **63283 pet/s** · p50 0.09 ms · p99 49.38 ms · CPU media 199.4 % (sin el arranque) · memoria máx 6.5 MiB · hilos máx 34 · wrk 949230 respuestas (0 no-2xx) · el servidor contó 949236 (✅) · errores de socket: connect 0, read 0, write 0, timeout 10
- c64 (c=64): **93509 pet/s** · p50 0.30 ms · p99 60.49 ms · CPU media 200.8 % (sin el arranque) · memoria máx 7.2 MiB · hilos máx 34 · wrk 1405903 respuestas (0 no-2xx) · el servidor contó 1405953 (✅)
- c256 (c=256): **97760 pet/s** · p50 1.27 ms · p99 61.96 ms · CPU media 200.6 % (sin el arranque) · memoria máx 10.4 MiB · hilos máx 34 · wrk 1473768 respuestas (0 no-2xx) · el servidor contó 1474020 (✅)
- c1024 (c=1024): **83991 pet/s** · p50 7.37 ms · p99 63.83 ms · CPU media 199.8 % (sin el arranque) · memoria máx 24.9 MiB · hilos máx 34 · wrk 1262191 respuestas (0 no-2xx) · el servidor contó 1263210 (✅)
- c64-close (c=64, Connection: close): **50826 pet/s** · p50 0.45 ms · p99 36.12 ms · CPU media 199.9 % (sin el arranque) · memoria máx 19.6 MiB · hilos máx 34 · wrk 763215 respuestas (0 no-2xx) · el servidor contó 763261 (✅) · errores de socket: connect 0, read 763207, write 0, timeout 59

## 3 · La tabla (pet/s · p99 ms · memoria máx MiB)

| carga | fasthttp | httpz | httpz-1w2h | nethttp |
|---|---:|---:|---:|---:|
| c16 | 245284 · 0.42 · 10.7 | 63283 · 49.38 · 6.5 | 167155 · 0.27 · 4.0 | 198015 · 0.52 · 9.9 |
| c64 | 376244 · 0.74 · 9.6 | 93509 · 60.49 · 7.2 | 420578 · 22.00 · 4.0 | 212881 · 1.38 · 9.8 |
| c256 | 358620 · 2.04 · 15.2 | 97760 · 61.96 · 10.4 | 414592 · 24.11 · 7.1 | 197941 · 3.93 · 15.9 |
| c1024 | 248945 · 7.42 · 42.7 | 83991 · 63.83 · 24.9 | 329881 · 25.09 · 21.2 | 145746 · 10.94 · 45.3 |
| c64-close | 28154 · 11.02 · 38.3 | 50826 · 36.12 · 19.6 | 124816 · 1.41 · 20.0 | 19770 · 10.71 · 34.8 |

> Terminó 2026-11-29 19:47. CPU de Windows al final: 33 %.
