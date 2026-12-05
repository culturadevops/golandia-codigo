source ../../comun.sh
parar
rm -rf /w; mkdir -p /w
cp -r "$PARTE_DIR/proyecto/go" /w/go; cp -r "$PARTE_DIR/proyecto/rust" /w/rust
# Las líneas, con el mismo método en los dos: sin líneas vacías, sin comentarios de línea y sin tests
# (en Go, los _test.go; en Rust, desde #[cfg(test)] hasta el final del archivo).
lineas_go() { cat $(ls /w/go/*.go | grep -v _test.go) | grep -v '^\s*$' | grep -cv '^\s*//'; }
lineas_rs() { for f in /w/rust/src/*.rs; do sed '/#\[cfg(test)\]/,$d' "$f"; done | grep -v '^\s*$' | grep -cv '^\s*//'; }
echo "# líneas de código: sin vacías, sin comentarios y sin tests"
x 'ls go/*.go rust/src/*.rs'
echo "\$ lineas_go   (los .go sin _test.go, sin vacías ni //)"
lineas_go
echo "\$ lineas_rs   (los .rs hasta #[cfg(test)], sin vacías ni //)"
lineas_rs
echo "# compilación limpia, dos veces cada una: sin caché de compilación, con las dependencias ya bajadas"
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	x 'cd go && export GOCACHE=$(mktemp -d) && /usr/bin/time -f "%e s" env CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o corto . 2>&1 | tail -1'
	x 'cd rust && export CARGO_TARGET_DIR=$(mktemp -d) && /usr/bin/time -f "%e s" cargo build -q --release --target x86_64-unknown-linux-musl 2>&1 | tail -1'
done
echo "# el binario final de cada uno (el que va en la imagen)"
x 'cd go && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o corto . && ls -l corto | awk "{print \$5, \"bytes\"}"'
x 'cd rust && cargo build -q --release --target x86_64-unknown-linux-musl && ls -l $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto | awk "{print \$5, \"bytes\"}"'
