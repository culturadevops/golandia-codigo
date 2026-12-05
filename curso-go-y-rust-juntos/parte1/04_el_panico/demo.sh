source ../../comun.sh
rust_nativa
go_proyecto
ver main.go
x 'go build -o divide . && ./divide 2>&1 | grep -E "10 / 2|panicked|divide by zero|cannot unwind|SIGABRT|recover"; echo "[codigo de salida: ${PIPESTATUS[0]}]"'
x './divide seguro'
