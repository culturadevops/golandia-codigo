# fasthttp contra http.zig (+ net/http) · el mismo endpoint · corrida 1

> Corrida del 2026-11-29 19:34, con el candado `_logs/banco.lock` tomado y sin `fab producir` vivo. Regenerable con `python investigacion/pruebas_gxc_fasthttp_httpzig.py 1`. Orden: httpz → httpz-1w2h → nethttp → fasthttp. Cada carga: wrk -t6 -d15s (6 CPU) contra GET /usuarios/42; servidor 2 CPU, 1 GiB; contenedor nuevo por variante y 5 s de calentamiento.

## 0 · Versiones, binario y líneas de código

- `go version go1.27.4 linux/amd64` · github.com/valyala/fasthttp v1.80.0 h1:10pVr/QLFGbSX8ikDS0i+wOi2AGY2Sy0TACVpoiG+7U= · Zig `0.17.1` · http.zig commit 78059fc (2026-11-28, «Thread pool: one shared queue for all workers»)

| servidor | binario | binario pequeño | imagen | líneas |
|---|---:|---:|---:|---:|
| fasthttp | 9.28 MiB | 6.32 MiB (-s -w) | 5.26 MiB | 55 |
| httpz | 5.11 MiB (ReleaseFast) | 0.30 MiB (ReleaseSmall) | 1.42 MiB | 50 |
| nethttp | 9.25 MiB | 6.28 MiB (-s -w) | 5.27 MiB | 50 |

- ajenos vivos: [] · CPU de Windows: 32 %

## 1 · ¿Responden lo mismo? (códigos y bytes del cuerpo)

- httpz: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Content-Type: application/json; charset=UTF-8 | Content-Length: 73
- httpz-1w2h: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Content-Type: application/json; charset=UTF-8 | Content-Length: 73
- nethttp: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Content-Type: application/json | Date: Mon, 30 Nov 2026 00:34:30 GMT | Content-Length: 73
- fasthttp: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ✅ mismos bytes (respondió a los 0.4 s)
  - cabeceras: Server: fasthttp | Date: Mon, 30 Nov 2026 00:34:31 GMT | Content-Type: application/json | Content-Length: 73

## 2 · Las cargas (GET /usuarios/42)

### httpz (Zig) · en reposo 2.4 MiB y 34 hilos

- c16 (c=16): **62918 pet/s** · p50 0.10 ms · p99 48.13 ms · CPU media 199.4 % (sin el arranque) · memoria máx 6.7 MiB · hilos máx 34 · wrk 944983 respuestas (0 no-2xx) · el servidor contó 944995 (✅) · errores de socket: connect 0, read 0, write 0, timeout 12
- c64 (c=64): **92773 pet/s** · p50 0.32 ms · p99 59.72 ms · CPU media 199.2 % (sin el arranque) · memoria máx 7.0 MiB · hilos máx 34 · wrk 1400903 respuestas (0 no-2xx) · el servidor contó 1400949 (✅)
- c256 (c=256): **96611 pet/s** · p50 1.37 ms · p99 61.65 ms · CPU media 200.7 % (sin el arranque) · memoria máx 10.5 MiB · hilos máx 34 · wrk 1457732 respuestas (0 no-2xx) · el servidor contó 1457970 (✅)
- c1024 (c=1024): **84169 pet/s** · p50 7.08 ms · p99 65.48 ms · CPU media 199.9 % (sin el arranque) · memoria máx 24.1 MiB · hilos máx 34 · wrk 1266826 respuestas (0 no-2xx) · el servidor contó 1267846 (✅)
- c64-close (c=64, Connection: close): **50347 pet/s** · p50 0.47 ms · p99 36.02 ms · CPU media 200.3 % (sin el arranque) · memoria máx 20.2 MiB · hilos máx 34 · wrk 756725 respuestas (0 no-2xx) · el servidor contó 756758 (✅) · errores de socket: connect 0, read 756712, write 0, timeout 43

### httpz-1w2h (Zig, WORKERS=1 HILOS=2) · en reposo 1.6 MiB y 4 hilos

- c16 (c=16): **171205 pet/s** · p50 0.06 ms · p99 0.23 ms · CPU media 136.7 % (sin el arranque) · memoria máx 5.0 MiB · hilos máx 4 · wrk 2584995 respuestas (0 no-2xx) · el servidor contó 2585003 (✅) · errores de socket: connect 0, read 0, write 0, timeout 12
- c64 (c=64): **438668 pet/s** · p50 0.09 ms · p99 22.20 ms · CPU media 199.5 % (sin el arranque) · memoria máx 3.9 MiB · hilos máx 4 · wrk 6596254 respuestas (0 no-2xx) · el servidor contó 6596295 (✅)
- c256 (c=256): **420236 pet/s** · p50 0.41 ms · p99 24.44 ms · CPU media 198.8 % (sin el arranque) · memoria máx 7.5 MiB · hilos máx 4 · wrk 6332554 respuestas (0 no-2xx) · el servidor contó 6332790 (✅) · errores de socket: connect 0, read 0, write 0, timeout 241
- c1024 (c=1024): **359594 pet/s** · p50 1.96 ms · p99 24.28 ms · CPU media 199.6 % (sin el arranque) · memoria máx 21.1 MiB · hilos máx 4 · wrk 5428814 respuestas (0 no-2xx) · el servidor contó 5429784 (✅)
- c64-close (c=64, Connection: close): **127212 pet/s** · p50 0.21 ms · p99 1.44 ms · CPU media 199.3 % (sin el arranque) · memoria máx 20.7 MiB · hilos máx 4 · wrk 1920667 respuestas (0 no-2xx) · el servidor contó 1920689 (✅) · errores de socket: connect 0, read 1920653, write 0, timeout 34

