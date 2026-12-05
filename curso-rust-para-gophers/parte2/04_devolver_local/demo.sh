source ../../comun.sh
ver a_local.go; go_correr a_local.go
echo '$ go build -gcflags=-m . 2>&1 | grep heap'
(cd "$GO_DIR" && go build -gcflags=-m -o /dev/null . 2>&1 | grep heap)
ver a_local.rs; rs_correr a_local.rs
ver b_devolver_valor.rs; rs_correr b_devolver_valor.rs
