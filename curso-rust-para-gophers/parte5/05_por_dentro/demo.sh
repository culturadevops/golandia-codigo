source ../../comun.sh
ver max.go; go_correr max.go
go_proyecto max.go
(cd "$GO_DIR" && go build -o /tmp/max-go .)
echo '$ go tool nm max-go | grep "main.Max\[" | grep " T "'
go tool nm /tmp/max-go | grep 'main.Max\[' | grep ' T ' | awk '{print $3}'
ver max.rs; rs_correr max.rs
echo '$ RUSTFLAGS="-C symbol-mangling-version=v0" cargo build'
(cd "$RS_DIR" && RUSTFLAGS="-C symbol-mangling-version=v0" cargo build -q 2>&1)
echo '$ nm -C target/debug/ejemplo | grep "ejemplo::max"'
nm -C "$CARGO_TARGET_DIR/debug/ejemplo" | grep 'ejemplo::max' | awk '{$1=""; $2=""; print substr($0,3)}' | sort
