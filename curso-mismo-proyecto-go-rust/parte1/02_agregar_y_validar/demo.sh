source ../../comun.sh
construir
ver go/enlace.go
ver rust/src/enlace.rs
x 'CORTO_ARCHIVO=go.json corto-go agregar https://go.dev'
x 'CORTO_ARCHIVO=rs.json corto-rs agregar https://go.dev'
x 'CORTO_ARCHIVO=go.json corto-go agregar https://www.rust-lang.org'
x 'CORTO_ARCHIVO=rs.json corto-rs agregar https://www.rust-lang.org'
x 'CORTO_ARCHIVO=go.json corto-go agregar https://go.dev'
x 'CORTO_ARCHIVO=rs.json corto-rs agregar https://go.dev'
echo "# URLs que no valen"
for u in "ftp://go.dev" "https://" "go.dev" "http://[::1"; do
	x "CORTO_ARCHIVO=go.json corto-go agregar '$u'; echo \"[codigo de salida: \$?]\""
	x "CORTO_ARCHIVO=rs.json corto-rs agregar '$u'; echo \"[codigo de salida: \$?]\""
done
