# ¿Cuántos hilos y a qué velocidad? (prompt corto, 64 tokens, mediana de 3)

> 2026-12-03 15:20, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_llm_hilos.py`. Ajenos: ninguno; CPU de Windows: 9 %.

| servidor | configuración | tokens/s generando | primer token ms | tokens de prompt | hilos durante la generación |
|---|---|---:|---:|---:|---|
| ollama | cpuset 0-3, num_thread 4 | 46.76 | 61 | 16 | llama-server 31 · ollama 11 · sh 1 |
| ollama | --cpus 4, hilos de fábrica | 3.84 | 690 | 16 | llama-server 51 · ollama 11 · sh 1 |
| mistralrs | cpuset 0-3, RAYON_NUM_THREADS=4 | 42.30 | 82 | 15 | mistralrs 19 · sh 1 |
| mistralrs | --cpus 4, hilos de fábrica | 3.17 | 488 | 15 | mistralrs 79 · sh 1 |

> Terminó 2026-12-03 15:24. Producir vivo al terminar: ninguno.

> Nota: entre las 15:19 y las 15:22 corrió a la vez un contenedor mío de exploración (`laravel new`, `--cpus 2`, otros
> núcleos). Esta tabla solo sirve para elegir la configuración: la diferencia (×10 a ×500) no la explica ese ruido. Las
> cifras del vídeo salen de las corridas limpias.
