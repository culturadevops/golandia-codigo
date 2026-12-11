# gl-lgr-constructor — golandia 1087, «Laravel Go vs Laravel Rust». UN solo constructor para los dos, con lo que pide la guía
# de instalación de cada uno: Go 1.27+ (Laravel Go), Rust 1.95+ (Laravel Rust), Node LTS y Git. Más psql y jq para las pruebas.
# El CLI de Laravel se instala con el instalador oficial (laravel.com/install.sh) y sirve para los dos (`--go` / `--rust`).
FROM rust:1.100.1-trixie
COPY --from=golang:1.27.4 /usr/local/go /usr/local/go
COPY --from=node:24-trixie /usr/local/bin/ /usr/local/bin/
COPY --from=node:24-trixie /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
RUN apt-get update && apt-get install -y --no-install-recommends xz-utils git curl ca-certificates postgresql-client jq \
    && rm -rf /var/lib/apt/lists/*
ENV GOPATH=/go PATH=/usr/local/go/bin:/go/bin:/root/.laravel/bin:$PATH \
    LARAVEL_CLI_NO_MODIFY_PATH=1 LARAVEL_CLI_DISABLE_UPDATE=1
RUN curl -fsSL https://laravel.com/install.sh | sh && laravel --version && go version && rustc --version && node --version
