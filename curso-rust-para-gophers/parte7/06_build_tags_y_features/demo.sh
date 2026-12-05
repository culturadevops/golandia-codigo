source ../../comun.sh
unset CARGO_TARGET_DIR  # proyectos en /tmp/t7 con su target normal
ver go/memoria.go; ver go/postgres.go; ver rust/Cargo.toml; ver rust/src/main.rs
rm -rf /tmp/t7 && mkdir -p /tmp/t7 && cp -r go /tmp/t7/app && cp -r rust /tmp/t7/app-rs
cd /tmp/t7
x 'cd app && go run .'
x 'cd app && go run -tags postgres .'
x 'cd app-rs && cargo run -q'
x 'cd app-rs && cargo run -q --features postgres'
echo "# compilar para otra plataforma"
x 'cd app && GOOS=windows GOARCH=amd64 go build -o app.exe . && file app.exe | cut -d, -f1'
x 'cd app-rs && cargo build -q --release --target x86_64-pc-windows-gnu 2>&1 | head -3'
x 'rustup target list --installed'
x 'cd app-rs && cargo build -q --release --target x86_64-unknown-linux-musl && file target/x86_64-unknown-linux-musl/release/app | tr , "\n" | grep -E "ELF|static"'
