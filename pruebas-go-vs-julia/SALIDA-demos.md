# SALIDA-demos — golandia 1007 (julia), sin cronómetro

> 2026-11-29 18:31. Regenerable con `python investigacion/demos_go_vs_x_2026_11_28.py julia`. Imágenes del banco (gl-gxa-<id>-<k>:1).

## Lo que dice cada servidor al arrancar (contenedor con --cpus 2)

```
$ docker run --cpus 2 gl-gxa-1007-julia
LISTO_EN_MS 126.317792 NUCLEOS 24 HILOS 1
```

```
$ docker run --cpus 2 -e JULIA_NUM_THREADS=2 gl-gxa-1007-julia
LISTO_EN_MS 124.816511 NUCLEOS 24 HILOS 2
```

## Julia: hilos de cada grupo (default / interactive) y núcleos que ve

HTTP.jl atiende cada conexión con `Threads.@spawn :interactive` (src/HTTP.jl, macro `_spawn_interactive`).

```
$ docker run --cpus 2 julia -e 'println(Threads.nthreads(:default), " default · ", Threads.nthreads(:interactive), " interactive · ", Sys.CPU_THREADS, " núcleos")'
1 default · 1 interactive · 24 núcleos
```

```
$ docker run --cpus 2 -e JULIA_NUM_THREADS=2 julia -e 'println(Threads.nthreads(:default), " default · ", Threads.nthreads(:interactive), " interactive · ", Sys.CPU_THREADS, " núcleos")'
2 default · 1 interactive · 24 núcleos
```

```
$ docker run --cpus 2 -e JULIA_NUM_THREADS=1,2 julia -e 'println(Threads.nthreads(:default), " default · ", Threads.nthreads(:interactive), " interactive · ", Sys.CPU_THREADS, " núcleos")'
1 default · 2 interactive · 24 núcleos
```

