# SALIDA — comandos y generadores (golandia 1090), 2026-12-09 08:07

```
$ docker run gl-lpg-fpm:1 php artisan list --raw | wc -l              # comandos de artisan (PHP)
127
$ docker run gl-lpg-fpm:1 php artisan list --raw | grep -c "^make:"   # generadores (PHP)
37
$ docker run gl-lpg-go:1 /srv/app list | grep -c "^  [a-z]"           # comandos (Go)
45
$ docker run gl-lpg-go:1 /srv/app list | grep "make:"                # generadores (Go)
  make:command          Create a command
  make:job              Create a queued job
  make:migration        Create a migration
```
