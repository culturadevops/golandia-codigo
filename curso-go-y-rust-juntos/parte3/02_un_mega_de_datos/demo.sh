source ../../comun.sh
rm -rf /w/lib
rust_nativa
rust_wasm
go_proyecto
ver fnv_test.go
x 'go test -run TestLosTresDanLoMismo -v . 2>&1 | grep -E "^(--- |ok)|los tres"'
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	x 'go test -run XXX -bench Fnv -benchtime 2s . | grep -E "^Benchmark"'
done
