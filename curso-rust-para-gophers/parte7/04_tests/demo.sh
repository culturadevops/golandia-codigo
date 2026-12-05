source ../../comun.sh
unset CARGO_TARGET_DIR  # proyectos en /tmp/t7 con su target normal
ver go/numeros_test.go; ver rust/src/lib.rs
rm -rf /tmp/t7 && mkdir -p /tmp/t7 && cp -r go /tmp/t7/numeros && cp -r rust /tmp/t7/numeros-rs
cd /tmp/t7
x 'cd numeros && go test -v ./...'
x 'cd numeros-rs && cargo test -q 2>&1'
echo "# agrego un caso que falla a propósito: el promedio de 1 y 2 no es 1"
sed -i 's|{"vacío", nil, 0, false},|{"vacío", nil, 0, false},\n\t\t{"falla", []float64{1, 2}, 1, true},|' numeros/numeros_test.go
sed -i 's|("vacío", \&\[\], None),|("vacío", \&[], None),\n            ("falla", \&[1.0, 2.0], Some(1.0)),|' numeros-rs/src/lib.rs
x 'cd numeros && go test ./...'
x 'cd numeros-rs && cargo test -q 2>&1'
exit 0  # los fallos de arriba son a propósito
