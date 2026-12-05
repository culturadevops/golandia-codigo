# gl-clg-constructor — Curso de Laravel Go (golandia, miembros).
# Lo que pide la guía de instalación oficial: Go 1.27 o superior, Node LTS y Git. Más curl y el cliente de PostgreSQL
# para enseñar las tablas. El CLI de Laravel se instala con el instalador oficial y se fija su versión.
FROM golang:1.27.4
COPY --from=node:24-trixie /usr/local/bin/ /usr/local/bin/
COPY --from=node:24-trixie /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
RUN apt-get update && apt-get install -y --no-install-recommends xz-utils git curl ca-certificates postgresql-client jq \
    && rm -rf /var/lib/apt/lists/*
ENV LARAVEL_CLI_NO_MODIFY_PATH=1 LARAVEL_CLI_DISABLE_UPDATE=1 PATH=/root/.laravel/bin:$PATH
# El cliente de Docker (sin el demonio): la parte 6 construye la imagen de la app por el socket del anfitrión.
COPY --from=docker:29-cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=docker:29-cli /usr/local/libexec/docker/cli-plugins/docker-buildx /usr/local/libexec/docker/cli-plugins/docker-buildx
RUN curl -fsSL https://laravel.com/install.sh | sh && laravel --version
