#!/bin/sh
# WORKERS: procesos de nginx (por defecto 1, como el nginx.conf de OpenResty). «auto» = uno por núcleo que vea.
exec openresty -c /app/nginx.conf -g "daemon off; worker_processes ${WORKERS:-1};"
