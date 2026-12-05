# ¿Go o Lua? Lo medí: OpenResty contra Go, y la trampa de worker_processes auto (2026)

Código del vídeo [«¿Go o Lua? Lo medí: OpenResty contra Go, y la trampa de worker_processes auto (2026)»](https://youtu.be/ZgUS-10C7g0) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_12_02.py`, `extra_ser_2026_12_02.py`, `demos_ser_2026_12_02.py`).

# Banco de «¿Go o Lua?» (golandia 1012)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). Lua no trae servidor HTTP: se usa OpenResty 1.31.9.1 (nginx + LuaJIT 2.1), la forma más
usada de servir HTTP con Lua.

| archivo | qué es |
|---|---|
| `src/servidor.lua` | el servidor (tablas, `table.sort`, JSON con `table.concat`; reloj con `ffi` y `clock_gettime`) |
| `src/nginx.conf`, `src/arrancar.sh` | nginx sin `worker_processes`: lo pone `arrancar.sh` con `-g` desde `WORKERS` (1 por defecto); `JIT=off` apaga el JIT |
| `Dockerfile.lua` | `openresty/openresty:1.31.9.1-alpine` + el servidor |
| `computo/` | las mismas funciones fuera del servidor: Lua 5.5.1 (PUC, compilado de lua.org), LuaJIT y Go, y /trabajo partido en fases |
| `SALIDA-corrida-1.md`, `SALIDA-corrida-2.md` | el banco, dos veces (la 1 es la que sale en pantalla) |
| `SALIDA-computo-1.md`, `SALIDA-computo-2.md` | `computo/`, dos veces |
| `SALIDA-procesos-auto.md` | `worker_processes auto` con `--cpus 2` arranca 24 procesos |

Notas: el `listen` lleva `reuseport` (reparte las conexiones entre procesos) y `keepalive_requests 1000000` (Go no corta las
conexiones a las 1.000 peticiones). Regenerable con `python investigacion/ser_candado.py "lua" -- python
investigacion/pruebas_go_vs_x_2026_12_02.py lua <n>` y `... extra_lua_computo.py <n>`. Todo en Docker con el prefijo
`gl-ser-1012-` (red 10.99.12.0/24, puerto 10012).
