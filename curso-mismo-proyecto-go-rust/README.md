# El mismo proyecto en Go y en Rust — curso para miembros de Golandia (5 partes)

Código de estos vídeos del canal Golandia:

- [El mismo proyecto en Go y en Rust parte 1 de 5: una CLI](https://youtu.be/su_zKjvYcKM) (miembros)
- [El mismo proyecto en Go y en Rust parte 2 de 5: una API HTTP](https://youtu.be/YXUit5LvxGU) (miembros)
- [El mismo proyecto en Go y en Rust parte 3 de 5: un worker que procesa una cola](https://youtu.be/ls0Od_gNkYs) (miembros)
- [El mismo proyecto en Go y en Rust parte 4 de 5: binario e imagen Docker](https://youtu.be/2jNZo0Of-U4) (miembros)
- [El mismo proyecto en Go y en Rust parte 5 de 5: medir los dos](https://youtu.be/8M1xSoOmlBA) (miembros)

> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/su_zKjvYcKM**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/YXUit5LvxGU**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/ls0Od_gNkYs**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/2jNZo0Of-U4**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/8M1xSoOmlBA**

---

La misma herramienta, **corto** (un acortador de enlaces), construida paso a paso en Go y en Rust. En cada paso los
dos programas tienen que hacer exactamente lo mismo: se comprueba con `diff` y con `sha256sum`.

| Parte | Qué se construye | Carpeta |
|---|---|---|
| 1 | La CLI: agregar, listar, abrir (std contra clap, serde) | `parte1/` |
| 2 | La API HTTP (net/http contra axum) | `parte2/` |
| 3 | Redis como almacén y cola, y el worker (go-redis contra el crate redis) | `parte3/` |
| 4 | Binario estático e imagen desde scratch | `parte4/` |
| 5 | Medir los dos (método de los bancos del canal) y por qué perdió Rust | `parte5/` |

Cada parte trae el proyecto completo hasta ese punto en `parteN/proyecto/{go,rust}`.

## Cómo se corre

Solo hace falta Docker y Python 3.10+.

    python ejecutar_todo.py                    # todo; reescribe SALIDA.md
    python ejecutar_todo.py parte3             # solo esa parte, por pantalla
    python ejecutar_todo.py parte5 --guardar   # solo esa parte, y actualiza sus secciones de SALIDA.md

Las lecciones `demo.sh` (partes 1-3) corren dentro de `gl-crg-constructor:1` con Redis (`redis:8.8.4`) en otro
contenedor; las `demo.py` (partes 4-5) corren en tu máquina y manejan Docker. La parte 5 mide: mientras corre toma
el candado `_logs/banco.lock` (en la raíz del repo) (si existe esa carpeta) para no medir a la vez que otra cosa.

## Lo que deja en Docker (todo con prefijo gl-crg-)

- imagen `gl-crg-constructor:1`, volumen `gl-crg-cache`, red `gl-crg` (10.90.33.0/24)
- imágenes `gl-crg-corto-go:1`, `gl-crg-corto-rs:1` (parte 4) y `gl-crg-corto-go:5`, `gl-crg-corto-rs:5` (parte 5)
- las ingenuas de la parte 4 se borran solas; los contenedores van con `--rm`

Para limpiar, por nombre: `docker rmi gl-crg-corto-go:1 gl-crg-corto-rs:1 gl-crg-corto-go:5 gl-crg-corto-rs:5`,
`docker network rm gl-crg`, `docker volume rm gl-crg-cache`.
