source ../../comun.sh
rm -rf /w/lib
rust_wasm
go_proyecto
ver main.go
x 'go run . 2>&1 | grep -v "^[[:space:]]*[.][$]"'
