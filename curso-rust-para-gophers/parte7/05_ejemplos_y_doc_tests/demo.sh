source ../../comun.sh
unset CARGO_TARGET_DIR  # proyectos en /tmp/t7 con su target normal
ver go/example_test.go; ver rust/src/lib.rs
rm -rf /tmp/t7 && mkdir -p /tmp/t7 && cp -r go /tmp/t7/numeros && cp -r rust /tmp/t7/numeros-rs
cd /tmp/t7
x 'cd numeros && go test -v -run Example ./...'
x 'cd numeros-rs && cargo test -q --doc 2>&1'
echo "# cambio la documentación para que mienta: 2.5 pasa a ser 3"
sed -i 's|// Output: 2.5 true|// Output: 3 true|' numeros/example_test.go
sed -i 's|assert_eq!(p, Some(2.5));|assert_eq!(p, Some(3.0));|' numeros-rs/src/lib.rs
x 'cd numeros && go test -run Example ./...'
x 'cd numeros-rs && cargo test -q --doc 2>&1 | grep -E "left|right|FAILED|test result|panicked"'
echo "# y la documentación, desde la terminal"
x 'cd numeros && go doc . Promedio'
x 'cd numeros-rs && cargo doc -q --no-deps && ls target/doc/numeros/'
exit 0  # los fallos de arriba son a propósito
