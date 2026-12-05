source ../../comun.sh
construir
for u in https://go.dev https://www.rust-lang.org https://pkg.go.dev https://docs.rs "https://example.com/buscar?q=go&orden=1"; do
	(cd /w && CORTO_ARCHIVO=go.json corto-go agregar "$u" > /dev/null)
	(cd /w && CORTO_ARCHIVO=rs.json corto-rs agregar "$u" > /dev/null)
done
x 'CORTO_ARCHIVO=go.json corto-go listar'
x 'CORTO_ARCHIVO=rs.json corto-rs listar'
x 'cat go.json'
x 'sha256sum go.json rs.json'
x 'CORTO_ARCHIVO=go.json corto-go abrir $(CORTO_ARCHIVO=go.json corto-go listar | head -1 | cut -d" " -f1)'
x 'CORTO_ARCHIVO=rs.json corto-rs abrir NOEXIST; echo "[codigo de salida: $?]"'
x 'CORTO_ARCHIVO=go.json corto-go abrir NOEXIST; echo "[codigo de salida: $?]"'
x 'echo "{roto" > roto.json; CORTO_ARCHIVO=roto.json corto-go listar; CORTO_ARCHIVO=roto.json corto-rs listar; echo "[codigo de salida: $?]"'
