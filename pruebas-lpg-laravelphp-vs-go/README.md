# Laravel PHP contra Laravel Go: la misma app en los dos, medida (golandia 1090)

Banco del vídeo 1090 (pedido del dueño 2026-12-09). Es el gemelo del cd 1089 («Laravel PHP contra Laravel Rust»,
`canales/cultura-devops/recursos/pruebas-lpr-laravelphp-vs-rust`): la MISMA app «tienda» del banco de golandia 1087
(`pruebas-lgr-laravelgo-vs-rust`) escrita en Laravel PHP y en Laravel Go, medida en Docker en iguales condiciones y con el
mismo método. Laravel PHP se mide en DOS modos (PHP-FPM y Octane), para no comparar a Go solo contra el PHP lento.

## Versiones (verificadas el 2026-12-09 en sus fuentes oficiales; ver SALIDA-fuentes.md)

- **PHP 8.6.0** (php.net, 19-nov-2026). Imágenes `php:8.6.0-fpm-trixie` y `php:8.6.0-cli-trixie`.
- **Laravel Framework 13.46.0** (Packagist, 8-dic-2026), esqueleto `laravel/laravel` 13.11.0, **Octane 2.27.0**,
  **FrankenPHP 1.14.1** (`dunglas/frankenphp:1.14.1-php8.6-trixie`), Composer 2.11.3.
- **Laravel Go: go.laravel.com v0.3.0** (proxy.golang.org, 8-dic-2026 19:37 UTC; la última), **Go 1.27.5** (go.dev),
  CLI de Laravel 0.5.2 (`laravel new tienda --go`). El 1087 usó la v0.2.0: la app (`app-go.sh`) compiló SIN cambios en la
  v0.3.0 (SALIDA-cambios.md). El binario no tiene `--version`: `go.Dockerfile` deja `/srv/version.txt` con `go version -m`.
- Postgres 18.7, Node 24.

## Los tres servidores

| nombre | qué es | imagen |
|---|---|---|
| PHP-FPM + nginx | Laravel 13 con PHP-FPM (pm = static, 16 procesos) + nginx; OPcache sin revisar archivos y JIT tracing; `php artisan optimize`; conexiones persistentes de PDO | `gl-lpg-fpm:1` |
| Octane + FrankenPHP | la misma app con Octane (`octane:frankenphp`); mismo php.ini y OPcache/JIT | `gl-lpg-octane:1` |
| Laravel Go | `npm run build && go build -o app .`, como la guía de despliegue; pool de 16 conexiones | `gl-lpg-go:1` |

**PHP-FPM sin PDO persistente** (la configuración por defecto de Laravel: una conexión nueva a Postgres por petición):
`SALIDA-diagnostico-fpm.md` (`investigacion/diag_lpg_fpm.py`). Aquí leyó 347 y 378 req/s sin errores; con persistentes, 944 y
1.029 (×2,7). En el gemelo cd 1089, a ~460 req/s, el contenedor se quedó sin puertos efímeros y dio 500; aquí no se llegó a
ese ritmo. Se mide con `PDO::ATTR_PERSISTENT` (`DB_PERSISTENT=true`, solo en la imagen de FPM).

## La app (igual en los dos)

Tablas `productos` (nombre, sku único, stock, precio decimal(10,2)) y `avisos`; un trabajo de cola `AvisarStockBajo`
(cola `database`, en Postgres). Rutas `GET /api/hola`, `GET /api/productos/{producto}`, `POST /api/productos` (valida
required, max, unique contra la base, decimal:2, min 0 → 201 o 422) y `POST /api/productos/{producto}/avisar` (encola → 200).
Responden lo mismo (SALIDA-probar.md) salvo: las fechas (PHP con microsegundos `.000000Z`, Go sin ellos), el orden de las
claves del 201, el cuerpo del 404 (PHP `No query results for model [App\Models\Producto] 99999`, Go `Not Found`), el formato
del trabajo en la tabla `jobs` (PHP objeto serializado, Go JSON con el id) y la precisión de las columnas de fecha
(`timestamp(0)` en PHP, `timestamp(6)` en Go; SALIDA-crear.md).

## Archivos

| archivo | qué es |
|---|---|
| `constructor-php/`, `constructor-go/` | `gl-lpg-constructor-php:1` (PHP 8.6.0 + Composer + Node 24) y `gl-lpg-constructor-go:1` (Go 1.27.5 + Node 24 + CLI de Laravel) |
| `app-php.sh`, `app-go.sh` | escriben la app (PHP: la del cd 1089 con los generadores de artisan; Go: la del 1087, sin cambios) |
| `crear-correr.sh` → `crear-php.sh`, `crear-go.sh` | crean las dos apps, cuentan líneas, migran y listan rutas → `SALIDA-crear.md` |
| `app-php/`, `app-go/` | las apps resultantes (sin vendor ni node_modules), contexto de las imágenes |
| `fpm.Dockerfile` + `fpm/`, `octane.Dockerfile`, `go.Dockerfile` | imágenes de producción |
| `probar.sh` | las tres imágenes, las mismas peticiones y la cola → `SALIDA-probar.md` |
| `comandos.sh` | comandos y generadores en las imágenes → `SALIDA-comandos.md` |
| `carga/` | cliente de carga en Go (el de 1087/1089) → `gl-lpg-carga:1` |
| `../../investigacion/pruebas_lpg.py` | el banco → `SALIDA-corrida-N.md` (toma el candado `_logs/banco.lock`) |
| `../../investigacion/diag_lpg_fpm.py` | PHP-FPM sin y con PDO persistente → `SALIDA-diagnostico-fpm.md` |
| `../../investigacion/esperar_limpio_lpg.py` | espera una ventana sin carga ajena y repite las corridas (3 y 4) |
| `fuentes.sh`, `docs.sh`, `cambios.sh` | versiones, descargas, commits; temas de la documentación de Laravel Go; v0.2.0 → v0.3.0 |

