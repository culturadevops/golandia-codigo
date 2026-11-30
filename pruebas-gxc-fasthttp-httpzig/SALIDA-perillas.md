# http.zig: workers × hilos del pool (GET /usuarios/42, c=256, 10 s, 2 CPU)

> 2026-11-29 19:32, con el candado. De fábrica: 1 worker y 32 hilos. Una corrida por combinación (es para elegir la variante «ajustada» del banco, no para el vídeo).

- 1 worker(s) · 32 hilos · (c=256): **91511 pet/s** · p50 1.41 ms · p99 59.80 ms · CPU media 200.1 % (sin el arranque) · memoria máx 10.6 MiB · hilos máx 34 · wrk 922918 respuestas (0 no-2xx) · el servidor contó 923162 (✅)
- 1 worker(s) · 2 hilos · (c=256): **387984 pet/s** · p50 0.41 ms · p99 23.38 ms · CPU media 199.3 % (sin el arranque) · memoria máx 7.2 MiB · hilos máx 4 · wrk 3917472 respuestas (0 no-2xx) · el servidor contó 3917697 (✅)
- 1 worker(s) · 4 hilos · (c=256): **400836 pet/s** · p50 0.27 ms · p99 56.26 ms · CPU media 199.7 % (sin el arranque) · memoria máx 7.2 MiB · hilos máx 6 · wrk 4029633 respuestas (0 no-2xx) · el servidor contó 4029854 (✅)
- 2 worker(s) · 2 hilos · (c=256): **380901 pet/s** · p50 0.27 ms · p99 60.21 ms · CPU media 199.8 % (sin el arranque) · memoria máx 8.0 MiB · hilos máx 7 · wrk 3838354 respuestas (0 no-2xx) · el servidor contó 3838531 (✅)
- 2 worker(s) · 4 hilos · (c=256): **295713 pet/s** · p50 0.23 ms · p99 73.41 ms · CPU media 199.7 % (sin el arranque) · memoria máx 9.1 MiB · hilos máx 11 · wrk 2981387 respuestas (0 no-2xx) · el servidor contó 2981583 (✅)
- 2 worker(s) · 32 hilos · (c=256): **108420 pet/s** · p50 1.01 ms · p99 75.80 ms · CPU media 199.8 % (sin el arranque) · memoria máx 12.0 MiB · hilos máx 67 · wrk 1090858 respuestas (0 no-2xx) · el servidor contó 1091091 (✅)
