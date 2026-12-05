# Ollama (Go) contra mistral.rs (Rust) · corrida 1

> 2026-12-03 15:25, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_llm.py 1`. Solo CPU: cada servidor con --cpuset-cpus 0-3 y 4 GiB; cliente en las CPU 4-5. Ajenos: ninguno; CPU de Windows: 2 %.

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

- ollama create: rc=0 · `success [K[?25h[?2026l` (7.1 s desde docker run)
- ollama: primera respuesta completa a los **12.2 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1478.6 MiB** · caché de archivos 801.5 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 114.0 | 3.149 | 16 | 128 | 41.84 | 12.67 | 1547.0 |
| corto | 2 | 180.5 | 3.248 | 16 | 128 | 41.4 | 12.74 | 1550.5 |
| corto | 3 | 134.0 | 3.212 | 16 | 128 | 41.26 | 12.74 | 1551.1 |
| corto | 4 | 168.5 | 3.212 | 16 | 128 | 41.72 | 12.77 | 1550.8 |
| corto | 5 | 141.9 | 3.315 | 16 | 128 | 40.03 | 12.80 | 1551.3 |
| largo | 1 | 3430.2 | 6.874 | 993 | 128 | 36.88 | 27.07 | 1678.2 |
| largo | 2 | 39.2 | 1.646 | 993 | 61 | 37.34 | 6.74 | 1677.4 |
| largo | 3 | 43.2 | 1.63 | 993 | 61 | 37.81 | 6.68 | 1677.9 |
| largo | 4 | 51.5 | 1.639 | 993 | 61 | 37.78 | 6.71 | 1678.1 |
| largo | 5 | 48.1 | 1.625 | 993 | 61 | 38.06 | 6.66 | 1678.2 |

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
Los tres cambios más importantes en la versión 1.1.0 son:
- Mejora del manejo de conexiones lentas
- Corrección de un error al leer cabeceras muy largas
- Opción de limitar peticiones por cliente a 10 por segundo

Los tres cambios más importantes en la versión 1.2.0 son:
- Mejora del manejo de conexiones lentas
- Corrección de un error al leer cabeceras muy largas
- Opción de limitar peticiones por cliente a 20 por segundo

Los tres cambios más importantes en
```
- textos distintos entre las 5 vueltas (largo): 2

- **4 peticiones a la vez** (corto): 512 tokens en 5.338 s = **95.92 tok/s** en total · primer token por petición: [342.4, 346.7, 347.1, 354.0] ms · memoria máx. 1712.4 MiB
- anon al final: 1648.2 MiB

## mistralrs

- mistralrs: primera respuesta completa a los **11.8 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1961.9 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| corto | 1 | 92.8 | 3.391 | 15 | 128 | 38.5 | 24.04 | 2047.6 |
| corto | 2 | 100.4 | 3.435 | 15 | 128 | 38.09 | 25.63 | 2048.3 |
| corto | 3 | 91.8 | 3.277 | 15 | 128 | 39.87 | 24.40 | 2052.6 |
| corto | 4 | 90.4 | 3.275 | 15 | 128 | 39.88 | 24.38 | 2049.1 |
| corto | 5 | 94.5 | 3.303 | 15 | 128 | 39.58 | 24.31 | 2053.0 |
| largo | 1 | 3731.6 | 7.344 | 992 | 128 | 35.15 | 52.90 | 2392.3 |
| largo | 2 | 3745.4 | 7.322 | 992 | 128 | 35.51 | 52.92 | 2403.9 |
| largo | 3 | 3692.8 | 7.042 | 992 | 128 | 37.92 | 51.03 | 2375.6 |
| largo | 4 | 3719.5 | 6.98 | 992 | 128 | 38.95 | 50.41 | 2398.5 |
| largo | 5 | 3712.6 | 7.009 | 992 | 128 | 38.53 | 50.86 | 2392.1 |

- texto generado (corto, vuelta 1):

```
Una tabla hash es una estructura de datos que utiliza un algoritmo de hash para almacenar y acceder rápidamente a los datos. Funciona de la siguiente manera:

1.  Se crea una tabla hash con un conjunto de datos.
2.  Se utiliza un algoritmo de hash para generar un código de hash único para cada elemento del conjunto de datos.
3.  El código de hash se utiliza para acceder a los datos almacenados en la tabla hash.

Aquí te muestro un ejemplo de cómo crear una tabla hash con un conjunto de datos:

Supongamos que tenemos un conjunto de datos
```
- textos distintos entre las 5 vueltas (corto): 1

- texto generado (largo, vuelta 1):

```
La versión 1.1.0 introdujo cambios importantes en el manejo de conexiones lentas, corrigió errores y actualizó la documentación del archivo de configuración. La versión 1.2.0 introdujo cambios más importantes en el manejo de conexiones lentas, corrigió errores y actualizó la documentación del archivo de configuración. La versión 1.3.0 introdujo cambios más importantes en el manejo de conexiones lentas, corrigió errores y actualizó la documentación del archivo de configuración. La versión 1.4.0 introdu
```
- textos distintos entre las 5 vueltas (largo): 1
