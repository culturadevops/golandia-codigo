source ../../comun.sh
ver vet.go; go_correr vet.go
echo '$ go vet .'
(cd "$GO_DIR" && go vet . 2>&1); echo "[codigo de salida: $?]"
ver clippy.rs; rs_proyecto clippy.rs
echo '$ cargo clippy'
(cd "$RS_DIR" && cargo clippy -q 2>&1 | grep -E "^(warning|error)|^ *= help|^ *--> "); echo
ver feo.go; go_proyecto feo.go
echo '$ gofmt -d main.go'
(cd "$GO_DIR" && gofmt -d main.go 2>&1 | tail -n +4)
ver feo.rs; rs_proyecto feo.rs
echo '$ cargo fmt --check'
(cd "$RS_DIR" && cargo fmt --check > /tmp/fmt.txt 2>&1); c=$?; tail -n +2 /tmp/fmt.txt; echo "[codigo de salida: $c]"
