# Servidor MCP en Go, paso a paso — `archivos-mcp`

Código del vídeo de Golandia **«Cómo hacer un servidor MCP en Go paso a paso»** (2026-12). Un servidor MCP útil, no
un «hola mundo»: deja que un modelo lea, busque y (si lo permites) escriba notas en **una sola carpeta**, y de ahí no
sale. Hecho con el SDK oficial, [`github.com/modelcontextprotocol/go-sdk`](https://github.com/modelcontextprotocol/go-sdk).

El vídeo anterior, que explica **qué es MCP** con diagramas: https://youtu.be/4UxCZO8bsuE

Todo lo que sale en el vídeo sale de [`SALIDA.md`](SALIDA.md) (generado por `correr.sh`) y las versiones y citas,
de [`SALIDA-fuentes.md`](SALIDA-fuentes.md) (generado por `fuentes.sh`).

## Versiones (verificadas el 2026-12-11)

| qué | versión |
|---|---|
| Go | 1.27.5 (`golang:1.27.5-alpine`) |
| SDK oficial de MCP para Go | **v1.9.1** (7-dic-2026) |
| Especificación MCP | **2026-07-28** (la más nueva que negocia el SDK; también habla 2025-11-25 y anteriores) |
| MCP Inspector | 2.19.0 (CLI, Node 24) |
| Ollama | 0.40.21, modelos `qwen2.5:7b` y `qwen3:1.7b` |
| Claude Code (solo para probar la config) | 2.1.341 |

## Qué hace

| primitiva | nombre | qué |
|---|---|---|
| tool | `listar_archivos` | lista una carpeta (solo lectura) |
| tool | `leer_archivo` | lee texto UTF-8; `max_bytes` entre 1 y 65536 (el esquema lo impone) |
| tool | `buscar_texto` | líneas que contienen todas las palabras; `texto` de 2 a 200 caracteres |
| tool | `crear_nota` | crea `notas/<nombre>.md`, nombre `^[a-z0-9-]{1,40}$`, **nunca sobrescribe**; no existe con `-solo-lectura` |
| resource | `indice://archivos` | todos los archivos con su tamaño |
| resource template | `archivos://{+ruta}` | el contenido de un archivo |
| prompt | `resumir_carpeta` | pide un resumen usando las herramientas |
| prompt | `revisar_nota` | mete el archivo en el mensaje (recurso incrustado) y pide una revisión |

## Archivos

| archivo | qué es |
|---|---|
| `servidor.go` | el servidor: tipos de entrada y salida (de ellos sale el esquema JSON), herramientas, recursos, prompts y errores |
| `main.go` | flags, stdio o HTTP (streamable HTTP, sin estado) con token Bearer |
| `servidor_test.go` | 11 tests: 10 con el cliente del SDK conectado en memoria y 1 por HTTP con `httptest` |
| `cmd/agente/` | cliente del SDK + **Ollama**: el modelo local ve las herramientas y las llama |
| `Dockerfile` | multi-etapa: `servidor` (FROM scratch, solo el binario) y `agente` |
| `inspector/Dockerfile` | MCP Inspector 2.19.0 con el binario dentro, para probar por stdio |
| `demo/` | la carpeta de ejemplo que se le da al servidor |
| `correr.sh` | ejecuta todo lo del vídeo → `SALIDA.md` |
| `fuentes.sh` | versiones y citas de GitHub y go.dev → `SALIDA-fuentes.md` |

## Ejecutarlo

```bash
# stdio (lo lanza el cliente: Claude Code, el Inspector, tu agente)
go build -trimpath -ldflags="-s -w" -o archivos-mcp .
./archivos-mcp -raiz ./demo -solo-lectura

# HTTP, con token (32 caracteres o más)
MCP_TOKEN=$(openssl rand -hex 32) ./archivos-mcp -raiz ./demo -http 127.0.0.1:8080 -solo-lectura

# tests
go test -v .

# Docker
docker build --target servidor -t gl-mcp-servidor:1 .
docker run --rm -i -v "$PWD/demo:/datos:ro" gl-mcp-servidor:1 -solo-lectura

# Inspector (CLI) por stdio
npx @modelcontextprotocol/inspector@2.19.0 --cli ./archivos-mcp -raiz ./demo --method tools/list
```

En esta máquina (Windows con App Control) `go test` y `go run` se ejecutan dentro de Docker; ver `correr.sh`.

## Conectarlo a Claude Code

Probado con `claude mcp list` (2.1.341) dentro de un contenedor: los dos salen `✔ Connected`. Solo se probó la
conexión, no una sesión con el modelo.

```bash
claude mcp add archivos -- /ruta/a/archivos-mcp -raiz /ruta/a/tu/carpeta -solo-lectura
claude mcp add --transport http archivos-http http://127.0.0.1:8080/mcp --header "Authorization: Bearer $MCP_TOKEN"
claude mcp list
```

Con un token equivocado, `claude mcp list` dice: `✘ Failed to connect — Server rejected the configured Authorization header (HTTP 401)`.

## Seguridad básica

1. **No salir de la carpeta.** Primera línea: `filepath.IsLocal` rechaza `../` y rutas absolutas con un mensaje claro.
   Segunda: todo pasa por `os.OpenRoot`, que también para los enlaces simbólicos que apuntan fuera
   (`openat atajo/passwd: path escapes from parent`).
2. **Validar entradas con el esquema.** Límites (`minLength`, `maximum`, `pattern`) en el esquema JSON: el SDK rechaza
   la llamada antes de entrar al handler, y el modelo recibe el porqué.
3. **No exponer lo que no hace falta.** `-solo-lectura` no registra `crear_nota`; la carpeta se monta `:ro` en Docker;
   la imagen corre como usuario 65532.
4. **Por HTTP, token.** `auth.RequireBearerToken` del SDK; comparación en tiempo constante; sin token o con uno malo,
   401. Escucha en `127.0.0.1` salvo que lo pongas detrás de un proxy con TLS.
5. **En stdio, nada a stdout** que no sea el protocolo: los logs van a stderr.

## Lo que salió (ver SALIDA.md)

- Binario: 9.171.104 bytes con `-trimpath -ldflags="-s -w"` (13.511.991 sin recortar). Imagen FROM scratch: una
  capa de 9,18 MB; comprimida (lo que viaja al registro), 3,75 MB.
- El modelo local (qwen2.5:7b, temperatura 0): con la primera versión de `buscar_texto` (texto literal) y errores
  secos, 0 de 3 respuestas; con búsqueda por palabras y errores que dicen qué hay en la carpeta, 3 de 3.
- qwen3:1.7b no llamó a ninguna herramienta.
- Pedirle al modelo `../../etc/passwd`: el servidor lo rechaza y el modelo lo explica.

## Alternativa

[`mark3labs/mcp-go`](https://github.com/mark3labs/mcp-go) (MIT, v1.9.0, más estrellas que el oficial): su README
declara la especificación 2025-11-25. El SDK oficial ya negocia la 2026-07-28.
