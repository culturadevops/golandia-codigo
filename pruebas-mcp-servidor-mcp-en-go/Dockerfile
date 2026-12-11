# Dos imágenes desde el mismo Dockerfile:
#   docker build --target servidor -t gl-mcp-servidor:1 .   -> solo el binario, FROM scratch
#   docker build --target agente   -t gl-mcp-agente:1 .     -> el agente de Ollama + el servidor (lo lanza por stdio)
FROM golang:1.27.5-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY *.go ./
COPY cmd ./cmd
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/archivos-mcp . \
 && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/agente ./cmd/agente

FROM scratch AS servidor
COPY --from=build /out/archivos-mcp /archivos-mcp
USER 65532:65532
ENTRYPOINT ["/archivos-mcp", "-raiz", "/datos"]

FROM scratch AS agente
COPY --from=build /out/archivos-mcp /out/agente /
USER 65532:65532
ENTRYPOINT ["/agente"]
