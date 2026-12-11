# ¿Qué saca REA de tu binario de Go? — banco del vídeo 1088 (golandia, 2026-12-08)

Banco reproducible del vídeo. Todo lo que sale en pantalla está en `SALIDA.md` (ejecutado con
`banco.sh`) y en `SALIDA-fuentes.md` (datos del repositorio y de las versiones).

**Ética:** solo se analizan binarios PROPIOS, compilados aquí mismo. REA pide lo mismo en su
DISCLAIMER: software tuyo o que estés autorizado a examinar.

## Qué hay

| archivo | qué es |
|---|---|
| `app/` | el programa de prueba: un servidor HTTP de precios con una clave **de mentira** (`claveAdmin`), una URL interna (`urlPagos`) y una regla de cupones en `internal/cupones` |
| `Dockerfile` | imagen `gl-rea-banco`: Go 1.27.5, garble v0.18.0, REA (rea-agents 7.0.0), Ghidra 12.2 + JDK 25, Rizin 0.9.1, redress v1.2.105, GoReSym v3.4.1, gdb |
| `compilar.sh` | compila el MISMO programa de cuatro maneras |
| `banco.sh` | el banco completo; su salida es `SALIDA.md` |
| `banco-extra.sh` | complemento: GoReSym, Rizin crudo, la regla en ensamblador del binario `-s -w` y el volcado de memoria bueno; su salida es `SALIDA-extra.md` |
| `preguntar_ollama.mjs` | le pasa el pseudocódigo de REA+Ghidra a un modelo LOCAL (qwen2.5-coder:7b en Ollama del anfitrión) |
| `evidencia/` | la evidencia JSON de REA (`dec-*.json`) y el pseudocódigo (`dec-*.c`) de cada binario |
| `bin/` | los cuatro binarios (se regeneran con `compilar.sh`) |

## Cómo se ejecuta

```bash
docker build -t gl-rea-banco .
docker run --rm --cap-add=SYS_PTRACE --add-host=host.docker.internal:host-gateway \
  -v gl-rea-gocache:/root/.cache -v "$PWD:/banco" gl-rea-banco bash /banco/banco.sh > SALIDA.md
```

`--cap-add=SYS_PTRACE` solo hace falta para el paso 4 (`gcore` del servidor ofuscado, dentro del
contenedor). Ollama tiene que estar escuchando en el anfitrión (11434) con `qwen2.5-coder:7b`.
Cada consulta de REA con Ghidra importa el binario de cero: ~1,5-3 min por llamada.

## Los cuatro modos

| binario | cómo |
|---|---|
| `tienda-normal` | `go build` |
| `tienda-sw-trimpath` | `go build -ldflags="-s -w" -trimpath` |
| `tienda-garble` | `garble build` |
| `tienda-garble-max` | `garble -literals -tiny build` |

## Gotchas que costaron tiempo

- **GoReSym 3.4.1 no lee Go 1.27**: `no valid pclntab found` en los cuatro. redress sí.
- **Ghidra 12.2 no puso nombres a las funciones de los binarios sin símbolos** (`-s -w`, garble):
  0 procedimientos `main.*`. En el normal sí (3). Para llegar al código hubo que buscar la cadena
  (`/zq cupon`), su referencia (`axt`) y el último prólogo de Go antes de ella
  (`49 3b 66 10` = `cmp rsp, [r14+0x10]`): así lo hace `entrada()` en `banco.sh`.
  Descompilar en mitad de una función no creada da `holds no disassembled code`.
- **garble interpreta como bandera suya cualquier argumento que contenga `-literals` o `-tiny`**,
  incluido el nombre del fichero de salida: por eso el binario se llama `tienda-garble-max`.
- `rea inspect-go-binary` solo saca cadenas que tienen una cabecera `(ptr, len)` en datos: la URL
  (una `var`) sí; la clave (una `const` comparada en el código) no.
- **El volcado de memoria de `SALIDA.md` §4 está contaminado**: `pgrep -f` (y luego `cd … && ./x &`) volcaba también
  el bash que lo lanzaba, cuya línea de órdenes contiene el propio patrón de grep. El bueno es `SALIDA-extra.md` §6.
- El modelo local (7B) leyó mal el pseudocódigo: es la razón de que el paso 5 compruebe la regla
  contra el programa en marcha.

## Limpieza (hecha el 2026-12-09)

Se borraron por nombre `gl-rea-banco` (imagen, 4,76 GB) y el volumen `gl-rea-gocache`. No hubo redes ni
contenedores con nombre que dejar. Las imágenes base (`eclipse-temurin:25-jdk-noble`, `node:24-bookworm-slim`)
no quedaron etiquetadas aparte: viven en la caché de BuildKit, que NO se ha tocado (sin prune). Para repetir el
banco, `docker build` vuelve a bajarlas.
