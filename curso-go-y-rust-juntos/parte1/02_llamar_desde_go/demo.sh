source ../../comun.sh
rust_nativa
go_proyecto
ver main.go
echo "# primer intento: la libtexto.a tal como sale de cargo"
cp "$CARGO_TARGET_DIR/release/libtexto.a" /w/go/lib/libtexto.a
x 'go run .'
x 'objdump -h lib/libtexto.a | grep -c llvmbc'
echo "# le quito las secciones de bitcode de LLVM"
x 'objcopy --remove-section=.llvmbc --remove-section=.llvmcmd lib/libtexto.a && objdump -h lib/libtexto.a | grep -c llvmbc'
x 'go run .'
x 'go build -o corto-cgo . && ls -l corto-cgo | awk "{print \$5, \"bytes\"}"'
x 'go env CGO_ENABLED CC'
