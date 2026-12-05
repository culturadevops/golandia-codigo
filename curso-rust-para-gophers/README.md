# Rust para programadores de Go — curso para miembros de Golandia (8 partes)

Código de estos vídeos del canal Golandia:

- [Rust para programadores de Go parte 1 de 8: del recolector de basura al ownership](https://youtu.be/Rv_XgxPwtp0) (miembros)
- [Rust para programadores de Go parte 2 de 8: préstamos y lifetimes](https://youtu.be/ndQ8uj-XTWA) (miembros)
- [Rust para programadores de Go parte 3 de 8: de if err != nil a Result y ?](https://youtu.be/X8LT07rD3TI) (miembros)
- [Rust para programadores de Go parte 4 de 8: de interfaces a traits](https://youtu.be/TnQzelKtMX4) (miembros)
- [Rust para programadores de Go parte 5 de 8: genéricos en Go y en Rust](https://youtu.be/PAwJMbibu18) (miembros)
- [Rust para programadores de Go parte 6 de 8: de goroutines a async y Tokio](https://youtu.be/lirp-Vlfkx4) (miembros)
- [Rust para programadores de Go parte 7 de 8: de go mod y go test a Cargo y cargo test](https://youtu.be/XFKPCCXUS64) (miembros)
- [Rust para programadores de Go parte 8 de 8: proyecto final en los dos lenguajes](https://youtu.be/_AJiW21ss7I) (miembros)

> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/Rv_XgxPwtp0**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/ndQ8uj-XTWA**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/X8LT07rD3TI**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/TnQzelKtMX4**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/PAwJMbibu18**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/lirp-Vlfkx4**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/XFKPCCXUS64**
> **El vídeo de este código está disponible para los miembros del canal: https://youtu.be/_AJiW21ss7I**

---

Cada concepto de Rust parte de su equivalente en Go, con **el mismo programa en los dos lenguajes**, ejecutado.

| Parte | Tema | Carpeta |
|---|---|---|
| 1 | Recolector de basura ↔ ownership | `parte1/` |
| 2 | Préstamos y lifetimes | `parte2/` |
| 3 | `if err != nil` ↔ `Result` y `?` | `parte3/` |
| 4 | Interfaces ↔ traits | `parte4/` |
| 5 | Genéricos en los dos | `parte5/` |
| 6 | Goroutines ↔ async y Tokio | `parte6/` |
| 7 | `go mod` / `go test` ↔ Cargo / `cargo test` | `parte7/` |
| 8 | Proyecto final: `resumen`, el mismo analizador de logs en Go y en Rust | `parte8/` |

## Cómo se corre

Solo hace falta Docker y Python 3.10+. Rust 1.99.1 y Go 1.27.4 van juntos en la imagen `gl-crg-constructor:1`
(`docker/Dockerfile`), que se construye sola la primera vez.

    python ejecutar_todo.py                    # todas las lecciones; reescribe SALIDA.md
    python ejecutar_todo.py parte6             # solo esa parte, por pantalla
    python ejecutar_todo.py parte6 --guardar   # solo esa parte, y actualiza sus secciones de SALIDA.md

Cada lección es una carpeta `parteN/NN_tema/` con sus programas (`a_*.go`, `a_*.rs`...) y un `demo.sh` que los
compila y los corre. Los errores de compilación son a propósito: cada lección enseña qué dice el compilador.
Las versiones de las dependencias (tokio, anyhow, thiserror...) están fijadas en el `Cargo.lock` de cada lección
(`bash fijar_versiones.sh` dentro del contenedor genera los que falten).

`SALIDA.md` es la salida literal de la última ejecución de cada lección. `revisar_builder.py` comprueba que cada
línea de terminal de los vídeos sale de ahí.

## Lo que deja en Docker

- imagen `gl-crg-constructor:1` (sobre `rust:1.99.1-trixie`, con Go copiado de `golang:1.27.4`)
- volumen `gl-crg-cache` (crates, módulos de Go y compilaciones)

Para limpiar: `docker volume rm gl-crg-cache` y `docker rmi gl-crg-constructor:1`.

## Las mediciones

Las lecciones 1/05, 6/03 y 8/01 miden tiempo y memoria con `/usr/bin/time`, dos corridas, en un contenedor con
`--cpus 4 --memory 6g`. Son ilustrativas: comparan los dos lenguajes en la misma máquina y en el mismo momento.
