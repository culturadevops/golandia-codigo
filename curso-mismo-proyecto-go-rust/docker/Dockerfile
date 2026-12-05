# gl-crg-constructor:1 — la misma imagen de los tres cursos de Rust para gophers (golandia, miembros).
# Rust 1.99.1 (imagen oficial) + Go 1.27.4 (copiado de la imagen oficial de Go) en el mismo contenedor,
# para correr el mismo programa en los dos lenguajes, uno al lado del otro.
FROM golang:1.27.4 AS go
FROM rust:1.99.1-trixie
COPY --from=go /usr/local/go /usr/local/go
ENV PATH=/usr/local/go/bin:/root/go/bin:$PATH \
    CARGO_TERM_COLOR=never \
    CARGO_INCREMENTAL=0 \
    GOTOOLCHAIN=local \
    GOFLAGS=-buildvcs=false
RUN rustup component add clippy rustfmt \
 && rustup target add wasm32-unknown-unknown wasm32-wasip1 x86_64-unknown-linux-musl \
 && apt-get update && apt-get install -y --no-install-recommends time jq redis-tools \
 && rm -rf /var/lib/apt/lists/*
