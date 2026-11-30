# ¿Go o D? Lo medí: el C++ con recolector contra Go (2026)

Código del vídeo [«¿Go o D? Lo medí: el C++ con recolector contra Go (2026)»](https://youtu.be/lC3gFNAI9aQ) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_11_28.py`, `extra_go_vs_x_2026_11_28.py`, `demos_go_vs_x_2026_11_28.py`).

# Banco de «¿Go o D?» (golandia 984)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). D no trae servidor HTTP en Phobos: se usa vibe-http (de vibe.d), el de facto.

| archivo | qué es |
|---|---|
| `src/source/app.d`, `src/dub.json` | el servidor; arreglo asociativo nativo `Item[string]`, clases, `sort`, `appender`; `HILOS=n` arranca n hilos con `reusePort` |
| `Dockerfile.d-ldc` | LDC 1.43.0 (backend LLVM), `dub build -b release` |
| `Dockerfile.d-dmd` | DMD 2.114.0 (el compilador de referencia), `dub build -b release` |
| `SALIDA-corrida-1.md`, `SALIDA-corrida-2.md` | el banco, dos veces (`SALIDA.md` = la que sale en pantalla) |
| `SALIDA-extra-1.md` | opciones del recolector con `DRT_GCOPT` (parallel:0/1, minPoolSize:64) y su perfil: la causa del hundimiento con objetos |
| `SALIDA-demos.md` | núcleos, hilos, tamaño del binario (sin cronómetro) |

Todo en Docker con el prefijo `gl-gxa-984-` (red 10.98.4.0/24, puerto 9984).

⚠️ Desde la corrida 2, `app.d` lleva `rt_envvars_enabled = true` para que `DRT_GCOPT` funcione sin recompilar; sin la variable, el recolector se comporta igual que en la corrida 1.
