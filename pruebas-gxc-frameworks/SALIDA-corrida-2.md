# ¿Gin, Echo, Fiber o Chi? (+ net/http) · el mismo API, medido · corrida 2

> Corrida del 2026-11-29 18:56, con el candado `_logs/banco.lock` tomado y sin `fab producir` vivo. Regenerable con `python investigacion/pruebas_gxc_frameworks.py 2`. Orden: echo → fiber → chi → nethttp → gin. Cada carga: wrk -t6 -d15s (6 CPU); servidor 2 CPU, 1 GiB; contenedor nuevo por servidor y 5 s de calentamiento.

## 0 · Versiones, binario, dependencias y líneas de código

- `go version go1.27.4 linux/amd64` · CGO_ENABLED=0 · -trimpath · imagen FROM scratch

| servidor | módulos (go version -m) | binario | binario -s -w | imagen | dependencias | líneas de main.go |
|---|---|---:|---:|---:|---:|---:|
| nethttp | github.com/go-playground/validator/v10 v10.30.6 | 13.34 MiB | 9.18 MiB | 7.27 MiB | 8 | 51 |
| gin | github.com/gin-gonic/gin v1.12.0, github.com/go-playground/validator/v10 v10.30.6 | 29.68 MiB | 20.25 MiB | 15.43 MiB | 19 | 45 |
| echo | github.com/go-playground/validator/v10 v10.30.6, github.com/labstack/echo/v5 v5.4.7 | 14.19 MiB | 9.76 MiB | 7.75 MiB | 9 | 43 |
| fiber | github.com/go-playground/validator/v10 v10.30.6, github.com/gofiber/fiber/v3 v3.7.0, github.com/valyala/fasthttp v1.78.0 | 22.45 MiB | 15.40 MiB | 12.28 MiB | 21 | 41 |
| chi | github.com/go-chi/chi/v5 v5.5.0, github.com/go-playground/validator/v10 v10.30.6 | 13.44 MiB | 9.25 MiB | 7.33 MiB | 9 | 53 |

- lo común (comun/comun.go, igual para todos): 65 líneas
- ajenos vivos: [] · CPU de Windows: 27 %

## 1 · ¿Responden lo mismo? (9 peticiones; se compara código y JSON, ignorando el id del POST y el contador)

- echo: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: echo | Date: Sun, 29 Nov 2026 23:56:25 GMT | Content-Length: 74
- fiber: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.4 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Date: Sun, 29 Nov 2026 23:56:25 GMT | Content-Type: application/json; charset=utf-8 | Content-Length: 73 | X-Banco: fiber
- chi: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: chi | Date: Sun, 29 Nov 2026 23:56:27 GMT | Content-Length: 74
- nethttp: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: nethttp | Date: Sun, 29 Nov 2026 23:56:28 GMT | Content-Length: 74
- gin: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json; charset=utf-8 | X-Banco: gin | Date: Sun, 29 Nov 2026 23:56:29 GMT | Content-Length: 73

- la referencia (códigos y JSON): [(200, '{"ok": true}'), (200, '{"edad": 59, "email": "usuario42@ejemplo.com", "id": 42, "nombre": "Us'), (404, '{"error": "Not Found"}'), (400, '{"error": "Bad Request"}'), (200, '[{"edad": 18, "email": "usuario1@ejemplo.com", "id": 1, "nombre": "Usu'), (201, '{"edad": 30, "email": "ana@ejemplo.com", "id": "(nuevo)", "nombre": "A'), (400, '{"campos": ["Nombre", "Email", "Edad"], "error": "datos inválidos"}'), (400, '{"error": "json inválido"}'), (200, '"(contador)"')]

## 2 · Las cargas

### echo · memoria en reposo 2.8 MiB

