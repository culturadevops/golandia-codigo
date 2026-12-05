source ../../comun.sh
ver a_ignorar.go; go_correr a_ignorar.go
echo '$ go vet .'
(cd "$GO_DIR" && go vet . 2>&1); echo "[codigo de salida: $?]"
ver a_ignorar.rs; rs_correr a_ignorar.rs
ver b_a_proposito.rs; rs_correr b_a_proposito.rs
