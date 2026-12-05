source ../../comun.sh
ver a_canal.go; go_correr a_canal.go
ver a_canal.rs; rs_correr a_canal.rs
echo "# b_sin_drop.rs: sin soltar el emisor original (lo corto a los 3 segundos)"
rs_proyecto b_sin_drop.rs
echo '$ timeout 3 cargo run'
(cd "$RS_DIR" && cargo build -q 2>&1 && timeout 3 cargo run -q 2>&1); echo "[codigo de salida: $?]"
