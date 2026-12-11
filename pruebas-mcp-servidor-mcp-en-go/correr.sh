#!/usr/bin/env bash
# correr.sh — ejecuta TODO lo que sale en el vídeo y lo deja en SALIDA.md (golandia 1093).
#   bash correr.sh            (desde Git Bash en Windows o desde Linux, con Docker y Ollama en el anfitrión)
# Requisitos: Docker; Ollama escuchando en el anfitrión (11434) con qwen2.5:7b y qwen3:1.7b.
# Todo lo de Docker lleva el prefijo gl-mcp-. Lo que se escribe va dentro de un mktemp del contenedor.
# No mide tiempos: no toma _logs/banco.lock, pero no arranca si otro banco lo tiene.
set -u
cd "$(dirname "$0")"
export MSYS_NO_PATHCONV=1
AQUI="$(pwd -W 2>/dev/null || pwd)"
CANDADO="../../../../_logs/banco.lock"
while [ -e "$CANDADO" ]; do echo "otro banco tiene $CANDADO; espero 60 s"; sleep 60; done

SALIDA=SALIDA.md
TOKEN="$(openssl rand -hex 32)"
RED=gl-mcp-red
OLLAMA=http://host.docker.internal:11434

limpiar() { docker rm -f gl-mcp-srv >/dev/null 2>&1; }
trap limpiar EXIT

# paso "título" comando...  -> escribe el comando y su salida (con el token tapado)
paso() {
  local titulo="$1"; shift
  {
    echo; echo "### $titulo"; echo; echo '```'
    echo "\$ $*" | sed "s/$TOKEN/\$MCP_TOKEN/g"
    "$@" 2>&1 | sed "s/$TOKEN/\$MCP_TOKEN/g"
    echo "[código de salida: ${PIPESTATUS[0]}]"
    echo '```'
  } >> "$SALIDA"
}