### nethttp (Go) · en reposo 1.6 MiB y 4 hilos

- c16 (c=16): **200229 pet/s** · p50 0.05 ms · p99 0.46 ms · CPU media 194.3 % (sin el arranque) · memoria máx 9.7 MiB · hilos máx 6 · wrk 3023250 respuestas (0 no-2xx) · el servidor contó 3023251 (✅) · errores de socket: connect 0, read 0, write 0, timeout 12
- c64 (c=64): **221645 pet/s** · p50 0.24 ms · p99 1.23 ms · CPU media 196.5 % (sin el arranque) · memoria máx 10.4 MiB · hilos máx 6 · wrk 3346827 respuestas (0 no-2xx) · el servidor contó 3346875 (✅)
- c256 (c=256): **200903 pet/s** · p50 1.20 ms · p99 3.89 ms · CPU media 196.7 % (sin el arranque) · memoria máx 15.2 MiB · hilos máx 6 · wrk 3033257 respuestas (0 no-2xx) · el servidor contó 3033502 (✅) · errores de socket: connect 0, read 0, write 0, timeout 2
- c1024 (c=1024): **150911 pet/s** · p50 6.62 ms · p99 10.91 ms · CPU media 198.8 % (sin el arranque) · memoria máx 45.0 MiB · hilos máx 6 · wrk 2278661 respuestas (0 no-2xx) · el servidor contó 2279653 (✅) · errores de socket: connect 0, read 0, write 0, timeout 1
- c64-close (c=64, Connection: close): **19904 pet/s** · p50 0.66 ms · p99 10.69 ms · CPU media 57.4 % (sin el arranque) · memoria máx 35.1 MiB · hilos máx 6 · wrk 300126 respuestas (0 no-2xx) · el servidor contó 300143 (✅)

### fasthttp (Go) · en reposo 2.5 MiB y 4 hilos

- c16 (c=16): **248229 pet/s** · p50 0.04 ms · p99 0.31 ms · CPU media 182.0 % (sin el arranque) · memoria máx 10.0 MiB · hilos máx 7 · wrk 3748078 respuestas (0 no-2xx) · el servidor contó 3748084 (✅) · errores de socket: connect 0, read 0, write 0, timeout 7
- c64 (c=64): **375041 pet/s** · p50 0.14 ms · p99 0.78 ms · CPU media 198.8 % (sin el arranque) · memoria máx 9.9 MiB · hilos máx 7 · wrk 5663182 respuestas (0 no-2xx) · el servidor contó 5663232 (✅) · errores de socket: connect 0, read 0, write 0, timeout 60
- c256 (c=256): **353428 pet/s** · p50 0.69 ms · p99 2.09 ms · CPU media 199.3 % (sin el arranque) · memoria máx 14.9 MiB · hilos máx 7 · wrk 5334324 respuestas (0 no-2xx) · el servidor contó 5334565 (✅)
- c1024 (c=1024): **240470 pet/s** · p50 3.94 ms · p99 7.64 ms · CPU media 199.6 % (sin el arranque) · memoria máx 43.2 MiB · hilos máx 7 · wrk 3622624 respuestas (0 no-2xx) · el servidor contó 3623528 (✅)
- c64-close (c=64, Connection: close): **29929 pet/s** · p50 0.41 ms · p99 11.44 ms · CPU media 57.7 % (sin el arranque) · memoria máx 38.3 MiB · hilos máx 7 · wrk 451802 respuestas (0 no-2xx) · el servidor contó 451819 (✅)

## 3 · La tabla (pet/s · p99 ms · memoria máx MiB)

| carga | fasthttp | httpz | httpz-1w2h | nethttp |
|---|---:|---:|---:|---:|
| c16 | 248229 · 0.31 · 10.0 | 62918 · 48.13 · 6.7 | 171205 · 0.23 · 5.0 | 200229 · 0.46 · 9.7 |
| c64 | 375041 · 0.78 · 9.9 | 92773 · 59.72 · 7.0 | 438668 · 22.20 · 3.9 | 221645 · 1.23 · 10.4 |
| c256 | 353428 · 2.09 · 14.9 | 96611 · 61.65 · 10.5 | 420236 · 24.44 · 7.5 | 200903 · 3.89 · 15.2 |
| c1024 | 240470 · 7.64 · 43.2 | 84169 · 65.48 · 24.1 | 359594 · 24.28 · 21.1 | 150911 · 10.91 · 45.0 |
| c64-close | 29929 · 11.44 · 38.3 | 50347 · 36.02 · 20.2 | 127212 · 1.44 · 20.7 | 19904 · 10.69 · 35.1 |

> Terminó 2026-11-29 19:40. CPU de Windows al final: 28 %.
