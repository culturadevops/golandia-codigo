# Banco del vídeo «¿Qué saca REA de tu binario de Go?» (golandia, 2026-12-08)
# Todo lo que se ejecuta en el vídeo sale de esta imagen: gl-rea-banco
FROM eclipse-temurin:25-jdk-noble

ARG GO_VERSION=1.27.5
ARG GARBLE_VERSION=v0.18.0
ARG REA_VERSION=7.0.0
ARG GHIDRA_ZIP=ghidra_12.2_PUBLIC_20261016.zip
ARG RIZIN_VERSION=v0.9.1
ARG GORESYM_VERSION=v3.4.1
ARG REDRESS_VERSION=v1.2.105

RUN apt-get update && apt-get install -y --no-install-recommends \
      curl ca-certificates unzip xz-utils binutils jq file git procps gdb \
    && rm -rf /var/lib/apt/lists/*

# Node 24 para REA (rea-agents exige ^24.22.1)
COPY --from=node:24-bookworm-slim /usr/local/bin/node /usr/local/bin/node
COPY --from=node:24-bookworm-slim /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
 && node --version

# Go
RUN curl -fsSL https://go.dev/dl/go${GO_VERSION}.linux-amd64.tar.gz | tar -C /usr/local -xz
ENV PATH=/usr/local/go/bin:/root/go/bin:$PATH
RUN go install mvdan.cc/garble@${GARBLE_VERSION} \
 && go install github.com/goretk/redress@${REDRESS_VERSION}

# REA (paquete npm oficial)
RUN npm install -g rea-agents@${REA_VERSION} && rea --version

# Ghidra 12.2 (proveedor de REA para descompilar)
RUN curl -fsSL -o /tmp/g.zip https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.2_build/${GHIDRA_ZIP} \
 && unzip -q /tmp/g.zip -d /opt && rm /tmp/g.zip && mv /opt/ghidra_12.2_PUBLIC /opt/ghidra
ENV GHIDRA_INSTALL_DIR=/opt/ghidra

# Rizin y GoReSym
RUN curl -fsSL https://github.com/rizinorg/rizin/releases/download/${RIZIN_VERSION}/rizin-${RIZIN_VERSION}-static-x86_64.tar.xz \
      | tar -C /opt -xJ
RUN curl -fsSL -o /tmp/r.zip https://github.com/mandiant/GoReSym/releases/download/${GORESYM_VERSION}/GoReSym-linux.zip \
 && unzip -q /tmp/r.zip -d /opt/goresym && rm /tmp/r.zip \
 && chmod +x /opt/goresym/GoReSym* && ln -s /opt/goresym/GoReSym /usr/local/bin/GoReSym || true

ENV PATH=/opt/bin:$PATH
WORKDIR /banco
