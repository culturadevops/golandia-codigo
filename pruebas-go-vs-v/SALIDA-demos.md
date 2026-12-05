# Demos de «¿Go o V?» (2026-12-02 17:43)

```
$ docker run --rm --ulimit core=1 --name gl-ser-1015-ldd --entrypoint ldd gl-ser-1015-v:1-etapa /servidor
	linux-vdso.so.1 (0x00007bc18db23000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007bc18d7a4000)
	/lib64/ld-linux-x86-64.so.2 (0x00007bc18db25000)
$ docker run --rm --ulimit core=1 --name gl-ser-1015-ls --entrypoint ls gl-ser-1015-v:1-etapa -l /servidor
-rwxr-xr-x 1 root root 1405552 Dec  2 22:14 /servidor
```
