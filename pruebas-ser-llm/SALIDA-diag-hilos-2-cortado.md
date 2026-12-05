# ¿Cuántos hilos y a qué velocidad? (prompt corto, 64 tokens, mediana de 3)

> 2026-12-03 15:16, candado tomado; producir vivo: ninguno. Regenerable con `python investigacion/diag_ser_llm_hilos.py`. Ajenos: ninguno; CPU de Windows: 1 %.

| servidor | configuración | tokens/s generando | primer token ms | tokens de prompt | hilos durante la generación |
|---|---|---:|---:|---:|---|

> Cortada a mano a los ~3 min de la primera configuración: con los hilos de fábrica la generación iba a tardar horas
> (la prueba de humo ya midió 0,09 tok/s). Hilos vistos durante la generación con `docker exec` (cpuset 0-3, `nproc` = 4,
> /proc/cpuinfo = 24 CPU): `ollama 11 · llama-server 51 · sh 1`.
