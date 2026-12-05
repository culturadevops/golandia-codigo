#!/usr/bin/env bash
# Corre DENTRO del contenedor gl-crg-constructor:1 (lo lanza ejecutar_todo.py).
#   bash correr.sh                 todas las lecciones de todas las partes
#   bash correr.sh parte1/05       solo esa
set -u
export CARGO_HOME=/cache/cargo GOMODCACHE=/cache/gomod GOCACHE=/cache/gocache
mkdir -p "$CARGO_HOME"
rm -rf /work/repo /w; mkdir -p /work /w; cp -r /src /work/repo; cd /work/repo || exit 1
echo "@@VERSIONES"
rustc --version
cargo --version
go version
uname -srm
echo "límite de CPU del contenedor (cgroup cpu.max): $(cat /sys/fs/cgroup/cpu.max 2>/dev/null)"
if [ $# -eq 0 ]; then set -- $(ls -d parte*/[0-9][0-9]_*); fi
for pat in "$@"; do
	case "$pat" in */*) glob="${pat}*" ;; *) glob="${pat}/[0-9][0-9]_*" ;; esac
	for dir in $(ls -d $glob 2>/dev/null); do
		echo "@@INICIO $dir"
		(cd "$dir" && bash ./demo.sh 2>&1)
		echo "@@FIN $dir $?"
	done
done
