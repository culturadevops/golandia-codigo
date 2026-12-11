# ¿Por qué Python es lento? (y cuándo importa) — banco de golandia 1091

Pedido del dueño 2026-12-09. **No es otra carrera de velocidad**: esa es la 651 («¿Go o Python? Lo medí», `../pruebas-go-vs-python/`,
Python 3.13 + FastAPI, https://youtu.be/G7Ghf7UNhiQ). Aquí se mide el **porqué** (intérprete, objetos en caja, GIL, JIT) y el
**cuándo** (esperar a Postgres, leer una fila, CPU pura en un servidor, memoria, arranque, imagen). Todo lo que sale en el vídeo
sale de los `SALIDA-*.md` de esta carpeta.

## Versiones (verificadas el 2026-12-09; ver SALIDA-fuentes.md)

- **Python 3.15.3** (python.org, 8-dic-2026; 3.14.11 el mismo día). Imagen oficial `python:3.15.3-slim-trixie`
  (compilada con `--enable-optimizations --with-lto --enable-shared`).
- **CPython 3.15.3 compilado aquí** desde el tarball de python.org (SHA-256 56662f9a…, coincide con python.org) con las MISMAS
  opciones que la oficial más una (`cpython/Dockerfile`):
  - `gl-pyl-cpython-jit:1` → `--enable-experimental-jit=yes-off`: el mismo binario con el JIT apagado (`PYTHON_JIT=0`) o
    encendido (`PYTHON_JIT=1`). El JIT sigue siendo **experimental** en 3.15 (What's New 3.15). Necesita LLVM 21 y un python3
    solo para compilarse; la primera vez falló por no tener python3 en el constructor (`Tools/jit/build.py`, error 127).
  - `gl-pyl-cpython-ft:1` → `--disable-gil` (free-threaded, «oficialmente soportado» desde 3.14, PEP 779). `PYTHON_GIL=1` le
    vuelve a poner el GIL al mismo binario.
- **Go 1.27.5** (go.dev). Servidor con `net/http` + **pgx v5.13.0**; imagen `FROM scratch`, `go build` normal.
- FastAPI 0.166.0, uvicorn 0.56.0, asyncpg 0.32.0, numpy 2.5.5. Postgres 18.7. Docker 29.6.2.

## Archivos

| archivo | qué es |
|---|---|
| `py/trabajo.py`, `go/demos/trabajo.go` | el MISMO trabajo de CPU: sumar `i*i % 7` de `desde` a `hasta-1` |
| `py/dis_demo.py`, `py/tamanos.py` | bytecode (`dis`, también `adaptive=True`) y tamaños (`sys.getsizeof`, lista de un millón) |
| `py/cpu.py`, `py/hilos.py`, `py/numpy_demo.py` | un hilo; 1/2/4 hilos con `threading`; lo mismo con numpy |
| `go/demos/` | lo mismo en Go (`tamanos`, `cpu`, `hilos` con gorrutinas) y el ensamblador del bucle (`/objdump.txt`) |
| `py/servidor.py` + `py/Dockerfile` | FastAPI + asyncpg, 2 workers, pool de 16 por worker → `gl-pyl-py:1` |
| `go/servidor/` | net/http + pgx, pool de 16 → `gl-pyl-go:1` |
| `carga/` | el cliente de carga en Go de los bancos 1087/1090 → `gl-pyl-carga:1` |
| `cpython/Dockerfile` | CPython 3.15.3 desde la fuente (variantes jit y ft) |
| `../../investigacion/pruebas_pyl.py` | el banco → `SALIDA-corrida-N.md` (toma `_logs/banco.lock`) |
| `../../investigacion/esperar_limpio_pyl.py` | espera 3 min sin Unity/Carrera y con la CPU de Windows ≤ 25 % antes de cada corrida → `log-pyl-espera.txt` |
| `../../investigacion/demos_pyl.py` | lo que no es cronómetro → `SALIDA-demos.md` |
| `../../investigacion/fuentes_pyl.py` | versiones y citas de empresas, con la frase exacta → `SALIDA-fuentes.md` |
| `SALIDA-humo-1.md` | prueba de humo (`PYL_HUMO=1`, todo 20 veces más corto, con un build de CPython corriendo): NO se usa |

## Cómo se mide

- **A · CPU en un hilo:** `trabajo(0, 30.000.000)`, contenedor con `--cpuset-cpus 0-3 --memory 1g`; calentamiento (una décima
  parte) y 5 repeticiones; mediana. Todas las variantes deben dar el mismo resultado (si no, para).
- **B · Hilos de CPU:** el mismo total repartido en 1, 2 y 4 hilos; 4 CPU; mediana de 3.
- **C · Servidores:** cada uno con `--cpuset-cpus 0-1 --memory 1g`; Postgres 18.7 en las CPU 8-11 (2 GiB) con 10.000 productos;
  el cliente en las CPU 4-7. Rutas: `/espera` (`select pg_sleep(0.02)`: la base tarda 20 ms), `/fila/{id}` (una fila por clave
  primaria) y `/calcula` (`trabajo(0, 20000)`, CPU pura). Por ruta: calentamiento, una petición sola (`-c 1`) y a tope
  (`-c 16`, `/fila` con `-c 32`) en 3 vueltas, mediana; memoria con 512 peticiones en vuelo en `/espera`; arranque hasta el
  primer 200 en `/salud` (mediana de 5); imagen sin comprimir (`docker save`). Antes de dar números: ¿responden lo mismo?
- **Orden:** corrida impar Python → Go; par Go → Python.
- Red `gl-pyl` con subred explícita 10.231.81.0/24. Todo con prefijo `gl-pyl-`, `--rm`, `--ulimit core=1` y timeout.

## Ruido conocido

La máquina es compartida: otra sesión compila y prueba un juego de Unity (`Unity.exe` / `Carrera.exe`) y le pegó al banco del
1090. Cada corrida se lanza con `esperar_limpio_pyl.py` y cada sección deja un comentario `<!-- ruido … -->` con la CPU de Windows,
los procesos Unity/Carrera y los contenedores ajenos en ese momento. Ver «Resultado del ruido» abajo.

## Resultado del ruido

- Corridas 1 y 2 (A, B y C): 2026-12-09 11:16 y 11:25, CPU de Windows del 0 al 17 %, **ningún proceso Unity/Carrera** y ningún
  contenedor ajeno. Las dos coinciden (rangos estrechos en `SALIDA-resumen.md`); el vídeo dice «las dos corridas coincidieron».
- **D (matrices) se repitió:** la sección D que hay al final de `SALIDA-corrida-2.md` está rota (godemos todavía no tenía
  `matmul`) y no se usa. `SALIDA-corrida-1-D-solapada.md` se solapó con la grabación de las animaciones y tampoco se usa
  (sus valores, de todos modos, casi no cambian). Las buenas son `SALIDA-corrida-1-D.md` y `SALIDA-corrida-2-D.md`
  (2026-12-11 13:27 y 13:30, después de que la máquina se apagara; CPU de Windows 0-8 %, Unity/Carrera 0).
  `agregar_pyl.py` toma la D del archivo `-D` y no la de la corrida.
- No hubo carga ajena que corregir; no hace falta un rango extra en el vídeo.

## Resultado (mediana de las 2 corridas; detalle y rangos en `SALIDA-resumen.md`)

| medida | Python 3.15.3 | Go 1.27.5 |
|---|---:|---:|
| bucle de 30 M vueltas | 1,206 s (40,2 ns/vuelta) | 0,0170 s (0,56 ns) |
| JIT compilado, apagado → encendido | 41,78 → 37,05 ns | |
| free-threaded, 1/2/4 hilos | 1,138 / 0,570 / 0,291 s (×3,92) | gorrutinas 0,0170 → 0,0047 s (×3,63) |
| con GIL, 1/2/4 hilos | 1,217 / 1,230 / 1,228 s | |
| `/espera` (20 ms en Postgres), c=16 | 757/s, 20 % de CPU | 771/s, 4 % |
| `/fila`, a tope | 10.546/s | 79.430/s (×7,53) |
| `/calcula`, a tope | 3.150/s | 68.200/s (×21,7) |
| memoria en reposo / con 512 en vuelo | 109,4 / 134,4 MiB | 6,5 / 31,3 MiB |
| arranque / imagen | 469 ms / 67,7 MB | 165 ms / 8,1 MB |
| matrices 1000×1000, 1 núcleo | puro 20,88 s · numpy 0,0273 s | a mano 0,275 s |

## Limpieza (2026-12-11)

Borradas por nombre todas las imágenes `gl-pyl-*` y las bajadas para este banco (lista en `imagenes-bajadas.txt`); no quedaba
ningún contenedor, red ni volumen `gl-pyl-*` tras el apagado de la máquina. Para repetir hay que reconstruirlas (los Dockerfile
están aquí; CPython 3.15.3 con JIT tarda ~10 min).
