# ¿Gin, Echo, Fiber o Chi? (+ net/http) · el mismo API, medido · corrida 1 (HUMO)

> Corrida del 2026-11-28 11:47, con el candado `_logs/banco.lock` tomado y sin `fab producir` vivo. Regenerable con `python investigacion/pruebas_gxc_frameworks.py 1`. Orden: gin → echo → fiber → chi → nethttp. Cada carga: wrk -t6 -d4s (6 CPU); servidor 2 CPU, 1 GiB; contenedor nuevo por servidor y 5 s de calentamiento.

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
- ajenos vivos: ['gl-gst-banco', 'gl-gst-pg'] · CPU de Windows: 16 %

## 1 · ¿Responden lo mismo? (9 peticiones; se compara código y JSON, ignorando el id del POST y el contador)

- gin: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.4 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json; charset=utf-8 | X-Banco: gin | Date: Sat, 28 Nov 2026 16:47:57 GMT | Content-Length: 73
- echo: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.4 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: echo | Date: Sat, 28 Nov 2026 16:47:58 GMT | Content-Length: 74
- fiber: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.4 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Date: Sat, 28 Nov 2026 16:47:59 GMT | Content-Type: application/json; charset=utf-8 | Content-Length: 73 | X-Banco: fiber
- chi: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.4 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: chi | Date: Sat, 28 Nov 2026 16:48:01 GMT | Content-Length: 74
- nethttp: códigos [200, 200, 404, 400, 200, 201, 400, 400, 200] · X-Banco en todas: sí · POST → `{"id":1001,"nombre":"Ana Pérez","email":"ana@ejemplo.com","edad":30}` · contador → `{"peticiones":10}` · ✅ igual (respondió a los 0.3 s)
  - bytes del cuerpo de GET /usuarios/42: 73 · cabeceras: Content-Type: application/json | X-Banco: nethttp | Date: Sat, 28 Nov 2026 16:48:02 GMT | Content-Length: 74

- la referencia (códigos y JSON): [(200, '{"ok": true}'), (200, '{"edad": 59, "email": "usuario42@ejemplo.com", "id": 42, "nombre": "Us'), (404, '{"error": "Not Found"}'), (400, '{"error": "Bad Request"}'), (200, '[{"edad": 18, "email": "usuario1@ejemplo.com", "id": 1, "nombre": "Usu'), (201, '{"edad": 30, "email": "ana@ejemplo.com", "id": "(nuevo)", "nombre": "A'), (400, '{"campos": ["Nombre", "Email", "Edad"], "error": "datos inválidos"}'), (400, '{"error": "json inválido"}'), (200, '"(contador)"')]

## 2 · Las cargas

### gin · memoria en reposo 3.1 MiB

- uno-c16 (GET /usuarios/42, c=16): **204722 pet/s** · p50 0.05 ms · p99 0.31 ms · CPU media 175.6 % · memoria máx 10.5 MiB · hilos máx 5 · wrk 839368 respuestas (0 no-2xx) · el middleware contó 839375 (✅)
- uno-c64 (GET /usuarios/42, c=64): **209808 pet/s** · p50 0.25 ms · p99 1.27 ms · CPU media 132.4 % · memoria máx 10.8 MiB · hilos máx 5 · wrk 860156 respuestas (0 no-2xx) · el middleware contó 860210 (✅)
- uno-c256 (GET /usuarios/42, c=256): **210775 pet/s** · p50 1.15 ms · p99 3.44 ms · CPU media 174.0 % · memoria máx 17.1 MiB · hilos máx 5 · wrk 855523 respuestas (0 no-2xx) · el middleware contó 855756 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **101993 pet/s** · p50 0.54 ms · p99 1.92 ms · CPU media 184.7 % · memoria máx 13.4 MiB · hilos máx 5 · wrk 418188 respuestas (0 no-2xx) · el middleware contó 418238 (✅)
- post-c64 (POST /usuarios, c=64): **166253 pet/s** · p50 0.32 ms · p99 1.34 ms · CPU media 186.6 % · memoria máx 11.5 MiB · hilos máx 5 · wrk 681646 respuestas (0 no-2xx) · el middleware contó 681701 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **53804 pet/s** · p50 0.62 ms · p99 6.90 ms · CPU media 118.3 % · memoria máx 16.1 MiB · hilos máx 5 · wrk 219209 respuestas (0 no-2xx) · el middleware contó 219218 (✅)

### echo · memoria en reposo 3.0 MiB

