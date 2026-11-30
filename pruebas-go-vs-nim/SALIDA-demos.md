# SALIDA-demos — golandia 985 (nim), sin cronómetro

> 2026-11-29 17:47. Regenerable con `python investigacion/demos_go_vs_x_2026_11_28.py nim`. Imágenes del banco (gl-gxa-<id>-<k>:1).

## Lo que dice cada servidor al arrancar (contenedor con --cpus 2)

```
$ docker run --cpus 2 gl-gxa-985-nim
LISTO_EN_MS 0.092 NUCLEOS 24 HILOS 1 (asynchttpserver)
```

```
$ docker run --cpus 2 gl-gxa-985-nim-defecto
LISTO_EN_MS 0.116 NUCLEOS 24 HILOS 1 (asynchttpserver)
```

```
$ docker run --cpus 2 -e HILOS=2 gl-gxa-985-nim-mummy
LISTO_EN_MS 0.103 NUCLEOS 24 HILOS 2 (mummy)
```

## El binario: con qué se enlaza y cuánto pesa

```
$ ldd /servidor   # nim
linux-vdso.so.1 (0x000073f7b8b86000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x000073f7b892c000)
	/lib64/ld-linux-x86-64.so.2 (0x000073f7b8b88000)
$ stat -c %s /servidor
374936
```

```
$ ldd /servidor   # nim-defecto
linux-vdso.so.1 (0x00007db0983cb000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007db098122000)
	/lib64/ld-linux-x86-64.so.2 (0x00007db0983cd000)
$ stat -c %s /servidor
698616
```

```
$ ldd /servidor   # nim-mummy
linux-vdso.so.1 (0x000079106946f000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x0000791069225000)
	/lib64/ld-linux-x86-64.so.2 (0x0000791069471000)
$ stat -c %s /servidor
315448
```

