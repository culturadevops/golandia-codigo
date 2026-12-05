# Lo cargan los demo.sh (con `source ../../comun.sh`). Cada lección tiene su programa en Go y su programa
# en Rust, uno al lado del otro. Cada programa se compila en un proyecto de verdad:
#   Go:   /tmp/g/<lección>  (go.mod: module ejemplo, go 1.27; o el go.mod de la lección si lo trae)
#   Rust: /tmp/p/<lección>  (cargo new; o el Cargo.toml de la lección si lo trae; target en la caché)
#
#   ver <archivo>                    enseña el código fuente
#   go_correr <archivo.go> [args]    go run (y el código de salida)
#   rs_correr <archivo.rs> [args]    cargo run -q (y el código de salida)
#   rs_release <archivo.rs> [args]   cargo run -q --release
#   x 'comando'                      enseña «$ comando» y lo ejecuta en la carpeta de la lección
AQUI_LECCION=$(pwd)
LECCION=$(echo "$AQUI_LECCION" | sed -E 's#.*/parte([0-9]+)/([0-9]+)_.*#p\1_\2#')
GO_DIR=/tmp/g/$LECCION
RS_DIR=/tmp/p/$LECCION
export CARGO_TARGET_DIR=/cache/target/$LECCION

ver() { echo "--- $1"; cat "$AQUI_LECCION/$1"; echo "---"; }

go_proyecto() {
	rm -rf "$GO_DIR"; mkdir -p "$GO_DIR"
	if [ -f "$AQUI_LECCION/go.mod" ]; then
		cp "$AQUI_LECCION/go.mod" "$GO_DIR/"
		[ -f "$AQUI_LECCION/go.sum" ] && cp "$AQUI_LECCION/go.sum" "$GO_DIR/"
	else
		printf 'module ejemplo\n\ngo 1.27\n' > "$GO_DIR/go.mod"
	fi
	cp "$AQUI_LECCION/$1" "$GO_DIR/main.go"
}
go_correr() {
	local f=$1; shift
	go_proyecto "$f"
	echo "\$ go run main.go $*" | sed 's/ $//'
	(cd "$GO_DIR" && go run . "$@" 2>&1)
	echo "[codigo de salida: $?]"
}
rs_proyecto() {
	rm -rf "$RS_DIR"; mkdir -p "$RS_DIR/src"
	if [ -f "$AQUI_LECCION/Cargo.toml" ]; then
		cp "$AQUI_LECCION/Cargo.toml" "$RS_DIR/"
		[ -f "$AQUI_LECCION/Cargo.lock" ] && cp "$AQUI_LECCION/Cargo.lock" "$RS_DIR/"
	else
		printf '[package]\nname = "ejemplo"\nversion = "0.1.0"\nedition = "2024"\n\n[dependencies]\n' > "$RS_DIR/Cargo.toml"
	fi
	cp "$AQUI_LECCION/$1" "$RS_DIR/src/main.rs"
}
rs_correr() {
	local f=$1; shift
	rs_proyecto "$f"
	echo "\$ cargo run $*" | sed 's/ $//'
	(cd "$RS_DIR" && cargo run -q -- "$@" 2>&1)
	echo "[codigo de salida: $?]"
}
rs_release() {
	local f=$1; shift
	rs_proyecto "$f"
	echo "\$ cargo run --release $*" | sed 's/ $//'
	(cd "$RS_DIR" && cargo run -q --release -- "$@" 2>&1)
	echo "[codigo de salida: $?]"
}
x() {
	echo "\$ $1"
	bash -c "$1" 2>&1
}
