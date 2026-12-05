# gl-ser-lg-php — golandia, «Laravel Go». El mismo endpoint en Laravel PHP 13 servido por Octane + FrankenPHP.
FROM dunglas/frankenphp:1.14.1-php8.5-trixie
RUN install-php-extensions pdo_pgsql pcntl zip
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer
WORKDIR /lara
RUN composer create-project --no-interaction --prefer-dist laravel/laravel . "^13" \
 && composer require --no-interaction laravel/octane:^2.26 \
 && php artisan octane:install --server=frankenphp --no-interaction
COPY Tarea.php app/Models/Tarea.php
COPY api.php routes/api.php
RUN sed -i "s#web: __DIR__.'/../routes/web.php',#web: __DIR__.'/../routes/web.php',\n        api: __DIR__.'/../routes/api.php',#" bootstrap/app.php \
 && grep -q "routes/api.php" bootstrap/app.php \
 && sed -i 's/^APP_ENV=.*/APP_ENV=production/; s/^APP_DEBUG=.*/APP_DEBUG=false/; s/^LOG_LEVEL=.*/LOG_LEVEL=error/; s/^# *DB_/DB_/; s/^DB_CONNECTION=.*/DB_CONNECTION=pgsql/; s/^DB_HOST=.*/DB_HOST=gl-ser-lg-pg/; s/^DB_PORT=.*/DB_PORT=5432/; s/^DB_DATABASE=.*/DB_DATABASE=tareas/; s/^DB_USERNAME=.*/DB_USERNAME=app/; s/^DB_PASSWORD=.*/DB_PASSWORD=app/' .env \
 && composer install --no-dev --optimize-autoloader --no-interaction \
 && php artisan config:cache && php artisan route:cache \
 && php artisan --version && php artisan route:list --path=api
EXPOSE 8000
ENTRYPOINT []
CMD ["php", "artisan", "octane:frankenphp", "--host=0.0.0.0", "--port=8000"]
