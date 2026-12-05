source ../../comun.sh
rm -rf /w/lib
x 'rustup target list --installed | grep wasm'
rust_wasm
x 'ls -l /w/lib/texto.wasm | awk "{print \$5, \"bytes\"}"'
go_proyecto
x 'go run .'
