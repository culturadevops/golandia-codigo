#!/usr/bin/env bash
# Banco completo del vídeo «¿Qué saca REA de tu binario de Go?». Se ejecuta DENTRO de gl-rea-banco:
#   docker run --rm --cap-add=SYS_PTRACE --add-host=host.docker.internal:host-gateway \
#     -v gl-rea-gocache:/root/.cache -v <esta carpeta>:/banco gl-rea-banco bash /banco/banco.sh > SALIDA.md
# Solo analiza binarios PROPIOS, compilados aquí mismo. Nada destructivo: todo vive en el contenedor y en /banco/bin.
set -uo pipefail
cd /banco
BIN=/banco/bin
MODOS="tienda-normal tienda-sw-trimpath tienda-garble tienda-garble-max"
run() { echo '```'; echo "\$ $*"; bash -c "$*" 2>&1; echo '```'; echo; }
rz() { rizin -q -e scr.color=0 -c "$2" "$1" 2>/dev/null; }
primer_hit() { rz "$1" "/zq $2" | head -1 | cut -d' ' -f1; }
xref() { rz "$1" "aa; aar; axt @ $2" | grep -o '^[^ ]* 0x[0-9a-f]*' | head -1 | awk '{print $2}'; }
# Inicio de la función que contiene una instrucción: el último prólogo de Go (cmp rsp,[r14+0x10] = 49 3b 66 10)
# antes de ella. Hace falta en los binarios sin símbolos, donde Ghidra no siempre crea la función solo.
entrada() { rz "$1" "e search.from=$(( $2 - 0x800 )); e search.to=$(( $2 )); /xq 493b6610" | grep -o '0x[0-9a-f]*' | tail -1; }

echo "# SALIDA del banco — $(date -u +%Y-%m-%dT%H:%MZ)"
echo
echo "## 1. Versiones"
run "rea --version; go version; garble version | head -1; rizin -v | head -1; go version -m $(which redress) | grep -m1 -E '^\s+mod'; grep application.version= /opt/ghidra/Ghidra/application.properties; java -version 2>&1 | head -1"

echo "## 2. Compilar el mismo programa de cuatro maneras"
run "bash /banco/compilar.sh"

for b in $MODOS; do
  f=$BIN/$b
  echo "## 3. $b"
  echo
  echo "### 3.1 strings (lo clásico)"
  run "for s in gl_demo_NO_ES_REAL pagos.interno cupones.Valido /banco/app; do printf '%-20s %s\n' \$s \$(strings $f | grep -c \$s); done"
  echo "### 3.2 go version -m"
  run "go version -m $f | head -12"
  echo "### 3.3 redress source"
  run "redress source $f | head -8"
  echo "### 3.4 REA: inspect-go-binary"
  run "rea inspect-go-binary $f --include-string-literals --detail complete --json > /tmp/go.json; jq -c '.normalized_result.build_info | if . == null then null else {go: .go_version, settings: [.module.settings[] | .key + \"=\" + .value]} end' /tmp/go.json; jq -r '.normalized_result.string_literals.items[].value' /tmp/go.json | grep -c -E 'gl_demo|pagos.interno'"
  echo "### 3.5 REA + Rizin: quién usa la cabecera X-Clave"
  H=$(primer_hit $f X-Clave); X=$(xref $f "$H")
  echo "X-Clave en $H, la usa la instrucción $X"
  echo
  run "rea execute-rizin-command $f 'pd 6 @ $X' --json | jq -r .normalized_result.stdout | sed -E 's/ +/ /g' | cut -c1-150"
  echo "### 3.6 REA + Ghidra: nombres de funciones del programa"
  run "rea search $f '^main\.' --mode regex --kind procedures --provider ghidra --json | jq -r '.normalized_result | length, (.[] | .value)'"
  echo "### 3.7 REA + Ghidra: descompilar el manejador de /precio (el que lee \"cupon\")"
  C=$(primer_hit $f cupon); Y=$(xref $f "$C"); E=$(entrada $f "$Y")
  echo "\"cupon\" en $C, la usa la instrucción $Y, dentro de la función que empieza en $E"
  echo
  rea decompile $f "$E" --provider ghidra --json > /banco/evidencia/dec-$b.json 2>/banco/evidencia/dec-$b.err
  jq -r ".normalized_result // .message" /banco/evidencia/dec-$b.json > /banco/evidencia/dec-$b.c
  run "jq -r '.normalized_result' /banco/evidencia/dec-$b.json | grep -n -E '0x4f47|== 0x11|- 0x30|0x55|/ 100' | cut -c1-140"
  echo "### 3.8 Un modelo local (Ollama) lee ese pseudocódigo"
  run "node /banco/preguntar_ollama.mjs /banco/evidencia/dec-$b.json"
done

echo "## 4. Ejecutar el más ofuscado y mirar su memoria"
# (2026-12-09) La primera versión usaba pgrep -f, que también cogía el bash que lo lanzaba: ver SALIDA-extra.md §6.
run "cd $BIN; ./tienda-garble-max >/tmp/log 2>&1 & P=\$!; sleep 1; curl -s -H 'X-Clave: adivina' localhost:8080/admin; gcore -o /tmp/core \$P >/dev/null 2>&1; strings /tmp/core.\$P | grep -o -E 'gl_demo_NO_ES_REAL[A-Za-z0-9_]*|https://pagos[a-z./0-9]*' | sort | uniq -c; kill \$P"
echo "## 5. Comprobación de la regla del cupón contra el programa"
run "cd $BIN && (./tienda-normal >/tmp/log2 2>&1 &) && sleep 1 && for c in GOL12347 GOL99999 GOL00000 XYZ12347; do printf '%s -> ' \$c; curl -s \"localhost:8080/precio?total=1000&cupon=\$c\"; done; pkill -f tienda-normal"
