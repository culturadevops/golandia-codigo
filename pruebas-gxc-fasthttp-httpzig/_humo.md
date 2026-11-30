# fasthttp contra http.zig (+ net/http) · el mismo endpoint · corrida 1 (HUMO)

> Corrida del 2026-11-29 19:32, con el candado `_logs/banco.lock` tomado y sin `fab producir` vivo. Regenerable con `python investigacion/pruebas_gxc_fasthttp_httpzig.py 1`. Orden: httpz → httpz-1w2h → nethttp → fasthttp. Cada carga: wrk -t6 -d4s (6 CPU) contra GET /usuarios/42; servidor 2 CPU, 1 GiB; contenedor nuevo por variante y 5 s de calentamiento.

## 0 · Versiones, binario y líneas de código

- `go version go1.27.4 linux/amd64` · github.com/valyala/fasthttp v1.80.0 h1:10pVr/QLFGbSX8ikDS0i+wOi2AGY2Sy0TACVpoiG+7U= · Zig `0.17.1` · http.zig commit 78059fc (2026-11-28, «Thread pool: one shared queue for all workers»)

| servidor | binario | binario pequeño | imagen | líneas |
|---|---:|---:|---:|---:|
| fasthttp | 9.28 MiB | 6.32 MiB (-s -w) | 5.26 MiB | 55 |
| httpz | 5.11 MiB (ReleaseFast) | 0.30 MiB (ReleaseSmall) | 1.42 MiB | 50 |
| nethttp | 9.25 MiB | 6.28 MiB (-s -w) | 5.27 MiB | 50 |

- ajenos vivos: [] · CPU de Windows: 41 %

## 1 · ¿Responden lo mismo? (códigos y bytes del cuerpo)

- httpz: códigos [200, 200, 404, 400] · GET /usuarios/42 → `{"id":42,"nombre":"Usuario 42","email":"usuario42@ejemplo.com","edad":59}` (73 bytes) · 400 → `{"error":"Bad Request"}` · contador → `{"peticiones":6}` · ⛔ DISTINTO (respondió a los 0.4 s)
  - cabeceras: Content-Type: application/json; charset=UTF-8 | Content-Length: 73
