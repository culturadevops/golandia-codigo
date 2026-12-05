source ../../comun.sh
ver goroutines.go; ver hilos.rs; ver tareas.rs
go_proyecto goroutines.go
echo '$ go build -o goroutines .'
(cd "$GO_DIR" && go build -o /tmp/goroutines .) || exit 1
echo '$ cargo build --release   (hilos.rs y tareas.rs)'
rs_proyecto hilos.rs; (cd "$RS_DIR" && cargo build -q --release && cp "$CARGO_TARGET_DIR/release/ejemplo" /tmp/hilos) || exit 1
rs_proyecto tareas.rs; (cd "$RS_DIR" && cargo build -q --release && cp "$CARGO_TARGET_DIR/release/ejemplo" /tmp/tareas) || exit 1
cd /tmp
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	x '/usr/bin/time -f "%e s · %M KB de memoria máxima" ./goroutines'
	x '/usr/bin/time -f "%e s · %M KB de memoria máxima" ./hilos'
	x '/usr/bin/time -f "%e s · %M KB de memoria máxima" ./tareas'
done
