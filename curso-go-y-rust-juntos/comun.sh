# Lo cargan los demo.sh (con `source ../../comun.sh`). La biblioteca de Rust del curso está en texto/ (en la raíz
# del repo) y cada lección trae su programa de Go.
#   rust_nativa         compila texto/ para Linux: /w/lib/libtexto.a (sin .llvmbc) y /w/lib/libtexto.so, y la cabecera
#                       /w/lib/texto.h (generada con cbindgen)
#   rust_wasm           compila texto/ para WebAssembly: /w/lib/texto.wasm
#   go_proyecto         copia la lección a /w/go (con su go.mod) y deja ahí lib/ con lo que haya compilado
#   x 'comando'         enseña «$ comando» y lo ejecuta en /w/go (stderr incluido)
#   ver <archivo>       enseña un archivo de la lección (o de texto/ si la ruta empieza por texto/)
AQUI_LECCION=$(pwd)
RAIZ=$(cd "$AQUI_LECCION/../.." && pwd)
export CARGO_TARGET_DIR=/cache/target/c3_texto
CBINDGEN=/cache/cbindgen/bin/cbindgen

rust_nativa() {
	mkdir -p /w/lib /w/texto
	cp -r "$RAIZ/texto/." /w/texto/
	(cd /w/texto && cargo build -q --release 2>&1) || { echo "(cargo build falló)"; exit 1; }
	cp "$CARGO_TARGET_DIR/release/libtexto.a" "$CARGO_TARGET_DIR/release/libtexto.so" /w/lib/
	# la biblioteca estándar de Rust trae bitcode de LLVM (secciones .llvmbc) que cgo no acepta: se quitan
	objcopy --remove-section=.llvmbc --remove-section=.llvmcmd /w/lib/libtexto.a
	if [ ! -x "$CBINDGEN" ]; then cargo install -q --locked cbindgen --root /cache/cbindgen >/dev/null 2>&1; fi
	(cd /w/texto && "$CBINDGEN" --lang c -o /w/lib/texto.h -q 2>&1)
}
rust_wasm() {
	mkdir -p /w/lib /w/texto
	cp -r "$RAIZ/texto/." /w/texto/
	(cd /w/texto && cargo build -q --release --target wasm32-unknown-unknown 2>&1) || { echo "(cargo build wasm falló)"; exit 1; }
	cp "$CARGO_TARGET_DIR/wasm32-unknown-unknown/release/texto.wasm" /w/lib/
}
go_proyecto() {
	rm -rf /w/go; mkdir -p /w/go
	cp "$AQUI_LECCION"/*.go /w/go/ 2>/dev/null
	if [ -f "$AQUI_LECCION/go.mod" ]; then cp "$AQUI_LECCION/go.mod" /w/go/; [ -f "$AQUI_LECCION/go.sum" ] && cp "$AQUI_LECCION/go.sum" /w/go/
	else printf 'module ejemplo\n\ngo 1.27\n' > /w/go/go.mod; fi
	[ -d /w/lib ] && cp -r /w/lib /w/go/lib
	return 0
}
x() {
	echo "\$ $1"
	(cd /w/go 2>/dev/null || cd /w; bash -c "$1") 2>&1
}
ver() {
	case "$1" in texto/*) f="$RAIZ/$1" ;; *) f="$AQUI_LECCION/$1" ;; esac
	echo "--- $1"; cat "$f"; echo "---"
}