- uno-c16 (GET /usuarios/42, c=16): **225013 pet/s** · p50 0.04 ms · p99 0.25 ms · CPU media 195.7 % (sin el arranque) · memoria máx 10.7 MiB · hilos máx 8 · wrk 3397468 respuestas (0 no-2xx) · el middleware contó 3397470 (✅) · errores de socket: connect 0, read 0, write 0, timeout 11
- uno-c64 (GET /usuarios/42, c=64): **236906 pet/s** · p50 0.23 ms · p99 0.87 ms · CPU media 196.4 % (sin el arranque) · memoria máx 10.7 MiB · hilos máx 9 · wrk 3577317 respuestas (0 no-2xx) · el middleware contó 3577372 (✅)
- uno-c256 (GET /usuarios/42, c=256): **227701 pet/s** · p50 1.10 ms · p99 2.62 ms · CPU media 197.5 % (sin el arranque) · memoria máx 17.1 MiB · hilos máx 9 · wrk 3427305 respuestas (0 no-2xx) · el middleware contó 3427546 (✅) · errores de socket: connect 0, read 0, write 0, timeout 41
- lista50-c64 (GET /usuarios?limite=50, c=64): **120795 pet/s** · p50 0.46 ms · p99 1.60 ms · CPU media 197.8 % (sin el arranque) · memoria máx 13.0 MiB · hilos máx 9 · wrk 1824006 respuestas (0 no-2xx) · el middleware contó 1824061 (✅)
- post-c64 (POST /usuarios, c=64): **185490 pet/s** · p50 0.29 ms · p99 1.08 ms · CPU media 196.6 % (sin el arranque) · memoria máx 11.6 MiB · hilos máx 9 · wrk 2800661 respuestas (0 no-2xx) · el middleware contó 2800715 (✅) · errores de socket: connect 0, read 0, write 0, timeout 54
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **19069 pet/s** · p50 0.70 ms · p99 7.89 ms · CPU media 49.7 % (sin el arranque) · memoria máx 15.9 MiB · hilos máx 9 · wrk 287891 respuestas (0 no-2xx) · el middleware contó 287891 (✅)

### fiber · memoria en reposo 3.3 MiB

- uno-c16 (GET /usuarios/42, c=16): **315630 pet/s** · p50 0.03 ms · p99 0.10 ms · CPU media 190.1 % (sin el arranque) · memoria máx 11.1 MiB · hilos máx 6 · wrk 4765835 respuestas (0 no-2xx) · el middleware contó 4765839 (✅)
- uno-c64 (GET /usuarios/42, c=64): **405288 pet/s** · p50 0.13 ms · p99 0.43 ms · CPU media 199.4 % (sin el arranque) · memoria máx 9.9 MiB · hilos máx 6 · wrk 6087967 respuestas (0 no-2xx) · el middleware contó 6088021 (✅) · errores de socket: connect 0, read 0, write 0, timeout 60
- uno-c256 (GET /usuarios/42, c=256): **389815 pet/s** · p50 0.64 ms · p99 1.32 ms · CPU media 199.9 % (sin el arranque) · memoria máx 20.5 MiB · hilos máx 6 · wrk 5862537 respuestas (0 no-2xx) · el middleware contó 5862778 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **141289 pet/s** · p50 0.39 ms · p99 1.30 ms · CPU media 196.4 % (sin el arranque) · memoria máx 17.1 MiB · hilos máx 6 · wrk 2133358 respuestas (0 no-2xx) · el middleware contó 2133410 (✅)
- post-c64 (POST /usuarios, c=64): **301837 pet/s** · p50 0.18 ms · p99 0.63 ms · CPU media 199.1 % (sin el arranque) · memoria máx 11.5 MiB · hilos máx 6 · wrk 4533753 respuestas (0 no-2xx) · el middleware contó 4533808 (✅) · errores de socket: connect 0, read 0, write 0, timeout 59
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **26599 pet/s** · p50 0.41 ms · p99 8.10 ms · CPU media 46.2 % (sin el arranque) · memoria máx 17.3 MiB · hilos máx 7 · wrk 401598 respuestas (0 no-2xx) · el middleware contó 401603 (✅)

