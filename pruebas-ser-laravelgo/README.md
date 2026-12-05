# Laravel ya existe en Go: lo instalé y lo medí contra PHP, Goravel y net/http

Código del vídeo [«Laravel ya existe en Go: lo instalé y lo medí contra PHP, Goravel y net/http»](https://youtu.be/e96W1ejFGKg) del canal Golandia.

## Qué es

El código, los scripts de medición y los resultados (`SALIDA*.md`) que se ejecutaron para el vídeo. Las cifras del vídeo salen de estas ejecuciones; las corridas con otro sufijo (PARCIAL, cancelada, fallo…) no cuentan y el nombre dice por qué.

Las apps son las que crea el instalador de cada framework; sus `.env` no están en el repositorio (copia `.env.example`). Los clones de los frameworks (`_descargas/`) tampoco: se bajan de GitHub.

## Cómo ejecutarlo

```bash
python pruebas_ser_lg.py <corrida>
```

Necesita Docker. Los bancos toman el candado `_logs/banco.lock` en la raíz del repo para no medir a la vez que otra cosa. Algunos scripts se escribieron para la estructura de carpetas original: ajusta las rutas a la tuya.
