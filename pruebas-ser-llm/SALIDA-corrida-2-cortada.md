# Ollama (Go) contra mistral.rs (Rust) · corrida 2

> 2026-12-03 15:28, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_llm.py 2`. Solo CPU: cada servidor con --cpuset-cpus 0-3 y 4 GiB; cliente en las CPU 4-5. Ajenos: ninguno; CPU de Windows: 5 %.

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

- mistralrs: primera respuesta completa a los **11.3 s** de `docker run` (incluye cargar el modelo)
- tras cargar: anon **1962.5 MiB** · caché de archivos 770.3 MiB

| prompt | vuelta | primer token ms | total s | tokens prompt | tokens generados | tok/s generando | CPU-s | memoria máx. MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
