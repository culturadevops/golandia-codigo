#!/bin/bash
# Dentro de golang:1.27: los ocho programas del vídeo «Golang error handling: best practices», tal cual.
cd /t || exit 1
export GOCACHE=/tmp/cache GOFLAGS=-buildvcs=false
echo '$ go version'; go version
echo '$ go vet ./...'; go vet ./... 2>&1 && echo "(sin avisos)"
for d in 01-contexto 02-comparar 03-centinela-y-tipo 04-join 05-una-vez 06-defer-close; do
  echo; echo "# $d"; echo "\$ go run ./$d"; go run ./$d 2>&1
done
echo; echo "# 07-panic-goroutine"
echo '$ go build -o p7 ./07-panic-goroutine && ./p7 tumba; echo "salida: $?"'
go build -o /tmp/p7 ./07-panic-goroutine && /tmp/p7 tumba 2>&1 | head -4; echo "salida: ${PIPESTATUS[0]}"
echo '$ ./p7 salva'
/tmp/p7 salva 2>&1
echo; echo "# 08-frontera-http"
echo '$ go run ./08-frontera-http'
go run ./08-frontera-http 2>&1 | grep -v '^panic(\|^goroutine\|^\s\|^$\|^created by\|^net/http\|^main\.\|^runtime'
