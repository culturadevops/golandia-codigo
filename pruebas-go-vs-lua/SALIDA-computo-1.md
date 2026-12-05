# ¿Go o Lua? (golandia 1012) · cómputo puro fuera del servidor · corrida 1

> 2026-12-02 14:42, candado tomado. Regenerable con `python investigacion/extra_lua_computo.py 1`. 50 de calentamiento y 300 medidas de cada función; mediana y p99 en ms. Lua: os.clock (CPU del proceso); Go: time.Now. Cada uno en un contenedor con 2 CPU y 1 GiB.

```
$ lua5.5 /computo.lua
Lua 5.5 · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|Lua 5.5|0.869|1.038|17.691|19.696
FASES|Lua 5.5|5.710|0.874|11.072|0.019
```

```
$ luajit /computo.lua
LuaJIT 2.1.ROLLING · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|LuaJIT 2.1.ROLLING|0.199|0.260|9.098|12.120
FASES|LuaJIT 2.1.ROLLING|2.343|0.141|6.897|0.008
```

```
$ luajit -joff /computo.lua
LuaJIT 2.1.ROLLING (JIT apagado) · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|LuaJIT 2.1.ROLLING (JIT apagado)|1.968|2.156|11.847|13.482
FASES|LuaJIT 2.1.ROLLING (JIT apagado)|2.658|0.233|8.877|0.010
```

```
$ computo-go
Go · suma(200000) = 99863963591 · total = 9990000 · 2.º id = 1000
RESULTADO|Go|0.129|0.158|3.194|3.634
FASES|Go|1.308|0.137|1.722|0.006
```

| quién | /suma mediana | p99 | /trabajo mediana | p99 |
|---|---:|---:|---:|---:|
| Lua 5.5 | 0.869 ms | 1.038 ms | 17.691 ms | 19.696 ms |
| LuaJIT 2.1.ROLLING | 0.199 ms | 0.260 ms | 9.098 ms | 12.120 ms |
| LuaJIT 2.1.ROLLING (JIT apagado) | 1.968 ms | 2.156 ms | 11.847 ms | 13.482 ms |
| Go | 0.129 ms | 0.158 ms | 3.194 ms | 3.634 ms |

/trabajo partido en fases (mediana de 300, ms):

| quién | 1 · llenar el mapa | 2 · recorrerlo | 3 · ordenar | 4 · JSON |
|---|---:|---:|---:|---:|
| Lua 5.5 | 5.710 | 0.874 | 11.072 | 0.019 |
| LuaJIT 2.1.ROLLING | 2.343 | 0.141 | 6.897 | 0.008 |
| LuaJIT 2.1.ROLLING (JIT apagado) | 2.658 | 0.233 | 8.877 | 0.010 |
| Go | 1.308 | 0.137 | 1.722 | 0.006 |

> Terminó 2026-12-02 14:44. Contenedores ajenos: ninguno.
