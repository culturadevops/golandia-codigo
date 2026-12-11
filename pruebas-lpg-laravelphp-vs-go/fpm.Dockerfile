# gl-lpg-fpm — Laravel 13 en PHP 8.6.0 con PHP-FPM + nginx, como lo despliega la mayoría: composer install --no-dev con el
# autoloader optimizado, npm run build, php artisan optimize, OPcache sin revisar archivos y JIT tracing. Contexto: app-php/.
# Con conexiones persistentes de PDO (DB_PERSISTENT=true): sin ellas, a ~460 req/s se acaban los puertos (SALIDA-diagnostico-fpm.md).
# Se construye con: docker build --build-context fpm-conf=fpm -f fpm.Dockerfile app-php
FROM gl-lpg-constructor-php:1 AS b
WORKDIR /srv
COPY . .
ARG DB=tienda_fpm
RUN composer install --no-dev --no-interaction --optimize-autoloader --classmap-authoritative \
 && npm install --no-audit --no-fund && npm run build && rm -rf node_modules \
 && sed -i "s/^APP_ENV=.*/APP_ENV=production/; s/^APP_DEBUG=.*/APP_DEBUG=false/; s/^LOG_CHANNEL=.*/LOG_CHANNEL=stderr/; s/^LOG_LEVEL=.*/LOG_LEVEL=error/; s/^DB_DATABASE=.*/DB_DATABASE=$DB/; s#^APP_URL=.*#APP_URL=http://localhost:8000#" .env && echo DB_PERSISTENT=true >> .env
FROM php:8.6.0-fpm-trixie
RUN apt-get update && apt-get install -y --no-install-recommends nginx libpq5 libpq-dev \
 && docker-php-ext-install pdo_pgsql pcntl && apt-get purge -y --auto-remove libpq-dev && rm -rf /var/lib/apt/lists/* \
 && cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini" && rm -f /usr/local/etc/php-fpm.d/*.conf*
COPY --from=fpm-conf opcache.ini /usr/local/etc/php/conf.d/zz-opcache.ini
COPY --from=fpm-conf www.conf /usr/local/etc/php-fpm.d/www.conf
COPY --from=fpm-conf nginx.conf /etc/nginx/nginx.conf
COPY --from=fpm-conf arranque.sh /arranque.sh
WORKDIR /srv
COPY --from=b /srv /srv
RUN php artisan optimize && chown -R www-data:www-data storage bootstrap/cache && chmod +x /arranque.sh && php -v | head -1
EXPOSE 8000
CMD ["/arranque.sh"]
