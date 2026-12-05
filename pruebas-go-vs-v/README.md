# ¿Go o V? Lo medí: con 4 clientes le gana a Go, con 16 se hunde (vlang 0.5.2, 2026)

Código del vídeo [«¿Go o V? Lo medí: con 4 clientes le gana a Go, con 16 se hunde (vlang 0.5.2, 2026)»](https://youtu.be/LXqaIl0tRHQ) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_12_02.py`, `extra_ser_2026_12_02.py`, `demos_ser_2026_12_02.py`).

# Banco de «¿Go o V?» (golandia 1015)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). V 0.5.2 (12-jul-2026) con veb, de su librería estándar.

| archivo | qué es |
|---|---|
| `src/servidor.v` | el servidor; `map[string]&Item`, `sort_with_compare`, `strings.Builder`; hilos de veb con `HILOS` (nr_workers, 1 por defecto) |
| `Dockerfile.v`, `Dockerfile.v-defecto` | binario oficial `v_linux.zip` 0.5.2 + `v -prod` / `v` a secas, sobre `debian:trixie-slim` |
| `Dockerfile.v-fuente` | el intento de compilar V 0.5.2 con `git clone` + `make` (falla: `SALIDA-compilar-v.md`) |
| `SALIDA-corrida-1.md` … `-3.md` | el banco, tres veces (la 1 es la que sale en pantalla; en las tres Go dio ~400 pet/s con objetos: la máquina estaba más cargada) |
| `SALIDA-clientes-1.md`, `-2.md` | /trabajo con 1, 2, 4 y 16 clientes: Go contra V con 1, 2 y 4 hilos |
| `SALIDA-demos.md` | tamaño del binario y `ldd` (enlaza con libc) |

Todo en Docker con el prefijo `gl-ser-1015-` (red 10.99.15.0/24, puerto 10015).
