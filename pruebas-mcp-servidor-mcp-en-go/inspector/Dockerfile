# MCP Inspector (CLI) fijado a una versión, con el binario del servidor dentro para probarlo por stdio.
FROM gl-mcp-servidor:1 AS servidor
FROM node:24-alpine
RUN apk add --no-cache curl && npm install -g @modelcontextprotocol/inspector@2.19.0 && npm cache clean --force
COPY --from=servidor /archivos-mcp /usr/local/bin/archivos-mcp
ENTRYPOINT ["mcp-inspector", "--cli"]
