source ../../comun.sh
parar
rm -rf /w; mkdir -p /w
cp -r "$PARTE_DIR/proyecto/go" /w/go; cp -r "$PARTE_DIR/proyecto/rust" /w/rust
cp -r "$PARTE_DIR/../parte3/proyecto/rust" /w/rust-parte3
tam() { ls -l "$1" | awk '{print $5, "bytes"}'; }
echo "# Go, como en las partes 1 a 3"
x 'cd go && go build -o corto . && ls -l corto | awk "{print \$5, \"bytes\"}" && ldd corto | head -3'
echo "# Go, estático y sin símbolos"
x 'cd go && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o corto-chico . && ls -l corto-chico | awk "{print \$5, \"bytes\"}" && ldd corto-chico'
echo "# Rust, como en las partes 1 a 3 (--release sin más)"
x 'cd rust-parte3 && CARGO_TARGET_DIR=/cache/target/c2_parte3 cargo build -q --release && ls -l /cache/target/c2_parte3/release/corto | awk "{print \$5, \"bytes\"}" && ldd /cache/target/c2_parte3/release/corto | head -4'
echo "# Rust con el perfil nuevo: strip, lto y codegen-units = 1"
x 'sed -n "/profile.release/,\$p" rust/Cargo.toml'
x 'cd rust && cargo build -q --release && ls -l $CARGO_TARGET_DIR/release/corto | awk "{print \$5, \"bytes\"}"'
echo "# Rust estático: target musl"
x 'cd rust && cargo build -q --release --target x86_64-unknown-linux-musl && ls -l $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto | awk "{print \$5, \"bytes\"}" && ldd $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto'
x 'file go/corto-chico $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto | sed "s#/cache/target/c2_parte4/#target/#" | tr , "\n" | grep -E "ELF|static"'
