# Alpine.js, htmx 4 o Datastar con Go · corrida 2

> 2026-12-03 16:44, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_front.py 2`. Servidor Go: 1 CPU y 256 MiB. Navegador: Chromium sin ventana en Windows. Ajenos: ninguno; CPU de Windows: 4 %.

## 0 · Versiones y tamaños

- servidor: go 1.26.11 · require github.com/starfederation/datastar-go v1.2.2

| página | librería | bytes | con gzip (nivel 9) | líneas de la página HTML | líneas de Go de sus handlers |
|---|---|---:|---:|---:|---:|
| alpine | `alpine-3.17.6.min.js` | 55969 | 19924 | 31 | 17 |
| htmx | `htmx-4.0.2.min.js` | 37477 | 13438 | 19 | 8 |
| datastar | `datastar-1.0.5.js` | 35673 | 14119 | 18 | 22 |

Orden de esta corrida: datastar → alpine → htmx

## 1 · En el navegador (Chromium 151.0.7922.34, sin ventana)

| página | peticiones al cargar | bytes transferidos | bytes de JS | DOMContentLoaded ms | load ms | ms por letra (mediana) | ms por letra (p90) | bytes por letra | ms por tarea (mediana) | bytes por tarea |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| alpine | 2 | 57710 | 56162 | 13.5 | 13.5 | 1.80 | 6.70 | 840 | 1.20 | 384 |
<!-- alpine: peticiones durante las 7 letras (mediana de vueltas): 7 -->
| htmx | 2 | 38510 | 37670 | 12.6 | 12.6 | 1.70 | 5.80 | 893 | 1.40 | 485 |
<!-- htmx: peticiones durante las 7 letras (mediana de vueltas): 7 -->
| datastar | 2 | 36660 | 35866 | 10.8 | 10.9 | 1.50 | 5.00 | 1003 | 1.30 | 660 |
<!-- datastar: peticiones durante las 7 letras (mediana de vueltas): 7 -->

- texto final de #resultados y #tareas (última vuelta):
  - alpine: `5 paquetes http-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``
  - htmx: `5 paqueteshttp-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``
  - datastar: `5 paqueteshttp-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``

✅ Las tres páginas muestran el mismo texto en resultados y tareas (comparado sin espacios en blanco).

## 2 · En el servidor (20.000 búsquedas «http», 16 a la vez, cliente Go en otro contenedor)

| vuelta | página | peticiones/s | p50 µs | p99 µs | bytes por respuesta | Content-Type | CPU-s servidor | µs de CPU por petición | errores |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|
| 1 | datastar | 45384 | 168 | 960 | 1006 | text/event-stream | 0.35 | 17.5 | 0 |
| 1 | alpine | 76456 | 110 | 652 | 912 | application/json | 0.31 | 15.7 | 0 |
| 1 | htmx | 70574 | 117 | 677 | 957 | text/html; charset=utf-8 | 0.35 | 17.4 | 0 |
| 2 | datastar | 47038 | 167 | 887 | 1006 | text/event-stream | 0.41 | 20.3 | 0 |
| 2 | alpine | 75864 | 111 | 610 | 912 | application/json | 0.31 | 15.7 | 0 |
| 2 | htmx | 70665 | 118 | 729 | 957 | text/html; charset=utf-8 | 0.35 | 17.5 | 0 |
| 3 | datastar | 44636 | 169 | 801 | 1006 | text/event-stream | 0.36 | 17.8 | 0 |
| 3 | alpine | 78276 | 108 | 577 | 912 | application/json | 0.31 | 15.3 | 0 |
| 3 | htmx | 61474 | 119 | 714 | 957 | text/html; charset=utf-8 | 0.33 | 16.5 | 0 |

- memoria máxima del proceso servidor (VmHWM, las tres páginas juntas): 12.6 MiB

## Resumen (servidor: mediana de 3)

| página | peticiones/s | bytes por respuesta | µs de CPU por petición |
|---|---:|---:|---:|
| alpine | 76456 | 912 | 15.7 |
| htmx | 70574 | 957 | 17.4 |
| datastar | 45384 | 1006 | 17.8 |

> Terminó 2026-12-03 16:45. Producir vivo al terminar: ninguno. CPU de Windows: 0 %.
