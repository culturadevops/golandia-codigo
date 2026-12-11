#!/bin/sh
# PHP-FPM en segundo plano y nginx en primer plano, en el mismo contenedor (los dos comparten las 2 CPU y 1 GiB).
php-fpm -D && exec nginx -g 'daemon off;'
