#!/usr/bin/env bash
# Corre DENTRO del contenedor gl-clg-constructor (lo lanza ejecutar_todo.py), en la red gl-clg junto a gl-clg-pg.
#   bash correr.sh                 todas las lecciones, en orden
#   bash correr.sh parte3          solo la parte 3 por pantalla (las lecciones de antes corren en silencio:
#                                  la app crece de lección en lección y la parte 3 necesita lo de la 1 y la 2)
set -u
export PATH=/root/.laravel/bin:$PATH
rm -rf /w; mkdir -p /w
echo "@@VERSIONES"
laravel --version
go version
echo "node $(node --version)"
psql -X postgres://postgres:postgres@gl-clg-pg/inventario -Atc "select 'PostgreSQL ' || current_setting('server_version')"
todas=$(cd /src && ls -d parte*/[0-9][0-9]_* | sort)
elegida() {
	[ $# -eq 1 ] && return 0   # sin patrones: todas
	local d=$1; shift
	for pat in "$@"; do case "$d" in "$pat"*) return 0 ;; esac; done
	return 1
}
ultima=""
for d in $todas; do elegida "$d" "$@" && ultima=$d; done
for d in $todas; do
	if elegida "$d" "$@"; then
		echo "@@INICIO $d"
		bash "/src/$d/demo.sh" 2>&1
		echo "@@FIN $d $?"
	else
		bash "/src/$d/demo.sh" >/dev/null 2>&1
	fi
	[ "$d" = "$ultima" ] && break
done
[ -f /tmp/servidor.pid ] && kill "$(cat /tmp/servidor.pid)" 2>/dev/null
exit 0
