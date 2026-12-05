# Go y Rust juntos: cgo, FFI y WebAssembly — curso para miembros de Golandia (4 partes)

Código de estos vídeos del canal Golandia:

- [Go y Rust juntos parte 1 de 4: llamar a Rust desde Go con cgo y FFI](https://youtu.be/YUs84u5cg_w) (miembros)
- [Go y Rust juntos parte 2 de 4: Rust a WebAssembly, ejecutado desde Go con wazero](https://youtu.be/sYR9y8tGIOk) (miembros)
- [Go y Rust juntos parte 3 de 4: lo que cuesta cruzar la frontera, medido](https://youtu.be/O1ZOISQLCFM) (miembros)
- [Go y Rust juntos parte 4 de 4: cuándo sí y cuándo no](https://youtu.be/BLZUuptGA3I) (miembros)

> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/YUs84u5cg_w**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/sYR9y8tGIOk**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/O1ZOISQLCFM**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/BLZUuptGA3I**

---

Una biblioteca de Rust, **texto** (`texto/`), llamada desde Go por dos caminos: cgo (código de máquina enlazado) y
WebAssembly (ejecutado por wazero, sin cgo). Y lo que cuesta cada uno, medido.

| Parte | Tema | Carpeta |
|---|---|---|
| 1 | Rust desde Go con cgo y FFI: cbindgen, memoria, pánicos, el binario | `parte1/` |
| 2 | Rust a WebAssembly, desde Go con wazero; un programa WASI | `parte2/` |
| 3 | Lo que cuesta cruzar la frontera, medido (go test -bench, dos corridas) | `parte3/` |
| 4 | Cuándo sí y cuándo no: compilación cruzada, hilos bloqueados, tiempo de compilar | `parte4/` |

## Cómo se corre

Solo hace falta Docker y Python 3.10+. Rust 1.99.1 (con los targets wasm32-unknown-unknown y wasm32-wasip1) y
Go 1.27.4 van juntos en `gl-crg-constructor:1` (docker/Dockerfile). cbindgen se instala solo, una vez, en el volumen.

    python ejecutar_todo.py                    # todo; reescribe SALIDA.md
    python ejecutar_todo.py parte3             # solo esa parte, por pantalla
    python ejecutar_todo.py parte3 --guardar   # solo esa parte, y actualiza sus secciones de SALIDA.md

En Windows, si la consola no es UTF-8: `PYTHONIOENCODING=utf-8 python ejecutar_todo.py ...`.
La parte 3 mide: el script toma el candado `_logs/banco.lock` (en la raíz del repo) si existe esa carpeta.

Un tropiezo que el curso enseña: la `libtexto.a` que sale de cargo trae secciones `.llvmbc` (bitcode de LLVM de la
biblioteca estándar) y `go build` la rechaza («disallowed LTO section»); `comun.sh` las quita con objcopy.

## Lo que deja en Docker

- imagen `gl-crg-constructor:1` y volumen `gl-crg-cache` (compartidos con los otros dos cursos de la serie)

Para limpiar: `docker volume rm gl-crg-cache` y `docker rmi gl-crg-constructor:1`.
