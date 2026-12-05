source ../../comun.sh
rm -rf /tmp/t7 && mkdir -p /tmp/t7 && cd /tmp/t7
echo "# Go"
x 'mkdir numeros && cd numeros && go mod init ejemplo.com/numeros'
x 'cat numeros/go.mod'
echo "# Rust"
x 'cargo new numeros-rs'
x 'find numeros-rs -type f -not -path "*/.git/*" | sort'
x 'ls -d numeros-rs/.git'
x 'cat numeros-rs/Cargo.toml'
x 'cd numeros-rs && cargo run -q'