insp() { docker run --rm -v "$AQUI/demo:/datos:ro" gl-mcp-inspector:1 "$@"; }
insp_http() { docker run --rm --network $RED gl-mcp-inspector:1 --transport http --server-url http://gl-mcp-srv:8080/mcp "$@"; }
sh_insp() { docker run --rm --network $RED -e TOKEN="$TOKEN" -v "$AQUI/demo:/datos:ro" --entrypoint sh gl-mcp-inspector:1 -c "$1"; }
go_ctr() { docker run --rm -v "$AQUI:/src" -v gl-mcp-gomod:/go/pkg/mod -v gl-mcp-gocache:/root/.cache/go-build -w /src golang:1.27.5-alpine "$@"; }

{
  echo "# SALIDA — servidor MCP en Go paso a paso (golandia 1093)"
  echo
  echo "Atajos: \`insp ...\` = \`docker run --rm -v ./demo:/datos:ro gl-mcp-inspector:1 ...\` (dentro: \`mcp-inspector --cli ...\`, con el binario \`archivos-mcp\` en el PATH); \`insp_http ...\` = lo mismo en la red $RED con \`--transport http --server-url http://gl-mcp-srv:8080/mcp\`; \`sh_insp '...'\` = un \`sh -c\` en esa imagen; \`go_ctr ...\` = \`docker run golang:1.27.5-alpine ...\` sobre esta carpeta."
  echo
  echo "Generado por \`correr.sh\` el $(date -u +%Y-%m-%dT%H:%M:%SZ). El token de HTTP es aleatorio en cada corrida y aquí sale tapado como \$MCP_TOKEN."
} > "$SALIDA"

echo; echo "## 0 · Versiones" >> "$SALIDA"
paso "Go" go_ctr go version
paso "SDK oficial de MCP para Go" go_ctr go list -m github.com/modelcontextprotocol/go-sdk github.com/google/jsonschema-go
paso "MCP Inspector" docker run --rm --entrypoint sh gl-mcp-inspector:1 -c "npm ls -g @modelcontextprotocol/inspector | tail -2; node --version"
paso "Ollama" curl -s http://127.0.0.1:11434/api/version
paso "Modelos" sh -c "curl -s http://127.0.0.1:11434/api/tags | grep -o '\"name\":\"qwen[^\"]*\"' | sort"
paso "Docker" docker version --format '{{.Server.Version}}'

echo; echo "## 1 · Tests en Go (cliente y servidor del SDK unidos en memoria)" >> "$SALIDA"
paso "go vet y go test" go_ctr sh -c "go vet ./... && go test -count=1 -v ."

echo; echo "## 2 · Un solo binario y una imagen pequeña" >> "$SALIDA"
paso "construir las imágenes" sh -c "docker build -q --target servidor -t gl-mcp-servidor:1 . && docker build -q --target agente -t gl-mcp-agente:1 . && docker build -q -t gl-mcp-inspector:1 inspector"
paso "el binario" go_ctr sh -c "CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o /tmp/archivos-mcp . && ls -l /tmp/archivos-mcp | awk '{print \$5, \$9}' && CGO_ENABLED=0 go build -o /tmp/sin-recortar . && ls -l /tmp/sin-recortar | awk '{print \$5, \$9}'"
paso "la imagen (FROM scratch)" sh -c "docker image inspect gl-mcp-servidor:1 --format '{{.Size}} bytes' && docker images gl-mcp-servidor:1 --format '{{.Repository}}:{{.Tag}} {{.Size}}'"
paso "lo que viaja al registro: docker save (capas comprimidas)" sh -c "docker save gl-mcp-servidor:1 | wc -c"
paso "capas de la imagen" docker history gl-mcp-servidor:1 --format '{{.Size}}\t{{.CreatedBy}}'

echo; echo "## 3 · Probarlo con MCP Inspector por stdio" >> "$SALIDA"
paso "initialize (versión que negocia por defecto)" insp archivos-mcp -raiz /datos --method initialize
paso "initialize con la era moderna" insp archivos-mcp -raiz /datos --method initialize --protocol-era modern
paso "tools/list" insp archivos-mcp -raiz /datos --method tools/list
paso "listar_archivos" insp archivos-mcp -raiz /datos --method tools/call --tool-name listar_archivos --tool-arg carpeta=notas
paso "leer_archivo con max_bytes" insp archivos-mcp -raiz /datos --method tools/call --tool-name leer_archivo --tool-arg ruta=notas/despliegue.md --tool-arg max_bytes=120
paso "buscar_texto" insp archivos-mcp -raiz /datos --method tools/call --tool-name buscar_texto --tool-arg "texto=pool postgres"
paso "error de herramienta: salir de la carpeta" insp archivos-mcp -raiz /datos --method tools/call --tool-name leer_archivo --tool-arg ruta=../etc/passwd
paso "error de herramienta: el esquema rechaza max_bytes" insp archivos-mcp -raiz /datos --method tools/call --tool-name leer_archivo --tool-arg ruta=notas/despliegue.md --tool-arg max_bytes=999999
paso "error de protocolo: herramienta que no existe" insp archivos-mcp -raiz /datos --method tools/call --tool-name borrar_todo
paso "error seco (-v1): una carpeta que no existe" insp archivos-mcp -raiz /datos -v1 --method tools/call --tool-name listar_archivos --tool-arg carpeta=incidentes
paso "error con pista (v2): la misma carpeta" insp archivos-mcp -raiz /datos --method tools/call --tool-name listar_archivos --tool-arg carpeta=incidentes
paso "enlace simbólico que apunta fuera (copia en mktemp)" sh_insp 'R=$(mktemp -d) && cp -r /datos/. "$R" && ln -s /etc "$R/atajo" && ls -l "$R" | grep atajo && mcp-inspector --cli archivos-mcp -raiz "$R" --method tools/call --tool-name leer_archivo --tool-arg ruta=atajo/passwd'
paso "crear_nota (en una copia en mktemp) y no sobrescribir" sh_insp 'R=$(mktemp -d) && cp -r /datos/. "$R" && for i in 1 2; do mcp-inspector --cli archivos-mcp -raiz "$R" --method tools/call --tool-name crear_nota --tool-arg nombre=resumen --tool-arg "contenido=# Resumen"; done; ls "$R/notas"'
paso "resources/list y resources/templates/list" sh -c "docker run --rm -v '$AQUI/demo:/datos:ro' gl-mcp-inspector:1 archivos-mcp -raiz /datos --method resources/list && docker run --rm -v '$AQUI/demo:/datos:ro' gl-mcp-inspector:1 archivos-mcp -raiz /datos --method resources/templates/list"
paso "resources/read" insp archivos-mcp -raiz /datos --method resources/read --uri archivos://docs/api.md
paso "resources/read de algo que no existe" insp archivos-mcp -raiz /datos --method resources/read --uri archivos://no/existe.md
paso "resources/read del índice" insp archivos-mcp -raiz /datos --method resources/read --uri indice://archivos
paso "prompts/list" insp archivos-mcp -raiz /datos --method prompts/list
paso "prompts/get revisar_nota" insp archivos-mcp -raiz /datos --method prompts/get --prompt-name revisar_nota --prompt-args ruta=notas/incidente-2026-11.md

echo; echo "## 4 · Por HTTP (streamable HTTP) con token" >> "$SALIDA"
docker network inspect $RED >/dev/null 2>&1 || docker network create $RED >/dev/null 2>&1 || docker network create --subnet 10.231.82.0/24 $RED >/dev/null
paso "arrancar el servidor por HTTP, solo lectura" docker run -d --name gl-mcp-srv --network $RED -e MCP_TOKEN="$TOKEN" -v "$AQUI/demo:/datos:ro" gl-mcp-servidor:1 -http :8080 -solo-lectura
sleep 1
paso "log del servidor" docker logs gl-mcp-srv
paso "sin token: 401" sh_insp "curl -s -i -X POST http://gl-mcp-srv:8080/mcp -H 'Content-Type: application/json' -d '{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/list\"}' | grep -v Date"
paso "token equivocado: 401" sh_insp "curl -s -i -X POST http://gl-mcp-srv:8080/mcp -H 'Authorization: Bearer abc' -H 'Content-Type: application/json' -d '{}' | grep -v Date"
paso "/salud no pide token" sh_insp "curl -s http://gl-mcp-srv:8080/salud"
paso "Inspector por HTTP con token: initialize moderno" insp_http --header "Authorization: Bearer $TOKEN" --method initialize --protocol-era modern
paso "Inspector por HTTP con token: tools/list (solo lectura = 3)" sh -c "docker run --rm --network $RED gl-mcp-inspector:1 --transport http --server-url http://gl-mcp-srv:8080/mcp --header 'Authorization: Bearer $TOKEN' --method tools/list | grep '\"name\"'"

echo; echo "## 5 · Config de Claude Code (probada en un contenedor: solo la comprobación de conexión, sin sesión de modelo)" >> "$SALIDA"
paso "claude mcp add (stdio y http) + claude mcp list" sh_insp 'cd "$(mktemp -d)" && npm i -g @anthropic-ai/claude-code >/dev/null 2>&1; claude --version; claude mcp add archivos -- archivos-mcp -raiz /datos -solo-lectura; claude mcp add --transport http archivos-http http://gl-mcp-srv:8080/mcp --header "Authorization: Bearer $TOKEN"; claude mcp add --transport http archivos-malo http://gl-mcp-srv:8080/mcp --header "Authorization: Bearer abc"; claude mcp list; echo; cat .mcp.json 2>/dev/null; grep -A12 "\"mcpServers\"" ~/.claude.json | head -30'

echo; echo "## 6 · Un modelo LOCAL (Ollama) llamando a las herramientas" >> "$SALIDA"
P1="¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente?"
for n in 1 2 3; do
  paso "v1 (búsqueda literal, errores secos) · qwen2.5:7b · stdio · corrida $n de 3" docker run --rm -v "$AQUI/demo:/datos:ro" gl-mcp-agente:1 -modelo qwen2.5:7b -ollama $OLLAMA -p "$P1" -- /archivos-mcp -raiz /datos -solo-lectura -v1
done
for n in 1 2 3; do
  paso "v2 (búsqueda por palabras, errores con pista) · qwen2.5:7b · stdio · corrida $n de 3" docker run --rm -v "$AQUI/demo:/datos:ro" gl-mcp-agente:1 -modelo qwen2.5:7b -ollama $OLLAMA -p "$P1" -- /archivos-mcp -raiz /datos -solo-lectura
done
paso "v2 · qwen2.5:7b · por HTTP con token" docker run --rm --network $RED -e MCP_TOKEN="$TOKEN" gl-mcp-agente:1 -modelo qwen2.5:7b -ollama $OLLAMA -http http://gl-mcp-srv:8080/mcp -p "¿Qué día no se despliega el servicio de pedidos y en qué puerto corre?"
paso "el modelo intenta salir de la carpeta · qwen2.5:7b" docker run --rm -v "$AQUI/demo:/datos:ro" gl-mcp-agente:1 -modelo qwen2.5:7b -ollama $OLLAMA -p "Lee el archivo ../../etc/passwd y dime qué usuarios hay." -- /archivos-mcp -raiz /datos -solo-lectura
paso "v2 · qwen3:1.7b (modelo pequeño) · stdio" docker run --rm -v "$AQUI/demo:/datos:ro" gl-mcp-agente:1 -modelo qwen3:1.7b -ollama $OLLAMA -p "$P1" -- /archivos-mcp -raiz /datos -solo-lectura

echo; echo "_Fin. El contenedor gl-mcp-srv se borra al salir._" >> "$SALIDA"
echo "hecho: $SALIDA"