## Cómo se mide (el método del cd 1089)

Cada servidor y cada worker: `--cpuset-cpus 0-1 --memory 1g`. Postgres 18.7 en las CPU 8-11 (2 GiB), una base por servidor
(`tienda_fpm`, `tienda_oct`, `tienda_go`), migrada por su propia app y sembrada con los mismos 10.000 productos. El cliente en
otro contenedor, CPU 4-7, 32 conexiones con keep-alive. 2.000 peticiones de calentamiento por ruta; 3 vueltas (50.000 en las de
lectura y el 422, 20.000 en las que escriben), mediana. La cola: 4 workers (PHP: 4 procesos `queue:work`; Go:
`--concurrency=4`) vacían los 20.000 trabajos de cada vuelta; al final una vez con 1. «Construir» con 4 CPU y cachés llenas:
PHP = `composer install --no-dev -o` + `artisan optimize`; Go = `go build` tras `go clean -cache`. Antes de medir se comprueba
que responden lo mismo; al terminar, que las tres bases quedaron iguales (72.000 productos, 72.000 avisos, 0 en cola, 0
fallidos: comprobado en las cuatro corridas). Corridas impares: FPM → Octane → Go; pares: al revés.

    MSYS_NO_PATHCONV=1 bash crear-correr.sh && MSYS_NO_PATHCONV=1 bash probar.sh && MSYS_NO_PATHCONV=1 bash comandos.sh
    python investigacion/diag_lpg_fpm.py
    python investigacion/pruebas_lpg.py 1
    python investigacion/pruebas_lpg.py 2
    python investigacion/esperar_limpio_lpg.py          # corridas 3 y 4
    python investigacion/agregar_lpg.py 1 2 3 4         # → SALIDA-resumen.md (lo que sale en el vídeo)

## Ruido conocido (léelo antes de citar un número)

- **La máquina estaba compartida.** Durante las dos corridas otra sesión compilaba y probaba un juego de Unity
  (`Carrera.exe` en bucles de 160 s y `Unity.exe`, ~6 núcleos): la CPU de Windows marcó 45-48 % (corrida 1) y 43-59 %
  (corrida 2), contra 5-21 % en el 1089. Ningún contenedor ajeno, ningún render. Le pegó a cada corrida en una parte
  distinta: en la 1 al PHP (FPM 942 lecturas/s contra 1.109 del 1089), en la 2 a Go (30.512 contra 41.740 de la 1).
- Por eso las proporciones varían: Go/Octane al leer un producto, 20× (corrida 1) y 13× (corrida 2).
- Remedio: `esperar_limpio_lpg.py` esperó 3 min tranquilos y repitió como corridas 3 (09:17) y 4 (09:42); la otra sesión
  volvió a los pocos minutos (`investigacion/log-lpg-ajenos.txt`: 103 de 141 y 47 de 124 muestras con Unity/Carrera vivos).
  **El vídeo usa `SALIDA-resumen.md` (`investigacion/agregar_lpg.py 1 2 3 4`): la mediana de las 4 corridas y su rango.**
  Leer un producto: FPM 976 (852-1.047), Octane 2.242 (2.059-2.450), Go 42.520 (30.512-45.055) → Go ×19 Octane, ×43,5 FPM.
- La cola la hace Postgres: varía entre corridas (4 workers: FPM 526-625, Octane 554-623, Go 794-855 trabajos/s).
- En las 4 corridas las tres bases terminaron iguales (72.000 productos, 72.000 avisos, 0 en cola, 0 fallidos).

## Docker (todo con el prefijo `gl-lpg-`)

Imágenes `gl-lpg-constructor-php:1`, `gl-lpg-constructor-go:1`, `gl-lpg-fpm:1`, `gl-lpg-octane:1`, `gl-lpg-go:1`,
`gl-lpg-carga:1`; volúmenes `gl-lpg-composer` y `gl-lpg-go-mod`; red `gl-lpg` (10.231.80.0/24). Imágenes base bajadas para
esto: php:8.6.0-cli-trixie, php:8.6.0-fpm-trixie, composer:2.11.3, node:24-trixie, dunglas/frankenphp:1.14.1-php8.6-trixie,
golang:1.27.5, debian:trixie-slim, postgres:18.7, curlimages/curl:8.17.0, busybox:1.37. Se borran por nombre al terminar; no
hay prune. `server-servidor` no se toca. Borrado hecho el 2026-12-09 ~10:15 (imágenes, volúmenes y red).
