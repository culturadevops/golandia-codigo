#!/usr/bin/env bash
# Compila el MISMO programa de cuatro maneras. Se ejecuta dentro de gl-rea-banco.
set -euo pipefail
cd /banco/app
mkdir -p /banco/bin
go build -o /banco/bin/tienda-normal .
go build -ldflags="-s -w" -trimpath -o /banco/bin/tienda-sw-trimpath .
garble build -o /banco/bin/tienda-garble .
garble -literals -tiny build -o /banco/bin/tienda-garble-max .
ls -l /banco/bin | awk 'NR>1{print $5, $9}'
