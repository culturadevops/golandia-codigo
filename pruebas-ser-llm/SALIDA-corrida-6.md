# Ollama (Go) contra mistral.rs (Rust) · corrida 6

> 2026-12-03 15:47, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_llm.py 6`. Solo CPU: cada servidor con --cpuset-cpus 0-3 y 4 GiB; cliente en las CPU 4-5. Ajenos: ninguno; CPU de Windows: 7 %.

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

- mistralrs: primera respuesta completa a los **11.5 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1967.7 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 114.7 | 3.164 | 22 | 128 | 41.65 | 12.02 | 2071.1 |
| corto | 2 | 92.7 | 3.129 | 22 | 128 | 41.82 | 11.89 | 2099.3 |
| corto | 3 | 88.6 | 3.208 | 22 | 128 | 40.71 | 12.37 | 2114.0 |
| corto | 4 | 90.3 | 3.044 | 22 | 128 | 43.0 | 11.72 | 2146.8 |
| corto | 5 | 93.7 | 3.058 | 22 | 128 | 42.84 | 11.76 | 2164.3 |
| largo | 1 | 3713.2 | 6.923 | 999 | 128 | 39.57 | 25.03 | 2448.5 |
| largo | 2 | 3523.8 | 6.747 | 999 | 128 | 39.4 | 25.12 | 2443.7 |
| largo | 3 | 3531.8 | 6.718 | 999 | 128 | 39.86 | 25.11 | 2481.6 |
| largo | 4 | 3834.9 | 7.056 | 999 | 128 | 39.43 | 24.42 | 2627.0 |
| largo | 5 | 3959.6 | 7.213 | 999 | 128 | 39.03 | 25.74 | 2696.4 |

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

- **4 peticiones a la vez** (corto, de fábrica): bien 1/4 · vacías 3 · 128 tokens en 3.395 s = **37.71 tok/s** en total · primer token: [89.6] ms · memoria máx. 2539.7 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
- anon al final: 1945.8 MiB
- mistralrs: primera respuesta completa a los **11.3 s** de `docker run` (incluye cargar el modelo)

- **4 peticiones a la vez** (corto, con --max-seqs 1 (de una en una)): bien 4/4 · vacías 0 · 512 tokens en 12.614 s = **40.59 tok/s** en total · primer token: [78.0, 3225.1, 6331.2, 9516.7] ms · memoria máx. 2055.9 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`

## ollama

- ollama create: rc=0 · `success [K[?25h[?2026l` (6.5 s desde docker run)
- ollama: primera respuesta completa a los **11.0 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1477.2 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 104.8 | 2.909 | 22 | 128 | 45.28 | 10.87 | 1524.4 |
| corto | 2 | 93.3 | 2.774 | 22 | 128 | 47.38 | 10.84 | 1528.5 |
| corto | 3 | 97.7 | 2.907 | 22 | 128 | 45.2 | 10.88 | 1533.3 |
| corto | 4 | 97.4 | 2.756 | 22 | 128 | 47.78 | 10.86 | 1538.1 |
| corto | 5 | 260.4 | 3.006 | 22 | 128 | 46.26 | 10.67 | 1543.1 |
| largo | 1 | 3496.8 | 6.491 | 999 | 128 | 42.42 | 24.99 | 1674.7 |
| largo | 2 | 3495.5 | 6.534 | 999 | 128 | 41.8 | 24.99 | 1710.0 |
| largo | 3 | 3515.4 | 6.621 | 999 | 128 | 40.89 | 26.58 | 1745.7 |
| largo | 4 | 3509.2 | 6.472 | 999 | 128 | 42.86 | 24.99 | 1781.5 |
| largo | 5 | 3510.2 | 6.497 | 999 | 128 | 42.51 | 24.92 | 1816.9 |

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

- **4 peticiones a la vez** (corto, de fábrica): bien 4/4 · vacías 0 · 512 tokens en 4.82 s = **106.23 tok/s** en total · primer token: [244.6, 245.0, 252.7, 254.1] ms · memoria máx. 1852.6 MiB
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
  - texto: `'Una tabla hash es un algoritmo de búsqueda de datos que utiliza un hash para acceder rápid'`
- anon al final: 1810.8 MiB

## Resumen (mediana de 5)

- tokens de prompt (corto): ollama {22} · mistral.rs {22}
- texto (corto): se separa en el carácter 84 de 524 / 552
- tokens de prompt (largo): ollama {999} · mistral.rs {999}
- texto (largo): se separa en el carácter 0 de 392 / 429

✅ Mismo modelo (sha256) y mismo número de tokens de prompt en los dos.

| medida | Ollama | mistral.rs | unidad |
|---|---:|---:|---|
| corto · ms primer token | 97.7 | 92.7 | |
| corto · tok/s generando | 46.3 | 41.8 | |
| corto · tokens generados | 128.0 | 128.0 | |
| corto · CPU-s por petición | 10.9 | 11.9 | |
| corto · MiB memoria máx. | 1533.3 | 2114.0 | |
| largo · ms primer token | 3509.2 | 3713.2 | |
| largo · tok/s generando | 42.4 | 39.4 | |
| largo · tokens generados | 128.0 | 128.0 | |
| largo · CPU-s por petición | 25.0 | 25.1 | |
| largo · MiB memoria máx. | 1745.7 | 2481.6 | |
| 4 a la vez · respuestas bien | 4/4 | 1/4 | |
| 4 a la vez · tok/s en total | 106.23 | 37.71 | |
| 4 a la vez · mistral.rs --max-seqs 1 | | 4/4 bien · 40.59 tok/s | |
| anon tras cargar | 1477.2 | 1967.7 | MiB |
| primera respuesta tras docker run | 11.0 | 11.5 | s |

> Terminó 2026-12-03 15:51. Producir vivo al terminar: ninguno. CPU de Windows: 3 %.
