# ¿Go o Clojure? Lo medí: el recolector paró el programa 12 de cada 20 segundos (2026)

Código del vídeo [«¿Go o Clojure? Lo medí: el recolector paró el programa 12 de cada 20 segundos (2026)»](https://youtu.be/K31eiUOwIbE) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_12_02.py`, `extra_ser_2026_12_02.py`, `demos_ser_2026_12_02.py`).

# Banco de «¿Go o Clojure?» (golandia 1013)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). Clojure 1.12.8 con Ring + Jetty (ring-jetty-adapter 1.15.6) sobre Java 25 (Temurin).

| archivo | qué es |
|---|---|
| `src/src/servidor.clj` | el servidor; `defrecord`, mapa con `transient`, `sort-by (juxt :valor :id)`; `ORDEN=comparador` usa un comparador a mano; `/fases` (solo extra) parte /trabajo en fases |
| `src/deps.edn`, `src/build.clj` | dependencias y uberjar con AOT (tools.build) |
| `Dockerfile.clojure` | uberjar con AOT sobre `eclipse-temurin:25-jre` |
| `Dockerfile.clojure-src` | sin AOT: `clojure -M -m servidor` (compila al arrancar) |
| `SALIDA-corrida-1.md`, `SALIDA-corrida-2.md` | el banco, dos veces (la 1 es la que sale en pantalla) |
| `SALIDA-extra-1.md`, `SALIDA-extra-2.md` | montón al 75 %, comparador a mano y /trabajo por fases |
| `SALIDA-diag-1.md` | /trabajo con 1, 2, 4 y 16 clientes; pausas del recolector con `-Xlog:gc` |
| `SALIDA-demos.md` | qué recolector y montón elige la JVM con 1 y 2 GiB; qué lleva el uberjar |

Nota: las corridas 1 y 2 se midieron con el código anterior a `ORDEN` y `/fases` (mismo comportamiento por defecto); las
extra reconstruyen la imagen. Todo en Docker con el prefijo `gl-ser-1013-` (red 10.99.13.0/24, puerto 10013).
