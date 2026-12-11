# Laravel Go vs Laravel Rust: la misma app en los dos, medida (golandia 1087)

Banco del vídeo 1087 (pedido del dueño 2026-12-06). La MISMA app «tienda» escrita en los dos frameworks oficiales de
Laravel y medida en Docker en iguales condiciones.

- **Laravel Go:** `go.laravel.com v0.2.0` (la última al 2026-12-06; proxy.golang.org: 2026-12-04 00:09 UTC), Go 1.27.4.
- **Laravel Rust:** `laravel-rust 0.2.0` (la última al 2026-12-06; crates.io: 2026-12-04 00:20 UTC), Rust 1.100.1.
- CLI de Laravel 0.5.1 (`laravel new tienda --go` / `--rust`), Node 24, PostgreSQL 18.7.

## La app (igual en los dos)

Tablas `productos` (nombre, sku único, stock, precio decimal(10,2)) y `avisos`; un trabajo de cola `AvisarStockBajo`
(cola `database`, en Postgres). Rutas:

| ruta | qué hace |
|---|---|
| `GET /api/hola` | JSON fijo |
| `GET /api/productos/{producto}` | una fila con el ORM (route model binding), 404 si no existe |
| `POST /api/productos` | valida (required, max, unique contra la base, decimal(2), min 0) y crea → 201 o 422 |
| `POST /api/productos/{producto}/avisar` | encola el trabajo → 200 |

Las dos responden byte por byte lo mismo (ver SALIDA-crear.md, sección 7).

## Archivos

| archivo | qué es |
|---|---|
| `constructor/Dockerfile` | `gl-lgr-constructor:1`: rust:1.100.1-trixie + Go 1.27.4 + Node 24 + git/psql/jq + CLI de Laravel |
| `app-go.sh`, `app-rust.sh` | escriben la app encima del esqueleto de `laravel new` |
| `crear.sh`, `crear-correr.sh` | crean las dos apps, cuentan líneas, migran, compilan y las prueban → `SALIDA-crear.md` |
| `app-go/`, `app-rust/` | las apps resultantes (sin node_modules ni target), contexto de las imágenes |
| `go.Dockerfile`, `rust.Dockerfile` | imágenes de producción (`gl-lgr-go:1`, `gl-lgr-rust:1`), como dicen las guías de despliegue |
| `carga/` | cliente de carga en Go (GET/POST, código esperado, cuerpo con `{n}`/`{id}`) → `gl-lgr-carga:1` |
| `../../investigacion/pruebas_lgr.py` | el banco → `SALIDA-corrida-N.md` (toma el candado `_logs/banco.lock`) |
| `fuentes.sh` | estrellas, commits, contribuidores y versiones (gh, proxy.golang.org, crates.io) → `SALIDA-fuentes.md` |

## Cómo se mide

Cada app y cada worker: `--cpuset-cpus 0-1 --memory 1g`, pool de 16 conexiones. Postgres 18.7 en las CPU 8-11 (2 GiB), una
base por framework (`tienda_go`, `tienda_rs`), migrada por su propio binario y sembrada con los mismos 10.000 productos. El
cliente en otro contenedor, CPU 4-7, 32 conexiones con keep-alive. 2.000 peticiones de calentamiento por ruta; 3 vueltas
(50.000 en las de lectura y el 422, 20.000 en las que escriben), mediana. La cola: `queue:work --stop-when-empty
--concurrency=4` vacía los 20.000 trabajos de cada vuelta; al final una vez con `--concurrency=1`. Compilar: 4 CPU, en
limpio y tras cambiar una línea del handler. Antes de medir se comprueba que las dos responden lo mismo; al terminar, que
las dos bases quedaron iguales (productos, avisos, jobs vacía, failed_jobs vacía). Corrida 1: Go → Rust; corrida 2: Rust → Go.

    python investigacion/pruebas_lgr.py 1
    python investigacion/pruebas_lgr.py 2

## Ruido conocido

- Crear, Go, corrida 1, vuelta 2: 2.402 req/s con p99 de 64,7 ms (las otras dos vueltas, ~8.550). Por eso la mediana.
- El arranque de Go (288 ms en la corrida 1) varía entre corridas; los dos arrancan en menos de 0,3 s.
- Ninguno llenó las 2 CPU en las rutas que leen: mira también la CPU por cada 10.000 peticiones.

## Docker (todo con el prefijo `gl-lgr-`)

Imágenes `gl-lgr-constructor:1`, `gl-lgr-go:1`, `gl-lgr-rust:1`, `gl-lgr-carga:1`; volúmenes `gl-lgr-cargo-registro` y
`gl-lgr-go-mod`; red `gl-lgr` (10.231.78.0/24). Se borran por nombre al terminar; no hay prune.
