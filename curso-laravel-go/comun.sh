# Lo cargan los demo.sh (con `source /src/comun.sh`). La app del curso vive en /w/inventario y crece
# lección a lección: cada lección copia sus archivos encima de lo que dejó la anterior.
#   x 'comando'            enseña «$ comando» y lo ejecuta dentro de la app (stderr incluido)
#   poner origen destino   copia un archivo de la carpeta de la lección a la app (destino relativo a la app)
#   ver ruta [desde hasta] enseña un archivo de la app (o solo esas líneas)
#   arrancar / parar       compila el binario y lo levanta en :8000 (o lo para)
#   sql 'consulta'         psql contra la base del curso, sin adornos
APP=/w/inventario
AQUI_LECCION=$(cd "$(dirname "${BASH_SOURCE[1]}")" && pwd)
export DB_URL_CURSO=postgres://postgres:postgres@gl-clg-pg/inventario
x() {
	echo "\$ $1"
	(cd "$APP" && bash -c "$1") 2>&1
}
poner() {
	mkdir -p "$APP/$(dirname "$2")"
	cp "$AQUI_LECCION/$1" "$APP/$2"
}
ver() {
	echo "--- $1"
	if [ $# -ge 3 ]; then sed -n "$2,$3p" "$APP/$1"; else cat "$APP/$1"; fi
	echo "---"
}
arrancar() {
	parar
	(cd "$APP" && go build -o app . ) || exit 1
	(cd "$APP" && SERVER_HOST=0.0.0.0 SERVER_PORT=8000 nohup ./app > /tmp/servidor.log 2>&1 & echo $! > /tmp/servidor.pid)
	for _ in $(seq 1 100); do curl -fs localhost:8000/up >/dev/null 2>&1 && return 0; sleep 0.1; done
	echo "(el servidor no arrancó)"; cat /tmp/servidor.log; exit 1
}
parar() {
	pkill -TERM -x app 2>/dev/null
	for _ in $(seq 1 100); do pgrep -x app >/dev/null || break; sleep 0.1; done
	pkill -KILL -x app 2>/dev/null
	rm -f /tmp/servidor.pid
}
sql() {
	echo "\$ psql -c \"$1\""
	psql -X "$DB_URL_CURSO" -c "$1" 2>&1
}
