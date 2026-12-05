#!/usr/bin/env bash
# Corre DENTRO del contenedor gl-crg-curso2 (lo lanza ejecutar_todo.py), con las carpetas de las lecciones demo.sh.
set -u
export CARGO_HOME=/cache/cargo GOMODCACHE=/cache/gomod GOCACHE=/cache/gocache
mkdir -p "$CARGO_HOME"
echo "@@VERSIONES"
rustc --version
cargo --version
go version
echo "límite de CPU del contenedor (cgroup cpu.max): $(cat /sys/fs/cgroup/cpu.max 2>/dev/null)"
for dir in "$@"; do
	echo "@@INICIO $dir"
	(cd "/src/$dir" && bash ./demo.sh 2>&1)
	echo "@@FIN $dir $?"
done
