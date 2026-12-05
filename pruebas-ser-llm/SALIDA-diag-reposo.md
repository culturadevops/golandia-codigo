# ¿Cuánta CPU gasta cada servidor sin hacer nada?

> 2026-12-03 15:41, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_llm_reposo.py`. cpuset 0-3 (techo 400 %), 4 hilos. Ajenos: ninguno; CPU de Windows: 1 %.

| servidor | reposo antes: CPU media % | máx % | petición corta: s | CPU media % con carga | CPU-s en la ventana | reposo después: CPU media % | hilos |
|---|---:|---:|---:|---:|---:|---:|---:|
| ollama | 0.0 | 0.0 | 2.695 | 354.8 | 10.80 | 0.0 | 41 |
| mistralrs | 0.0 | 0.0 | 3.203 | 363.3 | 23.96 | 0.0 | 18 |

> Terminó 2026-12-03 15:43. Producir vivo al terminar: ninguno.

> Lectura: en reposo los dos gastan 0 %. La serie de mistral.rs (_serie-reposo-mistralrs.json) está al ~380 % durante 6,5 s
> para una respuesta que el cliente cronometró en 3,2 s: es mi cliente, que repetía la petición sin streaming para pedir
> «usage». Ese doble trabajo entraba en la «CPU-s por petición» de las corridas 3 y 4. Arreglado con "_sin_usage" (cliente:3).
