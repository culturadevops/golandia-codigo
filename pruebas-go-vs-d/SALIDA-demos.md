# SALIDA-demos — golandia 984 (d), sin cronómetro

> 2026-11-29 17:24. Regenerable con `python investigacion/demos_go_vs_x_2026_11_28.py d`. Imágenes del banco (gl-gxa-<id>-<k>:1).

## Lo que dice cada servidor al arrancar (contenedor con --cpus 2)

```
$ docker run --cpus 2 gl-gxa-984-d-ldc
LISTO_EN_MS 0.174 NUCLEOS 24 HILOS 1 (por defecto)
```

```
$ docker run --cpus 2 -e HILOS=2 gl-gxa-984-d-ldc
LISTO_EN_MS 0.419 NUCLEOS 24 HILOS 2
```

```
$ docker run --cpus 2 gl-gxa-984-d-dmd
LISTO_EN_MS 0.397 NUCLEOS 24 HILOS 1 (por defecto)
```

## El binario: con qué se enlaza y cuánto pesa

```
$ ldd /servidor   # d-ldc
linux-vdso.so.1 (0x00007fed0146e000)
	libssl.so.3 => /lib/x86_64-linux-gnu/libssl.so.3 (0x00007fed01035000)
	libcrypto.so.3 => /lib/x86_64-linux-gnu/libcrypto.so.3 (0x00007fed009f8000)
	libz.so.1 => /lib/x86_64-linux-gnu/libz.so.1 (0x00007fed009d8000)
	libm.so.6 => /lib/x86_64-linux-gnu/libm.so.6 (0x00007fed008e8000)
	libgcc_s.so.1 => /lib/x86_64-linux-gnu/libgcc_s.so.1 (0x00007fed008b9000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007fed006c5000)
	/lib64/ld-linux-x86-64.so.2 (0x00007fed01470000)
	libzstd.so.1 => /lib/x86_64-linux-gnu/libzstd.so.1 (0x00007fed005fb000)
$ stat -c %s /servidor
3272928
```

```
$ ldd /servidor   # d-dmd
linux-vdso.so.1 (0x0000791faa930000)
	libssl.so.3 => /lib/x86_64-linux-gnu/libssl.so.3 (0x0000791fa9fb7000)
	libcrypto.so.3 => /lib/x86_64-linux-gnu/libcrypto.so.3 (0x0000791fa997a000)
	libm.so.6 => /lib/x86_64-linux-gnu/libm.so.6 (0x0000791fa988a000)
	libgcc_s.so.1 => /lib/x86_64-linux-gnu/libgcc_s.so.1 (0x0000791fa985d000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x0000791fa9667000)
	/lib64/ld-linux-x86-64.so.2 (0x0000791faa932000)
	libz.so.1 => /lib/x86_64-linux-gnu/libz.so.1 (0x0000791fa9647000)
	libzstd.so.1 => /lib/x86_64-linux-gnu/libzstd.so.1 (0x0000791fa957d000)
$ stat -c %s /servidor
8636848
```

