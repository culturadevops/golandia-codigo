source ../../comun.sh
rm -rf /w/lib
rust_wasm
go_proyecto
ver main.go
x 'go run .'
x 'CGO_ENABLED=0 go build -o con-wasm . && ls -l con-wasm | awk "{print \$5, \"bytes\"}" && ldd con-wasm'
x 'GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -o con-wasm.exe . && file con-wasm.exe | cut -d, -f1'
x 'GOOS=darwin GOARCH=arm64 CGO_ENABLED=0 go build -o con-wasm-mac . && file con-wasm-mac'
x 'GOARCH=arm64 CGO_ENABLED=0 go build -o con-wasm-arm . && file con-wasm-arm | cut -d, -f1,2'
