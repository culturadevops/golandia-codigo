source ../../comun.sh
ver trabajo.go; ver trabajo.rs
go_proyecto trabajo.go
echo '$ go build -o trabajo-go .'
(cd "$GO_DIR" && go build -o /tmp/trabajo-go .) || exit 1
rs_proyecto trabajo.rs
echo '$ cargo build --release'
(cd "$RS_DIR" && cargo build -q --release && cp "$CARGO_TARGET_DIR/release/ejemplo" /tmp/trabajo-rs) || exit 1
cd /tmp
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	x '/usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-go'
	x '/usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-rs'
done
echo "# Go con un solo hilo: el recolector ya no tiene otro núcleo donde trabajar"
x 'GOMAXPROCS=1 /usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-go'
