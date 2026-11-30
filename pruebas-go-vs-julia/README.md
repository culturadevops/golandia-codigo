# ¿Go o Julia? Lo medí: el lenguaje de la ciencia de datos como servidor web (2026)

Código del vídeo [«¿Go o Julia? Lo medí: el lenguaje de la ciencia de datos como servidor web (2026)»](https://youtu.be/sS-jhUCvXNI) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_11_28.py`, `extra_go_vs_x_2026_11_28.py`, `demos_go_vs_x_2026_11_28.py`).

# Banco de «¿Go o Julia?» (golandia 1007)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). Julia 1.13.4 con HTTP.jl (Julia no trae servidor HTTP en su librería estándar).

**¿Encaja Julia en el contrato?** Sí (humo del 2026-11-28): devuelve lo mismo que Go y la primera respuesta llega en ~2 s,
dentro del límite de 30 s del banco. Por eso no se pasó a Lua.

| archivo | qué es |
|---|---|
| `src/servidor.jl` | el servidor; `Dict{String,Item}`, `sort!`, JSON con `IOBuffer`; hilos con `JULIA_NUM_THREADS` |
| `Dockerfile.julia` | julia:1.13.4 + `Pkg.add("HTTP")` + precompilar |
| `SALIDA-corrida-1.md`, `SALIDA-corrida-2.md` | el banco, dos veces (`SALIDA.md` = la 1, la que sale en pantalla) |
| `SALIDA-extra-1.md`, `SALIDA-extra-2.md` | `-t 2` contra `-t 1,2`: HTTP.jl atiende en el grupo de hilos INTERACTIVO (`Threads.@spawn :interactive`); con 2 interactivos, /trabajo 1.010 y 1.005 pet/s |
| `SALIDA-demos.md` | hilos de cada grupo (default / interactive) según JULIA_NUM_THREADS |

Todo en Docker con el prefijo `gl-gxa-1007-` (red 10.98.6.0/24, puerto 10007).
