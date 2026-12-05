source ../../comun.sh
rm -rf /w/lib
rust_nativa
rust_wasm
go_proyecto
ver suma_test.go
x 'go test -run TestLosCuatroSumanIgual -v . 2>&1 | grep -E "^(--- |ok)"'
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	x 'go test -run XXX -bench Sumar -benchtime 2s . | grep -E "^Benchmark"'
done
