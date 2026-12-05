source ../../comun.sh
rm -rf /w/lib
rust_nativa
rust_wasm
go_proyecto
ver llamar_test.go
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	x 'go test -run XXX -bench . -benchmem -benchtime 2s . | grep -E "^Benchmark"'
done
