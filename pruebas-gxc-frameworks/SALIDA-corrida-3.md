# ¿Gin, Echo, Fiber o Chi? (+ net/http) · el mismo API, medido · corrida 3

> Corrida del 2026-11-29 (empezó al terminar la corrida 2, 19:05; terminó 19:14), con el candado `_logs/banco.lock` tomado y sin `fab producir` vivo. Regenerable con `python investigacion/pruebas_gxc_frameworks.py 3`. Orden: fiber → chi → nethttp → gin → echo. Cada carga: wrk -t6 -d15s (6 CPU); servidor 2 CPU, 1 GiB; contenedor nuevo por servidor y 5 s de calentamiento.

> ⚠️ RECONSTRUIDA del log (`investigacion/log-gxc-frameworks-3.txt`): al soltar el candado a las 19:14, un proceso huérfano de una cadena anterior (también «corrida 3») lo tomó, sobrescribió este archivo con su cabecera y se cayó en `docker network create` sin medir nada. Lo de abajo es la salida de la corrida buena tal cual la imprimió; se perdieron solo la cabecera y la primera línea de la sección 0 (la versión de Go, la misma que en la corrida 2: go1.27.4). Los números coinciden con `_crudo-corrida-3.json`, escrito por la corrida buena.

## 0 · Versiones, binario, dependencias y líneas de código

| servidor | módulos (go version -m) | binario | binario -s -w | imagen | dependencias | líneas de main.go |
|---|---|---:|---:|---:|---:|---:|
| nethttp | github.com/go-playground/validator/v10 v10.30.6 | 13.34 MiB | 9.18 MiB | 7.27 MiB | 8 | 51 |
| gin | github.com/gin-gonic/gin v1.12.0, github.com/go-playground/validator/v10 v10.30.6 | 29.68 MiB | 20.25 MiB | 15.43 MiB | 19 | 45 |
| echo | github.com/go-playground/validator/v10 v10.30.6, github.com/labstack/echo/v5 v5.4.7 | 14.19 MiB | 9.76 MiB | 7.75 MiB | 9 | 43 |
| fiber | github.com/go-playground/validator/v10 v10.30.6, github.com/gofiber/fiber/v3 v3.7.0, github.com/valyala/fasthttp v1.78.0 | 22.45 MiB | 15.40 MiB | 12.28 MiB | 21 | 41 |
| chi | github.com/go-chi/chi/v5 v5.5.0, github.com/go-playground/validator/v10 v10.30.6 | 13.44 MiB | 9.25 MiB | 7.33 MiB | 9 | 53 |

- lo común (comun/comun.go, igual para todos): 65 líneas
- ajenos vivos: [] · CPU de Windows: 5 %

## 1 · ¿Responden lo mismo? (9 peticiones; se compara código y JSON, ignorando el id del POST y el contador)

- fiber: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Date: Mon, 30 Nov 2026 00:05:38 GMT | Content-Type: application/json; charset=utf-8 | Content-Length: 73 | X-Banco: fiber
- chi: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: chi | Date: Mon, 30 Nov 2026 00:05:39 GMT | Content-Length: 74
- nethttp: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: nethttp | Date: Mon, 30 Nov 2026 00:05:40 GMT | Content-Length: 74
- gin: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json; charset=utf-8 | X-Banco: gin | Date: Mon, 30 Nov 2026 00:05:41 GMT | Content-Length: 73
- echo: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: echo | Date: Mon, 30 Nov 2026 00:05:42 GMT | Content-Length: 74

- la referencia (códigos y JSON): [(200, '{"ok": true}'), (200, '{"edad": 59, "email": "usuario42@ejemplo.com", "id": 42, "nombre": "Us'), (404, '{"error": "Not Found"}'), (400, '{"error": "Bad Request"}'), (200, '[{"edad": 18, "email": "usuario1@ejemplo.com", "id": 1, "nombre": "Usu'), (201, '{"edad": 30, "email": "ana@ejemplo.com", "id": "(nuevo)", "nombre": "A'), (400, '{"campos": ["Nombre", "Email", "Edad"], "error": "datos inválidos"}'), (400, '{"error": "json inválido"}'), (200, '"(contador)"')]

