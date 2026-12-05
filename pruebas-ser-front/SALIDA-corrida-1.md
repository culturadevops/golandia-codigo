# Alpine.js, htmx 4 o Datastar con Go · corrida 1

> 2026-12-03 16:43, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_front.py 1`. Servidor Go: 1 CPU y 256 MiB. Navegador: Chromium sin ventana en Windows. Ajenos: ninguno; CPU de Windows: 2 %.

## 0 · Versiones y tamaños

- servidor: go 1.26.11 · require github.com/starfederation/datastar-go v1.2.2

| página | librería | bytes | con gzip (nivel 9) | líneas de la página HTML | líneas de Go de sus handlers |
|---|---|---:|---:|---:|---:|
| alpine | `alpine-3.17.6.min.js` | 55969 | 19924 | 31 | 17 |
| htmx | `htmx-4.0.2.min.js` | 37477 | 13438 | 19 | 8 |
| datastar | `datastar-1.0.5.js` | 35673 | 14119 | 18 | 22 |

Orden de esta corrida: htmx → datastar → alpine

## 1 · En el navegador (Chromium 151.0.7922.34, sin ventana)

| página | peticiones al cargar | bytes transferidos | bytes de JS | DOMContentLoaded ms | load ms | ms por letra (mediana) | ms por letra (p90) | bytes por letra | ms por tarea (mediana) | bytes por tarea |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| alpine | 2 | 57710 | 56162 | 13.6 | 13.6 | 1.80 | 4.10 | 840 | 1.20 | 384 |
<!-- alpine: peticiones durante las 7 letras (mediana de vueltas): 7 -->
| htmx | 2 | 38510 | 37670 | 12.6 | 12.6 | 1.70 | 5.10 | 893 | 1.50 | 485 |
<!-- htmx: peticiones durante las 7 letras (mediana de vueltas): 7 -->
| datastar | 2 | 36660 | 35866 | 10.7 | 10.8 | 1.60 | 6.90 | 1003 | 1.40 | 660 |
<!-- datastar: peticiones durante las 7 letras (mediana de vueltas): 7 -->

- texto final de #resultados y #tareas (última vuelta):
  - alpine: `5 paquetes http-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``
  - htmx: `5 paqueteshttp-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``
  - datastar: `5 paqueteshttp-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``

✅ Las tres páginas muestran el mismo texto en resultados y tareas (comparado sin espacios en blanco).

## 2 · En el servidor (20.000 búsquedas «http», 16 a la vez, cliente Go en otro contenedor)

| vuelta | página | peticiones/s | p50 µs | p99 µs | bytes por respuesta | Content-Type | CPU-s servidor | µs de CPU por petición | errores |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|
| 1 | htmx | 73120 | 116 | 647 | 957 | text/html; charset=utf-8 | 0.34 | 17.0 | 0 |
| 1 | datastar | 46816 | 169 | 893 | 1006 | text/event-stream | 0.40 | 20.0 | 0 |
| 1 | alpine | 74833 | 108 | 616 | 912 | application/json | 0.31 | 15.5 | 0 |
| 2 | htmx | 60918 | 120 | 821 | 957 | text/html; charset=utf-8 | 0.35 | 17.4 | 0 |
| 2 | datastar | 49394 | 169 | 829 | 1006 | text/event-stream | 0.40 | 20.1 | 0 |
| 2 | alpine | 75364 | 112 | 607 | 912 | application/json | 0.32 | 15.9 | 0 |
| 3 | htmx | 67647 | 118 | 698 | 957 | text/html; charset=utf-8 | 0.34 | 16.9 | 0 |
| 3 | datastar | 45295 | 169 | 948 | 1006 | text/event-stream | 0.31 | 15.5 | 0 |
| 3 | alpine | 74349 | 112 | 726 | 912 | application/json | 0.32 | 15.9 | 0 |

- memoria máxima del proceso servidor (VmHWM, las tres páginas juntas): 12.5 MiB

## Resumen (servidor: mediana de 3)

| página | peticiones/s | bytes por respuesta | µs de CPU por petición |
|---|---:|---:|---:|
| alpine | 74833 | 912 | 15.9 |
| htmx | 67647 | 957 | 17.0 |
| datastar | 46816 | 1006 | 20.0 |

> Terminó 2026-12-03 16:44. Producir vivo al terminar: ninguno. CPU de Windows: 2 %.
