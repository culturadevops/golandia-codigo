# ¿Alpine.js, htmx 4 o Datastar? El frontend para tu backend en Go (lo medí)

Código del vídeo [«¿Alpine.js, htmx 4 o Datastar? El frontend para tu backend en Go (lo medí)»](https://youtu.be/PDKph2_8tBQ) del canal Golandia.

## Qué es

El código, los scripts de medición y los resultados (`SALIDA*.md`) que se ejecutaron para el vídeo. Las cifras del vídeo salen de estas ejecuciones; las corridas con otro sufijo (PARCIAL, cancelada, fallo…) no cuentan y el nombre dice por qué.

Las bibliotecas que se sirven están en `estatico/js/` con su versión en el nombre.

## Cómo ejecutarlo

```bash
python pruebas_ser_front.py <corrida>
```

Necesita Docker. Los bancos toman el candado `_logs/banco.lock` en la raíz del repo para no medir a la vez que otra cosa. Algunos scripts se escribieron para la estructura de carpetas original: ajusta las rutas a la tuya.
