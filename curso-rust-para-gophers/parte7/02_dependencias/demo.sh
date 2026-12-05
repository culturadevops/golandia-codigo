source ../../comun.sh
unset CARGO_TARGET_DIR  # proyectos en /tmp/t7 con su target normal
rm -rf /tmp/t7 && mkdir -p /tmp/t7 && cd /tmp/t7
echo "# Go: go get agrega la dependencia a go.mod y sus sumas a go.sum"
x 'mkdir ids && cd ids && go mod init ejemplo.com/ids >/dev/null 2>&1 && go get github.com/google/uuid@v1.6.0'
x 'cat ids/go.mod'
x 'wc -l < ids/go.sum'
echo "# Rust: cargo add la agrega a Cargo.toml; Cargo.lock fija la versión exacta"
x 'cargo new -q ids-rs && cd ids-rs && cargo add uuid@1 --features v4'
x 'sed -n "/dependencies/,\$p" ids-rs/Cargo.toml'
x 'cd ids-rs && cargo generate-lockfile -q && grep -A1 "name = \"uuid\"" Cargo.lock'
x 'grep -c "name = " ids-rs/Cargo.lock'
echo "# quién trae a quién"
x 'cd ids && go mod graph'
x 'cd ids-rs && cargo tree'
