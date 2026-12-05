> ⚠️ DESCARTADA: el banco comparaba el texto con espacios y Alpine deja saltos de línea de su plantilla (mismo contenido). Además, el conteo de peticiones de Datastar se cortaba antes del loadingFinished del stream SSE (6 de 7). Arreglado en pruebas_ser_front.py y navegador.js; no usar estos números.

# Alpine.js, htmx 4 o Datastar con Go · corrida 1

> 2026-12-03 16:42, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_front.py 1`. Servidor Go: 1 CPU y 256 MiB. Navegador: Chromium sin ventana en Windows. Ajenos: ninguno; CPU de Windows: 9 %.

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
| alpine | 2 | 57710 | 56162 | 13.7 | 13.7 | 1.70 | 5.60 | 840 | 1.20 | 384 |
<!-- alpine: peticiones durante las 7 letras (mediana de vueltas): 7 -->
| htmx | 2 | 38510 | 37670 | 12.7 | 12.7 | 1.70 | 5.60 | 893 | 1.50 | 485 |
<!-- htmx: peticiones durante las 7 letras (mediana de vueltas): 7 -->
| datastar | 2 | 36660 | 35866 | 10.5 | 10.5 | 1.70 | 6.40 | 926 | 1.30 | 639 |
<!-- datastar: peticiones durante las 7 letras (mediana de vueltas): 6 -->

- texto final de #resultados y #tareas (última vuelta):
  - alpine: `5 paquetes http-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``
  - htmx: `5 paqueteshttp-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``
  - datastar: `5 paqueteshttp-cliente-000 ★ 10http-cliente-200 ★ 3810http-cliente-400 ★ 2610http-cliente-600 ★ 1410http-cliente-800 ★ 210…` · 20 tareas, la última `tarea 20 de la vuelta 3` · campo de texto tras agregar: ``

⛔ las tres páginas NO muestran lo mismo: se para.
