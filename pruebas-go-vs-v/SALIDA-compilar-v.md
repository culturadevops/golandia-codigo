# Compilar V 0.5.2 desde su código (golandia 1015, 2026-12-02 17:30)

Lo que dice su README: `git clone` + `make`. Con la etiqueta 0.5.2 (`Dockerfile.v-fuente`), extracto literal del registro de `docker build --no-cache --progress=plain`:

```
#6 [3/3] RUN git clone --depth 1 --branch 0.5.2 https://github.com/vlang/v /opt/v && make -C /opt/v
#6 0.184 Cloning into '/opt/v'...
#6 11.91 Note: switching to '7647ce1c6fad63b5578bc07883139906de74b2f8'.
#6 12.29 make: Entering directory '/opt/v'
#6 12.29 make fresh_vc
#6 12.29 make[1]: Entering directory '/opt/v'
#6 12.30 rm -rf ./vc
#6 12.30 git clone --filter=blob:none --quiet https://github.com/vlang/vc ./vc
#6 18.62 make[1]: Leaving directory '/opt/v'
#6 50.03 ./v1 -no-parallel -o v2 -gc none     cmd/v
#6 50.34 vlib/builtin/array.v:1406:27: warning: `usize` is deprecated; use `uint` instead
...
#6 50.34 vlib/math/bits/bits.v:621:6: error: the condition of an `if` cannot start with a parenthesized `if` expression; assign it to a variable first
#6 50.34 make: *** [GNUmakefile:201: all] Error 1
#6 ERROR: process "/bin/sh -c git clone --depth 1 --branch 0.5.2 https://github.com/vlang/v /opt/v && make -C /opt/v" did not complete successfully: exit code: 2
```

`make` clona `vlang/vc` (el compilador de arranque en C) sin fijar versión, o sea el de hoy; con ese, el código de la etiqueta 0.5.2 no compila (y avisa de `usize` obsoleto en cientos de líneas). Por eso el banco usa el binario oficial `v_linux.zip` de la versión 0.5.2.
