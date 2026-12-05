# Ollama (Go) contra mistral.rs (Rust) · corrida 3

> 2026-12-03 15:33, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_llm.py 3`. Solo CPU: cada servidor con --cpuset-cpus 0-3 y 4 GiB; cliente en las CPU 4-5. Ajenos: ninguno; CPU de Windows: 6 %.

- modelo: `Llama-3.2-1B-Instruct-Q4_K_M.gguf`, 807694464 bytes, sha256 `6f85a640a97cf2bf…` (el mismo archivo para los dos)
- imagen `ollama/ollama:0.40.19`: **3434975454 bytes** (3276 MiB)
- imagen `gl-ser-llm-mistralrs:1`: **104342907 bytes** (100 MiB)
```
$ ollama --version; ls -la /usr/bin/ollama; du -sh /usr/lib/ollama; ls /usr/lib/ollama
Warning: client version is 0.40.19
-rwxr-xr-x 1 root root 44999728 Nov 27 20:53 /usr/bin/ollama
4.4G	/usr/lib/ollama
CPP_HTTPLIB_LICENSE
CUDNN_LICENSE.txt
CUTLASS_LICENSE.txt
DLPACK_LICENSE
FMT_LICENSE
GO_LICENSE
JSON_LICENSE.MIT
LLAMA_CPP_LICENSE
LLAMA_CPP_VENDORS_LICENSE
MLX_C_LICENSE
MLX_LICENSE
NVTX3_LICENSE.txt
PICOJSON_LICENSE
XGRAMMAR_LICENSE
XGRAMMAR_NOTICE
cuda_v12
cuda_v13
include
libggml-base.so
libggml-base.so.1
libggml-base.so.1.0.0
libggml-cpu-alderlake.so
libggml-cpu-cannonlake.so
libggml-cpu-cascadelake.so
libggml-cpu-cooperlake.so
libggml-cpu-haswell.so
libggml-cpu-icelake.so
libggml-cpu-ivybridge.so
libggml-cpu-piledriver.so
libggml-cpu-sandybridge.so
```
```
$ mistralrs --version; ls -la /usr/local/bin/mistralrs
mistralrs 0.9.5
-rwxr-xr-x 1 1001 1001 114626296 Oct 19 13:48 /usr/local/bin/mistralrs
```

Orden de esta corrida: ollama → mistralrs

## ollama

- ollama create: rc=0 · `success [K[?25h[?2026l` (6.6 s desde docker run)
- ollama: primera respuesta completa a los **11.3 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1476.9 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 36.0 | 2.672 | 16 | 128 | 48.18 | 10.84 | 1523.0 |
| corto | 2 | 131.0 | 2.754 | 16 | 128 | 48.42 | 10.76 | 1527.2 |
| corto | 3 | 329.6 | 2.943 | 16 | 128 | 48.6 | 10.48 | 1527.4 |
| corto | 4 | 185.4 | 2.798 | 16 | 128 | 48.61 | 10.74 | 1527.6 |
| corto | 5 | 122.4 | 2.726 | 16 | 128 | 48.78 | 10.85 | 1527.8 |
| largo | 1 | 3378.2 | 6.334 | 999 | 128 | 42.96 | 24.96 | 1655.3 |
| largo | 2 | 3369.3 | 6.3 | 999 | 128 | 43.34 | 24.92 | 1691.0 |
| largo | 3 | 3373.9 | 6.285 | 999 | 128 | 43.62 | 24.91 | 1726.4 |
| largo | 4 | 3386.6 | 6.341 | 999 | 128 | 42.99 | 24.99 | 1761.7 |
| largo | 5 | 3501.0 | 6.459 | 999 | 128 | 42.93 | 24.64 | 1797.4 |

- texto generado (corto, vuelta 1):

```
Una tabla hash es un algoritmo de búsqueda eficiente que utiliza un conjunto de datos para almacenar y recuperar datos. Funciona de la siguiente manera:

1.  **Almacenamiento**: Se almacena el conjunto de datos en una tabla hash, que es un conjunto de datos que se puede acceder rápidamente.
2.  **Búsqueda**: Se utiliza un algoritmo de búsqueda para encontrar el elemento deseado en el conjunto de datos.
3.  **Retorno**: Si se encuentra el elemento deseado, se devuelve el elemento correspondiente.

Aquí te explico paso a paso cómo funciona
```
- textos distintos entre las 5 vueltas (corto): 1

- texto generado (largo, vuelta 1):

```
- Versión 1.1.0: mejoró el manejo de conexiones lentas, corrigió un error al leer cabeceras muy largas, y se añadió la opción de limitar peticiones por cliente a 10 por segundo.
- Versión 1.2.0: mejoró el manejo de conexiones lentas, corrigió un error al leer cabeceras muy largas, y se añadió la opción de limitar peticiones por cliente a 20 por segundo.
- Versión 1.3.0: mejoró el manejo de
```
- textos distintos entre las 5 vueltas (largo): 1

- **4 peticiones a la vez** (corto, de fábrica): bien 4/4 · vacías 0 · 512 tokens en 4.604 s = **111.2 tok/s** en total · primer token: [360.1, 360.2, 366.8, 367.5] ms · memoria máx. 1833.2 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
- anon al final: 1791.6 MiB

## mistralrs

- mistralrs: primera respuesta completa a los **15.4 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1910.3 MiB** · caché de archivos 772.9 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 143.1 | 3.286 | 16 | 128 | 40.41 | 23.63 | 1998.6 |
| corto | 2 | 95.5 | 3.283 | 16 | 128 | 39.84 | 23.75 | 2002.6 |
| corto | 3 | 102.5 | 3.201 | 16 | 128 | 40.99 | 23.92 | 2006.5 |
| corto | 4 | 99.6 | 3.251 | 16 | 128 | 40.3 | 23.86 | 2008.8 |
| corto | 5 | 96.8 | 3.15 | 16 | 128 | 41.59 | 23.84 | 2008.0 |
| largo | 1 | 4124.7 | 7.513 | 999 | 128 | 37.48 | 52.61 | 2332.2 |
| largo | 2 | 3611.2 | 6.981 | 999 | 128 | 37.68 | 50.56 | 2346.1 |
| largo | 3 | 3918.9 | 7.175 | 999 | 128 | 39.01 | 51.48 | 2456.1 |
| largo | 4 | 3848.2 | 7.143 | 999 | 128 | 38.55 | 51.28 | 2520.0 |
| largo | 5 | 3624.1 | 6.986 | 999 | 128 | 37.78 | 51.31 | 2521.5 |

- texto generado (corto, vuelta 1):

```
Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápidamente a los datos almacenados en una tabla. A continuación, te explicaré paso a paso cómo funciona una tabla hash y te daré un ejemplo.

**Paso 1: Definir la tabla hash**

Una tabla hash se define como una tabla que utiliza un algoritmo de hash para acceder a los datos. El hash es un función que toma un valor de entrada y devuelve un valor de salida. En nuestro ejemplo, vamos a utilizar el algoritmo de hash de la función `hash`
```
- textos distintos entre las 5 vueltas (corto): 1

- texto generado (largo, vuelta 1):

```
Versión 1.1.0 se actualizó para mejorar el manejo de conexiones lentas, corregir un error al leer cabeceras muy largas y limitar peticiones por cliente a 10 por segundo. Versión 1.2.0 se actualizó para mejorar el manejo de conexiones lentas, corregir un error al leer cabeceras muy largas y limitar peticiones por cliente a 20 por segundo. Versión 1.3.0 se actualizó para mejorar el manejo de conexiones lentas, corregir un error
```
- textos distintos entre las 5 vueltas (largo): 2

- **4 peticiones a la vez** (corto, de fábrica): bien 1/4 · vacías 0 · 128 tokens en 6.55 s = **19.54 tok/s** en total · primer token: [277.3] ms · memoria máx. 2341.5 MiB · errores: HTTP 500: {"error":{"message":"The model failed to process the request.","type":"server_error","param":null,"code":"model_error"}}
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
- anon al final: 1922.7 MiB
- mistralrs: primera respuesta completa a los **9.8 s** de `docker run` (incluye cargar el modelo)

- **4 peticiones a la vez** (corto, con --max-seqs 1 (de una en una)): bien 4/4 · vacías 0 · 512 tokens en 24.246 s = **21.12 tok/s** en total · primer token: [98.2, 3291.1, 6311.2, 9464.0] ms · memoria máx. 2062.1 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`

## Resumen (mediana de 5)

- tokens de prompt (corto): ollama {16} · mistral.rs {16}
- texto (corto): se separa en el carácter 43 de 543 / 522
- tokens de prompt (largo): ollama {999} · mistral.rs {999}
- texto (largo): se separa en el carácter 0 de 392 / 429

✅ Mismo modelo (sha256) y mismo número de tokens de prompt en los dos.

| medida | Ollama | mistral.rs | unidad |
|---|---:|---:|---|
| corto · ms primer token | 131.0 | 99.6 | |
| corto · tok/s generando | 48.6 | 40.4 | |
| corto · tokens generados | 128.0 | 128.0 | |
| corto · CPU-s por petición | 10.8 | 23.8 | |
| corto · MiB memoria máx. | 1527.4 | 2006.5 | |
| largo · ms primer token | 3378.2 | 3848.2 | |
| largo · tok/s generando | 43.0 | 37.8 | |
| largo · tokens generados | 128.0 | 128.0 | |
| largo · CPU-s por petición | 24.9 | 51.3 | |
| largo · MiB memoria máx. | 1726.4 | 2456.1 | |
| 4 a la vez · respuestas bien | 4/4 | 1/4 | |
| 4 a la vez · tok/s en total | 111.2 | 19.54 | |
| 4 a la vez · mistral.rs --max-seqs 1 | | 4/4 bien · 21.12 tok/s | |
| anon tras cargar | 1476.9 | 1910.3 | MiB |
| primera respuesta tras docker run | 11.3 | 15.4 | s |

> Terminó 2026-12-03 15:37. Producir vivo al terminar: ninguno. CPU de Windows: 5 %.

> ⚠️ NO CUENTA para la pantalla (revisado después): (1) el cliente repetía cada petición de mistral.rs sin streaming para
> pedir «usage» DENTRO del muestreo, así que su «CPU-s por petición» es el doble (SALIDA-diag-reposo.md: 6,5 s de CPU al
> 380 % para una respuesta de 3,2 s) y el «4 a la vez con --max-seqs 1» incluye 4 peticiones extra en la cola; (2) el prompt
> corto era idéntico en las 5 vueltas y Ollama reusaba su caché (primer token de 36 a 330 ms). Tokens/s generando, memoria
> y los fallos de 4 a la vez sí valen. Corregido en las corridas 5 y 6.
