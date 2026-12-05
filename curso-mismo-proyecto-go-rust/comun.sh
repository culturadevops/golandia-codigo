# Lo cargan los demo.sh (con `source ../../comun.sh`). El proyecto de cada parte está en parteN/proyecto/{go,rust}
# y es el mismo programa, «corto», en los dos lenguajes. Cada parte trae el proyecto completo hasta ese punto.
#   construir          copia el proyecto de la parte a /w/go y /w/rust, compila los dos (Go y Rust --release)
#                      y deja los binarios como corto-go y corto-rs en el PATH
#   x 'comando'        enseña «$ comando» y lo ejecuta en /w (stderr incluido)
#   ver <ruta>         enseña un archivo del proyecto de la parte (ruta relativa a parteN/proyecto)
AQUI_LECCION=$(pwd)
PARTE_DIR=$(dirname "$AQUI_LECCION")
PARTE=$(basename "$PARTE_DIR")
export CARGO_TARGET_DIR=/cache/target/c2_$PARTE
# Redis: la versión de Go usa la base 1 y la de Rust la base 2 del mismo Redis, para comparar sin mezclarse.
export REDIS_GO=redis://gl-crg-redis:6379/1 REDIS_RS=redis://gl-crg-redis:6379/2
rgo() { redis-cli -h gl-crg-redis -n 1 "$@"; }
rrs() { redis-cli -h gl-crg-redis -n 2 "$@"; }
export -f rgo rrs

construir() {
	parar
	rm -rf /w; mkdir -p /w
	cp -r "$PARTE_DIR/proyecto/go" /w/go && cp -r "$PARTE_DIR/proyecto/rust" /w/rust
	(cd /w/go && go build -o /usr/local/bin/corto-go .) || { echo "(go build falló)"; exit 1; }
	(cd /w/rust && cargo build -q --release 2>&1) || { echo "(cargo build falló)"; exit 1; }
	cp "$CARGO_TARGET_DIR/release/corto" /usr/local/bin/corto-rs
}
x() {
	echo "\$ $1"
	(cd /w && bash -c "$1") 2>&1
}
ver() { echo "--- $1"; cat "$PARTE_DIR/proyecto/$1"; echo "---"; }
# arrancar: corto-go servir en :8081 y corto-rs servir en :8082, en segundo plano (logs en /tmp/go.log y /tmp/rs.log)
arrancar() {
	parar
	(cd /w; REDIS_URL=$REDIS_GO CORTO_PUERTO=8081 nohup corto-go servir > /tmp/go.log 2>&1 & echo $! > /tmp/go.pid)
	(cd /w; REDIS_URL=$REDIS_RS CORTO_PUERTO=8082 nohup corto-rs servir > /tmp/rs.log 2>&1 & echo $! > /tmp/rs.pid)
	for p in 8081 8082; do
		for _ in $(seq 1 100); do curl -fs "localhost:$p/salud" >/dev/null 2>&1 && break; sleep 0.1; done
	done
}
parar() {
	pkill -TERM -x corto-go 2>/dev/null; pkill -TERM -x corto-rs 2>/dev/null
	for _ in $(seq 1 50); do pgrep -x 'corto-(go|rs)' >/dev/null || break; sleep 0.1; done
	pkill -KILL -x corto-go 2>/dev/null; pkill -KILL -x corto-rs 2>/dev/null
	rm -f /tmp/go.pid /tmp/rs.pid
}
# workers: corto-go worker (base 1) y corto-rs worker (base 2), en segundo plano (logs en /tmp/wgo.log y /tmp/wrs.log)
workers() {
	(cd /w; REDIS_URL=$REDIS_GO nohup corto-go worker > /tmp/wgo.log 2>&1 & echo $! > /tmp/wgo.pid)
	(cd /w; REDIS_URL=$REDIS_RS nohup corto-rs worker > /tmp/wrs.log 2>&1 & echo $! > /tmp/wrs.pid)
	sleep 0.3
}
# espera a que las dos colas estén vacías (máximo 60 s)
esperar_colas() {
	for _ in $(seq 1 600); do
		[ "$(rgo llen corto:visitas)" = 0 ] && [ "$(rrs llen corto:visitas)" = 0 ] && return 0
		sleep 0.1
	done
	echo "(las colas no se vaciaron)"
}