### chi · memoria en reposo 2.8 MiB

- uno-c16 (GET /usuarios/42, c=16): **226300 pet/s** · p50 0.04 ms · p99 0.27 ms · CPU media 194.6 % (sin el arranque) · memoria máx 10.2 MiB · hilos máx 6 · wrk 3416970 respuestas (0 no-2xx) · el middleware contó 3416973 (✅)
- uno-c64 (GET /usuarios/42, c=64): **234900 pet/s** · p50 0.23 ms · p99 0.97 ms · CPU media 194.3 % (sin el arranque) · memoria máx 10.8 MiB · hilos máx 6 · wrk 3528806 respuestas (0 no-2xx) · el middleware contó 3528856 (✅) · errores de socket: connect 0, read 0, write 0, timeout 60
- uno-c256 (GET /usuarios/42, c=256): **229069 pet/s** · p50 1.09 ms · p99 2.55 ms · CPU media 196.9 % (sin el arranque) · memoria máx 17.1 MiB · hilos máx 6 · wrk 3456600 respuestas (0 no-2xx) · el middleware contó 3456848 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **123981 pet/s** · p50 0.45 ms · p99 1.49 ms · CPU media 197.3 % (sin el arranque) · memoria máx 12.7 MiB · hilos máx 6 · wrk 1863107 respuestas (0 no-2xx) · el middleware contó 1863157 (✅) · errores de socket: connect 0, read 0, write 0, timeout 60
- post-c64 (POST /usuarios, c=64): **182010 pet/s** · p50 0.30 ms · p99 1.10 ms · CPU media 195.8 % (sin el arranque) · memoria máx 11.0 MiB · hilos máx 6 · wrk 2748303 respuestas (0 no-2xx) · el middleware contó 2748357 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **19006 pet/s** · p50 0.68 ms · p99 8.08 ms · CPU media 48.6 % (sin el arranque) · memoria máx 15.4 MiB · hilos máx 6 · wrk 286686 respuestas (0 no-2xx) · el middleware contó 286695 (✅)

### nethttp · memoria en reposo 2.8 MiB

- uno-c16 (GET /usuarios/42, c=16): **221625 pet/s** · p50 0.04 ms · p99 0.28 ms · CPU media 195.0 % (sin el arranque) · memoria máx 10.1 MiB · hilos máx 5 · wrk 3324293 respuestas (0 no-2xx) · el middleware contó 3324299 (✅) · errores de socket: connect 0, read 0, write 0, timeout 11
- uno-c64 (GET /usuarios/42, c=64): **240643 pet/s** · p50 0.23 ms · p99 0.89 ms · CPU media 196.5 % (sin el arranque) · memoria máx 10.6 MiB · hilos máx 5 · wrk 3633698 respuestas (0 no-2xx) · el middleware contó 3633746 (✅)
- uno-c256 (GET /usuarios/42, c=256): **233153 pet/s** · p50 1.07 ms · p99 2.59 ms · CPU media 197.4 % (sin el arranque) · memoria máx 16.8 MiB · hilos máx 5 · wrk 3517213 respuestas (0 no-2xx) · el middleware contó 3517448 (✅) · errores de socket: connect 0, read 0, write 0, timeout 185
- lista50-c64 (GET /usuarios?limite=50, c=64): **123673 pet/s** · p50 0.45 ms · p99 1.52 ms · CPU media 197.5 % (sin el arranque) · memoria máx 12.6 MiB · hilos máx 5 · wrk 1867413 respuestas (0 no-2xx) · el middleware contó 1867465 (✅)
- post-c64 (POST /usuarios, c=64): **184300 pet/s** · p50 0.29 ms · p99 1.11 ms · CPU media 195.9 % (sin el arranque) · memoria máx 11.4 MiB · hilos máx 5 · wrk 2782701 respuestas (0 no-2xx) · el middleware contó 2782753 (✅) · errores de socket: connect 0, read 0, write 0, timeout 59
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **20040 pet/s** · p50 0.69 ms · p99 8.32 ms · CPU media 57.1 % (sin el arranque) · memoria máx 16.2 MiB · hilos máx 5 · wrk 302205 respuestas (0 no-2xx) · el middleware contó 302205 (✅)

