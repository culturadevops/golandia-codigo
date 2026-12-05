# ¿Go o Lua? (golandia 1012) · cómputo puro fuera del servidor · corrida 2

> 2026-12-02 14:44, candado tomado. Regenerable con `python investigacion/extra_lua_computo.py 2`. 50 de calentamiento y 300 medidas de cada función; mediana y p99 en ms. Lua: os.clock (CPU del proceso); Go: time.Now. Cada uno en un contenedor con 2 CPU y 1 GiB.

```
$ lua5.5 /computo.lua
Lua 5.5 · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|Lua 5.5|0.869|1.052|17.292|20.107
FASES|Lua 5.5|5.927|0.862|10.343|0.021
```

```
$ luajit /computo.lua
LuaJIT 2.1.ROLLING · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|LuaJIT 2.1.ROLLING|0.199|0.220|9.185|12.334
FASES|LuaJIT 2.1.ROLLING|2.348|0.140|6.991|0.009
```

```
$ luajit -joff /computo.lua
LuaJIT 2.1.ROLLING (JIT apagado) · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|LuaJIT 2.1.ROLLING (JIT apagado)|1.973|2.233|12.325|15.052
FASES|LuaJIT 2.1.ROLLING (JIT apagado)|2.785|0.252|9.253|0.011
```

```
$ computo-go
Go · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|Go|0.129|0.227|3.218|3.676
FASES|Go|1.319|0.138|1.721|0.006
```

| quién | /suma mediana | p99 | /trabajo mediana | p99 |
|---|---:|---:|---:|---:|
| Lua 5.5 | 0.869 ms | 1.052 ms | 17.292 ms | 20.107 ms |
| LuaJIT 2.1.ROLLING | 0.199 ms | 0.220 ms | 9.185 ms | 12.334 ms |
| LuaJIT 2.1.ROLLING (JIT apagado) | 1.973 ms | 2.233 ms | 12.325 ms | 15.052 ms |
| Go | 0.129 ms | 0.227 ms | 3.218 ms | 3.676 ms |

/trabajo partido en fases (mediana de 300, ms):

| quién | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |
|---|---:|---:|---:|---:|
| Lua 5.5 | 5.927 | 0.862 | 10.343 | 0.021 |
| LuaJIT 2.1.ROLLING | 2.348 | 0.140 | 6.991 | 0.009 |
| LuaJIT 2.1.ROLLING (JIT apagado) | 2.785 | 0.252 | 9.253 | 0.011 |
| Go | 1.319 | 0.138 | 1.721 | 0.006 |

> Terminó 2026-12-02 14:44. Contenedores ajenos: ninguno.
