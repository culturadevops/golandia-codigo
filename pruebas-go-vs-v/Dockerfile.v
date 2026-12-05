# V 0.5.2 (la última versión publicada, 12-jul-2026): el binario oficial v_linux.zip de su página de versiones.
# (Con git clone --branch 0.5.2 + make, la compilación de V falló: SALIDA-compilar-v.md.) Servidor con veb, con -prod.
FROM debian:trixie-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends curl unzip make gcc libc6-dev ca-certificates  && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL -o /tmp/v.zip https://github.com/vlang/v/releases/download/0.5.2/v_linux.zip  && unzip -q /tmp/v.zip -d /opt && rm /tmp/v.zip && /opt/v/v symlink && v version
COPY src /src
RUN v -prod -o /servidor /src/servidor.v
FROM debian:trixie-slim
COPY --from=build /servidor /servidor
EXPOSE 8080
ENTRYPOINT ["/servidor"]
