source ../../comun.sh
rm -rf /w/lib
ver texto/Cargo.toml
x 'echo "(compilo texto/ para Linux y genero la cabecera con cbindgen)"'
rust_nativa
x 'ls -l /w/lib | awk "NR>1 {print \$5, \$9}"'
x '/cache/cbindgen/bin/cbindgen --version'
x 'grep -v "^$" /w/lib/texto.h'
x 'nm -D --defined-only /w/lib/libtexto.so | grep " T texto_" | awk "{print \$3}"'
x 'cd /w/texto && cargo test -q 2>&1 | grep "test result"'
