# Ollama (Go) contra mistral.rs (Rust) · corrida 4

> 2026-12-03 15:37, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_llm.py 4`. Solo CPU: cada servidor con --cpuset-cpus 0-3 y 4 GiB; cliente en las CPU 4-5. Ajenos: ninguno; CPU de Windows: 1 %.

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

Orden de esta corrida: mistralrs → ollama

## mistralrs

- mistralrs: primera respuesta completa a los **11.2 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1966.3 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 85.1 | 3.138 | 16 | 128 | 41.6 | 23.59 | 2054.8 |
| corto | 2 | 84.4 | 2.979 | 16 | 128 | 43.87 | 22.45 | 2054.6 |
| corto | 3 | 95.3 | 3.063 | 16 | 128 | 42.8 | 22.37 | 2062.2 |
| corto | 4 | 89.6 | 3.111 | 16 | 128 | 42.04 | 22.32 | 2059.4 |
| corto | 5 | 81.7 | 3.039 | 16 | 128 | 42.94 | 22.49 | 2057.8 |
| largo | 1 | 3664.3 | 6.919 | 999 | 128 | 39.02 | 49.74 | 2400.9 |
| largo | 2 | 3524.0 | 6.682 | 999 | 128 | 40.22 | 50.04 | 2363.8 |
| largo | 3 | 3671.9 | 6.882 | 999 | 128 | 39.57 | 49.33 | 2490.1 |
| largo | 4 | 3728.0 | 6.916 | 999 | 128 | 39.83 | 50.46 | 2565.9 |
| largo | 5 | 3817.1 | 7.009 | 999 | 128 | 39.79 | 50.21 | 2631.3 |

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

- **4 peticiones a la vez** (corto, de fábrica): bien 1/4 · vacías 0 · 128 tokens en 6.374 s = **20.08 tok/s** en total · primer token: [271.3] ms · memoria máx. 2394.4 MiB · errores: HTTP 500: {"error":{"message":"The model failed to process the request.","type":"server_error","param":null,"code":"model_error"}}
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
- anon al final: 1961.3 MiB
- mistralrs: primera respuesta completa a los **11.3 s** de `docker run` (incluye cargar el modelo)

- **4 peticiones a la vez** (corto, con --max-seqs 1 (de una en una)): bien 4/4 · vacías 0 · 512 tokens en 24.408 s = **20.98 tok/s** en total · primer token: [89.0, 3231.8, 6343.4, 9506.3] ms · memoria máx. 2064.5 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`

## ollama

- ollama create: rc=0 · `success [K[?25h[?2026l` (6.9 s desde docker run)
- ollama: primera respuesta completa a los **11.6 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1477.0 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 36.2 | 2.711 | 16 | 128 | 47.48 | 10.87 | 1522.9 |
| corto | 2 | 42.7 | 2.904 | 16 | 128 | 44.39 | 10.88 | 1527.1 |
| corto | 3 | 36.8 | 2.715 | 16 | 128 | 47.42 | 10.85 | 1527.6 |
| corto | 4 | 82.8 | 2.768 | 16 | 128 | 47.29 | 10.90 | 1527.6 |
| corto | 5 | 50.2 | 2.733 | 16 | 128 | 47.34 | 10.79 | 1527.7 |
| largo | 1 | 3383.6 | 6.42 | 999 | 128 | 41.83 | 25.05 | 1655.7 |
| largo | 2 | 3380.9 | 6.358 | 999 | 128 | 42.66 | 24.98 | 1690.9 |
| largo | 3 | 3391.2 | 6.397 | 999 | 128 | 42.26 | 24.92 | 1726.5 |
| largo | 4 | 3408.6 | 6.407 | 999 | 128 | 42.36 | 25.06 | 1761.8 |
| largo | 5 | 3413.9 | 6.426 | 999 | 128 | 42.16 | 24.89 | 1797.7 |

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

- **4 peticiones a la vez** (corto, de fábrica): bien 4/4 · vacías 0 · 512 tokens en 4.708 s = **108.75 tok/s** en total · primer token: [241.3, 241.6, 248.6, 251.4] ms · memoria máx. 1833.5 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
- anon al final: 1791.8 MiB

## Resumen (mediana de 5)

- tokens de prompt (corto): ollama {16} · mistral.rs {16}
- texto (corto): se separa en el carácter 43 de 543 / 522
- tokens de prompt (largo): ollama {999} · mistral.rs {999}
- texto (largo): se separa en el carácter 0 de 392 / 429

✅ Mismo modelo (sha256) y mismo número de tokens de prompt en los dos.

| medida | Ollama | mistral.rs | unidad |
|---|---:|---:|---|
| corto · ms primer token | 42.7 | 85.1 | |
| corto · tok/s generando | 47.3 | 42.8 | |
| corto · tokens generados | 128.0 | 128.0 | |
| corto · CPU-s por petición | 10.9 | 22.4 | |
| corto · MiB memoria máx. | 1527.6 | 2057.8 | |
| largo · ms primer token | 3391.2 | 3671.9 | |
| largo · tok/s generando | 42.3 | 39.8 | |
| largo · tokens generados | 128.0 | 128.0 | |
| largo · CPU-s por petición | 25.0 | 50.0 | |
| largo · MiB memoria máx. | 1726.5 | 2490.1 | |
| 4 a la vez · respuestas bien | 4/4 | 1/4 | |
| 4 a la vez · tok/s en total | 108.75 | 20.08 | |
| 4 a la vez · mistral.rs --max-seqs 1 | | 4/4 bien · 20.98 tok/s | |
| anon tras cargar | 1477.0 | 1966.3 | MiB |
| primera respuesta tras docker run | 11.6 | 11.2 | s |

> Terminó 2026-12-03 15:41. Producir vivo al terminar: ninguno. CPU de Windows: 5 %.

> ⚠️ NO CUENTA para la pantalla (revisado después): (1) el cliente repetía cada petición de mistral.rs sin streaming para
> pedir «usage» DENTRO del muestreo, así que su «CPU-s por petición» es el doble (SALIDA-diag-reposo.md: 6,5 s de CPU al
> 380 % para una respuesta de 3,2 s) y el «4 a la vez con --max-seqs 1» incluye 4 peticiones extra en la cola; (2) el prompt
> corto era idéntico en las 5 vueltas y Ollama reusaba su caché (primer token de 36 a 330 ms). Tokens/s generando, memoria
> y los fallos de 4 a la vez sí valen. Corregido en las corridas 5 y 6.
