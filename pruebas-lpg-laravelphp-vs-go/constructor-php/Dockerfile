# gl-lpg-constructor-php — golandia 1090. Lo que pide la guía de instalación de Laravel 13: PHP 8.3+ (aquí 8.6.0, la
# última de php.net), Composer, Node y npm. Más psql, jq y git para las pruebas. Extensiones: pdo_pgsql (Postgres), zip, pcntl.
FROM php:8.6.0-cli-trixie
COPY --from=composer:2.11.3 /usr/bin/composer /usr/bin/composer
COPY --from=node:24-trixie /usr/local/bin/ /usr/local/bin/
COPY --from=node:24-trixie /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
RUN apt-get update && apt-get install -y --no-install-recommends git unzip libpq-dev libzip-dev postgresql-client jq curl \
    && docker-php-ext-install pdo_pgsql zip pcntl && rm -rf /var/lib/apt/lists/*
RUN php -v && composer --version && node --version
