source ../../comun.sh
rm -rf /w/lib
rust_nativa
rust_wasm
rm -rf /w/cgo /w/wasm; mkdir -p /w/cgo /w/wasm
cp cgo/main.go /w/cgo/; cp -r /w/lib /w/cgo/lib; printf 'module ejemplo\n\ngo 1.27\n' > /w/cgo/go.mod
cp wasm/main.go /w/wasm/; cp -r /w/lib /w/wasm/lib; cp go.mod go.sum /w/wasm/
echo "# compilación limpia del programa de Go, sin caché (la biblioteca de Rust ya compilada), dos veces"
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	echo '$ cd cgo && GOCACHE=$(mktemp -d) /usr/bin/time -f "%e s" go build -o con-cgo .'
	(cd /w/cgo && GOCACHE=$(mktemp -d) /usr/bin/time -f "%e s" go build -o con-cgo . 2>&1 | tail -1)
	echo '$ cd wasm && GOCACHE=$(mktemp -d) CGO_ENABLED=0 /usr/bin/time -f "%e s" go build -o con-wasm .'
	(cd /w/wasm && GOCACHE=$(mktemp -d) CGO_ENABLED=0 /usr/bin/time -f "%e s" go build -o con-wasm . 2>&1 | tail -1)
done
echo "# los binarios"
echo '$ ls -l cgo/con-cgo wasm/con-wasm'
ls -l /w/cgo/con-cgo /w/wasm/con-wasm | awk '{print $5, $9}' | sed 's#/w/##'