## 2 · Las cargas

### fiber · memoria en reposo 3.5 MiB

- uno-c16 (GET /usuarios/42, c=16): **286387 pet/s** · p50 0.03 ms · p99 0.12 ms · CPU media 187.7 % (sin el arranque) · memoria máx 10.5 MiB · hilos máx 6 · wrk 4324396 respuestas (0 no-2xx) · el middleware contó 4324399 (✅)
- uno-c64 (GET /usuarios/42, c=64): **390707 pet/s** · p50 0.14 ms · p99 0.52 ms · CPU media 198.8 % (sin el arranque) · memoria máx 10.8 MiB · hilos máx 6 · wrk 5875193 respuestas (0 no-2xx) · el middleware contó 5875243 (✅) · errores de socket: connect 0, read 0, write 0, timeout 55
- uno-c256 (GET /usuarios/42, c=256): **377704 pet/s** · p50 0.66 ms · p99 1.52 ms · CPU media 199.1 % (sin el arranque) · memoria máx 21.3 MiB · hilos máx 6 · wrk 5700411 respuestas (0 no-2xx) · el middleware contó 5700628 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **136724 pet/s** · p50 0.41 ms · p99 1.40 ms · CPU media 196.1 % (sin el arranque) · memoria máx 16.9 MiB · hilos máx 6 · wrk 2055232 respuestas (0 no-2xx) · el middleware contó 2055285 (✅) · errores de socket: connect 0, read 0, write 0, timeout 59
- post-c64 (POST /usuarios, c=64): **291231 pet/s** · p50 0.19 ms · p99 0.74 ms · CPU media 198.5 % (sin el arranque) · memoria máx 12.0 MiB · hilos máx 6 · wrk 4397579 respuestas (0 no-2xx) · el middleware contó 4397633 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **28007 pet/s** · p50 0.40 ms · p99 8.39 ms · CPU media 53.6 % (sin el arranque) · memoria máx 18.5 MiB · hilos máx 6 · wrk 422509 respuestas (0 no-2xx) · el middleware contó 422509 (✅) · errores de socket: connect 0, read 0, write 0, timeout 41

### chi · memoria en reposo 2.4 MiB

- uno-c16 (GET /usuarios/42, c=16): **217258 pet/s** · p50 0.05 ms · p99 0.29 ms · CPU media 194.6 % (sin el arranque) · memoria máx 10.8 MiB · hilos máx 6 · wrk 3258879 respuestas (0 no-2xx) · el middleware contó 3258884 (✅) · errores de socket: connect 0, read 0, write 0, timeout 11
- uno-c64 (GET /usuarios/42, c=64): **230828 pet/s** · p50 0.23 ms · p99 0.91 ms · CPU media 195.7 % (sin el arranque) · memoria máx 10.6 MiB · hilos máx 6 · wrk 3485511 respuestas (0 no-2xx) · el middleware contó 3485563 (✅)
- uno-c256 (GET /usuarios/42, c=256): **222905 pet/s** · p50 1.12 ms · p99 2.65 ms · CPU media 196.7 % (sin el arranque) · memoria máx 16.9 MiB · hilos máx 6 · wrk 3359641 respuestas (0 no-2xx) · el middleware contó 3359883 (✅) · errores de socket: connect 0, read 0, write 0, timeout 49
- lista50-c64 (GET /usuarios?limite=50, c=64): **121720 pet/s** · p50 0.46 ms · p99 1.54 ms · CPU media 197.3 % (sin el arranque) · memoria máx 12.5 MiB · hilos máx 6 · wrk 1837954 respuestas (0 no-2xx) · el middleware contó 1838005 (✅)
- post-c64 (POST /usuarios, c=64): **178142 pet/s** · p50 0.31 ms · p99 1.16 ms · CPU media 195.7 % (sin el arranque) · memoria máx 10.4 MiB · hilos máx 6 · wrk 2689884 respuestas (0 no-2xx) · el middleware contó 2689927 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **20106 pet/s** · p50 0.69 ms · p99 8.35 ms · CPU media 57.2 % (sin el arranque) · memoria máx 16.8 MiB · hilos máx 6 · wrk 303039 respuestas (0 no-2xx) · el middleware contó 303056 (✅)

