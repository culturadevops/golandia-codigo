# Incidente del 14 de noviembre

Duración: 42 minutos.
Causa: el pool de conexiones a Postgres se quedó en 10 y llegaron 300 peticiones a la vez.
Arreglo: pool a 50 y un límite de 200 peticiones en vuelo.
Pendiente: alerta cuando el pool pase del 80 %.