- uno-c16 (GET /usuarios/42, c=16): **190735 pet/s** · p50 0.05 ms · p99 0.33 ms · CPU media 175.8 % · memoria máx 12.0 MiB · hilos máx 8 · wrk 782016 respuestas (0 no-2xx) · el middleware contó 782020 (✅)
- uno-c64 (GET /usuarios/42, c=64): **234400 pet/s** · p50 0.23 ms · p99 0.93 ms · CPU media 187.4 % · memoria máx 10.5 MiB · hilos máx 8 · wrk 960890 respuestas (0 no-2xx) · el middleware contó 960940 (✅)
- uno-c256 (GET /usuarios/42, c=256): **218554 pet/s** · p50 1.11 ms · p99 3.30 ms · CPU media 186.4 % · memoria máx 16.6 MiB · hilos máx 8 · wrk 892112 respuestas (0 no-2xx) · el middleware contó 892350 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **120983 pet/s** · p50 0.46 ms · p99 1.59 ms · CPU media 188.1 % · memoria máx 12.8 MiB · hilos máx 8 · wrk 496010 respuestas (0 no-2xx) · el middleware contó 496064 (✅)
- post-c64 (POST /usuarios, c=64): **181222 pet/s** · p50 0.30 ms · p99 1.17 ms · CPU media 186.5 % · memoria máx 10.4 MiB · hilos máx 8 · wrk 730860 respuestas (0 no-2xx) · el middleware contó 730911 (✅) · errores de socket: connect 0, read 0, write 0, timeout 59
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **52927 pet/s** · p50 0.61 ms · p99 6.99 ms · CPU media 109.5 % · memoria máx 16.1 MiB · hilos máx 8 · wrk 215695 respuestas (0 no-2xx) · el middleware contó 215708 (✅)

### fiber · memoria en reposo 3.2 MiB

- uno-c16 (GET /usuarios/42, c=16): **256701 pet/s** · p50 0.04 ms · p99 0.19 ms · CPU media 150.3 % · memoria máx 9.4 MiB · hilos máx 5 · wrk 1052369 respuestas (0 no-2xx) · el middleware contó 1052373 (✅)
- uno-c64 (GET /usuarios/42, c=64): **373889 pet/s** · p50 0.14 ms · p99 0.56 ms · CPU media 134.8 % · memoria máx 10.4 MiB · hilos máx 5 · wrk 1532989 respuestas (0 no-2xx) · el middleware contó 1533042 (✅)
- uno-c256 (GET /usuarios/42, c=256): **377974 pet/s** · p50 0.64 ms · p99 1.77 ms · CPU media 175.3 % · memoria máx 20.5 MiB · hilos máx 5 · wrk 1540440 respuestas (0 no-2xx) · el middleware contó 1540685 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **133778 pet/s** · p50 0.41 ms · p99 1.47 ms · CPU media 186.4 % · memoria máx 16.8 MiB · hilos máx 5 · wrk 548470 respuestas (0 no-2xx) · el middleware contó 548523 (✅)
- post-c64 (POST /usuarios, c=64): **280937 pet/s** · p50 0.19 ms · p99 0.93 ms · CPU media 179.5 % · memoria máx 12.9 MiB · hilos máx 5 · wrk 1151796 respuestas (0 no-2xx) · el middleware contó 1151846 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **107142 pet/s** · p50 0.35 ms · p99 4.92 ms · CPU media 172.1 % · memoria máx 18.2 MiB · hilos máx 5 · wrk 431980 respuestas (0 no-2xx) · el middleware contó 431988 (✅)

### chi · memoria en reposo 2.7 MiB

- uno-c16 (GET /usuarios/42, c=16): **213715 pet/s** · p50 0.05 ms · p99 0.31 ms · CPU media 185.2 % · memoria máx 10.0 MiB · hilos máx 5 · wrk 876111 respuestas (0 no-2xx) · el middleware contó 876115 (✅)
- uno-c64 (GET /usuarios/42, c=64): **232216 pet/s** · p50 0.23 ms · p99 0.91 ms · CPU media 186.7 % · memoria máx 10.5 MiB · hilos máx 5 · wrk 951978 respuestas (0 no-2xx) · el middleware contó 952031 (✅)
- uno-c256 (GET /usuarios/42, c=256): **208849 pet/s** · p50 1.16 ms · p99 3.78 ms · CPU media 184.4 % · memoria máx 16.6 MiB · hilos máx 5 · wrk 853498 respuestas (0 no-2xx) · el middleware contó 853745 (✅)
- lista50-c64 (GET /usuarios?limite=50, c=64): **115736 pet/s** · p50 0.47 ms · p99 1.70 ms · CPU media 177.9 % · memoria máx 12.2 MiB · hilos máx 5 · wrk 474406 respuestas (0 no-2xx) · el middleware contó 474459 (✅) · errores de socket: connect 0, read 0, write 0, timeout 28
- post-c64 (POST /usuarios, c=64): **150793 pet/s** · p50 0.35 ms · p99 1.88 ms · CPU media 176.1 % · memoria máx 12.0 MiB · hilos máx 5 · wrk 618217 respuestas (0 no-2xx) · el middleware contó 618271 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **54923 pet/s** · p50 0.65 ms · p99 6.76 ms · CPU media 99.9 % · memoria máx 15.6 MiB · hilos máx 5 · wrk 223471 respuestas (0 no-2xx) · el middleware contó 223495 (✅)