### nethttp · memoria en reposo 3.2 MiB

- uno-c16 (GET /usuarios/42, c=16): **225966 pet/s** · p50 0.04 ms · p99 0.27 ms · CPU media 195.2 % (sin el arranque) · memoria máx 11.0 MiB · hilos máx 6 · wrk 3412006 respuestas (0 no-2xx) · el middleware contó 3412009 (✅)
- uno-c64 (GET /usuarios/42, c=64): **243148 pet/s** · p50 0.22 ms · p99 0.88 ms · CPU media 196.3 % (sin el arranque) · memoria máx 10.2 MiB · hilos máx 6 · wrk 3671472 respuestas (0 no-2xx) · el middleware contó 3671524 (✅)
- uno-c256 (GET /usuarios/42, c=256): **234231 pet/s** · p50 1.06 ms · p99 2.62 ms · CPU media 197.2 % (sin el arranque) · memoria máx 16.2 MiB · hilos máx 6 · wrk 3533168 respuestas (0 no-2xx) · el middleware contó 3533402 (✅) · errores de socket: connect 0, read 0, write 0, timeout 212
- lista50-c64 (GET /usuarios?limite=50, c=64): **123551 pet/s** · p50 0.45 ms · p99 1.52 ms · CPU media 197.4 % (sin el arranque) · memoria máx 12.8 MiB · hilos máx 6 · wrk 1865609 respuestas (0 no-2xx) · el middleware contó 1865663 (✅)
- post-c64 (POST /usuarios, c=64): **184490 pet/s** · p50 0.30 ms · p99 1.12 ms · CPU media 195.7 % (sin el arranque) · memoria máx 10.5 MiB · hilos máx 6 · wrk 2773352 respuestas (0 no-2xx) · el middleware contó 2773402 (✅) · errores de socket: connect 0, read 0, write 0, timeout 60
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **19995 pet/s** · p50 0.69 ms · p99 8.39 ms · CPU media 56.5 % (sin el arranque) · memoria máx 15.6 MiB · hilos máx 6 · wrk 301794 respuestas (0 no-2xx) · el middleware contó 301798 (✅)

### gin · memoria en reposo 3.2 MiB

- uno-c16 (GET /usuarios/42, c=16): **220135 pet/s** · p50 0.04 ms · p99 0.28 ms · CPU media 194.9 % (sin el arranque) · memoria máx 10.0 MiB · hilos máx 5 · wrk 3324026 respuestas (0 no-2xx) · el middleware contó 3324029 (✅)
- uno-c64 (GET /usuarios/42, c=64): **234891 pet/s** · p50 0.23 ms · p99 0.95 ms · CPU media 196.0 % (sin el arranque) · memoria máx 10.9 MiB · hilos máx 5 · wrk 3546579 respuestas (0 no-2xx) · el middleware contó 3546632 (✅) · errores de socket: connect 0, read 0, write 0, timeout 59
- uno-c256 (GET /usuarios/42, c=256): **230289 pet/s** · p50 1.08 ms · p99 2.67 ms · CPU media 197.2 % (sin el arranque) · memoria máx 17.1 MiB · hilos máx 5 · wrk 3473561 respuestas (0 no-2xx) · el middleware contó 3473806 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **103442 pet/s** · p50 0.54 ms · p99 1.77 ms · CPU media 194.3 % (sin el arranque) · memoria máx 13.3 MiB · hilos máx 5 · wrk 1555432 respuestas (0 no-2xx) · el middleware contó 1555486 (✅) · errores de socket: connect 0, read 0, write 0, timeout 58
- post-c64 (POST /usuarios, c=64): **171856 pet/s** · p50 0.32 ms · p99 1.24 ms · CPU media 195.4 % (sin el arranque) · memoria máx 10.8 MiB · hilos máx 5 · wrk 2595040 respuestas (0 no-2xx) · el middleware contó 2595092 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **19520 pet/s** · p50 0.69 ms · p99 8.43 ms · CPU media 55.8 % (sin el arranque) · memoria máx 15.5 MiB · hilos máx 5 · wrk 294607 respuestas (0 no-2xx) · el middleware contó 294607 (✅)

