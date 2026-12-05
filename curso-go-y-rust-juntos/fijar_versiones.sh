#!/usr/bin/env bash
# Fija las versiones de las dependencias: genera Cargo.lock (Rust) y go.sum (Go) de cada lección que trae
# Cargo.toml o go.mod y todavía no los tiene. Corre dentro del contenedor, con el repo montado con escritura:
#   docker run --rm -v "$PWD:/src" -v gl-crg-cache:/cache gl-crg-constructor:1 bash /src/fijar_versiones.sh
set -eu
export CARGO_HOME=/cache/cargo GOMODCACHE=/cache/gomod GOCACHE=/cache/gocache
cd /src
for t in $(find . -name Cargo.toml -not -path "*/target/*"); do
	d=$(dirname "$t")
	[ -f "$d/Cargo.lock" ] && continue
	tmp=$(mktemp -d); cp "$t" "$tmp/"; mkdir -p "$tmp/src"; echo 'fn main() {}' > "$tmp/src/main.rs"
	grep -q '^\[lib\]' "$t" && echo '' > "$tmp/src/lib.rs"
	(cd "$tmp" && cargo generate-lockfile -q) && cp "$tmp/Cargo.lock" "$d/" && echo "fijado $d/Cargo.lock"
done
for m in $(find . -name go.mod); do
	d=$(dirname "$m")
	[ -f "$d/go.sum" ] && continue
	grep -q '^require' "$m" || continue
	(cd "$d" && go mod download)
	[ -f "$d/go.sum" ] && echo "fijado $d/go.sum"
done
