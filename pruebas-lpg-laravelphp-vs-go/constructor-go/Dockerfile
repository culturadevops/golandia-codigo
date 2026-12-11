# gl-lpg-constructor-go — golandia 1090, «Laravel PHP contra Laravel Go». Lo que pide la guía de instalación de Laravel Go:
# Go 1.27+ (aquí 1.27.5, la última de go.dev), Node LTS y Git, más el CLI oficial de Laravel (laravel.com/install.sh).
# Más psql y jq para las pruebas. (El constructor de golandia 1087 sin Rust.)
FROM golang:1.27.5
COPY --from=node:24-trixie /usr/local/bin/ /usr/local/bin/
COPY --from=node:24-trixie /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
RUN apt-get update && apt-get install -y --no-install-recommends xz-utils git curl ca-certificates postgresql-client jq \
    && rm -rf /var/lib/apt/lists/*
ENV PATH=/root/.laravel/bin:$PATH LARAVEL_CLI_NO_MODIFY_PATH=1 LARAVEL_CLI_DISABLE_UPDATE=1
RUN curl -fsSL https://laravel.com/install.sh | sh && laravel --version && go version && node --version
