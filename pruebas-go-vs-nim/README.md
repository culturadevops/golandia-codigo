# ¿Go o Nim? Lo medí: el lenguaje con cara de Python que compila a C (2026)

Código del vídeo [«¿Go o Nim? Lo medí: el lenguaje con cara de Python que compila a C (2026)»](https://youtu.be/AdW6AN7f5ns) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_11_28.py`, `extra_go_vs_x_2026_11_28.py`, `demos_go_vs_x_2026_11_28.py`).

# Banco de «¿Go o Nim?» (golandia 985)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). Nim 2.4.2 (ORC).

| archivo | qué es |
|---|---|
| `src/comun.nim` | el trabajo (Table, ref object, sort, JSON a mano), compartido por los dos servidores |
| `src/servidor.nim` | librería estándar: `std/asynchttpserver`, un hilo |
| `src/servidor_mummy.nim` | mummy (varios hilos trabajadores, `HILOS=n`) |
| `Dockerfile.nim`, `Dockerfile.nim-defecto`, `Dockerfile.nim-mummy` | `nim c -d:release`, `nim c` a secas, y mummy con `-d:release` |
| `SALIDA-corrida-1.md` | ⚠️ salió más baja en TODO (Go 407 en vez de ~460): no se usa para las cifras |
| `SALIDA-corrida-2.md`, `SALIDA-corrida-3.md` | coinciden; `SALIDA.md` = la 2 (la que sale en pantalla), la 3 desempató |
| `SALIDA-demos.md` | núcleos que ve, enlazado y tamaño del binario (sin cronómetro) |

Todo en Docker con el prefijo `gl-gxa-985-` (red 10.98.5.0/24, puerto 9985).
