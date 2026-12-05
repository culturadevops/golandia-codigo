# ¿etcd o TiKV? Go contra Rust como base de clave y valor (lo medí)

Código del vídeo [«¿etcd o TiKV? Go contra Rust como base de clave y valor (lo medí)»](https://youtu.be/6JAU-llMVqo) del canal Golandia, de la serie «Go contra Rust: herramientas populares».

## Qué es

El código, los scripts de medición y los resultados (`SALIDA*.md`) que se ejecutaron para el vídeo. Las cifras del vídeo salen de estas ejecuciones; las corridas con otro sufijo (PARCIAL, cancelada, fallo…) no cuentan y el nombre dice por qué.

## Cómo ejecutarlo

```bash
python pruebas_ser_kv.py <corrida>
```

Necesita Docker. Los bancos toman el candado `_logs/banco.lock` en la raíz del repo para no medir a la vez que otra cosa. Algunos scripts se escribieron para la estructura de carpetas original: ajusta las rutas a la tuya.
