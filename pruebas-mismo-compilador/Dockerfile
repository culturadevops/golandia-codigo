# Banco del vídeo «mismo compilador, dos resultados» (golandia).
# GCC 16.2.0 de la imagen oficial gcc (trae gcc, g++ y gccgo) + clang del repositorio de Debian 13
# + el Go oficial (golang:1.27.4) copiado a /usr/local/go-gc para no pisar el «go» de gccgo.
FROM golang:1.27.4 AS go
FROM gcc:16.2.0
RUN apt-get update && apt-get install -y --no-install-recommends clang strace && rm -rf /var/lib/apt/lists/*
COPY --from=go /usr/local/go /usr/local/go-gc
ENV GOCACHE=/tmp/gocache GOTOOLCHAIN=local
WORKDIR /banco
