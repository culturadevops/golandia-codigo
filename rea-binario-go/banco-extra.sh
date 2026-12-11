#!/usr/bin/env bash
# Complemento de banco.sh (mismo contenedor, mismos binarios de bin/): las líneas crudas que el vídeo enseña
# de Rizin y GoReSym, y la regla del cupón en ensamblador donde Ghidra no llegó a desensamblar.
set -uo pipefail
BIN=/banco/bin
run() { echo '```'; echo "\$ $*"; bash -c "$*" 2>&1; echo '```'; echo; }
echo "# SALIDA-extra — $(date -u +%Y-%m-%dT%H:%MZ)"
echo
echo "## 1. GoReSym contra Go 1.27"
run "GoReSym -about 2>&1 | grep -i version; for b in tienda-normal tienda-sw-trimpath tienda-garble tienda-garble-max; do printf '%s: ' \$b; GoReSym -t -d -p $BIN/\$b 2>/dev/null; echo; done"
echo "## 2. Rizin: de la cadena X-Clave al código que la usa (tienda-normal)"
run "rizin -q -e scr.color=0 -c '/zq X-Clave' $BIN/tienda-normal 2>/dev/null"
run "rizin -q -e scr.color=0 -c 'aa; aar; axt @ 0x00692833' $BIN/tienda-normal 2>/dev/null"
echo "## 3. redress con garble"
run "redress packages $BIN/tienda-garble | head -5; redress info $BIN/tienda-garble-max | head -5"
echo "## 4. La regla del cupón en ensamblador (REA + Rizin), donde Ghidra no desensambló: tienda-sw-trimpath"
run "rea execute-rizin-command $BIN/tienda-sw-trimpath 'af @ 0x628d00; pdf @ 0x628d00' --json | jq -r .normalized_result.stdout | grep -E 'cmp|imul' | grep -E '0x8$|0x4f47|0x4c|0x9$|0x11|0x55|0x64' | sed -E 's/ +/ /g' | cut -c1-90"
echo "## 5. Nombres que deja garble (tienda-garble)"
run "strings $BIN/tienda-garble | grep -E '^main\.[A-Za-z0-9_]+\$' | head -6"
echo "## 6. Ejecutar el más ofuscado y mirar su memoria (corrige §4 de SALIDA.md: allí se volcó también la memoria del bash que lo lanzó, que contiene el propio patrón)"
run "cd $BIN; ./tienda-garble-max >/tmp/log 2>&1 & P=\$!; sleep 1; curl -s -H 'X-Clave: adivina' localhost:8080/admin; gcore -o /tmp/core \$P >/dev/null 2>&1; ls /tmp/core.*; strings /tmp/core.\$P | grep -o -E 'gl_demo_NO_ES_REAL[A-Za-z0-9_]*|https://pagos[a-z./0-9]*' | sort | uniq -c; kill \$P"