### echo · memoria en reposo 2.8 MiB

- uno-c16 (GET /usuarios/42, c=16): **218504 pet/s** · p50 0.05 ms · p99 0.28 ms · CPU media 195.7 % (sin el arranque) · memoria máx 10.2 MiB · hilos máx 8 · wrk 3277556 respuestas (0 no-2xx) · el middleware contó 3277557 (✅) · errores de socket: connect 0, read 0, write 0, timeout 12
- uno-c64 (GET /usuarios/42, c=64): **229525 pet/s** · p50 0.24 ms · p99 0.93 ms · CPU media 196.5 % (sin el arranque) · memoria máx 11.2 MiB · hilos máx 9 · wrk 3465766 respuestas (0 no-2xx) · el middleware contó 3465817 (✅)
- uno-c256 (GET /usuarios/42, c=256): **223554 pet/s** · p50 1.11 ms · p99 2.67 ms · CPU media 197.4 % (sin el arranque) · memoria máx 17.7 MiB · hilos máx 9 · wrk 3369698 respuestas (0 no-2xx) · el middleware contó 3369942 (✅) · errores de socket: connect 0, read 0, write 0, timeout 174
- lista50-c64 (GET /usuarios?limite=50, c=64): **120586 pet/s** · p50 0.47 ms · p99 1.58 ms · CPU media 197.7 % (sin el arranque) · memoria máx 13.1 MiB · hilos máx 9 · wrk 1820836 respuestas (0 no-2xx) · el middleware contó 1820890 (✅)
- post-c64 (POST /usuarios, c=64): **179455 pet/s** · p50 0.30 ms · p99 1.16 ms · CPU media 196.4 % (sin el arranque) · memoria máx 11.0 MiB · hilos máx 9 · wrk 2699358 respuestas (0 no-2xx) · el middleware contó 2699409 (✅) · errores de socket: connect 0, read 0, write 0, timeout 59
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **19289 pet/s** · p50 0.70 ms · p99 8.48 ms · CPU media 56.9 % (sin el arranque) · memoria máx 15.6 MiB · hilos máx 9 · wrk 291286 respuestas (0 no-2xx) · el middleware contó 291294 (✅)

## 3 · La tabla (pet/s · p99 ms · memoria máx MiB)

| carga | nethttp | gin | echo | fiber | chi |
|---|---:|---:|---:|---:|---:|
| uno-c16 | 225966 · 0.27 · 11.0 | 220135 · 0.28 · 10.0 | 218504 · 0.28 · 10.2 | 286387 · 0.12 · 10.5 | 217258 · 0.29 · 10.8 |
| uno-c64 | 243148 · 0.88 · 10.2 | 234891 · 0.95 · 10.9 | 229525 · 0.93 · 11.2 | 390707 · 0.52 · 10.8 | 230828 · 0.91 · 10.6 |
| uno-c256 | 234231 · 2.62 · 16.2 | 230289 · 2.67 · 17.1 | 223554 · 2.67 · 17.7 | 377704 · 1.52 · 21.3 | 222905 · 2.65 · 16.9 |
| lista50-c64 | 123551 · 1.52 · 12.8 | 103442 · 1.77 · 13.3 | 120586 · 1.58 · 13.1 | 136724 · 1.40 · 16.9 | 121720 · 1.54 · 12.5 |
| post-c64 | 184490 · 1.12 · 10.5 | 171856 · 1.24 · 10.8 | 179455 · 1.16 · 11.0 | 291231 · 0.74 · 12.0 | 178142 · 1.16 · 10.4 |
| uno-c64-close | 19995 · 8.39 · 15.6 | 19520 · 8.43 · 15.5 | 19289 · 8.48 · 15.6 | 28007 · 8.39 · 18.5 | 20106 · 8.35 · 16.8 |

> Terminó 2026-11-29 19:14. CPU de Windows al final: 4 %.
