FROM debian:trixie AS build
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl xz-utils gcc libc6-dev git && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL https://nim-lang.org/download/nim-2.4.2-linux_x64.tar.xz | tar -xJ -C /opt
ENV PATH=/opt/nim-2.4.2/bin:/root/.nimble/bin:$PATH
WORKDIR /src
COPY src /src
RUN nim c -d:release --hints:off -o:/servidor servidor.nim && strip /servidor && echo "asynchttpserver (stdlib)" > /versiones.txt
FROM debian:trixie-slim
COPY --from=build /servidor /servidor
EXPOSE 8080
ENTRYPOINT ["/servidor"]
