source ../../comun.sh
rm -rf /w/lib; mkdir -p /w/lib
ver hola/src/main.rs
rm -rf /w/hola; cp -r hola /w/hola
x 'cd /w/hola && CARGO_TARGET_DIR=/cache/target/c3_hola cargo build -q --release --target wasm32-wasip1 && cp /cache/target/c3_hola/wasm32-wasip1/release/hola.wasm /w/lib/ && ls -l /w/lib/hola.wasm | awk "{print \$5, \"bytes\"}"'
go_proyecto
mkdir -p /w/go/datos && echo "este archivo sí se ve" > /w/go/datos/saludo.txt
ver main.go
x 'go run .'
