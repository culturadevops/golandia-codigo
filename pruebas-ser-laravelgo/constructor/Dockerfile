# gl-ser-lg-constructor — golandia, Laravel Go. Lo que pide la guía de instalación: Go 1.27+, Node LTS y Git.
FROM golang:1.27
COPY --from=node:24-trixie /usr/local/bin/ /usr/local/bin/
COPY --from=node:24-trixie /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
RUN apt-get update && apt-get install -y --no-install-recommends xz-utils git curl ca-certificates postgresql-client && rm -rf /var/lib/apt/lists/*
