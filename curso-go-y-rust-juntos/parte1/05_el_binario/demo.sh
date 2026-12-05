source ../../comun.sh
rust_nativa
cp ../02_llamar_desde_go/main.go /tmp/main02.go
go_proyecto
cp /tmp/main02.go /w/go/main.go
x 'go build -o con-cgo . && ldd con-cgo'
x 'CGO_ENABLED=0 go build -o sin-cgo . 2>&1 | head -3'
x 'go build -ldflags "-linkmode external -extldflags -static" -o estatico . 2>&1 | head -3; ldd estatico; ls -l estatico | awk "{print \$5, \"bytes\"}"'
x 'GOOS=windows go build -o corto.exe . 2>&1 | head -3'
x 'GOARCH=arm64 go build -o corto-arm . 2>&1 | head -3'
echo '# la versión dinámica: #cgo LDFLAGS: -L${SRCDIR}/lib -ltexto -lm'
sed -i 's|${SRCDIR}/lib/libtexto.a|-L${SRCDIR}/lib -ltexto|' /w/go/main.go
x 'go build -o dinamico . && ldd dinamico | grep texto; ./dinamico; echo "[codigo de salida: $?]"'
x 'LD_LIBRARY_PATH=$PWD/lib ./dinamico'