### nethttp · memoria en reposo 2.0 MiB

- uno-c16 (GET /usuarios/42, c=16): **164169 pet/s** · p50 0.06 ms · p99 0.80 ms · CPU media 171.7 % · memoria máx 11.7 MiB · hilos máx 6 · wrk 673051 respuestas (0 no-2xx) · el middleware contó 673057 (✅)
- uno-c64 (GET /usuarios/42, c=64): **231618 pet/s** · p50 0.23 ms · p99 1.03 ms · CPU media 186.4 % · memoria máx 10.4 MiB · hilos máx 6 · wrk 949624 respuestas (0 no-2xx) · el middleware contó 949675 (✅)
- uno-c256 (GET /usuarios/42, c=256): **224035 pet/s** · p50 1.07 ms · p99 3.05 ms · CPU media 183.0 % · memoria máx 16.4 MiB · hilos máx 6 · wrk 914967 respuestas (0 no-2xx) · el middleware contó 915212 (✅) · errores de socket: connect 0, read 0, write 0, timeout 123
- lista50-c64 (GET /usuarios?limite=50, c=64): **120661 pet/s** · p50 0.46 ms · p99 1.62 ms · CPU media 187.0 % · memoria máx 12.7 MiB · hilos máx 6 · wrk 494719 respuestas (0 no-2xx) · el middleware contó 494771 (✅)
- post-c64 (POST /usuarios, c=64): **182741 pet/s** · p50 0.29 ms · p99 1.14 ms · CPU media 186.8 % · memoria máx 11.2 MiB · hilos máx 6 · wrk 749144 respuestas (0 no-2xx) · el middleware contó 749198 (✅)
- uno-c64-close (GET /usuarios/42, c=64, Connection: close): **67108 pet/s** · p50 0.61 ms · p99 6.24 ms · CPU media 149.7 % · memoria máx 15.9 MiB · hilos máx 6 · wrk 272306 respuestas (0 no-2xx) · el middleware contó 272324 (✅)

## 3 · La tabla (pet/s · p99 ms · memoria máx MiB)

| carga | nethttp | gin | echo | fiber | chi |
|---|---:|---:|---:|---:|---:|
| uno-c16 | 164169 · 0.80 · 11.7 | 204722 · 0.31 · 10.5 | 190735 · 0.33 · 12.0 | 256701 · 0.19 · 9.4 | 213715 · 0.31 · 10.0 |
| uno-c64 | 231618 · 1.03 · 10.4 | 209808 · 1.27 · 10.8 | 234400 · 0.93 · 10.5 | 373889 · 0.56 · 10.4 | 232216 · 0.91 · 10.5 |
| uno-c256 | 224035 · 3.05 · 16.4 | 210775 · 3.44 · 17.1 | 218554 · 3.30 · 16.6 | 377974 · 1.77 · 20.5 | 208849 · 3.78 · 16.6 |
| lista50-c64 | 120661 · 1.62 · 12.7 | 101993 · 1.92 · 13.4 | 120983 · 1.59 · 12.8 | 133778 · 1.47 · 16.8 | 115736 · 1.70 · 12.2 |
| post-c64 | 182741 · 1.14 · 11.2 | 166253 · 1.34 · 11.5 | 181222 · 1.17 · 10.4 | 280937 · 0.93 · 12.9 | 150793 · 1.88 · 12.0 |
| uno-c64-close | 67108 · 6.24 · 15.9 | 53804 · 6.90 · 16.1 | 52927 · 6.99 · 16.1 | 107142 · 4.92 · 18.2 | 54923 · 6.76 · 15.6 |

> Terminó 2026-11-28 11:52. CPU de Windows al final: 66 %.
