# SALIDA-demos — golandia 983 (haskell), sin cronómetro

> 2026-11-29 16:56. Regenerable con `python investigacion/demos_go_vs_x_2026_11_28.py haskell`. Imágenes del banco (gl-gxa-<id>-<k>:1).

## Lo que dice cada servidor al arrancar (contenedor con --cpus 2)

```
$ docker run --cpus 2 gl-gxa-983-haskell
LISTO_EN_MS 0.281776 NUCLEOS 24 CAPACIDADES 1 GHCRTS (sin)
```

```
$ docker run --cpus 2 -e GHCRTS=-N2 gl-gxa-983-haskell
LISTO_EN_MS 0.212046 NUCLEOS 24 CAPACIDADES 2 GHCRTS -N2
```

```
$ docker run --cpus 2 -e GHCRTS=-N gl-gxa-983-haskell
LISTO_EN_MS 0.22996 NUCLEOS 24 CAPACIDADES 24 GHCRTS -N
```

## El binario: con qué se enlaza y cuánto pesa

```
$ ldd /servidor   # haskell
linux-vdso.so.1 (0x000071a69dd96000)
	libm.so.6 => /lib/x86_64-linux-gnu/libm.so.6 (0x000071a69dcac000)
	libz.so.1 => /lib/x86_64-linux-gnu/libz.so.1 (0x000071a69dc8d000)
	libgmp.so.10 => /lib/x86_64-linux-gnu/libgmp.so.10 (0x000071a69dc0c000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x000071a69da2a000)
	/lib64/ld-linux-x86-64.so.2 (0x000071a69dd98000)
$ stat -c %s /servidor
9198856
```

