# Ollama (Go) contra mistral.rs (Rust) · corrida 5

> 2026-12-03 15:43, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_llm.py 5`. Solo CPU: cada servidor con --cpuset-cpus 0-3 y 4 GiB; cliente en las CPU 4-5. Ajenos: ninguno; CPU de Windows: 1 %.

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

- ollama create: rc=0 · `success [K[?25h[?2026l` (6.3 s desde docker run)
- ollama: primera respuesta completa a los **11.0 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1477.4 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 103.8 | 2.72 | 22 | 128 | 48.54 | 10.80 | 1525.0 |
| corto | 2 | 94.0 | 2.714 | 22 | 128 | 48.48 | 10.82 | 1528.6 |
| corto | 3 | 89.2 | 2.723 | 22 | 128 | 48.22 | 10.88 | 1533.6 |
| corto | 4 | 95.7 | 2.716 | 22 | 128 | 48.48 | 10.82 | 1538.2 |
| corto | 5 | 87.2 | 2.701 | 22 | 128 | 48.59 | 10.76 | 1543.1 |
| largo | 1 | 3393.9 | 6.358 | 999 | 128 | 42.84 | 24.92 | 1674.8 |
| largo | 2 | 3369.3 | 6.317 | 999 | 128 | 43.09 | 24.87 | 1710.0 |
| largo | 3 | 3451.0 | 6.419 | 999 | 128 | 42.78 | 24.81 | 1745.8 |
| largo | 4 | 3428.0 | 6.375 | 999 | 128 | 43.09 | 24.86 | 1781.4 |
| largo | 5 | 3417.2 | 6.374 | 999 | 128 | 42.95 | 24.75 | 1816.6 |

- texto generado (corto, vuelta 1):

```
**Tabla Hash**

Una tabla hash es un algoritmo de búsqueda de datos que utiliza una estructura de datos llamada tabla hash para almacenar y buscar datos. La tabla hash se utiliza para optimizar la búsqueda de datos en una base de datos, ya que permite algoritmos de búsqueda como el algoritmo de búsqueda de ordenada (O(1)) en la mayoría de los sistemas operativos modernos.

**Paso a Paso de Funcionamiento de una Tabla Hash**

1. **Creación de la Tabla Hash**: Una tabla hash se crea con un conjunto de claves (clave) y un
```
- textos distintos entre las 5 vueltas (corto): 5

- texto generado (largo, vuelta 1):

```
- Versión 1.1.0: mejoró el manejo de conexiones lentas, corrigió un error al leer cabeceras muy largas, y se añadió la opción de limitar peticiones por cliente a 10 por segundo.
- Versión 1.2.0: mejoró el manejo de conexiones lentas, corrigió un error al leer cabeceras muy largas, y se añadió la opción de limitar peticiones por cliente a 20 por segundo.
- Versión 1.3.0: mejoró el manejo de
```
- textos distintos entre las 5 vueltas (largo): 1

- **4 peticiones a la vez** (corto, de fábrica): bien 4/4 · vacías 0 · 512 tokens en 4.578 s = **111.84 tok/s** en total · primer token: [252.4, 253.0, 255.5, 257.5] ms · memoria máx. 1852.3 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
- anon al final: 1810.7 MiB

## mistralrs

- mistralrs: primera respuesta completa a los **14.5 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1915.2 MiB** · caché de archivos 772.8 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 266.2 | 3.423 | 22 | 128 | 40.23 | 11.59 | 1999.3 |
| corto | 2 | 92.2 | 3.133 | 22 | 128 | 41.77 | 12.08 | 1995.4 |
| corto | 3 | 116.6 | 3.25 | 22 | 128 | 40.54 | 12.26 | 2033.1 |
| corto | 4 | 97.3 | 3.202 | 22 | 128 | 40.91 | 12.22 | 2063.3 |
| corto | 5 | 87.0 | 3.236 | 22 | 128 | 40.33 | 12.29 | 2079.3 |
| largo | 1 | 4034.1 | 7.363 | 999 | 128 | 38.15 | 26.32 | 2305.0 |
| largo | 2 | 3657.3 | 6.978 | 999 | 128 | 38.25 | 24.91 | 2443.9 |
| largo | 3 | 3814.5 | 7.133 | 999 | 128 | 38.27 | 25.91 | 2470.2 |
| largo | 4 | 3754.8 | 7.076 | 999 | 128 | 38.24 | 25.82 | 2550.3 |
| largo | 5 | 3542.8 | 6.897 | 999 | 128 | 37.86 | 25.36 | 2517.9 |

- texto generado (corto, vuelta 1):

```
**Tabla Hash**

Una tabla hash es un algoritmo de búsqueda de datos que utiliza una tabla de hash para almacenar y recuperar datos. La tabla hash se utiliza para mejorar la velocidad de búsqueda de datos en bases de datos.

**Paso a paso de cómo funciona una tabla hash:**

1. **Almacenamiento de datos**: La tabla hash se utiliza para almacenar datos en un dispositivo, como un disco duro o un sistema de archivos.
2. **Creación de una tabla hash**: Una tabla hash se crea con una clave (un valor de entrada) y un valor de salida (un valor de salida).
```
- textos distintos entre las 5 vueltas (corto): 5

- texto generado (largo, vuelta 1):

```
Versión 1.1.0 se actualizó para mejorar el manejo de conexiones lentas, corregir un error al leer cabeceras muy largas y limitar peticiones por cliente a 10 por segundo. Versión 1.2.0 se actualizó para mejorar el manejo de conexiones lentas, corregir un error al leer cabeceras muy largas y limitar peticiones por cliente a 20 por segundo. Versión 1.3.0 se actualizó para mejorar el manejo de conexiones lentas, corregir un error
```
- textos distintos entre las 5 vueltas (largo): 2

- **4 peticiones a la vez** (corto, de fábrica): bien 0/4 · vacías 4 · 0 tokens en 0.258 s = **0.0 tok/s** en total · primer token: [] ms · memoria máx. 2399.5 MiB
- anon al final: 2303.6 MiB
- mistralrs: primera respuesta completa a los **11.4 s** de `docker run` (incluye cargar el modelo)

- **4 peticiones a la vez** (corto, con --max-seqs 1 (de una en una)): bien 4/4 · vacías 0 · 512 tokens en 12.372 s = **41.38 tok/s** en total · primer token: [83.0, 3258.0, 6465.3, 9495.7] ms · memoria máx. 2048.6 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`

## Resumen (mediana de 5)

- tokens de prompt (corto): ollama {22} · mistral.rs {22}
- texto (corto): se separa en el carácter 84 de 524 / 552
- tokens de prompt (largo): ollama {999} · mistral.rs {999}
- texto (largo): se separa en el carácter 0 de 392 / 429

✅ Mismo modelo (sha256) y mismo número de tokens de prompt en los dos.

| medida | Ollama | mistral.rs | unidad |
|---|---:|---:|---|
| corto · ms primer token | 94.0 | 97.3 | |
| corto · tok/s generando | 48.5 | 40.5 | |
| corto · tokens generados | 128.0 | 128.0 | |
| corto · CPU-s por petición | 10.8 | 12.2 | |
| corto · MiB memoria máx. | 1533.6 | 2033.1 | |
| largo · ms primer token | 3417.2 | 3754.8 | |
| largo · tok/s generando | 43.0 | 38.2 | |
| largo · tokens generados | 128.0 | 128.0 | |
| largo · CPU-s por petición | 24.9 | 25.8 | |
| largo · MiB memoria máx. | 1745.8 | 2470.2 | |
| 4 a la vez · respuestas bien | 4/4 | 0/4 | |
| 4 a la vez · tok/s en total | 111.84 | 0.0 | |
| 4 a la vez · mistral.rs --max-seqs 1 | | 4/4 bien · 41.38 tok/s | |
| anon tras cargar | 1477.4 | 1915.2 | MiB |
| primera respuesta tras docker run | 11.0 | 14.5 | s |

> Terminó 2026-12-03 15:47. Producir vivo al terminar: ninguno. CPU de Windows: 6 %.