### gin · memoria en reposo 2.8 MiB

- uno-c16 (GET /usuarios/42, c=16): **219290 pet/s** · p50 0.04 ms · p99 0.28 ms · CPU media 195.0 % (sin el arranque) · memoria máx 10.7 MiB · hilos máx 5 · wrk 3311194 respuestas (0 no-2xx) · el middleware contó 3311199 (✅)
- uno-c64 (GET /usuarios/42, c=64): **236465 pet/s** · p50 0.23 ms · p99 0.94 ms · CPU media 196.1 % (sin el arranque) · memoria máx 10.4 MiB · hilos máx 6 · wrk 3556110 respuestas (0 no-2xx) · el middleware contó 3556158 (✅) · errores de socket: connect 0, read 0, write 0, timeout 58
- uno-c256 (GET /usuarios/42, c=256): **231665 pet/s** · p50 1.07 ms · p99 2.62 ms · CPU media 197.5 % (sin el arranque) · memoria máx 17.5 MiB · hilos máx 6 · wrk 3489669 respuestas (0 no-2xx) · el middleware contó 3489912 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **102815 pet/s** · p50 0.54 ms · p99 1.77 ms · CPU media 194.6 % (sin el arranque) · memoria máx 13.3 MiB · hilos máx 6 · wrk 1545466 respuestas (0 no-2xx) · el middleware contó 1545518 (✅) · errores de socket: connect 0, read 0, write 0, timeout 43
- post-c64 (POST /usuarios, c=64): **172121 pet/s** · p50 0.32 ms · p99 1.23 ms · CPU media 195.5 % (sin el arranque) · memoria máx 11.3 MiB · hilos máx 6 · wrk 2598977 respuestas (0 no-2xx) · el middleware contó 2599028 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **19435 pet/s** · p50 0.70 ms · p99 8.39 ms · CPU media 55.3 % (sin el arranque) · memoria máx 15.5 MiB · hilos máx 6 · wrk 293177 respuestas (0 no-2xx) · el middleware contó 293186 (✅)

## 3 · La tabla (pet/s · p99 ms · memoria máx MiB)

| carga | nethttp | gin | echo | fiber | chi |
|---|---:|---:|---:|---:|---:|
| uno-c16 | 221625 · 0.28 · 10.1 | 219290 · 0.28 · 10.7 | 225013 · 0.25 · 10.7 | 315630 · 0.10 · 11.1 | 226300 · 0.27 · 10.2 |
| uno-c64 | 240643 · 0.89 · 10.6 | 236465 · 0.94 · 10.4 | 236906 · 0.87 · 10.7 | 405288 · 0.43 · 9.9 | 234900 · 0.97 · 10.8 |
| uno-c256 | 233153 · 2.59 · 16.8 | 231665 · 2.62 · 17.5 | 227701 · 2.62 · 17.1 | 389815 · 1.32 · 20.5 | 229069 · 2.55 · 17.1 |
| lista50-c64 | 123673 · 1.52 · 12.6 | 102815 · 1.77 · 13.3 | 120795 · 1.60 · 13.0 | 141289 · 1.30 · 17.1 | 123981 · 1.49 · 12.7 |
| post-c64 | 184300 · 1.11 · 11.4 | 172121 · 1.23 · 11.3 | 185490 · 1.08 · 11.6 | 301837 · 0.63 · 11.5 | 182010 · 1.10 · 11.0 |
| uno-c64-close | 20040 · 8.32 · 16.2 | 19435 · 8.39 · 15.5 | 19069 · 7.89 · 15.9 | 26599 · 8.10 · 17.3 | 19006 · 8.08 · 15.4 |

> Terminó 2026-11-29 19:05. CPU de Windows al final: 11 %.
