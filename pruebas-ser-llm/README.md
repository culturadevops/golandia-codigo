# ¿Ollama o mistral.rs? El servidor de IA de Go contra el de Rust (lo medí)

Código del vídeo [«¿Ollama o mistral.rs? El servidor de IA de Go contra el de Rust (lo medí)»](https://youtu.be/Q0x1Fy940tE) del canal Golandia, de la serie «Go contra Rust: herramientas populares».

## Qué es

El código, los scripts de medición y los resultados (`SALIDA*.md`) que se ejecutaron para el vídeo. Las cifras del vídeo salen de estas ejecuciones; las corridas con otro sufijo (PARCIAL, cancelada, fallo…) no cuentan y el nombre dice por qué.

El modelo (`Llama-3.2-1B-Instruct-Q4_K_M.gguf`) y el binario de mistral.rs (`mistralrs-cpu.tar.gz`) no están en el repositorio: se descargan de sus páginas oficiales (Hugging Face y GitHub releases).

## Cómo ejecutarlo

```bash
python pruebas_ser_llm.py <corrida>
```

Necesita Docker. Los bancos toman el candado `_logs/banco.lock` en la raíz del repo para no medir a la vez que otra cosa. Algunos scripts se escribieron para la estructura de carpetas original: ajusta las rutas a la tuya.
