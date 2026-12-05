source ../../comun.sh
rm -rf /w/lib
rust_nativa
rust_wasm
rm -rf /w/cgo /w/wasm; mkdir -p /w/cgo /w/wasm
cp cgo/main.go /w/cgo/; cp -r /w/lib /w/cgo/lib; printf 'module ejemplo\n\ngo 1.27\n' > /w/cgo/go.mod
cp wasm/main.go /w/wasm/; cp -r /w/lib /w/wasm/lib; cp go.mod go.sum /w/wasm/
for t in linux/amd64 linux/arm64 windows/amd64 darwin/arm64; do
	os=${t%/*}; arch=${t#*/}
	echo "# $t"
	echo "\$ cd cgo && GOOS=$os GOARCH=$arch go build -o /dev/null ."
	(cd /w/cgo && GOOS=$os GOARCH=$arch go build -o /dev/null . > /tmp/o 2>&1; c=$?; head -2 /tmp/o; echo "[codigo de salida: $c]")
	echo "\$ cd wasm && GOOS=$os GOARCH=$arch CGO_ENABLED=0 go build -o /dev/null ."
	(cd /w/wasm && GOOS=$os GOARCH=$arch CGO_ENABLED=0 go build -o /dev/null . > /tmp/o 2>&1; c=$?; head -2 /tmp/o; echo "[codigo de salida: $c]")
done
