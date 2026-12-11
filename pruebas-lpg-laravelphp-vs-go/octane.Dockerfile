# gl-lpg-octane — la MISMA app de Laravel 13 servida por Octane 2.27 + FrankenPHP 1.14.1 (PHP 8.6.0), el «Laravel rápido»:
# la app se arranca una vez y queda en memoria. Mismo php.ini de producción, OPcache y JIT que la imagen de PHP-FPM.
# Se construye con: docker build --build-context fpm-conf=fpm -f octane.Dockerfile app-php
FROM gl-lpg-constructor-php:1 AS b
WORKDIR /srv
COPY . .
ARG DB=tienda_oct
RUN composer install --no-dev --no-interaction --optimize-autoloader --classmap-authoritative \
 && npm install --no-audit --no-fund && npm run build && rm -rf node_modules \
 && sed -i "s/^APP_ENV=.*/APP_ENV=production/; s/^APP_DEBUG=.*/APP_DEBUG=false/; s/^LOG_CHANNEL=.*/LOG_CHANNEL=stderr/; s/^LOG_LEVEL=.*/LOG_LEVEL=error/; s/^DB_DATABASE=.*/DB_DATABASE=$DB/; s#^APP_URL=.*#APP_URL=http://localhost:8000#" .env
FROM dunglas/frankenphp:1.14.1-php8.6-trixie
RUN install-php-extensions pdo_pgsql pcntl && cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"
COPY --from=fpm-conf opcache.ini /usr/local/etc/php/conf.d/zz-opcache.ini
WORKDIR /srv
COPY --from=b /srv /srv
RUN php artisan octane:install --server=frankenphp --no-interaction && php artisan optimize && php -v | head -1
EXPOSE 8000
ENTRYPOINT []
CMD ["php", "artisan", "octane:frankenphp", "--host=0.0.0.0", "--port=8000"]
